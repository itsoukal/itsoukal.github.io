# itsoukal.github.io

Personal website of Ioannis Tsoukalas, in English (`/`) and Greek (`/el/`).
Plain HTML and CSS, no framework. It is served free by GitHub Pages at **https://itsoukal.github.io**.

## Folder layout

```
index.html, publications.html, software.html, projects.html, teaching.html   English pages
el/                                                                          Greek pages (same names)
assets/style.css, assets/favicon.svg                                         design
assets/photo.jpg                                                             your photo (add it; see below)
_source/                                                                     what the pages are built from (not published)
```

GitHub Pages does not publish folders whose names start with `_`, so `_source/` stays private to the repository files.

## Put the site online (first time, about 5 minutes)

1. Sign in to GitHub with the **itsoukal** account.
2. Create a new repository named exactly **`itsoukal.github.io`**. Make it **Public** and leave every other option unchecked.
3. On the new repository's page, click **uploading an existing file**.
4. Drag **the contents** of this folder into the browser window: all the `.html` files plus the `el`, `assets` and `_source` folders. Don't drag the outer folder itself.
5. Click **Commit changes**.
6. Go to **Settings → Pages**. Under *Build and deployment*, set Source to **Deploy from a branch**, Branch to **main**, folder **/ (root)**, and click **Save**.
7. Wait 1–2 minutes, then open https://itsoukal.github.io

## Add your photo

Save a square photo (at least 400 × 400 px) as `assets/photo.jpg` and upload it to the repository's `assets` folder.
Until it exists, the page shows the round "IT" badge instead.

## Update the content

All text lives in `_source/content.py` (both languages) and `_source/pubs.json` (publications).

1. Edit those files.
2. In a terminal inside `_source/`, run: `python build.py`
   This rewrites the pages one folder up. It needs Python 3 and nothing else.
3. Upload the changed files to GitHub again (drag and drop replaces them), and commit.

To add a paper, copy an entry in `pubs.json` and change `id`, `year`, `text` and `doi`. Types: `P` journal, `CP` conference paper,
`BC` book chapter, `CA` conference abstract, `D` discussion, `T` thesis. Your name is put in bold automatically.

## Design

The look follows the apple-design skill (web build track): system font, semantic colour tokens for light and dark mode,
frosted glass only on the top navigation bar, 44 px tap targets, and support for reduced motion, reduced transparency
and increased contrast. The one decorative element is the rainfall series (hyetograph) under the home-page header.
If you change colours in `_source/static/assets/style.css`, run `python _source/contrast_check.py` (after updating its
colour values) to confirm every text colour still reaches 4.5:1.

## Own domain (optional)

To use e.g. `tsoukalas.gr`, buy the domain, add it under **Settings → Pages → Custom domain**, and follow GitHub's DNS instructions.
Nothing in the site needs to change, except `SITE_URL` at the top of `_source/build.py` (used for search-engine links).
