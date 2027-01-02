# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow the tag (`X.Y.Z`) and `pubspec.yaml`.

To release: move the items of `Unreleased` under a new `## [X.Y.Z] - date` heading, bump `version:` in `pubspec.yaml`,
commit, then push the tag `X.Y.Z`. The release workflow publishes that section's `### Highlights` (the whole section without one) as the release notes and fails if the section is missing.

## [Unreleased]

### Reader

- Each book is reopened on the page it was left at.

### Conversion

- Moves: a `]` read only by the classic OCR is put back before a move number; `si jamais 3.Rd4 dans ce cas Tb6` and `Tg8 est également possible` are not played (rook against rook endings).
- A line of a column the main OCR skipped is no longer lost when it overlaps the line above by a pixel.
- A `)` read twice inside a `[...]` variation no longer ends that variation.
- A move named in a sentence with a wrong number (`par 18.a3 [19.a3?`) is not played.
- A numbered White move the main OCR lost between two Black moves is put back from the classic OCR.
- Moves without number chained in a sentence (`Dd8 ou Dc7 suivi Cxe2 puis Fb5`) are not played.
- A `;` inside a variation also ends the unbracketed alternatives still open in it.
- A sentence the author repeats no longer cuts the first paragraph holding it (the opening of a game was lost).
- `∓]` read as a single `1` before a move number closes the variation.
- A move without number spoken about (`le coup Rb8 suffisait`) is not played.

## [0.3.1] - 2027-01-01

### Highlights

- **The zoom is remembered** from one book to the next and between launches.
- **Fewer illegal and missing moves:** variations, moves cited in sentences, OCR mistakes.
- **Make your books again** to get the move fixes.

### Reader

- Fixed: the zoom level is kept when another book is opened and when the application is closed.

### Conversion

- Moves: a page where the main OCR invented captures (`Rxg4` for `Rf3`) takes the classic OCR text; a move named after `interdisant`, `empêchant` or `évitant` is not played (rook endings with unequal material).
- Moves: moves the OCR wrote twice are read once; a move of the game named in a sentence inside a variation is not played; `(Diagramme)` no longer disturbs the reading (Analyse de parties, Set1 9).
- Moves: a conclusion box across both columns no longer splits the text; a capture of an empty square ends a variation whose `]` was lost; moves cited mid-sentence are not played (Analyse de parties, Set1 8).
- Moves: a move told in prose or cited again mid-sentence no longer replaces the real one; a variation the OCR closed after its first move, a lost `;` before `B)` and a move number after `;` are honoured (Analyse de parties, Set1 7).
- Fixed: the OCR kept the graphics card memory while the diagrams were read, so that some books ran past any time limit.

## [0.3.0] - 2026-12-31

### Highlights

- **Walk through games:** buttons and arrow keys move through a game and its variations.
- **Better move reading:** variations, exercise solutions, games printed with clock times, many OCR errors.
- **Better diagrams:** stretched or misplaced boards, pale diagrams, missed pieces and wrong colours.
- **Make your books again** to get the navigation buttons and these fixes.

### Reader

- Six buttons under the board (first move, previous, next, last move of the line, up and down one variation level) walk a game and its variations; with several choices a menu lists the printed moves. A book made before this version has them disabled: make it again.
- "First move" returns to the starting position, before any move; "previous move" goes back to it too.
- "Up one variation level" returns to the position where the variation was chosen (the move before it, or the start position when the choice is the first move).
- Arrow keys do the same: left = previous move, right = next move, up = back up one variation level, down = enter the variation. With several possible moves the list opens: arrows to choose, Enter to play, Escape to close.

### Conversion

- Moves: a threat told in prose (`sinon Dd5+`), a lone numbered remark in the middle of a game and a jump in the numbering no longer disturb the reading; a letter dropped from a move is taken from the second recognition.
- Moves: games printed with the time spent after each move are read; those numbers, often glued to the moves by the OCR, hid many of them (Top 12 féminin 2025).
- Fixed: the OCR could loop for ever on a first page (graphics card); a book whose PDF changed was still read from the old cache; a sliver of picture crashed the diagram search; a "]" read as "1" hid the rest of a game; "le plan de jouer Fd5" read as a move; a very pale diagram was dropped; the moves cited on a recap page were played from the games that follow.

