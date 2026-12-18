# mbulla.github.io

Personal website of Mattia Bulla (University of Ferrara): https://mbulla.github.io

A small static site generated with Python and published with GitHub Pages.

## Structure

| Path | Content |
| --- | --- |
| `content/*.md` | Page texts (home, research, people, publications, talks, news, about) |
| `content/publications.yml` | Publication list |
| `content/talks.yml`, `content/workshops.yml` | Talks and workshop invitations |
| `content/people.yml` | Group members and alumni |
| `content/posts/` | News posts (`draft: true` posts are not published) |
| `site.yml` | Name, contacts and links |
| `cv/` | CV in LaTeX |
| `assets/` | Images, stylesheet and scripts |
| `templates/` | HTML templates |
| `build.py` | Site generator |

## Build

Every push to `main` builds the site and the CV and publishes them (`.github/workflows/pages.yml`).

To preview locally (Python 3.12):

```sh
pip install -r requirements.txt
python build.py
python -m http.server 8765 --directory public
```
