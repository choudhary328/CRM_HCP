/**
 * ChatPanel — Right panel (30% width).
 * AI Assistant chat interface with streaming responses, tool logs, and quick prompts.
 */
import { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import clsx from 'clsx';
import {
  Send, Bot, User, Sparkles, ChevronDown,
  Lightbulb, Search, PenLine, FileText, Star
} from 'lucide-react';
import { RootState, AppDispatch } from '@/redux/store';
import { sendChatMessage } from '@/services/chatService';
import TypingIndicator from './TypingIndicator';
import ToolExecutionLog from './ToolExecutionLog';

// ── Quick Prompt Chips ─────────────────────────────────────────────────────────

const QUICK_PROMPTS = [
  {
    icon: <PenLine className="w-3 h-3" />,
    label: 'Log Example',
    prompt: 'Today I met Dr. Smith at City Hospital. We discussed Product X efficacy and safety data. The sentiment was very positive. I shared clinical study brochures and product samples.',
  },
  {
    icon: <Star className="w-3 h-3" />,
    label: 'Edit Sentiment',
    prompt: 'Change sentiment to negative',
  },
  {
    icon: <FileText className="w-3 h-3" />,
    label: 'Summarize',
    prompt: 'Generate a professional CRM summary of this interaction',
  },
  {
    icon: <Lightbulb className="w-3 h-3" />,
    label: 'Follow-ups',
    prompt: 'What follow-up actions do you recommend based on this interaction?',
  },
  {
    icon: <Search className="w-3 h-3" />,
    label: 'Search HCP',
    prompt: 'Show me Dr. Smith\'s profile and previous interactions',
  },
];

// ── Message Bubble ─────────────────────────────────────────────────────────────

function MessageBubble({
  role,
  content,
  isStreaming,
  toolsUsed,
}: {
  role: 'user' | 'assistant';
  content: string;
  isStreaming?: boolean;
  toolsUsed?: string[];
}) {
  const isUser = role === 'user';

  // Simple markdown-like rendering
  const renderContent = (text: string) => {
    const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
    return parts.map((part, i) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={i}>{part.slice(2, -2)}</strong>;
      }
      if (part.startsWith('*') && part.endsWith('*')) {
        return <em key={i}>{part.slice(1, -1)}</em>;
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return <code key={i} className="px-1 py-0.5 bg-slate-100 rounded text-[11px] font-mono">{part.slice(1, -1)}</code>;
      }
      // Handle line breaks
      return <span key={i}>{part.split('\n').map((line, j) => (
        <span key={j}>{line}{j < part.split('\n').length - 1 && <br />}</span>
      ))}</span>;
    });
  };

  return (
    <div className={clsx(
      'flex gap-2 animate-slide-up',
      isUser ? 'flex-row-reverse' : 'flex-row'
    )}>
      {/* Avatar */}
      <div className={clsx(
        'flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center',
        isUser
          ? 'bg-primary-600 text-white'
          : 'bg-gradient-to-br from-indigo-500 to-violet-600 text-white'
      )}>
        {isUser
          ? <User className="w-3.5 h-3.5" />
          : <Bot className="w-3.5 h-3.5" />}
      </div>

      {/* Bubble */}
      <div className={clsx(
        'max-w-[85%] flex flex-col gap-1.5',
        isUser ? 'items-end' : 'items-start'
      )}>
        {/* Tool badges */}
        {toolsUsed && toolsUsed.length > 0 && (
          <div className="flex flex-wrap gap-1">
            {toolsUsed.map((tool) => (
              <span key={tool} className="inline-flex items-center gap-1 px-2 py-0.5 text-[10px] font-semibold rounded-full bg-violet-100 text-violet-700 border border-violet-200">
                <Sparkles className="w-2.5 h-2.5" />
                {tool.replace(/_/g, ' ')}
              </span>
            ))}
          </div>
        )}

        <div className={clsx(
          'px-4 py-2.5 rounded-2xl text-sm leading-relaxed',
          isUser
            ? 'rounded-br-sm bg-primary-600 text-white'
            : 'rounded-bl-sm bg-white border border-slate-200 text-slate-800 shadow-sm'
        )}>
          {renderContent(content)}
          {isStreaming && (
            <span className="inline-block w-0.5 h-3.5 bg-primary-500 ml-0.5 align-middle animate-blink" />
          )}
        </div>
      </div>
    </div>
  );
}

// ── Main ChatPanel ─────────────────────────────────────────────────────────────

