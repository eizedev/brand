# brand

Logos, icons and preview images of [eizedev](https://github.com/eizedev) and his projects, with
the scripts that draw them. Every image here is generated, so a change is made in a build script
and the image is rebuilt, never edited by hand.

![aiosynologysrm overview](aiosynologysrm/overview.png)

## What is where

| Folder | What |
| --- | --- |
| [`eizedev/`](eizedev/) | the personal ❯e_ logo: avatar, icons, marks, wordmarks, social preview, favicons |
| [`aiosynologysrm/`](aiosynologysrm/) | icon, README header and social preview of [aiosynologysrm](https://github.com/eizedev/aiosynologysrm) |
| [`ha-synology-srm-router/`](ha-synology-srm-router/) | Home Assistant icon, README header and social preview of [ha-synology-srm-router](https://github.com/eizedev/ha-synology-srm-router); same mark as aiosynologysrm |
| [`aiosnmpswitch/`](aiosnmpswitch/) | icon, README header and social preview of [aiosnmpswitch](https://github.com/eizedev/aiosnmpswitch) |
| [`ha-managed-switch/`](ha-managed-switch/) | Home Assistant icon, README header and social preview of [ha-managed-switch](https://github.com/eizedev/ha-managed-switch); same mark as aiosnmpswitch |
| [`managed-switch-card/`](managed-switch-card/) | README header and social preview of [managed-switch-card](https://github.com/eizedev/managed-switch-card), archived: the card is part of [ha-managed-switch](https://github.com/eizedev/ha-managed-switch) |
| [`powershell-universal-components/`](powershell-universal-components/) | icon, README header and social preview of [powershell-universal-components](https://github.com/eizedev/powershell-universal-components) |
| [`pivotkit/`](pivotkit/) | icon, README header and social preview of [pivotkit](https://github.com/eizedev/pivotkit) |
| [`pagestone/`](pagestone/) | icon, README header and social preview of [pagestone](https://github.com/eizedev/pagestone) |
| [`docs-site/`](docs-site/) | design and build of the documentation websites (GitHub Action) |
| [`lib/brand.py`](lib/brand.py) | shared palette, font outlines, SVG and PNG output |
| [`fonts/`](fonts/) | DejaVu Sans Mono Bold and Inter (ExtraBold, Medium) with their licenses |

Each project folder has a `build.py`, an `overview.png` contact sheet to review all variants at a
glance, and its output files.

## Style

All marks use the [One Dark](https://github.com/joshdick/onedark.vim) palette on dark
backgrounds and One Light on light ones. Lettering is DejaVu Sans Mono Bold, converted to paths,
so the SVGs look the same everywhere without the font installed. Where a preview should match its
documentation site, which shows the system sans-serif, the lettering is [Inter](https://rsms.me/inter/)
instead, set like the site's headings (ExtraBold, tracking -0.03em); the pivotkit social preview does
this.

| Role | Dark | Light |
| --- | --- | --- |
| Background | `#272e3d` | `#ffffff` |
| Green | `#98c379` | `#50a14f` |
| Blue | `#61afef` | `#4078f2` |
| Yellow | `#e5c07b` | `#c18401` |
| Text | `#e6e9ef` | `#1f2430` |

## Building

You need [uv](https://docs.astral.sh/uv/) and `rsvg-convert` (macOS: `brew install librsvg`,
Debian/Ubuntu: `apt install librsvg2-bin`). The scripts declare their own Python dependencies.

```sh
uv run eizedev/build.py
uv run aiosynologysrm/build.py
uv run ha-synology-srm-router/build.py
uv run aiosnmpswitch/build.py
uv run ha-managed-switch/build.py
uv run managed-switch-card/build.py
uv run powershell-universal-components/build.py
uv run pivotkit/build.py
uv run pagestone/build.py
```

## Documentation websites

Every project's documentation site is built with [Zensical](https://zensical.org/) and the design in
[`docs-site/site.css`](docs-site/site.css): the icon's colours (router blue, access point green, mesh
yellow) on cards and headings, a hero on the start page, plain tables with visible code. The
action in [`docs-site/`](docs-site/action.yml) adds the design and the shared footer, which links
[eize.dev](https://eize.dev/) after each site's `copyright` text, and builds the site strictly into
`site/`. The Zensical version is set in [`docs-site/requirements.in`](docs-site/requirements.in);
[`docs-site/requirements.txt`](docs-site/requirements.txt) locks it with every package it needs, by
version and hash, and the action installs exactly those. Dependabot keeps the action and the packages
current here. How a change reaches a project depends on how it pins the action:

- A project that pins a tag (`@<sha> # vX.Y.Z`) gets a Dependabot pull request after a new tag here.
- A project that pins a commit of `main` (`@<sha> # main`) gets one for a new commit here, without a tag.
- A container image that builds the site reads the same commit as `BRAND_COMMIT`. Dependabot moves only
  the workflow, so the image's commit and checksums are moved by hand. The image fetches
  `requirements.txt` and each file the action adds, `site.css`, `image-zoom.js` and
  `partials/copyright.html`, with its checksum. It installs with
  `pip install --require-hashes --only-binary :all:`.

A project needs:

- `zensical.toml`, starting from [`docs-site/example/zensical.toml`](docs-site/example/zensical.toml)
  (`extra_css = ["assets/site.css"]`, `extra_javascript = ["assets/image-zoom.js"]`, `font = false`,
  `custom_dir = "overrides"`, the two palettes);
- a `copyright` text in `zensical.toml`: the footer link follows it, and the action fails the build
  when the link is missing;
- `overrides/partials/.gitignore` with the line `copyright.html`: the action copies the footer in
  and owns that path, so a project keeps no `copyright.html` of its own there. The file keeps the
  folder for local previews and container builds, since Zensical stops when `custom_dir` is missing;
- its pages in `docs/`, the icon as `docs/assets/icon.svg` (the hero shows it);
  `docs/assets/site.css` and `docs/assets/image-zoom.js` in `.gitignore`, the action copies them in;
- a workflow that checks out the project, runs `eizedev/brand/docs-site@<sha> # vX.Y.Z` (or a
  commit of `main`, see above), uploads `site/` with `actions/upload-pages-artifact` and deploys
  it with `actions/deploy-pages`;
- the start page markup from [`docs-site/example/docs/index.md`](docs-site/example/docs/index.md)
  (`hero`, `cards`).

### Pictures

[`docs-site/image-zoom.js`](docs-site/image-zoom.js) opens a picture of a page alone after a click or a
tap, with pinch zoom on a phone; a picture that links to a larger file of the site opens that one.
Pictures without alt text, in a link to a page, or in an element with the class `no-zoom` stay as they
are: give live examples that class, or a click on their pictures no longer reaches them. To add it to an
existing site:

- add the `extra_javascript` line and the `.gitignore` line from the list above, and delete a copy of
  the script the project has. The action warns while the line in `zensical.toml` is missing;
- fetch `image-zoom.js` wherever the project fetches `site.css` itself: the commands of its local preview,
  a container image that builds the site and its tests. Without it the pages ask for a missing file.

[`docs-site/test_image_zoom.py`](docs-site/test_image_zoom.py) tests it on the example in a browser.

A README on GitHub cannot run it, and GitHub gives a light and dark pair (`<picture>`) no link. Link such
a screenshot to its light file on the documentation site, since a link cannot follow the theme:
`<a href="https://<site>/assets/<name>-light.png"><picture>…</picture></a>`.

### Local preview

From the project's root, with the files of the commit the project pins:

```sh
(
  set -eu
  brand="https://raw.githubusercontent.com/eizedev/brand/<sha>/docs-site"
  venv=$(mktemp -d)
  curl -fsSo docs/assets/site.css "$brand/site.css"
  curl -fsSo docs/assets/image-zoom.js "$brand/image-zoom.js"
  curl -fsSo overrides/partials/copyright.html --create-dirs "$brand/partials/copyright.html"
  curl -fsSo "$venv/requirements.txt" "$brand/requirements.txt"
  uv venv --no-config --no-project --python '>=3.12' "$venv/docs-site"
  uv pip install --no-config --no-cache --python "$venv/docs-site" --require-hashes --only-binary :all: \
    --requirement "$venv/requirements.txt"
  "$venv/docs-site/bin/zensical" serve
)
```

## Using the images in a project

Copy the generated files the project needs into that project's repository (for example
`assets/`) and reference them relatively, so the README also works in forks. Keep the source here.

## Adding a project

Create `<project>/build.py` next to the existing ones, import the shared parts from
`lib/brand.py`, write the output into the project folder and add a row to the table above. Icons
that are shown small get a simplified variant from 32 px down, as `aiosynologysrm` does.

## License

Scripts are MIT, the ❯e_ logo is all rights reserved, project images are CC BY 4.0. Details: [LICENSE.md](LICENSE.md).
