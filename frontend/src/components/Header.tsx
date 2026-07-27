/**
 * Header component — CRM application header with branding and actions.
 */
import { Brain, Save, RefreshCw, CheckCircle, AlertCircle } from 'lucide-react';
import { useDispatch, useSelector } from 'react-redux';
import { RootState, AppDispatch } from '@/redux/store';
import { resetForm } from '@/redux/slices/interactionSlice';
import { clearChat } from '@/redux/slices/chatSlice';
import { clearLogs } from '@/redux/slices/toolSlice';
import { interactionApi } from '@/services/api';
import { setSaving, setInteractionSaved } from '@/redux/slices/interactionSlice';
import { useState } from 'react';

export default function Header() {
  const dispatch = useDispatch<AppDispatch>();
  const { formData, isSaving, hasUnsavedChanges, savedInteractionId } = useSelector(
    (state: RootState) => state.interaction
  );
  const [saveError, setSaveError] = useState<string | null>(null);
  const [justSaved, setJustSaved] = useState(false);

  const handleSave = async () => {
    if (!formData.hcp_name && !formData.topics_discussed) {
      setSaveError('Please log an interaction first via the AI assistant.');
      setTimeout(() => setSaveError(null), 3000);
      return;
    }
    
    dispatch(setSaving(true));
    setSaveError(null);
    
    try {
      const result = savedInteractionId
        ? await interactionApi.update(savedInteractionId, formData as any)
        : await interactionApi.save(formData as any);
      
      dispatch(setInteractionSaved(result.id));
      setJustSaved(true);
      setTimeout(() => setJustSaved(false), 2500);
    } catch (err) {
      setSaveError('Failed to save. Check backend connection.');
      dispatch(setSaving(false));
      setTimeout(() => setSaveError(null), 4000);
    }
  };

  const handleNewInteraction = () => {
    if (hasUnsavedChanges && !window.confirm('Start a new interaction? Unsaved changes will be lost.')) {
      return;
    }
    dispatch(resetForm());
    dispatch(clearChat());
    dispatch(clearLogs());
  };

  return (
    <header className="bg-white border-b border-slate-200 shadow-sm sticky top-0 z-50">
      <div className="max-w-full mx-auto px-6 py-3">
        <div className="flex items-center justify-between">
          
          {/* ── Brand ────────────────────────────────────────── */}
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-primary-600 to-indigo-500 shadow-md">
              <Brain className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-base font-bold text-slate-900 leading-tight">
                AI-First CRM
              </h1>
              <p className="text-[11px] text-slate-500 leading-none">
                HCP Interaction Module
              </p>
            </div>
          </div>

          {/* ── Center breadcrumb ────────────────────────────── */}
          <div className="hidden md:flex items-center gap-2 text-sm text-slate-500">
            <span className="text-slate-400">CRM</span>
            <span className="text-slate-300">/</span>
            <span className="text-slate-400">HCP Interactions</span>
            <span className="text-slate-300">/</span>
            <span className="font-medium text-slate-700">Log Interaction</span>
          </div>

          {/* ── Actions ──────────────────────────────────────── */}
          <div className="flex items-center gap-2.5">
            
            {/* Status indicators */}
            {saveError && (
              <div className="flex items-center gap-1.5 text-xs text-red-600 bg-red-50 px-3 py-1.5 rounded-lg border border-red-200 animate-fade-in">
                <AlertCircle className="w-3.5 h-3.5" />
                {saveError}
              </div>
            )}
            
            {justSaved && (
              <div className="flex items-center gap-1.5 text-xs text-emerald-700 bg-emerald-50 px-3 py-1.5 rounded-lg border border-emerald-200 animate-fade-in">
                <CheckCircle className="w-3.5 h-3.5" />
                Saved successfully!
              </div>
            )}

            {hasUnsavedChanges && !justSaved && !saveError && (
              <span className="text-xs text-amber-600 bg-amber-50 px-2.5 py-1 rounded-lg border border-amber-200">
                Unsaved changes
              </span>
            )}

            {/* New Interaction button */}
            <button
              onClick={handleNewInteraction}
              className="btn-secondary text-xs"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              New Interaction
            </button>

            {/* Save button */}
            <button
              onClick={handleSave}
              disabled={isSaving}
              className="btn-primary text-xs"
            >
              {isSaving ? (
                <>
                  <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Saving...
                </>
              ) : (
                <>
                  <Save className="w-3.5 h-3.5" />
                  {savedInteractionId ? 'Update' : 'Save Interaction'}
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
