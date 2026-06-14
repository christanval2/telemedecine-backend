# 📱 Installation React Native dans cameradoc_backend

## ⚠️ IMPORTANT — Lisez d'abord!

Le projet React Native **ne peut pas être créé directement** dans ce dossier car il nécessite `npm init` qui crée un projet complet.

---

## ✅ Option 1 — Setup automatisé (Recommandé)

### Étape 1 — Dans CMD/PowerShell

```bash
# Aller au dossier cameradoc_backend
cd "c:\Users\steve 23\Downloads\cameradoc_backend (1)\cameradoc_backend"

# Créer le projet Expo
npx create-expo-app cameradoc-mobile

# Accéder au projet
cd cameradoc-mobile

# Installer toutes les dépendances
npm install @react-navigation/native @react-navigation/stack @react-navigation/bottom-tabs
npm install react-native-screens react-native-safe-area-context
npm install redux @reduxjs/toolkit react-redux
npm install axios react-hook-form react-native-paper
npm install @react-native-async-storage/async-storage
npm install expo-camera expo-image-picker
npm install @react-native-firebase/app @react-native-firebase/messaging
```

### Étape 2 — Configurer Expo

```bash
# Login à Expo (créer un compte si nécessaire)
expo login

# Initialiser le projet
eas init
```

### Étape 3 — Copier les fichiers source

Après cela, la structure sera:

```
cameradoc_backend/
├── cameradoc-mobile/           ← Nouveau projet
│   ├── src/                    # Tous les fichiers ci-dessous
│   ├── app.json
│   ├── package.json
│   ├── tsconfig.json
│   └── eas.json
└── ... (autres dossiers)
```

---

## 🚀 Démarrer le projet

```bash
# Dans le dossier cameradoc-mobile
cd cameradoc-mobile

# Lancer le dev server
npm start

# OU teste sur iOS
npm run ios

# OU teste sur Android
npm run android
```

---

## 📂 Fichiers source à créer

Voir les fichiers dans:
- `docs/REACT_NATIVE_SETUP.md` (guide complet)
- `docs/REACT_NATIVE_FILES.md` (tous les fichiers source)

Les templates se trouvent dans: `cameradoc_backend/react-native-templates/`

---

**Status**: Ready for manual setup  
**Temps estimé**: 15-20 minutes pour tout installer
