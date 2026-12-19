# Wedding Invite Reel Template

Turn a set of AI-generated video clips into one seamless vertical wedding invitation (1080×1920, 30 fps) that looks like a single drone shot, with animated names, blessings and RSVP text on top.

It started as a real wedding invite and has been cleaned up for reuse. All names, dates and contacts are placeholders, and the original footage, artwork and song are not included.

## Screenshots

> Placeholder: add your own stills to `docs/` and link them here.
>
> `docs/sky-invite.png` · `docs/blessing.png` · `docs/finale.png`

## How it works

1. Each clip ends on the exact frame the next one starts from, so the cuts disappear.
2. `scripts/build_film.py` joins them with FFmpeg: moves ease into a stop, hold on each board long enough to read, then ease out again.
3. `scripts/generate.mjs` fills the text overlays from `invite.config.json` and places them on the timeline.
4. [HyperFrames](https://www.npmjs.com/package/hyperframes) renders the final MP4.

## Try it

You need Node.js 22 or later, Python 3 and FFmpeg. The stand-in clips let you run everything before you have footage.

```bash
npm install
npm run fonts
npm run placeholders
npm run film:draft
npm run dev
```

## Make your own

1. Edit [`invite.config.json`](invite.config.json): names, families, dates, blessing, RSVP contact and logo.
2. Make your clips with any image-to-video tool and save them in `assets/clips/` using the names in the config. Use the last frame of one clip as the first frame of the next.
3. Put event details (haldi, mehndi, wedding) on boards or signs inside the footage itself.
4. Add a song you have the rights to in `assets/audio/` and set `music.src`.
5. Build and render:

```bash
npm run film
npm run render
```

`npm run film` uses full motion interpolation and can take a long time. Finished clips are cached, so only changed ones are rebuilt. The video is written to `renders/`.

### Clip modes

| Mode | Use it for |
| --- | --- |
| `out` | Moves that arrive somewhere; they ease into a stop |
| `hover` | Holding on a board; `keep` is the reading time in seconds |
| `in` | Moves that leave a board; they ease out of the stop |
| `plain` | No speed change |

### Timing and sound

`overlays` ties each text layer to a clip plus an offset in seconds, or to the end of the film, so it stays in place when clip lengths change. Sound effects go in `sfx`:

```json
{ "src": "assets/sfx/chime.mp3", "start": 24, "duration": 2.5, "volume": 0.18 }
```

The overlay designs are in `templates/`. `index.html` and `compositions/` are generated, so edit the config or templates instead.

Footage, music and renders are ignored by git.

## Licence

[MIT](LICENSE). The fonts (Great Vibes, Cormorant Garamond, Manrope, Tiro Devanagari Hindi) are installed from npm under the SIL Open Font License.
