#!/bin/sh
cd "$(dirname "$0")" || exit 1
.venv/bin/python work/frame/regress.py work/frame/out_skip work/fenify-ft.pt > work/frame/regress_skip.txt
