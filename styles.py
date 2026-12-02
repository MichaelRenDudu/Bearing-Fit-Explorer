"""Visual implementation of the team's Figma palette; AI-assisted, see ATTRIBUTION.md."""
from pathlib import Path
import streamlit as st

TOKENS = [('Primary','#1f5fa8'),('Background','#f3f5f7'),('Surface','#ffffff'),('Text','#14212b'),('Secondary','#4b5b68'),('Border','#d9dfe4'),('Success','#0b7a6b'),('Conflict','#b45309')]

def apply_styles():
    css=Path(__file__).with_name('styles.css').read_text()
    st.markdown('<style>'+css+'</style>',unsafe_allow_html=True)

def heading(kicker, title, subtitle):
    st.markdown(f'<div class="section-heading"><div class="eyebrow">{kicker}</div><h2>{title}</h2><p>{subtitle}</p></div>',unsafe_allow_html=True)
