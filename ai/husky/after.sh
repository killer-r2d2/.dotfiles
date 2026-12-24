# Sourced by Husky 9 in the dispatcher shell, before it starts the project script.
# The child runs in a separate shell. Only validate after a successful return.
if [ "${HUSKY-}" != 0 ]; then
    case "${0##*/}" in
        pre-commit|commit-msg)
            # In a pipeline the shell resets traps before running the builtin.
            if printf '%s\n' "$(trap)" | /usr/bin/grep -Eq ' (0|EXIT)$'; then
                # Keep an existing user exit trap intact.
                "$HOME/.config/ai/workflow.py" "${0##*/}" "$@" || exit "$?"
            else
                trap 'if [ "$?" -eq 0 ]; then "$HOME/.config/ai/workflow.py" "${0##*/}" "$@" || exit "$?"; fi' 0
            fi
            ;;
    esac
fi
