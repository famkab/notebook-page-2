# Notebook portfolio

Built with [Eleventy](https://www.11ty.dev/). GitHub Actions builds the site and deploys it to Pages on every push to `main`.

## Preview on your computer

1. Install Node 22 or newer (once).
2. In this folder, run `npm install` (once, and again after `package.json` changes).
3. Run `npm start` and open http://localhost:8080.

## Checks

GitHub Actions builds the site and runs three checks on every push. On `main` a failing check stops the deploy, so the live site only changes when all three pass.

| Check | Command | What it looks at |
|---|---|---|
| HTML | `npm run check:html` | Valid markup and ARIA, with the rules in `.htmlvalidate.json` |
| Links | `npm run check:links` | Every internal link, `#anchor`, image, script, stylesheet and font resolves |
| Accessibility | `npm run check:a11y` | axe-core, WCAG 2.1 A and AA, every page in day and night mode. Serious and critical findings fail; others are listed |

To run them on your computer: `npm run build`, then `npm run check`. The accessibility check uses Chrome.

## Where things live

- Pages: the `.html` files at the top level. Each keeps its address, so `beeline.html` publishes as `beeline.html`. A page starts with front matter (title, description, paper, header, footer, page styles) and then holds only its own content.
- Page shell: `_includes/layouts/notebook.njk` builds the head, the sheet, the header, the footer and the Pages menu around every page.
- Header, footer and Pages menu: `_includes/partials/`. The header and footer read the `header:` and `footer:` fields in each page's front matter. `tone` is one of `sage`, `lilac`, `honey`, `rose` or `slate`.
- Pages menu order: `_data/pages.json`. Add a new page there to list it.
- Projects: `_data/projects.json` holds each project's number, organisation, pages, tone, role and status. Project pages point at it with `project:` in their front matter, and the header chip, header status, footer status and homepage badge all read from it. To change a status, edit it there.
- Shared look and behaviour: `assets/notebook.css` and `assets/notebook.js`.
- Images: `assets/img/`. Fonts: `assets/fonts/` (Newsreader, Silkscreen, Figtree, self-hosted from Fontsource under the SIL Open Font License) and `assets/excalifont.woff2`. Every page preloads Newsreader and Silkscreen.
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

## Classes for page content

Page content uses small classes built on the tokens, so `class="mono fs-10 ls-06 c-muted"` replaces a long `style` attribute. They live in the utilities block of `assets/notebook.css`.

| Family | Classes | Sets |
|---|---|---|
| Typeface | `mono` · `hand` | Silkscreen · Excalifont. Body text is Newsreader by default |
| Size | `fs-8` to `fs-36` | font size in px |
| Spacing and leading | `ls-04` `ls-06` `ls-08` · `lh-100` to `lh-160` | letter spacing in hundredths of an em · line height × 100 |
| Weight and style | `fw-400` `fw-600` · `italic` · `nowrap` · `no-underline` · `ta-left` `ta-center` `ta-right` | |
| Colour | `c-` + any token, e.g. `c-muted`, `c-honey-deep` | text colour |
| Layout | `flex` `grid` `block` `inline-flex` · `col` `wrap` · `gap-2` to `gap-32` · `items-start` `items-center` `items-baseline` `items-end` · `justify-center` `justify-between` `justify-end` · `flex-1` `flex-none` | flex and grid |
| Box | `m-0` `mt-auto` `p-0` `w-full` `h-auto` `relative` `border-box` `list-none` | |

One-off values (a particular width, padding or border) stay in the element's `style` attribute. The app mockups (`data-keep`) and SVG figures keep their own styles, since they show other products.

After adding a class from these families to a page, run `python3 tools/utilcss.py .` to regenerate the block. It writes only the classes the pages use.
