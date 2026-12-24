# vidsum changes

## 1.2.0 - 2026-12-25

- `-k` keeps the video's own language for one run, when your default language is another one
- The guide explains how to get every summary in one language

## 1.1.0 - 2026-12-25

- `vidsum --setup` asks for your defaults one question at a time: AI, model, length, timestamps, opening the page, language, web page copy and folder
- The installer starts it the first time, and offers it again when you update
- `--set length=` also accepts `medium` (normal) and `long` (detailed)

## 1.0.0 - 2026-12-25

First version in this repository.

- Downloads subtitles in the video's own language and keeps them for later runs
- Summaries by Claude, ChatGPT, Gemini, DeepSeek or a local Ollama model, with a choice of model
- Short, normal and detailed lengths that scale with the video, or your own prompt
- With or without timestamps
- A page with the video beside the summary, where times are clickable
