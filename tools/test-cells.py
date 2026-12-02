#!/usr/bin/env python3
"""Headless browser test for the runnable code cells on the ML wiki.

For every quarto-live (pyodide) cell inside a `.code-unit` card on the pages
under test, it opens the rendered page in headless Chromium and checks:

  load      the page loads, pyodide boots (once per page, shared by its cells)
            and the CodeMirror editor shows the starter code
  autorun   a cell marked `autorun: true` prints something and no Python error
            (stderr output) appears
  download  Download saves a file with the editor's code
  copy      Copy puts the editor's full document on the clipboard
  fold      a long cell (fold-long-code.html rule) opens folded; a fold
            placeholder can be unfolded. "n/a" when the cell cannot fold
  reload    after an edit, Reload restores the starter code (and re-folds)
  clear     Clear empties the output
  run       Run Code prints output again, no Python error

It only reads the rendered site. It never edits sources, the template, the
theme, an include or how a cell looks.

Which pages
  default   the .qmd pages changed against --base (default origin/master):
            committed, uncommitted and untracked. If styles.css or any shared
            include/theme file changed (tools/*.html|js|css|scss|lua|py that
            affect rendering, _quarto.yml, _extensions/), it tests every cell on
            the whole site. A data/ change tests the pages that use those ids.
  --all     every page with a runnable cell.
  --pages   explicit pages (.qmd or .html path, or a name like
            generative/generative-transformer); overrides git.

Run it after rendering (prender.py, no --to), from the repo root:

  QUARTO_PYTHON=/workspace/wiki-team/.venv-ml/bin/python \
    python3 /workspace/wiki-team/tooling/prender.py --jobs 4
  /workspace/wiki-team/.venv-ml/bin/python tools/test-cells.py

Needs Playwright for Python. Uses Playwright's Chromium, or falls back to
/usr/bin/google-chrome. Exit code 0 = everything passed (warnings allowed),
1 = at least one failure, 2 = usage / setup error.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import functools
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_DEFAULT = ROOT / "_site"

# Files whose change can alter every cell on the site -> test everything.
SHARED_EXACT = {"styles.css", "_quarto.yml"}
SHARED_PREFIXES = ("_extensions/",)
SHARED_TOOL_EXT = {".html", ".js", ".css", ".scss", ".lua"}
SHARED_TOOL_FILES = {"tools/expand-exercises.py"}

DEFAULT_WORKERS = min(6, max(2, (os.cpu_count() or 4) - 2))

SKIP_DIRS = {"_archive", "_site", "_extensions", "node_modules", "tools", "data", "images", "files", "videos"}

PASS, FAIL, WARN, SKIP, NA = "pass", "FAIL", "warn", "skip", "n/a"
CHECKS = ["load", "autorun", "download", "copy", "fold", "reload", "clear", "run"]
SYMBOL = {PASS: "ok", FAIL: "FAIL", WARN: "warn", SKIP: "skip", NA: "n/a"}


# --------------------------------------------------------------------------
# which pages
# --------------------------------------------------------------------------
def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def changed_files(base: str) -> list[str]:
    """Files changed vs base: committed + uncommitted tracked + untracked."""
    names: set[str] = set()
    names.update(git("diff", "--name-only", "--diff-filter=d", base, "--").splitlines())
    names.update(git("ls-files", "--others", "--exclude-standard").splitlines())
    return sorted(n for n in names if n)


def is_shared(path: str) -> bool:
    if path in SHARED_EXACT or path in SHARED_TOOL_FILES:
        return True
    if path.startswith(SHARED_PREFIXES):
        return True
    p = Path(path)
    if p.name == "styles.css":
        return True
    return path.startswith("tools/") and p.suffix in SHARED_TOOL_EXT


def all_qmd() -> list[Path]:
    out = []
    for p in sorted(ROOT.rglob("*.qmd")):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in SKIP_DIRS or any(x.startswith(".") for x in rel.parts):
            continue
        out.append(rel)
    return out


def pages_for_data(path: str, qmds: list[Path]) -> list[Path]:
    """data/<sec>.yml -> pages using that section's ids; data/<sec>/ex-NNNN/ -> that id."""
    parts = Path(path).parts
    if parts[0] != "data" or len(parts) < 2:
        return []
    sec = Path(parts[1]).stem.upper()
    pats = [re.compile(rf"(?:Ex|Lab)#{re.escape(sec)}[A-Z0-9]*-", re.I)]
    if len(parts) >= 3:
        m = re.match(r"ex-(.+)$", parts[2])
        if m:
            pats = [re.compile(rf"(?:Ex|Lab)#{re.escape(sec)}-?{re.escape(m.group(1))}\b", re.I)]
    hits = []
    for q in qmds:
        try:
            txt = (ROOT / q).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if any(p.search(txt) for p in pats):
            hits.append(q)
    return hits


