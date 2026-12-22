"""Catalog presentation of the load calculations (IDs L-1xxx to L-9xxx).

Kept apart from presentation.py, which merges it in, so that the load batches do not collide with
edits to the other domains.
"""

LOAD_GROUPS = {
    "load-basis": {
        "name": "Design basis, dead and live loads",
        "name_zh": "荷载基础、恒载与活载",
        "description": "Return periods and probabilities of exceedance, conversion of wind and snow values "
        "between return periods, and the dead and live loads that every structure starts from.",
    },
    "wind-asce": {
        "name": "Wind loads to ASCE 7",
        "name_zh": "风荷载（ASCE 7）",
        "description": "Exposure coefficients, velocity pressure and the factors of the ASCE 7 wind "
        "provisions, with the differences between the 7-16 and 7-22 editions made explicit.",
    },
    "wind-eurocode": {
        "name": "Wind actions to EN 1991-1-4",
        "name_zh": "风荷载（欧标 EN 1991-1-4）",
        "description": "Wind velocity profile, turbulence and peak velocity pressure of Eurocode 1 by "
        "terrain category, with the recommended values of the code as defaults.",
    },
    "wind-gb": {
        "name": "Wind loads to GB 50009",
        "name_zh": "风荷载（国标 GB 50009）",
        "description": "Height variation factor and characteristic wind load of the Chinese load code "
        "GB 50009 from the basic wind pressure and the ground roughness category.",
    },
}

LOAD_SYMBOLS = {
    "P_n": r"P_n",
    "c_prob": r"c_{prob}",
    "x_10": r"x_{10}",
    "x_100": r"x_{100}",
    "K_zt": r"K_{zt}",
    "μ_z": r"\mu_z",
    "μ_s": r"\mu_s",
    "β_z": r"\beta_z",
    "ζ_1": r"\zeta_1",
    "φ_1(z)": r"\varphi_1(z)",
    "B(H)/B(0)": r"B(H)/B(0)",
    "β_gz,50009": r"\beta_{gz,50009}",
}

