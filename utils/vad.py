import torch 
from silero_vad import get_speech_timestamps, read_audio,load_silero_vad

sample_rate = 16000  # Sample rate for VAD

class VoiceActivityDetector:
    def __init__(self):
        self.model = load_silero_vad()
        self.get_speech_timestamps = get_speech_timestamps

    def detect(self, audio):
        if not isinstance(audio, torch.Tensor):
            audio = torch.from_numpy(audio)
        return self.get_speech_timestamps(
            audio,
            self.model,
            sampling_rate=sample_rate
        )