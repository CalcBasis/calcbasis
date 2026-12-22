"""Catalog presentation of the machine element calculations (IDs M-1xxx to M-8xxx).

Kept apart from presentation.py, which merges it in, so that the machine element batches do not collide
with edits to the other domains.
"""

MACHINE_GROUPS = {
    "fits-tolerances": {
        "name": "Fits, tolerances and dimension chains",
        "name_zh": "公差配合与尺寸链",
        "description": "Clearance and interference of hole and shaft fits, what temperature does to them, and "
        "tolerance stack-ups by the worst-case and statistical methods.",
    },
    "shafts": {
        "name": "Shafts and shaft-hub connections",
        "name_zh": "轴与轴毂连接",
        "description": "Power, torque and speed, torsion and twist, combined bending and torsion of solid and "
        "hollow shafts, and the keys that pass the torque to the hub.",
    },
    "rolling-bearings": {
        "name": "Rolling bearings",
        "name_zh": "滚动轴承",
        "description": "Rating life of ball and roller bearings to ISO 281, equivalent load of a duty cycle, and "
        "the load rating a bearing needs for a required life.",
    },
}

MACHINE_SYMBOLS = {
    "T_wc": r"T_{wc}",
    "S_max,t": r"S_{max,t}",
    "S_min,t": r"S_{min,t}",
    "ΔD_h": r"\Delta D_h",
    "ΔD_s": r"\Delta D_s",
    "ΔS": r"\Delta S",
    "t_ref": r"t_{ref}",
    "θ'": r"\theta'",
    "θ'_allow": r"\theta'_{allow}",
    "τ_allow": r"\tau_{allow}",
    "σ_allow": r"\sigma_{allow}",
    "u_τ": r"u_{\tau}",
    "u_θ": r"u_{\theta}",
    "L_10": r"L_{10}",
    "L_10h": r"L_{10h}",
    "L_10s": r"L_{10s}",
    "L_nh": r"L_{nh}",
    "C/P": r"C/P",
    "C_req/P": r"C_{req}/P",
    "L_n/L_req": r"L_n/L_{req}",
}

