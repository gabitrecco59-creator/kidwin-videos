#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_anionuevo v" > /dev/null; do sleep 10; done
python3 produce.py long largo19 st_sombreros st_flores st_nubi st_opuestos st_galletitas st_charcos st_luna st_anionuevo seg_io_outro >> largo19.log 2>&1 && echo LONG_DONE >> largo19.log
