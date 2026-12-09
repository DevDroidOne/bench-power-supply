# Lesson 0: Power, heat, and finding your way around KiCad

*Bench Power Supply course. KiCad 7.0.11 on Linux Mint. 27 Nov 2026.*

![The big blocks of a bench power supply](img/block-diagram.svg)

## What we are building

A lab bench power supply: plug it into the 230 V wall socket, turn two knobs, and get
any voltage from **0 to 30 V** and any current limit from **0 to 10 A** at the output.

It does two jobs, and every bench supply works this way:

- **Constant voltage (CV):** "Give me 12 V, whatever the load does." The supply holds 12 V.
- **Constant current (CC):** "But never more than 2 A." If the load tries to pull more, the supply
  lowers its voltage just enough that the current stays at 2 A. This is what saves your circuit
  (and your fingers) when something is wired wrong.

We'll build it up in small lessons. In each one you get a circuit that **runs in KiCad's simulator**,
so you can see voltages, currents and heat before anything gets hot on the bench.

---

## 1. Three words: volts, amps, watts

Think of water in a pipe.

| Word | Water picture | Unit | Example |
|---|---|---|---|
| **Voltage** | The pressure pushing the water | volt (V) | A car battery pushes with 12 V |
| **Current** | How much water flows past each second | amp (A) | A kettle draws about 9 A |
| **Resistance** | How narrow the pipe is | ohm (Ω) | A 4 Ω speaker |

They are tied together by **Ohm's law**:

> **current = voltage ÷ resistance** (I = V / R)

Push 12 V through 4 Ω and 3 A flows.

The fourth word matters most in power electronics:

> **power = voltage × current** (P = V × I), measured in **watts (W)**

