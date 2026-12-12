#!/bin/bash
cd /home/claude/wini3d
python3 produce.py long largo01 seg_io_intro st_huevo st_pelota st_quien st_nubi seg_baile seg_contar st_cumple st_noche seg_io_outro >> largo01.log 2>&1 && echo LONG_DONE >> largo01.log
python3 produce.py seg st_pelota v 24 >> ep14.log 2>&1 && echo SHORT_DONE >> ep14.log
