<div align="center">

# ⚡ Odin

### Offline-first DevOps handbook & AI companion for Android

*Your pocket reference for Linux, Git, Kubernetes, AWS, GCP and more. No signal required.*

[![Android CI](https://github.com/rsingh0101/odin/actions/workflows/android-build.yml/badge.svg?branch=main)](https://github.com/rsingh0101/odin/actions/workflows/android-build.yml)
[![Play Release](https://github.com/rsingh0101/odin/actions/workflows/play-release.yml/badge.svg)](https://github.com/rsingh0101/odin/actions/workflows/play-release.yml)
[![Latest release](https://img.shields.io/github/v/release/rsingh0101/odin?include_prereleases&logo=github&label=release&color=blueviolet)](https://github.com/rsingh0101/odin/releases)
[![Last commit](https://img.shields.io/github/last-commit/rsingh0101/odin?logo=git&logoColor=white)](https://github.com/rsingh0101/odin/commits/main)

![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?logo=kotlin&logoColor=white)
![Jetpack Compose](https://img.shields.io/badge/Jetpack%20Compose-4285F4?logo=jetpackcompose&logoColor=white)
![Room](https://img.shields.io/badge/Room%20+%20SQLite%20FTS-003B57?logo=sqlite&logoColor=white)
![Android](https://img.shields.io/badge/Android-3DDC84?logo=android&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Gemini-8E75B2?logo=googlegemini&logoColor=white)
![Offline first](https://img.shields.io/badge/offline-first-success)

</div>

---

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 📚 | **Offline Handbook** | Preloaded packs for Linux, Git, Python, Go, AWS, GCP, Kubernetes and Security |
| 🔎 | **Global Search** | Local SQLite FTS search across handbook concepts and commands |
| 🤖 | **AI Tutor** | Context-aware questions mapped directly to handbook concepts |
| 🔄 | **Self-Updating** | WorkManager periodic sync fetching validated updates from official release feeds |
| 🔐 | **Keystore Protection** | Hardware-backed AES-GCM encryption for API keys |

## 🏗️ Architecture

Single `:app` Android module with clean package boundaries:

```mermaid
flowchart LR
    UI[library / tutor<br/>Compose + ViewModels] --> DB[(database<br/>Room + FTS)]
    UI --> AI[ai<br/>Gemini · OpenAI-compat · Router]
    AI --> DS[datastore<br/>Keystore-encrypted keys]
    W[worker<br/>DailyDoseWorker] --> DB
    W -->|validated feeds| Feeds((Official release feeds))
```

| Package | Responsibility |
|---|---|
| `io.github.rsingh0101.odin.database` | Room local DB, DAOs, entities, pack importer |
| `io.github.rsingh0101.odin.datastore` | SettingsStore with Android Keystore API key encryption |
| `io.github.rsingh0101.odin.ai` | Swappable AI providers (Gemini, OpenAI compat, Router) |
| `io.github.rsingh0101.odin.library` | Handbook Compose screens & ViewModels |
| `io.github.rsingh0101.odin.tutor` | AI Tutor Compose screens & ViewModels |
| `io.github.rsingh0101.odin.worker` | DailyDoseWorker for feed validation & self-updates |

## 🚀 Build & Run

```bash
./gradlew testDebugUnitTest assembleDebug
```

Or open the project in Android Studio and run the `:app` configuration.

## 📦 CI, evidence and Play Store releases

- Pull requests and pushes to `main` run Android tests, lint and an emulator startup smoke test.
- Every CI run uploads an evidence artifact containing build metadata, test reports, lint output, a debug APK, emulator screenshot and Logcat.
- Play releases are manually dispatched from GitHub Actions. Internal/testing tracks can be published directly; production publication and staged-rollout changes are gated by the `production` GitHub Environment.
- See [Play Store automation setup](docs/PLAY_STORE_AUTOMATION.md) for required service-account permissions, signing secrets and release procedures.

## 📖 Documentation

- [Improvements](docs/IMPROVEMENTS.md): review findings and recommendations
- [Requirements](docs/Requirements.md): base architecture requirements
- [Audit report](docs/audit_report.artifact.md): initial app layout audit
- [Integration notes](docs/README-INTEGRATE.md): layout integration notes

---

<div align="center">
<sub>Built for engineers who debug at 2 AM with no Wi-Fi.</sub>
</div>
