import os
from pydoc import text 
import numpy as np 
import sounddevice as sd
from enum import Enum 
import io 
from gtts import gTTS

class TTSEngine(Enum):
    GTTS = "gtts"           # Google TTS (free, internet required)
    PYTTSX3 = "pyttsx3"     # Offline, cross-platform
    EDGE = "edge"           # Microsoft Edge TTS (free, internet required)
    
class TextToSpeechModel:
    def __init__(self,engine=TTSEngine.GTTS, voice=None,rate=150,volume=1.0):
        """
        Initialize TTS engine.
        
        Args:
            engine: TTSEngine enum value
            voice: Voice ID (engine-specific)
            rate: Speech rate (words per minute for pyttsx3)
            volume: Volume level (0.0 to 1.0)
        """
        self.engine_type=engine
        self.voice=voice
        self.rate=rate
        self.volume=volume
        self.sample_rate=24000  # Standard sample rate
        
        print(f"🚀 Initializing TTS engine: {self.engine_type.value}...")
        self._initialize_engine()
        print("✅ TTS engine initialized.")
        
    def _initialize_engine(self):
        """ Initialize the selected TTS engine. """
        if self.engine_type == TTSEngine.GTTS:
            try:
                from gtts import gTTS
                self.engine = gTTS  # This stores the CLASS
                self.lang= self.voice or "en"
            except ImportError:
                raise ImportError("gTTS library not found. Install with `pip install gtts`")
        elif self.engine_type == TTSEngine.PYTTSX3:
            try:
                import pyttsx3
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', self.rate)
                self.engine.setProperty('volume', self.volume)
                if self.voice:
                    self.engine.setProperty('voice', self.voice)
            except ImportError:
                raise ImportError("pyttsx3 library not found. Install with `pip install pyttsx3`")
        # elif self.engine_type == TTSEngine.COQUI:
        #     try:
        #         from TTS.api import TTS
        #         model_name = self.voice or "tts_models/en/ljspeech/tacotron2-DDC"
        #         self.engine = TTS(model_name)
        #     except ImportError:
        #         raise ImportError("Coqui TTS library not found. Install with `pip install TTS`")
        elif self.engine_type == TTSEngine.EDGE:
            try:
                import edge_tts
                self.engine = edge_tts
                self.voice= self.voice or "en-US-AriaNeural"
            except ImportError:
                raise ImportError("edge-tts library not found. Install with `pip install edge-tts`")
        else: 
            raise ValueError(f"Unsupported TTS engine: {self.engine_type}")   
        
        
    def speak(self, text: str, play_audio=True, save_path=None) -> bytes | None:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert to speech
            play_audio: Whether to play audio immediately
            save_path: Optional path to save audio file
        
        Returns:
            Audio data as bytes or None if audio generation failed
        """
        print(f"🗣️  Speaking: '{text[:50]}{'...' if len(text) > 50 else ''}'")
        audio_bytes = None
        if self.engine_type == TTSEngine.GTTS:
            audio_bytes = self._speak_gtts(text)
        # elif self.engine_type == TTSEngine.PYTTSX3:
        #     audio_bytes = self._speak_pyttsx3(text)
        # elif self.engine_type == TTSEngine.COQUI:
        #     audio_bytes = self._speak_coqui(text)
        # elif self.engine_type == TTSEngine.EDGE:
        #     audio_bytes = self._speak_edge(text)
        if save_path and audio_bytes:
            self.save_audio(audio_bytes, save_path)
            
        return audio_bytes
    
    def _speak_gtts(self, text: str) -> bytes:
         """Google TTS implementation."""
        #  tts = self.engine(text=text, lang=self.lang, slow=False)
         tts = gTTS(text=text, lang=self.lang, slow=False)

         # Save to bytes buffer
         fp = io.BytesIO()
         tts.write_to_fp(fp)
         fp.seek(0)
         return fp.read()
     
    def play_audio(self, audio_bytes: bytes):
        """ Play audio from bytes. """
        print("▶️ Playing audio...")
        try:
            #Try to load with soundfile for broader format support
            import soundfile as sf
            audio_data, samplerate = sf.read(io.BytesIO(audio_bytes))
            
            sd.play(audio_data, samplerate)
            sd.wait()
            print(f"✅ Audio playback finished.")
        except ImportError:
            print("soundfile library not found. Install with `pip install soundfile` to enable audio playback.")
    
    def save_audio(self, audio_bytes: bytes, file_path: str):
        """ Save audio bytes to a file. """
        with open(file_path, "wb") as f:
            f.write(audio_bytes)
        print(f"💾 Audio saved to {file_path}")
            