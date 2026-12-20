#!/bin/bash
# usage: scripts/run.sh run_ch15  -> runs scripts/run_ch15.m in Dynare/Octave inside run/, logs to outputs/<name>_log.txt
set -e
cd /home/claude/book_src
NAME=$1
cp dynare/*.mod run/ 2>/dev/null || true
cp scripts/*.m run/
cd run
rm -f *.csv
export DISPLAY=
timeout ${2:-280} octave --no-gui --eval "addpath('/usr/lib/dynare/matlab'); $NAME" > ../outputs/${NAME}_log.txt 2>&1 || echo "octave exit nonzero (see log)"
mv -f *.csv ../results/ 2>/dev/null || true
tail -3 ../outputs/${NAME}_log.txt
