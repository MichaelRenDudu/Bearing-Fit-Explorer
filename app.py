"""Bearing Fit Explorer. AI-assisted implementation; see ATTRIBUTION.md."""
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from engine import (DEFAULT, MATERIALS, BY_ID, LIMITS, available, fits, reasons, weights,
                    bearing_weight, housing_weight, make_room, summarize, export_dimensions, parse_dimensions, validate)

st.set_page_config(page_title='Bearing Fit Explorer',page_icon='⚙️',layout='wide')
from styles import apply_styles, heading
apply_styles()
component=components.declare_component('joint_drawing',path=str(Path(__file__).parent/'components'/'joint'))
s=st.session_state
initial={**DEFAULT,'sm':'Carbon steel','hm':'Aluminum 6061','radial':0.,'axial':0.,'trial':None,'comparison':[],'page':'Setup','mode':'2D section','show_dims':True,'section':False,'notice':'','error':'','last_event':None,'cad_text':''}
for k,v in initial.items():
    if k not in s: s[k]=v.copy() if isinstance(v,list) else v
# Preserve widget-backed values across navigation, including when a widget is hidden.
for k in ('d','length','bore','width','sm','hm','radial','axial','mode','show_dims','section','cad_text'):
    s[k]=s[k]
if 'pending' in s:
    s.update(s.pop('pending'))

def reset():
    previous_event=s.last_event
    for k,v in initial.items(): s[k]=v.copy() if isinstance(v,list) else v
    s.last_event=previous_event
    s.pop('compare_widget',None)

def navigate(page): s.page=page

def shaft_changed():
    if s.d is None: s.d=DEFAULT['d']
    s.bore=max(s.bore,float(s.d+4)); s.trial=None; s.comparison=[]; s.pop('compare_widget',None)

def room(b):
    old=s.bore; before=summarize(s.d,s.bore,s.width)[0]
    s.bore,s.width=make_room(b,s.bore,s.width); s.trial=b['id']
    s.notice=f"Made room for {b['id']}: {((s.bore-old)/2):.1f} mm per wall removed; {summarize(s.d,s.bore,s.width)[0]-before:+d} fitting options."

def toggle(bid):
    s.pop('compare_widget',None)
    if bid in s.comparison: s.comparison=[x for x in s.comparison if x!=bid]
    elif len(s.comparison)<3: s.comparison=[*s.comparison,bid]

def import_cad():
    try:
        result=parse_dimensions(s.cad_text,s.length)
        if result['d']!=s.d: s.trial=None; s.comparison=[]; s.pop('compare_widget',None)
        s.update(result); s.error=''; s.notice='Dimensions imported successfully.'
    except ValueError as e: s.error=str(e)

def restore_number(key):
    if s[key] is None:
        s[key]=max(float(s.d+4),DEFAULT[key]) if key=='bore' else DEFAULT.get(key,0.)

def controls():
    a,b,c,d=st.columns(4)
    a.number_input('Shaft Ø (mm)',6,30,key='d',on_change=shaft_changed)
    b.number_input('Shaft length (mm)',20.,200.,step=5.,key='length',on_change=restore_number,args=('length',))
    c.number_input('Housing bore Ø (mm)',float(s.d+4),44.,step=.5,key='bore',on_change=restore_number,args=('bore',))
    d.number_input('Available width (mm)',4.,20.,step=.5,key='width',on_change=restore_number,args=('width',))
    with st.expander('Materials and loads',expanded=s.page=='Setup'):
        a,b=st.columns(2); a.selectbox('Shaft material',list(MATERIALS),key='sm'); b.selectbox('Housing material',list(MATERIALS),key='hm')
        a.number_input('Radial load (N; 0 = unknown)',min_value=0.,step=100.,key='radial',on_change=restore_number,args=('radial',)); b.number_input('Axial load (N; 0 = unknown)',min_value=0.,step=100.,key='axial',on_change=restore_number,args=('axial',))
        st.caption('Materials affect estimated mass only. Loads are contextual; geometric fit is not a bearing-life or safety check.')

def svg_joint(b):
    result=component(d=s.d,length=s.length,bore=s.bore,width=s.width,bearing=b,show_dims=s.show_dims,shaft_color=MATERIALS[s.sm]['color'],housing_color=MATERIALS[s.hm]['color'],key='joint_canvas',default=None)
    if isinstance(result,dict) and result.get('event')!=s.last_event:
        s.last_event=result.get('event')
        try:
            updated=validate(result['d'],result['length'],result['bore'],result['width'])
            if updated['d']==s.d:
                before=summarize(s.d,s.bore,s.width)[0]; after=summarize(s.d,updated['bore'],updated['width'])[0]
                if any(s[k]!=v for k,v in updated.items()):
                    s.pending={**updated,'notice':f"Joint updated: {after-before:+d} fitting options."}; st.rerun()
        except (ValueError,KeyError,TypeError): pass

