#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_banio v" > /dev/null; do sleep 10; done
python3 produce.py long largo21 st_jardin st_torre st_regata st_shh st_pelota st_nueces st_playa st_barrilete seg_io_outro >> largo21.log 2>&1 && echo LONG_DONE >> largo21.log
