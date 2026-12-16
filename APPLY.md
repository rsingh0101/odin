# Applying the Odin Android release automation bundle

This is an overlay bundle for `rsingh0101/odin`. It replaces the Android CI and Play release workflows, adds a production rollout workflow and Play API helper scripts, revises content publishing to handle optional R2 configuration safely, and updates the README.

## Apply

From the root of a fresh clone of `https://github.com/rsingh0101/odin`:

1. Create a working branch:
   `git switch -c automation/android-evidence-and-safe-play-release`
2. Extract this ZIP into the repository root, preserving folder paths and allowing existing files to be replaced.
3. Review:
   `git diff --check`
   `git status --short`
4. Run locally:
   `python -m unittest discover -s tools/play/tests -v`
   `python -m unittest discover -s tools/refresh/tests -v`
5. Commit and push the branch, then open a pull request to `main`.

## Important

- Do not run the Play Store workflow until the Play service account, signing secrets and GitHub Environments are configured.
- Create the `play-testing` and `production` environments. Configure at least one required reviewer and restrict branches to `main` for `production`.
- The emulator smoke test verifies app startup and captures a screenshot. It is not a full automated UI regression suite.
- Google Play publication remains a deliberate manual GitHub Actions dispatch. Production jobs wait for the `production` environment approval rule.
- The ZIP does not include credentials, keystores, service-account JSON or private keys.
