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
}

PROCESS_SYMBOLS = {
    "Ar": r"Ar",
    "Re_b": r"Re_b",
    "Re_mf": r"Re_{mf}",
    "N_js": r"N_{js}",
    "r_PV": r"r_{PV}",
    "r_Re": r"r_{Re}",
    "v_lim": r"v_{lim}",
    "Q_in": r"Q_{in}",
    "Q_out": r"Q_{out}",
    "d_50": r"d_{50}",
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
            r"v_{max} = \min\left( \sqrt{\frac{J_{max}}{\rho_m}},\, v_{lim} \right)",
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
