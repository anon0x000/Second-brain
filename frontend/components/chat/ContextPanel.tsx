"use client";

import Link from "next/link";

interface RetrievedNote {
  note_id?: string;
  id?: string;
  title?: string;
  deep_link?: string;
  topics?: string[];
  summary?: string;
  content_text?: string;
}

export function ContextPanel({ notes }: { notes: RetrievedNote[] }) {
  if (!notes.length) {
    return (
      <div className="h-full flex flex-col">
        <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-3">
          Retrieved context
        </p>
        <p className="text-xs text-gray-400 mt-4 text-center">
          Ask a question to see which notes the AI references.
        </p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-3">
        Retrieved context · {notes.length} note{notes.length !== 1 ? "s" : ""}
      </p>
      <div className="flex flex-col gap-2 overflow-y-auto">
        {notes.map((note) => {
          const id = note.note_id ?? note.id ?? "";
          const link = note.deep_link ?? `/brain/${id}`;
          const title = note.title ?? "Untitled";
          const snippet = (note.summary ?? note.content_text ?? "").slice(0, 120);
          return (
            <Link
              key={id}
              href={link}
              className="block p-3 rounded-lg border border-gray-200 hover:border-indigo-300 hover:bg-indigo-50 transition-colors group"
            >
              <p className="text-xs font-medium text-gray-800 group-hover:text-indigo-700 truncate">
                {title}
              </p>
              {note.topics && note.topics.length > 0 && (
                <div className="flex flex-wrap gap-1 mt-1">
                  {note.topics.slice(0, 3).map((t) => (
                    <span
                      key={t}
                      className="text-[10px] px-1.5 py-0.5 bg-gray-100 text-gray-500 rounded-full"
                    >
                      {t}
                    </span>
                  ))}
                </div>
              )}
              {snippet && (
                <p className="text-[11px] text-gray-400 mt-1 line-clamp-2">{snippet}</p>
              )}
            </Link>
          );
        })}
      </div>
    </div>
  );
}
