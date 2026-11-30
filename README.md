# suggest

> `suggest` catches mistyped terminal commands (type `pdw`, get `pwd`) and, when you don't know a command at all, lists commands with plain-English definitions or finds them by what you want to do.

**Submitted by:** Sara Wadke, Roll No. 41
**Team:** Sara Wadke (Roll No. 41), [Name 2, if any]
**Repository:** [URL]
**Date:** 30-11-2026
**Platform:** macOS (MacBook Air), zsh (tested), bash (manual use only)
**Version:** 1.1.0

| | |
|---|---|
| **Problem** | Beginners mistype commands (`pdw`, `sl`, `gerp`) and only see `command not found`, with no hint of the right one. They also don't know which command does what. |
| **Solution** | `suggest pdw` says "Did you mean `pwd` (print working directory)?". Typing just `suggest` shows all 114 commands grouped by category, each with a definition and an example of where it is used. `suggest --search folder` finds commands by meaning. |
| **Size** | `270` lines of Python (including a 114-command dictionary), standard library only, one file. |
| **Does something like it exist?** | **Yes, partly.** zsh has a built-in spell-correction option, and tools like `thefuck` and `tldr` overlap (section 2). `suggest` is a small, readable learning tool that combines typo hints and a built-in dictionary. |

---

## 1. The problem

### What happens today

On a Mac, a typo gives a dead end:

```bash
$ pdw
zsh: command not found: pdw
```

The shell does not say what we probably meant. When we don't know a command exists, the only options are searching the web or reading dense `man` pages.

### Where `suggest` helps

```bash
$ suggest pdw
'pdw' is not a known command. Did you mean:
  pwd  print working directory: show the folder you are in
```

With the automatic hook installed, you do not even type `suggest`. Typing the wrong command is enough:

```bash
$ pdw
'pdw' is not a known command. Did you mean:
  pwd  print working directory: show the folder you are in
       e.g.  pwd
```

![pdw suggestion on the Mac](docs/screenshots/01-pdw-hook.png)

**Cost:** [Edit with your own experience: how often you mistype, how long you spend searching, who you asked.]

---

## 2. Prior art: does this already exist?

**Short answer: yes, in pieces. This section is from general knowledge, not live testing. Before submitting, verify each row on your own Mac (commands are given) and fix anything that differs.**

| Tool | What it does | Overlap with `suggest` | Gap for us |
|---|---|---|---|
| zsh `CORRECT` option (`setopt CORRECT`) | Offers to correct a mistyped command before running it | High for typos | Only corrects, does not explain what commands mean; must be enabled in `~/.zshrc` |
| `thefuck` | Re-runs your previous failed command with a fix | High for typos | Extra install (`brew install thefuck`), large, does not teach definitions |
| `tldr` | Short, simple help pages with examples | Medium: explains commands | Needs you to already know the command name; extra install |
| `man -k word` / `apropos word` | Searches manual page descriptions | Medium: find commands by keyword | Output is long and technical; no typo detection |
| `suggest` (ours) | Typo hints + built-in definitions + search by meaning | | Small dictionary (114 commands), by design |

Verify on your Mac:

```bash
setopt | grep -i correct   # is zsh correction on?
command -v thefuck tldr    # installed? (probably not)
man -k folder | head       # what apropos gives
```

### Honest verdict

`suggest` does not beat these tools. It is a deliberately small, readable, zero-install project that combines the two things a beginner needs (typo hint and definition) in one place, and it helped us understand `difflib`, exit codes and shell hooks.

---

## 3. What we are building

### In scope

- `suggest <word>`: if `<word>` is a known command, confirm it and show its definition. Otherwise suggest up to 3 close matches with definitions.
- Catch many kinds of typo: swapped letters (`pdw` → `pwd`, `gti` → `git`), one wrong, missing or extra letter (`vhmod` → `chmod`, `toch` → `touch`) and near spellings (`gerp` → `grep`).
- `suggest` with no arguments (or `-l/--list`): list all 114 commands grouped by category (files, text, permissions, system, processes, network, archives, developer tools, Mac-only), each with a definition and an example.
- `-s/--search WORD`: find commands whose name, definition or example contains `WORD` (e.g. `folder`, `delete`, `copy`).
- Optional zsh hook so suggestions appear **automatically** after any wrong command.
- Meaningful exit codes.

### Out of scope

