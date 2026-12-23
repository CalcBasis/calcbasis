"""Catalog presentation of evaporation, crystallization, drying and extraction (IDs D-1xxx to D-6xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

UNITOPS_GROUPS = {
    "humid-air": {
        "name": "Humid air",
        "name_zh": "湿空气",
        "description": (
            "State of humid air from two properties, vapour pressure of water over liquid and ice, and "
            "the processes of air in dryers and air conditioning: heating, cooling with condensation, "
            "mixing, evaporative cooling and humidification."
        ),
    },
    "evaporators": {
        "name": "Evaporators",
        "name_zh": "蒸发",
        "description": (
            "Boiling points of solutions, single effect evaporators with steam and heating surface, "
            "temperatures and estimates for several effects, and flash evaporation."
        ),
    },
    "crystallization": {
        "name": "Crystallization",
        "name_zh": "结晶",
        "description": (
            "Yield of cooling and evaporative crystallization also for hydrates, supersaturation, crystal "
            "size and volume of mixed crystallizers, and their heat balance."
        ),
    },
    "drying": {
        "name": "Drying",
        "name_zh": "干燥",
        "description": (
            "Moisture on wet and dry basis, drying rate and time, drying by diffusion, air flow and heat "
            "of dryers, and their efficiency."
        ),
    },
    "extraction-leaching": {
        "name": "Extraction and leaching",
        "name_zh": "萃取与浸取",
        "description": (
            "Mixture point and lever rule, single stage, crosscurrent and countercurrent liquid-liquid "
            "extraction, and the leaching and washing of solids."
        ),
    },
}

UNITOPS_SYMBOLS = {
    "φ_g": r"\varphi_g",
    "t_wg": r"t_{wg}",
    "t_dg": r"t_{dg}",
    "W_g": r"W_g",
    "p_v": r"p_v",
    "c_h": r"c_h",
    "ρ_v": r"\rho_v",
    "φ_1": r"\varphi_1",
    "t_w1": r"t_{w1}",
    "φ_2g": r"\varphi_{2g}",
    "t_2g": r"t_{2g}",
    "G": r"G",
    "φ_2": r"\varphi_2",
    "ε_s": r"\varepsilon_s",
    "t_w2": r"t_{w2}",
    "t_3": r"t_3",
    "W_3": r"W_3",
    "φ_3": r"\varphi_3",
    "t_w3": r"t_{w3}",
    "G_3": r"G_3",
    "Q_3": r"Q_3",
    "q_g": r"q_g",
    "t_d1": r"t_{d1}",
    "x_s": r"x_s",
    "m_g": r"m_g",
    "W_2g": r"W_{2g}",
    "ΔX": r"\Delta X",
    "y_m": r"y_m",
    "m_v": r"m_v",
    "m_2": r"m_2",
    "t_s2": r"t_{s2}",
    "Δt_b": r"\Delta t_b",
    "m_d": r"m_d",
    "a_wg": r"a_{wg}",
    "x": r"x",
    "a_w": r"a_w",
    "Δt_r": r"\Delta t_r",
    "t_h": r"t_h",
    "t_m": r"t_m",
    "Δt_m": r"\Delta t_m",
    "p_m": r"p_m",
    "Δt_e": r"\Delta t_e",
    "x_h": r"x_h",
    "x_F": r"x_F",
    "x_P": r"x_P",
    "t_F": r"t_F",
    "c_F": r"c_F",
    "p_S": r"p_S",
    "x_l": r"x_l",
    "t_S": r"t_S",
    "q_F": r"q_F",
    "e_s": r"e_s",
    "g_v": r"g_v",
    "U_n": r"U_n",
    "t_C": r"t_C",
    "b_4": r"b_4",
    "b_5": r"b_5",
    "Δt_g": r"\Delta t_g",
    "Δt_u": r"\Delta t_u",
    "Δt_1": r"\Delta t_1",
    "t_v1": r"t_{v1}",
    "Δt_2": r"\Delta t_2",
    "t_v2": r"t_{v2}",
    "Δt_3": r"\Delta t_3",
    "t_v3": r"t_{v3}",
    "Δt_4": r"\Delta t_4",
    "t_4": r"t_4",
    "t_v4": r"t_{v4}",
    "Δt_5": r"\Delta t_5",
    "t_5": r"t_5",
    "t_v5": r"t_{v5}",
    "q_A": r"q_A",
    "V_1": r"V_1",
    "q_C": r"q_C",
    "Δt_n": r"\Delta t_n",
    "t_v": r"t_v",
    "x_L": r"x_L",
    "q_v": r"q_v",
    "X_F": r"X_F",
    "C": r"C",
    "y": r"y",
    "x_c": r"x_c",
    "W_0": r"W_0",
    "k_s": r"k_s",
    "l_S": r"l_S",
    "Δμ": r"\Delta \mu",
    "B_0g": r"B_{0g}",
    "n_0g": r"n_{0g}",
    "M_Tg": r"M_{Tg}",
    "k_a": r"k_a",
    "L_D": r"L_D",
    "B_0": r"B_0",
    "N_T": r"N_T",
    "M_T": r"M_T",
    "φ_c": r"\varphi_c",
    "t_P": r"t_P",
    "φ_a": r"\varphi_a",
    "t_wa": r"t_{wa}",
    "u": r"u",
    "X_c": r"X_c",
    "X_e": r"X_e",
    "t_c": r"t_c",
    "X": r"X",
    "MR": r"MR",
    "Fo": r"Fo",
    "t_d2": r"t_{d2}",
    "e_h": r"e_h",
    "E_p": r"E_p",
    "x_S": r"x_S",
    "z_S": r"z_S",
    "x_R": r"x_R",
    "x_E": r"x_E",
    "x_M": r"x_M",
    "z_M": r"z_M",
    "f_E": r"f_E",
    "Y_S": r"Y_S",
    "N_g": r"N_g",
    "X_Rg": r"X_{Rg}",
    "X_R": r"X_R",
    "y_e": r"y_e",
    "E_f": r"E_f",
    "Y_1": r"Y_1",
    "Y_m": r"Y_m",
    "X_s": r"X_s",
    "X_i": r"X_i",
    "N_x": r"N_x",
    "Y_E": r"Y_E",
    "r_S": r"r_S",
    "m_F": r"m_F",
    "y_S": r"y_S",
    "k_h": r"k_h",
    "y_V": r"y_V",
    "y_1": r"y_1",
    "y_L": r"y_L",
}

UNITOPS = {
    "mechanical/D-1001": {
        "group": "humid-air",
        "slug": "d-1001-humid-air-state",
        "featured_case": "D-1001-V1",
        "guidance": (
            "Use this wherever a chart of humid air would be read: dryers, cooling towers, air "
            "conditioning, condensation. Give the temperature and one more property. For the processes "
            "between two states see mechanical/D-1008, mechanical/D-1009 and mechanical/D-1004."
        ),
        "formulas_latex": [
            r"p_v = \varphi\, p_s(t) \ \text{or} \ p_s(t_d)",
            r"W = \frac{0.621945\, p_v}{p_u - p_v}, \quad W_s = \frac{0.621945\, p_s(t)}{p_u - p_s(t)}",
            r"\begin{gathered} W = \frac{(2501 - 2.326\, t_w)\, W_s(t_w) - 1.006\, (t - t_w)}{2501 + 1.86\, t - 4.186\, t_w} \\ \text{over ice:} \ 2830 - 0.24\, t_w \ \text{and} \ 2830 + 1.86\, t - 2.1\, t_w \end{gathered}",
            r"h = 1.006\, t + W (2501 + 1.86\, t), \quad c_h = 1.006 + 1.86\, W",
            r"v = \frac{0.287042\, (t + 273.15)(1 + 1.607858\, W)}{p_u}, \quad \rho = \frac{1 + W}{v}",
            r"p_u = 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559} \ \text{from the altitude}",
        ],
    },
    "mechanical/D-1002": {
        "group": "humid-air",
        "slug": "d-1002-water-vapor-pressure",
        "featured_case": "D-1002-V1",
        "guidance": (
            "Use this for the pressure at which water boils or condenses between -100 and 200 °C, for dew "
            "points, and for the greatest humidity of a gas. For steam and its enthalpy use "
            "mechanical/P-123."
        ),
        "formulas_latex": [
            r"\begin{gathered} \ln(1000\, p_s) = -\frac{5800.2206}{T} + 1.3914993 - 0.048640239\, T + 4.1764768 \cdot 10^{-5}\, T^2 \\ - 1.4452093 \cdot 10^{-8}\, T^3 + 6.5459673 \ln T \quad \text{(liquid)}, \quad T = t_s + 273.15 \end{gathered}",
            r"\begin{gathered} \ln(1000\, p_s) = -\frac{5674.5359}{T} + 6.3925247 - 0.009677843\, T + 6.2215701 \cdot 10^{-7}\, T^2 \\ + 2.0747825 \cdot 10^{-9}\, T^3 - 9.484024 \cdot 10^{-13}\, T^4 + 4.1635019 \ln T \quad \text{(ice)} \end{gathered}",
            r"\rho_v = \frac{0.621945\, p_s}{0.287042\, T}",
            r"s_p = \frac{d p_s}{d t}",
            r"W_s = \frac{0.621945\, p_s}{p - p_s}",
        ],
    },
    "mechanical/D-1004": {
        "group": "humid-air",
        "slug": "d-1004-evaporative-cooling",
        "featured_case": "D-1004-V1",
        "guidance": (
            "Use this for pad coolers, spray chambers and for air that dries a wet material without other "
            "heat. The wet bulb temperature is the limit. When the water is much warmer or colder than "
            "that use mechanical/D-1010."
        ),
        "formulas_latex": [
            r"W(t) = \frac{(2501 - 2.326\, t_s)\, W_s - 1.006\, (t - t_s)}{2501 + 1.86\, t - 4.186\, t_s}",
            r"t_s: \ W(t_1) = W_1",
            r"W_2 = W(t_2), \ \text{or} \ t_2 \ \text{from} \ \varphi(t_2, W_2) = \varphi_2",
            r"\Delta W = W_2 - W_1",
            r"\varepsilon_s = \frac{t_1 - t_2}{t_1 - t_s}",
            r"m_w = G_a\, \Delta W, \quad G_a = \frac{Q}{v_1}",
        ],
    },
    "mechanical/D-1007": {
        "group": "humid-air",
        "slug": "d-1007-air-mixing",
        "featured_case": "D-1007-V1",
        "guidance": (
            "Use this for outdoor air mixed with return air, for the recirculation of a dryer and for "
            "plumes. If fog appears, heat one of the streams first or mix less of the cold one."
        ),
        "formulas_latex": [
            r"G_i = \frac{Q_i}{v_i}, \quad x_2 = \frac{G_2}{G_1 + G_2}",
            r"W_m = W_1 + x_2 (W_2 - W_1), \quad h_3 = h_1 + x_2 (h_2 - h_1)",
            r"t_3 = \frac{h_3 - 2501\, W_m}{1.006 + 1.86\, W_m}, \quad W_3 = W_m \ \text{(no fog)}",
            r"h_3 = h(t_3, W_s(t_3)) + (W_m - W_s(t_3)) \cdot 4.186\, t_3, \quad W_3 = W_s(t_3) \ \text{(fog)}",
            r"m_f = G_3 (W_m - W_3), \quad G_3 = G_1 + G_2",
            r"Q_3 = G_3\, v_3",
        ],
    },
    "mechanical/D-1008": {
        "group": "humid-air",
        "slug": "d-1008-air-heating",
        "featured_case": "D-1008-V1",
        "guidance": (
            "Use this for the air heater of a dryer or of a ventilation system. The water content stays "
            "the same while the relative humidity falls sharply, which is why warm air dries. The dryer "
            "itself is in mechanical/D-4101."
        ),
        "formulas_latex": [
            r"G_a = \frac{Q}{v_1}",
            r"\Delta h = (1.006 + 1.86\, W)(t_2 - t_1)",
            r"q = \frac{G_a\, \Delta h}{3600}",
            r"\varphi_2 = \frac{p\, W}{(0.621945 + W)\, p_s(t_2)}",
            r"Q_2 = G_a\, v_2",
        ],
    },
    "mechanical/D-1009": {
        "group": "humid-air",
        "slug": "d-1009-air-cooling-dehumidification",
        "featured_case": "D-1009-V1",
        "guidance": (
            "Use this for cooling coils, condensers in closed drying loops and air dryers by cooling. "
            "Leave the outlet humidity out for saturated air; a real coil leaves somewhat drier air for "
            "the same temperature."
        ),
        "formulas_latex": [
            r"G_a = \frac{Q}{v_1}",
            r"W_2 = \min[W_1, W_s(t_2)], \ \text{or from} \ \varphi_2",
            r"m_w = G_a (W_1 - W_2)",
            r"q = \frac{G_a [h_1 - h_2 - (W_1 - W_2) \cdot 4.186\, t_2]}{3600}",
            r"q_s = \frac{G_a (1.006 + 1.86\, W_1)(t_1 - t_2)}{3600}, \quad q_l = q - q_s",
            r"x_s = \frac{q_s}{q}",
        ],
    },
    "mechanical/D-1010": {
        "group": "humid-air",
        "slug": "d-1010-air-humidification",
        "featured_case": "D-1010-V1",
        "guidance": (
            "Use this for steam humidifiers, atomizers and spray nozzles that evaporate completely. Steam "
            "hardly changes the temperature, water cools the air. Without another heat source the limit "
            "is in mechanical/D-1004."
        ),
        "formulas_latex": [
            r"h_l = 4.186\, t_l \ \text{(water)}, \ \text{saturated steam at} \ t_l \ \text{(steam)}",
            r"h_2 = h_1 + (W_2 - W_1)\, h_l",
            r"t_2 = \frac{h_2 - 2501\, W_2}{1.006 + 1.86\, W_2}",
            r"m_w = G_a (W_2 - W_1), \quad G_a = \frac{Q}{v_1}",
            r"\varphi_2 = \frac{p\, W_2}{(0.621945 + W_2)\, p_s(t_2)}",
        ],
    },
    "mechanical/D-1101": {
        "group": "drying",
        "slug": "d-1101-moisture-basis",
        "featured_case": "D-1101-V1",
        "guidance": (
            "Use this first when a moisture is quoted without its basis or when a balance is needed: 80 % "
            "on wet basis is 400 % on dry basis. Drying times in mechanical/D-4004 and mechanical/D-4006 "
            "use the dry basis."
        ),
        "formulas_latex": [
            r"X = \frac{x}{1 - x}, \quad x = \frac{X}{1 + X}",
            r"m_s = \frac{m}{1 + X_1}, \quad m_w = m - m_s",
            r"\Delta X = X_1 - X_2, \quad y_m = \frac{\Delta X}{1 + X_1}",
            r"m_v = m_s\, \Delta X, \quad m_2 = m_s (1 + X_2)",
        ],
    },
    "mechanical/D-1203": {
        "group": "evaporators",
        "slug": "d-1203-duhring-rule",
        "featured_case": "D-1203-V1",
        "guidance": (
            "Use this when the boiling point of a solution is known at two pressures, for example from a "
            "data sheet, and is needed at a third. If only the water activity is known use "
            "mechanical/D-1204."
        ),
        "formulas_latex": [
            r"m_d = \frac{t_{s2} - t_{s1}}{t_{w2} - t_{w1}}",
            r"t_0 = t_{s1} - m_d\, t_{w1}",
            r"t_s = t_0 + m_d\, t_w, \quad t_w: \ \text{boiling point of water at} \ p",
            r"\Delta t_b = t_s - t_w",
        ],
    },
    "mechanical/D-1204": {
        "group": "evaporators",
        "slug": "d-1204-boiling-point-rise",
        "featured_case": "D-1204-V1",
        "guidance": (
            "Use this for the boiling point rise that an evaporator loses from its temperature "
            "difference. A measured water activity is best; the estimate from the mole fraction holds for "
            "dilute solutions."
        ),
        "formulas_latex": [
            r"n_s = \frac{i\, x}{M_s}, \quad n_w = \frac{1 - x}{18.015}",
            r"a_w = \frac{n_w}{n_w + n_s}, \ \text{or as given}",
            r"a_w\, p_s(t_s) = p, \quad p_s(t_w) = p",
            r"\Delta t_b = t_s - t_w",
            r"\Delta t_r = -\frac{R\, (t_w + 273.15)^2 \ln a_w}{18.015\, r}",
        ],
    },
    "mechanical/D-1205": {
        "group": "evaporators",
        "slug": "d-1205-static-head-boiling-rise",
        "featured_case": "D-1205-V1",
        "guidance": (
            "Use this for evaporators with a deep pool or long tubes, above all under vacuum, where a "
            "metre of liquid counts most. The boiling point rise by the solute comes from "
            "mechanical/D-1204."
        ),
        "formulas_latex": [
            r"p_b = p_0 + \frac{\rho\, (1 - \varepsilon) \cdot 9.80665\, H}{1000}, \quad p_m = \frac{p_0 + p_b}{2}",
            r"t_1 = t_{sat}(p_0) + \Delta t_b",
            r"t_m = t_{sat}(p_m) + \Delta t_b, \quad t_b = t_{sat}(p_b) + \Delta t_b",
            r"\Delta t_m = t_m - t_1, \quad \Delta t_h = t_b - t_1",
            r"\Delta t_e = t_h - t_m, \quad x_h = \frac{\Delta t_m}{t_h - t_1}",
        ],
    },
    "mechanical/D-2001": {
        "group": "evaporators",
        "slug": "d-2001-single-effect-evaporator",
        "featured_case": "D-2001-V1",
        "guidance": (
            "Use this for the size and the steam of one evaporator body, or to find the heat transfer "
            "coefficient of one that runs. For several bodies start with mechanical/D-2106 and split the "
            "temperatures with mechanical/D-2101."
        ),
        "formulas_latex": [
            r"L = \frac{F\, x_F}{x_P}, \quad V = F - L",
            r"t_1 = t_{sat}(p_1) + \Delta t_b, \quad t_S = t_{sat}(p_S), \quad \Delta t = t_S - t_1",
            r"q_F = \frac{F\, c_F (t_1 - t_F)}{3.6 \cdot 10^6}",
            r"q = q_F + \frac{V [h_v(t_1, p_1) - h_w(t_1)]}{3600}",
            r"S = \frac{3600\, q}{(1 - x_l)\, r(t_S)}, \quad e_s = \frac{V}{S}",
            r"A = \frac{1000\, q}{U\, \Delta t}, \quad g_v = \frac{V}{A}, \quad x_A = \frac{A}{A_g}",
            r"U_n = \frac{1000\, q}{A_g\, \Delta t}",
        ],
    },
    "mechanical/D-2101": {
        "group": "evaporators",
        "slug": "d-2101-multiple-effect-temperatures",
        "featured_case": "D-2101-V1",
        "guidance": (
            "Use this for the first round of a multiple effect design with equal areas. Then make the "
            "heat balance of each effect with mechanical/D-2001 and shift the temperatures until the "
            "areas agree."
        ),
        "formulas_latex": [
            r"\Delta t_g = t_S - t_C, \quad \Delta t_u = \Delta t_g - \sum b_i",
            r"\Delta t_i = \Delta t_u\, \frac{1 / U_i}{\sum 1 / U_j}",
            r"t_1 = t_S - \Delta t_1, \quad t_i = t_{v,i-1} - \Delta t_i",
            r"t_{vi} = t_i - b_i",
            r"q_A = \frac{\Delta t_u}{1000 \sum 1 / U_j}",
        ],
    },
    "mechanical/D-2106": {
        "group": "evaporators",
        "slug": "d-2106-multiple-effect-estimate",
        "featured_case": "D-2106-V1",
        "guidance": (
            "Use this to compare numbers of effects: steam falls while the heating surface grows. With "
            "the prices of steam and surface it shows the range worth a closer design."
        ),
        "formulas_latex": [
            r"V = F \left( 1 - \frac{x_F}{x_P} \right), \quad L = F - V, \quad V_1 = \frac{V}{n}",
            r"e_s = n\, e_1, \quad S = \frac{V}{e_s}",
            r"\Delta t_1 = \frac{t_S - t_C - \Delta t_b}{n}",
            r"A_1 = \frac{V_1\, r(t_m)}{3.6\, U\, \Delta t_1}, \quad t_m = \frac{t_S + t_C}{2}, \quad A = n A_1",
            r"q_C = \frac{V_1\, r(t_C)}{3600}",
        ],
    },
    "mechanical/D-2201": {
        "group": "evaporators",
        "slug": "d-2201-single-stage-flash",
        "featured_case": "D-2201-V1",
        "guidance": (
            "Use this for brine, liquor or condensate that enters a vessel at lower pressure, and for one "
            "stage of a flash evaporator. For the size of a flash tank for condensate see "
            "mechanical/S-2304."
        ),
        "formulas_latex": [
            r"t_v = t_{sat}(p), \quad t_1 = t_v + \Delta t_b + \Delta t_n, \quad \Delta t = t_F - t_1",
            r"f_v = \frac{c_F\, \Delta t}{1000 [h_v(t_1, p) - h_w(t_1)]}",
            r"V = F f_v, \quad L = F - V",
            r"k_c = \frac{1}{1 - f_v}, \quad x_L = k_c\, x_F",
            r"q_v = \frac{V\, r(t_v)}{3600}",
        ],
    },
    "mechanical/D-3001": {
        "group": "crystallization",
        "slug": "d-3001-crystal-yield",
        "featured_case": "D-3001-V1",
        "guidance": (
            "Use this for the greatest yield of a batch or a continuous crystallizer. Take the solubility "
            "per kg of water at the final temperature. For a hydrate give the salt without its water. The "
            "heat follows in mechanical/D-3301."
        ),
        "formulas_latex": [
            r"m_s = F x_F, \quad x_F = \frac{X_F}{1 + X_F}",
            r"R_h = 1 + \frac{18.015\, n_h}{M_s}",
            r"m_f = F - m_s - W",
            r"C = \frac{R_h (m_s - s\, m_f)}{1 - s (R_h - 1)}",
            r"L = m_s + m_f - C, \quad y = \frac{C}{R_h m_s}",
            r"m_w = m_f - C \left( 1 - \frac{1}{R_h} \right), \quad x_c = \frac{C}{C + L}",
            r"W_0 = F - m_s - \frac{m_s}{s}",
        ],
    },
    "mechanical/D-3006": {
        "group": "crystallization",
        "slug": "d-3006-solution-supersaturation",
        "featured_case": "D-3006-V1",
        "guidance": (
            "Use this to turn a measured concentration into the driving force that nucleation and growth "
            "depend on, and to see how far below its saturation temperature a solution stands."
        ),
        "formulas_latex": [
            r"\Delta c = c - c_s",
            r"S = \frac{c}{c_s}, \quad \sigma = S - 1, \quad l_S = \ln S",
            r"\Delta t_u = \frac{\Delta c}{k_s}",
            r"\Delta \mu = \frac{\nu R\, (t + 273.15) \ln S}{1000}",
        ],
    },
    "mechanical/D-3201": {
        "group": "crystallization",
        "slug": "d-3201-msmpr-crystallizer",
        "featured_case": "D-3201-V1",
        "guidance": (
            "Use this to see how growth, nucleation and residence time set the crystal size, or to find "
            "both rates from a sieve test. A longer residence time makes larger crystals only as far as "
            "the growth rate does not fall with it."
        ),
        "formulas_latex": [
            r"n(L) = n_0\, e^{-L / (G \tau)}, \quad n_0 = \frac{B_0}{G}",
            r"L_D = 3\, G \tau, \quad L_m = 4\, G \tau",
            r"\begin{gathered} M_L = 1 - \left( 1 + x + \frac{x^2}{2} + \frac{x^3}{6} \right) e^{-x}, \quad x = \frac{L}{G \tau} \\ L_{50} = 3.672\, G \tau \end{gathered}",
            r"N_T = n_0\, G \tau, \quad A_T = 2\, k_a n_0 (G \tau)^3",
            r"M_T = 6\, \rho_c k_v n_0 (G \tau)^4, \quad \varphi_c = \frac{M_T}{\rho_c}",
            r"Q = \frac{P}{M_T}, \quad V = Q\, \tau",
        ],
    },
    "mechanical/D-3301": {
        "group": "crystallization",
        "slug": "d-3301-crystallizer-heat-duty",
        "featured_case": "D-3301-V1",
        "guidance": (
            "Use this for the cooler of a cooling crystallizer, the heater of an evaporative one, or the "
            "vapour of a vacuum crystallizer. The crystals come from mechanical/D-3001 with the same "
            "evaporation."
        ),
        "formulas_latex": [
            r"q_F = \frac{F\, c_F (t_F - t_P)}{3.6 \cdot 10^6}",
            r"q_c = \frac{C\, h_c}{3600}, \quad q_v = \frac{W\, r(t_P)}{3600}",
            r"q = q_F + q_c + P - q_v",
            r"W_a = \frac{3600\, (q_F + q_c + P)}{r(t_P)}",
        ],
    },
    "mechanical/D-4001": {
        "group": "drying",
        "slug": "d-4001-constant-rate-drying",
        "featured_case": "D-4001-V1",
        "guidance": (
            "Use this for the first part of drying, when the surface is still wet: tray dryers, sheets, "
            "films. The rate goes into mechanical/D-4004 for the time. A measured rate is better whenever "
            "there is one."
        ),
        "formulas_latex": [
            r"G = \frac{3600\, u\, (1 + W_a)}{v_a}",
            r"h_c = 0.0204\, G^{0.8} \ \text{or as given}",
            r"t_s = t_w(t_a, W_a), \quad r_s = r(t_s)",
            r"R_c = \frac{3.6\, h_c (t_a - t_s)}{r_s}, \quad q_A = \frac{h_c (t_a - t_s)}{1000}",
            r"m_w = R_c A",
        ],
    },
    "mechanical/D-4004": {
        "group": "drying",
        "slug": "d-4004-drying-time",
        "featured_case": "D-4004-V1",
        "guidance": (
            "Use this for batch drying in constant air when the critical and the equilibrium moisture are "
            "known from a test. All moistures are per dry solid: convert them with mechanical/D-1101. The "
            "last percent take the most time."
        ),
        "formulas_latex": [
            r"q_s = \frac{m_s}{A}",
            r"t_c = \frac{q_s (X_1 - X_c)}{R_c}, \quad \text{with } X_2 \text{ for } X_c \text{ if } X_2 > X_c",
            r"\begin{gathered} t_f = \frac{q_s (X_c - X_e)}{R_c} \ln \frac{X_c - X_e}{X_2 - X_e} \\ \text{with } X_1 - X_e \text{ in the numerator of the logarithm if } X_1 < X_c \end{gathered}",
            r"t = t_c + t_f",
            r"R_2 = R_c\, \frac{X_2 - X_e}{X_c - X_e} \le R_c",
            r"R_m = \frac{q_s (X_1 - X_2)}{t}, \quad m_v = m_s (X_1 - X_2)",
        ],
    },
    "mechanical/D-4006": {
        "group": "drying",
        "slug": "d-4006-diffusion-drying-time",
        "featured_case": "D-4006-V1",
        "guidance": (
            "Use this for dense materials that dry from the inside: wood, pasta, clay, grain. Half the "
            "thickness dries in a quarter of the time. With a wet surface at the start add the constant "
            "rate period of mechanical/D-4004."
        ),
        "formulas_latex": [
            r"MR = \frac{X - X_e}{X_1 - X_e}, \quad Fo = \frac{D\, t}{L^2}",
            r"MR = \sum_{k=1}^{\infty} \frac{8}{(2k - 1)^2 \pi^2}\, e^{-(2k - 1)^2 \pi^2 Fo / 4} \quad \text{(slab)}",
            r"MR = \sum_{k=1}^{\infty} \frac{4}{\beta_k^2}\, e^{-\beta_k^2 Fo}, \quad J_0(\beta_k) = 0 \quad \text{(cylinder)}",
            r"MR = \sum_{k=1}^{\infty} \frac{6}{k^2 \pi^2}\, e^{-k^2 \pi^2 Fo} \quad \text{(sphere)}",
        ],
    },
    "mechanical/D-4101": {
        "group": "drying",
        "slug": "d-4101-dryer-mass-heat-balance",
        "featured_case": "D-4101-V1",
        "guidance": (
            "Use this for the air, the fan and the heater of any dryer that works with hot air. Hotter "
            "inlet air and a colder outlet save heat, until the outlet air comes close to its dew point. "
            "A dryer that runs is judged with mechanical/D-4102."
        ),
        "formulas_latex": [
            r"\begin{gathered} m_s = F (1 - x_1), \quad X_i = \frac{x_i}{1 - x_i} \\ m_v = m_s (X_1 - X_2), \quad P = F - m_v \end{gathered}",
            r"q_v = \frac{m_v (2501 + 1.86\, t_2 - 4.186\, t_F)}{3600}",
            r"q_s = \frac{m_s (c_s / 1000 + 4.186\, X_2)(t_P - t_F)}{3600}",
            r"G_a = \frac{3600\, (q_v + q_s + q_l)}{(1.006 + 1.86\, W_1)(t_1 - t_2)}",
            r"W_2 = W_1 + \frac{m_v}{G_a}",
            r"Q_1 = G_a v_1, \quad Q_2 = G_a v_2",
            r"\begin{gathered} q_h = \frac{G_a (1.006 + 1.86\, W_1)(t_1 - t_0)}{3600} \\ e_h = \frac{3600\, q_h}{m_v}, \quad \eta = \frac{q_v}{q_h} \end{gathered}",
        ],
    },
    "mechanical/D-4102": {
        "group": "drying",
        "slug": "d-4102-dryer-efficiency",
        "featured_case": "D-4102-V1",
        "guidance": (
            "Use this to judge a dryer from its meters: steam or fuel, water removed and air "
            "temperatures. Compare the heat per kg of water with the latent heat, about 2300 to 2500 "
            "kJ/kg, to see what is lost."
        ),
        "formulas_latex": [
            r"E_v = m_v\, r(t_v)",
            r"\eta_v = \frac{E_v}{E}, \quad \eta_t = \frac{E_v + E_p}{E}",
            r"e_h = \frac{E}{m_v}",
            r"\eta_a = \frac{t_1 - t_2}{t_1 - t_0}",
        ],
    },
    "mechanical/D-5002": {
        "group": "extraction-leaching",
        "slug": "d-5002-mixing-point-lever-rule",
        "featured_case": "D-5002-V1",
        "guidance": (
            "Use this to place a mixture in a ternary diagram and to split it into its two layers. For "
            "the solvents that hardly dissolve in the feed the simpler stages of mechanical/D-5102 are "
            "enough."
        ),
        "formulas_latex": [
            r"M = F + S",
            r"x_M = \frac{F x_F + S x_S}{M}, \quad z_M = \frac{F z_F + S z_S}{M}",
            r"f_E = \frac{x_M - x_R}{x_E - x_R}, \quad \text{with } z_M \text{ if the solvent is given}",
            r"E = f_E M, \quad R = M - E",
        ],
    },
    "mechanical/D-5102": {
        "group": "extraction-leaching",
        "slug": "d-5102-crosscurrent-extraction",
        "featured_case": "D-5102-V1",
        "guidance": (
            "Use this for extractions in a funnel or a stirred vessel, repeated with fresh solvent. "
            "Several small portions extract more than one large one. In counterflow the same solvent does "
            "still more: mechanical/D-5103."
        ),
        "formulas_latex": [
            r"E_f = \frac{K S_1}{F_c}, \quad X_0 = \frac{Y_S}{K}",
            r"X_R = X_0 + \frac{X_F - X_0}{(1 + E_f)^N}",
            r"N = \frac{\ln [(X_F - X_0) / (X_{Rg} - X_0)]}{\ln (1 + E_f)}, \ \text{rounded up}",
            r"S_t = N S_1, \quad y_e = \frac{X_F - X_R}{X_F}",
            r"Y_1 = K \left( X_0 + \frac{X_F - X_0}{1 + E_f} \right), \quad Y_m = Y_S + \frac{F_c (X_F - X_R)}{S_t}",
            r"X_s = X_0 + \frac{X_F - X_0}{1 + N E_f}, \quad X_i = X_0 + (X_F - X_0)\, e^{-N E_f}",
        ],
    },
    "mechanical/D-5103": {
        "group": "extraction-leaching",
        "slug": "d-5103-countercurrent-extraction-stages",
        "featured_case": "D-5103-V1",
        "guidance": (
            "Use this for columns and mixer-settler trains with a solvent that hardly dissolves in the "
            "feed. Start near 1.5 times the least solvent and see how the stages fall. For gas absorption "
            "the same relation is in mechanical/S-4108."
        ),
        "formulas_latex": [
            r"E_f = \frac{K S_c}{F_c}, \quad X_0 = \frac{Y_S}{K}",
            r"\begin{gathered} N = \frac{\ln \left[ \frac{X_F - X_0}{X_R - X_0} \left( 1 - \frac{1}{E_f} \right) + \frac{1}{E_f} \right]}{\ln E_f} \\ E_f = 1: \ N = \frac{X_F - X_R}{X_R - X_0} \end{gathered}",
            r"X_R = X_0 + \frac{(X_F - X_0)(E_f - 1)}{E_f^{N + 1} - 1} \ \text{if } N_g \text{ is given}",
            r"m_e = F_c (X_F - X_R), \quad Y_E = Y_S + \frac{m_e}{S_c}, \quad y_e = \frac{X_F - X_R}{X_F}",
            r"S_{min} = \frac{F_c}{K}\, \frac{X_F - X_R}{X_F - X_0}, \quad r_S = \frac{S_c}{S_{min}}",
        ],
    },
    "mechanical/D-6001": {
        "group": "extraction-leaching",
        "slug": "d-6001-single-stage-leaching",
        "featured_case": "D-6001-V1",
        "guidance": (
            "Use this for oil from seeds, sugar, ores and for washing a salt out of a filter cake. What "
            "matters most is how much solution the drained solids keep: drain or press well before adding "
            "more solvent."
        ),
        "formulas_latex": [
            r"B = m_F (1 - x_A - x_L), \quad L = k_h B",
            r"T_1 = m_F (x_A + x_L) + S, \quad y_1 = \frac{m_F x_A + S y_S}{T_1}",
            r"y_i = \frac{L\, y_{i-1} + S y_S}{L + S}, \ i = 2 \ldots N; \quad y_L = y_N",
            r"V = T_1 - L + (N - 1) S, \quad S_t = N S",
            r"y_V = \frac{(T_1 - L)\, y_1 + S \sum_{i=2}^{N} y_i}{V}",
            r"m_r = L\, y_L, \quad \eta_A = 1 - \frac{m_r}{m_F x_A}",
        ],
    },
}
