#!/usr/bin/env python3
"""Lesson 2 figures: the 400 W problem, heatsink sizing, and the KiCad simulation.

Run:  python3 tools/lesson2_figures.py
Writes lessons/img/02a-dissipation.png, 02b-heatsink.png, 02c-sim-load.png, 02d-temp-drift.png
(the thermal-path diagram, 02b-thermal-path.svg, is hand-written).
"""
import csv
import os
import subprocess
import sys
import tempfile

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
IMG = os.path.join(ROOT, "lessons", "img")
BLUE, RED, ORANGE, GREEN, GRAY = "#1f77b4", "#d62728", "#ff7f0e", "#2e7d32", "#555555"

TA, TJ = 40.0, 125.0          # design ambient and junction temperature, deg C
VIN, IMAX = 40.0, 10.0        # full-size raw rail and output current


def dissipation():
    """Part B: at 10 A, power in the pass element and efficiency vs output voltage."""
    vout = np.linspace(0, 30, 601)
    p_loss = (VIN - vout) * IMAX
    p_load = vout * IMAX
    eff = 100 * vout / VIN

    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(vout, p_loss, color=RED, lw=2.8, label="burned in the pass transistor")
    ax.plot(vout, p_load, color=GREEN, lw=2.0, ls="--", label="delivered to the load")
    ax.set_xlabel("output voltage (V)")
    ax.set_ylabel("power at 10 A (W)")
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 430)
    ax.grid(alpha=0.4)

    ax2 = ax.twinx()
    ax2.plot(vout, eff, color=BLUE, lw=1.6, alpha=0.75, label="efficiency")
    ax2.set_ylabel("efficiency (%)", color=BLUE)
    ax2.tick_params(axis="y", colors=BLUE)
    ax2.set_ylim(0, 100)

    for v, tx, ty in ((12, 13.2, 302), (30, 21.0, 172)):
        ax.plot([v], [(VIN - v) * IMAX], "o", color=RED, ms=6)
        ax.annotate("%d V out\n%d W wasted" % (v, (VIN - v) * IMAX),
                    xy=(v, (VIN - v) * IMAX), xytext=(tx, ty),
                    fontsize=11.5, color=RED,
                    arrowprops=dict(arrowstyle="->", color=RED, lw=0.9))
    ax.annotate("0 V out: 400 W\nall of it in the transistor", xy=(0.7, 397),
                xytext=(13.5, 372), fontsize=11.5, color="#8c1d1d",
                bbox=dict(fc="#fdecea", ec=RED, alpha=0.95, pad=4),
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.9))

    lines = ax.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    labels = ax.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax.legend(lines, labels, loc="upper right", framealpha=0.95)

    ax.set_title("Lesson 2 (B): at 10 A the pass transistor burns whatever the load does not get")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "02a-dissipation.png"), facecolor="white")
    plt.close(fig)
    print("wrote 02a-dissipation.png")


