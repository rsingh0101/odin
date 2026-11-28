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
- `io.github.rsingh0101.odin.database` — Room local DB, DAOs, entities, and pack importer.
- `io.github.rsingh0101.odin.datastore` — SettingsStore with Android Keystore API key encryption.
- `io.github.rsingh0101.odin.ai` — Swappable AI providers (Gemini, OpenAI compat, Router).
- `io.github.rsingh0101.odin.library` — Handbook Compose screens & ViewModels.
- `io.github.rsingh0101.odin.tutor` — AI Tutor Compose screens & ViewModels.
- `io.github.rsingh0101.odin.worker` — DailyDoseWorker for feed validation & self-updates.

## Documentation
Detailed specifications, audit reports, and improvement recommendations are organized in `docs/`:
- [docs/IMPROVEMENTS.md](file:///C:/Users/ratin/Downloads/odin-android-base/docs/IMPROVEMENTS.md) — Review findings and recommendations.
- [docs/Requirements.md](file:///C:/Users/ratin/Downloads/odin-android-base/docs/Requirements.md) — Base architecture requirements.
- [docs/audit_report.artifact.md](file:///C:/Users/ratin/Downloads/odin-android-base/docs/audit_report.artifact.md) — Initial app layout audit report.
- [docs/README-INTEGRATE.md](file:///C:/Users/ratin/Downloads/odin-android-base/docs/README-INTEGRATE.md) — Layout integration notes.

## Build & Run
1. Open in Android Studio.
2. Build and run the `:app` configuration or run `./gradlew testDebugUnitTest assembleDebug`.

