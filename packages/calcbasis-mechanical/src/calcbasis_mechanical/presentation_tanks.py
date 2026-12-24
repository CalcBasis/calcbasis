"""Catalog presentation of the storage tank calculations (IDs T-1xxx to T-9xxx).

Kept apart from presentation.py, which merges it in, so that the storage tank batches do not collide
with edits to the other domains.
"""

TANK_GROUPS = {
    "tank-geometry": {
        "name": "Tank capacity, volume and mass",
        "name_zh": "储罐容积与重量",
        "description": (
            "Diameter and height for a capacity, volume at a gauged level, working volume, alarm and fill "
            "levels, volume of roofs and bottoms, the cheapest diameter and height, mass of steel and liquid, "
            "and pressure on the ground."
        ),
    },
    "tank-shells": {
        "name": "Tank shells",
        "name_zh": "罐壁",
        "description": (
            "Allowable stresses also for hot tanks, course thickness by the 1-foot method, for small tanks "
            "and with gas pressure, stainless steel, smallest plates, plate layout and weld length, highest "
            "liquid level, stress in the water test, movement of the loaded wall, openings, allowable "
            "compression by API 620, and the zones of storage spheres."
        ),
    },
    "tank-bottoms": {
        "name": "Tank bottoms",
        "name_zh": "罐底",
        "description": (
            "Bottom plates, their slope, plate layout and weld length, the width of the annular plate under "
            "the shell, filling and settlement in the water test, and the cycle life of the corner of hot "
            "tanks."
        ),
    },
    "tank-foundations": {
        "name": "Tank foundations",
        "name_zh": "储罐基础",
        "description": (
            "Width and hoop steel of a concrete ringwall, pressure on the ground, level tolerances of a new "
            "foundation, and its weight against the uplift of the anchors."
        ),
    },
    "tank-roofs": {
        "name": "Tank roofs",
        "name_zh": "罐顶",
        "description": (
            "Roof loads and their combinations, plate thickness of self-supporting cone, dome and umbrella "
            "roofs, rafters, girders and columns of supported roofs, the compression ring at the edge, "
            "frangible joints, and the internal pressure that roof and weight allow."
        ),
    },
    "tank-floating-roofs": {
        "name": "Floating roofs",
        "name_zh": "浮顶",
        "description": (
            "Buoyancy and draft of pontoon and double-deck roofs with rain or flooded compartments, internal "
            "floating roofs, roof drains, support legs, circulation vents, automatic bleeder vents and the "
            "rolling ladder, by API 650, Appendices C and H."
        ),
    },
    "tank-wind": {
        "name": "Wind and anchorage of tanks",
        "name_zh": "储罐抗风与锚固",
        "description": (
            "Top and intermediate wind girders, their section modulus, supports and use as a walkway, "
            "buckling of the empty shell, overturning and sliding of tanks without anchors, and the anchor "
            "bolts and straps for pressure, wind and earthquake."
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
            "Appendix E of API 650, and the model of Housner."
        ),
    },
    "tank-inspection": {
        "name": "Inspection and repair of tanks",
        "name_zh": "在役储罐检验与修理",
        "description": (
            "Smallest shell, bottom and annular plates of tanks in service, corroded areas and pits, safe "
            "liquid level, inspection intervals, brittle fracture, water test after repairs, hot taps and "
            "shape tolerances, by API 653."
        ),
    },
    "tank-heat": {
        "name": "Heat and evaporation of tanks",
        "name_zh": "储罐传热与蒸发",
        "description": (
            "Evaporation losses of fixed and floating roof tanks to AP-42, true vapour pressure, the warming "
            "of tanks by the sun, the heat that leaks into tanks for cold liquids, the part of the liquid "
            "that boils off each day, and the insulation for a target rate."
        ),
    },
    "tank-yards": {
        "name": "Dikes and tank spacing",
        "name_zh": "防火堤与储罐间距",
        "description": (
            "Volume and wall height of the dike around storage tanks, and the distance between tanks for "
            "flammable liquids, by the rule of the United States for workplaces."
        ),
    },
    "tank-shop-built": {
        "name": "Small and buried tanks",
        "name_zh": "小型储罐与埋地罐",
        "description": (
            "Steel thickness of small horizontal and vertical tanks by UL 142, and buried tanks: safety "
            "against floating and earth cover."
        ),
    },
    "silos": {
        "name": "Silos and bins",
        "name_zh": "筒仓与料仓",
        "description": (
            "Pressure of grain and powder on the walls and floor of a silo, and in the hopper below it, for "
            "filling and emptying."
        ),
    },
}

