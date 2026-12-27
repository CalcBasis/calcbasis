"""Catalog presentation of conveyors (IDs Z-1xxx to Z-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

CONVEYING_GROUPS = {
    "bulk-handling-basics": {
        "name": "Bulk flow and conveyor capacity planning",
        "name_zh": "散料流量与输送能力规划",
        "description": (
            "Mass flow, volume flow, load per metre and transit time of bulk material, and the design "
            "flow of a conveyor from the yearly tonnage, and the least power to move and lift it."
        ),
    },
    "belt-conveyor-power": {
        "name": "Belt conveyor capacity, resistance and power",
        "name_zh": "带式输送机输送量、阻力与功率",
        "description": (
            "Cross section and capacity of flat and troughed belts, belt width and speed, the resistances "
            "and the drive force after the method of ISO 5048, and the motor power."
        ),
    },
    "belt-conveyor-tension": {
        "name": "Belt conveyor tensions",
        "name_zh": "带式输送机张力",
        "description": ("Belt tensions at the drive against slip and sag, and the belt strength they ask for."),
    },
    "belt-conveyor-motion": {
        "name": "Belt conveyor starting, stopping and vertical curves",
        "name_zh": "带式输送机起动、停机与竖曲线",
        "description": (
            "Moving masses, starting and coasting times, brakes and holdbacks, grip of the material on "
            "the belt, and the vertical curves and transitions of the belt line."
        ),
    },
    "belt-conveyor-parts": {
        "name": "Belt conveyor parts and transfer points",
        "name_zh": "带式输送机部件与转载点",
        "description": (
            "Discharge from the head pulley, the load on idlers, take-up weight and travel, and the other "
            "parts and transfer points of a belt conveyor."
        ),
    },
    "screw-conveyors": {
        "name": "Screw conveyors",
        "name_zh": "螺旋输送机",
        "description": (
            "Capacity and speed of screw conveyors, the flat blank of a flight, sag of the screw between "
            "its bearings, and thermal growth."
        ),
    },
    "chain-conveyors-elevators": {
        "name": "Flight conveyors, apron conveyors and bucket elevators",
        "name_zh": "刮板、板式输送机与斗式提升机",
        "description": (
            "Capacity and lump size of flight and apron conveyors, chain pull with skirt friction, and "
            "capacity, tension, power, holdback and discharge of bucket elevators."
        ),
    },
    "roller-conveyors": {
        "name": "Roller conveyors",
        "name_zh": "辊子输送机",
        "description": (
            "Roller pitch and load per roller, bending of tube and axle, speed on a gravity slope, "
            "tapered rollers and guard rails in bends, and the drive of powered rollers."
        ),
    },
    "unit-load-flow": {
        "name": "Flow and handling of unit loads",
        "name_zh": "件货流程与分拣",
        "description": (
            "Throughput, spacing and speed of single loads, gaps, merging, sorting, accumulation and "
            "transfer cycles, grip and tipping on a belt, and the force on a stop."
        ),
    },
    "chutes-stockpiles": {
        "name": "Chutes and stockpiles",
        "name_zh": "溜槽与料堆",
        "description": (
            "Slope, section and flow speed of chutes, and volume, mass, footprint and live capacity of stockpiles."
        ),
    },
    "vibrating-conveyors-feeders": {
        "name": "Vibrating conveyors and feeders",
        "name_zh": "振动输送机与给料机",
        "description": (
            "Throw number, conveying speed and capacity of vibrating conveyors, their leaf springs, "
            "unbalance drives and forces on the foundation, and the flow of rotary and belt feeders."
        ),
    },
    "pneumatic-conveying": {
        "name": "Pneumatic conveying",
        "name_zh": "气力输送",
        "description": (
            "Air flow, pipe size, saltation speed, pressure drop, stepped pipes, and blow tanks with their air supply."
        ),
    },
    "modular-belts-chains": {
        "name": "Modular belts and flat top chains",
        "name_zh": "塑料链板带与平顶链",
        "description": (
            "Pull, strength, shaft deflection, thermal growth and sag of modular plastic belts and flat "
            "top chains, also through curves."
        ),
    },
    "conveyor-structures": {
        "name": "Conveyor supports, galleries and safety",
        "name_zh": "输送机机架、栈桥与安全",
        "description": (
            "Stringers, head frames, gallery loads, wind on the belt, and pull cords and stopping distance."
        ),
    },
    "light-belt-conveyors": {
        "name": "Light belts for unit goods and bulk goods",
        "name_zh": "轻型输送带（件货与散料）",
        "description": (
            "Effective pull, belt choice, tensioning, shaft loads and power of thin fabric belts on "
            "slider beds and rollers."
        ),
    },
    "stockyard-machines": {
        "name": "Stackers and reclaimers",
        "name_zh": "堆料机与取料机",
        "description": (
            "Travel speed and layers of a stacker, capacity and digging force of a bucket wheel, and "
            "stability of yard machines."
        ),
    },
}

CONVEYING_SYMBOLS = {
    "e_μφ": r"e^{\mu \varphi}",
}

CONVEYING = {
    "mechanical/Z-1002": {
        "group": "bulk-handling-basics",
        "slug": "z-1002-bulk-material-data",
        "guidance": (
            "Use this at the start, before the belt width is chosen with Z-2001 or Z-2007. Size the belt for "
            "the volume flow at the lower density and the drive for the mass at the upper one. Pass the name "
            "of the material in plain English: when it is not in the table, the reply gives the closest "
            "names. Then ask for a sample and measure it. It is part of the hosted service."
        ),
    },
    "mechanical/Z-2402": {
        "group": "belt-conveyor-tension",
        "slug": "z-2402-belt-multi-slope-tensions",
        "guidance": (
            "Use this for a line with several slopes or loading points, and for conveyors that run downhill. "
            "Put each loading or unloading point at the start of a section. Then check the start and stop "
            "with Z-3204 and the vertical curves with Z-3301 and Z-3303. For a single slope Z-2101 with "
            "Z-3001 is enough. It is part of the hosted service."
        ),
    },
    "mechanical/Z-3204": {
        "group": "belt-conveyor-motion",
        "slug": "z-3204-belt-conveyor-dynamic-tension",
        "guidance": (
            "Use this for conveyors longer than about 1 km, or whenever the ramp is not much longer than the "
            "time of the wave around the belt. Take the tensions of steady running from Z-2402 first. Run "
            "the start, the controlled stop and the power failure, each loaded and empty. If the lowest "
            "tension comes near zero, add a flywheel, a longer ramp or a heavier take-up. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/Z-4012": {
        "group": "belt-conveyor-parts",
        "slug": "z-4012-idler-set-dimensions",
        "guidance": (
            "Use this when a frame is laid out or when a drawing of a maker is checked. Take the belt width "
            "from Z-2007 and the load on the rollers from Z-4001. Then choose the diameter so that the speed "
            "of the roller stays in the range that Z-4008 allows. It is part of the hosted service."
        ),
    },
    "mechanical/Z-6310": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6310-twin-chain-pretension-share",
        "guidance": (
            "Use this for the first setting of the chain of a face conveyor or a long scraper conveyor. Take "
            "the resistances from Z-6301 and the stiffness from the load and stretch in the chain data. "
            "Measure both strands: a pair that differs by 0.1 % can already move a tenth of the load to one "
            "side. Replace strands in pairs. It is part of the hosted service."
        ),
    },
    "mechanical/Z-8106": {
        "group": "pneumatic-conveying",
        "slug": "z-8106-dilute-line-pressure-sections",
        "guidance": (
            "Use this for the final layout of a line and for choosing the blower or vacuum pump. Find the "
            "least air speed with Z-8004 and give it as least_speed. Vary the air flow: too little air "
            "settles, too much raises pressure and wear. For a quick estimate of one short section Z-8102 is "
            "enough. It is part of the hosted service."
        ),
    },
    "mechanical/Z-9011": {
        "group": "stockyard-machines",
        "slug": "z-9011-yard-machine-load-cases",
        "guidance": (
            "Use this after the frame has been analysed for each load alone. Read the stresses at one point "
            "and enter them with their signs, one row per load. Mark wind and earthquake with acts = -1 and "
            "loads that can be missing with 0. Check overturning with Z-9012 and buckling and fatigue on "
            "their own. It is part of the hosted service."
        ),
    },
    "mechanical/Z-1101": {
        "group": "bulk-handling-basics",
        "slug": "z-1101-conveyed-flow-line-load",
        "featured_case": "Z-1101-V1",
        "guidance": (
            "Use this to change between tonnes per hour, cubic metres per hour and kilograms per metre, "
            "or to find how much lies on a conveyor when it stops. What a belt can carry comes from "
            "mechanical/Z-2006."
        ),
        "formulas_latex": [
            r"Q_v = 3600\, A\, V, \quad Q_m = \frac{Q_v\, \rho}{1000}",
            r"m_G = \rho\, A = \frac{Q_m}{3.6\, V}",
            r"t = \frac{L}{V}, \quad M = m_G\, L",
        ],
    },
    "mechanical/Z-1102": {
        "group": "bulk-handling-basics",
        "slug": "z-1102-conveyor-design-capacity",
        "featured_case": "Z-1102-V1",
        "guidance": (
            "Use this first, before the belt width and the speed are chosen. Then find the belt with mechanical/Z-2007."
        ),
        "formulas_latex": [
            r"t_a = n_d\, h_d\, A_v",
            r"Q_a = \frac{M_a}{t_a}, \quad Q_d = k\, Q_a",
            r"u = \frac{1}{k}",
        ],
    },
    "mechanical/Z-1104": {
        "group": "bulk-handling-basics",
        "slug": "z-1104-least-transport-power",
        "featured_case": "Z-1104-V1",
        "guidance": (
            "Use this for a first estimate or to compare kinds of conveyors by their energy per tonne. "
            "The drive force of a belt conveyor comes from mechanical/Z-2101."
        ),
        "formulas_latex": [
            r"P_H = \frac{Q\, g\, H}{3600}, \quad P_F = \frac{f_t\, Q\, g\, L_h}{3600}",
            r"P_t = P_H + P_F, \quad e_t = \frac{P_t}{Q}, \quad e_{tk} = \frac{e_t}{L_h}",
            r"\eta = \frac{P_t}{P_m}",
        ],
    },
    "mechanical/Z-1105": {
        "group": "bulk-handling-basics",
        "slug": "z-1105-conveyor-start-stop-sequence",
        "featured_case": "Z-1105-V1",
        "guidance": (
            "Start from the discharge end and stop from the feed end. For an emergency stop the stopping "
            "times should fall in the direction against the flow: a long uphill belt that feeds a slowly "
            "stopping belt is safe, the reverse blocks the chute."
        ),
        "formulas_latex": [
            r"t_{start} = \sum_i t_{a,i} + (n - 1)\, t_d, \quad t_{clear} = \sum_i \frac{L_i}{v_i}",
            r"m_s = \max_i \frac{Q\, (t_{s,i} - t_{s,i+1})}{7.2}",
            r"t_{max} = t_{s,k+1} + \frac{7.2\, m_r}{Q}",
        ],
    },
    "mechanical/Z-1106": {
        "group": "bulk-handling-basics",
        "slug": "z-1106-conveying-line-availability",
        "featured_case": "Z-1106-V1",
        "guidance": (
            "Use this to compare a spare line, a stronger machine or a surge bin. Ten machines of 98 % in "
            "series run together only 82 % of the time. The gap between the two mean flows is what "
            "buffers can win at most."
        ),
        "formulas_latex": [
            r"P(q) = \prod_i P(k_i\, Q_i \ge q)",
            r"Q_m = \sum_j (q_j - q_{j-1})\, P(q_j)",
            r"Q_b = \min_i (n_i\, A_i\, Q_i)",
        ],
    },
    "mechanical/Z-1107": {
        "group": "bulk-handling-basics",
        "slug": "z-1107-surge-bin-volume",
        "featured_case": "Z-1107-V1",
        "guidance": (
            "Take stops that occur often, not the longest one ever. Give the greatest flows of both "
            "lines: without spare capacity a bin helps only once."
        ),
        "formulas_latex": [
            r"V_1 = \frac{Q_2\, t_1}{\rho}, \quad V_2 = \frac{Q_1\, t_2}{\rho}",
            r"V = \frac{V_1 + V_2}{\varphi}, \quad z = \frac{V_1}{V_1 + V_2}",
            r"t_r = \frac{Q_2\, t_1}{Q_{1max} - Q_2}, \quad t_d = \frac{Q_1\, t_2}{Q_{2max} - Q_1}",
        ],
    },
    "mechanical/Z-2001": {
        "group": "belt-conveyor-power",
        "slug": "z-2001-belt-load-cross-section",
        "featured_case": "Z-2001-V1",
        "guidance": (
            "Use this for the geometry alone. The flow with slope and filling comes from "
            "mechanical/Z-2006, and the smallest belt for a flow from mechanical/Z-2007."
        ),
        "formulas_latex": [
            r"b = 0.9 B - 0.05\,\mathrm{m} \;(B \le 2\,\mathrm{m}), \quad b = B - 0.25\,\mathrm{m} \;(B > 2\,\mathrm{m})",
            r"w = \frac{b - l_3}{2}, \quad S_2 = w \sin\lambda\, (l_3 + w \cos\lambda)",
            r"c = l_3 + 2 w \cos\lambda, \quad S_1 = c^2\, \frac{2\psi - \sin 2\psi}{8 \sin^2 \psi}",
            r"A = S_1 + S_2, \quad h = w \sin\lambda + \frac{c}{2} \tan\frac{\psi}{2}",
        ],
    },
    "mechanical/Z-2006": {
        "group": "belt-conveyor-power",
        "slug": "z-2006-belt-conveyor-capacity",
        "featured_case": "Z-2006-V1",
        "guidance": (
            "Use this to check a known belt. To find the width for a flow use mechanical/Z-2007, for the "
            "speed limit mechanical/Z-2008, and for the drive force mechanical/Z-2101."
        ),
        "formulas_latex": [
            r"C = 3.6\, \rho\, A\, V\, K",
            r"C_p = 0.9\, C, \quad C_p = 0.75\, C \;(B \le 600\,\mathrm{mm})",
            r"m_G = \rho\, A\, K, \quad \varphi = \frac{Q}{C}, \quad V_{min} = V\, \frac{Q}{C_p}",
        ],
    },
    "mechanical/Z-2007": {
        "group": "belt-conveyor-power",
        "slug": "z-2007-belt-width-selection",
        "featured_case": "Z-2007-V1",
        "guidance": (
            "Use this at the start of a design, with a first guess of the speed. Then check the speed "
            "limit with mechanical/Z-2008 and go on to the drive force with mechanical/Z-2101."
        ),
        "formulas_latex": [
            r"C = 3.6\, \rho\, A(B)\, V\, K, \quad C_p = 0.9\, C \;(0.75\, C \text{ for } B \le 600\,\mathrm{mm})",
            r"B_Q = \min\{B : C_p(B) \ge Q\}, \quad B_a = \min\{B : a_{max}(B) \ge a\}",
            r"B = \max(B_Q, B_a)",
        ],
    },
    "mechanical/Z-2008": {
        "group": "belt-conveyor-power",
        "slug": "z-2008-recommended-belt-speed",
        "featured_case": "Z-2008-V1",
        "guidance": (
            "Use this to choose the speed before the width is fixed, or to check an old conveyor that "
            "should run faster. The flow at this speed comes from mechanical/Z-2006."
        ),
        "formulas_latex": [
            r"k_v = k_{lump} + k_{air} + k_{wear}",
            r"V_{max} = f(k_v, B), \quad r = \frac{V}{V_{max}}",
        ],
    },
    "mechanical/Z-2101": {
        "group": "belt-conveyor-power",
        "slug": "z-2101-belt-conveyor-drive-force",
        "featured_case": "Z-2101-V1",
        "guidance": (
            "Use this for a conveyor with one slope and one loading point. The details at the loading "
            "point come from mechanical/Z-2104, at the pulleys from mechanical/Z-2106, and from tilted "
            "idlers, skirts and cleaners from mechanical/Z-2108. Go on with the motor in "
            "mechanical/Z-2201 and the belt tensions in mechanical/Z-3001."
        ),
        "formulas_latex": [
            r"m_G = \frac{Q}{3.6\, V}, \quad \delta = \arcsin \frac{H}{L}",
            r"R = f\, L\, g\, [m_c + m_r + (2 m_B + m_G) \cos\delta], \quad \cos\delta = 1 \;(\delta < 18^\circ)",
            r"R_{SL} = m_G\, H\, g",
            r"T_E = \alpha R + R_{SL} + R_{sp} \;\text{ or }\; R + R_s + R_{SL} + R_{sp}",
            r"P_{DP} = T_E\, V",
        ],
    },
    "mechanical/Z-2104": {
        "group": "belt-conveyor-power",
        "slug": "z-2104-belt-loading-point-resistance",
        "featured_case": "Z-2104-V1",
        "guidance": (
            "Use this for short and fast conveyors, where the loading point needs much of the power, and "
            "add the total to the secondary resistance of mechanical/Z-2101. Skirts beyond this zone are "
            "in mechanical/Z-2108."
        ),
        "formulas_latex": [
            r"Q_v = \frac{Q}{3.6\, \rho}, \quad R_a = Q_v\, \rho\, (V - V_0)",
            r"l_a = \frac{V^2 - V_0^2}{2 g \mu_1}, \quad t_a = \frac{V - V_0}{g \mu_1}",
            r"R_{sks} = \frac{\mu_2\, Q_v^2\, \rho\, g\, l_a}{\left( \frac{V + V_0}{2} \right)^2 b_1^2}",
            r"R_t = R_a + R_{sks}, \quad P = R_t\, V",
        ],
    },
    "mechanical/Z-2106": {
        "group": "belt-conveyor-power",
        "slug": "z-2106-belt-pulley-resistance",
        "featured_case": "Z-2106-V1",
        "guidance": (
            "Use this once for each pulley and add up the resistances for mechanical/Z-2101. The load on "
            "the shaft goes into the shaft with mechanical/M-2006 and the bearing life with "
            "mechanical/M-3101."
        ),
        "formulas_latex": [
            r"T_{av} = \frac{T_1 + T_2}{2}",
            r"R_w = 9 B \left( 140 + 0.01 \frac{T_{av}}{B} \right) \frac{t}{D} \;\text{ (fabric)}",
            r"R_w = 12 B \left( 200 + 0.01 \frac{T_{av}}{B} \right) \frac{t}{D} \;\text{ (steel cord)}",
            r"F_T^2 = T_1^2 + T_2^2 - 2 T_1 T_2 \cos\varphi",
            r"R_v^2 = F_T^2 + (m_t g)^2 - 2 F_T\, m_t g \sin\varepsilon, \quad R_b = 0.005\, \frac{d}{D}\, R_v",
        ],
    },
    "mechanical/Z-2108": {
        "group": "belt-conveyor-power",
        "slug": "z-2108-belt-special-resistances",
        "featured_case": "Z-2108-V1",
        "guidance": (
            "Use this for the special resistance that mechanical/Z-2101 asks for. The skirts in the zone "
            "where the material speeds up are counted in mechanical/Z-2104; do not count them twice."
        ),
        "formulas_latex": [
            r"R_t = C_1\, \mu_0\, L_1\, g\, (m_B + m_G) \cos\delta \sin i, \quad C_1 = 0.4 \;(\lambda \le 30^\circ),\; 0.5 \;(\lambda > 30^\circ)",
            r"R_{tr} = \mu_0\, L_r\, g\, m_B \cos\tau \cos\delta \sin i_r",
            r"R_{sk} = \frac{\mu_2\, Q_v^2\, \rho\, g\, l_{sk}}{V^2 b_1^2}, \quad Q_v = \frac{Q}{3.6\, \rho}",
            r"R_{bc} = A_1\, p\, \mu_3, \quad R_p = n_p\, B\, K_a",
            r"R_{sp} = R_t + R_{tr} + R_{sk} + R_{bc} + R_p",
        ],
    },
    "mechanical/Z-2201": {
        "group": "belt-conveyor-power",
        "slug": "z-2201-belt-conveyor-motor-power",
        "featured_case": "Z-2201-V1",
        "guidance": (
            "Use this after mechanical/Z-2101. Then check the belt tensions with mechanical/Z-3001. The "
            "gearbox is chosen with mechanical/M-4712 and the start with mechanical/M-7303."
        ),
        "formulas_latex": [
            r"T_{Et} = T_E (1 + n_t \beta)",
            r"P_A = (T_{Et} + R_d)\, V",
            r"P_M = \frac{P_A}{\eta_1}, \quad P_M = P_A\, \eta_2 \;(P_A < 0)",
            r"P_N = k\, |P_M|, \quad E_a = \frac{P_M\, t_a}{\eta_m}, \quad e = \frac{P_M}{\eta_m\, Q\, L}",
        ],
    },
    "mechanical/Z-2208": {
        "group": "belt-conveyor-power",
        "slug": "z-2208-variable-belt-speed-energy",
        "featured_case": "Z-2208-V1",
        "guidance": (
            "Only the friction of belt and idlers is saved, never the lift: long level belts that often "
            "run half empty gain most. If empty running makes up many hours, stopping the belt saves more "
            "than slowing it."
        ),
        "formulas_latex": [
            r"v_j = \max\left( v_{min},\ v_N \frac{Q_j}{Q_N} \right)",
            r"P_j(v) = \left[ C f L g \left( m_0 + \frac{Q_j}{3.6\, v} \right) + 1000\, F_S \right] v + \frac{Q_j\, g H}{3.6}",
            r"E_1 = \sum_j \frac{h_j P_j(v_N)}{\eta_1}, \quad E_2 = \sum_j \frac{h_j P_j(v_j)}{\eta_2}",
        ],
    },
    "mechanical/Z-2209": {
        "group": "belt-conveyor-power",
        "slug": "z-2209-belt-friction-from-power",
        "featured_case": "Z-2209-V1",
        "guidance": (
            "Measure once empty and once loaded. The friction of a healthy conveyor stays the same over "
            "the years; a slow rise points to rollers and alignment. Use the value for the next design "
            "instead of a book value."
        ),
        "formulas_latex": [
            r"F_U = \frac{P_e\, \eta}{v}",
            r"f = \frac{F_U - q_G\, H\, g - F_S}{C\, L\, g\, [q_{RO} + q_{RU} + (2\, q_B + q_G) \cos\delta]}",
            r"w_t = \frac{P_e}{Q}, \quad W_a = P_e\, t_a",
        ],
    },
    "mechanical/Z-3001": {
        "group": "belt-conveyor-tension",
        "slug": "z-3001-belt-tension-slip-sag",
        "featured_case": "Z-3001-V1",
        "guidance": (
            "Use this after mechanical/Z-2101. The slack side tension sets the take-up weight, which is "
            "twice this tension for a pulley with a half turn. The load on the pulley shaft comes from "
            "mechanical/Z-2106."
        ),
        "formulas_latex": [
            r"T_2 = \frac{\xi\, T_E}{e^{\mu \varphi} - 1}",
            r"T_1 = T_E + T_2, \quad T_{1s} = \xi\, T_E + T_2",
            r"T_c = \frac{P_c (m_B + m_G) g}{8 S}, \quad T_r = \frac{P_r\, m_B\, g}{8 S}",
            r"r_s = \frac{T_{2u} (e^{\mu \varphi} - 1)}{\xi\, T_E}, \quad k_N = \frac{S_F\, T_1}{B}",
        ],
    },
    "mechanical/Z-3006": {
        "group": "belt-conveyor-tension",
        "slug": "z-3006-two-drive-pulley-tensions",
        "featured_case": "Z-3006-V1",
        "guidance": (
            "Use this when one drive pulley would need too much take-up tension. Real drives come in "
            "steps such as 1:1 or 2:1. Compare the needed tension at that share with the one at the best "
            "share."
        ),
        "formulas_latex": [
            r"T_2 \ge \frac{F_2}{e^{\mu_2 \alpha_2} - 1}",
            r"T_m = T_2 + F_2 \ge \frac{F_1}{e^{\mu_1 \alpha_1} - 1}",
            r"k_{opt} = \frac{e_2 (e_1 - 1)}{e_1 e_2 - 1}, \quad T_{2opt} = \frac{p\, F_U}{e_1 e_2 - 1}, \quad e_i = e^{\mu_i \alpha_i}",
        ],
    },
    "mechanical/Z-3009": {
        "group": "belt-conveyor-tension",
        "slug": "z-3009-two-motor-load-sharing",
        "featured_case": "Z-3009-V1",
        "guidance": (
            "Use this to judge worn lagging on one of two pulleys. Motors with little slip react "
            "strongly: with 1 % slip, 0.5 % of diameter shifts about half the rated load. More slip evens "
            "the loads out."
        ),
        "formulas_latex": [
            r"v_{0i} = \frac{\pi\, D_i\, n_0}{60\, i}",
            r"F_i = \frac{F_{Ni}}{s_i} \left( 1 - \frac{v}{v_{0i}} \right), \quad F_{Ni} = \frac{\eta\, P_i}{v_{0i} (1 - s_i)}",
            r"F_1 + F_2 = F_U",
        ],
    },
    "mechanical/Z-3101": {
        "group": "belt-conveyor-motion",
        "slug": "z-3101-belt-conveyor-moving-mass",
        "featured_case": "Z-3101-V1",
        "guidance": (
            "Use this before the start with mechanical/Z-3102, the run-out with mechanical/Z-3104 and the "
            "brake with mechanical/Z-3106. The masses per metre are the same as in mechanical/Z-2101."
        ),
        "formulas_latex": [
            r"m_b = (m_c + m_r + 2 m_B + m_G) L + m_p",
            r"m_d = J \left( \frac{2\pi n}{60 V} \right)^2",
            r"m_{eq} = m_b + m_d, \quad s_d = \frac{m_d}{m_{eq}}, \quad E_k = \frac{m_{eq} V^2}{2}",
        ],
    },
    "mechanical/Z-3102": {
        "group": "belt-conveyor-motion",
        "slug": "z-3102-belt-conveyor-starting",
        "featured_case": "Z-3102-V1",
        "guidance": (
            "Use this with the masses of mechanical/Z-3101, once loaded and once empty: the empty belt "
            "starts fastest. The starting factor goes into mechanical/Z-3001. Whether the material stays "
            "in place is checked with mechanical/Z-3103."
        ),
        "formulas_latex": [
            r"F_m = \frac{\eta_1\, \rho_1\, P_N}{V}, \quad F_a = F_m - T_E",
            r"a = \frac{F_a}{m_{eq}}, \quad t_m = \frac{V}{a}, \quad s_m = \frac{V\, t_m}{2}",
            r"T_s = T_E + m_b\, a, \quad \xi = \frac{T_s}{T_E}, \quad r_b = \frac{F_m}{k_b\, T_E}",
        ],
    },
    "mechanical/Z-3103": {
        "group": "belt-conveyor-motion",
        "slug": "z-3103-material-slip-on-belt",
        "featured_case": "Z-3103-V1",
        "guidance": (
            "Use this with the acceleration from mechanical/Z-3102 and the deceleration from "
            "mechanical/Z-3104 or mechanical/Z-3106. A downhill belt is critical in braking, an uphill "
            "belt in starting."
        ),
        "formulas_latex": [
            r"a_{max} = g \left( \frac{\mu_1}{S_s} \cos\delta - \sin\delta \right)",
            r"b_{max} = g \left( \frac{\mu_1}{S_s} \cos\delta + \sin\delta \right)",
            r"t_s = \frac{V}{a_{max}}, \quad t_b = \frac{V}{b_{max}}, \quad s_b = \frac{V\, t_b}{2}, \quad \delta_{max} = \arctan \frac{\mu_1}{S_s}",
        ],
    },
    "mechanical/Z-3104": {
        "group": "belt-conveyor-motion",
        "slug": "z-3104-belt-conveyor-coasting",
        "featured_case": "Z-3104-V1",
        "guidance": (
            "Use this when conveyors feed one another: each must stop no later than the one it feeds. The "
            "moving mass comes from mechanical/Z-3101 and the force from mechanical/Z-2101."
        ),
        "formulas_latex": [
            r"b = \frac{T_E}{m_{eq}}, \quad t_d = \frac{V}{b}, \quad s_d = \frac{V\, t_d}{2}",
            r"M_d = m_G\, s_d, \quad V_d = \frac{M_d}{\rho}",
            r"t_{max} = \frac{2 M_f}{m_G V}, \quad F_{ad} = \frac{m_{eq} V}{t_{max}} - T_E",
        ],
    },
    "mechanical/Z-3106": {
        "group": "belt-conveyor-motion",
        "slug": "z-3106-belt-conveyor-brake",
        "featured_case": "Z-3106-V1",
        "guidance": (
            "Use this for downhill belts, which need a brake in any case, and where the run-out of "
            "mechanical/Z-3104 is too long. For downhill belts take the lowest friction in "
            "mechanical/Z-2101. The brake itself is checked with mechanical/M-7206."
        ),
        "formulas_latex": [
            r"F_b = \frac{m_{eq} V}{t_b} - T_E \ge 0",
            r"M_B = S_B\, \eta_1\, \frac{60\, F_b\, V}{2\pi\, n_b}",
            r"b = \frac{V}{t_b}, \quad s_b = \frac{V\, t_b}{2}, \quad W_B = \eta_1\, F_b\, s_b, \quad F_h = \max(0, -T_E)",
        ],
    },
    "mechanical/Z-3107": {
        "group": "belt-conveyor-motion",
        "slug": "z-3107-belt-conveyor-holdback",
        "featured_case": "Z-3107-V1",
        "guidance": (
            "Use this for every conveyor that goes up. The friction force is the drive force of "
            "mechanical/Z-2101 less its slope resistance. On the shaft of the drive pulley the torque is "
            "highest, but a broken gearbox then cannot let the belt go."
        ),
        "formulas_latex": [
            r"R_{SL} = m_G\, g\, H, \quad F_r = R_{SL} - k_f R_f \ge 0",
            r"M_r = \frac{60\, F_r\, V}{2\pi\, n_h}, \quad M_h = S_h \max(M_r, M_k)",
            r"r_r = \frac{R_{SL}}{k_f R_f}",
        ],
    },
    "mechanical/Z-3110": {
        "group": "belt-conveyor-motion",
        "slug": "z-3110-flywheel-coasting-time",
        "featured_case": "Z-3110-V1",
        "guidance": (
            "A flywheel on the fast shaft helps when a belt stops sooner than the one before it, or when "
            "a sudden stop makes the belt go slack. Put it on the motor shaft: the inertia needed falls "
            "with the square of the speed."
        ),
        "formulas_latex": [
            r"t_0 = \frac{m\, v}{F_r}, \quad t_c = \frac{(m + m_f)\, v}{F_r}, \quad s_c = \frac{v\, t_c}{2}",
            r"m_f = \frac{J_f}{1000} \left( \frac{\pi n}{30\, v} \right)^2",
            r"M_f = \frac{8\, J_f}{D_f^2}, \quad t_A = \frac{(m + m_f)\, v}{F_A - F_r}",
        ],
    },
    "mechanical/Z-3111": {
        "group": "belt-conveyor-motion",
        "slug": "z-3111-soft-start-ramp",
        "featured_case": "Z-3111-V1",
        "guidance": (
            "Use this to set a converter or controlled coupling. Smooth ramps have a higher peak than a "
            "straight one of the same time, so they must be longer. A trapezoid with a rounding share of "
            "0.2 is a fair middle."
        ),
        "formulas_latex": [
            r"a_{max} = k_a \frac{V}{T}, \quad s = \frac{V\, T}{2}",
            r"k_a = 1,\ 2,\ \frac{\pi}{2},\ \frac{1}{1 - r}",
            r"j_{max} = \frac{4\, V}{T^2},\ \frac{\pi^2\, V}{2\, T^2},\ \frac{V}{r (1 - r)\, T^2}",
        ],
    },
    "mechanical/Z-3201": {
        "group": "belt-conveyor-motion",
        "slug": "z-3201-belt-stress-wave",
        "featured_case": "Z-3201-V1",
        "guidance": (
            "Use this to see if a long conveyor starts as a rigid body or as a spring. Make the ramp "
            "several times longer than the time once around. The jump in tension shows what a sudden stop "
            "or a slipping brake can do."
        ),
        "formulas_latex": [
            r"c = \sqrt{\frac{E\, B}{q}}, \quad q_o = q_B + q_G + q_{RO}, \quad q_u = q_B + q_{RU}",
            r"t = \frac{L}{c}, \quad t_w = t_o + t_u",
            r"dT = q\, c\, dv",
        ],
    },
    "mechanical/Z-3301": {
        "group": "belt-conveyor-motion",
        "slug": "z-3301-belt-concave-curve-radius",
        "featured_case": "Z-3301-V1",
        "guidance": (
            "Use this where a belt goes from level to uphill. The tension at the curve is the tension at "
            "the tail plus the friction and lift up to the curve; divide it by the belt width. For a "
            "curve the other way use mechanical/Z-3303."
        ),
        "formulas_latex": [
            r"R_l = \frac{1000\, T_c\, B}{(m_B + m_G)\, g \cos\delta_2}",
            r"R_e = \frac{B\, E \sin\lambda}{4.5\, (T_{cl} - 4.5\,\mathrm{kN/m})}",
            r"R_m = \frac{B\, E \sin\lambda}{9\, (T_m - T_c)}",
            r"R_c = \max(R_l, R_e, R_m, 45\,\mathrm{m})",
            r"L_c = R_c\, \Delta\delta, \quad Z = R_c \tan\frac{\Delta\delta}{2}, \quad y_c = R_c \left( \frac{1}{\cos(\Delta\delta/2)} - 1 \right)",
        ],
    },
    "mechanical/Z-3303": {
        "group": "belt-conveyor-motion",
        "slug": "z-3303-belt-convex-curve-radius",
        "featured_case": "Z-3303-V1",
        "guidance": (
            "Use this where a belt goes from uphill to level, usually near the head where the tension is "
            "high. For a curve the other way use mechanical/Z-3301."
        ),
        "formulas_latex": [
            r"R_e = \frac{B\, E \sin\lambda}{4.5\, (T_m - T_c)}",
            r"R_m = \frac{B\, E \sin\lambda}{9\, (T_{cl} - 4.5\,\mathrm{kN/m})}",
            r"R_c = \max(R_e, R_m, 12 B)",
            r"F_k = 2\, T_c\, B \sin\frac{P_k}{2 R}, \quad L_c = R\, \Delta\delta, \quad n_k = \max\left(3, \left\lceil \frac{L_c}{P_k} \right\rceil\right)",
        ],
    },
    "mechanical/Z-3305": {
        "group": "belt-conveyor-motion",
        "slug": "z-3305-belt-trough-transition-length",
        "featured_case": "Z-3305-V1",
        "guidance": (
            "Use this at the head, the tail and wherever the belt goes flat over a pulley. The tension is "
            "high at the head and low at the tail; both can be the worse case. Curves are in "
            "mechanical/Z-3301 and mechanical/Z-3303."
        ),
        "formulas_latex": [
            r"h_t = \frac{B \sin\lambda}{3}, \quad y = h_t \;\text{ or }\; y = \tfrac{2}{3} h_t",
            r"\Delta T = k(r_T)\, T_m, \quad r_T = \frac{T_t}{T_m}",
            r"x = 0.707\, y \sqrt{\frac{E}{\Delta T}}, \quad \Delta T_b = \frac{E\, y^2}{2 x_b^2}",
        ],
    },
    "mechanical/Z-3401": {
        "group": "belt-conveyor-motion",
        "slug": "z-3401-belt-horizontal-curve-radius",
        "featured_case": "Z-3401-V1",
        "guidance": (
            "The empty belt at full starting pull often decides, because its weight is small while the "
            "pull stays high. Bank more for the empty belt and tilt the rolls for the loaded one."
        ),
        "formulas_latex": [
            r"F_T = \frac{1000\, T\, l}{R}, \quad R_{min} = \frac{1000\, T\, l}{F_H}",
            r"b_{i,o} = \frac{B - b_c}{2} \pm e, \quad G = g (m_B + m_M)\, l \cos\alpha",
            r"F_G = \frac{G}{B} \left[ b_i \sin(\lambda + \beta) \cos\lambda + b_c \sin\beta - b_o \sin(\lambda - \beta) \cos\lambda \right]",
            r"F_{i,o} = f_v\, \mu_{i,o}\, G\, \frac{b_{i,o}}{B} \cos(\lambda \pm \beta) \cos\lambda",
            r"F_c = \frac{f_v\, \mu_c\, G}{B} \left[ b_c \cos\beta + b_i \sin(\lambda + \beta) \sin\lambda + b_o \sin(\lambda - \beta) \sin\lambda \right]",
            r"F_H = F_G + F_i + F_c - F_o, \quad F_H(e_s) = F_T",
        ],
    },
    "mechanical/Z-4001": {
        "group": "belt-conveyor-parts",
        "slug": "z-4001-idler-roller-load",
        "featured_case": "Z-4001-V1",
        "guidance": (
            "Use this to choose the roller and its bearings. The bearing life follows with "
            "mechanical/M-3101 from the bearing load and the roller speed. On a convex curve add the load "
            "of mechanical/Z-3303."
        ),
        "formulas_latex": [
            r"F_1 = \left( \tfrac{2}{3} m_G + \tfrac{1}{3} m_B \right) g\, P_c + \frac{F_k}{3} + m_1 g",
            r"K_1 = K_s K_v K_L, \quad F_{eq} = \frac{F_1 K_1}{2}",
            r"F_s = (m_G + m_B)\, g\, P_c + F_k, \quad n_r = \frac{60 V}{\pi D_r}",
        ],
    },
    "mechanical/Z-4008": {
        "group": "belt-conveyor-parts",
        "slug": "z-4008-idler-speed-resonance",
        "featured_case": "Z-4008-V1",
        "guidance": (
            "Use this for return strands of fast belts and for long rollers. The flat belt between two "
            "idlers acts like a string; if its frequency meets the turning speed of the rollers it flaps "
            "and shakes the frame. Uneven idler spacing also helps."
        ),
        "formulas_latex": [
            r"n = \frac{60\, v}{\pi\, D}, \quad f_r = \frac{n}{60}",
            r"n_c = 60\, \frac{\pi}{2\, l^2} \sqrt{\frac{E\, I}{\rho_t\, A}}",
            r"f_b = \frac{c^2 - v^2}{2\, a\, c}, \quad c = \sqrt{\frac{T}{m}}",
        ],
    },
    "mechanical/Z-4010": {
        "group": "belt-conveyor-parts",
        "slug": "z-4010-lump-impact-on-idlers",
        "featured_case": "Z-4010-V1",
        "guidance": (
            "Use this for loading points below crushers, screens and high chutes. The force grows with "
            "the root of the stiffness, so soft discs or a slider bed pay off. A layer of fines below the "
            "lumps helps more than any idler."
        ),
        "formulas_latex": [
            r"v_z = \sqrt{2\, g\, h}, \quad W = m\, g\, h",
            r"F = m\, g \left( 1 + \sqrt{1 + \frac{2\, h\, k}{m\, g}} \right), \quad \delta = \frac{F}{k}",
            r"k_{max} = \frac{F_{lim} (F_{lim} - 2\, m\, g)}{2\, m\, g\, h}",
            r"F_s = Q\, v_z",
        ],
    },
    "mechanical/Z-4103": {
        "group": "belt-conveyor-parts",
        "slug": "z-4103-pulley-face-width-crown",
        "featured_case": "Z-4103-V1",
        "guidance": (
            "Use this to size pulleys and to check the room between belt edge and frame. Leave high "
            "tension pulleys flat and crown at most the tail or the bends with low tension."
        ),
        "formulas_latex": [
            r"L = b + 2\, c",
            r"C = \frac{S}{300} \cdot \frac{L}{2} \;\; (L \le 1150\ \mathrm{mm}), \quad C = \frac{S}{300} \cdot \frac{L}{3} \;\; (L > 1150\ \mathrm{mm})",
            r"D_e = D - 2\, C, \quad \varepsilon = \frac{2\, C}{D_e}",
        ],
    },
    "mechanical/Z-4105": {
        "group": "belt-conveyor-parts",
        "slug": "z-4105-conveyor-pulley-shaft",
        "featured_case": "Z-4105-V1",
        "guidance": (
            "On wide pulleys the slope at the hubs, not the stress, often sets the shaft diameter, "
            "because it bends the end discs once per turn. Bringing the bearings closer to the hubs "
            "lowers stress and slope at once."
        ),
        "formulas_latex": [
            r"a = \frac{L - c}{2}, \quad M = \frac{F a}{2000}, \quad \sigma_b = \frac{32\, M}{\pi d^3}, \quad \tau = \frac{16\, T}{\pi d^3}",
            r"\sigma_v = \sqrt{\sigma_b^2 + 3\, \tau^2}",
            r"\theta = \frac{M c}{2\, E I}, \quad I = \frac{\pi d^4}{64}",
            r"\theta_L = \theta + \frac{F a^2}{4\, E I_L}",
            r"y_h = \theta\, a + \frac{F a^3}{6\, E I_L}, \quad y_m = y_h + \frac{\theta\, c}{4}",
        ],
    },
    "mechanical/Z-4107": {
        "group": "belt-conveyor-parts",
        "slug": "z-4107-pulley-end-disc-bending",
        "featured_case": "Z-4107-V1",
        "guidance": (
            "Discs fail by fatigue, because the bending turns once per turn of the pulley. A thicker "
            "shaft relieves the disc; a thicker disc draws more moment to itself and gains less than "
            "expected."
        ),
        "formulas_latex": [
            r"M_0 = \frac{F a}{2}, \quad \theta = \frac{M_0}{c_d + \dfrac{2 E I}{b}}, \quad \theta_0 = \frac{M_0 b}{2 E I}, \quad I = \frac{\pi d^4}{64}",
            r"c_d = \frac{4 \pi K}{\ln\frac{1}{\kappa} - \frac{1 - \kappa^2}{1 + \kappa^2}}, \quad K = \frac{E t^3}{12 (1 - \nu^2)}, \quad \kappa = \frac{D_h}{D_i}",
            r"M_d = c_d\, \theta, \quad M_i = M_0 - M_d, \quad k_d = \frac{M_d}{M_0}",
            r"\sigma_d = \frac{6\, M_d (1 - \kappa^2)}{\pi D_h t^2 (1 + \kappa^2)}, \quad \sigma_r = \kappa\, \sigma_d",
            r"\theta_B = \theta + \frac{F a^2}{4 E I}, \quad \tau_d = \frac{2\, T}{\pi D_h^2 t}, \quad u = \frac{2\, \sigma_d}{\sigma_R}",
        ],
    },
    "mechanical/Z-4111": {
        "group": "belt-conveyor-parts",
        "slug": "z-4111-pulley-pressure-lagging-shear",
        "featured_case": "Z-4111-V1",
        "guidance": (
            "Use this to compare pulley diameters and lagging. The rest arc is the reserve against slip: "
            "a drive with none slips when it gets wet. Lagging wears where the belt creeps, that is on "
            "the side where the belt leaves on a drive pulley."
        ),
        "formulas_latex": [
            r"p = \frac{2\, T}{D\, B}",
            r"\tau_m = \frac{2\, (T_1 - T_2)}{D\, B\, \alpha}",
            r"\alpha_s = \frac{1}{\mu} \ln \frac{T_1}{T_2}, \quad \tau_{max} = \mu\, p_1",
            r"u_l = \frac{\tau_{max}\, t_l}{G_l}",
        ],
    },
    "mechanical/Z-4203": {
        "group": "belt-conveyor-parts",
        "slug": "z-4203-belt-splice-strength",
        "featured_case": "Z-4203-V1",
        "guidance": (
            "Use this to order belt with enough spare length and to see how the splice governs the belt "
            "choice. Fewer plies lose more: a two ply belt keeps half its strength in a stepped splice."
        ),
        "formulas_latex": [
            r"L_v = (n - 1)\, l_s, \quad L_s = L_v + B \tan\beta",
            r"k_u = \frac{n - 1}{n}, \quad F_s = k_u\, S_T\, B",
            r"S = \frac{F_s}{T}, \quad \tau = \frac{T}{n\, B\, l_s}",
        ],
    },
    "mechanical/Z-4207": {
        "group": "belt-conveyor-parts",
        "slug": "z-4207-conveyor-belt-mass-thickness",
        "featured_case": "Z-4207-V1",
        "guidance": (
            "Use this when only the build of a belt is known. The mass per metre goes into resistance, "
            "sag and starting. Worn covers make a belt lighter, but design with the new one."
        ),
        "formulas_latex": [
            r"m_a = m_k + \frac{\rho_c (t_1 + t_2)}{1000}",
            r"q_B = \frac{m_a B}{1000}, \quad t = t_k + t_1 + t_2",
        ],
    },
    "mechanical/Z-4209": {
        "group": "belt-conveyor-parts",
        "slug": "z-4209-belt-roll-diameter-length",
        "featured_case": "Z-4209-V1",
        "guidance": (
            "Use this to check transport and lifting, and to find how much belt is left on a roll in "
            "store. It holds for any flat material on a core."
        ),
        "formulas_latex": [
            r"D = \sqrt{d^2 + \frac{4\, t\, L}{\pi}}",
            r"L = \frac{\pi\, (D^2 - d^2)}{4\, t}",
            r"N = \frac{D - d}{2\, t}",
        ],
    },
    "mechanical/Z-4210": {
        "group": "belt-conveyor-parts",
        "slug": "z-4210-conveyor-belt-length",
        "featured_case": "Z-4210-V1",
        "guidance": (
            "Use this to order a belt. Take the position of the take-up in which the new belt is spliced: "
            "near its upper end, so that the travel is left for stretch."
        ),
        "formulas_latex": [
            r"\sin\beta = \frac{D_1 - D_2}{2\, C}",
            r"L = 2\, C \cos\beta + D_1 \left( \frac{\pi}{2} + \beta \right) + D_2 \left( \frac{\pi}{2} - \beta \right) + L_t",
            r"L_t = 2\, h + \left( \frac{\pi}{2} - 1 \right) (D_b + D_t)",
            r"L_o = L + n_s\, L_v + L_e",
        ],
    },
    "mechanical/Z-4211": {
        "group": "belt-conveyor-parts",
        "slug": "z-4211-belt-cover-wear-life",
        "featured_case": "Z-4211-V1",
        "guidance": (
            "Measure across the width with an ultrasonic gauge and use the lowest reading. Order the new "
            "belt when the years left come near the delivery time."
        ),
        "formulas_latex": [
            r"w = 10^6\, \frac{t_0 - t_1}{M_1}",
            r"M_r = 10^6\, \frac{t_1 - t_{min}}{w}, \quad a_r = \frac{M_r}{M_a}, \quad M_g = 10^6\, \frac{t_0 - t_{min}}{w}",
            r"n_B = \frac{3600\, M_1 v}{Q\, L_B}, \quad w_n = 1000\, \frac{t_0 - t_1}{n_B}",
            r"M_2 = M_g\, k_q\, \frac{L_2}{L_B}",
        ],
    },
    "mechanical/Z-4301": {
        "group": "belt-conveyor-parts",
        "slug": "z-4301-belt-take-up-weight",
        "featured_case": "Z-4301-V1",
        "guidance": (
            "Use this with the slack side tension of mechanical/Z-3001 if the take-up sits right behind "
            "the drive. Elsewhere on the return run add or take off the friction and lift of the belt in "
            "between."
        ),
        "formulas_latex": [
            r"F_u = 2\, T_u",
            r"S_r = \frac{F_u - m_w g + F_f}{i_r}, \quad m_{cw} = \frac{S_r}{g}",
            r"\Delta L = \varepsilon_B L_B, \quad L_r = 0.3\,\mathrm{m} + 0.005\, L_B",
            r"s_u = \frac{\Delta L + L_r + L_s}{2}",
        ],
    },
    "mechanical/Z-4303": {
        "group": "belt-conveyor-parts",
        "slug": "z-4303-screw-take-up-force",
        "featured_case": "Z-4303-V1",
        "guidance": (
            "Arrange the screws so that they are pulled, not pushed. Set the belt pull for the most "
            "tensioned state, which is a start with a cold, freshly tensioned belt."
        ),
        "formulas_latex": [
            r"F_1 = \frac{F_T + F_g}{z}",
            r"T_a = T_g + F_1 \frac{\mu_c d_c}{2}, \quad T_g = F_1 \frac{d_2}{2} \tan(\varphi + \rho)",
            r" \tan\varphi = \frac{P}{\pi d_2}, \quad \tan\rho = \frac{\mu}{\cos\beta}",
            r"\sigma_v = \sqrt{\sigma^2 + 3\, \tau^2}, \quad \sigma = \frac{4\, F_1}{\pi d_3^2}, \quad \tau = \frac{16\, T_g}{\pi d_3^3}",
            r"F_k = \frac{\pi^3 E d_3^4}{64\, l_k^2}\ \text{or}\ A R_e \left( 1 - \frac{\lambda^2}{2\, \lambda_g^2} \right)",
        ],
    },
    "mechanical/Z-4304": {
        "group": "belt-conveyor-parts",
        "slug": "z-4304-winch-take-up-rope",
        "featured_case": "Z-4304-V1",
        "guidance": (
            "Friction makes the belt tension differ between tensioning and paying out, so a load cell in "
            "the rope near the winch reads too high or too low. Put it at the fixed end or between "
            "carriage and rope."
        ),
        "formulas_latex": [
            r"S_0 = \frac{F_T}{i}, \quad S_z = \frac{F_T + F_g}{i\, \eta_f}",
            r"\eta_f = \eta_s^{n_s} \frac{1 - \eta_s^i}{i\, (1 - \eta_s)}",
            r"S_n = (F_T - F_g)\, \eta_s^{n_s + i - 1}\, \frac{1 - \eta_s}{1 - \eta_s^i}",
            r"T_D = \frac{S_z D}{2000}, \quad P = \frac{S_z\, i\, v_c}{60\, \eta_w}",
        ],
    },
    "mechanical/Z-4401": {
        "group": "belt-conveyor-parts",
        "slug": "z-4401-belt-discharge-trajectory",
        "featured_case": "Z-4401-V1",
        "guidance": (
            "Use this to place the hood and the chute, or to find how hard the material hits a plate. The "
            "depth of the load comes from mechanical/Z-2001."
        ),
        "formulas_latex": [
            r"r = \frac{D}{2} + t, \quad K_c = \frac{V^2}{g\, r}",
            r"\theta = \arccos K_c \;(K_c < \cos\delta), \quad \theta = -\delta \;(K_c \ge \cos\delta)",
            r"x = r \sin\theta + V \cos\theta\, t_f, \quad r \cos\theta + h = V \sin\theta\, t_f + \frac{g\, t_f^2}{2}",
            r"V_h^2 = V^2 + 2 g (r \cos\theta + h), \quad \cos\gamma = \frac{V \cos\theta}{V_h}",
            r"r_u = r + H_1, \quad V_u = V\, \frac{r_u}{r}",
        ],
    },
    "mechanical/Z-4403": {
        "group": "belt-conveyor-parts",
        "slug": "z-4403-impact-plate-rebound-landing",
        "featured_case": "Z-4403-V1",
        "guidance": (
            "Set the plate so that the stream hits it in its upper half at full and at low speed, and so "
            "that the landing lies in the middle of the next belt. For cross belts take the landing "
            "distance across the belt."
        ),
        "formulas_latex": [
            r"\cos\varphi_1 = \min\left( 1, \frac{v^2}{g R} \right), \quad x_2 = d_1 - R \sin\varphi_1, \quad t_2 = \frac{x_2}{v \cos\varphi_1}",
            r"y_2 = v \sin\varphi_1\, t_2 + \frac{g\, t_2^2}{2}, \quad h_2 = H - R (1 - \cos\varphi_1) - y_2",
            r"v_2 = \sqrt{v_x^2 + v_y^2}, \quad \tan\varphi_2 = \frac{v_x}{v_y}, \quad v_r = \sqrt{(\varepsilon v_x)^2 + v_y^2}",
            r"v_{3y} = \sqrt{v_y^2 + 2 g h_2}, \quad x_3 = \varepsilon v_x \frac{v_{3y} - v_y}{g}",
            r"F_P = \frac{Q}{3.6} (1 + \varepsilon) v_x, \quad P_n = \frac{Q}{3600}\, v_n (v_n + \varepsilon v_x)",
        ],
    },
    "mechanical/Z-4404": {
        "group": "chutes-stockpiles",
        "slug": "z-4404-chute-flow-speed",
        "featured_case": "Z-4404-V1",
        "guidance": (
            "Use this for straight open chutes below belts, feeders and screens. Compare the speed at the "
            "end with the speed of the next belt. If the material slows down, take a steeper slope or a "
            "smoother lining."
        ),
        "formulas_latex": [
            r"h = \frac{Q}{\rho\, b\, v}",
            r"v\, \frac{dv}{ds} = g \left( \sin\theta - \mu \cos\theta \left( 1 + \frac{K h}{b} \right) \right)",
            r"M = Q\, t, \quad P_f = Q \left( g L \sin\theta - \frac{v_e^2 - v_0^2}{2} \right)",
        ],
    },
    "mechanical/Z-4405": {
        "group": "chutes-stockpiles",
        "slug": "z-4405-curved-chute-stream-speed",
        "featured_case": "Z-4405-V1",
        "guidance": (
            "End the chute where the level part of the speed meets the belt speed and the vertical part "
            "is still small. If the stream slows on the last degrees, cut the chute off earlier."
        ),
        "formulas_latex": [
            r"\frac{dv}{d\theta} = \frac{R}{v} \left[ g \cos\theta - \mu_E \left( g \sin\theta + \frac{v^2}{R} \right) \right] - \beta_v R",
            r"\mu_E = \mu \left[ 1 + k_{E0} \frac{H}{B} (1 + C v^2) \right], \quad v H = v_0 H_0",
            r"v_s^2 = K(\theta_e) + e^{-2 \mu (\theta_e - \theta_0)} \left( v_0^2 - K(\theta_0) \right)",
            r"K(\theta) = \frac{2 g R \left[ (1 - 2\mu^2) \sin\theta + 3 \mu \cos\theta \right]}{1 + 4 \mu^2}",
            r"p_e = \frac{\rho\, H_e}{1000} \left( g \sin\theta_e + \frac{v_e^2}{R} \right)",
        ],
    },
    "mechanical/Z-4406": {
        "group": "chutes-stockpiles",
        "slug": "z-4406-chute-valley-angle",
        "featured_case": "Z-4406-V1",
        "guidance": (
            "Use this for chutes, square hoppers and boots. The corner is always flatter than the walls: "
            "two walls of 60 deg meet in a line of 50.8 deg. Round or fill the corner if it is too flat."
        ),
        "formulas_latex": [
            r"\alpha_{min} = \varphi_w + \Delta\varphi",
            r"\cot^2 \beta = \cot^2 \alpha_1 + \cot^2 \alpha_2",
            r"\tan \alpha_e = \sqrt{2}\, \tan \alpha_{min}",
            r"\delta = 180^\circ - \arccos(\cos\alpha_1 \cos\alpha_2)",
        ],
    },
    "mechanical/Z-4408": {
        "group": "chutes-stockpiles",
        "slug": "z-4408-chute-section-blocking",
        "featured_case": "Z-4408-V1",
        "guidance": (
            "Use this for transfer chutes and down pipes. The slowest place decides, mostly just below "
            "the impact. Bends, flaps and samplers need their own check."
        ),
        "formulas_latex": [
            r"A_s = \frac{Q}{\rho\, v}, \quad \varphi = \frac{A_s}{b\, d}",
            r"A_n = \frac{A_s}{\varphi_a}, \quad d_n = \frac{A_n}{b}",
            r"Q_b = \frac{Q}{\varphi}, \quad b_{min} = k\, a",
        ],
    },
    "mechanical/Z-4411": {
        "group": "chutes-stockpiles",
        "slug": "z-4411-spiral-chute-load-speed",
        "featured_case": "Z-4411-V1",
        "guidance": (
            "On a spiral the guard friction limits the speed by itself, unlike on a straight chute. "
            "Choose the slope so that the roughest load still slides and the smoothest one stays below "
            "the speed that the exit can take."
        ),
        "formulas_latex": [
            r"v_f = \sqrt{\frac{g R (\sin\alpha - \mu \cos\alpha)}{\mu_g \cos^2\alpha}}",
            r"v_1^2 = v_f^2 + (v_0^2 - v_f^2)\, e^{-2 \mu_g \cos^2\alpha\, s / R}, \quad s = \frac{H}{\sin\alpha}",
            r"n = \frac{H}{2 \pi R \tan\alpha}, \quad k_g = \frac{v_1^2 \cos^2\alpha}{g R}",
            r"v_K = \sqrt{\frac{g R\, b}{2\, h_S \cos\alpha}}",
        ],
    },
    "mechanical/Z-4505": {
        "group": "belt-conveyor-parts",
        "slug": "z-4505-tramp-metal-detector-distance",
        "featured_case": "Z-4505-V1",
        "guidance": (
            "Belts that must be stopped need long distances. A gate at the head pulley needs far less, "
            "but loses material. Test the chain with a marked piece of metal at full flow."
        ),
        "formulas_latex": [
            r"L_{min} = v \left( t_1 + t_2 + \frac{t_3}{2} \right) + e",
            r"L_{min} = v\, (t_1 + t_2 + t_3) + e",
            r"t_o = \frac{2\, e}{v}, \quad m_1 = \frac{Q\, (t_o + t_3)}{3.6}",
        ],
    },
    "mechanical/Z-4506": {
        "group": "belt-conveyor-parts",
        "slug": "z-4506-belt-scale-weigh-span",
        "featured_case": "Z-4506-V1",
        "guidance": (
            "Place the scale where the tension is low and even, near the tail and away from the loading "
            "point. More weighed idlers help twice: more load, and the same force from the tension."
        ),
        "formulas_latex": [
            r"q_G = \frac{Q}{3.6\, v}, \quad L_w = \frac{n\, a}{1000}, \quad F_m = q_G\, L_w\, g \cos\delta",
            r"F_e = \frac{2000\, T\, d_h}{a}, \quad e_h = 100\, \frac{F_e}{F_m}",
            r"e_s = 100 \left( \frac{\cos(\delta - e_\delta)}{\cos\delta} - 1 \right), \quad e_g = \sqrt{e_h^2 + e_v^2 + e_s^2}",
            r"M_t = \frac{d_t}{e_{zul}}, \quad t_t = \max\left( \frac{60\, M_t}{Q},\ \frac{L_B}{60\, v} \right)",
        ],
    },
    "mechanical/Z-5002": {
        "group": "belt-conveyor-parts",
        "slug": "z-5002-pipe-conveyor-capacity",
        "featured_case": "Z-5002-V1",
        "guidance": (
            "Use this for a first size of an enclosed belt. Too much filling presses the lap open. "
            "Compare the width with a normal trough conveyor of the same flow: the tube needs a much "
            "wider belt."
        ),
        "formulas_latex": [
            r"A = \varphi \frac{\pi d^2}{4}, \quad Q = 3.6\, A\, v\, \rho",
            r"B = \pi (d + t) + l_o",
            r"\varphi = \frac{\theta - \sin\theta}{2 \pi}, \quad h = \frac{d}{2} \left( 1 - \cos \frac{\theta}{2} \right)",
        ],
    },
    "mechanical/Z-5006": {
        "group": "belt-conveyor-parts",
        "slug": "z-5006-cleated-sidewall-belt-capacity",
        "featured_case": "Z-5006-V1",
        "guidance": (
            "Use this to compare cleat height and spacing for steep lifts. At steep slopes the material "
            "lies only near the cleat, so closer cleats carry more. Take the surcharge angle of the "
            "moving material, which is below the angle of repose."
        ),
        "formulas_latex": [
            r"\varepsilon = \delta - \beta",
            r"V_p = \frac{b_u\, h_c^2}{2 \tan\varepsilon} \quad (h_c / \tan\varepsilon \le a_c)",
            r"V_p = b_u\, a_c \left( h_c - \frac{a_c \tan\varepsilon}{2} \right)",
            r"Q = 3.6\, \varphi\, V_p\, \rho\, \frac{v}{a_c}",
        ],
    },
    "mechanical/Z-5012": {
        "group": "light-belt-conveyors",
        "slug": "z-5012-steel-band-conveyor-drum",
        "featured_case": "Z-5012-V1",
        "guidance": (
            "Bending stress usually rules, and it falls with thinner belts, not with stronger pulls. A "
            "common rule of thumb of a drum 1000 times as thick as the belt gives about 220 MPa with "
            "steel."
        ),
        "formulas_latex": [
            r"\sigma_b = \frac{E\, t}{(1 - \nu^2)(D + t)}, \quad \sigma_z = \frac{1000\, F}{b\, t}",
            r"D_{min} = \frac{E\, t}{(1 - \nu^2)(\sigma_{zul} - \sigma_z)} - t",
            r"X = 1000\, \alpha_T\, \vartheta_r\, L_c, \quad F_W = 2\, F",
        ],
    },
    "mechanical/Z-5101": {
        "group": "light-belt-conveyors",
        "slug": "z-5101-light-belt-effective-pull",
        "featured_case": "Z-5101-V1",
        "guidance": (
            "Use this for thin fabric belts in logistics, food and packaging. For rubber belts on idlers "
            "use the ISO 5048 method instead. If the belt is too weak, look first at the friction of the "
            "bed: a low friction fabric often halves the pull."
        ),
        "formulas_latex": [
            r"F_U = \mu_R\, g\, (m + m_B + m_R) + g\, m \sin\alpha",
            r"F_U = \mu_T\, g \left( m + \frac{m_B}{2} \right) + \mu_R\, g \left( \frac{m_B}{2} + m_R \right) + \mu_{ST}\, g\, m + g\, m \sin\alpha",
            r"F_U = \mu_T\, g\, (m + m_B)",
            r"F_1 = C_1\, F_U, \quad \frac{F_1}{b_0} \le C_2 = \varepsilon_{max}\, k_1",
            r"d_A = \frac{180\, F_U\, C_3}{b_0\, \beta}, \quad P_A = \frac{F_U\, v}{1000}, \quad P_M = \frac{P_A}{\eta}",
        ],
    },
    "mechanical/Z-5105": {
        "group": "light-belt-conveyors",
        "slug": "z-5105-belt-elongation-take-up",
        "featured_case": "Z-5105-V1",
        "guidance": (
            "Mark two lines one metre apart on the slack belt and tension it until they have moved by "
            "this percentage. A drive at the tail needs much more tension than one at the head."
        ),
        "formulas_latex": [
            r"\varepsilon = \frac{F_U (C_1 - K)}{k_1\, b_0}, \quad K = 0.75,\ 0.62,\ 0.25",
            r"X = \frac{(2\, Tol + \varepsilon)\, L_g}{200} + Z",
            r"F = \varepsilon\, k_1\, b_0, \quad F_2 = F_U (C_1 - 1)",
            r"F_R = 2\, F_2 \cos \frac{\gamma}{2} - F_{TR}",
        ],
    },
    "mechanical/Z-5106": {
        "group": "light-belt-conveyors",
        "slug": "z-5106-light-belt-shaft-load",
        "featured_case": "Z-5106-V1",
        "guidance": (
            "Size bearings with the running load and check shafts and frame with the load just after "
            "tensioning, which is often the greatest. Use the result as even load on the drum in the "
            "bending check."
        ),
        "formulas_latex": [
            r"F_1 = C_1\, F_U, \quad F_2 = F_1 - F_U",
            r"F_{WA} = \sqrt{F_1^2 + F_2^2 - 2\, F_1 F_2 \cos\beta}",
            r"F_W = 2\, F \sin \frac{\beta_o}{2}, \quad F = \varepsilon\, k_1\, b_0",
            r"F_{Wi} = k_T\, F_{W0}",
        ],
    },
    "mechanical/Z-5108": {
        "group": "light-belt-conveyors",
        "slug": "z-5108-light-belt-bulk-goods",
        "featured_case": "Z-5108-V1",
        "guidance": (
            "Use this for thin belts with grain, chips or fertiliser. With pull, factor and belt data go "
            "on to the belt check for unit goods. Short belts are dominated by the extras in C4, long "
            "ones by the rollers."
        ),
        "formulas_latex": [
            r"m = \frac{Q_V\, \rho\, l_T}{3600\, v}",
            r"F_U = g\, C_4\, f\, (m + m_B + m_R) + g\, m \sin\alpha",
            r"m_B = 2\, m_b\, l_T, \quad f = 0.025,\ 0.050",
            r"l_s = \frac{8000\, y_r\, F}{g\, (m_0 + m_b)}, \quad l_0 \le 2\, b_0",
        ],
    },
    "mechanical/Z-5110": {
        "group": "light-belt-conveyors",
        "slug": "z-5110-knife-edge-belt-pull",
        "featured_case": "Z-5110-V1",
        "guidance": (
            "Put the drive close behind the noses and keep the pull before them low, because each nose "
            "multiplies it. With 180 degrees and a friction of 0.2 a nose nearly doubles the pull."
        ),
        "formulas_latex": [
            r"F_{after} = F_{before}\, e^{\mu \beta}",
            r"p_{max} = \frac{F_2}{b\, r}, \quad k_2 = \frac{F_2}{b}",
            r"F_N = \sqrt{F_a^2 + F_2^2 - 2\, F_a F_2 \cos\beta}",
            r"P_h = v \sum_i (F_{after,i} - F_{before,i}), \quad q = \frac{100\, v\, (F_2 - F_a)}{b\, r\, \beta}",
        ],
    },
    "mechanical/Z-5111": {
        "group": "unit-load-flow",
        "slug": "z-5111-load-slip-tip",
        "featured_case": "Z-5111-V1",
        "guidance": (
            "Use this to choose the slope and the ramps of a belt for boxes, totes and bottles. The "
            "centre of gravity need not be in the middle: give both edges. For bulk material use "
            "mechanical/Z-3103."
        ),
        "formulas_latex": [
            r"\beta_s = \arctan \mu, \quad \beta_t = \arctan \frac{e_r}{h_s}",
            r"a_{s1} = g (\mu \cos\beta - \sin\beta), \quad a_{t1} = g \left( \frac{e_r}{h_s} \cos\beta - \sin\beta \right)",
            r"a_{s2} = g (\mu \cos\beta + \sin\beta), \quad a_{t2} = g \left( \frac{e_f}{h_s} \cos\beta + \sin\beta \right)",
        ],
    },
    "mechanical/Z-5201": {
        "group": "modular-belts-chains",
        "slug": "z-5201-modular-belt-pull",
        "featured_case": "Z-5201-V1",
        "guidance": (
            "Use this for straight modular belts that slide on wear strips. Start with the friction for a "
            "dirty belt. Above 60 % of the strength, look for a stronger belt or split the conveyor "
            "before you add sprockets."
        ),
        "formulas_latex": [
            r"m = q\, l, \quad m_B = 2\, w\, b\, l",
            r"F_U = \mu_T\, g\, (m + m_B) + \mu_{ST}\, g\, m + g\, m \sin\alpha",
            r"F_B = F_U \frac{C_1}{C_2}, \quad C_3 = \frac{F_B}{b} \le C_{3max}",
            r"F_W = F_U\, C_1 + m_W\, g, \quad P_A = \frac{F_U\, v}{60000}",
        ],
    },
    "mechanical/Z-5203": {
        "group": "modular-belts-chains",
        "slug": "z-5203-modular-belt-shaft-deflection",
        "featured_case": "Z-5203-V1",
        "guidance": (
            "Use this after the pull of a modular belt is known. The teeth decide, not the stress: the "
            "shaft may bend only little before outer sprockets climb. Doubling the span raises the angle "
            "four times."
        ),
        "formulas_latex": [
            r"y_W = \frac{5\, F_W\, l^3}{384\, E\, I}",
            r"\alpha_z = \arctan \frac{2\, y_W}{l} \le \alpha_{lim}",
            r"\sigma_b = \frac{F_W\, l\, d}{16\, I}",
        ],
    },
    "mechanical/Z-5204": {
        "group": "modular-belts-chains",
        "slug": "z-5204-modular-belt-length-sag",
        "featured_case": "Z-5204-V1",
        "guidance": (
            "Use this for plastic belts through ovens, washers, coolers and freezers. Leave room for the "
            "greater sag below the frame, and for the width beside the belt. A belt fitted warm for cold "
            "service needs spare length."
        ),
        "formulas_latex": [
            r"\Delta l = l_0\, a\, (T_2 - T_1), \quad \Delta b = b_0\, a\, (T_2 - T_1)",
            r"2 c \sinh \frac{s}{2c} = s_1 + \Delta l, \quad h_2 = c \left( \cosh \frac{s}{2c} - 1 \right)",
            r"T_s = m_b\, g\, (c + h)",
        ],
    },
    "mechanical/Z-5205": {
        "group": "modular-belts-chains",
        "slug": "z-5205-side-flexing-belt-curves",
        "featured_case": "Z-5205-V1",
        "guidance": (
            "Use this for bottle conveyors, spirals of one turn and belts around corners. Put curves near "
            "the tail: the exponential term multiplies the pull that is already there. Discs that turn "
            "with the chain cut the friction at the edge."
        ),
        "formulas_latex": [
            r"F_2 = F_1 + \mu\, m\, g\, l",
            r"F_2 = F_1\, e^{\mu_c \theta} + \frac{\mu}{\mu_c}\, m\, g\, R \left( e^{\mu_c \theta} - 1 \right)",
            r"p_c = \frac{F_2}{R}, \quad R_i = R - \frac{b}{2} \ge k_r\, b",
            r"F_U = F_d - F_0",
        ],
    },
    "mechanical/Z-5207": {
        "group": "modular-belts-chains",
        "slug": "z-5207-flat-top-chain-check",
        "featured_case": "Z-5207-V1",
        "guidance": (
            "Use this for filling and packing lines. Waiting products rub on the chain and also press it "
            "on the rails, so accumulation often sets the size of chain and drive. Take the friction of a "
            "dirty line."
        ),
        "formulas_latex": [
            r"F_E = g \left[ \mu_G \left( m_P (l_0 - l_a) + m_a l_a + 2 m_C l_0 \right) + \mu_P m_a l_a + m_P h_0 \left( 1 - \frac{l_a}{l_0} \right) + m_a h_0 \frac{l_a}{l_0} \right]",
            r"F_S = C_s\, F_E, \quad F_{adm} = F_N\, C_T\, C_v",
            r"h_{max} = 0.8\, l_0\, \mu_P",
        ],
    },
    "mechanical/Z-5301": {
        "group": "roller-conveyors",
        "slug": "z-5301-roller-pitch-load",
        "featured_case": "Z-5301-V1",
        "guidance": (
            "Use this first when laying out a roller conveyor. Take the shortest load for the pitch and "
            "the heaviest load per length for the roller. For the bending of a roller use "
            "mechanical/Z-5303."
        ),
        "formulas_latex": [
            r"p_{max} = \frac{l}{3}, \quad n = \left\lfloor \frac{l}{p_u} \right\rfloor",
            r"m_1 = \frac{m}{\varphi\, n}, \quad F_1 = m_1\, g, \quad u = \frac{m_1}{m_r}",
        ],
    },
    "mechanical/Z-5303": {
        "group": "roller-conveyors",
        "slug": "z-5303-conveyor-roller-bending",
        "featured_case": "Z-5303-V1",
        "guidance": (
            "Use this for rollers of unit load conveyors and for belt return rollers with a fixed axle. "
            "Compare the tilt with the limit of the bearing: deep groove ball bearings stand only a few "
            "minutes of arc, about 0.05 to 0.15 deg."
        ),
        "formulas_latex": [
            r"I = \frac{\pi}{64} \left( D^4 - (D - 2t)^4 \right), \quad \sigma_t = \frac{F (2L - b)}{8} \cdot \frac{D}{2 I}",
            r"y_t = \frac{F (8 L^3 - 4 L b^2 + b^3)}{384\, E_t I}, \quad \theta_t = \frac{F (3 L^2 - b^2)}{48\, E_t I}",
            r"\sigma_a = \frac{16\, F\, c}{\pi d^3}, \quad \theta_a = \frac{F\, c\, L}{4\, E_a I_a}, \quad y_a = \frac{F c^2 (2c + 3L)}{12\, E_a I_a}",
            r"\theta_b = \left| \theta_a - \theta_t \right|",
        ],
    },
    "mechanical/Z-5304": {
        "group": "roller-conveyors",
        "slug": "z-5304-gravity-roller-speed",
        "featured_case": "Z-5304-V1",
        "guidance": (
            "Use this to see if light loads keep moving and heavy ones get too fast. If the final speed "
            "is too high, use brake rollers or a smaller slope. The energy at the end is what the stop "
            "must take, see mechanical/Z-5408."
        ),
        "formulas_latex": [
            r"\beta_0 = \arctan f, \quad a_0 = g (\sin\beta - f \cos\beta)",
            r"v_t = \sqrt{\frac{a_0\, m\, p}{m_r}}",
            r"v_e^2 = v_t^2 + (v_0^2 - v_t^2)\, e^{-k}, \quad k = \frac{2\, m_r\, L}{m\, p}",
            r"t = \frac{v_t}{2 a_0} \left( 2 \ln \frac{v_t + v_e}{v_t + v_0} + k \right), \quad E_k = \frac{m v_e^2}{2}",
        ],
    },
    "mechanical/Z-5306": {
        "group": "roller-conveyors",
        "slug": "z-5306-chain-driven-rollers-length",
        "featured_case": "Z-5306-V1",
        "guidance": (
            "Use this for pallet and drum conveyors. Heavier loads, shorter cycles and slower speed all "
            "put more weight on each metre and shorten the drive length. The number of loads that fit on "
            "the conveyor should be above one for the mean load to hold."
        ),
        "formulas_latex": [
            r"F_{max} = \frac{F_b}{s}",
            r"L_{max} = \frac{F_{max}\, S\, t}{\mu\, m\, g}",
            r"P = \frac{L\, \mu\, m\, g}{t\, \eta}",
        ],
    },
    "mechanical/Z-5309": {
        "group": "roller-conveyors",
        "slug": "z-5309-tapered-roller-bend",
        "featured_case": "Z-5309-V1",
        "guidance": (
            "Use this for bends of driven and of gravity roller conveyors. Makers sell a few fixed "
            "tapers: give the taper to get the radius that belongs to it."
        ),
        "formulas_latex": [
            r"\tau_r = 2 \arcsin \frac{d_i}{2 r_b}",
            r"d_o = d_i\, \frac{r_b + b}{r_b}, \quad i = \frac{r_b + b}{r_b}",
            r"n = \frac{v}{r_b + b/2} \cdot \frac{r_b}{d_i / 2} \cdot \frac{30}{\pi}",
            r"z = \left\lceil \frac{\alpha\, r_b}{p_i} \right\rceil, \quad p_o = \frac{\alpha (r_b + b)}{z}",
        ],
    },
    "mechanical/Z-5310": {
        "group": "roller-conveyors",
        "slug": "z-5310-roller-bend-guard-width",
        "featured_case": "Z-5310-V1",
        "guidance": (
            "Use this for bends of roller, belt and chain conveyors with guard rails. The longest load "
            "decides, not the widest. Compare the result with the length of the rollers."
        ),
        "formulas_latex": [
            r"K = \sqrt{(r + w)^2 + \left( \frac{l}{2} \right)^2} + c - r",
            r"l_{max} = 2 \sqrt{(r + K_a - c)^2 - (r + w)^2}",
            r"s = K - c, \quad s_x = K - c - w, \quad r_o = r + K",
        ],
    },
    "mechanical/Z-5311": {
        "group": "roller-conveyors",
        "slug": "z-5311-powered-roller-drive",
        "featured_case": "Z-5311-V1",
        "guidance": (
            "Use this to choose a motor roller for a zone of a roller conveyor. Compare the start torque "
            "with the peak torque and the steady torque with the rated torque in the data sheet, at the "
            "speed given here."
        ),
        "formulas_latex": [
            r"F = m\, g (f \cos\beta + \sin\beta), \quad F_a = F + (m + m_r)\, \frac{v}{t_a}",
            r"M = \frac{F\, d}{2\, z\, \eta}, \quad M_a = \frac{F_a\, d}{2\, z\, \eta}",
            r"n = \frac{60\, v}{\pi d}, \quad P = \frac{F\, v}{z\, \eta}, \quad P_a = \frac{F_a\, v}{z\, \eta}",
            r"\mu_n = \frac{F + m\, v / t_a}{m\, g \cos\beta}",
        ],
    },
    "mechanical/Z-5312": {
        "group": "roller-conveyors",
        "slug": "z-5312-pallet-roller-conveyor-chain",
        "featured_case": "Z-5312-V1",
        "guidance": (
            "With loops from roller to roller the first chain carries everything, so put the motor in the "
            "middle of a long section and halve the number of rollers here. That also halves the chain "
            "pull."
        ),
        "formulas_latex": [
            r"F_r = n_L\, m\, g\, \frac{2 f + \mu_b d}{D} + n_R\, m_R\, g\, \frac{\mu_b d}{D}",
            r"F_a = F_r + (n_L m + n_R m_R)\, a, \quad T_R = \frac{F_a D}{2000\, n_R}",
            r"F_K = \frac{2000\, T_R}{d_K} \sum_{i=1}^{n_R} \eta_K^{-i}",
            r"P = \frac{F_r v}{1000\, \eta\, \eta_m}, \quad \eta_m = \frac{n_R}{\sum \eta_K^{-i}}",
            r"a_{max} = g \left( \mu_s - \frac{2 f}{D} \right)",
        ],
    },
    "mechanical/Z-5401": {
        "group": "unit-load-flow",
        "slug": "z-5401-unit-load-throughput",
        "featured_case": "Z-5401-V1",
        "guidance": (
            "Use this for cartons, totes, pallets, bags and pieces on any conveyor. For loads of "
            "different length take the mean length for the flow and the longest for each device."
        ),
        "formulas_latex": [
            r"p = l + s_u, \quad q_u = \frac{3600\, v_u}{p}",
            r"T = \frac{p}{v_u}, \quad \varphi = \frac{l}{p}, \quad m_G = \frac{m}{p}",
            r"N = \frac{L}{p}, \quad t_L = \frac{L}{v_u}",
        ],
    },
    "mechanical/Z-5402": {
        "group": "unit-load-flow",
        "slug": "z-5402-gap-by-speed-step",
        "featured_case": "Z-5402-V1",
        "guidance": (
            "Use this ahead of scanners, scales and sorters. The number of loads per hour stays the same; "
            "only their distance grows with the speed."
        ),
        "formulas_latex": [
            r"s_2 = i \left( s_1 + \frac{l + l_2}{2} \right) - \frac{l + l_2}{2}, \quad i = \frac{v_b}{v_1}",
            r"t_s = \frac{|v_b - v_1|}{\mu g}, \quad x_s = \frac{(v_b - v_1)^2}{2 \mu g}",
            r"q = \frac{3600\, v_1}{s_1 + (l + l_2)/2}",
        ],
    },
    "mechanical/Z-5403": {
        "group": "unit-load-flow",
        "slug": "z-5403-unit-load-acceleration",
        "featured_case": "Z-5403-V1",
        "guidance": (
            "Use this for induction belts, start and stop zones and transfers. With a belt that ramps "
            "together with the load nothing slips and only the distance counts; on a belt at full speed "
            "the load also slips by the slip distance."
        ),
        "formulas_latex": [
            r"a = g \left( \frac{\mu}{S} \cos\beta \mp \sin\beta \right)",
            r"t = \frac{|v_2 - v_1|}{a}, \quad x = \frac{|v_2^2 - v_1^2|}{2 a}",
            r"x_s = \frac{(v_2 - v_1)^2}{2 a}, \quad F = m\, g\, \frac{\mu}{S} \cos\beta",
        ],
    },
    "mechanical/Z-5404": {
        "group": "unit-load-flow",
        "slug": "z-5404-conveyor-merge-capacity",
        "featured_case": "Z-5404-V1",
        "guidance": (
            "Use this for merges in warehouses and parcel hubs that release lines in turn. A longer cycle "
            "loses less time but needs longer queues. For the flow on one line use mechanical/Z-5401."
        ),
        "formulas_latex": [
            r"u = \sum_i \frac{q_i (l_i + s)}{3600\, v}",
            r"T_{min} = \frac{z\, t_c}{1 - u}, \quad t_r = T (1 - u) - z\, t_c",
            r"t_{g,i} = T\, \frac{q_i (l_i + s)}{3600\, v}, \quad N_i = \frac{q_i (T - t_{g,i})}{3600}, \quad L_i = N_i (l_i + s_q)",
        ],
    },
    "mechanical/Z-5405": {
        "group": "unit-load-flow",
        "slug": "z-5405-sorter-throughput",
        "featured_case": "Z-5405-V1",
        "guidance": (
            "Use this to compare a promised rate, which mostly counts every place, with what leaves at "
            "the outlets. For a shoe or wheel sorter the pitch is the load plus the gap that the switch "
            "needs."
        ),
        "formulas_latex": [
            r"q_p = \frac{3600\, v_s}{p}, \quad T = \frac{p}{v_s}",
            r"q_c = \frac{q_p\, \varphi}{1 + d}, \quad q_s = q_c (1 - r), \quad q_1 = \frac{q_s}{z}",
        ],
    },
    "mechanical/Z-5406": {
        "group": "unit-load-flow",
        "slug": "z-5406-accumulation-buffer-length",
        "featured_case": "Z-5406-V1",
        "guidance": (
            "Use this between two machines that stop now and then. The loads already on the conveyor take "
            "room, so a slow or dense flow needs a longer conveyor than the arriving loads alone."
        ),
        "formulas_latex": [
            r"p_0 = l + s_0, \quad p = \frac{3600\, v}{q}",
            r"N_f = \frac{L_b}{p_0}, \quad N_r = \frac{L_b}{p}, \quad N_s = N_f - N_r = \frac{q\, t_b}{60}",
            r"t_c = \frac{60\, N_s}{q_2 - q}",
        ],
    },
    "mechanical/Z-5407": {
        "group": "unit-load-flow",
        "slug": "z-5407-turntable-transfer-cycle",
        "featured_case": "Z-5407-V1",
        "guidance": (
            "Use this for corner transfers, turntables, lifts and shuttle cars, often the slowest place "
            "of a pallet line. A distance for running in is the length of the load plus the gap to its "
            "waiting place."
        ),
        "formulas_latex": [
            r"t_i = \begin{cases} \dfrac{x_i}{v_i} + \dfrac{v_i}{a_i} & x_i \ge v_i^2 / a_i \\ 2 \sqrt{x_i / a_i} & \text{else} \end{cases}",
            r"t_t = \begin{cases} \dfrac{\alpha}{6 n} + t_r & \alpha \ge 6 n\, t_r \\ 2 \sqrt{\alpha\, t_r / (6 n)} & \text{else} \end{cases}",
            r"T = \sum t_i + k\, t_t + t_f, \quad q = \frac{3600}{T}",
        ],
    },
    "mechanical/Z-5408": {
        "group": "unit-load-flow",
        "slug": "z-5408-conveyor-stop-impact",
        "featured_case": "Z-5408-V1",
        "guidance": (
            "Use this for blade stops, end stops and pushers that catch pallets, totes and cartons. For a "
            "queue take the mass of all loads that arrive as one. After the stop the push force stays on "
            "the blade."
        ),
        "formulas_latex": [
            r"E_k = \frac{m v^2}{2}, \quad F_p = m\, g (\mu \cos\beta + \sin\beta)",
            r"E = E_k + F_p\, x",
            r"x = s, \quad F = \frac{E}{\eta\, s}",
            r"x = \frac{F_p + \sqrt{F_p^2 + 2 k E_k}}{k}, \quad F = k\, x",
            r"a = \frac{F - F_p}{m}",
        ],
    },
    "mechanical/Z-5502": {
        "group": "unit-load-flow",
        "slug": "z-5502-overhead-carrier-spacing",
        "featured_case": "Z-5502-V1",
        "guidance": (
            "On steep slopes long loads set the spacing, unless the slope is so steep that one load hangs "
            "clear above the other. Turning loads across the track on slopes often allows a much smaller "
            "spacing."
        ),
        "formulas_latex": [
            r"p_1 = l + s, \quad p_2 = \min\left( \frac{l + s}{\cos\alpha},\ \frac{h + s}{\sin\alpha} \right)",
            r"p_3 = R\, \theta, \quad \left( R - \frac{b}{2} \right) \sin\frac{\theta}{2} - \frac{l}{2} \cos\frac{\theta}{2} = \frac{s}{2}",
            r"R_a = \sqrt{\left( R + \frac{b}{2} \right)^2 + \frac{l^2}{4}}, \quad R_i = R - \frac{b}{2}",
            r"n = \frac{60000\, v}{p_u}",
        ],
    },
    "mechanical/Z-5503": {
        "group": "unit-load-flow",
        "slug": "z-5503-overhead-conveyor-chain-pull",
        "featured_case": "Z-5503-V1",
        "guidance": (
            "Place the drive behind the last rise, where the pull is highest, and the take-up right "
            "behind the drive, where it is lowest."
        ),
        "formulas_latex": [
            r"q_j = q_K + \frac{m_c + k_j m_L}{p}",
            r"T_j = c_j \left[ T_{j-1} + g\, q_j \left( \mu \sqrt{L_j^2 - H_j^2} + H_j \right) \right]",
            r"F = T_n - T_0, \quad P_M = \frac{F v}{60000\, \eta}",
            r"m_G = \frac{2\, T_0}{g}",
        ],
    },
    "mechanical/Z-5504": {
        "group": "unit-load-flow",
        "slug": "z-5504-overhead-track-moving-loads",
        "featured_case": "Z-5504-V1",
        "guidance": (
            "Place hangers next to bends, stops and lifts as well. A hanger that fails doubles the span "
            "and gives about four times the moment of the own weight."
        ),
        "formulas_latex": [
            r"M_P = \max_n \left[ \frac{n P}{L} \left( \frac{L}{2} - \frac{e}{2} \right)^2 - P p \sum_{i=1}^{m} i \right]",
            r"e = 0\ (n\ \text{odd}),\ \frac{p}{2}\ (n\ \text{even}), \quad m = \left\lfloor \frac{n - 1}{2} \right\rfloor",
            r"M = M_P + \frac{g_0 L^2}{8}, \quad \sigma = \frac{1000\, M}{W}",
            r"y = \sum_i \frac{P\, b_i (3 L^2 - 4 b_i^2)}{48\, E I} + \frac{5\, g_0 L^4}{384\, E I}",
            r"R = P \left[ 1 + 2 \sum_{i p < L} \left( 1 - \frac{i p}{L} \right) \right] + g_0 L",
        ],
    },
    "mechanical/Z-6001": {
        "group": "screw-conveyors",
        "slug": "z-6001-screw-conveyor-capacity",
        "featured_case": "Z-6001-V1",
        "guidance": (
            "Use this for level and gently rising screws in a trough. The factor for a rising screw comes "
            "from the maker or from a code. For the flat blank of a flight use mechanical/Z-6009."
        ),
        "formulas_latex": [
            r"V_1 = \varphi\, k\, \frac{\pi}{4} (D^2 - d^2)\, S",
            r"Q_V = 60\, V_1\, n_s, \quad Q_m = \rho\, Q_V",
            r"v = \frac{S\, n_s}{60}, \quad u = \frac{\pi D n_s}{60}, \quad m_G = \varphi\, \rho\, \frac{\pi}{4} (D^2 - d^2)",
        ],
    },
    "mechanical/Z-6009": {
        "group": "screw-conveyors",
        "slug": "z-6009-screw-flight-blank",
        "featured_case": "Z-6009-V1",
        "guidance": (
            "Use this to cut the rings of sectional flights from plate. Diameters are those of the "
            "finished flight; add the machining allowance before you start."
        ),
        "formulas_latex": [
            r"L_a = \sqrt{(\pi D)^2 + S^2}, \quad L_i = \sqrt{(\pi d)^2 + S^2}",
            r"d_0 = \frac{L_i (D - d)}{L_a - L_i}, \quad D_0 = d_0 + D - d",
            r"\alpha = \frac{360^\circ L_a}{\pi D_0}, \quad \beta = 360^\circ - \alpha, \quad z = \frac{360^\circ}{\alpha}",
            r"m_1 = \rho\, t\, \frac{L_a + L_i}{2} \cdot \frac{D - d}{2}",
        ],
    },
    "mechanical/Z-6101": {
        "group": "screw-conveyors",
        "slug": "z-6101-screw-conveyor-power",
        "featured_case": "Z-6101-V1",
        "guidance": (
            "Use this for the motor and shaft of level and slightly inclined screw conveyors. Take the "
            "material factor from the list or from a maker. Choose a motor above the result, since short "
            "screws need a reserve for starting."
        ),
        "formulas_latex": [
            r"Q_V = 15\, \pi\, D^2 s\, n\, \varphi\, k\, c_z",
            r"P_M = \frac{Q_V\, \rho\, g\, (f_m L + H)}{3600\, c_z\, \eta}, \quad H = L \sin\alpha",
            r"k = 1 - 0.02\, \alpha, \quad M = 9549\, \frac{P_S}{n}",
        ],
    },
    "mechanical/Z-6104": {
        "group": "screw-conveyors",
        "slug": "z-6104-screw-shaft-coupling-bolts",
        "featured_case": "Z-6104-V1",
        "guidance": (
            "The bolts are often the weakest part, and they are cheap to replace: many designs leave it "
            "so on purpose. Compare the limit with the torque of the motor at stall, not only with the "
            "running torque."
        ),
        "formulas_latex": [
            r"\tau_1 = \frac{16000\, T D_o}{\pi (D_o^4 - D_i^4)}, \quad \tau_2 = \frac{16000\, T}{\pi d^3}",
            r"\tau_3 = \frac{4000\, T}{\pi z\, d_b^2 d}",
            r"p_4 = \frac{4000\, T}{z\, d_b (D_o^2 - D_i^2)}, \quad p_5 = \frac{6000\, T}{z\, d_b\, d^2}",
            r"F_a = \frac{2\, T}{d_e \tan(\alpha + \rho)}, \quad \tan\alpha = \frac{S}{\pi d_e}, \quad \tan\rho = \mu_s",
        ],
    },
    "mechanical/Z-6105": {
        "group": "screw-conveyors",
        "slug": "z-6105-screw-shaft-deflection",
        "featured_case": "Z-6105-V1",
        "guidance": (
            "Use this to choose the pipe or to see if a hanger bearing is needed. The sag must stay well "
            "below the gap between flight and trough, or the screw rubs."
        ),
        "formulas_latex": [
            r"m = \rho A + m_f, \quad I = \frac{\pi}{64} \left( d^4 - (d - 2t)^4 \right)",
            r"y = \frac{5\, m\, g\, L^4}{384\, E I}, \quad \theta = \frac{m\, g\, L^3}{24\, E I}",
            r"\sigma_b = \frac{m\, g\, L^2\, d}{16\, I}, \quad L_{max} = L \left( \frac{y_a}{y} \right)^{1/4}",
        ],
    },
    "mechanical/Z-6107": {
        "group": "screw-conveyors",
        "slug": "z-6107-screw-thermal-growth",
        "featured_case": "Z-6107-V1",
        "guidance": (
            "Use this for screws that carry hot ash, clinker or dried product. Leave more travel in the "
            "expansion bearing and gap at the end plate than this result."
        ),
        "formulas_latex": [
            r"u_s = \alpha_s L (T_s - T_0), \quad u_t = \alpha_t L (T_t - T_0)",
            r"s = u_s - u_t",
            r"f = \frac{\alpha_t\, \Delta T\, L^2}{8 h}, \quad \theta = \frac{\alpha_t\, \Delta T\, L}{2 h}",
        ],
    },
    "mechanical/Z-6109": {
        "group": "screw-conveyors",
        "slug": "z-6109-vertical-screw-critical-speed",
        "featured_case": "Z-6109-V1",
        "guidance": (
            "Use this to choose the speed of a vertical screw. Run well above the critical speed. Smooth "
            "casings, which help a horizontal screw, make a vertical one worse, because friction at the "
            "casing is what lifts."
        ),
        "formulas_latex": [
            r"\tan\alpha = \frac{S}{\pi D}, \quad \tan\rho_s = \mu_s",
            r"n_c = \frac{30}{\pi} \sqrt{\frac{2\, g \tan(\alpha + \rho_s)}{\mu_w D}}",
            r"\frac{\mu_w\, \omega_m^2 D}{2\, g} = \frac{\sin(\alpha + \rho_s)}{\cos(\theta + \alpha + \rho_s)}",
            r"v_z = \frac{(\omega - \omega_m)\, S}{2 \pi}, \quad \tan\theta = \frac{2\, v_z}{\omega_m D}",
            r"Q = 3.6\, \varphi\, \rho\, v_z \frac{\pi (D^2 - d^2)}{4}",
        ],
    },
    "mechanical/Z-6202": {
        "group": "screw-conveyors",
        "slug": "z-6202-screw-feeder-even-draw",
        "featured_case": "Z-6202-V1",
        "guidance": (
            "Keep the first pitch small: what the first turn takes in all comes from the rear wall. Long "
            "outlets need a shrinking shaft as well as a growing pitch, or two screws in series."
        ),
        "formulas_latex": [
            r"Q = 6 \cdot 10^{-11}\, \eta\, \rho\, n\, S_L \frac{\pi (D^2 - d^2)}{4}",
            r"S_x = S_0 + (S_L - S_0) \frac{x}{L}, \quad k_0 = \frac{S_0}{S_L}",
            r"q = \frac{1000\, Q (1 - k_0)}{L}, \quad L_0 = \frac{L\, S_0}{S_L - S_0}",
            r"N = \frac{L \ln(S_L / S_0)}{S_L - S_0}",
            r"d_x = \sqrt{D^2 - (D^2 - d^2) \frac{S_x}{S_L}}",
        ],
    },
    "mechanical/Z-6301": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6301-flight-conveyor-capacity",
        "featured_case": "Z-6301-V1",
        "guidance": (
            "Use this for conveyors that drag material through a trough. The pull of the chain comes from "
            "mechanical/Z-6404 if the material rides on pans, and from mechanical/M-6313 for chains in "
            "general."
        ),
        "formulas_latex": [
            r"A = \varphi\, B\, h, \quad m_G = \rho A",
            r"Q_V = 3600\, A\, v_c, \quad Q_m = \rho\, Q_V",
        ],
    },
    "mechanical/Z-6303": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6303-inclined-flight-conveyor-filling",
        "featured_case": "Z-6303-V1",
        "guidance": (
            "On steep slopes higher flights help twice: the wedge gets higher and longer. Doubling their "
            "height gives four times the flow as long as the wedge ends before the next flight."
        ),
        "formulas_latex": [
            r"\varphi = \min\left( \varphi_0,\ 1 - \frac{t \tan(\delta - \beta_d)}{2 h} \right) \quad \text{if}\ t \tan(\delta - \beta_d) \le h",
            r"\varphi = \min\left( \varphi_0,\ \frac{h}{2\, t \tan(\delta - \beta_d)} \right) \quad \text{otherwise}",
            r"Q = 3.6 \cdot 10^{-6}\, b\, h\, v\, \rho\, \varphi, \quad q = \frac{Q}{3.6\, v}",
            r"t_1 = \frac{h}{\tan(\delta - \beta_d)}, \quad F_1 = \frac{q\, t\, g \sin\delta}{1000}",
        ],
    },
    "mechanical/Z-6304": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6304-scraper-conveyor-chain-pull",
        "featured_case": "Z-6304-V1",
        "guidance": (
            "For a scraper reclaimer enter the angle of the boom as slope, the material that the scrapers "
            "drag along the face, and the digging force from tests or from the maker. The report on mine "
            "conveyors often used one factor of 0.35 for both runs."
        ),
        "formulas_latex": [
            r"\mu_{mix} = \frac{\mu_M q_M + \mu_K q_K}{q_M + q_K}",
            r"F_e = g\, q_K L (\mu_K \cos\delta - \sin\delta)",
            r"F_l = g (q_M + q_K) L (\mu_{mix} \cos\delta + \sin\delta) + F_G",
            r"T_2 = c_u (T_0 + F_e), \quad T_{max} = T_2 + F_l",
            r"F = T_2 + F_l - T_0, \quad P_M = \frac{F v}{1000\, \eta}",
        ],
    },
    "mechanical/Z-6309": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6309-tube-chain-conveyor-pull",
        "featured_case": "Z-6309-V1",
        "guidance": (
            "Bends just before the drive cost most, because the pull is highest there. Place the drive "
            "behind the last discharge and lay the bends into the empty return where you can."
        ),
        "formulas_latex": [
            r"q_M = \frac{Q}{3.6\, v}, \quad \varphi = \frac{4\, q_M}{\rho\, \pi D^2 (1 - k_s)}",
            r"T_j = \left\{ T_{j-1} + g \left[ (\mu_K q_K + \mu_M k_j q_M)\, a_j + (q_K + k_j q_M) H_j \right] \right\} e^{\mu_K \beta_j}",
            r"a_j = \sqrt{L_j^2 - H_j^2}",
            r"F = T_n - T_0, \quad P = \frac{F v}{1000}, \quad P_M = \frac{P}{\eta}",
        ],
    },
    "mechanical/Z-6401": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6401-apron-conveyor-capacity",
        "featured_case": "Z-6401-V1",
        "guidance": (
            "Use this for apron conveyors and for apron feeders under a dump hopper, which run slower "
            "than 10 m/min. The pull of the chain comes from mechanical/Z-6404."
        ),
        "formulas_latex": [
            r"h = \tfrac{2}{3} h_s, \quad m_G = \varphi\, \rho\, B\, h",
            r"Q_m = 60\, m_G\, v_a, \quad Q_V = \frac{Q_m}{\rho}",
        ],
    },
    "mechanical/Z-6404": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6404-apron-conveyor-chain-pull",
        "featured_case": "Z-6404-V1",
        "guidance": (
            "Use this for conveyors that carry material or goods on pans or slats. The load per metre "
            "comes from mechanical/Z-6401. The chain itself is checked with mechanical/M-6313."
        ),
        "formulas_latex": [
            r"F_r = \mu_r\, g\, L_h (m_G + 2 m_a), \quad F_H = m_G\, g\, H",
            r"F_s = 2\, \mu_s\, K\, \frac{\rho\, g\, h^2}{2}\, L_s",
            r"F_u = F_r + F_H + F_s + F_x, \quad P = \frac{F_u\, v}{60\, \eta}",
            r"F_c = F_0 + F_u + \max\left(0,\, m_a g (H - \mu_r L_h)\right), \quad F_1 = \frac{F_c}{z}",
        ],
    },
    "mechanical/Z-6405": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6405-apron-pan-bending",
        "featured_case": "Z-6405-V1",
        "guidance": (
            "A bed of fine material or a short drop does more than thicker steel. Note that a lump that "
            "is only laid on without any fall still loads the pan with twice its weight if it is let go "
            "at once."
        ),
        "formulas_latex": [
            r"q = \frac{g}{1000} \left( \frac{\rho\, h_m t}{1000} + \frac{1000\, m_p}{L} \right)",
            r"M_s = \frac{q L^2}{8 \cdot 10^6}, \quad y_s = \frac{5\, q L^4}{384\, E I}",
            r"k_S = 1 + \sqrt{1 + \frac{2\, h_f}{y_0}}, \quad y_0 = \frac{m_S\, g L^3}{48\, z\, E I}",
            r"F_S = \frac{k_S\, m_S\, g}{1000\, z}, \quad \sigma_S = \frac{F_S L}{4\, W}",
        ],
    },
    "mechanical/Z-6501": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6501-bucket-elevator-capacity",
        "featured_case": "Z-6501-V1",
        "guidance": (
            "Use this first, then check the way the buckets empty with mechanical/Z-6507, the pull with "
            "mechanical/Z-6503 for chains or mechanical/Z-6504 for belts, and the power with "
            "mechanical/Z-6505."
        ),
        "formulas_latex": [
            r"W = \frac{\varphi_1\, C_1\, \rho}{1000}, \quad m_G = \frac{W}{S}",
            r"Q_m = 3.6\, m_G V, \quad Q_V = \frac{Q_m}{\rho}, \quad z_m = \frac{60 V}{S}",
        ],
    },
    "mechanical/Z-6503": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6503-elevator-chain-tension",
        "featured_case": "Z-6503-V1",
        "guidance": (
            "Use this for elevators on chains. The load of a bucket comes from mechanical/Z-6501. For "
            "elevators on a belt use mechanical/Z-6504."
        ),
        "formulas_latex": [
            r"T_a = m_c\, g H, \quad T_b = \frac{m_b\, g H}{S}",
            r"T_w = \frac{W g H}{S}, \quad T_f = \frac{W g H_0}{S}",
            r"T_m = T_a + T_b + T_w + T_f, \quad S_F = \frac{F_B}{T_m}, \quad F_6 = 6\, T_m",
        ],
    },
    "mechanical/Z-6504": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6504-elevator-belt-tension",
        "featured_case": "Z-6504-V1",
        "guidance": (
            "Use this for elevators on a belt. If the grip of the head pulley governs, a lagged pulley or "
            "a gravity take-up lowers the tension. For chains use mechanical/Z-6503."
        ),
        "formulas_latex": [
            r"T_e = \frac{W g (H + H_0)}{S}",
            r"T_A = \left( m_B + \frac{m_b}{S} \right) g H + T_e, \quad T_B = (1 + K)\, T_e",
            r"T_m = \max(T_A, T_B), \quad T_0 = T_m - T_A, \quad z = \left\lceil \frac{T_m}{B\, k_z} \right\rceil",
        ],
    },
    "mechanical/Z-6505": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6505-bucket-elevator-power",
        "featured_case": "Z-6505-V1",
        "guidance": (
            "Use this to choose the motor and the holdback. The torque and the tension of "
            "mechanical/Z-6503 or mechanical/Z-6504 load the head shaft, which is checked with "
            "mechanical/M-2006."
        ),
        "formulas_latex": [
            r"m_G = \frac{Q}{3.6 V}, \quad T_e = m_G\, g (H + H_0)",
            r"P_h = T_e V, \quad P_M = \frac{P_h}{\eta}, \quad P_H = \frac{Q g H}{3600}",
            r"n = \frac{60 V}{\pi D}, \quad M_t = \frac{T_e D}{2}, \quad M_h = 1.5\, m_G\, g H\, \frac{D}{2}",
        ],
    },
    "mechanical/Z-6507": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6507-bucket-elevator-discharge",
        "featured_case": "Z-6507-V1",
        "guidance": (
            "Use this to match head pulley and speed to the material: centrifugal discharge for dry, free "
            "flowing material, gravity discharge for fragile, lumpy or sluggish material. The buckets are "
            "sized with mechanical/Z-6501."
        ),
        "formulas_latex": [
            r"V_b = \frac{\pi D n_h}{60}, \quad l_p = \frac{g}{\omega^2} = \frac{g D^2}{4 V_b^2}",
            r"k_d = 1 \;\text{for}\; l_p \le \tfrac{D}{2}, \quad 3 \;\text{for}\; l_p > \tfrac{D}{2} + p, \quad \text{else } 2",
            r"r_c = \frac{D + p}{2\, l_p}, \quad n_c = \frac{n_h}{\sqrt{r_c}}, \quad V_c = \frac{V_b}{\sqrt{r_c}}",
        ],
    },
    "mechanical/Z-6509": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6509-bucket-elevator-discharge-throw",
        "featured_case": "Z-6509-V1",
        "guidance": (
            "Run it for several angles of release, for example 0, 30 and 60 degrees, and place the lip so "
            "that the last inner grain still clears it. If that does not work, change the speed first."
        ),
        "formulas_latex": [
            r"x = r \sin\theta + \omega r \cos\theta\, t, \quad -H = r \cos\theta - \omega r \sin\theta\, t - \frac{g t^2}{2}",
            r"r_c = \frac{\omega^2 r_1}{g}, \quad \cos\theta_f = \min(1, r_c)",
        ],
    },
    "mechanical/Z-6513": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6513-super-capacity-bucket-elevator",
        "featured_case": "Z-6513-V1",
        "guidance": (
            "The code recommends this type from about 150 t/h. If the design load exceeds the rated load "
            "of the chain, a lighter bucket helps little: the chain often weighs more than the material."
        ),
        "formulas_latex": [
            r"T = \frac{3.6\, F\, C\, \rho\, V}{1000\, S}",
            r"P_{to} = P_c + P_b + P_m + P_d + \frac{g P_t}{2}, \quad P_D = \frac{P_{to}}{2} SF",
            r"P_c = g H W_c, \quad P_b = \frac{g H W_b}{S}",
            r"P_m = \frac{g H C \rho}{1000\, S}, \quad P_d = \frac{12\, g\, C \rho\, \zeta D_b}{1000\, S}",
        ],
    },
    "mechanical/Z-6515": {
        "group": "chain-conveyors-elevators",
        "slug": "z-6515-pendulum-bucket-elevator-flow",
        "featured_case": "Z-6515-V1",
        "guidance": (
            "These elevators handle fragile goods because they run slowly, mostly well below 0.5 m/s. If "
            "more flow is wanted, take wider buckets rather than more speed."
        ),
        "formulas_latex": [
            r"Q = \frac{3.6\, \varphi\, V_b\, \rho\, v}{t}, \quad q_M = \frac{Q}{3.6\, v}",
            r"\beta_b = \arcsin\frac{v^2}{g R}, \quad k_g = 1 + \frac{v^2}{g R}",
            r"\beta_a = 2 \arctan\frac{a}{g}",
            r"F = g \left[ q_M H + \mu (q_K L_t + q_M L) \right]",
            r"T_{max} = T_0 + F + a \left[ q_K (L_t + 2 H) + q_M (L + H) \right]",
        ],
    },
    "mechanical/Z-7001": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7001-vibrating-conveyor-throw-number",
        "featured_case": "Z-7001-V1",
        "guidance": (
            "Use this for vibrating conveyors, feeders and screens. Check whether amplitude or stroke is "
            "given: the stroke from end to end is twice the amplitude. For the conveying speed use "
            "mechanical/Z-7002."
        ),
        "formulas_latex": [
            r"\omega = \frac{\pi n}{30}, \quad K = \frac{a\, \omega^2}{g}",
            r"\Gamma = \frac{K \sin\beta}{\cos\alpha}, \quad \sin\varphi_1 = \frac{1}{\Gamma}",
            r"\delta = 2\pi\tau: \quad \sqrt{\Gamma^2 - 1}\, (\delta - \sin\delta) = \frac{\delta^2}{2} - 1 + \cos\delta",
            r"n_w = n \sqrt{\frac{\Gamma_w}{\Gamma}}",
        ],
    },
    "mechanical/Z-7002": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7002-vibrating-conveyor-speed",
        "featured_case": "Z-7002-V1",
        "guidance": (
            "Use this for throw conveyors and vibrating feeders. The theoretical speed is an upper guide "
            "for shallow, coarse material. For reciprocating conveyors that only slide the material this "
            "page does not apply."
        ),
        "formulas_latex": [
            r"\Gamma = \frac{a\, \omega^2 \sin\beta}{g \cos\alpha}, \quad \sin\varphi_1 = \frac{1}{\Gamma}, \quad \omega = \frac{\pi n}{30}",
            r"s = a \cos\beta \left( \delta \cos\varphi_1 + \sin\varphi_1 - \sin(\varphi_1 + \delta) \right) + \frac{g \sin\alpha\, \delta^2}{2\, \omega^2}",
            r"v_t = \frac{s\, n}{60}, \quad v = \eta\, v_t, \quad Q = \rho\, b\, h\, v",
        ],
    },
    "mechanical/Z-7005": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7005-vibrating-conveyor-leaf-springs",
        "featured_case": "Z-7005-V1",
        "guidance": (
            "Use this for conveyors and feeders that run close to resonance on leaf springs, for example "
            "with a magnet or crank drive. If the base stands on soft mounts give its mass as the counter "
            "mass."
        ),
        "formulas_latex": [
            r"k = \frac{z\, E\, w\, t^3}{L^3}",
            r"m = \frac{m_1 m_2}{m_1 + m_2}, \quad n_0 = \frac{30}{\pi} \sqrt{\frac{k}{m}}, \quad r = \frac{n}{n_0}",
            r"\sigma = \frac{3\, E\, t\, a}{L^2}, \quad F = k\, a, \quad z_w = z \left( \frac{r}{r_w} \right)^2",
        ],
    },
    "mechanical/Z-7007": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7007-vibrating-conveyor-unbalance-drive",
        "featured_case": "Z-7007-V1",
        "guidance": (
            "Use this for vibrating conveyors, feeders and screens with vibrator motors on coil or rubber "
            "springs. Well above resonance the amplitude is the unbalance over the mass and hardly "
            "depends on the springs."
        ),
        "formulas_latex": [
            r"\omega = \frac{\pi n}{30}, \quad n_0 = \frac{30}{\pi} \sqrt{\frac{k}{m}}, \quad r = \frac{n}{n_0}, \quad F_0 = U \omega^2",
            r"a = \frac{U}{m} \cdot \frac{r^2}{\sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
            r"F_t = k\, a \sqrt{1 + (2 \zeta r)^2}, \quad T = \frac{F_t}{F_0}, \quad K = \frac{a\, \omega^2}{g}, \quad s_0 = \frac{m g}{k}",
        ],
    },
    "mechanical/Z-7008": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7008-crank-driven-trough",
        "featured_case": "Z-7008-V1",
        "guidance": (
            "Such troughs run a little below resonance, where the trough springs carry most of the "
            "inertia force and the rod only covers the losses. If the rod force is as large as mass times "
            "acceleration, the springs are wrong."
        ),
        "formulas_latex": [
            r"n_0 = \frac{30}{\pi} \sqrt{\frac{k + k_d}{m}}, \quad r = \frac{n}{n_0}",
            r"a = \frac{e\, k_d}{k + k_d} \cdot \frac{1}{\sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
            r"F_d = k_d \left| e - a\, e^{-i \psi} \right|, \quad \tan\psi = \frac{2 \zeta r}{1 - r^2}",
            r"P = \frac{\omega\, e\, k_d\, a \sin\psi}{2}, \quad T_{max} = \frac{e\, (F_d + k_d\, a \sin\psi)}{2}",
            r"T_0 = \frac{e^2\, k\, k_d}{2\, (k + k_d)}",
        ],
    },
    "mechanical/Z-7009": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7009-two-mass-vibrating-conveyor",
        "featured_case": "Z-7009-V1",
        "guidance": (
            "Below resonance added load lowers the natural frequency towards the working speed, so the "
            "stroke tends to grow with load, which holds the flow up. Above it the stroke falls. Keep "
            "some distance to resonance either way."
        ),
        "formulas_latex": [
            r"m_r = \frac{m_1 m_2}{m_1 + m_2}, \quad n_0 = \frac{30}{\pi} \sqrt{\frac{k}{m_r}}, \quad r = \frac{n}{n_0}",
            r"a_r = \frac{U}{m_2} \cdot \frac{r^2}{\sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
            r"a_1 = \frac{a_r\, k \sqrt{1 + (2 \zeta r)^2}}{m_1 \omega^2}",
            r"P_v = \frac{c\, \omega^2 a_r^2}{2}, \quad c = 2 \zeta \sqrt{k\, m_r}",
        ],
    },
    "mechanical/Z-7010": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7010-electromagnetic-feeder-gap-force",
        "featured_case": "Z-7010-V1",
        "guidance": (
            "Tune with the trough loaded as in service. Too small a gap lets the armature hammer on the "
            "core, too large a gap draws a high current. A heavier counter body lowers the stroke in the "
            "gap."
        ),
        "formulas_latex": [
            r"f = 2 f_N\ \text{or}\ f_N, \quad k = \frac{m_r}{1000} \left( \frac{2 \pi f}{r} \right)^2",
            r"m_r = \frac{m_1 m_2}{m_1 + m_2}, \quad a_r = a_1 \left( 1 + \frac{m_1}{m_2} \right)",
            r"F_1 = k\, a_r \sqrt{(1 - r^2)^2 + (2 \zeta r)^2}, \quad F_p = 2\, F_1",
            r"y_0 = \frac{F_1}{k}, \quad \delta = a_r + y_0 + s, \quad A = \frac{2 \cdot 10^4\, \mu_0 F_p}{B^2}",
        ],
    },
    "mechanical/Z-7012": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7012-vibrating-spiral-elevator-speed",
        "featured_case": "Z-7012-V1",
        "guidance": (
            "Slopes cost much speed, most of all while the material only slides. For spirals keep the "
            "slope small with a larger diameter and work with a throw number between about 1.5 and 3."
        ),
        "formulas_latex": [
            r"\Gamma = \frac{r\, \omega^2 \sin\beta}{g \cos\alpha}, \quad K = \frac{r\, \omega^2}{g}",
            r"\frac{dV}{d\tau} = \tan\beta \left[ -\frac{\pm\mu + \tan\alpha}{\Gamma} \pm \mu \sin\tau \right]",
            r"\sin\delta = \frac{1}{\Gamma}, \quad \sin\delta - \sin\varepsilon + (\varepsilon - \delta) \cos\delta - \frac{(\varepsilon - \delta)^2 \sin\delta}{2} = 0",
            r"|\Delta V| \le \mu \tan\beta \left[ \cos\varepsilon - \cos\delta + \frac{\varepsilon - \delta}{\Gamma} \right]",
            r"v_m = r\, \omega \cos\beta\, \overline{V}, \quad \tan\alpha = \frac{s_T}{2 \pi R}",
        ],
    },
    "mechanical/Z-7013": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7013-vibrating-trough-beam-stress",
        "featured_case": "Z-7013-V1",
        "guidance": (
            "Keep the bending frequency well above the working speed. A millimetre more amplitude in the "
            "middle also changes the flow of material there: uneven bed depth along the trough is an "
            "early sign."
        ),
        "formulas_latex": [
            r"n_1 = \frac{30\, \pi}{L^2} \sqrt{\frac{E I}{q}}, \quad r = \frac{n}{n_1}, \quad \lambda = \frac{\pi \sqrt{r}}{L}",
            r"a_m = \frac{a}{2} \left( \frac{1}{\cos(\lambda L / 2)} + \frac{1}{\cosh(\lambda L / 2)} \right)",
            r"M_d = \frac{E I \lambda^2 a}{2} \left( \frac{1}{\cos(\lambda L / 2)} - \frac{1}{\cosh(\lambda L / 2)} \right)",
            r"\sigma_a = \frac{M_d}{W}, \quad \sigma_m = \frac{q\, g L^2}{8\, W}, \quad \sigma_0 = \frac{q\, \omega^2 a L^2}{8\, W}",
        ],
    },
    "mechanical/Z-7103": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7103-rotary-table-feeder-flow",
        "featured_case": "Z-7103-V1",
        "guidance": (
            "Set the flow roughly with the height of the sleeve and finely with the plough. The outer "
            "ring gives little, so the first part of the plough travel changes the flow only slowly."
        ),
        "formulas_latex": [
            r"R_1 = \frac{D_s}{2} + \frac{h}{\tan\beta}",
            r"V = \frac{2 \pi \tan\beta}{10^6} \left[ \frac{R_1 (R_1^2 - r^2)}{2} - \frac{R_1^3 - r^3}{3} \right]",
            r"Q = 6 \cdot 10^{-5}\, V\, n\, \rho",
            r"n_{max} = \frac{30}{\pi} \sqrt{\frac{1000\, \mu g}{R_1}}",
        ],
    },
    "mechanical/Z-7105": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7105-rotary-feeder-capacity",
        "featured_case": "Z-7105-V1",
        "guidance": (
            "Use this for star feeders below bins and filters and for rotary valves that feed a pneumatic "
            "line. Size for the wanted flow with a cautious filling, then check the tip speed with the "
            "maker."
        ),
        "formulas_latex": [
            r"V_1 = L \left( \frac{\pi}{4} (D^2 - d^2) - z\, t\, \frac{D - d}{2} \right)",
            r"Q_V = 60\, \varphi\, V_1\, n_r, \quad Q_m = \rho\, Q_V, \quad Q_g = 60\, V_1\, n_r",
            r"u = \frac{\pi D n_r}{60}, \quad f = \frac{z\, n_r}{60}",
        ],
    },
    "mechanical/Z-7106": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7106-belt-feeder-gate-height",
        "featured_case": "Z-7106-V1",
        "guidance": (
            "Use this for belt and apron feeders below bins and in reclaim tunnels. Choose the gate for "
            "the lumps first, then the speed for the flow. Keep the skirts opening slightly in the "
            "direction of travel too."
        ),
        "formulas_latex": [
            r"Q_m = 3.6\, \rho\, \eta\, b\, h_g\, v_b, \quad m_G = \rho\, \eta\, b\, h_g",
            r"\tan\varepsilon = \frac{h_g - h_0}{L}",
            r"v_s = \eta\, v_b\, \frac{h_g - h_0}{L}",
        ],
    },
    "mechanical/Z-7107": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7107-weigh-feeder-belt-speed",
        "featured_case": "Z-7107-V1",
        "guidance": (
            "Set the gate so that the usual flow lies between half and four fifths of the highest speed. "
            "A thick, slow layer weighs better than a thin, fast one, because the same dirt on the belt "
            "then counts less."
        ),
        "formulas_latex": [
            r"q = \frac{k_f\, \rho\, b\, h}{10^6}, \quad v = \frac{Q}{3.6\, q}",
            r"Q_{min} = 3.6\, q\, v_{min}, \quad Q_{max} = 3.6\, q\, v_{max}",
            r"m_w = \frac{q\, L_w}{1000}, \quad e_0 = \frac{100\, m_0}{m_w}, \quad n = \frac{60000\, v}{\pi D}",
        ],
    },
    "mechanical/Z-7201": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7201-hopper-load-on-feeder",
        "featured_case": "Z-7201-V1",
        "guidance": (
            "Use this for the strength of a feeder and its start. The first start after filling an empty "
            "bin is the worst case; leaving a cushion of material in the hopper avoids it. Get the "
            "surcharge height from a silo pressure calculation."
        ),
        "formulas_latex": [
            r"p = \frac{\gamma B}{2 (j-1) \tan\alpha} + \left( \gamma h_s - \frac{\gamma D}{2 (j-1) \tan\alpha} \right) \left( \frac{B}{D} \right)^{j}",
            r"j_f = (m+1) \left( k_h \left( 1 + \frac{\tan\varphi_w}{\tan\alpha} \right) - 1 \right)",
            r"k_h = \frac{2 (1 + \sin\delta \cos 2\eta)}{2 - \sin\delta\, (1 + \cos 2(\alpha + \eta))}",
            r"2\eta = \varphi_w + \arcsin \frac{\sin\varphi_w}{\sin\delta}",
            r"Q_i = p_i A_o, \quad Q_f = (m+1)(1+\sin\delta)\, p\, A_o",
        ],
    },
    "mechanical/Z-7202": {
        "group": "vibrating-conveyors-feeders",
        "slug": "z-7202-belt-feeder-pull-power",
        "featured_case": "Z-7202-V1",
        "guidance": (
            "Use this after the hopper load on the feeder is known. The motor must manage the first start "
            "with the high load. If the belt needs more friction than it has, open the outlet more "
            "towards the gate, which raises the release angle."
        ),
        "formulas_latex": [
            r"\mu_E = \frac{\sin\delta \cos\psi - \sin\psi}{\cos(\theta+\psi) + \sin\delta \sin(\theta+\psi)}, \quad F_s = \mu_E\, Q",
            r"F_k = \mu_s K_v \left( (2N + W) \frac{y_h}{B} + \rho g L_e y_e^2 \right), \quad N = Q \cos\theta",
            r"F_h = (W + W_e) \sin\theta, \quad F_b = \mu_b \left( N + (W + W_e + g\, m_G L_B) \cos\theta \right)",
            r"P = \frac{F v}{\eta}, \quad \mu_{min} = \frac{F_s + F_k + F_h + F_a}{N + (W + W_e) \cos\theta}",
        ],
    },
    "mechanical/Z-8001": {
        "group": "pneumatic-conveying",
        "slug": "z-8001-pneumatic-conveying-air-flow",
        "featured_case": "Z-8001-V1",
        "guidance": (
            "Use this at the start of a pneumatic conveying design. The speed is lowest where the "
            "material enters, since the pressure is highest there in a pressure line. Enter absolute "
            "pressures: gauge pressure plus the outside pressure."
        ),
        "formulas_latex": [
            r"\mu = \frac{Q_s}{Q_g}, \quad \rho_g = \frac{p_1}{R\, T}",
            r"Q_g = \rho_g\, v\, \frac{\pi D^2}{4}",
            r"v_2 = v_1\, \frac{p_1}{p_2}, \quad V_a = \frac{Q_g R\, T_a}{p_a}",
        ],
    },
    "mechanical/Z-8004": {
        "group": "pneumatic-conveying",
        "slug": "z-8004-saltation-velocity-rizk",
        "featured_case": "Z-8004-V1",
        "guidance": (
            "Use this for granules in dilute phase, at the place with the highest pressure, where the air "
            "is slowest. Then choose an air speed safely above the result and check it with tests on the "
            "real material."
        ),
        "formulas_latex": [
            r"\mu = \frac{1}{10^{\delta}} \left( \frac{v_s}{\sqrt{g D}} \right)^{\kappa}",
            r"\kappa = 1.1\, d_p + 2.5, \quad \delta = 1.44\, d_p + 1.96",
            r"\mu = \frac{Q_s}{\rho_g\, v\, \pi D^2/4}",
        ],
    },
    "mechanical/Z-8102": {
        "group": "pneumatic-conveying",
        "slug": "z-8102-dilute-phase-pressure-drop",
        "featured_case": "Z-8102-V1",
        "guidance": (
            "Use this for one section of a dilute phase line. Start at the end with the known pressure "
            "and go backwards. Count the acceleration once behind the feeder and again behind bends where "
            "the material has slowed down."
        ),
        "formulas_latex": [
            r"p_L = \lambda \frac{L}{D} \frac{\rho_g v^2}{2}, \quad p_Z = \mu\, \lambda_Z \frac{L}{D} \frac{\rho_g v^2}{2}",
            r"p_B = z\, \mu\, \rho_g\, v\, c\, v, \quad p_H = \frac{\mu\, \rho_g\, g\, H}{c}",
            r"p_K = n\, B\, (1 + \mu) \frac{\rho_g v^2}{2}",
        ],
    },
    "mechanical/Z-8108": {
        "group": "pneumatic-conveying",
        "slug": "z-8108-stepped-conveying-pipe",
        "featured_case": "Z-8108-V1",
        "guidance": (
            "Use this for long or high pressure lines, where the expanding air gets so fast that it wears "
            "the pipe and breaks the material. Put the step a little behind the place where the step "
            "pressure is reached."
        ),
        "formulas_latex": [
            r"v = \frac{4\, Q_g R\, T}{\pi D^2 p}",
            r"p_{12} = \frac{4\, Q_g R\, T}{\pi D_2^2\, v_m}",
            r"v_{12} = v_m \left( \frac{D_2}{D_1} \right)^2",
        ],
    },
    "mechanical/Z-8206": {
        "group": "pneumatic-conveying",
        "slug": "z-8206-blow-tank-size-cycle",
        "featured_case": "Z-8206-V1",
        "guidance": (
            "Use this to choose between a small tank with short cycles and a large one. The shorter the "
            "cycle, the more the idle time counts and the faster the tank must empty. The pipe is sized "
            "for the flow while conveying, not for the mean."
        ),
        "formulas_latex": [
            r"m_b = \rho\, \varphi\, V, \quad t_c = \frac{n\, m_b}{Q_m}",
            r"t_f = t_c - t_0, \quad Q_1 = \frac{m_b}{t_f}",
            r"t_c = \frac{t_0}{1 - Q_m/(n\, Q_c)}",
        ],
    },
    "mechanical/Z-8207": {
        "group": "pneumatic-conveying",
        "slug": "z-8207-blow-tank-air-receiver",
        "featured_case": "Z-8207-V1",
        "guidance": (
            "Use this after the size and cycle of the tank are fixed. The loading is that of the "
            "conveying air alone, from tests or the maker. A wider pressure band makes the receiver "
            "smaller but costs compressor power."
        ),
        "formulas_latex": [
            r"V_p = \left( V - \frac{m_b}{\rho_p} \right) \frac{p_c - p_a}{p_a}, \quad V_r = \frac{m_b}{\rho_p} \frac{p_c}{p_a}",
            r"V_c = \frac{m_b R\, T_a}{\mu\, p_a}, \quad V_b = V_p + V_c + V_r",
            r"V_k = \frac{V_b}{t_c}, \quad V_s = V_b \left( 1 - \frac{t_d}{t_c} \right) \frac{p_a}{p_h - p_l}",
        ],
    },
    "mechanical/Z-8303": {
        "group": "pneumatic-conveying",
        "slug": "z-8303-venturi-feeder-throat-pressure",
        "featured_case": "Z-8303-V1",
        "guidance": (
            "Venturi feeders have no moving parts but waste air pressure: they suit short lines with a "
            "small back pressure and a low loading. Above some tens of mbar a rotary valve uses much less "
            "power."
        ),
        "formulas_latex": [
            r"v_t = \sqrt{v_2^2 + \frac{2 (100\, p_2 + p_S)}{\rho_L\, \eta_D}}",
            r"p_S = \mu_S\, \rho_L\, k_S\, v_2^2",
            r"d_t = D \sqrt{\frac{v_2}{v_t}}, \quad p_1 = \frac{\rho_L v_t^2}{200\, \eta_N}",
            r"P_B = \frac{V_L\, p_1}{36000\, \eta_B}",
        ],
    },
    "mechanical/Z-8309": {
        "group": "pneumatic-conveying",
        "slug": "z-8309-conveying-line-purge-time",
        "featured_case": "Z-8309-V1",
        "guidance": (
            "Always blow the pipe empty before a diverter valve turns: material in the valve jams it, and "
            "a full line may not start again. Place the diverter near the feeder and use separate lines "
            "if changes are frequent."
        ),
        "formulas_latex": [
            r"v(x) = \frac{v_1 p_1}{p(x)}, \quad p(x)^2 = p_1^2 - (p_1^2 - p_2^2) \frac{x}{L}",
            r"t_g = \frac{2\, L (p_1^2 + p_1 p_2 + p_2^2)}{3\, k_S\, v_1 p_1 (p_1 + p_2)}",
            r"m_h = \frac{M_S\, t_g}{3600}, \quad t_p = k_t t_g, \quad v_m = \frac{L}{k_S t_g}",
            r"V_p = \frac{t_p\, v_1 p_1}{1.013} \cdot \frac{\pi D^2}{4 \cdot 10^6}",
            r"M_m = M_S \left( 1 - \frac{n_h (t_p + t_v)}{3600} \right)",
        ],
    },
    "mechanical/Z-9001": {
        "group": "chutes-stockpiles",
        "slug": "z-9001-conical-stockpile",
        "featured_case": "Z-9001-V1",
        "guidance": (
            "Use this for piles below a fixed belt end or a truck dump, and to turn a survey height into "
            "tonnes. For a long pile use mechanical/Z-9002, for what flows out by itself "
            "mechanical/Z-9003."
        ),
        "formulas_latex": [
            r"H = \frac{D}{2} \tan\alpha, \quad V = \frac{\pi D^2 H}{12}",
            r"M = \rho V, \quad A_g = \frac{\pi D^2}{4}, \quad A_s = \frac{A_g}{\cos\alpha}",
            r"p = \rho\, g\, H",
        ],
    },
    "mechanical/Z-9002": {
        "group": "chutes-stockpiles",
        "slug": "z-9002-windrow-radial-stockpile",
        "featured_case": "Z-9002-V1",
        "guidance": (
            "Use this for windrows below a tripper or travelling stacker and for the curved piles of "
            "radial stackers. With a ridge of length 0 the result is a cone. For a pile that surrounds a "
            "slewing stacker use 360 deg."
        ),
        "formulas_latex": [
            r"B = \frac{2 H}{\tan\alpha}, \quad L_r = L \;\text{or}\; r\,\psi",
            r"V = \frac{B H}{2} L_r + \frac{\pi B^2 H}{12}",
            r"A_g = B L_r + \frac{\pi B^2}{4}, \quad M = \rho V",
            r"\psi = 360^\circ: \quad V = \pi\, r\, B H, \quad A_g = 2 \pi r B",
        ],
    },
    "mechanical/Z-9003": {
        "group": "chutes-stockpiles",
        "slug": "z-9003-stockpile-live-capacity",
        "featured_case": "Z-9003-V1",
        "guidance": (
            "Use this for surge piles in front of mills and plants with a reclaim tunnel. With equal "
            "angles one opening in the middle draws only a quarter of the pile. More openings help up to "
            "a point; try number and spacing."
        ),
        "formulas_latex": [
            r"V_l = \int \max\left( 0,\; H - \rho_0 \tan\alpha - \tan\beta\, \min_i \rho_i \right) dA",
            r"n = 1: \quad \lambda = \left( \frac{\tan\alpha}{\tan\alpha + \tan\beta} \right)^2",
            r"D_c = \frac{2 H}{\tan\alpha + \tan\beta}, \quad M = \rho\, \frac{\pi H^3}{3 \tan^2\alpha}",
        ],
    },
    "mechanical/Z-9005": {
        "group": "stockyard-machines",
        "slug": "z-9005-stacker-speed-layers",
        "featured_case": "Z-9005-V1",
        "guidance": (
            "Use this to set the travel speed of a blending yard. Twice the speed gives twice the layers, "
            "but only about 30 % less scatter. Look at the drive and wear of the stacker before you ask "
            "for many hundred layers."
        ),
        "formulas_latex": [
            r"m_1 = \frac{Q}{0.06\, v_s}, \quad N = \frac{A\, \rho}{m_1}",
            r"v_w = \frac{N_w\, Q}{0.06\, A\, \rho}",
            r"\sigma_{out} = \frac{\sigma_{in}}{\sqrt{N}}",
        ],
    },
    "mechanical/Z-9007": {
        "group": "stockyard-machines",
        "slug": "z-9007-bucket-wheel-capacity-digging",
        "featured_case": "Z-9007-V1",
        "guidance": (
            "Use this for a first look at a reclaimer or for the loads on its boom. If the flow is "
            "limited by a controller, take that limit for the loads instead. The cutting speed must leave "
            "the buckets time to empty at the top."
        ),
        "formulas_latex": [
            r"z_s = z\, n, \quad Q_n = 0.06\, V_b\, z_s, \quad Q_d = k_f\, Q_n",
            r"F_u = \frac{P\, \eta - P_h}{v_c}, \quad P_h = \frac{Q_d\, \rho\, g\, h}{3.6 \cdot 10^6}",
            r"F_s = 0.3\, F_u, \quad v_c = \frac{\pi D n}{60}",
            r"m_w = \frac{z\, V_b\, \rho}{4000}, \quad m_i = 0.05\, \rho \frac{\pi D^2}{4}",
        ],
    },
    "mechanical/Z-9012": {
        "group": "stockyard-machines",
        "slug": "z-9012-stacker-reclaimer-stability",
        "featured_case": "Z-9012-V1",
        "guidance": (
            "Check every tipping axis and boom position. Long booms tip forward when the boom belt is "
            "full and dirty, and backward when it is empty with the ballast behind. Out of operation, the "
            "storm along the rails usually decides on the clamps."
        ),
        "formulas_latex": [
            r"M_s = G_m\, f, \quad M_k = P_V\, a + P_H\, h",
            r"\nu_k = \frac{M_s}{M_k} \ge 1.5,\ 1.3,\ 1.2",
            r"F_h = [0.14\, k_b + \mu (1 - k_b)]\, G_m \cos\alpha + 0.25\, F_c, \quad \mu = 0.01,\ 0.015",
            r"\nu_d = \frac{F_h}{W + G_m \sin\alpha} \ge 1.3,\ 1.2",
        ],
    },
    "mechanical/Z-9101": {
        "group": "conveyor-structures",
        "slug": "z-9101-conveyor-stringer-bending",
        "featured_case": "Z-9101-V1",
        "guidance": (
            "Use this for the stand spacing of a floor mounted conveyor. The stress is mostly low and the "
            "deflection decides, because a bent stringer lets the belt wander. For a bridge between "
            "trestles use the gallery loads instead."
        ),
        "formulas_latex": [
            r"P_o = \frac{g}{2} \{ [\gamma (q_B + q_G) + k_i\, q_G]\, a_o + m_o \}, \quad P_u = \frac{g}{2} (\gamma\, q_B\, a_u + m_u)",
            r"M = M(P_o) + M(P_u) + \frac{q_s\, g\, L^2}{8}, \quad \sigma_b = \frac{M}{W}",
            r"f = \sum \frac{P\, b\, (3 L^2 - 4 b^2)}{48\, E I} + \frac{5\, q_s\, g\, L^4}{384\, E I}",
        ],
    },
    "mechanical/Z-9102": {
        "group": "conveyor-structures",
        "slug": "z-9102-conveyor-stand-post-strength",
        "featured_case": "Z-9102-V1",
        "guidance": (
            "The Indian code asks to count belt, load, idlers, stringers, decks, the stand itself and its "
            "cables. High stands should be braced: a swaying post has only a quarter of the buckling "
            "load."
        ),
        "formulas_latex": [
            r"N_{1,2} = \frac{V + g\, m_S / 1000}{2} \pm \frac{W h_W}{b}\ \text{(braced)}, \quad \pm \frac{W (h_W - h)}{b}\ \text{(swaying)}",
            r"L_k = h\ \text{or}\ 2 h, \quad N_E = \frac{\pi^2 E I}{100\, L_k^2}",
            r"M = \frac{W h}{2}\, k_s, \quad k_s = \frac{1}{1 - \dfrac{N_1 + N_2}{2 N_E}}",
            r"\sigma = \frac{10\, N_1}{A} + \frac{1000\, M}{W_y}, \quad D = \frac{W \sqrt{b^2 + h^2}}{b}",
        ],
    },
    "mechanical/Z-9103": {
        "group": "conveyor-structures",
        "slug": "z-9103-conveyor-head-frame-forces",
        "featured_case": "Z-9103-V1",
        "guidance": (
            "Use this for foundations and anchor bolts. The long rear leg of a common head frame slopes "
            "towards the tail so that the resultant falls between the feet. Uplift at the front feet "
            "shows that it does not."
        ),
        "formulas_latex": [
            r"H = \varphi_d (T_1 \cos\delta_1 + T_2 \cos\delta_2), \quad V = \varphi_d (T_1 \sin\delta_1 + T_2 \sin\delta_2 + m_p\, g)",
            r"N_f = \frac{1}{2} \left( \frac{V x}{a} - \frac{H h}{a} + \frac{m_f\, g}{2} \right)",
            r"N_r = \frac{1}{2} \left( \frac{V (a - x)}{a} + \frac{H h}{a} + \frac{m_f\, g}{2} \right)",
        ],
    },
    "mechanical/Z-9104": {
        "group": "conveyor-structures",
        "slug": "z-9104-conveyor-gallery-loads",
        "featured_case": "Z-9104-V1",
        "guidance": (
            "Use this for a first size of a conveyor bridge. For a truss, the moment over its depth gives "
            "the chord force. National load codes may ask for other walkway and roof loads: put them in "
            "place of the defaults."
        ),
        "formulas_latex": [
            r"q_c = \gamma\, g\, (q_B + q_G), \quad q_i = k_i\, g\, q_G",
            r"q = g_d + q_c + q_i + p_s\, b_s + p_w\, b_w + p_r",
            r"M = \frac{q L^2}{8}, \quad V = \frac{q L}{2}, \quad R_t = [q - (1 - k_t)\, q_w]\, L",
            r"I_n = \frac{5\, q\, n_f\, L^3}{384\, E}",
        ],
    },
    "mechanical/Z-9106": {
        "group": "conveyor-structures",
        "slug": "z-9106-belt-wind-lift",
        "featured_case": "Z-9106-V1",
        "guidance": (
            "Use this for open conveyors on bridges and in ports. Light textile belts lift at winds that "
            "occur every year. A belt left loaded in a storm is much safer than an empty one."
        ),
        "formulas_latex": [
            r"p_w = \frac{\rho_a v_w^2}{2}, \quad f_L = c_L\, p_w\, B, \quad f_G = (q_B + q_G)\, g \cos\delta",
            r"v_L = \sqrt{\frac{2\, f_G}{\rho_a\, c_L\, B}}, \quad v_T = \frac{v_L}{\sqrt{1 + 2 e}}",
            r"f_H = f_L \left( \frac{1}{2} + e \right) - \frac{f_G}{2} \ge 0, \quad f_W = c_f\, p_w\, h_g",
        ],
    },
    "mechanical/Z-9201": {
        "group": "conveyor-structures",
        "slug": "z-9201-emergency-pull-cord",
        "featured_case": "Z-9201-V1",
        "guidance": (
            "Use this to plan the spacing of switches and eyes along a belt. A wide eye spacing needs a "
            "long pull but a small force. The stopping distance shows whether a person near a nip point "
            "is safe after the trip."
        ),
        "formulas_latex": [
            r"y = \frac{1}{2} \sqrt{(s_e + x_s)^2 - s_e^2}",
            r"F_h = \frac{4\, T_c\, y}{s_e + x_s}",
            r"L_{max} = \frac{x_s}{a\, dT}",
            r"s_b = v\, t_r + \frac{v^2}{2\, a_b}",
        ],
    },
    "mechanical/Z-9203": {
        "group": "conveyor-structures",
        "slug": "z-9203-belt-run-back-speed",
        "featured_case": "Z-9203-V1",
        "guidance": (
            "The result shows why a holdback must never fail: even modest lifts give many times the "
            "normal speed. The time to the trip speed tells how fast a second brake must act."
        ),
        "formulas_latex": [
            r"F_0 = \frac{g\, [q_G H - f L (q_B + q_G)]}{1000}, \quad a_0 = \frac{F_0}{m_0 + q_G L / 1000}",
            r"\frac{v^2(x)}{2} = \int_0^x \frac{N(s)}{m(s)}\, ds",
            r"N(x) = g\, q_G (L - x) \left( \frac{H}{L} - f \right) - g f q_B L, \quad m(x) = 1000\, m_0 + q_G (L - x)",
            r"x_m = L - \frac{f\, q_B L}{q_G (H/L - f)}",
        ],
    },
    "mechanical/Z-9205": {
        "group": "conveyor-structures",
        "slug": "z-9205-transfer-point-water-spray",
        "featured_case": "Z-9205-V1",
        "guidance": (
            "Spray where the material turns over, at the feed or at the head pulley, so that the water "
            "mixes in. Remember that every tonne sold or burned carries this water with it."
        ),
        "formulas_latex": [
            r"q = \frac{1000\, Q\, (w_2 - w_1)}{60\, (1 - w_2)}",
            r"w = \frac{Q\, w_1 + 0.06\, q}{Q + 0.06\, q}, \quad Q_w = Q + 0.06\, q",
            r"q_n = q_r \sqrt{\frac{p}{p_r}}, \quad n = \left\lceil \frac{q}{q_n} \right\rceil",
        ],
    },
}
