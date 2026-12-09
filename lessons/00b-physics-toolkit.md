# Lesson 0b: The physics toolkit: what's really flowing, and how to calculate it

*Bench Power Supply course. Read after Lesson 0. Companion page: [what each component does](components-guide.md).*

In Lesson 0 we used three rules: **I = V ÷ R**, **P = V × I** and "heat in a series part = voltage
across it × current through it". This lesson shows **where those rules come from**, and adds the few
others you need to work out any resistor circuit by hand. Every later lesson builds on these.

---

## 1. What's really flowing: charge

Everything is made of atoms. Atoms contain **electrons**, which carry a tiny negative electric
**charge**. In a metal like copper, one electron per atom is loose. These "free electrons" can
wander from atom to atom, and that's what makes metals conduct.

- Charge is measured in **coulombs (C)**. One coulomb is the charge of about
  **6.24 × 10¹⁸ electrons** (six billion billion).
- **Current is charge flowing per second.** **1 amp = 1 coulomb per second.**
  So 10 A means about 62 billion billion electrons pass a point every second.

**A surprise worth knowing:** the electrons themselves crawl. In a 1.5 mm² copper wire carrying 10 A
they drift at about **half a millimetre per second**.

> drift speed = I ÷ (n × q × A) = 10 ÷ (8.5×10²⁸ × 1.6×10⁻¹⁹ × 1.5×10⁻⁶) ≈ 0.0005 m/s
>
> n = free electrons per cubic metre of copper, q = charge of one electron, A = the wire's cross-section in m²

Yet a lamp lights the instant you flip the switch. That's because the wire is already **full** of
electrons, like a hose already full of water: push at one end and water comes out the other end straight away.
The *push* travels at a large fraction of the speed of light (roughly 0.6–0.8c in a cable), even though each electron moves slowly.

**Direction:** by an old convention, current is drawn flowing from **+ to −**. Electrons actually move
the other way. It makes no difference to any calculation, so we always use the convention.

---

## 2. Voltage is energy per charge

**1 volt = 1 joule of energy given to each coulomb of charge.** (A joule is a small amount of energy.
Lifting a 100 g apple by 1 metre takes about 1 J.)

A 12 V battery gives every coulomb that passes through it 12 J of energy. On its way around the circuit,
that coulomb hands the 12 J over to the parts it passes through: in Lesson 0, 4 J in R1 and 8 J in R2.

Voltage is always **between two points**, like a height difference. "The voltage at `out`" really means
"between `out` and ground (0 V)".

### Why power = voltage × current

This isn't a separate rule to memorise. It follows from what volts and amps *are*:

> **V × I = (joules per coulomb) × (coulombs per second) = joules per second = watts**

A **watt** is one joule per second. So a part with 4 V across it and 2 A through it receives
4 J × 2 coulombs every second, which is **8 W**.

---

## 3. Resistance: where the energy goes

When the voltage pushes free electrons through a metal, they keep bumping into the vibrating atoms and
hand over some of their energy each time. The atoms vibrate harder, and **that vibration is heat**.
**Resistance** measures how much a material fights the flow.

**Ohm's law.** For metals at a steady temperature, double the push and you double the flow:
current is proportional to voltage. The fixed ratio between them is the resistance:

> **R = V ÷ I** so **I = V ÷ R** so **V = I × R**

Cover the one you want in this triangle to see the formula:

```
      V
    -----
    I × R
```

**1 ohm (Ω)** is the resistance that lets 1 A flow when 1 V pushes. kΩ = 1000 Ω, MΩ = 1 000 000 Ω, mΩ = 0.001 Ω.

### The resistance of a wire

> **R = ρ × L ÷ A**
>
> ρ ("rho") = how resistive the material is (its *resistivity*) · L = length · A = cross-section area

- **Longer** wire → more resistance. There are more atoms to bump into on the way.
- **Thicker** wire → less resistance. There are more "lanes" side by side.
- Copper: ρ = 1.68 × 10⁻⁸ Ω·m. In handy units:

> **Copper wire ≈ 0.0168 Ω per metre for 1 mm², so divide by the area in mm².**

| Wire area | Ω per metre | Volts lost per metre at 10 A | Heat per metre at 10 A |
|---|---|---|---|
| 0.5 mm² (thin test lead) | 0.0336 | 0.34 V | 3.4 W |
| 1.5 mm² (house lighting wire) | 0.0112 | 0.11 V | 1.1 W |
| 2.5 mm² (house plug circuit) | 0.0067 | 0.07 V | 0.7 W |
| 4 mm² | 0.0042 | 0.04 V | 0.4 W |

