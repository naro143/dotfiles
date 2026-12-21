#!/bin/sh
[ -n "$TMUX_PANE" ] || exit 0
case $1 in
  done|error) tmux if -F -t "$TMUX_PANE" '#{E:@tab-viewing}' "set -p -t $TMUX_PANE @claude_state idle" "set -p -t $TMUX_PANE @claude_state $1" ;;
  '') tmux set -p -u -t "$TMUX_PANE" @claude_state ;;
  *) tmux set -p -t "$TMUX_PANE" @claude_state "$1" ;;
esac 2>/dev/null
exit 0
