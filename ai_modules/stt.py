from faster_whisper import WhisperModel
import sounddevice as sd
import numpy as np
from utils.vad import VoiceActivityDetector
import time

sample_rate = 16000  # Desired sample rate for Whisper model
channels    = 1      # Mono audio

class SpeechToTextModel:
    def __init__(self, model_size="small", device="cpu"):
        print("🚀 Loading Whisper model...")
        self.model = WhisperModel(
        model_size,
        device=device,
        compute_type="int8"
)
        self.vad = VoiceActivityDetector()
        print("✅ Model loaded")

    
    def trim_speech(self, audio):
        """Remove silence from beginning and end of audio."""
        speech_timestamps = self.vad.detect(audio)
        
        if not speech_timestamps:
            return audio  # No speech detected, return original audio
        
        start = speech_timestamps[0]['start']
        end = speech_timestamps[-1]['end']
        return audio[start:end]
    
    def transcribe(self, audio):
        """Transcribe audio to text."""
        print("📝 Transcribing audio...")
        segments, info = self.model.transcribe(audio, language='en', beam_size=5)
        
        text = ""
        for segment in segments:
            text += segment.text + " "
        return text.strip()