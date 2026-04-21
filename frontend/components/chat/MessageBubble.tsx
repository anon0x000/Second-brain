"use client";

export interface Message {
  role: "user" | "assistant";
  content: string;
  streaming?: boolean;
}

function renderMarkdown(text: string) {
  // Minimal inline markdown: bold, links, code, line breaks
  const lines = text.split("\n");
  return lines.map((line, i) => {
    // Heading
    if (line.startsWith("### ")) return <h3 key={i} className="font-semibold text-sm mt-2 mb-0.5">{line.slice(4)}</h3>;
    if (line.startsWith("## ")) return <h2 key={i} className="font-semibold text-sm mt-3 mb-1">{line.slice(3)}</h2>;
    if (line.startsWith("# ")) return <h1 key={i} className="font-bold text-base mt-3 mb-1">{line.slice(2)}</h1>;
    // Bullet
    if (line.startsWith("- ") || line.startsWith("* ")) {
      return <li key={i} className="ml-4 list-disc">{inlineFormat(line.slice(2))}</li>;
    }
    // Empty line → spacer
    if (line.trim() === "") return <div key={i} className="h-2" />;
    return <p key={i} className="leading-relaxed">{inlineFormat(line)}</p>;
  });
}

function inlineFormat(text: string): React.ReactNode[] {
  // Split on **bold**, `code`, and [text](url)
  const parts: React.ReactNode[] = [];
  const regex = /(\*\*(.+?)\*\*|`(.+?)`|\[(.+?)\]\((.+?)\))/g;
  let last = 0;
  let match;
  while ((match = regex.exec(text)) !== null) {
    if (match.index > last) parts.push(text.slice(last, match.index));
    if (match[2]) parts.push(<strong key={match.index}>{match[2]}</strong>);
    else if (match[3]) parts.push(<code key={match.index} className="bg-gray-200 rounded px-1 text-xs font-mono">{match[3]}</code>);
    else if (match[4]) parts.push(<a key={match.index} href={match[5]} className="text-indigo-600 hover:underline">{match[4]}</a>);
    last = match.index + match[0].length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return parts;
}

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? "bg-indigo-600 text-white rounded-br-sm"
            : "bg-gray-100 text-gray-900 rounded-bl-sm"
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap">{message.content}</p>
        ) : (
          <div>
            {renderMarkdown(message.content)}
            {message.streaming && (
              <span className="inline-block w-1.5 h-4 bg-gray-400 animate-pulse ml-0.5 align-middle" />
            )}
          </div>
        )}
      </div>
    </div>
  );
}