def select_pages(args) -> tuple[list[Path], str]:
    """Returns (qmd paths relative to ROOT, human reason)."""
    qmds = all_qmd()
    if args.pages:
        out = []
        for name in args.pages:
            n = re.sub(r"\.(qmd|html)$", "", name.strip().lstrip("./"))
            n = n.removeprefix("_site/")
            q = Path(n + ".qmd")
            if not (ROOT / q).exists():
                print(f"error: no such page: {name}", file=sys.stderr)
                raise SystemExit(2)
            out.append(q)
        return out, "pages given with --pages"
    if args.all:
        return qmds, "--all"
    changed = changed_files(args.base)
    shared = [c for c in changed if is_shared(c)]
    if shared:
        return qmds, f"shared file changed ({', '.join(shared[:4])}{'...' if len(shared) > 4 else ''}) -> whole site"
    chosen: dict[Path, None] = {}
    qset = set(qmds)
    for c in changed:
        p = Path(c)
        if p.suffix == ".qmd" and p in qset:
            chosen[p] = None
        elif c.startswith("data/"):
            for q in pages_for_data(c, qmds):
                chosen[q] = None
    return list(chosen), f"{len(chosen)} page(s) changed vs {args.base}"


# --------------------------------------------------------------------------
# static info from the rendered html
# --------------------------------------------------------------------------
_CONTENT_RE = re.compile(r'<script type="pyodide-(\d+)-contents">\s*([A-Za-z0-9+/=\s]+?)\s*</script>')


def static_cells(html: str) -> dict[int, dict]:
    """pyodide-N -> {autorun, edit, code} decoded from the quarto-live payload."""
    out: dict[int, dict] = {}
    for m in _CONTENT_RE.finditer(html):
        n = int(m.group(1))
        try:
            obj = json.loads(base64.b64decode(m.group(2)))
        except Exception:
            continue
        if n in out or not isinstance(obj, dict) or "code" not in obj:
            continue
        attr = obj.get("attr") or {}
        out[n] = {"autorun": bool(attr.get("autorun")), "edit": attr.get("edit", True) is not False,
                  "code": obj.get("code") or ""}
    return out


def fold_expected(code: str, min_lines: int, opt: str | None) -> bool:
    """Mirror of the fold-long-code.html default rule (see that file's header)."""
    lines = code.replace("\r", "").split("\n")
    while len(lines) > 1 and not lines[-1].strip():
        lines.pop()
    if len(lines) < min_lines:
        return False
    if opt and re.match(r"^(off|false|0|no)$", opt.strip(), re.I):
        return False
    defs = [l for l in lines if re.match(r"^\s*(?:async\s+)?def\s", l)]
    classes = [l for l in lines if re.match(r"^\s*class\s", l)]
    kinds = [k for k in re.split(r"[\s,;]+", (opt or "").lower()) if k in ("def", "class")]
    if kinds:
        return any(re.match(rf"^\s*(?:async\s+)?{k}\s", l) for l in lines for k in kinds)
    # one-liner defs (body on the same line) are not folded
    multi = [l for l in defs if l.rstrip().endswith(":")]
    return bool(multi) and (bool(classes) or len(multi) >= 2)


