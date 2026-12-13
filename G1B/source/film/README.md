# The film

`Big_Model_Fixed_GPUs_film.mp4` is drawn by the page `film.html`. Nothing in it is recorded or simulated,
except the routing in the mixture-of-experts scene, which is drawn at random and labelled as an illustration.
Every other number is a number of the paper.

## Watch it in a browser

Open `film.html#play` in a browser. `film.html#play=60` starts at second 60.

## How it is made

| File | Content |
| --- | --- |
| `film.html`, `film.css` | the stage, 1920 x 1080 pixels |
| `engine.js` | the clock. `seek(t)` puts every element into the state it has at second `t` |
| `scenes_a.js`, `scenes_b.js` | the 19 scenes, with their text and numbers |
| `capture.js` | films the page: 30 pictures per second, one video file per scene, then joined |
| `scenes.json` | what each scene says and when it starts. The project page reads this file |

The fonts are the ones of the project page (`../site/assets/fonts`).

## Render it again

You need Node.js with Playwright, a Chrome or Chromium browser, and ffmpeg.

```
cd film
node capture.js info scenes.json            # list the scenes and write scenes.json
node capture.js stills OUT title@4.6        # one picture: scene "title" at second 4.6 of that scene
node capture.js render OUT                  # all scenes (or name scenes: render OUT race end)
node capture.js join OUT OUT/Big_Model_Fixed_GPUs_film.mp4
```

`CHROME=/path/to/chrome node capture.js ...` selects the browser. After a change to one scene, render that
scene again and run `join`. The other scene files stay as they are.

The smaller copy, the poster and the short loop for a README are made from the result:

```
ffmpeg -i OUT/Big_Model_Fixed_GPUs_film.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 23 -preset slow \
       -pix_fmt yuv420p -movflags +faststart -an OUT/Big_Model_Fixed_GPUs_film_720p.mp4
node capture.js stills OUT title@4.6 && mv OUT/title_4_6.jpg OUT/poster.jpg
ffmpeg -ss 0.3 -t 10.7 -i OUT/race.mp4 -vf "fps=15,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" \
       -loop 0 OUT/film_teaser.gif
```

Then build the page with `--film OUT` (see the README of the source bundle).

## Change a number or a sentence

Text and numbers are in `scenes_a.js` and `scenes_b.js`, one block per scene. The numbers come from
`../scripts/data.py` and `../data/derived.json`. If a number changes in the paper, change it there and here.
