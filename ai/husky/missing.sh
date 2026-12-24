#!/bin/sh
# Configured Git hooks run before the hooks directory. Only fill Husky gaps.
set -eu
[ "${HUSKY-}" != 0 ] || exit 0
event=$1
shift
case "$event" in pre-commit|commit-msg) ;; *) exit 2 ;; esac
hooks=$(/usr/bin/git config --path --get core.hooksPath) || exit 0
hooks=${hooks%/}
case "$hooks" in
    .husky/_|*/.husky/_)
        # With an existing project hook, Husky loads our user init file instead.
        if [ -f "${hooks%/_}/$event" ] && [ -x "$hooks/$event" ]; then
            exit 0
        fi
        ;;
    .husky|*/.husky) ;; # Older Husky layouts lack the v9 init script.
    *) exit 0 ;;
esac
exec "$HOME/.config/ai/workflow.py" "$event" "$@"
