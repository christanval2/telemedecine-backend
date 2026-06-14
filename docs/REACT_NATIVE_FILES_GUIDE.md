# 📱 Fichiers Source React Native — Guide complet

Tous les fichiers source sont disponibles dans ce dossier (`docs/`). Voici comment les utiliser.

---

## 📁 Structure du projet final

```
cameradoc-mobile/
├── src/
│   ├── api/
│   │   ├── apiClient.ts           (RN_FILES_apiClient.ts)
│   │   ├── authService.ts         (RN_FILES_authService.ts)
│   │   └── aiService.ts           (RN_FILES_aiService.ts)
│   │
│   ├── services/
│   │   └── imageService.ts        (RN_FILES_imageService.ts)
│   │
│   ├── store/
│   │   ├── slices/
│   │   │   ├── authSlice.ts       (RN_FILES_authSlice.ts)
│   │   │   └── aiSlice.ts         (RN_FILES_aiSlice.ts)
│   │   └── store.ts               (RN_FILES_store.ts)
│   │
│   ├── screens/
│   │   ├── auth/
│   │   │   ├── LoginScreen.tsx    (RN_FILES_LoginScreen.tsx)
│   │   │   └── RegisterScreen.tsx (RN_FILES_RegisterScreen.tsx)
│   │   │
│   │   ├── main/
│   │   │   ├── HomeScreen.tsx     (RN_FILES_HomeScreen.tsx)
│   │   │   ├── SymptomsScreen.tsx (RN_FILES_SymptomsScreen.tsx)
│   │   │   ├── CameraScreen.tsx   (RN_FILES_CameraScreen.tsx)
│   │   │   └── ResultsScreen.tsx  (RN_FILES_ResultsScreen.tsx)
│   │   │
│   │   └── SplashScreen.tsx       (RN_FILES_SplashScreen.tsx)
│   │
│   ├── components/
│   │   ├── AIResultCard.tsx       (RN_FILES_AIResultCard.tsx)
│   │   ├── ImagePicker.tsx        (RN_FILES_ImagePicker.tsx)
│   │   └── LoadingSpinner.tsx     (RN_FILES_LoadingSpinner.tsx)
│   │
│   ├── types/
│   │   ├── auth.ts                (RN_FILES_types_auth.ts)
│   │   └── ai.ts                  (RN_FILES_types_ai.ts)
│   │
│   ├── utils/
│   │   ├── errorHandler.ts        (RN_FILES_errorHandler.ts)
│   │   └── constants.ts           (RN_FILES_constants.ts)
│   │
│   ├── navigation/
│   │   ├── AuthStack.tsx          (RN_FILES_AuthStack.tsx)
│   │   ├── MainStack.tsx          (RN_FILES_MainStack.tsx)
│   │   └── RootNavigator.tsx      (RN_FILES_RootNavigator.tsx)
│   │
│   └── App.tsx                    (RN_FILES_App.tsx)
│
├── app.json                       (RN_FILES_app.json)
├── .env                           (RN_FILES_env)
├── .env.example                   (RN_FILES_env.example)
├── tsconfig.json                  (RN_FILES_tsconfig.json)
├── babel.config.js                (RN_FILES_babel.config.js)
├── eas.json                       (RN_FILES_eas.json)
└── package.json                   (package.json.mobile)
```

---

## 🚀 Comment utiliser ces fichiers

### Étape 1 — Créer le projet Expo

```bash
cd "c:\Users\steve 23\Downloads\cameradoc_backend (1)\cameradoc_backend"

npx create-expo-app cameradoc-mobile
cd cameradoc-mobile
```

### Étape 2 — Créer la structure des dossiers

```bash
# Windows PowerShell ou cmd
mkdir src\api
mkdir src\services
mkdir src\store\slices
mkdir src\screens\auth
mkdir src\screens\main
mkdir src\components
mkdir src\types
mkdir src\utils
mkdir src\navigation
```

### Étape 3 — Copier les fichiers

Pour chaque fichier `RN_FILES_*.ts*`:

1. Ouvrir le fichier dans `docs/`
2. Copier le contenu
3. Créer le fichier correspondant dans `src/`
4. Coller le contenu

**Exemple:**
- Fichier source: `docs/RN_FILES_apiClient.ts`
- Créer dans: `src/api/apiClient.ts`
- Copier le contenu

### Étape 4 — Installer les dépendances

```bash
# Depuis cameradoc-mobile
npm install

# OU manuellement
npm install @react-navigation/native @react-navigation/stack @react-navigation/bottom-tabs
npm install react-native-screens react-native-safe-area-context
npm install redux @reduxjs/toolkit react-redux
npm install axios react-hook-form react-native-paper
npm install @react-native-async-storage/async-storage
npm install expo-camera expo-image-picker
npm install @react-native-firebase/app @react-native-firebase/messaging
```

### Étape 5 — Configurer l'environnement

```bash
# Créer .env avec votre API URL
echo REACT_APP_API_URL=http://localhost:8000 > .env
```

### Étape 6 — Lancer le projet

```bash
npm start

# Ou directement sur Android/iOS
npm run android
npm run ios
```

