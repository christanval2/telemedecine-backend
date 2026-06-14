// src/store/slices/aiSlice.ts
import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export type AnalysisType = 'symptoms' | 'malaria' | 'skin' | 'ocr' | 'lab';

export interface AIResult {
  id: string;
  type: AnalysisType;
  data: any;
  confidence?: number;
  timestamp: string;
  imageUri?: string;
}

export interface AIState {
  results: AIResult[];
  currentResult: AIResult | null;
  loading: boolean;
  error: string | null;
}

const initialState: AIState = {
  results: [],
  currentResult: null,
  loading: false,
  error: null,
};

export const aiSlice = createSlice({
  name: 'ai',
  initialState,
  reducers: {
    analysisStart: (state) => {
      state.loading = true;
      state.error = null;
    },
    analysisSuccess: (state, action: PayloadAction<AIResult>) => {
      state.currentResult = action.payload;
      state.results.unshift(action.payload);
      state.loading = false;
      state.error = null;
    },
    analysisFailure: (state, action: PayloadAction<string>) => {
      state.loading = false;
      state.error = action.payload;
    },
    clearCurrentResult: (state) => {
      state.currentResult = null;
      state.error = null;
    },
    clearResults: (state) => {
      state.results = [];
      state.currentResult = null;
      state.error = null;
    },
  },
});

export const { analysisStart, analysisSuccess, analysisFailure, clearCurrentResult, clearResults } = aiSlice.actions;
export default aiSlice.reducer;
