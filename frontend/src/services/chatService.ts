/**
 * SSE-based chat service.
 * Consumes the FastAPI /api/v1/chat SSE stream and dispatches Redux actions.
 * This is the critical bridge between the AI backend and the React UI.
 */
import { AppDispatch } from '@/redux/store';
import { FormData, SSEEvent } from '@/types';
import {
  addUserMessage,
  startStreamingMessage,
  appendToken,
  finalizeStreamingMessage,
  addToolToCurrentMessage,
  setError,
} from '@/redux/slices/chatSlice';
import {
  updateInteraction,
  patchInteraction,
} from '@/redux/slices/interactionSlice';
import {
  toolStarted,
  toolCompleted,
} from '@/redux/slices/toolSlice';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * Send a chat message and stream the AI response via SSE.
 *
 * This function:
 * 1. Adds the user message to chat history
 * 2. Opens an SSE connection to the backend
 * 3. Processes each event:
 *    - tool_start → dispatches toolStarted
 *    - tool_end   → dispatches toolCompleted
 *    - form_update → dispatches updateInteraction (AUTO-FILLS FORM)
 *    - token       → dispatches appendToken (streams text)
 *    - done        → finalizes the message
 *    - error       → dispatches setError
 *
 * @param message - User's natural language input
 * @param currentFormData - Current form state for context
 * @param sessionId - Session identifier
 * @param dispatch - Redux dispatch function
 */
export async function sendChatMessage(
  message: string,
  currentFormData: Partial<FormData>,
  sessionId: string,
  dispatch: AppDispatch
): Promise<void> {
  // 1. Add user message to chat
  dispatch(addUserMessage(message));

  // 2. Start a new streaming AI message placeholder
  dispatch(startStreamingMessage());

  try {
    // 3. POST to the chat endpoint (SSE response)
    const response = await fetch(`${API_BASE}/api/v1/chat/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
        'Cache-Control': 'no-cache',
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
        current_form_data: currentFormData,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Server error ${response.status}: ${errorText}`);
    }

    if (!response.body) {
      throw new Error('No response body received');
    }

    // 4. Process the SSE stream
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      
      if (done) {
        dispatch(finalizeStreamingMessage());
        break;
      }

      // Accumulate chunks into buffer (handles partial SSE messages)
      buffer += decoder.decode(value, { stream: true });

      // Process complete SSE messages (split by double newline)
      const parts = buffer.split('\n\n');
      buffer = parts.pop() || '';  // Keep the incomplete part

      for (const part of parts) {
        const lines = part.trim().split('\n');
        
        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          
          const jsonStr = line.slice(6);  // Remove "data: " prefix
          
          try {
            const event: SSEEvent = JSON.parse(jsonStr);
            processSSEEvent(event, dispatch);
          } catch {
            // Skip malformed events
            console.warn('[SSE] Failed to parse event:', jsonStr);
          }
        }
      }
    }

  } catch (err) {
    const errorMessage = err instanceof Error ? err.message : 'Connection failed';
    console.error('[ChatService] Error:', errorMessage);
    dispatch(setError(errorMessage));
    dispatch(finalizeStreamingMessage());
  }
}


/**
 * Process a single SSE event and dispatch the appropriate Redux action.
 */
function processSSEEvent(event: SSEEvent, dispatch: AppDispatch): void {
  switch (event.type) {
    
    case 'token':
      // Stream a token to the chat bubble
      if (event.content) {
        dispatch(appendToken(event.content));
      }
      break;

    case 'tool_start':
      // Show tool execution starting in the logs
      if (event.tool_name) {
        dispatch(toolStarted({
          tool_name: event.tool_name,
          input: event.input || 'Processing...',
        }));
        dispatch(addToolToCurrentMessage(event.tool_name));
      }
      break;

    case 'tool_end':
      // Mark tool as completed in logs
      if (event.tool_name) {
        dispatch(toolCompleted({
          tool_name: event.tool_name,
          output: event.output || '',
          status: 'success',
        }));
      }
      break;

    case 'form_update':
      // ⭐ CRITICAL: Auto-fill the form from tool output
      if (event.form_data) {
        console.log('[SSE] Form update received:', Object.keys(event.form_data));
        dispatch(updateInteraction(event.form_data));
      }
      break;

    case 'state_sync':
      // Secondary form sync from graph state_update node
      if (event.form_data) {
        dispatch(patchInteraction(event.form_data));
      }
      break;

    case 'done':
      // Stream complete
      dispatch(finalizeStreamingMessage());
      break;

    case 'error':
      // Handle stream error
      dispatch(setError(event.message || 'An error occurred'));
      dispatch(finalizeStreamingMessage());
      break;

    default:
      // Unknown event type — ignore
      break;
  }
}
