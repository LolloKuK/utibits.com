<p align="center">
  <img src="assets/social-preview.png" width="640" alt="UTIBITS. Useful bits. Nothing more. Simple tools for an ordered life.">
</p>

<p align="center">
  <a href="https://www.utibits.com">utibits.com</a> ·
  <a href="https://www.utibits.com/justone/">JustOne.</a> ·
  <a href="mailto:bit@utibits.com">bit@utibits.com</a>
</p>

---

The website of **UTIBITS.**, a small studio that makes simple, well-ordered digital tools for everyday life. Every product has its own page here, with its privacy policy and support.

## What is here

- `/`: the studio
- `/products/`, `/about/`, `/contact/`: our products, who we are, how to write to us
- `/justone/`: JustOne., a browser extension, with `support/`, `privacy/` and `terms/`
- `/it/`: the same pages in Italian

## How it is built

Plain HTML and CSS, published with GitHub Pages. No cookies, no analytics, nothing loaded from third parties: the fonts (Sora, Inter, JetBrains Mono, SIL Open Font License) are served from `assets/fonts/`.

The pages are written by `tools/build.py` (Python 3, standard library only). After changing a text, run `python3 tools/build.py` and commit the regenerated HTML. `assets/css/brand.css` is the UTIBITS. design tokens, copied unchanged; `site.css` holds the page styles and the animations, which stop when the system asks for reduced motion. `assets/js/site.js` only adds motion: every page works without it.

To preview: `python3 -m http.server` in this folder, then open http://localhost:8000.

## License

All rights reserved. See [LICENSE](LICENSE).

---

<p align="center"><sub>UTIBITS. · Useful bits. Nothing more.</sub></p>
