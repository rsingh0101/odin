# Odin: improvement review

Scope: repository snapshot at HEAD (shallow clone, 2026-11-22). This review covers the handbook content,
the repo hygiene, and the refresh tooling. It is not a full audit of the Kotlin app; the Android code was
sampled, not read end to end.

## Verified findings

| # | Area | Finding | Evidence | Severity |
|---|------|---------|----------|----------|
| 1 | CI | No GitHub Actions at all. Nothing checks handbook integrity on a pull request. | `git ls-tree` finds 0 workflow files | High |
| 2 | Content | Six concepts reference IDs that exist in no installed pack: `go.basics`, `aws.elb`, `gcp.gke`, `sec.containers`, `sec.leastpriv`, `sec.secrets`. The validator mirrors the importer rules, which skip a concept whose related link is missing. | `refresh.py validate` (listed in `tools/refresh/known_issues.json`) | High |
| 3 | Content | Two handbook schemas coexist: parts/chapters/sections (rich, app-authored) and flat `concepts` packs (curated baseline). Their rules differ and only the packs have runtime checks. | file structure | Medium |
| 4 | Repo hygiene | `.gitignore` covers `local.properties` but not keystores or env files. Nothing in the repo today, so this is preventive. | `.gitignore` | Low |
| 5 | Repo hygiene | Root holds four loose Markdown files (`README-INTEGRATE.md`, `Requirements.md`, `audit_report.artifact.md`, `README.md`). Several are working notes that belong in `docs/`. | `git ls-tree` | Low |
| 6 | Tests | Only three test sources across 54 Kotlin files. Handbook integrity was untested before this work. | file counts | Medium |

## Recommendations, in order

1. **Fix the six dangling references** (finding 2). Either add the missing concept or retarget the link.
   Then remove the entries from `tools/refresh/known_issues.json`. The validator tells you when an entry is stale.
2. **Keep the validation workflow** (`.github/workflows/content-validate.yml`). It runs on any PR that touches
   handbook content and fails only on new problems.
3. **Add an Android build workflow** (`./gradlew testDebugUnitTest assembleDebug`). This repo has no build gate yet.
   Verify the exact Gradle task names against `app/build.gradle.kts` before enabling it.
4. **Extend `.gitignore`** with `*.jks`, `*.keystore`, `.env`, `google-services.json`.
5. **Move the working notes into `docs/`** and keep `README.md` as the only root document.
6. **Decide the content versioning scheme.** The refresh pipeline uses `YYYY.M.N` per handbook and for the
   overall content release. Keep the app's `versionName` separate, so a content-only release does not look like an app release.

## What the refresh pipeline adds

- `.claude/skills/odin-monthly-refresh/SKILL.md`: the Claude-side procedure for turning machine-collected
  upstream changes into plain-language Release Watch entries and release notes.
- `.github/workflows/content-refresh.yml`: runs daily, does real work only on the last day of the month
  (or on manual dispatch), then opens a pull request. It never pushes to `main`.
- `.github/workflows/content-validate.yml`: the PR gate.
- `tools/refresh/`: deterministic collector, applier and validator, with 20 unit tests.

## Limits of this review

- The sandbox used to build this could not reach the upstream feeds (the egress proxy returned 403). The
  pipeline is verified against recorded fixtures and against a scratch copy of the real handbook files.
  The first live run must be a manual `workflow_dispatch` with `dry_run: true`.
- The Claude polish step in the refresh workflow is optional and skipped unless `ANTHROPIC_API_KEY` is set.
  Check the current inputs of `anthropics/claude-code-action` before enabling it.
