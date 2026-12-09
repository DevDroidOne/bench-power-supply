# Lesson 2: The linear regulator, and why it gets so hot

*Bench Power Supply course. Read Lesson 1 first. 30 Nov 2026.*

Lesson 1 left us with roughly **35 V of raw, rippling DC** that can deliver about **10 A**. The bench
supply must give **0 to 30 V, adjustable, steady, at 0 to 10 A**. This lesson covers the simplest possible
way to turn one into the other, and then the arithmetic that proves why that simplest way cannot be the
final answer.

```
  raw DC        +------------------+        output
  (35-40 V) --->|   pass element   |------> 0-30 V, up to 10 A
                |  (a valve that   |
                |   drops volts)   |
                +--------+---------+
                         ^
                         |  "be this voltage"
                +--------+---------+
                | reference + control |
                +------------------+
```

The **pass element** is a valve in series with the load. It swallows whatever voltage is left over.
The **reference** says what the output ought to be. As always: the physics first, then a hand
calculation, then the simulator checks it.

---

## Part A: A regulator is a resistor that keeps changing itself

Suppose we have 35 V and want 12 V at 10 A. The crude way is one resistor in series:

> **R = (V_in − V_out) ÷ I** = (35 − 12) ÷ 10 = **2.3 Ω**, and it burns **P = V × I = 23 × 10 = 230 W**

Try the same resistor at 5 A: the drop is only I × R = 11.5 V, so the output sits at 23.5 V, not 12 V.
**A fixed resistor only gives the right voltage at exactly one current.** That is the whole problem:
the load is allowed to change.

What we need is a resistor whose resistance continually adjusts, so that the drop
is always (V_in − V_out) whatever the current does. There is a three-legged component that does exactly
that: a **transistor**. It behaves like a valve — a small control signal at one leg sets how much current
may pass between the other two.

So a linear regulator is:

1. something that **measures** the output,
2. something that **compares** it with a reference,
3. a transistor that **opens or closes** to correct the difference.

Steps 1 and 2 are Lesson 3. This lesson does them the crude, open-loop way — and then measures how badly
that behaves, which is the motivation for the feedback loop.

---

## Part B: The 400 W problem

Here is the equation that decides this entire project:

> **P_pass element = (V_in − V_out) × I** · **efficiency ≈ V_out ÷ V_in**

The input current of a linear regulator **equals its output current**. There is no transformer trick and
no charge pump: every amp that leaves the output also went in the top. So whatever the load does not
take, the pass element turns into heat. At full size, V_in ≈ 40 V and I = 10 A:

| Output voltage | Delivered to load | Burned in the pass element | Efficiency |
|---|---|---|---|
| 30 V | 300 W | **100 W** | 75 % |
| 24 V | 240 W | **160 W** | 60 % |
| 12 V | 120 W | **280 W** | 30 % |
| 5 V | 50 W | **350 W** | 12.5 % |
| 0 V (short-circuit / current limit) | 0 W | **400 W** | 0 % |

*(Rail reconciliation: the 40 V in this table is a stiff worst-case input chosen for the heat sums.
Lesson 1's loaded rail with the 30 V transformer averages 35.3 V and sags to a 34.6 V trough; a
40 V rail corresponds to the upgraded 32–34 V transformer considered in Lessons 1 and 5. The table
is deliberately pessimistic — design the heatsink for the worst rail you might actually build.)*

![Power at 10 A: what the load gets versus what the pass element burns](img/02a-dissipation.png)

*The red line is heat. At 12 V out you are running a 280 W heater to get 120 W of useful power. A linear
regulator is at its most efficient when it is doing the least work — which is exactly backwards.*

**Read the 0 V row again.** A bench supply spends a lot of its life at low output voltage, because that is
what testing a 3.3 V board looks like. At 0 V the entire 400 W goes into one transistor.

This is not a fault in our design. It is what "linear" means: the unused voltage has to go somewhere, and
the only place is heat. Everything else in this lesson is about surviving that heat; Lesson 4 is about
not making it.

---

## Part C: Where the heat actually goes

Heat leaves the silicon by a chain of three steps, and each step has a **thermal resistance** measured in
**°C/W**: how many degrees hotter the hot side must be than the cold side to push one watt through.

> **T_junction = T_air + P × (θ_jc + θ_cs + θ_sa)**

