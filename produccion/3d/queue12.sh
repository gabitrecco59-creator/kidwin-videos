#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_navidad v" > /dev/null; do sleep 10; done
python3 produce.py long largo11 st_barquito st_muneco st_navidad st_hojas st_quien st_carrera st_siesta st_noche seg_io_outro >> largo11.log 2>&1 && echo LONG_DONE >> largo11.log
