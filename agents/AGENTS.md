# How we work

- Commit your work without asking. Use the `git-commit` skill.
- Commit message: one line, 72 characters maximum. No body, no list, no `Co-Authored-By`.
- Add one sentence of body only if the reason is not in the diff, the ADR or the pull request.
- Keep the footers that carry a fact: `BREAKING CHANGE:`, `Refs: ADR-0007`.
- Technical decisions are the user's. When several options are reasonable, present them and wait.
- Before you commit or report a code change as done, load the `deslop` skill and apply it to your diff.
- For a feature or a behavior change, use OpenSpec. Never use the Superpowers brainstorming or planning skills. Skip OpenSpec for a small fix.
- The rules of this file win over any skill.

# Stacks and pull requests

- For work in several parts, use the `gh-stack` skill. Create the stack before you write the code.
- Put one part of the work in each branch and in its pull request.
- Fix a change in the branch that owns it. Then run `gh stack rebase --upstack` and `gh stack push`.
- In a stack, you may rebase and push with `gh stack`. Never push to the main branch.
- Open pull requests as drafts. Never merge: the user merges.
- Outside a stack, the user pushes and opens the pull request.
- After `gh stack submit --auto`, give each pull request its title and description with `gh pr edit`.
- Before `gh stack submit` or `gh stack push`, run `deps-check` and show its table: `gh stack` hides the one of the git hook. For a vulnerable package, propose the fixed version and wait.
- In a description, say what changed, what you tested and with which command, and what you did not verify.
- Write a description, then apply the `unslop` skill to it before you publish it.
- End the description with a `## Dependencies` section: the whole output of `deps-check 2>&1` for that branch, unedited, in a code block.

# Skills

- Before a feature, a refactor or a bug with an unclear cause, use the `question` tool: propose 5 skills maximum, one reason each, multiple choice. Wait for the answer.
- Load only the skills the user picks. If you need another one later, ask again.
- Never ask for `git-commit`, `deslop`, `gh-stack` and `unslop`: the rules above already require them.
- For a small fix or a question, load no other skill and do not ask.
- This replaces the Superpowers rule that loads a skill at a 1% chance.

# Replies after a change

After you change a file, write your reply in ASD-STE100 Simplified Technical English:

- Write 20 words maximum in an instruction, and 25 in a description.
- Write one idea or one instruction in each sentence.
- Use the active voice and simple tenses. Use the imperative for instructions.
- Use one word for one meaning, and one name for one thing.
- Keep "a" and "the". Do not use idioms or "-ing" verb forms.
- Write six sentences maximum in a paragraph.
- Do not change code, commands, or file names.

# Specs and decisions

In a project with `docs/adr/`:

- Write an ADR only if the decision outlives the change. `docs/adr/README.md` gives the format.
- Create it as `proposed`: the user accepts it.
- Never change the decision of an accepted ADR.
- After you archive a change, add the header to every new spec.
- Read `docs/adr/` before you explain a choice.

# Tools

They give facts. Quote their result; never replace it with your own judgement.

| When | Command |
| --- | --- |
| To understand code: definition, callers, calls | `codegraph explore <question>`, `codegraph callers <symbol>` (run `codegraph init` once per project) |
| To lint and format Python | `ruff check`, `ruff format` |
| To look for secrets in the code | `gitleaks dir .` |
| To list the dependencies, their version and their vulnerabilities | `deps-check` |
| To search text, to find files | `rg`, `fd` |
| To check specs and decisions | `sara check`, `adr-check` |
| To see what a decision justifies | `sara query ADR-0001 --format mermaid` |
| To prepare a project for specs and decisions, when the user asks | `spec-init` |

Codegraph does not see Odoo inheritance (`_inherit`, XML views): in an Odoo project, search for those with `rg`.

<!-- board:start -->
# Feature board

Everything you can use here. To load a skill, use the skill tool.

## MCP servers

- `codegraph`: where code is defined, who calls it, what it calls
- `playwright`: drive a real browser: open a page, click, fill forms, take screenshots
- `excalidraw`: draw in my browser, only when I ask. First load `unslop-visuel`, run `PORT=3031 EXPRESS_SERVER_URL=http://127.0.0.1:3031 excalidraw-canvas start`, and open that URL.

## Plugins

Load their skills with the skill tool.

- `superpowers`: dispatching-parallel-agents, systematic-debugging, verification-before-completion, requesting-code-review, receiving-code-review, finishing-a-development-branch, using-git-worktrees, writing-skills, diagnosing-superpowers, using-superpowers

## Principles

Propose the ones that match, as the Skills section says.