> **Caution:** this table is about voltage drop and heat, not a current rating. A wire's safe current (its ampacity) also depends on its insulation and on how it's bundled or cooled — check the insulation rating before running 10 A through thin wire.

**Temperature matters too.** Copper's resistance rises about **0.4 % per °C**, so a wire 50 °C hotter has
about 20 % more resistance.

### Resistors as parts

A resistor is a part made on purpose to have a known resistance: carbon film or metal film for small
ones, and wire wound on a ceramic core for power ones. Each has three numbers:

- **Value**, e.g. 10 kΩ. Values come in standard steps. The common **E24** series is
  10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30, 33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91,
  times 1, 10, 100, 1k and so on. So 110 kΩ and 91 kΩ exist, but 100.5 kΩ doesn't.
- **Tolerance**, e.g. ±1 %: how far off the real value may be.
- **Power rating**, e.g. ¼ W, 3 W: how much heat it can get rid of without overheating.

---

## 4. Kirchhoff's two laws: the only other rules you need

1. **Current law (junctions): what flows into a point flows out of it.** Charge doesn't pile up in a wire
   or vanish, just like water at a pipe T-joint.
2. **Voltage law (loops): go around any closed loop adding up rises and drops, and you get zero.**
   It's like walking around a hilly field and arriving back at your car: you've gone up exactly as much as down.

Check it on the Lesson 0 circuit. Going around the loop: +12 V (rise in the source), −4 V (drop in R1),
−8 V (drop in R2). **12 − 4 − 8 = 0** ✓.

**Ohm's law + Kirchhoff's two laws solve any resistor circuit.** That's essentially what the simulator does:
it writes these equations for every junction and solves them all at once.

---

## 5. Series and parallel

**Series** (one after the other, single path):
- The **same current** goes through each.
- The **voltages add up**.
- **R_total = R1 + R2 + R3 …**

**Parallel** (side by side, across the same two points):
- The **same voltage** is across each.
- The **currents add up**.
- **1 ÷ R_total = 1 ÷ R1 + 1 ÷ R2 + …** For just two resistors: **R_total = (R1 × R2) ÷ (R1 + R2)**
  ("product over sum").
- The total is always **smaller than the smallest one**, because each extra resistor is one more path for current.

Examples: 10 kΩ ∥ 10 kΩ = 5 kΩ. 10 kΩ ∥ 1 MΩ = 9.90 kΩ. (∥ means "in parallel with".)

---

## 6. The voltage divider: how the supply measures its own output

The control circuit (op-amps, Lesson 3) works with a few volts, but our output goes up to 30 V. We need
a smaller copy of the output voltage, always exactly in proportion. Two resistors in series do it:

```
 out (0-30 V) o
              |
            [R1 110k]
              |
              o-- sense  (0-2.5 V)
              |
            [R2 10k]
              |
     ground  -+-
```

