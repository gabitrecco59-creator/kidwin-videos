#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_hojas" > /dev/null; do sleep 10; done
python3 produce.py long largo05 seg_io_intro st_tren st_burbujas st_huevo st_nubi seg_baile seg_contar st_zanahoria st_noche seg_io_outro >> largo05.log 2>&1 && echo LONG_DONE >> largo05.log