# --------------------------------------------------------------------------
# results
# --------------------------------------------------------------------------
@dataclass
class CellResult:
    page: str
    cell: str
    checks: dict = field(default_factory=dict)  # name -> (status, detail)
    seconds: float = 0.0

    def set(self, name: str, status: str, detail: str = ""):
        self.checks[name] = (status, detail)

    @property
    def failed(self) -> bool:
        return any(s == FAIL for s, _ in self.checks.values())


@dataclass
class PageResult:
    page: str
    cells: list = field(default_factory=list)
    error: str = ""
    notes: list = field(default_factory=list)
    seconds: float = 0.0

    @property
    def failed(self) -> bool:
        return bool(self.error) or any(c.failed for c in self.cells)


# --------------------------------------------------------------------------
# local server
# --------------------------------------------------------------------------
class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(site: Path):
    handler = functools.partial(_Quiet, directory=str(site))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


# --------------------------------------------------------------------------
# in-page helpers
# --------------------------------------------------------------------------
JS_HELPERS = r"""
(() => {
  const units = () => [...document.querySelectorAll('.code-unit')].filter(u => u.querySelector('.exercise-cell'));
  const view = (u) => {
    const c = u.querySelector('.cm-content');
    let v = c && c.cmView;
    if (!v) return null;
    if (v.view && v.view.state && typeof v.view.dispatch === 'function') v = v.view;
    else { while (v.parent) v = v.parent; if (v.view && v.view.state) v = v.view; }
    return v.state && v.state.doc && typeof v.dispatch === 'function' ? v : null;
  };
  window.__tc = {
    count: () => units().length,
    info: (i) => {
      const u = units()[i]; if (!u) return null;
      const ex = u.querySelector('.exercise-cell');
      return { id: u.id || '', dataId: u.getAttribute('data-id') || '', n: ex && /pyodide-(\d+)/.test(ex.id) ? +RegExp.$1 : 0,
               hasEditor: !!u.querySelector('.cm-editor'), fold: u.getAttribute('data-fold'),
               foldMin: u.getAttribute('data-fold-min'), copyOff: u.getAttribute('data-copy') };
    },
    doc: (i) => { const v = view(units()[i]); return v ? v.state.doc.toString() : null; },
    edit: (i, text) => { const v = view(units()[i]); if (!v) return false;
      v.dispatch({changes: {from: v.state.doc.length, insert: text}}); return true; },
    out: (i) => {
      const u = units()[i]; const c = u.querySelector('.cell-output-container');
      if (!c) return {kids: 0, text: '', stderr: '', stdout: ''};
      const text = c.innerText.trim();
      const err = [...c.querySelectorAll('.cell-output-stderr')].map(e => e.innerText).join('\n').trim();
      const outp = [...c.querySelectorAll('.cell-output-stdout')].map(e => e.innerText).join('\n').trim();
      return {kids: c.children.length, text, stderr: err, stdout: outp,
              rich: c.querySelectorAll('img,canvas,svg,table,figure,iframe').length};
    },
    reveal: (i) => {   // open the tab / <details> that hides the cell, like a reader would
      let e = units()[i], n = 0;
      while (e && e !== document.body) {
        if (e.classList && e.classList.contains('tab-pane') && !e.classList.contains('active')) {
          const t = document.querySelector('[data-bs-target="#' + e.id + '"], a[href="#' + e.id + '"]');
          if (t) { t.click(); n++; }
        }
        if (e.tagName === 'DETAILS' && !e.open) { e.open = true; n++; }
        e = e.parentElement;
      }
      return n;
    },
    folds: (i) => units()[i].querySelectorAll('.cm-foldPlaceholder').length,
    busy: () => !![...document.querySelectorAll('.exercise-editor-eval-indicator')].some(e => !e.classList.contains('d-none')),
  };
})()
"""


