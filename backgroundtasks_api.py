from fastapi import FastAPI, BackgroundTasks
import uvicorn
import time
import asyncio

app = FastAPI()

# this represents a slow ai task

def generate_ai_report(topic:str):
    print(f"starting ai report for: {topic}")
    
    # imagine an llm is generating
    # a large report
    # we use sleep() to simulate
    # a slow ai operation.
    
    time.sleep(10)
    
    # fake generated report
    report = f"""
        AI GENERATED REPORT
        Topic: {topic}
        
        this is the ai generated report about {topic}.
    """
    # save the generated report
    with open("report.txt", "w", encoding="utf-8") as file:
        file.write(report)
        
    print("report generated completed!")
    
    
# api endpoint

@app.post("/generate_report")
async def generate_report(topic:str, background_tasks: BackgroundTasks):
    start_time = time.time()
    # Tell FastAPI
    # run generate_ai_report()
    # after sending the response to the use
    
    # tong thoi gian gui phan hoi lai cho client la 0.00 sconds
    # background_tasks.add_task(generate_ai_report, topic)
    
    # tong thoi gian gui phan hoi lai cho client la 10.0 seconds
    generate_ai_report(topic)
    
    # the user receives this immediately.
    # they do not wait 10 seconds
    end_time = time.time()
    return {
        "message": "report generation started",
        "topic": topic,
        "total_time": f"{end_time - start_time:.2f} seconds"
    }
    

if __name__ == "__main__":
    uvicorn.run("backgroundtasks_api:app", host="127.0.0.1", port=8000, reload=True)