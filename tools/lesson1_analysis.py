#!/usr/bin/env python3
"""Lesson 1: run the rectifier variants, print the measurements and draw the plots into lessons/img/.
   python3 tools/lesson1_analysis.py"""
import os, subprocess, sys, tempfile, json
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import runsim

IMG = os.path.join(ROOT, "lessons", "img")
RL = {"01a-small-rectifier": 15.0, "01b-full-rectifier": 3.8}
NAME = {"01a-small-rectifier": "small-rectifier", "01b-full-rectifier": "full-rectifier"}
VRMS = {"01a-small-rectifier": 12.0, "01b-full-rectifier": 30.0}


def run(folder, cap=None, phase="0", uic=False):
    tmp = tempfile.mkdtemp()
    cmd = [sys.executable, os.path.join(ROOT, "kicad", folder, "make.py")]
    if cap or phase != "0":
        cmd += [cap or ("4700u" if folder.startswith("01a") else "47000u"), phase, tmp]
    else:
        cmd += [cap or ("4700u" if folder.startswith("01a") else "47000u"), "0", tmp]
    subprocess.run(cmd, check=True, capture_output=True)
    lines = runsim.make_netlist(os.path.join(tmp, NAME[folder] + ".kicad_sch"), None)
    if uic:
        lines = [l + " uic" if l.lower().startswith(".tran") else l for l in lines]
    ng = runsim.Ng()
    assert ng.load(lines) == 0
    ng.cmd("save all @d1[id] @d2[id] @d3[id] @d4[id] @c1[i] @r1[i]")
    ng.cmd("run")
    plot, names = ng.allvecs()
    g = lambda n: np.array(ng.vec(n))
    d = {"t": g("time"), "dc": g("/dc_plus"), "ac_a": g("/ac_a"), "ac_b": g("/ac_b"),
         "iw": -g("v1#branch"), "ic": g("@c1[i]"),
         "id": [g("@d%d[id]" % k) for k in (1, 2, 3, 4)]}
    d["vsec"] = d["ac_a"] - d["ac_b"]
    return d


def win(d, a, b):
    m = (d["t"] >= a) & (d["t"] <= b)
    return m


