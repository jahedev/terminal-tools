# Terminal tools

Small commands for the Mac Terminal. Copy a line, paste it into Terminal, and open a new window.

| Tool | What it does | Guide |
|---|---|---|
| `vidsum` | Summarizes a video from its subtitles, with clickable timestamps, in Arabic or English | [Guide](tools/vidsum/README.md) |

## Install

**vidsum**

```bash
curl -fsSL https://raw.githubusercontent.com/jahedev/terminal-tools/main/install.sh | bash -s -- vidsum
```

**Every tool**

```bash
curl -fsSL https://raw.githubusercontent.com/jahedev/terminal-tools/main/install.sh | bash -s -- all
```

Some tools ask a few setup questions the first time. To update, run the same line again. To remove a tool, end the line with `--remove vidsum` instead of `vidsum`.

## Where things go

- Commands: `~/scripts/bin`, which the installer adds to your PATH
- Guides: `~/scripts/docs`
- Your own scripts can live in `~/scripts/bin` too. The installer only changes the tools you name, and it backs up a different script of the same name first.

## Versions

Each tool has its own version and `CHANGELOG.md`. To go back to an older one, open the tool's file on GitHub and choose History.
