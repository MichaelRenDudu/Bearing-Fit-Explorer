"""Standalone style proof from original Figma tokens; AI-assisted; see ../ATTRIBUTION.md."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from styles import apply_styles, TOKENS, heading
st.set_page_config(page_title='Hello styles · Bearing Fit Explorer',layout='wide')
apply_styles()
heading('Implementation prototype','Hello styles','Original Figma palette, typography and control samples.')
cols=st.columns(4)
for i,(name,color) in enumerate(TOKENS):
    with cols[i%4]:
        st.markdown(f'<div style="border:1px solid #d9dfe4;border-radius:12px;overflow:hidden;background:white;margin-bottom:12px"><div style="height:70px;background:{color}"></div><div style="padding:12px"><strong>{name}</strong><br><code>{color}</code></div></div>',unsafe_allow_html=True)
with st.container(border=True):
    st.subheader('Typography')
    for weight in (400,500,600):
        st.markdown(f'<p style="font-family:IBM Plex Sans,sans-serif;font-weight:{weight};font-size:20px">IBM Plex Sans · {weight} · Bearing Fit Explorer</p>',unsafe_allow_html=True)
    st.markdown('<p style="font-family:IBM Plex Mono,monospace;font-weight:500;font-size:18px">IBM Plex Mono · 500 · Ø12 × Ø28 × 8 mm</p>',unsafe_allow_html=True)
with st.container(border=True):
    st.subheader('Status and controls')
    st.markdown('✓ Fit · ⚠ Conflict · ↻ Reset · ⓘ Information · ↔ Resize · ↑ Import · ↓ Export')
    a,b=st.columns(2)
    a.button('Primary action',type='primary'); b.button('Secondary action')
    st.success('Fit state'); st.warning('Conflict state')
    st.number_input('Shaft diameter (mm)',value=12)
    st.radio('Drawing mode',['2D section','3D'],horizontal=True)
st.caption('This is a development-only prototype, not a user-facing page. Compare against your team’s approved style guide; icons are functional equivalents, not an exact Lucide icon inventory. Google Fonts may fall back to system fonts.')