TANKS = {
    "mechanical/T-2011": {
        "group": "tank-shells",
        "slug": "t-2011-elastic-shell-analysis",
        "guidance": (
            "Use this for shells where L/H is above 1000/6 and the variable-design-point method stops, or to "
            "check the stresses of a shell you already have. Give a first set of thicknesses, look at the "
            "use of each course, and run again with the suggested thicknesses until no course is above 100 "
            "%. It is part of the hosted service."
        ),
    },
    "mechanical/T-4105": {
        "group": "tank-roofs",
        "slug": "t-4105-supported-roof-framing",
        "guidance": (
            "Use this at the start, to compare numbers of column rings before you pick any section. More "
            "rings give shorter and lighter rafters but more columns. Enter guessed masses of rafters and "
            "girders, choose sections from the needed moduli, and then check each member in its own "
            "calculation. It is part of the hosted service."
        ),
    },
    "mechanical/T-9304": {
        "group": "silos",
        "slug": "t-9304-hopper-outlet-size",
        "guidance": (
            "Use this when you have shear test results of the powder. Read the flow factor for your hopper "
            "slope and wall friction from the figures of IS 9178 Part 3, then enter the measured strength "
            "for at least two consolidating stresses. For a solid that rests in the silo over a weekend, use "
            "the strength after that time. It is part of the hosted service."
        ),
    },
    "mechanical/T-1102": {
        "group": "tank-shells",
        "slug": "t-1102-minimum-metal-temperature",
        "guidance": (
            "Use this when you choose the plate steel for a cold site. Find the material group of the steel "
            "in API 650 Table 4-4, give the thickness and the design metal temperature, or the lowest one- "
            "day mean temperature of the place. If the margin is negative, take a tougher group or have the "
            "plates impact tested. It is part of the hosted service."
        ),
    },
    "mechanical/T-2205": {
        "group": "tank-shells",
        "slug": "t-2205-flush-type-cleanout",
        "guidance": (
            "Use this for a cleanout door or a pipe connection that sits flush with the tank bottom. The "
            "opening cuts the most loaded course, and only the plate above it can carry the hoop force "
            "around it. Take the calculated shell thicknesses from the one-foot method with joint efficiency "
            "1. It is part of the hosted service."
        ),
    },
    "mechanical/T-2206": {
        "group": "tank-shells",
        "slug": "t-2206-nozzle-limit-loads",
        "guidance": (
            "Use this for the large nozzles near the bottom of big tanks, where the shell bulges and turns "
            "when the tank fills. First give the stiffness to the pipe stress program together with the "
            "shell movement of mechanical/T-2207. Then enter the pipe loads that come out and check that the "
            "use stays below 100 %. It is part of the hosted service."
        ),
    },
    "mechanical/T-2002": {
        "group": "tank-shells",
        "slug": "t-2002-variable-design-point",
        "guidance": (
            "Use this for tanks wider than 61 m, where API 650 no longer allows the 1-foot method, and for "
            "smaller ones to save steel. The bottom helps to hold the lowest course, and each course helps "
            "the one above it, so the highest stress sits higher and the plates get thinner. Enter the "
            "bottom plate that you buy, because a thicker one thins the second course. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/T-2105": {
        "group": "tank-shells",
        "slug": "t-2105-low-pressure-wall",
        "guidance": (
            "Use this for tanks with more gas pressure than API 650 allows, and for roofs of double "
            "curvature under vacuum. Take the tank apart at each horizontal weld and give the vertical force "
            "on the part above or below the cut. Run the full tank, the empty tank and the vacuum, because "
            "the thickest plate can come from any of them. It is part of the hosted service."
        ),
    },
    "mechanical/T-3105": {
        "group": "tank-inspection",
        "slug": "t-3105-shell-settlement-survey",
        "guidance": (
            "Use this with the levels from a survey around the tank. Uniform settlement is harmless for the "
            "shell, a tilt is mostly harmless too, but bending between neighbouring points makes the shell "
            "oval and can jam a floating roof. When R² is below 0.9, leave out the one or two points that do "
            "not fit and run it again. It is part of the hosted service."
        ),
    },
    "mechanical/T-3106": {
        "group": "tank-inspection",
        "slug": "t-3106-bottom-edge-settlement",
        "guidance": (
            "Use this inside an empty tank when the bottom has sunk along the shell or has a hollow or a "
            "bulge. Put a straight edge on the flat part of the bottom to find where the slope starts. Lap "
            "welds that run along the shell crack first, so they get the lower limit. Above 75 % of the "
            "limit the welds have to be tested. It is part of the hosted service."
        ),
    },
    "mechanical/T-5202": {
        "group": "tank-vacuum",
        "slug": "t-5202-vacuum-ring-spacing",
        "guidance": (
            "Use this when the page on shell buckling says that the shell is too thin for the vacuum. Rings "
            "cut the shell into short pieces that do not buckle. Thin courses need the rings close together, "
            "thick ones far apart. Compare the result with thicker plates: one step in thickness often saves "
            "several rings. It is part of the hosted service."
        ),
    },
    "mechanical/T-5203": {
        "group": "tank-vacuum",
        "slug": "t-5203-vacuum-ring-size",
        "guidance": (
            "Use this after the page on ring spacing. The ring must be stiff enough to stay round and strong "
            "enough for the pressure from both sides. A strip of the shell helps it. Enter the moment of "
            "inertia of ring and strip together to check a section. The rings at the roof and at the bottom "
            "are often there already as a top angle or bottom plate. It is part of the hosted service."
        ),
    },
    "mechanical/T-6012": {
        "group": "tank-seismic",
        "slug": "t-6012-complete-seismic-check",
        "guidance": (
            "Use this to check a whole tank for an earthquake in one run instead of passing numbers from "
            "page to page. Start without anchors. If the anchorage ratio is too high, try a thicker annular "
            "plate or a wider tank first, then add anchors. Look at the freeboard as well: a wave that hits "
            "the roof is a common damage. It is part of the hosted service."
        ),
    },
    "mechanical/T-9101": {
        "group": "tank-roofs",
        "slug": "t-9101-low-pressure-compression-ring",
        "guidance": (
            "Use this for the corner between a cone or dome roof and the wall of a low-pressure tank. The "
            "roof pulls the corner inwards, and the ring of steel there must take this force. If the plates "
            "are not enough, thicken them near the corner or add an angle or a bar. Lap-welded roof plates "
            "do not count. It is part of the hosted service."
        ),
    },
    "mechanical/T-9302": {
        "group": "silos",
        "slug": "t-9302-eccentric-silo-discharge",
        "guidance": (
            "Use this for a slender metal silo, above all when the outlet is not in the middle. A flow "
            "channel at the wall has little pressure, and the solid beside it presses harder. This bends the "
            "thin wall and is the most common cause of silo damage. Run three sizes of the channel for class "
            "3 and give the pressures to a shell analysis. It is part of the hosted service."
        ),
    },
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
    "mechanical/T-1002": {
        "group": "tank-geometry",
        "slug": "t-1002-fill-levels",
        "featured_case": "T-1002-P1",
        "guidance": (
            "Use this to set the level alarms of a tank that is filled from a pipeline or a ship. Start from "
            "the level at which the product would run over or touch the roof. Then ask how long your people "
            "really need to stop the flow, at night and in bad weather. A faster pump needs lower alarms."
        ),
        "formulas_latex": [
            r"v = \frac{f Q}{\frac{\pi}{4} D^2}, \quad h_i = v T_i",
            r"H_{hh} = H_o - h_1, \quad H_h = H_{hh} - h_2, \quad H_n = H_h - h_3 \quad (\text{one alarm: } H_n = H_{hh} - h_3)",
            r"V_w = \frac{\pi}{4} D^2 (H_n - H_l), \quad V_f = \frac{\pi}{4} D^2 (H_o - H_n)",
        ],
    },
    "mechanical/T-1003": {
        "group": "tank-geometry",
        "slug": "t-1003-volume-at-level",
        "featured_case": "T-1003-V1",
        "guidance": (
            "Use this to turn a gauged level into a volume, or to make a first strapping table for a new "
            "tank. Work through a few levels and you see how much one millimetre is worth. The full shell "
            "bulges, so a large tank holds a little more than its plain cylinder. For trade the tank must "
            "still be calibrated by measurement."
        ),
        "formulas_latex": [
            r"V_0 = \frac{\pi}{4} D^2 h, \quad V_b = \pm \frac{\pi}{4} D^2 \, \frac{s D / 2}{3} \quad (+ \text{ for a centre that lies lower})",
            r"V_p = \frac{2 \pi \rho g R^3}{E} \sum_i \int \frac{h - z}{t_i} \, dz, \quad R = \frac{D}{2}, \quad \rho = 1000 \, G",
            r"V_T = 2 \alpha \, \Delta T \, (V_0 + V_b), \quad V_r = \frac{m_r}{\rho}",
            r"V = V_0 + V_b + V_p + V_T - V_r, \quad v_1 = \frac{\pi}{4} D^2 (1 + 2 \alpha \, \Delta T) \cdot 1 \text{ mm}, \quad m = \rho V",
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
    "mechanical/T-1005": {
        "group": "tank-shells",
        "slug": "t-1005-shell-plate-layout",
        "featured_case": "T-1005-V1",
        "guidance": (
            "Use this for a first list of plates and weld metres when you plan or price a tank. Try the plate "
            "sizes that your mill can deliver and compare the offcut. If the closing plate is short, order "
            "all plates of a course a little shorter and equal instead."
        ),
        "formulas_latex": [
            r"n_c = \left\lceil \frac{H_s}{w_p} \right\rceil, \quad h_n = H_s - (n_c - 1) \, w_p",
            r"U = \pi D, \quad n_p = \left\lceil \frac{U}{l_p} \right\rceil, \quad l_c = U - (n_p - 1) \, l_p, \quad l_e = \frac{U}{n_p}, \quad N = n_c n_p",
            r"L_v = n_p H_s, \quad L_h = (n_c - 1) \, U, \quad A_s = U H_s, \quad v_c = 1 - \frac{A_s}{N w_p l_p}",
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
    "mechanical/T-1007": {
        "group": "tank-geometry",
        "slug": "t-1007-economic-proportions",
        "featured_case": "T-1007-V1",
        "guidance": (
            "Use this at the start of a project, when only the volume is known. A wide tank needs much bottom "
            "and roof, a high tank needs a thick shell. Give the prices of bottom, roof and ground as "
            "kilograms of finished shell steel for the same money. The price hardly changes near the best "
            "point, so choose a diameter that suits the plates and the site."
        ),
        "formulas_latex": [
            r"H = \frac{4V}{\pi D^2}, \quad t(z) = \max \left( t_{min}, \; \frac{g G z D}{2 S} + CA \right)",
            r"M(D) = \rho \pi D \int_0^H t \, dz + (m_b + m_r) \frac{\pi}{4} D^2 \to \min \text{ at } D_0",
            r"D = D_0 \text{ within } H \le H_{max}, \; D \le D_{max}, \quad \Delta = \frac{M(D)}{M(D_0)} - 1",
            r"H_a = \sqrt[3]{\frac{V}{\pi} \left( \frac{m_b + m_r}{\rho t_{min}} \right)^2}, \quad H_b = \sqrt{\frac{(m_b + m_r) S}{\rho g G}}",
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
    "mechanical/T-1202": {
        "group": "tank-roofs",
        "slug": "t-1202-roof-load-combinations",
        "featured_case": "T-1202-V2",
        "guidance": (
            "Use this before you design the roof, so that every later check uses the same loads. It takes the "
            "larger of live load and snow and combines it with the vacuum. The two totals T and U go into the "
            "roof plate and rafter checks. The net uplift tells you whether gas and wind can lift the roof."
        ),
        "formulas_latex": [
            r"S_b = 0.84 \, S_g, \quad S_u = \begin{cases} S_b & \text{cone roof up to } 10^\circ \\ 1.5 \, S_b & \text{other roofs} \end{cases}",
            r"W_u = 1.44 \text{ kPa} \left( \frac{V}{190 \text{ km/h}} \right)^2",
            r"T = \max(D_L + X + 0.4 P_e, \; D_L + P_e + 0.4 X), \quad X = \max(L_r, S_b)",
            r"U = \max(D_L + X + 0.4 P_e, \; D_L + P_e + 0.4 X), \quad X = \max(L_r, S_u)",
            r"F_p = \max \left( 0.4, \frac{P_o}{P_i} \right), \quad p_u = \max(P_i, \; P_t, \; W_u + F_p P_i) - D_L \ge 0",
            r"p_d = D_L + 0.4 P_e, \quad p_E = D_L + 0.1 S_b",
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
    "mechanical/T-2005": {
        "group": "tank-shells",
        "slug": "t-2005-shop-built-tank",
        "featured_case": "T-2005-V1",
        "guidance": (
            "Use this for small tanks that travel to the site on a truck. The shell is nearly always at the "
            "smallest plate, because the liquid needs only a millimetre or two. Give the empty mass to get "
            "the pull on the lifting lugs. They are designed for twice the weight, since a crane never lifts "
            "softly."
        ),
        "formulas_latex": [
            r"t = \frac{4.9 D (H - 0.3) G}{E \cdot 145 \text{ MPa}} + CA, \quad D, H \text{ in m}, \; t \text{ in mm}, \; G \ge 1",
            r"t_{min} = \begin{cases} 4.8 \text{ mm} & D \le 3.2 \text{ m} \\ 6 \text{ mm} & D \le 6 \text{ m} \end{cases}, \quad t_{req} = \max(t, t_{min}), \quad \eta = \frac{t_{req}}{t_n}",
            r"t_b = 6 \text{ mm} + CA_b",
            r"P_L = \frac{2 m g}{n}, \quad P_u = 4 P_L",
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
    "mechanical/T-2008": {
        "group": "tank-shells",
        "slug": "t-2008-stainless-shell",
        "featured_case": "T-2008-V1",
        "guidance": (
            "Use this for tanks of austenitic stainless steel, such as 304L or 316L. Enter the strength of "
            "the steel at the design temperature, since it drops quickly when the tank gets warm. The water "
            "test is done cold, so it has its own stress. Run it once for each course, with the height of its "
            "lower edge."
        ),
        "formulas_latex": [
            r"S_d = \min(0.3 \, T, \; 0.9 \, Y), \quad S_t = 0.9 \, Y_{40}",
            r"t_d = \frac{4.9 D (H - 0.3) G}{S_d E} + CA, \quad H = H_L - h_c, \quad D, H \text{ in m}, \; t \text{ in mm}, \; S \text{ in MPa}",
            r"t_t = \frac{4.9 D (H_w - 0.3)}{S_t E}, \quad H_w = H_t - h_c",
            r"t_{req} = \max(t_d, t_t, t_{min}), \quad \eta = \frac{t_{req}}{t_n}",
            r"\sigma_d = \frac{4.9 D (H - 0.3) G}{t_n - CA}, \quad \sigma_t = \frac{4.9 D (H_w - 0.3)}{t_n}",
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
    "mechanical/T-2201": {
        "group": "tank-shells",
        "slug": "t-2201-shell-opening",
        "featured_case": "T-2201-V2",
        "guidance": (
            "Use this for nozzles and manholes that do not follow the standard tables, or to check an old "
            "reinforcing plate. The metal cut out of the shell has to be put back close to the hole. A plate "
            "much wider than two hole diameters is wasted, a thicker one helps. Spare shell thickness is the "
            "cheapest reinforcement, so give the thickness the course really needs."
        ),
        "formulas_latex": [
            r"A_r = D_h \, t_r \quad (t_r = t \text{ if not given})",
            r"A_p = \left[ \min(W_p, 2 D_h) - D_p \right] T_p",
            r"A_n = 2 t_n \left[ \min(l_o, 4 t_n) + t + \min(l_i, 4 t_n) \right] f, \quad f \le 1",
            r"A_s = D_h (t - t_r), \quad A_a = A_p + A_n + A_s, \quad \eta = \frac{A_r}{A_a}",
            r"T_{req} = \frac{A_r - A_n - A_s}{\min(W_p, 2 D_h) - D_p}, \quad w = \min(t, T_p, 40 \text{ mm})",
        ],
    },
    "mechanical/T-2203": {
        "group": "tank-shells",
        "slug": "t-2203-opening-spacing",
        "featured_case": "T-2203-V1",
        "guidance": (
            "Use this when you place nozzles on the shell drawing, before the plates are cut. Welds that lie "
            "close together shrink against each other and can crack. If a nozzle does not fit, turn it a few "
            "degrees around the tank, or move the vertical joint of the course. Heat treatment of the opening "
            "makes the distances much smaller in thick plates."
        ),
        "formulas_latex": [
            r"t \le 12.5 \text{ mm or heat-treated:} \quad A_{min} = 150 \text{ mm}, \quad B_{min} = C_{min} = E_{min} = \max(75 \text{ mm}, 2.5 t)",
            r"t > 12.5 \text{ mm, as welded:} \quad A_{min} = B_{min} = C_{min} = \max(250 \text{ mm}, 8 W), \quad E_{min} = \max(150 \text{ mm}, 8 W)",
            r"C_{min} = 75 \text{ mm without reinforcement}",
            r"E_g = \max(150 \text{ mm}, 8 W)",
            r"\eta = \max \left( \frac{A_{min}}{A}, \frac{B_{min}}{B}, \frac{C_{min}}{C}, \frac{E_{min}}{E} \right)",
        ],
    },
    "mechanical/T-2204": {
        "group": "tank-shells",
        "slug": "t-2204-opening-heat-treatment",
        "featured_case": "T-2204-V1",
        "guidance": (
            "Use this when you order the shell plates with nozzles. A nozzle in a thick plate is welded into "
            "its plate in the shop, and the whole piece goes into the furnace before it is built into the "
            "tank. This is hard to add later, so check it before the plates are cut. The furnace may run "
            "cooler if it holds the heat longer."
        ),
        "formulas_latex": [
            r"\text{Flush-type: always. Groups I to IIIA: } NPS \ge 12, \; t > 25 \text{ mm. Groups IV to VI: } NPS > 2, \; t > 13 \text{ mm}",
            r"\tau = \tau_{25} \, \frac{t}{25 \text{ mm}}",
            r"\tau_{25} = \begin{cases} 1 \text{ h} & 600 \text{ to } 650 \; {}^\circ\text{C} \\ 2 \text{ h} & 570 \; {}^\circ\text{C} \\ 4 \text{ h} & 540 \; {}^\circ\text{C} \\ 10 \text{ h} & 510 \; {}^\circ\text{C} \\ 20 \text{ h} & 480 \; {}^\circ\text{C} \end{cases}",
        ],
    },
    "mechanical/T-2207": {
        "group": "tank-shells",
        "slug": "t-2207-opening-movement",
        "featured_case": "T-2207-P1",
        "guidance": (
            "Use this when a stiff pipe is connected close to the bottom of a large tank. When the tank "
            "fills, the wall bulges and the nozzle moves out and tips down. Give both values and the three "
            "stiffnesses to the pipe stress program as the end of the pipe. Connect the pipe after the water "
            "test, so that the ground has settled."
        ),
        "formulas_latex": [
            r"\beta = \frac{1.285}{\sqrt{R t}}, \quad R = \frac{D}{2}, \quad w_0 = \frac{9.8 \cdot 10^{-6} \, G H R^2}{E t} \quad (\text{N, mm})",
            r"W = W_p + W_T, \quad W_p = w_0 \left[ 1 - e^{-\beta L} \cos(\beta L) - \frac{L}{H} \right], \quad W_T = \alpha R \, \Delta T",
            r"\theta = w_0 \left\{ \frac{1}{H} - \beta e^{-\beta L} \left[ \cos(\beta L) + \sin(\beta L) \right] \right\}",
            r"K_R = c_R E d, \quad K_L = c_L E d^3, \quad K_C = c_C E d^3",
            r"W_R = \frac{F_R}{K_R} - L \tan \frac{M_L}{K_L} + W, \quad \theta_L = \frac{M_L}{K_L} - \arctan \frac{F_R}{L K_R} + \theta, \quad \theta_C = \frac{M_C}{K_C}",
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
    "mechanical/T-3006": {
        "group": "tank-bottoms",
        "slug": "t-3006-bottom-plate-layout",
        "featured_case": "T-3006-V1",
        "guidance": (
            "Use this for a first count of plates and weld metres for the bottom of a new or repaired tank. "
            "Try the plate sizes that your mill can deliver. The welds of the bottom are long, and each metre "
            "must be tested for leaks, so fewer and larger plates save work. Order the ring of thicker plates "
            "under the shell separately."
        ),
        "formulas_latex": [
            r"D_b = D + 2a, \quad n_s = \left\lceil \frac{D_b - c}{w_p - c} \right\rceil",
            r"N = \sum_i \left\lceil \frac{B_i - c}{l_p - c} \right\rceil, \quad B_i = \text{widest chord of strip } i",
            r"L_1 = \sum_{\text{seams}} \sqrt{D_b^2 - 4 y^2}, \quad L_2 = \sum_i (N_i - 1) \, w_p, \quad L = L_1 + L_2",
            r"A_b = \frac{\pi}{4} D_b^2, \quad A_l = L c, \quad m_n = \rho t_b (A_b + A_l), \quad m_p = \rho t_b N w_p l_p",
            r"h_c = \frac{s D}{2}",
        ],
    },
    "mechanical/T-3008": {
        "group": "tank-bottoms",
        "slug": "t-3008-hot-bottom-cycles",
        "featured_case": "T-3008-V1",
        "guidance": (
            "Use this for tanks that are heated again and again, for example for asphalt, sulfur or heavy "
            "fuel oil. The hot shell wants to grow and the bottom holds it back, so the corner bends each "
            "time the tank is filled and heated. If too few cycles come out, use butt-welded annular plates, "
            "a thinner annular plate or keep hot liquid in the tank."
        ),
        "formulas_latex": [
            r"a_H = \frac{58 H G}{\sqrt{D t}}, \quad a_T = \frac{26.2 \, C T \sqrt{t}}{D^{1.5}}, \quad a_b = \frac{4.8 \, B S_y t_b^2}{(D t)^{1.5}}",
            r"S = \frac{0.028 \, D^2 t_b^{0.25}}{t} \left( a_H + a_T - a_b - G \right) > 0",
            r"N = \left( \frac{9700}{K S} \right)^{2.44}, \quad \eta = \frac{N_p}{N}",
            r"K = \begin{cases} 4 & \text{fillet or lap welds} \\ 2 & \text{butt-welded annular plates, tested} \end{cases} \quad B = \begin{cases} 2 & \text{earth} \\ 4 & \text{concrete ringwall} \end{cases}",
            r"H_s = 0.3 \sqrt{D t} \quad (H_s, D \text{ in ft}, \; t \text{ in in})",
        ],
    },
    "mechanical/T-3101": {
        "group": "tank-foundations",
        "slug": "t-3101-ringwall-foundation",
        "featured_case": "T-3101-V2",
        "guidance": (
            "Use this for a first size of the concrete ring under the shell. If the wall presses harder on "
            "the ground than the fill next to it, the edge of the tank sinks more than the middle. The width "
            "for equal pressure avoids this. The fill pushes the ring outwards like water in a barrel, and "
            "the hoop bars hold it."
        ),
        "formulas_latex": [
            r"b_0 = \frac{w}{\gamma_L H / 2 - (\gamma_c - \gamma_s) h_w}, \quad \gamma = \rho g, \quad \rho_L = 1000 \, G, \quad b_u = b \text{ or } \max(b_0, 300 \text{ mm})",
            r"F_s = K \left( \gamma_L H h_w + \frac{\gamma_s h_w^2}{2} \right), \quad T_h = \frac{F_s D}{2}",
            r"A_T = \frac{T_h}{f_s}, \quad A_{min} = 0.0025 \, b_u h_w, \quad A_h = \max(A_T, A_{min}), \quad A_v = 0.0015 \, b_u \cdot 1 \text{ m}",
            r"p_w = \frac{w}{b_u} + \frac{\gamma_L H}{2} + \gamma_c h_w, \quad p_f = \gamma_L H + \gamma_s h_w",
        ],
    },
    "mechanical/T-3102": {
        "group": "tank-foundations",
        "slug": "t-3102-foundation-ground-pressure",
        "featured_case": "T-3102-V1",
        "guidance": (
            "Use this when you have the soil report and a first size of the ringwall. Check the full tank "
            "with wind for the largest pressure and the empty tank for the smallest. Run it again with the "
            "water test, since water is often heavier than the product. A large tank presses mostly through "
            "its fill, which no wider wall can change."
        ),
        "formulas_latex": [
            r"w_M = \frac{4 M}{\pi D^2}",
            r"p_w = \frac{w}{b} + \gamma_c h_w + \frac{\gamma_L H}{2}, \quad p_{max} = p_w + \frac{w_M}{b}, \quad \gamma = \rho g, \quad \rho_L = 1000 \, G",
            r"p_{min} = \frac{w}{b} + \gamma_c h_w - \frac{w_M}{b}, \quad p_f = \gamma_L H + \gamma_s h_w",
            r"\eta = \frac{\max(p_{max}, p_f)}{q_a}, \quad b_{req} = \frac{w + w_M}{q_a - \gamma_L H / 2 - \gamma_c h_w}",
        ],
    },
    "mechanical/T-3103": {
        "group": "tank-foundations",
        "slug": "t-3103-foundation-tolerances",
        "featured_case": "T-3103-V1",
        "guidance": (
            "Use this when the surveyor has measured the top of a new foundation. Do it before the first "
            "plates are laid, because an uneven ring makes the shell oval and a floating roof can then jam. "
            "Type the heights in order around the tank. For a sloping foundation add the height from the "
            "drawing at each point."
        ),
        "formulas_latex": [
            r"e_i = z_i - z_{0i}, \quad z_m = \frac{1}{n} \sum e_i, \quad s_p = \frac{\pi D}{n}",
            r"\Delta_1 = \max |e_j - e_i| \text{ for points at most } 9 \text{ m apart } (3 \text{ m without ringwall}), \quad \Delta_{1a} = 3 \text{ mm}",
            r"\Delta_2 = \max |e_i - z_m|, \quad \Delta_{2a} = 6 \text{ mm } (13 \text{ mm without ringwall})",
            r"\eta = \max \left( \frac{\Delta_1}{\Delta_{1a}}, \frac{\Delta_2}{\Delta_{2a}} \right)",
        ],
    },
    "mechanical/T-3104": {
        "group": "tank-bottoms",
        "slug": "t-3104-water-test-filling",
        "featured_case": "T-3104-V1",
        "guidance": (
            "Use this to plan the water test of a new tank. The water is the first real load on the ground, "
            "so it goes in slowly and people measure the shell at fixed points. If one side sinks faster than "
            "its neighbour, stop the pump and ask the foundation engineer. A tank can take a lot of even "
            "settlement, but little that differs over a short distance."
        ),
        "formulas_latex": [
            r"t_1 < 22 \text{ mm: } 0.46 \text{ m/h below the top course, } 0.30 \text{ m/h in it}; \quad t_1 \ge 22 \text{ mm: } 0.46, \; 0.30, \; 0.23 \text{ m/h in the lower, middle and upper third}",
            r"T_f = \sum \frac{\Delta h_i}{\min(v_i, Q / A)}, \quad T = T_f + T_h, \quad A = \frac{\pi}{4} D^2, \quad V = A H_t",
            r"n = \max \left( 8, \left\lceil \frac{\pi D}{10 \text{ m}} \right\rceil \right), \quad s_n = \frac{\pi D}{n}, \quad n_d = \max \left( 4, \left\lceil \frac{\pi D}{20 \text{ m}} \right\rceil \right)",
            r"\Delta s_a = 13 \text{ mm} \cdot \frac{s_n}{10 \text{ m}}, \quad \eta = \max \left( \frac{\Delta s}{\Delta s_a}, \frac{s}{50 \text{ mm}} \right)",
        ],
    },
    "mechanical/T-3107": {
        "group": "tank-foundations",
        "slug": "t-3107-foundation-uplift",
        "featured_case": "T-3107-V2",
        "guidance": (
            "Use this for a tank that is held down with anchors. The anchors only pass the uplift on, so "
            "something heavy has to hang on them. That is the ringwall, its footing and the soil on top. "
            "Check it with ground water if the site can flood, because concrete and soil then weigh much "
            "less."
        ),
        "formulas_latex": [
            r"W_c = \pi D \, (b h_w + b_f h_f) (\rho_c - \rho_w) \, g",
            r"W_s = \pi D \, (b_f - b) \, h_s \, (\rho_s - \rho_w) \, g, \quad \rho_w = \begin{cases} 1000 \text{ kg/m}^3 & \text{ground water} \\ 0 & \text{dry} \end{cases}",
            r"W_f = W_c + W_s, \quad W_{req} = S U, \quad \eta = \frac{W_{req}}{W_f}, \quad \Delta W = W_{req} - W_f \ge 0",
            r"u = \frac{U}{\pi D}, \quad P_p = A_b F_y",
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
    "mechanical/T-4101": {
        "group": "tank-roofs",
        "slug": "t-4101-rafter-spacing",
        "featured_case": "T-4101-V1",
        "guidance": (
            "Use this for large tanks whose roof lies on rafters, girders and columns. The thin roof plate "
            "spans from rafter to rafter. Take the load from the load combination that counts, with the "
            "weight of the plate itself. More rafters are usually cheaper than a thicker roof, as every extra "
            "millimetre adds almost 8 kg for each square metre."
        ),
        "formulas_latex": [
            r"b_s = t \sqrt{\frac{1.5 F_y}{p}}, \quad t = t_h - CA",
            r"b_{max} = \min(b_s, 2100 \text{ mm}), \quad \eta = \frac{b}{b_{max}}",
            r"t_{req} = \max \left( b \sqrt{\frac{p}{1.5 F_y}}, \; 5 \text{ mm} \right) + CA",
            r"n = \left\lceil \frac{\pi D}{b_{max}} \right\rceil",
        ],
    },
    "mechanical/T-4102": {
        "group": "tank-roofs",
        "slug": "t-4102-roof-rafter",
        "featured_case": "T-4102-V1",
        "guidance": (
            "Use this for the rafters of a large tank with columns inside. The load grows towards the shell, "
            "because the rafters spread like the spokes of a wheel. Take the size of the beam from the steel "
            "tables. The roof plates hold the top flange only against live load, so the dead load is checked "
            "with the real distance of the braces."
        ),
        "formulas_latex": [
            r"q(x) = q_1 + k x, \quad k = \frac{2 \pi (p_d + p_a)}{n}, \quad q_1 = k r_1 + m_b g, \quad L = r_2 - r_1",
            r"R_1 = \frac{q_1 L}{2} + \frac{k L^2}{6}, \quad R_2 = \frac{q_1 L}{2} + \frac{k L^2}{3}, \quad b = \frac{2 \pi r_2}{n}",
            r"M = R_1 x - \frac{q_1 x^2}{2} - \frac{k x^3}{6}, \quad x = \frac{2 R_1}{q_1 + \sqrt{q_1^2 + 2 k R_1}}, \quad M_d \text{ with } p_a = 0",
            r"M_p = F_y Z_x, \quad L_p = 1.76 \, r_y \sqrt{\frac{E}{F_y}}, \quad M_a = \frac{M_n}{1.67}, \quad M_n = \begin{cases} M_p & L_b \le L_p \\ \text{linear to } 0.7 F_y S_x & L_b \le L_r \\ F_{cr} S_x & L_b > L_r \end{cases}",
            r"\eta = \max \left( \frac{M}{M_a}, \frac{M_d}{M_{a,d}} \right)",
        ],
    },
    "mechanical/T-4103": {
        "group": "tank-roofs",
        "slug": "t-4103-roof-girder",
        "featured_case": "T-4103-V1",
        "guidance": (
            "Use this for the beams that run from column to column and carry the ends of the rafters. Take "
            "the end reactions from the rafter calculation. Rafters from both sides rest on the same girder. "
            "The column load that comes out goes into the column check, together with the weight of the "
            "column itself."
        ),
        "formulas_latex": [
            r"l = 2 R_g \sin \frac{\pi}{N}, \quad k_o = \left\lceil \frac{n_o}{N} \right\rceil, \quad k_i = \left\lceil \frac{n_i}{N} \right\rceil",
            r"W = k_o R_o + k_i R_i + m_b g l, \quad P = W",
            r"M = \frac{l}{8} \left[ k_o R_o \left( 1 + \frac{1}{k_o^2} \right) + k_i R_i \left( 1 + \frac{1}{k_i^2} \right) + m_b g l \right]",
            r"M_p = F_y Z_x, \quad L_p = 1.76 \, r_y \sqrt{\frac{E}{F_y}}, \quad M_a = \frac{M_n}{1.67}, \quad M_n = \begin{cases} M_p & L_b \le L_p \\ \text{linear to } 0.7 F_y S_x & L_b \le L_r \\ F_{cr} S_x & L_b > L_r \end{cases}",
            r"\eta = \frac{M}{M_a}",
        ],
    },
    "mechanical/T-4104": {
        "group": "tank-roofs",
        "slug": "t-4104-roof-column",
        "featured_case": "T-4104-V1",
        "guidance": (
            "Use this for the columns that stand inside a tank and hold up the roof. They are long and "
            "slender, so buckling decides and a wider pipe helps more than a thicker one. The foot rests on "
            "the bottom plate and must be free to slide. Make its base large enough for soft ground."
        ),
        "formulas_latex": [
            r"P = P_r + 7850 \, A L g",
            r"\lambda = \frac{K L}{r_c}, \quad \frac{L}{r_c} \le 180, \quad r_{min} = \frac{L}{180}",
            r"F_e = \frac{\pi^2 E}{\lambda^2}, \quad F_{cr} = \begin{cases} 0.658^{F_y / F_e} F_y & F_y / F_e \le 2.25 \\ 0.877 F_e & F_y / F_e > 2.25 \end{cases}",
            r"P_a = \frac{F_{cr} A}{1.67}, \quad \eta = \frac{P}{P_a}, \quad A_b = \frac{P}{q_a}",
        ],
    },
    "mechanical/T-4201": {
        "group": "tank-floating-roofs",
        "slug": "t-4201-pontoon-roof",
        "featured_case": "T-4201-V1",
        "guidance": (
            "Use this to size the ring of pontoons of an open floating-roof tank. Two cases decide: a "
            "cloudburst with closed drains, and a leaking deck with two leaking pontoons. In the second case "
            "the roof also tilts, and the rim goes under first on the damaged side. More and smaller "
            "compartments, or a wider ring, help most."
        ),
        "formulas_latex": [
            r"\rho = 1000 \min(G, 0.7) \text{ kg/m}^3, \quad m_w = 1000 \, \frac{\pi}{4} D^2 \cdot 0.25 \text{ m}",
            r"A_p = \pi (R^2 - R_i^2), \quad A_d = \pi R_i^2, \quad R = \frac{D_r}{2}, \quad R_i = R - w",
            r"d_{n,w} = \begin{cases} \dfrac{m}{\rho A_p} & \text{if} \le h_d \\[2ex] \dfrac{m / \rho + A_d h_d}{A_p + A_d} & \text{otherwise} \end{cases}, \quad m = m_r \text{ or } m_r + m_w",
            r"m = m_r - m_d \frac{\rho}{7850}, \quad \varphi = 2 \cdot \frac{2 \pi}{n}",
            r"A = A_p - \frac{\varphi}{2} (R^2 - R_i^2), \quad e = \frac{2}{3} \sin \frac{\varphi}{2} \cdot \frac{R^3 - R_i^3}{A}",
            r"I = \left( \frac{\pi}{4} - \frac{\varphi + \sin \varphi}{8} \right) (R^4 - R_i^4) - A e^2",
            r"d_m = \frac{m}{\rho A}, \quad \tan \theta = \frac{m e}{\rho I}, \quad d_f = d_m + (R + e) \tan \theta",
            r"\eta = \frac{\max(d_n, d_w, d_f)}{h_r}, \quad f = h_r - \max(d_n, d_w, d_f)",
        ],
    },
    "mechanical/T-4202": {
        "group": "tank-floating-roofs",
        "slug": "t-4202-double-deck-roof",
        "featured_case": "T-4202-V1",
        "guidance": (
            "Use this for double-deck roofs, common on large tanks and in places with heavy rain or snow. The "
            "full area floats, so leaking compartments hardly matter and the rain decides. Emergency drains "
            "let the water run through the roof into the product before it gets too deep. With them, enter "
            "the depth that they leave."
        ),
        "formulas_latex": [
            r"\rho = 1000 \min(G, 0.7) \text{ kg/m}^3, \quad m_w = 1000 \, \frac{\pi}{4} D^2 h_w",
            r"d_n = \frac{m_r}{\rho \pi R^2}, \quad d_w = \frac{m_r + m_w}{\rho \pi R^2}, \quad R = \frac{D_r}{2}, \quad R_i = R - w",
            r"\varphi = 2 \cdot \frac{2 \pi}{n}",
            r"A = \pi R^2 - \frac{\varphi}{2} (R^2 - R_i^2), \quad e = \frac{2}{3} \sin \frac{\varphi}{2} \cdot \frac{R^3 - R_i^3}{A}",
            r"I = \frac{\pi}{4} R^4 - \frac{\varphi + \sin \varphi}{8} (R^4 - R_i^4) - A e^2",
            r"d_m = \frac{m_r}{\rho A}, \quad \tan \theta = \frac{m_r e}{\rho I}, \quad d_f = d_m + (R + e) \tan \theta",
            r"\eta = \frac{\max(d_n, d_w, d_f)}{h_r}, \quad f = h_r - \max(d_n, d_w, d_f)",
        ],
    },
    "mechanical/T-4206": {
        "group": "tank-floating-roofs",
        "slug": "t-4206-floating-roof-drains",
        "featured_case": "T-4206-V1",
        "guidance": (
            "Use this to choose the number and size of the drain lines that run from the roof through the "
            "product to the shell. The lowest roof position gives the least head, so check that one. Add up "
            "the losses of the swing joints or the hose with care, because they are larger than the pipe "
            "friction."
        ),
        "formulas_latex": [
            r"NPS_{min} = \begin{cases} 3 & D \le 36 \text{ m} \\ 4 & D > 36 \text{ m} \end{cases}",
            r"Q_r = i_r \frac{\pi}{4} D^2",
            r"v = \sqrt{\frac{2 g h}{K}}, \quad Q_d = n \frac{\pi}{4} d_i^2 v",
            r"\eta = \frac{Q_r}{Q_d}, \quad i_d = \frac{Q_d}{\frac{\pi}{4} D^2}",
            r"h_w = \frac{\max(Q_r - Q_d, 0) \, t_s}{\frac{\pi}{4} D^2}",
        ],
    },
    "mechanical/T-4207": {
        "group": "tank-floating-roofs",
        "slug": "t-4207-floating-roof-legs",
        "featured_case": "T-4207-V1",
        "guidance": (
            "Use this for the time when the tank is empty and the roof stands on its legs. Check the high "
            "position, where people work below the roof and the legs are longest. A bottom that has settled "
            "leaves some legs in the air, so their neighbours carry more. Raise the uneven factor if you know "
            "the bottom is not flat."
        ),
        "formulas_latex": [
            r"q = \begin{cases} 1.2 \text{ kPa} & \text{external} \\ \max(P_{fe}, 0.6 \text{ kPa}) & \text{internal} \\ \max(P_{fe}, 0.24 \text{ kPa}) & \text{internal, automatic drains} \end{cases}, \quad P_2 = 2.2 \text{ kN (internal)}",
            r"W_r = m_r g, \quad P = \frac{k_u W_r}{n} + \max \left( \frac{k_u q \pi D_r^2}{4 n}, P_2 \right)",
            r"\lambda = \frac{K L}{r}, \quad r = \frac{\sqrt{d_o^2 + d_i^2}}{4}, \quad d_i = d_o - 2 t",
            r"F_e = \frac{\pi^2 E}{\lambda^2}, \quad F_{cr} = \begin{cases} 0.658^{F_y / F_e} F_y & F_y / F_e \le 2.25 \\ 0.877 F_e & F_y / F_e > 2.25 \end{cases}",
            r"P_a = \frac{F_{cr}}{1.67} \cdot \frac{\pi}{4} (d_o^2 - d_i^2), \quad \eta = \frac{P}{P_a}",
        ],
    },
    "mechanical/T-4208": {
        "group": "tank-floating-roofs",
        "slug": "t-4208-bleeder-vents",
        "featured_case": "T-4208-V1",
        "guidance": (
            "Use this for a floating roof that can come to rest on its legs. Below that level the space under "
            "the roof must breathe: air comes in while the tank empties, and air and vapour leave while it "
            "fills. Vents that are too small bend the deck or lift it. Enter the free area of the open vent "
            "from the drawing of the maker."
        ),
        "formulas_latex": [
            r"p_l = m_d g, \quad p_o = p_l \text{ if not given}",
            r"A_{in} = \frac{Q_{in}}{C_d \sqrt{2 p_o / \rho_g}}, \quad A_{out} = \frac{Q_{out}}{C_d \sqrt{2 p_u / \rho_a}}, \quad A_{req} = \max(A_{in}, A_{out})",
            r"n_{req} = \left\lceil \frac{A_{req}}{A_1} \right\rceil, \quad \eta = \frac{A_{req}}{n A_1}",
            r"\Delta p_1 = \frac{\rho_g}{2} \left( \frac{Q_{in}}{C_d n A_1} \right)^2, \quad \Delta p_2 = \frac{\rho_a}{2} \left( \frac{Q_{out}}{C_d n A_1} \right)^2",
            r"F_v = \Delta p_2 \frac{\pi}{4} D^2, \quad w = \frac{\max(Q_{in}, Q_{out})}{n A_1}",
        ],
    },
    "mechanical/T-4209": {
        "group": "tank-floating-roofs",
        "slug": "t-4209-rolling-ladder",
        "featured_case": "T-4209-V2",
        "guidance": (
            "Use this for an open tank with a floating roof. The ladder hangs from the platform and rolls on "
            "a track on the roof while the roof moves. It is steepest when the roof is low and nearly flat "
            "when the roof is high. The low position sets the length, the high one the bending and the space "
            "for the track."
        ),
        "formulas_latex": [
            r"L_{min} = \frac{h_t - h_l}{\cos 35^\circ}, \quad L = L_l \text{ or } L_{min}",
            r"x_1 = \sqrt{L^2 - (h_t - h_l)^2}, \quad x_2 = \sqrt{L^2 - (h_t - h_u)^2}, \quad \Delta x = x_2 - x_1, \quad x_a = D - 2a",
            r"\theta_1 = \arcsin \frac{x_1}{L} \ge 35^\circ, \quad \theta_2 = \arcsin \frac{x_2}{L}",
            r"M = \left( \frac{P L}{4} + \frac{m_l g L}{8} \right) \sin \theta_2, \quad R = \frac{P + m_l g}{2}",
        ],
    },
    "mechanical/T-4210": {
        "group": "tank-floating-roofs",
        "slug": "t-4210-internal-roof-buoyancy",
        "featured_case": "T-4210-V1",
        "guidance": (
            "Use this for light roofs under a fixed roof, such as aluminium decks on tubes or steel pans with "
            "pontoons. Rain does not reach them, so the rule is simple: the roof has to float with twice its "
            "weight. The friction of the seals pushes the roof down while the tank fills, so ask the seal "
            "maker for it."
        ),
        "formulas_latex": [
            r"\rho = 1000 \min(G, 0.7) \text{ kg/m}^3, \quad W_r = m_r g",
            r"B = \rho g V, \quad B_r = 2 W_r + F_s, \quad V_r = \frac{B_r}{\rho g}",
            r"B_f = \rho g (V - V_f), \quad R = B_f - W_r",
            r"\eta = \max \left( \frac{B_r}{B}, \frac{W_r}{B_f} \right)",
        ],
    },
    "mechanical/T-4211": {
        "group": "tank-floating-roofs",
        "slug": "t-4211-circulation-vents",
        "featured_case": "T-4211-V1",
        "guidance": (
            "Use this for tanks with a floating roof below a fixed roof. Vapour that passes the seal has to "
            "be blown away before it can burn, so the space above needs a draught from side to side and out "
            "at the top. Deduct the wires of the screen from the opening. They often take a third of it."
        ),
        "formulas_latex": [
            r"n_{min} = \max \left( 4, \left\lceil \frac{\pi D}{10 \text{ m}} \right\rceil \right), \quad s = \frac{\pi D}{n}",
            r"A_t = 0.06 \, D, \quad A_t \text{ in m}^2, \; D \text{ in m}",
            r"A_{req} = \max \left( \frac{A_t}{n}, \frac{0.2 \text{ m}^2}{k} \right), \quad k = \left\lfloor \frac{10 \text{ m}}{s} \right\rfloor \ge 1",
            r"A_{c,min} = 0.03 \text{ m}^2, \quad A_o = n A_v, \quad \eta = \frac{A_{req}}{A_v}",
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
    "mechanical/T-5007": {
        "group": "tank-wind",
        "slug": "t-5007-girder-walkway",
        "featured_case": "T-5007-V1",
        "guidance": (
            "Use this after the size of the wind girder is known. A wide thin ring sags under its own weight "
            "and under people, so it needs brackets below. On an open tank people often walk on this ring to "
            "reach the gauge or the ladder. Then it needs enough free width, also beside pipes and ladders."
        ),
        "formulas_latex": [
            r"\lambda_w = \frac{b_w}{t_w}, \quad \text{supports needed for } \lambda_w > 16, \quad t_0 = \frac{b_w}{16}",
            r"s_{max} = 24 \, b_f, \quad n = \left\lceil \frac{\pi D}{s_{max}} \right\rceil, \quad s = \frac{\pi D}{n}",
            r"b_n = b_w - b_0 \ge 710 \text{ mm}, \quad b_c \ge 610 \text{ mm}, \quad h_g = 1100 \text{ mm}",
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
    "mechanical/T-5105": {
        "group": "tank-wind",
        "slug": "t-5105-anchor-strap",
        "featured_case": "T-5105-V1",
        "guidance": (
            "Use this when flat straps hold the tank down instead of bolts. The straps are cast into the "
            "ringwall and welded to the shell. Weld and concrete are sized for the full yield force of the "
            "strap, so that the strap stretches before anything breaks. Run it once for each load case, with "
            "the uplift from the page on anchor loads."
        ),
        "formulas_latex": [
            r"t_b = \frac{U}{N}, \quad A_n = (t - CA)(b - CA), \quad \sigma = \frac{t_b}{A_n}, \quad \eta = \frac{\sigma}{\sigma_{all}}",
            r"\sigma_{all} = \begin{cases} 105 \text{ MPa} & \text{design pressure} \\ 140 \text{ MPa} & \text{test pressure, pressure with wind} \\ 0.8 \, F_y & \text{wind, earthquake} \\ F_y & \text{failure pressure} \end{cases}",
            r"t_{req} = \frac{t_b}{\sigma_{all} (b - CA)} + CA, \quad F_1 = F_y A_n, \quad F_2 = F_y t b",
            r"q = \frac{0.60 \, F_{EXX} \, a_w}{\sqrt{2}}, \quad L_w = \max \left( \frac{2.00 \, t_b}{q}, \frac{F_2}{0.75 \, q} \right), \quad L_s = \frac{L_w - b}{2} \ge 0",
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
    "mechanical/T-6104": {
        "group": "tank-seismic",
        "slug": "t-6104-housner-model",
        "featured_case": "T-6104-V1",
        "guidance": (
            "Use this to understand how the liquid pushes in an earthquake, or for a stiff concrete tank that "
            "no tank code covers. Part of the liquid moves with the walls, the rest sloshes slowly on top. "
            "The two need two different accelerations. For steel oil tanks take the rules of API 650 instead."
        ),
        "formulas_latex": [
            r"a = \sqrt{3} \, \frac{R}{h}, \quad b = \sqrt{\frac{27}{8}} \, \frac{h}{R}, \quad R = \frac{D}{2}, \quad m = 1000 \, G \pi R^2 h",
            r"M_0 = m \, \frac{\tanh a}{a}, \quad M_1 = m \, \frac{1}{4} \left( \frac{11}{12} \right)^2 \sqrt{\frac{27}{8}} \, \frac{R}{h} \tanh b",
            r"T_1 = \frac{2 \pi}{\omega}, \quad \omega^2 = \frac{g}{R} \sqrt{\frac{27}{8}} \tanh b",
            r"h_0 = \frac{3}{8} h, \quad h_1 = h \left[ 1 - \frac{\cosh b - 1}{b \sinh b} \right]",
            r"h_{0,t} = \frac{3}{8} h \left[ 1 + \frac{4}{3} \left( \frac{a}{\tanh a} - 1 \right) \right], \quad h_{1,t} = h \left[ 1 - \frac{\cosh b - 347/176}{b \sinh b} \right]",
            r"V = M_0 g a_0 + M_1 g a_1 \quad \text{or} \quad V = \sqrt{(M_0 g a_0)^2 + (M_1 g a_1)^2}",
        ],
    },
    "mechanical/T-7001": {
        "group": "tank-inspection",
        "slug": "t-7001-in-service-shell-thickness",
        "featured_case": "T-7001-V1",
        "guidance": (
            "Use this after a thickness survey to see which courses are still good. The allowable stress for "
            "an old tank is higher than for a new one, because the plates have already proved themselves. For "
            "steel without papers keep the default strength. Repeat it for every course and add the loss you "
            "expect until the next inspection."
        ),
        "formulas_latex": [
            r"S = \begin{cases} \min(0.80 Y, 0.429 T) & \text{two lower courses} \\ \min(0.88 Y, 0.472 T) & \text{upper courses} \end{cases}, \quad T \le 551.6 \text{ MPa}",
            r"t_c = \begin{cases} \dfrac{4.90 (H - 0.305) D G}{S E} & \text{course} \\[2ex] \dfrac{4.90 H D G}{S E} & \text{spot} \end{cases} \quad D, H \text{ in m}, \; t \text{ in mm}, \; S \text{ in MPa}",
            r"t_{min} = \max(t_c, 2.54 \text{ mm}), \quad t_{req} = t_{min} + CA, \quad t_{2,min} = 0.6 \, t_{min} + CA",
            r"\eta = \frac{t_{req}}{t_1}, \quad \Delta t = t_1 - t_{req}",
        ],
    },
    "mechanical/T-7002": {
        "group": "tank-inspection",
        "slug": "t-7002-corroded-area",
        "featured_case": "T-7002-V1",
        "guidance": (
            "Use this when only a part of a course is corroded. A short thin strip gets help from the thicker "
            "plate above and below, so the average over the critical length counts. Take the readings with "
            "the thinnest point first, find the length, then measure at least five points along the worst "
            "vertical line."
        ),
        "formulas_latex": [
            r"L = 3.7 \sqrt{D t_2} \le 40 \text{ in}, \quad D \text{ in ft}, \; t_2 \text{ in in}",
            r"t_1 = \frac{1}{n} \sum t_i, \quad n \ge 5",
            r"t_{min} = \max \left( \frac{4.90 H D G}{S E}, \; 2.54 \text{ mm} \right), \quad D, H \text{ in m}, \; t \text{ in mm}, \; S \text{ in MPa}",
            r"S = \begin{cases} \min(0.80 Y, 0.429 T) & \text{two lower courses} \\ \min(0.88 Y, 0.472 T) & \text{upper courses} \end{cases}, \quad T \le 551.6 \text{ MPa}",
            r"t_{1,min} = t_{min} + CA, \quad t_{2,min} = 0.6 \, t_{min} + CA, \quad \eta = \max \left( \frac{t_{1,min}}{t_1}, \frac{t_{2,min}}{t_2} \right)",
            r"t_{p,min} = 0.5 \, t_{min}, \quad d_s \le 51 \text{ mm within } 203 \text{ mm}",
        ],
    },
    "mechanical/T-7003": {
        "group": "tank-inspection",
        "slug": "t-7003-in-service-level",
        "featured_case": "T-7003-V1",
        "guidance": (
            "Use this to find how full an old tank may be. Lowering the level is often the quickest way to "
            "keep a corroded tank in service until the repair. The water test level can be lower than the "
            "product level for light products, so look at both before you plan a test."
        ),
        "formulas_latex": [
            r"H_S = \min_i \left( z_i + 0.305 + \frac{S_i E (t_i - CA)}{4.90 D G} \right), \quad D, H \text{ in m}, \; t \text{ in mm}, \; S \text{ in MPa}",
            r"H_{max} = \min(H_S, H_d), \quad \Delta h = H_d - H_{max}, \quad \eta = \frac{H_d}{H_S}",
            r"H_t = \min \left[ \min_i \left( z_i + 0.305 + \frac{S_{ti} E t_i}{4.90 D} \right), \sum W_i \right]",
            r"S_i = \begin{cases} \min(0.80 Y, 0.429 T) & i \le 2 \\ \min(0.88 Y, 0.472 T) & i > 2 \end{cases}, \quad T \le 551.6 \text{ MPa}",
            r"S_{ti} = \begin{cases} \min(0.88 Y, 0.472 T) & i \le 2 \\ \min(0.90 Y, 0.519 T) & i > 2 \end{cases}",
        ],
    },
    "mechanical/T-7004": {
        "group": "tank-inspection",
        "slug": "t-7004-shell-inspection-interval",
        "featured_case": "T-7004-V1",
        "guidance": (
            "Use this to plan the next visit of the inspector. The external inspection may take place after a "
            "quarter of the remaining life, the thickness measurement after half of it, so there is always a "
            "second chance to see the plate before it is used up. Compare readings from the same spots only."
        ),
        "formulas_latex": [
            r"N = \frac{t_p - t_m}{a} \quad \text{or the given } N_g",
            r"RCA = t_m - t_{min}, \quad RL = \frac{RCA}{N}",
            r"T_v = \min \left( 5 \text{ years}, \frac{RCA}{4 N} \right)",
            r"T_u = \begin{cases} \min \left( 15 \text{ years}, \dfrac{RCA}{2 N} \right) & N \text{ known} \\ 5 \text{ years} & N \text{ not known} \end{cases}",
        ],
    },
    "mechanical/T-7005": {
        "group": "tank-inspection",
        "slug": "t-7005-bottom-inspection-interval",
        "featured_case": "T-7005-V1",
        "guidance": (
            "Use this after a floor scan. Most leaks of storage tanks start in the bottom, and the attack "
            "from the soil side cannot be seen. Cathodic protection and a lining slow the loss and give the "
            "longest interval of 20 years. If the result is too short, patch the deepest spots and calculate "
            "again with the new thickness."
        ),
        "formulas_latex": [
            r"MRT = \min(RT_{bc}, RT_{ip}) - O_r (StP_r + UP_r)",
            r"UP_r = \frac{t_o - RT_{bc}}{a}, \quad r = StP_r + UP_r",
            r"MRT_{min} = \begin{cases} 2.54 \text{ mm} & \text{no leak protection} \\ 1.27 \text{ mm} & \text{leak detection with containment, or reinforced lining} \end{cases}",
            r"O_{max} = \min \left( 20 \text{ years}, \frac{\min(RT_{bc}, RT_{ip}) - MRT_{min}}{r} \right), \quad RT_{req} = MRT_{min} + O_r \, r",
            r"t_{cz} = \max \left[ \min(0.5 \, t_b, 0.5 \, t_{min}), \; 2.54 \text{ mm} \right]",
        ],
    },
    "mechanical/T-7006": {
        "group": "tank-inspection",
        "slug": "t-7006-in-service-annular-plate",
        "featured_case": "T-7006-V1",
        "guidance": (
            "Use this for tanks with a ring of thicker plates under the shell. This ring bends when the tank "
            "is filled, so it needs more thickness than the rest of the bottom. Run the calculation once with "
            "any table value to get the row and column, read Table 4-4 of the standard there, and run it "
            "again."
        ),
        "formulas_latex": [
            r"\sigma = \frac{2.34 D (H - 1)}{t}, \quad D, H \text{ in ft}, \; t \text{ in in}, \; \sigma \text{ in lbf/in}^2",
            r"i: t \le 19.05, \; 25.4, \; 31.75, \; 38.1 \text{ mm or more}, \quad j: \sigma < 167.5, \; 186.2, \; 204.8, \; 223.4 \text{ MPa}",
            r"t_{req} = t_T + CA, \quad \eta = \frac{t_{req}}{t_a}",
            r"c \ge 9.5 \text{ mm}, \quad t_e \ge 2.54 \text{ mm}",
        ],
    },
    "mechanical/T-7007": {
        "group": "tank-inspection",
        "slug": "t-7007-brittle-fracture",
        "featured_case": "T-7007-V1",
        "guidance": (
            "Use this before an old tank gets a colder or a heavier product, or before the first winter after "
            "a change. Tanks have broken in one instant at the first cold fill. A tank that has already been "
            "full on the coldest day, or that has passed a water test, is much less at risk than an unproven "
            "one."
        ),
        "formulas_latex": [
            r"\sigma = \frac{4.90 H D G}{t}, \quad D, H \text{ in m}, \; t \text{ in mm}, \; \sigma \text{ in MPa}",
            r"k = 1 \text{ if one holds: } \text{API 650 (1)}, \; \text{water test (3)}, \; t_o \le 12.7 \text{ mm (4)}, \; T_m \ge 15.6 \, ^\circ\text{C (5)}, \; \sigma < 48.3 \text{ MPa (6)}, \; T_m \ge T_x \text{ (7)}, \; \text{full in the cold (8)}",
            r"T_x(12.7 \text{ mm}) = -1.1 \, ^\circ\text{C}, \quad T_x(17.8 \text{ mm}) = 9.4 \, ^\circ\text{C}, \quad T_x(t_o \ge 22.4 \text{ mm}) = 15.6 \, ^\circ\text{C}",
            r"H_7 = \frac{48.3 \, t}{4.90 D G}",
        ],
    },
    "mechanical/T-7008": {
        "group": "tank-inspection",
        "slug": "t-7008-hydrotest-after-repair",
        "featured_case": "T-7008-V2",
        "guidance": (
            "Use this when you plan a repair, because a water test costs time and leaves dirty water to "
            "treat. Small patches and small nozzles need no test. For larger work the steel, the welds and "
            "the papers decide. If the old steel has no proof of toughness, a repair high up on the shell can "
            "still pass by its low stress."
        ),
        "formulas_latex": [
            r"m = 1: \text{ rebuilding}; \; a > 305 \text{ mm for openings, plates, welds}; \; a \le 305 \text{ mm from the shell for bottom openings}; \; \text{edge of the bottom}; \; \text{jacking}",
            r"\sigma = \frac{4.90 H D G}{t}, \quad D, H \text{ in m}, \; t \text{ in mm}, \; \sigma \text{ in MPa}",
            r"c = \begin{cases} 1 & \text{steel to API 650} \\ 2 & t \le 12.7 \text{ mm or } T_m \ge T_x \text{ (Figure 5-2)} \\ 3 & \sigma \le 48.3 \text{ MPa} \\ 0 & \text{otherwise} \end{cases}",
            r"k = 1 \text{ if } m = 1 \text{ and not (approved, rules met, } c \ge 1 \text{)}, \text{ always after rebuilding}",
        ],
    },
    "mechanical/T-7009": {
        "group": "tank-inspection",
        "slug": "t-7009-hot-tap",
        "featured_case": "T-7009-V1",
        "guidance": (
            "Use this before you weld a new nozzle on a tank that stays full. The liquid behind the plate "
            "carries the welding heat away, so there has to be some of it above the nozzle, but not so much "
            "that a cold, brittle shell is highly loaded. Measure the plate at four places around the nozzle "
            "first."
        ),
        "formulas_latex": [
            r"t_{min} = \begin{cases} 4.76 \text{ mm} & NPS \le 6 \\ 6.35 \text{ mm} & NPS \le 8 \\ 9.53 \text{ mm} & NPS \le 14 \\ 12.7 \text{ mm} & NPS \le 18 \end{cases}",
            r"s_{min} = \sqrt{R t}, \quad R = \frac{D}{2}",
            r"\sigma = \frac{4.90 H D G}{t}, \quad D, H \text{ in m}, \; t \text{ in mm}, \; \sigma \text{ in MPa}, \quad H \ge 0.914 \text{ m}",
            r"\text{unknown steel}, \; t > 12.7 \text{ mm}, \; T_m < T_x: \quad NPS \le 4, \quad H < H_7 = \frac{48.3 \, t}{4.90 D G}",
            r"p_t = 1.5 \, G \rho_w g H, \quad \rho_w = 1000 \text{ kg/m}^3",
        ],
    },
    "mechanical/T-7010": {
        "group": "tank-inspection",
        "slug": "t-7010-shell-tolerances",
        "featured_case": "T-7010-V1",
        "guidance": (
            "Use this to judge the survey of a tank that was moved and built up again. A floating roof only "
            "seals well in a round and upright shell. Peaks and bands at the welds bend at every filling and "
            "can crack in time. For old tanks in service take the limits as a warning, not as a reason to "
            "scrap."
        ),
        "formulas_latex": [
            r"e_{p,max} = \min \left( \frac{H_s}{100}, \; 127 \text{ mm} \right)",
            r"e_{r,max} = \begin{cases} 12.7 \text{ mm} & D < 12.2 \text{ m} \\ 19.05 \text{ mm} & D < 45.7 \text{ m} \\ 25.4 \text{ mm} & D < 76.2 \text{ m} \\ 31.75 \text{ mm} & D \ge 76.2 \text{ m} \end{cases}, \quad \times 3 \text{ for } h_r > 0.305 \text{ m}",
            r"e_{v,max} = 12.7 \text{ mm}, \quad e_{h,max} = 25.4 \text{ mm}",
            r"\eta = \max \frac{e}{e_{max}}",
        ],
    },
    "mechanical/T-8101": {
        "group": "tank-heat",
        "slug": "t-8101-fixed-roof-losses",
        "featured_case": "T-8101-V1",
        "guidance": (
            "Use this for the yearly emission report of a tank with a fixed roof, or to see what a lighter "
            "paint, a higher vent setting or a floating roof would save. The air space warms up by day and "
            "pushes vapour out; each filling pushes out as much gas as liquid comes in. For gasoline and "
            "crude oil, give the Reid vapour pressure and the molar mass of the vapour."
        ),
        "formulas_latex": [
            r"L_T = L_S + L_W, \quad L_S = 365 \, V_V W_V K_E K_S, \quad L_W = Q K_N K_P W_V K_B",
            r"\begin{gathered} V_V = \frac{\pi}{4} D^2 H_{VO}, \quad H_{VO} = H_S - H_L + H_{RO} \\ H_{RO} = \frac{S_R D}{6} \text{ (cone)}, \quad H_{RO} = H_R \left[ \frac{1}{2} + \frac{1}{6} \left( \frac{2 H_R}{D} \right)^2 \right], \; H_R = R_R - \sqrt{R_R^2 - \frac{D^2}{4}} \text{ (dome)} \end{gathered}",
            r"\text{horizontal: } D \to \sqrt{\frac{4 L D}{\pi}}, \quad H_{VO} = \frac{\pi}{8} D",
            r"W_V = \frac{M_V P_{VA}}{R T_V}, \quad K_S = \frac{1}{1 + 0.053 \, P_{VA} H_{VO}} \quad (P \text{ in psi}, \; H \text{ in ft})",
            r"K_E = \frac{\Delta T_V}{T_{LA}} + \frac{P_{VX} - P_{VN} - P_{BP} - P_{BV}}{P_A - P_{VA}}, \quad 0 \le K_E \le 1",
            r"N = \frac{Q}{\frac{\pi}{4} D^2 (H_{LX} - H_{LN})}, \quad K_N = \begin{cases} 1 & N \le 36 \\ \dfrac{180 + N}{6 N} & N > 36 \end{cases}",
            r"K_B = \frac{(P_I + P_A) / K_N - P_{VA}}{P_{BP} + P_A - P_{VA}} \text{ if } P_{BP} > 0.03 \text{ psi and } K_N \frac{P_{BP} + P_A}{P_I + P_A} > 1, \text{ else } 1",
        ],
    },
    "mechanical/T-8102": {
        "group": "tank-heat",
        "slug": "t-8102-floating-roof-losses",
        "featured_case": "T-8102-P2",
        "guidance": (
            "Use this for the yearly emission report of a tank with a floating roof, and to see which part "
            "loses most. Take the factors of the rim seal from Table 7.1-8 and those of the deck fittings "
            "from Table 7.1-12 of AP-42, which is free to read. In tanks with an internal roof the fittings "
            "often lose far more than the seal. Slotted guide poles and ladder wells are the first places to "
            "improve."
        ),
        "formulas_latex": [
            r"L_T = L_S + L_W, \quad L_S = L_R + L_F + L_D",
            r"P^* = \frac{P_{VA} / P_A}{\left( 1 + \sqrt{1 - P_{VA} / P_A} \right)^2}",
            r"L_R = \left( K_{Ra} + K_{Rb} v^n \right) D P^* M_V K_C, \quad v = 0 \text{ for an internal roof}",
            r"L_F = F_F P^* M_V K_C, \quad F_F = \sum N_F \left[ K_{Fa} + K_{Fb} (0.7 v)^m \right]",
            r"L_D = K_D S_D D^2 P^* M_V K_C, \quad K_D = \begin{cases} 0.14 & \text{bolted} \\ 0 & \text{welded} \end{cases}",
            r"L_W = \frac{0.943 \, Q C_S W_L}{D} \left( 1 + \frac{N_C F_C}{D} \right)",
        ],
    },
    "mechanical/T-8103": {
        "group": "tank-heat",
        "slug": "t-8103-true-vapour-pressure",
        "featured_case": "T-8103-V1",
        "guidance": (
            "Use this before any calculation of evaporation, and to check if a stock may go into an open "
            "tank. The Reid vapour pressure is a laboratory value at 37.8 °C with a fixed air space, so the "
            "true pressure in the tank differs. Give a pressure limit to get the temperature at which the "
            "stock reaches it. For chemicals, take Antoine constants for log10, mm Hg and °C."
        ),
        "formulas_latex": [
            r"P = \exp \left( A - \frac{B}{T} \right) \quad (P \text{ in psi}, \; T \text{ and } B \text{ in °R})",
            r"\begin{gathered} \text{refined stock: } A = 15.64 - 1.854 \sqrt{S} - \left( 0.8741 - 0.3280 \sqrt{S} \right) \ln RVP \\ B = 8742 - 1042 \sqrt{S} - \left( 1049 - 179.4 \sqrt{S} \right) \ln RVP \end{gathered}",
            r"\text{crude oil: } A = 12.82 - 0.9672 \ln RVP, \quad B = 7261 - 1216 \ln RVP",
            r"\text{chemicals: } P = \sum x_i \, 10^{A_i - B_i / (T + C_i)}, \quad x_i = \frac{w_i / M_i}{\sum w_j / M_j}",
            r"M_V = \frac{\sum x_i P_i M_i}{P}",
        ],
    },
    "mechanical/T-8104": {
        "group": "tank-heat",
        "slug": "t-8104-tank-temperatures",
        "featured_case": "T-8104-P1",
        "guidance": (
            "Use this to see how much sun and paint warm a tank, and for the temperatures that the loss "
            "calculations need. Dark or dirty paint takes up more sun, which warms the liquid surface and "
            "widens the daily swing of the vapour. Weather data for a year or for one month both work. Give "
            "the bulk temperature if the liquid arrives warm or the tank is heated."
        ),
        "formulas_latex": [
            r"T_{AA} = \frac{T_{AX} + T_{AN}}{2}, \quad r = \frac{H_S}{D}, \quad T_B = T_{AA} + 0.003 \, \alpha_S I \text{ if not given}",
            r"T_{LA} = \left( \frac{1}{2} - \frac{0.8}{k} \right) T_{AA} + \left( \frac{1}{2} + \frac{0.8}{k} \right) T_B + \frac{0.021 \, \alpha_R I + 0.013 \, r \alpha_S I}{k}, \quad k = 4.4 r + 3.8",
            r"T_V = \frac{(2.2 r + 1.1) T_{AA} + 0.8 \, T_B + 0.021 \, \alpha_R I + 0.013 \, r \alpha_S I}{2.2 r + 1.9}",
            r"\begin{gathered} \Delta T_V = \left( 1 - \frac{0.8}{2.2 r + 1.9} \right) (T_{AX} - T_{AN}) + \frac{0.042 \, \alpha_R I + 0.026 \, r \alpha_S I}{2.2 r + 1.9} \\ T_{LX}, T_{LN} = T_{LA} \pm 0.25 \, \Delta T_V \end{gathered}",
            r"\begin{gathered} \text{insulated shell: } T_{LA} = 0.3 \, T_{AA} + 0.7 \, T_B + 0.005 \, \alpha_R I \\ T_V = 0.6 \, T_{AA} + 0.4 \, T_B + 0.01 \, \alpha_R I, \quad \Delta T_V = 0.6 (T_{AX} - T_{AN}) + 0.02 \, \alpha_R I \end{gathered}",
            r"\text{internal roof: } T_{LA} = \frac{(2.86 r + 1.43) T_{AA} + (3.52 r + 3.79) T_B + 0.027 \, \alpha_R I + 0.017 \, r \alpha_S I}{6.38 r + 5.22}",
            r"\begin{gathered} \text{pontoon roof: } T_{LA} = 0.7 \, T_{AA} + 0.3 \, T_B + 0.008 \, \alpha_R I \\ T_B = T_{AA} + \frac{0.71 \, \alpha_R I + 0.485 \, r \alpha_S I}{170 r + 57} \end{gathered}",
            r"\begin{gathered} \text{double deck: } T_{LA} = 0.3 \, T_{AA} + 0.7 \, T_B + 0.009 \, \alpha_R I \\ T_B = T_{AA} + \frac{0.39 \, \alpha_R I + 0.485 \, r \alpha_S I}{170 r + 45} \end{gathered}",
        ],
    },
    "mechanical/T-8201": {
        "group": "tank-yards",
        "slug": "t-8201-dike-volume",
        "featured_case": "T-8201-V2",
        "guidance": (
            "Use this when you lay out a tank yard. The dike must hold everything that can run out of the "
            "largest tank. The other tanks take up space inside, so their footprint is deducted. If the wall "
            "gets too high, make the yard larger. Leave some height free for rain, and check your local fire "
            "code, which can ask for more."
        ),
        "formulas_latex": [
            r"V_{req} = f \max(V_i), \quad h = H - h_f",
            r"V_g = L B h + s (L + B) h^2 + \frac{4}{3} s^2 h^3",
            r"V_d = h \sum \frac{\pi}{4} d_i^2 \quad (\text{all tanks but the largest; all tanks for boilover crude})",
            r"V_n = V_g - V_d, \quad \eta = \frac{V_{req}}{V_n}, \quad H_{min} = h_f + h \text{ for } V_n = V_{req}",
            r"F_w = \frac{1000 \, G \, g H^2}{2}",
        ],
    },
    "mechanical/T-8202": {
        "group": "tank-yards",
        "slug": "t-8202-tank-spacing",
        "featured_case": "T-8202-V1",
        "guidance": (
            "Use this for a first layout of tanks for fuel, solvents or crude oil. Measure from shell to "
            "shell, not from the centres. A larger distance slows the spread of a fire and leaves room for "
            "the fire crew. Many countries have their own fire code with other distances, so use this page "
            "only where the rule of the United States applies."
        ),
        "formulas_latex": [
            r"s_1 = 3 \text{ ft} = 0.914 \text{ m}",
            r"s_2 = \begin{cases} (D_1 + D_2) / 6 & \text{stable liquid} \\ (D_1 + D_2) / 2 & \text{unstable liquid} \\ 0 & \text{crude oil production} \end{cases}",
            r"s_3 = \frac{D_{min}}{2} \text{ for } D_{min} < \frac{D_{max}}{2}",
            r"s_{req} = \max(s_1, s_2, s_3), \quad e = s_{req} + \frac{D_1 + D_2}{2}, \quad \eta = \frac{s_{req}}{s}",
        ],
    },
    "mechanical/T-9001": {
        "group": "tank-shop-built",
        "slug": "t-9001-horizontal-steel-tank",
        "featured_case": "T-9001-V1",
        "guidance": (
            "Use this for a fuel or oil tank that lies on saddles above ground. The steel is much thicker "
            "than the liquid needs, because the tank must survive transport, rust and dents. Both volume and "
            "diameter set the plate. Take the wetted area to the page on venting to size the fire vent."
        ),
        "formulas_latex": [
            r"V = \frac{\pi}{4} D^2 L, \quad 1 \le \lambda = \frac{L}{D} \le 6",
            r"t_n \, (t_{min}) = \begin{cases} 2.67 \, (2.36) \text{ mm} & 550 \text{ gal}, \; 48 \text{ in} \\ 3.43 \, (3.12) \text{ mm} & 1100 \text{ gal}, \; 64 \text{ in} \\ 4.55 \, (4.24) \text{ mm} & 9000 \text{ gal}, \; 76 \text{ in} \\ 6.35 \, (6.10) \text{ mm} & 35\,000 \text{ gal}, \; 144 \text{ in} \\ 9.53 \, (9.27) \text{ mm} & 50\,000 \text{ gal}, \; 144 \text{ in} \end{cases}",
            r"p = 1000 \, G g D, \quad \sigma = \frac{p D}{2 \, t_{min}}",
            r"A = \pi D L + \frac{\pi}{2} D^2, \quad A_w = 0.75 \, A, \quad m = \rho A t_n",
            r"\eta = \frac{t_{min}}{t}",
        ],
    },
    "mechanical/T-9002": {
        "group": "tank-shop-built",
        "slug": "t-9002-buried-tank-flotation",
        "featured_case": "T-9002-V1",
        "guidance": (
            "Use this for a tank in the ground where the ground water can rise or the pit can flood. An empty "
            "tank then floats like a boat and can break through the surface. Earth, a slab and concrete "
            "blocks with straps hold it down. Check the worst case: tank empty and water up to the surface."
        ),
        "formulas_latex": [
            r"V = \frac{\pi}{4} D^2 L, \quad F_b = 1000 \, g V_{wet}",
            r"W_e = g \left[ \rho_d V_1 + (\rho_w - 1000) V_2 \right], \quad V_1 + V_2 = D L \left( h_e + \frac{D}{2} \right) - \frac{\pi}{8} D^2 L",
            r"W_s = \rho_c g D L h_s, \quad W_c = (\rho_c - 1000) \, g V_c, \quad W = m_t g + W_e + W_s + W_c",
            r"S_f = \frac{W}{F_b}, \quad \eta = \frac{S F_b}{W}, \quad \Delta V = \frac{S F_b - W}{(\rho_c - 1000) \, g} \ge 0",
            r"T = \frac{S F_b - m_t g - W_e - W_s}{2 n} \ge 0",
        ],
    },
    "mechanical/T-9003": {
        "group": "tank-shop-built",
        "slug": "t-9003-small-vertical-tank",
        "featured_case": "T-9003-V1",
        "guidance": (
            "Use this for a small standing tank that comes finished from a shop. Up to 1100 gallons one thin "
            "sheet does for all parts. Larger tanks need thicker steel, most of all in the bottom and low in "
            "a tall shell. Set the roof slope with care: a thin roof needs exactly 2 in 12. Large tanks built "
            "on site follow API 650 instead."
        ),
        "formulas_latex": [
            r"V = \frac{\pi}{4} D^2 H \le 1100 \text{ gal}: \quad t_1 = t_2 = t_b = t_t = 2.67 \text{ mm}",
            r"V > 1100 \text{ gal}: \quad t_2 = 4.55, \; t_b = 6.35, \; t_t = 3.43 \text{ mm}, \quad t_1 = \begin{cases} t_2 & H \le 25 \text{ ft} \\ 6.35 \text{ mm over } h_1 = H - 25 \text{ ft} & H > 25 \text{ ft} \end{cases}",
            r"s = \frac{2 h_r}{D} = \frac{1}{6} \text{ below 7 gage}, \quad \frac{1}{12} \le s \le \frac{1}{6} \text{ from 7 gage}",
            r"p = 1000 \, G g H, \quad \sigma = \frac{p D}{2 \, t_{min}}, \quad A_w = \pi D \min(H, 30 \text{ ft})",
            r"m = \rho \left[ \pi D \left( h_1 t_1 + (H - h_1) t_2 \right) + \frac{\pi}{4} D^2 t_b + \frac{\pi D}{2} \sqrt{\frac{D^2}{4} + h_r^2} \; t_t \right]",
        ],
    },
    "mechanical/T-9102": {
        "group": "tank-shells",
        "slug": "t-9102-api620-compression",
        "featured_case": "T-9102-V2",
        "guidance": (
            "Use this for tanks with some gas pressure and curved walls, where one part of the wall is pushed "
            "together. This happens at the knuckle of the roof or in a shell under its own weight. A thin "
            "wall buckles long before the steel yields. Get the two forces per length from the membrane "
            "forces of the wall first."
        ),
        "formulas_latex": [
            r"s_i = \frac{T_i}{t - c}, \quad \rho = \frac{t - c}{R}, \quad R = R_2 \text{ along the meridian}, \; R_1 \text{ around the tank}",
            r"S_{cs} = \begin{cases} 1\,800\,000 \, \rho \text{ psi} & \rho < 0.00667 \\ 10\,150 + 277\,400 \, \rho \text{ psi} & \rho \le 0.0175 \\ 15\,000 \text{ psi} & \rho > 0.0175 \end{cases}",
            r"\frac{s_l + 0.8 s_s}{S_{cs}} \le 1, \quad \frac{1.8 s_s}{S_{cs}} \le 1 \quad (\text{compression in both directions})",
            r"M = \frac{s_c}{15\,000 \text{ psi}}, \quad N = \frac{s_t}{S_{ts}}, \quad N^2 + M N + M^2 = 1 \quad (\text{tension and compression})",
            r"S_{ca} = \min(S_{cs}, \; M(N) \cdot 15\,000 \text{ psi}), \quad S_{ta} = \min(N(M), E) \, S_{ts}",
        ],
    },
    "mechanical/T-9103": {
        "group": "tank-heat",
        "slug": "t-9103-cold-tank-boil-off",
        "featured_case": "T-9103-V1",
        "guidance": (
            "Use this for a first size of the insulation of a tank for LNG, ammonia, ethylene or liquid "
            "nitrogen, and for the gas that the compressor must take away. Heat always leaks in, and all of "
            "it boils liquid. Compare the three parts: a wide tank gets most heat through roof and bottom. "
            "Add heat from pumps and cold bridges as extra heat."
        ),
        "formulas_latex": [
            r"Q_w = \frac{2 \pi k_w H_s (T_w - T_L)}{\ln (1 + 2 s_w / D)}",
            r"Q_r = k_r \frac{\pi}{4} D^2 \frac{T_r - T_L}{s_r}, \quad Q_b = k_b \frac{\pi}{4} D^2 \frac{T_b - T_L}{s_b}",
            r"Q = Q_w + Q_r + Q_b + Q_x, \quad m_v = \frac{Q}{r}, \quad m_L = 1000 \, G \frac{\pi}{4} D^2 H_L",
            r"b = \frac{24 \text{ h} \cdot m_v}{m_L}, \quad b(f s_w, f s_r, f s_b) = b_t",
        ],
    },
    "mechanical/T-9105": {
        "group": "tank-shells",
        "slug": "t-9105-sphere-zones",
        "featured_case": "T-9105-V1",
        "guidance": (
            "Use this for a sphere that stores propane, butane or another liquefied gas. The gas presses "
            "everywhere the same, and the liquid adds pressure below its level. So each ring of plates can "
            "have its own thickness. Run it a second time for the water test, because water weighs about "
            "twice as much as propane."
        ),
        "formulas_latex": [
            r"z_i = \frac{D}{2} (1 + \cos \theta_i), \quad P_i = P_0 + 1000 \, G g \, (h_L - z_i), \quad h_L - z_i \ge 0",
            r"t_i = \frac{P_i R}{2 S E - 0.2 P_i} + CA, \quad R = \frac{D}{2} + CA",
            r"A_i = \frac{\pi D^2}{2} (\cos \theta_{i-1} - \cos \theta_i), \quad m_s = \sum \rho A_i t_i",
            r"V = \frac{\pi D^3}{6}, \quad V_L = \frac{\pi h_L^2}{3} \left( \frac{3 D}{2} - h_L \right), \quad \varphi = \frac{V_L}{V}, \quad m_L = 1000 \, G V_L",
        ],
    },
    "mechanical/T-9301": {
        "group": "silos",
        "slug": "t-9301-janssen-silo-pressure",
        "featured_case": "T-9301-V1",
        "guidance": (
            "Use this for round steel silos with grain, plastic pellets or powder. The material hangs partly "
            "on the wall by friction, so the side pressure stops growing with depth. While the silo empties, "
            "the wall gets more side pressure than while it fills. The friction also pushes the wall down, so "
            "check it against buckling."
        ),
        "formulas_latex": [
            r"R = \frac{D}{4}, \quad \mu = \tan \delta, \quad \frac{\delta}{\varphi} = 0.75 \,|\, 0.6 \text{ granular}, \; 1 \,|\, 1 \text{ powder}, \; 0.75 \,|\, 0.75 \text{ flour}, \quad \lambda = 0.5 \,|\, 1.0 \text{ granular}, \; 0.5 \,|\, 0.7 \text{ others} \quad (\text{filling} \,|\, \text{emptying})",
            r"Z_{0f} = \frac{R}{\mu_f \lambda_f}, \quad Z_{0e} = \frac{R}{\mu_e \lambda_e}",
            r"P_{h,f} = \frac{W g R}{\mu_f} \left( 1 - e^{-z / Z_{0f}} \right), \quad P_{h,e} = \frac{W g R}{\mu_e} \left( 1 - e^{-z / Z_{0e}} \right), \quad P_h = \max(P_{h,f}, P_{h,e})",
            r"P_v = \frac{W g R}{\mu_f \lambda_f} \left( 1 - e^{-z / Z_{0f}} \right), \quad P_w = W g R \left( 1 - e^{-z / Z_0} \right)",
            r"N_w = W g R \left[ z - Z_0 \left( 1 - e^{-z / Z_0} \right) \right], \quad N_h = \frac{P_h D}{2}",
            r"F_b = \begin{cases} G_t & h / D \le 2 \\ P_v(h) \, \frac{\pi}{4} D^2 & h / D > 2 \end{cases}, \quad G_t = W g h \, \frac{\pi}{4} D^2",
        ],
    },
    "mechanical/T-9303": {
        "group": "silos",
        "slug": "t-9303-hopper-pressure",
        "featured_case": "T-9303-V1",
        "guidance": (
            "Use this for the cone or pyramid below a silo. Take the vertical pressure at the top of the "
            "hopper from the page on silo walls. Filling loads the bottom of the hopper most, emptying loads "
            "its top edge most, so check both. Smooth and steep walls carry the whole friction; a shallow "
            "hopper mobilizes only a part of it."
        ),
        "formulas_latex": [
            r"\text{steep if } \tan \beta < \frac{1 - K}{2 \mu_h} = \tan \beta_l, \quad \mu_{eff} = \begin{cases} \mu_h & \text{steep} \\ \dfrac{1 - K}{2 \tan \beta} & \text{shallow} \end{cases}",
            r"p_v = \frac{\gamma h_h}{n - 1} \left[ \frac{x}{h_h} - \left( \frac{x}{h_h} \right)^n \right] + p_{vft} \left( \frac{x}{h_h} \right)^n, \quad \gamma = \rho g, \quad p_{vft} = C_b p_{vf}",
            r"F_f = 1 - \frac{0.2}{1 + \tan \beta / \mu_{eff}}, \quad n_f = 1.6 \, \mu_{eff} \cot \beta, \quad p_{nf} = F_f p_{v,f}, \quad p_{tf} = \mu_{eff} p_{nf}",
            r"F_e = \frac{1 + \sin \varphi_i \cos \varepsilon}{1 - \sin \varphi_i \cos (2 \beta + \varepsilon)}, \quad \varepsilon = \varphi_w + \arcsin \frac{\sin \varphi_w}{\sin \varphi_i}, \quad \varphi_w = \arctan \mu_h",
            r"n_e = 2 (F_e \mu_h \cot \beta + F_e) - 2, \quad p_{ne} = F_e p_{v,e}, \quad p_{te} = \mu_h p_{ne}",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
TANK_SYMBOLS = {
    "A_in": r"A_{in}",
    "A_max": r"A_{max}",
    "A_min": r"A_{min}",
    "A_out": r"A_{out}",
    "A_req": r"A_{req}",
    "A_s/A": r"A_s / A",
    "A_st": r"A_{st}",
    "B_min": r"B_{min}",
    "C_max": r"C_{max}",
    "C_min": r"C_{min}",
    "C_net": r"C_{net}",
    "D_LR": r"D_{LR}",
    "D_LS": r"D_{LS}",
    "D_max": r"D_{max}",
    "E_min": r"E_{min}",
    "F_EXX": r"F_{EXX}",
    "F_by": r"F_{by}",
    "F_cr": r"F_{cr}",
    "F_ty": r"F_{ty}",
    "F_yT": r"F_{yT}",
    "G_out": r"G_{out}",
    "G·H·D²/t²": r"G H D^2 / t_s^2",
    "H/D": r"H / D",
    "H_13": r"H_{13}",
    "H_LN": r"H_{LN}",
    "H_LX": r"H_{LX}",
    "H_TS": r"H_{TS}",
    "H_VO": r"H_{VO}",
    "H_hh": r"H_{hh}",
    "H_in": r"H_{in}",
    "H_max": r"H_{max}",
    "H_min": r"H_{min}",
    "H_out": r"H_{out}",
    "H_safe": r"H_{safe}",
    "H_tr": r"H_{tr}",
    "K_Fa": r"K_{Fa}",
    "K_Fb": r"K_{Fb}",
    "K_Ra": r"K_{Ra}",
    "K_Rb": r"K_{Rb}",
    "L_max": r"L_{max}",
    "L_min": r"L_{min}",
    "MRT_min": r"MRT_{min}",
    "M_DL": r"M_{DL}",
    "M_DLR": r"M_{DLR}",
    "M_Pi": r"M_{Pi}",
    "M_Vu": r"M_{Vu}",
    "M_a,d": r"M_{a,d}",
    "M_rw": r"M_{rw}",
    "NPS_min": r"NPS_{min}",
    "N_min": r"N_{min}",
    "O_max": r"O_{max}",
    "P*": r"P^*",
    "P/P_A": r"P / P_A",
    "P_100": r"P_{100}",
    "P_AB": r"P_{AB}",
    "P_BP": r"P_{BP}",
    "P_BV": r"P_{BV}",
    "P_VA": r"P_{VA}",
    "P_WR": r"P_{WR}",
    "P_all": r"P_{all}",
    "P_fe": r"P_{fe}",
    "P_h,e": r"P_{h,e}",
    "P_h,f": r"P_{h,f}",
    "P_lim": r"P_{lim}",
    "P_max": r"P_{max}",
    "Q_end": r"Q_{end}",
    "Q_in": r"Q_{in}",
    "Q_max": r"Q_{max}",
    "Q_out": r"Q_{out}",
    "RT_bc": r"RT_{bc}",
    "RT_ip": r"RT_{ip}",
    "RT_req": r"RT_{req}",
    "R_wi": r"R_{wi}",
    "S_D1": r"S_{D1}",
    "S_DS": r"S_{DS}",
    "S_ca": r"S_{ca}",
    "S_cs": r"S_{cs}",
    "S_du": r"S_{du}",
    "S_dy": r"S_{dy}",
    "S_ta": r"S_{ta}",
    "S_ti": r"S_{ti}",
    "S_ts": r"S_{ts}",
    "S_tu": r"S_{tu}",
    "S_ty": r"S_{ty}",
    "T_AA": r"T_{AA}",
    "T_AN": r"T_{AN}",
    "T_AX": r"T_{AX}",
    "T_Bu": r"T_{Bu}",
    "T_LA": r"T_{LA}",
    "T_LN": r"T_{LN}",
    "T_LX": r"T_{LX}",
    "T_lim": r"T_{lim}",
    "T_req": r"T_{req}",
    "V_max": r"V_{max}",
    "V_req": r"V_{req}",
    "W_CA": r"W_{CA}",
    "W_c/W_p": r"W_c / W_p",
    "W_fd": r"W_{fd}",
    "W_i/W_p": r"W_i / W_p",
    "W_req": r"W_{req}",
    "W_rs": r"W_{rs}",
    "X_cs": r"X_{cs}",
    "X_is": r"X_{is}",
    "Y_40": r"Y_{40}",
    "Z_0e": r"Z_{0e}",
    "Z_0f": r"Z_{0f}",
    "Z_61": r"Z_{61}",
    "Z_req": r"Z_{req}",
    "b_max": r"b_{max}",
    "b_req": r"b_{req}",
    "h_0,t": r"h_{0,t}",
    "h_1,t": r"h_{1,t}",
    "h_min": r"h_{min}",
    "h_rec": r"h_{rec}",
    "h_req": r"h_{req}",
    "h_smin": r"h_{smin}",
    "n_min": r"n_{min}",
    "n_req": r"n_{req}",
    "p_max": r"p_{max}",
    "p_min": r"p_{min}",
    "p_ne": r"p_{ne}",
    "p_nf": r"p_{nf}",
    "p_te": r"p_{te}",
    "p_tf": r"p_{tf}",
    "p_v,e": r"p_{v,e}",
    "p_v,f": r"p_{v,f}",
    "p_vf": r"p_{vf}",
    "p_vft": r"p_{vft}",
    "r_min": r"r_{min}",
    "r_r/D": r"r_r / D",
    "r_ts": r"r_{ts}",
    "s_max": r"s_{max}",
    "s_min": r"s_{min}",
    "s_req": r"s_{req}",
    "t_1min": r"t_{1min}",
    "t_bmin": r"t_{bmin}",
    "t_cz": r"t_{cz}",
    "t_lim": r"t_{lim}",
    "t_max": r"t_{max}",
    "t_min": r"t_{min}",
    "t_req": r"t_{req}",
    "t_rmin": r"t_{rmin}",
    "t_s1": r"t_{s1}",
    "t_smin": r"t_{smin}",
    "w_AB": r"w_{AB}",
    "w_int": r"w_{int}",
    "z_0i": r"z_{0i}",
    "Δ": r"\Delta",
    "ΔA": r"\Delta A",
    "ΔH": r"\Delta H",
    "ΔT": r"\Delta T",
    "ΔT_V": r"\Delta T_V",
    "ΔT_s": r"\Delta T_s",
    "ΔV": r"\Delta V",
    "ΔW": r"\Delta W",
    "Δ_1": r"\Delta_1",
    "Δ_1a": r"\Delta_{1a}",
    "Δ_2": r"\Delta_2",
    "Δ_2a": r"\Delta_{2a}",
    "Δh": r"\Delta h",
    "Δp_1": r"\Delta p_1",
    "Δp_2": r"\Delta p_2",
    "Δp_F": r"\Delta p_F",
    "Δp_V": r"\Delta p_V",
    "Δs": r"\Delta s",
    "Δs_a": r"\Delta s_a",
    "Δt": r"\Delta t",
    "Δx": r"\Delta x",
    "α": r"\alpha",
    "α_R": r"\alpha_R",
    "α_S": r"\alpha_S",
    "β": r"\beta",
    "β_l": r"\beta_l",
    "δ_s": r"\delta_s",
    "η": r"\eta",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "θ": r"\theta",
    "θ_1": r"\theta_1",
    "θ_2": r"\theta_2",
    "θ_C": r"\theta_C",
    "θ_L": r"\theta_L",
    "θ_i": r"\theta_i",
    "λ": r"\lambda",
    "λ_w": r"\lambda_w",
    "μ": r"\mu",
    "μ_eff": r"\mu_{eff}",
    "μ_h": r"\mu_h",
    "μ_req": r"\mu_{req}",
    "ν": r"\nu",
    "ρ": r"\rho",
    "ρ_a": r"\rho_a",
    "ρ_c": r"\rho_c",
    "ρ_d": r"\rho_d",
    "ρ_g": r"\rho_g",
    "ρ_s": r"\rho_s",
    "ρ_w": r"\rho_w",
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
    "τ": r"\tau",
    "τ_25": r"\tau_{25}",
    "φ": r"\varphi",
    "φ_i": r"\varphi_i",
    "φ_s": r"\varphi_s",
    "ψ": r"\psi",
}