- **θ_jc** — junction to case. Inside the package. Fixed by the part: **1.52 °C/W** for a 2N3055.
- **θ_cs** — case to heatsink. Fixed by how you bolt it down. This lesson assumes **0.5 °C/W** for the
  2N3055 (a round, conservative assumption: onsemi AN1040 gives ≈0.1 °C/W for a greased TO-3 and
  ≈0.5 dry; a greased TO-220 is ≈1.0, dry ≈1.2 — see "Bolting it down properly" below).
- **θ_sa** — heatsink to air. Fixed by the size of the metal: from **13.6** (a small clip-on) to
  **0.8 °C/W** (a big extruded block).

They add up like resistors in series, because that is exactly what they are: a chain of temperature drops.
With a 30 W transistor on the big heatsink in a 40 °C room:

```
  junction 125 °C  --[1.52 °C/W, 46 K]-->  case 79 °C
                   --[0.50 °C/W, 15 K]-->  heatsink 64 °C
                   --[0.80 °C/W, 24 K]-->  air 40 °C
```

![The thermal path: junction, case, heatsink, air](img/02b-thermal-path.svg)

*Three resistances in series. 30 W through 2.82 °C/W of total resistance is an 85 K rise, which lands the
junction exactly on the 125 °C design limit.*

Turn the equation around and you get the sum every power supply designer does first:

> **P_max = (T_junction − T_air) ÷ (θ_jc + θ_cs + θ_sa)**

With T_air = 40 °C and a 125 °C junction there are 85 K to spend, so the same 2N3055 gives:

| Heatsink | θ_sa | Total θ | Max dissipation |
|---|---|---|---|
| small clip-on | 13.6 °C/W | 15.6 °C/W | **5.4 W** |
| 70 × 38 × 25 mm extruded | 4.0 °C/W | 6.0 °C/W | **14.1 W** |
| 180 × 130 × 48 mm extruded | 0.8 °C/W | 2.8 °C/W | **30.1 W** |

![Heatsink resistance needed for a given dissipation](img/02b-heatsink.png)

*Read it sideways: pick the power you must burn, and the curve tells you the biggest θ_sa you can use.
Below the zero line (now plotted) no passive heatsink exists — that power is simply not dissipatable
by this part at a 125 °C junction. The θ_cs values used in the figure are 0.5 °C/W for the 2N3055
(TO-3, lesson assumption above) and 1.0 °C/W grease for the LM317 TO-220 (onsemi AN1040).*

*(Heatsink attribution: the θ_sa values are typical catalogue values for sinks of those sizes —
13.6 °C/W matches real TO-220 clip-on/extrusion ratings — not guarantees for a specific part.
Natural-convection θ_sa depends on orientation, airflow and power level, and a TO-3 needs its own
mountable sink: the 13.6 row is a θ value you could aim for with a suitably large TO-3 sink, not
that physical TO-220 clip-on bolted to a TO-3.)*

### "115 W" is not a number you can use

The 2N3055 datasheet proudly says **115 W**. Look at the condition: *at a case temperature of 25 °C*.
To hold the case at 25 °C in a 40 °C room you would need a heatsink of (25 − 40) ÷ 115 = **−0.13 °C/W**,
which is colder than the air. It cannot be done passively. The 115 W figure describes the package, not
your build. The datasheet also gives the honest version: **derate 0.657 W/°C** above a 25 °C case, and a
junction limit of **200 °C**.

We design to **125 °C**, not 200 °C, for two reasons: life (a transistor run at its maximum junction
temperature has the shortest possible one — as a rule of thumb, roughly 10 °C lower junction
temperature ≈ double the life), and because every number in the datasheet gets worse when the part
is hot.

### The limit no heatsink can fix: SOA and second breakdown

There is a second power limit that has nothing to do with temperature. **Second breakdown** is a
failure where, at high voltage *and* high current together, the current constricts into a small hot
spot inside the silicon and the device shorts — at a total power well below what the thermal maths
above allows. The datasheet plots this as the **safe operating area (SOA)**: current you may run
falls as collector voltage rises, for pulses of a given length.

