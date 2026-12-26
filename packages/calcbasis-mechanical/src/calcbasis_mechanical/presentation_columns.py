"""Catalog presentation of distillation and absorption (IDs X-1xxx to X-7xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

COLUMN_GROUPS = {
    "vapor-liquid-equilibrium": {
        "name": "Vapour-liquid equilibrium",
        "name_zh": "汽液平衡与物性",
        "description": (
            "Vapour pressure and boiling point from Antoine constants, a few measured points, the "
            "critical point or Wagner constants, acentric factor, heat of vaporization, enthalpy of "
            "streams, density, viscosity and surface tension of liquids and their mixtures, equilibrium "
            "curves, activity coefficients by Margules, van Laar, Wilson, NRTL and UNIQUAC or from "
            "solubility parameters, azeotropes, bubble and dew points, flashes with and without heat, "
            "also for a given share of vapour, the equations of state of Peng-Robinson and Soave, the "
            "second virial coefficient, liquids at high pressure, acids that form pairs in the vapour, "
            "Henry's law with its many units and in mixed solvents, constants from infinite dilution, and "
            "a consistency test of measured data."
        ),
    },
    "distillation-methods": {
        "name": "Distillation methods",
        "name_zh": "精馏过程计算",
        "description": (
            "Columns and stills beyond the standard design: a first check if distillation is the right "
            "way, balances and feed condition, several feeds and side draws, stages in closed form, with "
            "heat balances and for traces, the reflux with the least cost, columns with one section, "
            "actual trays with the Murphree efficiency, the least reflux of an inflected equilibrium, "
            "partial condensers and cold reflux, the order of columns for a mixture, live steam, the "
            "products of an existing column, also tray by tray for several components, the split of a "
            "feed with many components, the least reflux with components between the keys, stages from "
            "the Gilliland chart, solvent swap, pressure swing, two columns with a decanter, extractive "
            "distillation with its solvent and the choice of it, residue curves of three components, "
            "reactive distillation in chemical equilibrium or at a finite rate with the liquid it needs, "
            "distillation with steam or inert gas, in vacuum and in molecular stills with their yield, "
            "and batch stills and columns with their heat, time and yearly output, also at total reflux "
            "in cycles and with liquid held in the column."
        ),
    },
    "absorption-stripping": {
        "name": "Absorption and stripping",
        "name_zh": "吸收与解吸",
        "description": (
            "The loop of absorber and stripper with its solvent and stages, solvents compared, parallel "
            "flow, two towers in series, gases with several components, concentrated gases with a curved "
            "equilibrium, the warming of the liquid by the heat of absorption, intercoolers, cooled "
            "falling film absorbers, recirculation over an absorber, solvent lost with the gas, diffusion "
            "coefficients in gases, gas mixtures and liquids, diffusion of one or two gases through a "
            "stagnant one, the two-film, penetration and surface renewal theories, the analogy with heat "
            "transfer, the forms of a mass transfer coefficient, coefficients at plates, cylinders and "
            "wetted tubes, the height of a transfer unit from a column test, bubble columns, spray towers "
            "and hollow fibre membranes, and absorption with a chemical reaction of any order in the "
            "liquid, also as the height of a bed for carbon dioxide in caustic soda, with the rate "
            "constants of carbon dioxide in amines."
        ),
    },
    "gas-treating": {
        "name": "Gas treating and water stripping",
        "name_zh": "气体净化与水的吹脱",
        "description": (
            "Circulation, strength, loading and losses of amine solutions for carbon dioxide and hydrogen "
            "sulfide, hot potassium carbonate, the exchanger between lean and rich solution, physical "
            "solvents with flash stages, the water in natural gas and its removal with triethylene "
            "glycol, the heat to regenerate amine and glycol, the electricity that carbon capture costs, "
            "alkali, waste water and cost of acid gas scrubbers, scrubbers with ammonia, soda or "
            "limestone with their salts, oxidation air, tower and slurry tank, hot gas in a wet scrubber, "
            "absorption of organic vapours, air stripping of volatile substances and ammonia from water "
            "with its off-gas, steam stripping, and oxygen out of water by vacuum or nitrogen."
        ),
    },
    "column-energy": {
        "name": "Column tests and energy",
        "name_zh": "塔的标定与节能",
        "description": (
            "Condenser and reboiler duties, the heat balance of a whole column with feed preheating, the "
            "pressure that a coolant allows, two columns that share their heat, intermediate reboilers "
            "and condensers, a heat pump that compresses the overhead vapour, the load of the vacuum "
            "system, product lost at the vent, reflux by gravity, the head of a thermosiphon reboiler, "
            "the least work of a separation with the thermodynamic efficiency of a column and the exergy "
            "losses of its parts, start-up time, the time constants of compositions and of the liquid on "
            "the trays, gains and the relative gain array for the control of both products, the "
            "evaluation of a test at total reflux, measured data fitted to the balances, products after a "
            "change of operation, heat spent on too much purity, the tray for temperature control, tray "
            "temperatures corrected for pressure, fouling or flooding seen from the pressure loss, and "
            "gamma scans."
        ),
    },
}

COLUMN_SYMBOLS = {
    "Δt_a": r"\Delta t_a",
    "Δt_g": r"\Delta t_g",
    "Δy_m": r"\Delta y_m",
    "x_D0": r"x_{D0}",
    "x_D1": r"x_{D1}",
    "t_L1": r"t_{L1}",
    "t_R1": r"t_{R1}",
    "t_L2": r"t_{L2}",
    "t_R2": r"t_{R2}",
    "COP": r"\mathrm{COP}",
    "COP_C": r"\mathrm{COP}_C",
    "Δt_R": r"\Delta t_R",
    "Δt_W": r"\Delta t_W",
    "ΔZ": r"\Delta Z",
    "t_x1": r"t_{x1}",
    "t_x2": r"t_{x2}",
    "t_x3": r"t_{x3}",
    "t_x4": r"t_{x4}",
    "t_x5": r"t_{x5}",
    "t_x6": r"t_{x6}",
    "t_x7": r"t_{x7}",
    "t_x8": r"t_{x8}",
    "t_x9": r"t_{x9}",
    "y_x1": r"y_{x1}",
    "y_x2": r"y_{x2}",
    "y_x3": r"y_{x3}",
    "y_x4": r"y_{x4}",
    "y_x5": r"y_{x5}",
    "y_x6": r"y_{x6}",
    "y_x7": r"y_{x7}",
    "y_x8": r"y_{x8}",
    "y_x9": r"y_{x9}",
    "Δt_B": r"\Delta t_B",
    "Δt_L": r"\Delta t_L",
    "Δm_a": r"\Delta m_a",
    "x_B1": r"x_{B1}",
    "x_B2": r"x_{B2}",
    "Δp_C": r"\Delta p_C",
    "Δp_3": r"\Delta p_3",
    "Δp_H": r"\Delta p_H",
    "t_C1": r"t_{C1}",
    "t_C2": r"t_{C2}",
    "Δt_S": r"\Delta t_S",
    "T_br": r"T_{br}",
    "D_12": r"D_{12}",
    "σ_12": r"\sigma_{12}",
    "ε_12": r"\varepsilon_{12}",
    "x_D2": r"x_{D2}",
    "x_D3": r"x_{D3}",
    "x_D4": r"x_{D4}",
    "x_D5": r"x_{D5}",
    "x_D6": r"x_{D6}",
    "x_D7": r"x_{D7}",
    "x_D8": r"x_{D8}",
    "x_W1": r"x_{W1}",
    "x_W2": r"x_{W2}",
    "x_W3": r"x_{W3}",
    "x_W4": r"x_{W4}",
    "x_W5": r"x_{W5}",
    "x_W6": r"x_{W6}",
    "x_W7": r"x_{W7}",
    "x_W8": r"x_{W8}",
    "N_mS": r"N_{mS}",
    "R_mS": r"R_{mS}",
    "x_e1": r"x_{e1}",
    "x_e2": r"x_{e2}",
    "y_e1": r"y_{e1}",
    "y_e2": r"y_{e2}",
    "t_W1": r"t_{W1}",
    "t_W2": r"t_{W2}",
    "t_1o": r"t_{1o}",
    "λ_LV": r"\lambda_{\mathrm{LV}}",
    "λ_DV": r"\lambda_{\mathrm{DV}}",
}

COLUMNS = {
    "mechanical/X-1001": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1001-antoine-vapor-pressure",
        "featured_case": "X-1001-V1",
        "guidance": (
            "Use this whenever Antoine constants of a pure liquid are at hand. Take care that logarithm "
            "and units belong to the constants: a boiling point at 101.325 kPa is a quick test. Without "
            "constants, two measured points do: mechanical/X-1004."
        ),
        "formulas_latex": [
            r"\log p_s = A - \frac{B}{T + C}",
            r"T = \frac{B}{A - \log p_s} - C",
            r"p_t = p_s\, k \frac{B}{(T + C)^2}, \quad k = \ln 10 \ \text{or} \ 1",
            r"t_p = \frac{1}{p_t}",
            r"H_v = \frac{R T_K^2 p_t}{p_s}",
        ],
    },
    "mechanical/X-1004": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1004-vapor-pressure-two-points",
        "featured_case": "X-1004-V1",
        "guidance": (
            "Use this when only a few boiling points of a liquid are known, such as from a safety data "
            "sheet or a distillation under vacuum. Three points far apart describe the curve much better "
            "than two."
        ),
        "formulas_latex": [
            r"y_i = \lg \frac{p_i}{\text{kPa}}",
            r"\text{two points: } C = 273.15, \quad B = \frac{y_2 - y_1}{1 / (t_1 + C) - 1 / (t_2 + C)}",
            r"\text{three points: } y_i t_i = A t_i - C y_i + (A C - B)",
            r"A = y_1 + \frac{B}{t_1 + C}",
            r"p_s = 10^{A - B / (t + C)}\ \text{kPa}, \quad t_s = \frac{B}{A - \lg p} - C",
            r"H_v = \frac{R T^2 B \ln 10}{(t + C)^2}",
        ],
    },
    "mechanical/X-1203": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1203-activity-coefficients",
        "featured_case": "X-1203-V1",
        "guidance": (
            "Use this for liquids that do not follow Raoult's law. The constants come from a data "
            "collection for just this pair, or from one measured point with mechanical/X-1207. The "
            "azeotrope is in mechanical/X-1213."
        ),
        "formulas_latex": [
            r"\begin{gathered} \text{Margules: } \ln \gamma_1 = x_2^2 [A_{12} + 2 (A_{21} - A_{12}) x_1] \\ \ln \gamma_2 = x_1^2 [A_{21} + 2 (A_{12} - A_{21}) x_2] \end{gathered}",
            r"\begin{gathered} \text{van Laar: } \ln \gamma_1 = A_{12} \left( \frac{A_{21} x_2}{A_{12} x_1 + A_{21} x_2} \right)^2 \\ \ln \gamma_2 = A_{21} \left( \frac{A_{12} x_1}{A_{12} x_1 + A_{21} x_2} \right)^2 \end{gathered}",
            r"\begin{gathered} \text{Wilson: } s_1 = x_1 + \Lambda_{12} x_2, \quad s_2 = x_2 + \Lambda_{21} x_1 \\ \ln \gamma_1 = x_2 \left( \frac{\Lambda_{12}}{s_1} - \frac{\Lambda_{21}}{s_2} \right) - \ln s_1 \\ \ln \gamma_2 = -x_1 \left( \frac{\Lambda_{12}}{s_1} - \frac{\Lambda_{21}}{s_2} \right) - \ln s_2 \end{gathered}",
            r"g_E = x_1 \ln \gamma_1 + x_2 \ln \gamma_2, \quad x_2 = 1 - x_1",
            r"P = x_1 \gamma_1 p_1 + x_2 \gamma_2 p_2, \quad y_1 = \frac{x_1 \gamma_1 p_1}{P}",
            r"\alpha = \frac{\gamma_1 p_1}{\gamma_2 p_2}",
        ],
    },
    "mechanical/X-1207": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1207-constants-from-azeotrope",
        "featured_case": "X-1207-V1",
        "guidance": (
            "Use this when the azeotrope of a pair is known but no constants are. Then draw the whole "
            "curve with mechanical/X-1203. A point close to a pure component gives poor constants."
        ),
        "formulas_latex": [
            r"\gamma_1 = \frac{y_1 P}{x_1 p_1}, \quad \gamma_2 = \frac{(1 - y_1) P}{(1 - x_1) p_2}, \quad y_1 = x_1 \ \text{at an azeotrope}",
            r"A_{\mathrm{L12}} = \ln \gamma_1 \left( 1 + \frac{x_2 \ln \gamma_2}{x_1 \ln \gamma_1} \right)^2, \quad A_{\mathrm{L21}} = \ln \gamma_2 \left( 1 + \frac{x_1 \ln \gamma_1}{x_2 \ln \gamma_2} \right)^2",
            r"A_{\mathrm{M12}} = \frac{(x_2 - x_1) \ln \gamma_1}{x_2^2} + \frac{2 \ln \gamma_2}{x_1}",
            r"A_{\mathrm{M21}} = \frac{(x_1 - x_2) \ln \gamma_2}{x_1^2} + \frac{2 \ln \gamma_1}{x_2}",
            r"\gamma_{1d} = e^{A_{\mathrm{L12}}}, \quad \gamma_{2d} = e^{A_{\mathrm{L21}}}",
        ],
    },
    "mechanical/X-1213": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1213-binary-azeotrope",
        "featured_case": "X-1213-V1",
        "guidance": (
            "Use this to see whether a pair has an azeotrope and how far it moves with pressure. Run it "
            "at two pressures and take the compositions to mechanical/X-2301 for pressure swing "
            "distillation."
        ),
        "formulas_latex": [
            r"\begin{gathered} \text{Margules: } \ln \gamma_1 = x_2^2 [A_{12} + 2 (A_{21} - A_{12}) x_1] \\ \ln \gamma_2 = x_1^2 [A_{21} + 2 (A_{12} - A_{21}) x_2] \end{gathered}",
            r"\begin{gathered} \text{van Laar: } \ln \gamma_1 = A_{12} \left( \frac{A_{21} x_2}{A_{12} x_1 + A_{21} x_2} \right)^2 \\ \ln \gamma_2 = A_{21} \left( \frac{A_{12} x_1}{A_{12} x_1 + A_{21} x_2} \right)^2 \end{gathered}",
            r"\begin{gathered} \text{Wilson: } s_1 = x_1 + \Lambda_{12} x_2, \quad s_2 = x_2 + \Lambda_{21} x_1 \\ \ln \gamma_1 = x_2 \left( \frac{\Lambda_{12}}{s_1} - \frac{\Lambda_{21}}{s_2} \right) - \ln s_1 \\ \ln \gamma_2 = -x_1 \left( \frac{\Lambda_{12}}{s_1} - \frac{\Lambda_{21}}{s_2} \right) - \ln s_2 \end{gathered}",
            r"\log p_i = A_i - \frac{B_i}{T + C_i}",
            r"\alpha(x_1) = \frac{\gamma_1 p_1}{\gamma_2 p_2}, \quad \alpha_0 = \alpha(0), \quad \alpha_1 = \alpha(1)",
            r"\alpha(x_a) = 1",
            r"P_a = \gamma_1(x_a)\, p_1(t_a) = \gamma_2(x_a)\, p_2(t_a)",
            r"\Delta t_a = t_a - \min(t_1, t_2) \ \text{or} \ t_a - \max(t_1, t_2) \ \text{at } P_a",
        ],
    },
    "mechanical/X-1401": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1401-bubble-dew-point",
        "featured_case": "X-1401-V1",
        "guidance": (
            "Use this for the temperature in a reboiler or condenser and for the pressure of a drum. "
            "Between bubble and dew point the mixture is in two phases; mechanical/S-2303 sizes a drum for them."
        ),
        "formulas_latex": [
            r"\log p_i = A_i - \frac{B_i}{T + C_i}, \quad K_i = \frac{\gamma_i p_i}{P}",
            r"\text{bubble point: } \sum z_i K_i(t_b) = 1, \quad y_i = z_i K_i(t_b)",
            r"\text{dew point: } \sum \frac{z_i}{K_i(t_d)} = 1, \quad x_i = \frac{z_i}{K_i(t_d)}",
            r"P_b = \sum z_i \gamma_i p_i, \quad P_d = \frac{1}{\sum z_i / (\gamma_i p_i)}",
            r"\Delta t_g = t_d - t_b",
        ],
    },
    "mechanical/X-1502": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1502-henry-gas-solubility",
        "featured_case": "X-1502-V1",
        "guidance": (
            "Use this for oxygen, carbon dioxide and other gases that dissolve little. The slope goes "
            "into the absorption calculations such as mechanical/X-5007, the dimensionless constant into "
            "mechanical/X-6303."
        ),
        "formulas_latex": [
            r"H_c = H_0 \exp \left[ C_H \left( \frac{1}{T} - \frac{1}{T_0} \right) \right]",
            r"p_g = y (P - p_w), \quad p_w \ \text{the vapour pressure of water, or 0 for dry gas}",
            r"c = H_c p_g, \quad \rho_g = c M",
            r"K_x = \frac{c_w}{H_c}, \quad c_w = 55345\ \text{mol/m}^3",
            r"H_d = \frac{1}{H_c R T}",
            r"x = \frac{p_g}{K_x}, \quad m = \frac{K_x}{P}",
        ],
    },
    "mechanical/X-2005": {
        "group": "distillation-methods",
        "slug": "x-2005-live-steam-stages",
        "featured_case": "X-2005-V1",
        "guidance": (
            "Use this for aqueous mixtures whose light component goes over the top, when steam is blown "
            "in instead of a reboiler. The bottoms are thinned by the steam, so a little light component "
            "more is lost."
        ),
        "formulas_latex": [
            r"y = \frac{\alpha x}{1 + (\alpha - 1) x}, \quad x = \frac{y}{\alpha - (\alpha - 1) y}",
            r"q x_p + (1 - q) y_p = x_F, \quad y_p = y(x_p), \quad R_{\min} = \frac{x_D - y_p}{y_p - x_p}",
            r"R_u = R \ \text{or} \ f_R R_{\min}",
            r"d_F = \frac{x_F - q x_B}{x_D + R_u x_B}",
            r"b_F = R_u d_F + q, \quad s_F = (R_u + 1) d_F - (1 - q)",
            r"\text{above the feed: } y_{n+1} = \frac{R_u x_n + x_D}{R_u + 1}",
            r"\text{below the feed: } y_{n+1} = \frac{b_F (x_n - x_B)}{s_F}",
            r"\begin{gathered} y_1 = x_D, \quad \text{steps until } x_N \le x_B \\ \text{feed on the stage } n_F \ \text{where the lines cross} \end{gathered}",
            r"\varphi = \frac{d_F x_D}{x_F}",
        ],
    },
    "mechanical/X-2012": {
        "group": "distillation-methods",
        "slug": "x-2012-column-rating",
        "featured_case": "X-2012-V1",
        "guidance": (
            "Use this for a column that exists: it shows what comes out when reflux, feed place or "
            "withdrawal change. Take the theoretical stages, thus trays times efficiency, from a test or "
            "from mechanical/S-4010."
        ),
        "formulas_latex": [
            r"y = \frac{\alpha x}{1 + (\alpha - 1) x}, \quad x = \frac{y}{\alpha - (\alpha - 1) y}",
            r"x_B = \frac{x_F - d_F x_D}{1 - d_F}",
            r"y_1 = x_D, \quad y_{n+1} = \frac{R x_n + x_D}{R + 1} \quad \text{for } n < n_F",
            r"\begin{gathered} y_{n+1} = \frac{(R d_F + q) x_n - (1 - d_F) x_B}{v_F} \quad \text{for } n \ge n_F \\ v_F = (R + 1) d_F - (1 - q) \end{gathered}",
            r"x_D \ \text{so that} \ x_N = x_B",
            r"\varphi_L = \frac{d_F x_D}{x_F}, \quad \varphi_H = \frac{(1 - d_F)(1 - x_B)}{1 - x_F}",
            r"x_{\mathrm{Dm}} = \min \left( 1, \frac{x_F}{d_F} \right)",
        ],
    },
    "mechanical/X-2101": {
        "group": "distillation-methods",
        "slug": "x-2101-hengstebeck-component-split",
        "featured_case": "X-2101-V1",
        "guidance": (
            "Use this first for a feed with several components: it gives the amounts of top and bottom "
            "product for the boiling points, the reflux and the diameter. Fix the two components between "
            "which the cut is to lie."
        ),
        "formulas_latex": [
            r"r_L = \frac{\varphi_L}{1 - \varphi_L}, \quad r_H = \frac{1 - \varphi_H}{\varphi_H}",
            r"N_{\min} = \frac{\ln (r_L / r_H)}{\ln (\alpha_L / \alpha_H)}",
            r"\frac{d_i}{b_i} = r_H \left( \frac{\alpha_i}{\alpha_H} \right)^{N_{\min}}",
            r"d_i = \frac{f_i (d_i / b_i)}{1 + d_i / b_i}, \quad b_i = f_i - d_i",
            r"D = \sum d_i, \quad B_t = \sum b_i",
            r"x_{\mathrm{DL}} = \frac{d_L}{D}, \quad x_{\mathrm{DH}} = \frac{d_H}{D}, \quad x_{\mathrm{BL}} = \frac{b_L}{B_t}, \quad x_{\mathrm{BH}} = \frac{b_H}{B_t}",
        ],
    },
    "mechanical/X-2211": {
        "group": "distillation-methods",
        "slug": "x-2211-solvent-swap",
        "featured_case": "X-2211-V1",
        "guidance": (
            "Use this in batch plants when a solvent is to be replaced by another in the same vessel. "
            "Boil down first as far as the stirrer allows: the amount needed goes with the level."
        ),
        "formulas_latex": [
            r"r_V = \left( 1 - \frac{1}{\alpha} \right) (\varphi_0 - \varphi_e) + \frac{\ln (\varphi_0 / \varphi_e)}{\alpha}",
            r"V_n = r_V V, \quad m_n = V_n \rho",
            r"\varphi_e = \varphi_1, \ \text{or the root of the first equation for } r_V = \frac{V_f}{V}",
            r"\varphi_r = 1 - \frac{\varphi_e}{\varphi_0}, \quad \varphi_d = \frac{\varphi_0 - \varphi_e}{r_V}",
        ],
    },
    "mechanical/X-2301": {
        "group": "distillation-methods",
        "slug": "x-2301-pressure-swing",
        "featured_case": "X-2301-V1",
        "guidance": (
            "Use this to judge whether two columns at two pressures can split an azeotrope: the recycle "
            "should stay a small multiple of the feed. The compositions at both pressures come from data "
            "or from mechanical/X-1213."
        ),
        "formulas_latex": [
            r"x_h = \max (x_{\mathrm{a1}}, x_{\mathrm{a2}}) - \delta, \quad x_l = \min (x_{\mathrm{a1}}, x_{\mathrm{a2}}) + \delta",
            r"P_A = \frac{F (x_F - x_B)}{x_A - x_B}, \quad P_B = F - P_A",
            r"\text{feed to the upper column: } S_h = \frac{P_A (x_A - x_l)}{x_h - x_l}, \quad S_l = \frac{P_A (x_A - x_h)}{x_h - x_l}",
            r"\text{feed to the lower column: } S_h = \frac{P_B (x_l - x_B)}{x_h - x_l}, \quad S_l = \frac{P_B (x_h - x_B)}{x_h - x_l}",
            r"r_S = \frac{S_h + S_l}{F} \ \text{for the feed that gives the smaller sum}",
        ],
    },
    "mechanical/X-2307": {
        "group": "distillation-methods",
        "slug": "x-2307-steam-distillation",
        "featured_case": "X-2307-V1",
        "guidance": (
            "Use this for high boilers that would decompose at their own boiling point, such as essential "
            "oils and fatty acids. Vacuum or superheated steam lowers the steam needed per kilogram of "
            "product."
        ),
        "formulas_latex": [
            r"\log p = A - \frac{B}{T + C}, \quad p_o = E x\, p(t_s)",
            r"\text{with liquid water: } p_w(t_s) + p_o = P",
            r"\text{without liquid water: } t_s = t",
            r"y = \frac{p_o}{P}",
            r"r_s = \frac{18.015 (P - p_o)}{p_o M}, \quad m_s = r_s m",
        ],
    },
    "mechanical/X-3301": {
        "group": "tray-columns",
        "slug": "x-3301-sieve-hole-pattern",
        "featured_case": "X-3301-V1",
        "guidance": (
            "Use this to turn an open area into a pitch for the drawing, or the reverse. The velocity in "
            "the holes decides on pressure drop and weeping: mechanical/S-4004 and mechanical/S-4005."
        ),
        "formulas_latex": [
            r"\text{triangular: } \varphi_h = \frac{\pi}{2 \sqrt{3}} \left( \frac{d_h}{p_u} \right)^2",
            r"\text{square: } \varphi_h = \frac{\pi}{4} \left( \frac{d_h}{p_u} \right)^2",
            r"p_u = p_h, \ \text{or from} \ \varphi_h = \varphi",
            r"A_h = \varphi_h A_p, \quad n_h = \frac{A_h}{\pi d_h^2 / 4}",
            r"r_p = \frac{p_u}{d_h}, \quad b_l = p_u - d_h, \quad u_h = \frac{V}{A_h}",
        ],
    },
    "mechanical/X-3302": {
        "group": "tray-columns",
        "slug": "x-3302-tray-layout",
        "featured_case": "X-3302-V1",
        "guidance": (
            "Use this once the diameter is fixed, to get the areas and the weir for the hydraulic checks "
            "such as mechanical/S-4003. If the weir load is too high take two passes."
        ),
        "formulas_latex": [
            r"A_c = \frac{\pi D^2}{4}",
            r"f_s = \frac{\theta - \sin \theta}{2 \pi}, \quad l_w = D \sin \frac{\theta}{2}, \quad w_d = \frac{D}{2} \left( 1 - \cos \frac{\theta}{2} \right)",
            r"\text{one pass: } f_u = f_s, \quad \text{two passes: } f_u = 2 f_s",
            r"A_d = f_u A_c, \quad A_n = A_c - A_d, \quad A_a = A_c - 2 A_d",
            r"f_u = \frac{2}{\pi} \left( \arcsin c + c \sqrt{1 - c^2} \right), \quad w_c = c D, \quad l_c = D \sqrt{1 - c^2}",
            r"\text{one pass: } l_p = D - 2 w_d, \quad \text{two passes: } l_p = \frac{D}{2} - \frac{w_c}{2} - w_d",
            r"q_w = \frac{L}{l_w} \ \text{or} \ \frac{L}{2 l_w}, \quad q_c = \frac{L}{2 l_c}",
        ],
    },
    "mechanical/X-4202": {
        "group": "packed-columns",
        "slug": "x-4202-spray-nozzle-layout",
        "featured_case": "X-4202-V1",
        "guidance": (
            "Use this for spray headers above a packing and for the levels of a spray tower. Then check "
            "the pressure of the nozzles and keep the circles away from the wall."
        ),
        "formulas_latex": [
            r"d_c = 2 h \tan \frac{\theta}{2}",
            r"n = \left\lceil f_c \frac{D^2}{d_c^2} \right\rceil",
            r"f_u = \frac{n_u d_c^2}{D^2}, \quad n_u = n_g \ \text{or} \ n",
            r"h_n = \frac{D \sqrt{f_c / n_u}}{2 \tan (\theta / 2)}",
            r"L_1 = \frac{L}{n_u}, \quad u_L = \frac{4 L}{\pi D^2}",
        ],
    },
    "mechanical/X-4208": {
        "group": "packed-columns",
        "slug": "x-4208-packing-weight",
        "featured_case": "X-4208-V1",
        "guidance": (
            "Use this for the order of a packing and for the load on its support. Design the support for "
            "the flooded bed, and hold the bed down if the gas can lift it."
        ),
        "formulas_latex": [
            r"V_b = \frac{\pi D^2 Z}{4}, \quad V_o = V_b (1 + s), \quad n_p = V_o n_v",
            r"m_d = \rho_b V_b, \quad m_o = m_d + h_L \rho_L V_b, \quad m_f = m_d + \varepsilon \rho_L V_b",
            r"q_o = g Z (\rho_b + h_L \rho_L), \quad q_f = g Z (\rho_b + \varepsilon \rho_L)",
            r"x_l = \frac{\Delta p}{q_o}, \quad g = 9.80665\ \text{m/s}^2",
        ],
    },
    "mechanical/X-5007": {
        "group": "absorption-stripping",
        "slug": "x-5007-absorber-stripper-loop",
        "featured_case": "X-5007-V1",
        "guidance": (
            "Use this for the first balance of a plant whose solvent goes round. A cleaner lean solvent "
            "lowers the height of the absorber but costs stripping gas or steam: try several values of "
            "the lean content."
        ),
        "formulas_latex": [
            r"L = A m_A G, \quad L_{\min} = \frac{G (Y_1 - Y_2)}{Y_1 / m_A - X_2}",
            r"X_1 = X_2 + \frac{G (Y_1 - Y_2)}{L}, \quad n_A = G (Y_1 - Y_2), \quad X_m = \frac{Y_2}{m_A}",
            r"N_A = \frac{\ln \left[ \frac{Y_1 - m_A X_2}{Y_2 - m_A X_2} \left( 1 - \frac{1}{A} \right) + \frac{1}{A} \right]}{\ln A}",
            r"G_S = \frac{S L}{m_S}, \quad G_m = \frac{L (X_1 - X_2)}{m_S X_1}, \quad Y_S = \frac{n_A}{G_S}",
            r"N_S = \frac{\ln \left[ \frac{X_1}{X_2} \left( 1 - \frac{1}{S} \right) + \frac{1}{S} \right]}{\ln S}",
            r"\text{for a factor of 1: } N = \frac{Y_1 - Y_2}{Y_2 - m_A X_2} \ \text{or} \ \frac{X_1 - X_2}{X_2}",
        ],
    },
    "mechanical/X-5102": {
        "group": "absorption-stripping",
        "slug": "x-5102-mass-transfer-coefficient-units",
        "featured_case": "X-5102-V1",
        "guidance": (
            "Use this when a correlation gives a coefficient in one form and the design needs another. "
            "For a gas that passes a resting gas at high content take the drift factor into account."
        ),
        "formulas_latex": [
            r"c_G = \frac{P}{R T}",
            r"\text{gas film: } k_y = k_c c_G = k_G P",
            r"\text{liquid film: } k_x = k_L c_L",
            r"f_D = \frac{1}{y_b - y_i} \ln \frac{1 - y_i}{1 - y_b}, \quad f_D = \frac{1}{1 - y_b} \ \text{for } y_i = y_b",
            r"k_{\mathrm{y0}} = \frac{k_y}{f_D}",
        ],
    },
    "mechanical/X-5110": {
        "group": "absorption-stripping",
        "slug": "x-5110-hog-from-test",
        "featured_case": "X-5110-V1",
        "guidance": (
            "Use this for a test column or a plant in operation, to carry the measured height of a "
            "transfer unit over to a design. The check of the balance shows whether the samples can be "
            "trusted."
        ),
        "formulas_latex": [
            r"x_{1b} = x_2 + \frac{G (y_1 - y_2)}{L}",
            r"\Delta y_1 = y_1 - m x_{1b}, \quad \Delta y_2 = y_2 - m x_2, \quad \Delta y_m = \frac{\Delta y_1 - \Delta y_2}{\ln (\Delta y_1 / \Delta y_2)}",
            r"N_{\mathrm{OG}} = \frac{y_1 - y_2}{\Delta y_m}, \quad H_{\mathrm{OG}} = \frac{Z}{N_{\mathrm{OG}}}, \quad H_{\mathrm{OL}} = A H_{\mathrm{OG}}",
            r"A = \frac{L}{m G}, \quad K_{\mathrm{ya}} = \frac{4 G}{\pi D^2 H_{\mathrm{OG}}}, \quad K_{\mathrm{Ga}} = \frac{K_{\mathrm{ya}}}{P}",
            r"e_b = \frac{L (x_1 - x_2)}{G (y_1 - y_2)} - 1",
        ],
    },
    "mechanical/X-5203": {
        "group": "absorption-stripping",
        "slug": "x-5203-enhancement-factor",
        "featured_case": "X-5203-V1",
        "guidance": (
            "Use this to see whether a reaction in the liquid speeds up the absorption and whether area, "
            "volume or reactant decides. Then multiply the physical liquid film coefficient by the "
            "factor."
        ),
        "formulas_latex": [
            r"\mathrm{Ha} = \frac{\sqrt{k_2 c_B D_A}}{k_L}",
            r"E_i = 1 + \frac{D_B c_B}{\nu D_A c_A}",
            r"x_B = \frac{E_i - E}{E_i - 1}",
            r"E = \frac{Ha \sqrt{x_B}}{\tanh (\mathrm{Ha} \sqrt{x_B})}",
            r"E_1 = \frac{Ha}{\tanh \mathrm{Ha}}",
            r"N_A = E k_L c_A, \quad r_V = N_A a, \quad \delta = \frac{D_A}{k_L}",
        ],
    },
    "mechanical/X-6001": {
        "group": "gas-treating",
        "slug": "x-6001-amine-circulation",
        "featured_case": "X-6001-V1",
        "guidance": (
            "Use this for the first size of an amine unit for natural gas, biogas or flue gas. Check the "
            "rich loading against the equilibrium, then take the flow to mechanical/X-6003 for the heat."
        ),
        "formulas_latex": [
            r"n_A = \frac{G (y_1 - y_2)}{1 - y_2}",
            r"n_S = \frac{n_A}{\alpha_R - \alpha_L}",
            r"m_S = \frac{n_S M_A}{w_A}, \quad V_S = \frac{m_S}{\rho}, \quad v_S = \frac{V_S}{n_A}",
            r"\varphi = \frac{n_A}{G y_1}",
            r"\Delta t = \frac{n_A h_A}{m_S c_p}",
        ],
    },
    "mechanical/X-6003": {
        "group": "gas-treating",
        "slug": "x-6003-amine-reboiler-duty",
        "featured_case": "X-6003-V1",
        "guidance": (
            "Use this after mechanical/X-6001 to see where the heat goes. A better exchanger between rich "
            "and lean solution cuts the sensible part, a stronger solution the flow."
        ),
        "formulas_latex": [
            r"Q = Q_A + Q_S + Q_W",
            r"Q_A = n_A h_A, \quad Q_S = m_S c_p (t_R - t_F)",
            r"Q_W = 18.015\, n_A R\, [h_v(t_T) + 4.19 (t_T - t_W)]",
            r"Q_K = Q_W",
            r"q = \frac{Q}{n_A M}, \quad m_H = \frac{Q}{h_S}",
        ],
    },
    "mechanical/X-6303": {
        "group": "gas-treating",
        "slug": "x-6303-air-stripping-water",
        "featured_case": "X-6303-V1",
        "guidance": (
            "Use this for solvents, ammonia and other volatile substances in water. Multiply the transfer "
            "units by the height of one, from a test or a maker, to get the packing. Ammonia needs a high "
            "pH first."
        ),
        "formulas_latex": [
            r"r_{\min} = \frac{c_1 - c_2}{H c_1}, \quad S_{\min} = H r_{\min}",
            r"r = \frac{G}{L} \ \text{or} \ \frac{S}{H}, \quad S_u = H r, \quad G_u = r L",
            r"N = \frac{\ln \left[ \frac{c_1}{c_2} \left( 1 - \frac{1}{S_u} \right) + \frac{1}{S_u} \right]}{\ln S_u}",
            r"N_{\mathrm{OL}} = \frac{S_u}{S_u - 1} \ln \left[ \frac{c_1}{c_2} \left( 1 - \frac{1}{S_u} \right) + \frac{1}{S_u} \right]",
            r"\text{for } S_u = 1: \ N = N_{\mathrm{OL}} = \frac{c_1}{c_2} - 1",
            r"c_G = \frac{c_1 - c_2}{r}, \quad m = L (c_1 - c_2)",
        ],
    },
    "mechanical/X-7101": {
        "group": "column-energy",
        "slug": "x-7101-least-separation-work",
        "featured_case": "X-7101-V1",
        "guidance": (
            "Use this to compare a column with the least work that nature asks for, and to rank ideas "
            "such as a heat pump, side reboilers or a better sequence. The lost work shows how much could "
            "be won at most."
        ),
        "formulas_latex": [
            r"n_1 = \sum d_i, \quad n_2 = \sum (f_i - d_i), \quad n_F = \sum f_i",
            r"W_m = R T_0 \left[ \sum d_i \ln \frac{d_i}{n_1} + \sum (f_i - d_i) \ln \frac{f_i - d_i}{n_2} - \sum f_i \ln \frac{f_i}{n_F} \right]",
            r"w_m = \frac{W_m}{n_F}",
            r"W_s = Q_R \left( 1 - \frac{T_0}{T_R} \right) - Q_C \left( 1 - \frac{T_0}{T_C} \right)",
            r"\eta = \frac{W_m}{W_s}, \quad W_l = W_s - W_m",
        ],
    },
    "mechanical/X-7301": {
        "group": "column-energy",
        "slug": "x-7301-total-reflux-test",
        "featured_case": "X-7301-V1",
        "guidance": (
            "Use this to evaluate a test of a packing or tray at total reflux, or the state of a column "
            "in operation without feed. Choose a pair with a small relative volatility, so that both "
            "samples stay easy to analyse."
        ),
        "formulas_latex": [
            r"\alpha_m = \sqrt{\alpha_D \alpha_B}",
            r"N = \frac{\ln \dfrac{x_D (1 - x_B)}{x_B (1 - x_D)}}{\ln \alpha_m}",
            r"N_c = N - 1 \ \text{with the reboiler as a stage, else } N_c = N",
            r"H_e = \frac{Z}{N_c}, \quad n_m = \frac{N_c}{Z}",
            r"E_o = \frac{N_c}{N_t}",
            r"e_\alpha = \frac{\ln \alpha_m}{\ln (1.01 \alpha_m)} - 1",
        ],
    },
    "mechanical/X-1403": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1403-isothermal-flash",
        "featured_case": "X-1403-V1",
        "guidance": (
            "Use this for a drum behind a heater or a partial condenser, when temperature and pressure "
            "are known. Bubble and dew point in the result show how far the state lies inside the two "
            "phases. The drum itself is sized with mechanical/S-2303."
        ),
        "formulas_latex": [
            r"\log p_i = A_i - \frac{B_i}{T + C_i}, \quad K_i = \frac{\gamma_i p_i}{P}",
            r"\sum \frac{z_i (K_i - 1)}{1 + \psi (K_i - 1)} = 0",
            r"x_i = \frac{z_i}{1 + \psi (K_i - 1)}, \quad y_i = K_i x_i",
            r"V = \psi F, \quad L = F - V",
            r"\text{bubble point: } \sum z_i K_i(t_b) = 1, \quad \text{dew point: } \sum \frac{z_i}{K_i(t_d)} = 1",
        ],
    },
    "mechanical/X-1404": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1404-adiabatic-flash",
        "featured_case": "X-1404-V1",
        "guidance": (
            "Use this for a hot liquid behind a control valve or on its way into a vacuum column. The "
            "feed pressure in the result tells how high the pressure ahead of the valve must be to keep "
            "the line free of vapour."
        ),
        "formulas_latex": [
            r"\log p_i = A_i - \frac{B_i}{T + C_i}, \quad K_i = \frac{\gamma_i p_i}{P}",
            r"\sum \frac{z_i (K_i - 1)}{1 + \psi (K_i - 1)} = 0",
            r"x_i = \frac{z_i}{1 + \psi (K_i - 1)}, \quad y_i = K_i x_i",
            r"\sum z_i c_i (t_F - t) = \psi \sum y_i H_i",
            r"\Delta t = t_F - t, \quad P_F = \sum z_i \gamma_i p_i(t_F)",
            r"V = \psi F, \quad L = F - V",
        ],
    },
    "mechanical/X-1410": {
        "group": "distillation-methods",
        "slug": "x-1410-feed-q-value",
        "featured_case": "X-1410-V1",
        "guidance": (
            "Use this before mechanical/S-4012 or mechanical/X-7001, which both ask for q. Cold feed "
            "gives more than 1 and condenses vapour on the feed stage; that costs heat in the reboiler."
        ),
        "formulas_latex": [
            r"t_F \le t_b: \ q = 1 + \frac{c_L (t_b - t_F)}{H_v}",
            r"\text{two phases: } q = 1 - \psi",
            r"t_F \ge t_d: \ q = -\frac{c_V (t_F - t_d)}{H_v}",
            r"s_q = \frac{q}{q - 1}",
            r"\Delta L = q F, \quad \Delta V = (1 - q) F",
            r"Q_b = F (q - 1) H_v",
        ],
    },
    "mechanical/X-2001": {
        "group": "distillation-methods",
        "slug": "x-2001-column-balance",
        "featured_case": "X-2001-V1",
        "guidance": (
            "Use this at the start of every column: it turns data in kilograms and mass fractions into "
            "the moles that all stage methods need. Go on with mechanical/S-4012 for the stages and "
            "mechanical/X-7001 for the heat."
        ),
        "formulas_latex": [
            r"x = \frac{w / M_1}{w / M_1 + (1 - w) / M_2} \ \text{for shares of the mass}",
            r"\frac{D}{F} = \frac{x_F - x_B}{x_D - x_B} \ \text{or} \ \frac{D}{F} = \frac{\varphi x_F}{x_D}",
            r"B = F - D, \quad x_B = \frac{F x_F - D x_D}{B}",
            r"m = n [x M_1 + (1 - x) M_2]",
            r"\varphi_1 = \frac{D x_D}{F x_F}, \quad \varphi_2 = \frac{B (1 - x_B)}{F (1 - x_F)}",
            r"L_1 = R D, \quad V_1 = (R + 1) D",
            r"L_2 = L_1 + q F, \quad V_2 = V_1 - (1 - q) F",
        ],
    },
    "mechanical/X-2201": {
        "group": "distillation-methods",
        "slug": "x-2201-rayleigh-distillation",
        "featured_case": "X-2201-V1",
        "guidance": (
            "Use this for a still pot without a column, or for the light component that is lost when a "
            "tank is boiled down. When the distillate is not pure enough, put a column on top: "
            "mechanical/X-2204."
        ),
        "formulas_latex": [
            r"\ln \frac{W_1}{W_0} = \frac{1}{\alpha - 1} \left[ \ln \frac{x_W}{x_0} + \alpha \ln \frac{1 - x_0}{1 - x_W} \right]",
            r"\delta_D = 1 - \frac{W_1}{W_0}",
            r"x_D = \frac{x_0 - (1 - \delta_D) x_W}{\delta_D}",
            r"y = \frac{\alpha x}{1 + (\alpha - 1) x}",
            r"\varphi_1 = \frac{\delta_D x_D}{x_0}",
            r"D = \delta_D W_0, \quad \tau = \frac{D}{V_b}",
        ],
    },
    "mechanical/X-2204": {
        "group": "distillation-methods",
        "slug": "x-2204-batch-constant-reflux",
        "featured_case": "X-2204-V1",
        "guidance": (
            "Use this for a batch column with a fixed setting of the reflux. Try several reflux ratios: a "
            "high one gives more pure distillate but takes more vapour and time for each mole."
        ),
        "formulas_latex": [
            r"y_1 = x_D, \quad x_n = \frac{y_n}{\alpha - (\alpha - 1) y_n}",
            r"y_{n+1} = \frac{R x_n + x_D}{R + 1}",
            r"\ln \frac{W_0}{W_1} = \int_{x_W}^{x_0} \frac{dx}{x_D(x) - x}",
            r"\delta_D = 1 - \frac{W_1}{W_0}",
            r"x_A = \frac{x_0 - (1 - \delta_D) x_W}{\delta_D}, \quad \varphi_1 = \frac{\delta_D x_A}{x_0}",
            r"V = (R + 1) D, \quad D = \delta_D W_0, \quad \tau = \frac{V}{V_b}",
        ],
    },
    "mechanical/X-2205": {
        "group": "distillation-methods",
        "slug": "x-2205-batch-constant-purity",
        "featured_case": "X-2205-V1",
        "guidance": (
            "Use this when each drop of distillate has to meet the purity, so that the reflux is raised "
            "step by step. Compare the vapour with mechanical/X-2204; near the end the reflux climbs "
            "steeply and an intermediate cut pays."
        ),
        "formulas_latex": [
            r"y_1 = x_D, \quad x_n = \frac{y_n}{\alpha - (\alpha - 1) y_n}",
            r"y_{n+1} = \frac{R x_n + x_D}{R + 1}",
            r"R_0 \ \text{for } x_W = x_0, \quad R_1 \ \text{for } x_W = x_1, \quad x_t \ \text{for } R \to \infty",
            r"\frac{D}{W_0} = \frac{x_0 - x_1}{x_D - x_1}, \quad \varphi_1 = \frac{D x_D}{W_0 x_0}",
            r"V = W_0 (x_D - x_0) \int_{x_1}^{x_0} \frac{R(x) + 1}{(x_D - x)^2}\, dx",
            r"R_m = \frac{V}{D} - 1, \quad \tau = \frac{V}{V_b}",
        ],
    },
    "mechanical/X-2407": {
        "group": "distillation-methods",
        "slug": "x-2407-molecular-distillation",
        "featured_case": "X-2407-V1",
        "guidance": (
            "Use this for substances that would decompose in any column, such as vitamins and heavy oils. "
            "It tells whether the gap is short enough for the pressure and gives the upper limit of the "
            "evaporation."
        ),
        "formulas_latex": [
            r"T = t + 273.15\ \text{K}",
            r"\lambda = \frac{k_B T}{\sqrt{2} \pi \sigma^2 P}, \quad k_B = 1.380649 \cdot 10^{-23}\ \text{J/K}",
            r"r_\lambda = \frac{\lambda}{s}, \quad P_s = \frac{P \lambda}{s}",
            r"j_m = p_s \sqrt{\frac{M}{2 \pi R T}}",
            r"j = E j_m, \quad m_E = j A",
        ],
    },
    "mechanical/X-3108": {
        "group": "tray-columns",
        "slug": "x-3108-downcomer-clearance",
        "featured_case": "X-3108-V1",
        "guidance": (
            "Use this after mechanical/X-3302 has given the chord of the downcomer. Keep the gap below "
            "the weir, so that liquid seals it, and take its head to the downcomer backup in "
            "mechanical/S-4003."
        ),
        "formulas_latex": [
            r"A_g = l_a h_g, \quad u_g = \frac{L}{A_g}",
            r"h_g = h_a \ \text{or} \ \frac{L}{l_a u_a} \ \text{or} \ \frac{L}{l_a C_d \sqrt{2 g h_m}}",
            r"h_d = \frac{u_g^2}{2 g C_d^2}",
            r"h_s = h_w - h_g",
        ],
    },
    "mechanical/X-3208": {
        "group": "tray-columns",
        "slug": "x-3208-murphree-from-samples",
        "featured_case": "X-3208-V1",
        "guidance": (
            "Use this when samples were taken around one tray. For a whole column at total reflux "
            "mechanical/X-7301 needs only top and bottom, and mechanical/S-4010 predicts the efficiency "
            "without a test."
        ),
        "formulas_latex": [
            r"y_e = \frac{\alpha x_o}{1 + (\alpha - 1) x_o} \ \text{or} \ m x_o",
            r"x_e = \frac{y_o}{\alpha - (\alpha - 1) y_o} \ \text{or} \ \frac{y_o}{m}",
            r"E_V = \frac{y_o - y_i}{y_e - y_i}",
            r"E_L = \frac{x_i - x_o}{x_i - x_e}",
            r"S = r_V \frac{dy_e}{dx_o}",
            r"E_o = \frac{\ln [1 + E_V (S - 1)]}{\ln S}, \quad E_o = E_V \ \text{for } S = 1",
        ],
    },
    "mechanical/X-5005": {
        "group": "absorption-stripping",
        "slug": "x-5005-absorber-recirculation",
        "featured_case": "X-5005-V1",
        "guidance": (
            "Use this for scrubbers whose fresh liquid is too little to wet the packing. For a gas that "
            "dissolves easily or reacts, recirculation costs little height; for others it soon makes the "
            "outlet value impossible."
        ),
        "formulas_latex": [
            r"x_1 = x_0 + \frac{G (y_1 - y_2)}{L_0}",
            r"L = L_0 (1 + r), \quad x_2 = \frac{x_0 + r x_1}{1 + r}",
            r"A = \frac{L}{m G}",
            r"N_r = \frac{1}{1 - 1/A} \ln \left[ \frac{y_1 - m x_2}{y_2 - m x_2} \left( 1 - \frac{1}{A} \right) + \frac{1}{A} \right]",
            r"N_0 = N_r \ \text{for } r = 0, \quad r_N = \frac{N_r}{N_0}",
            r"r_m = \frac{y_2 / m - x_0}{x_1 - y_2 / m} \ \text{for } x_1 > \frac{y_2}{m}",
        ],
    },
    "mechanical/X-5010": {
        "group": "absorption-stripping",
        "slug": "x-5010-solvent-loss",
        "featured_case": "X-5010-V1",
        "guidance": (
            "Use this for the make-up of an absorber and for the emission from a vent. If the loss is "
            "high, compare a colder top, a cooler behind the column and a short section washed with "
            "water."
        ),
        "formulas_latex": [
            r"y = \frac{E x p_s}{P}",
            r"m_v = G M \left( \frac{y}{1 - y} - \frac{y_0}{1 - y_0} \right)",
            r"m_L = m_v + m_e, \quad m_a = \frac{m_L \tau}{1000}",
            r"\rho_v = \frac{y P M}{R T}",
            r"y_c = \min \left( y, \frac{p_c}{P} \right), \quad m_c = G M \left( \frac{y}{1 - y} - \frac{y_c}{1 - y_c} \right)",
        ],
    },
    "mechanical/X-6004": {
        "group": "gas-treating",
        "slug": "x-6004-lean-rich-exchanger",
        "featured_case": "X-6004-V1",
        "guidance": (
            "Use this between mechanical/X-6001 and mechanical/X-6003: the temperature of the rich "
            "solution behind the exchanger is the feed temperature of the regenerator. A smaller approach "
            "saves steam and costs area."
        ),
        "formulas_latex": [
            r"C_L = m_L c_L, \quad C_R = m_R c_R",
            r"Q = C_L (t_{\mathrm{L1}} - t_{\mathrm{R1}} - \Delta t_c) \ \text{or} \ C_R (t_{\mathrm{L1}} - t_{\mathrm{R1}} - \Delta t_h)",
            r"t_{\mathrm{L2}} = t_{\mathrm{L1}} - \frac{Q}{C_L}, \quad t_{\mathrm{R2}} = t_{\mathrm{R1}} + \frac{Q}{C_R}",
            r"\begin{gathered} \Delta t_m = \frac{\Delta t_1 - \Delta t_2}{\ln (\Delta t_1 / \Delta t_2)} \\ \Delta t_1 = t_{\mathrm{L1}} - t_{\mathrm{R2}}, \quad \Delta t_2 = t_{\mathrm{L2}} - t_{\mathrm{R1}} \end{gathered}",
            r"U\!A = \frac{Q}{\Delta t_m}, \quad A = \frac{U\!A}{U}",
            r"\varepsilon = \frac{Q}{\min (C_L, C_R) (t_{\mathrm{L1}} - t_{\mathrm{R1}})}, \quad Q_C = C_L (t_{\mathrm{L2}} - t_A)",
        ],
    },
    "mechanical/X-6107": {
        "group": "gas-treating",
        "slug": "x-6107-flue-gas-saturation",
        "featured_case": "X-6107-V1",
        "guidance": (
            "Use this for the make-up water and the diameter of a quench or wet scrubber: the gas behind "
            "it is colder and smaller, but wetter. Take the composition and the heat capacity from the "
            "combustion calculation."
        ),
        "formulas_latex": [
            r"n_1 = \frac{G y_1}{1 - y_1}, \quad y_2 = \frac{p_w(t_s)}{P}, \quad n_2 = \frac{G y_2}{1 - y_2}",
            r"Q_G = (G c_G + n_1 c_W)(t_1 - t_s)",
            r"Q_G + Q_x = 18.015 (n_2 - n_1) [h_v(t_s) + 4.19 (t_s - t_W)]",
            r"m_E = 18.015 (n_2 - n_1)",
            r"V_1 = \frac{(G + n_1) R T_1}{P}, \quad V_2 = \frac{(G + n_2) R T_s}{P}",
        ],
    },
    "mechanical/X-7001": {
        "group": "column-energy",
        "slug": "x-7001-column-heat-duties",
        "featured_case": "X-7001-V1",
        "guidance": (
            "Use this once reflux and products are fixed, for example with mechanical/X-2001 and "
            "mechanical/S-4012. The reboiler duty goes up in proportion to R + 1: compare several reflux "
            "ratios before you size exchangers."
        ),
        "formulas_latex": [
            r"R_i = R \left( 1 + \frac{c_D \Delta t_u}{H_D} \right)",
            r"V_1 = (R_i + 1) D, \quad V_2 = V_1 - (1 - q) F",
            r"\begin{gathered} \text{total: } Q_C = V_1 H_D + D c_D \Delta t_u \\ \text{partial: } Q_C = (V_1 - D) H_D \end{gathered}",
            r"Q_R = V_2 H_B",
            r"m_W = \frac{Q_C}{4.19\, \Delta t_W}, \quad m_S = \frac{Q_R}{h_S}",
            r"q_D = \frac{Q_R}{D}",
        ],
    },
    "mechanical/X-7002": {
        "group": "column-energy",
        "slug": "x-7002-pressure-from-coolant",
        "featured_case": "X-7002-V1",
        "guidance": (
            "Use this first when a column is laid out: the coolant fixes the lowest pressure that needs "
            "no refrigeration. Repeat it with the temperature of the bottoms to see which steam the "
            "reboiler needs."
        ),
        "formulas_latex": [
            r"t_p = t_C + \Delta t_W + \Delta t_a",
            r"\log p_i = A_i - \frac{B_i}{T + C_i}",
            r"\begin{gathered} \text{total: } P_c = \sum x_i \gamma_i p_i(t_p) \\ \text{partial: } P_c = \frac{1}{\sum y_i / [\gamma_i p_i(t_p)]} \end{gathered}",
            r"P_t = P_c + \Delta p",
            r"P_K = P_c(t_p + 0.5\ \text{K}) - P_c(t_p - 0.5\ \text{K})",
            r"\sum \frac{z_i P_c}{\gamma_i p_i(t_d)} = 1",
        ],
    },
    "mechanical/X-7103": {
        "group": "column-energy",
        "slug": "x-7103-vapor-recompression-column",
        "featured_case": "X-7103-V1",
        "guidance": (
            "Use this to see whether a heat pump is worth a closer look: compare the COP with the ratio "
            "of the prices of power and steam. Top and bottom that boil within some 20 K are the usual "
            "field."
        ),
        "formulas_latex": [
            r"t_2 = t_R + \Delta t_R, \quad p_1 = p_s(t_1), \quad p_2 = p_s(t_2), \quad \pi = \frac{p_2}{p_1}",
            r"w = \frac{R T_1}{\eta_s} \frac{\kappa}{\kappa - 1} \left[ \pi^{(\kappa - 1) / \kappa} - 1 \right]",
            r"t_K = t_1 + \frac{w (\kappa - 1)}{\kappa R}",
            r"P_m = \frac{n w}{\eta_m}",
            r"Q_H = n [H_v + w - c_L (t_2 - t_1)]",
            r"COP = \frac{Q_H}{P_m}, \quad COP_C = \frac{T_2}{T_2 - T_1}",
            r"\psi = \frac{c_L (t_2 - t_1)}{H_v}, \quad Q_Z = Q_R - Q_H",
        ],
    },
    "mechanical/X-1003": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1003-vapor-pressure-critical",
        "featured_case": "X-1003-V1",
        "guidance": (
            "Use this when a data sheet gives only critical point, acentric factor or normal boiling "
            "point. Two boiling points already make a better curve: mechanical/X-1004. Compare both "
            "values here; when they differ by more than a few percent, look for measurements."
        ),
        "formulas_latex": [
            r"T_r = \frac{T}{T_c}, \quad \tau = 1 - T_r",
            r"\ln \frac{p_L}{P_c} = f_0 + \omega f_1",
            r"f_0 = 5.92714 - \frac{6.09648}{T_r} - 1.28862 \ln T_r + 0.169347\, T_r^6",
            r"f_1 = 15.2518 - \frac{15.6875}{T_r} - 13.4721 \ln T_r + 0.43577\, T_r^6",
            r"\ln \frac{p_A}{P_c} = \frac{g_0 + \omega g_1 + \omega^2 g_2}{T_r}",
            r"g_0 = -5.97616 \tau + 1.29874 \tau^{1.5} - 0.60394 \tau^{2.5} - 1.06841 \tau^5",
            r"g_1 = -5.03365 \tau + 1.11505 \tau^{1.5} - 5.41217 \tau^{2.5} - 7.46628 \tau^5",
            r"g_2 = -0.64771 \tau + 2.41539 \tau^{1.5} - 4.26979 \tau^{2.5} + 3.25259 \tau^5",
            r"\omega = \frac{\ln (101.325\ \text{kPa} / P_c) - f_0(T_b)}{f_1(T_b)}",
        ],
    },
    "mechanical/X-1005": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1005-heat-of-vaporization",
        "featured_case": "X-1005-V1",
        "guidance": (
            "Use this for the heats that mechanical/X-7001, mechanical/X-1404 and the evaporator "
            "calculations ask for. Tables mostly give the heat at the normal boiling point; a column "
            "under vacuum or pressure works at another temperature."
        ),
        "formulas_latex": [
            r"H_v = H_0 \left( \frac{1 - T / T_c}{1 - T_0 / T_c} \right)^n",
            r"H_0 = \Delta Z\, R\, \frac{\ln (p_b / p_a)}{1 / T_a - 1 / T_b}",
            r"\frac{1}{T_0} = \frac{1}{2} \left( \frac{1}{T_a} + \frac{1}{T_b} \right)",
            r"r_H = \frac{H_v}{H_0}, \quad h_v = \frac{H_v}{M}",
        ],
    },
    "mechanical/X-1008": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1008-liquid-density",
        "featured_case": "X-1008-V1",
        "guidance": (
            "Use this to carry a density from a data sheet at 20 °C to the temperature on the trays or in "
            "the tank. The expansion coefficient tells how much a closed vessel has to leave free. For "
            "mixtures go on with mechanical/X-1101."
        ),
        "formulas_latex": [
            r"V_L = \frac{R T_c}{P_c} Z_R^{\,1 + (1 - T / T_c)^{2/7}}",
            r"\rho_L = \frac{M}{V_L}",
            r"Z_R = \left( \frac{M P_c}{R T_c \rho_1} \right)^{1 / [1 + (1 - T_1 / T_c)^{2/7}]}",
            r"\beta = -\frac{2}{7} \left( 1 - \frac{T}{T_c} \right)^{-5/7} \frac{\ln Z_R}{T_c}",
            r"\rho_C = \frac{M}{V_c V_0 (1 - \omega V_1)}, \quad \theta = 1 - T_r",
            r"V_0 = 1 - 1.52816\, \theta^{1/3} + 1.43907\, \theta^{2/3} - 0.81446\, \theta + 0.190454\, \theta^{4/3}",
            r"V_1 = \frac{-0.296123 + 0.386914\, T_r - 0.0427258\, T_r^2 - 0.0480645\, T_r^3}{T_r - 1.00001}",
        ],
    },
    "mechanical/X-1101": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1101-liquid-mixture-properties",
        "featured_case": "X-1101-V1",
        "guidance": (
            "Use this for the liquid data of tray and packing calculations, such as mechanical/S-4010 and "
            "mechanical/S-4001. When the three viscosities lie close together any of them will do; when "
            "they do not, measure."
        ),
        "formulas_latex": [
            r"x_i = \frac{w_i / M_i}{\sum w_j / M_j}, \quad M_m = \sum x_i M_i",
            r"\rho_m = \frac{1}{\sum w_i / \rho_i}, \quad V_m = \frac{M_m}{\rho_m}",
            r"\ln \mu_x = \sum x_i \ln \mu_i",
            r"\ln \mu_w = \sum w_i \ln \mu_i",
            r"\mu_3 = \left( \sum x_i\, \mu_i^{1/3} \right)^3",
            r"\nu_m = \frac{\mu_x}{\rho_m}",
        ],
    },
    "mechanical/X-1105": {
        "group": "absorption-stripping",
        "slug": "x-1105-gas-diffusivity",
        "featured_case": "X-1105-V1",
        "guidance": (
            "Use this for gas film coefficients, for evaporation with mechanical/X-5106 and wherever a "
            "Schmidt number is asked for. A measured value at another temperature is a better start than "
            "diffusion volumes."
        ),
        "formulas_latex": [
            r"D = \frac{1.0133 \cdot 10^{-7}\, T^{1.75} \sqrt{1 / M_1 + 1 / M_2}}{P \left( v_1^{1/3} + v_2^{1/3} \right)^2}",
            r"D = D_1 \left( \frac{T}{T_1} \right)^{1.75} \frac{P_1}{P}",
            r"Sc = \frac{\nu}{D}, \quad e_T = \frac{1.75}{T}",
        ],
    },
    "mechanical/X-1107": {
        "group": "absorption-stripping",
        "slug": "x-1107-liquid-diffusivity",
        "featured_case": "X-1107-V1",
        "guidance": (
            "Use this for liquid film coefficients and for the Hatta number in mechanical/X-5203 and "
            "mechanical/X-5201. The coefficient grows with temperature mostly because the solvent gets "
            "thinner."
        ),
        "formulas_latex": [
            r"D = \frac{1.173 \cdot 10^{-16} \sqrt{\varphi M_s}\, T}{\mu\, V_A^{0.6}}",
            r"D = D_1 \frac{T}{T_1} \frac{\mu_1}{\mu}",
            r"Sc = \frac{\mu}{\rho D}, \quad D_\mu = \frac{D \mu}{T}",
        ],
    },
    "mechanical/X-1201": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1201-binary-equilibrium-curve",
        "featured_case": "X-1201-V1",
        "guidance": (
            "Use this to draw the equilibrium diagram of similar substances and to get the relative "
            "volatility for mechanical/S-4011 and mechanical/S-4012. The error of the mean tells whether "
            "a constant volatility is good enough."
        ),
        "formulas_latex": [
            r"\log p_i = A_i - \frac{B_i}{T + C_i}",
            r"x\, p_1(t) + (1 - x)\, p_2(t) = P",
            r"y = \frac{x\, p_1(t)}{P}, \quad \alpha = \frac{p_1(t)}{p_2(t)}",
            r"\alpha_m = \sqrt{\alpha_1 \alpha_2}",
            r"y \approx \frac{\alpha_m x}{1 + (\alpha_m - 1) x}",
        ],
    },
    "mechanical/X-1204": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1204-nrtl-wilson-multicomponent",
        "featured_case": "X-1204-V1",
        "guidance": (
            "Use this for mixtures of three or more substances that are not ideal. Take the coefficients "
            "on to mechanical/X-1401 or mechanical/X-1403, and repeat them when the liquid changes much. "
            "For two components with Margules or van Laar constants use mechanical/X-1203."
        ),
        "formulas_latex": [
            r"\text{NRTL: } G_{\mathrm{ij}} = \exp(-\alpha_{\mathrm{ij}} \tau_{\mathrm{ij}})",
            r"\begin{gathered} C_j = \frac{\sum_m x_m \tau_{\mathrm{mj}} G_{\mathrm{mj}}}{\sum_k G_{\mathrm{kj}} x_k} \\ \ln \gamma_i = C_i + \sum_j \frac{x_j G_{\mathrm{ij}}}{\sum_k G_{\mathrm{kj}} x_k} (\tau_{\mathrm{ij}} - C_j) \end{gathered}",
            r"\begin{gathered} \text{Wilson: } s_i = \sum_j x_j \Lambda_{\mathrm{ij}} \\ \ln \gamma_i = 1 - \ln s_i - \sum_k \frac{x_k \Lambda_{\mathrm{ki}}}{s_k} \end{gathered}",
            r"g_E = \sum x_i \ln \gamma_i",
        ],
    },
    "mechanical/X-1301": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1301-peng-robinson-srk",
        "featured_case": "X-1301-V1",
        "guidance": (
            "Use this for gases under pressure, where the ideal gas law is off, and for light "
            "hydrocarbons. Fugacity coefficients of vapour and liquid give the equilibrium constants. "
            "Density of a gas from here fits into column and pipe calculations."
        ),
        "formulas_latex": [
            r"P = \frac{R T}{v - b} - \frac{a}{(v + \epsilon b)(v + \sigma b)}",
            r"\begin{gathered} a_i = \Omega_a \frac{R^2 T_{c}^2}{P_{c}} \left[ 1 + m \left( 1 - \sqrt{T / T_{c}} \right) \right]^2 \\ b_i = \Omega_b \frac{R T_{c}}{P_{c}} \end{gathered}",
            r"\begin{gathered} \text{Peng-Robinson: } \epsilon = 1 - \sqrt{2}, \ \sigma = 1 + \sqrt{2} \\ \Omega_a = 0.45724, \ \Omega_b = 0.07780 \\ m = 0.37464 + 1.54226\, \omega - 0.26992\, \omega^2 \end{gathered}",
            r"\begin{gathered} \text{Soave: } \epsilon = 0, \ \sigma = 1 \\ \Omega_a = 0.42748, \ \Omega_b = 0.08664 \\ m = 0.480 + 1.574\, \omega - 0.176\, \omega^2 \end{gathered}",
            r"a = \sum_i \sum_j z_i z_j \sqrt{a_i a_j} (1 - k_{\mathrm{ij}}), \quad b = \sum_i z_i b_i",
            r"B = \frac{b P}{R T}, \quad I = \frac{1}{\sigma - \epsilon} \ln \frac{Z + \sigma B}{Z + \epsilon B}",
            r"\begin{gathered} \ln \varphi_i = \frac{b_i}{b} (Z - 1) - \ln (Z - B) \\ - \frac{a}{b R T} \left( \frac{2 \sum_j z_j a_{\mathrm{ij}}}{a} - \frac{b_i}{b} \right) I \end{gathered}",
            r"H_r = R T (Z - 1) + \frac{T\, da/dT - a}{b} I",
            r"K_i = \frac{P_c}{P} \exp \left[ 5.37 (1 + \omega) \left( 1 - \frac{T_c}{T} \right) \right]",
        ],
    },
    "mechanical/X-1501": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1501-henry-constant-conversion",
        "featured_case": "X-1501-V1",
        "guidance": (
            "Use this first whenever a Henry constant comes from a table: a wrong definition is off by a "
            "factor of thousands. The slope m goes into mechanical/S-4107 and mechanical/S-4108, the "
            "dimensionless form into mechanical/X-6303."
        ),
        "formulas_latex": [
            r"C_v = \frac{1}{C_c}",
            r"C_x = C_v \frac{\rho_s}{M_s}",
            r"C_d = \frac{C_v}{R T}",
            r"C_b = \frac{C_c}{\rho_s}",
            r"C_m = \frac{C_x}{P}",
            r"\beta_B = C_c R \cdot 273.15\ \text{K}",
        ],
    },
    "mechanical/X-5101": {
        "group": "absorption-stripping",
        "slug": "x-5101-two-film-theory",
        "featured_case": "X-5101-V1",
        "guidance": (
            "Use this to find out which side of an absorber to improve. A soluble gas needs a better gas "
            "side; a gas that hardly dissolves needs more interface and a turbulent liquid. Heights of "
            "transfer units follow with mechanical/S-4107."
        ),
        "formulas_latex": [
            r"\frac{1}{K_y} = \frac{1}{k_y} + \frac{m}{k_x}",
            r"\frac{1}{K_x} = \frac{1}{m k_y} + \frac{1}{k_x}, \quad K_x = m K_y",
            r"s_G = \frac{K_y}{k_y}",
            r"\begin{gathered} N_A = K_y (y - m x) \\ = k_y (y - y_i) = k_x (x_i - x) \end{gathered}",
            r"k_y = \frac{K_m}{s_m}, \quad k_x = \frac{m K_m}{1 - s_m}",
            r"r_V = N_A a",
        ],
    },
    "mechanical/X-5106": {
        "group": "absorption-stripping",
        "slug": "x-5106-stagnant-film-diffusion",
        "featured_case": "X-5106-V1",
        "guidance": (
            "Use this for the loss from a narrow vessel or a vent pipe without draught and to measure a "
            "diffusion coefficient in a tube. Get the vapour pressure from mechanical/X-1001 and the "
            "diffusion coefficient from mechanical/X-1105."
        ),
        "formulas_latex": [
            r"\text{stagnant: } N_A = \frac{D P}{R T z} \ln \frac{P - p_2}{P - p_1}",
            r"\text{counterflow: } N_A = \frac{D (p_1 - p_2)}{R T z}",
            r"f_D = \frac{P}{p_m}, \quad p_m = \frac{p_1 - p_2}{\ln [(P - p_2) / (P - p_1)]}",
            r"k_p = \frac{N_A}{p_1 - p_2}, \quad m_A = N_A M",
            r"v_L = \frac{N_A M}{\rho_L}",
            r"\tau = \rho_L \frac{(z + \Delta z)^2 - z^2}{2 z M N_A}",
        ],
    },
    "mechanical/X-5201": {
        "group": "absorption-stripping",
        "slug": "x-5201-first-order-absorption",
        "featured_case": "X-5201-V1",
        "guidance": (
            "Use this before choosing the equipment: fast reactions need interface, slow ones need liquid "
            "volume. When the reactant can run short at the interface, go on with mechanical/X-5203."
        ),
        "formulas_latex": [
            r"\mathrm{Ha} = \frac{\sqrt{k_1 D}}{k_L}",
            r"\delta = \frac{D}{k_L}, \quad \beta = \frac{\varepsilon_L}{a \delta}",
            r"c_r = \frac{1}{\cosh \mathrm{Ha} + (\beta - 1) \mathrm{Ha} \sinh \mathrm{Ha}}",
            r"E = \frac{\mathrm{Ha} (\cosh \mathrm{Ha} - c_r)}{\sinh \mathrm{Ha}}",
            r"E_f = \frac{\mathrm{Ha}}{\tanh \mathrm{Ha}}",
            r"s_F = 1 - \frac{(\beta - 1) \mathrm{Ha}^2 c_r}{E}",
            r"\eta_L = \frac{E}{\beta\, \mathrm{Ha}^2}",
            r"N_A = E k_L c_i, \quad r_V = N_A a",
        ],
    },
    "mechanical/X-2004": {
        "group": "distillation-methods",
        "slug": "x-2004-multiple-feeds-side-draws",
        "featured_case": "X-2004-V1",
        "guidance": (
            "Use this when two feeds of different composition enter one column, or when a side stream "
            "leaves it. Feeding both where they fit saves vapour over mixing them first. Get the "
            "volatility from mechanical/X-1201 and the quality of a feed from mechanical/X-1410."
        ),
        "formulas_latex": [
            r"D + W = \sum F_i, \quad D x_D + W x_W = \sum F_i z_i",
            r"L_1 = R D, \quad V_1 = (R + 1) D",
            r"L \leftarrow L + q_i F_i, \quad V \leftarrow V - (1 - q_i) F_i",
            r"V y = L x + D x_D - \sum_{\text{above}} F_i z_i",
            r"y = \frac{\alpha x}{1 + (\alpha - 1) x}",
            r"R_m: \ \max_i \left( y_{\text{line}} - y_{\text{eq}} \right) = 0 \ \text{where two lines meet}",
        ],
    },
    "mechanical/X-2007": {
        "group": "distillation-methods",
        "slug": "x-2007-partial-condenser-subcooled-reflux",
        "featured_case": "X-2007-V1",
        "guidance": (
            "Use this to compare the reflux on the flow meter with the one the stages see. A strongly "
            "subcooled reflux hides a higher internal reflux: allow for it before you judge a column with "
            "mechanical/X-2012."
        ),
        "formulas_latex": [
            r"e_R = \frac{c_R (t_b - t_R)}{H_v}",
            r"R_i = R (1 + e_R), \quad s_R = \frac{R_i}{R_i + 1}",
            r"\text{total: } Q_s = (R + 1) [H_v + c_R (t_b - t_R)]",
            r"\text{partial: } Q_s = R [H_v + c_R (t_b - t_R)]",
            r"\text{partial: } x_R = \frac{x_D}{\alpha - (\alpha - 1) x_D}",
            r"y_1 = \frac{R x_R + x_D}{R + 1}",
            r"V_1 = (R + 1) D, \quad V_2 = (R_i + 1) D",
        ],
    },
    "mechanical/X-2110": {
        "group": "distillation-methods",
        "slug": "x-2110-column-sequence-vapor",
        "featured_case": "X-2110-V1",
        "guidance": (
            "Use this at the start of a design to throw out the poor orders. Rules of thumb say: lightest "
            "first, equal amounts overhead and at the bottom, the hardest cut last. The sum of vapour "
            "shows which rule wins for your feed."
        ),
        "formulas_latex": [
            r"\sum_k \frac{\alpha_k f_k}{\alpha_k - \theta} = (1 - q) \sum_k f_k, \quad \alpha_j < \theta < \alpha_i",
            r"V_c = \sum_{\text{overhead}} \frac{\alpha_k f_k}{\alpha_k - \theta}",
            r"V_o = \min_{\text{orders}} \sum V_c",
            r"D = \sum_{\text{overhead}} f_k, \quad R_c = \frac{V_c}{D} - 1",
            r"V_R = \sum_{\text{columns}} (1 + f_R R_c) D",
            r"s_V = 1 - \frac{V_o}{V_w}",
        ],
    },
    "mechanical/X-2202": {
        "group": "distillation-methods",
        "slug": "x-2202-batch-still-equilibrium-data",
        "featured_case": "X-2202-V1",
        "guidance": (
            "Use this for mixtures such as alcohols and water, whose relative volatility changes too much "
            "for mechanical/X-2201. Put in measured data, or make a table with mechanical/X-1203."
        ),
        "formulas_latex": [
            r"\ln \frac{W_0}{W_1} = \int_{x_e}^{x_0} \frac{dx}{y - x}",
            r"\int \frac{dx}{y - x} = \Delta x \frac{\ln (d_2 / d_1)}{d_2 - d_1}, \quad d = y - x",
            r"\delta_D = 1 - \frac{W_1}{W_0}",
            r"x_D = \frac{x_0 - (1 - \delta_D) x_e}{\delta_D}",
            r"\varphi_1 = \frac{\delta_D x_D}{x_0}",
            r"D = \delta_D W_0, \quad W_1 = W_0 - D",
        ],
    },
    "mechanical/X-2206": {
        "group": "distillation-methods",
        "slug": "x-2206-batch-heat-and-time",
        "featured_case": "X-2206-V1",
        "guidance": (
            "Use this after mechanical/X-2204 or mechanical/X-2205, which give the vapour of a batch. The "
            "heating often limits the warm-up and the column limits the distillation: run it once for "
            "each and take the times that apply."
        ),
        "formulas_latex": [
            r"Q_1 = (W_0 c_L + C_V)(t_b - t_0)",
            r"Q_2 = V_t H_v",
            r"Q_t = \frac{Q_1 + Q_2}{1 - f_l}",
            r"Q_u = \frac{V_b H_v}{1 - f_l} \ \text{or} \ Q_u = Q_h",
            r"\tau_1 = \frac{Q_1}{(1 - f_l) Q_u}, \quad \tau_2 = \frac{Q_2}{(1 - f_l) Q_u}",
            r"\tau_c = \tau_1 + \tau_2 + \tau_i, \quad n_d = \frac{24\ \text{h}}{\tau_c}, \quad D_d = n_d D",
            r"s_d = \frac{\tau_2}{\tau_c}",
        ],
    },
    "mechanical/X-2309": {
        "group": "distillation-methods",
        "slug": "x-2309-vacuum-column-bottom-temperature",
        "featured_case": "X-2309-V1",
        "guidance": (
            "Use this before choosing trays or packing for a vacuum column: at a few kPa on top the loss "
            "of the internals decides the temperature at the bottom. The loss itself comes from "
            "mechanical/S-4004, mechanical/S-4102 or mechanical/X-3110."
        ),
        "formulas_latex": [
            r"P_B = P_T + \Delta p",
            r"t_B = t_{\mathrm{sat}}(P_B), \quad t_T = t_{\mathrm{sat}}(P_T), \quad \Delta t_B = t_B - t_T",
            r"s_t = \left( \frac{dp}{dt} \right)^{-1}_{t_B}",
            r"t_S = t_{\mathrm{sat}}(P_B + p_h)",
            r"P_m = p_{\mathrm{sat}}(t_m) - p_h",
            r"\Delta p_m = P_m - P_T, \quad \Delta p_s = \frac{\Delta p_m}{N_S}",
        ],
    },
    "mechanical/X-3110": {
        "group": "tray-columns",
        "slug": "x-3110-column-pressure-profile",
        "featured_case": "X-3110-V1",
        "guidance": (
            "Use this to add up trays, packing, distributors and demister. The pressure at the feed goes "
            "into mechanical/X-1410 and mechanical/X-1403, that at the bottom into the design of the "
            "reboiler."
        ),
        "formulas_latex": [
            r"\Delta p = \sum n_i \Delta p_i",
            r"p_i = P_1 + \sum_{k=1}^{i} n_k \Delta p_k",
            r"P_2 = P_1 + \Delta p, \quad P_m = \frac{P_1 + P_2}{2}",
            r"r_p = \frac{\Delta p}{P_2}",
            r"P_G = V_G \Delta p",
        ],
    },
    "mechanical/X-5001": {
        "group": "absorption-stripping",
        "slug": "x-5001-concentrated-gas-stages",
        "featured_case": "X-5001-V1",
        "guidance": (
            "Use this when the gas holds more than a few percent of the substance or when the equilibrium "
            "is given as measured points. Real absorbers run with 1.2 to 2 times the least solvent. For "
            "packing go on with mechanical/X-5003."
        ),
        "formulas_latex": [
            r"Y = \frac{y}{1 - y}, \quad X = \frac{x}{1 - x}",
            r"Y = Y_2 + l_u (X - X_2)",
            r"Y_2 = Y_1 (1 - \eta)",
            r"l_m = \max \frac{Y^* - Y_2}{X - X_2}, \quad Y^* \le Y_1",
            r"y^* = m x, \quad Y^* = \frac{y^*}{1 - y^*}",
            r"Y_n = Y^*(X_n), \quad Y_{n+1} = Y_2 + l_u (X_n - X_2)",
            r"G_S = G_1 (1 - y_1), \quad L_S = l_u G_S, \quad n_A = G_S (Y_1 - Y_2)",
        ],
    },
    "mechanical/X-5003": {
        "group": "absorption-stripping",
        "slug": "x-5003-transfer-units-concentrated-gas",
        "featured_case": "X-5003-V1",
        "guidance": (
            "Use this for packed towers when mechanical/S-4107 does not fit: concentrated gas or a curved "
            "equilibrium. When all three counts agree, the simple formula would have done. The height of "
            "a unit comes from a test with mechanical/X-5110 or from the supplier."
        ),
        "formulas_latex": [
            r"N_{\mathrm{OG}} = \int_{y_2}^{y_1} \frac{(1 - y)_m}{(1 - y)(y - y^*)} dy",
            r"(1 - y)_m = \frac{y - y^*}{\ln [(1 - y^*) / (1 - y)]}",
            r"N_1 = \int_{y_2}^{y_1} \frac{dy}{y - y^*}, \quad N_2 = N_{\mathrm{OG}} - N_1",
            r"N_m = \frac{y_1 - y_2}{d_m}",
            r"X = X_2 + \frac{Y - Y_2}{l_u}",
            r"Z = H_{\mathrm{OG}} N_{\mathrm{OG}}",
        ],
    },
    "mechanical/X-5108": {
        "group": "absorption-stripping",
        "slug": "x-5108-chilton-colburn-analogy",
        "featured_case": "X-5108-V1",
        "guidance": (
            "Use this when a heat transfer coefficient is known for a surface and the rate of "
            "evaporation, drying or absorption at that surface is wanted. Get the diffusion coefficient "
            "for the Schmidt number from mechanical/X-1105."
        ),
        "formulas_latex": [
            r"j = \frac{h}{\rho c_p w} \mathrm{Pr}^{2/3} = \frac{k_c}{w} \mathrm{Sc}^{2/3}",
            r"k_c = \frac{h}{\rho c_p} \left( \frac{\mathrm{Pr}}{\mathrm{Sc}} \right)^{2/3}",
            r"\mathrm{Le} = \frac{\mathrm{Sc}}{\mathrm{Pr}}, \quad r_L = \mathrm{Le}^{2/3}",
            r"j = \frac{f_F}{2}",
            r"\mathrm{St}_h = \frac{h}{\rho c_p w}, \quad \mathrm{St}_m = \frac{k_c}{w}",
        ],
    },
    "mechanical/X-5301": {
        "group": "absorption-stripping",
        "slug": "x-5301-adiabatic-absorption",
        "featured_case": "X-5301-V1",
        "guidance": (
            "Use this for gases that give off much heat, such as ammonia or hydrogen chloride in water. "
            "When the warm liquid needs much more solvent than the cold one, plan coolers between the "
            "stages; the heat to take out is among the results."
        ),
        "formulas_latex": [
            r"t = t_2 + \frac{f_Q H_A (X - X_2)}{c_L}",
            r"m(t) = m \exp \left[ \frac{H_A}{R} \left( \frac{1}{T_2} - \frac{1}{T} \right) \right]",
            r"y^* = m(t)\, x, \quad Y^* = \frac{y^*}{1 - y^*}, \quad X = \frac{x}{1 - x}",
            r"l_m = \max \frac{Y^* - Y_2}{X - X_2}, \quad Y^* \le Y_1",
            r"Y = Y_2 + l_u (X - X_2)",
            r"\Delta t_L = \frac{f_Q H_A (X_1 - X_2)}{c_L}",
            r"q_C = f_Q H_A (Y_1 - Y_2)",
        ],
    },
    "mechanical/X-6207": {
        "group": "gas-treating",
        "slug": "x-6207-glycol-regenerator-duty",
        "featured_case": "X-6207-V1",
        "guidance": (
            "Use this for the reboiler of a gas dryer. A better exchanger between lean and rich glycol is "
            "the first way to save fuel, less circulation the second."
        ),
        "formulas_latex": [
            r"Q_G = m_G c_G (t_2 - t_1)",
            r"Q_1 = m_W c_W (t_2 - t_1), \quad Q_2 = m_W h_W",
            r"Q_3 = f_R m_W h_W",
            r"Q_R = \frac{Q_G + Q_1 + Q_2 + Q_3}{1 - f_l}, \quad Q_l = f_l Q_R",
            r"q_W = \frac{Q_R}{m_W}, \quad q_G = \frac{Q_R \rho_G}{m_G}, \quad v_W = \frac{m_G}{\rho_G m_W}",
            r"Q_E = (m_G c_G + m_W c_W)(t_1 - t_A)",
        ],
    },
    "mechanical/X-7003": {
        "group": "column-energy",
        "slug": "x-7003-condenser-vent-loss",
        "featured_case": "X-7003-V1",
        "guidance": (
            "Use this to decide about a chilled vent condenser. The amount of inert gas follows from what "
            "is dissolved in the feed and, under vacuum, from the leaking air. For the size of the vacuum "
            "pump see the calculations on vacuum systems."
        ),
        "formulas_latex": [
            r"p_A = x\, p_{\mathrm{sat}}(t), \quad y = \frac{p_A}{P}",
            r"n_A = n_I \frac{y}{1 - y}",
            r"m_A = n_A M, \quad m_a = m_A \tau_a, \quad n_V = n_I + n_A",
            r"m_K = n_I M \frac{y_K}{1 - y_K}, \quad y_K = \frac{x\, p_{\mathrm{sat}}(t_K)}{P}",
            r"\Delta m_a = (m_A - m_K) \tau_a, \quad s_K = 1 - \frac{m_K}{m_A}",
        ],
    },
    "mechanical/X-7006": {
        "group": "column-energy",
        "slug": "x-7006-column-heat-balance",
        "featured_case": "X-7006-V1",
        "guidance": (
            "Use this when feed and products are at quite different temperatures, so that the simple sum "
            "in mechanical/X-7001 is not enough, and to see what a feed exchanger is worth. A preheated "
            "feed changes its thermal condition: mechanical/X-1410."
        ),
        "formulas_latex": [
            r"W = F - D, \quad Q_C = (R + 1) D H_D",
            r"(1 - f_l) Q_0 = Q_C + D c_D (t_D - t_F) + W c_W (t_W - t_F)",
            r"Q_X = W c_W (t_W - t_X)",
            r"Q_R = Q_0 - \frac{Q_X}{1 - f_l}",
            r"t_P = t_F + \frac{Q_X}{F c_F}",
            r"\begin{gathered} s_X = 1 - \frac{Q_R}{Q_0}, \quad q_D = \frac{Q_R}{D} \\ s_F = \frac{D c_D (t_D - t_F) + W c_W (t_W - t_F)}{(1 - f_l) Q_0} \end{gathered}",
        ],
    },
    "mechanical/X-7205": {
        "group": "column-energy",
        "slug": "x-7205-pressure-compensated-temperature",
        "featured_case": "X-7205-V1",
        "guidance": (
            "Use this to set up the correction in a control system and to read a composition from a "
            "temperature. Choose the tray with mechanical/X-1201: the composition coefficient should be "
            "large."
        ),
        "formulas_latex": [
            r"x = \frac{P - p_2(t)}{p_1(t) - p_2(t)}, \quad y = \frac{x\, p_1}{P}",
            r"x\, p_1(t_c) + (1 - x)\, p_2(t_c) = P_0",
            r"K_P = \left[ x \frac{dp_1}{dt} + (1 - x) \frac{dp_2}{dt} \right]^{-1}",
            r"t_l = t - K_P (P - P_0)",
            r"K_x = -(p_1 - p_2) K_P",
            r"x_a = \frac{P_0 - p_2(t)}{p_1(t) - p_2(t)}",
        ],
    },
    "mechanical/X-7303": {
        "group": "column-energy",
        "slug": "x-7303-pressure-drop-fouling-flooding",
        "featured_case": "X-7303-V1",
        "guidance": (
            "Use this with a clean value from the start-up of the column, and note the load with every "
            "reading. Two readings on one day tell flooding from fouling. The clean loss of new internals "
            "comes from mechanical/S-4004 or mechanical/S-4102."
        ),
        "formulas_latex": [
            r"\Delta p_e = \Delta p_l + (\Delta p_0 - \Delta p_l) \left( \frac{F_1}{F_0} \right)^2",
            r"e_p = \frac{\Delta p_1}{\Delta p_e} - 1",
            r"r_d = \frac{\Delta p_1 - \Delta p_l}{\Delta p_e - \Delta p_l}",
            r"\varphi_f = \frac{1}{\sqrt{r_d}}, \quad \varphi_b = 1 - \varphi_f",
            r"n_F = \frac{\ln [(\Delta p_2 - \Delta p_l) / (\Delta p_1 - \Delta p_l)]}{\ln (F_2 / F_1)}",
        ],
    },
    "mechanical/X-2008": {
        "group": "distillation-methods",
        "slug": "x-2008-actual-trays-murphree",
        "featured_case": "X-2008-V1",
        "guidance": (
            "Use this once a tray efficiency is known, to find the actual trays and the tray for the "
            "feed. mechanical/S-4012 gives the ideal stages, mechanical/X-3208 the efficiency from "
            "samples of a running column."
        ),
        "formulas_latex": [
            r"y^* = \frac{\alpha x}{1 + (\alpha - 1) x}",
            r"\text{above the feed: } y_o = \frac{R x + x_D}{R + 1}",
            r"\text{below the feed: } y_o = x_W + \frac{y_j - x_W}{x_j - x_W} (x - x_W)",
            r"y_n = y_o(x_n) + E \, [y^*(x_n) - y_o(x_n)]",
            r"y_{n+1} = y_o(x_n)",
            r"E_O = \frac{N_I}{N_A}",
        ],
    },
    "mechanical/X-2010": {
        "group": "distillation-methods",
        "slug": "x-2010-minimum-reflux-tangent-pinch",
        "featured_case": "X-2010-V1",
        "guidance": (
            "Use this for ethanol and water and other mixtures with an inflected curve, where the formula "
            "for the feed gives a reflux that does not work. Make the table with mechanical/X-1201 or "
            "from measured data."
        ),
        "formulas_latex": [
            r"(1 - q) y = x_F - q x",
            r"R_F = \frac{x_D - y_F}{y_F - x_F^*}",
            r"s = \max_{x} \frac{x_D - y(x)}{x_D - x}",
            r"R_m = \frac{s}{1 - s}",
            r"y_{\text{lower}}(x) \le y(x), \quad x_W \le x \le x_F^*",
            r"R = f_R R_m",
        ],
    },
    "mechanical/X-3202": {
        "group": "tray-columns",
        "slug": "x-3202-absorber-tray-efficiency",
        "featured_case": "X-3202-V1",
        "guidance": (
            "Use this for a first estimate of the trays in an absorber or stripper after "
            "mechanical/S-4108 or mechanical/X-5001 has given the ideal stages. For distillation take "
            "mechanical/S-4010."
        ),
        "formulas_latex": [
            r"\Phi = \frac{K M_L \mu_L}{0.062428\, \rho_L}",
            r"\log_{10} E = 1.597 - 0.199 \log_{10} \Phi - 0.0896 \, (\log_{10} \Phi)^2",
            r"E_O = \frac{E}{100}",
            r"N_a = \frac{N_i}{E_O}",
        ],
    },
    "mechanical/X-3203": {
        "group": "tray-columns",
        "slug": "x-3203-point-tray-efficiency",
        "featured_case": "X-3203-V1",
        "guidance": (
            "Use this to carry an efficiency from a small test column, where the liquid is mixed, to a "
            "wide tray, where it is not. The transfer units come from a correlation or from tests."
        ),
        "formulas_latex": [
            r"\frac{1}{N_{\mathrm{OG}}} = \frac{1}{N_G} + \frac{\lambda}{N_L}",
            r"E_P = 1 - e^{-N_{\mathrm{OG}}}",
            r"\text{mixed: } E_M = E_P",
            r"\text{plug: } E_M = \frac{e^{\lambda E_P} - 1}{\lambda}",
            r"\eta = \frac{\mathrm{Pe}}{2} \left( \sqrt{1 + \frac{4 \lambda E_P}{\mathrm{Pe}}} - 1 \right)",
            r"\frac{E_M}{E_P} = \frac{1 - e^{-(\eta + \mathrm{Pe})}}{(\eta + \mathrm{Pe}) \left( 1 + \frac{\eta + \mathrm{Pe}}{\eta} \right)} + \frac{e^{\eta} - 1}{\eta \left( 1 + \frac{\eta}{\eta + \mathrm{Pe}} \right)}",
            r"E_O = \frac{\ln [1 + E_M (\lambda - 1)]}{\ln \lambda}",
        ],
    },
    "mechanical/X-4001": {
        "group": "packed-columns",
        "slug": "x-4001-packing-liquid-holdup",
        "featured_case": "X-4001-V1",
        "guidance": (
            "Use this for the weight of the liquid on the supports, for the time that a reaction or a "
            "stripping has, and for the free volume left to the gas. For structured packing with known "
            "channels see also mechanical/S-4110."
        ),
        "formulas_latex": [
            r"u_L = \frac{4 m_L}{\pi D^2 \rho_L}",
            r"\mathrm{Re}_L = \frac{u_L \rho_L}{a \mu_L}, \quad \mathrm{Fr}_L = \frac{u_L^2 a}{g}",
            r"r_h = C_h \mathrm{Re}_L^{0.15} \mathrm{Fr}_L^{0.1} \quad (\mathrm{Re}_L < 5)",
            r"r_h = 0.85\, C_h \mathrm{Re}_L^{0.25} \mathrm{Fr}_L^{0.1} \quad (\mathrm{Re}_L \ge 5)",
            r"h_L = \left( \frac{12\, \mathrm{Fr}_L}{\mathrm{Re}_L} \right)^{1/3} r_h^{2/3}, \quad \varepsilon_G = \varepsilon - h_L",
            r"m_B = h_L \rho_L Z \frac{\pi D^2}{4}, \quad \tau = \frac{h_L Z}{u_L}",
        ],
    },
    "mechanical/X-4002": {
        "group": "packed-columns",
        "slug": "x-4002-loading-flooding-velocity",
        "featured_case": "X-4002-V1",
        "guidance": (
            "Use this for the diameter of a packed column when the maker gives the constant of the "
            "packing. Compare it with mechanical/S-4101 and mechanical/S-4102, which use other data of "
            "the packing."
        ),
        "formulas_latex": [
            r"F_{\mathrm{LV}} = \frac{m_L}{m_V} \sqrt{\frac{\rho_V}{\rho_L}}",
            r"\psi_S = \frac{g}{C^2} \left[ F_{\mathrm{LV}} \left( \frac{\mu_L}{\mu_V} \right)^{0.4} \right]^{-2n}",
            r"F_{\mathrm{LV}} \le 0.4: \ C = C_S, \ n = -0.326",
            r"F_{\mathrm{LV}} > 0.4: \ C = 0.695 \left( \frac{\mu_L}{\mu_V} \right)^{0.1588} C_S, \ n = -0.723",
            r"\xi = \frac{12 \mu_L u_{\mathrm{SL}}}{g \rho_L}, \quad u_{\mathrm{SL}} = u_S \frac{m_L \rho_V}{m_V \rho_L}",
            r"u_S = \sqrt{\frac{g}{\psi_S}} \left( \frac{\varepsilon}{a^{1/6}} - a^{1/2} \xi^{1/3} \right) \xi^{1/6} \sqrt{\frac{\rho_L}{\rho_V}}",
            r"u_F = \frac{u_S}{0.7}",
            r"D_f = \sqrt{\frac{4 m_V}{\pi f u_F \rho_V}}",
        ],
    },
    "mechanical/X-4003": {
        "group": "packed-columns",
        "slug": "x-4003-packing-pressure-drop-wall",
        "featured_case": "X-4003-V1",
        "guidance": (
            "Use this when the maker gives C_h and C_P for the packing, and for narrow test columns, "
            "where the wall matters. Without these constants take mechanical/S-4102 or mechanical/S-4103."
        ),
        "formulas_latex": [
            r"d_P = \frac{6 (1 - \varepsilon)}{a}",
            r"\frac{1}{K_W} = 1 + \frac{2}{3} \frac{d_P}{(1 - \varepsilon) D}",
            r"\mathrm{Re}_V = \frac{u_V d_P \rho_V K_W}{(1 - \varepsilon) \mu_V}",
            r"\psi_0 = C_P \left( \frac{64}{\mathrm{Re}_V} + \frac{1.8}{\mathrm{Re}_V^{0.08}} \right)",
            r"p_d = \psi_0 \frac{a}{\varepsilon^3} \frac{\rho_V u_V^2}{2} \frac{1}{K_W}",
            r"r_w = \left( \frac{\varepsilon}{\varepsilon - h_L} \right)^{3/2} \exp \left( \frac{13300\, \mathrm{Fr}_L^{1/2}}{a^{3/2}} \right)",
            r"p_w = r_w p_d, \quad p_b = p_w Z",
        ],
    },
    "mechanical/X-4011": {
        "group": "packed-columns",
        "slug": "x-4011-packed-column-operating-range",
        "featured_case": "X-4011-V1",
        "guidance": (
            "Use this to tell the operators how far the column can go down before the packing runs dry, "
            "and what the distributor costs in range. Below the lowest load, raise the reflux."
        ),
        "formulas_latex": [
            r"f = \frac{u_V}{u_F}",
            r"l_1 = \min \left( \frac{f_m}{f}, h_d \right)",
            r"l_2 = \max \left( \frac{B_m}{B}, l_d \right)",
            r"r_T = \frac{l_1}{l_2}",
            r"r_L = \max \left( 1, \frac{B_m}{B\, l_d} \right)",
        ],
    },
    "mechanical/X-4102": {
        "group": "packed-columns",
        "slug": "x-4102-packing-transfer-unit-height",
        "featured_case": "X-4102-V1",
        "guidance": (
            "Use this for the height of a packing when neither a test nor the maker gives the height of a "
            "transfer unit. The number of units comes from mechanical/S-4107 or mechanical/X-5003, the "
            "diffusion coefficients from mechanical/X-1105 and mechanical/X-1107."
        ),
        "formulas_latex": [
            r"d_h = \frac{4 \varepsilon}{a}",
            r"r_a = 1.5\, (a d_h)^{-0.5}\, \mathrm{Re}_h^{-0.2}\, \mathrm{We}_h^{0.75}\, \mathrm{Fr}_h^{-0.45}",
            r"\mathrm{Re}_h = \frac{u_L d_h \rho_L}{\mu_L}, \quad \mathrm{We}_h = \frac{u_L^2 \rho_L d_h}{\sigma}, \quad \mathrm{Fr}_h = \frac{u_L^2}{g d_h}",
            r"H_G = \frac{1}{C_V} (\varepsilon - h_L)^{1/2} \left( \frac{4 \varepsilon}{a^4} \right)^{1/2} \mathrm{Re}_V^{-3/4}\, \mathrm{Sc}_V^{-1/3} \frac{u_V a}{D_V a_P}",
            r"\mathrm{Re}_V = \frac{u_V \rho_V}{a \mu_V}, \quad \mathrm{Sc}_V = \frac{\mu_V}{\rho_V D_V}",
            r"H_L = \frac{1}{C_L} \left( \frac{1}{12} \right)^{1/6} \left( \frac{4 h_L \varepsilon}{D_L a u_L} \right)^{1/2} \frac{u_L}{a} \frac{a}{a_P}",
            r"H_{\mathrm{OG}} = H_G + \lambda H_L, \quad Z = H_{\mathrm{OG}} N_{\mathrm{OG}}",
            r"k_{\mathrm{Ga}} = \frac{u_V}{H_G}, \quad k_{\mathrm{La}} = \frac{u_L}{H_L}",
        ],
    },
    "mechanical/X-6101": {
        "group": "gas-treating",
        "slug": "x-6101-acid-gas-scrubber-alkali",
        "featured_case": "X-6101-V1",
        "guidance": (
            "Use this for the running cost of a wet scrubber and for the size of its dosing and waste "
            "water lines. For sulfur dioxide with limestone take mechanical/X-6103."
        ),
        "formulas_latex": [
            r"n_A = G y_1 \eta, \quad m_A = n_A M_A",
            r"m_B = f_A n_A z \frac{M_B}{z_B}",
            r"m_S = n_A \frac{M_S}{n_S}",
            r"m_W = \frac{m_S}{w_S}",
            r"m_F = m_E + m_W - m_S - (m_L - m_B), \quad m_L = \frac{m_B}{w_A}",
            r"m_a = m_B \tau_a",
        ],
    },
    "mechanical/X-6103": {
        "group": "gas-treating",
        "slug": "x-6103-limestone-scrubber-balance",
        "featured_case": "X-6103-V1",
        "guidance": (
            "Use this for the storage of limestone, the gypsum filter and the water supply. The "
            "evaporation, the largest part of the water, comes from mechanical/X-6107."
        ),
        "formulas_latex": [
            r"\mathrm{SO_2 + CaCO_3 + \tfrac{1}{2} O_2 + 2\, H_2O \to CaSO_4 \cdot 2 H_2O + CO_2}",
            r"m_2 = \eta m_1, \quad n = \frac{m_2}{64.06}",
            r"m_K = \frac{r_C \, n \cdot 100.09}{w_C}",
            r"m_G = 172.17\, n, \quad m_R = m_K - 100.09\, n",
            r"m_P = \frac{m_G + m_R}{1 - w_W}, \quad w_G = \frac{m_G}{m_G + m_R}",
            r"m_{\mathrm{CO2}} = 44.01\, n, \quad m_L = f_L n \frac{16.00}{0.2314}",
            r"m_A = \frac{m_{\mathrm{Cl}}}{w_{\mathrm{Cl}}} - w_W m_P",
            r"m_F = m_E + 36.03\, n + w_W m_P + m_A",
        ],
    },
    "mechanical/X-6105": {
        "group": "gas-treating",
        "slug": "x-6105-scrubber-transfer-units",
        "featured_case": "X-6105-V1",
        "guidance": (
            "Use this to judge how many pumps can be switched off at part load, or what more liquid would "
            "bring. The exponent comes from two tests of the same tower."
        ),
        "formulas_latex": [
            r"N_0 = -\ln (1 - \eta_0)",
            r"a_{\mathrm{l1}} = \frac{\ln (N_2 / N_0)}{\ln (l_1 / l_0)}, \quad N_2 = -\ln (1 - \eta_1)",
            r"N_1 = N_0 \left( \frac{l}{l_0} \right)^{a_{\mathrm{l1}}} r_u^{a_u}",
            r"\eta = 1 - e^{-N_1}",
            r"N_w = -\ln (1 - \eta_w)",
            r"l_w = l_0 \left( \frac{N_w}{N_0 r_u^{a_u}} \right)^{1 / a_{\mathrm{l1}}}",
        ],
    },
    "mechanical/X-6106": {
        "group": "gas-treating",
        "slug": "x-6106-spray-scrubber-tower-size",
        "featured_case": "X-6106-V1",
        "guidance": (
            "Use this for a first layout of the tower, its pumps and the tank below it. Take the gas flow "
            "at the saturated state from mechanical/X-6107, not that at the inlet."
        ),
        "formulas_latex": [
            r"A = \frac{V_G}{u}, \quad D = \sqrt{\frac{4 A}{\pi}}",
            r"V_L = l V_G, \quad V_P = \frac{V_L}{n_P}, \quad B = \frac{V_L}{A}",
            r"\tau_G = \frac{h_S}{u}",
            r"V_1 = V_L \tau_L",
            r"V_2 = \frac{m_P \tau_S}{w_S \rho_S}",
            r"V_T = \max (V_1, V_2), \quad h_T = \frac{4 V_T}{\pi D_T^2}",
        ],
    },
    "mechanical/X-6310": {
        "group": "gas-treating",
        "slug": "x-6310-stripper-off-gas",
        "featured_case": "X-6310-V1",
        "guidance": (
            "Use this after mechanical/X-6303 or mechanical/S-4107 to see if the air of a stripper needs "
            "treatment, for example with activated carbon, and how good it must be."
        ),
        "formulas_latex": [
            r"m_A = Q_W C_1 \eta, \quad r_V = \frac{Q_G}{Q_W}",
            r"c_1 = \frac{m_A}{Q_G}",
            r"y_1 = \frac{c_1 R T}{M P}",
            r"c_2 = c_1 (1 - \eta_T), \quad m_2 = m_A (1 - \eta_T), \quad m_a = m_2 \tau_a",
            r"\eta_n = \max \left( 0,\ 1 - \frac{c_G}{c_1},\ 1 - \frac{m_G}{m_A} \right)",
        ],
    },
    "mechanical/X-1507": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1507-ammonia-water-equilibrium",
        "featured_case": "X-1507-V1",
        "guidance": (
            "Use this before the design of an ammonia stripper, for the pH to set, and to judge the smell "
            "or the toxicity of water with ammonium. The tower itself is mechanical/X-6304."
        ),
        "formulas_latex": [
            r"K_a = 0.09018 + \frac{2729.92}{273.2 + t}",
            r"f = \frac{1}{1 + 10^{K_a - \mathrm{pH}}}",
            r"c_F = f c_N \frac{17.031}{14.007}, \quad c_A = (1 - f) c_N \frac{18.039}{14.007}",
            r"k_H = 0.59 \exp \left[ 4200 \left( \frac{1}{T} - \frac{1}{298.15} \right) \right]",
            r"H = \frac{1}{k_H R T}, \quad H_a = f H",
            r"p_A = \frac{f c_N}{14.007\, k_H}",
            r"\mathrm{pH}_w = K_a - \log_{10} \left( \frac{1}{f_w} - 1 \right)",
        ],
    },
    "mechanical/X-3002": {
        "group": "tray-columns",
        "slug": "x-3002-tray-flooding-corrections",
        "featured_case": "X-3002-V1",
        "guidance": (
            "Use this for foaming liquids, for trays with few holes and when the liquid flow is large. "
            "For a plain first size mechanical/S-4001 is enough."
        ),
        "formulas_latex": [
            r"F_{\mathrm{LV}} = \frac{m_L}{m_V} \sqrt{\frac{\rho_V}{\rho_L}}",
            r"\begin{gathered} F_{\mathrm{LV}} \le 0.1: \ r_u = 0.1 \\ 0.1 < F_{\mathrm{LV}} < 1: \ r_u = 0.1 + \frac{F_{\mathrm{LV}} - 0.1}{9} \\ F_{\mathrm{LV}} \ge 1: \ r_u = 0.2 \end{gathered}",
            r"F_{\mathrm{ST}} = \left( \frac{\sigma}{20} \right)^{0.2}",
            r"\begin{gathered} r_h \ge 0.1: \ F_{\mathrm{HA}} = 1 \\ 0.06 \le r_h < 0.1: \ F_{\mathrm{HA}} = 5 r_h + 0.5 \end{gathered}",
            r"C = F_{\mathrm{ST}} F_F F_{\mathrm{HA}} C_F",
            r"u_F = C \sqrt{\frac{\rho_L - \rho_V}{\rho_V}}",
            r"D = \sqrt{\frac{4 m_V}{f u_F \pi (1 - r_u) \rho_V}}",
            r"f_c = \frac{4 m_V}{u_F \pi (1 - r_u) \rho_V D_c^2}",
        ],
    },
    "mechanical/X-3004": {
        "group": "tray-columns",
        "slug": "x-3004-section-diameters",
        "featured_case": "X-3004-V1",
        "guidance": (
            "Use this after the loads of the trays are known, usually at the top, just above and below "
            "the feed and at the bottom. It shows if one diameter is good for all sections."
        ),
        "formulas_latex": [
            r"u_F = C \sqrt{\frac{\rho_L - \rho_V}{\rho_V}}",
            r"D_i = \sqrt{\frac{4 m_V}{f u_F \pi (1 - r_d) \rho_V}}",
            r"D = \max_i D_i, \quad D_s = \min_i D_i, \quad r_D = \frac{D_s}{D}",
            r"f_s = f r_D^2",
            r"s_A = 1 - \frac{\sum_i D_i h_i}{D \sum_i h_i}",
        ],
    },
    "mechanical/X-4009": {
        "group": "packed-columns",
        "slug": "x-4009-packing-methods-compared",
        "featured_case": "X-4009-V1",
        "guidance": (
            "Use this for revamps and whenever the column runs close to flooding, to see how far the "
            "methods lie apart. A wide spread mostly comes from the data of the packing."
        ),
        "formulas_latex": [
            r"u_1,\ f_1: \text{S-4101}",
            r"u_2,\ f_2,\ G_2: \text{S-4102}",
            r"G_3: \text{S-4103}",
            r"r_u = \frac{\max (u_1, u_2)}{\min (u_1, u_2)}",
            r"r_G = \frac{\max (G_2, G_3)}{\min (G_2, G_3)}",
            r"f_m = \max (f_1, f_2)",
        ],
    },
    "mechanical/X-4101": {
        "group": "packed-columns",
        "slug": "x-4101-onda-mass-transfer",
        "featured_case": "X-4101-V1",
        "guidance": (
            "Use this for random packing when only its size, surface and material are known. The "
            "diffusion coefficients come from mechanical/X-1105 and mechanical/X-1107. With the constants "
            "of the maker mechanical/X-4102 is better."
        ),
        "formulas_latex": [
            r"\mathrm{Re}_L = \frac{u_L \rho_L}{a \mu_L}, \quad \mathrm{Fr}_L = \frac{u_L^2 a}{g}, \quad \mathrm{We}_L = \frac{u_L^2 \rho_L}{\sigma a}",
            r"r_w = 1 - \exp \left[ -1.45 \left( \frac{\sigma_c}{\sigma} \right)^{0.75} \mathrm{Re}_L^{0.1}\, \mathrm{Fr}_L^{-0.05}\, \mathrm{We}_L^{0.2} \right], \quad a_w = r_w a",
            r"k_L = 0.0051 \left( \frac{u_L \rho_L}{a_w \mu_L} \right)^{2/3} \mathrm{Sc}_L^{-1/2} (a d_n)^{0.4} \left( \frac{\mu_L g}{\rho_L} \right)^{1/3}",
            r"\begin{gathered} k_G = c \left( \frac{u_V \rho_V}{a \mu_V} \right)^{0.7} \mathrm{Sc}_V^{1/3} (a d_n)^{-2} a D_V \\ d_n > 15\ \mathrm{mm}: \ c = 5.23, \quad d_n \le 15\ \mathrm{mm}: \ c = 2.0 \end{gathered}",
            r"K_a = \frac{a_w}{\frac{1}{k_L} + \frac{1}{H k_G}}, \quad H_{\mathrm{OL}} = \frac{u_L}{K_a}",
        ],
    },
    "mechanical/X-6002": {
        "group": "gas-treating",
        "slug": "x-6002-amine-solution-ranges",
        "featured_case": "X-6002-V1",
        "guidance": (
            "Use this to choose strength and loading for mechanical/X-6001 or to judge the numbers of a running unit."
        ),
        "formulas_latex": [
            r"\mathrm{MEA}: \ w = 0.15 \ldots 0.22, \ a_L = 0.25 \ldots 0.33",
            r"\mathrm{DEA}: \ w = 0.25 \ldots 0.40, \ a_L = 0.35 \ldots 0.63",
            r"\mathrm{DGA}: \ w = 0.50 \ldots 0.70, \ a_L = 0.30 \ldots 0.40",
            r"\mathrm{MDEA}: \ w = 0.30 \ldots 0.50, \ a_L = 0.40 \ldots 0.55",
            r"b_A = \frac{1000 w_u a_u}{M}",
            r"m_S = \frac{1000 n_A}{b_A}",
        ],
    },
    "mechanical/X-6111": {
        "group": "gas-treating",
        "slug": "x-6111-vapor-absorption-check",
        "featured_case": "X-6111-V1",
        "guidance": (
            "Use this at the start of a project, before a scrubber is compared with adsorption, "
            "condensation or burning. The slope is the Henry constant of the vapour in the liquid over "
            "the pressure, for example from mechanical/X-1501."
        ),
        "formulas_latex": [
            r"y_2 = y_1 (1 - \eta), \quad n_V = G (y_1 - y_2)",
            r"L_m = \frac{n_V}{y_1 / m - x_0}",
            r"L = r_L L_m, \quad Q_L = \frac{L M_L}{\rho_L}, \quad l = \frac{Q_L}{22.414\, G}",
            r"A = \frac{L}{m G}",
            r"N = \frac{\ln \left[ \frac{y_1 - m x_0}{y_2 - m x_0} \left( 1 - \frac{1}{A} \right) + \frac{1}{A} \right]}{\ln A}",
            r"x_1 = x_0 + \frac{n_V}{L}",
            r"r_a = \frac{Q_L}{Q_a}",
        ],
    },
    "mechanical/X-6201": {
        "group": "gas-treating",
        "slug": "x-6201-natural-gas-water-content",
        "featured_case": "X-6201-V1",
        "guidance": (
            "Use this for the load of a gas dryer and to turn a contract limit in mg/m³ into a dew point. "
            "For air take the psychrometric calculations."
        ),
        "formulas_latex": [
            r"w = 47484 \frac{p_s}{P} + B",
            r"\log_{10} B = 6.69449 - \frac{3083.87}{459.6 + t_F}",
            r"\begin{gathered} \ln \frac{p_s}{22064} = \frac{647.096}{T} \left( a_1 x + a_2 x^{1.5} + a_3 x^3 + a_4 x^{3.5} + a_5 x^4 + a_6 x^{7.5} \right) \\ x = 1 - \frac{T}{647.096} \end{gathered}",
            r"W = 16.018\, w, \quad y_W = \frac{w}{47484}",
            r"r_i = \frac{w P}{47484\, p_s}, \quad m_W = Q W",
        ],
    },
    "mechanical/X-6203": {
        "group": "gas-treating",
        "slug": "x-6203-glycol-dew-point",
        "featured_case": "X-6203-V1",
        "guidance": (
            "Use this to see how far the glycol must be regenerated for a dew point. The coefficient "
            "should come from data for your strength and temperature; the two values in the description "
            "are a first guide."
        ),
        "formulas_latex": [
            r"x_W = \frac{(1 - w) / 18.015}{(1 - w) / 18.015 + w / 150.17}",
            r"p_W = \gamma x_W p_s(t_C)",
            r"p_s(t_e) = p_W",
            r"t_r = t_e + \Delta t, \quad \Delta t_d = t_C - t_r",
            r"x_W = \frac{p_s(t_w - \Delta t)}{\gamma p_s(t_C)}",
            r"p_s(t): \text{X-6201}",
        ],
    },
    "mechanical/X-6204": {
        "group": "gas-treating",
        "slug": "x-6204-glycol-circulation",
        "featured_case": "X-6204-V1",
        "guidance": (
            "Use this for the pump, the flash drum and the still of a glycol unit. The heat follows with "
            "mechanical/X-6207."
        ),
        "formulas_latex": [
            r"m_W = Q (W_1 - W_2), \quad \eta = 1 - \frac{W_2}{W_1}",
            r"V_G = r_C m_W, \quad m_G = V_G \rho_G",
            r"w_2 = \frac{w_1 m_G}{m_G + m_W}",
            r"d_w = w_1 - w_2",
        ],
    },
    "mechanical/X-6205": {
        "group": "gas-treating",
        "slug": "x-6205-glycol-contactor-stages",
        "featured_case": "X-6205-V1",
        "guidance": (
            "Use this after mechanical/X-6203 has shown that the lean glycol is dry enough, to trade "
            "trays against circulation."
        ),
        "formulas_latex": [
            r"K = \frac{\gamma W_s}{760620}",
            r"x_0 = \frac{(1 - w) / 18.015}{(1 - w) / 18.015 + w / 150.17}",
            r"W_e = \gamma x_0 W_s",
            r"L = m_G \left( \frac{1 - w}{18.015} + \frac{w}{150.17} \right), \quad A = \frac{L}{K G}",
            r"N = \frac{\ln \left[ \frac{W_1 - W_e}{W_2 - W_e} \left( 1 - \frac{1}{A} \right) + \frac{1}{A} \right]}{\ln A}",
            r"N_R = \frac{N}{E}",
            r"m_m = \frac{m_G (W_1 - W_2)}{(W_1 - W_e) A}",
        ],
    },
    "mechanical/X-6301": {
        "group": "gas-treating",
        "slug": "x-6301-packed-air-stripper",
        "featured_case": "X-6301-V1",
        "guidance": (
            "Use this for solvents and fuel in groundwater. First find the air flow with "
            "mechanical/X-6303, then the diameter with mechanical/S-4101 or mechanical/S-4103, then the "
            "height here."
        ),
        "formulas_latex": [
            r"S = \frac{H Q_G}{Q_W}, \quad r_V = \frac{Q_G}{Q_W}",
            r"N_{\mathrm{OL}} = \frac{S}{S - 1} \ln \left[ \frac{c_1}{c_2} \left( 1 - \frac{1}{S} \right) + \frac{1}{S} \right]",
            r"r_w,\ a_w,\ k_L,\ k_G: \text{X-4101}",
            r"K_a = \frac{a_w}{\frac{1}{k_L} + \frac{1}{H k_G}}",
            r"H_{\mathrm{OL}} = \frac{u_L}{K_a}, \quad u_L = \frac{4 Q_W}{\pi D^2}",
            r"Z = r_Z H_{\mathrm{OL}} N_{\mathrm{OL}}",
        ],
    },
    "mechanical/X-6302": {
        "group": "gas-treating",
        "slug": "x-6302-tray-air-stripper",
        "featured_case": "X-6302-V1",
        "guidance": (
            "Use this where a tall packed tower does not fit or where the water fouls packing. Compare "
            "the power of the blower with that of mechanical/X-6301."
        ),
        "formulas_latex": [
            r"r_V = \frac{Q_G}{Q_W}, \quad S = H r_V",
            r"N_I = \frac{\ln \left[ \frac{c_1}{c_2} \left( 1 - \frac{1}{S} \right) + \frac{1}{S} \right]}{\ln S}",
            r"N_R = \frac{N_I}{E}, \quad N_W = \lceil N_R \rceil",
            r"c_r = c_1 \frac{S - 1}{S^{E N_W + 1} - 1}",
            r"A_t = \frac{(1 + r_d) Q_G}{u_A}",
            r"p_a = N_W p_t",
        ],
    },
    "mechanical/X-6304": {
        "group": "gas-treating",
        "slug": "x-6304-ammonia-stripper",
        "featured_case": "X-6304-V1",
        "guidance": (
            "Use this for digester water, leachate and process water with much ammonia. It shows what "
            "alkali and warm water save in air."
        ),
        "formulas_latex": [
            r"H_a = f H: \text{X-1507}",
            r"r_m = \frac{1 - c_2 / c_1}{H_a}",
            r"r_u = r_V \ \text{or}\ 1.5\, r_m, \quad Q_G = r_u Q_W",
            r"S = H_a r_u",
            r"N = \frac{\ln \left[ \frac{c_1}{c_2} \left( 1 - \frac{1}{S} \right) + \frac{1}{S} \right]}{\ln S}",
            r"N_{\mathrm{OL}} = \frac{S}{S - 1} \ln \left[ \frac{c_1}{c_2} \left( 1 - \frac{1}{S} \right) + \frac{1}{S} \right]",
            r"m_A = Q_W (c_1 - c_2) \frac{17.031}{14.007}, \quad c_G = \frac{m_A}{Q_G}",
        ],
    },
    "mechanical/X-7107": {
        "group": "column-energy",
        "slug": "x-7107-binary-minimum-energy",
        "featured_case": "X-7107-V1",
        "guidance": (
            "Use this as the yardstick for a running column: real vapour over least vapour. "
            "mechanical/S-4011 gives the least reflux for compositions, mechanical/X-7101 the least work "
            "of the separation."
        ),
        "formulas_latex": [
            r"\frac{\alpha z}{\alpha - \theta} + \frac{1 - z}{1 - \theta} = 1 - q",
            r"D = F [r_L z + r_H (1 - z)]",
            r"V_T = F \left[ \frac{\alpha r_L z}{\alpha - \theta} + \frac{r_H (1 - z)}{1 - \theta} \right]",
            r"V_B = V_T - (1 - q) F",
            r"R_m = \frac{V_T}{D} - 1",
            r"q = 1: \ V_T = \frac{F}{\alpha - 1} + D, \quad q = 0: \ V_B = \frac{F}{\alpha - 1}",
            r"Q_R = \lambda V_B",
        ],
    },
    "mechanical/X-1110": {
        "group": "absorption-stripping",
        "slug": "x-1110-schmidt-number-diffusion-time",
        "featured_case": "X-1110-V1",
        "guidance": (
            "Use this to bring a measured or tabulated coefficient to the state in the column before it "
            "goes into a correlation. Without any measured value take mechanical/X-1105 for gases or "
            "mechanical/X-1107 for liquids."
        ),
        "formulas_latex": [
            r"\text{gas: } D_2 = D_1 \left( \frac{T_2}{T_1} \right)^{1.75} \frac{P_1}{P_2}",
            r"\text{liquid: } D_2 = D_1 \frac{T_2}{T_1} \frac{\mu_1}{\mu_2}",
            r"r_D = \frac{D_2}{D_1}",
            r"\mathrm{Sc} = \frac{\mu_2}{\rho D_2}",
            r"\tau_D = \frac{L^2}{D_2}",
        ],
    },
    "mechanical/X-1409": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1409-hydrocarbon-water-dew-point",
        "featured_case": "X-1409-V1",
        "guidance": (
            "Use this for the top of a column that is stripped with steam, for overhead lines and for "
            "drums with free water. If water condenses first, the first drops are acid and corrode."
        ),
        "formulas_latex": [
            r"\begin{gathered} p_w: \ \text{vapour pressure of water} \\ p_i = u \exp \left[ k \left( A_i - \frac{B_i}{T + C_i} \right) \right] \end{gathered}",
            r"\sum z_i \gamma_i p_i(t_3) + p_w(t_3) = P, \quad y_3 = \frac{p_w(t_3)}{P}",
            r"\sum z_i \gamma_i p_i(t_b) = P",
            r"p_w(t_w) = y_w P",
            r"\sum \frac{z_i}{\gamma_i p_i(t_h)} = \frac{1}{(1 - y_w) P}",
            r"t_d = \max (t_w, t_h)",
        ],
    },
    "mechanical/X-2003": {
        "group": "distillation-methods",
        "slug": "x-2003-smoker-stages-closed-form",
        "featured_case": "X-2003-V1",
        "guidance": (
            "Use this for mixtures that are hard to separate, such as isomers, where a drawing has too "
            "many steps, and for quick studies of the reflux. The feed must be on the best stage."
        ),
        "formulas_latex": [
            r"x_c = \frac{x_F (R + 1) - (1 - q) x_D}{R + q}, \quad y_c = \frac{R x_c + x_D}{R + 1}",
            r"\begin{gathered} \text{above the feed: } s = \frac{R}{R + 1}, \ b = \frac{x_D}{R + 1} \\ \text{below: } s = \frac{y_c - x_W}{x_c - x_W}, \ b = x_W (1 - s) \end{gathered}",
            r"k < l: \ (\alpha - 1) s x^2 - [\alpha - (\alpha - 1) b - s] x + b = 0",
            r"\beta = \frac{s + (\alpha - 1) s l}{s + (\alpha - 1) s k}",
            r"n(x_0, x_1) = \frac{1}{\ln \beta} \ln \frac{(x_0 - k)(l - x_1)}{(l - x_0)(x_1 - k)}",
            r"N_R = n(x_D, x_c), \quad N_S = n(x_c, x_W), \quad N = N_R + N_S",
            r"N_m = \frac{1}{\ln \alpha} \ln \frac{x_D (1 - x_W)}{x_W (1 - x_D)}",
            r"R_m = \frac{x_D - y_p}{y_p - x_p}",
        ],
    },
    "mechanical/X-2006": {
        "group": "distillation-methods",
        "slug": "x-2006-stripping-or-rectifying-column",
        "featured_case": "X-2006-V1",
        "guidance": (
            "Use this when only one product must be pure: a stripping column to clean a liquid, a "
            "rectifying column to clean a vapour. For steam blown in from below take mechanical/X-2005."
        ),
        "formulas_latex": [
            r"\begin{gathered} \text{stripping: } x_O = \frac{x_F - (1 - d) x_P}{d} \\ d_m = \frac{x_F - x_P}{y_F - x_P}, \quad y_F = \frac{\alpha x_F}{1 + (\alpha - 1) x_F} \end{gathered}",
            r"\begin{gathered} \text{rectifying: } x_O = \frac{x_F - d\, x_P}{1 - d} \\ d_m = \frac{x_F - x_e}{x_P - x_e}, \quad x_e = \frac{x_F}{\alpha - (\alpha - 1) x_F} \end{gathered}",
            r"\text{stripping: } y = \frac{x}{d} - \frac{(1 - d) x_P}{d}",
            r"\text{rectifying: } y = (1 - d) x + d\, x_P",
            r"N: \ \text{closed form of X-2003 along this line}",
            r"\varphi_L = \frac{d\, x_{\text{top}}}{x_F}, \quad \varphi_H = \frac{(1 - d)(1 - x_{\text{bottom}})}{1 - x_F}",
        ],
    },
    "mechanical/X-2011": {
        "group": "distillation-methods",
        "slug": "x-2011-high-purity-end-stages",
        "featured_case": "X-2011-V1",
        "guidance": (
            "Use this after mechanical/S-4012 or mechanical/X-2003 when a product must be pure to a few "
            "parts per million, and to see how many stages each further power of ten costs."
        ),
        "formulas_latex": [
            r"\text{bottom: } S = \frac{\alpha}{s}, \quad s > 1",
            r"\text{top: } S = \alpha s, \quad s < 1",
            r"\text{bottom: } k = \frac{x_2 (1 - s)}{\alpha - s}, \quad \text{top: } k = \frac{x_2 \alpha (1 - s)}{1 - \alpha s}",
            r"N = \frac{1}{\ln S} \ln \frac{x_1 - k}{x_2 - k}",
            r"N_d = \frac{\ln 10}{\ln S}",
            r"\text{bottom: } s_m = \frac{\alpha - r}{1 - r}, \quad \text{top: } s_m = \frac{1 - \alpha r}{\alpha (1 - r)}, \quad r = \frac{x_2}{x_1}",
        ],
    },
    "mechanical/X-2203": {
        "group": "distillation-methods",
        "slug": "x-2203-multicomponent-simple-distillation",
        "featured_case": "X-2203-V1",
        "guidance": (
            "Use this for a still without a column when the charge has more than two components. For two "
            "components and other end points take mechanical/X-2201."
        ),
        "formulas_latex": [
            r"\sum z_i \tau^{\alpha_i} = 1 - d",
            r"\varphi_i = 1 - \tau^{\alpha_i}",
            r"x_i = \frac{z_i \tau^{\alpha_i}}{1 - d}",
            r"y_i = \frac{z_i \varphi_i}{d}",
        ],
    },
    "mechanical/X-2302": {
        "group": "distillation-methods",
        "slug": "x-2302-heteroazeotrope-two-columns",
        "featured_case": "X-2302-V1",
        "guidance": (
            "Use this for butanol, butyl acetate, ethyl acetate and other solvents that form two liquids "
            "with water. The phase contents come from the solubility at the temperature of the decanter."
        ),
        "formulas_latex": [
            r"B_1 = F \frac{z_F - x_{\mathrm{B2}}}{x_{\mathrm{B1}} - x_{\mathrm{B2}}}, \quad B_2 = F - B_1",
            r"V_1 = \frac{B_1 (x_{\mathrm{B1}} - x_1) + F_1 (x_1 - z_F)}{x_1 - y_1}",
            r"V_2 = \frac{B_2 (x_2 - x_{\mathrm{B2}}) + F_2 (z_F - x_2)}{y_2 - x_2}",
            r"L_1 = V_1 + B_1 - F_1, \quad L_2 = V_2 + B_2 - F_2",
            r"F_1, F_2: \ \text{feed to that column}",
            r"\varphi_1 = \frac{B_1 x_{\mathrm{B1}}}{F z_F}",
            r"r_V = \frac{V_1 + V_2}{F}",
        ],
    },
    "mechanical/X-2308": {
        "group": "distillation-methods",
        "slug": "x-2308-inert-gas-carrier-distillation",
        "featured_case": "X-2308-V1",
        "guidance": (
            "Use this for high boilers that do not stand their boiling point and must not touch steam. "
            "Vacuum lowers the gas demand in proportion to the pressure."
        ),
        "formulas_latex": [
            r"r_G = \frac{P_1 - E p_1}{E p_1}",
            r"n_G = r_G \frac{m_A}{M}, \quad m_G = n_G M_G, \quad Q_N = 22.414\, n_G",
            r"g_A = \frac{m_G}{m_A}",
            r"m_L = n_G M \frac{p_2}{P_2 - p_2} \le m_A",
            r"\varphi = 1 - \frac{m_L}{m_A}",
        ],
    },
    "mechanical/X-2408": {
        "group": "distillation-methods",
        "slug": "x-2408-molecular-distillation-separation-factor",
        "featured_case": "X-2408-V1",
        "guidance": (
            "Use this to see if a short path still can separate two substances before a trial. The rate "
            "of evaporation comes from mechanical/X-2407."
        ),
        "formulas_latex": [
            r"\alpha = r_{\gamma} \frac{p_1}{p_2}",
            r"\alpha_M = \alpha \sqrt{\frac{M_2}{M_1}}",
            r"r_J = \alpha_M \frac{x}{1 - x}",
            r"y = \frac{\alpha_M x}{1 + (\alpha_M - 1) x}",
            r"N = \frac{1}{\ln \alpha_M} \ln \frac{y_w (1 - x)}{x (1 - y_w)}",
        ],
    },
    "mechanical/X-4010": {
        "group": "packed-columns",
        "slug": "x-4010-packed-column-pressure-profile",
        "featured_case": "X-4010-V1",
        "guidance": (
            "Use this for vacuum columns, where the gas is much thinner at the top than at the bottom, "
            "and to find the pressure and so the boiling point at each bed."
        ),
        "formulas_latex": [
            r"p_0 = P_0",
            r"q_i = \sqrt{p_{i-1}^2 + 2 g_i P_i h_i}",
            r"p_i = q_i + j_i",
            r"P_n = p_n, \quad \Delta p_t = P_n - P_0, \quad r_P = \frac{P_n}{P_0}",
            r"\Delta p_b = \sum_i (q_i - p_{i-1})",
            r"\Delta p_c = \sum_i (g_i h_i + j_i)",
        ],
    },
    "mechanical/X-4109": {
        "group": "packed-columns",
        "slug": "x-4109-liquid-maldistribution",
        "featured_case": "X-4109-V1",
        "guidance": (
            "Use this to judge what a poor distributor costs and if a tall bed should be split. The "
            "unevenness of the distributor itself is in mechanical/S-4109."
        ),
        "formulas_latex": [
            r"r_2 = \frac{1 - a r_1}{1 - a}",
            r"f(S, N) = \frac{1 - S}{e^{N (1 - S)} - S}, \quad f(1, N) = \frac{1}{1 + N}",
            r"\varphi_0 = f(S, N), \quad \varphi_1 = f \left( \frac{S}{r_1}, N \right), \quad \varphi_2 = f \left( \frac{S}{r_2}, N \right)",
            r"\varphi = a \varphi_1 + (1 - a) \varphi_2",
            r"\begin{gathered} N_e = \frac{1}{1 - S} \ln \left( \frac{1 - S}{\varphi} + S \right) \\ S = 1: \ N_e = \frac{1}{\varphi} - 1 \end{gathered}",
            r"\eta_N = \frac{N_e}{N}",
        ],
    },
    "mechanical/X-4205": {
        "group": "packed-columns",
        "slug": "x-4205-chimney-tray-collector",
        "featured_case": "X-4205-V1",
        "guidance": (
            "Use this for the collector between two beds, for a side draw and for the tray under a "
            "pump-around. Keep the level below the riser top at the highest liquid flow."
        ),
        "formulas_latex": [
            r"n_r = \left\lceil r_A \frac{D^2}{d_r^2} \right\rceil",
            r"u_r = \frac{4 Q_G}{n_r \pi d_r^2}",
            r"\Delta p = \zeta \rho_G \frac{u_r^2}{2}",
            r"h_g = \frac{d_r}{4}",
            r"A_L = \frac{\pi}{4} (D^2 - n_r d_r^2), \quad h_L = \frac{Q_L \tau}{A_L}",
            r"r_L = \frac{h_L}{h_r}, \quad \tau_m = \frac{h_r A_L}{Q_L}",
        ],
    },
    "mechanical/X-5004": {
        "group": "absorption-stripping",
        "slug": "x-5004-cocurrent-absorber",
        "featured_case": "X-5004-V1",
        "guidance": (
            "Use this when flooding or height rules out counterflow and one ideal stage is enough, or "
            "when a fast reaction takes the solute away. mechanical/S-4107 sizes a tower in counterflow."
        ),
        "formulas_latex": [
            r"S = \frac{m G}{L}",
            r"y_e = \frac{S y_1 + m x_1}{1 + S}",
            r"y_a = y_e + (y_1 - y_e) e^{-N_u (1 + S)}",
            r"N_u = \frac{1}{1 + S} \ln \frac{y_1 - y_e}{y_2 - y_e}",
            r"x_2 = x_1 + \frac{G (y_1 - y_a)}{L}",
            r"\eta = 1 - \frac{y_a}{y_1}",
            r"y_c = m x_1 + (y_1 - m x_1) \frac{1 - S}{e^{N_u (1 - S)} - S}",
        ],
    },
    "mechanical/X-5006": {
        "group": "absorption-stripping",
        "slug": "x-5006-two-absorbers-in-series",
        "featured_case": "X-5006-V1",
        "guidance": (
            "Use this when one tower would be too tall, or for a second tower behind an existing one, to "
            "see if fresh liquid to both is good enough or a transfer pump pays."
        ),
        "formulas_latex": [
            r"A(l) = \frac{l}{m G}",
            r"k(A, N) = \frac{A - 1}{A^{N + 1} - 1}, \quad k(1, N) = \frac{1}{N + 1}",
            r"\varphi_m = k(A(s_1 L), N_1), \quad \varphi_s = \varphi_m\, k(A((1 - s_1) L), N_2)",
            r"\varphi_c = k(A(L), N_1 + N_2), \quad \varphi_1 = k(A(L), N_1)",
            r"\varphi_b = \min_{s_1} \varphi_s \quad \text{at } s_b",
            r"r_{\varphi} = \frac{\varphi_s}{\varphi_c}",
        ],
    },
    "mechanical/X-5008": {
        "group": "absorption-stripping",
        "slug": "x-5008-multicomponent-gas-absorption",
        "featured_case": "X-5008-V1",
        "guidance": (
            "Use this for lean oil plants, for recovery of solvents from a gas mixture and to see what "
            "else a solvent picks up. The ratios come from mechanical/X-1301 or a chart, at the mean "
            "temperature."
        ),
        "formulas_latex": [
            r"n_A = V_0 \sum z_i \varphi_i, \quad V_1 = V_0 - n_A, \quad L_N = L_0 + n_A",
            r"V_2 = V_1 \left( \frac{V_0}{V_1} \right)^{1/N}, \quad r_1 = \frac{L_0 + V_2 - V_1}{V_1}",
            r"V_N = V_0 \left( \frac{V_1}{V_0} \right)^{1/N}, \quad r_N = \frac{L_N}{V_N}",
            r"A_1 = \frac{r_1}{K_i}, \quad A_N = \frac{r_N}{K_i}",
            r"A_e = \sqrt{A_N (A_1 + 1) + 0.25} - 0.5",
            r"\varphi_i = \frac{A_e^{N + 1} - A_e}{A_e^{N + 1} - 1}",
            r"y_i = \frac{z_i V_0 (1 - \varphi_i)}{V_1}",
        ],
    },
    "mechanical/X-5103": {
        "group": "absorption-stripping",
        "slug": "x-5103-penetration-surface-renewal",
        "featured_case": "X-5103-V1",
        "guidance": (
            "Use this to estimate a coefficient from bubbles or drops of known size, and to carry a "
            "measured coefficient from one gas to another."
        ),
        "formulas_latex": [
            r"t_c = \frac{d_b}{u_b}",
            r"\text{penetration: } k_L = 2 \sqrt{\frac{D}{\pi t_c}}",
            r"\text{renewal: } k_L = \sqrt{D s}",
            r"\text{film: } k_L = \frac{D}{\delta}",
            r"t_u = \frac{4 D}{\pi k_L^2}, \quad s_u = \frac{k_L^2}{D}, \quad \delta_u = \frac{D}{k_L}",
            r"k_2 = k_L \sqrt{\frac{D_2}{D}}, \quad k_3 = k_L \frac{D_2}{D}",
        ],
    },
    "mechanical/X-2013": {
        "group": "distillation-methods",
        "slug": "x-2013-best-reflux-ratio",
        "featured_case": "X-2013-V1",
        "guidance": (
            "Use this once the purity is fixed and before the column is sized. Costs in any currency "
            "work, as long as both use the same one and the tower cost is per year."
        ),
        "formulas_latex": [
            r"N(R): \ \text{closed form of X-2003}",
            r"V = D (R + 1)",
            r"C_N = c_N N \left( \frac{V}{V_0} \right)^n",
            r"C_V = c_V V t_a",
            r"C = C_N + C_V, \ \text{least at } R = R_b",
            r"f_R = \frac{R_b}{R_m}, \quad r_C = \frac{C_1}{C} - 1",
        ],
    },
    "mechanical/X-2210": {
        "group": "distillation-methods",
        "slug": "x-2210-batch-column-capacity",
        "featured_case": "X-2210-V1",
        "guidance": (
            "Use this to see if an existing batch column can make the year's quantity, or how much "
            "boil-up a new one needs. The mean reflux comes from mechanical/X-2204 or mechanical/X-2205."
        ),
        "formulas_latex": [
            r"t_D = \frac{d\, W_0 (R + 1)}{V}",
            r"t_B = t_D + t_s, \quad \eta_t = \frac{t_D}{t_B}",
            r"n_B = \left\lfloor \frac{t_a}{t_B} \right\rfloor, \quad P = n_B d\, W_0",
            r"P_m = \left\lfloor \frac{t_a}{t_s} \right\rfloor d\, W_0",
            r"n_w = \left\lceil \frac{P_w}{d\, W_0} \right\rceil",
            r"V_w = \frac{d\, W_0 (R + 1)}{t_a / n_w - t_s}",
        ],
    },
    "mechanical/X-3303": {
        "group": "tray-columns",
        "slug": "x-3303-valve-tray-layout",
        "featured_case": "X-3303-V1",
        "guidance": (
            "Use this after the diameter and the downcomer area are known. Take the active area without "
            "the rim and the calming zones, and check the hole factor against mechanical/S-4008."
        ),
        "formulas_latex": [
            r"n = \left\lfloor \frac{A_a}{t\, t_r} \right\rfloor",
            r"t_u = t_r \ \text{or} \ \frac{A_a}{n_w t}",
            r"t_n = \sqrt{\frac{t^2}{4} + t_u^2}",
            r"r_a = \frac{n \pi d_0^2}{4 A_a}, \quad r_T = \frac{n \pi d_0^2}{4 A_T}",
            r"u_0 = \frac{4 Q_V}{n \pi d_0^2}",
            r"F_0 = u_0 \sqrt{\rho_V}",
        ],
    },
    "mechanical/X-4203": {
        "group": "packed-columns",
        "slug": "x-4203-gas-inlet-distributor",
        "featured_case": "X-4203-V1",
        "guidance": (
            "Use this for the pipe that feeds vapour or gas below a packed bed. The bed itself evens the "
            "gas out only when its pressure loss is much larger than the velocity head of the inlet."
        ),
        "formulas_latex": [
            r"u_p = \frac{4 Q_G}{\pi D_p^2}, \quad p_u = \frac{\rho u_p^2}{2}",
            r"r_A = \frac{n_h d_h^2}{D_p^2}, \quad u_h = \frac{u_p}{r_A}",
            r"\frac{\sqrt{\Delta p_h} + \sqrt{\Delta p_h + k p_u}}{2} = \sqrt{\frac{\rho}{2}}\, \frac{u_h}{C_d}",
            r"s = \sqrt{1 + \frac{k p_u}{\Delta p_h}} - 1",
            r"r_m: \ r_A \ \text{at which } s = s_w",
            r"r_b = \frac{p_u}{\Delta p_b}",
        ],
    },
    "mechanical/X-6009": {
        "group": "gas-treating",
        "slug": "x-6009-physical-solvent-flash",
        "featured_case": "X-6009-V1",
        "guidance": (
            "Use this for water, methanol, propylene carbonate and similar solvents at high partial "
            "pressure of the gas. At low partial pressure an amine needs less solution: compare "
            "mechanical/X-6001."
        ),
        "formulas_latex": [
            r"n_1 = \eta V y_1, \quad L = \frac{n_1 H_1}{f y_1 P}",
            r"n_i = y_i \min \left( V, \frac{L P}{H_i} \right)",
            r"\begin{gathered} \sum \frac{n_i}{G + L p_j / H_i} = 1 \\ G = 0 \ \text{if} \ \sum \frac{n_i H_i}{L p_j} \le 1 \end{gathered}",
            r"g_i = \frac{n_i G}{G + L p_j / H_i}, \quad z = \frac{g_1}{G}",
            r"n_i \leftarrow n_i - g_i \ \text{for the next stage}",
            r"x_L = \frac{n_1}{L}, \quad y_L = \frac{H_1 x_L}{P}",
        ],
    },
    "mechanical/X-6109": {
        "group": "gas-treating",
        "slug": "x-6109-ammonia-soda-scrubber-balance",
        "featured_case": "X-6109-V1",
        "guidance": (
            "Use this to size tanks, blowers and the salt outlet of a scrubber with a soluble alkali. "
            "Limestone is in mechanical/X-6103, and hydrogen chloride with caustic soda in "
            "mechanical/X-6101."
        ),
        "formulas_latex": [
            r"m_2 = \eta m_1, \quad n = \frac{m_2}{64.06}",
            r"\begin{gathered} m_R = \frac{r_R z n M_R}{w_R} \\ \mathrm{NH_3}: \ z = 2, \ M_R = 17.031 \\ \mathrm{NaOH}: \ z = 2, \ M_R = 39.997 \\ \mathrm{Na_2CO_3}: \ z = 1, \ M_R = 105.99 \end{gathered}",
            r"\begin{gathered} m_3 = (1 - \psi) n M_3 \\ M_3 = 116.14 \ \mathrm{(NH_4)_2SO_3}, \ 126.04 \ \mathrm{Na_2SO_3} \end{gathered}",
            r"\begin{gathered} m_4 = \psi n M_4 \\ M_4 = 132.14 \ \mathrm{(NH_4)_2SO_4}, \ 142.04 \ \mathrm{Na_2SO_4} \end{gathered}",
            r"m_A = \frac{16.00\, \psi n}{0.2314\, \varepsilon_O}",
            r"m_B = \frac{m_3 + m_4}{w_S}",
            r"m_C = 44.01\, n \ \text{with carbonate, else } 0",
            r"g_R = \frac{m_R}{m_2}",
        ],
    },
    "mechanical/X-6305": {
        "group": "gas-treating",
        "slug": "x-6305-steam-stripping-water",
        "featured_case": "X-6305-V1",
        "guidance": (
            "Use this for solvents and other volatile substances in water. For air instead of steam take "
            "mechanical/X-6302 or mechanical/X-6303, and for ammonia mechanical/X-6304."
        ),
        "formulas_latex": [
            r"S = K r_S",
            r"\varphi = \frac{S - 1}{S^{N + 1} - 1}, \quad S = 1: \ \frac{1}{N + 1}",
            r"N_u = \frac{\ln [(S - 1) / \varphi_w + 1]}{\ln S} - 1",
            r"e_V = \frac{1 - \varphi}{r_S}",
            r"\begin{gathered} m_V = r_S m_W \\ m_H = \frac{m_W c_p (t_B - t_F)}{h_v} \\ m_S = m_V + m_H \end{gathered}",
            r"r_m = \frac{1 - \varphi}{K}",
        ],
    },
    "mechanical/X-6306": {
        "group": "gas-treating",
        "slug": "x-6306-vacuum-deaerator",
        "featured_case": "X-6306-V1",
        "guidance": (
            "Use this for water that must not be heated, such as injection water, resin beds or brewing "
            "water. Heating with steam instead is in mechanical/S-7006, nitrogen in mechanical/X-6307."
        ),
        "formulas_latex": [
            r"p_w: \ \text{vapour pressure of water at } t",
            r"n_O = \frac{Q_W c_O}{31.998}, \quad n_N = \frac{Q_W c_N}{28.014}",
            r"\sum \frac{n_i}{G + H_i Q_W (p_j - p_w)} = 1",
            r"g_i = \frac{n_i G}{G + H_i Q_W (p_j - p_w)}",
            r"Q_j = \frac{G R T}{p_j - p_w}",
            r"m_j = \sum g_i M_i + 18.015\, \frac{G p_w}{p_j - p_w}",
        ],
    },
    "mechanical/X-6307": {
        "group": "gas-treating",
        "slug": "x-6307-nitrogen-oxygen-stripping",
        "featured_case": "X-6307-V1",
        "guidance": (
            "Use this for solvents, oils, juice and water that take harm from oxygen. Take the solubility "
            "for the liquid at hand: organic liquids hold several times more oxygen than water."
        ),
        "formulas_latex": [
            r"c_e = \frac{\beta y_0 P \cdot 31.998}{R T}",
            r"G_T = \frac{\beta V_L}{E} \ln \frac{c_1 - c_e}{c_2 - c_e}",
            r"G_1 = \frac{\beta V_L}{E} \cdot \frac{c_1 - c_2}{c_2 - c_e}",
            r"\begin{gathered} \frac{c_2 - c_e}{c_1 - c_e} = \frac{S - 1}{S^{N + 1} - 1} \\ G_N = S \beta V_L \end{gathered}",
            r"G_m = \beta V_L \frac{c_1 - c_2}{c_1 - c_e}",
            r"g_T = \frac{G_T}{V_L} \cdot \frac{273.15}{T} \cdot \frac{P}{101.325}",
        ],
    },
    "mechanical/X-7004": {
        "group": "column-energy",
        "slug": "x-7004-vacuum-column-load",
        "featured_case": "X-7004-V1",
        "guidance": (
            "Use this before choosing a pump or an ejector for a vacuum column. The leakage of air comes "
            "from a pressure rise test or from the pump calculations."
        ),
        "formulas_latex": [
            r"n_G = \frac{m_L}{28.96} + \frac{m_G}{M_G}",
            r"n_V = n_G \frac{\sum p_i}{P - \sum p_i}",
            r"m_V = n_V \frac{\sum p_i M_i}{\sum p_i}",
            r"m_T = m_L + m_G + m_V, \quad M_m = \frac{m_T}{n_G + n_V}",
            r"Q_S = \frac{(n_G + n_V) R T}{P}",
            r"y_V = \frac{\sum p_i}{P}, \quad r_Q = \frac{P}{P - \sum p_i}",
        ],
    },
    "mechanical/X-7005": {
        "group": "column-energy",
        "slug": "x-7005-gravity-reflux-height",
        "featured_case": "X-7005-V1",
        "guidance": (
            "Use this for small columns with the condenser on top or on a platform, where the reflux runs "
            "back without a pump. If the height is not there, a pump and a control valve are needed."
        ),
        "formulas_latex": [
            r"w = \frac{4 m_R}{\rho \pi d^2}",
            r"\Delta p_R = \left( \frac{\lambda l}{d} + \Sigma \zeta \right) \frac{\rho w^2}{2}",
            r"h_m = \frac{\Delta p_C + \Delta p_R + \Delta p_V}{\rho g}",
            r"h = f_S h_m",
            r"m_m = m_R \sqrt{\frac{\rho g h_a - \Delta p_C}{\Delta p_R + \Delta p_V}}",
            r"r_m = \frac{m_m}{m_R}",
        ],
    },
    "mechanical/X-7104": {
        "group": "column-energy",
        "slug": "x-7104-double-effect-distillation",
        "featured_case": "X-7104-V1",
        "guidance": (
            "Use this to see if a second column at another pressure is worth a closer look. The duties of "
            "each column come from mechanical/X-7001 at its own pressure."
        ),
        "formulas_latex": [
            r"s_H q_C = (1 - s_H) q_R",
            r"Q = s_H F r_q q_R, \quad Q_1 = F q_R",
            r"r_Q = 1 - \frac{Q}{Q_1}",
            r"t_{\mathrm{C2}} = t_{\mathrm{R1}} + \Delta t_m",
            r"\ln \frac{P_2}{P_1} = \frac{h_v}{R} \left( \frac{1}{T_{\mathrm{C1}}} - \frac{1}{T_{\mathrm{C2}}} \right)",
            r"t_{\mathrm{R2}} = t_{\mathrm{C2}} + (t_{\mathrm{R1}} - t_{\mathrm{C1}}), \quad \Delta t_S = t_S - t_{\mathrm{R2}}",
        ],
    },
    "mechanical/X-7106": {
        "group": "column-energy",
        "slug": "x-7106-intermediate-reboiler-condenser",
        "featured_case": "X-7106-V1",
        "guidance": (
            "Use this when cheaper steam or waste heat is there below the temperature of the bottom, or "
            "when a cold column could give off part of its heat to a warmer refrigerant."
        ),
        "formulas_latex": [
            r"\frac{D}{F} = \frac{x_F - x_W}{x_D - x_W}, \quad \frac{W}{F} = 1 - \frac{D}{F}",
            r"\begin{gathered} \text{reboiler: } v_F = (R + 1) \frac{D}{F} - (1 - q) \\ \text{condenser: } v_F = (R + 1) \frac{D}{F} \end{gathered}",
            r"\begin{gathered} \text{reboiler: } v_m = f_M \frac{W}{F} \cdot \frac{x_I - x_W}{y_I - x_I} \\ y_I = \frac{\alpha x_I}{1 + (\alpha - 1) x_I} \end{gathered}",
            r"\begin{gathered} \text{condenser: } v_m = \frac{D}{F} \left( 1 + f_M \frac{x_D - x_I}{x_I - x_e} \right) \\ x_e = \frac{x_I}{\alpha - (\alpha - 1) x_I} \end{gathered}",
            r"s_Q = 1 - \frac{v_m}{v_F}",
            r"e = 1 - \frac{T_0}{T}",
            r"r_e = s_Q \left( \frac{e_I}{e_E} - 1 \right)",
        ],
    },
    "mechanical/X-7206": {
        "group": "column-energy",
        "slug": "x-7206-separation-factor-shift",
        "featured_case": "X-7206-V1",
        "guidance": (
            "Use this for a quick answer at a running column: what happens if I draw more, or if the feed "
            "changes. For a full recount with trays take mechanical/X-2012."
        ),
        "formulas_latex": [
            r"S = f_S \frac{x_D (1 - x_W)}{(1 - x_D) x_W}",
            r"z_F = d_u x_1 + (1 - d_u) x_2",
            r"x_1 = \frac{S x_2}{1 + (S - 1) x_2}",
            r"\varphi_L = \frac{d_u x_1}{z_F}",
            r"k_D = - \frac{x_1 - x_2}{d_u + (1 - d_u) \frac{x_2 (1 - x_2)}{x_1 (1 - x_1)}}",
            r"x_3 = \frac{S x_w}{1 + (S - 1) x_w}, \quad d_w = \frac{z_F - x_w}{x_3 - x_w}",
        ],
    },
    "mechanical/X-7302": {
        "group": "column-energy",
        "slug": "x-7302-column-data-reconciliation",
        "featured_case": "X-7302-V1",
        "guidance": (
            "Use this before evaluating a test run: efficiencies and duties from data that do not balance "
            "mislead. Average the readings over a steady period first."
        ),
        "formulas_latex": [
            r"e_F = \frac{D + W - F}{F}",
            r"e_C = \frac{D x_D + W x_W - F z_F}{F z_F}",
            r"\chi = \sum \left( \frac{v_f - v}{u} \right)^2 \rightarrow \text{least}",
            r"\begin{gathered} F_f = D_f + W_f \\ F_f z_f = D_f x_f + W_f x_b \end{gathered}",
            r"\begin{gathered} \text{flows: } u = u_Q v \\ \text{contents: } u = u_x \min (v, 1 - v) \end{gathered}",
            r"r_m = \max \frac{\left| v_f - v \right|}{u}",
        ],
    },
    "mechanical/X-7305": {
        "group": "column-energy",
        "slug": "x-7305-column-startup-time",
        "featured_case": "X-7305-V1",
        "guidance": (
            "Use this to plan a start-up or to see how large the reboiler must be to be ready in one "
            "shift. The time to reach purity afterwards needs a test."
        ),
        "formulas_latex": [
            r"\tau_F = \frac{m_L}{m_F}",
            r"C = m_L c_L + m_S c_S",
            r"\begin{gathered} \tau_H = \frac{C}{U\!A} \ln \frac{Q - U\!A (t_1 - t_0)}{Q - U\!A (t_2 - t_0)} \\ U\!A = 0: \ \tau_H = \frac{C (t_2 - t_1)}{Q} \end{gathered}",
            r"Q_L = U\!A (t_2 - t_0)",
            r"\tau_T = \frac{m_T h_v}{Q - Q_L}",
            r"\tau = \tau_F + \tau_H + \tau_T, \quad E = Q (\tau_H + \tau_T)",
        ],
    },
    "mechanical/X-1208": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1208-infinite-dilution-constants",
        "featured_case": "X-1208-V1",
        "guidance": (
            "Use this when a table or a measurement gives only the two limits. With an azeotrope or a "
            "measured point instead take mechanical/X-1207."
        ),
        "formulas_latex": [
            r"A_{12} = \ln \gamma_{1i}, \quad A_{21} = \ln \gamma_{2i}",
            r"\begin{gathered} \text{Wilson: } \ln \gamma_{1i} = 1 - \ln \Lambda_{12} - \Lambda_{21} \\ \ln \gamma_{2i} = 1 - \ln \Lambda_{21} - \Lambda_{12} \end{gathered}",
            r"\text{Margules: } \ln \gamma_1 = x_2^2 [A_{12} + 2 (A_{21} - A_{12}) x_1]",
            r"\text{van Laar: } \ln \gamma_1 = A_{12} \left( \frac{A_{21} x_2}{A_{12} x_1 + A_{21} x_2} \right)^2",
            r"\begin{gathered} s_1 = x_1 + \Lambda_{12} x_2, \quad s_2 = x_2 + \Lambda_{21} x_1 \\ b = \frac{\Lambda_{12}}{s_1} - \frac{\Lambda_{21}}{s_2} \end{gathered}",
            r"\ln \gamma_1 = - \ln s_1 + x_2 b, \quad \ln \gamma_2 = - \ln s_2 - x_1 b",
        ],
    },
    "mechanical/X-1210": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1210-vle-consistency-area",
        "featured_case": "X-1210-V1",
        "guidance": (
            "Use this on measured data before constants are fitted to them. It finds faults in the "
            "contents, not in the pressure."
        ),
        "formulas_latex": [
            r"g_i = \ln \frac{\gamma_1}{\gamma_2} = \ln \frac{y_i (1 - x_i) p_{2i}}{(1 - y_i) x_i p_{1i}}",
            r"g(x): \ \text{straight between the points}",
            r"\begin{gathered} A_p = \int \max (g, 0)\, dx \\ A_n = \int \max (-g, 0)\, dx \end{gathered}",
            r"A_d = A_p - A_n = \int_0^1 g\, dx",
            r"D_A = 100 \frac{\left| A_d \right|}{A_p + A_n}",
            r"\text{consistent: } D_A \le D_m",
        ],
    },
    "mechanical/X-2207": {
        "group": "distillation-methods",
        "slug": "x-2207-total-reflux-cycles",
        "featured_case": "X-2207-V1",
        "guidance": (
            "Use this for a small amount of light component that must be taken off very pure, with a "
            "simple control by level only. For a steady draw take mechanical/X-2204."
        ),
        "formulas_latex": [
            r"\frac{x_H}{1 - x_H} = \alpha^N \frac{x_S}{1 - x_S}",
            r"W x = H x_H + (W - H) x_S",
            r"W \leftarrow W - H, \quad x \leftarrow x_S",
            r"x_m = \frac{\sum x_H}{n_c}, \quad D = n_c H",
            r"\varphi_L = \frac{D x_m}{W_0 z}",
            r"t = n_c \left( \frac{H}{V} + t_e \right)",
        ],
    },
    "mechanical/X-2306": {
        "group": "distillation-methods",
        "slug": "x-2306-extractive-column-stages",
        "featured_case": "X-2306-V1",
        "guidance": (
            "Use this once a solvent is chosen and its effect on the relative volatility is known. The "
            "activity coefficients in the presence of the solvent come from mechanical/X-1201 or "
            "mechanical/X-1204."
        ),
        "formulas_latex": [
            r"D = F \frac{z_F - x_W}{x_D - x_W}",
            r"S = R D \frac{x_S}{1 - x_S}, \quad r_S = \frac{S}{F}",
            r"x_L = \frac{S}{S + R D + q F}",
            r"B = F - D + S, \quad x_B = \frac{S}{B}",
            r"R_m, N_U, N_L: \ \text{X-2003 with } \alpha_S",
            r"N = N_U + N_L",
        ],
    },
    "mechanical/X-3304": {
        "group": "tray-columns",
        "slug": "x-3304-two-pass-tray-areas",
        "featured_case": "X-3304-V1",
        "guidance": (
            "Use this for wide columns with much liquid, where a single weir would be overloaded. The "
            "downcomer area comes from the load of the liquid, see mechanical/X-3302."
        ),
        "formulas_latex": [
            r"\begin{gathered} \theta - \sin \theta = 2 \pi f_s \\ b_s = \frac{D}{2} \left( 1 - \cos \frac{\theta}{2} \right), \quad l_s = D \sin \frac{\theta}{2} \end{gathered}",
            r"\begin{gathered} \varphi + \sin \varphi = \pi f_c \\ b_c = D \sin \frac{\varphi}{2}, \quad l_c = D \cos \frac{\varphi}{2} \end{gathered}",
            r"l_F = \frac{D - 2 b_s - b_c}{2}",
            r"A_a = \frac{\pi}{4} D^2 f_a, \quad f_a = 1 - 2 f_s - f_c",
            r"q_s = \frac{Q_L}{2 l_s}, \quad q_c = \frac{Q_L}{2 l_c}",
            r"q_1 = \frac{Q_L}{l_1}",
        ],
    },
    "mechanical/X-3305": {
        "group": "tray-columns",
        "slug": "x-3305-tray-drain-holes",
        "featured_case": "X-3305-V1",
        "guidance": (
            "Use this for valve and bubble cap trays, which hold their liquid after a shutdown, and for "
            "seal pans and chimney trays. Sieve trays empty by themselves."
        ),
        "formulas_latex": [
            r"A_h = \frac{n_h \pi d_h^2}{4}, \quad r_A = \frac{A_h}{A}",
            r"t_D = \frac{2 A (\sqrt{h_0} - \sqrt{h_1})}{C_d A_h \sqrt{2 g}}",
            r"n_h = n \ \text{or from } t_w",
            r"V_L = A (h_0 - h_1)",
            r"Q_l = C_d A_h \sqrt{2 g h_0}",
            r"r_Q = \frac{Q_l}{Q_L}",
        ],
    },
    "mechanical/X-5011": {
        "group": "absorption-stripping",
        "slug": "x-5011-bubble-spray-absorber",
        "featured_case": "X-5011-V1",
        "guidance": (
            "Use this for simple absorbers without packing, where one phase is mixed and more height "
            "brings little. For stirred tanks take mechanical/S-5008."
        ),
        "formulas_latex": [
            r"N_G = \frac{K_y V_R}{G}",
            r"\text{bubble column: } y_2 = y_1 - (1 - e^{-N_G})(y_1 - m x_1)",
            r"\text{spray tower: } x_1 = x_2 + (1 - e^{-N_G m G / L}) \left( \frac{y_2}{m} - x_2 \right)",
            r"G (y_1 - y_2) = L (x_1 - x_2)",
            r"\eta = 1 - \frac{y_2}{y_1}",
            r"\frac{y_1 - m x_2}{y_2 - m x_2} = \frac{e^{N_G (1 - \lambda)} - \lambda}{1 - \lambda}, \quad \lambda = \frac{m G}{L}",
            r"V_w = \frac{N_G G}{K_y}",
        ],
    },
    "mechanical/X-5206": {
        "group": "absorption-stripping",
        "slug": "x-5206-caustic-co2-bed-height",
        "featured_case": "X-5206-V1",
        "guidance": (
            "Use this for flue gas samples, decarbonation of air and vents with caustic soda. Wetted area "
            "and coefficients come from mechanical/X-4101, and one point can be checked with "
            "mechanical/X-5203."
        ),
        "formulas_latex": [
            r"Y = \frac{y}{1 - y}, \quad G_i = G (1 - y_1)",
            r"c(Y) = c_B - \frac{2 G_i (Y - Y_2)}{u_L}",
            r"\mathrm{Ha} = \frac{\sqrt{k_2 c D_A}}{k_L}, \quad E_i = 1 + \frac{D_B c}{2 D_A c_i}",
            r"E = \frac{\mathrm{Ha}_e}{\tanh \mathrm{Ha}_e}, \quad \mathrm{Ha}_e = \mathrm{Ha} \sqrt{\frac{E_i - E}{E_i - 1}}",
            r"J = k_G \left( y P - \frac{c_i}{H} \right) = E k_L c_i",
            r"Z = \int_{Y_2}^{Y_1} \frac{G_i\, dY}{a J}",
            r"r = 1 - \frac{c_i}{H y P}",
        ],
    },
    "mechanical/X-7204": {
        "group": "column-energy",
        "slug": "x-7204-temperature-control-tray",
        "featured_case": "X-7204-V1",
        "guidance": (
            "Use this with three runs of a simulation or with test data to place the temperature sensor. "
            "What the temperature says about the content is in mechanical/X-7205."
        ),
        "formulas_latex": [
            r"a_i = \frac{t_{\mathrm{M}} - t_i}{s}, \quad b_i = \frac{t_i - t_{\mathrm{L}}}{s}",
            r"g_i = \min (\left| a_i \right|, \left| b_i \right|) \ \text{if } a_i b_i > 0, \ \text{else } 0",
            r"n_C: \ \text{largest } g_i, \quad r_C = \frac{g_i}{\max (\left| a_i \right|, \left| b_i \right|)}",
            r"n_S: \ \text{largest } \frac{\left| a_i + b_i \right|}{2}",
            r"k_i = \frac{t_{i+1} - t_{i-1}}{2}",
            r"n_T: \ \text{largest } \left| k_i \right|",
        ],
    },
    "mechanical/X-1002": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1002-wagner-vapor-pressure",
        "featured_case": "X-1002-V1",
        "guidance": (
            "Use this when a data book lists Wagner constants, and near the critical point, where Antoine "
            "constants fail. With Antoine constants take mechanical/X-1001, with the critical point alone "
            "mechanical/X-1003."
        ),
        "formulas_latex": [
            r"T_r = \frac{T}{T_c}, \quad \tau = 1 - T_r",
            r"\text{2.5-5: } \ln \frac{p_s}{P_c} = \frac{A \tau + B \tau^{1.5} + C \tau^{2.5} + D \tau^5}{T_r}",
            r"\text{3-6: } \ln \frac{p_s}{P_c} = \frac{A \tau + B \tau^{1.5} + C \tau^3 + D \tau^6}{T_r}",
            r"s_p = \frac{d \ln p_s}{dT}",
            r"p_s(t_P) = P",
        ],
    },
    "mechanical/X-1006": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1006-heat-at-boiling-point",
        "featured_case": "X-1006-V1",
        "guidance": (
            "Use this when no measured heat of vaporization is at hand. The value at another temperature "
            "follows from it with mechanical/X-1005."
        ),
        "formulas_latex": [
            r"T_{\mathrm{br}} = \frac{T_b}{T_c}, \quad \tau = 1 - T_{\mathrm{br}}, \quad p = \frac{P_c}{1\ \mathrm{bar}}",
            r"h_R = 1.093\, R T_b \frac{\ln p - 1.013}{0.93 - T_{\mathrm{br}}}",
            r"h_C = R T_b \frac{3.978\, T_{\mathrm{br}} - 3.958 + 1.555 \ln p}{1.07 - T_{\mathrm{br}}}",
            r"h_V = R T_b \frac{\tau^{0.38} \left[ \ln p - 0.513 + \frac{0.5066}{p T_{\mathrm{br}}^2} \right]}{\tau + (1 - \tau^{0.38}) \ln T_{\mathrm{br}}}",
            r"h_m = \frac{h_R + h_C + h_V}{3}",
            r"\delta_h = 100 \frac{\max h - \min h}{h_m}",
            r"h_s = \frac{h_m}{M}",
        ],
    },
    "mechanical/X-1007": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1007-acentric-factor",
        "featured_case": "X-1007-V1",
        "guidance": (
            "Use this to get the acentric factor for an equation of state, such as mechanical/X-1301, "
            "from two boiling points. With the normal boiling point alone mechanical/X-1003 gives it too."
        ),
        "formulas_latex": [
            r"T_7 = 0.7\, T_c",
            r"\ln p_7 = \ln p_a + \ln \frac{p_b}{p_a} \cdot \frac{1/T_a - 1/T_7}{1/T_a - 1/T_b}",
            r"\omega = - \log_{10} \frac{p_7}{P_c} - 1",
            r"\omega_a = \frac{\ln (p_a / P_c) - f_0(T_a / T_c)}{f_1(T_a / T_c)}",
            r"f_0 = 5.92714 - \frac{6.09648}{T_r} - 1.28862 \ln T_r + 0.169347\, T_r^6",
            r"f_1 = 15.2518 - \frac{15.6875}{T_r} - 13.4721 \ln T_r + 0.43577\, T_r^6",
        ],
    },
    "mechanical/X-1103": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1103-pure-liquid-surface-tension",
        "featured_case": "X-1103-V1",
        "guidance": (
            "Use this for the surface tension that tray and packing calculations ask for, such as "
            "mechanical/S-4001 and mechanical/X-4101. For a mixture go on with mechanical/X-1104."
        ),
        "formulas_latex": [
            r"T_r = \frac{T}{T_c}, \quad T_{\mathrm{br}} = \frac{T_b}{T_c}, \quad p = \frac{P_c}{1\ \mathrm{bar}}",
            r"Q = 0.1196 \left[ 1 + \frac{T_{\mathrm{br}} \ln (p / 1.01325)}{1 - T_{\mathrm{br}}} \right] - 0.279",
            r"\sigma_B = p^{2/3} T_c^{1/3} Q (1 - T_r)^{11/9}",
            r"\sigma_P = p^{2/3} T_c^{1/3} \frac{1.86 + 1.18 \omega}{19.05} \left( \frac{3.75 + 0.91 \omega}{0.291 - 0.08 \omega} \right)^{2/3} (1 - T_r)^{11/9}",
            r"\sigma_S = \sigma_0 \left( \frac{T_c - T}{T_c - T_0} \right)^{11/9}",
            r"s_{\sigma} = - \frac{11/9}{T_c - T}",
        ],
    },
    "mechanical/X-1104": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1104-mixture-surface-tension",
        "featured_case": "X-1104-V1",
        "guidance": (
            "Use this for mixtures of organic liquids, with the surface tensions of the components from "
            "tables or mechanical/X-1103."
        ),
        "formulas_latex": [
            r"V_i = \frac{M_i}{\rho_i}, \quad V_M = \sum_i x_i V_i",
            r"\varphi_i = \frac{x_i V_i}{V_M}",
            r"\sigma_M = \sum_i \sum_j \varphi_i \varphi_j \sqrt{\sigma_i \sigma_j} = \left( \sum_i \varphi_i \sqrt{\sigma_i} \right)^2",
            r"\sigma_x = \sum_i x_i \sigma_i",
        ],
    },
    "mechanical/X-1106": {
        "group": "absorption-stripping",
        "slug": "x-1106-chapman-enskog-diffusivity",
        "featured_case": "X-1106-V1",
        "guidance": (
            "Use this when the molecular data of both gases are in one table. Otherwise mechanical/X-1105 "
            "needs less and is as good."
        ),
        "formulas_latex": [
            r"\text{estimate: } \sigma_i = 0.244 \left( \frac{T_{\mathrm{ci}}}{p_{\mathrm{ci}}} \right)^{1/3}, \quad \varepsilon_i = 0.77\, T_{\mathrm{ci}}",
            r"\sigma_{12} = \frac{\sigma_1 + \sigma_2}{2}, \quad \varepsilon_{12} = \sqrt{\varepsilon_1 \varepsilon_2}, \quad T_s = \frac{T}{\varepsilon_{12}}",
            r"\begin{gathered} \Omega_D = 1.06036\, T_s^{-0.1561} + 0.193\, e^{-0.47635 T_s} \\ + 1.03587\, e^{-1.52996 T_s} + 1.76474\, e^{-3.89411 T_s} \end{gathered}",
            r"D_{12} = \frac{3}{8 n \sigma_{12}^2 \Omega_D} \sqrt{\frac{R T}{2 \pi} \left( \frac{1}{M_1} + \frac{1}{M_2} \right)}",
            r"n = \frac{P N_A}{R T}",
        ],
    },
    "mechanical/X-1108": {
        "group": "absorption-stripping",
        "slug": "x-1108-effective-diffusivity-mixture",
        "featured_case": "X-1108-V1",
        "guidance": (
            "Use this when a vapour diffuses through more than one gas. The coefficients of the pairs "
            "come from mechanical/X-1105 or mechanical/X-1106."
        ),
        "formulas_latex": [
            r"-c \frac{dy_A}{dz} = \sum_i \frac{y_i N_A - y_A N_i}{D_{\mathrm{Ai}}}",
            r"r_i = \frac{N_i}{N_A}",
            r"f_A = y_A \left( 1 + \sum_i r_i \right)",
            r"D_m = \frac{1 - f_A}{\sum_i (y_i - y_A r_i) / D_{\mathrm{Ai}}}",
            r"D_s = \frac{1 - y_A}{\sum_i y_i / D_{\mathrm{Ai}}}",
            r"i_m: \ \text{largest } \frac{y_i}{D_{\mathrm{Ai}}}",
        ],
    },
    "mechanical/X-1206": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1206-uniquac-activity-coefficients",
        "featured_case": "X-1206-V1",
        "guidance": (
            "Use this when UNIQUAC constants are published for the pairs. For NRTL or Wilson constants "
            "take mechanical/X-1204."
        ),
        "formulas_latex": [
            r"\tau_{\mathrm{ij}} = e^{-a_{\mathrm{ij}} / T}, \quad \tau_{\mathrm{ii}} = 1",
            r"\varphi_i = \frac{r_i x_i}{\sum_j r_j x_j}, \quad \theta_i = \frac{q_i x_i}{\sum_j q_j x_j}",
            r"u_i = \frac{r_i}{\sum_j r_j x_j}, \quad w_i = \frac{q_i}{\sum_j q_j x_j}",
            r"c_i = \ln u_i + 1 - u_i - 5 q_i \left( \ln \frac{u_i}{w_i} + 1 - \frac{u_i}{w_i} \right)",
            r"S_j = \sum_k \theta_k \tau_{\mathrm{kj}}",
            r"\ln \gamma_i = c_i + q_i \left( 1 - \ln S_i - \sum_j \frac{\theta_j \tau_{\mathrm{ij}}}{S_j} \right)",
            r"g_E = \sum_i x_i \ln \gamma_i",
        ],
    },
    "mechanical/X-1305": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1305-second-virial-coefficient",
        "featured_case": "X-1305-V1",
        "guidance": (
            "Use this for vapours at low and medium pressure, for example to see if the ideal gas is good "
            "enough in mechanical/X-1401. At higher pressure take mechanical/X-1301."
        ),
        "formulas_latex": [
            r"T_r = \frac{T}{T_c}, \quad B = \frac{R T_c}{P_c} (f_0 + \omega f_1)",
            r"\text{Tsonopoulos: } f_0 = 0.1445 - \frac{0.33}{T_r} - \frac{0.1385}{T_r^2} - \frac{0.0121}{T_r^3} - \frac{0.000607}{T_r^8}",
            r"f_1 = 0.0637 + \frac{0.331}{T_r^2} - \frac{0.423}{T_r^3} - \frac{0.008}{T_r^8}",
            r"\text{Pitzer-Curl: } f_0 = 0.1445 - \frac{0.33}{T_r} - \frac{0.1385}{T_r^2} - \frac{0.0121}{T_r^3}",
            r"f_1 = 0.073 + \frac{0.46}{T_r} - \frac{0.5}{T_r^2} - \frac{0.097}{T_r^3} - \frac{0.0073}{T_r^8}",
            r"\text{Abbott: } f_0 = 0.083 - \frac{0.422}{T_r^{1.6}}, \quad f_1 = 0.139 - \frac{0.172}{T_r^{4.2}}",
            r"Z = 1 + \frac{B P}{R T}, \quad V_m = \frac{Z R T}{P}, \quad \ln \varphi = \frac{B P}{R T}",
        ],
    },
    "mechanical/X-1109": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1109-stream-enthalpy",
        "featured_case": "X-1109-V1",
        "guidance": (
            "Use this for the streams in the heat balance of a column, all with the same reference "
            "temperature. The balance itself is mechanical/X-7006."
        ),
        "formulas_latex": [
            r"h_L = \sum_i x_i c_{L,i} (t - t_0) + h_E",
            r"h_V = \sum_i y_i \left[ h_i + c_{V,i} (t - t_0) \right]",
            r"\Delta h = h_V - h_L",
            r"h_S = (1 - \psi) h_L + \psi h_V",
            r"Q_S = F h_S",
        ],
    },
    "mechanical/X-1405": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1405-flash-with-duty",
        "featured_case": "X-1405-V1",
        "guidance": (
            "Use this when a heater or reboiler evaporates a part of a mixture. At a known temperature "
            "take mechanical/X-1403, without heat mechanical/X-1404."
        ),
        "formulas_latex": [
            r"K_i = \frac{\gamma_i\, p_i(t)}{P}",
            r"\sum_i \frac{z_i (K_i - 1)}{1 + \psi (K_i - 1)} = 0",
            r"x_i = \frac{z_i}{1 + \psi (K_i - 1)}, \quad y_i = K_i x_i",
            r"q = \sum_i z_i c_{L,i} (t - t_F) + \psi \sum_i y_i h_i",
            r"Q = F q",
        ],
    },
    "mechanical/X-2105": {
        "group": "distillation-methods",
        "slug": "x-2105-multicomponent-tray-to-tray",
        "featured_case": "X-2105-V1",
        "guidance": (
            "Use this to see what an existing or assumed column does with a mixture of several "
            "components. For the number of stages of a new column start with mechanical/S-4011."
        ),
        "formulas_latex": [
            r"\text{for one mole of feed: } L = R d \text{ above stage } N_F, \quad L = R d + q \text{ from it down}",
            r"V = (R + 1) d \text{ down to stage } N_F, \quad V = (R + 1) d - 1 + q \text{ below it}",
            r"y_{i,j} = \frac{\alpha_i x_{i,j}}{\sum_k \alpha_k x_{k,j}}",
            r"V_{j+1}\, y_{i,j+1} + L_{j-1}\, x_{i,j-1} + z_i\, [j = N_F] = V_j\, y_{i,j} + L_j\, x_{i,j}",
            r"\text{total condenser: } x_{D,i} = y_{i,1}",
            r"\varphi_i = \frac{d\, x_{D,i}}{z_i}",
            r"\delta_F = \max_i \left| x_{i,N_F} - z_i \right|",
        ],
    },
    "mechanical/X-2111": {
        "group": "distillation-methods",
        "slug": "x-2111-distillation-screening",
        "featured_case": "X-2111-V1",
        "guidance": (
            "Use this before any design, to compare plain distillation with a solvent or another "
            "pressure. Then go on with mechanical/X-2003 or, with a solvent, mechanical/X-2306."
        ),
        "formulas_latex": [
            r"S_F = \frac{x_D (1 - x_W)}{(1 - x_D)\, x_W}",
            r"N_m = \frac{\ln S_F}{\ln \alpha}",
            r"R_m = \frac{x_D - y_F}{y_F - x_F}, \quad y_F = \frac{\alpha x_F}{1 + (\alpha - 1) x_F}",
            r"\frac{D}{F} = \frac{x_F - x_W}{x_D - x_W}",
            r"v_F = (f_R R_m + 1) \frac{D}{F}, \quad q_F = v_F h_v",
            r"N_{\mathrm{mS}}, R_{\mathrm{mS}}, v_S: \text{ the same with } \alpha_S, \quad \delta_v = 100 \left( 1 - \frac{v_S}{v_F} \right)",
        ],
    },
    "mechanical/X-6108": {
        "group": "gas-treating",
        "slug": "x-6108-oxidation-air",
        "featured_case": "X-6108-V1",
        "guidance": (
            "Use this for the blower of a scrubber that makes gypsum or sulfate. The limestone itself is "
            "in mechanical/X-6103, the tank in mechanical/X-6106."
        ),
        "formulas_latex": [
            r"\mathrm{SO_3^{2-}} + 0.5\, \mathrm{O_2} \rightarrow \mathrm{SO_4^{2-}}",
            r"n = \frac{m_A}{64.06}, \quad m_O = 0.5 \cdot 32.00\, n\, (1 - f_N)",
            r"m_L = \frac{m_O}{0.2314\, \eta_O}",
            r"V_n = \frac{m_L}{28.96} \cdot 22.414",
            r"r_O = \frac{2 m_L \cdot 0.2314}{32.00\, n}",
            r"P_s = P_0 + \rho_s g h_s",
            r"u_G = \frac{4 m_L R T}{28.96\, P_m \pi D_T^2}, \quad P_m = \frac{P_0 + P_s}{2}",
        ],
    },
    "mechanical/X-7102": {
        "group": "column-energy",
        "slug": "x-7102-exergy-losses",
        "featured_case": "X-7102-V1",
        "guidance": (
            "Use this after mechanical/X-7101, to see which part of a column wastes the most: the "
            "exchangers, the coolant, the pressure drop or the stages."
        ),
        "formulas_latex": [
            r"E_S = Q_R \left( 1 - \frac{T_0}{T_S} \right)",
            r"E_R = Q_R T_0 \left( \frac{1}{T_R} - \frac{1}{T_S} \right)",
            r"E_C = Q_C T_0 \left( \frac{1}{T_W} - \frac{1}{T_C} \right)",
            r"E_W = Q_C \left( 1 - \frac{T_0}{T_W} \right)",
            r"E_P = V R T_0 \ln \frac{P_b}{P_t}",
            r"E_K = E_S - E_R - E_C - E_W - E_P - W_m",
            r"\begin{gathered} \eta_E = 100 \frac{W_m}{E_S} \\ \delta_E = 100 \frac{\max (E_R, E_C, E_W, E_P, E_K)}{E_S} \end{gathered}",
        ],
    },
    "mechanical/X-7307": {
        "group": "column-energy",
        "slug": "x-7307-quality-giveaway",
        "featured_case": "X-7307-V1",
        "guidance": (
            "Use this for a running column whose product is purer than it has to be. The stages of the "
            "column come from a test, mechanical/X-7206."
        ),
        "formulas_latex": [
            r"N(R, x_D): \text{ ideal stages, boiling feed on the best stage}",
            r"N(R_1, x_1) = N, \quad N(R_2, x_2) = N",
            r"\frac{D_i}{F} = \frac{x_F - x_W}{x_i - x_W}",
            r"v_i = (R_i + 1) \frac{D_i}{F}",
            r"\delta_v = 100 \left( 1 - \frac{v_2}{v_1} \right), \quad \delta_D = 100 \left( \frac{D_2}{D_1} - 1 \right)",
            r"Q_s = F (v_1 - v_2) h_v, \quad D_g = D_2 - D_1",
        ],
    },
    "mechanical/X-2009": {
        "group": "distillation-methods",
        "slug": "x-2009-ponchon-savarit",
        "featured_case": "X-2009-V1",
        "guidance": (
            "Use this when the heats of vaporization of the two components differ much, or when mixing "
            "heat matters. With constant flows mechanical/X-2003 is quicker."
        ),
        "formulas_latex": [
            r"H_D = h(x_D) + (R + 1) \left[ H(x_D) - h(x_D) \right]",
            r"\frac{D}{F} = \frac{x_F - x_W}{x_D - x_W}, \quad \frac{W}{F} = 1 - \frac{D}{F}",
            r"H_W = \frac{h_F - H_D\, D/F}{W/F}",
            r"\text{stage: } x_n \text{ in equilibrium with } y_n",
            r"\begin{gathered} y_{n+1}: \text{ where the line from } (x_n, h_n) \text{ to } (x_D, H_D) \\ \text{or, below the feed, to } (x_W, H_W) \text{ meets } H(y) \end{gathered}",
            r"R_m: \text{ smallest } R \text{ for which no tie line runs into the difference point}",
            r"q_C = \left[ H_D - h(x_D) \right] \frac{D}{F}, \quad q_R = q_C + h(x_D) \frac{D}{F} + h(x_W) \frac{W}{F} - h_F",
            r"Q = F q",
        ],
    },
    "mechanical/X-2303": {
        "group": "distillation-methods",
        "slug": "x-2303-residue-curve",
        "featured_case": "X-2303-V1",
        "guidance": (
            "Use this for azeotropic mixtures of three components, to see which products a column can "
            "reach from a feed. The constants come from mechanical/X-1204 or a data book."
        ),
        "formulas_latex": [
            r"\frac{dx_i}{d\xi} = x_i - y_i, \quad \xi = \ln \frac{1}{1 - e}",
            r"y_i = \frac{\gamma_i x_i p_i(t)}{P}, \quad \sum_i y_i = 1",
            r"x_{D,i} = \frac{z_i - (1 - e)\, x_i}{e}",
            r"a: \ \xi \to -\infty, \quad b: \ \xi \to +\infty",
        ],
    },
    "mechanical/X-2304": {
        "group": "distillation-methods",
        "slug": "x-2304-entrainer-screening",
        "featured_case": "X-2304-V1",
        "guidance": (
            "Use this to compare solvents for an azeotropic or close-boiling pair. The column with the "
            "chosen solvent follows with mechanical/X-2306."
        ),
        "formulas_latex": [
            r"x_1 = x_s (1 - x_3), \quad x_2 = (1 - x_s)(1 - x_3)",
            r"\sum_i \gamma_i x_i p_i(t) = P",
            r"\alpha = \frac{\gamma_1 p_1(t)}{\gamma_2 p_2(t)}",
            r"\alpha(x_w) = \alpha_w, \quad r_w = \frac{x_w}{1 - x_w}",
            r"\alpha(x_e) = 1",
            r"\alpha_3 = \frac{\gamma_3 p_3(t)}{\min \left[ \gamma_1 p_1(t), \gamma_2 p_2(t) \right]}",
        ],
    },
    "mechanical/X-2402": {
        "group": "distillation-methods",
        "slug": "x-2402-reactive-transformed-compositions",
        "featured_case": "X-2402-V1",
        "guidance": (
            "Use this at the start of a reactive column, to see if the reaction in equilibrium leaves a "
            "way past the azeotropes. With the transformed compositions go on as for ordinary "
            "distillation."
        ),
        "formulas_latex": [
            r"x_i = \frac{z_i + \nu_i \xi}{1 + \nu_T \xi}, \quad \nu_T = \sum_i \nu_i",
            r"\prod_i x_i^{\nu_i} = K_x",
            r"y_i = \frac{\alpha_i x_i}{\sum_j \alpha_j x_j}",
            r"X_i = \frac{\nu_k x_i - \nu_i x_k}{\nu_k - \nu_T x_k}",
            r"Y_i = \frac{\nu_k y_i - \nu_i y_k}{\nu_k - \nu_T y_k}",
            r"\delta_X = \max_i \left| Y_i - X_i \right|",
        ],
    },
    "mechanical/X-5009": {
        "group": "absorption-stripping",
        "slug": "x-5009-solvent-comparison",
        "featured_case": "X-5009-V1",
        "guidance": (
            "Use this at the start of a design with several candidate solvents. The loop with the chosen "
            "one follows with mechanical/X-5007."
        ),
        "formulas_latex": [
            r"Y = \frac{y}{1 - y}, \quad G_C = G (1 - y_1), \quad n = G_C (Y_1 - Y_2)",
            r"x_m = \frac{y_1}{m_i}, \quad X_m = \frac{x_m}{1 - x_m}",
            r"L_i = \frac{f_L\, n M_i}{X_m}, \quad V_i = \frac{L_i}{\rho_i}",
            r"S_i = M_i G_C (1 + Y_2) \frac{p_i}{P - p_i}",
            r"Q_i = L_i c_i \Delta T_i + n H_i",
            r"i_V, i_S, i_Q: \text{ smallest } V_i, S_i, Q_i",
        ],
    },
    "mechanical/X-5304": {
        "group": "absorption-stripping",
        "slug": "x-5304-falling-film-absorber",
        "featured_case": "X-5304-V1",
        "guidance": (
            "Use this for gases that dissolve with much heat, such as hydrogen chloride or ammonia. "
            "Without cooling take mechanical/X-5301."
        ),
        "formulas_latex": [
            r"Y = \frac{y}{1 - y}, \quad n_A = G (1 - y_1)(Y_1 - Y_2)",
            r"Q = n_A H_A - L c_L (t_2 - t_1)",
            r"\Delta y_m = \frac{(y_1 - y_{\mathrm{e1}}) - (y_2 - y_{\mathrm{e2}})}{\ln \frac{y_1 - y_{\mathrm{e1}}}{y_2 - y_{\mathrm{e2}}}}",
            r"\Delta T_m = \frac{(t_1 - t_{\mathrm{W2}}) - (t_2 - t_{\mathrm{W1}})}{\ln \frac{t_1 - t_{\mathrm{W2}}}{t_2 - t_{\mathrm{W1}}}}",
            r"A_m = \frac{n_A}{K_y \Delta y_m}",
            r"A_Q = \frac{Q}{U \Delta T_m}, \quad A = \max (A_m, A_Q)",
            r"m_W = \frac{Q}{c_W (t_{\mathrm{W2}} - t_{\mathrm{W1}})}, \quad c_W = 4.18\ \mathrm{kJ/(kg\,K)}",
            r"l_T = \frac{A}{\pi d_i n_T}, \quad \Gamma = \frac{L}{\pi d_i n_T}",
        ],
    },
    "mechanical/X-5306": {
        "group": "absorption-stripping",
        "slug": "x-5306-absorber-intercooler",
        "featured_case": "X-5306-V1",
        "guidance": (
            "Use this when mechanical/X-5301 shows that the liquid becomes too warm. It takes one cooler; "
            "a second one can be tried by hand from its outlet."
        ),
        "formulas_latex": [
            r"Y = \frac{y}{1 - y}, \quad X = \frac{x}{1 - x}",
            r"Y_{n+1} = Y_2 + l_G (X_n - X_2)",
            r"t = t_a + \frac{H_A (X - X_a)}{c_L}, \quad a: \text{ top or cooler}",
            r"m(t) = m\, \exp \left[ \frac{H_A}{R} \left( \frac{1}{T_2} - \frac{1}{T} \right) \right]",
            r"\text{stage: } Y_n \text{ in equilibrium with } X_n \text{ at } t(X_n)",
            r"k_u: \text{ smallest } N_K",
            r"q_K = l_G c_L (t_v - t_K), \quad Q_K = G_C q_K",
        ],
    },
    "mechanical/X-2102": {
        "group": "distillation-methods",
        "slug": "x-2102-underwood-distributing",
        "featured_case": "X-2102-V1",
        "guidance": (
            "Use this when a component boils between the two keys. With neighbouring keys "
            "mechanical/S-4011 gives the same reflux together with the stages."
        ),
        "formulas_latex": [
            r"\sum_i \frac{\alpha_i f_i}{\alpha_i - \theta} = F (1 - q_F), \quad \text{one root } \theta \text{ between each two neighbours}",
            r"\sum_i \frac{\alpha_i d_i}{\alpha_i - \theta_j} = V_m \text{ for every root } \theta_j",
            r"d_L = \varphi_L f_L, \quad d_H = (1 - \varphi_H) f_H",
            r"\alpha_i > \alpha_L: \ d_i = f_i, \quad \alpha_i < \alpha_H: \ d_i = 0",
            r"D = \sum_i d_i, \quad R_m = \frac{V_m}{D} - 1",
        ],
    },
    "mechanical/X-2103": {
        "group": "distillation-methods",
        "slug": "x-2103-gilliland-fits",
        "featured_case": "X-2103-V1",
        "guidance": (
            "Use this when the least reflux and the least stages are known. They come from "
            "mechanical/S-4011 or, with components between the keys, from mechanical/X-2102."
        ),
        "formulas_latex": [
            r"X_G = \frac{R - R_m}{R + 1}, \quad Y_G = \frac{N - N_m}{N + 1}",
            r"\text{Molokanov: } Y_G = 1 - \exp \left[ \frac{1 + 54.4 X_G}{11 + 117.2 X_G} \cdot \frac{X_G - 1}{\sqrt{X_G}} \right]",
            r"\text{Eduljee: } Y_G = 0.75 \left( 1 - X_G^{0.5668} \right)",
            r"\text{Liddle: } Y_G = 0.545827 - 0.591422 X_G + \frac{0.002743}{X_G}",
            r"N = \frac{Y_G + N_m}{1 - Y_G}",
            r"\delta_N = \max N - \min N, \quad f_R = \frac{R}{R_m}",
        ],
    },
    "mechanical/X-3001": {
        "group": "tray-columns",
        "slug": "x-3001-ultimate-capacity",
        "featured_case": "X-3001-V1",
        "guidance": (
            "Use this to see how much a revamp with high-capacity trays can gain at most. The usual "
            "design starts from mechanical/S-4001."
        ),
        "formulas_latex": [
            r"F_u = \frac{1}{1 + 1.4 \sqrt{\frac{\rho_l - \rho_v}{\rho_v}}}",
            r"C_1 = 0.445 (1 - F_u) \left( \frac{\sigma}{\rho_l - \rho_v} \right)^{0.25} - 1.4 u_L",
            r"C_2 = 0.356 (1 - F_u) \left( \frac{\sigma}{\rho_l - \rho_v} \right)^{0.25}",
            r"C_u = \min (C_1, C_2), \quad u_u = C_u \sqrt{\frac{\rho_l - \rho_v}{\rho_v}}",
            r"u_L = u_u \frac{Q_l}{Q_v}",
            r"D_u = \sqrt{\frac{4 Q_v}{\pi (1 - x_d) u_u}}",
            r"\eta_u = 100 \frac{Q_v}{(1 - x_d) \frac{\pi D^2}{4} u_u}",
        ],
    },
    "mechanical/X-3103": {
        "group": "tray-columns",
        "slug": "x-3103-froth-height",
        "featured_case": "X-3103-V1",
        "guidance": (
            "Use this for the liquid that counts in the pressure loss and the mass transfer of a sieve "
            "tray. The froth height shows if the tray spacing is enough."
        ),
        "formulas_latex": [
            r"u_a = \frac{Q_v}{A_a}, \quad K_s = u_a \sqrt{\frac{\rho_v}{\rho_l - \rho_v}}",
            r"\varphi_e = \exp \left( -4.257 K_s^{0.91} \right), \quad K_s \text{ in ft/s}",
            r"\begin{gathered} h_L = \varphi_e \left[ h_w + C_l \left( \frac{Q_l}{l_w \varphi_e} \right)^{2/3} \right] \\ C_l = 0.362 + 0.317\, e^{-3.5 h_w}, \quad \text{in inch and gal/min} \end{gathered}",
            r"h_F = \frac{h_L}{\varphi_e}",
            r"\Delta p_L = \rho_l g h_L",
            r"t_L = \frac{A_a h_L}{Q_l}, \quad t_V = \frac{h_F - h_L}{u_a}",
            r"\eta_H = 100 \frac{h_F}{H_t}",
        ],
    },
    "mechanical/X-3204": {
        "group": "tray-columns",
        "slug": "x-3204-sieve-tray-mass-transfer",
        "featured_case": "X-3204-V1",
        "guidance": (
            "Use this for a mixture without measured efficiencies. The clear liquid comes from "
            "mechanical/X-3103; mechanical/X-3203 adds the liquid that is not mixed on wide trays."
        ),
        "formulas_latex": [
            r"\varphi_e = \exp \left( -4.257 K_s^{0.91} \right), \quad K_s = u_a \sqrt{\frac{\rho_v}{\rho_l - \rho_v}} \text{ in ft/s}",
            r"t_V = \frac{(1 - \varphi_e) h_L}{\varphi_e u_a}, \quad t_L = \frac{A_a h_L}{Q_l}",
            r"k_G = \frac{1030 \sqrt{D_v} \left( f_s - 0.842 f_s^2 \right)}{\sqrt{h_L}}, \quad h_L \text{ in cm}",
            r"k_L = 78.8 \sqrt{D_l} (F_s + 0.425), \quad F_s = u_a \sqrt{\rho_v}",
            r"\begin{gathered} N_G = k_G t_V, \quad N_L = k_L t_L \\ \frac{1}{N_{\mathrm{OG}}} = \frac{1}{N_G} + \frac{\lambda}{N_L} \end{gathered}",
            r"E_p = 100 \left( 1 - e^{-N_{\mathrm{OG}}} \right)",
            r"E_o = 100 \frac{\ln \left[ 1 + \frac{E_p}{100} (\lambda - 1) \right]}{\ln \lambda}",
            r"r_L = 100 \frac{\lambda}{N_L} N_{\mathrm{OG}}",
        ],
    },
    "mechanical/X-4106": {
        "group": "packed-columns",
        "slug": "x-4106-film-unit-heights",
        "featured_case": "X-4106-V1",
        "guidance": (
            "Use this for a first height of a packed scrubber with one of the listed packings. The "
            "transfer units come from mechanical/S-4107."
        ),
        "formulas_latex": [
            r"H_G = 0.3048\, \alpha \frac{G^\beta}{L^\Gamma} \sqrt{\mathrm{Sc}_g}, \quad G, L \text{ in } \mathrm{lb/(h\,ft^2)}",
            r"H_L = 0.3048\, \varphi \left( \frac{L}{\mu_l} \right)^b \sqrt{\mathrm{Sc}_l}, \quad \mu_l \text{ in } \mathrm{lb/(h\,ft)}",
            r"\mathrm{Sc}_g = \frac{\mu_g}{\rho_g D_g}, \quad \mathrm{Sc}_l = \frac{\mu_l}{\rho_l D_l}",
            r"H_t = H_G + \frac{H_L}{A_f}",
            r"s_L = 100 \frac{H_L}{A_f H_t}, \quad Z = N_t H_t",
        ],
    },
    "mechanical/X-5104": {
        "group": "absorption-stripping",
        "slug": "x-5104-mass-transfer-shapes",
        "featured_case": "X-5104-V1",
        "guidance": (
            "Use this for simple surfaces, such as a drying plate, a dissolving pipe wall or a "
            "wetted-wall column. For packing take mechanical/X-4101."
        ),
        "formulas_latex": [
            r"\mathrm{Re} = \frac{u l \rho}{\mu}, \quad \mathrm{Sc} = \frac{\mu}{\rho D_{\mathrm{AB}}}",
            r"\begin{gathered} \text{plate: } \mathrm{Sh} = 0.664\, \mathrm{Re}^{1/2} \mathrm{Sc}^{1/3}, \quad \mathrm{Re} < 3 \cdot 10^5 \\ \mathrm{Sh} = 0.036\, \mathrm{Re}^{4/5} \mathrm{Sc}^{1/3}, \quad \mathrm{Re} \ge 3 \cdot 10^5 \end{gathered}",
            r"\text{cylinder: } \mathrm{Sh} = 0.281\, \mathrm{Re}^{0.6} \mathrm{Sc}^{0.44}, \quad 400 < \mathrm{Re} < 25000",
            r"\text{tube: } \mathrm{Sh} = 0.023\, \mathrm{Re}^{0.83} \mathrm{Sc}^{0.44}, \quad 2000 < \mathrm{Re} < 3500",
            r"\text{tube: } \mathrm{Sh} = 0.023\, \mathrm{Re}^{0.83} \mathrm{Sc}^{1/3}, \quad 4000 < \mathrm{Re} < 70000",
            r"k_c = \frac{\mathrm{Sh}\, D_{\mathrm{AB}}}{l}, \quad N_A = k_c \Delta c, \quad n_A = N_A A",
        ],
    },
    "mechanical/X-6104": {
        "group": "gas-treating",
        "slug": "x-6104-scrubber-power",
        "featured_case": "X-6104-V1",
        "guidance": (
            "Use this for a budget before the fans and pumps are chosen. The limestone and the gypsum "
            "follow with mechanical/X-6103."
        ),
        "formulas_latex": [
            r"S = \frac{e_S}{429.92} \text{ in lb/MMBtu}",
            r"f_H = \frac{q_h}{10550.56}",
            r"P_s = 1000 \cdot 0.0112\, e^{0.155 S} f_C f_H P_g",
            r"f_C = 1 \text{ (bituminous)}, \ 1.05 \text{ (subbituminous)}, \ 1.07 \text{ (lignite)}",
            r"s_P = \frac{P_s}{10 P_g}, \quad W_a = \frac{P_s t_a}{1000}, \quad C_a = 1000 W_a c_e",
            r"w_S = \frac{10^6 P_s}{P_g q_h e_S}",
        ],
    },
    "mechanical/X-7201": {
        "group": "column-energy",
        "slug": "x-7201-tray-liquid-lag",
        "featured_case": "X-7201-V1",
        "guidance": (
            "Use this before tuning the level and temperature control of a tray column. The slow answer "
            "of the compositions follows with mechanical/X-7202."
        ),
        "formulas_latex": [
            r"h_c = 0.75 \left( \frac{Q_l}{l_w} \right)^{2/3} \text{ in m}, \quad Q_l \text{ in } \mathrm{m^3/s}",
            r"V_L = \varphi_e A_a h_w + A_a h_c",
            r"\tau_L = \frac{dV_L}{dQ_l} = \frac{2}{3} \cdot \frac{A_a h_c}{Q_l}",
            r"\theta_L = N_T \tau_L",
            r"1 - e^{-s} \sum_{k=0}^{N_T - 1} \frac{s^k}{k!} = 0.1 \text{ and } 0.9, \quad s = \frac{t}{\tau_L}",
            r"t_p = \frac{N_T V_L}{Q_l}",
        ],
    },
    "mechanical/X-7202": {
        "group": "column-energy",
        "slug": "x-7202-column-time-constants",
        "featured_case": "X-7202-V1",
        "guidance": (
            "Use this to plan how long a test or a step in the plant must last. The start-up of the "
            "column is mechanical/X-7305."
        ),
        "formulas_latex": [
            r"\tau_1 = \frac{\sum_j M_j \Delta x_j}{D \Delta x_D + B \Delta x_B}",
            r"\Delta x_j: \text{ change of the stages for a little more reflux at the same boilup}",
            r"S = \frac{x_D}{1 - x_D} \cdot \frac{1 - x_B}{x_B}",
            r"I_s = \frac{D x_D (1 - x_D) + B x_B (1 - x_B)}{F}",
            r"\begin{gathered} \tau_s = \frac{M_I / \ln S + M_D x_D (1 - x_D) + M_B x_B (1 - x_B)}{F I_s} \\ M_I = (N - 1) M_i \end{gathered}",
            r"\tau_2 = \frac{N}{2 \ln S} \cdot \frac{M_I}{L_R}",
            r"t_{95} = \ln 20 \cdot \tau_1",
        ],
    },
    "mechanical/X-7203": {
        "group": "column-energy",
        "slug": "x-7203-column-gains-rga",
        "featured_case": "X-7203-V1",
        "guidance": (
            "Use this to choose the control scheme of a column whose two products both matter. With one "
            "product under control mechanical/X-7204 finds the tray for the temperature."
        ),
        "formulas_latex": [
            r"g_{11} = \frac{\Delta x_D}{\Delta l_F}, \quad g_{21} = \frac{\Delta x_B}{\Delta l_F}, \quad v_F \text{ fixed}",
            r"g_{12} = \frac{\Delta x_D}{\Delta v_F}, \quad g_{22} = \frac{\Delta x_B}{\Delta v_F}, \quad l_F \text{ fixed}",
            r"\lambda_{\mathrm{LV}} = \frac{1}{1 - \frac{g_{12} g_{21}}{g_{11} g_{22}}}",
            r"\lambda_{\mathrm{DV}} = \frac{1}{1 - \frac{(g_{11} + g_{12}) g_{21}}{g_{11} (g_{21} + g_{22})}}",
            r"\lambda_s = \frac{2}{N} \cdot \frac{l_F (l_F + 1)}{(1 - x_D) D/F + x_B B/F}",
        ],
    },
    "mechanical/X-1215": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1215-regular-solution",
        "featured_case": "X-1215-V1",
        "guidance": (
            "Use this when no equilibrium data exist for two nonpolar liquids. With data, "
            "mechanical/X-1207 fits a model that is far more exact."
        ),
        "formulas_latex": [
            r"\varphi_1 = \frac{x_1 V_1}{x_1 V_1 + x_2 V_2}, \quad \delta_m = \varphi_1 \delta_1 + \varphi_2 \delta_2",
            r"\ln \gamma_i = \frac{V_i (\delta_i - \delta_m)^2}{R T}",
            r"\ln \gamma_A = \frac{V_1 (\delta_1 - \delta_2)^2}{R T}, \quad \ln \gamma_B = \frac{V_2 (\delta_1 - \delta_2)^2}{R T}",
            r"x_c = \frac{V_2}{V_1 + \sqrt{V_1^2 - V_1 V_2 + V_2^2}}",
            r"T_c = \frac{2 x_c (1 - x_c) V_1^2 V_2^2 (\delta_1 - \delta_2)^2}{R \left[ x_c V_1 + (1 - x_c) V_2 \right]^3}",
        ],
    },
    "mechanical/X-1307": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1307-poynting-correction",
        "featured_case": "X-1307-V1",
        "guidance": (
            "Use this for equilibrium constants above some 10 bar. The fugacity coefficients of the "
            "vapour come from mechanical/X-1301."
        ),
        "formulas_latex": [
            r"\begin{gathered} F_P = \exp \left[ \frac{V_1 \left( 1 - e^{-\kappa (P - p_s)} \right)}{\kappa R T} \right] \\ \kappa = 0: \quad F_P = \exp \left[ \frac{V_1 (P - p_s)}{R T} \right] \end{gathered}",
            r"f_L = p_s \varphi_s F_P",
            r"K = \frac{\gamma f_L}{\varphi_v P}, \quad K_R = \frac{p_s}{P}",
            r"\delta_K = 100 \left( \frac{K}{K_R} - 1 \right)",
        ],
    },
    "mechanical/X-1308": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1308-acid-dimers",
        "featured_case": "X-1308-V1",
        "guidance": (
            "Use this for acetic, formic or propionic acid at low pressure. The activity coefficients "
            "follow with mechanical/X-1203."
        ),
        "formulas_latex": [
            r"p_M = \frac{2 y_1 P}{1 + \sqrt{1 + 4 K_D (2 - y_1) y_1 P}}",
            r"p_D = K_D p_M^2",
            r"\eta_D = 100 \frac{2 p_D}{p_M + 2 p_D}",
            r"\varphi_1 = \frac{p_M}{y_1 P}, \quad \varphi_2 = \frac{P - p_M - p_D}{(1 - y_1) P}",
            r"Z = \frac{P}{P + p_D}",
            r"\varphi_s = \frac{2}{1 + \sqrt{1 + 4 K_D p_s}}, \quad K_1 = \frac{\gamma_1 p_s \varphi_s}{\varphi_1 P}",
            r"\delta_K = 100 \left( \frac{\varphi_s}{\varphi_1} - 1 \right)",
        ],
    },
    "mechanical/X-1506": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1506-henry-mixed-solvent",
        "featured_case": "X-1506-V1",
        "guidance": (
            "Use this for a gas over a blend of solvents. The units of the constants are converted with "
            "mechanical/X-1502."
        ),
        "formulas_latex": [
            r"\ln H_m = \sum_j x_j \ln H_j + b x_1 x_2",
            r"H_a = \sum_j x_j H_j",
            r"x_g = \frac{p}{H_m}, \quad X_g = \frac{x_g}{1 - x_g}",
        ],
    },
    "mechanical/X-3307": {
        "group": "tray-columns",
        "slug": "x-3307-tray-revamp",
        "featured_case": "X-3307-V1",
        "guidance": (
            "Use this for a first look at a revamp. The capacity factors come from mechanical/S-4001 or "
            "from the maker of the trays."
        ),
        "formulas_latex": [
            r"r_T = \frac{C_2 A_2 \eta_2}{C_1 A_1 \eta_1}",
            r"r_D = \frac{3600 u_d A_d}{Q_l}",
            r"F_2 = F \frac{\min (r_T, r_D)}{r_V}",
            r"\delta_F = 100 \left( \frac{F_2}{F} - 1 \right)",
            r"\delta_1 = 100 \left( \frac{\eta_2}{\eta_1} - 1 \right)",
        ],
    },
    "mechanical/X-5107": {
        "group": "absorption-stripping",
        "slug": "x-5107-maxwell-stefan",
        "featured_case": "X-5107-V1",
        "guidance": (
            "Use this when two vapours leave a liquid together. For one gas mechanical/X-1101 gives the "
            "coefficient and mechanical/X-5101 the transfer through both films."
        ),
        "formulas_latex": [
            r"c_t = \frac{P}{R T}",
            r"c_t \frac{dy_i}{dz} = \sum_j \frac{y_i N_j - y_j N_i}{D_{\mathrm{ij}}}, \quad N_3 = 0",
            r"\frac{N_1}{D_2} + \frac{N_2}{D_3} = \frac{c_t}{L} \ln \frac{1 - y_A - y_B}{1 - y_1 - y_2}",
            r"N_A = \frac{c_t D_2}{L} \ln \frac{1 - y_A}{1 - y_1}, \quad N_B = \frac{c_t D_3}{L} \ln \frac{1 - y_B}{1 - y_2}",
        ],
    },
    "mechanical/X-5109": {
        "group": "absorption-stripping",
        "slug": "x-5109-membrane-contactor",
        "featured_case": "X-5109-V1",
        "guidance": (
            "Use this to size a degassing module. Steam or vacuum towers for the same task are "
            "mechanical/X-6301 and mechanical/X-6303."
        ),
        "formulas_latex": [
            r"u = \frac{4 Q_l}{n \pi d_i^2}, \quad \mathrm{Re} = \frac{u d_i}{\nu}, \quad \mathrm{Gz} = \frac{u d_i^2}{D_l l}",
            r"k_l = 1.62\, \mathrm{Gz}^{1/3} \frac{D_l}{d_i}",
            r"k_m = \frac{2 D_g \varepsilon}{\tau (d_o - d_i)}",
            r"\frac{1}{K_l} = \frac{1}{k_l} + \frac{d_i}{H_c d_m k_m} + \frac{d_i}{H_c d_o k_g}, \quad d_m = \frac{d_o - d_i}{\ln (d_o / d_i)}",
            r"A_i = n \pi d_i l, \quad N_l = \frac{K_l A_i}{Q_l}",
            r"\eta_R = 100 \left( 1 - e^{-N_l} \right), \quad r_L = 100 \frac{K_l}{k_l}",
        ],
    },
    "mechanical/X-5204": {
        "group": "absorption-stripping",
        "slug": "x-5204-order-m-reaction",
        "featured_case": "X-5204-V1",
        "guidance": (
            "Use this for reactions such as the oxidation of sulphite. First order with gas left in the "
            "bulk is mechanical/X-5201; a second reactant that runs short is mechanical/X-5203."
        ),
        "formulas_latex": [
            r"\mathrm{Ha} = \frac{1}{k_L} \sqrt{\frac{2}{m + 1} \cdot \frac{D_l r_i}{c_i}}",
            r"D_l \frac{d^2 c}{dz^2} = r_i \left( \frac{c}{c_i} \right)^m, \quad c(0) = c_i, \ c(D_l / k_L) = 0",
            r"\int_0^1 \frac{du}{\sqrt{\mathrm{Ha}^2 u^{m+1} + E^2 - \mathrm{Ha}^2}} = 1",
            r"N_p = k_L c_i, \quad N_g = E N_p, \quad N_f = \mathrm{Ha}\, N_p",
            r"\delta_f = 100 \left( \frac{N_f}{N_g} - 1 \right), \quad n_g = N_g A",
        ],
    },
    "mechanical/X-6010": {
        "group": "gas-treating",
        "slug": "x-6010-hot-carbonate",
        "featured_case": "X-6010-V1",
        "guidance": ("Use this for a first balance of a hot carbonate unit. Amine units are mechanical/X-6001."),
        "formulas_latex": [
            r"\mathrm{CO_2 + K_2CO_3 + H_2O = 2\, KHCO_3}",
            r"n_C = G \frac{y_1 - y_2}{1 - y_2}, \quad \eta_C = 100 \frac{n_C}{G y_1}",
            r"m_l = \frac{138.205\, n_C}{w (X_2 - X_1)}, \quad Q_l = \frac{m_l}{\rho_l}",
            r"V_C = 22.414 \frac{n_C}{Q_l}, \quad m_w = 18.015\, n_C",
            r"w_B = \frac{2 \cdot 100.115\, w X_2}{138.205 + 44.010\, w X_2}",
            r"Q_R = \frac{q_R \cdot 44.010\, n_C}{3.6}",
        ],
    },
    "mechanical/X-6011": {
        "group": "gas-treating",
        "slug": "x-6011-amine-makeup",
        "featured_case": "X-6011-V1",
        "guidance": (
            "Use this for the yearly budget of an amine unit and to size the cleaning of the solution. "
            "The circulation follows with mechanical/X-6001."
        ),
        "formulas_latex": [
            r"m_G = \frac{Q_g t_a}{10^6} \left( c_V + \frac{c_D c_A}{\rho_l} \right)",
            r"Q_P = \frac{m_S}{x_S c_A}",
            r"m_P = Q_P c_A \left[ 1 - \eta_S x_S - \eta_F (1 - x_S) \right] \frac{t_a}{24}, \quad \eta_F = 1 \text{ with cleaning, else } 0",
            r"m_A = m_G + V_L c_A + m_B \frac{t_a}{24} + m_P",
            r"t_S = \frac{x_S c_A V}{m_S}",
            r"r_A = 100 \frac{m_A}{V c_A}, \quad C_a = m_A c_e",
        ],
    },
    "mechanical/X-2208": {
        "group": "distillation-methods",
        "slug": "x-2208-batch-holdup",
        "featured_case": "X-2208-V1",
        "guidance": (
            "Use this for small batches in a tall column. Without hold-up mechanical/X-2201 gives the "
            "plain batch column."
        ),
        "formulas_latex": [
            r"y_{j+1} = \frac{R}{R + 1} x_j + \frac{x_D}{R + 1}, \quad y_j = \frac{\alpha x_j}{1 + (\alpha - 1) x_j}",
            r"\begin{gathered} W x_W + H_S \sum_j x_j + H_D x_D = W_0 x_F \text{ at the start} \\ W = W_0 - (N - 1) H_S - H_D \end{gathered}",
            r"d \left( W x_W + H_S \sum_j x_j + H_D x_D \right) = x_D \, dW",
            r"D = W_1 - W_2, \quad t = \frac{(R + 1) D}{V_b}",
            r"\eta_L = 100 \frac{D x_M}{W_0 x_F}",
        ],
    },
    "mechanical/X-3105": {
        "group": "tray-columns",
        "slug": "x-3105-entrainment-efficiency",
        "featured_case": "X-3105-V1",
        "guidance": (
            "Use this after mechanical/S-4006 has given the entrainment. The liquid that falls the other "
            "way is mechanical/X-3106."
        ),
        "formulas_latex": [
            r"r_E = \frac{\psi}{1 - \psi}",
            r"E_C = \frac{E}{1 + r_E E}, \quad E = \frac{E_M}{100}",
            r"\frac{E \lambda g}{g - 1 + E} = (1 + r_E) g - r_E",
            r"E_W = 100 \frac{g - 1}{\lambda - 1}, \quad \lambda = 1: \ E_W = 100 E_C",
            r"\delta_E = 100 \left( 1 - \frac{E_W}{E_M} \right), \quad N_W = N_T \frac{\ln \left[ 1 + E (\lambda - 1) \right]}{\ln g}",
        ],
    },
    "mechanical/X-3106": {
        "group": "tray-columns",
        "slug": "x-3106-weeping-efficiency",
        "featured_case": "X-3106-V1",
        "guidance": ("Use this when a sieve tray runs near its weep point, which mechanical/S-4005 gives."),
        "formulas_latex": [
            r"\Lambda = \frac{\lambda}{1 - w}, \quad E = \frac{E_M}{100}",
            r"g = \frac{1 - E + E \Lambda}{1 + w E \Lambda}",
            r"E_W = 100 \frac{g - 1}{\lambda - 1}, \quad \lambda = 1: \ E_W = 100 \frac{E (1 - w)}{1 - w + w E}",
            r"\delta_E = 100 \left( 1 - \frac{E_W}{E_M} \right)",
            r"N_W = N_T \frac{\ln \left[ 1 + E (\lambda - 1) \right]}{\ln g}, \quad \lambda = 1: \ N_W = N_T \frac{E_M}{E_W}",
        ],
    },
    "mechanical/X-3107": {
        "group": "tray-columns",
        "slug": "x-3107-hydraulic-gradient",
        "featured_case": "X-3107-V1",
        "guidance": (
            "Use this for wide trays with much liquid. If the holes at the inlet pass no vapour, take two "
            "passes with mechanical/X-3304."
        ),
        "formulas_latex": [
            r"u = \frac{Q_l}{b h_L}, \quad R_h = \frac{b h_F}{b + 2 h_F}, \quad \Delta_h = \frac{f u^2 z_L}{g R_h}",
            r"h(s) = h_L + \Delta_h \left( \frac{1}{2} - s \right)",
            r"v(s) = \sqrt{\frac{\Delta p_T - \rho_l g h(s)}{\Delta p_d}} \text{ or } 0",
            r"\int_0^1 v(s) \, ds = 1",
            r"r_1 = v(0), \quad r_2 = v(1), \quad r_G = \frac{\rho_l g \Delta_h}{\Delta p_d}",
        ],
    },
    "mechanical/X-3109": {
        "group": "tray-columns",
        "slug": "x-3109-seal-pan",
        "featured_case": "X-3109-V1",
        "guidance": (
            "Use this for the pan under the lowest tray. The gap under the other downcomers is mechanical/X-3108."
        ),
        "formulas_latex": [
            r"h_c = \left( \frac{Q_l}{1.84\, l_w} \right)^{2/3} \text{ in m}, \quad Q_l \text{ in } \mathrm{m^3/s}",
            r"h_g = \frac{1}{2 g} \left( \frac{Q_l}{C_a l_a h_a} \right)^2",
            r"h_P = h_w + h_c, \quad h_D = h_P + h_g + \frac{\Delta p_T}{\rho_l g}",
            r"\eta_D = 100 \frac{h_D}{H_d}",
            r"h_S = h_w - \frac{\Delta p_T}{\rho_l g} \cdot \frac{A_d}{A_d + A_p}, \quad h_E = h_S - h_a",
            r"\Delta p_S = \rho_l g (h_w - h_a) \frac{A_d + A_p}{A_d}",
        ],
    },
    "mechanical/X-7007": {
        "group": "column-energy",
        "slug": "x-7007-thermosiphon-head",
        "featured_case": "X-7007-V1",
        "guidance": (
            "Use this for the first layout of a vertical thermosiphon reboiler. The duty comes from mechanical/X-7001."
        ),
        "formulas_latex": [
            r"B = \frac{\rho_l}{\rho_v} - 1, \quad m_c = \frac{m_v}{x_o}",
            r"\rho_o = \frac{\rho_l}{1 + x_o B}, \quad \rho_t = \rho_l \frac{\ln (1 + x_o B)}{x_o B}",
            r"\Delta p_H = g \left( \rho_l H_l - \rho_t L_t - \rho_o H_r \right)",
            r"\Delta p_H = \left[ \Delta p_1 + \Delta p_2 \left( 1 + \frac{x_o B}{2} \right) + \Delta p_3 (1 + x_o B) \right] \left( \frac{m_c}{m_r} \right)^2",
            r"r_c = \frac{1}{x_o} - 1, \quad \varepsilon_o = 100 \frac{x_o (1 + B)}{1 + x_o B}",
        ],
    },
    "mechanical/X-1009": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1009-vapor-pressure-data",
        "guidance": (
            "Use this for the vapour pressure or the boiling point of a common substance when you have no "
            "constants. The Antoine constants fit the inputs of mechanical/X-1001 and the bubble point and "
            "flash calculations: choose kPa and log10 there and temperatures in °C. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/X-1010": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1010-critical-data",
        "guidance": (
            "Use this for the critical constants and the acentric factor that mechanical/X-1301 and "
            "mechanical/X-1003 ask for. The names are plain English with underscores; when a name is not in "
            "the table, the reply gives the closest ones. It is part of the hosted service."
        ),
    },
    "mechanical/X-1209": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1209-binary-regression",
        "guidance": (
            "Use this when you have measured boiling points or pressures of two substances. Check the data "
            "first with mechanical/X-1210; then use the constants in mechanical/X-1204 or in the flash "
            "calculations. It is part of the hosted service."
        ),
    },
    "mechanical/X-1211": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1211-binary-parameters",
        "guidance": (
            "Use this before mechanical/X-1204: constant_12, constant_21 and the nonrandomness are its "
            "constants for the pair at this temperature. Try NRTL first; if the table has no pair, the reply "
            "names the models that have it. It is part of the hosted service."
        ),
    },
    "mechanical/X-1212": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1212-unifac-activity",
        "guidance": (
            "Use this only when there are no measured constants: try mechanical/X-1211 first. The result is "
            "an estimate, good for a first look at a new mixture. It is part of the hosted service."
        ),
    },
    "mechanical/X-1214": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1214-liquid-liquid-split",
        "guidance": (
            "Use this to see whether a pair forms two layers and what they hold, for example for the "
            "decanter of mechanical/X-2302. Take constants that were fitted to solubilities where you can. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/X-1304": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1304-interaction-parameters",
        "guidance": (
            "Use this for the interaction parameters that mechanical/X-1301 asks for with gases and "
            "hydrocarbons under pressure. Give a temperature and a liquid as well to see the bubble point "
            "with and without the parameter. It is part of the hosted service."
        ),
    },
    "mechanical/X-1407": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1407-three-phase-flash",
        "guidance": (
            "Use this when water and organic liquids are together, or when mechanical/X-1212 warns of two "
            "liquids. For a mixture that surely forms one liquid mechanical/X-1403 is enough. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/X-1408": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1408-high-pressure-flash",
        "guidance": (
            "Use this for hydrocarbons and gases above about 5 bar, where Raoult no longer holds. Below "
            "that, and for polar substances, take mechanical/X-1403 or mechanical/X-1407. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/X-1503": {
        "group": "vapor-liquid-equilibrium",
        "slug": "x-1503-henry-data",
        "guidance": (
            "Use this for common gases in clean water between 0 °C and 60 °C. For other units or other "
            "solvents convert with mechanical/X-1501; for salt water continue with mechanical/X-1502. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/X-2104": {
        "group": "distillation-methods",
        "slug": "x-2104-shortcut-with-properties",
        "guidance": (
            "Use this for the first size of a column with hydrocarbons or other substances that behave "
            "alike: names, flows, two keys and a pressure are enough. If you have your own volatilities take "
            "mechanical/S-4011. Check the result with mechanical/X-2106. It is part of the hosted service."
        ),
    },
    "mechanical/X-2106": {
        "group": "distillation-methods",
        "slug": "x-2106-bubble-point-column",
        "guidance": (
            "Use this after mechanical/X-2104: enter its stages, feed stage, reflux and distillate, then "
            "change them until the products fit. The largest flow of vapour sizes the diameter, for example "
            "with mechanical/S-4001. It is part of the hosted service."
        ),
    },
    "mechanical/X-2107": {
        "group": "distillation-methods",
        "slug": "x-2107-nonideal-column",
        "guidance": (
            "Use this for alcohols, ketones, esters and water, where relative volatilities change along the "
            "column. For hydrocarbons mechanical/X-2106 is enough. Start with a generous reflux and few "
            "stages. It is part of the hosted service."
        ),
    },
    "mechanical/X-2108": {
        "group": "distillation-methods",
        "slug": "x-2108-side-draw-column",
        "guidance": (
            "Use this when a column has more than one feed, a side draw or a heat exchanger between the "
            "ends. First run it without draws and exchangers, then add them one by one. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/X-2209": {
        "group": "distillation-methods",
        "slug": "x-2209-batch-cuts",
        "guidance": (
            "Use this to plan the fractions of a batch column: change amounts and reflux of the cuts until "
            "the products are pure enough and the slop cuts small. For two substances with rising reflux see "
            "mechanical/X-2205. It is part of the hosted service."
        ),
    },
    "mechanical/X-2405": {
        "group": "distillation-methods",
        "slug": "x-2405-reactive-distillation",
        "guidance": (
            "Use this when a reversible liquid reaction and distillation share one column. Run the column "
            "without a reaction in mechanical/X-2108 first, then compare several places of the catalyst and "
            "several reflux ratios: more reflux does not always give more conversion. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/X-3306": {
        "group": "tray-columns",
        "slug": "x-3306-sieve-tray-design",
        "guidance": (
            "Use this for the first complete design of a sieve tray column. Read the three chart values for "
            "a guessed diameter, run it, and read them again for the diameter it returns. For a single check "
            "use mechanical/S-4003 to mechanical/S-4006. It is part of the hosted service."
        ),
    },
    "mechanical/X-4110": {
        "group": "packed-columns",
        "slug": "x-4110-rate-based-packing",
        "guidance": (
            "Use this when film heights are known and no plate height is at hand, or to see which film holds "
            "the resistance. For absorbers and strippers with dilute gases use mechanical/X-4102. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/X-4209": {
        "group": "packed-columns",
        "slug": "x-4209-packed-column-design",
        "guidance": (
            "Use this for the first complete design of an absorber, stripper, scrubber or packed "
            "distillation column. Find the transfer units or ideal stages first, for example with "
            "mechanical/X-5001 or mechanical/S-4011. It is part of the hosted service."
        ),
    },
    "mechanical/X-5208": {
        "group": "absorption-stripping",
        "slug": "x-5208-reactive-absorber",
        "guidance": (
            "Use this when the solvent holds a reactant, such as caustic soda or an amine far from "
            "saturation, and the reaction and the heat change along the packing. For one place in the column "
            "use mechanical/X-5203; without a reaction use mechanical/X-5302. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/X-5302": {
        "group": "absorption-stripping",
        "slug": "x-5302-absorber-temperature",
        "guidance": (
            "Use this when a gas sets much heat free in water, or when hot dry gas meets a cold solvent. "
            "Start with mechanical/X-5301 for the least liquid; come here for the height of the packing and "
            "the place of the bulge. It is part of the hosted service."
        ),
    },
    "mechanical/X-6013": {
        "group": "gas-treating",
        "slug": "x-6013-amine-unit",
        "guidance": (
            "Use this for the first heat and mass balance of a whole amine unit, and to see how approach, "
            "loadings and reflux trade against each other. For one piece of equipment use mechanical/X-6001, "
            "mechanical/X-6003 or mechanical/X-6004. It is part of the hosted service."
        ),
    },
    "mechanical/X-7108": {
        "group": "column-energy",
        "slug": "x-7108-column-heat-integration",
        "guidance": (
            "Use this to see whether a column can live on the spare heat of a process or feed its condenser "
            "heat into it. A column fits above or below the pinch, never across it; the search over a shift "
            "tells how far its pressure has to move. It is part of the hosted service."
        ),
    },
    "mechanical/X-2401": {
        "group": "distillation-methods",
        "slug": "x-2401-reactive-tray-holdup",
        "featured_case": "X-2401-V1",
        "guidance": (
            "Use this first when a reaction shall run in a column. The equilibrium limit is mechanical/X-2402."
        ),
        "formulas_latex": [
            r"H_l = N_r V_t c_l",
            r"\mathrm{Da} = \frac{k_f H_l}{F}, \quad t_c = \frac{H_l}{F}",
            r"\varphi = \frac{x_C x_D}{x_A x_B K_x}",
            r"r_x = x_A x_B (1 - \varphi)",
            r"n_r = k_f H_l r_x, \quad s_r = 100 \frac{n_r}{F}",
            r"V_n = \frac{n_R}{k_f N_r c_l r_x}",
            r"h_L = \frac{V_t}{A_a}, \quad h_n = \frac{V_n}{A_a}",
        ],
    },
    "mechanical/X-2403": {
        "group": "distillation-methods",
        "slug": "x-2403-kinetic-residue-curve",
        "featured_case": "X-2403-V1",
        "guidance": (
            "Use this to see which products a reactive column with a slow reaction can reach. Take a "
            "point near each product you want."
        ),
        "formulas_latex": [
            r"\frac{dx_i}{d\tau} = x_i - y_i + \mathrm{Da}\, r \left( \nu_i - \nu_T x_i \right), \quad \nu_T = \sum_i \nu_i",
            r"y_i = \frac{\alpha_i x_i}{\sum_j \alpha_j x_j}",
            r"r = \prod_{\nu_i < 0} x_i^{|\nu_i|} - \frac{1}{K_x} \prod_{\nu_i > 0} x_i^{\nu_i}",
            r"\frac{d \ln H}{d\tau} = \mathrm{Da}\, r\, \nu_T - 1, \quad r_H = 100 \frac{H}{H_0}",
            r"\xi = \int_0^{\tau} \mathrm{Da}\, r \frac{H}{H_0} \, d\tau",
            r"e: \ \tau \to \infty, \quad \frac{dx_i}{d\tau} = 0",
        ],
    },
    "mechanical/X-2409": {
        "group": "distillation-methods",
        "slug": "x-2409-short-path-yield",
        "featured_case": "X-2409-V1",
        "guidance": ("Use this to size a short path still. The largest rate at one point is mechanical/X-2407."),
        "formulas_latex": [
            r"K_i = \frac{E p_i}{\sqrt{2 \pi R T M_i}}",
            r"\frac{dn_i}{dA} = -K_i \frac{n_i}{\sum n}",
            r"n_i = n_{\mathrm{i0}} \, e^{-K_i s}, \quad dA = \sum n \, ds",
            r"A_f = \sum_i \frac{n_{\mathrm{i0}} \left( 1 - e^{-K_i s} \right)}{K_i} + n_3 s",
            r"Y_i = 100 \left( 1 - e^{-K_i s} \right), \quad \beta = \frac{K_1}{K_2}",
            r"m_D = m_F \frac{w_1 Y_1 + w_2 Y_2}{100}, \quad m_R = m_F - m_D",
            r"\begin{gathered} w_D = \frac{m_F w_1 Y_1}{100 \, m_D} \\ w_R = \frac{m_F w_1 (100 - Y_1)}{100 \, m_R} \end{gathered}",
        ],
    },
    "mechanical/X-5207": {
        "group": "absorption-stripping",
        "slug": "x-5207-amine-rate-constants",
        "featured_case": "X-5207-V1",
        "guidance": ("Put the overall constant into the Hatta number of mechanical/X-5201 or X-5203."),
        "formulas_latex": [
            r"k_{\mathrm{ov}} = k_a + k_h, \quad t_h = \frac{1000 \ln 2}{k_{\mathrm{ov}}}",
            r"k_h = k_{\mathrm{OH}} c_{\mathrm{OH}}, \quad \log_{10} k_{\mathrm{OH}} = 13.635 - \frac{2895}{T}",
            r"\text{mea: } \log_{10} \frac{k_a}{c_A} = 10.99 - \frac{2152}{T}",
            r"\text{dea\_hikita: } \log_{10} \frac{k_a}{c_A^2} = 12.41 - \frac{2775}{T}",
            r"\text{dea, dipa: } k_a = \frac{c_A}{\frac{1}{k_2} + \frac{1}{k_W c_W + k_B c_{\mathrm{OH}} + k_A c_A}}",
            r"\begin{array}{lrrrr} & k_2 & k_W & k_B & k_A \\ \text{dea} & 5800 & 5.34 & 70500 & 228 \\ \text{dipa} & 5300 & 0.813 & 41700 & 144.6 \end{array}",
            r"\text{tea: } k_a = 2.9 \, c_A, \quad \text{mdea: } k_a = 4.8 \, c_A",
            r"k_{2a} = \frac{k_a}{c_A}",
        ],
    },
    "mechanical/X-6008": {
        "group": "gas-treating",
        "slug": "x-6008-capture-equivalent-work",
        "featured_case": "X-6008-V1",
        "guidance": (
            "Take the reboiler duty from mechanical/X-6003 or from a test. Compare processes by the "
            "equivalent work, not by the heat alone."
        ),
        "formulas_latex": [
            r"w_e = w_H + w_C + w_p",
            r"w_H = \eta_t \frac{t_r + \Delta T - t_k}{t_r + \Delta T + 273.15} \, q_r",
            r"w_C = 14.85 - 3.48 \ln P_s, \quad 1 < P_s < 20 \text{ bar}",
            r"w_p = w_P \quad \text{or} \quad w_p = \frac{v_s \Delta p_P}{10 \, \eta_P}",
            r"e_C = \frac{1000 \, w_e}{3.6 \, M}, \quad q_t = \frac{q_r}{M}",
            r"P_v = \frac{e_C m_C}{1000}, \quad \delta_P = 100 \frac{P_v}{P_g}",
        ],
    },
    "mechanical/X-6102": {
        "group": "gas-treating",
        "slug": "x-6102-packed-scrubber-cost",
        "featured_case": "X-6102-V1",
        "guidance": (
            "Size the tower with mechanical/X-4106 and take the alkali from mechanical/X-6101. Prices "
            "must all be of the same year."
        ),
        "formulas_latex": [
            r"\begin{gathered} H_T = 1.40 H_p + 1.02 D + 2.81 \\ S_T = \pi D \left( H_T + \frac{D}{2} \right) \text{ in ft} \end{gathered}",
            r"C_T = 115 \, S_T f_M i_p, \quad S_T \text{ in } \mathrm{ft^2}",
            r"\begin{gathered} C_E = C_T + C_K + C_X \\ C_P = 1.18 \, C_E, \quad C_I = 2.20 \, C_P \end{gathered}",
            r"P_e = \frac{1}{1000 \, \eta} \left( \frac{Q_g \Delta p_g}{3600} + \frac{Q_l \Delta p_l}{3.6} \right)",
            r"C_L = \frac{t_a}{16} (1.15 w_O + 2 w_M)",
            r"\begin{gathered} C_S = P_e t_a c_e, \quad C_A = m_a t_a c_a \\ C_W = Q_b t_a (c_w + c_b) \end{gathered}",
            r"C_D = C_L + C_S + C_A + C_W",
            r"f_R = \frac{i (1 + i)^n}{(1 + i)^n - 1}",
            r"C_N = 0.60 \, C_L + (0.04 + f_R) C_I, \quad C_Y = C_D + C_N",
        ],
    },
    "mechanical/X-7304": {
        "group": "column-energy",
        "slug": "x-7304-gamma-scan",
        "featured_case": "X-7304-V1",
        "guidance": (
            "Use this to read a scan of a tray column or a packed bed. The pressure loss gives a second "
            "opinion: mechanical/X-7303."
        ),
        "formulas_latex": [
            r"r_N = \frac{N_m - N_b}{N_v - N_b}",
            r"\rho_m = \rho_v + \frac{\ln (1 / r_N)}{\mu_m L_i}",
            r"\varphi_l = 100 \frac{\rho_m - \rho_v}{\rho_l - \rho_v}, \quad h_L = \frac{h_F \varphi_l}{100}",
            r"r_f = e^{-\mu_m (\rho_l - \rho_v) L_i}",
            r"\sigma_{\rho} = \frac{1}{\mu_m L_i} \sqrt{\frac{N_m}{t_z (N_m - N_b)^2} + \frac{N_v}{t_z (N_v - N_b)^2}}",
            r"f_w = e^{-2 \mu_w \rho_w s_w}",
            r"A_v = \frac{H_d d^2}{1000 \, \Gamma f_w} \, e^{\mu_m \rho_v L_i}, \quad A_m = \frac{A_v}{r_N}",
        ],
    },
    "mechanical/X-2109": {
        "group": "distillation-methods",
        "slug": "x-2109-dividing-wall-column",
        "guidance": (
            "Use this for a first look at whether one column with a dividing wall can replace two columns, "
            "and for the split of liquid and vapour at the wall. For the least vapour of one ordinary column "
            "use mechanical/X-2102. It is part of the hosted service."
        ),
    },
    "mechanical/X-2305": {
        "group": "distillation-methods",
        "slug": "x-2305-extractive-reflux-window",
        "guidance": (
            "Use this after the solvent is chosen with mechanical/X-2304 and before a simulation with "
            "mechanical/X-2107. It tells how much solvent is needed at least and which reflux ratios work. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/X-3009": {
        "group": "tray-columns",
        "slug": "x-3009-valve-tray-diagram",
        "guidance": (
            "Use this for the performance diagram of a tray with F1 valves after its layout is fixed, for "
            "example with mechanical/X-3303. For sieve trays use mechanical/S-4009. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/X-4005": {
        "group": "packed-columns",
        "slug": "x-4005-wallis-plot-flooding",
        "featured_case": "X-4005-V1",
        "guidance": (
            "Use this when only the surface and the angle of a structured packing are known. With the "
            "constant of the maker mechanical/X-4002 is more accurate; mechanical/X-4009 compares several "
            "methods."
        ),
        "formulas_latex": [
            r"Y^2 = \frac{u_G}{\varepsilon} \sqrt{\frac{\rho_G}{\rho_L - \rho_G}}, \quad X^2 = \frac{u_L}{\varepsilon} \sqrt{\frac{\rho_L}{\rho_L - \rho_G}}",
            r"d_h = \frac{4 \varepsilon}{a}, \quad \mathrm{Bo} = \frac{\rho_L g d_h^2}{\sigma_L}",
            r"\begin{gathered} Y_f = b - m X_f, \quad m = m_1 \mathrm{Bo}^{m_2} \\ b = b_1 \cos \alpha \, (g d_h)^{0.25} \, \mathrm{Bo}^{b_2} \end{gathered}",
            r"\begin{gathered} \text{structured: } b_1 = 0.967, \ b_2 = -0.044 \\ m_1 = 1.004, \ m_2 = -0.036 \end{gathered}",
            r"\begin{gathered} \text{sandwich: } b_1 = 1.544, \ b_2 = -0.127 \\ m_1 = 3.396, \ m_2 = -0.185 \end{gathered}",
            r"x_u = \left( \frac{Y + m X}{b} \right)^2, \quad D = \frac{D_f}{\sqrt{x_f}}",
        ],
    },
}
