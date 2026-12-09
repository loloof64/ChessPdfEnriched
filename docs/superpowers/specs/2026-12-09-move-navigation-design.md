# Move navigation buttons: design

## Intent
Readers of a book want to walk through a game, with its variations, from the board panel instead of clicking moves one by one in the text.
Six buttons: first move, last move, previous, next, up one variation level, down one variation level.

## Goals
- A game = the line of moves that starts from one position (a diagram, or the initial position) and goes on, possibly over several pages.
- Several games on one page; a page that ends a game begun earlier, starts another, then starts a third: each move belongs to exactly one game.
- Variations (nested at any depth) are reachable and left again with the buttons.
- Clicking a diagram and pressing "first" goes to the first move of the game that starts from that diagram.

## Non-goals / anti-goals
- No guessing: a move with no certain parent (illegal move, unknown start) has no navigation. A wrong walk is worse than none (Laurent's "no over-interpretation" rule).
- No change to how `replay` reads moves. No keyboard shortcuts, no autoplay (not asked).
- No navigation for books made before this change: the buttons are disabled; making the book again adds the tree.

## Approaches
- **A (chosen)**: the pipeline writes the tree into the book (`parent`, `game` per move); the reader only follows links.
- B: the reader infers the tree from `fen` and `variation_depth`. Duplicates chess logic in Dart, wrong when a move is omitted. Rejected.
- C: A plus a check in the reader. Complexity without visible gain. Rejected.

## Format (additive, `schema_version` stays 1)
Each OK move gets `parent` (id of the move it follows, or null for the first move of a game) and `game` (id of that first move) and `before` (FEN before the move).
Illegal moves get none. Each diagram whose position starts a game gets `first_move` (id).

## How the tree is built (`export_chessbook.build_tree`, a pure function)
Over all pages, moves in reading order: the parent of a move is the **latest earlier OK move whose resulting position equals the move's `before`**
(first four FEN fields: placement, side, castling, en passant). No such move: the move is the first of a new game.
This needs no change in `replay`, covers pages that continue a game of an earlier page, and gives a variation the same parent as the move it replaces.
A diagram gets `first_move` = the first game-starting move of its page whose `before` has the diagram's piece placement.
Ceiling: a position reached twice by transposition links to the latest occurrence; a diagram FEN corrected by hand in the reader is not re-matched.

## Reader behaviour (`MoveTree`, pure Dart class in `lib/`, unit-tested)
Children of a move = moves whose `parent` is it, in reading order: the first is the main continuation, the others are variations.
- **First**: follow `parent` to the game's first move. From a selected diagram: its `first_move`.
- **Last**: from the current move, follow the first child until none. (End of the line being viewed: main line or the variation it is in.)
- **Previous**: the `parent`; disabled on a game's first move.
- **Next**: no child: disabled; one: go; several: popup (main move first, then the variations, labelled with the move as printed).
- **Down** (my call): enabled when the current move is a main continuation that has variations as siblings; popup of those; goes to the chosen variation's first move.
- **Up** (my call): from inside a variation, goes to the move of the parent line that the variation replaces (the branch point), not to the first move of the parent line.
- Going to a move of another page switches the page. Buttons sit under the board; strings added to the three `.arb` files (en/fr/es).

## Left to the builder
Icons and exact layout; the popup labels; selfchecks for `build_tree` (main line, variation, two games on a page, a game continued on the next page, illegal move) and Dart tests for `MoveTree`.
After the change, the 112-book regeneration runs once with the tree (it was stopped at book 43 for that).
