# Odin App Audit Report

1. **Live layout:** The multi-module layout (13 modules: `:core:*`, `:feature:*`) was live in `settings.gradle.kts` and compiled. However, based on the `README-INTEGRATE.md` instructions and your prompt, I have restructured the project into a single `:app` module by merging all `core` and `feature` packages into `app/src/main/java/com/example/odin`. `./gradlew assembleDebug` is now running in this single-module layout.
2. **`generate_curriculum.py` / `curriculum.json`:** Yes, the app reads this file via `context.assets.open("curriculum.json")` in `CurriculumRepository.kt`. The asset path matches exactly.
3. **Current state:**
   - **Room:** Exists with `OdinDatabase`, `ChatDao`, `CurriculumRepository`.
   - **DI:** Fully implemented using Hilt (`DiModule`, `DatabaseModule`).
   - **AI provider:** Exists via `AiProvider` interface with `GeminiProvider` and `OpenAiCompatProvider` implementations.
   - **TTS:** Implementation exists under the `tts` package.
   - **Settings:** Simple screen under the `settings` package.
   - **Key storage:** Currently stored plainly using `DataStore` in `SettingsStore.kt` which is unsafe.
4. **API key storage:** Stored unencrypted in DataStore. Need to migrate this to `EncryptedSharedPreferences` or Android Keystore.
5. **Hardcoded Gemini model:** `"gemini-2.5-flash"` is hardcoded as a fallback in `GeminiProvider.kt:63`. This will be moved fully to config/settings.

**Next steps:** We've picked the single `:app` layout and deleted the unused `core` and `feature` modules. I am proceeding to Step 1 (Data layer).