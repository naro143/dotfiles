#!/bin/sh
[ -n "$1" ] && cd "$1" 2>/dev/null || exit 0
top=$(git rev-parse --show-toplevel 2>/dev/null)
if [ -z "$top" ]; then
  case $1 in
    "$HOME"*) printf '~%s\n' "${1#"$HOME"}" ;;
    *) printf '%s\n' "$1" ;;
  esac
  exit 0
fi
branch=$(git branch --show-current 2>/dev/null)
[ -n "$branch" ] || branch=$(git rev-parse --short HEAD 2>/dev/null)
printf '%s (%s)\n' "${top##*/}" "$branch"
