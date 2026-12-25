"--- leader ---
" must be set before plugins are loaded
let g:mapleader = "\<Space>"

"--- basic ---
" move with j k l ; (left down up right), same as the arrows on the keyboard's Fn layer
" up/down move line in displayed lines
nnoremap j h
nnoremap k gj
nnoremap l gk
nnoremap ; l
xnoremap j h
xnoremap k j
xnoremap l k
xnoremap ; l
onoremap j h
onoremap k j
onoremap l k
onoremap ; l
nnoremap <down> gj
nnoremap <up> gk

"--- window ---
nnoremap s <Nop>

" move to window
nnoremap sj <C-w>h
nnoremap sk <C-w>j
nnoremap sl <C-w>k
nnoremap s; <C-w>l

" split window
nnoremap ss :<C-u>split<CR>
nnoremap sv :<C-u>vsplit<CR>

" close window
nnoremap sq :<C-u>q<CR>

"--- insert mode ---
inoremap jk <Esc>

" emacs basic keybind
imap <C-p> <Up>
imap <C-n> <Down>
imap <C-b> <Left>
imap <C-f> <Right>
imap <C-a> <C-o>:call <SID>home()<CR>
function! s:home()
  let start_column = col('.')
  normal! ^
  if col('.') == start_column
  ¦ normal! 0
  endif
  return ''
endfunction
imap <C-e> <End>
imap <C-d> <Del>

