#!/bin/bash
cd /home/claude/wini3d
python3 produce.py long largo02 seg_io_intro st_volar st_carrera st_huevo seg_baile st_quien st_cumple seg_contar st_noche seg_io_outro >> largo02.log 2>&1 && echo LONG_DONE >> largo02.log
python3 produce.py seg st_nubi v 24 >> ep15.log 2>&1 && echo SHORT_DONE >> ep15.log
