// app/page.tsx
import Link from 'next/link';

export default function HomePage() {
  return (
    <div className="min-h-screen bg-linear-to-br from-blue-50 to-purple-50 flex items-center justify-center p-8">
      <div className="max-w-2xl text-center">
        <h1 className="text-6xl font-bold mb-6 bg-linear-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
          Voice Thought Assistant
        </h1>
        
        <p className="text-xl text-gray-700 mb-8">
          Think out loud. Get intelligent feedback. All through voice.
        </p>
        
        <Link 
          href="/voice"
          className="inline-block bg-blue-600 hover:bg-blue-700 text-white font-semibold text-lg px-8 py-4 rounded-lg transition-all shadow-lg hover:shadow-xl"
        >
          Start Conversation →
        </Link>
      </div>
    </div>
  );
}
