"""Catalog presentation of the process vessel sizing calculations (IDs S-1xxx to S-7xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

PROCESS_GROUPS = {
    "separation-basics": {
        "name": "Settling and gas velocity",
        "name_zh": "沉降与允许气速",
        "description": (
            "How fast droplets and particles fall, the gas velocity that carries them along, and the "
            "Souders-Brown K value."
        ),
    },
    "gas-liquid-separators": {
        "name": "Gas-liquid separators",
        "name_zh": "气液分离器",
        "description": (
            "Diameter of vertical separators, settling and levels in horizontal ones, residence time of "
            "the liquid and size of the nozzles."
        ),
    },
    "liquid-liquid-separators": {
        "name": "Liquid-liquid separators",
        "name_zh": "液液分离器",
        "description": (
            "Settling of droplets in another liquid, size of horizontal decanters, and the overflow leg "
            "that holds the interface."
        ),
    },
    "mixing-agitators": {
        "name": "Mixing and agitators",
        "name_zh": "搅拌与混合",
        "description": (
            "Power, torque and pumping rate of impellers, the speed that suspends solids, and the "
            "scale-up of stirred tanks."
        ),
    },
    "cyclones": {
        "name": "Cyclones",
        "name_zh": "旋风分离器",
        "description": ("Cut size, collection efficiency and pressure loss of gas cyclones."),
    },
    "particle-beds": {
        "name": "Fixed and fluidized beds",
        "name_zh": "固定床与流化床",
        "description": (
            "Pressure loss of packed beds and the velocities at which a bed of particles starts to float "
            "and is blown out."
        ),
    },
    "surge-expansion-vessels": {
        "name": "Surge and expansion vessels",
        "name_zh": "缓冲与膨胀容器",
        "description": (
            "Volume of surge drums from a schedule of flows and of closed expansion tanks in hot water systems."
        ),
    },
    "tray-columns": {
        "name": "Tray columns",
        "name_zh": "板式塔",
        "description": (
            "Diameter from flooding, pressure loss, downcomers and weeping of sieve trays, tray "
            "efficiency and the height of the column."
        ),
    },
    "packed-columns": {
        "name": "Packed columns",
        "name_zh": "填料塔",
        "description": (
            "Pressure loss and flooding of packed columns and scrubbers, their diameter, and the liquid "
            "needed to wet the packing."
        ),
    },
    "distillation-absorption": {
        "name": "Distillation and absorption stages",
        "name_zh": "精馏与吸收级数",
        "description": (
            "Ideal stages, minimum reflux and feed stage of distillation columns; stages and packed "
            "height of absorbers and strippers."
        ),
    },
    "settling-filtration": {
        "name": "Settling, centrifuges and filters",
        "name_zh": "沉降、离心与过滤",
        "description": (
            "Settling basins and plate settlers, the sigma value of centrifuges, and cake filtration at "
            "constant pressure."
        ),
    },
}

PROCESS_SYMBOLS = {
    "Ar": r"Ar",
    "Re_b": r"Re_b",
    "Re_mf": r"Re_{mf}",
    "N_js": r"N_{js}",
    "r_PV": r"r_{PV}",
    "r_Re": r"r_{Re}",
    "Q_in": r"Q_{in}",
    "Q_out": r"Q_{out}",
    "d_50": r"d_{50}",
    "Σ": r"\Sigma",
    "Σ_n": r"\Sigma_{n}",
}

PROCESS = {
    "mechanical/S-1001": {
        "group": "separation-basics",
        "slug": "s-1001-terminal-velocity",
        "featured_case": "S-1001-V1",
        "guidance": (
            "Use this for any question of whether droplets, dust or grains fall out: compare the velocity "
            "with that of the gas or liquid. Stokes' law alone overrates the velocity of droplets above "
            "about 50 µm in gas. For droplets of one liquid in another see mechanical/S-3001."
        ),
        "formulas_latex": [
            r"w = \sqrt{\frac{4\, g\, d\, |\rho_p - \rho|}{3\, C_D\, \rho}}",
            r"Re = \frac{\rho\, w\, d}{\mu}",
            r"C_D = \frac{24}{Re} \left( 1 + 0.152\, Re^{0.677} \right) + \frac{0.417}{1 + 5070\, Re^{-0.94}}",
            r"w_S = \frac{g\, d^2\, |\rho_p - \rho|}{18\, \mu}, \quad x_S = \frac{w}{w_S}",
        ],
    },
    "mechanical/S-1003": {
        "group": "separation-basics",
        "slug": "s-1003-souders-brown-velocity",
        "featured_case": "S-1003-V1",
        "guidance": (
            "Use this for the gas velocity in knock-out drums, separators and columns with a mesh pad or "
            "vane pack. Take the K value from the maker when you have it; the pressure curve is for a "
            "mesh pad. The vessel diameter follows in mechanical/S-2001."
        ),
        "formulas_latex": [
            r"v_{max} = x_d\, K_u \sqrt{\frac{\rho_l - \rho_g}{\rho_g}}",
            r"K_u = K \ \text{or from the absolute pressure} \ P \ \text{in psi}",
            r"K_u = 0.3048\, (0.1821 + 0.0029\, P + 0.0460 \ln P) \quad (P < 15)",
            r"K_u = 0.3048 \cdot 0.35 \quad (15 \le P \le 40)",
            r"K_u = 0.3048\, (0.430 - 0.023 \ln P) \quad (P > 40)",
            r"\text{horizontal vessel:} \ 1.25\, K_u",
            r"G_g = \rho_g\, v_{max}, \quad J = \rho_g\, v_{max}^2",
        ],
    },
    "mechanical/S-1005": {
        "group": "separation-basics",
        "slug": "s-1005-smallest-settling-droplet",
        "featured_case": "S-1005-V1",
        "guidance": (
            "Use this to see what a K value or a gas velocity means in droplet size, for example for a "
            "drum without a mesh pad. The other way round, from droplet to velocity, is "
            "mechanical/S-1001."
        ),
        "formulas_latex": [
            r"\frac{C_D(Re)}{Re} = \frac{4\, g\, \mu_g (\rho_l - \rho_g)}{3\, \rho_g^2\, v_g^3}",
            r"d_c = \frac{Re\, \mu_g}{\rho_g\, v_g}",
            r"C_D = \frac{24}{Re} \left( 1 + 0.152\, Re^{0.677} \right) + \frac{0.417}{1 + 5070\, Re^{-0.94}}",
            r"K = v_g \sqrt{\frac{\rho_g}{\rho_l - \rho_g}}",
            r"d_S = \sqrt{\frac{18\, \mu_g\, v_g}{g (\rho_l - \rho_g)}}",
        ],
    },
    "mechanical/S-1007": {
        "group": "separation-basics",
        "slug": "s-1007-hindered-settling",
        "featured_case": "S-1007-V1",
        "guidance": (
            "Use this for slurries, sand washing and thickeners, where the grains hinder each other. "
            "Above a few per cent of solids by volume the single grain velocity of mechanical/S-1001 is "
            "too fast. The largest flux shows the load a thickener of clean grains can take."
        ),
        "formulas_latex": [
            r"w_h = w\, (1 - C)^n, \quad x_w = \frac{w_h}{w}",
            r"w = \sqrt{\frac{4\, g\, d (\rho_p - \rho)}{3\, C_D\, \rho}}, \quad Re = \frac{\rho\, w\, d}{\mu}",
            r"n = \begin{cases} 4.65 + 19.5\, d/D & Re < 0.2 \\ (4.35 + 17.5\, d/D)\, Re^{-0.03} & Re < 1 \\ (4.45 + 18\, d/D)\, Re^{-0.1} & Re < 200 \end{cases}",
            r"n = 4.45\, Re^{-0.1} \ (Re < 500), \quad n = 2.39 \ (Re \ge 500)",
            r"G_s = w_h\, C\, \rho_p, \quad G_{max} = G_s\left( C = \tfrac{1}{n + 1} \right)",
            r"\rho_m = C\, \rho_p + (1 - C)\, \rho",
        ],
    },
    "mechanical/S-1103": {
        "group": "gas-liquid-separators",
        "slug": "s-1103-residence-time-vessel",
        "featured_case": "S-1103-V1",
        "guidance": (
            "Use this for the first size of a drum whose size is set by the liquid: reflux drums, feed "
            "drums, separators with much liquid. Then check the gas side with mechanical/S-2001 or "
            "mechanical/S-2101 and take the larger vessel."
        ),
        "formulas_latex": [
            r"V_l = Q_l\, t, \quad V_s = \frac{V_l}{f}",
            r"D = \left( \frac{4\, V_s}{\pi\, \lambda} \right)^{1/3} \ \text{or} \ D = D_g",
            r"L = \frac{4\, V_s}{\pi D^2}, \quad x_L = \frac{L}{D}",
            r"h_1 = \frac{4\, Q_l \cdot 1\ \mathrm{min}}{\pi D^2}",
        ],
    },
    "mechanical/S-1201": {
        "group": "gas-liquid-separators",
        "slug": "s-1201-nozzle-momentum-limit",
        "featured_case": "S-1201-V1",
        "guidance": (
            "Use this for the inlet, gas outlet and liquid outlet of separators and drums. A smaller "
            "momentum at the inlet keeps large droplets whole, which makes the separation behind it "
            "easier. Pressure loss in the pipe itself is a separate check."
        ),
        "formulas_latex": [
            r"\rho_m = \frac{\rho_g Q_g + \rho_l Q_l}{Q_g + Q_l}",
            r"v_{max} = \min\left( \sqrt{\frac{J_{max}}{\rho_m}},\, v_{\mathrm{lim}} \right)",
            r"d_{min} = \sqrt{\frac{4 (Q_g + Q_l)}{\pi\, v_{max}}}",
            r"v = \frac{4 (Q_g + Q_l)}{\pi\, d_n^2}, \quad J = \rho_m\, v^2, \quad x_v = \frac{v}{v_{max}}",
        ],
    },
    "mechanical/S-2001": {
        "group": "gas-liquid-separators",
        "slug": "s-2001-vertical-separator-diameter",
        "featured_case": "S-2001-V1",
        "guidance": (
            "Use this for upright knock-out drums, flash drums and scrubbers. Round the diameter up to a "
            "standard head size and check it again. The K value for a mesh pad comes from "
            "mechanical/S-1003."
        ),
        "formulas_latex": [
            r"v_{max} = x_d\, K \sqrt{\frac{\rho_l - \rho_g}{\rho_g}}",
            r"A_{min} = \frac{Q_g}{x_A\, v_{max}}, \quad D_{min} = \sqrt{\frac{4\, A_{min}}{\pi}}",
            r"v = \frac{4\, Q_g}{\pi\, x_A D^2}, \quad K_a = v \sqrt{\frac{\rho_g}{\rho_l - \rho_g}}",
            r"x_v = \frac{v}{v_{max}}, \quad Q_{max} = \frac{\pi}{4}\, x_A D^2\, v_{max}",
        ],
    },
    "mechanical/S-2101": {
        "group": "gas-liquid-separators",
        "slug": "s-2101-horizontal-droplet-settling",
        "featured_case": "S-2101-V1",
        "guidance": (
            "Use this for horizontal knock-out drums and separators without internals. If the droplets do "
            "not settle, a larger diameter helps more than a longer vessel once the liquid level is high. "
            "The liquid side is in mechanical/S-2102."
        ),
        "formulas_latex": [
            r"A_g = \frac{\pi D^2}{4} - A_{seg}(D, h_l), \quad v_g = \frac{Q_g}{A_g}",
            r"w = \sqrt{\frac{4\, g\, d (\rho_l - \rho_g)}{3\, C_D\, \rho_g}}",
            r"t_d = \frac{D - h_l}{w}, \quad t_g = \frac{L_s}{v_g}",
            r"S_t = \frac{t_g}{t_d}, \quad L_n = v_g\, t_d, \quad Q_{max} = S_t\, Q_g",
            r"d_c: \ w(d_c) = \frac{D - h_l}{t_g}",
        ],
    },
    "mechanical/S-2102": {
        "group": "gas-liquid-separators",
        "slug": "s-2102-horizontal-vessel-split",
        "featured_case": "S-2102-V1",
        "guidance": (
            "Use this to turn a residence time into a liquid level, or to see what is left for the gas at "
            "the high level. The share of the area is not the share of the height, except at half full."
        ),
        "formulas_latex": [
            r"A_l = R^2 \arccos\frac{R - h}{R} - (R - h) \sqrt{2 R h - h^2}, \quad R = \frac{D}{2}",
            r"A_l = \frac{Q_l\, t_r}{L} \ \text{if the time is given}",
            r"x_h = \frac{h}{D}, \quad x_A = \frac{4\, A_l}{\pi D^2}",
            r"t_l = \frac{A_l L}{Q_l}, \quad v_l = \frac{Q_l}{A_l}, \quad V_l = A_l L",
            r"v_g = \frac{Q_g}{\pi D^2 / 4 - A_l}, \quad t_g = \frac{L}{v_g}",
            r"b = 2 \sqrt{h (D - h)}",
        ],
    },
    "mechanical/S-2202": {
        "group": "gas-liquid-separators",
        "slug": "s-2202-mesh-pad-demister",
        "featured_case": "S-2202-V1",
        "guidance": (
            "Use this for a first idea of the loss of a wet pad and of its effect on coarse droplets. "
            "Check first that the gas velocity is allowed at all with mechanical/S-1003. For fine mist "
            "rely on the grade efficiency of the maker."
        ),
        "formulas_latex": [
            r"G_w = 0.002357\, (1 - \varepsilon)^{0.375798}\, v_g^{0.81317}\, d_w^{-1.56114147}",
            r"\Delta p = G_w\, H",
            r"\eta = 0.858352\, d_w^{-0.28264} (1 - \varepsilon)^{0.099625}\, v_g^{0.106878}\, d^{0.383197} \le 1, \quad x_c = 1 - \eta",
            r"a = \frac{4 (1 - \varepsilon)}{d_w}",
        ],
    },
    "mechanical/S-3001": {
        "group": "liquid-liquid-separators",
        "slug": "s-3001-liquid-droplet-settling",
        "featured_case": "S-3001-V1",
        "guidance": (
            "Use this for oil droplets in water, water droplets in fuel and similar pairs. Count on the "
            "slower velocity of the rigid ball for sizing. The size of the vessel follows in "
            "mechanical/S-3002."
        ),
        "formulas_latex": [
            r"u_d = \frac{g\, d^2\, |\rho_d - \rho_c|}{18\, \mu_c}",
            r"Re = \frac{\rho_c\, u_d\, d}{\mu_c}",
            r"k_m = \frac{3 (\mu_c + \mu_d)}{2 \mu_c + 3 \mu_d}, \quad u_m = k_m\, u_d",
            r"t_1 = \frac{1\ \mathrm{m}}{u_d}",
        ],
    },
    "mechanical/S-3002": {
        "group": "liquid-liquid-separators",
        "slug": "s-3002-horizontal-decanter-size",
        "featured_case": "S-3002-V1",
        "guidance": (
            "Use this for the first size of a horizontal decanter or oil-water separator. Try both "
            "liquids as the continuous one if you do not know which forms the droplets, and take the "
            "larger vessel. The overflow that holds the interface is in mechanical/S-3004."
        ),
        "formulas_latex": [
            r"u_d = \frac{g\, d^2\, |\rho_d - \rho_c|}{18\, \mu_c}, \quad u = \min(u_d, u_{max})",
            r"A_i = \frac{Q_c}{u}",
            r"\frac{b}{D} = 2 \sqrt{x_h (1 - x_h)}",
            r"D = \sqrt{\frac{A_i}{\lambda\, b / D}} \ \text{or} \ D = D_g, \quad L = \frac{A_i}{b}, \quad x_L = \frac{L}{D}",
            r"t_b = \frac{x_b\, D}{u}",
            r"t_c = \frac{A_c L}{Q_c}, \quad t_d = \frac{A_d L}{Q_d}, \quad A_c + A_d = \frac{\pi D^2}{4}",
        ],
    },
    "mechanical/S-3004": {
        "group": "liquid-liquid-separators",
        "slug": "s-3004-interface-overflow-leg",
        "featured_case": "S-3004-V1",
        "guidance": (
            "Use this to set the height of the overflow leg of a decanter, or to find why the interface "
            "sits where it does. If one millimetre at the leg moves the interface by centimetres, use an "
            "adjustable leg or a level control."
        ),
        "formulas_latex": [
            r"H_o = H_i + (H_1 - H_i) \frac{\rho_1}{\rho_2} - h_f, \quad H_i = H_3",
            r"H_i = \frac{H_o + h_f - H_1\, \rho_1 / \rho_2}{1 - \rho_1 / \rho_2}, \quad H_o = H_2",
            r"h_1 = H_1 - H_i, \quad \Delta H = H_1 - H_o",
            r"k_i = \frac{1}{1 - \rho_1 / \rho_2}",
        ],
    },
    "mechanical/S-4001": {
        "group": "tray-columns",
        "slug": "s-4001-tray-column-diameter",
        "featured_case": "S-4001-V1",
        "guidance": (
            "Use this for the first size of a distillation or absorption column with trays. Leave out the "
            "diameter for a new column, or give it to see how close an existing one is to flooding. Then "
            "check pressure loss, downcomer and weeping with mechanical/S-4004, mechanical/S-4003 and "
            "mechanical/S-4005."
        ),
        "formulas_latex": [
            r"F_{LG} = \frac{Q_l}{Q_v} \sqrt{\frac{\rho_l}{\rho_v}}",
            r"u_f = C_{sb} \left( \frac{\sigma}{20} \right)^{0.2} \sqrt{\frac{\rho_l - \rho_v}{\rho_v}}",
            r"u_n = x_f\, u_f, \quad A_n = \frac{Q_v}{u_n}",
            r"D_{min} = \sqrt{\frac{4\, A_n}{\pi (1 - x_d)}}",
            r"x_n = \frac{4\, Q_v}{u_f (1 - x_d)\, \pi D^2}, \quad D = D_{min} \ \text{if not given}",
            r"H_t = 500 \ (D \le 1\,\mathrm{m}), \ 600 \ (D \le 3), \ 750 \ (D \le 4), \ 900\ \mathrm{mm}",
        ],
    },
    "mechanical/S-4003": {
        "group": "tray-columns",
        "slug": "s-4003-downcomer-backup",
        "featured_case": "S-4003-V1",
        "guidance": (
            "Use this after the pressure loss of the tray is known from mechanical/S-4004. If the backup "
            "is too high, widen the gap under the apron, lower the pressure loss of the tray or space the "
            "trays further apart."
        ),
        "formulas_latex": [
            r"A_{ap} = h_a\, l_w, \quad A_m = \min(A_{ap},\, A_d)",
            r"h_{dc} = 166 \left( \frac{Q_l}{A_m} \right)^2",
            r"h_{wc} = 750 \left( \frac{Q_l}{l_w} \right)^{2/3}",
            r"h_b = h_w + h_{wc} + h_t + h_{dc}",
            r"h_{lim} = \frac{H_t + h_w}{2}, \quad x_b = \frac{h_b}{h_{lim}}",
            r"t_r = \frac{A_d\, h_b}{Q_l}, \quad v_d = \frac{Q_l}{A_d}",
        ],
    },
    "mechanical/S-4004": {
        "group": "tray-columns",
        "slug": "s-4004-sieve-tray-pressure-drop",
        "featured_case": "S-4004-V1",
        "guidance": (
            "Use this for sieve trays in distillation and absorption columns. In vacuum columns the loss "
            "of all trays sets the pressure and temperature at the bottom. The total head goes into the "
            "downcomer check in mechanical/S-4003."
        ),
        "formulas_latex": [
            r"u_h = \frac{Q_v}{A_h}",
            r"h_d = \frac{1000}{2 g} \left( \frac{u_h}{C_0} \right)^2 \frac{\rho_v}{\rho_l}",
            r"h_{wc} = 750 \left( \frac{Q_l}{l_w} \right)^{2/3}",
            r"h_r = \frac{12500}{\rho_l}",
            r"h_t = h_d + h_{wc} + h_w + h_r",
            r"\Delta p_t = \frac{\rho_l\, g\, h_t}{1000}, \quad \Delta p = N\, \Delta p_t",
        ],
    },
    "mechanical/S-4005": {
        "group": "tray-columns",
        "slug": "s-4005-sieve-tray-weeping",
        "featured_case": "S-4005-V1",
        "guidance": (
            "Use this at the lowest load of the column, not at the design load. If the tray weeps, reduce "
            "the hole area or keep the vapour up with more reflux and boil-up. The constant is read for "
            "the liquid depth, which is weir height plus crest from mechanical/S-4004."
        ),
        "formulas_latex": [
            r"u_w = \frac{K_2 - 0.9\, (25.4 - d_h)}{\sqrt{\rho_v}}",
            r"u_h = \frac{Q_v}{A_h}, \quad x_w = \frac{u_h}{u_w}",
            r"Q_w = u_w\, A_h, \quad x_T = \frac{Q_w}{Q_v}",
            r"A_{h,max} = \frac{Q_v}{u_w}",
        ],
    },
    "mechanical/S-4010": {
        "group": "tray-columns",
        "slug": "s-4010-tray-efficiency",
        "featured_case": "S-4010-V1",
        "guidance": (
            "Use this to turn ideal stages into real trays when no test data exist. Take the ideal stages "
            "from mechanical/S-4011 or mechanical/S-4012 and take off one for the reboiler. The height "
            "follows in mechanical/S-4013."
        ),
        "formulas_latex": [
            r"x_\mu = \alpha\, \mu_l",
            r"E_o = 0.503\, x_\mu^{-0.226}",
            r"N_x = \frac{N_i}{E_o}, \quad N = \lceil N_x \rceil",
            r"N_1 = \left\lceil \frac{N_x}{1.2} \right\rceil, \quad N_2 = \left\lceil \frac{N_x}{0.8} \right\rceil",
        ],
    },
    "mechanical/S-4011": {
        "group": "distillation-absorption",
        "slug": "s-4011-shortcut-distillation",
        "featured_case": "S-4011-V1",
        "guidance": (
            "Use this for the first design of a column for several components and as a start for a "
            "simulator. Choose two neighbours in volatility as keys. For only two components "
            "mechanical/S-4012 steps off every stage."
        ),
        "formulas_latex": [
            r"N_{min} = \frac{1}{\ln \alpha_{LK}} \ln\left[ \frac{r_{LK}}{1 - r_{LK}} \cdot \frac{r_{HK}}{1 - r_{HK}} \right]",
            r"d_i = \frac{z_i\, k_i}{1 + k_i}, \quad k_i = \alpha_i^{N_{min}}\, \frac{1 - r_{HK}}{r_{HK}}, \quad x_D = \sum d_i",
            r"\sum \frac{\alpha_i\, z_i}{\alpha_i - \theta} = 1 - q, \quad 1 < \theta < \alpha_{LK}",
            r"R_{min} = \frac{1}{x_D} \sum \frac{\alpha_i\, d_i}{\alpha_i - \theta} - 1",
            r"R_u = R \ \text{or} \ f_R\, R_{min}, \quad X = \frac{R_u - R_{min}}{R_u + 1}",
            r"Y = 1 - \exp\left[ \frac{1 + 54.4 X}{11 + 117.2 X} \cdot \frac{X - 1}{\sqrt{X}} \right], \quad N = \frac{N_{min} + Y}{1 - Y}",
            r"\frac{N_R}{N - N_R} = \left[ \frac{1 - x_D}{x_D} \cdot \frac{z_{HK}}{z_{LK}} \left( \frac{x_{LK,B}}{x_{HK,D}} \right)^2 \right]^{0.206}",
        ],
    },
    "mechanical/S-4012": {
        "group": "distillation-absorption",
        "slug": "s-4012-mccabe-thiele-stages",
        "featured_case": "S-4012-V1",
        "guidance": (
            "Use this for two components with a nearly constant relative volatility, such as benzene and "
            "toluene. It gives the same stages as the McCabe-Thiele diagram drawn by hand. For more "
            "components see mechanical/S-4011."
        ),
        "formulas_latex": [
            r"y = \frac{\alpha\, x}{1 + (\alpha - 1)\, x}, \quad x = \frac{y}{\alpha - (\alpha - 1)\, y}",
            r"q\, x_p + (1 - q)\, y_p = x_F, \quad R_{min} = \frac{x_D - y_p}{y_p - x_p}",
            r"R_u = R \ \text{or} \ f_R\, R_{min}, \quad x_P = \frac{x_F - x_B}{x_D - x_B}",
            r"y_{n+1} = \frac{R_u\, x_n + x_D}{R_u + 1} \quad \text{(above the feed)}",
            r"y_{n+1} = \frac{(R_u\, x_P + q)\, x_n - (1 - x_P)\, x_B}{V_s}, \quad V_s = (R_u + 1)\, x_P - (1 - q)",
            r"y_1 = x_D, \ \text{steps until} \ x_N \le x_B; \ \text{feed on stage} \ n_F",
            r"N_x = N - 1 + \frac{x_{N-1} - x_B}{x_{N-1} - x_N}, \quad N_{min} = \frac{1}{\ln \alpha} \ln\frac{x_D (1 - x_B)}{x_B (1 - x_D)}",
            r"x_V = \frac{V_s}{1 - x_P}",
        ],
    },
    "mechanical/S-4013": {
        "group": "tray-columns",
        "slug": "s-4013-tray-column-height",
        "featured_case": "S-4013-V1",
        "guidance": (
            "Use this for the length of the shell in a first estimate of cost and of wind load. The sump "
            "holds the bottom product long enough for the pump and the level control; the process sets "
            "that time."
        ),
        "formulas_latex": [
            r"Z_N = (N - 1 - n_w)\, H_t + n_w\, H_w",
            r"V_s = Q_b\, t_b, \quad h_s = \frac{4\, V_s}{\pi D^2}",
            r"Z = Z_N + Z_t + Z_b + h_s",
            r"x_Z = \frac{Z}{D}",
        ],
    },
    "mechanical/S-4102": {
        "group": "packed-columns",
        "slug": "s-4102-packed-column-flooding",
        "featured_case": "S-4102-V1",
        "guidance": (
            "Use this when the three constants of the packing are known. It gives both the loss and the "
            "distance to flooding. When only the dry packing factor is known use mechanical/S-4103, and "
            "check in both cases that the packing is wet with mechanical/S-4106."
        ),
        "formulas_latex": [
            r"u_g = \frac{4\, Q_g}{\pi D^2}, \quad B = \frac{4\, Q_l}{\pi D^2}",
            r"d_p = \frac{6 (1 - \varepsilon)}{a}, \quad Re = \frac{u_g\, \rho_g\, d_p}{\mu_g}, \quad f_0 = \frac{C_1}{Re} + \frac{C_2}{\sqrt{Re}} + C_3",
            r"G_d = \frac{3}{4}\, f_0\, \frac{1 - \varepsilon}{\varepsilon^{4.65}}\, \frac{\rho_g\, u_g^2}{d_p}",
            r"h_0 = 0.555 \left( \frac{B^2 a}{g\, \varepsilon^{4.65}} \right)^{1/3}, \quad h_T = h_0 \left[ 1 + 20 \left( \frac{G_w}{\rho_l\, g} \right)^2 \right]",
            r"\begin{gathered} G_w = G_d \left( \frac{1 - \varepsilon + h_T}{1 - \varepsilon} \right)^{(2 + c)/3} \left( \frac{\varepsilon}{\varepsilon - h_T} \right)^{4.65} \\ c = -\frac{C_1 / Re + C_2 / (2 \sqrt{Re})}{f_0} \end{gathered}",
            r"u_f = \max\{u_g : G_w \ \text{has a solution}\}, \quad x_f = \frac{u_g}{u_f}",
            r"\Delta p = G_w\, H",
        ],
    },
    "mechanical/S-4103": {
        "group": "packed-columns",
        "slug": "s-4103-packed-column-diameter",
        "featured_case": "S-4103-V1",
        "guidance": (
            "Use this to size a scrubber or packed column by the loss the fan can give. Give the loss per "
            "metre for a new column or the diameter for one you have. The dry packing factor is in the "
            "data sheet of the packing."
        ),
        "formulas_latex": [
            r"u_g = \frac{4\, Q_g}{\pi D^2}, \quad F_s = u_g \sqrt{\rho_g}, \quad B = \frac{4\, Q_l}{\pi D^2}",
            r"G_f = G \sqrt{\frac{0.075}{\rho_g}} \sqrt{\frac{F_{pd}}{20}}",
            r"L_f = L\, \frac{62.4}{\rho_l} \sqrt{\frac{F_{pd}}{20}}\, \mu_l^{0.1}",
            r"Y = 7.4 \cdot 10^{-8}\, G_f^2 \cdot 10^{2.7 \cdot 10^{-5} L_f}",
            r"G_w = 817.2 \left[ Y + 0.4 \left( \frac{L_f}{20000} \right)^{0.1} Y^4 \right] \ \text{or} \ D: \ G_w = G_a",
            r"\Delta p = G_w\, H",
        ],
    },
    "mechanical/S-4106": {
        "group": "packed-columns",
        "slug": "s-4106-packing-minimum-wetting",
        "featured_case": "S-4106-V1",
        "guidance": (
            "Use this for scrubbers and absorbers with little liquid. If the packing is not wetted, "
            "recirculate part of the liquid or choose a packing with less surface. A slimmer column also "
            "helps, as far as flooding allows (mechanical/S-4102)."
        ),
        "formulas_latex": [
            r"B = \frac{4\, Q_l}{\pi D^2}, \quad W = \frac{B}{a}",
            r"W_{min} = 1.3\ \mathrm{ft^2/h} = 0.1208\ \mathrm{m^2/h} \ \text{or} \ 0.85\ \mathrm{ft^2/h} = 0.0790\ \mathrm{m^2/h}",
            r"B_{min} = W_{min}\, a, \quad x_w = \frac{B}{B_{min}}",
            r"Q_{min} = B_{min}\, \frac{\pi D^2}{4}",
            r"D_{max} = \sqrt{\frac{4\, Q_l}{\pi B_{min}}}",
        ],
    },
    "mechanical/S-4107": {
        "group": "distillation-absorption",
        "slug": "s-4107-packed-height-transfer-units",
        "featured_case": "S-4107-V1",
        "guidance": (
            "Use this for packed scrubbers, absorbers and strippers with a dilute solute. The height of a "
            "transfer unit comes from the maker of the packing or from a test. For columns with trays use "
            "mechanical/S-4108."
        ),
        "formulas_latex": [
            r"S_f = \frac{L_s}{m\, G_s} \ \text{(absorption)}, \quad \frac{m\, G_s}{L_s} \ \text{(stripping)}",
            r"Z_e = m\, Z_o \ \text{(absorption)}, \quad \frac{Z_o}{m} \ \text{(stripping)}",
            r"N_{tu} = \frac{1}{1 - 1/S_f} \ln\left[ \frac{Z_1 - Z_e}{Z_2 - Z_e} \left( 1 - \frac{1}{S_f} \right) + \frac{1}{S_f} \right]",
            r"H_{tu} = H_1 + \frac{H_2}{S_f}, \quad H = f_h\, N_{tu}\, H_{tu}",
            r"H_p = H_{tu}\, \frac{\ln (1 / S_f)}{1 / S_f - 1}, \quad N = \frac{N_{tu}\, H_{tu}}{H_p}",
            r"x_r = \frac{Z_1 - Z_2}{Z_1}",
        ],
    },
    "mechanical/S-4108": {
        "group": "distillation-absorption",
        "slug": "s-4108-kremser-absorber-stages",
        "featured_case": "S-4108-V1",
        "guidance": (
            "Use this for gas scrubbing and for stripping of water with air or steam when the solute is "
            "dilute. Give the outlet for the stages, or the stages for the outlet. A factor of 1.5 to 2 "
            "is a usual compromise between liquid flow and stages."
        ),
        "formulas_latex": [
            r"A = \frac{L_s}{m\, G_s}, \quad S_f = A \ \text{(absorption)}, \ \frac{1}{A} \ \text{(stripping)}",
            r"Z_e = m\, Z_o \ \text{(absorption)}, \quad \frac{Z_o}{m} \ \text{(stripping)}",
            r"N = \frac{1}{\ln S_f} \ln\left[ \frac{Z_1 - Z_e}{Z_2 - Z_e} \left( 1 - \frac{1}{S_f} \right) + \frac{1}{S_f} \right]",
            r"Z_{2u} = Z_e + (Z_1 - Z_e)\, \frac{S_f - 1}{S_f^{N + 1} - 1} \quad (N = N_g)",
            r"x_r = \frac{Z_1 - Z_2}{Z_1}, \quad S_{min} = \frac{Z_1 - Z_2}{Z_1 - Z_e}",
            r"Z_{o2} = Z_o + (Z_1 - Z_2)\, \frac{G_s}{L_s} \ \text{(absorption)}",
        ],
    },
    "mechanical/S-5001": {
        "group": "mixing-agitators",
        "slug": "s-5001-agitator-power",
        "featured_case": "S-5001-V1",
        "guidance": (
            "Use this to size the drive of a stirred tank or to judge an existing mixer by its power per "
            "volume. Take the power number from the maker of the impeller when you can. For a tank of "
            "another size see mechanical/S-5011."
        ),
        "formulas_latex": [
            r"P = z\, N_p\, \rho\, N^3 D^5",
            r"T = \frac{P}{2 \pi N}",
            r"Re = \frac{\rho\, N D^2}{\mu}",
            r"u_t = \pi N D",
            r"P_V = \frac{P}{V}, \quad \varepsilon = \frac{P}{\rho V}",
        ],
    },
    "mechanical/S-5004": {
        "group": "mixing-agitators",
        "slug": "s-5004-impeller-pumping-rate",
        "featured_case": "S-5004-V1",
        "guidance": (
            "Use this to compare impellers by the flow they move and to estimate how often the contents "
            "pass the impeller. The power for that flow is in mechanical/S-5001."
        ),
        "formulas_latex": [
            r"Q = N_Q\, N D^3",
            r"u_t = \pi N D",
            r"v_b = \frac{4\, Q}{\pi\, T_k^2}",
            r"t_c = \frac{V}{Q}, \quad n_c = \frac{1}{t_c}",
        ],
    },
    "mechanical/S-5005": {
        "group": "mixing-agitators",
        "slug": "s-5005-stirred-tank-blend-time",
        "featured_case": "S-5005-V1",
        "guidance": (
            "Use this to see how long a batch must be stirred after an addition, or whether a tank blends "
            "faster than it is filled. Take the power number from mechanical/S-5001 or from the maker. "
            "Scale-up at equal blend time is in mechanical/S-5011."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho N D^2}{\mu}, \quad x_g = N_p^{1/3}\, Re",
            r"Fo = \frac{5.2}{x_g} \ (x_g \ge 6370), \quad \left( \frac{183}{x_g} \right)^2 \ (x_g < 6370)",
            r"t_{95} = Fo\, \frac{\rho\, T_k^{1.5} H^{0.5}}{\mu}",
            r"t_m = t_{95}\, \frac{\ln (1 - x_m)}{\ln 0.05}, \quad n_t = N\, t_m",
            r"P_V = \frac{4\, N_p\, \rho N^3 D^5}{\pi\, T_k^2 H}",
        ],
    },
    "mechanical/S-5006": {
        "group": "mixing-agitators",
        "slug": "s-5006-just-suspended-speed",
        "featured_case": "S-5006-V1",
        "guidance": (
            "Use this for slurry tanks, crystallizers and dissolving tanks where nothing may lie on the "
            "bottom. The speed depends little on the amount and size of the solids and strongly on the "
            "impeller diameter. To take a test result to a larger tank use mechanical/S-5011."
        ),
        "formulas_latex": [
            r"N_{js} = S\, \frac{\nu^{0.1}\, d_p^{0.2}}{D^{0.85}} \left[ \frac{g (\rho_s - \rho_l)}{\rho_l} \right]^{0.45} (100\, x_s)^{0.13}",
            r"\nu = \frac{\mu}{\rho_l}",
            r"u_t = \pi N_{js} D",
            r"\rho_m = \frac{1 + x_s}{1 / \rho_l + x_s / \rho_s}",
            r"P = N_p\, \rho_m\, N_{js}^3 D^5",
            r"x_N = \frac{N}{N_{js}}",
        ],
    },
    "mechanical/S-5010": {
        "group": "mixing-agitators",
        "slug": "s-5010-helical-ribbon-mixer",
        "featured_case": "S-5010-V1",
        "guidance": (
            "Use this for pastes, polymer melts, syrups and other liquids too thick for a turbine. The "
            "ribbon should run close to the wall; a wider gap costs less power but mixes more slowly. For "
            "thin liquids use mechanical/S-5001 and mechanical/S-5005."
        ),
        "formulas_latex": [
            r"s_w = \frac{T_k - D}{2}",
            r"K_p = 82.8\, \frac{H}{D} \left( \frac{s_w}{D} \right)^{-0.38} \left( \frac{p}{D} \right)^{-0.35} \left( \frac{b}{D} \right)^{0.20} z^{0.78}",
            r"P = K_p\, \mu N^2 D^3, \quad T = \frac{P}{2 \pi N}",
            r"t_m = \frac{896000\, K_p^{-1.69}}{N}, \quad n_t = N\, t_m",
            r"Re = \frac{\rho N D^2}{\mu}",
        ],
    },
    "mechanical/S-5011": {
        "group": "mixing-agitators",
        "slug": "s-5011-stirred-tank-scale",
        "featured_case": "S-5011-V1",
        "guidance": (
            "Use this to take a result from a pilot tank to the plant. Pick the quantity that matters for "
            "your process, then look at what the others do: equal blend time, for example, soon asks for "
            "a power no one can install."
        ),
        "formulas_latex": [
            r"s = \frac{D_2}{D_1}, \quad N_2 = N_1\, s^{-x}",
            r"x = \tfrac{2}{3}\ (P/V), \ 1\ (\text{tip speed}), \ 0\ (\text{blend time})",
            r"x = 2\ (Re), \ 0.85\ (\text{solids just suspended})",
            r"r_V = s^3, \quad r_P = \left( \frac{N_2}{N_1} \right)^3 s^5, \quad r_{PV} = \frac{r_P}{s^3}",
            r"r_u = \frac{N_2}{N_1}\, s, \quad r_{Re} = \frac{N_2}{N_1}\, s^2",
            r"r_t = \frac{N_1}{N_2}, \quad r_T = \left( \frac{N_2}{N_1} \right)^2 s^5",
            r"P_2 = P_1\, r_P",
        ],
    },
    "mechanical/S-5101": {
        "group": "mixing-agitators",
        "slug": "s-5101-static-mixer",
        "featured_case": "S-5101-V1",
        "guidance": (
            "Use this to compare types and lengths of static mixers for dosing a small stream into a "
            "pipe. A smaller added share needs a longer mixer for the same uniformity. For the final "
            "choice ask the maker for the constants of the element."
        ),
        "formulas_latex": [
            r"u = \frac{4 (Q_1 + Q_2)}{\pi d^2}, \quad Re = \frac{\rho\, u\, d}{\mu}",
            r"C_{V0} = \sqrt{\frac{1 - x}{x}}, \quad x = \frac{Q_2}{Q_1 + Q_2}",
            r"C_V = C_{V0}\, K_i^{L / d}",
            r"L_n = d\, \frac{\ln (C_a / C_{V0})}{\ln K_i}",
            r"\Delta p = K_L\, f\, \frac{L}{d}\, \frac{\rho\, u^2}{2}",
            r"P = \Delta p\, (Q_1 + Q_2)",
            r"\text{laminar:} \ (K_L, K_i) = (6.9, 0.87),\ (37.5, 0.63),\ (7.8, 0.85),\ (5.6, 0.83)",
            r"\text{turbulent:} \ (K_L, K_i) = (150, 0.50),\ (500, 0.46),\ (100, 0.87),\ (130, 0.40)",
        ],
    },
    "mechanical/S-6001": {
        "group": "cyclones",
        "slug": "s-6001-cyclone-cut-size",
        "featured_case": "S-6001-V1",
        "guidance": (
            "Use this for a first size of a dust cyclone. A smaller body or several small cyclones side "
            "by side catch finer dust, at a higher pressure loss: check it with mechanical/S-6002. "
            "Guaranteed efficiencies come from the maker."
        ),
        "formulas_latex": [
            r"v_i = \frac{Q}{a\, b\, D^2}",
            r"N_e = \frac{x_b + x_c / 2}{a} \ \text{or} \ N_e = N_t",
            r"d_{50} = \sqrt{\frac{9\, \mu\, b\, D}{2 \pi N_e\, v_i (\rho_p - \rho_g)}}",
            r"\eta = \frac{1}{1 + (d_{50} / d_p)^2}",
        ],
    },
    "mechanical/S-6002": {
        "group": "cyclones",
        "slug": "s-6002-cyclone-pressure-loss",
        "featured_case": "S-6002-V1",
        "guidance": (
            "Use this together with mechanical/S-6001 to weigh efficiency against fan power. The loss "
            "grows with the square of the flow and falls with the fourth power of the body size."
        ),
        "formulas_latex": [
            r"v_i = \frac{Q}{a\, b\, D^2}",
            r"N_H = K_c\, \frac{a\, b}{e^2}",
            r"\Delta p = N_H\, \frac{\rho_g\, v_i^2}{2}",
            r"P = \frac{\Delta p\, Q}{\eta_f}",
        ],
    },
    "mechanical/S-6101": {
        "group": "settling-filtration",
        "slug": "s-6101-settling-basin",
        "featured_case": "S-6101-V1",
        "guidance": (
            "Use this for clarifiers, grit chambers, settling ponds and dust chambers. To catch finer "
            "particles add area, not depth, or fit inclined plates. For thick slurries the grains hinder "
            "each other, see mechanical/S-1007."
        ),
        "formulas_latex": [
            r"A = L\, W + z\, W\, l_p \cos \beta",
            r"v_0 = \frac{Q}{A}",
            r"\eta = \min\left( 1,\, \frac{w}{v_0} \right), \quad A_n = \frac{Q}{w}",
            r"w = \sqrt{\frac{4\, g\, d (\rho_p - \rho)}{3\, C_D\, \rho}}, \quad d_0: \ w(d_0) = v_0",
            r"u = \frac{Q}{W H}, \quad t_r = \frac{L\, W H}{Q}",
            r"Re = \frac{4\, \rho\, Q}{\mu\, (W + 2 H)}",
        ],
    },
    "mechanical/S-6104": {
        "group": "settling-filtration",
        "slug": "s-6104-centrifuge-sigma",
        "featured_case": "S-6104-V1",
        "guidance": (
            "Use this to compare centrifuges of the same type and to scale a test up: equal flow over "
            "sigma gives equal clarity. For a flow of your own the smallest particle that is still caught "
            "is shown."
        ),
        "formulas_latex": [
            r"\omega = 2 \pi N, \quad x_G = \frac{\omega^2 r_2}{g}",
            r"\Sigma = \frac{\pi L\, (r_2^2 - r_1^2)\, \omega^2}{g \ln (r_2 / r_1)} \quad \text{(tubular)}",
            r"\Sigma = \frac{2 \pi z\, \omega^2 (r_2^3 - r_1^3)}{3\, g \tan \beta} \quad \text{(disc stack)}",
            r"w = \frac{g\, d^2 (\rho_p - \rho)}{18\, \mu}",
            r"Q_{max} = \eta_m\, \Sigma\, w, \quad \Sigma_n = \frac{Q}{\eta_m\, w}",
            r"d_0 = \sqrt{\frac{18\, \mu\, Q}{g (\rho_p - \rho)\, \eta_m\, \Sigma}}",
        ],
    },
    "mechanical/S-6201": {
        "group": "settling-filtration",
        "slug": "s-6201-cake-filtration",
        "featured_case": "S-6201-V1",
        "guidance": (
            "Use this to take a leaf test or pilot filter to the full size. Measure the resistance of the "
            "cake with your own slurry at two pressures. If the cake is compressible, more pressure helps "
            "little; more area helps with its square."
        ),
        "formulas_latex": [
            r"\alpha_u = \alpha \left( \frac{\Delta p}{\Delta p_t} \right)^n",
            r"t = \frac{\mu\, \alpha_u\, c\, V^2}{2\, A^2 \Delta p} + \frac{\mu\, R_m V}{A\, \Delta p}",
            r"V: \ \text{from the same equation if} \ t \ \text{is given}",
            r"Q_e = \frac{A^2 \Delta p}{\mu\, (\alpha_u\, c\, V + R_m A)}, \quad q = \frac{V}{A\, t}",
            r"m_s = c\, V, \quad w_s = \frac{m_s}{A}",
            r"t_w = \frac{V_w}{Q_e}, \quad x_c = \frac{\alpha_u\, c\, V}{\alpha_u\, c\, V + R_m A}",
        ],
    },
    "mechanical/S-6301": {
        "group": "particle-beds",
        "slug": "s-6301-fixed-bed-ergun",
        "featured_case": "S-6301-V1",
        "guidance": (
            "Use this for catalyst beds, adsorbers, driers and sand filters. For upward flow give the "
            "particle density and see whether the bed stays at rest. The velocity at which it floats is "
            "in mechanical/S-6302."
        ),
        "formulas_latex": [
            r"\frac{\Delta p}{L} = \frac{150\, \mu (1 - \varepsilon)^2 u}{\varepsilon^3 (\varphi d)^2} + \frac{1.75\, (1 - \varepsilon)\, \rho\, u^2}{\varepsilon^3 \varphi d}",
            r"G_p = \frac{\Delta p}{L}",
            r"Re_b = \frac{\rho\, u\, \varphi d}{\mu (1 - \varepsilon)}",
            r"x_\mu = \frac{150\, \mu (1 - \varepsilon)^2 u}{\varepsilon^3 (\varphi d)^2\, G_p}",
            r"t_v = \frac{\varepsilon L}{u}",
            r"x_l = \frac{G_p}{(1 - \varepsilon)(\rho_p - \rho)\, g}",
        ],
    },
    "mechanical/S-6302": {
        "group": "particle-beds",
        "slug": "s-6302-minimum-fluidization-velocity",
        "featured_case": "S-6302-V1",
        "guidance": (
            "Use this for the first design of a fluidized bed or for the backwash of a filter. Work "
            "between the minimum and the terminal velocity, often a few times the minimum. Confirm the "
            "minimum with a test on the real powder."
        ),
        "formulas_latex": [
            r"Ar = \frac{\rho (\rho_p - \rho)\, g\, d^3}{\mu^2}",
            r"Re_{mf} = \sqrt{33.7^2 + 0.0408\, Ar} - 33.7",
            r"u_{mf} = \frac{Re_{mf}\, \mu}{\rho\, d}",
            r"x_w = \frac{u_t}{u_{mf}}",
            r"\Delta p = (1 - \varepsilon)(\rho_p - \rho)\, g\, H",
            r"n_f = \frac{u}{u_{mf}}",
        ],
    },
    "mechanical/S-7001": {
        "group": "surge-expansion-vessels",
        "slug": "s-7001-surge-drum-volume",
        "featured_case": "S-7001-V1",
        "guidance": (
            "Use this for drums between a batch and a continuous step, for equalization tanks and for "
            "upsets such as a pump that trips. List the worst day, not the mean one. If only a residence "
            "time is given use mechanical/S-1103."
        ),
        "formulas_latex": [
            r"V_i = V_{i-1} + (Q_{in,i} - Q_{out,i})\, t_i",
            r"V_w = \max V_i - \min V_i",
            r"V = \frac{V_w}{x_w}, \quad V_0 = -\min V_i",
            r"\Delta V = V_n, \quad t_s = \sum t_i",
            r"t_w = \frac{V_w\, t_s}{\sum Q_{in,i}\, t_i}",
        ],
    },
    "mechanical/S-7002": {
        "group": "surge-expansion-vessels",
        "slug": "s-7002-closed-expansion-tank",
        "featured_case": "S-7002-V1",
        "guidance": (
            "Use this for heating, cooling and hot water circuits. A diaphragm tank is much smaller than "
            "a plain tank, because it starts empty at the fill pressure. For glycol mixtures give the "
            "expansion from the data sheet."
        ),
        "formulas_latex": [
            r"e = \frac{\rho(t_1)}{\rho(t_2)} - 1 - 3 \alpha (t_2 - t_1) \ \text{or} \ e = e_g - 3 \alpha (t_2 - t_1)",
            r"V_e = V_s\, e",
            r"\text{diaphragm:} \ x_a = 1 - \frac{p_1 + p_a}{p_2 + p_a}",
            r"\text{air cushion:} \ x_a = \frac{p_a}{p_1 + p_a} - \frac{p_a}{p_2 + p_a}",
            r"V_t = \frac{V_e}{x_a}, \quad x_t = \frac{V_t}{V_s}",
        ],
    },
}
