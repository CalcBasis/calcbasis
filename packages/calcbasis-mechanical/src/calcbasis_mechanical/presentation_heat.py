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
    "transient-heating": {
        "name": "Transient heating and cooling",
        "name_zh": "非稳态导热",
        "description": (
            "Warming and cooling of bodies with one temperature under a heater, radiation or changing "
            "surroundings, plates, cylinders, spheres and short bodies by series, the time to a wanted "
            "temperature and the heat exchanged, thick bodies after a sudden change, contact of two "
            "bodies, and temperature waves in walls and in the ground."
        ),
    },
    "freezing-heat-storage": {
        "name": "Freezing, melting and heat storage",
        "name_zh": "冻结、融化与蓄热",
        "description": (
            "Growth of frozen and melted layers on plates, tubes and spheres by the quasi-steady and the "
            "exact solution, freezing time of food by the Plank equation, and stores for sensible heat "
            "with their standing loss."
        ),
    },
    "thermal-radiation": {
        "name": "Thermal radiation",
        "name_zh": "热辐射",
        "description": (
            "Black radiation and its share in a band of wavelengths, view factors of rectangles, discs "
            "and long strips, exchange in enclosures of grey surfaces, reradiating walls, radiation "
            "shields, the coefficient for radiation with convection, surfaces in the sun and the "
            "temperature of a clear sky."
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
    "t_2l": r"t_{2l}",
    "Ste": r"Ste",
    "λ_m": r"\lambda_m",
    "λ_h": r"\lambda_h",
    "t_s3": r"t_{s3}",
    "t_s4": r"t_{s4}",
    "t_s5": r"t_{s5}",
    "t_s6": r"t_{s6}",
    "t_s7": r"t_{s7}",
    "t_s8": r"t_{s8}",
    "t_s9": r"t_{s9}",
    "t_s10": r"t_{s10}",
    "F_12": r"F_{12}",
    "F_21": r"F_{21}",
    "F_1r": r"F_{1r}",
    "S_12": r"S_{12}",
    "F_1w": r"F_{1w}",
    "F_2w": r"F_{2w}",
    "F_w1": r"F_{w1}",
    "F_w2": r"F_{w2}",
    "F_ww": r"F_{ww}",
    "x_1a": r"x_{1a}",
    "y_1a": r"y_{1a}",
    "x_1b": r"x_{1b}",
    "y_1b": r"y_{1b}",
    "x_2a": r"x_{2a}",
    "y_2a": r"y_{2a}",
    "x_2b": r"x_{2b}",
    "y_2b": r"y_{2b}",
    "L_p1": r"L_{p1}",
    "L_p2": r"L_{p2}",
    "Δt_o": r"\Delta t_o",
    "ε_k": r"\varepsilon_k",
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
    "mechanical/H-2001": {
        "group": "transient-heating",
        "slug": "h-2001-lumped-body-with-heating",
        "featured_case": "H-2001-V1",
        "guidance": (
            "Use this for motors, tanks, blocks and housings whose inside has one temperature. Without "
            "the heater and with the Biot number see mechanical/V-6107. For the inside of thick parts "
            "take mechanical/H-2004 to H-2006."
        ),
        "formulas_latex": [
            r"\tau_c = \frac{m c}{G}, \quad t_e = t_f + \frac{P}{G}",
            r"\begin{gathered} t = t_e + (t_i - t_e)\, e^{-\tau / \tau_c} \\ t = t_i + \frac{P \tau}{m c} \quad (G = 0) \end{gathered}",
            r"\begin{gathered} \tau_t = \tau_c \ln \frac{t_i - t_e}{t_t - t_e} \\ \tau_t = \frac{(t_t - t_i)\, m c}{P} \quad (G = 0) \end{gathered}",
            r"Q_0 = P - G (t_i - t_f)",
            r"Q_l = G (t - t_f), \quad Q_s = P - Q_l",
        ],
    },
    "mechanical/H-2002": {
        "group": "transient-heating",
        "slug": "h-2002-lumped-body-radiation",
        "featured_case": "H-2002-V1",
        "guidance": (
            "Use this for hot parts in air, parts in a furnace and bodies in vacuum. Radiation makes the "
            "start much faster than an exponential curve with one coefficient. Thick parts lag behind "
            "inside: check mechanical/H-2008."
        ),
        "formulas_latex": [
            r"Q(T) = A \left[ \varepsilon \sigma (T^4 - T_r^4) + h (T - T_f) \right]",
            r"Q(T_e) = 0",
            r"\tau_t = \int_{T_t}^{T_i} \frac{m c}{Q(T)}\, \mathrm{d}T",
            r"\tau = \int_{T}^{T_i} \frac{m c}{Q(T)}\, \mathrm{d}T",
            r"Q_0 = Q(T_i), \quad Q_e = Q(T), \quad x_r = \frac{A \varepsilon \sigma (T_i^4 - T_r^4)}{Q_0}",
        ],
    },
    "mechanical/H-2003": {
        "group": "transient-heating",
        "slug": "h-2003-sensor-lag-changing-temperature",
        "featured_case": "H-2003-V1",
        "guidance": (
            "Use this for thermometers, sheds and tanks whose surroundings change steadily or in a daily "
            "swing. The time constant comes from a test or from mechanical/V-6107. For the swing inside a "
            "thick wall take mechanical/H-2103."
        ),
        "formulas_latex": [
            r"\begin{gathered} t_a = t_f + b \tau \quad \text{(ramp)} \\ t_a = t_f + \Delta t_f \sin \omega \tau, \quad \omega = \frac{2 \pi}{\tau_p} \quad \text{(sine)} \end{gathered}",
            r"\begin{gathered} t = t_a - b \tau_c + (t_i - t_f + b \tau_c)\, e^{-\tau / \tau_c} \quad \text{(ramp)} \\ \tau_l = \tau_c, \quad \Delta t_e = -b \tau_c \end{gathered}",
            r"x_d = \frac{1}{\sqrt{1 + (\omega \tau_c)^2}}, \quad \Delta t_b = x_d \Delta t_f, \quad \tau_l = \frac{\arctan \omega \tau_c}{\omega}",
            r"\begin{gathered} t = t_f + \Delta t_b \sin \omega (\tau - \tau_l) \\ + (t_i - t_f + \Delta t_b \sin \omega \tau_l)\, e^{-\tau / \tau_c} \quad \text{(sine)} \end{gathered}",
            r"\Delta t = t - t_a",
        ],
    },
    "mechanical/H-2004": {
        "group": "transient-heating",
        "slug": "h-2004-transient-plate",
        "featured_case": "H-2004-V1",
        "guidance": (
            "Use this for plates, slabs and walls that are heated or cooled on one or both sides at once. "
            "Very early times belong to mechanical/H-2101. The time to a wanted temperature is in "
            "mechanical/H-2008."
        ),
        "formulas_latex": [
            r"L_c = \frac{L}{2} \ \text{(both)}, \ L \ \text{(one)}; \quad \alpha = \frac{k}{\rho c}, \quad Bi = \frac{h L_c}{k}, \quad Fo = \frac{\alpha \tau}{L_c^2}",
            r"\lambda_n \tan \lambda_n = Bi, \quad A_n = \frac{2 \sin \lambda_n}{\lambda_n + \sin \lambda_n \cos \lambda_n}, \quad B_n = \frac{A_n \sin \lambda_n}{\lambda_n}",
            r"t_x = t_f + (t_i - t_f) \sum A_n e^{-\lambda_n^2 Fo} \cos \left[ \lambda_n \left( 1 - \frac{x}{L_c} \right) \right]",
            r"\Phi = 1 - \sum B_n e^{-\lambda_n^2 Fo}, \quad t_a = t_f + (t_i - t_f)(1 - \Phi)",
            r"q_A = (t_i - t_f) \frac{k}{L_c} \sum B_n \lambda_n^2 e^{-\lambda_n^2 Fo}",
        ],
    },
    "mechanical/H-2005": {
        "group": "transient-heating",
        "slug": "h-2005-transient-cylinder",
        "featured_case": "H-2005-V1",
        "guidance": (
            "Use this for round bars, rolls and cans that are long compared with their diameter. For "
            "short ones take mechanical/H-2007. The time to a wanted temperature is in mechanical/H-2008."
        ),
        "formulas_latex": [
            r"L_c = \frac{D}{2}, \quad \alpha = \frac{k}{\rho c}, \quad Bi = \frac{h L_c}{k}, \quad Fo = \frac{\alpha \tau}{L_c^2}",
            r"\begin{gathered} \lambda_n J_1(\lambda_n) = Bi\, J_0(\lambda_n), \quad B_n = \frac{2 A_n J_1(\lambda_n)}{\lambda_n} \\ A_n = \frac{2 J_1(\lambda_n)}{\lambda_n \left[ J_0^2(\lambda_n) + J_1^2(\lambda_n) \right]} \end{gathered}",
            r"t_x = t_f + (t_i - t_f) \sum A_n e^{-\lambda_n^2 Fo} J_0 \left( \lambda_n \frac{D_x}{D} \right)",
            r"\Phi = 1 - \sum B_n e^{-\lambda_n^2 Fo}, \quad t_a = t_f + (t_i - t_f)(1 - \Phi)",
            r"q_A = (t_i - t_f) \frac{k}{2 L_c} \sum B_n \lambda_n^2 e^{-\lambda_n^2 Fo}",
        ],
    },
    "mechanical/H-2006": {
        "group": "transient-heating",
        "slug": "h-2006-transient-sphere",
        "featured_case": "H-2006-V1",
        "guidance": (
            "Use this for balls, pellets, fruit and other round bodies. For the time to a wanted "
            "temperature take mechanical/H-2008, for the heat taken out mechanical/H-2009."
        ),
        "formulas_latex": [
            r"L_c = \frac{D}{2}, \quad \alpha = \frac{k}{\rho c}, \quad Bi = \frac{h L_c}{k}, \quad Fo = \frac{\alpha \tau}{L_c^2}",
            r"\begin{gathered} \lambda_n \cot \lambda_n = 1 - Bi, \quad A_n = \frac{2 (\sin \lambda_n - \lambda_n \cos \lambda_n)}{\lambda_n - \sin \lambda_n \cos \lambda_n} \\ B_n = \frac{3 A_n (\sin \lambda_n - \lambda_n \cos \lambda_n)}{\lambda_n^3} \end{gathered}",
            r"t_x = t_f + (t_i - t_f) \sum A_n e^{-\lambda_n^2 Fo} \frac{\sin z_n}{z_n}, \quad z_n = \lambda_n \frac{D_x}{D}",
            r"\Phi = 1 - \sum B_n e^{-\lambda_n^2 Fo}, \quad t_a = t_f + (t_i - t_f)(1 - \Phi)",
            r"q_A = (t_i - t_f) \frac{k}{3 L_c} \sum B_n \lambda_n^2 e^{-\lambda_n^2 Fo}",
        ],
    },
    "mechanical/H-2007": {
        "group": "transient-heating",
        "slug": "h-2007-transient-short-bodies",
        "featured_case": "H-2007-V1",
        "guidance": (
            "Use this for billets, cans, bricks and bars with all faces in the same fluid. If one side is "
            "more than about five times the others, a plate or a long cylinder gives the same: "
            "mechanical/H-2004 and H-2005."
        ),
        "formulas_latex": [
            r"\begin{gathered} L_{cj}: \ \frac{D}{2}, \frac{L}{2} \ \text{(cylinder)}; \quad \frac{a}{2}, \frac{b}{2} \ \text{(bar)} \\ \frac{a}{2}, \frac{b}{2}, \frac{L}{2} \ \text{(box)} \end{gathered}",
            r"Bi_j = \frac{h L_{cj}}{k}, \quad Fo_j = \frac{k \tau}{\rho c L_{cj}^2}",
            r"\frac{t_x - t_f}{t_i - t_f} = \prod_j \Theta_j(x_j), \quad \Theta_j \ \text{from the plate and the cylinder}",
            r"t_a = t_f + (t_i - t_f) \prod_j \Theta_{aj}, \quad \Phi = 1 - \prod_j \Theta_{aj}",
            r"q_m = \Phi c (t_i - t_f)",
        ],
    },
    "mechanical/H-2008": {
        "group": "transient-heating",
        "slug": "h-2008-heating-cooling-time",
        "featured_case": "H-2008-V1",
        "guidance": (
            "Use this to find how long parts must stay in a furnace or bath, or food in a cold store. "
            "Choose the middle, the surface or the mean temperature. The state after a given time is in "
            "mechanical/H-2004 to H-2006."
        ),
        "formulas_latex": [
            r"L_c = \frac{D}{2} \ \text{or} \ D \ \text{(plate cooled on one side)}; \quad \alpha = \frac{k}{\rho c}, \quad Bi = \frac{h L_c}{k}",
            r"\frac{t_t - t_f}{t_i - t_f} = \sum A_n f(\lambda_n s)\, e^{-\lambda_n^2 Fo} \quad \text{solved for } Fo",
            r"s = 0 \ \text{(middle)}, \ 1 \ \text{(surface)}; \quad B_n \ \text{for} \ A_n f \ \text{(mean)}",
            r"\tau = \frac{Fo\, L_c^2}{\alpha}",
            r"\tau_1 = \frac{L_c^2}{\alpha \lambda_1^2} \ln \frac{A_1 f(\lambda_1 s)(t_i - t_f)}{t_t - t_f}",
        ],
    },
    "mechanical/H-2009": {
        "group": "transient-heating",
        "slug": "h-2009-heat-exchanged-transient",
        "featured_case": "H-2009-V1",
        "guidance": (
            "Use this to size a quench tank, a cooler or a burner: it gives the heat taken from or put "
            "into the goods and the power now. The temperatures inside are in mechanical/H-2004 to "
            "H-2006."
        ),
        "formulas_latex": [
            r"L_c = \frac{D}{2} \ \text{or} \ D \ \text{(one side)}; \quad n = 1 \ \text{(plate)}, \ 2 \ \text{(cylinder)}, \ 3 \ \text{(sphere)}",
            r"\Phi = 1 - \sum B_n e^{-\lambda_n^2 Fo}",
            r"q_g = c (t_i - t_f), \quad q_m = \Phi q_g, \quad q_s = \frac{q_m \rho L_c}{n}",
            r"q_A = (t_i - t_f) \frac{k}{n L_c} \sum B_n \lambda_n^2 e^{-\lambda_n^2 Fo}, \quad q_a = \frac{q_s}{\tau}",
            r"Q = m q_m, \quad P = \frac{q_A m n}{\rho L_c}, \quad t_a = t_i - \Phi (t_i - t_f)",
        ],
    },
    "mechanical/H-2101": {
        "group": "transient-heating",
        "slug": "h-2101-semi-infinite-body",
        "featured_case": "H-2101-V1",
        "guidance": (
            "Use this for the first seconds or hours near a surface: walls, ground, skin and thick parts. "
            "Once the change reaches the far side go over to mechanical/H-2004."
        ),
        "formulas_latex": [
            r"\alpha = \frac{k}{\rho c}, \quad e = \sqrt{k \rho c}, \quad \zeta = \frac{x}{2 \sqrt{\alpha \tau}}, \quad \beta = \frac{h \sqrt{\alpha \tau}}{k}",
            r"\begin{gathered} \text{temperature:} \quad t_x = t_f + (t_i - t_f) \operatorname{erf} \zeta \\ q_A = \frac{e (t_f - t_i)}{\sqrt{\pi \tau}}, \quad q_s = 2 e (t_f - t_i) \sqrt{\frac{\tau}{\pi}} \end{gathered}",
            r"\begin{gathered} \text{convection:} \quad q_A = h (t_f - t_s) \\ t_x = t_f + (t_i - t_f) \left[ \operatorname{erf} \zeta + e^{h x / k + \beta^2} \operatorname{erfc} (\zeta + \beta) \right] \\ q_s = (t_f - t_i) \frac{e^2}{h} \left[ e^{\beta^2} \operatorname{erfc} \beta - 1 + \frac{2 \beta}{\sqrt{\pi}} \right] \end{gathered}",
            r"\begin{gathered} \text{flux:} \quad q_A = q_c, \quad q_s = q_c \tau \\ t_x = t_i + \frac{q_c}{k} \left[ 2 \sqrt{\frac{\alpha \tau}{\pi}}\, e^{-\zeta^2} - x \operatorname{erfc} \zeta \right] \end{gathered}",
            r"\delta = 3.64 \sqrt{\alpha \tau}, \quad \tau_L = \frac{(L / 3.64)^2}{\alpha}",
        ],
    },
    "mechanical/H-2102": {
        "group": "transient-heating",
        "slug": "h-2102-contact-temperature",
        "featured_case": "H-2102-V1",
        "guidance": (
            "Use this for touching hot surfaces, moulds and quick contact of two thick parts. A material "
            "with a high effusivity, such as metal, forces its temperature on the other."
        ),
        "formulas_latex": [
            r"e = \sqrt{k \rho c}",
            r"t_c = \frac{e_1 t_1 + e_2 t_2}{e_1 + e_2}",
            r"q_A = \frac{e_1 (t_c - t_1)}{\sqrt{\pi \tau}}, \quad q_s = 2 q_A \tau",
            r"t_x = t_c + (t_1 - t_c) \operatorname{erf} \frac{x}{2 \sqrt{\alpha_1 \tau}}, \quad \alpha_1 = \frac{k_1}{\rho_1 c_1}",
            r"t_{2l} = t_l + \frac{(t_l - t_1) e_1}{e_2}",
        ],
    },
    "mechanical/H-2103": {
        "group": "transient-heating",
        "slug": "h-2103-periodic-temperature-wave",
        "featured_case": "H-2103-V1",
        "guidance": (
            "Use this for daily and yearly waves in thick walls and in the ground, and for engine walls. "
            "For ground temperatures by the day of the year mechanical/H-2104 is quicker."
        ),
        "formulas_latex": [
            r"\omega = \frac{2 \pi}{\tau_p}, \quad \alpha = \frac{k}{\rho c}, \quad d_p = \sqrt{\frac{2 \alpha}{\omega}}, \quad \lambda_w = 2 \pi d_p",
            r"x_d = e^{-x / d_p}, \quad \Delta t_x = x_d \Delta t_0, \quad \tau_x = \frac{x}{d_p \omega}",
            r"t_x = t_m + \Delta t_x \cos \left( \omega \tau - \frac{x}{d_p} \right)",
            r"q_0 = \Delta t_0 \sqrt{\omega k \rho c}",
            r"x_l = d_p \ln \frac{\Delta t_0}{\Delta t_l}, \quad t_h = t_m + \Delta t_x, \quad t_n = t_m - \Delta t_x",
        ],
    },
    "mechanical/H-2104": {
        "group": "transient-heating",
        "slug": "h-2104-ground-temperature",
        "featured_case": "H-2104-V1",
        "guidance": (
            "Use this for buried pipes, basements and ground heat exchangers. The mean and the swing at "
            "the surface come from climate data. Snow cover and freezing of wet soil make the real swing "
            "smaller."
        ),
        "formulas_latex": [
            r"\omega = \frac{2 \pi}{365\ \text{d}}, \quad \alpha = \frac{k}{\rho c}, \quad d_p = \sqrt{\frac{2 \alpha}{\omega}}",
            r"t_x = t_m - \Delta t_0\, e^{-x / d_p} \cos \left[ \omega (n - n_0) - \frac{x}{d_p} \right]",
            r"t_n = t_m - \Delta t_0\, e^{-x / d_p}, \quad t_h = t_m + \Delta t_0\, e^{-x / d_p}",
            r"\tau_x = \frac{x}{d_p \omega}, \quad n_n = n_0 + \tau_x, \quad n_h = n_n + 182.5 \quad \text{(within 365 days)}",
            r"x_l = d_p \ln \frac{\Delta t_0}{t_m - t_l}",
        ],
    },
    "mechanical/H-2201": {
        "group": "freezing-heat-storage",
        "slug": "h-2201-ice-growth-stefan",
        "featured_case": "H-2201-V1",
        "guidance": (
            "Use this for ice on plates, lakes and coils and for melting of thin layers when the material "
            "is at its melting point. For a large undercooling, or a warm liquid, take mechanical/H-2202. "
            "Round shapes are in mechanical/H-2207."
        ),
        "formulas_latex": [
            r"\Delta t = |t_p - t_f|",
            r"\tau_t = \frac{\rho L_h}{\Delta t} \left( \frac{x_t^2}{2 k} + R_s x_t \right)",
            r"x_\tau = k \left( \sqrt{R_s^2 + \frac{2 \Delta t\, \tau}{\rho L_h k}} - R_s \right)",
            r"q_s = \rho L_h x, \quad q_A = \frac{\Delta t}{R_s + x / k}, \quad v_f = \frac{q_A}{\rho L_h}, \quad x = x_t \ \text{if given, else} \ x_\tau",
            r"Ste = \frac{c \Delta t}{L_h}",
        ],
    },
    "mechanical/H-2202": {
        "group": "freezing-heat-storage",
        "slug": "h-2202-solidification-neumann",
        "featured_case": "H-2202-V1",
        "guidance": (
            "Use this when the undercooling is large or the liquid is warmer than its melting point, as "
            "in casting and freezing of ground. With a film at the surface or a small Stefan number "
            "mechanical/H-2201 is simpler."
        ),
        "formulas_latex": [
            r"\begin{gathered} Ste = \frac{c_1 |t_p - t_0|}{L_h}, \quad \alpha_1 = \frac{k_1}{\rho c_1} \\ \alpha_2 = \frac{k_2}{\rho c_2}, \quad \nu = \sqrt{\frac{\alpha_1}{\alpha_2}} \end{gathered}",
            r"\frac{e^{-\lambda^2}}{\operatorname{erf} \lambda} - \frac{k_2}{k_1} \nu \frac{t_i - t_p}{t_p - t_0} \frac{e^{-\nu^2 \lambda^2}}{\operatorname{erfc} \nu \lambda} = \frac{\lambda \sqrt{\pi}}{Ste}",
            r"x_\tau = 2 \lambda \sqrt{\alpha_1 \tau}, \quad \tau_t = \frac{x_t^2}{4 \lambda^2 \alpha_1}",
            r"x_q = \frac{\sqrt{Ste / 2}}{\lambda}",
            r"b = 2 \lambda \sqrt{\alpha_1}",
        ],
    },
    "mechanical/H-2207": {
        "group": "freezing-heat-storage",
        "slug": "h-2207-freezing-around-tube",
        "featured_case": "H-2207-V1",
        "guidance": (
            "Use this for ice banks on tubes, pipes that freeze from the wall and drops. A layer that "
            "grows outwards needs longer than a flat one, one that grows inwards less."
        ),
        "formulas_latex": [
            r"\begin{gathered} r_0 = \frac{D}{2}, \quad r = r_0 + s x, \quad \Delta t = |t_p - t_f| \\ s = +1 \ \text{(outward)}, \ -1 \ \text{(inward)} \end{gathered}",
            r"\tau_t = \frac{\rho L_h}{\Delta t} \left[ \frac{r^2 \ln (r / r_0)}{2 k} - \frac{r^2 - r_0^2}{4 k} + \frac{s R_s (r^2 - r_0^2)}{2 r_0} \right] \ \text{(cylinder)}",
            r"\tau_t = \frac{\rho L_h}{\Delta t} \left[ \frac{r^3 - r_0^3}{3 k r_0} - \frac{r^2 - r_0^2}{2 k} + \frac{s R_s (r^3 - r_0^3)}{3 r_0^2} \right] \ \text{(sphere)}",
            r"\begin{gathered} \tau_d = \frac{\rho L_h}{\Delta t} \left( \frac{r_0^2}{4 k} + \frac{R_s r_0}{2} \right) \ \text{(cylinder)} \\ \tau_d = \frac{\rho L_h}{\Delta t} \left( \frac{r_0^2}{6 k} + \frac{R_s r_0}{3} \right) \ \text{(sphere)} \end{gathered}",
            r"\begin{gathered} Q = \rho L_h \pi |r^2 - r_0^2| \ \text{(per metre)} \\ Q = \frac{4 \pi \rho L_h |r^3 - r_0^3|}{3} \ \text{(sphere)} \end{gathered}",
            r"x_p = \frac{\tau_t}{\dfrac{\rho L_h}{\Delta t} \left( \dfrac{x^2}{2 k} + R_s x \right)}",
        ],
    },
    "mechanical/H-2208": {
        "group": "freezing-heat-storage",
        "slug": "h-2208-freezing-time-plank",
        "featured_case": "H-2208-V1",
        "guidance": (
            "Use this for a first estimate of the freezing time of food. It leaves out the cooling before "
            "and after freezing, so real times are longer. Look at the three shares: they show whether "
            "air, packaging or thickness decides."
        ),
        "formulas_latex": [
            r"n = 1 \ \text{(slab)}, \ 2 \ \text{(cylinder)}, \ 3 \ \text{(sphere)}; \quad L_c = \frac{D}{2} \ \text{or} \ D \ \text{(one side)}",
            r"\tau_f = \frac{\rho L_h}{t_p - t_f} \left( \frac{L_c}{n h} + \frac{L_c R_v}{n} + \frac{L_c^2}{2 n k} \right)",
            r"x_h, x_v, x_k: \ \text{the three terms over their sum}",
            r"q_m = L_h, \quad P = \frac{m L_h}{\tau_f}",
        ],
    },
    "mechanical/H-2305": {
        "group": "freezing-heat-storage",
        "slug": "h-2305-sensible-heat-storage",
        "featured_case": "H-2305-V1",
        "guidance": (
            "Use this for hot water tanks, gravel beds and concrete stores. Give the volume or the heat "
            "you need. The heat loss coefficient is the area times the transmittance of the insulation, "
            "for instance from mechanical/H-1002."
        ),
        "formulas_latex": [
            r"C_v = (1 - f_v) \rho c + f_v \rho_v c_v",
            r"Q = V C_v (t_h - t_n), \quad V_r = V \ \text{or} \ \frac{Q_d}{C_v (t_h - t_n)}",
            r"m = V_r (1 - f_v) \rho, \quad Q_l = G (t_h - t_f)",
            r"\tau_c = \frac{V_r C_v}{G}, \quad t_\tau = t_f + (t_h - t_f)\, e^{-\tau / \tau_c}",
            r"Q_v = V_r C_v (t_h - t_\tau), \quad x_u = \frac{t_\tau - t_n}{t_h - t_n} \ge 0",
        ],
    },
    "mechanical/H-4001": {
        "group": "thermal-radiation",
        "slug": "h-4001-blackbody-radiation-bands",
        "featured_case": "H-4001-V1",
        "guidance": (
            "Use this for lamps, infrared cameras, windows and selective surfaces. The share below a "
            "wavelength times its spectral property gives a mean emissivity or transmittance."
        ),
        "formulas_latex": [
            r"E_b = \sigma T^4",
            r"x = \frac{c_2}{\lambda T}, \quad F(\lambda T) = \frac{15}{\pi^4} \sum_{n=1}^{\infty} e^{-n x} \left( \frac{x^3}{n} + \frac{3 x^2}{n^2} + \frac{6 x}{n^3} + \frac{6}{n^4} \right)",
            r"F_b = F(\lambda_2 T) - F(\lambda_1 T), \quad E_s = \varepsilon F_b E_b",
            r"\lambda_m = \frac{c_2}{x_m T}, \quad x_m = 4.965114: \ x = 5 (1 - e^{-x})",
            r"e_m = \frac{15}{\pi^4} \frac{E_b x_m^5 T}{c_2 (e^{x_m} - 1)}",
            r"\lambda_h: \ F(\lambda_h T) = \frac{1}{2}",
        ],
    },
    "mechanical/H-4003": {
        "group": "thermal-radiation",
        "slug": "h-4003-radiation-shields",
        "featured_case": "H-4003-V1",
        "guidance": (
            "Use this for foils and shields in vacuum, before furnace doors and round cold lines. In air "
            "add convection. The exchange without shields is also in mechanical/V-9017."
        ),
        "formulas_latex": [
            r"A_j = A \ \text{(plates)}, \ \pi D_j \ \text{(cylinders, per metre)}, \ \pi D_j^2 \ \text{(spheres)}",
            r"R_j = \frac{1}{\varepsilon A_j} + \left( \frac{1}{\varepsilon'} - 1 \right) \frac{1}{A_{j+1}}",
            r"\begin{gathered} Q = \frac{\sigma (T_1^4 - T_2^4)}{\sum R_j} \\ Q_0 = \frac{\sigma (T_1^4 - T_2^4)}{\dfrac{1}{\varepsilon_1 A_1} + \left( \dfrac{1}{\varepsilon_2} - 1 \right) \dfrac{1}{A_2}} \end{gathered}",
            r"T_{si}^4 = T_1^4 - \frac{Q}{\sigma} \sum_{j \le i} R_j",
            r"x_s = 1 - \frac{Q}{Q_0}",
        ],
    },
    "mechanical/H-4004": {
        "group": "thermal-radiation",
        "slug": "h-4004-grey-enclosure",
        "featured_case": "H-4004-V1",
        "guidance": (
            "Use this for ovens, ducts and rooms with up to eight surfaces. The view factors come from "
            "mechanical/H-4101, H-4102 and H-4104 or from a catalogue. For two surfaces and insulated "
            "walls mechanical/H-4005 needs less input."
        ),
        "formulas_latex": [
            r"B_i = \varepsilon_i \sigma T_i^4 + (1 - \varepsilon_i) \sum_j F_{ij} B_j \quad \text{(temperature known)}",
            r"B_i = \frac{Q_i}{A_i} + \sum_j F_{ij} B_j \quad \text{(heat flow known)}",
            r"Q_i = A_i \left( B_i - \sum_j F_{ij} B_j \right)",
            r"\sigma T_i^4 = B_i + \frac{(1 - \varepsilon_i) Q_i}{\varepsilon_i A_i}",
            r"\sum_j F_{ij} = 1, \quad A_i F_{ij} = A_j F_{ji}",
        ],
    },
    "mechanical/H-4005": {
        "group": "thermal-radiation",
        "slug": "h-4005-reradiating-walls",
        "featured_case": "H-4005-V1",
        "guidance": (
            "Use this for furnaces and heaters with insulated walls: the walls send back what they get "
            "and raise the heat flow. The walls count as one surface. For more surfaces take "
            "mechanical/H-4004."
        ),
        "formulas_latex": [
            r"F_{1w} = 1 - F_{12}, \quad F_{2w} = 1 - \frac{F_{12} A_1}{A_2}",
            r"G = A_1 F_{12} + \frac{1}{\dfrac{1}{A_1 F_{1w}} + \dfrac{1}{A_2 F_{2w}}}",
            r"R = \frac{1 - \varepsilon_1}{\varepsilon_1 A_1} + \frac{1}{G} + \frac{1 - \varepsilon_2}{\varepsilon_2 A_2}",
            r"Q = \frac{\sigma (T_1^4 - T_2^4)}{R}, \quad F_e = \frac{1}{A_1 R}",
            r"B_1 = \sigma T_1^4 - \frac{Q (1 - \varepsilon_1)}{\varepsilon_1 A_1}, \quad B_2 = \sigma T_2^4 + \frac{Q (1 - \varepsilon_2)}{\varepsilon_2 A_2}",
            r"\sigma T_w^4 = \frac{A_1 F_{1w} B_1 + A_2 F_{2w} B_2}{A_1 F_{1w} + A_2 F_{2w}}",
            r"\begin{gathered} Q_o = \frac{\sigma (T_1^4 - T_2^4)}{\dfrac{1 - \varepsilon_1}{\varepsilon_1 A_1} + \dfrac{1}{A_1 F_{12}} + \dfrac{1 - \varepsilon_2}{\varepsilon_2 A_2}} \\ x_g = \frac{Q}{Q_o} \end{gathered}",
        ],
    },
    "mechanical/H-4008": {
        "group": "thermal-radiation",
        "slug": "h-4008-combined-surface-coefficient",
        "featured_case": "H-4008-V1",
        "guidance": (
            "Use this for the outer coefficient of insulation, casings and rooms, as an input to "
            "mechanical/H-1001 and H-1002. The convection coefficient has to be known, for instance from "
            "a calculation of natural convection."
        ),
        "formulas_latex": [
            r"h_r = \varepsilon \sigma (T_s^2 + T_r^2)(T_s + T_r)",
            r"h = h_c + h_r, \quad R_s = \frac{1}{h}",
            r"t_o = \frac{h_c t_f + h_r t_r}{h}",
            r"q_c = h_c (t_s - t_f), \quad q_r = h_r (t_s - t_r), \quad q_A = q_c + q_r",
            r"h_e = 4 \varepsilon \sigma T_a^3, \quad T_a = \frac{T_s + T_r}{2}",
        ],
    },
    "mechanical/H-4101": {
        "group": "thermal-radiation",
        "slug": "h-4101-view-factor-rectangles",
        "featured_case": "H-4101-V1",
        "guidance": (
            "Use this for floors, walls, ovens and heaters. A share that is not a full rectangle follows "
            "from sums and differences of such factors. The factors go into mechanical/H-4004."
        ),
        "formulas_latex": [
            r"X = \frac{a}{s}, \quad Y = \frac{b}{s} \quad \text{(parallel)}",
            r"\begin{gathered} F_{12} = \frac{2}{\pi X Y} \left\{ \ln \sqrt{\frac{(1 + X^2)(1 + Y^2)}{1 + X^2 + Y^2}} - X \arctan X - Y \arctan Y \right. \\ \left. + X \sqrt{1 + Y^2} \arctan \frac{X}{\sqrt{1 + Y^2}} + Y \sqrt{1 + X^2} \arctan \frac{Y}{\sqrt{1 + X^2}} \right\} \end{gathered}",
            r"W = \frac{b}{a}, \quad H = \frac{c}{a}, \quad S = W^2 + H^2 \quad \text{(perpendicular)}",
            r"\begin{gathered} F_{12} = \frac{1}{\pi W} \left\{ W \arctan \frac{1}{W} + H \arctan \frac{1}{H} - \sqrt{S} \arctan \frac{1}{\sqrt{S}} \right. \\ + \frac{1}{4} \ln \left[ \frac{(1 + W^2)(1 + H^2)}{1 + S} \left( \frac{W^2 (1 + S)}{(1 + W^2) S} \right)^{W^2} \right. \\ \left. \left. \times \left( \frac{H^2 (1 + S)}{(1 + H^2) S} \right)^{H^2} \right] \right\} \end{gathered}",
            r"F_{21} = \frac{F_{12} A_1}{A_2}, \quad F_{1r} = 1 - F_{12}, \quad S_{12} = A_1 F_{12}",
        ],
    },
    "mechanical/H-4102": {
        "group": "thermal-radiation",
        "slug": "h-4102-view-factor-discs",
        "featured_case": "H-4102-V1",
        "guidance": (
            "Use this for crucibles, lamp shades, burners and cylindrical ovens. It also gives the "
            "factors of the wall between the discs, ready for mechanical/H-4004."
        ),
        "formulas_latex": [
            r"R_1 = \frac{D_1}{2 H}, \quad R_2 = \frac{D_2}{2 H}, \quad X = 1 + \frac{1 + R_2^2}{R_1^2}",
            r"F_{12} = \frac{1}{2} \left[ X - \sqrt{X^2 - 4 \left( \frac{R_2}{R_1} \right)^2} \right], \quad F_{21} = F_{12} \left( \frac{D_1}{D_2} \right)^2",
            r"F_{1w} = 1 - F_{12}, \quad F_{2w} = 1 - F_{21}",
            r"A_w = \frac{\pi (D_1 + D_2)}{2} \sqrt{H^2 + \frac{(D_1 - D_2)^2}{4}}",
            r"F_{w1} = \frac{A_1 F_{1w}}{A_w}, \quad F_{w2} = \frac{A_2 F_{2w}}{A_w}, \quad F_{ww} = 1 - F_{w1} - F_{w2}",
        ],
    },
    "mechanical/H-4104": {
        "group": "thermal-radiation",
        "slug": "h-4104-crossed-strings",
        "featured_case": "H-4104-V1",
        "guidance": (
            "Use this for long strips, ducts and grooves with a constant section. Nothing may stand "
            "between the surfaces. A bent surface needs the length of its profile. For short ones take "
            "mechanical/H-4101."
        ),
        "formulas_latex": [
            r"d(P, Q) = \sqrt{(x_P - x_Q)^2 + (y_P - y_Q)^2}",
            r"\begin{gathered} S_c = \max \left[ d(1a, 2a) + d(1b, 2b), \ d(1a, 2b) + d(1b, 2a) \right] \\ S_u = \min \left[ d(1a, 2a) + d(1b, 2b), \ d(1a, 2b) + d(1b, 2a) \right] \end{gathered}",
            r"F_{12} = \frac{S_c - S_u}{2 L_1}, \quad F_{21} = \frac{F_{12} L_1}{L_2}, \quad F_{1r} = 1 - F_{12}",
            r"L_1 = d(1a, 1b), \quad L_2 = d(2a, 2b) \ \text{or the length of the profile}",
        ],
    },
    "mechanical/H-4303": {
        "group": "thermal-radiation",
        "slug": "h-4303-sunlit-surface-temperature",
        "featured_case": "H-4303-V1",
        "guidance": (
            "Use this for roofs, tanks, cabinets and cars in the sun, and to compare colours. The sky "
            "temperature comes from mechanical/H-4304. For Chinese building design take "
            "mechanical/H-7006."
        ),
        "formulas_latex": [
            r"q_s = a_s I",
            r"q_s = h (t_s - t_f) + \varepsilon \sigma (T_s^4 - T_k^4) + U_i (t_s - t_n)",
            r"q_c = h (t_s - t_f), \quad q_r = \varepsilon \sigma (T_s^4 - T_k^4), \quad q_i = U_i (t_s - t_n)",
            r"\Delta t = t_s - t_f, \quad \Delta t_o = t_{so} - t_s, \quad t_{so} \ \text{from the same balance with} \ a_o",
        ],
    },
    "mechanical/H-4304": {
        "group": "thermal-radiation",
        "slug": "h-4304-clear-sky-temperature",
        "featured_case": "H-4304-V1",
        "guidance": (
            "Use this for roofs, solar collectors and dew or frost at night. It holds for a clear sky: "
            "clouds bring the sky close to the temperature of the air. The balance in the sun is in "
            "mechanical/H-4303."
        ),
        "formulas_latex": [
            r"\varepsilon_k = 0.711 + 0.0056\, t_d + 7.3 \times 10^{-5}\, t_d^2 + 0.013 \cos \frac{2 \pi \tau_h}{24}, \quad t_d \ \text{in °C}",
            r"T_k = T_f\, \varepsilon_k^{1/4}, \quad \Delta t_k = t_f - t_k",
            r"q_0 = \varepsilon \sigma (T_f^4 - T_k^4)",
            r"h (t_f - t_s) + q_b = \varepsilon \sigma (T_s^4 - T_k^4), \quad \Delta t_s = t_f - t_s",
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
