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
    "convection": {
        "name": "Convection",
        "name_zh": "对流换热",
        "description": (
            "Forced convection along plates, across cylinders and wires and inside tubes and rectangular "
            "channels, laminar with its entry length, turbulent in smooth and rough tubes and for liquid "
            "metals; temperature of a fluid along a duct and of air in insulated ducts; natural "
            "convection on inclined plates, spheres and closed cabinets and in the gap around a pipe; beds of "
            "particles; fast gas; and the properties of air and gas mixtures they need."
        ),
    },
    "equipment-insulation": {
        "name": "Insulation of equipment",
        "name_zh": "设备保温保冷",
        "description": (
            "Heat loss of insulated vessels with heads, supports and pins, thickness of flat walls and of "
            "equipment that runs hot and cold, quantities, saving, payback and added layers, cooling out "
            "of service, moisture and vapour barriers in cold insulation, and the temperature that a hand "
            "can touch."
        ),
    },
    "furnaces": {
        "name": "Furnaces and linings",
        "name_zh": "炉窑与炉衬",
        "description": (
            "Heat loss and shell temperature of furnace walls and kilns with several layers, thickness of "
            "linings, anchors, heat stored in the brickwork and the dew point of the shell, losses "
            "through openings, leaks, cooling water and flue gas with the fuel they cost, the saving by "
            "preheated air, and the time to heat billets and the size of heating elements."
        ),
    },
    "cryogenic-insulation": {
        "name": "Cryogenic insulation",
        "name_zh": "低温绝热",
        "description": (
            "Heat that reaches cryogenic liquids: multilayer insulation, residual gas in a vacuum, "
            "supports and necks with a shield or cooled by vapour, properties of metals and plastics down "
            "to 4 K, boil-off and hold time of dewars and tank containers, and cooldown of transfer "
            "lines."
        ),
    },
    "electronics-cooling": {
        "name": "Electronics cooling",
        "name_zh": "电子设备散热",
        "description": (
            "Heat sinks in still air and with a fan, the sink a semiconductor needs, liquid cold plates, "
            "ventilation and temperature of cabinets, and thermoelectric coolers."
        ),
    },
    "heat-pipes": {
        "name": "Heat pipes",
        "name_zh": "热管",
        "description": (
            "How much heat a heat pipe with a wick carries: capillary, sonic, entrainment and boiling "
            "limits, pore radius and permeability of screens, sintered powder, felt and grooves, and the "
            "temperature drop from end to end."
        ),
    },
    "temperature-measurement": {
        "name": "Temperature measurement",
        "name_zh": "温度测量误差",
        "description": (
            "Errors of thermocouples, resistance thermometers and thermowells: conduction along the stem "
            "and immersion, radiation in hot gas with and without a shield, recovery in fast gas, time "
            "constant and lag, and sensors on surfaces."
        ),
    },
    "windows-shading-gb": {
        "name": "Windows and shading (GB)",
        "name_zh": "门窗幕墙与遮阳（国标）",
        "description": (
            "Windows and curtain walls to the Chinese thermal design code GB 50176: heat transfer "
            "coefficient of glass, frame and edges, condensation on the inside, solar heat gain "
            "coefficient, and shading by overhangs, side fins and louvres."
        ),
    },
    "heating-supply": {
        "name": "Heating loads, networks and ground loops",
        "name_zh": "供热负荷、热网与地埋管",
        "description": (
            "How much heat a hall or room needs in winter by its walls and air change, what a district "
            "heating network loses in a year and how far its supply cools, and the pipe that a heat pump "
            "needs in the ground."
        ),
    },
    "building-thermal-india": {
        "name": "Building insulation (IS 3792)",
        "name_zh": "建筑保温（印度标准）",
        "description": (
            "Walls, roofs and windows of buildings in India to the guide IS 3792 and the handbook SP 41: "
            "thermal transmittance, time constant, damping, thermal performance index, shade factor of "
            "windows and the limits for each climatic zone."
        ),
    },
    "building-thermal": {
        "name": "Windows and walls: general methods",
        "name_zh": "门窗与墙体热工（通用方法）",
        "description": (
            "Heat through glazing and layered walls by general physical methods, without the rules of a "
            "national code: multiple panes with gas and coatings, and walls under the daily swing of the "
            "temperature."
        ),
    },
    "insulation-gb50264": {
        "name": "Industrial insulation (GB 50264)",
        "name_zh": "工业设备及管道绝热（GB 50264）",
        "description": (
            "Thickness of hot and cold insulation on pipes, flat walls and spheres after GB 50264-2013: "
            "economic, for a permitted loss, against condensation and burns, against freezing and for a "
            "drop of temperature, with losses, surface coefficients, prices and design values."
        ),
    },
}

HEAT_SYMBOLS = {
    "η_SE": r"\eta_{\mathrm{SE}}",
    "ΔL_o": r"\Delta L_o",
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
    "t_we": r"t_{we}",
    "Re_ε": r"Re_\varepsilon",
    "Nu_s": r"Nu_s",
    "Nu_r": r"Nu_r",
    "ε_w": r"\varepsilon_w",
    "Θ_e": r"\Theta_e",
    "Θ_i": r"\Theta_i",
    "ΔR_n": r"\Delta R_n",
    "ΔR_ew": r"\Delta R_{ew}",
    "ΔT_b": r"\Delta T_b",
    "ΔT_3": r"\Delta T_3",
    "ΔT_4": r"\Delta T_4",
    "ΔT_5": r"\Delta T_5",
    "Δt_q": r"\Delta t_q",
    "D/δ": r"D / \delta",
    "I·N": r"I N",
    "R_∞": r"R_{\infty}",
    "ε_1i": r"\varepsilon_{1i}",
    "ε_2i": r"\varepsilon_{2i}",
    "ε_1m": r"\varepsilon_{1m}",
    "ε_2m": r"\varepsilon_{2m}",
    "Δt_i": r"\Delta t_i",
    "R_w/R_d": r"R_w / R_d",
    "Ψ": r"\Psi",
    "ΔU_x": r"\Delta U_x",
    "ΔU_g": r"\Delta U_g",
    "ΔU_f": r"\Delta U_f",
    "ΔU_b": r"\Delta U_b",
    "ΔU_c": r"\Delta U_c",
    "ΔU_h": r"\Delta U_h",
    "ΔU_l": r"\Delta U_l",
    "ΔU/U_s": r"\Delta U / U_s",
    "χ": r"\chi",
    "Δt_1": r"\Delta t_1",
    "Δt_2": r"\Delta t_2",
    "Δq": r"\Delta q",
    "Δt": r"\Delta t",
    "h_c1": r"h_{c1}",
    "h_c2": r"h_{c2}",
    "h_r1": r"h_{r1}",
    "h_r2": r"h_{r2}",
}

