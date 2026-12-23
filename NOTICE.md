# Credits and third-party material

## The workflow

The six-step workflow and the design of the browser editors are reconstructed from
["Claude Code video editing"](https://www.youtube.com/watch?v=EYzW3slyG24) by **Chase AI**. The prompts in
`skills/editbay/templates/prompts.md` are lightly adapted from prompts shown on screen in that video.
Everything in this repo, the prompts included, is released under the [MIT licence](LICENSE).

This is an independent re-creation. It contains none of the code from Chase AI's own `/claude-edit` skill or
player, and it is not affiliated with or endorsed by Chase AI.

## Tools it uses

None of these are bundled. They are installed separately, under their own licences.

| Project | Author | Licence | Used for |
|---|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HeyGen | Apache-2.0 | Motion graphics and rendering |
| [earshot](https://github.com/Leonxlnx/earshot) | Leonxlnx | MIT | Suggested sound library |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | SYSTRAN | MIT | Word-timed transcripts |
| [Playwright](https://github.com/microsoft/playwright) | Microsoft | Apache-2.0 | Stills and checks |
| [FFmpeg](https://ffmpeg.org) | FFmpeg developers | LGPL/GPL, depending on the build | Audio and video processing |
