"""Lesson 0b (A): a voltage divider, unloaded and with two different loads.
Usage: python3 make.py [value text for the 1 Meg load, default 1M; KiCad 7 writes it as 1Meg in the netlist]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from kisch import Sch

RB = sys.argv[1] if len(sys.argv) > 1 else "1M"
s = Sch("Lesson 0b: voltage divider")
s.text("Lesson 0b (A): how a bench supply measures its own output with a voltage divider", 20, 25, size=2.54)
s.text("V1 = 30 V stands for the supply output. Each divider cuts it by 12 (10k out of 120k in total),", 20, 33)
s.text("so 0-30 V becomes a safe 0-2.5 V signal that a control chip can read.", 20, 37)

RAIL, GND = 62, 112
s.place("Simulation_SPICE:VDC", "V1", "30", 40, 88)
s.place("Simulation_SPICE:0", "#PWR", "0", 40, GND)
xs = [90, 165, 240]
for i, x in enumerate(xs):
    s.place("Device:R", "R%d" % (2*i+1), "110k", x, 76)      # top resistor
    s.place("Device:R", "R%d" % (2*i+2), "10k", x, 96)       # bottom resistor
s.place("Device:R", "R7", RB, xs[1]+26, 92)                  # light load (b)
s.place("Device:R", "R8", "10k", xs[2]+26, 92)               # heavy load (c)

s.wire(["V1.1", (40, RAIL), (xs[0], RAIL), (xs[1], RAIL), (xs[2], RAIL)])
s.label("out30", 55, RAIL)
s.wire(["V1.2", (40, GND), (xs[0], GND), (xs[1], GND), (xs[1]+26, GND), (xs[2], GND), (xs[2]+26, GND)])
for i, x in enumerate(xs):
    t, b = "R%d" % (2*i+1), "R%d" % (2*i+2)
    s.wire([(x, RAIL), t+".1"])
    s.wire([t+".2", (x, 86), b+".1"])
    s.wire([b+".2", (x, GND)])
    s.wire([(x, 86), (x+10, 86)])
    s.label("sense_" + "abc"[i], x+10, 86)
for x, r in ((xs[1], "R7"), (xs[2], "R8")):
    s.wire([(x+10, 86), (x+26, 86), r+".1"])
    s.wire([r+".2", (x+26, GND)])
s.text("(a) unloaded: 2.500 V", xs[0]-14, 122)
s.text("(b) 1 Meg load: barely changes", xs[1]-14, 122)
s.text("(c) 10k load: drops a lot", xs[2]-14, 122)
s.text("A load on the midpoint sits in parallel with the bottom resistor and pulls the reading down.", 20, 130)
s.text("A sense input must draw almost nothing: its load must be much bigger than 10k.", 20, 134)
s.text(".op", 20, 142)
s.save(HERE, "divider")
print("wrote", os.path.join(HERE, "divider.kicad_sch"), "load value", RB)
