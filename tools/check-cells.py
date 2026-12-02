#!/usr/bin/env python3
"""Lint runnable and read-only code cells in the wiki .qmd sources.

Reports:
  1. Bare {pyodide} chunks not inside a .code-unit card on live-html pages (error)
  2. Pages using .code-unit / {{< ex >}} but missing the path-relative
     tools/code-unit.html include (error)
  3. Pages with long foldable cards (default rule: >= 25 lines and a class
     or 2+ defs, honouring data-fold=off) missing fold-long-code.html (warning)
  4. Duplicate Ex#/Lab# ids and duplicate card anchors (error)
  5. .code-unit cards missing a title or tags (warning)
  6. Pages with runnable cards missing the path-relative
     tools/copy-code.html include (error)

Read-only: it never writes sources and is not hooked into pre-render or
_quarto.yml. Gold rule: it does not change how cells look or run.

Usage (from the repo root):

  python3 tools/check-cells.py

Exit 1 if any errors (checks 1, 2, 4, 6). Warnings (3, 5) do not fail the run.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
# Content pages only. _archive and _site are required skips; other
# underscore / dot dirs are skipped so extension and cache files are
# not reported as wiki pages.
SKIP_DIRS = {
    "_archive",
    "_site",
    "_extensions",
    "_generated",
    "_freeze",
    "_templates",
    ".git",
    ".quarto",
}

DIV_RE = re.compile(r"^(?P<colons>:{3,})(?P<rest>.*)$")
ATTR_RE = re.compile(r"\{([^}]*)\}")
PYODIDE_RE = re.compile(r"^`{3,}\{pyodide\}\s*$")
FENCE_CLOSE_RE = re.compile(r"^`{3,}\s*$")
EX_RE = re.compile(r"\{\{<\s*ex\s+([^>]+?)\s*>\}\}")
ID_RE = re.compile(r"(Ex|Lab)#[A-Z]{2}(?:-\d{4}|\d{2}-\d+[A-Za-z]?)")
DATA_ID_RE = re.compile(r'data-id=["\']([^"\']+)["\']')
DEF_RE = re.compile(r"^(?:\s*)(?:async\s+)?def\s")
CLASS_RE = re.compile(r"^(?:\s*)class\s")
MIN_LINES = 25


def iter_qmd() -> list[Path]:
    out = []
    for path in ROOT.rglob("*.qmd"):
        rel = path.relative_to(ROOT)
        if any(p in SKIP_DIRS or p.startswith(".") for p in rel.parts):
            continue
        out.append(path)
    return sorted(out)


def parse_front_matter(text: str) -> tuple[dict, int]:
    """Return (mapping, body_start_line_1indexed)."""
    if not text.startswith("---"):
        return {}, 1
    lines = text.splitlines()
    end = None
    for i, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            end = i
            break
    if end is None:
        return {}, 1
    raw = "\n".join(lines[1 : end - 1])
    data: dict = {}
    if yaml is not None:
        try:
            loaded = yaml.safe_load(raw) or {}
            if isinstance(loaded, dict):
                data = loaded
        except Exception:
            data = {}
    if not data:
        # Minimal fallback if YAML is missing or the block is too rich.
        if re.search(r"^format:\s*$", raw, re.M) and re.search(
            r"^\s+live-html:", raw, re.M
        ):
            data = {"format": {"live-html": {}}}
        elif re.search(r"^format:\s*live-html", raw, re.M):
            data = {"format": "live-html"}
    return data, end + 1


def is_live_html(fm: dict) -> bool:
    fmt = fm.get("format")
    if fmt == "live-html":
        return True
    return isinstance(fmt, dict) and "live-html" in fmt


def live_html_block(fm: dict) -> dict:
    fmt = fm.get("format")
    if isinstance(fmt, dict) and isinstance(fmt.get("live-html"), dict):
        return fmt["live-html"]
    return {}


def flatten_includes(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        out = []
        for item in value:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict):
                # e.g. {text: "..."} — not a file include
                continue
        return out
    return []


def has_include(fm: dict, qmd: Path, tool_name: str) -> bool:
    expected = Path(posix_relpath(ROOT / "tools" / tool_name, qmd.parent))
    block = live_html_block(fm)
    # Also accept a top-level include-after-body, in case a page puts it there.
    values = flatten_includes(block.get("include-after-body")) + flatten_includes(
        fm.get("include-after-body")
    )
    for raw in values:
        got = Path(raw)
        if got.as_posix() == expected.as_posix():
            return True
        # Resolve against the page folder and compare to the real file.
        try:
            if (qmd.parent / got).resolve() == (ROOT / "tools" / tool_name).resolve():
                return True
        except OSError:
            continue
    return False


def posix_relpath(target: Path, start: Path) -> str:
    return Path(target).resolve().relative_to(Path(start).resolve()).as_posix() if False else (
        Path(os_relpath(target, start))
    )


def os_relpath(target: Path, start: Path) -> str:
    import os

    return os.path.relpath(target, start)


def parse_attrs(rest: str) -> tuple[str | None, set[str], dict[str, str]]:
    """Parse a Quarto attribute block. Returns (id, classes, attrs)."""
    ident = None
    classes: set[str] = set()
    attrs: dict[str, str] = {}
    m = ATTR_RE.search(rest)
    if not m:
        return ident, classes, attrs
    body = m.group(1).strip()
    # Tokens: #id, .class, key=value / key="value"
    for tok in re.findall(r'#(?:[A-Za-z0-9_:-]+)|(?:\.[A-Za-z0-9_-]+)|(?:[A-Za-z0-9_-]+=(?:"[^"]*"|\'[^\']*\'|\S+))', body):
        if tok.startswith("#"):
            ident = tok[1:]
        elif tok.startswith("."):
            classes.add(tok[1:])
        elif "=" in tok:
            k, v = tok.split("=", 1)
            attrs[k] = v.strip("\"'")
    return ident, classes, attrs


def opted_out(classes: set[str], attrs: dict[str, str]) -> bool:
    if "fold-defs-off" in classes:
        return True
    for key in ("data-fold", "data-fold-defs"):
        v = attrs.get(key, "")
        if v and re.match(r"^(off|false|0|no)$", v, re.I):
            return True
    return False


def fold_min(attrs: dict[str, str]) -> int:
    raw = attrs.get("data-fold-min")
    if raw and raw.isdigit():
        n = int(raw)
        if n >= 0:
            return n
    return MIN_LINES


def is_long(code: str, min_lines: int = MIN_LINES) -> bool:
    lines = code.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    if len(lines) < min_lines:
        return False
    n_def = sum(1 for ln in lines if DEF_RE.match(ln))
    n_class = sum(1 for ln in lines if CLASS_RE.match(ln))
    return n_def >= 1 and (n_class >= 1 or n_def >= 2)


def strip_chunk_options(code: str) -> str:
    lines = [ln for ln in code.splitlines() if not ln.startswith("#|")]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Walk one page: collect cells, includes already handled via front matter.
# ---------------------------------------------------------------------------
class Cell:
    __slots__ = (
        "path",
        "line",
        "kind",  # "ex" | "unit" | "bare"
        "eid",
        "anchor",
        "code",
        "has_title",
        "has_tags",
        "fold_off",
        "fold_min",
        "live",
    )

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))


def walk_page(path: Path, text: str, body_start: int) -> list[Cell]:
    lines = text.splitlines()
    cells: list[Cell] = []
    # Stack of open divs: (classes, attrs, id, start_line, is_code_unit)
    stack: list[tuple[set[str], dict, str | None, int, bool]] = []
    i = body_start - 1  # 0-indexed
    in_fence = False
    fence_is_pyodide = False
    fence_start = 0
    fence_lines: list[str] = []
    unit_depth = 0  # number of open code-unit divs
    # Accumulate title/tags while inside a unit, until we close it
    pending_title = False
    pending_tags = False
    current_unit: Cell | None = None

    def inside_unit() -> bool:
        return unit_depth > 0

    n = len(lines)
    while i < n:
        line = lines[i]
        lineno = i + 1

        if in_fence:
            if FENCE_CLOSE_RE.match(line):
                code = strip_chunk_options("\n".join(fence_lines))
                if fence_is_pyodide:
                    if inside_unit() and current_unit is not None:
                        if current_unit.code is None:
                            current_unit.code = code
                        else:
                            current_unit.code += "\n" + code
                        current_unit.live = True
                    else:
                        cells.append(
                            Cell(
                                path=path,
                                line=fence_start,
                                kind="bare",
                                eid=None,
                                anchor=None,
                                code=code,
                                has_title=False,
                                has_tags=False,
                                fold_off=False,
                                fold_min=MIN_LINES,
                                live=True,
                            )
                        )
                in_fence = False
                fence_is_pyodide = False
                fence_lines = []
            else:
                fence_lines.append(line)
            i += 1
            continue

        if PYODIDE_RE.match(line):
            in_fence = True
            fence_is_pyodide = True
            fence_start = lineno
            fence_lines = []
            i += 1
            continue

        if line.startswith("```"):
            in_fence = True
            fence_is_pyodide = False
            fence_start = lineno
            fence_lines = []
            i += 1
            continue

        # Shortcodes and title/tag markup (not in fences)
        if inside_unit() and current_unit is not None:
            if 'class="code-unit-name"' in line or "class='code-unit-name'" in line:
                current_unit.has_title = True
            if (
                'class="code-unit-tag"' in line
                or "class='code-unit-tag'" in line
                or 'class="code-unit-tags"' in line
            ):
                current_unit.has_tags = True

        for m in EX_RE.finditer(line):
            eid = m.group(1).strip()
            anchor = eid.replace("#", "-").lower()
            cells.append(
                Cell(
                    path=path,
                    line=lineno,
                    kind="ex",
                    eid=eid,
                    anchor=anchor,
                    code=None,  # filled later from the catalog
                    has_title=True,  # catalog supplies them; checked if missing there
                    has_tags=True,
                    fold_off=False,
                    fold_min=MIN_LINES,
                    live=True,
                )
            )

        dm = DIV_RE.match(line)
        if dm:
            rest = dm.group("rest")
            if rest.strip().startswith("{") or rest.strip():
                # Opening div (attributes or a bare name)
                ident, classes, attrs = parse_attrs(rest)
                is_unit = "code-unit" in classes
                stack.append((classes, attrs, ident, lineno, is_unit))
                if is_unit:
                    unit_depth += 1
                    eid = attrs.get("data-id")
                    if eid is None:
                        mid = DATA_ID_RE.search(line)
                        eid = mid.group(1) if mid else None
                    current_unit = Cell(
                        path=path,
                        line=lineno,
                        kind="unit",
                        eid=eid,
                        anchor=ident,
                        code=None,
                        has_title=False,
                        has_tags=False,
                        fold_off=opted_out(classes, attrs),
                        fold_min=fold_min(attrs),
                        live=False,
                    )
                    cells.append(current_unit)
            else:
                # Closer
                if stack:
                    classes, attrs, ident, start, is_unit = stack.pop()
                    if is_unit:
                        unit_depth = max(0, unit_depth - 1)
                        if unit_depth == 0:
                            current_unit = None
                        else:
                            # find the still-open unit
                            current_unit = None
                            for c in reversed(cells):
                                if c.kind == "unit" and c.path == path:
                                    # last still-open unit: approximate with depth
                                    current_unit = c
                                    # better: match by start line of remaining stack
                                    break
                            for classes2, attrs2, ident2, start2, is_unit2 in reversed(stack):
                                if is_unit2:
                                    for c in reversed(cells):
                                        if c.kind == "unit" and c.line == start2:
                                            current_unit = c
                                            break
                                    break
            i += 1
            continue

        i += 1
    return cells


def load_catalog() -> tuple[list[tuple[str, Path, int, dict]], dict[str, dict]]:
    """Return (occurrences of id in yaml, entries by id)."""
    occ: list[tuple[str, Path, int, dict]] = []
    entries: dict[str, dict] = {}
    data_dir = ROOT / "data"
    if not data_dir.is_dir():
        return occ, entries
    for yml in sorted(data_dir.glob("*.yml")):
        raw = yml.read_text(encoding="utf-8")
        if yaml is None:
            continue
        try:
            doc = yaml.safe_load(raw) or {}
        except Exception as exc:
            print(f"check-cells: could not parse {yml.relative_to(ROOT)}: {exc}", file=sys.stderr)
            continue
        items = doc.get("entries") or []
        # Line numbers: scan for '  - id: '
        lines = raw.splitlines()
        line_of: dict[str, int] = {}
        pending = None
        for i, ln in enumerate(lines, 1):
            m = re.match(r"\s*-\s*id:\s*(\S+)", ln)
            if m:
                line_of[m.group(1)] = i
        for item in items:
            if not isinstance(item, dict):
                continue
            eid = str(item.get("id") or "")
            if not eid:
                continue
            loc = line_of.get(eid, 1)
            occ.append((eid, yml, loc, item))
            # First wins for lookup; duplicates reported separately
            entries.setdefault(eid, item)
    return occ, entries


def folder_for(eid: str, entry: dict) -> Path | None:
    folder = entry.get("folder")
    if folder:
        p = ROOT / folder
        return p if p.is_dir() else None
    # Mirror validate-data: Ex#PY-0001 -> data/py/ex-0001
    # Lab#DL01-1 is a lab; code may not be under data/.
    m = re.match(r"^(Ex|Lab)#([A-Z]{2})-(\d{4})$", eid)
    if m:
        kind, sec, num = m.group(1).lower(), m.group(2).lower(), m.group(3)
        p = ROOT / "data" / sec / f"{kind}-{num}"
        if (p / "starter.py").is_file():
            return p
    m = re.match(r"^(Ex|Lab)#([A-Z]{2})(\d{2})-(\d+[A-Za-z]?)$", eid)
    if m:
        kind, sec, num = m.group(1).lower(), m.group(2).lower(), m.group(4)
        p = ROOT / "data" / sec / f"{kind}-{num}"
        if (p / "starter.py").is_file():
            return p
    return None


def starter_for(eid: str, entry: dict) -> str | None:
    typ = str(entry.get("type") or "").lower()
    folder = folder_for(eid, entry)
    if folder and (folder / "starter.py").is_file():
        return (folder / "starter.py").read_text(encoding="utf-8")
    return None


def rel(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def loc(path: Path, line: int) -> str:
    return f"{rel(path)}:{line}"


def report(title: str, rows: list[str], kind: str) -> None:
    label = "warning" if kind == "warning" else "error"
    print(f"== {title} ==")
    if not rows:
        print(f"  (none)")
    else:
        for row in rows:
            print(f"  {row}")
        print(f"  ({len(rows)} {label}{'s' if len(rows) != 1 else ''})")
    print()


def main() -> int:
    catalog_occ, catalog = load_catalog()
    pages = iter_qmd()

    bare_rows: list[str] = []
    missing_include: list[str] = []
    missing_fold: list[str] = []
    missing_copy: list[str] = []
    dup_rows: list[str] = []
    meta_rows: list[str] = []

    # id -> list of (source, path, line)
    id_uses: dict[str, list[tuple[str, Path, int]]] = defaultdict(list)
    for eid, path, line, _item in catalog_occ:
        id_uses[eid].append(("catalog", path, line))

    # per-page anchors
    page_anchors: dict[Path, list[tuple[str, int]]] = defaultdict(list)

    for path in pages:
        text = path.read_text(encoding="utf-8")
        fm, body_start = parse_front_matter(text)
        live = is_live_html(fm)
        cells = walk_page(path, text, body_start)

        uses_cards = any(c.kind in {"ex", "unit"} for c in cells)
        uses_runnable = any(c.kind == "ex" or (c.kind == "unit" and c.live) for c in cells)
        has_cu = has_include(fm, path, "code-unit.html")
        has_fold = has_include(fm, path, "fold-long-code.html")
        has_copy = has_include(fm, path, "copy-code.html")

        if uses_cards and not has_cu:
            missing_include.append(loc(path, 1) + "  uses .code-unit or {{< ex >}} but missing path-relative tools/code-unit.html include")

        if uses_runnable and not has_copy:
            missing_copy.append(loc(path, 1) + "  has runnable cards but missing path-relative tools/copy-code.html include")

        long_on_page: list[Cell] = []

        for c in cells:
            if c.kind == "bare" and live:
                bare_rows.append(loc(path, c.line) + "  {pyodide} is not inside a .code-unit card")

            if c.kind == "ex" and c.eid and c.eid in catalog:
                entry = catalog[c.eid]
                starter = starter_for(c.eid, entry)
                if starter is not None:
                    c.code = starter
                # Title/tags come from the catalog
                name = entry.get("name")
                tags = entry.get("tags") or []
                c.has_title = bool(name)
                c.has_tags = bool(tags)
                if not c.has_title or not c.has_tags:
                    bits = []
                    if not c.has_title:
                        bits.append("title")
                    if not c.has_tags:
                        bits.append("tags")
                    meta_rows.append(
                        loc(path, c.line)
                        + f"  {c.eid} catalog entry missing {', '.join(bits)}"
                    )

            if c.kind == "unit":
                if not c.has_title or not c.has_tags:
                    bits = []
                    if not c.has_title:
                        bits.append("title")
                    if not c.has_tags:
                        bits.append("tags")
                    who = c.eid or (f"#{c.anchor}" if c.anchor else "untitled card")
                    meta_rows.append(loc(path, c.line) + f"  {who} missing {', '.join(bits)}")

            if c.eid:
                id_uses[c.eid].append(("page", path, c.line))
            if c.anchor:
                page_anchors[path].append((c.anchor, c.line))

            if (
                c.live
                and not c.fold_off
                and c.code
                and is_long(c.code, c.fold_min or MIN_LINES)
            ):
                long_on_page.append(c)

        if long_on_page and not has_fold:
            for c in long_on_page:
                who = c.eid or (f"#{c.anchor}" if c.anchor else "card")
                missing_fold.append(
                    loc(path, c.line)
                    + f"  {who} is long (fold rule) but the page has no path-relative tools/fold-long-code.html include"
                )

    # Duplicate ids: catalog once + one page card is OK.
    # Two catalog rows, or two page cards, or cards on two pages = error.
    for eid, uses in sorted(id_uses.items()):
        cat = [u for u in uses if u[0] == "catalog"]
        pages_u = [u for u in uses if u[0] == "page"]
        bad = False
        reason = ""
        if len(cat) > 1:
            bad = True
            reason = "appears more than once in the catalog"
        if len(pages_u) > 1:
            # more than one card (same page or several pages)
            bad = True
            reason = "used on more than one card"
        if bad:
            places = ", ".join(f"{src} {loc(p, ln)}" for src, p, ln in uses)
            dup_rows.append(f"{eid} {reason}: {places}")

    # Duplicate anchors on the same page
    for path, items in sorted(page_anchors.items(), key=lambda kv: rel(kv[0])):
        seen: dict[str, list[int]] = defaultdict(list)
        for anchor, line in items:
            seen[anchor].append(line)
        for anchor, lines in sorted(seen.items()):
            if len(lines) > 1:
                refs = ", ".join(str(n) for n in lines)
                dup_rows.append(f"{rel(path)}  anchor #{anchor} reused on lines {refs}")

    print("check-cells: wiki cell lint\n")
    report("1. Bare {pyodide} outside .code-unit (live-html) [error]", bare_rows, "error")
    report("2. Missing path-relative tools/code-unit.html include [error]", missing_include, "error")
    report("3. Long foldable cards, missing fold-long-code.html [warning]", missing_fold, "warning")
    report("4. Duplicate Ex#/Lab# ids or card anchors [error]", dup_rows, "error")
    report("5. Code-unit cards missing title/tags [warning]", meta_rows, "warning")
    report("6. Missing path-relative tools/copy-code.html include on a runnable-card page [error]", missing_copy, "error")

    print("== Summary ==")
    print(f"  bare-pyodide:         {len(bare_rows)}")
    print(f"  missing-include:      {len(missing_include)}")
    print(f"  missing-fold-include: {len(missing_fold)} (warnings)")
    print(f"  duplicate-ids:        {len(dup_rows)}")
    print(f"  missing-title-tags:   {len(meta_rows)} (warnings)")
    print(f"  missing-copy-include: {len(missing_copy)}")
    errors = len(bare_rows) + len(missing_include) + len(dup_rows) + len(missing_copy)
    warnings = len(missing_fold) + len(meta_rows)
    print(f"  errors: {errors}  warnings: {warnings}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
