// src/screens/main/HomeScreen.tsx
import React, { useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert } from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { RootState, AppDispatch } from '../../store/store';
import { logout } from '../../store/slices/authSlice';
import authService from '../../api/authService';

interface HomeScreenProps {
  navigation: any;
}

export const HomeScreen: React.FC<HomeScreenProps> = ({ navigation }) => {
  const dispatch = useDispatch<AppDispatch>();
  const { user } = useSelector((state: RootState) => state.auth);
  const { results } = useSelector((state: RootState) => state.ai);

  const features = [
    {
      id: 'symptoms',
      title: 'Symptômes',
      description: 'Analysez vos symptômes',
      icon: '🩺',
      screen: 'Symptoms',
      color: '#FF6B6B',
    },
    {
      id: 'malaria',
      title: 'Paludisme',
      description: 'Détection via lame',
      icon: '🔬',
      screen: 'MalariaDetector',
      color: '#4ECDC4',
    },
    {
      id: 'skin',
      title: 'Peau',
      description: 'Analyse dermatologique',
      icon: '🧴',
      screen: 'SkinAnalyzer',
      color: '#45B7D1',
    },
    {
      id: 'ocr',
      title: 'Ordonnance',
      description: 'Lire une ordonnance',
      icon: '📄',
      screen: 'OCRExtractor',
      color: '#96CEB4',
    },
  ];

  const handleLogout = () => {
    Alert.alert('Déconnexion', 'Êtes-vous sûr?', [
      { text: 'Annuler', style: 'cancel' },
      {
        text: 'Oui',
        onPress: async () => {
          await authService.logout();
          dispatch(logout());
        },
      },
    ]);
  };

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.welcome}>Bienvenue 👋</Text>
          <Text style={styles.name}>{user?.first_name} {user?.last_name}</Text>
        </View>
        <TouchableOpacity style={styles.logoutBtn} onPress={handleLogout}>
          <Text style={styles.logoutText}>Déconnexion</Text>
        </TouchableOpacity>
      </View>

      {/* Recent Results */}
      {results.length > 0 && (
        <View style={styles.recentSection}>
          <Text style={styles.sectionTitle}>Résultats récents</Text>
          <View style={styles.recentCard}>
            <Text style={styles.recentType}>{results[0].type.toUpperCase()}</Text>
            <Text style={styles.recentDate}>{new Date(results[0].timestamp).toLocaleDateString('fr-FR')}</Text>
          </View>
        </View>
      )}

      {/* Features Grid */}
      <Text style={styles.sectionTitle}>Analyses disponibles</Text>
      <View style={styles.featuresGrid}>
        {features.map((feature) => (
          <TouchableOpacity
            key={feature.id}
            style={[styles.featureCard, { borderLeftColor: feature.color }]}
            onPress={() => navigation.navigate(feature.screen)}
          >
            <Text style={styles.featureIcon}>{feature.icon}</Text>
            <Text style={styles.featureTitle}>{feature.title}</Text>
            <Text style={styles.featureDescription}>{feature.description}</Text>
            <Text style={styles.featureArrow}>→</Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* Info Card */}
      <View style={styles.infoCard}>
        <Text style={styles.infoTitle}>💡 Conseils</Text>
        <Text style={styles.infoText}>
          Décrivez vos symptômes en détail pour une analyse plus précise. Les images claires améliorent la détection.
        </Text>
      </View>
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
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 20,
    marginBottom: 30,
  },
  welcome: {
    fontSize: 14,
    color: '#666',
    marginBottom: 4,
  },
  name: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
  },
  logoutBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    backgroundColor: '#f0f0f0',
    borderRadius: 6,
  },
  logoutText: {
    fontSize: 12,
    color: '#666',
    fontWeight: '500',
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 12,
  },
  recentSection: {
    marginBottom: 25,
  },
  recentCard: {
    backgroundColor: 'white',
    padding: 12,
    borderRadius: 8,
    borderLeftWidth: 4,
    borderLeftColor: '#FF6B6B',
  },
  recentType: {
    fontSize: 12,
    fontWeight: '600',
    color: '#FF6B6B',
    textTransform: 'uppercase',
  },
  recentDate: {
    fontSize: 12,
    color: '#999',
    marginTop: 4,
  },
  featuresGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
    marginBottom: 30,
  },
  featureCard: {
    width: '48%',
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    borderLeftWidth: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.08,
    shadowRadius: 2,
    elevation: 2,
  },
  featureIcon: {
    fontSize: 32,
    marginBottom: 8,
  },
  featureTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginBottom: 4,
  },
  featureDescription: {
    fontSize: 11,
    color: '#999',
    marginBottom: 8,
  },
  featureArrow: {
    fontSize: 16,
    color: '#ddd',
    alignSelf: 'flex-end',
  },
  infoCard: {
    backgroundColor: '#EBF4FF',
    padding: 14,
    borderRadius: 8,
    borderLeftWidth: 4,
    borderLeftColor: '#2196F3',
    marginBottom: 30,
  },
  infoTitle: {
    fontSize: 12,
    fontWeight: '600',
    color: '#1976D2',
    marginBottom: 6,
  },
  infoText: {
    fontSize: 12,
    color: '#555',
    lineHeight: 18,
  },
});

export default HomeScreen;
