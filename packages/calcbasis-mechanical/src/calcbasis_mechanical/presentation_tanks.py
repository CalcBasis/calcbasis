"""Catalog presentation of the storage tank calculations (IDs T-1xxx to T-9xxx).

Kept apart from presentation.py, which merges it in, so that the storage tank batches do not collide
with edits to the other domains.
"""

TANK_GROUPS = {
    "tank-geometry": {
        "name": "Tank capacity, volume and mass",
        "name_zh": "储罐容积与重量",
        "description": (
            "Diameter and height for a capacity, working volume, volume of roofs and bottoms, mass of steel "
            "and liquid, and pressure on the ground."
        ),
    },
    "tank-shells": {
        "name": "Tank shells",
        "name_zh": "罐壁",
        "description": (
            "Allowable stresses also for hot tanks, course thickness by the 1-foot method, for small tanks "
            "and with gas pressure, smallest plates, highest liquid level, stress in the water test, and "
            "movement of the loaded wall."
        ),
    },
    "tank-bottoms": {
        "name": "Tank bottoms",
        "name_zh": "罐底",
        "description": ("Bottom plates, their slope and the width of the annular plate under the shell."),
    },
    "tank-roofs": {
        "name": "Tank roofs",
        "name_zh": "罐顶",
        "description": (
            "Plate thickness of self-supporting cone, dome and umbrella roofs, the compression ring at the "
            "edge, frangible joints, and the internal pressure that roof and weight allow."
        ),
    },
    "tank-wind": {
        "name": "Wind and anchorage of tanks",
        "name_zh": "储罐抗风与锚固",
        "description": (
            "Top and intermediate wind girders and their section modulus, buckling of the empty shell, "
            "overturning and sliding of tanks without anchors, and the anchor bolts for pressure, wind and "
            "earthquake."
        ),
    },
    "tank-vacuum": {
        "name": "Tanks under vacuum and flood",
        "name_zh": "储罐真空与外压",
        "description": (
            "Design external pressure, buckling of shell and roof under partial vacuum, and the bottom under "
            "vacuum or flood water, by Appendix V of API 650."
        ),
    },
    "tank-seismic": {
        "name": "Tanks in earthquakes",
        "name_zh": "储罐抗震",
        "description": (
            "Design accelerations, sloshing period, moving and sloshing liquid, base shear and overturning "
            "moment, hoop stress, uplift, shell buckling, anchors, wave height, sliding and pipe movements by "
            "Appendix E of API 650."
        ),
    },
}

