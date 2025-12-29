# Voice Thought Assistant

A voice-first AI assistant that helps users think out loud, structure ideas, and receive intelligent spoken feedback.

> Designed to listen first, clarify before responding, and speak with intent.

## Design Philosophy

The system is designed to run fully locally using quantized LLMs and on-device speech models, with a pluggable architecture for cloud-based upgrades.

This approach prioritizes low latency, privacy, and control, while keeping the system flexible enough to swap local inference for cloud-based services when needed.

## Architecture Overview

The system consists of four main layers:

1. Frontend — captures user voice and displays transcripts
2. Backend / Conversation Engine — manages state, prompts, sessions
3. AI Services — STT, LLM, and TTS, all pluggable for local or cloud execution
4. Audio Output — plays assistant voice

Data flows from microphone → backend → AI → TTS → speaker.  
The architecture is designed to run fully locally with GPU acceleration, but all AI services are pluggable for cloud-based upgrades.

┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js)                       │
│  ┌────────────┐    ┌──────────────┐    ┌───────────────┐  │
│  │  Mic Input │───▶│ Audio Buffer │───▶│   WebSocket   │  │
│  └────────────┘    └──────────────┘    └───────┬───────┘  │
│                                                  │          │
└──────────────────────────────────────────────────┼──────────┘
                                                   │
                                        WebSocket  │
                                                   ▼
┌─────────────────────────────────────────────────────────────┐
│                 BACKEND (FastAPI + Python)                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Conversation Manager (Session Handler)       │  │
│  └─────────────────────┬────────────────────────────────┘  │
│                        │                                    │
│  ┌─────────────────────▼────────────────────────────────┐  │
│  │           Conversation Engine (State Machine)        │  │
│  │  • IDLE → TRANSCRIBING → RESPONDING → FOLLOW_UP     │  │
│  └───┬──────────────────┬──────────────────┬────────────┘  │
│      │                  │                  │                │
│  ┌───▼────┐      ┌──────▼─────┐     ┌─────▼─────┐         │
│  │  STT   │      │    LLM     │     │    TTS    │         │
│  │ (local)│      │  (local)   │     │  (local)  │         │
│  └────────┘      └────────────┘     └───────────┘         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
                    Audio Response (bytes)
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js)                       │
│                  ┌──────────────────┐                       │
│                  │  Audio Playback  │                       │
│                  └──────────────────┘                       │
└─────────────────────────────────────────────────────────────┘