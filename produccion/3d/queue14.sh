#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_campanas v" > /dev/null; do sleep 10; done
python3 produce.py long largo13 st_regalo st_orquesta st_galletitas st_navidad st_barrilete st_playa st_flores st_siesta seg_io_outro >> largo13.log 2>&1 && echo LONG_DONE >> largo13.log
