/**
 * Redux slice for managing AI Chat Panel state.
 * Handles message history, streaming state, and session management.
 */
import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { ChatMessage, ChatState } from '@/types';

/** Generate a simple unique ID without uuid dependency. */
const generateId = () => Math.random().toString(36).substring(2) + Date.now().toString(36);

const createInitialMessage = (): ChatMessage => ({
  id: generateId(),
  role: 'assistant',
  content: 'Hello! I\'m your AI CRM assistant. Describe your HCP interaction in natural language and I\'ll automatically fill the form for you.\n\n**Try:** *"Today I met Dr. Smith and discussed Product X efficacy. Sentiment was positive and I shared brochures."*',
  timestamp: new Date().toISOString(),
  isStreaming: false,
});

const initialState: ChatState = {
  messages: [createInitialMessage()],
  isTyping: false,
  streamingMessageId: null,
  sessionId: generateId(),
  error: null,
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    /** Add a user message to the chat history. */
    addUserMessage(state, action: PayloadAction<string>) {
      const message: ChatMessage = {
        id: generateId(),
        role: 'user',
        content: action.payload,
        timestamp: new Date().toISOString(),
        isStreaming: false,
      };
      state.messages.push(message);
    },

    /** Start a new streaming AI message (shows typing indicator). */
    startStreamingMessage(state) {
      const messageId = generateId();
      const message: ChatMessage = {
        id: messageId,
        role: 'assistant',
        content: '',
        timestamp: new Date().toISOString(),
        isStreaming: true,
        toolsUsed: [],
      };
      state.messages.push(message);
      state.streamingMessageId = messageId;
      state.isTyping = true;
      state.error = null;
    },

    /** Append a token to the currently streaming message. */
    appendToken(state, action: PayloadAction<string>) {
      if (!state.streamingMessageId) return;
      const message = state.messages.find(m => m.id === state.streamingMessageId);
      if (message) {
        message.content += action.payload;
      }
    },

    /** Mark the streaming message as complete. */
    finalizeStreamingMessage(state) {
      if (!state.streamingMessageId) return;
      const message = state.messages.find(m => m.id === state.streamingMessageId);
      if (message) {
        message.isStreaming = false;
      }
      state.streamingMessageId = null;
      state.isTyping = false;
    },

    /** Add a tool name to the current streaming message's tool list. */
    addToolToCurrentMessage(state, action: PayloadAction<string>) {
      if (!state.streamingMessageId) return;
      const message = state.messages.find(m => m.id === state.streamingMessageId);
      if (message) {
        if (!message.toolsUsed) message.toolsUsed = [];
        if (!message.toolsUsed.includes(action.payload)) {
          message.toolsUsed.push(action.payload);
        }
      }
    },

    /** Set error state and stop streaming. */
    setError(state, action: PayloadAction<string>) {
      state.error = action.payload;
      state.isTyping = false;
      
      // Finalize any in-progress stream with error notice
      if (state.streamingMessageId) {
        const message = state.messages.find(m => m.id === state.streamingMessageId);
        if (message) {
          if (!message.content) {
            message.content = '❌ An error occurred. Please try again.';
          }
          message.isStreaming = false;
        }
        state.streamingMessageId = null;
      }
    },

    /** Clear error state. */
    clearError(state) {
      state.error = null;
    },

    /** Clear all chat messages and start fresh. */
    clearChat(state) {
      state.messages = [createInitialMessage()];
      state.isTyping = false;
      state.streamingMessageId = null;
      state.error = null;
      state.sessionId = generateId();
    },
  },
});

export const {
  addUserMessage,
  startStreamingMessage,
  appendToken,
  finalizeStreamingMessage,
  addToolToCurrentMessage,
  setError,
  clearError,
  clearChat,
} = chatSlice.actions;

export default chatSlice.reducer;
