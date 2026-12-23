"""Catalog presentation of the aluminium structure calculations (IDs A-1xxx to A-9xxx).

Kept apart from presentation.py, which merges it in, so that the aluminium batches do not collide
with edits to the other domains.
"""

ALUMINIUM_GROUPS = {
    "aluminium-basis": {
        "name": "Aluminium: strength, limits and heat-affected zones",
        "name_zh": "铝合金强度、限值与热影响区",
        "description": (
            "Design strengths of aluminium alloys, deflection, sway and slenderness limits, and the strength "
            "and width of the soft zone next to a weld."
        ),
    },
    "aluminium-plates": {
        "name": "Aluminium: local buckling of plates",
        "name_zh": "铝合金板件局部屈曲与有效厚度",
        "description": (
            "Width-to-thickness limits of plates and tubes, buckling factors for uneven stress, and the "
            "effective thickness of slender and of welded plates."
        ),
    },
    "aluminium-members": {
        "name": "Aluminium: tension and compression members",
        "name_zh": "铝合金轴心受力构件",
        "description": (
            "Net section strength, buckling factors, and columns with one or two axes of symmetry, with local "
            "buckling and welds."
        ),
    },
    "aluminium-beams": {
        "name": "Aluminium: beams",
        "name_zh": "铝合金受弯构件",
        "description": (
            "Bending and shear strength, elastic critical moment, lateral-torsional buckling and the free "
            "length that needs no check."
        ),
    },
    "aluminium-joints": {
        "name": "Aluminium: bolts, rivets and welds",
        "name_zh": "铝合金连接",
        "description": (
            "Bolts and rivets in shear, bearing and tension, punching under bolt heads, butt and fillet "
            "welds, and the heat-affected zone beside them."
        ),
    },
}

