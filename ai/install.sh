#!/bin/zsh -f
set -eu
exec /usr/bin/python3 -I "${0:A:h}/install.py" "$@"
