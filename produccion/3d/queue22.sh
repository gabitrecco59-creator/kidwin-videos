#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_sombreros v" > /dev/null; do sleep 10; done
python3 produce.py long largo20 st_somos10 st_volar st_escondite st_banio st_orquesta st_huevo st_barquito st_estrellas seg_io_outro >> largo20.log 2>&1 && echo LONG_DONE >> largo20.log
