"""Catalog presentation of heat transfer and insulation (IDs H-1xxx to H-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

HEAT_GROUPS = {
    "heat-conduction": {
        "name": "Heat conduction",
        "name_zh": "导热",
        "description": (
            "Steady heat flow through plane walls, cylinders and spheres of several layers with films and "
            "contacts, conductivity that changes with temperature, walls with parallel paths, tapered "
            "supports, fasteners through insulation, and the highest temperature of plates, rods, tubes "
            "and spheres with a heat source."
        ),
    },
    "fins": {
        "name": "Fins",
        "name_zh": "肋片",
        "description": (
            "Temperature and heat flow of straight fins and pins with four conditions at the tip, whether "
            "a fin pays and how long it should be, finned surfaces with their overall efficiency, and "
            "rods between two temperatures."
        ),
    },
    "building-thermal-gb": {
        "name": "Building envelope (GB 50176)",
        "name_zh": "建筑热工（国标）",
        "description": (
            "Thermal resistance, heat transfer coefficient, thermal bridges and thermal inertia of walls "
            "and roofs, sol-air temperature, the least resistance of walls, roofs, floors and basement "
            "walls, and the checks against condensation on the surface and inside the wall, to GB "
            "50176-2016."
        ),
    },
}

HEAT_SYMBOLS = {
    "t_b4": r"t_{b4}",
    "t_b5": r"t_{b5}",
    "t_b6": r"t_{b6}",
    "t_b7": r"t_{b7}",
    "t_si": r"t_{si}",
    "t_so": r"t_{so}",
    "t_mc": r"t_{mc}",
    "Δt_k": r"\Delta t_k",
    "Bi": r"Bi",
    "ΔK": r"\Delta K",
    "t_se": r"t_{se}",
    "Δt_w": r"\Delta t_w",
    "P_s3": r"P_{s3}",
    "P_s4": r"P_{s4}",
    "P_s5": r"P_{s5}",
    "P_s6": r"P_{s6}",
    "P_s7": r"P_{s7}",
    "P_sc": r"P_{sc}",
}

HEAT = {
    "mechanical/H-1001": {
        "group": "heat-conduction",
        "slug": "h-1001-plane-wall-heat-flow",
        "featured_case": "H-1001-V1",
        "guidance": (
            "Use this for walls of ovens, boilers, cold rooms and tanks that are flat or nearly so. For "
            "pipes take mechanical/H-1002. With thermal bridges between the layers see mechanical/H-1005."
        ),
        "formulas_latex": [
            r"R_w = \sum \left( \frac{d_i}{k_i} + r_i \right)",
            r"R_t = \frac{1}{h_1} + R_w + \frac{1}{h_2}",
            r"q_A = \frac{t_1 - t_2}{R_t}, \quad Q = q_A A, \quad U = \frac{1}{R_t}",
            r"t_{s1} = t_1 - \frac{q_A}{h_1}, \quad t_{s2} = t_2 + \frac{q_A}{h_2}",
            r"t_{bi} = t_{s1} - q_A \left[ \sum_{j < i} \left( \frac{d_j}{k_j} + r_j \right) + \frac{d_i}{k_i} \right]",
        ],
    },
    "mechanical/H-1002": {
        "group": "heat-conduction",
        "slug": "h-1002-cylinder-wall-heat-flow",
        "featured_case": "H-1002-V1",
        "guidance": (
            "Use this for lined tubes, cables and drums with any layers and films. A pipe with insulation "
            "in air, with the outer coefficient worked out, is in mechanical/P-801."
        ),
        "formulas_latex": [
            r"r_{i+1} = r_i + d_i, \quad r_1 = \frac{D_i}{2}",
            r"R_i = \frac{\ln (r_{i+1} / r_i)}{2 \pi k_i L}, \quad A(r) = 2 \pi r L",
            r"R_t = \frac{1}{h_i A(r_1)} + \sum \left( R_i + \frac{r_{ci}}{A(r_{i+1})} \right) + \frac{1}{h_o A(D_o / 2)}",
            r"Q = \frac{t_i - t_o}{R_t}, \quad q_l = \frac{Q}{L}",
            r"U_i = \frac{1}{R_t A(r_1)}, \quad U_o = \frac{1}{R_t A(D_o / 2)}, \quad q_o = \frac{Q}{A(D_o / 2)}",
            r"t_{si} = t_i - \frac{Q}{h_i A(r_1)}, \quad t_{so} = t_o + \frac{Q}{h_o A(D_o / 2)}",
        ],
    },
    "mechanical/H-1003": {
        "group": "heat-conduction",
        "slug": "h-1003-spherical-shell-heat-flow",
        "featured_case": "H-1003-V1",
        "guidance": (
            "Use this for spherical tanks and vessels and as an estimate for hemispherical heads. The "
            "boil-off of a cold tank follows from the heat flow and the latent heat."
        ),
        "formulas_latex": [
            r"r_{i+1} = r_i + d_i, \quad r_1 = \frac{D_i}{2}",
            r"R_i = \frac{1 / r_i - 1 / r_{i+1}}{4 \pi k_i}, \quad A(r) = 4 \pi r^2",
            r"R_t = \frac{1}{h_i A(r_1)} + \sum \left( R_i + \frac{r_{ci}}{A(r_{i+1})} \right) + \frac{1}{h_o A(D_o / 2)}",
            r"Q = \frac{t_i - t_o}{R_t}",
            r"U_i = \frac{1}{R_t A(r_1)}, \quad U_o = \frac{1}{R_t A(D_o / 2)}, \quad q_o = \frac{Q}{A(D_o / 2)}",
            r"t_{si} = t_i - \frac{Q}{h_i A(r_1)}, \quad t_{so} = t_o + \frac{Q}{h_o A(D_o / 2)}",
        ],
    },
    "mechanical/H-1004": {
        "group": "heat-conduction",
        "slug": "h-1004-variable-conductivity",
        "featured_case": "H-1004-V1",
        "guidance": (
            "Use this for refractories and insulation over a wide range of temperature. With one mean "
            "conductivity the heat flow of mechanical/H-1001 is the same, but the temperature inside is "
            "not."
        ),
        "formulas_latex": [
            r"k(t) = k_0 + k_a t + k_b t^2",
            r"k_m = k_0 + \frac{k_a (t_1 + t_2)}{2} + \frac{k_b (t_1^2 + t_1 t_2 + t_2^2)}{3}",
            r"Q = k_m S_c (t_1 - t_2)",
            r"\begin{gathered} S_c = \frac{A}{d} \quad \text{(plane)} \\ S_c = \frac{2 \pi L}{\ln (r_2 / r_1)} \quad \text{(cylinder)} \\ S_c = \frac{4 \pi r_1 r_2}{r_2 - r_1} \quad \text{(sphere)} \end{gathered}",
            r"\int_{t_m}^{t_1} k\, \mathrm{d}t = f_m k_m (t_1 - t_2)",
            r"\begin{gathered} f_m = \frac{1}{2} \quad \text{(plane)} \\ f_m = \frac{\ln (r_m / r_1)}{\ln (r_2 / r_1)} \quad \text{(cylinder)} \\ f_m = \frac{r_2}{r_1 + r_2} \quad \text{(sphere)}, \quad r_m = \frac{r_1 + r_2}{2} \end{gathered}",
        ],
    },
    "mechanical/H-1005": {
        "group": "heat-conduction",
        "slug": "h-1005-parallel-heat-paths",
        "featured_case": "H-1005-V1",
        "guidance": (
            "Use this for frame walls, hollow blocks and other walls with two or three materials side by "
            "side. For Chinese buildings mechanical/H-7002 follows the code. Metal through insulation is "
            "in mechanical/H-1007."
        ),
        "formulas_latex": [
            r"f_a = 1 - f_b - f_c",
            r"R_p = R_1 + \sum \frac{d_i}{k_{ip}} + R_2 \quad \text{for each path } p",
            r"\frac{1}{R_u} = \sum \frac{f_p}{R_p}",
            r"R_l = R_1 + \sum \frac{d_i}{\sum f_p k_{ip}} + R_2",
            r"R_m = \frac{R_u + R_l}{2}, \quad e_m = \frac{R_u - R_l}{2 R_m}, \quad U_m = \frac{1}{R_m}",
            r"x_b = R_u \left( \frac{f_b}{R_b} + \frac{f_c}{R_c} \right), \quad q_A = \Delta t\, U_m",
        ],
    },
    "mechanical/H-1006": {
        "group": "heat-conduction",
        "slug": "h-1006-tapered-strut-heat-flow",
        "featured_case": "H-1006-V1",
        "guidance": (
            "Use this for the legs, hangers and straps of cold or hot equipment. If the sides are not "
            "insulated use mechanical/H-1306. For several bolts through insulation see mechanical/H-1007."
        ),
        "formulas_latex": [
            r"A_e = \sqrt{A_1 A_2} \ \text{(diameter)}, \quad A_e = \frac{A_2 - A_1}{\ln (A_2 / A_1)} \ \text{(area)}",
            r"R_s = \frac{L}{k A_e}, \quad Q_1 = \frac{t_1 - t_2}{R_s}, \quad Q = n Q_1",
            r"q_m = \frac{Q_1}{\min (A_1, A_2)}",
            r"t_m = t_1 - f_m (t_1 - t_2)",
            r"\begin{gathered} f_m = \frac{\sqrt{A_2}}{\sqrt{A_1} + \sqrt{A_2}} \quad \text{(diameter)} \\ f_m = \frac{\ln [(A_1 + A_2) / (2 A_1)]}{\ln (A_2 / A_1)} \quad \text{(area)} \end{gathered}",
        ],
    },
    "mechanical/H-1007": {
        "group": "heat-conduction",
        "slug": "h-1007-fasteners-through-insulation",
        "featured_case": "H-1007-V1",
        "guidance": (
            "Use this for the pins, bolts and spacers that hold cladding or insulation. Look at the added "
            "share: a few steel pins can cost a third of the insulation. Then add thickness or take "
            "stainless steel or plastic."
        ),
        "formulas_latex": [
            r"f = f_f \quad \text{or} \quad f = \frac{n_f \pi d_f^2}{4}",
            r"k_e = k_i (1 - f) + k_f f",
            r"U_0 = \frac{1}{R_1 + d / k_i + R_2}, \quad U = \frac{1}{R_1 + d / k_e + R_2}",
            r"x_f = \frac{U}{U_0} - 1, \quad \chi = \frac{U - U_0}{n_f}",
            r"d_e = \frac{d\, k_e}{k_i}, \quad q_A = U \Delta t",
        ],
    },
    "mechanical/H-1101": {
        "group": "heat-conduction",
        "slug": "h-1101-plate-heat-source",
        "featured_case": "H-1101-V1",
        "guidance": (
            "Use this for resistance plates, setting concrete, stored goods and moist bales. If one face "
            "is insulated the rise is four times as high. With two different coolants use "
            "mechanical/H-1105."
        ),
        "formulas_latex": [
            r"L_c = \frac{L}{2} \ \text{(both)}, \quad L_c = L \ \text{(one)}",
            r"q_A = q_v L_c",
            r"\Delta t_h = \frac{q_A}{h}, \quad t_s = t_f + \Delta t_h",
            r"\Delta t_k = \frac{q_v L_c^2}{2 k}, \quad t_m = t_s + \Delta t_k",
            r"t_x = t_s + \frac{q_v (L_c x - x^2 / 2)}{k}",
            r"q_l = \frac{t_l - t_f}{L_c / h + L_c^2 / (2 k)}",
        ],
    },
    "mechanical/H-1102": {
        "group": "heat-conduction",
        "slug": "h-1102-rod-tube-heat-source",
        "featured_case": "H-1102-V1",
        "guidance": (
            "Use this for heater rods, busbars and fuel elements. For a bare wire with the current given, "
            "take the heat I²R per volume. A solid rod needs no inner diameter."
        ),
        "formulas_latex": [
            r"q_l = \frac{q_v \pi (D_o^2 - D_i^2)}{4}, \quad q_A = \frac{q_l}{\pi D_s}, \quad D_s \ \text{the cooled diameter}",
            r"\Delta t_h = \frac{q_A}{h}, \quad t_s = t_f + \Delta t_h",
            r"\begin{gathered} G_c(r) = \frac{r_o^2 - r^2}{4} - \frac{r_i^2}{2} \ln \frac{r_o}{r} \quad \text{(cooled outside)} \\ G_c(r) = \frac{r_o^2}{2} \ln \frac{r}{r_i} - \frac{r^2 - r_i^2}{4} \quad \text{(cooled inside)} \end{gathered}",
            r"t_x = t_s + \frac{q_v G_c(D_x / 2)}{k}",
            r"t_m = t_s + \Delta t_k, \quad \Delta t_k = \frac{q_v G_c(r_m)}{k}, \quad r_m \ \text{the insulated radius or the axis}",
            r"q_m = \frac{q_v (t_l - t_f)}{t_m - t_f}",
        ],
    },
    "mechanical/H-1103": {
        "group": "heat-conduction",
        "slug": "h-1103-sphere-heat-source",
        "featured_case": "H-1103-V1",
        "guidance": (
            "Use this for heaps, single grains and stored goods that heat themselves, and to see how "
            "large a pile may be. For flat stores use mechanical/H-1101."
        ),
        "formulas_latex": [
            r"r_o = \frac{D_o}{2}, \quad Q = q_v \frac{4 \pi r_o^3}{3}, \quad q_A = \frac{q_v r_o}{3}",
            r"\Delta t_h = \frac{q_A}{h}, \quad t_s = t_f + \Delta t_h",
            r"\Delta t_k = \frac{q_v r_o^2}{6 k}, \quad t_m = t_s + \Delta t_k",
            r"t_x = t_s + \frac{q_v [r_o^2 - (D_x / 2)^2]}{6 k}",
            r"q_m = \frac{q_v (t_l - t_f)}{\Delta t_h + \Delta t_k}",
            r"D_m = 2 r: \quad q_v \left( \frac{r^2}{6 k} + \frac{r}{3 h} \right) = t_l - t_f",
        ],
    },
    "mechanical/H-1105": {
        "group": "heat-conduction",
        "slug": "h-1105-plate-two-coolants",
        "featured_case": "H-1105-V1",
        "guidance": (
            "Use this when the two faces of a heated plate see different fluids or coefficients. If the "
            "hottest plane lies at a face, heat also passes from one fluid to the other. For equal sides "
            "use mechanical/H-1101."
        ),
        "formulas_latex": [
            r"q_g = q_v L",
            r"q_1 = \frac{t_2 - t_1 + q_g L / (2 k) + q_g / h_2}{1 / h_1 + L / k + 1 / h_2}, \quad q_2 = q_g - q_1",
            r"t_{s1} = t_1 + \frac{q_1}{h_1}, \quad t_{s2} = t_2 + \frac{q_2}{h_2}",
            r"x_m = \frac{q_1}{q_v}, \quad 0 \le x_m \le L",
            r"t_m = t_{s1} + \frac{q_1 x_m}{k} - \frac{q_v x_m^2}{2 k}",
        ],
    },
    "mechanical/H-1301": {
        "group": "fins",
        "slug": "h-1301-straight-fin",
        "featured_case": "H-1301-V1",
        "guidance": (
            "Use this for one fin or pin of constant section. The efficiency goes into mechanical/H-1303 "
            "for a whole surface. Round fins on tubes are in mechanical/V-6102."
        ),
        "formulas_latex": [
            r"\begin{gathered} A_c = d\, b, \quad P = 2 (d + b) \quad \text{(plate)} \\ A_c = \frac{\pi D^2}{4}, \quad P = \pi D \quad \text{(pin)} \\ A_c = A_s, \quad P = P_s \quad \text{(other)} \end{gathered}",
            r"m = \sqrt{\frac{h P}{k A_c}}, \quad N_L = m L, \quad M = \sqrt{h P k A_c}, \quad \theta = t - t_f",
            r"\frac{\theta}{\theta_0} = \frac{\cosh m (L - x) + \beta \sinh m (L - x)}{\cosh N_L + \beta \sinh N_L}, \quad \beta = \frac{h_L}{m k}, \ 0 \ \text{for an insulated tip}",
            r"\begin{gathered} \theta = \frac{\theta_L \sinh m x + \theta_0 \sinh m (L - x)}{\sinh N_L} \quad \text{(tip held at } t_L \text{)} \\ \theta = \theta_0 e^{-m x} \quad \text{(infinite)} \end{gathered}",
            r"Q = M \theta_0 \frac{\beta + \tanh N_L}{1 + \beta \tanh N_L} \quad \text{(insulated, convective)}",
            r"Q = M \frac{\theta_0 \cosh N_L - \theta_L}{\sinh N_L} \ \text{(held)}, \quad Q = M \theta_0 \ \text{(infinite)}",
            r"\begin{gathered} \eta_f = \frac{Q}{(h P L + h_L A_c) \theta_0}, \quad \varepsilon_f = \frac{Q}{h A_c \theta_0} \\ R_f = \frac{\theta_0}{Q}, \quad Bi = \frac{h A_c}{P k} \end{gathered}",
        ],
    },
    "mechanical/H-1302": {
        "group": "fins",
        "slug": "h-1302-fin-effectiveness",
        "featured_case": "H-1302-V1",
        "guidance": (
            "Use this before a fin is chosen: it shows whether a fin pays, how long is still useful and "
            "what conductivity is needed. The temperatures along the fin are in mechanical/H-1301."
        ),
        "formulas_latex": [
            r"\begin{gathered} A_c = d\, b, \quad P = 2 (d + b) \quad \text{(plate)} \\ A_c = \frac{\pi D^2}{4}, \quad P = \pi D \quad \text{(pin)} \\ A_c = A_s, \quad P = P_s \quad \text{(other)} \end{gathered}",
            r"m = \sqrt{\frac{h P}{k A_c}}, \quad N_L = m L, \quad \beta = \frac{h}{m k}",
            r"\varepsilon_m = \sqrt{\frac{k P}{h A_c}}",
            r"\varepsilon_f = \varepsilon_m \frac{\beta + \tanh N_L}{1 + \beta \tanh N_L}, \quad s_f = \frac{\varepsilon_f}{\varepsilon_m}",
            r"L_u = \frac{\operatorname{artanh} s}{m}",
            r"\eta_f = \frac{\varepsilon_f A_c}{P L + A_c}, \quad k_t = \frac{\varepsilon_t^2 h A_c}{P}, \quad Bi = \frac{h A_c}{P k}",
        ],
    },
    "mechanical/H-1303": {
        "group": "fins",
        "slug": "h-1303-finned-surface",
        "featured_case": "H-1303-V1",
        "guidance": (
            "Use this for finned tubes, heat sinks and air coolers once the areas and the fin efficiency "
            "are known. Compare the resistances: fins belong on the side with the larger one."
        ),
        "formulas_latex": [
            r"\eta_e = \eta_f \quad \text{or} \quad \eta_e = \frac{\tanh (m L_c)}{m L_c}, \quad m = \sqrt{\frac{2 h_f}{k d}}, \quad L_c = L + \frac{d}{2}",
            r"\eta_o = \frac{h_b A_b + \eta_e h_f A_f}{h_b A_b + h_f A_f}",
            r"R_o = \frac{1}{h_b A_b + \eta_e h_f A_f}, \quad R_t = R_i + R_o",
            r"Q = \frac{t_i - t_o}{R_t}, \quad t_r = t_o + Q R_o, \quad x_f = \eta_e h_f A_f R_o",
            r"Q_0 = \frac{t_i - t_o}{R_i + 1 / (h_0 A_0)}, \quad g = \frac{Q}{Q_0}",
        ],
    },
    "mechanical/H-1306": {
        "group": "fins",
        "slug": "h-1306-rod-between-temperatures",
        "featured_case": "H-1306-V1",
        "guidance": (
            "Use this for supports, stay rods and lines between two parts of different temperature in air "
            "or gas. If the sides are insulated, or the area changes, use mechanical/H-1006."
        ),
        "formulas_latex": [
            r"\begin{gathered} A_c = d\, b, \quad P = 2 (d + b) \quad \text{(plate)} \\ A_c = \frac{\pi D^2}{4}, \quad P = \pi D \quad \text{(pin)} \\ A_c = A_s, \quad P = P_s \quad \text{(other)} \end{gathered}",
            r"m = \sqrt{\frac{h P}{k A_c}}, \quad N_L = m L, \quad M = \sqrt{h P k A_c}, \quad \theta = t - t_f",
            r"\theta(x) = \frac{\theta_1 \sinh m (L - x) + \theta_2 \sinh m x}{\sinh N_L}",
            r"Q_1 = M \frac{\theta_1 \cosh N_L - \theta_2}{\sinh N_L}, \quad Q_2 = M \frac{\theta_2 \cosh N_L - \theta_1}{\sinh N_L}",
            r"Q_f = Q_1 + Q_2, \quad Q_k = \frac{k A_c (t_1 - t_2)}{L}",
            r"x_e: \ \theta_1 \cosh m (L - x_e) = \theta_2 \cosh m x_e, \ \text{else the end closer to } t_f, \ \text{or } \theta = 0",
            r"Bi = \frac{h A_c}{P k}",
        ],
    },
    "mechanical/H-7001": {
        "group": "building-thermal-gb",
        "slug": "h-7001-wall-transmittance-gb",
        "featured_case": "H-7001-V1",
        "guidance": (
            "Use this for the flat part of a wall or roof. Then add the bridges with mechanical/H-7003. "
            "The allowed coefficient comes from the energy code of the climate zone and is given as an "
            "input."
        ),
        "formulas_latex": [
            r"R = \sum \frac{d_i}{a_i k_i} + R_a",
            r"R_0 = R_i + R + R_e, \quad K = \frac{1}{R_0}",
            r"R_q = \frac{1}{K_q} - R_i - R_e",
            r"d_q = d_s + (R_q - R)\, a_s k_s \ge 0 \quad \text{for the layer } s = i_s",
        ],
    },
    "mechanical/H-7002": {
        "group": "building-thermal-gb",
        "slug": "h-7002-mixed-wall-gb",
        "featured_case": "H-7002-V1",
        "guidance": (
            "Use this for hollow blocks and walls with studs whose parts do not differ much. When the "
            "resistances of the parts differ by more than 1.5 times, the code asks for a mean coefficient "
            "from the linear bridges: mechanical/H-7003."
        ),
        "formulas_latex": [
            r"R_p = \sum \frac{d_i}{k_{ip}} \ (p = a, b, c), \quad x_R = \max \left( \frac{R_p}{R_{p+1}}, \frac{R_{p+1}}{R_p} \right)",
            r"\frac{1}{R_u} = \sum \frac{f_p}{R_i + R_p + R_e}",
            r"R_l = R_i + \sum \frac{d_i}{\sum f_p k_{ip}} + R_e",
            r"R_m = \frac{R_u + R_l}{2} - (R_i + R_e) \quad \text{for } x_R \le 1.5",
            r"R_m = \frac{1}{K_g} - (R_i + R_e) \quad \text{for } x_R > 1.5",
            r"R_0 = R_i + R_m + R_e, \quad K_m = \frac{1}{R_0}",
        ],
    },
    "mechanical/H-7003": {
        "group": "building-thermal-gb",
        "slug": "h-7003-mean-transmittance-gb",
        "featured_case": "H-7003-V1",
        "guidance": (
            "Use this for one wall unit with its window edges, corners, slabs and columns. The linear "
            "coefficients come from a two-dimensional calculation or a catalogue of details. Check the "
            "coldest spot with mechanical/H-7301."
        ),
        "formulas_latex": [
            r"\Delta K = \frac{\sum \psi_j l_j}{A}",
            r"K_m = K + \Delta K, \quad R_m = \frac{1}{K_m}",
            r"x_b = \frac{\Delta K}{K_m}",
            r"Q = K_m A (t_i - t_e)",
        ],
    },
    "mechanical/H-7005": {
        "group": "building-thermal-gb",
        "slug": "h-7005-thermal-inertia-gb",
        "featured_case": "H-7005-V1",
        "guidance": (
            "Use this to judge how strongly a wall damps the daily swing of the temperature, and to "
            "choose the outdoor design temperature of clause 3.2.2. The resistance alone is in "
            "mechanical/H-7001."
        ),
        "formulas_latex": [
            r"S_i = \sqrt{\frac{2 \pi\, a_i k_i c_i \rho_i}{3.6\, T}}",
            r"D_i = R_i S_i, \quad R_i = \frac{d_i}{a_i k_i}",
            r"D = \sum D_i, \quad R = \sum R_i",
            r"C_A = \sum c_i \rho_i d_i",
        ],
    },
    "mechanical/H-7006": {
        "group": "building-thermal-gb",
        "slug": "h-7006-sol-air-temperature-gb",
        "featured_case": "H-7006-V1",
        "guidance": (
            "Use this for the outer side of a sunlit wall or roof in summer. A light colour lowers it "
            "much. With the coefficient from mechanical/H-7001 it gives the steady heat gain, without the "
            "damping by mass."
        ),
        "formulas_latex": [
            r"\Delta t_s = \frac{\rho_s I}{\alpha_e}",
            r"t_{se} = t_e + \Delta t_s",
            r"q_A = K (t_{se} - t_i), \quad q_s = K \Delta t_s",
        ],
    },
    "mechanical/H-7101": {
        "group": "building-thermal-gb",
        "slug": "h-7101-minimum-resistance-gb",
        "featured_case": "H-7101-V1",
        "guidance": (
            "Use this for heated buildings in cold regions, also for storerooms and unheated edges where "
            "the energy code does not decide. Compare with the resistance from mechanical/H-7001."
        ),
        "formulas_latex": [
            r"\begin{gathered} \Delta t_w = 3\ \text{K (wall)}, \ 4\ \text{K (roof) for comfort} \\ \Delta t_w = t_i - t_d \ \text{for condensation} \end{gathered}",
            r"R_n = \frac{(t_i - t_e) R_i}{\Delta t_w} - (R_i + R_e) \ge 0",
            r"\begin{gathered} \varepsilon_1 = 1.0\ (\rho \ge 1200), \ 1.2\ (\rho \ge 800) \\ \varepsilon_1 = 1.3\ (\rho \ge 500), \ 1.4\ \text{(below)} \end{gathered}",
            r"\begin{gathered} \varepsilon_2 = 1.0\ \text{(outdoor)}, \ 0.8\ \text{(unheated with windows)} \\ \varepsilon_2 = 0.5\ \text{(unheated without windows)} \end{gathered}",
            r"R_w = \varepsilon_1 \varepsilon_2 R_n, \quad K_x = \frac{1}{R_i + R_w + R_e}, \quad u = \frac{R_w}{R}",
            r"\theta_i = t_i - \frac{R_i (t_i - t_e)}{R_i + R + R_e}",
        ],
    },
    "mechanical/H-7102": {
        "group": "building-thermal-gb",
        "slug": "h-7102-ground-basement-resistance-gb",
        "featured_case": "H-7102-V1",
        "guidance": (
            "Use this for floors on the ground and basement walls next to soil. The temperature of the "
            "soil is an input: clause 3.2 of the code or a measurement gives it. Outer walls are in "
            "mechanical/H-7101."
        ),
        "formulas_latex": [
            r"\begin{gathered} \Delta t_g = 2\ \text{K (ground)}, \ 4\ \text{K (basement wall) for comfort} \\ \Delta t_g = t_i - t_d \ \text{for condensation} \end{gathered}",
            r"\theta_g = t_i - \Delta t_g, \ \text{not below } \theta_e",
            r"R_g = \frac{(\theta_g - \theta_e) R_i}{\Delta t_g} \ge 0, \quad u = \frac{R_g}{R}",
            r"\theta_i = \frac{t_i R + \theta_e R_i}{R + R_i}",
        ],
    },
    "mechanical/H-7301": {
        "group": "building-thermal-gb",
        "slug": "h-7301-surface-condensation-gb",
        "featured_case": "H-7301-V1",
        "guidance": (
            "Use this for the flat wall, and with a temperature from a two-dimensional calculation for a "
            "corner or a bridge. Above 80 % humidity at the surface mould can grow even without drops."
        ),
        "formulas_latex": [
            r"\theta_i = t_i - \frac{R_i (t_i - t_e)}{R_i + R + R_e} \quad \text{or} \quad \theta_i = \theta_b",
            r"p_s(t_d) = \varphi_i\, p_s(t_i)",
            r"\Delta t_d = \theta_i - t_d \ge 0",
            r"\varphi_m = \frac{p_s(\theta_i)}{p_s(t_i)} \le 1, \quad \varphi_s = \frac{\varphi_i\, p_s(t_i)}{p_s(\theta_i)}",
            r"R_d = \frac{R_i (t_i - t_e)}{t_i - t_d} - (R_i + R_e) \ge 0",
        ],
    },
    "mechanical/H-7302": {
        "group": "building-thermal-gb",
        "slug": "h-7302-vapor-pressure-profile-gb",
        "featured_case": "H-7302-V1",
        "guidance": (
            "Use this to see where the vapour pressure in a wall passes the saturation pressure. If it "
            "does behind the insulation, go on with mechanical/H-7303. The order of the layers matters: "
            "tight inside, open outside."
        ),
        "formulas_latex": [
            r"H_i = \frac{d_i}{\mu_i}, \quad H_0 = \sum H_i",
            r"P_i = \varphi_i\, p_s(t_i), \quad P_e = \varphi_e\, p_s(t_e), \quad g_v = \frac{P_i - P_e}{H_0}",
            r"P_m = P_i - (P_i - P_e) \frac{\sum_{j \le m} H_j}{H_0} \quad \text{behind layer } m",
            r"\theta_m = t_i - (t_i - t_e) \frac{R_i + \sum_{j \le m} R_j}{R_0}, \quad P_{sm} = p_s(\theta_m)",
            r"x_w = \max \frac{P_m}{P_{sm}}",
        ],
    },
    "mechanical/H-7303": {
        "group": "building-thermal-gb",
        "slug": "h-7303-interstitial-condensation-gb",
        "featured_case": "H-7303-V1",
        "guidance": (
            "Use this after mechanical/H-7302 has shown condensation. If the resistance to vapour on the "
            "warm side is too small, add a vapour barrier there or put the insulation outside."
        ),
        "formulas_latex": [
            r"\theta_c = t_i - \frac{(t_i - t_e)(R_i + R_{ci})}{R_0}, \quad P_{sc} = p_s(\theta_c)",
            r"H_i = \sum_{j \le n_s} \frac{d_j}{\mu_j}, \ H_e \ \text{the rest}; \quad P_c = P_i - \frac{(P_i - P_e) H_i}{H_i + H_e}",
            r"H_q = \frac{P_i - P_{sc}}{\dfrac{1000\, \rho_0 d_s \Delta w}{24 Z} + \dfrac{P_{sc} - P_e}{H_e}} \ \text{for } P_c > P_{sc}, \ \text{else } 0",
            r"m_c = \frac{24 Z}{1000} \left( \frac{P_i - P_{sc}}{H_i} - \frac{P_{sc} - P_e}{H_e} \right) \ge 0",
            r"w_c = \frac{m_c}{\rho_0 d_s}, \quad u = \frac{w_c}{\Delta w}",
        ],
    },
}
