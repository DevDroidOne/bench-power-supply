"""Lesson 1 (B): 30 V transformer + bridge + 47 000 uF + 3.8 ohm load (about 10 A).
Usage: python3 make.py [cap [phase [outdir]]]   (defaults: 47000u, 0, this folder)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from rectifier import build

cap = sys.argv[1] if len(sys.argv) > 1 else "47000u"
phase = sys.argv[2] if len(sys.argv) > 2 else "0"
out = sys.argv[3] if len(sys.argv) > 3 else HERE
build(out, "full-rectifier", "Lesson 1 (B): the full-size rectifier for the 10 A bench supply", 30, 42.43, "0.1", cap, "3.8", phase,
      notes=["Same circuit as 01a, scaled up: a 30 V RMS secondary (42.43 V peak), a big 47 000 uF (47 mF) capacitor and a 3.8 ohm load (about 10 A).",
             "Watch the diode current: it flows only in short, tall spikes at the voltage peaks, much bigger than the 10 A the load takes.",
             "Switch-on: with phase=90 the source starts at its peak and the empty capacitor draws a huge surge (see lesson text).",
             "Diode model (Sim.Params): is=5.5n n=1.5 rs=0.0123, about 0.75 V at 1 A, 0.95 V at 10 A, 1.06 V at 17.5 A."])
print("wrote", out, "cap", cap, "phase", phase)
