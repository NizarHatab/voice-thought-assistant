from enum import Enum, auto

# --- STATES --- 

class State(Enum):
    IDLE = auto()
    LISTENING = auto()
    TRANSCRIBING = auto()
    CLARIFYING = auto()
    RESPONDING = auto()
    FOLLOW_UP = auto()
    SUMMARIZING = auto()
    END = auto()

# --- Session Memory ---

class Session:
    def __init__(self, client_id: str):
        self.client_id = client_id
        self.state = State.IDLE
        self.transcript = []
        self.intent = None
        self.last_response = ""
        self.summary = ""

# --- Engine ---
class ConversationEngine: 
    def __init__(self, stt_model=None, tts_model=None, ):
        self.stt_model = stt_model
        self.tts_model = tts_model
        self.active_sessions = {}

    def create_session(self, client_id: str) -> Session:
        session = Session(client_id)
        self.active_sessions[client_id] = session
        return session
    
    def process_audio(self, session:Session, audio_chunk):
        # 1. TRANSCRIBE
        session.state = State.TRANSCRIBING
        transcript = self.stt_model.audio_to_text(audio_chunk)
        session.transcript.append(transcript)

        # 2. Decide next step 
        if self.needs_clarification(transcript):
            session.state = State.CLARIFYING
            response_text = "Can you clarify what you mean?"
        else:
            session.state = State.RESPONDING
            prompt = self.build_prompt(session)
            response_text = self.llm.generate(prompt)
        session.last_response = response_text

        # 3. TTS
        session.state=State.FOLLOW_UP
        audio_bytes=self.tts_model.speak(response_text)
        return audio_bytes
    def needs_clarification(self, transcript: str) -> bool:
        return "?" in transcript or len(transcript.split()) < 3
    
    def build_prompt(self, session: Session) -> str:
        return f"User said: {session.transcript[-1]}\nLast AI response: {session.last_response}"
    
    def end_session(self, session: Session):
        session.state = State.END
        if session.client_id in self.active_sessions:
            del self.active_sessions[session.client_id]
            