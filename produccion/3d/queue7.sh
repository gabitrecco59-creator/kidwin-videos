#!/bin/bash
cd /home/claude/wini3d
while ! grep -q LONG_DONE largo06.log; do sleep 10; done
rm -f out/largo06.mp4 out/st_nueces_h.mp4 out/st_nueces_h.wav out/st_nueces_h_c01.mp4 out/st_nueces_h_c02.mp4 out/st_nueces_h_c03.mp4
python3 produce.py long largo06 seg_io_intro st_nueces st_siesta st_pelota st_estrellas st_volar st_quien st_carrera st_noche seg_io_outro >> largo06b.log 2>&1 && echo LONG_DONE >> largo06b.log
