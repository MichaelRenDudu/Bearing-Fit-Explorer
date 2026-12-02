# Bearing Fit Explorer · Polished edition

A desktop-browser educational tool for exploring geometric bearing fit and housing space tradeoffs. Python/Streamlit, Plotly and a small HTML/SVG/JavaScript component for direct manipulation. Adapted from the team's original Figma Make prototype.

## Run locally

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Python 3.10–3.12 is recommended (3.11 for cloud). If `python3.11` is unavailable on your Mac but the previous version ran with Python 3.10, use that existing interpreter as described below.

```bash
~/Downloads/bearing_fit_python/.venv/bin/python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Technical prototypes (run independently)

```bash
python -m streamlit run technical_prototypes/hello_world.py --server.port 8502
# In a second terminal, with the virtual environment active:
python -m streamlit run technical_prototypes/hello_styles.py --server.port 8503
```

## Public deployment

Create a new **public** GitHub repository. Push the contents of this directory (not the parent directory, and not `.venv`). On https://share.streamlit.io/ sign in with GitHub, create an app from your repo, select branch `main` and entrypoint `app.py`, choose Python 3.11 in Advanced settings if available, then deploy. Share the actual generated `streamlit.app` URL with the TA; check the link in a private browser. No API key is required. GitHub is code hosting, not the Python app server.

## Workflow

1. Set shaft and housing geometry, materials and optional loads.
2. Explore the joint by dragging the 2D handles or using numeric fields. The figure updates during drag; calculated results update on release. Arrow keys are supported.
3. Try a bearing in the joint; inspect fit/conflict, then use Make room if needed.
4. Switch to 3D, rotate/zoom, toggle section view. Geometry is simplified.
5. Select 2–3 bearings for comparison, explore the bore tradeoff, export text dimensions and import them back.
6. Standalone development-only technical proofs live in `technical_prototypes/`, outside the production navigation.

## Tests

`python -m unittest discover -s tests -v` tests the calculation and CAD text logic. `python tests/smoke_app.py` checks Streamlit screen rendering after installing dependencies. GitHub Actions is configured to run both on push. Use `DEMO_CHECKLIST.md` for human browser testing. Do not claim the browser demo passed before testing it.

## Limits

Geometric envelope, not precision tolerances, axial capacity, life prediction, or safety assessment. Twelve catalog parts (10 and 12 mm bores); other shaft diameters are explicitly unsupported. CAD import/export is text dimensions, not native CAD. The 3D model is illustrative. Direct drawing manipulation uses an embedded SVG browser component; application calculations and state are in Python. See ATTRIBUTION.md for AI/source credit.
