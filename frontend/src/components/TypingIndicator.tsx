/**
 * TypingIndicator — animated dots showing the AI is thinking.
 */
export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-1.5 mr-auto max-w-[90%] px-4 py-3 rounded-2xl rounded-bl-sm bg-white border border-slate-200 shadow-sm animate-fade-in">
      <div className="flex items-center gap-1">
        <span className="ai-thinking-dot" />
        <span className="ai-thinking-dot" />
        <span className="ai-thinking-dot" />
      </div>
      <span className="text-xs text-slate-400 ml-1">AI is thinking...</span>
    </div>
  );
}
