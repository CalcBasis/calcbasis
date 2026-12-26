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
            "Diameter from flooding, pressure loss, downcomers and weeping of sieve trays, point, tray "
            "and overall efficiency for distillation and absorption, and the height of the column."
        ),
    },
    "packed-columns": {
        "name": "Packed columns",
        "name_zh": "填料塔",
        "description": (
            "Pressure loss, loading and flooding of packed columns and scrubbers, their diameter and "
            "operating range, liquid hold-up, the height of a transfer unit, and the liquid needed to wet "
            "the packing."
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
    "mechanical/S-4104": {
        "group": "packed-columns",
        "slug": "s-4104-packing-factors",
        "guidance": (
            "Use this to get the packing factor for the diameter of a packed column from the general "
            "flooding correlation, or to see what a larger size of the same packing brings. The constants "
            "for mechanical/S-4102 and the dry packing factor for mechanical/S-4103 come from the maker. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/S-2003": {
        "group": "gas-liquid-separators",
        "slug": "s-2003-vertical-separator-design",
        "guidance": (
            "Use this for a first complete size of an upright separator or knock-out drum. When the height "
            "comes out far below three diameters, the horizontal drum of mechanical/S-2103 is often cheaper. "
            "The gas velocity alone is in mechanical/S-1003. It is part of the hosted service."
        ),
    },
    "mechanical/S-2103": {
        "group": "gas-liquid-separators",
        "slug": "s-2103-horizontal-separator-design",
        "guidance": (
            "Use this for reflux drums, flash drums and separators with much liquid. It weighs the room for "
            "liquid against the room for gas, which is tedious by hand. To check a drum you have, take "
            "mechanical/S-2101 and mechanical/S-2102. It is part of the hosted service."
        ),
    },
    "mechanical/S-2307": {
        "group": "gas-liquid-separators",
        "slug": "s-2307-slug-catcher",
        "guidance": (
            "Use this at the end of a two-phase pipeline to see how much liquid may arrive at once and how "
            "many bottles hold it. A flow simulation or a pigging study gives a better slug: enter it as "
            "slug_length. It is part of the hosted service."
        ),
    },
    "mechanical/S-3101": {
        "group": "liquid-liquid-separators",
        "slug": "s-3101-three-phase-separator-weir",
        "guidance": (
            "Use this for the common production separator with one weir and an interface controller. The "
            "droplet sizes decide much, so take them from a sample or from operation. With little water "
            "compare mechanical/S-3102. It is part of the hosted service."
        ),
    },
    "mechanical/S-3102": {
        "group": "liquid-liquid-separators",
        "slug": "s-3102-separator-water-boot",
        "guidance": (
            "Use this for reflux drums and gas separators in which only a little water settles out. When the "
            "boot becomes wide, a drum with a weir as in mechanical/S-3101 fits better. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/S-3103": {
        "group": "liquid-liquid-separators",
        "slug": "s-3103-bucket-and-weir-separator",
        "guidance": (
            "Use this when the interface should hold itself without a controller. A small difference between "
            "the densities makes the interface sensitive to the height of the weirs; interface_shift shows "
            "by how much. With an interface controller take mechanical/S-3101. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/S-3104": {
        "group": "liquid-liquid-separators",
        "slug": "s-3104-vertical-three-phase-separator",
        "guidance": (
            "Use this where the ground is scarce, sand has to be drained or gas prevails. When a liquid sets "
            "the diameter, a horizontal drum such as mechanical/S-3101 is usually smaller. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/S-4009": {
        "group": "tray-columns",
        "slug": "s-4009-tray-operating-range",
        "guidance": (
            "Use this after the tray is laid out, to see how far the column can be turned up and down. Run "
            "it once for each ratio of liquid to vapour to draw the performance diagram. The single limits "
            "are explained in mechanical/S-4001, mechanical/S-4003 and mechanical/S-4005. It is part of the "
            "hosted service."
        ),
    },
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
    "mechanical/S-1006": {
        "group": "separation-basics",
        "slug": "s-1006-droplet-size-distribution",
        "featured_case": "S-1006-V1",
        "guidance": (
            "Use this when the droplets have many sizes and you want to know how much liquid still leaves "
            "with the gas. Take the cut from mechanical/S-1005 for an upright vessel or from "
            "mechanical/S-2101 for a horizontal one."
        ),
        "formulas_latex": [
            r"R(d) = \exp\left[ -\left( \frac{d}{d_r} \right)^n \right], \quad R_c = R(d_c)",
            r"E = R_c + \int_0^{d_c} \left( \frac{d}{d_c} \right)^2 dF, \quad F = 1 - R",
            r"x_c = 1 - E, \quad W_c = x_c W_d, \quad W_s = (1 - R_c)\, W_d",
            r"d_{50} = d_r (\ln 2)^{1/n}, \quad d_{05} = d_r (-\ln 0.95)^{1/n}, \quad d_{95} = d_r (\ln 20)^{1/n}",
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
    "mechanical/S-1101": {
        "group": "separation-basics",
        "slug": "s-1101-liquid-retention-time",
        "featured_case": "S-1101-V1",
        "guidance": (
            "Use this for a first volume when no tests are at hand. Take the upper end for foam, cold oil "
            "or a feed that changes, then go on with mechanical/S-1103 for the size of the vessel."
        ),
        "formulas_latex": [
            r"t_1,\ t_2 = 1 \ldots 60\ \mathrm{min} \quad \text{(by service)}",
            r"V_1 = Q_l t_1, \quad V_2 = Q_l t_2",
            r"V = \frac{V_2}{x_f}",
            r"t_a = \frac{V_a}{Q_l}",
        ],
    },
    "mechanical/S-1102": {
        "group": "separation-basics",
        "slug": "s-1102-liquid-level-settings",
        "featured_case": "S-1102-V1",
        "guidance": (
            "Use this to place the level switches and alarms of a separator, drum or column sump. Compare "
            "the times with the rule of your plant for the action of an operator."
        ),
        "formulas_latex": [
            r"V(h) = \frac{\pi D^2 h}{4} \ \text{(vertical)}, \quad S(h)\, L \ \text{(horizontal)}",
            r"h_2 = \max\left( h_1 + s_g,\ h[V(h_1) + Q_l t_r] \right)",
            r"h_3 = \max\left( h_2 + s_g,\ h[V(h_2) + Q_l t_c] \right)",
            r"h_4 = \max\left( h_3 + s_g,\ h[V(h_3) + Q_l t_r] \right)",
            r"h_n = \frac{h_2 + h_3}{2}, \quad V_n = V(h_n)",
            r"\begin{gathered} t_2 = \frac{V(h_2) - V(h_1)}{Q_l}, \quad t_3 = \frac{V(h_3) - V(h_2)}{Q_l} \\ t_4 = \frac{V(h_4) - V(h_3)}{Q_l} \end{gathered}",
            r"x_h = \frac{h_4}{D}",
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
    "mechanical/S-1104": {
        "group": "separation-basics",
        "slug": "s-1104-length-diameter-ratio",
        "featured_case": "S-1104-V1",
        "guidance": (
            "Use this for the first sketch of a drum or separator when only volume and pressure are "
            "known. For the ratio that saves the most steel use mechanical/S-1105."
        ),
        "formulas_latex": [
            r"x_u = 1.5 + 1.5\, \frac{p}{250\ \mathrm{psi}}, \quad 1.5 \ldots 3 \quad (p \le 250\ \mathrm{psi})",
            r"x_u = 2 + \frac{p}{250\ \mathrm{psi}}, \quad 3 \ldots 4 \quad (p \le 500\ \mathrm{psi})",
            r"x_u = 5, \quad 4 \ldots 6 \quad (p > 500\ \mathrm{psi})",
            r"V = \frac{\pi D^2 L}{4} + \frac{\pi D^3}{12}, \quad x = \frac{L}{D}",
            r"D = \left[ \frac{4 V}{\pi (x + 1/3)} \right]^{1/3}, \quad D_1 = D(x_1), \quad D_2 = D(x_2)",
        ],
    },
    "mechanical/S-1105": {
        "group": "separation-basics",
        "slug": "s-1105-lightest-vessel-length-ratio",
        "featured_case": "S-1105-V1",
        "guidance": (
            "Use this at the start of a design, when only the volume and the pressure are fixed. A high "
            "pressure makes slender vessels cheaper, a low one stout vessels. The curve is flat, so a "
            "ratio near the best one costs little more."
        ),
        "formulas_latex": [
            r"V = \frac{\pi D^2 L}{4} + \frac{\pi D^3}{12}, \quad D = \left[ \frac{4 V}{\pi (x + 1/3)} \right]^{1/3}, \quad x = \frac{L}{D}",
            r"s = \max\left( \frac{p D}{2 f E_w} + c,\, s_m \right)",
            r"M(x) = \rho\, s\, (\pi D^2 x + k_h \cdot 2 \cdot 1.0840\, D^2)",
            r"M(x_b) = \min_{0 < x \le 20} M(x), \quad L = x_b D",
            r"x_e = \frac{M(x_L)}{M(x_b)} - 1",
        ],
    },
    "mechanical/S-1106": {
        "group": "separation-basics",
        "slug": "s-1106-level-change-time",
        "featured_case": "S-1106-V1",
        "guidance": (
            "Use this to set alarms and trips: the level must not reach the limit before somebody can "
            "act. Enter the flows as they are during the upset, for example an outflow of zero when the "
            "pump stops."
        ),
        "formulas_latex": [
            r"Q_n = Q_{in} - Q_{out}",
            r"V = \frac{\pi D^2}{4}\, |h_2 - h_1| \quad \text{(vertical)}",
            r"V = L\, |S(h_2) - S(h_1)| \quad \text{(horizontal)}",
            r"S(h) = R^2 \arccos\frac{R - h}{R} - (R - h) \sqrt{2 R h - h^2}, \quad R = \frac{D}{2}",
            r"t = \frac{V}{|Q_n|}",
            r"v_h = \frac{Q_n}{A_1}, \quad A_1 = \text{surface at} \ h_1",
            r"t_s = t - t_r",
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
    "mechanical/S-1202": {
        "group": "gas-liquid-separators",
        "slug": "s-1202-separator-inlet-device",
        "featured_case": "S-1202-V1",
        "guidance": (
            "Use this once the nozzle is roughly known, or to see how far a better inlet device lets the "
            "nozzle shrink. For your own limit and a check of the velocity use mechanical/S-1201."
        ),
        "formulas_latex": [
            r"\rho_m = \frac{Q_g \rho_g + Q_l \rho_l}{Q_g + Q_l}",
            r"v = \frac{4\, (Q_g + Q_l)}{\pi d_n^2}, \quad J = \rho_m v^2",
            r"J_i = 1500,\ 3000,\ 5000,\ 8000\ \mathrm{Pa}",
            r"x_i = \frac{J}{J_i}, \quad d_i = \sqrt{\frac{4\, (Q_g + Q_l)}{\pi \sqrt{J_i / \rho_m}}}",
        ],
    },
    "mechanical/S-1206": {
        "group": "liquid-liquid-separators",
        "slug": "s-1206-water-boot",
        "featured_case": "S-1206-V1",
        "guidance": (
            "Use this for reflux drums and gas separators that collect only a little water. If the boot "
            "comes out nearly as wide as the drum, take a vessel with a weir instead, see "
            "mechanical/S-3105."
        ),
        "formulas_latex": [
            r"w = \frac{g\, d^2 (\rho_w - \rho_o)}{18\, \mu_w}",
            r"D_{min} = \sqrt{\frac{4\, Q_w}{\pi\, x_v\, w}}",
            r"v_w = \frac{4\, Q_w}{\pi D_b^2}, \quad D_b = D_{min} \ \text{if not given}",
            r"V_w = Q_w t, \quad h_w = v_w t",
            r"d_s = d \sqrt{\frac{v_w}{w}}",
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
    "mechanical/S-2002": {
        "group": "gas-liquid-separators",
        "slug": "s-2002-vertical-separator-height",
        "featured_case": "S-2002-V1",
        "guidance": (
            "Use this after mechanical/S-2001 has given the diameter. If the height comes out above five "
            "diameters, take a wider vessel. If it is below three, a horizontal drum is often cheaper."
        ),
        "formulas_latex": [
            r"d_n = \sqrt{\frac{4\, (Q_g + Q_l)}{\pi v_n}}, \quad v_n = \frac{60}{\sqrt{\rho_m}} \quad (\mathrm{ft/s},\ \mathrm{lb/ft^3})",
            r"\begin{gathered} H_h = \max\left( \frac{4\, Q_l t_h}{\pi D^2},\ 12\ \mathrm{in} \right) \\ H_s = \max\left( \frac{4\, Q_l t_s}{\pi D^2},\ 6\ \mathrm{in}\ (\text{gpsa: } 12\ \mathrm{in}) \right) \end{gathered}",
            r"H_i = 12\ \mathrm{in} + d_n \quad (\text{gpsa: } 2\, d_n)",
            r"\begin{gathered} H_d = 36\ \mathrm{in} + \frac{d_n}{2}, \quad 24\ \mathrm{in} + \frac{d_n}{2} \ \text{if} \ s_p > 0 \\ (\text{gpsa: } \max(D,\ 24\ \mathrm{in})) \end{gathered}",
            r"H_m = s_p + 12\ \mathrm{in} \quad (0 \ \text{if} \ s_p = 0)",
            r"H = h_1 + H_h + H_s + H_i + H_d + H_m, \quad x_D = \frac{H}{D}",
            r"h_n = h_1 + H_h, \quad h_h = h_n + H_s",
            r"t_n = \frac{\pi D^2 H_h}{4\, Q_l}, \quad t_u = \frac{\pi D^2 H_s}{4\, Q_l}",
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
    "mechanical/S-2104": {
        "group": "gas-liquid-separators",
        "slug": "s-2104-double-barrel-separator",
        "featured_case": "S-2104-V1",
        "guidance": (
            "Use this when a horizontal separator has much gas and little liquid, and fast gas over open "
            "liquid would tear droplets off. Check the liquid surface of a single barrel with "
            "mechanical/S-2105 first."
        ),
        "formulas_latex": [
            r"w = \sqrt{\frac{4 g d (\rho_l - \rho_g)}{3\, C_D(Re)\, \rho_g}}",
            r"D_u = \sqrt{\frac{4 Q_g}{\pi x_L w}} \ \text{or} \ D_g",
            r"v_g = \frac{4 Q_g}{\pi D_u^2}, \quad K = v_g \sqrt{\frac{\rho_g}{\rho_l - \rho_g}}",
            r"L_n = \frac{v_g D_u}{w} = \frac{4 Q_g}{\pi D_u w}, \quad S_t = \frac{L}{L_n}",
            r"D_m = \sqrt{\frac{4 Q_l t_r}{\pi x_f L}}",
            r"t_l = \frac{x_f \pi D_l^2 L}{4 Q_l}",
        ],
    },
    "mechanical/S-2105": {
        "group": "gas-liquid-separators",
        "slug": "s-2105-liquid-re-entrainment",
        "featured_case": "S-2105-V1",
        "guidance": (
            "Use this next to the K value of mechanical/S-1003 when a horizontal separator runs with fast "
            "gas or low surface tension. If the gas is too fast, lower the liquid level or take a wider "
            "drum."
        ),
        "formulas_latex": [
            r"Re_f = \frac{4 Q_l \rho_l}{b_w \mu_l}",
            r"N_\mu = \frac{\mu_l}{\left[ \rho_l \sigma \sqrt{\frac{\sigma}{g (\rho_l - \rho_g)}} \right]^{1/2}}",
            r"Re_0 = \left( \frac{10}{0.347} \right)^{1.5} \left( \frac{\rho_l}{\rho_g} \right)^{0.75} \left( \frac{\mu_g}{\mu_l} \right)^{1.5}",
            r"X = N_\mu^{0.8} \ (N_\mu < 1/15), \quad 0.1146 \ \text{(above)}; \quad Re_f > 1635",
            r"\begin{gathered} X = 11.78\, N_\mu^{0.8} Re_f^{-1/3} \ (N_\mu < 1/15), \quad 1.35\, Re_f^{-1/3} \ \text{(above)} \\ Re_f \le 1635 \end{gathered}",
            r"X = 1.5\, Re_f^{-1/2}; \quad Re_f \le 160, \ \text{down a wall } 2",
            r"v_c = X\, \frac{\sigma}{\mu_l} \sqrt{\frac{\rho_l}{\rho_g}}, \quad x_v = \frac{v_g}{v_c}",
        ],
    },
    "mechanical/S-2201": {
        "group": "gas-liquid-separators",
        "slug": "s-2201-mist-eliminator-area",
        "featured_case": "S-2201-V1",
        "guidance": (
            "Use this to size a mesh or vane mist eliminator, or to see how far an existing one can be "
            "turned down. Reduce the K value at high pressure, in vacuum and with viscous or foaming "
            "liquids."
        ),
        "formulas_latex": [
            r"K_g = 0.35 \ldots 1.0\ \mathrm{ft/s} \quad \text{(by element and flow direction)}",
            r"K = x_K K_g, \quad v_d = K \sqrt{\frac{\rho_l - \rho_g}{\rho_g}}",
            r"A_n = \frac{Q_g}{v_d}, \quad D_n = \sqrt{\frac{4 A_n}{\pi}}",
            r"v = \frac{Q_g}{A}, \quad x_v = \frac{v}{v_d}",
            r"Q_1 = 0.3\, v_d A, \quad Q_2 = 1.1\, v_d A",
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
    "mechanical/S-2205": {
        "group": "gas-liquid-separators",
        "slug": "s-2205-gas-coalescer-filter",
        "featured_case": "S-2205-V1",
        "guidance": (
            "Use this to check an offered coalescer, or to see how many elements fit a vessel. When the "
            "gas between the elements is too fast, a wider vessel helps more than extra elements."
        ),
        "formulas_latex": [
            r"A_a = \frac{\pi D^2}{4} - n\, \frac{\pi d_c^2}{4}",
            r"v_a = \frac{Q_g}{A_a}, \quad v_f = \frac{Q_g}{n A_m}",
            r"v_c = \sqrt{\frac{4 g d (\rho_l - \rho_g)}{3\, C_D(Re)\, \rho_g}}",
            r"v_m = k_a v_c, \quad x_a = \frac{v_a}{v_m}",
            r"D_m = \sqrt{\frac{4 Q_g}{\pi v_m} + n d_c^2}",
        ],
    },
    "mechanical/S-2301": {
        "group": "gas-liquid-separators",
        "slug": "s-2301-flare-knock-out-drum",
        "featured_case": "S-2301-V1",
        "guidance": (
            "Use this for the drum at the foot of a flare. Check the largest gas flow together with the "
            "liquid level after the longest relief. With an inlet at each end and the outlet in the "
            "middle the gas flow is halved, and so is its way."
        ),
        "formulas_latex": [
            r"V_l = Q_l t_h, \quad A_l = S(h_0) + \frac{V_l}{L}",
            r"S(h_l) = A_l, \quad h_v = D - h_l",
            r"v_g = \frac{Q_g / z}{\pi D^2 / 4 - A_l}",
            r"w = \sqrt{\frac{4\, g\, d\, (\rho_l - \rho_g)}{3\, C_D\, \rho_g}}",
            r"t_s = \frac{h_v}{w}, \quad t_g = \frac{L}{z\, v_g}, \quad x_t = \frac{t_g}{t_s}",
            r"d_c: \ w(d_c) = \frac{h_v}{t_g}, \quad Q_{max} = x_t Q_g",
        ],
    },
    "mechanical/S-2302": {
        "group": "gas-liquid-separators",
        "slug": "s-2302-compressor-suction-drum",
        "featured_case": "S-2302-V1",
        "guidance": (
            "Use this for the drums in front of each stage of a reciprocating compressor. Without the "
            "speed it sizes a drum for steady flow. The bottle next to the cylinder is in "
            "mechanical/S-7005."
        ),
        "formulas_latex": [
            r"P_1 = \frac{400 \sqrt{c / 350}}{\sqrt{p\, d_i\, N / 60}}",
            r"v_p = \frac{P_1\, p}{2 \rho_g c}, \quad Q_m = Q_g + v_p\, \frac{\pi d_i^2}{4}",
            r"\begin{gathered} K = 0.075\ \mathrm{m/s} \ (0 \ldots 7\ \mathrm{bar\ gauge}), \quad 0.7\, [0.107 - 0.0004\, (p_g - 7)] \ \text{(above)} \\ 0.06\ \mathrm{m/s} \ \text{(vacuum)}; \quad \text{half without a pad} \end{gathered}",
            r"v_a = K \sqrt{\frac{\rho_l - \rho_g}{\rho_g}}",
            r"D_m = \sqrt{\frac{4 Q_m}{\pi v_a}}, \quad x_v = \frac{4 Q_m}{\pi D^2 v_a}",
            r"\begin{gathered} V_h = \max(15\ \mathrm{min} \cdot Q_l,\ 5\ \mathrm{min} \cdot Q_l + V_g) \\ V_t = V_h + 5\ \mathrm{min} \cdot Q_l \end{gathered}",
            r"H_l = \frac{4 V_t}{\pi D^2}",
            r"\begin{gathered} H_t = \max(D,\ 1.5\ \mathrm{m}) \ \text{(pad)}, \quad \max(1.5 D,\ 2\ \mathrm{m}) \ \text{(none)} \\ H = H_l + H_t \end{gathered}",
        ],
    },
    "mechanical/S-2303": {
        "group": "gas-liquid-separators",
        "slug": "s-2303-flash-drum",
        "featured_case": "S-2303-V1",
        "guidance": (
            "Use this when you know the enthalpies from a property table or a simulator. For water and "
            "steam mechanical/S-2304 finds them from the pressures. Then check the height of the drum and "
            "the nozzles."
        ),
        "formulas_latex": [
            r"x_v = \frac{h_f - h_l}{h_v - h_l}",
            r"W_v = x_v\, W_f, \quad W_l = W_f - W_v, \quad Q_v = \frac{W_v}{\rho_v}",
            r"v_{max} = K \sqrt{\frac{\rho_l - \rho_v}{\rho_v}}",
            r"D_{min} = \sqrt{\frac{4\, Q_v}{\pi\, v_{max}}}",
            r"v_v = \frac{4\, Q_v}{\pi D^2}, \quad D = D_{min} \ \text{if not given}",
            r"V_l = \frac{W_l\, t_l}{\rho_l}, \quad H_l = \frac{4\, V_l}{\pi D^2}",
        ],
    },
    "mechanical/S-2304": {
        "group": "gas-liquid-separators",
        "slug": "s-2304-steam-flash-tank",
        "featured_case": "S-2304-V1",
        "guidance": (
            "Use this for boiler blowdown, for hot condensate from steam traps and for the vent of a "
            "condensate receiver. Enter the largest flow that can occur, and give the limit of the sewer "
            "to get the cooling water."
        ),
        "formulas_latex": [
            r"x_s = \frac{h_1 - h_2}{h_{fg2}} \quad \text{(IAPWS-IF97)}",
            r"W_s = x_s\, W, \quad W_l = W - W_s, \quad Q_s = W_s\, v_{g2}",
            r"D_t = \sqrt{\frac{4\, Q_s}{\pi\, v_t}}",
            r"d_a = \sqrt{\frac{4\, Q_s}{\pi\, v_a}}",
            r"W_c = W_l\, \frac{h_2 - h_m}{h_m - h_c}",
        ],
    },
    "mechanical/S-2305": {
        "group": "gas-liquid-separators",
        "slug": "s-2305-steam-drum",
        "featured_case": "S-2305-V1",
        "guidance": (
            "Use this to check the drum of a waste heat or package boiler. If the hold-up is too short, "
            "raise the normal level or lower the trip first, then check the steam velocity again."
        ),
        "formulas_latex": [
            r"A_g = \frac{\pi D^2}{4} - S(h_n), \quad S(h): \ \text{segment below the level } h",
            r"v = \frac{W}{2 n \rho_g A_g}",
            r"v_a = 0.198 \sqrt{\frac{\rho_l - \rho_g}{\rho_g}} \quad (\mathrm{m/s})",
            r"V_h = [S(h_n) - S(h_1)]\, L, \quad t_h = \frac{V_h \rho_l}{W_f}",
            r"A_s = \frac{W}{0.0914\, \rho_g \sqrt{(\rho_l - \rho_g) / \rho_g}}",
            r"n_c = \frac{W / \rho_g + W (C_r - 1) / \rho_l}{0.00850 \sqrt{(\rho_l - \rho_g) / \rho_g}} \quad \text{(rounded up)}",
        ],
    },
    "mechanical/S-2308": {
        "group": "gas-liquid-separators",
        "slug": "s-2308-reflux-drum",
        "featured_case": "S-2308-V1",
        "guidance": (
            "Use this once the reflux ratio is known, for example from mechanical/S-4011. For other drums "
            "with a hold-up time use mechanical/S-1103."
        ),
        "formulas_latex": [
            r"Q_r = R\, Q_d, \quad Q = (1 + R)\, Q_d",
            r"V_l = Q t, \quad V = \frac{V_l}{x_f}",
            r"D = \left( \frac{4 V}{\pi x_D} \right)^{1/3} \ \text{or} \ D = D_g",
            r"L = \frac{4 V}{\pi D^2} \ \text{or} \ L = L_g, \quad x_L = \frac{L}{D}",
            r"t_d = \frac{\pi D^2 L x_f}{4 Q}, \quad t_r = \frac{\pi D^2 L x_f}{4 Q_r}",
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
    "mechanical/S-3003": {
        "group": "liquid-liquid-separators",
        "slug": "s-3003-upright-liquid-liquid-separator",
        "featured_case": "S-3003-V1",
        "guidance": (
            "Use this when there is no room for a horizontal decanter or the flows are small. The more "
            "viscous liquid nearly always sets the diameter. The height of the overflow for the heavy "
            "liquid follows from mechanical/S-3004."
        ),
        "formulas_latex": [
            r"w_r = \frac{g\, d^2 (\rho_h - \rho_l)}{18\, \mu_h}, \quad w_f = \frac{g\, d^2 (\rho_h - \rho_l)}{18\, \mu_l}",
            r"D_h = \sqrt{\frac{4\, Q_h}{\pi\, x_v w_r}}, \quad D_l = \sqrt{\frac{4\, Q_l}{\pi\, x_v w_f}}",
            r"D_{min} = \max(D_h, D_l)",
            r"v_h = \frac{4\, Q_h}{\pi D^2}, \quad v_l = \frac{4\, Q_l}{\pi D^2}",
            r"t_h = \frac{h_h}{v_h}, \quad t_l = \frac{h_l}{v_l}",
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
    "mechanical/S-3006": {
        "group": "liquid-liquid-separators",
        "slug": "s-3006-inclined-plate-separator",
        "featured_case": "S-3006-V1",
        "guidance": (
            "Use this for compact separators for storm water and workshop water. Take the coldest water, "
            "because it is the most viscous. For a plain basin without plates use mechanical/S-3007."
        ),
        "formulas_latex": [
            r"w = \frac{g\, d^2 (\rho_w - \rho_o)}{18\, \mu_w}",
            r"A_h = \frac{Q}{w}, \quad A_p = \frac{A_h}{\cos \beta}",
            r"n_p = \left\lceil \frac{A_p}{l_p b_p} \right\rceil",
            r"v_p = \frac{Q}{n_p s_p b_p}, \quad t_p = \frac{l_p}{v_p}",
            r"Re = \frac{2\, \rho_w v_p s_p}{\mu_w}",
        ],
    },
    "mechanical/S-3007": {
        "group": "liquid-liquid-separators",
        "slug": "s-3007-gravity-oil-separator",
        "featured_case": "S-3007-V1",
        "guidance": (
            "Use this for the first separator of oily water from refineries, tank farms and workshops. "
            "Try several channel widths until depth and width are in the usual range. Plates, see "
            "mechanical/S-3006, need far less room."
        ),
        "formulas_latex": [
            r"w = \frac{g\, d^2 (\rho_w - \rho_o)}{18\, \mu_w}",
            r"v_w = \min(15\, w,\ 3\ \mathrm{ft/min}), \quad x_w = \frac{v_w}{w}",
            r"A_c = \frac{Q}{v_w}, \quad n_c = \max\left( 2, \left\lceil \frac{A_c}{160\ \mathrm{ft^2}} \right\rceil \right)",
            r"H = \frac{A_c}{n_c B}, \quad x_H = \frac{H}{B}",
            r"F = 1.28 \ldots 1.74 \quad (x_w = 3 \ldots 20)",
            r"L_s = F x_w H, \quad L = \max(L_s,\, 5 B)",
            r"A_s = n_c B L, \quad t = \frac{A_s H}{Q}",
        ],
    },
    "mechanical/S-3008": {
        "group": "liquid-liquid-separators",
        "slug": "s-3008-fibre-coalescer",
        "featured_case": "S-3008-V1",
        "guidance": (
            "Use this when the droplets are too small to settle in a decanter of a sensible size. Pick a "
            "medium whose smallest droplet lies below yours, then size the settling space behind it with "
            "mechanical/S-3002."
        ),
        "formulas_latex": [
            r"K_w = -0.5 \ln \alpha - 0.25\, \alpha^2 + \alpha - 0.75",
            r"\eta_D = \frac{E (1 - \alpha) (d / d_F)^2}{K_w (1 + d / d_F)}",
            r"L = \frac{-\pi d_F (1 - \alpha) \ln(1 - \eta)}{4 \eta_D \alpha}",
            r"A = \frac{Q}{u}, \quad D_f = \sqrt{\frac{4 A}{\pi}}, \quad V = A L",
            r"\eta_L = 1 - \exp\left[ -\frac{4 \eta_D \alpha L}{\pi d_F (1 - \alpha)} \right]",
        ],
    },
    "mechanical/S-3009": {
        "group": "liquid-liquid-separators",
        "slug": "s-3009-vertical-oil-treater",
        "featured_case": "S-3009-V1",
        "guidance": (
            "Use this for a first size of a heated vessel for crude oil. Warmer oil is thinner, so try "
            "several temperatures and weigh the heat against the diameter."
        ),
        "formulas_latex": [
            r"\begin{gathered} d_m = 700\, W_c^{0.33} \left( \frac{\mu_o}{70} \right)^{0.25} \ (\mu_o \le 70\ \mathrm{mPa\,s}) \\ d_m = 700\, W_c^{0.33} \ \text{(above)}, \quad \text{in } \mathrm{\mu m} \end{gathered}",
            r"w = \frac{g d_m^2 (\rho_w - \rho_o)}{18 \mu_o}",
            r"F = \max\left( 1,\ \frac{D}{1.22\ \mathrm{m}} \right)",
            r"D_m = \sqrt{\frac{4 F Q_o}{\pi w}}",
            r"h_o = \frac{4 F Q_o t_o}{\pi D^2}, \quad h_w = \frac{4 Q_w t_w}{\pi D^2}, \quad h = h_o + h_w",
            r"q = 1.1\, \Delta t\, (0.5\, Q_o s_o + Q_w s_w), \quad s = \frac{\rho}{999\ \mathrm{kg/m^3}} \quad (\mathrm{kW},\ \mathrm{m^3/h})",
        ],
    },
    "mechanical/S-3105": {
        "group": "liquid-liquid-separators",
        "slug": "s-3105-three-phase-separator-weirs",
        "featured_case": "S-3105-V1",
        "guidance": (
            "Use this for separators with an oil bucket and a water weir, where no controller holds the "
            "interface. Check the result at the largest and at the smallest flow, because the crests over "
            "the weirs change."
        ),
        "formulas_latex": [
            r"c_o = 750 \left( \frac{Q_o}{b_o} \right)^{2/3}, \quad c_w = 750 \left( \frac{Q_w}{b_w} \right)^{2/3}",
            r"H_t = H_o + c_o",
            r"H_i = \frac{\rho_w (H_{wu} + c_w) - \rho_o H_t}{\rho_w - \rho_o}",
            r"H_{wu} = H_i + \frac{\rho_o}{\rho_w} (H_t - H_i) - c_w \quad \text{if} \ H_i = H_g \ \text{is given}",
            r"s_o = H_t - H_i, \quad \Delta H = H_o - H_{wu}",
            r"k_s = \frac{\rho_w}{\rho_w - \rho_o}",
        ],
    },
    "mechanical/S-3106": {
        "group": "liquid-liquid-separators",
        "slug": "s-3106-three-phase-residence-time",
        "featured_case": "S-3106-V1",
        "guidance": (
            "Use this for a separator with known levels, to see whether oil and water have the time they "
            "need. The required times come from bottle tests with your oil or from the standard of the "
            "project. The levels follow from mechanical/S-3105."
        ),
        "formulas_latex": [
            r"S(h) = R^2 \arccos\frac{R - h}{R} - (R - h) \sqrt{2 R h - h^2}, \quad R = \frac{D}{2}",
            r"A_w = S(h_w), \quad A_o = S(h_l) - S(h_w)",
            r"V_o = A_o L_e, \quad V_w = A_w L_e",
            r"t_o = \frac{V_o}{Q_o}, \quad t_w = \frac{V_w}{Q_w}",
            r"u_o = \frac{Q_o}{A_o}, \quad u_w = \frac{Q_w}{A_w}",
            r"x_g = 1 - \frac{4 (A_o + A_w)}{\pi D^2}",
            r"L_n = L_e \max\left( \frac{t_{ro}}{t_o},\, \frac{t_{rw}}{t_w} \right)",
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
    "mechanical/S-4006": {
        "group": "tray-columns",
        "slug": "s-4006-sieve-tray-entrainment",
        "featured_case": "S-4006-V1",
        "guidance": (
            "Use this after the diameter from mechanical/S-4001 to confirm the tray spacing. If too much "
            "liquid is carried up, raise the spacing first, because the free height counts with a power "
            "of 3.2."
        ),
        "formulas_latex": [
            r"u = \frac{Q_v}{A_n}, \quad h_f = 2.5\, h_c",
            r"e = \frac{5.7 \cdot 10^{-6}}{\sigma} \left( \frac{u}{H_t - h_f} \right)^{3.2} \quad (\mathrm{N/m},\ \mathrm{m/s},\ \mathrm{m})",
            r"W_e = e\, Q_v \rho_v",
            r"u_m = (H_t - h_f) \left( \frac{e_a \sigma}{5.7 \cdot 10^{-6}} \right)^{1/3.2}, \quad x_u = \frac{u}{u_m}",
            r"H_m = h_f + u \left( \frac{5.7 \cdot 10^{-6}}{e_a \sigma} \right)^{1/3.2}",
        ],
    },
    "mechanical/S-4008": {
        "group": "tray-columns",
        "slug": "s-4008-valve-tray-valve-number",
        "featured_case": "S-4008-V1",
        "guidance": (
            "Use this for the first layout of a valve tray at the normal load. Then enter the lowest "
            "vapour flow with the chosen number to see if the tray still holds its liquid."
        ),
        "formulas_latex": [
            r"u_w = \frac{F_0}{\sqrt{\rho_v}}",
            r"N = \frac{4 Q_v}{\pi d_0^2 u_w} \quad \text{(rounded up)}",
            r"u_0 = \frac{4 Q_v}{\pi d_0^2 N}, \quad F_a = u_0 \sqrt{\rho_v}, \quad \text{with } N_g \text{ if given}",
            r"Q_w = \frac{5.5\, \pi d_0^2 N}{4 \sqrt{\rho_v}}, \quad x_t = \frac{F_a}{5.5}",
            r"\varphi = N \left( \frac{d_0}{D} \right)^2",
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
    "mechanical/S-4101": {
        "group": "packed-columns",
        "slug": "s-4101-packed-column-flooding-diameter",
        "featured_case": "S-4101-V1",
        "guidance": (
            "Use this for a first diameter of a column with random packing when only the packing factor "
            "is known. With the three constants of a packing, mechanical/S-4102 also gives the pressure "
            "loss."
        ),
        "formulas_latex": [
            r"X = \frac{Q_l \rho_l}{Q_g \rho_g} \sqrt{\frac{\rho_g}{\rho_l}} \quad \text{(at least 0.01 in } Y \text{)}",
            r"Y = 10^{-1.668 - 1.085 \lg X - 0.297 (\lg X)^2}",
            r"u_f = \sqrt{\frac{Y g (\rho_l - \rho_g)}{\rho_g F_p\, (1000 / \rho_l)\, \mu_l^{0.2}}} \quad (\mathrm{kg/m^3},\ \mathrm{mPa\,s})",
            r"D_n = \sqrt{\frac{4 Q_g}{\pi x_f u_f}}",
            r"u_g = \frac{4 Q_g}{\pi D^2}, \quad x_a = \frac{u_g}{u_f}, \quad B = \frac{4 Q_l}{\pi D^2}",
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
    "mechanical/S-4105": {
        "group": "packed-columns",
        "slug": "s-4105-hetp-plate-height",
        "featured_case": "S-4105-V1",
        "guidance": (
            "Use this to turn data of the packing maker into the height of an ideal stage, or a measured "
            "plate height into transfer units for other flows. For absorbers with a given purity use "
            "mechanical/S-4107."
        ),
        "formulas_latex": [
            r"\lambda = \frac{m\, G}{L}",
            r"n_1 = \frac{\ln \lambda}{\lambda - 1}, \quad n_1 = 1 \ \text{if} \ \lambda = 1",
            r"H_{OG} = H_G + \lambda H_L \quad \text{or} \ H_O \ \text{or} \ \frac{H_P}{n_1}",
            r"H_{OL} = \frac{H_{OG}}{\lambda}",
            r"H_E = H_{OG}\, n_1",
            r"N_{OG} = N\, n_1, \quad H_b = f_h\, N\, H_E",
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
    "mechanical/S-4109": {
        "group": "packed-columns",
        "slug": "s-4109-liquid-distributor",
        "featured_case": "S-4109-V1",
        "guidance": (
            "Use this to choose the holes of a pan or trough distributor. Check the lowest flow: the "
            "depth falls with the square of the load, and then small waves already give an uneven feed."
        ),
        "formulas_latex": [
            r"n = \left\lceil z_g \frac{\pi D^2}{4} \right\rceil \ \text{or} \ n = n_g",
            r"q = \frac{Q}{n} = K_o \frac{\pi d_o^2}{4} \sqrt{2\, g\, h}",
            r"h_t = h\, x_t^2",
            r"x_q = \sqrt{1 + \frac{y}{h_t}} - \sqrt{1 - \frac{y}{h_t}}",
            r"z = \frac{4\, n}{\pi D^2}, \quad u_l = \frac{4\, Q}{\pi D^2}",
        ],
    },
    "mechanical/S-4110": {
        "group": "packed-columns",
        "slug": "s-4110-structured-packing-pressure-drop",
        "featured_case": "S-4110-V1",
        "guidance": (
            "Use this to estimate the pressure loss of a packed bed of corrugated sheets, above all under "
            "vacuum. For random packing use mechanical/S-4102 or S-4103."
        ),
        "formulas_latex": [
            r"u_g = \frac{4 Q_g}{\pi D^2}, \quad u_l = \frac{4 Q_l}{\pi D^2}",
            r"\delta = \left( \frac{3 \mu_l u_l}{\rho_l a_p g \sin\theta} \right)^{1/3}, \quad h_L = a_p \delta",
            r"F_s = u_g \sqrt{\rho_g}",
            r"F_r = \left[ \frac{u_g}{(1 - h_L)\, \varepsilon \sin\theta} + \frac{u_l}{h_L\, \varepsilon \sin\theta} \right] \sqrt{\rho_g}",
            r"f = 0.44 \left( \frac{\sin 45^\circ}{\sin\theta} \right)^{1.2}",
            r"p_w = \frac{f F_r^2}{2 s}, \quad p_d = \frac{f}{2 s} \left( \frac{F_s}{\varepsilon \sin\theta} \right)^2",
            r"p_b = p_w H",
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
    "mechanical/S-5007": {
        "group": "mixing-agitators",
        "slug": "s-5007-gassed-agitator-power-flooding",
        "featured_case": "S-5007-V1",
        "guidance": (
            "Use this for fermenters, hydrogenation and oxidation tanks. Keep the speed clearly above the "
            "flooding speed; when the tank grows at the same gas per volume, the distance to flooding "
            "shrinks."
        ),
        "formulas_latex": [
            r"Fl = \frac{Q_g}{N D^3}, \quad Fr = \frac{N^2 D}{g}",
            r"Q_f = 30 \left( \frac{D}{T} \right)^{3.5} Fr\, N D^3, \quad x_f = \frac{Q_g}{Q_f}",
            r"N_f = \left[ \frac{Q_g\, g}{30\, (D/T)^{3.5} D^4} \right]^{1/3}",
            r"Q_c = 0.2 \left( \frac{D}{T} \right)^{0.5} Fr^{0.5}\, N D^3",
            r"N_c = \left[ \frac{Q_g \sqrt{g}}{0.2\, (D/T)^{0.5} D^{3.5}} \right]^{1/2}",
            r"P_0 = N_p \rho N^3 D^5",
            r"P_m = 0.706 \left( \frac{P_0^2 N D^3}{Q_g^{0.56}} \right)^{0.45} \le P_0 \quad (\mathrm{W},\ \mathrm{1/s},\ \mathrm{m},\ \mathrm{m^3/s})",
            r"\begin{gathered} P_c = (1 - 12.6\, Fl)\, P_0 \ (Fl < 0.035) \\ P_c = (0.62 - 1.85\, Fl)\, P_0 \ \text{(above)} \end{gathered}",
        ],
    },
    "mechanical/S-5008": {
        "group": "mixing-agitators",
        "slug": "s-5008-gas-liquid-mass-transfer",
        "featured_case": "S-5008-V1",
        "guidance": (
            "Use this for a first estimate of fermenters, aerated reactors and oxidation tanks. Take the "
            "power with gas. Give the content at saturation to get the oxygen that dissolves each hour, "
            "and compare it with what the process uses."
        ),
        "formulas_latex": [
            r"P_V = \frac{P_g}{V}, \quad v_s = \frac{4\, Q_g}{\pi T_k^2}, \quad q_v = \frac{Q_g}{V}",
            r"k_La = 0.026\, P_V^{0.4}\, v_s^{0.5} \quad \text{(water)}",
            r"k_La = 0.002\, P_V^{0.7}\, v_s^{0.2} \quad \text{(salt solution)}",
            r"k_h = 3600\, k_La",
            r"r_o = k_La\, (c_s - c_l), \quad W_o = r_o V, \quad e_o = \frac{W_o}{P_g}",
        ],
    },
    "mechanical/S-5009": {
        "group": "mixing-agitators",
        "slug": "s-5009-liquid-dispersion-drop-size",
        "featured_case": "S-5009-V1",
        "guidance": (
            "Use this for extraction, washing and suspension reactors to estimate the drops and their "
            "surface. For another scale keep the drop size by keeping the power per volume, see "
            "mechanical/S-5011."
        ),
        "formulas_latex": [
            r"We = \frac{\rho_c N^2 D^3}{\sigma}",
            r"d_{32} = 0.053\, D\, We^{-3/5}",
            r"d_1 = \frac{d_{32}}{2}, \quad d_2 = 2\, d_{32}",
            r"Re = \frac{\rho_c N D^2}{\mu_c}, \quad u_t = \pi N D",
            r"a = \frac{6\, \varphi}{d_{32}}",
            r"N_w = N \left( \frac{d_{32}}{d_w} \right)^{5/6}",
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
    "mechanical/S-5012": {
        "group": "mixing-agitators",
        "slug": "s-5012-agitation-intensity-scale",
        "featured_case": "S-5012-V1",
        "guidance": (
            "Use this to choose the speed of an agitator for blending when no test exists, or to compare "
            "two tanks. Levels 3 to 6 suit most process tanks. The power for the speed follows from "
            "mechanical/S-5001."
        ),
        "formulas_latex": [
            r"Q = N_Q\, N D^3, \quad v_b = \frac{4\, Q}{\pi T_k^2}, \quad N = N_g \ \text{if no speed is given}",
            r"S_a = \frac{v_b}{6\ \mathrm{ft/min}} = \frac{v_b}{1.8288\ \mathrm{m/min}}",
            r"N_1 = \frac{6\ \mathrm{ft/min} \cdot \pi T_k^2}{4\, N_Q D^3}, \quad N_g = S_g\, N_1",
        ],
    },
    "mechanical/S-5013": {
        "group": "mixing-agitators",
        "slug": "s-5013-agitator-proportions",
        "featured_case": "S-5013-V1",
        "guidance": (
            "Use this to lay out a new agitator before you calculate its power with mechanical/S-5001. "
            "The values are the usual proportions of one supplier for thin liquids in tanks with baffles."
        ),
        "formulas_latex": [
            r"D = x_D T_k, \quad x_H = \frac{H}{T_k}",
            r"C_b = 0.67\, D \ \text{(pitched)}, \quad 1.0\, D \ \text{(hydrofoil)}, \quad 0.3\, D \ \text{(radial)}",
            r"H_1 = x_1 T_k, \quad x_1 = 0.7 \ldots 1.3",
            r"n_i = 1 \ (H \le H_1), \quad 2 \ (H > H_1)",
            r"w_b = \frac{T_k}{12}, \quad s_b = \frac{w_b}{6}",
            r"N_p = 1.62 \ \text{(pitched)}, \quad 3.60 \ \text{(flat)}, \quad 4.75 \ \text{(disc)}",
            r"V = \frac{\pi T_k^2 H}{4}",
        ],
    },
    "mechanical/S-5014": {
        "group": "mixing-agitators",
        "slug": "s-5014-agitator-motor-shaft",
        "featured_case": "S-5014-V1",
        "guidance": (
            "Use this when the impeller power is known and you order the drive. Take the next larger "
            "standard motor and enter it as motor_power, because the torque of the motor and not that of "
            "the liquid sets the shaft."
        ),
        "formulas_latex": [
            r"P_v = P_k \ \text{or} \ \max(0.1\, P,\ 0.3\ \mathrm{kW})",
            r"P_n = \frac{P + P_v}{0.8} \ \text{(gearbox)}, \quad 1.05\, P + P_v \ \text{(direct)}",
            r"P_d = P_n - P - P_v, \quad P_m = f_s P_n",
            r"T = \frac{P}{2 \pi N}, \quad T_m = \frac{P_g}{2 \pi N}, \quad P_g = P_m \ \text{if not given}",
            r"T_s = 2.5\, T_m, \quad T_b = 1.5\, T_m \ \text{(light)}, \quad 2.5\, T_m \ \text{(heavy)}",
            r"d_s = \left( \frac{16\, T_s}{\pi \tau_s} \right)^{1/3}",
            r"F_b = \frac{T_b}{0.75\, D / 2}, \quad M_b = F_b\, l",
            r"d_b = \left( \frac{32 \sqrt{M_b^2 + T_b^2}}{\pi R_e} \right)^{1/3}, \quad d = \max(d_s,\, d_b)",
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
    "mechanical/S-5102": {
        "group": "mixing-agitators",
        "slug": "s-5102-jet-mixing-time",
        "featured_case": "S-5102-V1",
        "guidance": (
            "Use this for storage and blend tanks that are mixed by a pump instead of an agitator. Give "
            "the flow to get the time, or the time to get the flow. A nozzle that points slightly upwards "
            "across the tank gives the longest jet."
        ),
        "formulas_latex": [
            r"u_j = \frac{4\, Q}{\pi d_j^2}, \quad Q = Q_g \ \text{if no flow is given}",
            r"z_j = \min\left( \frac{H}{\sin \beta},\, \frac{T_k}{\cos \beta} \right)",
            r"\varphi = 9.34 \ (\beta > 15^\circ), \quad 13.8 \ (\beta \le 15^\circ)",
            r"t_m = \frac{\varphi\, T_k^2 H}{u_j\, d_j\, z_j}",
            r"Q_g = \frac{\pi\, \varphi\, T_k^2 H d_j}{4\, t_g\, z_j}",
            r"t_F = \frac{9\, T_k^2}{u_j\, d_j}",
            r"t_c = \frac{\pi T_k^2 H}{4\, Q}, \quad P_j = \frac{\rho\, Q\, u_j^2}{2}, \quad Re = \frac{\rho\, u_j d_j}{\mu}",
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
    "mechanical/S-6003": {
        "group": "cyclones",
        "slug": "s-6003-standard-cyclone-dimensions",
        "featured_case": "S-6003-V1",
        "guidance": (
            "Use this to get the full set of dimensions of a dust cyclone for a drawing. Start with the "
            "general purpose type; take a high efficiency type for fine dust and a high throughput type "
            "for coarse dust and little space."
        ),
        "formulas_latex": [
            r"D = \sqrt{\frac{Q}{z\, v_g\, x_a x_b}} \quad \text{or} \quad D = D_g",
            r"(a, b, D_e, S, L_b, L_c, D_d) = (x_a, x_b, x_e, x_S, x_L, x_c, x_d)\, D",
            r"v_i = \frac{Q}{z\, a\, b}",
            r"N_e = \frac{L_b + L_c / 2}{a}",
            r"d_{50} = \sqrt{\frac{9\, \mu\, b}{2 \pi N_e v_i (\rho_p - \rho_g)}}",
        ],
    },
    "mechanical/S-6005": {
        "group": "cyclones",
        "slug": "s-6005-hydrocyclone-cut-size",
        "featured_case": "S-6005-V1",
        "guidance": (
            "Use this to choose hydrocyclones for removing sand or for classifying ground ore. Several "
            "small cyclones give a finer cut than one large one. The number of cyclones is for the feed; "
            "add spare ones."
        ),
        "formulas_latex": [
            r"d_b = 2.84\, D^{0.66} \quad (\mathrm{\mu m},\ \mathrm{cm})",
            r"C_1 = \left( \frac{0.53 - C}{0.53} \right)^{-1.43}",
            r"C_2 = 3.27\, \Delta p^{-0.28} \quad (\mathrm{kPa})",
            r"C_3 = \sqrt{\frac{1650}{\rho_s - \rho_l}} \quad (\mathrm{kg/m^3})",
            r"d_{50} = d_b\, C_1 C_2 C_3",
            r"D: \ \text{from the same equations if} \ d_g \ \text{is given}",
            r"Q = 0.0094\, \sqrt{\Delta p}\, D^2 \quad (\mathrm{m^3/h},\ \mathrm{kPa},\ \mathrm{cm}), \quad n_z = \left\lceil \frac{Q_f}{Q} \right\rceil",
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
    "mechanical/S-6102": {
        "group": "settling-filtration",
        "slug": "s-6102-thickener-area",
        "featured_case": "S-6102-V1",
        "guidance": (
            "Use this with settling tests of your own slurry. Test several contents between feed and "
            "underflow, because the layer that settles too slowly for its load is often in between. For "
            "clean single grains mechanical/S-1007 estimates the velocities."
        ),
        "formulas_latex": [
            r"G_i = \frac{v_i}{1/C_i - 1/C_u}, \quad G_L = \min G_i",
            r"M_s = Q_f\, C_f",
            r"A = \frac{M_s}{x_a\, G_L}, \quad D = \sqrt{\frac{4 A}{\pi}}",
            r"a_u = \frac{A}{M_s}",
            r"Q_u = \frac{M_s}{C_u}, \quad Q_o = Q_f - Q_u, \quad u_o = \frac{Q_o}{A}",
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
    "mechanical/S-6202": {
        "group": "settling-filtration",
        "slug": "s-6202-filtration-test",
        "featured_case": "S-6202-V1",
        "guidance": (
            "Use this before mechanical/S-6201: filter a sample on a small leaf at constant pressure and "
            "note time and filtrate. Two tests at different pressures show whether more pressure will "
            "help."
        ),
        "formulas_latex": [
            r"y_i = \frac{t_i}{V_i}, \quad y = k_p V + b_p \ \text{(least squares)}",
            r"\alpha = \frac{2\, k_p\, A^2 \Delta p}{\mu\, c}",
            r"R_m = \frac{b_p\, A\, \Delta p}{\mu}",
            r"n = \frac{\ln (\alpha_2 / \alpha)}{\ln (\Delta p_2 / \Delta p)}",
        ],
    },
    "mechanical/S-6205": {
        "group": "settling-filtration",
        "slug": "s-6205-pulse-jet-bag-filter",
        "featured_case": "S-6205-V1",
        "guidance": (
            "Use this for a first size of a dust filter with pulse cleaning. The factor for the dust has "
            "the most influence, so ask for tests with your own dust before you buy."
        ),
        "formulas_latex": [
            r"\begin{gathered} v_e = 2.878\, A_m B\, T^{-0.2335} L^{-0.06021} \\ {} \cdot (0.7471 + 0.0853 \ln d_p) \end{gathered}",
            r"B = 1.0 \ \text{(nuisance)}, \quad 0.9 \ \text{(product)}, \quad 0.8 \ \text{(process gas)}",
            r"50 \le T \le 275\ {}^\circ\mathrm{F}, \quad 0.05 \le L \le 100\ \mathrm{gr/ft^3}",
            r"v_f = v_c \ \text{or} \ v_e, \quad A = \frac{Q_g}{v_f}, \quad W_d = c_d Q_g",
            r"A_b = \pi d_b l_b, \quad n_b = \left\lceil \frac{A}{A_b} \right\rceil, \quad v_a = \frac{Q_g}{n_b A_b}",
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
    "mechanical/S-6303": {
        "group": "particle-beds",
        "slug": "s-6303-fluidized-bed-velocity-range",
        "featured_case": "S-6303-V1",
        "guidance": (
            "Use this when the bed holds a mix of sizes, as in dryers, coolers and combustors. If there "
            "is no common velocity, sieve the feed or return the fines with a cyclone. For one size "
            "mechanical/S-6302 also gives the pressure loss."
        ),
        "formulas_latex": [
            r"Ar = \frac{\rho (\rho_p - \rho)\, g\, d^3}{\mu^2}",
            r"u_{mf}(d) = \frac{\mu}{\rho\, d} \left[ \sqrt{33.7^2 + 0.0408\, Ar} - 33.7 \right]",
            r"w(d) = \sqrt{\frac{4\, g\, d (\rho_p - \rho)}{3\, C_D\, \rho}}",
            r"u_1 = u_{mf}(d_2), \quad u_3 = u_{mf}(d_1)",
            r"u_2 = w(d_1), \quad w_2 = w(d_2), \quad x_u = \frac{u_2}{u_1}",
            r"x_1 = \frac{u}{u_1}, \quad x_2 = \frac{u}{u_2}, \quad A = \frac{Q}{u}",
        ],
    },
    "mechanical/S-6304": {
        "group": "particle-beds",
        "slug": "s-6304-adsorber-bed-size",
        "featured_case": "S-6304-V1",
        "guidance": (
            "Use this for gas and liquid dryers with molecular sieve or silica gel and for carbon beds. "
            "The capacity and the length of unused bed come from the maker of the adsorbent. A longer "
            "time on stream makes better use of the bed but needs more of it."
        ),
        "formulas_latex": [
            r"W = Q\, (c_1 - c_2)",
            r"D = \sqrt{\frac{4\, Q}{\pi\, u_g}} \ \text{or} \ D = D_g, \quad u = \frac{4\, Q}{\pi D^2}",
            r"H = \frac{W\, t_a}{q_u\, \rho_b} \cdot \frac{4}{\pi D^2} + L_u",
            r"M = \rho_b H\, \frac{\pi D^2}{4}, \quad x_b = \frac{W\, t_a}{q_u\, M}",
            r"t_c = \frac{H}{u}, \quad x_H = \frac{H}{D}",
            r"n_b = 1 + \left\lceil \frac{t_r}{t_a} \right\rceil",
        ],
    },
    "mechanical/S-6305": {
        "group": "particle-beds",
        "slug": "s-6305-catalyst-bed-support-balls",
        "featured_case": "S-6305-V1",
        "guidance": (
            "Use this to lay out the ball layers of a reactor, dryer or adsorber and to give the load to "
            "the designer of the grid. Take the pressure loss at the end of the run, from "
            "mechanical/S-6301 with a reserve."
        ),
        "formulas_latex": [
            r"n = \frac{\ln(d_b / d_p)}{\ln r_m} \quad \text{(rounded up)}",
            r"r = \left( \frac{d_b}{d_p} \right)^{1/n}, \quad d_t = r\, d_p",
            r"H_k = n h, \quad A = \frac{\pi D^2}{4}",
            r"m_b = \rho_b H A, \quad m_k = \rho_k H_k A",
            r"F_p = \Delta p\, A, \quad F = g (m_b + m_k) \pm F_p",
            r"q = \frac{F}{A}",
        ],
    },
    "mechanical/S-6306": {
        "group": "particle-beds",
        "slug": "s-6306-empty-bed-contact-time",
        "featured_case": "S-6306-V1",
        "guidance": (
            "Use this for water treatment with activated carbon, softeners and other ion exchangers. The "
            "contact time sets the volume, the flow per area sets the shape. Leave free height so that "
            "the bed can expand when it is washed."
        ),
        "formulas_latex": [
            r"V_b = \frac{Q\, t_e}{z}",
            r"D = \sqrt{\frac{4\, Q}{\pi z\, u_g}} \ \text{or} \ D = D_g, \quad u = \frac{4\, Q}{\pi z D^2}",
            r"H = \frac{4\, V_b}{\pi D^2}, \quad H_s = H (1 + x_f)",
            r"b_h = \frac{1}{t_e}",
            r"n_b = \frac{q_t\, x_q}{c_i}, \quad t_r = n_b\, t_e, \quad V_t = n_b V_b",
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
    "mechanical/S-7003": {
        "group": "surge-expansion-vessels",
        "slug": "s-7003-open-expansion-tank",
        "featured_case": "S-7003-V1",
        "guidance": (
            "Use this for heating and cooling circuits that are open to the air at their highest point, "
            "and for hot oil systems with a vented tank. For a closed tank under pressure use "
            "mechanical/S-7002."
        ),
        "formulas_latex": [
            r"e = \frac{\rho(t_1)}{\rho(t_2)} - 1 \ \text{(water)} \quad \text{or} \quad e = e_g",
            r"V_e = e\, V_s, \quad V_r = x_r V_s",
            r"V_t = \frac{V_e + V_r}{x_u}",
            r"\Delta h = \frac{V_e}{A}, \quad h_u = \frac{V_e + V_r}{A}",
        ],
    },
    "mechanical/S-7004": {
        "group": "surge-expansion-vessels",
        "slug": "s-7004-pump-suction-vessel",
        "featured_case": "S-7004-V1",
        "guidance": (
            "Use this for reflux drums, condensate tanks and day tanks that feed a pump. For a boiling "
            "liquid the pressure in the vessel does not help, and only the height counts. The last result "
            "shows how high the vessel must stand to make full use of its volume."
        ),
        "formulas_latex": [
            r"h_p = \max\left[ 0,\, H_r + H_m + h_f - \frac{p_s - p_v}{\rho\, g} - z \right]",
            r"h_{min} = \max(h_p,\, S)",
            r"V_w = Q\, t, \quad h_n = h_{min} + \frac{4\, V_w}{\pi D^2}",
            r"V_d = \frac{\pi D^2}{4}\, h_{min}",
            r"H_a = \frac{p_s - p_v}{\rho\, g} + z + h_{min} - h_f",
            r"z_{min} = \max\left[ 0,\, H_r + H_m + h_f - \frac{p_s - p_v}{\rho\, g} - S \right]",
        ],
    },
    "mechanical/S-7005": {
        "group": "surge-expansion-vessels",
        "slug": "s-7005-pulsation-bottle-volume",
        "featured_case": "S-7005-V1",
        "guidance": (
            "Use this to reserve space for the bottles before an acoustic study is made. The drum that "
            "catches liquid in front of the stage is in mechanical/S-2302."
        ),
        "formulas_latex": [
            r"V_s = \frac{\pi b^2 s}{4}",
            r"V_1,\ V_2 = 10 \ldots 30\, V_s \quad \text{(by service)}",
            r"L_1 = \frac{4 V_1}{\pi D^2}, \quad L_2 = \frac{4 V_2}{\pi D^2}",
            r"P_f = \min(7\,\%,\ 3\, r_p\,\%)",
            r"f = \frac{N z}{60}",
            r"P_1 = \frac{400 \sqrt{c / 350}}{\sqrt{p\, d_i f}}, \quad p_1 = P_1\, p",
        ],
    },
    "mechanical/S-7006": {
        "group": "surge-expansion-vessels",
        "slug": "s-7006-deaerator-steam-demand",
        "featured_case": "S-7006-V1",
        "guidance": (
            "Use this to size the steam line and the storage tank of a boiler feedwater deaerator. Enter "
            "absolute pressures. The most steam is needed when little condensate comes back and the "
            "make-up water is cold."
        ),
        "formulas_latex": [
            r"h_i = (1 - x_c)\, h(t_m) + x_c\, h(t_c) \quad \text{(IAPWS-IF97)}",
            r"W_v = x_v W",
            r"W_s = \frac{W h_l + W_v h_v - (W + W_v)\, h_i}{h_s - h_i}",
            r"W_m = (1 - x_c)(W + W_v - W_s), \quad W_c = x_c (W + W_v - W_s)",
            r"t_d = t_{sat}(p_d)",
            r"V_s = W\, t_s\, v_l, \quad V_t = \frac{V_s}{x_u}",
        ],
    },
    "mechanical/S-7009": {
        "group": "surge-expansion-vessels",
        "slug": "s-7009-batch-vessels",
        "featured_case": "S-7009-V1",
        "guidance": (
            "Use this for batch reactors, mixing vessels and day tanks. Give the size of the vessel to "
            "get the number, or the number to get the size. Count filling, emptying and cleaning in the "
            "idle time."
        ),
        "formulas_latex": [
            r"t_c = t_r + t_i, \quad V_w = \frac{V_d t_c}{t_o}",
            r"n = \left\lceil \frac{V_w}{x_f V_g} \right\rceil, \quad V = V_g",
            r"V = \frac{V_w}{n\, x_f} \quad \text{if} \ n = n_g \ \text{is given}",
            r"V_b = x_f V, \quad n_b = \frac{V_d}{V_b}",
            r"x_u = \frac{V_w}{n V_b}, \quad V_m = \frac{n V_b t_o}{t_c}, \quad \Delta t = \frac{t_c}{n}",
        ],
    },
    "mechanical/S-7010": {
        "group": "surge-expansion-vessels",
        "slug": "s-7010-liquid-seal-drum",
        "featured_case": "S-7010-V1",
        "guidance": (
            "Use this for water seals on vent lines, gas holders and flare headers and for vacuum legs. "
            "Give the largest vacuum as well if the line can cool down or empty, because then the liquid "
            "is sucked up into the leg."
        ),
        "formulas_latex": [
            r"H_s = \frac{p_s}{\rho\, g}",
            r"h_s = H_s \left( 1 - \frac{d^2}{D^2} \right), \quad y = H_s - h_s",
            r"H_v = \frac{p_v}{\rho\, g}, \quad x = H_v\, \frac{d^2}{D^2}",
            r"H_l = h_s + H_v \left( 1 - \frac{d^2}{D^2} \right)",
            r"D_{min} = d\, \sqrt{\frac{H_v}{h_s}} \ge d",
        ],
    },
}