HEAT = {
    "mechanical/H-5016": {
        "group": "insulation-gb50264",
        "slug": "h-5016-insulation-material-gb",
        "guidance": (
            "Use this to choose a product and to find the conductivity for the thickness calculations to GB "
            "50264, mechanical/H-5001 to mechanical/H-5012. Start with a guess of the outer surface "
            "temperature and repeat once with the result. If the maker gives the conductivity at the "
            "reference temperature, enter it. It is part of the hosted service."
        ),
    },
    "mechanical/H-5017": {
        "group": "insulation-gb50264",
        "slug": "h-5017-design-climate-gb",
        "guidance": (
            "Use this for the air temperature, humidity and wind that the insulation calculations to GB "
            "50264 ask for. The description of each result says for which design it is meant. For "
            "condensation pass the dew point on to mechanical/H-5005. It is part of the hosted service."
        ),
    },
    "mechanical/H-5018": {
        "group": "insulation-gb50264",
        "slug": "h-5018-permitted-heat-loss-gb",
        "guidance": (
            "Use this for the limit that mechanical/H-5003 needs, and to judge a heat loss from "
            "mechanical/H-5012 or from a measurement on site. The limit is per square metre of the jacket, "
            "so convert a loss per metre with the outer diameter. It is part of the hosted service."
        ),
    },
    "mechanical/H-7406": {
        "group": "building-thermal-gb",
        "slug": "h-7406-cold-store-insulation-gb",
        "guidance": (
            "Use this for the insulation of cold stores in China. Choose the heat flux first: a low one "
            "costs more insulation and less power. For the vapour barrier use mechanical/H-5202, for a "
            "heated ground floor mechanical/N-8506. It is part of the hosted service."
        ),
    },
    "mechanical/H-4009": {
        "group": "thermal-radiation",
        "slug": "h-4009-solar-absorptance-table",
        "guidance": (
            "Use this to find the absorptance that mechanical/H-7006 and mechanical/H-7103 ask for. Take the "
            "highest value for heat in summer and the lowest when you count on the sun in winter. Light "
            "surfaces grow darker with dirt, so do not plan a cool roof with the value of a new one. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/H-6202": {
        "group": "heating-supply",
        "slug": "h-6202-borehole-field-length",
        "guidance": (
            "Use this once the loads on the ground are known for heating and cooling, and run it for both. "
            "Take the resistance of the borehole from mechanical/H-6201 and the conductivity of the ground "
            "from a thermal response test. If interference is large, move the boreholes apart before you "
            "drill deeper. It is part of the hosted service."
        ),
    },
    "mechanical/H-1206": {
        "group": "heat-conduction",
        "slug": "h-1206-thermal-bridge-section",
        "guidance": (
            "Use this for wall corners, slab edges, frames, brackets and inserts in insulation. Draw half of "
            "a symmetric detail and leave the line of symmetry without a surface. Compare the lowest inner "
            "surface temperature with the dew point. It is part of the hosted service."
        ),
    },
    "mechanical/H-2012": {
        "group": "transient-heating",
        "slug": "h-2012-layered-transient-conduction",
        "guidance": (
            "Use this when a wall has several layers or its conductivity changes with the temperature. For "
            "one even material the series in mechanical/H-2004 to H-2006 are exact. Leave a surface "
            "coefficient out to hold that face at the temperature, and set it to 0 for an insulated face. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/H-4107": {
        "group": "thermal-radiation",
        "slug": "h-4107-polygon-view-factor",
        "guidance": (
            "Use this for tilted, shifted or oddly shaped surfaces that the closed formulas do not cover. "
            "Give the corners in order around the rim in one system of coordinates. The sum of the view "
            "factors from one surface to a closed enclosure is 1, a good check. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/H-4108": {
        "group": "thermal-radiation",
        "slug": "h-4108-view-factor-with-screens",
        "guidance": (
            "Use this when a pipe, a beam or a shield stands between a hot surface and the surface to "
            "protect. Move or widen the screen until the blocked share is large enough. Without screens "
            "mechanical/H-4107 is exact. It is part of the hosted service."
        ),
    },
    "mechanical/H-4204": {
        "group": "furnaces",
        "slug": "h-4204-well-stirred-furnace",
        "guidance": (
            "Use this for the first sizing of a fired heater, boiler furnace or batch furnace. Take the flue "
            "gas flow and its specific heat from the combustion calculation, then repeat it with the gas "
            "temperature found. Change the area of the load to see what the efficiency gains. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/H-7004": {
        "group": "building-thermal-gb",
        "slug": "h-7004-closed-air-layer-gb",
        "guidance": (
            "Use this for cavity walls, double roofs and reflective foil. Start with a guess of the "
            "temperatures of the layer and repeat it with those from the whole wall. Use "
            "equivalent_conductivity to enter the layer in other calculations. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/H-7008": {
        "group": "building-thermal-gb",
        "slug": "h-7008-material-properties-gb",
        "guidance": (
            "Use this to look up a material before a calculation to GB 50176. For insulation name its kind, "
            "the climate and its place, so that the correction of table B.2 is applied. Give a thickness to "
            "get the resistance and the thermal inertia of the layer. It is part of the hosted service."
        ),
    },
    "mechanical/H-7103": {
        "group": "building-thermal-gb",
        "slug": "h-7103-summer-inner-surface-gb",
        "guidance": (
            "Use this to check the outer walls and the roof for the hottest summer day. West walls and roofs "
            "decide in most cases. If the limit is exceeded, take a lighter colour, more insulation on the "
            "outside or a heavier inner layer. It is part of the hosted service."
        ),
    },
    "mechanical/H-7104": {
        "group": "building-thermal-gb",
        "slug": "h-7104-planted-roof-gb",
        "guidance": (
            "Use this for the thermal transmittance of a green roof in summer and in winter. Run it once for "
            "each season, because plants and soil change. Do not count on the plants alone: in winter they "
            "give very little. It is part of the hosted service."
        ),
    },
    "mechanical/H-8008": {
        "group": "furnaces",
        "slug": "h-8008-intermittent-lining-heating",
        "guidance": (
            "Use this for kilns and batch furnaces that are fired and cooled again and again. Compare brick "
            "with fibre by the heat taken up in each cycle. Raise the number of cycles until the results no "
            "longer change to get the steady rhythm. It is part of the hosted service."
        ),
    },
    "mechanical/H-9002": {
        "group": "cryogenic-insulation",
        "slug": "h-9002-variable-density-insulation",
        "guidance": (
            "Use this to share a number of shields between blankets, with few layers per centimetre next to "
            "the cold tank and more outside. Both models should agree within some ten per cent near room "
            "temperature. Add seams and penetrations on top. It is part of the hosted service."
        ),
    },
    "mechanical/H-9205": {
        "group": "heat-pipes",
        "slug": "h-9205-gas-loaded-heat-pipe",
        "guidance": (
            "Use this to size the gas reservoir of a heat pipe that keeps a device at an even temperature. "
            "Compare the vapour temperature at full load and warm sink with that at low load and cold sink. "
            "A larger reservoir or a heated one narrows the range. It is part of the hosted service."
        ),
    },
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
    "mechanical/H-1010": {
        "group": "heat-conduction",
        "slug": "h-1010-measured-thermal-resistance",
        "featured_case": "H-1010-V1",
        "guidance": (
            "Use this for a heat flow meter, a guarded hot plate or sensors on a wall. For a wall "
            "outdoors take readings over several whole days. The resistance of a wall from its layers is "
            "in mechanical/H-1001."
        ),
        "formulas_latex": [
            r"q_A = \frac{1}{n} \sum q_j, \quad \Delta t = \frac{1}{n} \sum (t_{1j} - t_{2j})",
            r"R = \frac{\Delta t}{q_A}, \quad k = \frac{d}{R}, \quad U = \frac{1}{R + R_s}",
            r"R_e = R \ \text{of the first two thirds of the readings}, \quad x_e = \frac{R}{R_e} - 1",
            r"u_R = \sqrt{u_q^2 + 2 \left( \frac{u_t}{\Delta t} \right)^2}, \quad u_k = \sqrt{u_R^2 + u_d^2}",
        ],
    },
    "mechanical/H-1304": {
        "group": "fins",
        "slug": "h-1304-tapered-fins",
        "featured_case": "H-1304-V1",
        "guidance": (
            "Use this for cast and forged fins that taper to an edge and for pointed spines. Fins of "
            "constant section are in mechanical/H-1301, round fins on tubes in mechanical/V-9402. The "
            "best size follows from mechanical/H-1305."
        ),
        "formulas_latex": [
            r"x_m = L \sqrt{\frac{2 h}{k t_0}} \ \text{(straight)}, \quad x_m = L \sqrt{\frac{4 h}{k t_0}} \ \text{(cone)}",
            r"\eta_f = \frac{I_1(2 x_m)}{x_m I_0(2 x_m)}, \quad t_t = t_f + \frac{t_b - t_f}{I_0(2 x_m)} \quad \text{(triangular)}",
            r"\eta_f = \frac{2}{1 + \sqrt{1 + 4 x_m^2}}, \quad t_t = t_f \quad \text{(parabolic)}",
            r"\eta_f = \frac{2 I_2(2 x_m)}{x_m I_1(2 x_m)}, \quad t_t = t_f + \frac{(t_b - t_f)\, x_m}{I_1(2 x_m)} \quad \text{(cone)}",
            r"\begin{gathered} Q = \eta_f h A_f (t_b - t_f), \quad \varepsilon_f = \frac{Q}{h A_0 (t_b - t_f)} \\ A_f = 2 w L \ \text{(straight)}, \quad \frac{\pi t_0 L}{2} \ \text{(cone)} \end{gathered}",
            r"\begin{gathered} V = \frac{w t_0 L}{2} \ \text{(triangular)}, \quad \frac{w t_0 L}{3} \ \text{(parabolic)}, \quad \frac{\pi t_0^2 L}{12} \ \text{(cone)} \\ m = \rho V \end{gathered}",
            r"Q_r = h A_r (t_b - t_f) \frac{\tanh x_m}{x_m}, \quad A_r = 2 w L \ \text{or} \ \pi t_0 L",
        ],
    },
    "mechanical/H-1305": {
        "group": "fins",
        "slug": "h-1305-optimum-fin-size",
        "featured_case": "H-1305-V1",
        "guidance": (
            "Use this to choose thickness and length of a fin when weight or material counts. Near the "
            "optimum the heat flow changes little, so round to sizes that can be made and check them with "
            "mechanical/H-1301 or H-1304."
        ),
        "formulas_latex": [
            r"x_m = L \sqrt{\frac{2 h}{k t_0}} \ \text{(straight, triangular)}, \quad L \sqrt{\frac{4 h}{k t_0}} \ \text{(pin)}",
            r"\tanh x_m = \frac{3 x_m}{\cosh^2 x_m}, \quad x_m = 1.4192 \quad \text{(straight)}",
            r"\tanh x_m = \frac{5}{3} \frac{x_m}{\cosh^2 x_m}, \quad x_m = 0.9193 \quad \text{(pin)}",
            r"\frac{I_1(2 x_m)}{I_0(2 x_m)\, x_m^{1/3}} = \max, \quad x_m = 1.3094 \quad \text{(triangular)}",
            r"\begin{gathered} t_0 = \left( \frac{A_n}{x_m} \sqrt{\frac{2 h}{k}} \right)^{2/3} \text{(straight)}, \quad \left( \frac{2 A_n}{x_m} \sqrt{\frac{2 h}{k}} \right)^{2/3} \text{(triangular)} \\ t_0 = \left( \frac{8 V_n}{\pi x_m} \sqrt{\frac{h}{k}} \right)^{2/5} \text{(pin)} \end{gathered}",
            r"\begin{gathered} t_0 = \frac{1}{2 h k} \left( \frac{Q_d}{\Delta t\, f} \right)^2 \text{(straight, triangular)} \\ t_0 = \left( \frac{2 Q_d}{\pi \Delta t\, f \sqrt{h k}} \right)^{2/3} \text{(pin)}, \quad f = \eta_f x_m \end{gathered}",
            r"A_n = t_0 L \ \text{(straight)}, \ \frac{t_0 L}{2} \ \text{(triangular)}, \quad V_n = \frac{\pi t_0^2 L}{4} \ \text{(pin)}",
            r"\begin{gathered} Q = \eta_f h A_f \Delta t, \quad \varepsilon_f = \frac{Q}{h A_0 \Delta t} \\ A_f = 2 L \ \text{per metre (straight, triangular)}, \quad \pi t_0 L \ \text{(pin)} \end{gathered}",
        ],
    },
    "mechanical/H-3001": {
        "group": "convection",
        "slug": "h-3001-flat-plate-forced-convection",
        "featured_case": "H-3001-V1",
        "guidance": (
            "Use this for wind along walls, roofs, panels and hulls. The start of the transition matters "
            "most: try 40 000 and 500 000. When only the rear part is heated and the flow is laminar take "
            "mechanical/H-3002."
        ),
        "formulas_latex": [
            r"Re_x = \frac{\rho v x}{\mu}, \quad Pr = \frac{\mu c}{k}, \quad x_l = \frac{Re_l\, \mu}{\rho v}",
            r"Nu_l = C \sqrt{Re_x}\, Pr^{1/3}, \quad C = 0.332 \ \text{(temperature)}, \ 0.4587 \ \text{(flux)}",
            r"Nu_t = Nu_l(Re_l) \left( \frac{Re_x}{Re_l} \right)^n, \quad n = 0.9922 \log_{10} Re_l - 3.013",
            r"\begin{gathered} c_f = \frac{0.455}{[\ln (0.06 Re_x)]^2} \\ Nu_u = \frac{Re_x Pr\, c_f / 2}{1 + 12.7 (Pr^{2/3} - 1) \sqrt{c_f / 2}} \end{gathered}",
            r"\begin{gathered} Nu_x = \left[ Nu_l^5 + \left( Nu_t^{-10} + Nu_u^{-10} \right)^{-1/2} \right]^{1/5} \\ h_x = \frac{Nu_x k}{x}, \quad h_e = h_x(L) \end{gathered}",
            r"h_a = \frac{1}{L} \int_0^L h_x\, \mathrm{d}x, \quad Q = h_a w L (t_s - t_f) \quad \text{(temperature)}",
            r"\begin{gathered} \frac{1}{h_a} = \frac{1}{L} \int_0^L \frac{\mathrm{d}x}{h_x}, \quad Q = q_w w L \quad \text{(flux)} \\ t_a = t_f + \frac{q_w}{h_a}, \quad t_e = t_f + \frac{q_w}{h_e} \end{gathered}",
            r"Nu = \frac{h_a L}{k}",
        ],
    },
    "mechanical/H-3002": {
        "group": "convection",
        "slug": "h-3002-plate-with-unheated-start",
        "featured_case": "H-3002-V1",
        "guidance": (
            "Use this for chips, film heaters and sensors that sit some way behind the front edge. The "
            "thermal layer starts anew there, so the coefficient is higher than on a plate heated from "
            "the front. Turbulent flow is in mechanical/H-3001."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v (x_0 + L)}{\mu}, \quad Pr = \frac{\mu c}{k}, \quad x_e = x_0 + L",
            r"\begin{gathered} h_x = \frac{C k \sqrt{\rho v / (\mu x)}\, Pr^{1/3}}{\left[ 1 - (x_0 / x)^{3/4} \right]^{1/3}}, \quad h_e = h_x(x_e) \\ C = 0.332 \ \text{(temperature)}, \quad 0.4587 \ \text{(flux)} \end{gathered}",
            r"h_a = \frac{2 C k}{L} \sqrt{\frac{\rho v}{\mu}}\, Pr^{1/3} \left( x_e^{3/4} - x_0^{3/4} \right)^{2/3} \quad \text{(temperature)}",
            r"\frac{1}{h_a} = \frac{1}{L} \int_{x_0}^{x_e} \frac{\mathrm{d}x}{h_x} \quad \text{(flux)}",
            r"\begin{gathered} q_A = h_a (t_s - t_f) \ \text{(temperature)}, \quad q_w \ \text{(flux)} \\ t_a = t_f + \frac{q_A}{h_a}, \quad t_e = t_f + \frac{q_A}{h_e} \ \text{(flux)} \end{gathered}",
            r"x_g = \frac{h_a}{h_{a0}}, \quad h_{a0} \ \text{with} \ x_0 = 0 \ \text{in the bracket only}",
        ],
    },
    "mechanical/H-3003": {
        "group": "convection",
        "slug": "h-3003-cylinder-in-cross-flow",
        "featured_case": "H-3003-V1",
        "guidance": (
            "Use this for pipes, rods and wires with the wind or a stream across them. With the heat "
            "given in place of the speed it evaluates a hot wire. In still air take mechanical/V-9016, "
            "for a bundle of tubes mechanical/V-9203."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v_f D}{\mu}, \quad Pr = \frac{\mu c}{k}, \quad Pe = Re\, Pr",
            r"Nu_0 = \frac{0.62 \sqrt{Re}\, Pr^{1/3}}{\left[ 1 + (0.4 / Pr)^{2/3} \right]^{1/4}}",
            r"Nu = 0.3 + Nu_0 \left[ 1 + \left( \frac{Re}{282\,000} \right)^{5/8} \right]^{4/5} \quad (Pe > 0.2)",
            r"Nu = 0.3 + Nu_0 \left[ 1 + \sqrt{\frac{Re}{282\,000}} \right] \quad (40\,000 < Re < 400\,000)",
            r"Nu = \frac{1}{0.8237 - \ln \sqrt{Pe}} \quad (Pe \le 0.2)",
            r"h = \frac{Nu\, k}{D}, \quad q_A = h (t_s - t_f), \quad Q_L = \pi D q_A",
            r"Nu = \frac{q_L}{\pi k (t_s - t_f)} \ \text{solved for} \ Re < 40\,000 \quad \text{(speed wanted)}",
        ],
    },
    "mechanical/H-3101": {
        "group": "convection",
        "slug": "h-3101-laminar-tube-entry-length",
        "featured_case": "H-3101-V1",
        "guidance": (
            "Use this for oil, glycol and air at low speed and for fine channels. The coefficient near "
            "the entrance is several times that far down the tube. For turbulent flow take "
            "mechanical/V-9102 or H-3106."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v D}{\mu}, \quad Pr = \frac{\mu c}{k}, \quad Gz = \frac{Re\, Pr\, D}{L}",
            r"\begin{gathered} L_e = 0.034\, Re\, Pr\, D \quad \text{(temperature)} \\ L_e = 0.043\, Re\, Pr\, D \quad \text{(flux)} \end{gathered}",
            r"\begin{gathered} Nu_e = 3.657 + 0.2362\, Gz^{0.488} e^{-57.2 / Gz} \quad (Gz \le 1000) \\ Nu_e = 1.077\, Gz^{1/3} - 0.7 \quad (Gz > 1000) \\ \text{(temperature)} \end{gathered}",
            r"\begin{gathered} Nu_a = \frac{3.657}{\tanh \left( 2.264\, Gz^{-1/3} + 1.7\, Gz^{-2/3} \right)} \\ + 0.0499\, Gz \tanh \frac{1}{Gz} \quad \text{(temperature)} \end{gathered}",
            r"\begin{gathered} Nu_e = 4.364 + 0.263\, Gz^{0.506} e^{-41 / Gz} \quad (Gz \le 667) \\ Nu_e = 1.302\, Gz^{1/3} - 0.5 \quad (Gz \le 20\,000) \\ Nu_e = 1.302\, Gz^{1/3} - 1 \quad (Gz > 20\,000) \quad \text{(flux)} \end{gathered}",
            r"h_e = \frac{Nu_e k}{D}, \quad h_a = \frac{Nu_a k}{D}",
            r"\begin{gathered} t_2 = t_w + (t_1 - t_w) \exp \left( - \frac{4 h_a L}{\rho v c D} \right) \\ Q = \rho v c \frac{\pi D^2}{4} (t_2 - t_1) \quad \text{(temperature)} \end{gathered}",
            r"\begin{gathered} Q = q_w \pi D L, \quad t_2 = t_1 + \frac{4 q_w L}{\rho v c D} \\ t_{we} = t_2 + \frac{q_w}{h_e} \quad \text{(flux)} \end{gathered}",
        ],
    },
    "mechanical/H-3104": {
        "group": "convection",
        "slug": "h-3104-laminar-rectangular-ducts",
        "featured_case": "H-3104-V1",
        "guidance": (
            "Use this for cold plates, plate-fin passages and narrow gaps with developed laminar flow. "
            "The entry length tells if the channel is long enough. Pressure drop of water passages of any "
            "flow regime is in mechanical/V-9505."
        ),
        "formulas_latex": [
            r"D_h = \frac{2 a b}{a + b} \ \text{(rectangle)}, \ 2 b \ \text{(plates)}, \quad Re = \frac{\rho v D_h}{\mu}, \quad x_b = \frac{b}{a}",
            r"Nu = 7.541 \ \text{(temperature)}, \quad 8.235 \ \text{(flux)}, \quad 5.385 \ \text{(one side)} \quad \text{(plates)}",
            r"\begin{gathered} Nu = \text{polynomial in} \ \frac{x_b}{1 + x_b^2} \ \text{through, at} \ x_b = 0, \tfrac{1}{8}, \tfrac{1}{4}, \tfrac{1}{2}, 1 \\ 7.541, \ 5.597, \ 4.439, \ 3.391, \ 2.976 \quad \text{(temperature)} \\ 8.235, \ 6.490, \ 5.331, \ 4.123, \ 3.608 \quad \text{(flux)} \end{gathered}",
            r"f = \frac{96}{Re} \quad \text{(plates)}",
            r"f = \frac{96}{Re\, (1 + x_b)^2 \left[ 1 - \dfrac{192\, x_b}{\pi^5} \displaystyle\sum_{n = 1, 3, 5} \dfrac{1}{n^5} \tanh \dfrac{n \pi}{2 x_b} \right]} \quad \text{(rectangle)}",
            r"\begin{gathered} h = \frac{Nu\, k}{D_h}, \quad p_L = \frac{f \rho v^2}{2 D_h} \\ L_e = 0.034\, Re\, Pr\, D_h \ \text{(temperature)}, \quad 0.043\, Re\, Pr\, D_h \ \text{(flux)} \end{gathered}",
        ],
    },
    "mechanical/H-3105": {
        "group": "convection",
        "slug": "h-3105-liquid-metal-in-tubes",
        "featured_case": "H-3105-V1",
        "guidance": (
            "Use this for sodium, lead-bismuth, mercury and other metals with a Prandtl number below "
            "about 0.06. Equations for water and gases, as in mechanical/V-9102, do not hold for them."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v D}{\mu}, \quad Pr = \frac{\mu c}{k}, \quad Pe = Re\, Pr",
            r"Nu = 4.82 + 0.0185\, Pe^{0.827} \quad \text{(flux)}",
            r"Nu = 5.0 + 0.025\, Pe^{0.8} \quad \text{(temperature)}",
            r"h = \frac{Nu\, k}{D}, \quad \Delta t = \frac{q_w}{h}, \quad t_w = t_m + \Delta t",
        ],
    },
    "mechanical/H-3106": {
        "group": "convection",
        "slug": "h-3106-rough-tube-heat-transfer",
        "featured_case": "H-3106-V1",
        "guidance": (
            "Use this to see how far a rough or corroded wall raises heat transfer and pumping power. For "
            "a smooth tube without the correction for the wall mechanical/V-9102 needs less input."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v D}{\mu}, \quad Pr = \frac{\mu c}{k}, \quad Re_\varepsilon = Re\, \frac{\varepsilon}{D} \sqrt{\frac{f_r}{8}}",
            r"\begin{gathered} f_s = (1.82 \log_{10} Re - 1.64)^{-2} \\ f_r = \left\{ 1.8 \log_{10} \left[ \frac{6.9}{Re} + \left( \frac{\varepsilon}{3.7 D} \right)^{1.11} \right] \right\}^{-2} \end{gathered}",
            r"\begin{gathered} Nu_s = \frac{(f_s / 8)(Re - 1000) Pr}{1 + 12.7 \sqrt{f_s / 8}\, (Pr^{2/3} - 1)}\, x_\mu^n, \quad x_\mu = \frac{\mu}{\mu_w} \\ n = 0.11 \ (x_\mu > 1), \quad 0.25 \ (x_\mu < 1) \end{gathered}",
            r"Nu_r = \frac{(f_r / 8) Re\, Pr}{1 + \sqrt{f_r / 8} \left( 4.5\, Re_\varepsilon^{0.2} \sqrt{Pr} - 8.48 \right)}",
            r"\begin{gathered} h = \frac{Nu_r k}{D} \ (Re_\varepsilon > 70), \quad \frac{Nu_s k}{D} \ \text{(else)} \\ f = f_r \ (Re_\varepsilon \ge 5), \quad f_s K \ (Re_\varepsilon < 5) \end{gathered}",
            r"K = \frac{7 - x_\mu}{6} \ (x_\mu > 1), \quad x_\mu^{-0.24} \ (x_\mu < 1), \quad p_L = \frac{f \rho v^2}{2 D}",
            r"x_h = \frac{h D}{k Nu_s}, \quad x_f = \frac{f}{f_s}",
        ],
    },
    "mechanical/H-3107": {
        "group": "convection",
        "slug": "h-3107-duct-outlet-temperature",
        "featured_case": "H-3107-V1",
        "guidance": (
            "Use this for one fluid in a pipe, channel or duct with a wall that is warmed or cooled from "
            "outside. The coefficient comes from the other calculations of this group. Insulated pipes in "
            "the open are in mechanical/P-808."
        ),
        "formulas_latex": [
            r"NTU = \frac{h P_h L}{q_m c}, \quad \varepsilon_h = 1 - e^{-NTU} \quad \text{(temperature)}",
            r"t_2 = t_1 + \varepsilon_h (t_w - t_1), \quad \Delta t_m = \frac{(t_w - t_1)\, \varepsilon_h}{NTU} \quad \text{(temperature)}",
            r"t_2 = t_1 + \frac{q_w P_h L}{q_m c}, \quad t_{we} = t_2 + \frac{q_w}{h} \quad \text{(flux)}",
            r"Q = q_m c (t_2 - t_1)",
            r"\begin{gathered} L_n = \frac{q_m c}{h P_h} \ln \frac{t_w - t_1}{t_w - t_d} \quad \text{(temperature)} \\ L_n = \frac{q_m c (t_d - t_1)}{q_w P_h} \quad \text{(flux)} \end{gathered}",
        ],
    },
    "mechanical/H-3108": {
        "group": "convection",
        "slug": "h-3108-air-duct-temperature-change",
        "featured_case": "H-3108-V1",
        "guidance": (
            "Use this for supply, exhaust and warm air ducts. It also says whether water condenses on the "
            "outside. The outer coefficient, with radiation, comes from mechanical/H-4008; 8 to 10 "
            "W/(m²·K) is common indoors."
        ),
        "formulas_latex": [
            r"\begin{gathered} v = \frac{q_V}{A}, \quad A = a b, \quad P = 2 (a + b), \quad D_h = \frac{2 a b}{a + b} \quad \text{(rectangle)} \\ A = \frac{\pi a^2}{4}, \quad P = \pi a, \quad D_h = a \quad \text{(round)} \end{gathered}",
            r"\begin{gathered} h_1 = h_i \ \text{or} \ \frac{Nu\, k}{D_h}, \quad f = (1.82 \log_{10} Re - 1.64)^{-2} \\ Nu = \frac{(f / 8)(Re - 1000) Pr}{1 + 12.7 \sqrt{f / 8}\, (Pr^{2/3} - 1)} \end{gathered}",
            r"R_s = \frac{s}{k_s (P + 4 s)}, \quad P_o = P + 8 s \quad \text{(rectangle)}",
            r"R_s = \frac{\ln (1 + 2 s / a)}{2 \pi k_s}, \quad P_o = \pi (a + 2 s) \quad \text{(round)}",
            r"R = \frac{1}{h_1 P} + R_s + \frac{1}{h_o P_o}, \quad U = \frac{1}{R P}",
            r"\begin{gathered} t_2 = t_o + (t_1 - t_o) \exp \left( - \frac{L}{R \rho q_V c} \right) \\ \Delta t = t_2 - t_1, \quad Q = \rho q_V c\, \Delta t \end{gathered}",
            r"t_s = t_o + \frac{t_1 - t_o}{R h_o P_o}, \quad \Delta t_p = t_s - t_p",
            r"|\Delta t(s_n)| = \Delta t_d",
        ],
    },
    "mechanical/H-3201": {
        "group": "convection",
        "slug": "h-3201-inclined-plate-natural-convection",
        "featured_case": "H-3201-V1",
        "guidance": (
            "Use this for roofs, collectors, sloping casings and ceilings. A warm face that looks up lets "
            "the air rise and gives the higher value. Walls, level plates and pipes alone are also in "
            "mechanical/V-9016. Add radiation with mechanical/H-4008."
        ),
        "formulas_latex": [
            r"Ra = \frac{g \beta |t_s - t_f| L^3 \rho^2 Pr}{\mu^2}, \quad Pr = \frac{\mu c}{k}",
            r"h_1 = \frac{k}{L} \left\{ 0.68 + \frac{0.670 (Ra \cos \theta)^{1/4}}{\left[ 1 + (0.492 / Pr)^{9/16} \right]^{4/9}} \right\}",
            r"h_2 = \frac{k}{L}\, 0.14 (Ra \sin \theta)^{1/3} \frac{1 + 0.0107 Pr}{1 + 0.01 Pr} \quad \text{(free layer,} \ Ra \sin \theta \ge 10^7)",
            r"\begin{gathered} L_a = \frac{L w}{2 (L + w)}, \quad Ra_a = Ra \sin \theta \left( \frac{L_a}{L} \right)^3 \\ Nu_1 = \frac{0.560\, Ra_a^{1/4}}{\left[ 1 + (0.492 / Pr)^{9/16} \right]^{4/9}} \quad \text{(free layer,} \ Ra \sin \theta < 10^7) \\ h_2 = \frac{k}{L_a} Nu_1 \quad \text{or} \quad \frac{k}{L_a} \frac{1.4}{\ln (1 + 1.4 / Nu_1)} \ (Nu_1 < 10) \end{gathered}",
            r"\begin{gathered} h = h_1 \quad (\theta < 88°) \\ h = h_2 = \frac{k}{L}\, 0.58\, Ra^{1/5} \quad (\theta \ge 88°) \quad \text{(held layer)} \end{gathered}",
            r"h = \max (h_1, h_2) \quad \text{(free layer)}",
            r"q_A = h (t_s - t_f), \quad Q = q_A L w",
        ],
    },
    "mechanical/H-3208": {
        "group": "convection",
        "slug": "h-3208-cabinet-natural-cooling",
        "featured_case": "H-3208-V1",
        "guidance": (
            "Use this for closed control cabinets, electronics boxes and machine housings without a fan. "
            "The air inside is warmer still. For sunshine on the outside take mechanical/H-4303, for a "
            "hydraulic tank mechanical/F-7004."
        ),
        "formulas_latex": [
            r"t_a = \frac{t_s + t_f}{2}, \quad \beta = \frac{1}{T_a}, \quad Ra = \frac{g \beta \Delta t\, x^3 Pr}{\nu^2}",
            r"\begin{gathered} h_1: \ Nu = 0.68 + \frac{0.670 Ra^{1/4}}{\left[ 1 + (0.492 / Pr)^{9/16} \right]^{4/9}} \quad (Ra \le 10^9) \\ Nu = \left\{ 0.825 + \frac{0.387 Ra^{1/6}}{\left[ 1 + (0.492 / Pr)^{9/16} \right]^{8/27}} \right\}^2 \quad (Ra > 10^9), \quad x = H \end{gathered}",
            r"\begin{gathered} h_2: \ Nu_1 = \frac{0.560 Ra^{1/4}}{\left[ 1 + (0.492 / Pr)^{9/16} \right]^{4/9}}, \quad x = \frac{B T}{2 (B + T)} \\ Nu = \frac{1.4}{\ln (1 + 1.4 / Nu_1)} \ (Nu_1 < 10), \ \text{else} \ Nu_1 \quad (Ra < 10^7) \\ Nu = 0.14 Ra^{1/3} \frac{1 + 0.0107 Pr}{1 + 0.01 Pr} \quad (Ra \ge 10^7) \end{gathered}",
            r"h_3: \ Nu = 0.58 Ra^{1/5}, \quad x = \min (B, T)",
            r"h_r = \varepsilon \sigma (T_s^2 + T_f^2)(T_s + T_f)",
            r"\begin{gathered} Q = \Delta t \left[ (h_1 + h_r) A_1 + (h_2 + h_r) A_2 + (h_3 + h_r) A_3 \right] \\ A_1 = 2 H (B + T), \quad A_2 = B T, \quad A_3 = B T \ \text{(0 when closed)} \end{gathered}",
            r"x_r = \frac{\Delta t\, h_r (A_1 + A_2 + A_3)}{Q}, \quad x_s = \frac{\Delta t (h_1 + h_r) A_1}{Q}",
        ],
    },
    "mechanical/H-3402": {
        "group": "convection",
        "slug": "h-3402-air-properties",
        "featured_case": "H-3402-V1",
        "guidance": (
            "Use this for the density, viscosity, specific heat and conductivity that the other "
            "calculations of this group ask for. Take the mean of surface and air temperature. Other "
            "gases need tables or a gas data program."
        ),
        "formulas_latex": [
            r"T = t + 273.15, \quad p_a = p \ \text{or} \ 101.325 \left( 1 - \frac{0.0065 H_a}{288.15} \right)^{5.25588} \text{kPa}",
            r"\rho = \frac{p_a}{287.053\, T}, \quad c = 3.5 \times 287.053",
            r"\mu = \frac{1.458 \times 10^{-6}\, T^{1.5}}{T + 110.4}",
            r"k = \frac{2.64638 \times 10^{-3}\, T^{1.5}}{T + 245.4 \times 10^{-12 / T}}",
            r"\nu = \frac{\mu}{\rho}, \quad Pr = \frac{\mu c}{k}, \quad \alpha = \frac{k}{\rho c}, \quad \beta = \frac{1}{T}",
        ],
    },
    "mechanical/H-1008": {
        "group": "heat-conduction",
        "slug": "h-1008-layered-conductivity",
        "featured_case": "H-1008-V1",
        "guidance": (
            "Use this for laminates, circuit boards, coils and wood before a calculation that asks for "
            "one conductivity. Across the layers thin insulating films decide, along them the best "
            "conductor. Stacks that need no mean value are in mechanical/H-1001."
        ),
        "formulas_latex": [
            r"\begin{gathered} d = \sum d_i, \quad k_n = \frac{d}{\sum (d_i / k_i + r_i)} \\ k_p = \frac{\sum k_i d_i}{d}, \quad x_k = \frac{k_p}{k_n} \end{gathered}",
            r"k_\theta = k_n \cos^2 \theta + k_p \sin^2 \theta",
            r"\frac{1}{k_r} = \frac{\cos^2 \theta}{k_n} + \frac{\sin^2 \theta}{k_p}",
            r"\tan \psi = \frac{(k_p - k_n) \sin \theta \cos \theta}{k_\theta}",
            r"x_c = \frac{\sum r_i}{\sum (d_i / k_i + r_i)}",
        ],
    },
    "mechanical/H-1104": {
        "group": "heat-conduction",
        "slug": "h-1104-heated-conductor-temperature",
        "featured_case": "H-1104-V1",
        "guidance": (
            "Use this for busbars, winding leads, heating wires and shunts. The coefficient of convection "
            "comes from mechanical/H-3003 or a natural convection calculation. For cables in buildings "
            "the tables of the electrical code come first."
        ),
        "formulas_latex": [
            r"\begin{gathered} A = \frac{\pi D^2}{4}, \quad P = \pi (D + 2 s) \quad \text{(round)} \\ A = a b, \quad P = 2 (a + b) \quad \text{(flat)} \end{gathered}",
            r"R_L = \frac{\rho_{20} \left[ 1 + \alpha_{20} (t - 20\,^{\circ}\mathrm{C}) \right] (1 + y)}{A}",
            r"q_L = P \left[ h (t_s - t_a) + \varepsilon \sigma (T_s^4 - T_a^4) \right], \quad T = t + 273.15",
            r"t - t_s = q_L \frac{\ln \left[ (D + 2 s) / D \right]}{2 \pi k}",
            r"\begin{gathered} t = t_x: \ I^2 R_L = q_L \\ t = t_c: \ I_a = \sqrt{\frac{q_L}{R_L}} \end{gathered}",
            r"U_L = I R_L, \quad J = \frac{I}{A} \ \text{or} \ \frac{I_a}{A}",
        ],
    },
    "mechanical/H-2105": {
        "group": "transient-heating",
        "slug": "h-2105-moving-heat-source",
        "featured_case": "H-2105-V1",
        "guidance": (
            "Use this for the width of a hardened or softened zone and the peak temperature near a "
            "sensitive part. Take the heat that really enters the metal: arc or laser power times its "
            "efficiency. Check with both bodies when the plate is neither thick nor thin."
        ),
        "formulas_latex": [
            r"a = \frac{k}{\rho c}, \quad Pe = \frac{v r}{2 a}, \quad R = \sqrt{x^2 + r^2}",
            r"t = t_0 + \frac{Q}{2 \pi k R} \exp \left[ -\frac{v (x + R)}{2 a} \right] \quad \text{(thick)}",
            r"t = t_0 + \frac{Q}{2 \pi k d} \exp \left( -\frac{v x}{2 a} \right) K_0 \left( R \sqrt{\left( \frac{v}{2 a} \right)^2 + \frac{h}{k d}} \right) \quad \text{(thin)}",
            r"t_p = \max_x t(x, r), \quad x_p = -x \ \text{at the maximum}",
            r"r_i: \ t_p(r_i) = t_i, \quad x_i: \ t(-x_i, 0) = t_i, \quad \tau_i = \frac{x_i}{v}",
        ],
    },
    "mechanical/H-2203": {
        "group": "freezing-heat-storage",
        "slug": "h-2203-ice-thickness",
        "featured_case": "H-2203-V1",
        "guidance": (
            "Use this for reservoirs, ponds, intakes and tanks. Snow changes the result more than "
            "anything else, so compute with and without it. Ratios of observed to ideal thickness from "
            "records of the site beat every assumption."
        ),
        "formulas_latex": [
            r"R_s = \frac{d_s}{k_s} + \frac{1}{h}",
            r"\begin{gathered} I = \rho r \left( \frac{x^2}{2 k} + R_s x \right) \\ x = k \left( \sqrt{R_s^2 + \frac{2 I}{\rho r k}} - R_s \right) \end{gathered}",
            r"x_0 = \sqrt{\frac{2 k I}{\rho r}}, \quad x_r = \frac{x}{x_0}",
            r"x_f = f x_0",
            r"I_w = \rho r \left( \frac{x_w^2}{2 k} + R_s x_w \right)",
        ],
    },
    "mechanical/H-2204": {
        "group": "freezing-heat-storage",
        "slug": "h-2204-frost-depth-ground",
        "featured_case": "H-2204-V1",
        "guidance": (
            "Use this for frost under open ground and for thaw above permafrost. The index has to be that "
            "of the surface: take it from mechanical/H-2206 with a factor for snow or pavement. For "
            "foundations the depth of the national code governs."
        ),
        "formulas_latex": [
            r"\begin{gathered} L = \rho_d w \cdot 333.3\ \mathrm{kJ/kg} \\ C = \rho_d \left( c_s + w \frac{4220 + 2100}{2} \right) \end{gathered}",
            r"\Delta t_s = \frac{I_s}{\tau}, \quad \alpha = \frac{\Delta t_0}{\Delta t_s}, \quad \mu = \frac{C \Delta t_s}{L}",
            r"\frac{e^{-g^2}}{\mathrm{erf}\, g} - \alpha \frac{e^{-g^2}}{\mathrm{erfc}\, g} = \frac{\sqrt{\pi}\, g}{\mu}, \quad \lambda = g \sqrt{\frac{2}{\mu}}",
            r"X_0 = \sqrt{\frac{2 k I_s}{L}}, \quad X = \lambda X_0",
        ],
    },
    "mechanical/H-2205": {
        "group": "freezing-heat-storage",
        "slug": "h-2205-layered-frost-depth",
        "featured_case": "H-2205-V1",
        "guidance": (
            "Use this for roads, yards, cold stores and buried pipes with insulation boards above them. "
            "Compare the depth with and without the board. Uniform ground is in mechanical/H-2204, the "
            "index of the surface in H-2206."
        ),
        "formulas_latex": [
            r"\begin{gathered} L_i = \rho_i w_i \cdot 333.3\ \mathrm{kJ/kg}, \quad R_i = \frac{d_i}{k_i} \\ C_i = \rho_i (c_s + 3160\, w_i) \end{gathered}",
            r"L_m = \frac{\sum L_i d_i}{\sum d_i}, \quad C_m = \frac{\sum C_i d_i}{\sum d_i} \quad \text{(down to the bottom of layer } i \text{ or the front)}",
            r"\Delta t_s = \frac{I_s}{\tau}, \quad \alpha = \frac{\Delta t_0}{\Delta t_s}, \quad \mu = \frac{C_m \Delta t_s}{L_m}, \quad \lambda_i = \lambda(\alpha, \mu)",
            r"I_i = \frac{L_i d_i}{\lambda_i^2} \left( \sum R_{above} + \frac{R_i}{2} \right), \quad I_o = \sum_{above} I_i",
            r"\frac{L_n x_n}{\lambda_n^2} \left( R_o + \frac{x_n}{2 k_n} \right) = I_s - I_o, \quad X = \sum d_{above} + x_n",
            r"X_0: \ \lambda = 1",
        ],
    },
    "mechanical/H-2206": {
        "group": "freezing-heat-storage",
        "slug": "h-2206-freezing-thawing-index",
        "featured_case": "H-2206-V1",
        "guidance": (
            "Use this to turn climate data into the index that ice and frost calculations ask for. "
            "Monthly means are enough for cold climates; where winters hover around 0 °C take daily "
            "means."
        ),
        "formulas_latex": [
            r"I_f = \sum \tau_j \max(t_0 - t_j, 0), \quad I_t = \sum \tau_j \max(t_j - t_0, 0) \quad \text{(table)}",
            r"\tau_f = \sum_{t_j < t_0} \tau_j, \quad \tau_t = \sum_{t_j > t_0} \tau_j, \quad t_y = \frac{\sum \tau_j t_j}{\sum \tau_j} \quad \text{(table)}",
            r"\begin{gathered} \varphi = \arccos \frac{t_m - t_0}{A} \quad \text{(sine)} \\ \tau_f = 365 \frac{\varphi}{\pi}, \quad \tau_t = 365 - \tau_f, \quad t_y = t_m \end{gathered}",
            r"\begin{gathered} I_f = \frac{365}{\pi} \left[ A \sin \varphi - (t_m - t_0) \varphi \right] \\ I_t = I_f + 365 (t_m - t_0) \quad \text{(sine)} \end{gathered}",
            r"I_{sf} = n_f I_f, \quad I_{st} = n_t I_t",
        ],
    },
    "mechanical/H-2301": {
        "group": "freezing-heat-storage",
        "slug": "h-2301-phase-change-storage",
        "featured_case": "H-2301-V1",
        "guidance": (
            "Use this to size a store of paraffin, salt hydrate or ice, and to see how much of the heat "
            "is latent. Leave room for the liquid. Whether the heat gets in fast enough is a question for "
            "mechanical/H-2303."
        ),
        "formulas_latex": [
            r"\begin{gathered} q = c_s (t_m - t_1) + x_u r + c_l (t_2 - t_m) \\ m_x = \frac{Q}{q} \ \text{or} \ m, \quad Q_x = m_x q \end{gathered}",
            r"\begin{gathered} Q_s = m_x c_s (t_m - t_1), \quad Q_r = m_x x_u r \\ Q_l = m_x c_l (t_2 - t_m), \quad x_r = \frac{Q_r}{Q_x} \end{gathered}",
            r"V_s = \frac{m_x}{\rho_s}, \quad V_l = \frac{m_x}{\rho_l}, \quad x_V = \frac{\rho_s}{\rho_l} - 1",
            r"V_c = \frac{\max(V_s, V_l)}{1 - x_g}, \quad q_V = \frac{Q_x}{V_c}",
        ],
    },
    "mechanical/H-2303": {
        "group": "freezing-heat-storage",
        "slug": "h-2303-phase-change-plate",
        "featured_case": "H-2303-V1",
        "guidance": (
            "Use this for devices that work for minutes and then rest. A thin layer keeps the plate cool, "
            "a thick one lasts longer; a filler of about half the layer stores the most heat for a "
            "permitted rise, but less already helps much."
        ),
        "formulas_latex": [
            r"k_e = \varphi k_f + (1 - \varphi) k",
            r"q_A = (1 - \varphi) \rho r s, \quad \tau = \frac{q_A}{q}",
            r"\Delta t = \frac{q s}{k_e}, \quad t_p = t_m + \Delta t",
            r"\varphi_b = \frac{1}{2} - \frac{k}{2 (k_f - k)} \ge 0",
            r"s_a = \frac{k_e \Delta t_a}{q}, \quad \tau_a = \frac{(1 - \varphi) \rho r s_a}{q}",
        ],
    },
    "mechanical/H-3401": {
        "group": "convection",
        "slug": "h-3401-water-steam-transport",
        "featured_case": "H-3401-V1",
        "guidance": (
            "Use this for the properties of water and steam that the other calculations of this group ask "
            "for. Take the mean temperature of wall and fluid. Enthalpy and entropy are in "
            "mechanical/P-123, air in mechanical/H-3402."
        ),
        "formulas_latex": [
            r"\tau = \frac{T}{647.096\ \mathrm{K}}, \quad \delta = \frac{\rho}{322\ \mathrm{kg/m^3}}, \quad T = t + 273.15",
            r"\mu = \frac{100 \sqrt{\tau}}{\sum H_i / \tau^i} \exp \left[ \delta \sum_i \sum_j H_{ij} \left( \frac{1}{\tau} - 1 \right)^i (\delta - 1)^j \right] \mathrm{\mu Pa\,s}",
            r"k = \frac{\sqrt{\tau}}{\sum L_k / \tau^k} \exp \left[ \delta \sum_i \sum_j L_{ij} \left( \frac{1}{\tau} - 1 \right)^i (\delta - 1)^j \right] + k_2",
            r"k_2 = 177.8514\, \delta \frac{c}{R} \frac{\tau}{\mu} Z(y), \quad y = \frac{\xi}{0.4\ \mathrm{nm}}, \quad \xi = 0.13\ \mathrm{nm} \left( \frac{\Delta \chi}{0.06} \right)^{0.63 / 1.239}",
            r"Z = \frac{2}{\pi y} \left[ \left( 1 - \frac{1}{\kappa} \right) \arctan y + \frac{y}{\kappa} - 1 + \exp \frac{-1}{1 / y + y^2 / (3 \delta^2)} \right], \quad \kappa = \frac{c}{c_v}",
            r"\Delta \chi = \delta \left[ \zeta(T, \delta) - \zeta(970.644\ \mathrm{K}, \delta) \frac{1.5}{\tau} \right] \ge 0, \quad \zeta = \left( \frac{\partial \delta}{\partial (p / 22.064\ \mathrm{MPa})} \right)_T",
            r"\nu = \frac{\mu}{\rho}, \quad a = \frac{k}{\rho c}, \quad Pr = \frac{\mu c}{k}, \quad \beta = -\frac{1}{\rho} \left( \frac{\partial \rho}{\partial T} \right)_p",
        ],
    },
    "mechanical/H-4103": {
        "group": "thermal-radiation",
        "slug": "h-4103-concentric-cylinders",
        "featured_case": "H-4103-V1",
        "guidance": (
            "Use this for the exchange factors of an annular gap that is open or closed at its ends, then "
            "feed them into mechanical/H-4004. For a gap that is long beside its width the factor from "
            "inner to outer cylinder is 1."
        ),
        "formulas_latex": [
            r"R_1 = \frac{D_1}{2 L}, \quad R_2 = \frac{D_2}{2 L}, \quad A = R_2 + R_1, \quad B = R_2 - R_1",
            r"\begin{gathered} F_{12} = \frac{1}{\pi R_1} \left[ \frac{R_2^2 - R_1^2 - 1}{2} \arccos \frac{R_1}{R_2} + \pi R_1 - \frac{\pi A B}{2} \right. \\ \left. - 2 R_1 \arctan \sqrt{R_2^2 - R_1^2} + \sqrt{(1 + A^2)(1 + B^2)} \arctan \sqrt{\frac{(1 + A^2) B}{(1 + B^2) A}} \right] \end{gathered}",
            r"\begin{gathered} F_{22} = \frac{1}{\pi R_2} \left[ \pi (R_2 - R_1) + \arccos \frac{R_1}{R_2} + 2 R_1 \arctan \left( 2 \sqrt{R_2^2 - R_1^2} \right) \right. \\ \left. - \sqrt{1 + 4 R_2^2} \arctan \frac{\sqrt{(1 + 4 R_2^2)(R_2^2 - R_1^2)}}{R_1} \right] \end{gathered}",
            r"F_{21} = F_{12} \frac{A_1}{A_2}, \quad F_{13} = \frac{1 - F_{12}}{2}, \quad F_{23} = \frac{1 - F_{21} - F_{22}}{2}",
            r"F_{31} = F_{13} \frac{A_1}{A_3}, \quad F_{32} = F_{23} \frac{A_2}{A_3}, \quad F_{34} = 1 - F_{31} - F_{32}",
            r"A_1 = \pi D_1 L, \quad A_2 = \pi D_2 L, \quad A_3 = \frac{\pi (D_2^2 - D_1^2)}{4}",
        ],
    },
    "mechanical/H-4105": {
        "group": "thermal-radiation",
        "slug": "h-4105-small-surface-factor",
        "featured_case": "H-4105-V1",
        "guidance": (
            "Use this for the radiation on a sensor, a person, a bolt or one point of a wall. Add the "
            "factors of several targets that do not cover each other. Between whole surfaces use "
            "mechanical/H-4101 or H-4102."
        ),
        "formulas_latex": [
            r"\begin{gathered} F_{d2} = f(x_2, y_2) - f(x_1, y_2) - f(x_2, y_1) + f(x_1, y_1) \quad \text{(parallel rectangle)} \\ f = \frac{1}{2 \pi} \left[ \frac{x}{\sqrt{1 + x^2}} \arctan \frac{y}{\sqrt{1 + x^2}} + \frac{y}{\sqrt{1 + y^2}} \arctan \frac{x}{\sqrt{1 + y^2}} \right] \\ x_1 = \frac{a_0}{c}, \quad x_2 = \frac{a_0 + a}{c}, \quad y_1 = \frac{b_0}{c}, \quad y_2 = \frac{b_0 + b}{c} \end{gathered}",
            r"\begin{gathered} F_{d2} = g(x_2, y_2) - g(x_1, y_2) - g(x_2, y_1) + g(x_1, y_1) \quad \text{(perpendicular rectangle)} \\ g = \frac{1}{2 \pi} \left[ \arctan x - \frac{1}{\sqrt{1 + y^2}} \arctan \frac{x}{\sqrt{1 + y^2}} \right] \end{gathered}",
            r"F_{d2} = \frac{1}{2} \left( 1 - \frac{Z - 2 r^2}{\sqrt{Z^2 - 4 e^2 r^2}} \right), \quad Z = c^2 + e^2 + r^2 \quad \text{(parallel disc)}",
            r"F_{d2} = \frac{c}{2 e} \left( \frac{Z}{\sqrt{Z^2 - 4 e^2 r^2}} - 1 \right), \quad e \ge r \quad \text{(perpendicular disc)}",
            r"\begin{gathered} F_{d2} = G \left( \frac{l_0 + l}{r} \right) - G \left( \frac{l_0}{r} \right), \quad H = \frac{c}{r} \quad \text{(cylinder)} \\ G = \frac{1}{\pi H} \arctan \frac{\lambda}{\sqrt{H^2 - 1}} + \frac{\lambda}{\pi} \left[ \frac{X - 2 H}{H \sqrt{X Y}} \arctan \sqrt{\frac{X (H - 1)}{Y (H + 1)}} - \frac{1}{H} \arctan \sqrt{\frac{H - 1}{H + 1}} \right] \\ X = (1 + H)^2 + \lambda^2, \quad Y = (1 - H)^2 + \lambda^2 \end{gathered}",
            r"F_{d2} = \frac{\cos \theta}{S^2}, \quad S = \frac{c}{r}, \quad \cos \theta \ge \frac{1}{S} \quad \text{(sphere)}",
            r"\begin{gathered} F_{d2} = -\frac{\sqrt{S^2 - 1} \sin \theta}{\pi S^2} C + \frac{1}{\pi} \arctan \frac{C \sin \theta}{\sqrt{S^2 - 1}} + \frac{\cos \theta}{\pi S^2} \left[ \pi - \arccos \left( \sqrt{S^2 - 1} \cot \theta \right) \right] \\ C = \sqrt{1 - (S^2 - 1) \cot^2 \theta}, \quad |\cos \theta| < \frac{1}{S} \quad \text{(sphere)} \end{gathered}",
            r"E = F_{d2}\, \varepsilon_2 \sigma T_2^4, \quad T_2 = t_2 + 273.15",
        ],
    },
    "mechanical/H-4106": {
        "group": "thermal-radiation",
        "slug": "h-4106-tube-rows-radiation",
        "featured_case": "H-4106-V1",
        "guidance": (
            "Use this for tubes in front of a refractory wall or in the exit of a furnace. One row at "
            "twice the diameter before an insulated wall already catches 88 %. Radiation of the gas in "
            "between comes from mechanical/H-4203."
        ),
        "formulas_latex": [
            r"x = \frac{D}{s}, \quad F_1 = 1 - \sqrt{1 - x^2} + x \arctan \frac{\sqrt{1 - x^2}}{x}",
            r"F_n = 1 - (1 - F_1)^n",
            r"F_e = F_n + (1 - F_n) F_n \ \text{(reradiating)}, \quad F_n \ \text{(open)}",
            r"x_A = \frac{n \pi D}{s}, \quad \frac{1}{F_g} = \frac{1}{\varepsilon_1} - 1 + \frac{1}{F_e} + \frac{1 / \varepsilon_2 - 1}{x_A}",
            r"q_1 = F_g \sigma (T_1^4 - T_2^4), \quad q_2 = \frac{q_1}{x_A}, \quad T = t + 273.15",
        ],
    },
    "mechanical/H-4109": {
        "group": "thermal-radiation",
        "slug": "h-4109-cavity-emissivity",
        "featured_case": "H-4109-V1",
        "guidance": (
            "Use this for sight holes, blind holes drilled to measure a temperature and calibration "
            "sources. A hole six diameters deep in oxidised steel is almost black. For the exchange "
            "inside a cavity use mechanical/H-4004."
        ),
        "formulas_latex": [
            r"A_w = \pi D L + \frac{\pi D^2}{4} + \frac{\pi (D^2 - d^2)}{4}, \quad A_o = \frac{\pi d^2}{4} \quad \text{(cylinder)}",
            r"A_w = \frac{\pi D}{2} \sqrt{L^2 + \frac{D^2}{4}}, \quad A_o = \frac{\pi D^2}{4} \quad \text{(cone)}",
            r"A_w = \frac{\pi D^2}{2} \left( 1 + \sqrt{1 - \frac{d^2}{D^2}} \right), \quad A_o = \frac{\pi d^2}{4} \quad \text{(sphere)}",
            r"A_w = A_a, \quad A_o = A_b \quad \text{(areas)}, \quad x_A = \frac{A_o}{A_w}",
            r"\varepsilon_e = \frac{1}{1 + x_A (1 / \varepsilon - 1)}",
            r"P = A_o \varepsilon_e \sigma T^4, \quad T_r = \varepsilon_e^{1/4} T, \quad T = t + 273.15",
        ],
    },
    "mechanical/H-4201": {
        "group": "thermal-radiation",
        "slug": "h-4201-mean-beam-length",
        "featured_case": "H-4201-V1",
        "guidance": (
            "Use this before mechanical/H-4202 and H-4203, which ask for the mean beam length. For a "
            "furnace chamber of odd shape take other with its volume and its wall area."
        ),
        "formulas_latex": [
            r"V = \frac{\pi D^3}{6}, \quad A = \pi D^2 \quad \text{(sphere)}",
            r"V = \frac{\pi D^2 l}{4}, \quad A = \pi D l + \frac{\pi D^2}{2} \quad \text{(cylinder)}",
            r"V = \frac{\pi D^2}{4}, \quad A = \pi D \quad \text{(long cylinder, per metre)}",
            r"V = l b H, \quad A = 2 (l b + b H + H l) \quad \text{(box)}",
            r"V = b, \quad A = 2 \quad \text{(slab, per area)}",
            r"V = s_1 s_2 - \frac{\pi D^2}{4}, \quad A = \pi D \quad \text{(tube bank, per tube and metre)}",
            r"V = V_o, \quad A = A_o \quad \text{(other)}",
            r"L_0 = \frac{4 V}{A}, \quad L = C L_0",
        ],
    },
    "mechanical/H-4202": {
        "group": "thermal-radiation",
        "slug": "h-4202-gas-emissivity",
        "featured_case": "H-4202-V1",
        "guidance": (
            "Use this for clean flue gas of oil and gas firing. Partial pressure is the volume share "
            "times the total pressure, so 10 % at 1 atm is 10.13 kPa. The mean beam length comes from "
            "mechanical/H-4201, the heat to the walls from H-4203."
        ),
        "formulas_latex": [
            r"X = (p_w + p_c) L, \quad x_w = \frac{p_w}{p_w + p_c}",
            r"\varepsilon_g(X, T) = \sum_{i=1}^{3} a_i \left( 1 - e^{-k_i X} \right), \quad a_i = \sum_{j=1}^{4} b_{ij} T^{j-1}",
            r"k_i, b_{ij}: \ \text{linear in} \ x_w \ \text{between} \ 0, \tfrac{1}{2}, \tfrac{2}{3}, 1",
            r"\alpha_g = \varepsilon_g \left( X \frac{T_w}{T_g}, T_w \right) \sqrt{\frac{T_g}{T_w}}, \quad T = t + 273.15",
            r"q_g = \varepsilon_g \sigma T_g^4",
        ],
    },
    "mechanical/H-4203": {
        "group": "thermal-radiation",
        "slug": "h-4203-gas-to-wall",
        "featured_case": "H-4203-V1",
        "guidance": (
            "Use this for heating chambers, boiler passes and waste heat boilers with clean gas, and add "
            "the coefficient of convection to get the whole heat flux. Above about 900 °C and with beam "
            "lengths of a metre radiation is the larger part."
        ),
        "formulas_latex": [
            r"\varepsilon_g, \alpha_g \ \text{from} \ p_w, p_c, L, t_g, t_w",
            r"q_b = \varepsilon_g \sigma T_g^4 - \alpha_g \sigma T_w^4, \quad T = t + 273.15",
            r"q_r = \frac{\varepsilon_w q_b}{1 - (1 - \alpha_g)(1 - \varepsilon_w)}",
            r"h_r = \frac{q_r}{t_g - t_w}, \quad q = q_r + h_c (t_g - t_w), \quad Q = q A",
        ],
    },
    "mechanical/H-4302": {
        "group": "thermal-radiation",
        "slug": "h-4302-sun-tilted-surface",
        "featured_case": "H-4302-V1",
        "guidance": (
            "Use this for the irradiance that solar gain, sunlit surfaces and panels need. The direction "
            "of sun and surface counts clockwise from north. Position of the sun and irradiances come "
            "from weather data of the site and hour."
        ),
        "formulas_latex": [
            r"\cos \theta = \sin \gamma_s \cos \beta + \cos \gamma_s \sin \beta \cos(a_s - a_w)",
            r"G_b = G_n \ \text{or} \ \frac{G_h - G_d}{\sin \gamma_s}, \quad G_0 = G_b \sin \gamma_s + G_d",
            r"G_1 = G_b \max(\cos \theta, 0)",
            r"G_2 = G_d \frac{1 + \cos \beta}{2}",
            r"G_3 = \rho_g G_0 \frac{1 - \cos \beta}{2}",
            r"G = G_1 + G_2 + G_3",
        ],
    },
    "mechanical/H-3209": {
        "group": "convection",
        "slug": "h-3209-surface-condensation-rate",
        "featured_case": "H-3209-V1",
        "guidance": (
            "Use this for the water and the extra heat on cooling coils, cold pipes and tanks. First "
            "check with the dew point whether anything condenses. The coefficient of convection comes "
            "from a calculation of this group."
        ),
        "formulas_latex": [
            r"\begin{gathered} g = \frac{h_c}{c_p Le^{2/3}} (m_a - m_s) \ge 0 \\ c_p = 1006\ \mathrm{J/(kg\,K)}, \quad Le = 0.847 \end{gathered}",
            r"m = \frac{18.02 x}{18.02 x + 28.96 (1 - x)}, \quad x_a = \frac{\varphi p_{sat}(t_a)}{p}, \quad x_s = \frac{p_{sat}(t_s)}{p}",
            r"\begin{gathered} q_l = g r, \quad r = 2.466 - 0.107 \frac{t_s - 15}{45}\ \mathrm{MJ/kg} \\ r = 2.837\ \mathrm{MJ/kg} \quad (t_s < 0) \end{gathered}",
            r"q_s = h_c (t_a - t_s), \quad q = q_l + q_s, \quad x_s = \frac{q_s}{q}, \quad h_t = \frac{q}{t_a - t_s}",
            r"g = 0 \quad \text{when} \ p_{sat}(t_s) \ge \varphi p_{sat}(t_a)",
        ],
    },
    "mechanical/H-5101": {
        "group": "equipment-insulation",
        "slug": "h-5101-insulated-vessel-loss",
        "featured_case": "H-5101-V1",
        "guidance": (
            "Use this for the heat balance of a vessel and to see whether supports and bare parts matter "
            "more than thickness. The conductance of supports comes from mechanical/H-5205, that of pins "
            "from H-5103, the coefficient outside from H-4008."
        ),
        "formulas_latex": [
            r"Q_1 = \frac{\pi L (t_w - t_a)}{\frac{\ln(D_o / D)}{2 k} + \frac{1}{h D_o}}, \quad D_o = D + 2 s",
            r"Q_2 = \frac{2 (t_w - t_a)}{\frac{s}{k \sqrt{A_i A_e}} + \frac{1}{h A_e}}",
            r"A = \pi a^2 \left( 1 + \frac{1 - e^2}{e} \operatorname{artanh} e \right), \quad e^2 = 1 - \frac{c^2}{a^2} \quad \text{(ellipsoidal)}",
            r"Q_b = h_b A_b (t_w - t_a), \quad Q_s = G_s (t_w - t_a)",
            r"\begin{gathered} Q = Q_1 + Q_2 + Q_b + Q_s, \quad x_b = \frac{Q_b + Q_s}{Q} \\ x_Q = \frac{Q}{Q_1 + Q_2}, \quad t_s = t_a + \frac{Q_1}{h \pi D_o L} \end{gathered}",
        ],
    },
    "mechanical/H-5102": {
        "group": "equipment-insulation",
        "slug": "h-5102-flat-insulation-thickness",
        "featured_case": "H-5102-V1",
        "guidance": (
            "Use this for ducts, boiler walls, filters and large tanks. Give the limit of the heat flux, "
            "of the surface temperature, or both. Pipes are in mechanical/P-803 to P-805, the most "
            "economic thickness in P-806."
        ),
        "formulas_latex": [
            r"s_q = k \left( \frac{|t_w - t_a|}{q_m} - \frac{1}{h_i} - \frac{1}{h} \right)",
            r"s_t = k \left( \frac{t_w - t_a}{h (t_m - t_a)} - \frac{1}{h_i} - \frac{1}{h} \right)",
            r"s = \max(s_q, s_t, 0)",
            r"q = \frac{t_w - t_a}{1/h_i + s_u/k + 1/h}, \quad s_u = s_c \ \text{or} \ s",
            r"t_s = t_a + \frac{q}{h}, \quad t_i = t_w - \frac{q}{h_i}, \quad q_0 = \frac{t_w - t_a}{1/h_i + 1/h}, \quad Q = q A",
            r"\frac{1}{h_i} = 0 \quad \text{(wall temperature given)}",
        ],
    },
    "mechanical/H-5103": {
        "group": "equipment-insulation",
        "slug": "h-5103-insulation-support-rings",
        "featured_case": "H-5103-V1",
        "guidance": (
            "Use this for the rings, rails and pins that hold insulation and cladding. Pins alone, with "
            "one estimate, are in mechanical/H-1007. The truth lies between the bounds: near the upper "
            "one below sheet metal, near the lower one below a coat of plaster."
        ),
        "formulas_latex": [
            r"\varphi_p = \frac{n \pi d^2}{4}, \quad \varphi_b = l b, \quad \varphi = \varphi_p + \varphi_b",
            r"q_0 = \frac{t_w - t_a}{s/k + 1/h}",
            r"q_1 = (t_w - t_a) \left( \frac{1 - \varphi}{s/k + 1/h} + \frac{\varphi_p}{s/k_p + 1/h} + \frac{\varphi_b}{s/k_b + 1/h} \right)",
            r"k_e = (1 - \varphi) k + \varphi_p k_p + \varphi_b k_b, \quad q_2 = \frac{t_w - t_a}{s/k_e + 1/h}",
            r"x_1 = \frac{q_1}{q_0} - 1, \quad x_2 = \frac{q_2}{q_0} - 1",
            r"t_p = t_w - (t_w - t_a) \frac{s/k_p}{s/k_p + 1/h}, \quad t_b \ \text{likewise with} \ k_b",
        ],
    },
    "mechanical/H-5105": {
        "group": "equipment-insulation",
        "slug": "h-5105-is14164-insulation-loss",
        "featured_case": "H-5105-V1",
        "guidance": (
            "Use this where the Indian code of practice applies, or to compare its surface coefficients "
            "with others. Take the conductivity of each layer at the mean of its two faces: run once, "
            "read the temperatures, correct and run again."
        ),
        "formulas_latex": [
            r"Q = \frac{t_o - t_a}{\sum d_i / k_i + 1/F} \quad \text{(flat)}",
            r"\begin{gathered} Q = \frac{t_o - t_a}{\sum \frac{d_n}{2 k_i} \ln \frac{D_i}{D_{i-1}} + \frac{1}{F}} \quad \text{(cylinder)} \\ D_0 = d_e, \quad D_i = D_{i-1} + 2 d_i, \quad d_n = \max D_i, \quad Q_L = \pi d_n Q \end{gathered}",
            r"F = h_r + h_c, \quad Q = F (t_s - t_a)",
            r"h_r = 4.876 \cdot 10^{-8} \varepsilon \frac{(t_s + 273)^4 - (t_a + 273)^4}{t_s - t_a}",
            r"\begin{gathered} h_c = 2.71 \cdot 1.15 \left( \frac{1}{39.37 d_m} \right)^{0.2} \left( \frac{0.55}{T_{av}} \right)^{0.181} \\ \cdot |t_s - t_a|^{0.266} \, 1.8^{1.266} \sqrt{\frac{196.85 V}{68.9} + 1} \end{gathered}",
            r"T_{av} = \frac{t_s + t_a}{2} + 273.15, \quad d_m = \min(d_n, 0.6\ \mathrm{m})",
            r"1\ \mathrm{kcal/(m^2\,h\,K)} = 1.163\ \mathrm{W/(m^2\,K)}",
        ],
    },
    "mechanical/H-5107": {
        "group": "equipment-insulation",
        "slug": "h-5107-insulation-cladding-quantities",
        "featured_case": "H-5107-V1",
        "guidance": (
            "Use this for quotations, orders and the weight that the vessel has to carry. Add nozzles, "
            "manholes and supports one by one. Rules of a contract may count heads and fittings with "
            "factors of their own."
        ),
        "formulas_latex": [
            r"a = \frac{D}{2} + s, \quad V_1 = \pi \left( a^2 - \frac{D^2}{4} \right) L, \quad A_1 = 2 \pi a L",
            r"\begin{gathered} V_2 = \frac{4 \pi}{3} \left[ a^2 \left( \frac{D}{4} + s \right) - \frac{D^3}{16} \right] \quad \text{(ellipsoidal)} \\ A_2 = 2 \pi a^2 \left( 1 + \frac{1 - e^2}{e} \operatorname{artanh} e \right), \quad e^2 = 1 - \left( \frac{D/4 + s}{a} \right)^2 \end{gathered}",
            r"V_2 = \frac{4 \pi}{3} \left( a^3 - \frac{D^3}{8} \right), \quad A_2 = 4 \pi a^2 \quad \text{(hemispherical)}",
            r"V_2 = 2 \pi a^2 s, \quad A_2 = 2 \pi a^2 + 4 \pi a s \quad \text{(flat)}",
            r"V = V_1 + V_2, \quad A = A_1 + A_2, \quad V_w = V (1 + w), \quad A_w = A (1 + w)",
            r"m = \rho V, \quad m_c = \rho_c s_c A, \quad m_t = m + m_c",
        ],
    },
    "mechanical/H-5109": {
        "group": "equipment-insulation",
        "slug": "h-5109-bare-surface-payback",
        "featured_case": "H-5109-V1",
        "guidance": (
            "Use this to rank bare valves, flanges and stripped pipes of a survey. The coefficient of a "
            "hot bare surface contains much radiation: take it from mechanical/H-4008. The best thickness "
            "is in P-806 and H-5111."
        ),
        "formulas_latex": [
            r"Q_b = h_b A |t_w - t_a|",
            r"\begin{gathered} Q_i = \frac{A |t_w - t_a|}{R + 1/(h x_o)}, \quad R = \frac{s}{k}, \ x_o = 1 \quad \text{(flat)} \\ R = \frac{D}{2 k} \ln x_o, \ x_o = 1 + \frac{2 s}{D} \quad \text{(cylinder)} \end{gathered}",
            r"x = 1 - \frac{Q_i}{Q_b}, \quad E = \frac{(Q_b - Q_i) \tau}{\eta}",
            r"S = E c_E, \quad K_b = \frac{Q_b \tau c_E}{\eta}, \quad T = \frac{C}{S}, \quad m_{CO_2} = f E",
        ],
    },
    "mechanical/H-5111": {
        "group": "equipment-insulation",
        "slug": "h-5111-added-insulation-thickness",
        "featured_case": "H-5111-V1",
        "guidance": (
            "Use this when a plant thinks about a second layer. Look at the saving first: new cladding "
            "and scaffolding often eat it up unless the cladding has to be renewed anyway. New insulation "
            "from the bare pipe is in mechanical/P-806."
        ),
        "formulas_latex": [
            r"q(x) = \frac{|t_w - t_a|}{R_0 + R(x) + 1/(h x_o)}",
            r"\begin{gathered} R_0 = \frac{s_0}{k_0}, \quad R = \frac{x}{k}, \quad x_o = 1 \quad \text{(flat)} \\ R_0 = \frac{D}{2 k_0} \ln \frac{D_1}{D}, \quad R = \frac{D}{2 k} \ln \frac{D_o}{D_1}, \quad x_o = \frac{D_o}{D} \quad \text{(cylinder)} \\ D_1 = D + 2 s_0, \quad D_o = D_1 + 2 x \end{gathered}",
            r"C(x) = c_V V(x) + c_A x_o + c_F, \quad V = x \ \text{or} \ \frac{D_o^2 - D_1^2}{4 D}",
            r"K(x) = \frac{q(x) \tau c_E}{\eta} + b C(x) \to \min",
            r"x = \sqrt{\frac{|t_w - t_a| \tau c_E k}{\eta b c_V}} - k \left( R_0 + \frac{1}{h} \right) \quad \text{(flat)}",
            r"K_0 = \frac{q_0 \tau c_E}{\eta}, \quad S = K_0 - K, \quad T = \frac{C \eta}{(q_0 - q) \tau c_E}",
        ],
    },
    "mechanical/H-5113": {
        "group": "equipment-insulation",
        "slug": "h-5113-vessel-standing-cooldown",
        "featured_case": "H-5113-V1",
        "guidance": (
            "Use this for tanks and vessels left without heat overnight, over a weekend or during a "
            "repair. The heat of the vessel is small beside that of a liquid but not beside that of a "
            "gas. A pipe is in mechanical/P-809."
        ),
        "formulas_latex": [
            r"G = \frac{A}{s/k + 1/h} + G_b, \quad C = m c + m_v c_v, \quad T = \frac{C}{G}",
            r"t = t_a + (t_0 - t_a) e^{-\tau / T}, \quad \Delta t = t - t_0",
            r"Q_0 = G (t_0 - t_a), \quad E = C (t_0 - t)",
            r"\tau_m = T \ln \frac{t_0 - t_a}{t_m - t_a}, \quad P = G (t_m - t_a)",
        ],
    },
    "mechanical/H-5201": {
        "group": "equipment-insulation",
        "slug": "h-5201-cold-insulation-moisture",
        "featured_case": "H-5201-V1",
        "guidance": (
            "Use this to see how fast cold insulation gets wet and whether a barrier is worth its price. "
            "The thickness that keeps the surface dry comes first, from mechanical/P-804 or H-5203. The "
            "barrier needed for a given life is in H-5202."
        ),
        "formulas_latex": [
            r"t(z) = t_s + z (t_c - t_s), \quad t_s = t_a + (t_c - t_a) \frac{1/(h x_o)}{1/(h x_o) + R}",
            r"\begin{gathered} R = \frac{s}{k}, \quad R_v = \frac{s}{\delta}, \quad x_o = 1 \quad \text{(flat)} \\ R = \frac{D}{2 k} \ln x_o, \quad R_v = \frac{D}{2 \delta} \ln x_o, \quad x_o = 1 + \frac{2 s}{D} \quad \text{(cylinder)} \end{gathered}",
            r"p_a = \min \left[ \varphi p_{sat}(t_a), \, p_{sat}(t_s) \right]",
            r"g = \max_{z} \frac{p_a - p_{sat}(t(z))}{R_b / x_o + z R_v}",
            r"m_w = g \tau, \quad x_w = \frac{m_w}{1000\ \mathrm{kg/m^3} \cdot V}",
            r"x_c = z s \ \text{(flat)}, \quad x_c = \frac{D_o}{2} \left( 1 - x_o^{-z} \right) \ \text{(cylinder)}",
        ],
    },
    "mechanical/H-5202": {
        "group": "equipment-insulation",
        "slug": "h-5202-vapor-barrier-resistance",
        "featured_case": "H-5202-V1",
        "guidance": (
            "Use this to write the permeance of the barrier into a specification. Closed cell insulation "
            "needs less than fibrous insulation, which hardly resists vapour at all. What gets in with a "
            "given barrier is in mechanical/H-5201."
        ),
        "formulas_latex": [
            r"g_m = \frac{x_m \cdot 1000\ \mathrm{kg/m^3} \cdot V}{\tau}",
            r"g = \max_{z} \frac{p_a - p_{sat}(t(z))}{R_b / x_o + z R_v}",
            r"g(R_b) = g_m, \quad W_b = \frac{1}{R_b}, \quad R_b = 0 \ \text{where} \ g(0) \le g_m",
            r"x_0 = \frac{g(0) \tau}{1000\ \mathrm{kg/m^3} \cdot V}, \quad x_R = \frac{R_b}{x_o R_v}",
        ],
    },
    "mechanical/H-5203": {
        "group": "equipment-insulation",
        "slug": "h-5203-hot-cold-service-insulation",
        "featured_case": "H-5203-V1",
        "guidance": (
            "Use this for equipment that is hot in one step and cold in another. When the cold side "
            "governs, a small margin above the dew point costs much thickness in damp climates. Single "
            "service is in mechanical/P-803 and P-804."
        ),
        "formulas_latex": [
            r"X_h = \frac{k_h}{h} \left( \frac{t_h - t_1}{t_m - t_1} - 1 \right)",
            r"X_c = \frac{k_c}{h} \left( \frac{t_2 - t_c}{t_2 - t_d - \Delta t_d} - 1 \right)",
            r"s = X \ \text{(flat)}, \quad \left( \frac{D}{2} + s \right) \ln \left( 1 + \frac{2 s}{D} \right) = X \ \text{(cylinder)}",
            r"s = \max(s_h, s_c)",
            r"\begin{gathered} t_{s1} = t_1 + \frac{t_h - t_1}{1 + h X(s) / k_h} \\ t_{s2} = t_2 - \frac{t_2 - t_c}{1 + h X(s) / k_c} \end{gathered}",
            r"q_1 = h (t_{s1} - t_1), \quad q_2 = h (t_2 - t_{s2})",
        ],
    },
    "mechanical/H-5205": {
        "group": "equipment-insulation",
        "slug": "h-5205-cold-support-leak",
        "featured_case": "H-5205-V1",
        "guidance": (
            "Use this for legs and saddles with a block of wood or dense foam, and take the conductance "
            "found into mechanical/H-5101. Make the block longer, not only the insulation thicker, when "
            "the outer end gets wet."
        ),
        "formulas_latex": [
            r"R_i = \frac{l_i}{k_i A_i}, \quad R = \sum R_i + \frac{1}{G_e}",
            r"Q_1 = \frac{t_a - t_w}{R}, \quad Q = n Q_1, \quad G = \frac{n}{R}",
            r"t_i = t_w + Q_1 \sum_{j \le i} R_j, \quad t_e = t_n",
        ],
    },
    "mechanical/H-5301": {
        "group": "equipment-insulation",
        "slug": "h-5301-skin-contact-temperature",
        "featured_case": "H-5301-V1",
        "guidance": (
            "Use this to compare materials of handles, covers and rails and to see why wood of 80 °C can "
            "be touched and steel cannot. Quick limits without a model are in mechanical/H-5302. Where a "
            "safety standard applies, its limits govern."
        ),
        "formulas_latex": [
            r"F(\tau) = \frac{b}{b + b_h} \left[ \operatorname{erfc} \xi - e^{\kappa X + \kappa^2 a_h \tau} \operatorname{erfc} \left( \xi + \kappa \sqrt{a_h \tau} \right) \right], \quad \xi = \frac{X}{2 \sqrt{a_h \tau}}",
            r"b = \sqrt{k \rho c}, \quad b_h = \frac{k_h}{\sqrt{a_h}}, \quad \kappa = \frac{H (b + b_h)}{b k_h}",
            r"\begin{gathered} t_x = t_h + F (t_o - t_h), \quad t_m = t_h + \frac{t_p - t_h}{F} \\ F(\tau_p) = \frac{t_p - t_h}{t_o - t_h} \end{gathered}",
            r"t_e = t_h + \frac{b}{b + b_h} (t_o - t_h)",
            r"k_h = 0.54\ \mathrm{W/(m\,K)}, \quad a_h = 1.3 \cdot 10^{-7}\ \mathrm{m^2/s}, \quad X = 0.25\ \mathrm{mm}",
        ],
    },
    "mechanical/H-5302": {
        "group": "equipment-insulation",
        "slug": "h-5302-touch-temperature-limits",
        "featured_case": "H-5302-V1",
        "guidance": (
            "Use this for the first choice of material and temperature of handles, knobs and covers, hot "
            "or cold. The factor of the material counts: metals conduct the heat into the hand, plastics "
            "do not. Other contact conditions are in mechanical/H-5301."
        ),
        "formulas_latex": [
            r"Y = \frac{1}{\sqrt{k \rho c}} \quad [\mathrm{cm^2\,K\,\sqrt{s}/cal}]",
            r"t_{max} = a Y + b \ \text{(hot)}, \quad t_{min} = a Y + b \ \text{(cold)}",
            r"a, b: \ \text{tables 1 and 2 of the source, by time}",
            r"t_{max}(10\ \mathrm{s}) \le t_{max}(5\ \mathrm{s})",
            r"\Delta t_1 = t_{max} - t_o, \quad \Delta t_2 = t_o - t_{min}",
        ],
    },
    "mechanical/H-6106": {
        "group": "freezing-heat-storage",
        "slug": "h-6106-tank-freeze-protection",
        "featured_case": "H-6106-V1",
        "guidance": (
            "Use this for fire water, process and drinking water tanks in winter. Compare the time "
            "without heat with the time a repair may take. Lines and gauges at the tank need tracing of "
            "their own, see mechanical/P-809."
        ),
        "formulas_latex": [
            r"G = \frac{A}{s/k + 1/h} + G_b, \quad Q = G (t_h - t_a)",
            r"P = S \max \left[ Q - m_i c (t_i - t_h), 0 \right], \quad c = 4220\ \mathrm{J/(kg\,K)}",
            r"\begin{gathered} t_e = \frac{G t_a + m_i c t_i}{G + m_i c} \\ \tau_0 = \frac{m c}{G + m_i c} \ln \frac{t_h - t_e}{-t_e} \quad (t_e < 0) \end{gathered}",
            r"\tau_i = \frac{x_i m \cdot 333.3\ \mathrm{kJ/kg}}{-G t_a - m_i c t_i}",
            r"m_n = \frac{Q}{c (t_i - t_h)} \quad (t_i > t_h)",
        ],
    },
    "mechanical/H-6107": {
        "group": "freezing-heat-storage",
        "slug": "h-6107-open-water-surface",
        "featured_case": "H-6107-V1",
        "guidance": (
            "Use this for basins, pools, quench baths and warm ponds. Evaporation is most of the loss of "
            "warm water, so a cover saves more than insulation of the walls. The coefficient of "
            "convection comes from mechanical/H-3201 or another of the group."
        ),
        "formulas_latex": [
            r"g = \frac{h_c}{c_p Le^{2/3}} (m_s - m_a), \quad c_p = 1006\ \mathrm{J/(kg\,K)}, \quad Le = 0.847",
            r"q_e = g r, \quad r = 2.466 - 0.107 \frac{t_s - 15}{45}\ \mathrm{MJ/kg}",
            r"q_c = h_c (t_s - t_a), \quad q_r = \varepsilon \sigma (T_s^4 - T_k^4)",
            r"q = q_e + q_c + q_r - q_g, \quad x_e = \frac{q_e}{q_e + q_c + q_r}",
            r"Q = q A, \quad G = g A, \quad v = \frac{g}{1000\ \mathrm{kg/m^3}}",
        ],
    },
    "mechanical/H-6204": {
        "group": "transient-heating",
        "slug": "h-6204-thermal-response-test",
        "featured_case": "H-6204-V1",
        "guidance": (
            "Use this to evaluate the test before a field of borehole heat exchangers is sized, or a "
            "heated needle in soil or food. Leave out the first hours and look at the scatter. Move the "
            "start time: the conductivity should hardly change."
        ),
        "formulas_latex": [
            r"t_j = m \ln \tau_j + n_0 \quad (\tau_j \ge \tau_1) \quad \text{least squares}",
            r"k = \frac{Q}{4 \pi H m}, \quad a = \frac{k}{C}, \quad \tau_1 = \frac{5 r^2}{a}",
            r"R_b = \frac{H}{Q} (n_0 - t_0) - \frac{1}{4 \pi k} \left( \ln \frac{4 a}{r^2} - 0.5772 \right)",
            r"\begin{gathered} s_t = \sqrt{\frac{\sum (t_j - m \ln \tau_j - n_0)^2}{n - 2}} \\ s_m = \frac{s_t}{\sqrt{\sum (\ln \tau_j - \overline{\ln \tau})^2}}, \quad s_k = \frac{k s_m}{m} \end{gathered}",
        ],
    },
    "mechanical/H-1401": {
        "group": "heat-conduction",
        "slug": "h-1401-contact-conductance",
        "featured_case": "H-1401-V1",
        "guidance": (
            "Use this for bolted plates, clamped fins and dry joints. Compare the range of the "
            "correlations with the resistance of the parts: if it matters, fill the gap and go on with "
            "mechanical/H-1402."
        ),
        "formulas_latex": [
            r"k_s = \frac{2 k_1 k_2}{k_1 + k_2}, \quad x_p = \frac{p}{Y}, \quad H = 3 Y",
            r"h_H = \frac{2}{3 \pi} \frac{k_s}{30\ \mathrm{\mu m}} x_p",
            r"\begin{gathered} S = \frac{15\ \mathrm{\mu m}}{i} \ (i \le 10\ \mathrm{\mu m}), \quad \left( \frac{30\ \mathrm{\mu m}}{i} \right)^{1/3} \ (i \le 30\ \mathrm{\mu m}), \quad \text{else} \ 1 \\ z = \frac{S x_p}{3} \end{gathered}",
            r"\begin{gathered} h_M = 0.118 \frac{k_s}{40\ \mathrm{\mu m}} z^{0.66} \quad (z \le 0.01) \\ h_M = 0.32 \frac{k_s}{40\ \mathrm{\mu m}} \left( \frac{x_p}{3} \right)^{0.86} \quad (z > 0.01) \end{gathered}",
            r"h_B = 1.06 \frac{k_s}{30\ \mathrm{\mu m}} \frac{p}{H}",
            r"h_g = \frac{k_g}{\frac{2}{3} i}",
            r"\begin{gathered} h_1 = \min(h_H, h_M, h_B) + h_g, \quad h_2 = \max(h_H, h_M, h_B) + h_g \\ h = (h_H h_M h_B)^{1/3} + h_g \end{gathered}",
            r"r = \frac{1}{h}, \quad l_e = \frac{k_s}{h}, \quad R = \frac{r}{A}, \quad \Delta t = Q R",
        ],
    },
    "mechanical/H-1402": {
        "group": "heat-conduction",
        "slug": "h-1402-interface-filler",
        "featured_case": "H-1402-V1",
        "guidance": (
            "Use this for grease, pads, foils, adhesive and gap fillers. The largest lever is the "
            "thickness, then the wetted share; a better conductivity comes last. Dry joints are in "
            "mechanical/H-1401."
        ),
        "formulas_latex": [
            r"r_1 = \frac{s}{k} + 2 r_f",
            r"r = \frac{1}{\frac{x}{r_1} + \frac{(1 - x) k_v}{s}}, \quad x_v = \frac{r}{r_1}, \quad x_b = \frac{s / k}{r_1}",
            r"R = \frac{r}{A}, \quad h = \frac{1}{r}, \quad q = \frac{Q}{A}, \quad \Delta t = q r",
            r"s_m: \quad \Delta t(s_m) = \Delta t_m",
        ],
    },
    "mechanical/H-1405": {
        "group": "heat-conduction",
        "slug": "h-1405-spreading-resistance",
        "featured_case": "H-1405-V1",
        "guidance": (
            "Use this for a chip, module or stud in the middle of a heat sink base. A thicker base "
            "spreads better but adds its own resistance: vary the thickness and look for the least total. "
            "Off centre or with several sources use mechanical/H-1406."
        ),
        "formulas_latex": [
            r"\begin{gathered} a = \frac{a_1}{2} \ \text{or} \ \sqrt{\frac{a_1 b_1}{\pi}}, \quad b = \frac{a_2}{2} \ \text{or} \ \sqrt{\frac{a_2 b_2}{\pi}} \\ \varepsilon = \frac{a}{b}, \quad \tau = \frac{t}{b}, \quad Bi = \frac{h b}{k} \end{gathered}",
            r"R_1 = \frac{t / k + 1 / h}{\pi b^2}",
            r"R_s = \frac{4}{\pi k a \varepsilon} \sum_n \frac{J_1^2(\delta_n \varepsilon)}{\delta_n^3 J_0^2(\delta_n)} \varphi_n, \quad J_1(\delta_n) = 0",
            r"\varphi_n = \frac{\delta_n + Bi \tanh(\delta_n \tau)}{\delta_n \tanh(\delta_n \tau) + Bi}",
            r"R_x = \frac{2}{\pi k a} \sum_n \frac{J_1(\delta_n \varepsilon)}{\delta_n^2 J_0^2(\delta_n)} \varphi_n",
            r"\begin{gathered} R_a = \frac{(1 - \varepsilon)^{1.5} \varphi_c}{2 \sqrt{\pi} k a}, \quad R_b = \frac{(1 - \varepsilon) \varphi_c}{\pi k a} \\ \varphi_c = \varphi_n \ \text{with} \ \delta_c = \pi + \frac{1}{\sqrt{\pi} \varepsilon} \end{gathered}",
            r"\begin{gathered} R_m = R_1 + R_s, \quad R_t = R_1 + R_x, \quad x_s = \frac{R_x}{R_t} \\ t_m = t_k + Q R_m, \quad t_x = t_k + Q R_t \end{gathered}",
        ],
    },
    "mechanical/H-1406": {
        "group": "heat-conduction",
        "slug": "h-1406-several-heat-sources",
        "featured_case": "H-1406-V1",
        "guidance": (
            "Use this to place power modules on a cold plate or heat sink: move the hottest source away "
            "from its neighbours or toward the middle and compare. One source in the middle is quicker in "
            "mechanical/H-1405."
        ),
        "formulas_latex": [
            r"t(x, y) = t_k + \frac{Q}{a b} \left( \frac{t}{k} + \frac{1}{h} \right) + \sum_{m, n} A_{mn} \cos \frac{m \pi x}{a} \cos \frac{n \pi y}{b}",
            r"A_{mn} = \sum_i \frac{Q_i}{l_i w_i} c_m(i) c_n(i) \frac{\varphi(\beta)}{k \beta}, \quad \beta = \pi \sqrt{\left( \frac{m}{a} \right)^2 + \left( \frac{n}{b} \right)^2}",
            r"c_m(i) = \frac{4}{m \pi} \cos \frac{m \pi x_i}{a} \sin \frac{m \pi l_i}{2 a}, \quad c_0(i) = \frac{l_i}{a}, \quad c_n(i) \ \text{likewise}",
            r"\varphi(\beta) = \frac{k \beta + h \tanh(\beta t)}{k \beta \tanh(\beta t) + h}",
            r"\text{mean:} \quad \cos \frac{m \pi x_i}{a} \frac{\sin u}{u}, \quad u = \frac{m \pi l_i}{2 a}",
            r"t_p = t_k + \frac{Q}{a b h}, \quad \Delta t_n: \ \text{the same sum without the source itself}",
        ],
    },
    "mechanical/H-8001": {
        "group": "furnaces",
        "slug": "h-8001-furnace-wall-layers",
        "featured_case": "H-8001-V1",
        "guidance": (
            "Use this for flat walls, roofs and doors. Check that each brick stays below its limit: "
            "insulation behind a hot brick makes the brick hotter. The thickness for a given shell "
            "temperature is in mechanical/H-8003."
        ),
        "formulas_latex": [
            r"k(t) = k_i + b_i t, \quad K(t) = k_i t + \frac{b_i t^2}{2}",
            r"K(t_{i-1}) - K(t_i) = q d_i, \quad t_0 = t_h",
            r"q_o(t) = h_c (t - t_a) + \varepsilon \sigma (T^4 - T_a^4)",
            r"q = q_o(t_s), \quad t_s: \ \text{behind the last layer}",
            r"h_u = h_c, \ \text{or natural convection on a vertical wall of height} \ H",
            r"\begin{gathered} Q = q A, \quad h = \frac{q}{t_s - t_a}, \quad R = \frac{t_h - t_s}{q} \\ x_r = \frac{\varepsilon \sigma (T_s^4 - T_a^4)}{q} \end{gathered}",
        ],
    },
    "mechanical/H-8002": {
        "group": "furnaces",
        "slug": "h-8002-kiln-shell-loss",
        "featured_case": "H-8002-V1",
        "guidance": (
            "Use this for rotary kilns, converters, lined pipes and round furnaces. A worn brick shows as "
            "a hot shell: vary the thickness until the measured temperature comes out. For wind give the "
            "coefficient of convection."
        ),
        "formulas_latex": [
            r"k(t) = k_i + b_i t, \quad K(t) = k_i t + \frac{b_i t^2}{2}",
            r"K(t_{i-1}) - K(t_i) = \frac{q_L}{2 \pi} \ln \frac{D_i}{D_{i-1}}, \quad t_0 = t_h",
            r"D_i = D_{i-1} + 2 d_i, \quad D_0 = D, \quad D_o: \ \text{after the last layer}",
            r"q_o(t) = h_c (t - t_a) + \varepsilon \sigma (T^4 - T_a^4)",
            r"q_L = \pi D_o q_o(t_s), \quad q_s = q_o(t_s), \quad q_h = \frac{q_L}{\pi D}, \quad Q = q_L L",
            r"h_u = h_c, \ \text{or natural convection on a horizontal cylinder}",
        ],
    },
    "mechanical/H-8003": {
        "group": "furnaces",
        "slug": "h-8003-lining-thickness",
        "featured_case": "H-8003-V1",
        "guidance": (
            "Use this to size one layer of a lining, most often the insulating one. The result is a "
            "thickness to round up to bricks or boards on sale. Then check the whole wall with "
            "mechanical/H-8001."
        ),
        "formulas_latex": [
            r"k(t) = k_i + b_i t, \quad K(t) = k_i t + \frac{b_i t^2}{2}",
            r"q_o(t) = h_c (t - t_a) + \varepsilon \sigma (T^4 - T_a^4)",
            r"q = q_o(t_m), \ \text{or} \ q_m \ \text{with} \ q_o(t_s) = q_m; \ \text{the smaller of the two}",
            r"K(t_{i-1}) - K(t_i) = q d_i \quad (i < n), \ \text{ending at} \ t_1",
            r"K(t_{i-1}) = K(t_i) + q d_i \quad (i > n), \ \text{ending at} \ t_2",
            r"d_n = \frac{K_n(t_1) - K_n(t_2)}{q}, \quad k_m = \frac{q d_n}{t_1 - t_2}, \quad \Delta d = d_n - d_{n,given}",
        ],
    },
    "mechanical/H-8004": {
        "group": "furnaces",
        "slug": "h-8004-refractory-anchor-tip",
        "featured_case": "H-8004-V1",
        "guidance": (
            "Use this to choose the length and the alloy of anchors. The shell temperature comes from "
            "mechanical/H-8001. A long anchor holds better but its tip runs hotter: keep the cover found "
            "here."
        ),
        "formulas_latex": [
            r"\nabla^2 T = 0, \quad T(0) = t_s, \quad T(d) = t_h, \quad \left. \frac{\partial T}{\partial r} \right|_{r_c} = 0, \quad r_c = \frac{1}{\sqrt{\pi n}}",
            r"\begin{gathered} t = t_s + G z + \sum_j a_j \sin(\lambda_j z) \frac{F_j(r)}{F_j(r_a)}, \quad \lambda_j = \frac{j \pi}{d}, \quad r_a = \frac{D_a}{2} \\ F_j = K_0(\lambda_j r) + I_0(\lambda_j r) \frac{K_1(\lambda_j r_c)}{I_1(\lambda_j r_c)} \end{gathered}",
            r"(k_x \pi r_a^2 t')' = 2 \pi r_a k \sum_j a_j \lambda_j \sin(\lambda_j z) \frac{-F_j'}{F_j}, \quad k_x = k_a \ (z \le l), \ \text{else} \ k",
            r"G = \frac{t_h - t_s}{d}, \quad t_x = t_s + G l, \quad t_t = t(l)",
            r"Q_a = \frac{(k_a - k) \pi r_a^2 (t_t - t_s)}{d}",
            r"q_0 = k G, \quad q_a = n Q_a, \quad x_a = \frac{q_a}{q_0}",
            r"l_m: \ t_t(l_m) = t_l, \quad c = d - l_m",
        ],
    },
    "mechanical/H-8005": {
        "group": "furnaces",
        "slug": "h-8005-shell-dew-point",
        "featured_case": "H-8005-V1",
        "guidance": (
            "Use this for lined flues, sulfur furnaces and incinerators. The shell must be warm in a "
            "winter storm and still not too hot on a calm summer day. If both cannot be met, change the "
            "lining inside."
        ),
        "formulas_latex": [
            r"k(t) = k_i + b_i t, \quad K(t) = k_i t + \frac{b_i t^2}{2}",
            r"K(t_{i-1}) - K(t_i) = q d_i, \quad t_s: \ \text{behind the last layer}",
            r"t_o = t_s - \frac{q s}{k_o}, \quad q = h_c (t_o - t_a) + \varepsilon \sigma (T_o^4 - T_a^4)",
            r"\text{cold:} \ t_a = t_1, \ h_c = h_1; \quad \text{hot:} \ t_a = t_2, \ h_c = h_2",
            r"\Delta t_1 = t_{s1} - t_d, \quad \Delta t_2 = t_m - t_{s2}",
            r"s_n: \ t_{s1}(s_n) = t_d + \Delta t_d, \ \text{zero where the bare shell is warm enough}",
        ],
    },
    "mechanical/H-8007": {
        "group": "furnaces",
        "slug": "h-8007-lining-heat-storage",
        "featured_case": "H-8007-V1",
        "guidance": (
            "Use this to choose between heavy brick and light fibre for a furnace that starts and stops. "
            "Where equal_hours is longer than a run, the stored heat costs more than the wall loses."
        ),
        "formulas_latex": [
            r"k(t) = k_i + b_i t, \quad K(t) = k_i t + \frac{b_i t^2}{2}",
            r"q, \ t_i: \ \text{steady state as in mechanical/H-8001}",
            r"t_{mi} = \frac{\int t \, k(t) \, dt}{\int k(t) \, dt} \quad \text{over the layer}",
            r"e = \sum \rho_i c_i d_i (t_{mi} - t_0), \quad E = e A, \quad m = A \sum \rho_i d_i",
            r"t_m = t_0 + \frac{e}{\sum \rho_i c_i d_i}, \quad Q = q A, \quad \tau_e = \frac{E}{Q}",
            r"E_z = z x_l E, \quad E_w = Q \tau, \quad x_z = \frac{E_z}{E_z + E_w}",
        ],
    },
    "mechanical/H-8101": {
        "group": "furnaces",
        "slug": "h-8101-furnace-opening-radiation",
        "featured_case": "H-8101-V1",
        "guidance": (
            "Use this for doors, slots, peepholes and charging openings. The deeper the opening, the less "
            "gets out. Air that is drawn in through the same opening is in mechanical/H-8102."
        ),
        "formulas_latex": [
            r"q_b = \sigma (T_f^4 - T_a^4), \quad Q_o = n \varphi A q_b, \quad A_e = \varphi A",
            r"\begin{gathered} F(x): \ \text{view factor between the two ends} \\ \text{of an opening of depth} \ x, \quad F_d = F(d) \end{gathered}",
            r"\begin{gathered} F_{ei} = F(x_i) - F(x_i + \delta), \quad P: \ \text{perimeter} \\ F_{ij} = \frac{A}{P \delta} \left[ F(g) - 2 F(g + \delta) + F(g + 2 \delta) \right] \end{gathered}",
            r"\begin{gathered} J_i = F_{ie} + \sum_j F_{ij} J_j, \quad F_{ie} = \frac{A}{P \delta} F_{ei} \\ \text{(furnace side 1, room side 0)} \end{gathered}",
            r"\varphi = F_d + \sum_i J_i F_{ei} \ \text{(room side)}",
            r"Q = Q_o x_t (1 - x_s), \quad E = Q \tau",
        ],
    },
    "mechanical/H-8102": {
        "group": "furnaces",
        "slug": "h-8102-furnace-air-leak",
        "featured_case": "H-8102-V1",
        "guidance": (
            "Use this to see what a leak costs and at which draught it stops. Raise the furnace pressure "
            "until the level of zero pressure lies at the sill. Radiation through the same opening is in "
            "mechanical/H-8101."
        ),
        "formulas_latex": [
            r"\rho_a = \frac{p}{R T_a}, \quad \rho_f = \frac{p}{R T_f}, \quad R = 287.05\ \mathrm{J/(kg\,K)}",
            r"\Delta p(z) = (\rho_a - \rho_f) g (z_u - z), \quad z_u = z_0 \ \text{or} \ \frac{\Delta p}{(\rho_a - \rho_f) g}",
            r"\begin{gathered} m_a = C b \int \sqrt{2 \rho_a \Delta p} \, dz \quad (\Delta p > 0) \\ m_g = C b \int \sqrt{-2 \rho_f \Delta p} \, dz \quad (\Delta p < 0) \end{gathered}",
            r"\int \sqrt{z_u - z} \, dz = \frac{2}{3} (z_u - z)^{3/2} \quad \text{between the edges}",
            r"Q_a = x_t m_a [i(t_g) - i(t_a)], \quad Q_g = x_t m_g [i(t_f) - i(t_a)], \quad i: \ \text{enthalpy of air}",
            r"P = \frac{Q_a}{\eta_a}, \quad E = P \tau, \quad V_a = \frac{m_a}{\rho_a}",
        ],
    },
    "mechanical/H-8103": {
        "group": "furnaces",
        "slug": "h-8103-furnace-heat-balance",
        "featured_case": "H-8103-V1",
        "guidance": (
            "Use this to bring the losses of a furnace together. The losses come from mechanical/H-8001 "
            "(walls), H-8101 and H-8102 (openings) and H-8106 (cooling water). The flue gas is most often "
            "the largest: see H-8104 and H-8105."
        ),
        "formulas_latex": [
            r"H_a = H_u + n_a i_a(t_c) - \sum n_j i_j(t_g), \quad i: \ \text{enthalpy above 25 °C}",
            r"n_j, \ H_u: \ \text{as in mechanical/H-8104}",
            r"\begin{gathered} Q_l = Q_w + Q_o + Q_c + Q_r \\ P = (Q_u + Q_l) \frac{H_u}{H_a}, \quad \eta_a = \frac{H_a}{H_u} \end{gathered}",
            r"\eta_u = \frac{Q_u}{P}, \quad \eta_o = \eta_u \frac{H_u}{H_o}, \quad m_f = \frac{P}{H_u}",
            r"Q_g = P (1 - \eta_a), \quad e_f = \frac{P}{m_u}",
        ],
    },
    "mechanical/H-8104": {
        "group": "furnaces",
        "slug": "h-8104-flue-gas-loss",
        "featured_case": "H-8104-V1",
        "guidance": (
            "Use this for furnaces, boilers, ovens and engines whose fuel is known. Give the oxygen "
            "measured in the dry flue gas or the excess air. What preheated air saves is in "
            "mechanical/H-8105."
        ),
        "formulas_latex": [
            r"n_{O2} = n_C + \frac{n_H}{4} + n_S - \frac{n_O}{2}, \quad n_a = \frac{(1 + e) n_{O2}}{0.209476}",
            r"\begin{gathered} \mathrm{CO_2}: n_C, \quad \mathrm{H_2O}: \frac{n_H}{2} + n_W, \quad \mathrm{SO_2}: n_S \\ \mathrm{O_2}: e \, n_{O2}, \quad \mathrm{N_2, Ar}: \ \text{of the air and fuel} \end{gathered}",
            r"\begin{gathered} H_u = \Delta H_f - n_C \Delta H_f(\mathrm{CO_2}) - \frac{n_H}{2} \Delta H_f(\mathrm{H_2O}) \\ H_o = H_u + 44.004\ \mathrm{kJ/mol} \cdot n_{H2O} \end{gathered}",
            r"\begin{gathered} i_j(t) = R T \left( -\frac{a_1}{T^2} + \frac{a_2 \ln T}{T} + a_3 + \frac{a_4 T}{2} + \frac{a_5 T^2}{3} \right. \\ \left. + \frac{a_6 T^3}{4} + \frac{a_7 T^4}{5} + \frac{b_1}{T} \right) - i_j(25\ \mathrm{°C}) \end{gathered}",
            r"Q_g = \frac{P}{H_u} \sum n_j i_j(t_g), \quad Q_r = \frac{P}{H_u} \sum n_j [i_j(t_g) - i_j(t_r)]",
            r"\eta_a = \frac{H_u + n_a i_a(t_c) - \sum n_j i_j(t_g)}{H_u}, \quad \eta_h = \eta_a \frac{H_u}{H_o}",
            r"x_s = 1 - \frac{\eta_a(e)}{\eta_a(e_2)}, \quad x_d = \frac{e \, n_{O2}}{\sum n_{j,dry}}",
        ],
    },
    "mechanical/H-8105": {
        "group": "furnaces",
        "slug": "h-8105-air-preheat-saving",
        "featured_case": "H-8105-V1",
        "guidance": (
            "Use this for recuperators and regenerative burners. The hotter the flue gas, the more "
            "preheated air saves. Lower the excess air first with mechanical/H-8104: it costs nothing."
        ),
        "formulas_latex": [
            r"\eta(t) = \frac{H_u + n_a i_a(t) - \sum n_j i_j(t_g)}{H_u}, \quad \text{as in mechanical/H-8104}",
            r"t_u = t_c \ \text{or} \ t_0 + \varepsilon_a (t_g - t_0)",
            r"x_s = 1 - \frac{\eta(t_0)}{\eta(t_u)}, \quad P_1 = P_0 (1 - x_s)",
            r"Q = \frac{P_1}{H_u} n_a [i_a(t_u) - i_a(t_0)]",
            r"\sum n_j i_j(t_2) = \sum n_j i_j(t_g) - n_a [i_a(t_u) - i_a(t_0)]",
            r"E = P_0 x_s \tau, \quad S = c_f E, \quad T_p = \frac{C}{S}",
        ],
    },
    "mechanical/H-8106": {
        "group": "furnaces",
        "slug": "h-8106-water-cooled-member",
        "featured_case": "H-8106-V1",
        "guidance": (
            "Use this for skid pipes, beams, door frames, rolls and lances. Bare pipes in a hot furnace "
            "are among the largest losses, so repair broken covers first. Hand the heat on to the balance "
            "in mechanical/H-8103."
        ),
        "formulas_latex": [
            r"q(t) = \varepsilon \sigma (T_f^4 - T^4) + h_c (t_f - t), \quad t_w = \frac{t_1 + t_2}{2}",
            r"q_0 = q(t_w), \quad Q_0 = \pi D L q_0",
            r"q_1 = \frac{t_s - t_w}{\frac{D}{2 k} \ln \left( 1 + \frac{2 s}{D} \right)} = q(t_s) \left( 1 + \frac{2 s}{D} \right)",
            r"Q = \pi D L [(1 - x_c) q_0 + x_c q_1], \quad x_s = 1 - \frac{Q}{Q_0}",
            r"\begin{gathered} V = \frac{Q}{\rho c (t_2 - t_1)}, \quad \rho c = 4.15\ \mathrm{MJ/(m^3\,K)} \\ w = \frac{V}{\pi D_i^2 / 4}, \quad P = \frac{Q}{\eta_a} \end{gathered}",
        ],
    },
    "mechanical/H-8201": {
        "group": "furnaces",
        "slug": "h-8201-billet-heating-time",
        "featured_case": "H-8201-V1",
        "guidance": (
            "Use this for slabs, billets, ingots and bars in a furnace where radiation counts. With "
            "convection alone, in air or a bath, the series in mechanical/H-2004 and H-2005 are exact."
        ),
        "formulas_latex": [
            r"\rho c \frac{\partial t}{\partial \tau} = \frac{1}{r^n} \frac{\partial}{\partial r} \left( r^n k \frac{\partial t}{\partial r} \right), \quad n = 0 \ \text{(slab)}, \ 1 \ \text{(round)}",
            r"q(t) = \varepsilon \sigma (T_f^4 - T^4) + h_c (t_f - t), \quad k \frac{\partial t}{\partial r} = q \ \text{at the surface, 0 at the core}",
            r"X = \frac{d}{2} \ \text{(both sides, round)}, \quad X = d \ \text{(one side)}",
            r"\text{40 layers, implicit steps in time}",
            r"\tau_1: \ t_{surface} = t_s; \quad \tau_2: \ t_s - t_{core} = \Delta t_m \ \text{with the surface held at} \ t_s",
            r"e = c (t_m - t_0), \quad \tau_0 = \frac{\rho c X}{n + 1} \int_{t_0}^{t_s} \frac{dt}{q(t)}",
        ],
    },
    "mechanical/H-8203": {
        "group": "furnaces",
        "slug": "h-8203-heating-element-size",
        "featured_case": "H-8203-V1",
        "guidance": (
            "Use this for wire and strip elements of resistance furnaces that heat by radiation. The "
            "resistivity and the permitted surface load come from the maker of the alloy. For heaters in "
            "liquids or air streams other limits hold."
        ),
        "formulas_latex": [
            r"R = \frac{U^2}{P}, \quad I = \frac{P}{U}, \quad L = \frac{R S}{\rho_e}, \quad S = \frac{\pi d^2}{4} \ \text{or} \ a b",
            r"A = L C, \quad C = \pi d \ \text{or} \ 2 (a + b), \quad p = \frac{P}{A}, \quad j = \frac{I}{S}",
            r"\varepsilon \sigma (T_e^4 - T_f^4) = p",
            r"p \sim \frac{1}{size^3}: \quad d_m = d \left( \frac{p}{p_m} \right)^{1/3}, \quad L_m = L \left( \frac{d_m}{d} \right)^2",
            r"p_t = \varepsilon \sigma (T_m^4 - T_f^4)",
        ],
    },
    "mechanical/H-9001": {
        "group": "cryogenic-insulation",
        "slug": "h-9001-multilayer-insulation-flux",
        "featured_case": "H-9001-V1",
        "guidance": (
            "Use this for blankets on cryogenic tanks, lines and cryostats. More layers in the same space "
            "help only up to the best density. Then add seams with installation_factor and supports from "
            "mechanical/H-9007."
        ),
        "formulas_latex": [
            r"\begin{gathered} q_s = \frac{7.30 \cdot 10^{-8} \, n^{2.63} \, T_m (T_h - T_c)}{N} \quad \text{(glass tissue)} \\ q_r = \frac{7.07 \cdot 10^{-10} \, \varepsilon (T_h^{4.67} - T_c^{4.67})}{N} \end{gathered}",
            r"\begin{gathered} q_s = \frac{2.4 \cdot 10^{-4} \, k_s n^{2.63} (T_h - T_c)}{N} \quad \text{(Dacron net)} \\ k_s = 0.017 + 7 \cdot 10^{-6} (800 - T_m) + 0.0228 \ln T_m \\ q_r = \frac{4.944 \cdot 10^{-10} \, \varepsilon (T_h^{4.67} - T_c^{4.67})}{N} \end{gathered}",
            r"q_g = 1.46 \cdot 10^4 \, \frac{p}{133.322} \, \frac{T_h^{0.52} - T_c^{0.52}}{N}, \quad T_m = \frac{T_h + T_c}{2}",
            r"q = f (q_s + q_r + q_g), \quad s = \frac{N}{n}, \quad k_e = \frac{q s}{T_h - T_c}",
            r"n_b = n \left( \frac{q_r + q_g}{1.63 \, q_s} \right)^{1/2.63}",
        ],
    },
    "mechanical/H-9003": {
        "group": "cryogenic-insulation",
        "slug": "h-9003-residual-gas-conduction",
        "featured_case": "H-9003-V1",
        "guidance": (
            "Use this to find how good the vacuum of a jacket has to be: aim for a tenth of "
            "transition_pressure or less. Radiation then leads, and shields or mechanical/H-9001 are the "
            "next step."
        ),
        "formulas_latex": [
            r"C = \frac{\gamma + 1}{\gamma - 1} \sqrt{\frac{R}{8 \pi M T_g}}",
            r"\begin{gathered} F = \frac{1}{\frac{1}{a_1} + \frac{A_1}{A_2} \left( \frac{1}{a_2} - 1 \right)} \\ \frac{A_1}{A_2} = 1, \quad \frac{D}{D + 2 s}, \quad \left( \frac{D}{D + 2 s} \right)^2 \quad \text{(plates, cylinders, spheres)} \end{gathered}",
            r"q_m = C F p \, \Delta T",
            r"\begin{gathered} q_c = \frac{k_g \Delta T}{s_e} \\ s_e = s, \quad \frac{D}{2} \ln \left( 1 + \frac{2 s}{D} \right), \quad \frac{D s}{D + 2 s} \end{gathered}",
            r"\frac{1}{q_g} = \frac{1}{q_m} + \frac{1}{q_c}, \quad p_t = p \frac{q_c}{q_m}, \quad x = \frac{q_g}{q_c}",
            r"q_r = \frac{\sigma |T_1^4 - T_2^4|}{\frac{1}{\varepsilon_1} + \frac{A_1}{A_2} \left( \frac{1}{\varepsilon_2} - 1 \right)}",
        ],
    },
    "mechanical/H-9006": {
        "group": "cryogenic-insulation",
        "slug": "h-9006-cryogenic-solid-properties",
        "featured_case": "H-9006-V1",
        "guidance": (
            "Use this to look up metals and plastics between 4 K and 300 K and to compare materials for a "
            "support: the least integral over strength wins. The heat leak of a real member is in "
            "mechanical/H-9007."
        ),
        "formulas_latex": [
            r"\log_{10} y = a + b x + c x^2 + \dots + i x^8, \quad x = \log_{10} T, \quad y = k, \ c_p",
            r"\log_{10} k_{Cu} = \frac{a + c T^{0.5} + e T + g T^{1.5} + i T^2}{1 + b T^{0.5} + d T + f T^{1.5} + h T^2}",
            r"I = \int_{T_c}^{T_h} k \, dT, \quad k_m = \frac{I}{T_h - T_c}, \quad Q = \frac{A}{L} I",
            r"\Delta h = \int_{T_c}^{T_h} c_p \, dT, \quad c_m = \frac{\Delta h}{T_h - T_c}",
        ],
    },
    "mechanical/H-9007": {
        "group": "cryogenic-insulation",
        "slug": "h-9007-cryogenic-support-leak",
        "featured_case": "H-9007-V1",
        "guidance": (
            "Use this for struts, straps, neck tubes and pipes of cold vessels. A shield cooled by "
            "nitrogen, tied to the member at the best place, saves most of the heat at the cold end. "
            "Vapour that rises along the neck is in mechanical/H-9009."
        ),
        "formulas_latex": [
            r"A = n A_1, \quad A_1 = \pi (D - s) s \ \text{(tube)}",
            r"Q_0 = \frac{A}{L} \int_{T_c}^{T_h} k \, dT",
            r"Q_c = \frac{A I_1}{x L}, \quad I_1 = \int_{T_c}^{T_i} k \, dT",
            r"Q_i = \frac{A I_2}{(1 - x) L} - Q_c, \quad I_2 = \int_{T_i}^{T_h} k \, dT",
            r"W = Q_c \left( \frac{T_h}{T_c} - 1 \right) + Q_i \left( \frac{T_h}{T_i} - 1 \right)",
            r"x_b = \frac{1}{1 + \sqrt{\frac{(T_h / T_i - 1) I_2}{(T_h / T_c - T_h / T_i) I_1}}}",
        ],
    },
    "mechanical/H-9008": {
        "group": "cryogenic-insulation",
        "slug": "h-9008-dewar-hold-time",
        "featured_case": "H-9008-V1",
        "guidance": (
            "Use this for dewars, tank containers and storage tanks. Take the insulation from "
            "mechanical/H-9001 and the supports from mechanical/H-9007. For the closed vessel read the "
            "densities and energies from one table of the fluid."
        ),
        "formulas_latex": [
            r"Q = q A + Q_s + Q_o",
            r"m_v = \frac{Q}{r} \left( 1 - \frac{\rho_v}{\rho_l} \right), \quad b = \frac{Q}{r \rho_l V}",
            r"\tau_v = \frac{(x_1 - x_2) V \rho_l r}{Q}",
            r"\rho = x_1 \rho_l + (1 - x_1) \rho_v = x_3 \rho_{l2} + (1 - x_3) \rho_{v2}",
            r"\begin{gathered} \tau_c = \frac{V (e_2 - e_1)}{Q} \\ e_1 = x_1 \rho_l u_{l1} + (1 - x_1) \rho_v u_{v1} \\ e_2 = x_3 \rho_{l2} u_{l2} + (1 - x_3) \rho_{v2} u_{v2} \end{gathered}",
        ],
    },
    "mechanical/H-9009": {
        "group": "cryogenic-insulation",
        "slug": "h-9009-vapor-cooled-support",
        "featured_case": "H-9009-V1",
        "guidance": (
            "Use this for the neck of a helium dewar, vapour cooled shields and gas cooled leads. With "
            "helium the gain is ten times and more, with nitrogen much less. Without vapour take "
            "mechanical/H-9007."
        ),
        "formulas_latex": [
            r"k A \frac{dT}{dz} = Q_c + e m c_p (T - T_c)",
            r"\frac{L}{A} = \int_{T_c}^{T_h} \frac{k \, dT}{Q_c + e m c_p (T - T_c)} \quad \text{gives} \ Q_c",
            r"m = \frac{Q_c + Q_o}{r}, \ \text{or as given}",
            r"\begin{gathered} Q_0 = \frac{A}{L} \int_{T_c}^{T_h} k \, dT, \quad Q_h = Q_c + e m c_p (T_h - T_c) \\ T_o = T_c + e (T_h - T_c) \end{gathered}",
            r"\text{constant} \ k: \quad Q_c = \frac{k A r}{L c_p} \ln \left( 1 + \frac{c_p (T_h - T_c)}{r} \right)",
        ],
    },
    "mechanical/H-9010": {
        "group": "cryogenic-insulation",
        "slug": "h-9010-cryogenic-line-cooldown",
        "featured_case": "H-9010-V1",
        "guidance": (
            "Use this to plan the first filling of a transfer line and to see whether liquid or vapour "
            "arrives in service. Short lines use close to liquid_most. The heat leak comes from "
            "mechanical/H-9001 or H-9003."
        ),
        "formulas_latex": [
            r"m_p = \pi (D - s) s L \rho + m_f, \quad E = m_p \int_{T_c}^{T_h} c \, dT",
            r"m_1 = \frac{E}{r + c_p (T_h - T_c)}, \quad m_3 = \frac{E}{r}",
            r"m_2 = m_p \int_{T_c}^{T_h} \frac{c \, dT}{r + c_p (T - T_c)}",
            r"Q = q L, \quad m_v = \frac{Q}{r}",
            r"\Delta t = \min \left( \frac{Q}{m c_l}, \Delta t_s \right), \quad x_v = \frac{\max (Q / m - c_l \Delta t_s, 0)}{r}",
        ],
    },
    "mechanical/H-9101": {
        "group": "electronics-cooling",
        "slug": "h-9101-natural-heat-sink",
        "featured_case": "H-9101-V1",
        "guidance": (
            "Use this for heat sinks without a fan. Compare fin_gap with best_gap: fins closer than that "
            "choke the air. If the resistance is still too large, a higher or wider sink helps more than "
            "thicker fins; else use a fan, mechanical/H-9102."
        ),
        "formulas_latex": [
            r"\begin{gathered} s = \frac{B - n t}{n - 1} \\ z = \frac{g \beta (T_s - T_a) s^4 Pr}{\nu^2 L} \end{gathered}",
            r"\frac{h s}{k_a} = \left( \frac{576}{z^2} + \frac{2.87}{\sqrt{z}} \right)^{-1/2}",
            r"h_o: \ \text{upright plate of height} \ L \ \text{(outer fins and tips)}",
            r"m = \sqrt{\frac{2 h}{k t}}, \quad \eta = \frac{\tanh(m H)}{m H}",
            r"\begin{gathered} Q = \Delta t \, h (n - 1)(2 H \eta + s) L \\ + \, \Delta t \, h_o (2 H \eta + n t) L + Q_r \end{gathered}",
            r"\begin{gathered} Q_r = \eta \sigma (T_s^4 - T_a^4) [\varepsilon_c (n - 1) s (L + 2 H) + \varepsilon (2 H + n t) L] \\ \frac{1}{\varepsilon_c} = 1 + \frac{(L + 2 H) s}{(2 H + s) L} \left( \frac{1}{\varepsilon} - 1 \right) \end{gathered}",
            r"s_b = \frac{2.714 \, s}{z^{1/4}}, \quad R = \frac{T_s - T_a}{Q}",
        ],
    },
    "mechanical/H-9102": {
        "group": "electronics-cooling",
        "slug": "h-9102-forced-heat-sink",
        "featured_case": "H-9102-V1",
        "guidance": (
            "Use this for sinks in a duct or with a shroud. Draw the pressure loss for a few flows into "
            "the curve of the fan: where they cross is the working point. If flow_part is large, more air "
            "helps, not more fins."
        ),
        "formulas_latex": [
            r"s = \frac{B - n t}{n - 1}, \quad v = \frac{V}{(n - 1) s H}, \quad Re = \frac{2 s v}{\nu}",
            r"\begin{gathered} \frac{h s}{k_a} = \left( N_1^{4.3} + 3.7705^{4.3} \right)^{1/4.3} \quad \text{(laminar)} \\ N_1 = 0.664 \, Pr^{1/3} \sqrt{\frac{1 + 5.6 \sqrt{x}}{x}}, \quad x = \frac{L \nu}{s^2 v} \end{gathered}",
            r"\begin{gathered} f = (1.82 \lg Re - 1.64)^{-2}, \quad Re \ge 4000 \\ \frac{2 h s}{k_a} = \frac{(f / 8)(Re - 1000) Pr}{1 + 12.7 \sqrt{f / 8} \, (Pr^{2/3} - 1)} \end{gathered}",
            r"\begin{gathered} \Delta p = (\lambda + \zeta) \frac{\rho v^2}{2}, \quad \lambda = \frac{f L}{2 s} \ \text{(turbulent)} \\ \lambda = 24 x + \left[ (6.5 \sqrt{x})^{-2.1} + 0.671^{-2.1} \right]^{-1/2.1} \ \text{(laminar)} \end{gathered}",
            r"\begin{gathered} m = \sqrt{\frac{2 h}{k t}}, \quad \eta = \frac{\tanh(m H)}{m H} \\ G = h (n - 1)(2 H \eta + s) L \end{gathered}",
            r"R = \frac{1}{W (1 - e^{-G / W})}, \quad W = \rho V c, \quad t_s = t_a + P R",
        ],
    },
    "mechanical/H-9104": {
        "group": "electronics-cooling",
        "slug": "h-9104-required-heat-sink",
        "featured_case": "H-9104-V1",
        "guidance": (
            "Use this first when a transistor, diode, module or processor needs cooling. Then design a "
            "sink for the resistance found with mechanical/H-9101, H-9102 or H-9105, and check the grease "
            "with mechanical/H-1402."
        ),
        "formulas_latex": [
            r"\begin{gathered} Q = n P + P_o, \quad t_n = t_j - P (R_c + R_i) \\ R_n = \frac{t_n - t_a}{Q} \end{gathered}",
            r"\begin{gathered} t_s = t_a + Q R_s, \quad t_c = t_s + P R_i \\ t_x = t_c + P R_c \end{gathered}",
            r"P_x = \frac{t_j - t_a - P_o R_s}{R_c + R_i + n R_s}",
        ],
    },
    "mechanical/H-9105": {
        "group": "electronics-cooling",
        "slug": "h-9105-liquid-cold-plate",
        "featured_case": "H-9105-V1",
        "guidance": (
            "Use this for milled, extruded and brazed cold plates. If flow_part is large raise the flow; "
            "if the coefficient is small use finer channels or more passes and watch the pressure loss. "
            "Single hot modules: mechanical/H-1406."
        ),
        "formulas_latex": [
            r"v = \frac{V z}{n w H}, \quad d_h = \frac{2 w H}{w + H}, \quad Re = \frac{\rho v d_h}{\mu}",
            r"\begin{gathered} Nu = \left[ Nu_d^3 + (N_1 - 0.7)^3 \right]^{1/3}, \quad f = \frac{C}{Re} \quad \text{(laminar)} \\ N_1 = 1.615 \left( \frac{C}{64} \frac{Re \, Pr \, d_h}{L} \right)^{1/3} \\ Nu_d = 2.976 \ \text{(square) to} \ 7.541, \quad C = 56.9 \ \text{to} \ 96 \end{gathered}",
            r"\begin{gathered} f = (1.82 \lg Re - 1.64)^{-2}, \quad Re \ge 4000 \\ Nu = \frac{(f / 8)(Re - 1000) Pr}{1 + 12.7 \sqrt{f / 8} \, (Pr^{2/3} - 1)} \end{gathered}",
            r"\begin{gathered} t_r = \frac{B}{n} - w, \quad m = \sqrt{\frac{2 h}{k_s t_r}}, \quad \eta = \frac{\tanh(m H)}{m H} \\ G = h n L (w + 2 H \eta) \end{gathered}",
            r"\begin{gathered} R = \frac{d}{k_s B L} + \frac{1}{W (1 - e^{-G / W})}, \quad W = \rho V c \\ t_s = t_1 + P R \end{gathered}",
            r"\Delta p = \left( \frac{f z L}{d_h} + \zeta \right) \frac{\rho v^2}{2}",
        ],
    },
    "mechanical/H-9106": {
        "group": "electronics-cooling",
        "slug": "h-9106-cabinet-ventilation",
        "featured_case": "H-9106-V1",
        "guidance": (
            "Use this to choose the fan of a cabinet, or to size vents without one. If the outside air is "
            "nearly as warm as allowed inside, ventilation cannot do it: see the closed cabinet in "
            "mechanical/H-9107."
        ),
        "formulas_latex": [
            r"m = \frac{P - Q_w}{c \, \Delta t}, \quad V = \frac{m}{\rho}, \quad V_2 = \frac{m}{\rho_2}",
            r"\Delta t = \frac{P - Q_w}{c \rho V_f} \quad \text{(given fan)}",
            r"\Delta p = (\rho - \rho_m) g H, \quad \rho_m \ \text{at} \ t_a + x_m \Delta t",
            r"A = \frac{m}{C_d} \sqrt{\frac{1 / \rho + 1 / \rho_2}{2 \Delta p}}",
        ],
    },
    "mechanical/H-9107": {
        "group": "electronics-cooling",
        "slug": "h-9107-closed-cabinet",
        "featured_case": "H-9107-V1",
        "guidance": (
            "Use this for dust and water tight cabinets. If the inside gets too warm, a fan that stirs "
            "the inside air helps at little cost; next come heat exchangers and cooling units with "
            "cooling_power. Vents are in mechanical/H-9106."
        ),
        "formulas_latex": [
            r"A = (1 + x_b) B H + 2 x_s T H + B T",
            r"P = \sum A_j q_j, \quad q_j = h_i (t_i - t_j)",
            r"q_j + \frac{Q_s}{A} = h_o (t_j - t_a) + \varepsilon \sigma (T_j^4 - T_a^4)",
            r"\begin{gathered} h_i, h_o: \ \text{natural convection} \\ \text{upright plate} \ H, \quad \text{roof} \ \frac{B T}{2 (B + T)} \end{gathered}",
            r"Q_c = P - Q_p, \quad Q_p = \sum A_j q_j \ \text{at} \ t_i = t_p",
        ],
    },
    "mechanical/H-9108": {
        "group": "electronics-cooling",
        "slug": "h-9108-thermoelectric-cooler",
        "featured_case": "H-9108-V1",
        "guidance": (
            "Use this to choose the number of modules and the current. Work near best_current, not at the "
            "largest current: more, larger modules at low current save power and shrink the hot side sink "
            "of mechanical/H-9101 or H-9102."
        ),
        "formulas_latex": [
            r"\frac{Q}{n} = \alpha I T_c - \frac{I^2 R}{2} - K (T_h - T_c)",
            r"\frac{P}{n} = \alpha I (T_h - T_c) + I^2 R, \quad U = \alpha (T_h - T_c) + I R",
            r"\begin{gathered} \alpha = \frac{U_m}{T_m}, \quad R = \frac{U_m (T_m - \Delta T_m)}{T_m I_m} \\ K = \frac{U_m I_m (T_m - \Delta T_m)}{2 T_m \Delta T_m} \end{gathered}",
            r"\begin{gathered} I_x = \frac{\alpha T_c}{R}, \quad I_b = \frac{\alpha (T_h - T_c)}{R \left( \sqrt{1 + Z T_{mean}} - 1 \right)} \\ Z = \frac{\alpha^2}{R K} \end{gathered}",
            r"Q_h = Q + P, \quad R_n = \frac{t_h - t_a}{Q_h}",
        ],
    },
    "mechanical/H-7007": {
        "group": "building-thermal-gb",
        "slug": "h-7007-decrement-and-lag",
        "featured_case": "H-7007-V1",
        "guidance": (
            "Use this to compare walls and roofs for summer: a large decrement factor and a delay of 8 to "
            "12 hours keep the peak out of the working day. The sol-air temperature comes from "
            "mechanical/H-7006, the thermal inertia of one layer from mechanical/H-7005."
        ),
        "formulas_latex": [
            r"\nu = \frac{\Theta_e}{\Theta_i}, \quad \xi = \xi_i - \xi_e",
            r"Z_{11} = Z_{22} = \cosh g, \quad Z_{12} = \frac{d_i \sinh g}{\lambda_i g}, \quad Z_{21} = \frac{\lambda_i g \sinh g}{d_i}",
            r"g = d_i \sqrt{\frac{\mathrm{i} \omega \rho_i c_i}{\lambda_i}}, \quad \omega = \frac{2 \pi}{P}",
            r"\nu e^{\mathrm{i} \omega \xi} = Z_{11} + \alpha_i Z_{12} + \frac{Z_{21} + \alpha_i Z_{22}}{\alpha_e}",
            r"D = \sum R_i S_i, \quad S_i = \sqrt{\omega \lambda_i \rho_i c_i}",
            r"K = \frac{1}{1 / \alpha_i + \sum R_i + 1 / \alpha_e}",
            r"t_{max} = t_i + \frac{K}{\alpha_i} (t_m - t_i) + \Theta_i",
        ],
    },
    "mechanical/H-7105": {
        "group": "building-thermal-gb",
        "slug": "h-7105-unbalanced-insulation",
        "featured_case": "H-7105-V1",
        "guidance": (
            "Use this in sunny cold regions to move insulation from the south to the north side without "
            "more heat loss. Take the seasonal means of the irradiance on each wall from the climate "
            "data; the thickness follows from mechanical/H-7001."
        ),
        "formulas_latex": [
            r"\begin{gathered} t_{se} = t_e + \frac{\rho_s I}{\alpha_e} \\ t_{sew} = t_e + \frac{\rho_s (I_e + I_w)}{2 \alpha_e} \end{gathered}",
            r"x = \frac{t_i - t_{sen}}{t_i - t_{ses}}",
            r"y = \frac{t_i - t_{sew}}{t_i - t_{ses}}",
            r"K_s = x K_n = y K_{ew}",
            r"q = K_s (t_i - t_{ses})",
            r"\Delta R_n = \frac{1}{K_n} - \frac{1}{K_s}, \quad \Delta R_{ew} = \frac{1}{K_{ew}} - \frac{1}{K_s}",
        ],
    },
    "mechanical/H-7201": {
        "group": "windows-shading-gb",
        "slug": "h-7201-window-transmittance",
        "featured_case": "H-7201-V1",
        "guidance": (
            "Use this for the K value of a whole window. The frame and the edge of the glass often lose "
            "more than the glass: compare the shares. Then check the frame and the edge for condensation "
            "with mechanical/H-7202."
        ),
        "formulas_latex": [
            r"K = \frac{\sum K_i A_i + \sum \psi_i l_i}{A_w}",
            r"A_w = \sum A_i, \quad f = \frac{A_f}{A_w}",
            r"Q = K A_w (t_i - t_e)",
        ],
    },
    "mechanical/H-7202": {
        "group": "windows-shading-gb",
        "slug": "h-7202-window-condensation",
        "featured_case": "H-7202-V1",
        "guidance": (
            "Use this for windows, doors and curtain walls in winter. If only the edge of the glass "
            "fails, a warm spacer helps; if the frame fails, it needs a thermal break. The K of each "
            "part, not of the whole window, goes in."
        ),
        "formulas_latex": [
            r"\theta = t_i - (t_i - t_e) \frac{K_i}{\alpha_i} \quad \left( R = \frac{1}{K_i} \right)",
            r"\theta_{min} \ge t_d(t_i, \varphi_i)",
            r"\varphi_{max} = \frac{p_s(\theta_{min})}{p_s(t_i)}",
            r"K_{max} = \frac{\alpha_i (t_i - t_d)}{t_i - t_e}",
        ],
    },
    "mechanical/H-7203": {
        "group": "windows-shading-gb",
        "slug": "h-7203-solar-heat-gain-coefficient",
        "featured_case": "H-7203-V1",
        "guidance": (
            "Use this for the solar gain of a window in summer or winter. Take g of the glass from its "
            "test report and the shading coefficient of overhangs and fins from mechanical/H-7204."
        ),
        "formulas_latex": [
            r"S_g = \frac{\sum g_i A_i}{A_w}, \quad S_f = \frac{\sum \rho_i \frac{K_i}{\alpha_e} A_i}{A_w}",
            r"S_w = S_g + S_f, \quad A_w = \sum A_i",
            r"S = SC_s S_w",
            r"Q_s = S A_w I",
        ],
    },
    "mechanical/H-7204": {
        "group": "windows-shading-gb",
        "slug": "h-7204-overhang-and-fins",
        "featured_case": "H-7204-V1",
        "guidance": (
            "Use this for one position of the sun at a time. Overhangs work on the south side, fins on "
            "the east and west sides when they turn away from the sun. The product with the window is in "
            "mechanical/H-7203."
        ),
        "formulas_latex": [
            r"s_h = L_h \left( \cos \delta \, \frac{\tan h_s}{\cos \varepsilon} + \sin \delta \right), \quad \text{sideways} \ L_h \cos \delta \, |\tan \varepsilon|",
            r"s_v = L_v |\cos t_s \tan \varepsilon - \sin t_s|, \quad \text{downwards} \ L_v \cos t_s \frac{\tan h_s}{\cos \varepsilon}",
            r"X_D = \frac{\text{sunlit area}}{W H}",
            r"X_{dh} = \frac{\alpha}{90^\circ}, \quad X_{dv} = \frac{\beta}{180^\circ}",
            r"SC = \frac{I_D X_D + 0.5 I_d X_d}{I_D + 0.5 I_d}",
            r"SC_s = SC_h SC_v",
        ],
    },
    "mechanical/H-9201": {
        "group": "heat-pipes",
        "slug": "h-9201-heat-pipe-capillary-limit",
        "featured_case": "H-9201-V1",
        "guidance": (
            "Use this first for a heat pipe with a wick: if the wick fails with the tilt given, nothing "
            "else matters. A finer wick lifts higher but passes less liquid. Take the wick from "
            "mechanical/H-9203, then check the other limits with mechanical/H-9202."
        ),
        "formulas_latex": [
            r"L_f = \frac{L + L_a}{2}, \quad L = L_e + L_a + L_c",
            r"p_c = \frac{2 \sigma \cos \varphi}{r_e}",
            r"p_b = \rho_l g (D_w \cos \beta + L \sin \beta), \quad D_w = D_v + 2 t_w",
            r"p_l = \frac{\mu_l L_f Q}{K A_w \rho_l \lambda}, \quad A_w = \frac{\pi (D_w^2 - D_v^2)}{4}",
            r"p_v = \frac{128 \mu_v L_f Q}{\pi \rho_v \lambda D_v^4}",
            r"p_c = p_b + p_l + p_v \ \text{at} \ Q = Q_c, \quad W_c = Q_c L_f",
            r"M_l = \frac{\sigma \rho_l \lambda}{\mu_l}, \quad Re_v = \frac{4 Q_c}{\pi D_v \mu_v \lambda}",
        ],
    },
    "mechanical/H-9202": {
        "group": "heat-pipes",
        "slug": "h-9202-heat-pipe-other-limits",
        "featured_case": "H-9202-V1",
        "guidance": (
            "Use this after the capillary limit of mechanical/H-9201. The sonic limit rules liquid metal "
            "pipes at start-up, entrainment open grooves, and boiling water pipes with a high heat flux. "
            "Try the radius of the hollows over its range: the boiling limit follows it closely."
        ),
        "formulas_latex": [
            r"c_v = \sqrt{\frac{\gamma R T_v}{M}}, \quad A_v = \frac{\pi D_v^2}{4}",
            r"Q_s = \frac{A_v \lambda \rho_v c_v}{\sqrt{2 (\gamma + 1)}}",
            r"Q_t = A_v \lambda \sqrt{\frac{\rho_v \sigma}{z}}",
            r"\Delta T_b = \frac{T_v}{\lambda \rho_v} \left( \frac{2 \sigma}{r_n} - p_u \right)",
            r"Q_b = \frac{2 \pi L_e k_e \Delta T_b}{\ln (D_w / D_v)}, \quad D_w = D_v + 2 t_w",
            r"q_b = \frac{Q_b}{\pi D_w L_e}",
        ],
    },
    "mechanical/H-9203": {
        "group": "heat-pipes",
        "slug": "h-9203-wick-properties",
        "featured_case": "H-9203-V1",
        "guidance": (
            "Use this to compare wicks: pumping shows which feeds the most heat in a level pipe, "
            "pore_radius which lifts the highest. The results go into mechanical/H-9201, H-9202 and "
            "H-9204."
        ),
        "formulas_latex": [
            r"\delta = \frac{1}{N} - d, \quad \varepsilon = 1 - \frac{1.05 \pi N d}{4}, \quad K = \frac{d^2 \varepsilon^3}{122 (1 - \varepsilon)^2}",
            r"r_e = \frac{d + \delta}{2} \ \text{(one layer)}, \quad r_e = \frac{\delta}{2} \ \text{(several layers)}",
            r"r_e = 0.41 \, \frac{d_s}{2}, \quad K = \frac{d_s^2 \varepsilon^3}{150 (1 - \varepsilon)^2} \quad \text{(spheres)}",
            r"r_e = \frac{1}{2} \left( d + \sqrt{\frac{32 K}{\varepsilon}} \right) \quad \text{(felt)}",
            r"\begin{gathered} r_e = w, \quad \varepsilon = \frac{w}{w + b} \quad \text{(grooves)} \\ K = \frac{\varepsilon w^2}{12} \left[ 1 - \frac{96 w}{\pi^5 a} \sum_{n = 1, 3, \dots} \frac{\tanh (n \pi a / w)}{n^5} \right] \end{gathered}",
            r"r_e = \frac{d_h}{2}, \quad K = \frac{\varepsilon d_h^2}{32} \quad \text{(holes)}",
            r"k_1 = \frac{k_s k_l}{\varepsilon k_s + (1 - \varepsilon) k_l}, \quad k_2 = (1 - \varepsilon) k_s + \varepsilon k_l",
        ],
    },
    "mechanical/H-9204": {
        "group": "heat-pipes",
        "slug": "h-9204-heat-pipe-resistance",
        "featured_case": "H-9204-V1",
        "guidance": (
            "Use this once the heat lies below the limits of mechanical/H-9201 and H-9202. Nearly all of "
            "the drop is in the two wicks: a thinner or better conducting wick, or longer ends, lowers "
            "it. Outside films come on top."
        ),
        "formulas_latex": [
            r"D_w = D - 2 s, \quad D_v = D_w - 2 t_w",
            r"\Delta T_1 = \frac{Q \ln (D / D_w)}{2 \pi k_w L_e}, \quad \Delta T_2 = \frac{Q \ln (D_w / D_v)}{2 \pi k_e L_e}",
            r"\begin{gathered} \Delta T_3 = \frac{T_v p_v}{\rho_v \lambda}, \quad p_v = \frac{128 \mu_v L_f Q}{\pi \rho_v \lambda D_v^4} \\ L_f = L_a + \frac{L_e + L_c}{2} \end{gathered}",
            r"\Delta T_4 = \Delta T_2 \frac{L_e}{L_c}, \quad \Delta T_5 = \Delta T_1 \frac{L_e}{L_c}",
            r"\Delta T = \sum_{j=1}^{5} \Delta T_j, \quad R = \frac{\Delta T}{Q}",
            r"t_e = t_v + \Delta T_1 + \Delta T_2, \quad t_c = t_v - \Delta T_3 - \Delta T_4 - \Delta T_5",
            r"k_q = \frac{4 L_f}{\pi D^2 R}",
        ],
    },
    "mechanical/H-9301": {
        "group": "temperature-measurement",
        "slug": "h-9301-thermowell-conduction",
        "featured_case": "H-9301-V1",
        "guidance": (
            "Use this to choose the immersion of a thermowell or probe, or to correct a reading. If the "
            "pipe is too narrow, put the well in an elbow or insulate its root: a root as warm as the "
            "fluid leaves no error. Coefficient from mechanical/H-3003."
        ),
        "formulas_latex": [
            r"m = \sqrt{\frac{h \pi D}{k A}}, \quad m_L = m L",
            r"A = \frac{\pi (D^2 - d^2)}{4}, \quad d = D - 2 b \ \text{(well)}, \quad A = \frac{\pi D^2}{4} \ \text{(solid)}",
            r"\psi = \frac{\cosh (m L_1)}{\cosh (m L) + m L_s \sinh (m L)}",
            r"\Delta t = \psi (t_r - t_f), \quad t_i = t_f + \Delta t",
            r"t_f = \frac{t_i - \psi t_r}{1 - \psi}",
            r"\psi |t_r - t_f| = \Delta_a \ \text{at} \ L = L_n",
        ],
    },
    "mechanical/H-9302": {
        "group": "temperature-measurement",
        "slug": "h-9302-gas-temperature-radiation",
        "featured_case": "H-9302-V1",
        "guidance": (
            "Use this for flue gas, furnaces and hot air ducts whose walls are colder than the gas. A "
            "shield, a faster stream past the sensor, a smaller wire or a shiny surface lowers the error. "
            "Conduction along the stem is in mechanical/H-9301."
        ),
        "formulas_latex": [
            r"h (T_g - T_i) = \varepsilon \sigma (T_i^4 - T_o^4), \quad T_o = T_w \ \text{(bare)}, \quad T_o = T_s \ \text{(shield)}",
            r"2 h_s (T_g - T_s) = \varepsilon_s \sigma (T_s^4 - T_w^4)",
            r"h_r = \varepsilon \sigma (T_i^2 + T_o^2)(T_i + T_o)",
            r"T_g - T_i = \frac{K_r}{\sqrt{M p_t / p_0}} \left( \frac{T_i}{555 \, \text{K}} \right)^{3.82} \left[ 1 - \left( \frac{T_w}{T_i} \right)^4 \right]",
            r"K_r = 2.5 \, d^{0.45} \ \text{(nasa\_bare)}, \quad K_r = 2.0 \, d^{0.45} \ \text{(nasa\_shielded)}",
        ],
    },
    "mechanical/H-9303": {
        "group": "temperature-measurement",
        "slug": "h-9303-recovery-correction",
        "featured_case": "H-9303-V1",
        "guidance": (
            "Use this above about Mach 0.2; below that the correction is a small part of a kelvin to a "
            "few kelvins. For hot gas correct the radiation first with mechanical/H-9302. The total "
            "temperature belongs in heat balances, the static one in properties of the gas."
        ),
        "formulas_latex": [
            r"T_t = T_s (1 + a), \quad a = \frac{\gamma - 1}{2} M_a^2",
            r"T_i = T_s (1 + r_u a), \quad \Delta t = T_t - T_i, \quad \Delta = \frac{\Delta t}{T_t}",
            r"V_g = M_a \sqrt{\frac{\gamma R T_s}{M_g}}",
            r"\Delta = 0.0030, \ 0.0116, \ 0.0230 \ \text{at} \ M_a = 0.3, \ 0.6, \ 0.9 \quad \text{(nasa\_bare)}",
            r"\Delta = 0.0010, \ 0.0020, \ 0.0030 \ \text{at} \ M_a = 0.3, \ 0.6, \ 0.9 \quad \text{(nasa\_shielded)}",
            r"r_u = 1 - \Delta \, \frac{1 + a}{a}",
        ],
    },
    "mechanical/H-9304": {
        "group": "temperature-measurement",
        "slug": "h-9304-sensor-time-constant",
        "featured_case": "H-9304-V1",
        "guidance": (
            "Use this to see whether a sensor follows a control loop, a start-up or a cycle. In a well "
            "the wall and the gap around the sensor lead: thin the wall, fill the gap or raise the flow. "
            "For any body in place of a sensor take mechanical/H-2003."
        ),
        "formulas_latex": [
            r"\begin{gathered} \tau_1 = \frac{\rho c d}{4 h} \quad \text{(wire)} \\ \tau_1 = \frac{\rho c [d^2 - (d - 2 b)^2]}{4 d h} \quad \text{(well)} \end{gathered}",
            r"\tau_1 = \frac{\tau_0}{\sqrt{M p_t / p_0}} \left( \frac{T_i}{555 \, \text{K}} \right)^{-0.18}",
            r"\tau_0 = 0.52 \, d^{1.15} \ \text{(nasa\_bare)}, \quad \tau_0 = 1.19 \, d^{1.4} \ \text{(nasa\_shielded)}",
            r"y(t) = 1 - \frac{\tau_1 e^{-t / \tau_1} - \tau_2 e^{-t / \tau_2}}{\tau_1 - \tau_2}",
            r"\Delta_w = w (\tau_1 + \tau_2), \quad 1 - y(t_a) = \frac{\Delta_a}{\Delta T}",
            r"A_r = \frac{1}{\sqrt{[1 + (\omega \tau_1)^2][1 + (\omega \tau_2)^2]}}, \quad \omega = \frac{2 \pi}{P}",
            r"t_l = \frac{\arctan (\omega \tau_1) + \arctan (\omega \tau_2)}{\omega}",
        ],
    },
    "mechanical/H-9305": {
        "group": "temperature-measurement",
        "slug": "h-9305-surface-sensor-error",
        "featured_case": "H-9305-V1",
        "guidance": (
            "Use this for thermocouples welded, glued or pressed on walls, pipes and bearings. Poor "
            "conductors such as stainless steel, plastic and brick need thin leads that first run along "
            "the surface. On copper only the contact counts."
        ),
        "formulas_latex": [
            r"G = \sum \sqrt{h \pi d_i k_i \frac{\pi d_i^2}{4}} \, \tanh (m_i L), \quad m_i = \sqrt{\frac{4 h}{k_i d_i}}",
            r"R_b = \frac{16}{3 \pi^2 k_b d_c}",
            r"R_c = \frac{r_c}{\pi d_c^2 / 4}",
            r"x = \frac{(R_b + R_c) G}{1 + (R_b + R_c) G}",
            r"t_i = t_s + x (t_a - t_s), \quad Q = G (t_i - t_a)",
        ],
    },
    "mechanical/H-1201": {
        "group": "heat-conduction",
        "slug": "h-1201-buried-body-shape-factor",
        "featured_case": "H-1201-V1",
        "guidance": (
            "Use this for buried tanks, foundations of small heaters and bodies far inside a solid. The "
            "ground needs months to reach this state, so the first weeks take more heat. Buried pipes "
            "with insulation are in mechanical/P-812."
        ),
        "formulas_latex": [
            r"Q = k S (t_1 - t_2), \quad R_t = \frac{1}{k S}, \quad r = \frac{D}{2}",
            r"S = 4 \pi r \ \text{(sphere)}, \quad S = 4 r \ \text{(disc\_on\_surface)}",
            r"S = 4 \pi r \sinh a \sum_{n=1}^{\infty} \frac{1}{\sinh (n a)}, \quad \cosh a = \frac{h}{r} \quad \text{(sphere\_below\_surface)}",
            r"S = 4 \pi r \sinh a \sum_{n=1}^{\infty} \frac{(-1)^{n+1}}{\sinh (n a)} \quad \text{(sphere\_below\_insulation)}",
            r"S = \frac{2 \pi L}{\operatorname{arcosh} (h / r)} \quad \text{(cylinder\_below\_surface)}",
            r"S = \frac{2 \pi L e}{\operatorname{artanh} e}, \quad e = \sqrt{1 - (D / L)^2}, \quad L > D \quad \text{(ellipsoid)}",
            r"S = \frac{2 \pi L e}{\arctan e}, \quad e = \sqrt{(D / L)^2 - 1}, \quad L < D \quad \text{(ellipsoid)}",
            r"q = \frac{Q}{A}",
        ],
    },
    "mechanical/H-1202": {
        "group": "heat-conduction",
        "slug": "h-1202-two-cylinders-shape-factor",
        "featured_case": "H-1202-V1",
        "guidance": (
            "Use this for a pipe that has sunk inside its casing or insulation, and for two pipes side by "
            "side in concrete or ground. The offset ratio shows how much the loss grows against a centred "
            "pipe."
        ),
        "formulas_latex": [
            r"q_L = k S_L (t_1 - t_2), \quad R_L = \frac{1}{k S_L}",
            r"S_L = \frac{2 \pi}{\operatorname{arcosh} \dfrac{D_1^2 + D_2^2 - 4 s^2}{2 D_1 D_2}} \quad \text{(inside)}",
            r"S_L = \frac{2 \pi}{\operatorname{arcosh} \dfrac{4 s^2 - D_1^2 - D_2^2}{2 D_1 D_2}} \quad \text{(side\_by\_side)}",
            r"\varphi = \frac{S_L \ln (D_2 / D_1)}{2 \pi}",
            r"\begin{gathered} g = \frac{D_2 - D_1}{2} - s \quad \text{(inside)} \\ g = s - \frac{D_1 + D_2}{2} \quad \text{(side\_by\_side)} \end{gathered}",
        ],
    },
    "mechanical/H-1205": {
        "group": "heat-conduction",
        "slug": "h-1205-rectangle-temperature-field",
        "featured_case": "H-1205-V1",
        "guidance": (
            "Use this for bars, beams and busbars whose sides have different temperatures, and to check a "
            "finite element model. A heat source raises the middle most. For a plate cooled on two faces "
            "take mechanical/H-1105."
        ),
        "formulas_latex": [
            r"t_P = w_l t_l + w_r t_r + w_u t_u + w_o t_o + \Delta t_q",
            r"w_o = \sum_{n = 1, 3, \dots} \frac{4}{n \pi} \sin \frac{n \pi x}{a} \, \frac{\sinh (n \pi y / a)}{\sinh (n \pi b / a)}",
            r"w_l + w_r + w_u + w_o = 1",
            r"\Delta t_q = \frac{q_v}{2 k} \left[ x (a - x) - \sum_{n = 1, 3, \dots} \frac{8 a^2}{(n \pi)^3} \sin \frac{n \pi x}{a} \, \frac{\cosh [n \pi (y - b / 2) / a]}{\cosh [n \pi b / (2 a)]} \right]",
            r"t_c = t_P \ \text{at} \ x = \frac{a}{2}, \ y = \frac{b}{2}",
        ],
    },
    "mechanical/H-2106": {
        "group": "transient-heating",
        "slug": "h-2106-changing-heat-flux",
        "featured_case": "H-2106-V1",
        "guidance": (
            "Use this for brakes, fire tests, welding passes and heaters that switch. Give the flux as "
            "steps; a negative one cools. For one sudden change of temperature or a film see "
            "mechanical/H-2101."
        ),
        "formulas_latex": [
            r"a = \frac{k}{\rho c}, \quad \Delta q_i = q_i - q_{i-1}, \quad q_0 = 0",
            r"t(x, \tau) = t_0 + \sum \Delta q_i F(x, \tau - \tau_{s,i})",
            r"F(x, \tau) = \frac{2}{k} \sqrt{\frac{a \tau}{\pi}} \, e^{-x^2 / (4 a \tau)} - \frac{x}{k} \operatorname{erfc} \frac{x}{2 \sqrt{a \tau}}",
            r"E = \sum q_i \tau_i",
            r"\delta = 3.65 \sqrt{a \tau}",
        ],
    },
    "mechanical/H-2306": {
        "group": "freezing-heat-storage",
        "slug": "h-2306-stratified-hot-water-tank",
        "featured_case": "H-2306-V1",
        "guidance": (
            "Use this for hot water stores that stand between charging and use. A steel wall and stirring "
            "at the inlets thicken the boundary: raise the mixing factor and compare. The loss of a mixed "
            "store is in mechanical/H-2305."
        ),
        "formulas_latex": [
            r"V = \frac{\pi D^2}{4} H, \quad H_h = f H",
            r"t_{h2} = t_a + (t_h - t_a) \exp \left[ - \frac{U (4 / D + 1 / H_h) \tau}{\rho c} \right]",
            r"t_{c2} = t_a + (t_c - t_a) \exp \left[ - \frac{4 U \tau}{D \rho c} \right]",
            r"a_e = \frac{m (k + 4 s k_w / D)}{\rho c}, \quad \sigma = 2 \sqrt{a_e \tau}",
            r"t(z) = t_{c2} + \frac{t_{h2} - t_{c2}}{2} \left[ 1 + \operatorname{erf} \frac{z - z_0}{\sigma} \right], \quad z_0 = H - H_h",
            r"\delta = 1.812 \sigma",
            r"V_u = \frac{\pi D^2}{4} (H - z_u), \quad t(z_u) = t_u",
            r"Q_u = \rho c V_u (t_m - t_c), \quad \eta = \frac{Q_u}{\rho c f V (t_h - t_c)}",
        ],
    },
    "mechanical/H-3102": {
        "group": "convection",
        "slug": "h-3102-laminar-annulus",
        "featured_case": "H-3102-V1",
        "guidance": (
            "Use this for oil in double pipes and past heater rods once the flow is developed. With both "
            "walls heated each one raises the temperature of the other. Near the inlet the coefficient is "
            "higher, so the wall is colder than given."
        ),
        "formulas_latex": [
            r"D_h = D_o - D_i, \quad \kappa = \frac{D_i}{D_o}, \quad Re = \frac{\rho v D_h}{\mu}",
            r"\frac{u}{v} = \frac{2}{M} (1 - r^2 + B \ln r), \quad B = \frac{\kappa^2 - 1}{\ln \kappa}, \quad M = 1 + \kappa^2 - B",
            r"Nu_{ii} = \frac{D_h}{k T_{ii}}, \quad Nu_{oo} = \frac{D_h}{k T_{oo}}",
            r"\frac{1}{r} \frac{\mathrm{d}}{\mathrm{d}r} \left( r \frac{\mathrm{d}T}{\mathrm{d}r} \right) \propto \frac{u}{v} \quad \text{gives} \ T_{ii}, T_{io}, T_{oi}, T_{oo}",
            r"\begin{gathered} t_{wi} - t_m = \frac{D_h}{k \, Nu_{ii}} (q_i - \theta_i q_o) \\ t_{wo} - t_m = \frac{D_h}{k \, Nu_{oo}} (q_o - \theta_o q_i) \end{gathered}",
            r"t_2 = t_1 + \frac{4 L (q_i D_i + q_o D_o)}{\rho v c (D_o^2 - D_i^2)}",
            r"\Delta p = \frac{32 \mu v L}{M D_o^2}",
            r"L_e = 0.043 \, Re \, Pr \, D_h",
        ],
    },
    "mechanical/H-3301": {
        "group": "convection",
        "slug": "h-3301-round-air-jet-cooling",
        "featured_case": "H-3301-V1",
        "guidance": (
            "Use this for a single nozzle that cools or heats a spot. Five to seven diameters is the best "
            "distance for the centre. For wide plates several jets do better: see mechanical/H-3302."
        ),
        "formulas_latex": [
            r"Nu_0 = \frac{h_0 D}{k} = 1.16 \, Re_D^{0.447} Pr^{1/3}, \quad \frac{z}{D} \le 7",
            r"Nu_0 = 0.384 \left( \frac{U_a D}{\nu} \right)^{0.569} Pr^{1/3}, \quad \frac{z}{D} > 7",
            r"U_a = U \ (z / D \le 7), \quad U_a = \min \left( 1, 6.63 \frac{D}{z} \right) U \ (z / D > 7)",
            r"Nu_m = \frac{h_m d}{k} = 0.78 \left( \frac{U_a d}{\nu} \right)^{0.55}, \quad \frac{z}{D} > 12",
            r"Q = h_m \frac{\pi d^2}{4} (t_w - t_j)",
        ],
    },
    "mechanical/H-3302": {
        "group": "convection",
        "slug": "h-3302-slot-and-array-jets",
        "featured_case": "H-3302-V1",
        "guidance": (
            "Use this for dryers, glass tempering and cooling beds. Watch the air flux and the heating of "
            "the air: a denser field of jets moves more heat but costs more fan power. The centre of one "
            "round jet is in mechanical/H-3301."
        ),
        "formulas_latex": [
            r"Nu = \frac{h_m d}{k} = 0.36 \, Re_a^{0.62}, \quad Re_a = \frac{U_a d}{\nu} \quad \text{(single\_slot)}",
            r"Nu = \frac{h_m x_n}{k} = 0.36 \, Re_a^{0.62}, \quad Re_a = \frac{U_a x_n}{\nu} \quad \text{(slot\_array)}",
            r"Nu = \frac{h_m x_n}{k} = 0.286 \, Re_a^{0.625}, \quad Re_a = \frac{U_a x_n}{\nu} \quad \text{(hole\_array)}",
            r"U_a = 2.65 \, U \sqrt{\frac{B}{z}} \ \text{(slots)}, \quad U_a = 6.63 \, U \frac{B}{z} \ \text{(holes)}",
            r"\varphi = \frac{B}{d}, \quad \varphi = \frac{B}{x_n}, \quad \varphi = \frac{\pi B^2}{4 x_n^2}",
            r"G = \rho U \varphi, \quad q = h_m (t_w - t_j), \quad \Delta t = \frac{|q|}{G c}",
        ],
    },
    "mechanical/H-6010": {
        "group": "heating-supply",
        "slug": "h-6010-heating-network-loss",
        "featured_case": "H-6010-V1",
        "guidance": (
            "Use this for district heating and long hot water mains. The loss coefficients come from the "
            "maker or from mechanical/P-812. With a low heat density a lower supply temperature saves "
            "more than thicker insulation."
        ),
        "formulas_latex": [
            r"P_s = (1 + f)(t_s - t_g) \sum U_{s,i} L_i, \quad P_r = (1 + f)(t_r - t_g) \sum U_{r,i} L_i",
            r"P_l = P_s + P_r, \quad Q_l = P_l \tau",
            r"Q_f = Q_d + Q_l, \quad \varphi = \frac{Q_l}{Q_f}, \quad \eta = \frac{Q_d}{Q_f}",
            r"q_d = \frac{Q_d}{\sum L_i}",
            r"m_w = \frac{Q_d + P_s \tau}{c (t_s - t_r) \tau}, \quad c = 4190 \, \text{J/(kg K)}",
            r"\Delta t_s = \frac{P_s}{m_w c}",
        ],
    },
    "mechanical/H-6203": {
        "group": "heating-supply",
        "slug": "h-6203-horizontal-ground-loop",
        "featured_case": "H-6203-V1",
        "guidance": (
            "Use this for the pipe of a ground source heat pump in trenches. Take the load on the ground, "
            "not on the building, for the coldest weeks in a row. The conductivity of the ground comes "
            "from a test, see mechanical/H-6204."
        ),
        "formulas_latex": [
            r"L = \frac{|Q| (R_s + R_p)}{|t_f - t_g|}, \quad L_t = \frac{L}{n}",
            r"R_s = \frac{1}{4 \pi k n} \sum_i \sum_j \left[ E_1 \left( \frac{r_{ij}^2}{4 a \tau} \right) - E_1 \left( \frac{r_{ij}'^2}{4 a \tau} \right) \right]",
            r"r_{ii} = \frac{D}{2}, \quad r_{ij} = |i - j| s, \quad r_{ij}'^2 = (|i - j| s)^2 + 4 h^2",
            r"R_{\infty} = \frac{1}{4 \pi k n} \sum_i \sum_j \ln \frac{r_{ij}'^2}{r_{ij}^2}",
            r"a = \frac{k}{\rho c}, \quad E_1(x) = \int_x^{\infty} \frac{e^{-u}}{u} \, \mathrm{d}u",
            r"A = n s L_t",
        ],
    },
    "mechanical/H-7408": {
        "group": "heating-supply",
        "slug": "h-7408-steady-heating-load",
        "featured_case": "H-7408-V1",
        "guidance": (
            "Use this for the heater of a hall, workshop or container. The largest share shows where "
            "insulation helps first. For the rules of a building code add its own surcharges and design "
            "temperatures."
        ),
        "formulas_latex": [
            r"Q = \max (Q_t + Q_v - Q_g, 0)",
            r"Q_t = (1 + f)(t_i - t_e) \sum b_i K_i A_i",
            r"Q_v = (1 - \eta) \rho c n V (t_i - t_e)",
            r"\rho = \frac{p_0}{R T_e}, \quad c = 1005 \, \text{J/(kg K)}, \quad p_0 = 101.325 \, \text{kPa}",
            r"H = \frac{Q_t + Q_v}{t_i - t_e}, \quad t_0 = t_e + \frac{Q_g}{H}, \quad q_f = \frac{Q}{A_f}",
        ],
    },
    "mechanical/H-8202": {
        "group": "transient-heating",
        "slug": "h-8202-quench-cooling-curve",
        "featured_case": "H-8202-V1",
        "guidance": (
            "Use this for thin parts in oil, water, gas or a salt bath with a coefficient that changes "
            "with the surface temperature. Compare the time between two temperatures with the limit of "
            "the steel. With a Biot number above 0.1 the core lags."
        ),
        "formulas_latex": [
            r"\rho c s \frac{\mathrm{d}t}{\mathrm{d}\tau} = -h(t) (t - t_b)",
            r"\tau = \rho c s \int_{t_1}^{t_0} \frac{\mathrm{d}t}{h(t) (t - t_b)}",
            r"v = \frac{h(t) (t - t_b)}{\rho c s}, \quad v_m = \max v, \quad q_m = \max [h (t - t_b)]",
            r"Bi = \max \frac{h s}{k}",
            r"h_m = \frac{\rho c s}{\tau} \ln \frac{t_0 - t_b}{t_1 - t_b}",
        ],
    },
    "mechanical/H-8204": {
        "group": "furnaces",
        "slug": "h-8204-induction-heating",
        "featured_case": "H-8204-V1",
        "guidance": (
            "Use this to choose the frequency and to size the supply. Steel loses its magnetism near 770 "
            "°C: run it once cold with its permeability and once hot with 1. Below a ratio of about 3 the "
            "bar hardly takes up heat."
        ),
        "formulas_latex": [
            r"\delta = \sqrt{\frac{\rho_e}{\pi f \mu_0 \mu_r}}, \quad \mu_0 = 4 \pi \times 10^{-7} \, \text{H/m}",
            r"p = H^2 \frac{\rho_e}{\delta} F",
            r"F = \operatorname{Re} \left[ (1 + \mathrm{j}) \frac{I_1(z)}{I_0(z)} \right], \quad z = \frac{(1 + \mathrm{j}) D}{2 \delta}",
            r"P = p \pi D L = m c \Delta t, \quad P_s = \frac{P}{\eta}",
            r"I N = H L",
        ],
    },
    "mechanical/H-9005": {
        "group": "cryogenic-insulation",
        "slug": "h-9005-soft-vacuum-insulation",
        "featured_case": "H-9005-V1",
        "guidance": (
            "Use this to see what a cryogenic line or tank loses when its vacuum gets worse, and to "
            "choose an insulation that forgives it. For a good vacuum with many layers take "
            "mechanical/H-9001, for the gas alone mechanical/H-9003."
        ),
        "formulas_latex": [
            r"\ln k_a \ \text{linear in} \ \ln p \ \text{between the tests}",
            r"q = \frac{k_a (t_h - t_c)}{s}, \quad Q = q A, \quad m_b = \frac{Q}{r}",
            r"\varphi = \frac{k_a(p)}{k_a(p_{min})}",
        ],
    },
    "mechanical/H-1204": {
        "group": "heat-conduction",
        "slug": "h-1204-two-arcs-shape-factor",
        "featured_case": "H-1204-V1",
        "guidance": (
            "Use this for a rod held between two contacts, or for heat that has to pass around a hole. "
            "The diameter does not matter, only the angles. Add the resistance of the contacts from "
            "mechanical/H-1401."
        ),
        "formulas_latex": [
            r"Q = k S_L L (t_1 - t_2), \quad R_t = \frac{1}{k S_L L}",
            r"k = k_i \quad \text{(rod)}, \quad k = k_e \quad \text{(around\_hole)}, \quad k = k_i + k_e \quad \text{(both)}",
            r"S_L = \frac{K(m)}{K(1 - m)}, \quad m = \frac{\sin (\alpha / 2) \sin (\beta / 2)}{\sin [(\alpha + \gamma) / 2] \sin [(\beta + \gamma) / 2]}",
            r"K(m) = \frac{\pi}{2 M(1, \sqrt{1 - m})}",
            r"\delta = 360^\circ - \alpha - \beta - \gamma",
        ],
    },
    "mechanical/H-1307": {
        "group": "fins",
        "slug": "h-1307-radiating-fin",
        "featured_case": "H-1307-V1",
        "guidance": (
            "Use this for radiators in a vacuum and for glowing fins. For a panel between two tubes give "
            "half the distance as the height. A sunlit or planet facing side needs its own sink "
            "temperature."
        ),
        "formulas_latex": [
            r"N = \frac{n \varepsilon \sigma T_b^3 L^2}{k \delta}, \quad x = \frac{r}{L}",
            r"\frac{\mathrm{d}^2 \theta}{\mathrm{d}x^2} = N (\theta^4 - \theta_s^4), \quad \theta = \frac{T}{T_b} \quad \text{(straight)}",
            r"\frac{1}{x} \frac{\mathrm{d}}{\mathrm{d}x} \left( x \frac{\mathrm{d}\theta}{\mathrm{d}x} \right) = N (\theta^4 - \theta_s^4) \quad \text{(round)}",
            r"\theta = 1 \ \text{at the base}, \quad \frac{\mathrm{d}\theta}{\mathrm{d}x} = 0 \ \text{at the tip}",
            r"\eta = \frac{Q}{n \varepsilon \sigma A_1 (T_b^4 - T_s^4)}, \quad A = n A_1",
            r"A_1 = L b \quad \text{(straight)}, \quad A_1 = \pi L (D + L) \quad \text{(round)}",
        ],
    },
    "mechanical/H-2010": {
        "group": "transient-heating",
        "slug": "h-2010-wall-heated-by-gas",
        "featured_case": "H-2010-V1",
        "guidance": (
            "Use this for walls that rely on their own mass: test chambers, gun barrels, molds, pipes "
            "when steam is let in. Compare the heated face with the limit of the material. Stresses from "
            "the difference are in mechanical/V-7015."
        ),
        "formulas_latex": [
            r"Fo = \frac{k \tau}{\rho c L^2}, \quad Bi = \frac{h L}{k}",
            r"\frac{t - t_g}{t_0 - t_g} = \sum c_n e^{-\lambda_n^2 Fo} \varphi_n",
            r"\varphi_n = \cos [\lambda_n (1 - x / L)], \quad \lambda_n \tan \lambda_n = Bi \quad \text{(plate)}",
            r"\varphi_n = J_0 \! \left( \frac{\lambda_n r}{L} \right) Y_1 \! \left( \frac{\lambda_n r_b}{L} \right) - Y_0 \! \left( \frac{\lambda_n r}{L} \right) J_1 \! \left( \frac{\lambda_n r_b}{L} \right) \quad \text{(tube)}",
            r"\pm \frac{\mathrm{d}\varphi_n}{\mathrm{d}r} = \frac{h}{k} \varphi_n \ \text{at the heated face}",
            r"q = h (t_g - t_w), \quad H = \rho c \frac{V}{A} (t_m - t_0)",
        ],
    },
    "mechanical/H-2011": {
        "group": "transient-heating",
        "slug": "h-2011-slab-uneven-source",
        "featured_case": "H-2011-V1",
        "guidance": (
            "Use this for walls that take up gamma rays or microwaves and for layers that heat up as they "
            "cure. The insulated face becomes the hottest place in the end. With cooling on both sides "
            "see mechanical/H-1105 for the final state."
        ),
        "formulas_latex": [
            r"Fo = \frac{k \tau}{\rho c L^2}, \quad Bi = \frac{h L}{k}, \quad \lambda_n \tan \lambda_n = Bi, \quad z = 1 - \frac{x}{L}",
            r"\begin{gathered} G = G_0 \quad \text{(even)} \\ G = G_L + (G_0 - G_L) z \quad \text{(linear)} \\ G = G_L (G_0 / G_L)^z \quad \text{(exponential)} \end{gathered}",
            r"t = t_s(z) + \sum \left[ (t_i - t_f) \frac{\sin \lambda_n}{\lambda_n} - \frac{g_n L^2}{k \lambda_n^2} \right] \frac{2 \lambda_n e^{-\lambda_n^2 Fo}}{\lambda_n + \sin \lambda_n \cos \lambda_n} \cos (\lambda_n z)",
            r"g_n = \int_0^1 G \cos (\lambda_n z) \, \mathrm{d}z",
            r"t_s = t_f + \frac{q_G}{h} + \frac{L^2}{k} \int_z^1 \! \int_0^{z'} G \, \mathrm{d}z'' \, \mathrm{d}z'",
            r"q_G = L \int_0^1 G \, \mathrm{d}z, \quad q = k \left. \frac{\mathrm{d}t}{\mathrm{d}x} \right|_{x = 0}",
        ],
    },
    "mechanical/H-2302": {
        "group": "freezing-heat-storage",
        "slug": "h-2302-pcm-properties",
        "featured_case": "H-2302-V1",
        "guidance": (
            "Use this to pick a material by its melting point and to feed mechanical/H-2301 and "
            "mechanical/H-2303. Paraffins conduct poorly, so thick layers need metal fins or foam. "
            "Commercial grades differ: check the data sheet."
        ),
        "formulas_latex": [
            r"\Delta v = \frac{\rho_s}{\rho_l} - 1",
            r"r_V = r \rho, \quad \rho = \min (\rho_s, \rho_l)",
            r"m = \frac{Q}{r}, \quad V = \frac{m}{\rho}",
        ],
    },
    "mechanical/H-3202": {
        "group": "convection",
        "slug": "h-3202-natural-convection-bodies",
        "featured_case": "H-3202-V1",
        "guidance": (
            "Use this for spherical tanks, bulbs, drums, sensors and odd shapes in still air or liquid. "
            "Add radiation from mechanical/H-4008. Horizontal pipes are in mechanical/P-801, plates in "
            "mechanical/H-3201."
        ),
        "formulas_latex": [
            r"Ra = \frac{g \beta |t_w - t_f| l_c^3 \rho^2 c}{\mu k}, \quad Pr = \frac{\mu c}{k}",
            r"Nu = \frac{h l_c}{k}, \quad Q = h A_w (t_w - t_f)",
            r"Nu = 2 + \frac{0.589 \, Ra^{1/4}}{[1 + (0.492 / Pr)^{9/16}]^{4/9}}, \quad l_c = D \quad \text{(sphere)}",
            r"Nu = 0.68 + \frac{0.670 \, Ra^{1/4}}{[1 + (0.492 / Pr)^{9/16}]^{4/9}}, \quad l_c = H \quad \text{(vertical\_cylinder)}",
            r"Nu = 0.52 \, Ra^{1/4}, \quad l_c = l \quad \text{(other)}",
            r"A_w = \pi D^2 \quad \text{(sphere)}, \quad A_w = \pi D H \quad \text{(vertical\_cylinder)}",
        ],
    },
    "mechanical/H-4006": {
        "group": "thermal-radiation",
        "slug": "h-4006-mirror-surfaces",
        "featured_case": "H-4006-V1",
        "guidance": (
            "Use this for vacuum flasks, cryostats and polished shells. A mirror-like shell lets less "
            "heat through than a matt one of the same emissivity, the more so the smaller the inner body. "
            "Layers in between are in mechanical/H-4003."
        ),
        "formulas_latex": [
            r"Q = \varepsilon_e A_1 \sigma (T_1^4 - T_2^4)",
            r"\frac{1}{\varepsilon_e} = \frac{1}{\varepsilon_1} + a \left( \frac{1}{\varepsilon_2} - \frac{1}{1 - \rho_s} \right) + \frac{\rho_s}{1 - \rho_s}, \quad \rho_s = s (1 - \varepsilon_2)",
            r"\frac{1}{\varepsilon_e} = \frac{1}{\varepsilon_1} + \frac{1}{\varepsilon_2} - 1 \quad (s = 1)",
            r"\frac{1}{\varepsilon_e} = \frac{1}{\varepsilon_1} + a \left( \frac{1}{\varepsilon_2} - 1 \right) \quad (s = 0)",
            r"a = \frac{A_1}{A_2} = 1, \ \frac{D_1}{D_2}, \ \left( \frac{D_1}{D_2} \right)^2",
            r"A_1 = A, \ \pi D_1 L, \ \pi D_1^2",
        ],
    },
    "mechanical/H-4007": {
        "group": "thermal-radiation",
        "slug": "h-4007-banded-emissivity",
        "featured_case": "H-4007-V1",
        "guidance": (
            "Use this when a surface is bright in one range and dark in another: metals above 1000 °C, "
            "solar coatings, white paint, glass. The result also shows how wrong a grey calculation is. "
            "Shares of a band alone are in mechanical/H-4001."
        ),
        "formulas_latex": [
            r"q = \sum \varepsilon_{ei} \left[ F_i(T_1) \sigma T_1^4 - F_i(T_2) \sigma T_2^4 \right]",
            r"\frac{1}{\varepsilon_{ei}} = \frac{1}{\varepsilon_{1i}} + a \left( \frac{1}{\varepsilon_{2i}} - 1 \right)",
            r"F_i(T) = F(\lambda_i T) - F(\lambda_{i-1} T)",
            r"\begin{gathered} \varepsilon_{1m} = \sum \varepsilon_{1i} F_i(T_1), \quad \varepsilon_{2m} = \sum \varepsilon_{2i} F_i(T_2) \\ \alpha_1 = \sum \varepsilon_{1i} F_i(T_2) \end{gathered}",
            r"q_g = \frac{\sigma (T_1^4 - T_2^4)}{1 / \varepsilon_{1m} + a (1 / \varepsilon_{2m} - 1)}",
            r"\varepsilon_e = \frac{q}{\sigma (T_1^4 - T_2^4)}",
        ],
    },
    "mechanical/H-4305": {
        "group": "thermal-radiation",
        "slug": "h-4305-flat-plate-collector",
        "featured_case": "H-4305-V1",
        "guidance": (
            "Use this to compare coatings, tube spacing and flow, and to find the temperature the "
            "collector reaches when the pump stops. The outlet has to stay below the boiling point. For "
            "drying air see mechanical/D-4308."
        ),
        "formulas_latex": [
            r"Q = F_R A [\eta_o I - U (t_i - t_a)], \quad \eta = \frac{Q}{A I}, \quad t_o = t_i + \frac{Q}{m c}",
            r"F_R = \frac{m c}{A U} \left[ 1 - \exp \left( - \frac{F_p A U}{m c} \right) \right]",
            r"F_p = \frac{1}{W U \left[ \dfrac{1}{U (D + (W - D) F)} + \dfrac{1}{\pi D_i h_i} \right]}",
            r"F = \frac{\tanh z}{z}, \quad z = \sqrt{\frac{U}{k \delta}} \, \frac{W - D}{2}",
            r"U = U_b + \frac{q_t}{t_p - t_a}, \quad t_p = t_i + \frac{Q (1 - F_R)}{A F_R U}",
            r"q_t = h_g (t_p - t_c) + \frac{\sigma (T_p^4 - T_c^4)}{1 / \varepsilon_p + 1 / \varepsilon_c - 1}",
            r"q_t = h_w (t_c - t_a) + \varepsilon_c \sigma (T_c^4 - T_a^4)",
            r"\eta_o I = U(t_s) (t_s - t_a)",
        ],
    },
    "mechanical/H-6009": {
        "group": "heating-supply",
        "slug": "h-6009-shallow-trench-pipe",
        "featured_case": "H-6009-V1",
        "guidance": (
            "Use this for lines in concrete trenches with a cover at ground level. Give one row for each "
            "thickness on offer with its installed cost; without costs only the losses are compared. "
            "Pipes laid straight in the ground are in mechanical/P-812."
        ),
        "formulas_latex": [
            r"Q = \frac{2 \pi (t_f - t_a)}{\dfrac{\ln (r_p / r)}{K_p} + \dfrac{\ln (r_i / r_p)}{K_i} + \dfrac{1}{h_a r_i}}",
            r"r = \frac{d_i}{2}, \quad r_p = \frac{d_o}{2}, \quad r_i = r_p + s_i",
            r"C_o = \frac{C_i}{P}, \quad P = \frac{1 - (1 + i)^{-n}}{i}",
            r"E = \frac{Q \tau}{1000}, \quad C_h = E c_H, \quad C_t = C_o + C_h",
            r"t_s = t_a + \frac{Q}{2 \pi r_i h_a}",
        ],
    },
    "mechanical/H-9109": {
        "group": "electronics-cooling",
        "slug": "h-9109-film-heater-watt-density",
        "featured_case": "H-9109-V1",
        "guidance": (
            "Use this to order a polyimide or silicone film heater: resistance for the lowest voltage, "
            "watt density for the highest. Air bubbles and edges that lift cause hot spots. The heat "
            "needed comes from a balance such as mechanical/H-5101."
        ),
        "formulas_latex": [
            r"R = \frac{V_1^2 d}{P_n (1 + e)} \quad \text{or} \quad R = R_g",
            r"P_1 = \frac{V_1^2}{R (1 + e)}, \quad d_1 = \frac{P_n}{P_1}",
            r"P_2 = \frac{V_2^2}{R (1 - e)}, \quad I = \frac{V_2}{R (1 - e)}",
            r"w = \frac{P_2}{A}, \quad u = \frac{w}{w_a}, \quad A_n = \frac{P_2}{w_a}",
            r"w_a = 2.25, \ 4.5, \ 9 \ \text{W/in}^2 \ \text{or} \ 0.5 \ \text{W/cm}^2",
        ],
    },
    "mechanical/H-3004": {
        "group": "convection",
        "slug": "h-3004-sphere-in-flow",
        "featured_case": "H-3004-V1",
        "guidance": (
            "Use this for balls, drops, grains and round sensors in a stream. Take the velocity relative "
            "to the body. In still air use mechanical/H-3202, in a bed of particles mechanical/H-3304."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v D}{\mu}, \quad Pr = \frac{\mu c}{k}",
            r"Nu = 2 + 0.6 \, Re^{1/2} Pr^{1/3} \quad (Re \le 1000)",
            r"Nu = 2 + (0.493 \, Re^{1/2} + 0.0011 \, Re) \left( \frac{Pr}{0.71} \right)^{1/3} \quad (Re > 1000)",
            r"h = \frac{Nu \, k}{D}, \quad f_0 = \frac{2}{Nu}",
            r"Q = h \pi D^2 (t_w - t_f)",
        ],
    },
    "mechanical/H-3006": {
        "group": "convection",
        "slug": "h-3006-recovery-temperature",
        "featured_case": "H-3006-V1",
        "guidance": (
            "Use this from about a third of the speed of sound on, where friction in the gas starts to "
            "count. Take the recovery temperature in place of the gas temperature. For a thermometer in "
            "fast gas see mechanical/H-9303."
        ),
        "formulas_latex": [
            r"r = Pr^{1/2} \quad \text{(laminar)}, \quad r = Pr^{1/3} \quad \text{(turbulent)}",
            r"a = \sqrt{(\gamma - 1) c T_f}, \quad Ma_f = \frac{v_f}{a}",
            r"t_0 = t_f + \frac{v_f^2}{2 c}",
            r"t_r = t_f + r \frac{v_f^2}{2 c}",
            r"t_x = t_f + 0.72 (t_r - t_f)",
            r"q = h (t_r - t_w), \quad q_x = h (t_f - t_w)",
        ],
    },
    "mechanical/H-3205": {
        "group": "convection",
        "slug": "h-3205-horizontal-annulus",
        "featured_case": "H-3205-V1",
        "guidance": (
            "Use this for a pipe in a casing tube, double pipes with gas between them and cable ducts. "
            "Give both emissivities, since radiation is often as large as convection. A sealed vacuum "
            "needs mechanical/H-9003."
        ),
        "formulas_latex": [
            r"Ra_L = \frac{g \beta |t_i - t_o| s^3 Pr}{\nu^2}, \quad s = \frac{D_o - D_i}{2}",
            r"\begin{gathered} Nu_i = \frac{2}{\ln \{ 1 + 2 / [ (0.5 Ra_i^{1/4})^{15} + (0.12 Ra_i^{1/3})^{15} ]^{1/15} \}} \\ Ra_i = \frac{g \beta |t_i - t_m| D_i^3 Pr}{\nu^2} \end{gathered}",
            r"\begin{gathered} Nu_o = \frac{-2}{\ln \{ 1 - 2 / [ Ra_o^{15/4} + (0.12 Ra_o^{1/3})^{15} ]^{1/15} \}} \\ Ra_o = \frac{g \beta |t_m - t_o| D_o^3 Pr}{\nu^2} \end{gathered}",
            r"Nu_i (t_i - t_m) = Nu_o (t_m - t_o)",
            r"Nu_c = \frac{2}{\ln (D_o / D_i)}, \quad \frac{1}{Nu_v} = \frac{1}{Nu_i} + \frac{1}{Nu_o}",
            r"Nu = (Nu_c^{15} + Nu_v^{15})^{1/15}, \quad k_q = \frac{Nu}{Nu_c}",
            r"Q_g = \pi k L Nu (t_i - t_o), \quad Q_c = \frac{Q_g}{k_q}",
            r"Q_r = \frac{\pi D_i L \sigma (T_i^4 - T_o^4)}{1 / \varepsilon_1 + (D_i / D_o) (1 / \varepsilon_2 - 1)}, \quad Q = Q_g + Q_r",
        ],
    },
    "mechanical/H-3304": {
        "group": "convection",
        "slug": "h-3304-packed-bed-coefficient",
        "featured_case": "H-3304-V1",
        "guidance": (
            "Use this for pebble stores, catalyst beds and grain dryers. A transfer length much shorter "
            "than the bed means that the gas leaves with the temperature of the solid. The pressure drop "
            "is in mechanical/S-6301."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho v_0 d_p}{\mu}, \quad Pr = \frac{\mu c}{k}",
            r"h = j_H c \rho v_0 Pr^{-2/3}, \quad Nu = \frac{h d_p}{k}",
            r"j_H = 1.95 \, Re^{-0.51} \ (Re < 350), \quad j_H = 1.06 \, Re^{-0.41} \ (Re \ge 350) \quad \text{(gamson)}",
            r"j_H = \frac{1.192}{[Re / (1 - \varepsilon)]^{0.41} - 1.52} \quad \text{(mcconnachie)}",
            r"j_H = \frac{1}{\varepsilon} \left( \frac{2.786}{Re} + \frac{0.3023}{Re^{0.35}} \right) \quad \text{(gupta)}",
            r"a_s = \frac{6 (1 - \varepsilon)}{d_p}, \quad h_V = h a_s, \quad L_1 = \frac{\rho v_0 c}{h_V}",
            r"t_2 = t_s + (t_1 - t_s) e^{-L / L_1}, \quad q = \rho v_0 c (t_1 - t_2)",
        ],
    },
    "mechanical/H-3305": {
        "group": "convection",
        "slug": "h-3305-packed-bed-conductivity",
        "featured_case": "H-3305-V1",
        "guidance": (
            "Use this for reactors with a bed in cooled tubes, for loose fills and hot pebble beds. The "
            "gas counts more than the solid: helium in place of air raises the value several times. "
            "Between gas and particles see mechanical/H-3304."
        ),
        "formulas_latex": [
            r"\varphi = 0.3 \, \varepsilon^{1.6} \left( \frac{k_p}{k_g} \right)^{-0.044}, \quad \varepsilon_x = \frac{\varepsilon - \varphi}{1 - \varphi}",
            r"h_r = 4 e \sigma T_b^3",
            r"k_0 = \varepsilon_x (k_g + d_p h_r) + \frac{1 - \varepsilon_x - \delta}{\dfrac{1}{k_g / \varphi + d_p h_r} + \dfrac{1 - \varphi}{k_p}} + \delta k_p",
            r"k_x = \frac{k_0}{k_g}, \quad f_r = 1 - \frac{k_0(h_r = 0)}{k_0}",
            r"k_e = k_0 + \beta_m Pr Re \, k_g",
            r"h_w = 0.18 \, Re^{0.8} \frac{k_g}{d_p}",
            r"\frac{1}{U} = \frac{1}{h_w} + \frac{D}{8 k_e}",
        ],
    },
    "mechanical/H-3403": {
        "group": "convection",
        "slug": "h-3403-gas-mixture-properties",
        "featured_case": "H-3403-V1",
        "guidance": (
            "Use this for flue gas, protective gas and gas in cylinders before a convection calculation. "
            "Averaging by shares goes wrong when light and heavy gases are mixed, such as hydrogen or "
            "helium with nitrogen."
        ),
        "formulas_latex": [
            r"f_{ij} = \frac{[1 + (\mu_i / \mu_j)^{1/2} (M_j / M_i)^{1/4}]^2}{2 \sqrt{2} \, [1 + M_i / M_j]^{1/2}}",
            r"\mu_m = \sum_i \frac{x_i \mu_i}{\sum_j x_j f_{ij}}",
            r"k_m = \sum_i \frac{x_i k_i}{\sum_j x_j f_{ij}}",
            r"M_m = \sum x_i M_i, \quad c_m = \frac{\sum x_i M_i c_i}{M_m}, \quad \mu_x = \sum x_i \mu_i",
            r"Pr = \frac{\mu_m c_m}{k_m}",
            r"\rho = \frac{p M_m}{R T}, \quad \nu = \frac{\mu_m}{\rho}",
        ],
    },
    "mechanical/H-7205": {
        "group": "windows-shading-gb",
        "slug": "h-7205-louvres-gb-50176",
        "featured_case": "H-7205-V1",
        "guidance": (
            "Use this for fixed louvres and blinds in front of windows. Turn the slats until no direct "
            "light passes, then see how much gets in by reflection. The glass behind is in "
            "mechanical/H-7203, overhangs in mechanical/H-7204."
        ),
        "formulas_latex": [
            r"\tau_{DD} = \max \left( 0, \ 1 - \frac{w |\sin (\psi + \varphi)|}{s \cos \psi} \right)",
            r"E_{fi} = \sum_n (E_{fn} \tau_s + E_{bn} \rho_b) F_{bn,fi} + E_{fi0}",
            r"E_{bi} = \sum_n (E_{fn} \rho_f + E_{bn} \tau_s) F_{fn,bi} + E_{bi0}",
            r"F_{pq} = \frac{\sum \text{crossed strings} - \sum \text{uncrossed strings}}{2 l_p}",
            r"\tau = \sum_n (E_{fn} \tau_s + E_{bn} \rho_b) F_{bn,in} + \sum_n (E_{fn} \rho_f + E_{bn} \tau_s) F_{fn,in} + F_{out,in}",
            r"\rho = \sum_n (E_{fn} \tau_s + E_{bn} \rho_b) F_{bn,out} + \sum_n (E_{fn} \rho_f + E_{bn} \tau_s) F_{fn,out}",
            r"\alpha = 1 - \tau - \rho, \quad \tau = \tau_{DD} + \tau_{Dd} \ \text{for direct light}",
            r"E_\tau = I_D (\tau_{DD} + \tau_{Dd}) + I_d \tau_d, \quad SC = \frac{E_\tau}{I_D + I_d}",
        ],
    },
    "mechanical/H-7401": {
        "group": "building-thermal-india",
        "slug": "h-7401-wall-insulation-is-3792",
        "featured_case": "H-7401-V1",
        "guidance": (
            "Use this for buildings in India without cooling. Put the insulation outside: the same layers "
            "then give a much longer time constant. Check the thermal performance index with "
            "mechanical/H-7402 as well."
        ),
        "formulas_latex": [
            r"R_T = \frac{1}{f_o} + \sum R_i + \frac{1}{f_i}, \quad R_i = \frac{L_i}{k_i} \ \text{(solid)}, \quad R_i = \frac{1}{C_i} \ \text{(air space)}",
            r"U = \frac{1}{R_T}",
            r"T = \sum_i \left[ \frac{1}{f_o} + \sum_{j < i} R_j + \frac{R_i}{2} \right] L_i \rho_i c_i",
            r"D = 100 \, \frac{\Delta T_o - \Delta T_i}{\Delta T_o}",
            r"U \le U_m, \quad T \ge T_m, \quad D \ge D_m \quad \text{(table 2)}",
        ],
    },
    "mechanical/H-7402": {
        "group": "building-thermal-india",
        "slug": "h-7402-is-3792-performance-index",
        "featured_case": "H-7402-V1",
        "guidance": (
            "Use this to rate a wall or roof in India for its hottest hour. Read the index of the "
            "construction and the factor in the guide, or give a measured temperature. The transmittance "
            "and time constant are in mechanical/H-7401."
        ),
        "formulas_latex": [
            r"TPI = 12.5 (t_{is} - 30)",
            r"TPI_c = (TPI - 50) C + 50",
            r"TPI_c \le TPI_m \ \text{(table 2)}",
            r"t_c = 30 + 0.08 \, TPI_c",
            r"q_p = 0.46 \, TPI_c, \quad Q_p = q_p A",
            r"q_w = S q_s + U_w \Delta t",
            r"S \le 0.5 \ (0.3 \ \text{with air conditioning}), \quad U_w \le 6.51 \ \text{W/(m}^2 \, \text{K)}",
        ],
    },
    "mechanical/H-3204": {
        "group": "convection",
        "slug": "h-3204-tilted-gas-layer",
        "featured_case": "H-3204-V1",
        "guidance": (
            "Use this for the air space of a solar collector, a roof window or a cavity in a wall or "
            "roof. Give both emissivities, since radiation is often more than half. A whole window is in "
            "mechanical/H-7206."
        ),
        "formulas_latex": [
            r"Ra = \frac{g \beta (t_1 - t_2) s^3 Pr}{\nu^2}, \quad \beta = \frac{1}{T_m}",
            r"\varphi_1 = \varphi \quad \text{(warm plate below)}, \quad \varphi_1 = 180^\circ - \varphi \quad \text{(warm plate above)}",
            r"\begin{gathered} Nu = 1 + 1.44 \left[ 1 - \frac{1708}{Ra \cos \varphi_1} \right] \left[ 1 - \frac{1708 (\sin 1.8 \varphi_1)^{1.6}}{Ra \cos \varphi_1} \right] \\ {} + \left[ \left( \frac{Ra \cos \varphi_1}{5830} \right)^{1/3} - 1 \right] \quad (\varphi_1 \le 60^\circ) \end{gathered}",
            r"Nu_v = [1 + (0.0303 \, Ra^{0.402})^{11}]^{1/11} \quad (\varphi_1 = 90^\circ)",
            r"Nu = Nu_{60} + \frac{\varphi_1 - 60^\circ}{30^\circ} (Nu_v - Nu_{60}) \quad (60^\circ < \varphi_1 < 90^\circ)",
            r"Nu = 1 + (Nu_v - 1) \sin \varphi_1 \quad (\varphi_1 > 90^\circ)",
            r"h_c = \frac{Nu \, k}{s}, \quad q_c = h_c (t_1 - t_2)",
            r"h_r = \frac{\sigma (T_1^4 - T_2^4)}{(1 / \varepsilon_1 + 1 / \varepsilon_2 - 1)(T_1 - T_2)}",
            r"h_t = h_c + h_r, \quad q = h_t (t_1 - t_2), \quad R = \frac{1}{h_t}",
        ],
    },
    "mechanical/H-3207": {
        "group": "convection",
        "slug": "h-3207-mixed-convection-wall",
        "featured_case": "H-3207-V1",
        "guidance": (
            "Use this for tank walls, receivers and house walls on a day with little wind. The two "
            "coefficients must not be added: the larger one counts almost alone. Radiation comes on top."
        ),
        "formulas_latex": [
            r"h = (h_f^a + h_n^a)^{1/a}",
            r"Q = h L H (t_s - t_f)",
            r"\begin{gathered} Re_L = \frac{\rho v L}{\mu} \\ Gr_H = g \beta |t_s - t_f| H^3 \left( \frac{\rho}{\mu} \right)^2, \quad \beta = \frac{1}{T_m} \end{gathered}",
            r"h_n = \left\{ 0.825 + \frac{0.387 \, Ra^{1/6}}{[1 + (0.492 / Pr)^{9/16}]^{8/27}} \right\}^2 \frac{k}{H}, \quad Ra = Gr_H Pr",
            r"\begin{gathered} Ri = \frac{Gr_H}{Re_L^2} \\ m = 1 \ (Ri < 0.7), \quad m = 2 \ (0.7 \le Ri \le 10), \quad m = 3 \ (Ri > 10) \end{gathered}",
        ],
    },
    "mechanical/H-4206": {
        "group": "thermal-radiation",
        "slug": "h-4206-pool-fire-radiation",
        "featured_case": "H-4206-V1",
        "guidance": (
            "Use this to place tanks with flammable liquids away from people and buildings. Read the "
            "burning rate per area of the liquid from a table. The method is a screening guide of the "
            "U.S. housing department: an open flame without soot."
        ),
        "formulas_latex": [
            r"D_e = \sqrt{\frac{4 W B}{\pi}} \quad \text{(rectangle)}",
            r"\chi = 0.35 \, e^{-0.05 D_e} \quad \text{(liquid)}, \quad \chi = 0.20 \quad \text{(gas)}",
            r"E = 100 \ \text{kW/m}^2 \quad \text{(no wall)}, \quad E = 50 \ \text{kW/m}^2 \quad \text{(wall)}",
            r"H_f = \frac{\chi D_e q_f}{4 E} - x, \quad D_e \le 20 \ \text{m}",
            r"F = \sqrt{F_v^2 + F_h^2}",
            r"q = F E \quad \text{(liquid)}, \quad q = \frac{\chi Q}{4 \pi S^2} \quad \text{(gas)}",
        ],
    },
    "mechanical/H-4301": {
        "group": "thermal-radiation",
        "slug": "h-4301-sun-position",
        "featured_case": "H-4301-V1",
        "guidance": (
            "Use this for shading, solar gains and the length of shadows. Enter the clock time and its "
            "zone, with one hour more in summer time. The angles are good to about half a degree."
        ),
        "formulas_latex": [
            r"\gamma = \frac{2 \pi}{n} \left( N - 1 + \frac{\tau - 12}{24} \right), \quad n = 365 \ \text{or} \ 366",
            r"\begin{gathered} E_t = 229.18 \, (0.000075 + 0.001868 \cos \gamma - 0.032077 \sin \gamma \\ {} - 0.014615 \cos 2 \gamma - 0.040849 \sin 2 \gamma) \end{gathered}",
            r"\begin{gathered} \delta = 0.006918 - 0.399912 \cos \gamma + 0.070257 \sin \gamma - 0.006758 \cos 2 \gamma \\ {} + 0.000907 \sin 2 \gamma - 0.002697 \cos 3 \gamma + 0.00148 \sin 3 \gamma \end{gathered}",
            r"\tau_s = \tau + \frac{E_t}{60} + \frac{\lambda}{15} - z, \quad \omega = 15 \tau_s - 180",
            r"\sin \alpha_s = \sin \varphi \sin \delta + \cos \varphi \cos \delta \cos \omega",
            r"\tan a_s = \frac{-\cos \delta \sin \omega}{\cos \varphi \sin \delta - \sin \varphi \cos \delta \cos \omega}",
            r"\cos \omega_0 = \frac{\cos 90.833^\circ}{\cos \varphi \cos \delta} - \tan \varphi \tan \delta",
            r"\begin{gathered} \tau_n = 12 - \frac{E_t}{60} - \frac{\lambda}{15} + z, \quad \tau_d = \frac{2 \omega_0}{15} \\ \tau_r = \tau_n - \frac{\omega_0}{15}, \quad \tau_u = \tau_n + \frac{\omega_0}{15} \end{gathered}",
            r"L = \frac{H}{\tan \alpha_s}",
        ],
    },
    "mechanical/H-5204": {
        "group": "equipment-insulation",
        "slug": "h-5204-frost-growth",
        "featured_case": "H-5204-V1",
        "guidance": (
            "Use this for cold plates, bare cold lines of large size and wide spaced fins. Frost costs "
            "little heat at first, then blocks the air. Whether water condenses or freezes at all is in "
            "mechanical/H-5202."
        ),
        "formulas_latex": [
            r"\begin{gathered} \rho_f = 917 \cdot 0.5 \, \theta e^{-[0.376 + 1.5 (1 - \theta)](1 - \sqrt{\xi})} \\ \theta = \frac{t_s - t_w}{0 \, ^\circ\text{C} - t_w}, \quad \xi = \frac{Re}{10^5} \end{gathered}",
            r"\begin{gathered} \frac{k_f}{k_e} = 1 - \sqrt{1 - \psi} + \frac{2 \sqrt{1 - \psi}}{1 - \zeta B} \, G_k \\ G_k = \frac{(1 - \zeta) B}{(1 - \zeta B)^2} \ln \frac{1}{\zeta B} - \frac{B + 1}{2} - \frac{B - 1}{1 - \zeta B} \end{gathered}",
            r"\begin{gathered} \psi = 1 - \frac{\rho_f}{917}, \quad B = 2.5 \left( \frac{1 - \psi}{\psi} \right)^{10/9} \\ \zeta = \frac{k_e}{k_i}, \quad k_i = \frac{630}{T}, \quad k_e = 2 k_a + k_d \end{gathered}",
            r"k_d = \frac{1.608 \, r^2 D_v p_s}{R_v^2 T^3}, \quad D_v = 2.11 \cdot 10^{-5} \left( \frac{T}{273.15} \right)^{1.94}",
            r"h = 0.664 \, Re^{1/2} Pr^{1/3} \frac{k}{L}, \quad h_m = \frac{h}{c}",
            r"\omega = \frac{0.622 \, p}{P - p}",
            r"\frac{dM}{d\tau} = h_m (\omega_f - \omega_s), \quad x = \frac{M}{\rho_f}",
            r"t_s - t_w = \frac{x}{k_f} \left\{ h (t_f - t_s) + \frac{r}{2} \left[ \frac{dM}{d\tau} + \rho_f \frac{dx}{d\tau} \right] \right\}",
            r"q = h (t_f - t_s) + r \frac{dM}{d\tau}, \quad R_f = \frac{x}{k_f}",
        ],
    },
    "mechanical/H-6201": {
        "group": "heating-supply",
        "slug": "h-6201-borehole-resistance",
        "featured_case": "H-6201-V1",
        "guidance": (
            "Use this for ground source heat pumps before the length of the boreholes is worked out. A "
            "good grout and a wide spacing of the legs help most. In deep holes with little flow the two "
            "legs heat each other."
        ),
        "formulas_latex": [
            r"R_p = \frac{1}{\pi d_i h_p} + \frac{\ln (d_o / d_i)}{2 \pi k_p}, \quad d_i = d_o - 2 e",
            r"\sigma_b = \frac{k_b - k_s}{k_b + k_s}, \quad r_b = \frac{D_b}{2}, \quad r_o = \frac{d_o}{2}, \quad s = \frac{c_s}{2}",
            r"R_b = \frac{1}{4 \pi k_b} \left[ \ln \frac{r_b}{r_o} + \ln \frac{r_b}{2 s} + \sigma_b \ln \frac{r_b^4}{r_b^4 - s^4} \right] + \frac{R_p}{2} \quad \text{(single)}",
            r"R_a = \frac{1}{\pi k_b} \left[ \ln \frac{2 s}{r_o} + \sigma_b \ln \frac{r_b^2 + s^2}{r_b^2 - s^2} \right] + 2 R_p \quad \text{(single)}",
            r"R_e = R_b \, \eta \coth \eta, \quad \eta = \frac{H}{c \rho V \sqrt{R_a R_b}} \quad \text{(single)}",
            r"R_{11} = \frac{1}{2 \pi k_b} \left[ \ln \frac{r_b}{r_o} - \sigma_b \ln \frac{r_b^2 - s^2}{r_b^2} \right] + R_p \quad \text{(double)}",
            r"R_{12} = \frac{1}{2 \pi k_b} \left[ \ln \frac{r_b}{\sqrt{2} \, s} - \frac{\sigma_b}{2} \ln \frac{r_b^4 + s^4}{r_b^4} \right] \quad \text{(double)}",
            r"R_{13} = \frac{1}{2 \pi k_b} \left[ \ln \frac{r_b}{2 s} - \sigma_b \ln \frac{r_b^2 + s^2}{r_b^2} \right] \quad \text{(double)}",
            r"R_b = \frac{R_{11} + R_{13} + 2 R_{12}}{4} \quad \text{(double)}",
            r"\eta = \frac{H}{2 c \rho V R_b} \sqrt{\frac{2 (R_{12} + R_{13})}{R_{11} - R_{13}} + 1} \quad \text{(double)}",
            r"R_m = \frac{R_b + R_e}{2}",
            r"\Delta t_f = q_l R_e, \quad \Delta t_i = \frac{q_l H}{c \rho V}",
        ],
    },
    "mechanical/H-6205": {
        "group": "heating-supply",
        "slug": "h-6205-soil-conductivity",
        "featured_case": "H-6205-V1",
        "guidance": (
            "Use this for buried pipes, cables, frost depth and ground loops when no test of the soil is "
            "at hand. The water content counts most. With a known conductivity go on to mechanical/H-6201 "
            "or mechanical/H-1201."
        ),
        "formulas_latex": [
            r"n = 1 - \frac{\rho_d}{\rho_s}, \quad S_r = \frac{w \rho_d}{1000 \, n}",
            r"k_d = \frac{0.135 \rho_d + 64.7}{\rho_s - 0.947 \rho_d}",
            r"k_s = 8.8^{x_q} k_o^{1 - x_q}, \quad k_o = 2.0 \ (x_q > 0.2), \quad k_o = 3.0 \ (x_q \le 0.2)",
            r"k_f = k_s^{1 - n} k_w^n, \quad k_w = 0.57 \quad \text{(thawed)}, \quad k_w = 2.29 \ \text{W/(m K)} \quad \text{(frozen)}",
            r"\begin{gathered} K_e = S_r^{0.5 (1 - 0.24 v_s)} \left[ \left( \frac{1}{1 + e^{-18.1 S_r}} \right)^3 - \left( \frac{1 - S_r}{2} \right)^3 \right] \\ v_s = x_s (1 - n) \quad \text{(Balland and Arp, thawed)} \end{gathered}",
            r"K_e = 0.7 \lg S_r + 1 \quad \text{(coarse)}, \quad K_e = \lg S_r + 1 \quad \text{(fine, Johansen, thawed)}",
            r"K_e = S_r \quad \text{(frozen)}",
            r"k = k_d + K_e (k_f - k_d)",
            r"a = \frac{k}{\rho_d c_s + w \rho_d c_w}",
        ],
    },
    "mechanical/H-7206": {
        "group": "building-thermal",
        "slug": "h-7206-glazing-transmittance",
        "featured_case": "H-7206-V1",
        "guidance": (
            "Use this to compare panes, gases, gaps and coatings. A coating with low emissivity helps "
            "more than a third pane. It holds for the middle of the pane; the whole window with its frame "
            "is in mechanical/H-7201."
        ),
        "formulas_latex": [
            r"K = \frac{q}{t_i - t_e}, \quad \frac{1}{K} = \frac{1}{h_e} + R_g + \frac{1}{h_i}",
            r"R_g = \sum \frac{d_i}{k_i} + \sum \frac{1}{h_g}",
            r"h_g = \frac{Nu \, k_g}{s_i} + \frac{\sigma (T_a^4 - T_b^4)}{(1 / \varepsilon_i + 1 / \varepsilon_o - 1)(T_a - T_b)}",
            r"Nu = [1 + (0.0303 \, Ra^{0.402})^{11}]^{1/11}, \quad Ra = \frac{g \rho^2 |T_a - T_b| s_i^3 Pr}{T_m \mu^2}",
            r"h_i = 1.77 |t_i - t_s|^{1/4} + \sigma \varepsilon_i \frac{T_i^4 - T_s^4}{T_i - T_s}",
            r"h_e = 8.07 v^{0.605} \ (12.27 \ \text{for} \ v < 2 \ \text{m/s}) + \sigma \varepsilon_o \frac{T_{so}^4 - T_e^4}{T_{so} - T_e}",
            r"RH = \frac{p_s(t_s)}{p_s(t_i)}",
        ],
    },
    "mechanical/H-7405": {
        "group": "building-thermal",
        "slug": "h-7405-periodic-wall",
        "featured_case": "H-7405-V1",
        "guidance": (
            "Use this for summer comfort and for the storage of heat in walls. Many summer rules ask for "
            "a low periodic transmittance and a delay of eight hours or more. Mass has to lie on the room "
            "side to help the room."
        ),
        "formulas_latex": [
            r"g_i = \sqrt{j \omega r_i C_i}, \quad \omega = \frac{2 \pi}{T}, \quad r_i = \frac{d_i}{k_i}, \quad C_i = d_i \rho_i c_i",
            r"Z_i = \begin{pmatrix} \cosh g_i & r_i \sinh (g_i) / g_i \\ g_i \sinh (g_i) / r_i & \cosh g_i \end{pmatrix}",
            r"Z = Z_{si} Z_1 Z_2 \cdots Z_n Z_{se}",
            r"Y_{12} = \frac{1}{|Z_B|}, \quad Y_{11} = \left| \frac{Z_D}{Z_B} \right|, \quad Y_{22} = \left| \frac{Z_A}{Z_B} \right|",
            r"\varphi_{12} = \frac{T}{2 \pi} \arg Z_B, \quad \varphi_{11} = \frac{T}{2 \pi} \arg \frac{Z_D}{Z_B}",
            r"C_1 = \frac{T}{2 \pi} \left| \frac{Z_D - 1}{Z_B} \right|, \quad C_2 = \frac{T}{2 \pi} \left| \frac{Z_A - 1}{Z_B} \right|",
            r"U = \frac{1}{R_{si} + \sum r_i + R_{se}}, \quad f = \frac{Y_{12}}{U}",
            r"q_1 = Y_{12} A_e",
        ],
    },
    "mechanical/H-9004": {
        "group": "cryogenic-insulation",
        "slug": "h-9004-evacuated-powder",
        "featured_case": "H-9004-V1",
        "guidance": (
            "Use this to see what a vacuum brings in a wall filled with perlite, and how good it has to "
            "be. A lost vacuum multiplies the heat leak many times. Layers of foil are in "
            "mechanical/H-9001."
        ),
        "formulas_latex": [
            r"k = 0.00252 \, T + 7.98 \cdot 10^{-8} T^3 + 1.243 \, T^{0.587} \frac{p}{p + 0.895 \, T} \quad \text{(perlite)}",
            r"k = 1.82 + 6.55 \frac{p}{p + 22.43} + 7.55 \frac{p}{p + 46277.3} \quad \text{(aerogel, near 185 K)}",
            r"k = 0.014 \, T + 8.5 \cdot 10^{-8} T^3 + 0.10 \, T^{0.98} \frac{p}{p + 2541.7} \quad \text{(polyurethane foam)}",
            r"k = A T + B T^3 + k_g \sqrt{\frac{T}{185}} \, \frac{p}{p + p_t T / 185} \quad \text{(other)}",
            r"k_m = \frac{1}{T_w - T_c} \int_{T_c}^{T_w} k \, dT, \quad k_v = k_m (p = 0), \quad k_r = k_m - k_v",
            r"N = \frac{k_a}{k_m}, \quad q = \frac{k_m (T_w - T_c)}{d}",
        ],
    },
    "mechanical/H-6102": {
        "group": "heating-supply",
        "slug": "h-6102-pipes-in-a-box",
        "featured_case": "H-6102-V1",
        "guidance": (
            "Use this for utility boxes in cold regions, pipe channels and service tunnels. Run it once "
            "more without the heating pipes to see what happens to the water pipes when the heat fails. "
            "For one pipe in a shallow trench by U.S. rules see mechanical/H-6009."
        ),
        "formulas_latex": [
            r"R_i = \frac{1}{2 \pi k_i} \ln \frac{d_i + 2 s_i}{d_i} + \frac{1}{\pi (d_i + 2 s_i) h_i}, \quad G_p = \sum \frac{1}{R_i}",
            r"R_b = \frac{1}{P_i h_i} + \frac{s_w}{k_w P_m} + \frac{1}{P_o h_o} \quad \text{(in the open)}",
            r"R_b = \frac{1}{P_i h_i} + \frac{s_w}{k_w P_m} + \frac{\operatorname{arcosh} (2 H / D_e)}{2 \pi k_s}, \quad D_e = \frac{P_o}{\pi} \quad \text{(buried)}",
            r"P_i = 2 (b + h), \quad P_o = P_i + 8 s_w, \quad P_m = \frac{P_o - P_i}{\ln (P_o / P_i)}",
            r"t_b = \frac{\sum t_i / R_i + q_e + t_o / R_b}{G_p + 1 / R_b}, \quad q = \frac{t_b - t_o}{R_b}",
            r"\begin{gathered} q_p = \sum \frac{t_i - t_b}{R_i} \quad (t_i > t_b) \\ q_c = \sum \frac{t_b - t_i}{R_i} \quad (t_i < t_b) \end{gathered}",
            r"q_h = \max \left[ \frac{t_h - t_o}{R_b} - \sum \frac{t_i - t_h}{R_i} - q_e, \ 0 \right]",
        ],
    },
    "mechanical/H-6103": {
        "group": "freezing-heat-storage",
        "slug": "h-6103-pipe-thaw-zone",
        "featured_case": "H-6103-V1",
        "guidance": (
            "Use this for warm pipes in permafrost and for chilled pipes in wet ground, where a ring of "
            "ice can lift the pipe. The zone is the one of the final steady state. If it may not form at "
            "all, take the needed insulation."
        ),
        "formulas_latex": [
            r"r_a = \frac{d}{2} + s, \quad F = \frac{\operatorname{arcosh} (H / r_a)}{2 \pi}, \quad R_i = \frac{\ln (2 r_a / d)}{2 \pi k_i}",
            r"\theta(t) = k_t t \quad (t > 0\ ^\circ\text{C}), \quad \theta(t) = k_f t \quad (t < 0\ ^\circ\text{C})",
            r"q = \frac{\theta(t_s) - \theta(t_g)}{F} = \frac{t_p - t_s}{R_i}",
            r"\beta_0 = \operatorname{arcosh} \left( \frac{H}{r_a} \right) \frac{\theta(t_g)}{\theta(t_g) - \theta(t_s)}, \quad a = \sqrt{H^2 - r_a^2}",
            r"\begin{gathered} r_0 = \frac{a}{\sinh \beta_0}, \quad z_0 = a \coth \beta_0 + r_0 \\ z_1 = a \coth \beta_0 - r_0, \quad x_0 = z_0 - H - r_a \end{gathered}",
            r"s_0: \quad \frac{|t_p|}{R_i(s_0)} = \frac{|\theta(t_g)|}{F(s_0)}",
        ],
    },
    "mechanical/H-6104": {
        "group": "freezing-heat-storage",
        "slug": "h-6104-board-over-pipe",
        "featured_case": "H-6104-V1",
        "guidance": (
            "Use this where rock or ground water keeps a water pipe above the depth of frost. A wide thin "
            "board does more than a narrow thick one. For layers over the whole area, such as a road, use "
            "mechanical/H-2205."
        ),
        "formulas_latex": [
            r"L = \rho_d w \cdot 333.3\ \mathrm{kJ/kg}, \quad X_0 = \sqrt{\frac{2 k I_s}{L}}",
            r"x = z_p - c - z_b",
            r"R_n = \frac{1}{x} \left( \frac{I_s}{L} - \frac{z_b^2}{2 k} - \frac{x^2}{2 k} \right) - \frac{z_b}{k}, \quad s_n = R_n k_b",
            r"u = X_0, \quad B = d + 2 u",
            r"\frac{I_s}{L} = \frac{z_b^2}{2 k} + x_s \left( \frac{z_b}{k} + \frac{s}{k_b} \right) + \frac{x_s^2}{2 k}, \quad X = z_b + x_s",
            r"c_m = z_p - X",
        ],
    },
    "mechanical/H-6105": {
        "group": "freezing-heat-storage",
        "slug": "h-6105-circulation-against-freezing",
        "featured_case": "H-6105-V1",
        "guidance": (
            "Use this for water mains in loops, fire lines and service lines that have to run in frost. "
            "If the flow or the heat is large, insulate better first. For a line that stands still use "
            "mechanical/P-809, for heating cable mechanical/P-810."
        ),
        "formulas_latex": [
            r"\frac{1}{U_l} = \frac{1}{2 \pi k_i} \ln \frac{d + 2 s}{d} + \frac{1}{\pi (d + 2 s) h}",
            r"m_n = \frac{U_l L}{c \ln \dfrac{t_1 - t_a}{t_2 - t_a}}, \quad Q = m_n c (t_1 - t_2), \quad c = 4220\ \mathrm{J/(kg\,K)}",
            r"w = \frac{4 m_n}{\pi d_i^2 \cdot 1000\ \mathrm{kg/m^3}}",
            r"\tau_0 = \frac{M c}{U_l} \ln \frac{t_2 - t_a}{0\ ^\circ\text{C} - t_a}, \quad M = 1000\ \mathrm{kg/m^3} \cdot \frac{\pi d_i^2}{4}",
            r"\tau_i = \frac{x_i M \cdot 333.3\ \mathrm{kJ/kg}}{U_l (0\ ^\circ\text{C} - t_a)}",
            r"t_e = t_a + (t_1 - t_a) \exp \left( -\frac{U_l L}{m c} \right), \quad Q_e = m c (t_1 - t_e)",
            r"L_0 = \frac{m c}{U_l} \ln \frac{t_1 - t_a}{0\ ^\circ\text{C} - t_a}",
        ],
    },
    "mechanical/H-3007": {
        "group": "convection",
        "slug": "h-3007-wind-on-insulated-pipe",
        "featured_case": "H-3007-V1",
        "guidance": (
            "Use this to see how far the usual equations for wind on a pipe or its insulation differ "
            "before you rely on one of them. For work to the Chinese code take mechanical/H-5013, for the "
            "full Indian method mechanical/H-5105."
        ),
        "formulas_latex": [
            r"h_{\mathrm{GB}} = \frac{0.08}{D} + 4.2 \frac{W^{0.618}}{D^{0.382}} \quad (W D \le 0.8\ \mathrm{m^2/s})",
            r"h_{\mathrm{GB}} = 4.53 \frac{W^{0.805}}{D^{0.195}} \quad (W D > 0.8\ \mathrm{m^2/s})",
            r"\begin{gathered} h_{\mathrm{IS}} = 1.163 \cdot 2.71 \cdot 1.15 \left( \frac{1}{39.37 D} \right)^{0.2} \left( \frac{0.55}{T_m} \right)^{0.181} \\ \cdot |t_s - t_a|^{0.266} \cdot 1.8^{1.266} \sqrt{\frac{196.85 W}{68.9} + 1} \end{gathered}",
            r"Nu = 0.3 + \frac{0.62 Re^{1/2} Pr^{1/3}}{[1 + (0.4 / Pr)^{2/3}]^{1/4}} \left[ 1 + \left( \frac{Re}{282000} \right)^{5/8} \right]^{4/5}",
            r"h_{\mathrm{CB}} = \frac{Nu\, k}{D}, \quad Re = \frac{W D}{\nu}",
            r"h_n = \frac{26.4}{\sqrt{297 + 0.5 (t_s + t_a)}} \left( \frac{t_s - t_a}{D} \right)^{0.25}",
            r"x_h = \frac{h_2}{h_1}",
        ],
    },
    "mechanical/H-5001": {
        "group": "insulation-gb50264",
        "slug": "h-5001-economic-thickness-pipe-gb50264",
        "featured_case": "H-5001-V1",
        "guidance": (
            "Use this for hot and cold pipes and round equipment in projects to the Chinese code. Find "
            "the prices with mechanical/H-5014 and the surface coefficient with mechanical/H-5013. For a "
            "search of the least cost without the approximation of the code use mechanical/P-806."
        ),
        "formulas_latex": [
            r"S = \frac{i (1 + i)^n}{(1 + i)^n - 1}, \quad S = \frac{1}{n} \quad (i = 0)",
            r"\begin{gathered} D_1 \ln \frac{D_1}{D_0} = 3.795 \cdot 10^{-3} \sqrt{\frac{P_E \lambda t |T_0 - T_a|}{P_T S}} - \frac{2 \lambda}{\alpha_s} \\ \delta_e = \frac{D_1 - D_0}{2} \end{gathered}",
            r"D_1 \ln \frac{D_1}{D_0} = 2 \lambda \left( \frac{|T_0 - T_a|}{x_Q Q_m} - \frac{1}{\alpha_s} \right) \quad \text{if } Q(\delta_e) > Q_m",
            r"\delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"\begin{gathered} Q = \frac{T_0 - T_a}{\dfrac{D_1}{2 \lambda} \ln \dfrac{D_1}{D_0} + \dfrac{1}{\alpha_s}} \\ T_s = T_a + \frac{Q}{\alpha_s}, \quad q = \pi D_1 Q \end{gathered}",
            r"C_E = 3.6 \cdot 10^{-6} |q| t P_E, \quad C_T = \frac{\pi}{4} (D_1^2 - D_0^2) P_T S",
        ],
    },
    "mechanical/H-5002": {
        "group": "insulation-gb50264",
        "slug": "h-5002-economic-thickness-flat-gb50264",
        "featured_case": "H-5002-V1",
        "guidance": (
            "Use this for ducts, boiler walls and other flat faces in projects to the Chinese code. "
            "Everything round goes to mechanical/H-5001, as the code has no diameter from which a vessel "
            "counts as flat."
        ),
        "formulas_latex": [
            r"S = \frac{i (1 + i)^n}{(1 + i)^n - 1}, \quad S = \frac{1}{n} \quad (i = 0)",
            r"\delta_e = 1.8975 \cdot 10^{-3} \sqrt{\frac{P_E \lambda t |T_0 - T_a|}{P_T S}} - \frac{\lambda}{\alpha_s}",
            r"\delta_Q = \lambda \left( \frac{|T_0 - T_a|}{x_Q Q_m} - \frac{1}{\alpha_s} \right) \quad \text{if } Q(\delta_e) > Q_m",
            r"\delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"Q = \frac{T_0 - T_a}{\delta_r / \lambda + 1 / \alpha_s}, \quad T_s = T_a + \frac{Q}{\alpha_s}",
            r"C_E = 3.6 \cdot 10^{-6} |Q| t P_E, \quad C_T = \delta_r P_T S",
        ],
    },
    "mechanical/H-5003": {
        "group": "insulation-gb50264",
        "slug": "h-5003-permitted-loss-thickness-gb50264",
        "featured_case": "H-5003-V1",
        "guidance": (
            "Use this when the loss is limited: hot insulation by annex B of the code, cold insulation by "
            "mechanical/H-5011, or by a value per metre from the process. Enter K only for cold "
            "insulation."
        ),
        "formulas_latex": [
            r"D_1 \ln \frac{D_1}{D_0} = 2 \lambda \left( \frac{|T_0 - T_a|}{Q_m} - \frac{1}{\alpha_s} \right) \quad \text{(pipe)}",
            r"\ln \frac{D_1}{D_0} = \frac{2 \pi \lambda |T_0 - T_a|}{q_m} - \frac{2 \lambda}{D_1 \alpha_s} \quad \text{(pipe)}",
            r"\delta = K \frac{D_1 - D_0}{2} \quad \text{(pipe)}",
            r"\delta = K \lambda \left( \frac{|T_0 - T_a|}{Q_m} - \frac{1}{\alpha_s} \right) \quad \text{(flat)}",
            r"\delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"\begin{gathered} Q = \frac{T_0 - T_a}{\dfrac{D_1}{2 \lambda} \ln \dfrac{D_1}{D_0} + \dfrac{1}{\alpha_s}} \quad \text{(pipe)} \\ Q = \frac{T_0 - T_a}{\delta_r / \lambda + 1 / \alpha_s} \quad \text{(flat)} \\ T_s = T_a + \frac{Q}{\alpha_s}, \quad q = \pi D_1 Q \end{gathered}",
        ],
    },
    "mechanical/H-5004": {
        "group": "insulation-gb50264",
        "slug": "h-5004-two-layers-gb50264",
        "featured_case": "H-5004-V1",
        "guidance": (
            "Use this when one material does not stand the temperature of the pipe or costs too much. "
            "Choose the interface below 0.9 of the limit of the outer material, and repeat with "
            "conductivities at the mean temperatures of the layers."
        ),
        "formulas_latex": [
            r"\begin{gathered} D_2 \ln \frac{D_2}{D_0} = 2 \left[ \frac{\lambda_1 |T_0 - T_1| + \lambda_2 |T_1 - T_a|}{Q_m} - \frac{\lambda_2}{\alpha_s} \right] \\ \ln \frac{D_1}{D_0} = \frac{2 \lambda_1}{D_2} \cdot \frac{|T_0 - T_1|}{Q_m} \end{gathered}",
            r"\begin{gathered} \ln \frac{D_2}{D_0} = \frac{2 \pi [\lambda_1 |T_0 - T_1| + \lambda_2 |T_1 - T_a|]}{q_m} - \frac{2 \lambda_2}{D_2 \alpha_s} \\ \ln \frac{D_1}{D_0} = \frac{2 \pi \lambda_1 |T_0 - T_1|}{q_m} \end{gathered}",
            r"\delta_1 = K \frac{D_1 - D_0}{2}, \quad \delta_2 = K \frac{D_2 - D_1}{2}, \quad \delta = \delta_1 + \delta_2",
            r"\delta_1 = \frac{K \lambda_1 |T_0 - T_1|}{Q_m}, \quad \delta_2 = K \lambda_2 \left( \frac{|T_1 - T_a|}{Q_m} - \frac{1}{\alpha_s} \right) \quad \text{(flat)}",
            r"\begin{gathered} Q = \frac{T_0 - T_a}{\dfrac{D_2}{2 \lambda_1} \ln \dfrac{D_1}{D_0} + \dfrac{D_2}{2 \lambda_2} \ln \dfrac{D_2}{D_1} + \dfrac{1}{\alpha_s}} \\ T_s = T_a + \frac{Q}{\alpha_s} \end{gathered}",
            r"T_{\mathrm{1r}} = \frac{\lambda_1 T_0 \ln (D_2 / D_1) + \lambda_2 T_s \ln (D_1 / D_0)}{\lambda_1 \ln (D_2 / D_1) + \lambda_2 \ln (D_1 / D_0)}",
            r"T_{\mathrm{1r}} \le 0.9 T_2 \ \text{(hot)}, \quad T_{\mathrm{1r}} \ge 0.9 T_2 \ \text{(cold)}",
        ],
    },
    "mechanical/H-5005": {
        "group": "insulation-gb50264",
        "slug": "h-5005-condensation-thickness-gb50264",
        "featured_case": "H-5005-V1",
        "guidance": (
            "Use this for chilled water, brine and refrigerant lines and cold vessels. Check with "
            "mechanical/H-5011 and H-5003 whether the permitted cold loss asks for more. For a surface "
            "coefficient worked out from emissivity and wind use mechanical/P-804."
        ),
        "formulas_latex": [
            r"T_{\mathrm{sd}} = T_d + \Delta T_d",
            r"D_1 \ln \frac{D_1}{D_0} = \frac{2 \lambda}{\alpha_s} \cdot \frac{T_{\mathrm{sd}} - T_0}{T_a - T_{\mathrm{sd}}}, \quad \delta_0 = \frac{D_1 - D_0}{2} \quad \text{(pipe)}",
            r"\delta_0 = \frac{\lambda}{\alpha_s} \cdot \frac{T_{\mathrm{sd}} - T_0}{T_a - T_{\mathrm{sd}}} \quad \text{(flat)}",
            r"\delta = K \delta_0, \quad \delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"\begin{gathered} Q = \frac{T_0 - T_a}{\dfrac{D_1}{2 \lambda} \ln \dfrac{D_1}{D_0} + \dfrac{1}{\alpha_s}} \quad \text{(pipe)} \\ Q = \frac{T_0 - T_a}{\delta_r / \lambda + 1 / \alpha_s} \quad \text{(flat)} \\ T_s = T_a + \frac{Q}{\alpha_s}, \quad q = \pi D_1 Q \end{gathered}",
        ],
    },
    "mechanical/H-5006": {
        "group": "insulation-gb50264",
        "slug": "h-5006-condensation-two-layers-gb50264",
        "featured_case": "H-5006-V1",
        "guidance": (
            "Use this for deep cold, where a material for low temperatures lies under a cheaper or "
            "tighter one. Choose the interface above 0.9 of the lower limit of the outer material."
        ),
        "formulas_latex": [
            r"T_{\mathrm{sd}} = T_d + \Delta T_d",
            r"D_2 \ln \frac{D_2}{D_0} = \frac{2}{\alpha_s} \cdot \frac{\lambda_1 (T_1 - T_0) + \lambda_2 (T_{\mathrm{sd}} - T_1)}{T_a - T_{\mathrm{sd}}}",
            r"\ln \frac{D_1}{D_0} = \frac{2 \lambda_1}{D_2 \alpha_s} \cdot \frac{T_1 - T_0}{T_a - T_{\mathrm{sd}}}",
            r"\delta_1 = K \frac{D_1 - D_0}{2}, \quad \delta_2 = K \frac{D_2 - D_1}{2}, \quad \delta = \delta_1 + \delta_2",
            r"\delta_1 = \frac{K \lambda_1}{\alpha_s} \cdot \frac{T_1 - T_0}{T_a - T_{\mathrm{sd}}}, \quad \delta_2 = \frac{K \lambda_2}{\alpha_s} \cdot \frac{T_{\mathrm{sd}} - T_1}{T_a - T_{\mathrm{sd}}} \quad \text{(flat)}",
            r"\begin{gathered} Q = \frac{T_0 - T_a}{\dfrac{D_2}{2 \lambda_1} \ln \dfrac{D_1}{D_0} + \dfrac{D_2}{2 \lambda_2} \ln \dfrac{D_2}{D_1} + \dfrac{1}{\alpha_s}} \\ T_s = T_a + \frac{Q}{\alpha_s}, \quad q = \pi D_2 Q \\ T_{\mathrm{1r}} = \frac{\lambda_1 T_0 \ln (D_2 / D_1) + \lambda_2 T_s \ln (D_1 / D_0)}{\lambda_1 \ln (D_2 / D_1) + \lambda_2 \ln (D_1 / D_0)} \end{gathered}",
            r"T_{\mathrm{1r}} \ge 0.9 T_2",
        ],
    },
    "mechanical/H-5007": {
        "group": "insulation-gb50264",
        "slug": "h-5007-surface-temperature-thickness-gb50264",
        "featured_case": "H-5007-V1",
        "guidance": (
            "Use this for hot parts that people can reach, or where the client limits the temperature of "
            "the jacket. If heat has to be saved as well, take the larger of this and mechanical/H-5001."
        ),
        "formulas_latex": [
            r"D_1 \ln \frac{D_1}{D_0} = \frac{2 \lambda}{\alpha_s} \cdot \frac{T_0 - T_{\mathrm{sd}}}{T_{\mathrm{sd}} - T_a}, \quad \delta = \frac{D_1 - D_0}{2} \quad \text{(pipe)}",
            r"\delta = \frac{\lambda}{\alpha_s} \cdot \frac{T_0 - T_{\mathrm{sd}}}{T_{\mathrm{sd}} - T_a} \quad \text{(flat)}",
            r"\delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"\begin{gathered} Q = \frac{T_0 - T_a}{\dfrac{D_1}{2 \lambda} \ln \dfrac{D_1}{D_0} + \dfrac{1}{\alpha_s}} \quad \text{(pipe)} \\ Q = \frac{T_0 - T_a}{\delta_r / \lambda + 1 / \alpha_s} \quad \text{(flat)} \\ T_s = T_a + \frac{Q}{\alpha_s}, \quad q = \pi D_1 Q \end{gathered}",
        ],
    },
    "mechanical/H-5008": {
        "group": "insulation-gb50264",
        "slug": "h-5008-freeze-delay-thickness-gb50264",
        "featured_case": "H-5008-V1",
        "guidance": (
            "Use this for lines that stand still for some hours: water, oil that sets, solutions that "
            "crystallise. For the time to 0 °C and the ice after it with ISO relations see "
            "mechanical/P-809. If the thickness is too large, trace or circulate."
        ),
        "formulas_latex": [
            r"V = \frac{\pi D^2}{4}, \quad V_p = \frac{\pi (D_0^2 - D^2)}{4}, \quad C_l = V \rho C + V_p \rho_p C_p",
            r"\ln \frac{D_1}{D_0} = \frac{7200 K_r \pi \lambda t_{\mathrm{fr}}}{C_l \ln \dfrac{T_0 - T_a}{T_{\mathrm{fr}} - T_a}} - \frac{2 \lambda}{D_1 \alpha_s}",
            r"\delta = \frac{D_1 - D_0}{2}, \quad \delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"t(D_1) = \frac{C_l}{7200 \pi \lambda K_r} \ln \frac{T_0 - T_a}{T_{\mathrm{fr}} - T_a} \left[ \ln \frac{D_1}{D_0} + \frac{2 \lambda}{D_1 \alpha_s} \right]",
            r"t_b = t(D_0), \quad t_r = t(D_0 + 2 \delta_r), \quad t_c = t(D_0 + 2 \delta_c)",
        ],
    },
    "mechanical/H-5009": {
        "group": "insulation-gb50264",
        "slug": "h-5009-temperature-drop-thickness-gb50264",
        "featured_case": "H-5009-V1",
        "guidance": (
            "Use this for hot water, oil and chemicals over a distance, also for a main with branches. "
            "The other way round, the drop with a given insulation, is in mechanical/P-808."
        ),
        "formulas_latex": [
            r"q_{\mathrm{mi}} = 2827.4 D^2 W_i \rho",
            r"X = \sum \frac{L_i}{D^2 W_i}",
            r"\ln \frac{D_1}{D_0} = \frac{8 \lambda K_r X}{\rho C \ln \dfrac{T_A - T_a}{T_B - T_a}} - \frac{2 \lambda}{D_1 \alpha_s}",
            r"\delta = \frac{D_1 - D_0}{2}, \quad \delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"T_{Ci} = T_{C(i-1)} - (T_A - T_B) \frac{L_i / q_{\mathrm{mi}}}{\sum L_i / q_{\mathrm{mi}}}",
            r"T_{\mathrm{Br}} = T_a + (T_A - T_a) \exp \left\{ -\frac{8 \lambda K_r X}{\rho C [\ln (D_1 / D_0) + 2 \lambda / (D_1 \alpha_s)]} \right\}",
        ],
    },
    "mechanical/H-5010": {
        "group": "insulation-gb50264",
        "slug": "h-5010-sphere-cold-insulation-gb50264",
        "featured_case": "H-5010-V1",
        "guidance": (
            "Use this for spheres of liquefied gas. Add the legs and nozzles, and check the whole loss "
            "against the boil-off that the process allows."
        ),
        "formulas_latex": [
            r"T_{\mathrm{sd}} = T_d + \Delta T_d",
            r"\frac{D_1}{D_0} \delta_0 = \frac{\lambda}{\alpha_s} \cdot \frac{T_0 - T_{\mathrm{sd}}}{T_{\mathrm{sd}} - T_a}, \quad \delta_0 = \frac{D_1 - D_0}{2}",
            r"\delta = K \delta_0, \quad \delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil",
            r"Q = \frac{T_0 - T_a}{\dfrac{D_1 \delta_r}{D_0 \lambda} + \dfrac{1}{\alpha_s}}, \quad D_1 = D_0 + 2 \delta_r",
            r"T_s = T_a + \frac{Q}{\alpha_s}, \quad Q_1 = \pi D_1^2 \alpha_s (T_s - T_a)",
        ],
    },
    "mechanical/H-5011": {
        "group": "insulation-gb50264",
        "slug": "h-5011-permitted-cold-loss-gb50264",
        "featured_case": "H-5011-V1",
        "guidance": (
            "Use this first for cold insulation: the result goes into mechanical/H-5003 or H-5004. In "
            "damp air check condensation with mechanical/H-5005 as well."
        ),
        "formulas_latex": [
            r"\Delta T_a = T_a - T_d",
            r"Q_m = -\Delta T_a \alpha_s \quad (\Delta T_a \le 4.5\ \mathrm{K})",
            r"Q_m = -4.5\ \mathrm{K} \cdot \alpha_s \quad (\Delta T_a > 4.5\ \mathrm{K})",
            r"T_s = T_a + \frac{Q_m}{\alpha_s}, \quad \Delta T_s = T_s - T_d",
        ],
    },
    "mechanical/H-5012": {
        "group": "insulation-gb50264",
        "slug": "h-5012-loss-surface-temperature-gb50264",
        "featured_case": "H-5012-V1",
        "guidance": (
            "Use this to check a chosen thickness of one or two layers. Repeat with conductivities at the "
            "mean temperatures given and with the surface coefficient of mechanical/H-5013."
        ),
        "formulas_latex": [
            r"Q = \frac{T_0 - T_a}{\dfrac{D_2}{2 \lambda_1} \ln \dfrac{D_1}{D_0} + \dfrac{D_2}{2 \lambda_2} \ln \dfrac{D_2}{D_1} + \dfrac{1}{\alpha_s}} \quad \text{(pipe)}",
            r"Q = \frac{T_0 - T_a}{\delta_1 / \lambda_1 + \delta_2 / \lambda_2 + 1 / \alpha_s} \quad \text{(flat)}",
            r"Q = \frac{T_0 - T_a}{\dfrac{D_2^2}{2 \lambda_1} \left( \dfrac{1}{D_0} - \dfrac{1}{D_1} \right) + \dfrac{D_2^2}{2 \lambda_2} \left( \dfrac{1}{D_1} - \dfrac{1}{D_2} \right) + \dfrac{1}{\alpha_s}} \quad \text{(sphere)}",
            r"T_s = T_a + \frac{Q}{\alpha_s}, \quad q = \pi D_2 Q",
            r"T_1 = T_0 - Q R_1",
            r"Q_1 = q L, \quad Q_1 = Q A, \quad Q_1 = \pi D_2^2 \alpha_s (T_s - T_a)",
            r"T_{\mathrm{m1}} = \frac{T_0 + T_1}{2}, \quad T_{\mathrm{m2}} = \frac{T_1 + T_s}{2}",
        ],
    },
    "mechanical/H-5013": {
        "group": "insulation-gb50264",
        "slug": "h-5013-surface-coefficient-gb50264",
        "featured_case": "H-5013-V1",
        "guidance": (
            "Use this for the coefficient that the other calculations to GB 50264 ask for. Start with a "
            "surface 10 to 20 K above the air and repeat with the surface temperature of "
            "mechanical/H-5012."
        ),
        "formulas_latex": [
            r"\alpha_s = \alpha_r + \alpha_c",
            r"\alpha_r = \frac{5.669 \varepsilon}{T_s - T_a} \left[ \left( \frac{273 + T_s}{100} \right)^4 - \left( \frac{273 + T_a}{100} \right)^4 \right]",
            r"\alpha_c = \frac{26.4}{\sqrt{297 + 0.5 (T_s + T_a)}} \left( \frac{T_s - T_a}{D_1} \right)^{0.25} \quad (W = 0)",
            r"\alpha_c = \frac{0.08}{D_1} + 4.2 \frac{W^{0.618}}{D_1^{0.382}} \quad (W D_1 \le 0.8\ \mathrm{m^2/s})",
            r"\alpha_c = 4.53 \frac{W^{0.805}}{D_1^{0.195}} \quad (W D_1 > 0.8\ \mathrm{m^2/s})",
            r"\alpha_s = 8.141 \quad \text{(burns, condensation)}",
            r"\alpha_s = 7 + 3.5 \sqrt{W} \ \text{(row)}, \quad \alpha_s = 11.63 + 7 \sqrt{W} \ \text{(single)}",
            r"W_D = W D_1, \quad Q = \alpha_s (T_s - T_a)",
        ],
    },
    "mechanical/H-5014": {
        "group": "insulation-gb50264",
        "slug": "h-5014-energy-insulation-prices-gb50264",
        "featured_case": "H-5014-V1",
        "guidance": (
            "Use this when no real prices are known, to feed mechanical/H-5001 and H-5002. The factors "
            "stand for typical plants: replace them where you know better."
        ),
        "formulas_latex": [
            r"P_{\mathrm{Hc}} = \frac{1000 C_1 C_2 P_F}{q_F \eta_B}",
            r"\beta = \frac{273 + T_0}{T_a - T_0}, \quad \beta_a = \beta \eta_m",
            r"P_c = \frac{P_{\mathrm{Hc}}}{\eta_{\mathrm{SE}} \beta_a \eta_A} + 62 P_w \quad \text{(cold)}",
            r"P_c = \frac{P_{\mathrm{Hc}}}{\eta_{\mathrm{SE}} \beta_a \eta_A} + 62 P_w + \frac{F}{n t Q_R} \quad \text{(deep cold)}",
            r"\begin{gathered} P_T = F_i P_i + F_{\mathrm{ia}} + P_J \\ P_J = \frac{1.0324 \cdot 4 D_1}{D_1^2 - D_0^2} (F_9 P_9 + F_{\mathrm{91}} + F_{\mathrm{93}}) \quad \text{(pipe)} \end{gathered}",
            r"P_J = \frac{1.0324}{\delta} (F_9 P_9 + F_{\mathrm{91}} + F_{\mathrm{93}}) \quad \text{(equipment)}",
        ],
    },
    "mechanical/H-5015": {
        "group": "insulation-gb50264",
        "slug": "h-5015-cold-insulation-values-gb50264",
        "featured_case": "H-5015-V1",
        "guidance": (
            "Use this before the thickness of cold insulation: it gives K, the surface temperature and "
            "the surface coefficient that mechanical/H-5005, H-5006 and H-5010 ask for."
        ),
        "formulas_latex": [
            r"K_a = 1.1, \ K_b = 1.2 \quad \text{(foam glass)}",
            r"K_a = 1.2, \ K_b = 1.35 \quad \text{(polyisocyanurate)}",
            r"K_a = 1.2, \ K_b = 1.4 \quad \text{(other foams)}",
            r"K = K_a + x_K (K_b - K_a), \quad \alpha_s = 8.141, \quad T_{\mathrm{sd}} = T_d + 0.3\ \mathrm{K}",
            r"K = 1, \quad \alpha_s = 7 + 3.5 \sqrt{W} \ \text{or} \ 11.63 + 7 \sqrt{W} \quad \text{(economic)}",
            r"T_{\mathrm{1l}} = 0.9 T_{\mathrm{2l}}, \quad T_{\mathrm{1u}} = 0.9 T_{\mathrm{2u}}",
        ],
    },
    "mechanical/H-5106": {
        "group": "equipment-insulation",
        "slug": "h-5106-insulation-layers-joints-gb50264",
        "featured_case": "H-5106-V1",
        "guidance": (
            "Use this after the thickness is known, to order the layers and set the expansion joints. For "
            "two materials take the split of mechanical/H-5004 and divide each part here."
        ),
        "formulas_latex": [
            r"\delta_r = 10\ \mathrm{mm} \left\lceil \frac{\delta}{10\ \mathrm{mm}} \right\rceil \ge 20\ \text{or}\ 30\ \mathrm{mm}",
            r"n_l = 1 \ (\delta_r \le 80\ \mathrm{mm}), \quad n_l = \left\lceil \frac{\delta_r}{80\ \mathrm{mm}} \right\rceil",
            r"n_j = \left\lceil \frac{L_r}{L} \right\rceil - 1",
            r"\Delta L_0 = \alpha_{\mathrm{L0}} L (T_0 - T_a)",
            r"\Delta L_1 = \alpha_{\mathrm{L1}} L \left( \frac{T_0 + T_s}{2} - T_a \right) \quad \text{(one layer)}",
            r"\Delta L_1 = \alpha_{\mathrm{L1}} L \left( \frac{T_0 + T_1}{2} - T_a \right), \quad \Delta L_2 = \alpha_{\mathrm{L2}} L \left( \frac{T_1 + T_s}{2} - T_a \right)",
            r"\Delta L = \Delta L_0 - \Delta L_1, \quad \Delta L_o = \Delta L_1 - \Delta L_2",
        ],
    },
    "mechanical/H-1009": {
        "group": "heat-conduction",
        "slug": "h-1009-porous-two-phase-conductivity",
        "featured_case": "H-1009-V1",
        "guidance": (
            "Use this for filled resins, porous ceramics, foams and packed solids. Trust a model only "
            "between the isotropic bounds, and measure when the two phases differ by more than ten times. "
            "For grains with a gas between them use mechanical/H-3305."
        ),
        "formulas_latex": [
            r"\alpha = \frac{k_2}{k_1}",
            r"k_s = \frac{k_1}{1 + \upsilon_2 (1 / \alpha - 1)}, \quad k_p = k_1 [1 + \upsilon_2 (\alpha - 1)]",
            r"\begin{gathered} k_a = k_1 \frac{\alpha + 2 + 2 \upsilon_2 (\alpha - 1)}{\alpha + 2 - \upsilon_2 (\alpha - 1)} \\ k_b = k_1 \frac{3 \alpha + 2 \alpha \upsilon_2 (\alpha - 1)}{3 \alpha - \upsilon_2 (\alpha - 1)} \end{gathered}",
            r"k_M = k_1 \left[ 1 + \frac{3 \upsilon_2}{\frac{\alpha + 2}{\alpha - 1} - \upsilon_2} \right]",
            r"\begin{gathered} k_B = k_1 \left[ \alpha A_B + \sqrt{\alpha^2 A_B^2 + \alpha / 2} \right] \\ A_B = \frac{1}{4} \left( 3 \upsilon_2 - 1 + \frac{2 - 3 \upsilon_2}{\alpha} \right) \end{gathered}",
            r"k_{HC} = k_1 \frac{\alpha + (n - 1) - (n - 1)(1 - \alpha) \upsilon_2}{\alpha + (n - 1) + (1 - \alpha) \upsilon_2}, \quad n = \frac{3}{\psi}",
            r"k_{LN} = k_1 \frac{1 + A B \upsilon_2}{1 - \left( 1 + \upsilon_2 \frac{1 - \upsilon_m}{\upsilon_m^2} \right) B \upsilon_2}, \quad B = \frac{\alpha - 1}{\alpha + A}",
            r"\begin{gathered} k_L = k_1 \frac{2 k_1 + k_2 - 2 (k_1 - k_2) F}{2 k_1 + k_2 + (k_1 - k_2) F}, \quad G = \frac{(k_1 - k_2)^2}{(k_1 + k_2)^2 + k_1 k_2 / 2} \\ F = \frac{1}{2} \left[ \frac{2}{G} - 1 + 2 \upsilon_2 - \sqrt{\left( \frac{2}{G} - 1 + 2 \upsilon_2 \right)^2 - \frac{8 \upsilon_2}{G}} \right] \end{gathered}",
        ],
    },
    "mechanical/H-3303": {
        "group": "convection",
        "slug": "h-3303-rotating-shaft-roll-cooling",
        "featured_case": "H-3303-V1",
        "guidance": (
            "Use this for shafts, rolls and drums in still air or in a bath. When air blows across the "
            "roll take mechanical/H-3003 and use the larger of the two; add the radiation of hot rolls."
        ),
        "formulas_latex": [
            r"u = \pi D n, \quad Re = \frac{u D}{\nu}, \quad Gr = \frac{g \beta |t_s - t_f| D^3}{\nu^2}",
            r"Nu = 0.11 \left[ (0.5 Re^2 + Gr) Pr \right]^{0.35} \quad (Re \le 8000)",
            r"Nu = 0.076 Re^{0.7} \ (Re \le 65400), \quad Nu = 0.073 Re^{0.7} \ (Re \le 433000)",
            r"Nu = 0.11 Re^{0.68} Pr^{0.4} \quad \text{(liquid)}",
            r"h = \frac{Nu\, k}{D}, \quad Q = h \pi D L (t_s - t_f)",
            r"n_c = 1.09 \sqrt{Gr} \frac{\nu}{\pi D^2}",
        ],
    },
    "mechanical/H-3404": {
        "group": "convection",
        "slug": "h-3404-thermal-oil-glycol-properties",
        "featured_case": "H-3404-V1",
        "guidance": (
            "Use this to feed the calculations of heat transfer and pressure loss with properties at the "
            "mean temperature of the fluid. For the coldest day check the freezing point with some "
            "margin."
        ),
        "formulas_latex": [
            r"y = \sum_i \sum_j a_{ij} (T - T_0)^i (w - w_0)^j, \quad y = \rho,\ c,\ k,\ \ln \mu",
            r"\begin{gathered} \mu = \exp \left( \frac{b_1}{T + b_2} - b_3 \right) \quad \text{(oil)} \\ p_v = \exp \left( \frac{d_1}{T + d_2} - d_3 \right) \quad \text{(oil)} \end{gathered}",
            r"t_F = \sum_j f_j (w - w_0)^j - 273.15\ \mathrm{K}",
            r"\nu = \frac{\mu}{\rho}, \quad Pr = \frac{\mu c}{k}, \quad V = \frac{1}{\rho}",
        ],
    },
    "mechanical/H-4205": {
        "group": "thermal-radiation",
        "slug": "h-4205-soot-dust-flame-emissivity",
        "featured_case": "H-4205-V1",
        "guidance": (
            "Use this for flames of oil, coal and tyres and for dusty kiln gas. Find the emissivity of "
            "the clean gas with mechanical/H-4202 and the heat to the wall with mechanical/H-4203."
        ),
        "formulas_latex": [
            r"\kappa_{\lambda} = \frac{C f_v}{\lambda}, \quad C = \frac{36 \pi n k}{(n^2 - k^2 + 2)^2 + 4 n^2 k^2}",
            r"\varepsilon_s = 1 - \frac{90}{\pi^4} \sum_{j=0}^{\infty} \frac{1}{(1 + z + j)^4}, \quad z = \frac{C f_v L T}{c_2}",
            r"\kappa_P = \frac{360 \zeta(5)}{\pi^4} \frac{C f_v T}{c_2}",
            r"\varepsilon_d = 1 - \exp \left( -\frac{1.5 \varepsilon_p c_d L}{\rho_d d_d} \right)",
            r"\varepsilon = 1 - (1 - \varepsilon_s)(1 - \varepsilon_d)(1 - \varepsilon_g)",
            r"q = \varepsilon \sigma T^4, \quad T = t_f + 273.15\ \mathrm{K}",
            r"f_v = \frac{c_s}{\rho_s}",
        ],
    },
    "mechanical/H-6001": {
        "group": "heating-supply",
        "slug": "h-6001-buried-supply-return-pipes",
        "featured_case": "H-6001-V1",
        "guidance": (
            "Use this for district heating lines with a supply and a return pipe, and for a steam pipe "
            "beside its condensate pipe. For one pipe alone take mechanical/P-812, for the ground beside "
            "the line mechanical/H-6003."
        ),
        "formulas_latex": [
            r"H'_i = H_i + \frac{k_g}{h}",
            r"R_i = \frac{\ln (D_i / d_i)}{2 \pi k_i} + \frac{\operatorname{arcosh} (2 H'_i / D_i)}{2 \pi k_g}",
            r"R_m = \frac{1}{2 \pi k_g} \ln \sqrt{\frac{(H'_1 + H'_2)^2 + s^2}{(H_1 - H_2)^2 + s^2}}",
            r"\begin{gathered} t_1 - t_g = q_1 R_1 + q_2 R_m \\ t_2 - t_g = q_1 R_m + q_2 R_2 \end{gathered}",
            r"t_{Ji} = t_i - \frac{q_i \ln (D_i / d_i)}{2 \pi k_i}",
            r"q = q_1 + q_2, \quad Q = q L, \quad x_n = 1 - \frac{q}{(t_1 - t_g) / R_1 + (t_2 - t_g) / R_2}",
        ],
    },
    "mechanical/H-6003": {
        "group": "heating-supply",
        "slug": "h-6003-ground-temperature-buried-pipes",
        "featured_case": "H-6003-V1",
        "guidance": (
            "Use this to find how far a cable, a water main or trees have to be from a hot line. Take the "
            "heat losses from mechanical/H-6001 or mechanical/P-812."
        ),
        "formulas_latex": [
            r"\begin{gathered} r_i = \sqrt{(x - x_i)^2 + (z - H_i)^2} \\ r'_i = \sqrt{(x - x_i)^2 + (z + H_i + 2 k_g / h)^2} \end{gathered}",
            r"\Delta t_i = \frac{q_i}{2 \pi k_g} \ln \frac{r'_i}{r_i}",
            r"\Delta t = \sum_i \Delta t_i, \quad t_p = t_g + \Delta t",
            r"x_m = \frac{|\Delta t_i|_{max}}{\sum_i |\Delta t_i|}, \quad u = \frac{\Delta t}{\Delta t_a}",
        ],
    },
    "mechanical/H-6004": {
        "group": "heating-supply",
        "slug": "h-6004-buried-steam-pipe-insulation",
        "featured_case": "H-6004-V1",
        "guidance": (
            "Use this for steam pipes buried without a duct, with one or more inner layers that stand the "
            "temperature. When the joint gets too hot, add to the inner layers and run it again."
        ),
        "formulas_latex": [
            r"D = D_o + 2 s",
            r"\begin{gathered} R_i = \sum \frac{\ln (D_i / D_{i-1})}{2 \pi k_i} + \frac{\ln (D / D_o)}{2 \pi k_o} \\ R_g = \frac{\operatorname{arcosh} (2 H' / D)}{2 \pi k_g}, \quad H' = H + \frac{k_g}{h} \end{gathered}",
            r"q = \frac{t_s - t_g}{R_i + R_g}, \quad t_J = t_g + q R_g",
            r"s = \min \{ s : t_J \le t_{J,max} \}",
            r"t_o = t_J + \frac{q \ln (D / D_o)}{2 \pi k_o} \le f\, t_{lim}",
        ],
    },
    "mechanical/H-7304": {
        "group": "building-thermal",
        "slug": "h-7304-yearly-condensation-drying",
        "featured_case": "H-7304-V1",
        "guidance": (
            "Use this when mechanical/H-7302 shows condensation, to see if the water dries out in summer. "
            "Enter twelve months from autumn on. When water gathers, add a vapour barrier on the warm "
            "side."
        ),
        "formulas_latex": [
            r"\theta_k = t_i - (t_i - t_e) \frac{R_i + \sum_{l \le k} d_l / k_l}{R_0}",
            r"h_k = \sum_{l \le k} \frac{d_l}{\mu_l}, \quad p_i = \varphi_i p_s(t_i), \quad p_e = \varphi_e p_s(t_e)",
            r"p_k \le p_s(\theta_k), \quad p_k = p_s(\theta_k) \ \text{if} \ m_k > 0",
            r"\frac{dm_k}{d\tau} = \frac{p_{k-1} - p_k}{h_k - h_{k-1}} - \frac{p_k - p_{k+1}}{h_{k+1} - h_k}, \quad m_k \ge 0",
            r"m_{max} = \max \sum_k m_k, \quad u = \frac{m_{max}}{m_a}",
        ],
    },
    "mechanical/H-9103": {
        "group": "electronics-cooling",
        "slug": "h-9103-pin-fin-sink-fan",
        "featured_case": "H-9103-V1",
        "guidance": (
            "Use this for heat sinks with round pins in a staggered pattern and a known flow of air. For "
            "plate fins take mechanical/H-9102, which also gives the pressure loss."
        ),
        "formulas_latex": [
            r"A_{min} = n_T H \min \left\{ S_T - D,\ 2 \left[ \sqrt{S_L^2 + S_T^2 / 4} - D \right] \right\}, \quad Re = \frac{V D}{A_{min} \nu}",
            r"Nu = 0.76 \left( \frac{H}{D} \right)^{-0.11} \left( \frac{S_L}{D} \right)^{0.16} \left( \frac{S_T}{D} \right)^{0.2} Re^{0.33} Pr^{1/3} \quad (Re \le 1000)",
            r"Nu = 0.419 \left( \frac{H}{D} \right)^{-0.3} \left( \frac{S_L}{D} \right)^{0.077} \left( \frac{S_T}{D} \right)^{0.2} Re^{0.45} Pr^{1/3} \quad (Re > 1000)",
            r"\begin{gathered} Nu = 0.9 Re^{0.4} Pr^{0.36} \ (Re \le 100), \quad Nu = 0.51 Re^{0.5} Pr^{0.36} \ (Re \le 1000) \\ Nu = 0.35 (S_T / S_L)^{0.2} Re^{0.6} Pr^{0.36} \ (Re > 1000) \end{gathered}",
            r"\eta = \frac{\tanh (m H)}{m H}, \quad m = \sqrt{\frac{4 h}{k D}}",
            r"G = h \left[ \eta n \pi D H + n \left( S_T S_L - \frac{\pi D^2}{4} \right) \right], \quad n = n_T n_L",
            r"R = \frac{1}{W [1 - \exp (-G / W)]}, \quad t_s = t_a + P R",
        ],
    },
    "mechanical/H-8006": {
        "group": "furnaces",
        "slug": "h-8006-refractory-conductivity",
        "featured_case": "H-8006-V1",
        "guidance": (
            "Use this for the conductivity that mechanical/H-8001 and mechanical/H-8003 ask for. Guess "
            "the two face temperatures of the layer, take the mean conductivity, and repeat once with the "
            "temperatures that come out. For a product of today enter two points of its data sheet."
        ),
        "formulas_latex": [
            r"k(t) = k_i + (k_j - k_i) \frac{t - t_i}{t_j - t_i}",
            r"k_m = \frac{1}{t_1 - t_2} \int_{t_2}^{t_1} k(t)\, dt",
            r"k_c = k\left( \frac{t_1 + t_2}{2} \right)",
            r"q = \frac{k_m (t_1 - t_2)}{s}",
        ],
    },
    "mechanical/H-5108": {
        "group": "equipment-insulation",
        "slug": "h-5108-wet-insulation-boards",
        "featured_case": "H-5108-V1",
        "guidance": (
            "Use this after a moisture survey of a flat roof, to decide which wet boards to replace. If "
            "you know the conductivity of your own dry board, enter dry_conductance; the ratio of the "
            "tests is then applied to it. Where water condenses in a wall see mechanical/H-7304."
        ),
        "formulas_latex": [
            r"w = \frac{100\, m_w}{\rho_w s}, \quad \rho_w = 1000\ \mathrm{kg/m^3}",
            r"r = b_0 + b_1 w + b_2 w^2",
            r"\begin{gathered} C_w = r\, C_d \quad \text{(own dry value)} \\ C_w = a_0 + a_1 w + a_2 w^2 \quad \text{(tested roof)} \end{gathered}",
            r"R_d = \frac{1}{C_d}, \quad R_w = \frac{1}{C_w}",
            r"\begin{gathered} q = \frac{\Delta t}{1 / C + R_o}, \quad C = C_d,\ C_w \\ \Delta q = q_w - q_d \end{gathered}",
        ],
    },
    "mechanical/H-5112": {
        "group": "equipment-insulation",
        "slug": "h-5112-reflective-air-spaces",
        "featured_case": "H-5112-V1",
        "guidance": (
            "Give the depth of the air space on each side of the foil and the two surface temperatures. "
            "For one space only, leave the other gap out. A single gap with another gas, or at other "
            "temperatures, is in mechanical/H-3204."
        ),
        "formulas_latex": [
            r"E = \frac{1}{\frac{1}{\varepsilon_a} + \frac{1}{\varepsilon_1} - 1}",
            r"h_r = 4 \sigma E T_m^3",
            r"(h_c s)_{50} = f(\Delta t\, s^3)",
            r"\begin{gathered} h_c = (h_c)_{50} \left[ 1 + a (t_m - 10) \right] \\ a = -0.0018 \quad ((h_c s)_{50} > 0.0433) \\ a = +0.0031 \quad ((h_c s)_{50} < 0.0288) \end{gathered}",
            r"R_1 = \frac{1}{h_{c1} + h_{r1}}, \quad R_2 = \frac{1}{h_{c2} + h_{r2}}",
            r"\begin{gathered} R = R_1 + R_i + R_2, \quad q = \frac{t_1 - t_2}{R} \\ \Delta t_1 = q R_1, \quad \Delta t_2 = q R_2 \end{gathered}",
        ],
    },
    "mechanical/H-7403": {
        "group": "building-thermal",
        "slug": "h-7403-uk-u-value-conventions",
        "featured_case": "H-7403-V1",
        "guidance": (
            "Work out the U-value of the layers first and enter it as base_transmittance. Ask the maker "
            "for the point loss of the fixings. For China see mechanical/H-7001."
        ),
        "formulas_latex": [
            r"R_u = \frac{A_i}{H_e + 0.33\, n_a V}, \quad H_e = \sum A_e U_e",
            r"U_s = \frac{1}{1 / U_0 + R_u}",
            r"\Delta U_g = 0,\ 0.01 \text{ or } 0.04",
            r"\begin{gathered} \Delta U_f = n \chi + \Delta U_x, \quad \Delta U_b = \frac{L \Psi}{A} \\ \Delta U_c = 0.30 \end{gathered}",
            r"\begin{gathered} \Delta U_h = 0.015,\ 0.006 \text{ or } 0.003 \\ \Delta U_l = f (2.0 - U_s) \end{gathered}",
            r"\begin{gathered} \Delta U = \Delta U_g + \Delta U_f + \Delta U_b + \Delta U_c + \Delta U_h + \Delta U_l \\ U = U_s + \Delta U, \quad R = \frac{1}{U} \end{gathered}",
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
