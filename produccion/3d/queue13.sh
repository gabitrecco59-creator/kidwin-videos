#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_muneco v" > /dev/null; do sleep 10; done
python3 produce.py long largo12 st_campanas st_galletitas st_navidad st_estrellas st_burbujas st_zanahoria st_nueces st_noche seg_io_outro >> largo12.log 2>&1 && echo LONG_DONE >> largo12.log