- Running the corrected command for you (safer to only suggest).
- Explaining flags (`ls -la`); use `man` or `tldr` for that.
- Windows PowerShell and the full list of thousands of commands.

### How we will know it worked

> "This tool is successful if a beginner who types `pdw` learns `pwd` in one step, with no web search."

---

## 4. Tech stack

| Choice | What we picked | Why, and what we rejected |
|---|---|---|
| Language | Python 3 | Easy to read; `python3` comes with Xcode Command Line Tools on a Mac. Rejected pure zsh: harder to test. |
| Typo matching | `difflib` (stdlib) | Gives similarity scores with no install. Plus a swapped-letter check. Rejected Levenshtein libraries: extra dependency. |
| Arguments | `argparse` | `--help` and usage errors for free. |
| Testing | `unittest` | Built in. Run with `python3 -m unittest`. |
| Automatic hook | zsh `command_not_found_handler` | macOS default shell is zsh, and it supports this hook. |

---

## 5. Architecture

```mermaid
flowchart TD
    A[User runs: suggest word] --> B{Flag?}
    B -->|no argument or --list| L[print all commands by category with examples]
    B -->|--search| S[filter by word, print matches]
    B -->|none| C{Exact known command?}
    C -->|Yes| D[say it is correct + definition, exit 0]
    C -->|No| E[swapped letters, one-letter mistakes, difflib matches, PATH programs]
    E -->|found| F[print Did you mean + definitions, exit 0]
    E -->|nothing| G[print hint to use --list, exit 1]
```

| Part | Responsibility |
|---|---|
| `DATA` / `COMMANDS` | Category, command name, definition and example, one line each |
| `find_matches()` | Ranks swapped letters first, then one-letter mistakes (`edit_distance`), then similar spelling (`difflib`), then programs found on your `PATH` |
| `path_commands()` | Reads programs installed on this Mac so typos of those are caught too |
| `main()` | Arguments, output, exit codes |

---

## 6. Usage and output

```
suggest [-h] [-l] [-s WORD] [--version] [command]
```

| Flag | Meaning |
|---|---|
| `command` | The word you typed, e.g. `pdw` |
| *(no arguments)* or `-l`, `--list` | List all commands by category with definitions and examples |
| `-s WORD`, `--search WORD` | Find commands by meaning (name, definition or example) |
| `--version` | Show version |

### Real output (captured by running the tool; re-run on your Mac and replace with your own screenshots)

```
$ suggest pdw
'pdw' is not a known command. Did you mean:
  pwd  print working directory: show the folder you are in
       e.g.  pwd

$ suggest vhmod
'vhmod' is not a known command. Did you mean:
  chmod  change mode: change who can read/write/run a file
         e.g.  chmod +x script.sh

$ suggest mkdri
'mkdri' is not a known command. Did you mean:
  mkdir  make directory: create a new folder
         e.g.  mkdir projects
  rmdir  remove directory: delete an EMPTY folder
         e.g.  rmdir oldfolder

$ suggest gti
'gti' is not a known command. Did you mean:
  git  track changes to code and share it
       e.g.  git status

$ suggest --search delete
commands related to 'delete':
  rm     remove: delete files (no Trash, cannot be undone)
         e.g.  rm notes.txt
  rmdir  remove directory: delete an EMPTY folder
         e.g.  rmdir oldfolder

$ suggest            (no arguments: the full list, first lines shown)

== FILES & FOLDERS ==
  cd    change directory: move into another folder
        e.g.  cd Documents
  cp    copy files or folders
        e.g.  cp a.txt b.txt
  ...
== MAC ONLY ==
  ...
114 commands. Find one by meaning: suggest --search <word>
```

### Screenshots (taken on the Mac, Roll No. 41 visible in each)

| # | Command | Screenshot |
|---|---|---|
| 1 | `pdw` (automatic hook) | ![pdw](docs/screenshots/01-pdw-hook.png) |
| 2 | `sl` (suggests `ls`) | ![sl](docs/screenshots/02-sl.png) |
| 3 | `vhmod` (suggests `chmod`) | ![vhmod](docs/screenshots/03-vhmod.png) |
| 4 | `suggest --search folder` | ![search](docs/screenshots/04-search-folder.png) |
| 5 | `suggest --list` (all 114 commands) | ![list](docs/screenshots/05-list.png) |
| 6 | tests passing | ![tests](docs/screenshots/06-tests.png) |

