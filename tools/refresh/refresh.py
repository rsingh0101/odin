#!/usr/bin/env python3
"""
Odin Handbook Monthly Refresh & Validation Pipeline.
- `ingest`: Pulls official releases/changelogs for a YYYY-MM cycle into Release Watch sections.
- `validate`: Enforces schema integrity, official source allowlists, and block length limits.
"""

import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ASSETS_DIR = os.path.join("app", "src", "main", "assets", "handbook")
USER_AGENT = "Odin-Handbook-Refresh-Bot/1.0"

# Official source registry per domain
OFFICIAL_SOURCES = {
    "kubernetes": [
        {"type": "github_release", "repo": "kubernetes/kubernetes", "name": "Kubernetes Releases"},
    ],
    "terraform": [
        {"type": "github_release", "repo": "hashicorp/terraform", "name": "Terraform Releases"},
    ],
    "go": [
        {"type": "github_release", "repo": "golang/go", "name": "Go Releases"},
    ],
    "rust": [
        {"type": "github_release", "repo": "rust-lang/rust", "name": "Rust Releases"},
    ],
    "aws": [
        {"type": "rss", "url": "https://aws.amazon.com/about-aws/whats-new/recent/feed/", "name": "AWS What's New"},
    ],
    "gcp": [
        {"type": "rss", "url": "https://cloud.google.com/feeds/gcp-release-notes.xml", "name": "GCP Release Notes"},
    ],
}

ALLOWED_SOURCE_DOMAINS = (
    "github.com",
    "aws.amazon.com",
    "docs.aws.amazon.com",
    "cloud.google.com",
    "kubernetes.io",
    "go.dev",
    "python.org",
    "docs.python.org",
    "rust-lang.org",
    "kernel.org",
    "developer.hashicorp.com",
    "git-scm.com",
    "owasp.org",
)


def http_get(url: str) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def clean_summary(text: str, max_words: int = 95) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    words = text.split()
    if len(words) > max_words:
        return " ".join(words[:max_words]) + "..."
    return text


def fetch_github_releases(repo: str, source_name: str, cycle: str) -> list[dict]:
    url = f"https://api.github.com/repos/{repo}/releases?per_page=10"
    items = []
    try:
        releases = json.loads(http_get(url).decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f" [WARN] Failed fetching {repo}: {exc}", file=sys.stderr)
        return items

    for rel in releases:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        published = (rel.get("published_at") or "")[:10]
        if not published.startswith(cycle):
            continue
        tag = rel.get("tag_name", "unknown")
        items.append({
            "id": f"rw-{repo.split('/')[-1]}-{tag.lower().replace('.', '-')}",
            "type": "release_watch",
            "title": f"{source_name}: {tag}",
            "content": clean_summary(rel.get("body") or f"Official release {tag} published."),
            "source_name": source_name,
            "source_url": rel.get("html_url", f"https://github.com/{repo}/releases"),
            "published_at": published,
            "verified_at": datetime.date.today().isoformat(),
            "cycle_id": cycle,
        })
    return items


def fetch_rss_feed(feed_url: str, source_name: str, cycle: str, limit: int = 5) -> list[dict]:
    items = []
    try:
        root = ET.fromstring(http_get(feed_url))
    except (urllib.error.URLError, ET.ParseError) as exc:
        print(f" [WARN] Failed fetching {feed_url}: {exc}", file=sys.stderr)
        return items

    # Supports both RSS <item> and Atom <entry>
    entries = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    for idx, entry in enumerate(entries):
        if len(items) >= limit:
            break
        title = (entry.findtext("title") or entry.findtext("{http://www.w3.org/2005/Atom}title") or "").strip()
        link = (entry.findtext("link") or "").strip()
        if not link:
            link_el = entry.find("{http://www.w3.org/2005/Atom}link")
            link = link_el.attrib.get("href", "") if link_el is not None else ""
        desc = (
            entry.findtext("description")
            or entry.findtext("{http://www.w3.org/2005/Atom}summary")
            or entry.findtext("{http://www.w3.org/2005/Atom}content")
            or ""
        )
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:32] or str(idx)
        items.append({
            "id": f"rw-{cycle}-{slug}",
            "type": "release_watch",
            "title": title or f"{source_name} Update",
            "content": clean_summary(desc),
            "source_name": source_name,
            "source_url": link,
            "published_at": f"{cycle}-01",
            "verified_at": datetime.date.today().isoformat(),
            "cycle_id": cycle,
        })
    return items


