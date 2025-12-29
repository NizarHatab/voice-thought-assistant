// app/voice/page.tsx
'use client';

import { useState, useEffect, useCallback } from 'react';
import { useWebSocket } from '../hooks/useWebSocket';
import { useAudioRecorder } from '../hooks/useAudioRecorder';
import { VoiceRecorder } from '../components/VoiceRecorder';
import { ConversationDisplay } from '../components/ConversationDisplay';
import { playAudioBlob } from '../lib/audio';

interface Message {
    id: string;
    type: 'user' | 'assistant';
    text: string;
    timestamp: Date;
}

export default function VoicePage() {
    const [messages, setMessages] = useState<Message[]>([]);
    const [isProcessing, setIsProcessing] = useState(false);
    const [clientId] = useState(() => `user_${Date.now()}`);

    // Connect to WebSocket
    const { isConnected, sendAudio, signalEnd, lastResponse, lastTranscript } = useWebSocket(clientId);

    // Audio recorder
    const { isRecording, startRecording, stopRecording, error } = useAudioRecorder();

    // Handle starting recording
    const handleStartRecording = useCallback(async () => {
        await startRecording((audioData) => {
            // This callback is called repeatedly with audio chunks
            sendAudio(audioData);
        });
    }, [startRecording, sendAudio]);

    // Handle stopping recording
    const handleStopRecording = useCallback(() => {
        stopRecording();
        signalEnd(); // Tell server we're done
        setIsProcessing(true);
    }, [stopRecording, signalEnd]);

    // ✅ Handle transcript received
    useEffect(() => {
        if (!lastTranscript) return;

        console.log('📝 Processing transcript:', lastTranscript);

        // Add user message
        setMessages(prev => [...prev, {
            id: `user_${Date.now()}`,
            type: 'user',
            text: lastTranscript.user_text,
            timestamp: new Date(),
        }]);

        // Add assistant message
        setMessages(prev => [...prev, {
            id: `assistant_${Date.now()}`,
            type: 'assistant',
            text: lastTranscript.assistant_text,
            timestamp: new Date(),
        }]);

    }, [lastTranscript]);
    // Play audio response when received
    useEffect(() => {
        if (!lastResponse) return;

        const handleResponse = async () => {
            try {
                // Play the audio
                await playAudioBlob(lastResponse);
                console.log('✅ Audio playback complete');
                setIsProcessing(false);
            } catch (error) {
                console.error('Playback error:', error);
                setIsProcessing(false);
            }
        };

        handleResponse();
    }, [lastResponse]);

    return (
        <div className="min-h-screen bg-linear-to-br from-blue-50 to-purple-50 p-8">
            <div className="max-w-4xl mx-auto">
                {/* Header */}
                <div className="text-center mb-12">
                    <h1 className="text-4xl font-bold mb-2 bg-linear-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                        Voice Conversation
                    </h1>
                    <p className="text-gray-600">Speak naturally and get intelligent responses</p>
                </div>

                {/* Two Column Layout */}
                <div className="grid md:grid-cols-2 gap-8">
                    {/* Left: Recording Controls */}
                    <div className="bg-white rounded-2xl shadow-xl p-8 flex items-center justify-center">
                        <VoiceRecorder
                            isRecording={isRecording}
                            isProcessing={isProcessing}
                            isConnected={isConnected}
                            onStartRecording={handleStartRecording}
                            onStopRecording={handleStopRecording}
                            error={error}
                        />
                    </div>

                    {/* Right: Conversation History */}
                    <div className="bg-white rounded-2xl shadow-xl p-8">
                        <h2 className="text-xl font-semibold mb-4 text-gray-800">Conversation</h2>
                        <ConversationDisplay messages={messages} />
                    </div>
                </div>
            </div>
        </div>
    );
}
