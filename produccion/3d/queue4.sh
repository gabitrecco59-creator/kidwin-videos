#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_nieve" > /dev/null; do sleep 10; done
python3 produce.py long largo04 seg_io_intro st_hojas st_estrellas st_zanahoria st_quien seg_baile st_cumple st_carrera st_noche seg_io_outro >> largo04.log 2>&1 && echo LONG_DONE >> largo04.log
