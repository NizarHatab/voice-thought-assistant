# backend/engine.py
from enum import Enum, auto
from ai_modules.stt import SpeechToTextModel
from ai_modules.tts import TextToSpeechModel, TTSEngine
from ai_modules.llm import create_llm, LLMProvider  # ✅ Import LLM
import numpy as np

class State(Enum):
    IDLE = auto()
    LISTENING = auto()
    TRANSCRIBING = auto()
    CLARIFYING = auto()
    RESPONDING = auto()
    FOLLOW_UP = auto()
    END = auto()

class Session:
    def __init__(self, client_id: str):
        self.client_id = client_id
        self.state = State.IDLE
        self.transcript = []
        self.conversation_history = []  # ✅ Store full conversation for context
        self.last_response = ""

class ConversationEngine:
    def __init__(
        self,
        model_size="small",
        device="cpu",
        llm_provider=LLMProvider.OLLAMA,  # ✅ Choose your provider
        llm_model=None
    ):
        print("🔧 Initializing Conversation Engine...")
        
        # Initialize STT
        self.stt_model = SpeechToTextModel(model_size=model_size, device=device)
        
        # Initialize TTS
        self.tts_model = TextToSpeechModel(engine=TTSEngine.GTTS)
        
        # ✅ Initialize LLM
        self.llm = create_llm(provider=llm_provider, model=llm_model)
        
        self.active_sessions = {}
        print("✅ Engine ready")

    def create_session(self, client_id: str) -> Session:
        session = Session(client_id)
        self.active_sessions[client_id] = session
        return session
    
    def process_audio(self, session: Session, audio_array: np.ndarray):
        """Process audio data received from client."""
        
        # 1. TRANSCRIBE
        session.state = State.TRANSCRIBING
        print(f"📝 Transcribing audio for {session.client_id}...")
        
        trimmed_audio = self.stt_model.trim_speech(audio_array)
        transcript = self.stt_model.transcribe(trimmed_audio)
        
        if not transcript.strip():
            print("⚠️ No speech detected")
            return None
        
        session.transcript.append(transcript)
        print(f"👤 User: {transcript}")
        
        # 2. GENERATE RESPONSE WITH LLM
        session.state = State.RESPONDING
        
        # ✅ Build conversation messages
        messages = self.build_conversation_messages(session, transcript)
        
        try:
            # ✅ Call LLM
            response_text = self.llm.chat(messages, max_tokens=200)
            print(f"🤖 Assistant: {response_text}")
        except Exception as e:
            print(f"[ERROR] LLM failed: {e}")
            response_text = "I'm having trouble thinking right now. Could you try again?"
        
        # Store in conversation history
        session.conversation_history.append({
            "role": "user",
            "content": transcript
        })
        session.conversation_history.append({
            "role": "assistant",
            "content": response_text
        })
        session.last_response = response_text
        
        # 3. GENERATE TTS
        session.state = State.FOLLOW_UP
        audio_bytes = self.tts_model.speak(response_text, play_audio=False)
        
        return {
            "transcript": transcript,
            "response_text": response_text,
            "response_audio": audio_bytes
        }
    
    def build_conversation_messages(self, session: Session, current_input: str):
        """
        Build conversation messages with system prompt and history.
        """
        messages = [
            {
                "role": "system",
                "content": """You are a helpful voice assistant designed to help users think through their ideas.

Your role:
- Listen carefully to what the user says
- Ask thoughtful follow-up questions
- Help them clarify and develop their thoughts
- Be conversational and natural
- Keep responses concise (2-3 sentences) since they'll be spoken aloud

Guidelines:
- Be encouraging and supportive
- If something is unclear, ask for clarification
- Help break down complex ideas
- Suggest different perspectives when relevant"""
            }
        ]
        
        # Add conversation history (last 5 exchanges for context)
        messages.extend(session.conversation_history[-10:])
        
        # Add current user input
        messages.append({
            "role": "user",
            "content": current_input
        })
        
        return messages
    
    def end_session(self, session: Session):
        session.state = State.END
        if session.client_id in self.active_sessions:
            del self.active_sessions[session.client_id]
        print(f"✅ Session ended for {session.client_id}")