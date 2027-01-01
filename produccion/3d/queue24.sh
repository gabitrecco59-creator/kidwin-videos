#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_shh v" > /dev/null; do sleep 10; done
python3 produce.py long largo22 st_hipo st_tesoro st_zanahoria st_colores st_dientes st_cumple st_lunares st_undia seg_io_outro >> largo22.log 2>&1 && echo LONG_DONE >> largo22.log
