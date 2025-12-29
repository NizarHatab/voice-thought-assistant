// app/components/ConversationDisplay.tsx
'use client';

interface Message {
  id: string;
  type: 'user' | 'assistant';
  text: string;
  timestamp: Date;
}

interface ConversationDisplayProps {
  messages: Message[];
}

export function ConversationDisplay({ messages }: ConversationDisplayProps) {
  if (messages.length === 0) {
    return (
      <div className="text-center text-gray-400 py-12">
        No messages yet. Start speaking to begin!
      </div>
    );
  }

  return (
    <div className="space-y-4 max-h-96 overflow-y-auto">
      {messages.map((message) => (
        <div
          key={message.id}
          className={`p-4 rounded-lg ${
            message.type === 'user'
              ? 'bg-blue-50 ml-8'
              : 'bg-purple-50 mr-8'
          }`}
        >
          <div className="flex items-start gap-3">
            <div className="text-2xl">
              {message.type === 'user' ? '👤' : '🤖'}
            </div>
            <div className="flex-1">
              <p className="text-sm font-semibold text-gray-600 mb-1">
                {message.type === 'user' ? 'You' : 'Assistant'}
              </p>
              <p className="text-gray-800">{message.text}</p>
              <p className="text-xs text-gray-400 mt-1">
                {message.timestamp.toLocaleTimeString()}
              </p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}