#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
export XDG_SESSION_TYPE=x11
python3 main.py
