# Code cells

Standard, 2 December 2026, Europe/Madrid. How to add a new runnable or read-only code cell on this wiki.

This page is the SSoT. It lives in the wiki repo at `tools/CODE-CELLS.md`, next to the includes, versioned with the site. A team copy is at `/workspace/wiki-team/CODE-CELLS.md`. `TEAM.md` points here. The look is established in shipping code and in DECISIONS (the gold rule).

## Gold rule

The way code cells run and look is established for the whole site. Do not change the template, theme, extensions, `tools/code-unit.html`, `tools/expand-exercises.py`, or the render format. Do not use a `--to` override. New includes (like `fold-long-code.html`, and later `copy-code.html`) are allowed only when they do not change that look.

## Four kinds

1. **Runnable catalog card.** `{{< ex Ex#PY-0001 >}}` (or the matching Lab/Ex id). Metadata and starter live in `data/<sec>.yml` + `data/<sec>/ex-NNNN/`. `tools/expand-exercises.py` turns the marker into a `.code-unit` with a live `{pyodide}` editor at pre-render. Use this for Helsinki Python and any worked example that should be catalogued (title, tags, credit, sample, a stable id).
2. **Runnable inline card.** Hand-written `::: {.code-unit #anchor data-id="Ex#DL01-1"}` around a `{pyodide}` block, plus a `.code-unit-meta` header (name + tags) and the id badge `[Ex#DL01-1](#anchor){.code-unit-id}`. Use this for lab walk-through cells and one-off live demos that are not (yet) in the catalog, or that need quarto-live options (`#| fig-width`, extra packages). Prefer the catalog when the cell is a reusable example.
3. **Read-only style card.** `::: {.code-unit}` (optional `#anchor` and `data-type`) with a `code-unit-meta` header (name + tags, **no credit line**) around a static ` ``` py ` fence. Use this when the code cannot run in the browser (pygame, `urllib`, a local `.py` module, `input()`, file delete, and so on) but should still look like a card.
4. **Plain block.** A bare ` ``` py ` or `{pyodide}` with no `.code-unit`. Avoid for anything a student should run or copy as a unit. Leave only for tiny snippets in running text, if a card would be noise.

Do not call `input()` in a live cell; use fixed values and say so. Add `#| autorun: true` on live cells.

## Front matter

Pages with any card (kinds 1–3) use `format: live-html` with the same theme as the rest of the site (`cosmo` / `darkly` + `tools/dark-rosepine.scss`, `../styles.css` or `../../styles.css` from a nested folder), and:

```
include-after-body:
  - ../tools/code-unit.html
  - ../tools/fold-long-code.html    # if the page has or may have long runnable cards
  - ../tools/copy-code.html         # required on every page with runnable cards
```

`code-unit.html` first, then fold (when needed), then copy. Path depth must match the page folder. Pages with only read-only cards still need `code-unit.html` but not `copy-code.html`.

A `pyodide: packages:` key is only for listing extra wheels (numpy, matplotlib). It is not a new render path and must not change how the cell looks. Helsinki pages that stay in the stdlib omit it.

Do not add a `pyodide:` key just to “enable” cells. `live-html` plus the include is enough.

Read-only cards need a small flatten of Quarto’s default `sourceCode` box so the `.code-unit` frame is the only chrome. That CSS lives once in `styles.css`. Do not copy it into page-local `include-in-header` blocks, and do not restyle it.

## Ids and catalog

Ids are fixed forever and do not encode a page.

- Examples: `Ex#PY-0001` (legacy four-digit form, still used in Python) or `Ex#DL01-1` (unit form). Deep Learning must use the unit form. Other sections may use four-digit `Ex#<SEC>-0001` or unit form. Do not invent mixed forms.
- Labs: `Lab#FU01-1`, `Lab#DL01-1`, `Lab#LL02-1`.

`ML-WIKI-PLAN.md` has a 2 December 2026 amendment that records this shipped form. The 18 November 2026 pilot `Ex#PY01-3` was not the form that shipped.

