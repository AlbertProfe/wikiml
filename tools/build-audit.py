#!/usr/bin/env python3
"""Generate standalone Site Audit JSON inventory for ml.albertprofe.dev.

Writes:
  - audit/data/site-inventory.json  (regenerated from repo on every run)
  - audit/data/project-tree.json    (repo folder/file tree with roles, every run)
  - audit/data/ship-log.json        (seeded from _archive/BACKLOG-2026-12.md if
                                     missing; untouched on normal runs unless
                                     --seed-ships or --append-ship is passed)

Usage:
  python3 tools/build-audit.py
  python3 tools/build-audit.py --check-external-links
  python3 tools/build-audit.py --stamp-published /path/to/gh-pages
  python3 tools/build-audit.py --seed-ships
  python3 tools/build-audit.py --append-ship --commit abc1234 --summary "Ship ..."
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import posixpath
import re
import struct
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import unquote
from zoneinfo import ZoneInfo

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

try:
    from PIL import Image as PILImage
except ImportError:
    PILImage = None  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
AUDIT_DATA_DIR = ROOT / "audit" / "data"
INVENTORY_PATH = AUDIT_DATA_DIR / "site-inventory.json"
SHIP_LOG_PATH = AUDIT_DATA_DIR / "ship-log.json"
ARCHIVE_BACKLOG = ROOT / "_archive" / "BACKLOG-2026-12.md"
SITE_BASE_URL = "https://ml.albertprofe.dev"
MADRID_TZ = ZoneInfo("Europe/Madrid")

SKIP_PREFIXES = ("_archive/", "_extensions/", "_site/", "_freeze/", "_generated/", ".git/", ".quarto/", "audit/")
IMAGE_EXTS = {"webp", "png", "jpg", "jpeg", "svg", "gif", "ico"}
FILE_GROUPS = {
    "images": IMAGE_EXTS,
    "downloads": {"pdf", "sh", "html", "ipynb", "mp4", "zip", "csv", "db"},
    "code": {"py", "txt", "js", "lua", "json"},
    "site config": {"yml", "scss", "css", "theme", "gitignore"},
}

DOMAIN_LABELS = {
    "foundations": "Foundations",
    "data": "Data",
    "classicml": "Classic ML",
    "evaluation": "Model evaluation",
    "deeplearning": "Deep Learning",
    "llms": "LLMs and Transformers",
    "rag": "RAG and agents",
    "aidev": "AI for developers",
    "mlops": "MLOps",
    "sysdesign": "System Design",
    "books": "Books",
    "unlisted": "Root / Unlisted",
}

DRAFT_RE = re.compile(r"^# Draft\s*$", re.M)
LAB_PATH_RE = re.compile(r"(^|/)(sd\d\d-\d|[a-z]+\d\d-\d[^/]*|labs?[-/])")
PYODIDE_RE = re.compile(r"^`{3,}\{pyodide\}\s*$", re.M)
EX_SHORTCODE_RE = re.compile(r"\{\{<\s*ex\s+([^>]+?)\s*>\}\}")
CODE_UNIT_ID_RE = re.compile(r"(Ex|Lab)#[A-Z]{2}(?:-\d{4}|\d{2}-\d+[A-Za-z]?)")
DATA_ID_RE = re.compile(r'data-id=["\']([^"\']+)["\']')
MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
HTML_IMG_RE = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', re.I)
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
HTML_HREF_RE = re.compile(r'<a\b[^>]*\bhref=["\']([^"\']+)["\']', re.I)
MERMAID_BLOCK_RE = re.compile(r"^`{3,}(?:\{mermaid\}|mermaid)\s*\n(.*?)^`{3,}\s*$", re.M | re.S)
IFRAME_RE = re.compile(r"<iframe\b[^>]*>", re.I)
SRC_ATTR_RE = re.compile(r'src=["\']([^"\']+)["\']', re.I)
VIDEO_SHORTCODE_RE = re.compile(r"\{\{<\s*video\s+([^>]+?)\s*>\}\}")
SVG_RE = re.compile(r"<svg\b[^>]*>", re.I)
CANVAS_RE = re.compile(r"<canvas\b[^>]*>", re.I)
HTML_DIAGRAM_DIV_RE = re.compile(r'<div\b[^>]*class=["\'][^"\']*(?:diagram|interactive|widget|chart|playground)[^"\']*["\']', re.I)
FENCE_STRIP_RE = re.compile(r"^`{3,}.*?^`{3,}\s*$", re.M | re.S)
INCLUDE_HTML_RE = re.compile(r"\{\{<\s*include\s+([^>]+?\.html)\s*>\}\}", re.I)


def extract_md_images(text: str) -> list[str]:
    """Extract markdown image targets even when captions contain nested [links](url)."""
    targets: list[str] = []
    n = len(text)
    i = 0
    while i < n - 1:
        if text[i] == "!" and text[i + 1] == "[":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                ch = text[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "[":
                    depth += 1
                elif ch == "]":
                    depth -= 1
                j += 1
            if depth == 0 and j < n and text[j] == "(":
                k = j + 1
                pdepth = 1
                while k < n and pdepth > 0:
                    ch = text[k]
                    if ch == "\\":
                        k += 2
                        continue
                    if ch == "(":
                        pdepth += 1
                    elif ch == ")":
                        pdepth -= 1
                    k += 1
                if pdepth == 0:
                    inner = text[j + 1 : k - 1].strip()
                    if inner:
                        target = inner.split()[0].strip("<>")
                        targets.append(target)
                    i = k
                    continue
        i += 1
    return targets



def git_output(args: list[str]) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8", errors="replace")
    except Exception:
        return ""


def get_repo_files() -> list[str]:
    """Return tracked + untracked non-ignored files currently on disk, excluding SKIP_PREFIXES."""
    raw = git_output(["ls-files", "--cached", "--others", "--exclude-standard", "-z"])
    out: list[str] = []
    seen: set[str] = set()
    for p in raw.split("\0"):
        if not p or p in seen:
            continue
        seen.add(p)
        if p.startswith(SKIP_PREFIXES):
            continue
        if (ROOT / p).is_file():
            out.append(p)
    return sorted(out)


def get_published_gh_pages() -> set[str]:
    raw = git_output(["ls-tree", "-r", "--name-only", "origin/gh-pages"])
    return set(raw.splitlines()) if raw else set()


def get_last_modified_map() -> dict[str, str]:
    """Collect last commit date (YYYY-MM-DD) for every file in one git log pass."""
    raw = git_output(["log", "--format=COMMIT %cs", "--name-only", "HEAD"])
    dates: dict[str, str] = {}
    cur_date = ""
    for line in raw.splitlines():
        if line.startswith("COMMIT "):
            cur_date = line[7:].strip()
        elif line and cur_date and line not in dates:
            dates[line] = cur_date
    return dates


def parse_quarto_sidebar() -> tuple[dict[str, dict[str, str]], list[str], set[str]]:
    """Parse _quarto.yml sidebar mappings, ordered domain IDs, and referenced site assets."""
    qpath = ROOT / "_quarto.yml"
    text = qpath.read_text(encoding="utf-8")
    data = yaml.safe_load(text) if yaml else {}
    sb = data.get("website", {}).get("sidebar", []) if isinstance(data, dict) else []

    page_meta: dict[str, dict[str, str]] = {}
    domain_order: list[str] = []

    def walk(contents: list[Any], domain_id: str, domain_title: str, cur_section: str) -> None:
        for entry in contents:
            if isinstance(entry, str):
                if entry.endswith(".qmd"):
                    page_meta[entry] = {
                        "domain_id": domain_id,
                        "domain": DOMAIN_LABELS.get(domain_id, domain_title or domain_id),
                        "section": cur_section,
                    }
            elif isinstance(entry, dict):
                sec = entry.get("section") or cur_section
                href = entry.get("href") or entry.get("file")
                if isinstance(href, str) and href.endswith(".qmd"):
                    page_meta[href] = {
                        "domain_id": domain_id,
                        "domain": DOMAIN_LABELS.get(domain_id, domain_title or domain_id),
                        "section": sec,
                    }
                if isinstance(entry.get("contents"), list):
                    walk(entry["contents"], domain_id, domain_title, sec)

    for s in sb:
        did = s.get("id", "unlisted")
        dtitle = s.get("title", did)
        if did not in domain_order:
            domain_order.append(did)
        walk(s.get("contents", []), did, dtitle, "")

    site_assets: set[str] = set()
    proj_res = data.get("project", {}).get("resources", []) if isinstance(data, dict) else []
    for x in (proj_res if isinstance(proj_res, list) else [proj_res]):
        if isinstance(x, str) and not any(c in x for c in "*?["):
            site_assets.add(x.lstrip("/"))
    favicon = data.get("website", {}).get("favicon")
    if isinstance(favicon, str):
        site_assets.add(favicon.lstrip("/"))
    return page_meta, domain_order, site_assets


def parse_front_matter(text: str) -> tuple[dict[str, Any], str]:
    """Return (frontmatter dict, body text)."""
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    end = None
    for i, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    raw_fm = "\n".join(lines[1 : end - 1])
    body = "\n".join(lines[end:])
    fm: dict[str, Any] = {}
    if yaml is not None:
        try:
            loaded = yaml.safe_load(raw_fm)
            if isinstance(loaded, dict):
                fm = loaded
        except Exception:
            pass
    if not fm:
        m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', raw_fm, re.M)
        if m:
            fm["title"] = m.group(1)
        m2 = re.search(r'^subtitle:\s*["\']?(.+?)["\']?\s*$', raw_fm, re.M)
        if m2:
            fm["subtitle"] = m2.group(1)
    return fm, body


def resolve_local_ref(page_path: str, ref: str) -> str | None:
    """Resolve a markdown/HTML relative or root-relative reference to a repo-relative path."""
    ref = ref.strip().strip("<>")
    if not ref or ref.startswith(("#", "http://", "https://", "mailto:", "tel:", "javascript:", "data:")):
        return None
    ref = ref.split("#", 1)[0].split("?", 1)[0]
    if not ref:
        return None
    ref = unquote(ref)
    if ref.startswith("/"):
        return posixpath.normpath(ref.lstrip("/"))
    base = posixpath.dirname(page_path)
    joined = posixpath.join(base, ref) if base else ref
    norm = posixpath.normpath(joined)
    if norm.startswith("../"):
        return None
    return norm


def get_image_dimensions(path: Path, ext: str) -> tuple[int | None, int | None]:
    """Read (width, height) quickly using Pillow or lightweight header/SVG parsing."""
    if ext == "svg":
        try:
            head = path.read_text(encoding="utf-8", errors="ignore")[:4000]
            vb = re.search(r'viewBox\s*=\s*["\']\s*[\d.-]+\s+[\d.-]+\s+([\d.]+)\s+([\d.]+)', head)
            if vb:
                return int(round(float(vb.group(1)))), int(round(float(vb.group(2))))
            wm = re.search(r'\bwidth\s*=\s*["\']([\d.]+)', head)
            hm = re.search(r'\bheight\s*=\s*["\']([\d.]+)', head)
            if wm and hm:
                return int(round(float(wm.group(1)))), int(round(float(hm.group(1))))
        except Exception:
            pass
        return None, None

    if PILImage is not None:
        try:
            with PILImage.open(path) as im:
                return int(im.width), int(im.height)
        except Exception:
            pass

    # Stdlib fallback for PNG / GIF / WebP
    try:
        data = path.read_bytes()[:64]
        if ext == "png" and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", data[16:24])
            return w, h
        if ext == "gif" and len(data) >= 10 and data[:6] in (b"GIF87a", b"GIF89a"):
            w, h = struct.unpack("<HH", data[6:10])
            return w, h
    except Exception:
        pass
    return None, None


def inspect_mermaid_blocks(body: str) -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    for idx, match in enumerate(MERMAID_BLOCK_RE.finditer(body), start=1):
        code = match.group(1)
        warnings: list[str] = []

        # Detect orientation / diagram type
        orientation = "other"
        for line in code.splitlines():
            s = line.strip()
            if not s or s.startswith("%%"):
                continue
            m = re.match(r"^(?:flowchart|graph)\s+(TD|TB|LR|RL|BT)\b", s, re.I)
            if m:
                orientation = m.group(1).upper()
                break
            for kind in ("sequenceDiagram", "stateDiagram", "classDiagram", "erDiagram", "gantt", "mindmap", "timeline", "pie", "quadrantChart", "gitGraph"):
                if s.startswith(kind):
                    orientation = kind
                    break
            if orientation != "other":
                break

        # Only rules that broke real pages on ml.albertprofe.dev (Albert, 21 Dec 2026).
        is_flow = orientation in ("TD", "TB", "LR", "RL", "BT")
        html_off = bool(re.search(r"htmlLabels[\"']?\s*:\s*false", code, re.I))
        if html_off:
            warnings.append("htmlLabels: false (labels parse as Markdown and arrow text overlaps)")
        # Node labels Mermaid parses as a Markdown list: "1. X", "- X", "* X", "+ X", or a bare + - *
        if re.search(r'[\[\(\{>]+"?\s*(?:\d+\.\s|[-+*]\s|[-+*]"?\s*[\]\)\}])', code):
            warnings.append("list-like node label (renders as Unsupported markdown: list)")
        # Arrow labels: unreadable light pills in dark mode
        if is_flow and re.search(r'(?:-->|---|==>|-\.->)\s*\|[^|\n]+\||--\s+[^-\n>|][^\n>]*?\s+-->|==\s+[^=\n]+\s+==>|-\.\s+[^.\n]+\s+\.->', code):
            warnings.append("arrow label (light pill, unreadable in dark mode)")
        # & only breaks together with htmlLabels: false (shows as &amp;)
        if html_off and re.search(r"&(?!amp;|lt;|gt;|quot;|#\d+;)", code):
            warnings.append("literal & with htmlLabels: false (shows as &amp;)")

        blocks.append({
            "index": idx,
            "orientation": orientation,
            "warnings": warnings,
        })
    return blocks



def list_interactive_diagram_files(all_files: list[str]) -> list[str]:
    """Standalone interactive diagram HTML files (Albert, 31 Dec 2026).

    Committed .html files outside audit/ and tools/, and not under a path part that starts with _.
    """
    out = []
    for f in all_files:
        if not f.endswith(".html"):
            continue
        if f.startswith(("tools/", "audit/")):
            continue
        if any(part.startswith("_") for part in f.split("/")):
            continue
        out.append(f)
    return out


def strip_front_matter(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            nl = text.find("\n", end + 1)
            return text[nl + 1:] if nl != -1 else ""
    return text


REF_ATTR_RE = re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']""", re.I)
MD_ANY_LINK_RE = re.compile(r"\]\(([^)\s]+)\)")