export default function ChatPanel() {
  const dispatch = useDispatch<AppDispatch>();
  const { messages, isTyping, sessionId, error } = useSelector(
    (state: RootState) => state.chat
  );
  const formData = useSelector((state: RootState) => state.interaction.formData);

  const [input, setInput] = useState('');
  const [showScrollBtn, setShowScrollBtn] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  // Detect scroll position for scroll-to-bottom button
  const handleScroll = () => {
    const container = messagesContainerRef.current;
    if (!container) return;
    const isNearBottom = container.scrollHeight - container.scrollTop - container.clientHeight < 100;
    setShowScrollBtn(!isNearBottom);
  };

  // Auto-resize textarea
  useEffect(() => {
    const ta = textareaRef.current;
    if (ta) {
      ta.style.height = 'auto';
      ta.style.height = Math.min(ta.scrollHeight, 120) + 'px';
    }
  }, [input]);

  const handleSend = async () => {
    const msg = input.trim();
    if (!msg || isTyping) return;

    setInput('');
    if (textareaRef.current) textareaRef.current.style.height = 'auto';

    await sendChatMessage(msg, formData, sessionId, dispatch);
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleQuickPrompt = (prompt: string) => {
    if (isTyping) return;
    setInput(prompt);
    textareaRef.current?.focus();
  };

  return (
    <div className="flex flex-col h-full bg-white border-l border-slate-200">
      
      {/* ── Panel Header ─────────────────────────────────────── */}
      <div className="flex-shrink-0 px-4 py-3.5 border-b border-slate-100 bg-gradient-to-r from-indigo-50 to-violet-50">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-md">
            <Bot className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-slate-900">AI Assistant</h3>
            <p className="text-[10px] text-slate-500">
              Powered by Groq · gemma2-9b-it · LangGraph
            </p>
          </div>
          <div className="ml-auto flex items-center gap-1">
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-[10px] text-emerald-600 font-medium">Online</span>
          </div>
        </div>
      </div>

      {/* ── Messages Area ─────────────────────────────────────── */}
      <div
        ref={messagesContainerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto px-4 py-4 space-y-3 scroll-smooth"
      >
        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            role={msg.role as "user" | "assistant"}
            content={msg.content}
            isStreaming={msg.isStreaming}
            toolsUsed={msg.toolsUsed}
          />
        ))}

        {/* Typing indicator */}
        {isTyping && messages[messages.length - 1]?.content === '' && (
          <TypingIndicator />
        )}

        {/* Error */}
        {error && (
          <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2 animate-fade-in">
            ⚠️ {error}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Scroll to bottom button */}
      {showScrollBtn && (
        <button
          onClick={() => messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })}
          className="absolute bottom-40 right-8 w-8 h-8 bg-white border border-slate-200 rounded-full shadow-lg flex items-center justify-center hover:bg-slate-50 transition-all animate-fade-in"
        >
          <ChevronDown className="w-4 h-4 text-slate-600" />
        </button>
      )}

      {/* ── Tool Execution Log ────────────────────────────────── */}
      <div className="flex-shrink-0 border-t border-slate-100 py-2">
        <ToolExecutionLog />
      </div>

      {/* ── Quick Prompts ─────────────────────────────────────── */}
      <div className="flex-shrink-0 px-3 pb-2">
        <div className="flex gap-1.5 overflow-x-auto pb-1">
          {QUICK_PROMPTS.map((qp) => (
            <button
              key={qp.label}
              onClick={() => handleQuickPrompt(qp.prompt)}
              disabled={isTyping}
              className={clsx(
                'flex-shrink-0 flex items-center gap-1.5 px-2.5 py-1.5 rounded-full text-[11px] font-medium',
                'border border-slate-200 bg-white text-slate-600',
                'hover:bg-indigo-50 hover:border-indigo-300 hover:text-indigo-700',
                'transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed'
              )}
            >
              {qp.icon}
              {qp.label}
            </button>
          ))}
        </div>
      </div>

      {/* ── Input Area ───────────────────────────────────────── */}
      <div className="flex-shrink-0 px-3 pb-3">
        <div className={clsx(
          'flex items-end gap-2 bg-white border rounded-2xl px-3 py-2',
          'transition-all duration-200 shadow-sm',
          isTyping
            ? 'border-primary-200 ring-2 ring-primary-100'
            : 'border-slate-200 hover:border-slate-300 focus-within:border-primary-300 focus-within:ring-2 focus-within:ring-primary-100'
        )}>
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Describe interaction... (Enter to send, Shift+Enter for newline)"
            disabled={isTyping}
            rows={1}
            className="flex-1 resize-none bg-transparent text-sm text-slate-800 placeholder-slate-400 outline-none leading-relaxed py-1 max-h-[120px]"
          />

          {/* Send button */}
          <button
            onClick={handleSend}
            disabled={!input.trim() || isTyping}
            className={clsx(
              'flex-shrink-0 w-9 h-9 rounded-xl flex items-center justify-center',
              'transition-all duration-150',
              input.trim() && !isTyping
                ? 'bg-primary-600 text-white hover:bg-primary-700 shadow-md hover:shadow-lg'
                : 'bg-slate-100 text-slate-400 cursor-not-allowed'
            )}
          >
            {isTyping ? (
              <div className="w-4 h-4 border-2 border-slate-400 border-t-transparent rounded-full animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
          </button>
        </div>
        <p className="text-[10px] text-slate-400 mt-1.5 text-center">
          5 LangGraph tools • Auto-fills form • Press Enter to send
        </p>
      </div>
    </div>
  );
}
