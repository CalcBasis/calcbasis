"""Catalog presentation of the concrete structure calculations (IDs R-1xxx to R-9xxx).

Kept apart from presentation.py, which merges it in, so that the concrete batches do not collide
with edits to the other domains.
"""

CONCRETE_GROUPS = {
    "concrete-analysis": {
        "name": "Analysis of concrete beams and frames",
        "name_zh": "混凝土梁与框架分析",
        "description": (
            "What a beam or frame has to carry and which part of the slab helps it: flange widths, spans, "
            "moments and stiffness."
        ),
    },
    "concrete-bending": {
        "name": "Concrete beams in bending",
        "name_zh": "混凝土梁受弯",
        "description": (
            "Bars of rectangular, T- and I-sections, strength of a given section, limit depth of the "
            "compressed zone, and the number and place of the bars."
        ),
    },
    "concrete-shear": {
        "name": "Concrete beams in shear",
        "name_zh": "混凝土梁受剪",
        "description": (
            "Least section, stirrups, their spacing and diameter, and the steel that hangs up a load from another beam."
        ),
    },
    "concrete-torsion": {
        "name": "Concrete beams in torsion",
        "name_zh": "混凝土梁受扭",
        "description": (
            "Torsion modulus and section limits, and closed stirrups and bars for torsion alone and together "
            "with shear and bending."
        ),
    },
    "concrete-cracks": {
        "name": "Cracks and deflection of concrete beams",
        "name_zh": "混凝土梁裂缝与挠度",
        "description": ("Crack width, stiffness of the cracked beam, and the deflection after some years of load."),
    },
}

