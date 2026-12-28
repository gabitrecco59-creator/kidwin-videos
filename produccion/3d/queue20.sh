#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_tesoro v" > /dev/null; do sleep 10; done
python3 produce.py long largo18 st_lunares st_arcoiris st_carrera st_picnic st_tren st_cumple st_chispa st_undia seg_io_outro >> largo18.log 2>&1 && echo LONG_DONE >> largo18.log
