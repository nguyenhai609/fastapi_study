import asyncio
import random
from fastapi import FastAPI, HTTPException
import uvicorn

app = FastAPI()


async def fake_llm():
    random_number = random.random()

    # 70% chance of simulated failure
    if random_number < 0.7:
        raise Exception("Temporary LLM error")

    return "AI generated the answer"


async def call_llm_with_retry():
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            print(f"calling llm, Attempt: {attempt}")
            result = await fake_llm()
            print("LLM call successful!")
            return result
        except Exception as error:
            print(f"Attempt failed: {error}")

            if attempt == max_attempts:
                print("all retry attempts failed")
                raise

            print("waiting 2 seconds before retrying...")
            await asyncio.sleep(2)


@app.get("/generate")
async def generate():
    try:
        result = await call_llm_with_retry()
        return {
            "status": "success",
            "answer": result,
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="LLM service temporarily unavailable after 3 attempts",
        )


if __name__ == "__main__":
    # Đảm bảo tên file khớp với "retry_demo:app"
    uvicorn.run("retry_demo:app", host="127.0.0.1", port=8080, reload=True)