def diagram_embeds_on_page(page_rel: str, text: str, diagrams: set[str]) -> list[str]:
    """Diagram files this page embeds or opens: iframes, links and plain references."""
    body = strip_front_matter(text)
    found: list[str] = []
    refs = REF_ATTR_RE.findall(body) + MD_ANY_LINK_RE.findall(body)
    for raw in refs:
        r = resolve_local_ref(page_rel, raw)
        if not r:
            continue
        if r.endswith("/"):
            r = r + "index.html"
        if r == "playgrounds/mnist":
            r = "playgrounds/mnist/index.html"
        if r in diagrams and r not in found:
            found.append(r)
    # Directory form of the MNIST playground, with or without a trailing slash.
    if "playgrounds/mnist/index.html" in diagrams and "playgrounds/mnist/index.html" not in found:
        if re.search(r"playgrounds/mnist/?(?:index\.html)?", body):
            found.append("playgrounds/mnist/index.html")
    return found


def inspect_html_diagrams(body: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    # Strip fenced code blocks so examples inside code blocks aren't counted
    clean = FENCE_STRIP_RE.sub("", body)

    for m in IFRAME_RE.finditer(clean):
        tag = m.group(0)
        src_m = SRC_ATTR_RE.search(tag)
        src = src_m.group(1) if src_m else ""
        kind = "youtube" if ("youtube.com" in src or "youtu.be" in src) else "iframe"
        items.append({"kind": kind, "label": src or "iframe"})

    for m in VIDEO_SHORTCODE_RE.finditer(clean):
        target = m.group(1).strip().split()[0]
        kind = "youtube" if ("youtube.com" in target or "youtu.be" in target) else "video"
        items.append({"kind": kind, "label": target})

    for _ in SVG_RE.finditer(clean):
        items.append({"kind": "svg", "label": "inline <svg>"})

    for _ in CANVAS_RE.finditer(clean):
        items.append({"kind": "canvas", "label": "inline <canvas>"})

    for m in HTML_DIAGRAM_DIV_RE.finditer(clean):
        cls_m = re.search(r'class=["\']([^"\']+)["\']', m.group(0), re.I)
        items.append({"kind": "html-widget", "label": cls_m.group(1) if cls_m else "html-diagram"})

    for m in INCLUDE_HTML_RE.finditer(clean):
        items.append({"kind": "html-include", "label": m.group(1).strip()})

    return items


PAGE_PARTS = (
    ("pages_articles", "articles"),
    ("pages_labs", "labs"),
    ("pages_interactive_diagrams", "interactive_diagrams"),
    ("pages_hubs_and_resources", "hubs_and_resources"),
    ("pages_home_and_404", "home_and_404"),
)


def count_page_parts(pages: list[dict[str, Any]]) -> dict[str, int]:
    """Page totals are the sum of mutually exclusive parts (Albert, 31 Dec 2026)."""
    parts = {field: 0 for field, _ in PAGE_PARTS}
    details = {"pages_section_hubs": 0, "pages_resources": 0, "pages_gallery": 0}
    for a in pages:
        kind = a["type"]
        if a["path"] in ("index.qmd", "404.qmd"):
            parts["pages_home_and_404"] += 1
        elif kind == "article":
            parts["pages_articles"] += 1
        elif kind == "lab":
            parts["pages_labs"] += 1
        elif kind == "diagram":
            parts["pages_interactive_diagrams"] += 1
        elif kind == "index" and a["path"] == "diagrams/diagrams-index.qmd":
            parts["pages_hubs_and_resources"] += 1
            details["pages_gallery"] += 1
        elif kind == "index":
            parts["pages_hubs_and_resources"] += 1
            details["pages_section_hubs"] += 1
        elif kind == "resources":
            parts["pages_hubs_and_resources"] += 1
            details["pages_resources"] += 1
        else:
            raise ValueError(f"Page has no counting category: {a['path']} ({kind})")
    parts.update(details)
    return parts


def detect_page_type(path: str, is_lab: bool) -> str:
    if is_lab:
        return "lab"
    name = posixpath.basename(path)
    if name == "404.qmd":
        return "other"
    if name in ("index.qmd", "labs.qmd") or name.endswith("-index.qmd"):
        return "index"
    if name in ("resources.qmd", "resources-index.qmd"):
        return "resources"
    return "article"


def parse_backlog_to_ship_log() -> dict[str, Any]:
    """Seed ship-log.json from _archive/BACKLOG-2026-12.md (both Ship log and Stats log)."""
    ships: list[dict[str, Any]] = []
    stats_history: list[dict[str, Any]] = []
    if not ARCHIVE_BACKLOG.is_file():
        return {"source": "_archive/BACKLOG-2026-12.md", "ships": ships, "stats_history": stats_history}

    lines = ARCHIVE_BACKLOG.read_text(encoding="utf-8").splitlines()
    section = ""
    for line in lines:
        if line.startswith("# "):
            section = line[2:].strip().lower()
            continue
        if line.startswith("## "):
            section = ""
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or all(set(c) <= {"-", ":"} for c in cells):
            continue

        if section == "ship log" and len(cells) >= 5:
            if cells[0].lower().startswith("date"):
                continue
            commit_cell = cells[1]
            cm = re.search(r"\[([^\]]+)\]\(([^)]+)\)", commit_cell)
            commit_hash = cm.group(1) if cm else commit_cell
            commit_url = cm.group(2) if cm else ""
            # Strip markdown links from summary for clean text display
            summary = re.sub(r"\[([^\]]+)\]\([^)]+\)(?:\{[^}]*\})?", r"\1", cells[2])
            try:
                done = int(cells[3])
            except ValueError:
                done = None
            try:
                pending = int(cells[4])
            except ValueError:
                pending = None
            ships.append({
                "date": cells[0],
                "commit": commit_hash,
                "commit_url": commit_url,
                "summary": summary,
                "done": done,
                "pending": pending,
                "total": (done + pending) if (done is not None and pending is not None) else None,
            })

        elif section == "stats log" and len(cells) >= 7:
            if cells[0].lower().startswith("date"):
                continue
            try:
                total = int(cells[1])
                done = int(cells[2])
                pending = int(cells[3])
            except ValueError:
                continue
            labs_parts = [p.strip() for p in cells[5].split("/")]
            labs_total = int(labs_parts[0]) if len(labs_parts) == 3 and labs_parts[0].isdigit() else None
            labs_done = int(labs_parts[1]) if len(labs_parts) == 3 and labs_parts[1].isdigit() else None
            labs_pending = int(labs_parts[2]) if len(labs_parts) == 3 and labs_parts[2].isdigit() else None
            img_m = re.search(r"Images\s+(\d+)", cells[6])
            images_total = int(img_m.group(1)) if img_m else None
            stats_history.append({
                "date": cells[0],
                "total": total,
                "done": done,
                "pending": pending,
                "change": cells[4],
                "labs_total": labs_total,
                "labs_done": labs_done,
                "labs_pending": labs_pending,
                "images_total": images_total,
                "note": cells[6],
            })

    return {
        "source": "_archive/BACKLOG-2026-12.md",
        "archive_url": "https://github.com/AlbertProfe/wikiml/blob/master/_archive/BACKLOG-2026-12.md",
        "ships": ships,
        "stats_history": stats_history,
    }


def build_inventory() -> dict[str, Any]:
    all_files = get_repo_files()
    all_files_set = set(all_files)
    pub_gh = get_published_gh_pages()
    last_mod_map = get_last_modified_map()
    sidebar_meta, domain_order, site_assets = parse_quarto_sidebar()

    # Exact ml-stats.py page rule: every .qmd + any .md published as .html on origin/gh-pages
    pages = [f for f in all_files if f.endswith(".qmd") or (f.endswith(".md") and f[:-3] + ".html" in pub_gh)]
    pages_set = set(pages)

    # Also check CSS/HTML files for image references so background/logo images aren't flagged orphan
    extra_asset_refs = set(site_assets)
    for cfg in ("styles.css", "tools/dark-rosepine.scss"):
        cfg_path = ROOT / cfg
        if cfg_path.is_file():
            txt = cfg_path.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r'url\(["\']?([^)"\']+)["\']?\)', txt):
                r = resolve_local_ref(cfg, m.group(1))
                if r:
                    extra_asset_refs.add(r)

    # Pre-scan all image files in repo
    image_files = [
        f for f in all_files
        if "." in posixpath.basename(f) and f.rsplit(".", 1)[1].lower() in IMAGE_EXTS
    ]
    image_meta: dict[str, dict[str, Any]] = {}
    for img_rel in image_files:
        p = ROOT / img_rel
        ext = img_rel.rsplit(".", 1)[1].lower()
        kb = round(p.stat().st_size / 1024.0, 1)
        w, h = get_image_dimensions(p, ext)
        image_meta[img_rel] = {
            "path": img_rel,
            "format": ext,
            "kb": kb,
            "width": w,
            "height": h,
            "used_by": [],
            "is_hero": False,
            "is_orphan": True,
            "is_oversized": kb > 400.0,
        }

    # Build a set of valid internal HTML targets (every page's .html output)
    valid_html_targets: set[str] = set()
    for p in pages:
        stem = p.rsplit(".", 1)[0]
        valid_html_targets.add(stem + ".html")
        valid_html_targets.add(p)

    articles: list[dict[str, Any]] = []
    by_domain: dict[str, dict[str, int]] = defaultdict(lambda: {
        "total": 0, "done": 0, "pending": 0,
        "labs_total": 0, "labs_done": 0, "labs_pending": 0,
        "mermaids": 0, "mermaid_warnings": 0, "code_cells": 0,
    })

    for page_rel in pages:
        p = ROOT / page_rel
        text = p.read_text(encoding="utf-8", errors="replace")
        fm, body = parse_front_matter(text)

        is_draft = bool(DRAFT_RE.search(text))
        is_lab = bool(LAB_PATH_RE.search(page_rel)) or ("subtitle: Lab" in text[:600])
        page_type = detect_page_type(page_rel, is_lab)
        status = "draft" if is_draft else "done"

        meta = sidebar_meta.get(page_rel, {
            "domain_id": "unlisted",
            "domain": DOMAIN_LABELS["unlisted"],
            "section": "",
        })
        domain_id = meta["domain_id"]
        domain_name = meta["domain"]
        section = meta["section"]

        title = str(fm.get("title") or "").strip()
        if not title:
            hm = re.search(r"^#\s+(.+)$", body, re.M)
            title = hm.group(1).strip() if hm else posixpath.basename(page_rel)

        size_bytes = p.stat().st_size
        # Word count excluding fenced code blocks and HTML tags
        body_no_code = FENCE_STRIP_RE.sub(" ", body)
        body_plain = re.sub(r"<[^>]+>", " ", body_no_code)
        word_count = len(re.findall(r"\b\w+\b", body_plain))

        # Images referenced in page
        ref_images: list[str] = []
        seen_img: set[str] = set()
        broken_links: list[str] = []
        seen_broken: set[str] = set()

        # Check frontmatter image if present
        fm_img = fm.get("image")
        if isinstance(fm_img, str):
            r = resolve_local_ref(page_rel, fm_img)
            if r and r in image_meta and r not in seen_img:
                seen_img.add(r)
                ref_images.append(r)

        for raw_ref in [*extract_md_images(body_no_code), *HTML_IMG_RE.findall(body_no_code)]:
            r = resolve_local_ref(page_rel, raw_ref)
            if not r:
                continue
            if r in image_meta:
                if r not in seen_img:
                    seen_img.add(r)
                    ref_images.append(r)
            elif r not in all_files_set:
                if raw_ref not in seen_broken:
                    seen_broken.add(raw_ref)
                    broken_links.append(raw_ref)

        # Also count CSS url(...), poster="..." and front-matter resources: (Albert, 21 Dec 2026)
        extra_refs = re.findall(r"url\(\s*[\"']?([^)\"'\s]+)[\"']?\s*\)", text)
        extra_refs += re.findall(r"\bposter\s*=\s*[\"']([^\"']+)[\"']", text)
        res = fm.get("resources")
        if isinstance(res, str):
            res = [res]
        if isinstance(res, list):
            extra_refs += [x for x in res if isinstance(x, str)]
        for raw_ref in extra_refs:
            r = resolve_local_ref(page_rel, raw_ref)
            if r and r in image_meta and r not in seen_img:
                seen_img.add(r)
                ref_images.append(r)

        # Hero detection: first local image before first H1/H2 heading, or YAML image
        hero_obj = None
        first_h = re.search(r"^#{1,2}\s+", body, re.M)
        pre_heading = body[: first_h.start()] if first_h else body[:1500]
        pre_imgs = [*extract_md_images(pre_heading), *HTML_IMG_RE.findall(pre_heading)]
        if isinstance(fm_img, str):
            pre_imgs.insert(0, fm_img)
        for raw_ref in pre_imgs:
            r = resolve_local_ref(page_rel, raw_ref)
            if r and r in image_meta:
                hero_obj = {
                    "path": r,
                    "kb": image_meta[r]["kb"],
                    "format": image_meta[r]["format"],
                }
                image_meta[r]["is_hero"] = True
                break

        # Link image usage back to image_meta
        img_kbs = []
        for r in ref_images:
            image_meta[r]["used_by"].append(page_rel)
            image_meta[r]["is_orphan"] = False
            img_kbs.append(image_meta[r]["kb"])

        # Internal link checking (markdown links & <a href="...">)
        for raw_ref in [*MD_LINK_RE.findall(body_no_code), *HTML_HREF_RE.findall(body_no_code)]:
            r = resolve_local_ref(page_rel, raw_ref)
            if not r:
                continue
            # Ignore directory links like audit/ or external-like
            if r in image_meta:
                if page_rel not in image_meta[r]["used_by"]:
                    image_meta[r]["used_by"].append(page_rel)
                image_meta[r]["is_orphan"] = False
                continue
            if r in all_files_set or r in valid_html_targets:
                continue
            # Check if directory index exists (e.g. foo/ -> foo/index.qmd)
            if (r.rstrip("/") + "/index.qmd") in all_files_set or (r.rstrip("/") + "/index.html") in all_files_set:
                continue
            if raw_ref not in seen_broken:
                seen_broken.add(raw_ref)
                broken_links.append(raw_ref)

        # Mermaid blocks
        mermaid_blocks = inspect_mermaid_blocks(body)
        mermaid_warn_count = sum(1 for b in mermaid_blocks if b["warnings"])

        # Inline widgets, videos and other embeds. Interactive diagram files are counted separately.
        html_diagrams = inspect_html_diagrams(text)

        # Code cells (pyodide chunks + {{< ex ... >}} shortcodes)
        pyodide_count = len(PYODIDE_RE.findall(body))
        ex_shortcodes = EX_SHORTCODE_RE.findall(body)
        cell_count = pyodide_count + len(ex_shortcodes)
        cell_ids: list[str] = []
        for m in CODE_UNIT_ID_RE.finditer(body):
            cid = m.group(0)
            if cid not in cell_ids:
                cell_ids.append(cid)
        for sc in ex_shortcodes:
            tok = sc.strip().split()[0].strip('"\'')
            if tok and tok not in cell_ids:
                cell_ids.append(tok)

        html_rel = page_rel.rsplit(".", 1)[0] + ".html"
        article = {
            "path": page_rel,
            "url": f"{SITE_BASE_URL}/{html_rel}",
            "rel_url": f"../{html_rel}",
            "domain_id": domain_id,
            "domain": domain_name,
            "section": section,
            "title": title,
            "type": page_type,
            "is_lab": is_lab,
            "status": status,
            "size_bytes": size_bytes,
            "word_count": word_count,
            "hero": hero_obj,
            "images": {
                "count": len(ref_images),
                "total_kb": round(sum(img_kbs), 1),
                "max_kb": round(max(img_kbs), 1) if img_kbs else 0.0,
                "files": ref_images,
            },
            "html_diagrams": {
                "count": len(html_diagrams),
                "items": html_diagrams,
            },
            "mermaids": {
                "count": len(mermaid_blocks),
                "warnings_count": mermaid_warn_count,
                "blocks": mermaid_blocks,
            },
            "code_cells": {
                "count": cell_count,
                "ids": cell_ids,
            },
            "broken_links": broken_links,
            "last_modified": last_mod_map.get(page_rel, ""),
            "has_description": has_description(fm),
            "empty_alt_count": count_empty_alts(body),
        }
        articles.append(article)

        # Aggregate domain stats
        d = by_domain[domain_id]
        d["total"] += 1
        if is_draft:
            d["pending"] += 1
        else:
            d["done"] += 1
        if is_lab:
            d["labs_total"] += 1
            if is_draft:
                d["labs_pending"] += 1
            else:
                d["labs_done"] += 1
        d["mermaids"] += len(mermaid_blocks)
        d["mermaid_warnings"] += mermaid_warn_count
        d["code_cells"] += cell_count

    # Interactive diagram files are pages (Albert, 31 Dec 2026).
    # Each one counts in the section of the article that embeds it, and is always done.
    diagram_files = list_interactive_diagram_files(all_files)
    diagram_set = set(diagram_files)
    listing_pages = {"index.qmd", "diagrams/diagrams-index.qmd"}
    embed_map: dict[str, list[str]] = {f: [] for f in diagram_files}
    inline_widgets = 0
    media_embeds = 0
    for a in articles:
        text_a = (ROOT / a["path"]).read_text(encoding="utf-8", errors="replace")
        widgets = a["html_diagrams"]["items"]
        if a["path"] == "index.qmd":
            inline_widgets += len(widgets)
        else:
            media_embeds += sum(1 for it in widgets if it["kind"] in ("youtube", "video"))
            inline_widgets += sum(1 for it in widgets if it["kind"] not in ("youtube", "video"))
        embeds = [] if a["path"] in listing_pages else diagram_embeds_on_page(a["path"], text_a, diagram_set)
        a["html_diagrams"] = {
            "count": len(embeds),
            "items": [{"kind": "interactive-diagram", "label": f} for f in embeds],
        }
        a["inline_widgets"] = widgets
        if a["path"] not in listing_pages:
            for f in embeds:
                embed_map[f].append(a["path"])

    by_path = {a["path"]: a for a in articles}
    diagram_pages = []
    for f in diagram_files:
        hosts = embed_map.get(f) or []
        host = hosts[0] if hosts else ""
        # Prefer the article in the same folder when a diagram is embedded in more than one article.
        same = [h for h in hosts if posixpath.dirname(h) == posixpath.dirname(f)]
        if same:
            host = same[0]
        elif f == "foundations/linear-regression-interactive.html" and "foundations/mlab02-6.qmd" in hosts:
            host = "foundations/mlab02-6.qmd"
        host_article = by_path.get(host)
        if host_article:
            domain_id = host_article["domain_id"]
            domain_name = host_article["domain"]
            section = host_article["section"]
        else:
            meta = sidebar_meta.get(f, {"domain_id": "unlisted", "domain": DOMAIN_LABELS["unlisted"], "section": ""})
            domain_id = meta["domain_id"]
            domain_name = meta["domain"]
            section = meta["section"]
        title = posixpath.basename(f)
        try:
            raw_html = (ROOT / f).read_text(encoding="utf-8", errors="replace")
            tm = re.search(r"<title>(.*?)</title>", raw_html, re.I | re.S)
            if tm:
                title = re.sub(r"\s+", " ", tm.group(1)).strip()
        except OSError:
            pass
        rec = {
            "path": f,
            "url": f"{SITE_BASE_URL}/{f}",
            "rel_url": f"../{f}",
            "domain_id": domain_id,
            "domain": domain_name,
            "section": section,
            "title": title,
            "type": "diagram",
            "is_lab": False,
            "status": "done",
            "size_bytes": (ROOT / f).stat().st_size,
            "word_count": 0,
            "hero": None,
            "images": {"count": 0, "total_kb": 0.0, "max_kb": 0.0, "files": []},
            "html_diagrams": {"count": 0, "items": []},
            "inline_widgets": [],
            "mermaids": {"count": 0, "warnings_count": 0, "blocks": []},
            "code_cells": {"count": 0, "ids": []},
            "broken_links": [],
            "last_modified": last_mod_map.get(f, ""),
            "has_description": True,
            "empty_alt_count": 0,
            "embedded_in": hosts,
            "counted_with": host,
        }
        diagram_pages.append(rec)
        articles.append(rec)
        d = by_domain[domain_id]
        d["total"] += 1
        d["done"] += 1

    pages_set |= diagram_set

    # Gallery thumbnails are referenced from diagrams/diagrams.json.
    gallery_json = ROOT / "diagrams" / "diagrams.json"
    if gallery_json.is_file():
        for m in re.finditer(r'"(images/diagrams/[^"]+\.webp)"', gallery_json.read_text(encoding="utf-8")):
            ref = m.group(1)
            if ref in image_meta:
                image_meta[ref]["is_orphan"] = False
                if "diagrams/diagrams.json" not in image_meta[ref]["used_by"]:
                    image_meta[ref]["used_by"].append("diagrams/diagrams.json")

    # Mark site-level asset refs (favicon, CSS urls) as non-orphan
    for ref in extra_asset_refs:
        if ref in image_meta:
            image_meta[ref]["is_orphan"] = False
            if "_quarto.yml" not in image_meta[ref]["used_by"]:
                image_meta[ref]["used_by"].append("_quarto.yml")

    images_list = sorted(image_meta.values(), key=lambda x: (-x["kb"], x["path"]))

    # Other files grouping (exact ml-stats.py logic)
    ext_counter = Counter(
        (f.rsplit(".", 1)[1].lower() if "." in posixpath.basename(f) else "(none)")
        for f in all_files
        if f not in pages_set and not f.endswith(".qmd")
    )
    other_files: dict[str, Any] = {}
    seen_exts: set[str] = set()
    for group_name, exts in FILE_GROUPS.items():
        by_ext = {e: ext_counter[e] for e in sorted(exts) if ext_counter[e]}
        seen_exts |= exts
        other_files[group_name] = {
            "total": sum(by_ext.values()),
            "by_ext": by_ext,
        }
    downloads = other_files.get("downloads", {"total": 0, "by_ext": {}})
    if "html" in downloads.get("by_ext", {}):
        downloads["by_ext"].pop("html", None)
        downloads["total"] = sum(downloads["by_ext"].values())
    helpers = [f for f in all_files if f.startswith("tools/") and f.endswith(".html")]
    other_files["interactive diagrams"] = {
        "total": len(diagram_files),
        "by_ext": {"html": len(diagram_files)},
        "note": "counted as pages",
    }
    other_files["site helpers"] = {
        "total": len(helpers),
        "by_ext": {"html": len(helpers)},
        "note": "tools/ helpers, not pages",
    }

    rest_ext = {e: n for e, n in sorted(ext_counter.items()) if e not in seen_exts}
    if rest_ext:
        other_files["other"] = {
            "total": sum(rest_ext.values()),
            "by_ext": rest_ext,
        }

    # Ordered domain breakdown list
    ordered_ids = [did for did in domain_order if did in by_domain]
    if "unlisted" in by_domain:
        ordered_ids.append("unlisted")
    by_domain_list = [
        {"domain_id": did, "domain": DOMAIN_LABELS.get(did, did), **by_domain[did]}
        for did in ordered_ids
    ]

    page_parts = count_page_parts(articles)
    pages_total = sum(page_parts[field] for field, _ in PAGE_PARTS)
    for d in by_domain_list:
        domain_pages = [a for a in articles if a["domain_id"] == d["domain_id"]]
        dp = count_page_parts(domain_pages)
        previous_total = d["total"]
        d.update(dp)
        d["pages_breakdown"] = {key: dp[field] for field, key in PAGE_PARTS}
        d["total"] = sum(dp[field] for field, _ in PAGE_PARTS)
        assert d["total"] == sum(d[field] for field, _ in PAGE_PARTS), d["domain_id"]
        assert d["total"] == len(domain_pages) == previous_total, (
            f"Page parts do not match section {d['domain_id']}: {d['total']}, {len(domain_pages)}, {previous_total}"
        )
    assert pages_total == sum(page_parts[field] for field, _ in PAGE_PARTS)
    assert pages_total == len(articles), f"Page parts {pages_total} != pages {len(articles)}"
    assert pages_total == sum(d["total"] for d in by_domain_list), "Section totals do not match total pages"
    for field, _ in PAGE_PARTS:
        assert page_parts[field] == sum(d[field] for d in by_domain_list), field
    assert page_parts["pages_hubs_and_resources"] == (
        page_parts["pages_section_hubs"] + page_parts["pages_resources"] + page_parts["pages_gallery"]
    )

    # Health flags & overall summary
    pages_done = sum(1 for a in articles if a["status"] == "done")
    pages_pending = sum(1 for a in articles if a["status"] == "draft")
    labs_total = sum(1 for a in articles if a["is_lab"])
    labs_done = sum(1 for a in articles if a["is_lab"] and a["status"] == "done")
    labs_pending = sum(1 for a in articles if a["is_lab"] and a["status"] == "draft")

    images_webp = sum(1 for i in images_list if i["format"] == "webp")
    images_total_kb = sum(i["kb"] for i in images_list)

    missing_hero_count = sum(
        1 for a in articles
        if a["status"] == "done" and a["type"] in ("article", "lab") and a["hero"] is None
    )
    zero_cell_articles_count = sum(
        1 for a in articles
        if a["status"] == "done" and a["type"] in ("article", "lab") and a["code_cells"]["count"] == 0
    )

    summary = {
        **page_parts,
        "pages_breakdown": {key: page_parts[field] for field, key in PAGE_PARTS},
        "pages_total": pages_total,
        "pages_done": pages_done,
        "pages_pending": pages_pending,
        "labs_total": labs_total,
        "labs_done": labs_done,
        "labs_pending": labs_pending,
        "images_total": len(images_list),
        "images_webp": images_webp,
        "images_non_webp": len(images_list) - images_webp,
        "images_total_mb": round(images_total_kb / 1024.0, 2),
        "orphan_images_count": sum(1 for i in images_list if i["is_orphan"]),
        "oversized_images_count": sum(1 for i in images_list if i["is_oversized"]),
        "missing_hero_count": missing_hero_count,
        "zero_cell_articles_count": zero_cell_articles_count,
        "mermaid_total": sum(a["mermaids"]["count"] for a in articles),
        "mermaid_warnings_count": sum(a["mermaids"]["warnings_count"] for a in articles),
        "html_diagrams_total": len(diagram_files),
        "inline_widgets_total": inline_widgets,
        "media_embeds_total": media_embeds,
        "code_cells_total": sum(a["code_cells"]["count"] for a in articles),
        "broken_links_count": sum(len(a["broken_links"]) for a in articles),
        "missing_description_count": sum(1 for a in articles if not a["has_description"]),
        "empty_alt_images_count": sum(a["empty_alt_count"] for a in articles),
        "pages_with_empty_alt_count": sum(1 for a in articles if a["empty_alt_count"] > 0),
        "pages_with_broken_links_count": sum(1 for a in articles if a["broken_links"]),
    }

    now_madrid = dt.datetime.now(MADRID_TZ).isoformat(timespec="seconds")
    git_commit = git_output(["rev-parse", "--short", "HEAD"]).strip()
    git_branch = git_output(["rev-parse", "--abbrev-ref", "HEAD"]).strip()
    if git_branch == "HEAD":
        git_branch = git_output(["name-rev", "--name-only", "--exclude=tags/*", "HEAD"]).strip() or "HEAD"

    return {
        "schema_version": 1,
        "generated_at": now_madrid,
        "git_commit": git_commit,
        "git_branch": git_branch,
        "site_base_url": SITE_BASE_URL,
        "summary": summary,
        "by_domain": by_domain_list,
        "other_files": other_files,
        "articles": articles,
        "images": images_list,
    }


