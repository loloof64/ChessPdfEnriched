"""Where is each move on the page image? Pixel rectangles for the moves of a page, so the reader can keep the ORIGINAL page
and put clickable overlays on it.

- scanned pages: the main OCR (PaddleOCR-VL) gives accurate text but only block boxes. The classic PaddleOCR (PP-OCRv5) gives
  text pieces with boxes. Both texts describe the same lines, so a block's text is aligned character by character
  (difflib) with the text of the classic OCR lines inside the block, and a move's characters are mapped to boxes.
- text-layer pages: pdftotext gives every word's box (stored per line block by make_chessbook).
Usage as a script: wordboxes.py PAGE.png   (prints the classic OCR lines found)
"""
import difflib
from collections import Counter
import re
import json
import sys
from pathlib import Path


class Classic:
    """PP-OCRv5 with word boxes, loaded on first use."""

    ocr = None

    def lines(self, png, cache=None):
        """[{"pieces": [(text, [x0, y0, x1, y1]), ...]}] for each text line of the page image; cached as JSON when asked."""
        if cache and Path(cache).exists():
            return json.loads(Path(cache).read_text())
        if Classic.ocr is None:
            from paddleocr import PaddleOCR
            Classic.ocr = PaddleOCR(use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False, lang="fr")
        res = list(Classic.ocr.predict(str(png), return_word_box=True))[0].json["res"]
        out = [{"pieces": [(t, [float(v) for v in b]) for t, b in zip(words, boxes)]} for words, boxes in zip(res["text_word"], res["text_word_boxes"])]
        if cache:
            Path(cache).parent.mkdir(parents=True, exist_ok=True)
            Path(cache).write_text(json.dumps(out))
        return out


def char_boxes(pieces):
    """(text, [box per character]) of a line given as (text, box) pieces: a piece's box is shared out evenly among its characters."""
    text, boxes = "", []
    for t, (x0, y0, x1, y1) in pieces:
        n = max(len(t), 1)
        for i, _ in enumerate(t):
            boxes.append([x0 + (x1 - x0) * i / n, y0, x0 + (x1 - x0) * (i + 1) / n, y1])
        text += t
    return text, boxes


def block_stream(lines, bbox):
    """(text, char boxes) of the classic-OCR lines whose centre lies inside bbox [x0, y0, x1, y1], top to bottom."""
    x0, y0, x1, y1 = bbox
    inside = []
    for ln in lines:
        text, boxes = char_boxes([(t, b) for t, b in ln["pieces"]])
        if not boxes:
            continue
        cx = (min(b[0] for b in boxes) + max(b[2] for b in boxes)) / 2
        cy = (min(b[1] for b in boxes) + max(b[3] for b in boxes)) / 2
        if x0 - 4 <= cx <= x1 + 4 and y0 - 4 <= cy <= y1 + 4:
            height = max(b[3] for b in boxes) - min(b[1] for b in boxes)
            inside.append((cy, min(b[0] for b in boxes), height, text, boxes))
    rows = []  # pieces whose centres are within half a line height are one visual line, whatever their few pixels of offset
    for r in sorted(inside, key=lambda r: r[0]):
        if rows and r[0] - rows[-1][0][0] < rows[-1][0][2] / 2:
            rows[-1].append(r)
        else:
            rows.append([r])
    text, boxes = "", []
    for _, _, _, t, b in (r for row in rows for r in sorted(row, key=lambda r: r[1])):
        text += t + " "
        boxes += b + [None]  # the joining space has no box
    return text, boxes


