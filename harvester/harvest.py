#!/usr/bin/env python3
"""Harvest high-signal Generative AI projects, papers, and engineering links into a GitHub Digest Issue."""

from __future__ import annotations

import argparse
import concurrent.futures
import email.utils
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

USER_AGENT = "awesome-genai-harvester/1.0 (+https://github.com/cc4i/awesome-genai)"
SSL_CTX = ssl.create_default_context()
ALLOWED_TAGS = {"[Live Demo]", "[Hardware]", "[Local]", "[TUI]", "[Paper + Code]"}


def normalize_url(url: str) -> str:
    """Normalize a URL for reliable deduplication."""
    raw = url.strip()
    parsed = urllib.parse.urlsplit(raw)
    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    path = parsed.path.rstrip("/")
    # Keep query only when required (e.g. YouTube/HN item ids), drop tracking noise.
    query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=False)
    filtered_q = [(k, v) for k, v in query if not k.lower().startswith("utm_") and k.lower() not in {"ref", "source"}]
    q_str = urllib.parse.urlencode(filtered_q)
    return urllib.parse.urlunsplit((scheme, netloc, path, q_str, ""))


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> str:
    """Perform an HTTP GET request returning UTF-8 text."""
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
        return resp.read().decode("utf-8", errors="replace")


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str] | None = None, timeout: int = 30) -> dict[str, Any]:
    """Perform an HTTP POST with JSON payload and return parsed JSON response."""
    req_headers = {"User-Agent": USER_AGENT, "Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def strip_html(raw: str) -> str:
    """Strip HTML tags and collapse whitespace."""
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", html.unescape(raw))
    return re.sub(r"\s+", " ", text).strip()


def extract_readme_urls(readme_path: Path) -> set[str]:
    """Return normalized URLs already present in README.md."""
    if not readme_path.exists():
        return set()
    text = readme_path.read_text(encoding="utf-8")
    return {normalize_url(u) for u in re.findall(r"https?://[^\s)>\]\"']+", text)}


def load_seen_urls(seen_path: Path) -> set[str]:
    """Load previously reviewed URLs from harvester/seen.json."""
    if not seen_path.exists():
        return set()
    try:
        data = json.loads(seen_path.read_text(encoding="utf-8"))
        entries = data.get("entries", {})
        return {normalize_url(k) for k in entries.keys()}
    except Exception as exc:
        print(f"WARN: failed to read {seen_path}: {exc}", file=sys.stderr)
        return set()


def parse_dt(raw: str | None) -> datetime | None:
    """Parse ISO-8601 or RFC-2822 timestamp strings into timezone-aware UTC datetimes."""
    if not raw:
        return None
    s = raw.strip()
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def fetch_github(config: dict[str, Any], since_dt: datetime) -> list[dict[str, Any]]:
    """Collect emerging high-velocity AI repositories from GitHub Search API."""
    thresholds = config["thresholds"]
    min_stars = int(thresholds.get("github_min_stars", 150))
    created_days = int(thresholds.get("github_created_days", 45))
    created_after = (datetime.now(timezone.utc) - timedelta(days=created_days)).strftime("%Y-%m-%d")
    pushed_after = since_dt.strftime("%Y-%m-%d")

    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    results: list[dict[str, Any]] = []
    for raw_q in config.get("github_queries", []):
        q = raw_q.replace("{since_date}", pushed_after)
        full_q = f"{q} created:>={created_after} stars:>={min_stars} archived:false fork:false"
        url = (
            "https://api.github.com/search/repositories?"
            + urllib.parse.urlencode({"q": full_q, "sort": "stars", "order": "desc", "per_page": "8"})
        )
        try:
            data = json.loads(http_get(url, headers=headers))
            for item in data.get("items", []):
                stars = int(item.get("stargazers_count", 0))
                desc = (item.get("description") or "").strip()
                if not desc:
                    continue
                results.append({
                    "title": item.get("name") or item.get("full_name", "repo"),
                    "url": item["html_url"],
                    "summary": desc,
                    "source": "GitHub",
                    "metric": f"{stars:,} stars",
                    "raw_score": min(100.0, stars / 20.0),
                    "tags_hint": ", ".join(item.get("topics") or []),
                })
        except Exception as exc:
            print(f"WARN: GitHub search failed for query '{raw_q}': {exc}", file=sys.stderr)
        if not token:
            time.sleep(1.0)
    return results


def fetch_show_hn(config: dict[str, Any], since_dt: datetime) -> list[dict[str, Any]]:
    """Collect high-scoring Show HN AI builds via Algolia API."""
    min_points = int(config["thresholds"].get("hn_min_points", 60))
    since_ts = int(since_dt.timestamp())
    queries = ["AI", "LLM", "agent", "local", "robotics"]
    results: list[dict[str, Any]] = []
    for q in queries:
        url = (
            "https://hn.algolia.com/api/v1/search_by_date?"
            + urllib.parse.urlencode({
                "tags": "show_hn",
                "query": q,
                "numericFilters": f"points>={min_points},created_at_i>={since_ts}",
                "hitsPerPage": "10",
            })
        )
        try:
            data = json.loads(http_get(url))
            for hit in data.get("hits", []):
                target_url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
                title = (hit.get("title") or "").replace("Show HN:", "").strip()
                pts = int(hit.get("points") or 0)
                if not title:
                    continue
                results.append({
                    "title": title,
                    "url": target_url,
                    "summary": strip_html(hit.get("story_text") or title),
                    "source": "Show HN",
                    "metric": f"{pts} pts",
                    "raw_score": min(100.0, pts / 3.0),
                    "tags_hint": q,
                })
        except Exception as exc:
            print(f"WARN: Show HN failed for '{q}': {exc}", file=sys.stderr)
    return results


def fetch_hf_papers(config: dict[str, Any], _since_dt: datetime) -> list[dict[str, Any]]:
    """Collect trending Hugging Face Daily Papers (preferring linked GitHub repos)."""
    min_upvotes = int(config["thresholds"].get("hf_paper_min_upvotes", 20))
    results: list[dict[str, Any]] = []
    try:
        data = json.loads(http_get("https://huggingface.co/api/daily_papers?limit=30"))
        for entry in data:
            paper = entry.get("paper") or {}
            upvotes = int(paper.get("upvotes") or entry.get("numComments") or 0)
            if upvotes < min_upvotes:
                continue
            pid = paper.get("id", "")
            repo_url = paper.get("githubRepo")
            target_url = repo_url if repo_url else f"https://huggingface.co/papers/{pid}"
            title = (paper.get("title") or entry.get("title") or "").strip()
            summary = (paper.get("ai_summary") or paper.get("summary") or "").strip()
            results.append({
                "title": title,
                "url": target_url,
                "summary": summary[:320],
                "source": "HF Daily Papers",
                "metric": f"{upvotes} upvotes" + (" + GitHub" if repo_url else ""),
                "raw_score": min(100.0, upvotes * 1.4 + (15.0 if repo_url else 0.0)),
                "tags_hint": "paper " + (" ".join(paper.get("ai_keywords") or [])),
            })
    except Exception as exc:
        print(f"WARN: HF Daily Papers failed: {exc}", file=sys.stderr)
    return results


def fetch_hf_spaces(config: dict[str, Any], _since_dt: datetime) -> list[dict[str, Any]]:
    """Collect trending Hugging Face Spaces."""
    min_trend = int(config["thresholds"].get("hf_space_min_trending", 50))
    results: list[dict[str, Any]] = []
    try:
        data = json.loads(http_get("https://huggingface.co/api/spaces?sort=trendingScore&direction=-1&limit=20"))
        for sp in data:
            score = int(sp.get("trendingScore") or 0)
            if score < min_trend or sp.get("private"):
                continue
            sid = sp.get("id", "")
            card = sp.get("cardData") or {}
            title = card.get("title") or sid.split("/")[-1]
            summary = card.get("short_description") or f"Interactive Hugging Face Space ({sp.get('sdk', 'app')}) by {sid.split('/')[0]}."
            results.append({
                "title": title,
                "url": f"https://huggingface.co/spaces/{sid}",
                "summary": str(summary),
                "source": "HF Spaces",
                "metric": f"trend {score}, {sp.get('likes', 0)} likes",
                "raw_score": min(100.0, score / 3.0),
                "tags_hint": " ".join(sp.get("tags") or []) + " live demo",
            })
    except Exception as exc:
        print(f"WARN: HF Spaces failed: {exc}", file=sys.stderr)
    return results


def fetch_hf_models(config: dict[str, Any], _since_dt: datetime) -> list[dict[str, Any]]:
    """Collect trending open-weight models from Hugging Face Hub."""
    min_trend = int(config["thresholds"].get("hf_model_min_trending", 100))
    results: list[dict[str, Any]] = []
    try:
        data = json.loads(http_get("https://huggingface.co/api/models?sort=trendingScore&direction=-1&limit=20"))
        for m in data:
            score = int(m.get("trendingScore") or 0)
            if score < min_trend or m.get("private"):
                continue
            mid = m.get("id", "")
            pipeline = m.get("pipeline_tag") or "foundation model"
            results.append({
                "title": mid,
                "url": f"https://huggingface.co/{mid}",
                "summary": f"Trending open-weight {pipeline} checkpoint ({m.get('library_name') or 'transformers'}) with {m.get('likes', 0)} likes.",
                "source": "HF Models",
                "metric": f"trend {score}, {m.get('likes', 0)} likes",
                "raw_score": min(100.0, score / 40.0),
                "tags_hint": "model " + " ".join(m.get("tags") or []),
            })
    except Exception as exc:
        print(f"WARN: HF Models failed: {exc}", file=sys.stderr)
    return results


def parse_feed_items(url: str, source_name: str, since_dt: datetime, filter_ai: bool = False) -> list[dict[str, Any]]:
    """Parse Atom or RSS 2.0 feeds into normalized candidate records."""
    ai_words = {"ai", "llm", "gemini", "claude", "gpt", "agent", "mcp", "model", "sqlite-vec", "qwen", "llama", "robotics", "eval", "inference", "mlx"}
    results: list[dict[str, Any]] = []
    try:
        xml_text = http_get(url)
        root = ET.fromstring(xml_text)
    except Exception as exc:
        print(f"WARN: feed '{source_name}' failed: {exc}", file=sys.stderr)
        return results

    ns_atom = "{http://www.w3.org/2005/Atom}"
    entries = root.findall(f".//{ns_atom}entry")
    if entries:
        for ent in entries[:25]:
            title = strip_html(ent.findtext(f"{ns_atom}title") or "")
            link_el = ent.find(f"{ns_atom}link[@rel='alternate']")
            if link_el is None:
                link_el = ent.find(f"{ns_atom}link")
            link = (link_el.attrib.get("href") if link_el is not None else "") or ""
            pub = parse_dt(ent.findtext(f"{ns_atom}updated") or ent.findtext(f"{ns_atom}published"))
            if pub and pub < since_dt:
                continue
            raw_sum = ent.findtext(f"{ns_atom}summary") or ent.findtext(f"{ns_atom}content") or ""
            cats = " ".join(c.attrib.get("term", "") for c in ent.findall(f"{ns_atom}category"))
            hay = f"{title} {cats}".lower()
            if filter_ai and not any(w in hay for w in ai_words):
                continue
            if title and link:
                results.append({
                    "title": title,
                    "url": link,
                    "summary": strip_html(raw_sum)[:300] or title,
                    "source": source_name,
                    "metric": pub.strftime("%Y-%m-%d") if pub else "recent",
                    "raw_score": 55.0,
                    "tags_hint": f"blog {cats}",
                })
        return results

    for item in root.findall(".//item")[:25]:
        title = strip_html(item.findtext("title") or "")
        link = (item.findtext("link") or "").strip()
        pub = parse_dt(item.findtext("pubDate"))
        if pub and pub < since_dt:
            continue
        raw_sum = item.findtext("description") or ""
        cats = " ".join(c.text or "" for c in item.findall("category"))
        if title and link:
            results.append({
                "title": title,
                "url": link,
                "summary": strip_html(raw_sum)[:300] or title,
                "source": source_name,
                "metric": pub.strftime("%Y-%m-%d") if pub else "recent",
                "raw_score": 52.0,
                "tags_hint": f"signal {cats}",
            })
    return results


def is_blocked(item: dict[str, Any], blocked_patterns: list[str]) -> bool:
    """Filter spam, meta-lists, and malformed items."""
    text = f"{item['title']} {item['url']}".lower()
    if any(pat in text for pat in blocked_patterns):
        return True
    if not item["url"].startswith("http"):
        return True
    return False


def classify_category(item: dict[str, Any], categories: list[dict[str, Any]]) -> str:
    """Deterministic keyword-based category assignment fallback."""
    hay = f"{item['title']} {item['summary']} {item.get('tags_hint', '')}".lower()
    best_heading = categories[-1]["heading"]
    best_hits = 0
    for cat in categories:
        hits = sum(2 if kw in item["title"].lower() else 1 for kw in cat["keywords"] if kw in hay)
        if hits > best_hits:
            best_hits = hits
            best_heading = cat["heading"]
    return best_heading


def infer_tag(item: dict[str, Any]) -> str:
    """Infer an optional micro-tag from source and metadata."""
    hay = f"{item['title']} {item['summary']} {item.get('tags_hint', '')}".lower()
    if item["source"] == "HF Spaces" or "live demo" in hay:
        return "[Live Demo]"
    if item["source"] == "HF Daily Papers":
        return "[Paper + Code]"
    if any(w in hay for w in ("robot", "hardware", "blender", "cad", "isaac", "lerobot")):
        return "[Hardware]"
    if any(w in hay for w in ("tui", "terminal", "cli")):
        return "[TUI]"
    if any(w in hay for w in ("local", "mlx", "gguf", "ollama", "llama.cpp")):
        return "[Local]"
    return ""


def clean_sentence(text: str) -> str:
    """Ensure crisp single-sentence formatting ending with a period."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if len(cleaned) > 190:
        cleaned = cleaned[:187].rsplit(" ", 1)[0].rstrip(".,;:") + "."
    if cleaned and cleaned[-1] not in ".!?":
        cleaned += "."
    return cleaned


def curate_with_gemini(
    candidates: list[dict[str, Any]],
    categories: list[dict[str, Any]],
    max_items: int,
    model_name: str,
    api_key: str,
) -> list[dict[str, Any]] | None:
    """Curate, filter slop, categorize, and write technical hooks using Gemini API."""
    category_headings = [c["heading"] for c in categories]
    compact_pool = [
        {
            "title": c["title"],
            "url": c["url"],
            "source": c["source"],
            "metric": c["metric"],
            "summary": c["summary"][:280],
        }
        for c in candidates[:60]
    ]

    prompt = (
        "You are the curator of `awesome-genai`, a high-signal Generative AI engineering directory.\n"
        "Select up to "
        f"{max_items} genuinely interesting, non-slop projects, papers, or technical articles from the candidate pool below.\n"
        "Prioritize novel engineering, open-weight breakthroughs, agent harnesses, memory, evals, robotics, neuro-symbolic tools, and local inference.\n"
        "Reject SEO fluff, duplicate wrappers, generic chatbots, and marketing announcements.\n\n"
        f"Allowed categories (MUST match exact string):\n{json.dumps(category_headings, ensure_ascii=False)}\n\n"
        f"Allowed optional tags: {sorted(ALLOWED_TAGS)} (or empty string \"\").\n\n"
        "Return a JSON array of objects with exact keys:\n"
        '- "url": MUST be copied verbatim from the candidate pool\n'
        '- "title": short clean project/article title\n'
        '- "category": exact category heading from the allowed list\n'
        '- "tag": one allowed tag or ""\n'
        '- "description": single crisp sentence (<= 28 words) explaining the concrete technical hook, ending with a period\n'
        '- "why_notable": short phrase (<= 14 words) explaining why engineers should care\n\n'
        f"Candidate pool:\n{json.dumps(compact_pool, ensure_ascii=False)}"
    )

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model_name)}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }
    try:
        resp = http_post_json(endpoint, payload, headers={"x-goog-api-key": api_key}, timeout=45)
        raw_text = resp["candidates"][0]["content"]["parts"][0]["text"].strip()
        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL)
        parsed = json.loads(raw_text)
        if not isinstance(parsed, list):
            raise ValueError("Gemini output is not a JSON array")

        by_url = {c["url"]: c for c in candidates}
        valid_cats = set(category_headings)
        curated: list[dict[str, Any]] = []
        used_urls: set[str] = set()
        for row in parsed:
            u = (row.get("url") or "").strip()
            if u not in by_url or u in used_urls:
                continue
            used_urls.add(u)
            orig = by_url[u]
            cat = row.get("category") if row.get("category") in valid_cats else classify_category(orig, categories)
            tag = row.get("tag") if row.get("tag") in ALLOWED_TAGS else ""
            curated.append({
                "title": (row.get("title") or orig["title"]).strip(),
                "url": u,
                "category": cat,
                "tag": tag,
                "description": clean_sentence(row.get("description") or orig["summary"]),
                "why_notable": (row.get("why_notable") or orig["metric"]).strip(),
                "source": orig["source"],
                "metric": orig["metric"],
            })
        return curated[:max_items] if curated else None
    except Exception as exc:
        print(f"WARN: Gemini curation ({model_name}) failed, using deterministic fallback: {exc}", file=sys.stderr)
        return None


def curate_deterministic(candidates: list[dict[str, Any]], categories: list[dict[str, Any]], max_items: int) -> list[dict[str, Any]]:
    """Deterministic fallback ranking and classification when GEMINI_API_KEY is absent or fails."""
    ranked = sorted(candidates, key=lambda x: x.get("raw_score", 0.0), reverse=True)
    selected: list[dict[str, Any]] = []
    per_source: dict[str, int] = {}
    for c in ranked:
        if len(selected) >= max_items:
            break
        src = c["source"]
        if per_source.get(src, 0) >= 3:
            continue
        per_source[src] = per_source.get(src, 0) + 1
        selected.append({
            "title": c["title"],
            "url": c["url"],
            "category": classify_category(c, categories),
            "tag": infer_tag(c),
            "description": clean_sentence(c["summary"]),
            "why_notable": f"{c['source']} ({c['metric']})",
            "source": c["source"],
            "metric": c["metric"],
        })
    return selected


def format_issue_body(
    selected: list[dict[str, Any]],
    categories: list[dict[str, Any]],
    lookback_days: int,
    curation_mode: str,
    total_raw: int,
) -> str:
    """Format the Harvest Digest Issue Markdown with GitHub tasklist checkboxes."""
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for item in selected:
        by_cat.setdefault(item["category"], []).append(item)

    lines = [
        f"Automated weekly GenAI harvest covering the past **{lookback_days} days** ({total_raw} deduplicated candidates scanned; curation: `{curation_mode}`).",
        "",
        "### How to Approve",
        "1. Check `[x]` beside entries you want added to `README.md`.",
        "2. Unchecked `[ ]` entries will be recorded in `harvester/seen.json` so they do not repeat.",
        "3. Apply by either adding the **`approved-for-pr`** label or commenting **`/apply`** on this issue.",
        "",
        "---",
        "",
    ]

    for cat in categories:
        heading = cat["heading"]
        items = by_cat.get(heading)
        if not items:
            continue
        lines.append(f"### {heading}")
        for it in items:
            tag_part = f" `{it['tag']}`" if it.get("tag") else ""
            lines.append(f"- [ ] [{it['title']}]({it['url']}){tag_part} - {it['description']}")
            lines.append(f"  - *Source*: {it['source']} ({it['metric']}) · *Why*: {it['why_notable']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def open_github_issue(repo: str, title: str, body: str) -> str:
    """Open a GitHub Issue with the harvest-digest label and return its HTML URL."""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN environment variable is required to open an issue")
    resp = http_post_json(
        f"https://api.github.com/repos/{repo}/issues",
        {"title": title, "body": body, "labels": ["harvest-digest"]},
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    return resp["html_url"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Harvest high-signal GenAI links into a GitHub Digest Issue.")
    parser.add_argument("--config", default="harvester/config.json")
    parser.add_argument("--readme", default="README.md")
    parser.add_argument("--seen", default="harvester/seen.json")
    parser.add_argument("--lookback-days", type=int, default=None)
    parser.add_argument("--max-items", type=int, default=None)
    parser.add_argument("--gemini-model", default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--open-issue", action="store_true")
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY", "cc4i/awesome-genai"))
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    lookback_days = args.lookback_days or int(config.get("lookback_days", 7))
    max_items = args.max_items or int(config.get("max_candidates", 12))
    model_name = args.gemini_model or os.getenv("GEMINI_MODEL") or config.get("gemini_model", "gemini-4-hydrogen")
    since_dt = datetime.now(timezone.utc) - timedelta(days=lookback_days)

    existing_urls = extract_readme_urls(Path(args.readme)) | load_seen_urls(Path(args.seen))

    collectors = [
        ("GitHub", lambda: fetch_github(config, since_dt)),
        ("Show HN", lambda: fetch_show_hn(config, since_dt)),
        ("HF Daily Papers", lambda: fetch_hf_papers(config, since_dt)),
        ("HF Spaces", lambda: fetch_hf_spaces(config, since_dt)),
        ("HF Models", lambda: fetch_hf_models(config, since_dt)),
        ("Simon Willison", lambda: parse_feed_items("https://simonwillison.net/atom/everything/", "Simon Willison", since_dt, filter_ai=True)),
        ("Interconnects", lambda: parse_feed_items("https://www.interconnects.ai/feed", "Interconnects", since_dt)),
        ("Latent Space", lambda: parse_feed_items("https://www.latent.space/feed", "Latent Space", since_dt)),
        ("Lobsters AI", lambda: parse_feed_items("https://lobste.rs/t/ai.rss", "Lobsters AI", since_dt)),
    ]

    raw_items: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(fn): name for name, fn in collectors}
        for fut in concurrent.futures.as_completed(futs):
            name = futs[fut]
            try:
                batch = fut.result()
                print(f"Collected {len(batch):2d} items from {name}", file=sys.stderr)
                raw_items.extend(batch)
            except Exception as exc:
                print(f"WARN: collector {name} raised {exc}", file=sys.stderr)

    blocked = config.get("blocked_patterns", [])
    deduped: list[dict[str, Any]] = []
    seen_batch: set[str] = set()
    for item in raw_items:
        if is_blocked(item, blocked):
            continue
        norm = normalize_url(item["url"])
        if norm in existing_urls or norm in seen_batch:
            continue
        seen_batch.add(norm)
        deduped.append(item)

    if not deduped:
        print("No new candidates discovered after deduplication.")
        return 0

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    curation_mode = "deterministic fallback"
    selected: list[dict[str, Any]] | None = None
    if api_key:
        selected = curate_with_gemini(deduped, config["categories"], max_items, model_name, api_key)
        if selected:
            curation_mode = f"AI ({model_name})"
    if not selected:
        selected = curate_deterministic(deduped, config["categories"], max_items)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    issue_title = f"🌾 Harvest Digest: {today} ({len(selected)} candidates)"
    body = format_issue_body(selected, config["categories"], lookback_days, curation_mode, len(deduped))

    if args.output:
        Path(args.output).write_text(body, encoding="utf-8")

    if args.open_issue and not args.dry_run:
        issue_url = open_github_issue(args.repo, issue_title, body)
        print(f"Opened Harvest Digest issue: {issue_url}")
    else:
        print(f"# {issue_title}\n\n{body}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
