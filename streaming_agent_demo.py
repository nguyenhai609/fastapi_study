from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import StreamingResponse
import uvicorn
import time 
import asyncio

app = FastAPI()

def save_chunks(chunk:str):
    with open("chunks_response.txt", 'a', encoding="utf-8") as file:
        file.write(chunk + "\n")

async def run_agent(backgroundtasks: BackgroundTasks):
    chunks = [
        "chao buoi toi...",
        "tieng anh cong nghe thong tin 1...",
        "he quan tri doanh nghiep dien tu...",
        "quan tri mang tren he dieu hanh ma nguon mo",
        "quan ly du an"
    ]

    for i in chunks:
        await asyncio.sleep(1)
        
        yield f"data: {i}\n\n"
        # ghi lai moi chunk sau khi hoan tat gui phan hoi cho client
        backgroundtasks.add_task(save_chunks,i)
        # ghi lai lan luot tung chunk theo thoi gian thuc 
        # await asyncio.to_thread(save_chunks,i)
        
    yield ("data: ket thuc chuong trinh\n\n")


@app.get("/stream/agent")
async def stream_response(backgroundtasks:BackgroundTasks):
    return StreamingResponse(run_agent(backgroundtasks), media_type="text/event-stream")


if __name__ == "__main__":
    uvicorn.run("streaming_agent_demo:app", host="127.0.0.1", port= 8000, reload=True)