GH_URL_RE = re.compile(r"https?://(?:www\.)?github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)[^\s)\]\"'<>}]*", re.I)
GH_SKIP_OWNERS = {"orgs", "features", "topics", "sponsors", "settings", "marketplace", "about", "login", "collections", "explore"}
SITE_REPO = "AlbertProfe/wikiml"
DOMAIN_FOLDERS = {
    "foundations": "foundations", "data": "bigdata", "classicml": "algorithms", "evaluation": "evaluation",
    "deeplearning": "deep", "llms": "generative", "rag": "rag", "aidev": "aidev", "mlops": "mlops",
    "sysdesign": "sysdesign", "books": "books",
}


def extract_github_repos(text: str) -> tuple[list[str], list[str]]:
    repos: list[str] = []
    links: list[str] = []
    for m in GH_URL_RE.finditer(text):
        owner, name = m.group(1), m.group(2)
        if owner.lower() in GH_SKIP_OWNERS:
            continue
        name = re.sub(r"\.git$", "", name).rstrip(".")
        if not name:
            continue
        repo = f"{owner}/{name}"
        if repo.lower() not in [r.lower() for r in repos]:
            repos.append(repo)
        full = m.group(0).rstrip(".,;")
        if full not in links:
            links.append(full)
    return repos, links


