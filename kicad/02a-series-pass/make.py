"""Lesson 2: the series pass regulator (zener reference + NPN emitter follower).

Builds series-pass.kicad_sch plus the SPICE model library it uses.
Usage: python3 make.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from kisch import Sch

TITLE = "Lesson 2: a zener reference and an emitter-follower pass transistor"

LIB = """* Lesson 2 device models
* 2N3055: 15 A, 60 V, 115 W at Tc=25 C, Rth(j-c) 1.52 C/W (onsemi/ST datasheet).
* This is a simplified DC model: the thermal and SOA limits are NOT simulated.
.model 2N3055 NPN (IS=2.5E-12 BF=60 VAF=100 IKF=10 ISE=1E-10 NE=1.5
+ BR=4 VAR=20 RB=0.5 RC=0.05 RE=0.02 CJE=1N CJC=0.5N TF=1U TR=10U)
* 1N4742A: 12 V, 1 W zener (Izt = 21 mA, Zzt = 9 ohm MAX, worst case).
* Vz = BV + IBV*RS = 11.83 + 0.021*8 = 12.0 V at 21 mA (BV is the extrapolated
* intercept; RS sets the slope, measured ~9 ohm). Typical parts will sag less.
.model 1N4742A D (IS=1E-12 BV=11.83 IBV=0.021 RS=8)
"""

s = Sch(TITLE)
s.text(TITLE, 20, 18, size=2.54)
s.text("Vin = 20 V, 12 V zener, output about 11.2 V at 1 A (11.5 V no-load). Load current source swept 0 to 1 A.", 20, 25)
s.text("The pass transistor burns (Vin - Vout) x I. At 1 A that is about 8.7 W - a real heatsink problem.", 20, 30)

# --- input supply and top rail
s.place("Simulation_SPICE:VDC", "V1", "20", 50, 80)
s.wire(["V1.1", (50, 55), (122.54, 55)])
s.label("vin", 70, 55)

# --- pass transistor (placed before wiring to it)
s.place("Device:Q_NPN_BCE", "Q1", "2N3055", 120, 85,
        fields={"Sim.Library": "lesson2.lib", "Sim.Name": "2N3055",
                "Sim.Pins": "1=B 2=C 3=E"})
s.wire([(122.54, 55), "Q1.2"])

# --- bias resistor from vin to the zener/base node
s.place("Device:R", "R1", "220", 95, 67.5)
s.wire([(95, 55), "R1.1"])
s.wire(["R1.2", (95, 85), "Q1.1"])
s.label("vbase", 102, 85)

# --- 12 V zener, cathode up: holds the base at 12 V
s.place("Device:D_Zener", "D1", "1N4742A", 95, 100, rot=270,
        fields={"Sim.Library": "lesson2.lib", "Sim.Name": "1N4742A",
                "Sim.Pins": "1=K 2=A"})
s.wire([(95, 85), "D1.1"])
s.wire(["D1.2", (95, 120)])

# --- output, bleeder and swept load
s.wire(["Q1.3", (122.54, 100), (150, 100), (150, 104.92)])
s.label("vout", 138, 100)
s.place("Device:R", "R2", "1k", 135, 110)
s.wire([(135, 100), "R2.1"])
s.wire(["R2.2", (135, 120)])
s.place("Simulation_SPICE:IDC", "I1", "1", 150, 110)
s.wire(["I1.2", (150, 120)])

# --- ground rail and symbol
s.wire(["V1.2", (50, 120), (150, 120)])
s.place("Simulation_SPICE:0", "#PWR", "0", 95, 120)

# --- labels
s.text("zener reference", 74, 104)
s.text("pass transistor", 126, 71)
s.text("load current 0..1 A", 156, 108)
s.text("bleeder (minimum load)", 104, 114)
s.text(".dc I1 0 1 0.01", 20, 150)
s.text("Q1 model: 2N3055 (TO-3, 15 A, 115 W at 25 C case, Rth j-c 1.52 C/W)", 20, 157)
s.text("D1 model: 1N4742A (12 V, 1 W zener)", 20, 163)

with open(os.path.join(HERE, "lesson2.lib"), "w") as f:
    f.write(LIB)

s.save(HERE, "series-pass")
print("wrote", os.path.join(HERE, "series-pass.kicad_sch"))
print("wrote", os.path.join(HERE, "lesson2.lib"))
