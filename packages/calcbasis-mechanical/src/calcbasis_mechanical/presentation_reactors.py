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
    "reaction-heat": {
        "name": "Reaction heat and equilibrium",
        "name_zh": "反应热与化学平衡",
        "description": (
            "Properties of ideal gases from the NASA data, heat of reaction at any temperature, adiabatic "
            "temperature rise of gases and liquids, equilibrium constants, equilibrium conversion of "
            "gases and liquids, adiabatic equilibrium, and the water-gas shift."
        ),
    },
    "reactor-heat": {
        "name": "Heat and temperature of reactors",
        "name_zh": "反应器的热量与温度",
        "description": (
            "Cooling duty and area, adiabatic and cooled stirred tanks, several steady states with "
            "ignition and extinction, adiabatic batches and tubes, beds with cooling in between, dosing "
            "limited by the cooling, reflux cooling and scale-up."
        ),
    },
    "catalyst-particles": {
        "name": "Catalyst particles and beds",
        "name_zh": "催化剂颗粒与床层",
        "description": (
            "Effective diffusivity, Thiele modulus and effectiveness factor, the criteria of Weisz-Prater "
            "and Mears, mass transfer to particles, beds under transfer control, and the proportions of a "
            "catalyst bed."
        ),
    },
    "reaction-safety": {
        "name": "Reaction safety",
        "name_zh": "反应安全",
        "description": (
            "Highest temperature after loss of cooling, time to maximum rate of a decomposition, time "
            "left to act, and emergency cooling with cold liquid."
        ),
    },
    "treatment-reactors": {
        "name": "Reactors for waste gas and water",
        "name_zh": "废气与水处理反应器",
        "description": (
            "Catalytic and noncatalytic NOx removal with ammonia or urea, thermal and catalytic "
            "incinerators for organics, the explosive limit of waste gas, disinfection contact tanks and ultraviolet reactors."
        ),
    },
    "multiphase-reactors": {
        "name": "Gas-liquid, gas-solid and slurry reactors",
        "name_zh": "气液、气固与浆态反应器",
        "description": (
            "Bubble columns: gas holdup, flow regime, interfacial area and mass transfer. Shrinking core "
            "model for solids that react with a gas, fluidized beds, slurry reactors and hydrogenation."
        ),
    },
    "polymer-reactors": {
        "name": "Polymerization",
        "name_zh": "聚合反应",
        "description": (
            "Chain length by the Carothers equation, rate and chain length of free radical "
            "polymerization, copolymer composition with its drift, and heat and cooling load of a "
            "polymerization reactor."
        ),
    },
    "electrochemical-reactors": {
        "name": "Electrochemical reactors",
        "name_zh": "电化学反应器",
        "description": (
            "Yield, current efficiency and energy by the law of Faraday, conversion at the limiting "
            "current, and size of an electrolysis plant with its rectifier."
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
    "Δ H_A": r"\Delta H_A",
    "Δ H_R": r"\Delta H_R",
    "Δ H_c": r"\Delta H_c",
    "Δ C_p": r"\Delta C_p",
    "Δ t_ad": r"\Delta t_{ad}",
    "Δ t_g": r"\Delta t_g",
    "k_ln": r"k_{ln}",
    "Δ G_r": r"\Delta G_r",
    "Δ ν": r"\Delta \nu",
    "Δ H_T": r"\Delta H_T",
    "F_CO": r"F_{CO}",
    "Δ t_a": r"\Delta t_a",
    "y_CO": r"y_{CO}",
    "F_CO1": r"F_{CO1}",
    "F_C1": r"F_{C1}",
    "r_20": r"r_{20}",
    "r_21": r"r_{21}",
    "r_22": r"r_{22}",
    "r_23": r"r_{23}",
    "p_Am": r"p_{Am}",
    "C_B0": r"C_{B0}",
    "Δ β": r"\Delta \beta",
    "Δ E": r"\Delta E",
    "Δ t_u": r"\Delta t_u",
    "Δ t_m": r"\Delta t_m",
    "D_AB": r"D_{AB}",
    "N_WP": r"N_{WP}",
    "R_95": r"R_{95}",
    "Δ p_max": r"\Delta p_{max}",
    "Δ t_d": r"\Delta t_d",
    "t_24": r"t_{24}",
    "Δ t_s": r"\Delta t_s",
    "Δ_24": r"\Delta_{24}",
    "Δ t_b": r"\Delta t_b",
    "Δ p_b": r"\Delta p_b",
    "t_ac": r"t_{ac}",
    "t_nr": r"t_{nr}",
    "Δ t_c": r"\Delta t_c",
    "Δ t_o": r"\Delta t_o",
    "Δ t_k": r"\Delta t_k",
    "s_CO": r"s_{CO}",
    "y_O2": r"y_{O2}",
    "ε_mf": r"\varepsilon_{mf}",
    "u_br": r"u_{br}",
    "K_bc": r"K_{bc}",
    "K_ce": r"K_{ce}",
    "κ_e": r"\kappa_e",
    "η_V": r"\eta_V",
    "Δ H_1": r"\Delta H_1",
    "Δ H_m": r"\Delta H_m",
    "y_1e": r"y_{1e}",
    "y_2e": r"y_{2e}",
    "y_3e": r"y_{3e}",
    "C_P0": r"C_{P0}",
    "k_d0": r"k_{d0}",
    "q_1b": r"q_{1b}",
    "ε_AY": r"\varepsilon_{AY}",
    "ε_H": r"\varepsilon_H",
    "ε_HK": r"\varepsilon_{HK}",
    "ε_H8": r"\varepsilon_{H8}",
    "ε_K": r"\varepsilon_K",
    "ε_R": r"\varepsilon_R",
    "ε_S": r"\varepsilon_S",
    "ε_G": r"\varepsilon_G",
    "ε_Sa": r"\varepsilon_{Sa}",
    "ε_La": r"\varepsilon_{La}",
    "CT": r"CT",
    "E_EO": r"E_{EO}",
    "E_EM": r"E_{EM}",
    "ρ·c_p": r"ρ·c_p",
    "Δ t_P": r"\Delta t_P",
    "Pe_p": r"Pe_p",
    "Pe_H": r"Pe_H",
    "Pe_m": r"Pe_m",
    "Pe_s": r"Pe_s",
    "u_Lr": r"u_{Lr}",
    "u_Ld": r"u_{Ld}",
    "k_G·a": r"k_{G·a}",
    "k_L·a": r"k_{L·a}",
    "k_c·a": r"k_{c·a}",
    "Δ p_L": r"\Delta p_L",
    "Δ p_E": r"\Delta p_E",
    "We_L": r"We_L",
    "Ga_B": r"Ga_B",
    "Re_B": r"Re_B",
    "ω_1": r"\omega_1",
    "Δ v": r"\Delta v",
    "Δ t_C": r"\Delta t_C",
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
    "mechanical/U-1101": {
        "group": "reaction-heat",
        "slug": "u-1101-gas-enthalpy-entropy",
        "featured_case": "U-1101-V1",
        "guidance": (
            "Use this for heat balances of gases over a wide range of temperature. Differences of the "
            "enthalpy between species already contain the heat of reaction."
        ),
        "formulas_latex": [
            r"\frac{C_p}{R} = \frac{a_1}{T^2} + \frac{a_2}{T} + a_3 + a_4 T + a_5 T^2 + a_6 T^3 + a_7 T^4",
            r"\frac{H}{R T} = -\frac{a_1}{T^2} + \frac{a_2 \ln T}{T} + a_3 + \frac{a_4 T}{2} + \frac{a_5 T^2}{3} + \frac{a_6 T^3}{4} + \frac{a_7 T^4}{5} + \frac{b_1}{T}",
            r"\frac{S}{R} = -\frac{a_1}{2 T^2} - \frac{a_2}{T} + a_3 \ln T + a_4 T + \frac{a_5 T^2}{2} + \frac{a_6 T^3}{3} + \frac{a_7 T^4}{4} + b_2 - \ln \frac{p}{1 \, \text{bar}}",
        ],
    },
    "mechanical/U-1102": {
        "group": "reaction-heat",
        "slug": "u-1102-reaction-heat-formation",
        "featured_case": "U-1102-V1",
        "guidance": (
            "Use this when the enthalpies of formation are known, also for liquids and solids. Take the "
            "state seriously: water as a liquid releases 44 kJ/mol more than steam."
        ),
        "formulas_latex": [
            r"\Delta H = \sum \nu_i H_i",
            r"\Delta H_A = \frac{\Delta H}{|\nu_1|}, \quad q_m = -\frac{1000 \, \Delta H_A}{M_1}",
            r"Q = -\frac{F_r \, \Delta H_A}{3.6}",
            r"\sum \nu_i M_i = 0 \quad \text{(check)}",
        ],
    },
    "mechanical/U-1103": {
        "group": "reaction-heat",
        "slug": "u-1103-reaction-heat-temperature",
        "featured_case": "U-1103-V1",
        "guidance": (
            "Use this when tables give the heat of reaction at 25 °C and the reactor runs hot. The "
            "correction is often only a few per cent, but it grows if the reaction changes the number of "
            "moles."
        ),
        "formulas_latex": [
            r"\Delta H = \Delta H_R + \Delta H_c, \quad \Delta H_c = \int_{T_R}^{T} \sum \nu_i C_{pi} \, dT",
            r"\Delta H_c = \frac{1}{1000} \sum \nu_i \left[ a_i (T - T_R) + \frac{b_i}{2} (T^2 - T_R^2) + \frac{c_i}{3} (T^3 - T_R^3) \right]",
            r"\Delta C_p = \frac{1000 \, \Delta H_c}{T - T_R}",
        ],
    },
    "mechanical/U-1105": {
        "group": "reaction-heat",
        "slug": "u-1105-adiabatic-gas-outlet",
        "featured_case": "U-1105-V1",
        "guidance": (
            "Use this for a catalyst bed without cooling. Enter inert gases with the coefficient 0: they "
            "take up heat and keep the temperature down."
        ),
        "formulas_latex": [
            r"\xi = \frac{X F_1}{|\nu_1|}, \quad F_{i,out} = F_i + \nu_i \xi",
            r"\sum F_i H_i(T_0) = \sum F_{i,out} H_i(T_1) + 3600 \, Q_c",
            r"Q_r = -\frac{\xi}{3600} \sum \nu_i H_i(T_0)",
        ],
    },
    "mechanical/U-1106": {
        "group": "reaction-heat",
        "slug": "u-1106-adiabatic-liquid-rise",
        "featured_case": "U-1106-V1",
        "guidance": (
            "Use this first when the safety of a batch or semi-batch process is looked at. In a "
            "semi-batch process the share comes from mechanical/U-3101 as the reactant that has piled up."
        ),
        "formulas_latex": [
            r"q = \frac{1000 (-\Delta H) C_{A0}}{\rho}",
            r"\Delta t_{ad} = \frac{q}{c_p}, \quad \Delta t = X_a \, \Delta t_{ad}, \quad t_1 = t_0 + \Delta t",
            r"\Delta t_g = t_g - t_1, \quad X_g = \frac{t_g - t_0}{\Delta t_{ad}}",
        ],
    },
    "mechanical/U-1201": {
        "group": "reaction-heat",
        "slug": "u-1201-equilibrium-constant-gibbs",
        "featured_case": "U-1201-V1",
        "guidance": (
            "Use this to see whether a gas reaction can run at all at a temperature. Then take the "
            "constant to mechanical/U-1203 for the conversion."
        ),
        "formulas_latex": [
            r"\Delta H = \sum \nu_i H_i(T), \quad \Delta S = \sum \nu_i S_i(T)",
            r"\Delta G_r = \Delta H - T \Delta S, \quad k_{ln} = -\frac{\Delta G_r}{R T}",
            r"K_p = e^{k_{ln}} = \prod \left( \frac{p_i}{1 \, \text{bar}} \right)^{\nu_i}",
        ],
    },
    "mechanical/U-1202": {
        "group": "reaction-heat",
        "slug": "u-1202-vant-hoff-equation",
        "featured_case": "U-1202-V1",
        "guidance": (
            "Use this for the equilibrium at the temperature of the plant when one value is known. A "
            "reaction that releases heat loses equilibrium conversion as it gets hotter."
        ),
        "formulas_latex": [
            r"\ln \frac{K_T}{K_R} = \frac{\Delta H - T_R \Delta C_p}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) + \frac{\Delta C_p}{R} \ln \frac{T}{T_R}",
            r"\Delta H_T = \Delta H_R + \Delta C_p (T - T_R)",
        ],
    },
    "mechanical/U-1203": {
        "group": "reaction-heat",
        "slug": "u-1203-gas-equilibrium-conversion",
        "featured_case": "U-1203-V1",
        "guidance": (
            "Use this to see how far a gas reaction can go. Higher pressure helps reactions that lose "
            "moles; inert gas has the effect of a lower pressure."
        ),
        "formulas_latex": [
            r"F_{i,e} = F_i + \nu_i \xi_e, \quad y_i = \frac{F_{i,e}}{F_t}",
            r"\prod \left( \frac{y_i \, p}{1 \, \text{bar}} \right)^{\nu_i} = \frac{K_p}{K_\varphi}",
            r"X_e = \frac{|\nu_1| \, \xi_e}{F_1}",
        ],
    },
    "mechanical/U-1204": {
        "group": "reaction-heat",
        "slug": "u-1204-liquid-equilibrium-conversion",
        "featured_case": "U-1204-V1",
        "guidance": (
            "Use this for esterifications and similar reactions. More of the second reactant pushes the "
            "conversion of the first one up; water in the raw materials pushes it down."
        ),
        "formulas_latex": [
            r"C_i = C_{i0} + \nu_i \xi_e",
            r"\prod C_i^{\nu_i} = K_c",
            r"X_e = \frac{|\nu_1| \, \xi_e}{C_{10}}",
        ],
    },
    "mechanical/U-1205": {
        "group": "reaction-heat",
        "slug": "u-1205-adiabatic-equilibrium",
        "featured_case": "U-1205-V1",
        "guidance": (
            "Use this to see how far one adiabatic bed can go. If the conversion is too low, cool between "
            "several beds as in mechanical/U-5103."
        ),
        "formulas_latex": [
            r"F_i = F_{i0} + \nu_i \xi, \quad X = \frac{|\nu_1| \, \xi}{F_{10}}",
            r"T = T_0 - \frac{\xi \, \Delta H(T_0)}{\sum (F_{i0} + \nu_i \xi) c_i}, \quad \Delta H(T_0) = \Delta H + \sum \nu_i c_i (T_0 - T_R)",
            r"\prod a_i^{\nu_i} = K(T), \quad a_i = y_i \, p \ \text{(gas)}, \quad a_i = C_i \ \text{(liquid)}",
        ],
    },
    "mechanical/U-1207": {
        "group": "reaction-heat",
        "slug": "u-1207-water-gas-shift",
        "featured_case": "U-1207-V1",
        "guidance": (
            "Use this for shift converters behind a reformer or a gasifier. The approach to equilibrium "
            "measured in operation shows how active the catalyst still is."
        ),
        "formulas_latex": [
            r"(F_C + \xi)(F_H + \xi) = K_w (F_{CO} - \xi)(F_w - \xi)",
            r"K_w = \exp \left[ -\frac{\sum \nu_i G_i(T)}{R T} \right], \quad T = T_1 + \Delta t_a",
            r"\sum F_{i0} H_i(T_0) = \sum F_i H_i(T_1) \quad \text{(adiabatic)}",
            r"X = \frac{\xi}{F_{CO}}, \quad y_{CO} = \frac{F_{CO} - \xi}{\sum F_{dry}}",
        ],
    },
    "mechanical/U-2003": {
        "group": "reaction-kinetics",
        "slug": "u-2003-rate-constant-units",
        "featured_case": "U-2003-V1",
        "guidance": (
            "Use this when a paper gives the rate per gram of catalyst and per bar and the reactor sizing "
            "needs mol/L. State the total order: the factor depends on it."
        ),
        "formulas_latex": [
            r"r = k C^n: \quad k_b = k_a f_k, \quad f_k = \frac{f_r}{f_C^n}",
            r"C = \frac{p}{R T}",
            r"r_V = \rho_b \, r_m",
        ],
    },
    "mechanical/U-2101": {
        "group": "reaction-kinetics",
        "slug": "u-2101-differential-method-order",
        "featured_case": "U-2101-V1",
        "guidance": (
            "Use this when the order is not known at all. Then fix the order at a reasonable value and "
            "take the rate constant from the integral method."
        ),
        "formulas_latex": [
            r"r_i = -\frac{dC}{dt} \quad \text{(parabola through three points)}",
            r"\ln r = \ln k + n \ln C",
            r"\ln k_h = \overline{\ln r - n_h \ln C}",
        ],
    },
    "mechanical/U-2102": {
        "group": "reaction-kinetics",
        "slug": "u-2102-integral-method-order",
        "featured_case": "U-2102-V1",
        "guidance": (
            "Use this to confirm an order that is expected and to get the rate constant. The order with a "
            "coefficient of determination closest to 1 fits best; close values mean that the test does "
            "not decide."
        ),
        "formulas_latex": [
            r"G = \frac{C^{1-n} - 1}{n - 1}, \quad G = -\ln C \ (n = 1): \quad G = G_0 + k t",
            r"t_h = \frac{2^{n-1} - 1}{k (n - 1) C_0^{n-1}}, \quad t_h = \frac{\ln 2}{k} \ (n = 1)",
            r"\ln t_h = \text{const.} + (1 - n) \ln C_0",
        ],
    },
    "mechanical/U-2201": {
        "group": "reaction-kinetics",
        "slug": "u-2201-langmuir-hinshelwood-rate",
        "featured_case": "U-2201-V1",
        "guidance": (
            "Use this when more reactant stops helping or a product slows the reaction down. The apparent "
            "order shows it: near 1 at low pressure, 0 or below when the surface is full."
        ),
        "formulas_latex": [
            r"s = 1 + K_A p_A + K_B p_B + K_C p_C, \quad \theta_v = \frac{1}{s}, \quad \theta_i = \frac{K_i p_i}{s}",
            r"r_A = \frac{k_1 p_A}{s} \ \text{(single\_site)}, \quad r_A = \frac{k_1 p_A}{s^2} \ \text{(dual\_site)}",
            r"r_A = \frac{k_2 p_A p_B}{s^2} \ \text{(two\_adsorbed)}",
            r"r_A = \frac{k_2 p_A p_B}{s} \ \text{(eley\_rideal, } K_B = 0 \text{)}",
            r"n_A = 1 - m \, \theta_A, \quad m = 1, 2 \ \text{(power of } s \text{)}",
        ],
    },
    "mechanical/U-2202": {
        "group": "reaction-kinetics",
        "slug": "u-2202-catalyst-deactivation",
        "featured_case": "U-2202-V1",
        "guidance": (
            "Use this to plan how long a catalyst lasts and how far the temperature has to be raised at "
            "the end of its life. Size the reactor for the activity at the end, not at the start."
        ),
        "formulas_latex": [
            r"-\frac{da}{dt} = k_d a^2, \quad a = \frac{1}{1 + k_d t} \quad \text{(sintering)}",
            r"a = \frac{1}{1 + B_c t^{n_c}} \quad \text{(coking)}",
            r"-\frac{da}{dt} = k_d C_p a^{m_d} \quad \text{(poisoning)}",
            r"\frac{1}{T_c} = \frac{1}{T_0} + \frac{R}{E_a} \ln a",
        ],
    },
    "mechanical/U-3304": {
        "group": "ideal-reactors",
        "slug": "u-3304-parallel-reactions-selectivity",
        "featured_case": "U-3304-V1",
        "guidance": (
            "Use this to choose between a batch, a tube and a stirred tank. If the wanted reaction has "
            "the higher order, high concentration helps: plug flow or batch. If it has the lower order, a "
            "stirred tank or slow dosing is better."
        ),
        "formulas_latex": [
            r"S = \frac{r_D}{r_U} = \frac{k_D}{k_U} C_A^{\alpha_1 - \alpha_2} C_B^{\beta_1 - \beta_2}",
            r"\varphi = \frac{S}{1 + S}",
            r"\varphi_P = \frac{1}{C_{A0} X} \int_{C_{A0}(1-X)}^{C_{A0}} \varphi \, dC_A, \quad \varphi_T = \varphi \ \text{(outlet)}",
            r"Y = \varphi X",
        ],
    },
    "mechanical/U-5001": {
        "group": "reactor-heat",
        "slug": "u-5001-heat-released-cooling",
        "featured_case": "U-5001-V1",
        "guidance": (
            "Use this for the cooling duty of a vessel. If the coolant temperature comes out below what "
            "the plant has, the reaction must run slower, with dosing for example, or boil under reflux."
        ),
        "formulas_latex": [
            r"Q_r = -\frac{F_r \, \Delta H}{3.6}, \quad F_r = r_A V",
            r"Q_f = \frac{\dot{m}_f c_f (t - t_0)}{3600}",
            r"Q = Q_r - Q_f + P_s - Q_l",
            r"A_n = \frac{1000 \, Q}{U (t - t_c)}, \quad t_n = t - \frac{1000 \, Q}{U A_h}",
        ],
    },
    "mechanical/U-5002": {
        "group": "reactor-heat",
        "slug": "u-5002-adiabatic-stirred-tank",
        "featured_case": "U-5002-V1",
        "guidance": (
            "Use this when the reaction may warm the feed itself. The tank runs at the hot outlet "
            "temperature, so for reactions that release much heat it can be smaller than a tube."
        ),
        "formulas_latex": [
            r"s = s_R \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) \right], \quad s_R = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"g = (1 - X)^n, \quad \Delta t_{ad} = \frac{1000 (-\Delta H) C_{A0}}{\rho c_p}",
            r"t = t_0 + X \, \Delta t_{ad}",
            r"\tau = \frac{X}{s(T) \, g(X)}, \quad V = \frac{q \tau}{60}",
            r"Q_r = -\frac{\Delta H \, C_{A0} \, q \, X}{3.6}",
        ],
    },
    "mechanical/U-5003": {
        "group": "reactor-heat",
        "slug": "u-5003-cooled-stirred-tank",
        "featured_case": "U-5003-V1",
        "guidance": (
            "Use this to size a cooled tank. If the slope ratio is below 1, choose a warmer coolant with "
            "more area: a small difference to the coolant makes the operation stable."
        ),
        "formulas_latex": [
            r"s = s_R \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) \right], \quad s_R = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"g = (1 - X)^n, \quad \Delta t_{ad} = \frac{1000 (-\Delta H) C_{A0}}{\rho c_p}",
            r"\tau = \frac{X}{s(T) \, g(X)}, \quad V = \frac{q \tau}{60}",
            r"\Delta t_{ad} X = (t - t_0) + \kappa (t - t_c), \quad \kappa = \frac{3.6 \, U A_h}{q \rho c_p}",
            r"Q = Q_r - Q_f = \frac{U A_h (t - t_c)}{1000}",
            r"m_s = \frac{1 + \kappa}{\Delta t_{ad} \, dX/dT}, \quad \frac{dX}{dT} = \frac{X \, E_a / (R T^2)}{1 + n X / (1 - X)}",
        ],
    },
    "mechanical/U-5004": {
        "group": "reactor-heat",
        "slug": "u-5004-multiple-steady-states",
        "featured_case": "U-5004-V1",
        "guidance": (
            "Use this for start-up and for safety. To run in the hot state, warm the feed or the content "
            "above the ignition point first; keep a distance from extinction in operation."
        ),
        "formulas_latex": [
            r"s = s_R \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) \right], \quad s_R = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"g = (1 - X)^n, \quad \Delta t_{ad} = \frac{1000 (-\Delta H) C_{A0}}{\rho c_p}",
            r"X = s(T) \, \tau \, g(X), \quad \tau = \frac{60 \, V}{q}",
            r"\Delta t_{ad} X = (t - t_0) + \kappa (t - t_c), \quad \kappa = \frac{3.6 \, U A_h}{q \rho c_p}",
            r"t_z = \max t_0(X), \quad t_x = \min t_0(X) \quad \text{(turning points)}",
        ],
    },
    "mechanical/U-5006": {
        "group": "reactor-heat",
        "slug": "u-5006-adiabatic-batch-time",
        "featured_case": "U-5006-V1",
        "guidance": (
            "Use this to see how much time is left after a cooling failure, and for reactions that heat "
            "themselves up on purpose. Most of the time passes at the start, while hardly anything seems "
            "to happen."
        ),
        "formulas_latex": [
            r"s = s_R \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) \right], \quad s_R = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"g = (1 - X)^n, \quad \Delta t_{ad} = \frac{1000 (-\Delta H) C_{A0}}{\rho c_p}",
            r"t = t_0 + X \, \Delta t_{ad}",
            r"\theta = \int_0^X \frac{dX}{s(T) \, g(X)}",
            r"w = \Delta t_{ad} \, s(T) \, g(X)",
        ],
    },
    "mechanical/U-5009": {
        "group": "reactor-heat",
        "slug": "u-5009-dosing-time-cooling",
        "featured_case": "U-5009-V1",
        "guidance": (
            "Use this for exothermic reactions that are controlled by the dosing. The start is critical, "
            "because little of the jacket is wetted then. Keep some cooling in reserve."
        ),
        "formulas_latex": [
            r"H_t = n_D (-\Delta H) - H_f, \quad H_f = \frac{m_f c_f (t - t_f)}{1000}",
            r"Q_i = \frac{(1 - f_r) \, U A_i (t - t_c)}{1000}",
            r"\theta_c = \frac{H_t}{3.6 \, Q_1}, \quad F_D = \frac{n_D}{\theta_c}",
            r"\theta_g = \frac{H_t \ln (Q_2 / Q_1)}{3.6 (Q_2 - Q_1)}",
        ],
    },
    "mechanical/U-5011": {
        "group": "reactor-heat",
        "slug": "u-5011-reflux-cooling",
        "featured_case": "U-5011-V1",
        "guidance": (
            "Use this when the jacket is too small. Boiling keeps the temperature constant by itself. "
            "Look at the speed of the vapour: a full riser floods and holds the condensate back."
        ),
        "formulas_latex": [
            r"\dot{m}_v = \frac{3600 (Q_r - Q_j)}{h_v + c_l \, \Delta t_u}",
            r"Q_c = Q_r - Q_j",
            r"\rho_v = \frac{p M}{R T_b}, \quad q_v = \frac{\dot{m}_v}{\rho_v}, \quad w = \frac{q_v}{3600 \, A}",
            r"\Delta t_m = \frac{t_{w2} - t_{w1}}{\ln \dfrac{t_b - t_{w1}}{t_b - t_{w2}}}, \quad A_c = \frac{1000 \, Q_c}{U_c \, \Delta t_m}",
            r"\dot{m}_w = \frac{3600 \, Q_c}{4.19 (t_{w2} - t_{w1})}",
        ],
    },
    "mechanical/U-5012": {
        "group": "reactor-heat",
        "slug": "u-5012-scale-up-cooling",
        "featured_case": "U-5012-V1",
        "guidance": (
            "Use this before a recipe goes from the laboratory to the plant. A thousand times the volume "
            "leaves a tenth of the area per litre: what the flask cools easily can run away in the plant."
        ),
        "formulas_latex": [
            r"D = \sqrt[3]{\frac{4 V}{\pi h}}, \quad A = \pi D^2 \left( h + \frac{1}{4} \right)",
            r"a = \frac{A}{V} = \frac{4 + 1/h}{D}, \quad r_a = \left( \frac{V_1}{V_2} \right)^{1/3} \ \text{(same shape)}",
            r"q_i = \frac{U_i a_i \, \Delta t}{1000}",
            r"\theta_2 = \theta_1 \frac{U_1 a_1}{U_2 a_2}",
        ],
    },
    "mechanical/U-5101": {
        "group": "reactor-heat",
        "slug": "u-5101-adiabatic-tubular-reactor",
        "featured_case": "U-5101-V1",
        "guidance": (
            "Use this for a tube or a bed without cooling. If the conversion of fastest reaction lies far "
            "above 0, a stirred tank in front of the tube saves volume."
        ),
        "formulas_latex": [
            r"s = s_R \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) \right], \quad s_R = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"\Delta t_{ad} = \frac{1000 (-\Delta H) C_{A0}}{\rho c_p}, \quad T = T_0 + X \, \Delta t_{ad}",
            r"c = \frac{1 - X}{v}, \quad v = (1 + \varepsilon X) \frac{T}{T_0} \ \text{(gas)}, \quad v = 1 \ \text{(liquid)}",
            r"g = c^n, \quad g = \frac{1 - X - X/K}{v}, \ \ln \frac{K}{K_R} = \frac{\Delta H}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right)",
            r"\tau = \int_0^X \frac{dX}{s(T) \, g}, \quad V = \frac{q \tau}{60}, \quad V_T = \frac{q X}{60 \, s(T) \, g(X)}",
        ],
    },
    "mechanical/U-5103": {
        "group": "reactor-heat",
        "slug": "u-5103-interstage-cooling-beds",
        "featured_case": "U-5103-V1",
        "guidance": (
            "Use this when one adiabatic bed stops at the equilibrium. The inlet temperature of the beds "
            "is limited by the catalyst, which needs a lowest temperature to start."
        ),
        "formulas_latex": [
            r"X = \frac{|\nu_1| \, \xi}{F_{10}}, \quad F_i = F_{i0} + \nu_i \xi",
            r"T = T_{in} - \frac{(\xi - \xi_{j-1}) \, \Delta H(T_{in})}{\sum (F_{i0} + \nu_i \xi) c_i}",
            r"\xi_j = \xi_{j-1} + \eta_b (\xi_e - \xi_{j-1}), \quad \prod a_i^{\nu_i} = K(T) \ \text{at} \ \xi_e",
            r"Q_j = \frac{\sum F_i c_i (T_j - T_z)}{3600}",
        ],
    },
    "mechanical/U-6001": {
        "group": "catalyst-particles",
        "slug": "u-6001-effective-diffusivity",
        "featured_case": "U-6001-V1",
        "guidance": (
            "Use this before the Thiele modulus in U-6003. Correct the molecular diffusivity to the "
            "temperature and pressure first with U-6002."
        ),
        "formulas_latex": [
            r"r_u = \frac{2 V_g}{S_a}",
            r"D_K = \frac{2}{3} \, r_u \sqrt{\frac{8 R T}{\pi M}}",
            r"\frac{1}{D_p} = \frac{1}{D_{AB}} + \frac{1}{D_K}",
            r"D_e = \frac{D_p \, \varepsilon_p \sigma_c}{\tau_p}",
        ],
    },
    "mechanical/U-6002": {
        "group": "catalyst-particles",
        "slug": "u-6002-diffusivity-scaling",
        "featured_case": "U-6002-V1",
        "guidance": ("Use this to bring a value from a table to the conditions of the reactor."),
        "formulas_latex": [
            r"D_2 = D_1 \, \frac{p_1}{p_2} \left( \frac{T_2}{T_1} \right)^{1.75}",
            r"D_2 = D_1 \sqrt{\frac{T_2}{T_1}}",
            r"D_2 = D_1 \, \frac{\mu_1}{\mu_2} \, \frac{T_2}{T_1}",
        ],
    },
    "mechanical/U-6003": {
        "group": "catalyst-particles",
        "slug": "u-6003-thiele-effectiveness",
        "featured_case": "U-6003-V1",
        "guidance": (
            "Use this if the rate constant of fine powder is known. If only a rate measured on whole "
            "particles is known, use U-6008."
        ),
        "formulas_latex": [
            r"\varphi^2 = \frac{r_s R^2}{D_e C_s}, \quad r_s = k C_s^n",
            r"\begin{gathered} \eta = \frac{3}{\varphi^2} (\varphi \coth \varphi - 1) \; \text{(sphere)} \\ \eta = \frac{\tanh \varphi}{\varphi} \; \text{(slab)}, \quad \eta = \frac{2 I_1(\varphi)}{\varphi I_0(\varphi)} \; \text{(cylinder)} \end{gathered}",
            r"\begin{gathered} y'' + \frac{a}{x} y' = \varphi^2 y^n, \quad y(1) = 1, \quad y'(0) = 0 \\ \eta = \frac{(a + 1) \, y'(1)}{\varphi^2} \end{gathered}",
            r"r_v = \eta \, r_s",
        ],
    },
    "mechanical/U-6007": {
        "group": "catalyst-particles",
        "slug": "u-6007-overall-effectiveness",
        "featured_case": "U-6007-V1",
        "guidance": ("Use the effective rate constant per bed volume in U-3201 with the superficial residence time."),
        "formulas_latex": [
            r"\eta_o = \frac{\eta}{1 + \dfrac{\eta \, k_m \rho_b}{k_c a_c}}",
            r"y_s = \frac{\eta_o}{\eta}, \quad f_o = 1 - y_s",
            r"k_b = \eta_o k_m \rho_b, \quad r_b = k_b C_b",
        ],
    },
    "mechanical/U-6008": {
        "group": "catalyst-particles",
        "slug": "u-6008-weisz-prater-criterion",
        "featured_case": "U-6008-V1",
        "guidance": (
            "Use this with a rate measured in the laboratory. Its strength is that the true rate constant "
            "need not be known."
        ),
        "formulas_latex": [
            r"N_{WP} = \frac{r_m \rho_p R^2}{D_e C_s}",
            r"N_{WP} = \eta \varphi^2 = 3 (\varphi \coth \varphi - 1)",
            r"r_t = \frac{r_m}{\eta}, \quad R_{95} = R \, \frac{\varphi_{95}}{\varphi}, \quad \eta(\varphi_{95}) = 0.95",
        ],
    },
    "mechanical/U-6009": {
        "group": "catalyst-particles",
        "slug": "u-6009-mears-criteria",
        "featured_case": "U-6009-V1",
        "guidance": (
            "Use this with the measured rate. If a number is too large, raise the flow or take smaller particles."
        ),
        "formulas_latex": [
            r"N_m = \frac{r_m \rho_b R \, n}{k_c C_b} < 0.15",
            r"N_h = \frac{|\Delta H| \, r_m \rho_b R \, E_a}{h T^2 R_g} < 0.15",
            r"f_m = \frac{N_m}{0.15}, \quad f_h = \frac{N_h}{0.15}",
        ],
    },
    "mechanical/U-6011": {
        "group": "catalyst-particles",
        "slug": "u-6011-particle-mass-transfer",
        "featured_case": "U-6011-V1",
        "guidance": (
            "Use this for U-6007, U-6009 and U-6012. The default is meant for packed beds; for a drop or "
            "a single particle choose single_sphere."
        ),
        "formulas_latex": [
            r"Re = \frac{u d_p}{\nu}, \quad Sc = \frac{\nu}{D_{AB}}, \quad k_c = \frac{Sh \, D_{AB}}{d_p}",
            r"Sh = 2 + 0.6 \, Re^{1/2} Sc^{1/3}",
            r"\frac{Sh \, \varepsilon}{(1 - \varepsilon) \gamma} = \left[ \frac{Re}{(1 - \varepsilon) \gamma} \right]^{1/2} Sc^{1/3}",
            r"\frac{\varepsilon \, Sh}{Re \, Sc^{1/3}} = \frac{0.765}{Re^{0.82}} + \frac{0.365}{Re^{0.386}}",
            r"a_c = \frac{6 (1 - \varepsilon) \gamma}{d_p}, \quad k_a = k_c a_c",
        ],
    },
    "mechanical/U-6012": {
        "group": "catalyst-particles",
        "slug": "u-6012-transfer-limited-bed",
        "featured_case": "U-6012-V1",
        "guidance": (
            "Compare the result with the conversion from the kinetics. The lower one counts, and if they "
            "are close, use U-6007."
        ),
        "formulas_latex": [
            r"a_c = \frac{6 (1 - \varepsilon)}{d_p}, \quad L_1 = \frac{u}{k_c a_c}",
            r"N_t = \frac{L_r}{L_1}, \quad X = 1 - e^{-N_t}",
        ],
    },
    "mechanical/U-6101": {
        "group": "catalyst-particles",
        "slug": "u-6101-catalyst-bed-proportions",
        "featured_case": "U-6101-V1",
        "guidance": (
            "Use this after the catalyst volume is known. A wider bed has less pressure loss but a more "
            "expensive vessel and a harder distribution of the flow."
        ),
        "formulas_latex": [
            r"u = \frac{q}{3600 A}, \quad A = \frac{\pi D^2}{4}, \quad H = \frac{V_c}{A}",
            r"\frac{\Delta p}{H} = \frac{150 \mu (1 - \varepsilon)^2 u}{\varepsilon^3 d_p^2} + \frac{1.75 (1 - \varepsilon) \rho u^2}{\varepsilon^3 d_p}",
            r"\Delta p (D) = \Delta p_{max} \quad \text{or} \quad D = \left( \frac{4 V_c}{\pi r_h} \right)^{1/3}",
        ],
    },
    "mechanical/U-8002": {
        "group": "reaction-safety",
        "slug": "u-8002-cooling-failure-temperature",
        "featured_case": "U-8002-V1",
        "guidance": (
            "Use this first in a safety assessment. If the highest temperature lies above the "
            "decomposition limit, change the process: dose slower, dilute, or work at another "
            "temperature."
        ),
        "formulas_latex": [
            r"\Delta t_u = \Delta t_{ad} \quad \text{or} \quad \frac{q_r}{c_p}",
            r"t_s = t_p + \frac{x_a \, \Delta t_u}{r_m}, \quad t_f = t_s + \Delta t_d",
            r"\Delta_m = t_m - t_s, \quad \Delta_{24} = t_{24} - t_s",
            r"x_p = \frac{[\min(t_m, t_{24}) - t_p] \, r_m}{\Delta t_u}, \quad 0 \le x_p \le 1",
        ],
    },
    "mechanical/U-8101": {
        "group": "reaction-safety",
        "slug": "u-8101-time-to-maximum-rate",
        "featured_case": "U-8101-V1",
        "guidance": (
            "Use this with a heat release from calorimetry. Compare the limit temperature with the "
            "highest temperature from U-8002."
        ),
        "formulas_latex": [
            r"q(T) = q_0 \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_0} - \frac{1}{T} \right) \right]",
            r"\theta_m = \frac{c_p R T^2}{q \, E_a}, \quad w_0 = \frac{q}{c_p}",
            r"\theta_m (t_w) = \theta_w",
        ],
    },
    "mechanical/U-8107": {
        "group": "reaction-safety",
        "slug": "u-8107-time-after-cooling-loss",
        "featured_case": "U-8107-V1",
        "guidance": (
            "Compare the time with what alarm, decision and emergency cooling need. If it is too short, "
            "an automatic measure is necessary."
        ),
        "formulas_latex": [
            r"q(T) = q_0 \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_0} - \frac{1}{T} \right) \right]",
            r"Q(T) = m \, q(T) + P_s - U_A (t - t_c)",
            r"w = \frac{Q}{m c_p + C_v}",
            r"\theta_l = \int_{t_s}^{t_l} \frac{dt}{w}",
        ],
    },
    "mechanical/U-8108": {
        "group": "reaction-safety",
        "slug": "u-8108-emergency-quench",
        "featured_case": "U-8108-V1",
        "guidance": (
            "Use this to size a quench tank. Make sure that the wanted temperature stops the reaction for "
            "hours; U-8101 gives the time."
        ),
        "formulas_latex": [
            r"t_x = \frac{(m_1 c_1 + C_v) \, t_1 + m_q c_2 t_2 + Q_r - x_v m_q r_v}{m_1 c_1 + C_v + m_q c_2}",
            r"m_q = \frac{(m_1 c_1 + C_v)(t_1 - t_w) + Q_r}{c_2 (t_w - t_2) + x_v r_v}",
            r"V_q = \frac{m_q}{\rho_2}, \quad V_f = \frac{m_1}{\rho_1} + (1 - x_v) V_q",
        ],
    },
    "mechanical/U-9201": {
        "group": "treatment-reactors",
        "slug": "u-9201-scr-catalyst-volume",
        "featured_case": "U-9201-V1",
        "guidance": (
            "Use this for a first size of the catalyst. Then find the cross-section and the number of "
            "layers with U-9202."
        ),
        "formulas_latex": [
            r"V_c = 2.81 \, Q_B \, f_\eta f_s f_N f_S \frac{f_t}{n_R}",
            r"\begin{gathered} f_\eta = 0.2869 + 1.058 \, \eta_N, \quad f_s = 1.2835 - 0.0567 \, c_s \\ f_N = 0.8524 + 0.3208 \, x_N, \quad f_S = 0.9636 + 0.0455 \, S_f \end{gathered}",
            r"f_t = 15.16 - 0.03937 \, T + 2.74 \cdot 10^{-5} \, T^2",
            r"q_g = \frac{484 \, Q_B (460 + T)}{(460 + 700) \, n_R}",
            r"V_a = -\frac{q \, \ln (1 - \eta_N / r_s)}{K_c a_c}",
        ],
    },
    "mechanical/U-9202": {
        "group": "treatment-reactors",
        "slug": "u-9202-scr-reactor-size",
        "featured_case": "U-9202-V1",
        "guidance": (
            "Use this after U-9201. If a layer comes out too high, take a larger number of layers through "
            "a lower nominal height."
        ),
        "formulas_latex": [
            r"A_c = \frac{q}{3600 \, w}, \quad A_R = 1.15 \, A_c, \quad b = \sqrt{A_R}",
            r"n_l = \frac{V_c}{h_0 A_c} \; (\text{rounded}), \quad n_l \ge 2",
            r"h_l = \frac{V_c}{n_l A_c} + 0.3048",
            r"n_t = n_l + n_e, \quad H = n_t (c_1 + h_l) + c_2",
        ],
    },
    "mechanical/U-9204": {
        "group": "treatment-reactors",
        "slug": "u-9204-scr-reagent-storage",
        "featured_case": "U-9204-V1",
        "guidance": (
            "Use this for the injection pumps and the tank. For injection into the furnace without a "
            "catalyst use U-9206, which needs more reagent."
        ),
        "formulas_latex": [
            r"m_N = 0.0036 \, x_N Q_B \eta_N",
            r"m_r = \frac{m_N \, r_u M_r}{46.01}",
            r"m_s = \frac{m_r}{w_s}, \quad V_s = \frac{m_s}{\rho_s}, \quad V_t = 24 \, V_s t_s",
        ],
    },
    "mechanical/U-9206": {
        "group": "treatment-reactors",
        "slug": "u-9206-sncr-reagent",
        "featured_case": "U-9206-V1",
        "guidance": (
            "Use this for the reagent of injection into the furnace. More than about half of the NOx can "
            "seldom be removed this way; then use a catalyst."
        ),
        "formulas_latex": [
            r"r_u = \frac{(2 x_N + 0.7) \, \eta_N}{x_N}",
            r"r_a = \frac{r_u}{s_r}, \quad \eta_r = \frac{\eta_N}{r_u}",
            r"m_r = \frac{0.0036 \, x_N Q_B \, r_a M_r}{46.01}",
            r"m_s = \frac{m_r}{w_s}, \quad V_s = \frac{m_s}{\rho_s}, \quad V_t = 24 \, V_s t_s",
            r"m_N = 0.0036 \, x_N Q_B \eta_N",
        ],
    },
    "mechanical/U-9207": {
        "group": "treatment-reactors",
        "slug": "u-9207-thermal-incinerator",
        "featured_case": "U-9207-V1",
        "guidance": (
            "Use this to compare fuel use with and without heat recovery. Find the heat of the waste gas "
            "and its share of the lower explosive limit first with U-9209."
        ),
        "formulas_latex": [
            r"t_p = t_w + \eta_h (t_o - t_w), \quad t_e = t_o - (t_p - t_w)",
            r"\frac{m_f}{m_w} = \frac{(1 + f_l) \, c_p (t_o - t_f) - c_p (t_p - t_f) - h_w}{h_f - (1 + f_l) \, c_p (t_o - t_f)}",
            r"q_f = \frac{q_w \rho_w}{\rho_f} \, \frac{m_f}{m_w}, \quad q_o = q_w + q_f, \quad P_f = \frac{q_f \rho_f h_f}{3600}",
            r"V = \frac{q_o \tau}{3600} \, \frac{t_o + 273.15}{298.15}",
        ],
    },
    "mechanical/U-9208": {
        "group": "treatment-reactors",
        "slug": "u-9208-catalytic-incinerator",
        "featured_case": "U-9208-V1",
        "guidance": (
            "Use this for waste gas with little organics. If the rise in the bed is too large, dilute the "
            "gas or lower the heat recovery."
        ),
        "formulas_latex": [
            r"t_p = t_w + \eta_h (t_o - t_w), \quad t_e = t_o - (t_p - t_w)",
            r"\frac{m_f}{m_w} = \frac{(1 + f_l) \, c_p (t_o - t_f) - c_p (t_p - t_f) - h_w}{h_f - (1 + f_l) \, c_p (t_o - t_f)}",
            r"q_f = \frac{q_w \rho_w}{\rho_f} \, \frac{m_f}{m_w}, \quad q_o = q_w + q_f, \quad P_f = \frac{q_f \rho_f h_f}{3600}",
            r"t_b = t_f + \frac{c_p (t_p - t_f) + (m_f / m_w) \, h_f}{(1 + f_l) \, c_p (1 + m_f / m_w)}, \quad \Delta t_b = t_o - t_b",
            r"V_c = \frac{q_o}{S_v} \cdot \frac{288.71}{298.15}",
        ],
    },
    "mechanical/U-9209": {
        "group": "treatment-reactors",
        "slug": "u-9209-waste-gas-explosive-limit",
        "featured_case": "U-9209-V1",
        "guidance": ("Use this first for every incinerator. Its heat per mass is an input of U-9207 and U-9208."),
        "formulas_latex": [
            r"L_m = \frac{\sum x_i}{\sum x_i / L_i}, \quad f_L = \frac{\sum x_i}{L_m}",
            r"r_d = \frac{f_L}{f_p} - 1 \ge 0, \quad q_d = r_d q_w",
            r"H_v = \sum x_i H_i, \quad h_w = \frac{H_v}{\rho_w}, \quad \Delta t = \frac{h_w}{c_p}",
        ],
    },
    "mechanical/U-9301": {
        "group": "treatment-reactors",
        "slug": "u-9301-disinfection-ct",
        "featured_case": "U-9301-V1",
        "guidance": (
            "Use this to check a clearwell or a contact pipe. Baffles are often the cheapest way to more contact time."
        ),
        "formulas_latex": [
            r"t_h = \frac{60 \sum V_i}{q}, \quad t_{10} = \frac{60 \sum \beta_i V_i}{q}",
            r"K_a = C \, t_{10}, \quad r_K = \frac{K_a}{K_r}, \quad l_a = 3 \, r_K",
            r"K_r = 1.059 \left( 12.006 + e^{2.46 - 0.073 t + 0.125 C + 0.389 \, \mathrm{pH}} \right), \quad t < 12.5",
            r"K_r = 1.083 \left( -2.261 + e^{2.69 - 0.065 t + 0.111 C + 0.361 \, \mathrm{pH}} \right), \quad t \ge 12.5",
        ],
    },
    "mechanical/U-6301": {
        "group": "multiphase-reactors",
        "slug": "u-6301-shrinking-core-gas",
        "featured_case": "U-6301-V1",
        "guidance": (
            "Use this for roasting, reduction or sorbents that take up a gas. For leaching with a liquid use D-6006."
        ),
        "formulas_latex": [
            r"C_u = C_g \quad \text{or} \quad \frac{10^5 p \, y_g}{R_g T}",
            r"\begin{gathered} \theta_f = \frac{C_B R}{s \, b k_g C_u}, \quad \theta_a = \frac{C_B R^2}{2 s \, b D_e C_u}, \quad \theta_r = \frac{C_B R}{b k_s C_u} \\ s = 1, 2, 3 \; \text{for plate, cylinder, sphere} \end{gathered}",
            r"\theta = \theta_f X + \theta_a \, p(X) + \theta_r \left[ 1 - (1 - X)^{1/s} \right], \quad r_c = (1 - X)^{1/s}",
            r"\begin{gathered} p = X^2 \; \text{(plate)}, \quad p = X + (1 - X) \ln (1 - X) \; \text{(cylinder)} \\ p = 1 - 3 (1 - X)^{2/3} + 2 (1 - X) \; \text{(sphere)} \end{gathered}",
        ],
    },
    "mechanical/U-7201": {
        "group": "multiphase-reactors",
        "slug": "u-7201-slurry-reactor-resistances",
        "featured_case": "U-7201-V1",
        "guidance": (
            "Use this to see what limits a hydrogenation. If the first share is large, more catalyst does "
            "not help; better gassing does."
        ),
        "formulas_latex": [
            r"a_s = \frac{6 m_s}{\rho_p d_p}, \quad k_u = k_c \quad \text{or} \quad \frac{2 D_L}{d_p}",
            r"R_1 = \frac{1}{k_{La}}, \quad R_2 = \frac{1}{k_u a_s}, \quad R_3 = \frac{1}{\eta \, k_m m_s}",
            r"r_V = \frac{C_e}{R_1 + R_2 + R_3}, \quad f_i = \frac{R_i}{\sum R}",
            r"y_L = 1 - f_1, \quad f_c = \frac{1}{f_1 + (f_2 + f_3) / 2}",
        ],
    },
    "mechanical/U-7202": {
        "group": "multiphase-reactors",
        "slug": "u-7202-hydrogenation-batch",
        "featured_case": "U-7202-V1",
        "guidance": ("Use this to size the hydrogen supply and to see whether transfer or cooling sets the time."),
        "formulas_latex": [
            r"n_H = \frac{z_H X m_S}{M_S}, \quad V_H = 22.414 \, n_H, \quad m_H = 2.016 \, n_H",
            r"\theta_t = \frac{n_H}{3.6 \, k_{La} C_e V}, \quad \theta_c = \frac{Q_t}{3.6 \, Q_c}, \quad Q_t = -\Delta H \, n_H, \quad \theta_m = \max(\theta_t, \theta_c)",
            r"q_m = \frac{V_H}{\theta_m}, \quad q_w = \frac{V_H}{\theta_w}, \quad k_w = \frac{n_H}{3.6 \, C_e V \theta_w}, \quad Q_w = \frac{Q_t}{3.6 \, \theta_w}",
            r"\Delta p_b = \frac{0.01 \, n_H R \, T_b}{V_b}",
        ],
    },
    "mechanical/U-8003": {
        "group": "reaction-safety",
        "slug": "u-8003-dosed-accumulation",
        "featured_case": "U-8003-V1",
        "guidance": (
            "Use this to find a safe dosing time. If the needed dosing time is too long, raise the "
            "temperature: the faster reaction leaves less unreacted."
        ),
        "formulas_latex": [
            r"\begin{gathered} \frac{dn}{d\theta} = \frac{k (n_A - n)(n_B - n)}{V}, \quad n_A = C_{A0} V_0 \\ n_B = \frac{e_B n_A \theta}{\theta_d}, \quad V = V_0 + \frac{n_B}{C_{Bf}} \end{gathered}",
            r"t_s = \max_\theta \left[ t_p + \frac{1000 (-\Delta H) \min(n_A - n, \, n_B - n)}{\rho c_p V} \right]",
            r"x_a = \frac{\min(n_A - n, \, n_B - n)}{\min(n_A, \, e_B n_A)}",
            r"Q_m = \max \frac{-\Delta H}{0.06} \, \frac{dn}{d\theta}, \quad t_s(\theta_n) = t_l",
        ],
    },
    "mechanical/U-8103": {
        "group": "reaction-safety",
        "slug": "u-8103-thermal-inertia-phi",
        "featured_case": "U-8103-V1",
        "guidance": (
            "Use this for data from an adiabatic calorimeter before you take them over to a plant. Feed "
            "the corrected heat release into U-8101."
        ),
        "formulas_latex": [
            r"\varphi = 1 + \frac{m_b c_b}{m_s c_s}",
            r"\Delta t_{ad} = \varphi \, \Delta t_m, \quad q_r = c_s \Delta t_{ad}, \quad t_f = t_m + \Delta t_{ad}",
            r"w = \varphi \, w_m, \quad q_0 = \frac{1000 \, c_s w}{60}, \quad \theta = \frac{\theta_m}{\varphi}",
            r"\frac{1}{T_o} = \frac{1}{T_m} + \frac{R}{E_a} \ln \varphi",
        ],
    },
    "mechanical/U-8104": {
        "group": "reaction-safety",
        "slug": "u-8104-semenov-critical-temperature",
        "featured_case": "U-8104-V1",
        "guidance": (
            "Use this for a stirred vessel, a tank or a drum of thin liquid. A larger vessel has less "
            "surface per mass and thus a lower critical temperature."
        ),
        "formulas_latex": [
            r"q(T) = q_0 \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_0} - \frac{1}{T} \right) \right]",
            r"\frac{m \, q(T_{nr}) \, E_a}{R \, T_{nr}^2} = U A_h",
            r"\Delta t_c = \frac{R \, T_{nr}^2}{E_a}, \quad t_{ac} = t_{nr} - \Delta t_c",
            r"m \, q(T_s) = U A_h (t_s - t_a)",
        ],
    },
    "mechanical/U-8105": {
        "group": "reaction-safety",
        "slug": "u-8105-frank-kamenetskii-size",
        "featured_case": "U-8105-V1",
        "guidance": (
            "Use this for bags, drums or heaps of a material that can decompose. For thin liquids, which "
            "mix by themselves, use U-8104."
        ),
        "formulas_latex": [
            r"q(T) = q_0 \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_0} - \frac{1}{T} \right) \right]",
            r"\delta = \frac{E_a \, \rho \, q(T_a) \, R^2}{\lambda R_g T_a^2}",
            r"\delta = \delta_c, \quad \delta_c = 0.8785 \; \text{(slab)}, \; 2 \; \text{(cylinder)}, \; 3.3220 \; \text{(sphere)}",
            r"\Delta t_o = \frac{y_o R_g T_a^2}{E_a}, \quad y_o = 1.1868, \; 1.3863, \; 1.6075",
        ],
    },
    "mechanical/U-9001": {
        "group": "polymer-reactors",
        "slug": "u-9001-step-growth-carothers",
        "featured_case": "U-9001-V1",
        "guidance": (
            "Use this for polyesters, polyamides or polyurethanes. A chain length of 100 needs 98 to 99 % "
            "conversion and a very exact balance of the groups."
        ),
        "formulas_latex": [
            r"r = r_e \quad \text{or} \quad \frac{1}{1 + n_c}",
            r"X_n = \frac{1 + r}{1 + r - 2 r p}, \quad X_m = \frac{1 + r}{1 - r}",
            r"M_n = X_n M_0 + M_e",
            r"r = 1: \quad X_g = \frac{1 + p}{1 - p}, \quad D_M = 1 + p, \quad M_w = X_g M_0",
        ],
    },
    "mechanical/U-9004": {
        "group": "polymer-reactors",
        "slug": "u-9004-free-radical-rate",
        "featured_case": "U-9004-V1",
        "guidance": (
            "Use this for bulk, solution or suspension polymerization at low to medium conversion. If the "
            "wanted conversion is above the limit, use more initiator or one that decays more slowly."
        ),
        "formulas_latex": [
            r"R_i = 2 f k_d I_0, \quad C_r = \sqrt{\frac{R_i}{2 k_t}}, \quad R_p = k_p M_0 C_r",
            r"-\ln (1 - X) = \frac{2 k_p C_r}{k_d} \left[ 1 - \exp \left( -\frac{k_d \theta}{2} \right) \right]",
            r"X_m = 1 - \exp \left( -\frac{2 k_p C_r}{k_d} \right), \quad y_I = e^{-k_d \theta}, \quad \theta_h = \frac{\ln 2}{k_d}",
        ],
    },
    "mechanical/U-9005": {
        "group": "polymer-reactors",
        "slug": "u-9005-radical-chain-length",
        "featured_case": "U-9005-V1",
        "guidance": (
            "Use this to see how initiator and transfer agent set the molar mass. Four times the "
            "initiator halves the chain length without transfer."
        ),
        "formulas_latex": [
            r"R_i = 2 f k_d I_0, \quad C_r = \sqrt{\frac{R_i}{2 k_t}}, \quad \nu = \frac{k_p M_0 C_r}{R_i}",
            r"\frac{1}{X_0} = \frac{1 - c_c / 2}{\nu}",
            r"\frac{1}{X_n} = \frac{1}{X_0} + C_M + C_I \frac{I_0}{M_0} + C_S \frac{S_0}{M_0}",
            r"M_n = X_n M_M, \quad y_t = 1 - \frac{X_n}{X_0}, \quad \theta_c = \frac{C_r}{R_i}, \quad S_w \; \text{from} \; X_n = X_w",
        ],
    },
    "mechanical/U-9007": {
        "group": "polymer-reactors",
        "slug": "u-9007-copolymer-composition",
        "featured_case": "U-9007-V1",
        "guidance": (
            "Use this to choose the feed of a copolymerization. Close to the azeotrope the composition hardly drifts."
        ),
        "formulas_latex": [
            r"F = \frac{r_1 f^2 + f g}{r_1 f^2 + 2 f g + r_2 g^2}, \quad g = 1 - f",
            r"f_a = \frac{1 - r_2}{2 - r_1 - r_2}",
            r"\frac{df}{d \ln (M / M_0)} = F - f, \quad \frac{M}{M_0}: 1 \rightarrow 1 - X",
            r"F_m = \frac{f_0 - (1 - X) f_e}{X}, \quad X_A = \frac{X F_m}{f_0}",
        ],
    },
    "mechanical/U-9009": {
        "group": "polymer-reactors",
        "slug": "u-9009-polymerization-heat",
        "featured_case": "U-9009-V1",
        "guidance": (
            "Use this to check whether the jacket can cool a batch. If not, dose the monomer, cool by "
            "reflux or make the batch longer."
        ),
        "formulas_latex": [
            r"Q_t = \frac{-\Delta H \, X m_M}{M_M}, \quad Q_m = \frac{Q_t}{3.6 \, \theta_g}, \quad Q_p = f_p Q_m + P_s",
            r"\Delta t_{ad} = \frac{1000 (-\Delta H) m_M}{M_M m_t c_p}",
            r"Q_c = \frac{U A_h (t_p - t_c)}{1000}, \quad n_Q = \frac{Q_p}{Q_c}, \quad t_n = t_p - \frac{1000 \, Q_p}{U A_h}",
            r"\theta_m = \frac{f_p Q_t}{3.6 (Q_c - P_s)}",
        ],
    },
    "mechanical/U-9101": {
        "group": "electrochemical-reactors",
        "slug": "u-9101-electrolysis-faraday",
        "featured_case": "U-9101-V1",
        "guidance": (
            "Use this for metals, chlorine, hydrogen or electrosynthesis. Give any three of current, "
            "time, current efficiency and mass."
        ),
        "formulas_latex": [
            r"m = \frac{3.6 \, N \eta M I \theta}{z F}, \quad F = 96485.33212 \; \mathrm{C/mol}",
            r"Q = I \theta, \quad m_t = \frac{m}{\eta}, \quad w = \frac{m}{\theta}",
            r"E_m = \frac{z F U_c}{3.6 \, M \eta}, \quad E = \frac{E_m m}{1000}, \quad \eta_E = \frac{\eta \, U_r}{U_c}",
        ],
    },
    "mechanical/U-9102": {
        "group": "electrochemical-reactors",
        "slug": "u-9102-limiting-current-conversion",
        "featured_case": "U-9102-V1",
        "guidance": (
            "Use this to strip metal ions or an organic compound from a liquid. Set the current along the "
            "reactor below the limiting one to keep a high current efficiency."
        ),
        "formulas_latex": [
            r"x = \frac{3600 \, k_e A_e \theta}{V} \; \text{(batch)}, \quad x = \frac{3600 \, k_e A_e}{q} \; \text{(flow)}",
            r"X = 1 - e^{-x} \; \text{(batch, plug flow)}, \quad X = \frac{x}{1 + x} \; \text{(stirred)}, \quad C_e = C_0 (1 - X)",
            r"j_0 = z F k_e C_0, \quad j_e = z F k_e C_e, \quad I = j A_e",
            r"I_t = \frac{z F q C_0 X}{3600}, \quad Q = \frac{z F V C_0 X}{3600}",
        ],
    },
    "mechanical/U-9105": {
        "group": "electrochemical-reactors",
        "slug": "u-9105-electrolyzer-size",
        "featured_case": "U-9105-V1",
        "guidance": (
            "Use this for a first size of chlorine, hydrogen or metal electrolysis. More cells in series "
            "need less current and a cheaper rectifier, up to a safe voltage."
        ),
        "formulas_latex": [
            r"A_t = \frac{z F w}{3.6 \, M \eta \, j}",
            r"N_s = \left\lceil \frac{A_t}{N_p A_c} \right\rceil, \quad N_c = N_s N_p, \quad j_w = \frac{j A_t}{N_c A_c}",
            r"I_l = j_w A_c, \quad I_t = N_p I_l, \quad U_l = N_s U_c + U_b",
            r"P_d = \frac{I_t U_l}{1000}, \quad P_g = \frac{P_d}{\eta_r}, \quad I_r = f_r I_t, \quad U_r = f_r U_l, \quad E_m = \frac{1000 \, P_g}{w}",
        ],
    },
    "mechanical/U-2103": {
        "group": "reaction-kinetics",
        "slug": "u-2103-initial-rates-orders",
        "featured_case": "U-2103-V1",
        "guidance": (
            "Use this with tests in which one concentration changes at a time, or any mix of changes. "
            "Take one test more than there are unknowns."
        ),
        "formulas_latex": [
            r"\ln r_i = \ln k + a \ln C_A + b \ln C_B + c \ln C_C",
            r"\sum (\ln r_i - \ln r_{calc})^2 \rightarrow \min",
            r"e_m = \max \left| \frac{r_i}{r_{calc}} - 1 \right|",
        ],
    },
    "mechanical/U-2104": {
        "group": "reaction-kinetics",
        "slug": "u-2104-stirred-tank-kinetics",
        "featured_case": "U-2104-V1",
        "guidance": (
            "Use this for tests in flow. A stirred tank gives the rate directly, which makes its data "
            "easier to use than those of a tube."
        ),
        "formulas_latex": [
            r"r_i = \frac{C_f - C_o}{\tau_i}",
            r"C_i = C_o \; \text{(stirred)}, \quad \frac{C_f + C_o}{2} \; \text{(differential)}",
            r"\ln r_i = \ln k + n \ln C_i",
        ],
    },
    "mechanical/U-3004": {
        "group": "ideal-reactors",
        "slug": "u-3004-best-batch-time",
        "featured_case": "U-3004-V1",
        "guidance": ("Use this to decide when to stop a batch. A long idle time makes a longer reaction worth it."),
        "formulas_latex": [
            r"s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"t = \frac{(1 - X)^{1-n} - 1}{(n - 1) \, s}, \quad -\frac{\ln (1 - X)}{s} \; (n = 1)",
            r"X_1 = s (1 - X_1)^n (t_1 + t_i), \quad p_1 = \frac{C_{A0} X_1}{t_1 + t_i}, \quad F_1 = 60 V p_1",
            r"X_2 = s (1 - X_2)^n (t_2 + 60 \, \theta_c), \quad p_2 = \frac{C_{A0} X_2}{t_2 + t_i}",
        ],
    },
    "mechanical/U-3103": {
        "group": "ideal-reactors",
        "slug": "u-3103-best-tank-sizes",
        "featured_case": "U-3103-V1",
        "guidance": (
            "Use this to see if tanks of different sizes pay. Above first order the small tank comes "
            "first, below it the large one."
        ),
        "formulas_latex": [
            r"s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"\tau_i = \frac{y_{i-1} - y_i}{s \, y_i^n}, \quad y_0 = 1, \quad y_N = 1 - X",
            r"y_{i+1}^{-n} = y_i^{-n} \left[ 1 + n \left( \frac{y_{i-1}}{y_i} - 1 \right) \right]",
            r"x_v = 1 - \frac{\tau_t}{\tau_g}, \quad V_t = \frac{q \, \tau_t}{60}",
        ],
    },
    "mechanical/U-3105": {
        "group": "ideal-reactors",
        "slug": "u-3105-stirred-tank-start-up",
        "featured_case": "U-3105-V1",
        "guidance": (
            "Use this to plan the start of a continuous reactor and when to take samples. A fast reaction "
            "settles sooner than pure mixing."
        ),
        "formulas_latex": [
            r"\tau = \tau_g \quad \text{or} \quad \frac{60 V}{q}",
            r"C_e = \frac{C_{A0}}{1 + k_1 \tau}, \quad X_e = \frac{k_1 \tau}{1 + k_1 \tau}",
            r"C_t = C_e + (C_s - C_e) \exp \left[ -\frac{(1 + k_1 \tau) t}{\tau} \right]",
            r"t_f = \frac{-\tau \ln (1 - f_a)}{1 + k_1 \tau}, \quad N_V = \frac{t_f}{\tau}",
        ],
    },
    "mechanical/U-3207": {
        "group": "ideal-reactors",
        "slug": "u-3207-laminar-flow-reactor",
        "featured_case": "U-3207-V1",
        "guidance": ("Use this for viscous liquids in tubes. Static mixers bring the reactor back to plug flow."),
        "formulas_latex": [
            r"s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"X(t) = 1 - \left[ 1 + (n - 1) s t \right]^{-1/(n-1)}, \quad 1 - e^{-s t} \; (n = 1)",
            r"X = \int_{\tau / 2}^{\infty} X(t) \, \frac{\tau^2}{2 t^3} \, dt",
            r"X_p = X(\tau), \quad X_c = X(\tau / 2), \quad V = \frac{q \, \tau}{60}",
        ],
    },
    "mechanical/U-3303": {
        "group": "ideal-reactors",
        "slug": "u-3303-recycle-reactor",
        "featured_case": "U-3303-V1",
        "guidance": (
            "Use this for reactions that their own product speeds up, or for loop reactors. A very high "
            "ratio makes the loop work like a stirred tank."
        ),
        "formulas_latex": [
            r"\begin{gathered} \text{power:} \quad g = (1 - X)^n, \quad s = k C_{A0}^{n-1} \\ \text{autocatalytic:} \quad g = (1 - X)(M_P + X), \quad s = k_2 C_{A0} \end{gathered}",
            r"X_i = \frac{R X}{R + 1}, \quad \tau = \frac{R + 1}{s} \int_{X_i}^{X} \frac{dX}{g}",
            r"\tau_p = \int_0^X \frac{dX}{s \, g}, \quad \tau_s = \frac{X}{s \, g(X)}",
            r"\tau_o = \min_R \tau(R)",
        ],
    },
    "mechanical/U-4108": {
        "group": "residence-time",
        "slug": "u-4108-bypass-dead-zone-tank",
        "featured_case": "U-4108-V1",
        "guidance": (
            "Use this if a stirred tank converts less than it should. Bypass costs more conversion than dead volume."
        ),
        "formulas_latex": [
            r"\beta = 1 - e^{-I_T}, \quad \alpha = \frac{1 - \beta}{S_T \tau}",
            r"\tau_m = \frac{\alpha \tau}{1 - \beta}",
            r"X_m = \frac{k_1 \tau_m}{1 + k_1 \tau_m} \quad \text{or} \quad \frac{X_m}{(1 - X_m)^2} = k_2 C_{A0} \tau_m",
            r"X_r = (1 - \beta) X_m, \quad x_v = 1 - \frac{\tau_i(X_r)}{\tau}",
        ],
    },
    "mechanical/U-5005": {
        "group": "reactor-heat",
        "slug": "u-5005-stirred-tank-stability",
        "featured_case": "U-5005-V1",
        "guidance": (
            "Use this after sizing the cooling of a stirred tank. If it is not stable, use more area with "
            "a warmer coolant."
        ),
        "formulas_latex": [
            r"r = \frac{X}{\tau}, \quad a = \frac{n X}{1 - X}, \quad b = \frac{\Delta t_{ad} \, r E_a}{R T^2}, \quad \Delta t_{ad} = \frac{(-\Delta H) C_{A0}}{\rho c_p}",
            r"\kappa = \frac{U_A}{\rho c_p V}, \quad m = 1 + \frac{C_w}{\rho c_p V}",
            r"S_1 = \frac{(1 / \tau + \kappa)(1 + a)}{b} > 1, \quad S_2 = \left[ \frac{1 + a}{\tau} + \frac{1 / \tau + \kappa}{m} \right] \frac{m}{b} > 1",
            r"\lambda^2 + \lambda \left[ \frac{1 + a}{\tau} + \frac{1 / \tau + \kappa - b}{m} \right] + \frac{(1 + a)(1 / \tau + \kappa) - b}{\tau m} = 0",
        ],
    },
    "mechanical/U-5013": {
        "group": "reactor-heat",
        "slug": "u-5013-external-loop-cooling",
        "featured_case": "U-5013-V1",
        "guidance": (
            "Use this when the jacket is too small. A smaller drop in the cooler needs more flow but less area."
        ),
        "formulas_latex": [
            r"P_P = \frac{q_u \Delta p}{36 \, \eta_P}, \quad Q_u = Q + P_P",
            r"w_u = \frac{3600 \, Q_u}{c_p \Delta t_u}, \quad q_u = \frac{w_u}{\rho}, \quad t_b = t_r - \Delta t_u",
            r"\Delta t_m = F_T \, \frac{(t_r - t_2) - (t_b - t_1)}{\ln \frac{t_r - t_2}{t_b - t_1}}, \quad A_h = \frac{1000 \, Q_u}{U \Delta t_m}",
            r"w_c = \frac{3600 \, Q_u}{c_c (t_2 - t_1)}, \quad t_V = \frac{60 V}{q_u}",
        ],
    },
    "mechanical/U-5105": {
        "group": "reactor-heat",
        "slug": "u-5105-cold-shot-cooling",
        "featured_case": "U-5105-V1",
        "guidance": (
            "Use this bed by bed: take the total flow and the outlet of the next bed as the new input. "
            "For cooling by heat exchangers use U-5103."
        ),
        "formulas_latex": [
            r"F_c = \frac{f_c F_b (t_b - t_n)}{t_n - t_c}, \quad F_t = F_b + F_c, \quad x_c = \frac{F_c}{F_t}",
            r"X_m = \frac{F_b X_b}{F_t}",
            r"t_o = t_n + \Delta t_{ad} (X_n - X_m)",
        ],
    },
    "mechanical/U-5106": {
        "group": "reactor-heat",
        "slug": "u-5106-best-reaction-temperature",
        "featured_case": "U-5106-V1",
        "guidance": (
            "Use this at several conversions to draw the best temperature along the reactor: hot at the "
            "inlet, colder towards the outlet."
        ),
        "formulas_latex": [
            r"r = C_{A0} \, k_1(T) \left[ 1 - X - \frac{M_P + X}{K(T)} \right]",
            r"k_1(T) = k_1 e^{\frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right)}, \quad K(T) = K_R e^{\frac{\Delta H}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right)}",
            r"K(T_e) = \frac{M_P + X}{1 - X}",
            r"\frac{1}{T_o} = \frac{1}{T_e} + \frac{R}{-\Delta H} \ln \frac{E_a - \Delta H}{E_a}",
        ],
    },
    "mechanical/U-6010": {
        "group": "catalyst-particles",
        "slug": "u-6010-apparent-order-activation-energy",
        "featured_case": "U-6010-V1",
        "guidance": (
            "Use this if a catalyst test gives an activation energy that looks too low. With strong pore "
            "diffusion it is about half of the true one."
        ),
        "formulas_latex": [
            r"W = \frac{\eta \varphi^2}{a + 1}, \quad a = 0 \; \text{(slab)}, \; 1 \; \text{(cylinder)}, \; 2 \; \text{(sphere)}",
            r"s_{\varphi} = \frac{d \ln \eta}{d \ln \varphi} = \frac{W (1 - a) + \varphi^2 - W^2}{W \left[ 1 + (n - 1) W / 2 \right]} - 2",
            r"n_a = n + \frac{s_{\varphi} (n - 1)}{2}",
            r"E_a = E + \frac{s_{\varphi} (E - E_D)}{2}",
            r"f_h = \frac{\eta(\varphi / 2)}{\eta(\varphi)}",
        ],
    },
    "mechanical/U-6110": {
        "group": "catalyst-particles",
        "slug": "u-6110-coke-burn-off",
        "featured_case": "U-6110-V1",
        "guidance": (
            "Use this to choose the oxygen content for a regeneration. Raise it only step by step while "
            "the temperature stays below the limit of the catalyst."
        ),
        "formulas_latex": [
            r"n_C = \frac{(1 - w_H) m_K}{M_C}, \quad n_{H2} = \frac{w_H m_K}{M_{H2}}, \quad n_O = n_C \left( 1 - \frac{s_{CO}}{2} \right) + \frac{n_{H2}}{2}",
            r"V_g = \frac{22.414 \, n_O}{y_{O2} \, x_O}, \quad \theta = \frac{V_g}{q_g}",
            r"Q = -\sum n_i H_i(25 \, °\mathrm{C}), \quad q_K = \frac{Q}{m_K}",
            r"\sum_{out} n_i H_i(t_o) = \sum_{in} n_i H_i(t_g)",
        ],
    },
    "mechanical/U-6201": {
        "group": "multiphase-reactors",
        "slug": "u-6201-fluidized-bed-bubbles",
        "featured_case": "U-6201-V1",
        "guidance": (
            "Use this for the inputs of a fluidized bed reactor model, or to see how much gas passes in "
            "bubbles. Take half the height of the bed for mean values."
        ),
        "formulas_latex": [
            r"\begin{gathered} d_m = 0.652 \left[ A (u_0 - u_{mf}) \right]^{0.4}, \quad A = \frac{\pi D_t^2}{4} \\ d_0 = 0.00376 (u_0 - u_{mf})^2 \; \text{(porous)} \quad \text{or} \quad 0.347 \left[ \frac{A (u_0 - u_{mf})}{n_d} \right]^{0.4} \; \text{(cm, s)} \end{gathered}",
            r"d_b = d_m - (d_m - d_0) \exp \left( -\frac{0.3 h}{D_t} \right)",
            r"u_{br} = 0.71 \sqrt{g \, d_b}, \quad u_b = u_0 - u_{mf} + u_{br}",
            r"\delta = \frac{u_0 - u_{mf}}{u_b - u_{mf} (1 + \alpha_w)}, \quad f_e = 1 - \delta - \alpha_w \delta, \quad \varepsilon = 1 - (1 - \delta)(1 - \varepsilon_{mf})",
            r"u_s = \frac{\alpha_w \delta u_b}{f_e}, \quad u_e = \frac{u_{mf}}{\varepsilon_{mf}} - u_s",
            r"K_{bc} = 4.5 \frac{u_{mf}}{d_b} + 5.85 \frac{D_g^{1/2} g^{1/4}}{d_b^{5/4}}, \quad K_{ce} = 6.77 \sqrt{\frac{\varepsilon_{mf} D_g u_b}{d_b^3}}",
            r"\gamma_c = (1 - \varepsilon_{mf}) \left[ \frac{3 u_{mf} / \varepsilon_{mf}}{u_{br} - u_{mf} / \varepsilon_{mf}} + \alpha_w \right], \quad \gamma_e = (1 - \varepsilon_{mf}) \frac{1 - \delta}{\delta} - \gamma_c - \gamma_b",
        ],
    },
    "mechanical/U-6304": {
        "group": "multiphase-reactors",
        "slug": "u-6304-shrinking-particle",
        "featured_case": "U-6304-V1",
        "guidance": (
            "Use this for fine solids that dissolve or burn away. If a layer stays on the particle, use U-6301."
        ),
        "formulas_latex": [
            r"\theta_d = \frac{C_B d_0^2}{8 b D_f C_f}, \quad \theta_r = \frac{C_B d_0}{2 b k_s C_f}, \quad \theta_1 = \theta_d + \theta_r",
            r"\theta = \theta_d \left[ 1 - (1 - X)^{2/3} \right] + \theta_r \left[ 1 - (1 - X)^{1/3} \right]",
            r"d = d_0 (1 - X)^{1/3}",
        ],
    },
    "mechanical/U-6306": {
        "group": "multiphase-reactors",
        "slug": "u-6306-solids-mean-conversion",
        "featured_case": "U-6306-V1",
        "guidance": (
            "Use this with the complete time from U-6301 or from a test. The largest particles decide on "
            "a high conversion."
        ),
        "formulas_latex": [
            r"\theta_i = \theta_r \left( \frac{d_i}{d_r} \right)^a, \quad a = 1 \; \text{(reaction)}, \; 2 \; \text{(layer, film)}",
            r"\begin{gathered} \frac{\theta}{\theta_i} = X \; \text{(film)}, \quad 1 - (1 - X)^{1/3} \; \text{(reaction)}, \\ 1 - 3 (1 - X)^{2/3} + 2 (1 - X) \; \text{(layer)} \end{gathered}",
            r"\text{stirred:} \quad X_i = \int_0^1 \exp \left( -\frac{\theta_i \, p(X)}{\theta} \right) dX",
            r"X_m = \frac{\sum w_i X_i}{\sum w_i}",
        ],
    },
    "mechanical/U-8001": {
        "group": "reaction-safety",
        "slug": "u-8001-runaway-severity-likelihood",
        "featured_case": "U-8001-V1",
        "guidance": (
            "Use this for the first steps of an assessment of a fine chemical reaction. Then find the "
            "hazard class of the process with U-8005."
        ),
        "formulas_latex": [
            r"\begin{gathered} S_e = 1: \Delta t_{ad} \le 50 \; \mathrm{K} \; \text{(no pressure)}; \quad 2: < 200 \; \mathrm{K}; \\ 3: 200 \le \Delta t_{ad} < 400 \; \mathrm{K}; \quad 4: \ge 400 \; \mathrm{K} \end{gathered}",
            r"\begin{gathered} L_i = 1: \theta_m \ge 24 \; \mathrm{h}; \quad 2: 8 < \theta_m < 24 \; \mathrm{h}; \\ 3: 1 < \theta_m \le 8 \; \mathrm{h}; \quad 4: \theta_m \le 1 \; \mathrm{h} \end{gathered}",
            r"\begin{gathered} G_d = 1: Q_d < 400 \; \mathrm{J/g}; \quad 2: 400 \le Q_d \le 1200 \; \mathrm{J/g}; \\ 3: 1200 < Q_d < 3000 \; \mathrm{J/g}; \quad 4: Q_d \ge 3000 \; \mathrm{J/g} \end{gathered}",
        ],
    },
    "mechanical/U-8005": {
        "group": "reaction-safety",
        "slug": "u-8005-process-hazard-class",
        "featured_case": "U-8005-V1",
        "guidance": (
            "Use this after U-8002 and U-8101. A smaller accumulation, by slower dosing or a higher "
            "process temperature, lowers the highest temperature and often the class."
        ),
        "formulas_latex": [
            r"1: t_p < t_s < t_m < t_{24}; \quad 2: t_p < t_s < t_{24} < t_m",
            r"3: t_p \le t_m < t_s < t_{24}; \quad 4: t_p \le t_m < t_{24} < t_s; \quad 5: t_p < t_{24} < t_s < t_m",
            r"\Delta_m = t_m - t_s, \quad \Delta_{24} = t_{24} - t_s",
        ],
    },
    "mechanical/U-8206": {
        "group": "reaction-safety",
        "slug": "u-8206-quench-tank",
        "featured_case": "U-8206-V1",
        "guidance": (
            "Use this for a first size of a dump or quench tank. Take the whole content of the reactor as "
            "the discharge if it can all come over."
        ),
        "formulas_latex": [
            r"m_q c_q (t_x - t_q) = m_e \left[ c_p (t_e - t_x) + x_v h_v + q_r \right]",
            r"V_q = \frac{m_q}{\rho_q}, \quad V_L = V_q + \frac{m_e}{\rho}, \quad V_T = \frac{V_L}{f_L}",
            r"Q = \frac{m_q c_q (t_x - t_q)}{1000}, \quad f_m = \frac{m_q}{m_e}",
            r"p_2 = p_1 \, \frac{V_T - V_q}{V_T - V_L} \, \frac{T_x}{T_q}",
        ],
    },
    "mechanical/U-9003": {
        "group": "polymer-reactors",
        "slug": "u-9003-gel-point",
        "featured_case": "U-9003-V1",
        "guidance": (
            "Use this for polyesters, polyurethanes, phenolic or epoxy resins with monomers of three or "
            "more groups. Put a monomer with one group in the table too, it delays the gel."
        ),
        "formulas_latex": [
            r"f_A = \frac{\sum n_i f_i^2}{\sum n_i f_i}, \quad f_B = \frac{\sum m_j g_j^2}{\sum m_j g_j}, \quad r_g = \frac{\sum n_i f_i}{\sum m_j g_j}",
            r"\begin{gathered} p_c = \frac{1}{\sqrt{r_g (f_A - 1)(f_B - 1)}}, \quad p_B = r_g p_c \\ \text{one kind of group:} \quad p_c = \frac{1}{f_A - 1} \end{gathered}",
            r"f_n = \frac{2 \min \left( \sum n_i f_i, \sum m_j g_j \right)}{\sum n_i + \sum m_j}; \quad \text{one kind of group:} \quad \frac{\sum n_i f_i}{\sum n_i}",
            r"p_K = \frac{2}{f_n} \min \left( 1, \frac{1}{r_g} \right)",
            r"\Delta_p = p_c - p_A",
        ],
    },
    "mechanical/U-9006": {
        "group": "polymer-reactors",
        "slug": "u-9006-initiator-half-life",
        "featured_case": "U-9006-V1",
        "guidance": (
            "Use this to compare initiators at the temperature of the reaction, or to plan the dosing. "
            "The rate constant goes into U-9004."
        ),
        "formulas_latex": [
            r"E = \frac{R \ln (\theta_1 / \theta_2)}{\frac{1}{T_1} - \frac{1}{T_2}} \quad \text{or} \quad E_g",
            r"\theta_h = \theta_1 \exp \left[ \frac{E}{R} \left( \frac{1}{T} - \frac{1}{T_1} \right) \right], \quad k_d = \frac{\ln 2}{3600 \, \theta_h}",
            r"f_I = 2^{-\theta_t / \theta_h}, \quad \frac{1}{T_w} = \frac{1}{T_1} + \frac{R}{E} \ln \frac{\theta_w}{\theta_1}",
            r"n_I = 1000 \, I_0 V, \quad F_I = 3600 \, k_d n_I",
        ],
    },
    "mechanical/U-9104": {
        "group": "electrochemical-reactors",
        "slug": "u-9104-recirculated-electrolysis",
        "featured_case": "U-9104-V1",
        "guidance": (
            "Use this for metal recovery or waste water treatment from a tank. If the time ratio is well "
            "above 1, a higher flow helps."
        ),
        "formulas_latex": [
            r"X_p = 1 - \exp \left( -\frac{3600 \, k_m A}{q} \right) \; \text{(plug flow)}, \quad \frac{3600 \, k_m A}{q + 3600 \, k_m A} \; \text{(mixed)}",
            r"C = C_0 \exp \left( -\frac{X_p \, q \, \theta}{V} \right), \quad X = 1 - \frac{C}{C_0}",
            r"N_V = \frac{q \theta}{V}, \quad f_t = \frac{3600 \, k_m A}{X_p \, q}",
            r"I_0 = \frac{z F X_p \, q C_0}{3600}, \quad I_1 = \frac{I_0 C}{C_0}, \quad Q = \frac{z F V (C_0 - C)}{3600}",
        ],
    },
    "mechanical/U-9106": {
        "group": "electrochemical-reactors",
        "slug": "u-9106-cell-voltage",
        "featured_case": "U-9106-V1",
        "guidance": (
            "Use this to see which loss is worth lowering, or for the cooling of a stack. The cell "
            "voltage goes into U-9101 and U-9105."
        ),
        "formulas_latex": [
            r"\eta_a = b_a \lg \frac{j}{j_a}, \quad \eta_c = b_c \lg \frac{j}{j_c}",
            r"U_o = j \left( \frac{\delta_g}{\kappa_e} + R_m \right)",
            r"U_c = U_r + \eta_a + \eta_c + U_o + U_k, \quad \eta_V = \frac{U_r}{U_c}",
            r"q_h = j (U_c - U_h), \quad P = \frac{U_c \, j A_t}{1000}, \quad Q_h = \frac{q_h A_t}{1000}",
        ],
    },
    "mechanical/U-1005": {
        "group": "reaction-stoichiometry",
        "slug": "u-1005-number-of-independent-reactions",
        "featured_case": "U-1005-V1",
        "guidance": (
            "Use this before an equilibrium calculation with several species: it says how many reactions "
            "you need to write down."
        ),
        "formulas_latex": [
            r"R_i = N_s - r_a, \quad r_a = \operatorname{rank}(a_{ij})",
        ],
    },
    "mechanical/U-1008": {
        "group": "reaction-stoichiometry",
        "slug": "u-1008-mixed-feed-composition",
        "featured_case": "U-1008-V1",
        "guidance": (
            "Use this if the reactants come in separate streams: the rate depends on the concentrations "
            "after mixing, not on those in the streams."
        ),
        "formulas_latex": [
            r"q = \sum q_i, \quad C_{A0} = \frac{\sum q_i C_{Ai}}{q}, \quad C_{B0} = \frac{\sum q_i C_{Bi}}{q}",
            r"F_{A0} = q C_{A0}, \quad F_{B0} = q C_{B0}, \quad M_B = \frac{C_{B0}}{C_{A0}}, \quad X_m = \min \left( 1, \frac{M_B}{b} \right)",
            r"t_0 = \frac{\sum q_i t_i}{q}",
        ],
    },
    "mechanical/U-1104": {
        "group": "reaction-heat",
        "slug": "u-1104-reaction-heat-from-combustion",
        "featured_case": "U-1104-V1",
        "guidance": ("Use this for organic reactions if you find heats of combustion but no heats of formation."),
        "formulas_latex": [
            r"\Delta H = -\sum_i \nu_i \, \Delta H_{c,i}",
            r"\Delta H_1 = \frac{\Delta H}{|\nu_1|}, \quad q_r = -\frac{1000 \, \Delta H_1}{M}",
        ],
    },
    "mechanical/U-1107": {
        "group": "reaction-heat",
        "slug": "u-1107-feed-and-product-heat",
        "featured_case": "U-1107-V1",
        "guidance": (
            "Use this for the duties of the feed heater and the product cooler, before deciding on heat recovery."
        ),
        "formulas_latex": [
            r"Q_i = \frac{m_i \left[ c_i (t_2 - t_1) \pm x_i h_i \right]}{3600}, \quad + \; \text{if} \; t_2 \ge t_1",
            r"Q_h = \sum_{Q_i > 0} Q_i, \quad Q_c = -\sum_{Q_i < 0} Q_i",
            r"Q_n = Q_h - Q_c - Q_r, \quad f_c = \min \left( 1, \frac{Q_c}{Q_h} \right)",
        ],
    },
    "mechanical/U-1210": {
        "group": "reaction-stoichiometry",
        "slug": "u-1210-so2-oxidation-equilibrium",
        "featured_case": "U-1210-V1",
        "guidance": (
            "Use this for the equilibrium curve of a sulfuric acid converter. For the temperatures of "
            "several beds see the interstage cooling calculation."
        ),
        "formulas_latex": [
            r"\ln K_p = -\frac{\Delta G}{R T}, \quad \Delta G = G_{SO_3} - G_{SO_2} - \frac{G_{O_2}}{2}",
            r"K_p = \frac{y_3 + y_1 X_e}{y_1 (1 - X_e)} \sqrt{\frac{1 - y_1 X_e / 2}{(y_2 - y_1 X_e / 2) \, p}}",
        ],
    },
    "mechanical/U-1212": {
        "group": "reaction-stoichiometry",
        "slug": "u-1212-carbon-activity-of-gas",
        "featured_case": "U-1212-V1",
        "guidance": (
            "Use this for syngas, reformer and reducing gases: an activity above 1 warns of soot, plugged "
            "catalyst or metal dusting."
        ),
        "formulas_latex": [
            r"a_1 = \frac{K_1 \, p_{CO}^2}{p_{CO_2}}, \quad a_2 = \frac{K_2 \, p_{CO} \, p_{H_2}}{p_{H_2O}}, \quad a_3 = \frac{K_3 \, p_{CH_4}}{p_{H_2}^2}",
            r"p_i = y_i p \; \text{in bar}, \quad \ln K = -\frac{\Delta G}{R T}",
        ],
    },
    "mechanical/U-2006": {
        "group": "reaction-kinetics",
        "slug": "u-2006-michaelis-menten-inhibition",
        "featured_case": "U-2006-V1",
        "guidance": (
            "Use this for enzyme reactors: with substrate inhibition a stirred tank or slow dosing can beat a batch."
        ),
        "formulas_latex": [
            r"r_S = \frac{V_m S}{a + b S + S^2 / K_s}, \quad a = K_M \left( 1 + \frac{I_h}{K_c} \right), \quad b = 1 + \frac{I_h}{K_u}",
            r"V_a = \frac{V_m}{b}, \quad K_a = \frac{a}{b}, \quad S_b = \sqrt{a K_s}",
            r"V_m t = -a \ln(1 - X) + b S_0 X + \frac{S_0^2 \left[ 1 - (1 - X)^2 \right]}{2 K_s}",
            r"\tau = \frac{S_0 X}{r_S(S)}, \quad S = S_0 (1 - X)",
        ],
    },
    "mechanical/U-2007": {
        "group": "reaction-kinetics",
        "slug": "u-2007-autocatalytic-reaction",
        "featured_case": "U-2007-V1",
        "guidance": (
            "Use this if a reaction starts slowly and then speeds up. A stirred tank at the fastest point "
            "followed by a tube needs the least volume."
        ),
        "formulas_latex": [
            r"r = k_2 C_A C_P, \quad C_A = C_{A0} (1 - X), \quad C_P = C_{P0} + C_{A0} X",
            r"X_m = \frac{C_{A0} - C_{P0}}{2 C_{A0}}, \quad r_m = \frac{k_2 (C_{A0} + C_{P0})^2}{4}",
            r"t = \frac{\ln \dfrac{C_{A0} C_P}{C_A C_{P0}}}{k_2 (C_{A0} + C_{P0})}, \quad \tau_s = \frac{C_{A0} X}{r(X)}",
            r"\tau_c = \frac{C_{A0} X_m}{r_m} + t(X) - t(X_m) \quad \text{if} \; X > X_m",
        ],
    },
    "mechanical/U-2105": {
        "group": "reaction-kinetics",
        "slug": "u-2105-kissinger-activation-energy",
        "featured_case": "U-2105-V1",
        "guidance": (
            "Use this for DSC or DTA runs at three or more heating rates. For rates measured at constant "
            "temperature use the Arrhenius fit."
        ),
        "formulas_latex": [
            r"\ln \frac{\varphi}{T_m^2} = \ln \frac{A R}{E_a} - \frac{E_a}{R \, T_m}",
            r"\text{line of best fit over} \; 1/T_m, \quad A_l = \log_{10} A",
            r"k_s = A \exp \left( -\frac{E_a}{R \, T_s} \right), \quad t_h = \frac{\ln 2}{k_s}",
        ],
    },
    "mechanical/U-2203": {
        "group": "reaction-kinetics",
        "slug": "u-2203-temperature-for-catalyst-decay",
        "featured_case": "U-2203-V1",
        "guidance": (
            "Use this to plan a run: how fast must the temperature rise, and when is the highest temperature reached."
        ),
        "formulas_latex": [
            r"a = \exp \left( -\frac{E_a}{R} \, y \right), \quad y = \frac{1}{T_0} - \frac{1}{T}",
            r"t_r = \frac{E_a}{R} \, \frac{1 - \exp(-c y)}{k_{d0} \, c}, \quad c = \frac{E_a (1 - m_d) + E_d}{R}",
            r"\frac{dT}{dt} = k_{d0} T^2 \, \frac{R}{E_a} \exp(c y)",
        ],
    },
    "mechanical/U-2204": {
        "group": "reaction-kinetics",
        "slug": "u-2204-catalyst-charge-and-life",
        "featured_case": "U-2204-V1",
        "guidance": (
            "Use this to weigh a larger charge against more frequent changes: the yearly use shows which is cheaper."
        ),
        "formulas_latex": [
            r"W a_e = W_f",
            r"a_e = \begin{cases} \exp(-k_d t_r) & m_d = 1 \\ \left[ 1 + (m_d - 1) k_d t_r \right]^{-1/(m_d - 1)} & m_d \ne 1 \end{cases}",
            r"X_s = 1 - (1 - X)^{1/a_e}, \quad W_a = \frac{W h_a}{t_r}, \quad t_d = \frac{1}{k_d}",
        ],
    },
    "mechanical/U-3003": {
        "group": "ideal-reactors",
        "slug": "u-3003-batch-with-temperature-history",
        "featured_case": "U-3003-V1",
        "guidance": ("Use this to see how much already reacts while heating up and still reacts while cooling down."),
        "formulas_latex": [
            r"t_e = \int_0^{t_g} \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T(t)} \right) \right] dt",
            r"\int_0^X \frac{dX}{(1 - X)^n} = s \, t_e, \quad s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}",
            r"\frac{1}{T_c} = \frac{1}{T_R} - \frac{R}{E_a} \ln \frac{t_e}{t_g}",
        ],
    },
    "mechanical/U-3104": {
        "group": "ideal-reactors",
        "slug": "u-3104-parallel-stirred-tanks",
        "featured_case": "U-3104-V1",
        "guidance": (
            "Use this if tanks of different size share one feed: split the flow in proportion to the volumes."
        ),
        "formulas_latex": [
            *RATE_LAWS,
            r"\frac{X_i}{g(X_i)} = \frac{s V_i}{q_i}, \quad X = \frac{\sum q_i X_i}{\sum q_i}",
            r"\tau_b = \frac{\sum V_i}{\sum q_i} \; \text{in every tank}, \quad q_{ib} = \frac{V_i}{\tau_b}",
        ],
    },
    "mechanical/U-3106": {
        "group": "ideal-reactors",
        "slug": "u-3106-slurry-tank-solids-holdup",
        "featured_case": "U-3106-V1",
        "guidance": (
            "Use this if samples from the outlet contain less catalyst or solids than the tank: solids then pile up."
        ),
        "formulas_latex": [
            r"q C_f = q f_w C_t + k_s C_t V",
            r"C_o = f_w C_t, \quad m_s = C_t V, \quad \tau_L = \frac{V}{q}, \quad \tau_s = \frac{\tau_L}{f_w}",
            r"X_s = \frac{k_s \tau_s}{1 + k_s \tau_s}, \quad t_{95} = \frac{\ln 20}{f_w / \tau_L + k_s}",
        ],
    },
    "mechanical/U-4005": {
        "group": "residence-time",
        "slug": "u-4005-tracer-dose-and-sampling",
        "featured_case": "U-4005-V1",
        "guidance": ("Use this before a tracer test. Evaluate the samples afterwards with the pulse test calculation."),
        "formulas_latex": [
            r"E_{\theta} = \frac{N (N \theta)^{N-1} e^{-N \theta}}{(N-1)!}, \quad \theta = \frac{t}{t_m}, \quad t_m = \frac{V}{q}",
            r"M_t = \frac{f_p C_d V}{E_{\theta}(\theta_p)}, \quad \theta_p = \frac{N - 1}{N}, \quad C_p = f_p C_d",
            r"e^{-N \theta_g} \sum_{i=0}^{N-1} \frac{(N \theta_g)^i}{i!} = \varepsilon_t, \quad t_g = \theta_g t_m",
            r"\sigma_t = \frac{t_m}{\sqrt{N}}, \quad \Delta t_s = \frac{t_g}{n_s}, \quad t_i = f_i \sigma_t",
        ],
    },
    "mechanical/U-4106": {
        "group": "residence-time",
        "slug": "u-4106-segregation-model-conversion",
        "featured_case": "U-4106-V1",
        "guidance": ("Use this if you have a tracer curve and a rate law: no model of the flow is needed."),
        "formulas_latex": [
            *RATE_LAWS,
            r"E(t) = \frac{c(t)}{\int c \, dt}, \quad t_m = \int t E \, dt, \quad \sigma_r = \frac{\int (t - t_m)^2 E \, dt}{t_m^2}",
            r"X_s = \int X(t) \, E \, dt, \quad G(X(t)) = s t, \quad G(X) = \int_0^X \frac{dX}{g(X)}",
        ],
    },
    "mechanical/U-4110": {
        "group": "residence-time",
        "slug": "u-4110-mixing-and-reaction-time",
        "featured_case": "U-4110-V1",
        "guidance": (
            "Use this to see whether a tank may be treated as well mixed. With a share of a few per cent "
            "the ideal equations hold."
        ),
        "formulas_latex": [
            r"\theta_r = \frac{1}{s}, \quad s = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}, \quad f_t = \frac{\theta_m}{\theta_r}",
            r"\int_0^{X_m} \frac{dX}{(1 - X)^n} = s \theta_m, \quad \int_0^{X_a} \frac{dX}{(1 - X)^n} = s \theta_a",
            r"f_s = \frac{\theta_m}{60 \, \tau}",
        ],
    },
    "mechanical/U-5112": {
        "group": "reactor-heat",
        "slug": "u-5112-catalyst-dilution-inert-packing",
        "featured_case": "U-5112-V1",
        "guidance": ("Use this for the first metres of a multitubular reactor with a strongly exothermic reaction."),
        "formulas_latex": [
            r"q_g = \frac{r_w \rho_b h_r}{3600}, \quad q_w = \frac{4 U \Delta t_a}{d_t}",
            r"x_i = \max \left( 0, 1 - \frac{q_w}{q_g} \right), \quad f_i = \frac{x_i}{1 - x_i}, \quad f_L = \frac{1}{1 - x_i}",
            r"d_m = \frac{4 U \Delta t_a}{q_g}, \quad V_i = \frac{f_i W}{\rho_b}",
        ],
    },
    "mechanical/U-6005": {
        "group": "catalyst-particles",
        "slug": "u-6005-effectiveness-factor-reversible",
        "featured_case": "U-6005-V1",
        "guidance": (
            "Use this near equilibrium, for example for shift or isomerisation: the usual modulus is then "
            "too optimistic."
        ),
        "formulas_latex": [
            r"\varphi^2 = k_v R^2 \left( \frac{1}{D_e} + \frac{1}{K D_p} \right), \quad \varphi_1^2 = \frac{k_v R^2}{D_e}",
            r"\eta = \frac{3 (\varphi \coth \varphi - 1)}{\varphi^2} \; \text{(sphere)}, \quad \frac{2 I_1(\varphi)}{\varphi I_0(\varphi)} \; \text{(cylinder)}, \quad \frac{\tanh \varphi}{\varphi} \; \text{(slab)}",
            r"r_v = \eta k_v \left( C_s - \frac{C_p}{K} \right)",
            r"C_e = \frac{D_e C_s + D_p C_p}{D_e + K D_p}",
        ],
    },
    "mechanical/U-6105": {
        "group": "catalyst-particles",
        "slug": "u-6105-monolith-honeycomb-catalyst",
        "featured_case": "U-6105-V1",
        "guidance": (
            "Use this for exhaust gas and SCR honeycombs: it shows whether more cells or a longer block is needed."
        ),
        "formulas_latex": [
            r"p_c = \frac{1}{\sqrt{n_c}}, \quad d_h = p_c - \delta_w",
            r"\varepsilon_o = d_h^2 n_c \; \text{(square)}, \; \frac{\pi d_h^2 n_c}{4} \; \text{(round)}",
            r"a_v = \frac{4 \varepsilon_o}{d_h}, \quad u_c = \frac{u_f}{\varepsilon_o}, \quad Re = \frac{\rho u_c d_h}{\mu}",
            r"\Delta p = \frac{2 c_f \mu u_c L}{d_h^2}, \quad c_f = 14.227 \; \text{(square)}, \; 16 \; \text{(round)}",
            r"k_m = \frac{c_s D_g}{d_h}, \quad c_s = 2.976 \; \text{(square)}, \; 3.657 \; \text{(round)}",
            r"N_t = \frac{k_m a_v L}{u_f}, \quad X_m = 1 - e^{-N_t}",
        ],
    },
    "mechanical/U-6107": {
        "group": "catalyst-particles",
        "slug": "u-6107-moving-bed-reactor-decay",
        "featured_case": "U-6107-V1",
        "guidance": ("Use this for a bed with continuous regeneration: a higher catalyst flow keeps the activity up."),
        "formulas_latex": [
            r"\frac{da}{dW} = -\frac{k_d}{U_s} \, a^{m_d}, \quad a(0) = 1",
            r"W_e = \int_0^W a \, dW, \quad \int_0^X \frac{dX}{(1 - X)^n} = \frac{r_0}{F_{A0}} \, W_e",
            r"t_s = \frac{W}{U_s}",
        ],
    },
    "mechanical/U-6108": {
        "group": "catalyst-particles",
        "slug": "u-6108-riser-reactor-coking",
        "featured_case": "U-6108-V1",
        "guidance": ("Use this for catalytic cracking in a riser: most of the conversion happens in the first metres."),
        "formulas_latex": [
            r"t = \frac{z}{u_p}, \quad a = e^{-k_d t} \; \text{or} \; \frac{1}{1 + A_c \sqrt{t}}",
            r"I(t) = \int_0^t a \, dt = \frac{1 - e^{-k_d t}}{k_d} \; \text{or} \; \frac{2}{A_c} \left[ \sqrt{t} - \frac{\ln(1 + A_c \sqrt{t})}{A_c} \right]",
            r"\int_0^X \frac{dX}{(1 - X)^n} = \frac{r_0}{C_{A0}} \, \frac{u_p}{u_g} \, I(t_p), \quad t_p = \frac{L}{u_p}",
        ],
    },
    "mechanical/U-6205": {
        "group": "catalyst-particles",
        "slug": "u-6205-fluidized-bed-conversion",
        "featured_case": "U-6205-V1",
        "guidance": (
            "Use the results of the bubble calculation as inputs. If the fast limit is close to the "
            "result, smaller bubbles help more than more catalyst."
        ),
        "formulas_latex": [
            r"\frac{1}{K_R - \gamma_b} = \frac{k_c}{K_{bc}} + \cfrac{1}{\gamma_c + \cfrac{1}{1/\gamma_e + k_c/K_{ce}}}",
            r"X = 1 - \exp \left( -\frac{k_c K_R h}{u_b} \right)",
            r"\text{slow:} \; K_R = \gamma_b + \gamma_c + \gamma_e, \quad \text{fast:} \; K_R = \gamma_b + \frac{K_{bc}}{k_c}, \quad f_K = \frac{K_R}{\gamma_b + \gamma_c + \gamma_e}",
            r"W = \rho_p (1 - \delta)(1 - \varepsilon_{mf}) h \, \frac{\pi D_t^2}{4}",
        ],
    },
    "mechanical/U-6303": {
        "group": "catalyst-particles",
        "slug": "u-6303-gas-solid-controlling-step",
        "featured_case": "U-6303-V1",
        "guidance": ("Use this first, then calculate other sizes and times with the shrinking core calculation."),
        "formulas_latex": [
            r"g_1 = X, \quad g_2 = 1 - 3 (1 - X)^{2/3} + 2 (1 - X), \quad g_3 = 1 - (1 - X)^{1/3}",
            r"t = \tau_m g_m: \quad \frac{1}{\tau_m} = \frac{\sum t_i \, g_{m,i}}{\sum t_i^2}",
            r"e_m = \sqrt{\frac{1}{N} \sum \left( g_{m,i} - \frac{t_i}{\tau_m} \right)^2}",
            r"n_d = \frac{\ln(t_2 / t_1)}{\ln(d_2 / d_1)}, \quad \text{both times for conversion} \; X_2",
        ],
    },
    "mechanical/U-6308": {
        "group": "reaction-heat",
        "slug": "u-6308-limestone-calcination-heat-equilibrium",
        "featured_case": "U-6308-V1",
        "guidance": (
            "Use this for kilns and calcium looping: in pure CO2 at atmospheric pressure calcination "
            "starts only near 890 °C."
        ),
        "formulas_latex": [
            r"\ln p_e = -\frac{\Delta G}{R T}, \quad \Delta G = G_{CaO} + G_{CO_2} - G_{CaCO_3}",
            r"t_d: \quad p_e(t_d) = p_C",
            r"Q = n \left[ H_{CaCO_3}(T) - H_{CaCO_3}(T_0) + X \, \Delta H(T) \right], \quad n = \frac{w_C m_s}{M}",
        ],
    },
    "mechanical/U-7001": {
        "group": "multiphase-reactors",
        "slug": "u-7001-bubble-column-gas-holdup",
        "featured_case": "U-7001-V1",
        "guidance": (
            "Use this for the height of a bubble column and as the first step to the interfacial area and "
            "the mass transfer."
        ),
        "formulas_latex": [
            r"\frac{\varepsilon_{AY}}{(1 - \varepsilon_{AY})^4} = c_1 Bo^{1/8} Ga^{1/12} Fr, \quad c_1 = 0.20 \; \text{or} \; 0.25",
            r"Bo = \frac{g d_c^2 \rho_L}{\sigma_L}, \quad Ga = \frac{g d_c^3 \rho_L^2}{\mu_L^2}, \quad Fr = \frac{u_G}{\sqrt{g d_c}}, \quad Mo = \frac{g \mu_L^4}{\rho_L \sigma_L^3}",
            r"\varepsilon_H = \frac{1}{2 + \dfrac{0.35}{u_G} \left( \dfrac{\rho_L}{1000} \, \dfrac{\sigma_L}{0.072} \right)^{1/3}}",
            r"\varepsilon_{HK} = 0.505 \, u_G^{0.47} \left( \frac{0.072}{\sigma_L} \right)^{2/3} \left( \frac{0.001}{\mu_L} \right)^{0.05}",
            r"\varepsilon_{H8} = 0.672 f_i \left( \frac{u_G \mu_L}{\sigma_L} \right)^{0.578} Mo^{-0.131} \left( \frac{\rho_G}{\rho_L} \right)^{0.062} \left( \frac{\mu_G}{\mu_L} \right)^{0.107}",
            r"\varepsilon_K = 0.728 U - 0.485 U^2 + 0.0975 U^3, \quad U = u_G \left[ \frac{\rho_L^2}{\sigma_L (\rho_L - \rho_G) g} \right]^{1/4}",
            r"\varepsilon_R = 296 \, u_G^{0.44} \rho_L^{-0.98} \sigma_L^{-0.16} \rho_G^{0.19} + 0.009",
            r"\varepsilon_S = 0.2 \, Bo^{-0.13} Ga^{0.11} Fr^{0.54}, \quad H_g = \frac{H_0}{1 - \varepsilon_{AY}}, \quad \text{all in SI units}",
        ],
    },
    "mechanical/U-7002": {
        "group": "multiphase-reactors",
        "slug": "u-7002-bubble-column-flow-regime",
        "featured_case": "U-7002-V1",
        "guidance": (
            "Use this first: in the even regime bubbles are small and gentle, above it mixing and heat "
            "transfer are strong."
        ),
        "formulas_latex": [
            r"u_s = 1.125 \, \frac{\sigma_L}{\mu_L} \left( \frac{\sigma_L^3 \rho_L}{g \mu_L^4} \right)^{-0.273} \left( \frac{\rho_L}{\rho_G} \right)^{0.03} D_h^{0.4} f_A^{-0.3} D_o^{-0.39}",
            r"u_t = 1.55 \, u_s \exp \left( -193 \, \rho_G^{-0.61} \mu_L^{0.5} \sigma_L^{0.11} \right) D_h^{0.5} f_A^{-0.31} D_o^{0.01} \; \text{(SI units)}",
            r"D_h = \frac{d_h}{l}, \quad l = \sqrt{\frac{\sigma_L}{g (\rho_L - \rho_G)}}, \quad f_A = \frac{H_0}{d_c}",
            r"D_o = \frac{d_b}{d_o}, \quad d_b = \left[ \frac{6 \, \sigma_L \, d_o}{g (\rho_L - \rho_G)} \right]^{1/3}",
            r"\varepsilon_G = \frac{u_G}{u_s} \; \text{for} \; u_G \le u_t, \quad \varepsilon_t = \frac{u_t}{u_s}",
        ],
    },
    "mechanical/U-7003": {
        "group": "multiphase-reactors",
        "slug": "u-7003-bubble-column-interfacial-area",
        "featured_case": "U-7003-V1",
        "guidance": (
            "Use this if you need the area by itself, for example for a fast reaction at the interface. "
            "For slow reactions use the volumetric coefficient."
        ),
        "formulas_latex": [
            r"a_G = \frac{6 \varepsilon_G}{d_b}, \quad a_L = \frac{a_G}{1 - \varepsilon_G}, \quad A_G = a_G V_g",
            r"\text{correlation:} \; a_G = \frac{1}{3 d_c} \, Bo^{0.5} Ga^{0.1} \varepsilon_G^{1.13}, \quad d_s = \frac{6 \varepsilon_G}{a_G}",
            r"Bo = \frac{g d_c^2 \rho_L}{\sigma_L}, \quad Ga = \frac{g d_c^3 \rho_L^2}{\mu_L^2}, \quad n_B = \frac{0.006 \, \varepsilon_G}{\pi d_s^3}",
        ],
    },
    "mechanical/U-7004": {
        "group": "multiphase-reactors",
        "slug": "u-7004-bubble-column-mass-transfer",
        "featured_case": "U-7004-V1",
        "guidance": ("Use this to see how much gas a bubble column can dissolve, for example oxygen or hydrogen."),
        "formulas_latex": [
            r"\frac{\beta_A d_c^2}{D_L} = 0.6 \, Sc^{0.5} Bo^{0.62} Ga^{0.31} \varepsilon_G^{1.1}",
            r"\frac{\beta_K d_c^2}{D_L} = 0.452 \, Sc^{0.5} \left( \frac{d_c u_G \rho_L}{\mu_L} \right)^{0.75} Bo^{0.6} \left( \frac{u_G^2}{g d_c} \right)^{7/60}",
            r"\beta_S = 0.467 \, u_G^{0.82} \quad \text{(1/s, } u_G \text{ in m/s, water)}",
            r"Sc = \frac{\mu_L}{\rho_L D_L}, \quad Bo = \frac{g d_c^2 \rho_L}{\sigma_L}, \quad Ga = \frac{g d_c^3 \rho_L^2}{\mu_L^2}",
            r"N_V = 3600 \, \beta_A (C_s - C_b), \quad t_{\beta} = \frac{1 - \varepsilon_G}{\beta_A}",
        ],
    },
    "mechanical/U-7203": {
        "group": "multiphase-reactors",
        "slug": "u-7203-three-phase-fluidized-bed",
        "featured_case": "U-7203-V1",
        "guidance": (
            "Use this for a first size of a three-phase bed with coarse particles, and compare the two "
            "values for the solid."
        ),
        "formulas_latex": [
            r"1 - \varepsilon_S = 1.03 \, Fr^{0.094} Ga^{-0.026}",
            r"1 - \varepsilon_{Sa} = 1.53 \, Re^{0.275} Ga^{-0.171}",
            r"Fr = \frac{u_L^2}{g d_p}, \quad Ga = \frac{d_p^3 \rho_L^2 g}{\mu_L^2}, \quad Re = \frac{\rho_L u_L d_p}{\mu_L}",
            r"\varepsilon_G = 0.15 \left( \frac{u_G^5 \rho_L}{u_L \sigma_L g} \right)^{0.100}, \quad \varepsilon_L = 1 - \varepsilon_S - \varepsilon_G",
            r"\varepsilon_{La} = 0.45 \, u_L^{0.269} u_G^{-0.146} (\rho_S - \rho_L)^{-1.072} \; \text{(cm, g, s)}",
            r"u_{mf} = 0.014 \, \rho_S^{3.70} \mu_L^{-0.473} \; \text{(cm, g, s, poise)}",
            r"H_b = \frac{4 m_S}{\pi D_t^2 \rho_S \varepsilon_S}, \quad p_z = g (\rho_S \varepsilon_S + \rho_L \varepsilon_L)",
        ],
    },
    "mechanical/U-7204": {
        "group": "multiphase-reactors",
        "slug": "u-7204-liquid-liquid-reaction-rate",
        "featured_case": "U-7204-V1",
        "guidance": (
            "Use this to see whether stronger stirring helps: if the liquid works to nearly 100 %, only a "
            "higher temperature or more reacting liquid does."
        ),
        "formulas_latex": [
            r"a_d = \frac{6 \varphi_d}{d_s}, \quad Ha = \frac{\sqrt{k_1 D_L}}{k_L}",
            r"r_V = k_L a_d Ha \, \frac{C_i \cosh Ha - C_b}{\sinh Ha}, \quad f_b = \frac{C_b}{C_i}",
            r"k_L a_d Ha \, \frac{C_i - C_b \cosh Ha}{\sinh Ha} = k_1 C_b \left( 1 - \varphi_d - \frac{a_d D_L}{k_L} \right)",
            r"r_R = k_1 C_i (1 - \varphi_d), \quad r_T = k_L a_d C_i, \quad \eta_L = \frac{r_V}{r_R}",
        ],
    },
    "mechanical/U-9203": {
        "group": "treatment-reactors",
        "slug": "u-9203-scr-catalyst-ageing",
        "featured_case": "U-9203-V1",
        "guidance": (
            "Use this to plan outages: adding a layer first and changing the oldest later uses the catalyst best."
        ),
        "formulas_latex": [
            r"K = K_o \, e^{-\theta_h / \tau_d}, \quad f_K = \frac{K}{K_o}",
            r"\theta_t = -\tau_d \ln f_l, \quad \theta_l = \max(0, \theta_t - \theta_h)",
            r"\text{add:} \; f_a = f_K + \frac{1}{n_l}, \quad \text{change:} \; f_a = \frac{(n_l - 1) f_K + 1}{n_l}, \quad \theta_a = \tau_d \ln \frac{f_a}{f_l}",
        ],
    },
    "mechanical/U-9302": {
        "group": "treatment-reactors",
        "slug": "u-9302-disinfection-log-inactivation-steps",
        "featured_case": "U-9302-V1",
        "guidance": (
            "Use this if chlorine, chloramine or ozone follow each other, or for a pipe behind a basin. "
            "For one step with free chlorine the other calculation finds the CT value itself."
        ),
        "formulas_latex": [
            r"CT_i = C_i \theta_i, \quad CT = \sum CT_i",
            r"f_G = \sum \frac{CT_i}{K_{G,i}}, \quad L_G = 3 f_G",
            r"f_V = \sum \frac{CT_i}{K_{V,i}}, \quad L_V = 4 f_V",
        ],
    },
    "mechanical/U-9304": {
        "group": "treatment-reactors",
        "slug": "u-9304-uv-reactor-validation-factor",
        "featured_case": "U-9304-V1",
        "guidance": (
            "Use this to check a validation report or to see how much a lower scatter of the test would gain."
        ),
        "formulas_latex": [
            r"D_V = \frac{D_R}{f_V}, \quad f_V = B_R (1 + u_V)",
            r"u_V = \sqrt{u_T^2 + u_S^2 \; [u_S > 0.10] + u_D^2 \; [u_D > 0.30]}",
            r"u_T = \frac{t_s s_R}{D_R} \; \text{(setpoint)} \; \text{or} \; u_I \; \text{(calculated dose)}",
            r"D_n = D_q f_V, \quad f_D = \frac{D_V}{D_q}",
        ],
    },
    "mechanical/U-9305": {
        "group": "treatment-reactors",
        "slug": "u-9305-electric-energy-per-order",
        "featured_case": "U-9305-V1",
        "guidance": ("Use this to compare UV and oxidation processes, or to carry a pilot test over to the real flow."),
        "formulas_latex": [
            r"E_V = \frac{P}{q} \; \text{(flow)}, \; \frac{P \theta}{V} \; \text{(batch)}, \quad l_r = \lg \frac{\gamma_1}{\gamma_2}",
            r"E_{EO} = \frac{E_V}{l_r}, \quad E_{EM} = \frac{1000 \, E_V}{\gamma_1 - \gamma_2}",
            r"P_2 = E_{EO} \, q_2 \, l_2",
        ],
    },
    "mechanical/U-9306": {
        "group": "treatment-reactors",
        "slug": "u-9306-photochemical-reactor-rate",
        "featured_case": "U-9306-V1",
        "guidance": (
            "Use this for a lamp reactor: beyond an absorbance of about 2 a thicker layer or more "
            "reactant brings nothing more."
        ),
        "formulas_latex": [
            r"q_p = \frac{3600 \, P_e}{E}, \quad E = \frac{N_A h c}{\lambda}",
            r"A = \varepsilon_m C l_p + A_o, \quad f_a = 1 - 10^{-A}, \quad f_r = f_a \, \frac{\varepsilon_m C l_p}{A}",
            r"r = \frac{\Phi q_p f_r}{V}",
            r"\theta_X = \frac{V}{\Phi q_p} \int_{C_0 (1 - X)}^{C_0} \frac{dC}{f_r(C)}, \quad \theta_m = \frac{C_0 X V}{\Phi q_p}",
        ],
    },
    "mechanical/U-5109": {
        "group": "reactor-heat",
        "slug": "u-5109-safe-tube-diameter",
        "featured_case": "U-5109-V1",
        "guidance": (
            "Use this at the start of a design to pick tube diameter and coolant temperature together. "
            "Then calculate the profile along the tube."
        ),
        "formulas_latex": [
            r"k(T) = k_r \exp \left[ \frac{E}{R} \left( \frac{1}{T_r} - \frac{1}{T} \right) \right], \quad S = \frac{k_X}{k_P}, \quad S(T_h) = S_a",
            r"d_1 = \frac{4 U (T_h - T_K)}{q_h}, \quad q_h = C_0 \left( k_P h_P + k_X h_X \right)_{T_h}",
            r"d_2 = \frac{d_1}{1 - \frac{T_h - T_K}{\Delta t_P} \cdot \frac{1 + S_K}{1 + S_K h_X / h_P}}, \quad \Delta t_P = \frac{C_0 h_P}{\rho c_p}",
            r"n_L = \frac{(k_P + k_X)_{T_h}}{(k_P + k_X)_{T_K}}",
        ],
    },
    "mechanical/U-6103": {
        "group": "catalyst-particles",
        "slug": "u-6103-axial-mixing-bed-length",
        "featured_case": "U-6103-V1",
        "guidance": (
            "Use this before kinetic tests in a short laboratory bed. It also covers trickle beds, with "
            "the Péclet number of the liquid."
        ),
        "formulas_latex": [
            r"\frac{H_m}{d_p} = \frac{n}{f_a Pe_p} \ln \frac{1}{1 - X}",
            r"f_x = \frac{n}{Pe_H} \ln \frac{1}{1 - X}, \quad Pe_H = Pe_p \frac{H}{d_p}, \quad Pe_m = \frac{n}{f_a} \ln \frac{1}{1 - X}",
        ],
    },
    "mechanical/U-7005": {
        "group": "multiphase-reactors",
        "slug": "u-7005-molten-wax-gas-holdup",
        "featured_case": "U-7005-V1",
        "guidance": (
            "Use this for hot wax instead of the correlations for water, which give less gas than foaming wax holds."
        ),
        "formulas_latex": [
            r"\text{foam, holes: } 100 \, \varepsilon_G = 12 \, Bo^{-0.19} We^{0.13} Ga^{0.11} Fr^{0.19}",
            r"\text{churning, holes: } 100 \, \varepsilon_G = 25 \, Bo^{0.15} Fr^{0.60}",
            r"\begin{gathered} \text{sintered plate, } u_G \text{ in m/s:} \\ \text{foam } 100 \, \varepsilon_G = \frac{10560 \, u_G}{1 + 130 \, u_G}, \quad \text{churning } 98 \, u_G^{0.61} \end{gathered}",
            r"\begin{gathered} Bo = \frac{d_c^2 \rho_L g}{\sigma_L}, \quad We = \frac{d_o \rho_G u_o^2}{\sigma_L} \\ Ga = \frac{d_c^3 g \rho_L^2}{\mu_L^2}, \quad Fr = \frac{u_G}{\sqrt{g d_c}} \end{gathered}",
            r"H_G = \frac{H_0}{1 - \varepsilon_G}, \quad u_m = \frac{u_G}{\varepsilon_G}",
        ],
    },
    "mechanical/U-7006": {
        "group": "multiphase-reactors",
        "slug": "u-7006-slurry-column-solids-profile",
        "featured_case": "U-7006-V1",
        "guidance": (
            "Use this to see whether the catalyst collects at the bottom, where it would overheat and starve."
        ),
        "formulas_latex": [
            r"u_p = 1.33 \, u_t^{0.75} u_G^{0.25} \varphi_L^{2.5}, \quad \varphi_L = 1 - \frac{C_m}{\rho_s}",
            r"\begin{gathered} E_s = \frac{u_G d_c}{Pe_s}, \quad Pe_s = 8.4 \left( \frac{Fr^6}{Re} \right)^{0.107} \\ Fr = \frac{u_G}{\sqrt{g d_c}}, \quad Re = \frac{u_G d_c \rho_L}{\mu_L} \end{gathered}",
            r"\text{no flow: } C_x = C_B e^{-N_s x}, \quad C_B = \frac{C_m N_s}{1 - e^{-N_s}}, \quad N_s = \frac{\varphi_L u_p H_G}{E_s}",
            r"\text{flow: } \frac{C_x}{C_m} = \frac{w - v \, e^{(w - v)(x - 1) H_G / E_s}}{w - v}, \quad v = \varphi_L u_p, \quad w = \frac{u_s}{1 - \varepsilon_G}",
        ],
    },
    "mechanical/U-7010": {
        "group": "multiphase-reactors",
        "slug": "u-7010-airlift-liquid-circulation",
        "featured_case": "U-7010-V1",
        "guidance": (
            "Use this for draft tubes in bubble columns and for outer loops. The gas velocity refers to "
            "the riser, not to the whole vessel."
        ),
        "formulas_latex": [
            r"h_L = H (\varepsilon_r - \varepsilon_d) = \frac{1}{2 g} \left[ \zeta_r \left( \frac{u_{Lr}}{1 - \varepsilon_r} \right)^2 + \zeta_d \left( \frac{u_{Ld}}{1 - \varepsilon_d} \right)^2 \right]",
            r"u_{Ld} = u_{Lr} \frac{A_r}{A_d}, \quad \varepsilon_r = \frac{u_G}{C_0 (u_G + u_{Lr}) + u_b}",
            r"\theta_c = \frac{H (1 - \varepsilon_r)}{u_{Lr}} + \frac{H (1 - \varepsilon_d)}{u_{Ld}}",
        ],
    },
    "mechanical/U-7101": {
        "group": "multiphase-reactors",
        "slug": "u-7101-three-phase-resistances",
        "featured_case": "U-7101-V1",
        "guidance": (
            "Use this to see which step to improve: smaller particles, more mixing, or a more active catalyst."
        ),
        "formulas_latex": [
            r"\frac{1}{K_o} = \frac{1}{H_c k_G a} + \frac{1}{k_L a} + \frac{1}{k_c a} + \frac{1}{\eta k \rho_b}",
            r"r_V = \frac{K_o C_G}{H_c}, \quad r_m = \frac{r_V}{\rho_b}, \quad C_s = \frac{r_V}{\eta k \rho_b}",
            r"V_b = \frac{q_G H_c}{K_o} \ln \frac{1}{1 - X}, \quad W = V_b \rho_b",
        ],
    },
    "mechanical/U-7102": {
        "group": "multiphase-reactors",
        "slug": "u-7102-trickle-bed-pressure-loss",
        "featured_case": "U-7102-V1",
        "guidance": (
            "Use this for hydrotreating and other fixed beds with gas and liquid from the top. For one "
            "phase alone use the equation of Ergun."
        ),
        "formulas_latex": [
            r"\frac{\Delta p}{H} = \frac{2 f G^2}{d_h \rho_G}, \quad d_h = d_p \left[ \frac{16 \varepsilon_B^3}{9 \pi (1 - \varepsilon_B)^2} \right]^{1/3}",
            r"\text{Larachi: } f = \frac{1}{\kappa^{1.5}} \left( 31.3 + \frac{17.3}{\sqrt{\kappa}} \right), \quad \kappa = X_G (Re_L We_L)^{0.25}",
            r"\text{Ellman: } f = \frac{200}{(X_G \xi)^{1.2}} + \frac{85}{(X_G \xi)^{0.5}}, \quad \xi = \frac{Re_L^2}{0.001 + Re_L^{1.5}}",
            r"X_G = \frac{G}{L} \sqrt{\frac{\rho_L}{\rho_G}}, \quad Re_L = \frac{L d_p}{\mu_L}, \quad We_L = \frac{L^2 d_p}{\rho_L \sigma_L}",
        ],
    },
    "mechanical/U-7103": {
        "group": "multiphase-reactors",
        "slug": "u-7103-trickle-bed-liquid-holdup",
        "featured_case": "U-7103-V1",
        "guidance": (
            "Use the range of the four results: it shows how sure the holdup is. Measure it with a tracer "
            "if the residence time decides."
        ),
        "formulas_latex": [
            r"\text{Larachi: } \beta = 1 - 10^{-\gamma}, \quad \gamma = \frac{1.22 \, We_L^{0.15}}{X_G^{0.15} Re_L^{0.2}}",
            r"\text{Ellman: } \beta = 10^{0.001 - 0.42 / \xi^{0.48}}, \quad \xi = X_G^{-0.5} Re_L^{-0.3} \left( \frac{6 d_h}{d_p} \right)^{0.3}",
            r"\begin{gathered} \text{Specchia: } \beta = 3.86 \, Re_L^{0.545} \, (\psi Ga_L)^{-0.42} \left[ \frac{6 (1 - \varepsilon_B)}{\varepsilon_B} \right]^{0.65} \\ \psi = 1 + \frac{p_z}{\rho_L g} \end{gathered}",
            r"\begin{gathered} \text{Holub: } \beta = \left( \frac{E_1 Re_B + E_2 Re_B^2}{\psi Ga_B} \right)^{1/3} \\ Re_B = \frac{Re_L}{1 - \varepsilon_B}, \quad Ga_B = Ga_L \left( \frac{\varepsilon_B}{1 - \varepsilon_B} \right)^3 \end{gathered}",
            r"\begin{gathered} Re_L = \frac{L d_p}{\mu_L}, \quad Ga_L = \frac{d_p^3 \rho_L^2 g}{\mu_L^2} \\ We_L = \frac{L^2 d_p}{\rho_L \sigma_L}, \quad X_G = \frac{G}{L} \sqrt{\frac{\rho_L}{\rho_G}} \end{gathered}",
            r"\varepsilon = \beta \varepsilon_B, \quad \theta = \frac{\varepsilon H \rho_L}{L}",
        ],
    },
    "mechanical/U-7104": {
        "group": "multiphase-reactors",
        "slug": "u-7104-trickle-bed-wetting",
        "featured_case": "U-7104-V1",
        "guidance": (
            "Use this for small pilot beds above all: their liquid velocity is low, so a part of the "
            "catalyst stays dry."
        ),
        "formulas_latex": [
            r"\eta_W = 1.104 \, Re_B^{1/3} \left[ \frac{1 + p_z / (\rho_L g)}{Ga_B} \right]^{1/9} \le 1",
            r"Re_B = \frac{L d_p}{\mu_L (1 - \varepsilon_B)}, \quad Ga_B = \frac{d_p^3 \rho_L^2 g \, \varepsilon_B^3}{\mu_L^2 (1 - \varepsilon_B)^3}",
            r"L_w = L \left( \frac{\eta_w}{\eta_W} \right)^3",
        ],
    },
    "mechanical/U-8106": {
        "group": "reaction-safety",
        "slug": "u-8106-package-decomposition-temperature",
        "featured_case": "U-8106-V1",
        "guidance": (
            "Use this to judge a larger drum than the one that was tested. The larger package cools more "
            "slowly, so its limit is lower."
        ),
        "formulas_latex": [
            r"\text{liquid: } \omega = \frac{U S}{V \rho c_p}, \quad \text{solid: } \omega = \frac{\lambda}{\rho c_p} \sum \left( \frac{\mu_i}{r_i} \right)^2",
            r"\begin{gathered} \text{sphere: } 1 - \mu \cot \mu = Bi, \quad \text{flat pair of sides: } \mu \tan \mu = Bi \\ \text{round side: } \frac{\mu J_1(\mu)}{J_0(\mu)} = Bi, \quad Bi = \frac{U r_i}{\lambda} \end{gathered}",
            r"T_1 = T_{c1} - \frac{R T_{c1}^2}{E_a}, \quad T_2 = T_{c2} - \frac{R T_{c2}^2}{E_a}",
            r"\frac{E_a}{R} \left( \frac{1}{T_{c1}} - \frac{1}{T_{c2}} \right) = \ln \frac{\omega_2 T_{c2}^2}{\omega_1 T_{c1}^2}",
        ],
    },
    "mechanical/U-8201": {
        "group": "reaction-safety",
        "slug": "u-8201-leung-vent-area",
        "featured_case": "U-8201-V1",
        "guidance": (
            "Use this for a first size of the vent when boiling can carry the heat of the runaway away. "
            "Then check the flow in the real vent line."
        ),
        "formulas_latex": [
            r"w = \frac{m_0 q}{\left( \sqrt{\frac{V}{m_0} \frac{h_v}{\Delta v}} + \sqrt{c_L (T_m - T_s)} \right)^2}, \quad q = \frac{q_s + q_m}{2}",
            r"\frac{h_v}{\Delta v} = T p_T, \quad G = \frac{F}{\sqrt{c_L T_s}} \frac{h_v}{\Delta v}",
            r"A = \frac{w}{G}, \quad d = \sqrt{\frac{4 A}{\pi}}",
            r"m_p = \sqrt{\frac{w V}{q} \frac{h_v}{\Delta v}}, \quad \theta_p = \frac{m_0 - m_p}{w}",
        ],
    },
    "mechanical/U-8202": {
        "group": "reaction-safety",
        "slug": "u-8202-fauske-vent-area",
        "featured_case": "U-8202-V1",
        "guidance": (
            "Use this for a quick check with nothing but an adiabatic test and the vapour pressure at two points."
        ),
        "formulas_latex": [
            r"A = \frac{m_0 r_T}{2 F \sqrt{T_s / c_L} \, (p_m - p_s)} \cdot \frac{\alpha_D - \alpha_0}{1 - \alpha_0}",
            r"\alpha_0 = 1 - \frac{m_0}{V \rho_L}, \quad q_s = c_L r_T",
            r"q_D = \frac{G A}{V \rho_L^2 (1 - \alpha_D)^2} \frac{h_v}{\Delta v}, \quad G = \frac{F}{\sqrt{c_L T_s}} \frac{h_v}{\Delta v}",
        ],
    },
    "mechanical/U-8203": {
        "group": "reaction-safety",
        "slug": "u-8203-gassy-reaction-vent",
        "featured_case": "U-8203-V1",
        "guidance": (
            "Use this if the test shows a permanent gas after cooling down: such a runaway does not stop by boiling."
        ),
        "formulas_latex": [
            r"V_g = m_0 v_g \frac{p_r}{p_m} \frac{T_m}{T_r}, \quad V_v = \frac{m_0 q}{h_v} \frac{R T_m}{M_v p_m}",
            r"w = (V_g + V_v) \frac{m_0}{V}, \quad A = \frac{w}{G}, \quad \alpha_0 = 1 - \frac{m_0}{V \rho_L}",
            r"G = F \sqrt{\frac{2 p_m m_0}{V}} \, \max_{\eta \ge p_b/p_m} \frac{\sqrt{\alpha_0 \ln \frac{1}{\eta} + (1 - \alpha_0)(1 - \eta)}}{\alpha_0 \left( \frac{1}{\eta} - 1 \right) + 1}",
        ],
    },
    "mechanical/U-8205": {
        "group": "reaction-safety",
        "slug": "u-8205-heated-vessel-vent-area",
        "featured_case": "U-8205-V1",
        "guidance": (
            "Use this for heat from a jacket, a coil or a fire. For the heat of a reaction use the "
            "methods of Leung or Fauske."
        ),
        "formulas_latex": [
            r"w_0 = \frac{Q m_0}{V (h_v / \Delta v)}",
            r"c_L (T_m - T_s) = \frac{Q}{w_1} \left( \ln \frac{w_0}{w_1} - 1 \right) + \frac{V}{m_0} \frac{h_v}{\Delta v}",
            r"w_2 = \frac{Q \ln \frac{1 - \alpha_0}{1 - \alpha_D}}{\frac{h_v}{\Delta v} \frac{\alpha_D - \alpha_0}{\rho_L (1 - \alpha_0)(1 - \alpha_D)} + c_L (T_m - T_s)}",
            r"A = \frac{w}{G}, \quad G = \frac{F}{\sqrt{c_L T_s}} \frac{h_v}{\Delta v}",
        ],
    },
    "mechanical/U-9211": {
        "group": "treatment-reactors",
        "slug": "u-9211-regenerative-thermal-oxidizer",
        "featured_case": "U-9211-V1",
        "guidance": (
            "Use this to see from which solvent concentration on the unit runs without fuel, and how much "
            "ceramic the switch time needs."
        ),
        "formulas_latex": [
            r"Q_R = q_N c_N \eta_R (t_K - t_1), \quad t_P = t_1 + \eta_R (t_K - t_1)",
            r"Q_F - Q_S = q_N c_N (1 - \eta_R)(t_K - t_1) + Q_w - Q_V, \quad Q_V = q_N c_V h_V",
            r"c_A = \frac{c_N (1 - \eta_R)(t_K - t_1) + Q_w / q_N}{h_V}, \quad t_2 = t_K - \eta_R (t_K - t_1)",
            r"m_C = \frac{Q_R \theta_s}{c_C \, \Delta t_C}, \quad V_C = \frac{m_C}{\rho_C}",
        ],
    },
    "mechanical/U-1206": {
        "group": "reaction-stoichiometry",
        "slug": "u-1206-simultaneous-gas-equilibrium",
        "guidance": (
            "Use this when more than one reaction runs, such as in reformers, gasifiers and burners. List "
            "every gas that may form, also with no feed. For one reaction mechanical/U-1203 is enough. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/U-1208": {
        "group": "reaction-stoichiometry",
        "slug": "u-1208-steam-methane-reforming-equilibrium",
        "guidance": (
            "Use this for the outlet of primary reformers and pre-reformers. Raise the steam ratio or the "
            "temperature to lower the methane slip. For other gas mixtures use mechanical/U-1206. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/U-2106": {
        "group": "reaction-kinetics",
        "slug": "u-2106-nonlinear-kinetic-fit",
        "guidance": (
            "Use this when tests at several temperatures and concentrations are at hand. It fits all of them "
            "at once, which uses the data better than a line for each temperature. A single run can be read "
            "with mechanical/U-2102. It is part of the hosted service."
        ),
    },
    "mechanical/U-3208": {
        "group": "ideal-reactors",
        "slug": "u-3208-membrane-reactor-conversion",
        "guidance": (
            "Use this for dehydrogenations and other reactions that stop at an equilibrium. Compare the "
            "conversion with that without the membrane; the gain is small if the membrane is much slower or "
            "much faster than the reaction. It is part of the hosted service."
        ),
    },
    "mechanical/U-3306": {
        "group": "ideal-reactors",
        "slug": "u-3306-reaction-network-concentrations",
        "guidance": (
            "Use this when several reactions run side by side or after one another. Number the species and "
            "the reactions, then write one row for every species of every reaction. For two simple cases "
            "mechanical/U-3007 and mechanical/U-3304 give closed solutions. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/U-4107": {
        "group": "residence-time",
        "slug": "u-4107-maximum-mixedness-conversion",
        "guidance": (
            "Use this next to mechanical/U-4106 to see how much the mixing on the small scale matters. If "
            "both bounds lie close together, a finer model is not worth the effort. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/U-4109": {
        "group": "residence-time",
        "slug": "u-4109-two-tanks-with-interchange",
        "guidance": (
            "Use this for a tank with a zone that the stirrer hardly reaches, such as above a baffle or in a "
            "viscous mixture. For a zone that never exchanges and a bypass use mechanical/U-4108. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/U-5007": {
        "group": "reactor-heat",
        "slug": "u-5007-cooled-batch-temperature-profile",
        "guidance": (
            "Use this to see whether a jacket holds an exothermic batch. If the peak is too high, start "
            "colder, use a larger area or feed one reactant slowly (mechanical/U-5008). It is part of the "
            "hosted service."
        ),
    },
    "mechanical/U-5008": {
        "group": "reactor-heat",
        "slug": "u-5008-cooled-semibatch-temperature",
        "guidance": (
            "Use this for a reaction that is controlled by the feed. If the MTSR is too high, feed more "
            "slowly or react hotter so that less B builds up. mechanical/U-3005 covers a constant "
            "temperature. It is part of the hosted service."
        ),
    },
    "mechanical/U-5102": {
        "group": "reactor-heat",
        "slug": "u-5102-cooled-tubular-reactor",
        "guidance": (
            "Use this for liquids, and for gases with little change of volume, in jacketed tubes. For "
            "catalyst in tubes use mechanical/U-5108; without cooling use mechanical/U-5101. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/U-5104": {
        "group": "reactor-heat",
        "slug": "u-5104-optimal-bed-inlet-temperatures",
        "guidance": (
            "Use this to share out the catalyst of a converter with cooling between the beds. "
            "mechanical/U-5103 gives the number of beds near equilibrium, mechanical/U-5106 the best "
            "temperature at one conversion. It is part of the hosted service."
        ),
    },
    "mechanical/U-5107": {
        "group": "reactor-heat",
        "slug": "u-5107-autothermal-reactor-heat-exchanger",
        "guidance": (
            "Use this to size the exchanger of a reactor that keeps itself hot and to find the preheat "
            "needed at the start. More transfer units lower the blow-out temperature but also make the hot "
            "state hotter. It is part of the hosted service."
        ),
    },
    "mechanical/U-5108": {
        "group": "reactor-heat",
        "slug": "u-5108-multitubular-reactor-hot-spot",
        "guidance": (
            "Use this for partial oxidations and hydrogenations in tubes with a salt bath or boiling water. "
            "If the hot spot is too high, lower the bath temperature, dilute the first metres of catalyst "
            "(mechanical/U-5112) or use thinner tubes. It is part of the hosted service."
        ),
    },
    "mechanical/U-5110": {
        "group": "reactor-heat",
        "slug": "u-5110-fixed-bed-parametric-sensitivity",
        "guidance": (
            "Use this after mechanical/U-5108 to see how close a tube is to runaway. A wider margin comes "
            "from thinner tubes, a leaner feed or diluted catalyst in the first metres. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/U-5111": {
        "group": "reactor-heat",
        "slug": "u-5111-radial-profile-packed-bed",
        "guidance": (
            "Use this after mechanical/U-5108 when the Biot number of the bed is above 1 or the tube is "
            "close to runaway. The axis is what the catalyst feels: compare it with the limit of the "
            "catalyst. It is part of the hosted service."
        ),
    },
    "mechanical/U-6006": {
        "group": "catalyst-particles",
        "slug": "u-6006-non-isothermal-effectiveness-factor",
        "guidance": (
            "Use this when the greatest rise of temperature in the pellet times the activation energy "
            "matters: β·γ above about 0.3 for a result that differs from mechanical/U-6003 by more than a "
            "little. It is part of the hosted service."
        ),
    },
    "mechanical/U-6104": {
        "group": "catalyst-particles",
        "slug": "u-6104-radial-flow-bed-distribution",
        "guidance": (
            "Use this to size the channels of a radial flow converter. Raise the pressure loss of the pipe "
            "wall or widen the channels until the unevenness is small. The u arrangement is often more even "
            "than z. It is part of the hosted service."
        ),
    },
    "mechanical/U-6204": {
        "group": "multiphase-reactors",
        "slug": "u-6204-fluidized-bed-reactor-size",
        "guidance": (
            "Use this to size a bubbling bed or to check a given charge. It chains mechanical/U-6201 and "
            "mechanical/U-6205 and finds the bed height. Vary the bubble size with the wake share and the "
            "distributor. It is part of the hosted service."
        ),
    },
    "mechanical/U-7011": {
        "group": "multiphase-reactors",
        "slug": "u-7011-bubble-column-reactor-volume",
        "guidance": (
            "Use this for oxidations, hydrogenations and carbonations in a bubble column. A transfer share "
            "near 1 means that more interface helps, near 0 that more liquid or a hotter reactor helps. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/U-8008": {
        "group": "reaction-safety",
        "slug": "u-8008-semibatch-target-temperature",
        "guidance": (
            "Use this to choose the coolant temperature and the dosing time. Too cold a coolant is the "
            "dangerous side: the reactant collects and reacts later all at once. Raise the temperature or "
            "slow down the dosing until the overshoot is negative. It is part of the hosted service."
        ),
    },
    "mechanical/U-8207": {
        "group": "reaction-safety",
        "slug": "u-8207-dynamic-runaway-venting",
        "guidance": (
            "Use this to check a vent sized with mechanical/U-8201 or mechanical/U-8202, which take mean "
            "values, and to see how fast the vessel empties. Compare mixture and vapour to learn how much "
            "foaming matters. It is part of the hosted service."
        ),
    },
    "mechanical/U-9010": {
        "group": "polymer-reactors",
        "slug": "u-9010-chain-length-distribution",
        "guidance": (
            "Use this to see what the change from a batch to a continuous tank does to the polymer. Step "
            "growth and living polymers become much broader in a tank; radical polymers become narrower, as "
            "the monomer concentration is constant there. It is part of the hosted service."
        ),
    },
    "mechanical/U-9303": {
        "group": "treatment-reactors",
        "slug": "u-9303-ct-value-tables",
        "guidance": (
            "Use this for the disinfection credit of one basin with the tables of the authority. "
            "mechanical/U-9301 gives the effective contact time and the regression for free chlorine. It is "
            "part of the hosted service."
        ),
    },
}