def resolve_handbook_file(domain: str) -> str | None:
    candidates = [
        os.path.join(ASSETS_DIR, f"{domain}_handbook_odin_ready.json"),
        os.path.join(ASSETS_DIR, f"{domain}_handbook.json"),
        os.path.join(ASSETS_DIR, f"{domain}.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def upsert_release_watch(handbook_path: str, new_blocks: list[dict], cycle: str) -> int:
    with open(handbook_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "parts" not in data or not data["parts"]:
        return 0

    # Find or create a dedicated Release Watch section in the last part/chapter
    target_section = None
    for part in data["parts"]:
        for ch in part.get("chapters", []):
            for sec in ch.get("sections", []):
                if "release-watch" in sec.get("id", "").lower():
                    target_section = sec
                    break

    if target_section is None:
        last_part = data["parts"][-1]
        last_chapter = last_part.setdefault("chapters", [{"id": "ch-updates", "title": "Release Watch", "sections": []}])[-1]
        target_section = {
            "id": f"sec-release-watch-{os.path.basename(handbook_path).split('_')[0]}",
            "title": "Release Watch",
            "blocks": [],
        }
        last_chapter.setdefault("sections", []).append(target_section)

    existing_ids = {b.get("id") for b in target_section.get("blocks", [])}
    existing_urls = {b.get("source_url") for b in target_section.get("blocks", []) if b.get("source_url")}
    added = 0

    for blk in new_blocks:
        if blk["id"] in existing_ids or (blk["source_url"] and blk["source_url"] in existing_urls):
            continue
        target_section.setdefault("blocks", []).insert(0, blk)
        existing_ids.add(blk["id"])
        added += 1

    if added > 0:
        data["last_refreshed_cycle"] = cycle
        with open(handbook_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")

    return added


def is_allowed_source(url: str) -> bool:
    try:
        host = urllib.parse.urlparse(url).netloc.lower()
        return any(host == d or host.endswith("." + d) for d in ALLOWED_SOURCE_DOMAINS)
    except ValueError:
        return False


def validate_handbook_file(fpath: str, strict: bool = False) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    fname = os.path.basename(fpath)

    with open(fpath, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "parts" not in data:
        return errors, warnings

    part_ids, ch_ids, sec_ids, blk_ids = set(), set(), set(), set()
    for p in data.get("parts", []):
        pid = p.get("id")
        if not pid or pid in part_ids:
            errors.append(f"{fname}: Missing or duplicate part ID '{pid}'")
        part_ids.add(pid)

        for c in p.get("chapters", []):
            cid = c.get("id")
            if not cid or cid in ch_ids:
                errors.append(f"{fname}: Missing or duplicate chapter ID '{cid}'")
            ch_ids.add(cid)

            for s in c.get("sections", []):
                sid = s.get("id", "")
                if not sid or sid in sec_ids:
                    errors.append(f"{fname}: Missing or duplicate section ID '{sid}'")
                sec_ids.add(sid)

                is_rw = "release-watch" in sid.lower() or "release watch" in s.get("title", "").lower()

                for b in s.get("blocks", []):
                    bid = b.get("id")
                    if not bid or bid in blk_ids:
                        errors.append(f"{fname}: Missing or duplicate block ID '{bid}'")
                    blk_ids.add(bid)

                    content = (b.get("content") or "").strip()
                    if not content:
                        errors.append(f"{fname}: Block '{bid}' has empty content")

                    if is_rw:
                        words = len(content.split())
                        if words > 120:
                            errors.append(f"{fname}: Release Watch block '{bid}' exceeds 120 words ({words})")

                        src_url = b.get("source_url", "")
                        cycle_id = b.get("cycle_id", "")
                        if not src_url or not is_allowed_source(src_url):
                            errors.append(f"{fname}: Release Watch block '{bid}' has missing/unapproved source_url '{src_url}'")
                        if not re.match(r"^\d{4}-\d{2}$", cycle_id):
                            errors.append(f"{fname}: Release Watch block '{bid}' has invalid cycle_id '{cycle_id}'")
                    elif strict and not b.get("source_url"):
                        warnings.append(f"{fname}: Block '{bid}' is missing a source_url citation")

    return errors, warnings


def validate_all(target_dir: str, strict: bool = False) -> tuple[list[str], list[str]]:
    all_errors, all_warnings = [], []
    if not os.path.exists(target_dir):
        return all_errors, all_warnings
    for fpath in sorted(glob.glob(os.path.join(target_dir, "*.json"))):
        if os.path.basename(fpath) == "manifest.json":
            continue
        errs, warns = validate_handbook_file(fpath, strict=strict)
        all_errors.extend(errs)
        all_warnings.extend(warns)
    return all_errors, all_warnings


def generate_or_update_manifest(cycle: str):
    manifest_path = os.path.join(ASSETS_DIR, "manifest.json")
    existing_data = {}
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
        except Exception as exc:
            print(f" [WARN] Could not parse existing manifest.json: {exc}", file=sys.stderr)

    existing_handbooks = {}
    for item in existing_data.get("handbooks", []):
        if isinstance(item, dict) and "file" in item:
            existing_handbooks[item["file"]] = item

    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    handbook_files = sorted(glob.glob(os.path.join(ASSETS_DIR, "*.json")))
    new_handbooks = []

    for fpath in handbook_files:
        fname = os.path.basename(fpath)
        if fname == "manifest.json":
            continue

        with open(fpath, "rb") as f:
            content_bytes = f.read()
        sha256_hex = hashlib.sha256(content_bytes).hexdigest()

        prev_entry = existing_handbooks.get(fname, {})
        prev_sha = prev_entry.get("sha256")
        prev_updated_at = prev_entry.get("updated_at")

        if prev_sha == sha256_hex and prev_updated_at:
            updated_at = prev_updated_at
        else:
            updated_at = now_iso

        new_handbooks.append({
            "file": fname,
            "sha256": sha256_hex,
            "updated_at": updated_at
        })

    existing_data["schema_version"] = existing_data.get("schema_version", 1)
    existing_data["cycle"] = cycle
    existing_data["handbooks"] = new_handbooks

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f" [OK] Updated {manifest_path} with schema_version={existing_data['schema_version']}, cycle={cycle}, {len(new_handbooks)} handbooks.")


def run_ingest(args):
    cycle = args.cycle or datetime.date.today().strftime("%Y-%m")
    print(f"Ingesting official updates for cycle {cycle}...")
    total_added = 0

    for domain, sources in OFFICIAL_SOURCES.items():
        hpath = resolve_handbook_file(domain)
        if not hpath:
            print(f" [SKIP] No canonical handbook JSON found for '{domain}' in {ASSETS_DIR}")
            continue

        collected = []
        for src in sources:
            if src["type"] == "github_release":
                collected.extend(fetch_github_releases(src["repo"], src["name"], cycle))
            elif src["type"] == "rss":
                collected.extend(fetch_rss_feed(src["url"], src["name"], cycle))

        if args.dry_run:
            print(f" [DRY-RUN] {domain}: found {len(collected)} candidate updates for {os.path.basename(hpath)}")
            continue

        added = upsert_release_watch(hpath, collected, cycle)
        total_added += added
        print(f" [OK] {domain}: added {added} new Release Watch block(s) to {os.path.basename(hpath)}")

    if not args.dry_run:
        generate_or_update_manifest(cycle)

    print(f"\nIngest complete. Total new blocks added: {total_added}")


def run_manifest(args):
    cycle = args.cycle or datetime.date.today().strftime("%Y-%m")
    print(f"Generating manifest for cycle {cycle}...")
    generate_or_update_manifest(cycle)


def run_validate(args):
    print(f"Validating canonical handbook assets in {ASSETS_DIR}...")
    all_errors, all_warnings = validate_all(ASSETS_DIR, strict=args.strict)

    if all_warnings:
        print("\nWarnings:")
        for w in all_warnings[:30]:
            print(" -", w)
        if len(all_warnings) > 30:
            print(f" ... and {len(all_warnings) - 30} more warnings")

    if all_errors:
        print("\nValidation FAILED:")
        for e in all_errors:
            print(" [ERROR]", e)
        sys.exit(1)

    print("\nValidation PASSED.")


def main():
    parser = argparse.ArgumentParser(description="Odin Handbook Monthly Refresh & Validation Tool")
    sub = parser.add_subparsers(dest="command")

    p_ingest = sub.add_parser("ingest", help="Fetch official updates for a monthly cycle")
    p_ingest.add_argument("--cycle", help="Target cycle in YYYY-MM format (default: current month)")
    p_ingest.add_argument("--dry-run", action="store_true", help="Preview updates without writing files")

    p_man = sub.add_parser("manifest", help="Generate or update manifest.json with sha256 checksums")
    p_man.add_argument("--cycle", help="Target cycle in YYYY-MM format (default: current month)")

    p_val = sub.add_parser("validate", help="Validate handbook JSON files")
    p_val.add_argument("--strict", action="store_true", help="Warn on legacy blocks missing source_url")

    args = parser.parse_args()
    if args.command == "ingest":
        run_ingest(args)
    elif args.command == "manifest":
        run_manifest(args)
    elif args.command == "validate" or len(sys.argv) == 1:
        run_validate(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()