Catalog (`data/py.yml`, `data/dl.yml`, `data/ll.yml`): required fields are `id`, `name`, `tags` (2–4), `description`, `credit` (author, url, licence), plus `type`, `section`, `level`, `source`, `page`, `status`. Helsinki/example entries also have `solution` (`hidden` / `show` / `toggle`). Labs are pinned to a GitHub tree (`repo`, `path`, `ref`) or an in-repo `path`. Do not store `files` / `filesQty` / `sample_output` in the yaml.

Folder: `data/<sec>/ex-NNNN/` with `starter.py` (required), optional `sample.txt` (add it when output is deterministic) and optional `solution.py`. Next Python id continues from the current last (`Ex#PY-0181` as of 77e0f2d).

## Header, tags, credit, theme

**Every card — runnable (kinds 1 and 2) and read-only (kind 3) — must have a `.code-unit-meta` header with a name and 2–4 tags**, the same markup as a Helsinki catalog card:

```
<div class="code-unit-meta">
<div class="code-unit-name">The title</div>
<div class="code-unit-tags"><span class="code-unit-tag">tag-one</span> <span class="code-unit-tag">tag-two</span></div>
</div>
```

An id badge alone is not enough. On a runnable card the copy-code icon sits in that header. Read-only cards keep Quarto's own copy button on the static block; do not add a second button.

A catalog card shows: title, tag chips, credit line (when sourced), id badge in the toolbar, then the editor, then Output / Sample tabs if `sample.txt` exists.

A read-only card shows: title and tags only. **No credit line.** No Run / Reload / Clear.

An inline lab or article cell shows the same name + tags header, then the id badge, then the editor.

Theme and colours come only from `styles.css` + the Rose Pine dark tokens. Do not add page-local colours for cells.

Credit:

- Sourced material (Helsinki, Karpathy, Raschka, a talk, a poster): credit author, link, licence, as the catalog already does. On an inline card, a credit line in the same `.code-unit-meta` is fine; the page or catalog may also name the source. Do not invent a second visual style for credit.
- Albert’s own work (his images, cells written for this wiki): no credit line.
- Read-only cards: no credit line.

## Fold

`tools/fold-long-code.html` (header in that file is the precise contract). Default: a card is long when it has **≥ 25 lines** (trailing blanks ignored) **and** at least one `def` **and** (a `class` **or** two or more `def`s). Then every outermost `def` body starts folded. Class lines stay open. `data-fold="off"` opts out; `data-fold="def,class"` and `data-fold-min="N"` override. Reload re-folds. Include it on every page that has or may have a long runnable card.

## Buttons

Shipped on runnable cards, right-aligned: **Download**, **Reload**, **Clear**, **Run Code**. Fork is omitted on purpose (no sensible target). Narrow screens: secondary actions become icon-only, Run stays labelled.

**Copy** on runnable cards comes from `tools/copy-code.html`. The icon sits in the `.code-unit-meta` header and copies the editor's full current document (including folded bodies and any edits). Do not add a one-off copy button on a page. Read-only cards already have Quarto's own copy button on the static `py` block; `copy-code.html` leaves those alone.

## Links and anchors

The id badge is a self-link to `#<anchor>`. Default anchor is the id in lowercase with `#` → `-` (`Ex#PY-0001` → `#ex-py-0001`). Inline cards set `#anchor` on the div and must keep `data-id` in sync. Do not invent a second id scheme on the same cell.

## Labs

Explain the idea in prose **before** the cell. The `.labs` heading block names the lab (`Lab#…`). Keep cells small enough to run in the browser; heavy code stays in the pinned repo. Same card chrome, **required header** (name + tags), copy-code include, and fold policy as the rest of the site.

## Margin mini-maps

Optional. For a long folded cell, a screenshot of the folded view may sit in `::: {.column-margin .margin-clear}` beside the card, with a short caption (“each function shows as one line…”). Used today next to `Ex#PY-0179` and `#dl01-4-mlp`. Do not add a mini-map on every long cell; only when the folded shape itself is the point.

## Checklist for a new cell

