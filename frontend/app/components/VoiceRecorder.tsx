// app/components/VoiceRecorder.tsx
'use client';

import { useState, useEffect } from 'react';

interface VoiceRecorderProps {
  isRecording: boolean;
  isProcessing: boolean;
  isConnected: boolean;
  onStartRecording: () => void;
  onStopRecording: () => void;
  error?: string | null;
}

export function VoiceRecorder({
  isRecording,
  isProcessing,
  isConnected,
  onStartRecording,
  onStopRecording,
  error,
}: VoiceRecorderProps) {
  const [recordingDuration, setRecordingDuration] = useState(0);

  // Timer for recording duration
  useEffect(() => {
    if (!isRecording) {
      setRecordingDuration(0);
      return;
    }

    const interval = setInterval(() => {
      setRecordingDuration(prev => prev + 1);
    }, 1000);

    return () => clearInterval(interval);
  }, [isRecording]);

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="flex flex-col items-center gap-6">
      {/* Connection Status */}
      <div className="flex items-center gap-2">
        <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
        <span className="text-sm text-gray-600">
          {isConnected ? 'Connected' : 'Disconnected'}
        </span>
      </div>

      {/* Recording Button */}
      <button
        onClick={isRecording ? onStopRecording : onStartRecording}
        disabled={!isConnected || isProcessing}
        className={`
          relative w-32 h-32 rounded-full font-semibold text-white text-lg
          transition-all shadow-lg hover:shadow-xl
          disabled:opacity-50 disabled:cursor-not-allowed
          ${isRecording 
            ? 'bg-red-500 hover:bg-red-600 animate-pulse' 
            : 'bg-blue-500 hover:bg-blue-600'
          }
        `}
      >
        {isProcessing ? (
          <div className="flex flex-col items-center">
            <div className="w-8 h-8 border-4 border-white border-t-transparent rounded-full animate-spin mb-2" />
            <span className="text-sm">Processing...</span>
          </div>
        ) : (
          <>
            <div className="text-4xl mb-1">
              {isRecording ? '⏹' : '🎤'}
            </div>
            <div className="text-xs">
              {isRecording ? 'Stop' : 'Record'}
            </div>
          </>
        )}
      </button>

      {/* Recording Duration */}
      {isRecording && (
        <div className="text-2xl font-mono text-gray-700">
          {formatDuration(recordingDuration)}
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="px-4 py-2 bg-red-50 text-red-700 rounded-lg text-sm">
          {error}
        </div>
      )}

      {/* Instructions */}
      {!isRecording && !isProcessing && (
        <p className="text-center text-gray-500 text-sm max-w-xs">
          Click the microphone to start speaking. Click again when you're done.
        </p>
      )}
    </div>
  );
}