MACHINE = {
    "mechanical/M-1003": {
        "group": "fits-tolerances",
        "slug": "m-1003-fit-clearance-interference",
        "featured_case": "M-1003-V1",
        "guidance": (
            "Use this when the limit deviations of a hole and a shaft are known, from a tolerance table or a "
            "drawing, and the question is how loose or tight the parts can be. It returns the limits of size, the "
            "extreme clearances or interferences and the type of fit. Enter each deviation with its sign. It does "
            "not look up classes such as H7 or g6. For the fit in a warm machine go on with mechanical/M-1014."
        ),
        "formulas_latex": [
            r"S_{max} = ES - ei",
            r"S_{min} = EI - es",
            r"U_{max} = -S_{min}, \quad U_{min} = -S_{max}",
            r"T_f = (ES - EI) + (es - ei)",
            r"D_{max} = D + ES,\ D_{min} = D + EI,\ d_{max} = D + es,\ d_{min} = D + ei",
        ],
    },
    "mechanical/M-1010": {
        "group": "fits-tolerances",
        "slug": "m-1010-tolerance-stack-worst-case",
        "featured_case": "M-1010-V2",
        "guidance": (
            "Use this for a gap, end play or protrusion that results from several toleranced dimensions, when "
            "every assembly must fit without selection. Go once around the loop from one side of the gap to the "
            "other and list each dimension with +1 if it opens the gap and −1 if it closes it. Give the allowed "
            "range of the gap to see the margins. For long chains in series production compare with the "
            "statistical method, mechanical/M-1011."
        ),
        "formulas_latex": [
            r"X_0 = \sum c_i\, x_i",
            r"T_0 = \sum |c_i|\, (ES_i - EI_i)",
            r"X_{max},\, X_{min} = \sum c_i \left( x_i + \frac{ES_i + EI_i}{2} \right) \pm \frac{T_0}{2}",
        ],
    },
    "mechanical/M-1011": {
        "group": "fits-tolerances",
        "slug": "m-1011-tolerance-stack-rss",
        "featured_case": "M-1011-V2",
        "guidance": (
            "Use this for a dimension chain in series production, where it is very unlikely that all parts sit at "
            "their worst limit together. The input is the same table as for the worst case. Give the allowed "
            "range of the closing dimension to get the expected reject rate. The plain root-sum-square assumes "
            "centred processes with the tolerance at ±3σ; raise the correction factor when that is not assured."
        ),
        "formulas_latex": [
            r"X_m = \sum c_i \left( x_i + \frac{ES_i + EI_i}{2} \right)",
            r"T_i = ES_i - EI_i",
            r"T_0 = C \sqrt{\sum (c_i\, T_i)^2}",
            r"\sigma_0 = \frac{T_0}{6}",
            r"X_{max},\, X_{min} = X_m \pm \frac{T_0}{2}",
            r"p = \Phi\!\left( \frac{X_L - X_m}{\sigma_0} \right) + \Phi\!\left( \frac{X_m - X_U}{\sigma_0} \right)",
            r"T_{wc} = \sum |c_i|\, T_i",
        ],
    },
    "mechanical/M-1014": {
        "group": "fits-tolerances",
        "slug": "m-1014-fit-at-temperature",
        "featured_case": "M-1014-V1",
        "guidance": (
            "Use this when hole and shaft are of different materials or run at different temperatures: a steel "
            "bearing ring in an aluminium housing, a bronze bush, a hot impeller. Take the clearances at 20 °C "
            "from mechanical/M-1003, with an interference as a negative clearance, and give the expansion "
            "coefficients and temperatures. A warning appears when the type of fit changes. Check the cold start "
            "as well as the hot condition."
        ),
        "formulas_latex": [
            r"\Delta D_h = D\, \alpha_h\, (t_h - t_{ref})",
            r"\Delta D_s = D\, \alpha_s\, (t_s - t_{ref})",
            r"\Delta S = \Delta D_h - \Delta D_s",
            r"S_{max,t} = S_{max} + \Delta S, \quad S_{min,t} = S_{min} + \Delta S",
        ],
    },
    "mechanical/M-2001": {
        "group": "shafts",
        "slug": "m-2001-power-torque-speed",
        "featured_case": "M-2001-V1",
        "guidance": (
            "Use this first in any drive calculation: give two of power, torque and speed in any units and get the "
            "third. The torque is the mean torque at that shaft; behind a gearbox use the speed and power of the "
            "shaft in question. For the stress in the shaft go on with mechanical/M-2005, or with "
            "mechanical/M-2006 when the shaft also bends."
        ),
        "formulas_latex": [
            r"P = T\, \omega",
            r"\omega = \frac{2 \pi n}{60}",
            r"T = 9549.3\, \frac{P}{n} \quad (\text{N·m, kW, rpm})",
        ],
    },
    "mechanical/M-2005": {
        "group": "shafts",
        "slug": "m-2005-shaft-torsion-twist",
        "featured_case": "M-2005-V1",
        "guidance": (
            "Use this for a round shaft, solid or hollow, that mainly carries torque: it gives the shear stress, "
            "the twist, and the diameter needed for an allowable stress or twist. Long, slender drives are often "
            "sized by twist rather than stress, so give both limits. The stress is nominal; shoulders and keyways "
            "raise it. With bending as well use mechanical/M-2006."
        ),
        "formulas_latex": [
            r"I_p = \frac{\pi (d^4 - d_i^4)}{32}",
            r"Z_p = \frac{2 I_p}{d}",
            r"\tau = \frac{T}{Z_p}",
            r"\theta' = \frac{T}{G I_p}, \quad \theta = \theta' L",
            r"k = \frac{d_i}{d}",
            r"d_{req} \ge \left( \frac{16\, T}{\pi (1 - k^4)\, \tau_{allow}} \right)^{1/3}",
            r"d_{req} \ge \left( \frac{32\, T}{\pi (1 - k^4)\, G\, \theta'_{allow}} \right)^{1/4}",
        ],
    },
    "mechanical/M-2006": {
        "group": "shafts",
        "slug": "m-2006-shaft-bending-torsion",
        "featured_case": "M-2006-V1",
        "guidance": (
            "Use this for the static strength of a shaft section under bending and torsion, with an axial force "
            "if there is one: it gives the stresses, one equivalent stress and the diameter needed. Combine the "
            "moments of two planes first. Choose the distortion energy criterion for ductile steel. A rotating "
            "shaft sees the bending stress alternate, so this checks yielding under the peak load only; fatigue "
            "needs its own check."
        ),
        "formulas_latex": [
            r"k = \frac{d_i}{d}",
            r"Z = \frac{\pi d^3 (1 - k^4)}{32}",
            r"A = \frac{\pi d^2 (1 - k^2)}{4}",
            r"\sigma_b = \frac{M}{Z}, \quad \sigma_a = \frac{|F|}{A}, \quad \tau = \frac{T}{2 Z}",
            r"\sigma_{eq} = \sqrt{(\sigma_b + \sigma_a)^2 + \left( \frac{\alpha\, T}{Z} \right)^2}",
            r"\alpha = \frac{\sqrt{3}}{2}\ \text{(von Mises)}, \quad 1\ \text{(Tresca)}",
            r"M_e = \sigma_{eq}\, Z",
        ],
    },
    "mechanical/M-2205": {
        "group": "shafts",
        "slug": "m-2205-parallel-key-strength",
        "featured_case": "M-2205-V1",
        "guidance": (
            "Use this to check a parallel key between shaft and hub, or to find its length. Give the torque, the "
            "shaft diameter and the key size from the standard; enter the overall key length and the shape of its "
            "ends. The bearing pressure is judged against the weakest of key, shaft and hub, which is often a "
            "cast hub. The method is the simple one with uniform pressure; use reduced allowable values for "
            "shock or alternating torque."
        ),
        "formulas_latex": [
            r"F_t = \frac{2 T}{d}",
            r"l_e = l - b,\ \ l - \frac{b}{2},\ \ l \quad \text{(both, one, no round ends)}",
            r"h_c = \frac{h}{2} \quad \text{(when not given)}",
            r"p = \frac{F_t}{h_c\, l_e\, n_k}",
            r"\tau = \frac{F_t}{b\, l_e\, n_k}",
        ],
    },
    "mechanical/M-3101": {
        "group": "rolling-bearings",
        "slug": "m-3101-bearing-life-l10",
        "featured_case": "M-3101-V1",
        "guidance": (
            "Use this when the bearing is chosen and its life is asked: take C from the catalogue and the "
            "equivalent load P of the bearing. Add the speed for the life in hours, or the wheel diameter for the "
            "life in kilometres. For a duty cycle find the equivalent load with mechanical/M-3106 first; to size "
            "a bearing for a required life use mechanical/M-3107. L10 is the life nine bearings in ten reach."
        ),
        "formulas_latex": [
            r"L_{10} = \left( \frac{C}{P} \right)^{p}, \quad p = 3\ \text{(ball)},\ \frac{10}{3}\ \text{(roller)}",
            r"L_{10h} = \frac{10^6\, L_{10}}{60\, n}",
            r"L_{10s} = 10^6\, L_{10}\, \pi\, D_w",
        ],
    },
    "mechanical/M-3106": {
        "group": "rolling-bearings",
        "slug": "m-3106-bearing-variable-load",
        "featured_case": "M-3106-V1",
        "guidance": (
            "Use this when load or speed change during operation: list the steps of the duty cycle with load, "
            "speed and time share. It returns the constant load and mean speed that wear the bearing out at the "
            "same rate, and with C the life in hours. High loads dominate because damage grows with the third "
            "power of the load or more; the largest damage share shows which step to look at."
        ),
        "formulas_latex": [
            r"P_m = \left( \frac{\sum P_i^{\,p}\, n_i\, q_i}{\sum n_i\, q_i} \right)^{1/p}",
            r"n_m = \frac{\sum n_i\, q_i}{\sum q_i}",
            r"p = 3\ \text{(ball)},\ \frac{10}{3}\ \text{(roller)}",
            r"L_{10} = \left( \frac{C}{P_m} \right)^{p}, \quad L_{10h} = \frac{10^6\, L_{10}}{60\, n_m}",
        ],
    },
    "mechanical/M-3107": {
        "group": "rolling-bearings",
        "slug": "m-3107-bearing-selection",
        "featured_case": "M-3107-V2",
        "guidance": (
            "Use this to pick a bearing: give the equivalent load and the life the machine needs, in hours with "
            "the speed or in revolutions, and choose a catalogue bearing with at least the returned load rating. "
            "Ask for more than 90 % reliability when a failure is costly. Enter the C of the bearing you chose to "
            "see the life it reaches. Static load, limiting speed and shaft size still have to be checked."
        ),
        "formulas_latex": [
            r"L_{req} = \frac{60\, n\, L_h}{10^6}",
            r"a_1 = \left( \frac{\ln(100/S)}{\ln(100/90)} \right)^{1/e}, \quad e = 1.5",
            r"L_{10} = \frac{L_{req}}{a_1}",
            r"C_{req} = P\, L_{10}^{\,1/p}, \quad p = 3\ \text{(ball)},\ \frac{10}{3}\ \text{(roller)}",
            r"L_n = a_1 \left( \frac{C}{P} \right)^{p}",
        ],
    },
}
