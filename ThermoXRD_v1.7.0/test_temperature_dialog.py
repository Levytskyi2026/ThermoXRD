"""Regression tests for the missing-temperature prompt and mixed-instrument flow."""
import os,unittest,zipfile,csv,io
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from core import *

def scan(name,temperature,wavelength,unit="K"):
    return Pattern(name,b"10 10 1\n20 20 2\n30 15 1",temperature,unit,wavelength)

class TemperatureTests(unittest.TestCase):
    def test_missing_after_q_conversion(self):
        p=[scan("synch.xy",100,.61996),scan("lab.xy",None,1.54056)]
        s=defaults()
        self.assertEqual(wavelength_issue(p,s["axis"])["kind"],"mixed")
        set_wave_axis(s,"Q")
        self.assertIsNone(wavelength_issue(p,s["axis"]))
        self.assertEqual(temperature_issue(p),{"missing":[1],"invalid":[]})
        with self.assertRaisesRegex(ValueError,"lab.xy"):build_matrix(p,s)
        raw=[x.raw for x in p]
        assign_temperatures(p,{1:(25,"C")})
        self.assertIsNone(temperature_issue(p))
        np.testing.assert_allclose(build_matrix(p,s)["temps"],[100,298.15])
        self.assertEqual([x.raw for x in p],raw)
        self.assertEqual([x.wavelength for x in p],[.61996,1.54056])
    def test_invalid_and_atomic(self):
        p=[scan("a.xy",None,.6),scan("b.xy",-1,.6)]
        self.assertEqual(temperature_issue(p),{"missing":[0],"invalid":[1]})
        for wrong in [(25,""),(float("nan"),"C"),(-273.16,"C"),("bad","K")]:
            with self.assertRaises(ValueError):assign_temperatures(p,{0:(25,"C"),1:wrong})
            self.assertIsNone(p[0].temperature)
            self.assertEqual(p[1].temperature,-1)
        assign_temperatures(p,{0:(-20,"C"),1:(0,"K")})
        self.assertIsNone(temperature_issue(p))
        self.assertAlmostEqual(p[0].kelvin(),253.15)
        self.assertEqual(p[1].kelvin(),0.)
    def test_excluded_and_single_pattern_exception(self):
        p=[scan("a.xy",100,.6),scan("lab.xy",None,.6)]
        p[1].include=False;self.assertIsNone(temperature_issue(p))
        p[1].include=True;p[0].include=False
        self.assertIsNotNone(temperature_issue(p))
        self.assertIsNone(temperature_issue(p,allow_unassigned=True))
        m=build_matrix(p,defaults(),allow_unassigned=True)
        self.assertTrue(np.isnan(m["temps"][0]))
    def test_prompt_once_reopen_and_clear(self):
        from app import App
        p=[scan("a.xy",100,.61996),scan("b.xy",None,1.54056)]
        f=Figure();c=FigureCanvasAgg(f);calls=[]
        a=SimpleNamespace(patterns=p,s=defaults(),temp_prompt_key=None,temp_dialog_open=False,
            m=1,cache=1,render_key=1,fig=f,canvas=c,cancel_roi=lambda:None,
            mode=SimpleNamespace(get=lambda:"Heatmap"),
            status=SimpleNamespace(set=lambda *x:None),temperature_dialog=lambda issue:calls.append(issue))
        self.assertFalse(App.temperature_preflight(a));self.assertEqual(len(calls),1)
        self.assertFalse(App.temperature_preflight(a));self.assertEqual(len(calls),1)
        self.assertFalse(App.temperature_preflight(a,force=True));self.assertEqual(len(calls),2)
        assign_temperatures(p,{1:(295,"K")})
        self.assertTrue(App.temperature_preflight(a));self.assertIsNone(a.temp_prompt_key)
    def test_refresh_preflight_order(self):
        from app import App
        p=[scan("a.xy",100,.61996),scan("b.xy",None,1.54056)]
        events=[]
        a=SimpleNamespace(patterns=p,wave_dialog_open=False,temp_dialog_open=False,job=1,
            wave_preflight=lambda:events.append("wavelength") or False,
            temperature_preflight=lambda:events.append("temperature") or False)
        App.refresh(a);self.assertEqual(events,["wavelength"])
        a.wave_preflight=lambda:events.append("wavelength") or True
        App.refresh(a);self.assertEqual(events,["wavelength","wavelength","temperature"])
    def test_synthetic_series_then_gdf(self):
        p=[Pattern.load(f) for f in sorted((Path(__file__).parent/"sample_data").glob("*.xy"))]
        for a in p:a.wavelength=.61996
        b=Pattern.load(next((Path(__file__).parent/"laboratory_examples").glob("*.gdf")))
        p.append(b);self.assertIsNone(b.temperature)
        assign_wavelengths(p,{len(p)-1:1.54056})
        s=defaults();self.assertEqual(wavelength_issue(p,s["axis"])["kind"],"mixed")
        set_wave_axis(s,"Q");self.assertIsNone(wavelength_issue(p,s["axis"]))
        self.assertEqual(temperature_issue(p),{"missing":[len(p)-1],"invalid":[]})
        assign_temperatures(p,{len(p)-1:(25,"C")})
        self.assertEqual(build_matrix(p,s)["z"].shape[0],8)
        self.assertEqual(b.raw,next((Path(__file__).parent/"laboratory_examples").glob("*.gdf")).read_bytes())

if __name__=="__main__":unittest.main()
