#!/bin/sh
prog='
def bar($p): ($p / 10 | floor) as $n | ("▰" * $n // "") + ("▱" * (10 - $n) // "");
def win($k; $n; $f; $next):
  .rate_limits[$k] // empty
  | select(.resets_at > now and .used_percentage != null)
  | (.used_percentage | floor) as $p
  | .resets_at as $r
  | {$n, $p, $r,
     t: "\($n) \(bar($p)) \($p)% ~\($r | strflocaltime($f))",
     a: "\($n) \(bar(0)) 0%\(if $next then " ~\($r + $next | strflocaltime($f))" else "" end)"};
[win("five_hour"; "5h"; "%H:%M"; null), win("seven_day"; "7d"; "%m/%d %H:%M"; 604800)] as $w
| ("set -- " + ([$w[] | "if", "-F", "#{||:#{e|<:#{@claude_\(.n)_reset},\(.r)},#{&&:#{e|==:#{@claude_\(.n)_reset},\(.r)},#{e|<:#{@claude_\(.n)_pct},\(.p)}}}", "set -g @claude_\(.n) \u0027\(.t)\u0027 ; set -g @claude_\(.n)_pct \(.p) ; set -g @claude_\(.n)_reset \(.r) ; set -g @claude_\(.n)_after \u0027\(.a)\u0027", ";"] | @sh)),
  @sh "usage=\([$w[] | if .p >= 80 then "#[reverse]\(.t)#[noreverse]" else .t end] | join(" / "))",
  @sh "ctx=\(.context_window.used_percentage | if . == null then "" else "ctx \(floor)%" end)"
'
eval "$(jq -r "$prog")"
[ -n "$TMUX" ] && out=$(tmux "$@" display -p '#{E:@status-usage}' 2>/dev/null) && [ -n "$out" ] && usage=$out
e=$(printf '\033')
printf '%s\n' "$usage${usage:+${ctx:+ | }}$ctx" | sed "s/#\[reverse\]/$e[7m/g; s/#\[noreverse\]/$e[27m/g"
