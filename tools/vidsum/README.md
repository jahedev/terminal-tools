# vidsum

Downloads a video's subtitles and has an AI summarize them, with timestamps you can click. Works with Arabic and English videos.

## Install or update

    curl -fsSL https://raw.githubusercontent.com/jahedev/terminal-tools/main/install.sh | bash -s -- vidsum
    brew install yt-dlp

The first time, it asks how you want your summaries: which AI, how long, and so on. When you update, it offers the questions again; press Return to keep what you have.

Then open a new Terminal window. `vidsum --check` shows which AIs are ready on your Mac.

## Everyday use

Copy a video link in your browser, then type this in Terminal:

    vidsum

It uses the link on your clipboard. You can also give the link yourself, in quotes:

    vidsum "https://www.youtube.com/watch?v=..."

The quotes matter: without them, Terminal trips over the `?` in the link.

## Switches

**Which AI**

| Switch | AI | Needs |
|---|---|---|
| `-c` | Claude | Claude Code, signed in (`claude`) |
| `-g` | ChatGPT | Codex, signed in (`codex`) |
| `-m` | Gemini | Antigravity CLI, signed in (`agy`) |
| `-d` | DeepSeek | your API key, see below |
| `-l` | a local Ollama model | the Ollama app and a model |

**How long**

| Switch | Summary | 10-minute video | 1.5-hour video |
|---|---|---|---|
| `-1` | short: an overview and the main points | about 120 words | about 280 words |
| `-2` | normal: a section outline (the default) | about 300 words | about 1,100 words |
| `-3` | detailed: arguments, evidence and examples | about 650 words | about 2,650 words |

**Everything else**

| Switch | What it does |
|---|---|
| `-v` | open the result in your browser, with the video beside it |
| `-n` | no timestamps: the summary groups ideas by subject and reads as one piece |
| `-w` | also save a web page copy beside the `.md` file |
| `-p "..."` | use your own prompt instead of a summary |
| `-p @file.txt` | read your prompt from a file |
| `-o path` | save the result to this file or folder |
| `-f` | let `-o` replace a file that exists |
| `-t` | transcript only, no AI |
| `-i English` | language of the summary or answer, for this run |
| `-k` | keep the video's own language for this run, whatever your default is |
| `-s ar` | choose the subtitle language |
| `-M name` | choose a specific model, see below |
| `-r` | download the transcript again instead of using the saved one |
| `-b chrome` | use your browser's YouTube sign-in if YouTube asks for one |

Single-letter switches join together: `-d3v` means DeepSeek, detailed, and open it.

## Examples

    vidsum -v                           clipboard link, your defaults, open it
    vidsum -g1                          ChatGPT, short
    vidsum -d3v                         DeepSeek, detailed, open it
    vidsum -p "List every hadith mentioned, with its timestamp"
    vidsum -p @questions.txt -o ~/Desktop/answers.md
    vidsum -n3v                         detailed, no timestamps, open it
    vidsum -c -M opus                   Claude, with the Opus model
    vidsum -i English                   an Urdu or Arabic video, summarized in English
    vidsum -t                           just the transcript
    vidsum --last                       open the last result again
    vidsum "PLAYLIST_LINK"              every video in a playlist

## Choose the language

Summaries, and answers to your own prompts, are in the video's language unless you say otherwise. To always get English, whatever the video is in:

    vidsum --set language=English

Then, for one run:

    vidsum -k                           the video's own language
    vidsum -i Arabic                    another language

`vidsum --set language=` goes back to the video's own language for good. The transcript always stays in the video's language.

## Choose a model

`-M` picks the model for one run, together with the switch for its AI:

    vidsum -c -M opus
    vidsum -l -M gemma3:12b

To always use it, save it. Each AI keeps its own:

    vidsum --set claude-model=opus
    vidsum --set chatgpt-model=MODEL_NAME

