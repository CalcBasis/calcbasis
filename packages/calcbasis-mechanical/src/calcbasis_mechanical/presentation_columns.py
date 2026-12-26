"""Catalog presentation of distillation and absorption (IDs X-1xxx to X-7xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

COLUMN_GROUPS = {
    "vapor-liquid-equilibrium": {
        "name": "Vapour-liquid equilibrium",
        "name_zh": "汽液平衡与物性",
        "description": (
            "Vapour pressure and boiling point from Antoine constants or a few measured points, activity "
            "coefficients of binary mixtures by Margules, van Laar and Wilson, their constants from an "
            "azeotrope, the azeotrope itself, bubble and dew points of mixtures, and the solubility of "
            "gases in water by Henry's law."
        ),
    },
    "distillation-methods": {
        "name": "Distillation methods",
        "name_zh": "精馏过程计算",
        "description": (
            "Columns heated with live steam, the products of an existing column from its stages and "
            "reflux, the split of a feed with many components from two keys, solvent swaps in a batch "
            "vessel, pressure swing distillation of azeotropes, and steam distillation of high boilers."
        ),
    },
    "absorption-stripping": {
        "name": "Absorption and stripping",
        "name_zh": "吸收与解吸",
        "description": (
            "The loop of absorber and stripper with its solvent and stages, the forms of a mass transfer "
            "coefficient, the height of a transfer unit from a column test, and absorption with a "
            "chemical reaction in the liquid."
        ),
    },
    "gas-treating": {
        "name": "Gas treating and water stripping",
        "name_zh": "气体净化与水的吹脱",
        "description": (
            "Circulation of amine solutions for carbon dioxide and hydrogen sulfide, the heat for their "
            "regeneration, and air stripping of volatile substances from water."
        ),
    },
    "column-energy": {
        "name": "Column tests and energy",
        "name_zh": "塔的标定与节能",
        "description": (
            "The least work of a separation with the thermodynamic efficiency of a column, and the "
            "evaluation of a test at total reflux for stages, HETP and tray efficiency."
        ),
    },
}

COLUMN_SYMBOLS = {
    "Δt_a": r"\Delta t_a",
    "Δt_g": r"\Delta t_g",
    "Δy_m": r"\Delta y_m",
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
}
