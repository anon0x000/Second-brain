import { ChatInterface } from "@/components/chat/ChatInterface";

export default function ChatPage() {
  return (
    <div className="flex flex-col h-full">
      <div className="px-6 py-4 border-b border-gray-200 shrink-0">
        <h1 className="text-lg font-semibold text-gray-900">AI Tutor</h1>
        <p className="text-xs text-gray-400 mt-0.5">
          Answers are grounded in your own notes. Index notes first via the retrieval API.
        </p>
      </div>
      <div className="flex-1 overflow-hidden">
        <ChatInterface />
      </div>
    </div>
  );
}