def heatsink():
    """Part C: heatsink thermal resistance needed for a given dissipation."""
    p = np.linspace(0.5, 60, 1200)
    budget = TJ - TA

    # 2N3055: Rth(j-c) = 1.52, interface theta_cs = 0.5 (lesson assumption, conservative for TO-3)
    need_3055 = budget / p - (1.52 + 0.5)
    # LM317 TO-220: Rth(j-c) = 5.0 (classic), grease contact theta_cs = 1.0 (TO-220, onsemi AN1040)
    need_317 = budget / p - (5.0 + 1.0)

    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(p, need_3055, color=BLUE, lw=2.6, label="2N3055 (θjc 1.52, θcs 0.5 °C/W)")
    ax.plot(p, need_317, color=ORANGE, lw=2.6, label="LM317 TO-220 (θjc 5.0, θcs 1.0 grease °C/W)")
    ax.axhline(0, color=GRAY, lw=1.0)
    ax.fill_between(p, need_3055, y2=0, where=need_3055 < 0, color=BLUE, alpha=0.08)
    ax.fill_between(p, need_317, y2=0, where=need_317 < 0, color=ORANGE, alpha=0.08)

    for y, name in ((13.6, "small clip-on TO-220 sink, 13.6 °C/W"),
                    (4.0, "70 × 38 × 25 mm sink, ≈ 4 °C/W"),
                    (0.8, "180 × 130 × 48 mm sink, ≈ 0.8 °C/W")):
        ax.axhline(y, color=GRAY, ls=":", lw=1.2)
        ax.text(59.5, y + 0.35, name, ha="right", fontsize=10.5, color=GRAY)

    # the two design points that matter
    p317 = budget / (5.0 + 1.0 + 13.6)
    p3055 = budget / (1.52 + 0.5 + 0.8)
    ax.plot([p317], [13.6], "o", color=ORANGE, ms=7)
    ax.annotate("LM317 + small sink:\n%.1f W max" % p317, xy=(p317, 13.6),
                xytext=(p317 + 2.0, 17.5), fontsize=11.5, color="#b35c00",
                arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.plot([p3055], [0.8], "o", color=BLUE, ms=7)
    ax.annotate("2N3055 + big sink:\n%.0f W max" % p3055, xy=(p3055, 0.8),
                xytext=(p3055 + 2.0, 5.2), fontsize=11.5, color="#14507a",
                arrowprops=dict(arrowstyle="->", color=BLUE))

    ax.set_xlabel("power the device must dissipate (W)")
    ax.set_ylabel("heatsink resistance needed, θ_sa (°C/W)")
    ax.text(0.6, -4.2, "θ_sa values are typical catalogue ratings; θcs assumed 0.5 (2N3055) / 1.0 grease (LM317)\n"
                       "Below zero: no passive heatsink can keep Tj ≤ 125 °C at that power.",
            fontsize=10, color=GRAY, style="italic")
    ax.set_xlim(0, 60)
    ax.set_ylim(-5, 25)
    ax.grid(alpha=0.4)
    ax.legend(loc="upper right", framealpha=0.95)
    ax.set_title("Lesson 2 (C): heatsink sizing at 40 °C ambient, 125 °C junction")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "02b-heatsink.png"), facecolor="white")
    plt.close(fig)
    print("wrote 02b-heatsink.png")


def simulation():
    """Part E: plot the real KiCad/ngspice DC sweep of kicad/02a-series-pass."""
    sch = os.path.join(ROOT, "kicad", "02a-series-pass", "series-pass.kicad_sch")
    fd, tmp = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "runsim.py"), sch,
                    "--analysis", ".dc I1 0 1 0.01",
                    "--vec", "v(vout)", "@q1[ic]", "--csv", tmp],
                   check=False, cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("runsim failed:\n" + r.stdout + r.stderr)

    cur, vout, ic = [], [], []
    with open(tmp) as f:
        for row in csv.DictReader(f):
            cur.append(float(row["i-sweep"]))
            vout.append(float(row["v(vout)"]))
            ic.append(float(row["@q1[ic]"]))
    os.unlink(tmp)
    cur, vout, ic = map(np.array, (cur, vout, ic))
    p = (20.0 - vout) * ic

    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(cur, vout, color=BLUE, lw=2.6, label="output voltage")
    ax.set_xlabel("load current (A)")
    ax.set_ylabel("output voltage (V)", color=BLUE)
    ax.tick_params(axis="y", colors=BLUE)
    ax.set_ylim(11.0, 11.7)
    ax.grid(alpha=0.4)

    ax2 = ax.twinx()
    ax2.plot(cur, p, color=RED, lw=2.6, label="power in Q1")
    # (125 - 40) / (1.52 junction-case + 0.5 interface + 13.6 small clip-on sink)
    ax2.axhline(5.4, color=ORANGE, ls="--", lw=1.4)
    ax2.text(0.05, 5.75, "2N3055 on a 13.6 °C/W heatsink ≈ 5.4 W", fontsize=10.5, color="#b35c00")
    ax2.set_ylabel("power in the pass transistor (W)", color=RED)
    ax2.tick_params(axis="y", colors=RED)
    ax2.set_ylim(0, 10)

    ax.annotate("at 1 A: %.2f V out,\n%.1f W in Q1" % (vout[-1], p[-1]),
                xy=(cur[-1], vout[-1]), xytext=(0.58, 11.12), fontsize=11.5, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED))

    lines = ax.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    labels = ax.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax.legend(lines, labels, loc="lower left", framealpha=0.95)

    ax.set_title("Lesson 2 (F): KiCad/ngspice sweep of the zener + 2N3055 regulator")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "02c-sim-load.png"), facecolor="white")
    plt.close(fig)
    print("wrote 02c-sim-load.png")


