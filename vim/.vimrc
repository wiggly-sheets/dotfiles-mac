set nocompatible

call plug#begin()

Plug 'tpope/vim-sensible'
Plug 'sheerun/vim-polyglot'

" Appearance
Plug 'ghifarit53/tokyonight-vim'

" Editing
Plug 'tpope/vim-surround'
Plug 'tpope/vim-repeat'
Plug 'tpope/vim-commentary'
Plug 'tpope/vim-unimpaired'

" Convenience
Plug 'tpope/vim-vinegar'
Plug 'tpope/vim-eunuch'
Plug 'romainl/vim-cool'
Plug 'tpope/vim-sleuth'

call plug#end()

set termguicolors

let g:tokyonight_style = 'night' " available: night, stormlet g:tokyonight_enable_italic = 1

colorscheme tokyonight

" Editing
set expandtab
set shiftwidth=4
set tabstop=4
set nowrap

" Quality of life
set undofile
set splitbelow
set splitright

" Search
set ignorecase
set smartcase
set hlsearch