ALUMINIUM = {
    "mechanical/A-1001": {
        "group": "aluminium-basis",
        "slug": "a-1001-gb-design-strength",
        "featured_case": "A-1001-V1",
        "guidance": (
            "Start here for every aluminium design to the Chinese code: it turns the strengths of the "
            "material certificate into the design values the other checks ask for. The zone next to a weld "
            "gets its own, lower values. Next to a weld the strength of a T6 alloy falls to about half."
        ),
        "formulas_latex": [
            r"f = \frac{f_{0.2}}{1.2}, \quad f_v = \frac{f}{\sqrt{3}}",
            r"f_{u,haz} = \frac{\rho_{haz} f_u}{1.3}, \quad f_{v,haz} = \frac{f_{u,haz}}{\sqrt{3}}",
            r"f_{ud} = \frac{f_u}{1.3}, \quad r_y = \frac{f_{0.2}}{f_u}",
        ],
    },
    "mechanical/A-1002": {
        "group": "aluminium-basis",
        "slug": "a-1002-gb-deflection-limits",
        "featured_case": "A-1002-V1",
        "guidance": (
            "Use this early: aluminium bends three times as much as steel, so the deflection and not the "
            "strength often sets the depth of a beam. For a frame under wind choose column_top and enter the "
            "height."
        ),
        "formulas_latex": [
            r"v_{lim} = \frac{l_r}{n}, \quad n = \begin{cases} 250 & \text{main member} \\ 200 & \text{purlin} \\ 180 & \text{cladding} \\ 300 & \text{column top} \end{cases}",
            r"l_r = l, \text{ or } 2 l \text{ for a cantilever}",
            r"v_n = v - v_0, \quad U = \frac{v_n}{v_{lim}}, \quad n_a = \frac{l_r}{v_n}",
        ],
    },
    "mechanical/A-1003": {
        "group": "aluminium-basis",
        "slug": "a-1003-gb-slenderness-limits",
        "featured_case": "A-1003-V1",
        "guidance": (
            "Use this to pick a first section for truss members, bracing and space frame rods, before the "
            "buckling check. It gives the smallest radius of gyration for the length you have."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_0}{i}, \quad U = \frac{\lambda}{\lambda_{lim}}",
            r"i_{min} = \frac{l_0}{\lambda_{lim}}, \quad l_{max} = \lambda_{lim} \, i",
        ],
    },
    "mechanical/A-1201": {
        "group": "aluminium-basis",
        "slug": "a-1201-gb-haz-strength",
        "featured_case": "A-1201-V1",
        "guidance": (
            "Use this whenever an aluminium part is welded. Welding heat undoes the hardening of T5, T6 and "
            "work-hardened alloys. Annealed 5083 and T4 alloys lose nothing, which can make them the better "
            "choice for welded parts."
        ),
        "formulas_latex": [
            r"\rho_{haz} = 1.0 \text{ for 6061, 6063, 6063A in T4 and 5083 in O or F}",
            r"\rho_{haz} = 0.5 \text{ (T5, T6)}, \; 0.8 \text{ (5083-H112)}, \; 0.2 \text{ (3003-H24, 3004-H34, -H36)}",
            r"f_{0.2,haz} = \rho_{haz} f_{0.2}, \quad f_{uk} = \rho_{haz} f_u",
            r"\Delta_f = 1 - \rho_{haz}",
        ],
    },
    "mechanical/A-1202": {
        "group": "aluminium-basis",
        "slug": "a-1202-gb-haz-width",
        "featured_case": "A-1202-V1",
        "guidance": (
            "Use this to mark the soft zone on the drawing and to work out how much of the section it covers. "
            "Let the parts cool down to 60 °C between the weld runs, or the zone grows. Place welds where the "
            "stress is low."
        ),
        "formulas_latex": [
            r"t_m = \frac{t_1 + t_2}{2}",
            r"b_{haz} = \begin{cases} 30 \text{ mm} \cdot \alpha_T & t_m \le 8 \text{ mm} \\ 40 \text{ mm} \cdot \alpha_T & 8 \text{ mm} < t_m \le 16 \text{ mm} \end{cases}",
            r"\alpha_T = \begin{cases} 1 & T_1 \le 60^\circ \text{C} \\ 1 + \frac{T_1 - 60}{120} & 60 < T_1 \le 120^\circ \text{C} \end{cases}",
            r"e_{lim} = 3 b_{haz}, \quad \text{the zone reaches the end if } e < e_{lim}",
        ],
    },
    "mechanical/A-1501": {
        "group": "aluminium-plates",
        "slug": "a-1501-gb-plate-slenderness",
        "featured_case": "A-1501-V1",
        "guidance": (
            "Use this for each flange and web of an extruded or welded section in compression. If a plate is "
            "over the limit, make it thicker, add a lip or a rib, or go on with the effective thickness in "
            "mechanical/A-1601."
        ),
        "formulas_latex": [
            r"\beta = \frac{b}{t}, \quad \beta_{lim} = \beta_0 \, \varepsilon \sqrt{\eta_s k_r}, \quad t_{min} = \frac{b}{\beta_{lim}}",
            r"\varepsilon = \sqrt{\frac{240 \text{ MPa}}{f_{0.2}}}, \quad k_r = \frac{k}{k_0}, \quad k_0 = 4 \text{ or } 0.425",
            r"\text{both edges held: } \beta_0 = 21.5 \text{ (weak)}, \; 17 \text{ (strong)}; \text{ welded } 17, \; 15",
            r"\text{one edge held: } \beta_0 = 6 \text{ (weak)}, \; 5 \text{ (strong)}; \text{ welded } 5, \; 4",
        ],
    },
    "mechanical/A-1502": {
        "group": "aluminium-plates",
        "slug": "a-1502-gb-tube-slenderness",
        "featured_case": "A-1502-V1",
        "guidance": (
            "Use this for round tubes in trusses, posts and masts. The code gives no way to use a tube above "
            "the limit, so choose a thicker wall when it fails."
        ),
        "formulas_latex": [
            r"\beta = \frac{D}{t}, \quad \beta_{lim} = \beta_0 \, \frac{240 \text{ MPa}}{f_{0.2}}, \quad t_{min} = \frac{D}{\beta_{lim}}",
            r"\beta_0 = 50 \text{ (weak)}, \; 35 \text{ (strong)}; \text{ welded } 35, \; 25",
        ],
    },
    "mechanical/A-1601": {
        "group": "aluminium-plates",
        "slug": "a-1601-gb-effective-thickness",
        "featured_case": "A-1601-V1",
        "guidance": (
            "Use this when a plate is wider than the limit in mechanical/A-1501. Work through all plates in "
            "compression, add up width times effective thickness, and use the sum as the effective area in "
            "the column checks."
        ),
        "formulas_latex": [
            r"\sigma_{cr} = \frac{\eta_s k \pi^2 E}{12 (1 - \nu^2) (b / t)^2}, \quad \lambda_p = \sqrt{\frac{f_{0.2}}{\sigma_{cr}}}",
            r"\rho_e = \frac{\alpha_1}{\lambda_p} - \frac{0.22 \, \alpha_2}{\lambda_p^2} \le 1, \quad \rho_e = 1 \text{ for } \frac{b}{t} \le \beta_{lim}",
            r"\text{one edge held, not doubly symmetric: } \rho_e \le \frac{1}{\lambda_p^2}",
            r"\text{both edges held: } (\alpha_1, \alpha_2) = \begin{cases} (1.0, 1.0) \text{ weak}, & (0.9, 0.9) \text{ strong} \\ (0.9, 0.9) \text{ weak}, & (0.8, 0.7) \text{ strong, welded} \end{cases}",
            r"\text{one edge held: } (\alpha_1, \alpha_2) = \begin{cases} (0.96, 1.0) \text{ weak}, & (0.9, 0.9) \text{ strong} \\ (0.9, 0.9) \text{ weak}, & (0.77, 0.68) \text{ strong, welded} \end{cases}",
            r"t_e = \rho_e t, \quad A_{pe} = b \, t_e",
        ],
    },
    "mechanical/A-1602": {
        "group": "aluminium-plates",
        "slug": "a-1602-gb-buckling-factor",
        "featured_case": "A-1602-V1",
        "guidance": (
            "Use this for webs in bending and for flanges bent about the weak axis, where the stress is not "
            "the same over the width. Such plates can be thinner than plates in even compression. Give k to "
            "mechanical/A-1501 or mechanical/A-1601."
        ),
        "formulas_latex": [
            r"\psi = \frac{\sigma_{min}}{\sigma_{max}}",
            r"\text{both edges held: } k = \begin{cases} \frac{8.2}{\psi + 1.05} & \psi > 0 \\ 7.81 - 6.29 \psi + 9.78 \psi^2 & -1 \le \psi \le 0 \end{cases}",
            r"\text{both edges held, } \psi < -1: \; k = 5.98 (1 - \psi)^2",
            r"\text{peak at the held edge: } k = \begin{cases} \frac{0.578}{\psi + 0.34} & \psi > 0 \\ 1.7 - 5 \psi + 17.1 \psi^2 & -1 \le \psi \le 0 \end{cases}",
            r"\text{peak at the free edge: } k = 0.425",
            r"\sigma_{cr} = \frac{k \pi^2 E}{12 (1 - \nu^2) (b / t)^2}, \quad k_r = \frac{k}{k_0}",
        ],
    },
    "mechanical/A-1604": {
        "group": "aluminium-plates",
        "slug": "a-1604-gb-welded-plate",
        "featured_case": "A-1604-V1",
        "guidance": (
            "Use this for each plate with a weld on or along it. The code keeps the strength of the base "
            "metal and makes the plate thinner in the soft zone instead. The sum over all plates is the "
            "effective area for mechanical/A-2105."
        ),
        "formulas_latex": [
            r"t_{e,haz} = \rho_{haz} t",
            r"t_o = t \text{ in tension}, \; t_e \text{ in compression}, \quad t_z = \min(t_{e,haz}, t_o)",
            r"A_{pe} = b_z t_z + (b - b_z) t_o, \quad \rho_A = \frac{A_{pe}}{b t}, \quad \Delta A = b t - A_{pe}",
        ],
    },
    "mechanical/A-2001": {
        "group": "aluminium-members",
        "slug": "a-2001-gb-tension-member",
        "featured_case": "A-2001-V1",
        "guidance": (
            "Use this for ties, truss members and hangers. Take the worst cut through the member: at the "
            "first row of holes, or along a weld across the bar. For a weld across the whole bar, the zone "
            "covers the full area."
        ),
        "formulas_latex": [
            r"A_{en} = A - A_h - A_{haz} (1 - \rho_{haz})",
            r"\sigma_n = \frac{\kappa_N N}{A_{en}} \le f, \quad \sigma_g = \frac{N}{A} \le f",
            r"\kappa_N = 1, \text{ or } 1 - 0.5 \frac{n_1}{n} \text{ with friction-type bolts}",
            r"N_R = f \min \left( \frac{A_{en}}{\kappa_N}, A \right), \quad U = \frac{\max(\sigma_n, \sigma_g)}{f}",
        ],
    },
    "mechanical/A-2101": {
        "group": "aluminium-members",
        "slug": "a-2101-gb-column-factor",
        "featured_case": "A-2101-V1",
        "guidance": (
            "Use this for the plain buckling factor when you want to compare alloys or check a table value. "
            "Alloys in T6 are weakly hardening and do a little better than others at the same slenderness."
        ),
        "formulas_latex": [
            r"\lambda_r = \frac{\lambda}{\pi} \sqrt{\frac{f_{0.2}}{E}}, \quad \lambda_t = \lambda \sqrt{\frac{f_{0.2}}{240 \text{ MPa}}}",
            r"\eta_0 = \alpha (\lambda_r - \lambda_{r0}), \quad s = 1 + \eta_0 + \lambda_r^2",
            r"\varphi = \frac{s - \sqrt{s^2 - 4 \lambda_r^2}}{2 \lambda_r^2}, \quad \varphi = 1 \text{ for } \lambda_r \le \lambda_{r0}",
            r"\alpha = 0.20, \; \lambda_{r0} = 0.15 \text{ (weak)}; \quad \alpha = 0.35, \; \lambda_{r0} = 0.10 \text{ (strong)}",
            r"\sigma_b = \varphi f_{0.2}",
        ],
    },
    "mechanical/A-2102": {
        "group": "aluminium-members",
        "slug": "a-2102-gb-column",
        "featured_case": "A-2102-V1",
        "guidance": (
            "Use this for posts and struts with an I, box or tube section and no bending. With bending use "
            "mechanical/G-7407. A weld across the member can halve its resistance, so keep brackets away from "
            "the middle of a slender post."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_0}{i}, \quad \lambda_r = \frac{\lambda}{\pi} \sqrt{\frac{f_{0.2}}{E}}",
            r"\varphi_t = \eta_e \eta_h \varphi, \quad \eta_e = \frac{A_e}{A}, \quad N_R = \min(\varphi_{tx}, \varphi_{ty}) A f, \quad U = \frac{N}{N_R}",
            r"\text{no weld: } \eta_h = 1; \quad \text{weld across: } \eta_h = \rho_{haz}",
            r"\text{weld along: } \lambda_e = \lambda_r \sqrt{\eta_e}, \quad a = 1 - \frac{A_{haz}}{A} (1 - \rho_{haz})",
            r"\text{weak: } \eta_h = 1 - (1 - a) 10^{-\lambda_e} - (0.05 + 0.1 a) \lambda_e^{1.3 (1 - \lambda_e)}",
            r"\text{strong, } \lambda_e > 0.2: \; \eta_h = 1 + 0.04 (4 \lambda_e)^{0.5 - \lambda_e} - 0.22 \lambda_e^{1.4 (1 - \lambda_e)}",
        ],
    },
    "mechanical/A-2103": {
        "group": "aluminium-members",
        "slug": "a-2103-gb-monosymmetric-column",
        "featured_case": "A-2103-V1",
        "guidance": (
            "Use this for channels, tees and angles as struts. These sections bend and twist at the same "
            "time, so a short, thin-walled strut can be much weaker than its bending slenderness suggests. A "
            "closed section avoids the problem."
        ),
        "formulas_latex": [
            r"\lambda_x = \frac{l_{0x}}{i_x}, \quad \lambda_y = \frac{l_{0y}}{i_y}, \quad i_0^2 = i_x^2 + i_y^2 + y_0^2",
            r"\lambda_\omega = \sqrt{\frac{i_0^2 A}{I_t / 25.7 + I_\omega / l_\omega^2}}, \quad R = \lambda_y^2 + \lambda_\omega^2",
            r"\lambda_{y \omega} = \sqrt{\frac{1}{2} \left( R + \sqrt{R^2 - 4 \lambda_y^2 \lambda_\omega^2 \left( 1 - \frac{y_0^2}{i_0^2} \right)} \right)}",
            r"\psi = \frac{y_{max} - y_{min}}{y_{max} + y_{min}}, \quad \lambda_e = \frac{\lambda}{\pi} \sqrt{\frac{\eta_e f_{0.2}}{E}}",
            r"\eta_a = 1 - c \, \psi^2 \frac{\lambda_e^2}{(1 + \lambda_e^2) (1 + \lambda_e)^2}, \quad c = 2.4 \text{ (weak)}, \; 3.2 \text{ (strong)}",
            r"\varphi_t = \eta_e \eta_a \varphi, \quad N_R = \min(\varphi_{tx}, \varphi_{ty \omega}) A f",
        ],
    },
    "mechanical/A-2105": {
        "group": "aluminium-members",
        "slug": "a-2105-gb-compression-strength",
        "featured_case": "A-2105-V1",
        "guidance": (
            "Use this at holes, splices and welds of a compression member. Holes filled with bolts are taken "
            "off here as well. For the whole member the buckling check in mechanical/A-2102 nearly always "
            "gives the lower resistance."
        ),
        "formulas_latex": [
            r"A_{en} = A_e - A_h",
            r"\sigma_n = \frac{\kappa_N N}{A_{en}} \le f, \quad \sigma_g = \frac{N}{A} \le f",
            r"\kappa_N = 1, \text{ or } 1 - 0.5 \frac{n_1}{n} \text{ with friction-type bolts}",
            r"N_R = f \min \left( \frac{A_{en}}{\kappa_N}, A \right), \quad U = \frac{\max(\sigma_n, \sigma_g)}{f}",
        ],
    },
    "mechanical/A-3001": {
        "group": "aluminium-beams",
        "slug": "a-3001-gb-bending-strength",
        "featured_case": "A-3001-V1",
        "guidance": (
            "Use this for purlins, mullions and beams. The section moduli must already leave out what local "
            "buckling, welds and holes take away. For a channel or tee bent about x, the free tips are "
            "usually the weak edge."
        ),
        "formulas_latex": [
            r"\sigma_x = \max \left( \frac{M_x}{\gamma_{x1} W_{x1}}, \frac{M_x}{\gamma_{x2} W_{x2}} \right)",
            r"\sigma_y = \frac{M_y}{\gamma_y W_y}, \quad \sigma = \sigma_x + \sigma_y, \quad U = \frac{\sigma}{f}",
            r"M_{Rx} = f \min(\gamma_{x1} W_{x1}, \gamma_{x2} W_{x2})",
        ],
    },
    "mechanical/A-3002": {
        "group": "aluminium-beams",
        "slug": "a-3002-gb-lateral-buckling",
        "featured_case": "A-3002-V1",
        "guidance": (
            "Use this for a beam whose flange in compression is not held sideways. Get the critical moment "
            "from mechanical/A-3003 or from a computer model. If the factor is small, a side support helps "
            "more than a stronger alloy."
        ),
        "formulas_latex": [
            r"\lambda_b = \sqrt{\frac{W_{ex} f}{M_{cr}}}, \quad \eta_b = \alpha (\lambda_b - \lambda_{b0}), \quad s = 1 + \eta_b + \lambda_b^2",
            r"\varphi_b = \frac{s - \sqrt{s^2 - 4 \lambda_b^2}}{2 \lambda_b^2}, \quad \varphi_b = 1 \text{ for } \lambda_b \le \lambda_{b0}",
            r"\alpha = 0.20, \; \lambda_{b0} = 0.36 \text{ (weak)}; \quad \alpha = 0.25, \; \lambda_{b0} = 0.30 \text{ (strong)}",
            r"M_R = \varphi_b W_{ex} f, \quad U = \frac{M_x}{M_R}",
        ],
    },
    "mechanical/A-3003": {
        "group": "aluminium-beams",
        "slug": "a-3003-gb-critical-moment",
        "featured_case": "A-3003-V1",
        "guidance": (
            "Use this to feed the lateral buckling check in mechanical/A-3002. Mind the sign of the load "
            "height: a load standing on the top flange pushes the beam over and is negative, a load hung from "
            "the bottom flange steadies it and is positive."
        ),
        "formulas_latex": [
            r"M_{cr} = \beta_1 N_y \left( c + \sqrt{c^2 + \frac{I_\omega}{I_y} + \frac{G I_t l^2}{\pi^2 E I_y}} \right)",
            r"c = \beta_2 e_a + \beta_3 \beta_y, \quad N_y = \frac{\pi^2 E I_y}{l_y^2}",
            r"l_y = l \text{ without side supports}, \; 0.5 l \text{ with them}",
        ],
    },
    "mechanical/A-3004": {
        "group": "aluminium-beams",
        "slug": "a-3004-gb-unbraced-length",
        "featured_case": "A-3004-V1",
        "guidance": (
            "Use this first for a simply supported aluminium I-beam: if the flange is wide enough for its "
            "free length, no buckling check is needed. The limits are much shorter than for steel, because "
            "aluminium is less stiff."
        ),
        "formulas_latex": [
            r"r = \frac{l}{b}, \quad r_{lim} = r_0 \sqrt{\frac{240 \text{ MPa}}{f_{0.2}}}",
            r"r_0 = 7.8 \text{ (load on top flange)}, \; 12.0 \text{ (bottom flange)}, \; 9.5 \text{ (side supports)}",
            r"l_{max} = r_{lim} b, \quad b_{min} = \frac{l}{r_{lim}}",
        ],
    },
    "mechanical/A-3401": {
        "group": "aluminium-beams",
        "slug": "a-3401-gb-shear-strength",
        "featured_case": "A-3401-V1",
        "guidance": (
            "Use this at the supports and under point loads. For the first moment take the area above the "
            "neutral axis: the flange and the upper half of the web."
        ),
        "formulas_latex": [
            r"\tau = \frac{V S}{I t_w}, \quad U = \frac{\tau}{f_v}",
            r"V_R = \frac{f_v I t_w}{S}, \quad t_{req} = t_w U",
        ],
    },
    "mechanical/A-6001": {
        "group": "aluminium-joints",
        "slug": "a-6001-gb-bolts-rivets",
        "featured_case": "A-6001-V1",
        "guidance": (
            "Use this for bolts and rivets in windows, curtain walls, roofs and light aluminium frames. "
            "Bearing on the soft aluminium decides more often than the bolt itself. Take the strengths from "
            "tables 4.3.5-1 and 4.3.5-2 of the code."
        ),
        "formulas_latex": [
            r"N_{vb} = n_v \frac{\pi d_s^2}{4} f_{vb}, \quad d_s = d \text{ (shank)}, \; d_e \text{ (thread)}, \; d_0 \text{ (rivet)}",
            r"N_{cb} = d \, t_s f_{cb}, \quad N_R = \min(N_{vb}, N_{cb})",
            r"N_{tb} = \frac{\pi d_e^2}{4} f_{tb}",
            r"U_{vt} = \sqrt{\left( \frac{N_v}{N_{vb}} \right)^2 + \left( \frac{N_t}{N_{tb}} \right)^2} \le 1, \quad U_c = \frac{N_v}{N_{cb}} \le 1, \quad N_t \le N_{tpb}",
        ],
    },
    "mechanical/A-6002": {
        "group": "aluminium-joints",
        "slug": "a-6002-gb-bolt-punching",
        "featured_case": "A-6002-V1",
        "guidance": (
            "Use this when a steel or stainless bolt pulls on a thin aluminium flange or sheet. A larger "
            "washer or a thicker plate helps; a stronger bolt does not."
        ),
        "formulas_latex": [
            r"d_m = \frac{s + e}{2}, \text{ or } d_w \text{ with a washer}",
            r"N_{tpb} = 0.8 \pi d_m t_p f_v, \quad U = \frac{N_t}{N_{tpb}}, \quad t_{req} = \frac{N_t}{0.8 \pi d_m f_v}",
        ],
    },
    "mechanical/A-6401": {
        "group": "aluminium-joints",
        "slug": "a-6401-gb-butt-weld",
        "featured_case": "A-6401-V1",
        "guidance": (
            "Use this for plates welded edge to edge and for full penetration tee joints. Without run-off "
            "plates both ends of the weld are lost. In T6 alloys the soft zone beside the weld breaks first, "
            "so check mechanical/A-6403 too."
        ),
        "formulas_latex": [
            r"l_w = L \text{ with run-off plates}, \text{ otherwise } L - 2 t",
            r"\sigma = \frac{N}{l_w t} + \frac{6 M}{l_w^2 t}",
            r"\tau = \frac{V}{l_w t}, \text{ or } \frac{1.5 V}{l_w t} \text{ if a moment acts}",
            r"\sigma_v = \sqrt{\sigma^2 + 3 \tau^2}",
            r"U = \max \left( \frac{\sigma}{f_{tw}}, \frac{\tau}{f_{vw}}, \frac{\sigma_v}{f_{tw}} \right), \quad N_R = l_w t f_{tw}",
        ],
    },
    "mechanical/A-6402": {
        "group": "aluminium-joints",
        "slug": "a-6402-gb-fillet-weld",
        "featured_case": "A-6402-V1",
        "guidance": (
            "Use this for lap, tee and corner joints in aluminium. The strength depends on the filler: 5356 "
            "is a little stronger than 4043 in 6061. Check the soft zone beside the weld with "
            "mechanical/A-6403 as well."
        ),
        "formulas_latex": [
            r"h_e = 0.7 h_f, \quad l_w = L - 2 h_f",
            r"\sigma_f = \frac{N}{m h_e l_w}, \quad \tau_f = \frac{V}{m h_e l_w}",
            r"\sigma_c = \sqrt{\left( \frac{\sigma_f}{\beta_f} \right)^2 + \tau_f^2} \le f_{fw}, \quad \beta_f = 1.22, \quad U = \frac{\sigma_c}{f_{fw}}",
            r"V_R = m h_e l_w f_{fw}, \quad N_R = \beta_f V_R, \quad h_{req} = h_f U",
        ],
    },
    "mechanical/A-6403": {
        "group": "aluminium-joints",
        "slug": "a-6403-gb-weld-haz",
        "featured_case": "A-6403-V1",
        "guidance": (
            "Use this after every weld check in aluminium. For T6 alloys this is usually the check that "
            "decides, not the weld. For fillet welds run it twice: at the toe through the plate and on the "
            "leg face."
        ),
        "formulas_latex": [
            r"A_f = m l t \text{ (weld toe)}, \quad A_f = m l h_f \text{ (fusion face)}",
            r"\sigma_{haz} = \frac{N}{A_f} \le f_{u,haz}, \quad \tau_{haz} = \frac{V}{A_f} \le f_{v,haz}",
            r"\sigma_v = \sqrt{\sigma_{haz}^2 + 3 \tau_{haz}^2} \le f_{u,haz}",
            r"U = \max \left( \frac{\sigma_{haz}}{f_{u,haz}}, \frac{\tau_{haz}}{f_{v,haz}}, \frac{\sigma_v}{f_{u,haz}} \right)",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
ALUMINIUM_SYMBOLS = {
    "A_en": r"A_{en}",
    "A_haz": r"A_{haz}",
    "A_pe": r"A_{pe}",
    "I_ω": r"I_{\omega}",
    "M_Rx": r"M_{Rx}",
    "M_cr": r"M_{cr}",
    "N_cb": r"N_{cb}",
    "N_tb": r"N_{tb}",
    "N_tpb": r"N_{tpb}",
    "N_vb": r"N_{vb}",
    "U_vt": r"U_{vt}",
    "W_ex": r"W_{ex}",
    "W_x1": r"W_{x1}",
    "W_x2": r"W_{x2}",
    "b_haz": r"b_{haz}",
    "b_min": r"b_{min}",
    "e_lim": r"e_{lim}",
    "f_02": r"f_{0.2}",
    "f_02haz": r"f_{0.2,haz}",
    "f_cb": r"f_{cb}",
    "f_fw": r"f_{fw}",
    "f_tb": r"f_{tb}",
    "f_tw": r"f_{tw}",
    "f_ud": r"f_{ud}",
    "f_uhaz": r"f_{u,haz}",
    "f_uhazr": r"f_{u,haz,r}",
    "f_uk": r"f_{uk}",
    "f_vb": r"f_{vb}",
    "f_vhaz": r"f_{v,haz}",
    "f_vhazr": r"f_{v,haz,r}",
    "f_vr": r"f_{vr}",
    "f_vw": r"f_{vw}",
    "h_req": r"h_{req}",
    "i_min": r"i_{min}",
    "l_0x": r"l_{0x}",
    "l_0y": r"l_{0y}",
    "l_max": r"l_{max}",
    "l_ω": r"l_{\omega}",
    "r_lim": r"r_{lim}",
    "t_ehaz": r"t_{e,haz}",
    "t_min": r"t_{min}",
    "t_req": r"t_{req}",
    "v_lim": r"v_{lim}",
    "y_max": r"y_{max}",
    "y_min": r"y_{min}",
    "ΔA": r"\Delta A",
    "Δ_f": r"\Delta_f",
    "α_T": r"\alpha_T",
    "β": r"\beta",
    "β_1": r"\beta_1",
    "β_2": r"\beta_2",
    "β_3": r"\beta_3",
    "β_lim": r"\beta_{lim}",
    "β_y": r"\beta_y",
    "γ_x1": r"\gamma_{x1}",
    "γ_x2": r"\gamma_{x2}",
    "γ_y": r"\gamma_y",
    "ε": r"\varepsilon",
    "η_0": r"\eta_0",
    "η_ax": r"\eta_{ax}",
    "η_ay": r"\eta_{ay}",
    "η_b": r"\eta_b",
    "η_e": r"\eta_e",
    "η_hx": r"\eta_{hx}",
    "η_hy": r"\eta_{hy}",
    "η_s": r"\eta_s",
    "κ_N": r"\kappa_N",
    "λ": r"\lambda",
    "λ_b": r"\lambda_b",
    "λ_lim": r"\lambda_{lim}",
    "λ_p": r"\lambda_p",
    "λ_r": r"\lambda_r",
    "λ_t": r"\lambda_t",
    "λ_x": r"\lambda_x",
    "λ_y": r"\lambda_y",
    "λ_yω": r"\lambda_{y\omega}",
    "λ_ω": r"\lambda_{\omega}",
    "ρ_A": r"\rho_A",
    "ρ_e": r"\rho_e",
    "ρ_haz": r"\rho_{haz}",
    "σ": r"\sigma",
    "σ_b": r"\sigma_b",
    "σ_c": r"\sigma_c",
    "σ_cr": r"\sigma_{cr}",
    "σ_f": r"\sigma_f",
    "σ_g": r"\sigma_g",
    "σ_haz": r"\sigma_{haz}",
    "σ_max": r"\sigma_{max}",
    "σ_min": r"\sigma_{min}",
    "σ_n": r"\sigma_n",
    "σ_v": r"\sigma_v",
    "σ_x": r"\sigma_x",
    "σ_y": r"\sigma_y",
    "τ": r"\tau",
    "τ_f": r"\tau_f",
    "τ_haz": r"\tau_{haz}",
    "φ": r"\varphi",
    "φ_b": r"\varphi_b",
    "φ_tx": r"\varphi_{tx}",
    "φ_ty": r"\varphi_{ty}",
    "φ_tyω": r"\varphi_{ty\omega}",
    "φ_x": r"\varphi_x",
    "φ_y": r"\varphi_y",
    "ψ": r"\psi",
}
