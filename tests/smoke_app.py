"""Streamlit smoke tests for CI; manual browser verification remains necessary."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from streamlit.testing.v1 import AppTest

def check(at):
    assert not at.exception, str(at.exception)
    return at

def button(at,label):
    return next(b for b in at.button if b.label==label)

at=check(AppTest.from_file(str(root/'app.py'),default_timeout=40).run())
assert list(at.radio[0].options)==['Setup','Explore','Compare']
check(button(at,'Show bearings that fit').click().run())
assert at.radio[0].value=='Explore'
check(button(at,'Try in joint').click().run())
check(button(at,'+ Compare').click().run())
check(button(at,'Compare selected (1)').click().run())
assert at.radio[0].value=='Compare'
check(at.multiselect[0].set_value(['6001','6201']).run())
check(at.radio[0].set_value('Explore').run())
check(at.radio[1].set_value('3D').run())
check(button(at,'Reset joint').click().run())
assert at.radio[0].value=='Setup'
for name in ('hello_world','hello_styles'):
    check(AppTest.from_file(str(root/'technical_prototypes'/f'{name}.py'),default_timeout=30).run())
print('Setup, Explore, trial, comparison, 3D, reset and standalone technical prototypes rendered.')
