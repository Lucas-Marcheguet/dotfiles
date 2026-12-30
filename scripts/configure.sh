#!/usr/bin/env bash
# What mise can't declare. Runs at the end of every install; each part checks before it acts.
set -uo pipefail
repo="$HOME/.dotfiles"
# The last folder is where `code` is on a Mac that never opened VS Code.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/snap/bin:$PATH:/Applications/Visual Studio Code.app/Contents/Resources/app/bin"
failed=()

as_root() { if [ "$(id -u)" = 0 ]; then "$@"; else sudo "$@"; fi; }
step() { local name="$1"; shift; echo "configure: $name"; "$@" || failed+=("$name"); }

# OpenCode calls Claude models through Claude Code, with its subscription.
claude_code() {
  command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash
}

codegraph_private() { codegraph telemetry off >/dev/null; }
openspec_private() { openspec config set telemetry.enabled false >/dev/null; }

projects_folder() { mkdir -p "$HOME/projects"; }

# Without ~/.gitconfig, `git config --global` (and `gh auth login`) write into the linked file of the repo.
own_gitconfig() { touch "$HOME/.gitconfig"; }

# The secrets hook of gitconfig needs Git 2.54: an older Git ignores it without a word.
git_is_recent() { [ "$(printf '2.54\n%s\n' "$(git --version | awk '{print $3}')" | sort -V | head -n 1)" = 2.54 ]; }
recent_git() {
  git_is_recent && return 0
  if [ "$(uname)" = Darwin ]; then
    brew upgrade git || return 1
  else
    # Added only when needed: a second declaration of the same PPA would stop apt.
    as_root add-apt-repository -y ppa:git-core/ppa &&
      as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq git || return 1
  fi
  hash -r
  git_is_recent && return 0
  echo "configure: $(git --version) is older than 2.54, commits are NOT checked for secrets" >&2
  return 1
}

# hk runs the checks of a project that has a hk.pkl, and does nothing in the others.
# It writes its hooks into ~/.gitconfig and needs Git 2.54.
hk_hooks() { hk install --global --mise; }

# The browser the Playwright MCP server drives. On Linux it also needs system libraries.
browser() {
  if [ "$(uname)" = Linux ]; then
    playwright-mcp install-browser --with-deps chromium
  else
    playwright-mcp install-browser chromium
  fi
}

docker_engine() {
  if [ "$(uname)" = Darwin ]; then
    mkdir -p ~/.docker/cli-plugins
    # Colima itself is started by the launchd agent of config.toml.
    ln -sfn /opt/homebrew/opt/docker-compose/bin/docker-compose ~/.docker/cli-plugins/docker-compose
  else
    # Not in config.toml: it would conflict with a Docker installed from docker.com.
    if ! command -v docker >/dev/null; then
      as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io docker-compose-v2 || return 1
    fi
    grep -qw docker <<<"$(id -nG "$(id -un)")" || as_root usermod -aG docker "$(id -un)"
  fi
}

vscode() {
  local settings="$HOME/.config/Code/User"
  [ "$(uname)" = Darwin ] && settings="$HOME/Library/Application Support/Code/User"
  mkdir -p "$settings"
  if [ -f "$settings/settings.json" ] && [ ! -L "$settings/settings.json" ]; then
    mv "$settings/settings.json" "$settings/settings.before-dotfiles-$(date +%Y%m%d-%H%M%S).json"
  fi
  ln -sfn "$repo/home/vscode/settings.json" "$settings/settings.json"
  local installed ext
  installed="$(code --list-extensions </dev/null | tr '[:upper:]' '[:lower:]')"
  while read -r ext; do
    # </dev/null: `code` must not read the rest of the list.
    grep -qxF "$ext" <<<"$installed" || code --install-extension "$ext" </dev/null || return 1
  done <"$repo/home/vscode/extensions.txt"
}

default_terminal() {
  [ "$(uname)" = Linux ] || return 0
  echo "ghostty_ghostty.desktop" >"$HOME/.config/xdg-terminals.list"
  as_root update-alternatives --install /usr/bin/x-terminal-emulator x-terminal-emulator /snap/bin/ghostty 60 &&
    as_root update-alternatives --set x-terminal-emulator /snap/bin/ghostty
}

# Ctrl+Alt+T is taken by the Ubuntu terminal: free it, then give it to ghostty.
terminal_shortcut() {
  [ "$(uname)" = Linux ] || return 0
  local keys=org.gnome.settings-daemon.plugins.media-keys
  local path=/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/dotfiles-terminal/
  local list
  gsettings set "$keys" terminal "[]"
  list="$(gsettings get "$keys" custom-keybindings)"
  case "$list" in
    *"$path"*) ;;
    "@as []" | "[]") gsettings set "$keys" custom-keybindings "['$path']" ;;
    *) gsettings set "$keys" custom-keybindings "${list%]}, '$path']" ;;
  esac
  gsettings set "$keys.custom-keybinding:$path" name "Terminal"
  gsettings set "$keys.custom-keybinding:$path" command "/snap/bin/ghostty"
  gsettings set "$keys.custom-keybinding:$path" binding "<Primary><Alt>t"
}

# macOS asks once to allow both in System Settings > Privacy & Security > Accessibility.
window_manager() {
  [ "$(uname)" = Darwin ] && [ -z "${CI:-}" ] || return 0
  pgrep -qx yabai || yabai --start-service || return 1
  pgrep -qx skhd || skhd --start-service
}

github_login() { gh auth status >/dev/null 2>&1 || gh auth login --web --git-protocol https </dev/tty; }
claude_login() { claude auth status >/dev/null 2>&1 || claude auth login </dev/tty; }

# `gh stack`, for stacked pull requests. Pinned: an extension is code that runs with the GitHub login.
gh_stack() {
  gh extension list 2>/dev/null | grep -q github/gh-stack && return 0
  if ! gh auth status >/dev/null 2>&1; then
    echo "configure: no GitHub login, gh-stack installed at the next run"
    return 0
  fi
  gh extension install github/gh-stack --pin v0.3.0
}

# Commits need a name: take it from the GitHub account.
git_identity() {
  [ -n "$(git config --global user.email)" ] && return 0
  gh auth status >/dev/null 2>&1 || return 0
  git config --file ~/.gitconfig user.name "$(gh api user --jq '.name // .login')"
  git config --file ~/.gitconfig user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
}

step "projects folder" projects_folder
step "machine gitconfig" own_gitconfig
step "git 2.54" recent_git
step "hk hooks" hk_hooks
step "claude code" claude_code
step "codegraph" codegraph_private
step "openspec" openspec_private
step "browser" browser
step "docker" docker_engine
if [ -n "${DOTFILES_DESKTOP:-}" ]; then
  step "vscode" vscode
  step "default terminal" default_terminal
  step "ctrl+alt+t" terminal_shortcut
  step "window manager" window_manager
fi
if (: </dev/tty) 2>/dev/null; then
  step "github login" github_login
  step "claude login" claude_login
else
  echo "configure: no terminal, logins skipped"
fi
step "gh stack" gh_stack
step "git identity" git_identity

if [ "${#failed[@]}" -gt 0 ]; then
  echo "configure: FAILED: ${failed[*]}" >&2
  exit 1
fi
