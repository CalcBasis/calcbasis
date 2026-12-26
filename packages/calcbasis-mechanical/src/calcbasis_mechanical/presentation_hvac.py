"""Catalog presentation of heating, ventilation, air conditioning and cooling towers (IDs N-1xxx to N-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

HVAC_GROUPS = {
    "thermal-comfort": {
        "name": "Thermal comfort and heat stress",
        "name_zh": "热舒适与热应激",
        "description": (
            "Predicted mean vote and percentage dissatisfied after ISO 7730, mean radiant and operative "
            "temperature, adaptive comfort of buildings without cooling, draughts, local discomfort by "
            "floors, ceilings and walls, wet bulb globe temperature and heat index."
        ),
    },
    "air-conditioning-processes": {
        "name": "Air conditioning processes",
        "name_zh": "空气处理过程",
        "description": (
            "Supply air for the loads of a room, apparatus dew point and bypass factor of cooling coils, "
            "and systems with return air, fresh air and reheat."
        ),
    },
    "cooling-towers": {
        "name": "Cooling towers",
        "name_zh": "冷却塔",
        "description": (
            "Range, approach and effectiveness, Merkel number, air flow and fill height of counterflow "
            "towers, cold water at other weather, load or fan speed, evaporation, cycles of "
            "concentration, blowdown and make-up water."
        ),
    },
}

HVAC_SYMBOLS = {
    "PMV": r"PMV",
    "PPD": r"PPD",
    "t_cl": r"t_{cl}",
    "v_ar": r"v_{ar}",
    "t_rm": r"t_{rm}",
    "t_L1": r"t_{L1}",
    "t_U1": r"t_{U1}",
    "t_L2": r"t_{L2}",
    "t_U2": r"t_{U2}",
    "t_L3": r"t_{L3}",
    "t_U3": r"t_{U3}",
    "Δt_v": r"\Delta t_v",
    "DR_a": r"DR_a",
    "PD_v": r"PD_v",
    "PD_F": r"PD_F",
    "PD_r": r"PD_r",
    "PD": r"PD",
    "WBGT": r"WBGT",
    "WBGT_m": r"WBGT_m",
    "t_HI": r"t_{HI}",
    "n_H": r"n_H",
    "t_sg": r"t_{sg}",
    "RSHF": r"RSHF",
    "t_ADP": r"t_{ADP}",
    "t_Dg": r"t_{Dg}",
    "X_g": r"X_g",
    "CSHF": r"CSHF",
    "m_og": r"m_{og}",
    "t_cg": r"t_{cg}",
    "Q_cs": r"Q_{cs}",
    "Q_cl": r"Q_{cl}",
    "t_wb": r"t_{wb}",
    "Δh_m": r"\Delta h_m",
    "Δh_a": r"\Delta h_a",
    "h_La": r"h_{La}",
    "T_hg": r"T_{hg}",
}

HVAC = {
    "mechanical/N-1101": {
        "group": "thermal-comfort",
        "slug": "n-1101-pmv-ppd",
        "featured_case": "N-1101-V1",
        "guidance": (
            "Use this for offices, homes and other moderate rooms, with one mean velocity and "
            "temperature. ISO 7730:1984 recommended votes between −0.5 and +0.5, where at most 10 % are "
            "dissatisfied. Clothing and activity count as much as the temperature, so try the values of "
            "light and warm clothes."
        ),
        "formulas_latex": [
            r"M = 58.15 \, M_t, \quad I_{cl} = 0.155 \, I_c, \quad H = M - W",
            r"f_{cl} = 1 + 1.29 \, I_{cl} \ (I_{cl} \le 0.078), \quad f_{cl} = 1.05 + 0.645 \, I_{cl} \ (I_{cl} > 0.078)",
            r"h_c = \max \left( 2.38 |t_{cl} - t_a|^{0.25}, \ 12.1 \sqrt{v_{ar}} \right)",
            r"\begin{gathered} R_c = 3.96 \cdot 10^{-8} f_{cl} [(t_{cl} + 273)^4 - (t_r + 273)^4] \\ C_c = f_{cl} h_c (t_{cl} - t_a) \end{gathered}",
            r"t_{cl} = 35.7 - 0.028 H - I_{cl} (R_c + C_c)",
            r"E_s = 3.05 \cdot 10^{-3} (5733 - 6.99 H - p_a) + \max [0.42 (H - 58.15), 0]",
            r"E_b = 1.7 \cdot 10^{-5} M (5867 - p_a) + 0.0014 M (34 - t_a)",
            r"S = H - E_s - E_b - R_c - C_c",
            r"PMV = (0.303 \, e^{-0.036 M} + 0.028) S",
            r"PPD = 100 - 95 \exp (-0.03353 \, PMV^4 - 0.2179 \, PMV^2)",
        ],
    },
    "mechanical/N-1102": {
        "group": "thermal-comfort",
        "slug": "n-1102-mean-radiant-temperature",
        "featured_case": "N-1102-V1",
        "guidance": (
            "Use this to turn the reading of a black globe into the radiant temperature that comfort and "
            "heat stress need. Wait until the reading is steady and measure the velocity at the globe. "
            "The result goes into mechanical/N-1101 or mechanical/N-1104."
        ),
        "formulas_latex": [
            r"h_n = 1.4 \left( \frac{|t_g - t_a|}{D_g} \right)^{0.25}",
            r"h_f = \frac{6.3 \, v_a^{0.6}}{D_g^{0.4}}",
            r"h_g = \max (h_n, h_f)",
            r"t_r = \left[ (t_g + 273.15)^4 + \frac{h_g (t_g - t_a)}{\varepsilon_g \sigma} \right]^{0.25} - 273.15",
            r"\Delta t_r = t_r - t_g",
        ],
    },
    "mechanical/N-1104": {
        "group": "thermal-comfort",
        "slug": "n-1104-operative-temperature",
        "featured_case": "N-1104-V1",
        "guidance": (
            "Use this when a rule gives its limits as operative temperature, or to compare a room with "
            "cold walls and warm air with one that has the same temperature all over. The steps are those "
            "of ISO 7730."
        ),
        "formulas_latex": [
            r"t_o = A_w t_a + (1 - A_w) t_r",
            r"\begin{gathered} A_w = 0.5 \ (v_a < 0.2), \quad A_w = 0.6 \ (0.2 \le v_a < 0.6) \\ A_w = 0.7 \ (0.6 \le v_a \le 1.0 \ \text{m/s}) \quad \text{(weights)} \end{gathered}",
            r"A_w = \frac{\sqrt{10 v_a}}{1 + \sqrt{10 v_a}} \quad \text{(root)}",
            r"A_w = \frac{h_c}{h_c + h_r} \quad \text{(coefficients)}",
            r"\Delta t_o = t_o - t_a",
        ],
    },
    "mechanical/N-1106": {
        "group": "thermal-comfort",
        "slug": "n-1106-adaptive-comfort",
        "featured_case": "N-1106-V1",
        "guidance": (
            "Use this for buildings with windows that open and no cooling, to see whether they get too "
            "hot in summer. Put the daily means of the last week into the table, yesterday first. For "
            "cooled rooms use mechanical/N-1101."
        ),
        "formulas_latex": [
            r"t_m = \frac{\sum \alpha_r^{i-1} t_{di}}{\sum \alpha_r^{i-1}} \quad \text{or} \quad t_m = t_{rm}",
            r"\begin{gathered} t_n = 0.31 \, t_m + 17.8 \quad \text{(ASHRAE 55)} \\ t_n = 0.33 \, t_m + 18.8 \quad \text{(EN 16798-1)} \\ t_n = 0.534 \, t_m + 12.9 \quad \text{(Humphreys)} \end{gathered}",
            r"\begin{gathered} t_L = t_n - 2.5, \ t_n - 3.5 \quad \text{(ASHRAE 55)} \\ t_L = t_n - 3, \ t_n - 4, \ t_n - 5 \quad \text{(EN 16798-1)} \end{gathered}",
            r"\begin{gathered} t_U = t_n + 2.5 + \Delta t_v, \ t_n + 3.5 + \Delta t_v \quad \text{(ASHRAE 55)} \\ t_U = t_n + 2 + \Delta t_v, \ t_n + 3 + \Delta t_v, \ t_n + 4 + \Delta t_v \quad \text{(EN 16798-1)} \end{gathered}",
            r"\Delta t_v = 1.2 \ (0.6 \ \text{m/s}), \ 1.8 \ (0.9 \ \text{m/s}), \ 2.2 \ \text{K} \ (1.2 \ \text{m/s}), \quad t_o \ge 25 \, ^\circ\text{C}",
            r"\Delta t_n = t_o - t_n",
        ],
    },
    "mechanical/N-1108": {
        "group": "thermal-comfort",
        "slug": "n-1108-draught-rate",
        "featured_case": "N-1108-V1",
        "guidance": (
            "Use this at desks near air outlets, windows and doors, with the velocity at the neck. Give "
            "the share you accept to get the highest velocity. Colder and more unsteady air is felt "
            "sooner."
        ),
        "formulas_latex": [
            r"DR = \frac{(34 - t_a)(v - 0.05)^{0.62} (0.37 \, v \cdot 100 \, T_u + 3.14)}{100} \le 1",
            r"v = \max (v_a, \ 0.05 \ \text{m/s})",
            r"DR(v_m) = DR_a",
        ],
    },
    "mechanical/N-1109": {
        "group": "thermal-comfort",
        "slug": "n-1109-local-discomfort",
        "featured_case": "N-1109-V1",
        "guidance": (
            "Use this after the room as a whole is comfortable, for floor heating, heated or cooled "
            "ceilings, large windows and displacement ventilation. Give only the values that matter; the "
            "largest share decides."
        ),
        "formulas_latex": [
            r"PD_v = \frac{100}{1 + \exp (5.76 - 0.856 \, \Delta t_h)}",
            r"PD_F = 100 - 94 \exp (-1.387 + 0.118 \, t_F - 0.0025 \, t_F^2)",
            r"PD_r = \frac{100}{1 + \exp (2.84 - 0.174 \, \Delta t_p)} - 5.5 \quad \text{(warm ceiling, } \Delta t_p < 23 \ \text{K)}",
            r"PD_r = \frac{100}{1 + \exp (6.61 - 0.345 \, \Delta t_p)} \quad \text{(cool wall, } \Delta t_p < 15 \ \text{K)}",
            r"PD_r = \frac{100}{1 + \exp (9.93 - 0.50 \, \Delta t_p)} \quad \text{(cool ceiling, } \Delta t_p < 15 \ \text{K)}",
            r"PD_r = \frac{100}{1 + \exp (3.72 - 0.052 \, \Delta t_p)} - 3.5 \quad \text{(warm wall, } \Delta t_p < 35 \ \text{K)}",
            r"PD = \max (PD_v, PD_F, PD_r)",
        ],
    },
    "mechanical/N-1110": {
        "group": "thermal-comfort",
        "slug": "n-1110-wet-bulb-globe-temperature",
        "featured_case": "N-1110-V1",
        "guidance": (
            "Use this for work in foundries, laundries, greenhouses and outdoors in summer. Weight the "
            "places by the minutes spent there. The limit depends on how hard the work is and comes from "
            "the rule that applies to you."
        ),
        "formulas_latex": [
            r"WBGT_i = 0.7 \, t_{nw} + 0.3 \, t_g \quad \text{(no sun)}",
            r"WBGT_i = 0.7 \, t_{nw} + 0.2 \, t_g + 0.1 \, t_a \quad \text{(sun)}",
            r"WBGT = \frac{\sum w_i \, WBGT_i}{\sum w_i}",
            r"\Delta t_l = t_{lim} - WBGT",
        ],
    },
    "mechanical/N-1111": {
        "group": "thermal-comfort",
        "slug": "n-1111-heat-index",
        "featured_case": "N-1111-V1",
        "guidance": (
            "Use this to say how hot a humid day feels to people in the shade, for warnings and events. "
            "It is not made for work or sport: there use mechanical/N-1110."
        ),
        "formulas_latex": [
            r"F = 1.8 \, t_a + 32, \quad R = 100 \, RH",
            r"HI = 1.1 F - 10.3 + 0.047 R \quad \text{(when this is below 79)}",
            r"\begin{gathered} HI = -42.379 + 2.04901523 F + 10.14333127 R - 0.22475541 F R \\ {} - 6.83783 \cdot 10^{-3} F^2 - 5.481717 \cdot 10^{-2} R^2 + 1.22874 \cdot 10^{-3} F^2 R \\ {} + 8.5282 \cdot 10^{-4} F R^2 - 1.99 \cdot 10^{-6} F^2 R^2 \end{gathered}",
            r"HI - \frac{13 - R}{4} \sqrt{\frac{17 - |F - 95|}{17}} \quad (R \le 13, \ 80 \le F \le 112)",
            r"HI + 0.02 (R - 85)(87 - F) \quad (R > 85, \ 80 \le F \le 87)",
            r"t_{HI} = \frac{HI - 32}{1.8}",
        ],
    },
    "mechanical/N-5001": {
        "group": "air-conditioning-processes",
        "slug": "n-5001-supply-air-state",
        "featured_case": "N-5001-V1",
        "guidance": (
            "Use this first in the design of an air conditioning system, room by room. Take the peak "
            "sensible load and the latent load of the same hour. When the warning for reheat appears, "
            "choose a warmer room line, dry the air further or go to mechanical/N-5004."
        ),
        "formulas_latex": [
            r"c_p = 1.006 + 1.86 \, W_i",
            r"m_s = \frac{Q_s}{c_p (t_i - t_s)}, \quad t_s = t_i - \Delta t_s",
            r"W_s = W_i - \frac{Q_l}{2501 \, m_s}, \quad Q_l = 2501 \, m_w",
            r"h = 1.006 \, t + W (2501 + 1.86 \, t)",
            r"RSHF = \frac{Q_s}{Q_s + Q_l}, \quad \varepsilon_h = \frac{Q_s + Q_l}{m_w}",
            r"V_s = m_s v_s",
            r"W_{sat}(t_{ADP}) = W_i - \frac{(W_i - W_s)(t_i - t_{ADP})}{t_i - t_s}",
        ],
    },
    "mechanical/N-5003": {
        "group": "air-conditioning-processes",
        "slug": "n-5003-coil-bypass-factor",
        "featured_case": "N-5003-V1",
        "guidance": (
            "Use this to judge a cooling coil from measured air, or to find the air behind a coil with a "
            "known bypass factor. The load of the coil with its condensate is in mechanical/D-1009."
        ),
        "formulas_latex": [
            r"X = \frac{t_2 - t_D}{t_1 - t_D}, \quad \beta_c = 1 - X",
            r"W_2 = W_D + X (W_1 - W_D), \quad W_D = W_{sat}(t_D)",
            r"W_{sat}(t_D) = W_1 - \frac{(W_1 - W_2)(t_1 - t_D)}{t_1 - t_2}",
            r"\Delta h = h_1 - h_2",
            r"CSHF = \frac{(1.006 + 1.86 \, W_1)(t_1 - t_2)}{\Delta h}",
        ],
    },
    "mechanical/N-5004": {
        "group": "air-conditioning-processes",
        "slug": "n-5004-mixed-air-cooling-load",
        "featured_case": "N-5004-V1",
        "guidance": (
            "Use this to size the cooling coil of an air handling unit with return and fresh air in "
            "summer. Leave out the coil outlet temperature when there is no reheat. The bypass factor in "
            "the result has to fit the coil you buy."
        ),
        "formulas_latex": [
            r"m_s = \frac{Q_s}{(1.006 + 1.86 \, W_i)(t_i - t_s)}, \quad W_s = W_i - \frac{Q_l}{2501 \, m_s}",
            r"m_o = x_o m_s",
            r"h_m = x_o h_o + (1 - x_o) h_i, \quad W_m = x_o W_o + (1 - x_o) W_i",
            r"Q_c = m_s (h_m - h_c), \quad W_c = W_s",
            r"Q_{cl} = 2501 \, m_s (W_m - W_s), \quad Q_{cs} = Q_c - Q_{cl}, \quad CSHF = \frac{Q_{cs}}{Q_c}",
            r"Q_r = m_s (h_i - h_s), \quad Q_o = m_o (h_o - h_i), \quad Q_h = m_s (h_s - h_c)",
            r"Q_c = Q_r + Q_o + Q_h",
            r"W_{sat}(t_D) = W_m - \frac{(W_m - W_s)(t_m - t_D)}{t_m - t_c}, \quad X = \frac{t_c - t_D}{t_m - t_D}",
        ],
    },
    "mechanical/N-9001": {
        "group": "cooling-towers",
        "slug": "n-9001-tower-range-approach",
        "featured_case": "N-9001-V1",
        "guidance": (
            "Use this for the duty of a tower and to compare readings on site. The smaller the approach, "
            "the larger the tower: it grows without limit towards the wet bulb temperature. For the size "
            "of the fill go on to mechanical/N-9002."
        ),
        "formulas_latex": [
            r"R_w = T_h - T_c",
            r"A_w = T_c - t_{wb}",
            r"\eta_t = \frac{R_w}{R_w + A_w}",
            r"Q = 4.186 \, L R_w",
        ],
    },
    "mechanical/N-9002": {
        "group": "cooling-towers",
        "slug": "n-9002-merkel-number",
        "featured_case": "N-9002-V1",
        "guidance": (
            "Use this to say how hard a cooling task is, or to rate a tower from a test. A fill is large "
            "enough when its own characteristic at the same ratio of water to air is at least this "
            "number."
        ),
        "formulas_latex": [
            r"h_2 = h_1 + 4.186 \, \lambda (T_h - T_c)",
            r"h(T) = h_1 + 4.186 \, \lambda (T - T_c)",
            r"M_e = \int_{T_c}^{T_h} \frac{4.186 \, dT}{h_s(T) - h(T)}",
            r"\begin{gathered} M_4 = \frac{4.186 (T_h - T_c)}{4} \sum \frac{1}{h_s(T_j) - h(T_j)} \\ T_j = T_c + (0.1, \ 0.4, \ 0.6, \ 0.9)(T_h - T_c) \end{gathered}",
            r"N_{OG} = \lambda M_e",
            r"\Delta h_a = \frac{4.186 (T_h - T_c)}{M_e}",
        ],
    },
    "mechanical/N-9003": {
        "group": "cooling-towers",
        "slug": "n-9003-tower-air-flow",
        "featured_case": "N-9003-V1",
        "guidance": (
            "Use this at the start of a tower design to choose the air flow, or to see how far a fan may "
            "be slowed down. The two worked examples of the source take 1.25 and 1.5 times the least "
            "flow."
        ),
        "formulas_latex": [
            r"\lambda_m = \min_{T_c < T \le T_h} \frac{h_s(T) - h_1}{4.186 (T - T_c)}",
            r"G_m = \frac{L_w}{\lambda_m}",
            r"G = k_g G_m, \quad k_a = \frac{G}{G_m}",
            r"\lambda = \frac{L_w}{G}",
            r"h_2 = h_1 + 4.186 \, \lambda (T_h - T_c)",
            r"V_1 = G v_1",
        ],
    },
    "mechanical/N-9004": {
        "group": "cooling-towers",
        "slug": "n-9004-tower-fill-height",
        "featured_case": "N-9004-V1",
        "guidance": (
            "Use this with the coefficient of a fill from its maker or from tests. Leave out the "
            "coefficient of the water film when the overall one is known, which is the usual case."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_a}{G_a}, \quad h_2 = h_1 + 4.186 \, \lambda (T_h - T_c)",
            r"H_G = \frac{G_a}{K_a}",
            r"N_G = \int_{h_1}^{h_2} \frac{dh}{h_i - h}",
            r"h_i = h_s(T) \quad \text{(overall coefficient)}",
            r"h_i = h_s(T_i), \quad \frac{h_i - h}{T - T_i} = \frac{3600 \, h_{La}}{K_a} \quad \text{(water film)}",
            r"Z_f = N_G H_G (1 + s_m)",
            r"M_e = \frac{N_G}{\lambda}",
        ],
    },
    "mechanical/N-9005": {
        "group": "cooling-towers",
        "slug": "n-9005-tower-cold-water",
        "featured_case": "N-9005-V1",
        "guidance": (
            "Use this for an existing tower: colder weather, a different load or a slower fan. Take the "
            "characteristic from the design data with mechanical/N-9002. Give the range when the heat "
            "load is fixed."
        ),
        "formulas_latex": [
            r"M_e = M_d \left( \frac{\lambda}{\lambda_d} \right)^{-n_t}",
            r"\int_{T_c}^{T_h} \frac{4.186 \, dT}{h_s(T) - h_1 - 4.186 \, \lambda (T - T_c)} = M_e",
            r"T_h = T_c + R_g \quad \text{or} \quad T_h = T_{hg}",
            r"R_w = T_h - T_c, \quad A_w = T_c - t_{wb}",
            r"h_2 = h_1 + 4.186 \, \lambda R_w",
        ],
    },
    "mechanical/N-9101": {
        "group": "cooling-towers",
        "slug": "n-9101-tower-evaporation-loss",
        "featured_case": "N-9101-V1",
        "guidance": (
            "Use the rule of thumb for a first estimate and the balance for the water use over a year, "
            "since winter needs less. The result goes into mechanical/N-9102 for the make-up."
        ),
        "formulas_latex": [
            r"E_r = 0.00085 \cdot 1.8 (T_h - T_c) V_w",
            r"E_m = \frac{4.186 (T_h - T_c) V_w}{r}, \quad r = 2501 - 2.361 \, \frac{T_h + T_c}{2}",
            r"h_s(t_2) - h_1 - (W_2 - W_1) \, 4.186 \, T_c = 4.186 \, \lambda (T_h - T_c), \quad W_2 = W_{sat}(t_2)",
            r"E = \frac{V_w (W_2 - W_1)}{\lambda}",
            r"x_l = \frac{E}{E_m}",
        ],
    },
    "mechanical/N-9102": {
        "group": "cooling-towers",
        "slug": "n-9102-tower-makeup-water",
        "featured_case": "N-9102-V1",
        "guidance": (
            "Use this for the water bill and for the setting of the blowdown valve. Going from three to "
            "six cycles saves a fifth of the water; beyond that each further cycle saves less, while the "
            "salts in the water keep rising."
        ),
        "formulas_latex": [
            r"r = r_g, \quad r = \frac{C_2}{C_1} \quad \text{or} \quad r = \frac{E + B_g + D}{B_g + D}",
            r"B = \frac{E - D (r - 1)}{r - 1} \ge 0",
            r"M_w = B + D + E",
            r"r = \frac{M_w}{B + D}",
            r"M_0 = \max \left[ \frac{E r_0}{r_0 - 1}, \ E + D \right]",
            r"\Delta M = M_0 - M_w, \quad x_M = \frac{\Delta M}{M_0}",
        ],
    },
}