- [ ] Kind chosen (catalog / inline / read-only / really a plain block).
- [ ] Page has `live-html` + `code-unit.html` (and `fold-long-code.html` if it may be long, and `copy-code.html` if it has runnable cards), in that order.
- [ ] Relative include path is correct. No `--to`. No template/theme edits.
- [ ] Id is unique, valid, and does not reuse a retired form. Catalog + folder if kind 1.
- [ ] **Header required** on every card, runnable and read-only: `.code-unit-meta` with a name and 2–4 tags. Credit only if sourced; none on Albert’s own or on read-only cards.
- [ ] Live: `#| autorun: true`, no `input()`, fixed values, sample tab if output is stable.
- [ ] Read-only: static `py` fence, flatten CSS comes from `styles.css`, no credit, no Run.
- [ ] Long cell: fold include on the page; `data-fold="off"` only if folding would hide the point.
- [ ] Lab: explanation before the code; same header as Helsinki cards.
- [ ] Run `python3 tools/check-cells.py` from the repo root, then render with `prender.py` (no `--to`) and check the card in the HTML.

## Pre-ship test rule

DRAFT, proposed 3 December 2026, not yet approved by Albert. Replaces the by-hand browser test. Before every ship:

1. Run `python3 tools/check-cells.py` over the whole site. It must report 0 errors.
2. Render with `prender.py` (no `--to`), then run the headless cell test from the repo root:

   ```
   /workspace/wiki-team/.venv-ml/bin/python tools/test-cells.py
   ```

   By default it diffs against `origin/master`, finds the changed `.qmd` pages and tests every runnable cell on them in headless Chromium: load and autorun (no Python error), Run, Reload, Clear, Download, Copy, and folding when the card is long. It prints a pass/fail table and exits 1 on any failure.
3. If `styles.css`, any `tools/` include (`*.html`, `*.js`, `*.css`, `*.scss`, `*.lua`), `tools/expand-exercises.py`, `_quarto.yml` or `_extensions/` changed, the script tests every cell on the whole site by itself. `--all` forces that, `--pages <page>` picks pages by hand. Edits to this guide or to page text with no cell change do not trigger it.
4. A failure stops the ship. Fix it, or report it, before anything is pushed or published. A warning (for example an autorun cell that prints nothing) does not stop the ship, but read it.
5. The script only reads the rendered `_site`. It never changes a page, an include or how a cell looks (the gold rule).

Not covered by the script, so look by eye when it matters: how the card looks (spacing, colours, narrow screens), the margin mini-maps, and cells that need a real keyboard (`input()` is banned anyway).

## Check

From the repo root, after you add or edit cells:

```
python3 tools/check-cells.py
```

Standalone, not hooked into pre-render. It does not change files. Exit 1 if it finds:

1. A bare `{pyodide}` cell on a `live-html` page that is not inside a `.code-unit` (error).
2. A page that uses `.code-unit` or `{{< ex >}}` but is missing the path-relative `tools/code-unit.html` include (error).
3. A long foldable card whose page is missing `fold-long-code.html` (warning).
4. A duplicate `Ex#` / `Lab#` id, or two cards with the same anchor on one page (error). A catalog row plus one page card is fine.
5. A `.code-unit` card missing a title or tags (warning).

Fix errors before you render. Warnings are still to be cleaned up.

## Remaining gaps

| Gap | Status |
|---|---|
| Copy button | `copy-code.html` is included on every runnable-card page. The icon sits in the `.code-unit-meta` header. Read-only cards keep Quarto's own copy button. Do not fork a page-local button. |
| Mini-maps only on two cells | Keep optional, case by case. |
| Some pages use `pyodide: packages:` | Keep only as a package list. |
| No repo README/CONTRIBUTING for cells | A short pointer from this guide is enough. |

## Helpers

- The lint is `tools/check-cells.py` (see Check). The browser test is `tools/test-cells.py` (see Pre-ship test rule). Do not change the renderer to hook either in.
- A snippet (editor or a short `tools/cell-snippets.md`) for the four kinds is still a proposal, so a new cell is copied, not invented.
- Not a new template, and not a change to `code-unit.html` or `expand-exercises.py`.