| AI | Model names |
|---|---|
| Claude | `opus`, `sonnet`, `haiku`, `fable`, or a full model name |
| ChatGPT | such as `gpt-5.6-sol`, `gpt-5.6-terra` or `gpt-5.6-luna`; run `codex`, then type `/model` to see yours |
| Gemini | run `agy models` |
| DeepSeek | `deepseek-flash` (used unless you choose), `deepseek-v4-pro` |
| Ollama | run `ollama list` |

If you choose nothing, Claude, ChatGPT and Gemini use the default set in their own apps for Terminal.

## The page that `-v` opens

The video sits beside the summary. Click a time and the video plays from there, on the same page. The point being discussed is highlighted as the video plays. Switch to Transcript to read the full text the same way.

- Hold Command and click a time to open it on YouTube instead.
- Some channels don't allow their videos on other pages. Times then open on YouTube.
- To open an older result: `vidsum --last`, or `vidsum ` followed by a saved `.md` file. Neither uses the AI again.
- The page comes from a small server that only your Mac can reach. It stops about 15 minutes after you close the page, so an old tab may not reload. Use `vidsum --last`.

## Set your defaults

    vidsum --setup

It asks one question at a time: AI, model, length, timestamps, opening the page, language, web page copy and folder. Press a number, or use the arrows and Return. Return alone keeps the marked answer, `b` goes back, and `q` leaves without saving. A switch still beats your defaults for one run.

You can also change one setting at a time:

    vidsum --set engine=chatgpt
    vidsum --set length=short
    vidsum --set view=yes

`vidsum --set` alone shows your settings. An empty value, such as `vidsum --set length=`, goes back to normal.

| Setting | Values |
|---|---|
| `engine` | claude, chatgpt, gemini, deepseek, ollama |
| `length` | short, normal (or medium), detailed (or long) |
| `view` | yes, no |
| `times` | yes, no (`--times` turns them on for one run) |
| `html` | yes, no |
| `language` | such as English or Arabic (`-k` ignores it for one run) |
| `folder` | where everything is saved |
| `claude-model`, `chatgpt-model`, `gemini-model`, `deepseek-model`, `ollama-model` | a model name |
| `deepseek-url` | another host for DeepSeek, see below |

With no engine set, vidsum uses the first of these it finds: Claude, ChatGPT, Gemini, DeepSeek, Ollama.

## Where files go

Everything is in `Video Summaries` in your home folder, one folder per video:

    Video Summaries/
      Video title - ID/
        transcript.md
        summary-short-claude.md
        summary-detailed-deepseek.md
        custom-chatgpt.md

If you choose a model, its name is added, and `-n` adds `no-times`. A second result of the same kind gets a number, so nothing is replaced. With `-o`, the result goes where you say and the transcript still goes here.

The transcript is downloaded once. Later runs on the same video use the saved copy, whichever AI or length you pick. Add `-r` to download it again.

The page that `-v` opens is made fresh from the `.md` file each time, so it isn't kept. Add `-w` to save a copy. In a saved copy the times open YouTube, because YouTube doesn't play inside pages opened from a file.

## DeepSeek key

    vidsum --key

Paste the key when asked; nothing shows as you paste. It is stored in your Mac's Keychain. DeepSeek charges your account for each use.

If your key is from DeepInfra instead of DeepSeek, also run these, with the model name as DeepInfra's site shows it:

    vidsum --set deepseek-url=https://api.deepinfra.com/v1/openai
    vidsum --set deepseek-model=MODEL_NAME

## Good to know

- Automatic subtitles often get names, verses and hadith wrong. Check quotations against the video.
- A timestamp marked with a warning sign lies past the end of the video, so the AI made it up.
- The transcript is sent to the AI you choose. Only Ollama with a local model keeps it on your Mac.
- A video with no subtitles at all can't be summarized.

## If something goes wrong

| Problem | Try |
|---|---|
| `command not found: vidsum` | open a new Terminal window |
| YouTube asks you to sign in, or error 429 | add `-b chrome`, or wait a while |
| Subtitle downloads stop working | `brew upgrade yt-dlp` |
| An AI "did not answer" | run its command once on its own and sign in |
