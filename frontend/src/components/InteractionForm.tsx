/**
 * InteractionForm — Left panel (70% width).
 * Displays all HCP interaction fields. ALL updates come from AI tools.
 * Manual editing is intentionally disabled (read-only appearance).
 * Fields highlight with animation when updated by AI.
 */
import { useSelector, useDispatch } from 'react-redux';
import { useEffect, useRef } from 'react';
import clsx from 'clsx';
import {
  User, Calendar, Clock, Users, MessageSquare,
  FileText, Package, Heart, Target, ArrowRight,
  Lock, Sparkles, PlusCircle, XCircle
} from 'lucide-react';
import { RootState, AppDispatch } from '@/redux/store';
import { clearUpdatedFields } from '@/redux/slices/interactionSlice';
import { FormData, SentimentType, InteractionType } from '@/types';

// ── Subcomponents ──────────────────────────────────────────────────────────────

interface FieldProps {
  label: string;
  icon: React.ReactNode;
  isUpdated: boolean;
  children: React.ReactNode;
}

function FormField({ label, icon, isUpdated, children }: FieldProps) {
  return (
    <div className={clsx(
      'relative rounded-xl p-3.5 border transition-all duration-300',
      isUpdated
        ? 'border-primary-300 bg-primary-50 shadow-sm'
        : 'border-slate-100 bg-white hover:border-slate-200'
    )}>
      {/* AI updated badge */}
      {isUpdated && (
        <div className="absolute -top-2 right-3 flex items-center gap-1 px-2 py-0.5 bg-primary-600 text-white text-[10px] font-semibold rounded-full animate-fade-in">
          <Sparkles className="w-2.5 h-2.5" />
          AI Updated
        </div>
      )}
      <label className={clsx(
        'flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide mb-2',
        isUpdated ? 'text-primary-700' : 'text-slate-500'
      )}>
        <span className={isUpdated ? 'text-primary-500' : 'text-slate-400'}>
          {icon}
        </span>
        {label}
        <Lock className="w-2.5 h-2.5 ml-auto text-slate-300" />
      </label>
      {children}
    </div>
  );
}

function EmptyFieldPlaceholder({ text }: { text: string }) {
  return (
    <div className="flex items-center gap-2 py-1">
      <div className="flex-1 h-px bg-dashed bg-slate-200" />
      <span className="text-xs text-slate-400 italic">{text}</span>
      <div className="flex-1 h-px bg-slate-200" />
    </div>
  );
}

function TagList({ items, emptyText }: { items: string[]; emptyText: string }) {
  if (!items || items.length === 0) {
    return <EmptyFieldPlaceholder text={emptyText} />;
  }
  return (
    <div className="flex flex-wrap gap-1.5">
      {items.map((item, i) => (
        <span key={i} className="tag animate-fade-in">
          {item}
        </span>
      ))}
    </div>
  );
}

function SentimentDisplay({ value }: { value: SentimentType | null }) {
  const sentiments: Array<{ key: SentimentType; label: string; emoji: string; classes: string }> = [
    { key: 'positive', label: 'Positive', emoji: '😊', classes: 'sentiment-positive' },
    { key: 'neutral',  label: 'Neutral',  emoji: '😐', classes: 'sentiment-neutral'  },
    { key: 'negative', label: 'Negative', emoji: '😞', classes: 'sentiment-negative' },
  ];

  if (!value) {
    return <EmptyFieldPlaceholder text="Awaiting AI analysis" />;
  }

  return (
    <div className="flex gap-2">
      {sentiments.map(({ key, label, emoji, classes }) => (
        <div
          key={key}
          className={clsx(
            'flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold border transition-all duration-300',
            value === key
              ? `${classes} border opacity-100 scale-105`
              : 'bg-slate-100 text-slate-400 border-slate-200 opacity-50'
          )}
        >
          <span>{emoji}</span>
          {label}
        </div>
      ))}
    </div>
  );
}

// ── Main Component ─────────────────────────────────────────────────────────────

