# Deny Everything: The Cat on the Keyboard

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/kertsada-cyber-crime/cat-on-keyboard-deny-everything/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/kertsada-cyber-crime/cat-on-keyboard-deny-everything/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A single-panel flat-bold illustration for the make.fun bounty
**"Deny Everything: The Cat on the Keyboard"**.

An orange tabby sits on a computer keyboard, caught red-handed — wide
innocent eyes staring straight at the viewer, little "o" mouth, one paw
still pressing the teal Enter key, while the monitor behind glows with
the gibberish it just typed (`asdfghjkl;'`, `qwertyuiop`). The twist:
one keycap has popped off and is stuck to the cat's ear, letter "K"
showing. No caption, no second panel — the joke reads in one frame,
even at thumbnail size.

## How it runs

`main.py` is standard-library only: it copies the pre-rendered
`assets/entry.png` (1024×1024 PNG) to `/output/entry.png`. The image
itself was produced at build time by `gen.py`, a stdlib-only rasterizer
and hand-written PNG encoder (no Pillow, no network).

```sh
python3 -P -s main.py   # writes /output/entry.png
```

## Files

- `main.py` — the entry program (stdlib only, copies the image)
- `gen.py` — build-time image generator (stdlib only)
- `assets/entry.png` — the 1024×1024 entry image
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
