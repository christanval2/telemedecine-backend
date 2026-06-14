# 🚀 Setup React Native — Instructions complètes

Vous avez choisi **React Native** pour CamerDoc! Voici comment mettre en place le projet.

---

## ✅ Étape 1 — Vérifier les prérequis

Vous devez avoir:
- ✅ Node.js 16+ (`node --version`)
- ✅ npm ou yarn (`npm --version`)
- ✅ Android SDK (pour émulateur Android)
- ✅ Xcode (sur macOS pour iOS)

```bash
# Vérifier Node.js
node --version

# Installer Expo CLI globalement
npm install -g expo-cli

# Vérifier Expo
expo --version
```

---

## 🏗️ Étape 2 — Créer le projet Expo

Depuis le dossier `cameradoc_backend`:

```bash
# Aller au dossier parent
cd "c:\Users\steve 23\Downloads\cameradoc_backend (1)\cameradoc_backend"

# Créer le projet
npx create-expo-app cameradoc-mobile

# Accéder au projet
cd cameradoc-mobile
```

**Résultat attendu:**
```
✔ Extracting template
✔ Installing dependencies
✔ Initialized a git repository
✔ Committed initial files to git

Your project is ready!

To start your development server, run:
  npm start

To view your app, open it in Expo Go on your phone.

cd cameradoc-mobile && npm start
```

---

## 📦 Étape 3 — Créer la structure des dossiers

Depuis `cameradoc-mobile`:

```bash
# Windows CMD
mkdir src
mkdir src\api
mkdir src\services
mkdir src\store
mkdir src\store\slices
mkdir src\screens
mkdir src\screens\auth
mkdir src\screens\main
mkdir src\components
mkdir src\types
mkdir src\utils
mkdir src\navigation
```

---

## 📋 Étape 4 — Installer les dépendances

```bash
# Navigation
npm install @react-navigation/native @react-navigation/stack @react-navigation/bottom-tabs
npm install react-native-screens react-native-safe-area-context

# State Management
npm install redux @reduxjs/toolkit react-redux

# HTTP Client
npm install axios

# UI & Forms
npm install react-native-paper react-hook-form

# Storage
npm install @react-native-async-storage/async-storage

# Camera & Images
npm install expo-camera expo-image-picker

# Firebase (Push Notifications)
npm install @react-native-firebase/app @react-native-firebase/messaging

# Environment variables
npm install react-native-dotenv

# TypingScript (optionnel mais recommandé)
npm install --save-dev typescript @types/react-native @types/react
```

**Ou en une ligne:**
```bash
npm install @react-navigation/native @react-navigation/stack @react-navigation/bottom-tabs react-native-screens react-native-safe-area-context redux @reduxjs/toolkit react-redux axios react-native-paper react-hook-form @react-native-async-storage/async-storage expo-camera expo-image-picker @react-native-firebase/app @react-native-firebase/messaging react-native-dotenv
```

---

## 📂 Étape 5 — Copier les fichiers source

Tous les fichiers source sont dans `docs/` avec le préfixe `RN_FILES_`.

**Pour chaque fichier:**
1. Ouvrir `docs/RN_FILES_*.ts*`
2. Copier le contenu
3. Créer le fichier dans `src/`
4. Coller le contenu

**Exemple pour apiClient:**
```bash
# Ouvrir: docs/RN_FILES_apiClient.ts
# Créer: src/api/apiClient.ts
# Coller le contenu
```

### Fichiers à copier (ordre recommandé):

**API Services:**
- `RN_FILES_apiClient.ts` → `src/api/apiClient.ts`
- `RN_FILES_authService.ts` → `src/api/authService.ts`
- `RN_FILES_aiService.ts` → `src/api/aiService.ts`

**Services:**
- `RN_FILES_imageService.ts` → `src/services/imageService.ts`

**Redux Store:**
- `RN_FILES_authSlice.ts` → `src/store/slices/authSlice.ts`
- `RN_FILES_aiSlice.ts` → `src/store/slices/aiSlice.ts`
- `RN_FILES_store.ts` → `src/store/store.ts`

**Écrans (Screens):**
- `RN_FILES_LoginScreen.tsx` → `src/screens/auth/LoginScreen.tsx`
- `RN_FILES_RegisterScreen.tsx` → `src/screens/auth/RegisterScreen.tsx` (à créer)
- `RN_FILES_HomeScreen.tsx` → `src/screens/main/HomeScreen.tsx`
- `RN_FILES_SymptomsScreen.tsx` → `src/screens/main/SymptomsScreen.tsx`
- `RN_FILES_CameraScreen.tsx` → `src/screens/main/CameraScreen.tsx` (à créer)
- `RN_FILES_ResultsScreen.tsx` → `src/screens/main/ResultsScreen.tsx` (à créer)
- `RN_FILES_SplashScreen.tsx` → `src/screens/SplashScreen.tsx` (à créer)

**Composants:**
- `RN_FILES_AIResultCard.tsx` → `src/components/AIResultCard.tsx` (à créer)
- `RN_FILES_ImagePicker.tsx` → `src/components/ImagePicker.tsx` (à créer)
- `RN_FILES_LoadingSpinner.tsx` → `src/components/LoadingSpinner.tsx` (à créer)

**Configuration:**
- `RN_FILES_app.json` → `app.json`
- `RN_FILES_tsconfig.json` → `tsconfig.json`
- `RN_FILES_babel.config.js` → `babel.config.js`
- `RN_FILES_eas.json` → `eas.json` (après avoir créé un compte Expo)