def has_output(o: dict) -> bool:
    return bool(o and (o["text"] or o.get("rich") or o["kids"]))


def compact(s: str) -> str:
    return "\n".join(l.rstrip() for l in s.replace("\r", "").splitlines() if l.strip())


# --------------------------------------------------------------------------
# the tests
# --------------------------------------------------------------------------
async def wait_for(pred, timeout: float, step: float = 0.1):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        v = await pred()
        if v:
            return v
        await asyncio.sleep(step)
    return None


async def wait_idle(page, quiet: float, timeout: float) -> bool:
    """True once no eval spinner has been visible for `quiet` seconds."""
    end = time.monotonic() + timeout
    calm_since = None
    while time.monotonic() < end:
        if await page.evaluate("window.__tc.busy()"):
            calm_since = None
        else:
            calm_since = calm_since or time.monotonic()
            if time.monotonic() - calm_since >= quiet:
                return True
        await asyncio.sleep(0.1)
    return False


def stderr_verdict(o: dict, code: str):
    """stderr output is how quarto-live shows a Python error (message only)."""
    if not o or not o.get("stderr"):
        return None
    msg = o["stderr"].replace("\n", " ")[:160]
    if re.search(r"stderr|warnings\.|\bwarn\(", code):
        return (WARN, f"stderr output (code writes to stderr/warns): {msg}")
    return (FAIL, f"Python error: {msg}")


CLIP_LOCK = None  # asyncio.Lock, created inside the running loop


