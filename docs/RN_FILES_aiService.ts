// src/api/aiService.ts
import apiClient from './apiClient';

export interface AIResponse {
  status: string;
  data: any;
  confidence?: number;
  timestamp: string;
}

export const aiService = {
  // Classificateur de symptômes
  async classifySymptoms(text: string): Promise<AIResponse> {
    try {
      const response = await apiClient.post<AIResponse>(
        '/api/ai/symptom-classifier/',
        { text }
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Détecteur de paludisme
  async detectMalaria(imageUri: string): Promise<AIResponse> {
    try {
      const formData = new FormData();
      formData.append('image', {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'malaria-test.jpg',
      } as any);

      const response = await apiClient.post<AIResponse>(
        '/api/ai/malaria-detector/',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Analyseur de peau
  async analyzeSkin(imageUri: string): Promise<AIResponse> {
    try {
      const formData = new FormData();
      formData.append('image', {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'skin-analysis.jpg',
      } as any);

      const response = await apiClient.post<AIResponse>(
        '/api/ai/skin-analyzer/',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // OCR (ordonnances)
  async extractOCR(imageUri: string): Promise<AIResponse> {
    try {
      const formData = new FormData();
      formData.append('image', {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'prescription.jpg',
      } as any);

      const response = await apiClient.post<AIResponse>(
        '/api/ai/ocr/',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Analyseur de résultats labo
  async analyzeLab(imageUri: string): Promise<AIResponse> {
    try {
      const formData = new FormData();
      formData.append('image', {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'lab-results.jpg',
      } as any);

      const response = await apiClient.post<AIResponse>(
        '/api/ai/lab-analyzer/',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Synthèse complète
  async getMedicalRecord(recordId: string): Promise<AIResponse> {
    try {
      const response = await apiClient.get<AIResponse>(
        `/api/ai/medical-record/${recordId}/`
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

export default aiService;
