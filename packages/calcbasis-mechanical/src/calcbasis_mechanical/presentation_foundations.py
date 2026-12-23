"""Catalog presentation of the concrete foundation calculations (IDs C-1xxx to C-9xxx).

Kept apart from presentation.py, which merges it in, so that the foundation batches do not collide
with edits to the other domains.
"""

FOUNDATION_GROUPS = {
    "foundation-bearing": {
        "name": "Soil pressure and bearing capacity",
        "name_zh": "基底压力与地基承载力",
        "description": (
            "Pressure below single and strip footings, bearing capacity of soil and rock, and a weak layer "
            "below the footing."
        ),
    },
    "foundation-footings": {
        "name": "Spread footings",
        "name_zh": "扩展基础",
        "description": (
            "Plain and reinforced footings below walls and columns: height, punching, shear, moments, bars "
            "and detailing."
        ),
    },
}

FOUNDATIONS = {
    "mechanical/C-2001": {
        "group": "foundation-bearing",
        "slug": "c-2001-rectangular-base-pressure",
        "featured_case": "C-2001-V1",
        "guidance": (
            "Use this first for a footing below a column: it turns the load and the moment into the soil "
            "pressure. When the resultant leaves the middle third, one edge lifts off and the pressure at the "
            "other edge grows fast. Take the moment at the underside of the footing, with the horizontal "
            "force times the footing height."
        ),
        "formulas_latex": [
            r"p_k = \frac{N_k}{A}, \quad N_k = F_k + G_k, \quad A = b l",
            r"e = \frac{M_k}{N_k}, \quad W = \frac{l b^2}{6}",
            r"e \le \frac{b}{6}: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > \frac{b}{6}: \; p_{kmax} = \frac{2 N_k}{3 l a}, \quad a = \frac{b}{2} - e, \quad b_c = 3 a, \quad p_{kmin} = 0",
        ],
    },
    "mechanical/C-2008": {
        "group": "foundation-bearing",
        "slug": "c-2008-strip-base-pressure",
        "featured_case": "C-2008-V1",
        "guidance": (
            "Use this for a footing below a wall, one metre at a time. A wall that stands off the middle of "
            "its footing, as at a plot boundary, brings a moment of its own. Move the footing so that the "
            "resultant passes near its middle, and the soil pressure gets even."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad M_k = M_0 + F_k e_w + H_k h_H, \quad e = \frac{M_k}{N_k}",
            r"p_k = \frac{N_k}{b}",
            r"|e| \le \frac{b}{6}: \; p_{kmax} = p_k + \frac{6 |M_k|}{b^2}, \quad p_{kmin} = p_k - \frac{6 |M_k|}{b^2}",
            r"|e| > \frac{b}{6}: \; p_{kmax} = \frac{2 N_k}{3 a}, \quad a = \frac{b}{2} - |e|, \quad b_c = 3 a, \quad p_{kmin} = 0",
        ],
    },
    "mechanical/C-2101": {
        "group": "foundation-bearing",
        "slug": "c-2101-corrected-bearing-capacity",
        "featured_case": "C-2101-V1",
        "guidance": (
            "Use this with the bearing capacity from the soil report, which holds for a small plate at the "
            "surface. A real footing is wider and deeper, and both help. Soft clay and fill gain only from "
            "the depth. Ask whether the value in the report already contains the depth before you add it."
        ),
        "formulas_latex": [
            r"f_a = f_{ak} + \Delta f_b + \Delta f_d",
            r"\Delta f_b = \eta_b \gamma (b_1 - 3), \quad b_1 = \min(\max(b, 3 \text{ m}), 6 \text{ m})",
            r"\Delta f_d = \eta_d \gamma_m (d - 0.5), \quad 0 \text{ for } d < 0.5 \text{ m}",
        ],
    },
    "mechanical/C-2102": {
        "group": "foundation-bearing",
        "slug": "c-2102-capacity-from-shear-strength",
        "featured_case": "C-2102-V1",
        "guidance": (
            "Use this when the soil report gives friction angle and cohesion but no bearing capacity. It "
            "allows a small plastic zone below the edges of the footing. The load has to be nearly centred. "
            "For friction angles above 22° enter the factor for the width from the table of the code, "
            "otherwise the result is low."
        ),
        "formulas_latex": [
            r"f_a = f_b + f_d + f_c = M_b \gamma b_1 + M_d \gamma_m d + M_c c_k",
            r"k = \frac{\pi}{\cot \varphi_k + \varphi_k - \pi / 2}, \quad M_b = \frac{k}{4}, \quad M_d = 1 + k, \quad M_c = k \cot \varphi_k",
            r"\varphi_k = 0: \; M_b = 0, \quad M_d = 1, \quad M_c = \pi",
            r"b_1 = \min(b, 6 \text{ m}), \text{ for sand not below } 3 \text{ m}; \quad e \le 0.033 b",
        ],
    },
    "mechanical/C-2103": {
        "group": "foundation-bearing",
        "slug": "c-2103-rock-bearing-capacity",
        "featured_case": "C-2103-V2",
        "guidance": (
            "Use this for a footing on rock when only samples were tested in the laboratory. The joints make "
            "the rock mass weaker than a sample, so a reduction factor counts. Without local experience take "
            "the lower end of its range. Enter the single tests to get the characteristic strength with them."
        ),
        "formulas_latex": [
            r"f_a = \psi_r f_{rk}",
            r"\psi_r = 0.5 \text{ intact}, \quad 0.2 \text{ to } 0.5 \text{ fairly intact}, \quad 0.1 \text{ to } 0.2 \text{ fairly broken}",
            r"f_{rk} = \psi f_m, \quad \psi = 1 - \left( \frac{1.704}{\sqrt{n}} + \frac{4.678}{n^2} \right) \delta",
        ],
    },
    "mechanical/C-2104": {
        "group": "foundation-bearing",
        "slug": "c-2104-soil-pressure-check",
        "featured_case": "C-2104-V1",
        "guidance": (
            "Use this after the soil pressure and the bearing capacity are known. Two limits hold together: "
            "the mean pressure must stay below the bearing capacity, and the pressure at the edge below 1.2 "
            "times this value. The needed capacity tells you what the soil report has to confirm."
        ),
        "formulas_latex": [
            r"\eta_1 = \frac{p_k}{f_a}",
            r"\eta_2 = \frac{p_{kmax}}{p_{lim}}, \quad p_{lim} = 1.2 f_a",
            r"\eta = \max(\eta_1, \eta_2), \quad f_{req} = \max \left( p_k, \frac{p_{kmax}}{1.2} \right)",
        ],
    },
    "mechanical/C-2105": {
        "group": "foundation-bearing",
        "slug": "c-2105-weak-layer-check",
        "featured_case": "C-2105-V1",
        "guidance": (
            "Use this when a soft layer lies under the good soil on which the footing stands. The load "
            "spreads on its way down, and more so when the upper layer is much stiffer. A shallower footing "
            "keeps more good soil between the base and the weak layer, which often helps more than a wider "
            "one."
        ),
        "formulas_latex": [
            r"p_t = p_z + p_{cz}, \quad \eta = \frac{p_t}{f_{az}}",
            r"\text{strip: } p_z = \frac{b (p_k - p_c)}{b_z}, \quad b_z = b + 2 z \tan \theta",
            r"\text{rectangle: } p_z = \frac{l b (p_k - p_c)}{b_z (l + 2 z \tan \theta)}",
            r"f_{az} = f_{ak} + \eta_d \gamma_m (d + z - 0.5), \quad \gamma_m = \frac{p_{cz}}{d + z}",
            r"\theta = 0 \text{ for } \frac{z}{b} < 0.25, \text{ then from } \alpha_E \text{ and } \frac{z}{b}, \text{ constant for } \frac{z}{b} > 0.5",
        ],
    },
    "mechanical/C-4001": {
        "group": "foundation-footings",
        "slug": "c-4001-plain-footing-height",
        "featured_case": "C-4001-V1",
        "guidance": (
            "Use this for small houses and walls, where a footing without steel is cheaper. The footing has "
            "to be high enough for its overhang, so that the load spreads inside the material and no part of "
            "it bends. When the height gets too large, change to a reinforced footing with mechanical/C-4005."
        ),
        "formulas_latex": [
            r"H_0 = \frac{b_2}{\tan \alpha}, \quad b_2 = \frac{b - b_0}{2}",
            r"\tan \alpha = \text{allowed overhang over height, by material and } p_k",
            r"\eta = \frac{H_0}{H}, \quad b_{max} = b_0 + 2 H \tan \alpha",
        ],
    },
    "mechanical/C-4005": {
        "group": "foundation-footings",
        "slug": "c-4005-wall-strip-footing",
        "featured_case": "C-4005-V1",
        "guidance": (
            "Use this for the slab of a strip footing below a wall. Shear decides the thickness, because such "
            "slabs have no stirrups; the moment then gives the steel across the wall. For a wide footing with "
            "a light load the smallest steel decides. Put the distribution steel on top of the main bars, "
            "along the wall."
        ),
        "formulas_latex": [
            r"b_1 = \frac{b - b_w}{2}, \quad a_1 = b_1, \text{ for a brick wall } a_1 = b_1 + \frac{l_b}{4}",
            r"V_s = b_1 (p_m - g), \quad p_m = \text{mean pressure on the overhang}",
            r"V_c = 0.7 \beta_{hs} f_t h_0, \quad \beta_{hs} = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
            r"M = \frac{a_1^2 (2 p_{max} + p - 3 g)}{6}, \quad p = p_{max} - (p_{max} - p_{min}) \frac{a_1}{b}",
            r"A_{s1} = \frac{M}{0.9 f_y h_0}, \quad A_{smin} = 0.0015 h, \quad A_s = \max(A_{s1}, A_{smin}), \quad A_{sd} = 0.15 A_s",
        ],
    },
    "mechanical/C-4101": {
        "group": "foundation-footings",
        "slug": "c-4101-footing-punching",
        "featured_case": "C-4101-V1",
        "guidance": (
            "Use this to find the thickness of a footing below a column. The column tries to push a cone out "
            "of the footing, and the soil outside this cone loads its faces. Check the side with the larger "
            "overhang and, with a moment, the side with the higher pressure. Check every step of a stepped "
            "footing too."
        ),
        "formulas_latex": [
            r"F_l = p_j A_l, \quad F_c = 0.7 \beta_{hp} f_t a_m h_0, \quad \eta = \frac{F_l}{F_c}",
            r"a_b = a_t + 2 h_0, \quad a_m = \frac{a_t + a_b}{2}",
            r"A_l = c l - s^2, \quad c = \frac{b - b_t}{2} - h_0, \quad s = \frac{l - a_b}{2} \le c",
            r"A_l = c (a_b + c) \text{ for } s > c",
            r"\beta_{hp} = 1.0 \text{ for } h \le 800 \text{ mm}, \quad 0.9 \text{ for } h \ge 2000 \text{ mm}, \text{ linear between}",
        ],
    },
    "mechanical/C-4102": {
        "group": "foundation-footings",
        "slug": "c-4102-footing-column-shear",
        "featured_case": "C-4102-V1",
        "guidance": (
            "Use this for a narrow footing, where the punching cone would reach past the sides. The overhang "
            "then shears off along the whole width at the column face. Steps and slopes make the section "
            "smaller, so enter the shape of the top. For wider footings punching decides, see "
            "mechanical/C-4101."
        ),
        "formulas_latex": [
            r"V_s = p_j A_j, \quad A_j = \frac{l (b - b_t)}{2}",
            r"V_c = 0.7 \beta_{hs} f_t A_0, \quad A_0 = b_e h_0, \quad \eta = \frac{V_s}{V_c}",
            r"\beta_{hs} = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
            r"\text{stepped: } b_e = \frac{l (h_0 - h_1) + b_2 h_1}{h_0}",
            r"\text{sloped: } b_e = l \left[ 1 - 0.5 \frac{h_1}{h_0} \left( 1 - \frac{b_2}{l} \right) \right]",
        ],
    },
    "mechanical/C-4103": {
        "group": "foundation-footings",
        "slug": "c-4103-footing-moments",
        "featured_case": "C-4103-V1",
        "guidance": (
            "Use this for the moments that the bottom bars of a footing have to carry. The base is divided "
            "from the column corners to the footing corners, and each part bends the footing at one column "
            "face. Enter the soil pressures with the weight and the weight itself, or net pressures without "
            "it. The steel follows with mechanical/C-4104."
        ),
        "formulas_latex": [
            r"M_1 = \frac{a_1^2}{12} \left[ (2 l + a_t)(p_{max} + p - 2 g) + (p_{max} - p) l \right]",
            r"M_2 = \frac{(l - a_t)^2 (2 b + b_t)(p_{max} + p_{min} - 2 g)}{48}",
            r"a_1 = \frac{b - b_t}{2}, \quad p = p_{max} - (p_{max} - p_{min}) \frac{a_1}{b}, \quad g = \frac{G}{b l}",
            r"m_1 = \frac{M_1}{l}, \quad m_2 = \frac{M_2}{b}, \quad r = \frac{\max(a_1, (l - a_t) / 2)}{h} \le 2.5",
        ],
    },
    "mechanical/C-4104": {
        "group": "foundation-footings",
        "slug": "c-4104-footing-reinforcement",
        "featured_case": "C-4104-V1",
        "guidance": (
            "Use this for the bars in each direction of a footing slab. Thick footings often need only the "
            "smallest steel. In a long footing the short bars belong closer together near the column, because "
            "the load enters there. Enter the chosen bars to see whether they are enough."
        ),
        "formulas_latex": [
            r"A_{s1} = \frac{M}{0.9 f_y h_0}, \quad A_{smin} = 0.0015 b_e h, \quad A_s = \max(A_{s1}, A_{smin}), \quad a_s = \frac{A_s}{l}",
            r"\text{stepped: } b_e = \frac{l (h_0 - h_1) + b_2 h_1}{h_0}",
            r"\text{sloped: } b_e = l \left[ 1 - 0.5 \frac{h_1}{h_0} \left( 1 - \frac{b_2}{l} \right) \right]",
            r"\omega = \frac{l}{b}, \quad 2 \le \omega \le 3: \; \lambda = 1 - \frac{\omega}{6}, \quad A_{sb} = \lambda A_s \text{ in the middle width } b_b = b",
            r"A_{sp} = \frac{\pi d_s^2}{4} \cdot \frac{l}{s}, \quad \eta = \frac{A_s}{A_{sp}}",
        ],
    },
    "mechanical/C-4106": {
        "group": "foundation-footings",
        "slug": "c-4106-footing-detailing",
        "featured_case": "C-4106-V1",
        "guidance": (
            "Use this to go through a footing drawing before it leaves the office. The strength checks do not "
            "cover these rules, yet a reviewer looks at them first. The warning lists every rule that is not "
            "met. Without lean concrete below the footing the cover grows from 40 to 70 mm."
        ),
        "formulas_latex": [
            r"a_s = \frac{\pi d_s^2}{4 s}, \quad \rho = \frac{a_s}{h} \ge 0.15 \, \%",
            r"\rho_d = \frac{d_1^2 / s_1}{d_s^2 / s} \ge 15 \, \%",
            r"c_{min} = 40 \text{ mm on lean concrete}, \quad 70 \text{ mm on soil}",
            r"b \ge 2.5 \text{ m}: \; l_s = 0.9 b, \text{ bars staggered}; \quad \text{otherwise } l_s = b - 2 c",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
FOUNDATION_SYMBOLS = {
    "1/tan α": r"1 / \tan \alpha",
    "A_s1": r"A_{s1}",
    "A_sb": r"A_{sb}",
    "A_sd": r"A_{sd}",
    "A_smin": r"A_{smin}",
    "A_sp": r"A_{sp}",
    "M_b0": r"M_{b0}",
    "b_max": r"b_{max}",
    "c_min": r"c_{min}",
    "e/b": r"e / b",
    "f_a1": r"f_{a1}",
    "f_a2": r"f_{a2}",
    "f_ak": r"f_{ak}",
    "f_az": r"f_{az}",
    "f_req": r"f_{req}",
    "f_rk": r"f_{rk}",
    "f_rk0": r"f_{rk0}",
    "p_cz": r"p_{cz}",
    "p_kmax": r"p_{kmax}",
    "p_kmin": r"p_{kmin}",
    "p_lim": r"p_{lim}",
    "p_max": r"p_{max}",
    "p_min": r"p_{min}",
    "Δf_b": r"\Delta f_b",
    "Δf_d": r"\Delta f_d",
    "α_E": r"\alpha_E",
    "β_hp": r"\beta_{hp}",
    "β_hs": r"\beta_{hs}",
    "γ": r"\gamma",
    "γ_m": r"\gamma_m",
    "δ": r"\delta",
    "η": r"\eta",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "η_b": r"\eta_b",
    "η_b0": r"\eta_{b0}",
    "η_d": r"\eta_d",
    "η_d0": r"\eta_{d0}",
    "θ": r"\theta",
    "θ_0": r"\theta_0",
    "κ": r"\kappa",
    "λ": r"\lambda",
    "ρ": r"\rho",
    "ρ_d": r"\rho_d",
    "φ_k": r"\varphi_k",
    "ψ": r"\psi",
    "ψ_r": r"\psi_r",
    "ψ_r0": r"\psi_{r0}",
    "ω": r"\omega",
}
