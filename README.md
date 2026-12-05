# Notebook portfolio

Built with [Eleventy](https://www.11ty.dev/). GitHub Actions builds the site and deploys it to Pages on every push to `main`.

## Preview on your computer

1. Install Node 22 or newer (once).
2. In this folder, run `npm install` (once, and again after `package.json` changes).
3. Run `npm start` and open http://localhost:8080.

## Where things live

- Pages: the `.html` files at the top level. Each keeps its address, so `beeline.html` publishes as `beeline.html`.
- Shared look and behaviour: `assets/notebook.css` and `assets/notebook.js`.
- Images and fonts: `assets/`.
- Build settings: `eleventy.config.js`.
- `archive/` and `glossary.html` stay on this computer only.

## Colour tokens

Defined once in `assets/notebook.css`, with light, dark and figure-keep (`data-keep`) values. Use them as `var(--name)`.

| Group | Tokens |
|---|---|
| Paper | `paper` · `paper-2` · `paper-3` · `card` · `paper-dot` · `paper-line` |
| Ink | `ink` · `ink-2` · `ink-3` · `muted` · `muted-2` · `faint` · `shadow` |
| Rules | `rule-strong` · `rule` · `rule-soft` · `rule-faint` · `rule-faint-2` · `rule-faint-3` |
| Sage | `sage-deep` · `sage-deep-2` · `sage` · `sage-tint` · `sage-soft` |
| Lilac | `lilac-deep` · `lilac-deep-2` · `lilac` · `lilac-tint` · `lilac-soft` |
| Honey | `honey-deep` · `honey` · `highlight` · `honey-tint` · `honey-soft` |
| Rose | `rose-deep` · `rose-mid` · `rose` · `rose-tint` · `rose-tint-2` · `rose-soft` |
| Slate | `slate` · `blue` · `teal` · `slate-tint` · `slate-tint-2` · `slate-soft` |

`deep` is for text on a tint, the plain name is the accent itself, and `tint` and `soft` are backgrounds.
