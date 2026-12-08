#!/usr/bin/env python3
"""Apply human-approved Harvest Digest checkboxes to README.md and update harvester/seen.json."""

from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from harvest import extract_readme_urls, normalize_url

USER_AGENT = "awesome-genai-harvester/1.0 (+https://github.com/cc4i/awesome-genai)"
SSL_CTX = ssl.create_default_context()
ITEM_RE = re.compile(
    r"^- \[(?P<checked>[ xX])\] \[(?P<name>[^\]]+)\]\((?P<url>https?://[^\s)]+)\)"
    r"(?:\s+(?P<tags>(?:`\[[^\]]+\]`\s*)+))?\s*-\s*(?P<desc>.+?)\s*$"
)


def is_url_reachable(url: str, timeout: int = 10) -> tuple[bool, str]:
    """Verify an approved URL resolves cleanly before inserting into README.md."""
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
            return (resp.status < 400, f"HTTP {resp.status}")
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            return (True, f"HTTP {exc.code} (bot-protected)")
        return (False, f"HTTP {exc.code}")
    except Exception as exc:
        return (False, str(exc))


def fetch_issue_body(repo: str, issue_number: int) -> str:
    """Fetch a GitHub issue body via the REST API."""
    token = os.getenv("GITHUB_TOKEN")
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues/{issue_number}", headers=headers)
    with urllib.request.urlopen(req, timeout=15, context=SSL_CTX) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
        return data.get("body") or ""


def parse_digest_items(body: str) -> list[dict[str, Any]]:
    """Parse category headers and checkbox entries from a Harvest Digest issue body."""
    items: list[dict[str, Any]] = []
    current_category = ""
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("### "):
            current_category = stripped[4:].strip()
            continue
        match = ITEM_RE.match(stripped)
        if match and current_category:
            desc = match.group("desc").strip()
            if desc and desc[-1] not in ".!?":
                desc += "."
            tags = re.sub(r"\s+", " ", (match.group("tags") or "")).strip()
            items.append({
                "checked": match.group("checked").lower() == "x",
                "name": match.group("name").strip(),
                "url": match.group("url").strip(),
                "tags": tags,
                "desc": desc,
                "category": current_category,
            })
    return items


def insert_entry_into_readme(readme_text: str, category: str, bullet: str) -> tuple[str, bool]:
    """Insert a bullet at the end of its matching ## category section (before <details> or next ##)."""
    lines = readme_text.splitlines(keepends=True)
    header = f"## {category}"
    start_idx = None
    for idx, line in enumerate(lines):
        if line.strip() == header:
            start_idx = idx
            break
    if start_idx is None:
        return readme_text, False

    insert_idx = len(lines)
    for idx in range(start_idx + 1, len(lines)):
        s = lines[idx].strip()
        if s.startswith("## ") or s.startswith("<details>") or s == "---":
            insert_idx = idx
            break

    # Insert before trailing blank lines so formatting stays tight.
    while insert_idx > start_idx + 1 and lines[insert_idx - 1].strip() == "":
        insert_idx -= 1

    new_line = bullet + ("\n" if not bullet.endswith("\n") else "")
    lines.insert(insert_idx, new_line)
    return "".join(lines), True


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply checked Harvest Digest items into README.md.")
    parser.add_argument("--issue-body-file", default=None)
    parser.add_argument("--issue-number", type=int, default=0)
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY", "cc4i/awesome-genai"))
    parser.add_argument("--readme", default="README.md")
    parser.add_argument("--seen", default="harvester/seen.json")
    parser.add_argument("--skip-url-check", action="store_true")
    parser.add_argument("--summary-out", default=None)
    args = parser.parse_args()

    if args.issue_body_file:
        body = Path(args.issue_body_file).read_text(encoding="utf-8")
    elif args.issue_number:
        body = fetch_issue_body(args.repo, args.issue_number)
    else:
        body = sys.stdin.read()

    items = parse_digest_items(body)
    readme_path = Path(args.readme)
    readme_text = readme_path.read_text(encoding="utf-8")
    readme_urls = extract_readme_urls(readme_path)

    seen_path = Path(args.seen)
    seen_data = json.loads(seen_path.read_text(encoding="utf-8")) if seen_path.exists() else {"entries": {}}
    entries = seen_data.setdefault("entries", {})
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    added: list[str] = []
    skipped: list[str] = []
    failed: list[str] = []
    duplicates: list[str] = []

    for item in items:
        norm = normalize_url(item["url"])
        if not item["checked"]:
            entries[norm] = {
                "url": item["url"],
                "title": item["name"],
                "status": "skipped",
                "category": item["category"],
                "date": today,
                "issue": args.issue_number,
            }
            skipped.append(f"- [{item['name']}]({item['url']})")
            continue

        if norm in readme_urls:
            duplicates.append(f"- [{item['name']}]({item['url']}) *(already in README.md)*")
            entries[norm] = {
                "url": item["url"],
                "title": item["name"],
                "status": "added",
                "category": item["category"],
                "date": today,
                "issue": args.issue_number,
            }
            continue

        if not args.skip_url_check:
            ok, reason = is_url_reachable(item["url"])
            if not ok:
                failed.append(f"- [{item['name']}]({item['url']}) *({reason})*")
                entries[norm] = {
                    "url": item["url"],
                    "title": item["name"],
                    "status": "failed",
                    "category": item["category"],
                    "date": today,
                    "issue": args.issue_number,
                }
                continue

        tag_str = f" {item['tags']}" if item["tags"] else ""
        bullet = f"- [{item['name']}]({item['url']}){tag_str} - {item['desc']}"
        updated_text, inserted = insert_entry_into_readme(readme_text, item["category"], bullet)
        if not inserted:
            failed.append(f"- [{item['name']}]({item['url']}) *(unknown category `{item['category']}`)*")
            continue

        readme_text = updated_text
        readme_urls.add(norm)
        entries[norm] = {
            "url": item["url"],
            "title": item["name"],
            "status": "added",
            "category": item["category"],
            "date": today,
            "issue": args.issue_number,
        }
        added.append(f"- **{item['category']}**: [{item['name']}]({item['url']})")

    readme_path.write_text(readme_text, encoding="utf-8")
    seen_path.write_text(json.dumps(seen_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary_lines = [f"### Harvest Apply Summary (Issue #{args.issue_number})", ""]
    summary_lines.append(f"- **Added to `README.md`**: {len(added)}")
    summary_lines.extend(added)
    summary_lines.append(f"- **Recorded as skipped in `harvester/seen.json`**: {len(skipped)}")
    if duplicates:
        summary_lines.append(f"- **Duplicates skipped**: {len(duplicates)}")
        summary_lines.extend(duplicates)
    if failed:
        summary_lines.append(f"- **Failed checks**: {len(failed)}")
        summary_lines.extend(failed)
    summary = "\n".join(summary_lines) + "\n"

    if args.summary_out:
        Path(args.summary_out).write_text(summary, encoding="utf-8")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
