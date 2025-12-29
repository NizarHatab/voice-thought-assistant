'use client';
import { useState, useEffect, useCallback, useRef } from 'react';

interface UseAudioRecorderReturn {
    isRecording: boolean;
    startRecording: (onAudioData: (data: Float32Array) => void) => Promise<void>;
    stopRecording: () => void;
    error: string | null;

}

export const useAudioRecorder = (): UseAudioRecorderReturn => {
    const [isRecording, setIsRecording] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const audioContextRef = useRef<AudioContext | null>(null);
    const processorRef = useRef<ScriptProcessorNode  | null>(null);
    const streamRef = useRef<MediaStream | null>(null);
    const sourceRef = useRef<MediaStreamAudioSourceNode | null>(null);

    const startRecording = useCallback(async (onAudioData: (data: Float32Array) => void) => {
        try {
            setError(null);

            // Request microphone access
            const stream = await navigator.mediaDevices.getUserMedia({
                audio: {
                    sampleRate: 16000,      // Whisper expects 16kHz
                    channelCount: 1,        // Mono audio
                    echoCancellation: true, // Remove echo
                    noiseSuppression: true, // Remove background noise
                    autoGainControl: true,  // Normalize volume
                }
            });

            streamRef.current = stream;
            // Create audio processing context
            const audioContext = new AudioContext({ sampleRate: 16000 });
            audioContextRef.current = audioContext;

            // Create source from microphone stream
            const source = audioContext.createMediaStreamSource(stream);
            sourceRef.current = source;

            // Create processor to capture audio chunks
            // 4096 = buffer size (larger = less frequent callbacks, more latency)
            const processor = audioContext.createScriptProcessor(4096, 1, 1);
            processorRef.current = processor;

            // This callback runs every time buffer is full
            processor.onaudioprocess = (e) => {
                // Get audio data from input buffer (channel 0 = mono)
                const inputData = e.inputBuffer.getChannelData(0);

                // Send to WebSocket via callback
                onAudioData(inputData);
            };

            // Connect: Microphone → Processor → Destination (speakers, muted)
            source.connect(processor);
            processor.connect(audioContext.destination);

            setIsRecording(true);
            console.log('🎤 Recording started');

        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Unknown error';
            setError(`Microphone error: ${errorMessage}`);
            console.error('Microphone access denied:', err);
        }
    }, []);

    const stopRecording = useCallback(() => {
        // Disconnect and clean up all audio nodes
        if (processorRef.current) {
            processorRef.current.disconnect();
            processorRef.current.onaudioprocess = null;
            processorRef.current = null;
        }

        if (sourceRef.current) {
            sourceRef.current.disconnect();
            sourceRef.current = null;
        }

        if (audioContextRef.current) {
            audioContextRef.current.close();
            audioContextRef.current = null;
        }

        // Stop microphone access
        if (streamRef.current) {
            streamRef.current.getTracks().forEach(track => track.stop());
            streamRef.current = null;
        }

        setIsRecording(false);
        console.log('⏹ Recording stopped');
    }, []);

    return {
        isRecording,
        startRecording,
        stopRecording,
        error,
    };
}