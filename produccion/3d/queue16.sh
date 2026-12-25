#!/bin/bash
cd /home/claude/wini3d
while pgrep -f "produce.py seg st_regalo h" > /dev/null; do sleep 10; done
python3 produce.py seg st_chispa v 24 > log_ep28.txt 2>&1
