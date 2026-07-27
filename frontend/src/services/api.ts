/**
 * Axios API client for non-streaming REST endpoints.
 */
import axios from 'axios';
import { FormData, InteractionSaveRequest, InteractionSaveResponse } from '@/types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: `${API_BASE}/api/v1`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ── Interaction API ────────────────────────────────────────────────────────────

export const interactionApi = {
  /** Save a new interaction to the database. */
  save: async (formData: FormData): Promise<InteractionSaveResponse> => {
    const response = await apiClient.post<InteractionSaveResponse>('/interaction/', {
      form_data: formData,
    });
    return response.data;
  },

  /** Get a specific interaction by ID. */
  get: async (id: number): Promise<InteractionSaveResponse> => {
    const response = await apiClient.get<InteractionSaveResponse>(`/interaction/${id}`);
    return response.data;
  },

  /** Update an existing interaction. */
  update: async (id: number, formData: FormData): Promise<InteractionSaveResponse> => {
    const response = await apiClient.put<InteractionSaveResponse>(`/interaction/${id}`, {
      form_data: formData,
    });
    return response.data;
  },
};

// ── HCP API ────────────────────────────────────────────────────────────────────

export const hcpApi = {
  /** Search for HCPs by name or identifier. */
  search: async (query: string) => {
    const response = await apiClient.get('/hcp/search', { params: { q: query } });
    return response.data;
  },

  /** List all HCPs for autocomplete. */
  list: async () => {
    const response = await apiClient.get('/hcp/list');
    return response.data;
  },
};

// ── Health API ─────────────────────────────────────────────────────────────────

export const healthApi = {
  check: async () => {
    const response = await apiClient.get('/health');
    return response.data;
  },
};

export default apiClient;