def enrich_github(inv: dict[str, Any]) -> None:
    is_ap = lambda r: r.split("/")[0].lower() == "albertprofe"
    registry: dict[str, dict[str, Any]] = {}
    canon: dict[str, str] = {}

    def reg(repo: str) -> dict[str, Any]:
        key = repo.lower()
        if key not in canon:
            canon[key] = repo
            owner, name = repo.split("/", 1)
            registry[key] = {
                "repo": repo, "owner": owner, "name": name, "url": f"https://github.com/{repo}",
                "is_albertprofe": is_ap(repo), "is_self": key == SITE_REPO.lower(),
                "domains": [], "pages": [], "config_files": [],
                "labs_count": 0, "articles_count": 0, "ref_count": 0,
            }
        return registry[key]

    for a in inv["articles"]:
        text = (ROOT / a["path"]).read_text(encoding="utf-8", errors="replace")
        repos, links = extract_github_repos(text)
        a["github_repos"] = [canon.get(r.lower(), r) for r in repos]
        a["github_repo_count"] = len(repos)
        a["albertprofe_repos"] = [r for r in repos if is_ap(r)]
        a["github_links"] = links
        lab_id = None
        if a["is_lab"]:
            m = re.search(r"Lab#[A-Z]{2}\d{2}-\d+[A-Za-z]?", a["title"]) or next(
                (re.match(r"Lab#.*", i) for i in a["code_cells"]["ids"] if i.startswith("Lab#")), None)
            lab_id = m.group(0) if m else None
        a["lab_id"] = lab_id
        for r in repos:
            e = reg(r)
            e["ref_count"] += text.lower().count("github.com/" + r.lower())
            e["pages"].append({"path": a["path"], "title": a["title"], "domain": a["domain"], "domain_id": a["domain_id"], "type": a["type"], "url": a["url"]})
            if a["domain"] not in e["domains"]:
                e["domains"].append(a["domain"])
            if a["type"] == "lab":
                e["labs_count"] += 1
            elif a["type"] == "article":
                e["articles_count"] += 1

    for cfg in ("_quarto.yml",):
        p = ROOT / cfg
        if p.is_file():
            for r in extract_github_repos(p.read_text(encoding="utf-8"))[0]:
                e = reg(r)
                e["config_files"].append(cfg)
                e["ref_count"] += 1

    repos_list = sorted(registry.values(), key=lambda e: (not e["is_self"], not e["is_albertprofe"], -len(e["pages"]), e["repo"].lower()))
    inv["github_repos"] = repos_list
    inv["site"] = {"repo": SITE_REPO, "url": f"https://github.com/{SITE_REPO}", "base_url": SITE_BASE_URL}

    for d in inv["by_domain"]:
        did = d["domain_id"]
        arts = [a for a in inv["articles"] if a["domain_id"] == did]
        reps: list[str] = []
        for a in arts:
            for r in a["github_repos"]:
                if r not in reps:
                    reps.append(r)
        d["github_repos"] = reps
        d["albertprofe_repos"] = [r for r in reps if is_ap(r)]
        d["github_repo_count"] = len(reps)
        d["html_diagrams"] = sum(a["html_diagrams"]["count"] for a in arts)
        d["images_count"] = len({f for a in arts for f in a["images"]["files"]})
        folder = DOMAIN_FOLDERS.get(did)
        d["github_folder_url"] = f"https://github.com/{SITE_REPO}/tree/master/{folder}" if folder else f"https://github.com/{SITE_REPO}"

    s = inv["summary"]
    s["github_repos_total"] = len(repos_list)
    s["albertprofe_repos_total"] = sum(1 for e in repos_list if e["is_albertprofe"])
    s["external_repos_total"] = sum(1 for e in repos_list if not e["is_albertprofe"])
    s["domains_with_repos"] = sum(1 for d in inv["by_domain"] if d["github_repo_count"])
    s["pages_with_repos"] = sum(1 for a in inv["articles"] if a["github_repo_count"])
    for field, summary_key in [
        ("total", "pages_total"),
        ("done", "pages_done"),
        ("pending", "pages_pending"),
        ("labs_done", "labs_done"),
        ("labs_total", "labs_total"),
        ("labs_pending", "labs_pending"),
        ("mermaids", "mermaid_total"),
        ("mermaid_warnings", "mermaid_warnings_count"),
        ("code_cells", "code_cells_total"),
        *((field, field) for field, _ in PAGE_PARTS),
    ]:
        row_sum = sum(d[field] for d in inv["by_domain"])
        assert row_sum == s[summary_key], (
            f"Domain breakdown mismatch for {summary_key}: rows sum to {row_sum}, summary has {s[summary_key]}"
        )
    for d in inv["by_domain"]:
        assert sum(d[field] for field, _ in PAGE_PARTS) == d["total"], d["domain"]
        if d["domain_id"] != "unlisted":
            assert d["pages_home_and_404"] == 0, f"Home or 404 pages outside Root / Unlisted: {d['domain']}"
    assert sum(d["github_repo_count"] for d in inv["by_domain"]) == sum(
        len(d["github_repos"]) for d in inv["by_domain"]
    ), "Domain repository counts do not match"
    inv["totals"] = s



