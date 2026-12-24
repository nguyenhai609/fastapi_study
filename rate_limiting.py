from fastapi import FastAPI, BackgroundTasks,WebSocket, Depends, HTTPException
from fastapi.security import APIKeyHeader
import uvicorn
import time
import asyncio

app = FastAPI()

# store request timestamps (luu vet thoi gian yeu cau)
# example:
# {
#       "user1": [100.2,105.3,110.4]
# }

request_history = {}

def check_rate_limit(
    user_id: str,
    
    # Maximum 5 seconds
    limit: int = 5,
    
    # Within 60 seconds
    window: int = 60
):
    # Current unix timestamp
    current_time = time.time()
    
    # Create history for new user
    if user_id not in request_history:
        request_history[user_id] = []
        
    # Remove requests older than
    # The current time window
    request_history[user_id] = [
        timestamp for timestamp in request_history[user_id] if current_time - timestamp < window
    ]
    
    # Count recent requests (dem cac yeu cau gan day)
    request_count = len(request_history[user_id])
    
    # Too many requests? (qua nhieu yeu cau)
    if request_count >= limit:
        return False
    
    # Record current request
    request_history[user_id].append(current_time)
    
    return True

@app.get("/limited")
async def limited_endpoint(user_id: str):
    
    # Check whether user is allowed
    allowed = check_rate_limit(user_id)
    
    # Reject excessive traffic
    if not allowed:
        raise HTTPException(status_code=429, detail="Too many requests")
    
    return {
        
        "message": "Your request was accepted"
    }

if __name__ == "__main__":
    uvicorn.run("rate_limiting:app", host="127.0.0.1", port=8080, reload=True)