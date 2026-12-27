#!/bin/bash
# 使い方: render_cut.sh <名前> <kR> <kG> <kB> <明るさ> <形 r|s>
cd /home/claude/gem/prod
if [ "$6" = "r" ]; then out="$1_r"; /home/claude/gem/gem $2 $3 $4 $out.raw 96 16 4 $5 1.3 0.94 2>/dev/null
else out="$1"; /home/claude/gem/gem $2 $3 $4 $out.raw 96 16 4 $5 1.3 1.0 1.0 2>/dev/null; fi
python3 -I /home/claude/gem/post.py $out.raw $out.png 96 16 1.4 0.7 >/dev/null && rm -f $out.raw
