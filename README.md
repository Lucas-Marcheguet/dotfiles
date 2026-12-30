# dotfiles

The idea is to spend the least amount of time configuring my tools (which are always the same) and also think about the best way to use AI and agentic coding without losing the soul of my projects. [mise](https://mise.jdx.dev) installs and configures everything.

## Install

The same command installs and updates.

Tools that mise installs from a version number wait one week after a release before they reach the machine.

### macOS

```bash
curl -fsSL https://mise.run | sh && ~/.local/bin/mise -E desktop bootstrap \
  --from https://github.com/Lucas-Marcheguet/dotfiles.git \
  --from-dir ~/.dotfiles --config-dir .config/mise --save-env --force-dotfiles --update
```

### Ubuntu

Install `curl` and `git`, then run the macOS command.

```bash
sudo apt update && sudo apt install -y curl git
```

On a server, remove `-E desktop` and `--save-env` from the command.

### Windows 11

Run this in PowerShell.

```powershell
irm https://raw.githubusercontent.com/Lucas-Marcheguet/dotfiles/main/install.ps1 | iex
```

The script installs the Windows apps and Ubuntu in WSL, then runs the Linux install there. If `Ubuntu-26.04` already has a user, the script keeps that user and `/etc/wsl.conf`. `sudo` may then ask for your password.

### Work machine

Use `-E desktop,work` instead of `-E desktop`. On Windows, run `$env:DOTFILES_WORK = 1` before the command.

### Files it replaces

The install replaces existing files and saves a copy of each in `~/.local/state/mise/dotfiles-backups`. It renames old VS Code settings and leaves them in the same folder. On Windows, it saves a dated copy of the Windows Terminal settings next to them.

It saves no copy of OpenCode's `AGENTS.md`, or of a skill with the same name as one in this repo.

## After the first install

1. Open a new terminal.
2. In OpenCode, run `/connect` and choose **Claude Agent** to use your Claude subscription.
3. On macOS, allow yabai, skhd and ghostty in System Settings > Privacy & Security > Accessibility.

The install asks for the administrator password, the GitHub login and the Claude login.

## What you get

| | Ubuntu | macOS | Windows |
| --- | --- | --- | --- |
| Terminal, on ctrl + alt + t | ghostty | ghostty | Windows Terminal, opening Ubuntu |
| Shell | zsh, starship, autocompletion, fzf | same | same, in WSL |
| Command line | bat, ripgrep, fd, delta, lazygit, gh, git aliases | same | same, in WSL |
| Languages | nodejs, python and uv, rust, gcc, flutter | same, with clang for gcc | same, in WSL |
| Deployment | firebase, vercel | same | same, in WSL |
| Docker | Docker Engine | Colima, started at login | Docker Engine, in WSL |
| Window manager | | yabai, skhd | |
| Apps | vscode with extensions and settings, bruno | same | same |
| AI | OpenCode, with the skills and tools below | same | same, in WSL |

On macOS, ghostty starts at login with no window, so that ctrl + alt + t works.

The install creates `~/projects`. An Intel Mac gets no Docker, zsh plugins, yabai or skhd, because mise can't install brew packages there.

Before each commit, gitleaks checks the staged changes for secrets. This needs Git 2.54. When Git is older, the install adds the `git-core` PPA on Ubuntu, or upgrades Homebrew's Git on macOS.

The install also adds the [hk](https://hk.jdx.dev) hooks for all repositories. They run only in a project that has a `hk.pkl`.
Before each push, `deps-check` lists the dependencies of the project with their known vulnerabilities. Only malware stops the push. Run `deps-check` in a project's CI to fail on any vulnerability. To accept one, add it to `osv-scanner.toml` with a reason.

## AI

A skill tells the agent how to work. A tool returns facts. The agent and I use the same ones.

I work in OpenCode. I install Claude Code only so that OpenCode can use my Claude subscription.

### Tools

| Tool | What it does |
| --- | --- |
| `codegraph` | Finds where code is defined, who calls it and what it calls. Command and MCP server |
| `playwright` (MCP) | Opens a page in a real browser, clicks and takes screenshots |
| `excalidraw` (MCP) | Draws a diagram in my browser |
| `gh stack` | Manages stacked pull requests |
| `openspec` | Keeps the specs of a project and the changes to them |
| `sara` | Links specs to the decisions that justify them, and finds broken links |
| `adr-check` | Finds a spec without a header, or a decision that is not accepted |
| `ruff` | Lints and formats Python |
| `gitleaks` | Looks for secrets in the code |
| `hk` | Runs the checks of a project's `hk.pkl` at each commit |
| `osv-scanner` | Looks for vulnerable dependencies |
| `deps-check` | Lists the dependencies, their version and the result of `osv-scanner` |

The install downloads Chromium for Playwright, a few hundred MB. Chromium runs headless on a machine with no screen.

The [Excalidraw server](https://github.com/yctimlin/mcp_excalidraw) (MIT) starts only when I ask for a drawing. It listens on http://127.0.0.1:3031. OpenCode calls its tools through code mode, so it does not send every tool definition with every request. OpenCode blocks uploads to excalidraw.com.

### Skills

Each folder in `agents/skills` is a skill. The install copies them to `~/.config/opencode/skills`. It never deletes a skill there, so delete removed skills by hand.

[References and inspirations](#references-and-inspirations) gives the source and license of each skill.

Some skills run code or need more than OpenCode:

- `gh-stack` needs the `gh stack` extension, which the install adds after the GitHub login. Stacked pull requests are a GitHub preview. All branches of a stack must be in one repository, so forks don't work.
- `impeccable` downloads its engine to `~/.impeccable/bin` on first use and checks its SHA-256. It also checks for updates, and may ask once to share usage data.
- `design-taste-frontend` runs Node scripts. Its visual review needs Chrome, Edge or Chromium. Set `CHROME_PATH` if it finds no browser.

### Skills per project

The global rules name three skills. The agent runs `deslop` on its diff before it commits, commits with `git-commit`, and uses `gh-stack` for work in several parts.

In `<project>/AGENTS.md`, write **when** to load a skill. OpenCode reads this file after the global one.

```markdown
## Skills

- Before you edit a file in `src/ui/`, load `impeccable`.
```

In `<project>/.opencode/opencode.jsonc`, choose **which** skills are available. The project's rules override the global ones. The bans in the global `policies` stay: a project cannot override them.

```jsonc
{
  "permissions": [
    { "action": "skill", "resource": "impeccable", "effect": "allow" },
    { "action": "skill", "resource": "design-taste-frontend", "effect": "deny" }
  ]
}
```

`impeccable` stays off until a project allows it. Type `@<skill-name>` to load an available skill once.

### Specs per project

For a feature or a behavior change, the agent uses [OpenSpec](https://github.com/Fission-AI/OpenSpec) (MIT) instead of the brainstorming and planning skills of Superpowers. It skips OpenSpec for a small fix.

Set up each project once, from its folder:

```bash
spec-init
```

It adds `openspec/`, the OpenSpec skills in `.agents/skills/`, `docs/adr/` and `sara.toml`. It keeps the files that are there, so you can run it again. It runs `openspec init` with `--scope project`: without it, the skills go to `~/.agents/skills/` and every project on the machine gets them. The install turns OpenSpec's telemetry off.

A decision that outlives its change gets an ADR in `docs/adr/`, in the short [MADR](https://adr.github.io/madr/) format. A spec names the decisions that justify it in its header. [SARA](https://github.com/cledouarec/sara) (Apache 2.0) follows these links. The agent creates an ADR as `proposed`, and I accept it. [`docs/adr/README.md`](templates/spec-project/docs/adr/README.md), added to each project, gives the formats.

```bash
sara check && adr-check
sara query ADR-0001 --format mermaid
```

### Plugins

OpenCode downloads [Superpowers](https://github.com/obra/superpowers) by Jesse Vincent (MIT), which adds 15 workflow skills. [opencode.jsonc](agents/opencode.jsonc) pins its version and turns off five of them. OpenSpec replaces `brainstorming`, `writing-plans`, `executing-plans` and `subagent-driven-development`. `test-driven-development` forces a test first on every change, and `tdd` does it on request.

The OpenCode extension for VS Code runs this same OpenCode in a terminal, so it has the same skills, plugins and MCP servers. The Claude extension has its own.

### Feature board

`scripts/board.py` writes the list of MCP servers, plugins and skills at the end of `agents/AGENTS.md`. Run it after you add or remove one. The list leaves out the skills that the global config turns off.

### Rules

- `agents/AGENTS.md` holds the agent's rules.
- The agent commits without asking. For work in several parts, it creates a stack of branches with `gh stack` and opens draft pull requests.
- A commit message is one line of 72 characters at most, with no `Co-Authored-By`.
- The agent writes each pull request description, then edits it with the `unslop` skill.
- Only I merge, and only I run `git push`. The agent pushes its stacks with `gh stack`.
- OpenCode's blocks match the text of a command, so also protect `main` on GitHub.
- After it changes a file, the agent replies in ASD-STE100 Simplified Technical English.
- I review every change by hand.

To stop the agent from committing in one project, add this to its `.opencode/opencode.jsonc`. The second rule covers `git -C <folder> commit`. The third covers `git c`, an alias in [gitconfig](home/gitconfig).

```jsonc
{
  "permissions": [
    { "action": "shell", "resource": "git commit *", "effect": "deny" },
    { "action": "shell", "resource": "git -* commit *", "effect": "deny" },
    { "action": "shell", "resource": "git c *", "effect": "deny" }
  ]
}
```

## References and inspirations

Each source link points to the version in this repo. The "Draws on" column lists what the skill or its project names as a reference.

| Skill | Source | Draws on | License |
| --- | --- | --- | --- |
| [`technical-writing`](agents/skills/technical-writing/SKILL.md) | [pstack](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/technical-writing) | [Diátaxis](https://diataxis.fr/), the [Google developer documentation style guide](https://developers.google.com/style), [ASD-STE100](https://www.asd-ste100.org/) and Global English | [MIT](agents/skills/pstack-LICENSE) |
| [`rust-best-practices`](agents/skills/rust-best-practices/SKILL.md) | [apollographql/skills](https://github.com/apollographql/skills/tree/7bb6475737811c4e20d6cee177d582b091ad44e0/skills/rust-best-practices) | Apollo's [Rust Best Practices Handbook](https://github.com/apollographql/rust-best-practices). It cites Martin Fowler's [Refactoring](https://martinfowler.com/books/refactoring.html), The Pragmatic Programmer, [Sandi Metz](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction) and [Rust Atomics and Locks](https://marabos.nl/atomics/) | [MIT](agents/skills/rust-best-practices-LICENSE) |
| [`semantic-html`](agents/skills/semantic-html/SKILL.md) | [schalkneethling/webdev-agent-skills](https://github.com/schalkneethling/webdev-agent-skills/tree/85710096f476abb8910033f53667f153fa8062ff/semantic-html) | The [HTML standard](https://html.spec.whatwg.org/) and [ARIA on MDN](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA) | [MIT](agents/skills/semantic-html-LICENSE) |
| [`uv`](agents/skills/uv/SKILL.md) | [astral-sh/claude-code-plugins](https://github.com/astral-sh/claude-code-plugins/tree/5909ea5a409ca1c5cd089c5129fcd0c3467cf67f/plugins/astral/skills/uv) | The [uv documentation](https://docs.astral.sh/uv/) | [MIT](agents/skills/astral-LICENSE) |
| [`ruff`](agents/skills/ruff/SKILL.md) | [astral-sh/claude-code-plugins](https://github.com/astral-sh/claude-code-plugins/tree/5909ea5a409ca1c5cd089c5129fcd0c3467cf67f/plugins/astral/skills/ruff) | The [Ruff documentation](https://docs.astral.sh/ruff/) | [MIT](agents/skills/astral-LICENSE) |
| [`git-commit`](agents/skills/git-commit/SKILL.md) | [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/git-commit) | [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) and the commit types of [commitlint](https://github.com/conventional-changelog/commitlint/tree/master/%40commitlint/config-conventional), from the Angular convention | [MIT](agents/skills/git-commit-LICENSE) |
| [`gh-stack`](agents/skills/gh-stack/SKILL.md) | [github/gh-stack](https://github.com/github/gh-stack/tree/80b6d6e910cc1b7eaa26b961d7721ade21084fed/skills/gh-stack) | The `gh stack` extension of the [GitHub CLI](https://cli.github.com/) | [MIT](agents/skills/gh-stack-LICENSE) |
| [`deslop`](agents/skills/deslop/SKILL.md) | [Cursor team kit](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/cursor-team-kit/skills/deslop) | None named | [MIT](agents/skills/deslop-LICENSE) |
| [`design-taste-frontend`](agents/skills/design-taste-frontend/SKILL.md) | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill/releases/tag/v2.6.0), compact 2.6.0 release | None named | [MIT](agents/skills/design-taste-frontend-LICENSE) |
| [`impeccable`](agents/skills/impeccable/SKILL.md) | [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.opencode/skills/impeccable) | Anthropic's [frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) skill. Its iOS and Android rules come from ehmo's [platform-design-skills](https://github.com/ehmo/platform-design-skills) | [Apache 2.0](agents/skills/impeccable-LICENSE), [notice](agents/skills/impeccable-NOTICE.md) |
| [`unslop-visuel`](agents/skills/unslop-visuel/SKILL.md) | Mine | Rules rewritten from [mshumer/unslop](https://github.com/mshumer/unslop), [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) and [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) |  |

### Principles from pstack

[pstack](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack) by [poteto](https://x.com/poteto) provides these 23 principles ([MIT](agents/skills/pstack-LICENSE)).

[attack-the-premise](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-attack-the-premise), [boundary-discipline](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-boundary-discipline), [build-the-lever](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-build-the-lever), [encode-lessons-in-structure](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-encode-lessons-in-structure), [exhaust-the-design-space](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-exhaust-the-design-space), [experience-first](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-experience-first), [explain-the-number](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-explain-the-number), [fix-root-causes](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-fix-root-causes), [foundational-thinking](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-foundational-thinking), [guard-the-context-window](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-guard-the-context-window), [laziness-protocol](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-laziness-protocol), [make-operations-idempotent](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-make-operations-idempotent), [migrate-callers-then-delete-legacy-apis](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-migrate-callers-then-delete-legacy-apis), [minimize-reader-load](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-minimize-reader-load), [model-the-domain](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-model-the-domain), [outcome-oriented-execution](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-outcome-oriented-execution), [prove-it-works](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-prove-it-works), [redesign-from-first-principles](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-redesign-from-first-principles), [separate-before-serializing-shared-state](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-separate-before-serializing-shared-state), [sequence-verifiable-units](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-sequence-verifiable-units), [subtract-before-you-add](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-subtract-before-you-add), [test-behavior-not-implementation](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-test-behavior-not-implementation), [type-system-discipline](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/principle-type-system-discipline).

### Other skills from pstack

These 14 skills and `technical-writing` come from pstack too, under the same license. I left out the skills that need Cursor.

[architect](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/architect), [benchmark-checklist](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/benchmark-checklist), [blast-radius](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/blast-radius), [bro](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/bro), [correct](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/correct), [in-your-own-words](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/in-your-own-words), [ketchup](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/ketchup), [ketchup-video](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/ketchup-video), [reframe](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/reframe), [sharpen](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/sharpen), [tdd](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/tdd), [typescript-best-practices](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/typescript-best-practices), [unslop](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/unslop), [why](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/why).

### Superpowers skills

[Superpowers](https://github.com/obra/superpowers) by [Jesse Vincent](https://blog.fsck.com) and [Prime Radiant](https://primeradiant.com) provides these 15 skills (MIT). [Plugins](#plugins) lists the ones that are turned off.

[brainstorming](https://github.com/obra/superpowers/tree/v7.1.0/skills/brainstorming), [writing-plans](https://github.com/obra/superpowers/tree/v7.1.0/skills/writing-plans), [executing-plans](https://github.com/obra/superpowers/tree/v7.1.0/skills/executing-plans), [subagent-driven-development](https://github.com/obra/superpowers/tree/v7.1.0/skills/subagent-driven-development), [dispatching-parallel-agents](https://github.com/obra/superpowers/tree/v7.1.0/skills/dispatching-parallel-agents), [test-driven-development](https://github.com/obra/superpowers/tree/v7.1.0/skills/test-driven-development), [systematic-debugging](https://github.com/obra/superpowers/tree/v7.1.0/skills/systematic-debugging), [verification-before-completion](https://github.com/obra/superpowers/tree/v7.1.0/skills/verification-before-completion), [requesting-code-review](https://github.com/obra/superpowers/tree/v7.1.0/skills/requesting-code-review), [receiving-code-review](https://github.com/obra/superpowers/tree/v7.1.0/skills/receiving-code-review), [finishing-a-development-branch](https://github.com/obra/superpowers/tree/v7.1.0/skills/finishing-a-development-branch), [using-git-worktrees](https://github.com/obra/superpowers/tree/v7.1.0/skills/using-git-worktrees), [writing-skills](https://github.com/obra/superpowers/tree/v7.1.0/skills/writing-skills), [diagnosing-superpowers](https://github.com/obra/superpowers/tree/v7.1.0/skills/diagnosing-superpowers), [using-superpowers](https://github.com/obra/superpowers/tree/v7.1.0/skills/using-superpowers).

## Change something

| To change | Edit |
| --- | --- |
| Tools and packages | `.config/mise/config.toml` |
| Graphical apps | `.config/mise/config.desktop.toml`, `windows/apps.json` |
| Work machines only | `.config/mise/config.work.toml` |
| zsh, git, starship, ghostty, vscode, yabai, skhd | `home/` |
| Skills, instructions, permissions, MCP servers, plugins and OpenCode key bindings | `agents/` |

Never commit a secret. Put the settings of one machine in `~/.zshrc.local`. VS Code writes its settings into `home/vscode/settings.json`, so read that diff before you commit.

GitHub runs the install twice on a clean Ubuntu and a clean macOS, on each push and every Monday.
