import unittest
from engine import *

class EngineTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(len(BEARINGS),12); self.assertEqual(len(MATERIALS),9); self.assertEqual(len(available(10)),6); self.assertEqual(len(available(12)),6); self.assertEqual(available(11),[])
    def test_default(self): self.assertEqual(summarize(12,28,10),(2,6.35))
    def test_conflict(self):
        b=BY_ID['6301']; self.assertFalse(fits(b,28,10)); self.assertEqual(len(reasons(b,28,10)),2); self.assertEqual(make_room(b,28,10),(37.,12.)); self.assertTrue(fits(b,37,12))
    def test_roundtrip(self): self.assertEqual(parse_dimensions(export_dimensions(12,65,32,10)),dict(d=12,length=65.,bore=32.,width=10.))
    def test_formats(self):
        self.assertEqual(parse_dimensions('10, 26, 8',55)['length'],55)
        self.assertEqual(parse_dimensions('{"d":10,"length":55,"bore":26,"width":8}')['bore'],26)
    def test_bad_inputs(self):
        for bad in ['','12,60,13,10','12,60,28,-1','12,60,99,10','12,60,28,0','12,NaN,28,10','12.5,60,28,10','junk','{"d":12}']:
            with self.subTest(bad=bad),self.assertRaises(ValueError): parse_dimensions(bad)
    def test_weights(self):
        self.assertAlmostEqual(shaft_weight(12,60,7.85),53.27,places=1); self.assertLess(housing_weight(37,12,2.7),housing_weight(28,12,2.7)); self.assertEqual(bearing_weight(BY_ID['6201']),37)
    def test_boundaries(self):
        self.assertTrue(fits(BY_ID['6001'],28,8)); self.assertFalse(fits(BY_ID['6001'],27.99,8)); self.assertFalse(fits(BY_ID['6001'],28,7.99)); self.assertEqual(summarize(12,44,20)[0],6)
    def test_monotonic(self):
        for d in (10,12):
            counts=[summarize(d,b,20)[0] for b in range(d+4,45)]; self.assertEqual(counts,sorted(counts))
if __name__=='__main__': unittest.main()
