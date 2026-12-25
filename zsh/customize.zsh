# local customize
# do not track file

# disable flow control so that C-s and C-q reach the application
[[ -o interactive && -t 0 ]] && stty -ixon
