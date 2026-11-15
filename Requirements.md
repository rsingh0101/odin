ROLE
You are a senior Android architect. Build the BASE LAYER of an Android app
called "Odin": a DevOps mastery companion. Produce a compiling, runnable
skeleton with clean seams, not a finished product. Prefer working minimal
implementations over placeholders. Explain every non-obvious decision briefly.

PRODUCT
Odin is an always-available expert tutor and daily briefing for a DevOps
engineer. It covers Linux, Go, Python, Git, AWS, GCP and Kubernetes at expert
depth. Core features:
1. AI tutor and concept refresher (chat, explain, quiz, scenario drills)
2. Daily dose: one concept per day plus curated tech and cybersecurity news
3. Read-aloud: any article or concept can be played like an audiobook
4. Progress tracking: streaks, per-topic mastery, spaced repetition
   Multiple screens (see NAVIGATION).

TECH STACK (fixed)
- Kotlin, Jetpack Compose, Material 3, single-activity, min SDK 26, target latest
- MVVM + unidirectional data flow (StateFlow, immutable UI state, events)
- Hilt for DI, Navigation Compose (type-safe routes), Coroutines/Flow
- Room (local DB), DataStore (settings), WorkManager (daily jobs, notifications)
- Retrofit/OkHttp + kotlinx.serialization for network
- Multi-module Gradle with version catalog (libs.versions.toml)

MODULES
:app                  entry point, navigation graph, DI wiring
:core:model           pure Kotlin domain models
:core:common          Result types, dispatchers, logging
:core:database        Room entities, DAOs, migrations
:core:datastore       preferences (selected AI provider, voice, schedule)
:core:network         HTTP client, interceptors
:core:ai              AI provider abstraction + implementations (KEY MODULE)
:core:tts             text-to-speech abstraction + implementation
:feature:home         today's dose, streak, quick actions
:feature:tutor        chat/explain/quiz
:feature:library      topic tree and concept pages
:feature:news         feed + article reader
:feature:progress     mastery, SRS reviews, stats
:feature:settings     provider, account, voice, schedule

AI LAYER (most important: must be swappable)
Define in :core:ai:
interface AiProvider {
val id: String; val displayName: String
suspend fun isAvailable(): Boolean
fun generate(request: AiRequest): Flow<AiChunk>   // streaming
suspend fun generateStructured(request: AiRequest, schema: JsonSchema): JsonElement
}
AiRequest = system prompt, message history, temperature, max tokens, optional tools
AiProviderRegistry (Hilt multibinding) + AiRouter that picks the active
provider from DataStore and falls back on failure.
Implementations, each in its own file behind the same interface:
- GeminiProvider: Gemini via Firebase AI Logic SDK or the Gemini API with
  Google sign-in. Show the auth flow (Credential Manager / Google Identity
  Services). Explain trade-offs: user's Google account vs API key.
- ByoKeyProvider (OpenAI-compatible and Anthropic-compatible): user enters
  base URL, model, key; key stored in EncryptedSharedPreferences/Keystore.
- OnDeviceProvider stub (Gemini Nano via AICore) for offline use; feature-flagged.
- FakeProvider for tests and previews.
  Add a PromptLibrary: versioned system prompts per task (explain, quiz,
  scenario, daily-dose, news-summary) with an "expert persona" per domain
  (Linux, Go, Python, Git, AWS, GCP, Kubernetes). Prompts live in assets,
  not hardcoded in ViewModels. Require structured JSON for quizzes and
  the daily dose, and validate it before use.
  Never assume a model's facts are current: news and cloud-service facts
  must come from fetched sources, and the tutor must say when unsure.

CONTENT MODEL
Topic tree (Room): Domain > Topic > Concept. Seed with a JSON asset
covering the seven domains, about 10 concepts each, each with: title,
summary, difficulty 1-5, tags, prerequisites. AI generates depth on
demand and caches it in Room with a "generatedBy + promptVersion" field.
Spaced repetition: SM-2 style scheduler in a pure Kotlin class with unit tests.

DAILY DOSE + NEWS
- WorkManager periodic job (user-chosen time) picks the next concept
  (weakest topic + due reviews) and posts a notification.
- NewsRepository with pluggable NewsSource interface. Implement RSS/Atom
  sources (configurable list; defaults for DevOps, cloud provider blogs,
  Kubernetes, and security advisories such as CISA and major vendor
  security feeds). Dedupe, cache, mark read, offline reading.
- AI summarises each article into: TL;DR, why it matters to a DevOps
  engineer, action items. Always link to the original source.
- Respect robots/ToS; fetch only feeds and public pages.

READ ALOUD (audiobook mode)
Define TtsEngine interface in :core:tts: speak(queue), pause, resume, seek by
paragraph, setRate, setVoice, state: StateFlow<PlaybackState>.
Implementation: Android TextToSpeech, run inside a foreground
MediaSessionService with Media3 session so it works with lock screen,
Bluetooth controls, and notification controls. Features: paragraph-level
chunking, highlight the current paragraph in the reader, speed control,
sleep timer, queue of articles/concepts, resume position stored in Room.
Make the engine swappable so a cloud neural voice can be added later.
Strip code blocks and read them as "code block omitted" unless the
user enables reading code.

NAVIGATION (multi-screen)
Bottom bar: Home, Learn, News, Progress, Settings.
- Home: today's concept card, streak, due reviews, "Listen" button
- Learn: topic tree > concept page (explain, quiz, scenario drill, ask tutor)
- Tutor: full-screen chat with streaming, domain selector, save-to-notes
- News: feed > reader with listen controls and AI summary
- Progress: mastery per domain, streak calendar, review queue, error log
- Settings: AI provider, account, voice, schedule, data export/import
  Add a persistent mini-player above the bottom bar when audio is active.

QUALITY BARS
- Offline-first: everything cached in Room works with no network
- All network and AI errors surface as typed Result states, with retry UI
- Secrets never in source or logs; add ProGuard/R8 rules
- Unit tests: SRS scheduler, AiRouter fallback, JSON validation, repositories
  (with FakeProvider); one Compose UI test per screen's happy path
- Accessibility: TalkBack labels, dynamic type, contrast; dark theme
- Light/dark Material 3 theme; a restrained dark navy and amber palette, with
  a serif display font for headings and a monospace for code

DELIVERABLES, IN THIS ORDER
1. Architecture overview and module dependency diagram (Mermaid)
2. Gradle setup: settings.gradle.kts, version catalog, module build files
3. :core:ai complete (interfaces, router, Gemini + BYO-key + Fake providers)
4. :core:tts complete (engine + media session service)
5. Room schema, seed JSON, repositories
6. Navigation graph and each feature screen with ViewModel and UI state
7. WorkManager daily dose + notification
8. Tests, then a README: how to run, how to add a new AiProvider or
   NewsSource in under 20 lines
   Generate in small verified steps; after each step list what compiles and
   what is stubbed. Ask me before making any irreversible choice (package name,
   auth approach).