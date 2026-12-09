# Lesson 1: From the wall's AC to DC: transformer, bridge rectifier, smoothing capacitor

*Bench Power Supply course. Read Lessons 0 and 0b first. 27 Nov 2026.*

Our bench supply needs a steady DC voltage of about **40 V** that can deliver **10 A**. Everything
else (regulator, control loops) works from that. The wall socket gives us **230 V AC**. This lesson
turns one into the other with three parts:

```
 230 V AC  ->  [ transformer ]  ->  30 V AC  ->  [ bridge rectifier ]  ->  bumpy DC  ->  [ capacitor ]  ->  ~35 V DC loaded
 (mains)        steps down,                       4 diodes: flips the                     charge tank:
                isolates                          negative halves up                      fills up the gaps
```

As always: **the physics first, then a hand calculation, then the simulator checks it.**

---

## Part A: What "AC" really is

**DC** (direct current) pushes one way, steadily, like a battery.
**AC** (alternating current) pushes one way, then the other, smoothly back and forth in a **sine wave**.

South African mains:
- reverses **50 times a second**: **50 Hz** (hertz = cycles per second). One full cycle takes 1/50 s = **20 ms**.
- is called **230 V** (officially 230 V ±10 %; many people still say 220 V).

### "230 V" is not the peak. RMS explained

A sine wave keeps changing, so which number is "the voltage"? The number on the label is the
**RMS** value (root-mean-square): **the DC voltage that would heat a resistor by the same amount.**
A 230 V AC kettle gets exactly as hot as it would on 230 V DC.

For a sine wave, the peak is higher than the RMS by √2 ≈ 1.414:

> **V_peak = V_RMS × 1.414** · **V_RMS = V_peak × 0.707**

So 230 V mains actually swings to **+325 V and −325 V** every cycle. That's 650 V from one peak to the other.
**One more reason never to touch it.**

Why √2? Heat goes as V². Averaged over a cycle, a sine wave's V² comes to exactly **half of V_peak²**.
The DC voltage giving the same heat is therefore √(½) × V_peak = 0.707 × V_peak.

![230 V RMS sine wave: peaks at +325 V and −325 V, one cycle every 20 ms](img/01c-rms-sine.png)

*The label says 230 V, but the wave itself swings ±325 V — the dashed line is the DC voltage that would heat a resistor identically.*

---

## Part B: The transformer: changing AC voltage, and isolation

**What's inside:** two separate coils of copper wire wound on the same iron core. The **primary** (from the
mains) and the **secondary** (to our circuit) **don't touch**. There's no wire connection between them at all.

**How it works** (two pieces of physics):

1. **A current in a coil makes a magnetic field** in the iron. AC current makes a field that keeps growing,
   shrinking and reversing, 50 times a second.
2. **A *changing* magnetic field passing through a coil makes a voltage in that coil.** This is
   Faraday's law of induction: the faster the field changes and the more turns of wire it passes through,
   the bigger the voltage.

Both coils sit around the same changing field, so **each turn of wire gets the same voltage**,
whichever coil it's in. That gives the transformer rule:

> **V_secondary ÷ V_primary = turns_secondary ÷ turns_primary**

For 230 V → 30 V the ratio is 30/230, so for every 1000 turns on the primary there are about 130 turns on the secondary.

**Power in ≈ power out** (good transformers are 90 to 98 % efficient). So if the voltage goes **down** by 7.7×,
the current goes **up** by 7.7×: 10 A on the secondary is only about 1.3 A from the mains. At 90–98 %
efficiency that's really 1.3–1.45 A for a resistive load — and for our spiky rectifier load the primary RMS
current is about 2.3 A (Part F).

**Why it only works with AC:** steady DC makes a steady field, and a field that doesn't change induces nothing.

**Why it's the safety hero:** the secondary has **no wire connection to the mains**. That's called
**isolation**, and it's why we only design on the secondary side: it removes the mains shock path. But the
30 V rail is still **live energy** — it can deliver a damaging short-circuit current, and the capacitor holds
about 38 J (Part E). Before touching or working on it, **discharge the capacitor and verify 0 V** with a meter.

![Transformer: two coils on one iron core, no wire between them](img/01c-transformer.svg)

*Only the changing magnetic field crosses the gap between the windings — that gap is the isolation.*

