import asyncio
import random
import time
from enum import Enum
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Circuit breaker demo api",
    description="Simple fastapi circuit breaker example",
    version="2.0.0",
)


# ---------------------------------------------------------------------------
# Circuit breaker
# ---------------------------------------------------------------------------

class State(str, Enum):
    CLOSED = "CLOSED"        # Binh thuong, request di qua
    OPEN = "OPEN"            # Chan het request (fail fast)
    HALF_OPEN = "HALF_OPEN"  # Chi cho 1 request thu nghiem di qua


class CircuitOpenError(Exception):
    """Ném ra khi mạch đang mở và request bị chặn (không gọi LLM)."""

    def __init__(self, message: str, retry_after: float = 0.0):
        super().__init__(message)
        self.retry_after = retry_after


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, recovery_time: float = 10.0):
        # Mo mach sau so lan that bai lien tiep nay
        self.failure_threshold = failure_threshold
        # So giay cho truoc khi cho phep request thu nghiem
        self.recovery_time = recovery_time

        self._state = State.CLOSED
        self._failure_count = 0
        self._opened_at = None  # thoi diem mo mach (time.monotonic)

        # Lock bao ve viec doc/ghi trang thai khi nhieu request chay dong thoi.
        # Lock chi giu trong luc doi trang thai, KHONG giu trong luc goi LLM.
        self._lock = asyncio.Lock()

    # ----- API chinh -----
    async def call(self, func):
        """Chạy func() (một coroutine function) dưới sự bảo vệ của circuit breaker."""
        await self._before_call()
        try:
            result = await func()
        except BaseException:
            # BaseException de bat ca CancelledError, tranh ket o HALF_OPEN
            await self._on_failure()
            raise
        await self._on_success()
        return result

    async def reset(self):
        async with self._lock:
            self._state = State.CLOSED
            self._failure_count = 0
            self._opened_at = None

    async def status(self) -> dict:
        async with self._lock:
            data = {
                "circuit": self._state.value,
                "failure_count": self._failure_count,
            }
            if self._state == State.OPEN:
                data["recovery_in_seconds"] = round(self._remaining(), 2)
            return data

    # ----- Noi bo -----
    def _remaining(self) -> float:
        elapsed = time.monotonic() - self._opened_at
        return max(0.0, self.recovery_time - elapsed)

    def _open(self):
        self._state = State.OPEN
        self._opened_at = time.monotonic()
        print("Circuit is now OPEN.")

    async def _before_call(self):
        async with self._lock:
            if self._state == State.CLOSED:
                return

            if self._state == State.OPEN:
                remaining = self._remaining()
                if remaining > 0:
                    print("Circuit is open, request blocked.")
                    raise CircuitOpenError(
                        f"Circuit is OPEN. Try again after {remaining:.1f} seconds.",
                        retry_after=remaining,
                    )
                # Het thoi gian cho -> request nay tro thanh request thu nghiem
                self._state = State.HALF_OPEN
                print("Recovery time finished. HALF_OPEN: sending one test request.")
                return

            # State.HALF_OPEN: da co 1 request thu nghiem dang chay
            raise CircuitOpenError(
                "Circuit is HALF-OPEN. A test request is in progress, try again shortly.",
                retry_after=1.0,
            )

    async def _on_success(self):
        async with self._lock:
            if self._state == State.HALF_OPEN:
                print("Test request succeeded. Circuit is now CLOSED.")
            self._state = State.CLOSED
            self._failure_count = 0
            self._opened_at = None

    async def _on_failure(self):
        async with self._lock:
            if self._state == State.HALF_OPEN:
                # That bai o HALF_OPEN -> mo lai ngay lap tuc
                print("Test request failed.")
                self._failure_count = self.failure_threshold
                self._open()
                return

            self._failure_count += 1
            print(f"llm call failed. failure count: {self._failure_count}")
            if self._failure_count >= self.failure_threshold:
                print("Failure threshold reached.")
                self._open()


breaker = CircuitBreaker(failure_threshold=3, recovery_time=10)


# ---------------------------------------------------------------------------
# Fake LLM
# ---------------------------------------------------------------------------

async def fake_llm() -> str:
    random_number = random.random()
    print(f"Random number: {random_number:.3f}")

    # Mo phong xac suat that bai 70%
    if random_number < 0.7:
        raise RuntimeError("Temporary llm service error")

    return "AI generated the answer"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/")
async def home():
    return {
        "message": "circuit breaker demo api is running",
        "test_endpoint": "/generate",
        "status_endpoint": "/circuit-status",
    }


@app.get("/generate")
async def generate():
    try:
        print("calling llm...")
        result = await breaker.call(fake_llm)
        print("LLM call successful.")
        return {"status": "success", "answer": result}
    except CircuitOpenError as error:
        # Mach dang mo: chua goi LLM
        raise HTTPException(
            status_code=503,
            detail=str(error),
            headers={"Retry-After": str(max(1, round(error.retry_after)))},
        )
    except Exception as error:
        # Loi that tu LLM
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/circuit-status")
async def circuit_status():
    return await breaker.status()


@app.post("/reset-circuit")
async def reset_circuit():
    await breaker.reset()
    return {"message": "Circuit breaker reset successfully", "circuit": "CLOSED"}


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Lay ten file hien tai de import string luon dung, du ban doi ten file
    uvicorn.run(f"{Path(__file__).stem}:app", host="127.0.0.1", port=8080, reload=True)