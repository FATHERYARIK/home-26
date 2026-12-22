#!/bin/zsh
cd -- "$(dirname "$0")" || exit 1
exec ../../.venv/bin/python light_scene.py