---

## 📋 Fichiers disponibles

### 🔐 API & Services

| Fichier | Description |
|---------|-------------|
| `RN_FILES_apiClient.ts` | Configuration Axios + JWT interceptors |
| `RN_FILES_authService.ts` | Services login/register/logout |
| `RN_FILES_aiService.ts` | Appels aux 5 modèles IA |
| `RN_FILES_imageService.ts` | Caméra + Galerie |

### 🏪 State Management (Redux)

| Fichier | Description |
|---------|-------------|
| `RN_FILES_authSlice.ts` | Auth state (login, user, token) |
| `RN_FILES_aiSlice.ts` | IA state (results, loading) |
| `RN_FILES_store.ts` | Configuration du store |

### 🎨 Écrans (Screens)

| Fichier | Description |
|---------|-------------|
| `RN_FILES_SplashScreen.tsx` | Écran de démarrage |
| `RN_FILES_LoginScreen.tsx` | Login |
| `RN_FILES_RegisterScreen.tsx` | Inscription |
| `RN_FILES_HomeScreen.tsx` | Accueil |
| `RN_FILES_SymptomsScreen.tsx` | Analyse symptômes |
| `RN_FILES_CameraScreen.tsx` | Capture photo |
| `RN_FILES_ResultsScreen.tsx` | Résultats IA |

### 🧩 Composants réutilisables

| Fichier | Description |
|---------|-------------|
| `RN_FILES_AIResultCard.tsx` | Affiche les résultats IA |
| `RN_FILES_ImagePicker.tsx` | Sélecteur image/caméra |
| `RN_FILES_LoadingSpinner.tsx` | Loading indicator |

### 📦 Configuration

| Fichier | Description |
|---------|-------------|
| `RN_FILES_app.json` | Configuration Expo |
| `RN_FILES_eas.json` | Configuration build/deploy |
| `RN_FILES_tsconfig.json` | TypeScript config |
| `RN_FILES_babel.config.js` | Babel config |
| `RN_FILES_env` | Variables d'environnement |
| `RN_FILES_env.example` | Template d'environnement |

### 🎯 Types TypeScript

| Fichier | Description |
|---------|-------------|
| `RN_FILES_types_auth.ts` | Types Auth |
| `RN_FILES_types_ai.ts` | Types IA |

### 🛠️ Utilitaires

| Fichier | Description |
|---------|-------------|
| `RN_FILES_errorHandler.ts` | Gestion des erreurs |
| `RN_FILES_constants.ts` | Constantes globales |

### 🧭 Navigation

| Fichier | Description |
|---------|-------------|
| `RN_FILES_AuthStack.tsx` | Stack auth (Login/Register) |
| `RN_FILES_MainStack.tsx` | Stack principale (Home/Features) |
| `RN_FILES_RootNavigator.tsx` | Navigation root |

### 🎬 Entry point

| Fichier | Description |
|---------|-------------|
| `RN_FILES_App.tsx` | Main App.tsx |

---

## ⚙️ Configuration API

Avant de lancer, mettez à jour `.env`:

```
# Adresse du backend Django
REACT_APP_API_URL=http://10.0.2.2:8000

# Ou en production
REACT_APP_API_URL=https://api.cameradoc.com
```

---

## 🔧 Démarrage rapide

```bash
# 1. Créer le projet
npx create-expo-app cameradoc-mobile && cd cameradoc-mobile

# 2. Créer les dossiers
mkdir -p src/{api,services,store/slices,screens/{auth,main},components,types,utils,navigation}

# 3. Copier TOUS les fichiers RN_FILES_* depuis docs/ vers src/

# 4. Copier les fichiers de config
cp ../docs/RN_FILES_app.json app.json
cp ../docs/RN_FILES_env .env
cp ../docs/RN_FILES_tsconfig.json tsconfig.json
cp ../docs/RN_FILES_babel.config.js babel.config.js
cp ../docs/RN_FILES_eas.json eas.json

# 5. Installer les dépendances
npm install

# 6. Lancer
npm start
```

---

## 💡 Tips importants

✅ **À faire:**
- Utiliser tous les fichiers RN_FILES_* fournis
- Configurer `.env` avec votre URL API
- Tester sur un émulateur Android/iOS
- Activer les permissions (caméra, galerie)
- Login d'abord avant d'utiliser les features IA

❌ **À éviter:**
- Modifier manuellement les fichiers au lieu de copier les templates
- Oublier d'installer les dépendances
- Lancer sans JWT token (authentification requise)
- Utiliser une URL API incorrecte

---

## 🆘 Troubleshooting

### Erreur: "Module not found"
```bash
npm install
# OU réinstaller complètement
rm -rf node_modules package-lock.json
npm install
```

### Erreur: "Cannot connect to API"
```bash
# Vérifier .env
cat .env

# Tester l'URL
curl http://10.0.2.2:8000/api/
```

### Erreur: "Permission denied"
```bash
# Vérifier les permissions Android/iOS configurées dans app.json
```

---

**Status**: ✅ Prêt à utiliser  
**Dernière mise à jour**: 2026-06-05  
**Version**: 1.0
