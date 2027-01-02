"""Step 6: parse algebraic moves out of OCR'd text (French C F T D R, or English N B R Q K) and replay them with python-chess.

Mainline from the start position; '[ ... ]' variations branch from the position before the last mainline move.
Prose contains squares too ('pions a4 et b4'): a bare move is only taken when it sits in a run with a move number,
or is a capture / piece move / castling that the board expects (see `plausible_lone`).
Usage: moves.py [--lang fr|en] PAGE.json [...]   (OCR block lists)
"""
import json
import re
import sys

import chess

PIECES = {"fr": "CFTDR", "en": "NBRQK"}  # knight, bishop, rook, queen, king as printed in the book


def _lang(lang):
    """(token regex, translate table to English SAN, piece letters) for a book language."""
    p = PIECES[lang]
    san = rf"(?:0-0-0|0-0|O-O-O|O-O|[{p}]?[a-h]?[1-8]?x?[a-h][1-8](?:=[{p[:4]}]|(?<=[18])[{p[:4]}])?)(?:\+(?!-)|#)?[!?]*"  # ('+-' is the evaluation 'White wins', not a check)
    # a move number is not glued to a square ('e5.h3' is prose); the OCR sometimes drops the spaces ('e62.d4', 'cxd4f69.exf6', 'Ff40-012.0-0'),
    # so a move may be followed directly by a number, another pawn move, a castling or a prose word ('Ce2Opération')
    tok = re.compile(rf"(?P<num>(?<![a-h])\d+(?:\.\.\.|\.\.(?!\.)|\.(?!\.)))|(?P<move>{san})(?!(?!\d+\.|[a-h][1-8]|0-0|O-O|[A-Z]['’]?[a-zé]{{1,}})[A-Za-z0-9.])(?!=[A-Za-z])|(?:(?<=\d\.)|(?<=\d\.\s)|(?<=\.\.\.)|(?<=\.\.\.\s))(?P<cite>{san})(?=\.(?!\S))|(?P<semi>;)|(?P<open>[\[(])|(?P<close>[\])])|(?P<res>1-0|0-1|1/2-1/2)")
    return tok, str.maketrans(p, "NBRQK"), p


def to_san(m: str, table) -> str:
    m = m.replace("0-0-0", "O-O-O").replace("0-0", "O-O")
    head = m.rstrip("!?")
    return head.translate(table) if "O" not in head else head


def plausible_lone(tok: str, pieces: str) -> bool:
    """A bare move with no move number next to it: only believe it if it looks like a move, not a pawn square in prose."""
    return ("x" in tok or tok[0] in pieces or tok.startswith(("0-0", "O-O")) or tok[-1] in "!?"  # 'a6!?': an annotation marks a move
            or "=" in tok or re.search(rf"[18][{pieces[:4]}]", tok) is not None)  # a promotion ('a1D', 'b8=D') is a move too


def _shows(board, tok, black, table):
    """True when `board` already shows the move `tok` played (by Black if `black`): the right piece stands on the destination square."""
    san = to_san(tok, table)
    sq = re.findall(r"[a-h][1-8]", san.split("=")[0])
    if "O" in san or not sq:
        return False
    p = board.piece_at(chess.parse_square(sq[-1]))
    return p is not None and p.color == (not black) and p.symbol().upper() == (san[0] if san[0] in "KQRBN" else "P")


def _legal(board, tok, table):
    try:
        board.parse_san(to_san(tok, table))
        return True
    except ValueError:
        return False


def _leads_to(board, tok, table, placements):
    """Does the move `tok` from `board` give one of `placements` (other than the board itself)?"""
    try:
        b = board.copy()
        b.push_san(to_san(tok, table))
    except ValueError:
        return False
    return b.board_fen() in placements and b.board_fen() != board.board_fen()


def _run_length(board, mv, toks, idx, table, look, skip_prose=False):
    """How many of the moves that follow token idx stay legal in a row after `mv` is played on `board` (at most `look`); the run ends at
    prose unless `skip_prose` (commentary between two moves of the game)."""
    b = board.copy()
    b.push(mv)
    score, depth = 0, 0
    for kind, val, *_ in toks[idx + 1: idx + 1 + (6 if skip_prose else 3) * look]:
        if skip_prose and kind in ("open", "close"):  # a bracket in the commentary or a variation: its content is not the game's next moves
            depth += 1 if kind == "open" else -1
            if depth < 0:
                break
            continue
        if kind != "move" or depth:
            if kind == "num" or (skip_prose and (kind == "prose" or depth)):
                continue
            break
        try:
            b.push(b.parse_san(to_san(val, table)))
            score += 1
        except ValueError:
            break
        if score >= look:
            break
    return score


def _disambiguate(board, san, toks, idx, table, look=4):
    """Pick among the legal moves a piece SAN could mean the one after which the next moves of the same run stay legal
    (ties: the first). Returns None when nothing fits at all."""
    head = san.rstrip("+#")
    cands = []
    for extra in ("abcdefgh12345678"):
        try:
            mv = board.parse_san(head[0] + extra + head[1:])
        except ValueError:
            continue
        if mv not in cands:
            cands.append(mv)
    best, best_score = None, -1
    for mv in cands:
        if (score := _run_length(board, mv, toks, idx, table, look)) > best_score:
            best, best_score = mv, score
    return best


def _edit(a, b):
    """0 equal, 1 one character inserted into `a` (a dropped letter), 2 one character substituted, None: further apart."""
    if a == b:
        return 0
    if len(b) == len(a) + 1:
        return 1 if any(b[:i] + b[i + 1:] == a for i in range(len(b))) else None
    return 2 if len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1 else None


def _repair(board, san, toks, idx, table, look=12):
    """A numbered move that is illegal because the OCR dropped or changed ONE character ('Cf7' for 'Cfd7'): the legal move whose SAN is
    one edit away and after which the next moves stay legal (at least 2, and clearly the best: a missing letter beats a wrong one,
    anything else tied gives up). Returns None when there is no such move."""
    head, found = san.rstrip("+#!?"), []
    cap = re.match(r"([a-h])x([a-h])", head)
    least = 0 if cap and abs(ord(cap[1]) - ord(cap[2])) != 1 else 2  # 'axf3': no pawn does that, so surely misread: nothing needs to follow
    for mv in board.legal_moves:
        if not least and board.piece_type_at(mv.from_square) != chess.PAWN:  # ('axf3' is a pawn's capture, not a piece's)
            continue
        kind = _edit(head, board.san(mv).rstrip("+#"))
        if kind and (score := _run_length(board, mv, toks, idx, table, look, True)) >= (1 if kind == 1 else least):  # (a dropped letter is a stronger sign: the end of a variation leaves one move)
            found.append(((score, kind == 1), mv))
    if not found:
        return None
    top = max(k for k, _ in found)
    best = [mv for k, mv in found if k == top]
    return best[0] if len(best) == 1 else None


def _after_moves(board, toks, idx, table, n=2):
    """FEN of the pieces after the next `n` main-line moves following token idx (prose, numbers and bracketed variations skipped)."""
    b, depth, played = board.copy(), 0, 0
    for kind, val, *_ in toks[idx + 1:]:
        if kind in ("open", "close"):
            depth += 1 if kind == "open" else -1
            if depth < 0:
                break
        elif kind == "move" and not depth:
            try:
                b.push(b.parse_san(to_san(val, table)))
            except ValueError:
                break
            played += 1
            if played >= n:
                break
    return b.board_fen()


def _skipped_move(board, san, toks, idx, number, table, look=12, need=5):
    """The book (or the OCR) skips one move: '30.Tf2 a6 ... 31...Cc8' has no White 31st move. Returns (skipped move, the printed move) when
    exactly one legal move of the side to play makes the printed move and at least `need - 1` of the moves after it legal; otherwise None."""
    n, black = int(number.rstrip(".")), number.endswith("...")
    if not ((black and board.turn == chess.WHITE and n == board.fullmove_number) or (not black and board.turn == chess.BLACK and n == board.fullmove_number + 1)):
        return None
    found = []
    for first in board.legal_moves:
        b = board.copy()
        b.push(first)
        try:
            mv = b.parse_san(san)
        except ValueError:
            continue
        score = 1 + _run_length(b, mv, toks, idx, table, look, True)
        b.push(mv)
        found.append((score, first, mv, _after_moves(b, toks, idx, table)))  # (candidates that reach the same position a move or two later are equivalent)
    if not found:
        return None
    top = max(sc for sc, *_ in found)
    best = [(first, mv, after) for sc, first, mv, after in found if sc == top]
    return (best[0][0], best[0][1]) if top >= need and len({after for *_, after in best}) == 1 else None


def _blank_clock(text, p):
    """Games printed with the time spent after each move ('26...g6 349 27.Ce4 360'): blank those numbers (same length), often glued to the
    move by the OCR ('g6349', 'Th422', '46e6', 'd48Cf6') or to the next move number ('36027...'). Other pages are returned unchanged."""
    move = rf"(?:0-0(?:-0)?|[{p}]?[a-h]?[1-8]?x?[a-h][1-8])[+#!?]*"
    if len(re.findall(rf"\d\.(?:\.\.)?\s?{move}\s\d{{1,4}}(?=\s)", text)) < 4:
        return text
    last = 0

    def blank(m):
        nonlocal last
        if m["n"]:  # a move number
            last = int(m["n"])
            return m[0]
        digits = m["t"]
        keep = ""
        if m.string[m.end():m.end() + 1] == ".":  # '36027...': the move number is the current one or the next
            keep = next((str(n) for n in (last, last + 1) if digits.endswith(str(n))), digits)
            last = int(keep) if keep != digits else last
        return " " * (len(digits) - len(keep)) + keep

    glued = rf"(?<=[a-h][1-8])|(?<=[a-h][1-8][+#])|(?<=0-0)|(?<![\w.+#=/-])"
    return re.sub(rf"(?<![\w-])(?P<n>\d{{1,2}})(?=\.(?:\.\.)?\s?[{p}a-h0])|(?:{glued})(?P<t>\d+)(?:(?![\w-])|(?=[{p}]x?[a-h]|[a-h][1-8x]|0-0))", blank, text)


