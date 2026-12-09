# Bench Power Supply: learning KiCad and power electronics by building one

Goal: design and simulate a lab bench power supply, **0–30 V, 0–10 A, constant voltage and
constant current**, fed from 220 V mains. We'll learn KiCad and power electronics one small lesson
at a time along the way. Every circuit runs in KiCad's built-in simulator (ngspice).

Software: KiCad 7.0.11 (Linux Mint package), which has ngspice built in.

## Lessons

| # | Topic | Status |
|---|---|---|
| 0 | [Power, heat, and finding your way around KiCad](lessons/00-start-here.md) | ready |
| 0b | [The physics toolkit: charge, voltage, resistance, Kirchhoff, dividers, power, heat](lessons/00b-physics-toolkit.md) | ready |
| – | [Component guide: what each part does](lessons/components-guide.md) | reference |
| 1 | [AC to DC: transformer, bridge rectifier, smoothing capacitor (ripple, diode current, switch-on surge)](lessons/01-ac-to-dc.md) | ready |
| 2 | [The linear regulator and why it gets hot (heatsinks, the 400 W problem)](lessons/02-linear-regulator.md) | ready |
| 3 | Control loops with an op-amp: constant voltage, then constant current | next |
| 4 | The buck converter: switching instead of burning | planned |
| 5 | Putting it together at full size: buck pre-regulator + linear post-regulator | planned |
| 6 | The mains side and safety: fuse, switch, earth, ready-made supply; parts list priced in South Africa | planned |
| 7 | (optional) PCB layout | planned |

The order may change as we go. Every lesson has a **"How it works: the physics and math"** part:
where the formulas come from, a worked calculation by hand, then the same circuit in the simulator to check it.

## Folders

```
lessons/      the lesson notes (open them in order), pictures in lessons/img/
kicad/        reference KiCad projects for each lesson, checked in the simulator
my-work/      your own KiCad projects: make your copy of each lesson's circuit here
tools/        helper scripts used to build and check the reference circuits
```

## Rules for this project

- Everything we design runs **below 50 V**. The 220 V side is only ready-made, enclosed, certified parts.
- Every real part must be buyable in South Africa (Communica, Mantech, RS Components SA, PiShop,
  Micro Robotics, DigiKey ZA, Mouser ZA), with shop, part code, price and the date it was checked.

## For the curious: the checking tools

```bash
# simulate a schematic from the command line and print the results
python3 tools/runsim.py kicad/00-hello-reference/hello.kicad_sch --print --vec "v(out)" "@r1[p]" "@r2[p]" "i(v1)"

# re-run Lesson 2's simulation and check every number in its tables still matches
python3 tools/check_lesson2.py
```

`tools/kisch.py` writes KiCad 7 schematic files from a short Python script (each reference
project has a `make.py`). `tools/runsim.py` exports the SPICE netlist with `kicad-cli` and runs it
through the same ngspice library KiCad uses. `tools/lesson1_analysis.py`, `tools/lesson1_diagrams.py`
and `tools/lesson2_figures.py` draw the figures in `lessons/img/` straight from simulated data, so a
figure and the text beside it cannot disagree for long.
