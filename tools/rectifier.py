"""Shared builder for the lesson-1 rectifier schematics (used by kicad/01a-* and kicad/01b-*).

build(...) writes <outdir>/<name>.kicad_sch + .kicad_pro. Diodes are Simulation_SPICE:D with the
model parameters stored in the Sim.Params field; the transformer secondary is a Simulation_SPICE:VSIN
in series with the winding resistance."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kisch import Sch

DIODE = "is=5.5n n=1.5 rs=0.0123"


def build(outdir, name, title, vrms, ampl, rwind, cap, rload, phase=0, trans=("20u", "300m"), notes=()):
    s = Sch(title)
    s.text(title, 20, 18, size=2.54)
    s.text("Transformer secondary (a simulated AC source + its winding resistance) -> bridge of 4 diodes -> smoothing capacitor -> load.", 20, 25)
    # --- transformer secondary
    s.place("Simulation_SPICE:VSIN", "V1", "VSIN", 40, 100,
            fields={"Sim.Params": "dc=0 ampl=%s f=50 phase=%s" % (ampl, phase)})
    s.place("Device:R", "R1", rwind, 62, 90, rot=90)
    s.wire(["V1.1", (40, 90), "R1.1"])
    s.wire(["R1.2", (120, 90)])
    s.label("ac_a", 80, 90)
    s.wire(["V1.2", (40, 118), (70, 118)])
    s.label("ac_b", 56, 118)
    s.text("12 V transformer" if vrms == 12 else "30 V transformer", 22, 66)
    s.text("%g V RMS = %g V peak, 50 Hz" % (vrms, ampl), 22, 70)
    s.text("winding resistance", 52, 82)
    # --- bridge: all four diodes point up (anode at the bottom)
    xa, xb = 120, 165
    TOP, MID, BOT = 50, 90, 130
    for ref, x, y in (("D1", xa, 70), ("D2", xb, 70), ("D3", xa, 110), ("D4", xb, 110)):
        s.place("Simulation_SPICE:D", ref, "D", x, y, rot=270, fields={"Sim.Params": DIODE})
    s.wire(["D1.1", (xa, TOP), (xb, TOP), (215, TOP)])           # dc_plus bus
    s.wire(["D2.1", (xb, TOP)])
    s.wire(["D1.2", (xa, MID), "D3.1"])
    s.wire(["D2.2", (xb, MID), "D4.1"])
    s.wire([(xb, MID), (xb + 15, MID)])
    s.label("ac_b", xb + 4, MID)
    s.wire(["D3.2", (xa, BOT), (xb, BOT), (245, BOT)])           # ground bus
    s.wire(["D4.2", (xb, BOT)])
    s.label("dc_plus", 190, TOP)
    s.place("Simulation_SPICE:0", "#PWR", "0", 190, BOT + 6)
    s.wire([(190, BOT), (190, BOT + 6)])
    s.text("top diodes: let current into dc_plus", 96, 44)
    s.text("bottom diodes: let current return from ground", 96, 142)
    # --- smoothing capacitor and load
    s.place("Device:C_Polarized", "C1", cap, 215, 90)
    s.place("Device:R", "R2", rload, 245, 90)
    s.wire([(215, TOP), "C1.1"])
    s.wire(["C1.2", (215, BOT)])
    s.wire([(215, TOP), (245, TOP), "R2.1"])
    s.wire(["R2.2", (245, BOT)])
    s.text("smoothing capacitor", 218, 76)
    s.text("load", 250, 76)
    s.text("(ground, 0 V)", 195, BOT + 8)
    y = 156
    for n in notes:
        s.text(n, 20, y)
        y += 5
    s.text(".tran %s %s" % trans, 20, y + 4)
    s.text(".options gmin=1e-9", 20, y + 9)
    s.text("(.options gmin: helps ngspice with the floating bridge nodes; without it the run stops part-way through)", 20, y + 14)
    s.save(outdir, name)
    return s
