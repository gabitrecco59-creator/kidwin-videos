#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_nueces v" > /dev/null; do sleep 10; done
python3 produce.py long largo07 seg_io_intro st_playa st_charcos st_nieve st_hojas st_cumple st_nubi st_tren st_zanahoria seg_io_outro >> largo07.log 2>&1 && echo LONG_DONE >> largo07.log
