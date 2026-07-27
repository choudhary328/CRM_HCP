/**
 * ToolExecutionLog — displays real-time LangGraph tool execution events.
 * Shows which tools ran, their status, and outputs.
 */
import { useSelector } from 'react-redux';
import { RootState } from '@/redux/store';
import { 
  Wrench, 
  CheckCircle2, 
  XCircle, 
  Loader2, 
  ChevronDown,
  ChevronUp,
  Zap
} from 'lucide-react';
import { useState } from 'react';
import clsx from 'clsx';
import { ToolStatus } from '@/types';

const TOOL_COLORS: Record<string, { bg: string; text: string; icon: string }> = {
  log_interaction:       { bg: 'bg-violet-50',  text: 'text-violet-700',  icon: '📋' },
  edit_interaction:      { bg: 'bg-blue-50',    text: 'text-blue-700',    icon: '✏️' },
  summarize_interaction: { bg: 'bg-emerald-50', text: 'text-emerald-700', icon: '📝' },
  recommend_followup:    { bg: 'bg-amber-50',   text: 'text-amber-700',   icon: '🎯' },
  search_hcp:            { bg: 'bg-pink-50',    text: 'text-pink-700',    icon: '🔍' },
};

const TOOL_LABELS: Record<string, string> = {
  log_interaction:       'Log Interaction',
  edit_interaction:      'Edit Interaction',
  summarize_interaction: 'Summarize',
  recommend_followup:    'Recommend Follow-up',
  search_hcp:            'Search HCP',
};

function StatusIcon({ status }: { status: ToolStatus }) {
  if (status === 'running') return <Loader2 className="w-3.5 h-3.5 animate-spin text-blue-500" />;
  if (status === 'success') return <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />;
  return <XCircle className="w-3.5 h-3.5 text-red-500" />;
}

export default function ToolExecutionLog() {
  const { logs, isExecuting } = useSelector((state: RootState) => state.tool);
  const [expanded, setExpanded] = useState(true);
  const [expandedLogId, setExpandedLogId] = useState<string | null>(null);

  if (logs.length === 0 && !isExecuting) {
    return (
      <div className="px-4 py-3 text-center">
        <div className="flex flex-col items-center gap-1.5 text-slate-400">
          <Zap className="w-5 h-5 opacity-40" />
          <p className="text-xs">Tool logs appear here when AI executes tools</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-1.5">
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-4 py-2 hover:bg-slate-50 rounded-lg transition-colors"
      >
        <div className="flex items-center gap-2">
          <Wrench className="w-3.5 h-3.5 text-slate-400" />
          <span className="text-xs font-semibold text-slate-600">Tool Execution Log</span>
          {logs.length > 0 && (
            <span className="inline-flex items-center justify-center w-4 h-4 text-[10px] font-bold rounded-full bg-primary-100 text-primary-700">
              {logs.length}
            </span>
          )}
        </div>
        {expanded ? (
          <ChevronUp className="w-3.5 h-3.5 text-slate-400" />
        ) : (
          <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
        )}
      </button>

      {expanded && (
        <div className="px-3 space-y-1.5 max-h-48 overflow-y-auto">
          {logs.map((log) => {
            const colors = TOOL_COLORS[log.tool_name] || { bg: 'bg-slate-50', text: 'text-slate-700', icon: '⚙️' };
            const label = TOOL_LABELS[log.tool_name] || log.tool_name;
            const isExpanded = expandedLogId === log.id;

            return (
              <div
                key={log.id}
                className={clsx(
                  'rounded-lg border overflow-hidden transition-all duration-200',
                  log.status === 'running' ? 'border-blue-200 bg-blue-50' :
                  log.status === 'success' ? 'border-emerald-200 bg-emerald-50' :
                  'border-red-200 bg-red-50'
                )}
              >
                <button
                  onClick={() => setExpandedLogId(isExpanded ? null : log.id)}
                  className="w-full flex items-center justify-between px-3 py-2 text-left"
                >
                  <div className="flex items-center gap-2">
                    <span className="text-sm">{colors.icon}</span>
                    <StatusIcon status={log.status} />
                    <span className={clsx('text-xs font-medium', colors.text)}>
                      {label}
                    </span>
                    {log.status === 'running' && (
                      <span className="text-[10px] text-blue-500 animate-pulse">executing...</span>
                    )}
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span className="text-[10px] text-slate-400">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                    {log.output_summary && (
                      isExpanded 
                        ? <ChevronUp className="w-3 h-3 text-slate-400" />
                        : <ChevronDown className="w-3 h-3 text-slate-400" />
                    )}
                  </div>
                </button>

                {/* Expanded output */}
                {isExpanded && log.output_summary && (
                  <div className="px-3 pb-2 border-t border-white/60">
                    <p className="text-[11px] text-slate-600 mt-1.5 leading-relaxed">
                      {log.output_summary}
                    </p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
