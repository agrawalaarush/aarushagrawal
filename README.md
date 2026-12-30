# aarushdoesphotography

My photography and cinematography portfolio, drawn in pixel art.

**Live:** https://agrawalaarush.github.io/aarushdoesphotography/

Scroll and a pixel version of me notices you, picks up the camera and takes your picture. After the flash, a smaller me walks you through the work, from dusk to sunrise.

## What is where

| File | What it does |
|---|---|
| `index.html` | The whole page: text, layout and scripts |
| `frames.png`, `eyes.js` | The camera animation, and where the pupils go so they can follow the cursor |
| `mini.png` | The small guide's poses and walk |
| `concert-*`, `comedy-*`, `fest-*`, `film-*` | Photos and film stills |
| `art/` | Python scripts that draw the pixel art |

To change a photo, replace the file and keep its name. To change what the guide says, edit `data-say` in `index.html`.

## Run it locally

```
python -m http.server
```

Then open http://localhost:8000.

## Credits

Photos and films by Aarush Agrawal. *Bir Billing* and *Fake Plastic Trees* were edited by @saiii.mov. Pixel art and code made with Claude.

Photos are not free to reuse. Please ask first.