**What a label like "30 V, 500 VA" means:**
- **30 V** is the RMS secondary voltage **at full load**. With no load it's 5 to 10 % higher, because the
  windings' own resistance drops some voltage when current flows.
- **500 VA** (volt-amps, roughly watts) is how much it can deliver before it overheats.

> **In the simulator** we don't model the mains or the iron core. We draw the **secondary only**, as a 50 Hz
> sine source plus a small resistor standing in for the winding's copper resistance. It's honest, simple, and
> keeps 230 V out of our drawings.

One reconciliation: the simulator's source is a **30 V RMS EMF behind 0.1 Ω** (`ampl = 42.43`). A bought
"30 V" transformer is rated **at full resistive load**, so with the ~6 % regulation here (0.1 Ω drops about
6 % at full load) its EMF would be about **31.8–32 V**. Rerunning the full-size simulation at 32 V gives an
average of **37.7 V** and a trough of **37.0 V** — a real rail about 2 V higher. Our 30 V simulation is
therefore **conservative**.

---

## Part C: The diode: a one-way valve

**What's inside:** a chip of silicon treated (*doped*) two ways:
- The **P side** has atoms that are each missing an electron. Those gaps are called **holes**, and they act
  like positive charges that can move.
- The **N side** has atoms with a spare electron each, free to move.

Where the two sides meet, the spare electrons and holes fill each other in, leaving a thin zone with **no free
charges**: the **depletion layer**. It works like a little **hill of about 0.6 V** that charges must climb.

- **Forward** (+ on P, called the *anode*; − on N, called the *cathode*): push harder than the hill and current
  flows easily. The diode then drops only **about 0.6 to 1 V**, depending on the current.
- **Reverse**: the push makes the hill *taller* and the layer wider. **Almost no current flows**, until you
  exceed the reverse voltage rating and it breaks down.

The symbol is an arrow showing the direction current is allowed to flow, with a bar at the cathode end:
`anode ──▶|── cathode`.

**The diode's equation.** Current grows *exponentially* with voltage:

> **I = I_s × e^(V ÷ (n × 0.026 V))**
>
> I_s is tiny (nanoamps), and 0.026 V is the "thermal voltage" at room temperature.

In practice: **every extra ~0.09 V of forward voltage gives about 10× the current** (for our power diode).
So the forward voltage stays nearly constant, around 0.7 to 1 V, over a huge range of currents. At high
currents the silicon's own resistance adds a little more. Our simulation model is a typical big power
diode:

| Current | Forward voltage (model) |
|---|---|
| 1 A | 0.75 V |
| 10 A | 0.95 V |
| 17.5 A | 1.06 V |

**Heat in a diode = forward voltage × current, averaged over time.** In a bridge, two diodes are always in
the current's path, and during the current spikes (Part F) each drops 1 to 1.4 V. The simulation gives
**6 W per diode, 24 W for the whole bridge** at 9.3 A. A big bridge rectifier must be bolted to a heatsink.

**What to look for when buying one:**
- **Current rating**, with a good margin above your average current (and it must survive the spikes in Part F).
- **Reverse voltage rating** of at least **2×** the peak AC it will see. Ours sees about 42 V, so 100 V or more,
  and 200 V+ costs almost nothing extra.

---

## Part D: The bridge rectifier: four valves, both halves used

One diode alone passes only the positive halves and throws the negative halves away. That's a *half-wave*
rectifier, and it's wasteful. **Four diodes in a "bridge"** steer **both** halves to the output in the same
direction:

```
                    dc_plus  (to capacitor and load)
                       o
               +-------+-------+
               |               |
            D1 ▲            D2 ▲      every arrow points UP:
               |               |      current may only flow upwards,
    ac_a  o----+               +----o  ac_b
               |               |
            D3 ▲            D4 ▲
               |               |
               +-------+-------+
                       |
                   ground (0)  (back from the load)
```

Follow the current for each half of the AC wave:

```
   Half-cycle 1 (ac_a is +):   ac_a -> D1 -> dc_plus -> load -> ground -> D4 -> ac_b
   Half-cycle 2 (ac_b is +):   ac_b -> D2 -> dc_plus -> load -> ground -> D3 -> ac_a
```

- **The load always sees current flowing the same way.** The negative halves are flipped up.
- **Each path goes through 2 diodes**, so we lose **2 × ~1 V ≈ 2 V**.
- The output now has bumps at **100 Hz** (two per mains cycle), not 50. That doubles how often the capacitor
  gets refilled (Part E).

