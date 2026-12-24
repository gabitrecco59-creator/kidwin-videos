#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_regalo v" > /dev/null; do sleep 10; done
python3 produce.py long largo14 st_arcoiris st_chispa st_carrera st_picnic st_tren st_charcos st_cumple st_luna seg_io_outro >> largo14.log 2>&1 && echo LONG_DONE >> largo14.log
