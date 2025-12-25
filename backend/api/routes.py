from fastapi import APIRouter, WebSocket
from backend.sessions import ConversationManager

router=APIRouter()
manager=ConversationManager()

@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await websocket.accept()
    session = manager.start_session(client_id)
    await websocket.send_text("Session started. You can speak now.")
    try:
        while True:
            audio_data = await websocket.receive_bytes()
            #process audio chunks 
            response_audio= await manager.handle_audio(client_id, audio_data)
            if response_audio:
                await websocket.send_bytes(response_audio)
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        manager.end_session(client_id)