SHORT_DOMAIN = {"foundations": "Foundations", "data": "Data", "classicml": "Classic ML", "evaluation": "Evaluation",
    "deeplearning": "Deep Learning", "llms": "LLMs", "rag": "RAG", "aidev": "AI for devs", "mlops": "MLOps",
    "sysdesign": "System Design", "books": "Books"}


def enrich_home_numbers(inv: dict[str, Any]) -> None:
    """Numbers for the home page section 'The wiki, in numbers' (index.qmd reads them live)."""
    s = inv["summary"]
    try:
        s["git_commits"] = int(git_output(["rev-list", "--count", "HEAD"]).strip() or 0)
    except ValueError:
        s["git_commits"] = 0
    first = git_output(["log", "--reverse", "--format=%cs", "HEAD"]).splitlines()
    s["first_commit_date"] = first[0] if first else ""
    s["pages_with_cells"] = sum(1 for a in inv["articles"] if a["code_cells"]["count"] > 0)
    s["runnable_cells_total"] = s["code_cells_total"]
    live = []
    for d in inv["by_domain"]:
        if d["labs_done"]:
            live.append({"domain_id": d["domain_id"], "domain": d["domain"], "short": SHORT_DOMAIN.get(d["domain_id"], d["domain"]), "labs_done": d["labs_done"]})
    inv["live_labs_by_domain"] = live
    s["live_labs_total"] = sum(x["labs_done"] for x in live)
    inter = list_interactive_diagram_files(get_repo_files())
    inv["interactive_diagrams"] = inter
    s["interactive_diagrams"] = len(inter)
    assert s["pages_total"] == sum(s[field] for field, _ in PAGE_PARTS), "Page parts do not sum to pages_total"
    now = dt.datetime.now(MADRID_TZ)
    inv["generated_date_human"] = f"{now.day} {now.strftime('%B %Y')}"


def append_ship(inventory: dict[str, Any], commit: str, summary_text: str, note: str = "") -> None:
    if SHIP_LOG_PATH.is_file():
        data = json.loads(SHIP_LOG_PATH.read_text(encoding="utf-8"))
    else:
        data = parse_backlog_to_ship_log()

    now_str = dt.datetime.now(MADRID_TZ).strftime("%d %b %Y, %H:%M").lstrip("0")
    s = inventory["summary"]
    data.setdefault("ships", []).append({
        "date": now_str,
        "commit": commit,
        "commit_url": f"https://github.com/AlbertProfe/wikiml/commit/{commit}" if commit else "",
        "summary": summary_text,
        "done": s["pages_done"],
        "pending": s["pages_pending"],
        "total": s["pages_total"],
    })
    data.setdefault("stats_history", []).append({
        "date": now_str,
        "total": s["pages_total"],
        "done": s["pages_done"],
        "pending": s["pages_pending"],
        "change": summary_text,
        "labs_total": s["labs_total"],
        "labs_done": s["labs_done"],
        "labs_pending": s["labs_pending"],
        "images_total": s["images_total"],
        "note": note or summary_text,
    })
    SHIP_LOG_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- SEO / a11y / external links
EXTERNAL_LINKS_PATH = AUDIT_DATA_DIR / "external-links.json"
EMPTY_MD_ALT_RE = re.compile(r"!\[\s*\]\([^)]+\)(\{[^}]*\})?")
FIG_ALT_RE = re.compile(r"""fig-alt\s*=\s*(["'])\s*\S.*?\1""", re.S)
IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I)
ALT_ATTR_RE = re.compile(r"""\balt\s*=\s*(["'])(.*?)\1""", re.I | re.S)
EXT_URL_RE = re.compile(r"""https?://[^\s)\]>"'\x60|\\]+""")
EXT_SKIP_HOSTS = ("localhost", "127.0.0.1", "example.com", "ml.albertprofe.dev", "0.0.0.0", "fonts.googleapis.com", "fonts.gstatic.com")


def has_description(fm: dict) -> bool:
    for key in ("description", "subtitle"):
        v = fm.get(key) if isinstance(fm, dict) else None
        if v is not None and str(v).strip():
            return True
    return False


def count_empty_alts(body: str) -> int:
    clean = FENCE_STRIP_RE.sub(" ", body)
    n = sum(1 for m in EMPTY_MD_ALT_RE.finditer(clean) if not (m.group(1) and FIG_ALT_RE.search(m.group(1))))
    for tag in IMG_TAG_RE.findall(clean):
        m = ALT_ATTR_RE.search(tag)
        if not m or not m.group(2).strip():
            n += 1
    return n


def extract_external_urls() -> dict:
    from urllib.parse import urlsplit
    refs: dict = {}
    for rel in get_repo_files():
        if not rel.endswith(".qmd") or rel.startswith(SKIP_PREFIXES):
            continue
        text = FENCE_STRIP_RE.sub(" ", (ROOT / rel).read_text(encoding="utf-8", errors="replace"))
        for raw in EXT_URL_RE.findall(text):
            url = raw.rstrip(".,;:!?*_")
            while url.endswith(")") and url.count("(") < url.count(")"):
                url = url[:-1]
            if any(c in url for c in "{}<>$"):
                continue
            try:
                host = (urlsplit(url).hostname or "").lower()
            except ValueError:
                continue
            if not host or "." not in host or any(host == h or host.endswith("." + h) for h in EXT_SKIP_HOSTS):
                continue
            refs.setdefault(url, set()).add(rel)
    return {u: sorted(p) for u, p in refs.items()}


def _norm(u: str) -> str:
    from urllib.parse import urlsplit
    sp = urlsplit(u)
    host = (sp.hostname or "").lower().removeprefix("www.")
    return host + sp.path.rstrip("/") + ("?" + sp.query if sp.query else "")


