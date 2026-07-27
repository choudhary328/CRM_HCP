/**
 * Redux slice for managing HCP Interaction Form state.
 * All form updates must come through AI tool outputs — no manual editing.
 */
import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { FormData, InteractionState, EMPTY_FORM_DATA } from '@/types';

const initialState: InteractionState = {
  formData: { ...EMPTY_FORM_DATA },
  isSaving: false,
  savedInteractionId: null,
  lastUpdatedFields: [],
  hasUnsavedChanges: false,
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    /**
     * Update the entire form with data from a LangGraph tool (log_interaction).
     * Merges new data over existing state, preserving non-null existing values.
     */
    updateInteraction(state, action: PayloadAction<Partial<FormData>>) {
      const incoming = action.payload;
      const updatedFields: string[] = [];

      // Merge: only update fields that have new values
      (Object.keys(incoming) as (keyof FormData)[]).forEach((key) => {
        const newValue = incoming[key];
        if (newValue !== null && newValue !== undefined) {
          // For arrays, replace if non-empty
          if (Array.isArray(newValue)) {
            if (newValue.length > 0) {
              (state.formData as any)[key] = newValue;
              updatedFields.push(key);
            }
          } else if (newValue !== '') {
            (state.formData as any)[key] = newValue;
            updatedFields.push(key);
          }
        }
      });

      state.lastUpdatedFields = updatedFields;
      state.hasUnsavedChanges = true;
    },

    /**
     * Patch specific fields only (edit_interaction tool output).
     * ONLY updates the fields explicitly provided in the payload.
     */
    patchInteraction(state, action: PayloadAction<Partial<FormData>>) {
      const patch = action.payload;
      const updatedFields: string[] = [];

      (Object.keys(patch) as (keyof FormData)[]).forEach((key) => {
        const value = patch[key];
        if (value !== undefined) {
          (state.formData as any)[key] = value;
          updatedFields.push(key);
        }
      });

      state.lastUpdatedFields = updatedFields;
      state.hasUnsavedChanges = true;
    },

    /** Mark interaction as saved with the returned database ID. */
    setInteractionSaved(state, action: PayloadAction<number>) {
      state.savedInteractionId = action.payload;
      state.hasUnsavedChanges = false;
      state.isSaving = false;
    },

    /** Set saving loading state. */
    setSaving(state, action: PayloadAction<boolean>) {
      state.isSaving = action.payload;
    },

    /** Reset the form to empty state for a new interaction. */
    resetForm(state) {
      state.formData = { ...EMPTY_FORM_DATA };
      state.lastUpdatedFields = [];
      state.hasUnsavedChanges = false;
      state.savedInteractionId = null;
      state.isSaving = false;
    },

    /** Clear the "last updated" highlight markers. */
    clearUpdatedFields(state) {
      state.lastUpdatedFields = [];
    },
  },
});

export const {
  updateInteraction,
  patchInteraction,
  setInteractionSaved,
  setSaving,
  resetForm,
  clearUpdatedFields,
} = interactionSlice.actions;

export default interactionSlice.reducer;
