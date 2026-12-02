# Final demo validation (manual, not yet signed off)

Compare this proposed checklist against the actual TA-approved requirements; update it with your own style guide and feedback.

| Requirement | Concrete acceptance test | Status |
|---|---|---|
| Hello world | Run `technical_prototypes/hello_world.py` via Streamlit, see Hello world in browser | Manual pending |
| Hello styles | Run `technical_prototypes/hello_styles.py`; compare all approved font weights, colors, icons to style guide | Manual pending |
| Direct 2D drawing | Drag bore to 32 mm and width to 10 mm; verify four options for a 12 mm shaft; use keyboard arrows | Manual pending |
| 3D rendering | Try 6201, switch to 3D, orbit, zoom, toggle section | Manual pending |
| Catalog and filtering | Try 6301 at bore 28 width 10; expect two conflicts; Make room yields bore 37 width 12 and six fits | Engine test / browser pending |
| Tradeoff and mass | Change shaft material from steel to aluminum; shaft mass falls. Explore bore change; housing mass falls | Engine test / browser pending |
| Compare and export | Compare 2–3 parts, return to Explorer; export and paste the same dimensions back | Engine test / browser pending |
| Robustness | Unsupported Ø11, invalid CAD text, reset, navigate without errors | Engine test / browser pending |
| Public access | Open deployed URL in incognito on another device, interact without signing in | Pending deployment |

Course submission still requires actual user research, team-created sketches, approved requirements, mentor review, narrated video, public GitHub link, presentation, synopsis and individual portfolio. The assignment states all design ideas must be the team's own and AI use must be credited. This package only addresses programming and technical verification support.
