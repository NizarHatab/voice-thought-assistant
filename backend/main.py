from fastapi import FastAPI, WebSocket
from backend.api.routes import router 
app=FastAPI(title="Voice Thought Assistant backend", )

# include API routes
app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Voice Thought Assistant Backend is running!"}