def sparse_blocks(blocks, min_area=100_000, ratio=.3):
    """Text blocks that hold far fewer characters than their box allows (below `ratio` of the page's median density, box of at least
    `min_area` px²): the main OCR sometimes stops after a sentence and drops the rest of a column."""
    chars = lambda b: sum(not c.isspace() for c in b["block_content"])
    area = lambda b: (b["block_bbox"][2] - b["block_bbox"][0]) * (b["block_bbox"][3] - b["block_bbox"][1])
    text = [b for b in blocks if b["block_label"] == "text"]
    if len(text) < 3:
        return []
    dens = sorted(chars(b) / max(area(b), 1) for b in text)
    median = dens[len(dens) // 2]
    return [b for b in text if area(b) >= min_area and chars(b) / area(b) < ratio * median]


def fill_sparse(blocks, lines, gain=2.0):
    """Replace the text of each sparse block by the classic-OCR text inside its box when that holds at least `gain` times more characters."""
    count = lambda t: sum(not c.isspace() for c in t)
    for b in sparse_blocks(blocks):
        new = block_stream(lines, b["block_bbox"])[0].strip()
        if count(new) >= gain * count(b["block_content"]):
            b["block_content"] = new
    return blocks


def coordinate_flip(lines, bbox):
    """True when the diagram in `bbox` [x0, y0, x1, y1] is shown with Black at the bottom, False when White is, None when the printed
    coordinates cannot tell (not enough of them, or they contradict). The classic OCR reads them as single characters: ranks (digits near the
    left or right edge) go 8..1 downwards and files (letters near the top or bottom edge) a..h rightwards when White is at the bottom."""
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    ranks, files = [], []  # (position, value)
    for ln in lines:
        for t, (a, b, c, d) in ln["pieces"]:
            t = t.strip()
            cx, cy = (a + c) / 2, (b + d) / 2
            if len(t) != 1 or not (x0 <= cx <= x1 and y0 <= cy <= y1):
                continue
            if t in "12345678" and (cx < x0 + .15 * w or cx > x1 - .15 * w):
                ranks.append((cy, int(t)))
            elif t.lower() in "abcdefgh" and (cy < y0 + .15 * h or cy > y1 - .15 * h):
                files.append((cx, "abcdefgh".index(t.lower())))

    def trend(points):  # +1 values grow with the position, -1 they shrink, None: too few points or no clear trend
        if len(points) < 3:
            return None
        mp, mv = sum(p for p, _ in points) / len(points), sum(v for _, v in points) / len(points)
        num = sum((p - mp) * (v - mv) for p, v in points)
        den = (sum((p - mp) ** 2 for p, _ in points) * sum((v - mv) ** 2 for _, v in points)) ** .5
        return None if den == 0 or abs(num / den) < .6 else (1 if num > 0 else -1)

    votes = {trend(ranks) == 1 if trend(ranks) is not None else None, trend(files) == -1 if trend(files) is not None else None} - {None}
    return votes.pop() if len(votes) == 1 else None


def fill_moves(blocks, lines, pairs, labels=("text", "figure_title", "vision_footnote", "paragraph_title")):
    """A block that holds fewer numbered moves (`pairs(text)`) than the classic OCR reads inside its box takes the classic text and becomes a
    text block: the main OCR sometimes cuts the line of moves of a column or labels it a 'figure_title' (a caption), which is not book text."""
    for b in blocks:
        if b["block_label"] in labels:
            new = block_stream(lines, b["block_bbox"])[0].strip()
            if pairs(new) > pairs(b["block_content"]):
                b["block_content"] = new
                b["block_label"] = "text" if b["block_label"] != "paragraph_title" else b["block_label"]
            if b["block_label"] in ("figure_title", "vision_footnote") and pairs(b["block_content"]) > 0:
                b["block_label"] = "text"  # book text, whatever the OCR called it (a caption under a diagram that continues the game)
    return blocks


def fill_replies(blocks, lines, tokens):
    """Puts back a Black reply the main OCR skipped ('... 20.cxd5 comment / exd5 21.Cxd7': 'exd5' lost at a line start): only between
    two White moves numbered N-1 and N of a block, when the classic OCR reads a bare move right before 'N.' and the same move after it."""
    def moves_of(text):
        return [t for t in tokens(text) if t[0] != "prose"]
    bare = lambda v: v.rstrip("!?+#")
    for b in blocks:
        if b["block_label"] != "text":
            continue
        seen = moves_of(block_stream(lines, b["block_bbox"])[0])
        for before, reply, num, move in zip(seen, seen[1:], seen[2:], seen[3:]):
            if before[0] == "num" or reply[0] != "move" or num[0] != "num" or num[1].endswith("...") or move[0] != "move":
                continue
            mine = moves_of(b["block_content"])
            for p, q, n, m in zip(mine, mine[1:], mine[2:], mine[3:]):
                if (p[0], q[0], n[1], m[0]) == ("num", "move", num[1], "move") and p[1] == f"{int(num[1][:-1]) - 1}." and bare(m[1]) == bare(move[1]):
                    b["block_content"] = b["block_content"][:n[2]] + reply[1] + " " + b["block_content"][n[2]:]
                    break
        # the other way round, a numbered White move lost between two Black moves ('60.Rf4 Cf6 / Cg8 62.Re6': '61.Rf5' lost, a cell of a
        # column read as a table): same proof, the classic OCR reads it there, between the same two moves
        for prior, num, white, black, after in zip(seen, seen[1:], seen[2:], seen[3:], seen[4:]):
            if [t[0] for t in (prior, num, white, black, after)] != ["move", "num", "move", "move", "num"] or num[1].endswith("...") \
                    or after[1].endswith("...") or int(after[1].rstrip(".")) != int(num[1].rstrip(".")) + 1:
                continue
            mine = moves_of(b["block_content"])
            if any(x[1] == num[1] for x in mine):
                continue  # only a number the block does not have at all: both captures of '12.Cxe4 Dxe4' may read alike, and the classic OCR misreads
            for p, m, n in zip(mine, mine[1:], mine[2:]):
                if (p[0], m[0], n[1]) == ("move", "move", after[1]) and (bare(p[1]), bare(m[1])) == (bare(prior[1]), bare(black[1])):
                    b["block_content"] = b["block_content"][:m[2]] + num[1] + white[1] + " " + b["block_content"][m[2]:]
                    break
    return blocks


def fill_letters(blocks, lines, tokens):
    """A letter the main OCR dropped from a move ('Td1' for 'Tdg1', 'Cf5' for 'Cfh5'): the classic OCR reads the same moves in the block's box, and where one of
    its moves is the main one plus ONE inserted character, it is taken (the annotations '!?+#' stay the main OCR's). Only for moves facing each other when the two
    readings are aligned (difflib), so a different number of moves or other differences change nothing."""
    bare = lambda v: v.rstrip("!?+#")
    for b in blocks:
        if b["block_label"] != "text":
            continue
        mine = [t for t in tokens(b["block_content"]) if t[0] == "move"]
        seen = [t for t in tokens(block_stream(lines, b["block_bbox"])[0]) if t[0] == "move"]
        edits = []
        regions = [(0, len(mine), 0, len(seen))] if len(mine) == len(seen) else []  # (same moves in both: face to face)
        # (otherwise difflib: an 'equal' move elsewhere makes it split a difference into a delete and an insert, merged below)
        for op, i1, i2, j1, j2 in ([] if regions else difflib.SequenceMatcher(None, [bare(t[1]) for t in mine], [bare(t[1]) for t in seen], autojunk=False).get_opcodes()):
            if op == "equal":
                continue
            if regions and regions[-1][1] == i1 and regions[-1][3] == j1:
                regions[-1] = (regions[-1][0], i2, regions[-1][2], j2)
            else:
                regions.append((i1, i2, j1, j2))
        for i1, i2, j1, j2 in regions:
            if i2 - i1 == j2 - j1:
                for a, c in zip(mine[i1:i2], seen[j1:j2]):
                    x, y = bare(a[1]), bare(c[1])
                    if len(y) == len(x) + 1 and any(y[:k] + y[k + 1:] == x for k in range(len(y))) and a[1][len(x):] == c[1][len(y):][:len(a[1]) - len(x)]:
                        edits.append((a[2], a[3], y + a[1][len(x):]))
        for start, end, new in sorted(edits, reverse=True):
            b["block_content"] = b["block_content"][:start] + new + b["block_content"][end:]
    return blocks


def fix_evaluations(blocks, lines):
    """The main OCR sometimes writes '+- ]' and what follows as '+7...' (Zone sensible F5 p5: brackets lost, move numbers wrong): a text
    block with that garble takes the classic OCR's text when the latter reads more '+-' in it."""
    for b in blocks:
        if b["block_label"] == "text" and "+7..." in b["block_content"]:
            new = block_stream(lines, b["block_bbox"])[0].strip()
            if new.count("+-") > b["block_content"].count("+-"):
                b["block_content"] = new
    return blocks


def fix_cut_moves(blocks, lines, pairs):
    """A move the main OCR cut short before the next number ('2. Cf 3. Fc6' for '2.Cf3 Cc6', Zone sensible G4 p2): the block takes the
    classic OCR's text when that one has no such cut and more numbered moves."""
    cut = re.compile(r"\b\d+\.\s*[CFTDR][a-h]?\s+\d+\.|\b[a-h]x\d")  # also a capture without its file ('fx66', 'fx5' for 'fxe6', 'fxe5')
    for b in blocks:
        if b["block_label"] == "text" and cut.search(b["block_content"]):
            new = block_stream(lines, b["block_bbox"])[0].strip()
            if not cut.search(new) and pairs(new) >= pairs(b["block_content"]):
                b["block_content"] = new
    return blocks


def fill_brackets(blocks, lines, context=4):
    """Puts back the square brackets and closing parentheses the main OCR lost ('[ 13.Cd5', '2011 [7]]': Maroczy 2 p7; '18.Cd5))': Zone sensible F5 p7), where the classic OCR reads the same
    `context` characters on both sides (spaces apart) with a bracket between them: without it a variation swallows the main line."""
    for b in blocks:
        if b["block_label"] != "text":
            continue
        text = b["block_content"]
        at = [i for i, c in enumerate(text) if not c.isspace()]  # positions of the compared characters in the text
        mine = "".join(text[i] for i in at)
        other = "".join(block_stream(lines, b["block_bbox"])[0].split())
        ops = difflib.SequenceMatcher(None, mine, other, autojunk=False).get_opcodes()
        add = []
        end = ("equal", 0, context, 0, 0)  # a bracket opening or closing the block has nothing before or after it
        for before, (tag, i1, _, j1, j2), after in zip([end] + ops, ops, ops[1:] + [end]):
            closes = other[j1:j2] == "]" and re.match(r"\d+\.", other[j2:]) and after[2] - after[1] >= 2 * context  # (a long match after it is enough)
            if (tag == "insert" and set(other[j1:j2]) <= set("[])") and before[0] == after[0] == "equal"
                    and (before[2] - before[1] >= context or closes) and after[2] - after[1] >= context):
                add.append((0 if not i1 else at[i1 - 1] + 1 if other[j1] in "])" else at[i1], other[j1:j2]))
        for pos, bracket in reversed(add):
            text = text[:pos] + bracket + text[pos:]
        b["block_content"] = text
    return blocks


def fix_false_captures(blocks, lines, tokens, least=3):
    """The main OCR can invent captures all over a block ('Rxg4' for 'Rf3', 'Txg4' for 'Tg4'), losing moves around them: a text block with at
    least `least` captures that the classic OCR does not read, where the latter reads no fewer moves, takes the classic text."""
    def moves_of(text):
        return [t[1].rstrip("!?+#") for t in tokens(text) if t[0] == "move"]
    for b in blocks:
        if b["block_label"] != "text":
            continue
        new = block_stream(lines, b["block_bbox"])[0].strip()
        mine, seen = moves_of(b["block_content"]), moves_of(new)
        invented = Counter(m for m in mine if "x" in m) - Counter(m for m in seen if "x" in m)
        if sum(invented.values()) >= least and len(seen) >= len(mine):
            b["block_content"] = new
    return blocks


def drop_echo(blocks, lines):
    """The OCR sometimes writes the moves of a variation twice, once before its '[': that first copy is removed when the classic OCR reads them once."""
    seen = "".join("".join(t for t, _ in ln["pieces"]) for ln in lines).replace(" ", "")
    for b in blocks:
        text = b.get("block_content") or ""
        for m in reversed(list(re.finditer(r"\[", text))):
            words = list(re.finditer(r"\S+", text[:m.start()]))
            after = " " + " ".join(text[m.end():].split()) + " "
            for i in range(max(0, len(words) - 16), len(words) - 3):  # the longest run of at least 4 words that is repeated
                run = [w[0] for w in words[i:]]
                if re.search(r"\d\.", " ".join(run)) and f" {' '.join(run)} " in after[:200] and seen.count("".join(run)) == 1:
                    text = text[:words[i].start()] + text[m.start():]
                    break
        if text:
            b["block_content"] = text


def add_orphans(blocks, lines, has_moves):
    """Add as a text block each classic-OCR line that lies inside no block of the main OCR and holds moves ('31.g4' printed above a
    diagram that the main OCR skipped). It goes before the text block under it in its column (reading order), else at the end."""
    boxes = [b["block_bbox"] for b in blocks]
    last = None  # box of the previous orphan line
    for ln in lines:
        text, chars = char_boxes([(t, b) for t, b in ln["pieces"]])
        chars = [c for c in chars if c]
        if not chars:
            continue
        x0, y0 = min(c[0] for c in chars), min(c[1] for c in chars)
        x1, y1 = max(c[2] for c in chars), max(c[3] for c in chars)
        # a line right under an orphan line, in its column, goes on the same paragraph: a reply without number ('Txf2' alone under '... 14.Rh1',
        # 'hxg6' inside the prose of '1.Cg6+! Le Cavalier / devient ouvre boite. hxg6 Maintenant que') would be lost otherwise
        # (the boxes of two lines often overlap by a pixel or two)
        follows = last and -(last[3] - last[1]) / 4 <= y0 - last[3] < (last[3] - last[1]) and x0 < last[2] and x1 > last[0]
        if not (has_moves(text) or follows):
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(b[0] - 4 <= cx <= b[2] + 4 and b[1] - 4 <= cy <= b[3] + 4 for b in boxes):
            continue
        new = {"block_label": "text", "block_bbox": [round(x0), round(y0), round(x1), round(y1)], "block_content": text.strip(), "orphan": True}
        last = [x0, y0, x1, y1]
        below = [(b["block_bbox"][1], i) for i, b in enumerate(blocks)
                 if b["block_label"] == "text" and b["block_content"].strip() and b["block_bbox"][1] > cy and b["block_bbox"][0] < x1 and b["block_bbox"][2] > x0]
        at = min(below)[1] if below else len(blocks)
        blocks.insert(at, new)
        boxes.insert(at, new["block_bbox"])
    return blocks


def merge_rects(boxes, pad=2):
    """Boxes of consecutive characters -> one rectangle [x, y, w, h] per text line (boxes on the same row are united)."""
    rows = []
    for b in boxes:
        for r in rows:
            if abs((r[1] + r[3]) / 2 - (b[1] + b[3]) / 2) < (r[3] - r[1]) * .6:
                r[:] = [min(r[0], b[0]), min(r[1], b[1]), max(r[2], b[2]), max(r[3], b[3])]
                break
        else:
            rows.append(list(b))
    return [[round(r[0] - pad), round(r[1] - pad), round(r[2] - r[0] + 2 * pad), round(r[3] - r[1] + 2 * pad)] for r in rows]


def move_rects_ocr(block_text, bbox, spans, lines):
    """Rectangles for each [start, end) span of block_text (the main OCR's text of the block at bbox), or None per span when the
    classic OCR does not read those characters. Needs 60 % of a span's characters aligned."""
    a = block_text.replace("\n", " ")
    b, boxes = block_stream(lines, bbox)
    if not b.strip():
        return [None] * len(spans)
    to_b = {}
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for i in range(blk.size):
            to_b[blk.a + i] = blk.b + i
    out = []
    for s, e in spans:
        hit = [boxes[to_b[i]] for i in range(s, e) if i in to_b and boxes[to_b[i]] is not None]
        out.append(merge_rects(hit) if len(hit) >= 0.6 * (e - s) and hit else None)
    return out


def move_rects_textlayer(words, spans):
    """Rectangles for spans of a text-layer line block whose words are [[start, end, x0, y0, x1, y1], ...] (offsets in the line
    text): a span's rectangle is cut proportionally inside the first and last word it touches."""
    out = []
    for s, e in spans:
        hit = []
        for ws, we, x0, y0, x1, y1 in words:
            if we <= s or ws >= e:
                continue
            w = max(we - ws, 1)
            hit.append([x0 + (x1 - x0) * (max(s, ws) - ws) / w, y0, x0 + (x1 - x0) * (min(e, we) - ws) / w, y1])
        out.append(merge_rects(hit) if hit else None)
    return out


def selfcheck():
    """python wordboxes.py --check : a text block the main OCR cut short is refilled from the classic OCR lines inside its box."""
    def blk(y, text):
        return {"block_label": "text", "block_bbox": [0, y, 600, y + 400], "block_content": text}
    full = "1.e4 c5 2.Cf3 e6 3.c3 Cf6 4.e5 Cd5 " * 6
    blocks = [blk(0, full), blk(500, full), blk(1000, full), blk(1500, "Voici une partie.")]
    line = lambda y, t: {"pieces": [(t, [10.0, y, 500.0, y + 20.0])]}
    lines = [line(1510, "Voici une partie."), line(1540, full[:200]), line(1570, full[200:])]
    piece = lambda x, y, t: {"pieces": [(t, [x, y, x + 100.0, y + 40.0])]}  # a word set 2 px higher stays at the end of its line
    assert block_stream([piece(400.0, 103.0, "16.d4"), piece(0.0, 105.0, "jouant")], [0, 90, 600, 160])[0] == "jouant 16.d4 "
    from moves import tokens
    lost = blk(0, "20.cxd5 Le problème reste entier. 21.Cxd7+-")
    assert fill_replies([lost], [line(10, "20.cxd5 Le problème reste entier."), line(60, "exd5 21.Cxd7+-")], tokens)[0]["block_content"].endswith("entier. exd5 21.Cxd7+-")
    lost = blk(0, "[13...Cxg4 14.Td1!+- ] 15.Tdg1 Le clouage")
    assert fill_letters([lost], [line(10, "[13...Cxg4 14.Tdg1!+- ] 15.Tdg1 Le clouage")], tokens)[0]["block_content"] == "[13...Cxg4 14.Tdg1!+- ] 15.Tdg1 Le clouage"
    same = blk(0, "1.e4 e5 2.Cf3 Cc6")
    assert fill_letters([same], [line(10, "1.e4 e5 2.Cf3 Cc6 3.Fb5")], tokens)[0]["block_content"] == "1.e4 e5 2.Cf3 Cc6"
    bad = blk(0, "11.Cf5+7...Fe7")
    assert fix_evaluations([bad], [line(10, "11.Cf5+- ] 7...Fe7")])[0]["block_content"] == "11.Cf5+- ] 7...Fe7"
    bad = blk(0, "1.e4 e5 2. Cf 3. Fc6")
    n = lambda t: len(re.findall(r"\d\.\s*\S\S", t))
    assert fix_cut_moves([bad], [line(10, "1.e4 e5 2.Cf3 Cc6 3.Fc4")], n)[0]["block_content"].endswith("3.Fc4")
    lost = blk(0, "rapidement. 13.Cd5 suite (2011 [7] 14.a4")
    assert fill_brackets([lost], [line(10, "rapidement. [ 13.Cd5 suite (2011 [7]] 14.a4")])[0]["block_content"] == "rapidement. [13.Cd5 suite (2011 [7]] 14.a4"
    first = blk(0, "27.Cxa7+ Rb7")
    assert fill_brackets([first], [line(10, "] 27.Cxa7+ Rb7")])[0]["block_content"] == "]27.Cxa7+ Rb7"
    last = blk(0, "email ICCF 2011 [7]")
    assert fill_brackets([last], [line(10, "email ICCF 2011 [7]]")])[0]["block_content"] == "email ICCF 2011 [7]]"
    assert [b["block_bbox"][1] for b in sparse_blocks(blocks)] == [1500]
    fill_sparse(blocks, lines)
    assert blocks[3]["block_content"].startswith("Voici une partie. 1.e4 c5") and blocks[0]["block_content"] == full  # others untouched
    short = [blk(0, "ab"), blk(500, "cd")]  # fewer than 3 text blocks: no baseline to compare with
    assert sparse_blocks(short) == []
    # a line of moves the main OCR gave no block at all ('31.g4' above a diagram) is added before the text block below it in its column
    mv = lambda t: bool(re.search(r"\d+\.+\s*[A-Za-z]", t))
    left = {"block_label": "text", "block_bbox": [0, 100, 400, 800], "block_content": "30.Tf2 a6"}
    right = {"block_label": "text", "block_bbox": [500, 300, 900, 700], "block_content": "Après avoir repoussé. 31...Cc8"}
    img = {"block_label": "chart", "block_bbox": [550, 120, 850, 280], "block_content": ""}
    page = [left, img, right]
    lines = [line(100, "31.g4"), line(130, "A41"), line(310, "Après avoir repoussé. 31...Cc8"), line(200, "1 2 3")]
    lines[0]["pieces"] = [("31.g4", [520.0, 40.0, 600.0, 70.0])]
    lines[1]["pieces"] = [("A41", [520.0, 10.0, 560.0, 30.0])]
    lines[2]["pieces"] = [("Après avoir repoussé. 31...Cc8", [510.0, 310.0, 890.0, 330.0])]
    lines[3]["pieces"] = [("1 2 3", [600.0, 200.0, 640.0, 220.0])]  # inside the chart: coordinates of a diagram
    add_orphans(page, lines, mv)
    assert [b["block_content"] for b in page] == ["30.Tf2 a6", "", "31.g4", "Après avoir repoussé. 31...Cc8"], [b["block_content"] for b in page]
    add_orphans(page, lines, mv)  # idempotent: the new block now covers its line
    assert len(page) == 4
    # the lines under an orphan line go on its paragraph, a reply without number inside the prose included ('hxg6' of Réseau de mat 2 p3)
    page = [{"block_label": "table", "block_bbox": [0, 0, 0, 0], "block_content": ""}]
    col = lambda y, t: {"pieces": [(t, [10.0, y, 400.0, y + 20.0])]}
    add_orphans(page, [col(100, "1.Cg6+! Le Cavalier"), col(125, "devient ouvre boite. hxg6 Maintenant"), col(150, "la colonne est ouverte"), col(400, "Texte loin")], mv)
    assert [b["block_content"] for b in page[1:]] == ["1.Cg6+! Le Cavalier", "devient ouvre boite. hxg6 Maintenant", "la colonne est ouverte"], page
    # a block with fewer moves than the classic OCR reads in its box takes that text and counts as text (a 'figure_title' caption holding moves)
    pairs = lambda t: len(re.findall(r"\d+\.+\s*[A-Za-z]", t))
    cap = {"block_label": "figure_title", "block_bbox": [800, 700, 1400, 840], "block_content": "Pas question de bouger le pion e3."}
    chart = {"block_label": "chart", "block_bbox": [1000, 390, 1300, 680], "block_content": ""}
    same = {"block_label": "text", "block_bbox": [100, 100, 700, 300], "block_content": "1.e4 e5 2.Cf3"}
    page = [chart, cap, same]
    lines = [{"pieces": [("Pas question de bouger le pion e3.", [810.0, 705.0, 1300.0, 725.0])]},
             {"pieces": [('"d". 56...fxe3 57.fxe3 Fg4 58.Rc7', [810.0, 760.0, 1300.0, 780.0])]},
             {"pieces": [("1.e4 e5 2.Cf3 Cc6", [110.0, 110.0, 600.0, 130.0])]},  # same number of numbered moves as the block: left alone
             {"pieces": [("56 57 58 coordinates", [1010.0, 420.0, 1200.0, 440.0])]}]  # inside a chart: never text
    fill_moves(page, lines, pairs)
    assert cap["block_label"] == "text" and "56...fxe3 57.fxe3 Fg4 58.Rc7" in cap["block_content"] and chart["block_content"] == ""
    assert same["block_content"] == "1.e4 e5 2.Cf3" and same["block_label"] == "text"
    cap2 = {"block_label": "figure_title", "block_bbox": [800, 900, 1400, 1000], "block_content": 'Idée. "d". 56...fxe3 57.fxe3 Fg4'}  # moves already read, wrong label
    note = {"block_label": "vision_footnote", "block_bbox": [800, 1100, 1400, 1200], "block_content": "Avec abandon noir."}
    fill_moves([cap2, note], [], pairs)
    assert cap2["block_label"] == "text" and note["block_label"] == "vision_footnote"  # a caption without moves stays a caption
    # printed coordinates tell the orientation of a diagram: ranks 8..1 downwards and files a..h rightwards = white at the bottom
    def coords(ranks_down, files_right):
        out = [{"pieces": [(str(r), [310.0, 40.0 + 36 * i, 320.0, 60.0 + 36 * i])]} for i, r in enumerate(ranks_down)]
        out += [{"pieces": [(c, [40.0 + 36 * i, 330.0, 52.0 + 36 * i, 345.0])]} for i, c in enumerate(files_right)]
        return out
    box = [0, 0, 330, 350]
    assert coordinate_flip(coords("87654321", "abcdefgh"), box) is False
    assert coordinate_flip(coords("12345678", "hgfedcba"), box) is True
    assert coordinate_flip(coords("87654321", "ab"), box) is False  # the ranks alone are enough
    assert coordinate_flip(coords("8", "a"), box) is None  # too little to tell
    assert coordinate_flip(coords("87654321", "hgfedcba"), box) is None  # contradicting: no guess
    noisy = coords("87654321", "ab") + [{"pieces": [("8", [150.0, 335.0, 160.0, 345.0])]}]  # an 8 at the bottom edge is a misread file, not a rank
    assert coordinate_flip(noisy, box) is False
    assert coordinate_flip(coords("12345678", "hgfedcba"), [500, 500, 800, 800]) is None  # coordinates of another figure
    # a following line whose box overlaps the one above by a pixel is still the same paragraph ('... en e4 ! Td8?!', AnalyseParties 3 p6)
    tight = []
    line = lambda y, t: {"pieces": [(t, [0.0, y, 290.0, y + 24.0])]}
    add_orphans(tight, [line(100.0, "13.Fe3 prendre pour"), line(123.0, "attaquer en e4 ! Td8?!")], lambda t: t.startswith("13."))
    assert len(tight) == 2, tight
    # a numbered White move lost between two Black moves is put back ('61.Rf5', AnalyseParties 2/6 p3)
    from moves import tokens
    lost = [{"block_label": "text", "block_bbox": [0, 0, 100, 100], "block_content": "60.Rf4 Cf6 Cg8 62.Re6"}]
    fill_replies(lost, [{"pieces": [("60.Rf4 Cf6 61.Rf5 Cg8 62.Re6", [1, 1, 90, 10])]}], tokens)
    assert lost[0]["block_content"] == "60.Rf4 Cf6 61.Rf5 Cg8 62.Re6", lost
    whole = "11.Fxf6 Cxe4 12.Cxe4 Dxe4 13.Fxe7"
    there = [{"block_label": "text", "block_bbox": [0, 0, 100, 100], "block_content": whole}]
    fill_replies(there, [{"pieces": [(whole, [1, 1, 90, 10])]}], tokens)
    assert there[0]["block_content"] == whole, there  # both captures read alike: nothing to add
    print("wordboxes self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        selfcheck(); sys.exit()
    for ln in Classic().lines(sys.argv[1])[:10]:
        echo = [{"block_content": "22.h4 bien. Dh3 23.f3 Txe3 24.Tae1 [22.Dd2 Dh3 23.f3 Txe3 24.Tae1 Txe1]"}]
    drop_echo(echo, [{"pieces": [("22.h4 bien.", None), ("[22.Dd2 Dh3 23.f3 Txe3 24.Tae1 Txe1]", None)]}])
    assert echo[0]["block_content"] == "22.h4 bien. [22.Dd2 Dh3 23.f3 Txe3 24.Tae1 Txe1]"
    bad = [{"block_label": "text", "block_bbox": [0, 0, 100, 100], "block_content": "6.Rxg4 7.Txg4+ 8.Rxg2"}]
    fix_false_captures(bad, [{"pieces": [("6.Rf3 7.Tf4+ 8.Rf2", [1, 1, 90, 10])]}], lambda t: [("move", w.split(".")[1]) for w in t.split()])
    assert bad[0]["block_content"] == "6.Rf3 7.Tf4+ 8.Rf2"
    lost = [{"block_label": "text", "block_bbox": [0, 0, 100, 100], "block_content": "voir la solution N 5...Tc1+ 6.Rd8"}]
    fill_brackets(lost, [{"pieces": [("voir la solutioN ] 5...Tc1+ 6.Rd8", [1, 1, 90, 10])]}])
    assert lost[0]["block_content"] == "voir la solution N] 5...Tc1+ 6.Rd8" or lost[0]["block_content"] == "voir la solution N ]5...Tc1+ 6.Rd8", lost
    print(char_boxes([(t, b) for t, b in ln["pieces"]])[0])