**Where the formula comes from** (just Ohm's law twice):

1. The same current goes through both: I = V_in ÷ (R1 + R2)
2. The voltage across R2 is that current × R2:

> **V_sense = V_in × R2 ÷ (R1 + R2)**

**Designing it.** We want 30 V → 2.5 V, a ratio of 1/12. So R2 ÷ (R1 + R2) = 1/12, which gives
**R1 = 11 × R2**. Pick R2 = 10 kΩ, so R1 = 110 kΩ (an E24 value ✓).

- Current: 30 V ÷ 120 kΩ = 0.25 mA. Heat in R1: (0.00025)² × 110 000 = 0.007 W. Nothing.
- Why not 11 Ω and 1 Ω? Same ratio, but 30 ÷ 12 = 2.5 A flows, and that's 75 W of heat in total (68.8 W in R1 and 6.3 W in R2)!
- Why not 11 MΩ and 1 MΩ? Then the tiny currents drawn by whatever you connect, and stray leakage,
  would upset it. Somewhere between 1 kΩ and 100 kΩ is the usual sweet spot.

### The catch: loading

The formula assumes **nothing draws current from the middle point**. Anything you connect there sits
**in parallel with R2** and drags the voltage down. The simulation (`kicad/00b-divider`) shows three
identical dividers on 30 V:

| Divider | What's connected to `sense` | By hand | Simulated |
|---|---|---|---|
| a | nothing | 2.500 V | 2.500 V |
| b | a 1 MΩ load (R2 becomes 10k ∥ 1M = 9.90k) | 2.477 V | 2.477 V |
| c | a 10 kΩ load (R2 becomes 10k ∥ 10k = 5k) | 1.304 V | 1.304 V |

> **Rule of thumb:** whatever you connect to a divider should be at least **10×**, better **100×**, the
> bottom resistor. In our 10 kΩ divider on 30 V, a 100 kΩ load drags the output down by about 8.4 %
> (to 2.29 V instead of 2.50 V), and a 1 MΩ load by about 0.9 % (to 2.48 V). Op-amp inputs draw almost
> nothing — but how little depends on the input type: a BJT-input op-amp like the LM741 is about 2 MΩ
> with ~80 nA of bias current, while a CMOS-input op-amp can be GΩs. Even 80 nA through the divider's
> ~9.2 kΩ Thévenin resistance gives only ~0.7 mV of error, which is exactly why we use them.

And because it's just a ratio, the divider is **straight-line**: double the input, double the output.
Here it is swept from 0 to 30 V:

![Divider output against input: three straight lines from the origin; the loaded (10 kΩ) line ends at only 1.304 V at 30 V in](img/00b-divider-sweep.png)

![Divider schematic](img/00b-divider-sch.png)

---

## 7. Power, three ways, and choosing a resistor's wattage

Start from P = V × I and swap in Ohm's law:

> **P = V × I** · **P = I² × R** (when you know the current) · **P = V² ÷ R** (when you know the voltage)

Look at **I²**: **double the current and you get 4× the heat.** That's why 10 A is hard. Everything
carrying the full output current (wires, shunt, switches, connectors) must have a tiny resistance.

**Rule: buy a resistor rated for at least 2× the power you calculate.** It runs cooler and lasts longer.

### Worked example: the current shunt

To measure the output current, we put a tiny resistor (a **shunt**) in the output path and measure
the voltage across it. Then **I = V ÷ R**.

- We want a small, measurable signal, say **0.1 V at 10 A**. So **R = V ÷ I = 0.1 ÷ 10 = 0.01 Ω (10 mΩ)**.
- Heat: **P = I² × R = 10 × 10 × 0.01 = 1 W**. By the 2× rule, buy a 2 W or (common) 3 W shunt.
- Why not 0.1 Ω? You'd lose 1 V of output and make 10 W of heat.
- Why not 0.001 Ω? You'd only get 10 mV at 10 A, which is easily swamped by noise.
  10 mΩ is the usual compromise.

---

## 8. Wires and test leads: the hidden resistors

Lead resistance looks tiny, but at 10 A it isn't. The simulation `kicad/00b-leads` powers a 0.5 Ω load
(10 A at 5 V) from a 5 V supply through 1 m red and black leads:

| Leads | Each lead | Current | Voltage the load actually gets | Heat in each lead |
|---|---|---|---|---|
| 0.5 mm² | 0.0336 Ω | 8.82 A | 4.41 V | 2.61 W |
| 2.5 mm² | 0.0067 Ω | 9.74 A | 4.87 V | 0.64 W |

![Test lead schematic](img/00b-leads-sch.png)

The supply's meter says 5.00 V, but with thin leads the load gets only about 4.4 V, and each thin lead dissipates about 2.6 W per metre — enough to get noticeably warm.
That's why good bench supplies come with thick, short leads. Some even have extra **sense** wires that
measure the voltage right at the load.

---

## 9. Heat becomes temperature: Ohm's law for heat

Heat flows from hot to cold the way current flows from high voltage to low. Every path has a
**thermal resistance**, θ ("theta"), in **°C per watt**:

> **temperature rise = power × θ**

It's Ohm's law again: temperature plays the part of voltage, watts the part of current, and θ the
part of resistance. And just like resistors in series, the θ values along the heat's path **add up**:

```
 silicon chip ──θ_jc──> transistor case ──θ_pad──> heatsink ──θ_sa──> room air
 (the "junction")        (the metal tab)   (insulating pad)   (the fins)
```

Each chip has its own maximum junction temperature (Tj,max) — examples are 125 °C, 150 °C and 175 °C depending on the device — and below about **110 °C** is a common design target for a long life.

**Worked example.** A transistor in a TO-220 package (the common one with a metal tab) makes 2 W of heat, in a 30 °C room.

- **No heatsink:** θJA ≈ 62 °C/W for a TO-220 without a heatsink (an example datasheet figure — θJA depends on the board's copper and on airflow). Rise = 2 × 62 = 124 °C, so the chip is at
  30 + 124 = **154 °C. Too hot, it will fail.**
- **On a small heatsink:** θ_jc 1.5 + pad 0.5 + heatsink 5 = 7 °C/W. Rise = 2 × 7 = 14 °C, so
  **44 °C. Fine.**

**Lesson 0's 400 W case:** allow 110 °C on the chip with 40 °C air inside the box, a 70 °C rise.
That needs θ = 70 ÷ 400 = **0.175 °C/W in total**. Even 8 big transistors sharing the heat
(about 1 °C/W each to the heatsink, so 0.125 °C/W for all 8 together) leave only 0.05 °C/W for the
heatsink itself. That's a massive finned block with a strong fan. **This is the number that rules out a plain linear 300 W supply.**

---

## 10. Try it in KiCad

1. **Divider:** open `kicad/00b-divider/divider.kicad_pro`, then **Inspect → Simulator… → Run**.
   The `.op` command is already on the sheet. Read `V(/sense_a)`, `V(/sense_b)` and `V(/sense_c)` in the
   console and compare with the table in section 6.
2. **Predict, then check:** change the 10 kΩ load on divider c to **100 kΩ** (hover, press **V**).
   Work out `sense_c` by hand first (hint: 10k ∥ 100k = 9.09k), then run it.
3. **A sweep:** in the simulator, **Sim Command… → DC Transfer** tab. Pick source **V1**, start **0**,
   stop **30**, step **0.5**, then OK and **Run**. Click **Probe** and then the `sense_a` wire.
   You get the straight line from section 6.
4. **Leads:** open `kicad/00b-leads/leads.kicad_pro` and run it. Try 4 mm² leads: change **both** leads
   of one of the two circuits to 4 mm² — what's the resistance per metre now? Put that in and see how close to 5 V the load gets.

**Typing values in KiCad:** use letters for the size: `k` = kilo (×1000), `M` = mega (×1 000 000),
`m` = milli (÷1000), `u` = micro (÷1 000 000). **Capital M and small m are a billion apart (10⁹)**, so
check them. (Inside the simulator's own language, SPICE, a plain `M` means *milli* and mega is written
`Meg`. That's a famous trap, but KiCad 7 converts `1M` to `1Meg` for you; we checked it.)

---

## 11. Check yourself

Work these out by hand. The answers are below, but try first.

1. A 12 V car headlamp is rated 55 W. What current does it draw? What's its resistance when it's on?
2. Design a divider that turns 30 V into **3.0 V** with a 10 kΩ bottom resistor. What top resistor
   do you need? Is it an E24 value, and if not, what's the nearest one and what voltage does it give?
3. A 0.05 Ω shunt carries 10 A. What's the voltage across it, the heat, and the power rating you'd buy?
4. Your test leads add up to 0.02 Ω. At 10 A, how many volts do you lose, and how much heat?
5. A transistor makes 10 W of heat. Its total θ (chip to air) is 4 °C/W, in a 25 °C room. How hot is the chip?

<details>
<summary>Answers (click to open)</summary>

1. I = P ÷ V = 55 ÷ 12 = **4.58 A**. R = V ÷ I = 12 ÷ 4.58 = **2.62 Ω**. (Measured cold with a meter
   it reads much lower, because the filament's resistance rises a lot as it heats up.)
2. 3.0 = 30 × 10 ÷ (R1 + 10), so R1 + 10 = 100 and **R1 = 90 kΩ**. Not in E24. The nearest is
   **91 kΩ**: 30 × 10 ÷ 101 = **2.97 V**.
3. V = 10 × 0.05 = **0.5 V**. P = 10² × 0.05 = **5 W**. Buy **10 W** (2× rule).
4. V = 10 × 0.02 = **0.2 V**. P = 10² × 0.02 = **2 W**.
5. Rise = 10 × 4 = 40 °C, so **65 °C**.

</details>

**Next: Lesson 1**, from AC to DC. New physics: how a transformer changes voltage (and what "230 V AC"
really means: the peak is 325 V!), diodes as one-way valves, and capacitors as charge tanks. Then we
calculate ripple, the current spikes in the diodes, and the switch-on surge, and check them in the simulator.
