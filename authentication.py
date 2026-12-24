from fastapi import FastAPI, Depends, HTTPException
import uvicorn
from fastapi.security import APIKeyHeader

app = FastAPI()

# Our secret api key
# Hand-coded only for learning
API_KEY = "nguyenhai123"

# Tell FastAPI that the api key
# should come from this http header:

# x-api-key: my-secret-key
api_key_header = APIKeyHeader(name="X-API-KEY")

# This function checks the api key
def verify_api_key(api_key: str = Depends(api_key_header)):
    
    # Is the provided key correct?
    if api_key != API_KEY:
        # no -> reject the request
        raise HTTPException(status_code=401, detail="Invalid api key")
    
    # Yes -> allow the request
    return api_key

@app.post("/secure-chat")
async def secure_chat(
    message: str, 
    
    # Before running secure_chat()
    # FastAPI runs verify_api_key()
    api_key: str = Depends(verify_api_key)
    
    ):
    
    return {
        "answer": f"Secure ai response for: {message}"
    }




if __name__ =="__main__":
    uvicorn.run("authentication:app", host="127.0.0.1", port=8080, reload=True)