TANKS = {
    "mechanical/T-1001": {
        "group": "tank-geometry",
        "slug": "t-1001-tank-capacity",
        "featured_case": "T-1001-V1",
        "guidance": (
            "Use this at the start of a tank project: from the volume you need to a diameter and a height, "
            "and from the shell to the volume you can really use. Wide, low tanks are easier on the soil; "
            "tall, slim tanks need less land. Keep height free at the top for overfill protection and at the "
            "bottom for the pump suction."
        ),
        "formulas_latex": [
            r"C_{max} = A H, \quad A = \frac{\pi D^2}{4}",
            r"C_{net} = A (h_n - h_{min}), \quad h_n = H - h_o",
            r"D = \sqrt{\frac{4 C}{\pi H}} \text{ for a given } H, \quad D = \left( \frac{4 C}{\pi x} \right)^{1/3} \text{ for a given } x = \frac{H}{D}",
            r"m = G \rho_w A H, \quad \rho_w = 1000 \text{ kg/m}^3",
        ],
    },
    "mechanical/T-1004": {
        "group": "tank-geometry",
        "slug": "t-1004-roof-bottom-volume",
        "featured_case": "T-1004-V1",
        "guidance": (
            "Use this for the vapour space under a roof, for the liquid in a sloped or domed bottom, and for "
            "the plate area to buy or paint. The equivalent height is the height of shell that holds the same "
            "volume; add it to the shell height for venting and gas volumes."
        ),
        "formulas_latex": [
            r"A = \frac{\pi D^2}{4}, \quad h_e = \frac{V}{A}",
            r"\text{cone: } V = \frac{A h}{3}, \quad A_s = \frac{A}{\cos \theta}, \quad \tan \theta = \frac{2 h}{D}, \quad z_c = \frac{h}{4}",
            r"\text{dome: } V = \frac{\pi h^2 (3 R - h)}{3}, \quad A_s = 2 \pi R h, \quad R = \frac{D^2 / 4 + h^2}{2 h}, \quad \tan \frac{\theta}{2} = \frac{2 h}{D}",
            r"\text{dome: } z_c = \frac{3 (2 R - h)^2}{4 (3 R - h)} - (R - h)",
            r"\text{single slope: } V = \frac{A h}{2}, \quad A_s = \frac{A}{\cos \theta}, \quad \tan \theta = \frac{h}{D}, \quad z_c = \frac{5 h}{16}",
        ],
    },
    "mechanical/T-1006": {
        "group": "tank-geometry",
        "slug": "t-1006-tank-mass",
        "featured_case": "T-1006-V1",
        "guidance": (
            "Use this for the steel to buy, for the load on the foundation and as input to the wind check in "
            "mechanical/T-5101. For a light product the water test loads the ground most, so tell the soil "
            "engineer the test mass. Add nozzles, stairs and wind girders with the share for attachments."
        ),
        "formulas_latex": [
            r"m_s = \pi D \rho \sum W_i t_i, \quad z_s = \frac{\sum W_i t_i z_i}{\sum W_i t_i}",
            r"m_b = \rho t_b \frac{\pi (D + 2 a)^2}{4}",
            r"m_r = \frac{\rho t_r A}{\cos \theta}, \quad m_c = g_s A, \quad A = \frac{\pi D^2}{4}",
            r"m = (1 + f_a) (m_s + m_b + m_r + m_c)",
            r"m_L = G \rho_w A H, \quad m_1 = m + m_L, \quad m_2 = m + \rho_w A H, \quad \rho_w = 1000 \text{ kg/m}^3",
            r"q_0 = \frac{m g}{A}, \quad q_1 = \frac{\max(m_1, m_2) \, g}{A}",
        ],
    },
    "mechanical/T-1101": {
        "group": "tank-shells",
        "slug": "t-1101-allowable-shell-stress",
        "featured_case": "T-1101-V1",
        "guidance": (
            "Use this first when you design a tank shell: it turns the strength of the plate into the two "
            "stresses that mechanical/T-2001 needs. The test may use more stress than the product because it "
            "lasts only days and the liquid is water. High-strength plate brings less than you expect, "
            "because the tensile strength limits it."
        ),
        "formulas_latex": [
            r"S_d = \min(S_{dy}, S_{du}), \quad S_{dy} = \frac{2}{3} F_y, \quad S_{du} = \frac{2}{5} F_u",
            r"S_t = \min(S_{ty}, S_{tu}), \quad S_{ty} = \frac{3}{4} F_y, \quad S_{tu} = \frac{3}{7} F_u",
            r"G_t = \frac{S_d}{S_t}, \quad \eta = \frac{\sigma}{S_d}",
        ],
    },
    "mechanical/T-2001": {
        "group": "tank-shells",
        "slug": "t-2001-one-foot-method",
        "featured_case": "T-2001-V1",
        "guidance": (
            "Use this for each course of an oil, water or chemical tank up to 61 m in diameter. Go from the "
            "bottom up: course_bottom is the height of the lower edge of the course. For light products the "
            "water test often decides, near the top the smallest thickness does. Then check the shell against "
            "wind with mechanical/T-5002."
        ),
        "formulas_latex": [
            r"H = H_L - z",
            r"t_d = \frac{4.9 D (H - 0.3) G}{E S_d} + CA, \quad D, H \text{ in m}, \; S \text{ in MPa}, \; t \text{ in mm}",
            r"t_t = \frac{4.9 D (H_t - z - 0.3)}{E S_t}",
            r"t_{req} = \max(t_d, t_t, t_{min})",
            r"t_{min} = \begin{cases} 5 \text{ mm} & D < 15 \text{ m} \\ 6 \text{ mm} & D < 36 \text{ m, bottom course above } 3.2 \text{ m} \\ 8 \text{ mm} & D \le 60 \text{ m} \\ 10 \text{ mm} & D > 60 \text{ m} \end{cases}",
            r"\sigma_d = \frac{4.9 D (H - 0.3) G}{E (t_n - CA)}, \quad \sigma_t = \frac{4.9 D (H_t - z - 0.3)}{E t_n}, \quad \eta = \frac{t_{req}}{t_n}",
        ],
    },
    "mechanical/T-2003": {
        "group": "tank-shells",
        "slug": "t-2003-minimum-plate-thickness",
        "featured_case": "T-2003-V1",
        "guidance": (
            "Use this for small tanks, where the smallest plate and not the strength decides, and for a quick "
            "look at a drawing. Corrosion allowance comes on top for the bottom and the roof. For the shell, "
            "compare the smallest thickness with the result of mechanical/T-2001 and take the larger one."
        ),
        "formulas_latex": [
            r"t_{smin} = \begin{cases} 5 \text{ mm} & D < 15 \text{ m} \\ 6 \text{ mm} & D < 36 \text{ m} \\ 8 \text{ mm} & D \le 60 \text{ m} \\ 10 \text{ mm} & D > 60 \text{ m} \end{cases}",
            r"t_{1min} = t_{smin}, \quad \text{but } 6 \text{ mm for } 3.2 \text{ m} < D < 15 \text{ m}",
            r"t_{bmin} = 6 \text{ mm} + CA_b, \quad t_{rmin} = 5 \text{ mm} + CA_r",
            r"\eta = \max \left( \frac{t_{1min}}{t_1}, \frac{t_{smin}}{t_s}, \frac{t_{bmin}}{t_b}, \frac{t_{rmin}}{t_r} \right)",
        ],
    },
    "mechanical/T-2004": {
        "group": "tank-shells",
        "slug": "t-2004-small-tank-shell",
        "featured_case": "T-2004-V1",
        "guidance": (
            "Use this for small tanks where the purchaser accepts Appendix A. One low stress serves for every "
            "steel, so there is no need to prove the toughness of the plates. For larger tanks the basic "
            "method with the real allowable stress saves steel. Run it once for each course."
        ),
        "formulas_latex": [
            r"t = \frac{4.9 D (H - 0.3) G}{E \cdot 145 \text{ MPa}} + CA, \quad D, H \text{ in m}, \; t \text{ in mm}, \; G \ge 1",
            r"H = H_L - z, \quad E = 0.85 \text{ with spot radiography}, \; 0.70 \text{ without}",
            r"t_{req} = \max(t, t_{min}) \le 13 \text{ mm}",
            r"t_{min} = \begin{cases} 5 \text{ mm} & D < 15 \text{ m} \\ 6 \text{ mm} & D < 36 \text{ m} \\ 8 \text{ mm} & D \le 60 \text{ m} \\ 10 \text{ mm} & D > 60 \text{ m} \end{cases} \quad 6 \text{ mm in the bottom course above } 3.2 \text{ m}",
            r"H_{13} = z + 0.3 + \frac{(13 - CA) \, E \cdot 145}{4.9 D G}, \quad \eta = \frac{t_{req}}{t_n}",
        ],
    },
    "mechanical/T-2006": {
        "group": "tank-shells",
        "slug": "t-2006-shell-with-pressure",
        "featured_case": "T-2006-V1",
        "guidance": (
            "Use this for tanks with a gas blanket so strong that the shell has to be anchored. The gas "
            "presses on every part of the wall, so even the upper courses get a full share. At a few kPa the "
            "effect is small, at 18 kPa it is like almost two metres of water more."
        ),
        "formulas_latex": [
            r"\Delta H = \frac{P}{9.8 \, G}, \quad P \text{ in kPa}, \; \Delta H \text{ in m}, \quad H = H_L - z",
            r"t_d = \frac{4.9 D (H + \Delta H - 0.3) G}{S_d E} + CA",
            r"t_t = \frac{4.9 D (H + P / 9.8 - 0.3)}{S_t E}",
            r"t_{req} = \max(t_d, t_t, t_{min}), \quad t_0 = t_{req} \text{ with } P = 0",
            r"\sigma_t = \frac{4.9 D (H + 1.25 P / 9.8 - 0.3)}{t_n E}, \quad \eta = \frac{t_{req}}{t_n}",
        ],
    },
    "mechanical/T-2007": {
        "group": "tank-shells",
        "slug": "t-2007-hot-tank-stress",
        "featured_case": "T-2007-V1",
        "guidance": (
            "Use this for asphalt, sulphur, heavy fuel oil and other heated products. Steel gets weaker as it "
            "gets hotter, so the bottom courses need more plate than in a cold tank. Take the metal "
            "temperature, not the average of the product, and look at the bottom joint too if the tank is "
            "often heated and cooled."
        ),
        "formulas_latex": [
            r"S_y = \tfrac{2}{3} k F_y, \quad F_{yT} = k F_y, \quad S_A = 145 \text{ MPa} \cdot k",
            r"S_T = \begin{cases} S_d, \; k = 1 & T \le 93 \, ^\circ\text{C} \\ \min(S_y, S_d) & T > 93 \, ^\circ\text{C} \end{cases}",
            r"t_d = \frac{4.9 D (H - 0.3) G}{S_T E} + CA, \quad D, H \text{ in m}, \; t \text{ in mm}, \; S \text{ in MPa}",
            r"t_t = \frac{4.9 D (H - 0.3)}{S_t E}",
            r"t_{req} = \max(t_d, t_t, t_{min}), \quad t_c = t_{req} \text{ with } S_d \text{ for } S_T",
        ],
    },
    "mechanical/T-2009": {
        "group": "tank-shells",
        "slug": "t-2009-hydrotest-shell",
        "featured_case": "T-2009-V1",
        "guidance": (
            "Use this before a tank is filled with water for its test, and before an old tank is tested "
            "again. Water is heavier than most oils, so the test often loads the shell more than the product "
            "ever will. Enter the real plate thickness if the shell has corroded. Check settlement of the "
            "ground as well."
        ),
        "formulas_latex": [
            r"\sigma_i = \frac{4.9 D (H_t - z_i - 0.3)}{t_i}, \quad D, H_t, z_i \text{ in m}, \; t_i \text{ in mm}, \; \sigma_i \text{ in MPa}",
            r"\eta = \max_i \frac{\sigma_i}{E S_{ti}}, \quad S_{ti} = S_t \text{ where the course has no value of its own}",
            r"H_S = \min_i \left( z_i + 0.3 + \frac{E S_{ti} t_i}{4.9 D} \right), \quad H_{max} = \min \left( H_S, \sum W_i \right)",
            r"m_w = \rho_w \frac{\pi D^2}{4} H_t, \quad p_b = \rho_w g H_t, \quad \rho_w = 1000 \text{ kg/m}^3",
        ],
    },
    "mechanical/T-2010": {
        "group": "tank-shells",
        "slug": "t-2010-maximum-liquid-level",
        "featured_case": "T-2010-V1",
        "guidance": (
            "Use this for a tank that exists or has a given shell: how high may it be filled, and what "
            "happens when a heavier product goes in. One course decides, and it is often not the lowest one. "
            "Enter measured thicknesses for an old tank, and set the overfill alarm well below the result."
        ),
        "formulas_latex": [
            r"H_i = z_i + 0.3 + \frac{(t_i - CA) E S_i}{4.9 D G}, \quad D, H \text{ in m}, \; S \text{ in MPa}, \; t \text{ in mm}",
            r"H_s = \min H_i, \quad H_{max} = \min(H_s, H_0), \quad S_i = S_d \text{ unless given}",
            r"H_t = \min \left( z_i + 0.3 + \frac{t_i E S_t}{4.9 D}, H_0 \right)",
            r"C = \frac{\pi D^2 H_{max}}{4}, \quad \eta = \frac{H_w}{H_{max}}",
        ],
    },
    "mechanical/T-2107": {
        "group": "tank-shells",
        "slug": "t-2107-shell-stress-growth",
        "featured_case": "T-2107-V1",
        "guidance": (
            "Use this for the stress at one height of the shell and for how far the wall moves outward when "
            "the tank fills. The movement matters for pipes and nozzles near the bottom, which have to follow "
            "it. Close to the bottom plate the wall is held back, so inside the edge zone the real movement "
            "is smaller and the wall bends."
        ),
        "formulas_latex": [
            r"p = G \rho_w g (H - z) + p_0, \quad \rho_w = 1000 \text{ kg/m}^3, \quad g = 9.80665 \text{ m/s}^2",
            r"N_h = p r, \quad \sigma_h = \frac{N_h}{t}, \quad r = \frac{D}{2}",
            r"\sigma_a = \frac{p_0 r}{2 t} - \frac{N_a}{t}",
            r"w = \frac{r (\sigma_h - \nu \sigma_a)}{E}, \quad \psi = \frac{G \rho_w g r^2}{E t}",
            r"\sigma_v = \sqrt{\sigma_h^2 - \sigma_h \sigma_a + \sigma_a^2}",
            r"l_e = \frac{\sqrt{r t}}{[3 (1 - \nu^2)]^{1/4}}, \quad z_e = 3 l_e",
        ],
    },
    "mechanical/T-3001": {
        "group": "tank-bottoms",
        "slug": "t-3001-bottom-annular-plate",
        "featured_case": "T-3001-V1",
        "guidance": (
            "Use this to lay out the bottom of a tank: plate thickness, size of the bottom and width of the "
            "thicker ring under the shell. High shells with thick lower courses need the ring because the "
            "shell edge bends the plate. Read the ring thickness for your shell and test stress from Table "
            "5-1 of the standard and enter it here."
        ),
        "formulas_latex": [
            r"t_{min} = 6 \text{ mm} + CA",
            r"D_b = D + t_s + 2 a, \quad h = \frac{s D}{2}",
            r"L_f = \frac{215 \, t_b}{\sqrt{H G}}, \quad t_b \text{ in mm}, \; H \text{ in m}",
            r"L_i = \max(600 \text{ mm}, L_f), \quad L = L_i + t_s + a",
        ],
    },
    "mechanical/T-4001": {
        "group": "tank-roofs",
        "slug": "t-4001-cone-roof",
        "featured_case": "T-4001-V1",
        "guidance": (
            "Use this for small tanks whose cone roof stands on the shell alone, without rafters or columns. "
            "A steeper cone needs thinner plate. When the plate comes out above 13 mm, use rafters or a dome. "
            "The area at the joint of roof and shell takes the outward push of the cone."
        ),
        "formulas_latex": [
            r"t_T = \frac{D}{4.8 \sin \theta} \sqrt{\frac{T}{2.2}} + CA, \quad t_U = \frac{D}{5.5 \sin \theta} \sqrt{\frac{U}{2.2}} + CA",
            r"t_{req} = \max(t_T, t_U, 5 \text{ mm}), \quad t_{req} - CA \le 13 \text{ mm}",
            r"T = \max(D_L + X + 0.4 P_e, \; D_L + P_e + 0.4 X), \quad X = \max(L_r, S_b)",
            r"U = \max(D_L + S_u + 0.4 P_e, \; D_L + P_e + 0.4 S_u), \quad S_u = 1.5 S_b, \text{ or } S_b \text{ for } \theta \le 10^\circ",
            r"D_L = D_a + D_p, \quad D_p = \frac{\rho g t}{\cos \theta}, \quad t = t_n \text{ or } t_{req}",
            r"A_{req} = \frac{\max(T, U) \, D^2}{8 F_a \tan \theta}",
            r"h = \frac{D \tan \theta}{2}, \quad A_r = \frac{\pi D^2}{4 \cos \theta}, \quad \eta = \frac{t_{req}}{t_n}",
        ],
    },
    "mechanical/T-4002": {
        "group": "tank-roofs",
        "slug": "t-4002-dome-roof",
        "featured_case": "T-4002-V1",
        "guidance": (
            "Use this for dome and umbrella roofs that stand on the shell without rafters. The radius has to "
            "lie between 0.8 and 1.2 times the diameter; a smaller radius gives a higher, stiffer dome with "
            "thinner plate. Snow that lies on one side only can decide."
        ),
        "formulas_latex": [
            r"t_T = \frac{r_r}{2.4} \sqrt{\frac{T}{2.2}} + CA, \quad t_U = \frac{r_r}{2.7} \sqrt{\frac{U}{2.2}} + CA",
            r"t_{req} = \max(t_T, t_U, 5 \text{ mm}), \quad t_{req} - CA \le 13 \text{ mm}",
            r"T = \max(D_L + X + 0.4 P_e, \; D_L + P_e + 0.4 X), \quad X = \max(L_r, S_b)",
            r"U = \max(D_L + S_u + 0.4 P_e, \; D_L + P_e + 0.4 S_u), \quad S_u = 1.5 S_b",
            r"D_L = D_a + D_p, \quad D_p = \frac{4 \rho g t A_r}{\pi D^2}, \quad t = t_n \text{ or } t_{req}",
            r"A_{req} = \frac{\max(T, U) \, D^2}{8 F_a \tan \theta}, \quad \sin \theta = \frac{D}{2 r_r}",
            r"h = r_r (1 - \cos \theta), \quad A_r = 2 \pi r_r h, \quad \eta = \frac{t_{req}}{t_n}",
        ],
    },
    "mechanical/T-4003": {
        "group": "tank-roofs",
        "slug": "t-4003-compression-ring",
        "featured_case": "T-4003-V1",
        "guidance": (
            "Use this to size the top angle of a tank with gas pressure or with a roof that stands on the "
            "shell alone. The edge of the roof pushes or pulls the top of the shell round its whole ring, and "
            "only a narrow strip of plate helps the angle. A steeper roof needs a much smaller ring."
        ),
        "formulas_latex": [
            r"R_c = \frac{D}{2}, \quad R_2 = \frac{R_c}{\sin \theta}",
            r"w_c = 0.6 \sqrt{R_c (t_c - CA)}, \quad w_h = \min \left( 0.3 \sqrt{R_2 (t_h - CA)}, \; 300 \text{ mm} \right)",
            r"A_c = \begin{cases} w_c (t_c - CA) & \text{lapped} \\ (w_c - L_v)(t_c - CA) & \text{on top of the shell} \end{cases}, \quad A_h = w_h (t_h - CA)",
            r"A_a = t_a (L_e + L_v - t_a), \text{ flat bar } t_a L_e, \quad A = A_c + A_h + A_a",
            r"A_P = \frac{200 D^2 \left( P_i - 1.27 D_{LR} / D^2 \right)}{F_y \tan \theta}, \quad D \text{ in m}, \; P_i \text{ in kPa}, \; D_{LR} \text{ in kN}, \; F_y \text{ in MPa}",
            r"A_{req} = \max(A_P, A_L), \quad \eta = \frac{A_{req}}{A}, \quad L_{max} = \frac{250 \, t_a}{\sqrt{F_y}}",
            r"L_{min} \times t_{min} = \begin{cases} 50 \times 5 \text{ mm} & D \le 11 \text{ m} \\ 50 \times 6 \text{ mm} & D \le 18 \text{ m} \\ 75 \times 10 \text{ mm} & D > 18 \text{ m} \end{cases}",
        ],
    },
    "mechanical/T-4005": {
        "group": "tank-roofs",
        "slug": "t-4005-frangible-roof",
        "featured_case": "T-4005-V1",
        "guidance": (
            "Use this when a tank relies on its roof seam for emergency venting in a fire. The seam at the "
            "top has to tear before the bottom does, so here a small joint is good and a strong one is "
            "dangerous. Large tanks pass easily; tanks below 15 m need extra proof because they are light."
        ),
        "formulas_latex": [
            r"A_{max} = \frac{D_{LS}}{2 \pi F_y \tan \theta}, \quad \tan \theta = s, \quad \eta = \frac{A}{A_{max}}, \quad A < A_{max}",
            r"\text{all rules: loose roof plates}, \quad z_w \le 5 \text{ mm on top only}, \quad A < A_{max}",
            r"\text{rule a, no anchors: } D \ge 15 \text{ m}, \quad s \le 2/12",
            r"\text{rule b, no anchors: } 9 \text{ m} \le D < 15 \text{ m}, \quad H_s \ge 9 \text{ m}, \quad s \le 0.75/12, \quad \text{bottom and details}",
            r"\text{rule c, no anchors: } D < 15 \text{ m}, \quad s \le 2/12, \quad \text{elastic analysis, bottom and details}",
            r"\text{rule d, with anchors: } s \le 2/12, \quad \text{anchors for } 3 P_f",
            r"P_L = \frac{4 D_{LS}}{\pi D^2}",
        ],
    },
    "mechanical/T-4006": {
        "group": "tank-roofs",
        "slug": "t-4006-roof-joint-pressure",
        "featured_case": "T-4006-V1",
        "guidance": (
            "Use this to set the relief valve of a tank with a gas blanket. Two things limit the pressure: "
            "the ring at the edge of the roof and the weight that keeps the shell on the ground. In wide "
            "tanks both are low, often below 1 kPa, so more pressure means anchors and a stronger edge."
        ),
        "formulas_latex": [
            r"P = \frac{A F_y \tan \theta}{200 D^2} + \frac{1.27 D_{LR}}{D^2}, \quad A \text{ in mm}^2, \; F_y \text{ in MPa}, \; D \text{ in m}, \; D_{LR} \text{ in kN}, \; P \text{ in kPa}",
            r"P_{max} = \frac{0.849 D_{LS}}{D^2} + \frac{1.27 D_{LR}}{D^2} - \frac{1.53 M_w}{D^3} \quad \text{without anchors}",
            r"P_f = 1.6 P - \frac{0.746 D_{LR}}{D^2}",
            r"P_{all} = \min(P, \; P_{max}, \; 0.8 P_f \text{ if frangible}, \; 18 \text{ kPa}), \quad \eta = \frac{P_i}{P_{all}}",
            r"P_t = P_{all}, \text{ with anchors } 1.25 P_{all}",
        ],
    },
    "mechanical/T-4007": {
        "group": "tank-roofs",
        "slug": "t-4007-pressure-uplift",
        "featured_case": "T-4007-V2",
        "guidance": (
            "Use this first when a tank gets internal pressure. It tells which rules apply and whether the "
            "tank stays down by its own weight. A pressure that sounds tiny lifts a wide tank: 1 kPa on 20 m "
            "of diameter is more than 30 tonnes. If anchors are needed, make the ringwall at least as heavy "
            "as shown."
        ),
        "formulas_latex": [
            r"U = P \frac{\pi D^2}{4}, \quad W = W_s + W_r + W_f, \quad \eta = \frac{U}{W}",
            r"k = \begin{cases} 1 & U \le W_r \\ 2 & U \le W \\ 3 & U > W \end{cases}, \quad P_r = \frac{4 W_r}{\pi D^2}, \quad P_W = \frac{4 W}{\pi D^2}",
            r"U_1 = 1.5 U + U_w - (W - W_{CA})",
            r"U_2 = 1.25 \cdot 1.25 \, U - W",
            r"U_3 = 1.5 P_f \frac{\pi D^2}{4} - W - W_L",
            r"W_C = \max(U_1, U_2, U_3, 0), \quad V_C = \frac{W_C}{23.5 \text{ kN/m}^3}",
        ],
    },
    "mechanical/T-5001": {
        "group": "tank-wind",
        "slug": "t-5001-top-wind-girder",
        "featured_case": "T-5001-V1",
        "guidance": (
            "Use this for open tanks and tanks with an external floating roof. Without a roof the upper edge "
            "of the shell would go oval in the wind, so a ring has to hold it round. The need grows with the "
            "square of the diameter. A walkway on top of the ring may count if it is built for it."
        ),
        "formulas_latex": [
            r"Z = \frac{D^2 H_2}{17} \left( \frac{V}{190} \right)^2, \quad D, H_2 \text{ in m}, \; V \text{ in km/h}, \; Z \text{ in cm}^3",
            r"Z_{61} = Z \text{ with } D = \min(D, 61 \text{ m})",
            r"k_V = \left( \frac{V}{190} \right)^2, \quad b = 16 t, \quad \eta = \frac{Z}{Z_g}",
        ],
    },
    "mechanical/T-5002": {
        "group": "tank-wind",
        "slug": "t-5002-intermediate-wind-girder",
        "featured_case": "T-5002-V1",
        "guidance": (
            "Use this after the shell courses are known, to see whether an empty tank can buckle in the wind. "
            "The thin upper courses are the weak part, so the ring sits far above the middle of the shell. If "
            "the shell is only a little too high, a thicker top course can be cheaper than a ring."
        ),
        "formulas_latex": [
            r"H_1 = 9.47 \, t \sqrt{\left( \frac{t}{D} \right)^3} \left( \frac{190}{V} \right)^2, \quad t \text{ in mm}, \; D \text{ in m}, \; V \text{ in km/h}",
            r"H_1 \to H_1 \frac{1.72}{p} \text{ for } p > 1.72 \text{ kPa}",
            r"W_{tr} = W_i \sqrt{\left( \frac{t}{t_i} \right)^5}, \quad H_{tr} = \sum W_{tr}",
            r"n = \text{smallest whole number with } \frac{H_{tr}}{n + 1} \le H_1, \quad \eta = \frac{H_{tr}}{H_1}",
            r"z_g = \text{place of } \frac{H_{tr}}{n + 1} \text{ on the real shell}, \quad h_g = H_s - z_g",
            r"Z = \frac{D^2 H_1}{17} \left( \frac{V}{190} \right)^2, \quad Z_r = Z \, \frac{\min(H_1, z_g)}{H_1}, \quad b = 13.4 \sqrt{D t_g}",
        ],
    },
    "mechanical/T-5004": {
        "group": "tank-wind",
        "slug": "t-5004-ring-section",
        "featured_case": "T-5004-V1",
        "guidance": (
            "Use this to choose the angle or plate for a wind girder, once the needed section modulus is "
            "known. The strip of shell next to the ring does much of the work, so the same angle is better on "
            "a thicker shell. Lay the longer leg flat; a formed plate wins where angles get too small."
        ),
        "formulas_latex": [
            r"h_s = \begin{cases} 16 t - h & \text{top angle} \\ 16 t + 25 \text{ mm} + t_r & \text{curb angle} \\ 32 t + t_r & \text{one angle, formed plate} \\ 32 t + h & \text{two angles} \end{cases}",
            r"A = \sum A_i, \quad x_c = \frac{\sum A_i x_i}{A}",
            r"I = \sum \left[ \frac{h_i b_i^3}{12} + A_i (x_i - x_c)^2 \right]",
            r"Z = \frac{I}{\max(x_c, x_o - x_c)}",
            r"x_o = \begin{cases} t + b & \text{one angle, curb angle, formed plate} \\ t + 2 b & \text{two angles} \\ \max(t, t_r) + b - t_r & \text{top angle} \end{cases}",
            r"\eta = \frac{Z_{req}}{Z}",
        ],
    },
    "mechanical/T-5101": {
        "group": "tank-wind",
        "slug": "t-5101-wind-overturning",
        "featured_case": "T-5101-V1",
        "guidance": (
            "Use this to decide whether a tank needs anchor bolts against wind. Small, tall tanks tip first; "
            "large, flat ones hardly ever do. Internal pressure helps to lift the shell, so tanks with a gas "
            "blanket need care. A thicker plate under the shell lets more liquid hold the edge down."
        ),
        "formulas_latex": [
            r"F_s = 0.86 \left( \frac{V}{190} \right)^2 D H_s, \quad F_u = 1.44 \left( \frac{V}{190} \right)^2 \frac{\pi D^2}{4}, \quad \text{m, km/h, kN}",
            r"M_w = \frac{F_s H_s}{2} + \frac{F_u D}{2}, \quad M_{Pi} = \frac{P_i \pi D^3}{8}",
            r"M_{DL} = \frac{W_s D}{2}, \quad M_{DLR} = \frac{W_r D}{2}, \quad M_F = \frac{w_L \pi D^2}{2}",
            r"w_L = \min \left( 59 \, t_b \sqrt{F_{by} H}, \; 140.8 H D \right) \text{ in N/m}, \quad t_b \text{ in mm}, \; F_{by} \text{ in MPa}",
            r"\eta_1 = \frac{0.6 M_w + M_{Pi}}{M_{DL} / 1.5 + M_{DLR}}",
            r"\eta_2 = \frac{M_w + F_p M_{Pi}}{(M_{DL} + M_F) / 2 + M_{DLR}}",
            r"L = \max \left( 0.45, \; 0.0291 \, t_b \sqrt{\frac{F_{by}}{H}} \right) \le 0.035 D, \quad \text{in m}",
        ],
    },
    "mechanical/T-5102": {
        "group": "tank-wind",
        "slug": "t-5102-wind-sliding",
        "featured_case": "T-5102-V1",
        "guidance": (
            "Use this for empty and new tanks before a storm. A light tank slides long before its shell is "
            "overloaded, and pipes break first. Often a little water in the bottom is enough: fill the tank "
            "to the level that holds it. Smooth or lined foundations hold less than 0.4."
        ),
        "formulas_latex": [
            r"F_s = 0.86 \left( \frac{V}{190} \right)^2 D H_s, \quad F_u = 1.44 \left( \frac{V}{190} \right)^2 \frac{\pi D^2}{4}, \quad \text{m, km/h, kN}",
            r"N = W + \gamma H - F_u, \quad \gamma = G \rho_w g \frac{\pi D^2}{4}, \quad \rho_w = 1000 \text{ kg/m}^3, \; g = 9.80665 \text{ m/s}^2",
            r"F_f = \mu N, \quad \eta = \frac{F_s}{F_f}",
            r"H_{min} = \frac{F_s / \mu + F_u - W}{\gamma} \ge 0",
            r"V_s = V \sqrt{\frac{W + \gamma H}{F_s / \mu + F_u}}",
        ],
    },
    "mechanical/T-5103": {
        "group": "tank-wind",
        "slug": "t-5103-anchor-loads",
        "featured_case": "T-5103-V1",
        "guidance": (
            "Use this to size the anchor bolts of a tank. Run it once for every load case that applies, with "
            "the dead load that belongs to the case, and keep the largest root area. Tanks with internal "
            "pressure usually need the bolts for pressure; tall, slim tanks for wind or earthquake."
        ),
        "formulas_latex": [
            r"\text{pressure: } U = 0.785 \, D^2 (f P - 0.08 \, t_h) - W, \quad f = 1 \text{ (design, test)}, \; 1.5 \text{ (failure)}, \; 3 \text{ (frangible roof)}",
            r"\text{wind: } U = 0.785 \, D^2 P_{WR} + \frac{4 M}{D} - W",
            r"\text{earthquake: } U = \frac{4 M}{D} - W (1 - 0.4 A_v)",
            r"\text{pressure and wind: } U = 0.785 \, D^2 (0.4 P + P_{WR} - 0.08 \, t_h) + \frac{4 M}{D} - W",
            r"\text{pressure and earthquake: } U = 0.785 \, D^2 (0.4 P - 0.08 \, t_h) + \frac{4 M}{D} - W (1 - 0.4 A_v)",
            r"T_b = \frac{U}{N}, \quad A_{req} = \frac{T_b}{\sigma_{all}}, \quad \sigma_b = \frac{T_b}{A_b}, \quad \eta = \frac{\sigma_b}{\sigma_{all}}, \quad P \text{ in kPa}, \; t_h \text{ in mm}, \; D \text{ in m}, \; U \text{ in kN}",
            r"\sigma_{all} = \begin{cases} 105 \text{ MPa} & \text{design pressure} \\ 140 \text{ MPa} & \text{test pressure, pressure with wind} \\ F_y & \text{failure, frangible roof} \\ 0.8 F_y & \text{other cases} \end{cases}",
            r"N_{min} = \max \left( 4, \frac{\pi D}{3 \text{ m}} \right) \text{ rounded up}, \quad s = \frac{\pi D}{N}",
        ],
    },
    "mechanical/T-5201": {
        "group": "tank-vacuum",
        "slug": "t-5201-external-pressure-loads",
        "featured_case": "T-5201-V1",
        "guidance": (
            "Use this first for a tank that works under vacuum, for example with a vapour recovery system. It "
            "gives the pressure for the roof and for the shell and shows whether wind or vacuum decides. The "
            "vacuum alone gets the higher safety factor, because it can last for hours; the strongest gust is "
            "short."
        ),
        "formulas_latex": [
            r"P_r = \max(D_L + X + 0.4 P_e, \; D_L + P_e + 0.4 X), \quad X = \max(L_r, S)",
            r"W = 1.48 \text{ kPa} \left( \frac{V}{190} \right)^2, \quad P_W = W + 0.4 P_e, \quad P_s = \max(P_e, P_W), \quad V \text{ in km/h}",
            r"\psi = \begin{cases} 1 & P_e \le 0.25 \text{ kPa} \\ \dfrac{P_e + 0.70}{0.95} & P_e \le 0.70 \text{ kPa} \\ \min \left( \dfrac{P_e}{0.48}, 2.5 \right) & P_e > 0.70 \text{ kPa} \end{cases}",
            r"q_1 = \psi P_s, \quad q_2 = 3 P_e",
        ],
    },
    "mechanical/T-5204": {
        "group": "tank-vacuum",
        "slug": "t-5204-roof-external-pressure",
        "featured_case": "T-5204-V1",
        "guidance": (
            "Use this for a small tank whose roof stands on the shell without rafters and has to take a "
            "vacuum. The plate buckles like a shallow shell, so a steeper cone or a smaller dome radius helps "
            "more than a stronger steel. Above about 12 mm of plate choose a roof on rafters instead."
        ),
        "formulas_latex": [
            r"P_r = \max(D_L + X + 0.4 P_e, \; D_L + P_e + 0.4 X), \quad X = \max(L_r, S)",
            r"\text{cone: } t_r = \frac{83 D}{\sin \theta} \sqrt{\frac{P_r}{1.72 E}}, \quad A_{req} = \frac{125 P_r D^2}{f \tan \theta}, \quad X_r = 13.4 \sqrt{\frac{D t}{\sin \theta}}",
            r"\text{dome: } t_r = 141 R \sqrt{\frac{P_r}{E}}, \quad A_{req} = \frac{300 P_r R D}{f}, \quad X_r = 19 \sqrt{R t}",
            r"X_s = 13.4 \sqrt{D t_s}, \quad t_s = t_{s1} - CA, \quad t = t_n - CA",
            r"A_{st} = \max(A_{req} - t_s X_s - t X_r, 0), \quad \Delta A = t_s X_s + t X_r - A_{req}",
            r"t_{req} = \max(t_r + CA, 5 \text{ mm}), \quad \eta = \frac{t_{req}}{t_n}, \quad D, R \text{ in m}, \; t \text{ in mm}, \; P_r \text{ in kPa}, \; E, f \text{ in MPa}",
        ],
    },
    "mechanical/T-5205": {
        "group": "tank-vacuum",
        "slug": "t-5205-bottom-external-pressure",
        "featured_case": "T-5205-V2",
        "guidance": (
            "Use this for tanks near rivers and coasts and for tanks under vacuum. An empty tank is a boat: "
            "100 mm of flood water can lift its thin bottom. The cheapest protection is to fill the tank "
            "before the flood comes, at least to the level shown here and better well above it."
        ),
        "formulas_latex": [
            r"p_b = \rho g t_b, \quad \gamma = G \rho_w g, \quad p_h = p_b + \gamma H_{in}, \quad \rho_w = 1000 \text{ kg/m}^3",
            r"p_f = G_{out} \rho_w g H_{out}",
            r"\Delta p_V = P_e - p_h, \quad \Delta p_F = p_f - p_h, \quad \eta = \frac{\max(P_e, p_f)}{p_h}",
            r"H_V = \frac{\max(P_e - p_b, 0)}{\gamma}, \quad H_F = \frac{\max(p_f - p_b, 0)}{\gamma}",
            r"F_B = (p_f - \gamma H_{in}) \frac{\pi D^2}{4} - W_T, \quad H_B = \frac{1}{\gamma} \max \left( p_f - \frac{4 W_T}{\pi D^2}, 0 \right)",
        ],
    },
    "mechanical/T-5206": {
        "group": "tank-vacuum",
        "slug": "t-5206-shell-external-pressure",
        "featured_case": "T-5206-V1",
        "guidance": (
            "Use this to see how much vacuum a tank stands before its wall caves in. A blocked vent while the "
            "pump runs is enough to crush a large tank. The thin upper courses decide, and strength of the "
            "steel does not help. If the shell is too weak, stiffening rings are cheaper than thicker plates."
        ),
        "formulas_latex": [
            r"H_{TS} = \sum W_i \left( \frac{t_s}{t_i} \right)^{2.5}, \quad t_s = \min t_i",
            r"\lambda = \left( \frac{D}{t_s} \right)^{0.75} \frac{H_{TS}}{D} \sqrt{\frac{F_y}{E}} \ge 0.00675, \quad D, H_{TS} \text{ in m}, \; t_s \text{ in mm}",
            r"P_0 = \frac{E}{15203 \, \dfrac{H_{TS}}{D} \left( \dfrac{D}{t_s} \right)^{2.5}}, \quad P_V = \frac{P_0}{3}, \quad P_C = \frac{P_0}{\psi}, \quad E \text{ in MPa}, \; P_0 \text{ in kPa}",
            r"\psi = \begin{cases} 1 & P_e \le 0.25 \text{ kPa} \\ \dfrac{P_e + 0.70}{0.95} & P_e \le 0.70 \text{ kPa} \\ \min \left( \dfrac{P_e}{0.48}, 2.5 \right) & P_e > 0.70 \text{ kPa} \end{cases}",
            r"P_s = \max \left( P_e, \; 1.48 \left( \frac{V}{190} \right)^2 + 0.4 P_e \right), \quad q = \max(\psi P_s, 3 P_e), \quad \eta = \frac{q}{P_0}",
            r"H_{safe} = \frac{t_s^{2.5} E}{15203 D^{1.5} q}, \quad t_{req} = \frac{47.07 (H_{TS} \, q)^{0.4} D^{0.6}}{E^{0.4}}",
        ],
    },
    "mechanical/T-6001": {
        "group": "tank-seismic",
        "slug": "t-6001-seismic-acceleration",
        "featured_case": "T-6001-P1",
        "guidance": (
            "Use this first in the earthquake design of a tank. The liquid near the bottom moves with the "
            "stiff shell and gets the high acceleration; the liquid near the top sloshes slowly and gets a "
            "low one. Take the site factors for your soil from the standard or from ASCE 7 and the sloshing "
            "period from mechanical/T-6002."
        ),
        "formulas_latex": [
            r"S_{DS} = Q F_a S_S, \quad S_{D1} = Q F_v S_1, \quad T_S = \frac{S_{D1}}{S_{DS}}",
            r"S_S = 2.5 \, S_P, \quad S_1 = 1.25 \, S_P \quad \text{where only the peak ground acceleration is known}",
            r"A_i = \frac{S_{DS} I}{R_{wi}} \ge 0.007, \quad A_i \ge \frac{0.5 \, S_1 I}{R_{wi}} \text{ for site class E or F}",
            r"A_c = \frac{K S_{D1}}{T_C} \min \left( 1, \frac{T_L}{T_C} \right) \frac{I}{2} \le A_i",
            r"R_{wi} = 3.5 \text{ without anchors}, \; 4 \text{ with anchors}, \quad A_v = 0.14 \, S_{DS}",
        ],
    },
    "mechanical/T-6002": {
        "group": "tank-seismic",
        "slug": "t-6002-tank-periods",
        "featured_case": "T-6002-V1",
        "guidance": (
            "Use this for the slow period of the liquid surface, which decides the sloshing force and the "
            "wave height. It lies between about 3 and 12 seconds and hardly depends on the level in deep "
            "tanks. The impulsive period of steel tanks is a fraction of a second; you need it only for a "
            "site spectrum."
        ),
        "formulas_latex": [
            r"K_s = \frac{0.578}{\sqrt{\tanh(3.68 H / D)}}",
            r"T_C = 1.8 \, K_s \sqrt{D}, \quad D \text{ in m}, \; T_C \text{ in s}",
            r"T_i = \frac{C_i H}{\sqrt{2000} \sqrt{t_u / D}} \sqrt{\frac{\rho}{E}}, \quad \rho = 1000 \, G \text{ in kg/m}^3, \; H, D \text{ in m}, \; t_u \text{ in mm}, \; E \text{ in MPa}",
        ],
    },
    "mechanical/T-6003": {
        "group": "tank-seismic",
        "slug": "t-6003-effective-liquid",
        "featured_case": "T-6003-V1",
        "guidance": (
            "Use this to see how much of the liquid pushes with the tank and how much only sloshes. In wide, "
            "flat tanks more than half of the liquid sloshes; in slim tanks nearly all of it moves with the "
            "shell. Use the shell heights for shell and anchors and the larger slab heights for a slab or for "
            "piles."
        ),
        "formulas_latex": [
            r"W_p = G \rho_w g \frac{\pi D^2 H}{4}, \quad \rho_w = 1000 \text{ kg/m}^3, \; g = 9.80665 \text{ m/s}^2, \quad a = \frac{0.866 D}{H}, \quad b = \frac{3.67 H}{D}",
            r"\frac{D}{H} \ge \frac{4}{3}: \; W_i = W_p \frac{\tanh a}{a}, \quad X_i = 0.375 H, \quad X_{is} = 0.375 H \left[ 1 + 1.333 \left( \frac{a}{\tanh a} - 1 \right) \right]",
            r"\frac{D}{H} < \frac{4}{3}: \; W_i = W_p \left( 1 - 0.218 \frac{D}{H} \right), \quad X_i = H \left( 0.5 - 0.094 \frac{D}{H} \right), \quad X_{is} = H \left( 0.5 + 0.06 \frac{D}{H} \right)",
            r"W_c = 0.23 \, W_p \frac{D}{H} \tanh b",
            r"X_c = H \left[ 1 - \frac{\cosh b - 1}{b \sinh b} \right], \quad X_{cs} = H \left[ 1 - \frac{\cosh b - 1.937}{b \sinh b} \right]",
        ],
    },
    "mechanical/T-6004": {
        "group": "tank-seismic",
        "slug": "t-6004-base-shear-moment",
        "featured_case": "T-6004-V1",
        "guidance": (
            "Use this for the two numbers that every later earthquake check needs: the horizontal force and "
            "the overturning moment. The ringwall moment goes to the shell, the anchors and the ringwall; the "
            "slab moment is larger because the liquid also presses unevenly on the bottom, and belongs to "
            "slabs and piles only."
        ),
        "formulas_latex": [
            r"V = \sqrt{V_i^2 + V_c^2}, \quad V_i = A_i (W_s + W_r + W_f + W_i), \quad V_c = A_c W_c",
            r"M_{rw} = \sqrt{[A_i (W_i X_i + W_s X_s + W_r X_r)]^2 + [A_c W_c X_c]^2}",
            r"M_s = \sqrt{[A_i (W_i X_{is} + W_s X_s + W_r X_r)]^2 + [A_c W_c X_{cs}]^2}",
            r"V_{max} = \frac{2 V}{\pi D}",
            r"W_i, W_c, X_i, X_c, X_{is}, X_{cs} \text{ from mechanical/T-6003}",
        ],
    },
    "mechanical/T-6005": {
        "group": "tank-seismic",
        "slug": "t-6005-seismic-hoop-stress",
        "featured_case": "T-6005-V1",
        "guidance": (
            "Use this for each shell course after the thickness for the liquid at rest is known. The "
            "earthquake may use a third more stress, so weak earthquakes do not change the shell. In strong "
            "ones the lower courses get thicker. Count the depth from the liquid surface to the lower edge of "
            "the course."
        ),
        "formulas_latex": [
            r"N_h = 4.9 D (Y - 0.3) G, \quad \text{lengths in m}, \; N \text{ in N/mm}",
            r"\frac{D}{H} \ge \frac{4}{3}: \; N_i = 8.48 A_i G D H \left[ \frac{Y}{H} - \frac{1}{2} \left( \frac{Y}{H} \right)^2 \right] \tanh \left( \frac{0.866 D}{H} \right)",
            r"\frac{D}{H} < \frac{4}{3}: \; N_i = 5.22 A_i G D^2 \left( x - \frac{x^2}{2} \right), \; x = \frac{Y}{0.75 D}, \quad N_i = 2.6 A_i G D^2 \text{ for } x \ge 1",
            r"N_c = 1.85 A_c G D^2 \frac{\cosh[3.68 (H - Y) / D]}{\cosh(3.68 H / D)}",
            r"N_s = \sqrt{N_i^2 + N_c^2 + (A_v N_h)^2}, \quad \sigma_T = \frac{N_h + N_s}{t}",
            r"\sigma_{all} = E \min(1.33 S_d, 0.9 F_y), \quad \eta = \frac{\sigma_T}{\sigma_{all}}, \quad t_{req} = \frac{N_h + N_s}{\sigma_{all}}",
        ],
    },
    "mechanical/T-6006": {
        "group": "tank-seismic",
        "slug": "t-6006-anchorage-ratio",
        "featured_case": "T-6006-V1",
        "guidance": (
            "Use this to decide whether a tank needs anchors against an earthquake. Most wide tanks do "
            "without: the shell lifts a little on one side and the liquid on the bottom plate holds it. When "
            "the ratio is too high, a thicker annular plate helps up to a limit; after that take anchors or a "
            "wider, lower tank."
        ),
        "formulas_latex": [
            r"G_e = G (1 - 0.4 A_v), \quad w_t = \frac{W_s + W_{rs}}{\pi D}, \quad w_{int} = \frac{P_i D}{4}",
            r"w_a = \min \left( 99 \, t_a \sqrt{F_y H G_e}, \; 201.1 H D G_e \right) \text{ in N/m}, \quad t_a \text{ in mm}, \; F_y \text{ in MPa}, \; H, D \text{ in m}",
            r"w_a \le 5742 H G_e L_s \quad \text{for a narrower plate}",
            r"J = \frac{M_{rw}}{D^2 [w_t (1 - 0.4 A_v) + w_a - 0.4 w_{int}]}",
            r"k = \begin{cases} 1 & J \le 0.785 \\ 2 & J \le 1.54 \\ 3 & J > 1.54 \end{cases}, \quad \eta = \frac{J}{1.54}",
            r"L = 0.01723 \, t_a \sqrt{\frac{F_y}{H G_e}}, \text{ or } 0.035 D \text{ at the limit of } w_a, \quad 0.45 \text{ m} \le L \le 0.035 D",
        ],
    },
    "mechanical/T-6007": {
        "group": "tank-seismic",
        "slug": "t-6007-shell-compression",
        "featured_case": "T-6007-V1",
        "guidance": (
            "Use this after mechanical/T-6006. In an earthquake one side of the shell carries most of the "
            "load and can bulge outward just above the bottom, like the foot of an elephant. Uplift makes it "
            "worse, because less of the shell touches the ground. If the check fails, take a thicker bottom "
            "course or anchors."
        ),
        "formulas_latex": [
            r"P_f = w_t (1 + 0.4 A_v) + \frac{1.273 M_{rw}}{D^2}",
            r"n_c = P_f \quad \text{with anchors or for } J \le 0.785",
            r"n_c = \frac{w_t (1 + 0.4 A_v) + w_a}{0.607 - 0.18667 J^{2.3}} - w_a \quad \text{for } 0.785 < J \le 1.54",
            r"\sigma_c = \frac{n_c}{t_s}, \quad \eta = \frac{\sigma_c}{F_C}",
            r"F_C = \begin{cases} \dfrac{83 t_s}{D} & \dfrac{G H D^2}{t_s^2} \ge 44 \\ \dfrac{83 t_s}{2.5 D} + 7.5 \sqrt{G H} & \text{otherwise} \end{cases} \quad t_s \text{ in mm}, \; D, H \text{ in m}, \; F_C \text{ in MPa}",
            r"F_C \le 0.5 F_{ty}",
        ],
    },
    "mechanical/T-6008": {
        "group": "tank-seismic",
        "slug": "t-6008-seismic-anchors",
        "featured_case": "T-6008-V1",
        "guidance": (
            "Use this for a tank that cannot stand an earthquake on its own weight. Many smaller anchors are "
            "better than a few large ones, because each one pulls on the thin shell. Design the chair and the "
            "embedment for the larger attachment load, so that the bolt stretches before anything else "
            "breaks."
        ),
        "formulas_latex": [
            r"w_{AB} = \frac{1.273 M_{rw}}{D^2} - w_t (1 - 0.4 A_v) + \frac{P_i D}{4}",
            r"P_{AB} = \frac{w_{AB} \pi D}{n_A}, \quad s = \frac{\pi D}{n_A}, \quad n_{min} = \max \left( 6, \frac{\pi D}{3 \text{ m}} \right) \text{ rounded up}",
            r"\sigma_{all} = 0.8 F_y, \quad A_{req} = \frac{P_{AB}}{\sigma_{all}}, \quad \eta = \frac{A_{req}}{A_b}",
            r"P_A = \min(F_y A_b, 3 P_{AB})",
        ],
    },
    "mechanical/T-6009": {
        "group": "tank-seismic",
        "slug": "t-6009-sloshing-freeboard",
        "featured_case": "T-6009-V1",
        "guidance": (
            "Use this to set the highest filling level in earthquake country. If the wave reaches the roof, "
            "it can tear the joint of roof and shell or push liquid over the rim of an open tank. Strong "
            "soils and long sloshing periods matter most, so take the design value at one second with care."
        ),
        "formulas_latex": [
            r"A_f = \frac{K S_{D1} I}{T_C} \min \left( 1, \frac{4 \text{ s}}{T_C} \right) \quad \text{groups I and II}",
            r"A_f = \frac{K S_{D1}}{T_C} \min \left( 1, \frac{T_L}{T_C} \right) \quad \text{group III}",
            r"\delta_s = 0.5 D A_f, \quad \eta = \frac{\delta_s}{h_f}",
            r"h_{req} = \begin{cases} \delta_s & \text{group III} \\ 0.7 \, \delta_s & \text{group II, } S_{DS} \ge 0.33 \\ 0 & \text{otherwise} \end{cases}",
            r"h_{rec} = \max(h_{req}, 0.7 \, \delta_s)",
        ],
    },
    "mechanical/T-6010": {
        "group": "tank-seismic",
        "slug": "t-6010-seismic-sliding",
        "featured_case": "T-6010-V1",
        "guidance": (
            "Use this after mechanical/T-6004 to see whether friction holds a tank without anchors in place, "
            "and whether an anchored tank tips together with its foundation. A leak detection liner under the "
            "bottom lowers the friction, so ask its maker for the value. A heavier or wider foundation raises "
            "the stability ratio."
        ),
        "formulas_latex": [
            r"V_s = \mu (W_T + W_f + W_p) (1 - 0.4 A_v), \quad \eta = \frac{V}{V_s}, \quad \mu_{req} = \frac{\mu V}{V_s}",
            r"S_o = \frac{0.5 D (W_p + W_f + W_T + W_{fd} + W_g)}{M_s}",
        ],
    },
    "mechanical/T-6011": {
        "group": "tank-seismic",
        "slug": "t-6011-piping-displacement",
        "featured_case": "T-6011-V1",
        "guidance": (
            "Use this to give the piping designer the movements at the tank nozzles. Broken pipes, not broken "
            "shells, cause most spills after an earthquake. Leave the first support some distance from the "
            "tank or use a flexible connection. A tank that lifts needs pipes that can follow by 100 mm or "
            "more."
        ),
        "formulas_latex": [
            r"\text{with anchors: } u_1 = 25 \text{ mm}, \quad u_2 = 13 \text{ mm}, \quad u_3 = 13 \text{ mm}",
            r"\text{without anchors: } u_1 = \begin{cases} 25 \text{ mm} & J \le 0.785 \\ 100 \text{ mm} & J > 0.785 \end{cases}, \quad u_2 = \begin{cases} 13 \text{ mm} & \text{ringwall} \\ 25 \text{ mm} & \text{berm} \end{cases}, \quad u_3 = 50 \text{ mm}",
            r"\text{all three} \times 0.7 \text{ for } S_{DS} < 0.1",
            r"y_u = \frac{12.1 F_y L^2}{t_b}, \quad F_y \text{ in MPa}, \; L \text{ in m}, \; t_b, y_u \text{ in mm}",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
TANK_SYMBOLS = {
    "A_max": r"A_{max}",
    "A_req": r"A_{req}",
    "A_s/A": r"A_s / A",
    "A_st": r"A_{st}",
    "C_max": r"C_{max}",
    "C_net": r"C_{net}",
    "D_LR": r"D_{LR}",
    "D_LS": r"D_{LS}",
    "F_by": r"F_{by}",
    "F_ty": r"F_{ty}",
    "F_yT": r"F_{yT}",
    "G_out": r"G_{out}",
    "G·H·D²/t²": r"G H D^2 / t_s^2",
    "H/D": r"H / D",
    "H_13": r"H_{13}",
    "H_TS": r"H_{TS}",
    "H_in": r"H_{in}",
    "H_max": r"H_{max}",
    "H_min": r"H_{min}",
    "H_out": r"H_{out}",
    "H_safe": r"H_{safe}",
    "H_tr": r"H_{tr}",
    "L_max": r"L_{max}",
    "L_min": r"L_{min}",
    "M_DL": r"M_{DL}",
    "M_DLR": r"M_{DLR}",
    "M_Pi": r"M_{Pi}",
    "M_rw": r"M_{rw}",
    "N_min": r"N_{min}",
    "P_AB": r"P_{AB}",
    "P_WR": r"P_{WR}",
    "P_all": r"P_{all}",
    "P_max": r"P_{max}",
    "R_wi": r"R_{wi}",
    "S_D1": r"S_{D1}",
    "S_DS": r"S_{DS}",
    "S_du": r"S_{du}",
    "S_dy": r"S_{dy}",
    "S_ti": r"S_{ti}",
    "S_tu": r"S_{tu}",
    "S_ty": r"S_{ty}",
    "V_max": r"V_{max}",
    "W_CA": r"W_{CA}",
    "W_c/W_p": r"W_c / W_p",
    "W_fd": r"W_{fd}",
    "W_i/W_p": r"W_i / W_p",
    "W_rs": r"W_{rs}",
    "X_cs": r"X_{cs}",
    "X_is": r"X_{is}",
    "Z_61": r"Z_{61}",
    "Z_req": r"Z_{req}",
    "h_min": r"h_{min}",
    "h_rec": r"h_{rec}",
    "h_req": r"h_{req}",
    "n_min": r"n_{min}",
    "r_r/D": r"r_r / D",
    "t_1min": r"t_{1min}",
    "t_bmin": r"t_{bmin}",
    "t_max": r"t_{max}",
    "t_min": r"t_{min}",
    "t_req": r"t_{req}",
    "t_rmin": r"t_{rmin}",
    "t_s1": r"t_{s1}",
    "t_smin": r"t_{smin}",
    "w_AB": r"w_{AB}",
    "w_int": r"w_{int}",
    "ΔA": r"\Delta A",
    "ΔH": r"\Delta H",
    "Δp_F": r"\Delta p_F",
    "Δp_V": r"\Delta p_V",
    "δ_s": r"\delta_s",
    "η": r"\eta",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "θ": r"\theta",
    "λ": r"\lambda",
    "μ": r"\mu",
    "μ_req": r"\mu_{req}",
    "ν": r"\nu",
    "ρ": r"\rho",
    "σ": r"\sigma",
    "σ_1": r"\sigma_1",
    "σ_T": r"\sigma_T",
    "σ_a": r"\sigma_a",
    "σ_all": r"\sigma_{all}",
    "σ_b": r"\sigma_b",
    "σ_c": r"\sigma_c",
    "σ_d": r"\sigma_d",
    "σ_h": r"\sigma_h",
    "σ_n": r"\sigma_n",
    "σ_s": r"\sigma_s",
    "σ_t": r"\sigma_t",
    "σ_v": r"\sigma_v",
    "ψ": r"\psi",
}