def tokens(text, lang="fr"):
    """[(kind, value, start, end)] in order; prose between tokens is recorded as ('prose', '')."""
    out, pos, parens = [], 0, 0
    tok, _, p = _lang(lang)
    text = _blank_clock(text, p)
    text = re.sub(rf"\b((?:(?<=\d\.)|(?!(?:Tel|Del)\b))[{p}][a-h]?x?[a-h])l(?![A-Za-zà-ÿ])", r"\g<1>1", text)  # the OCR reads the digit 1 as the letter l ('Tael'); same length
    text = text.replace(".….", "...")  # '1.….Cf6': the classic OCR's writing of '1...Cf6'; same length
    text = re.sub(r"(?<=[=+\-‡±∓])1(?=\d\d\s*\.)", "]", text)  # 'bxc6=130.Rd7' for 'bxc6= ] 30...Rd7': the OCR reads the ']' as a 1; same length
    text = re.sub(r"(?<=[a-h][1-8])1(?=[1-9]\d\s*\.(?!\d))", "]", text)  # 'Ce5114.Cc2' for 'Ce5∓] 14.Cc2': sign and ']' read as one 1; same length
    text = re.sub(r"(?<=[a-h][1-8]|-0)FM\b", "  ", text)  # 'cxd4FM: ...': the coach's initials glued to the move; same length
    text = re.sub(r"0\s?-\s?0\s?-(?=\s*(?:0-1|1-0))", lambda m: " " * len(m[0]), text)  # '0- 0- 0-1': debris before the result, not a castle; same length
    text = re.sub(r"(?<=[a-h][1-8])1(?=\?)", "!", text)  # 'Tc11?' for 'Tc1!?': no rank 11; same length
    # the '(#)' / '{#}' mark of an exercise, its brackets often mixed up by the OCR ('(#}'): no parenthesis opens there; same length
    text = re.sub(r"[({]\s*#\s*[)}]", lambda m: " " * len(m[0]), text)
    text = re.sub(r"\(\s*[Dd]iagramme\s*\)", lambda m: " " * len(m[0]), text)  # '(Diagramme)' in place of a picture: no parenthesis either
    # moves chained with dashes are a plan told in a sentence ('par g3-Fg2-Ff4'), not moves played
    plan = [m.span() for m in re.finditer(rf"(?<![0-9a-zA-Z-])[{p}]?[a-h][1-8](?:-[{p}]?[a-h][1-8])+", text)]
    # a numbered list of remarks ('1. Cd4 possible pour les Noirs' / '2. Cc3 mal placé'): two items in a row, a move then a plain word
    item = rf"[{p}]?[a-h][1-8](?= [a-zà-ÿ]{{3,}})"
    plan += [s.span(g) for s in re.finditer(rf"(?<![0-9.])(1\. {item})[^0-9]{{0,80}}?\s(2\. {item})", text) for g in (1, 2)]
    # a lone '1. Cg5 qui vise h7 / Fc4 qui cloue ...' in the middle of a game (moves numbered 2 and more before it): a remark, not the first move
    plan += [m.span(0) for m in re.finditer(rf"(?<![0-9.])1\. {item}", text) if re.search(r"\b(?:[2-9]|[1-9]\d)\.{1,3}[A-Za-z]", text[:m.start()])]
    plan += [m.span(1) for m in re.finditer(rf"\b(?:(?:de|pour) jouer (?:enfin )?|sinon )([{p}]?x?[a-h][1-8])", text)]  # 'le plan de jouer Fd5', 'sinon Dd5+' (a threat): an idea, not a move
    plan += [m.span(1) for m in re.finditer(rf"\b(?:interdisant|empêchant|évitant) ([{p}]x?[a-h][1-8])", text)]  # 'en interdisant Td1': prevented, not played
    # 'si jamais 3.Rd4 dans ce cas Tb6': a supposition told in a sentence; 'Tg8 est également possible': a move named, not played
    plan += [m.span(g) for m in re.finditer(rf"\bsi\s+jamais\s+\d+\.+\s*([{p}]x?[a-h][1-8])\s+dans\s+ce\s+cas\s+([{p}]x?[a-h][1-8])", text) for g in (1, 2)]
    plan += [m.span(1) for m in re.finditer(rf"([{p}]x?[a-h][1-8]) est (?:également|aussi) possible", text)]
    cited = r"\d{1,2}\.(?:\.\.)?\s?[^\s,;()\[\]]{2,8}"  # '(15...Cxcd7, 24.Tg2, 27.Rf2)': earlier moves listed with commas, never a variation
    plan += [m.span() for m in re.finditer(rf"\(\s*{cited}(?:\s*,\s*{cited})+\s*\)", text)]
    # 'Voir commentaires 12.h3 et sous variante 12...Fd7': pointers to another part of the page, not moves
    plan += [m.span(1) for m in re.finditer(rf"\b(?:[Vv]oir (?:les )?commentaires?(?: sous[- ]variante)?|sous[- ]variante) (\d{{1,2}}\.(?:\.\.)?\s?[{p}]?x?[a-h][1-8])", text)]
    # 'Dd8 ou Dc7 suivi Cxe2 puis Fb5': moves without number chained by words are ideas weighed in a sentence, not moves played
    bare = rf"[{p}][a-h]?x?[a-h][1-8]\+?(?![A-Za-z0-9])"
    plan += [m.span() for m in re.finditer(rf"(?<![0-9A-Za-z.\-])(?<!\d\. ){bare}(?:\s+(?:ou(?: m[eê]me)?|suivie?(?: de)?|puis)\s+{bare})+", text)]
    # 'Dommage le coup Rb8 suffisait pour égaliser': a move without number spoken about, not played
    plan += [m.span(1) for m in re.finditer(rf"\b[Ll]e coup ({bare})(?=\s+[a-zà-ÿ])", text)]
    for m in tok.finditer(text):
        if m.lastgroup in ("move", "num", "cite") and any(a <= m.start() < b for a, b in plan):
            continue
        if m.group() == "(":
            parens += 1
        elif m.group() == ")":
            if parens:
                parens -= 1
            elif label := re.search(r"(?:^|[^\w.])([A-Za-z][1-9]?)$", text[max(0, m.start() - 3):m.start()]):
                before = text[:m.start() - len(label[1])].rstrip()
                if before.endswith(",") or (before.endswith(".") and label[1][0] in "BCDEFGH"):  # (the ';' before a later label may be lost)
                    out.append(("semi", ";", m.start(), m.end()))  # '57.Ff1=, B) 56.Ff2': the OCR read the ';' between two alternatives as a comma
                continue  # 'A)' / 'A1)': the label of an alternative (no parenthesis open), not a closing parenthesis
        if text[pos:m.start()].strip(" \n\t,;:.()"):
            out.append(("prose", "", pos, m.start()))
        kind = m.lastgroup
        val = m.group(kind)
        if kind == "num" and val.endswith("..") and not val.endswith("..."):
            if not re.search(r"(?:\[|\b[Ss]i)\s*$", text[:m.start()]):
                continue  # in mid-sentence it is a mention ('car 4..Cxe4 ne marche pas')
            val += "."  # 'Si 1..Fb7', '[33..Txe4': Black's move printed with two dots
        out.append((kind, val, m.start(), m.end()))
        pos = m.end()
    opened = []
    for i, t in enumerate(out):
        if t[1] == "(":
            opened.append(i)
        elif t[1] == ")" and opened:
            opened.pop()
    # a '(' never closed that opens a sentence ('(Question sur la théorie ...') is no variation: left in, the whole rest of the page would be one
    unclosed = {i for i in opened if i + 1 < len(out) and out[i + 1][0] == "prose" and out[i + 1][3] - out[i + 1][2] >= 30}
    # a ')' that meets an open '[' whose own ']' still comes is a parenthesis too many ('(15.Ce5 Cb6!?) Pour ... minorité. ) 15...cxd4 ...]',
    # printed once, read twice by the OCR): left in, it would end the bracketed variation there
    opened = []
    for i, t in enumerate(out):
        if t[0] == "open":
            opened.append(t[1])
        elif t[1] == ")" and opened[-1:] == ["["] and next((u[1] for u in out[i + 1:] if u[1] in ("[", "]")), None) == "]":
            unclosed.add(i)
        elif t[0] == "close" and opened:
            opened.pop()
    return [t for i, t in enumerate(out) if i not in unclosed]


def _close_ahead(toks, idx):
    """True when a ']' later on closes the bracket that is open at idx: the variation goes on (a move that does not fit it is its own alternative, not the
    main line coming back after a dropped ']')."""
    depth = 0
    for t in toks[idx + 1:]:
        if t[0] == "open":
            depth += 1
        elif t[0] == "close":
            if depth == 0:
                return True
            depth -= 1
    return False


def _stray_close(toks, reach=60):
    """Index of the ']' the OCR/book put too early: a closing bracket with nothing open (a stray ']') means the last variation of the same kind
    that closed just before it (at most `reach` tokens away) goes on up to there. None when there is no stray bracket."""
    depth, last_top = 0, {}
    for k, (kind, val, *_) in enumerate(toks):
        if kind == "open":
            depth += 1
        elif kind == "close":
            if depth == 0:
                c = last_top.get(val)
                if c is None or (k - c > reach and not any(t[0] == "open" for t in toks[max(0, c - 3):c])):  # a variation of one move
                    return None  # ('[7.dxc5!?]' closed by the OCR before a diagram) may go on for the whole page
                # ... unless the numbers go back right after that ']' ('12.Dd4+ ...] 11.Dd2'): there the variation really ended, and the stray
                # bracket is one whose '[' the OCR lost
                number = lambda t: int(t[1].rstrip("."))
                after = next((t for t in toks[c + 1:] if t[0] != "prose"), None)
                inner = next((t for t in reversed(toks[:c]) if t[0] == "num"), None)
                return None if after and inner and after[0] == "num" and number(after) < number(inner) else c
            depth -= 1
            if depth == 0:
                last_top[val] = k
    return None


def _recall(toks, idx, board, moves, table):
    """For a move at idx that was played earlier: the position the line goes on from when it is only named again, else None. That is when Black's bare
    move right after it is legal in the position announced by the next White number outside brackets ('22.exf6 ... 21.Tf6/ Rh7 [22...e5] 23.Dh4'):
    the current one, or the one before the Black move of that number (a proposal of the commentary may have been played in between)."""
    reply = next((t for t in toks[idx + 1:idx + 3] if t[0] != "prose"), None)
    if not reply or reply[0] != "move":
        return None
    depth, after = 0, None
    for kind, val, _, _ in toks[idx + 1:]:
        depth += (kind == "open") - (kind == "close")
        if depth < 0:
            break
        if depth == 0 and kind == "num":
            after = val
            break
    if not after or after.endswith("..."):
        return None
    n = int(after.rstrip(".")) - 1
    played = next((chess.Board(m["before"]) for m in reversed(moves) if m["ok"] and m.get("before") and m["ply"] == 2 * n), None)
    return next((b.copy() for b in (board, played) if b and b.turn == chess.BLACK and b.fullmove_number == n and _legal(b, reply[1], table)), None)


