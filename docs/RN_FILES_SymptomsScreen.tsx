// src/screens/SymptomsScreen.tsx
import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert } from 'react-native';
import { TextInput, ActivityIndicator } from 'react-native-paper';
import { useDispatch, useSelector } from 'react-redux';
import { AppDispatch, RootState } from '../../store/store';
import { analysisStart, analysisSuccess, analysisFailure } from '../../store/slices/aiSlice';
import aiService from '../../api/aiService';

interface SymptomsScreenProps {
  navigation: any;
}

export const SymptomsScreen: React.FC<SymptomsScreenProps> = ({ navigation }) => {
  const dispatch = useDispatch<AppDispatch>();
  const { loading } = useSelector((state: RootState) => state.ai);
  const [symptoms, setSymptoms] = useState('');

  const handleAnalyze = async () => {
    if (!symptoms.trim()) {
      Alert.alert('Erreur', 'Décrivez vos symptômes');
      return;
    }

    try {
      dispatch(analysisStart());

      const response = await aiService.classifySymptoms(symptoms);

      dispatch(
        analysisSuccess({
          id: Date.now().toString(),
          type: 'symptoms',
          data: response.data,
          confidence: response.confidence,
          timestamp: new Date().toISOString(),
        })
      );

      navigation.navigate('Results');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || error.message || 'Erreur lors de l\'analyse';
      dispatch(analysisFailure(errorMsg));
      Alert.alert('Erreur', errorMsg);
    }
  };

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      <View style={styles.header}>
        <Text style={styles.title}>Analysez vos symptômes</Text>
        <Text style={styles.subtitle}>Décrivez ce que vous ressentez en détail</Text>
      </View>

      <View style={styles.card}>
        <TextInput
          label="Décrivez vos symptômes..."
          value={symptoms}
          onChangeText={setSymptoms}
          mode="outlined"
          multiline
          numberOfLines={8}
          style={styles.input}
          placeholder="Ex: J'ai de la fièvre depuis 2 jours avec des frissons et des maux de tête"
          editable={!loading}
        />

        <Text style={styles.hint}>
          💡 Inclus: la durée, la sévérité, les symptômes associés
        </Text>
      </View>

      {/* Examples */}
      <View style={styles.examplesCard}>
        <Text style={styles.examplesTitle}>Exemples de description:</Text>
        <Text style={styles.example}>• Fièvre depuis 3 jours, frissons, mal de tête</Text>
        <Text style={styles.example}>• Toux sèche, essoufflement, fatigue</Text>
        <Text style={styles.example}>• Diarrhée, vomissements, douleurs abdominales</Text>
      </View>

      {/* Button */}
      <TouchableOpacity
        style={[styles.analyzeBtn, loading && styles.analyzeBtnDisabled]}
        onPress={handleAnalyze}
        disabled={loading}
      >
        {loading ? (
          <ActivityIndicator color="white" />
        ) : (
          <Text style={styles.analyzeBtnText}>Analyser</Text>
        )}
      </TouchableOpacity>

      <Text style={styles.footer}>
        Cette analyse est à titre informatif. Consultez un professionnel médical.
      </Text>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
    paddingHorizontal: 16,
  },
  header: {
    marginTop: 24,
    marginBottom: 24,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 14,
    color: '#666',
  },
  card: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  input: {
    marginBottom: 12,
  },
  hint: {
    fontSize: 12,
    color: '#999',
    fontStyle: 'italic',
  },
  examplesCard: {
    backgroundColor: '#FFF3E0',
    borderRadius: 12,
    padding: 14,
    marginBottom: 24,
    borderLeftWidth: 4,
    borderLeftColor: '#FF9800',
  },
  examplesTitle: {
    fontSize: 12,
    fontWeight: '600',
    color: '#E65100',
    marginBottom: 8,
  },
  example: {
    fontSize: 12,
    color: '#E65100',
    marginBottom: 4,
  },
  analyzeBtn: {
    backgroundColor: '#4CAF50',
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: 'center',
    marginBottom: 16,
  },
  analyzeBtnDisabled: {
    backgroundColor: '#BDBDBD',
  },
  analyzeBtnText: {
    color: 'white',
    fontSize: 16,
    fontWeight: '600',
  },
  footer: {
    fontSize: 11,
    color: '#999',
    textAlign: 'center',
    marginBottom: 30,
    fontStyle: 'italic',
  },
});

export default SymptomsScreen;
