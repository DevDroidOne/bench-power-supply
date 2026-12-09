#!/usr/bin/env python3
"""Check Lesson 2 against its own numbers: run the simulation, compare with the tables in the text.

  python3 tools/check_lesson2.py

Exit code 0 means every claim the lesson makes about the simulator still holds.
"""
import csv
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LESSON = os.path.join(ROOT, "lessons", "02-linear-regulator.md")
SCH = os.path.join(ROOT, "kicad", "02a-series-pass", "series-pass.kicad_sch")
LIB = os.path.join(ROOT, "kicad", "02a-series-pass", "lesson2.lib")

TA, TJ = 40.0, 125.0

fails = []


def check(name, got, want, tol):
    ok = abs(got - want) <= tol
    print(("  ok   " if ok else "  FAIL ") + "%-46s %9.3f  (lesson says %7.3f)" % (name, got, want))
    if not ok:
        fails.append(name)


def sweep(analysis, vecs, sch=SCH, cwd=ROOT):
    fd, tmp = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "runsim.py"), sch,
                    "--analysis", analysis, "--vec", *vecs, "--csv", tmp],
                   cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        os.unlink(tmp)
        raise RuntimeError("runsim failed for %r:\n%s\n%s" % (analysis, r.stdout, r.stderr))
    rows = list(csv.DictReader(open(tmp)))
    os.unlink(tmp)
    return rows


print("Lesson 2: checking the numbers in the text against the simulator\n")

# --- Part F: the load sweep table -------------------------------------------------
rows = sweep(".dc I1 0 1 0.01", ["v(vout)", "v(vbase)", "@q1[ic]", "@q1[ib]"])

def at(current):
    return min(rows, key=lambda r: abs(float(r["i-sweep"]) - current))

def iz_kcl(r):
    """Zener current by KCL at vbase: current through R1 minus base current."""
    return (20.0 - float(r["v(vbase)"])) / 220.0 - float(r["@q1[ib]"])

print("load sweep (.dc I1 0 1 0.01)")
for cur, vout, base, ib, iz in ((0.0, 11.554, 12.128, 0.44, 35.3),
                            (0.1, 11.469, 12.105, 2.95, 32.9),
                            (0.5, 11.341, 12.030, 11.76, 24.5),
                            (1.0, 11.207, 11.930, 22.80, 13.9)):
    r = at(cur)
    tag = "at %.1f A" % cur
    check("Vout " + tag, float(r["v(vout)"]), vout, 0.015)
    check("Vbase " + tag, float(r["v(vbase)"]), base, 0.015)
    check("base current (mA) " + tag, float(r["@q1[ib]"]) * 1e3, ib, 0.25)
    check("zener current KCL (mA) " + tag, iz_kcl(r) * 1e3, iz, 0.3)

print("\nthe 0.35 V sag, split into its two causes")
r0, r1 = at(0.0), at(1.0)
vz_drop = float(r0["v(vbase)"]) - float(r1["v(vbase)"])
vbe0 = float(r0["v(vbase)"]) - float(r0["v(vout)"])
vbe1 = float(r1["v(vbase)"]) - float(r1["v(vout)"])
total = float(r0["v(vout)"]) - float(r1["v(vout)"])
check("zener sag (V)", vz_drop, 0.197, 0.015)
check("VBE growth (V)", vbe1 - vbe0, 0.150, 0.015)
check("total droop (V)", total, 0.347, 0.015)
check("zener sag + VBE growth = droop", vz_drop + (vbe1 - vbe0), total, 0.005)
check("VBE at 1 A (V)", vbe1, 0.724, 0.015)
check("22 mA x 9 ohm arithmetic (V)", 0.022 * 9.0, 0.198, 0.001)
check("delta Iz x 9 ohm MAX (V)", (iz_kcl(r0) - iz_kcl(r1)) * 9.0, 0.193, 0.01)

print("\npower in Q1")
for cur, want in ((0.0, 0.094), (0.1, 0.926), (0.5, 4.326), (1.0, 8.691)):
    r = at(cur)
    p = (20.0 - float(r["v(vout)"])) * float(r["@q1[ic]"])
    check("P(Q1) at %.1f A (W)" % cur, p, want, 0.06)

print("\nzener no-load dissipation (Diodes Inc thetaJA = 175 C/W)")
pz0 = float(r0["v(vbase)"]) * iz_kcl(r0)
check("Pz no-load = Vb x Iz (W)", pz0, 0.429, 0.02)
check("zener rise, thetaJA 175 (K)", pz0 * 175.0, 75.0, 1.5)
check("zener rise, Vishay thetaJA 110 (K)", pz0 * 110.0, 47.2, 1.5)

