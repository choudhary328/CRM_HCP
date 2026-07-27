/**
 * LogInteraction page — main split-screen layout.
 * Left 70%: InteractionForm | Right 30%: ChatPanel
 */
import InteractionForm from '@/components/InteractionForm';
import ChatPanel from '@/components/ChatPanel';

export default function LogInteraction() {
  return (
    <div className="flex h-full overflow-hidden">
      
      {/* ── Left Panel: HCP Interaction Form (70%) ─────────── */}
      <div className="flex-[70] min-w-0 overflow-hidden border-r border-slate-200">
        <InteractionForm />
      </div>

      {/* ── Right Panel: AI Chat Assistant (30%) ─────────── */}
      <div className="flex-[30] min-w-0 overflow-hidden">
        <ChatPanel />
      </div>
    </div>
  );
}
