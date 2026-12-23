"""Catalog presentation of the crane structure calculations (IDs K-1xxx to K-8xxx).

Kept apart from presentation.py, which merges it in, so that the crane batches do not collide
with edits to the other domains.
"""

CRANE_GROUPS = {
    "crane-loads": {
        "name": "Crane duty and loads",
        "name_zh": "起重机工作级别与载荷",
        "description": (
            "Group of a crane from its lifts, side forces from skewing, buffer forces at the end stops, and "
            "wind on the hook load, girders, frames and lattice towers."
        ),
    },
    "crane-girders": {
        "name": "Crane girders and wheel loads",
        "name_zh": "起重机主梁与轮压",
        "description": ("Wheel loads of bridge cranes, proportions of welded box girders, and deflection and camber."),
    },
    "crane-stability": {
        "name": "Crane stability and supports",
        "name_zh": "起重机稳定性与支承",
        "description": (
            "Safety against tipping for fixed and mobile cranes, outrigger loads and pads, and brakes and "
            "rail clamps against the wind."
        ),
    },
}

CRANES = {
    "mechanical/K-1001": {
        "group": "crane-loads",
        "slug": "k-1001-crane-classification",
        "featured_case": "K-1001-V1",
        "guidance": (
            "Use this first when you order or design a crane: the group says how hard the crane will work, "
            "and many later choices depend on it. Write down how often it lifts each size of load over its "
            "life. A crane that seldom lifts its full load gets a lower group than one with the same number "
            "of full lifts."
        ),
        "formulas_latex": [
            r"C_T = \sum C_i, \quad K_p = \sum \frac{C_i}{C_T} \varphi_i^3, \quad \varphi_i = \frac{P_i}{P_{max}}",
            r"K_{pn} = \begin{cases} 0.125 & Q1 \\ 0.25 & Q2 \\ 0.5 & Q3 \\ 1.0 & Q4 \end{cases}, \quad K_p \le K_{pn}",
            r"\frac{C_T}{10^4} \le \begin{cases} 1.6, \; 3.2, \; 6.3 & U0, U1, U2 \\ 12.5, \; 25, \; 50 & U3, U4, U5 \\ 100, \; 200, \; 400 & U6, U7, U8 \end{cases}",
            r"A = U + Q - 2, \quad 1 \le A \le 8",
            r"C_e = K_p C_T, \quad Y = \frac{C_T}{n_y}",
        ],
    },
    "mechanical/K-1301": {
        "group": "crane-loads",
        "slug": "k-1301-skewing-force",
        "featured_case": "K-1301-V1",
        "guidance": (
            "Use this for the end carriages, the wheel flanges and the rails of a bridge or gantry crane. A "
            "crane with a short wheel base runs skew more easily, so its wheels press harder against the "
            "rail. Run it for the largest wheel load. If the side force is too high, a longer wheel base "
            "helps most."
        ),
        "formulas_latex": [
            r"a = a_o, \quad a = a_s \text{ for more than 8 wheels on a rail without guide rollers}",
            r"\lambda = 0.15 + 0.02035 \left( \frac{l}{a} - 8 \right) \text{ for } 2.3 \le \frac{l}{a} \le 8.7, \quad \lambda = 0.034 \text{ below}",
            r"S_F = \lambda R, \quad M_h = S_F \, a",
        ],
    },
    "mechanical/K-1306": {
        "group": "crane-loads",
        "slug": "k-1306-buffer-force",
        "featured_case": "K-1306-V1",
        "guidance": (
            "Use this to choose the buffers at the end of a crane or trolley track. Longer stroke means less "
            "force on the end stop and on the crane. A hydraulic buffer pushes with nearly the same force all "
            "the way, so it needs about half the stroke of a spring. Do not count a load that swings on "
            "ropes."
        ),
        "formulas_latex": [
            r"v = f_v v_r, \quad E_k = \frac{m v^2}{2}",
            r"s_{min} = \frac{E_k}{\xi (m a_{all} + T) - T}",
            r"s_u = s \text{ or } s_{min}, \quad \text{spring: } s_u = \frac{T + \sqrt{T^2 + 2 n c E_k}}{n c}",
            r"E_1 = \frac{E_k + T s_u}{n}, \quad F_t = \frac{n E_1}{\xi s_u}, \quad F = \frac{F_t}{n}",
            r"a = \frac{F_t - T}{m}, \quad \eta = \frac{a}{a_{all}}",
        ],
    },
    "mechanical/K-1401": {
        "group": "crane-loads",
        "slug": "k-1401-service-wind",
        "featured_case": "K-1401-V2",
        "guidance": (
            "Use this for the wind that a crane must work in, and before you lift something light and large, "
            "such as a panel or a blade. The design counts on a small wind force on the load. A large area "
            "catches much more, so the lift has to stop at a lower wind speed than the crane itself allows."
        ),
        "formulas_latex": [
            r"p = 125, \; 250 \text{ or } 500 \text{ Pa at } 14, \; 20 \text{ or } 28.5 \text{ m/s}, \quad \text{otherwise } p = 0.613 \, v_s^2",
            r"f_{min} = 0.015, \; 0.03 \text{ or } 0.06 \cdot m g, \quad g = 10 \text{ m/s}^2",
            r"f_A = A \, p \, C_f, \quad f = \max(f_{min}, f_A)",
            r"\theta = \arctan \frac{f}{9.80665 \, m}",
            r"v_{max} = \sqrt{\frac{f_{min}}{0.613 \, A \, C_f}}",
        ],
    },
    "mechanical/K-1402": {
        "group": "crane-loads",
        "slug": "k-1402-member-wind-force",
        "featured_case": "K-1402-V1",
        "guidance": (
            "Use this for each part of a crane that stands in the wind: girders, legs, booms, cabs. Slender "
            "parts catch more wind for their area than short ones, and tubes less than angles. For two "
            "girders side by side, enter both at once: the second one stands partly in the shelter of the "
            "first."
        ),
        "formulas_latex": [
            r"p = 0.613 \, v_s^2",
            r"A = b l \text{ for members and houses}, \quad A = \varphi b l \text{ for lattice frames}",
            r"C_f = \text{table 2} \left( \frac{l}{b}, \frac{b}{d}, D v_s \right), \quad \text{frames } 1.7, \; 1.2 \text{ or } 0.8, \quad \text{houses } 1.1",
            r"F_1 = A \, p \, C_f \sin^2 \theta",
            r"k_n = 1 + \eta + \sum_{k=2}^{n-1} \max \left( \eta^{\min(k, 8)}, \; 0.10 \right), \quad \eta = \text{table 3} \left( \frac{a}{b}, \varphi \right)",
            r"F = k_n F_1",
        ],
    },
    "mechanical/K-1404": {
        "group": "crane-loads",
        "slug": "k-1404-lattice-tower-wind",
        "featured_case": "K-1404-V1",
        "guidance": (
            "Use this for the mast of a tower crane or another square lattice tower. The front and the rear "
            "face both catch wind, and a wind on a corner gives a fifth more. Take the moment to the "
            "foundation or to the stability check. For storms, split the tower into parts, because the wind "
            "is stronger higher up."
        ),
        "formulas_latex": [
            r"p = 0.613 \, v_s^2, \quad A = \varphi b H",
            r"C_f = \begin{cases} 1.7 \, (1 + \eta) & \text{flat members} \\ 1.2 \, (1 + \eta) & \text{tubes, } D v_s < 6 \text{ m}^2/\text{s} \\ 1.4 & \text{tubes, } D v_s \ge 6 \text{ m}^2/\text{s} \end{cases}",
            r"F_f = A \, p \, C_f, \quad w = \frac{F_f}{H}, \quad F_c = 1.2 \, F_f",
            r"M_f = \frac{F_f H}{2}, \quad M_c = \frac{F_c H}{2}",
        ],
    },
    "mechanical/K-2309": {
        "group": "crane-girders",
        "slug": "k-2309-box-girder-proportions",
        "featured_case": "K-2309-V1",
        "guidance": (
            "Use this at the start of a box girder, before you calculate stresses in detail. It tells you if "
            "the girder is deep and wide enough for its span, and if the plates are thick enough not to "
            "buckle. If only the web fails, one stiffener along the web costs less than a thicker plate."
        ),
        "formulas_latex": [
            r"\frac{l}{h} \le 25, \quad \frac{l}{b} \le 60, \quad \frac{b}{c} \le 60",
            r"\lambda_w = C \left( \frac{f_t}{f_c} + 1 \right) \sqrt{\frac{121.1 \text{ MPa}}{f_c}} \le M, \quad (C, M) = \begin{cases} (81, 188) & \text{plain} \\ (162, 376) & \text{one} \\ (243, 564) & \text{two} \end{cases}",
            r"f_{all} = 121.1 \text{ MPa for } \frac{b}{c} \le 38, \quad f_{all} = 121.1 \text{ MPa} \sqrt{\left( \frac{38}{b / c} \right)^3} \text{ above}",
            r"\eta = \max \left( \frac{l / h}{25}, \frac{l / b}{60}, \frac{b / c}{60}, \frac{h_w / t}{\lambda_w}, \eta_c \right), \; t_{min} = \frac{h_w}{\lambda_w}, \; \eta_c = \frac{f_c}{f_{all}}",
        ],
    },
    "mechanical/K-2501": {
        "group": "crane-girders",
        "slug": "k-2501-girder-deflection-camber",
        "featured_case": "K-2501-V1",
        "guidance": (
            "Use this to size a crane girder: on long spans the deflection, not the strength, often decides. "
            "A girder that sags makes the trolley roll downhill to the middle. The camber bends the girder up "
            "in the shop, so that it is nearly level with half of the load. Enter the load that one girder "
            "carries."
        ),
        "formulas_latex": [
            r"\delta_G = \frac{5 q g l^4}{384 E I}",
            r"\delta_Q = \frac{(m_Q + m_t) g}{2} \cdot \frac{e (3 l^2 - 4 e^2)}{24 E I}, \quad e = \frac{l - a}{2}",
            r"\delta = \delta_G + \delta_Q \le \delta_{all} = \begin{cases} l / 750 & l \ge 12 \text{ m} \\ l / 600 & l < 12 \text{ m} \end{cases}",
            r"\eta = \frac{\delta}{\delta_{all}}, \quad I_{req} = I \eta",
            r"c_0 = \delta_G + \frac{\delta_Q}{2}, \quad c_4 = 0.75 \, c_0",
        ],
    },
    "mechanical/K-3305": {
        "group": "crane-girders",
        "slug": "k-3305-crane-wheel-loads",
        "featured_case": "K-3305-V1",
        "guidance": (
            "Use this when the maker has not given the wheel loads yet, or to check the numbers on a data "
            "sheet. The largest wheel load sizes the wheels, the rail and the runway beam. The smallest one "
            "matters for uplift and for driving wheels that could slip. Add impact and side forces "
            "afterwards."
        ),
        "formulas_latex": [
            r"R_{max} = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c (l - x_c)}{l} + \frac{(m_t + m_Q)(l - e)}{l} \right]",
            r"R_2 = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c x_c}{l} + \frac{(m_t + m_Q) e}{l} \right]",
            r"R_{min} = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c x_c}{l} + \frac{m_t e}{l} \right]",
            r"R_m = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c (l - x_c)}{l} + \frac{m_t + m_Q}{2} \right]",
            r"R_e = \frac{2 R_{max} + R_{min}}{3}, \quad V = n R_{max}, \quad W = g (m_b + m_t + m_Q + m_c)",
        ],
    },
    "mechanical/K-6001": {
        "group": "crane-stability",
        "slug": "k-6001-outrigger-loads",
        "featured_case": "K-6001-V1",
        "guidance": (
            "Use this to plan a lift with a truck crane or all-terrain crane and to size the pads under its "
            "feet. The foot below the boom carries the most, often more than half of the total weight. Leave "
            "the slew angle empty to get the worst direction of the whole turn. The numbers of the maker "
            "always go first."
        ),
        "formulas_latex": [
            r"W = (m_c + m_u + m_Q) g, \quad M = (m_Q r - m_u r_u) g",
            r"M_x = \left[ m_c x_c + (m_u + m_Q) x_s \right] g + M \cos \varphi, \quad M_y = M \sin \varphi",
            r"R = \frac{W}{4} \pm \frac{M_x}{2 L} \pm \frac{M_y}{2 B}",
            r"R_i < 0: \quad R_i \to 0, \quad R_{\text{beside}} \to R_{\text{beside}} - |R_i|, \quad R_{\text{opposite}} \to R_{\text{opposite}} + |R_i|",
            r"\kappa = \frac{R_{max}}{W}",
        ],
    },
    "mechanical/K-6004": {
        "group": "crane-stability",
        "slug": "k-6004-outrigger-pad",
        "featured_case": "K-6004-V1",
        "guidance": (
            "Use this to choose the plate or timber mat under an outrigger. The pad has to be large enough "
            "for the ground and thick enough not to bend. Take the foot load from the page on outrigger "
            "loads. If you do not know the ground, ask: a cellar or a filled trench near the foot has tipped "
            "many cranes."
        ),
        "formulas_latex": [
            r"A_{req} = \frac{R}{q_{all} - \rho g t}, \quad B_{req} = \sqrt{A_{req}}",
            r"q = \frac{R}{B_u^2} + \rho g t, \quad \eta_q = \frac{q}{q_{all}}",
            r"e = \frac{B_u - a}{2}, \quad M = \frac{R}{B_u} \cdot \frac{e^2}{2}",
            r"\sigma = \frac{6 M}{B_u t^2}, \quad t_{min} = \sqrt{\frac{6 M}{B_u \sigma_{all}}}",
            r"\eta_{\sigma} = \frac{\sigma}{\sigma_{all}}, \quad m_p = \rho B_u^2 t",
        ],
    },
    "mechanical/K-7002": {
        "group": "crane-stability",
        "slug": "k-7002-crane-stability",
        "featured_case": "K-7002-V1",
        "guidance": (
            "Use this for a tower crane that stands free, a gantry crane or a jib crane on a base with "
            "ballast. Five situations are checked, and any of them can decide: also the empty crane in a "
            "storm, or the jerk backward when a sling breaks. Run it for each reach of the load, and for both "
            "sides of the crane."
        ),
        "formulas_latex": [
            r"M_G = m_G \, g \, a_f",
            r"\eta_1 = \frac{1.5 \, m_P \, g \, a_P}{M_G}",
            r"\eta_2 = \frac{1.3 \, m_P \, g \, a_P + M_{w1} + M_D}{M_G}",
            r"\eta_3 = \frac{1.2 \, M_{w2}}{m_G \, g \, a_w}",
            r"\eta_4 = \frac{0.2 \, m_n \, g \, (a_f + a_r + a_P) + M_{w1}}{m_G \, g \, a_r}",
            r"\eta_5 = \frac{M_{w1} + M_D}{0.9 \, m_G \, g \, a_r}",
            r"m_{max} = \frac{1}{g a_P} \min \left( \frac{M_G}{1.5}, \; \frac{M_G - M_{w1} - M_D}{1.3} \right), \quad m_{tip} = \frac{M_G}{g a_P}",
        ],
    },
    "mechanical/K-7003": {
        "group": "crane-stability",
        "slug": "k-7003-mobile-crane-stability",
        "featured_case": "K-7003-V1",
        "guidance": (
            "Use this to see how a load chart comes about, or to check a crane that was changed, for example "
            "with another counterweight. A mobile crane on outriggers may use about 80 % of the load that "
            "tips it, less on wheels. At short reach the strength of the boom limits the load first, so never "
            "lift more than the chart allows."
        ),
        "formulas_latex": [
            r"M_G = m_G \, g \, a_G, \quad m_{tip} = \frac{M_G}{g a_P}",
            r"m_1 = \frac{m_{tip} - 0.1 \, m_F}{k_1}, \quad k_1 = \begin{cases} 1.25 & \text{outriggers, crawlers} \\ 1.33 & \text{wheels, travel to } 0.4 \text{ m/s} \\ 1.5 & \text{faster} \end{cases}",
            r"m_2 = \frac{1}{k_2} \left( m_{tip} - \frac{M_w + M_D}{g a_P} \right), \quad k_2 = 1.1, \; 1.17, \; 1.33",
            r"m_R = \min(m_1, m_2), \quad \kappa = \frac{m_R}{m_{tip}}",
            r"\eta = \frac{1}{m_{tip}} \max \left( k_1 m_P + 0.1 \, m_F, \; k_2 m_P + \frac{M_w + M_D}{g a_P} \right)",
            r"s_b = \frac{a_b}{b} \ge 15 \, \%",
        ],
    },
    "mechanical/K-7101": {
        "group": "crane-stability",
        "slug": "k-7101-wind-drift-rail-clamps",
        "featured_case": "K-7101-V2",
        "guidance": (
            "Use this for a gantry or harbour crane that stands outside. The wind can push a parked crane "
            "along its rails until it hits the end stop and falls. Brakes hold only on the braked wheels, so "
            "check if clamps are needed as well. For storms, most owners also pin or tie the crane down."
        ),
        "formulas_latex": [
            r"F_d = 1.1 \, F_w",
            r"H_b = \mu R_b, \quad H_f = \begin{cases} 0.010 \, R_f & \text{rolling bearings} \\ 0.015 \, R_f & \text{bushes} \end{cases}",
            r"H_c = \max(F_d - H_b - H_f, \; 0), \quad N_{req} = \frac{H_c}{2 \mu_c n}",
            r"H_n = 2 \mu_c n N, \quad \eta = \frac{F_d}{H_b + H_f + H_n}",
            r"F_0 = \frac{H_b + H_f}{1.1}",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
CRANE_SYMBOLS = {
    "A_req": r"A_{req}",
    "B_req": r"B_{req}",
    "D·v_s": r"D v_s",
    "I_req": r"I_{req}",
    "K_pn": r"K_{pn}",
    "M_w1": r"M_{w1}",
    "M_w2": r"M_{w2}",
    "N_req": r"N_{req}",
    "φ_i": r"\varphi_i",
    "R_max": r"R_{max}",
    "R_min": r"R_{min}",
    "a/b": r"a / b",
    "a_all": r"a_{all}",
    "b/c": r"b / c",
    "f_all": r"f_{all}",
    "f_min": r"f_{min}",
    "h_w/t": r"h_w / t",
    "l/a": r"l / a",
    "l/b": r"l / b",
    "l/h": r"l / h",
    "l/δ": r"l / \delta",
    "m_max": r"m_{max}",
    "m_tip": r"m_{tip}",
    "q_all": r"q_{all}",
    "s_min": r"s_{min}",
    "t_min": r"t_{min}",
    "v_max": r"v_{max}",
    "δ": r"\delta",
    "δ_G": r"\delta_G",
    "δ_Q": r"\delta_Q",
    "δ_all": r"\delta_{all}",
    "η": r"\eta",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "η_3": r"\eta_3",
    "η_4": r"\eta_4",
    "η_5": r"\eta_5",
    "η_c": r"\eta_c",
    "η_q": r"\eta_q",
    "η_σ": r"\eta_{\sigma}",
    "θ": r"\theta",
    "κ": r"\kappa",
    "λ": r"\lambda",
    "λ_w": r"\lambda_w",
    "μ": r"\mu",
    "μ_c": r"\mu_c",
    "ξ": r"\xi",
    "ρ": r"\rho",
    "σ": r"\sigma",
    "σ_all": r"\sigma_{all}",
    "φ": r"\varphi",
    "φ_w": r"\varphi_w",
}