def model(b,section=False):
    f=go.Figure(); theta=np.linspace(0, np.pi if section else 2*np.pi,64)
    def surf(x,y,z,color,name,opacity=1):
        f.add_surface(x=x,y=y,z=z,surfacecolor=np.zeros_like(x),colorscale=[[0,color],[1,color]],showscale=False,name=name,hovertemplate=name+'<extra></extra>',opacity=opacity,lighting=dict(ambient=.65,diffuse=.8,specular=.35))
    def tube(ri,ro,length,color,name,opacity=1):
        t,z=np.meshgrid(theta,[-length/2,length/2]);
        for r in [ro,ri] if ri else [ro]: surf(r*np.cos(t),r*np.sin(t),z,color,name,opacity)
        t,r=np.meshgrid(theta,[ri,ro]);
        for end in [-length/2,length/2]: surf(r*np.cos(t),r*np.sin(t),np.full_like(t,end),color,name,opacity)
        if section:
            r,z=np.meshgrid([ri,ro],[-length/2,length/2]);
            for sign in [-1,1]: surf(sign*r,np.zeros_like(r),z,color,name,opacity)
    tube(0,s.d/2,s.length,MATERIALS[s.sm]['color'],'Shaft'); tube(s.bore/2,25,s.width,MATERIALS[s.hm]['color'],'Housing',.45 if not section else 1)
    if b:
        ri,ro=b['d']/2,b['D']/2; gap=ro-ri; color='#7ca9db' if fits(b,s.bore,s.width) else '#d89037'
        tube(ri,ri+gap*.22,b['B'],color,'Inner race'); tube(ro-gap*.22,ro,b['B'],color,'Outer race')
        u,v=np.meshgrid(np.linspace(0,2*np.pi,16),np.linspace(0,np.pi,10)); radius=min(gap*.26,b['B']*.36); pitch=(ri+ro)/2
        for a in np.linspace(0,2*np.pi,10,endpoint=False):
            if section and a>np.pi: continue
            surf(pitch*np.cos(a)+radius*np.sin(v)*np.cos(u),pitch*np.sin(a)+radius*np.sin(v)*np.sin(u),radius*np.cos(v),'#b9c8d8','Ball')
    f.update_layout(height=440,margin=dict(l=0,r=0,t=0,b=0),paper_bgcolor='white',font=dict(family='IBM Plex Sans, Arial',color='#4b5b68'),scene=dict(aspectmode='data',xaxis_title='mm',yaxis_title='mm',zaxis_title='mm',camera=dict(eye=dict(x=1.7,y=1.5,z=1.1)),dragmode='orbit'),uirevision='bearing-camera'); return f

def detail(b):
    st.write('Radial + axial, both directions' if b['type']=='Deep groove ball' else 'Radial + axial, one direction')
    st.write('Mount against a shaft shoulder with a retention feature.' if b['type']=='Deep groove ball' else 'Needs a shoulder or locknut on the axial-load side.')
    if b['id'] in LIMITS: st.write(LIMITS[b['id']])
    st.write(f"{'Catalog' if 'mass' in b else 'Estimated'} mass: {bearing_weight(b):.1f} g")
    if s.radial: st.write(f"Cr / entered radial load: {b['Cr']*1000/s.radial:.2f}× (context only; not life or load approval).")
    if s.axial: st.caption(f'Entered axial load: {s.axial:g} N. Axial capacity is not calculated.')
    st.markdown(f"[NSK catalog]({b['link']})")

def tray(bs,good):
    heading('Catalog explorer',f'Fits your space ({len(good)})','Geometric envelope only · millimeters')
    if not bs: st.info('Catalog coverage is limited to Ø10 and Ø12 shafts. Adjust the shaft diameter to explore available options.'); return
    sort=st.selectbox('Sort by',['Highest dynamic rating','Lightest bearing','Smallest outer diameter'],key='sort')
    key={'Highest dynamic rating':lambda b:-b['Cr'],'Lightest bearing':bearing_weight,'Smallest outer diameter':lambda b:b['D']}[sort]
    groups=[('Deep groove ball bearings',[b for b in good if b['type']=='Deep groove ball']),('Angular contact ball bearings',[b for b in good if b['type']=='Angular contact ball']),('Near misses',[b for b in bs if b not in good])]
    if not good: st.info('No bearing fits. Expand the housing or try Make room.')
    for name,items in groups:
        if not items: continue
        st.markdown(f'**{name}**')
        for b in sorted(items,key=key):
            ok=b in good; bid=b['id']
            with st.container(border=True):
                status, cls = ('Fits','ok') if ok else ('Conflict','bad')
                st.markdown(f'<div class="part-head"><span class="part-id">{bid}</span><span class="part-status {cls}">{status}</span></div><div class="part-dim">Ø{b["d"]} × Ø{b["D"]} × {b["B"]} mm</div><div class="part-rating">Dynamic rating <strong>{b["Cr"]:.2f} kN</strong></div>',unsafe_allow_html=True)
                st.progress(b['Cr']/10.7)
                if not ok: st.warning(' · '.join(reasons(b,s.bore,s.width)))
                x,y=st.columns(2); x.button('Remove trial' if s.trial==bid else 'Try in joint',key='try_'+bid,on_click=lambda bid=bid:s.update(trial=None if s.trial==bid else bid),use_container_width=True)
                y.button('Remove from compare' if bid in s.comparison else '+ Compare',key='cmp_'+bid,on_click=toggle,args=(bid,),disabled=bid not in s.comparison and len(s.comparison)>=3,use_container_width=True)
                if not ok: st.button('Make room',key='room_'+bid,on_click=room,args=(b,),use_container_width=True)
                with st.expander('Details and supplier'): detail(b)

