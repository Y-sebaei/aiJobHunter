"use client";
import { useState } from "react";

export default function CoverLetter({ initial }: { initial: string }) {
  const [text, setText] = useState(initial);
  const [copied, setCopied] = useState(false);

  async function copy() {
    await navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="space-y-3">
      <p className="text-sm text-gray-400 font-medium">AI-drafted cover letter — edit before sending</p>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={10}
        className="w-full bg-gray-900 border border-gray-700 rounded-lg p-3 text-sm text-gray-200
                   focus:outline-none focus:border-emerald-500 resize-y"
      />
      <button
        onClick={copy}
        className="bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium px-4 py-2 rounded-lg"
      >
        {copied ? "Copied ✓" : "Copy to clipboard"}
      </button>
    </div>
  );
}
