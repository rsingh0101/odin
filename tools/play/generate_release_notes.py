#!/usr/bin/env python3
# Generate a Play Store whats-new file from recent Git commit subjects.

from __future__ import annotations

import re
import subprocess
from pathlib import Path


def recent_subjects() -> list[str]:
    try:
        tag = subprocess.run(
            ["git", "describe", "--tags", "--abbrev=0"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        command = ["git", "log", f"{tag}..HEAD", "--no-merges", "--pretty=%s", "-n", "30"]
    except subprocess.CalledProcessError:
        command = ["git", "log", "--no-merges", "--pretty=%s", "-n", "20"]

    result = subprocess.run(command, check=True, capture_output=True, text=True)
    subjects = []
    seen = set()
    for raw in result.stdout.splitlines():
        subject = re.sub(r"\s+", " ", raw).strip()
        if not subject or subject in seen:
            continue
        if subject.lower().startswith(("merge ", "content: monthly handbook refresh")):
            continue
        seen.add(subject)
        subjects.append(subject)
    return subjects


def main() -> None:
    subjects = recent_subjects()
    text = (
        "\n".join(f"• {subject}" for subject in subjects[:8])
        if subjects else "Maintenance and reliability improvements."
    )
    text = text[:490].rstrip()
    output = Path("distribution/whatsnew")
    output.mkdir(parents=True, exist_ok=True)
    (output / "whatsnew-en-US").write_text(text + "\n", encoding="utf-8")
    print(f"Generated {output / 'whatsnew-en-US'}")


if __name__ == "__main__":
    main()
