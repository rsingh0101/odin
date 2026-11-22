---
name: odin-monthly-refresh
description: Monthly content refresh for the Odin handbook app. Use when running or reviewing the month-end pipeline - turning machine-collected upstream changes (tools/refresh/changes.json) into plain-language Release Watch entries, rewriting release-note highlights, and flagging anything a human must review. Do not use for app code changes.
---

# Odin monthly content refresh

This skill runs **between** `refresh.py apply` and `refresh.py validate` in `.github/workflows/content-refresh.yml`.
The pipeline has already collected upstream items from allowlisted official feeds and written Release Watch
sections that contain only raw titles and summaries. Your job is to make those sections readable and to make
the release notes accurate. You do not decide what is published; the validator and a human reviewer do.

## Inputs

- `build/refresh/changes.json` - normalised upstream items: `stack`, `kind` (release | security | news), `cls`
  (feature | patch | prerelease | security | info), `title`, `url`, `published`, `summary`, and `extra`.
- `build/refresh/apply-summary.json` - what was written, which stacks had no handbook, and the release-notes path.
- `release-notes/YYYY-MM.md` - the notes file; the block between `<!-- highlights:start -->` and `<!-- highlights:end -->` is yours.
- The Release Watch sections in `app/src/main/assets/handbook/*_handbook*.json` whose `verificationNote` starts with "Machine-collected".

If `apply-summary.json` says `"changed": false`, stop: there is nothing to do. Do not invent content for a quiet month.

## Hard rules

1. **Every claim must trace to `changes.json`.** A version number, date, CVE, or "is being actively exploited" must
   match an item in that file. If you cannot point to the item, delete the claim.
2. **Never touch concept packs** (`aws.json`, `gcp.json`, `git.json`, `go.json`, `linux.json`, `python.json`,
   `security.json`, `kubernetes.json`, `terraform.json`, `java.json`, `rust.json`, `cicd.json`, and the other
   files under `../../app/odin-handbook-pack`). They are curated baseline content.
3. **Never change or delete an existing section or block ID.** IDs key learner progress and bookmarks in Room.
4. **Never rewrite existing handbook prose** unless a human asked for it. Only Release Watch sections are yours to edit.
5. **Plain language, no jargon, no hype.** Sentences a learner can read in ten seconds. Keep each Release Watch
   block under 120 words (the validator enforces it).
6. **Do not add sources.** Links must stay on hosts listed in `tools/refresh/refresh_config.json` `allowedHosts`.
   The validator rejects anything else.
7. **Keep `verificationNote` honest.** Leave "Machine-collected ... pending editorial review" in place. Only
   change it to say what you actually checked, e.g. "Reviewed 2026-11-30 against the linked release notes."

## Steps

1. **Read the changes.** Open `changes.json`. Group items by stack and note the security items first.
2. **Rewrite highlights.** Replace the lines between the highlight markers in `release-notes/YYYY-MM.md` with
   at most 8 bullets, most important first:
    - Security items (`cls: security`) first, one bullet each, naming the product and CVE and linking the entry.
    - Feature releases (`cls: feature`) next: "Go 1.27 released (2026-11-18)" style.
    - One bullet for patch-release volume if there are many; do not list every patch.
    - Skip prereleases entirely. They are excluded at collection time anyway.
      Keep the markers themselves unchanged.
3. **Tidy Release Watch wording (optional, only where it reads badly).** Edit the `content` of a Release Watch
   block in place only if it is clumsy or misleading, and keep it under 120 words. If you edit any existing block,
   you must also update that section's `verificationNote` so the validator's annotation rule passes.
   If you change a parts file's text, bump its version with
   `python3 tools/refresh/refresh.py bump <file>.json`.
4. **Flag for humans.** Under "Needs human review" in the notes, add a bullet for anything you were unsure of:
   a security item whose product you could not match to an Odin stack, a feature release whose URL looked generic,
   or a stack listed as unmapped.
5. **Run the gate yourself.**
   ```
   python3 tools/refresh/refresh.py validate --base-ref origin/main --bot
   python3 -m unittest discover -s tools/refresh/tests
   ```
   Fix anything that fails. Do not edit `known_issues.json` to hide a new error. If an error is in pre-existing
   content, leave it for a human and say so in the notes.
6. **Report.** Reply with a short summary: items used, sections added, anything flagged. Do not repeat the notes file.

## Things this skill must not do

- Do not write marketing copy, opinions about a vendor, or predictions.
- Do not summarise upstream release notes from memory. Use only the title and summary captured in `changes.json`.
- Do not create a new handbook file, a new stack, or a new pack.
- Do not push, merge, or tag. The workflow opens a pull request; a human merges it.

## Release notes format

The file has these sections, in order: title, generated line, highlights (yours), "Handbook changes" table,
"Upstream changes by technology", and "Needs human review". Keep that order so the app's release history stays consistent month to month.
