# Odin — Offline-First DevOps Handbook & AI Companion

Odin is a handbook-first, offline-ready DevOps and cloud engineering companion.

## Features
- **Offline Handbook**: Preloaded packs for Linux, Git, Python, Go, AWS, GCP, Kubernetes, and Security.
- **Global Search**: Local SQLite FTS search over handbook concepts and commands.
- **AI Tutor**: Context-aware questions mapped directly to handbook concepts.
- **Self-Updating**: WorkManager periodic sync fetching validated updates from official release feeds.
- **Keystore Protection**: Hardware-backed AES-GCM encryption for API keys.

## Architecture & Layout
Single `:app` Android module containing clean package boundaries:
- `com.example.odin.database` — Room local DB, DAOs, entities, and pack importer.
- `com.example.odin.datastore` — SettingsStore with Android Keystore API key encryption.
- `com.example.odin.ai` — Swappable AI providers (Gemini, OpenAI compat, Router).
- `com.example.odin.library` — Handbook Compose screens & ViewModels.
- `com.example.odin.tutor` — AI Tutor Compose screens & ViewModels.
- `com.example.odin.worker` — DailyDoseWorker for feed validation & self-updates.

## Build & Run
1. Open in Android Studio.
2. Build and run the `:app` configuration.