def tradeoff(bs):
    heading('Design space','What more space unlocks','Explore the relationship between housing geometry, mass and bearing options.')
    if not bs: st.caption('No catalog data for this shaft diameter.'); return
    minimum=s.d+4; grid=sorted(set([float(minimum),44.,s.bore]+[float(x['D']) for x in bs]+list(np.arange(minimum,44.1,.5))))
    counts=[summarize(s.d,x,s.width)[0] for x in grid]; ratings=[summarize(s.d,x,s.width)[1] for x in grid]
    fig=go.Figure(go.Scatter(x=grid,y=counts,customdata=ratings,line_shape='hv',line_color='#1f5fa8',hovertemplate='Bore Ø%{x} mm<br>%{y} fits<br>Best Cr %{customdata:.2f} kN<extra></extra>'))
    fig.add_vline(x=s.bore,line_dash='dash',line_color='#b45309'); fig.update_layout(xaxis_title='Housing bore (mm)',yaxis_title='Bearings that fit',height=270,margin=dict(l=10,r=10,t=15,b=10),paper_bgcolor='white',plot_bgcolor='#fafbfc'); fig.update_yaxes(dtick=1); st.plotly_chart(fig,use_container_width=True, key='space_chart')
    target=st.slider('Explore a larger bore (mm)',float(s.bore),44.,value=float(max(s.bore,34 if s.d==12 else 30)),step=.5,key=f'target_{s.d}_{s.bore}') if s.bore<44 else 44.
    now,best=summarize(s.d,s.bore,s.width); future,newbest=summarize(s.d,target,s.width); density=MATERIALS[s.hm]['density']
    st.info(f'Ø{s.bore:g} → Ø{target:g} mm · {((target-s.bore)/2):.1f} mm removed per wall · {now} → {future} options · best Cr {best:.2f} → {newbest:.2f} kN · housing mass {housing_weight(s.bore,s.width,density):.1f} → {housing_weight(target,s.width,density):.1f} g.')
    st.button('Apply explored bore',disabled=target==s.bore,on_click=lambda:s.update(bore=target))

def compare(bs):
    heading('Part comparison','Compare bearings','Select two or three parts to compare in the same joint.')
    options=[b['id'] for b in bs]
    selection=st.multiselect('Selected bearings',options,default=[x for x in s.comparison if x in options],max_selections=3,key='compare_widget')
    s.comparison=selection
    if len(selection)<2: st.info('Choose at least two bearings.'); return
    parts=[BY_ID[x] for x in selection]; cols=st.columns(len(parts))
    for c,b in zip(cols,parts):
        with c:
            with st.container(border=True):
                st.subheader(b['id']); st.write(b['type']); st.metric('Dynamic rating',f"{b['Cr']:.2f} kN"); st.metric('Bearing mass',f'{bearing_weight(b):.1f} g'); st.write(f"Ø{b['d']} × Ø{b['D']} × {b['B']} mm")
                if fits(b,s.bore,s.width): st.success('Fits current space')
                else: st.warning(' · '.join(reasons(b,s.bore,s.width)))
                st.metric('Assembly mass',f'{sum(weights(s.d,s.length,s.bore,s.width,s.sm,s.hm,b)):.1f} g'); detail(b)
                st.button('Try this part',key='choose_'+b['id'],on_click=lambda bid=b['id']:s.update(trial=bid,page='Explore'))
    fig=go.Figure(); fig.add_bar(name='Dynamic rating (kN)',x=selection,y=[b['Cr'] for b in parts],marker_color='#1f5fa8'); fig.update_layout(height=250,margin=dict(l=15,r=15,t=15,b=15),yaxis_title='Cr (kN)'); st.plotly_chart(fig,use_container_width=True,key='compare_chart')

