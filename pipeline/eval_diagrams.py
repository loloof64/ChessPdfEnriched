"""Measure the diagram reader on diagrams whose position is known.

    .venv/bin/python eval_diagrams.py --build     # collect the truth (images + FEN) from the delivered chessbooks into truth/
    .venv/bin/python eval_diagrams.py             # read them all, print what is wrong and what changed since the last run

Truth = a diagram whose reading is a position of the book's own game (`matches_move`) or a hand-checked one (HAND in finetune_real.py).
Pure vision: no game positions to snap to, orientation taken from the truth (it is measured elsewhere). Run from pipeline/."""
import argparse
import io
import json
import zipfile
from pathlib import Path

import chess
from PIL import Image

TRUTH = Path(__file__).parent / "truth"


def build(books_dir):
    from finetune_real import HAND
    TRUTH.mkdir(exist_ok=True)
    rows = {}
    for f in sorted(Path(books_dir).glob("**/*.chessbook")):
        z = zipfile.ZipFile(f)
        for name in z.namelist():
            if not (name.startswith("pages/p") and name.endswith(".json")):
                continue
            for d in json.loads(z.read(name))["diagrams"]:
                hand = HAND.get((f.stem, d["id"]))
                if d["fen"] and (hand or d.get("matches_move")):
                    key = f"{f.stem}__{d['id']}"
                    Image.open(io.BytesIO(z.read(d["image"]))).convert("RGB").save(TRUTH / f"{key}.png")
                    rows[key] = {"fen": hand or d["fen"].split()[0], "flipped": bool(d.get("flipped")), "hand": bool(hand)}
    (TRUTH / "truth.json").write_text(json.dumps(rows, indent=1))
    print(len(rows), "diagrams,", sum(r["hand"] for r in rows.values()), "hand-checked, saved in", TRUTH)


def wrong(a, b):
    return sum(a.piece_at(s) != b.piece_at(s) for s in chess.SQUARES)


def _init(weights, base_weights):
    global M, MODEL, BASE
    import torch
    import make_chessbook_cli as M
    import autocrop
    autocrop.CACHE_DIR = TRUTH / "autocrop_cache"  # the board search is the slow part (~5 s) and deterministic: only the first run pays
    torch.set_num_threads(1)
    MODEL, BASE = M.load_models(weights, base_weights)


def _read(args):
    key, flipped = args
    r = M.read_diagram(MODEL, M.onwhite(Image.open(TRUTH / f"{key}.png")), base=BASE, flip=flipped)
    return key, (r[0].board_fen() if r else None)


def run(weights, base_weights, jobs):
    import multiprocessing as mp
    truth = json.loads((TRUTH / "truth.json").read_text())
    with mp.get_context("spawn").Pool(jobs, _init, (weights, base_weights)) as pool:  # (the autocrop is CPU-bound: ~5 s a diagram alone)
        out = dict(pool.map(_read, [(k, t["flipped"]) for k, t in truth.items()], chunksize=4))
    last = TRUTH / "last.json"
    prev = json.loads(last.read_text()) if last.exists() else {}
    from plausibility import add_missing_king  # (the reader gives a one-army diagram the other king on purpose: the truth gets it too)
    err = {k: (wrong(chess.Board(o + " w - - 0 1"), add_missing_king(chess.Board(truth[k]["fen"] + " w - - 0 1"))) if o else 64) for k, o in out.items()}
    for k in sorted(out):
        if k in prev and prev[k] != out[k]:
            was = not wrong(chess.Board(prev[k] + " w - - 0 1"), add_missing_king(chess.Board(truth[k]["fen"] + " w - - 0 1"))) if prev[k] else False
            print(("BROKEN " if was else "CHANGED" if err[k] else "FIXED  "), k, f"({err[k]} squares wrong)")
    for k in sorted(err):
        if err[k]:
            print("wrong  ", k, f"{err[k]} squares")
    n = sum(1 for e in err.values() if e)
    print(f"TOTAL {len(out)} diagrams, {n} wrong ({sum(err.values())} squares)")
    last.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--books", default=str(Path.home() / "Documents/Echecs/chessbooks"))
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--weights", default="work/fenify-ft.pt")
    ap.add_argument("--base-weights", default="work/fenify-base.pt")
    a = ap.parse_args()
    build(a.books) if a.build else run(a.weights, a.base_weights, a.jobs)
