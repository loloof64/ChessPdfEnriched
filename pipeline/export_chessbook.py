"""Page records of a .chessbook (schema/chessbook.md) from OCR-style blocks and replayed moves. Library, see make_chessbook_cli.py."""
from PIL import Image

KEEP = ("text", "paragraph_title", "header", "doc_title")  # block labels that carry book text
FIGURE = ("image", "chart", "seal")  # block labels that may hold a diagram (the OCR sometimes calls a board a seal)


def text_blocks(blocks):
    return [b for b in blocks if b["block_label"] in KEEP and b["block_content"].strip()]


def column_order(blocks):
    """Blocks in two-column reading order (left column top to bottom, then right) when the page has two columns, else unchanged.
    The OCR sometimes puts the top of the right column before the end of the left one, which cuts a line of moves in two.
    The columns are split at the middle of the text's own extent (the text is not always centred on the page)."""
    texts = [b for b in blocks if b["block_label"] == "text"]
    if len(texts) < 4:
        return blocks
    mid = (min(b["block_bbox"][0] for b in texts) + max(b["block_bbox"][2] for b in texts)) / 2
    right = lambda b: b["block_bbox"][0] >= mid - 20  # a block spanning both columns (title, header) counts as left: it comes first
    if sum(right(b) for b in texts) < 2 or sum(not right(b) and b["block_bbox"][2] < mid + 60 for b in texts) < 2:
        return blocks
    # what is printed across both columns below them (a conclusion box) comes after the right column, not between the two
    end = max(b["block_bbox"][3] for b in texts if right(b))
    foot = min((b["block_bbox"][1] for b in blocks if b["block_bbox"][1] >= end and b["block_bbox"][0] < mid - 100 and b["block_bbox"][2] > mid + 100), default=float("inf"))
    return sorted(blocks, key=lambda b: (b["block_bbox"][1] >= foot, right(b), b["block_bbox"][1]))


def joined_text(blocks):
    """The page text moves are read from: block texts in reading order, one space apart. A 'reference' block (a summary box) is blanked:
    same length, so that the offsets of the other blocks hold."""
    return " ".join(" " * len(b["block_content"]) if b.get("reference") else b["block_content"] for b in text_blocks(blocks))


def page_data(no, blocks, png, moves):
    """{page, width, height, blocks, moves, diagrams=[]}: each move is attached to the block holding its span."""
    tb = text_blocks(blocks)
    offs, o = [], 0
    for b in tb:
        offs.append((o, o + len(b["block_content"]))); o += len(b["block_content"]) + 1
    w, h = Image.open(png).size
    out_blocks = [{"id": f"p{no}_t{i + 1}", "bbox": [b["block_bbox"][0], b["block_bbox"][1], b["block_bbox"][2] - b["block_bbox"][0],
                   b["block_bbox"][3] - b["block_bbox"][1]], "text": b["block_content"], "moves": [], **({"style": b["style"]} if b.get("style") else {})} for i, b in enumerate(tb)]
    out_moves = []
    for m in moves:
        for i, (a, e) in enumerate(offs):
            if a <= m["span"][0] and m["span"][1] <= e:
                mid = f"p{no}_m{len(out_moves) + 1}"
                out_moves.append({"id": mid, "block": out_blocks[i]["id"], "span": [m["span"][0] - a, m["span"][1] - a], "raw": m["raw"],
                                  "san": m["san"], "uci": m.get("uci"), "fen": m["fen"], "ok": m["ok"], "variation_depth": m["depth"],
                                  **({"before": m["before"]} if m.get("before") else {})})
                out_blocks[i]["moves"].append(mid)
                break
    return {"page": no, "width": w, "height": h, "blocks": out_blocks, "moves": out_moves, "diagrams": []}