def check_external_links(workers: int = 20) -> dict:
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from urllib.parse import urlsplit
    import socket
    import urllib.error
    import urllib.request

    ua = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
    headers = {"User-Agent": ua, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "en"}
    refs = extract_external_urls()
    host_lock = threading.Lock()
    host_next: dict = {}

    def wait_host(host: str) -> None:
        with host_lock:
            now = time.monotonic()
            t = max(now, host_next.get(host, 0.0))
            host_next[host] = t + 0.25
        if t > now:
            time.sleep(t - now)

    class _Rec(urllib.request.HTTPRedirectHandler):
        def __init__(self, codes):
            self.codes = codes
        def redirect_request(self, req, fp, code, msg, hdrs, newurl):
            self.codes.append(code)
            return super().redirect_request(req, fp, code, msg, hdrs, newurl)

    def fetch(url: str, method: str):
        codes: list = []
        opener = urllib.request.build_opener(_Rec(codes))
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with opener.open(req, timeout=10) as resp:
                return resp.status, resp.geturl(), codes
        except urllib.error.HTTPError as e:
            return e.code, e.geturl() or url, codes

    def one(url: str) -> dict:
        host = (urlsplit(url).hostname or "").lower()
        res = {"url": url, "status": None, "final_url": url, "first_status": None, "error": ""}
        try:
            wait_host(host)
            st, final, codes = fetch(url, "HEAD")
            if st in (400, 403, 404, 405, 501):
                wait_host(host)
                st, final, codes = fetch(url, "GET")
            res["status"], res["final_url"] = st, final
            res["first_status"] = codes[0] if codes else st
        except urllib.error.URLError as e:
            reason = str(getattr(e, "reason", e))
            if isinstance(getattr(e, "reason", None), socket.gaierror) or "Name or service not known" in reason or "No address associated" in reason:
                res["error"] = "DNS failure"
            elif "timed out" in reason:
                res["error"] = "timeout"
            else:
                res["error"] = "SSL error" if "SSL" in reason or "CERTIFICATE" in reason else "connection error"
        except (TimeoutError, socket.timeout):
            res["error"] = "timeout"
        except Exception as e:  # noqa: BLE001
            res["error"] = type(e).__name__
        st = res["status"]
        if res["error"] == "DNS failure" or st in (404, 410):
            res["category"] = "dead"
        elif res["error"] or st is None or st >= 400:
            res["category"] = "blocked"
        elif res["first_status"] in (301, 308) and _norm(res["final_url"]) != _norm(url):
            res["category"] = "redirect"
        else:
            res["category"] = "ok"
        return res

    urls = sorted(refs)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one, urls))
    totals = Counter(r["category"] for r in results)
    out = {
        "checked_at": dt.datetime.now(MADRID_TZ).isoformat(timespec="seconds"),
        "totals": {"checked": len(results), "ok": totals["ok"], "dead": totals["dead"],
                   "redirects": totals["redirect"], "blocked": totals["blocked"]},
        "dead": [{"url": r["url"], "status": r["status"], "error": r["error"], "pages": refs[r["url"]]}
                 for r in results if r["category"] == "dead"],
        "redirects": [{"url": r["url"], "final_url": r["final_url"], "status": r["first_status"], "pages": refs[r["url"]]}
                      for r in results if r["category"] == "redirect"],
        "blocked": [{"url": r["url"], "status": r["status"], "error": r["error"], "pages": refs[r["url"]]}
                    for r in results if r["category"] == "blocked"],
    }
    EXTERNAL_LINKS_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def merge_external_summary(inv: dict) -> None:
    s = inv["summary"]
    s.update({"external_links_checked_at": None, "external_links_total": None, "external_links_dead_count": None,
              "external_links_redirects_count": None, "external_links_blocked_count": None})
    if not EXTERNAL_LINKS_PATH.is_file():
        return
    try:
        d = json.loads(EXTERNAL_LINKS_PATH.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return
    t = d.get("totals", {})
    s["external_links_checked_at"] = d.get("checked_at")
    s["external_links_total"] = t.get("checked")
    s["external_links_dead_count"] = t.get("dead")
    s["external_links_redirects_count"] = t.get("redirects")
    s["external_links_blocked_count"] = t.get("blocked")


# ---------------------------------------------------------------- project structure tree
PROJECT_TREE_PATH = AUDIT_DATA_DIR / "project-tree.json"
TREE_SKIP_PARTS = {".git", "_site", "node_modules", "__pycache__", ".quarto", ".jupyter_cache", "_freeze", ".DS_Store", ".ipynb_checkpoints"}
MEDIA_EXTS = {"webp", "png", "jpg", "jpeg", "svg", "gif", "pdf", "mp4", "ico", "webm", "mov"}
PY_EXTS = {"py", "ipynb", "sh"}
MEDIA_TOPS = {"images", "videos", "files"}
CONFIG_TOPS = {"audit", "_extensions", "data", "labs"}


def _file_category(rel: str, top: str) -> str:
    ext = rel.rsplit(".", 1)[-1].lower() if "." in rel.rsplit("/", 1)[-1] else ""
    if top == "_archive":
        return "archive"
    if rel in ("index.qmd", "404.qmd") or top == "audit":
        return "config"
    if ext == "qmd":
        return "domain"
    if ext in PY_EXTS:
        return "python"
    if ext in MEDIA_EXTS:
        return "media"
    if ext == "html" and top not in CONFIG_TOPS:
        return "diagram"
    return "config"


def build_project_tree(inv: dict) -> dict:
    t0 = time.perf_counter()
    arts = {a["path"]: a for a in inv.get("articles", [])}
    files = [f for f in git_output(["ls-files"]).splitlines()
             if not any(p in TREE_SKIP_PARTS or p.startswith(".venv") for p in f.split("/"))
             and (ROOT / f).is_file()]
    root: dict = {"name": "wikiml", "path": "", "type": "dir", "children": {}}
    for rel in sorted(files):
        parts = rel.split("/")
        node = root
        for i, part in enumerate(parts[:-1]):
            node = node["children"].setdefault(part, {"name": part, "path": "/".join(parts[: i + 1]), "type": "dir", "children": {}})
        top = parts[0] if len(parts) > 1 else ""
        size = (ROOT / rel).stat().st_size
        cat = _file_category(rel, top)
        ext = rel.rsplit(".", 1)[-1].lower() if "." in parts[-1] else ""
        f: dict = {"name": parts[-1], "path": rel, "type": "file", "category": cat, "ext": ext, "bytes": size}
        a = arts.get(rel)
        if a:
            f["page"] = {
                "title": a.get("title", ""), "status": a.get("status"), "is_lab": a.get("is_lab", False),
                "code_cells": a.get("code_cells", {}).get("count", 0),
                "html_diagrams": a.get("html_diagrams", {}).get("count", 0),
                "mermaids": a.get("mermaids", {}).get("count", 0),
                "word_count": a.get("word_count", 0), "live_url": a.get("url", ""),
            }
        node["children"][parts[-1]] = f

    def finish(node: dict) -> dict:
        kids = [finish(c) if c["type"] == "dir" else c for c in node["children"].values()]
        kids.sort(key=lambda c: (c["type"] != "dir", c["name"].lower()))
        st = {"files": 0, "folders": 0, "bytes": 0, "pages": 0, "done": 0, "pending": 0, "labs": 0,
              "code_cells": 0, "html_diagrams": 0, "mermaids": 0, "pages_with_html_diagrams": 0, "media_files": 0, "media_bytes": 0}
        cats: Counter = Counter()
        exts: Counter = Counter()
        for c in kids:
            if c["type"] == "dir":
                st["folders"] += 1 + c["stats"]["folders"]
                for k in st:
                    if k != "folders":
                        st[k] += c["stats"][k]
                cats.update(c["cat_counts"])
                exts.update(c["ext_counts"])
            else:
                st["files"] += 1
                st["bytes"] += c["bytes"]
                cats[c["category"]] += 1
                exts[c["ext"] or "(none)"] += 1
                if c["category"] == "media":
                    st["media_files"] += 1
                    st["media_bytes"] += c["bytes"]
                pg = c.get("page")
                if pg:
                    st["pages"] += 1
                    st["done" if pg["status"] == "done" else "pending"] += 1
                    st["labs"] += 1 if pg["is_lab"] else 0
                    st["code_cells"] += pg["code_cells"]
                    st["html_diagrams"] += pg["html_diagrams"]
                    st["mermaids"] += pg["mermaids"]
                    st["pages_with_html_diagrams"] += 1 if pg["html_diagrams"] else 0
        top = node["path"].split("/")[0] if node["path"] else ""
        if top == "_archive":
            cat = "archive"
        elif top == "audit" or top in CONFIG_TOPS:
            cat = "config"
        elif top in MEDIA_TOPS:
            cat = "media"
        elif top == "tools":
            cat = "python"
        elif not node["path"]:
            cat = "root"
        elif st["pages"]:
            cat = "domain"
        else:
            cat = cats.most_common(1)[0][0] if cats else "config"
        node.update({"category": cat, "stats": st, "cat_counts": dict(cats), "ext_counts": dict(exts.most_common()), "children": kids})
        return node

    tree = finish(root)
    summary: dict = {}
    for f in files:
        top = f.split("/")[0] if "/" in f else ""
        c = _file_category(f, top)
        s = summary.setdefault(c, {"files": 0, "bytes": 0, "folders": set()})
        s["files"] += 1
        s["bytes"] += (ROOT / f).stat().st_size
        if "/" in f:
            s["folders"].add(f.rsplit("/", 1)[0])
    for c, s in summary.items():
        s["folders"] = len(s["folders"])
        s["mb"] = round(s["bytes"] / 1048576, 2)
    out = {
        "generated_at": inv.get("generated_at"),
        "git_commit": inv.get("git_commit"),
        "github_base_url": "https://github.com/AlbertProfe/wikiml/blob/master/",
        "github_tree_url": "https://github.com/AlbertProfe/wikiml/tree/master/",
        "site_base_url": "https://ml.albertprofe.dev/",
        "totals": {"files": len(files), "folders": tree["stats"]["folders"], "bytes": tree["stats"]["bytes"],
                   "mb": round(tree["stats"]["bytes"] / 1048576, 2)},
        "categories": summary,
        "tree": tree,
        "build_seconds": round(time.perf_counter() - t0, 3),
    }
    PROJECT_TREE_PATH.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return out


def enrich_unlisted_pages(inv: dict[str, Any]) -> None:
    """Find counted pages absent from every sidebar and the site links that reach them."""
    import fnmatch
    import html as html_lib

    q = yaml.safe_load((ROOT / "_quarto.yml").read_text(encoding="utf-8")) or {}
    website = q.get("website", {}) or {}
    articles = inv["articles"]
    by_path = {a["path"]: a for a in articles}
    targets: dict[str, str] = {".": "index.qmd", "": "index.qmd"}
    for a in articles:
        path = a["path"]
        output = path if path.endswith(".html") else path.rsplit(".", 1)[0] + ".html"
        targets[path] = path
        targets[output] = path
        if output.endswith("/index.html"):
            targets[output[:-len("/index.html")]] = path

    audit_summary = "audit/index.html"
    audit_file = ROOT / audit_summary
    audit_html = audit_file.read_text(encoding="utf-8", errors="replace") if audit_file.is_file() else ""
    for target_path in (audit_summary, "audit"):
        if audit_file.is_file():
            targets[target_path] = audit_summary

    def resolve(source: str, ref: Any) -> str | None:
        if not isinstance(ref, str):
            return None
        ref = html_lib.unescape(ref.strip()).strip("<>")
        if not ref or ref.startswith("#"):
            return None
        if ref == SITE_BASE_URL or ref.startswith((SITE_BASE_URL + "/", SITE_BASE_URL + "#", SITE_BASE_URL + "?")):
            ref = "/" + ref[len(SITE_BASE_URL):].lstrip("/")
        elif re.match(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)", ref):
            return None
        ref = unquote(ref.split("#", 1)[0].split("?", 1)[0])
        if not ref:
            return None
        joined = ref.lstrip("/") if ref.startswith("/") else posixpath.join(posixpath.dirname(source), ref)
        normal = posixpath.normpath(joined) if joined else "."
        return targets.get(normal)

    sidebar_pages: set[str] = set()

    def add_sidebar(entry: Any) -> None:
        if isinstance(entry, str):
            # "auto" expands to every rendered page in Quarto.
            if entry == "auto":
                sidebar_pages.update(a["path"] for a in articles if a["type"] != "diagram")
            elif entry.startswith("auto:"):
                folder = entry.split(":", 1)[1].strip("/")
                sidebar_pages.update(a["path"] for a in articles
                                     if a["type"] != "diagram" and a["path"].startswith(folder + "/"))
            else:
                target = resolve("index.qmd", entry)
                if target:
                    sidebar_pages.add(target)
                elif not re.match(r"^https?://", entry) and any(c in entry for c in "*?["):
                    pattern = entry.lstrip("/")
                    sidebar_pages.update(p for p in by_path if fnmatch.fnmatch(p, pattern))
        elif isinstance(entry, list):
            for child in entry:
                add_sidebar(child)
        elif isinstance(entry, dict):
            for key in ("href", "file"):
                if isinstance(entry.get(key), str):
                    target = resolve("index.qmd", entry[key])
                    if target:
                        sidebar_pages.add(target)
            if "contents" in entry:
                add_sidebar(entry["contents"])

    sidebars = website.get("sidebar", []) or []
    if isinstance(sidebars, dict):
        sidebars = [sidebars]
    for sidebar in sidebars:
        if isinstance(sidebar, dict):
            add_sidebar(sidebar.get("contents", []))
            for key in ("footer", "tools"):
                add_sidebar(sidebar.get(key, []))

    audit_in_sidebar = audit_summary in sidebar_pages
    sidebar_pages.discard(audit_summary)

    incoming: dict[str, list[str]] = defaultdict(list)
    redirects: dict[str, list[str]] = defaultdict(list)
    metadata_links: dict[str, list[str]] = defaultdict(list)

    def clean(text: str) -> str:
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        lines = []
        fence = None
        raw_html = False
        for line in text.splitlines():
            m = re.match(r"^\s*(`{3,}|~{3,})", line)
            if m:
                marker = m.group(1)
                if fence is None:
                    fence = marker
                    # Raw HTML blocks render as part of the page.
                    raw_html = line.strip()[len(marker):].strip() == "{=html}"
                elif marker[0] == fence[0] and len(marker) >= len(fence) and not line.strip()[len(marker):].strip():
                    fence = None
                    raw_html = False
                continue
            if fence is None or raw_html:
                lines.append(line)
        return re.sub(r"(`+)(.+?)\1", "", "\n".join(lines))

    def extract(body: str) -> list[str]:
        body = clean(body)
        refs: list[str] = []
        # Include clickable image links, whose outer target follows the image.
        for m in re.finditer(r"\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)", body):
            # Ignore the target immediately following a plain image.
            # Determine this by finding the opening bracket that matches the closing one.
            depth = 0
            start = None
            for j in range(m.start(), -1, -1):
                if body[j] == "]" and (j == 0 or body[j - 1] != "\\"):
                    depth += 1
                elif body[j] == "[" and (j == 0 or body[j - 1] != "\\"):
                    depth -= 1
                    if depth == 0:
                        start = j
                        break
            if start is not None and start > 0 and body[start - 1] == "!":
                continue
            refs.append(m.group(1))
        refs += re.findall(r"""<a\b[^>]*?\bhref\s*=\s*["']([^"']+)["']""", body, flags=re.I | re.S)
        definitions = {m.group(1).strip().lower(): m.group(2)
                       for m in re.finditer(r"^\s{0,3}\[([^\]]+)\]:\s*(<[^>]+>|\S+)", body, flags=re.M)}
        for m in re.finditer(r"(?<!!)\[([^\]]+)\]\[([^\]]*)\]", body):
            label = (m.group(2) or m.group(1)).strip().lower()
            if label in definitions:
                refs.append(definitions[label])
        for m in re.finditer(r"<((?:https?://)[^>\s]+)>", body):
            refs.append(m.group(1))
        for tag in re.findall(r"<meta\b[^>]*>", body, flags=re.I):
            if re.search(r"""http-equiv\s*=\s*["']refresh["']""", tag, flags=re.I):
                m = re.search(r"""url\s*=\s*([^"'\s>]+)""", tag, flags=re.I)
                if m:
                    refs.append(m.group(1))
        return refs

    def extract_with_includes(path: str, body: str, seen: set[str]) -> list[tuple[str, str]]:
        found = [(path, ref) for ref in extract(body)]
        for m in re.finditer(r"\{\{<\s*include\s+([^>]+?)\s*>\}\}", clean(body)):
            included = resolve_local_ref(path, m.group(1))
            if included and included not in seen and (ROOT / included).is_file():
                seen.add(included)
                included_body = (ROOT / included).read_text(encoding="utf-8", errors="replace")
                found += extract_with_includes(included, included_body, seen)
        return found

    for a in articles:
        path = a["path"]
        text = (ROOT / path).read_text(encoding="utf-8", errors="replace")
        fm, body = parse_front_matter(text)
        for source, ref in extract_with_includes(path, body, {path}):
            target = resolve(source, ref)
            if target and target != path and path not in incoming[target]:
                incoming[target].append(path)
        aliases = fm.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]
        if isinstance(aliases, list):
            redirects[path].extend(str(x) for x in aliases)

    def config_links(value: Any, label: str) -> None:
        if isinstance(value, str):
            refs = extract(value)
            target = resolve("index.qmd", value) if re.search(r"\.(?:qmd|md|html)(?:#.*)?$", value) else None
            resolved = ([target] if target else []) + [resolve("index.qmd", r) for r in refs]
            for target in resolved:
                if target and label not in metadata_links[target]:
                    metadata_links[target].append(label)
        elif isinstance(value, list):
            for x in value:
                config_links(x, label)
        elif isinstance(value, dict):
            for key, x in value.items():
                if key in ("href", "file") and isinstance(x, str):
                    target = resolve("index.qmd", x)
                    if target and label not in metadata_links[target]:
                        metadata_links[target].append(label)
                else:
                    config_links(x, label)

    config_links(website.get("navbar", {}), "Linked from the top navigation")
    config_links(website.get("page-footer", {}), "Linked from the footer")
    config_links(website.get("logo"), "Linked from the top navigation")

    folder_domains = {folder: DOMAIN_LABELS.get(did, did) for did, folder in DOMAIN_FOLDERS.items()}
    rows = []
    diagrams = []
    for a in articles:
        path = a["path"]
        if path in sidebar_pages:
            continue
        if a["type"] == "diagram":
            diagrams.append(path)
            continue

        links = sorted(incoming.get(path, []), key=lambda p: (p != "index.qmd", p))
        groups: dict[str, list[str]] = defaultdict(list)
        for source in links:
            src = by_path[source]
            if source == "index.qmd":
                label = "Linked from the home"
            elif src["type"] == "index":
                label = "Linked from a hub"
            elif src["type"] == "lab":
                label = "Linked from a lab"
            elif src["type"] == "resources":
                label = "Linked from resources"
            elif src["type"] == "diagram":
                label = "Linked from an interactive diagram"
            else:
                label = "Linked from an article"
            groups[label].append(source)

        reach: list[str] = []
        if path == "index.qmd":
            reach.append("Home page (site root)")
        elif path == "404.qmd":
            reach.append("Error page for unknown addresses")
        reach.extend(metadata_links.get(path, []))
        for label, sources in groups.items():
            if len(sources) > 1:
                label = {
                    "Linked from a hub": f"Linked from {len(sources)} hubs",
                    "Linked from a lab": f"Linked from {len(sources)} labs",
                    "Linked from an interactive diagram": f"Linked from {len(sources)} interactive diagrams",
                    "Linked from an article": f"Linked from {len(sources)} articles",
                    "Linked from resources": f"Linked from {len(sources)} resources pages",
                }.get(label, label)
            reach.append(label)
        if redirects.get(path):
            reach.append("Redirects from " + ", ".join(redirects[path]))

        has_incoming = bool(links or metadata_links.get(path) or redirects.get(path))
        is_entry = path in ("index.qmd", "404.qmd")
        no_links = not has_incoming
        if no_links and not is_entry:
            reach.append("Not linked anywhere")

        folder = posixpath.dirname(path)
        if a["domain_id"] != "unlisted":
            domain = a["domain"]
        elif folder:
            domain = folder_domains.get(folder.split("/")[0], folder + "/")
        else:
            domain = "Root / Unlisted"

        if path == "index.qmd":
            kind = "Home"
        elif path == "404.qmd":
            kind = "Error page"
        elif path == "diagrams/diagrams-index.qmd":
            kind = "Gallery"
        else:
            kind = {"article": "Article", "lab": "Lab", "index": "Hub", "resources": "Resources"}.get(a["type"], a["type"])

        title = a["title"]
        if path == "index.qmd" and title == "index.qmd":
            title = str(website.get("title") or "Home")
        rows.append({
            "path": path,
            "url": a["url"],
            "title": title,
            "domain": domain,
            "folder": folder + "/" if folder else "/",
            "type": kind,
            "reached_by": reach,
            "linked_from": [{"path": p, "url": by_path[p]["url"], "title": by_path[p]["title"]} for p in links],
            "no_incoming_links": no_links,
            "needs_link": no_links and not is_entry,
        })

    audit_detail_files: list[str] = []
    extra_rows: list[dict[str, Any]] = []
    if audit_file.is_file() and not audit_in_sidebar:
        links = sorted(incoming.get(audit_summary, []), key=lambda p: (p != "index.qmd", p))
        groups: dict[str, int] = {}
        labels = {
            "index": ("a hub", "hubs"),
            "lab": ("a lab", "labs"),
            "resources": ("resources", "resources pages"),
            "diagram": ("an interactive diagram", "interactive diagrams"),
        }
        reach = list(metadata_links.get(audit_summary, []))
        for source in links:
            if source == "index.qmd":
                groups["home"] = groups.get("home", 0) + 1
            else:
                kind = by_path[source]["type"]
                key = kind if kind in labels else "article"
                groups[key] = groups.get(key, 0) + 1
        for kind, n in groups.items():
            if kind == "home":
                reach.append("Linked from the home")
            else:
                one, many = labels.get(kind, ("an article", "articles"))
                reach.append("Linked from " + (one if n == 1 else f"{n} {many}"))

        # Backlog files are not counted pages, but may still provide a route to the audit.
        all_tracked = git_output(["ls-files", "--cached", "--others", "--exclude-standard", "-z"]).split("\0")
        backlog_sources: list[tuple[str, str, str]] = []
        for f in sorted(set(all_tracked) - {""}):
            if posixpath.basename(f).upper().startswith("BACKLOG") and f.endswith((".md", ".qmd", ".html")) and (ROOT / f).is_file():
                link = f"https://github.com/{SITE_REPO}/blob/master/{f}"
                backlog_sources.append((f, link, (ROOT / f).read_text(encoding="utf-8", errors="replace")))
        for f in sorted(get_published_gh_pages()):
            stem = f[:-5] if f.endswith(".html") else ""
            if stem and posixpath.basename(f).upper().startswith("BACKLOG") and f not in all_tracked \
                    and not (ROOT / (stem + ".md")).is_file() and not (ROOT / (stem + ".qmd")).is_file():
                backlog_sources.append((f, f"{SITE_BASE_URL}/{f}", git_output(["show", f"origin/gh-pages:{f}"])))
        backlog_links = []
        for f, link, text in backlog_sources:
            if any(resolve(f, ref) == audit_summary for ref in extract(text)):
                backlog_links.append({"path": f, "url": link, "title": posixpath.basename(f)})
        if backlog_links:
            reach.append("Linked from the backlog")

        audit_pages = sorted(f.relative_to(ROOT).as_posix() for f in (ROOT / "audit").rglob("*.html"))
        audit_detail_files = [f for f in audit_pages if f != audit_summary]
        nav = ROOT / "audit" / "assets" / "audit.js"
        nav_text = nav.read_text(encoding="utf-8", errors="replace") if nav.is_file() else ""
        shared_nav = bool(re.search(r"""href\s*:\s*["'](?:\./)?index\.html["']""", nav_text))
        internal = []
        for f in audit_detail_files:
            text = (ROOT / f).read_text(encoding="utf-8", errors="replace")
            if any(resolve(f, ref) == audit_summary for ref in extract(text)) or (
                shared_nav and "assets/audit.js" in text and "Audit.renderNav" in text
            ):
                internal.append(f)

        has_incoming = bool(links or metadata_links.get(audit_summary) or backlog_links)
        if not has_incoming:
            reach = ["Not linked from the wiki", "Reachable by direct URL"]
        if internal:
            reach.append(f"Linked back from {len(internal)} audit detail page" + ("" if len(internal) == 1 else "s"))

        noindex = any(
            re.search(r"""\bname\s*=\s*["'](?:robots|googlebot)["']""", tag, re.I)
            and re.search(r"""\bcontent\s*=\s*["'][^"']*\b(?:noindex|none)\b""", tag, re.I)
            for tag in re.findall(r"<meta\b[^>]*>", audit_html, flags=re.I)
        )
        h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", audit_html, flags=re.I | re.S)
        title_tag = re.search(r"<title\b[^>]*>(.*?)</title>", audit_html, flags=re.I | re.S)
        selected = h1 or title_tag
        title = html_lib.unescape(re.sub(r"<[^>]+>", "", selected.group(1))).strip() if selected else audit_summary
        extra_rows.append({
            "path": audit_summary,
            "url": f"{SITE_BASE_URL}/{audit_summary}",
            "title": title,
            "domain": "audit/",
            "folder": "audit/",
            "type": "Audit",
            "reached_by": reach,
            "linked_from": [{"path": p, "url": by_path[p]["url"], "title": by_path[p]["title"]} for p in links] + backlog_links,
            "no_incoming_links": not has_incoming,
            "needs_link": not has_incoming,
            "counted": False,
            "noindex": noindex,
        })

    rows.sort(key=lambda r: (0 if r["path"] == "index.qmd" else 1 if r["path"] == "404.qmd" else 2,
                             "/" in r["path"], r["path"]))

    repo_files = sorted(set(git_output(["ls-files", "--cached", "--others", "--exclude-standard", "-z"]).split("\0")) - {""})
    repo_files = [f for f in repo_files if (ROOT / f).is_file()]
    counted = set(by_path)
    audit_files = [f for f in repo_files if f.startswith("audit/") and f.endswith(".html")]
    backlog_files = [f for f in repo_files if posixpath.basename(f).upper().startswith("BACKLOG") and f not in counted]
    published = get_published_gh_pages()
    other = []
    if extra_rows:
        remaining_audit = [f for f in audit_files if f != audit_summary]
        if remaining_audit:
            other.append({
                "label": f"{len(remaining_audit)} audit detail page" + ("" if len(remaining_audit) == 1 else "s"),
                "files": remaining_audit,
                "audit_details": True,
            })
    elif audit_files:
        other.append({"label": f"{len(audit_files)} audit pages", "files": audit_files})
    for f in backlog_files:
        other.append({"label": f + (" (archived)" if f.startswith("_archive/") else ""), "files": [f]})
    for f in sorted(published):
        base = posixpath.basename(f)
        if not base.upper().startswith("BACKLOG") or not f.endswith(".html"):
            continue
        stem = f[:-5]
        if f not in repo_files and stem + ".md" not in repo_files and stem + ".qmd" not in repo_files:
            other.append({"label": f + " (still on the published site)", "files": [f], "published_only": True})

    inv["unlisted_pages"] = {
        "pages": rows + extra_rows,
        "count": len(rows),
        "not_counted": len(extra_rows),
        "not_linked_count": sum(1 for r in rows + extra_rows if r["needs_link"]),
        "interactive_diagrams_omitted": len(diagrams),
        "sidebar_pages_count": len(sidebar_pages),
        "other_files": other,
    }
    assert len(rows) + len(diagrams) + len(sidebar_pages) == inv["summary"]["pages_total"], (
        "Sidebar, unlisted pages and interactive diagrams do not match total pages"
    )


