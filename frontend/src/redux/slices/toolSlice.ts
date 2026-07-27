/**
 * Redux slice for managing LangGraph tool execution state.
 * Displays real-time tool logs in the ToolExecutionLog component.
 */
import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { ToolLog, ToolState, ToolStatus } from '@/types';

const generateId = () => Math.random().toString(36).substring(2) + Date.now().toString(36);

const initialState: ToolState = {
  logs: [],
  activeToolName: null,
  isExecuting: false,
};

const toolSlice = createSlice({
  name: 'tool',
  initialState,
  reducers: {
    /** Record that a tool has started executing. */
    toolStarted(state, action: PayloadAction<{ tool_name: string; input: string }>) {
      const log: ToolLog = {
        id: generateId(),
        tool_name: action.payload.tool_name,
        status: 'running',
        input_summary: action.payload.input || 'Processing...',
        output_summary: '',
        timestamp: new Date().toISOString(),
      };
      state.logs.unshift(log);   // Add to front for most-recent-first display
      state.activeToolName = action.payload.tool_name;
      state.isExecuting = true;

      // Keep only last 20 logs
      if (state.logs.length > 20) {
        state.logs = state.logs.slice(0, 20);
      }
    },

    /** Record that a tool has finished executing. */
    toolCompleted(state, action: PayloadAction<{
      tool_name: string;
      output: string;
      status: ToolStatus;
    }>) {
      const log = state.logs.find(
        l => l.tool_name === action.payload.tool_name && l.status === 'running'
      );
      if (log) {
        log.status = action.payload.status;
        log.output_summary = action.payload.output?.substring(0, 200) || '';
      }
      state.activeToolName = null;
      state.isExecuting = false;
    },

    /** Clear all tool logs. */
    clearLogs(state) {
      state.logs = [];
      state.activeToolName = null;
      state.isExecuting = false;
    },
  },
});

export const { toolStarted, toolCompleted, clearLogs } = toolSlice.actions;
export default toolSlice.reducer;
