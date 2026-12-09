# mise shims, for every zsh (scripts, agents, non-interactive).
# Interactive env vars still come from `mise activate zsh` in .zshrc.
_mise_shims="$HOME/.local/share/mise/shims"
if [ -d "$_mise_shims" ]; then
  case ":$PATH:" in
    *":$_mise_shims:"*) ;;
    *) export PATH="$_mise_shims:$PATH" ;;
  esac
fi
unset _mise_shims