**Environment:**
- `RN_FILES_env` → `.env`

**Navigation (à créer):**
- `RN_FILES_AuthStack.tsx` → `src/navigation/AuthStack.tsx`
- `RN_FILES_MainStack.tsx` → `src/navigation/MainStack.tsx`
- `RN_FILES_RootNavigator.tsx` → `src/navigation/RootNavigator.tsx`

**Entry Point:**
- `RN_FILES_App.tsx` → `src/App.tsx` (remplace le App.tsx généré par Expo)

---

## ⚙️ Étape 6 — Configurer l'environnement

Créez un fichier `.env` à la racine de `cameradoc-mobile`:

```bash
# Pour développement local (Android)
REACT_APP_API_URL=http://10.0.2.2:8000

# Pour développement local (iOS)
# REACT_APP_API_URL=http://localhost:8000

# Pour production
# REACT_APP_API_URL=https://api.cameradoc.com
```

Créez aussi `.env.example`:

```bash
REACT_APP_API_URL=http://10.0.2.2:8000
REACT_APP_FIREBASE_PROJECT_ID=cameradoc-xxxxx
REACT_APP_FIREBASE_API_KEY=xxxxxxxxxxxxxx
```

---

## 🎬 Étape 7 — Configurer Expo

```bash
# Créer un compte Expo (ou utiliser un existant)
expo login

# Initialiser EAS (Expo Application Services)
eas init
```

---

## 🚀 Étape 8 — Lancer le projet

```bash
# Depuis cameradoc-mobile
npm start

# Ou avec Expo directement
expo start
```

**Résultat attendu:**
```
Tunnel ready 🚀
Starting development server...
✓ Build complete
✓ Metro bundler is running

Give this a try:
- Android Emulator: press 'a'
- iOS Simulator: press 'i'
- Web Browser: press 'w'
- Expo Go: press 'j' to give the link a QR code you can scan
```

### Tester sur Android:
```bash
npm run android
# OU depuis Expo
expo start --android
```

### Tester sur iOS (macOS):
```bash
npm run ios
# OU depuis Expo
expo start --ios
```

### Tester sur le téléphone:
1. Installer l'app **Expo Go** (App Store ou Play Store)
2. Scanner le QR code affiché dans le terminal
3. L'app charge sur votre téléphone!

---

## 🔑 Étape 9 — Firebase (optionnel pour push notifications)

```bash
# Installer Firebase CLI
npm install -g firebase-tools

# Login à Firebase
firebase login

# Ajouter Firebase au projet
npm install firebase
```

Puis configurer `google-services.json` (Android) et `GoogleService-Info.plist` (iOS).

---

## 📊 Étape 10 — Tester l'API

Avant de lancer l'app, assurez-vous que:

1. ✅ Le backend Django fonctionne:
```bash
python manage.py runserver
```

2. ✅ L'URL API est correcte dans `.env`:
```
REACT_APP_API_URL=http://10.0.2.2:8000
```

3. ✅ Testez la connexion API:
```bash
curl http://10.0.2.2:8000/api/
```

---

## ✨ Première utilisation

1. **Lancer l'app**
```bash
npm start
```

2. **Se connecter**
   - Email: test@example.com
   - Password: (votre mot de passe)
   - OU créer un compte

3. **Tester une analyse**
   - Aller à "Symptômes"
   - Décrire: "J'ai de la fièvre"
   - Cliquer "Analyser"

4. **Voir les résultats**
   - Résultats de l'IA s'affichent
   - Historique des analyses sauvegardé

---

## 🛠️ Commandes utiles

```bash
# Développement
npm start           # Lancer le dev server
npm run android     # Tester sur Android
npm run ios         # Tester sur iOS
npm run web         # Tester sur web

# Build production
npm run build:android
npm run build:ios

# Nettoyer le cache
npm cache clean --force
rm -rf node_modules
npm install

# Linter (si configuré)
npm run lint

# Tests (si configuré)
npm test
```

---

## 🐛 Troubleshooting

### Erreur: "Cannot find module"
```bash
npm install
rm -rf node_modules
npm install
```

### Erreur: "API connection failed"
- Vérifier l'URL dans `.env`
- Vérifier que le backend Django fonctionne
- Pour Android: utiliser `http://10.0.2.2:8000` au lieu de `localhost`

### Erreur: "Permission denied"
- Accorder les permissions caméra/galerie dans l'émulateur
- Vérifier `app.json` pour les permissions

### Erreur: "Firebase not configured"
- Ajouter `google-services.json` ou `GoogleService-Info.plist`
- Configurer les clés Firebase dans `app.json`

---

## 📱 Checklist avant production

- [ ] API URL correcte
- [ ] Firebase configuré
- [ ] Permissions (caméra, galerie) activées
- [ ] Tests de login/logout
- [ ] Tests des 5 modèles IA
- [ ] Tests offline mode
- [ ] Build APK généré
- [ ] Build IPA généré
- [ ] Soumis à Google Play Store
- [ ] Soumis à Apple App Store

---

## 📚 Ressources utiles

- [React Native Docs](https://reactnative.dev)
- [Expo Docs](https://docs.expo.dev)
- [Redux Toolkit](https://redux-toolkit.js.org)
- [React Navigation](https://reactnavigation.org)

---

**Status**: ✅ Prêt pour le développement  
**Durée estimée**: 2-3 heures pour tout mettre en place  
**Support**: Voir `REACT_NATIVE_FILES_GUIDE.md` pour tous les fichiers

Vous êtes prêt! À vos claviers! 🚀
