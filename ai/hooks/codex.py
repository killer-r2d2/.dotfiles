#!/usr/bin/python3 -I
"""Codex command hook. Only import the installed workflow."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workflow import hook

print(json.dumps(hook(json.load(sys.stdin))))