def measure(d, folder, a=0.2, b=0.3):
    m = win(d, a, b)
    t = d["t"][m]
    T = t[-1] - t[0]
    integ = lambda y: np.trapezoid(y, t)
    rl = RL[folder]
    out = {}
    out["avg dc_plus V"] = integ(d["dc"][m]) / T
    out["ripple pp V"] = d["dc"][m].max() - d["dc"][m].min()
    out["avg load I A"] = out["avg dc_plus V"] / rl
    out["peak diode I A"] = max(x[m].max() for x in d["id"])
    out["rms winding I A"] = np.sqrt(integ(d["iw"][m] ** 2) / T)
    vd1 = d["ac_a"] - d["dc"]
    out["avg P one diode W"] = integ(vd1[m] * d["id"][0][m]) / T
    out["rms C1 I A"] = np.sqrt(integ(d["ic"][m] ** 2) / T)
    out["secondary VA"] = VRMS[folder] * out["rms winding I A"]
    # conduction time: winding current above 2 % of its peak, per half-cycle
    iw = np.abs(d["iw"][m]); on = iw > 0.02 * iw.max()
    edges = np.flatnonzero(np.diff(on.astype(int)) == 1)
    out["conduction ms per half-cycle"] = on.sum() * (t[1] - t[0]) * 1000 / (T / 0.01)
    return out


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 13, "axes.facecolor": "white"})
    res = {}
    A = run("01a-small-rectifier")
    B47 = run("01b-full-rectifier")
    B10 = run("01b-full-rectifier", "10000u")
    P90 = run("01b-full-rectifier", None, "90", uic=True)
    P0 = run("01b-full-rectifier", None, "0", uic=True)
    for k, d, f in (("01a", A, "01a-small-rectifier"), ("01b 47mF", B47, "01b-full-rectifier"), ("01b 10mF", B10, "01b-full-rectifier")):
        res[k] = measure(d, f)
    for k, v in res.items():
        print(k, {a: round(float(b), 4) for a, b in v.items()})
    # inrush
    for k, d in (("phase 90", P90), ("phase 0", P0)):
        m = d["t"] <= 0.02
        fin = measure(d, "01b-full-rectifier")["avg dc_plus V"]
        idx = np.flatnonzero(d["dc"] >= 0.95 * fin)[0]
        print("inrush", k, "peak winding I first 20 ms = %.1f A" % np.abs(d["iw"][m]).max(),
              "t(within 5%% of %.2f V) = %.1f ms" % (fin, d["t"][idx] * 1000),
              "steady avg dc_plus", round(fin, 2))
    # ---- plots
    def sav(fig, n):
        fig.tight_layout(); fig.savefig(os.path.join(IMG, n), facecolor="white"); plt.close(fig); print("wrote", n)
    # 01a-wave
    m = win(A, 0.22, 0.28); t = A["t"][m] * 1000
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(t, A["vsec"][m], color="#1f77b4", lw=1.8, label="secondary voltage  v(ac_a) - v(ac_b)")
    ax.plot(t, A["dc"][m], color="#d62728", lw=2.4, label="dc_plus (across the capacitor)")
    hi, lo = A["dc"][m].max(), A["dc"][m].min()
    for y in (hi, lo):
        ax.axhline(y, color="gray", ls="--", lw=1)
    ax.text(t[0] + 1, 18.3, "ripple ≈ %.2f V  (max %.2f V, min %.2f V)" % (hi - lo, hi, lo), fontsize=13,
            bbox=dict(fc="white", ec="none", alpha=0.85))
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("Voltage (V)"); ax.grid(alpha=0.4)
    ax.set_title("Lesson 1 (A): 12 V transformer, 4700 µF, 15 Ω load: secondary voltage and dc_plus")
    ax.legend(loc="lower right"); ax.set_ylim(-32, 22)
    sav(fig, "01a-wave.png")
    # cap compare
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(B10["t"] * 1000, B10["dc"], color="#ff7f0e", lw=1.6, label="10 000 µF")
    ax.plot(B47["t"] * 1000, B47["dc"], color="#1f77b4", lw=1.6, label="47 000 µF")
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("dc_plus (V)"); ax.grid(alpha=0.4)
    ax.set_title("Lesson 1 (B): dc_plus for two capacitor sizes (30 V transformer, 3.8 Ω load)")
    ax.legend(loc="lower right"); sav(fig, "01b-cap-compare.png")
    # diode / winding current
    m = win(B47, 0.24, 0.28); t = B47["t"][m] * 1000
    iload = res["01b 47mF"]["avg load I A"]
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(t, B47["iw"][m], color="#1f77b4", lw=1.8, label="winding current (flows through the diode pairs)")
    ax.axhline(iload, color="#d62728", ls="--", lw=2, label="load current (steady ≈ %.1f A)" % iload)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("Current (A)"); ax.grid(alpha=0.4)
    ax.set_title("Lesson 1 (B): winding current is short tall spikes, 47 000 µF")
    ax.set_ylim(-50, 68); ax.legend(loc="upper right"); sav(fig, "01b-diode-current.png")
    # inrush
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    for d, lab, c in ((P90, "switched on at the voltage peak (phase 90°)", "#d62728"), (B47, "switched on at zero volts (phase 0°)", "#1f77b4")):
        m = d["t"] <= 0.04
        ax.plot(d["t"][m] * 1000, d["iw"][m], color=c, lw=1.8, label=lab)
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("Winding current (A)"); ax.grid(alpha=0.4)
    ax.set_title("Lesson 1 (B): switch-on surge into the empty 47 000 µF capacitor")
    ax.legend(loc="upper right"); sav(fig, "01b-inrush.png")