For the 2N3055, onsemi specifies a second-breakdown current **I_S/b = 2.87 A at V_CE = 40 V for a
1 s pulse**. Now look at the full-size point from Part B: at 5 V out and 10 A, the pass transistor
sits at V_CE ≈ 35 V carrying 10 A — more than three times that current. **A single 2N3055 cannot do
the full-size, high-V_CE point even with a perfect heatsink**, because the heatsink only fixes the
thermal limit, not the SOA limit. Real designs cope by paralleling several pass devices (sharing
the current) and/or by putting a switching pre-regulator in front so the linear pass element only
ever sees a few volts of V_CE (Lesson 4). Keep this in mind whenever a heatsink sum says "fine".

### Bolting it down properly

The tab is not just metal, it is a wire. On a 2N3055 in a TO-3 can, **the case *is* the collector**
(onsemi datasheet: "PIN 1. BASE 2. EMITTER — CASE: COLLECTOR"). In our circuit the collector sits at
the full input voltage, so a bare transistor bolted to an earthed chassis shorts the supply to earth
through the chassis. You need either:

- a **mica washer** plus a **shoulder washer** on the screw (insulated, about 1.0 °C/W), or
- a **silicone pad** (insulated, 0.5 to 1.5 °C/W depending on thickness), or
- a **floating** heatsink that touches nothing else, which is legal but means the heatsink is live.

**Thermal grease is not optional.** Two metal surfaces that look flat touch at a few percent of their area;
the rest is air, which is a terrible conductor. Grease fills the gaps. Per onsemi AN1040, a TO-3
interface is ≈0.1 °C/W greased versus ≈0.5 dry (five times the resistance, +0.4 °C/W — painful at
high power), while a TO-220 is ≈1.0 greased versus ≈1.2 dry (+20 %). This lesson's 0.5 °C/W for the
2N3055 sits at the dry TO-3 end: round and conservative, as promised above.

### The ripple coming in

Lesson 1 ends with about 1.4 V of ripple at the bottom of the raw rail. The regulator can only hold the
output steady while the input stays above it, so the headroom has to be there at the **trough**, not the
average. That is why we budget 3 V of headroom and why a bigger ripple steals output range.

---

## Part D: A reference voltage, from a diode that is deliberately broken

We need a voltage that does not move. The cheapest one is a **zener diode** run backwards, in breakdown.

**What's inside:** the same PN junction as Lesson 1, but heavily doped so that the "hill" breaks down at a
low, controlled voltage. Past that point the voltage across it stops rising: push more current in and the
voltage creeps up only slightly. The diode becomes a **voltage clamp**. (At 12 V the breakdown is
**avalanche** multiplication; tunnelling dominates only below about 5 V.)

