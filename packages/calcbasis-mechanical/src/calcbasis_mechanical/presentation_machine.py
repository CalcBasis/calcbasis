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
        "description": "Power, torque and speed, torsion and twist, deflection, combined bending and torsion of "
        "solid and hollow shafts, thermal growth, and the keys that pass the torque to the hub.",
    },
    "rolling-bearings": {
        "name": "Rolling bearings",
        "name_zh": "滚动轴承",
        "description": "Rating life of ball and roller bearings to ISO 281, dynamic and static equivalent load, "
        "reliability, the life of several bearings together and the load rating a bearing needs.",
    },
    "interference-fits": {
        "name": "Interference fits",
        "name_zh": "过盈配合",
        "description": "Joint pressure, torque capacity and stress of press and shrink fits, the force to press "
        "them together and the temperature to shrink them on.",
    },
    "contact-lubrication": {
        "name": "Contact stress and lubrication",
        "name_zh": "接触应力与润滑",
        "description": "Hertz pressure of point, line and elliptical contacts, the stress below the surface, and "
        "the oil film between gear teeth, rollers and balls compared with their roughness.",
    },
    "cylindrical-gears": {
        "name": "Cylindrical gears",
        "name_zh": "圆柱齿轮",
        "description": "Dimensions, centre distance, profile shift, contact ratio, undercut, sliding and tooth forces of "
        "spur and helical gears, and rack and pinion drives.",
    },
    "gear-measurement": {
        "name": "Gear measurement",
        "name_zh": "齿轮测量",
        "description": "Span over several teeth, dimension over pins or balls and chordal thickness, with the profile "
        "shift and the tooth thickness that belong to a measured value.",
    },
    "gear-trains": {
        "name": "Gear trains and planetary gears",
        "name_zh": "行星传动与轮系",
        "description": "Numbers of teeth for a ratio, planetary gear speeds, assembly, torques and efficiency, mesh "
        "frequencies, and the mass and inertia of gears.",
    },
    "bevel-worm-gears": {
        "name": "Bevel and worm gears",
        "name_zh": "锥齿轮与蜗杆传动",
        "description": "Geometry and tooth forces of bevel gears, and geometry, efficiency, self-locking, shaft deflection "
        "and heat balance of worm gears.",
    },
    "belt-drives": {
        "name": "Belt drives",
        "name_zh": "带传动",
        "description": "Length, centre distance and arc of contact of flat belts, V-belts and timing belts, belt "
        "tensions and shaft load, best speed, creep, tension from the span frequency and the number of V-belts.",
    },
    "chain-drives": {
        "name": "Chain drives",
        "name_zh": "链传动",
        "description": "Sprocket dimensions, chain length and centre distance, forces and shaft load, breaking "
        "safety, polygon effect and the sag of the slack span.",
    },
    "springs": {
        "name": "Springs",
        "name_zh": "弹簧",
        "description": "Rate, stress, lengths, buckling and vibration of compression springs, extension springs with their "
        "hooks, torsion springs and torsion bars, and springs that work together.",
    },
    "clutches-brakes": {
        "name": "Clutches and brakes",
        "name_zh": "离合器与制动器",
        "description": "Torque, force and lining pressure of disc, cone, drum, band and caliper brakes and clutches, one-way and "
        "jaw clutches, engagement and stopping time, friction heat and temperature.",
    },
    "machine-fatigue": {
        "name": "Strength and fatigue of machine parts",
        "name_zh": "机械零件强度与疲劳",
        "description": "Strength theories, fatigue limit of a real part, mean stress, safety factor in the Haigh "
        "diagram, life on the S-N curve and the damage of a load spectrum by Miner's rule.",
    },
    "shaft-vibration": {
        "name": "Critical speeds and shaft vibration",
        "name_zh": "临界转速与轴系振动",
        "description": "Bending critical speeds of shafts with and without disks, combined by the Rayleigh and "
        "Dunkerley methods, and torsional natural frequencies of drive trains.",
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
    "σ_f*": r"\sigma_f^*",
    "σ_f,t": r"\sigma_{f,t}",
    "σ_a,i": r"\sigma_{a,i}",
    "σ_max": r"\sigma_{max}",
    "σ_eq": r"\sigma_{eq}",
    "τ_max": r"\tau_{max}",
    "k_eb": r"k_{eb}",
    "k_et": r"k_{et}",
    "K_tb": r"K_{tb}",
    "K_tt": r"K_{tt}",
    "d_req": r"d_{req}",
    "d_ref": r"d_{ref}",
    "L_eq": r"L_{eq}",
    "L_max": r"L_{max}",
    "μ_a": r"\mu_a",
    "n/n_c": r"n/n_c",
    "n/n_1": r"n/n_1",
    "n/n_r": r"n/n_r",
    "φ_2/φ_1": r"\varphi_2/\varphi_1",
    "φ_3/φ_1": r"\varphi_3/\varphi_1",
    "F_a/F_r": r"F_a/F_r",
    "1/D": r"1/D",
    "1/b": r"1/b",
    "p_zul": r"p_{zul}",
    "P_zul": r"P_{zul}",
    "σ_zul": r"\sigma_{zul}",
    "T_max": r"T_{max}",
    "T_min": r"T_{min}",
    "μ_req": r"\mu_{req}",
    "μ_s": r"\mu_s",
    "μ_g": r"\mu_g",
    "D_so": r"D_{so}",
    "D_si": r"D_{si}",
    "ΔT": r"\Delta T",
    "ΔT_r": r"\Delta T_r",
    "σ_v": r"\sigma_v",
    "U_σ": r"U_{\sigma}",
    "ΔD_e": r"\Delta D_e",
    "λ_ν": r"\lambda_{\nu}",
    "ψ_0": r"\psi_0",
    "ε": r"\varepsilon",
    "D_iφ": r"D_{i\varphi}",
    "D_eφ": r"D_{e\varphi}",
    "τ_ka": r"\tau_{ka}",
    "τ_ki": r"\tau_{ki}",
    "τ_kh": r"\tau_{kh}",
    "τ_kmax": r"\tau_{kmax}",
    "L_K0": r"L_{K0}",
    "d_max": r"d_{max}",
    "φ": r"\varphi",
    "f_1−": r"f_{1-}",
    "f_1+": r"f_{1+}",
    "f_2−": r"f_{2-}",
    "f_2+": r"f_{2+}",
    "GD²": r"GD^2",
    "η'": r"\eta'",
    "ρ'": r"\rho'",
    "Σz": r"\Sigma z",
    "z_Σ": r"z_{\Sigma}",
    "Δφ": r"\Delta \varphi",
    "K_γ": r"K_{\gamma}",
    "φ_z": r"\varphi_z",
    "κ": r"\kappa",
    "ψ": r"\psi",
    "h_a*": r"h_a^*",
    "h_f*": r"h_f^*",
    "h_Ff*": r"h_{Ff}^*",
    "s_an*": r"s_{an}^*",
    "inv α": r"\operatorname{inv} \alpha",
    "d_y/d_b": r"d_y/d_b",
    "s_an/m_n": r"s_{an}/m_n",
    "x_1,low": r"x_{1,low}",
    "x_1,up": r"x_{1,up}",
    "x_2,low": r"x_{2,low}",
    "x_2,up": r"x_{2,up}",
    "Σx": r"\Sigma x",
    "Σz_v": r"\Sigma z_v",
    "Δs_n": r"\Delta s_n",
    "x_min": r"x_{min}",
    "x_max": r"x_{max}",
    "b_min": r"b_{min}",
    "z_min": r"z_{min}",
    "ζ_max": r"\zeta_{max}",
    "β_1": r"\beta_1",
    "β_2": r"\beta_2",
    "l_f": r"l_f",
    "x_i": r"x_i",
    "y_i": r"y_i",
    "d_i": r"d_i",
    "o_i": r"o_i",
    "β_min": r"\beta_{min}",
    "l_max": r"l_{max}",
    "l_min": r"l_{min}",
    "T_zul": r"T_{zul}",
    "P_max": r"P_{max}",
    "T_1/T_zul": r"T_1/T_{zul}",
    "v_opt": r"v_{opt}",
    "P_opt": r"P_{opt}",
    "F_0,min": r"F_{0,min}",
    "F_s0": r"F_{s0}",
    "EA": r"EA",
    "EI": r"EI",
    "N_0/N": r"N_0/N",
    "d_a,max": r"d_{a,max}",
    "d_a,min": r"d_{a,min}",
    "r_i,min": r"r_{i,min}",
    "r_i,max": r"r_{i,max}",
    "r_e,max": r"r_{e,max}",
    "r_e,min": r"r_{e,min}",
    "α_max": r"\alpha_{max}",
    "α_min": r"\alpha_{min}",
    "C/p": r"C/p",
    "L/p": r"L/p",
    "v_max": r"v_{max}",
    "v_min": r"v_{min}",
    "a_max": r"a_{max}",
    "f/l": r"f/l",
    "Δs": r"\Delta s",
    "μ'": r"\mu'",
    "σ_e1": r"\sigma_{e1}",
    "σ_e2": r"\sigma_{e2}",
    "σ_e3": r"\sigma_{e3}",
    "σ_e4": r"\sigma_{e4}",
    "σ_eM": r"\sigma_{eM}",
    "τ_xy": r"\tau_{xy}",
    "τ_yz": r"\tau_{yz}",
    "τ_zx": r"\tau_{zx}",
    "σ_ar": r"\sigma_{ar}",
    "σ_ar,G": r"\sigma_{ar,G}",
    "σ_ar,Ge": r"\sigma_{ar,Ge}",
    "σ_ar,S": r"\sigma_{ar,S}",
    "σ_ar,M": r"\sigma_{ar,M}",
    "σ_ar,SWT": r"\sigma_{ar,SWT}",
    "σ_ar,W": r"\sigma_{ar,W}",
    "σ_f'": r"\sigma_f'",
    "σ_min": r"\sigma_{min}",
    "σ_aD": r"\sigma_{aD}",
    "σ_mD": r"\sigma_{mD}",
    "N_req": r"N_{req}",
    "p_lim": r"p_{lim}",
    "F_lim": r"F_{lim}",
    "E'": r"E'",
    "r_1x": r"r_{1x}",
    "r_1y": r"r_{1y}",
    "r_2x": r"r_{2x}",
    "r_2y": r"r_{2y}",
    "z_τ": r"z_{\tau}",
    "σ_vz": r"\sigma_{vz}",
    "η_0": r"\eta_0",
    "h_min": r"h_{min}",
    "h_req": r"h_{req}",
    "λ_req": r"\lambda_{req}",
    "f_η": r"f_{\eta}",
    "σ_lim": r"\sigma_{lim}",
    "Rq_1": r"Rq_1",
    "Rq_2": r"Rq_2",
    "y_max": r"y_{max}",
    "y_lim": r"y_{lim}",
    "θ_lim": r"\theta_{lim}",
    "φ_z/φ_1": r"\varphi_z/\varphi_1",
    "n_ref": r"n_{ref}",
    "J_ref": r"J_{ref}",
    "k_ref": r"k_{ref}",
    "ΔL": r"\Delta L",
    "ΔL_s": r"\Delta L_s",
    "ΔL_h": r"\Delta L_h",
    "U_min": r"U_{min}",
    "U_max": r"U_{max}",
    "p_min": r"p_{min}",
    "p_max": r"p_{max}",
    "μ_in": r"\mu_{in}",
    "μ_out": r"\mu_{out}",
    "F_in": r"F_{in}",
    "F_out": r"F_{out}",
    "F_p/F": r"F_p/F",
    "t_lim": r"t_{lim}",
    "t_s,req": r"t_{s,req}",
    "Δt": r"\Delta t",
    "Δd": r"\Delta d",
    "S_req": r"S_{req}",
    "C_0,req": r"C_{0,req}",
    "L_50": r"L_{50}",
    "L_sys": r"L_{sys}",
    "L_sys/L_min": r"L_{sys}/L_{min}",
    "L_sys/L_req": r"L_{sys}/L_{req}",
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
    "mechanical/M-1113": {
        "group": "machine-fatigue",
        "slug": "m-1113-strength-theories",
        "featured_case": "M-1113-V1",
        "guidance": (
            "Use this to compare a stress state that has several components with the strength from a tension "
            "test. For ductile steel take von Mises, or Tresca to stay on the safe side. For cast iron, "
            "hardened steel or ceramics give the tensile and the compressive strength and take the Mohr "
            "result. All results come from the same three principal stresses, so you can see at a glance how "
            "far the theories differ."
        ),
        "formulas_latex": [
            r"\sigma_1 \ge \sigma_2 \ge \sigma_3 \quad \text{(eigenvalues)}",
            r"\sigma_{e1} = \sigma_1, \quad \sigma_{e2} = \sigma_1 - \nu (\sigma_2 + \sigma_3)",
            r"\sigma_{e3} = \sigma_1 - \sigma_3",
            r"\sigma_{e4} = \sqrt{\tfrac{1}{2} \left[ (\sigma_1 - \sigma_2)^2 + (\sigma_2 - \sigma_3)^2 + (\sigma_3 - \sigma_1)^2 \right]}",
            r"\sigma_{eM} = \max(\sigma_1, 0) - \frac{R_m}{R_c} \min(\sigma_3, 0)",
            r"S_4 = \frac{R_e}{\sigma_{e4}}, \quad S_3 = \frac{R_e}{\sigma_{e3}}, \quad S_M = \frac{R_m}{\sigma_{eM}}, \quad S_1 = \frac{R_m}{\sigma_1}",
        ],
    },
    "mechanical/M-1301": {
        "group": "machine-fatigue",
        "slug": "m-1301-shaft-fatigue-limit",
        "featured_case": "M-1301-V1",
        "guidance": (
            "Use this to find the fatigue limit a real shaft section has, starting from the limit of a "
            "polished test bar or, if none is known, from the tensile strength of the steel. Read the surface "
            "factor from a chart for the finish and strength; give the stress concentration factors of the "
            "shoulder, groove or keyway with the notch sensitivity. Go on with mechanical/M-2007 for the "
            "safety factor, or with mechanical/M-1306 for a load spectrum."
        ),
        "formulas_latex": [
            r"\sigma_f = k_a\, k_b\, k_c\, k_d\, k_{eb}\, k_x\, \sigma_f^*",
            r"\sigma_{f,t} = k_a\, k_b\, k_c\, k_d\, k_{et}\, k_x\, \sigma_f^*",
            r"\sigma_f^* = 0.5\, \sigma_u \le 700\ \text{MPa} \quad \text{(if not given)}",
            r"k_b = \left( \frac{d}{7.6} \right)^{-0.068} \quad (d \le 50\ \text{mm})",
            r"k_b = 1.85\, d^{-0.19} \quad (50 < d \le 250\ \text{mm})",
            r"k_c = 1 - z(S)\, s",
            r"k_e = \frac{1}{1 + q\,(K_t - 1)}",
        ],
    },
    "mechanical/M-1302": {
        "group": "machine-fatigue",
        "slug": "m-1302-mean-stress-correction",
        "featured_case": "M-1302-V1",
        "guidance": (
            "Use this when a stress does not swing evenly around zero, but the S-N curve or fatigue limit at "
            "hand is for fully reversed stress. Enter amplitude and mean, and the strengths you know; each "
            "rule that has its data returns an equivalent amplitude. Goodman is the usual choice for design, "
            "Smith-Watson-Topper and Walker need no strength at all. Go on with mechanical/M-1304 for the "
            "life or mechanical/M-1306 for a load spectrum."
        ),
        "formulas_latex": [
            r"\sigma_{max} = \sigma_m + \sigma_a, \quad \sigma_{min} = \sigma_m - \sigma_a, \quad R = \frac{\sigma_{min}}{\sigma_{max}}",
            r"\sigma_{ar,G} = \frac{\sigma_a}{1 - \sigma_m / R_m}",
            r"\sigma_{ar,Ge} = \frac{\sigma_a}{1 - (\sigma_m / R_m)^2}",
            r"\sigma_{ar,S} = \frac{\sigma_a}{1 - \sigma_m / R_e}",
            r"\sigma_{ar,M} = \frac{\sigma_a}{1 - \sigma_m / \sigma_f'}",
            r"\sigma_{ar,SWT} = \sqrt{\sigma_a\, \sigma_{max}}",
            r"\sigma_{ar,W} = \sigma_a^{\gamma}\, \sigma_{max}^{1 - \gamma}",
        ],
    },
    "mechanical/M-1303": {
        "group": "machine-fatigue",
        "slug": "m-1303-haigh-diagram-safety",
        "featured_case": "M-1303-V1",
        "guidance": (
            "Use this to check a part for unlimited life under a stress with a steady and an alternating "
            "share. Take the fatigue limit of the real part from mechanical/M-1301, with notch, size and "
            "surface included. Choose proportional growth when the whole load can rise, and constant mean "
            "when the steady part is fixed, as in a preloaded bolt or spring. The smaller of the fatigue and "
            "the yield safety factor counts."
        ),
        "formulas_latex": [
            r"\sigma_A = \sigma_w \left( 1 - \frac{\sigma_m}{R_m} \right) \ \text{(Goodman)}, \quad \sigma_A = \sigma_w \left( 1 - \frac{\sigma_m}{R_e} \right) \ \text{(Soderberg)}",
            r"\sigma_A = \sigma_w \left[ 1 - \left( \frac{\sigma_m}{R_m} \right)^2 \right] \quad \text{(Gerber)}",
            r"S_D = \frac{\sigma_A}{\sigma_a} \quad \text{(constant mean)}",
            r"\frac{1}{S_D} = \frac{\sigma_a}{\sigma_w} + \frac{\sigma_m}{R}, \quad R = R_m \text{ or } R_e",
            r"\frac{S_D\, \sigma_a}{\sigma_w} + \left( \frac{S_D\, \sigma_m}{R_m} \right)^2 = 1 \quad \text{(Gerber)}",
            r"S_F = \frac{R_e}{\sigma_a + |\sigma_m|}",
            r"\sigma_{aD} = S_D\, \sigma_a, \quad S = \min(S_D, S_F)",
        ],
    },
    "mechanical/M-1304": {
        "group": "machine-fatigue",
        "slug": "m-1304-basquin-fatigue-life",
        "featured_case": "M-1304-V1",
        "guidance": (
            "Use this to turn a stress amplitude into a number of cycles, or a required life into an "
            "allowable stress. Give two points of the S-N line of the part: often the strength at 1000 or 10 "
            "000 cycles and the fatigue limit at 10^6. Leave the line horizontal behind the second point for "
            "steel in dry air; let it go on falling for aluminium, corrosion or changing loads. A mean stress "
            "is brought in with the Goodman line."
        ),
        "formulas_latex": [
            r"k = \frac{\ln(N_2 / N_1)}{\ln(\sigma_1 / \sigma_2)}, \quad b = \frac{1}{k}",
            r"\sigma_{ar} = \frac{\sigma_a}{1 - \sigma_m / R_m}",
            r"N = N_2 \left( \frac{\sigma_2}{\sigma_{ar}} \right)^k",
            r"\sigma_A = \sigma_2 \left( \frac{N_2}{N_{req}} \right)^{1/k} \left( 1 - \frac{\sigma_m}{R_m} \right)",
            r"S = \frac{\sigma_A}{\sigma_a}",
        ],
    },
    "mechanical/M-1306": {
        "group": "machine-fatigue",
        "slug": "m-1306-miner-damage-sum",
        "featured_case": "M-1306-P1",
        "guidance": (
            "Use this when the load changes and the part sees only a limited number of large cycles, so that "
            "designing for endless life would be wasteful. List each stress amplitude with its number of "
            "cycles, for example from a rainflow count, and give the fatigue limit of the part, notch "
            "included. It returns the damage sum and by how much all stresses could rise. Keep a margin: real "
            "parts fail at damage sums well away from 1. Welded joints have their own curves, see "
            "mechanical/W-09."
        ),
        "formulas_latex": [
            r"b = \frac{\log(\sigma_1/\sigma_f)}{\log N_f}",
            r"N_i = N_f \left( \frac{\sigma_f}{\sigma_{a,i}} \right)^{1/b}",
            r"D = \sum \frac{n_i}{N_i}",
            r"FS = D^{-b}",
            r"\sigma_{eq} = \left( \frac{\sum n_i\, \sigma_{a,i}^{1/b}}{\sum n_i} \right)^{b}",
        ],
    },
    "mechanical/M-1401": {
        "group": "contact-lubrication",
        "slug": "m-1401-hertz-point-contact",
        "featured_case": "M-1401-V1",
        "guidance": (
            "Use this for balls, spherical supports and ball-ended pins and feet. Leave out radius_2 for a "
            "flat surface and give it as a negative number for a hollow seat. The pressure may be far above "
            "the yield strength, because the material around the contact holds it together, so compare it "
            "only with allowable contact pressures. Where the largest stress below the surface lies is shown "
            "by mechanical/M-1404."
        ),
        "formulas_latex": [
            r"\frac{1}{R} = \frac{1}{R_1} + \frac{1}{R_2}",
            r"E' = \frac{2}{\frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}}",
            r"a = \left( \frac{3 F R}{2 E'} \right)^{1/3}",
            r"p_0 = \frac{3 F}{2 \pi a^2}, \quad p_m = \frac{F}{\pi a^2}",
            r"\delta = \frac{a^2}{R}, \quad k = \frac{3 F}{2 \delta}",
            r"\sigma_t = \frac{1 - 2 \nu}{3}\, p_0",
            r"F_{lim} = F \left( \frac{p_{lim}}{p_0} \right)^3",
        ],
    },
    "mechanical/M-1402": {
        "group": "contact-lubrication",
        "slug": "m-1402-hertz-line-contact",
        "featured_case": "M-1402-V1",
        "guidance": (
            "Use this for rollers, pins, cams and gear teeth, which touch along a line. For gear teeth take "
            "the radii of curvature of the two flanks at the point of contact. Leave out radius_2 for a flat "
            "surface and give it as a negative number for a groove or an outer ring. The pressure grows only "
            "with the square root of the load, so twice the load gives 41 % more pressure."
        ),
        "formulas_latex": [
            r"w = \frac{F}{l}, \quad \frac{1}{R} = \frac{1}{R_1} + \frac{1}{R_2}",
            r"E' = \frac{2}{\frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}}",
            r"b = \sqrt{\frac{8 w R}{\pi E'}}",
            r"p_0 = \frac{2 w}{\pi b}, \quad p_m = \frac{w}{2 b}",
            r"\delta = \frac{2 w}{\pi E'} \left( \frac{2}{3} + \ln \frac{4 R_1}{b} + \ln \frac{4 R_2}{b} \right)",
            r"F_{lim} = F \left( \frac{p_{lim}}{p_0} \right)^2",
        ],
    },
    "mechanical/M-1403": {
        "group": "contact-lubrication",
        "slug": "m-1403-hertz-elliptical-contact",
        "featured_case": "M-1403-V1",
        "guidance": (
            "Use this when the bodies are curved differently in two directions: a wheel on a rail, a ball in "
            "a raceway groove, crossed cylinders or a crowned roller. Give each body its two principal radii, "
            "leave out the flat ones and make hollow ones negative. For crossed axes enter the angle between "
            "the planes of the first radii. Two bodies that touch along a line belong to mechanical/M-1402."
        ),
        "formulas_latex": [
            r"\Sigma = \frac{1}{r_{1x}} + \frac{1}{r_{1y}} + \frac{1}{r_{2x}} + \frac{1}{r_{2y}}, \quad D_i = \frac{1}{r_{ix}} - \frac{1}{r_{iy}}",
            r"\frac{1}{R_b}, \frac{1}{R_a} = \tfrac{1}{2} \left( \Sigma \pm \sqrt{D_1^2 + D_2^2 + 2 D_1 D_2 \cos 2 \omega} \right)",
            r"\frac{R_a}{R_b} = \frac{\kappa^2 E(m) - K(m)}{K(m) - E(m)}, \quad m = 1 - \frac{1}{\kappa^2}",
            r"E' = \frac{2}{\frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}}",
            r"a = \left[ \frac{6 \kappa^2 E(m) F R}{\pi E'} \right]^{1/3}, \quad b = \frac{a}{\kappa}, \quad \frac{1}{R} = \frac{1}{R_a} + \frac{1}{R_b}",
            r"p_0 = \frac{3 F}{2 \pi a b}, \quad p_m = \frac{F}{\pi a b}",
            r"\delta = K(m) \left[ \frac{9}{2 E(m) R} \left( \frac{F}{\pi \kappa E'} \right)^2 \right]^{1/3}, \quad k = \frac{3 F}{2 \delta}",
            r"F_{lim} = F \left( \frac{p_{lim}}{p_0} \right)^3",
        ],
    },
    "mechanical/M-1404": {
        "group": "contact-lubrication",
        "slug": "m-1404-subsurface-contact-stress",
        "featured_case": "M-1404-X3",
        "guidance": (
            "Use this to see how deep a surface has to be hardened. Take the largest pressure and the half "
            "width from mechanical/M-1402 or, for a round contact, from mechanical/M-1401. The largest shear "
            "stress lies below the surface, at about three quarters of the half width under a line and half "
            "the radius under a circle. Give the yield strength of the soft core to get the depth at which it "
            "is strong enough again."
        ),
        "formulas_latex": [
            r"\zeta = \frac{z}{b}",
            r"\sigma_z = \frac{-p_0}{\sqrt{1 + \zeta^2}}, \quad \sigma_x = -p_0 \frac{(\sqrt{1 + \zeta^2} - \zeta)^2}{\sqrt{1 + \zeta^2}}, \quad \sigma_y = \nu (\sigma_x + \sigma_z) \quad \text{(line)}",
            r"\sigma_z = \frac{-p_0}{1 + \zeta^2} \quad \text{(circle)}",
            r"\sigma_x = \sigma_y = -p_0 \left[ (1 + \nu) \left( 1 - \zeta \arctan \frac{1}{\zeta} \right) - \frac{1}{2 (1 + \zeta^2)} \right] \quad \text{(circle)}",
            r"\tau = \frac{\sigma_{max} - \sigma_{min}}{2}",
            r"\sigma_v = \sqrt{\tfrac{1}{2} \left[ (\sigma_x - \sigma_y)^2 + (\sigma_y - \sigma_z)^2 + (\sigma_z - \sigma_x)^2 \right]}",
            r"\tau_0 = 0.25\, p_0 \ \text{at} \ z_0 = 0.5\, b \quad \text{(line)}",
            r"\sigma_v(z_h) = \frac{R_c}{S}",
        ],
    },
    "mechanical/M-1413": {
        "group": "contact-lubrication",
        "slug": "m-1413-line-contact-film",
        "featured_case": "M-1413-V1",
        "guidance": (
            "Use this to see whether gear teeth, cams or cylindrical rollers run on an oil film. Take the "
            "radii of curvature at the point of contact and the mean of the two surface speeds, measured from "
            "that point. The film depends strongly on speed and viscosity and hardly on load. Use the "
            "viscosity at the temperature of the parts, not of the sump. Compare the film with the roughness "
            "in mechanical/M-1415."
        ),
        "formulas_latex": [
            r"\frac{1}{R_x} = \frac{1}{R_1} + \frac{1}{R_2}",
            r"E' = \frac{2}{\frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}}",
            r"U = \frac{\eta_0 u}{E' R_x}, \quad G = \alpha E', \quad W = \frac{F}{l E' R_x}",
            r"h_{min} = 2.65\, R_x\, U^{0.70}\, G^{0.54}\, W^{-0.13}",
            r"h_c = 3.06\, R_x\, U^{0.69}\, G^{0.56}\, W^{-0.10}",
        ],
    },
    "mechanical/M-1414": {
        "group": "contact-lubrication",
        "slug": "m-1414-point-contact-film",
        "featured_case": "M-1414-V1",
        "guidance": (
            "Use this for ball bearings, crowned rollers and traction drives. The x radii lie in the "
            "direction of motion, the y radii across it; leave out flat ones and make hollow ones, such as "
            "the groove of a raceway, negative. A warning tells you when the load is too light for the "
            "formula. Compare the smallest film with the roughness of both surfaces in mechanical/M-1415."
        ),
        "formulas_latex": [
            r"\frac{1}{R_x} = \frac{1}{r_{1x}} + \frac{1}{r_{2x}}, \quad \frac{1}{R_y} = \frac{1}{r_{1y}} + \frac{1}{r_{2y}}, \quad \kappa = \left( \frac{R_y}{R_x} \right)^{2/\pi}",
            r"E' = \frac{2}{\frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}}",
            r"U = \frac{\eta_0 u}{E' R_x}, \quad G = \alpha E', \quad W = \frac{F}{E' R_x^2}",
            r"h_{min} = 3.63\, R_x\, U^{0.68}\, G^{0.49}\, W^{-0.073} \left( 1 - e^{-0.68 \kappa} \right)",
            r"h_c = 2.69\, R_x\, U^{0.67}\, G^{0.53}\, W^{-0.067} \left( 1 - 0.61\, e^{-0.73 \kappa} \right)",
        ],
    },
    "mechanical/M-1415": {
        "group": "contact-lubrication",
        "slug": "m-1415-film-parameter-lambda",
        "featured_case": "M-1415-V1",
        "guidance": (
            "Use this after mechanical/M-1413 or mechanical/M-1414 to judge an oil film. A ratio above 3 "
            "means that the surfaces are practically apart; below 1 they touch, and wear depends on the "
            "additives in the oil. If the ratio is too small, the result shows how much more viscous the oil "
            "or how much smoother the surfaces would have to be. Use Rq values; Ra values are smaller and "
            "make the result look better than it is."
        ),
        "formulas_latex": [
            r"\sigma = \sqrt{Rq_1^2 + Rq_2^2}",
            r"\lambda = \frac{h_{min}}{\sigma}",
            r"h_{req} = \lambda_{req}\, \sigma",
            r"f_{\eta} = \left( \frac{\lambda_{req}}{\lambda} \right)^{1/n}, \quad n = 0.68 \text{ (point) or } 0.70 \text{ (line)}",
            r"\sigma_{lim} = \frac{h_{min}}{\lambda_{req}}",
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
    "mechanical/M-2007": {
        "group": "shafts",
        "slug": "m-2007-shaft-fatigue-safety",
        "featured_case": "M-2007-V1",
        "guidance": (
            "Use this for a shaft that turns under a bending load, the usual case for gear and belt drives: "
            "the moment is then fully alternating and the driving torque steady. Take the fatigue limit of "
            "the section from mechanical/M-1301, notch included, and check each shoulder and keyway in turn. "
            "Give a required safety factor to get the diameter. When the diameter changes much, correct the "
            "size factor and run it again."
        ),
        "formulas_latex": [
            r"Z = \frac{\pi d^3}{32} \left[ 1 - \left( \frac{d_i}{d} \right)^4 \right]",
            r"m = \frac{M_m}{\sigma_u} + \frac{M_a}{\sigma_f}",
            r"t = \frac{T_m}{\sigma_y} + \frac{T_a}{\sigma_{f,t}}",
            r"n_f = \frac{Z}{\sqrt{m^2 + \frac{3}{4} t^2}}",
            r"\sigma_{max} = \frac{\sqrt{(M_m + M_a)^2 + \frac{3}{4} (T_m + T_a)^2}}{Z}",
            r"n_y = \frac{\sigma_y}{\sigma_{max}}",
            r"d_{req} = d \left( \frac{FS}{\min(n_f,\, n_y)} \right)^{1/3}",
        ],
    },
    "mechanical/M-2101": {
        "group": "shafts",
        "slug": "m-2101-shaft-deflection-slope",
        "featured_case": "M-2101-X1",
        "guidance": (
            "Use this once the shape of a shaft is known, to see whether it is stiff enough for its gears, "
            "seals and bearings. List the steps from the left end, place the two bearings and enter each "
            "transverse force with its position; tooth force and radial force go into the two planes. Give a "
            "check position at the gear to get the slope there. For the strength of the same shaft go on with "
            "mechanical/M-2006 and mechanical/M-2007."
        ),
        "formulas_latex": [
            r"R_B = \frac{\sum F_i (x_i - x_A)}{x_B - x_A}, \quad R_A = \sum F_i - R_B",
            r"I_i = \frac{\pi (D_i^4 - b_i^4)}{64}",
            r"\theta(x) = \int \frac{M}{E I}\, dx + c_1",
            r"y(x) = \int \theta\, dx + c_2, \quad y(x_A) = y(x_B) = 0",
            r"y = \sqrt{y_1^2 + y_2^2} \quad \text{(two planes)}",
            r"\sigma_{max} = \max \frac{M D_i}{2 I_i}",
        ],
    },
    "mechanical/M-2103": {
        "group": "shafts",
        "slug": "m-2103-stepped-shaft-twist",
        "featured_case": "M-2103-V1",
        "guidance": (
            "Use this for a shaft with shoulders: list its steps from the point where the torque enters to "
            "the point where it leaves. It returns the stiffness that a torsional vibration model needs "
            "(mechanical/M-2109), the twist under a torque, and which step gives most of it, which is the one "
            "worth making thicker. For a single diameter with allowable values use mechanical/M-2005."
        ),
        "formulas_latex": [
            r"I_i = \frac{\pi (D_i^4 - b_i^4)}{32}",
            r"\frac{1}{k_t} = \sum \frac{L_i}{G\, I_i}",
            r"\theta = \frac{T}{k_t}",
            r"\tau_{max} = \max \frac{T\, D_i}{2\, I_i}",
            r"L_{eq} = \sum L_i\, \frac{\pi d_{ref}^4 / 32}{I_i}",
        ],
    },
    "mechanical/M-2104": {
        "group": "shaft-vibration",
        "slug": "m-2104-single-disk-critical-speed",
        "featured_case": "M-2104-V1",
        "guidance": (
            "Use this for a rotor with one dominant mass, such as a fan, pump or grinding wheel, on a shaft "
            "that is light by comparison. Choose where the disk sits and how the bearings hold the shaft; "
            "when in doubt calculate both the hinged and the clamped case. Add the bearing stiffness if you "
            "know it, since soft bearings lower the speed. Keep the operating speed at least 20 % away from "
            "the result."
        ),
        "formulas_latex": [
            r"b = L - a, \quad I = \frac{\pi (d^4 - d_i^4)}{64}",
            r"\frac{1}{k} = \frac{a^2 b^2}{3 E I L} \quad \text{(between hinged bearings)}",
            r"\frac{1}{k} = \frac{a^3 b^3}{3 E I L^3} \quad \text{(between clamped bearings)}",
            r"\frac{1}{k} = \frac{a^2 (L + a)}{3 E I} \quad \text{(overhung)}",
            r"\frac{1}{k} = \frac{a^3}{3 E I} \quad \text{(cantilever)}",
            r"\omega = \sqrt{\frac{k}{m}}, \quad n_c = \frac{60\, \omega}{2 \pi}",
            r"\delta = \frac{m\, g}{k}",
        ],
    },
    "mechanical/M-2105": {
        "group": "shaft-vibration",
        "slug": "m-2105-rayleigh-critical-speed",
        "featured_case": "M-2105-V2",
        "guidance": (
            "Use this when a shaft carries several gears, pulleys or disks and its static deflections under "
            "the weights are known, from a beam calculation or a finite element model. Enter mass and "
            "deflection of each body, with the shaft divided into a few lengths if it is heavy. The answer is "
            "very close, slightly on the high side. If you have critical speeds instead of deflections, use "
            "mechanical/M-2106, which errs on the low side."
        ),
        "formulas_latex": [
            r"\omega = \sqrt{\frac{g \sum m_i\, \delta_i}{\sum m_i\, \delta_i^2}}",
            r"n_c = \frac{60\, \omega}{2 \pi}",
            r"\delta_e = \frac{\sum m_i\, \delta_i^2}{\sum m_i\, \delta_i}",
        ],
    },
    "mechanical/M-2106": {
        "group": "shaft-vibration",
        "slug": "m-2106-dunkerley-critical-speed",
        "featured_case": "M-2106-V1",
        "guidance": (
            "Use this to combine critical speeds that were found one mass at a time: each disk alone on the "
            "massless shaft from mechanical/M-2104, and the bare shaft from mechanical/M-2107. The result is "
            "always below the true value, so it is on the safe side for a machine that runs below its first "
            "critical speed. The largest share shows which mass to move or lighten."
        ),
        "formulas_latex": [
            r"\frac{1}{n_c^2} = \sum \frac{1}{n_i^2}",
            r"f_1 = \frac{n_c}{60}",
        ],
    },
    "mechanical/M-2107": {
        "group": "shaft-vibration",
        "slug": "m-2107-uniform-shaft-critical-speed",
        "featured_case": "M-2107-V1",
        "guidance": (
            "Use this for long shafts without heavy parts on them: drive shafts, cardan tubes, line shafts "
            "and screws. It returns the first three critical speeds and, for a given operating speed, the "
            "longest length between supports. A tube of the same outside diameter reaches a higher speed than "
            "a solid bar. For a sleeve or filling add its mass per length; for disks go on with "
            "mechanical/M-2106."
        ),
        "formulas_latex": [
            r"I = \frac{\pi (d^4 - d_i^4)}{64}, \quad \mu = \rho\, \frac{\pi (d^2 - d_i^2)}{4} + \mu_a",
            r"\omega_i = \lambda_i^2 \sqrt{\frac{E I}{\mu L^4}}, \quad n_i = \frac{60\, \omega_i}{2 \pi}",
            r"\sin \lambda = 0 \quad \text{(hinged, hinged)}",
            r"\tan \lambda = \tanh \lambda \quad \text{(clamped, hinged)}",
            r"\cos \lambda \cosh \lambda = 1 \quad \text{(clamped, clamped)}",
            r"\cos \lambda \cosh \lambda = -1 \quad \text{(cantilever)}",
            r"L_{max} = L \sqrt{\frac{n_1}{n}}",
        ],
    },
    "mechanical/M-2109": {
        "group": "shaft-vibration",
        "slug": "m-2109-torsional-natural-frequency",
        "featured_case": "M-2109-V1",
        "guidance": (
            "Use this for a drive train that can be reduced to a motor, a machine and perhaps a coupling half "
            "or gearbox between them. Take shaft stiffness from mechanical/M-2103 and coupling stiffness from "
            "the catalogue; parts behind a gear are referred to one shaft with the speed ratio squared. Set "
            "the excitation order to the pulses per revolution, such as the number of blades or firings, and "
            "keep the operating speed clear of the resonance speeds."
        ),
        "formulas_latex": [
            r"\omega^2 = \frac{k_1 (J_1 + J_2)}{J_1 J_2} \quad \text{(two inertias)}",
            r"\omega^4 - p\, \omega^2 + q = 0 \quad \text{(three inertias)}",
            r"p = \frac{k_1}{J_1} + \frac{k_1 + k_2}{J_2} + \frac{k_2}{J_3}",
            r"q = \frac{k_1 k_2 (J_1 + J_2 + J_3)}{J_1 J_2 J_3}",
            r"f = \frac{\omega}{2 \pi}, \quad n = \frac{60 f}{h}",
            r"\frac{\varphi_2}{\varphi_1} = 1 - \frac{\omega_1^2 J_1}{k_1}",
            r"x_n = \frac{J_2}{J_1 + J_2}",
        ],
    },
    "mechanical/M-2110": {
        "group": "shaft-vibration",
        "slug": "m-2110-multi-rotor-torsional-frequency",
        "featured_case": "M-2110-X1",
        "guidance": (
            "Use this for engines, pump and compressor lines and rolling mill drives with more than three "
            "rotors. List the rotors in order with the stiffness to the next one, from mechanical/M-2103 for "
            "shafts and from the catalogue for couplings. Parts behind a gear keep their own values: give "
            "their speed ratio. Join a gear pair into one row with mechanical/M-2111. The most loaded shaft "
            "is the one that breaks first at resonance if all have the same size."
        ),
        "formulas_latex": [
            r"J_i' = J_i\, i_i^2, \quad k_i' = k_i\, i_i^2",
            r"T_i = T_{i-1} + \omega^2 J_i'\, \varphi_i",
            r"\varphi_{i+1} = \varphi_i - \frac{T_i}{k_i'}",
            r"T_z = 0 \quad \text{(free end)}",
            r"f = \frac{\omega}{2 \pi}, \quad n = \frac{60 f}{h}",
        ],
    },
    "mechanical/M-2111": {
        "group": "shaft-vibration",
        "slug": "m-2111-geared-inertia-referred",
        "featured_case": "M-2111-V1",
        "guidance": (
            "Use this to bring the parts of a gearbox or belt drive to one shaft. The total inertia is what a "
            "motor has to accelerate; the series stiffness is what a torsional vibration model needs. Enter "
            "each part with the speed at which it turns. For a gear pair, enter pinion and gear alone and use "
            "their total as one rotor in mechanical/M-2110. The rows named in the result show which part is "
            "worth changing."
        ),
        "formulas_latex": [
            r"J_i' = J_i \left( \frac{n_i}{n_{ref}} \right)^2",
            r"k_i' = k_i \left( \frac{n_i}{n_{ref}} \right)^2",
            r"J_{ref} = \sum J_i'",
            r"\frac{1}{k_{ref}} = \sum \frac{1}{k_i'}",
            r"W = \frac{J_{ref}}{2} \left( \frac{2 \pi n_{ref}}{60} \right)^2",
        ],
    },
    "mechanical/M-2116": {
        "group": "shafts",
        "slug": "m-2116-shaft-thermal-growth",
        "featured_case": "M-2116-V1",
        "guidance": (
            "Use this to decide whether both bearings of a shaft may be fixed or one of them has to float, "
            "and how much play it needs. Take the hottest shaft and the coldest housing that occur together, "
            "often shortly after the start. Give a shaft diameter to see the axial force that builds up "
            "without play; it quickly exceeds what a bearing can take. For the effect on the fit see "
            "mechanical/M-1014."
        ),
        "formulas_latex": [
            r"\Delta L_s = \alpha_s L (t_s - t_0)",
            r"\Delta L_h = \alpha_h L (t_h - t_0)",
            r"\Delta L = \Delta L_s - \Delta L_h",
            r"s_r = s - |\Delta L|",
            r"F = \frac{\max(|\Delta L| - s,\, 0)}{\frac{L}{E A} + \frac{1}{k}}, \quad A = \frac{\pi (d^2 - d_i^2)}{4}",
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
    "mechanical/M-2401": {
        "group": "interference-fits",
        "slug": "m-2401-interference-fit-pressure",
        "featured_case": "M-2401-V1",
        "guidance": (
            "Use this for gears, couplings, wheels and rings held on a shaft by friction alone. Take the "
            "smallest and largest interference of the fit from mechanical/M-1003: the smallest decides "
            "whether the joint holds, the largest whether hub or shaft yields. Give a friction coefficient "
            "that suits the materials and the way of joining. Go on with mechanical/M-2404 for pressing or "
            "mechanical/M-2405 for shrinking."
        ),
        "formulas_latex": [
            r"Q = \frac{d}{D}, \quad q = \frac{d_i}{d}",
            r"K = \frac{1}{E_h} \left( \frac{1 + Q^2}{1 - Q^2} + \nu_h \right) + \frac{1}{E_s} \left( \frac{1 + q^2}{1 - q^2} - \nu_s \right)",
            r"p = \frac{U - G}{d\, K}",
            r"F_s = \mu\, p_{min}\, \pi d\, l, \quad T_s = \frac{F_s\, d}{2}",
            r"S_R = \frac{F_s}{\sqrt{(2 T / d)^2 + F_a^2}}",
            r"\sigma_t = p_{max} \frac{1 + Q^2}{1 - Q^2}",
            r"\sigma_h = p_{max} \frac{\sqrt{3 + Q^4}}{1 - Q^2}",
            r"\sigma_s = p_{max} \ \text{(solid)}, \quad \sigma_s = \frac{2\, p_{max}}{1 - q^2} \ \text{(hollow)}",
        ],
    },
    "mechanical/M-2404": {
        "group": "interference-fits",
        "slug": "m-2404-press-in-force",
        "featured_case": "M-2404-V1",
        "guidance": (
            "Use this to choose a press for an interference fit and to see whether the parts can be taken "
            "apart again. Enter the largest interference of the fit, since that gives the largest force. "
            "Breaking a joint loose usually takes another friction coefficient than pressing it in, so give "
            "both if you know them. If the force is too large for the press or the shaft, heat the hub "
            "instead, see mechanical/M-2405."
        ),
        "formulas_latex": [
            r"K = \frac{1}{E_h} \left( \frac{1 + Q^2}{1 - Q^2} + \nu_h \right) + \frac{1}{E_s} \left( \frac{1 + q^2}{1 - q^2} - \nu_s \right), \quad Q = \frac{d}{D},\ q = \frac{d_i}{d}",
            r"p = \frac{U - G}{d\, K}",
            r"F_{in} = \mu_{in}\, p\, \pi d\, l",
            r"F_{out} = \mu_{out}\, p\, \pi d\, l",
            r"W = \frac{F_{in}\, l}{2}",
            r"\sigma_c = \frac{4\, F_{in}}{\pi (d^2 - d_i^2)}",
        ],
    },
    "mechanical/M-2405": {
        "group": "interference-fits",
        "slug": "m-2405-shrink-fit-temperature",
        "featured_case": "M-2405-V2",
        "guidance": (
            "Use this to find the oven temperature for a gear, coupling or bearing ring that is to slide over "
            "its shaft without force. Add a clearance for handling and for the heat lost on the way. If the "
            "hub must stay below a limit, as hardened gears and bearings do, give it as max_hub_temperature "
            "and the result shows how cold the shaft has to be. The joint pressure afterwards comes from "
            "mechanical/M-2401."
        ),
        "formulas_latex": [
            r"t_h = t_0 + \frac{\frac{U + S}{d} + \alpha_s (t_s - t_0)}{\alpha_h}",
            r"\Delta d = \alpha_h\, d\, (t_h - t_0)",
            r"t_{s,req} = t_0 - \frac{\frac{U + S}{d} - \alpha_h (t_{lim} - t_0)}{\alpha_s}",
        ],
    },
    "mechanical/M-3005": {
        "group": "rolling-bearings",
        "slug": "m-3005-bearing-equivalent-load",
        "featured_case": "M-3005-V1",
        "guidance": (
            "Use this before a life calculation when a bearing carries an axial load as well as a radial one. "
            "Tapered, spherical and other roller bearings and self-aligning ball bearings need only the "
            "contact angle. For deep groove and angular contact ball bearings choose factors_from_catalogue "
            "and enter e, X and Y of the bearing. Remember the axial force that a tapered bearing at the "
            "other end of the shaft adds. Go on with mechanical/M-3101 for the life."
        ),
        "formulas_latex": [
            r"P = X F_r + Y F_a",
            r"e = 1.5 \tan \alpha",
            r"X = 1,\ Y = 0 \mid 0.45 \cot \alpha \mid 0.42 \cot \alpha \quad (F_a/F_r \le e)",
            r"X = 0.4 \mid 0.67 \mid 0.65 \quad (F_a/F_r > e)",
            r"Y = 0.4 \cot \alpha \mid 0.67 \cot \alpha \mid 0.65 \cot \alpha \quad (F_a/F_r > e)",
        ],
    },
    "mechanical/M-3007": {
        "group": "rolling-bearings",
        "slug": "m-3007-bearing-static-load",
        "featured_case": "M-3007-V1",
        "guidance": (
            "Use this for bearings that stand still under load, turn very slowly, swing, or take shocks: "
            "there dents in the raceway set the limit, not fatigue. Enter the largest loads that act "
            "together, not the average ones. Take C_0 and the recommended safety factor from the bearing "
            "catalogue. For bearings that run at speed check the life with mechanical/M-3101 as well, and the "
            "static load for the peak."
        ),
        "formulas_latex": [
            r"P_0 = \max(X_0 F_r + Y_0 F_a,\ F_r) \quad \text{(radial bearings)}",
            r"X_0 = 0.6,\ Y_0 = 0.5 \quad \text{(deep groove ball)}",
            r"X_0 = 0.5,\ Y_0 = 0.22 \cot \alpha \quad \text{(single row, roller or self-aligning)}",
            r"X_0 = 1,\ Y_0 = 0.44 \cot \alpha \quad \text{(double row, roller or self-aligning)}",
            r"P_0 = 2.3\, F_r \tan \alpha + F_a \quad \text{(thrust bearings)}",
            r"S_0 = \frac{C_0}{P_0}",
            r"C_{0,req} = S_{req}\, P_0",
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
    "mechanical/M-3108": {
        "group": "rolling-bearings",
        "slug": "m-3108-bearing-reliability-weibull",
        "featured_case": "M-3108-V1",
        "guidance": (
            "Use this when 90 % is not the reliability you need, or to judge how many bearings of a fleet "
            "will have failed by a certain time. Start from the L10 life of mechanical/M-3101 in hours. Give "
            "a reliability to get the life, a service time to get the reliability, or both. To choose a "
            "bearing for a higher reliability use mechanical/M-3107; for several different bearings in one "
            "machine use mechanical/M-3109."
        ),
        "formulas_latex": [
            r"a_1 = \left[ \frac{\ln(100/S)}{\ln(100/90)} \right]^{1/e}",
            r"L_S = a_1 L_{10}",
            r"S_t = 100 \exp \left[ -\ln \frac{100}{90} \left( \frac{t}{L_{10}} \right)^e \right]",
            r"N_f = N \left( 1 - \frac{S_t}{100} \right)",
            r"S_N = 100 \left( \frac{S_t}{100} \right)^N",
            r"L_m = L_{10} \frac{\Gamma(1 + 1/e)}{[\ln(100/90)]^{1/e}}",
        ],
    },
    "mechanical/M-3109": {
        "group": "rolling-bearings",
        "slug": "m-3109-bearing-system-life",
        "featured_case": "M-3109-V2",
        "guidance": (
            "Use this for a gearbox, spindle or conveyor that stops when any of its bearings fails. Its life "
            "is always below that of the weakest bearing: four equal bearings together reach about 40 % of "
            "the life of one. Enter the L10 life of each from mechanical/M-3101 and see which one to enlarge. "
            "Give a required life to get the life each bearing would need."
        ),
        "formulas_latex": [
            r"L_{sys} = \left( \sum N_i L_i^{-e} \right)^{-1/e}",
            r"S_t = 100 \exp \left[ -\ln \frac{100}{90} \left( \frac{t}{L_{sys}} \right)^e \right]",
            r"L_1 = L_{req} \left( \sum N_i \right)^{1/e}",
        ],
    },
    "mechanical/M-4002": {
        "group": "cylindrical-gears",
        "slug": "m-4002-involute-function",
        "featured_case": "M-4002-V1",
        "guidance": (
            "Use this to solve gear formulas by hand that contain inv α. Give the angle to get the function, "
            "or the value of the function to get the angle back. For a point on a real flank give its "
            "diameter together with the base diameter from mechanical/M-4003."
        ),
        "formulas_latex": [
            r"\operatorname{inv} \alpha = \tan \alpha - \alpha",
            r"\cos \alpha = \frac{d_b}{d_y}",
            r"\xi = \tan \alpha",
            r"\rho = \frac{d_b}{2} \tan \alpha",
        ],
    },
    "mechanical/M-4003": {
        "group": "cylindrical-gears",
        "slug": "m-4003-cylindrical-gear-dimensions",
        "featured_case": "M-4003-V1",
        "guidance": (
            "Start a gear here. Give the normal module, the number of teeth and, for helical teeth, the helix "
            "angle. Without other data the standard basic rack of ISO 53 is used. For a pair with profile "
            "shift, take the coefficients from mechanical/M-4006 and the tip shortening from "
            "mechanical/M-4005 first."
        ),
        "formulas_latex": [
            r"d = \frac{z m_n}{\cos \beta}, \quad d_b = d \cos \alpha_t, \quad \tan \alpha_t = \frac{\tan \alpha_n}{\cos \beta}",
            r"d_a = d + 2 m_n (h_a^* + x - k)",
            r"d_f = d - 2 m_n (h_f^* - x)",
            r"s_n = m_n \left( \frac{\pi}{2} + 2 x \tan \alpha_n \right)",
            r"s_{at} = d_a \left( \frac{s_t}{d} + \operatorname{inv} \alpha_t - \operatorname{inv} \alpha_{at} \right), \quad s_{an} = s_{at} \cos \beta_a",
            r"x_{min} = h_{Ff}^* - \frac{z \sin^2 \alpha_t}{2 \cos \beta}",
        ],
    },
    "mechanical/M-4005": {
        "group": "cylindrical-gears",
        "slug": "m-4005-gear-centre-distance",
        "featured_case": "M-4005-V1",
        "guidance": (
            "Use this when two gears have to fit a centre distance that module and numbers of teeth do not "
            "give by themselves. Give the centre distance to get the sum of the profile shifts, or the sum to "
            "get the distance. Then divide the sum with mechanical/M-4006 and check the contact ratio with "
            "mechanical/M-4007."
        ),
        "formulas_latex": [
            r"a_d = \frac{m_n (z_1 + z_2)}{2 \cos \beta}",
            r"\cos \alpha_{wt} = \frac{a_d \cos \alpha_t}{a}",
            r"\Sigma x = \frac{(z_1 + z_2)(\operatorname{inv} \alpha_{wt} - \operatorname{inv} \alpha_t)}{2 \tan \alpha_n}",
            r"y = \frac{a - a_d}{m_n}, \quad k = \Sigma x - y",
            r"d_{w1} = \frac{2 a z_1}{z_1 + z_2}",
        ],
    },
    "mechanical/M-4006": {
        "group": "cylindrical-gears",
        "slug": "m-4006-profile-shift-split",
        "featured_case": "M-4006-V1",
        "guidance": (
            "Use this after mechanical/M-4005 to share the sum of the profile shifts between the two gears. "
            "The factor λ decides how much goes to the pinion: 0.5 to 0.75 suits speed reducing drives, 0 to "
            "0.5 speed increasing ones. The limits show whether a gear gets close to undercut or to a pointed "
            "tooth."
        ),
        "formulas_latex": [
            r"u = \frac{z_2}{z_1} \le 5",
            r"x_1 = \lambda \frac{u - 1}{u + 1} + \frac{\Sigma x}{u + 1}",
            r"x_2 = \Sigma x - x_1",
            r"z_v = \frac{z}{\cos^2 \beta_b \cos \beta}",
        ],
    },
    "mechanical/M-4007": {
        "group": "cylindrical-gears",
        "slug": "m-4007-gear-contact-ratio",
        "featured_case": "M-4007-V1",
        "guidance": (
            "Use this to see how many teeth share the load on average. A spur gear pair should stay above "
            "about 1.2 so that the next tooth takes over in time. Give the profile shifts, and the real tip "
            "diameters if the gears are already drawn. With a face width the overlap ratio of helical teeth "
            "is added."
        ),
        "formulas_latex": [
            r"g_\alpha = \frac{\sqrt{d_{a1}^2 - d_{b1}^2} + \sqrt{d_{a2}^2 - d_{b2}^2}}{2} - a \sin \alpha_{wt}",
            r"p_{bt} = \frac{\pi m_n \cos \alpha_t}{\cos \beta}",
            r"\varepsilon_\alpha = \frac{g_\alpha}{p_{bt}}",
            r"\varepsilon_\beta = \frac{b \sin \beta}{\pi m_n}",
            r"\varepsilon_\gamma = \varepsilon_\alpha + \varepsilon_\beta",
        ],
    },
    "mechanical/M-4008": {
        "group": "cylindrical-gears",
        "slug": "m-4008-gear-undercut-limits",
        "featured_case": "M-4008-P1",
        "guidance": (
            "Use this for pinions with few teeth. A small profile shift leaves a foot that the cutter "
            "undercuts, a large one leaves a thin tip. The result gives the room between the two. Hardened "
            "gears need a thicker tip than soft ones, so set the least tip thickness to suit your heat "
            "treatment."
        ),
        "formulas_latex": [
            r"x_{min} = h_{Ff}^* - \frac{z \sin^2 \alpha_t}{2 \cos \beta}",
            r"z_{min} = \left\lceil \frac{2 (h_{Ff}^* - x) \cos \beta}{\sin^2 \alpha_t} \right\rceil",
            r"s_{an} = d_a \left( \frac{s_t}{d} + \operatorname{inv} \alpha_t - \operatorname{inv} \alpha_{at} \right) \cos \beta_a, \quad d_a = d + 2 m_n (h_a^* + x)",
            r"s_{an}(x_{max}) = s_{an}^* m_n, \quad s_{an}(x_{sp}) = 0",
        ],
    },
    "mechanical/M-4011": {
        "group": "cylindrical-gears",
        "slug": "m-4011-gear-specific-sliding",
        "featured_case": "M-4011-V1",
        "guidance": (
            "Use this to judge wear and scuffing of a gear pair. The flanks only roll at the pitch point; "
            "towards the ends of the contact they slide. A good choice of the profile shifts makes the "
            "specific sliding at both ends about equal. Change the shifts with the same sum and compare the "
            "results."
        ),
        "formulas_latex": [
            r"\rho_{A2} = \frac{\sqrt{d_{a2}^2 - d_{b2}^2}}{2}, \quad \rho_{A1} = a \sin \alpha_{wt} - \rho_{A2}",
            r"\rho_{E1} = \frac{\sqrt{d_{a1}^2 - d_{b1}^2}}{2}, \quad \rho_{E2} = a \sin \alpha_{wt} - \rho_{E1}",
            r"\zeta_1 = 1 - \frac{\rho_2}{u \rho_1}, \quad \zeta_2 = 1 - \frac{u \rho_1}{\rho_2}",
            r"v_g = \omega_1 \left( 1 + \frac{1}{u} \right) g",
        ],
    },
    "mechanical/M-4012": {
        "group": "cylindrical-gears",
        "slug": "m-4012-gear-tooth-thickness",
        "featured_case": "M-4012-V1",
        "guidance": (
            "Use this to find how thick a tooth is, or how wide its space, on any circle: at the tip, at the "
            "start of the root fillet or on the working pitch circle. Enter the reduction of the tooth "
            "thickness if the gear is made with backlash."
        ),
        "formulas_latex": [
            r"s_t = \frac{m_n \left( \frac{\pi}{2} + 2 x \tan \alpha_n \right) - \Delta s_n}{\cos \beta}",
            r"\cos \alpha_{yt} = \frac{d_b}{d_y}",
            r"s_{yt} = d_y \left( \frac{s_t}{d} + \operatorname{inv} \alpha_t - \operatorname{inv} \alpha_{yt} \right)",
            r"e_{yt} = \frac{\pi d_y}{z} - s_{yt}",
            r"s_{yn} = s_{yt} \cos \beta_y, \quad \tan \beta_y = \tan \beta \, \frac{d_y}{d}",
        ],
    },
    "mechanical/M-4018": {
        "group": "cylindrical-gears",
        "slug": "m-4018-rack-and-pinion",
        "featured_case": "M-4018-V1",
        "guidance": (
            "Use this for linear axes, gates and steering racks. The travel per turn depends on module, teeth "
            "and helix angle, not on the profile shift. Give the height of the rack from its back to the "
            "datum line to get the mounting distance of the shaft, and add torque and speed for force and "
            "speed of the rack."
        ),
        "formulas_latex": [
            r"d = \frac{z m_n}{\cos \beta}, \quad s_1 = \pi d",
            r"a = \frac{d}{2} + x m_n, \quad a_0 = a + h_0",
            r"g_\alpha = \frac{\sqrt{d_a^2 - d_b^2}}{2} - \frac{d}{2} \sin \alpha_t + \frac{m_n (h_a^* - x)}{\sin \alpha_t}",
            r"\varepsilon_\alpha = \frac{g_\alpha z}{\pi d_b}",
            r"v = \pi d n, \quad F_t = \frac{2 T}{d}",
        ],
    },
    "mechanical/M-4019": {
        "group": "gear-trains",
        "slug": "m-4019-gear-ratio-matching",
        "featured_case": "M-4019-V1",
        "guidance": (
            "Use this when a ratio is wanted and the numbers of teeth are still open. If the centre distance "
            "is fixed, give the sum of the teeth as well. Ask for hunting teeth where even wear matters. The "
            "numbers found go into mechanical/M-4005, and mechanical/M-4008 shows whether the pinion needs a "
            "profile shift."
        ),
        "formulas_latex": [
            r"i_x = \frac{z_2}{z_1} \quad \text{or} \quad i_x = \frac{z_2}{z_1} \cdot \frac{z_4}{z_3}",
            r"\delta = \frac{i_x}{i} - 1, \quad |\delta| \to \min, \quad z_{min} \le z \le z_{max}",
        ],
    },
    "mechanical/M-4020": {
        "group": "gear-trains",
        "slug": "m-4020-gear-mass-inertia",
        "featured_case": "M-4020-X1",
        "guidance": (
            "Use this for start-up times, brakes and vibration. A gear without a web only needs diameter, "
            "width and bore. For the diameter take the reference circle: tooth tips and spaces nearly balance "
            "there. The inertia goes into mechanical/M-2111 or mechanical/M-2109. It also works for pulleys "
            "and flywheels."
        ),
        "formulas_latex": [
            r"m = \sum \frac{\pi}{4} \rho b (D^2 - d^2)",
            r"J = \sum \frac{m (D^2 + d^2)}{8}",
            r"J_o = n_h m_o \left( \frac{d_o^2}{8} + \frac{D_o^2}{4} \right)",
            r"k = \sqrt{\frac{J}{m}}, \quad GD^2 = 4 J",
            r"W = \frac{J \omega^2}{2}, \quad \omega = \frac{2 \pi n}{60}",
        ],
    },
    "mechanical/M-4101": {
        "group": "gear-measurement",
        "slug": "m-4101-gear-span-measurement",
        "featured_case": "M-4101-V1",
        "guidance": (
            "Use this in the workshop to check a gear with a plate micrometer, or to find the profile shift "
            "of an unknown gear. The calculation proposes how many teeth to span. Give the measured value to "
            "get the deviation of the tooth thickness. Take the allowance for backlash from the drawing."
        ),
        "formulas_latex": [
            r"W_k = m_n \cos \alpha_n \left[ (k - 0.5) \pi + z \operatorname{inv} \alpha_t \right] + 2 x m_n \sin \alpha_n",
            r"k = \frac{z}{\pi} \left[ \frac{\tan \alpha_v}{\cos^2 \beta_b} - \frac{2 x \tan \alpha_n}{z} - \operatorname{inv} \alpha_t \right] + 0.5",
            r"\cos \alpha_v = \frac{z \cos \alpha_t}{z + 2 x \cos \beta}",
            r"d_M = \sqrt{d_b^2 + (W_k \cos \beta_b)^2}",
            r"b_{min} = W_k \sin \beta_b",
            r"E_s = \frac{E_W}{\cos \alpha_n}, \quad W_k(x_m) = W_m",
        ],
    },
    "mechanical/M-4102": {
        "group": "gear-measurement",
        "slug": "m-4102-gear-over-pins",
        "featured_case": "M-4102-V1",
        "guidance": (
            "Use this for gears that are too small, too narrow or internal, where a span cannot be measured. "
            "Without a pin diameter a common size is proposed; enter the real diameter of the pins you have. "
            "Give the measured value to get the tooth thickness deviation and the profile shift."
        ),
        "formulas_latex": [
            r"\operatorname{inv} \alpha_{Rt} = \operatorname{inv} \alpha_t + \frac{D_M}{z m_n \cos \alpha_n} - \frac{\pi}{2 z} + \frac{2 x \tan \alpha_n}{z} \quad \text{(external)}",
            r"\operatorname{inv} \alpha_{Rt} = \operatorname{inv} \alpha_t - \frac{D_M}{z m_n \cos \alpha_n} + \frac{\pi}{2 z} + \frac{2 x \tan \alpha_n}{z} \quad \text{(internal)}",
            r"d_K = \frac{d_b}{\cos \alpha_{Rt}}",
            r"M_R = d_K \pm D_M \quad (z \text{ even})",
            r"M_R = d_K \cos \frac{90^\circ}{z} \pm D_M \quad (z \text{ odd})",
            r"A_M = \frac{\cos \alpha_t}{\cos \beta \sin \alpha_{Rt}} \; \left( \cdot \cos \frac{90^\circ}{z} \text{ for odd } z \right)",
        ],
    },
    "mechanical/M-4103": {
        "group": "gear-measurement",
        "slug": "m-4103-chordal-tooth-thickness",
        "featured_case": "M-4103-V1",
        "guidance": (
            "Use this to set a gear tooth caliper, mostly for large gears that do not fit a micrometer. Set "
            "the height first, then read the chord. The constant chord is handy because it is the same for "
            "every number of teeth. Both heights start at the tip circle, so measure the real tip diameter as "
            "well."
        ),
        "formulas_latex": [
            r"s_n = m_n \left( \frac{\pi}{2} + 2 x \tan \alpha_n \right) - \Delta s_n",
            r"z_v = z \, \frac{\operatorname{inv} \alpha_t}{\operatorname{inv} \alpha_n}, \quad \psi = \frac{s_n}{m_n z_v}",
            r"s_c = m_n z_v \sin \psi",
            r"h_c = m_n (h_a^* + x - k) + \frac{m_n z_v}{2} (1 - \cos \psi)",
            r"s_{cc} = s_n \cos^2 \alpha_n",
            r"h_{cc} = m_n (h_a^* + x - k) - \frac{s_{cc}}{2} \tan \alpha_n",
        ],
    },
    "mechanical/M-4201": {
        "group": "cylindrical-gears",
        "slug": "m-4201-gear-tooth-forces",
        "featured_case": "M-4201-V2",
        "guidance": (
            "Use this for the loads that a gear puts on its shaft. Give the torque, or power and speed. For "
            "gears with profile shift, take the working pressure angle from mechanical/M-4005. Carry the "
            "forces and the tilting moment into the shaft and bearing calculations, for example "
            "mechanical/M-2001 and mechanical/M-3005."
        ),
        "formulas_latex": [
            r"T = K_A \frac{P}{\omega}, \quad \omega = \frac{2 \pi n}{60}",
            r"F_{bt} = \frac{2 T}{d_b}, \quad d_b = \frac{z m_n \cos \alpha_t}{\cos \beta}",
            r"F_t = F_{bt} \cos \alpha_{wt}, \quad F_r = F_{bt} \sin \alpha_{wt}",
            r"F_a = F_{bt} \tan \beta_b, \quad \sin \beta_b = \sin \beta \cos \alpha_n",
            r"F_n = \frac{F_{bt}}{\cos \beta_b}",
            r"d_w = \frac{d_b}{\cos \alpha_{wt}}, \quad M_a = \frac{F_a d_w}{2}",
        ],
    },
    "mechanical/M-4412": {
        "group": "gear-trains",
        "slug": "m-4412-gear-mesh-frequency",
        "featured_case": "M-4412-V1",
        "guidance": (
            "Use this to read a vibration spectrum of a gearbox. A strong line at the mesh frequency is "
            "normal. Sidebands at the distance of one shaft speed point to a fault on that shaft, such as a "
            "damaged tooth or a bent shaft. A common divisor of the two numbers of teeth lets the same teeth "
            "meet too often."
        ),
        "formulas_latex": [
            r"f_1 = \frac{n_1}{60}, \quad f_z = z_1 f_1 = z_2 f_2",
            r"f_k = k f_z, \quad f_k \pm j f_1, \quad f_k \pm j f_2",
            r"f_h = \frac{f_z g}{z_1 z_2}, \quad N_h = \frac{z_2}{g}, \quad g = \gcd(z_1, z_2)",
        ],
    },
    "mechanical/M-4501": {
        "group": "bevel-worm-gears",
        "slug": "m-4501-bevel-gear-geometry",
        "featured_case": "M-4501-V1",
        "guidance": (
            "Start a bevel gear pair here. Give the module at the large end, both numbers of teeth and the "
            "face width. The angles and tip diameters are what the blank needs. For the forces go on to "
            "mechanical/M-4504."
        ),
        "formulas_latex": [
            r"\tan \delta_1 = \frac{\sin \Sigma}{\frac{z_2}{z_1} + \cos \Sigma}, \quad \delta_2 = \Sigma - \delta_1",
            r"d_e = m_e z, \quad R_e = \frac{d_{e1}}{2 \sin \delta_1}",
            r"h_{a1} = (h_a^* + x_1) m_e, \quad h_{a2} = (h_a^* - x_1) m_e",
            r"d_{ae} = d_e + 2 h_a \cos \delta, \quad t_e = R_e \cos \delta - h_a \sin \delta",
            r"\delta_a = \delta + \arctan \frac{h_a}{R_e}, \quad \delta_f = \delta - \arctan \frac{h_f}{R_e}",
            r"m_m = m_e \left( 1 - \frac{b}{2 R_e} \right), \quad d_m = z m_m",
            r"z_v = \frac{z}{\cos \delta}",
        ],
    },
    "mechanical/M-4504": {
        "group": "bevel-worm-gears",
        "slug": "m-4504-bevel-gear-forces",
        "featured_case": "M-4504-X1",
        "guidance": (
            "Use this for the shafts and bearings of a bevel gear drive. Straight teeth always push both "
            "gears away from the apex. With spiral teeth the hand and the direction of rotation decide; "
            "choose them so that the pinion is pushed outwards in its main direction. Give the two bearing "
            "positions to get the bearing loads of the pinion for mechanical/M-3005."
        ),
        "formulas_latex": [
            r"T_1 = \frac{P}{\omega_1}, \quad F_t = \frac{2 T_1}{d_{m1}}, \quad d_{m1} = m_e z_1 - b \sin \delta_1",
            r"F_{a1} = \frac{F_t}{\cos \beta_m} (\tan \alpha_n \sin \delta_1 \mp \sin \beta_m \cos \delta_1)",
            r"F_{r1} = \frac{F_t}{\cos \beta_m} (\tan \alpha_n \cos \delta_1 \pm \sin \beta_m \sin \delta_1)",
            r"F_{a2} = \frac{F_t}{\cos \beta_m} (\tan \alpha_n \sin \delta_2 \pm \sin \beta_m \cos \delta_2)",
            r"F_{r2} = \frac{F_t}{\cos \beta_m} (\tan \alpha_n \cos \delta_2 \mp \sin \beta_m \sin \delta_2)",
            r"R_B = \frac{\sqrt{\left( \frac{F_{a1} d_{m1}}{2} - l_A F_{r1} \right)^2 + (l_A F_t)^2}}{|l_B - l_A|}",
        ],
    },
    "mechanical/M-4601": {
        "group": "bevel-worm-gears",
        "slug": "m-4601-worm-gear-geometry",
        "featured_case": "M-4601-P5",
        "guidance": (
            "Start a worm gear here. Module, starts, teeth and the diameter quotient fix the gear. A small "
            "quotient gives a large lead angle and a good efficiency, but a thin worm. Give a round centre "
            "distance to get the profile shift of the wheel. Then check mechanical/M-4602 for efficiency and "
            "mechanical/M-4604 for the stiffness of the worm."
        ),
        "formulas_latex": [
            r"d_1 = q m, \quad d_2 = z_2 m, \quad \tan \gamma = \frac{z_1}{q}",
            r"a = \frac{d_1 + d_2}{2} + x m",
            r"p_x = \pi m, \quad p_z = z_1 p_x, \quad m_n = m \cos \gamma",
            r"d_{a1} = d_1 + 2 m, \quad d_{f1} = d_1 - 2 m (2.2 \cos \gamma - 1)",
            r"d_{a2} = d_2 + 2 m (2 \cos \gamma - 1 + x)",
            r"d_{f2} = d_2 - 2 m (1 + 0.2 \cos \gamma - x)",
            r"\tan \alpha_x = \frac{\tan \alpha_n}{\cos \gamma}",
            r"d_{b1} = \frac{d_1 \tan \gamma}{\tan \gamma_b}, \quad \cos \gamma_b = \cos \gamma \cos \alpha_n",
        ],
    },
    "mechanical/M-4602": {
        "group": "bevel-worm-gears",
        "slug": "m-4602-worm-gear-efficiency",
        "featured_case": "M-4602-V1",
        "guidance": (
            "Use this for the torque that arrives at the wheel, for the bearing loads and for the question "
            "whether a load can drive the worm backwards. The friction decides everything, so take it from "
            "the maker or run the calculation with a low and a high value. The loss goes into "
            "mechanical/M-4605 and the forces into mechanical/M-4604."
        ),
        "formulas_latex": [
            r"\tan \gamma = \frac{z_1 m}{d_1}, \quad \tan \rho' = \frac{\mu}{\cos \alpha_n}",
            r"\eta = \frac{\tan \gamma}{\tan(\gamma + \rho')}, \quad T_2 = T_1 i \eta \quad \text{(worm drives)}",
            r"\eta' = \frac{\tan(\gamma - \rho')}{\tan \gamma}, \quad T_1 = \frac{T_2 \eta'}{i} \quad \text{(wheel drives)}",
            r"F_{t1} = \frac{2 T_1}{d_1}, \quad F_{x1} = \frac{2 T_2}{z_2 m}",
            r"F_n = \frac{\sqrt{F_{t1}^2 + F_{x1}^2} \cos \rho'}{\cos \alpha_n}, \quad F_r = F_n \sin \alpha_n",
            r"\mu \ge \mu_s = \tan \gamma \cos \alpha_n \quad \text{(self-locking)}",
            r"v_g = \frac{\pi n_1 d_1}{60 \cos \gamma}, \quad P_v = P_{in} (1 - \eta)",
        ],
    },
    "mechanical/M-4604": {
        "group": "bevel-worm-gears",
        "slug": "m-4604-worm-shaft-deflection",
        "featured_case": "M-4604-X1",
        "guidance": (
            "Use this when the bearings of the worm are far apart or the worm is thin. A bent worm moves the "
            "contact to the edge of the wheel teeth. Take the forces from mechanical/M-4602 and the root "
            "diameter from mechanical/M-4601. Give the deflection that the maker or your design code allows "
            "to get the core diameter it needs."
        ),
        "formulas_latex": [
            r"I = \frac{\pi d_{f1}^4}{64}, \quad l_b = l - l_a",
            r"f_t = \frac{F_{t1} l_a^2 l_b^2}{3 E I l}",
            r"f_r = \frac{F_r l_a^2 l_b^2}{3 E I l} + \frac{F_{x1} d_1}{2} \cdot \frac{l_a l_b |l_b - l_a|}{3 E I l}",
            r"f = \sqrt{f_t^2 + f_r^2}",
            r"M_b = \sqrt{\left( \frac{F_{t1} l_a l_b}{l} \right)^2 + \left( \frac{F_r l_a l_b}{l} + \frac{F_{x1} d_1 \max(l_a, l_b)}{2 l} \right)^2}",
            r"\sigma_b = \frac{32 M_b}{\pi d_{f1}^3}",
        ],
    },
    "mechanical/M-4605": {
        "group": "bevel-worm-gears",
        "slug": "m-4605-worm-gearbox-temperature",
        "featured_case": "M-4605-V1",
        "guidance": (
            "Use this for gearboxes that run for hours. Worm gears lose much of their power as heat, and the "
            "oil limit often decides the size before the strength does. Give the power, the efficiency and "
            "the surface of the housing. With a temperature limit you also get the power that the gearbox can "
            "carry without a cooler."
        ),
        "formulas_latex": [
            r"P_v = P_1 (1 - \eta), \quad P_1 = \frac{P_2}{\eta}",
            r"\theta = \theta_0 + \frac{P_v - P_c}{k A}",
            r"A_{req} = \frac{P_v - P_c}{k (\theta_{max} - \theta_0)}, \quad P_k = P_v - k A (\theta_{max} - \theta_0)",
            r"P_{th} = \frac{k A (\theta_{max} - \theta_0) + P_c}{1 - \eta}",
            r"\theta_t = \theta - (\theta - \theta_0) e^{-t/\tau}, \quad \tau = \frac{C}{k A}",
        ],
    },
    "mechanical/M-4701": {
        "group": "gear-trains",
        "slug": "m-4701-planetary-gear-ratio",
        "featured_case": "M-4701-V1",
        "guidance": (
            "Start a planetary gear here. Give the teeth of sun and ring gear and two of the three speeds; "
            "the held member has zero. The planets do not change the ratio unless they are stepped, but their "
            "speed on the pins sizes the planet bearings. Then check the assembly with mechanical/M-4702."
        ),
        "formulas_latex": [
            r"i_0 = -\frac{z_r}{z_s} \quad \text{or} \quad i_0 = -\frac{z_p}{z_s} \cdot \frac{z_r}{z_{p2}}",
            r"n_s - n_c = i_0 (n_r - n_c)",
            r"i_{sc} = 1 - i_0, \quad i_{rc} = 1 - \frac{1}{i_0}",
            r"n_{pc} = -(n_s - n_c) \frac{z_s}{z_p}, \quad n_p = n_c + n_{pc}",
            r"f_z = \frac{|n_s - n_c| z_s}{60}",
        ],
    },
    "mechanical/M-4702": {
        "group": "gear-trains",
        "slug": "m-4702-planetary-gear-assembly",
        "featured_case": "M-4702-V1",
        "guidance": (
            "Use this right after choosing the numbers of teeth. Not every set can be assembled with equally "
            "spaced planets, and with a large ratio the planets get so big that they touch. The mesh phase "
            "shows whether all planets are hit at the same moment; a value other than zero usually runs "
            "quieter."
        ),
        "formulas_latex": [
            r"G = \frac{z_s + z_r}{N} \quad \text{or} \quad G = \frac{z_s z_{p2} + z_r z_p}{N \gcd(z_p, z_{p2})}",
            r"s_p = 2 a \sin \frac{\pi}{N} - d_{ap}, \quad d_{ap} = m (z_p + 2 h_a^*)",
            r"a_{sp} = \frac{m (z_s + z_p)}{2}, \quad a_{pr} = \frac{m_2 (z_r - z_{p2})}{2}",
            r"\varphi_z = \operatorname{frac} \frac{z_s}{N}, \quad \Delta \varphi = \frac{360^\circ}{z_s + z_r}",
        ],
    },
    "mechanical/M-4703": {
        "group": "gear-trains",
        "slug": "m-4703-planetary-gear-torques",
        "featured_case": "M-4703-V1",
        "guidance": (
            "Use this for the bolts that hold the ring gear, for the output shaft on the carrier and for the "
            "planet bearings. One torque fixes the other two. The planets rarely share the load evenly; raise "
            "the load sharing factor for four or more planets or stiff members. The pin force goes into "
            "mechanical/M-3101."
        ),
        "formulas_latex": [
            r"\frac{T_s}{z_s} = \frac{T_r}{z_r} = \frac{T_c}{z_s + z_r}",
            r"F_t = \frac{2 K_\gamma T_s}{N m z_s}",
            r"F_{rad} = F_t \tan \alpha_n, \quad F_n = \frac{F_t}{\cos \alpha_n}",
            r"F_c = m_p \left( \frac{2 \pi n_c}{60} \right)^2 a",
            r"F_p = \sqrt{(2 F_t)^2 + F_c^2}",
        ],
    },
    "mechanical/M-4704": {
        "group": "gear-trains",
        "slug": "m-4704-planetary-gear-efficiency",
        "featured_case": "M-4704-V1",
        "guidance": (
            "Use this to compare arrangements of a planetary set. The efficiency with the carrier at rest is "
            "the product of two ordinary mesh efficiencies. If much more power rolls through the meshes than "
            "the set passes on, the losses grow and the set can lock itself. For stepped planets take the "
            "basic ratio from mechanical/M-4701."
        ),
        "formulas_latex": [
            r"n_s - n_c = i_0 (n_r - n_c), \quad i_0 = -\frac{z_r}{z_s}",
            r"t_r = \frac{T_r}{T_s} = -i_0 \eta_0^w, \quad t_c = \frac{T_c}{T_s} = -1 - t_r",
            r"w = +1 \text{ if } T_s (n_s - n_c) > 0, \text{ otherwise } w = -1",
            r"\psi = \frac{|T_s (n_s - n_c)|}{\sum_{T n > 0} T n}",
            r"\eta = -\frac{\sum_{T n < 0} T n}{\sum_{T n > 0} T n}, \quad P_v = P (1 - \eta)",
        ],
    },
    "mechanical/M-5009": {
        "group": "springs",
        "slug": "m-5009-springs-series-parallel",
        "featured_case": "M-5009-V1",
        "guidance": (
            "Use this when several springs work together. Side by side they share the force and the set gets "
            "stiffer; in a row each carries the full force and the set gets softer. Take the single rates "
            "from mechanical/M-5101. For two springs one inside the other use mechanical/M-5114."
        ),
        "formulas_latex": [
            r"R = \sum N_i R_i, \quad F_i = R_i s \quad \text{(parallel)}",
            r"\frac{1}{R} = \sum \frac{N_i}{R_i}, \quad s_i = \frac{F}{R_i} \quad \text{(series)}",
            r"s = \frac{F}{R}, \quad W = \frac{F s}{2}",
        ],
    },
    "mechanical/M-5101": {
        "group": "springs",
        "slug": "m-5101-compression-spring-rate",
        "featured_case": "M-5101-P1",
        "guidance": (
            "Start here with a given compression spring. Wire, mean coil diameter and active coils give the "
            "rate and the stress. Use the stress without correction for a load that rarely changes and the "
            "corrected one for a moving load. Add free length and solid length to see what happens when the "
            "coils touch. For a new spring begin with mechanical/M-5102."
        ),
        "formulas_latex": [
            r"R = \frac{G d^4}{8 D^3 n}, \quad F = R s",
            r"\tau = \frac{8 D F}{\pi d^3}",
            r"w = \frac{D}{d}, \quad k = \frac{4 w - 1}{4 w - 4} + \frac{0.615}{w}, \quad \tau_k = k \tau",
            r"s_h = \frac{F - F_1}{R}, \quad \tau_{kh} = \frac{8 k D (F - F_1)}{\pi d^3}",
            r"F_c = R (L_0 - L_c), \quad \tau_c = \frac{8 D F_c}{\pi d^3} \le 0.56 R_m",
            r"W = \frac{F s}{2}",
        ],
    },
    "mechanical/M-5102": {
        "group": "springs",
        "slug": "m-5102-compression-spring-design",
        "featured_case": "M-5102-P1",
        "guidance": (
            "Use this for a new spring: give the force, the deflection, the room for the coil and the "
            "allowable stress. It returns the wire and the number of coils. Choose the next standard wire, "
            "enter it and run again. Then set the lengths with mechanical/M-5103 and check buckling with "
            "mechanical/M-5104."
        ),
        "formulas_latex": [
            r"d_{req} = \sqrt[3]{\frac{8 F D k}{\pi \tau_{zul}}}, \quad D = D_e - d \text{ or } D = D_i + d",
            r"k = 1 \text{ (resting load) or } k = \frac{4 w - 1}{4 w - 4} + \frac{0.615}{w} \text{ (moving load)}",
            r"R = \frac{F}{s}, \quad n = \frac{G d^4}{8 D^3 R}",
            r"\tau = \frac{8 D F k}{\pi d^3}, \quad w = \frac{D}{d}",
        ],
    },
    "mechanical/M-5103": {
        "group": "springs",
        "slug": "m-5103-spring-solid-length",
        "featured_case": "M-5103-P1",
        "guidance": (
            "Use this after wire and coils are fixed. It gives the length at which the coils touch, the gap "
            "that has to stay open and the free length to order. Give the deflection you need, or a free "
            "length to see how much of it can be used. A moving spring needs larger gaps."
        ),
        "formulas_latex": [
            r"n_t = n + 2, \quad L_c = n_t d_{max} \text{ (ground) or } (n_t + 1.5) d_{max} \quad \text{(cold)}",
            r"n_t = n + 1.5, \quad L_c = (n_t - 0.3) d_{max} \text{ or } (n_t - 0.4) d_{max} \quad \text{(hot)}",
            r"S_a = \left( 0.0015 \frac{D^2}{d} + 0.1 d \right) n \quad \text{(cold; moving: 1.5 times)}",
            r"S_a = 0.02 (D + d) n \quad \text{(hot; moving: 2 times)}",
            r"L_n = L_c + S_a, \quad L_0 = L_n + s_n, \quad s_c = L_0 - L_c",
            r"m = \frac{L_0 - d}{n} \text{ (ground) or } m = \frac{L_0 - 2.5 d}{n} \text{ (unground)}",
            r"\Delta D_e = \frac{0.1 (m^2 - 0.8 m d - 0.2 d^2)}{D}",
        ],
    },
    "mechanical/M-5104": {
        "group": "springs",
        "slug": "m-5104-compression-spring-buckling",
        "featured_case": "M-5104-X1",
        "guidance": (
            "Use this when a spring is more than about 2.5 times as long as its coil is wide. It gives the "
            "deflection at which the spring bends out sideways. If your deflection is larger, guide the "
            "spring on a pin or in a sleeve, or split it into two. The seats matter a lot, so choose them "
            "with care."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_0}{D}, \quad \lambda_{\nu} = \nu \lambda, \quad \gamma = \frac{G}{E}",
            r"s_K = \frac{0.5 L_0}{1 - \gamma} \left[ 1 - \sqrt{1 - \frac{1 - \gamma}{0.5 + \gamma} \left( \frac{\pi}{\lambda_{\nu}} \right)^2} \right]",
            r"\lambda_s = \pi \sqrt{\frac{1 - \gamma}{0.5 + \gamma}}, \quad L_s = \frac{\lambda_s D}{\nu}",
            r"\nu = 2 \text{ (fixed and free)}, \quad \nu = 1 \text{ (both pivoted, or fixed and sliding)}",
            r"\nu = 0.7 \text{ (fixed and pivoted)}, \quad \nu = 0.5 \text{ (both fixed)}",
        ],
    },
    "mechanical/M-5107": {
        "group": "springs",
        "slug": "m-5107-spring-natural-frequency",
        "featured_case": "M-5107-X1",
        "guidance": (
            "Use this for valve springs, vibrating screens and other springs that work fast. The coils "
            "themselves can swing between the seats. Keep the natural frequency far above the working "
            "frequency, also for cams with their many harmonics. A short spring with few coils and a small "
            "diameter has a high frequency."
        ),
        "formulas_latex": [
            r"f_e = \frac{d}{2 \pi n D^2} \sqrt{\frac{G}{2 \rho}}, \quad f_2 = 2 f_e \quad \text{(both ends held)}",
            r"f_e = \frac{d}{4 \pi n D^2} \sqrt{\frac{G}{2 \rho}}, \quad f_2 = 3 f_e \quad \text{(one end free)}",
            r"m_f = \frac{\rho \pi^2 d^2 D n}{4}, \quad r = \frac{f_e}{f_a}",
        ],
    },
    "mechanical/M-5108": {
        "group": "springs",
        "slug": "m-5108-spring-side-load",
        "featured_case": "M-5108-X1",
        "guidance": (
            "Use this when the upper seat moves sideways, as with vibration mounts and vehicle springs. The "
            "side rate falls as the spring is pressed and reaches zero when it buckles. Watch the seat "
            "utilization: above 100 % the end coils lift off on one side."
        ),
        "formulas_latex": [
            r"\xi = \frac{s}{L_0}, \quad \lambda = \frac{L_0}{D}, \quad B = \frac{1}{2} + \frac{G}{E}, \quad A = \frac{G}{E} + \frac{1 - \xi}{\xi}",
            r"\eta = \frac{R_Q}{R} = \xi \left[ \xi - 1 + \frac{1}{\lambda} \sqrt{\frac{A}{B}} \tan \left( \lambda \xi \sqrt{A B} \right) \right]^{-1}",
            r"s_Q = \frac{F_Q}{R_Q}, \quad L = L_0 - s",
            r"\tau_{max} = \frac{8}{\pi d^3} [F (D + s_Q) + F_Q (L - d)], \quad \tau_{kmax} = k \tau_{max}",
            r"U_s = \frac{F_Q L}{F (D - s_Q)} \le 1",
        ],
    },
    "mechanical/M-5109": {
        "group": "springs",
        "slug": "m-5109-spring-impact-stress",
        "featured_case": "M-5109-V1",
        "guidance": (
            "Use this when one end of a spring is struck or let go suddenly. A wave of shear stress then runs "
            "along the wire, and its height depends only on the speed and the material. A stronger spring "
            "does not help. Add the stress that the spring already has before the blow."
        ),
        "formulas_latex": [
            r"\tau_{st} = v \sqrt{2 \rho G}",
            r"\tau = \tau_1 + \tau_{st}",
            r"v_{max} = \frac{\tau_{zul} - \tau_1}{\sqrt{2 \rho G}}",
        ],
    },
    "mechanical/M-5112": {
        "group": "springs",
        "slug": "m-5112-rectangular-wire-spring",
        "featured_case": "M-5112-X1",
        "guidance": (
            "Use this for die springs and other springs of square or flat wire, which give more force in the "
            "same room. The rate and the solid length are complete. For the real stress at the inside of the "
            "coil read the coefficient ψ from the diagram of the standard and enter it; without it you only "
            "get the stress of a straight bar."
        ),
        "formulas_latex": [
            r"R = \frac{b^2 h^2 G}{\varepsilon D^3 n}, \quad \varepsilon = \frac{\pi b^2 h^2}{4 J}",
            r"\tau_0 = \frac{F D}{2 W_t}, \quad \psi_0 = \frac{b h \sqrt{b h}}{2 W_t}",
            r"\tau = \frac{\psi D F}{b h \sqrt{b h}}",
            r"L_c = (n + 2) h, \quad w = \frac{D}{b}",
        ],
    },
    "mechanical/M-5114": {
        "group": "springs",
        "slug": "m-5114-nested-springs",
        "featured_case": "M-5114-X1",
        "guidance": (
            "Use this to get more force into the same room with a second spring inside the first. If the "
            "inner spring is shorter, the set starts soft and gets stiffer. Check that both springs reach "
            "about the same stress and that the play between the coils is enough. Wind them in opposite "
            "directions."
        ),
        "formulas_latex": [
            r"R_a = \frac{G d_a^4}{8 D_a^3 n_a}, \quad R_i = \frac{G d_i^4}{8 D_i^3 n_i}, \quad R = R_a + R_i",
            r"F = R_a s \text{ for } s \le g, \quad F = R_a s + R_i (s - g) \text{ for } s > g",
            r"\tau_a = \frac{8 D_a F_a}{\pi d_a^3}, \quad \tau_i = \frac{8 D_i F_i}{\pi d_i^3}",
            r"\tau_{ka} = k_a \tau_a, \quad \tau_{ki} = k_i \tau_i",
            r"c = \frac{D_a - d_a - D_i - d_i}{2}",
        ],
    },
    "mechanical/M-5116": {
        "group": "springs",
        "slug": "m-5116-spring-wire-length",
        "featured_case": "M-5116-X1",
        "guidance": (
            "Use this to order wire or to estimate weight and cost. It works for compression, extension and "
            "torsion springs: enter closed end coils separately, and add hooks or arms as extra length. Give "
            "a quantity to get the wire for the whole lot."
        ),
        "formulas_latex": [
            r"l_1 = \sqrt{(\pi D)^2 + p^2}, \quad \tan \alpha = \frac{p}{\pi D}",
            r"l = n l_1 + n_e \sqrt{(\pi D)^2 + d^2} + l_x",
            r"m = \frac{\rho \pi d^2}{4} l",
            r"l_N = N l, \quad m_N = N m",
        ],
    },
    "mechanical/M-5201": {
        "group": "springs",
        "slug": "m-5201-extension-spring-rate",
        "featured_case": "M-5201-X1",
        "guidance": (
            "Start here with a given extension spring. Many of them are wound with initial tension, so that "
            "nothing moves until the force is larger than F_0. Forget it and the calculated stretch is too "
            "large. Then check the hooks with mechanical/M-5202, because they usually break first."
        ),
        "formulas_latex": [
            r"R = \frac{G d^4}{8 D^3 n}, \quad F = F_0 + R s",
            r"\tau = \frac{8 D F}{\pi d^3}, \quad \tau_0 = \frac{8 D F_0}{\pi d^3}",
            r"w = \frac{D}{d}, \quad k = \frac{4 w + 2}{4 w - 3}, \quad \tau_k = k \tau",
            r"L_K = (n + 1) d, \quad W = \frac{(F + F_0) s}{2}",
        ],
    },
    "mechanical/M-5202": {
        "group": "springs",
        "slug": "m-5202-extension-spring-hook",
        "featured_case": "M-5202-X1",
        "guidance": (
            "Use this for the weak point of an extension spring. The loop is bent at its back and twisted "
            "where it leaves the coils. A smaller loop lowers the first stress and a larger bend the second "
            "one. For a loop that sits beside the axis enter the real distance between force and wire."
        ),
        "formulas_latex": [
            r"\sigma_A = \sigma_b + \sigma_t, \quad \sigma_b = q \frac{32 F r_h}{\pi d^3}, \quad \sigma_t = \frac{4 F}{\pi d^2}",
            r"q = \frac{(r_n - r_i) d}{8 (r_h - r_n) r_i}, \quad r_i = r_h - \frac{d}{2}, \quad r_n = \frac{r_h + \sqrt{r_h^2 - d^2/4}}{2}",
            r"\tau_B = k_B \frac{8 D F}{\pi d^3}",
            r"w_B = \frac{2 r_t}{d}, \quad k_B = \frac{4 w_B - 1}{4 w_B - 4} + \frac{0.615}{w_B}",
        ],
    },
    "mechanical/M-5203": {
        "group": "springs",
        "slug": "m-5203-extension-spring-length",
        "featured_case": "M-5203-X1",
        "guidance": (
            "Use this to lay out an extension spring for a given length and one working point. The hooks take "
            "part of the length and the coils fill the rest. The initial tension follows from the force you "
            "want. If the calculation refuses because the spring is too stiff, use more coils or a larger "
            "coil."
        ),
        "formulas_latex": [
            r"L_K = L_0 - 2 L_H = (n + 1) d",
            r"R = \frac{G d^4}{8 D^3 n}",
            r"F_0 = F_1 - R s_1, \quad s_2 = \frac{F_2 - F_0}{R}",
            r"\tau_0 = \frac{8 D F_0}{\pi d^3}, \quad \tau_1 = \frac{8 D F_1}{\pi d^3}, \quad \tau_2 = \frac{8 D F_2}{\pi d^3}",
            r"L_1 = L_0 + s_1, \quad L_2 = L_0 + s_2",
        ],
    },
    "mechanical/M-5301": {
        "group": "springs",
        "slug": "m-5301-torsion-spring-rate",
        "featured_case": "M-5301-X1",
        "guidance": (
            "Start here with a torsion spring. The wire is bent, not twisted, so compare with an allowable "
            "bending stress. Add the arms if they are long and free, since they bend too. Load the spring "
            "only in the winding direction. The coils get narrower; check the pin with mechanical/M-5302."
        ),
        "formulas_latex": [
            r"M = R_{\varphi} \varphi, \quad R_{\varphi} = \frac{E \pi d^4}{64 \left( \pi D n + \frac{l_1 + l_2}{3} \right)}",
            r"\sigma = \frac{32 M}{\pi d^3}, \quad \sigma_q = q \sigma",
            r"q = \frac{(r_n - r_i) d}{8 (r - r_n) r_i}, \quad r = \frac{D}{2}, \quad r_i = r - \frac{d}{2}, \quad r_n = \frac{r + \sqrt{r^2 - d^2/4}}{2}",
            r"W = \frac{M \varphi}{2}, \quad w = \frac{D}{d}",
        ],
    },
    "mechanical/M-5302": {
        "group": "springs",
        "slug": "m-5302-torsion-spring-mandrel",
        "featured_case": "M-5302-V1",
        "guidance": (
            "Use this to choose the pin inside a torsion spring. When the spring is wound up, the coils get "
            "narrower and the body longer. If the coils grip the pin, the stress jumps and the spring breaks "
            "early. It also gives the angle at which that happens."
        ),
        "formulas_latex": [
            r"n_{\varphi} = n \pm \frac{\varphi}{360^\circ}, \quad D_{\varphi} = \frac{D n}{n_{\varphi}}, \quad \Delta D = D_{\varphi} - D",
            r"D_{i\varphi} = D_{\varphi} - d, \quad D_{e\varphi} = D_{\varphi} + d",
            r"L_{K0} = (n + 1) d + n a, \quad L_K = (n_{\varphi} + 1) d + n a",
            r"S_d = D_{i\varphi} - D_d, \quad \varphi_d = 360^\circ n \left( \frac{D}{D_d + d} - 1 \right)",
        ],
    },
    "mechanical/M-5306": {
        "group": "springs",
        "slug": "m-5306-torsion-bar-spring",
        "featured_case": "M-5306-X1",
        "guidance": (
            "Use this for torsion bars and anti-roll bars. A round bar stores the most work for its mass; a "
            "hollow one is lighter still but costs more, and flat bars can be stacked. Give the lever to get "
            "the force and the rate at its end. Add the bending of the bar if there is no bearing beside the "
            "lever."
        ),
        "formulas_latex": [
            r"J = \frac{\pi (d^4 - d_i^4)}{32}, \quad W_t = \frac{2 J}{d} \quad \text{(round, hollow)}",
            r"J,\ W_t \text{ from the Saint-Venant series} \quad \text{(rectangular)}",
            r"R_{\varphi} = \frac{G J}{l}, \quad \varphi = \frac{M}{R_{\varphi}}, \quad \tau = \frac{M}{W_t}",
            r"F = \frac{M}{a}, \quad R_a = \frac{R_{\varphi}}{a^2}",
            r"W = \frac{M \varphi}{2}, \quad m = \rho A l, \quad e = \frac{W}{m}",
        ],
    },
    "mechanical/M-6001": {
        "group": "belt-drives",
        "slug": "m-6001-belt-length-geometry",
        "featured_case": "M-6001-V1",
        "guidance": (
            "Start a belt drive here. Give the two pitch diameters and either the centre distance you have "
            "room for or the length of a belt on offer. If you begin with the centre distance, pick the next "
            "standard length and run it again with that length. The arc of contact on the small pulley goes "
            "into mechanical/M-6003 and mechanical/M-6005."
        ),
        "formulas_latex": [
            r"\sin \gamma = \frac{D - d}{2 C}, \quad \beta_1 = 180^\circ - 2 \gamma \quad \text{(open)}",
            r"L = 2 C \cos \gamma + \frac{\pi}{2} (D + d) + \gamma (D - d) \quad \text{(open)}",
            r"\sin \gamma = \frac{D + d}{2 C}, \quad \beta_1 = \beta_2 = 180^\circ + 2 \gamma \quad \text{(crossed)}",
            r"L = 2 C \cos \gamma + \left( \frac{\pi}{2} + \gamma \right) (D + d) \quad \text{(crossed)}",
            r"l_f = C \cos \gamma",
        ],
    },
    "mechanical/M-6002": {
        "group": "belt-drives",
        "slug": "m-6002-multi-pulley-belt",
        "featured_case": "M-6002-V2",
        "guidance": (
            "Use this for a belt that drives several machines or runs over idlers and tensioners. List the "
            "pulleys in the order the belt meets them, with their positions and diameters. Set the column "
            "outside to 1 for a pulley that presses on the back of the belt. The result names the pulley with "
            "the smallest arc of contact, which usually slips first."
        ),
        "formulas_latex": [
            r"l_i = \sqrt{a_i^2 - (r_{i+1} - r_i)^2}, \quad r < 0 \text{ outside}",
            r"\theta_i = \theta_{a,i} - \arcsin \frac{r_{i+1} - r_i}{a_i}",
            r"\beta_i = |\theta_i - \theta_{i-1}|",
            r"L = \sum l_i + \sum \beta_i |r_i|",
        ],
    },
    "mechanical/M-6003": {
        "group": "belt-drives",
        "slug": "m-6003-belt-tensions",
        "featured_case": "M-6003-V1",
        "guidance": (
            "Use this to find the smallest tensions that carry the load without slipping. Take the arc of "
            "contact of the small pulley from mechanical/M-6001. For a V-belt give the groove angle; the "
            "wedge effect then raises the friction. Add the allowable tension to see how much power the belt "
            "can carry at this speed. A drive is tensioned higher in practice, see mechanical/M-6005."
        ),
        "formulas_latex": [
            r"F_u = \frac{P}{v}, \quad T_c = q v^2",
            r"\mu' = \frac{\mu}{\sin(\varphi / 2)}, \quad m = e^{\mu' \beta}",
            r"T_2 = T_c + \frac{F_u}{m - 1}",
            r"T_1 = T_2 + F_u",
            r"P_{max} = (T_{zul} - T_c) \left( 1 - \frac{1}{m} \right) v",
        ],
    },
    "mechanical/M-6004": {
        "group": "belt-drives",
        "slug": "m-6004-best-belt-speed",
        "featured_case": "M-6004-V1",
        "guidance": (
            "Use this when you can still choose the pulley size. A faster belt carries more power at the same "
            "pull, until the centrifugal force uses up the tension. The best speed depends only on the "
            "allowable tension and the mass of the belt. Add the speed you plan to see the power that is left "
            "there."
        ),
        "formulas_latex": [
            r"P_v = (T_{zul} - q v^2) \left( 1 - \frac{1}{m} \right) v, \quad m = e^{\mu' \beta}",
            r"\frac{dP}{dv} = 0: \quad v_{opt} = \sqrt{\frac{T_{zul}}{3 q}}",
            r"P_{opt} = \frac{2}{3}\, T_{zul} \left( 1 - \frac{1}{m} \right) v_{opt}",
            r"v_0 = \sqrt{\frac{T_{zul}}{q}}",
            r"T_c = q v^2",
        ],
    },
    "mechanical/M-6005": {
        "group": "belt-drives",
        "slug": "m-6005-initial-belt-tension",
        "featured_case": "M-6005-V2",
        "guidance": (
            "Use this for a drive with fixed centres that is tensioned once. Without an initial tension the "
            "calculation returns the one that is needed; with one it returns the safety against slipping. The "
            "shaft load goes into the shaft and bearing checks, for example mechanical/M-2006. Set the "
            "tension on the machine with the span frequency from mechanical/M-6007."
        ),
        "formulas_latex": [
            r"F_u = \frac{P}{v}, \quad T_c = q v^2, \quad m = e^{\mu' \beta}",
            r"F_{0,min} = T_c + \frac{F_u}{2} \cdot \frac{m + 1}{m - 1}",
            r"S = \frac{2 (F_0 - T_c)}{F_u} \cdot \frac{m - 1}{m + 1}",
            r"T_1 = F_0 + \frac{F_u}{2}",
            r"F_{s0} = 2 F_0 \sin \frac{\beta}{2}",
            r"F_s = \sqrt{T_1'^2 + T_2'^2 - 2 T_1' T_2' \cos \beta}, \quad T' = T - T_c",
        ],
    },
    "mechanical/M-6006": {
        "group": "belt-drives",
        "slug": "m-6006-belt-creep-ratio",
        "featured_case": "M-6006-V1",
        "guidance": (
            "Use this when the speed of the driven pulley matters. A friction belt stretches more on the "
            "tight side, so the driven pulley always lags a little under load. Take the two tensions from "
            "mechanical/M-6003 or mechanical/M-6005. If the ratio has to be exact, use a synchronous belt or "
            "a chain."
        ),
        "formulas_latex": [
            r"v_1 = \frac{\pi (d_1 + t)\, n_1}{60}",
            r"s = \frac{T_1 - T_2}{EA + T_1}",
            r"v_2 = v_1 (1 - s)",
            r"n_2 = \frac{60\, v_2}{\pi (d_2 + t)}",
            r"i = \frac{n_1}{n_2}, \quad i_0 = \frac{d_2 + t}{d_1 + t}",
            r"P_s = (T_1 - T_2)(v_1 - v_2)",
        ],
    },
    "mechanical/M-6007": {
        "group": "belt-drives",
        "slug": "m-6007-belt-span-frequency",
        "featured_case": "M-6007-V1",
        "guidance": (
            "Use this with a belt tension meter or a phone that shows the pitch of a sound. Tap the free span "
            "of the belt at rest and read the frequency. To set a tension, give the tension instead and "
            "tighten the belt until its span sounds at the frequency returned. Short spans of thick belts "
            "need the bending stiffness as well."
        ),
        "formulas_latex": [
            r"F = \frac{4 q l^2 f^2}{n^2} - \frac{n^2 \pi^2 EI}{l^2}",
            r"f = \frac{n}{2 l} \sqrt{\frac{F + n^2 \pi^2 EI / l^2}{q}}",
            r"F_s = \frac{4 q l^2 f^2}{n^2}",
            r"c = \sqrt{\frac{F}{q}}",
        ],
    },
    "mechanical/M-6103": {
        "group": "belt-drives",
        "slug": "m-6103-v-belt-count",
        "featured_case": "M-6103-V1",
        "guidance": (
            "Use this to find how many V-belts a drive needs. Run it once with factors of 1 to get the arc of "
            "contact, the belt speed and the speed ratio, read the rating and the factors from the standard "
            "or the belt catalogue, and run it again. The page does not hold the rating tables. Round belt "
            "lengths to one that is on offer before you start."
        ),
        "formulas_latex": [
            r"P_a = P\, F_a",
            r"P_1 = (P_r + P_d)\, F_c\, F_d",
            r"N_0 = \frac{P_a}{P_1}, \quad N = \lceil N_0 \rceil",
            r"\beta = 2 \arccos \frac{D - d}{2 C}",
            r"v = \frac{\pi d n}{60}, \quad S = \frac{D}{d}",
        ],
    },
    "mechanical/M-6202": {
        "group": "belt-drives",
        "slug": "m-6202-synchronous-belt-length",
        "featured_case": "M-6202-X1",
        "guidance": (
            "Use this for timing belts of any profile, since only the pitch counts. Give the centre distance "
            "you want to get the next belt, or the teeth of a belt on offer to get the exact centre distance. "
            "Few teeth in mesh on the small pulley lower the load the belt can carry, so watch that result."
        ),
        "formulas_latex": [
            r"d_1 = \frac{p z_1}{\pi}, \quad d_2 = \frac{p z_2}{\pi}",
            r"\sin \gamma = \frac{|d_2 - d_1|}{2 C}",
            r"L = 2 C \cos \gamma + \frac{\pi}{2} (d_1 + d_2) + \gamma |d_2 - d_1|",
            r"z_b = \frac{L}{p} \quad \text{(whole number)}",
            r"\beta = 180^\circ - 2 \gamma, \quad z_e = \left\lfloor \frac{z_{min}\, \beta}{360^\circ} \right\rfloor",
        ],
    },
    "mechanical/M-6302": {
        "group": "chain-drives",
        "slug": "m-6302-sprocket-dimensions",
        "featured_case": "M-6302-V2",
        "guidance": (
            "Use this to draw or check a chain wheel. Take the pitch and the largest roller diameter from the "
            "data of the chain. The pitch diameter also gives the lever arm of the chain pull. For an odd "
            "number of teeth the pins cannot sit opposite each other, which the measurement over pins takes "
            "into account."
        ),
        "formulas_latex": [
            r"d = \frac{p}{\sin(180^\circ / z)}, \quad d_f = d - d_r",
            r"d_{a,max} = d + 1.25 p - d_r",
            r"d_{a,min} = d + p \left( 1 - \frac{1.6}{z} \right) - d_r",
            r"M_R = d + d_R \quad (z \text{ even})",
            r"M_R = d \cos \frac{90^\circ}{z} + d_R \quad (z \text{ odd})",
            r"r_{i,min} = 0.505\, d_r, \quad r_{i,max} = 0.505\, d_r + 0.069 \sqrt[3]{d_r}",
            r"r_{e,max} = 0.12\, d_r (z + 2), \quad r_{e,min} = 0.008\, d_r (z^2 + 180)",
            r"\alpha_{max} = 140^\circ - \frac{90^\circ}{z}, \quad \alpha_{min} = 120^\circ - \frac{90^\circ}{z}",
        ],
    },
    "mechanical/M-6303": {
        "group": "chain-drives",
        "slug": "m-6303-chain-length-links",
        "featured_case": "M-6303-X1",
        "guidance": (
            "Use this to order a chain. Give the centre distance you want; the calculation rounds the links "
            "up to an even number, because an odd number needs a weak cranked link, and returns the centre "
            "distance that belongs to it. Move the wheels a little closer than that so that the slack side "
            "can sag."
        ),
        "formulas_latex": [
            r"d_1 = \frac{p z_1}{\pi}, \quad d_2 = \frac{p z_2}{\pi}",
            r"\sin \gamma = \frac{|d_2 - d_1|}{2 C}, \quad \beta = 180^\circ - 2 \gamma",
            r"X_0 = \frac{1}{p} \left[ 2 C \cos \gamma + \frac{\pi}{2} (d_1 + d_2) + \gamma |d_2 - d_1| \right]",
            r"X = 2 \left\lceil \frac{X_0}{2} \right\rceil",
            r"L = X p",
        ],
    },
    "mechanical/M-6306": {
        "group": "chain-drives",
        "slug": "m-6306-chain-polygon-effect",
        "featured_case": "M-6306-X1",
        "guidance": (
            "Use this when a chain drive runs roughly or loudly, or when you choose the number of teeth. The "
            "chain lies on the wheel as a polygon, so its speed changes with every tooth. The variation falls "
            "with the square of the number of teeth. Give the mass that moves with the chain, such as a "
            "conveyor load, to get the extra force."
        ),
        "formulas_latex": [
            r"v_m = \frac{z p n}{60}",
            r"v_{max} = \frac{\pi d n}{60}, \quad d = \frac{p}{\sin(180^\circ / z)}",
            r"v_{min} = v_{max} \cos \frac{180^\circ}{z}",
            r"\delta = \frac{v_{max} - v_{min}}{v_m}",
            r"h = \frac{d}{2} \left( 1 - \cos \frac{180^\circ}{z} \right)",
            r"a_{max} = \frac{\omega^2 p}{2}, \quad F_d = m\, a_{max}",
            r"f_z = \frac{z n}{60}",
        ],
    },
    "mechanical/M-6307": {
        "group": "chain-drives",
        "slug": "m-6307-chain-drive-forces",
        "featured_case": "M-6307-V1",
        "guidance": (
            "Use this for the load a chain puts on its shafts and for the static check of a slow chain. Take "
            "the mass per length and the breaking load from the chain data. The safety to ask for comes from "
            "your rule or the chain maker. Fast chains fail by fatigue and wear long before they break, so "
            "for them use the power chart of the maker as well."
        ),
        "formulas_latex": [
            r"v = \frac{z p n}{60}, \quad F_u = \frac{P}{v}",
            r"F_c = q v^2",
            r"F_m = \max \left( \frac{q g l^2 \cos \alpha}{8 f}, \frac{q g l \sin \alpha}{2} \right)",
            r"F_f = \sqrt{\left( F_m + \frac{q g l \sin \alpha}{2} \right)^2 + \left( \frac{q g l \cos \alpha}{2} \right)^2}",
            r"F_1 = K_A F_u + F_c + F_f, \quad F_2 = F_c + F_f",
            r"F_s = K_A F_u + 2 F_f",
            r"S = \frac{F_B}{F_1}, \quad p_r = \frac{F_1}{A}",
        ],
    },
    "mechanical/M-6311": {
        "group": "chain-drives",
        "slug": "m-6311-chain-sag-catenary",
        "featured_case": "M-6311-X1",
        "guidance": (
            "Use this to see how far a chain, belt, rope or cable sags, or how much longer than the span it "
            "has to be. Give one of the three: sag, horizontal tension or length of the strand. A small extra "
            "length already gives a visible sag, which helps to judge the wear of a chain from the sag of its "
            "slack side."
        ),
        "formulas_latex": [
            r"c = \frac{H}{q g}, \quad u = \frac{l}{2 c}",
            r"f = c (\cosh u - 1)",
            r"s = 2 c \sinh u",
            r"T = H + q g f",
            r"\tan \theta = \sinh u",
        ],
    },
    "mechanical/M-7101": {
        "group": "clutches-brakes",
        "slug": "m-7101-disc-clutch-torque",
        "featured_case": "M-7101-V1",
        "guidance": (
            "Start here with a dry clutch or a brake with one disc. Give the size of the lining and either "
            "the force or the torque. Use the worn-in state for sizing, since the torque falls a little after "
            "the first hours. Then check the heat of an engagement with mechanical/M-7104. For many discs use "
            "mechanical/M-7102."
        ),
        "formulas_latex": [
            r"T_f = z \mu F r_m, \quad T_f = K T",
            r"\text{worn in: } r_m = \frac{D_o + D_i}{4}, \quad p_{max} = \frac{2 F}{\pi D_i (D_o - D_i)}",
            r"\text{new: } r_m = \frac{D_o^3 - D_i^3}{3 (D_o^2 - D_i^2)}, \quad p_{max} = \frac{4 F}{\pi (D_o^2 - D_i^2)}",
            r"A = \frac{\pi (D_o^2 - D_i^2)}{4}, \quad p_m = \frac{F}{A}, \quad T_{zul} = T_f \frac{p_{zul}}{p_{max}}",
        ],
    },
    "mechanical/M-7102": {
        "group": "clutches-brakes",
        "slug": "m-7102-multi-disc-clutch",
        "featured_case": "M-7102-X1",
        "guidance": (
            "Use this for a wet or dry clutch with a pack of discs. The discs slide in splines while they are "
            "pressed together, and friction there takes away part of the force from one disc to the next. The "
            "result shows how much of the ideal torque is left. If the last faces carry little, larger discs "
            "help more than more discs."
        ),
        "formulas_latex": [
            r"T_f = \mu r_m \sum F_j, \quad F_1 = F, \quad T_0 = z \mu r_m F",
            r"F_{j+1} = F_j \frac{1 - q}{1 + q}, \quad q = \frac{2 \mu_s \mu r_m}{D_s}, \quad D_s = D_{so} \text{ or } D_{si} \text{ in turn}",
            r"e_z = \frac{T_f}{T_0}, \quad T_f = K T",
            r"r_m = \frac{D_o + D_i}{4} \text{ (worn in)}, \quad r_m = \frac{D_o^3 - D_i^3}{3 (D_o^2 - D_i^2)} \text{ (new)}",
        ],
    },
    "mechanical/M-7103": {
        "group": "clutches-brakes",
        "slug": "m-7103-cone-clutch",
        "featured_case": "M-7103-X1",
        "guidance": (
            "Use this for cone clutches, cone brakes and the rings of a gearbox synchronizer. A flat cone "
            "angle gives much torque for little force, but below the friction angle the cone sticks and has "
            "to be pulled out. Check sticking with the highest friction coefficient and torque with the "
            "lowest."
        ),
        "formulas_latex": [
            r"T_f = \frac{\mu F r_m}{\sin \alpha}, \quad T_f = K T, \quad N = \frac{F}{\sin \alpha}",
            r"F_e = N (\sin \alpha + \mu \cos \alpha), \quad F_r = N (\mu \cos \alpha - \sin \alpha) \ge 0, \quad \tan \rho = \mu",
            r"\text{worn in: } r_m = \frac{D_o + D_i}{4}, \quad p_{max} = \frac{2 F}{\pi D_i (D_o - D_i)}",
            r"\text{new: } r_m = \frac{D_o^3 - D_i^3}{3 (D_o^2 - D_i^2)}, \quad p_{max} = \frac{4 F}{\pi (D_o^2 - D_i^2)}",
            r"b = \frac{D_o - D_i}{2 \sin \alpha}",
        ],
    },
    "mechanical/M-7104": {
        "group": "clutches-brakes",
        "slug": "m-7104-clutch-engagement-heat",
        "featured_case": "M-7104-X1",
        "guidance": (
            "Use this after the torque of the clutch is known. It gives the time until both sides turn "
            "together and the heat that is produced meanwhile. Enter the inertia of the driving side if the "
            "motor slows down. A stronger clutch shortens the slip and saves heat, but it jerks more. Compare "
            "the work per area with the values of the lining maker."
        ),
        "formulas_latex": [
            r"\Delta \omega = \frac{\pi (n_1 - n_2)}{30}",
            r"t_s = \frac{\Delta \omega}{\frac{T_c - T_2}{J_2} + \frac{T_c - T_1}{J_1}}",
            r"W = \frac{T_c \Delta \omega t_s}{2}, \quad P_{max} = T_c \Delta \omega, \quad W_0 = \frac{\Delta \omega^2}{2} \cdot \frac{J_1 J_2}{J_1 + J_2}",
            r"n_s = n_1 + \frac{30}{\pi} \cdot \frac{T_1 - T_c}{J_1} t_s, \quad N_s = \frac{\Delta \omega t_s}{4 \pi}",
            r"P_m = W z_h, \quad w_A = \frac{W}{A}, \quad p_A = \frac{P_{max}}{A}, \quad \Delta T = \frac{W}{m c}",
        ],
    },
    "mechanical/M-7108": {
        "group": "clutches-brakes",
        "slug": "m-7108-centrifugal-clutch",
        "featured_case": "M-7108-V1",
        "guidance": (
            "Use this for clutches that close by themselves when the motor speeds up, as in chain saws and "
            "karts. The springs set the speed at which the shoes touch the drum. Above it the torque grows "
            "with the square of the speed. Give a wanted torque to see how fast the clutch has to turn."
        ),
        "formulas_latex": [
            r"F_c = m r_g \omega^2, \quad F_s = m r_g \omega_0^2, \quad \omega = \frac{\pi n}{30}",
            r"F_n = F_c - F_s, \quad T_f = \frac{N \mu F_n D}{2}, \quad P = T_f \omega",
            r"n_T = \frac{30}{\pi} \sqrt{\frac{\frac{2 T}{N \mu D} + F_s}{m r_g}}",
            r"p_m = \frac{F_n}{A}",
        ],
    },
    "mechanical/M-7109": {
        "group": "clutches-brakes",
        "slug": "m-7109-jaw-clutch-strength",
        "featured_case": "M-7109-V1",
        "guidance": (
            "Use this for clutches that lock by shape and are shifted at rest or at nearly equal speed. Check "
            "the pressure on the flanks for wear and the stress at the root for strength. Sloping flanks are "
            "easier to engage but push the halves apart. Count only part of the jaws unless they are machined "
            "very exactly."
        ),
        "formulas_latex": [
            r"d_m = \frac{D_o + D_i}{2}, \quad b = \frac{D_o - D_i}{2}",
            r"F_t = \frac{2 K T}{d_m}, \quad F_1 = \frac{F_t}{\zeta z}",
            r"p = \frac{F_1}{b h}, \quad \sigma_b = \frac{3 F_1 h}{b s^2}, \quad \tau = \frac{F_1}{b s}, \quad \sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}",
            r"F_h = F_t \tan(\alpha - \rho) - \frac{2 \mu_s K T}{d} \ge 0, \quad \tan \rho = \mu",
            r"F_d = F_t \tan(\rho - \alpha) + \frac{2 \mu_s K T}{d} \ge 0",
        ],
    },
    "mechanical/M-7110": {
        "group": "clutches-brakes",
        "slug": "m-7110-roller-freewheel-clutch",
        "featured_case": "M-7110-X1",
        "guidance": (
            "Use this for one-way clutches, backstops and starter drives with cylindrical rollers. The wedge "
            "angle has to stay below the largest one, or the rollers slip. A smaller angle grips more safely "
            "but raises the force on the rollers. Small changes of the flat distance change the angle a lot, "
            "so check the tolerances too."
        ),
        "formulas_latex": [
            r"\cos \alpha = \frac{2 c + d}{D - d}",
            r"\alpha \le \alpha_{max} = 2 \arctan \mu, \quad \mu_{req} = \tan \frac{\alpha}{2}",
            r"N = \frac{2 K T}{\zeta z D \tan(\alpha / 2)}",
            r"p_c = \sqrt{\frac{N E}{\pi l d (1 - \nu^2)}}, \quad p_r = p_c \sqrt{1 - \frac{d}{D}}",
            r"p_i = \frac{\zeta z N}{\pi D l}, \quad T_{zul} = T \left( \frac{p_{zul}}{p_c} \right)^2",
        ],
    },
    "mechanical/M-7201": {
        "group": "clutches-brakes",
        "slug": "m-7201-short-shoe-brake",
        "featured_case": "M-7201-V1",
        "guidance": (
            "Use this for a drum with one or more short blocks. The position of the pivot decides whether "
            "friction presses the block on or lifts it off. Both directions of rotation are shown, since most "
            "machines turn both ways. Stay well away from the friction coefficient at which the brake grabs. "
            "For blocks over more than 45° use mechanical/M-7202."
        ),
        "formulas_latex": [
            r"N = \frac{F a}{b - \mu c} \text{ (friction helps)}, \quad N = \frac{F a}{b + \mu c} \text{ (it hinders)}",
            r"F_f = \mu N, \quad T = \frac{F_f D}{2}",
            r"k_s = \frac{N b}{F a}, \quad \mu_g = \frac{b}{c}",
            r"p = \frac{N}{l w}, \quad \sin \frac{\theta}{2} = \frac{l}{D}",
        ],
    },
    "mechanical/M-7202": {
        "group": "clutches-brakes",
        "slug": "m-7202-long-shoe-brake",
        "featured_case": "M-7202-X1",
        "guidance": (
            "Use this for drum brakes with hinged shoes, as on cars, hoists and washing machines. Measure the "
            "angles from the line between drum centre and pivot. With one leading and one trailing shoe "
            "choose opposite for the second shoe. The leading shoe brakes much more and wears faster. Check a "
            "high friction coefficient against grabbing."
        ),
        "formulas_latex": [
            r"p = p_{max} \frac{\sin \theta}{\sin \theta_a}, \quad \theta_a = 90^\circ \text{ or the end of the lining nearest to it}, \quad r = \frac{D}{2}",
            r"A = \frac{\theta_2 - \theta_1}{2} - \frac{\sin 2 \theta_2 - \sin 2 \theta_1}{4}",
            r"B = r (\cos \theta_1 - \cos \theta_2) - \frac{a}{2} (\sin^2 \theta_2 - \sin^2 \theta_1)",
            r"F c = \frac{p_1 w r (a A \mp \mu B)}{\sin \theta_a} \quad \text{(minus: friction presses the shoe on)}",
            r"T_1 = \frac{\mu p_1 w r^2 (\cos \theta_1 - \cos \theta_2)}{\sin \theta_a}, \quad T = T_1 + T_2",
            r"k_s = \frac{a A}{a A \mp \mu B}, \quad \mu_g = \frac{a A}{|B|}",
        ],
    },
    "mechanical/M-7203": {
        "group": "clutches-brakes",
        "slug": "m-7203-band-brake",
        "featured_case": "M-7203-X2",
        "guidance": (
            "Use this for winches, hoists and backstops with a steel band around a drum. In the simple brake "
            "one end of the band is fixed at the pivot. In the differential brake the tight end helps to pull "
            "the lever, which saves force but can make the brake grab. The torque in the other direction is "
            "much smaller."
        ),
        "formulas_latex": [
            r"m = \frac{F_1}{F_2} = e^{\mu \beta}, \quad T = \frac{(F_1 - F_2) D}{2}",
            r"F l = F_2 a_2 - F_1 a_1 = F_2 (a_2 - m a_1)",
            r"T_r = \frac{F l (m - 1) D}{2 (m a_2 - a_1)}",
            r"p_{max} = \frac{2 F_1}{D w}, \quad \sigma = \frac{F_1}{w t}",
            r"F_A = \sqrt{F_1^2 + F_2^2 - 2 F_1 F_2 \cos \beta}, \quad \mu_g = \frac{\ln(a_2 / a_1)}{\beta}",
        ],
    },
    "mechanical/M-7204": {
        "group": "clutches-brakes",
        "slug": "m-7204-caliper-disc-brake",
        "featured_case": "M-7204-V1",
        "guidance": (
            "Use this for disc brakes with one or more calipers. Give the hydraulic pressure and the piston, "
            "the force on a pad, or the torque you need. The piston should press at the given radius so that "
            "the pad wears evenly. A disc brake does not strengthen itself, so the torque follows the "
            "pressure exactly."
        ),
        "formulas_latex": [
            r"T = z \mu F r_m, \quad F = p_h k \frac{\pi d_p^2}{4}, \quad F_f = \mu F, \quad F_w = \frac{2 T}{D_w}",
            r"\text{worn in: } r_m = \frac{D_o + D_i}{4}, \quad p_{max} = \frac{4 F}{\theta D_i (D_o - D_i)}",
            r"\text{new: } r_m = \frac{D_o^3 - D_i^3}{3 (D_o^2 - D_i^2)}, \quad p_{max} = \frac{F}{A}",
            r"A = \frac{\theta (D_o^2 - D_i^2)}{8}, \quad p_m = \frac{F}{A}",
            r"r_F = r_m \frac{\sin(\theta / 2)}{\theta / 2}",
        ],
    },
    "mechanical/M-7206": {
        "group": "clutches-brakes",
        "slug": "m-7206-brake-stopping-distance",
        "featured_case": "M-7206-X1",
        "guidance": (
            "Start here when you choose a brake. Give the speed, the inertia at the brake shaft and the load, "
            "then either the brake torque or the wanted time or turns. A load being lowered drives the brake "
            "and speeds up during the delay, so the delay matters. Take the friction work to "
            "mechanical/M-7207 for the temperature."
        ),
        "formulas_latex": [
            r"J_t = J + m \left( \frac{u}{2 \pi} \right)^2, \quad \omega = \frac{\pi n}{30}",
            r"\omega_1 = \omega + \frac{T_L t_d}{J_t}, \quad n_1 = \frac{30 \omega_1}{\pi}",
            r"t_b = \frac{J_t \omega_1}{T_b - T_L}, \quad t = t_d + t_b",
            r"2 \pi N = \frac{(\omega + \omega_1) t_d}{2} + \frac{\omega_1 t_b}{2}, \quad s = N u",
            r"W = \frac{T_b \omega_1 t_b}{2}, \quad P_{max} = T_b \omega_1, \quad E_k = \frac{J_t \omega^2}{2}",
            r"a = \frac{\omega_1 u}{2 \pi t_b}, \quad S = \frac{T_b}{T_L}, \quad T_n = K T_b",
        ],
    },
    "mechanical/M-7207": {
        "group": "clutches-brakes",
        "slug": "m-7207-brake-temperature-rise",
        "featured_case": "M-7207-X1",
        "guidance": (
            "Use this to see how hot a disc, drum or clutch plate gets. One stop needs only the work and the "
            "mass. For repeated stops add the time between them and the cooling. The temperature climbs in "
            "steps and levels off after some time constants. For the heat flow in steady work use "
            "mechanical/M-7208."
        ),
        "formulas_latex": [
            r"\Delta T = \frac{\zeta W}{m c}, \quad T_1 = T_0 + \Delta T",
            r"\tau = \frac{m c}{h A}, \quad q = e^{-t_c / \tau}",
            r"T_k = T_a + (T_0 - T_a) q^{k-1} + \Delta T \frac{1 - q^k}{1 - q}",
            r"T_{max} = T_a + \frac{\Delta T}{1 - q}, \quad T_{min} = T_a + \frac{q \Delta T}{1 - q}",
            r"P_m = \frac{\zeta W}{t_c}",
        ],
    },
    "mechanical/M-7208": {
        "group": "clutches-brakes",
        "slug": "m-7208-brake-cooling",
        "featured_case": "M-7208-X1",
        "guidance": (
            "Use this for brakes and clutches that work often or slip all the time. Give the heat to get the "
            "temperature, or the temperature to get the heat the brake can give off. With the work of one "
            "stop it also returns the number of stops per hour. Below about 100 °C radiation adds little."
        ),
        "formulas_latex": [
            r"P = P_c + P_r, \quad h = x h_r + (1 - x) h_0",
            r"P_c = h A (T_s - T_a)",
            r"P_r = \varepsilon \sigma A [(T_s + 273.15)^4 - (T_a + 273.15)^4], \quad \sigma = 5.670374419 \cdot 10^{-8} \, \mathrm{\frac{W}{m^2 K^4}}",
            r"h_t = \frac{P}{A (T_s - T_a)}, \quad q = \frac{P}{A}, \quad z_h = \frac{P}{W}",
        ],
    },
}
