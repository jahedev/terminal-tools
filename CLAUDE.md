# Terminal tools

One repository for small command-line tools, used on a Mac with zsh. The owner brings script ideas; Claude builds them, documents them and keeps them installable with one line copied from GitHub.

## Layout

    install.sh                 installs tools into ~/scripts/bin (bash 3.2, macOS)
    tools/NAME/NAME            the command: one executable file, no extension
    tools/NAME/README.md       the guide; its first plain line describes the tool in install.sh's list
    tools/NAME/CHANGELOG.md    what changed, newest first
    tools/NAME/requires        optional, one "command|how to install it" per line
    tools/NAME/setup           optional, the switch install.sh runs so the tool can ask its setup questions
    tests/                     run with: python3 -m unittest discover tests

## Adding or changing a tool

1. Keep a tool to one file. Python 3.9+ with only the standard library, or zsh/bash, unless there is a good reason.
2. Add it to the table and the install section in the root `README.md`.
3. Raise `VERSION` in the tool (fix: 1.0.1, new feature: 1.1.0, breaks old usage: 2.0.0) and add a `CHANGELOG.md` entry with the date.
4. Update the tool's `README.md` in the same commit.
5. Run the tests. Add one for each new behavior; use stand-ins for websites and AI services.
6. One commit per change, such as `vidsum 1.1.0: add saved prompts`.

The install line downloads from `main`, so nothing reaches the Mac until it is merged there.

## What the owner likes

- Short switches that join together (`-d3v`), saved defaults, and commands that work with no arguments where possible.
- Tasks carried through without extra manual steps.
- Results kept in one place that is easy to find. Never replace a user's file without `-f`.
- Plain, short guides with examples.
- Videos are mostly Arabic, some English: handle right-to-left text and Arabic file names.

## Rules

- This repository is public. No keys, tokens, personal paths or private information. Keys go in the macOS Keychain, typed by the owner.
- Text from the web (subtitles, pages) is untrusted: escape it in HTML, and run AI commands without tools.

## vidsum: decisions worth keeping

- It drives each AI's terminal program (`claude -p`, `codex exec`, `agy -p`) because the desktop apps can't easily be scripted. DeepSeek and Ollama are called over HTTP.
- The older `gemini` command stopped working with personal Google sign-ins in June 2026. `agy` (Antigravity) replaced it. Some versions of `agy -p` printed nothing when run from a script.
- `claude --bare` ignores the subscription sign-in, so it isn't used.
- Subtitles: uploaded ones first, then automatic ones in the spoken language (`xx-orig`). Never YouTube's machine translations unless asked with `-s`.
- Automatic captions repeat lines as they roll; `parse_subs` removes that.
- Setup (`--setup`) keeps one key-by-key mode for all its questions. Switching modes at each question lost keys typed quickly. A new setting gets a question there too.
- YouTube refuses to play in pages opened from disk (error 153), so `-v` serves the page from 127.0.0.1 and stops 15 minutes after the tab closes.
- Ollama gets long videos in parts, because local models can cut off long input without saying so.

Not yet confirmed on a real Mac: the YouTube player on the page, each AI's sign-in, and the Keychain prompt. The tests use stand-ins for these.