The part we use is a **1N4742A**: 12 V, 1 W, in a DO-41 glass body. Values below are from the
**Diodes Inc. DS18007** datasheet (other vendors' 1N4742A datasheets differ — see the θ_JA note):

| Parameter | Value | What it means |
|---|---|---|
| V_Z at I_ZT | 12 V ±5 % (11.4–12.6 V) | the voltage it holds |
| I_ZT | 21 mA | the current at which that is specified |
| Z_ZT | 9 Ω MAX at 21 mA (worst case; not typical) | how much the voltage moves per amp |
| Z_ZK | 700 Ω at 0.25 mA | near the knee it is much softer |
| P_tot | 1 W at lead temperature 50 °C, derate 6.67 mW/°C | a lead-temperature rating, not "at 25 °C ambient" |
| θ_JA | 175 °C/W (Diodes Inc.) | the glass body cannot get rid of heat; Vishay quotes 110 °C/W for its version, so rises quoted from θ_JA are vendor-dependent (see Part F) |

**The equation that matters.** A zener is not a battery. Its voltage depends on its current, at the rate
of its dynamic resistance:

> **ΔV_Z = ΔI_Z × Z_ZT**  →  the 1N4742A moves at most **9 V per amp**, i.e. **9 mV per mA**

That 9 Ω is the datasheet **maximum** (worst case) slope at 21 mA; typical parts will sag less.
The simulation model in `lesson2.lib` is deliberately built to this worst-case slope, so treat the
sag below as an upper bound. Remember it.

### Sizing the bias resistor

The zener needs a resistor from the raw rail to set its current. It must supply the zener **plus** whatever
the thing it feeds draws:

> **R1 = (V_in − V_Z) ÷ (I_Z + I_load)**

In the demonstration circuit we will simulate, V_in = 20 V, V_Z = 12 V, and the transistor's base will pull
up to about 23 mA at 1 A of output. Bias for 36 mA so there is always spare:

> **Bias warning — sized for a typical part, not a worst-case one.** That 36 mA assumes the
> transistor behaves like the simulated part (BF = 60 in `lesson2.lib`, base current 22.8 mA at
> 1 A). A worst-case real 2N3055 at datasheet-minimum gain (h_FE min 20 at 4 A, 5 at 10 A — Part E)
> would demand far more base current and starve the zener. Re-running the simulation with BF = 20
> shows exactly that: at 1 A the output collapses to **7.55 V** because the base takes
> everything R1 can supply and the zener current falls to ~0. A real full-size design must bias
> for worst-case gain (or use a Darlington/driver, Part E), not for the typical part.

> R1 = (20 − 12) ÷ 0.036 ≈ **220 Ω**,  and it burns (20 − 12)² ÷ 220 = **0.29 W**

**Use a 1 W resistor, not a ¼ W one.** A 0.25 W part carrying 0.29 W runs at 116 % of its rating and will
drift, discolour and eventually fail. This is the sort of mistake that only shows up months later, so it
is worth doing the sum every time.

**And here is why a zener alone is not a power supply.** To deliver 1 A at 12 V, the zener would have to
pass 1 A itself — **12 W in a 1 W part.** It would fail within seconds. A zener can *set* a voltage; it
cannot *supply* one. Something with real current capability has to sit between it and the load.

---

## Part E: The pass transistor as an emitter follower

Take an NPN transistor. The **collector** goes to the raw rail, the **emitter** is the output, and the
**base** is connected to the zener:

```
   vin o------+------------------------+
              |                        |
             R1 220                    |  collector
              |                        |
   vbase o----+--------- base of Q1    |
              |                        |
             D1                    Q1  |  (2N3055)
           (12 V)                      |
              |                        |
              |                     emitter
              |                        |
   gnd o------+------------------------+-----o vout
```

Why this works, in one sentence: **an NPN transistor will not let its emitter sit more than about 0.7 V
below its base.** Push the base up and the emitter follows it up. The emitter *follows* the base — hence
**emitter follower**.

> **V_out ≈ V_Z − V_BE** ≈ 12 − 0.7 = **11.3 V** (simulated: 11.55 V no-load, 11.21 V at 1 A — Part F)

Now the important part. The load current does **not** come from the zener. It comes from the collector,
straight off the raw rail. The base only needs a small "permission" current to let it through:

> **I_base = I_collector ÷ h_FE**

And the zener's job shrinks to supplying that base current, which is why the 12 V reference survives at all.

### The catch: h_FE collapses at high current

(Datasheet h_FE values below are measured at V_CE = 4 V, T_C = 25 °C unless stated.)

| Collector current | h_FE (2N3055 datasheet) | Base current needed |
|---|---|---|
| 4 A | 20 to 70 | 57 to 200 mA |
| 10 A | **5 minimum** | **up to 2 A** |

Read that last row again. At 10 A a worst-case 2N3055 needs **2 A of base current**, which is more than
the zener circuit can possibly give. Even a good one (h_FE ≈ 20) needs 0.5 A. This is why real designs
either use a **Darlington** pair (two transistors, gains multiply) or put a small **driver** transistor in
front of the big one. It is also why the op-amp in Lesson 3 cannot drive the pass transistor directly —
it drives a driver.

### The second catch: V_BE moves

V_BE is not a constant 0.7 V. It rises **0.06 to 0.09 V per decade of current** (that is the diode equation
from Lesson 1, Part C: 2.3 × n × 26 mV per decade, i.e. about **60–90 mV per decade for n ≈ 1–1.5**,
this transistor's assumed range here, with its own emitter resistance adding a little at high
current), and it falls about **2 mV for every °C** of temperature. Both of those land
straight on the output, because the output is defined as V_Z − V_BE. Our simulation will measure exactly
this, and the number is bigger than beginners expect.

---

## Part F: Building it and simulating it

The reference project is `kicad/02a-series-pass`. It is a **scaled-down model** of the full-size supply:
20 V in, 12 V out, 0 to 1 A, instead of 40 V in, 0–30 V out, 10 A. Same physics, same equations, no
400 W in a simulation that cannot show heat anyway. Everything you learn here scales by putting bigger
numbers into the same formulas.

![The series-pass regulator in KiCad](img/02a-sch.png)

*V1 is the raw rail. R1 biases D1, the 12 V zener. Q1 is the pass transistor: collector up to V_in, base
to the zener, emitter out. R2 is a bleeder so the output never floats with no load. I1 is the swept load.*

> **What this simulator does not model — read before trusting any number.**
> The models in `lesson2.lib` simulate *electrical* behaviour only. They include **no junction
> temperature** (nothing heats up, nothing derates — the thermal sums in Part C are hand maths, not
> simulation), **no SOA / second breakdown** (Part C's SOA paragraph cannot be checked here), a
> **zener with no temperature coefficient** (its drift term is missing below), and a **transistor
> with fixed BF = 60** (real gain falls with current and temperature — see the Part D bias warning).
> A simulation that "works" here can still cook or break a real part.

The sheet carries one simulation command: `.dc I1 0 1 0.01` — "sweep the load current from 0 to 1 A in
10 mA steps, and solve the circuit at each step". From the command line:

```bash
python3 tools/runsim.py kicad/02a-series-pass/series-pass.kicad_sch \
  --analysis ".dc I1 0 1 0.01" \
  --vec "v(vout)" "v(vbase)" "@q1[ic]" "@q1[ib]"
```

### What the simulator says

| Load (I1) | V_out | V_base | V_BE | Base current | Zener current | Power in Q1 |
|---|---|---|---|---|---|---|
| none (bleeder only) | 11.554 V | 12.128 V | 0.574 V | 0.44 mA | 35.3 mA | 0.09 W |
| 0.1 A | 11.469 V | 12.105 V | 0.636 V | 2.95 mA | 32.9 mA | 0.93 W |
| 0.5 A | 11.341 V | 12.030 V | 0.689 V | 11.76 mA | 24.5 mA | 4.33 W |
| 1.0 A | 11.207 V | 11.930 V | 0.724 V | 22.80 mA | 13.9 mA | 8.69 W |

(Zener current by Kirchhoff: whatever leaves R1 and does not go into the base must go through the zener:
I_Z = (20 − V_base)/220 − I_base.)

![Output voltage and transistor power versus load current](img/02c-sim-load.png)

*The blue line is the output. It is not flat — it falls 0.35 V as the load goes from nothing to 1 A. The
red line is the heat, and it crosses the 5.4 W (13.6 °C/W heatsink) limit at about 0.6 A.*

### Why the output sags: the 0.35 V, explained

Two separate effects (plus the base current that connects them), and the simulator lets us separate
them exactly: V_out = V_base − V_BE, so ΔV_out = ΔV_base − ΔV_BE.

1. **The zener gets less current.** As the base takes 22.8 mA, the zener's share falls from
   35.3 mA to 13.9 mA, ΔI_Z ≈ 21.5 mA. At the worst-case slope of 9 Ω MAX:
   22 mA × 9 Ω = **0.198 V ≈ 0.20 V** (the measured V_base drop is 0.197 V — remember, 9 Ω is the
   datasheet *maximum*; a typical part sags less).
2. **V_BE grows with current.** From 0.574 V at ~11 mA to 0.724 V at 1 A: **0.150 V**. That is just
   under two decades of current (11 mA → 1 A is a factor of ~90), and 0.150 ÷ 1.95 ≈
   **0.077 V per decade** — inside the 60–90 mV/decade range (n ≈ 1–1.5) from Part E, with the
   transistor's own emitter resistance adding a few tens of millivolts at an amp.
3. **Both add up:** 0.197 + 0.150 = **0.347 V ≈ 0.35 V**, which is exactly what the blue line does.

That is the honest performance of an open-loop regulator: **about 3 % of output voltage lost between
no load and full load** (0.35 V of 11.55 V), before anything has even warmed up — and that is with
the worst-case zener slope, so a typical build sags somewhat less.

### And it drifts as it warms

Sweep temperature instead of current (`.dc temp -20 120 5`, at the schematic's default load
I1 = 1 A) and the output moves:

![Output voltage versus temperature at 1 A](img/02d-temp-drift.png)

*+1.65 mV per °C in the simulation, all of it from V_BE shrinking as the transistor warms — so the
output **rises** (11.17 V at 5 °C → 11.30 V at 85 °C, at I1 = 1 A). Nothing in this circuit is
measuring the output, so nothing corrects it.*

The model's zener has no temperature coefficient of its own, so this shows only the V_BE term. A real
1N4742A drifts **+0.045 to +0.085 %/°C**, which at 12 V is **+5.4 to +10.2 mV/°C** — the **same sign**
as the V_BE effect on V_out (V_BE falls with temperature, so V_out = V_Z − V_BE rises), so the two
**reinforce**. Real net drift is therefore about **+7 to +12 mV/°C**: roughly **0.6–1.0 V over an
80 K swing** (say 5 °C to 85 °C). **For a bench supply that is not good enough.** That gap is what
Lesson 3 closes.

### Two more things this circuit teaches

- **Ripple rejection is accidental — and only while the zener stays well above its knee.**
  R1 and the zener's dynamic resistance form a divider for ripple coming in from the rectifier.
  Datasheet estimate with the worst-case slope: 9 Ω ÷ (220 + 9) Ω ≈ 3.9 %, so 1 V of input ripple
  becomes about **39 mV** at the output. The simulation agrees at no load (sweeping V1 from 18 V
  to 22 V gives **38 mV/V**), and is worse under load (**47 mV/V at I1 = 1 A**), because the zener
  current has fallen to 13.9 mA and its effective slope has risen. Near the knee Z_ZK is 700 Ω at
  0.25 mA, so rejection collapses if I_Z ever falls toward I_ZK — keep I_Z ≫ I_ZK. Decent at audio
  ripple levels, but it comes from the reference's own resistance, not from any control loop, so
  it does not improve with gain.
- **The zener is the hottest small part.** At no load it eats 12.13 V × 35.3 mA = **0.43 W**.
  On Diodes Inc.'s θ_JA = 175 °C/W that is a **75 K rise** over the room; on Vishay's θ_JA =
  110 °C/W it is about **47 K** — the rise is vendor-dependent (Part D). It survives, but it is a
  part designed to be a reference, being asked to do a driver's job.

---

## Part G: The integrated answer, and why it still is not enough

All of the above is inside a three-legged chip: the **LM317**. It contains a 1.25 V reference, an op-amp,
and a pass transistor. The adjust pin draws only microamps, so the top of the R1/R2 divider is held
almost exactly 1.25 V above the output — but note the divider itself carries a real current:
for R1 = 240 Ω that is 1.25 ÷ 240 ≈ **5.2 mA**, flowing in R2 as well.

> **V_out = 1.25 V × (1 + R2 ÷ R1)**

Two resistors set the output. (For 12 V with R1 = 240 Ω, R2 needs 1.25 × (1 + R2/240) = 12, so
R2 = 240 × (12/1.25 − 1) = **2064 Ω ≈ 2.1 kΩ** — use a trimmer and set it with a meter. Strictly the
formula also has an I_adj × R2 term (I_adj ≈ 50 µA typical ⇒ ≈0.1 V here) which this sum omits;
the meter-trim absorbs it.) From the TI datasheet:

| Parameter | LM317 |
|---|---|
| Output current | **1.5 A** max |
| Output voltage | 1.25 to 37 V |
| Input-to-output differential | 3 V minimum, 40 V maximum |
| Reference | 1.25 V |
| Thermal resistance, junction to case (TO-220) | about **5 °C/W** to the case/tab on the classic Vishay/National datasheet — TI's variants differ (see note below) |
| Protection | current limit, thermal shutdown, safe-area limiting |

**It does not solve the heat.** Efficiency is still V_out ÷ V_in. With the figure's interface
assumption θ_cs = 1.0 °C/W (TO-220 grease, onsemi AN1040), an LM317 on a 13.6 °C/W clip-on sink can
burn about 85 ÷ (5.0 + 1.0 + 13.6) = **4.3 W** before it reaches its thermal limit. At 12 V out from a
40 V rail, one amp already means 28 W — over six times over. The datasheet's 1.5 A is a current limit,
not a promise you can use it. The chip adds intelligence and protection, not efficiency.

> **A note on that 5 °C/W — it depends which datasheet and which surface.** The classic
> Vishay/National LM317 datasheet quotes ≈**5.0 °C/W** junction-to-case. TI's current variants
> quote two figures per part: legacy **KCS** θ_JC(bottom) = **0.1 °C/W**, θ_JC(top) = **15.9 °C/W**;
> **KCT** θ_JC(bottom) = **4.2 °C/W**, θ_JC(top) = **51.1 °C/W**. Heat leaves through the tab
> (bottom), so a tab/bottom figure is the one a heatsink sum wants — but the spread matters:
> on the same 13.6 °C/W sink with θ_cs = 1.0, the classic 5.0 gives 85 ÷ 19.6 = **4.3 W**, while
> TI's 15.9 (top) figure gives 85 ÷ 30.5 = **2.8 W**. **Always check which θ a datasheet means**;
> there are now several per package, and they are not interchangeable.

> **TO-220 tab warning (mirrors the TO-3 warning in Part C).** On a standard TO-220 LM317 the
> metal tab is **pin 2 = the OUTPUT**, and it is live at output voltage. Bolt it bare to an earthed
> heatsink and you short the output to earth. Use a mica washer + shoulder washer, a silicone pad,
> or a floating heatsink — exactly as for the 2N3055, whose tab is its collector.

**And it cannot do 10 A.** 1.5 A is the ceiling. So the full-size supply that this course is aiming at
needs all three pieces:

```
   reference (zener, or the LM317's internal 1.25 V)
        |
   error amplifier (op-amp, Lesson 3)  --->  driver  --->  2N3055 (10 A)
```

That is the architecture of essentially every lab supply ever built, including the ones with a
switching pre-regulator in front (Lesson 4 and 5).

---

## Part H: Your turn in KiCad

### Look first

Open `kicad/02a-series-pass/series-pass.kicad_pro` (**File → Open Project…**), open the schematic, then
**Inspect → Simulator… → Run Simulation**. The `.dc I1 0 1 0.01` text on the sheet is already there.
Click **Probe** and click the `vout` wire — you should get the falling blue line. Probe a pin of R2 to see
the load current.

### Then build your own copy in `my-work/regulator`

1. **File → New Project…**, save it as `my-work/regulator`, open the schematic.
2. **Raw rail:** press **A**, search `VDC` (under **Simulation_SPICE**), place it, value `20`.
3. **Bias resistor:** **Device → R**, value `220`. Place it between `vin` and `vbase`.
4. **The zener:** **A**, search `D_Zener` (under **Device**). Rotate it so the **bar (cathode) points up**
   to `vbase`, and its other end goes to ground. Then **E → Edit Simulation Model…**, choose the built-in
   model and set: **Bv** = `11.83`, **Ibv** = `0.021`, **Rs** = `8`, **Is** = `1e-12`, **N** = `1`.
   Why Bv = 11.83 and not 12? In the SPICE diode model, Bv is the *extrapolated intercept* of the
   breakdown curve at zero current, and Rs sets its slope: V_Z ≈ Bv + I_Z × slope ≈
   11.83 + 0.021 × 8 ≈ **12.0 V at the datasheet's 21 mA test current**, with the worst-case 9 Ω
   slope this lesson uses. Set Bv = 12 instead and your reference sits ~0.17 V high. (The same model
   is in `kicad/02a-series-pass/lesson2.lib` if you want to load it instead.)
5. **The pass transistor:** **A**, search `Q_NPN_BCE` (under **Device**) — the B–C–E pin order makes the
   wiring obvious. **E → Edit Simulation Model…** and set **Bf** = `60` (that is h_FE; the real part is
   20–70 at 4 A). Wire the collector to `vin`, the base to `vbase`, the emitter to `vout`.
   **To reproduce this lesson's tables you must copy *all* the DC parameters from `lesson2.lib`'s
   2N3055 model into the built-in model fields** — KiCad's built-in defaults differ — namely:
   **Is** = `2.5e-12`, **Bf** = `60`, **Vaf** = `100`, **Ikf** = `10`, **Ise** = `1e-10`, **Ne** = `1.5`,
   **Br** = `4`, **Var** = `20`, **Rb** = `0.5`, **Rc** = `0.05`, **Re** = `0.02`.
6. **Bleeder:** **Device → R**, value `1k`, from `vout` to ground.
7. **Swept load:** **A**, search `IDC` (under **Simulation_SPICE**), value `1`, from `vout` to ground.
8. **Ground:** the **0** symbol from **Simulation_SPICE** on the bottom line.
9. **Labels:** **L** to place `vin`, `vbase` and `vout` on the wires. Two labels with the same name are
   connected even with no wire between them.
10. **The command:** **T** (Add Text), type `.dc I1 0 1 0.01`, place it. Save, then
    **Inspect → Simulator… → Run Simulation** and **Probe** `vout`.

> **If the transistor model is a library file** rather than built-in: in the Simulation Model dialog set
> the model type to **Library**, point the file at `lesson2.lib`, pick the model name `2N3055`, and set the
> pin mapping **1 = B, 2 = C, 3 = E** (that is the order the netlist needs). The reference project's
> `make.py` writes exactly these fields; open it to see.

### Experiments (predict first, then simulate)

1. **Change R1 from 220 Ω to 100 Ω.** Zener current roughly doubles. Does the output sag less under
   load? Why? (Watch the zener's dissipation — recompute it.)
   > ⚠ **SIMULATION ONLY — do not build this variant.** Re-running it on a copy (R1 = 100 Ω) gives
   > I_Z ≈ **75 mA at no load**, so P_Z ≈ 12.5 V × 75 mA ≈ **0.93 W** — at (in fact over, with any
   > tolerance) the 1N4742A's 1 W rating. At θ_JA = 175 °C/W (Diodes Inc.) that is a **~163 K rise**:
   > a real part would be destroyed within minutes (its junction would pass 200 °C in a warm room).
   > The simulator happily prints the voltage because, per the Part F disclosure box, it models no
   > temperature at all. This is exactly the class of mistake the hand sums exist to catch.
2. **Swap the zener for a 1N4740A** (set Bv = 10). What is the new output voltage?
3. **Delete the transistor** and connect the load straight to the zener node. Sweep to 50 mA. Watch what
   the "12 V" reference does. Then explain why the transistor is not optional.
4. **Set Bf = 5** (the datasheet minimum at 10 A). Sweep to 1 A. How much base current does it demand now,
   and what happens to the zener current at the top of the sweep?
5. **Run `.dc temp 0 100 10`.** Which way does the output go? Predict first: V_BE's temperature
   coefficient is negative (about −2 mV/°C), and V_out = V_Z − V_BE, so the output coefficient is
   *positive* — it rises as everything warms. Does the run match?
6. **Increase V_in from 20 V to 26 V.** The output should barely move. How much does it move, and which
   component is responsible for the small change you *do* see?

---

## Check yourself

1. A supply runs from 35 V and delivers 5 V at 3 A. How much power does the pass element burn, and what
   is the efficiency? Would a 13.6 °C/W clip-on heatsink do the job?
2. A TO-220 regulator has θ_jc = 5 °C/W and sits on a 4 °C/W heatsink with grease (0.5 °C/W). The room is
   40 °C and you will not exceed a 125 °C junction. What is the largest dissipation it can manage?
3. Why can a 1 W zener not be used directly as a 1 A power supply, even at a voltage it is rated for?
4. In the simulation the output fell 0.35 V from no load to 1 A. Name the two effects that make it up, and
   say roughly how much each contributes.
5. The datasheet says 115 W but Part C says 30 W. Which number is wrong, and why?

<details>
<summary>Answers (click to open)</summary>

1. P = (35 − 5) × 3 = **90 W**; efficiency = 5 ÷ 35 = **14 %**. **No.** 90 W through a 15.6 °C/W total
   would be a 1400 K rise. This is not a heatsink problem, it is an architecture problem — which is
   Lesson 4's entire reason for existing.
2. P = 85 ÷ (5 + 0.5 + 4) = 85 ÷ 9.5 ≈ **8.9 W**.
3. Because the zener must pass the **load** current itself. 1 A at 12 V is 12 W in a part rated for 1 W.
   A zener can set a voltage; it cannot supply current. The transistor's job is to take the current from
   the raw rail so the zener only has to supply the base current.
4. (a) The zener's voltage falls because its current falls by about 22 mA at 9 Ω MAX ≈ **0.20 V**
   (measured V_base drop 0.197 V); (b) V_BE grows from 0.574 V to 0.724 V as the current rises
   ≈ **0.15 V**. 0.20 + 0.15 ≈ 0.35 V (measured total droop 0.347 V).
5. **Neither is wrong; the 115 W comes with a condition.** It is specified at a 25 °C *case*. In a 40 °C
   room that needs a heatsink colder than the air. The usable number is (125 − 40) ÷ total thermal
   resistance, which is 30 W even with a large heatsink — and less with a small one.

</details>

**Next, Lesson 3:** the control loop. An op-amp compares the output with a reference and drives the pass
element to make them equal — which fixes the sag, the drift, and gives us constant-voltage *and*
constant-current operation from the same circuit.
