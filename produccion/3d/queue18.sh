#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_torre v" > /dev/null; do sleep 10; done
python3 produce.py long largo16 st_paraguas st_regata st_regalo st_burbujas st_huevo st_pelota st_nueces st_estrellas seg_io_outro >> largo16.log 2>&1 && echo LONG_DONE >> largo16.log
