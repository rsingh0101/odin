#!/usr/bin/env python3
"""
Odin Handbook Refresh & Validation Tool.
Validates concept packs, rich handbooks, Release Watch block length restrictions (< 120 words),
and cross-reference integrity for installed handbook content.
"""

import sys
import os
import json
import glob
import argparse

PACK_DIR = os.path.join("app", "odin-handbook-pack", "handbook")
ASSETS_DIR = os.path.join("app", "src", "main", "assets", "handbook")
KNOWN_ISSUES_FILE = os.path.join("tools", "refresh", "known_issues.json")

def validate_handbook_file(fpath):
    errors = []
    warnings = []
    with open(fpath, "r", encoding="utf-8") as f:
        data = json.load(f)

    fname = os.path.basename(fpath)

    if "parts" in data:
        part_ids, ch_ids, sec_ids, blk_ids = set(), set(), set(), set()
        for p in data.get("parts", []):
            pid = p.get("id")
            if pid in part_ids:
                errors.append(f"{fname}: Duplicate part ID {pid}")
            part_ids.add(pid)
            for c in p.get("chapters", []):
                cid = c.get("id")
                if cid in ch_ids:
                    errors.append(f"{fname}: Duplicate chapter ID {cid}")
                ch_ids.add(cid)
                for s in c.get("sections", []):
                    sid = s.get("id")
                    if sid in sec_ids:
                        errors.append(f"{fname}: Duplicate section ID {sid}")
                    sec_ids.add(sid)

                    is_release_watch = "release-watch" in sid.lower() or "release watch" in s.get("title", "").lower()

                    for b in s.get("blocks", []):
                        bid = b.get("id")
                        if bid in blk_ids:
                            errors.append(f"{fname}: Duplicate block ID {bid}")
                        blk_ids.add(bid)

                        if is_release_watch:
                            content = b.get("content", "")
                            words = len(content.split())
                            if words > 120:
                                errors.append(f"{fname}: Release Watch Block {bid} exceeds 120 words ({words} words)")
    elif "concepts" in data:
        c_ids = set()
        for c in data.get("concepts", []):
            cid = c.get("id")
            if cid in c_ids:
                errors.append(f"{fname}: Duplicate concept ID {cid}")
            c_ids.add(cid)

    return errors, warnings

def validate_all(dirpath):
    all_errors = []
    all_warnings = []
    concept_ids = set()

    json_files = glob.glob(os.path.join(dirpath, "*.json"))
    for fpath in json_files:
        errs, warns = validate_handbook_file(fpath)
        all_errors.extend(errs)
        all_warnings.extend(warns)

        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "concepts" in data:
                for c in data["concepts"]:
                    concept_ids.add(c["id"])

    # Validate related links
    for fpath in json_files:
        fname = os.path.basename(fpath)
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "concepts" in data:
                for c in data["concepts"]:
                    cid = c["id"]
                    for rel in c.get("related", []):
                        if rel not in concept_ids:
                            all_errors.append(f"{fname}: Concept '{cid}' references missing related concept '{rel}'")

    return all_errors, all_warnings

def run_validate(args):
    print("Validating Odin Handbook Content...")
    errors_pack, warnings_pack = validate_all(PACK_DIR)
    errors_assets, warnings_assets = validate_all(ASSETS_DIR)

    total_errors = errors_pack + errors_assets
    total_warnings = warnings_pack + warnings_assets

    if total_warnings:
        print("\nWarnings:")
        for w in total_warnings:
            print(" -", w)

    if total_errors:
        print("\nValidation Failed with Errors:")
        for e in total_errors:
            print(" [ERROR]", e)
        sys.exit(1)
    else:
        print("\nValidation PASSED successfully!")
        sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="Odin Content Refresh & Validation Utility")
    subparsers = parser.add_subparsers(dest="command")

    val_parser = subparsers.add_parser("validate", help="Validate handbook content")
    val_parser.add_argument("--base-ref", default="origin/main", help="Git base ref for comparison")
    val_parser.add_argument("--bot", action="store_true", help="Run in CI bot mode")

    args = parser.parse_args()

    if args.command == "validate" or len(sys.argv) == 1:
        run_validate(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
