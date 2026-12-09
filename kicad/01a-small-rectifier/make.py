"""Lesson 1 (A): 12 V transformer + bridge + 4700 uF + 15 ohm load.
Usage: python3 make.py [cap [phase [outdir]]]   (defaults: 4700u, 0, this folder)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from rectifier import build

cap = sys.argv[1] if len(sys.argv) > 1 else "4700u"
phase = sys.argv[2] if len(sys.argv) > 2 else "0"
out = sys.argv[3] if len(sys.argv) > 3 else HERE
build(out, "small-rectifier", "Lesson 1 (A): a small 12 V rectifier (AC to DC)", 12, 16.97, "0.3", cap, "15", phase,
      notes=["The mains transformer is not simulated: its secondary is a 50 Hz sine source (V1, 16.97 V peak = 12 V RMS) plus the winding resistance R1.",
             "The four diodes work as pairs: D1+D4 pass the positive half-cycle, D2+D3 the negative one. Either way dc_plus ends up positive.",
             "The capacitor C1 is topped up at each peak and supplies the load in between: the dip between peaks is the ripple.",
             "Diode model (Sim.Params): is=5.5n n=1.5 rs=0.0123, about 0.75 V at 1 A and 0.95 V at 10 A."])
print("wrote", out, "cap", cap, "phase", phase)
