#!/usr/bin/env python3
"""Safely update an existing Google Play production staged rollout."""

from __future__ import annotations

import copy
import json
import os
import sys
from typing import Any


class RolloutError(ValueError):
    """Raised when a requested rollout transition is invalid or unsafe."""


def update_track_release(
    track_resource: dict[str, Any],
    version_code: int | str,
    action: str,
    rollout_percent: int | None = None,
) -> dict[str, Any]:
    """Return an updated production track without mutating the input."""
    if track_resource.get("track") != "production":
        raise RolloutError("This tool only modifies the production track.")

    releases = track_resource.get("releases")
    if not isinstance(releases, list):
        raise RolloutError("The production track has no releases to update.")

    expected_code = str(version_code)
    matches = [
        (index, release)
        for index, release in enumerate(releases)
        if expected_code in {str(code) for code in release.get("versionCodes", [])}
    ]
    if len(matches) != 1:
        raise RolloutError(
            f"Expected exactly one production release with version code {expected_code}; "
            f"found {len(matches)}."
        )

    index, current = matches[0]
    current_status = current.get("status")
    updated = copy.deepcopy(track_resource)
    target = updated["releases"][index]
    old_fraction = target.get("userFraction")

    if action in {"advance", "resume"}:
        expected_status = "inProgress" if action == "advance" else "halted"
        if current_status != expected_status:
            raise RolloutError(
                f"Cannot {action} a release with status {current_status!r}; "
                f"expected {expected_status!r}."
            )
        if rollout_percent is None or not 1 <= int(rollout_percent) <= 99:
            raise RolloutError("rollout_percent must be between 1 and 99.")
        new_fraction = int(rollout_percent) / 100.0
        if old_fraction is not None and new_fraction < float(old_fraction):
            raise RolloutError(
                f"Rollout cannot move backwards from {float(old_fraction) * 100:g}% "
                f"to {int(rollout_percent)}%."
            )
        target["status"] = "inProgress"
        target["userFraction"] = new_fraction

    elif action == "halt":
        if current_status != "inProgress":
            raise RolloutError(
                f"Cannot halt a release with status {current_status!r}; expected 'inProgress'."
            )
        target["status"] = "halted"
        # Retain the fraction so a later resume cannot reduce exposure.

    elif action == "complete":
        if current_status != "inProgress":
            raise RolloutError(
                f"Cannot complete a release with status {current_status!r}; expected 'inProgress'."
            )
        target["status"] = "completed"
        target.pop("userFraction", None)

    else:
        raise RolloutError(f"Unsupported action: {action!r}")

    return updated


def main() -> int:
    service_account_json = os.environ.get("PLAY_SERVICE_ACCOUNT_JSON", "")
    package_name = os.environ.get("PLAY_PACKAGE_NAME", "")
    version_code = os.environ.get("PLAY_VERSION_CODE", "")
    action = os.environ.get("PLAY_ROLLOUT_ACTION", "")
    percent_text = os.environ.get("PLAY_ROLLOUT_PERCENT", "")

    if not service_account_json or not package_name or not version_code or not action:
        print("Missing one or more required PLAY_* environment variables.", file=sys.stderr)
        return 2

    edit_id = None
    publisher = None
    try:
        version_number = int(version_code)
        percent = int(percent_text) if percent_text else None
        account_info = json.loads(service_account_json)

        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        credentials = service_account.Credentials.from_service_account_info(
            account_info,
            scopes=["https://www.googleapis.com/auth/androidpublisher"],
        )
        publisher = build(
            "androidpublisher",
            "v3",
            credentials=credentials,
            cache_discovery=False,
        )

        edit = publisher.edits().insert(packageName=package_name, body={}).execute()
        edit_id = edit["id"]
        current_track = publisher.edits().tracks().get(
            packageName=package_name,
            editId=edit_id,
            track="production",
        ).execute()

        updated_track = update_track_release(
            current_track,
            version_number,
            action,
            percent,
        )
        publisher.edits().tracks().update(
            packageName=package_name,
            editId=edit_id,
            track="production",
            body=updated_track,
        ).execute()
        commit = publisher.edits().commit(
            packageName=package_name,
            editId=edit_id,
        ).execute()

        target = next(
            release
            for release in updated_track["releases"]
            if str(version_number) in {str(code) for code in release.get("versionCodes", [])}
        )
        print(json.dumps({
            "packageName": package_name,
            "track": "production",
            "versionCode": version_number,
            "action": action,
            "status": target["status"],
            "rolloutPercent": (
                round(float(target["userFraction"]) * 100, 2)
                if "userFraction" in target else None
            ),
            "editId": edit_id,
            "committed": True,
            "commitResponse": commit,
        }, indent=2))
        return 0

    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"Invalid rollout request: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        if edit_id and publisher is not None:
            try:
                publisher.edits().delete(
                    packageName=package_name,
                    editId=edit_id,
                ).execute()
            except Exception:
                pass
        print(f"Google Play rollout operation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
