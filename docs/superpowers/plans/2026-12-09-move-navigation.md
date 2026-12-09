# Move navigation buttons Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Six buttons under the board (first, last, previous, next, up, down) that walk a game and its variations.

**Architecture:** The pipeline writes `parent`/`game`/`before` per move and `first_move` per diagram (`build_tree`, a pure function). The reader loads the book's moves into a pure Dart `MoveTree` and the UI only calls it.

**Tech Stack:** Python (python-chess, selfcheck functions run with `.venv/bin/python`), Flutter 3.47.8 (`flutter test`).

**Spec:** `docs/superpowers/specs/2026-12-09-move-navigation-design.md`

## Global Constraints

- Code and comments in English; chat with Laurent in French.
- `schema_version` stays 1 (additive fields only). Old books must still open; their buttons are disabled.
- No change to `moves.replay`. A move with no certain parent has no navigation (no guessing).
- UI strings in the three files `lib/l10n/app_en.arb`, `app_fr.arb`, `app_es.arb`; regenerate with `flutter gen-l10n`.
- Commit without tag. Do not run a full book regeneration (Laurent starts it).

## Review Focus

- A page whose first move continues a game from the previous page: parent must cross the page.
- Two games from the same start position on one page (e.g. two exercises starting from the initial position): two games, not one.
- An illegal move in the middle of a line: no `parent`/`game` on it, and the moves after it are not linked through it.
- A book made before this change (no `parent` field): reader opens, buttons disabled, nothing crashes.
- A variation nested inside a variation: up/down move one level at a time.

---

### Task 1: build_tree in the exporter

**Files:**
- Modify: `pipeline/export_chessbook.py` (`page_data`, new `build_tree`, new `selfcheck`)

**Interfaces:**
- Produces: `build_tree(data: dict[int, dict]) -> None` mutates `data[n]["moves"]` (adds `parent: str|None`, `game: str` to every move with `ok` true) and `data[n]["diagrams"]` (adds `first_move: str` when found). `page_data` keeps `before` (`m["before"]`, only present on ok moves) in each exported move.

- [ ] **Step 1: Write `selfcheck()` first**, with `if __name__ == "__main__": selfcheck()`. Build pages by hand with `moves.replay` output replaced by small dicts `{id, ok, fen, before}` (placement+side+castling+ep+"0 1" is enough). Assertions: (a) main line 1.e4 e5 2.Nf3: parents chain, same `game`; (b) a variation `1.e4 e5 (1...c5)`: `c5.parent == e4.id`, both children of e4; (c) two games from the initial position on one page: the second `1.e4` has `parent is None` and a different `game`, and its `e5` parent is the second `e4`; (d) page 2's first move starts from page 1's last position: `parent` is page 1's last move id, `game` unchanged; (e) a move with `ok` false gets no `parent`/`game` keys and the next move (whose `before` matches nothing) starts a new game; (f) a diagram whose placement equals the first move's `before` gets `first_move` = that move id; a diagram matching no root gets none.
- [ ] **Step 2: Run** `cd pipeline && .venv/bin/python export_chessbook.py` — expect failure (`build_tree` undefined).
- [ ] **Step 3: Implement `build_tree`.** Key of a position = first four fields of a FEN. Walk pages in numeric order, moves in list order, keeping `last_by_key: dict[key, move_id]` updated after each ok move; a move's parent = `last_by_key.get(key(before))` looked up BEFORE registering the move itself; `game` = parent's game or its own id. Diagram `first_move` = first move of the same page with `parent is None` whose `before` placement (field 0) equals the diagram `fen` placement.
- [ ] **Step 4: Add `"before": m.get("before")` to the exported move in `page_data`**, only when present.
- [ ] **Step 5: Run** the selfcheck — expect no output and exit 0.
- [ ] **Step 6: Commit** `git add pipeline/export_chessbook.py && git commit -m "Export: game tree (parent, game, first_move) built from positions"`

### Task 2: write the tree into the book

**Files:**
- Modify: `pipeline/make_chessbook_cli.py` (call `build_tree(data)` once, after the diagrams are attached to `data[n]["diagrams"]` and before the page JSON files are written to the zip, near `manifest.json` at about line 1131)

**Interfaces:**
- Consumes: `build_tree` from Task 1.

- [ ] **Step 1: Import and call** `build_tree(data)` at that point.
- [ ] **Step 2: Run on one cached book** (about 2 min): `cd pipeline && .venv/bin/python make_chessbook_cli.py <a PDF that has a work cache, e.g. Strategie/StructuresPions/attaque_minorite_3.pdf under ~/Documents/Echecs/Ebooks/DeFabrice> -o /tmp/claude-1000/s/984967803198/scratchpad/nav.chessbook`. Then count with `python3 -I -c` over the zip's `pages/p*.json`: moves with `parent`, with `game`, number of distinct `game`, diagrams with `first_move`. Expected: every ok move has `game`; distinct games >= 1; no exception. Report the numbers.
- [ ] **Step 3: Run** `cd pipeline && .venv/bin/python make_chessbook_cli.py --selfcheck` (see line 939 for the exact flag) — expect pass.
- [ ] **Step 4: Commit** `git commit -am "Pipeline: write the game tree into the book"`

