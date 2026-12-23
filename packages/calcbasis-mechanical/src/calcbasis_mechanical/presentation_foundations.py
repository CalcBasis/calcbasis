"""Catalog presentation of the concrete foundation calculations (IDs C-1xxx to C-9xxx).

Kept apart from presentation.py, which merges it in, so that the foundation batches do not collide
with edits to the other domains.
"""

FOUNDATION_GROUPS = {
    "foundation-soil": {
        "name": "Soil properties and field tests",
        "name_zh": "土的指标与原位测试",
        "description": (
            "Weights and voids of a soil, its name and state, stiffness from tests, and blow counts with the "
            "strength they stand for."
        ),
    },
    "foundation-bearing": {
        "name": "Soil pressure and bearing capacity",
        "name_zh": "基底压力与地基承载力",
        "description": (
            "Pressure below single and strip footings, bearing capacity of soil and rock, and a weak layer "
            "below the footing."
        ),
    },
    "foundation-stress": {
        "name": "Stress in the ground",
        "name_zh": "地基中的应力",
        "description": (
            "Stress from the weight of the soil and from loads on the ground, at a point and as a mean over the depth."
        ),
    },
    "foundation-stability": {
        "name": "Sliding, uplift and floating",
        "name_zh": "基础稳定：抗滑、抗倾覆、抗拔与抗浮",
        "description": (
            "Safety of footings against sliding, overturning, uplift and floating, and the distance from a slope."
        ),
    },
    "foundation-seismic": {
        "name": "Earthquakes and liquefaction",
        "name_zh": "地基抗震与液化",
        "description": ("Bearing capacity in an earthquake and the first check for liquefaction."),
    },
    "foundation-settlement": {
        "name": "Settlement and consolidation",
        "name_zh": "沉降与固结",
        "description": (
            "Settlement of footings by layers, with neighbours, on elastic ground, on sand and on clay, and "
            "its growth over time."
        ),
    },
    "foundation-concrete": {
        "name": "Concrete and reinforcement",
        "name_zh": "混凝土与钢筋",
        "description": (
            "Strength of concrete and bars, bending, shear, local pressure, anchorage and laps, as the "
            "footings need them."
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
    "mechanical/C-1001": {
        "group": "foundation-settlement",
        "slug": "c-1001-settlement-check-needed",
        "featured_case": "C-1001-V1",
        "guidance": (
            "Use this at the start of a project in China. Small, light buildings on fair ground may skip the "
            "settlement calculation. The answer compares the building with the table of the code and tells "
            "whether the calculation can be left out."
        ),
        "formulas_latex": [
            r"m = 0 \text{ if grade C, } \eta \le 100 \% \text{, } \eta_i \le 100 \% \text{ and no special case, otherwise } m = 1",
            r"\eta = \max \frac{X}{X_a}, \quad X_a \text{ from Table 3.0.3 by } f_{ak}",
            r"\text{storeys: } 5, 5, 6, 6, 7 \text{ for } f_{ak} \text{ from } 80, 100, 130, 160, 200 \text{ kPa}",
            r"\eta_i = \frac{i_s}{i_a}, \quad i_a = 5 \% \text{ for } f_{ak} < 100 \text{ kPa, } 10 \% \text{ above}",
        ],
    },
    "mechanical/C-1005": {
        "group": "foundation-bearing",
        "slug": "c-1005-footing-weight",
        "featured_case": "C-1005-V1",
        "guidance": (
            "Use this for the weight G that the soil pressure needs. Only the part of the base below the "
            "water table gets buoyancy. For a first guess take 20 kN/m³ for concrete and soil together, then "
            "come back with the real sizes."
        ),
        "formulas_latex": [
            r"G_c = \gamma_c V_c, \quad G_s = \gamma_s (A d - V_c)",
            r"U = \gamma_w A h_w",
            r"G_k = G_c + G_s - U, \quad g_k = \frac{G_k}{A}, \quad \gamma_G = \frac{G_c + G_s}{A d}",
        ],
    },
    "mechanical/C-1006": {
        "group": "foundation-bearing",
        "slug": "c-1006-loads-at-the-base",
        "featured_case": "C-1006-V1",
        "guidance": (
            "Use this between the frame analysis and the footing. A horizontal force at the column foot "
            "becomes a moment at the base, because the footing has a height. Move the footing towards the "
            "side that is pressed, and the moment gets smaller."
        ),
        "formulas_latex": [
            r"N = F + G, \quad H = \sqrt{H_x^2 + H_y^2}",
            r"M_{bx} = M_x + H_x h + F a_x, \quad M_{by} = M_y + H_y h + F a_y, \quad M_b = \sqrt{M_{bx}^2 + M_{by}^2}",
            r"e_x = \frac{M_{bx}}{N}, \quad e_y = \frac{M_{by}}{N}",
        ],
    },
    "mechanical/C-1007": {
        "group": "foundation-footings",
        "slug": "c-1007-least-foundation-depth",
        "featured_case": "C-1007-V1",
        "guidance": (
            "Use this at the start, before the sizes of the footing are known. It joins the simple rules for "
            "the depth: half a metre on soil, a share of the height for tall buildings on rafts, and the "
            "frost. Going deeper than the neighbour can take the support from the old footing, so plan a "
            "distance or a support for it."
        ),
        "formulas_latex": [
            r"d_1 = 0.5 \text{ m on soil}, \quad 0 \text{ on rock}",
            r"d_2 = \frac{H_g}{15} \text{ raft or box}, \quad \frac{H_g}{18} \text{ with piles}",
            r"d_3 = d_f",
            r"d_{min} = \max(d_1, d_2, d_3), \quad m_d = d - d_{min}",
            r"d_b = \max(d, d_{min}) - d_n \ge 0",
        ],
    },
    "mechanical/C-1008": {
        "group": "foundation-footings",
        "slug": "c-1008-site-frost-depth",
        "featured_case": "C-1008-V1",
        "guidance": (
            "Use this where the ground freezes in winter. Water in the soil turns to ice, lifts the footing, "
            "and lets it sink again in spring. The map gives the depth for clay in open country; sand and "
            "stones freeze deeper, and a city is warmer. Put the base below the frost unless local experience "
            "allows less."
        ),
        "formulas_latex": [
            r"z_d = z_0 \psi_{zs} \psi_{zw} \psi_{ze}",
            r"\psi_{zs}: 1.00 \text{ clay}, \; 1.20 \text{ fine sand}, \; 1.30 \text{ coarser sand}, \; 1.40 \text{ stones}",
            r"\psi_{zw} = 1.00, \; 0.95, \; 0.90, \; 0.85, \; 0.80",
            r"\psi_{ze}: 1.00 \text{ country}, \; 0.95 \text{ city edge}, \; 0.90 \text{ city}",
            r"d_{min} = z_d - h_{max}",
        ],
    },
    "mechanical/C-1101": {
        "group": "foundation-soil",
        "slug": "c-1101-phase-relations",
        "featured_case": "C-1101-V1",
        "guidance": (
            "Use this to get the values that other calculations ask for from three simple laboratory tests. "
            "The unit weight and the water content come from an undisturbed sample. The grains nearly always "
            "weigh 2.6 to 2.8 times as much as water. Below the water table use the buoyant unit weight."
        ),
        "formulas_latex": [
            r"\gamma_d = \frac{\gamma}{1 + w}",
            r"e = \frac{G_s \gamma_w}{\gamma_d} - 1, \quad n = \frac{e}{1 + e}",
            r"S_r = \frac{w G_s}{e}",
            r"\gamma_{sat} = \frac{(G_s + e) \gamma_w}{1 + e}",
            r"\gamma' = \gamma_{sat} - \gamma_w, \quad w_{sat} = \frac{e}{G_s}",
        ],
    },
    "mechanical/C-1102": {
        "group": "foundation-soil",
        "slug": "c-1102-plasticity-liquidity-index",
        "featured_case": "C-1102-V1",
        "guidance": (
            "Use this to name a fine soil from the limits in the soil report. The liquidity index says how "
            "close the soil is to flowing, and many tables for bearing capacity and piles start from it. Give "
            "the void ratio too, so that mud is found. Mud needs its own check."
        ),
        "formulas_latex": [
            r"I_P = w_L - w_P",
            r"I_L = \frac{w - w_P}{I_P}",
            r"K_s: \; I_P > 17 \text{ clay}, \quad 10 < I_P \le 17 \text{ silty clay}, \quad I_P \le 10 \text{ silt or sand}",
            r"K_c: \text{ limits of } I_L \text{ at } 0, \; 0.25, \; 0.75, \; 1",
            r"w > w_L: \; e \ge 1.5 \text{ mud}, \quad 1.0 \le e < 1.5 \text{ muddy soil}",
        ],
    },
    "mechanical/C-1103": {
        "group": "foundation-soil",
        "slug": "c-1103-density-from-blow-count",
        "featured_case": "C-1103-V1",
        "guidance": (
            "Use this to read the density of sand or gravel from a borehole log. For sand take the measured "
            "count without any correction. For gravel take the mean of the corrected counts of the heavy "
            "cone. The density class sets the earthquake factor and is a first sign of settlement."
        ),
        "formulas_latex": [
            r"\text{sand: limits of } N \text{ at } 10, \; 15, \; 30",
            r"\text{gravel: limits of } N_{63.5} \text{ at } 5, \; 10, \; 20",
            r"K_d = 1 + \text{number of limits below } N",
        ],
    },
    "mechanical/C-1106": {
        "group": "foundation-soil",
        "slug": "c-1106-compressibility-class",
        "featured_case": "C-1106-V1",
        "guidance": (
            "Use this to turn the curve of an oedometer test into the modulus for a settlement. The class "
            "only sorts soils and always uses the step from 100 to 200 kPa. For the settlement itself take "
            "the step that the soil will really get under the footing."
        ),
        "formulas_latex": [
            r"a = \frac{e_1 - e_2}{p_2 - p_1}",
            r"E_s = \frac{1 + e_0}{a}, \quad m_v = \frac{1}{E_s}",
            r"100 \text{ to } 200 \text{ kPa: } a < 0.1 \text{ low}, \quad 0.1 \le a < 0.5 \text{ medium}, \quad a \ge 0.5 \text{ high (1/MPa)}",
        ],
    },
    "mechanical/C-1108": {
        "group": "foundation-soil",
        "slug": "c-1108-elastic-constants",
        "featured_case": "C-1108-V1",
        "guidance": (
            "Use this when a formula wants another modulus than the one you have. Soil reports to Chinese "
            "codes give the compression modulus, while elastic formulas need the elastic modulus, which is "
            "smaller. Mixing the two makes the settlement too small. Poisson's ratio is about 0.3 for sand "
            "and higher for clay."
        ),
        "formulas_latex": [
            r"\beta = \frac{(1 + \nu)(1 - 2 \nu)}{1 - \nu}, \quad E = \beta E_s",
            r"G = \frac{E}{2 (1 + \nu)}",
            r"K = \frac{E}{3 (1 - 2 \nu)}",
            r"K_0 = \frac{\nu}{1 - \nu}",
        ],
    },
    "mechanical/C-1202": {
        "group": "foundation-soil",
        "slug": "c-1202-spt-correction",
        "featured_case": "C-1202-V1",
        "guidance": (
            "Use this before you compare blow counts with American charts and formulas. An automatic hammer "
            "passes on more energy than an old one, so it needs fewer blows in the same sand. The second "
            "correction makes tests at different depths comparable. Ask the driller for the measured energy "
            "of the hammer."
        ),
        "formulas_latex": [
            r"N_{60} = N C_E C_B C_S C_R, \quad C_E = \frac{E_R}{60}",
            r"\text{power: } C_{N0} = \left( \frac{p_a}{\sigma'_v} \right)^n, \quad p_a = 101.325 \text{ kPa}",
            r"\text{logarithm: } C_{N0} = 0.77 \lg \frac{40}{\sigma'_v}, \quad \sigma'_v \text{ in ksf}",
            r"C_N = \min(C_{N0}, C_m), \quad N_{160} = C_N N_{60}",
        ],
    },
    "mechanical/C-1203": {
        "group": "foundation-soil",
        "slug": "c-1203-sand-friction-from-spt",
        "featured_case": "C-1203-V1",
        "guidance": (
            "Use this to estimate the strength of sand, from which no good samples can be taken. Look at the "
            "spread of the results: it shows how rough such relations are. Take a value near the lower end "
            "for a bearing capacity, and compare it with experience from the area."
        ),
        "formulas_latex": [
            r"N_u = 15 + \frac{N_{60} - 15}{2} \text{ above } 15 \text{ in fine wet sand}, \quad \text{otherwise } N_{60}",
            r"N_{160} = N_u \sqrt{\frac{p_a}{\sigma'_v}}, \quad \sqrt{\frac{p_a}{\sigma'_v}} \le 2",
            r"\varphi_1, \varphi_2 \text{ from the AASHTO table with } N_{160}",
            r"\varphi_M, D_r \text{ from the table of Meyerhof with } N_u, \quad \varphi_M \mp 5^\circ",
            r"\varphi_H = \sqrt{15.4 N_{160}} + 20^\circ",
            r"\varphi_S = \arctan \left[ \left( \frac{N_u}{12.2 + 20.3 \sigma'_v / p_a} \right)^{0.34} \right]",
        ],
    },
    "mechanical/C-1301": {
        "group": "foundation-stress",
        "slug": "c-1301-soil-weight-stress",
        "featured_case": "C-1301-V1",
        "guidance": (
            "Use this first when you need settlements or a bearing capacity at some depth. The weight below "
            "the water table counts less, because the water carries a part. A lower water table makes the "
            "soil heavier and brings settlement of its own."
        ),
        "formulas_latex": [
            r"\sigma_z = q + \sum \gamma_i h_i, \quad \gamma_{sat} \text{ below the water table}",
            r"u = \gamma_w (z - z_w), \quad 0 \text{ above the water table}",
            r"\sigma'_z = \sigma_z - u",
            r"\gamma_m = \frac{\sigma'_z - q}{z}",
        ],
    },
    "mechanical/C-1302": {
        "group": "foundation-stress",
        "slug": "c-1302-point-line-load-stress",
        "featured_case": "C-1302-V1",
        "guidance": (
            "Use this for the effect of a single column or a wall on something in the ground, such as a pipe "
            "or an old cellar. The stress falls with the square of the depth, and quickly to the side. Close "
            "to a footing use the loaded rectangle instead."
        ),
        "formulas_latex": [
            r"\cos \psi = \frac{z}{\sqrt{z^2 + r^2}}",
            r"\text{point: } K = \frac{3}{2 \pi} \cos^5 \psi, \quad \sigma_z = K \frac{P}{z^2}",
            r"\text{line: } K = \frac{2}{\pi} \cos^4 \psi, \quad \sigma_z = K \frac{p_l}{z}",
            r"\sigma_0 = \sigma_z \text{ for } \psi = 0",
        ],
    },
    "mechanical/C-1303": {
        "group": "foundation-stress",
        "slug": "c-1303-rectangle-load-stress",
        "featured_case": "C-1303-V1",
        "guidance": (
            "Use this for the added stress below any point of a footing, or beside it. The code gives factors "
            "for corners only, and other points need four rectangles. This calculation does the split for "
            "you. Below the centre the stress is largest."
        ),
        "formulas_latex": [
            r"R = \sqrt{b^2 + l^2 + z^2}",
            r"\alpha = \frac{1}{2 \pi} \left[ \frac{b l z (b^2 + l^2 + 2 z^2)}{(l^2 + z^2)(b^2 + z^2) R} + \arctan \frac{b l}{z R} \right]",
            r"\sigma_k = \alpha p_0",
            r"K = \sum \pm \alpha \text{ for the four rectangles at the point}",
            r"\sigma_z = K p_0",
        ],
    },
    "mechanical/C-1304": {
        "group": "foundation-stress",
        "slug": "c-1304-triangular-load-stress",
        "featured_case": "C-1304-V1",
        "guidance": (
            "Use this below an eccentric footing, where the pressure is higher at one side, or below the "
            "slope of a fill. The difference between both sides fades with the depth, so a tilt comes mostly "
            "from the soil close to the base."
        ),
        "formulas_latex": [
            r"m = \frac{l}{b}, \quad n = \frac{z}{b}",
            r"\alpha_1 = \frac{m n}{2 \pi} \left[ \frac{1}{\sqrt{m^2 + n^2}} - \frac{n^2}{(1 + n^2) \sqrt{1 + m^2 + n^2}} \right]",
            r"\alpha_2 = \alpha - \alpha_1",
            r"\sigma_1 = p_1 \alpha + (p_2 - p_1) \alpha_1",
            r"\sigma_2 = p_1 \alpha + (p_2 - p_1) \alpha_2",
            r"\sigma_c = 4 \alpha_c \frac{p_1 + p_2}{2}, \quad \alpha_c \text{ for } \frac{b}{2}, \frac{l}{2}",
        ],
    },
    "mechanical/C-1307": {
        "group": "foundation-stress",
        "slug": "c-1307-mean-stress-factor",
        "featured_case": "C-1307-V1",
        "guidance": (
            "Use this when you calculate a settlement by hand and need the factors of the code. It replaces "
            "reading and interpolating in the tables. For a whole settlement with several layers go straight "
            "to mechanical/C-3001."
        ),
        "formulas_latex": [
            r"\alpha \text{ at the depth } z \text{ as in C-1303 and C-1304}",
            r"\text{circle: } \alpha = 1 - \left[ 1 + \left( \frac{b}{2 z} \right)^2 \right]^{-3/2}",
            r"A_z = \int_0^z \alpha \, dz",
            r"\alpha_m = \frac{A_z}{z}",
        ],
    },
    "mechanical/C-1308": {
        "group": "foundation-stress",
        "slug": "c-1308-load-spread",
        "featured_case": "C-1308-V1",
        "guidance": (
            "Use this for a quick look at the stress on a deeper layer. The 2 to 1 rule is easy to remember "
            "and good for a mean value. The elastic value below the centre shows how much higher the stress "
            "is there."
        ),
        "formulas_latex": [
            r"N = p_0 b l",
            r"\sigma_{21} = \frac{N}{(b + z)(l + z)}",
            r"\sigma_\theta = \frac{N}{(b + 2 z \tan \theta)(l + 2 z \tan \theta)}",
            r"\sigma_c = 4 \alpha \left( \tfrac{b}{2}, \tfrac{l}{2}, z \right) p_0, \quad \sigma_k = \alpha(b, l, z) p_0",
            r"r = \frac{\sigma_c}{\sigma_{21}}",
        ],
    },
    "mechanical/C-1401": {
        "group": "foundation-concrete",
        "slug": "c-1401-concrete-steel-strength",
        "featured_case": "C-1401-V1",
        "guidance": (
            "Use this to get the strengths that all checks of a footing to the Chinese codes ask for. Pick "
            "the grade of the concrete and of the bars. The design values already contain the safety of the "
            "material. Strong bars need strong concrete, so a warning comes up when the two do not fit."
        ),
        "formulas_latex": [
            r"f_c, \; f_t, \; f_{tk} \text{ from the tables}",
            r"f_{ck} = 0.88 \alpha_{c1} \alpha_{c2} f_{cu}",
            r"E_c = \frac{10^5}{2.2 + 34.7 / f_{cu}}",
            r"\varepsilon_{cu} = 0.0033 - (f_{cu} - 50) \cdot 10^{-5} \le 0.0033",
            r"\xi_b = \frac{\beta_1}{1 + \frac{f_y}{E_s \varepsilon_{cu}}}",
            r"\text{C50 to C80: } \alpha_1 = 1.0 \ldots 0.94, \; \beta_1 = 0.80 \ldots 0.74, \; \beta_c = 1.0 \ldots 0.8",
        ],
    },
    "mechanical/C-1402": {
        "group": "foundation-concrete",
        "slug": "c-1402-strength-by-code",
        "featured_case": "C-1402-V1",
        "guidance": (
            "Use this to compare what four codes make of the same concrete and the same bars. Watch the "
            "strength you enter: Europe and America test cylinders, India and Hong Kong test cubes, and a "
            "cube gives the higher number. ACI keeps its safety factor for the whole section, so its "
            "strengths look higher."
        ),
        "formulas_latex": [
            r"\text{EN: } f_c = \eta \alpha_{cc} \frac{f_{ck}}{1.5}, \quad f_{yd} = \frac{f_{yk}}{1.15}, \quad E_c = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3}",
            r"\text{EN: } f_t = 0.30 f_{ck}^{2/3} \text{ up to C50}, \quad f_{ctd} = \frac{0.7 f_t}{1.5}",
            r"\text{ACI (psi): } f_c = 0.85 f_{ck}, \quad E_c = 57000 \sqrt{f_{ck}}, \quad f_t = 7.5 \sqrt{f_{ck}}",
            r"\text{IS 456: } f_c = 0.67 \frac{f_{ck}}{1.5}, \quad f_{yd} = 0.87 f_{yk}, \quad E_c = 5000 \sqrt{f_{ck}}",
            r"\text{Hong Kong: } f_c = 0.67 \frac{f_{ck}}{1.5}, \quad f_{yd} = 0.87 f_{yk}, \quad E_c = 3460 \sqrt{f_{ck}} + 3210",
            r"\xi_{lim}: 0.448 \text{ EN}, \; 0.75 \text{ of balanced ACI}, \; \frac{0.0035}{0.0055 + f_{yd} / E_s} \text{ IS}, \; 0.5, 0.4 \text{ or } 0.33 \text{ HK}",
        ],
    },
    "mechanical/C-1403": {
        "group": "foundation-concrete",
        "slug": "c-1403-bending-reinforcement",
        "featured_case": "C-1403-V1",
        "guidance": (
            "Use this to find the bars for a bending moment in a footing, a raft strip or a foundation beam. "
            "The concrete takes the pressure on one side and the steel the pull on the other. In thick slabs "
            "the smallest reinforcement often decides. If the moment is too large, a deeper section helps "
            "more than steel on both sides."
        ),
        "formulas_latex": [
            r"h_0 = h - a_s, \quad M_1 = \alpha_1 f_c b h_0^2 \xi_b (1 - 0.5 \xi_b)",
            r"M \le M_1: \; x = h_0 \left( 1 - \sqrt{1 - \frac{2 M}{\alpha_1 f_c b h_0^2}} \right)",
            r"M > M_1: \; x = \xi_b h_0, \quad A'_s = \frac{M - M_1}{f_y (h_0 - a'_s)}",
            r"A_M = \frac{\alpha_1 f_c b x}{f_y} + A'_s",
            r"A_{min} = \rho_{min} b h, \quad A_s = \max(A_M, A_{min})",
            r"\rho_{min}: 0.15 \, \% \text{ on the ground, else } \max \left( 0.15 \text{ or } 0.20, \; 45 \frac{f_t}{f_y} \right) \%",
        ],
    },
    "mechanical/C-1404": {
        "group": "foundation-concrete",
        "slug": "c-1404-bending-reinforcement-aci",
        "featured_case": "C-1404-V1",
        "guidance": (
            "Use this to find the bars of a footing or a beam to the American code of 1995, which is free to "
            "read. Take the load factors from the same edition. For a new project check the current edition, "
            "whose load factors and strain limits differ. In thick footings the smallest reinforcement often "
            "decides."
        ),
        "formulas_latex": [
            r"d = h - a_s, \quad a = \beta_1 x, \quad 0.65 \le \beta_1 \le 0.85",
            r"\xi_{lim} = 0.75 \frac{87000}{87000 + f_{yk}}",
            r"M_1 = 0.90 \cdot 0.85 f_{ck} b a \left( d - \frac{a}{2} \right), \quad x = \xi_{lim} d",
            r"M_u = 0.90 A_M f_{yk} \left( d - \frac{a}{2} \right), \quad a = \frac{A_M f_{yk}}{0.85 f_{ck} b}",
            r"M_u > M_1: \; A'_s = \frac{M_u - M_1}{0.90 (\sigma'_s - 0.85 f_{ck}) (d - a'_s)}",
            r"A_{min} \text{ slab: } 0.0020 b h, \; \text{ from Grade 60 on } 0.0018 \frac{60000}{f_{yk}} b h \ge 0.0014 b h",
            r"A_{min} \text{ beam: } \frac{\max(3 \sqrt{f_{ck}}, 200)}{f_{yk}} b d \text{, or } \frac{4}{3} A_M",
        ],
    },
    "mechanical/C-1405": {
        "group": "foundation-concrete",
        "slug": "c-1405-bending-reinforcement-codes",
        "featured_case": "C-1405-V1",
        "guidance": (
            "Use this to find the bars of a footing strip or a beam to the European, the Indian or the Hong "
            "Kong code. The idea is the same in all three: the concrete presses at the top, the steel pulls "
            "at the bottom. The codes differ in the shape of the pressure, in the safety factors and in the "
            "smallest steel area."
        ),
        "formulas_latex": [
            r"M \le M_1: \; M = f b x (d - g x), \quad z = d - g x, \quad A_M = \frac{M}{f_{yd} z}",
            r"\text{EN: } f = \eta \lambda \alpha_{cc} \frac{f_{ck}}{1.5}, \quad g = \frac{\lambda}{2}, \quad \xi_{lim} = 0.448 \text{ up to C50}",
            r"\text{IS 456: } f = 0.36 f_{ck}, \quad g = 0.42, \quad \xi_{lim} = \frac{0.0035}{0.0055 + f_{yd} / E_s}",
            r"\text{Hong Kong: } f = 0.45 f_{ck} k, \quad g = \frac{k}{2}, \quad z \le 0.95 d, \quad M_1 = K' f_{ck} b d^2",
            r"M > M_1: \; A'_s = \frac{M - M_1}{\sigma'_s (d - a'_s)}",
            r"A_{min}: \; \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013 \right) b d \text{ EN}, \quad 0.0013 \text{ or } 0.0024 \, \alpha_{min} b h \text{ HK}",
            r"A_{min} \text{ IS 456: } 0.0012 \text{ or } 0.0015 \, b h \text{ slab}, \quad \frac{0.85}{f_{yk}} b d \text{ beam}",
        ],
    },
    "mechanical/C-1406": {
        "group": "foundation-concrete",
        "slug": "c-1406-slab-shear-capacity",
        "featured_case": "C-1406-V1",
        "guidance": (
            "Use this to see whether a slab or a raft is thick enough in shear, since such slabs normally "
            "have no stirrups. Thick slabs carry less per millimetre than thin ones, which the depth factor "
            "covers. If the slab is too thin, take the depth from the result and add the cover."
        ),
        "formulas_latex": [
            r"\beta_h = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
            r"V_u = 0.7 \beta_h f_t b h_0",
            r"\eta = \frac{V}{V_u}",
            r"h_v: \; V_u(h_v) = V",
        ],
    },
    "mechanical/C-1407": {
        "group": "foundation-concrete",
        "slug": "c-1407-slab-shear-codes",
        "featured_case": "C-1407-V1",
        "guidance": (
            "Use this for the shear across the whole width of a footing or a slab, at the distance of one "
            "effective depth from the column. Footings rarely get stirrups, so the concrete must do it alone. "
            "More bending steel helps in all codes except the old American one. If the slab fails, make it "
            "thicker."
        ),
        "formulas_latex": [
            r"V_c = v_c b d, \quad v = \frac{V}{b d}, \quad \eta = \frac{v}{v_c}",
            r"\text{EN: } v_c = 0.12 k (\rho_l f_{ck})^{1/3} \ge 0.035 k^{1.5} \sqrt{f_{ck}}, \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"\text{ACI (psi): } v_c = 0.85 \cdot 2 \sqrt{f_{ck}}",
            r"\text{Hong Kong: } v_c = \frac{0.79}{1.25} \rho_l^{1/3} \left( \frac{400}{d} \right)^{1/4} \left( \frac{f_{ck}}{25} \right)^{1/3}",
            r"\text{IS 456: } v_c = k \frac{0.85 \sqrt{0.8 f_{ck}} (\sqrt{1 + 5 \beta} - 1)}{6 \beta}, \quad \beta = \frac{0.8 f_{ck}}{6.89 \rho_l} \ge 1",
            r"\text{IS 456: } k = 1.6 - 0.002 h, \quad 1.0 \le k \le 1.3",
        ],
    },
    "mechanical/C-1408": {
        "group": "foundation-concrete",
        "slug": "c-1408-local-concrete-pressure",
        "featured_case": "C-1408-V1",
        "guidance": (
            "Use this below a column, a base plate or a jack, where a small area gets a large load. The "
            "concrete around it holds the loaded part together, so it carries more than in a column. The gain "
            "is lost at an edge or a corner. A mesh or spiral below the plate adds strength up to a limit."
        ),
        "formulas_latex": [
            r"A_b = (a + 2 \min(a, b, c_a)) (b + 2 \min(a, b, c_b))",
            r"\text{circle: } A_b = \frac{\pi}{4} (a + 2 \min(a, c_a, c_b))^2, \quad \beta_l = \sqrt{\frac{A_b}{A_l}}",
            r"\text{no steel: } F_u = \omega \beta_l \cdot 0.85 f_c A_l",
            r"\text{steel: } F_u = 0.9 (\beta_c \beta_l f_c + 2 \alpha \rho_v \beta_{cor} f_y) A_l \le F_{max}",
            r"F_{max} = 1.35 \beta_c \beta_l f_c A_l",
            r"\rho_v = \frac{(n_1 l_1 + n_2 l_2) \pi d^2 / 4}{l_1 l_2 s} \text{ mesh}, \quad \frac{\pi d^2}{l_1 s} \text{ spiral}",
        ],
    },
    "mechanical/C-1409": {
        "group": "foundation-concrete",
        "slug": "c-1409-concrete-bearing-codes",
        "featured_case": "C-1409-V1",
        "guidance": (
            "Use this where a column stands on a footing or a base plate on a pedestal. The footing is wider "
            "than the column, and the concrete around the loaded part holds it together. Eurocode 2 allows up "
            "to three times the plain strength, ACI and IS 456 twice. Near an edge the gain is lost."
        ),
        "formulas_latex": [
            r"F_u = \beta f_b A_1, \quad \beta = \sqrt{\frac{A_2}{A_1}}, \quad \eta = \frac{F}{F_u}",
            r"\text{EN: } f_b = \alpha_{cc} \frac{f_{ck}}{1.5}, \quad \beta \le 3, \quad A_2 = s^2 A_1",
            r"s = \min \left( 1 + \frac{2 c_a}{a}, \; 1 + \frac{2 c_b}{b}, \; 1 + \frac{h}{\max(a, b)}, \; 3 \right)",
            r"\text{ACI: } f_b = 0.70 \cdot 0.85 f_{ck}, \quad \text{IS 456: } f_b = 0.45 f_{ck}, \quad \beta \le 2",
            r"A_2 = (a + 2 e) (b + 2 e), \quad e = \min(c_a, c_b, 2 h)",
        ],
    },
    "mechanical/C-1411": {
        "group": "foundation-concrete",
        "slug": "c-1411-anchorage-lap-length",
        "featured_case": "C-1411-V1",
        "guidance": (
            "Use this to find how far a bar must reach into the concrete before it can carry its full force, "
            "and how long two bars must overlap. Strong concrete makes the length shorter, strong steel "
            "longer. If a footing is too shallow for a straight bar, a hook needs only 60 % of the length. "
            "Lap few bars at the same place."
        ),
        "formulas_latex": [
            r"l_{ab} = \alpha \frac{f_y}{f_t} d, \quad \alpha = 0.14 \text{ ribbed}, \; 0.16 \text{ plain}",
            r"\zeta_a = 1.10 \cdot 1.25 \cdot 1.10 \cdot \text{cover} \cdot r_s \ge 0.6 \text{ (factors that apply)}",
            r"\text{cover: } 0.8 \text{ at } 3 d \text{ to } 0.7 \text{ from } 5 d",
            r"l_a = \zeta_a l_{ab} \ge 200 \text{ mm}, \quad l_h = 0.6 l_{ab}, \quad l_{ac} = 0.7 l_a",
            r"\zeta_l = 1.2, \; 1.4, \; 1.6 \text{ for } p_l = 25, \; 50, \; 100 \, \%",
            r"l_l = \zeta_l l_a \ge 300 \text{ mm}, \quad l_{lc} = 0.7 l_l \ge 200 \text{ mm}, \quad l_z = 1.3 l_l",
        ],
    },
    "mechanical/C-1412": {
        "group": "foundation-concrete",
        "slug": "c-1412-anchorage-lap-codes",
        "featured_case": "C-1412-V1",
        "guidance": (
            "Use this to find how far a ribbed bar must reach into the concrete, and how long two bars must "
            "overlap, to four codes. Give the cover and the distance between the bars: with enough concrete "
            "around them, Eurocode 2 and ACI allow shorter lengths. Bars at the top of a deep pour hold less "
            "well."
        ),
        "formulas_latex": [
            r"\text{EN, IS 456, Hong Kong: } l_r = \frac{\varphi}{4} \frac{\sigma_s}{f_{bd}}",
            r"\text{EN: } f_{bd} = 2.25 \eta_1 \eta_2 f_{ctd}, \quad l_b = \alpha_2 l_r, \quad l_0 = \alpha_2 \alpha_6 l_r",
            r"\text{EN: } \alpha_2 = 1 - 0.15 \frac{c_d - \varphi}{\varphi}, \quad c_d = \min \left( c, \frac{a}{2} \right), \quad \alpha_6 = \sqrt{\frac{\rho_1}{25}}",
            r"\text{ACI (psi): } l_r = \frac{3}{40} \frac{f_{yk}}{\sqrt{f_{ck}}} \frac{\alpha \beta \gamma}{(c + K) / \varphi} \varphi, \quad l_0 = 1.0 \text{ or } 1.3 \, l_r",
            r"\text{ACI (psi): } l_h = 1200 \frac{\varphi}{\sqrt{f_{ck}}} \frac{f_{yk}}{60000} r_s",
            r"\text{IS 456: } f_{bd} = 1.6 \tau_{bd}, \quad \sigma_s = 0.87 f_{yk} r_s, \quad l_0 = \alpha_6 \max(l_b, 30 \varphi)",
            r"\text{Hong Kong: } f_{bd} = 0.50 \sqrt{f_{ck}}, \quad \sigma_s = 0.87 f_{yk}, \quad l_0 = \alpha_6 l_b",
        ],
    },
    "mechanical/C-1413": {
        "group": "foundation-concrete",
        "slug": "c-1413-footing-minimum-steel",
        "featured_case": "C-1413-V1",
        "guidance": (
            "Use this to find the least steel in a footing and the largest distance between its bars. Every "
            "code has its own rules, and in thick footings they often decide. Give a bar size and you also "
            "get the spacing."
        ),
        "formulas_latex": [
            r"\text{GB: } A_{min} = 0.0015 b h, \quad s_{max} = 200, \; s_{max2} = 300, \; \varphi_{min} = 10 \text{ mm}, \; r_2 = 15 \%",
            r"\text{EN: } A_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013 \right) b d, \quad s_{max} = \min(3 h, 400 \text{ mm})",
            r"\text{ACI: } A_{min} = 0.0018 b h \text{ (414 MPa)}, \; 0.0020 b h \text{ (weaker)}, \quad s_{max} = \min(3 h, 18 \text{ in})",
            r"\text{IS: } A_{min} = 0.0012 b h \text{, plain bars } 0.0015 b h, \quad s_{max} = \min(3 d, 300 \text{ mm})",
            r"\text{HK: } A_{min} = 0.0013 b h \text{ (500)}, \; 0.0024 b h \text{ (250), times } \frac{40 f_{ck}^{2/3}}{f_{yk}} \ge 1",
            r"s_{max2} = 3.5 h, 450 \text{ mm (EN, HK)}; \; 5 h, 18 \text{ in (ACI)}; \; 5 d, 450 \text{ mm (IS)}",
            r"s = \min \left( \frac{1000 \pi \varphi^2}{4 \max(A_m, A_{min})}, s_{max} \right)",
        ],
    },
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
    "mechanical/C-2003": {
        "group": "foundation-bearing",
        "slug": "c-2003-round-base-pressure",
        "featured_case": "C-2003-V1",
        "guidance": (
            "Use this for the round footing of a tower, a mast or a silo. The whole base stays in contact up "
            "to an eccentricity of one eighth of the diameter. Beyond that the calculation finds the contact "
            "edge, so no table is needed."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad r_1 = \frac{d}{2}, \quad A = \pi r_1^2, \quad W = \frac{\pi r_1^3}{4}",
            r"e = \frac{M_k}{N_k}, \quad e_0 = \frac{W}{A} = \frac{d}{8}, \quad p_k = \frac{N_k}{A}",
            r"e \le e_0: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > e_0: \; p_{kmax} = \frac{N_k}{\xi r_1^2}, \quad p_{kmin} = 0, \quad \xi \text{ and } a_c \text{ from equilibrium}",
        ],
    },
    "mechanical/C-2004": {
        "group": "foundation-bearing",
        "slug": "c-2004-ring-base-pressure",
        "featured_case": "C-2004-V1",
        "guidance": (
            "Use this for the ring footing of a chimney or a cooling tower. A ring stays in full contact "
            "longer than a solid base of the same size, because its area lies far from the middle. Make the "
            "inner diameter smaller when the mean pressure decides."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad r_1 = \frac{d_1}{2}, \quad r_2 = \frac{d_2}{2}, \quad A = \pi (r_1^2 - r_2^2), \quad W = \frac{\pi (r_1^4 - r_2^4)}{4 r_1}",
            r"e = \frac{M_k}{N_k}, \quad e_0 = \frac{W}{A} = \frac{r_1^2 + r_2^2}{4 r_1}, \quad p_k = \frac{N_k}{A}",
            r"e \le e_0: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > e_0: \; p_{kmax} = \frac{N_k}{\xi r_1^2}, \quad p_{kmin} = 0, \quad \xi \text{ and } a_c \text{ from equilibrium}",
        ],
    },
    "mechanical/C-2005": {
        "group": "foundation-bearing",
        "slug": "c-2005-octagonal-base-pressure",
        "featured_case": "C-2005-V1",
        "guidance": (
            "Use this for the footing of a process tower, which is often eight-sided because the formwork is "
            "simpler than for a circle. Wind can come from any side, so look at the corner and at the flat "
            "side. When much of the base lifts off, the two results change places."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad A = 0.8284 b^2, \quad I = 0.05474 b^4",
            r"c = \frac{b}{2} \text{ for a side}, \quad c = 0.5412 b \text{ for a corner}, \quad W = \frac{I}{c}",
            r"e = \frac{M_k}{N_k}, \quad e_0 = \frac{W}{A}, \quad p_k = \frac{N_k}{A}",
            r"e \le e_0: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > e_0: \; p_{kmin} = 0, \quad p_{kmax} \text{ and } a_c \text{ from equilibrium}",
        ],
    },
    "mechanical/C-2007": {
        "group": "foundation-bearing",
        "slug": "c-2007-effective-footing-area",
        "featured_case": "C-2007-V1",
        "guidance": (
            "Use this before a bearing capacity or settlement calculation when the load is off the centre. "
            "The footing then counts as a smaller one with an even pressure. Do not design the concrete with "
            "this pressure, because the real one is larger at the edge."
        ),
        "formulas_latex": [
            r"e_B = \frac{M_B}{N}, \quad e_L = \frac{M_L}{N}",
            r"B' = B_f - 2 e_B, \quad L' = L_f - 2 e_L, \quad A' = B' L'",
            r"q_{eu} = \frac{N}{A'}",
            r"\eta = \frac{\max(e_B / B_f, e_L / L_f)}{k}, \quad k = \frac{1}{6} \text{ on soil}, \quad \frac{1}{4} \text{ on rock}",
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
    "mechanical/C-2009": {
        "group": "foundation-bearing",
        "slug": "c-2009-base-lift-off-limit",
        "featured_case": "C-2009-V1",
        "guidance": (
            "Use this after the soil pressure is known and one edge has lifted off. How much may lift off "
            "depends on the structure and on the load case. A tower with guests has to stay in full contact, "
            "a lattice mast may lose a quarter of its base."
        ),
        "formulas_latex": [
            r"\kappa_0 = 100 \, \% - \kappa",
            r"\kappa_T = 0, \; 15 \, \% \text{ or } 25 \, \% \text{ by structure and load case}",
            r"\kappa_{min} = 100 \, \% - \kappa_T, \quad \Delta \kappa = \kappa_T - \kappa_0",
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
    "mechanical/C-2201": {
        "group": "foundation-bearing",
        "slug": "c-2201-terzaghi-bearing-capacity",
        "featured_case": "C-2201-V1",
        "guidance": (
            "Use this when friction angle and cohesion are known and you want to see how far the footing is "
            "from failure. Three parts add up: cohesion, the soil beside the footing and the soil below it. "
            "In sand the capacity grows with width and depth, in clay hardly at all. Check the settlement as "
            "well, because it often decides."
        ),
        "formulas_latex": [
            r"N_q = e^{\pi \tan \varphi} \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"N_c = \frac{N_q - 1}{\tan \varphi}, \quad 2 + \pi \text{ for } \varphi = 0; \quad N_\gamma = 2 (N_q + 1) \tan \varphi",
            r"q_1 = c N_c s_c b_c, \quad q_2 = \gamma_a D_f N_q C_{wq} s_q b_q d_q",
            r"q_3 = 0.5 \gamma B_f N_\gamma C_{w\gamma} s_\gamma b_q, \quad q_{ult} = q_1 + q_2 + q_3",
            r"s_c = 1 + \frac{B_f}{L_f} \frac{N_q}{N_c}, \quad s_q = 1 + \frac{B_f}{L_f} \tan \varphi, \quad s_\gamma = 1 - 0.4 \frac{B_f}{L_f}",
            r"\varphi = 0: \; s_c = 1 + \frac{B_f}{5 L_f}, \quad s_q = s_\gamma = 1",
            r"b_q = (1 - 0.017 \alpha \tan \varphi)^2, \quad b_c = b_q - \frac{1 - b_q}{N_c \tan \varphi}",
            r"\varphi = 0: \; b_q = 1, \quad b_c = 1 - \frac{\alpha}{147.3}",
            r"\text{local shear: } 0.67 c, \quad 0.67 \tan \varphi",
            r"q_{all} = \frac{q_{ult}}{F_S}, \quad q_{net} \text{ with } N_q - 1 \text{ in place of } N_q",
        ],
    },
    "mechanical/C-2202": {
        "group": "foundation-bearing",
        "slug": "c-2202-meyerhof-bearing-capacity",
        "featured_case": "C-2202-V1",
        "guidance": (
            "Use this for a footing with a load that is upright or leans a little. The capacity comes from "
            "three parts: the cohesion, the soil beside the footing and the soil below it. For a load off the "
            "centre enter the effective sides from mechanical/C-2007. The answer covers only the failure of "
            "the ground, so check the settlement too."
        ),
        "formulas_latex": [
            r"q_1 = c N_c s_c d_c i_c, \quad q_2 = \sigma_D N_q s_q d_q i_c",
            r"q_3 = 0.5 \gamma_m B N_\gamma s_q d_q i_\gamma, \quad q_{ult} = q_1 + q_2 + q_3",
            r"N_q = K_p e^{\pi \tan \varphi}, \quad K_p = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"N_c = \frac{N_q - 1}{\tan \varphi}, \; 2 + \pi \text{ for } \varphi = 0, \quad N_\gamma = (N_q - 1) \tan(1.4 \varphi)",
            r"s_c = 1 + 0.2 K_p \frac{B}{L}, \quad d_c = 1 + 0.2 \sqrt{K_p} \frac{D_f}{B_d}",
            r"\varphi > 10^\circ: \; s_q = 1 + 0.1 K_p \frac{B}{L}, \quad d_q = 1 + 0.1 \sqrt{K_p} \frac{D_f}{B_d}, \text{ else } 1",
            r"i_c = \left( 1 - \frac{\theta}{90^\circ} \right)^2, \quad i_\gamma = \left( 1 - \frac{\theta}{\varphi} \right)^2",
            r"\sigma_D = \gamma D_f \text{, less } \gamma_w \text{ below the water table}",
            r"\gamma_m = \gamma - \gamma_w \frac{D_f + B - D_w}{B}",
            r"q_{all} = \frac{q_{ult}}{F_S}, \quad q_{net} = q_{all} - \sigma_D",
        ],
    },
    "mechanical/C-2203": {
        "group": "foundation-bearing",
        "slug": "c-2203-hansen-bearing-capacity",
        "featured_case": "C-2203-V1",
        "guidance": (
            "Use this when a footing carries a real horizontal force, has a tilted base, or stands on sloping "
            "ground. A horizontal force lowers the capacity quickly: a tenth of the vertical load already "
            "costs a fifth or more. The calculation tries both directions of the footing and keeps the weaker "
            "one."
        ),
        "formulas_latex": [
            r"\varphi > 0: \; q_{ult} = \left( \sigma_D + \frac{c}{\tan \varphi} \right) N_q s_q d_q i_q b_q g_q - \frac{c}{\tan \varphi} + 0.5 \gamma_m B N_\gamma s_\gamma i_\gamma b_\gamma g_q",
            r"N_q = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right) e^{\pi \tan \varphi}, \quad N_\gamma = 1.5 (N_q - 1) \tan \varphi",
            r"s_q = 1 + \sin \varphi \, i_q \frac{B}{L}, \quad s_\gamma = 1 - 0.4 \frac{B}{L} \frac{i_{\gamma B}}{i_{\gamma L}} \ge 0.6",
            r"d_q = 1 + 2 k \tan \varphi (1 - \sin \varphi)^2",
            r"k = \frac{D_f}{B_d} \text{, from 1 on } \arctan \frac{D_f}{B_d}",
            r"i_q = \left( 1 - \frac{0.5 H}{V + A c_a / \tan \varphi} \right)^5",
            r"i_\gamma = \left( 1 - \frac{(0.7 - \eta / 450^\circ) H}{V + A c_a / \tan \varphi} \right)^5",
            r"b_q = e^{-2 \eta \tan \varphi}, \quad b_\gamma = e^{-2.7 \eta \tan \varphi}, \quad g_q = (1 - 0.5 \tan \beta)^5",
            r"\varphi = 0: \; q_{ult} = c (2 + \pi) \Psi_c + \sigma_D",
            r"\Psi_c = 1 + 0.2 \frac{B}{L} + 0.4 k - i_a - \frac{2 (\beta + \eta)}{2 + \pi}",
            r"i_a = 0.5 - 0.5 \sqrt{1 - \frac{H}{A c_a}}",
        ],
    },
    "mechanical/C-2304": {
        "group": "foundation-bearing",
        "slug": "c-2304-is-6403-bearing-capacity",
        "featured_case": "C-2304-V1",
        "guidance": (
            "Use this for footings designed to Indian practice. The code works with net pressures, above the "
            "weight of the soil that was there before. In loose sand the ground gives way step by step, which "
            "the code calls local shear, and the capacity is much lower. With the density index the "
            "calculation finds the value between the two."
        ),
        "formulas_latex": [
            r"q_{dg} = c N_c s_c d_c i_c + q (N_q - 1) s_q d_q i_c + 0.5 B \gamma N_\gamma s_\gamma d_q i_\gamma W'",
            r"q_{dl}: \; \text{the same with } \frac{2}{3} c \text{ and the factors for } \arctan(0.67 \tan \varphi)",
            r"q_d = t q_{dg} + (1 - t) q_{dl}, \quad t = \frac{I_D - 20}{50}, \quad q_{ns} = \frac{q_d}{F_S}",
            r"N_q = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right) e^{\pi \tan \varphi}, \quad N_c = \frac{N_q - 1}{\tan \varphi}",
            r"N_\gamma = 2 (N_q + 1) \tan \varphi, \quad \varphi = 0: \; N_c = 2 + \pi",
            r"\text{rectangle: } s_c = s_q = 1 + 0.2 \frac{B}{L}, \quad s_\gamma = 1 - 0.4 \frac{B}{L}",
            r"d_c = 1 + 0.2 \frac{D_f}{B} \tan \left( 45^\circ + \frac{\varphi}{2} \right), \quad \varphi > 10^\circ: \; d_q = 1 + 0.1 \frac{D_f}{B} \tan \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"i_c = \left( 1 - \frac{\alpha}{90^\circ} \right)^2, \quad i_\gamma = \left( 1 - \frac{\alpha}{\varphi} \right)^2",
            r"W' = 0.5 \text{ with water at the base}, \; 1 \text{ from } D_f + B \text{ on}",
        ],
    },
    "mechanical/C-2305": {
        "group": "foundation-bearing",
        "slug": "c-2305-allowable-bearing-pressure",
        "featured_case": "C-2305-V1",
        "guidance": (
            "Use this for the last step of an Indian footing design. A footing must not break into the "
            "ground, and it must not settle too much. Compute the settlement for two or three trial pressures "
            "first. This calculation reads off the pressure that just meets the settlement limit and compares "
            "it with the shear limit."
        ),
        "formulas_latex": [
            r"q_{ns} = \frac{q_d}{F_S}",
            r"q_s: \; \text{straight lines through } (0, 0), (p_1, s_1), (p_2, s_2), (p_3, s_3) \text{, read at } s_a",
            r"q_a = \min(q_{ns}, q_s)",
            r"F_r = \frac{q_d}{q_a}, \quad A = \frac{N}{q_a}",
        ],
    },
    "mechanical/C-2401": {
        "group": "foundation-stability",
        "slug": "c-2401-footing-sliding",
        "featured_case": "C-2401-V1",
        "guidance": (
            "Use this for footings with a large horizontal force and little weight, such as those of light "
            "halls and retaining walls. Take the smallest vertical load, not the largest. Count on the soil "
            "in front only when it stays there for the life of the building."
        ),
        "formulas_latex": [
            r"F_1 = \mu N, \quad R = F_1 + F_2 + E_p - E_a",
            r"K = \frac{R}{Q}, \quad \eta = \frac{K_s}{K}, \quad Q_{max} = \frac{R}{K_s}",
            r"N_{min} = \frac{K_s Q - F_2 - E_p + E_a}{\mu}",
        ],
    },
    "mechanical/C-2402": {
        "group": "foundation-stability",
        "slug": "c-2402-footing-overturning",
        "featured_case": "C-2402-V1",
        "guidance": (
            "Use this for tall and light structures, together with the soil pressure. Take the load case with "
            "the smallest weight and the largest moment. A wider base helps more than a heavier one, because "
            "the weight then gets a longer arm as well."
        ),
        "formulas_latex": [
            r"M_r = F x_F + \frac{G b}{2}",
            r"M_c = M + H h_H",
            r"K = \frac{M_r}{M_c}, \quad \eta = \frac{K_r}{K}, \quad M_{max} = \frac{M_r}{K_r}",
            r"a = \frac{M_r - M_c}{F + G}, \quad e = \frac{b}{2} - a",
        ],
    },
    "mechanical/C-2405": {
        "group": "foundation-stability",
        "slug": "c-2405-slope-edge-distance",
        "featured_case": "C-2405-V1",
        "guidance": (
            "Use this when a building stands at the top of a slope. The rule keeps the load of the footing "
            "away from the soil that can slip. A deeper base can stand closer to the edge. The slope has to "
            "be stable without the building."
        ),
        "formulas_latex": [
            r"\text{strip: } a_1 = 3.5 b - \frac{d}{\tan \beta}",
            r"\text{rectangle: } a_1 = 2.5 b - \frac{d}{\tan \beta}",
            r"a = \max(a_1, 2.5 \text{ m}), \quad \eta = \frac{a}{a_p}",
        ],
    },
    "mechanical/C-2407": {
        "group": "foundation-stability",
        "slug": "c-2407-uplift-soil-weight",
        "featured_case": "C-2407-V1",
        "guidance": (
            "Use this for the footings of lattice towers and masts on the side that the wind pulls up. The "
            "footing lifts a body of soil that widens upwards. Deeper is usually cheaper than wider. When "
            "nobody checks the backfill, set the uplift angle to 0."
        ),
        "formulas_latex": [
            r"h_1 = \min(h_t, h_{cr}), \quad h_{cr} = 1.2 b \text{ to } 3.0 b",
            r"\text{square: } V_t = h_1 \left( b^2 + 2 b h_1 \tan \alpha_u + \frac{4}{3} h_1^2 \tan^2 \alpha_u \right) + b^2 (h_t - h_1)",
            r"\text{round: } \frac{\pi}{4} \text{ times the same expression}",
            r"G_e = \psi \gamma_u (V_t - V_0)",
            r"F_a = \frac{G_e}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}}, \quad \eta = \frac{F}{F_a}",
            r"\psi = 1.0 \text{ at } \frac{P_h}{F} = 0.15 \text{ to } 0.75 \text{ at } \frac{P_h}{F} = 1, \quad \text{times } 0.8 \text{ for } \alpha < 45^\circ",
            r"b_t = b + 2 h_1 \tan \alpha_u",
        ],
    },
    "mechanical/C-2408": {
        "group": "foundation-stability",
        "slug": "c-2408-uplift-shear-method",
        "featured_case": "C-2408-V1",
        "guidance": (
            "Use this when the footing is cast into a hole in undisturbed soil, for example with an "
            "underreamed base. The soil then has to shear before it lets go, which carries more than its "
            "weight alone. Read the two factors from the curves of the code first."
        ),
        "formulas_latex": [
            r"h_{cr} = k_{cr} d, \quad h_1 = \min(h_t, h_{cr})",
            r"V_e = \psi (0.4 A_1 c h_1^2 + 0.8 A_2 \gamma_t h_1^3)",
            r"G_e = \gamma_t \left[ \frac{\pi}{4} d^2 (h_t - h_1) - \Delta V_0 \right]",
            r"F_a = \frac{V_e + G_e}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}}, \quad \eta = \frac{F}{F_a}",
            r"\text{soft plastic clay: } V_e = 8 d^2 c, \quad G_e = 0",
        ],
    },
    "mechanical/C-2412": {
        "group": "foundation-stability",
        "slug": "c-2412-ballast-against-floating",
        "featured_case": "C-2412-V1",
        "guidance": (
            "Use this for basements, pits and tanks below the water table. Check the empty structure, and the "
            "time before the upper floors and the soil are in place. Soil on an overhang of the base slab is "
            "often cheaper than thick concrete inside."
        ),
        "formulas_latex": [
            r"S = \gamma_w A h_w",
            r"G_s = A_s (\gamma_s h_1 + \gamma_{sat} h_2)",
            r"W = G + G_s + G_t + R, \quad K = \frac{W}{S}, \quad \eta = \frac{K_s}{K}",
            r"\Delta G = K_s S - W \ge 0, \quad t_b = \frac{\Delta G}{\gamma_b A_b}",
        ],
    },
    "mechanical/C-2501": {
        "group": "foundation-seismic",
        "slug": "c-2501-seismic-bearing-capacity",
        "featured_case": "C-2501-V1",
        "guidance": (
            "Use this after the check without the earthquake. Soil carries more for a short time, so its "
            "capacity is raised by up to half. The pressures now contain the earthquake. Firm soil gains more "
            "than soft soil, and mud gains nothing. Tall slender buildings must keep the whole base in "
            "contact."
        ),
        "formulas_latex": [
            r"f_{aE} = \zeta_a f_a, \quad \zeta_a \text{ from Table 4.2.3}",
            r"\eta_p = \frac{p}{f_{aE}}, \quad \eta_m = \frac{p_{max}}{1.2 f_{aE}}",
            r"\eta = \max(\eta_p, \eta_m)",
            r"r_a = 15 \, \%, \quad 0 \text{ for } h_b > 4",
        ],
    },
    "mechanical/C-2502": {
        "group": "foundation-seismic",
        "slug": "c-2502-liquefaction-screening",
        "featured_case": "C-2502-V1",
        "guidance": (
            "Use this first when there is sand or silt below the water table in an earthquake area. If one "
            "condition is met, you are done and need no blow counts. If none is met, the soil does not have "
            "to liquefy, but it needs the test with blow counts in mechanical/L-8008."
        ),
        "formulas_latex": [
            r"d_0 = 6, \; 7, \; 8 \text{ m (silt)}, \quad 7, \; 8, \; 9 \text{ m (sand) for intensity } 7, \; 8, \; 9",
            r"d_{bu} = \max(d_b, 2 \text{ m})",
            r"m_1 = d_u - (d_0 + d_{bu} - 2)",
            r"m_2 = d_w - (d_0 + d_{bu} - 3)",
            r"m_3 = d_u + d_w - (1.5 d_0 + 2 d_{bu} - 4.5)",
            r"K_2 = 1: \; \rho_c \ge 10, \; 13, \; 16 \, \% \text{ for intensity } 7, \; 8, \; 9",
            r"K_l = 1 \text{ for } K_1 = 1, \; K_2 = 1 \text{ or } \max(m_1, m_2, m_3) > 0",
        ],
    },
    "mechanical/C-2509": {
        "group": "foundation-seismic",
        "slug": "c-2509-seismic-footing-sliding",
        "featured_case": "C-2509-V1",
        "guidance": (
            "Use this to see whether a footing slides in the design earthquake to Eurocode 8. Above the water "
            "table friction holds it; below the water table the quick strength of the soil counts. The soil "
            "in front may help, but only with 30 % of its full resistance and only when it lies tight against "
            "the concrete."
        ),
        "formulas_latex": [
            r"\text{above water: } F_{Rd} = \frac{N_{Ed} \tan \delta}{\gamma_\varphi}",
            r"\text{below water: } F_{Rd} = \frac{A c_u}{\gamma_{cu}}",
            r"E_{30} = 0.3 E_{pd}, \quad R_d = F_{Rd} + E_{30}, \quad \eta = \frac{V_{Ed}}{R_d}",
        ],
    },
    "mechanical/C-3001": {
        "group": "foundation-settlement",
        "slug": "c-3001-settlement-by-layers",
        "featured_case": "C-3001-V1",
        "guidance": (
            "Use this for the settlement of a single footing to the Chinese code. Enter the modulus of each "
            "layer for the stress it really gets. The experience factor corrects the theory with measured "
            "buildings: soft soil settles more, stiff soil much less. If the warning about the depth comes, "
            "add layers."
        ),
        "formulas_latex": [
            r"A_i = \int_{z_{i-1}}^{z_i} \alpha \, dz = z_i \bar{\alpha}_i - z_{i-1} \bar{\alpha}_{i-1}",
            r"s' = \sum \frac{p_0 A_i}{E_{si}}",
            r"E_m = \frac{\sum A_i}{\sum A_i / E_{si}}",
            r"s = \psi s', \quad \psi = \psi_s \text{ from } E_m \text{ and } \frac{p_0}{f_{ak}}",
            r"\delta_n = \frac{\Delta s'_n}{s'} \le 2.5 \, \%",
            r"\Delta z = 0.3, \; 0.6, \; 0.8, \; 1.0 \text{ m for } b \le 2, \; 4, \; 8, \; > 8 \text{ m}",
        ],
    },
    "mechanical/C-3002": {
        "group": "foundation-settlement",
        "slug": "c-3002-settlement-depth",
        "featured_case": "C-3002-V1",
        "guidance": (
            "Use this before you order borings: they have to reach at least this deep. The short formula "
            "looks at the width only. A long footing presses deeper than a square one, and the second result "
            "shows by how much."
        ),
        "formulas_latex": [
            r"z_n = b (2.5 - 0.4 \ln b), \quad 1 \le b \le 30 \text{ m}",
            r"\Delta z = 0.3, \; 0.6, \; 0.8, \; 1.0 \text{ m for } b \le 2, \; 4, \; 8, \; > 8 \text{ m}",
            r"A(z) = \int_0^z \alpha \, dz \text{ below the centre}",
            r"A(z_t) - A(z_t - \Delta z) = 0.025 A(z_t)",
            r"\delta_n = \frac{A(z_n) - A(z_n - \Delta z)}{A(z_n)}",
        ],
    },
    "mechanical/C-3003": {
        "group": "foundation-settlement",
        "slug": "c-3003-neighbour-settlement",
        "featured_case": "C-3003-V1",
        "guidance": (
            "Use this when a new building stands close to an old one, or when footings stand close together. "
            "Put the point where you want the settlement at zero and give the place of each load. Run it for "
            "both sides of the old building to see its tilt."
        ),
        "formulas_latex": [
            r"\sigma_z(z) = \sum K_j(z) p_j",
            r"s = \psi_s \sum_i \frac{1}{E_{si}} \int_{z_{i-1}}^{z_i} \sigma_z \, dz",
            r"s = s_1 + s_a",
            r"E_m = \frac{\int \sigma_z \, dz}{\sum_i \frac{1}{E_{si}} \int_i \sigma_z \, dz}",
            r"\delta_n = \frac{\Delta s_n}{s} \le 2.5 \, \%",
        ],
    },
    "mechanical/C-3101": {
        "group": "foundation-settlement",
        "slug": "c-3101-elastic-settlement",
        "featured_case": "C-3101-V1",
        "guidance": (
            "Use this for a first estimate on deep, even ground, and for the quick part of the settlement of "
            "clay. The modulus decides the result, and it is hard to measure, so try a low and a high value. "
            "A stiff footing settles evenly, a little less than the centre of a flexible one."
        ),
        "formulas_latex": [
            r"S = \frac{p B (1 - \nu^2)}{E} I D_f",
            r"m = \frac{L}{B}: \; I_k = \frac{1}{\pi} \left[ m \operatorname{arsinh} \frac{1}{m} + \operatorname{arsinh} m \right], \quad I_c = 2 I_k",
            r"I_m = I_c + \frac{2 \left[ 1 + m^3 - (1 + m^2)^{3/2} \right]}{3 \pi m}",
            r"\text{circle: } I_c = 1, \quad I_k = \frac{2}{\pi}, \quad I_m = \frac{8}{3 \pi}",
            r"S_r = 0.8 S_c",
        ],
    },
    "mechanical/C-3102": {
        "group": "foundation-settlement",
        "slug": "c-3102-schmertmann-settlement",
        "featured_case": "C-3102-V1",
        "guidance": (
            "Use this for footings on sand, where samples for a compression test cannot be taken. The moduli "
            "come from blow counts or cone tests. Most of the settlement comes from the sand at about half to "
            "one width below the base. Sand also creeps, so look at the value after some years too."
        ),
        "formulas_latex": [
            r"\Delta p = p - p_o, \quad \lambda = \frac{L_f / B_f - 1}{9}, \quad 0 \le \lambda \le 1",
            r"I_{zB} = 0.1 + 0.1 \lambda, \quad D_{IP} = B_f (0.5 + 0.5 \lambda), \quad D_I = B_f (2 + 2 \lambda)",
            r"I_{zp} = 0.5 + 0.1 \sqrt{\frac{\Delta p}{p_{op}}}, \quad p_{op} = p_o + \gamma' D_{IP}",
            r"X = 1.25 + 0.5 \lambda \text{ from blow counts or cone tests}, \quad \text{otherwise } 1",
            r"C_1 = 1 - 0.5 \frac{p_o}{\Delta p} \ge 0.5, \quad C_2 = 1 + 0.2 \lg \frac{t}{0.1}",
            r"S_i = C_1 C_2 \Delta p \sum \frac{h_i I_z}{X E_i}, \quad S_0 \text{ the same with } C_2 = 1",
        ],
    },
    "mechanical/C-3105": {
        "group": "foundation-settlement",
        "slug": "c-3105-primary-consolidation",
        "featured_case": "C-3105-V1",
        "guidance": (
            "Use this for clay below the water table, with values from an oedometer test. Clay that carried "
            "more in the past, for example below ice or an old building, settles only little up to that "
            "stress. Beyond it the settlement grows about five to ten times faster."
        ),
        "formulas_latex": [
            r"p_f = p_i + \Delta p, \quad p_c = p_i \text{ when not given}",
            r"S_r = \sum \frac{H_i C_r}{1 + e_0} \lg \frac{\min(p_f, p_c)}{p_i}",
            r"S_v = \sum \frac{H_i C_c}{1 + e_0} \lg \frac{\max(p_f, p_c)}{p_c}",
            r"S_{oed} = S_r + S_v, \quad S_f = \lambda S_{oed}",
            r"\varepsilon = \frac{S_{oed}}{H}",
        ],
    },
    "mechanical/C-3201": {
        "group": "foundation-settlement",
        "slug": "c-3201-degree-of-consolidation",
        "featured_case": "C-3201-V1",
        "guidance": (
            "Use this to plan how long a preload must stay, or when a floor can be finished. The time grows "
            "with the square of the drainage path, so a sand seam in the middle of the clay cuts it to a "
            "quarter. Check on site with settlement marks."
        ),
        "formulas_latex": [
            r"H_d = \frac{H}{2} \text{ with drainage at both faces}, \quad H \text{ at one}",
            r"T_v = \frac{c_v t}{H_d^2}",
            r"U = 1 - \sum_{k=0}^{\infty} \frac{2}{M^2} e^{-M^2 T_v}, \quad M = \frac{\pi (2 k + 1)}{2}",
            r"S_t = U S_f, \quad S_e = S_f - S_t",
            r"t_w = \frac{T_w H_d^2}{c_v}, \quad U(T_w) = U_w",
        ],
    },
    "mechanical/C-3301": {
        "group": "foundation-settlement",
        "slug": "c-3301-building-settlement-limits",
        "featured_case": "C-3301-V1",
        "guidance": (
            "Use this to judge the settlements that you have calculated. A building seldom suffers from "
            "settling as a whole. It cracks when one part sinks more than the next. The answer compares the "
            "difference between two points with the limits of the Chinese code."
        ),
        "formulas_latex": [
            r"\Delta s = |s_1 - s_2|, \quad \theta = \frac{\Delta s}{l}, \quad \eta = \frac{\theta}{\theta_a}, \quad \Delta s_a = \theta_a l",
            r"\text{frame: } \theta_a = 0.002 \text{, high compressibility } 0.003",
            r"\text{infilled edge columns: } 0.0007, 0.001 \text{; free structure: } 0.005",
            r"\text{masonry wall: } 0.002, 0.003",
            r"\text{whole building: } 0.004, 0.003, 0.0025, 0.002 \text{ for } H_g \le 24, \le 60, \le 100, > 100 \text{ m}",
        ],
    },
    "mechanical/C-3302": {
        "group": "foundation-settlement",
        "slug": "c-3302-tower-settlement-limits",
        "featured_case": "C-3302-V1",
        "guidance": (
            "Use this to find how far a tower, a mast or a wind turbine may settle and lean. Tall structures "
            "bear much less tilt than low ones, because their top moves with it. Enter the settlements of two "
            "opposite edges to check the tilt, or the difference between separate footings."
        ),
        "formulas_latex": [
            r"\tan \theta = \frac{|s_1 - s_2|}{b}",
            r"\text{tower: } s_a = 400 \text{ to } 150 \text{ mm}, \quad \theta_a = 0.008 \text{ to } 0.001 \text{ by the height } H",
            r"\text{petrochemical: } s_a = 200 \text{ mm}, \quad \theta_a = 0.004 \text{, fractionating with } d_0 > 3.2 \text{ m: } 0.0025",
            r"\text{wind turbine: } s_a = 100 \text{ mm}, \quad \theta_a = 0.004",
            r"\Delta s_a = 0.002 l, \; 0.003 l \text{ or } 0.005 l",
            r"\eta_s = \frac{s}{s_a}, \quad \eta_\theta = \frac{\tan \theta}{\theta_a}, \quad \eta_d = \frac{\Delta s}{\Delta s_a}",
        ],
    },
    "mechanical/C-3305": {
        "group": "foundation-settlement",
        "slug": "c-3305-footing-tilt-settlement",
        "featured_case": "C-3305-V1",
        "guidance": (
            "Use this to see how far a stiff footing leans under a moment, for example from wind on a mast. "
            "The ground is treated as one elastic body. For a quick load use the undrained modulus, for a "
            "lasting load the lower drained one. If one edge lifts off, the real tilt is larger."
        ),
        "formulas_latex": [
            r"G = \frac{E}{2 (1 + \nu)}, \quad b = \min(B, L), \quad l = \max(B, L)",
            r"K_z = \frac{G l}{1 - \nu} \left( 0.73 + 1.54 \left( \frac{b}{l} \right)^{0.75} \right)",
            r"\text{along } b: \; K = \frac{G}{1 - \nu} \left( \frac{l b^3}{12} \right)^{0.75} \left( \frac{l}{b} \right)^{0.25} \left( 2.4 + 0.5 \frac{b}{l} \right)",
            r"\text{along } l: \; K = \frac{G}{1 - \nu} \left( \frac{b l^3}{12} \right)^{0.75} 3 \left( \frac{l}{b} \right)^{0.15}",
            r"s_0 = \frac{N}{K_z}, \quad \theta_B = \frac{M_B}{K_B}, \quad \theta_L = \frac{M_L}{K_L}",
            r"s_{max}, s_{min} = s_0 \pm \frac{\theta_B B + \theta_L L}{2}",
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
    "mechanical/C-4002": {
        "group": "foundation-footings",
        "slug": "c-4002-plain-footing-shear",
        "featured_case": "C-4002-V1",
        "guidance": (
            "Use this when the soil below a plain footing is strong and the pressure goes above 300 kPa. The "
            "usual rule for the height covers bending only. If the shear is too large, make the footing "
            "higher or change to a reinforced one."
        ),
        "formulas_latex": [
            r"V_s = p_j b_2 l",
            r"V_c = 0.366 f_t A, \quad A = l H_0",
            r"\eta = \frac{V_s}{V_c}, \quad H_{min} = \eta H_0, \quad b_{max} = \frac{b_2}{\eta}",
        ],
    },
    "mechanical/C-4004": {
        "group": "foundation-footings",
        "slug": "c-4004-plain-footing-eurocode",
        "featured_case": "C-4004-V1",
        "guidance": (
            "Use this for a small footing without bars below a wall or a column, to Eurocode 2. The overhang "
            "bends upwards like a short bracket, and the concrete alone must hold the pull at its lower face. "
            "More pressure or weaker concrete needs a thicker footing. If it gets too thick, reinforce it."
        ),
        "formulas_latex": [
            r"n = \frac{1}{0.85} \sqrt{\frac{3 \sigma_{gd}}{f_{ctd}}}, \quad h_{req} = n a",
            r"f_{ctd} = \alpha_{ct} \frac{0.7 f_{ctm}}{\gamma_c}",
            r"f_{ctm} = 0.30 f_{ck}^{2/3} \text{, above C50: } 2.12 \ln \left( 1 + \frac{f_{ck} + 8}{10} \right)",
            r"h_2 = 2 a, \quad \tan \theta = n, \quad \eta = \frac{h_{req}}{h_F}, \quad a_{max} = \frac{h_F}{n}",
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
    "mechanical/C-4006": {
        "group": "foundation-footings",
        "slug": "c-4006-aci-wall-footing",
        "featured_case": "C-4006-V1",
        "guidance": (
            "Use this for a strip footing below a wall to the American code of 1995, which is free to read. "
            "The soil sets the width with the loads as they are; the concrete and the bars are checked with "
            "the loads times their factors. The thickness usually follows from the shear, since such footings "
            "get no stirrups."
        ),
        "formulas_latex": [
            r"q_s = \frac{D + L}{b}, \quad b_{req} = \frac{D + L}{q_a}, \quad \eta_s = \frac{q_s}{q_a}",
            r"q_u = \frac{1.4 D + 1.7 L}{b}, \quad b_1 = \frac{b - b_w}{2}, \quad d = h - a_s",
            r"V_u = q_u (b_1 - d), \quad V_c = 0.85 \cdot 2 \sqrt{f_c} \, d \text{ (psi)}, \quad \eta = \frac{V_u}{V_c}",
            r"M_u = \frac{q_u b_1^2}{2} \text{, for masonry } b_1 + \frac{b_w}{4} \text{ in place of } b_1",
            r"M_u = 0.9 A_{s1} f_{yk} \left( d - \frac{x_a}{2} \right), \quad x_a = \frac{A_{s1} f_{yk}}{0.85 f_c}",
            r"A_{smin} = 0.0018 h \text{ for bars of 414 MPa}, \; 0.0020 h \text{ for weaker ones}",
            r"A_s = \max(A_{s1}, A_{smin}), \quad s_{max} = \min(3 h, 457 \text{ mm})",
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
    "mechanical/C-4109": {
        "group": "foundation-footings",
        "slug": "c-4109-uplift-top-bars",
        "featured_case": "C-4109-V1",
        "guidance": (
            "Use this for footings that are pulled up. The slab then bends the other way, and the tension is "
            "at its top, where ordinary footings have no bars. Take the soil weight from the uplift check, "
            "without its safety factor."
        ),
        "formulas_latex": [
            r"p = \frac{1.35 G}{b l}",
            r"M_1 = \frac{a_1^2 (2 l + a_t) p}{6}, \quad a_1 = \frac{b - b_t}{2}",
            r"M_2 = \frac{(l - a_t)^2 (2 b + b_t) p}{24}",
            r"a_{m1} = \frac{M_1}{0.9 f_y h_0 l}, \quad a_{m2} = \frac{M_2}{0.9 f_y h_0 b}, \quad a_{min} = \rho_{min} h",
            r"a_{s1} = \max(a_{m1}, a_{min}), \quad a_{s2} = \max(a_{m2}, a_{min})",
        ],
    },
    "mechanical/C-4201": {
        "group": "foundation-footings",
        "slug": "c-4201-aci-footing-pressure",
        "featured_case": "C-4201-V1",
        "guidance": (
            "Start a footing design to the American code here. The soil sets the size of the base with the "
            "loads as they are. The concrete is then checked with the loads times their factors. The answer "
            "also shows where to check moment, shear and punching, and gives the square that stands for a "
            "round column."
        ),
        "formulas_latex": [
            r"P_u = 1.4 D + 1.7 L_l, \quad q_u = \frac{P_u}{B L}",
            r"q_s = \frac{D + L_l}{B L}, \quad A_{req} = \frac{D + L_l}{q_a}, \quad \eta_s = \frac{q_s}{q_a}",
            r"\text{round or many-sided column: } c_{1e} = c_{2e} = \sqrt{A_c}",
            r"l_1 = \frac{L - c_{1e}}{2}, \quad l_2 = \frac{B - c_{2e}}{2}, \quad l_{v1} = l_1 - d, \quad l_{v2} = l_2 - d",
            r"b_0 = 2 (c_{1e} + c_{2e} + 2 d)",
            r"V_u = P_u - q_u (c_{1e} + d)(c_{2e} + d)",
        ],
    },
    "mechanical/C-4202": {
        "group": "foundation-footings",
        "slug": "c-4202-aci-footing-shear",
        "featured_case": "C-4202-V1",
        "guidance": (
            "Use this to see whether a footing is thick enough without stirrups. The column can push a block "
            "out of the footing, or the overhang can shear off across the whole width. Usually the first "
            "check decides. Enter the loads with their load factors."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad d = h - a_s",
            r"V_1 = B l_v \left( q + q_m \left( 1 - \frac{l_v}{L} \right) \right), \quad l_v = \frac{L - c_1}{2} - d, \quad V_2 = L q \left( \frac{B - c_2}{2} - d \right)",
            r"v_{c1} = 0.85 \cdot 2 \sqrt{f_{ck}} \text{ (psi)}, \quad \eta_1 = \frac{V_1}{B d v_{c1}}, \quad \eta_2 = \frac{V_2}{L d v_{c1}}",
            r"b_0 = 2 (c_1 + c_2 + 2 d), \quad V_u = N - q (c_1 + d)(c_2 + d)",
            r"v_u = \frac{V_u}{b_0 d} + \frac{\gamma_v M (c_1 + d)}{2 J_c}",
            r"\gamma_v = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{(c_1 + d) / (c_2 + d)}}",
            r"J_c = \frac{d (c_1 + d)^3}{6} + \frac{(c_1 + d) d^3}{6} + \frac{d (c_2 + d)(c_1 + d)^2}{2}",
            r"v_c = 0.85 k_c \sqrt{f_{ck}}, \quad k_c = \min \left( 4, \; 2 + \frac{4}{\beta_c}, \; \frac{40 d}{b_0} + 2 \right)",
            r"\beta_c = \text{long side over short side of the column}",
        ],
    },
    "mechanical/C-4203": {
        "group": "foundation-footings",
        "slug": "c-4203-aci-footing-steel",
        "featured_case": "C-4203-V1",
        "guidance": (
            "Use this for the bars at the bottom of a footing to the American code. The soil bends each "
            "overhang upwards about the face of the column. In a long footing the short bars must lie closer "
            "together below the column, in a band as wide as the short side."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"A_m: \; M = 0.9 A_m f_{yk} \left( d - \frac{x_a}{2} \right), \quad x_a = \frac{A_m f_{yk}}{0.85 f_{ck} b}, \quad d = h - a_s",
            r"A_{min} = 0.0018 b h \text{ for bars of 414 MPa}, \; 0.0020 b h \text{ for weaker ones}",
            r"A_s = \max(A_m, A_{min}), \quad s_{max} = \min(3 h, 457 \text{ mm})",
            r"\gamma_s = \frac{2}{\beta + 1}, \quad \beta = \frac{\text{long side}}{\text{short side}}, \quad A_{sb} = \gamma_s A_s \text{ (short bars)}, \quad b_s = \text{short side}",
        ],
    },
    "mechanical/C-4204": {
        "group": "foundation-footings",
        "slug": "c-4204-aci-column-dowels",
        "featured_case": "C-4204-V1",
        "guidance": (
            "Use this for the joint between a column and its footing. The concrete below the column can take "
            "a high pressure, because the wide footing around it holds it together. What it cannot take goes "
            "through steel bars across the joint. Some bars are needed even when the concrete is enough."
        ),
        "formulas_latex": [
            r"N_{b1} = 0.70 \cdot 0.85 f_{cc} c_1 c_2, \quad N_{b2} = 0.70 \cdot 0.85 f_{ck} c_1 c_2 k_b",
            r"k_b = \sqrt{\frac{A_2}{c_1 c_2}} \le 2, \quad A_2 = (c_1 + 2 r)(c_2 + 2 r)",
            r"r = \min \left( \frac{L - c_1}{2}, \frac{B - c_2}{2}, 2 h \right)",
            r"N_b = \min(N_{b1}, N_{b2}), \quad N_d = N - N_b, \quad \eta_b = \frac{N}{N_b}",
            r"A_{dmin} = 0.005 c_1 c_2",
            r"A_d = \max \left( \frac{N_d}{0.70 f_{yk}}, \frac{T_u}{0.90 f_{yk}}, A_{dmin} \right)",
            r"A_n = \frac{n \pi \varphi^2}{4}, \quad \eta_d = \frac{A_d}{A_n}",
            r"l_{dc} = \max \left( \frac{0.02 \varphi f_{yk}}{\sqrt{f_{ck}}}, 0.0003 \varphi f_{yk} \right) \text{ (psi), cut by } N_d, \ge 8 \text{ in}",
            r"l_{0c} = 0.0005 f_{yk} \varphi \text{ (psi)} \ge 12 \text{ in}",
        ],
    },
    "mechanical/C-4205": {
        "group": "foundation-footings",
        "slug": "c-4205-aci-footing-anchorage",
        "featured_case": "C-4205-V1",
        "guidance": (
            "Use this to see whether the bars of a footing are long enough beyond the face of the column. In "
            "a small footing thick bars may need more length than there is. Then use thinner bars, or bend "
            "the ends up into a hook."
        ),
        "formulas_latex": [
            r"l_a = \frac{L - c_1}{2} - c_e",
            r"l_d = \frac{3}{40} \frac{f_{yk}}{\sqrt{f_{ck}}} \frac{\beta \gamma}{k} \varphi r_s \text{ (psi)} \ge 12 \text{ in}",
            r"k = \frac{1}{\varphi} \min \left( c + \frac{\varphi}{2}, \frac{a + \varphi}{2} \right) = 1 \text{ to } 2.5, \quad \gamma = 0.8 \text{ up to No. 6 bars}",
            r"l_{dh} = \frac{1200 \varphi}{\sqrt{f_{ck}}} \frac{f_{yk}}{60000} r_s \text{ (psi)} \ge 8 \varphi \text{ and } 6 \text{ in}",
            r"\eta = \frac{l_d}{l_a}, \quad \eta_h = \frac{l_{dh}}{l_a}",
        ],
    },
    "mechanical/C-4301": {
        "group": "foundation-footings",
        "slug": "c-4301-eurocode-footing-punching",
        "featured_case": "C-4301-V1",
        "guidance": (
            "Use this for a footing without stirrups to Eurocode 2. In a footing the worst perimeter often "
            "lies closer than 2d to the column. The soil pressure inside helps, but the concrete is stronger "
            "there too. The calculation tries all distances and keeps the worst."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad d = h - a_s, \quad 0 < a \le 2 d \text{ and inside the footing}",
            r"u = 2 (c_1 + c_2) + 2 \pi a, \quad V_{red} = N - q (c_1 c_2 + 2 a (c_1 + c_2) + \pi a^2)",
            r"v_{Ed} = \frac{V_{red}}{u d} \left( 1 + k_1 \frac{M u}{V_{red} W} \right)",
            r"W = \frac{c_1^2}{2} + c_1 c_2 + 2 c_2 a + 4 a^2 + \pi a c_1",
            r"v_{Rdc} = 0.12 k (100 \rho_l f_{ck})^{1/3} \ge 0.035 k^{1.5} \sqrt{f_{ck}}, \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"v_{Rd} = v_{Rdc} \frac{2 d}{a}, \quad \eta_p = \max \frac{v_{Ed}}{v_{Rd}}",
            r"v_0 = \frac{\beta N}{2 (c_1 + c_2) d}, \quad \beta = 1 + k_1 \frac{M}{N} \frac{u_1}{W_1} \text{ at } a = 2 d",
            r"v_{max} = 0.4 \cdot 0.6 \left( 1 - \frac{f_{ck}}{250} \right) \frac{f_{ck}}{1.5}",
            r"\eta_1, \eta_2 = \text{one-way shear at } d \text{ from the column over } v_{Rdc}",
        ],
    },
    "mechanical/C-4302": {
        "group": "foundation-footings",
        "slug": "c-4302-punching-beta-factor",
        "featured_case": "C-4302-V1",
        "guidance": (
            "Use this when a column brings a moment into a slab or a footing. The shear is then higher on one "
            "side of the column. Eurocode 2 covers this with a factor on the punching force. It also gives "
            "simple values for ordinary buildings, which are shown next to the exact one."
        ),
        "formulas_latex": [
            r"v_{Ed} = \frac{\beta V_{Ed}}{u_1 d}, \quad e_1 = \frac{M_1}{V_{Ed}}, \quad e_2 = \frac{M_2}{V_{Ed}}",
            r"\text{rectangle inside: } \beta = 1 + k e_1 \frac{u_1}{W_1}, \quad u_1 = 2 (c_1 + c_2) + 4 \pi d",
            r"W_1 = \frac{c_1^2}{2} + c_1 c_2 + 4 c_2 d + 16 d^2 + 2 \pi d c_1",
            r"\text{two moments: } \beta = 1 + 1.8 \sqrt{\left( \frac{e_1}{c_2 + 4 d} \right)^2 + \left( \frac{e_2}{c_1 + 4 d} \right)^2}",
            r"\text{circle inside: } \beta = 1 + 0.6 \pi \frac{e}{c_1 + 4 d}",
            r"\text{edge: } \beta = \frac{u_1}{u_r} + k e_2 \frac{u_1}{W_1}, \quad u_r = c_2 + 2 \min(1.5 d, 0.5 c_1) + 2 \pi d",
            r"\text{edge: } W_1 = \frac{c_2^2}{4} + c_1 c_2 + 4 c_1 d + 8 d^2 + \pi d c_2",
            r"\text{corner: } \beta = \frac{u_1}{u_r}, \quad u_r = \min(1.5 d, 0.5 c_1) + \min(1.5 d, 0.5 c_2) + \pi d",
            r"k = 0.45, 0.60, 0.70, 0.80 \text{ at } \frac{c_1}{c_2} = 0.5, 1, 2, 3 \text{; edge: } \frac{c_1}{2 c_2}",
        ],
    },
    "mechanical/C-4303": {
        "group": "foundation-footings",
        "slug": "c-4303-eurocode-footing-steel",
        "featured_case": "C-4303-V1",
        "guidance": (
            "Use this for the bars at the bottom of a footing to Eurocode 2. It gives the steel in both "
            "directions and then looks at the ends of the bars. Near the edge a sloping crack can open, and a "
            "short piece of bar must hold the pull. If it cannot, bend the ends up."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"A_m \text{ from } M \text{ with the stress block of 3.1.7}, \quad f_{cd} = \frac{f_{ck}}{1.5}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"A_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013 \right) b d, \quad A_s = \max(A_m, A_{min})",
            r"x = \frac{h}{2}, \quad l_b = x - c_e, \quad R = \text{soil force on the length } x",
            r"z_e = l + 0.15 c - \frac{x}{2}, \quad F_s = \frac{R z_e}{0.9 d}, \quad \sigma_s = \frac{F_s}{A_s}",
            r"l_{bd} = \frac{\varphi}{4} \frac{\sigma_s}{f_{bd}} \ge 10 \varphi \text{ and } 100 \text{ mm}, \quad \eta = \frac{l_{bd}}{l_b}",
        ],
    },
    "mechanical/C-4306": {
        "group": "foundation-footings",
        "slug": "c-4306-hong-kong-pad-footing",
        "featured_case": "C-4306-V1",
        "guidance": (
            "Use this for a whole pad footing to the Hong Kong code. It gives the bars in both directions, "
            "says whether they must lie closer together below the column, and checks the shear across the "
            "width and around the column. The shear strength grows with the steel, so more bars can save a "
            "thin footing."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"A_m = \frac{M}{0.87 f_{yk} z}, \quad z \le 0.95 d, \quad A_s = \max(A_m, A_{min})",
            r"v_{c1}, v_{c2} = \frac{0.79}{1.25} \left( \frac{100 A_s}{b d} \right)^{1/3} \left( \frac{400}{d} \right)^{1/4} \left( \frac{f_{ck}}{25} \right)^{1/3}",
            r"\eta_1 = \max \frac{V(a)}{B d v_{c1}}, \quad v_{c1} \text{ times } \frac{2 d}{a} \text{ for } a < 2 d",
            r"u = 2 (c_1 + c_2) + 12 d, \quad V = N - q (c_1 + 3 d)(c_2 + 3 d)",
            r"V_{eff} = V + \frac{1.5 M}{c_2 + 3 d}, \quad v = \frac{V_{eff}}{u d}, \quad v_c = \frac{v_{c1} + v_{c2}}{2}",
            r"v_0 = \frac{N + 1.5 M / c_2}{2 (c_1 + c_2) d}, \quad v_{max} = \min(0.8 \sqrt{f_{ck}}, 7)",
            r"m = 1 \text{ if half the footing is above } \frac{3 c}{4} + \frac{9 d}{4}",
        ],
    },
    "mechanical/C-4307": {
        "group": "foundation-footings",
        "slug": "c-4307-is-456-pad-footing",
        "featured_case": "C-4307-V1",
        "guidance": (
            "Use this for a whole pad footing to the Indian code. It gives the bars in both directions, "
            "checks the shear across the width and around the column, and tells how much load the concrete "
            "below the column can take. The rest goes through bars across the joint."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"M = 0.87 f_{yk} A_m (d - 0.42 x), \quad 0.36 f_{ck} b x = 0.87 f_{yk} A_m, \quad A_s = \max(A_m, A_{min})",
            r"A_{min} = 0.0012 b h \text{, plain bars } 0.0015 b h, \quad \gamma_s = \frac{2}{\beta + 1}, \quad A_{sb} = \gamma_s A_s \text{ (short)}",
            r"\eta_1, \eta_2 = \text{shear force at } d \text{ from the column over } \tau_{c1} B d, \; \tau_{c2} L d",
            r"b_0 = 2 (c_1 + c_2 + 2 d), \quad V = N - q (c_1 + d)(c_2 + d)",
            r"\tau_v = \frac{V}{b_0 d} + \frac{\gamma_v M (c_1 + d)}{2 J}, \quad \gamma_v = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{(c_1 + d) / (c_2 + d)}}",
            r"\tau_p = \min \left( 0.5 + \frac{c_{min}}{c_{max}}, 1 \right) 0.25 \sqrt{f_{ck}}",
            r"N_b = 0.45 c_1 c_2 \min(f_{cc}, k_b f_{ck}), \quad k_b = \sqrt{\frac{A_1}{c_1 c_2}} \le 2",
            r"A_d = \max \left( \frac{N - N_b}{0.67 f_{yk}}, 0.005 c_1 c_2 \right)",
        ],
    },
    "mechanical/C-4401": {
        "group": "foundation-footings",
        "slug": "c-4401-two-column-footing",
        "featured_case": "C-4401-V1",
        "guidance": (
            "Use this when two columns stand so close together, or so near the boundary, that they share one "
            "footing. The footing gets the length that puts its middle below the common load. Then the soil "
            "pressure is even. Between the columns the footing bends upwards, so it needs bars at the top."
        ),
        "formulas_latex": [
            r"x_r = a + \frac{Q_2 s}{Q_1 + Q_2}, \quad L = 2 x_r",
            r"B_{req} = \frac{Q_1 + Q_2}{q_a L}, \quad \eta = \frac{B_{req}}{B}, \quad q_s = \frac{Q_1 + Q_2}{B L}",
            r"p(x) = \frac{N_1 + N_2}{L} + \frac{12 M_0}{L^3} \left( x - \frac{L}{2} \right)",
            r"M_0 = N_1 \left( a - \frac{L}{2} \right) + N_2 \left( a + s - \frac{L}{2} \right)",
            r"q_u = \max \frac{p}{B}",
            r"M(x) = \int_0^x p(t) (x - t) \, dt - \sum N_i (x - x_i), \quad V(x) = \int_0^x p \, dt - \sum N_i",
            r"M_t = -\min M \text{ between the columns, where } V = 0; \quad M_b, V_f \text{ at the column faces}",
            r"M_{ci} = \frac{N_i}{2 B} \left( \frac{B - b_i}{2} \right)^2",
        ],
    },
    "mechanical/C-4404": {
        "group": "foundation-footings",
        "slug": "c-4404-inverted-continuous-beam",
        "featured_case": "C-4404-V1",
        "guidance": (
            "Use this for the beam that joins a row of columns on a strip footing. Turn the picture upside "
            "down: the soil pressure is the load and the columns are the supports. This works for a stiff "
            "beam below a stiff building on even ground."
        ),
        "formulas_latex": [
            r"p(x) = \frac{\sum N_i}{L} + \frac{12 M_0}{L^3} \left( x - \frac{L}{2} \right), \quad M_0 = \sum \left( N_i \left( x_i - \frac{L}{2} \right) + M_i \right)",
            r"a M_{i-1} + 2 (a + b) M_i + b M_{i+1} = T_a + T_b",
            r"T_a = \frac{a^3 (7 p_{i-1} + 8 p_i)}{60}, \quad T_b = \frac{b^3 (8 p_i + 7 p_{i+1})}{60}",
            r"a, b \text{: spans left and right of column } i \text{; a column moment makes a step in } M",
            r"\text{end moments from the overhangs: } M = \int_0^{x_1} p(t) (x_1 - t) \, dt",
            r"\text{end spans and first inner columns times } k_e = 1.2",
            r"\delta = \max \frac{|N_i - R_i|}{N_i}, \quad h_{min} = \frac{l}{6}",
        ],
    },
    "mechanical/C-4405": {
        "group": "foundation-footings",
        "slug": "c-4405-strip-beam-statics",
        "featured_case": "C-4405-V1",
        "guidance": (
            "Use this next to the inverted beam method. It takes the real column loads and a straight line of "
            "soil pressure, and needs nothing but statics. It leaves out the stiffness of the building, so "
            "the moments are often larger. The truth lies in between."
        ),
        "formulas_latex": [
            r"p(x) = \frac{\sum N_i}{L} + \frac{12 M_0}{L^3} \left( x - \frac{L}{2} \right), \quad M_0 = \sum \left( N_i \left( x_i - \frac{L}{2} \right) + M_i \right)",
            r"V(x) = \int_0^x p \, dt - \sum N_i \text{ for the columns left of } x",
            r"M(x) = \int_0^x p(t) (x - t) \, dt - \sum N_i (x - x_i) + \sum M_i",
            r"M_b = \max M \text{ at a column}, \quad M_t = -\min M \text{ in a span, where } V = 0",
            r"x_r = \frac{L}{2} + \frac{M_0}{\sum N_i}",
        ],
    },
    "mechanical/C-4408": {
        "group": "foundation-footings",
        "slug": "c-4408-strip-footing-section",
        "featured_case": "C-4408-V1",
        "guidance": (
            "Use this for the cross section of a strip footing with a beam. The flange on each side bends up "
            "like a short cantilever and must carry its shear without stirrups. The beam itself needs "
            "stirrups when its shear is more than the concrete can take."
        ),
        "formulas_latex": [
            r"l_f = \frac{b_f - b}{2}, \quad M_f = \frac{p_j l_f^2}{2}, \quad V_f = p_j l_f",
            r"V_{fu} = 0.7 \beta_{hs} f_t h_{f0}, \quad \beta_{hs} = \left( \frac{800}{h_{f0}} \right)^{1/4}, \; h_{f0} \text{ from } 800 \text{ to } 2000 \text{ mm}",
            r"A_m = \frac{M_f}{0.9 f_y h_{f0}}, \quad A_{min} = 0.0015 h_f, \quad A_s = \max(A_m, A_{min})",
            r"\eta_b = \frac{V}{k_w \beta_c f_c b h_0}, \quad k_w = 0.25 \text{ for } \frac{h_0 - h_f}{b} \le 4, \; 0.2 \text{ from } 6",
            r"V_c = 0.7 f_t b h_0",
            r"V > V_c \text{: } a_v = \max \left( \frac{V - V_c}{f_{yv} h_0}, \frac{0.24 f_t b}{f_{yv}} \right)",
            r"V_u = V_c + f_{yv} a_{vg} h_0, \quad \eta_v = \frac{V}{V_u}",
        ],
    },
    "mechanical/C-4409": {
        "group": "foundation-footings",
        "slug": "c-4409-foundation-tie-beam",
        "featured_case": "C-4409-V1",
        "guidance": (
            "Use this for the beam that holds two footings or pile caps at the same distance. In an "
            "earthquake it is pulled and pressed in turn. If a wall stands on it, it also bends. The answer "
            "gives equal bars at the top and at the bottom."
        ),
        "formulas_latex": [
            r"\text{JGJ 94: } N = V_c \text{, or roughly } N = \frac{N_c}{10}",
            r"\text{EN 1998-5: } N = 0.3 \alpha S N_c \text{ (ground B)}, \; 0.4 \text{ (C)}, \; 0.6 \text{ (D)}",
            r"M = \frac{q l^2}{8}",
            r"A_n = \frac{N}{2 f_y} + \frac{M}{f_y (h - 2 a_s)}",
            r"A_{min} = \max \left( 0.002, \frac{0.45 f_t}{f_y} \right) b h \ge 2 \text{ bars of } 12 \text{ mm}, \quad A_s = \max(A_n, A_{min})",
            r"N_u = 0.9 \varphi (f_c b h + 2 f_y' A_s), \quad \varphi \text{ by } \frac{l}{\min(b, h)}",
            r"h_{min} = \max \left( \frac{l}{15}, 400 \text{ mm} \right)",
        ],
    },
    "mechanical/C-4504": {
        "group": "foundation-footings",
        "slug": "c-4504-socket-footing",
        "featured_case": "C-4504-V1",
        "guidance": (
            "Use this for a precast column that stands in a socket of its footing. The column must go in deep "
            "enough to be held firmly. The answer also gives the sizes of the socket and tells whether its "
            "walls need bars."
        ),
        "formulas_latex": [
            r"h_t = h \text{ below } 800 \text{ mm}, \; \max(0.9 h, 800) \text{ to } 1000 \text{ mm}, \; \max(0.8 h, 1000) \text{ above}",
            r"h_1 = \max(h_t, l_a), \quad h_s = h_1 + 50 \text{ mm}",
            r"a_1 = 150, 200, 200, 250, 300 \text{ mm for } h \text{ from } 0, 500, 800, 1000, 1500 \text{ mm}",
            r"t_{min} = 150, 200, 300, 350, 400 \text{ mm for the same ranges of } h",
            r"h_o = h + 150 \text{ mm}, \quad b_o = b + 150 \text{ mm}, \quad H = h_s + a_1",
            r"r_t = \frac{t}{h_2}; \; m = 1 \text{ from } 0.65 \text{ (small) or } 0.75 \text{ (large)}, \; 2 \text{ from } 0.5 \text{ (small), else } 3",
        ],
    },
    "mechanical/C-4507": {
        "group": "foundation-footings",
        "slug": "c-4507-column-starter-bars",
        "featured_case": "C-4507-V1",
        "guidance": (
            "Use this for the bars that stick out of a footing and join the column. They must be held well in "
            "the footing, and in an earthquake a little longer. If the footing is not high enough for a "
            "straight bar, the end is bent."
        ),
        "formulas_latex": [
            r"l_a \text{ from GB/T 50010, 8.3.1}",
            r"l_{aE} = 1.15 l_a \text{ (grades one and two)}, \; 1.05 l_a \text{ (three)}, \; l_a \text{ (four)}",
            r"l_s = h - a_s, \quad \eta = \frac{l_{aE}}{l_s}, \quad h_l = l_{aE} + a_s",
            r"\eta > 100 \% \text{: } l_s \ge l_{min} = 20 d, \quad l_w = \max(l_{aE} - l_s, 150 \text{ mm})",
            r"m_c = 1 \text{ for } h \ge 1200 \text{ mm (small eccentricity) or } 1400 \text{ mm (large)}",
        ],
    },
    "mechanical/C-4508": {
        "group": "foundation-concrete",
        "slug": "c-4508-embedded-plate-anchors",
        "featured_case": "C-4508-V1",
        "guidance": (
            "Use this for a steel plate that is cast into concrete, so that a bracket or a beam can be welded "
            "to it. Bars on its back hold it. The answer gives the area of these bars for any mix of shear, "
            "tension or compression, and bending."
        ),
        "formulas_latex": [
            r"\text{tension: } A_1 = \frac{V}{\alpha_r \alpha_v f_y} + \frac{N}{0.8 \alpha_b f_y} + \frac{M}{1.3 \alpha_r \alpha_b f_y z}",
            r"\text{tension: } A_2 = \frac{N}{0.8 \alpha_b f_y} + \frac{M}{0.4 \alpha_r \alpha_b f_y z}",
            r"\text{compression: } M_r = \max(M - 0.4 N_c z, 0), \quad V_r = V - 0.3 N_c \ge 0",
            r"\text{compression: } A_1 = \frac{V_r}{\alpha_r \alpha_v f_y} + \frac{M_r}{1.3 \alpha_r \alpha_b f_y z}",
            r"\text{compression: } A_2 = \frac{M_r}{0.4 \alpha_r \alpha_b f_y z}",
            r"A_s = \max(A_1, A_2), \quad \eta = \frac{A_s}{A_n}",
            r"\alpha_v = (4.0 - 0.08 d) \sqrt{\frac{f_c}{f_y}} \le 0.7, \quad \alpha_b = 0.6 + \frac{0.25 t}{d} \text{, } 1.0 \text{ if stiffened}",
            r"\alpha_r = 1.0, 0.9, 0.85 \text{ for } 2, 3, 4 \text{ layers}",
            r"A_{sb} = \frac{1.4 V}{f_y} - 1.25 \alpha_v A_n",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
FOUNDATION_SYMBOLS = {
    "1/tan α": r"1 / \tan \alpha",
    "A'": r"A'",
    "A'/A": r"A' / A",
    "A_dmin": r"A_{dmin}",
    "A_m1": r"A_{m1}",
    "A_m2": r"A_{m2}",
    "A_min": r"A_{min}",
    "A_min1": r"A_{min1}",
    "A_min2": r"A_{min2}",
    "A_req": r"A_{req}",
    "A_s1": r"A_{s1}",
    "A_s2": r"A_{s2}",
    "A_sb": r"A_{sb}",
    "A_sd": r"A_{sd}",
    "A_sl": r"A_{sl}",
    "A_smin": r"A_{smin}",
    "A_sp": r"A_{sp}",
    "B'": r"B'",
    "B_req": r"B_{req}",
    "C_N0": r"C_{N0}",
    "C_wq": r"C_{wq}",
    "C_wγ": r"C_{w\gamma}",
    "D_IP": r"D_{IP}",
    "E_30": r"E_{30}",
    "E_pd": r"E_{pd}",
    "E_si": r"E_{si}",
    "F_Rd": r"F_{Rd}",
    "F_max": r"F_{max}",
    "H_min": r"H_{min}",
    "I_zp": r"I_{zp}",
    "L'": r"L'",
    "M_b0": r"M_{b0}",
    "M_bx": r"M_{bx}",
    "M_by": r"M_{by}",
    "M_c1": r"M_{c1}",
    "M_c2": r"M_{c2}",
    "M_max": r"M_{max}",
    "N_160": r"N_{1,60}",
    "N_60": r"N_{60}",
    "N_Ed": r"N_{Ed}",
    "N_b1": r"N_{b1}",
    "N_b2": r"N_{b2}",
    "N_min": r"N_{min}",
    "N_γ": r"N_{\gamma}",
    "Q_max": r"Q_{max}",
    "S_oed": r"S_{oed}",
    "V_Ed": r"V_{Ed}",
    "V_eff": r"V_{eff}",
    "V_fu": r"V_{fu}",
    "V_red": r"V_{red}",
    "a_m1": r"a_{m1}",
    "a_m2": r"a_{m2}",
    "a_max": r"a_{max}",
    "a_min": r"a_{min}",
    "a_s1": r"a_{s1}",
    "a_s2": r"a_{s2}",
    "a_vg": r"a_{vg}",
    "b_max": r"b_{max}",
    "b_req": r"b_{req}",
    "b_γ": r"b_{\gamma}",
    "c_1e": r"c_{1e}",
    "c_2e": r"c_{2e}",
    "c_min": r"c_{min}",
    "d_bu": r"d_{bu}",
    "d_min": r"d_{min}",
    "e/b": r"e / b",
    "e_0u": r"e_{0u}",
    "f_a1": r"f_{a1}",
    "f_a2": r"f_{a2}",
    "f_aE": r"f_{aE}",
    "f_ak": r"f_{ak}",
    "f_az": r"f_{az}",
    "f_bd": r"f_{bd}",
    "f_cc": r"f_{cc}",
    "f_ck": r"f_{ck}",
    "f_ctd": r"f_{ctd}",
    "f_req": r"f_{req}",
    "f_rk": r"f_{rk}",
    "f_rk0": r"f_{rk0}",
    "f_tk": r"f_{tk}",
    "f_yd": r"f_{yd}",
    "f_yk": r"f_{yk}",
    "f_yv": r"f_{yv}",
    "h_cr": r"h_{cr}",
    "h_f0": r"h_{f0}",
    "h_max": r"h_{max}",
    "h_min": r"h_{min}",
    "h_req": r"h_{req}",
    "h_t/d": r"h_t / d",
    "i_γ": r"i_{\gamma}",
    "k_cr": r"k_{cr}",
    "l_0c": r"l_{0c}",
    "l_aE": r"l_{aE}",
    "l_ab": r"l_{ab}",
    "l_ac": r"l_{ac}",
    "l_b/φ": r"l_b / \varphi",
    "l_bd": r"l_{bd}",
    "l_dc": r"l_{dc}",
    "l_dh": r"l_{dh}",
    "l_lc": r"l_{lc}",
    "l_min": r"l_{min}",
    "l_v1": r"l_{v1}",
    "l_v2": r"l_{v2}",
    "p_cz": r"p_{cz}",
    "p_kmax": r"p_{kmax}",
    "p_kmin": r"p_{kmin}",
    "p_lim": r"p_{lim}",
    "p_max": r"p_{max}",
    "p_min": r"p_{min}",
    "q_all": r"q_{all}",
    "q_dg": r"q_{dg}",
    "q_dl": r"q_{dl}",
    "q_eu": r"q_{eu}",
    "q_net": r"q_{net}",
    "q_ns": r"q_{ns}",
    "q_ult": r"q_{ult}",
    "s'": r"s'",
    "s_max": r"s_{max}",
    "s_max2": r"s_{max2}",
    "s_min": r"s_{min}",
    "s_γ": r"s_{\gamma}",
    "t_min": r"t_{min}",
    "tan θ": r"tan \theta",
    "v_Ed": r"v_{Ed}",
    "v_Rd": r"v_{Rd}",
    "v_Rdc": r"v_{Rdc}",
    "v_c1": r"v_{c1}",
    "v_c2": r"v_{c2}",
    "v_max": r"v_{max}",
    "w_sat": r"w_{sat}",
    "z/b": r"z / b",
    "z_n/b": r"z_n / b",
    "ΔG": r"\Delta G",
    "ΔR": r"\Delta R",
    "ΔV_0": r"\Delta V_0",
    "Δf_b": r"\Delta f_b",
    "Δf_d": r"\Delta f_d",
    "Δp": r"\Delta p",
    "Δs": r"\Delta s",
    "Δs_a": r"\Delta s_a",
    "Δz": r"\Delta z",
    "Δκ": r"\Delta \kappa",
    "α": r"\alpha",
    "α_0": r"\alpha_0",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
    "α_6": r"\alpha_6",
    "α_E": r"\alpha_E",
    "α_b": r"\alpha_b",
    "α_cc": r"\alpha_{cc}",
    "α_ct": r"\alpha_{ct}",
    "α_m": r"\alpha_m",
    "α_r": r"\alpha_r",
    "α_u": r"\alpha_u",
    "α_v": r"\alpha_v",
    "β": r"\beta",
    "β_1": r"\beta_1",
    "β_c": r"\beta_c",
    "β_cor": r"\beta_{cor}",
    "β_h": r"\beta_h",
    "β_hp": r"\beta_{hp}",
    "β_hs": r"\beta_{hs}",
    "β_l": r"\beta_l",
    "β_r": r"\beta_r",
    "γ": r"\gamma",
    "γ'": r"\gamma'",
    "γ_0": r"\gamma_0",
    "γ_G": r"\gamma_G",
    "γ_R1": r"\gamma_{R1}",
    "γ_R2": r"\gamma_{R2}",
    "γ_a": r"\gamma_a",
    "γ_b": r"\gamma_b",
    "γ_c": r"\gamma_c",
    "γ_cu": r"\gamma_{cu}",
    "γ_d": r"\gamma_d",
    "γ_i": r"\gamma_i",
    "γ_m": r"\gamma_m",
    "γ_s": r"\gamma_s",
    "γ_sat": r"\gamma_{sat}",
    "γ_t": r"\gamma_t",
    "γ_u": r"\gamma_u",
    "γ_v": r"\gamma_v",
    "γ_w": r"\gamma_w",
    "γ_φ": r"\gamma_{\varphi}",
    "δ": r"\delta",
    "δ_n": r"\delta_n",
    "ε": r"\varepsilon",
    "ε_cu": r"\varepsilon_{cu}",
    "ζ_a": r"\zeta_a",
    "ζ_l": r"\zeta_l",
    "η": r"\eta",
    "η_0": r"\eta_0",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "η_b": r"\eta_b",
    "η_b0": r"\eta_{b0}",
    "η_c": r"\eta_c",
    "η_d": r"\eta_d",
    "η_d0": r"\eta_{d0}",
    "η_f": r"\eta_f",
    "η_h": r"\eta_h",
    "η_i": r"\eta_i",
    "η_m": r"\eta_m",
    "η_p": r"\eta_p",
    "η_s": r"\eta_s",
    "η_v": r"\eta_v",
    "η_θ": r"\eta_{\theta}",
    "θ": r"\theta",
    "θ_0": r"\theta_0",
    "θ_B": r"\theta_B",
    "θ_L": r"\theta_L",
    "θ_a": r"\theta_a",
    "κ": r"\kappa",
    "κ_0": r"\kappa_0",
    "κ_T": r"\kappa_T",
    "κ_min": r"\kappa_{min}",
    "λ": r"\lambda",
    "μ": r"\mu",
    "ν": r"\nu",
    "ξ": r"\xi",
    "ξ_b": r"\xi_b",
    "ξ_lim": r"\xi_{lim}",
    "ρ": r"\rho",
    "ρ_1": r"\rho_1",
    "ρ_b": r"\rho_b",
    "ρ_c": r"\rho_c",
    "ρ_d": r"\rho_d",
    "ρ_l": r"\rho_l",
    "ρ_min": r"\rho_{min}",
    "ρ_v": r"\rho_v",
    "σ'_s": r"\sigma '_s",
    "σ'_v": r"\sigma'_v",
    "σ'_z": r"\sigma'_z",
    "σ_0": r"\sigma_0",
    "σ_1": r"\sigma_1",
    "σ_2": r"\sigma_2",
    "σ_21": r"\sigma_{21}",
    "σ_D": r"\sigma_D",
    "σ_c": r"\sigma_c",
    "σ_gd": r"\sigma_{gd}",
    "σ_k": r"\sigma_k",
    "σ_n": r"\sigma_n",
    "σ_s": r"\sigma_s",
    "σ_z": r"\sigma_z",
    "σ_θ": r"\sigma_{\theta}",
    "τ_c1": r"\tau_{c1}",
    "τ_c2": r"\tau_{c2}",
    "τ_p": r"\tau_p",
    "τ_v": r"\tau_v",
    "φ": r"\varphi",
    "φ_1": r"\varphi_1",
    "φ_2": r"\varphi_2",
    "φ_H": r"\varphi_H",
    "φ_M": r"\varphi_M",
    "φ_S": r"\varphi_S",
    "φ_k": r"\varphi_k",
    "φ_min": r"\varphi_{min}",
    "φ_u": r"\varphi_u",
    "ψ": r"\psi",
    "ψ_r": r"\psi_r",
    "ψ_r0": r"\psi_{r0}",
    "ψ_s": r"\psi_s",
    "ψ_ze": r"\psi_{ze}",
    "ψ_zs": r"\psi_{zs}",
    "ψ_zw": r"\psi_{zw}",
    "ω": r"\omega",
}