def stamp_published(site: Path) -> int:
    """Record master and the final commit in the published audit copies only.

    A source commit cannot contain its own hash. Run this after the final source
    commit, copying audit data to the published site first.
    """
    site = site.resolve()
    if site == ROOT.resolve():
        print("error: --stamp-published needs a separate published or preview site", file=sys.stderr)
        return 2
    inv_path = site / "audit" / "data" / "site-inventory.json"
    tree_path = site / "audit" / "data" / "project-tree.json"
    if not inv_path.is_file():
        print(f"error: {inv_path} not found", file=sys.stderr)
        return 2
    commit = git_output(["rev-parse", "--short", "HEAD"]).strip()
    if not commit:
        print("error: could not read HEAD", file=sys.stderr)
        return 2
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    previous = inv.get("git_commit", "")
    if previous and previous != commit:
        try:
            subprocess.check_call(
                ["git", "merge-base", "--is-ancestor", previous, "HEAD"],
                cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            changed = subprocess.check_output(
                ["git", "diff", "--name-only", previous, "HEAD"], cwd=ROOT, text=True
            ).splitlines()
        except subprocess.CalledProcessError:
            print(f"error: audit data commit {previous} is not an ancestor of {commit}", file=sys.stderr)
            return 2
        unexpected = [f for f in changed if f not in (
            "audit/data/site-inventory.json", "audit/data/project-tree.json", "audit/data/ship-log.json"
        )]
        if unexpected:
            print("error: content changed after the audit data was built; rebuild the audit first", file=sys.stderr)
            return 2
    inv.setdefault("git_built_from", previous)
    inv["git_commit"] = commit
    inv["git_branch"] = "master"
    count = git_output(["rev-list", "--count", "HEAD"]).strip()
    if count:
        inv["summary"]["git_commits"] = int(count)
        if isinstance(inv.get("totals"), dict):
            inv["totals"]["git_commits"] = int(count)
    inv_path.write_text(json.dumps(inv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if tree_path.is_file():
        tree = json.loads(tree_path.read_text(encoding="utf-8"))
        tree["git_commit"] = commit
        tree_path.write_text(json.dumps(tree, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Published audit header: master ({commit})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build ml.albertprofe.dev Site Audit JSON")
    parser.add_argument("--stamp-published", metavar="SITE", help="After the final commit, record master and HEAD in the published site's audit data")
    parser.add_argument("--seed-ships", action="store_true", help="Re-seed audit/data/ship-log.json from _archive/BACKLOG-2026-12.md")
    parser.add_argument("--append-ship", action="store_true", help="Append a new ship row to audit/data/ship-log.json")
    parser.add_argument("--commit", default="", help="Short commit hash for --append-ship")
    parser.add_argument("--summary", default="", help="Ship summary text for --append-ship")
    parser.add_argument("--note", default="", help="Optional note for --append-ship")
    parser.add_argument("--check-external-links", action="store_true", help="Fetch every external URL and write audit/data/external-links.json (slow, network)")
    args = parser.parse_args()
    if args.stamp_published:
        return stamp_published(Path(args.stamp_published))

    t0 = time.perf_counter()
    AUDIT_DATA_DIR.mkdir(parents=True, exist_ok=True)

    inventory = build_inventory()
    enrich_github(inventory)
    enrich_home_numbers(inventory)
    enrich_unlisted_pages(inventory)
    if args.check_external_links:
        ext = check_external_links()
        print("external links:", ext["totals"])
    merge_external_summary(inventory)
    tree = build_project_tree(inventory)
    INVENTORY_PATH.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.seed_ships or not SHIP_LOG_PATH.is_file():
        ship_data = parse_backlog_to_ship_log()
        SHIP_LOG_PATH.write_text(json.dumps(ship_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.append_ship:
        if not args.summary:
            print("error: --append-ship requires --summary", file=sys.stderr)
            return 2
        commit = args.commit or inventory["git_commit"]
        append_ship(inventory, commit, args.summary, args.note)

    elapsed = time.perf_counter() - t0
    s = inventory["summary"]
    print(
        f"Built {INVENTORY_PATH.relative_to(ROOT)} in {elapsed:.2f}s | "
        f"pages {s['pages_total']} ({s['pages_done']} done, {s['pages_pending']} pending) | "
        f"labs {s['labs_total']} ({s['labs_done']} done, {s['labs_pending']} pending) | "
        f"images {s['images_total']} ({s['images_total_mb']} MB, {s['orphan_images_count']} orphan, {s['oversized_images_count']} >400KB) | "
        f"mermaids {s['mermaid_total']} ({s['mermaid_warnings_count']} warnings) | "
        f"broken_links {s['broken_links_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
