from fastapi import FastAPI
from config import settings
import uvicorn

app = FastAPI(title=settings.app_name)

@app.get("/config")
async def show_config():
    # Returning non-sensitive values is okay
    return{
        "app": settings.app_name,
        "environment":settings.enviroment,
        "model": settings.llm_model
    }
    
if __name__ == "__main__":
    uvicorn.run("environment_demo:app",host="127.0.0.1",port=8080,reload=True)