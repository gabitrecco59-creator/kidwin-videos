#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_charcos v" > /dev/null; do sleep 10; done
python3 produce.py long largo08 seg_io_intro st_luna st_escondite st_burbujas st_pelota st_huevo st_carrera st_quien st_siesta seg_io_outro >> largo08.log 2>&1 && echo LONG_DONE >> largo08.log
