from backend.engine import ConversationEngine
from ai_modules.llm import LLMProvider
import numpy as np
class ConversationManager:
    def __init__(self,llm_provider=LLMProvider.OLLAMA,llm_model=None):
        self.sessions = {}
        self.engine = ConversationEngine(model_size="small", device="cpu")

    def start_session(self, client_id: str):
        session = self.engine.create_session(client_id)
        self.sessions[client_id] = session
        return session
    
    def handle_audio(self, client_id: str, audio_chunk):
        session = self.sessions.get(client_id)
        if not session:
            raise ValueError("Session not found")
        # pass to engine, returns TTS audio bytes
        response_audio = self.engine.process_audio(session, audio_chunk)
        return response_audio

    def end_session(self, user_id):
        if user_id in self.sessions:
            self.engine.end_session(self.sessions[user_id])
            del self.sessions[user_id]