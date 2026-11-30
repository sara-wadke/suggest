#!/usr/bin/env python3
"""suggest - catch mistyped shell commands and explain what commands mean."""
import argparse
import difflib
import os
import sys

__version__ = "1.0.0"

# command -> short definition (macOS/Linux terminal basics)
COMMANDS = {
    "pwd": "print working directory: show the folder you are in",
    "ls": "list: show files and folders in the current folder",
    "cd": "change directory: move into another folder",
    "mkdir": "make directory: create a new folder",
    "rmdir": "remove directory: delete an EMPTY folder",
    "rm": "remove: delete files (no Trash, cannot be undone)",
    "cp": "copy: copy files or folders",
    "mv": "move: move or rename files or folders",
    "touch": "create an empty file, or update a file's timestamp",
    "cat": "concatenate: print the contents of a file",
    "less": "view a long file one page at a time (q to quit)",
    "head": "show the first lines of a file",
    "tail": "show the last lines of a file",
    "echo": "print text to the screen",
    "grep": "search for text inside files",
    "find": "search for files by name, type or size",
    "which": "show where a command is installed",
    "man": "manual: open the help page for a command",
    "clear": "clear the terminal screen",
    "history": "show the commands you typed earlier",
    "chmod": "change mode: change who can read/write/run a file",
    "chown": "change owner: change who owns a file",
    "sudo": "run a command as administrator",
    "whoami": "show your user name",
    "date": "show the current date and time",
    "cal": "show a calendar",
    "df": "disk free: show free disk space",
    "du": "disk usage: show how big files and folders are",
    "top": "live view of running programs (q to quit)",
    "ps": "process status: list running programs",
    "kill": "stop a running program by its process id",
    "killall": "stop running programs by name",
    "ping": "check if another computer or website is reachable",
    "curl": "download or fetch a web address",
    "ssh": "secure shell: log in to another computer",
    "scp": "secure copy: copy files to/from another computer",
    "tar": "bundle or unbundle .tar / .tar.gz archives",
    "zip": "create a .zip archive",
    "unzip": "extract a .zip archive",
    "wc": "word count: count lines, words and characters",
    "sort": "sort lines of text",
    "diff": "show the differences between two files",
    "nano": "simple text editor in the terminal",
    "vim": "powerful text editor in the terminal (:q to quit)",
    "git": "track changes to code and share it",
    "python3": "run the Python 3 interpreter",
    "pip3": "install Python packages",
    "node": "run JavaScript outside the browser",
    "npm": "install and run JavaScript packages",
    "ifconfig": "show network interfaces and IP addresses",
    "uname": "show system information",
    "env": "show environment variables",
    "export": "set an environment variable for this shell session",
    "alias": "create a short name for a longer command",
    "source": "run the commands in a file inside the current shell",
    "exit": "close the current terminal session",
    # macOS specific
    "open": "(macOS) open a file, folder or app, e.g. open .",
    "pbcopy": "(macOS) copy text from the terminal to the clipboard",
    "pbpaste": "(macOS) paste the clipboard into the terminal",
    "say": "(macOS) speak text out loud",
    "caffeinate": "(macOS) keep the Mac awake while a command runs",
    "sw_vers": "(macOS) show the macOS version",
    "diskutil": "(macOS) manage disks and volumes",
    "mdfind": "(macOS) search with Spotlight from the terminal",
    "softwareupdate": "(macOS) check and install macOS updates",
    "pmset": "(macOS) power and battery settings",
    "brew": "(macOS) Homebrew: install command-line software",
    "defaults": "(macOS) read or change app and system settings",
    "system_profiler": "(macOS) show detailed hardware information",
}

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


def find_matches(word, extra=(), limit=3):
    """Return up to `limit` likely intended commands, best first."""
    word = word.lower()
    found = []
    # swapped letters ("sl" -> "ls", "pdw" -> "pwd") are the most common typo
    for c in sorted(COMMANDS):
        if c != word and len(c) == len(word) and sorted(c) == sorted(word):
            found.append(c)
    for c in difflib.get_close_matches(word, list(COMMANDS), n=limit, cutoff=0.6):
        if c not in found:
            found.append(c)
    if len(found) < limit:
        pool = [c for c in extra if c not in COMMANDS]
        for c in difflib.get_close_matches(word, pool, n=limit, cutoff=0.75):
            if c not in found:
                found.append(c)
    return found[:limit]


def describe(name):
    return COMMANDS.get(name, f"(no built-in definition; try: man {name})")


def show_rows(names):
    width = max(len(n) for n in names)
    for n in names:
        print(f"  {n.ljust(width)}  {describe(n)}")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="suggest",
        description="Check a command for typos, or look up what commands do.")
    p.add_argument("command", nargs="?", help="the command you typed, e.g. pdw")
    p.add_argument("-l", "--list", action="store_true",
                   help="list all known commands with definitions")
    p.add_argument("-s", "--search", metavar="WORD",
                   help="find commands whose definition mentions WORD")
    p.add_argument("--version", action="version", version=f"suggest {__version__}")
    args = p.parse_args(argv)

    if args.list:
        show_rows(sorted(COMMANDS))
        return EXIT_OK

    if args.search:
        key = args.search.lower()
        hits = [n for n, d in sorted(COMMANDS.items()) if key in n or key in d.lower()]
        if not hits:
            print(f"suggest: nothing found for '{args.search}'. Try: suggest --list",
                  file=sys.stderr)
            return EXIT_NO_MATCH
        print(f"commands related to '{args.search}':")
        show_rows(hits)
        return EXIT_OK

    if not args.command:
        p.error("give a command to check, or use --list / --search")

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
    except BrokenPipeError:  # e.g. `suggest --list | head`
        sys.stderr.close()
        sys.exit(EXIT_OK)
