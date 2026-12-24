from fastapi import FastAPI ,BackgroundTasks
import uvicorn
import asyncio
from fastapi.responses import StreamingResponse

app = FastAPI()

async def generate_tokens():
    # Normally these pieces would come
    # from a streaming llm api
    # for learning, we manually create tokens
    tokens = ["machine","learning","allows", "computers","to","learn","from","data"]
    
    # Go through every token
    for token in tokens:
        # small delay so streaming is visible
        await asyncio.sleep(0.5)
        
        # yield sends one piece at a time
        # sse format
        # data : something\n\n
        yield f"data:{token}\n\n"
        
        
@app.get("/stream")
async def stream_response():
    return StreamingResponse(generate_tokens(), media_type="text/event-stream")


if __name__ == "__main__":
    uvicorn.run("streaming_sse:app", host="127.0.0.1", port=8000, reload=True)