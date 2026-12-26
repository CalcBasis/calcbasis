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
            "flow of a conveyor from the yearly tonnage."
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
    "belt-conveyor-parts": {
        "name": "Belt conveyor parts and transfer points",
        "name_zh": "带式输送机部件与转载点",
        "description": ("Discharge from the head pulley and the other parts and transfer points of a belt conveyor."),
    },
}

CONVEYING_SYMBOLS = {
    "e_μφ": r"e^{\mu \varphi}",
}

CONVEYING = {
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
}
