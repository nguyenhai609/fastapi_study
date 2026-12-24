from fastapi import FastAPI
import time
import uvicorn
import asyncio

app = FastAPI(title="Asynchoronous api with fastapi")

# Imagine each function is calling an external LLM API

async def call_openai():
    print("OpenAI started...")
    
    # Imagine OpenAI takes 5 seconds to respond
    # await means:
    # wait for this operation, but allow
    # the event loop to work on other tasks
    await asyncio.sleep(5)

    print("openai completed!")
    
    return "response from openai"


async def call_gemini():
    print("Gemini started...")
    
    # Imagine Gemini takes 5 seconds to respond
    await asyncio.sleep(5)
    
    print("gemini completed!")
    
    return "response from gemini"

async def call_groq():
    print("groq started...")
    
    await asyncio.sleep(5)
    
    print("groq completed!")

    return "response from groq"


@app.get("/async")
async def asynchronous_example():
    start_time = time.time()
    
    # asyncio.gather() runs all these tasks concurrently
    # instead of:
    # openai -> wait 5 sec
    # gemini -> wait 5 sec
    # groq -> wait 5 sec
    # they all start together!
    
    results = await asyncio.gather(
        call_openai(),
        call_gemini(),
        call_groq()
    )
    
    print(results)
    
    end_time = time.time()
    
    return {
        "openai": results[0],
        "gemini": results[1],
        "groq" : results[2],
        "total_time": f"{end_time - start_time:.2f} seconds"
    }


if __name__ == "__main__":
    uvicorn.run("asynchronous_demo:app",host="127.0.0.1", port=8000, reload=True)