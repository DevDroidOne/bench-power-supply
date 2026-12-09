#!/usr/bin/env python3
"""Check Lesson 2 against its own numbers: run the simulation, compare with the tables in the text.

  python3 tools/check_lesson2.py

Exit code 0 means every claim the lesson makes about the simulator still holds.
"""
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LESSON = os.path.join(ROOT, "lessons", "02-linear-regulator.md")
SCH = os.path.join(ROOT, "kicad", "02a-series-pass", "series-pass.kicad_sch")

TA, TJ = 40.0, 125.0

fails = []


def check(name, got, want, tol):
    ok = abs(got - want) <= tol
    print(("  ok   " if ok else "  FAIL ") + "%-46s %9.3f  (lesson says %7.3f)" % (name, got, want))
    if not ok:
        fails.append(name)


def sweep(analysis, vecs):
    fd, tmp = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "runsim.py"), SCH,
                    "--analysis", analysis, "--vec", *vecs, "--csv", tmp],
                   check=True, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    rows = list(__import__("csv").DictReader(open(tmp)))
    os.unlink(tmp)
    return rows


print("Lesson 2: checking the numbers in the text against the simulator\n")

# --- Part F: the load sweep table -------------------------------------------------
rows = sweep(".dc I1 0 1 0.01", ["v(vout)", "v(vbase)", "@q1[ic]", "@q1[ib]"])

def at(current):
    return min(rows, key=lambda r: abs(float(r["i-sweep"]) - current))

print("load sweep (.dc I1 0 1 0.01)")
for cur, vout, base, ib in ((0.0, 11.51, 12.09, 0.44),
                            (0.1, 11.44, 12.08, 2.9),
                            (0.5, 11.36, 12.05, 11.8),
                            (1.0, 11.29, 12.02, 22.8)):
    r = at(cur)
    tag = "at %.1f A" % cur
    check("Vout " + tag, float(r["v(vout)"]), vout, 0.02)
    check("Vbase " + tag, float(r["v(vbase)"]), base, 0.02)
    check("base current (mA) " + tag, float(r["@q1[ib]"]) * 1e3, ib, 0.3)

print("\nthe 0.22 V sag, split into its two causes")
r0, r1 = at(0.0), at(1.0)
vz_drop = float(r0["v(vbase)"]) - float(r1["v(vbase)"])
vbe0 = float(r0["v(vbase)"]) - float(r0["v(vout)"])
vbe1 = float(r1["v(vbase)"]) - float(r1["v(vout)"])
total = float(r0["v(vout)"]) - float(r1["v(vout)"])
check("zener sag (V)", vz_drop, 0.07, 0.02)
check("VBE growth (V)", vbe1 - vbe0, 0.15, 0.02)
check("total droop (V)", total, 0.22, 0.02)
check("zener sag + VBE growth = droop", vz_drop + (vbe1 - vbe0), total, 0.005)
check("VBE at 1 A (V)", vbe1, 0.72, 0.02)

print("\npower in Q1")
for cur, want in ((0.0, 0.09), (0.1, 0.93), (0.5, 4.3), (1.0, 8.6)):
    r = at(cur)
    p = (20.0 - float(r["v(vout)"])) * float(r["@q1[ic]"])
    check("P(Q1) at %.1f A (W)" % cur, p, want, 0.06)

# --- Part C: the heatsink sums ----------------------------------------------------
print("\nheatsink sums (85 K budget, 40 C room, 125 C junction)")
for name, theta_sa, want in (("small clip-on", 13.6, 5.4),
                             ("70x38x25 mm", 4.0, 14.1),
                             ("180x130x48 mm", 0.8, 30.1)):
    check("P_max, " + name + " (W)", (TJ - TA) / (1.52 + 0.5 + theta_sa), want, 0.1)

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

# --- Part F: temperature drift ----------------------------------------------------
print("\ntemperature drift")
trows = sweep(".dc temp -20 120 5", ["v(vout)"])
v = np.array([float(r["v(vout)"]) for r in trows])
slope = (v[-1] - v[0]) / 140.0 * 1e3
check("drift (mV/C)", slope, 1.6, 0.2)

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
print("all Lesson 2 numbers check out")
