#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_paraguas v" > /dev/null; do sleep 10; done
python3 produce.py long largo17 st_tesoro st_hojas st_quien st_zanahoria st_playa st_barrilete st_siesta st_dientes seg_io_outro >> largo17.log 2>&1 && echo LONG_DONE >> largo17.log
