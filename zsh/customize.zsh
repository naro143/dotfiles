# local customize
# do not track file

# disable flow control so that C-s does not freeze the terminal
[[ -o interactive && -t 0 ]] && stty -ixon