async def test_cell(page, i: int, spec: dict, res: CellResult, args, state: dict):
    t0 = time.monotonic()
    info = await page.evaluate(f"window.__tc.info({i})")
    unit = page.locator(".code-unit:has(.exercise-cell)").nth(i)
    code0 = await page.evaluate(f"window.__tc.doc({i})")
    res.cell = info["dataId"] or info["id"] or f"cell-{i + 1}"

    # ---- load
    if not info["hasEditor"] or code0 is None:
        res.set("load", FAIL, "no CodeMirror editor appeared")
        return
    if not code0.strip():
        res.set("load", FAIL, "editor is empty")
        return
    if await page.evaluate(f"window.__tc.reveal({i})"):
        await asyncio.sleep(0.5)
    res.set("load", PASS, f"{len(code0.splitlines())} lines")
    code_src = spec.get("code") or code0

    # ---- autorun
    o = await page.evaluate(f"window.__tc.out({i})")
    if spec.get("autorun"):
        if not has_output(o):
            res.set("autorun", WARN, "autorun cell printed nothing")
        elif (v := stderr_verdict(o, code_src)):
            res.set("autorun", *v)
        else:
            res.set("autorun", PASS, f"{len(o['text'])} chars" if o["text"] else "figure/rich output")
    else:
        res.set("autorun", SKIP, "not autorun")
    had_output = has_output(o)

    # ---- download
    dl = unit.locator("button.code-unit-action-download")
    try:
        if await dl.count() == 0:
            res.set("download", FAIL, "no Download button")
        else:
            async with page.expect_download(timeout=10000) as di:
                await dl.first.click(timeout=10000)
            d = await di.value
            got = Path(await d.path()).read_text(encoding="utf-8", errors="replace")
            if not got.strip():
                res.set("download", FAIL, f"empty file {d.suggested_filename}")
            elif compact(got) != compact(code0):
                res.set("download", FAIL, f"file differs from editor ({d.suggested_filename})")
            else:
                res.set("download", PASS, d.suggested_filename)
    except Exception as e:
        res.set("download", FAIL, f"{type(e).__name__}: {str(e)[:100]}")

    # ---- copy
    cp = unit.locator("button.code-unit-copy")
    try:
        if info["copyOff"] and re.match(r"^(off|false|0|no)$", info["copyOff"], re.I):
            res.set("copy", NA, "data-copy=off")
        elif await cp.count() == 0:
            res.set("copy", FAIL, "no Copy button (copy-code.html missing?)")
        else:
            # the clipboard is shared by every page of the browser: one copy test at a time
            async with CLIP_LOCK:
                await page.evaluate("navigator.clipboard.writeText('__empty__')")
                await cp.first.click(timeout=10000)
                clip = await wait_for(
                    lambda: page.evaluate("navigator.clipboard.readText().then(t => t !== '__empty__' ? t : '')"), 3)
            cur = await page.evaluate(f"window.__tc.doc({i})")
            if not clip:
                res.set("copy", FAIL, "clipboard unchanged after click")
            elif clip != cur:
                res.set("copy", FAIL, "clipboard differs from the editor document")
            else:
                res.set("copy", PASS, f"{len(clip)} chars")
    except Exception as e:
        res.set("copy", FAIL, f"{type(e).__name__}: {str(e)[:100]}")

    # ---- fold
    expect_fold = fold_expected(code0, int(info["foldMin"]) if (info["foldMin"] or "").isdigit() else 25, info["fold"])
    if expect_fold:
        n = await wait_for(lambda: page.evaluate(f"window.__tc.folds({i})"), 12)
        if not n:
            why = "" if state["has_fold_include"] else " (page lacks fold-long-code.html)"
            res.set("fold", FAIL, f"long cell did not open folded{why}")
        else:
            try:
                await unit.locator(".cm-foldPlaceholder").first.click(timeout=5000)
                after = await wait_for(lambda: page.evaluate(f"window.__tc.folds({i}) < {n}"), 3)
                res.set("fold", PASS if after else FAIL, f"{n} folded" if after else "placeholder did not unfold")
            except Exception as e:
                res.set("fold", FAIL, f"unfold click: {str(e)[:80]}")
    else:
        res.set("fold", NA, "cell too short / cannot fold")

    # ---- reload: edit, Reload, starter must come back
    rl = unit.locator(".code-unit-action-reload")
    try:
        if await rl.count() == 0:
            res.set("reload", FAIL, "no Reload button")
        else:
            await page.evaluate(f"window.__tc.edit({i}, '\\n# edited by test-cells')")
            if await page.evaluate(f"window.__tc.doc({i})") == code0:
                res.set("reload", FAIL, "could not edit the editor")
            else:
                await rl.first.click(timeout=10000)
                ok = await wait_for(lambda: page.evaluate(f"window.__tc.doc({i}) === {json.dumps(code0)}"), 10)
                if not ok:
                    res.set("reload", FAIL, "Reload did not restore the starter code")
                elif expect_fold:
                    n = await wait_for(lambda: page.evaluate(f"window.__tc.folds({i})"), 12)
                    res.set("reload", PASS if n else FAIL, "restored, re-folded" if n else "restored but did not re-fold")
                else:
                    res.set("reload", PASS, "restored")
                await wait_idle(page, 0.5, args.cell_timeout)
    except Exception as e:
        res.set("reload", FAIL, f"{type(e).__name__}: {str(e)[:100]}")

    # ---- clear
    cl = unit.locator("button.code-unit-action-clear")
    try:
        if await cl.count() == 0:
            res.set("clear", FAIL, "no Clear button")
        else:
            await cl.first.click(timeout=10000)
            ok = await wait_for(lambda: page.evaluate(f"(() => {{ const o = window.__tc.out({i}); return !o.text && !o.kids && !o.rich; }})()"), 3)
            res.set("clear", PASS if ok else FAIL, "" if ok else "output still there after Clear")
    except Exception as e:
        res.set("clear", FAIL, f"{type(e).__name__}: {str(e)[:100]}")

    # ---- run
    rn = unit.locator(".code-unit-action-run, .exercise-editor-btn-run-code")
    try:
        if await rn.count() == 0:
            res.set("run", FAIL, "no Run Code button")
        else:
            await rn.first.click(timeout=10000)
            if had_output:
                got = await wait_for(lambda: page.evaluate(f"(() => {{ const o = window.__tc.out({i}); return !!(o.text || o.kids || o.rich); }})()"), args.cell_timeout)
                if not got:
                    res.set("run", FAIL, f"no output {args.cell_timeout:.0f}s after Run")
                    return
            else:
                await asyncio.sleep(1.0)
            await wait_idle(page, 0.5, args.cell_timeout)
            o = await page.evaluate(f"window.__tc.out({i})")
            if (v := stderr_verdict(o, code_src)):
                res.set("run", *v)
            elif had_output and not has_output(o):
                res.set("run", FAIL, "output vanished")
            elif not had_output:
                res.set("run", PASS, "ran, no output" if not has_output(o) else "output")
            else:
                res.set("run", PASS, f"{len(o['text'])} chars" if o["text"] else "figure/rich output")
    except Exception as e:
        res.set("run", FAIL, f"{type(e).__name__}: {str(e)[:100]}")
    res.seconds = time.monotonic() - t0


