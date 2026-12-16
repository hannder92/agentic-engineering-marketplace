---
name: shell-standards
description: "Shell scripting standards for Bash and POSIX sh: strict mode and its limits, quoting, errors, cleanup, portability, security, linting. Use when writing or reviewing .sh files, git hooks, CI run steps, or Dockerfile RUN lines."
---

# Shell standards

Judgment calls for scripts that run unattended. The repository's conventions win over this file.

## When not to use shell

Switch to Python, Node, or the project's language once the script needs data structures, JSON beyond a `jq` filter, real argument parsing, retries with state, or unit tests. About 100 lines is a good moment to ask.

## Start of every script

```bash
#!/usr/bin/env bash
set -euo pipefail
```

- Use `#!/bin/sh` only for POSIX code: no arrays, `[[ ]]`, or `local` guarantees. `pipefail` is in POSIX 2024, but older `sh` versions lack it.
- Name the shell. An interactive user shell may be zsh, where unmatched globs are errors and unquoted variables do not split.
- Strict mode is a net, not error handling. `set -e` is ignored inside `if`, `&&`, `||`, and `!`, and `local x=$(cmd)` hides the failure: declare first, assign after.
- `cmd | head` can fail under `pipefail` because of SIGPIPE.

## Quoting and data

- Quote every expansion: `"$var"`, `"$@"`, `"$(cmd)"`. Unquoted is a decision that needs a comment.
- Build commands as arrays: `args=(--flag "$value"); cmd "${args[@]}"`. Never build a string and `eval` it.
- End options before user data: `rm -- "$file"`, `grep -- "$pattern"`.
- File names can contain spaces and newlines. Use globs, or `find … -print0 | while IFS= read -r -d '' f`; never parse `ls`.
- `[[ ]]` for tests and `(( ))` for arithmetic in Bash. `printf` over `echo` for anything that is not a fixed string.
- JSON goes through `jq --arg`, never string concatenation.

## Errors and cleanup

- Messages go to stderr and name what failed: `die() { printf 'error: %s\n' "$*" >&2; exit 1; }`.
- Check tools and inputs at the top: `command -v jq >/dev/null || die "jq is required"`, `: "${TOKEN:?TOKEN is required}"`.
- `mktemp` for temporary files, with `trap 'rm -rf -- "$tmp"' EXIT` set right after.
- Guard destructive paths: `rm -rf -- "${dir:?}/build"`.
- `|| true` needs a reason. Where `1` means "no match", as in `grep`, test for that code instead of hiding every failure.
- Make reruns safe: `mkdir -p`, `ln -sfn`, and write to a temporary file then `mv`.
- Bound waits: `curl --fail --show-error --silent --max-time 30`, `timeout 60 cmd`.

## Structure

- `main "$@"` at the end, small functions with `local` variables, and `readonly` constants.
- `lower_case` locals; `UPPER_CASE` only for exported and environment variables. Never reuse `PATH`, `HOME`, or zsh's `path` and `status`.
- A usage message for `-h`, and a `--dry-run` for anything destructive.
- Do not depend on the caller's directory: resolve from the script or repo root.

## Portability

- macOS ships Bash 3.2 and BSD tools: no associative arrays or `mapfile`, and `sed -i`, `date`, and `readlink -f` differ.
- CI images and Alpine may have only `sh` and BusyBox.

## Security

- No secrets in arguments, where `ps` shows them, or in logs. Turn off `set -x` around them.
- Do not pipe a download into a shell. Download, verify the checksum, then run.
- In GitHub Actions, pass untrusted values (titles, branch names) through `env:`, not `${{ }}` inside `run:`.

## Gates

```bash
shellcheck script.sh
shfmt -d script.sh
bash -n script.sh     # syntax only; not a replacement for shellcheck
```

Disable a ShellCheck rule on one line, with the reason. Test logic worth testing with Bats, or move it to a real language.

## Flag in review

- Unquoted variables; `eval`; parsing `ls`.
- `cd dir` without handling failure.
- A pipeline whose first command can fail silently.
- `rm -rf` on a path that could be empty.
- `curl` without `--fail`.
