# Kitchen Tech — website

Static, dependency-free site (HTML + CSS + vanilla JS) for Kitchen Tech, Harare: fitted kitchens, wardrobes and
walk-in closets, vanities, TV wall units and interiors. Serve the folder (`python -m http.server`) or deploy as-is.

## Pages
| File | Contents |
|---|---|
| `index.html` | Hero slider + typed products, intro, product slider, "what makes us special" bento over an interiors line-art panorama, 3D glass band (design / build / install), featured projects, vision & mission card, craft details, photo strip, FAQ, contact, blog |
| `about.html` | Story, stats, glass vision/mission, T·E·C·H value cards, 11 service lines |
| `services.html` | Five product rows with 3D objects, process timeline + gallery, "who we design for" shape cards |
| `projects.html` | Filterable projects, charts (projects by range / by year from the photo archive), gallery + lightbox |
| `contact.html` | Quote form, contact details, Google map, Harare map, starting-point cards |

## Editing
Edit `_src/pages/*.html`, then rebuild with `python _src/build.py` (injects header, footer, icons, shape art and map
from `_src/build.py`). Do not edit the root `*.html` files directly.

## Brand
- Charcoal `--char #303030` and signal red `--red #E30613`, from the logo
- Type: Outfit (display), Manrope (body), JetBrains Mono (labels)

## Assets
- `python -P _src/tools/build_assets.py <raw_photos> <logo.png>`: photos (from the old kitchentech.co.zw media
  library) to WebP, plus `logo-light.webp`, `mark.png`, `favicon.png`. `PHOTOS` maps names to source files.
- `python _src/tools/render3d.py`: ray-marched 3D objects (knob, handle, tap, cabinet, pendant).
- `python _src/tools/lineart.py`: interiors panorama, kitchen-tools strip and card-corner drawings.

## Before going live
1. Confirm the facts: 15+ years (old-site counter), 11 service lines, 65 gallery projects, "production within seven days".
2. Forms open the visitor's email app addressed to sales@kitchentech.co.zw. Use a form service for silent submission.
3. Add the real Facebook / Instagram URLs (currently platform home pages).
4. The old site has spam casino posts on its blog (likely a compromised WordPress). They were not carried over.