async def test_page(browser, base: str, qmd: Path, args, cdn) -> PageResult:
    rel_html = qmd.with_suffix(".html").as_posix()
    pr = PageResult(page=qmd.with_suffix("").as_posix())
    t0 = time.monotonic()
    site: Path = args.site_path
    html_path = site / rel_html
    if not html_path.exists():
        pr.error = f"not rendered: {rel_html} (run prender.py first)"
        return pr
    if (ROOT / qmd).exists() and html_path.stat().st_mtime + 2 < (ROOT / qmd).stat().st_mtime:
        pr.notes.append("rendered html is older than the .qmd: re-render first")
    html = html_path.read_text(encoding="utf-8", errors="replace")
    statics = static_cells(html)
    has_fold_include = "fold-long-code" in html or "MIN_LINES = 25" in html
    if not statics and "exercise-cell" not in html and "pyodide-" not in html:
        pr.notes.append("no runnable cells")
        pr.seconds = time.monotonic() - t0
        return pr

    ctx = await browser.new_context(accept_downloads=True, viewport={"width": 1280, "height": 900})
    try:
        await ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
    except Exception:
        pass
    if cdn is not None:
        await ctx.route(re.compile(r"https://cdn\.jsdelivr\.net/.*"), cdn)
    page = await ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)[:160]))
    try:
        await page.goto(f"{base}/{rel_html}", wait_until="load", timeout=int(args.load_timeout * 1000))
        await page.evaluate(JS_HELPERS)
        n_cells = await page.evaluate("window.__tc.count()")
        want = sum(1 for s in statics.values() if s["edit"]) or n_cells
        if n_cells == 0:
            pr.notes.append("no .code-unit with a runnable cell")
            return pr

        async def editors_ready():
            return await page.evaluate("[...Array(window.__tc.count()).keys()].every(i => window.__tc.doc(i) !== null)")
        ok = await wait_for(editors_ready, args.load_timeout)
        # autorun settle: wait until every autorun cell printed, or pyodide stayed idle
        autorun_idx = []
        for i in range(n_cells):
            inf = await page.evaluate(f"window.__tc.info({i})")
            if statics.get(inf["n"], {}).get("autorun"):
                autorun_idx.append(i)

        async def autorun_done():
            outs = [await page.evaluate(f"window.__tc.out({i})") for i in autorun_idx]
            return all(has_output(o) for o in outs)
        if autorun_idx:
            done = await wait_for(autorun_done, args.pyodide_timeout, 0.25)
            if not done:  # some printed nothing; make sure the runtime is idle before we poke it
                await asyncio.sleep(2)
        await wait_idle(page, 1.0, args.pyodide_timeout)

        if not ok:
            pr.error = "editors did not appear (page or pyodide failed to load)"
        for i in range(n_cells):
            inf = await page.evaluate(f"window.__tc.info({i})")
            cr = CellResult(page=pr.page, cell=inf["dataId"] or inf["id"] or f"cell-{i + 1}")
            pr.cells.append(cr)
            if not ok:
                cr.set("load", FAIL, "editor did not appear")
                continue
            spec = statics.get(inf["n"], {})
            await test_cell(page, i, spec, cr, args, {"has_fold_include": has_fold_include})
        if errors:
            pr.notes.append("page JS errors: " + " | ".join(errors[:3]))
            for cr in pr.cells:  # a page error is a failure of the page, shown on its first cell
                if "load" in cr.checks and cr.checks["load"][0] == PASS:
                    cr.set("load", WARN, "page JS error: " + errors[0][:100])
                    break
    except Exception as e:
        pr.error = f"{type(e).__name__}: {str(e)[:160]}"
    finally:
        await ctx.close()
    pr.seconds = time.monotonic() - t0
    return pr


