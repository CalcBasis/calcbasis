"""Catalog presentation of masonry structures (IDs J-1xxx to J-4xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

MASONRY_GROUPS = {
    "masonry-material": {
        "name": "Strength and stiffness of masonry",
        "name_zh": "砌体强度与变形指标",
        "description": (
            "Design strength of brick, block and grouted masonry in compression, tension, bending and "
            "shear, with the adjustment factors, and its stiffness, movement and friction."
        ),
    },
    "masonry-buildings": {
        "name": "Masonry buildings: scheme and slenderness",
        "name_zh": "砌体房屋静力方案与高厚比",
        "description": (
            "Static scheme from the cross walls, effective heights, slenderness of walls and columns, "
            "walls with pilasters or tie columns, and the moments from wind and floor beams."
        ),
    },
    "masonry-strength-checks": {
        "name": "Strength checks of plain masonry",
        "name_zh": "无筋砌体承载力",
        "description": (
            "Compression with eccentricity, T sections, local compression below loads, beam ends, pads "
            "and bearing beams, bending, and shear along the joints."
        ),
    },
}

MASONRY_SYMBOLS = {
    "f_vg": r"f_{vg}",
    "f_g0": r"f_{g0}",
    "f_tm": r"f_{tm}",
    "f_tm1": r"f_{tm1}",
    "f_tm2": r"f_{tm2}",
    "α_T": r"\alpha_T",
    "ε_s": r"\varepsilon_s",
    "ΔL_T": r"\Delta L_T",
    "ΔL_s": r"\Delta L_s",
    "β_lim": r"\beta_{lim}",
    "β_p": r"\beta_p",
    "β_w": r"\beta_w",
    "β_n": r"\beta_n",
    "μ_2w": r"\mu_{2w}",
    "μ_2n": r"\mu_{2n}",
    "M_cl": r"M_{cl}",
    "M_cu": r"M_{cu}",
    "H_0w": r"H_{0w}",
    "H_0n": r"H_{0n}",
    "H_0u": r"H_{0u}",
    "H_0c": r"H_{0c}",
    "H_0l": r"H_{0l}",
    "H_0b": r"H_{0b}",
    "H_i1": r"H_{i1}",
    "b_sp": r"b_{sp}",
    "N_ub": r"N_{ub}",
    "e_max": r"e_{max}",
    "τ_u": r"\tau_u",
    "r_σ": r"r_\sigma",
    "φ_b": r"\varphi_b",
}

MASONRY = {
    "mechanical/J-1001": {
        "group": "masonry-material",
        "slug": "j-1001-brick-masonry-strength",
        "featured_case": "J-1001-V1",
        "guidance": (
            "Start here for walls and piers of brick. Give section_area for piers and short walls: a pier "
            "of 370 by 490 mm loses about 12 % of its strength. Choose mortar fresh for a wall that must "
            "stand before its mortar has set. For hollow blocks use mechanical/J-1002, for tension and "
            "shear mechanical/J-1005."
        ),
        "formulas_latex": [
            r"f = \frac{\gamma_a f_k}{\gamma_f}",
            r"f_k = 1.6\, k_h f_B, \quad k_h = 0.9 \text{ for } \delta > 0.30, \text{ else } 1.0",
            r"\gamma_a = A + 0.7 \;(A < 0.3\,\mathrm{m}^2), \quad \text{reinforced: } A + 0.8 \;(A < 0.2\,\mathrm{m}^2)",
            r"\times\, 0.9 \text{ for cement mortar below M5}, \quad \times\, 1.1 \text{ for the building stage}",
        ],
    },
    "mechanical/J-1002": {
        "group": "masonry-material",
        "slug": "j-1002-block-masonry-strength",
        "featured_case": "J-1002-V1",
        "guidance": (
            "For walls of hollow blocks without grout. The result refers to the gross section, so do not "
            "take the cavities off the area. Free standing piers and walls of two leaves carry 30 % less "
            "per area. When the cavities are filled with concrete go on with mechanical/J-1003."
        ),
        "formulas_latex": [
            r"f = \frac{\gamma_a f_k}{\gamma_f}",
            r"f_k = 1.6\, k_s f_B",
            r"k_s = 0.7 \text{ (pier, double leaf)},\; 0.85 \text{ (T section)}, \quad \text{light blocks: } 0.8 \text{ (double leaf)}",
            r"\gamma_a = A + 0.7 \;(A < 0.3\,\mathrm{m}^2), \quad \text{reinforced: } A + 0.8 \;(A < 0.2\,\mathrm{m}^2); \quad \times\, 1.1 \text{ for the building stage}",
        ],
    },
    "mechanical/J-1003": {
        "group": "masonry-material",
        "slug": "j-1003-grouted-block-masonry",
        "featured_case": "J-1003-V1",
        "guidance": (
            "Give the share of cavities that really get grout: every cavity 1.0, every second one 0.5, "
            "every third one 0.33. With strong grout the limit of twice the plain strength often governs, "
            "and the warning says so. JGJ/T 14 prints tables for a void ratio of 0.49 that this "
            "calculation repeats."
        ),
        "formulas_latex": [
            r"f_{g0} = f + 0.6\, \alpha f_c, \quad \alpha = \delta \rho",
            r"f_g = \gamma_a \min(f_{g0},\, 2 f)",
            r"f_{vg} = \gamma_a \cdot 0.20 \left(\frac{f_g}{\gamma_a}\right)^{0.55}",
            r"E = \frac{2000 f_g}{\gamma_a}, \quad G = 0.4 E",
        ],
    },
    "mechanical/J-1005": {
        "group": "masonry-material",
        "slug": "j-1005-masonry-tension-shear-strength",
        "featured_case": "J-1005-V1",
        "guidance": (
            "Use bending_bed for walls that stand free or span from floor to floor, and bending_toothed "
            "for panels that span from pier to pier. Above M10 the strength of the joint does not grow "
            "any more. Take the shear strength on to mechanical/J-2203 for walls under horizontal force."
        ),
        "formulas_latex": [
            r"f_t = \gamma_a \frac{1.6}{\gamma_f} k_l f_{t,B}, \quad \text{the same for } f_{tm1}",
            r"f_v = \gamma_a \frac{1.6}{\gamma_f} f_{v,B}, \quad \text{the same for } f_{tm2}",
            r"k_l = \min(r_l,\, 1)",
            r"\gamma_a = A + 0.7 \;(A < 0.3\,\mathrm{m}^2), \quad \text{reinforced: } A + 0.8 \;(A < 0.2\,\mathrm{m}^2); \quad \times\, 0.8 \text{ (cement mortar below M5)}, \quad \times\, 1.1 \text{ (building stage)}",
        ],
    },
    "mechanical/J-1006": {
        "group": "masonry-material",
        "slug": "j-1006-masonry-stiffness-movement",
        "featured_case": "J-1006-V1",
        "guidance": (
            "Use the strength before the adjustment factors γ_a, as the code asks: the output "
            "table_strength of mechanical/J-1001 or J-1002. Give the length and a temperature change to "
            "see how far a wall moves between two joints. The friction coefficient serves the sliding "
            "check of retaining walls and bearings."
        ),
        "formulas_latex": [
            r"E = k f: \quad k = 1600 \text{ (fired, concrete brick; M2.5: 1390)},\; 1060 \text{ (autoclaved)},\; 1700, 1600, 1500 \text{ (block, M10, M7.5, M5)}",
            r"\text{stone: } E = 5650, 4000, 2250\,\mathrm{MPa} \text{ (M7.5, M5, M2.5)}, \quad \text{smooth faces three times as much}",
            r"G = 0.4 E",
            r"\Delta L_T = \alpha_T \Delta T L, \quad \Delta L_s = \varepsilon_s L",
        ],
    },
    "mechanical/J-1301": {
        "group": "masonry-buildings",
        "slug": "j-1301-masonry-static-scheme",
        "featured_case": "J-1301-V1",
        "guidance": (
            "Do this first for every masonry building: the scheme decides the effective height of the "
            "walls (mechanical/J-1403) and how wind reaches the ground. In the rigid scheme floors and "
            "roof hold the walls like fixed supports. In the elastic scheme each bay stands alone as a "
            "frame. Give the data of the cross walls to check that they are stiff enough to count."
        ),
        "formulas_latex": [
            r"\text{rigid: } s < s_1, \quad \text{semi-rigid: } s_1 \le s \le s_2, \quad \text{elastic: } s > s_2",
            r"s_1, s_2 = 32,\, 72\,\mathrm{m} \text{ (concrete)}; \; 20,\, 48\,\mathrm{m} \text{ (purlin)}; \; 16,\, 36\,\mathrm{m} \text{ (tiles)}",
            r"\text{cross walls: } h \ge 180\,\mathrm{mm}, \quad r_o \le 0.5, \quad L \ge H \;(\text{several storeys: } H/2)",
        ],
    },
    "mechanical/J-1303": {
        "group": "masonry-buildings",
        "slug": "j-1303-masonry-wall-wind-moment",
        "featured_case": "J-1303-V1",
        "guidance": (
            "The wall is taken as a continuous strip over the floors, so the same moment is used at the "
            "floor and at mid height. Give the four values for the exemption to see whether you can stop "
            "here: most buildings with floors up to 4 m can. Otherwise add the moment to those of the "
            "floor beams from mechanical/J-1304."
        ),
        "formulas_latex": [
            r"M = \frac{w H_i^2}{12}, \quad w = w_d B",
            r"\text{wind left out: } r_o \le \tfrac{2}{3}, \quad g_r \ge 0.8\,\mathrm{kN/m^2}, \quad H_i \le H_{i1}, \quad H \le H_1",
            r"H_{i1}, H_1 = 4.0,\, 28 \;(w_0 \le 0.4); \; 4.0,\, 24 \;(0.5); \; 4.0,\, 18 \;(0.6); \; 3.5,\, 18\,\mathrm{m} \;(0.7\,\mathrm{kN/m^2})",
            r"\text{block walls of } h \ge 190\,\mathrm{mm}: \; H_{i1}, H_1 = 2.8,\, 19.6\,\mathrm{m} \;(w_0 \le 0.7\,\mathrm{kN/m^2})",
        ],
    },
    "mechanical/J-1304": {
        "group": "masonry-buildings",
        "slug": "j-1304-masonry-wall-beam-moment",
        "featured_case": "J-1304-V1",
        "guidance": (
            "Gives the eccentricity for the wall check in mechanical/J-2001 or, with pilasters, J-2003. "
            "The load from above counts as central in its own wall, so it only turns the moment back "
            "where the wall gets thinner upwards. For beams of more than 9 m give span, load and the wall "
            "data too, and check the wall for both results."
        ),
        "formulas_latex": [
            r"M = N_l (y - 0.4 a_0) - N_u e_u, \quad y = \tfrac{h}{2} \text{ for a plain wall}",
            r"e = \frac{M}{N}, \quad N = N_l + N_u",
            r"M_c = \gamma M_F, \quad \gamma = 0.2 \sqrt{\frac{a}{h}}, \quad M_F = \frac{q l^2}{12}",
            r"M_{cl} = M_c \frac{i_l}{i_l + i_u}, \quad i_l = \frac{h^3}{H_l}, \quad i_u = \frac{h_u^3}{H_u}",
        ],
    },
    "mechanical/J-1305": {
        "group": "masonry-buildings",
        "slug": "j-1305-wall-with-pilasters-section",
        "featured_case": "J-1305-V1",
        "guidance": (
            "First step for every wall with pilasters. Take the equivalent thickness on to "
            "mechanical/J-1402 for the slenderness and the section to mechanical/J-2003 for the load. "
            "With windows give the width of the masonry between them, which is mostly the narrowest "
            "limit."
        ),
        "formulas_latex": [
            r"\text{several storeys: } b_f = b_w \text{ (openings)}, \text{ else } b + \tfrac{2}{3} H \le l_p",
            r"\text{single storey: } b_f = b + \tfrac{2}{3} H \le b_w,\, l_p; \quad \text{footing: } b_f = l_p",
            r"h_T = 3.5\, i, \quad i = \sqrt{\frac{I}{A}}",
        ],
    },
    "mechanical/J-1401": {
        "group": "masonry-buildings",
        "slug": "j-1401-masonry-slenderness-check",
        "featured_case": "J-1401-V1",
        "guidance": (
            "Every masonry wall and column needs this check, also partitions that carry nothing. Take the "
            "effective height from mechanical/J-1403. Openings lower the limit by at most 30 %. Check the "
            "wall a second time with stage construction, since fresh mortar allows a ratio of only 14."
        ),
        "formulas_latex": [
            r"\beta = \frac{H_0}{h} \le \beta_{lim} = \mu_1 \mu_2 \beta_p",
            r"\beta_p \text{ (wall, column)}: \; 22,\, 15 \;(M2.5); \; 24,\, 16 \;(M5); \; 26,\, 17 \;(\ge M7.5); \; 30,\, 21 \text{ (reinforced block)}; \; 14,\, 11 \text{ (fresh mortar)}",
            r"\text{rubble } 0.8\beta_p, \quad \text{faced } 1.2\beta_p \le 28, \quad \text{upper part of a column } 1.3\beta_p",
            r"\mu_1 = 1.2 + 0.3\, \frac{240 - h}{150} \text{ (self-bearing, 90 to 240 mm)}, \quad \times\, 1.3 \text{ (free top)}, \quad \text{else } 1.0",
            r"\mu_2 = 1 - 0.4 \frac{b_s}{s} \ge 0.7, \quad 1.0 \text{ for } r_h \le 0.2",
            r"s_f = \beta_{lim} h",
        ],
    },
    "mechanical/J-1402": {
        "group": "masonry-buildings",
        "slug": "j-1402-pilaster-wall-slenderness",
        "featured_case": "J-1402-V1",
        "guidance": (
            "Long walls of halls and shops need stiffeners. The whole wall is checked with the thickness "
            "of the T section or with the help of the tie columns, the panel between two stiffeners with "
            "the plain thickness. If only the panel fails, move the stiffeners closer or add a ring beam "
            "at mid height."
        ),
        "formulas_latex": [
            r"\text{whole wall: } \beta_w = \frac{H_{0w}}{h_T} \le \mu_{2w} \beta_p, \quad \text{tie columns: } \beta_w = \frac{H_{0w}}{h} \le \mu_{2w} \mu_c \beta_p",
            r"\mu_c = 1 + \gamma \frac{b_c}{l}, \quad \frac{b_c}{l} \le 0.25, \quad 0 \text{ below } 0.05",
            r"\gamma = 1.5 \text{ (brick)},\; 1.0 \text{ (block, rough stone, rubble)},\; 0 \text{ (fine stone)}",
            r"\text{panel: } \beta_n = \frac{H_{0n}}{h} \le \mu_{2n} \beta_p, \quad H_{0n} \text{ with } s = l",
            r"\beta_p = 22,\, 24,\, 26 \;(M2.5,\, M5,\, \ge M7.5); \quad \text{rubble } 0.8\beta_p; \quad \mu_2 = 1 - 0.4 \frac{b_s}{s} \ge 0.7",
        ],
    },
    "mechanical/J-1403": {
        "group": "masonry-buildings",
        "slug": "j-1403-masonry-effective-height",
        "featured_case": "J-1403-V1",
        "guidance": (
            "Find the scheme with mechanical/J-1301 first. Closely spaced cross walls hold a wall at its "
            "sides and make it shorter than its height. For columns run both directions, since the one "
            "across the frame often governs without braces. Take the result on to the slenderness check "
            "and the load check."
        ),
        "formulas_latex": [
            r"\text{elastic: } H_0 = 1.5H \;(\text{several bays } 1.25H); \; \text{semi-rigid: } 1.2H \;(1.1H); \; \text{columns across the frame: } 1.0H",
            r"\text{rigid: columns } 1.0H; \; \text{walls } 1.0H \;(s > 2H), \; 0.4s + 0.2H \;(H < s \le 2H), \; 0.6s \;(s \le H)",
            r"\text{free top: } H_0 = 2H; \quad \text{columns across the frame without braces: } \times\, 1.25",
            r"H_{0u} = 2.5H_u \text{ (elastic)},\; 2.0H_u \text{ (rigid, semi-rigid)},\; 1.25H_u \text{ (across the frame)}",
            r"H_{0c} = 1.0H_l, \quad \text{across the frame } 0.8H_l, \quad H_l = H - H_u",
            r"H_{0l} = \mu H_0, \quad \mu = 1.3 - 0.3 \frac{I_u}{I_l} \text{ for } \tfrac{1}{3} < \tfrac{H_u}{H} < \tfrac{1}{2}, \text{ else } 1.0",
        ],
    },
    "mechanical/J-2001": {
        "group": "masonry-strength-checks",
        "slug": "j-2001-masonry-compression",
        "featured_case": "J-2001-V1",
        "guidance": (
            "The main check of bearing walls and brick columns. For a wall take a strip of 1 m, or the "
            "pier between two windows. Check the top of the storey with the moment of the beam and the "
            "foot with the largest force. For a column give the effective height in both directions: with "
            "a small eccentricity the thinner side often governs."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi f A",
            r"\beta = \gamma_\beta \frac{H_0}{h}",
            r"\varphi = \frac{1}{1 + 12 \left[\frac{e}{h} + \sqrt{\frac{1}{12}\left(\frac{1}{\varphi_0} - 1\right)}\,\right]^2}, \quad \varphi_0 = \frac{1}{1 + \alpha \beta^2}, \quad \varphi_0 = 1 \text{ for } \beta \le 3",
            r"\alpha = 0.0015 \;(\ge M5),\; 0.002 \;(M2.5),\; 0.009 \text{ (fresh mortar)}",
            r"\gamma_\beta = 1.0 \text{ (fired brick, grouted block)},\; 1.1 \text{ (concrete brick, block)},\; 1.2 \text{ (autoclaved brick, fine stone)},\; 1.5 \text{ (rough stone)}",
            r"e \le 0.6 y = 0.3 h",
        ],
    },
    "mechanical/J-2003": {
        "group": "masonry-strength-checks",
        "slug": "j-2003-masonry-t-section-compression",
        "featured_case": "J-2003-V1",
        "guidance": (
            "Take the flange width from mechanical/J-1305 and the eccentricity from mechanical/J-1304. A "
            "beam on the pilaster loads that side, while suction or wind may move the force to the "
            "flange. The allowed eccentricity differs from side to side, since the centre lies closer to "
            "the flange."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi f A",
            r"\beta = \gamma_\beta \frac{H_0}{h_T}, \quad h_T = 3.5\, i",
            r"\varphi = \frac{1}{1 + 12 \left[\frac{e}{h_T} + \sqrt{\frac{1}{12}\left(\frac{1}{\varphi_0} - 1\right)}\,\right]^2}, \quad \varphi_0 = \frac{1}{1 + \alpha \beta^2}, \quad \varphi_0 = 1 \text{ for } \beta \le 3",
            r"e \le e_{max} = 0.6 y, \quad y = y_1 \text{ or } y_2",
        ],
    },
    "mechanical/J-2101": {
        "group": "masonry-strength-checks",
        "slug": "j-2101-masonry-local-compression",
        "featured_case": "J-2101-V1",
        "guidance": (
            "For posts, base plates and pads that press evenly on masonry. The masonry around the loaded "
            "area holds it together, so it carries up to 2.5 times the usual stress. Near the end of a "
            "wall little of this help is left. Hollow blocks and perforated bricks without filling get no "
            "help at all."
        ),
        "formulas_latex": [
            r"N_l \le N_u = \gamma f A_l",
            r"\gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_l} - 1}",
            r"\text{inside: } A_0 = (a + c + h) h,\; \gamma \le 2.5; \quad \text{wall middle: } (b + 2h) h,\; \gamma \le 2.0",
            r"\text{corner: } A_0 = (a + h) h + (b + h_1 - h) h_1,\; \gamma \le 1.5; \quad \text{wall end: } (a + h) h,\; \gamma \le 1.25",
            r"\text{grouted block: } \gamma \le 1.5; \quad \text{open block, open perforated brick: } \gamma = 1.0",
        ],
    },
    "mechanical/J-2102": {
        "group": "masonry-strength-checks",
        "slug": "j-2102-beam-end-on-masonry",
        "featured_case": "J-2102-V1",
        "guidance": (
            "Check this wherever a beam rests on brickwork. The beam turns at its end and presses only on "
            "the effective length near the inner face. The load from above mostly finds its way around "
            "the beam and then does not count. If the check fails, a concrete pad below the beam is the "
            "usual cure."
        ),
        "formulas_latex": [
            r"\psi N_0 + N_l \le \eta \gamma f A_l",
            r"a_0 = 10 \sqrt{\frac{h_c}{f}} \le a, \quad A_l = a_0 b",
            r"\psi = 1.5 - 0.5 \frac{A_0}{A_l}, \quad 0 \text{ for } \frac{A_0}{A_l} \ge 3",
            r"N_0 = \sigma_0 A_l, \quad A_0 = (b + 2h) h",
            r"\gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_l} - 1} \le 2.0",
            r"\eta = 0.7, \quad \text{lintels and wall beams } 1.0",
        ],
    },
    "mechanical/J-2103": {
        "group": "masonry-strength-checks",
        "slug": "j-2103-rigid-pad-on-masonry",
        "featured_case": "J-2103-V1",
        "guidance": (
            "The next step when the masonry below a beam fails in mechanical/J-2102. Beams of more than "
            "4.8 m span on brick usually get a pad anyway. The depth across the wall matters most, since "
            "it brings the load closer to the middle. The effective length on the pad is shorter than on "
            "brick; use it for the moment of the wall in mechanical/J-1304."
        ),
        "formulas_latex": [
            r"N_0 + N_l \le \varphi \gamma_1 f A_b, \quad N_0 = \sigma_0 A_b, \quad A_b = a_b b_b",
            r"\varphi = \frac{1}{1 + 12 \left(\frac{e}{a_b}\right)^2}",
            r"e = \frac{N_l \left(\frac{a_b}{2} - 0.4 a_0\right)}{N_0 + N_l}",
            r"a_0 = \delta_1 \sqrt{\frac{h_c}{f}} \le a",
            r"\delta_1 = 5.4,\, 5.7,\, 6.0,\, 6.9,\, 7.8 \text{ for } \frac{\sigma_0}{f} = 0,\, 0.2,\, 0.4,\, 0.6,\, 0.8",
            r"\gamma_1 = 0.8 \gamma \ge 1, \quad \gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_b} - 1} \le 2.0",
            r"A_0 = (b_b + 2h) h \text{ (wall)}, \quad b_p h_p \text{ (pilaster)}",
        ],
    },
    "mechanical/J-2104": {
        "group": "masonry-strength-checks",
        "slug": "j-2104-bearing-beam-on-masonry",
        "featured_case": "J-2104-V1",
        "guidance": (
            "Floor beams often rest on the ring beam of the storey, which then spreads the load over a "
            "triangle of pressure. The equivalent height grows with the height of the ring beam, so 240 "
            "mm instead of 180 mm gives a third more capacity. Give its length only if it is a separate "
            "beam; a closed ring beam is always long enough."
        ),
        "formulas_latex": [
            r"N_0 + N_l \le 2.4\, \delta_2 f b_b h_0",
            r"N_0 = \frac{\pi b_b h_0 \sigma_0}{2}",
            r"h_0 = 2 \sqrt[3]{\frac{E_c I_c}{E h}}, \quad I_c = \frac{b_b h_b^3}{12}",
            r"L_0 = \pi h_0, \quad \delta_2 = 0.8 \text{ (uneven)},\; 1.0 \text{ (even)}",
        ],
    },
    "mechanical/J-2202": {
        "group": "masonry-strength-checks",
        "slug": "j-2202-masonry-bending-shear",
        "featured_case": "J-2202-V1",
        "guidance": (
            "For small retaining walls, tank walls, parapets and panels under wind, where no load presses "
            "the joints together. The moment that a wall carries grows with the square of its thickness: "
            "240 mm of M7.5 brickwork carries about 1.3 kN·m per metre along the bed joints. Choose the "
            "strength by the direction in which the wall spans."
        ),
        "formulas_latex": [
            r"M \le M_u = f_{tm} W, \quad W = \frac{b h^2}{6}",
            r"V \le V_u = f_v b z, \quad z = \frac{2h}{3}",
        ],
    },
    "mechanical/J-2203": {
        "group": "masonry-strength-checks",
        "slug": "j-2203-masonry-shear-compression",
        "featured_case": "J-2203-V1",
        "guidance": (
            "For walls that take the thrust of arches or roofs, or wind in their own plane. The "
            "compression from above closes the joints and helps, but less and less as it grows. Use the "
            "permanent load alone, since the variable load may be absent. Leave load_factor at its "
            "default unless you follow one combination strictly."
        ),
        "formulas_latex": [
            r"V \le V_u = \tau_u A, \quad \tau_u = f_v + \alpha \mu \sigma_0",
            r"\gamma_G = 1.2: \; \mu = 0.26 - 0.082 \frac{\sigma_0}{f}, \quad \alpha = 0.60 \text{ (brick)},\; 0.64 \text{ (block)}",
            r"\gamma_G = 1.35: \; \mu = 0.23 - 0.065 \frac{\sigma_0}{f}, \quad \alpha = 0.64 \text{ (brick)},\; 0.66 \text{ (block)}",
            r"\sigma_0 \le 0.8 f",
        ],
    },
}
