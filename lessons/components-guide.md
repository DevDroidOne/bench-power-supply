# Component guide: what each part does

*A one-page reference. Each part gets its full physics and math in the lesson where we first use it.*

The **letter** is what KiCad (and most schematics) call the part: R1, C3, Q2 and so on.

| Part | Letter | What it does, in one line | Water picture | The key equation | Units and typical sizes | Where it's used in our supply | Lesson |
|---|---|---|---|---|---|---|---|
| **Resistor** | R | Limits current and turns the extra energy into heat | A narrow section of pipe | V = I × R, P = I² × R | ohm (Ω). 0.01 Ω to 10 MΩ. Power rating ¼ W to 50 W | Measuring dividers, current shunt, setting op-amp gains | 0, 0b |
| **Potentiometer** | RV | A resistor with a sliding contact, so it's adjustable | A tap you can turn | V_wiper = V × (position) (unloaded) | 1 kΩ to 100 kΩ | The front-panel voltage and current knobs | 3 |
| **Capacitor** | C | Stores energy as charge. Smooths voltage, blocks DC, passes AC | A water tank: the level (voltage) rises as water (charge) flows in | Q = C × V, I = C × (rate of change of V), E = ½CV² | farad (F). 10 pF to 0.1 F. Watch the voltage rating | Smoothing after the rectifier, output capacitor | 1 |
| **Inductor** | L | Stores energy in a magnetic field and resists changes in current | A heavy water wheel: hard to start, hard to stop | V = L × (rate of change of I), E = ½LI² | henry (H). 1 µH to 1 H. Watch the current rating | The buck converter's energy bucket | 4 |
| **Diode** | D | A one-way valve for current. Costs about 0.7 V (1 V at high current) | A flap valve | Heat = V_forward × I | Current rating 1 A to 50 A (typical for this project) | Rectifier, protection against reverse current | 1 |
| **Bridge rectifier** | D (or BR) | Four diodes in one package. Turns AC (both directions) into DC (one direction) | Four valves steering flow one way | Output peak = AC peak − 2 diode drops | 2 A to 35 A, 50 V to 1000 V | Right after the transformer | 1 |
| **Zener diode** | D | Lets current through backwards above a set voltage, so it holds a fixed voltage | A relief valve set to a pressure | V stays ≈ V_zener | 2.4 V to 200 V | A simple voltage reference | 2 |
| **Transformer** | T | Changes AC voltage up or down. Its two coils are electrically separate, so it isolates you from the mains | Two water wheels coupled by a shaft | V_out ÷ V_in = turns_out ÷ turns_in | VA rating (volt-amperes, not watts) | Mains 230 V down to about 30 V AC (if we use one) | 1, 6 |
| **Bipolar transistor (BJT)** | Q | A small current into the base controls a current about 100× bigger through the collector | A small hand on a big valve | I_collector ≈ β × I_base | 0.1 A to 30 A (typical for this project) | The linear regulator's series part (the "pass transistor") | 2 |
| **MOSFET** | Q | A voltage on the gate turns a big current on or off. Almost no control current needed | A valve opened by pressure, not by flow | Heat when fully on = I² × R_on | Switches 1 A to 100 A+ | The buck converter's switch | 4 |
| **Op-amp** | U | Compares two voltages and drives its output until they are equal (when wired with feedback) | A watchman who keeps adjusting a valve until two gauges match | Output adjusts until V+ = V− | Supply 5 V to 36 V (typical for this project) | The CV and CC control loops | 3 |
| **Current shunt** | R | A very small, precise resistor in the output path: its voltage tells you the current | A narrow section whose pressure drop shows the flow | I = V_shunt ÷ R_shunt | 1 mΩ to 0.1 Ω, 1 W to 10 W | Measuring output current for the CC loop and the ammeter | 0b, 3 |
| **Fuse** | F | A thin wire that melts if the current is too high for too long | A weak pipe section that bursts before anything else does | Rated current and speed | 0.5 A to 10 A, fast or slow | Mains input protection | 6 |
| **Heatsink** | HS | Spreads heat into the air. Not electrical, but essential | A radiator | Temperature rise = P × θ (°C/W) | 0.3 °C/W (big, with fan) to 20 °C/W (small) | On the linear regulator's transistors and the buck's MOSFET/diode | 0b, 2 |

**Two families:**

- **Passive parts** (R, C, L, diodes, transformer) just respond to the voltages and currents on them.
- **Active parts** (transistors, op-amps) can *control* a big flow with a small signal. That's what
  makes regulation possible.

**Three ways a part stores or spends energy:**

- A **resistor spends** it as heat, straight away, every second: P = I²R.
- A **capacitor stores** it in an electric field (charge on its plates): E = ½CV². It resists *voltage* changing quickly.
- An **inductor stores** it in a magnetic field (current in its coil): E = ½LI². It resists *current* changing quickly.

Those two "resists changing quickly" facts are the whole secret of smoothing (Lesson 1) and of the buck
converter (Lesson 4).