export default function InteractionForm() {
  const dispatch = useDispatch<AppDispatch>();
  const { formData, lastUpdatedFields } = useSelector(
    (state: RootState) => state.interaction
  );

  // Clear the "AI Updated" badges after 3s
  useEffect(() => {
    if (lastUpdatedFields.length > 0) {
      const timer = setTimeout(() => dispatch(clearUpdatedFields()), 3000);
      return () => clearTimeout(timer);
    }
  }, [lastUpdatedFields, dispatch]);

  const isUpdated = (field: keyof FormData) => lastUpdatedFields.includes(field);

  const interactionTypes: InteractionType[] = [
    'Meeting', 'Phone Call', 'Email', 'Video Call', 'Conference'
  ];

  return (
    <div className="h-full overflow-y-auto bg-slate-50">
      {/* ── Panel Header ─────────────────────────────────────── */}
      <div className="sticky top-0 z-10 bg-white border-b border-slate-200 px-6 py-4 shadow-sm">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-slate-900">Log HCP Interaction</h2>
            <p className="text-xs text-slate-500 mt-0.5 flex items-center gap-1">
              <Sparkles className="w-3 h-3 text-primary-500" />
              AI-powered form — use the chat assistant to fill fields
            </p>
          </div>
          {/* AI Indication */}
          <div className="flex items-center gap-1.5 px-3 py-1.5 bg-primary-50 border border-primary-200 rounded-full">
            <div className="w-1.5 h-1.5 rounded-full bg-primary-500 animate-pulse" />
            <span className="text-[11px] font-semibold text-primary-700">AI Active</span>
          </div>
        </div>
      </div>

      {/* ── Form Fields ───────────────────────────────────────── */}
      <div className="p-5 space-y-3.5">
        
        {/* Row 1: HCP Name + Interaction Type */}
        <div className="grid grid-cols-2 gap-3">
          
          <FormField label="HCP Name" icon={<User className="w-3.5 h-3.5" />} isUpdated={isUpdated('hcp_name')}>
            <div className={clsx(
              'min-h-[2.25rem] flex items-center px-3 rounded-lg text-sm font-medium border',
              formData.hcp_name
                ? 'bg-white text-slate-800 border-slate-200'
                : 'bg-slate-50 text-slate-400 border-slate-100 italic'
            )}>
              {formData.hcp_name || 'Awaiting AI input...'}
            </div>
          </FormField>

          <FormField label="Interaction Type" icon={<MessageSquare className="w-3.5 h-3.5" />} isUpdated={isUpdated('interaction_type')}>
            <div className="flex flex-wrap gap-1.5">
              {interactionTypes.map((type) => (
                <span
                  key={type}
                  className={clsx(
                    'px-2.5 py-1 rounded-full text-xs font-medium border transition-all duration-200',
                    formData.interaction_type === type
                      ? 'bg-primary-600 text-white border-primary-600'
                      : 'bg-slate-100 text-slate-500 border-slate-200'
                  )}
                >
                  {type}
                </span>
              ))}
            </div>
          </FormField>
        </div>

        {/* Row 2: Date + Time */}
        <div className="grid grid-cols-2 gap-3">
          
          <FormField label="Date" icon={<Calendar className="w-3.5 h-3.5" />} isUpdated={isUpdated('interaction_date')}>
            <div className={clsx(
              'min-h-[2.25rem] flex items-center gap-2 px-3 rounded-lg text-sm border',
              formData.interaction_date
                ? 'bg-white text-slate-800 border-slate-200 font-medium'
                : 'bg-slate-50 text-slate-400 border-slate-100 italic'
            )}>
              {formData.interaction_date
                ? new Date(formData.interaction_date + 'T00:00:00').toLocaleDateString('en-US', {
                    weekday: 'short', year: 'numeric', month: 'short', day: 'numeric'
                  })
                : 'Awaiting AI input...'}
            </div>
          </FormField>

          <FormField label="Time" icon={<Clock className="w-3.5 h-3.5" />} isUpdated={isUpdated('interaction_time')}>
            <div className={clsx(
              'min-h-[2.25rem] flex items-center px-3 rounded-lg text-sm border',
              formData.interaction_time
                ? 'bg-white text-slate-800 border-slate-200 font-medium font-mono'
                : 'bg-slate-50 text-slate-400 border-slate-100 italic'
            )}>
              {formData.interaction_time || 'Awaiting AI input...'}
            </div>
          </FormField>
        </div>

        {/* Attendees */}
        <FormField label="Attendees" icon={<Users className="w-3.5 h-3.5" />} isUpdated={isUpdated('attendees')}>
          <TagList items={formData.attendees} emptyText="No attendees extracted yet" />
        </FormField>

        {/* Topics Discussed */}
        <FormField label="Topics Discussed" icon={<MessageSquare className="w-3.5 h-3.5" />} isUpdated={isUpdated('topics_discussed')}>
          {formData.topics_discussed ? (
            <p className="text-sm text-slate-700 leading-relaxed">
              {formData.topics_discussed}
            </p>
          ) : (
            <EmptyFieldPlaceholder text="Topics will appear after AI processes the interaction" />
          )}
        </FormField>

        {/* Materials Shared + Samples */}
        <div className="grid grid-cols-2 gap-3">
          
          <FormField label="Materials Shared" icon={<FileText className="w-3.5 h-3.5" />} isUpdated={isUpdated('materials_shared')}>
            <TagList items={formData.materials_shared} emptyText="None logged" />
          </FormField>

          <FormField label="Samples Distributed" icon={<Package className="w-3.5 h-3.5" />} isUpdated={isUpdated('samples_distributed')}>
            <TagList items={formData.samples_distributed} emptyText="None logged" />
          </FormField>
        </div>

        {/* Sentiment */}
        <FormField label="HCP Sentiment" icon={<Heart className="w-3.5 h-3.5" />} isUpdated={isUpdated('sentiment')}>
          <SentimentDisplay value={formData.sentiment} />
        </FormField>

        {/* Outcomes */}
        <FormField label="Outcomes" icon={<Target className="w-3.5 h-3.5" />} isUpdated={isUpdated('outcomes')}>
          {formData.outcomes ? (
            <p className="text-sm text-slate-700 leading-relaxed">{formData.outcomes}</p>
          ) : (
            <EmptyFieldPlaceholder text="Key outcomes will appear here" />
          )}
        </FormField>

        {/* Follow-up Actions */}
        <FormField label="Follow-up Actions" icon={<ArrowRight className="w-3.5 h-3.5" />} isUpdated={isUpdated('follow_up_actions')}>
          {formData.follow_up_actions ? (
            <p className="text-sm text-slate-700 leading-relaxed">{formData.follow_up_actions}</p>
          ) : (
            <EmptyFieldPlaceholder text="Ask AI for follow-up recommendations" />
          )}
        </FormField>

        {/* Form completeness indicator */}
        <FormCompletenessBar formData={formData} />
      </div>
    </div>
  );
}

