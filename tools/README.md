# Image generators

Every image in `assets/` is drawn by these two scripts. Edit a script, run it again, then commit the new images.

| Script | What it draws |
|---|---|
| `gen_ascii.py` | The animated ASCII banner and the three tiles under `~/work` |
| `gen_cards.py` | The VulnTrack card, the roadmap, the project cards and the `whoami` terminal |

## Requirements

- Python 3 with Pillow (`pip install pillow`)
- The Consolas font (`consola.ttf` and `consolab.ttf`), which ships with Windows. On another system, change the font paths at the top of each script.

## Run

From the repository root:

```sh
python tools/gen_ascii.py assets                  # banner and tiles
python tools/gen_ascii.py assets --tiles-only     # tiles only (faster)
python tools/gen_cards.py assets assets/banner-still.webp
```

Each animation is saved twice: `name.webp` (animated) and `name-still.webp`, shown to visitors who turned on reduced motion.

## Keep it up to date

When a VulnTrack level is done, update `gen_cards.py` (the `stats` list in `card_vulntrack` and `done, current` in `timeline`), then run it again.