def temperature():
    """Part F: how far the output drifts when the circuit warms up or cools down."""
    sch = os.path.join(ROOT, "kicad", "02a-series-pass", "series-pass.kicad_sch")
    fd, tmp = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "runsim.py"), sch,
                    "--analysis", ".dc temp -20 120 5",
                    "--vec", "v(vout)", "--csv", tmp],
                   check=False, cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("runsim failed:\n" + r.stdout + r.stderr)

    vout = []
    with open(tmp) as f:
        for row in csv.DictReader(f):
            vout.append(float(row["v(vout)"]))
    os.unlink(tmp)
    vout = np.array(vout)
    temp = np.arange(-20, 121, 5)
    assert len(temp) == len(vout), "temperature sweep returned %d rows" % len(vout)

    slope = (vout[-1] - vout[0]) / (temp[-1] - temp[0]) * 1000.0   # mV/degC

    v25 = np.interp(25, temp, vout)
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(temp, vout, color=BLUE, lw=2.8, label="simulated output voltage (I1 = 1 A)")
    ax.axvline(25, color=GRAY, ls=":", lw=1.2)
    ax.axhline(v25, color=GRAY, ls=":", lw=1.2)
    ax.text(29, v25 + 0.002, "%.2f V at 25 °C, I1 = 1 A" % v25, fontsize=10.5, color=GRAY)
    ax.annotate("hot (85 °C): %.2f V" % np.interp(85, temp, vout),
                xy=(85, np.interp(85, temp, vout)), xytext=(50, vout.max() - 0.015),
                fontsize=11.5, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.9))
    ax.annotate("cold (5 °C): %.2f V" % np.interp(5, temp, vout),
                xy=(5, np.interp(5, temp, vout)), xytext=(8, np.interp(5, temp, vout) + 0.055),
                fontsize=11.5, color="#14507a",
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.9))

    ax.set_xlabel("temperature (°C) — ngspice sweeps every part's model temperature together")
    ax.set_ylabel("output voltage (V)")
    ax.set_xlim(-20, 120)
    ax.set_ylim(vout.min() - 0.05, vout.max() + 0.05)
    ax.grid(alpha=0.4)
    ax.legend(loc="upper left", framealpha=0.95)
    ax.set_title("Lesson 2 (F): at I1 = 1 A the output drifts %+.2f mV/°C — nothing holds it" % slope)
    ax.text(-18, vout.min() - 0.042,
            "the model's zener has no temperature coefficient, so this is only the VBE term: VBE falls\n"
            "with temperature, so Vout rises (%.2f mV/°C); a real zener adds +5.4 to +10.2 mV/°C —\n"
            "the same sign, so the two reinforce (real net about +7 to +12 mV/°C)" % slope,
            fontsize=10.2, color=GRAY, style="italic")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "02d-temp-drift.png"), facecolor="white")
    plt.close(fig)
    print("wrote 02d-temp-drift.png (%+.2f mV/degC)" % slope)


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 13, "axes.facecolor": "white"})
    dissipation()
    heatsink()
    simulation()
    temperature()
