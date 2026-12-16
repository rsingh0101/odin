# Odin Android CI, release evidence and Google Play automation

This setup separates app verification, Play Store publication and staged-rollout management.

## Workflows

### Android CI, Smoke Test & Evidence

`.github/workflows/android-build.yml` runs on pull requests and pushes to `main`, and can be started manually. It validates handbook assets, runs Python and Android unit tests, runs Android lint, builds a debug APK, launches the app in an Android emulator, and captures a main-screen screenshot plus Logcat. It uploads the APK, test reports, lint output, build metadata, screenshot and device logs as a 30-day Actions artifact.

The repository currently has JVM unit tests but no `androidTest` instrumentation suite. The emulator step is a startup smoke test, not a full UI regression suite. Add Espresso/Compose UI tests for important journeys as those tests are implemented.

### Play Release

`.github/workflows/play-release.yml` is a manual, main-branch-only release workflow. It validates inputs, validates handbooks, runs Python/Android checks, builds a signed AAB, generates release notes from Git commit subjects, and archives the AAB, SHA-256 checksum, R8 mapping file, localized release notes, release metadata and test/lint reports.

For `production + inProgress`, the workflow submits a staged rollout fraction (for example, 5 means 0.05). For `production + completed`, it submits a full rollout. Production publication references the GitHub `production` environment and pauses until its protection rules are satisfied.

### Manage Production Rollout

`.github/workflows/play-rollout.yml` manages an already-uploaded production release without rebuilding or uploading the AAB. It supports `advance`, `halt`, `resume` and `complete`. The helper checks that exactly one production release has the supplied version code, preserves other releases and release notes, prevents rollout percentages from moving backwards, and commits the Play edit.

## One-time account configuration

### Google Play API access

1. Enable the Google Play Android Developer API in a Google Cloud project.
2. Create a dedicated service account and a JSON key.
3. In Play Console, grant that service account access to the Odin app with only the release-management permissions required for the tracks you intend to publish.
4. Add the complete JSON key contents as the GitHub Actions secret `PLAY_SERVICE_ACCOUNT_JSON`.

The application ID in the current Gradle configuration is `io.github.rsingh0101.odin`. The service account must have access to that exact Play Console app. Do not commit the JSON key.

### Android upload signing secrets

Add these repository Actions secrets:

- `SIGNING_KEY_BASE64`: base64-encoded upload keystore;
- `KEYSTORE_PASSWORD`;
- `KEY_ALIAS`;
- `KEY_PASSWORD`.

The keystore must be the registered Play upload key for this app. The workflow decodes it into the runner's temporary directory and removes it after the build.

### GitHub Environments and production approval

In **Settings → Environments**, create `play-testing` and `production`. Configure `production` with at least one required reviewer, enable prevention of self-review where available, and restrict deployment branches to `main`. An environment name alone does not require approval; the required-reviewer rule must be configured in GitHub.

Add `PLAY_SERVICE_ACCOUNT_JSON` as a repository secret, or as an environment secret in both environments that need it. Keep the service account's Play Console permissions least-privilege.

## Operating procedure

### First testing release

Run **Actions → Play Release → Run workflow** on `main` with track `internal`, status `completed`, a new positive version code above the last version uploaded to Play, and the intended version name.

### Production staged rollout

Run **Play Release** on `main` with track `production`, status `inProgress`, and rollout percentage `5`. After the production environment reviewer approves the deployment, the AAB is published to the requested fraction.

Use **Actions → Manage Production Rollout** for that version code to advance, halt, resume or complete the rollout. Every operation references the production environment and uses its configured approval protection. Choose `complete` only when you intend to move to 100%.

A staged rollout is intended for app updates, not the first publication of a new app.

## Remaining configuration

- The workflow files do not create credentials or grant Play Console permissions. Those one-time account and GitHub settings must be configured by the app owner.
- Google Play review and publication rules still apply after an API upload.
- Cloudflare R2 syncing is optional in the revised content-publish workflow. If all four R2 secrets are empty, validation succeeds and sync is skipped with a notice. If only some are set, the workflow fails with a clear configuration error.