st.markdown("""<div class="brand-banner"><div class="brand-mark" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="#dce8f4" stroke-width="1.6"><circle cx="24" cy="24" r="20"/><circle cx="24" cy="24" r="8"/><circle cx="24" cy="24" r="14" stroke-dasharray="2 3"/><g fill="#dce8f4" stroke="none"><circle cx="24" cy="10" r="3"/><circle cx="36.1" cy="17" r="3"/><circle cx="36.1" cy="31" r="3"/><circle cx="24" cy="38" r="3"/><circle cx="11.9" cy="31" r="3"/><circle cx="11.9" cy="17" r="3"/></g></svg></div><div><div class="eyebrow">Mechanical design · bearing selection</div><h1>Bearing Fit Explorer</h1><p>Explore bearing choices within your mechanical design envelope.</p></div></div>""",unsafe_allow_html=True)
st.radio('Navigation',['Setup','Explore','Compare'],key='page',horizontal=True,label_visibility='collapsed')
with st.sidebar:
    st.header('Joint tools'); st.button('Reset joint',on_click=reset,use_container_width=True)
    with st.expander('Import from CAD',expanded=False):
        st.caption('Paste dimensions in mm. Accepts the exported text, or 3/4 numbers. No native CAD file parser.')
        st.text_area('CAD dimensions',key='cad_text',placeholder='12, 60, 28, 10'); st.button('Apply dimensions',on_click=import_cad)
        if s.error: st.error(s.error)
    st.download_button('Export dimensions for CAD',export_dimensions(s.d,s.length,s.bore,s.width),'joint_dimensions.txt',mime='text/plain',use_container_width=True)
    with st.expander('Glossary'):
        st.markdown('**Bore:** inner diameter.  \n**OD:** outer diameter.  \n**Width:** axial thickness.  \n**Cr:** catalog dynamic load rating.  \n**Radial:** sideways load.  \n**Axial:** load along shaft.  \n**Shoulder:** step locating a bearing.')
if s.notice: st.info(s.notice)
with st.container(border=True):
    heading('01 / Geometry','Joint parameters','Define the shaft and the available housing envelope.')
    controls()
bs=available(s.d); good=[b for b in bs if fits(b,s.bore,s.width)]; trial=BY_ID.get(s.trial) if s.trial in [b['id'] for b in bs] else None
count,best=summarize(s.d,s.bore,s.width)
summary=[('Fitting parts',str(count),'fit'),('Catalog candidates',str(len(bs)),''),('Best catalog Cr',f'{best:.2f} kN' if count else '—',''),('Housing wall',f'{(50-s.bore)/2:.1f} mm','')]
st.markdown('<div class="summary-strip">'+''.join(f'<div class="summary-item {cls}"><span>{label}</span><b>{value}</b></div>' for label,value,cls in summary)+'</div>',unsafe_allow_html=True)
if s.page=='Compare': compare(bs)
else:
    left,right=st.columns([1.65,1]);
    with left:
        with st.container(border=True):
            heading('02 / Joint workspace','Set up your joint' if s.page=='Setup' else 'Your joint','Drag the blue handles to explore what fits. Results update when you release.')
            st.radio('Drawing mode',['2D section','3D'],key='mode',horizontal=True)
            if s.mode=='2D section':
                st.checkbox('Show dimensions',key='show_dims'); svg_joint(trial)
            else:
                st.checkbox('Section view',key='section'); st.plotly_chart(model(trial,s.section),use_container_width=True,key='joint_3d')
            st.caption('Drawing key: shaft and housing use material colors; trial bearing is blue (fit) or amber (conflict). 3D geometry is illustrative.')
            if trial:
                if fits(trial,s.bore,s.width): st.success(f"Part {trial['id']} fits the current space.")
                else: st.warning(' · '.join(reasons(trial,s.bore,s.width)))
                st.button('Clear trial',on_click=lambda:s.update(trial=None))
            st.caption(f'Wall thickness {(50-s.bore)/2:.1f} mm · housing OD fixed at 50 mm')
            sw,hw,bw=weights(s.d,s.length,s.bore,s.width,s.sm,s.hm,trial); metrics=st.columns(4)
            for c,n,v in zip(metrics,['Assembly','Shaft','Housing','Bearing'],[sw+hw+bw,sw,hw,bw]): c.metric(n,f'{v:.1f} g')
            if s.page=='Setup': st.button('Show bearings that fit',type='primary',on_click=navigate,args=('Explore',))
        with st.container(border=True): tradeoff(bs)
    with right:
        st.button(f'Compare selected ({len(s.comparison)})',on_click=navigate,args=('Compare',),disabled=not s.comparison,use_container_width=True); tray(bs,good)
st.divider()
st.caption('Bearing Fit Explorer · Educational prototype. Catalog data inherited from original design, not independently certified. Geometric envelope checks are not tolerances, life, safety, or mounting approval.')