def build_tree(data):
    """Adds parent/game to every ok move and first_move to diagrams. A move's parent is the last move (in book order) whose
    resulting position is this move's 'before' position; no such move = root of a new game. Positions are compared on the
    first four FEN fields. ponytail: transpositions between unrelated games link them; no guessing beyond positions."""
    key = lambda fen: " ".join(fen.split()[:4])
    last, game = {}, {}
    for n in sorted(data):
        for m in data[n]["moves"]:
            if not m["ok"] or not m.get("before"):
                continue
            m["parent"] = last.get(key(m["before"]))
            m["game"] = game[m["parent"]] if m["parent"] else m["id"]
            game[m["id"]] = m["game"]
            last[key(m["fen"])] = m["id"]
        for d in data[n]["diagrams"]:
            if d.get("fen"):
                root = next((m for m in data[n]["moves"] if m["ok"] and m.get("before") and m["parent"] is None
                             and m["before"].split()[0] == d["fen"].split()[0]), None)
                if root:
                    d["first_move"] = root["id"]


def selfcheck():
    import chess
    def page(n, board, sans):  # sans: list of (san, depth); every move is played from `board` unless a tuple has a board
        ms = []
        for k, item in enumerate(sans):
            san, b = item if isinstance(item, tuple) else (item, board)
            b = b.copy(); before = b.fen(); b.push_san(san)
            ms.append({"id": f"p{n}_m{k + 1}", "ok": True, "fen": b.fen(), "before": before}); board = b
        return {"moves": ms, "diagrams": []}, board
    start = chess.Board()
    # (a) main line, (b) variation: c5 replaces e5 (same parent e4)
    p1, b = page(1, start, ["e4", "e5", "Nf3"])
    e4 = chess.Board(); e4.push_san("e4")
    p1["moves"].append({"id": "p1_m4", "ok": True, "before": e4.fen(), "fen": (lambda c: (c.push_san("c5"), c.fen())[1])(e4.copy())})
    build_tree({1: p1}); m = p1["moves"]
    assert [x["parent"] for x in m] == [None, "p1_m1", "p1_m2", "p1_m1"] and len({x["game"] for x in m}) == 1, m
    # (c) two games from the initial position on one page
    p, _ = page(1, start, ["e4", "e5"]); q, _ = page(1, start, ["e4", "e5"])
    for x in q["moves"]: x["id"] = x["id"].replace("m", "n")
    p["moves"] += q["moves"]; build_tree({1: p}); m = p["moves"]
    assert m[2]["parent"] is None and m[2]["game"] != m[0]["game"] and m[3]["parent"] == m[2]["id"], m
    # (d) page 2 continues page 1
    p1, b = page(1, start, ["e4", "e5"]); p2, _ = page(2, b, ["Nf3"]); build_tree({2: p2, 1: p1})
    assert p2["moves"][0]["parent"] == "p1_m2" and p2["moves"][0]["game"] == p1["moves"][0]["game"]
    # (e) illegal move: no keys, the next move (played from an unrelated position) starts a new game
    p1, _ = page(1, start, ["e4"]); other = chess.Board(); [other.push_san(x) for x in ("d4", "d5")]
    nxt, _ = page(1, other, ["c4"]); nxt["moves"][0]["id"] = "p1_m3"; bad = {"id": "p1_m2", "ok": False}
    p1["moves"] += [bad] + nxt["moves"]; build_tree({1: p1}); m = p1["moves"]
    assert "parent" not in bad and "game" not in bad and m[2]["parent"] is None and m[2]["game"] == "p1_m3", m
    # (f) diagram matching the first move's before gets first_move, another gets none
    p1, _ = page(1, start, ["e4"]); p1["diagrams"] = [{"fen": start.fen()}, {"fen": "8/8/8/8/8/8/8/K6k w - - 0 1"}]
    build_tree({1: p1}); assert p1["diagrams"][0]["first_move"] == "p1_m1" and "first_move" not in p1["diagrams"][1]


if __name__ == "__main__":
    selfcheck()
