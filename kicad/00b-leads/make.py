"""Lesson 0b (B): thin vs thick test leads feeding a 0.5 ohm load from 5 V."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from kisch import Sch

s = Sch("Lesson 0b: test leads")
s.text("Lesson 0b (B): why thick test leads matter at 10 A", 20, 25, size=2.54)
s.text("Each lead is 1 m of copper wire and has resistance, so it eats voltage and turns power into heat.", 20, 33)
s.text("Left: thin 0.5 mm2 leads, 0.0336 ohm each. Right: thick 2.5 mm2 leads, 0.00672 ohm each. The load is 0.5 ohm in both.", 20, 37)

TOP, BOT, GND = 62, 112, 112   # y of the red lead, and the ground rail
def circuit(n, x0, vref, rl, rload, rb):
    # supply at x0, red lead on the top rail, load at x0+80, black lead on the bottom rail
    s.place("Simulation_SPICE:VDC", vref, "5", x0, 88)
    s.place("Device:R", rl[0], rl[1], x0+30, TOP, rot=90)        # red lead
    s.place("Device:R", rload[0], "0.5", x0+80, 88)              # load
    s.place("Device:R", rb[0], rb[1], x0+50, GND, rot=90)         # black lead
    s.wire([vref+".1", (x0, TOP), rl[0]+".1"])
    s.label("supply%d" % n, x0+6, TOP)
    s.wire([rl[0]+".2", (x0+80, TOP), rload[0]+".1"])
    s.label("load%d_top" % n, x0+62, TOP)
    s.wire([rload[0]+".2", (x0+80, GND), rb[0]+".2"])
    s.label("load%d_bot" % n, x0+66, GND)
    s.wire([rb[0]+".1", (x0, GND), vref+".2"])
    s.wire([(x0, GND), (x0, GND+8)])
    s.text("red lead", x0+24, TOP-6)
    s.text("load", x0+84, 80)
    s.text("black lead", x0+42, GND+6)

circuit(1, 30, "V1", ("R1", "0.0336"), ("R2",), ("R3", "0.0336"))
circuit(2, 170, "V2", ("R4", "0.00672"), ("R5",), ("R6", "0.00672"))
s.place("Simulation_SPICE:0", "#PWR", "0", 30, GND+8)
s.place("Simulation_SPICE:0", "#PWR", "0", 170, GND+8)
s.text("Thin leads: about 12 % of the voltage and 5.2 W of heat are lost in the leads. Thick leads: about 3 % and 1.3 W.", 20, 132)
s.text("The ground symbols on both circuits are node 0, so the two circuits share ground.", 20, 136)
s.text(".op", 20, 144)
s.save(HERE, "leads")
