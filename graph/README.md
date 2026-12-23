# graph

Turns a GitHub contribution graph into a sculpture that reads one word from the front and another from the side.

- `words.js`: the two words and the block positions that satisfy both. A block may sit at (x, y) whenever x is inked in the first word and y in the second. Its weekday row becomes its height.
- `scene.js`: the animation, as a function of time.
- `render.mjs`: renders stills or the loop. `node render.mjs still dark 6` or `node render.mjs loop dark out.avif`. Needs Chrome and ffmpeg, and `days.json` (the query is in `.github/workflows/graph.yml`).
- `model.mjs`: prints the same idea as an ASCII STL, for GitHub's 3D viewer.

The workflow redraws it every night and publishes to the `graph` branch.
