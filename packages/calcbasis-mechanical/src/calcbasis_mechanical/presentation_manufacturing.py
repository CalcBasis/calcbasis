"""Catalog presentation of machining and manufacturing processes (IDs Y-1xxx to Y-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

MANUFACTURING_GROUPS = {
    "cutting-basics": {
        "name": "Cutting speed, force and power",
        "name_zh": "切削参数、切削力与功率",
        "description": (
            "Spindle speed, feed and removal rate, the forces between chip and tool, the specific cutting "
            "force of a material, and the power and torque that a cut needs from the machine."
        ),
    },
    "tool-life": {
        "name": "Tool life and cutting economics",
        "name_zh": "刀具寿命与切削经济性",
        "description": (
            "Cutting temperature, tool life after Taylor from tests, the change of tool life with speed, "
            "feed and depth, the cheapest and the fastest cutting speed, and the tool cost per piece."
        ),
    },
    "turning-boring": {
        "name": "Turning and boring",
        "name_zh": "车削与镗削",
        "description": (
            "Forces, power and time in turning, facing and parting, and the deflection of workpiece, tool "
            "holder and boring bar."
        ),
    },
    "milling": {
        "name": "Milling",
        "name_zh": "铣削",
        "description": (
            "Chip thickness, power and torque of milling cutters, the effective diameter of ball nose "
            "cutters, and the step over for a scallop height."
        ),
    },
}

MANUFACTURING_SYMBOLS = {
    "k_c1": r"k_{c1}",
    "k_f1": r"k_{f1}",
    "k_p1": r"k_{p1}",
    "v_ch": r"v_{ch}",
    "t_ch": r"t_{ch}",
    "v_co": r"v_{co}",
    "K_ch": r"K_{ch}",
}

MANUFACTURING = {
    "mechanical/Y-1001": {
        "group": "cutting-basics",
        "slug": "y-1001-cutting-speed-rpm",
        "featured_case": "Y-1001-V1",
        "guidance": (
            "Use this to set the spindle for a cutting speed from a tool catalogue. For a ball nose "
            "cutter find the diameter that really cuts with mechanical/Y-2106 first. For a cut that ends "
            "near the centre see mechanical/Y-2003."
        ),
        "formulas_latex": [
            r"n = \frac{1000\, v_c}{\pi D}",
            r"v_c = \frac{\pi D n}{1000}",
            r"t_1 = \frac{60}{n}",
            r"D_{min} = \frac{1000\, v_c}{\pi n_{max}}",
        ],
    },
    "mechanical/Y-1002": {
        "group": "cutting-basics",
        "slug": "y-1002-feed-per-tooth-rate",
        "featured_case": "Y-1002-V1",
        "guidance": (
            "Use this to turn a feed per tooth from a tool catalogue into the feed rate of the program. "
            "With a small radial depth the chip gets thinner than the feed; mechanical/Y-2101 gives the "
            "feed that makes up for it."
        ),
        "formulas_latex": [
            r"f = f_z z",
            r"v_f = f_z z n",
            r"t = \frac{L}{v_f}",
        ],
    },
    "mechanical/Y-1003": {
        "group": "cutting-basics",
        "slug": "y-1003-material-removal-rate",
        "featured_case": "Y-1003-V1",
        "guidance": (
            "Use this to compare cutting conditions or to size chip handling. The power for the rate "
            "comes from mechanical/Y-1205. Turning time over a length comes from mechanical/Y-2002."
        ),
        "formulas_latex": [
            r"Q = v_c a_p f \left( 1 - \frac{a_p}{D} \right) \quad \text{(turning, boring)}",
            r"Q = \frac{a_p a_e v_f}{1000} \quad \text{(milling)}",
            r"Q = \frac{v_c f \left( D^2 - d_0^2 \right)}{4 D} \quad \text{(drilling)}",
            r"t = \frac{V}{Q}, \quad m_c = \rho Q",
        ],
    },
    "mechanical/Y-1005": {
        "group": "cutting-basics",
        "slug": "y-1005-spindle-power-torque",
        "featured_case": "Y-1005-V1",
        "guidance": (
            "Use this when a cut stalls the spindle or before a heavy cut with a large tool. The force "
            "comes from mechanical/Y-2001 for turning and mechanical/Y-2103 for milling."
        ),
        "formulas_latex": [
            r"n = \frac{1000\, v_c}{\pi D}",
            r"n_b = \frac{30000\, \eta P_r}{\pi M_r}",
            r"M_c = \frac{F_c D}{2000}, \quad P_c = \frac{F_c v_c}{60000}",
            r"M_a = M_r \min \left( 1;\ \frac{n_b}{n} \right)",
            r"u = \frac{M_c}{M_a}, \quad F_{max} = \frac{2000\, M_a}{D}",
        ],
    },
    "mechanical/Y-1101": {
        "group": "cutting-basics",
        "slug": "y-1101-chip-ratio-shear-angle",
        "featured_case": "Y-1101-V1",
        "guidance": (
            "Use this to judge a cut from its chips: a thick chip means a small shear angle, a large "
            "strain and a high force. With measured forces continue with mechanical/Y-1102."
        ),
        "formulas_latex": [
            r"r = \frac{h}{h_c}, \quad \zeta = \frac{1}{r}",
            r"\tan \varphi = \frac{\cos \gamma}{\zeta - \sin \gamma}",
            r"\varepsilon = \cot \varphi + \tan(\varphi - \gamma)",
            r"v_{ch} = v_c r, \quad v_s = \frac{v_c \cos \gamma}{\cos(\varphi - \gamma)}",
        ],
    },
    "mechanical/Y-1102": {
        "group": "cutting-basics",
        "slug": "y-1102-merchant-circle-forces",
        "featured_case": "Y-1102-V1",
        "guidance": (
            "Use this to evaluate a test with a dynamometer. To estimate the forces without a test use "
            "mechanical/Y-1103, or mechanical/Y-1201 with tabled values."
        ),
        "formulas_latex": [
            r"F_t = \sqrt{F_f^2 + F_p^2}",
            r"F = F_c \sin \gamma + F_t \cos \gamma, \quad N = F_c \cos \gamma - F_t \sin \gamma",
            r"\mu = \tan \beta = \frac{F}{N}",
            r"\tan \varphi = \frac{\cos \gamma}{\zeta - \sin \gamma}",
            r"F_s = F_c \cos \varphi - F_t \sin \varphi, \quad F_n = F_c \sin \varphi + F_t \cos \varphi",
            r"\tau_s = \frac{F_s \sin \varphi}{b h}, \quad \sigma_s = \frac{F_n \sin \varphi}{b h}",
            r"s_f = \frac{F}{\zeta F_c}, \quad k_c = \frac{F_c}{b h}",
        ],
    },
    "mechanical/Y-1103": {
        "group": "cutting-basics",
        "slug": "y-1103-cutting-force-shear-strength",
        "featured_case": "Y-1103-V1",
        "guidance": (
            "Use this for a material without tabled cutting forces, or to see how rake angle and friction "
            "act on the force. With tabled values use mechanical/Y-1201, which is more reliable."
        ),
        "formulas_latex": [
            r"\varphi = 45^\circ + \frac{\gamma - \beta}{2} \quad \text{(Merchant)}",
            r"\varphi = 45^\circ + \gamma - \beta \quad \text{(Lee and Shaffer)}",
            r"\tan \varphi = \frac{\cos \gamma}{\zeta - \sin \gamma}",
            r"F_c = \frac{\tau_s a_p f \cos(\beta - \gamma)}{\sin \varphi \cos(\varphi + \beta - \gamma)}",
            r"F_t = F_c \tan(\beta - \gamma)",
            r"F_f = F_t \sin \kappa, \quad F_p = F_t \cos \kappa",
            r"\tau_s = 0.186 \cdot 9.80665\, HB",
        ],
    },
    "mechanical/Y-1107": {
        "group": "cutting-basics",
        "slug": "y-1107-entering-angle-chip-thickness",
        "featured_case": "Y-1107-V1",
        "guidance": (
            "Use this to see what a 45° or 75° tool changes: the chip gets thinner and longer, and more "
            "of the thrust bends the work. The thickness goes into mechanical/Y-1201 for the force."
        ),
        "formulas_latex": [
            r"h = f \sin \kappa, \quad b = \frac{a_p}{\sin \kappa}",
            r"A = a_p f = b h",
            r"F_f = F_t \sin \kappa, \quad F_p = F_t \cos \kappa",
            r"f_w = \frac{h_w}{\sin \kappa}",
        ],
    },
    "mechanical/Y-1201": {
        "group": "cutting-basics",
        "slug": "y-1201-specific-cutting-force-kienzle",
        "featured_case": "Y-1201-V1",
        "guidance": (
            "Use this when you know k_c1 and m_c of the material. For all three forces in turning use "
            "mechanical/Y-2001, for a milling cutter with several teeth mechanical/Y-2103."
        ),
        "formulas_latex": [
            r"k_c = k_{c1}\, h^{-m_c} \left( 1 - \frac{\gamma}{100} \right) K",
            r"F_c = k_c b h",
            r"P_c = \frac{F_c v_c}{60000}, \quad M_c = \frac{F_c D}{2000}",
        ],
    },
    "mechanical/Y-1205": {
        "group": "cutting-basics",
        "slug": "y-1205-cutting-motor-power",
        "featured_case": "Y-1205-V1",
        "guidance": (
            "Use this for a quick check of a machine with a specific cutting force or energy from a "
            "table. The removal rate comes from mechanical/Y-1003. The specific cutting force at the real "
            "chip thickness comes from mechanical/Y-1201."
        ),
        "formulas_latex": [
            r"P_c = \frac{Q k_c}{60000}",
            r"P_m = \frac{P_c}{\eta} + P_0",
            r"e = \frac{60\, P_m}{Q}",
            r"u = \frac{P_m}{P_r}, \quad Q_{max} = \frac{60000\, \eta (P_r - P_0)}{k_c}",
        ],
    },
    "mechanical/Y-1302": {
        "group": "tool-life",
        "slug": "y-1302-cutting-temperature-cook",
        "featured_case": "Y-1302-V1",
        "guidance": (
            "Use this to see how speed and feed act on the temperature and whether a tool material can "
            "stand it. The specific energy comes from mechanical/Y-1201: divide the specific cutting "
            "force in MPa by 1000."
        ),
        "formulas_latex": [
            r"\Delta t_a = \frac{u}{\rho c}",
            r"a = \frac{\lambda}{\rho c}, \quad Pe = \frac{v_c h}{a}",
            r"\Delta t_i = 0.4\, \Delta t_a\, Pe^{0.333}",
            r"t_i = t_0 + \Delta t_i",
        ],
    },
    "mechanical/Y-1304": {
        "group": "tool-life",
        "slug": "y-1304-taylor-tool-life",
        "featured_case": "Y-1304-V1",
        "guidance": (
            "Use this to get n and C from your own shop records. For another feed or depth use "
            "mechanical/Y-1305. The cheapest speed follows from mechanical/Y-1401."
        ),
        "formulas_latex": [
            r"v_c T^n = C",
            r"n = - \frac{\sum (x - x_m)(y - y_m)}{\sum (x - x_m)^2}, \quad x = \ln T, \quad y = \ln v_c",
            r"T = \left( \frac{C}{v_c} \right)^{1/n}, \quad v_w = \frac{C}{T_w^n}",
        ],
    },
    "mechanical/Y-1305": {
        "group": "tool-life",
        "slug": "y-1305-tool-life-feed-depth",
        "featured_case": "Y-1305-V1",
        "guidance": (
            "Use this to see whether more feed or more depth removes more metal per edge than more speed. "
            "The exponent of the speed follows from two tests with mechanical/Y-1304 as 1/n."
        ),
        "formulas_latex": [
            r"T = \frac{C_T}{v_c^x f^y a_p^z}",
            r"r_T = \frac{T_2}{T_1} = \left( \frac{v_1}{v_2} \right)^x \left( \frac{f_1}{f_2} \right)^y \left( \frac{a_1}{a_2} \right)^z",
            r"r_Q = \frac{v_2 f_2 a_2}{v_1 f_1 a_1}, \quad r_V = r_Q r_T",
            r"v_s = v_1 \left[ \left( \frac{f_1}{f_2} \right)^y \left( \frac{a_1}{a_2} \right)^z \right]^{1/x}",
        ],
    },
    "mechanical/Y-1401": {
        "group": "tool-life",
        "slug": "y-1401-economic-cutting-speed",
        "featured_case": "Y-1401-V1",
        "guidance": (
            "Use this to choose a speed between the cheapest and the fastest; every speed between them is "
            "reasonable, any other wastes both money and time. The exponent and constant come from "
            "mechanical/Y-1304, the cost of an edge from mechanical/Y-1404."
        ),
        "formulas_latex": [
            r"T_c = \left( \frac{1}{n} - 1 \right) \left( t_{ch} + \frac{60\, C_e}{R} \right)",
            r"T_t = \left( \frac{1}{n} - 1 \right) t_{ch}",
            r"v = \frac{C}{T^n}",
            r"t_{cut} = \frac{\pi D L}{1000\, f v}, \quad t = t_0 + t_{cut} \left( 1 + \frac{t_{ch}}{T} \right)",
            r"K = \frac{R t}{60} + \frac{C_e t_{cut}}{T}",
        ],
    },
    "mechanical/Y-1404": {
        "group": "tool-life",
        "slug": "y-1404-tool-cost-per-piece",
        "featured_case": "Y-1404-V1",
        "guidance": (
            "Use this to compare two tools by their cost per piece instead of their price. The cost of an "
            "edge goes into mechanical/Y-1401 to find the best speed."
        ),
        "formulas_latex": [
            r"C_e = \frac{P_t + (n_e - 1) C_g}{n_e} + \frac{P_h}{n_h}",
            r"N = \frac{T}{t_c}, \quad N_f = \lfloor N \rfloor",
            r"K_t = \frac{C_e}{N_u}, \quad K_{ch} = \frac{R\, t_{ch}}{60\, N_u}, \quad N_u = N_f \text{ or } N \text{ if } N < 1",
        ],
    },
    "mechanical/Y-2001": {
        "group": "turning-boring",
        "slug": "y-2001-turning-forces-power",
        "featured_case": "Y-2001-V1",
        "guidance": (
            "Use this for the load on spindle, tool holder and workpiece in turning. The passive force "
            "goes into mechanical/Y-2004 to see how far the work bends, the main force into "
            "mechanical/Y-2006 for the holder."
        ),
        "formulas_latex": [
            r"h = f \sin \kappa, \quad b = \frac{a_p}{\sin \kappa}",
            r"k_c = k_{c1}\, h^{-m_c} \left( 1 - \frac{\gamma}{100} \right) K",
            r"F_c = k_c a_p f",
            r"F_f = r_t F_c \sin \kappa, \quad F_p = r_t F_c \cos \kappa",
            r"F_f = k_{f1} b\, h^{1 - m_f} K, \quad F_p = k_{p1} b\, h^{1 - m_p} K \quad \text{(with table values)}",
            r"P_c = \frac{F_c v_c}{60000}, \quad M_c = \frac{F_c D}{2000}, \quad P_m = \frac{P_c}{\eta}",
        ],
    },
    "mechanical/Y-2002": {
        "group": "turning-boring",
        "slug": "y-2002-turning-time-passes",
        "featured_case": "Y-2002-V1",
        "guidance": (
            "Use this for the time of a turning operation. For facing and parting, where the diameter "
            "changes during the cut, use mechanical/Y-2003."
        ),
        "formulas_latex": [
            r"i = \left\lceil \frac{|D_1 - D_2|}{2 a_p} \right\rceil",
            r"n = \min \left( \frac{1000\, v_c}{\pi D};\ n_{max} \right)",
            r"t_c = \sum \frac{L + L_a + L_o}{f n}",
            r"t = t_c + i t_r",
        ],
    },
    "mechanical/Y-2003": {
        "group": "turning-boring",
        "slug": "y-2003-facing-parting-time",
        "featured_case": "Y-2003-V1",
        "guidance": (
            "Use this to see what constant surface speed saves in facing, and for the time of a parting "
            "cut. For turning along the axis use mechanical/Y-2002."
        ),
        "formulas_latex": [
            r"n_1 = \min \left( \frac{1000\, v_c}{\pi D_1};\ n_{max} \right)",
            r"D_g = \frac{1000\, v_c}{\pi n_{max}}",
            r"t_n = \frac{(D_1 - D_2)/2 + L_a}{f n_1}",
            r"t_v = \frac{L_a}{f n_1} + \frac{\pi \left( D_1^2 - D_m^2 \right)}{4000\, f v_c} + \frac{D_m - D_2}{2 f n_{max}}",
            r"D_m = \min \left( D_1;\ \max(D_2;\ D_g) \right)",
            r"s = 1 - \frac{t_v}{t_n}",
        ],
    },
    "mechanical/Y-2004": {
        "group": "turning-boring",
        "slug": "y-2004-turned-workpiece-deflection",
        "featured_case": "Y-2004-V1",
        "guidance": (
            "Use this to decide whether a shaft needs a centre or a steady rest. The passive force comes "
            "from mechanical/Y-2001; an entering angle near 90° lowers it, see mechanical/Y-1107."
        ),
        "formulas_latex": [
            r"I = \frac{\pi \left( D^4 - d^4 \right)}{64}",
            r"\delta = \frac{F_p x^3}{3 E I} \quad \text{(chuck)}",
            r"\delta = \frac{F_p x^3 (L - x)^2 (4 L - x)}{12 E I L^3} \quad \text{(chuck and centre)}",
            r"\delta = \frac{F_p x^2 (L - x)^2}{3 E I L} \quad \text{(between centres)}",
            r"e = 2 \delta, \quad k = \frac{F_p}{\delta}, \quad F_a = \frac{k e_a}{2}",
        ],
    },
    "mechanical/Y-2006": {
        "group": "turning-boring",
        "slug": "y-2006-toolholder-bending-overhang",
        "featured_case": "Y-2006-V1",
        "guidance": (
            "Use this to choose holder size and overhang. The forces come from mechanical/Y-2001. For a "
            "round bar inside a bore use mechanical/Y-2007."
        ),
        "formulas_latex": [
            r"\sigma = \frac{6 F_c l}{b h^2} + \frac{6 F_f l}{h b^2}",
            r"\delta = \frac{4 F_c l^3}{E b h^3}, \quad \delta_f = \frac{4 F_f l^3}{E h b^3}",
            r"k = \frac{F_c}{\delta}, \quad u = \frac{\sigma}{\sigma_a}",
            r"l_\sigma = l\, \frac{\sigma_a}{\sigma}, \quad l_\delta = l \left( \frac{\delta_a}{\delta} \right)^{1/3}",
        ],
    },
    "mechanical/Y-2007": {
        "group": "turning-boring",
        "slug": "y-2007-boring-bar-deflection",
        "featured_case": "Y-2007-V1",
        "guidance": (
            "Use this to compare bar diameter, overhang and material: stiffness falls with the third "
            "power of the overhang and grows with the fourth power of the diameter. The forces come from "
            "mechanical/Y-2001."
        ),
        "formulas_latex": [
            r"I = \frac{\pi \left( D^4 - d^4 \right)}{64}, \quad k = \frac{3 E I}{L^3}",
            r"\delta_p = \frac{F_p}{k}, \quad e = 2 \delta_p, \quad \delta_c = \frac{F_c}{k}",
            r"\sigma = \frac{\sqrt{F_c^2 + F_p^2}\, L D}{2 I}",
            r"f_1 = \frac{1}{2 \pi} \sqrt{\frac{k}{m_h + 0.2427\, m}}",
        ],
    },
    "mechanical/Y-2101": {
        "group": "milling",
        "slug": "y-2101-milling-chip-thickness",
        "featured_case": "Y-2101-V1",
        "guidance": (
            "Use this to raise the feed when the radial width is small, so that the chip does not get too "
            "thin. The feed rate then follows from mechanical/Y-1002, the power from mechanical/Y-2103."
        ),
        "formulas_latex": [
            r"\varphi_s = \arccos \left( 1 - \frac{2 a_e}{D} \right) \quad \text{(side)}",
            r"\varphi_s = 2 \arcsin \frac{a_e}{D} \quad \text{(centred)}",
            r"z_e = \frac{z \varphi_s}{360^\circ}",
            r"h_{max} = f_z \sin \kappa \sin \varphi_s, \quad \text{or } f_z \sin \kappa \text{ if centred or } \varphi_s \ge 90^\circ",
            r"h_m = \frac{2 f_z a_e \sin \kappa}{D \varphi_s}, \quad \varphi_s \text{ in radians}",
        ],
    },
    "mechanical/Y-2103": {
        "group": "milling",
        "slug": "y-2103-milling-power-torque",
        "featured_case": "Y-2103-V1",
        "guidance": (
            "Use this before a heavy milling cut to see whether spindle and motor can hold it. Compare "
            "torque and speed with the machine in mechanical/Y-1005."
        ),
        "formulas_latex": [
            r"n = \frac{1000\, v_c}{\pi D}, \quad v_f = f_z z n, \quad Q = \frac{a_p a_e v_f}{1000}",
            r"h_m = \frac{2 f_z a_e \sin \kappa}{D \varphi_s}, \quad \varphi_s \text{ in radians}",
            r"k_c = k_{c1}\, h_m^{-m_c} \left( 1 - \frac{\gamma}{100} \right) K",
            r"P_c = \frac{Q k_c}{60000}, \quad M_c = \frac{30000\, P_c}{\pi n}, \quad F_m = \frac{2000\, M_c}{D}",
            r"F_z = k_{c1}\, h_{max}^{1 - m_c} \left( 1 - \frac{\gamma}{100} \right) K \frac{a_p}{\sin \kappa}",
            r"P_m = \frac{P_c}{\eta}",
        ],
    },
    "mechanical/Y-2106": {
        "group": "milling",
        "slug": "y-2106-ball-nose-effective-diameter",
        "featured_case": "Y-2106-V1",
        "guidance": (
            "Use this in finishing with a ball nose cutter, where the nominal diameter gives far too low "
            "a cutting speed. The step over for a wanted surface comes from mechanical/Y-2107."
        ),
        "formulas_latex": [
            r"\theta = \arccos \left( 1 - \frac{2 a_p}{D} \right)",
            r"D_e = D \sin(\beta + \theta), \quad \text{or } D \text{ if } \beta + \theta \ge 90^\circ",
            r"D_e = 2 \sqrt{a_p (D - a_p)} \quad \text{for } \beta = 0",
            r"n = \min \left( \frac{1000\, v_c}{\pi D_e};\ n_{max} \right)",
        ],
    },
    "mechanical/Y-2107": {
        "group": "milling",
        "slug": "y-2107-scallop-height-stepover",
        "featured_case": "Y-2107-V1",
        "guidance": (
            "Use this to set the step over of a finishing program. The ridge height is not the roughness "
            "Ra, which is about a quarter of it for such a profile. The spindle speed comes from "
            "mechanical/Y-2106."
        ),
        "formulas_latex": [
            r"s = D_f + 2 \sqrt{h (2 r - h)} \quad \text{(flat)}",
            r"s = 4 \rho \arcsin \sqrt{\frac{h (2 r - h)}{4 (\rho + r)(\rho + h)}} \quad \text{(convex)}",
            r"s = 4 \rho \arcsin \sqrt{\frac{h (2 r - h)}{4 (\rho - r)(\rho - h)}} \quad \text{(concave)}",
            r"N = \left\lceil \frac{B}{s} \right\rceil",
        ],
    },
}
