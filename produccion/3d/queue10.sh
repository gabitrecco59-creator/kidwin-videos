#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_luna v" > /dev/null; do sleep 10; done
python3 produce.py long largo09 st_barrilete st_flores st_playa st_charcos st_nueces st_estrellas st_volar st_noche seg_io_outro >> largo09.log 2>&1 && echo LONG_DONE >> largo09.log