- The book now carries the game tree (`parent` and `game` on each legal move, `first_move` on diagrams), built from positions.
- Diagrams: boards drawn stretched in width (up to 1.6) are read, also several on one page picture (Capablanca 1 p6); a drawing read as a few pieces is no longer kept as a diagram (Calcul de variantes 1 p1). On a wide picture, a board that fills little of it (a magnifier over a checkered ground) is no diagram.
- Moves: the letter `l` read for `1` (`Tael`), a plan written with dashes (`g3-Fg2-Ff4`, no longer played), `e5!=`, a Black reply without number between two comments, and a `]` wrongly ignored when a `[` is lost (Sacrifice 4 p3, Position critique 9 p10, Zone sensible G4 p6, Zone sensible F5 p8).
- Scanned pages: a move whose word is set a few pixels higher than its line is clickable again (Position critique 12 p6 and p7).
- Diagrams: a board drawn a little stretched in width is cut on its printed frame before reading (Zone sensible F5 p8: three boards read with shifted columns).
- Moves: a numbered move that ends a sentence and is an alternative to the move just played is kept (Position critique 12 p12, `21.Tf6.`).
- Moves: a main-line move named again later (`21.Tf6/ Rh7`) no longer takes the game back to that move (Position critique 12 p13).
- Moves: exercise solutions are read from their diagram (`1..Fb7` with two dots, `les coups 1.d5 ou 1.e3`, a first move also legal from the initial position, a sentence's unclosed parenthesis) (Position critique 12 p5).
- Diagrams: a reading that differs from a position of the book's games only by piece colours takes that position (Capablanca 1 p7, a White rook read as Black).
- A game pasted as a screen capture on a page of text is read: the page is treated as a scanned page (Capablanca 1 p6).
- Scanned pages: a Black reply the main text recognition skips between two White moves is put back from the second one; `+-` is no longer read as a check (Capablanca 1 p4, `exd5 21.Cxd7+-`).
- Zone sensible F5 and G4: garbled evaluations (`+7...`) and cut moves are taken from the second recognition; numbered lists of remarks are not moves; a lost closing bracket no longer keeps the main line inside a variation; exercise solutions in parentheses start from their diagram.
- Lost square brackets and closing parentheses are put back from the second recognition (Maroczy 2 p7, Zone sensible F5 p7); a move whose number contradicts the side to move is read as another choice for the move just played (`16...Cd5 ou 16...Cb6`).
- A second try numbered `1.` under an exercise diagram is played from that diagram (Position critique 9 p3); a bracket opening a block is recovered too (p4).
- Diagrams: a label `A1)` no longer hides the alternative it opens, and the board's orientation and colours are taken from the game when the second model finds a known position (Réti 1).
- Moves: the exercise mark `{#}`, read `(#}` by the text recognition, no longer opens a variation that swallows the following solutions; `.….` is read as `...` and a cut move is taken from the second recognition (Roi au centre p6).
- Diagrams: when the second model is almost certain and differs only on the kind of one or two pieces, it is followed (Zone sensible F5 p1: the knight on e6 read as a pawn on three boards).
- Diagrams: the second model's kind is not followed when it would give a board more pieces of one kind than the starting set (a b7 pawn read as a third bishop, Position critique 5 p5, Top 12 féminin 2025); moves: a move named again is the same whether or not its check sign is printed (`7.Rxg4+-`, Tour contre matériel différencié p8).

## [0.2.3] - 2026-12-09

### Conversion

- Moves: a move cited alone under a diagram (`Coup proposé : 30. Rh2!`) starts from the diagram printed just above it when several diagrams allow it, and is no longer played from the initial position (Position critique 1 p8-p10, Position critique 4 p5, p7, p11).
- Diagrams: the side-to-move dot is only looked for level with the board, not in the title or text line above it (wrong side in Française t1 p6 and t2 p1; 8 more diagrams now get their dot).
- Diagram reader: new fine-tuned weights (release `weights-5`): a hatched diagram whose Black queen on b6 was dropped (Position critique 5 p5) is read right, so its page replays to the end.
- Moves: a short later block (a phrase that recurs) no longer cuts a block unless it ends it (`... des Dames. Rc7` lost its move).
- Diagrams: a board the OCR did not see (inside a page-sized table) is found from the page's ink and read (Position critique 6 p6: 3 illegal moves, now 0; Réseau de mat 2 p3: 6 boards). A diagram a passage starts from is no longer snapped to the position after its first move.
- Moves: a line right under a line the main OCR missed goes on the same paragraph, so a reply without number inside the prose (`hxg6` in Réseau de mat 2 p3) is no longer lost.
- Diagrams: a sure, plausible reading is no longer replaced by a game position that a crop merely happens to read far from it (Calcul de variantes 3 p5), and a board the OCR found is never found twice (its frame sticking out of the OCR's box made a duplicate).
- Diagrams: a board found with the wrong colours (its bottom left corner is a light square: a cell off the real board) is no longer read as is; the finer search takes over, and only looks at boxes with the right colours. On 362 diagrams of known position: 20 wrong -> 9, nothing broken (Tour contre pion p7 and p13, Najdorf 1 p5 and p6, Attaque de la minorité 2 p7, Dame contre pion p8, Est-indienne 4 p6 ...).
- Diagrams: a slightly off-square picture whose board is found weakly is also squeezed to square when that gives a clearly better checkerboard (a 6x6 sub-board was read, Calcul de variantes 4 p2 d3).

## [0.2.2] - 2026-11-22

Books made with an earlier version keep their old readings: make them again to get the fixes.

### Conversion

- Diagrams: a diagram showing one army only (a set-up of one colour) gets the missing king on a free, unattacked back-rank square nearest the e-file.
- Moves: a numbered move that an enclosing line could have played instead of its last move (`[6...d6 ... 7.g3 6...Fb4]`) is a sibling of that line, even when a `]` follows.
- Pages: the blocks of a two-column page are put in column order (the OCR sometimes put the top of the right column before the end of the left one, cutting a line of moves in two).
- Diagram reader: new fine-tuned weights (release `weights-4`, `finetune_real.py`: real diagrams labelled by the games). Hatched boards with white pieces on the first rank are read far better (T4 of Est-Indienne). `fetch_weights.py` downloads them.
- Diagrams: a hatched diagram is also read by the base model with the hatching flattened; an implausible or unsure reading is snapped to the nearest position of the book's games (within 4 squares, and 2 nearer than any other).
- Moves: a move that does not fit a bracket stays in it while a `]` follows; a misread previous move is corrected one edit away when the next numbered move needs it; a dropped disambiguation letter is repaired at the end of a variation; a `)` does not reopen the variation it closes.
- Moves: a footer block holding a numbered move (`27...Cd7`) is text; a figure cut in 4 by dashed lines is not a board.
- Diagram readers: when the OCR model leaves no GPU memory, the small nets move to the CPU instead of failing.
- Side to move: the dot search no longer reaches the next column (its pieces were counted as a second dot).
- Moves: a `;` sibling is no longer taken for a forgotten `]` (`; B) 1...f1C+` stays in its variation); an OCR comma before a `B)` label counts as the `;`; a move the diagram already shows ('Les Noirs viennent de jouer 44...Fe8') is a mention, so a misread of that diagram no longer wins over the exact one.
- Moves: `A)` / `B)` labels of alternatives are not closing parentheses; a sibling after `;` restarts from its own move number;
  a bare move that is an alternative to the previous one (`4.Kd6 Ke6 (...) d3`) is a variation, and the main line resumes after the comment.
- Moves: a new exercise whose first move was also legal before the last move of the previous one (`1.Da3#` then `1.Bd5+`) restarts from its own diagram
  when the other reading dies at once.
- Moves: a page that begins with a variation of the previous page's last move (`[19...Ff6!?] 20.exf5`) starts from the position after that move.
- Moves: a bare Black capture followed by a comment that mentions another move of that number (`dxe4 ... contrairement à 12...e5. [12...0-0? ...]`) is kept;
  `1..Te8` (two dots) is not a move number; a stray `]` goes with the last `]` before it, not with a `)`.
- Diagrams: a board the OCR labels `seal` is read like any other diagram (the first diagram of page 9 of Calcul de variantes 1 was missing).

## [0.2.1] - 2026-11-18

Mostly fixes found by reading more books (diagram orientation, side to move, moves lost or marked illegal). Books made with an earlier version keep their old readings: make them again to get the fixes.

### Reader
- The board next to the page shows its coordinates (a-h, 1-8).

### Pipeline
- Diagrams: the side to move read from the printed dot is now read against the army at the bottom of the diagram (the dot sits at the edge of the side to move); it was inverted for every diagram printed with White at the bottom, and it now wins over a match with a game of the book (which can be a coincidence).
- Moves: a bracketed variation written after the opponent's reply (`13.Rg4! h3 [13.Rg2?? …]`) varies the earlier move it names; a bare promotion written without `=` (`a1D`) is a move.
- Moves: start positions are scored with the variations too (two diagrams often allow the same main line); an unbracketed alternative (`Si 3.Rh6 ...`) is a variation the book may leave for the main line again, also inside a bracket; a move mentioned again right after being played is no error; an omitted move is recovered also when several candidates lead to the same position.
- Diagrams: the orientation is read from the printed coordinates (digits 8..1 and letters a..h read by the classic OCR) when they are there, instead of guessing which army is at the bottom; the guess turned 29 of 42 diagrams of an endgame book (White's king and queen above Black's pawn) upside down.
- Diagrams: the colours of the two kings are checked against the image (black pieces are filled, white ones outlined) when it splits cleanly; the king-colour heuristic no longer overrides a right reading (it swapped the kings of a position where both stand next to the enemy pawns).
- Moves: a bare pawn move after commentary (`…Blanches. g6 16.axb5`) is read as Black's reply when the next White move is legal after it; in the middle of a page the game only restarts from another position when at least 3 moves are legal there.
- Moves: a glued word with a single lowercase letter (`Fe6En échangeant…`) no longer hides the move before it.
- Pages: a block the OCR labelled `figure_title` or `vision_footnote` that holds numbered moves is book text (a column of moves was ignored), and a block with fewer moves than the classic OCR reads in its box takes the classic text.
- Moves: a move the book omits is now recovered before any other start position is tried; before, a page could restart from a wrong diagram position where the next moves happened to be legal, which turned later correct moves red.
- Pages: near-duplicate passages repeated by the OCR with typos (`Poursoit`/`Poursuit`) are removed, so their moves are not read twice. Diagrams: when a page has to start from a diagram, every plausible reading of it (neighbouring crops, both models) is offered and the page's own moves decide (the autocrop can be a cell off).
- GUI: no more `…` character on the buttons and texts (three plain dots).

## [0.2.0] - 2026-11-18

### Interface
- Interface languages: English, French and Spanish in the reader and in the graphical front end. They follow the system language
  (English when it is none of the three); a language menu allows a manual choice (Automatic, English, Français, Español), remembered
  between runs and applied at once. The Spanish texts have not been reviewed by a Spanish speaker yet.

### Pipeline
- Diagrams: the double reading now triggers below 0.99 confidence (was 0.975), except on images with arrows or highlights, where the
  base model invents pieces. Fixes the remaining phantom bishops and queens of the coloured-print book.
- GUI: the overall progress is shown as "step N of M" with the elapsed time, instead of a percentage bar based on guessed step durations.
- Moves: a prose word glued to a move by the OCR (`14.Ce2Opération`) no longer hides the move; a numbered move that is illegal because the
  OCR dropped or changed one letter (`Cf7` for `Cfd7`) is repaired when exactly one legal move fits and the following moves prove it.
- Diagrams: when both models place the same pieces on the same squares and differ only in colours, the fine-tuned reading is kept.
- Moves: a move the book omits (`31...Cc8` without White's 31st) is recovered when exactly one legal move makes the rest of the line legal; a glued word with an elision (`36.hxg6L'ouverture`), a promotion written without `=` (`gxf8D+`), a bare pawn move followed by its own variation (`b4 ( 19...bxa4 … )`) and a `]` closed too early followed by a stray `]` are now read correctly.
- Pages: a line of moves the main OCR gave no block at all (e.g. `31.g4` printed above a diagram) is added from the classic OCR, in reading order,
  so the move is read and clickable. The classic OCR now runs while the pages are read (same total time, results cached).
- Pages: a text block the main OCR cut short (a column reduced to its first sentence) is refilled from the classic OCR text inside its box.
- Diagrams: when both kings are clearly nearer to the pawns of the other colour, their colours are swapped (the readers mix them up on small prints).
- Diagrams: when the GPU is full (the OCR model keeps most of it), the diagram models load on the CPU instead of failing with "CUDA out of memory".

## [0.1.1] - 2026-11-18

### Pipeline
- Diagrams: double reading. When the fine-tuned model is unsure (mean confidence < 0.975) the original fenify model reads too and wins if
  it is more confident and plausible. Fixes books printed in another style (hatched squares were read as queens). Run
  `fetch_weights.py` again to get `fenify-base.pt`; without it nothing changes.
- Moves: text glued by the OCR (`e62.d4`), a dropped `]`, bare Black moves in prose and `e5.h3` no longer break the replay.

## [0.1.0] - 2026-11-17

First release.

### Pipeline (PDF → `.chessbook`)
- OCR of scanned pages (PaddleOCR-VL) or text layer of born-digital PDFs; moves are read in French or English notation
  and replayed with python-chess, so every clickable move is legal (variations, several games per page, ambiguous moves handled).
- Chessboard diagrams are located, cropped and read with a fine-tuned fenify model; orientation and side to move are detected,
  and the crop is checked against the positions of the game.
- Two entry points: graphical (`make_chessbook_gui.py`, remembers folders and language) and command line (`make_chessbook_cli.py`).
- `cuda` and `cpu` install profiles (`setup_venv.sh`); `fetch_weights.py` downloads the diagram weights (SHA-256 checked).

### Reader (Flutter)
- Opens a `.chessbook`: original page with clickable moves and diagrams, or reconstructed text; board with last-move arrow,
  zoom presets, page navigation, board flip, UCI export.
- Diagram editor; corrections are kept across rebuilds (`corrections.json`).

### Known limits
- Figurine notation is not supported.
- The diagram model can still invent a piece (for example under arrows or highlights).
- The `cpu` profile is untested.
