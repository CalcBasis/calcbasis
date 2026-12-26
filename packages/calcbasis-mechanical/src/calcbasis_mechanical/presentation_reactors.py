"""Catalog presentation of the chemical reactors (IDs U-xxxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

REACTOR_GROUPS = {
    "reaction-stoichiometry": {
        "name": "Stoichiometry of reactors",
        "name_zh": "反应计量",
        "description": (
            "Conversion, yield and selectivity, limiting reactant and excess, composition against "
            "conversion with change of volume, extent of several reactions, recycle with purge, and raw "
            "material for a yearly output."
        ),
    },
    "reaction-kinetics": {
        "name": "Reaction rates and space velocity",
        "name_zh": "反应动力学",
        "description": (
            "Arrhenius equation between two temperatures and from a series of tests, half-life and time "
            "to a conversion, reversible reactions near equilibrium, and space velocity of catalyst beds."
        ),
    },
    "ideal-reactors": {
        "name": "Ideal reactors",
        "name_zh": "理想反应器",
        "description": (
            "Batch time, stirred tanks alone and in series, plug flow reactors also for gases that change "
            "their volume, sizes from measured rates, tubes, packed beds with pressure drop, dosing of "
            "semibatch reactors and series reactions."
        ),
    },
    "residence-time": {
        "name": "Residence time and real reactors",
        "name_zh": "停留时间分布与非理想反应器",
        "description": (
            "Tracer tests with a pulse or a step, residence time distributions of ideal reactors, and "
            "conversion with tanks in series or axial dispersion."
        ),
    },
}

REACTOR_SYMBOLS = {
    "n_A0": r"n_{A0}",
    "n_P0": r"n_{P0}",
    "ξ_m": r"\xi_m",
    "n_r1": r"n_{r1}",
    "n_r2": r"n_{r2}",
    "n_r3": r"n_{r3}",
    "n_r4": r"n_{r4}",
    "n_r5": r"n_{r5}",
    "n_r6": r"n_{r6}",
    "C_A0": r"C_{A0}",
    "y_A0": r"y_{A0}",
    "ξ_3": r"\xi_3",
    "n_t0": r"n_{t0}",
    "F_A0": r"F_{A0}",
    "Δ t_2": r"\Delta t_2",
    "Δ X": r"\Delta X",
    "C_Bf": r"C_{Bf}",
    "C_Bo": r"C_{Bo}",
    "C_Bt": r"C_{Bt}",
    "V_ct": r"V_{ct}",
}

# The rate laws shared by the calculations of ideal reactors.
RATE_LAWS = [
    r"r = k C_A^n, \quad g = (1 - X)^n, \quad s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}} \quad \text{(power)}",
    r"r = k_2 C_A C_B, \quad g = (1 - X)(M_B - b X), \quad s = k_2 C_{A0} \quad \text{(two\_reactants)}",
    r"r = k_1 \left( C_A - \frac{C_B}{K} \right), \quad g = 1 - X - \frac{M_P + X}{K}, \quad s = k_1 \quad \text{(reversible)}",
]

REACTORS = {
    "mechanical/U-1001": {
        "group": "reaction-stoichiometry",
        "slug": "u-1001-conversion-yield-selectivity",
        "featured_case": "U-1001-V1",
        "guidance": (
            "Use this to evaluate a test run or to turn the conversion and the selectivity of a catalyst "
            "into the amount of product. A reactant that is missing from the balance points to an unknown "
            "by-product or a wrong analysis."
        ),
        "formulas_latex": [
            r"X = \frac{n_{A0} - n_A}{n_{A0}}, \quad n_r = X n_{A0}",
            r"n_f = n_t - n_{P0}, \quad Y = \frac{a \, n_f}{p \, n_{A0}}",
            r"S = \frac{a \, n_f}{p \, n_r}, \quad Y = X S",
            r"S_U = \frac{n_U}{u \, n_r}, \quad x_u = 1 - S - S_U, \quad R_P = \frac{n_f}{n_U}",
        ],
    },
    "mechanical/U-1002": {
        "group": "reaction-stoichiometry",
        "slug": "u-1002-limiting-reactant-excess",
        "featured_case": "U-1002-V1",
        "guidance": (
            "Use this before every other reactor calculation: conversions refer to the limiting reactant. "
            "Masses of the raw materials can be entered as they are weighed in."
        ),
        "formulas_latex": [
            r"n_i = \frac{m_i}{M_i} \quad \text{(by mass)}",
            r"\xi_m = \min \frac{n_i}{\nu_i}, \quad \xi = X \xi_m",
            r"e_i = \frac{n_i}{\nu_i \xi_m} - 1",
            r"n_{ri} = n_i - \nu_i \xi",
        ],
    },
    "mechanical/U-1003": {
        "group": "reaction-stoichiometry",
        "slug": "u-1003-concentration-from-conversion",
        "featured_case": "U-1003-V1",
        "guidance": (
            "Use this to put a rate law in terms of conversion, or to compare an analysis of the outlet "
            "with the conversion. For gases do not forget the inert part of the feed: it damps the change "
            "of volume."
        ),
        "formulas_latex": [
            r"\delta = c + d - b - 1, \quad \varepsilon = y_{A0} \, \delta \ \text{(gas)}, \quad \varepsilon = 0 \ \text{(liquid)}",
            r"C_f = C_{A0} \quad \text{or} \quad C_f = \frac{y_{A0} \, p_0}{R T_0}",
            r"R_v = (1 + \varepsilon X) \frac{T}{T_0} \frac{p_0}{p} \ \text{(gas)}, \quad R_v = 1 \ \text{(liquid)}",
            r"C_A = \frac{C_f (1 - X)}{R_v}, \quad C_B = \frac{C_f (\theta_B - b X)}{R_v}",
            r"C_C = \frac{C_f (\theta_C + c X)}{R_v}, \quad C_D = \frac{C_f (\theta_D + d X)}{R_v}",
            r"y_A = \frac{y_{A0} (1 - X)}{1 + \varepsilon X}",
        ],
    },
    "mechanical/U-1004": {
        "group": "reaction-stoichiometry",
        "slug": "u-1004-multiple-reactions-composition",
        "featured_case": "U-1004-V1",
        "guidance": (
            "Use this for a main reaction with side reactions, for example reforming with shift. The "
            "extent of a reaction is the amount of a species it forms divided by the coefficient of that "
            "species."
        ),
        "formulas_latex": [
            r"n_i = n_{i0} + \nu_{i1} \xi_1 + \nu_{i2} \xi_2 + \nu_{i3} \xi_3",
            r"n_t = \sum n_i, \quad y_i = \frac{n_i}{n_t}",
            r"X_1 = \frac{n_{10} - n_1}{n_{10}}",
            r"\sum_i \nu_{ij} M_i = 0 \quad \text{(check)}",
        ],
    },
    "mechanical/U-1006": {
        "group": "reaction-stoichiometry",
        "slug": "u-1006-recycle-purge-loop",
        "featured_case": "U-1006-V1",
        "guidance": (
            "Use this for ammonia and methanol loops and for hydrogenations with recycled gas. A smaller "
            "purge saves feed but raises the inert gas, and with it the flow and the pressure drop."
        ),
        "formulas_latex": [
            r"N = \frac{F (1 - y_F)}{1 - (1 - x_p)(1 - X_s)}, \quad I = \frac{F y_F}{x_p}",
            r"F_r = N + I, \quad y_R = \frac{I}{F_r}",
            r"P_g = x_p [N (1 - X_s) + I], \quad R_f = P_g \frac{1 - x_p}{x_p}, \quad R_r = \frac{R_f}{F}",
            r"L_r = x_p N (1 - X_s), \quad y_P = \frac{I}{N (1 - X_s) + I}",
            r"X_o = \frac{X_s N}{F (1 - y_F)}",
            r"x_p = \frac{y_F X_s}{(1 - y_F) \dfrac{y_L}{1 - y_L} - y_F (1 - X_s)} \quad \text{for} \ y_R = y_L",
        ],
    },
    "mechanical/U-1007": {
        "group": "reaction-stoichiometry",
        "slug": "u-1007-feed-from-annual-output",
        "featured_case": "U-1007-V1",
        "guidance": (
            "Use this as the first step of a plant design. Take the operating time from the plan, often "
            "7,200 to 8,000 hours a year for continuous plants. The feed then goes into the volume of the "
            "reactor."
        ),
        "formulas_latex": [
            r"m_h = \frac{1000 \, m_a}{h_a}, \quad F_P = \frac{m_h}{\eta_r M_P}",
            r"F_{A0} = \frac{a F_P}{p X S}, \quad m_r = \frac{F_{A0} M_A}{w_A}, \quad e_r = \frac{1000 \, m_r}{m_h}",
            r"N_b = N_r \left\lfloor \frac{h_a}{\tau_c} \right\rfloor",
            r"m_b = \frac{1000 \, m_a}{N_b}, \quad m_c = \frac{m_b e_r}{1000}",
        ],
    },
    "mechanical/U-2001": {
        "group": "reaction-kinetics",
        "slug": "u-2001-arrhenius-equation",
        "featured_case": "U-2001-V1",
        "guidance": (
            "Use this to carry a rate constant from the laboratory to the temperature of the plant. The "
            "old rule that ten degrees double the rate holds only near 50 kJ/mol at room temperature."
        ),
        "formulas_latex": [
            r"k_b = k_a \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_a} - \frac{1}{T_b} \right) \right], \quad R_k = \frac{k_b}{k_a}",
            r"A = k_a e^{E_a / (R T_a)}, \quad k_b = A e^{-E_a / (R T_b)}",
            r"\frac{1}{T_b} = \frac{1}{T_a} - \frac{R}{E_a} \ln R_g",
            r"\Delta t_2 = \frac{1}{\dfrac{1}{T_b} - \dfrac{R}{E_a} \ln 2} - T_b",
        ],
    },
    "mechanical/U-2002": {
        "group": "reaction-kinetics",
        "slug": "u-2002-activation-energy-fit",
        "featured_case": "U-2002-V1",
        "guidance": (
            "Use this with tests at three temperatures or more that span at least 20 to 30 degrees. Give "
            "the rate constants with all their digits, since small errors weigh heavily over a narrow "
            "range."
        ),
        "formulas_latex": [
            r"x_i = \frac{1}{T_i}, \quad y_i = \ln k_i",
            r"b = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2}, \quad E_a = -b R",
            r"B = \bar{y} - b \bar{x}, \quad A = e^B",
            r"s_E = R \sqrt{\frac{\sum (y_i - B - b x_i)^2}{(N - 2) \sum (x_i - \bar{x})^2}}",
            r"r_2 = 1 - \frac{\sum (y_i - B - b x_i)^2}{\sum (y_i - \bar{y})^2}",
            r"k_x = \exp \left( B + \frac{b}{T_x} \right)",
        ],
    },
    "mechanical/U-2004": {
        "group": "reaction-kinetics",
        "slug": "u-2004-half-life-reaction-time",
        "featured_case": "U-2004-V1",
        "guidance": (
            "Use this for decay, hydrolysis and storage questions and to turn a half-life from a data "
            "sheet into a rate constant. If the order is not known, compare the first two half-lives: "
            "equal means first order, doubled means second."
        ),
        "formulas_latex": [
            r"s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}, \quad r_s = s C_{A0}",
            r"G(X) = \frac{(1 - X)^{1-n} - 1}{n - 1}, \quad G(X) = -\ln (1 - X) \ \text{for} \ n = 1",
            r"t_1 = \frac{G(0.5)}{s}, \quad t_X = \frac{G(X_g)}{s}",
            r"t_2 = 2^{n-1} t_1",
            r"G(X) = s \, t_g, \quad C_A = C_{A0} (1 - X)",
        ],
    },
    "mechanical/U-2005": {
        "group": "reaction-kinetics",
        "slug": "u-2005-reversible-net-rate",
        "featured_case": "U-2005-V1",
        "guidance": (
            "Use this to see whether more catalyst still helps. Above an approach of about 0.9 the outlet "
            "is held back by equilibrium, and only another temperature, pressure or the removal of a "
            "product changes it."
        ),
        "formulas_latex": [
            r"Q = \frac{C_C^c C_D^d}{C_A^a C_B^b}",
            r"\beta = \frac{Q}{K_c}",
            r"r_r = \beta r_f, \quad r = r_f (1 - \beta)",
            r"\Delta G = R T \ln \beta",
        ],
    },
    "mechanical/U-2205": {
        "group": "reaction-kinetics",
        "slug": "u-2205-space-velocity-conversion",
        "featured_case": "U-2205-V1",
        "guidance": (
            "Use this to size a bed from the space velocity in the data sheet of the catalyst, or to "
            "compare two plants. Ask for the standard conditions that belong to a quoted figure."
        ),
        "formulas_latex": [
            r"q_s = q_r \frac{p}{p_n} \frac{T_n}{T} \quad \text{(gas)}",
            r"S_v = \frac{q_s}{V} \ \text{(gas)}, \quad S_v = \frac{q_r}{V} \ \text{(liquid)}",
            r"\tau = \frac{3600 \, V}{q_r}, \quad \tau_v = \varepsilon_b \tau",
            r"W_c = \rho_b V, \quad S_m = \frac{m_f}{W_c}",
        ],
    },
    "mechanical/U-3001": {
        "group": "ideal-reactors",
        "slug": "u-3001-batch-reactor-time",
        "featured_case": "U-3001-V1",
        "guidance": (
            "Use this for a stirred vessel that is filled, reacts and is emptied. The last few percent of "
            "conversion take most of the time, so look at the rate at the end before the target is set."
        ),
        "formulas_latex": [
            *RATE_LAWS,
            r"G(X) = \int_0^X \frac{dX}{g(X)}",
            r"t = \frac{G(X)}{s}",
            r"C_A = C_{A0} (1 - X), \quad r_m = \frac{C_{A0} X}{t}",
            r"\begin{gathered} X_m = 1 \ \text{(power)}, \quad X_m = \min \left( 1, \frac{M_B}{b} \right) \ \text{(two\_reactants)} \\ X_m = \frac{K - M_P}{1 + K} \ \text{(reversible)} \end{gathered}",
        ],
    },
    "mechanical/U-3002": {
        "group": "ideal-reactors",
        "slug": "u-3002-batch-time-rate-table",
        "featured_case": "U-3002-V1",
        "guidance": (
            "Use this when the rate law is not known. A batch that warms up on its way can be entered as "
            "well, if the rates were measured along the same path."
        ),
        "formulas_latex": [
            r"t = C_{A0} \int \frac{dX}{r}",
            r"t_s = C_{A0} \sum \frac{X_{i+1} - X_i}{2} \left( \frac{1}{r_{i+1}} + \frac{1}{r_i} \right)",
            r"r_m = \frac{C_{A0} \Delta X}{t}, \quad C_A = C_{A0} (1 - X_N)",
        ],
    },
    "mechanical/U-3005": {
        "group": "ideal-reactors",
        "slug": "u-3005-semibatch-dosing-accumulation",
        "featured_case": "U-3005-V1",
        "guidance": (
            "Use this for exothermic reactions in which one reactant is dosed to keep the heat in hand. A "
            "small accumulation means the reaction stops when the feed stops. Heat more or dose more "
            "slowly to lower it."
        ),
        "formulas_latex": [
            r"n_{A0} = C_{A0} V_0, \quad n_B = M_B n_{A0}, \quad q_f = \frac{n_B}{C_{Bf} t_d}",
            r"V = V_0 + q_f \min (t, t_d)",
            r"\frac{dn}{dt} = \frac{k_2 (n_{A0} - n) \left[ n_B \min (t / t_d, 1) - n \right]}{V}",
            r"X_A = \frac{n}{n_{A0}}, \quad X_B = \frac{n}{n_B}, \quad C_C = \frac{n}{V}",
            r"C_A = \frac{n_{A0} - n}{V}, \quad C_B = \frac{n_B \min (t / t_d, 1) - n}{V}, \quad r = k_2 C_A C_B",
            r"x = \min \left( \frac{t}{t_d}, 1 \right) - \frac{n}{n_B}, \quad x_m = \max x(t), \quad x_e = x(t_d)",
        ],
    },
    "mechanical/U-3007": {
        "group": "ideal-reactors",
        "slug": "u-3007-series-reaction-optimum",
        "featured_case": "U-3007-V1",
        "guidance": (
            "Use this for oxidations, chlorinations and hydrogenations that go too far if they run too "
            "long. A batch or a tubular reactor always gives more of the intermediate than one stirred "
            "tank."
        ),
        "formulas_latex": [
            r"C_A = C_{A0} e^{-k_1 t}",
            r"C_B = C_{A0} \frac{k_1 (e^{-k_1 t} - e^{-k_2 t})}{k_2 - k_1}, \quad C_B = C_{A0} k_1 t e^{-k_1 t} \ \text{for} \ k_1 = k_2",
            r"C_C = C_{A0} - C_A - C_B",
            r"t_o = \frac{\ln (k_1 / k_2)}{k_1 - k_2}, \quad t_o = \frac{1}{k_1} \ \text{for} \ k_1 = k_2",
            r"Y_o = \frac{C_B (t_o)}{C_{A0}} = e^{-k_2 t_o}, \quad X_o = 1 - e^{-k_1 t_o}, \quad S_o = \frac{Y_o}{X_o}",
            r"C_{Bt} = \frac{C_{A0} k_1 \tau}{(1 + k_1 \tau)(1 + k_2 \tau)}",
            r"\tau_o = \frac{1}{\sqrt{k_1 k_2}}, \quad Y_t = \frac{1}{\left( 1 + \sqrt{k_2 / k_1} \right)^2}",
        ],
    },
    "mechanical/U-3101": {
        "group": "ideal-reactors",
        "slug": "u-3101-cstr-volume-conversion",
        "featured_case": "U-3101-V1",
        "guidance": (
            "Use this for liquid reactions with even temperature and easy control. For high conversion "
            "one tank grows very large; then take several in a row, see mechanical/U-3102, or a tubular "
            "reactor."
        ),
        "formulas_latex": [
            *RATE_LAWS,
            r"\tau = \frac{X}{s \, g(X)} = \frac{C_{A0} X}{r_e}, \quad r_e = s \, C_{A0} \, g(X)",
            r"V = \frac{q \tau}{60}",
            r"V_p = \frac{q \, G(X)}{60 \, s}, \quad G(X) = \int_0^X \frac{dX}{g}, \quad R_V = \frac{V}{V_p}",
            r"C_A = C_{A0} (1 - X), \quad F_X = q C_{A0} X",
        ],
    },
    "mechanical/U-3102": {
        "group": "ideal-reactors",
        "slug": "u-3102-cstr-series-cascade",
        "featured_case": "U-3102-V1",
        "guidance": (
            "Use this when one stirred tank gets too large. Three to five tanks already come close to a "
            "tubular reactor. Beyond that the price of more vessels outweighs the volume saved."
        ),
        "formulas_latex": [
            *RATE_LAWS,
            r"X_i - X_{i-1} = s \, \tau_i \, g(X_i), \quad X_0 = 0, \quad \tau_i = \frac{60 \, V_i}{q}",
            r"V_t = N V_i, \quad \tau = N \tau_i",
            r"V_1 = \frac{q X}{60 \, s \, g(X)}, \quad V_p = \frac{q \, G(X)}{60 \, s}, \quad G(X) = \int_0^X \frac{dX}{g}",
            r"C_A = C_{A0} (1 - X)",
        ],
    },
    "mechanical/U-3201": {
        "group": "ideal-reactors",
        "slug": "u-3201-plug-flow-reactor-volume",
        "featured_case": "U-3201-V1",
        "guidance": (
            "Use this for liquids, and for gases that react without a change of the moles. Then give the "
            "tube its diameter and length in mechanical/U-3204."
        ),
        "formulas_latex": [
            *RATE_LAWS,
            r"\tau = \frac{G(X)}{s}, \quad G(X) = \int_0^X \frac{dX}{g(X)}",
            r"V = \frac{q \tau}{60}",
            r"V_t = \frac{q X}{60 \, s \, g(X)}",
            r"C_A = C_{A0} (1 - X), \quad F_X = q C_{A0} X, \quad r_e = s \, C_{A0} \, g(X)",
        ],
    },
    "mechanical/U-3202": {
        "group": "ideal-reactors",
        "slug": "u-3202-gas-plug-flow-expansion",
        "featured_case": "U-3202-V1",
        "guidance": (
            "Use this for cracking, dehydrogenation and other gas reactions whose moles change. Growing "
            "moles push the gas out faster and need more volume. Inert gas in the feed softens the "
            "effect."
        ),
        "formulas_latex": [
            r"\varepsilon = y_{A0} \, \delta, \quad s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"C_A = \frac{C_{A0} (1 - X)}{1 + \varepsilon X}, \quad q_e = q (1 + \varepsilon X)",
            r"\tau = \frac{1}{s} \int_0^X \left( \frac{1 + \varepsilon X}{1 - X} \right)^n dX, \quad V = \frac{q \tau}{60}",
            r"\tau = \frac{1}{s} \left[ (1 + \varepsilon) \ln \frac{1}{1 - X} - \varepsilon X \right] \quad (n = 1)",
            r"t_r = \frac{1}{s} \int_0^X \frac{(1 + \varepsilon X)^{n-1}}{(1 - X)^n} dX",
            r"V_t = \frac{q X (1 + \varepsilon X)^n}{60 \, s \, (1 - X)^n}",
        ],
    },
    "mechanical/U-3203": {
        "group": "ideal-reactors",
        "slug": "u-3203-levenspiel-plot-volumes",
        "featured_case": "U-3203-V1",
        "guidance": (
            "Use this for rates that first rise and then fall with conversion, as in adiabatic and "
            "autocatalytic reactions. There a stirred tank up to the highest rate and a tube behind it "
            "need the least volume."
        ),
        "formulas_latex": [
            r"V_p = F_{A0} \int_{X_1}^{X_N} \frac{dX}{r}",
            r"V_t = \frac{F_{A0} (X_N - X_1)}{r_N}, \quad R_V = \frac{V_t}{V_p}",
            r"V_c = \min_i F_{A0} \left[ \frac{X_i - X_1}{r_i} + \int_{X_i}^{X_N} \frac{dX}{r} \right]",
            r"X_s = X_i \ \text{of this minimum}, \quad V_{ct} = \frac{F_{A0} (X_s - X_1)}{r_s}",
        ],
    },
    "mechanical/U-3204": {
        "group": "ideal-reactors",
        "slug": "u-3204-tubular-reactor-dimensions",
        "featured_case": "U-3204-V1",
        "guidance": (
            "Use this after the volume is known. Aim at a Reynolds number above 10,000, so that the "
            "velocity is even over the tube, and check that the pressure drop can be paid for."
        ),
        "formulas_latex": [
            r"d = \sqrt{\frac{4 q}{\pi N_t u}} \quad \text{or} \quad u = \frac{4 q}{\pi N_t d^2}",
            r"L = \frac{4 V}{\pi N_t d^2}, \quad \tau = \frac{V}{q}, \quad R_L = \frac{L}{d}",
            r"Re = \frac{\rho u d}{\mu}, \quad f = \frac{64}{Re} \ (Re < 2000)",
            r"\frac{1}{\sqrt{f}} = -2 \lg \left( \frac{k_s}{3.7 \, d} + \frac{2.51}{Re \sqrt{f}} \right) \ (Re \ge 2000)",
            r"\Delta p = \left( f \frac{L}{d} + \zeta \right) \frac{\rho u^2}{2}",
        ],
    },
    "mechanical/U-3206": {
        "group": "ideal-reactors",
        "slug": "u-3206-packed-bed-catalyst-mass",
        "featured_case": "U-3206-V1",
        "guidance": (
            "Use this to see whether the pressure drop costs conversion. It hits high orders and long "
            "narrow beds hardest. If the extra catalyst is large, take larger particles or a wider and "
            "shorter bed."
        ),
        "formulas_latex": [
            r"\alpha = \frac{1 - \pi_c^2}{W_r}, \quad \varepsilon = y_{A0} \, \delta",
            r"\frac{dX}{dW} = \frac{r_0}{F_{A0}} \left[ \frac{(1 - X) \, \pi_p}{1 + \varepsilon X} \right]^n",
            r"\frac{d\pi_p}{dW} = -\frac{\alpha (1 + \varepsilon X)}{2 \, \pi_p}",
            r"\pi_p = \sqrt{1 - \alpha W} \quad (\varepsilon = 0)",
            r"W_n = \frac{F_{A0}}{r_0} \int_0^X \left( \frac{1 + \varepsilon X}{1 - X} \right)^n dX, \quad x_W = \frac{W}{W_n} - 1",
            r"r_e = r_0 \left[ \frac{(1 - X) \, \pi_p}{1 + \varepsilon X} \right]^n",
        ],
    },
    "mechanical/U-4001": {
        "group": "residence-time",
        "slug": "u-4001-pulse-tracer-rtd",
        "featured_case": "U-4001-V1",
        "guidance": (
            "Use this to test a running reactor for dead zones and short cuts. A mean time well below "
            "volume over flow means dead volume. The variance then goes into mechanical/U-4101 or "
            "mechanical/U-4102 for the conversion."
        ),
        "formulas_latex": [
            r"A_C = \int C \, dt, \quad E = \frac{C}{A_C}",
            r"t_m = \int t E \, dt, \quad \sigma_2 = \int (t - t_m)^2 E \, dt, \quad \sigma = \sqrt{\sigma_2}",
            r"s_3 = \frac{1}{\sigma^3} \int (t - t_m)^3 E \, dt",
            r"\tau = \frac{60 \, V}{q}, \quad x_d = 1 - \frac{t_m}{\tau}, \quad N = \frac{t_m^2}{\sigma_2}",
            r"R_T = \frac{q A_C}{60 \, m_T}",
            r"F = \int_0^{t_g} E \, dt",
        ],
    },
    "mechanical/U-4002": {
        "group": "residence-time",
        "slug": "u-4002-step-tracer-rtd",
        "featured_case": "U-4002-V1",
        "guidance": (
            "Use this if the feed can be switched to one with a dye, a salt or another gas. Switching off "
            "is often the cleaner test, since the feed is then free of tracer for certain."
        ),
        "formulas_latex": [
            r"F = \frac{C}{C_0} \ \text{(on)}, \quad F = 1 - \frac{C}{C_0} \ \text{(off)}",
            r"t_m = \int_0^\infty (1 - F) \, dt",
            r"\sigma_2 = 2 \int_0^\infty t (1 - F) \, dt - t_m^2, \quad \sigma = \sqrt{\sigma_2}",
            r"\tau = \frac{60 \, V}{q}, \quad x_d = 1 - \frac{t_m}{\tau}, \quad N = \frac{t_m^2}{\sigma_2}",
            r"F(t_{10}) = 0.1, \quad F(t_{50}) = 0.5, \quad F(t_{90}) = 0.9",
        ],
    },
    "mechanical/U-4003": {
        "group": "residence-time",
        "slug": "u-4003-ideal-reactor-rtd",
        "featured_case": "U-4003-V1",
        "guidance": (
            "Use this to judge how long a change of grade or a wash-out takes, or to compare a tracer "
            "curve with an ideal reactor. One stirred tank still holds 5 % of the old feed after three "
            "space times."
        ),
        "formulas_latex": [
            r"F = 1 - e^{-t / \tau}, \quad E = \frac{e^{-t / \tau}}{\tau}, \quad \sigma = \tau \quad \text{(stirred\_tank)}",
            r"\begin{gathered} z = \frac{N t}{\tau}, \quad F = 1 - e^{-z} \sum_{i=0}^{N-1} \frac{z^i}{i!} \quad \text{(tanks\_in\_series)} \\ E = \frac{N}{\tau} \frac{z^{N-1} e^{-z}}{(N-1)!}, \quad \sigma = \frac{\tau}{\sqrt{N}} \end{gathered}",
            r"F = 1 - \frac{\tau^2}{4 t^2}, \quad E = \frac{\tau^2}{2 t^3} \ \left( t \ge \frac{\tau}{2} \right), \quad t_f = \frac{\tau}{2} \quad \text{(laminar\_tube)}",
            r"W = 1 - F",
        ],
    },
    "mechanical/U-4101": {
        "group": "residence-time",
        "slug": "u-4101-tanks-in-series-conversion",
        "featured_case": "U-4101-V1",
        "guidance": (
            "Use this after a tracer test to see how much conversion the reactor loses against an ideal "
            "one. It gives nearly the same as the dispersion model in mechanical/U-4103 and is simpler."
        ),
        "formulas_latex": [
            r"N = \frac{t_m^2}{\sigma_2}",
            r"Da = k_1 t_m, \quad X = 1 - \frac{1}{(1 + Da / N)^N}",
            r"X_p = 1 - e^{-Da}, \quad X_t = \frac{Da}{1 + Da}",
            r"R_V = \frac{Da}{-\ln (1 - X)}",
        ],
    },
    "mechanical/U-4102": {
        "group": "residence-time",
        "slug": "u-4102-dispersion-peclet-number",
        "featured_case": "U-4102-V1",
        "guidance": (
            "Use this for tubes and packed beds after a tracer test. A Peclet number above 100 is close "
            "to plug flow. For the conversion go on to mechanical/U-4103."
        ),
        "formulas_latex": [
            r"s_r = \frac{\sigma_2}{t_m^2}",
            r"s_r = \frac{2}{Pe} - \frac{2}{Pe^2} (1 - e^{-Pe}), \quad \tau = t_m \quad \text{(closed)}",
            r"s_r = \frac{2 Pe + 8}{(Pe + 2)^2}, \quad \tau = \frac{t_m}{1 + 2 / Pe} \quad \text{(open)}",
            r"u = \frac{L}{60 \, \tau}, \quad D_a = \frac{u L}{Pe}, \quad N = \frac{1}{s_r}",
        ],
    },
    "mechanical/U-4103": {
        "group": "residence-time",
        "slug": "u-4103-dispersion-model-conversion",
        "featured_case": "U-4103-V1",
        "guidance": (
            "Use this to add a margin to an ideal reactor. The loss is small at moderate conversion and "
            "large near full conversion, where the volume may have to grow by half."
        ),
        "formulas_latex": [
            r"Da = k_1 \tau, \quad q = \sqrt{1 + \frac{4 Da}{Pe}}",
            r"X = 1 - \frac{4 q \, e^{Pe / 2}}{(1 + q)^2 e^{Pe \, q / 2} - (1 - q)^2 e^{-Pe \, q / 2}}",
            r"X_p = 1 - e^{-Da}, \quad X_t = \frac{Da}{1 + Da}",
            r"R_V = \frac{Da}{-\ln (1 - X)}",
        ],
    },
    "mechanical/U-4104": {
        "group": "residence-time",
        "slug": "u-4104-taylor-aris-dispersion",
        "featured_case": "U-4104-V1",
        "guidance": (
            "Use this for capillaries, microreactors and sample lines. In liquids faster flow spreads a "
            "pulse more, because diffusion across the tube is slow. Thin tubes help with the square of "
            "the diameter."
        ),
        "formulas_latex": [
            r"D_a = D_m + \frac{u^2 R^2}{48 \, D_m}, \quad R = \frac{d}{2}, \quad R_D = \frac{D_a}{D_m}",
            r"u_o = \frac{\sqrt{48} \, D_m}{R}",
            r"\tau = \frac{L}{u}, \quad Pe = \frac{u L}{D_a}, \quad \sigma = \tau \sqrt{\frac{2}{Pe}}",
            r"t_r = \frac{R^2}{14.68 \, D_m}, \quad L_n = 5 \, u \, t_r",
            r"Re = \frac{u d}{\nu}",
        ],
    },
}
