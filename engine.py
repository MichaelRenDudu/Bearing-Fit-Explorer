"""Geometry and catalog calculations. AI attribution: generated with OpenAI ChatGPT from the team's Figma Make prototype; see ATTRIBUTION.md."""
from pathlib import Path
from math import pi, isfinite
import json, re

CATALOG = json.loads(Path(__file__).with_name('catalog.json').read_text())
BEARINGS = CATALOG['bearings']
MATERIALS = {m['name']: m for m in CATALOG['materials']}
BY_ID = {b['id']: b for b in BEARINGS}
DEFAULT = dict(d=12, length=60.0, bore=28.0, width=10.0)
LIMITS = {'6001':'Shaft shoulder diameter 14–15.5 mm; housing shoulder up to 26 mm.', '6201':'Shaft shoulder diameter 16–17 mm; housing shoulder up to 28 mm.', '6301':'Shaft shoulder diameter 17–18 mm; housing shoulder up to 32 mm; corner radius up to 1 mm.', '6900':'Shaft shoulder diameter 12–12.5 mm; housing shoulder up to 20 mm; corner radius up to 0.3 mm.'}

def validate(d, length, bore, width):
    d, length, bore, width = map(float, (d,length,bore,width))
    if not all(map(isfinite,(d,length,bore,width))): raise ValueError('Dimensions must be finite numbers.')
    if not (6 <= d <= 30 and d.is_integer()): raise ValueError('Shaft diameter must be a whole number from 6 to 30 mm.')
    if not 20 <= length <= 200: raise ValueError('Shaft length must be 20–200 mm.')
    if not d+4 <= bore <= 44: raise ValueError(f'Housing bore must be {d+4:g}–44 mm.')
    if not 4 <= width <= 20: raise ValueError('Housing width must be 4–20 mm.')
    return dict(d=int(d),length=length,bore=bore,width=width)

def available(d): return [b for b in BEARINGS if b['d']==d]
def fits(b,bore,width): return b['D']<=bore and b['B']<=width
def reasons(b,bore,width):
    return ([f"Outer diameter {b['D']-bore:g} mm too big"] if b['D']>bore else [])+([f"Width {b['B']-width:g} mm too wide"] if b['B']>width else [])
def shaft_weight(d,length,density): return density*pi*d*d*length/4000
def housing_weight(bore,width,density): return density*pi*(50**2-bore**2)*width/4000
def bearing_weight(b): return b.get('mass',.65*pi*(b['D']**2-b['d']**2)*b['B']*7.85/4000)
def weights(d,length,bore,width,sm,hm,b=None): return (shaft_weight(d,length,MATERIALS[sm]['density']),housing_weight(bore,width,MATERIALS[hm]['density']),bearing_weight(b) if b else 0.)
def make_room(b,bore,width): return max(float(b['D']),bore),max(float(b['B']),width)
def summarize(d,bore,width):
    good=[b for b in available(d) if fits(b,bore,width)]
    return len(good),max((b['Cr'] for b in good),default=0.)
def export_dimensions(d,length,bore,width):
    validate(d,length,bore,width)
    return f'Shaft diameter {d:g} mm, shaft length {length:g} mm, housing bore diameter {bore:g} mm, width {width:g} mm'
def parse_dimensions(text,current_length=60.):
    # Accept our labelled export, JSON, or 3/4 comma/space-separated dimensions.
    text=text.strip()
    if not text: raise ValueError('Enter dimensions first.')
    if text.startswith('{'):
        try:
            v=json.loads(text); return validate(v['d'],v.get('length',current_length),v['bore'],v['width'])
        except (KeyError,TypeError,json.JSONDecodeError) as e: raise ValueError('Use JSON keys d, length, bore, width.') from e
    num=r'([+-]?\d+(?:\.\d+)?)'
    labeled=rf'Shaft diameter\s+{num}\s*mm\s*,\s*shaft length\s+{num}\s*mm\s*,\s*housing bore diameter\s+{num}\s*mm\s*,\s*width\s+{num}\s*mm'
    match=re.fullmatch(labeled,text,re.I)
    if match: return validate(*match.groups())
    parts=re.split(r'[,;\s]+',text)
    if len(parts)==3: return validate(parts[0],current_length,parts[1],parts[2])
    if len(parts)==4: return validate(*parts)
    raise ValueError('Use shaft diameter, shaft length, housing bore, width (mm), or paste an exported string.')
