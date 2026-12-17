# Ferralith Group Inc.

Company website, served by GitHub Pages at https://ferralith.com.

Divisions: SlipCurve, Ferralith Consulting, Ferralith Learning, Ferralith Interactive.

## Layout

- `index.html` and one folder per page (`about/`, `services/`, `slipcurve/`, `consulting/`, `learning/`, `interactive/`, `contact/`), plus `404.html`, `sitemap.xml`, `robots.txt`, `site.webmanifest`.
- `assets/site.css`: shared stylesheet.
- `assets/brand/`: Strata F logo set (SVG masters, PNG exports, favicons, app icon, lockups, social card).
- `_site-src/build.py`: writes the page HTML from one template. Run it after editing copy, then commit the output.
- `_brand-src/build.py`: regenerates `assets/brand/` (needs fontTools, rsvg-convert, ImageMagick).

Folders starting with `_` are not published. The site is static: no analytics, no forms, no server-side build.
