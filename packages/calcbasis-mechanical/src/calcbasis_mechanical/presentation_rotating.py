"""Catalog presentation of pumps, fans, compressors and vacuum (IDs Q-1xxx to Q-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

ROTATING_GROUPS = {
    "machine-selection": {
        "name": "Specific speed and test data of pumps and fans",
        "name_zh": "泵与风机选型和实测",
        "description": (
            "Dimensionless coefficients and specific speeds of pumps and fans in five systems, the "
            "efficiency of a pump set from site readings, and curves fitted to test points."
        ),
    },
    "centrifugal-pumps": {
        "name": "Centrifugal pumps",
        "name_zh": "离心泵",
        "description": (
            "Speed control and impeller trimming against a system curve, height above the water, head "
            "from gauge readings, theoretical head from the velocity triangles, and the blade pass "
            "frequency."
        ),
    },
    "displacement-pumps": {
        "name": "Positive displacement and metering pumps",
        "name_zh": "容积泵与计量泵",
        "description": ("Flow and pulsation of plunger and piston pumps, and the setting of chemical metering pumps."),
    },
    "pump-stations": {
        "name": "Pump stations",
        "name_zh": "泵站",
        "description": (
            "Volume of wet wells for the starts of the pumps, and the run-down of pumps after a power failure."
        ),
    },
    "fans-ducts": {
        "name": "Fans",
        "name_zh": "风机",
        "description": (
            "Total and static pressure of fans, their efficiencies, the correction for altitude and "
            "temperature, and the heat that a fan gives the air."
        ),
    },
    "gas-compression": {
        "name": "Gas compression",
        "name_zh": "气体压缩",
        "description": (
            "Work and discharge temperature of a compression, efficiencies, flow at actual, normal and "
            "standard conditions, stages with intercooling, and the pressure of aeration blowers."
        ),
    },
    "displacement-compressors": {
        "name": "Reciprocating compressors and lobe blowers",
        "name_zh": "往复压缩机与罗茨鼓风机",
        "description": (
            "Capacity, power and rod load of reciprocating compressors, and flow, power and temperature "
            "of lobe blowers."
        ),
    },
    "vacuum-systems": {
        "name": "Vacuum systems",
        "name_zh": "真空系统",
        "description": ("Pumping speed that a vacuum line leaves at the vessel."),
    },
}

ROTATING_SYMBOLS = {
    "λ_P": r"\lambda_P",
    "cos_φ": r"\cos \varphi",
    "Δp_l": r"\Delta p_l",
    "c_u1": r"c_{u1}",
    "c_u2": r"c_{u2}",
    "c_m2": r"c_{m2}",
    "f_2B": r"f_{2B}",
    "f_3B": r"f_{3B}",
    "p_s1": r"p_{s1}",
    "p_s2": r"p_{s2}",
    "p_tF": r"p_{tF}",
    "p_sF": r"p_{sF}",
    "p_d1": r"p_{d1}",
    "p_d2": r"p_{d2}",
    "t_2s": r"t_{2s}",
    "F_gc": r"F_{gc}",
    "F_gt": r"F_{gt}",
    "F_i1": r"F_{i1}",
    "F_i2": r"F_{i2}",
    "Q_15": r"Q_{15}",
    "Q_20": r"Q_{20}",
    "Q_60": r"Q_{60}",
}

ROTATING = {
    "mechanical/Q-1001": {
        "group": "machine-selection",
        "slug": "q-1001-flow-head-power-coefficients",
        "featured_case": "Q-1001-V1",
        "guidance": (
            "Use this to compare machines of different size and speed, or to carry a test of a model over "
            "to a larger machine. To scale one duty point directly use mechanical/P-339."
        ),
        "formulas_latex": [
            r"u_2 = \pi D N",
            r"\varphi = \frac{Q}{\frac{\pi}{4} D^2 u_2}, \quad C_Q = \frac{Q}{\omega D^3}",
            r"Y = g H \ \text{or} \ \frac{\Delta p}{\rho}",
            r"\psi = \frac{2 Y}{u_2^2}, \quad C_H = \frac{Y}{(\omega D)^2}",
            r"\lambda_P = \frac{P}{\frac{\rho}{2} \cdot \frac{\pi}{4} D^2 u_2^3}, \quad C_P = \frac{P}{\rho\, \omega^3 D^5}",
            r"\eta = \frac{\rho\, Q\, Y}{P} = \frac{\varphi \psi}{\lambda_P}",
        ],
    },
    "mechanical/Q-1005": {
        "group": "machine-selection",
        "slug": "q-1005-specific-speed-conversion",
        "featured_case": "Q-1005-V1",
        "guidance": (
            "Use this when a data sheet or a book gives the specific speed in another system. To compute "
            "it from flow, head and speed use mechanical/P-340."
        ),
        "formulas_latex": [
            r"n_q = \frac{N \sqrt{Q}}{H^{0.75}}",
            r"n_s = 3.65\, n_q",
            r"N_S = n_q \frac{\sqrt{15850.32}}{3.28084^{0.75}} = 51.645\, n_q",
            r"N_J = \sqrt{60}\, n_q",
            r"K = \frac{2 \pi}{60} \cdot \frac{n_q}{g^{0.75}}",
        ],
    },
    "mechanical/Q-1102": {
        "group": "machine-selection",
        "slug": "q-1102-pump-efficiency-from-field-test",
        "featured_case": "Q-1102-V1",
        "guidance": (
            "Use this in an energy audit to compare a running pump with its curve. Get the head from the "
            "gauges with mechanical/Q-2302. For the power of a new pump use mechanical/P-338."
        ),
        "formulas_latex": [
            r"P_h = \rho g Q H",
            r"P_1 = P_e \ \text{or} \ \sqrt{3}\, U I \cos \varphi",
            r"\eta_o = \frac{P_h}{P_1}",
            r"P_s = P_1 \eta_m \eta_d, \quad \eta_p = \frac{P_h}{P_s}",
            r"e_V = \frac{P_1}{Q}",
        ],
    },
    "mechanical/Q-1201": {
        "group": "machine-selection",
        "slug": "q-1201-pump-curve-fit",
        "featured_case": "Q-1201-V1",
        "guidance": (
            "Use this to turn points read from a data sheet or a test into an equation for a program or a "
            "spreadsheet. For the operating point straight from the points use mechanical/P-341."
        ),
        "formulas_latex": [
            r"H = a_0 + a_1 Q + a_2 Q^2",
            r"\sum_i \left[ H_i - H(Q_i) \right]^2 = \min",
            r"R_2 = 1 - \frac{\sum_i [H_i - H(Q_i)]^2}{\sum_i (H_i - H_m)^2}",
            r"\eta = b_1 Q + b_2 Q^2, \quad Q_b = -\frac{b_1}{2 b_2}, \quad \eta_b = -\frac{b_1^2}{4 b_2}",
        ],
    },
    "mechanical/Q-2003": {
        "group": "centrifugal-pumps",
        "slug": "q-2003-variable-speed-pump-static-head",
        "featured_case": "Q-2003-V1",
        "guidance": (
            "Use this to see how far the speed really drops when the flow is reduced: with static head it "
            "is less than the flow ratio. With points of the curve instead of a parabola use "
            "mechanical/P-341."
        ),
        "formulas_latex": [
            r"H_{sys} = H_s + (H_1 - H_s) \left( \frac{Q}{Q_1} \right)^2",
            r"H_{pump} = H_0 r_N^2 - (H_0 - H_1) \left( \frac{Q}{Q_1} \right)^2",
            r"r_N = \sqrt{\frac{H_s + (H_0 - H_s) (Q / Q_1)^2}{H_0}}",
            r"N_0 = N_1 \sqrt{\frac{H_s}{H_0}}",
            r"r_P = \frac{Q_2 H_2}{Q_1 H_1}",
            r"H_v = (H_0 - H_s) \left[ 1 - \left( \frac{Q_2}{Q_1} \right)^2 \right]",
        ],
    },
    "mechanical/Q-2004": {
        "group": "centrifugal-pumps",
        "slug": "q-2004-impeller-trim-diameter",
        "featured_case": "Q-2004-V1",
        "guidance": (
            "Use this when a pump gives too much head and runs against a throttled valve. Take the larger "
            "diameter of the two laws for the first cut. For the effect of a known diameter use "
            "mechanical/P-339."
        ),
        "formulas_latex": [
            r"H = H_0 - c Q^2, \quad c = \frac{H_0 - H_1}{Q_1^2}",
            r"\text{linear:} \ r_D^2 = \frac{H + c Q^2}{H_0}",
            r"\text{quadratic:} \ H_0 r_D^4 - H r_D^2 - c Q^2 = 0",
            r"D_2 = r_D D_1, \quad \Delta D = D_1 - D_2",
            r"H_f = \frac{H}{r_D^2}, \quad Q_f = \frac{Q}{r_D} \ \text{or} \ \frac{Q}{r_D^2}, \quad r_P = \frac{Q H}{Q_f H_f}",
        ],
    },
    "mechanical/Q-2102": {
        "group": "centrifugal-pumps",
        "slug": "q-2102-maximum-suction-lift",
        "featured_case": "Q-2102-V1",
        "guidance": (
            "Use this to place a pump over a well, a river or a sump. Take the flow at the end of the "
            "operating range, where the pump needs most NPSH. For the NPSH at a known height use "
            "mechanical/P-337."
        ),
        "formulas_latex": [
            r"p_s = p_a \ \text{or} \ 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559}",
            r"H_a = \frac{p_s + p_g}{\rho g}, \quad H_v = \frac{p_v(t)}{\rho g}",
            r"z_{max} = H_a - H_v - h_f - NPSH_r - m_N",
        ],
    },
    "mechanical/Q-2302": {
        "group": "centrifugal-pumps",
        "slug": "q-2302-pump-head-from-gauges",
        "featured_case": "Q-2302-V1",
        "guidance": (
            "Use this to get the head of a running pump for a comparison with its curve. The efficiency "
            "follows with mechanical/Q-1102."
        ),
        "formulas_latex": [
            r"H_p = \frac{p_2 - p_1}{\rho g}",
            r"H_z = z_2 - z_1",
            r"u_i = \frac{4 Q}{\pi d_i^2}, \quad H_u = \frac{u_2^2 - u_1^2}{2 g}",
            r"H = H_p + H_z + H_u + h_l",
        ],
    },
    "mechanical/Q-3002": {
        "group": "centrifugal-pumps",
        "slug": "q-3002-impeller-velocity-triangle",
        "featured_case": "Q-3002-V1",
        "guidance": (
            "Use this to check an impeller drawing against its duty, or to teach how angle, width and "
            "speed make head. Give a slip factor for a real pump. For the coefficients of the stage use "
            "mechanical/Q-1001."
        ),
        "formulas_latex": [
            r"u_2 = \pi D_2 N, \quad c_{m2} = \frac{Q}{\pi D_2 b_2 \tau_2}",
            r"c_{u2} = \sigma u_2 - \frac{c_{m2}}{\tan \beta_2}",
            r"H_t = \frac{u_2 c_{u2} - u_1 c_{u1}}{g}",
            r"c_2 = \sqrt{c_{m2}^2 + c_{u2}^2}, \quad w_2 = \sqrt{c_{m2}^2 + (u_2 - c_{u2})^2}",
            r"\tan \alpha_2 = \frac{c_{m2}}{c_{u2}}, \quad \tan \beta_f = \frac{c_{m2}}{u_2 - c_{u2}}",
            r"H = \eta_h H_t",
        ],
    },
    "mechanical/Q-3206": {
        "group": "centrifugal-pumps",
        "slug": "q-3206-blade-pass-frequency",
        "featured_case": "Q-3206-V1",
        "guidance": (
            "Use this to name the peaks of a vibration or noise spectrum, or to keep pipe spans and "
            "supports away from the blade frequency. With a variable speed drive check the lowest and the "
            "highest speed."
        ),
        "formulas_latex": [
            r"f_1 = \frac{N}{60}, \quad f_2 = 2 f_1",
            r"f_B = \frac{z N}{60}, \quad f_{2B} = 2 f_B, \quad f_{3B} = 3 f_B",
            r"s_f = \frac{|f_n - f_x|}{f_x}",
            r"N_r = \frac{60 f_n}{z}",
        ],
    },
    "mechanical/Q-4001": {
        "group": "displacement-pumps",
        "slug": "q-4001-reciprocating-pump-flow",
        "featured_case": "Q-4001-V1",
        "guidance": (
            "Use this for boiler feed, high pressure cleaning, slurry and dosing pumps with a crank. The "
            "head lost by acceleration in the suction pipe is in mechanical/P-345. The power follows with "
            "mechanical/P-338."
        ),
        "formulas_latex": [
            r"V_g = z \frac{\pi}{4} D^2 s, \quad \text{double:} \ z \frac{\pi}{4} (2 D^2 - d^2)\, s",
            r"Q_t = V_g N, \quad Q = \eta_v Q_t",
            r"u_m = \frac{2 s N}{60}",
            r"q(\theta) = \sum_i A_i \max \left( 0, \sin \left( \theta + \frac{2 \pi i}{z} \right) \right)",
            r"\delta_Q = \frac{q_{max} - q_{min}}{q_m}, \quad r_Q = \frac{q_{max}}{q_m}",
        ],
    },
    "mechanical/Q-4008": {
        "group": "displacement-pumps",
        "slug": "q-4008-dosing-pump-setting",
        "featured_case": "Q-4008-V1",
        "guidance": (
            "Use this for chlorine, coagulant, acid, inhibitor or antiscalant. Take strength and density "
            "from the data sheet of the solution. Dose means the active substance and not the trade "
            "product."
        ),
        "formulas_latex": [
            r"m_d = \frac{Q_w c_d}{1000}",
            r"q_s = \frac{1000\, m_d}{w \rho_s}",
            r"y_q = \frac{q_s}{q_{max}} = x_s x_f",
            r"V_d = 24 q_s, \quad t_T = \frac{V_T}{V_d}",
        ],
    },
    "mechanical/Q-5001": {
        "group": "pump-stations",
        "slug": "q-5001-wet-well-volume-pump-starts",
        "featured_case": "Q-5001-V1",
        "guidance": (
            "Use this for sewage lift stations, drain sumps and booster tanks without pressure. Ask the "
            "maker of the motor for the allowed starts. The least water level follows from "
            "mechanical/P-346."
        ),
        "formulas_latex": [
            r"T = \frac{V_a}{Q_i} + \frac{V_a}{Q_p - Q_i}, \quad \text{least at} \ Q_i = \frac{Q_p}{2}",
            r"V_a = \frac{Q_p}{4 Z n} \ \text{or} \ V, \quad Z_m = \frac{Q_p}{4 V_a n}",
            r"T_m = \frac{60}{Z_m}, \quad h_a = \frac{V_a}{A}",
            r"t_1 = \frac{60 V_a}{Q_i}, \quad t_2 = \frac{60 V_a}{Q_p - Q_i}, \quad Z_i = \frac{60}{n (t_1 + t_2)}",
        ],
    },
    "mechanical/Q-5101": {
        "group": "pump-stations",
        "slug": "q-5101-pump-trip-run-down-flywheel",
        "featured_case": "Q-5101-V1",
        "guidance": (
            "Use this to see early whether a pipeline needs a surge analysis and whether a flywheel of "
            "sensible size can help. The wave speed is in mechanical/P-501 and the pressure rise in "
            "mechanical/P-502."
        ),
        "formulas_latex": [
            r"M = \frac{P}{\omega}, \quad J \frac{d \omega}{d t} = -M \left( \frac{\omega}{\omega_0} \right)^2",
            r"\frac{\omega}{\omega_0} = \frac{1}{1 + t / t_c}, \quad t_c = \frac{J \omega}{M}",
            r"T_r = \frac{2 L}{a}, \quad r_N = \frac{1}{1 + T_r / t_c}",
            r"J_n = \frac{T_r M}{\omega (1 / r_w - 1)}, \quad J_f = J_n - J",
            r"E = \frac{J \omega^2}{2}",
        ],
    },
    "mechanical/Q-6001": {
        "group": "fans-ducts",
        "slug": "q-6001-fan-total-static-pressure",
        "featured_case": "Q-6001-V1",
        "guidance": (
            "Use this to turn duct readings into the pressure on a fan curve, and to see whether the "
            "curve shows total or static pressure. Confusing the two is a common reason for a fan that is "
            "too small."
        ),
        "formulas_latex": [
            r"p_d = \frac{\rho}{2} \left( \frac{Q}{A} \right)^2",
            r"p_{tF} = (p_{s2} + p_{d2}) - (p_{s1} + p_{d1})",
            r"p_{sF} = p_{tF} - p_{d2}",
            r"P_u = Q\, p_{tF}",
            r"\eta = \frac{P_u}{P}, \quad \eta_s = \frac{Q\, p_{sF}}{P}",
        ],
    },
    "mechanical/Q-6004": {
        "group": "fans-ducts",
        "slug": "q-6004-fan-altitude-temperature-correction",
        "featured_case": "Q-6004-V1",
        "guidance": (
            "Use this to pick a fan from a catalogue for a site at altitude or for hot gas. Look up the "
            "volume flow at the real temperature and the corrected pressure. Then check the motor for the "
            "cold start."
        ),
        "formulas_latex": [
            r"p_s = p_a \ \text{or} \ 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559}",
            r"\rho = \frac{(p_s + p_g) M}{8.314463\, (t + 273.15)}",
            r"p_0 = p_F \frac{\rho_0}{\rho}, \quad r_\rho = \frac{\rho}{\rho_0}",
            r"P = P_0 \frac{\rho}{\rho_0}",
            r"\rho_c = \rho \frac{t + 273.15}{t_c + 273.15}, \quad P_c = P \frac{\rho_c}{\rho}, \quad p_c = p_F \frac{\rho_c}{\rho}",
        ],
    },
    "mechanical/Q-6011": {
        "group": "fans-ducts",
        "slug": "q-6011-fan-air-temperature-rise",
        "featured_case": "Q-6011-V1",
        "guidance": (
            "Use this for the supply air temperature of an air conditioning plant or the inlet of a "
            "dryer. For pressures of blowers above about 10 kPa use mechanical/Q-7001."
        ),
        "formulas_latex": [
            r"\Delta t = \frac{p_{tF}}{\rho c_p \eta}, \quad \text{in the stream:} \ \Delta t = \frac{p_{tF}}{\rho c_p \eta\, \eta_m}",
            r"q = Q \rho c_p \Delta t",
            r"s_t = \frac{\Delta t}{p_{tF}}",
        ],
    },
    "mechanical/Q-7001": {
        "group": "gas-compression",
        "slug": "q-7001-gas-compression-work",
        "featured_case": "Q-7001-V1",
        "guidance": (
            "Use this for a centrifugal or positive displacement compressor or a blower with any gas. "
            "Take the efficiency from the maker. For compressed air only, mechanical/F-9304 is quicker."
        ),
        "formulas_latex": [
            r"r = \frac{p_2}{p_1}, \quad \kappa = \frac{k - 1}{k}, \quad R = \frac{8.314463}{M}",
            r"w_t = Z R T_1 \ln r",
            r"w_s = \frac{Z R T_1 (r^\kappa - 1)}{\kappa}, \quad T_{2s} = T_1 r^\kappa",
            r"m_T = \frac{\kappa}{\eta_p}, \quad T_2 = T_1 r^{m_T} = T_1 + \frac{T_{2s} - T_1}{\eta_s}",
            r"w = \frac{Z R (T_2 - T_1)}{\kappa}, \quad w_p = \frac{Z R T_1 (r^{m_T} - 1)}{m_T}",
            r"e_s = \frac{w_s}{w}, \quad e_p = \frac{w_p}{w}",
            r"P_g = \frac{m\, w}{3600}, \quad P = \frac{P_g}{\eta_m}",
        ],
    },
    "mechanical/Q-7002": {
        "group": "gas-compression",
        "slug": "q-7002-polytropic-isentropic-efficiency",
        "featured_case": "Q-7002-V1",
        "guidance": (
            "Use this to compare offers that state different efficiencies, or to follow the condition of "
            "a centrifugal compressor from its temperatures. The polytropic efficiency does not depend on "
            "the pressure ratio, the isentropic one falls with it."
        ),
        "formulas_latex": [
            r"\kappa = \frac{k - 1}{k}",
            r"r_T = \frac{T_2}{T_1} = r^{\kappa / \eta_p} = 1 + \frac{r^\kappa - 1}{\eta_s}",
            r"e_p = \frac{\kappa \ln r}{\ln r_T}, \quad e_s = \frac{r^\kappa - 1}{r_T - 1}",
            r"n = \frac{1}{1 - \kappa / e_p}",
        ],
    },
    "mechanical/Q-7008": {
        "group": "gas-compression",
        "slug": "q-7008-actual-normal-standard-gas-flow",
        "featured_case": "Q-7008-V1",
        "guidance": (
            "Use this before any compressor selection: a compressor moves actual cubic metres at its "
            "suction, while a process asks for normal cubic metres. In hot humid air the difference is "
            "large."
        ),
        "formulas_latex": [
            r"p_w = \varphi\, p_s(t_1)",
            r"n = \frac{(p_1 - p_w) Q_1}{Z \cdot 8.314463\, T_1} = \frac{p_0 Q_0}{8.314463\, T_0}",
            r"m_g = n M",
            r"m_w = 18.01528\, n \frac{p_w}{p_1 - p_w}",
        ],
    },
    "mechanical/Q-7009": {
        "group": "gas-compression",
        "slug": "q-7009-multistage-compression-intercooling",
        "featured_case": "Q-7009-V1",
        "guidance": (
            "Use this to choose the number of stages and the pressures between them for a reciprocating, "
            "screw or centrifugal compressor. Continue with mechanical/Q-8002 for the size of each "
            "cylinder."
        ),
        "formulas_latex": [
            r"m = \frac{k - 1}{k \eta_p}, \quad r_1 r_i^{n - 1} = \frac{p_2 / p_1}{(1 - y_c)^{n - 1}}",
            r"\text{least work:} \ T_1 r_1^m = T_c r_i^m = T_2",
            r"w = \frac{k}{k - 1} R \left[ T_2 - T_1 + (n - 1)(T_2 - T_c) \right]",
            r"w_1 = \frac{k}{k - 1} R T_1 \left[ \left( \frac{p_2}{p_1} \right)^m - 1 \right], \quad y_w = 1 - \frac{w}{w_1}",
            r"q_c = (n - 1) \frac{k}{k - 1} R (T_2 - T_c), \quad p_i = p_1 r_1",
        ],
    },
    "mechanical/Q-7110": {
        "group": "gas-compression",
        "slug": "q-7110-aeration-blower-pressure",
        "featured_case": "Q-7110-V1",
        "guidance": (
            "Use this for activated sludge basins, channels and fish ponds. The power follows from the "
            "pressure ratio with mechanical/Q-7001, or with mechanical/Q-8101 for a lobe blower."
        ),
        "formulas_latex": [
            r"p_h = \frac{\rho g h_w}{1000}",
            r"p_2 = p_h + \Delta p_d + \Delta p_l + \Delta p_m",
            r"\begin{gathered} p_1 = p_a - \Delta p_i, \quad p_{2a} = p_a + p_2 \\ p_a = 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559} \ \text{from the altitude} \end{gathered}",
            r"r = \frac{p_{2a}}{p_1}, \quad y_h = \frac{p_h}{p_2}",
        ],
    },
    "mechanical/Q-8002": {
        "group": "displacement-compressors",
        "slug": "q-8002-reciprocating-compressor-capacity",
        "featured_case": "Q-8002-V1",
        "guidance": (
            "Use this to size a cylinder or to check what an existing one delivers at new pressures. "
            "Added clearance lowers the flow without wasting power. The load on the rod is in "
            "mechanical/Q-8006."
        ),
        "formulas_latex": [
            r"V_h = 60 N z \frac{\pi}{4} D^2 s, \quad \text{double:} \ 2 D^2 - d^2 \ \text{for} \ D^2",
            r"\eta_v = 1 + c - c \left( \frac{p_2}{p_1} \right)^{1/n} - y_l",
            r"Q_1 = \eta_v V_h, \quad Q_n = Q_1 \frac{p_1}{101.325} \cdot \frac{273.15}{T_1}",
            r"P_i = \frac{p_1 Q_1}{3600} \cdot \frac{k}{k - 1} \left[ \left( \frac{p_2}{p_1} \right)^{(k-1)/k} - 1 \right], \quad P = \frac{P_i}{\eta}",
            r"r_0 = \left( \frac{1 + c}{c} \right)^n",
            r"T_2 = T_1 \left( \frac{p_2}{p_1} \right)^{(k-1)/k}",
        ],
    },
    "mechanical/Q-8006": {
        "group": "displacement-compressors",
        "slug": "q-8006-compressor-rod-load",
        "featured_case": "Q-8006-V1",
        "guidance": (
            "Use this to check a cylinder at new pressures, for example at relief valve pressure or with "
            "one side unloaded, against the rod load on the name plate. Oil reaches the crosshead pin "
            "only when the load changes sign."
        ),
        "formulas_latex": [
            r"A_h = \frac{\pi}{4} D^2, \quad A_r = \frac{\pi}{4} d^2",
            r"F_{gc} = p_2 A_h - p_1 (A_h - A_r) - p_0 A_r",
            r"F_{gt} = p_2 (A_h - A_r) + p_0 A_r - p_1 A_h",
            r"\begin{gathered} \lambda = \frac{s}{2 l}, \quad F_{i1} = m \frac{s}{2} \omega^2 (1 + \lambda) \\ F_{i2} = m \frac{s}{2} \omega^2 (1 - \lambda) \end{gathered}",
            r"F_1 = F_{gc} - F_{i1}, \quad F_2 = F_{i2} - F_{gt}",
            r"F_m = \max (|F_{gc}|, |F_{gt}|, |F_1|, |F_2|), \quad y_F = \frac{F_m}{F_z}",
        ],
    },
    "mechanical/Q-8101": {
        "group": "displacement-compressors",
        "slug": "q-8101-roots-blower",
        "featured_case": "Q-8101-V1",
        "guidance": (
            "Use this for aeration, pneumatic conveying and vacuum boosters at small pressure ratios. The "
            "slip hardly depends on the speed, so a slow blower loses a larger share. For the pressure of "
            "an aeration tank see mechanical/Q-7110."
        ),
        "formulas_latex": [
            r"Q_0 = \frac{60 V_g N}{1000}, \quad Q_1 = Q_0 - Q_s, \quad \eta_v = \frac{Q_1}{Q_0}",
            r"P = \frac{Q_0 (p_2 - p_1)}{3600\, \eta_m}",
            r"T_2 = T_1 \left[ 1 + \frac{k - 1}{k} \cdot \frac{p_2 - p_1}{p_1 \eta_v} \right]",
            r"\eta_s = \frac{p_1 Q_1}{3600\, P} \cdot \frac{k}{k - 1} \left[ \left( \frac{p_2}{p_1} \right)^{(k-1)/k} - 1 \right]",
            r"Q_n = Q_1 \frac{p_1}{101.325} \cdot \frac{273.15}{T_1}",
        ],
    },
    "mechanical/Q-8303": {
        "group": "vacuum-systems",
        "slug": "q-8303-effective-pumping-speed",
        "featured_case": "Q-8303-V1",
        "guidance": (
            "Use this to see whether the pipe or the pump limits a vacuum system. Take the conductances "
            "from the maker of the valves and traps or from a pipe formula for the flow regime."
        ),
        "formulas_latex": [
            r"\frac{1}{C_L} = \sum_i \frac{1}{n_i C_i}",
            r"\frac{1}{S_e} = \frac{1}{n S} + \frac{1}{C_L}, \quad y_S = \frac{S_e}{n S}",
            r"p_p = p_0 + \frac{Q_G}{n S}, \quad p_v = p_0 + \frac{Q_G}{S_e}",
            r"C_n = \frac{S_w\, n S}{n S - S_w}",
        ],
    },
}