LOADS = {
    "mechanical/L-1003": {
        "group": "load-basis",
        "slug": "l-1003-gb-importance-life-factors",
        "featured_case": "L-1003-V3",
        "guidance": (
            "Use this at the start of a design to Chinese codes for the two factors that depend on how "
            "important the structure is and how long it must last: γ0 multiplies the design load effect, γL "
            "multiplies the floor and roof live load. Choose the safety class and give the design working "
            "life; lives between 5, 50 and 100 years are interpolated. Wind and snow are not adjusted with "
            "γL: use the returned return period with mechanical/L-1006. The values are the least the code "
            "allows; a client may ask for more."
        ),
        "formulas_latex": [
            r"\gamma_0 = 1.1,\ 1.0,\ 0.9 \quad \text{(safety class I, II, III; persistent, transient)}",
            r"\gamma_0 = 1.0 \quad \text{(accidental, seismic)}",
            r"\gamma_L = 0.9,\ 1.0,\ 1.1 \quad (T_L = 5,\ 50,\ 100\ \text{years, linear between})",
        ],
    },
    "mechanical/L-1005": {
        "group": "load-basis",
        "slug": "l-1005-return-period-exceedance-probability",
        "featured_case": "L-1005-V1",
        "guidance": (
            "Use this to move between the three ways a design event is described: its return period, its "
            "chance of being exceeded in one year, and its chance of being exceeded during the life of the "
            "structure. Give any one of them; add the design life to get the probability over that life, or "
            "to turn a statement such as 10 % in 50 years into a return period. It answers how likely the "
            "event is, not how large the load is: for the size of a wind or snow load at another return "
            "period use mechanical/L-1006."
        ),
        "formulas_latex": [
            r"p = \frac{1}{T}",
            r"P_n = 1 - (1 - p)^{n}",
            r"T = \frac{1}{1 - (1 - P_n)^{1/n}}",
        ],
    },
    "mechanical/L-1006": {
        "group": "load-basis",
        "slug": "l-1006-wind-snow-return-period",
        "featured_case": "L-1006-V1",
        "guidance": (
            "Use this when the design needs a wind or snow value for a return period other than 50 years: a "
            "100-year value for a sensitive structure, or a shorter period for a temporary one. With "
            "gb_50009 give the 10-year and 100-year pressures of the site from the city table of the code "
            "and the target return period. With en_1991_1_4 give the return period or the annual "
            "probability and it returns c_prob for the basic wind velocity; square it for pressures, which "
            "is also returned. The site values themselves are not looked up here."
        ),
        "formulas_latex": [
            r"x_R = x_{10} + (x_{100} - x_{10}) \left( \frac{\ln R}{\ln 10} - 1 \right)",
            r"c_{prob} = \left( \frac{1 - K \ln(-\ln(1 - p))}{1 - K \ln(-\ln 0.98)} \right)^{n}",
            r"p = \frac{1}{R}",
        ],
    },
    "mechanical/L-2006": {
        "group": "wind-asce",
        "slug": "l-2006-asce-exposure-coefficient-kz",
        "featured_case": "L-2006-V6",
        "guidance": (
            "Use this to get K_z at a height, or K_h at the mean roof height, for an ASCE 7 wind "
            "calculation. Choose the edition the project is designed to, the exposure category of the site "
            "and the height. The two editions give nearly the same value near the ground; at height "
            "ASCE 7-22 is lower in Exposure B and C. Below 15 ft the value at 15 ft applies. The result is "
            "the K_z input of the velocity pressure, mechanical/L-2007."
        ),
        "formulas_latex": [
            r"K_z = c \left( \frac{z}{z_g} \right)^{2/\alpha}, \quad 15\ \text{ft} \le z \le z_g",
            r"c = 2.41\ \text{(ASCE 7-22)}, \quad c = 2.01\ \text{(ASCE 7-16)}",
        ],
    },
    "mechanical/L-2007": {
        "group": "wind-asce",
        "slug": "l-2007-asce-velocity-pressure",
        "featured_case": "L-2007-V1",
        "guidance": (
            "Use this for the velocity pressure q_z or q_h that every ASCE 7 wind pressure starts from. Give "
            "the basic wind speed for the risk category, K_z from mechanical/L-2006 and the edition. For "
            "ASCE 7-16 also give K_d, which is inside the velocity pressure in that edition; in ASCE 7-22 "
            "K_d is applied later with the pressure coefficients. K_zt is 1.0 on level ground. Give the "
            "ground elevation to take credit for thinner air at altitude; left out, K_e is 1.0."
        ),
        "formulas_latex": [
            r"q_z = 0.00256\, K_z K_{zt} K_e V^2 \quad \text{(lb/ft}^2\text{, V in mi/h), ASCE 7-22}",
            r"q_z = 0.00256\, K_z K_{zt} K_d K_e V^2 \quad \text{(lb/ft}^2\text{, V in mi/h), ASCE 7-16}",
            r"q_z = 0.613\, K_z K_{zt} K_e V^2 \quad \text{(N/m}^2\text{, V in m/s), SI form}",
            r"K_e = e^{-0.0000362\, z_e}, \quad z_e\ \text{in ft}",
        ],
    },
    "mechanical/L-3001": {
        "group": "wind-eurocode",
        "slug": "l-3001-en-basic-wind-velocity",
        "featured_case": "L-3001-V2",
        "guidance": (
            "Use this to turn the fundamental basic wind velocity read from the National Annex map into the "
            "basic wind velocity v_b of EN 1991-1-4. The directional and season factors default to the "
            "recommended 1.0; give national values when the Annex has them. For a return period other than "
            "50 years give it, or the annual probability, and the probability factor is applied. The result "
            "goes into mechanical/L-3004 and mechanical/L-3005."
        ),
        "formulas_latex": [
            r"v_b = c_{dir}\, c_{season}\, v_{b,0}\, c_{prob}",
            r"c_{prob} = \left( \frac{1 - K \ln(-\ln(1 - p))}{1 - K \ln(-\ln 0.98)} \right)^{n}",
            r"q_b = \frac{\rho\, v_b^2}{2}",
        ],
    },
    "mechanical/L-3002": {
        "group": "wind-eurocode",
        "slug": "l-3002-en-roughness-factor",
        "featured_case": "L-3002-V2",
        "guidance": (
            "Use this for the roughness factor c_r(z) of a terrain category at a height, with the terrain "
            "factor, roughness length and minimum height of Table 4.1. Choose the category from the upwind "
            "ground cover: 0 for sea, II for open country, III for suburbs and forest, IV for towns. Below "
            "z_min the factor stays at its z_min value. For the wind velocity itself use mechanical/L-3004."
        ),
        "formulas_latex": [
            r"k_r = 0.19 \left( \frac{z_0}{0.05} \right)^{0.07}",
            r"c_r = k_r \ln\frac{z}{z_0}, \quad z \ge z_{min}",
        ],
    },
    "mechanical/L-3004": {
        "group": "wind-eurocode",
        "slug": "l-3004-en-mean-wind-turbulence",
        "featured_case": "L-3004-V1",
        "guidance": (
            "Use this when the mean wind velocity or the turbulence intensity at a height is wanted on its "
            "own: for the structural factor, for vortex shedding, or to check a wind profile. Give v_b, the "
            "terrain category and the height; on hills give the orography factor. For the peak velocity "
            "pressure that wind pressures are built on use mechanical/L-3005."
        ),
        "formulas_latex": [
            r"v_m = c_r(z)\, c_o\, v_b",
            r"I_v = \frac{k_I}{c_o \ln(z/z_0)}, \quad z \ge z_{min}",
            r"\sigma_v = I_v\, v_m",
        ],
    },
    "mechanical/L-3005": {
        "group": "wind-eurocode",
        "slug": "l-3005-en-peak-velocity-pressure",
        "featured_case": "L-3005-V1",
        "guidance": (
            "Use this for the peak velocity pressure q_p(z) that Eurocode wind pressures and forces are "
            "built on. Give the basic wind velocity v_b of the site, the terrain category and the reference "
            "height. It follows the recommended procedure and values of EN 1991-1-4; where the National "
            "Annex gives its own profile, map of q_p or values of k_I and ρ, use those instead or override "
            "the defaults. Below z_min of the category the value at z_min applies. On hills and "
            "escarpments give the orography factor."
        ),
        "formulas_latex": [
            r"k_r = 0.19 \left( \frac{z_0}{0.05} \right)^{0.07}",
            r"c_r = k_r \ln\frac{z}{z_0}, \quad z \ge z_{min}",
            r"v_m = c_r\, c_o\, v_b",
            r"I_v = \frac{k_I}{c_o \ln(z/z_0)}",
            r"q_p = (1 + 7 I_v)\, \frac{\rho\, v_m^2}{2}",
            r"c_e = \frac{q_p}{q_b}, \quad q_b = \frac{\rho\, v_b^2}{2}",
        ],
    },
    "mechanical/L-4001": {
        "group": "wind-gb",
        "slug": "l-4001-gb-basic-wind-pressure",
        "featured_case": "L-4001-V2",
        "guidance": (
            "Use this to get the basic wind pressure w_0 from a basic wind speed, for example from a wind "
            "study or a site not in the city table. Give the 50-year, 10-minute wind speed at 10 m; the air "
            "density defaults to sea level, so give the site altitude on high ground, or temperature and "
            "pressure, or the density itself. The design value is raised to 0.3 kN/m² when lower. The city "
            "table of basic wind pressures is not included."
        ),
        "formulas_latex": [
            r"w_0 = \frac{\rho\, v_0^2}{2}",
            r"\rho = \frac{0.001276}{1 + 0.00366\, t} \cdot \frac{p - 0.378\, p_{vap}}{100000} \quad (\text{t/m}^3)",
            r"\rho = 0.00125\, e^{-0.0001 z} \quad (\text{t/m}^3)",
            r"w_{0,d} = \max(w_0,\ 0.3\ \text{kN/m}^2)",
        ],
    },
    "mechanical/L-4003": {
        "group": "wind-gb",
        "slug": "l-4003-gb-wind-height-factor",
        "featured_case": "L-4003-V1",
        "guidance": (
            "Use this for the height variation factor μ_z of a wind load to GB 50009. Choose the ground "
            "roughness category A to D of the site and give the height above ground. Near the ground the "
            "factor is constant up to the cut-off height of the category, and above the gradient height "
            "it stays at 2.91. The result is computed from the profile, so it can differ from the rounded "
            "table value in the second decimal. Hills and offshore islands need the terrain correction of "
            "clause 8.2.2 on top."
        ),
        "formulas_latex": [
            r"\mu_z = 1.284 \left( \frac{z}{10} \right)^{0.24} \text{(A)}, \quad 1.000 \left( \frac{z}{10} \right)^{0.30} \text{(B)}",
            r"\mu_z = 0.544 \left( \frac{z}{10} \right)^{0.44} \text{(C)}, \quad 0.262 \left( \frac{z}{10} \right)^{0.60} \text{(D)}",
            r"z \ge 5,\ 10,\ 15,\ 30\ \text{m}; \quad z \le 300,\ 350,\ 450,\ 550\ \text{m (A, B, C, D)}",
        ],
    },
    "mechanical/L-4005": {
        "group": "wind-gb",
        "slug": "l-4005-gb-main-wind-load",
        "featured_case": "L-4005-V1",
        "guidance": (
            "Use this for the characteristic wind load per unit area on the main structure to GB 50009. "
            "Give the basic wind pressure of the site and the shape coefficient of the surface, and either "
            "μ_z or the roughness category and height. β_z is 1.0 unless along-wind vibration has to be "
            "considered, which GB 50009 asks for in tall or flexible structures; then give the β_z of the "
            "height considered. A negative shape coefficient returns suction. For cladding use the gust "
            "factor expression instead."
        ),
        "formulas_latex": [
            r"w_k = \beta_z\, \mu_s\, \mu_z\, w_0",
        ],
    },
    "mechanical/L-4006": {
        "group": "wind-gb",
        "slug": "l-4006-gb-cladding-wind-load",
        "featured_case": "L-4006-V1",
        "guidance": (
            "Use this for the wind load on cladding, curtain walls, windows and their fixings to GB 50009. "
            "Give the basic wind pressure, the local shape coefficient of the zone combined with the "
            "internal pressure, and either the roughness category and height or μ_z and β_gz. A computed "
            "β_gz is raised to the GB 55001 minimum where needed; a given one below it is flagged. Negative "
            "coefficients return suction. For the main structure use mechanical/L-4005."
        ),
        "formulas_latex": [
            r"w_k = \beta_{gz}\, \mu_{s1}\, \mu_z\, w_0",
            r"\beta_{gz} \ge 1 + \frac{0.7}{\sqrt{\mu_z}}",
        ],
    },
    "mechanical/L-4201": {
        "group": "wind-gb",
        "slug": "l-4201-gb-along-wind-factor",
        "featured_case": "L-4201-V1",
        "guidance": (
            "Use this for the along-wind vibration factor β_z of a tall building or tower to GB 50009, which "
            "the code asks for above 30 m with a height-to-width ratio over 1.5 or a period over 0.25 s. "
            "Give the roughness category, building or tower, the total height, the level considered, the "
            "windward width, the first natural frequency, the damping ratio, w_0 and the first mode shape "
            "value at that level. For a tower that tapers give the width ratios. The result is the β_z of "
            "mechanical/L-4005."
        ),
        "formulas_latex": [
            r"\beta_z = 1 + 2 g I_{10} B_z \sqrt{1 + R^2}",
            r"R = \sqrt{\frac{\pi}{6 \zeta_1} \cdot \frac{x_1^2}{(1 + x_1^2)^{4/3}}}, \quad x_1 = \frac{30 f_1}{\sqrt{k_w w_0}}",
            r"B_z = k H^{a_1} \rho_x \rho_z \frac{\varphi_1(z)}{\mu_z}",
            r"\rho_z = \frac{10 \sqrt{H + 60 e^{-H/60} - 60}}{H}",
            r"\rho_x = \frac{10 \sqrt{B + 50 e^{-B/50} - 50}}{B}",
        ],
    },
    "mechanical/L-4203": {
        "group": "wind-gb",
        "slug": "l-4203-gb-gust-factor",
        "featured_case": "L-4203-V4",
        "guidance": (
            "Use this for the gust factor β_gz of cladding to GB 50009 at a height, for roughness A to D. "
            "It also gives the least value 1 + 0.7/√μ_z that GB 55001 sets for cladding, which governs at "
            "great height in open country, and returns the larger as the design value. The result goes "
            "into the cladding wind load of mechanical/L-4006."
        ),
        "formulas_latex": [
            r"\beta_{gz} = 1 + 2 g I_{10} \left( \frac{z}{10} \right)^{-\alpha}, \quad g = 2.5",
            r"I_{10} = 0.12,\ 0.14,\ 0.23,\ 0.39; \quad \alpha = 0.12,\ 0.15,\ 0.22,\ 0.30 \quad \text{(A, B, C, D)}",
            r"\beta_{gz,min} = 1 + \frac{0.7}{\sqrt{\mu_z}}",
        ],
    },
}