![Bridge rectifier: which diode pair conducts in each AC half-cycle](img/01c-bridge-conduction.svg)

*Whichever way the AC points, the bridge steers the current through the load in the same direction.*

(Bridges come as one four-legged part with `~ ~ + −` marked on it. We'll draw four separate diodes so you can see them work.)

---

## Part E: The smoothing capacitor: a charge tank

### What's inside, and its two equations

A capacitor is **two metal plates separated by a thin insulator**. Push current in, and charge piles up
on one plate while an equal charge leaves the other. The more charge stored, the higher the voltage between
the plates:

> **Q = C × V**: charge (coulombs) = capacitance (farads) × voltage

**Capacitance (C)** is how much charge it holds per volt, like how **wide** a water tank is. A wide
tank's level rises slowly as water flows in. Big smoothing capacitors are **thousands of microfarads**
(1 µF = one millionth of a farad).

Now ask how fast the voltage changes. Current is charge per second, so:

> **I = C × (change in V ÷ change in time)**, or turned around: **ΔV = I × Δt ÷ C**

**Read it in plain words:** draining a current I out of a capacitor for a time Δt makes its voltage fall by
I × Δt ÷ C. A bigger C means a smaller fall. **A capacitor resists quick changes in voltage**, and that's
exactly what smoothing needs.

Energy stored: **E = ½ × C × V²**. A 47 000 µF capacitor at 40 V holds ½ × 0.047 × 40² = **38 J**. That's
enough to weld a screwdriver tip if you short it, so treat big charged capacitors with respect — and make it
a habit: **discharge it through a resistor, then verify 0 V with a meter before touching or working on the
circuit**, even though the transformer has isolated you from the mains.

**Big capacitors are "electrolytic" and have a + leg and a − leg** (in KiCad: the symbol `C_Polarized`,
with a + sign). Connected backwards, they heat up and can burst. They also have a **voltage rating** that
must never be exceeded (see question 5 at the end).

### How smoothing works

1. Near each peak, the bridge voltage rises above the capacitor's voltage. The diodes conduct and **top up
   the capacitor**.
2. After the peak, the AC falls away below the capacitor voltage. The diodes switch off (reverse-biased), and
   **the load runs only from the capacitor**, which slowly sags.
3. The next peak (10 ms later at 100 Hz) tops it up again.

The output becomes a nearly steady DC with a small sawtooth on it: the **ripple**.

### The ripple formula (hand calculation)

Between top-ups the capacitor supplies the load current I for roughly one half-cycle, Δt = 1 ÷ (2 × 50 Hz) = 10 ms:

> **Ripple ΔV ≈ I ÷ (2 × f × C)** = I × 0.01 s ÷ C

(It's a slight overestimate, because the capacitor is being refilled for part of that 10 ms.)

| Case | Load current | Capacitor | Hand ripple | Simulated ripple |
|---|---|---|---|---|
| Small: 12 V transformer | about 1 A | 4 700 µF | 1 × 0.01 ÷ 0.0047 ≈ **2.1 V** | **1.39 V** |
| Full: 30 V transformer | about 10 A | 10 000 µF | 10 × 0.01 ÷ 0.01 ≈ **10 V** | **6.2 V** |
| Full: 30 V transformer | about 10 A | 47 000 µF | 10 × 0.01 ÷ 0.047 ≈ **2.1 V** | **1.36 V** |

**Why is the simulator's ripple about ⅓ smaller than the formula's?** The capacitor isn't drained for the
full 10 ms. The diodes are refilling it for about 3.3 ms of every half-cycle (Part F), so it only drains for
about 6.7 ms. Redo the sum with that: 9.3 A × 0.0067 s ÷ 0.047 F = **1.33 V**, almost exactly what the
simulator found. **The simple formula errs on the safe side**, which is what you want from a design rule.

![One 10 ms recharge cycle of the smoothing capacitor](img/01c-ripple-zoom.png)

*Near each AC peak the diodes refill the capacitor (≈ 3.3 ms); for the rest of the 10 ms it alone feeds the load — an idealised sketch drawn from the simulation's numbers, not a simulator trace.*

**Why ripple matters:** the regulator after this needs a few volts of headroom at the **bottom** of the
ripple, not the average. A big ripple wastes voltage and makes more heat in the regulator.

### The DC voltage (hand calculation)

> **Peak DC ≈ V_peak − 2 diode drops − winding drop** · **Average DC ≈ peak DC − ½ ripple**

Full size, first guess: 30 V × 1.414 = 42.4 V peak, minus 2 × 1 V for the diodes, minus 1 V of
half-ripple ≈ **39 V**.

**The simulator says 35.3 V average.** Where did the missing volts go? Into the current **spikes** (Part F).
The diodes don't carry a gentle 10 A. They carry short bursts of about **43 A**, and at the instant of maximum
current (42.7 A) `dc_plus` is only about **35.3 V**: 42.43 V peak − 2 × 1.41 V diode drops − 42.7 A × 0.1 Ω
winding drop (4.3 V). But that 35.3 V is an *instantaneous* value at peak current, not the average. The
capacitor keeps charging after the current peak, and its own voltage peak, **35.97 V**, occurs near the **end**
of conduction, when the diode and winding drops are small. Then it sags through the ripple until the next
top-up, so:

> **Average DC ≈ peak − ½ ripple = 35.97 − 0.68 = 35.29 V** (simulator)

*This is exactly why we simulate:* the easy sum above lands near 35.3 V, but for the wrong reason — at the
wrong instant.

**What it means for our design:** the regulator after this needs about 3 V of headroom at the **bottom** of
the ripple: 34.6 V − 3 V ≈ **31.6 V** maximum output. That's just enough for 30 V at normal mains. But when
the mains sags 10 %, everything shrinks and we'd only manage about 27 V. A real build would want a
**32 to 34 V** transformer. We'll settle that in Lesson 5. Keep it in mind.

![Small rectifier: AC in, DC out](img/01a-wave.png)

*Both of these figures show the **small 12 V case**, not the full-size 30 V supply discussed above.*

![10 000 µF vs 47 000 µF](img/01b-cap-compare.png)

*10 000 µF vs 47 000 µF ripple, also in the small 12 V case.*

---

## Part F: The hidden problem: current spikes

The diodes only conduct **near the peaks**, for a short window each half-cycle. The capacitor has to be
refilled in that short window with all the charge the load used over the full 10 ms. **Same charge, much
less time, so much bigger current:**

> charge per half-cycle = 10 A × 10 ms = 0.1 coulomb
>
> if the diodes conduct for only ~3.3 ms (simulated): average current while conducting = 0.1 C ÷ 0.0033 s ≈ **30 A**

The simulated peaks reach **43 A**, while the load draws a steady ~10 A:

![Diode current spikes](img/01b-diode-current.png)

*Reading the graph:* this is the current in the transformer winding. It's AC, so it flows one way (up, D1+D4
conducting) and then the other way (down, D2+D3 conducting). The bridge sends both to the capacitor in the
same direction. In between, about 6.7 ms out of every 10, **no current flows from the transformer at all**,
and the capacitor carries the load on its own.

**Consequences** (this is real-world power electronics):

1. **Transformer size.** Heating goes as current² (Lesson 0b), and spiky current heats the windings much more
   than smooth current of the same average. The winding's RMS current is **17.8 A** for 9.3 A of DC — **1.9×**
   the DC load current. The usual rule of thumb for a bridge with a capacitor-input filter is that the
   **secondary RMS current is about 1.6–1.8× the DC load current**. So size the transformer by VA =
   V_RMS × I_RMS = 30 V × 17.8 A ≈ **534 VA**, even though the DC side delivers only about **330 W**
   (35.3 V × 9.3 A). (534 VA happens to be only ~1.6× those DC watts here, because V_DC ÷ V_secondary ≈ 1.18
   offsets the current ratio — don't use "VA ≈ 1.6–1.8 × DC watts" as a general rule.)
2. **Diodes** must handle the repeated peaks (datasheets give a "peak repetitive" and a "surge" current).
3. **Capacitor heat.** The capacitor's charge and discharge currents (**15.2 A RMS** in the simulation) flow through its own
   small internal resistance and warm it up. Capacitors have a **ripple current rating**. Exceed it and they dry
   out and die early. This is why big supplies use **several capacitors in parallel**: the current, and the heat,
   are shared. Note the simulated capacitor is **ideal (no ESR)**. Real 47 mF parts have roughly **10–19 mΩ** of
   ESR, which at 15.2 A RMS means about **2–4 W** dissipated in the can, plus a **0.3–0.6 V** ESR ripple step at
   each charge peak. Choose a ripple-current rating of at least about **2× the average DC current** (≈ **19 A**
   here).

![Full-size rectifier schematic](img/01b-sch.png)

*Full-size schematic behind Parts E–G: 30 V source behind 0.1 Ω, bridge, 47 000 µF capacitor and 3.8 Ω load.*

---

## Part G: Switch-on surge (inrush)

At switch-on the capacitor is **empty, at 0 V**. To the transformer, an empty capacitor looks like a
**short circuit** for a moment, and only the winding and diode resistances limit the current. If the switch
happens to close at the very peak of the AC (worst luck), the first gulp is huge:

| Switched on at | Peak current in the first cycle (simulated) |
|---|---|
| zero crossing (best case) | 215 A |
| the peak (worst case) | 325 A |

![Inrush at switch-on](img/01b-inrush.png)

The capacitor is **95 % charged in 30–35 ms**; it is fully settled into its final ripple band after about
**80 ms (~4 cycles)** (there is still a 55 A spike at 40 ms). In a real build, this is handled by:
- a **slow-blow (time-delay) fuse** that tolerates the short surge;
- an **NTC thermistor** (a resistor that starts at a few ohms when cold and drops to almost nothing once warm)
  in series. Use a **power-rated inrush NTC**, placed where it stays warm, and remember its limits: its hot
  resistance still dissipates some power, a **hot restart gives little limiting**, and it **may cool at light
  load** and lose its protection. It does not replace the fuse;
- or a **soft-start relay** that shorts out a resistor after a moment — preferred for repeated switching.

(Big transformers, toroidal ones especially, also draw their own magnetising surge on the mains side. That's a
Lesson 6 topic.)

---

## Part H: The same physics hides inside "switch-mode" supply modules

Remember the other route from Lesson 0: a ready-made isolated supply module instead of a heavy transformer.
**Its very first stage is exactly this lesson**: a bridge rectifier and a capacitor, straight on the 230 V
mains, making **325 V DC**. Only then does it switch at high frequency to make the low voltage. Everything
you learned here (peak vs RMS, ripple, spikes, inrush) applies inside it, at mains voltage. That's why we buy
that part ready-made and certified.

---

## Part I: Your turn in KiCad

### Look first

Open `kicad/01a-small-rectifier/small-rectifier.kicad_pro` (**File → Open Project…**), open the schematic,
then **Inspect → Simulator… → Run Simulation**. The transient command is already on the sheet. Click **Probe**,
then click the `dc_plus` wire, then the `ac_a` wire. Zoom into the graph by dragging a box with the mouse.

**What you'll see on `ac_a`:** not a full sine wave! The simulator measures every wire against ground.
When `ac_a` swings positive, D1 conducts and holds it just above `dc_plus`. When it swings negative, D3
conducts and holds it at about −0.8 V. The clipped shape shows you the diodes switching on and off.
The full AC wave appears *between* `ac_a` and `ac_b`. The picture above (`01a-wave.png`) plots exactly that.

![Small rectifier schematic](img/01a-sch.png)

### Then build your own copy in `my-work/rectifier`

1. **File → New Project…**, save it as `my-work/rectifier`, then open the schematic.
2. **The AC source** (our stand-in for the transformer): press **A**, search `VSIN`, and place it.
   Hover over it, press **E** (properties), and click **Edit Simulation Model…**. In the parameter list,
   set **ampl** (amplitude, which is the **peak**, not RMS) = `16.97` and **f** (frequency) = `50`.
   Leave the others at 0. OK, then OK.
3. **Winding resistance:** a **Device → R** next to the source, value `0.3`.
4. **The four diodes:** press **A**, search `D`, and pick **D** under **Simulation_SPICE**. (Not the one
   under `Device`: this one is ready for simulation.) Press **R** to rotate it until its bar (the cathode)
   points **up**. Hover, press **E**, then **Edit Simulation Model…**, and set **is** = `5.5n`, **n** = `1.5`
   and **rs** = `0.0123`. Then copy it three times: select it, **Ctrl+C**, **Ctrl+V**, click to drop.
   If the copies end up with the same name (D1, D1…), use **Tools → Annotate Schematic…**, choose
   **Reset existing annotations**, and click **Annotate** to renumber them D1 to D4.
5. **Capacitor:** **A**, search `C_Polarized` (under **Device**), value `4700u`. Its **+** end goes to `dc_plus`.
6. **Load:** a resistor, value `15`.
7. **Ground:** the **0** symbol (Simulation_SPICE) on the bottom line.
8. **Wires** (**W**) as in the picture, and **labels** (**L**) `ac_a`, `ac_b` and `dc_plus`.
   Tip: **two labels with the same name are connected, even with no wire between them.** The reference sheet
   uses this for `ac_b`, so the drawing stays tidy.
9. **The simulation commands:** press **T** (Add Text), type `.tran 20u 300m` and place it. Do it again with
   `.options gmin=1e-9`.
   - `.tran 20u 300m` means "run a 300 ms movie, with a frame at least every 20 µs".
   - `.options gmin=1e-9` is a helper setting. When diodes snap on and off sharply, ngspice sometimes gives up
     with **"Timestep too small"**. This line puts an extremely weak leak (like a 1000 MΩ resistor) across
     each diode, which keeps the maths steady. It makes no visible difference to the results.
10. Save, then **Inspect → Simulator… → Run Simulation**, and **Probe** `dc_plus` and `ac_a`.

### Experiments (predict first, then simulate)

1. **Double the capacitor** to 9400u. What happens to the ripple? (Use the formula first.)
2. **Halve the load resistor** to 7.5 Ω (about 2 A). Ripple? Average voltage?
3. **Remove the capacitor** (select it, press Delete). What does `dc_plus` look like now, and why?
4. **Remove one diode** (D3 or D4). Now what? (Hint: one half of the wave has no path. This is a half-wave
   rectifier, and the ripple formula's 2×f becomes f.)
5. **See the switch-on surge:** change the text `.tran 20u 300m` to `.tran 20u 300m uic` (double-click the text
   to edit it), and set V1's **phase** to `90` (switch-on at the peak). Run, then **Probe** a pin of R1 to see
   its current. `uic` means "use initial conditions": start with every capacitor empty, as at the moment you
   flip the switch. Without it, ngspice first works out a settled starting state, which hides the surge.

---

## Check yourself

1. A transformer says **24 V AC**. What's the peak? Roughly what DC do you get after a bridge (2 × 1 V) at light load?
2. You need **at most 1 V ripple at 5 A**. How big a capacitor? (f = 50 Hz, bridge.)
3. Why does a 10 A DC supply need a transformer rated well above 10 A × 30 V = 300 VA?
4. A diode's datasheet says 100 V reverse rating. Is it OK in our 30 V AC bridge? Why?
5. In your own words: why must the smoothing capacitor's **voltage rating** be above the *no-load* peak,
   not just the normal 38 V? (Hint: the transformer's no-load voltage is 5 to 10 % higher, and mains can be 10 % high.)

<details>
<summary>Answers (click to open)</summary>

1. 24 × 1.414 = **33.9 V peak**. After the bridge about 33.9 − 2 = **31.9 V** at light load (less under load).
2. C = I ÷ (2 × f × ΔV) = 5 ÷ (100 × 1) = 0.05 F = **50 000 µF** (in practice 2 × 22 000 µF + a bit, or 3 × 22 000 µF).
3. Because the current comes in **spikes**. Heating goes with current², so the RMS current in the winding is
   much higher than the 10 A average (Part F) — about 1.6–1.8× the DC load current by the usual rule of thumb
   (1.9× in our simulation: 17.8 A). Size it by VA = V_RMS × I_RMS = 30 V × 17.8 A ≈ **530 VA**.
4. **Yes.** A diode in a bridge sees at most about the AC peak in reverse (42 V normally, or **51 V** worst
   case with high mains and no load: 30 × 1.1 × 1.1 × 1.414 — about **49 V** at the capacitor after the diode
   drops). 100 V still gives about 2× margin.
5. With no load, nothing drains the capacitor, so it sits at the full peak. 30 V × 1.1 (no-load) × 1.1 (high mains)
   × 1.414 ≈ **51 V**. So a 50 V capacitor could be overstressed. Choose **63 V** capacitors.

</details>

**Next, Lesson 2:** [the linear regulator](02-linear-regulator.md). A transistor as an adjustable valve, a
reference voltage, and why it gets hot, with real heatsink sums.