Power is energy per second. It always goes somewhere. It either does useful work in the
**load** (the thing you're powering: a motor, a lamp, your circuit), or it turns into **heat**.

**Power electronics is the art of moving energy from where it is to where you want it, with as
little as possible turning into heat on the way.** Keep that one sentence in mind for the whole course.

---

## 2. Where the watts go: your first circuit

Here's the circuit you'll draw yourself in section 8:

```
   in             out
    o----[ R1 2 Ω ]----o
    |                  |
  [12 V]            [R2 4 Ω]   <- the load
    |                  |
    o------------------o
          ground
```

- **V1** is a 12 V source, like a battery.
- **R1 (2 Ω)** is a part that sits **in series** with the load. All the current goes through it on its way.
- **R2 (4 Ω)** is the **load**, the thing we actually want to power.

Work it out by hand first. Professionals always do this before they trust a simulator.

1. The current has to get through both resistors, one after the other: 2 Ω + 4 Ω = 6 Ω.
2. Current = 12 V ÷ 6 Ω = **2 A**.
3. Voltage across the load = 2 A × 4 Ω = **8 V**. So the voltage at `out` is 8 V.
4. The series part takes the rest: 12 V − 8 V = **4 V**.
5. Power into the load = 8 V × 2 A = **16 W**. That's useful.
6. Power in the series part = 4 V × 2 A = **8 W**. That's pure heat.

The source supplies 12 V × 2 A = 24 W. 16 W does the job and 8 W warms the room.
**Efficiency** is useful power ÷ total power = 16 ÷ 24 = **67 %**.

**This little circuit is already a power supply.** We took 12 V and made 8 V out of it by
"throwing away" 4 V in a series part. A **linear regulator** does exactly this. It's the
part in most simple power supplies. The only difference is that a linear regulator uses a
**transistor** as the series part, and with feedback it adjusts itself all the time to keep the output steady.
The heat rule doesn't change:

> **Heat in a series part = (voltage across it) × (current through it)**

---

## 3. Two ways to get a lower voltage

**Way 1: burn off the extra (linear).** Put a part in series and let it drop the voltage you
don't want, like in section 2. It's simple, quiet and precise, but the extra voltage times the
current becomes heat. It's like driving a car with your foot flat on the accelerator and
controlling your speed with the brakes. It works and it's smooth, but the brakes glow red.

**Way 2: switch it on and off very fast (switching).** Picture a tap that is never half-open.
It is either **fully open** or **fully shut**, flipped thousands of times a second, and a bucket
smooths the bursts into a steady flow.

- A fully open switch has almost no voltage across it, so voltage × current ≈ 0.
- A fully shut switch has no current through it, so voltage × current = 0.

Either way it makes almost no heat. If the switch is open 40 % of the time, you get about 40 %
of the input voltage out, after smoothing (ideal, lossless, continuous-conduction). The "bucket" is an **inductor** (a coil of wire) plus
a **capacitor**. This circuit is a **buck converter**. Good ones can be 90 to 95 % efficient at favourable step-down ratios; a hard step like 40 V to 5 V at 10 A is less favourable (the table in section 4 assumes ~85 %). The price:
the output has a little leftover ripple and electrical noise from the switching, and it's harder to design.

---

## 4. Why "0–30 V at 10 A" isn't a beginner circuit

30 V × 10 A = **300 W** of output. That's a lot. Now see what a plain linear supply would do.

To give 30 V out at 10 A, the input has to sit a few volts higher: about **40 V**. That leaves
room for the regulator, the ripple (lesson 1) and the days when mains sags below 230 V.

Now set the knobs to **5 V at 10 A**:

- Series part drops 40 V − 5 V = 35 V
- Heat = 35 V × 10 A = **350 W**
- Useful power = 5 V × 10 A = 50 W, so efficiency = 50 ÷ 400 = **12 %**

Worst case is a **short circuit** at the output with the current limit at 10 A. The output is 0 V,
so the series part drops all 40 V: **400 W of heat**. That's a small room heater inside a box.
One big power transistor can safely shed only so much heat — Lesson 0b adds up the thermal resistances in series (chip, pad, heatsink), and even on a good heatsink a few tens of watts per device is the practical limit. So you'd need
6 to 8 of them on a huge heatsink with a fan, fed by a transformer weighing 6 to 8 kg.

**The usual answers** (the buck rows' heat figures assume the buck is ~85 % efficient — an illustrative figure for a hard 40 V to 5 V step; see section 3):

| Approach | How | Heat at 5 V / 10 A | Notes |
|---|---|---|---|
| A. Plain linear | Transformer, rectifier, big series transistors | ~350 W | Simple idea, huge heatsink. Only sensible up to about 3 A. |
| B. **Switcher + linear** (the block diagram above) | A buck converter makes "output + 3 V", then a linear stage drops the last 3 V | ~30 W linear + ~14 W buck | Clean output, modest heat. How good lab supplies are made. |
| C. Buck converter only | The buck converter does the CV/CC control itself | ~9 W | Smallest and cheapest. More ripple and noise. Most cheap modules work this way. |

We'll **learn all the pieces** (rectifier, linear regulator, control loops, buck converter) at small,
safe sizes first, then put **B** (or **C**, if you prefer) together at full size.

---

## 5. A first word on safety (more in a later lesson)

230 V AC from the wall can kill, and a 10 A supply can start a fire. Our rule for this project:
**we don't design or wire the 230 V side ourselves.** It comes from a ready-made, enclosed,
certified part: either a certified enclosed supply, or a safety-isolation transformer in an
earthed enclosure with a fused primary. A bare transformer primary is still mains wiring
(Lesson 6). The fuse, switch and earth wire get their own lesson. Everything we design runs
**below 50 V**, the green area in the block diagram.

---

## 6. Words you met today

| Word | Meaning |
|---|---|
| Load | The thing being powered |
| Series | One after the other, so the same current goes through each |
| Linear regulator | Makes a steady lower voltage by burning off the extra as heat |
| Buck converter | Makes a lower voltage by switching on and off fast and smoothing the result |
| Efficiency | Useful power out ÷ power in |
| CV / CC | Constant voltage / constant current, the two jobs of a bench supply |

---

## 7. A quick tour of KiCad

Open **KiCad** from the start menu. The first window is the **Project Manager**. A **project** is
a folder holding one design. It always has three main files:

| File | What it is |
|---|---|
| `name.kicad_pro` | The project itself (settings) |
| `name.kicad_sch` | The **schematic**: the circuit drawing |
| `name.kicad_pcb` | The **PCB**: the real board with copper tracks |

The buttons on the right of the Project Manager open the tools:

- **Schematic Editor**: where you draw the circuit. We'll live here, and its built-in
  **Simulator** (menu **Inspect → Simulator…**) is how we'll test everything.
- **Symbol Editor**: for making your own schematic symbols (rarely needed).
- **PCB Editor**: where you lay out the real board (at the end of the course).
- **Footprint Editor**: for making your own footprints.
- **Calculator Tools**: handy calculators, like track width for a given current.

Two words to get straight:

- A **symbol** is how a part looks in the schematic. A resistor is a little rectangle with two pins.
- A **footprint** is the shape of the part's copper pads on the PCB. The same resistor symbol could
  have a small surface-mount footprint, or a big through-hole one with leads 10 mm apart.

You choose symbols while drawing. Footprints only matter when we make a board.

**Simulation** means KiCad hands your schematic to a program called **ngspice**. It works out every
voltage and current in the circuit, step by step in time, and shows them as graphs. It's already
built into your KiCad, so there's nothing to install.

> Your KiCad is version 7.0.11. Newer versions (9 and later) have a nicer simulator window, and we can
> upgrade later if you like. Everything in this course works in 7. Projects made in 7 open fine in newer
> versions, but not the other way round.

---

## 8. Your turn: draw and simulate the circuit from section 2

Make your own copy. Don't open the reference one until you've tried. A reference project to
compare with is in `kicad/00-hello-reference/`. It was checked in the simulator: 8 V at `out`,
2 A, 8 W in R1, 16 W in R2.

**Make the project**

1. In the KiCad Project Manager: **File → New Project…**
2. Go to `Documents/Bench-Power-Supply/my-work/` (create the `my-work` folder if it isn't there),
   name it `hello`, and click **Save**. KiCad makes a `hello` folder with the three files.
3. Double-click `hello.kicad_sch` in the list on the left. The Schematic Editor opens.

**Place the parts.** Shortcut keys work when the mouse is over the drawing.

4. Press **A** (Add Symbol). In the search box type `VDC` and pick **VDC** under
   **Simulation_SPICE**. Click **OK**, then click on the sheet to drop it. Press **Esc**.
5. Press **A** again, type `R`, and pick **R** under **Device**. While it hangs on the mouse,
   press **R** to rotate it sideways, then click to drop it. This is R1.
6. Press **A**, pick **R** again, and drop it upright (don't rotate). This is R2.
7. **Ground**, the 0 V point that every other voltage is measured from. Press **A**, type
   `reference potential` in the search box, and pick the symbol named **0** under **Simulation_SPICE**
   ("0V reference potential for simulation"). Drop it below the circuit.
   > **KiCad 7 trap:** don't use the usual **GND** symbol from the `power` library here. In KiCad 7 the
   > simulator doesn't treat a net called "GND" as ground, and the simulation fails. The simulator's ground
   > must be called **0**. (When we make a PCB later, we'll sort out GND vs 0.)

**Wire it up**

8. Press **W** (Add Wire). Click exactly on the **end** of a pin (the small circle), move, and click
   on the end of the other pin. Press **Esc** when done. Make these connections:
   - V1 **+** (top) → R1 left end
   - R1 right end → R2 top
   - R2 bottom → the ground (0) symbol
   - V1 **−** (bottom) → the ground (0) symbol

   The small circle on a pin end disappears once a wire is properly connected to it.
   **A wire must end on a pin.** A wire that just runs across a pin, without ending there, is *not* connected.

**Set the values**

9. Hover over R1 and press **V** (edit value). Type `2` and press Enter. Do the same for R2 with `4`
   and V1 with `12`.
   *(KiCad reads `2` as 2 Ω on a resistor and `12` as 12 V on a voltage source.)*

**Name the wires.** This makes the graphs easier to read.

10. Press **L** (Add Label), type `out`, and click on the wire between R1 and R2.
    Do it again with `in` on the wire between V1 and R1.
11. Save with **Ctrl+S**.

**Simulate it**

12. Menu **Inspect → Simulator…**. A new window opens.
13. In the simulator window, open the **Simulation** menu and choose **Settings…**
    (or click the gear button — the "Sim Command" button — to open the same dialog). Pick the **Operating Point** tab and click **OK**.
    ("Operating point" means: work out the steady DC voltages and currents.)
14. Click **Run Simulation** (the green ▶ button).
15. The text box at the bottom shows **Simulation results:** with every voltage and current.
    Find `V(/out)` and the current `I(V1)`, and check them against your hand calculation in section 2.
    (KiCad puts a `/` in front of label names. It just means "on this sheet".)
    You'll see the current as **−2 A**. The minus sign isn't a mistake: the simulator counts current
    flowing *into* the + end of a source as positive. A source that is *delivering* 2 A shows −2 A.

**Now a graph**

16. **Settings…** (the gear button) again, pick the **Transient** tab (a "movie over time"), set
    **Time step** `10u` (10 microseconds) and **Final time** `10m` (10 milliseconds), then **OK**,
    then **Run Simulation**.
17. Click the **Probe** button, then click the `out` wire in your schematic. A flat line at 8 V appears.
    Click a pin of R2 to plot its current. You'll see 2 A.

Nothing moves over time here, since it's a battery and two resistors, so the lines are flat. In
later lessons they won't be.

**If something goes wrong**

- *"Simulator requires a fully annotated schematic"*: a part is still called `R?`. Use
  **Tools → Annotate Schematic…** and click **Annotate**.
- *An error about a singular matrix or a floating node*: a wire isn't really connected, or the
  ground is missing or is a GND symbol instead of the **0** symbol. Zoom in and check every pin's
  circle has disappeared.
- Compare with the reference: open `kicad/00-hello-reference/hello.kicad_pro`, or just look at
  the picture:

  ![Hello circuit: V1 12 V source, R1 2 Ω in series, R2 4 Ω load to ground](img/00-hello-sch.png)

---

## 9. Check yourself

Answer these before Lesson 0b. Work each one out by hand first, then change the value in KiCad and
re-run to see if you were right.

1. Change **R2 to 2 Ω**. What's the voltage at `out`, the current, and the heat in R1?
2. With R2 back at 4 Ω, suppose you wanted exactly **6 V** at `out`. What value should R1 be,
   and how hot does it get?
3. In your own words: why does a linear regulator get hotter when you set the output voltage *lower*?

Next: [Lesson 0b, the physics toolkit](00b-physics-toolkit.md) — what's really flowing (charge), and how to calculate any resistor circuit by hand. Lesson 1 follows after 0b: from the wall's AC to DC. Transformer, bridge rectifier and smoothing capacitor:
ripple, the big current spikes in the diodes, and the switch-on surge.
