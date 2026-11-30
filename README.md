# suggest

`suggest` catches mistyped terminal commands (type `pdw`, get `pwd`) and explains what commands do in plain English.

**Team:** Sara Wadke (41), Shubham Sukhadare (53)
**Repository:** https://github.com/sara-wadke/suggest.git / https://github.com/shubhammm25/SUGGEST-Linux-.git
**Version:** 1.1.0
**Platform:** macOS, zsh (tested)
**Requires:** Python 3 only, no extra packages

---

## Problem

Beginners mistype commands (`pdw`, `sl`, `gerp`) and the shell only says `command not found`. It doesn't say what they probably meant or what a command does.

## What it does

```bash
$ suggest pdw
'pdw' is not a known command. Did you mean:
  pwd  print working directory: show the folder you are in
       e.g.  pwd
```

- Suggests up to 3 close matches for a mistyped command, each with a definition and an example.
- Catches swapped letters (`pdw`), wrong or missing letters (`vhmod`) and near spellings (`gerp`).
- `suggest` with no arguments lists all 114 built-in commands by category.
- `suggest --search delete` finds commands by what they do.
- Optional zsh hook: suggestions appear automatically after any wrong command.
- It only suggests. It never runs the corrected command for you.

## Usage

```
suggest [-h] [-l] [-s WORD] [--version] [command]
```

| Command | Meaning |
|---|---|
| `suggest vhmod` | Check a command for typos |
| `suggest` or `suggest -l` | List all commands with definitions |
| `suggest -s WORD` | Search commands by meaning |
| `suggest --version` | Show version |

**Exit codes:** `0` = correct command, suggestions shown, or list/search worked. `1` = nothing close found. `2` = usage error.

## Install (macOS)

```bash
cd ~/Downloads/suggest
./install.sh
```

If you get "permission denied", run `chmod +x install.sh` first. Then open a **new** Terminal window and try `pdw`.

To run without installing:

```bash
python3 suggest.py vhmod
```

**Manual install:**

```bash
mkdir -p ~/.local/bin
cp suggest.py ~/.local/bin/suggest
chmod +x ~/.local/bin/suggest
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

**Uninstall:** `rm ~/.local/bin/suggest`, then delete the `# suggest-hook` block from `~/.zshrc`.

### Troubleshooting

If typing `pdw` shows nothing:

1. Run `source ~/.zshrc` (old Terminal windows don't have the hook).
2. Check the hook exists: `grep -A4 suggest-hook ~/.zshrc`
3. If another handler overrides it, move the `# suggest-hook` block to the end of `~/.zshrc`.

The hook only works in zsh. The Mac's built-in bash is too old, so use `suggest pdw` by hand there.

## Tests

```bash
python3 -m unittest -v test_suggest.py
```

11 tests cover typo detection, valid commands, nonsense input (exit code 1), `--list` and `--search`.

## Workflow

```mermaid
flowchart TD
    A[User runs: suggest word] --> B{Flag used?}
    B -->|no argument or --list| L[Print all commands by category]
    B -->|--search| S[Filter by word and print matches]
    B -->|no flag| C{Exact known command?}
    C -->|Yes| D[Confirm it and show definition, exit 0]
    C -->|No| E[Look for swapped letters, one-letter mistakes, similar spellings, PATH programs]
    E -->|Found| F[Print Did you mean + definitions, exit 0]
    E -->|Nothing close| G[Print hint to use --list, exit 1]
```

**With the automatic hook installed:**

1. You type a wrong command, e.g. `pdw`.
2. zsh can't find it and calls `command_not_found_handler`.
3. The handler runs `suggest pdw`.
4. `suggest` prints the closest match and its definition.
5. You read the suggestion and type the correct command yourself.

## How it works

1. If the word is a known command, confirm it and show its definition.
2. Otherwise rank matches: swapped letters, then one-letter mistakes, then similar spelling (`difflib`), then programs on your `PATH`.
3. Print the best matches, or a hint to use `--list` if nothing is close.

| Part | Job |
|---|---|
| `COMMANDS` | Dictionary of 114 commands with category, definition and example |
| `find_matches()` | Ranks possible corrections |
| `path_commands()` | Reads programs installed on the Mac |
| `main()` | Arguments, output, exit codes |

**Tech:** Python 3, `difflib`, `argparse`, `unittest`, zsh `command_not_found_handler`.

## Similar tools

| Tool | Difference |
|---|---|
| zsh `setopt CORRECT` | Corrects typos but doesn't explain commands |
| `thefuck` | Fixes the previous command, needs an install, no definitions |
| `tldr` | Explains commands, but you must already know the name |
| `man -k` / `apropos` | Searches manuals, but output is long and technical |

`suggest` is a small, readable learning tool that combines typo hints and definitions in one file.

## Limits

- Only 114 commands in the built-in dictionary.
- Doesn't explain flags (use `man` or `tldr`).
- No Windows support.
