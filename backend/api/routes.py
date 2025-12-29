# backend/websocket.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from backend.sessions import ConversationManager
import numpy as np

router = APIRouter()
manager = ConversationManager()

@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await websocket.accept()
    print(f"✅ Client {client_id} connected")
    
    session = manager.start_session(client_id)
    audio_buffer = []
    
    try:
        while True:
            # Receive audio bytes
            audio_data = await websocket.receive_bytes()
            
            # Check if this is end signal (empty bytes)
            if len(audio_data) == 0:
                # Process accumulated audio
                if len(audio_buffer) > 0:
                    print(f"🔄 Processing audio for {client_id}...")
                    
                    # Concatenate all chunks
                    full_audio = np.concatenate(audio_buffer)
                    audio_buffer = []
                    
                    # Process through engine
                    response = manager.handle_audio(client_id, full_audio)
                    if response:
                        # send text first as json
                        await websocket.send_json({"type": "transcript",
                            "user_text": response["transcript"],
                            "assistant_text": response["response_text"]})
                        #THEN SEND AUDIO (as bytes)
                    if response and response.get("response_audio"):
                        # Send audio response back
                        await websocket.send_bytes(response["response_audio"])
                        print(f"✅ Sent response to {client_id}")
                    else:
                        print(f"⚠️ No speech detected from {client_id}")
                continue
            
            # Convert bytes to float32 numpy array
            audio_chunk = np.frombuffer(audio_data, dtype=np.float32)
            audio_buffer.append(audio_chunk)
    
    except WebSocketDisconnect:
        print(f"❌ Client {client_id} disconnected")
    except Exception as e:
        print(f"[ERROR] {client_id}: {e}")
    finally:
        manager.end_session(client_id)
        print(f"🔚 Session cleaned up for {client_id}")