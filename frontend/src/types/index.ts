/**
 * TypeScript type definitions for AI-First CRM HCP Module.
 * Single source of truth for all domain types.
 */

// ── Form Data Types ────────────────────────────────────────────────────────────

export type SentimentType = 'positive' | 'neutral' | 'negative';
export type InteractionType = 'Meeting' | 'Phone Call' | 'Email' | 'Video Call' | 'Conference';

export interface FormData {
  hcp_name: string | null;
  interaction_type: InteractionType | null;
  interaction_date: string | null;       // ISO date: YYYY-MM-DD
  interaction_time: string | null;       // HH:MM
  attendees: string[];
  topics_discussed: string | null;
  materials_shared: string[];
  samples_distributed: string[];
  sentiment: SentimentType | null;
  outcomes: string | null;
  follow_up_actions: string | null;
}

export const EMPTY_FORM_DATA: FormData = {
  hcp_name: null,
  interaction_type: null,
  interaction_date: null,
  interaction_time: null,
  attendees: [],
  topics_discussed: null,
  materials_shared: [],
  samples_distributed: [],
  sentiment: null,
  outcomes: null,
  follow_up_actions: null,
};

// ── Chat Types ─────────────────────────────────────────────────────────────────

export type MessageRole = 'user' | 'assistant' | 'system';

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: string;
  isStreaming?: boolean;
  toolsUsed?: string[];
}

// ── Tool / SSE Event Types ──────────────────────────────────────────────────────

export type SSEEventType = 
  | 'token'
  | 'tool_start'
  | 'tool_end'
  | 'form_update'
  | 'state_sync'
  | 'done'
  | 'error';

export interface SSEEvent {
  type: SSEEventType;
  content?: string;
  tool_name?: string;
  input?: string;
  output?: string;
  form_data?: Partial<FormData>;
  message?: string;
  timestamp?: string;
}

export type ToolStatus = 'running' | 'success' | 'error';

export interface ToolLog {
  id: string;
  tool_name: string;
  status: ToolStatus;
  input_summary: string;
  output_summary: string;
  timestamp: string;
}

// ── Redux State Types ───────────────────────────────────────────────────────────

export interface InteractionState {
  formData: FormData;
  isSaving: boolean;
  savedInteractionId: number | null;
  lastUpdatedFields: string[];      // Fields updated in the last AI operation
  hasUnsavedChanges: boolean;
}

export interface ChatState {
  messages: ChatMessage[];
  isTyping: boolean;
  streamingMessageId: string | null;
  sessionId: string;
  error: string | null;
}

export interface ToolState {
  logs: ToolLog[];
  activeToolName: string | null;
  isExecuting: boolean;
}

// ── API Types ──────────────────────────────────────────────────────────────────

export interface ChatRequest {
  message: string;
  session_id?: string;
  current_form_data?: Partial<FormData>;
}

export interface InteractionSaveRequest {
  form_data: FormData;
}

export interface InteractionSaveResponse {
  id: number;
  form_data: FormData;
  created_at: string;
}

// ── HCP Profile ────────────────────────────────────────────────────────────────

export interface HCPProfile {
  id: number;
  name: string;
  specialty: string;
  hospital: string;
  email: string;
  phone: string;
  notes?: string;
  previous_meetings: number;
  last_interaction: string;
  interaction_history?: Array<{
    date: string;
    type: string;
    sentiment: string;
    topics: string;
  }>;
}

// ── Follow-up Recommendation ───────────────────────────────────────────────────

export interface FollowUpRecommendation {
  priority: 'high' | 'medium' | 'low';
  action: string;
  timeline: string;
  rationale: string;
}
