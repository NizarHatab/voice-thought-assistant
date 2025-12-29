'use client'

import { useEffect, useRef, useState, useCallback } from 'react';

interface UseWebSocketReturn {
    isConnected: boolean;
    sendAudio: (audioData: Float32Array) => void;
    signalEnd: () => void;
    lastResponse: Blob | null;
    lastTranscript: TranscriptData | null;
}
interface TranscriptData {
    user_text: string;
    assistant_text: string;
}

export const useWebSocket = (clientId: string): UseWebSocketReturn => {
    const [isConnected, setIsConnected] = useState(false);
    const [lastResponse, setLastResponse] = useState<Blob | null>(null);
    const [lastTranscript, setLastTranscript] = useState<TranscriptData | null>(null);  // ✅ NEW

    const wsRef = useRef<WebSocket | null>(null);

    useEffect(() => {
        // Create WebSocket connection
        const ws = new WebSocket(`ws://localhost:8000/ws/${clientId}`);
        wsRef.current = ws;
        ws.onopen = () => {
            console.log('WebSocket connected');
            setIsConnected(true);
        };

        ws.onmessage = (event) => {
            // ✅ Check if it's JSON (text) or Blob (audio)
            if (typeof event.data === 'string') {
                // It's JSON with transcript
                const data = JSON.parse(event.data);
                console.log('📝 Received transcript:', data);
                setLastTranscript(data);
            } else {
                // It's audio (Blob)
                console.log('🔊 Received audio response');
                const audioBlob = new Blob([event.data], { type: 'audio/mpeg' });
                setLastResponse(audioBlob);
            }
        };

        ws.onerror = (error) => {
            console.error('❌ WebSocket error:', error);
        };

        ws.onclose = () => {
            console.log('👋 WebSocket disconnected');
            setIsConnected(false);
        };

        wsRef.current = ws;

        // Cleanup: close connection when component unmounts
        return () => {
            if (ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
        };
    }, [clientId]);

    // Function to send audio data to server
    const sendAudio = useCallback((audioData: Float32Array) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(audioData.buffer);
        }
    }, []);

    // Function to signal recording end
    const signalEnd = useCallback(() => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            console.log('📤 Signaling end of recording');
            wsRef.current.send(new ArrayBuffer(0)); // Empty buffer = "done"
        }
    }, []);
    return {
        isConnected,
        sendAudio,
        signalEnd,
        lastResponse,
        lastTranscript
    };
}