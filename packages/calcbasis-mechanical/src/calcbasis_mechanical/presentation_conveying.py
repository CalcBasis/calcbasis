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
}