CONCRETES = {
    "mechanical/R-1409": {
        "group": "concrete-analysis",
        "slug": "r-1409-tee-flange-width",
        "featured_case": "R-1409-V1",
        "guidance": (
            "Use this first for a beam that is cast with its slab. Only a strip of the slab works with the "
            "beam, because the stress fades with the distance from the web. The code gives up to three limits "
            "and the smallest counts. For beams set apart from each other the slab thickness often decides."
        ),
        "formulas_latex": [
            r"b'_f = \min(b_1, b_2, b_3, b_a)",
            r"b_1 = \frac{l_0}{3}; \quad \text{inverted L: } b_1 = \frac{l_0}{6}",
            r"b_2 = b + s_n; \quad \text{inverted L: } b_2 = b + \frac{s_n}{2}; \quad \text{not for a separate beam}",
            r"r_f = \frac{h'_f}{h_0}",
            r"\text{ribbed floor, } r_f < 0.1: \; b_3 = b + 12 h'_f; \quad \text{inverted L: } b_3 = b + 5 h'_f",
            r"\text{separate beam: } b_3 = b + 12 h'_f \text{ for } r_f \ge 0.1, \quad b + 6 h'_f \text{ for } r_f \ge 0.05, \quad \text{else } b",
            r"b_o = \frac{b'_f - b}{2}; \quad \text{inverted L: } b_o = b'_f - b",
        ],
    },
    "mechanical/R-2001": {
        "group": "concrete-bending",
        "slug": "r-2001-tee-section-bending",
        "featured_case": "R-2001-V1",
        "guidance": (
            "Use this to find the bars of a floor beam at midspan, where the slab is compressed. Most such "
            "beams keep the compressed zone inside the slab and then act like a wide rectangle. When the "
            "moment is too large, the result adds compression steel, but a deeper beam is mostly the better "
            "answer."
        ),
        "formulas_latex": [
            r"h_0 = h - a_s, \quad M_f = \alpha_1 f_c b'_f h'_f \left( h_0 - \frac{h'_f}{2} \right)",
            r"M \le M_f: \; x = h_0 \left( 1 - \sqrt{1 - \frac{2 M}{\alpha_1 f_c b'_f h_0^2}} \right), \quad A_M = \frac{\alpha_1 f_c b'_f x}{f_y}",
            r"M > M_f: \; M_w = M - \alpha_1 f_c (b'_f - b) h'_f \left( h_0 - \frac{h'_f}{2} \right)",
            r"x = h_0 \left( 1 - \sqrt{1 - \frac{2 M_w}{\alpha_1 f_c b h_0^2}} \right), \quad A_M = \frac{\alpha_1 f_c (b x + (b'_f - b) h'_f)}{f_y}",
            r"x > \xi_b h_0: \; x = \xi_b h_0, \quad A'_s = \frac{M - M_1}{f_y (h_0 - a'_s)}, \text{ added to } A_M",
            r"A_{min} = \rho_{min} (b h + (b_f - b) h_f), \quad \rho_{min} = \max \left( 0.20 \, \%, \; 45 \frac{f_t}{f_y} \, \% \right)",
            r"A_s = \max(A_M, A_{min})",
        ],
    },
    "mechanical/R-2002": {
        "group": "concrete-bending",
        "slug": "r-2002-beam-bending-capacity",
        "featured_case": "R-2002-V1",
        "guidance": (
            "Use this to check a beam that exists or whose bars are already chosen. It works for rectangles, "
            "T-beams and I-sections, with or without bars on the compressed side. A warning tells you when "
            "the beam has so much steel that the concrete would crush before the bars yield."
        ),
        "formulas_latex": [
            r"h_0 = h - a_s",
            r"\alpha_1 f_c A_c = f_y (A_s - A'_s), \quad A_c = \text{compressed area of depth } x, \quad x \le \xi_b h_0",
            r"x \le h'_f: \; A_c = b'_f x; \quad x > h'_f: \; A_c = b x + (b'_f - b) h'_f",
            r"M_u = \alpha_1 f_c A_c z_c + f_y A'_s (h_0 - a'_s), \quad z_c = \text{lever arm of } A_c \text{ to the tension bars}",
            r"x < 2 a'_s: \; M_u = f_y A_s (h - a_s - a'_s), \text{ or without } A'_s \text{ if this gives more}",
            r"\eta = \frac{M}{M_u}",
            r"A_{min} = \rho_{min} (b h + (b_f - b) h_f)",
        ],
    },
    "mechanical/R-2003": {
        "group": "concrete-bending",
        "slug": "r-2003-limit-depth-stress",
        "featured_case": "R-2003-V1",
        "guidance": (
            "Use this for the line between a ductile and a brittle section. Below the limit depth the bars "
            "yield first and the beam gives a warning before it fails. The second part gives the stress in "
            "any layer of bars, which columns with a small eccentricity and beams with several layers need."
        ),
        "formulas_latex": [
            r"\varepsilon_{cu} = 0.0033 - (f_{cu,k} - 50) \cdot 10^{-5} \le 0.0033",
            r"\xi_b = \frac{\beta_1}{1 + \dfrac{\varepsilon_r}{\varepsilon_{cu}} + \dfrac{f_y - \sigma_{p0}}{E_s \varepsilon_{cu}}}, \quad \varepsilon_r = 0 \text{ with a yield point, else } 0.002",
            r"x_b = \xi_b h_{0i}, \quad x_n = \frac{x}{\beta_1}",
            r"\sigma_s = E_s \varepsilon_{cu} \left( \frac{\beta_1 h_{0i}}{x} - 1 \right) + \sigma_{p0}, \quad -f_y \le \sigma_s \le f_y",
            r"\sigma_l = \frac{f_y - \sigma_{p0}}{\xi_b - \beta_1} \left( \frac{x}{h_{0i}} - \beta_1 \right) + \sigma_{p0}, \text{ same limits}",
            r"\rho_{max} = \xi_b \frac{\alpha_1 f_c}{f_y}",
            r"\text{tendon: lower limit } \sigma_{p0} - f'_{py}",
        ],
    },
    "mechanical/R-2004": {
        "group": "concrete-bending",
        "slug": "r-2004-beam-bar-spacing",
        "featured_case": "R-2004-V1",
        "guidance": (
            "Use this after the steel area is known, to turn it into bars that fit. The concrete has to flow "
            "between the bars, so the gaps have a smallest size, and it is larger at the top where the "
            "concrete is poured in. When the bars do not fit, use two layers or thicker bars."
        ),
        "formulas_latex": [
            r"A_s = n m \frac{\pi d^2}{4}",
            r"A_{min} = \max \left( 0.20 \, \%, \; 45 \frac{f_t}{f_y} \, \% \right) (b h + (b_f - b) h_f)",
            r"A_{max} = \frac{\xi_b \alpha_1 f_c b h_0}{f_y}, \quad h_0 = h - a_s",
            r"s_c = \frac{b_f - 2 c_1 - n d}{n - 1}, \quad b_f = b \text{ without a flange}",
            r"s_{min} = \max(25 \text{ mm}, d) \text{ at the bottom}, \quad \max(30 \text{ mm}, 1.5 d) \text{ at the top}",
            r"n_{max} = \left\lfloor \frac{b_f - 2 c_1 + s_{min}}{d + s_{min}} \right\rfloor",
            r"d_h = 8 \text{ mm for } l_0 < 4 \text{ m}, \quad 10 \text{ mm up to } 6 \text{ m}, \quad 12 \text{ mm above}",
            r"A_t = \frac{A_s}{4}, \quad l_t = \frac{l_0}{5}",
        ],
    },
    "mechanical/R-2007": {
        "group": "concrete-bending",
        "slug": "r-2007-beam-side-bars",
        "featured_case": "R-2007-V1",
        "guidance": (
            "Use this for beams with a web of 450 mm or more. Without bars on the sides, shrinkage opens wide "
            "cracks halfway up the web, between the well reinforced bottom and the slab. The result gives the "
            "number of bars on each side. With a cover above 50 mm it also sizes the wire mesh in the cover."
        ),
        "formulas_latex": [
            r"h_w = h_0 - h'_f; \quad \text{with a tension flange } h_w = h - h'_f - h_f",
            r"h_w \ge 450 \text{ mm}: \; A_w = 0.1 \, \% \cdot b h_w",
            r"n_A = \left\lceil \frac{A_w}{\pi d^2 / 4} \right\rceil",
            r"n_s = \left\lceil \frac{h_w}{200 \text{ mm}} \right\rceil - 1",
            r"n = \max(n_A, n_s), \quad s = \frac{h_w}{n + 1}, \quad A_c = n \frac{\pi d^2}{4}",
            r"c > 50 \text{ mm}: \; a_m = 1 \, \% \cdot c, \quad s_m = \frac{\pi d_m^2}{4 a_m} \le 150 \text{ mm}, \quad h_m = \frac{2 h}{3}",
        ],
    },
    "mechanical/R-2101": {
        "group": "concrete-shear",
        "slug": "r-2101-shear-section-limit",
        "featured_case": "R-2101-V1",
        "guidance": (
            "Use this before you size any stirrups. The concrete of the web is squeezed between the sloping "
            "cracks, and no amount of stirrups helps when it crushes. The least width tells you at once how "
            "much wider the beam has to be. Thin webs of I-beams get a lower limit."
        ),
        "formulas_latex": [
            r"V_{max} = k_s \beta_c f_c b h_0, \quad \eta = \frac{V}{V_{max}}",
            r"r_w = \frac{h_w}{b}, \quad h_w = h_0 - h'_f; \quad \text{with a tension flange } h_w = h - h'_f - h_f",
            r"k_s = 0.25 \text{ for } r_w \le 4, \quad 0.20 \text{ for } r_w \ge 6, \text{ linear between}; \quad 0.30 \text{ in place of } 0.25 \text{ where note 1 holds}",
            r"\beta_c = 1.0 \text{ up to C50}, \quad 0.8 \text{ for C80, linear between}",
            r"V_{max}(b_{min}) = V",
        ],
    },
    "mechanical/R-2102": {
        "group": "concrete-shear",
        "slug": "r-2102-beam-shear-stirrups",
        "featured_case": "R-2102-V1",
        "guidance": (
            "Use this for the stirrups of a beam near its supports. Leave the spacing out to get the largest "
            "one that is allowed, or enter your own to see how much shear the beam carries. For a beam apart "
            "from a slab with a heavy point load choose the concentrated load, because such a load close to "
            "the support is harder on the concrete."
        ),
        "formulas_latex": [
            r"V_c = \alpha_{cv} f_t b h_0; \quad \alpha_{cv} = 0.7, \text{ for concentrated loads } \frac{1.75}{\lambda + 1}",
            r"\lambda = \frac{a}{h_0}, \quad 1.5 \le \lambda \le 3",
            r"V_s = f_{yv} \frac{A_{sv}}{s} h_0, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"V_u = \min(V_c + V_s, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"V_{max} = k_s \beta_c f_c b h_0, \quad k_s = 0.25 \text{ for } \frac{h_w}{b} \le 4, \quad 0.20 \text{ for } \frac{h_w}{b} \ge 6",
            r"a_n = \max \left( \frac{V - V_c}{f_{yv} h_0}, \rho_{svm} b \right)",
            r"\rho_{svm} = 0.24 \frac{f_t}{f_{yv}} \text{ for } V > 0.7 f_t b h_0, \text{ else } 0",
            r"s_{max} = \min \left( \frac{A_{sv}}{a_n}, s_t \right), \; s_t \text{ from Table 9.2.9}; \quad a_v = \frac{A_{sv}}{s}, \quad \rho_{sv} = \frac{A_{sv}}{b s}",
        ],
    },
    "mechanical/R-2106": {
        "group": "concrete-shear",
        "slug": "r-2106-stirrup-detailing-rules",
        "featured_case": "R-2106-V1",
        "guidance": (
            "Use this for the parts of a beam where the strength asks for few stirrups or none. The spacing "
            "must stay small enough that every sloping crack meets a stirrup. Compression bars need closer "
            "stirrups, or they buckle out of the beam. Enter your stirrups to have them compared with the "
            "rules."
        ),
        "formulas_latex": [
            r"r_v = \frac{V}{f_t b h_0}",
            r"r_v > 0.7: \; s_{max} = 150, 200, 250, 300 \text{ mm for } h \le 300, 500, 800 \text{ mm and above}",
            r"r_v \le 0.7: \; s_{max} = 200, 300, 350, 400 \text{ mm}",
            r"\text{compression bars: } s_{max} \le 15 d_1 \text{ and } 400 \text{ mm}; \quad \text{more than 5 bars above 18 mm: } 10 d_1",
            r"d_{min} = 6 \text{ mm}, \quad 8 \text{ mm for } h > 800 \text{ mm}, \quad \frac{d_2}{4} \text{ with compression bars}",
            r"\rho_{svm} = 0.24 \frac{f_t}{f_{yv}} \text{ for } r_v > 0.7, \text{ else } 0",
            r"\rho_{sv} = \frac{n \pi d_v^2}{4 b s}, \quad l_e = \frac{l_0}{4}",
        ],
    },
    "mechanical/R-2107": {
        "group": "concrete-shear",
        "slug": "r-2107-hanger-steel",
        "featured_case": "R-2107-V1",
        "guidance": (
            "Use this where a secondary beam sits in the side of a main beam. Its load enters near the bottom "
            "and would tear the lower part off, so extra steel has to lift it to the top. Extra stirrups are "
            "the first choice. Add bent hanger bars when the stirrups no longer fit into the short zone "
            "beside the beam."
        ),
        "formulas_latex": [
            r"A_{sv} = \frac{F}{f_{yv}}, \quad F_1 = n \frac{\pi d_v^2}{4} f_{yv}",
            r"\text{without hanger bars: } n_t = 2 \left\lceil \frac{F}{2 F_1} \right\rceil",
            r"\text{with hanger bars: } n_t = n_v",
            r"F_v = \min(n_t F_1, F), \quad F_b = F - F_v",
            r"A_{sb} = \frac{F_b}{f_{yv} \sin \alpha}, \quad n_s = \left\lceil \frac{A_{sb}}{2 \pi d_s^2 / 4} \right\rceil",
            r"s = 2 h_1 + 3 b, \quad s_1 = h_1 + b, \quad s_v = \frac{s_1}{n_t / 2}",
        ],
    },
    "mechanical/R-2201": {
        "group": "concrete-torsion",
        "slug": "r-2201-torsion-modulus-limits",
        "featured_case": "R-2201-V1",
        "guidance": (
            "Use this first when a beam is twisted, as an edge beam with a slab on one side. It answers three "
            "questions: is the section large enough, does the torsion need reinforcement by calculation, and "
            "is it so small that you may leave it out. Then go on with mechanical/R-2205."
        ),
        "formulas_latex": [
            r"\text{rectangle: } W_t = \frac{b^2}{6} (3 h - b), \; b \text{ the short side}",
            r"\text{T and I: } W_t = W_{tw} + W'_{tf} + W_{tf}, \quad W'_{tf} = \frac{h'^2_f}{2} (b'_f - b), \quad W_{tf} = \frac{h_f^2}{2} (b_f - b)",
            r"\text{box: } W_t = \frac{b^2}{6} (3 h - b) - \frac{(b - 2 t_w)^2}{6} (3 h_w - (b - 2 t_w))",
            r"\eta_1 = \frac{1}{\tau_1} \left( \frac{V}{b_w h_0} + \frac{T}{0.8 W_t} \right), \quad \tau_1 = k_s \beta_c f_c",
            r"k_s = 0.25 \text{ for } r_w \le 4, \quad 0.20 \text{ for } r_w = 6, \text{ linear between}",
            r"\tau = \frac{V}{b_w h_0} + \frac{T}{W_t}, \quad \eta_2 = \frac{\tau}{\tau_2}, \quad \tau_2 = 0.7 f_t + 0.07 \frac{N}{b_w h_0}, \quad N \le 0.3 f_c A",
            r"b_w = b, \text{ box: } 2 t_w; \quad r_w = \frac{h_w}{b}, \text{ box: } \frac{h_w}{t_w}",
            r"T_0 = 0.175 \alpha_h f_t W_t, \quad \alpha_h = \frac{2.5 t_w}{b} \le 1",
        ],
    },
    "mechanical/R-2202": {
        "group": "concrete-torsion",
        "slug": "r-2202-torsion-reinforcement",
        "featured_case": "R-2202-V1",
        "guidance": (
            "Use this for a member that is only twisted. That is rare in buildings, but the result shows how "
            "torsion steel works: closed stirrups and bars around the whole edge, both of them needed. For a "
            "beam that also carries loads use mechanical/R-2205, which adds bending and shear."
        ),
        "formulas_latex": [
            r"W_t = \sum W_{ti}, \quad T_i = T \frac{W_{ti}}{W_t}, \quad T_c = 0.35 f_t W_t",
            r"a_i = \frac{T_i - 0.35 f_t W_{ti}}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}",
            r"A_{li} = \frac{\zeta f_{yv} a_i u_{cor}}{f_y}",
            r"A_{cor} = b_{cor} h_{cor}, \quad u_{cor} = 2 (b_{cor} + h_{cor}), \text{ inside the stirrup of each rectangle}",
            r"a_i \ge 0.28 \frac{f_t}{f_{yv}} \cdot \frac{b_i}{2}",
            r"A_{li} \ge 0.6 \sqrt{2} \frac{f_t}{f_y} b_i h_i, \text{ and } \zeta \ge 0.6 \text{ with the bars that are chosen}",
            r"s_i = \frac{\pi d_v^2 / 4}{a_i}, \text{ not above Table 9.2.9}",
            r"T_{max} = 0.8 W_t k_s \beta_c f_c, \quad \eta = \frac{T}{T_{max}}",
        ],
    },
    "mechanical/R-2204": {
        "group": "concrete-torsion",
        "slug": "r-2204-shear-torsion-stirrups",
        "featured_case": "R-2204-V1",
        "guidance": (
            "Use this for a rectangular beam with shear and torsion. Both use the same concrete, so the code "
            "lowers the part that the concrete takes from each. On one side of the beam the two stresses add "
            "up, and the outer stirrup leg has to carry both. Inner legs help against shear alone."
        ),
        "formulas_latex": [
            r"\beta_t = \frac{1.5}{1 + 0.5 \dfrac{V W_t}{T b h_0}}, \text{ concentrated loads: } 0.2 (\lambda + 1) \text{ in place of } 0.5; \quad 0.5 \le \beta_t \le 1",
            r"V_c = (1.5 - \beta_t) \alpha_{cv} f_t b h_0, \quad \alpha_{cv} = 0.7 \text{ or } \frac{1.75}{\lambda + 1}",
            r"T_c = \beta_t \cdot 0.35 f_t W_t",
            r"a_v = \frac{V - V_c}{f_{yv} h_0}, \quad a_t = \frac{T - T_c}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}",
            r"a_o = \max \left( \frac{a_v}{n} + a_t, a_m \right), \quad a_m = 0.28 \frac{f_t}{f_{yv}} \cdot \frac{b}{2}, \quad s = \frac{\pi d_v^2 / 4}{a_o}, \text{ not above Table 9.2.9}",
            r"A_{stl} = \max \left( \frac{\zeta f_{yv} a_t u_{cor}}{f_y}, A_m \right), \quad A_m = 0.6 \sqrt{\frac{T}{V b}} \cdot \frac{f_t}{f_y} b h, \quad \frac{T}{V b} \le 2",
            r"\eta = \frac{1}{k_s \beta_c f_c} \left( \frac{V}{b h_0} + \frac{T}{0.8 W_t} \right)",
        ],
    },
    "mechanical/R-2205": {
        "group": "concrete-torsion",
        "slug": "r-2205-bending-shear-torsion",
        "featured_case": "R-2205-V1",
        "guidance": (
            "Use this for an edge beam or a beam that carries a balcony slab: it gives all bars of the "
            "section in one go. The torsion bars stand around the whole edge, and the part at the bottom is "
            "added to the bars for bending. Small torsion or small shear is left out where the code allows "
            "it, and a warning says so."
        ),
        "formulas_latex": [
            r"T \le 0.175 f_t W_t: \text{ bending and shear alone}; \quad V \le 0.35 f_t b h_0 \left( \text{concentrated loads } \frac{0.875}{\lambda + 1} \right): \text{ bending and torsion alone}",
            r"A_s \text{ from } M \text{ as in R-2001}, \quad A_s \ge \rho_{min} (b h + (b_f - b) h_f)",
            r"T_w = T \frac{W_{tw}}{W_t}, \quad \beta_t \text{ with } T_w \text{ and } W_{tw} \text{ as in R-2204}",
            r"a_v = \frac{V - (1.5 - \beta_t) \alpha_{cv} f_t b h_0}{f_{yv} h_0}",
            r"a_t = \frac{T_w - \beta_t \cdot 0.35 f_t W_{tw}}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}, \quad A_{stl} = \frac{\zeta f_{yv} a_t u_{cor}}{f_y} \ge 0.6 \sqrt{\frac{T}{V b}} \cdot \frac{f_t}{f_y} b h",
            r"a_o = \frac{a_v}{n} + a_t \ge 0.28 \frac{f_t}{f_{yv}} \cdot \frac{b}{2}, \quad s = \frac{\pi d_v^2 / 4}{a_o}, \text{ not above Table 9.2.9}",
            r"A_b = A_s + k_e A_{stl}, \quad A_t = A'_s + k_e A_{stl}, \quad k_e = \frac{b_{cor} + h_{cor} / (m - 1)}{u_{cor}}",
            r"A_m = \frac{2 h_{cor}}{(m - 1) u_{cor}} A_{stl}, \text{ levels at most } 200 \text{ mm and } b \text{ apart}",
            r"\text{flanges: torsion alone as in R-2202}",
        ],
    },
    "mechanical/R-2401": {
        "group": "concrete-cracks",
        "slug": "r-2401-tee-crack-width",
        "featured_case": "R-2401-V1",
        "guidance": (
            "Use this for beams with bars of several sizes, for T- and I-sections, and for crane beams. Take "
            "the moment of the quasi-permanent loads. Many thin bars give finer cracks than a few thick ones "
            "with the same area, so change the bars first when the crack is too wide."
        ),
        "formulas_latex": [
            r"w_{max} = k_r \cdot 1.9 \psi \frac{\sigma_{sq}}{E_s} \left( 1.9 c_s + 0.08 \frac{d_{eq}}{\rho_{te}} \right)",
            r"\sigma_{sq} = \frac{M_q}{0.87 h_0 A_s}, \quad A_s = \sum n_i \frac{\pi d_i^2}{4}",
            r"\psi = 1.1 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1, \quad \psi = 1 \text{ for repeated load}",
            r"\rho_{te} = \frac{A_s}{A_{te}} \ge 0.01, \quad A_{te} = 0.5 b h + (b_f - b) h_f",
            r"d_{eq} = \frac{\sum n_i d_i^2}{\nu \sum n_i d_i}, \quad \nu = 1.0 \text{ ribbed}, \; 0.7 \text{ plain}, \; 0.8 \text{ epoxy}",
            r"k_r = 0.85 \text{ for a crane beam}, \; 0.7 \text{ with a mesh}, \text{ the product for both, else } 1; \quad \eta = \frac{w_{max}}{w_{lim}}",
        ],
    },
    "mechanical/R-2402": {
        "group": "concrete-cracks",
        "slug": "r-2402-cracked-beam-stiffness",
        "featured_case": "R-2402-V1",
        "guidance": (
            "Use this for the stiffness of a beam that has cracked. It is often only a third to a half of the "
            "stiffness of the plain concrete section, and the share in the result shows it. The slab of a "
            "T-beam helps a little, more steel helps more. Go on with mechanical/R-2403 for the deflection."
        ),
        "formulas_latex": [
            r"B_s = \frac{E_s A_s h_0^2}{1.15 \psi + 0.2 + \dfrac{6 \alpha_E \rho}{1 + 3.5 \gamma'_f}}",
            r"\sigma_{sq} = \frac{M_q}{0.87 h_0 A_s}",
            r"\psi = 1.1 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1",
            r"\rho_{te} = \frac{A_s}{A_{te}} \ge 0.01, \quad A_{te} = 0.5 b h + (b_f - b) h_f",
            r"\alpha_E = \frac{E_s}{E_c}, \quad \rho = \frac{A_s}{b h_0}",
            r"\gamma'_f = \frac{(b'_f - b) h'_f}{b h_0}, \quad h'_f \le 0.2 h_0",
            r"B_0 = E_c I \text{ of the concrete alone}, \quad k_B = \frac{B_s}{B_0}",
        ],
    },
    "mechanical/R-2403": {
        "group": "concrete-cracks",
        "slug": "r-2403-long-term-deflection",
        "featured_case": "R-2403-V1",
        "guidance": (
            "Use this for the sag that people will see after some years. Concrete creeps under a load that "
            "stays, so the deflection about doubles; bars on the compressed side slow it down. If the limit "
            "is not met, a deeper beam helps far more than more steel. A camber takes off the part you can "
            "foresee."
        ),
        "formulas_latex": [
            r"\theta = 2.0 - 0.4 r_s, \quad r_s \le 1; \quad \text{inverted T: } 1.2 \theta",
            r"B = \frac{B_s}{\theta}, \quad f = S_u \frac{M_q L^2}{B}",
            r"S_u = \frac{5}{48} \text{ even load}, \; \frac{1}{12} \text{ load at midspan}, \; \frac{1}{4} \text{ cantilever with even load}, \; \frac{1}{3} \text{ with a load at its end}",
            r"f_{lim} = \frac{l_0}{k_l}, \quad l_0 = L, \text{ cantilever: } 2 L",
            r"k_l = 200 \text{ for } l_0 < 7 \text{ m}, \; 250 \text{ up to } 9 \text{ m}, \; 300 \text{ above}; \text{ strict } 250, 300, 400; \text{ cranes } 500 \text{ by hand}, 600 \text{ electric}",
            r"f_n = f - f_0, \quad \eta = \frac{f_n}{f_{lim}}, \quad f_s = \frac{f}{\theta}",
            r"B_n = \frac{S_u M_q L^2 \theta}{f_{lim} + f_0}",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
CONCRETE_SYMBOLS = {
    "A'_lf": r"A'_{lf}",
    "A_lf": r"A_{lf}",
    "A_lw": r"A_{lw}",
    "A_max": r"A_{max}",
    "A_min": r"A_{min}",
    "A_sb": r"A_{sb}",
    "A_stl": r"A_{stl}",
    "A_sv": r"A_{sv}",
    "A_te": r"A_{te}",
    "T_max": r"T_{max}",
    "V_max": r"V_{max}",
    "W'_tf": r"W'_{tf}",
    "W_tf": r"W_{tf}",
    "W_tw": r"W_{tw}",
    "b_min": r"b_{min}",
    "d_eq": r"d_{eq}",
    "d_min": r"d_{min}",
    "f'_py": r"f'_{py}",
    "f_lim": r"f_{lim}",
    "h_0i": r"h_{0i}",
    "n_max": r"n_{max}",
    "s_max": r"s_{max}",
    "s_min": r"s_{min}",
    "w_lim": r"w_{lim}",
    "w_max": r"w_{max}",
    "α": r"\alpha",
    "α_1": r"\alpha_1",
    "α_E": r"\alpha_E",
    "α_cv": r"\alpha_{cv}",
    "α_h": r"\alpha_h",
    "β_1": r"\beta_1",
    "β_c": r"\beta_c",
    "β_t": r"\beta_t",
    "γ'_f": r"\gamma '_f",
    "ε_cu": r"\varepsilon_{cu}",
    "ζ": r"\zeta",
    "η": r"\eta",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "θ": r"\theta",
    "λ": r"\lambda",
    "ξ": r"\xi",
    "ξ_b": r"\xi_b",
    "ρ": r"\rho",
    "ρ_max": r"\rho_{max}",
    "ρ_min": r"\rho_{min}",
    "ρ_sv": r"\rho_{sv}",
    "ρ_svm": r"\rho_{svm}",
    "ρ_te": r"\rho_{te}",
    "σ_l": r"\sigma_l",
    "σ_p0": r"\sigma_{p0}",
    "σ_s": r"\sigma_s",
    "σ_sq": r"\sigma_{sq}",
    "τ": r"\tau",
    "τ_1": r"\tau_1",
    "τ_2": r"\tau_2",
    "ψ": r"\psi",
}