# --- Part F: ripple (Vin) rejection, measured --------------------------------------
print("\ninput ripple rejection (.dc V1 18 22 0.5, endpoint slope)")
vin1 = sweep(".dc V1 18 22 0.5", ["v(vout)"])
v1 = [float(r["v(vout)"]) for r in vin1]
check("ripple rejection at 1 A (mV/V)", (v1[-1] - v1[0]) / 4.0 * 1e3, 46.7, 1.0)

with tempfile.TemporaryDirectory() as td:
    sch_txt = open(SCH).read()
    old = '(property "Value" "1" (at 153.81 111.27 0)'
    assert old in sch_txt, "IDC value property not found in schematic copy"
    open(os.path.join(td, "series-pass.kicad_sch"), "w").write(
        sch_txt.replace(old, '(property "Value" "0" (at 153.81 111.27 0)', 1))
    with open(LIB) as f:
        open(os.path.join(td, "lesson2.lib"), "w").write(f.read())
    vin0 = sweep(".dc V1 18 22 0.5", ["v(vout)"],
                 sch=os.path.join(td, "series-pass.kicad_sch"), cwd=td)
v0 = [float(r["v(vout)"]) for r in vin0]
check("ripple rejection no-load (mV/V)", (v0[-1] - v0[0]) / 4.0 * 1e3, 38.4, 1.0)
check("datasheet estimate 9/(220+9) (%)", 100.0 * 9.0 / (220.0 + 9.0), 3.93, 0.01)

# --- Part C: the heatsink sums ----------------------------------------------------
print("\nheatsink sums (85 K budget, 40 C room, 125 C junction)")
for name, theta_sa, want in (("small clip-on", 13.6, 5.4),
                             ("70x38x25 mm", 4.0, 14.1),
                             ("180x130x48 mm", 0.8, 30.1)):
    check("P_max, " + name + " (W)", (TJ - TA) / (1.52 + 0.5 + theta_sa), want, 0.1)

print("\nLM317 sensitivity on a 13.6 C/W sink (theta_cs = 1.0 grease)")
check("LM317 Pmax, theta_jc 5.0 (W)", (TJ - TA) / (5.0 + 1.0 + 13.6), 4.3, 0.1)
check("LM317 Pmax, theta_jc 15.9 (W)", (TJ - TA) / (15.9 + 1.0 + 13.6), 2.8, 0.1)
check("LM317 R2 for 12 V, R1=240 (ohm)", 240.0 * (12.0 / 1.25 - 1.0), 2064.0, 1.0)

# --- Part C: the thermal chain is self-consistent --------------------------------
print("\nthermal path at 30 W on the big sink")
p, sa = 30.0, 0.8
tj = TA + p * (1.52 + 0.5 + sa)
tc = tj - p * 1.52
th = tc - p * 0.5
check("junction (C)", tj, 125.0, 0.5)
check("case (C)", tc, 79.0, 1.0)
check("heatsink (C)", th, 64.0, 1.0)
check("reaches air (C)", th - p * sa, TA, 0.01)

# --- Part B: the 400 W table ------------------------------------------------------
print("\n400 W table (Vin = 40 V, I = 10 A)")
for vout, p_loss, eff in ((30.0, 100.0, 75.0), (24.0, 160.0, 60.0), (12.0, 280.0, 30.0),
                          (5.0, 350.0, 12.5), (0.0, 400.0, 0.0)):
    check("P_pass at %g V (W)" % vout, (40.0 - vout) * 10.0, p_loss, 0.01)
    check("efficiency at %g V (%%)" % vout, 100.0 * vout / 40.0, eff, 0.01)

# --- Part F: temperature drift (at I1 = 1 A, the schematic default) -----------------
print("\ntemperature drift")
trows = sweep(".dc temp -20 120 5", ["v(vout)"])
v = np.array([float(r["v(vout)"]) for r in trows])
temps = np.arange(-20, 121, 5)
slope = (v[-1] - v[0]) / 140.0 * 1e3
check("drift (mV/C)", slope, 1.65, 0.15)
check("Vout rise 5C to 85C at 1 A (V)", np.interp(85, temps, v) - np.interp(5, temps, v), 0.132, 0.01)

# --- every figure the lesson points at exists -------------------------------------
print("\nfigures")
md = open(LESSON).read()
for img in re.findall(r"!\[[^\]]*\]\(img/([^)]+)\)", md):
    path = os.path.join(ROOT, "lessons", "img", img)
    ok = os.path.exists(path) and os.path.getsize(path) > 2000
    print(("  ok   " if ok else "  FAIL ") + img)
    if not ok:
        fails.append(img)

print()
if fails:
    sys.exit("FAILED: " + ", ".join(fails))
print("all checked numbers match")
