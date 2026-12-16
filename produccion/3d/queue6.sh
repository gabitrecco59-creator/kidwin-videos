#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_estrellas" > /dev/null; do sleep 10; done
python3 produce.py long largo06 seg_io_intro st_nueces st_siesta st_pelota st_estrellas st_volar st_quien st_carrera st_noche seg_io_outro >> largo06.log 2>&1 && echo LONG_DONE >> largo06.log
