#!/bin/bash
cd /home/claude/wini3d
python3 produce.py long largo03 seg_io_intro st_zanahoria st_nieve st_pelota seg_baile st_nubi seg_contar st_volar st_noche seg_io_outro >> largo03.log 2>&1 && echo LONG_DONE >> largo03.log
python3 produce.py seg st_zanahoria v 24 >> ep16.log 2>&1 && echo SHORT_DONE >> ep16.log
