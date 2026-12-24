import asyncio
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Websocket ai chat</title>
</head>
<body>
    <h2>websocket ai chat</h2>

    <input id="message" type="text" placeholder="enter your message">
    <button onclick="sendMessage()">send</button>

    <ul id="messages"></ul>

    <script>
        const socket = new WebSocket("ws://" + location.host + "/ws/chat");

        socket.onopen = function () {
            addMessage("Connected to ai server!");
        };

        socket.onmessage = function (event) {
            addMessage("AI: " + event.data);
        };

        socket.onclose = function () {
            addMessage("Disconnected from server.");
        };

        function sendMessage() {
            const input = document.getElementById("message");
            const message = input.value.trim();
            if (!message) return;
            socket.send(message);
            addMessage("You: " + message);
            input.value = "";
        }

        function addMessage(message) {
            const li = document.createElement("li");
            li.textContent = message;
            document.getElementById("messages").appendChild(li);
        }
    </script>
</body>
</html>
"""


@app.get("/")
async def home():
    return HTMLResponse(HTML)



@app.websocket("/ws/chat")
async def chat(websocket:WebSocket):
    # step 1:
    # accept the connection from the client
    await websocket.accept()
    
    # step 2:
    # keep the connection open
    try:
        while True:
        
            #step 3:
            #wait for the user to send a message
            message = await websocket.receive_text()
        
            # step 4 :
            # tell the user that we received the message
            await websocket.send_text("Message received!")
        
            # step 5:
            # send a progress update
            await websocket.send_text("Ai is thinking...")
        
            await asyncio.sleep(2)
        
            # step 6:
            # send the final response
            await websocket.send_text(f"AI answer for: {message}")
    except WebSocketDisconnect:
        print("client disconnected")


if __name__ == "__main__":
    uvicorn.run("websocket_demo:app", host="127.0.0.1", port=8080, reload=True)