def make_cdn_cache():
    """Serve pyodide's CDN files once for all pages (they are identical)."""
    cache: dict[str, tuple] = {}
    locks: dict[str, asyncio.Lock] = {}

    async def handler(route):
        url = route.request.url
        if route.request.method != "GET":
            return await route.continue_()
        lock = locks.setdefault(url, asyncio.Lock())
        async with lock:
            if url not in cache:
                try:
                    r = await route.fetch()
                    cache[url] = (r.status, r.headers, await r.body())
                except Exception:
                    return await route.continue_()
        status, headers, body = cache[url]
        h = {k: v for k, v in headers.items() if k.lower() not in ("content-encoding", "content-length", "transfer-encoding")}
        await route.fulfill(status=status, headers=h, body=body)
    return handler


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
async def run(args, qmds: list[Path], base: str) -> list[PageResult]:
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = None
        errs = []
        for kw in ({}, {"executable_path": "/usr/bin/google-chrome"}, {"channel": "chrome"}):
            try:
                browser = await p.chromium.launch(headless=True, args=["--no-sandbox"], **kw)
                break
            except Exception as e:
                errs.append(str(e).splitlines()[0])
        if browser is None:
            raise SystemExit("error: cannot launch Chromium (run `playwright install chromium`?): " + "; ".join(errs))
        global CLIP_LOCK
        CLIP_LOCK = asyncio.Lock()
        cdn = None if args.no_cdn_cache else make_cdn_cache()
        sem = asyncio.Semaphore(args.workers)
        results: list[PageResult] = []

        async def one(q):
            async with sem:
                pr = await test_page(browser, base, q, args, cdn)
                results.append(pr)
                if not args.quiet:
                    mark = "FAIL" if pr.failed else "ok"
                    print(f"  [{len(results)}/{len(qmds)}] {mark:4} {pr.page} ({pr.seconds:.0f}s, {len(pr.cells)} cell(s))", flush=True)
        await asyncio.gather(*(one(q) for q in qmds))
        await browser.close()
    results.sort(key=lambda r: r.page)
    return results


