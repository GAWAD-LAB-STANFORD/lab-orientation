# Gawad Lab orientation

The orientation site for new members of the Gawad Lab, published at
https://gawad-lab-stanford.github.io/lab-orientation/

It shows how a new member joins the lab's GitHub organization and Claude
workspace, sets up each project, and runs the weekly research cycle with the
lab's agent skills. The schematic is a working plan. Steps marked Planned have
no code yet.

## Layout

| Path | What it is |
| :-- | :-- |
| `components.json` | Every box in the schematic: its step, status, the existing skills, and what we will build |
| `src/index.html` | The page text, with `{{SCHEMATIC}}` and `{{SKILL_ROWS}}` where the generated parts go |
| `build.py` | Draws the schematic SVG and the skill-map table from `components.json` and writes `docs/index.html` |
| `docs/` | The published site. GitHub Pages serves this folder from `main` |

## Updating

1. Change a step's status or text in `components.json`, or the page text in `src/index.html`.
2. Run `python3 build.py`. It needs only the Python standard library.
3. Commit `docs/index.html` with the source change and push to `main`. GitHub Pages republishes the site.

The skills themselves go into the lab marketplace,
[gawad-lab-marketplace](https://github.com/GAWAD-LAB-STANFORD/gawad-lab-marketplace).
This repository is public so that GitHub Pages can serve it. Keep patient data,
unpublished results and credentials out of it.
