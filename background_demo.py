from fastapi import FastAPI, BackgroundTasks
import time
import uvicorn


app = FastAPI()

# Function that saves a log
def save_log(message:str):
    # Open file in append mode
    # a means:
    # keep existing content and add new content
    with open("chat_logs.txt", "a", encoding="utf-8") as file:
        #save the message
        file.write(message + "\n")
        

@app.post("/chat")
async def chat(message:str, background_tasks: BackgroundTasks):
    
    # fake ai response
    answer = f"ai response for : {message}"
    
    # add logging as a background task
    
    # the user does not need to wait
    # for this task before receiving the response
    background_tasks.add_task(save_log, message)
    
    return {
        "answer": answer
    }





if __name__ == "__main__":
    uvicorn.run("background_demo:app", host="127.0.0.1", port=8000, reload=True)