setopt auto_cd
setopt auto_pushd
setopt pushd_ignore_dups
setopt pushdminus

alias -g ...='../..'
alias -g ....='../../..'
alias -g .....='../../../..'
alias -g ......='../../../../..'

alias -- -='cd -'
alias 1='cd -'
alias 2='cd -2'
alias 3='cd -3'
alias 4='cd -4'
alias 5='cd -5'
alias 6='cd -6'
alias 7='cd -7'
alias 8='cd -8'
alias 9='cd -9'

autoload -Uz add-zsh-hook
update_terminal_cwd() {
  local url_path='' i ch hexch LC_CTYPE=C LC_COLLATE=C LC_ALL= LANG=
  for ((i = 1; i <= ${#PWD}; ++i)); do
    ch="$PWD[i]"
    if [[ "$ch" =~ [/._~A-Za-z0-9-] ]]; then
      url_path+="$ch"
    else
      printf -v hexch "%02X" "'$ch"
      url_path+="%$hexch"
    fi
  done
  printf '\e]7;%s\a' "file://$HOST$url_path"
}
add-zsh-hook precmd update_terminal_cwd

