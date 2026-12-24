"""Catalog presentation of evaporation, crystallization, drying and extraction (IDs D-1xxx to D-6xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

UNITOPS_GROUPS = {
    "humid-air": {
        "name": "Humid air",
        "name_zh": "湿空气",
        "description": (
            "State of humid air from two properties, vapour pressure of water over liquid and ice, and "
            "the processes of air in dryers and air conditioning: heating, cooling with condensation, "
            "mixing, evaporative cooling and humidification."
        ),
    },
    "evaporators": {
        "name": "Evaporators",
        "name_zh": "蒸发",
        "description": (
            "Properties of seawater and salt brine, boiling points and heat of dilution, single effect "
            "and batch evaporators, plant data and end point, several effects with vapour bleeding and "
            "their best number, flash and multistage flash evaporation, vapour recompression, forced "
            "circulation, falling film, calandria and vapour space, submerged combustion, cleaning, "
            "product losses, blowdown, the condenser, ponds and open water surfaces."
        ),
    },
    "crystallization": {
        "name": "Crystallization",
        "name_zh": "结晶",
        "description": (
            "Solubility curve and that of small crystals, transition of hydrates and polymorphs, yield of "
            "cooling, evaporative, vacuum, antisolvent and melt crystallization also for hydrates, purity "
            "by recrystallization and washing, supersaturation, nucleation, growth, seeding, crystal "
            "size, its spread and rates from a sieve analysis, circulation, purge, heat balance, cooling "
            "time and scraped surface units."
        ),
    },
    "drying": {
        "name": "Drying",
        "name_zh": "干燥",
        "description": (
            "Moisture on wet and dry basis, grain and wood in balance with air, shrinkage of wood, heat "
            "of bound water, drying rate, curve and time, air film coefficient, thin layer models and "
            "their fit, diffusivity, scale-up of tests, air flow, heat, fans and leak air of dryers with "
            "recirculation, reheating, heat recovery, a heat pump, a desiccant, direct firing or "
            "superheated steam, rotary dryers with diameter, length, residence time and drive, drum, "
            "tray, belt, tunnel, bin, fluidized bed, flash, steam tube, vacuum paddle, microwave and "
            "solar dryers, and solvent recovery."
        ),
    },
    "extraction-leaching": {
        "name": "Extraction and leaching",
        "name_zh": "萃取与浸取",
        "description": (
            "Distribution ratio, loading of an extractant, effect of the pH, mixture point, single stage, "
            "crosscurrent, countercurrent and fractional liquid-liquid extraction also with a curved "
            "equilibrium line, mixers and settlers with their efficiency, diameter and height of columns, "
            "best solvent flow and its loss, the leaching, percolation and washing of solids, and "
            "supercritical extraction."
        ),
    },
}

UNITOPS_SYMBOLS = {
    "Δr": r"\Delta r",
    "ΔC_a": r"\Delta C_a",
    "ΔC_b": r"\Delta C_b",
    "ΔC_1": r"\Delta C_1",
    "t_S1": r"t_{S1}",
    "t_S2": r"t_{S2}",
    "t_G2": r"t_{G2}",
    "t_G1": r"t_{G1}",
    "Δb_1": r"\Delta b_1",
    "t_a1": r"t_{a1}",
    "s_a1": r"s_{a1}",
    "t_a2": r"t_{a2}",
    "s_a2": r"s_{a2}",
    "s_b1": r"s_{b1}",
    "s_b2": r"s_{b2}",
    "Δg": r"\Delta g",
    "d_vs": r"d_{vs}",
    "We": r"We",
    "E_MD": r"E_{MD}",
    "N_OD": r"N_{OD}",
    "K_OD": r"K_{OD}",
    "Sh": r"Sh",
    "Δt_c": r"\Delta t_c",
    "c_Ca": r"c_{Ca}",
    "c_SO4": r"c_{SO4}",
    "t_wd": r"t_{wd}",
    "t_wi": r"t_{wi}",
    "u_mf": r"u_{mf}",
    "Δt_d": r"\Delta t_d",
    "Δt_l": r"\Delta t_l",
    "L_16": r"L_{16}",
    "L_84": r"L_{84}",
    "L_90": r"L_{90}",
    "Fo": r"Fo",
    "t_50": r"t_{50}",
    "Δc_m": r"\Delta c_m",
    "Δc_a": r"\Delta c_a",
    "ε_c": r"\varepsilon_c",
    "ε_u": r"\varepsilon_u",
    "Δt_f": r"\Delta t_f",
    "k_10": r"k_{10}",
    "Δt_a": r"\Delta t_a",
    "Δt_p": r"\Delta t_p",
    "t_w0": r"t_{w0}",
    "η_b": r"\eta_b",
    "c_E2": r"c_{E2}",
    "c_R2": r"c_{R2}",
    "Δx_m": r"\Delta x_m",
    "t_wg": r"t_{wg}",
    "t_dg": r"t_{dg}",
    "t_w1": r"t_{w1}",
    "φ_2g": r"\varphi_{2g}",
    "t_2g": r"t_{2g}",
    "ε_s": r"\varepsilon_s",
    "t_w2": r"t_{w2}",
    "t_w3": r"t_{w3}",
    "t_d1": r"t_{d1}",
    "W_2g": r"W_{2g}",
    "ΔX": r"\Delta X",
    "t_s2": r"t_{s2}",
    "Δt_b": r"\Delta t_b",
    "a_wg": r"a_{wg}",
    "Δt_r": r"\Delta t_r",
    "Δt_m": r"\Delta t_m",
    "Δt_e": r"\Delta t_e",
    "Δt_g": r"\Delta t_g",
    "Δt_u": r"\Delta t_u",
    "Δt_1": r"\Delta t_1",
    "t_v1": r"t_{v1}",
    "Δt_2": r"\Delta t_2",
    "t_v2": r"t_{v2}",
    "Δt_3": r"\Delta t_3",
    "t_v3": r"t_{v3}",
    "Δt_4": r"\Delta t_4",
    "t_v4": r"t_{v4}",
    "Δt_5": r"\Delta t_5",
    "t_v5": r"t_{v5}",
    "Δt_n": r"\Delta t_n",
    "B_0g": r"B_{0g}",
    "n_0g": r"n_{0g}",
    "M_Tg": r"M_{Tg}",
    "t_wa": r"t_{wa}",
    "t_d2": r"t_{d2}",
    "X_Rg": r"X_{Rg}",
}

UNITOPS = {
    "mechanical/D-2006": {
        "group": "evaporators",
        "slug": "d-2006-evaporator-heat-transfer-ranges",
        "guidance": (
            "Use this only to get a first size or to check a quotation. If your value lies far outside the "
            "range, look for scale, air in the steam or a boiling point rise that was left out. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/D-2406": {
        "group": "evaporators",
        "slug": "d-2406-natural-circulation-evaporator",
        "guidance": (
            "Use this to check the downtake and the liquid level of a calandria. Try several levels: a low "
            "level gives a high vapour share and a dry tube end, a high level moves the start of boiling up. "
            "If the losses at the exit dominate, use more tubes; if those in the downtake do, widen it. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/D-5311": {
        "group": "extraction-leaching",
        "slug": "d-5311-axial-mixing-column-height",
        "guidance": (
            "Use this when you scale up a column: put in the dispersion coefficients of the large diameter "
            "and compare the height with that for plug flow. If mixing takes most of the height, better "
            "baffles or several narrow columns help more than a taller one. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/D-4502": {
        "group": "drying",
        "slug": "d-4502-agitated-contact-dryer",
        "guidance": (
            "Use this to size a paddle, disc or tray dryer under vacuum, or to see what limits it. If the "
            "coefficient of the bed is far below the contact coefficient, mix faster or use a thinner bed; a "
            "hotter wall helps in both cases. Fit the mixing number to one drying test before you scale up. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/D-5109": {
        "group": "extraction-leaching",
        "slug": "d-5109-extraction-stripping-circuit",
        "guidance": (
            "Use this to balance a copper or similar metal circuit: change the flows and the stages and "
            "watch the raffinate and the rich electrolyte together. The stripped organic phase sets the "
            "lowest raffinate, so more acid in the electrolyte often helps more than another extraction "
            "stage. It is part of the hosted service."
        ),
    },
    "mechanical/D-6102": {
        "group": "extraction-leaching",
        "slug": "d-6102-supercritical-extraction-curve",
        "guidance": (
            "Fit the two parameters and the share in broken cells to a small test, then use this to choose "
            "the time of a batch. Stop soon after the falling rate ends: later the solvent leaves almost "
            "empty. When you scale up, keep the same solvent per solid and time, or enter the transfer "
            "coefficients. It is part of the hosted service."
        ),
    },
    "mechanical/D-2104": {
        "group": "evaporators",
        "slug": "d-2104-evaporator-preheaters-condensate-flash",
        "guidance": (
            "Use this to see how much steam preheaters and flash pots save on a forward feed evaporator, "
            "next to the plain plant. Start with one preheater per effect and flashing on, then take away "
            "what saves little. Vapour bled from an early effect saves less than vapour from a late one. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/D-2204": {
        "group": "evaporators",
        "slug": "d-2204-multistage-flash-stages",
        "guidance": (
            "Use this after the quick estimate of mechanical/D-2202 to get the flows and the areas of a "
            "multistage flash plant. More stages save area; a hotter top brine saves steam. Watch the "
            "smallest difference in the condensers: below about 2 °C the area grows fast. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/D-2205": {
        "group": "evaporators",
        "slug": "d-2205-multiple-effect-distillation-seawater",
        "guidance": (
            "Use this to choose the number of effects of a low temperature plant for seawater. Each effect "
            "adds a little less than 1 kg of distillate per kg of steam and takes some of the temperature "
            "difference, so the area rises steeply at the end. Keep the first effect at or below about 70 °C "
            "against scale. It is part of the hosted service."
        ),
    },
    "mechanical/D-2302": {
        "group": "evaporators",
        "slug": "d-2302-mvr-evaporator-heat-balance",
        "guidance": (
            "Use this to size an evaporator with a vapour compressor and to see whether it runs without live "
            "steam. A small lift saves power and costs heating surface. If much live steam is needed, "
            "preheat the feed further with the condensate and the product. It is part of the hosted service."
        ),
    },
    "mechanical/D-5104": {
        "group": "extraction-leaching",
        "slug": "d-5104-hunter-nash-ternary-extraction",
        "guidance": (
            "Use this when solvent and carrier dissolve in each other, so that the simple equations with "
            "constant flows no longer hold. Enter measured tie lines from low to high solute, at the "
            "temperature of the plant. Take more solvent if the stages run into a pinch. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/D-6003": {
        "group": "extraction-leaching",
        "slug": "d-6003-leaching-variable-underflow",
        "guidance": (
            "Use this when thick solution clings to the solids, as with oil or sugar, so that the first "
            "stages carry more solution than the last. Measure the retention with solutions of different "
            "strength and fit the polynomial. With constant retention the result is that of "
            "mechanical/D-6002. It is part of the hosted service."
        ),
    },
    "mechanical/D-2102": {
        "group": "evaporators",
        "slug": "d-2102-multiple-effect-forward-feed",
        "guidance": (
            "Use this for the first complete design of a double to quintuple effect evaporator. Take the "
            "coefficients from similar plants, effect by effect, since they fall as the solution thickens. "
            "Then compare the number of effects: each one saves steam and costs heating surface. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/D-2103": {
        "group": "evaporators",
        "slug": "d-2103-evaporator-feed-arrangements",
        "guidance": (
            "Use this when the feed is cold or the concentrate is viscous, where backward or mixed feed "
            "often beats forward feed. The result shows forward feed next to it. Give coefficients that suit "
            "the chosen path, since the thick liquid then boils in a hotter effect. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/D-3207": {
        "group": "crystallization",
        "slug": "d-3207-crystallizer-cascade",
        "guidance": (
            "Use this to see what several stirred crystallizers in a row bring over a single one. More "
            "stages narrow the size distribution, but only as long as the later stages make few new nuclei. "
            "Take the rates of growth and nucleation from measurements in each stage. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/D-3208": {
        "group": "crystallization",
        "slug": "d-3208-fines-and-classified-removal",
        "guidance": (
            "Use this to judge a fines loop or a classifying leg on a crystallizer. Dissolving fines makes "
            "larger crystals; taking coarse crystals out faster makes the product more even but finer. Give "
            "the nucleation order if you know it, since the growth rate then settles at a new value. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/D-3211": {
        "group": "crystallization",
        "slug": "d-3211-batch-crystallizer-simulation",
        "guidance": (
            "Use this to compare cooling curves and seed loads before a trial in the plant. Aim for a small "
            "share of new crystals: seed more, or cool slowly at first and faster at the end. The kinetic "
            "constants must come from tests with the same solution. It is part of the hosted service."
        ),
    },
    "mechanical/D-4208": {
        "group": "drying",
        "slug": "d-4208-rotary-dryer-design",
        "guidance": (
            "Use this to size a direct heat rotary dryer in one run, from the feed to the shell, the flights "
            "and the filling. Round the diameter and length to a standard shell and run it again. If the "
            "filling falls outside 5 to 15 %, change the slope or the speed. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/D-4305": {
        "group": "drying",
        "slug": "d-4305-corn-drying-simulation",
        "guidance": (
            "Use this to find the drying time of shelled corn and how unevenly a bed dries. The layer at the "
            "air inlet overdries while the last one is still wet, so look at both and not only at the "
            "average. Check the grain temperature against the limit for the use of the corn. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/D-1001": {
        "group": "humid-air",
        "slug": "d-1001-humid-air-state",
        "featured_case": "D-1001-V1",
        "guidance": (
            "Use this wherever a chart of humid air would be read: dryers, cooling towers, air "
            "conditioning, condensation. Give the temperature and one more property. For the processes "
            "between two states see mechanical/D-1008, mechanical/D-1009 and mechanical/D-1004."
        ),
        "formulas_latex": [
            r"p_v = \varphi\, p_s(t) \ \text{or} \ p_s(t_d)",
            r"W = \frac{0.621945\, p_v}{p_u - p_v}, \quad W_s = \frac{0.621945\, p_s(t)}{p_u - p_s(t)}",
            r"\begin{gathered} W = \frac{(2501 - 2.326\, t_w)\, W_s(t_w) - 1.006\, (t - t_w)}{2501 + 1.86\, t - 4.186\, t_w} \\ \text{over ice:} \ 2830 - 0.24\, t_w \ \text{and} \ 2830 + 1.86\, t - 2.1\, t_w \end{gathered}",
            r"h = 1.006\, t + W (2501 + 1.86\, t), \quad c_h = 1.006 + 1.86\, W",
            r"v = \frac{0.287042\, (t + 273.15)(1 + 1.607858\, W)}{p_u}, \quad \rho = \frac{1 + W}{v}",
            r"p_u = 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559} \ \text{from the altitude}",
        ],
    },
    "mechanical/D-1002": {
        "group": "humid-air",
        "slug": "d-1002-water-vapor-pressure",
        "featured_case": "D-1002-V1",
        "guidance": (
            "Use this for the pressure at which water boils or condenses between -100 and 200 °C, for dew "
            "points, and for the greatest humidity of a gas. For steam and its enthalpy use "
            "mechanical/P-123."
        ),
        "formulas_latex": [
            r"\begin{gathered} \ln(1000\, p_s) = -\frac{5800.2206}{T} + 1.3914993 - 0.048640239\, T + 4.1764768 \cdot 10^{-5}\, T^2 \\ - 1.4452093 \cdot 10^{-8}\, T^3 + 6.5459673 \ln T \quad \text{(liquid)}, \quad T = t_s + 273.15 \end{gathered}",
            r"\begin{gathered} \ln(1000\, p_s) = -\frac{5674.5359}{T} + 6.3925247 - 0.009677843\, T + 6.2215701 \cdot 10^{-7}\, T^2 \\ + 2.0747825 \cdot 10^{-9}\, T^3 - 9.484024 \cdot 10^{-13}\, T^4 + 4.1635019 \ln T \quad \text{(ice)} \end{gathered}",
            r"\rho_v = \frac{0.621945\, p_s}{0.287042\, T}",
            r"s_p = \frac{d p_s}{d t}",
            r"W_s = \frac{0.621945\, p_s}{p - p_s}",
        ],
    },
    "mechanical/D-1004": {
        "group": "humid-air",
        "slug": "d-1004-evaporative-cooling",
        "featured_case": "D-1004-V1",
        "guidance": (
            "Use this for pad coolers, spray chambers and for air that dries a wet material without other "
            "heat. The wet bulb temperature is the limit. When the water is much warmer or colder than "
            "that use mechanical/D-1010."
        ),
        "formulas_latex": [
            r"W(t) = \frac{(2501 - 2.326\, t_s)\, W_s - 1.006\, (t - t_s)}{2501 + 1.86\, t - 4.186\, t_s}",
            r"t_s: \ W(t_1) = W_1",
            r"W_2 = W(t_2), \ \text{or} \ t_2 \ \text{from} \ \varphi(t_2, W_2) = \varphi_2",
            r"\Delta W = W_2 - W_1",
            r"\varepsilon_s = \frac{t_1 - t_2}{t_1 - t_s}",
            r"m_w = G_a\, \Delta W, \quad G_a = \frac{Q}{v_1}",
        ],
    },
    "mechanical/D-1007": {
        "group": "humid-air",
        "slug": "d-1007-air-mixing",
        "featured_case": "D-1007-V1",
        "guidance": (
            "Use this for outdoor air mixed with return air, for the recirculation of a dryer and for "
            "plumes. If fog appears, heat one of the streams first or mix less of the cold one."
        ),
        "formulas_latex": [
            r"G_i = \frac{Q_i}{v_i}, \quad x_2 = \frac{G_2}{G_1 + G_2}",
            r"W_m = W_1 + x_2 (W_2 - W_1), \quad h_3 = h_1 + x_2 (h_2 - h_1)",
            r"t_3 = \frac{h_3 - 2501\, W_m}{1.006 + 1.86\, W_m}, \quad W_3 = W_m \ \text{(no fog)}",
            r"h_3 = h(t_3, W_s(t_3)) + (W_m - W_s(t_3)) \cdot 4.186\, t_3, \quad W_3 = W_s(t_3) \ \text{(fog)}",
            r"m_f = G_3 (W_m - W_3), \quad G_3 = G_1 + G_2",
            r"Q_3 = G_3\, v_3",
        ],
    },
    "mechanical/D-1008": {
        "group": "humid-air",
        "slug": "d-1008-air-heating",
        "featured_case": "D-1008-V1",
        "guidance": (
            "Use this for the air heater of a dryer or of a ventilation system. The water content stays "
            "the same while the relative humidity falls sharply, which is why warm air dries. The dryer "
            "itself is in mechanical/D-4101."
        ),
        "formulas_latex": [
            r"G_a = \frac{Q}{v_1}",
            r"\Delta h = (1.006 + 1.86\, W)(t_2 - t_1)",
            r"q = \frac{G_a\, \Delta h}{3600}",
            r"\varphi_2 = \frac{p\, W}{(0.621945 + W)\, p_s(t_2)}",
            r"Q_2 = G_a\, v_2",
        ],
    },
    "mechanical/D-1009": {
        "group": "humid-air",
        "slug": "d-1009-air-cooling-dehumidification",
        "featured_case": "D-1009-V1",
        "guidance": (
            "Use this for cooling coils, condensers in closed drying loops and air dryers by cooling. "
            "Leave the outlet humidity out for saturated air; a real coil leaves somewhat drier air for "
            "the same temperature."
        ),
        "formulas_latex": [
            r"G_a = \frac{Q}{v_1}",
            r"W_2 = \min[W_1, W_s(t_2)], \ \text{or from} \ \varphi_2",
            r"m_w = G_a (W_1 - W_2)",
            r"q = \frac{G_a [h_1 - h_2 - (W_1 - W_2) \cdot 4.186\, t_2]}{3600}",
            r"q_s = \frac{G_a (1.006 + 1.86\, W_1)(t_1 - t_2)}{3600}, \quad q_l = q - q_s",
            r"x_s = \frac{q_s}{q}",
        ],
    },
    "mechanical/D-1010": {
        "group": "humid-air",
        "slug": "d-1010-air-humidification",
        "featured_case": "D-1010-V1",
        "guidance": (
            "Use this for steam humidifiers, atomizers and spray nozzles that evaporate completely. Steam "
            "hardly changes the temperature, water cools the air. Without another heat source the limit "
            "is in mechanical/D-1004."
        ),
        "formulas_latex": [
            r"h_l = 4.186\, t_l \ \text{(water)}, \ \text{saturated steam at} \ t_l \ \text{(steam)}",
            r"h_2 = h_1 + (W_2 - W_1)\, h_l",
            r"t_2 = \frac{h_2 - 2501\, W_2}{1.006 + 1.86\, W_2}",
            r"m_w = G_a (W_2 - W_1), \quad G_a = \frac{Q}{v_1}",
            r"\varphi_2 = \frac{p\, W_2}{(0.621945 + W_2)\, p_s(t_2)}",
        ],
    },
    "mechanical/D-1101": {
        "group": "drying",
        "slug": "d-1101-moisture-basis",
        "featured_case": "D-1101-V1",
        "guidance": (
            "Use this first when a moisture is quoted without its basis or when a balance is needed: 80 % "
            "on wet basis is 400 % on dry basis. Drying times in mechanical/D-4004 and mechanical/D-4006 "
            "use the dry basis."
        ),
        "formulas_latex": [
            r"X = \frac{x}{1 - x}, \quad x = \frac{X}{1 + X}",
            r"m_s = \frac{m}{1 + X_1}, \quad m_w = m - m_s",
            r"\Delta X = X_1 - X_2, \quad y_m = \frac{\Delta X}{1 + X_1}",
            r"m_v = m_s\, \Delta X, \quad m_2 = m_s (1 + X_2)",
        ],
    },
    "mechanical/D-1103": {
        "group": "drying",
        "slug": "d-1103-grain-equilibrium-moisture",
        "featured_case": "D-1103-V1",
        "guidance": (
            "Use this to see how far air can dry grain and which moisture is safe in a store. The "
            "constants for shelled corn are built in; for other grain give its own. Wood is in "
            "mechanical/D-1104."
        ),
        "formulas_latex": [
            r"1 - \varphi_e = \exp \left[ -K_H (t + C_H) (100 X_e)^{N_H} \right]",
            r"\varphi_e = \exp \left[ - \frac{A_P}{t + C_P} \exp (-100 B_P X_e) \right]",
            r"x_e = \frac{X_e}{1 + X_e}",
        ],
    },
    "mechanical/D-1104": {
        "group": "drying",
        "slug": "d-1104-wood-equilibrium-moisture",
        "featured_case": "D-1104-V1",
        "guidance": (
            "Use this to choose the climate of a kiln, a store or a room for wood. The moisture on the "
            "wet and the dry basis is converted in mechanical/D-1101, the shrinkage follows in "
            "mechanical/D-1105."
        ),
        "formulas_latex": [
            r"\begin{gathered} A = 349 + 1.29 t + 0.0135 t^2 \\ K = 0.805 + 0.000736 t - 0.00000273 t^2 \end{gathered}",
            r"\begin{gathered} K_1 = 6.27 - 0.00938 t - 0.000303 t^2 \\ K_2 = 1.91 + 0.0407 t - 0.000293 t^2 \end{gathered}",
            r"X_e = \frac{18}{A} \left[ \frac{K \varphi}{1 - K \varphi} + \frac{K_1 K \varphi + 2 K_1 K_2 (K \varphi)^2}{1 + K_1 K \varphi + K_1 K_2 (K \varphi)^2} \right]",
            r"X_e(t, \varphi_w) = X_w",
            r"x_e = \frac{X_e}{1 + X_e}",
        ],
    },
    "mechanical/D-1105": {
        "group": "drying",
        "slug": "d-1105-wood-shrinkage",
        "featured_case": "D-1105-V1",
        "guidance": (
            "Use this for the oversize of green lumber and for gaps in floors and panels. Take the total "
            "shrinkage of the species for the direction across the board. The moisture that the air gives "
            "is in mechanical/D-1104."
        ),
        "formulas_latex": [
            r"S(X) = S_0 \frac{\max (X_f - X, 0)}{X_f}, \quad S_2 = S(X_2)",
            r"b_0 = \frac{b_1}{1 - S(X_1)}",
            r"b_2 = b_0 (1 - S_2)",
            r"\Delta b = b_2 - b_1, \quad y_b = \frac{b_2}{b_1} - 1",
            r"\Delta b_1 = - \frac{b_0 S_0}{100 X_f}",
        ],
    },
    "mechanical/D-1106": {
        "group": "drying",
        "slug": "d-1106-bound-water-heat",
        "featured_case": "D-1106-V1",
        "guidance": (
            "Use this for the heat of a dryer that takes grain or another solid to a low moisture. The "
            "latent heat of free water alone is too low there. The isotherm itself is in "
            "mechanical/D-1103."
        ),
        "formulas_latex": [
            r"r_0 = 2.326 \left[ 1094 - 0.57 (1.8 t + 32) \right], \quad R_r = 1 + 4.35 e^{-28.25 X}",
            r"y = K_H (t + C_H) (100 X)^{N_H}, \quad R_r = 1 + \frac{\partial \ln \varphi / \partial t}{\mathrm{d} \ln p_s / \mathrm{d} t}",
            r"\frac{\partial \ln \varphi}{\partial t} = \frac{y / (t + C_H)}{e^y - 1}",
            r"r_b = r_0 R_r, \quad \Delta r = r_b - r_0",
        ],
    },
    "mechanical/D-1107": {
        "group": "drying",
        "slug": "d-1107-moist-solid-enthalpy",
        "featured_case": "D-1107-V1",
        "guidance": (
            "Use this for the sensible heat of feed and product in the heat balance of a dryer. Convert a "
            "moisture on wet basis with mechanical/D-1101 first."
        ),
        "formulas_latex": [
            r"c_d = \frac{c_s}{1000} + 4.186 X, \quad c_m = \frac{c_d}{1 + X}",
            r"h_1 = c_d t_1, \quad h_m = \frac{h_1}{1 + X}",
            r"q_s = c_d (t_2 - t_1), \quad Q_s = \frac{L_s q_s}{3600}",
        ],
    },
    "mechanical/D-1201": {
        "group": "evaporators",
        "slug": "d-1201-seawater-properties",
        "featured_case": "D-1201-V1",
        "guidance": (
            "Use this for heat exchangers, evaporators and pumps with seawater or its brine. The "
            "viscosity and the boiling point rise are in mechanical/D-1202. For a solution of sodium "
            "chloride use mechanical/D-1206."
        ),
        "formulas_latex": [
            r"\begin{gathered} \rho = 999.9 + 2.034 \cdot 10^{-2} t - 6.162 \cdot 10^{-3} t^2 + 2.261 \cdot 10^{-5} t^3 - 4.657 \cdot 10^{-8} t^4 \\ + S (802.0 - 2.001 t + 1.677 \cdot 10^{-2} t^2 - 3.060 \cdot 10^{-5} t^3 - 1.613 \cdot 10^{-5} S t^2) \end{gathered}",
            r"c_p = 1000 (A + B T + C T^2 + D T^3)",
            r"\begin{gathered} \log_{10} (1000 \lambda) = \log_{10} (240 + 0.2 S) \\ + 0.434 \left( 2.3 - \frac{343.5 + 37 S}{T} \right) \left( 1 - \frac{T}{647 + 30 S} \right)^{1/3} \end{gathered}",
            r"h = h_w(t) - S\, \Delta h(t, S)",
            r"p_v = p_s(t) \exp (-0.45818\, S - 2.0443\, S^2)",
            r"\begin{gathered} r = (2501 - 2.369 t + 2.678 \cdot 10^{-4} t^2 - 8.103 \cdot 10^{-6} t^3 - 2.079 \cdot 10^{-8} t^4) (1 - S) \\ c = \rho S \end{gathered}",
        ],
    },
    "mechanical/D-1202": {
        "group": "evaporators",
        "slug": "d-1202-seawater-boiling-point-viscosity",
        "featured_case": "D-1202-V1",
        "guidance": (
            "Use this for the boiling temperature of seawater in an evaporator or a flash stage, for "
            "pressure drops and for the least pressure of reverse osmosis. Density and specific heat are "
            "in mechanical/D-1201."
        ),
        "formulas_latex": [
            r"\mu = \mu_w (1 + A S + B S^2), \quad \mu_w = 1000 \left[ 4.2844 \cdot 10^{-5} + \frac{1}{0.157 (t + 64.993)^2 - 91.296} \right]",
            r"\begin{gathered} A = 1.541 + 1.998 \cdot 10^{-2} t - 9.52 \cdot 10^{-5} t^2 \\ B = 7.974 - 7.561 \cdot 10^{-2} t + 4.724 \cdot 10^{-4} t^2 \end{gathered}",
            r"\begin{gathered} \Delta t_b = (17.95 + 0.2823 t - 4.584 \cdot 10^{-4} t^2) S^2 \\ + (6.56 + 5.267 \cdot 10^{-2} t + 1.536 \cdot 10^{-4} t^2) S \end{gathered}",
            r"t_s = t - \Delta t_b \quad \text{or} \quad t = t_s(p) + \Delta t_b",
            r"\nu = \frac{1000 \mu}{\rho}, \quad Pr = \frac{c_p \mu}{1000 \lambda}",
            r"\pi_o = \varphi(t, S) \frac{S}{(1 - S) M_s} \cdot \frac{\rho_w R T}{10^6}",
        ],
    },
    "mechanical/D-1203": {
        "group": "evaporators",
        "slug": "d-1203-duhring-rule",
        "featured_case": "D-1203-V1",
        "guidance": (
            "Use this when the boiling point of a solution is known at two pressures, for example from a "
            "data sheet, and is needed at a third. If only the water activity is known use "
            "mechanical/D-1204."
        ),
        "formulas_latex": [
            r"m_d = \frac{t_{s2} - t_{s1}}{t_{w2} - t_{w1}}",
            r"t_0 = t_{s1} - m_d\, t_{w1}",
            r"t_s = t_0 + m_d\, t_w, \quad t_w: \ \text{boiling point of water at} \ p",
            r"\Delta t_b = t_s - t_w",
        ],
    },
    "mechanical/D-1204": {
        "group": "evaporators",
        "slug": "d-1204-boiling-point-rise",
        "featured_case": "D-1204-V1",
        "guidance": (
            "Use this for the boiling point rise that an evaporator loses from its temperature "
            "difference. A measured water activity is best; the estimate from the mole fraction holds for "
            "dilute solutions."
        ),
        "formulas_latex": [
            r"n_s = \frac{i\, x}{M_s}, \quad n_w = \frac{1 - x}{18.015}",
            r"a_w = \frac{n_w}{n_w + n_s}, \ \text{or as given}",
            r"a_w\, p_s(t_s) = p, \quad p_s(t_w) = p",
            r"\Delta t_b = t_s - t_w",
            r"\Delta t_r = -\frac{R\, (t_w + 273.15)^2 \ln a_w}{18.015\, r}",
        ],
    },
    "mechanical/D-1205": {
        "group": "evaporators",
        "slug": "d-1205-static-head-boiling-rise",
        "featured_case": "D-1205-V1",
        "guidance": (
            "Use this for evaporators with a deep pool or long tubes, above all under vacuum, where a "
            "metre of liquid counts most. The boiling point rise by the solute comes from "
            "mechanical/D-1204."
        ),
        "formulas_latex": [
            r"p_b = p_0 + \frac{\rho\, (1 - \varepsilon) \cdot 9.80665\, H}{1000}, \quad p_m = \frac{p_0 + p_b}{2}",
            r"t_1 = t_{sat}(p_0) + \Delta t_b",
            r"t_m = t_{sat}(p_m) + \Delta t_b, \quad t_b = t_{sat}(p_b) + \Delta t_b",
            r"\Delta t_m = t_m - t_1, \quad \Delta t_h = t_b - t_1",
            r"\Delta t_e = t_h - t_m, \quad x_h = \frac{\Delta t_m}{t_h - t_1}",
        ],
    },
    "mechanical/D-1206": {
        "group": "evaporators",
        "slug": "d-1206-sodium-chloride-brine",
        "featured_case": "D-1206-V1",
        "guidance": (
            "Use this for salt evaporators and crystallizers. Give the temperature, or the pressure at "
            "which the brine boils. The salt that crystallizes follows from mechanical/D-3001. For the "
            "mix of salts in the sea use mechanical/D-1201."
        ),
        "formulas_latex": [
            r"x_s = 0.2628 + 62.75 \cdot 10^{-6} t + 1.084 \cdot 10^{-6} t^2, \quad s = \frac{x_s}{1 - x_s}",
            r"\rho = \sum_i \sum_j a_{ij} x^j t^i, \quad h = \sum_i \sum_j b_{ij} x^j t^i",
            r"a_w = \frac{P(t, x)}{P(t, 0)}, \quad P = \sum_i \sum_j c_{ij} x^j t^i",
            r"p_v = a_w\, p_s(t)",
            r"\Delta t_b = t - t_s(p_v)",
            r"y_s = \frac{x / (1 - x)}{s}, \quad c = \rho x",
        ],
    },
    "mechanical/D-1207": {
        "group": "evaporators",
        "slug": "d-1207-heat-of-dilution",
        "featured_case": "D-1207-V1",
        "guidance": (
            "Use this before lye or acid is diluted or two strengths are mixed. Take the integral heats "
            "of solution from a table for the moles of water per mole at both strengths. For the enthalpy "
            "of moist air see mechanical/D-1001."
        ),
        "formulas_latex": [
            r"n_s = \frac{1000\, m_1 x_1}{M_s}",
            r"m_2 = \frac{m_1 x_1}{x_2}, \quad m_w = m_2 - m_1",
            r"Q_d = \frac{n_s (H_1 - H_2)}{1000}",
            r"\Delta t_d = \frac{1000\, Q_d}{m_2\, c_2 / 1000}",
            r"t_m = 25 + \frac{\frac{m_1 c_1}{1000} (t_1 - 25) + 4.186\, m_w (t_w - 25)}{m_2\, c_2 / 1000} + \Delta t_d",
            r"q_s = \frac{1000\, Q_d}{m_1 x_1}",
            r"Q_c = \frac{m_2\, c_2}{1000} \cdot \frac{t_m - t_2}{1000}",
        ],
    },
    "mechanical/D-2001": {
        "group": "evaporators",
        "slug": "d-2001-single-effect-evaporator",
        "featured_case": "D-2001-V1",
        "guidance": (
            "Use this for the size and the steam of one evaporator body, or to find the heat transfer "
            "coefficient of one that runs. For several bodies start with mechanical/D-2106 and split the "
            "temperatures with mechanical/D-2101."
        ),
        "formulas_latex": [
            r"L = \frac{F\, x_F}{x_P}, \quad V = F - L",
            r"t_1 = t_{sat}(p_1) + \Delta t_b, \quad t_S = t_{sat}(p_S), \quad \Delta t = t_S - t_1",
            r"q_F = \frac{F\, c_F (t_1 - t_F)}{3.6 \cdot 10^6}",
            r"q = q_F + \frac{V [h_v(t_1, p_1) - h_w(t_1)]}{3600}",
            r"S = \frac{3600\, q}{(1 - x_l)\, r(t_S)}, \quad e_s = \frac{V}{S}",
            r"A = \frac{1000\, q}{U\, \Delta t}, \quad g_v = \frac{V}{A}, \quad x_A = \frac{A}{A_g}",
            r"U_n = \frac{1000\, q}{A_g\, \Delta t}",
        ],
    },
    "mechanical/D-2004": {
        "group": "evaporators",
        "slug": "d-2004-batch-evaporation-time",
        "featured_case": "D-2004-V1",
        "guidance": (
            "Use this for a kettle or a batch evaporator. Take the boiling points from mechanical/D-1204 "
            "and the coefficients from a run. Feed that keeps the level leaves more surface covered but "
            "must be warmed while the batch boils."
        ),
        "formulas_latex": [
            r"P = \frac{F x_F}{x_P}, \quad W = F - P",
            r"m_0 = F \ \text{(all at the start)}, \quad m_0 = P \ \text{(level kept)}",
            r"t_h = \frac{m_0\, c_F}{3600\, U_1 A} \ln \frac{t_S - t_F}{t_S - t_1}",
            r"q_1 = \frac{U_1 (t_S - t_1)}{1000}, \quad q_2 = \frac{U_2 (t_S - t_2)}{1000}, \quad q_m = \frac{q_1 - q_2}{\ln (q_1 / q_2)}",
            r"\begin{gathered} e = r(t_a) + \frac{c_F (t_a - t_F)}{1000} \ \text{(level kept)}, \ \text{or} \ e = r(t_a) \\ t_a = \frac{t_1 + t_2}{2} \end{gathered}",
            r"t_b = \frac{W e}{3600\, A\, q_m}, \quad t_t = t_h + t_b",
            r"R_1 = \frac{3600\, q_1 A}{e}, \quad R_2 = \frac{3600\, q_2 A}{e}",
            r"Q = \frac{m_0\, c_F (t_1 - t_F) / 1000 + W e}{3600}",
        ],
    },
    "mechanical/D-2005": {
        "group": "evaporators",
        "slug": "d-2005-evaporator-cleaning-interval",
        "featured_case": "D-2005-V1",
        "guidance": (
            "Use this when an evaporator loses capacity between two cleanings and the plant sells all it "
            "can make. Measure the coefficient just after a cleaning and once later. mechanical/D-2001 "
            "gives a coefficient from running data."
        ),
        "formulas_latex": [
            r"b = \frac{10^6 \left( 1/U_t^2 - 1/U_0^2 \right)}{t_t}",
            r"t_o = t_c + 2 \sqrt{\frac{10^6\, t_c}{b\, U_0^2}}",
            r"U_e = \frac{1}{\sqrt{1/U_0^2 + b\, t_o / 10^6}}",
            r"U(t) = \frac{2 t}{\left( \sqrt{1/U_0^2 + b\, t / 10^6} + 1/U_0 \right) (t + t_c)}",
            r"U_m = U(t_o), \quad U_p = U(t_p)",
            r"y_c = \frac{U_m}{U_0}, \quad y_p = \frac{U_p}{U_m}",
            r"n_y = \frac{H_y}{t_o + t_c}",
        ],
    },
    "mechanical/D-2007": {
        "group": "evaporators",
        "slug": "d-2007-water-surface-evaporation",
        "featured_case": "D-2007-V1",
        "guidance": (
            "Use this for indoor pools, open tanks and basins with calm water. For the climate of the "
            "hall take the water to a dehumidifier or to fresh air with mechanical/D-1009. For brine "
            "under the sun use mechanical/D-2008."
        ),
        "formulas_latex": [
            r"f_e = 25 + 19 v_a",
            r"W_s = \frac{0.621945\, p_s(t_s)}{p - p_s(t_s)}, \quad \Delta W = W_s - W_a",
            r"m_A = f_e\, \Delta W, \quad m_v = m_A A",
            r"m_d = 24 m_v, \quad h_d = 24 m_A",
            r"q = \frac{m_v\, r(t_s)}{3600}",
        ],
    },
    "mechanical/D-2008": {
        "group": "evaporators",
        "slug": "d-2008-evaporation-pond",
        "featured_case": "D-2008-V1",
        "guidance": (
            "Use this for salt works, brine from desalination or mine water. Take the evaporation of "
            "fresh water and the rain from the climate station, and the brine factor from local ponds. "
            "The state of humid air is in mechanical/D-1001."
        ),
        "formulas_latex": [
            r"E_n = f_b E_w - P_r",
            r"Q_w = Q_1 \left( 1 - \frac{c_1}{c_2} \right)",
            r"A = \frac{1000\, Q_w}{E_n}",
            r"Q_2 = Q_1 \frac{c_1}{c_2} - \frac{s_g A}{1000}",
            r"y_l = \frac{s_g A\, c_2}{1000\, Q_1 c_1}",
            r"m_s = Q_2 c_2",
            r"t_h = \frac{A\, h_b}{Q_1}",
        ],
    },
    "mechanical/D-2009": {
        "group": "evaporators",
        "slug": "d-2009-measured-evaporator-coefficient",
        "featured_case": "D-2009-V1",
        "guidance": (
            "Use this on readings of a running evaporator to see how much it has fouled. Take the boiling "
            "temperature of the solution from mechanical/D-1204. When to clean follows from "
            "mechanical/D-2307."
        ),
        "formulas_latex": [
            r"q = \frac{F \frac{c_F}{1000} (t_1 - t_F) + W r(t_1)}{3600}",
            r"U = \frac{1000\, q}{A (t_S - t_1)}, \quad q_A = \frac{q}{A}, \quad \Delta t = t_S - t_1",
            r"R_f = \frac{1}{U} - \frac{1}{U_c}, \quad y_U = \frac{U}{U_c}",
            r"y_q = 1 - \frac{3600\, q}{S r(t_S)}, \quad R_S = \frac{W}{S}",
        ],
    },
    "mechanical/D-2010": {
        "group": "evaporators",
        "slug": "d-2010-concentration-end-point",
        "featured_case": "D-2010-V1",
        "guidance": (
            "Use this for a batch that is stopped by its density or its level. Fit the density of the "
            "solids to one measured solution. The time the batch takes is in mechanical/D-2004."
        ),
        "formulas_latex": [
            r"\rho(x) = \frac{1}{x / \rho_s + (1 - x) / \rho_w}, \quad \rho_1 = \rho(x_1), \quad \rho_2 = \rho(x_2)",
            r"m_2 = \frac{m_1 x_1}{x_2}, \quad W = m_1 - m_2",
            r"V_1 = \frac{m_1}{\rho_1}, \quad V_2 = \frac{m_2}{\rho_2}, \quad R_V = \frac{V_2}{V_1}",
            r"x_m = \frac{1 / \rho_w - 1 / \rho_m}{1 / \rho_w - 1 / \rho_s}",
            r"W_l = m_1 x_1 \left( \frac{1}{x_m} - \frac{1}{x_2} \right)",
        ],
    },
    "mechanical/D-2101": {
        "group": "evaporators",
        "slug": "d-2101-multiple-effect-temperatures",
        "featured_case": "D-2101-V1",
        "guidance": (
            "Use this for the first round of a multiple effect design with equal areas. Then make the "
            "heat balance of each effect with mechanical/D-2001 and shift the temperatures until the "
            "areas agree."
        ),
        "formulas_latex": [
            r"\Delta t_g = t_S - t_C, \quad \Delta t_u = \Delta t_g - \sum b_i",
            r"\Delta t_i = \Delta t_u\, \frac{1 / U_i}{\sum 1 / U_j}",
            r"t_1 = t_S - \Delta t_1, \quad t_i = t_{v,i-1} - \Delta t_i",
            r"t_{vi} = t_i - b_i",
            r"q_A = \frac{\Delta t_u}{1000 \sum 1 / U_j}",
        ],
    },
    "mechanical/D-2105": {
        "group": "evaporators",
        "slug": "d-2105-optimum-effects",
        "featured_case": "D-2105-V1",
        "guidance": (
            "Use this in the first study of an evaporation plant. The steam economy of a given train "
            "follows from mechanical/D-2106, the temperatures of the effects from mechanical/D-2101."
        ),
        "formulas_latex": [
            r"C_f(n) = \frac{C_1}{n_y} n^{n_C}",
            r"S_e(n) = S_1 (1 + S_2 + S_2^2 + \dots + S_2^{n - 1})",
            r"C_s(n) = \frac{H_y V P_s}{1000\, S_e(n)}",
            r"C_y = C_f + C_s \rightarrow \min \quad \text{at } n = n_e",
            r"\begin{gathered} D_1 = \frac{V}{S_e}, \quad \Delta C_1 = C_y(1) - C_y(n_e) \\ \Delta C_a = C_y(n_e - 1) - C_y(n_e) \\ \Delta C_b = C_y(n_e + 1) - C_y(n_e) \end{gathered}",
        ],
    },
    "mechanical/D-2106": {
        "group": "evaporators",
        "slug": "d-2106-multiple-effect-estimate",
        "featured_case": "D-2106-V1",
        "guidance": (
            "Use this to compare numbers of effects: steam falls while the heating surface grows. With "
            "the prices of steam and surface it shows the range worth a closer design."
        ),
        "formulas_latex": [
            r"V = F \left( 1 - \frac{x_F}{x_P} \right), \quad L = F - V, \quad V_1 = \frac{V}{n}",
            r"e_s = n\, e_1, \quad S = \frac{V}{e_s}",
            r"\Delta t_1 = \frac{t_S - t_C - \Delta t_b}{n}",
            r"A_1 = \frac{V_1\, r(t_m)}{3.6\, U\, \Delta t_1}, \quad t_m = \frac{t_S + t_C}{2}, \quad A = n A_1",
            r"q_C = \frac{V_1\, r(t_C)}{3600}",
        ],
    },
    "mechanical/D-2107": {
        "group": "evaporators",
        "slug": "d-2107-vapor-bleeding",
        "featured_case": "D-2107-V1",
        "guidance": (
            "Use this when vapour of an evaporator can heat juice, feed or a building instead of live "
            "steam. The later the effect, the more it saves. Compare with an added effect in "
            "mechanical/D-2109."
        ),
        "formulas_latex": [
            r"S_0 = \frac{W}{n}",
            r"S_x = \frac{B_1 (n - i_1) + B_2 (n - i_2)}{n}",
            r"S = S_0 + S_x, \quad R_S = \frac{W}{S}, \quad R_0 = n",
            r"S_n = B_1 + B_2 - S_x = \frac{B_1 i_1 + B_2 i_2}{n}, \quad y_s = \frac{S_n}{B_1 + B_2}",
            r"V_c = S - B_1 - B_2",
        ],
    },
    "mechanical/D-2108": {
        "group": "evaporators",
        "slug": "d-2108-condensate-flash-chain",
        "featured_case": "D-2108-V1",
        "guidance": (
            "Use this to see what a chain of flash tanks behind the effects of an evaporator gives. The "
            "vapour of each tank joins the heating side of the next effect. One tank alone is in "
            "mechanical/D-2201."
        ),
        "formulas_latex": [
            r"V_i = \frac{m_{i-1} \cdot 4.186\, (t_{i-1} - t_i)}{r(t_i)}",
            r"m_i = m_{i-1} - V_i + m_a \ \text{(without} \ m_a \ \text{in the last stage)}, \quad m_e = m_N",
            r"V_t = V_1 + \ldots + V_N, \quad y_v = \frac{V_t}{m_0 + (N - 1)\, m_a}",
            r"V_d = \frac{4.186 \left[ m_0 (t_0 - t_N) + m_a \sum_{i=1}^{N-1} (t_i - t_N) \right]}{r(t_N)}",
        ],
    },
    "mechanical/D-2109": {
        "group": "evaporators",
        "slug": "d-2109-added-effect",
        "featured_case": "D-2109-V1",
        "guidance": (
            "Use this for a first look at a rebuild. The steam falls by one part in n + 1 while each "
            "effect gets a smaller temperature difference."
        ),
        "formulas_latex": [
            r"R_1 = \frac{W}{S_1}, \quad R_2 = R_1 \frac{n + 1}{n}",
            r"S_2 = \frac{W}{R_2}, \quad S_d = S_1 - S_2, \quad y_s = \frac{S_d}{S_1}, \quad S_y = \frac{S_d H_y}{1000}",
            r"A_1 = \frac{1000\, S_1 r(t_S)\, n}{3600\, U (t_S - t_c - n \Delta t_l)}",
            r"\Delta t_2 = \frac{t_S - t_c - (n + 1) \Delta t_l}{n + 1}",
            r"A_2 = \frac{1000\, S_2 r(t_S)}{3600\, U \Delta t_2}",
            r"R_A = \frac{(n + 1) A_2}{n A_1}",
        ],
    },
    "mechanical/D-2201": {
        "group": "evaporators",
        "slug": "d-2201-single-stage-flash",
        "featured_case": "D-2201-V1",
        "guidance": (
            "Use this for brine, liquor or condensate that enters a vessel at lower pressure, and for one "
            "stage of a flash evaporator. For the size of a flash tank for condensate see "
            "mechanical/S-2304."
        ),
        "formulas_latex": [
            r"t_v = t_{sat}(p), \quad t_1 = t_v + \Delta t_b + \Delta t_n, \quad \Delta t = t_F - t_1",
            r"f_v = \frac{c_F\, \Delta t}{1000 [h_v(t_1, p) - h_w(t_1)]}",
            r"V = F f_v, \quad L = F - V",
            r"k_c = \frac{1}{1 - f_v}, \quad x_L = k_c\, x_F",
            r"q_v = \frac{V\, r(t_v)}{3600}",
        ],
    },
    "mechanical/D-2202": {
        "group": "evaporators",
        "slug": "d-2202-multistage-flash",
        "featured_case": "D-2202-V1",
        "guidance": (
            "Use this for a first design of a flash desalination plant with brine circulation. Take the "
            "boiling point rise from mechanical/D-1202. A single flash is in mechanical/D-2201, and the "
            "blowdown alone in mechanical/D-2206."
        ),
        "formulas_latex": [
            r"\Delta t_s = \frac{t_0 - t_n}{n}, \quad y = \frac{c_p \Delta t_s}{1000\, r_m}, \quad r_m = r \left( \frac{t_0 + t_n}{2} \right)",
            r"R = \frac{D}{1 - (1 - y)^n}, \quad R_R = \frac{R}{D}",
            r"q = \frac{R \frac{c_p}{1000} (\Delta t_s + \Delta t_c + \Delta t_l)}{3600}, \quad e_D = \frac{3600\, q}{D}",
            r"S = \frac{3600\, q}{r(t_S)}, \quad R_G = \frac{D}{S}",
            r"F = \frac{D S_b}{S_b - S_f}, \quad B = F - D",
            r"S_r = S_b (1 - y)^n",
        ],
    },
    "mechanical/D-2206": {
        "group": "evaporators",
        "slug": "d-2206-brine-blowdown",
        "featured_case": "D-2206-V1",
        "guidance": (
            "Use this for any plant that takes fresh water out of salt water. Give the brine salinity, "
            "the factor or the recovery. Add the ions and the solubility product to see how far calcium "
            "sulfate is from forming scale."
        ),
        "formulas_latex": [
            r"N = \frac{S_b}{S_f} \quad \text{or} \quad N = \frac{1}{1 - y}",
            r"F = \frac{D N}{N - 1}, \quad B = F - D",
            r"y = 1 - \frac{1}{N}, \quad S_b = N S_f, \quad m_s = F S_f",
            r"R_K = \frac{c_{Ca}}{40.078} \cdot \frac{c_{SO4}}{96.06} \cdot \frac{N^2}{K_s}",
            r"N_{max} = \left[ \frac{K_s}{(c_{Ca} / 40.078) (c_{SO4} / 96.06)} \right]^{0.5}",
        ],
    },
    "mechanical/D-2301": {
        "group": "evaporators",
        "slug": "d-2301-mechanical-vapor-recompression",
        "featured_case": "D-2301-V1",
        "guidance": (
            "Use this to size the compressor or fan of an MVR evaporator. The surface follows from the "
            "difference between the condensing and the boiling temperature with mechanical/D-2001. For a "
            "steam ejector use mechanical/D-2303."
        ),
        "formulas_latex": [
            r"p_1 = p_s(t_1 - \Delta t_b) (1 - y_p), \quad p_2 = p_s(t_2), \quad R_p = \frac{p_2}{p_1}",
            r"s(t_i, p_2) = s(t_1, p_1)",
            r"w = \frac{h(t_i, p_2) - h(t_1, p_1)}{\eta_s}, \quad h(t_d, p_2) = h(t_1, p_1) + w",
            r"P_s = \frac{G w}{3600}, \quad P_e = \frac{P_s}{\eta_m}, \quad e = \frac{1000\, P_e}{G}",
            r"m_w = \frac{G [h(t_d, p_2) - h''(t_2)]}{h''(t_2) - h_w}",
            r"q = \frac{G [h(t_d, p_2) - h'(t_2)]}{3600}, \quad R_e = \frac{q}{P_e}, \quad S = \frac{3600\, q}{r(t_2)}",
        ],
    },
    "mechanical/D-2303": {
        "group": "evaporators",
        "slug": "d-2303-thermal-vapor-recompression",
        "featured_case": "D-2303-V1",
        "guidance": (
            "Use this when high pressure steam is at hand and part of the vapour can be raised to the "
            "pressure of the heater. The fit holds at the design point of the ejector. With electric "
            "power instead use mechanical/D-2301."
        ),
        "formulas_latex": [
            r"p_v = p_s(t_v), \quad p_d = p_s(t_d)",
            r"R_a = 0.296\, \frac{p_d^{1.19}}{p_v^{1.04}} \left( \frac{p_m}{p_v} \right)^{0.015} \frac{f_p}{f_t}",
            r"f_p = 3 \cdot 10^{-7} p_m^2 - 0.0009\, p_m + 1.6101",
            r"f_t = 2 \cdot 10^{-8} t_v^2 - 0.0006\, t_v + 1.0047",
            r"G_m = R_a G_v, \quad G_d = G_m + G_v, \quad R_v = \frac{1}{R_a}",
            r"\begin{gathered} R_c = \frac{p_d}{p_v}, \quad R_x = \frac{p_m}{p_v}, \quad y_s = \frac{G_v}{G_d} \\ q = \frac{G_d r(t_d)}{3600} \end{gathered}",
        ],
    },
    "mechanical/D-2307": {
        "group": "evaporators",
        "slug": "d-2307-barometric-condenser-water",
        "featured_case": "D-2307-V1",
        "guidance": (
            "Use this for the condenser behind the last effect or behind a vacuum crystallizer. The water "
            "flow then sizes the leg in mechanical/D-2308, and the air that leaks in sizes the pump in "
            "mechanical/D-2309."
        ),
        "formulas_latex": [
            r"t_s = t_{sat}(p), \quad t_o = t_s - \Delta t_a",
            r"m_c = \frac{V [r(t_s) + 4.186\, \Delta t_a]}{4.186\, (t_o - t_c)}",
            r"R_w = \frac{m_c}{V}, \quad m_l = m_c + V",
            r"q = \frac{V [r(t_s) + 4.186\, \Delta t_a]}{3600}",
        ],
    },
    "mechanical/D-2308": {
        "group": "evaporators",
        "slug": "d-2308-barometric-leg-height",
        "featured_case": "D-2308-V1",
        "guidance": (
            "Use this for the drain pipe of a vacuum condenser. Take the lowest pressure the pump can "
            "draw and the highest atmospheric pressure. The flow comes from mechanical/D-2307."
        ),
        "formulas_latex": [
            r"H_s = \frac{1000\, (p_a - p)}{9.80665\, \rho}",
            r"u_i = \frac{4 Q}{3600\, \pi\, (d_i / 1000)^2}",
            r"h_v = \frac{u_i^2}{2 \cdot 9.80665}",
            r"H = \frac{H_s + (1 + \zeta)\, h_v + h_m}{1 - \lambda\, h_v / (d_i / 1000)}",
            r"h_f = H - H_s - h_m",
            r"V_s = \frac{\pi}{4} \left( \frac{d_i}{1000} \right)^2 H_s",
        ],
    },
    "mechanical/D-2309": {
        "group": "evaporators",
        "slug": "d-2309-condenser-vent-load",
        "featured_case": "D-2309-V1",
        "guidance": (
            "Use this to size the vacuum pump behind a condenser. The colder the vent, the less vapour "
            "the pump draws. The choice of the pump itself is in mechanical/F-9508."
        ),
        "formulas_latex": [
            r"p_v = p_{sat}(t_v), \quad p_g = p - p_v, \quad y_v = \frac{p_v}{p}",
            r"n_g = \frac{m_g}{M_g}, \quad n_v = n_g\, \frac{p_v}{p_g}",
            r"m_v = 18.015\, n_v, \quad m_t = m_g + m_v",
            r"Q_v = \frac{(n_g + n_v) \cdot 8.314463\, (t_v + 273.15)}{p}",
            r"M_m = \frac{m_t}{n_g + n_v}",
        ],
    },
    "mechanical/D-2402": {
        "group": "evaporators",
        "slug": "d-2402-falling-film-distribution",
        "featured_case": "D-2402-V1",
        "guidance": (
            "Use this before choosing the number of passes or a recirculation pump. The least wetting "
            "rate and the film coefficient come from mechanical/V-9309, the surface from "
            "mechanical/D-2001."
        ),
        "formulas_latex": [
            r"n_1 = \frac{n_t}{n_p}",
            r"\Gamma_1 = \frac{F}{3600 \pi \frac{d_i}{1000} n_1}, \quad \Gamma_2 = \frac{F - V}{3600 \pi \frac{d_i}{1000} n_1}",
            r"R_{\Gamma} = \frac{\Gamma_2}{\Gamma_{min}}, \quad Re = \frac{4 \Gamma_2}{\mu / 1000}",
            r"n_{max} = \frac{F - V}{3600\, \Gamma_{min} \pi d_i / 1000}, \quad n_r = \left\lceil \frac{n_t}{n_{max}} \right\rceil",
            r"F_r = \max \left[ 3600\, \Gamma_{min} \pi \frac{d_i}{1000} n_1 - (F - V),\, 0 \right]",
        ],
    },
    "mechanical/D-2403": {
        "group": "evaporators",
        "slug": "d-2403-forced-circulation-evaporator",
        "featured_case": "D-2403-V1",
        "guidance": (
            "Use this for liquors that scale or crystallize, where boiling in the tubes must be avoided. "
            "Take the heat from mechanical/D-2001. A small rise per pass costs pump power but keeps the "
            "tubes clean."
        ),
        "formulas_latex": [
            r"m_c = \frac{3.6 \cdot 10^6\, q}{c_L\, \Delta t_p}, \quad Q_c = \frac{m_c}{\rho}",
            r"t_2 = t_1 + \Delta t_p, \quad f_v = \frac{c_L\, \Delta t_p}{1000\, r(t_1)}",
            r"n_t = \left\lceil \frac{Q_c}{3600\, u\, \frac{\pi}{4} (d_i / 1000)^2} \right\rceil",
            r"\Delta t_m = \frac{\Delta t_p}{\ln \frac{t_S - t_1}{t_S - t_2}}",
            r"A = \frac{1000\, q}{U\, \Delta t_m}, \quad L_t = \frac{A}{\pi\, (d_i / 1000)\, n_t}",
        ],
    },
    "mechanical/D-2404": {
        "group": "evaporators",
        "slug": "d-2404-forced-circulation-head",
        "featured_case": "D-2404-V1",
        "guidance": (
            "Use this after mechanical/D-2403 has given the flow, the velocity and the length of the "
            "tubes. If the height is too great for the building, circulate more so that the temperature "
            "rises less per pass."
        ),
        "formulas_latex": [
            r"a_w = \frac{p}{p_s(t_1)}",
            r"t_2 = t_1 + \Delta t_p, \quad p_2 = a_w\, p_s(t_2)",
            r"H_s = \frac{1000\, (p_2 - p)}{9.80665\, \rho}, \quad H = H_s + h_m",
            r"h_f = \lambda \frac{L_t}{d_i / 1000} \cdot \frac{u^2}{2 \cdot 9.80665}",
            r"h_p = h_f + \zeta \frac{u^2}{2 \cdot 9.80665}",
            r"P_p = \frac{9.80665\, \rho\, Q_c h_p}{3600 \cdot 1000\, \eta_p}",
        ],
    },
    "mechanical/D-2405": {
        "group": "evaporators",
        "slug": "d-2405-calandria-layout",
        "featured_case": "D-2405-V1",
        "guidance": (
            "Use this after mechanical/D-2001 has given the heating surface. The vapour space above the "
            "tubes is in mechanical/D-2408."
        ),
        "formulas_latex": [
            r"n_t = \left\lceil \frac{A (1 + y_A)}{\pi \frac{d_o}{1000} l} \right\rceil",
            r"p_t = R_p d_o",
            r"A_t = \frac{n_t \frac{\sqrt 3}{2} \left( \frac{p_t}{1000} \right)^2}{z_f}",
            r"A_d = y_d n_t \frac{\pi}{4} \left( \frac{d_o}{1000} \right)^2",
            r"D_d = 1000 \sqrt{\frac{4 A_d}{\pi}}, \quad D_s = 1000 \sqrt{\frac{4 (A_t + A_d)}{\pi}}",
            r"A_i = n_t \pi \frac{d_o}{1000} l",
        ],
    },
    "mechanical/D-2408": {
        "group": "evaporators",
        "slug": "d-2408-evaporator-vapor-space",
        "featured_case": "D-2408-V1",
        "guidance": (
            "Use this for the body of an evaporator or a flash chamber. The product lost with the "
            "remaining drops is in mechanical/D-2409, gas separators are in mechanical/S-1003 and "
            "mechanical/S-2201."
        ),
        "formulas_latex": [
            r"u_a = 0.0172\, R_d \sqrt{\frac{\rho_l - \rho_s}{\rho_s}}",
            r"Q_v = \frac{V}{3600 \rho_s}, \quad A = \frac{Q_v}{u_a}, \quad D = 1000 \sqrt{\frac{4 A}{\pi}}",
            r"h_v = \frac{R_h D_s}{1000}",
            r"u_c = \frac{Q_v}{\frac{\pi}{4} (D_c / 1000)^2}, \quad R_c = \frac{u_c}{0.0172 \sqrt{(\rho_l - \rho_s) / \rho_s}}",
        ],
    },
    "mechanical/D-2409": {
        "group": "evaporators",
        "slug": "d-2409-entrainment-product-loss",
        "featured_case": "D-2409-V1",
        "guidance": (
            "Use this to turn a condensate analysis into money lost, or to see what a better separator "
            "would bring. The size of the vapour space is in mechanical/S-1003."
        ),
        "formulas_latex": [
            r"x_c = \frac{x_L\, e}{1 + e}, \ \text{or} \ e = \frac{x_c}{x_L - x_c}",
            r"m_e = V e, \quad m_l = m_e\, x_L",
            r"M_y = \frac{m_l H_y}{1000}, \quad x_p = 10^6 x_c, \quad F_d = \frac{x_L}{x_c}",
            r"x_s = \frac{10^6 x_L\, e\, (1 - \eta_s)}{1 + e\, (1 - \eta_s)}",
            r"M_r = \eta_s M_y",
        ],
    },
    "mechanical/D-2410": {
        "group": "evaporators",
        "slug": "d-2410-submerged-combustion",
        "featured_case": "D-2410-V1",
        "guidance": (
            "Use this when burner gas or another hot gas bubbles through the liquid. The gas that a fuel "
            "gives, with its water, follows from mechanical/D-4107. Boiling liquids with a heating "
            "surface are in mechanical/D-2001."
        ),
        "formulas_latex": [
            r"W_2 = \frac{0.621945\, a_w p_s(t)}{p - a_w p_s(t)}",
            r"\begin{gathered} \frac{3600\, Q_f (1 - y_l)}{G} + h(t_0, W_1) + 4.186 (W_2 - W_1) t_f \\ = h(t, W_2) + \frac{L c_p (t - t_f)}{1000\, G} \end{gathered}",
            r"h(t, W) = 1.006 t + W (2501 + 1.86 t)",
            r"V = G (W_2 - W_1), \quad F = V + L",
            r"e_w = \frac{3600\, Q_f}{V}, \quad \eta = \frac{V r(t)}{3600\, Q_f}",
            r"y_v = \frac{W_2}{0.621945 + W_2}, \quad \Delta t = t_b(p / a_w) - t",
        ],
    },
    "mechanical/D-3001": {
        "group": "crystallization",
        "slug": "d-3001-crystal-yield",
        "featured_case": "D-3001-V1",
        "guidance": (
            "Use this for the greatest yield of a batch or a continuous crystallizer. Take the solubility "
            "per kg of water at the final temperature. For a hydrate give the salt without its water. The "
            "heat follows in mechanical/D-3301."
        ),
        "formulas_latex": [
            r"m_s = F x_F, \quad x_F = \frac{X_F}{1 + X_F}",
            r"R_h = 1 + \frac{18.015\, n_h}{M_s}",
            r"m_f = F - m_s - W",
            r"C = \frac{R_h (m_s - s\, m_f)}{1 - s (R_h - 1)}",
            r"L = m_s + m_f - C, \quad y = \frac{C}{R_h m_s}",
            r"m_w = m_f - C \left( 1 - \frac{1}{R_h} \right), \quad x_c = \frac{C}{C + L}",
            r"W_0 = F - m_s - \frac{m_s}{s}",
        ],
    },
    "mechanical/D-3003": {
        "group": "crystallization",
        "slug": "d-3003-vacuum-cooling-crystallizer",
        "featured_case": "D-3003-V1",
        "guidance": (
            "Use this for crystallizers that cool by boiling under vacuum, without a cooling surface that "
            "could scale. If the evaporation is known already use mechanical/D-3001."
        ),
        "formulas_latex": [
            r"m_s = F x_F, \quad x_F = \frac{X_F}{1 + X_F}, \quad R_h = 1 + \frac{18.015\, n_h}{M_s}",
            r"C = \frac{R_h [m_s - s (F - m_s - W)]}{1 - s (R_h - 1)}",
            r"\frac{F c_F (t_F - t_P)}{1000} + C h_c = W r(t_P)",
            r"L = F - W - C, \quad y = \frac{C}{R_h m_s}",
            r"x_c = \frac{C}{C + L}, \quad f_W = \frac{W}{F}",
        ],
    },
    "mechanical/D-3005": {
        "group": "crystallization",
        "slug": "d-3005-solubility-fit",
        "featured_case": "D-3005-V1",
        "guidance": (
            "Use this to get a solubility between two measured temperatures, and its slope for cooling "
            "crystallization (mechanical/D-3001). Use points close to the range, because the heat of "
            "solution changes with temperature."
        ),
        "formulas_latex": [
            r"B_s = \frac{\ln (s_2 / s_1)}{1 / T_1 - 1 / T_2}, \quad T = t + 273.15",
            r"A_s = \ln s_1 + \frac{B_s}{T_1}",
            r"\ln s = A_s - \frac{B_s}{T}",
            r"H_s = 0.008314463\, B_s",
            r"s_t = \frac{s B_s}{T^2}",
        ],
    },
    "mechanical/D-3006": {
        "group": "crystallization",
        "slug": "d-3006-solution-supersaturation",
        "featured_case": "D-3006-V1",
        "guidance": (
            "Use this to turn a measured concentration into the driving force that nucleation and growth "
            "depend on, and to see how far below its saturation temperature a solution stands."
        ),
        "formulas_latex": [
            r"\Delta c = c - c_s",
            r"S = \frac{c}{c_s}, \quad \sigma = S - 1, \quad l_S = \ln S",
            r"\Delta t_u = \frac{\Delta c}{k_s}",
            r"\Delta \mu = \frac{\nu R\, (t + 273.15) \ln S}{1000}",
        ],
    },
    "mechanical/D-3007": {
        "group": "crystallization",
        "slug": "d-3007-antisolvent-crystallization",
        "featured_case": "D-3007-V1",
        "guidance": (
            "Use this when a product is precipitated with ethanol, acetone or another liquid. Measure the "
            "solubility in the final mixture if you can. With a fitted exponent the calculation also "
            "gives the best amount of antisolvent."
        ),
        "formulas_latex": [
            r"w_a = \frac{R_a}{1 + R_a}",
            r"s_u = s_m, \ \text{or} \ s_u = s_0\, e^{-k w_a}",
            r"m_l = S s_u (1 + R_a), \quad C = S X_0 - m_l",
            r"y = 1 - \frac{m_l}{S X_0}, \quad S_r = \frac{S X_0}{m_l}",
            r"R_b = k - 1, \quad y_b = 1 - \frac{s_0\, k\, e^{1 - k}}{X_0}",
            r"A_s = R_a S, \quad R_c = \frac{A_s}{C}",
        ],
    },
    "mechanical/D-3008": {
        "group": "crystallization",
        "slug": "d-3008-recrystallization-purity-yield",
        "featured_case": "D-3008-V1",
        "guidance": (
            "Use this to plan a purification: more solvent takes more impurity away but costs product. "
            "Dry crystals carry the impurity of the liquor that stuck to them, so good filtering and a "
            "wash (mechanical/D-3308) often do more than another step."
        ),
        "formulas_latex": [
            r"S = R_s (m_A + m_I), \quad m_A \le s_1 S",
            r"C = m_A - s_2 S",
            r"f = \min \left( \frac{k_r C}{S}, 1 \right)",
            r"m_A' = C + f s_2 S, \quad m_I' = f m_I, \ \text{repeated} \ n \ \text{times}",
            r"x_p = \frac{m_A}{m_A + m_I}, \quad x_i = 10^6 (1 - x_p)",
            r"y = \frac{m_A}{m_0 (1 - z_0)}, \quad m_p = m_A + m_I",
            r"y_i = 1 - \frac{m_I}{m_0 z_0}, \quad S_t = \sum S, \quad R_p = \frac{S_t}{m_p}",
        ],
    },
    "mechanical/D-3009": {
        "group": "crystallization",
        "slug": "d-3009-melt-crystallization-yield",
        "featured_case": "D-3009-V1",
        "guidance": (
            "Use this for two components that form a simple eutectic. The greatest yield ends at the "
            "eutectic; stop earlier so that the slurry still flows. Liquor kept on the crystals sets the "
            "purity. For crystals from a solvent see mechanical/D-3001."
        ),
        "formulas_latex": [
            r"C = F \frac{x_F - x_L}{1 - x_L}, \quad x_L \ge x_E",
            r"y = \frac{C}{F x_F}, \quad y_E = \frac{x_F - x_E}{(1 - x_E)\, x_F}",
            r"m_p = C (1 + k_r), \quad L = F - m_p",
            r"x_p = \frac{1 + k_r x_L}{1 + k_r}, \quad y_p = \frac{m_p x_p}{F x_F}",
            r"y_c = \frac{C}{F}",
        ],
    },
    "mechanical/D-3010": {
        "group": "crystallization",
        "slug": "d-3010-mother-liquor-purge",
        "featured_case": "D-3010-V1",
        "guidance": (
            "Use this when the mother liquor goes back to the crystallizer and an impurity builds up. A "
            "higher limit in the liquor saves salt but leaves more impurity on the crystals."
        ),
        "formulas_latex": [
            r"m_i = m_F\, z_F",
            r"C = m_F - \frac{s\, m_i}{c_m}",
            r"P_w = \frac{m_i}{c_m} - k_r C, \quad c_L = c_m",
            r"P_w < 0: \ P_w = 0, \ C = \frac{m_F}{1 + k_r s}, \ c_L = \frac{m_i}{k_r C}",
            r"P = P_w (1 + s + c_L), \quad m_l = P_w s, \quad y = 1 - \frac{m_l}{m_F}",
            r"x_i = \frac{k_r c_L}{1 + k_r (s + c_L)}",
            r"E_i = \frac{c_L w_F}{z_F}",
        ],
    },
    "mechanical/D-3011": {
        "group": "crystallization",
        "slug": "d-3011-crystal-form-transition",
        "featured_case": "D-3011-V1",
        "guidance": (
            "Use this to see whether a hydrate or the dry salt, or which polymorph, is stable at the "
            "temperature of the crystallizer. Points between measured solubilities follow from "
            "mechanical/D-3005."
        ),
        "formulas_latex": [
            r"\ln s = A + \frac{B}{T}, \quad T = t + 273.15",
            r"B = \frac{\ln s_2 - \ln s_1}{1 / T_2 - 1 / T_1}, \quad A = \ln s_1 - \frac{B}{T_1}",
            r"t_x = \frac{B_b - B_a}{A_a - A_b} - 273.15, \quad s_x = \exp \left( A_a + \frac{B_a}{T_x} \right)",
            r"n_s = \begin{cases} 1 & s_a \le s_b \\ 2 & s_a > s_b \end{cases}",
            r"R_s = \frac{\max (s_a, s_b)}{\min (s_a, s_b)}",
        ],
    },
    "mechanical/D-3101": {
        "group": "crystallization",
        "slug": "d-3101-nucleation-rate",
        "featured_case": "D-3101-V1",
        "guidance": (
            "Use this to compare supersaturations or to turn a measured interfacial energy into a "
            "nucleation rate. The supersaturation itself is in mechanical/D-3006. For plants with "
            "crystals in the slurry use mechanical/D-3201 and mechanical/D-3202."
        ),
        "formulas_latex": [
            r"v_1 = \frac{V_m}{N_A}, \quad \Delta g = \frac{\nu k T \ln S}{v_1}",
            r"r_c = \frac{2 \gamma}{\Delta g}, \quad n_c = \frac{4 \pi r_c^3}{3 v_1}",
            r"\beta_c = f_c \frac{16 \pi \gamma^3}{3\, \Delta g^2\, k T}, \quad E_c = N_A k T \beta_c",
            r"J = A_J \exp (- \beta_c), \quad y_J = \log_{10} J",
            r"\ln S_m = \frac{1}{\nu} \left[ \frac{f_c\, 16 \pi \gamma^3 v_1^2}{3 (k T)^3 \ln (A_J / J_n)} \right]^{1/2}",
        ],
    },
    "mechanical/D-3104": {
        "group": "crystallization",
        "slug": "d-3104-crystal-growth-rate",
        "featured_case": "D-3104-V1",
        "guidance": (
            "Use this to see whether stirring or temperature speeds up the growth: stirring helps only "
            "when diffusion takes a large share of the supersaturation. The growth rate goes into "
            "mechanical/D-3201 or mechanical/D-3209."
        ),
        "formulas_latex": [
            r"\Delta c = c_b - c_s",
            r"\frac{R_G}{3600} = k_d (c_b - c_i) = k_1 (c_i - c_s)",
            r"\frac{R_G}{3600} = k_d (c_b - c_i) = k_2 (c_i - c_s)^2",
            r"G_L = \frac{2 \cdot 10^6 R_G}{\rho_c}",
            r"K_G = \frac{R_G}{3600\, \Delta c}",
            r"y_d = \frac{c_b - c_i}{\Delta c}",
            r"\eta_r = \frac{R_G}{3600\, k_1 \Delta c}, \ \text{or} \ \eta_r = \frac{R_G}{3600\, k_2 \Delta c^2}",
        ],
    },
    "mechanical/D-3107": {
        "group": "crystallization",
        "slug": "d-3107-small-crystal-solubility",
        "featured_case": "D-3107-V1",
        "guidance": (
            "Use this to judge whether fines dissolve while large crystals grow. The size where "
            "nucleation begins is in mechanical/D-3101. Above about one micrometre the effect can be left "
            "out."
        ),
        "formulas_latex": [
            r"\ln R_s = \frac{4 \gamma V_m}{\nu R T L}",
            r"L_c = \frac{4 \gamma V_m}{\nu R T \ln S}",
            r"\sigma_s = R_s - 1, \quad c_L = c_s R_s",
            r"L_1 = \frac{4 \gamma V_m}{\nu R T \ln 1.01}",
        ],
    },
    "mechanical/D-3201": {
        "group": "crystallization",
        "slug": "d-3201-msmpr-crystallizer",
        "featured_case": "D-3201-V1",
        "guidance": (
            "Use this to see how growth, nucleation and residence time set the crystal size, or to find "
            "both rates from a sieve test. A longer residence time makes larger crystals only as far as "
            "the growth rate does not fall with it."
        ),
        "formulas_latex": [
            r"n(L) = n_0\, e^{-L / (G \tau)}, \quad n_0 = \frac{B_0}{G}",
            r"L_D = 3\, G \tau, \quad L_m = 4\, G \tau",
            r"\begin{gathered} M_L = 1 - \left( 1 + x + \frac{x^2}{2} + \frac{x^3}{6} \right) e^{-x}, \quad x = \frac{L}{G \tau} \\ L_{50} = 3.672\, G \tau \end{gathered}",
            r"N_T = n_0\, G \tau, \quad A_T = 2\, k_a n_0 (G \tau)^3",
            r"M_T = 6\, \rho_c k_v n_0 (G \tau)^4, \quad \varphi_c = \frac{M_T}{\rho_c}",
            r"Q = \frac{P}{M_T}, \quad V = Q\, \tau",
        ],
    },
    "mechanical/D-3202": {
        "group": "crystallization",
        "slug": "d-3202-msmpr-sieve-fit",
        "featured_case": "D-3202-V1",
        "guidance": (
            "Use this on a slurry sample of a continuous crystallizer that has run steadily for several "
            "residence times. With the rates, mechanical/D-3201 predicts the sizes for another residence "
            "time."
        ),
        "formulas_latex": [
            r"n_i = \frac{M_T w_i}{\rho_c k_v L_i^3\, \Delta L_i}",
            r"\ln n = \ln n_0 - \frac{L}{G \tau}",
            r"B_0 = \frac{n_0 G}{3600}",
            r"L_D = 3 G \tau",
            r"M_f = 6 k_v \rho_c n_0 (G \tau)^4, \quad R_M = \frac{M_f}{M_T}",
        ],
    },
    "mechanical/D-3206": {
        "group": "crystallization",
        "slug": "d-3206-crystal-size-spread",
        "featured_case": "D-3206-V1",
        "guidance": (
            "Use this on a sieve or laser analysis to compare batches by one number. A well mixed "
            "crystallizer without classification gives about 50 % (mechanical/D-3201)."
        ),
        "formulas_latex": [
            r"C_v = \frac{L_{84} - L_{16}}{2 L_{50}}",
            r"\sigma_g = \left( \frac{L_{84}}{L_{16}} \right)^{0.5}",
            r"C_g = \left[ \exp (\ln^2 \sigma_g) - 1 \right]^{0.5}",
            r"R_s = \frac{L_{84} L_{16}}{L_{50}^2}",
            r"S_p = \frac{L_{90} - L_{10}}{L_{50}}",
        ],
    },
    "mechanical/D-3209": {
        "group": "crystallization",
        "slug": "d-3209-crystal-seeding",
        "featured_case": "D-3209-V1",
        "guidance": (
            "Use this for a batch that is cooled slowly on seed. Take the yield from mechanical/D-3001. "
            "If much finer crystals appear than calculated, nuclei have formed: use more seed."
        ),
        "formulas_latex": [
            r"m_1 = \frac{Y}{(L_2 / L_s)^3 - 1}",
            r"L_2 = L_s \left( 1 + \frac{Y}{m_1} \right)^{1/3}",
            r"C_s = \frac{m_1}{Y}, \quad m_p = m_1 + Y",
            r"N_s = \frac{m_1}{k_v\, \rho_c\, (L_s \cdot 10^{-6})^3}",
            r"\Delta L = L_2 - L_s, \quad t_g = \frac{\Delta L}{G}",
        ],
    },
    "mechanical/D-3301": {
        "group": "crystallization",
        "slug": "d-3301-crystallizer-heat-duty",
        "featured_case": "D-3301-V1",
        "guidance": (
            "Use this for the cooler of a cooling crystallizer, the heater of an evaporative one, or the "
            "vapour of a vacuum crystallizer. The crystals come from mechanical/D-3001 with the same "
            "evaporation."
        ),
        "formulas_latex": [
            r"q_F = \frac{F\, c_F (t_F - t_P)}{3.6 \cdot 10^6}",
            r"q_c = \frac{C\, h_c}{3600}, \quad q_v = \frac{W\, r(t_P)}{3600}",
            r"q = q_F + q_c + P - q_v",
            r"W_a = \frac{3600\, (q_F + q_c + P)}{r(t_P)}",
        ],
    },
    "mechanical/D-3302": {
        "group": "crystallization",
        "slug": "d-3302-batch-crystallizer-cooling-time",
        "featured_case": "D-3302-V1",
        "guidance": (
            "Use this for a stirred vessel with a jacket or coil. The heat of crystallization lengthens "
            "the time. For cooling without crystals and with other coolants see also mechanical/V-9602."
        ),
        "formulas_latex": [
            r"Q = \frac{m c_p (t_1 - t_2) / 1000 + C h_c}{1000}",
            r"K_e = \frac{10^6 Q}{t_1 - t_2}, \quad N = \ln \frac{t_1 - t_c}{t_2 - t_c}",
            r"k = U A_k, \ \text{or} \ k = w \left( 1 - e^{-U A_k / w} \right), \quad w = \frac{m_c c_c}{3600}",
            r"t_k = \frac{K_e N}{3600\, k}",
            r"x_h = \frac{C h_c}{1000\, Q}, \quad q_m = \frac{Q}{3.6\, t_k}",
            r"r_1 = \frac{N (t_1 - t_c)}{t_k}, \quad r_2 = \frac{N (t_2 - t_c)}{t_k}, \quad q_1 = \frac{K_e r_1}{3.6 \cdot 10^6}",
        ],
    },
    "mechanical/D-3304": {
        "group": "crystallization",
        "slug": "d-3304-crystallizer-circulation",
        "featured_case": "D-3304-V1",
        "guidance": (
            "Use this for crystallizers with an outside heater or cooler. Measure the metastable width "
            "with crystals present. If the temperature change per pass is greater than the cooling "
            "allowed, circulate more."
        ),
        "formulas_latex": [
            r"\Delta c_a = y_u\, \Delta c_m",
            r"Q_c = \frac{P_c}{\Delta c_a}, \quad R_q = \frac{1000}{\Delta c_a}",
            r"\Delta t_p = \frac{3.6 \cdot 10^6\, q}{Q_c\, \rho\, c_L}",
            r"\Delta t_a = \frac{\Delta c_a}{s_t}",
            r"t_u = \frac{60\, V}{Q_c}",
            r"d_i = 1000 \sqrt{\frac{4 Q_c}{3600\, \pi\, u}}",
        ],
    },
    "mechanical/D-3308": {
        "group": "crystallization",
        "slug": "d-3308-cake-wash",
        "featured_case": "D-3308-V1",
        "guidance": (
            "Use this for crystals or a cake that is mixed with wash liquid and filtered again. Several "
            "small washes do more than one large wash. For leaching in stages in counterflow use "
            "mechanical/D-6002."
        ),
        "formulas_latex": [
            r"f = \frac{k_r}{k_r + R_w}",
            r"x_n = x_w + (x_0 - x_w) f^n",
            r"n_w = \left\lceil \frac{\ln \frac{10^{-6} x_g / k_r - x_w}{x_0 - x_w}}{\ln f} \right\rceil",
            r"x_e = 10^6 k_r x_n, \quad x_a = 10^6 k_r x_0",
            r"y_r = 1 - \frac{x_n}{x_0}",
            r"W_t = n_w R_w m_s, \quad y_l = n_w R_w s",
            r"x_c = 10^6 k_r \left[ x_w + (x_0 - x_w)\, e^{-n_w R_w / k_r} \right]",
        ],
    },
    "mechanical/D-3309": {
        "group": "crystallization",
        "slug": "d-3309-scraped-surface-crystallizer",
        "featured_case": "D-3309-V1",
        "guidance": (
            "Use this for double pipe crystallizers for wax, fats and salts. Take the coefficient from a "
            "unit in service with the same product, because the slurry and the scrapers set it. The "
            "crystal rate comes from mechanical/D-3001."
        ),
        "formulas_latex": [
            r"q_c = \frac{P_c r_c}{3600}, \quad q = \frac{F \frac{c_L}{1000} (t_1 - t_2)}{3600} + q_c + P_s",
            r"\Delta t_m = \frac{(t_1 - t_4) - (t_2 - t_3)}{\ln \frac{t_1 - t_4}{t_2 - t_3}}",
            r"A = \frac{1000\, q}{U \Delta t_m}",
            r"L_t = \frac{1000\, A}{\pi d_i}, \quad n_u = \left\lceil \frac{L_t}{L_u} \right\rceil",
            r"t_h = 60 \cdot \frac{\pi}{4} \left( \frac{d_i}{1000} \right)^2 \frac{L_t \rho}{F}",
            r"G_K = \frac{3600\, q}{\frac{c_K}{1000} (t_4 - t_3)}",
        ],
    },
    "mechanical/D-4001": {
        "group": "drying",
        "slug": "d-4001-constant-rate-drying",
        "featured_case": "D-4001-V1",
        "guidance": (
            "Use this for the first part of drying, when the surface is still wet: tray dryers, sheets, "
            "films. The rate goes into mechanical/D-4004 for the time. A measured rate is better whenever "
            "there is one."
        ),
        "formulas_latex": [
            r"G = \frac{3600\, u\, (1 + W_a)}{v_a}",
            r"h_c = 0.0204\, G^{0.8} \ \text{or as given}",
            r"t_s = t_w(t_a, W_a), \quad r_s = r(t_s)",
            r"R_c = \frac{3.6\, h_c (t_a - t_s)}{r_s}, \quad q_A = \frac{h_c (t_a - t_s)}{1000}",
            r"m_w = R_c A",
        ],
    },
    "mechanical/D-4004": {
        "group": "drying",
        "slug": "d-4004-drying-time",
        "featured_case": "D-4004-V1",
        "guidance": (
            "Use this for batch drying in constant air when the critical and the equilibrium moisture are "
            "known from a test. All moistures are per dry solid: convert them with mechanical/D-1101. The "
            "last percent take the most time."
        ),
        "formulas_latex": [
            r"q_s = \frac{m_s}{A}",
            r"t_c = \frac{q_s (X_1 - X_c)}{R_c}, \quad \text{with } X_2 \text{ for } X_c \text{ if } X_2 > X_c",
            r"\begin{gathered} t_f = \frac{q_s (X_c - X_e)}{R_c} \ln \frac{X_c - X_e}{X_2 - X_e} \\ \text{with } X_1 - X_e \text{ in the numerator of the logarithm if } X_1 < X_c \end{gathered}",
            r"t = t_c + t_f",
            r"R_2 = R_c\, \frac{X_2 - X_e}{X_c - X_e} \le R_c",
            r"R_m = \frac{q_s (X_1 - X_2)}{t}, \quad m_v = m_s (X_1 - X_2)",
        ],
    },
    "mechanical/D-4005": {
        "group": "drying",
        "slug": "d-4005-drying-curve",
        "featured_case": "D-4005-V1",
        "guidance": (
            "Use this on the weighings of a drying test. With the constant rate and the critical "
            "moisture, mechanical/D-4004 gives the drying time for other moistures, and mechanical/D-4010 "
            "scales the test."
        ),
        "formulas_latex": [
            r"X_i = \frac{m_i}{m_s} - 1",
            r"N_j = \frac{m_i - m_{i+1}}{A (t_{i+1} - t_i)}, \quad X_j = \frac{X_i + X_{i+1}}{2}",
            r"N_c = \text{mean of } N_j \ge (1 - y_c) N_{max}",
            r"N = a_N + b_N X",
            r"X_c = \frac{N_c - a_N}{b_N}, \quad X_0 = - \frac{a_N}{b_N}",
            r"m_w = m_1 - m_n, \quad N_2 = N_{n-1}",
        ],
    },
    "mechanical/D-4006": {
        "group": "drying",
        "slug": "d-4006-diffusion-drying-time",
        "featured_case": "D-4006-V1",
        "guidance": (
            "Use this for dense materials that dry from the inside: wood, pasta, clay, grain. Half the "
            "thickness dries in a quarter of the time. With a wet surface at the start add the constant "
            "rate period of mechanical/D-4004."
        ),
        "formulas_latex": [
            r"\mathrm{MR} = \frac{X - X_e}{X_1 - X_e}, \quad \mathrm{Fo} = \frac{D\, t}{L^2}",
            r"\mathrm{MR} = \sum_{k=1}^{\infty} \frac{8}{(2k - 1)^2 \pi^2}\, e^{-(2k - 1)^2 \pi^2 \mathrm{Fo} / 4} \quad \text{(slab)}",
            r"\mathrm{MR} = \sum_{k=1}^{\infty} \frac{4}{\beta_k^2}\, e^{-\beta_k^2 \mathrm{Fo}}, \quad J_0(\beta_k) = 0 \quad \text{(cylinder)}",
            r"\mathrm{MR} = \sum_{k=1}^{\infty} \frac{6}{k^2 \pi^2}\, e^{-k^2 \pi^2 \mathrm{Fo}} \quad \text{(sphere)}",
        ],
    },
    "mechanical/D-4007": {
        "group": "drying",
        "slug": "d-4007-thin-layer-drying-models",
        "featured_case": "D-4007-V1",
        "guidance": (
            "Use this with constants from a paper or from mechanical/D-4008. Check the time unit of the "
            "constants. For a deep bin use mechanical/D-4306, for a time from the diffusivity "
            "mechanical/D-4006."
        ),
        "formulas_latex": [
            r"M_R = \frac{X - X_e}{X_0 - X_e}",
            r"M_R = \exp (-k t) \quad \text{(Newton)}, \quad M_R = \exp (-k t^n) \quad \text{(Page)}",
            r"\begin{gathered} M_R = a \exp (-k t) \quad \text{(Henderson and Pabis)} \\ M_R = a \exp (-k t) + c \quad \text{(logarithmic)} \end{gathered}",
            r"\begin{gathered} M_R = a \exp (-k t) + b \exp (-k_2 t) \quad \text{(two term)} \\ M_R = \exp (-k t^n) + b t \quad \text{(modified Midilli)} \end{gathered}",
            r"X = X_e + M_R (X_0 - X_e)",
            r"M_R(t_2) = \frac{X_2 - X_e}{X_0 - X_e}",
        ],
    },
    "mechanical/D-4008": {
        "group": "drying",
        "slug": "d-4008-thin-layer-fit",
        "featured_case": "D-4008-V1",
        "guidance": (
            "Use this on moistures measured in a thin layer test. The constants go into "
            "mechanical/D-4007, and the k of Henderson and Pabis into mechanical/D-4009 for the "
            "diffusivity."
        ),
        "formulas_latex": [
            r"M_i = \frac{X_i - X_e}{X_0 - X_e}",
            r"k_N = - \frac{\sum t_i \ln M_i}{\sum t_i^2}",
            r"\ln (- \ln M) = \ln k_P + n_P \ln t",
            r"\ln M = \ln a_H - k_H t",
            r"E = \left[ \frac{1}{N} \sum (M_i - M(t_i))^2 \right]^{1/2}",
            r"R_2 = 1 - \frac{E^2 N}{\sum (M_i - M_m)^2}",
            r"t_h = \left( \frac{\ln 2}{k_P} \right)^{1 / n_P}",
        ],
    },
    "mechanical/D-4009": {
        "group": "drying",
        "slug": "d-4009-moisture-diffusivity",
        "featured_case": "D-4009-V1",
        "guidance": (
            "Use this to turn drying constants of a test into a diffusivity. With it, mechanical/D-4006 "
            "gives the drying time of other thicknesses. The drying constant comes from "
            "mechanical/D-4008."
        ),
        "formulas_latex": [
            r"D = \frac{k (L / 1000)^2}{3600\, \beta^2}, \quad \beta = \frac{\pi}{2},\; 2.404826,\; \pi",
            r"E_r = \frac{R \ln (k_2 / k_1)}{1000 (1 / T_1 - 1 / T_2)}",
            r"D_3 = D_1 \exp \left[ \frac{1000 E_r}{R} \left( \frac{1}{T_1} - \frac{1}{T_3} \right) \right]",
            r"k_3 = k_1 \frac{D_3}{D_1}",
        ],
    },
    "mechanical/D-4010": {
        "group": "drying",
        "slug": "d-4010-drying-scale-up",
        "featured_case": "D-4010-V1",
        "guidance": (
            "Use this when a drying test is at hand. Choose diffusion if the test slowed down early and "
            "did not react to more air. A second test with another layer shows which rule holds. Models "
            "of both periods are in mechanical/D-4004 and mechanical/D-4006."
        ),
        "formulas_latex": [
            r"R_t = \frac{L_2}{L_1} f_o, \quad f_o = \left( \frac{u_1}{u_2} \right)^{m_u} \frac{\Delta t_1}{\Delta t_2} \ \text{(surface)}",
            r"R_t = \left( \frac{L_2}{L_1} \right)^2 f_o, \quad f_o = R_D \ \text{(diffusion)}",
            r"t_2 = R_t t_1",
            r"R_o = \frac{L_2 / L_1}{R_t}",
            r"L_e = \frac{L_1}{f_o} \ \text{(surface)}, \quad L_e = \frac{L_1}{f_o^{0.5}} \ \text{(diffusion)}",
        ],
    },
    "mechanical/D-4011": {
        "group": "drying",
        "slug": "d-4011-air-film-coefficient",
        "featured_case": "D-4011-V1",
        "guidance": (
            "Use this for trays, belts and sheets when no test is at hand. The coefficient goes into "
            "mechanical/D-4001 for the drying rate with radiation, or into mechanical/D-4004 for the "
            "time."
        ),
        "formulas_latex": [
            r"G_a = 3600 \rho_a v_a, \quad \rho_a = \frac{1 + W_a}{v(t_a, W_a)}",
            r"\alpha = 0.0204\, G_a^{0.8} \quad \text{(along the surface)}",
            r"\alpha = 1.17\, G_a^{0.37} \quad \text{(at right angles)}",
            r"j_q = \alpha (t_a - t_w)",
            r"N_c = \frac{3.6\, j_q}{r(t_w)}",
        ],
    },
    "mechanical/D-4012": {
        "group": "drying",
        "slug": "d-4012-through-bed-drying",
        "featured_case": "D-4012-V1",
        "guidance": (
            "Use this for belts and trays with holes, where the air passes the layer. For air along the "
            "surface use mechanical/D-4004. Take the coefficient from a test, because layers differ much."
        ),
        "formulas_latex": [
            r"a = \frac{6 (1 - \varepsilon)}{d_p / 1000}, \quad m_A = \frac{\rho_b z}{1000}",
            r"N_t = \frac{\alpha\, a\, z / 1000}{1000\, G_A (1.006 + 1.86\, W_1)}, \quad y_a = 1 - \exp (-N_t)",
            r"t_2 = t_1 - (t_1 - t_w) y_a",
            r"R_c = \frac{3600\, G_A (1.006 + 1.86\, W_1) (t_1 - t_w) y_a}{r(t_w)}",
            r"t_c = \frac{m_A (X_1 - X_c)}{R_c}",
            r"t_f = \frac{m_A (X_c - X_e)}{R_c} \ln \frac{X_c - X_e}{X_2 - X_e}",
            r"t_d = t_c + t_f, \quad m_w = m_A (X_1 - X_2)",
        ],
    },
    "mechanical/D-4101": {
        "group": "drying",
        "slug": "d-4101-dryer-mass-heat-balance",
        "featured_case": "D-4101-V1",
        "guidance": (
            "Use this for the air, the fan and the heater of any dryer that works with hot air. Hotter "
            "inlet air and a colder outlet save heat, until the outlet air comes close to its dew point. "
            "A dryer that runs is judged with mechanical/D-4102."
        ),
        "formulas_latex": [
            r"\begin{gathered} m_s = F (1 - x_1), \quad X_i = \frac{x_i}{1 - x_i} \\ m_v = m_s (X_1 - X_2), \quad P = F - m_v \end{gathered}",
            r"q_v = \frac{m_v (2501 + 1.86\, t_2 - 4.186\, t_F)}{3600}",
            r"q_s = \frac{m_s (c_s / 1000 + 4.186\, X_2)(t_P - t_F)}{3600}",
            r"G_a = \frac{3600\, (q_v + q_s + q_l)}{(1.006 + 1.86\, W_1)(t_1 - t_2)}",
            r"W_2 = W_1 + \frac{m_v}{G_a}",
            r"Q_1 = G_a v_1, \quad Q_2 = G_a v_2",
            r"\begin{gathered} q_h = \frac{G_a (1.006 + 1.86\, W_1)(t_1 - t_0)}{3600} \\ e_h = \frac{3600\, q_h}{m_v}, \quad \eta = \frac{q_v}{q_h} \end{gathered}",
        ],
    },
    "mechanical/D-4102": {
        "group": "drying",
        "slug": "d-4102-dryer-efficiency",
        "featured_case": "D-4102-V1",
        "guidance": (
            "Use this to judge a dryer from its meters: steam or fuel, water removed and air "
            "temperatures. Compare the heat per kg of water with the latent heat, about 2300 to 2500 "
            "kJ/kg, to see what is lost."
        ),
        "formulas_latex": [
            r"E_v = m_v\, r(t_v)",
            r"\eta_v = \frac{E_v}{E}, \quad \eta_t = \frac{E_v + E_p}{E}",
            r"e_h = \frac{E}{m_v}",
            r"\eta_a = \frac{t_1 - t_2}{t_1 - t_0}",
        ],
    },
    "mechanical/D-4103": {
        "group": "drying",
        "slug": "d-4103-exhaust-air-recirculation",
        "featured_case": "D-4103-V1",
        "guidance": (
            "Use this to see how much heat a return of exhaust air saves and how humid the air becomes. "
            "Go up step by step and watch the relative humidity and the dew point of the exhaust."
        ),
        "formulas_latex": [
            r"W_1 = (1 - r) W_0 + r W_2",
            r"h(t_1, W_1) + (W_2 - W_1) \cdot 4.186\, t_m = h(t_2, W_2)",
            r"h(t, W) = 1.006\, t + W (2501 + 1.86\, t)",
            r"G_0 = \frac{m_v}{W_2 - W_0}, \quad G_1 = \frac{G_0}{1 - r}",
            r"e_w = \frac{h(t_2, W_2) - h(t_0, W_0)}{W_2 - W_0} - 4.186\, t_m, \quad q = \frac{m_v e_w}{3600}",
            r"y_s = 1 - \frac{e_w}{e_w(r = 0)}",
            r"\varphi_2 = \frac{p\, W_2}{(0.621945 + W_2)\, p_s(t_2)}, \quad p_s(t_d) = \frac{p\, W_2}{0.621945 + W_2}",
            r"Q_1 = G_1\, v(t_1, W_1)",
        ],
    },
    "mechanical/D-4104": {
        "group": "drying",
        "slug": "d-4104-reheat-stages",
        "featured_case": "D-4104-V1",
        "guidance": (
            "Use this for heat-sensitive products that limit the air temperature: reheating lets the same "
            "air carry more water. The saving comes from the smaller exhaust flow. Returning exhaust air "
            "is the other way, see mechanical/D-4103."
        ),
        "formulas_latex": [
            r"\begin{gathered} W_i = \frac{1.006\, (t_1 - t_2) + W_{i-1} (2501 + 1.86\, t_1 - 4.186\, t_m)}{2501 + 1.86\, t_2 - 4.186\, t_m} \\ i = 1 \ldots n \end{gathered}",
            r"h(t, W) = 1.006\, t + W (2501 + 1.86\, t)",
            r"G_0 = \frac{m_v}{W_n - W_0}, \quad G_s = \frac{m_v}{W_1 - W_0}",
            r"e_w = \frac{h(t_2, W_n) - h(t_0, W_0)}{W_n - W_0} - 4.186\, t_m, \quad q = \frac{m_v e_w}{3600}",
            r"y_s = 1 - \frac{e_w}{e_w(n = 1)}",
            r"\varphi_2 = \frac{p\, W_n}{(0.621945 + W_n)\, p_s(t_2)}",
            r"q_1 = \frac{G_0 [h(t_1, W_0) - h(t_0, W_0)]}{3600}",
            r"\begin{gathered} t_e = \frac{1.006\, t_2 + W_n a_2 - W_0 a_0}{1.006 + 1.86\, W_0} \\ a_2 = 2501 + 1.86\, t_2 - 4.186\, t_m, \quad a_0 = 2501 - 4.186\, t_m \end{gathered}",
        ],
    },
    "mechanical/D-4105": {
        "group": "drying",
        "slug": "d-4105-exhaust-heat-recovery",
        "featured_case": "D-4105-V1",
        "guidance": (
            "Use this to judge an air to air exchanger on a dryer. The maker gives its effectiveness. If "
            "water condenses, check the drain and corrosion. Returning part of the exhaust is in "
            "mechanical/D-4103."
        ),
        "formulas_latex": [
            r"c_i = 1.006 + 1.86\, W_i",
            r"t_p = t_0 + \frac{\varepsilon \min(G_0 c_0, G_2 c_2) (t_2 - t_0)}{G_0 c_0}",
            r"q_r = \frac{G_0 c_0 (t_p - t_0)}{3600}",
            r"\begin{gathered} h(t_3, W_3) + (W_2 - W_3) \cdot 4.186\, t_3 = h(t_2, W_2) - \frac{3600\, q_r}{G_2} \\ W_3 = \min[W_2, W_s(t_3)] \end{gathered}",
            r"m_w = G_2 (W_2 - W_3)",
            r"q_h = \frac{G_0 c_0 (t_1 - t_p)}{3600}, \quad y_s = \frac{t_p - t_0}{t_1 - t_0}",
            r"E_y = \frac{q_r H_y}{1000\, \eta_b}",
        ],
    },
    "mechanical/D-4106": {
        "group": "drying",
        "slug": "d-4106-heat-pump-dryer",
        "featured_case": "D-4106-V1",
        "guidance": (
            "Use this to compare a heat pump dryer with a hot air dryer (mechanical/D-4101). Humid "
            "exhaust air and a coil just below its dew point give the best figure. The surplus heat must "
            "leave through a second condenser or by venting."
        ),
        "formulas_latex": [
            r"\Delta W = y_b [W_2 - W_s(t_c)], \quad G = \frac{m_v}{\Delta W}, \quad W_1 = W_2 - \Delta W",
            r"q_e = \frac{G \{ y_b [h(t_2, W_2) - h(t_c, W_s)] - 4.186\, t_c\, \Delta W \}}{3600}",
            r"\varepsilon_u = \varepsilon_c, \ \text{or} \ \varepsilon_u = \frac{\eta_c (t_v + 273.15)}{t_k - t_v}",
            r"P_k = \frac{q_e}{\varepsilon_u}",
            r"S_E = \frac{m_v}{P_k + P_f}, \quad e_w = \frac{1}{S_E}",
            r"h(t_1, W_1) = h(t_2, W_2) - 4.186\, t_m\, \Delta W",
            r"q_s = P_k + P_f + \frac{m_v \cdot 4.186\, (t_m - t_c)}{3600}",
            r"h(t, W) = 1.006\, t + W (2501 + 1.86\, t)",
            r"y_l = \frac{m_v (2501 + 1.86\, t_c - 4.186\, t_c)}{3600\, q_e}",
        ],
    },
    "mechanical/D-4107": {
        "group": "drying",
        "slug": "d-4107-direct-fired-air",
        "featured_case": "D-4107-V1",
        "guidance": (
            "Use this to compare a flame in the air stream with an indirect heater. Take the heating "
            "value, the water and the air of the fuel from its analysis. The air that the dryer needs is "
            "in mechanical/D-4101."
        ),
        "formulas_latex": [
            r"B_f = \frac{G_0 (1.006 + 1.86\, W_0) (t_1 - t_0)}{H_u \eta_b - [1.86\, w_f + 1.006 (1 - w_f)] (t_1 - 25)}",
            r"G_1 = G_0 + B_f (1 - w_f), \quad W_1 = \frac{G_0 W_0 + B_f w_f}{G_1}, \quad \Delta W = W_1 - W_0",
            r"q_f = \frac{B_f H_u}{3600}",
            r"\lambda_a = \frac{G_0}{B_f l_{min}}",
            r"p_v = \frac{p W_1}{0.621945 + W_1}, \quad \varphi_1 = \frac{p_v}{p_s(t_1)}",
            r"Q_1 = G_1 v(t_1, W_1)",
        ],
    },
    "mechanical/D-4108": {
        "group": "drying",
        "slug": "d-4108-superheated-steam-drying",
        "featured_case": "D-4108-V1",
        "guidance": (
            "Use this to compare drying in superheated steam with hot air. The surplus steam carries "
            "nearly all of the heat, so the saving depends on a use for it. For hot air use "
            "mechanical/D-4101."
        ),
        "formulas_latex": [
            r"q = \frac{\left[ m_v (h(t_2, p) - 4.186\, t_F) + G_s \frac{c_s}{1000} (t_s - t_F) \right] (1 + y_q)}{3600}, \quad t_s = t_s(p)",
            r"G_1 = \frac{3600\, q}{h(t_1, p) - h(t_2, p)}, \quad R_G = \frac{G_1}{m_v}",
            r"G_x = m_v, \quad q_r = \frac{m_v r(t_s)}{3600}",
            r"e_w = \frac{3600\, q}{m_v}, \quad e_n = \frac{3600 (q - q_r)}{m_v}",
            r"Q_1 = G_1 v(t_1, p), \quad Q_2 = (G_1 + m_v) v(t_2, p)",
        ],
    },
    "mechanical/D-4109": {
        "group": "drying",
        "slug": "d-4109-dryer-fan",
        "featured_case": "D-4109-V1",
        "guidance": (
            "Use this once for the blower and once for the exhaust fan, each with the state of the air at "
            "its place. The dry air flow comes from mechanical/D-4101. Fans of air coolers are in "
            "mechanical/V-9406."
        ),
        "formulas_latex": [
            r"Q_1 = G_1 v, \quad v = \frac{0.287042 (t + 273.15)(1 + 1.607858 W)}{p}",
            r"P_0 = \frac{Q_1}{3600} \frac{\Delta p}{1000}",
            r"P_f = \frac{P_0}{\eta_f}, \quad P_e = \frac{P_f}{\eta_d}",
            r"\Delta t_f = \frac{3600\, P_f}{G_1 (1.006 + 1.86 W)}",
            r"\rho_a = \frac{1 + W}{v}",
        ],
    },
    "mechanical/D-4110": {
        "group": "drying",
        "slug": "d-4110-dryer-leak-air",
        "featured_case": "D-4110-V1",
        "guidance": (
            "Use this on readings of a dryer that runs under suction. Measure the hot air flow at the "
            "heater and the state of the exhaust. The efficiency that follows is in mechanical/D-4102."
        ),
        "formulas_latex": [
            r"G_2 = \frac{m_v}{W_2 - W_0}, \quad G_l = G_2 - G_1, \quad y_l = \frac{G_l}{G_2}",
            r"h(t, W) = 1.006\, t + W (2501 + 1.86\, t)",
            r"q_1 = \frac{G_1 [h(t_1, W_0) - h(t_0, W_0)]}{3600}",
            r"\begin{gathered} q_l = q_1 - \frac{G_2 [h(t_2, W_2) - h(t_0, W_0)] - 4.186\, m_v t_m}{3600} - q_p \\ y_q = \frac{q_l}{q_1} \end{gathered}",
            r"q_a = \frac{G_l [h(t_2, W_0) - h(t_0, W_0)]}{3600}",
            r"e_w = \frac{3600\, q_1}{m_v}",
        ],
    },
    "mechanical/D-4201": {
        "group": "drying",
        "slug": "d-4201-rotary-dryer-diameter",
        "featured_case": "D-4201-V1",
        "guidance": (
            "Start here for a direct rotary dryer: take the gas flow from mechanical/D-4101, then go on "
            "to the coefficient in mechanical/D-4202 and the length in mechanical/D-4203."
        ),
        "formulas_latex": [
            r"Q_G = G v, \quad v = \frac{0.287042 (t_G + 273.15)(1 + 1.607858 W)}{p}",
            r"A = \frac{Q_G}{3600\, z_u u_m} \quad \text{or} \quad A = \frac{G (1 + W)}{z_u G_m}",
            r"D = \sqrt{\frac{4 A}{\pi z_f}}",
            r"\begin{gathered} A_c = \frac{\pi}{4} D_1^2, \quad D_1 = D_c \text{ or } D \\ u_G = \frac{Q_G}{3600\, A_c z_f}, \quad G_c = \frac{G (1 + W)}{A_c} \end{gathered}",
        ],
    },
    "mechanical/D-4202": {
        "group": "drying",
        "slug": "d-4202-rotary-dryer-coefficient",
        "featured_case": "D-4202-V1",
        "guidance": (
            "Use this with the mass velocity from mechanical/D-4201. The length of a transfer unit goes "
            "into mechanical/D-4203. Compare both relations: their distance shows how unsure the length "
            "is."
        ),
        "formulas_latex": [
            r"U_a = 18.6295 \cdot 0.5\, \frac{g^{0.67}}{\delta}",
            r"U_a = 18.6295 \cdot 15\, \frac{g^{0.16}}{\delta}",
            r"g = \frac{G_c}{4.88243}, \quad \delta = \frac{D}{0.3048}",
            r"c_H = 1.005 + 1.88 W_m, \quad L_T = \frac{G_c}{3600} \frac{1000\, c_H}{U_a}",
            r"L = \frac{1000\, Q}{U_a \frac{\pi}{4} D^2 \Delta t_m}, \quad R_L = \frac{L}{D}, \quad n_T = \frac{L}{L_T}",
        ],
    },
    "mechanical/D-4203": {
        "group": "drying",
        "slug": "d-4203-rotary-dryer-length",
        "featured_case": "D-4203-V1",
        "guidance": (
            "Use this for a counter flow shell and unbound water. The gas flow must close the heat "
            "balance; mechanical/D-4101 gives it. Take the drying temperature near the wet bulb "
            "temperature from mechanical/D-1001."
        ),
        "formulas_latex": [
            r"m_v = L_s (X_1 - X_2), \quad W_1 = W_2 + \frac{m_v}{G}",
            r"\begin{gathered} h_S(X, t) = \left( \frac{c_s}{1000} + 4.186 X \right) t \\ h_G(t, W) = 1.006 t + W (2501 + 1.86 t) \end{gathered}",
            r"\begin{gathered} h_G(t_B, W_2) = h_G(t_{G2}, W_2) \\ - \frac{L_s}{G} \left[ h_S(X_2, t_{S2}) - h_S(X_2, t_w) \right] \end{gathered}",
            r"\begin{gathered} h_G(t_A, W_1) = h_G(t_B, W_2) \\ - \frac{L_s}{G} \left[ h_S(X_2, t_w) - h_S(X_1, t_w) \right] \end{gathered}",
            r"\begin{gathered} h_G(t_{G1}, W_1) = h_G(t_A, W_1) \\ - \frac{L_s}{G} \left[ h_S(X_1, t_w) - h_S(X_1, t_{S1}) \right] \end{gathered}",
            r"n_3 = \frac{t_{G2} - t_B}{\Delta t_3}, \quad n_2 = \frac{t_B - t_A}{\Delta t_2}, \quad n_1 = \frac{t_A - t_{G1}}{\Delta t_1}",
            r"n_T = n_1 + n_2 + n_3, \quad L = L_T n_T, \quad R_L = \frac{L}{D}",
        ],
    },
    "mechanical/D-4204": {
        "group": "drying",
        "slug": "d-4204-rotary-dryer-residence-time",
        "featured_case": "D-4204-V1",
        "guidance": (
            "Use this to choose slope and speed so that the material stays as long as the drying test "
            "needs. The filling that follows is in mechanical/D-4205."
        ),
        "formulas_latex": [
            r"\theta_0 = \frac{0.23 L}{S N^{0.9} D}",
            r"\Delta \theta = \pm 1.97 \frac{5}{\sqrt{d_p}} \frac{L G_c}{F_1}",
            r"\theta = \theta_0 + \Delta \theta, \quad u_s = \frac{L}{\theta}",
            r"F_1 = F \quad \text{or} \quad F_1 = \frac{L_s}{\frac{\pi}{4} D^2}",
        ],
    },
    "mechanical/D-4205": {
        "group": "drying",
        "slug": "d-4205-rotary-dryer-holdup",
        "featured_case": "D-4205-V1",
        "guidance": (
            "Use this after mechanical/D-4204. The live load goes into the power in mechanical/D-4207. "
            "With a wanted filling it gives the residence time to aim for."
        ),
        "formulas_latex": [
            r"V_D = \frac{\pi}{4} D^2 L",
            r"V_h = \frac{L_s \theta_1}{60 \rho_b}, \quad y_f = \frac{V_h}{V_D}",
            r"m_s = V_h \rho_b, \quad m_l = m_s (1 + X_m)",
        ],
    },
    "mechanical/D-4206": {
        "group": "drying",
        "slug": "d-4206-rotary-dryer-flights",
        "featured_case": "D-4206-V1",
        "guidance": (
            "Use this for the first layout of the shell. The speed goes into mechanical/D-4204 and mechanical/D-4207."
        ),
        "formulas_latex": [
            r"n_f = \mathrm{round} \left( \frac{k_f D}{0.3048} \right)",
            r"h_f = \frac{1000 D}{k_h}, \quad s_f = \frac{1000 \pi D}{n_f}",
            r"N = \frac{u_r}{\pi D}",
        ],
    },
    "mechanical/D-4207": {
        "group": "drying",
        "slug": "d-4207-rotary-dryer-power",
        "featured_case": "D-4207-V1",
        "guidance": (
            "Use this with the live load from mechanical/D-4205 and the speed from mechanical/D-4206. The "
            "power of the fans is in mechanical/D-4109."
        ),
        "formulas_latex": [
            r"P_l = 0.7457\, \frac{N \cdot 4.75\, \delta w_l}{100\,000}",
            r"P_r = 0.7457\, \frac{N (0.1925\, \delta_r + 0.33) w_g}{100\,000}",
            r"\begin{gathered} \delta = \frac{D}{0.3048}, \quad \delta_r = \frac{D_g}{0.3048} \\ w_l = \frac{m_l}{0.45359}, \quad w_g = \frac{m_g}{0.45359} \end{gathered}",
            r"m_g = m_l + m_t, \quad D_g = D_r \text{ or } D + 0.6096",
            r"P = P_l + P_r, \quad P_e = \frac{P}{\eta_d}, \quad T = \frac{60 P}{2 \pi N}",
        ],
    },
    "mechanical/D-4210": {
        "group": "drying",
        "slug": "d-4210-steam-tube-dryer",
        "featured_case": "D-4210-V1",
        "guidance": (
            "Use this for dryers where the heat comes through tubes with steam inside. Take the "
            "coefficient from a test with the same product. For drying with hot air use "
            "mechanical/D-4101."
        ),
        "formulas_latex": [
            r"m_v = \frac{F_1 (x_1 - x_2)}{1 - x_2}",
            r"q_h = \frac{F_1 \left[ (1 - x_1) \frac{c_s}{1000} + 4.186\, x_1 \right] (t_v - t_F)}{3600}",
            r"q = \left[ q_h + \frac{m_v r(t_v)}{3600} \right] (1 + y_q)",
            r"A = \frac{1000 \left[ q_h + m_v r(t_v) / 3600 \right]}{U (t_S - t_v)}",
            r"n_t = \left\lceil \frac{1000\, A}{\pi d_a L_t} \right\rceil, \quad A_g = \frac{n_t \pi d_a L_t}{1000}",
            r"S = \frac{3600\, q}{r(t_S)}, \quad R_S = \frac{S}{m_v}, \quad R_A = \frac{m_v}{A}",
        ],
    },
    "mechanical/D-4301": {
        "group": "drying",
        "slug": "d-4301-tray-dryer-batch",
        "featured_case": "D-4301-V1",
        "guidance": (
            "Use this for ovens and tray cabinets. The drying time comes from a test or from "
            "mechanical/D-4004, with the dry solid per area that this calculation returns."
        ),
        "formulas_latex": [
            r"m_t = l w \cdot 10^{-6}\, \frac{z}{1000}\, \rho_b",
            r"y = \frac{1 - x_1}{1 - x_2}",
            r"n_t = \left\lceil \frac{P (t_d + t_h)}{m_t\, y} \right\rceil",
            r"m_1 = n_t m_t, \quad m_2 = y m_1, \quad m_v = m_1 - m_2",
            r"P_m = \frac{m_2}{t_d + t_h}, \quad R_v = \frac{m_v}{t_d}",
            r"A = n_t l w \cdot 10^{-6}, \quad q_s = \frac{m_t (1 - x_1)}{l w \cdot 10^{-6}}, \quad y_t = \frac{t_d}{t_d + t_h}",
        ],
    },
    "mechanical/D-4302": {
        "group": "drying",
        "slug": "d-4302-tunnel-dryer",
        "featured_case": "D-4302-V1",
        "guidance": (
            "Use this for bricks, fruit or timber on trucks that pass a tunnel against or with the air. "
            "For one batch in air of constant state use mechanical/D-4004, and for trays "
            "mechanical/D-4301."
        ),
        "formulas_latex": [
            r"R(X) = \frac{3.6\, \alpha [t(X) - t_w]}{r(t_w)} \min \left( 1, \frac{X}{X_c} \right)",
            r"t(X) = t_1 - \frac{G_s r(t_w)}{G (1.006 + 1.86\, W_1)} \Delta X, \quad \Delta X = X - X_2 \ \text{or} \ X_1 - X",
            r"t_d = m_A \int_{X_2}^{X_1} \frac{dX}{R(X)}",
            r"W_2 = W_1 + \frac{G_s}{G} (X_1 - X_2)",
            r"M = G_s t_d, \quad L = \frac{M}{m_L}, \quad u_s = \frac{G_s}{m_L}, \quad m_v = G_s (X_1 - X_2)",
        ],
    },
    "mechanical/D-4303": {
        "group": "drying",
        "slug": "d-4303-belt-dryer-size",
        "featured_case": "D-4303-V1",
        "guidance": (
            "Use this for conveyor dryers for vegetables, pellets or extrudates. The drying time must "
            "come from a test with the same depth and air. The heat and the air are in mechanical/D-4101."
        ),
        "formulas_latex": [
            r"y = \frac{1 - x_1}{1 - x_2}, \quad F_1 = \frac{P_1}{y}",
            r"q_b = \frac{\rho_b\, z}{1000}",
            r"A = \frac{F_1 t_d}{q_b}, \quad l_b = \frac{A}{b / 1000}",
            r"u_b = \frac{l_b}{60\, t_d}",
            r"m_v = F_1 (1 - y), \quad R_A = \frac{m_v}{A}, \quad m_b = F_1 t_d",
            r"n_p = \left\lceil \frac{l_b}{l_p} \right\rceil",
        ],
    },
    "mechanical/D-4306": {
        "group": "drying",
        "slug": "d-4306-bin-drying-time",
        "featured_case": "D-4306-V1",
        "guidance": (
            "Use this for grain or seed dried in a deep layer with outside or slightly warmed air. Take "
            "the balance humidity of the wet grain from its sorption curve. Then compare the days with "
            "the time the wet grain keeps."
        ),
        "formulas_latex": [
            r"m_v = m_g \frac{x_1 - x_2}{1 - x_2}, \quad m_2 = m_g - m_v",
            r"Q = \frac{q_a m_g}{\rho_b}, \quad G = \frac{Q}{v(t_1, W_1)}",
            r"h(t_2, W_2) = h(t_1, W_1), \quad \varphi(t_2, W_2) = \varphi_e",
            r"\Delta W = 1000\, (W_2 - W_1)",
            r"t_d = \frac{m_v}{24\, G (W_2 - W_1)}",
            r"P_f = \frac{Q\, \Delta p}{3600 \cdot 1000\, \eta_f}, \quad E_f = 24\, P_f t_d, \quad e_f = \frac{E_f}{m_v}",
            r"\Delta t_f = \frac{\Delta p\, v(t_1, W_1)}{1000\, \eta_f (1.006 + 1.86\, W_1)}",
        ],
    },
    "mechanical/D-4308": {
        "group": "drying",
        "slug": "d-4308-solar-dryer-area",
        "featured_case": "D-4308-V1",
        "guidance": (
            "Use this for a first size of a solar dryer for crops, fruit or timber. Take the radiation on "
            "the plane of the collector for the month of use. The time a layer of grain takes is in "
            "mechanical/D-4306."
        ),
        "formulas_latex": [
            r"m_w = \frac{m_1 (x_1 - x_2)}{1 - x_2}",
            r"Q_e = \frac{m_w r(t_1)}{1000}, \quad Q_n = Q_e + \frac{m_1 \left[ (1 - x_1) \frac{c_s}{1000} + 4.186\, x_1 \right] (t_1 - t_0)}{1000}",
            r"A = \frac{1000\, Q_n}{3600\, H_d \eta_c \eta_d n_d}",
            r"q = \frac{H_d \eta_c A}{H_s}, \quad G = \frac{3600\, q}{1.006 (t_1 - t_0)}",
            r"R_A = \frac{m_w}{A n_d}, \quad \eta_t = \frac{1000\, Q_e}{3600\, A n_d H_d}",
        ],
    },
    "mechanical/D-4401": {
        "group": "drying",
        "slug": "d-4401-fluidized-bed-dryer",
        "featured_case": "D-4401-V1",
        "guidance": (
            "Use this for granules and crystals that fluidize well. Take the minimum velocity from "
            "mechanical/S-6302 and the terminal velocity from mechanical/S-1001. Check the holding time "
            "against a drying test."
        ),
        "formulas_latex": [
            r"m_v = F_1 (1 - x_1) \left( \frac{x_1}{1 - x_1} - \frac{x_2}{1 - x_2} \right)",
            r"\begin{gathered} G (1.006 + 1.86\, W_0) (t_1 - t_b) = \Big\{ m_v (2501 + 1.86\, t_b - 4.186\, t_F) \\ + G_s \left[ \frac{c_s}{1000} + \frac{4.186\, x_2}{1 - x_2} \right] (t_b - t_F) \Big\} (1 + y_q) \end{gathered}",
            r"W_2 = W_0 + \frac{m_v}{G}, \quad Q_2 = G v(t_b, W_2)",
            r"A = \frac{Q_2}{3600\, u}, \quad D = \left( \frac{4 A}{\pi} \right)^{0.5}, \quad N_u = \frac{u}{u_{mf}}",
            r"\Delta p_b = \frac{9.80665\, m_A}{1000}, \quad t_h = \frac{60\, m_A A}{F_1 - m_v}",
            r"q = \frac{G (1.006 + 1.86\, W_0) (t_1 - t_0)}{3600}, \quad R_A = \frac{m_v}{A}",
        ],
    },
    "mechanical/D-4405": {
        "group": "drying",
        "slug": "d-4405-flash-dryer-tube",
        "featured_case": "D-4405-V1",
        "guidance": (
            "Use this for powders and filter cake with surface water. Take the air from mechanical/D-4101 "
            "and the settling velocity of the largest wet particles from mechanical/S-1001. For more "
            "residence time use mechanical/D-4401."
        ),
        "formulas_latex": [
            r"W_2 = W_1 + \frac{m_v}{G}",
            r"Q_1 = G v(t_1, W_1), \quad Q_2 = G v(t_2, W_2)",
            r"d_{max} = 1000 \left[ \frac{4 \min (Q_1, Q_2)}{3600\, \pi (u_t + u_x)} \right]^{0.5}",
            r"\begin{gathered} u_1 = \frac{\min (Q_1, Q_2)}{3600\, A_i}, \quad u_2 = \frac{\max (Q_1, Q_2)}{3600\, A_i} \\ A_i = \frac{\pi}{4} \left( \frac{d_i}{1000} \right)^2 \end{gathered}",
            r"R_s = \frac{G_s}{G}, \quad u_p = u_1 - u_t, \quad t_k = \frac{L}{u_p}",
        ],
    },
    "mechanical/D-4503": {
        "group": "drying",
        "slug": "d-4503-vacuum-paddle-dryer",
        "featured_case": "D-4503-V1",
        "guidance": (
            "Use this for a horizontal vessel with a heated wall and paddles. The coefficient falls as "
            "the product dries, so use a mean from a test. With a solvent instead of water the boiling "
            "point and the heat differ."
        ),
        "formulas_latex": [
            r"V = \frac{m_c}{\rho_b y_f}, \quad d_i = 1000 \left( \frac{4 V}{\pi R_L} \right)^{1/3}, \quad L = R_L d_i",
            r"\frac{\theta - \sin \theta}{2 \pi} = y_f",
            r"A = \frac{\theta}{2} \cdot \frac{d_i L}{10^6} + A_e, \quad a_v = \frac{A}{V}",
            r"h_b = \frac{d_i}{2} \left( 1 - \cos \frac{\theta}{2} \right)",
            r"m_v = \frac{m_c (x_1 - x_2)}{1 - x_2}",
            r"t_d = \frac{1000\, m_v r(t_v)}{3600\, U A (t_W - t_v)}, \quad t_v = t_s(p)",
            r"G_v = \frac{m_v}{t_d}",
        ],
    },
    "mechanical/D-4505": {
        "group": "drying",
        "slug": "d-4505-drum-dryer",
        "featured_case": "D-4505-V1",
        "guidance": (
            "Use this for liquids and pastes that dry as a film on steam heated drums. Give the air data "
            "only when the film stays below its boiling point. Steam tubes in a turning shell are in "
            "mechanical/D-4210."
        ),
        "formulas_latex": [
            r"m_v = F \frac{x_1 - x_2}{1 - x_2}",
            r"\begin{gathered} Q = \frac{1}{3600} \Big\{ F \left[ (1 - x_1) \frac{c_s}{1000} + 4.186 x_1 \right] \\ \cdot (t_v - t_F) + m_v r(t_v) \Big\} \end{gathered}",
            r"A_h = \frac{1000\, Q}{U (t_s - t_v)}",
            r"A_v = \frac{m_v}{3600 \cdot 1.14 \cdot 10^{-5} u_a^{0.8} \Delta p_v / 0.133322}, \quad A = \max (A_h, A_v)",
            r"A_d = \frac{A}{y_d}, \quad D = 1000 \sqrt{\frac{A_d}{n_d \pi R_L}}, \quad L = \frac{R_L D}{1000}",
            r"N = \frac{F}{60 A_d \rho_F \delta_f / 1000}, \quad t_c = \frac{60 y_d}{N}, \quad m_A = \frac{m_v}{A}",
        ],
    },
    "mechanical/D-4508": {
        "group": "drying",
        "slug": "d-4508-microwave-drying-power",
        "featured_case": "D-4508-V1",
        "guidance": (
            "Use this for a first size of a microwave, radio frequency or infrared dryer. The maker or a "
            "test gives the two efficiencies. Because electricity is dear, such dryers are often used "
            "only for the last few percent of water."
        ),
        "formulas_latex": [
            r"m_v = F_1 \frac{x_1 - x_2}{1 - x_2}",
            r"q_h = \frac{F_1 [(1 - x_1)\, c_s / 1000 + 4.186\, x_1] (t_v - t_F)}{3600}",
            r"P_a = q_h + \frac{m_v r(t_v)}{3600}",
            r"P_w = \frac{P_a}{\eta_a}, \quad P_e = \frac{P_w}{\eta_g}",
            r"e_w = \frac{P_e}{m_v}, \quad \eta_t = \frac{m_v r(t_v)}{3600\, P_e}",
            r"n_u = \left\lceil \frac{P_w}{P_u} \right\rceil",
        ],
    },
    "mechanical/D-4601": {
        "group": "drying",
        "slug": "d-4601-desiccant-dryer",
        "featured_case": "D-4601-V1",
        "guidance": (
            "Use this for a first balance of a desiccant wheel or a bed, with the outlet humidity from "
            "the maker. Humidity ratios follow from mechanical/D-1001. Cooling below the dew point is in "
            "mechanical/D-1009."
        ),
        "formulas_latex": [
            r"m_v = G (W_1 - W_2)",
            r"\begin{gathered} G (1.006 + 1.86 W_2) (t_2 - t_1) \\ = m_v f_s r(t_1) + 1.006\, y_h G_r (t_r - t_0) \end{gathered}",
            r"Q_r = \frac{G_r (1.006 + 1.86 W_0) (t_r - t_0)}{3600}, \quad e_r = \frac{3600\, Q_r}{m_v}",
            r"\begin{gathered} t_3 = t_r - \frac{m_v f_s r(t_1) + 1.006\, y_h G_r (t_r - t_0)}{G_r (1.006 + 1.86 W_0)} \\ W_3 = W_0 + \frac{m_v}{G_r} \end{gathered}",
            r"G_m = G_r \frac{t_r - t_3}{t_r - t_0}",
            r"m_b = \frac{m_v t_z}{X_d}",
        ],
    },
    "mechanical/D-4602": {
        "group": "drying",
        "slug": "d-4602-solvent-dilution-air",
        "featured_case": "D-4602-V1",
        "guidance": (
            "Use this for ovens and dryers that drive off a flammable solvent. Take the explosive limit "
            "from the safety data sheet and the allowed share from the rules that apply, and count the "
            "peak of a batch."
        ),
        "formulas_latex": [
            r"y_h = k_t y_L, \quad y = f_a y_h",
            r"n = \frac{k_p m_s}{M}, \quad V_m = \frac{8.314463\, (t + 273.15)}{p}",
            r"Q = \frac{n V_m}{y}, \quad Q_v = n V_m",
            r"Q_N = n \left( \frac{1}{y} - 1 \right) \frac{8.314463 \cdot 273.15}{101.325}",
            r"\rho_v = \frac{1000\, y M}{V_m}",
            r"a_s = \frac{n (1/y - 1) V_m}{k_p m_s}",
            r"f_p = \frac{n V_m}{Q_p y_h}",
        ],
    },
    "mechanical/D-4603": {
        "group": "drying",
        "slug": "d-4603-solvent-recovery-loop",
        "featured_case": "D-4603-V1",
        "guidance": (
            "Use this for a dryer that runs under nitrogen and gives its solvent to a condenser. Take the "
            "vapour pressures from a table. For a loop with air, where the explosion limit counts, use "
            "mechanical/D-4602 first."
        ),
        "formulas_latex": [
            r"Y_2 = \frac{M_v}{M_g} \cdot \frac{p_2}{p - p_2}, \quad Y_1 = \frac{M_v}{M_g} \cdot \frac{\varphi_1 p_1}{p - \varphi_1 p_1}",
            r"G = \frac{m_v}{Y_1 - Y_2}, \quad y_c = 1 - \frac{Y_2}{Y_1}",
            r"q_l = \frac{m_v r_v}{3600}",
            r"q_s = \frac{G \left( \frac{c_g}{1000} + Y_1 \frac{c_v}{1000} \right) (t_1 - t_2)}{3600}, \quad q = q_l + q_s",
            r"z_2 = \frac{p_2}{p}, \quad m_p = G_p Y_2, \quad m_r = m_v - m_p",
        ],
    },
    "mechanical/D-5001": {
        "group": "extraction-leaching",
        "slug": "d-5001-distribution-separation-factor",
        "featured_case": "D-5001-V1",
        "guidance": (
            "Use this to evaluate a shake test and to compare solvents. A separation factor close to 1 "
            "means many stages. The stages follow in mechanical/D-5102 and mechanical/D-5103."
        ),
        "formulas_latex": [
            r"D_1 = \frac{c_E}{c_R}, \quad D_2 = \frac{c_{E2}}{c_{R2}}",
            r"\beta = \frac{D_1}{D_2}",
            r"E = D_1 R_p, \quad y_1 = \frac{E}{1 + E}, \quad y_2 = \frac{D_2 R_p}{1 + D_2 R_p}",
            r"k_e = \frac{y_1}{y_2}",
            r"R_h = \frac{1}{D_1}",
            r"R_b = \frac{1}{\sqrt{D_1 D_2}}",
        ],
    },
    "mechanical/D-5002": {
        "group": "extraction-leaching",
        "slug": "d-5002-mixing-point-lever-rule",
        "featured_case": "D-5002-V1",
        "guidance": (
            "Use this to place a mixture in a ternary diagram and to split it into its two layers. For "
            "the solvents that hardly dissolve in the feed the simpler stages of mechanical/D-5102 are "
            "enough."
        ),
        "formulas_latex": [
            r"M = F + S",
            r"x_M = \frac{F x_F + S x_S}{M}, \quad z_M = \frac{F z_F + S z_S}{M}",
            r"f_E = \frac{x_M - x_R}{x_E - x_R}, \quad \text{with } z_M \text{ if the solvent is given}",
            r"E = f_E M, \quad R = M - E",
        ],
    },
    "mechanical/D-5004": {
        "group": "extraction-leaching",
        "slug": "d-5004-extraction-ph",
        "featured_case": "D-5004-V1",
        "guidance": (
            "Use this to choose the pH for extracting an organic acid or base and for stripping it again: "
            "two units beyond the pKa turn the ratio around. More stages follow in mechanical/D-5103."
        ),
        "formulas_latex": [
            r"f_n = \frac{1}{1 + 10^z}, \quad f_i = 1 - f_n",
            r"z = \mathrm{pH} - \mathrm{pK}_a \ \text{(acid)}, \quad z = \mathrm{pK}_a - \mathrm{pH} \ \text{(base)}",
            r"D = P f_n + P_i f_i, \quad l_D = \lg D",
            r"E = D R_p, \quad y = \frac{E}{1 + E}",
            r"D_w = \frac{y_w}{(1 - y_w) R_p}",
            r"\mathrm{pH}_w = \mathrm{pK}_a \pm \lg \frac{P - D_w}{D_w - P_i} \quad (+ \ \text{acid}, \ - \ \text{base})",
        ],
    },
    "mechanical/D-5005": {
        "group": "extraction-leaching",
        "slug": "d-5005-metal-extraction-ph",
        "featured_case": "D-5005-V1",
        "guidance": (
            "Use this for copper, nickel, cobalt, zinc or rare earths with an acidic extractant. A test "
            "gives the pH of half extraction for your solution. Keep the pH between the curves of two "
            "metals to separate them."
        ),
        "formulas_latex": [
            r"\mathrm{pH}_u = \mathrm{pH}_h, \ \text{or} \ \mathrm{pH}_u = -\frac{K_l}{n} - \lg c_H",
            r"l_D = n (\mathrm{pH} - \mathrm{pH}_u), \quad D = 10^{l_D}",
            r"y = \frac{D R_p}{1 + D R_p}",
            r"\mathrm{pH}_w = \mathrm{pH}_u + \frac{1}{n} \lg \frac{y_w}{(1 - y_w) R_p}",
            r"c_a = n\, c_M\, y",
            r"l_2 = n_2 (\mathrm{pH} - \mathrm{pH}_2), \quad y_2 = \frac{10^{l_2} R_p}{1 + 10^{l_2} R_p}",
            r"\beta = \frac{D}{10^{l_2}}",
        ],
    },
    "mechanical/D-5006": {
        "group": "extraction-leaching",
        "slug": "d-5006-extractant-loading",
        "featured_case": "D-5006-V1",
        "guidance": (
            "Use this to turn two measured points into the whole isotherm for an extractant, for instance "
            "for copper. Stages follow by stepping on this line; with a constant ratio use "
            "mechanical/D-5103. The effect of the pH is in mechanical/D-5005."
        ),
        "formulas_latex": [
            r"\frac{X}{Y} = \frac{1}{Y_m K_L} + \frac{X}{Y_m} \ \text{through both points}",
            r"\frac{1}{Y_m} = \frac{X_2 / Y_2 - X_1 / Y_1}{X_2 - X_1}, \quad \frac{1}{D_0} = \frac{X_1}{Y_1} - \frac{X_1}{Y_m}, \quad K_L = \frac{D_0}{Y_m}",
            r"Y = \frac{Y_m K_L X}{1 + K_L X}",
            r"y_L = \frac{Y}{Y_m}, \quad D = \frac{Y}{X}",
            r"R_e = \frac{c_e M_s}{Y_m}",
        ],
    },
    "mechanical/D-5102": {
        "group": "extraction-leaching",
        "slug": "d-5102-crosscurrent-extraction",
        "featured_case": "D-5102-V1",
        "guidance": (
            "Use this for extractions in a funnel or a stirred vessel, repeated with fresh solvent. "
            "Several small portions extract more than one large one. In counterflow the same solvent does "
            "still more: mechanical/D-5103."
        ),
        "formulas_latex": [
            r"E_f = \frac{K S_1}{F_c}, \quad X_0 = \frac{Y_S}{K}",
            r"X_R = X_0 + \frac{X_F - X_0}{(1 + E_f)^N}",
            r"N = \frac{\ln [(X_F - X_0) / (X_{Rg} - X_0)]}{\ln (1 + E_f)}, \ \text{rounded up}",
            r"S_t = N S_1, \quad y_e = \frac{X_F - X_R}{X_F}",
            r"Y_1 = K \left( X_0 + \frac{X_F - X_0}{1 + E_f} \right), \quad Y_m = Y_S + \frac{F_c (X_F - X_R)}{S_t}",
            r"X_s = X_0 + \frac{X_F - X_0}{1 + N E_f}, \quad X_i = X_0 + (X_F - X_0)\, e^{-N E_f}",
        ],
    },
    "mechanical/D-5103": {
        "group": "extraction-leaching",
        "slug": "d-5103-countercurrent-extraction-stages",
        "featured_case": "D-5103-V1",
        "guidance": (
            "Use this for columns and mixer-settler trains with a solvent that hardly dissolves in the "
            "feed. Start near 1.5 times the least solvent and see how the stages fall. For gas absorption "
            "the same relation is in mechanical/S-4108."
        ),
        "formulas_latex": [
            r"E_f = \frac{K S_c}{F_c}, \quad X_0 = \frac{Y_S}{K}",
            r"\begin{gathered} N = \frac{\ln \left[ \frac{X_F - X_0}{X_R - X_0} \left( 1 - \frac{1}{E_f} \right) + \frac{1}{E_f} \right]}{\ln E_f} \\ E_f = 1: \ N = \frac{X_F - X_R}{X_R - X_0} \end{gathered}",
            r"X_R = X_0 + \frac{(X_F - X_0)(E_f - 1)}{E_f^{N + 1} - 1} \ \text{if } N_g \text{ is given}",
            r"m_e = F_c (X_F - X_R), \quad Y_E = Y_S + \frac{m_e}{S_c}, \quad y_e = \frac{X_F - X_R}{X_F}",
            r"S_{min} = \frac{F_c}{K}\, \frac{X_F - X_R}{X_F - X_0}, \quad r_S = \frac{S_c}{S_{min}}",
        ],
    },
    "mechanical/D-5106": {
        "group": "extraction-leaching",
        "slug": "d-5106-curved-equilibrium-stages",
        "featured_case": "D-5106-V1",
        "guidance": (
            "Use this when the solvent fills up, as extractants for metals do. Get the isotherm from two "
            "measured points with mechanical/D-5006. With a constant distribution ratio mechanical/D-5103 "
            "is quicker."
        ),
        "formulas_latex": [
            r"Y^*(X) = \frac{Y_m K_L X}{1 + K_L X}",
            r"R_{min} = \frac{X_F - X_R}{Y^*(X_F) - Y_S}, \quad R_u = R \ \text{or} \ f_R R_{min}",
            r"Y_E = Y_S + \frac{X_F - X_R}{R_u}, \quad Q_S = R_u Q_F",
            r"\begin{gathered} Y_j = Y_{j+1} + \eta [Y^*(X_j) - Y_{j+1}] \\ X_{j-1} = X_R + R_u (Y_j - Y_S) \end{gathered}",
            r"y_L = \frac{Y_E}{Y_m}, \quad y = 1 - \frac{X_R}{X_F}, \quad m_e = Q_F (X_F - X_R)",
        ],
    },
    "mechanical/D-5108": {
        "group": "extraction-leaching",
        "slug": "d-5108-fractional-extraction",
        "featured_case": "D-5108-V1",
        "guidance": (
            "Use this when two solutes must be parted and one solvent alone does not do it. The solvent "
            "and the scrub liquid run against each other and the feed enters in between. For one solute "
            "use mechanical/D-5103."
        ),
        "formulas_latex": [
            r"E_A = K_A \frac{S}{W}, \quad E_B = K_B \frac{S}{W}",
            r"\begin{gathered} y(E) = \frac{E^{N + 1} - E^f}{E^{N + 1} - 1} \\ y = \frac{N + 1 - f}{N + 1} \ \text{for} \ E = 1 \end{gathered}",
            r"y_A = y(E_A), \quad y_B = 1 - y(E_B)",
            r"\begin{gathered} x_A = \frac{m_A y_A}{m_A y_A + m_B (1 - y_B)} \\ x_B = \frac{m_B y_B}{m_B y_B + m_A (1 - y_A)} \end{gathered}",
            r"R_b = \frac{1}{(K_A K_B)^{0.5}}, \quad S_b = R_b W",
            r"\beta = \frac{K_A}{K_B}",
        ],
    },
    "mechanical/D-5110": {
        "group": "extraction-leaching",
        "slug": "d-5110-solvent-loss-recovery",
        "featured_case": "D-5110-V1",
        "guidance": (
            "Use this to weigh a stripper or a coalescer against the solvent it saves, and for the steam "
            "of the solvent distillation. The solubility of the solvent in water comes from its data "
            "sheet."
        ),
        "formulas_latex": [
            r"m_d = Q_R c_s (1 - \eta_s), \quad m_e = Q_R c_e (1 - \eta_e)",
            r"m_l = m_d + m_e, \quad m_u = Q_R (c_s + c_e)",
            r"M_y = \frac{m_l H_y}{1000}, \quad K_y = m_l H_y k_s",
            r"c_l = \frac{1000\, m_l}{Q_R}, \quad y_l = \frac{m_l}{S}",
            r"q_r = \frac{S [(1 + R_f)\, r_s + c_p\, \Delta t / 1000]}{3600}",
        ],
    },
    "mechanical/D-5111": {
        "group": "extraction-leaching",
        "slug": "d-5111-economic-solvent-ratio",
        "featured_case": "D-5111-V1",
        "guidance": (
            "Use this for a first solvent flow when the cost of recovering the solvent and the worth of "
            "the solute are known. Then check the stages with mechanical/D-5103 and the solvent lost with "
            "mechanical/D-5110."
        ),
        "formulas_latex": [
            r"\frac{X_R}{X_F} = \frac{1}{1 + E_f + E_f^2 + \ldots + E_f^N}, \quad E_f = \frac{K S}{F_c}",
            r"z_c = \frac{E_f}{K R_v X_F} + \frac{X_R}{X_F}",
            r"E_f \ \text{from} \ \frac{d z_c}{d E_f} = 0",
            r"S = \frac{E_f F_c}{K}, \quad R_S = \frac{S}{F_c}",
            r"y_e = 1 - \frac{X_R}{X_F}, \quad m_l = F_c X_R, \quad Y_E = \frac{F_c (X_F - X_R)}{S}",
            r"z_S = \frac{E_f}{K R_v X_F z_c}",
        ],
    },
    "mechanical/D-5201": {
        "group": "extraction-leaching",
        "slug": "d-5201-extraction-mixer",
        "featured_case": "D-5201-V1",
        "guidance": (
            "Use this for the mixer of a mixer-settler. The drop size goes into mechanical/D-5205 for the "
            "efficiency of the stage; the settler is in mechanical/D-5206. The number of stages comes "
            "from mechanical/D-5103."
        ),
        "formulas_latex": [
            r"V = \frac{(Q_C + Q_D) t_m}{60} = \frac{\pi}{4} D_T^2 H, \quad H = R_h D_T, \quad D_i = R_d D_T",
            r"\varphi_r = \frac{Q_D}{Q_C + Q_D}",
            r"\begin{gathered} \rho_M = \rho_C (1 - \varphi_r) + \rho_D \varphi_r \\ \mu_M = \frac{\mu_C}{1 - \varphi_r} \left( 1 + \frac{1.5 \mu_D \varphi_r}{\mu_C + \mu_D} \right) \end{gathered}",
            r"\frac{N_{min}^2 \rho_M D_i}{g \Delta \rho} = 1.03 \left( \frac{D_T}{D_i} \right)^{2.76} \varphi_r^{0.106} \left( \frac{\mu_M^2 \sigma}{D_i^5 \rho_M g^2 \Delta \rho^2} \right)^{0.084}",
            r"P = N_p N^3 D_i^5 \rho_M, \quad Re = \frac{D_i^2 N \rho_M}{\mu_M}, \quad n = 60 N",
            r"We = \frac{D_i^3 N^2 \rho_C}{\sigma}",
            r"d_{vs} = \begin{cases} 0.052 D_i We^{-0.6} \exp (4 \varphi_r) & We < 10\,000 \\ 0.39 D_i We^{-0.6} & We \ge 10\,000 \end{cases}",
            r"a = \frac{6 \varphi_r}{d_{vs}}",
        ],
    },
    "mechanical/D-5205": {
        "group": "extraction-leaching",
        "slug": "d-5205-mixer-stage-efficiency",
        "featured_case": "D-5205-V1",
        "guidance": (
            "Use this after mechanical/D-5201, with the same speed, sizes and drops. Divide the number of "
            "equilibrium stages by the efficiency for a first number of real stages, or step with it in "
            "mechanical/D-5106."
        ),
        "formulas_latex": [
            r"\begin{gathered} Sc = \frac{\mu_C}{\rho_C D_C}, \quad Re = \frac{D_i^2 N \rho_C}{\mu_C} \\ Fr = \frac{D_i N^2}{g}, \quad Eo = \frac{\rho_D d_{vs}^2 g}{\sigma} \end{gathered}",
            r"\begin{gathered} Sh = 1.237 \cdot 10^{-5} Sc^{1/3} Re^{2/3} \varphi_D^{-1/2} \\ \cdot Fr^{5/12} \left( \frac{D_i}{d_{vs}} \right)^2 \left( \frac{d_{vs}}{D_T} \right)^{1/2} Eo^{5/4} \end{gathered}",
            r"k_D = \frac{6.6 D_D}{d_{vs}}, \quad k_C = \frac{Sh\, D_C}{d_{vs}}",
            r"\frac{1}{K_{OD}} = \frac{1}{k_D} + \frac{1}{m k_C}, \quad y_D = \frac{K_{OD}}{k_D}",
            r"a = \frac{6 \varphi_D}{d_{vs}}, \quad N_{OD} = \frac{K_{OD}\, a V}{Q_D}",
            r"E_{MD} = \frac{N_{OD}}{1 + N_{OD}}",
            r"V_w = \frac{V E_w}{(1 - E_w) N_{OD}}",
        ],
    },
    "mechanical/D-5206": {
        "group": "extraction-leaching",
        "slug": "d-5206-settler-area",
        "featured_case": "D-5206-V1",
        "guidance": (
            "Use this for the settler of a mixer-settler with a specific flow from a test. If drops "
            "settle one by one without a dense band, use mechanical/S-3002. The weirs are in "
            "mechanical/S-3004."
        ),
        "formulas_latex": [
            r"Q = Q_L + Q_H + Q_R, \quad A = \frac{Q}{v_s}",
            r"B = \left( \frac{A}{R_L} \right)^{1/2}, \quad L = \frac{A}{B}, \quad q_B = \frac{Q}{B}",
            r"u_L = \frac{Q_L}{60 B h_L / 1000}, \quad u_H = \frac{Q_H + Q_R}{60 B h_H / 1000}",
            r"V_L = \frac{A h_L}{1000}, \quad t_L = \frac{60 V_L}{Q_L}",
            r"y_b = \frac{h_b}{h_L + h_H}",
            r"C_L = V_L c_L",
        ],
    },
    "mechanical/D-5305": {
        "group": "extraction-leaching",
        "slug": "d-5305-rotating-disc-column",
        "featured_case": "D-5305-V1",
        "guidance": (
            "Use this for a first diameter of a rotating disc contactor. Read the flooding ratio from a "
            "chart for the ratio of the flows. The stages come from mechanical/D-5103; a height from "
            "transfer units is in mechanical/D-5310."
        ),
        "formulas_latex": [
            r"u_0 = \frac{0.01\, \sigma \Delta \rho}{\mu_C \rho_C}",
            r"U_f = R_f u_0, \quad U = y_f U_f",
            r"A = \frac{Q_C + Q_D}{3600\, U}, \quad D_T = \left( \frac{4 A}{\pi} \right)^{1/2}",
            r"U_C = \frac{U Q_C}{Q_C + Q_D}, \quad U_D = U - U_C, \quad R_U = \frac{Q_D}{Q_C}",
            r"H = N H_s, \quad V = A H",
        ],
    },
    "mechanical/D-5310": {
        "group": "extraction-leaching",
        "slug": "d-5310-extraction-column-height",
        "featured_case": "D-5310-V1",
        "guidance": (
            "Use this for spray, packed and stirred columns with a known height of a transfer unit, or to "
            "find that height from a pilot test. For ideal stages use mechanical/D-5103."
        ),
        "formulas_latex": [
            r"y_E = y_S + R_F (x_F - x_R)",
            r"\Delta_1 = x_F - \frac{y_E}{m}, \quad \Delta_2 = x_R - \frac{y_S}{m}",
            r"\Delta x_m = \frac{\Delta_1 - \Delta_2}{\ln (\Delta_1 / \Delta_2)}",
            r"N = \frac{x_F - x_R}{\Delta x_m}",
            r"H = N H_u, \ \text{or} \ H_o = \frac{H_c}{N}",
            r"E = \frac{m}{R_F}, \quad y = \frac{x_F - x_R}{x_F}",
        ],
    },
    "mechanical/D-6001": {
        "group": "extraction-leaching",
        "slug": "d-6001-single-stage-leaching",
        "featured_case": "D-6001-V1",
        "guidance": (
            "Use this for oil from seeds, sugar, ores and for washing a salt out of a filter cake. What "
            "matters most is how much solution the drained solids keep: drain or press well before adding "
            "more solvent."
        ),
        "formulas_latex": [
            r"B = m_F (1 - x_A - x_L), \quad L = k_h B",
            r"T_1 = m_F (x_A + x_L) + S, \quad y_1 = \frac{m_F x_A + S y_S}{T_1}",
            r"y_i = \frac{L\, y_{i-1} + S y_S}{L + S}, \ i = 2 \ldots N; \quad y_L = y_N",
            r"V = T_1 - L + (N - 1) S, \quad S_t = N S",
            r"y_V = \frac{(T_1 - L)\, y_1 + S \sum_{i=2}^{N} y_i}{V}",
            r"m_r = L\, y_L, \quad \eta_A = 1 - \frac{m_r}{m_F x_A}",
        ],
    },
    "mechanical/D-6002": {
        "group": "extraction-leaching",
        "slug": "d-6002-countercurrent-leaching",
        "featured_case": "D-6002-V1",
        "guidance": (
            "Use this for leaching trains and for washing thickeners in series. The wash over the liquid "
            "in the underflow decides: a denser underflow helps as much as more water. One tank with "
            "repeated washes is in mechanical/D-6001."
        ),
        "formulas_latex": [
            r"L = B k_u, \quad V_1 = S + F_L - L, \quad R = \frac{S}{L}",
            r"g_N = \frac{1}{1 + R + R^2 + \ldots + R^{N - 1}}",
            r"z_1 = \frac{m_A - (V_1 + L - S)\, y_S}{V_1 + L g_N}",
            r"y_1 = y_S + z_1, \quad y_N = y_S + z_1 g_N",
            r"m_l = L y_N, \quad \eta = 1 - \frac{m_l}{m_A}",
        ],
    },
    "mechanical/D-6005": {
        "group": "extraction-leaching",
        "slug": "d-6005-leaching-diffusion-time",
        "featured_case": "D-6005-V1",
        "guidance": (
            "Use this for slices, strands or grains whose solute moves out by diffusion, such as beet, "
            "herbs or seeds. Fit the diffusivity to one test. When a core shrinks by reaction use "
            "mechanical/D-6006."
        ),
        "formulas_latex": [
            r"Fo = \frac{4 D \cdot 3600\, t}{(d_p / 1000)^2}",
            r"1 - y = \sum_k \frac{8}{(2 k - 1)^2 \pi^2} \exp \left[ - \frac{(2 k - 1)^2 \pi^2 Fo}{4} \right] \ \text{(slab)}",
            r"1 - y = \sum_k \frac{4}{\beta_k^2} \exp (- \beta_k^2 Fo), \quad J_0(\beta_k) = 0 \ \text{(cylinder)}",
            r"1 - y = \sum_k \frac{6}{k^2 \pi^2} \exp (- k^2 \pi^2 Fo) \ \text{(sphere)}",
            r"t_2 = \frac{t}{4}, \quad d_2 = \frac{d_p}{2^{0.5}}",
        ],
    },
    "mechanical/D-6006": {
        "group": "extraction-leaching",
        "slug": "d-6006-shrinking-core-leaching",
        "featured_case": "D-6006-V1",
        "guidance": (
            "Use this to read leaching tests and to see what grinding finer brings: the time falls with "
            "the square of the size when diffusion through the layer controls, and only in proportion "
            "when the reaction does."
        ),
        "formulas_latex": [
            r"r = \frac{d}{2000}, \quad a = \frac{\rho_B}{b\, C_A}",
            r"t_1 = \frac{a r}{3600 \cdot 3\, k_l}, \quad t_2 = \frac{a r^2}{3600 \cdot 6\, D_e}, \quad t_3 = \frac{a r}{3600\, k_s}",
            r"c = (1 - X_t)^{1/3}, \quad d_c = c\, d",
            r"t_x = t_1 X_t + t_2 (1 - 3 c^2 + 2 c^3) + t_3 (1 - c)",
            r"t_f = t_1 + t_2 + t_3",
            r"y_d = \frac{t_2 (1 - 3 c^2 + 2 c^3)}{t_x}",
        ],
    },
    "mechanical/D-6007": {
        "group": "extraction-leaching",
        "slug": "d-6007-percolation-flow",
        "featured_case": "D-6007-V1",
        "guidance": (
            "Use this to see whether a solvent runs through the solid fast enough and stays long enough. "
            "The time that the leaching needs is in mechanical/D-6005. For a forced flow with a known "
            "velocity use mechanical/S-6301."
        ),
        "formulas_latex": [
            r"p_t = \frac{\rho g (H + h_o)}{1000} + \Delta p",
            r"\frac{1000\, p_t}{H} = \frac{150 \mu (1 - \varepsilon)^2 u}{\varepsilon^3 (\psi d_p)^2} + \frac{1.75 \rho (1 - \varepsilon) u^2}{\varepsilon^3 \psi d_p}",
            r"k_p = \frac{\varepsilon^3 (\psi d_p)^2}{150 (1 - \varepsilon)^2}, \quad y_v = \frac{150 \mu (1 - \varepsilon)^2 u H}{1000\, p_t\, \varepsilon^3 (\psi d_p)^2}",
            r"u_{\varepsilon} = \frac{u}{\varepsilon}, \quad t_r = \frac{H \varepsilon}{u}",
            r"Re_b = \frac{\rho u \psi d_p}{\mu (1 - \varepsilon)}, \quad Q = u A",
            r"t_p = \frac{H (1 - \varepsilon) \rho_s R_s}{\rho u}",
        ],
    },
    "mechanical/D-6008": {
        "group": "extraction-leaching",
        "slug": "d-6008-leaching-time-scaling",
        "featured_case": "D-6008-V1",
        "guidance": (
            "Use this to carry a leaching test over to the plant. Two tests at different temperatures "
            "give the activation energy: a low value points to diffusion, a high value to the reaction. "
            "The model itself is in mechanical/D-6006."
        ),
        "formulas_latex": [
            r"E_u = E_a, \ \text{or} \ E_u = \frac{0.008314463 \ln (t_1 / t_3)}{1 / T_1 - 1 / T_3}",
            r"f_T = \exp \left[ \frac{E_u}{0.008314463} \left( \frac{1}{T_2} - \frac{1}{T_1} \right) \right]",
            r"f_d = R_d^2 \ \text{(diffusion)}, \ \text{or} \ f_d = R_d \ \text{(reaction)}",
            r"f_c = R_c^{-m}",
            r"f_t = f_T f_d f_c, \quad t_2 = f_t t_1",
            r"k_{10} = \exp \left[ \frac{E_u}{0.008314463} \left( \frac{1}{T_1} - \frac{1}{T_1 + 10} \right) \right], \ T \ \text{in K}",
        ],
    },
    "mechanical/D-6101": {
        "group": "extraction-leaching",
        "slug": "d-6101-supercritical-solubility",
        "featured_case": "D-6101-V1",
        "guidance": (
            "Use this with the three constants of a solute from a paper. Take the density of the gas at "
            "its pressure and temperature from an equation of state. The size of the extractor is in "
            "mechanical/D-6103."
        ),
        "formulas_latex": [
            r"\ln c = k \ln \rho_f + \frac{a_C}{T} + b_C, \quad T = t + 273.15",
            r"y_c = \frac{c}{\rho_f}, \quad E_{\rho} = k",
            r"E_t = - \frac{a_C}{T^2}",
            r"y_2 = \frac{c(\rho_2, t_2)}{\rho_2}, \quad y_s = 1 - \frac{y_2}{y_c}",
            r"G_f = \frac{m_E}{y_c - y_2}",
            r"\ln \rho_w = \frac{\ln c_w - a_C / T - b_C}{k}",
        ],
    },
    "mechanical/D-6103": {
        "group": "extraction-leaching",
        "slug": "d-6103-supercritical-extractor",
        "featured_case": "D-6103-V1",
        "guidance": (
            "Use this to turn a laboratory extraction into a plant. Take the carbon dioxide per kg and "
            "the time from the test at the same pressure and temperature. Check that the velocity stays "
            "near that of the test."
        ),
        "formulas_latex": [
            r"n_d = \frac{n_v H_d}{t_x + t_h}, \quad m_c = \frac{M_d}{n_d}",
            r"V = \frac{1000\, m_c}{\rho_b\, y_f}",
            r"d_i = 1000 \left( \frac{4 V}{1000\, \pi R_h} \right)^{1/3}, \quad H = R_h d_i",
            r"G_c = \frac{m_c R_s}{t_x}, \quad G_m = \frac{n_v G_c t_x}{t_x + t_h}",
            r"u = \frac{1000\, G_c}{3600\, \rho_f \frac{\pi}{4} (d_i / 1000)^2}",
            r"t_r = \frac{60\, \varepsilon\, y_f (V / 1000)\, \rho_f}{G_c}",
            r"M_x = M_d y_x, \quad c_x = \frac{1000\, y_x}{R_s}",
            r"m_l = \frac{\rho_v V}{1000}",
        ],
    },
}