Note: `suggest gerp` also lists programs found on *your* `PATH`, so extra suggestions can differ from machine to machine. That is expected.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | Command is correct, or suggestions were shown, or list/search succeeded |
| 1 | Nothing close found / search found nothing |
| 2 | Usage error (unknown flag) |

---

## 7. Installation on a MacBook (step by step)

**Step 1. Open Terminal.** Press `Cmd + Space`, type `Terminal`, press Enter.

**Step 2. Check Python 3.**

```bash
python3 --version
```

If macOS offers to install developer tools, click Install (or run `xcode-select --install`).

**Step 3. Unzip and enter the folder** (assuming the zip is in Downloads):

```bash
cd ~/Downloads
unzip suggest.zip
cd suggest
```

**Step 4. Run the tests (optional but recommended):**

```bash
python3 -m unittest -v test_suggest.py
```

**Step 5. Install:**

```bash
./install.sh
```

If you get "permission denied": `chmod +x install.sh` and run it again.

**Step 6. Open a NEW Terminal window** (the old one doesn't know about the changes), then try:

```bash
pdw
```

You should see the suggestion for `pwd` straight away (see the note under Troubleshooting about the missing `zsh: command not found` line).

### Manual install (if you prefer not to run the script)

```bash
mkdir -p ~/.local/bin
cp suggest.py ~/.local/bin/suggest
chmod +x ~/.local/bin/suggest
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

Add the automatic hook by appending this to `~/.zshrc`:

```zsh
command_not_found_handler() {
  suggest "$1"
  return 127
}
```

Then run `source ~/.zshrc`.

### If you use bash instead of zsh

Check your shell with `echo $SHELL`. The Mac's built-in bash is the old version 3.2, which **does not support** the automatic hook. You have two options: switch to zsh (`chsh -s /bin/zsh`), or just run `suggest pdw` by hand after a mistake. (Newer bash from Homebrew supports `command_not_found_handle`, but we did not test that.)

### Troubleshooting: typing `pdw` shows nothing

This happened to us on the Mac. Do these in order:

**1. Reload the config.** A Terminal window opened before the install does not have the hook.

```bash
source ~/.zshrc
pdw
```

**2. Check the hook is in `~/.zshrc`.**

```bash
grep -A4 suggest-hook ~/.zshrc
```

You should see the `# suggest-hook` block (the same one shown in the manual install). If nothing prints, add the block by hand and run `source ~/.zshrc` again.

**3. Check nothing else overrides it.** Homebrew's command-not-found and some zsh frameworks define their own handler later in the file.

```bash
type command_not_found_handler
```

If the function shown does not call `suggest`, move the `# suggest-hook` block to the very **end** of `~/.zshrc` (`open -e ~/.zshrc`), save, then `source ~/.zshrc`.

**Result on our Mac after the fix:**

```
sarawadke@Saras-MacBook-Air suggest % pdw
'pdw' is not a known command. Did you mean:
  pwd  print working directory: show the folder you are in
```

**Note:** once a `command_not_found_handler` exists, zsh skips its own `zsh: command not found: pdw` line. To bring that line back, change the handler to:

```zsh
command_not_found_handler() {
  echo "zsh: command not found: $1" >&2
  suggest "$1"
  return 127
}
```

### Updating to a newer version of the tool

The hook is already installed, so only the program file needs replacing:

```bash
cd ~/Downloads
rm -rf suggest
unzip -o suggest.zip
cd suggest
cp suggest.py ~/.local/bin/suggest
```

### Uninstall

```bash
rm ~/.local/bin/suggest
```

Then delete the `# suggest-hook` block from `~/.zshrc`.

---

## 8. Typing commands in the Mac terminal: a beginner cheat sheet

**If you don't know a command, do this:**

```bash
suggest                       # see every command with definition and example
suggest --search delete       # find commands by what you want to do
suggest rm                    # what does this command mean?
```

**To see everything, just type `suggest` (or `suggest --list`).** Tip: `suggest | less` lets you scroll the list, and `q` quits.

**Basics you will use daily:**

| Type this | What happens |
|---|---|
| `pwd` | Shows the folder you are in |
| `ls` / `ls -la` | Lists files / lists all files with details |
| `cd Documents` | Moves into Documents |
| `cd ..` | Goes up one folder |
| `cd ~` | Goes to your home folder |
| `mkdir newfolder` | Creates a folder |
| `touch notes.txt` | Creates an empty file |
| `cp a.txt b.txt` | Copies a file |
| `mv a.txt folder/` | Moves a file |
| `rm a.txt` | Deletes a file (**permanent, no Trash**) |
| `open .` | Opens the current folder in Finder |
| `clear` | Clears the screen |
| `man ls` | Opens the manual for `ls` (press `q` to quit) |

**Terminal keyboard tricks (Mac):**

| Keys | Result |
|---|---|
| `Tab` | Auto-completes file and command names (prevents typos!) |
| `Up arrow` | Shows your previous command |
| `Ctrl + C` | Stops a running command |
| `Ctrl + A` / `Ctrl + E` | Jump to start / end of the line |
| `Ctrl + R` | Search your command history |
| `Ctrl + L` | Clear the screen |
| `Cmd + T` | New Terminal tab |

**Safety rules:** read the suggestion before running it; be careful with `rm` and anything starting with `sudo`; `suggest` only suggests, it never runs the corrected command for you.

---

## 9. Testing

```bash
python3 -m unittest -v test_suggest.py
```

Result when we ran it (Linux, Python 3, 11 tests):

```
Ran 11 tests in 0.056s

OK
```

The eleven tests cover: `pdw` → `pwd` with its definition; swapped letters (`sl` → `ls`); near spelling (`gerp` → `grep`); eleven more typos in one test (`vhmod`, `mkdri`, `gti`, `sodu`, `cta`, `toch`, `pyhton3`, `grpe`, `cler`, `chmdo`, `cp-`); an extra letter (`lss` offers `ls`); a correct command is confirmed; nonsense returns exit code 1; `--list` shows definitions; `--search folder` finds `mkdir`; no arguments shows the full categorised list; examples are shown with suggestions.

**Run on your Mac as well:** the tests use only portable Python. Run the command above in the project folder on the MacBook, take a screenshot (`Cmd + Shift + 4`) with your name and roll number visible, and save it as `docs/screenshots/06-tests.png`.

---

## 10. Live demo script

| # | Run | Say |
|---|---|---|
| 1 | `pdw` (just type it) | "A typo gives a dead end, or with our hook, a suggestion." |
| 2 | `suggest pdw` | "Suggests `pwd` and explains it." |
| 3 | `suggest vhmod` | "Many kinds of typo are caught: this finds `chmod`." |
| 4 | `suggest --search folder` | "If I don't know the command, I search by meaning." |
| 5 | `suggest` | "Or browse all 114 commands with definitions and examples." |
| 6 | `suggest pwd; echo $?` | "Correct commands are confirmed, exit code 0." |
| 7 | `python3 -m unittest -v test_suggest.py` | "Eleven passing tests." |

**Q&A to prepare:** "Doesn't zsh already correct typos?" Yes (`setopt CORRECT`), but it doesn't explain commands or let you search by meaning. Ours is a small teaching tool.

---

## 11. How the project developed

| Stage | What we did | Why |
|---|---|---|
| v1 | Built `suggest.py` with 69 commands, `difflib` matching, zsh hook and installer | Prove the idea: `pdw` gives `pwd` |
| Mac test | Hook did nothing at first; reloaded `~/.zshrc`, checked the block with `grep`, checked `type command_not_found_handler` | Old Terminal windows have no hook; found the hook works after `source ~/.zshrc` |
| Feedback | Only a few typos were caught, and there was no way to see every command | Real use showed `vhmod` or `mkdri` must work too, and beginners want a full list |
| v1.1 | Dictionary grew to 114 commands in 9 categories; added swapped-letter and one-letter-mistake matching; examples beside every definition | Catch many more kinds of typo |
| v1.1 | `suggest` alone (or `--list`) prints all commands by category; `--search WORD` finds by meaning; typos of programs installed on the Mac are still caught | List "like a help file" with one command |
| v1.1 | 11 tests (from 5 basic ones), README updated | Keep tests matching features |

## 12. Repository layout

```
suggest/
├── README.md          this document
├── suggest.py         the tool
├── test_suggest.py    automated tests
├── install.sh         one-step installer for zsh on macOS
└── docs/
    └── screenshots/   Mac screenshots linked from this README (01 to 06)
```

Division of work: [Name 1: code and tests; Name 2: research, README, demo]. Add your `git log --oneline` here.

---

## 13. Source code

### `suggest.py`

```python
#!/usr/bin/env python3
"""suggest - catch mistyped shell commands and explain what commands mean."""
import argparse
import difflib
import os
import sys

__version__ = "1.1.0"

# category|command|definition|example  (one command per line)
DATA = """
FILES & FOLDERS|pwd|print working directory: show the folder you are in|pwd
FILES & FOLDERS|ls|list: show files and folders here|ls -la
FILES & FOLDERS|cd|change directory: move into another folder|cd Documents
FILES & FOLDERS|mkdir|make directory: create a new folder|mkdir projects
FILES & FOLDERS|rmdir|remove directory: delete an EMPTY folder|rmdir oldfolder
FILES & FOLDERS|rm|remove: delete files (no Trash, cannot be undone)|rm notes.txt
FILES & FOLDERS|cp|copy files or folders|cp a.txt b.txt
FILES & FOLDERS|mv|move or rename files or folders|mv old.txt new.txt
FILES & FOLDERS|touch|create an empty file or update its timestamp|touch notes.txt
FILES & FOLDERS|ln|create a link (shortcut) to a file|ln -s original.txt shortcut
FILES & FOLDERS|file|show what type a file is|file photo.jpg
FILES & FOLDERS|stat|show detailed information about a file|stat notes.txt
FILES & FOLDERS|find|search for files by name, type or size|find . -name "*.txt"
FILES & FOLDERS|du|disk usage: show how big files and folders are|du -sh Downloads
FILES & FOLDERS|df|disk free: show free space on your disks|df -h
READING & TEXT|cat|print the contents of a file|cat notes.txt
READING & TEXT|less|read a long file page by page (q to quit)|less report.txt
READING & TEXT|more|read a file page by page (older, simpler less)|more report.txt
READING & TEXT|head|show the first lines of a file|head -5 log.txt
READING & TEXT|tail|show the last lines of a file|tail -f log.txt
READING & TEXT|echo|print text to the screen|echo hello
READING & TEXT|grep|search for text inside files|grep "error" log.txt
READING & TEXT|wc|word count: count lines, words, characters|wc -l notes.txt
READING & TEXT|sort|sort lines of text|sort names.txt
READING & TEXT|uniq|remove repeated neighbouring lines|sort a.txt | uniq
READING & TEXT|diff|show the differences between two files|diff old.txt new.txt
READING & TEXT|sed|find and replace text in a stream or file|sed 's/cat/dog/' a.txt
READING & TEXT|awk|pick out columns and process text|awk '{print $1}' data.txt
READING & TEXT|cut|cut selected columns from each line|cut -d, -f1 data.csv
READING & TEXT|tee|show output AND save it to a file|ls | tee list.txt
READING & TEXT|nano|simple text editor in the terminal|nano notes.txt
READING & TEXT|vim|powerful editor in the terminal (:q to quit)|vim notes.txt
READING & TEXT|vi|classic text editor (same family as vim)|vi notes.txt
PERMISSIONS & USERS|chmod|change mode: change who can read/write/run a file|chmod +x script.sh
PERMISSIONS & USERS|chown|change owner: change who owns a file|sudo chown sara file.txt
PERMISSIONS & USERS|chgrp|change the group of a file|chgrp staff file.txt
PERMISSIONS & USERS|sudo|run a command as administrator|sudo rm -r folder
PERMISSIONS & USERS|su|switch to another user|su otheruser
PERMISSIONS & USERS|whoami|show your user name|whoami
PERMISSIONS & USERS|id|show your user id and groups|id
PERMISSIONS & USERS|groups|show which groups you belong to|groups
SYSTEM & HELP|man|manual: open the help page for a command (q to quit)|man ls
SYSTEM & HELP|which|show where a command is installed|which python3
SYSTEM & HELP|whereis|locate a command's program and manual|whereis ls
SYSTEM & HELP|type|say whether a name is a command, alias or function|type cd
SYSTEM & HELP|history|show the commands you typed earlier|history
SYSTEM & HELP|clear|clear the terminal screen|clear
SYSTEM & HELP|date|show the current date and time|date
SYSTEM & HELP|cal|show a calendar|cal
SYSTEM & HELP|uptime|show how long the Mac has been running|uptime
SYSTEM & HELP|uname|show system information|uname -a
SYSTEM & HELP|hostname|show this computer's name|hostname
SYSTEM & HELP|env|show environment variables|env
SYSTEM & HELP|printenv|print one or all environment variables|printenv HOME
SYSTEM & HELP|export|set an environment variable for this session|export NAME=sara
SYSTEM & HELP|alias|create a short name for a longer command|alias ll="ls -la"
SYSTEM & HELP|source|run the commands of a file in this shell|source ~/.zshrc
SYSTEM & HELP|sleep|wait for some seconds|sleep 5
SYSTEM & HELP|time|measure how long a command takes|time ls
SYSTEM & HELP|exit|close the current terminal session|exit
PROCESSES|top|live view of running programs (q to quit)|top
PROCESSES|ps|process status: list running programs|ps aux
PROCESSES|kill|stop a running program by its process id|kill 1234
PROCESSES|killall|stop running programs by name|killall Safari
PROCESSES|jobs|list background jobs of this terminal|jobs
PROCESSES|bg|send a stopped job to the background|bg
PROCESSES|fg|bring a background job to the front|fg
NETWORK|ping|check if a website or computer is reachable|ping google.com
NETWORK|curl|fetch or download from a web address|curl -O https://example.com/f.zip
NETWORK|ssh|secure shell: log in to another computer|ssh user@server
NETWORK|scp|secure copy: copy files to/from another computer|scp a.txt user@server:~
NETWORK|rsync|sync folders efficiently, locally or remotely|rsync -av src/ backup/
NETWORK|ifconfig|show network interfaces and IP addresses|ifconfig en0
NETWORK|netstat|show network connections and routes|netstat -rn
NETWORK|traceroute|show the path packets take to a host|traceroute google.com
NETWORK|nslookup|look up the IP address of a domain|nslookup apple.com
NETWORK|dig|detailed DNS lookup|dig apple.com
ARCHIVES|tar|bundle or unbundle .tar / .tar.gz archives|tar -xzf backup.tar.gz
ARCHIVES|zip|create a .zip archive|zip -r out.zip folder
ARCHIVES|unzip|extract a .zip archive|unzip photos.zip
ARCHIVES|gzip|compress a file to .gz|gzip bigfile.txt
ARCHIVES|gunzip|decompress a .gz file|gunzip bigfile.txt.gz
DEVELOPER TOOLS|git|track changes to code and share it|git status
DEVELOPER TOOLS|python3|run the Python 3 interpreter|python3 script.py
DEVELOPER TOOLS|pip3|install Python packages|pip3 install requests
DEVELOPER TOOLS|node|run JavaScript outside the browser|node app.js
DEVELOPER TOOLS|npm|install and run JavaScript packages|npm install
DEVELOPER TOOLS|npx|run a JavaScript package without installing it|npx create-react-app app
DEVELOPER TOOLS|make|build a project from a Makefile|make
DEVELOPER TOOLS|gcc|compile C programs|gcc hello.c -o hello
DEVELOPER TOOLS|ruby|run the Ruby interpreter|ruby script.rb
DEVELOPER TOOLS|ssh-keygen|create an SSH key pair|ssh-keygen -t ed25519
DEVELOPER TOOLS|xcode-select|install Apple's developer command-line tools|xcode-select --install
MAC ONLY|open|(macOS) open a file, folder or app|open .
MAC ONLY|pbcopy|(macOS) copy terminal output to the clipboard|cat a.txt | pbcopy
MAC ONLY|pbpaste|(macOS) paste the clipboard into the terminal|pbpaste > clip.txt
MAC ONLY|say|(macOS) speak text out loud|say "hello"
MAC ONLY|caffeinate|(macOS) keep the Mac awake while a command runs|caffeinate -t 3600
MAC ONLY|sw_vers|(macOS) show the macOS version|sw_vers
MAC ONLY|diskutil|(macOS) manage disks and volumes|diskutil list
MAC ONLY|mdfind|(macOS) search with Spotlight from the terminal|mdfind "invoice"
MAC ONLY|mdls|(macOS) show a file's Spotlight metadata|mdls photo.jpg
MAC ONLY|softwareupdate|(macOS) check and install macOS updates|softwareupdate -l
MAC ONLY|pmset|(macOS) power and battery settings|pmset -g batt
MAC ONLY|brew|(macOS) Homebrew: install command-line software|brew install tree
MAC ONLY|defaults|(macOS) read or change app and system settings|defaults read com.apple.finder
MAC ONLY|system_profiler|(macOS) show detailed hardware information|system_profiler SPHardwareDataType
MAC ONLY|screencapture|(macOS) take a screenshot from the terminal|screencapture shot.png
MAC ONLY|sips|(macOS) convert or resize images|sips -Z 800 photo.jpg
MAC ONLY|textutil|(macOS) convert text documents (doc, rtf, txt)|textutil -convert txt a.doc
MAC ONLY|osascript|(macOS) run AppleScript|osascript -e 'beep'
MAC ONLY|afplay|(macOS) play an audio file|afplay song.mp3
MAC ONLY|networksetup|(macOS) change network settings|networksetup -listallhardwareports
MAC ONLY|launchctl|(macOS) manage background services|launchctl list
"""

COMMANDS = {}  # name -> (category, definition, example)
for _line in DATA.strip().splitlines():
    _cat, _name, _definition, _example = _line.split("|", 3)
    COMMANDS[_name] = (_cat, _definition, _example)

EXIT_OK, EXIT_NO_MATCH, EXIT_USAGE = 0, 1, 2


def path_commands():
    """Names of executables found on PATH (used as extra candidates)."""
    names = set()
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        try:
            for entry in os.listdir(folder):
                if os.access(os.path.join(folder, entry), os.X_OK):
                    names.add(entry)
        except OSError:
            continue
    return names


def edit_distance(a, b):
    """Number of single-letter changes (add, delete, replace) to turn a into b."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def find_matches(word, extra=(), limit=3):
    """Return up to `limit` likely intended commands, best first.

    Ranking: swapped letters (pdw -> pwd) first, then one wrong/missing/extra
    letter (vhmod -> chmod, lss -> ls), then generally similar spelling.
    """
    word = word.lower()
    scored = []
    for c in COMMANDS:
        if c == word:
            continue
        ratio = difflib.SequenceMatcher(None, word, c).ratio()
        if len(c) == len(word) and sorted(c) == sorted(word):
            rank = 0
        elif len(word) >= 2 and edit_distance(word, c) == 1:
            rank = 1
        elif ratio >= 0.6:
            rank = 2
        else:
            continue
        scored.append((rank, -ratio, c))
    found = [c for _, _, c in sorted(scored)][:limit]
    if len(found) < limit:  # programs installed on this Mac but not in our list
        pool = [c for c in extra if c not in COMMANDS]
        for c in difflib.get_close_matches(word, pool, n=limit, cutoff=0.75):
            if c not in found:
                found.append(c)
    return found[:limit]


def show_rows(names, with_example=True):
    width = max(len(n) for n in names)
    for n in names:
        if n in COMMANDS:
            _, definition, example = COMMANDS[n]
        else:
            definition, example = f"(no built-in definition; try: man {n})", ""
        print(f"  {n.ljust(width)}  {definition}")
        if with_example and example:
            print(f"  {' ' * width}  e.g.  {example}")


def show_list():
    """Every command, grouped by category, with definition and example."""
    cats = []
    for _, (cat, _, _) in COMMANDS.items():
        if cat not in cats:
            cats.append(cat)
    width = max(len(n) for n in COMMANDS)
    for cat in cats:
        print(f"\n== {cat} ==")
        for n in sorted(k for k, v in COMMANDS.items() if v[0] == cat):
            _, definition, example = COMMANDS[n]
            print(f"  {n.ljust(width)}  {definition}")
            print(f"  {' ' * width}  e.g.  {example}")
    print(f"\n{len(COMMANDS)} commands. Find one by meaning: suggest --search <word>")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="suggest",
        description="Check a command for typos, or list what commands do. "
                    "Run with no arguments to see all commands.")
    p.add_argument("command", nargs="?", help="the command you typed, e.g. vhmod")
    p.add_argument("-l", "--list", action="store_true",
                   help="list all commands with definitions and examples")
    p.add_argument("-s", "--search", metavar="WORD",
                   help="find commands whose name, definition or example mentions WORD")
    p.add_argument("--version", action="version", version=f"suggest {__version__}")
    args = p.parse_args(argv)

    if args.list or (not args.command and not args.search):
        show_list()
        return EXIT_OK

    if args.search:
        key = args.search.lower()
        hits = [n for n, (c, d, e) in sorted(COMMANDS.items())
                if key in n or key in d.lower() or key in e.lower() or key in c.lower()]
        if not hits:
            print(f"suggest: nothing found for '{args.search}'. Try: suggest --list",
                  file=sys.stderr)
            return EXIT_NO_MATCH
        print(f"commands related to '{args.search}':")
        show_rows(hits)
        return EXIT_OK

    word = args.command
    if word in COMMANDS:
        print(f"'{word}' is a correct command:")
        show_rows([word])
        return EXIT_OK

    matches = find_matches(word, path_commands())
    if not matches:
        print(f"suggest: '{word}' is not a known command and nothing is close.",
              file=sys.stderr)
        print("suggest: try 'suggest --list' or 'suggest --search <word>'",
              file=sys.stderr)
        return EXIT_NO_MATCH
    print(f"'{word}' is not a known command. Did you mean:")
    show_rows(matches)
    return EXIT_OK


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # e.g. `suggest | head`
        sys.stderr.close()
        sys.exit(EXIT_OK)
```

### `test_suggest.py`

```python
"""Run with: python3 -m unittest -v test_suggest.py"""
import contextlib
import io
import unittest
import suggest


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = suggest.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class SuggestTests(unittest.TestCase):
    def test_typo_pdw_suggests_pwd(self):
        code, out, _ = run("pdw")
        self.assertEqual(code, 0)
        self.assertIn("pwd", out)
        self.assertIn("print working directory", out)

    def test_swapped_letters_sl(self):
        self.assertEqual(suggest.find_matches("sl")[0], "ls")

    def test_close_spelling(self):
        self.assertEqual(suggest.find_matches("gerp")[0], "grep")

    def test_valid_command_confirmed(self):
        code, out, _ = run("pwd")
        self.assertEqual(code, 0)
        self.assertIn("correct command", out)

    def test_nonsense_returns_1(self):
        code, _, err = run("qqqzzzxxx")
        self.assertEqual(code, 1)
        self.assertIn("nothing is close", err)

    def test_list_shows_definitions(self):
        code, out, _ = run("--list")
        self.assertEqual(code, 0)
        self.assertIn("pwd", out)
        self.assertIn("make directory", out)

    def test_search_by_meaning(self):
        code, out, _ = run("--search", "folder")
        self.assertEqual(code, 0)
        self.assertIn("mkdir", out)

    def test_no_arguments_shows_full_list(self):
        code, out, _ = run()
        self.assertEqual(code, 0)
        self.assertIn("== FILES & FOLDERS ==", out)
        self.assertIn("e.g.", out)

    def test_many_typos(self):
        cases = {"vhmod": "chmod", "mkdri": "mkdir", "gti": "git", "sodu": "sudo",
                 "cta": "cat", "toch": "touch", "pyhton3": "python3",
                 "grpe": "grep", "cler": "clear", "cp-": "cp", "chmdo": "chmod"}
        for typo, right in cases.items():
            with self.subTest(typo=typo):
                self.assertEqual(suggest.find_matches(typo)[0], right)

    def test_extra_letter_offers_ls(self):
        self.assertIn("ls", suggest.find_matches("lss"))

    def test_example_shown_with_suggestion(self):
        _, out, _ = run("vhmod")
        self.assertIn("chmod +x script.sh", out)


if __name__ == "__main__":
    unittest.main()
```

### `install.sh`

```bash
#!/bin/bash
# Installs suggest for the current user. Safe to run twice.
set -e
mkdir -p "$HOME/.local/bin"
cp suggest.py "$HOME/.local/bin/suggest"
chmod +x "$HOME/.local/bin/suggest"
RC="$HOME/.zshrc"
if ! grep -q 'suggest-hook' "$RC" 2>/dev/null; then
  cat >> "$RC" << 'HOOK'

# suggest-hook: explain mistyped commands automatically
export PATH="$HOME/.local/bin:$PATH"
command_not_found_handler() {
  suggest "$1"
  return 127
}
HOOK
fi
echo "Installed. Open a NEW terminal window, then type: pdw"
```

---

## 14. References

- [Python `difflib`](https://docs.python.org/3/library/difflib.html): `get_close_matches` for similar-spelling detection
- [Python `argparse`](https://docs.python.org/3/library/argparse.html) and [`unittest`](https://docs.python.org/3/library/unittest.html)
- `man zshmisc` (search for `command_not_found_handler`) and `man zshoptions` (search for `CORRECT`): shell hook and built-in spell correction. [Verify these on your Mac.]
- [thefuck](https://github.com/nvbn/thefuck) and [tldr pages](https://tldr.sh): related tools. [Check current details before citing.]# suggest