def report(results: list[PageResult], wall: float, reason: str) -> int:
    cells = [c for r in results for c in r.cells]
    print()
    hdr = f"{'page':42} {'cell':16} " + " ".join(f"{c:8}" for c in CHECKS)
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        if r.error:
            print(f"{r.page[:42]:42} {'-':16} PAGE FAIL: {r.error}")
        for c in r.cells:
            row = []
            for name in CHECKS:
                st = c.checks.get(name, (SKIP, ""))[0]
                row.append(f"{SYMBOL[st]:8}")
            print(f"{r.page[:42]:42} {c.cell[:16]:16} " + " ".join(row))
        for n in r.notes:
            if n != "no runnable cells":
                print(f"{'':42} note: {n}")
    problems = [(c, n, s, d) for c in cells for n, (s, d) in c.checks.items() if s in (FAIL, WARN)]
    if problems:
        print("\nDetails")
        for c, n, s, d in sorted(problems, key=lambda x: (x[2] != FAIL, x[0].page, x[0].cell)):
            print(f"  {SYMBOL[s]:4} {c.page} {c.cell} [{n}] {d}")
    page_errors = [r for r in results if r.error]
    n_fail = sum(1 for c in cells if c.failed) + len(page_errors)
    n_warn = sum(1 for c in cells if not c.failed and any(s == WARN for s, _ in c.checks.values()))
    n_pages = sum(1 for r in results if r.cells or r.error)
    print(f"\n{'FAIL' if n_fail else 'PASS'}: {len(cells)} cell(s) on {n_pages} page(s) | "
          f"{len(cells) - sum(1 for c in cells if c.failed)} passed, {n_fail} failed, {n_warn} with warnings | "
          f"{wall:.0f}s | scope: {reason}")
    return 1 if n_fail else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Headless test of the runnable code cells (see file header).")
    ap.add_argument("--all", action="store_true", help="test every page with a runnable cell")
    ap.add_argument("--pages", nargs="+", metavar="PAGE", help="test these pages (qmd/html path or name)")
    ap.add_argument("--base", default="origin/master", help="git ref to diff against (default origin/master)")
    ap.add_argument("--site", default=str(SITE_DEFAULT), help="rendered site dir (default ./_site)")
    ap.add_argument("--url", help="test an already served site (base URL) instead of serving --site")
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help=f"pages tested in parallel (default {DEFAULT_WORKERS})")
    ap.add_argument("--load-timeout", type=float, default=60, help="seconds for page + editors (default 60)")
    ap.add_argument("--pyodide-timeout", type=float, default=120, help="seconds for pyodide boot + autorun (default 120)")
    ap.add_argument("--cell-timeout", type=float, default=60, help="seconds for one Run (default 60)")
    ap.add_argument("--no-cdn-cache", action="store_true", help="do not share pyodide CDN downloads between pages")
    ap.add_argument("--list", action="store_true", help="only print which pages would be tested")
    ap.add_argument("--quiet", action="store_true", help="no per-page progress lines")
    args = ap.parse_args()

    args.site_path = Path(args.site).resolve()
    try:
        qmds, reason = select_pages(args)
    except RuntimeError as e:
        print(f"error: {e} (is --base a valid ref? try `git fetch origin`)", file=sys.stderr)
        return 2
    # keep only pages that can have cells (cheap text test), unless named explicitly
    if not args.pages:
        keep = []
        for q in qmds:
            try:
                t = (ROOT / q).read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if "pyodide" in t or "{{< ex " in t or "{{< lab " in t or "code-unit" in t:
                keep.append(q)
        qmds = keep
    print(f"scope: {reason}")
    print(f"pages with possible cells: {len(qmds)}")
    if args.list:
        for q in qmds:
            print("  " + q.as_posix())
        return 0
    if not qmds:
        print("nothing to test: no changed page has a runnable cell")
        return 0
    if not args.url and not args.site_path.is_dir():
        print(f"error: {args.site_path} not found; render first (prender.py)", file=sys.stderr)
        return 2
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("error: Playwright missing. Use /workspace/wiki-team/.venv-ml/bin/python or `pip install playwright`.", file=sys.stderr)
        return 2

    httpd = None
    base = args.url.rstrip("/") if args.url else None
    if not base:
        httpd, base = serve(args.site_path)
    t0 = time.monotonic()
    try:
        results = asyncio.run(run(args, qmds, base))
    finally:
        if httpd:
            httpd.shutdown()
    return report(results, time.monotonic() - t0, reason)


if __name__ == "__main__":
    sys.exit(main())