### Task 3: MoveTree in Dart

**Files:**
- Create: `lib/move_tree.dart`, `test/move_tree_test.dart`

**Interfaces:**
- Produces: `class MoveTree { MoveTree(Iterable<Map<String,dynamic>> moves); bool get hasTree; String? first(String id); String? last(String id); String? previous(String id); List<String> next(String id); List<String> down(String id); String? up(String id); String? firstOfDiagram(Map<String,dynamic> diagram); }`. `moves` are the book's move maps in page order; ids are the move `id`s. `hasTree` is false when no move has a `parent` key at all.
- Rules (from the spec): children of a move = moves whose `parent` is it, in order; `first` follows `parent` to the root; `last` follows the first child until none; `previous` = `parent`; `next` = children list (main first); `down` = siblings after the first child when `id` is the first child of its parent, else empty; `up` = from the nearest ancestor-or-self that is a non-first child, the first child of its parent (the move it replaces), null when none; `firstOfDiagram` = `diagram['first_move']`.

- [ ] **Step 1: Write the tests** with a hand-built list: `a1(parent null) -> a2 -> a3`, `b2` (variation, parent a1), `b3` (parent b2), `c3` (variation of b3's position: parent b2), a second game `g2` (parent null). Assertions: `first('a3')=='a1'`, `first('b3')=='a1'`, `last('a1')=='a3'`, `last('b2')=='b3'`, `previous('a1')==null`, `previous('b2')=='a1'`, `next('a1')==['a2','b2']`, `next('a3')==[]`, `down('a2')==['b2']`, `down('b2')==[]`, `up('b3')=='a2'`, `up('a2')==null`, `up('c3')=='b3'`, `first('g2')=='g2'`, `MoveTree([...no parent keys...]).hasTree==false`.
- [ ] **Step 2: Run** `flutter test test/move_tree_test.dart` — expect failure.
- [ ] **Step 3: Implement** the class with a `Map<String,String?> _parent` and `Map<String,List<String>> _children` filled in one pass.
- [ ] **Step 4: Run** the test — expect all pass.
- [ ] **Step 5: Commit** `git add lib/move_tree.dart test/move_tree_test.dart && git commit -m "Reader: MoveTree (first, last, previous, next, up, down)"`

### Task 4: buttons in the reader

**Files:**
- Modify: `lib/main.dart` (`Book` gets `late final MoveTree tree` and `Map<String,Map<String,dynamic>> moveById`/`int pageOf(String id)` built from all pages in `Book.load`; `_ReaderPageState` gets `_goTo(String id)` and a button row in the board column, around line 800 before `flipBoard`), `lib/l10n/app_{en,fr,es}.arb`

**Interfaces:**
- Consumes: `MoveTree` from Task 3.
- Produces: `_goTo(String id)`: sets `page` (and the page text field) to the move's page, then calls `_pick(move)`.

- [ ] **Step 1: Add the six strings** (keys `navFirst`, `navLast`, `navPrevious`, `navNext`, `navUp`, `navDown`; en: "First move", "Last move of the line", "Previous move", "Next move", "Up one variation level", "Down one variation level"; fr and es translated) and run `flutter gen-l10n`.
- [ ] **Step 2: Add the row** of six `IconButton`s with tooltips (`first_page`, `last_page`, `chevron_left`, `chevron_right`, `arrow_upward`, `arrow_downward`), enabled from `selected`: on a move, from the tree; on a diagram, only "first" via `firstOfDiagram`; all disabled when `!tree.hasTree`.
- [ ] **Step 3: Next and down with several targets** open a `showMenu`/`PopupMenuButton` listing each target's printed move (`raw` with its number as `_pick` builds `moveLabel`; the first entry marked as the main move); one target goes straight there.
- [ ] **Step 4: Add a widget test** in `test/move_nav_test.dart` that builds a tiny book zip in a temp dir (manifest.json + `pages/p1.json` with the Task 3 moves, FENs of the real positions), opens `ReaderPage`, taps move `a2` then "Previous move" and checks the selected id is `a1`. Run `flutter test` — all pass.
- [ ] **Step 5: Run `flutter analyze`** — no new warning. Then look at it: `flutter run -d linux` with the book built in Task 2, check each button by hand, and say what you saw.
- [ ] **Step 6: Commit** `git commit -am "Reader: navigation buttons along the game tree"`

### Task 5: changelog

**Files:**
- Modify: `CHANGELOG.md`

- [ ] **Step 1: Under `## [Unreleased]`** add a `### Reader` item: navigation buttons; books made before need to be made again. Add a `### Conversion` item: the book now carries the game tree.
- [ ] **Step 2: Commit** `git commit -am "Changelog: navigation buttons"`

## Self-review

- Spec coverage: games/tree/format → Tasks 1-2; reader rules, popup, page switch, l10n, old books disabled → Tasks 3-4; non-goals respected (no `replay` change, no shortcuts). Regeneration of the 112 books is Laurent's, after this plan.
- Names consistent: `build_tree`, `MoveTree`, `first_move`, `parent`, `game`, `before` used the same in all tasks.