def replay(text, start=None, lang="fr", anchors=(), own=0, toks=None, prev=None, near=None, mains=None):
    """[{san, fen, ok, depth, ply, raw}] ; mainline + variations. Stops a line at its first illegal move.
    `anchors`: piece placements of diagrams. A move number that does not follow the board (or follows a dead line) may restart
    the game from one of them (the first `own` are the page's own diagrams, preferred on ties; side to move and move number come from the printed number) when that makes the next moves legal.
    `prev`: the position before `start` (a page that begins with a variation of the previous page's last move needs it).
    `near(offset)`: indices into `anchors` of the diagram printed just above the text at that offset (the page layout), or None.
    `mains`: the anchors that are the main reading of a diagram (the others are readings of a crop a cell off): when a main reading is a candidate
    start, another reading beats it only by 2 moves (Position critique 8 p8: a crop a cell off showed 13...e6 already played and won by one move)."""
    if toks is None:
        toks = tokens(text, lang)
        if (c := _stray_close(toks)) is not None:  # the variation before the stray ']' probably goes on: keep that reading when it is better
            alt = replay(text, start, lang, anchors, own, toks[:c] + [("prose", "", toks[c][2], toks[c][3])] + toks[c + 1:], prev, near, mains)
            plain = replay(text, start, lang, anchors, own, toks, prev, near, mains)
            bad = lambda ms: sum(not m["ok"] for m in ms)
            return alt if (bad(alt), -len(alt)) < (bad(plain), -len(plain)) else plain
    _, table, pieces = _lang(lang)
    board, before_last = chess.Board(start) if start else chess.Board(), chess.Board(prev) if prev else None
    start_none = not start
    initial = start in (None, chess.STARTING_FEN)  # (the caller gives the initial position to any page numbered from 1: no known position)
    stack, moves = [], []
    # runs of tokens without prose between them: a run is trusted if it holds a move number
    i = 0
    run_ok = {}
    while i < len(toks):
        if toks[i][0] == "prose":
            i += 1; continue
        j = i
        while j < len(toks) and toks[j][0] != "prose":
            j += 1
        seen = False
        for k in range(i, j):  # a bare move BEFORE the run's first number is prose ('la case c4! 1...b5!'), not a numbered move
            seen = seen or toks[k][0] == "num"
            run_ok[k] = seen
        i = j
    dead = False
    implicit = set()  # indices of the `stack` entries that are variations never opened by a bracket ('Si 3.Rh6 ...'): they do not hide a new game
    bare_alt = None  # index of the last move taken as an implicit alternative to the move before it
    closed = None  # (board of the variation just closed, index of its ']'): the OCR sometimes closes a variation too early
    def future(b, idx):
        """Evidence that the game goes on from board b at token idx: the legal moves of the next tokens up to the first illegal one of the main
        line, variations included (a variation often tells two candidate start positions apart: the main line alone is the same for both)."""
        score = 0
        ahead, depth, last = toks[idx:idx + 80], 0, None
        for k, (kind, val, *_) in enumerate(ahead):  # the main line's numbers jump far ahead ('19...Dxg5' then '28.De2'): another exercise starts there
            depth += (kind == "open") - (kind == "close" and depth > 0)
            if kind == "num" and depth == 0 and int(val.rstrip(".")) < 150:  # a longer number is OCR noise ('36027...': move number glued to a page number)
                n = int(val.rstrip("."))
                if last is not None and n > last + 3:
                    ahead = ahead[:k]
                    break
                last = n
        for m in replay("", b.fen(), lang, toks=ahead):
            if m["ok"]:
                score += 1
            elif m["depth"] == 0:
                break  # the end of this game: what follows (another position's solution) says nothing about this start
            else:
                score -= 1  # an illegal move inside a variation weighs against this start but does not end the count
        return score

    skip_move = None  # index of a mentioned move the diagram already shows: not played
    comment = False  # the '(' after an implicit alternative opened a comment: the book's main line goes on after it
    for idx, (kind, val, start, end) in enumerate(toks):
        if idx == skip_move:
            continue
        if kind == "num" and idx + 1 < len(toks) and toks[idx + 1][0] == "move":
            ply = 2 * int(val.rstrip(".")) - (not val.endswith("..."))
            same = next((m for m in reversed(moves) if m["ok"] and m["depth"] == len(stack) and m["ply"] == ply and m["raw"].rstrip("!?+#") == toks[idx + 1][1].rstrip("!?+#")), None)
            if same and ply < 2 * board.fullmove_number - (board.turn == chess.WHITE) - 1 and (back := _recall(toks, idx + 1, board, moves, table)):
                board, before_last, dead, skip_move = back, None, False, idx + 1  # a move of this line named again: not replayed, no return to a diagram
                moves.append({**same, "raw": toks[idx + 1][1], "span": [start, toks[idx + 1][3]]})  # (still clickable)
                continue
            if (same and ply < 2 * board.fullmove_number - (board.turn == chess.WHITE) - 1 and re.search(r"[a-zà-ÿ]\s+$", text[:start])
                    and re.match(r"\s+[a-zà-ÿ]{2,}\b", text[toks[idx + 1][3]:])):  # 'qui justifie 7.dxc5 et ...': cited in a sentence
                skip_move = idx + 1
                moves.append({**same, "raw": toks[idx + 1][1], "span": [start, toks[idx + 1][3]]})
                continue
            # 'exacerbé par 8...b6 Dxd5': a move of an enclosing line named in a sentence, the bare reply after it belongs to the current line
            if (ply < 2 * board.fullmove_number - (board.turn == chess.WHITE) - 1 and re.search(r"[a-zà-ÿ]\s+$", text[:start])
                    and toks[idx + 2:idx + 3] and toks[idx + 2][0] == "move" and _legal(board, toks[idx + 2][1], table)):
                cited = next((m for m in reversed(moves) if m["ok"] and m["ply"] == ply and m["raw"].rstrip("!?+#") == toks[idx + 1][1].rstrip("!?+#")), None)
                if cited:
                    skip_move = idx + 1
                    moves.append({**cited, "raw": toks[idx + 1][1], "span": [start, toks[idx + 1][3]]})
                    continue
        if (kind == "num" and idx + 1 < len(toks) and toks[idx + 1][0] == "move" and moves and int(val.rstrip(".")) < board.fullmove_number
                and re.search(r"[a-zà-ÿ]\s+$", text[:start]) and re.match(r"\s+(?:et|ou)\s+[a-zà-ÿ]", text[toks[idx + 1][3]:])):
            skip_move = idx + 1  # 'les variantes liées à 10.Dxd8 et de ...': an earlier move cited in a sentence, the line stays where it is
            continue
        if (kind == "num" and moves and int(val.rstrip(".")) < board.fullmove_number and re.search(r"[a-zà-ÿ]\s+$", text[:start])
                and [t[0] for t in toks[idx + 1:idx + 5]] == ["move", "open", "num", "move"]
                and int(toks[idx + 3][1].rstrip(".")) == int(val.rstrip(".")) + 1
                and toks[idx + 1][1].rstrip("!?+# ") == toks[idx + 4][1].rstrip("!?+# ")):
            skip_move = idx + 1  # 'par 18.a3!? [19.a3? ...]': named in the sentence with a wrong number, the bracket gives the move itself
            continue
        implicit = {i for i in implicit if i < len(stack)}  # entries only leave the stack from the top
        if kind == "open" and bare_alt == idx - 1 and idx + 1 < len(toks) and toks[idx + 1][0] != "num":
            comment = True
        if kind == "num" and stack and len(stack) - 1 in implicit and idx + 1 < len(toks) and toks[idx + 1][0] == "move":
            # inside an unbracketed alternative: a numbered move that the MAIN line expects and allows brings the book back to it
            ob, obl, od = stack[-1]
            if (ob.fullmove_number, ob.turn == chess.BLACK) == (int(val.rstrip(".")), val.endswith("...")) and _legal(ob, toks[idx + 1][1], table):
                # (when the alternative line accepts that number too, the one the text goes on in better wins; a tie goes back to the main line)
                alt_ok = (board.fullmove_number, board.turn == chess.BLACK) == (int(val.rstrip(".")), val.endswith("...")) and _legal(board, toks[idx + 1][1], table)
                if not alt_ok or future(ob, idx) >= future(board, idx):
                    board, before_last, dead = ob.copy(), obl, od
                    stack.pop()
        if anchors and kind == "num" and ((initial and not moves) or all(i in implicit for i in range(len(stack)))) and idx + 1 < len(toks) and toks[idx + 1][0] == "move":
            n, black = int(val.rstrip(".")), val.endswith("...")
            mismatch = dead or (board.fullmove_number, board.turn == chess.BLACK) != (n, black) or not _legal(board, toks[idx + 1][1], table)
            # a move the book omits explains a mismatch of one ply (recovered when the move is read): no other start position is needed
            alt_of_last = (before_last is not None and not dead and (before_last.fullmove_number, before_last.turn == chess.BLACK) == (n, black)
                           and _legal(before_last, toks[idx + 1][1], table) and not (moves and moves[-1]["raw"].rstrip("!?+#") == toks[idx + 1][1].rstrip("!?+#")))  # 'Si 3.Rh6': an alternative to the move just played
            # (an alternative to the last move is only the better reading when the line goes on from there: a new exercise often starts with a
            # move that was also legal before the last one ('1.Da3#' then, in the next exercise, '1.Fd5+'); a diagram that replays far more wins)
            first_move = initial and not moves  # 'the move 1.g4!!' under an exercise diagram: legal from the initial position too, a diagram that goes further wins
            if (mismatch or first_move) and (alt_of_last or dead or val == "1." or not _skipped_move(board, to_san(toks[idx + 1][1], table), toks, idx + 1, val, table)):
                cur = future(before_last, idx) if alt_of_last else 0 if dead else future(board, idx)
                if start_none and board.ply() == 0 and (n, black) != (1, False):
                    cur = 0  # no start position was found: the initial position is only a default, not the game the number belongs to
                found, found_idx = [], []  # (score, board, mention) of every candidate start that beats the current board, and its anchor index
                starts = ([chess.STARTING_BOARD_FEN] if n == 1 and not black else [])
                for ai, fen in enumerate(starts + list(anchors)):
                    cand = chess.Board(fen + (" b" if black else " w") + f" KQkq - 0 {n}")
                    cand.clean_castling_rights()
                    score = future(cand, idx)
                    if score > 0 and ai >= len(starts) and ai - len(starts) < own and _leads_to(cand, toks[idx + 1][1], table, anchors[:own]):
                        score += 2  # the move leads exactly to another diagram of the page: proof enough for a one-move restart
                    if score > cur:
                        found.append((score, cand, None)); found_idx.append(ai - len(starts))
                    # the diagram may already show the move ('Les Noirs viennent de jouer 44...Fe8'): the text then goes on after it
                    after = chess.Board(fen + (" w" if black else " b") + f" KQkq - 0 {n + black}")
                    after.clean_castling_rights()
                    if idx + 2 < len(toks) and _shows(after, toks[idx + 1][1], black, table) and (score := future(after, idx + 2) + 1) > cur:
                        found.append((score, after, idx + 1)); found_idx.append(ai - len(starts))
                if mains is not None and any(i >= 0 and anchors[i] in mains for i in found_idx):
                    top_main = max(f[0] for f, i in zip(found, found_idx) if i >= 0 and anchors[i] in mains)
                    keep = [k for k, i in enumerate(found_idx) if i < 0 or anchors[i] in mains or found[k][0] >= top_main + 2]
                    found, found_idx = [found[k] for k in keep], [found_idx[k] for k in keep]
                if found:
                    # (only for a number that does not follow the board: in a game, an OCR misread under a diagram must not take the game back there)
                    jump = (board.fullmove_number, board.turn == chess.BLACK) != (n, black)
                    above = (near(toks[idx][2]) or set()) & set(range(own)) if near and jump else set()
                    top = max(f[0] for f in found)
                    best, mention = next((f[1], f[2]) for f in found if f[0] == top)
                    # a single legal move proves little (many diagrams allow it): believe it only when exactly one diagram does
                    tops = [i for i, f in enumerate(found) if f[0] == top]
                    played = any(m["ok"] and m["depth"] == 0 for m in moves)  # in the middle of a page the game is not abandoned for a position that
                    # a number one move of the other side ahead of a line being played ('13...e6!? Suivi de 14...d5!?': White's 14th left out) is no new
                    # start: going back to a diagram for a move or two would show it without the moves just played (Position critique 8 p8)
                    skip_one = played and not dead and ((black and board.turn == chess.WHITE and n == board.fullmove_number)
                                                        or (not black and board.turn == chess.BLACK and n == board.fullmove_number + 1))
                    if alt_of_last and (cur > 2 or top < cur + 3):
                        pass  # the alternative to the last move stays when it goes on legally ('Si 3.Rh6 ...'): it is dropped only when it dies at once
                    elif skip_one and top < 3:
                        pass
                    elif (top >= (3 if played else 2) or (not played and (len(tops) == 1 or sum(found_idx[i] < own for i in tops) == 1))  # allows 1-2 moves
                          or above & {found_idx[i] for i in tops}):  # ... or the move is printed right under one of the diagrams that allow it
                        if top < 2 and len(tops) > 1:
                            best, mention = next(found[i][1:] for i in tops if (found_idx[i] in above if above else found_idx[i] < own))
                        board, before_last, dead, stack, implicit, skip_move = best, None, False, [], set(), mention
        if kind == "num" and dead and idx + 1 < len(toks) and toks[idx + 1][0] == "move":
            # after an illegal move (often an alternative given in prose without brackets: 'Si 24.Fxd5 ...') resume at the next move
            # number that is exactly the one the board expects and whose move is legal
            n, black = int(val.rstrip(".")), val.endswith("...")
            if n == board.fullmove_number and black == (board.turn == chess.BLACK) and _legal(board, toks[idx + 1][1], table):
                dead = False
        if kind == "num" and val == "1." and all(i in implicit for i in range(len(stack))) and board.ply() > 0 and idx + 1 < len(toks) and toks[idx + 1][0] == "move" \
                and not (before_last is not None and before_last.fen() != chess.STARTING_FEN and before_last.fullmove_number == 1
                         and before_last.turn == chess.WHITE and future(before_last, idx) >= 3):  # ('1.d5', '1.a3 exd4 2.cxd4': another try from that diagram)
            board, before_last, dead, stack, implicit = chess.Board(), None, False, [], set()  # "1." after moves have been played: a new game starts here
            # ... unless it is a lone move of a sentence ('les coups 1.d5 ou 1.e3') on a page that started from a diagram numbered 1: that position again
            first = next((chess.Board(m["before"]) for m in moves if m["ok"] and m["ply"] == 1 and m["before"] != chess.STARTING_FEN), None)
            if first and (idx + 2 >= len(toks) or toks[idx + 2][0] == "prose") and _legal(first, toks[idx + 1][1], table):
                board = first
        elif kind == "open" and not (bare_alt == idx - 1 and idx + 1 < len(toks) and toks[idx + 1][0] != "num"):  # (see the implicit alternative)
            stack.append((board, before_last, dead)); board = (before_last or board).copy(); dead = False; branch = board.copy()
        elif kind == "semi" and stack:  # sibling variation: restart from the same branch point
            while len(stack) > 1 and len(stack) - 1 in implicit:  # the ';' ends the unbracketed alternatives still open inside the bracket
                stack.pop()
            board = stack[-1][1].copy() if stack[-1][1] else board; dead = False
        elif kind == "close" and stack:
            closed = (board.copy(), idx)
            while len(stack) > 1 and len(stack) - 1 in implicit:  # the bracket ends the unbracketed alternatives still open inside it
                stack.pop()
            board, before_last, dead = stack.pop()
        elif kind == "cite" and toks[idx - 1][0] == "num" and before_last is not None and moves and moves[-1]["raw"].rstrip("!?+#") != val.rstrip("!?+#"):
            # only taken as an alternative to the move just played, and the line stays where it is: a mention of anything else must not move the game
            n, black = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
            if (before_last.fullmove_number, before_last.turn == chess.BLACK) == (n, black) and _legal(before_last, val, table):
                after = before_last.copy()
                mv = after.parse_san(to_san(val, table))
                san = after.san(mv); after.push(mv)
                moves.append({"raw": val, "san": san, "fen": after.fen(), "ok": True, "depth": len(stack) + (len(stack) - 1 not in implicit), "ply": after.ply(), "span": [toks[idx - 1][2], end], "uci": mv.uci(), "before": before_last.fen()})
        elif kind == "move":
            if comment and toks[idx - 1][0] == "prose" and stack and len(stack) - 1 in implicit and _legal(stack[-1][0], val, table):
                board, before_last, dead = stack.pop()  # the first move after the comment, legal in the main line too: back to the main line
            if toks[idx - 1][0] != "open":
                comment = False
            # a move number glued to the move ('23...Fxd5') is part of what the book prints in bold: include it in the span
            if idx > 0 and toks[idx - 1][0] == "num" and toks[idx - 1][3] == start:
                start = toks[idx - 1][2]
            # a bare move (no number in its run) is only a Black reply printed without its number ('13.b4 ... Ce4'): White's moves always carry
            # theirs, so a bare White-looking move is prose ('répliquer à Db3 par Db6')
            # a bare pawn move is believed when a variation of that very Black move follows it, maybe after a comment:
            # 'b4 ( 19...bxa4 ... )', 'd6 Les Noirs n'ont pas trouvé mieux. [3...Db4 ...]'
            o = idx + 1 + (idx + 1 < len(toks) and toks[idx + 1][0] == "prose")
            alt = (board.turn == chess.BLACK and o + 1 < len(toks) and toks[o][0] == "open" and toks[o + 1][0] == "num"
                   and toks[o + 1][1].endswith("...") and int(toks[o + 1][1].rstrip(".")) == board.fullmove_number)
            # ... or when it is a legal Black reply directly followed by the number of the next White move, and the line goes on legally after it:
            # 'Avec une initiative blanche. g6 16.axb5'
            if not alt and board.turn == chess.BLACK and idx + 2 < len(toks) and toks[idx + 1][0] == "num" and toks[idx + 2][0] == "move":
                n_, blk_ = int(toks[idx + 1][1].rstrip(".")), toks[idx + 1][1].endswith("...")
                if not blk_ and n_ == board.fullmove_number + 1:
                    try:
                        alt = _run_length(board, board.parse_san(to_san(val, table)), toks, idx, table, 2) >= 1  # the White move after it must be legal
                    except ValueError:
                        pass
            # ... or when it opens a sentence after a comment ('... à la situation. f5 Un coup actif. 15.De3'): Black's move is the only one
            # missing before the next White move
            opens = False
            if (not alt and board.turn == chess.BLACK and re.search(r"[.!?]\s*$", text[:start]) and re.match(r"\s+[A-ZÀ-Ý]", text[end:])
                    and _legal(board, val, table)):
                nxt = next(((t, u) for t, u in zip(toks[idx + 1:], toks[idx + 2:]) if t[0] not in ("prose", "move", "cite") and t[1] != f"{board.fullmove_number}..."), None)  # (squares and moves mentioned in the comment do not count, '15...De7' included)
                if nxt and nxt[0][0] == "num" and nxt[0][1] == f"{board.fullmove_number + 1}.":
                    after = board.copy()
                    after.push_san(to_san(val, table))
                    alt = opens = _legal(after, nxt[1][1], table)
            if dead or not (run_ok.get(idx) or (plausible_lone(val, pieces) and board.turn == chess.BLACK) or alt):
                continue
            if board.turn == chess.BLACK and idx > 0 and toks[idx - 1][0] == "prose" and toks[idx + 1:idx + 2] and toks[idx + 1][0] != "num":
                # 'Il décourage ainsi Ch5, ... Dxc5 8.Fe2': Black's reply is the move printed right before the next White number
                k = next((k for k in range(idx + 1, len(toks) - 1) if toks[k][0] not in ("prose", "move") or toks[k + 1][0] == "num"), None)
                if k and toks[k][0] == "move" and toks[k + 1][1] == f"{board.fullmove_number + 1}." and _legal(board, toks[k][1], table):
                    continue
            if stack and idx > 0 and toks[idx - 1][0] == "num":
                # '20...Dxf3? 21.Txh5 ) 11...Cd4' with the final ']' lost: the number says Black at move 11, the line is at White's 21st, and
                # an enclosing line is exactly there: that line goes on (even when the move would be legal here for the other side)
                n, black = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                # (the same with White's number, when no later bracket ever closes this one)
                if (black != (board.turn == chess.BLACK) or not _close_ahead(toks, idx)) and n < board.fullmove_number and _legal(board, val, table):
                    for lvl in range(len(stack) - 1, -1, -1):
                        ob, obl, od = stack[lvl]
                        if (ob.fullmove_number, ob.turn == chess.BLACK) == (n, black) and _legal(ob, val, table):
                            board, before_last, dead = ob.copy(), obl, od
                            del stack[lvl:]
                            break
            mv = None
            try:
                mv = board.parse_san(to_san(val, table))
            except chess.AmbiguousMoveError:  # two pieces can go there and the book does not say which ('26.Td2')
                mv = _disambiguate(board, to_san(val, table), toks, idx, table)
            except ValueError:
                pass
            if mv is not None and not dead and before_last is not None and idx > 0 and toks[idx - 1][0] == "num":
                # '16...Cd5' after 16...Cxe5: legal for White too, but the number says it is another Black move at 16 (read so below)
                n_, blk_ = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                if (blk_ != (board.turn == chess.BLACK) and (before_last.fullmove_number, before_last.turn == chess.BLACK) == (n_, blk_)
                        and _legal(before_last, val, table)):
                    mv = None
            if mv is None and closed is not None and toks[closed[1]][1] == "]" and all(toks[k][0] in ("move", "num") for k in range(closed[1] + 1, idx)):
                # a move right after a ']' (not a ')': that one closes a comment) that is illegal here but legal in the variation just closed: the OCR put the ']' too early
                try:
                    mv = closed[0].parse_san(to_san(val, table))
                    stack.append((board, before_last, dead))
                    board, dead = closed[0], False
                except ValueError:
                    pass
            empty = mv is not None and "x" in val and not board.is_capture(mv)  # ('11.Fxf6' with nothing on f6: parse_san lets the 'x' pass)
            if (mv is None or empty) and stack and idx > 0 and toks[idx - 1][0] == "num" and "semi" not in (toks[idx - 2][0], toks[max(idx - 3, 0)][0]) and not _close_ahead(toks, idx):
                # a numbered move that is illegal in the variation but is exactly what an enclosing line expects: the OCR dropped a ']'
                n, black = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                for lvl in range(len(stack) - 1, -1, -1):
                    ob, obl, od = stack[lvl]
                    if ((ob.fullmove_number, ob.turn == chess.BLACK) == (n, black) and _legal(ob, val, table)
                            and (not empty or ob.is_capture(ob.parse_san(to_san(val, table))))):
                        mv, board, before_last, dead = ob.parse_san(to_san(val, table)), ob.copy(), obl, od
                        del stack[lvl:]
                        break
            if mv is None and stack and idx > 0 and toks[idx - 1][0] == "num" and "semi" not in (toks[idx - 2][0], toks[max(idx - 3, 0)][0]):
                # a numbered move that is what an enclosing line could have played INSTEAD of its last move ('[6...d6 ... 7.g3 6...Fb4]'): a sibling
                n, black = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                for lvl in range(len(stack) - 1, -1, -1):
                    obl = stack[lvl][1]
                    if obl is not None and (obl.fullmove_number, obl.turn == chess.BLACK) == (n, black) and _legal(obl, val, table):
                        mv, board, before_last, dead = obl.parse_san(to_san(val, table)), obl.copy(), obl, False
                        del stack[lvl + 1:]
                        break
            semi = idx > 1 and "semi" in (toks[idx - 2][0], toks[max(idx - 3, 0)][0])  # (the number after a ';' rules, even over a legal move)
            if not dead and idx > 1 and toks[idx - 1][0] == "num" and (mv is None and toks[idx - 2][0] == "open" or semi and (
                    mv is None or (int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")) != (board.fullmove_number, board.turn == chess.BLACK))):
                # the first move of a bracket that does not fit the position before the last move: the book varies an EARLIER move of the line
                # (a White move written after Black's reply: '13.Rg4! h3 [13.Rg2?? ...]'), or the line an unbracketed alternative left
                n_, blk_ = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                # (after a ';' the book gives a sibling of a line already played ('A) 3...Cc4 ... ; B) 3...a4'): the position before that number, in this line)
                sib = toks[idx - 2][0] != "open"  # (the ';' may be followed by a label: 'B)')
                earlier = [chess.Board(m["before"]) for m in reversed(moves[-(60 if sib else 8):]) if m["ok"] and m["depth"] == len(stack) - (not sib) and m.get("before")]
                earlier += [stack[k][1] for k in sorted(implicit, reverse=True) if k < len(stack) - 1 and stack[k][1] is not None]
                for cand in earlier:
                    if (cand.fullmove_number, cand.turn == chess.BLACK) == (n_, blk_) and _legal(cand, val, table):
                        board = cand.copy()
                        mv = board.parse_san(to_san(val, table))
                        break
            if mv is None and not dead and before_last is not None and idx > 0 and toks[idx - 1][0] == "num":
                n_, blk_ = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                if ((before_last.fullmove_number, before_last.turn == chess.BLACK) == (n_, blk_) and _legal(before_last, val, table)
                        and not (moves and moves[-1]["raw"].rstrip("!?+#") == val.rstrip("!?+#"))):  # (the same move again is a mention)
                    if not stack or len(stack) - 1 not in implicit:  # an unbracketed alternative to the move just played ('Si 3.Rh6'): a variation
                        stack.append((board, before_last, dead))  # that the line may leave again for the line it came from
                        implicit.add(len(stack) - 1)
                    board = before_last.copy()
                    mv = board.parse_san(to_san(val, table))
            if (mv is None and not dead and before_last is not None and idx > 0 and toks[idx - 1][0] == "move" and run_ok.get(idx)
                    and plausible_lone(val, pieces) and _legal(before_last, val, table) and moves and moves[-1]["raw"].rstrip("!?+#") != val.rstrip("!?+#")):
                # a bare piece move right after a move, illegal for the side to move but legal where the last move was played: the book gives an
                # alternative to that move without brackets or number ('4.Rd6 Re6 (plus visuel ... d3 5.Re5': 4.Re6 is meant): believed when the text
                # goes on legally from there (an illegal move that is legal for the other side is often just an OCR or book typo)
                alt_board = before_last.copy()
                alt_board.push_san(to_san(val, table))
                if future(alt_board, idx + 1) >= 2:
                    stack.append((board, before_last, dead))
                    implicit.add(len(stack) - 1)
                    board = before_last.copy()
                    mv = board.parse_san(to_san(val, table))
                    bare_alt = idx
            inferred = None
            if mv is None and not dead and idx > 0 and toks[idx - 1][0] == "num":
                if skipped := _skipped_move(board, to_san(val, table), toks, idx, toks[idx - 1][1], table):
                    inferred = board.san(skipped[0])
                    board.push(skipped[0])  # not printed in the book: played silently so that the position after the printed move is right
                    mv = skipped[1]
            fixed = False
            if mv is None and not dead:
                mv = _repair(board, to_san(val, table), toks, idx, table)
                fixed = mv is not None
            if (mv is None and not dead and moves and moves[-1]["ok"] and moves[-1]["depth"] == len(stack) and before_last is not None
                    and idx > 0 and toks[idx - 1][0] == "num"):
                # the previous move was probably misread by the OCR ('Ce4' for 'Cc4': legal, but nothing goes on after it): a legal move of that
                # position one edit away from it, after which THIS numbered move and the next ones are legal, replaces it (only when it is the single best)
                head, found = to_san(moves[-1]["raw"], table).rstrip("+#!?"), []  # (as printed: 'Ce4', whose SAN here is 'Nxe4')
                for alt in before_last.legal_moves:
                    if _edit(head, before_last.san(alt).rstrip("+#")) and alt.uci() != moves[-1]["uci"]:
                        b = before_last.copy()
                        b.push(alt)
                        try:
                            nxt = b.parse_san(to_san(val, table))
                        except ValueError:
                            continue
                        if (score := _run_length(b, nxt, toks, idx, table, 12, True)) >= 2:
                            found.append((score, alt, b))
                if found and sum(f[0] == max(g[0] for g in found) for f in found) == 1:
                    _, alt, b = max(found, key=lambda f: f[0])
                    moves[-1].update(san=before_last.san(alt), fen=b.fen(), uci=alt.uci(), fixed=True)
                    board = b
                    mv = board.parse_san(to_san(val, table))
            if mv is None and not dead and idx > 0 and toks[idx - 1][0] == "num":
                # the same numbered move already played on the page, cited again, when nothing else explains it ('La manoeuvre 26...b4 est à retenir'): replayed where it was played
                n_, blk_ = int(toks[idx - 1][1].rstrip(".")), toks[idx - 1][1].endswith("...")
                same = next((m for m in reversed(moves) if m["ok"] and m.get("before") and m["ply"] == 2 * n_ - (not blk_)
                             and m["raw"].rstrip("!?+#") == val.rstrip("!?+#")), None)
                if same:
                    board = chess.Board(same["before"])
                    mv = board.parse_san(same["san"])
            if mv is None and any(m["ok"] and m["depth"] == len(stack) and m["raw"].rstrip("!?+#") == val.rstrip("!?+#") for m in moves[-6:]):
                continue  # the book mentions again a move it has just given ('3.Rf4 serait une erreur ... 3.Rf4??'): not an illegal move
            said = toks[idx - 1][2] if idx > 0 and toks[idx - 1][0] == "num" else start  # ('que 21. Ca5 par exemple': the number may stand apart)
            if re.search(r"[a-zà-ÿ]\s+$", text[:said]) and re.match(r"\s+[a-zà-ÿ]{2,}\b", text[end:]) and (
                    mv is None or idx > 0 and toks[idx - 1][0] == "num" and int(toks[idx - 1][1].rstrip(".")) != board.fullmove_number):
                continue  # 'les variantes liées à 10.Dxd8 et de ...': a move cited in a sentence, neither played nor an illegal one
            if mv is None:
                # an illegal move that carries its own number, or a piece move / capture inside a numbered sequence, is an error (red,
                # the line stops). A bare pawn square in prose ('c6 se trouve sous tension') or a lone move-looking word ('...par Th1')
                # is just a mention: ignored
                if (idx > 0 and toks[idx - 1][0] == "num") or (plausible_lone(val, pieces) and run_ok.get(idx)):
                    moves.append({"raw": val, "san": None, "fen": None, "ok": False, "depth": len(stack), "span": [start, end]})
                    dead = True
                continue
            if (board.turn == chess.BLACK and re.fullmatch(r"[a-h][1-8]", val.rstrip("!?+#")) and idx > 0 and toks[idx - 1][0] == "move" and idx + 3 < len(toks) and toks[idx + 1][0] == "prose"
                    and toks[idx + 1][3] - toks[idx + 1][2] >= 12 and toks[idx + 2][0] == "num" and toks[idx + 2][1].endswith("...") and int(toks[idx + 2][1].rstrip(".")) == board.fullmove_number
                    and toks[idx + 3][0] == "move" and _legal(board, toks[idx + 3][1], table)):
                continue  # '14.Df3 f5 est difficile à réaliser. 14...c5': Black's move comes with its own number right after, so this bare one is a mention
            if not run_ok.get(idx):
                # a bare Black reply must be followed by the number of a White move ('Cg4' in a sentence, then '13...b6', is prose)
                # (the next number of this line: what lies inside brackets is skipped)
                depth, brackets, nxt, mention = 0, 0, None, None  # (indices into toks)
                for k in range(idx + 1, len(toks)):
                    t = toks[k]
                    depth += (t[0] == "open") - (t[0] == "close")
                    brackets += (t[1] == "[") - (t[1] == "]")
                    if depth < 0 or brackets < 0:  # (a ']' ends the line even when a '(' inside was never closed)
                        break
                    if t[0] == "num" and depth == 0:
                        if opens and t[1] == f"{board.fullmove_number}..." and re.search(r"[a-zà-ÿ]\s+$", text[:t[2]]):
                            continue  # 'Ch4 FM : ... en jouant 15...De7.': named in the comment on the bare move, not another reading of it
                        if t[1].endswith("...") and int(t[1].rstrip(".")) == board.fullmove_number and mention is None:
                            mention = k  # maybe a mention of another Black move at this very number ('... contrairement à 12...e5.'), maybe the real move
                            continue
                        nxt = k
                        break
                if mention is not None and nxt is not None:
                    # the bare move is believed over the numbered one only when the next White move is legal after it and not after the numbered one
                    def follows(first):
                        b = board.copy()
                        try:
                            b.push(first)
                        except ValueError:
                            return False
                        return nxt + 1 < len(toks) and toks[nxt + 1][0] == "move" and _legal(b, toks[nxt + 1][1], table)
                    try:
                        other = board.parse_san(to_san(toks[mention + 1][1], table)) if toks[mention + 1][0] == "move" else None
                    except ValueError:
                        other = None
                    if not (follows(mv) and not (other and follows(other))):
                        nxt = mention
                nxt = toks[nxt if nxt is not None else mention] if (nxt is not None or mention is not None) else None
                if nxt and nxt[1].endswith("...") != (board.turn == chess.WHITE):
                    continue
            prev = board.copy()
            san = board.san(mv); board.push(mv)
            before_last = prev
            closed = None
            moves.append({"raw": val, "san": san, "fen": board.fen(), "ok": True, "depth": len(stack), "ply": board.ply(), "span": [start, end], "uci": mv.uci(), "before": prev.fen(), **({"fixed": True} if fixed else {}), **({"after_skipped": inferred} if inferred else {})})
    return moves


def selfcheck():
    assert [x[1] for x in tokens("57.Rc6 Dommage le coup Rb8 suffisait. e5? 58.Cd6") if x[0] == "move"] == ["Rc6", "e5?", "Cd6"]
    assert [x[1] for x in tokens("[13...Cc6 14.d5 Ce5114.Cc2") if x[0] in ("close", "num")] == ["13...", "14.", "]", "14."], "']' read as a '1'"
    t = "gain de qualite : Dd8 ou Dc7 suivi Cxe2 puis Fb5. Cxd1 [17...Dc7 18.Dd2]"
    assert [x[1] for x in tokens(t) if x[0] == "move"] == ["Cxd1", "Dc7", "Dd2"], "moves weighed in a sentence"
    assert [x[1] for x in tokens("12.Fd2 suivi de Fc3") if x[0] == "move"] == ["Fd2", "Fc3"]  # (the numbered one stays)
    r = replay("1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 tu pouvais continuer par 2.a3 [3.a3 d6] 4.d3", lang="en")
    assert [(m["raw"], m["depth"]) for m in r[-4:]] == [("Bc5", 0), ("a3", 1), ("d6", 1), ("d3", 0)], r
    t = "[14...Tfc8 15.c3 (15.Ce5 Cb6) une attaque. ) 15...cxd4] 15.Te1"
    assert [x[1] for x in tokens(t) if x[0] in ("open", "close")] == ["[", "(", ")", "]"], "a ')' too many inside brackets"
    assert [x[1] for x in tokens("[14...Tfc8 15.c3) 15.Te1") if x[0] == "close"] == [")"]  # a ']' read as ')': it still closes
    """python moves.py --check : OCR glitches seen in real books."""
    assert [(m["san"], m["ok"]) for m in replay("1.e4 Si 1..c5 2.Cf3")] == [("e4", True), ("c5", True), ("Nf3", True)]
    r = replay("1.e4 e5 2.Cf3 Les Blancs ont préféré 2.Fc4. La case d5. 2...Cc6")  # a numbered move ending a sentence: an alternative, the line goes on
    assert [(m["san"], m["depth"]) for m in r] == [("e4", 0), ("e5", 0), ("Nf3", 0), ("Bc4", 1), ("Nc6", 0)], r
    r = replay("1.e4 e5 2.Cf3 Cc6 3.Fc4 La défense tient à cause de 2.Cf3/ Fc5 [3...Cf6] 4.c3")  # a recall: Black's reply is played where the line is
    assert [m["san"] for m in r if m["depth"] == 0] == "e4 e5 Nf3 Nc6 Bc4 Nf3 Bc5 c3".split(), r  # (the named move stays clickable)
    r = replay("1.d4!! qui change tout. Les coups 1.d3 ou 1.Re2 sont possibles.", "4k3/8/8/8/8/8/3P4/4K3 w - - 0 1")  # not a new game
    assert [(m["san"], m["ok"]) for m in r] == [("d4", True), ("d3", True), ("Ke2", True)], r
    r = replay("Jouez 1.g4!! Si 1..Fb7 2.Tg1 gagne.", anchors=["rnb1k2r/p2p2pp/1p2p3/q1p2p2/2PP4/P1P5/1B1QPPPP/R3KB1R"], own=1)
    assert [m["san"] for m in r if m["ok"]] == ["g4", "Bb7", "Rg1"], r  # the exercise diagram, not the initial position
    ok = lambda t: [m["san"] for m in replay(t) if m["ok"]]
    r = replay("1.e4 e5 2.Cf3 Cc6 Déjà vu (1...e5, 2.Cf3). 3.Fb5")  # a list of earlier moves, separated by commas: mentions, not a variation
    assert [m["san"] for m in r] == "e4 e5 Nf3 Nc6 Bb5".split() and all(m["ok"] for m in r), r
    assert ok("1.e4 d5 2.exd5FM : bon. 2...Dxd5") == ["e4", "d5", "exd5", "Qxd5"]  # the coach's initials glued to the move
    assert [m["san"] for m in replay("1.d4 d5 2.Cc3 Cc6 3.Ff4 Ff5 4.Dd2 Dd7 5.0-0-0FM : attention")][-1] == "O-O-O"
    assert all(m["ok"] for m in replay("1.e4 e5 2.Cf3 Cc6 0- 0- 0-1"))  # the OCR's debris before the result: not a castle
    assert ok("1.e4 e5 2.f4 d6 3.Cf3 exf4 4.d4 g5 5.h4 g4 6.Cg5 f6 7.axf4")[-1] != "?" and ok("1.e4 d5 2.axd5") == ["e4", "d5", "exd5"]  # 'axd5': no pawn can, the only one that can was misread
    assert ok("1.e4 e5 2.Cf3 Cc6 3.Fb5 Moment intéressant. a6 FM : garder ce coup, par exemple en jouant 3...Cf6. Tu gardes tes options. 4.Fa4 b5")[-4:] == ["a6", "Nf6", "Ba4", "b5"]  # a mention inside the comment after Black's bare move
    assert ok("1.e4 e5 2.Cf3 Cc6 3.Fb5 [3.Fc4 Fc5 4.c31? Bon.] 3...a6")[-3:] == ["c3", "a6"][-2:] or "c3" in ok("1.e4 e5 2.Cf3 Cc6 3.Fc4 Fc5 4.c31? d6")  # '!?' read '1?'
    assert all(m["ok"] for m in replay("1.e4 e5 2.Cf3 Cc6 Plus complexe que 2. Cd5 par exemple. 3.Fb5"))  # an impossible move named in a sentence
    assert ok("1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 Voir commentaires sous variante 2...d6 4.Fa4")[-2:] == ["a6", "Ba4"]  # a pointer, not a move
    r = replay("1.e4 e5 2.Cf3 [2.Cc3 Cf6 3.g3 ± Cc6 (3...d6 4.Fg2 Après le roque (Fou bien placé et jeu agréable). 4.Fg2] 2...Cc6")
    assert all(m["ok"] for m in r) and [m["san"] for m in r].count("Nc6") == 2, r  # a '(' never closed inside a '['
    r = replay("1.e4 e5 2.Cf3 Cc6 [2...d6 3.d4 Cf6 4.Cc3 Cbd7 Fin du commentaire. Conseils 3.h3 a6")  # the ']' is lost
    assert [(m["san"], m["depth"]) for m in r][-2:] == [("h3", 0), ("a6", 0)], r
    assert ok("1.e4 Avec le plan de jouer d5 bientôt. e5 2.Cf3") == ["e4", "e5", "Nf3"]
    assert [t[1] for t in tokens("[1.d4=110. Nf3") if t[0] == "close"] == ["]"]  # ']' read as a '1' before the move number
    assert ok("1.e4 1.….c5") == ["e4", "c5"]
    r = replay("1.e4 e5 2.Cf3 [2.Cc3 A1) 2...Cf6 3.d3] 2...Cc6")  # 'A1)' is a label, not a closing parenthesis
    assert all(m["ok"] for m in r), r
    assert [t[1] for t in tokens("(#} 1...e5") if t[0] in ("open", "close")] == []
    r = replay("1.d5 ou bien 1.a3 exd4 2.cxd4", None, anchors=["6k1/ppp2ppp/3p4/4p3/3PP3/2P5/PP3PPP/6K1"], own=1)
    assert [m["san"] for m in r if m["ok"]] == ["d5", "a3", "exd4", "cxd4"], r  # two tries from one exercise diagram
    r = replay("1.e4 e5 2.Cf3 Cc6 Préférable était 2...d6 ou 2...Cf6.")  # alternatives to Black's move, not White moves
    assert [(m["san"], m["depth"]) for m in r][-2:] == [("d6", 1), ("Nf6", 1)], r
    r = replay("1.e4 e5 2.Cf3 [2.Fc4 Cc6 3.Dh5 2...Cc6")  # lost ']': '2...Cc6' is the main line's, not White's 4th move in the variation
    assert r[-1]["depth"] == 0 and r[-1]["ok"], r
    assert ok("1.e4 e5\n1. Cd4 possible pour les Noirs\n2. Cc3 mal placé 2.Cf3") == ["e4", "e5", "Nf3"]  # a list of remarks, not moves
    assert ok("1.e4 e62.d4 d53.Cd2 Cf64.e5 Cfd75.c3 c56.Fd3 Cc67.Ce2 cxd48.cxd4f69.exf6") == \
        "e4 e6 d4 d5 Nd2 Nf6 e5 Nfd7 c3 c5 Bd3 Nc6 Ne2 cxd4 cxd4 f6 exf6".split()  # spaces dropped
    t = "1.e4 e6 2.d4 d5 3.Cd2 Cf6 4.h3 empeche e5.h3 puis un Cg4 possible. 4...c5"  # 'e5.h3' and a bare 'Cg4' in prose
    assert ok(t)[-2:] == ["h3", "c5"]
    t = "1.e4 c5 2.Cf3 e6 3.d4 cxd4 4.Cxd4 a6 5.c4 Cf6 6.Cc3 Dc7 [6...d6 7.g3 6...Fb4 Note.] 7.a3"  # '6...Fb4' in a variation on 6...d6: a sibling of the line
    assert [m["ok"] for m in replay(t)].count(False) == 0 and ok(t)[-1] == "a3"
    t = "1.e4 e6 2.d4 d5 3.Cd2 Cf6 4.e5 Cfd7 5.Cgf3 c5 [5...Cc6 6.Fd3 Cb4 7.Fe2] 6.c3"  # ']' present: control
    assert ok(t)[-1] == "c3"
    t = "1.e4 e6 2.d4 d5 3.Cd2 Cf6 4.e5 Cfd7 5.Cgf3 c5 [5...Cc6 A) 6.Fd3 Cb4 7.Fe2] 6.c3"  # 'A)' / 'B)' label alternatives: they do not close the bracket
    assert ok(t)[-1] == "c3" and [m["depth"] for m in replay(t)][-1] == 0 and [m["depth"] for m in replay(t)][-2] == 1
    t = "1.e4 e6 2.d4 d5 3.Cd2 Cf6 4.e5 Cfd7 5.Cgf3 c5 [5...Cc6 A) 6.Fd3 Cb4 7.Fe2 ; B) 6...Cxe5 7.Cxe5] 6.c3"  # 'B)' after a ';': a sibling of A), from the position before ITS first number
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t) if m["depth"] == 1][-2:] == ["Nxe5", "Nxe5"]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Fc4 (plus actif. Cf6 5.O-O"  # 'Fc4' (White) is an alternative to 4.Fa4, written without brackets: not an illegal Black reply
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 1] == ["Bc4"] and [m["san"] for m in r][-2:] == ["Nf6", "O-O"]  # the main line goes on after the comment
    # two exercises on a page: the second one starts with a move that was also legal before the first one's last move ('1.Rf1'), but only the
    # diagram of the second one replays the whole line
    t = "1.Ta8# Le seul coup. Exercice suivant : 1.Rf1 Rf7 2.a4 Re7 3.a5 Rd7 4.a6"
    r = replay(t, "6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1", "fr", ["4k3/8/8/8/8/8/PPP5/4K3"], own=1)
    assert all(m["ok"] for m in r) and [m["san"] for m in r][-1] == "a6" and len(r) == 8
    # 'Les Noirs viennent de jouer 44...Fe8': the diagram already shows that move (a mention). A misread of the diagram (king one square off) where the move is
    # still to be played must not win over the exact reading, which does replay the whole line
    t = "Les Noirs viennent de jouer 44...Fe8 Choix : A) : Rf2 B) : Rd2 C) : Autre coup 45. Rf2! Suite. [45. Rd2? Fh5 46. Fa4 Fg4 47. Fc2 Rh6-+]"
    r = replay(t, None, "fr", ["6k1/3b4/4p3/3pP1b1/2pP4/2P1N3/2B1K3/8", "4b3/6k1/4p3/3pP1b1/2pP4/2P1N3/2B1K3/8"], own=2)
    assert all(m["ok"] for m in r) and [m["san"] for m in r][-1] == "Kh6" and "Be8" not in [m["san"] for m in r], [(m["san"], m["ok"]) for m in r]
    tk = tokens("[1.e4 e5] 2.Cf3 (2.d4 d5) 2...Cc6 3.Fb5]")  # the stray ']' goes with the earlier ']' of the same kind, not with the ')' in between
    assert tk[_stray_close(tk)][1] == "]"
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Cf6 [4...Fc5 car 4..Cxe4 ne marche pas 5.O-O] 5.O-O"  # '4..Cxe4': a mention, not the White move 4 followed by Cxe4
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t) if m["depth"] == 1] == ["Bc5", "O-O"]
    t = "1.e4 e6 2.d4 d5 3.Cd2 Cf6 4.e5 Cfd7 5.Cgf3 c5 [5...Cc6 6.Fd3 Cb4 7.Fe2 6.c3"  # dropped ']': 6.c3 goes back to the main line
    assert ok(t)[-1] == "c3" and [m["depth"] for m in replay(t)][-1] == 0
    t = "1.e4 e6 2.d4 d5 3.Cd2 Cf6 4.e5 Cfd7 5.c3 Un coup comme e5! pousse. 5...c5 6.Fd3"  # 'e5!' in prose is not Black's move
    assert ok(t)[-3:] == ["c3", "c5", "Bd3"] and ok(t).count("e5") == 1
    t = "1.e4 e6 2.d4 d5 3.Cc3 Cf6 4.e5 Cfd7 5.f4 c5 6.Cf3 Cc6 7.Fe3 a6 8.Dd2 b5 9.a3 Fb7 10.Fd3 Fe7 11.0-0 Dc7 12.dxc5 Cxc5 13.b4 Cd7 14.Ce2Opération domination 14...Cb6 15.Ced4"
    assert ok(t)[-3:] == ["Ne2", "Nb6", "Ned4"]  # a prose word glued to a move by the OCR ('Ce2Opération') does not hide the move
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Cf6 5.0-0 Fe7 6.Te1 b5 7.Fb3 d6 8.c3 0-0 9.h3 Cb8 10.d4 Cbd7 11.Cbd2 Fb7 12.Fc2 Te8 13.a4 Ff8 14.Cf1 g6 est un coup lent. 14...h6"  # a bare move the book mentions, before Black's real move with its own number
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t)][-1] == "h6" and "g6" not in [m["raw"] for m in replay(t)]
    t = "1.e4 e6 2.d4 d5 3.Cc3 Cf6 4.e5 Cf7 5.f4 c5 6.Cf3 Cc6 7.Fe3 a6"  # the OCR dropped a letter: 'Cf7' is 'Cfd7' (Cf7 is illegal, the next moves prove it)
    assert ok(t)[:12] == "e4 e6 d4 d5 Nc3 Nf6 e5 Nfd7 f4 c5 Nf3 Nc6".split() and len(ok(t)) == 14
    t = "1.e4 e5 2...Cc6 3.Fb5 a6 4.Fa4 Cf6 5.Cxe5 Fe7 6.0-0"  # the book omits White's 2nd move: only 2.Cf3 lets 5.Cxe5 be legal
    assert ok(t) == "e4 e5 Nc6 Bb5 a6 Ba4 Nf6 Nxe5 Be7 O-O".split() and replay(t)[2]["ply"] == 4
    t = "1.e4 e5 2...Cc6 3.Fb5 a6 4.Fa4 Cf6 5.0-0 Fe7 6.Te1"  # several White moves fit (Cf3, Ce2, Ch3): no guess
    assert ok(t) == ["e4", "e5"]
    t = "1.e4 e5 2...Cc6 3.Fb5"  # too little to tell which move is missing: no guess
    assert ok(t) == ["e4", "e5"]
    d = "r2r2k1/pp1qppbp/2np1np1/8/2P1P3/1PN1BP2/P3N1PP/2RQK2R"  # 'Suivi de 14...d5': White's 14th left out, d5 stays illegal (not replayed from the diagram)
    r = replay("un plan dynamique 13...e6!? Suivi de 14...d5!?", None, "fr", [d], own=1, near=lambda off: {0})
    assert [(m["san"], m["ok"]) for m in r] == [("e6", True), (None, False)], [(m["san"], m["ok"]) for m in r]
    t = "1.e4 e5 2.Cf3L'attaque est claire. 2...Cc6 3.Fb5"  # a glued word that starts with an elision ('L'attaque') hides nothing
    assert ok(t) == "e4 e5 Nf3 Nc6 Bb5".split()
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 [3.Fc4!?] Ce coup est plus solide. Cf6 4.d3 Fc5 5.0-0 d6] 3...a6 4.Fa4"  # ']' too early, then a stray ']'
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 0] == "e4 e5 Nf3 Nc6 Bb5 a6 Ba4".split()
    t = "1.h4 g5 2.hxg5 h6 3.gxh6 Cf6 4.h7 Tg8 5.hxg8D Cxg8"  # promotion written without '=' ('hxg8D')
    assert ok(t)[-2:] == ["hxg8=Q", "Nxg8"] and len(ok(t)) == 10
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 Le clou. a6 ( 3...Cf6 4.0-0 ) 4.Fa4"  # a bare pawn move followed by a variation of that very move IS a move
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 0] == "e4 e5 Nf3 Nc6 Bb5 a6 Ba4".split()
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 Le coup a6 est possible. 3...Cf6"  # a pawn square in prose is still prose
    assert [m["san"] for m in replay(t) if m["ok"]][-1] == "Nf6"
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Cf6 [4...b5 5.Fb3 Avec une initiative blanche. d6 6.c3] 5.0-0"  # a bare pawn move after commentary, then the White number
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t) if m["depth"] == 1][-2:] == ["d6", "c3"]
    rook = "3k4/8/8/8/8/8/8/3RK3"  # a diagram where 3.Td3 is legal
    assert [m["san"] for m in replay("3.Td3 Re8", None, "fr", [rook]) if m["ok"]] == ["Rd3+", "Ke8"]  # start of a page: one legal move is enough
    t = "1.e4 e5 2.Cf3 Cc6 3.Td3 Rd7"  # in the middle of a page a single legal move in some diagram does not move the game there
    assert [m["san"] for m in replay(t, None, "fr", [rook]) if m["ok"]] == ["e4", "e5", "Nf3", "Nc6"]
    wrong = "rnbqkbnr/pppp1ppp/8/4p3/4P3/2N5/PPPP1PPP/R1BQKBNR"  # a diagram where the 5 moves that follow are legal up to 5.Cxe5: not the game
    t = "1.e4 e5 2...Cc6 3.Fb5 a6 4.Fa4 Cf6 5.Cxe5 Fe7 6.0-0"  # the omitted 2.Cf3 is recovered before any other start position is tried
    assert [m["san"] for m in replay(t, None, "fr", [wrong]) if m["ok"]][-3:] == ["Nxe5", "Be7", "O-O"]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 Cf6En échangeant le Fou, les Noirs jouent bien. 4.0-0"  # a glued 2-letter word ('En')
    assert [m["san"] for m in replay(t) if m["ok"]][-2:] == ["Nf6", "O-O"]
    right, wrong = "Q7/8/8/3K4/8/8/pk6/8", "1K6/8/8/8/1Q6/8/k1p5/8"  # both allow 1.Db7+ Ra1; only the first allows the variation 1...Rc2 2.Dc6+ Rb2
    t = "1.Db7+ Ra1 Cherche le Pat. [1...Rc2 C'est une autre possibilite. 2.Dc6+ Rb2 3.Db5+ Rc2] 2.Dc6 Rb2"
    assert all(m["ok"] for m in replay(t, None, "fr", [wrong, right]))  # the start that also makes the variations legal wins the tie
    t = "1.e4 e5 2.Cf3 Si 2.Cc3 Cf6 3.Fb5"  # an unbracketed alternative to the move just played (same number and colour): from the position before it
    assert [m["san"] for m in replay(t) if m["ok"]] == "e4 e5 Nf3 Nc3 Nf6 Bb5".split() and all(m["ok"] for m in replay(t))
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 Le coup 3.Fb5?? est annonce comme faible. 3...a6"  # the book repeats a move it has just given: a mention, not an error
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t)][-1] == "a6"
    t = "1.e4 e5 [1...c5 2.Cf3 Cc6 Si 2...d6 3.d4 cxd4] 2.Cf3"  # an unbracketed alternative INSIDE a variation, closed by the bracket
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t)][-1] == "Nf3"
    t = "1.e4 e5 [1...c5 2.Cf3 Cc6 Si 2...d6 3.d4 cxd4 3.Fb5 g6] 2.Cf3"  # ... and left for the variation's own line by the next numbered move
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 1][-2:] == ["Bb5", "g6"]
    t = "1.g7 h3 2.g8D h2 3.Rg6 4.Rf5+ Rf1 [4...Rh1 5.Rg4] 5.Dh8 Rg1 6.Da1+ Rg2 7.Da2+ Rg1 8.Rg4 h1D 9.Rg3"  # Black's 3rd move is omitted: Rg1 or Rg2, the
    assert all(m["ok"] for m in replay(t, "8/7K/6P1/8/7p/8/8/7k w - - 0 1", "fr"))  # book goes on the same either way (4...Rf1): any of them will do
    t = "1.e4 e5 2.Cf3 Cc6 Si 2...d6 3.d4 Fg4 4.Fb5 3.Fb5 a6"  # after 'Si 2...d6' the book plays on in THAT line (3.d4 Fg4 is only legal there): both lines accept
    r = replay(t)  # a number 3, the text that follows decides
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 1] == ["d6", "d4", "Bg4", "Bb5+"] and [m["san"] for m in r][-2:] == ["Bb5", "a6"]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 Si 3.Fc4 Cf6 [3.Cc3 Cf6] 3...a6 4.Fa4"  # a bracket right after an unbracketed alternative varies the MAIN move (3.Fb5), not the alternative
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r][-2:] == ["a6", "Ba4"]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 [3.Fc4 Cf6] 4.Fa4"  # a variation of White's 3rd move written AFTER Black's reply: it starts before 3.Fb5, not before 3...a6
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 1] == ["Bc4", "Nf6"] and [m["san"] for m in r][-1] == "Ba4"
    t = "1.Re2 Les Noirs promeuvent. a1D Les Blancs. 2.Rf2"  # a Black promotion written 'a1D' (a1=D) with no number: a move, not a square in prose
    assert [m["san"] for m in replay(t, "4k3/8/8/8/8/8/p7/4K3 w - - 0 1", "fr") if m["ok"]] == ["Ke2", "a1=Q", "Kf2"]
    # a bare pawn reply, a comment, then a variation of that very Black move (Réseau de mat 2 p12): the pawn move is the main line
    t = "3.Ca3! Voici un coup. d6 Les Noirs n'ont pas trouvé mieux. [3...Db4 4.c3 d6 5.Dd5+ Rb6 6.cxb4+-] 4.d5+ Coup judicieux. Rc5"
    r = replay(t, "rnb2Rnr/pppp2pp/2k5/4Q3/2qPP3/8/PPP4p/RNB4K w - - 0 3", "fr")
    assert all(m["ok"] for m in r) and [m["san"] for m in r if m["depth"] == 0] == ["Na3", "d6", "d5+", "Kc5"], r
    # a numbered move the page already played, cited again long after (Attaque de la minorité 1 p5: 'La manoeuvre 26...b4 est à retenir'):
    # replayed where it was played, not an illegal move
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Cf6 5.0-0 Fe7 6.Te1 b5 7.Fb3 d6 La manoeuvre 2...Cc6 est à retenir."
    r = replay(t)
    assert all(m["ok"] for m in r) and r[-1]["san"] == "Nc6" and r[-1]["fen"] == r[3]["fen"], r[-1]
    # ... but an alternative to the last move comes first, even when another line played the same move (Calcul de variantes 2 p2)
    t = "1.e4 e5 2.Cf3 [2.Fc4 Cf6 3.d3] 2...Cc6 Si 2...Cf6 alors 3.Cxe5 3.Fb5"
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r][-3:] == ["Nf6", "Nxe5", "Bb5"] and r[-3]["depth"] == 1, r
    # a one-move restart from a diagram of the page that leads exactly to another diagram of the page is believed in mid-page
    # (Attaque de la minorité 3 p2: '... par Fb4. 1...Fb4' between the diagrams before and after Fb4)
    d3, d4 = "6k1/4bppp/2p5/p2p4/P2P4/2N1P3/5PPP/6K1", "6k1/5ppp/2p5/p2p4/Pb1P4/2N1P3/5PPP/6K1"
    decoy = "6k1/4bppp/2p5/3p4/P2P4/2N1P3/5PPP/6K1"
    r = replay("1.e4 e5 2.Cf3 Cc6 Les Noirs peuvent bloquer la colonne b par Fb4. 1...Fb4", None, "fr", [decoy, d3, d4], own=3)
    assert all(m["ok"] for m in r) and r[-1]["fen"].split()[0] == d4, r[-1]
    # two diagrams, each with one move cited under it (Position critique 1 p9): '9. e4' must not be played from the initial position, and
    # '20. a4', legal from both diagrams, starts from the diagram printed just above it (`near`: the layout)
    d1, d2 = "r1bqkb1r/pp2pp1p/2n3p1/3p4/3P1B2/1QP2N2/P3PPPP/R3KB1R", "2rq1rk1/4bp1p/p3p1p1/np1b4/3PNB2/2PB1P2/P3Q1PP/2RR2K1"
    t = "1. Position critique. Ils proposent au prochain coup 9. e4 !? 2. Position critique. Ils proposent au prochain coup 20. a4 !?"
    r = replay(t, None, "fr", [d1, d2], own=2, near=lambda off: {0} if off < t.index("2. Pos") else {1})
    assert all(m["ok"] for m in r) and len(r) == 2 and r[0]["before"].split()[0] == d1 and r[1]["before"].split()[0] == d2, r
    assert [m["san"] for m in replay("1.e4 e5 2.Cf3 Cc6 3.Fc4 Fc5 avec le plan d3-Fe3-Cc3. 4.c3")] == "e4 e5 Nf3 Nc6 Bc4 Bc5 c3".split()  # a plan, not moves
    assert [x[1] for x in tokens("14.Tael 41.Teal")if x[0] == "move"] == ["Tae1", "Tea1"]  # the letter l read for the digit 1
    assert not [x for x in tokens("Tel est le cas.") if x[0] == "move"]  # a French word
    assert "e5!" in [x[1] for x in tokens("e5!=44.d5")]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fc4 [3.Fb5 a6 4.Fa4 Cf6 lent.] 3.Fc4 Suite. 3.d4 perd du temps. cxd4] 3...Fc5"  # the '[' of the second variation is lost
    assert _stray_close(tokens(t)) is None
    t = "1.e4 e5 2.h3 Ce coup est lent. d5 Les Noirs réagissent. 3.exd5"  # Black's reply between two comments
    assert [m["san"] for m in replay(t)][-2:] == ["d5", "exd5"]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Cf6 [ 4...b5 5.Fb3 sinon Dd5 et les Noirs se sauvent ] 5.0-0"  # 'sinon Dd5': a threat in prose, not a move
    assert "Dd5" not in [m["raw"] for m in replay(t)]
    t = "1.e4 e5 2.Cf3 Cc6 3.Fb5 a6 4.Fa4 Cf6 5.0-0 Fe7 6.Te1 b5 7.Fb3 d6 8.c3 0-0 9.h3 Ca5 10.Fc2 c5 11.d4 Dc7 12.Cbd2 Cc6 13.Cf1 1. Cg5 qui vise h7. 13...Te8"  # '1. Cg5 qui': a remark in mid-game
    assert not any(m["raw"] == "Cg5" for m in replay(t))
    t = ("1.e4 36 d5 33 2.exd5 20 Dxd5 9 3.Cc3 15 Da5 22 4.d4 56 Cf6 43 5.Cf3 20 g6349 6.Fc4 36027...Fg7 154 7.0-0 0-0 8 "
         "8.h3 5 Te822 9.a3 a6 4")  # clock times after the moves, glued or not
    r = replay(t)
    assert all(m["ok"] for m in r) and [m["san"] for m in r][9:] == "g6 Bc4 Bg7 O-O O-O h3 Re8 a3 a6".split(), r
    t = "1.d48Cf6 532.c45g6363.Cc3 7Fg7 5 4.e4 10d6 8 5.Cf3 80-0 616.Fe2 46e5 5 7.h3 9 a6 3 8.a3 7 b6 2 9.b3 8 h6 4 10.g3 6 11.a4"  # times glued before the next move too
    assert [m["san"] for m in replay(t)][:19] == "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 e5 h3 a6 a3 b6 b3 h6 g3 a4".split()[:19], replay(t)
    t = "1.e4 e5 [2.Cc3!?] Ce coup est a noter. Cf6 3.f4 d5 4.fxe5 Cxe4 " + "Cf3 " * 70 + "] 2.Cf3"  # the OCR closed a variation after its first move
    assert _stray_close(tokens(t)) is not None
    t = "1.e4 [1.d4 A) 1...d5 2.c4 e6 ; A2) 1...f5 2.g3 Merci. B) 1...e5 2.dxe5 ] 1...c5"  # the ';' before 'B)' is lost
    assert [(m["san"], m["ok"]) for m in replay(t)][-3:] == [("e5", True), ("dxe5", True), ("c5", True)], replay(t)
    t = "1.e4 e5 2.Cf3 Cc6 3.Fc4 Fc5 4.c3 Ce coup justifie 2.Cf3 et la suite. Cf6 5.d4"  # a move cited again mid-sentence
    assert all(m["ok"] for m in replay(t)) and [m["san"] for m in replay(t)][-2:] == ["Nf6", "d4"], replay(t)
    t = "1.e4 [1.d4 A) 1...d5 2.c4 e6 3.Cc3 ; B) 1...e6 2.c4 ]"  # '1...e6' is also legal where A) ends: the number rules
    assert [m["before"].split()[0] for m in replay(t) if m["san"] == "e6"][-1] == "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR", replay(t)
    t = "1.e4 e5 2.Cf3 Cc6 3.Fc4 Cela décourage Cf6 pour le moment. Fc5 4.c3"  # a Black move told in prose before the real reply
    assert [m["san"] for m in replay(t)][-3:] == ["Bc4", "Bc5", "c3"], replay(t)
    t = "1.e4 b5 [1...a6 2.a3 h6 Note. 2.Fxb5"  # ']' lost: nothing to take on b5 in the variation, the main line takes there
    assert [m["depth"] for m in replay(t)][-1] == 0, replay(t)
    t = "1.e4 e5 2.Cf3 Voyez les lignes avec 5.Dxd8 et les autres. Cc6"  # an impossible move cited mid-sentence is no error
    assert all(m["ok"] for m in replay(t)) and replay(t)[-1]["san"] == "Nc6", replay(t)
    t = "1.e4 d5 2.exd5 Nous verrons les suites de 5.Fa6 et les autres. Dxd5"  # a legal move cited with another number
    assert [m["san"] for m in replay(t)] == ["e4", "d5", "exd5", "Qxd5"], replay(t)
    print("moves.py self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        selfcheck(); sys.exit()
    args = sys.argv[1:]
    lang = "fr"
    if args[:1] == ["--lang"]:
        lang, args = args[1], args[2:]
    text = " ".join(b["block_content"] for p in args for b in json.load(open(p)) if b["block_label"] in ("text", "paragraph_title"))
    ms = replay(text, lang=lang)
    print(len(ms), "moves,", sum(not m["ok"] for m in ms), "illegal")
    t = "1.e4 e5 2.Cf3 [2.Fc4]\n(Diagramme)\nCf6 3.d3"  # the ']' printed at the end of the variation, read too early
    assert [(m["raw"], m["ok"], m["depth"]) for m in replay(t)][-2:] == [("Cf6", True, 1), ("d3", True, 1)]
    t = "1.e4 e5 2.Cf3 Cc6 [2...d6 3.d4 (3.Fc4 Fg4 4.Cc3 affaibli par 2...d6 g6 5.h3)]"  # a move named in a sentence, then Black's reply
    assert all(m["ok"] for m in replay(t))
    assert all(m["raw"] != "Fc4" for m in replay("1.e4 e5 2.Cf3 en interdisant Fc4 ensuite. Cc6 3.d4"))
    t = "1.e4 e5 2.Cf3 Cc6 si jamais 3. Fc4 dans ce\ncas Fc5. 3.Fb5 Cd4 est également possible. a6"
    assert [m["raw"] for m in replay(t)] == ["e4", "e5", "Cf3", "Cc6", "Fb5", "a6"]
    print(" ".join(("" if m["depth"] == 0 else "(" * m["depth"]) + (m["san"] or "??" + m["raw"]) for m in ms))
