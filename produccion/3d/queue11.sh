#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_flores v" > /dev/null; do sleep 10; done
python3 produce.py long largo10 st_navidad st_picnic st_nieve st_cumple st_tren st_luna st_escondite st_noche seg_io_outro >> largo10.log 2>&1 && echo LONG_DONE >> largo10.log