// ── Form Completeness Bar ──────────────────────────────────────────────────────

function FormCompletenessBar({ formData }: { formData: FormData }) {
  const fields: (keyof FormData)[] = [
    'hcp_name', 'interaction_type', 'interaction_date', 'topics_discussed',
    'sentiment', 'outcomes', 'follow_up_actions',
  ];
  
  const filled = fields.filter(f => {
    const v = formData[f];
    return v !== null && v !== undefined && v !== '' && !(Array.isArray(v) && v.length === 0);
  }).length;

  const pct = Math.round((filled / fields.length) * 100);
  
  const color = pct < 30 ? 'bg-red-400' : pct < 70 ? 'bg-amber-400' : 'bg-emerald-500';

  return (
    <div className="pt-2 pb-1">
      <div className="flex items-center justify-between mb-1.5">
        <span className="text-xs text-slate-500 font-medium">Form Completion</span>
        <span className={clsx(
          'text-xs font-bold',
          pct < 30 ? 'text-red-500' : pct < 70 ? 'text-amber-600' : 'text-emerald-600'
        )}>
          {pct}%
        </span>
      </div>
      <div className="h-1.5 bg-slate-200 rounded-full overflow-hidden">
        <div
          className={clsx('h-full rounded-full transition-all duration-700 ease-out', color)}
          style={{ width: `${pct}%` }}
        />
      </div>
      {pct < 100 && (
        <p className="text-[10px] text-slate-400 mt-1">
          {filled}/{fields.length} key fields populated by AI
        </p>
      )}
    </div>
  );
}
