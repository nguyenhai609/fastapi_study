from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel, Field, EmailStr, field_validator, model_validator, computed_field
from typing import Annotated

app = FastAPI()

class ChatRequest(BaseModel):
    message: Annotated[str, Field(min_length=1, max_length=50)]
    temperature: Annotated[float, Field(default=0.7, ge=0, le=2)]
    
    
# Define outgoing response structure
class ChatResponse(BaseModel):
    # ai-generated answer
    answer: str
    
    # model name
    model: str
    
    infors: str = Field(default="ket thuc chuong trinh")
    
@app.post("/chat", response_model=ChatResponse)
async def chat(
    # Fastapi automatically validates
    # incoming json against chatrequest
    request: ChatRequest
):
    # access validated fields
    print(request.message)
    print(request.temperature)
    
    # fake llm answer
    answer = (
        f"you asked: {request.message}"
    )
    
    # return a validated response
    return ChatResponse(
        answer=answer,
        model="demo-model"
    )

if __name__ == "__main__":
    uvicorn.run("pydantic_validation:app", host="127.0.0.1", port=8080, reload=True)