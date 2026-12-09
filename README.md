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
| `checkin.json` | The weekly check-in: Chuck's responses, the questions asked of each member, and the rules that mark a project as needing a response. The planned lab-weekly-report skill will read the same file |
| `src/index.html` | The page text, with `{{SCHEMATIC}}` and `{{SKILL_ROWS}}` where the generated parts go |
| `build.py` | Draws the schematic SVG and the skill-map table from `components.json`, renders the check-in from `checkin.json`, numbers the questions, and writes `docs/index.html` |
| `docs/` | The published site. GitHub Pages serves this folder from `main` |

## Updating

1. Change a step's status or text in `components.json`, a check-in question in `checkin.json`, or the page text in `src/index.html`. Refer to a question as `{q:key}` and the build writes its number.
2. Run `python3 build.py`. It needs only the Python standard library.
3. Commit `docs/index.html` with the source change and push to `main`. GitHub Pages republishes the site.

The skills themselves go into the lab's private plugin marketplace,
[Gawad-Lab-Co-Scientists](https://github.com/GAWAD-LAB-STANFORD/Gawad-Lab-Co-Scientists).
This repository is public so that GitHub Pages can serve it. Keep patient data,
unpublished results and credentials out of it.