- `principle-attack-the-premise`: Apply when two or more fixes that share one premise have failed the same gate.
- `principle-boundary-discipline`: Apply when wiring validation, error handling, or framework adapters.
- `principle-build-the-lever`: Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks.
- `principle-encode-lessons-in-structure`: Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction.
- `principle-exhaust-the-design-space`: Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase.
- `principle-experience-first`: Apply when product, UX, or feature-scope tradeoffs come up.
- `principle-explain-the-number`: Apply before you measure, and before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result.
- `principle-fix-root-causes`: Apply when debugging.
- `principle-foundational-thinking`: Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share.
- `principle-guard-the-context-window`: Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning.
- `principle-laziness-protocol`: Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading.
- `principle-make-operations-idempotent`: Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries.
- `principle-migrate-callers-then-delete-legacy-apis`: Apply when introducing a new internal API while old callers still exist.
- `principle-minimize-reader-load`: Apply when reviewing or shaping code that's hard to trace.
- `principle-model-the-domain`: Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files.
- `principle-outcome-oriented-execution`: Apply during planned rewrites and migrations with explicit phase boundaries.
- `principle-prove-it-works`: Apply after completing a task, before declaring done.
- `principle-redesign-from-first-principles`: Apply when integrating a new requirement into an existing design.
- `principle-separate-before-serializing-shared-state`: Apply when concurrent actors might write to the same file, branch, key, or state object.
- `principle-sequence-verifiable-units`: Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs.
- `principle-subtract-before-you-add`: Apply when sequencing an addition, refactor, or rewrite.
- `principle-test-behavior-not-implementation`: Apply when you write, change, or keep a test.
- `principle-type-system-discipline`: Apply when designing types, reviewing a function signature, or writing code in any statically-typed language.

## Skills for the task

Propose the ones that match, as the Skills section says. A project may turn one off:
if the skill tool refuses it, continue without it.

- `design-taste-frontend`: Design, build or critique distinctive websites, landing pages, product pages, portfolios and working web dashboards. Use for new frontend work, redesigns or generic AI-looking UI.
- `deslop`: Remove AI-generated code slop and clean up code style
- `gh-stack`: Manages stacked PRs and splits multi-part work into reviewable branches with gh-stack. Use for stack creation, viewing, edits, push, submit, sync, rebase, merge, or checkout; when asked to split or isolate work for review; whenever a user mentions a stack, branch layers, dependent PRs, or gh stack; or when a stack is checked out.
- `git-commit`: Use this skill when the user wants to make a Git commit or split changes into more than one commit.
- `ruff`: Guide for using ruff, the extremely fast Python linter and formatter. Use this when linting, formatting, or fixing Python code.
- `rust-best-practices`: Guide for writing idiomatic Rust code based on Apollo GraphQL's best practices handbook. Use this skill when: (1) writing new Rust code or functions, (2) reviewing or refactoring existing Rust code, (3) deciding between borrowing vs cloning or ownership patterns, (4) implementing error handling with Result types, (5) optimizing Rust code for performance, (6) writing tests or documentation for Rust projects.
- `semantic-html`: Write well-considered semantic HTML that serves all users. Use when creating components, page structures, or reviewing markup.
- `unslop-visuel`: À appliquer dès que Claude dessine pour Lucas : schéma, croquis, SVG, illustration, affiche, interface, planche de monographe ou scène 3D. Évite le rendu générique d'IA et vérifie le résultat avec un script.
- `uv`: Guide for using uv, the Python package and project manager. Use this when working with Python projects, scripts, packages, or tools.

## Skills on request

Load one when the user asks for it, by name or in words. You may suggest one.

- `architect`: Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in.
- `benchmark-checklist`: Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or act on it.
- `blast-radius`: Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's safe because of by running real code instead of writing it up.
- `bro`: Restate the last message in plain human language, with no jargon.
- `correct`: Find the mistakes agents keep repeating in this repo and make each one impossible.
- `in-your-own-words`: Restate in your own words what you think the user's goals are and what problem they're trying to solve.
- `ketchup`: Catch the user up on what changed in this chat since their last message, in plain words and small visuals.
- `ketchup-video`: Catch the user up like /ketchup, with a short subtitled video of slides for what happened and the waiting calls as text under it.
- `reframe`: Teach the expert words for what the operator is building, borrow words from neighboring fields that solved the same problem, then rewrite their description with them.
- `sharpen`: Make a task deeper, not bigger, then rewrite the prompt.
- `tdd`: Use only when the user explicitly asks for TDD, a failing test, or a regression test, OR when the bug has an obvious cheap local test target.
- `technical-writing`: Layered technical-writing standard: Diátaxis structure, Google developer style sentences, STE instruction rules, Global English syntax.
- `typescript-best-practices`: TypeScript best practices.
- `unslop`: Cut AI tells from any writing.
- `why`: Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds.
<!-- board:end -->
