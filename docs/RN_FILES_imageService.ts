// src/services/imageService.ts
import * as ImagePicker from 'expo-image-picker';
import * as Camera from 'expo-camera';

export const imageService = {
  // Demander les permissions caméra
  async requestCameraPermission(): Promise<boolean> {
    try {
      const { status } = await Camera.requestCameraPermissionsAsync();
      return status === 'granted';
    } catch (error) {
      console.error('Camera permission error:', error);
      return false;
    }
  },

  // Demander les permissions galerie
  async requestLibraryPermission(): Promise<boolean> {
    try {
      const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
      return status === 'granted';
    } catch (error) {
      console.error('Library permission error:', error);
      return false;
    }
  },

  // Capturer une photo
  async captureImage(): Promise<string | null> {
    try {
      const hasPermission = await this.requestCameraPermission();
      if (!hasPermission) {
        throw new Error('Camera permission not granted');
      }

      const result = await ImagePicker.launchCameraAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        aspect: [4, 3],
        quality: 0.8,
        base64: false,
      });

      if (!result.canceled && result.assets && result.assets.length > 0) {
        return result.assets[0].uri;
      }
      return null;
    } catch (error) {
      console.error('Camera capture error:', error);
      throw error;
    }
  },

  // Sélectionner depuis galerie
  async pickImage(): Promise<string | null> {
    try {
      const hasPermission = await this.requestLibraryPermission();
      if (!hasPermission) {
        throw new Error('Library permission not granted');
      }

      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        aspect: [4, 3],
        quality: 0.8,
        base64: false,
      });

      if (!result.canceled && result.assets && result.assets.length > 0) {
        return result.assets[0].uri;
      }
      return null;
    } catch (error) {
      console.error('Gallery pick error:', error);
      throw error;
    }
  },
};

export default imageService;
