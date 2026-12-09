#!/usr/bin/env python3
"""Lesson 1: extra beginner diagrams (01c-*) used in lessons/01-ac-to-dc.md.

Draws two high-resolution PNGs into lessons/img/:
  01c-rms-sine.png     Part A: the 230 V RMS mains sine (peaks +/-325 V, 20 ms period)
  01c-ripple-zoom.png  Part E: one 10 ms capacitor recharge cycle (30 V, 10 A, 47 000 uF)

The existing figures (01a-*, 01b-*) are produced by tools/lesson1_analysis.py and are
NOT regenerated or touched by this script.
Run:  python3 tools/lesson1_diagrams.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
IMG = os.path.join(ROOT, "lessons", "img")
BLUE, RED, ORANGE, GRAY = "#1f77b4", "#d62728", "#ff7f0e", "#555555"


def rms_sine():
    """Part A: 230 V RMS mains sine, annotated peak/RMS/period."""
    v_rms = 230.0
    v_peak = v_rms * np.sqrt(2)          # 325.3 V, the lesson rounds to 325 V
    t = np.linspace(0, 0.040, 4001)     # 40 ms = two full cycles at 50 Hz
    v = v_peak * np.sin(2 * np.pi * 50 * t)
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.plot(t * 1000, v, color=BLUE, lw=2.4)
    ax.axhline(0, color="k", lw=0.8)
    # RMS / DC-equivalent line
    ax.axhline(v_rms, color=RED, ls="--", lw=1.8)
    ax.text(15, 268, "230 V DC-equivalent (RMS)", color=RED, fontsize=12.5,
            ha="center", bbox=dict(fc="white", ec="none", alpha=0.85))
    # peak markers and labels
    for x in (5, 25):
        ax.plot([x], [v_peak], "o", color=RED, ms=5)
    for x in (15, 35):
        ax.plot([x], [-v_peak], "o", color=RED, ms=5)
    ax.annotate("+325 V peak", xy=(5, v_peak), xytext=(8.5, 358), fontsize=13,
                arrowprops=dict(arrowstyle="->", color=GRAY))
    ax.annotate("−325 V peak", xy=(15, -v_peak), xytext=(18.5, -355), fontsize=13,
                arrowprops=dict(arrowstyle="->", color=GRAY))
    # period: peak to peak
    ax.annotate("", xy=(25, 398), xytext=(5, 398),
                arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.4))
    ax.text(15, 410, "20 ms = one full cycle (50 Hz)", ha="center", fontsize=12.5, color=GRAY)
    # the conversion rule
    ax.text(0.5, -395, "V_peak = √2 × V_RMS ≈ 1.414 × 230 V ≈ 325 V   (650 V peak to peak)",
            fontsize=13, bbox=dict(fc="#fff8ec", ec=ORANGE))
    ax.set_xlim(0, 42)
    ax.set_ylim(-430, 430)
    ax.set_xticks(np.arange(0, 41, 5))
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("voltage (V)")
    ax.grid(alpha=0.4)
    ax.set_title("Lesson 1 (A): “230 V” mains is the RMS value — the sine really swings ±325 V")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "01c-rms-sine.png"), facecolor="white")
    plt.close(fig)
    print("wrote 01c-rms-sine.png")


def ripple_zoom():
    """Part E: one 10 ms recharge cycle of the smoothing capacitor.

    Numbers taken from the lesson's Part E/F text: peak ≈ 36.0 V, trough = 34.6 V,
    diodes conduct ≈ 3.3 ms, capacitor alone drains ≈ 6.7 ms,
    sag = 9.3 A × 6.7 ms ÷ 47 000 µF ≈ 1.33 V (simulated ripple 1.36 V).
    """
    v_peak, v_trough = 36.0, 34.6
    t_on, t_off = 3.3, 6.7                       # ms
    t = np.linspace(0, 11.0, 2201)               # one cycle plus a glimpse of the next
    v = np.empty_like(t)
    m = t <= t_on                                  # diodes on: follow the AC hump up
    v[m] = v_trough + (v_peak - v_trough) * np.sin(np.pi * t[m] / (2 * t_on))
    m = (t > t_on) & (t <= t_on + t_off)           # diodes off: linear sag
    v[m] = v_peak - (v_peak - v_trough) * (t[m] - t_on) / t_off
    m = t > t_on + t_off                           # start of the next recharge
    v[m] = v_trough + (v_peak - v_trough) * np.sin(np.pi * (t[m] - t_on - t_off) / (2 * t_on))

    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=135)
    ax.axvspan(0, t_on, color=ORANGE, alpha=0.13)
    ax.axvspan(t_on, t_on + t_off, color=BLUE, alpha=0.10)
    ax.axvspan(t_on + t_off, 11.0, color=ORANGE, alpha=0.13)
    ax.plot(t, v, color=RED, lw=2.6)
    ax.axhline(v_peak, color=GRAY, ls="--", lw=1.1)
    ax.axhline(v_trough, color=GRAY, ls="--", lw=1.1)
    for x, y in ((3.3, v_peak), (0, v_trough), (10, v_trough)):
        ax.plot([x], [y], "o", color=RED, ms=5)
    # interval labels
    ax.text(t_on / 2, 37.58, "diodes ON ≈ 3.3 ms\nAC recharges the capacitor",
            ha="center", va="top", fontsize=11.5, color="#c77000")
    ax.text(t_on + t_off / 2, 37.58, "diodes OFF ≈ 6.7 ms\nthe capacitor supplies the load",
            ha="center", va="top", fontsize=11.5, color="#1b4f80")
    # peak / trough / ripple annotations
    ax.annotate("peak ≈ 36.0 V", xy=(3.3, v_peak), xytext=(4.3, 36.42), fontsize=12.5,
                arrowprops=dict(arrowstyle="->", color=GRAY))
    ax.annotate("trough ≈ 34.6 V", xy=(10, v_trough), xytext=(9.4, 34.12), ha="right",
                fontsize=12.5, arrowprops=dict(arrowstyle="->", color=GRAY))
    ax.annotate("", xy=(11.35, v_peak), xytext=(11.35, v_trough),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
    ax.text(11.55, 35.3, "ripple\n≈ 1.4 V", color=RED, fontsize=12, va="center")
    # the lesson's arithmetic
    ax.text(6.0, 33.55, "capacitor-only sag: ΔV = I × Δt ÷ C\n≈ 9.3 A × 6.7 ms ÷ 47 000 µF ≈ 1.33 V (simulated: 1.36 V)",
            ha="center", fontsize=11.5, bbox=dict(fc="white", ec=GRAY, alpha=0.9))
    ax.set_xlim(0, 12.6)
    ax.set_ylim(33.0, 37.75)
    ax.set_xticks(np.arange(0, 11, 1))
    ax.set_xlabel("time from one ripple trough to the next (ms)")
    ax.set_ylabel("capacitor voltage  dc_plus (V)")
    ax.grid(alpha=0.4)
    ax.set_title("Lesson 1 (E): zoom on one 10 ms recharge cycle (30 V transformer, 10 A load, 47 000 µF)")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "01c-ripple-zoom.png"), facecolor="white")
    plt.close(fig)
    print("wrote 01c-ripple-zoom.png")


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 13, "axes.facecolor": "white"})
    rms_sine()
    ripple_zoom()
