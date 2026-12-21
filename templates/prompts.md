# Prompts (copy, fill the brackets, send)

These are the prompts shown on screen in the video, lightly adapted to this plugin. With the plugin installed,
`/video-edit-workflow:video-edit` does all of this for you. The prompts are useful when you want to steer.

## 01 → 02 + 03: the kickoff prompt (steps 01 to 03 in one prompt)
```
My raw video is in raw/ and my references are in references/. Style: [your direction | use template <name>].

First check the audio is actually there. Then make a rough cut: remove the dead air, retakes and filler,
checking each cut against the audio, not just the transcript. Open it in a player in the browser panel
so I can listen and trim.

While I review it, storyboard the motion graphics beat by beat, tied to my words so my trims don't break it.
Don't render anything until I've approved both.
```

## 04: the edit prompt (after "03 storyboard · approved")
```
Build the approved storyboard with HyperFrames, rendering every beat as its own clip so a change only
re-renders that beat. Have a fresh subagent that didn't build it check the rendered frames.

Then open the edit in a player in the browser panel, like a video editor: the whole video with a timeline
of beats below it, where I can jump to any beat and leave a note at an exact second.
```

## 04: notes round
```
I left you notes. Go.
```

## 05: the sound prompt
```
https://github.com/Leonxlnx/earshot  Use this as your sound library for all the sound effects we create.
```
```
The picture is approved. Add sound effects using only the sounds in sounds/, which I've listened to.
Keep them quiet enough that my voice always wins, no more than about 8 every 30 seconds, then render
one preview for me to listen to.
```

## 06: the render prompt
```
I just finished the video edit. Now I want to render this at either 4K 30fps or 1080p. I'm not totally
sure what the best way to render this is, so can you check my hardware and do some research on what the
best path forward is?
```

## 01: several hooks (say it in the kickoff)
```
I recorded three hooks at the start: hook one, hook two, hook three. The body is the same.
Do the full edit on hook one, but when we're done, create video two and three with hooks two and three.
```

## After: recolors
```
Make four recolors of this edit in the same template (e.g. noir, storm, sunset, vice pastel) for trial reels.
```

## After: template
```
I like this design. Turn it into template one so next time I can say "use template one".
```
```
Here's the raw footage and creative direction. Do everything in template one. When we're done, upgrade
template one with today's notes.
```
