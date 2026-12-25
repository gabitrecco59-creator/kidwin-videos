#!/bin/bash
cd /home/claude/wini3d
sleep 30
while pgrep -f "queue16.sh|produce.py seg st_chispa v|produce.py seg st_regalo h" > /dev/null; do sleep 10; done
python3 produce.py long largo15 st_torre st_circo st_volar st_escondite st_nieve st_barquito st_orquesta st_noche seg_io_outro >> largo15.log 2>&1 && echo LONG_DONE >> largo15.log
