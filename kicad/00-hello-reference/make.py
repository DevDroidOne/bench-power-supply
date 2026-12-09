"""Lesson 0 reference circuit: 12 V source -> R1 (series part) -> R2 (load) -> ground."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from kisch import Sch

s = Sch("Lesson 0: hello")
s.text("Lesson 0: a 12 V source, a series part and a load", 25.4, 55.88, size=2.54)
s.text("R1 = the series part (2 ohm)", 63.5, 73.66)
s.text("R2 = the load (4 ohm)", 96.52, 73.66)

s.place("Simulation_SPICE:VDC", "V1", "12", 50.8, 88.9)
s.place("Device:R", "R1", "2", 76.2, 83.82, rot=90)
s.place("Device:R", "R2", "4", 104.14, 93.98)
s.place("Simulation_SPICE:0", "#PWR", "0", 76.2, 106.68)

s.connect("V1.1", "R1.1")            # V1+ to the series part
s.connect("R1.2", "R2.1")            # series part to the load
s.wire(["V1.2", (50.8, 106.68), (104.14, 106.68)])   # ground rail, split at the GND pin
s.wire(["R2.2", (104.14, 106.68)])
s.label("in", 60.96, 83.82)
s.label("out", 91.44, 83.82)
s.text(".op", 25.4, 127)
s.save(HERE, "hello")
print("wrote", os.path.join(HERE, "hello.kicad_sch"))
