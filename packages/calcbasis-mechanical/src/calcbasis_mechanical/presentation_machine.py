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
    "linear-motion": {
        "name": "Linear guides",
        "name_zh": "直线导轨",
        "description": "Loads, static safety and life of the carriages of linear guides.",
    },
    "plain-bearings": {
        "name": "Plain bearings",
        "name_zh": "滑动轴承",
        "description": "Journal and thrust bearings with an oil film, hydrostatic pads and restrictors, squeeze films, pv check of dry "
        "bushes and bores of pressed bushes.",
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
    "isolation-buffers": {
        "name": "Vibration isolation and buffers",
        "name_zh": "隔振与缓冲",
        "description": "Choice and layout of vibration mounts, load per mount, rocking frequencies, and energy and force of buffers.",
    },
    "couplings": {
        "name": "Shaft couplings and universal joints",
        "name_zh": "联轴器与万向节",
        "description": "Design torque of couplings, sleeve, clamp and pin couplings, torsional resonance, universal joints, cardan "
        "shafts and safety couplings.",
    },
    "ropes-hoists": {
        "name": "Wire ropes, drums and tackles",
        "name_zh": "钢丝绳、卷筒与滑轮组",
        "description": "Rope pull of tackles, rope on capstans and friction sheaves, stretch of wire ropes, and capacity, torque "
        "and wall stress of rope drums.",
    },
    "bonded-joints": {
        "name": "Adhesive joints",
        "name_zh": "胶接",
        "description": "Mean stress and overlap of bonded lap, scarf and sleeve joints, and the stress peaks at the ends of the overlap.",
    },
    "plastic-joints": {
        "name": "Snap-fits and joints in plastic parts",
        "name_zh": "塑料件卡扣与连接",
        "description": "Strain and joining force of snap hooks and snap rings, metal pins pressed into plastic and how their grip "
        "fades, and living hinges.",
    },
    "seals": {
        "name": "Seals and packings",
        "name_zh": "密封",
        "description": "Filling of O-ring grooves after swelling and heating, face pressure and heat of mechanical seals, and gland "
        "force and friction of soft packings.",
    },
    "clutches-brakes": {
        "name": "Clutches and brakes",
        "name_zh": "离合器与制动器",
        "description": "Torque, force and lining pressure of disc, cone, drum, band and caliper brakes and clutches, one-way and "
        "jaw clutches, engagement and stopping time, friction heat and temperature.",
    },
    "drive-selection": {
        "name": "Flywheels and drive selection",
        "name_zh": "飞轮与驱动选型",
        "description": "Moments of inertia, load inertia at the motor, starting time, motion profiles, motor sizing for a duty cycle, "
        "lifting and travel drives, flywheels and the stresses in spinning rims and discs.",
    },
    "cams": {
        "name": "Cams",
        "name_zh": "凸轮机构",
        "description": "Motion laws, profiles of disc and cylindrical cams, pressure angle and base circle, curvature, contact stress, "
        "follower springs, camshaft torque and eccentrics.",
    },
    "linkages": {
        "name": "Linkages, indexing and clamping",
        "name_zh": "连杆、间歇与夹紧机构",
        "description": "Degrees of freedom, four-bar linkages, slider cranks and their balancing, quick return, Geneva drives, ratchets, "
        "toggles and mechanical clamps.",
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
    "f_ptT": r"f_{ptT}",
    "h_am": r"h_{am}",
    "h_am2": r"h_{am2}",
    "m_mn": r"m_{mn}",
    "HV_req": r"HV_{req}",
    "S_Hst": r"S_{Hst}",
    "S_sub": r"S_{sub}",
    "s_an": r"s_{an}",
    "t_300": r"t_{300}",
    "t_400": r"t_{400}",
    "t_max": r"t_{max}",
    "t_req": r"t_{req}",
    "ρ_F": r"\rho_F",
    "ρ_c": r"\rho_c",
    "σ_FE": r"\sigma_{FE}",
    "σ_H": r"\sigma_H",
    "σ_HR": r"\sigma_{HR}",
    "σ_Hst": r"\sigma_{Hst}",
    "C_SF": r"C_{SF}",
    "K_SF": r"K_{SF}",
    "P_bG": r"P_{bG}",
    "P_bP": r"P_{bP}",
    "P_cG": r"P_{cG}",
    "P_cP": r"P_{cP}",
    "σ_bG": r"\sigma_{bG}",
    "σ_bP": r"\sigma_{bP}",
    "σ_cG": r"\sigma_{cG}",
    "σ_cP": r"\sigma_{cP}",
    "α_e": r"\alpha_e",
    "δ": r"\delta",
    "ε_β": r"\varepsilon_{\beta}",
    "ν_2": r"\nu_2",
    "ρ_1": r"\rho_1",
    "ρ_2": r"\rho_2",
    "D_Fe": r"D_{Fe}",
    "D_Fi": r"D_{Fi}",
    "D_re": r"D_{re}",
    "D_ri": r"D_{ri}",
    "F_id": r"F_{id}",
    "F_idT": r"F_{idT}",
    "F_pT": r"F_{pT}",
    "F_pkT": r"F_{pkT}",
    "F_rT": r"F_{rT}",
    "F_αT": r"F_{\alpha T}",
    "F_β": r"F_{\beta}",
    "F_βT": r"F_{\beta T}",
    "f_HαT": r"f_{H\alpha T}",
    "f_HβT": r"f_{H\beta T}",
    "f_fαT": r"f_{f\alpha T}",
    "f_fβT": r"f_{f\beta T}",
    "f_id": r"f_{id}",
    "f_idT": r"f_{idT}",
    "f_pT": r"f_{pT}",
    "f_uT": r"f_{uT}",
    "pv_max": r"pv_{max}",
    "u_pv": r"u_{pv}",
    "Δθ": r"\Delta \theta",
    "θ_0": r"\theta_0",
    "θ_max": r"\theta_{max}",
    "C_40": r"C_{40}",
    "T_min": r"T_{min}",
    "w_24": r"w_{24}",
    "Δl": r"\Delta l",
    "Δl_T": r"\Delta l_T",
    "Δl_w": r"\Delta l_w",
    "σ": r"\sigma",
    "σ_u": r"\sigma_u",
    "F_ll": r"F_{ll}",
    "L_req": r"L_{req}",
    "d_calc": r"d_{calc}",
    "p_zul": r"p_{zul}",
    "s_ff": r"s_{ff}",
    "w_f1": r"w_{f1}",
    "w_f2": r"w_{f2}",
    "ν_ll": r"\nu_{ll}",
    "ν_r": r"\nu_r",
    "ν_r,max": r"\nu_{r,max}",
    "γ": r"\gamma",
    "γ_L": r"\gamma_L",
    "γ_T": r"\gamma_T",
    "γ_a": r"\gamma_a",
    "γ_t": r"\gamma_t",
    "μ_max": r"\mu_{max}",
    "μ_min": r"\mu_{min}",
    "σ_a": r"\sigma_a",
    "τ_a": r"\tau_a",
    "τ_c": r"\tau_c",
    "τ_f": r"\tau_f",
    "ν_1": r"\nu_1",
    "ν_100": r"\nu_{100}",
    "ν_n": r"\nu_n",
    "ΔG": r"\Delta G",
    "ΔR": r"\Delta R",
    "C_0a": r"C_{0a}",
    "F_pr": r"F_{pr}",
    "T_pr": r"T_{pr}",
    "n_cr": r"n_{cr}",
    "n_max": r"n_{max}",
    "η_i": r"\eta_i",
    "η_p": r"\eta_p",
    "u_φ": r"u_{\varphi}",
    "Δa": r"\Delta a",
    "Δa_1": r"\Delta a_1",
    "Δa_2": r"\Delta a_2",
    "Δa_p": r"\Delta a_p",
    "θ_b": r"\theta_b",
    "θ_b,h": r"\theta_{b,h}",
    "θ_b,p": r"\theta_{b,p}",
    "θ_g": r"\theta_g",
    "θ_g,p": r"\theta_{g,p}",
    "σ_D": r"\sigma_D",
    "σ_D,h": r"\sigma_{D,h}",
    "σ_D,k": r"\sigma_{D,k}",
    "σ_p": r"\sigma_p",
    "τ": r"\tau",
    "τ_p": r"\tau_p",
    "τ_p0": r"\tau_{p0}",
    "φ_p": r"\varphi_p",
    "K_ts": r"K_{ts}",
    "T_allow": r"T_{allow}",
    "d_τ": r"d_{\tau}",
    "A_lim": r"A_{lim}",
    "C_0r": r"C_{0r}",
    "F_40": r"F_{40}",
    "F_add": r"F_{add}",
    "F_min": r"F_{min}",
    "HRC_req": r"HRC_{req}",
    "N_max": r"N_{max}",
    "P_1r": r"P_{1r}",
    "P_low": r"P_{low}",
    "f_0r": r"f_{0r}",
    "f_1r": r"f_{1r}",
    "n_hs": r"n_{hs}",
    "n_lim": r"n_{lim}",
    "n_θ": r"n_{\theta}",
    "n_θr": r"n_{\theta r}",
    "s_10": r"s_{10}",
    "Δθ_L": r"\Delta \theta_L",
    "θ_A": r"\theta_A",
    "C_ch": r"C_{ch}",
    "P_ch": r"P_{ch}",
    "d_sh": r"d_{sh}",
    "α": r"\alpha",
    "θ": r"\theta",
    "ν": r"\nu",
    "ν_40": r"\nu_{40}",
    "ρ": r"\rho",
    "K_fG": r"K_{fG}",
    "K_fP": r"K_{fP}",
    "P_R1": r"P_{R1}",
    "P_R2": r"P_{R2}",
    "n_opt": r"n_{opt}",
    "r_fG": r"r_{fG}",
    "r_fP": r"r_{fP}",
    "v_r1": r"v_{r1}",
    "v_r2": r"v_{r2}",
    "Δs*": r"\Delta s*",
    "θ_10": r"\theta_{10}",
    "θ_B": r"\theta_B",
    "θ_M": r"\theta_M",
    "θ_M0": r"\theta_{M0}",
    "θ_S": r"\theta_S",
    "θ_f0": r"\theta_{f0}",
    "θ_f10": r"\theta_{f10}",
    "θ_fl": r"\theta_{fl}",
    "θ_oil": r"\theta_{oil}",
    "μ": r"\mu",
    "I_in": r"I_{in}",
    "K_1B": r"K_{1B}",
    "K_1S": r"K_{1S}",
    "K_BG": r"K_{BG}",
    "K_BP": r"K_{BP}",
    "K_Fσ": r"K_{F\sigma}",
    "K_Fτ": r"K_{F\tau}",
    "K_bg": r"K_{bg}",
    "K_zg": r"K_{zg}",
    "K_λ": r"K_{\lambda}",
    "K_σB": r"K_{\sigma B}",
    "K_τB": r"K_{\tau B}",
    "P_all": r"P_{all}",
    "R_eN": r"R_{eN}",
    "R_eP": r"R_{eP}",
    "R_eW": r"R_{eW}",
    "R_mN": r"R_{mN}",
    "Rz_max": r"Rz_{max}",
    "T_max": r"T_{max}",
    "W_all": r"W_{all}",
    "a_min": r"a_{min}",
    "d_BK": r"d_{BK}",
    "d_eff": r"d_{eff}",
    "p_peak": r"p_{peak}",
    "u_peak": r"u_{peak}",
    "β": r"\beta",
    "β_d": r"\beta_d",
    "σ_G": r"\sigma_G",
    "σ_P": r"\sigma_P",
    "σ_W": r"\sigma_W",
    "σ_WR": r"\sigma_{WR}",
    "σ_aG": r"\sigma_{aG}",
    "σ_aP": r"\sigma_{aP}",
    "σ_b": r"\sigma_b",
    "σ_bmax": r"\sigma_{bmax}",
    "σ_c": r"\sigma_c",
    "σ_n": r"\sigma_n",
    "σ_z": r"\sigma_z",
    "σ_zmax": r"\sigma_{zmax}",
    "φ_n": r"\varphi_n",
    "η_h": r"\eta_h",
    "η_q": r"\eta_q",
    "ψ_m": r"\psi_m",
    "ψ_max": r"\psi_{max}",
    "ψ_min": r"\psi_{min}",
    "ψ_n": r"\psi_n",
    "f_Σ": r"f_{\Sigma}",
    "j_Σ": r"j_{\Sigma}",
    "ΔS_zul": r"\Delta S_{zul}",
    "Δj": r"\Delta j",
    "Δσ": r"\Delta \sigma",
    "ΔR_m": r"\Delta R_m",
    "E_ε": r"E_{\varepsilon}",
    "ΔHRC": r"\Delta HRC",
    "ΔU": r"\Delta U",
    "ΔU_z": r"\Delta U_z",
    "λ_L": r"\lambda_L",
    "ε_tr": r"\varepsilon_{tr}",
    "ε_α0": r"\varepsilon_{\alpha 0}",
    "κ_w": r"\kappa_w",
    "Θ": r"\Theta",
    "λ_2": r"\lambda_2",
    "η_n": r"\eta_n",
    "ε_γ": r"\varepsilon_{\gamma}",
    "K_ε": r"K_{\varepsilon}",
    "ε_h": r"\varepsilon_h",
    "ε_m": r"\varepsilon_m",
    "ε_n": r"\varepsilon_n",
    "ε_zul": r"\varepsilon_{zul}",
    "Σ": r"\Sigma",
    "Σ_g": r"\Sigma_g",
    "ε_b": r"\varepsilon_b",
    "ε_d": r"\varepsilon_d",
    "ε_g": r"\varepsilon_g",
    "ω": r"\omega",
    "ΔG_r": r"\Delta G_r",
    "Δt_0": r"\Delta t_0",
    "ε_α": r"\varepsilon_{\alpha}",
    "η_z": r"\eta_z",
    "ΔF_i": r"\Delta F_i",
    "ΔL_1": r"\Delta L_1",
    "ΔL_2": r"\Delta L_2",
    "ΔL_3": r"\Delta L_3",
    "ΔL_4": r"\Delta L_4",
    "ΔN": r"\Delta N",
    "Δt_h": r"\Delta t_h",
    "Δt_s": r"\Delta t_s",
    "η_r": r"\eta_r",
    "τ_∞": r"\tau_∞",
    "ε_F": r"\varepsilon_F",
    "ε_a": r"\varepsilon_a",
    "ε_e": r"\varepsilon_e",
    "ε_f": r"\varepsilon_f",
    "ε_p": r"\varepsilon_p",
    "ε_t": r"\varepsilon_t",
    "λ": r"\lambda",
    "λ_1": r"\lambda_1",
    "ψ_L": r"\psi_L",
    "ζ": r"\zeta",
    "η_w": r"\eta_w",
    "ξ": r"\xi",
    "ε_0": r"\varepsilon_0",
    "ε_1": r"\varepsilon_1",
    "ε_2": r"\varepsilon_2",
    "ε_3": r"\varepsilon_3",
    "ε_max": r"\varepsilon_{max}",
    "η": r"\eta",
    "φ_ε": r"\varphi_{\varepsilon}",
    "ω_2": r"\omega_2",
    "ω_3": r"\omega_3",
    "ω_max": r"\omega_{max}",
    "ψ_c": r"\psi_c",
    "ψ_h": r"\psi_h",
    "ψ_s": r"\psi_s",
    "η_j": r"\eta_j",
    "η_M": r"\eta_M",
    "ΔE": r"\Delta E",
    "ΔT": r"\Delta T",
    "ΔT_r": r"\Delta T_r",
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
    "mechanical/M-4015": {
        "group": "cylindrical-gears",
        "slug": "m-4015-gear-centre-distance-tolerance",
        "guidance": (
            "Use this for the drawing of a gear housing: how far the bores for two gear shafts may be off, "
            "by the accuracy grade of the gears. It gives the deviation of the centre distance and how far "
            "the axes may be from parallel. The backlash that follows from the tolerances is in "
            "mechanical/M-4109, the tolerances of the teeth in mechanical/M-4104. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-4107": {
        "group": "cylindrical-gears",
        "slug": "m-4107-gear-tooth-contact-pattern",
        "guidance": (
            "Use this when gears are marked with colour at assembly. It tells how long and how high the "
            "marking must be for spur, helical, bevel and worm gears, and checks a measured marking. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-2310": {
        "group": "shafts",
        "slug": "m-2310-involute-spline-strength",
        "guidance": (
            "Use this to judge an involute spline as a whole. It checks the wear of the tooth sides, the "
            "shear of the teeth, the shaft under the teeth and the hub around them, and takes shock, "
            "misalignment, starts and running time from tables. For a quick pressure check use "
            "mechanical/M-2307; crowned teeth are in mechanical/M-2313. It is part of the hosted service."
        ),
    },
    "mechanical/M-2021": {
        "group": "shafts",
        "slug": "m-2021-shaft-system-check",
        "guidance": (
            "Use this when a gear shaft has to be judged as a whole. From one torque it works out the gear "
            "forces, the bearing loads, the fatigue safety of every section you list, the life of both "
            "bearings and the pressure on the key, and tells which part limits the torque. For more than one "
            "gear use mechanical/M-2003 and check the parts one by one. It is part of the hosted service."
        ),
    },
    "mechanical/M-4509": {
        "group": "bevel-worm-gears",
        "slug": "m-4509-bevel-gear-scuffing",
        "guidance": (
            "Use this to check whether the oil film of a spiral bevel gear pair may break down under a peak "
            "load. Get the tip reliefs from the gear maker, or give the crowning of the tools. The strength "
            "against pitting and tooth breakage is in mechanical/M-4506 and mechanical/M-4507; cylindrical "
            "gears are in mechanical/M-4401. It is part of the hosted service."
        ),
    },
    "mechanical/M-4511": {
        "group": "bevel-worm-gears",
        "slug": "m-4511-bevel-gear-tolerances",
        "featured_case": "M-4511-H1",
        "guidance": (
            "Use this to write the accuracy of a bevel gear on its drawing, or to judge measured pitch and "
            "runout. Use the module and diameter in the middle of the face, not the outer ones. For spur and "
            "helical gears use M-4104."
        ),
        "formulas_latex": [
            r"d_T = d_m + (h_{am} - h_{am2}) \cos \delta",
            r"f_{ptT} = (0.003 d_T + 0.3 m_{mn} + 5) \sqrt{2}^{\,B - 4}",
            r"F_{pT} = (0.025 d_T + 0.3 m_{mn} + 19) \sqrt{2}^{\,B - 4}",
            r"F_{rT} = 0.8 F_{pT}",
            r"q = \sqrt{2}^{\,B - 4}",
        ],
    },
    "mechanical/M-4607": {
        "group": "bevel-worm-gears",
        "slug": "m-4607-agma-worm-gear-rating",
        "guidance": (
            "Use this for the torque and power that a worm gear pair with a bronze wheel can carry against "
            "wear by the American method, for example to judge a gearbox from its main dimensions. Check "
            "bending, worm deflection and heat separately with mechanical/M-4603, mechanical/M-4604 and "
            "mechanical/M-4605. It is part of the hosted service."
        ),
    },
    "mechanical/M-4708": {
        "group": "gear-trains",
        "slug": "m-4708-planetary-gear-strength",
        "guidance": (
            "Use this to rate a planetary stage as a whole: it checks the flanks and the tooth roots of sun, "
            "planets and ring in one step, counts the load cycles from the speeds and allows for planets "
            "that are bent both ways. Get the load factors from mechanical/M-4208 to mechanical/M-4210 and "
            "the load sharing from mechanical/M-4705. Thin rims need mechanical/M-4215. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-5406": {
        "group": "springs",
        "slug": "m-5406-disc-spring-fatigue-life",
        "guidance": (
            "Use this when a disc spring works between two loads, for example in a clutch, a brake or a "
            "punch. It takes the stresses at the lower face at both deflections, finds the point that fails "
            "first and reads the life from the strength diagram for the thickness. Deflections are those of "
            "one disc. It is part of the hosted service."
        ),
    },
    "mechanical/M-3304": {
        "group": "plain-bearings",
        "slug": "m-3304-iso-7902-journal-bearing",
        "guidance": (
            "Use this to size a pressure-lubricated or self-cooled journal bearing in steady running: "
            "turbines, motors, gearboxes, rolls. It finds the temperature at which friction heat and cooling "
            "agree. For ε below 0.2 or widths outside 0.25 to 1.5 diameters take mechanical/M-3306. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-3305": {
        "group": "plain-bearings",
        "slug": "m-3305-smallest-allowed-oil-film",
        "guidance": (
            "Use this after the bearing calculation to see whether the film is thick enough. The table is "
            "quick; the formula shows how much roughness, tilt, bending and waviness each take. The larger "
            "value counts. It is part of the hosted service."
        ),
    },
    "mechanical/M-1004": {
        "group": "fits-tolerances",
        "slug": "m-1004-choose-preferred-fit",
        "guidance": (
            "Use this when you know how much play or how much interference a joint may have, but not which "
            "fit to write on the drawing. If no preferred fit stays inside your limits, take a finer "
            "tolerance class or sort the parts by size. It is part of the hosted service."
        ),
    },
    "mechanical/M-1005": {
        "group": "fits-tolerances",
        "slug": "m-1005-inch-fits",
        "guidance": (
            "Use this to write the limits of an inch fit on a drawing or to check finished parts. Take RC "
            "for parts that turn or slide, LC, LT or LN to locate parts that stand still, and FN to hold a "
            "hub by shrinking or pressing. It is part of the hosted service."
        ),
    },
    "mechanical/M-1006": {
        "group": "fits-tolerances",
        "slug": "m-1006-preferred-metric-fits",
        "guidance": (
            "Use this to write the limits of a common fit on a drawing or to check finished parts. Take the "
            "hole basis unless one plain shaft carries several parts with different fits. Give your measured "
            "sizes to see whether both parts are good. It is part of the hosted service."
        ),
    },
    "mechanical/M-2202": {
        "group": "shafts",
        "slug": "m-2202-inch-parallel-key",
        "guidance": (
            "Use this for inch shafts and bores in North America. The dimensions S and T are the ones to "
            "measure in the shop, because the bottom of a keyseat cannot be reached from the edge. Check the "
            "stress of the key too if you know the torque. It is part of the hosted service."
        ),
    },
    "mechanical/M-4403": {
        "group": "cylindrical-gears",
        "slug": "m-4403-gear-micropitting",
        "guidance": (
            "Use this when hardened gears run with thin oil films, as in wind turbines and mills, and a "
            "grey, frosted flank is a risk. Read the failure load stage of the micropitting test from the "
            "data sheet of the oil. Compare designs and oils with the safety factor; do not take it as "
            "proof. It is part of the hosted service."
        ),
    },
    "mechanical/M-5010": {
        "group": "springs",
        "slug": "m-5010-standard-wire-diameter",
        "guidance": (
            "Use this after a spring calculation gave you a wire diameter that nobody sells. Pick the grade "
            "of the wire first, because the grades start and end at different sizes. Then run the spring "
            "again with the standard diameter and look at the spread of the rate. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-5304": {
        "group": "springs",
        "slug": "m-5304-torsion-spring-tolerances",
        "guidance": (
            "Use this when you write the drawing of a torsion spring or judge a delivered one. Choose the "
            "grade that your function needs, because grade 1 costs more. Specify either the torque or the "
            "free angle with a tolerance, not both. It is part of the hosted service."
        ),
    },
    "mechanical/M-8213": {
        "group": "seals",
        "slug": "m-8213-hydraulic-seal-groove",
        "guidance": (
            "Use this to draw the groove of a rod or piston seal in a hydraulic cylinder. Start with the "
            "standard duty. If the clearance that you can hold is too large, take the heavy duty row, a "
            "tighter fit behind the seal, or a stiffer guide. It is part of the hosted service."
        ),
    },
    "mechanical/M-1106": {
        "group": "machine-fatigue",
        "slug": "m-1106-sae-steel-strength",
        "guidance": (
            "Use this to look up what strength a common SAE steel reaches in a bar of your size. Compare "
            "conditions before you choose the steel, because a thick bar gains much less from quenching than "
            "a thin one. The values are typical, so use the standard or the certificate for the final check. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-1108": {
        "group": "plastic-joints",
        "slug": "m-1108-engineering-plastics",
        "featured_case": "M-1108-H1",
        "guidance": (
            "Use this to compare plastics for a part, or to find out how much a part grows. Polyamides take "
            "up water from the air, so use the damp values for parts that have been in service. Keep the "
            "strain well below 1 % if the load stays on for long."
        ),
        "formulas_latex": [
            r"E, \sigma_u, \alpha, w \text{ from the data sheets}",
            r"\varepsilon = \frac{\sigma}{E}, \quad u = \frac{\sigma}{\sigma_u}",
            r"\Delta l_w = l \left( \sqrt[3]{1 + w \frac{\rho}{\rho_w}} - 1 \right)",
            r"\Delta l_T = l \, \alpha \, (T - 23), \quad \Delta l = \Delta l_w + \Delta l_T",
        ],
    },
    "mechanical/M-2207": {
        "group": "shafts",
        "slug": "m-2207-parallel-key-method-b",
        "guidance": (
            "Use this when the simple check of a key is too coarse: for long keys, stepped hubs, an "
            "interference fit or high torque peaks. Take the key sizes from the parallel key table first. "
            "Check the fatigue strength of the shaft at the end of the keyway as well. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-4205": {
        "group": "cylindrical-gears",
        "slug": "m-4205-gear-application-factor",
        "guidance": (
            "Use this to choose the application factor before you rate a gear. Name the machines, or give "
            "the class of their shocks when a machine is not in the list. A measured torque or a load "
            "spectrum is better than the table. It is part of the hosted service."
        ),
    },
    "mechanical/M-4215": {
        "group": "cylindrical-gears",
        "slug": "m-4215-thin-gear-rim-stress",
        "guidance": (
            "Use this for internal gears, planets and rims thinner than about 3.5 modules, where a crack can "
            "run through the rim instead of the tooth. Get the root stress and the moment arm from the gear "
            "root calculations first. Make the rim thicker when the safety is too small. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-4216": {
        "group": "cylindrical-gears",
        "slug": "m-4216-gear-load-spectrum-life",
        "guidance": (
            "Use this when a gear runs with changing torque and one application factor would be too rough. "
            "Rate the gear once at a reference torque, then enter the torque classes with their load cycles. "
            "Do it for pinion and wheel, because their numbers of cycles differ. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-4217": {
        "group": "cylindrical-gears",
        "slug": "m-4217-gear-static-strength",
        "guidance": (
            "Use this for starting torques, emergency stops and short circuits that happen only a few times "
            "in the life of a gear. Take the two stresses from the normal gear rating. Loads that come back "
            "more than a thousand times belong in a load spectrum. It is part of the hosted service."
        ),
    },
    "mechanical/M-4506": {
        "group": "bevel-worm-gears",
        "slug": "m-4506-spiral-bevel-contact-strength",
        "guidance": (
            "Use this to check the flanks of spiral bevel gears against pitting. Work out the tooth geometry "
            "first, and take the load factors from the design or from measurements. Check the tooth root as "
            "well, because it often decides for hard gears. It is part of the hosted service."
        ),
    },
    "mechanical/M-4507": {
        "group": "bevel-worm-gears",
        "slug": "m-4507-spiral-bevel-root-strength",
        "guidance": (
            "Use this to check the teeth of spiral bevel gears against breakage. Use the same geometry and "
            "torque as for the contact strength. The tool data matter much, because a larger tip radius of "
            "the tool lowers the stress in the root. It is part of the hosted service."
        ),
    },
    "mechanical/M-6408": {
        "group": "ropes-hoists",
        "slug": "m-6408-wire-rope-bending-life",
        "guidance": (
            "Use this to choose sheaves and rope for a hoist, or to plan when a rope has to be replaced. "
            "Count how often the most used part of the rope bends in one trip. A larger sheave helps more "
            "than a stronger rope. Keep the inspections that the rules ask for. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-1112": {
        "group": "machine-fatigue",
        "slug": "m-1112-friction-coefficients",
        "guidance": (
            "Use this to look up a friction coefficient for two materials. Take the lowest static value "
            "where friction has to hold a part, and the highest sliding value where a drive has to overcome "
            "it. The values are laboratory values, so test the real pair where safety depends on it. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-2017": {
        "group": "shafts",
        "slug": "m-2017-shaft-steels",
        "guidance": (
            "Use this to choose a steel for a shaft and to get a first allowable stress. Find the fatigue "
            "factor with the shaft fatigue calculations, because surface, size and notches often take away "
            "more than half of the strength of a polished specimen. Use the values of the material "
            "certificate for the final check. It is part of the hosted service."
        ),
    },
    "mechanical/M-4218": {
        "group": "cylindrical-gears",
        "slug": "m-4218-tooth-flank-fracture",
        "guidance": (
            "Use this for case-hardened gears with large teeth or a thin case, where a crack can start "
            "inside the tooth and not at the surface. Take the contact pressure from the rating against "
            "pitting, with all load factors. Then check the pitch point and both ends of single tooth "
            "contact, and look at the depth of the highest exposure. It is part of the hosted service."
        ),
    },
    "mechanical/M-4406": {
        "group": "cylindrical-gears",
        "slug": "m-4406-slow-speed-gear-wear",
        "guidance": (
            "Use this for gears that run slower than about 0.5 m/s, such as final stages, ring gears and "
            "winches, where the oil film is too thin to keep the teeth apart. Give the torque of one mesh "
            "and the oil viscosity at the working temperature. Then compare the life with the planned "
            "service, and use a thicker oil or a harder pair when it is too short. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-4502": {
        "group": "bevel-worm-gears",
        "slug": "m-4502-spiral-bevel-geometry",
        "guidance": (
            "Use this to lay out a spiral or Zerol bevel gear set that is face-milled with parallel tooth "
            "depth, and to see which cutter and machine settings belong to it. Start with the numbers of "
            "teeth, the gear diameter and a cutter radius a little smaller than the mean cone distance. For "
            "a pinion with few teeth, try a positive profile shift against undercut. The maker of the gears "
            "adds the crowning. It is part of the hosted service."
        ),
    },
    "mechanical/M-4609": {
        "group": "bevel-worm-gears",
        "slug": "m-4609-globoid-worm-geometry",
        "guidance": (
            "Use this for the first layout of a double-enveloping worm gear, where worm and gear wrap around "
            "each other and more teeth share the load than in a common worm gear. Start with the centre "
            "distance and the ratio, and keep the worm diameter in its usual range. Then check the start "
            "angle of meshing and give the dimensions to the maker of the gears. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-1313": {
        "group": "machine-fatigue",
        "slug": "m-1313-fkm-local-stress",
        "guidance": (
            "Use this when a finite element model gives the elastic stress at a notch and no nominal stress "
            "is known. Take the stress amplitude and the mean stress of the most stressed point, and a "
            "second stress just below it for the gradient. Then compare the stress reserve with the safety "
            "factor that your rules ask for. It is part of the hosted service."
        ),
    },
    "mechanical/M-1314": {
        "group": "machine-fatigue",
        "slug": "m-1314-fkm-nonlinear",
        "guidance": (
            "Use this for a notch that yields a little under the highest loads, when a stress-based check is "
            "too strict or not allowed. Take the elastic stresses from a finite element model. The surface, "
            "the size and the wanted safety are counted. Test parts where a crack would hurt people. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-4312": {
        "group": "cylindrical-gears",
        "slug": "m-4312-high-speed-gear-rating",
        "guidance": (
            "Use this to compare the rating of a turbo or compressor gear set after API 613, AGMA 6011 and "
            "API 617. Find the geometry factors with mechanical/M-4303 and mechanical/M-4304, and check "
            "scuffing with mechanical/M-4401. It is part of the hosted service."
        ),
    },
    "mechanical/M-4313": {
        "group": "cylindrical-gears",
        "slug": "m-4313-open-mill-gears",
        "featured_case": "M-4313-V1",
        "guidance": (
            "Use this for the ring gear and the pinion of a mill or kiln, when you have the load factors and "
            "allowable stresses. It gives the power for pitting and bending and the service factors. For "
            "gears in a housing use M-4309."
        ),
        "formulas_latex": [
            r"d_P = \frac{m_n z_P}{\cos \psi}, \quad V = \frac{\pi d_P n_P}{60000}, \quad W = \frac{P}{V}, \quad n_G = n_P \frac{z_P}{z_G}",
            r"P_c = V \frac{d_P F I}{K_v K_m} \left( \frac{\sigma_c}{C_p} \right)^2",
            r"P_b = V \frac{m_n F J \sigma_b}{\cos \psi \, K_v K_m K_B}",
            r"S_c = \frac{\min(P_{cP}, P_{cG})}{P}, \quad S_b = \frac{\min(P_{bP}, P_{bG})}{P}",
            r"P_{max} = \min \left( \frac{\min(P_{cP}, P_{cG})}{C_{SF}}, \frac{\min(P_{bP}, P_{bG})}{K_{SF}} \right), \quad u = \frac{P}{P_{max}}",
            r"m_F = \frac{F \sin \psi}{\pi m_n}",
        ],
    },
    "mechanical/M-4402": {
        "group": "cylindrical-gears",
        "slug": "m-4402-scuffing-integral-temperature",
        "guidance": (
            "Use this to check gears for scuffing with the FZG load stage of the oil. The flash temperature "
            "method in mechanical/M-4401 looks at the hottest point of the contact instead of the mean; "
            "check both if the gears are fast or highly loaded. It is part of the hosted service."
        ),
    },
    "mechanical/M-4409": {
        "group": "cylindrical-gears",
        "slug": "m-4409-gearbox-thermal-rating",
        "guidance": (
            "Use this to see how hot the oil of a gearbox gets and how much power it can carry without a "
            "cooler. Find the losses with mechanical/M-4407 and mechanical/M-4408 first. Still air gives the "
            "safe value; a fan or fins raise the thermal power. It is part of the hosted service."
        ),
    },
    "mechanical/M-4410": {
        "group": "cylindrical-gears",
        "slug": "m-4410-gear-oil-viscosity",
        "featured_case": "M-4410-H1",
        "guidance": (
            "Use this for a first choice of the oil of a gear drive, or to check if an oil is much too thin. "
            "Take the operating pitch diameter and the speed of the pinion. Add the temperature around the "
            "drive, or the oil temperature if there is a cooler. The oil on the name plate always goes first."
        ),
        "formulas_latex": [
            r"v = \frac{\pi d n}{60000}",
            r"\nu_{40} = \frac{7000}{\sqrt{V}}, \quad V = \frac{v}{0.00508} \text{ ft/min}",
            r"z = 1 \text{ for } T_a > 35^\circ\text{C}, \quad z = 2 \text{ for } T_a > 50^\circ\text{C}",
            r"z = 1 \text{ for } T_o > 65^\circ\text{C}, \quad z = 2 \text{ for } T_o > 85^\circ\text{C}",
            r"T_p = T_s - 5 \text{ K}",
        ],
    },
    "mechanical/M-4612": {
        "group": "bevel-worm-gears",
        "slug": "m-4612-plastic-worm-wheel",
        "guidance": (
            "Use this for a small actuator or appliance drive with a steel worm and a plastic wheel. For the "
            "point contact of crossed gears with any helix angles take mechanical/M-4611, for metal worm "
            "gears mechanical/M-4602. It is part of the hosted service."
        ),
    },
    "mechanical/M-4801": {
        "group": "cylindrical-gears",
        "slug": "m-4801-plastic-gear-temperature",
        "guidance": (
            "Use this first when you size plastic gears: the strength values for mechanical/M-4802 depend on "
            "this temperature. It is part of the hosted service."
        ),
    },
    "mechanical/M-4802": {
        "group": "cylindrical-gears",
        "slug": "m-4802-plastic-gear-strength",
        "guidance": (
            "Use this after mechanical/M-4801 with material values for the temperature found there. For "
            "steel gears take mechanical/M-4212 and mechanical/M-4213. It is part of the hosted service."
        ),
    },
    "mechanical/M-1312": {
        "group": "machine-fatigue",
        "slug": "m-1312-fkm-nominal-stress",
        "guidance": (
            "Use this for a first fatigue check of a machine part with one kind of load. For shafts with "
            "combined loads take mechanical/M-2012, for the gain by shot peening or hardening "
            "mechanical/M-1316. It is part of the hosted service."
        ),
    },
    "mechanical/M-1316": {
        "group": "machine-fatigue",
        "slug": "m-1316-surface-strengthening-factor",
        "guidance": (
            "Use this for the factor K_V of a shaft check by mechanical/M-2012 or C_S in mechanical/M-1312. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-1317": {
        "group": "machine-fatigue",
        "slug": "m-1317-corrosion-fatigue-factor",
        "featured_case": "M-1317-H1",
        "guidance": (
            "Use this when a shaft or another steel part is wet while its load changes, for example on a "
            "ship, a pump or a farm machine. A stronger steel hardly helps in water, so the usual rules for "
            "dry air are far too optimistic. Take the lower value for the design and protect the surface."
        ),
        "formulas_latex": [
            r"k_c = 0.80,\ 0.40,\ 0.20 \text{ (fresh water)}, \quad 0.50,\ 0.30,\ 0.15 \text{ (salt water)}",
            r"R_m = 275,\ 550,\ 1240 \text{ MPa, linear between}",
            r"k_p = 0.5 \ldots 0.8 \text{ (cold straightened)}, \quad 0.4 \ldots 1 \text{ (Ni or Cr plated)}",
            r"k = k_c \, k_p, \quad \sigma_{D,k} = k \, \sigma_D",
        ],
    },
    "mechanical/M-2012": {
        "group": "shafts",
        "slug": "m-2012-din-743-fatigue",
        "guidance": (
            "Use this for the fatigue check of a shaft section with a shoulder, groove, keyway, press fit, "
            "spline or cross hole. Check yielding with mechanical/M-2013 as well. For the ASME and Goodman "
            "way take mechanical/M-2007. It is part of the hosted service."
        ),
    },
    "mechanical/M-2013": {
        "group": "shafts",
        "slug": "m-2013-din-743-yield",
        "guidance": (
            "Use this for the highest load of a shaft, starts and shocks included. Check fatigue with "
            "mechanical/M-2012. It is part of the hosted service."
        ),
    },
    "mechanical/M-2020": {
        "group": "shafts",
        "slug": "m-2020-crankshaft-fatigue",
        "guidance": (
            "Use this for the crankshaft of a marine or stationary diesel engine when the moments of the "
            "crankthrow are known. For other shafts take mechanical/M-2012. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-3211": {
        "group": "rolling-bearings",
        "slug": "m-3211-bearing-fit-selection",
        "guidance": (
            "Use this to choose the tolerance of a bearing seat. For the ring stress and lost clearance of a "
            "known interference take mechanical/M-3212, for the clearance groups mechanical/M-3008. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-4206": {
        "group": "cylindrical-gears",
        "slug": "m-4206-gear-stress-numbers",
        "guidance": (
            "Use this for the material values that mechanical/M-4212 (contact) and mechanical/M-4213 (tooth "
            "root) ask for. It is part of the hosted service."
        ),
    },
    "mechanical/M-4207": {
        "group": "cylindrical-gears",
        "slug": "m-4207-gear-case-depth",
        "featured_case": "M-4207-V1",
        "guidance": (
            "Use this to set the case depth on the drawing of a hardened gear, or to check a depth that you "
            "measured. Take the contact stress from M-4203 and the root strength from M-4206. For cracks deep "
            "in the core of large gears use M-4218."
        ),
        "formulas_latex": [
            r"\sigma_{HR} = \sigma_H \sqrt{\frac{1 - \varepsilon_\beta + \varepsilon_\beta / \varepsilon_\alpha}{\frac{4 - \varepsilon_\alpha}{3} (1 - \varepsilon_\beta) + \varepsilon_\beta / \varepsilon_\alpha}} \text{ for } \varepsilon_\beta < 1",
            r"a = \frac{\sigma_{HR} S_H \rho_c}{56300}",
            r"HV(t) = 0.4 \sigma_{HR} S_H \cos \left( 90^\circ \, \frac{t / (1.2 a) - 0.5}{t / (1.2 a) + 0.5} \right), \quad HV_{req} = 0.4 \sigma_{HR} S_H",
            r"HV_{st}(t) = 0.19 \sigma_{HR} S_{Hst} \cos \left( 90^\circ \, \frac{t / a - 0.6}{t / a + 0.7} \right)",
            r"HV(t_H) = 550,\ 400,\ 300 \text{ or } HV_m",
            r"t_F = \left( \frac{\sigma_{FE}}{c} - 1 \right) \frac{\rho_F + 0.2 m_n}{3}",
            r"t_{req} = \max(t_H, t_F), \quad t_{max} = \min \left( \frac{m_n}{4}, \frac{s_{an}}{3} \right)",
            r"Y_C = \min \left[ 1, \frac{c}{\sigma_{FE}} \left( 1 + \frac{3 t}{\rho_F + 0.2 m_n} \right), 1.25 - \frac{t}{m_n} \right]",
        ],
    },
    "mechanical/M-1009": {
        "group": "fits-tolerances",
        "slug": "m-1009-casting-general-tolerances",
        "guidance": (
            "Use this for casting dimensions that have no tolerance on the drawing, and for the machining "
            "allowance and draft of steel castings. For machined parts take mechanical/M-1007. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/M-1019": {
        "group": "fits-tolerances",
        "slug": "m-1019-large-size-fits",
        "guidance": (
            "Use this for limits and fits above 3150 mm up to 10000 mm. For smaller sizes take "
            "mechanical/M-1002, for the change of a fit with temperature mechanical/M-1014. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/M-1020": {
        "group": "fits-tolerances",
        "slug": "m-1020-open-die-forging-allowance",
        "guidance": (
            "Use this for the forged size of shafts, flat bars, discs and rings from open die forging. For "
            "castings take mechanical/M-1009. It is part of the hosted service."
        ),
    },
    "mechanical/M-1021": {
        "group": "fits-tolerances",
        "slug": "m-1021-cone-tolerance-standard-taper",
        "guidance": (
            "Use this for standard tapers and for the tolerance of a cone angle. For the geometry of any "
            "cone take mechanical/M-1018. It is part of the hosted service."
        ),
    },
    "mechanical/M-2022": {
        "group": "shafts",
        "slug": "m-2022-propeller-shaft",
        "guidance": (
            "Use this for the propeller shaft of a small vessel. For the torsion of any other shaft take "
            "mechanical/M-2005, for keys of cylindrical shaft ends mechanical/M-2201. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-2023": {
        "group": "shafts",
        "slug": "m-2023-threaded-centre-hole",
        "guidance": (
            "Use this for the tapped centre hole in the end of a motor or gearbox shaft. For centre holes "
            "without a thread take mechanical/M-2019. It is part of the hosted service."
        ),
    },
    "mechanical/M-2318": {
        "group": "shafts",
        "slug": "m-2318-machine-tool-spline",
        "guidance": (
            "Use this for splines of machine tools with 4 or 6 teeth, with undercuts for hobbing, milling or "
            "grinding. For splines to ISO 14 take mechanical/M-2304, for the strength mechanical/M-2307. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/M-2512": {
        "group": "fits-tolerances",
        "slug": "m-2512-thread-run-out",
        "guidance": (
            "Use this for the thread end of a screw or shaft and for the depth of a blind tapped hole. For "
            "the relief groove of a ground shoulder take mechanical/M-1207, for the strength of the thread "
            "mechanical/B-07. It is part of the hosted service."
        ),
    },
    "mechanical/M-2513": {
        "group": "shafts",
        "slug": "m-2513-grooved-pins",
        "guidance": (
            "Use this for grooved pins. For smooth parallel and taper pins take mechanical/M-2501, for "
            "spiral spring pins mechanical/M-2502, for the pressure in shaft and hub mechanical/M-2503. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/M-2514": {
        "group": "fits-tolerances",
        "slug": "m-2514-t-slot-nut",
        "guidance": (
            "Use this to choose a T-nut and to check the slot of a machine table under a clamping bolt. For "
            "the bolt itself take mechanical/B-01. It is part of the hosted service."
        ),
    },
    "mechanical/M-3016": {
        "group": "rolling-bearings",
        "slug": "m-3016-bearing-chamfer-fillet",
        "guidance": (
            "Use this for the chamfer of a rolling bearing and the fillet of its seat. For the boundary "
            "dimensions take mechanical/M-3002. It is part of the hosted service."
        ),
    },
    "mechanical/M-3017": {
        "group": "rolling-bearings",
        "slug": "m-3017-locating-snap-ring",
        "guidance": (
            "Use this for bearings with a snap ring groove in the outer ring (suffix N or NR). For circlips "
            "on shafts and in bores take mechanical/M-2505, for the size of the bearing mechanical/M-3002. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-3120": {
        "group": "rolling-bearings",
        "slug": "m-3120-slewing-ring-static",
        "guidance": (
            "Use this for a slewing ring, yaw or pitch bearing under a tilting moment. For the bolts of any "
            "other round flange take the bolt group calculations. It is part of the hosted service."
        ),
    },
    "mechanical/M-3121": {
        "group": "rolling-bearings",
        "slug": "m-3121-track-roller-check",
        "featured_case": "M-3121-H1",
        "guidance": (
            "Use this for a roller that runs on a rail or follows a cam. Three things can fail: the roller "
            "with its stud, the track, and the bearing after many turns. Take the ratings from the catalogue "
            "of the maker. A soft track is often the weak spot. If the track load is too high, harden the "
            "track or take a larger roller."
        ),
        "formulas_latex": [
            r"F = f_w P, \quad F \le P_{max}",
            r"F \le F_t = f_H F_{40}, \quad f_H \text{ from the hardness of the track}",
            r"L_{10} = \left(\frac{C_r}{F}\right)^{10/3} \text{ in } 10^6 \text{ turns}, \quad s_{10} = \pi D L_{10}",
            r"n = \frac{v}{\pi D}, \quad L_{10h} = \frac{10^6 L_{10}}{60 \, n}",
            r"p_0 = \sqrt{\frac{F E_r}{\pi L_w} \left(\frac{2}{D} + \frac{1}{R_t}\right)}, \quad E_r = \frac{E}{2 (1 - \nu^2)}",
        ],
    },
    "mechanical/M-3411": {
        "group": "plain-bearings",
        "slug": "m-3411-thick-walled-bush",
        "guidance": (
            "Use this for solid bushes, plain or with a flange. For rolled bushes take mechanical/M-3408, "
            "for the bore after pressing into a real housing mechanical/M-3409, for pressure and speed "
            "mechanical/M-3404. It is part of the hosted service."
        ),
    },
    "mechanical/M-3412": {
        "group": "plain-bearings",
        "slug": "m-3412-half-bearing-shell",
        "guidance": (
            "Use this for the thin steel-backed shells of connecting rods and crankshafts. For solid bushes "
            "take mechanical/M-3411, for the running clearance mechanical/M-3308, for the oil film "
            "mechanical/M-3301. It is part of the hosted service."
        ),
    },
    "mechanical/M-3508": {
        "group": "linear-motion",
        "slug": "m-3508-ball-screw-accuracy",
        "guidance": (
            "Use this for the accuracy of a ball screw: travel deviation, run-out and preload torque by "
            "tolerance grade. It is part of the hosted service."
        ),
    },
    "mechanical/M-3509": {
        "group": "linear-motion",
        "slug": "m-3509-trapezoidal-thread-tolerances",
        "guidance": (
            "Use this for the dimensions, tolerances and play of a Tr thread. For the torque and efficiency "
            "of the screw take mechanical/B-54, for ball screws mechanical/M-3508. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-3510": {
        "group": "linear-motion",
        "slug": "m-3510-buttress-thread",
        "guidance": (
            "Use this for screws loaded in one direction, such as press spindles. For trapezoidal threads "
            "take mechanical/M-3509, for efficiency and strength of a power screw mechanical/B-54. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-3511": {
        "group": "linear-motion",
        "slug": "m-3511-knuckle-thread",
        "guidance": (
            "Use this for round threads of couplings, valves and hooks that must stand dirt and knocks. For "
            "trapezoidal threads take mechanical/M-3509, for buttress threads mechanical/M-3510. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/M-4001": {
        "group": "cylindrical-gears",
        "slug": "m-4001-module-basic-rack",
        "guidance": (
            "Use this for the standard module and the dimensions of the basic rack. For the dimensions of a "
            "gear take mechanical/M-4003. It is part of the hosted service."
        ),
    },
    "mechanical/M-6008": {
        "group": "belt-drives",
        "slug": "m-6008-flat-belt-selection",
        "guidance": (
            "Use this to choose the plies and the width of a rubber flat belt. For V-belts take the V-belt "
            "calculations, for the tensions mechanical/M-6003. It is part of the hosted service."
        ),
    },
    "mechanical/M-6110": {
        "group": "belt-drives",
        "slug": "m-6110-automotive-v-belt",
        "guidance": (
            "Use this for the V-belt that drives alternator, fan and pumps of an engine. For industrial "
            "V-belts take mechanical/M-6102. It is part of the hosted service."
        ),
    },
    "mechanical/M-6111": {
        "group": "belt-drives",
        "slug": "m-6111-v-ribbed-belt",
        "guidance": (
            "Use this for V-ribbed (poly-V) belts and their pulleys. For classical and narrow V-belt pulleys "
            "take mechanical/M-6101, for automotive V-belts mechanical/M-6110. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-6112": {
        "group": "belt-drives",
        "slug": "m-6112-variable-speed-v-belt",
        "guidance": (
            "Use this for the wide belts HG to HO of combine harvesters and other variators. For the speeds "
            "and belt length of a variable drive take mechanical/M-6108. It is part of the hosted service."
        ),
    },
    "mechanical/M-6316": {
        "group": "chain-drives",
        "slug": "m-6316-double-pitch-chain",
        "guidance": (
            "Use this for double-pitch conveyor and transmission chains and their sprockets. For short-pitch "
            "chains take mechanical/M-6301. It is part of the hosted service."
        ),
    },
    "mechanical/M-6317": {
        "group": "chain-drives",
        "slug": "m-6317-leaf-chain",
        "guidance": (
            "Use this for the leaf chains of fork-lift masts and counterweights. For roller chain drives "
            "take mechanical/M-6301, for round link chain mechanical/M-6414. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-6318": {
        "group": "chain-drives",
        "slug": "m-6318-agricultural-roller-chain",
        "guidance": (
            "Use this for the steel chains S and C of farm machines and light conveyors. For precision "
            "roller chains take mechanical/M-6301, for double-pitch chains mechanical/M-6316. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/M-6412": {
        "group": "ropes-hoists",
        "slug": "m-6412-ramshorn-hook",
        "guidance": (
            "Use this for double hooks from 40 t to 250 t. For single hooks take mechanical/M-6410. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-6413": {
        "group": "ropes-hoists",
        "slug": "m-6413-wire-rope-sling",
        "guidance": (
            "Use this for the safe working load of a wire rope sling, or to select its rope. For chain "
            "slings take mechanical/M-6314, for the breaking force of a rope mechanical/M-6409. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/M-6414": {
        "group": "ropes-hoists",
        "slug": "m-6414-short-link-chain",
        "guidance": (
            "Use this for the size, dimensions and tolerances of grade 6 round link chain, above all the "
            "calibrated chain of hoists. For chain slings, higher grades and worn chain take "
            "mechanical/M-6314. It is part of the hosted service."
        ),
    },
    "mechanical/M-6415": {
        "group": "ropes-hoists",
        "slug": "m-6415-wire-rope-thimble",
        "guidance": (
            "Use this for the thimble in the eye of a wire rope. For the breaking force of the rope take "
            "mechanical/M-6409, for slings mechanical/M-6413. It is part of the hosted service."
        ),
    },
    "mechanical/M-1103": {
        "group": "machine-fatigue",
        "slug": "m-1103-quenched-tempered-steels",
        "guidance": (
            "Use this for shafts, bolts and other machined parts of hardened and tempered steel. For "
            "carburised gears take mechanical/M-1116, for strength from a measured hardness "
            "mechanical/M-1102. It is part of the hosted service."
        ),
    },
    "mechanical/M-1104": {
        "group": "machine-fatigue",
        "slug": "m-1104-cast-iron-steel",
        "guidance": (
            "Use this to look up grey, ductile or malleable iron and cast steel. For cast aluminium and "
            "bronze take mechanical/M-1105. It is part of the hosted service."
        ),
    },
    "mechanical/M-1105": {
        "group": "machine-fatigue",
        "slug": "m-1105-cast-aluminium-bronze",
        "guidance": (
            "Use this for sand and gravity die castings of aluminium and for leaded tin bronze. For extruded "
            "bars take mechanical/M-1117, for bearing linings mechanical/M-3316. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-1109": {
        "group": "machine-fatigue",
        "slug": "m-1109-strength-size-factors",
        "featured_case": "M-1109-H1",
        "guidance": (
            "Use this before a strength check of a thick shaft. Data tables give the strength of a thin test "
            "bar, but a thick bar hardens less deeply and is weaker. The factors turn the table value into "
            "the strength of your part. If you measured the hardness on the part itself, leave these factors "
            "out. For parts of cast iron or aluminium choose the rule fkm."
        ),
        "formulas_latex": [
            r"\text{DIN 743: } K_1 = 1 - q \lg\frac{d_{eff}}{d_N}",
            r"K_2 = 1 - 0.2 \, \frac{\lg(d/7.5)}{\lg 20} \ge 0.8",
            r"K_3 = 1 - 0.2 \lg\beta \, \frac{\lg(d/7.5)}{\lg 20}, \quad \beta_d = \beta \, \frac{K_3(d_{BK})}{K_3(d)}",
            r"\text{FKM: } K_1 = \frac{1 - 0.7686 \, a \lg(d_{eff}/7.5)}{1 - 0.7686 \, a \lg(d_N/7.5)}",
            r"\text{grey iron: } K_1 = 1.207 \left(\frac{d_{eff}}{7.5}\right)^{-0.1922}",
            r"\text{cast aluminium: } K_1 = 1.1 \left(\frac{d_{eff}}{7.5}\right)^{-0.2} \ge 0.6",
            r"R_m = K_{1B} R_{mN}, \quad R_e = K_{1S} R_{eN}",
        ],
    },
    "mechanical/M-1116": {
        "group": "machine-fatigue",
        "slug": "m-1116-case-hardening-steels",
        "guidance": (
            "Use this for the core of carburised gears, pins and shafts. For steels hardened right through "
            "take mechanical/M-1103. It is part of the hosted service."
        ),
    },
    "mechanical/M-1117": {
        "group": "machine-fatigue",
        "slug": "m-1117-wrought-aluminium-bars",
        "guidance": (
            "Use this for extruded bars, rods and sections. For castings take mechanical/M-1105. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/M-3112": {
        "group": "rolling-bearings",
        "slug": "m-3112-reference-rating-life",
        "guidance": (
            "Use this when clearance, a tilted shaft or a combined load makes L_10 = (C/P)^p too rough. For "
            "the plain rating life take mechanical/M-3101; for lubrication and cleanliness continue with "
            "mechanical/M-3102. It is part of the hosted service."
        ),
    },
    "mechanical/M-3115": {
        "group": "rolling-bearings",
        "slug": "m-3115-bearing-stiffness-matrix",
        "guidance": (
            "Use this to get the bearing stiffnesses for a shaft or rotor model, for example the supports in "
            "mechanical/M-2108. For the load zone under a radial load alone mechanical/M-3113 is enough. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/M-3116": {
        "group": "rolling-bearings",
        "slug": "m-3116-bearing-minimum-load",
        "featured_case": "M-3116-H1",
        "guidance": (
            "Use this when a bearing runs fast with little load. Then the balls or rollers can slide instead "
            "of roll, and the raceways get smeared. Put in the lowest load of the whole duty, not the usual "
            "one. If the load is too small, press the bearing with a spring, or take a smaller bearing. The "
            "value of the maker of your bearing comes first."
        ),
        "formulas_latex": [
            r"F_{min} = \frac{C_0}{100} \quad \text{(ball bearings, spherical roller bearings)}",
            r"F_{min} = \frac{C_0}{60} \quad \text{(cylindrical, needle, tapered roller bearings)}",
            r"F_{min} = \max\left[\frac{C_0}{100} \left(\frac{n}{N_{max}}\right)^2, \; \frac{C_0}{1000}\right] \quad \text{(thrust ball bearings)}",
            r"F_{min} = \frac{C_0}{1000} \quad \text{(spherical thrust roller bearings)}",
            r"F_C = 0.01 \, C \text{ (radial ball bearings)}, \quad F_C = 0.02 \, C \text{ (radial roller bearings)}",
        ],
    },
    "mechanical/M-3310": {
        "group": "plain-bearings",
        "slug": "m-3310-pad-journal-bearing",
        "guidance": (
            "Use this for bearings with several pads or lobes, tilting or fixed, when stability, stiffness "
            "and damping matter. For a plain round bearing take mechanical/M-3301 and mechanical/M-3309. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/M-3311": {
        "group": "plain-bearings",
        "slug": "m-3311-fixed-pad-thrust",
        "guidance": (
            "Use this for pads that are machined with a taper. For flat pads that tilt on pivots take "
            "mechanical/M-3312. It is part of the hosted service."
        ),
    },
    "mechanical/M-3312": {
        "group": "plain-bearings",
        "slug": "m-3312-tilting-pad-thrust",
        "guidance": (
            "Use this for flat pads on point pivots. For pads that are machined with a taper take "
            "mechanical/M-3311. It is part of the hosted service."
        ),
    },
    "mechanical/M-3402": {
        "group": "plain-bearings",
        "slug": "m-3402-hydrostatic-journal-bearing",
        "guidance": (
            "Use this for journal bearings with recesses and an oil supply under pressure, such as machine "
            "tool spindles. For flat hydrostatic pads take mechanical/M-3401, for bearings without recesses "
            "mechanical/M-3301. It is part of the hosted service."
        ),
    },
    "mechanical/M-4401": {
        "group": "cylindrical-gears",
        "slug": "m-4401-scuffing-flash-temperature",
        "guidance": (
            "Use this to check fast or highly loaded gears for scuffing. For tooth root and flank strength "
            "take mechanical/M-4212 and mechanical/M-4213, for the flash temperature of a single contact "
            "mechanical/M-1419. It is part of the hosted service."
        ),
    },
    "mechanical/M-6315": {
        "group": "chain-drives",
        "slug": "m-6315-conveyor-chain-dimensions",
        "guidance": (
            "Use this for the dimensions of an ISO 1977 conveyor chain and its sprocket. For the pull in the "
            "chain take mechanical/M-6313 first; for roller chains of drives take mechanical/M-6301. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-6409": {
        "group": "ropes-hoists",
        "slug": "m-6409-wire-rope-breaking-force",
        "guidance": (
            "Use this for the breaking force and mass of a rope by its construction, or to select a rope for "
            "a pull and a safety factor. For the safety factor by mechanism group take mechanical/M-6401, "
            "for sheaves and drums mechanical/M-6402. It is part of the hosted service."
        ),
    },
    "mechanical/M-6410": {
        "group": "ropes-hoists",
        "slug": "m-6410-lifting-shank-hook",
        "guidance": (
            "Use this to select a point hook with shank by load and steel grade. For ropes take "
            "mechanical/M-6409, for eyebolts mechanical/M-6411. It is part of the hosted service."
        ),
    },
    "mechanical/M-6411": {
        "group": "ropes-hoists",
        "slug": "m-6411-lifting-eyebolt-capacity",
        "guidance": (
            "Use this for collar eyebolts to IS 4190 with a straight pull, or a pair with sling legs up to "
            "45° from the vertical. For hooks take mechanical/M-6410. It is part of the hosted service."
        ),
    },
    "mechanical/M-8206": {
        "group": "seals",
        "slug": "m-8206-rotary-lip-seal",
        "guidance": (
            "Use this for the standard sizes of rotary shaft lip seals and for the shaft and housing "
            "drawing. For O-rings take mechanical/M-8201, for the friction and heat of a lip seal "
            "mechanical/M-8207. It is part of the hosted service."
        ),
    },
    "mechanical/M-1012": {
        "group": "fits-tolerances",
        "slug": "m-1012-vector-loop-monte-carlo",
        "guidance": (
            "Use this when the dimensions of an assembly lie in a plane at angles to each other, so a "
            "straight tolerance chain is not enough, or when you want the share of assemblies outside the "
            "limits. For dimensions in one line mechanical/M-1010 and mechanical/M-1011 are quicker. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-1310": {
        "group": "machine-fatigue",
        "slug": "m-1310-critical-plane-fatigue",
        "guidance": (
            "Use this when bending, tension and torsion alternate at the same frequency but do not peak "
            "together, for example a shaft with a phase shift between bending and torque. For stresses in "
            "phase mechanical/M-1309 is enough. It is part of the hosted service."
        ),
    },
    "mechanical/M-2108": {
        "group": "shaft-vibration",
        "slug": "m-2108-multi-disk-critical-speeds",
        "guidance": (
            "Use this for a real rotor: steps, bores and tapers, several disks, more than two bearings, soft "
            "bearings or overhung wheels with gyroscopic effect. For one disk on a plain shaft "
            "mechanical/M-2104 is quicker. The bearing stiffness of oil films comes from mechanical/M-3309. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-2302": {
        "group": "shafts",
        "slug": "m-2302-involute-spline-tolerances",
        "guidance": (
            "Use this to pick a standard involute spline and to write its limits for pins or span "
            "measurement on the drawing. For one free size without tolerances mechanical/M-2301 is enough; "
            "the strength is in mechanical/M-2307. It is part of the hosted service."
        ),
    },
    "mechanical/M-2303": {
        "group": "shafts",
        "slug": "m-2303-inch-involute-spline",
        "featured_case": "M-2303-P1",
        "guidance": (
            "Use this to draw or to recognise an inch spline, as on pump shafts, clutches and American "
            "gearboxes. Give the first number of the pitch: 12 for a 12/24 spline. Flat roots suit thin "
            "parts, fillet roots are stronger. Check the flank pressure with M-2307."
        ),
        "formulas_latex": [
            r"D = \frac{N}{P}, \quad D_b = D \cos \varphi, \quad p = \frac{\pi}{P}",
            r"s_v = \frac{0.5 \pi + a}{P}, \quad a = 0 \; (30^{\circ}), \; 0.1 \; (37.5^{\circ}), \; 0.2 \; (45^{\circ})",
            r"D_{ri} = \frac{N + b}{P}, \quad b = 1.35 \text{ (flat root)}, \; 1 \text{ (major fit)}, \; 1.8, 1.6, 1.4 \text{ (fillet root } 30^{\circ}, 37.5^{\circ}, 45^{\circ})",
            r"D_i = \frac{N - c}{P}, \quad c = 1 \; (30^{\circ}), \; 0.8 \; (37.5^{\circ}), \; 0.6 \; (45^{\circ}), \quad D_o = \frac{N + 1}{P}",
            r"D_{re} = \frac{N - e}{P}, \quad e = 1.35 \text{ (flat root)}, \; 1.8 \text{ or } 2 \text{ (fillet root } 30^{\circ}), \; 1.3 \; (37.5^{\circ}), \; 1 \; (45^{\circ})",
            r"c_F = \min \left( \max (0.001 D, \; 0.002), \; 0.010 \right) \text{ in}",
            r"D_{Fi} = D_o + 2 c_F, \quad D_{Fe} = D_i - 2 c_F, \quad h = \frac{D_o - D_i}{2}",
        ],
    },
    "mechanical/M-2313": {
        "group": "shafts",
        "slug": "m-2313-crowned-spline-misalignment",
        "guidance": (
            "Use this for a gear coupling or a crowned spline whose axes are at an angle: it shows how few "
            "teeth carry the load, whether the contact stays on the tooth and which bending moment reaches "
            "the bearings. For an aligned spline mechanical/M-2307 is enough. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-2410": {
        "group": "interference-fits",
        "slug": "m-2410-press-fit-bending-slip",
        "guidance": (
            "Use this when a shrunk or pressed hub carries a bending moment or sits on a bending shaft, to "
            "see whether the joint stays closed at its ends and how much it rubs there. The joint pressure "
            "itself comes from mechanical/M-2401. It is part of the hosted service."
        ),
    },
    "mechanical/M-2502": {
        "group": "shafts",
        "slug": "m-2502-spiral-pin-shear-force",
        "guidance": (
            "Use this to choose a coiled spring pin that holds a hub or lever on a shaft and to get the "
            "tolerance of the hole. For solid pins take mechanical/M-2501, for the pressure in shaft and hub "
            "mechanical/M-2503. It is part of the hosted service."
        ),
    },
    "mechanical/M-2509": {
        "group": "shafts",
        "slug": "m-2509-e-clip-dimensions",
        "guidance": (
            "Use this for the snap-on retaining washer that is pushed sideways into a groove of a pin or "
            "thin shaft. For circlips opened with pliers take mechanical/M-2505, for the general strength of "
            "a groove mechanical/M-2506. It is part of the hosted service."
        ),
    },
    "mechanical/M-2510": {
        "group": "shafts",
        "slug": "m-2510-lock-nut-washer-dimensions",
        "guidance": (
            "Use this when a rolling bearing or a hub is held on a shaft by a slotted nut and a tab washer "
            "and you need the thread, the groove for the inner tab and the room for the nut. The bearing "
            "itself comes from mechanical/M-3002. It is part of the hosted service."
        ),
    },
    "mechanical/M-3012": {
        "group": "rolling-bearings",
        "slug": "m-3012-tapered-roller-bearing-dimensions",
        "guidance": (
            "Use this to turn a dimension series such as 2FB and a bore into the outline of a tapered roller "
            "bearing, with its contact angle and the load factors e and Y that follow from it. Take the load "
            "ratings from the catalogue, then use mechanical/M-3006 for the equivalent load and the life. "
            "For ball bearings and cylindrical roller bearings take mechanical/M-3002. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-3013": {
        "group": "rolling-bearings",
        "slug": "m-3013-thrust-ball-bearing-dimensions",
        "guidance": (
            "Use this to find the outside diameter and the height of a thrust ball bearing with flat seats "
            "from its bore and dimension series. A bearing of the kind 511 has the dimension series 11, one "
            "of the kind 522 has 22. For the load and the speed of the bearing use the catalogue of the "
            "maker. It is part of the hosted service."
        ),
    },
    "mechanical/M-3014": {
        "group": "rolling-bearings",
        "slug": "m-3014-bearing-sleeve-dimensions",
        "guidance": (
            "Use this when a bearing with a tapered bore goes on a plain or stepped shaft and you need the "
            "sleeve, its thread and how far to drive the bearing up. The nut and the lock washer are in "
            "mechanical/M-2510. It is part of the hosted service."
        ),
    },
    "mechanical/M-3015": {
        "group": "rolling-bearings",
        "slug": "m-3015-plummer-block-dimensions",
        "guidance": (
            "Use this to lay out a base for a split bearing housing and to see which preload its two bolts "
            "need when the load does not press straight on the base. The bearing itself comes from "
            "mechanical/M-3002. It is part of the hosted service."
        ),
    },
    "mechanical/M-3309": {
        "group": "plain-bearings",
        "slug": "m-3309-oil-film-stability",
        "guidance": (
            "Use this for a light, fast shaft in plain journal bearings when you need the stiffness and "
            "damping of the oil film, or when a vibration at about half the shaft speed points to oil whirl. "
            "For film thickness, friction and heat take mechanical/M-3303. It is part of the hosted service."
        ),
    },
    "mechanical/M-3315": {
        "group": "plain-bearings",
        "slug": "m-3315-lubrication-groove-dimensions",
        "guidance": (
            "Use this to draw the oil hole and the groove of a bearing bush and to estimate how much oil a "
            "ring groove needs. The load and the flow that the shaft drives come from mechanical/M-3301. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/M-3316": {
        "group": "plain-bearings",
        "slug": "m-3316-bearing-lining-alloys",
        "guidance": (
            "Use this to choose the lining of a thin-walled bearing, to see how hard the shaft must be and "
            "to check a chemical analysis. The standard gives no allowable pressure, so take that from the "
            "maker. It is part of the hosted service."
        ),
    },
    "mechanical/M-3408": {
        "group": "plain-bearings",
        "slug": "m-3408-wrapped-bush-dimensions",
        "guidance": (
            "Use this to choose a rolled plain bearing bush and to see which bore and clearance come out "
            "after it is pressed into the housing. Whether it carries the load at the speed is checked in "
            "mechanical/M-3404. It is part of the hosted service."
        ),
    },
    "mechanical/M-4022": {
        "group": "cylindrical-gears",
        "slug": "m-4022-non-circular-gears",
        "guidance": (
            "Use this when a drive must speed up and slow down once per turn, for example in packaging or "
            "weaving machines, and you want the size, the ratio range and a check that the gears can be cut. "
            "For round gears take mechanical/M-4003. It is part of the hosted service."
        ),
    },
    "mechanical/M-4023": {
        "group": "bevel-worm-gears",
        "slug": "m-4023-face-gear-width-limits",
        "guidance": (
            "Use this at the start of a face gear design to see between which radii the teeth can lie. "
            "Outside they are undercut or run to a point. For bevel gears take mechanical/M-4501. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/M-4024": {
        "group": "cylindrical-gears",
        "slug": "m-4024-circular-arc-gears",
        "featured_case": "M-4024-V1",
        "guidance": (
            "Use this for slow, heavily loaded gears with round teeth, to size them or to check a set that "
            "you have. The hollow flank must be a little rounder than the convex one. If the radii are very "
            "close, the stress falls but the gears need an exact centre distance. For involute gears use "
            "M-4203."
        ),
        "formulas_latex": [
            r"d = \frac{m_n z}{\cos \beta}, \quad a = \frac{d_1 + d_2}{2}",
            r"p_x = \frac{\pi m_n}{\sin \beta}, \quad \varepsilon_\beta = \frac{b}{p_x}, \quad n = k \lfloor \varepsilon_\beta \rfloor",
            r"F_t = \frac{2 T_1}{d_1}, \quad F_n = \frac{K F_t}{n \cos \alpha \cos \beta}",
            r"s = \sin^2 \beta \sin \alpha, \quad q = 1 - \frac{\rho_1}{\rho_2}, \quad N = \frac{d_2}{2} \sin \alpha - \rho_1 \left( q \cos^2 \beta + s \sin \alpha \right)",
            r"\kappa_P = \frac{1}{\rho_1} - \frac{1}{\rho_2} + \frac{q^2 \cos^2 \beta}{N}, \quad \kappa_L = \frac{s}{d_1 / 2 + \rho_1 s} + \frac{s \sin \alpha}{N}, \quad \kappa_M = \frac{q \cos \beta \sin \beta \sin \alpha}{N}",
            r"\frac{1}{R_L}, \frac{1}{R_P} = \frac{\kappa_P + \kappa_L}{2} \mp \sqrt{\left( \frac{\kappa_P - \kappa_L}{2} \right)^2 + \kappa_M^2}",
            r"p_{max} = \frac{6 F_n}{\pi l_a l_b}",
            r"\sin \alpha_e = \sin \alpha - \frac{\Delta a}{\rho_2 - \rho_1}",
        ],
    },
    "mechanical/M-4106": {
        "group": "cylindrical-gears",
        "slug": "m-4106-gear-quality-tolerances",
        "guidance": (
            "Use this when a drawing calls for a gear quality such as 7 or 8 after DIN 3962 and you need the "
            "permitted deviations in micrometres, or when you have an inspection report and want to know "
            "which quality the gear reaches. For the tooth thickness fit and the backlash take "
            "mechanical/M-4109. It is part of the hosted service."
        ),
    },
    "mechanical/M-4108": {
        "group": "cylindrical-gears",
        "slug": "m-4108-gear-blank-tolerances",
        "featured_case": "M-4108-H1",
        "guidance": (
            "Use this when you draw a gear and need tolerances for the bore, the journals and the end faces. "
            "Take the tooth tolerances from M-4104 first. A blank that is cheap to turn well saves money at "
            "the teeth."
        ),
        "formulas_latex": [
            r"\text{two short surfaces:} \quad t_o = \min \left( 0.04 \frac{L}{b} F_\beta, \; 0.1 F_p \right)",
            r"\text{one long surface:} \quad t_z = \min \left( 0.04 \frac{L}{b} F_\beta, \; 0.1 F_p \right)",
            r"t_r = \max \left( 0.15 \frac{L}{b} F_\beta, \; 0.3 F_p \right), \quad \lambda = \frac{L}{b}",
            r"\text{short surface and face:} \quad t_o = 0.06 F_p, \; t_e = 0.06 \frac{D_d}{b} F_\beta, \; t_r = 0.3 F_p, \; t_a = 0.2 \frac{D_d}{b} F_\beta, \; \lambda = \frac{D_d}{b}",
        ],
    },
    "mechanical/M-4109": {
        "group": "cylindrical-gears",
        "slug": "m-4109-gear-fit-backlash",
        "guidance": (
            "Use this when a drawing gives the tooth thickness fit of both gears, for example cd 25, and you "
            "need the smallest and largest backlash of the pair. Choose finer series or a finer quality when "
            "the spread is too large. To go the other way, from a backlash to a span measurement, take "
            "mechanical/M-4014 and mechanical/M-4012. It is part of the hosted service."
        ),
    },
    "mechanical/M-4611": {
        "group": "bevel-worm-gears",
        "slug": "m-4611-crossed-helical-contact",
        "guidance": (
            "Use this after mechanical/M-4610 to see how high the pressure in the point contact of two "
            "crossed helical gears is. Compare it with test values for the material pair, because wear "
            "usually decides. It is part of the hosted service."
        ),
    },
    "mechanical/M-5006": {
        "group": "springs",
        "slug": "m-5006-spring-static-stress",
        "guidance": (
            "Use this for the stress that a statically loaded spring may have: a compression spring when it "
            "is pressed solid, an extension spring at its largest load. For alternating loads take "
            "mechanical/M-5106. It is part of the hosted service."
        ),
    },
    "mechanical/M-5007": {
        "group": "springs",
        "slug": "m-5007-spring-modulus-temperature",
        "featured_case": "M-5007-H1",
        "guidance": (
            "Use this when a spring has to keep its force in the cold or the heat, for example in a gauge, a "
            "valve or a scale. Give the modulus and the coefficient of your wire maker if you have them. The "
            "change is small, about 0.3 % per 10 °C for steel. Loss of force after a long time at heat is a "
            "different effect, so check it too."
        ),
        "formulas_latex": [
            r"G_T = G_0 \, \frac{1 + m T}{1 + m T_0} \quad (T,\ T_0 \text{ in } {}^\circ\text{C})",
            r"R_T = R_0 \, \frac{G_T}{G_0} \left[ 1 + \alpha (T - T_0) \right]",
            r"\Delta R = \frac{R_T}{R_0} - 1, \quad \Delta s = \frac{R_0}{R_T} - 1",
        ],
    },
    "mechanical/M-5008": {
        "group": "springs",
        "slug": "m-5008-spring-relaxation",
        "guidance": (
            "Use this when a spring stays compressed for a long time, above all when it is warm, to see how "
            "much force is left. For the sizing itself start with mechanical/M-5117. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-5106": {
        "group": "springs",
        "slug": "m-5106-spring-fatigue-diagram",
        "guidance": (
            "Use this for springs under alternating load when no test values of the wire are at hand; the "
            "diagrams of the standard are built in. With your own endurance values take mechanical/M-5105. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-5117": {
        "group": "springs",
        "slug": "m-5117-compression-spring-check",
        "guidance": (
            "Use this to check a finished compression spring in one step and to see which check decides. To "
            "find the dimensions first take mechanical/M-5102. It is part of the hosted service."
        ),
    },
    "mechanical/M-7007": {
        "group": "couplings",
        "slug": "m-7007-diaphragm-coupling-stress",
        "guidance": (
            "Use this for the diaphragm of a dry coupling in a turbine, compressor or test rig drive: how "
            "stiff it is and whether it survives torque, speed and misalignment together. The size of a "
            "coupling for a drive comes from mechanical/M-7001. It is part of the hosted service."
        ),
    },
    "mechanical/M-8012": {
        "group": "cams",
        "slug": "m-8012-globoidal-indexing-cam",
        "guidance": (
            "Use this to size an indexing drive with a globoidal cam: it shows whether the pressure angle is "
            "acceptable, how thick the rollers may be and how hard they press. For a barrel cam take "
            "mechanical/M-8010. It is part of the hosted service."
        ),
    },
    "mechanical/M-1001": {
        "group": "fits-tolerances",
        "slug": "m-1001-standard-tolerance-it-grade",
        "guidance": (
            "Use this to turn an IT grade into micrometres, or to see which grade a drawing tolerance asks "
            "for. For a full class such as H7 take mechanical/M-1002. It is part of the hosted service."
        ),
    },
    "mechanical/M-1002": {
        "group": "fits-tolerances",
        "slug": "m-1002-hole-shaft-limit-deviations",
        "guidance": (
            "Use this for the limits of one hole or one shaft, for example H7 or g6. Run it twice and pass "
            "the four deviations to mechanical/M-1003 for the clearance or interference of the fit. The "
            "letter is always given in small letters; the feature says whether it is a hole. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/M-1007": {
        "group": "fits-tolerances",
        "slug": "m-1007-general-tolerances-iso-2768",
        "guidance": (
            "Use this when a drawing only says ISO 2768-m or a similar note and a dimension has no "
            "tolerance. Class m is the usual one for machined parts. If the part has to fit with another, "
            "state a tolerance of its own instead. It is part of the hosted service."
        ),
    },
    "mechanical/M-1008": {
        "group": "fits-tolerances",
        "slug": "m-1008-general-geometrical-tolerances",
        "guidance": (
            "Use this to read an older drawing with a note such as ISO 2768-mK. ISO has withdrawn this part, "
            "so state flatness, squareness and run-out yourself on a new drawing. For lengths and angles "
            "take mechanical/M-1007. It is part of the hosted service."
        ),
    },
    "mechanical/M-1207": {
        "group": "shafts",
        "slug": "m-1207-relief-groove",
        "guidance": (
            "Use this where a shaft step is ground and the wheel needs room at the corner. Take type E when "
            "only the shaft surface is ground, type F when the face is ground as well, and the larger radius "
            "when the step carries a changing load. For the notch factors take mechanical/M-1202 and "
            "mechanical/M-1208. It is part of the hosted service."
        ),
    },
    "mechanical/M-2019": {
        "group": "shafts",
        "slug": "m-2019-centre-hole",
        "guidance": (
            "Use this to draw the centre hole of a shaft that is turned or ground between centres. Take type "
            "B when the part is ground later or taken up again for repair, because its outer cone protects "
            "the seat. A heavy cut needs a larger hole than the mass alone asks for, so look at the mean "
            "pressure. It is part of the hosted service."
        ),
    },
    "mechanical/M-2201": {
        "group": "shafts",
        "slug": "m-2201-parallel-key-dimensions",
        "guidance": (
            "Use this first when a hub is to sit on a shaft with a key: it gives the section, both groove "
            "depths and the tolerances for the drawing. Then check with mechanical/M-2205 whether the key "
            "carries the torque; if not, take a longer hub or two keys. It is part of the hosted service."
        ),
    },
    "mechanical/M-2203": {
        "group": "shafts",
        "slug": "m-2203-woodruff-key-dimensions",
        "guidance": (
            "Use this for a small shaft or a tapered shaft end with a Woodruff key. The key turns in its "
            "groove and cannot tilt, but the groove is deep. If the pressure is too high, take a parallel "
            "key from mechanical/M-2201 instead of a larger Woodruff key. It is part of the hosted service."
        ),
    },
    "mechanical/M-2304": {
        "group": "shafts",
        "slug": "m-2304-straight-sided-spline-dimensions",
        "guidance": (
            "Use this to draw a straight-sided spline and its hub. Take the light series for a fixed hub, "
            "the medium series for a hub that slides without load. Then check the pressure with "
            "mechanical/M-2307. For a new design an involute spline from mechanical/M-2301 often carries "
            "more. It is part of the hosted service."
        ),
    },
    "mechanical/M-2305": {
        "group": "shafts",
        "slug": "m-2305-serration-dimensions",
        "guidance": (
            "Use this for lever shafts and torsion bars, where many fine teeth let the hub be set in small "
            "steps. A serration centres on its flanks and does not slide. For a sliding hub take "
            "mechanical/M-2304. It is part of the hosted service."
        ),
    },
    "mechanical/M-2501": {
        "group": "shafts",
        "slug": "m-2501-dowel-taper-pin-dimensions",
        "guidance": (
            "Use this to choose a locating pin and to write its size on the drawing. A parallel pin m6 sits "
            "tight in a reamed hole H7. A taper pin can be taken out and put back many times, but both parts "
            "must be reamed together. For the load of a pin through a shaft take mechanical/M-2503. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-2505": {
        "group": "shafts",
        "slug": "m-2505-circlip-groove-dimensions",
        "guidance": (
            "Use this to choose a circlip and draw its groove. A rounded or chamfered part, such as a "
            "bearing ring, lowers the load of the ring a lot, so give the chamfer. A sharp-edged washer "
            "between them brings the load back. For a ring that is not in the table take mechanical/M-2506. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-3002": {
        "group": "rolling-bearings",
        "slug": "m-3002-radial-bearing-dimensions",
        "guidance": (
            "Use this to turn a dimension series and a bore into outside diameter and width, or to compare "
            "how much room the series take. A deep groove ball bearing of the kind 62 has the dimension "
            "series 02, one of the kind 63 has 03. For the tolerances of the same sizes take "
            "mechanical/M-3009. It is part of the hosted service."
        ),
    },
    "mechanical/M-3008": {
        "group": "rolling-bearings",
        "slug": "m-3008-bearing-clearance-groups",
        "guidance": (
            "Use this to see how much clearance C3 or another group really means for your bore. A tight fit "
            "and a warm inner ring take clearance away: find that loss with mechanical/M-3212 and give it "
            "here. A small positive clearance should remain in a ball bearing. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-3009": {
        "group": "rolling-bearings",
        "slug": "m-3009-bearing-tolerance-classes",
        "guidance": (
            "Use this for the limits of a bearing when you choose the shaft and the housing, or when you "
            "compare classes for a spindle. Give the diameter series of a radial bearing as well; the "
            "roundness limits depend on it. Combine the bore limits with the shaft tolerance from "
            "mechanical/M-1002 to get the fit. It is part of the hosted service."
        ),
    },
    "mechanical/M-3213": {
        "group": "rolling-bearings",
        "slug": "m-3213-bearing-seat-fillet",
        "guidance": (
            "Use this when you draw the shoulder next to a rolling bearing. The fillet must be smaller than "
            "the least chamfer of the ring, and the shoulder must be higher than the largest chamfer. If the "
            "shaft needs a larger radius for its strength, put a spacer ring between or use a relief groove "
            "from mechanical/M-1207. It is part of the hosted service."
        ),
    },
    "mechanical/M-4208": {
        "group": "cylindrical-gears",
        "slug": "m-4208-gear-dynamic-factor",
        "guidance": (
            "Use this first of the load factors: K_v enters the face load factor, the transverse factor and "
            "both strength checks. A resonance ratio near 1 means another number of teeth or another speed. "
            "For the American method take mechanical/M-4305. It is part of the hosted service."
        ),
    },
    "mechanical/M-4209": {
        "group": "cylindrical-gears",
        "slug": "m-4209-face-load-factor",
        "guidance": (
            "Use this when the shaft layout and the accuracy of the teeth are known. It often decides more "
            "about the life of a gear pair than the material. If the factor is above 1.5, move the bearings "
            "closer, use a thicker shaft, or correct the helix. The mesh stiffness comes from "
            "mechanical/M-4211. It is part of the hosted service."
        ),
    },
    "mechanical/M-4210": {
        "group": "cylindrical-gears",
        "slug": "m-4210-transverse-load-factor",
        "guidance": (
            "Use this after mechanical/M-4208 and mechanical/M-4209 and before the strength checks. For "
            "accurate gears under full load the factor is 1; it grows with coarse teeth and light load. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/M-4211": {
        "group": "cylindrical-gears",
        "slug": "m-4211-mesh-stiffness",
        "guidance": (
            "Use this for the load factors of a gear rating, or as the spring of the mesh in a torsional "
            "vibration model. Around 14 N/(mm·µm) for one tooth pair and 20 for the mesh is usual for steel "
            "spur gears. It is part of the hosted service."
        ),
    },
    "mechanical/M-4212": {
        "group": "cylindrical-gears",
        "slug": "m-4212-gear-contact-rating",
        "guidance": (
            "Use this to check the flanks of a designed gear pair for lasting operation. It needs the load "
            "factors from mechanical/M-4208 to mechanical/M-4210. For a first size take mechanical/M-4204, "
            "for the bare stress mechanical/M-4203. Always check the tooth root with mechanical/M-4213 too. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-4213": {
        "group": "cylindrical-gears",
        "slug": "m-4213-gear-bending-rating",
        "guidance": (
            "Use this to check the teeth of a designed gear pair against breaking off. A larger module "
            "raises this safety, while the flank safety of mechanical/M-4212 depends on the centre distance. "
            "For a first estimate take mechanical/M-4202, for the American method mechanical/M-4309. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-4214": {
        "group": "cylindrical-gears",
        "slug": "m-4214-tooth-form-factor",
        "guidance": (
            "Use this to compare racks, profile shifts and numbers of teeth by the stress in the tooth root, "
            "or to check the factors of another program. The product Y_F·Y_S decides; the full check is "
            "mechanical/M-4213. It is part of the hosted service."
        ),
    },
    "mechanical/M-4301": {
        "group": "cylindrical-gears",
        "slug": "m-4301-agma-contact-stress",
        "featured_case": "M-4301-P1",
        "guidance": (
            "Use this for the pressure between the teeth of two spur or helical gears by the AGMA method "
            "taught in textbooks. Get the dynamic and load distribution factors and the allowable stresses "
            "from the linked calculations first. A safety below 1 means that pits will form on the flanks. "
            "Wider or larger gears help, and so does a harder steel."
        ),
        "formulas_latex": [
            r"d_P = \frac{m_n z_P}{\cos\psi}, \quad V = \frac{\pi d_P n_P}{60000}, \quad W_t = \frac{P}{V}",
            r"\sigma_c = C_p \sqrt{\frac{W_t K_o K_v K_s K_m C_f}{d_P F I}}",
            r"I = \frac{\cos\varphi_t \sin\varphi_t}{2 m_N} \cdot \frac{m_G}{m_G + 1}, \quad \tan\varphi_t = \frac{\tan\varphi_n}{\cos\psi}, \quad m_G = \frac{z_G}{z_P}",
            r"\text{spur: } m_N = 1; \quad \text{helical: } m_N = \frac{\pi m_n \cos\varphi_n}{0.95 Z}",
            r"Z = \sqrt{(r_P + a)^2 - r_{bP}^2} + \sqrt{(r_G + a)^2 - r_{bG}^2} - (r_P + r_G) \sin\varphi_t",
            r"m_F = \frac{F \sin\psi}{\pi m_n}",
            r"S_H = \frac{\sigma_a}{\sigma_c}, \quad S = \min(S_{HP}^2, S_{HG}^2), \quad W_{all} = S W_t, \quad P_{all} = S P",
        ],
    },
    "mechanical/M-4302": {
        "group": "cylindrical-gears",
        "slug": "m-4302-agma-bending-stress",
        "featured_case": "M-4302-P1",
        "guidance": (
            "Use this for the stress at the foot of the teeth of two spur or helical gears by the AGMA method "
            "taught in textbooks. Read the geometry factors from the charts, and take the load factors and "
            "the allowable stresses from the linked calculations. A safety below 1 means that teeth can break "
            "off. A larger module helps most; more width or a stronger steel helps too."
        ),
        "formulas_latex": [
            r"m_t = \frac{m_n}{\cos\psi}, \quad d_P = m_t z_P, \quad V = \frac{\pi d_P n_P}{60000}, \quad W_t = \frac{P}{V}",
            r"W^* = W_t K_o K_v K_s K_m",
            r"\sigma_P = \frac{W^* K_{BP}}{F m_t J_P c_P}, \quad \sigma_G = \frac{W^* K_{BG}}{F m_t J_G c_G}",
            r"S_{FP} = \frac{\sigma_{aP}}{\sigma_P}, \quad S_{FG} = \frac{\sigma_{aG}}{\sigma_G}",
            r"W_{all} = \min(S_{FP}, S_{FG}) W_t, \quad P_{all} = \min(S_{FP}, S_{FG}) P",
        ],
    },
    "mechanical/M-5002": {
        "group": "springs",
        "slug": "m-5002-oil-tempered-wire",
        "guidance": (
            "Use this for the strength of oil hardened and tempered spring wire. Take the VD grades for "
            "valve springs with many millions of strokes, TD for a medium number and FD for static load. For "
            "patented cold drawn wire take mechanical/M-5001, for stainless wire mechanical/M-5003. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-5003": {
        "group": "springs",
        "slug": "m-5003-stainless-spring-wire",
        "guidance": (
            "Use this for springs in wet, corrosive or clean surroundings. Grade 1 is the common choice, "
            "grade 3 resists chlorides better but is weaker. Tempering after coiling raises the strength and "
            "the modulus, so give the state in which the spring works. It is part of the hosted service."
        ),
    },
    "mechanical/M-5111": {
        "group": "springs",
        "slug": "m-5111-compression-spring-tolerance",
        "guidance": (
            "Use this to write the tolerances on the drawing of a cold coiled compression spring, or to see "
            "how much the force of a bought spring can scatter. The normal grade is enough for most "
            "machines. Ask for the close grade only where the force matters, and leave the maker the free "
            "length or the number of coils to adjust. It is part of the hosted service."
        ),
    },
    "mechanical/M-5205": {
        "group": "springs",
        "slug": "m-5205-extension-spring-tolerance",
        "guidance": (
            "Use this to write the tolerances on the drawing of a cold coiled extension spring. The angle "
            "between the hooks scatters a lot on a long spring, so state it only where the hooks must line "
            "up. For the force and stress of the spring take mechanical/M-5201. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-5402": {
        "group": "springs",
        "slug": "m-5402-standard-disc-spring-series",
        "guidance": (
            "Use this to pick a disc spring that can be bought. Series A gives the most load on a small "
            "diameter, series C the most travel. Then build the stack with mechanical/M-5401. Keep the "
            "deflection below three quarters of the cone height, and preload the stack a little so that no "
            "cracks start at the upper edge. It is part of the hosted service."
        ),
    },
    "mechanical/M-6101": {
        "group": "belt-drives",
        "slug": "m-6101-v-belt-pulley-grooves",
        "guidance": (
            "Use this to draw a V-belt pulley once the belt section and the diameter are known. The groove "
            "angle is smaller than the belt angle, because the belt gets wider at the inside when it bends. "
            "For the number of belts take mechanical/M-6103, for the tension mechanical/M-6104. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/M-6102": {
        "group": "belt-drives",
        "slug": "m-6102-v-belt-rating",
        "guidance": (
            "Use this for the power that one classical V-belt carries. Give the belt length as well when you "
            "know it, because a short belt or a small arc of contact carries less. The count of belts with "
            "the service factor is mechanical/M-6103. For a new drive also look at narrow belts in "
            "mechanical/M-6106, which need less width. It is part of the hosted service."
        ),
    },
    "mechanical/M-6106": {
        "group": "belt-drives",
        "slug": "m-6106-narrow-v-belt-drive",
        "guidance": (
            "Use this to choose a drive with narrow V-belts from the power, the speed and the two pulleys. "
            "Try a larger small pulley first when many belts come out. Three to six belts are a good drive. "
            "For the pulley grooves take mechanical/M-6101 and for the belt tension mechanical/M-6104. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-6107": {
        "group": "belt-drives",
        "slug": "m-6107-ribbed-belt-drive",
        "featured_case": "M-6107-P1",
        "guidance": (
            "Use this after you have chosen the profile and the pulleys. Look up the power of one rib in the "
            "table of your belt maker, with the small pulley, its speed and the speed ratio. The result is "
            "the number of ribs, the tension to set and the load on the bearings. If the belt gets wider than "
            "the small pulley, take a larger pulley."
        ),
        "formulas_latex": [
            r"z = \frac{P c_2}{P_N c_1 c_3}",
            r"c_1 = 1 \text{ at } 180^\circ, \ 0.98 \text{ at } 150^\circ, \ 0.93 \text{ at } 119^\circ, \ 0.80 \text{ at } 77^\circ",
            r"c_3 = 1 + 2.4 \left[ \left( \frac{L_b}{L_0} \right)^{0.09} - 1 \right]",
            r"v = \frac{\pi (d_k + 2 h_b) n_k}{60000}",
            r"T = \frac{500 (2.03 - c_1) P c_2}{c_1 z v} + k v^2",
            r"S_a = 2 T z \sin\frac{\beta}{2}, \quad T_1 = 1.3 \, T",
        ],
    },
    "mechanical/M-6201": {
        "group": "belt-drives",
        "slug": "m-6201-synchronous-belt-dimensions",
        "guidance": (
            "Use this to read a code such as 420 L 050, or to find the standard belt next to the length that "
            "you need. The length between two pulleys comes from mechanical/M-6202, the width for the power "
            "from mechanical/M-6203. For the pulley take mechanical/M-6205. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/M-6205": {
        "group": "belt-drives",
        "slug": "m-6205-synchronous-pulley-dimensions",
        "guidance": (
            "Use this for the drawing of a synchronous belt pulley. Put flanges at least on the small "
            "pulley, so the belt cannot run off. Take more teeth than the least number where there is room, "
            "because the belt then bends less. The belt itself is in mechanical/M-6201. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/M-6301": {
        "group": "chain-drives",
        "slug": "m-6301-roller-chain-dimensions",
        "guidance": (
            "Use this to look up a chain by its number, to draw it or to check its breaking safety. The "
            "breaking load does not tell how much power the chain can transmit. For the wheel take "
            "mechanical/M-6302, for the length mechanical/M-6303 and for the forces mechanical/M-6307. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/M-8201": {
        "group": "seals",
        "slug": "m-8201-o-ring-size-groove",
        "guidance": (
            "Use this to find an O-ring for a bore or a rod and to draw its groove. Take the thickest ring "
            "that fits, unless the space is short. If no ring fits, change the diameter by a millimetre or "
            "two, that is cheaper than a special ring. Check hot or swelling media with mechanical/M-8204. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/M-8203": {
        "group": "seals",
        "slug": "m-8203-oring-extrusion-gap",
        "featured_case": "M-8203-H1",
        "guidance": (
            "Use this when an O-ring has to hold more than about 50 bar, or when the gap between the parts is "
            "large. Give the widest gap that the tolerances allow. If a back-up ring is needed, put it on the "
            "side away from the pressure. For pressure from both sides, put one on each side."
        ),
        "formulas_latex": [
            r"p_e(S) = 99,\ 54,\ 28,\ 13 \text{ bar (70 Shore A)} \text{ at } S = 0.10,\ 0.25,\ 0.41,\ 0.51 \text{ mm}",
            r"p_e \to p_e(2S), \quad S_p \to \frac{S_p}{2} \text{ (silicone)}",
            r"S_t = 0.10,\ 0.13,\ 0.15,\ 0.18,\ 0.25 \text{ mm for } d_2 \le 2,\ 3,\ 4,\ 6 \text{ mm and above}",
            r"n = 0 \text{ for } p \le \min(p_e,\ p_0), \quad p_0 = 70 \text{ bar (static)},\ 50 \text{ bar (moving)}",
            r"b_1 = b + n s",
        ],
    },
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
    "mechanical/M-1013": {
        "group": "fits-tolerances",
        "slug": "m-1013-process-capability",
        "featured_case": "M-1013-V1",
        "guidance": (
            "Use this to judge whether a machine can hold a tolerance. C_p shows what the process could reach "
            "with a centred mean, and C_pk what it reaches now. If C_p is good and C_pk is not, move the "
            "mean; if both are poor, the scatter has to go down. Values of 1.33 or 1.67 are common demands."
        ),
        "formulas_latex": [
            r"C_p = \frac{U - L}{6 \sigma}",
            r"C_U = \frac{U - m}{3 \sigma}, \quad C_L = \frac{m - L}{3 \sigma}, \quad C_{pk} = \min(C_U, C_L)",
            r"ppm_U = 10^6 \, \Phi(-3 C_U), \quad ppm_L = 10^6 \, \Phi(-3 C_L)",
            r"ppm = ppm_U + ppm_L, \quad Y = 1 - \frac{ppm}{10^6}",
            r"ppm_0 = 2 \cdot 10^6 \, \Phi(-3 C_p)",
            r"\sigma_{req} = \sigma \frac{C_{pk}}{C_{req}}, \quad e = m - \frac{U + L}{2}",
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
    "mechanical/M-1015": {
        "group": "fits-tolerances",
        "slug": "m-1015-material-condition",
        "featured_case": "M-1015-V1",
        "guidance": (
            "Use this when a drawing shows M or L in a circle behind a position or straightness tolerance. "
            "With M, a hole larger than its smallest size may lie further off, because the screw still goes "
            "in. The bonus is worth money: parts pass that a plain tolerance would reject. A gauge pin of the "
            "size d_V checks M directly."
        ),
        "formulas_latex": [
            r"\text{hole: } d_M = d_l, \; d_L = d_u; \quad \text{shaft: } d_M = d_u, \; d_L = d_l",
            r"\text{M: } B = |d_a - d_M|; \quad \text{L: } B = |d_a - d_L|; \quad \text{none: } B = 0",
            r"t_z = T + B, \quad T_{max} = T + d_u - d_l, \quad \Delta t = t_z - t_a",
            r"\text{M, hole: } d_V = d_M - T, \quad d_R = d_L + T_{max}",
            r"\text{M, shaft: } d_V = d_M + T, \quad d_R = d_L - T_{max}",
            r"\text{L, hole: } d_V = d_M - T_{max}, \quad d_R = d_L + T",
            r"\text{L, shaft: } d_V = d_M + T_{max}, \quad d_R = d_L - T",
        ],
    },
    "mechanical/M-1016": {
        "group": "fits-tolerances",
        "slug": "m-1016-position-tolerance",
        "featured_case": "M-1016-V1",
        "guidance": (
            "Use this when a drawing needs a position tolerance for a bolt pattern, or when you choose the "
            "clearance hole. Through holes may each use the whole clearance; with tapped holes the two parts "
            "have to share it. A plus-minus tolerance in x and y wastes room, because the corners of its "
            "square lie outside the round zone."
        ),
        "formulas_latex": [
            r"\text{floating: } T_{max} = H - F, \quad H_{req} = F + T",
            r"\text{fixed: } T_{max} = \frac{H - F}{2} \text{ or } H - F - T_2, \quad H_{req} = F + T + T_2",
            r"s = H - H_{req}, \quad H_v = H - T, \quad t_{xy} = \frac{T}{2 \sqrt{2}}",
            r"P = 2 \sqrt{x^2 + y^2}, \quad B = H_a - H, \quad T_a = T + B, \quad U = \frac{P}{T_a}",
        ],
    },
    "mechanical/M-1017": {
        "group": "fits-tolerances",
        "slug": "m-1017-limit-gauges",
        "featured_case": "M-1017-P1",
        "guidance": (
            "Use this to order or to check the gauges for a hole or a shaft. The GO gauge must pass, the NO "
            "GO gauge must not. A new GO gauge lies a little inside the tolerance, so that it can wear for a "
            "while. That costs the workshop part of the tolerance, and the result shows how much. If too "
            "little is left, measure the parts instead."
        ),
        "formulas_latex": [
            r"\text{hole: } GO = K + z, \quad GO_w = K - y + \alpha, \quad NG = G - \alpha",
            r"\text{shaft: } GO = G - z, \quad GO_w = G + y - \alpha, \quad NG = K + \alpha",
            r"GO_{min}, GO_{max} = GO \mp \frac{H}{2}, \quad NG_{min}, NG_{max} = NG \mp \frac{H}{2}",
            r"T_1 = |NG - GO| - H, \quad T_2 = |NG - GO_w| + \frac{H}{2}, \quad q = \frac{T_1}{G - K}",
        ],
    },
    "mechanical/M-1018": {
        "group": "fits-tolerances",
        "slug": "m-1018-cone-taper",
        "featured_case": "M-1018-V1",
        "guidance": (
            "Use this to set a lathe, to check a cone with a gauge or to see how far a hub slides up when it "
            "is pressed on. On a taper of 1:10 the hub moves ten times as far as its diameter grows, so a "
            "small error in the diameter makes a large one in the length."
        ),
        "formulas_latex": [
            r"C = \frac{D - d}{L} = \frac{1}{x} = 2 \tan \frac{\alpha}{2}, \quad \alpha_h = \frac{\alpha}{2}",
            r"d = D - C L, \quad L_s = \frac{L}{\cos(\alpha / 2)}, \quad V = \frac{\pi L (D^2 + D d + d^2)}{12}",
            r"E_a = \frac{\Delta D}{C}",
            r"g = L \left| 2 \tan \frac{\alpha_2}{2} - 2 \tan \frac{\alpha}{2} \right|, \quad \Delta \alpha = \alpha_2 - \alpha",
        ],
    },
    "mechanical/M-1101": {
        "group": "fits-tolerances",
        "slug": "m-1101-turned-surface-roughness",
        "featured_case": "M-1101-V1",
        "guidance": (
            "Use this to choose a feed for a wanted surface. The round nose of the tool leaves small ridges, "
            "like the thread of a fine screw. Half the feed gives a quarter of the roughness, while a nose "
            "twice as large only halves it. Real surfaces are rougher, most of all at small feeds. The same "
            "shape appears between the passes of a ball end mill."
        ),
        "formulas_latex": [
            r"Rz = r - \sqrt{r^2 - \frac{f^2}{4}} \approx \frac{f^2}{8 r}",
            r"z(x) = r - \sqrt{r^2 - x^2}, \quad z_m = \frac{2}{f} \int_0^{f/2} z \, dx",
            r"Ra = \frac{2}{f} \int_0^{f/2} |z - z_m| \, dx \approx \frac{f^2}{18 \sqrt{3} \, r}",
            r"Rq = \sqrt{\frac{2}{f} \int_0^{f/2} (z - z_m)^2 \, dx} \approx \frac{f^2}{12 \sqrt{5} \, r}",
        ],
    },
    "mechanical/M-1102": {
        "group": "machine-fatigue",
        "slug": "m-1102-strength-from-hardness",
        "featured_case": "M-1102-V1",
        "guidance": (
            "Use this when you can test the hardness of a part but cannot cut a tensile specimen from it. The "
            "scatter between steels is large, so design with the cautious lower values. If you know how much "
            "the steel hardens when stretched, choose that group for a closer estimate. For a new part, order "
            "the steel with a certificate instead."
        ),
        "formulas_latex": [
            r"\text{all steels: } R_m = 3.734 HV - 99.8, \quad R_e = 2.876 HV - 90.7 \text{ (MPa)}",
            r"\text{low: } R_m = 3.150 HV + 10.9, \quad R_e = 2.860 HV + 15.3",
            r"\text{medium: } R_m = 3.800 HV - 99.8, \quad R_e = 2.736 HV - 70.5",
            r"\text{high: } R_m = 4.410 HV - 205.7, \quad R_e = 2.466 HV - 94.8",
            r"R_{m,low} = R_m - 2 \cdot 112 \text{ MPa}, \quad R_{e,low} = R_e - 2 \cdot 102 \text{ MPa}",
        ],
    },
    "mechanical/M-1111": {
        "group": "machine-fatigue",
        "slug": "m-1111-elastic-constants",
        "featured_case": "M-1111-V1",
        "guidance": (
            "Use this when a data sheet gives only two of the elastic constants. For most metals the shear "
            "modulus is a little below 0.4 times E. For rubber use E or G with the bulk modulus, because "
            "Poisson's ratio is so close to 0.5 that a rounded value is useless."
        ),
        "formulas_latex": [
            r"G = \frac{E}{2 (1 + \nu)}, \quad K = \frac{E}{3 (1 - 2 \nu)}",
            r"E, G: \; \nu = \frac{E}{2 G} - 1; \quad E, K: \; \nu = \frac{1}{2} - \frac{E}{6 K}",
            r"G, K: \; \nu = \frac{3 K - 2 G}{2 (3 K + G)}",
            r"\lambda = K - \frac{2 G}{3}, \quad M = K + \frac{4 G}{3}, \quad E_s = \frac{E}{1 - \nu^2}",
            r"c_b = \sqrt{\frac{E}{\rho}}, \quad c_p = \sqrt{\frac{M}{\rho}}, \quad c_s = \sqrt{\frac{G}{\rho}}",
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
    "mechanical/M-1115": {
        "group": "machine-fatigue",
        "slug": "m-1115-stress-strength-reliability",
        "featured_case": "M-1115-V1",
        "guidance": (
            "Use this when a safety factor alone does not say enough: two designs with the same factor can "
            "have very different failure rates if their scatter differs. Take the deviations from tests. "
            "Without tests, 5 to 8 % of the mean is a common guess for the strength of steel."
        ),
        "formulas_latex": [
            r"\text{normal: } \beta = \frac{S - \sigma_m}{\sqrt{s_S^2 + s_{\sigma}^2}}",
            r"\text{lognormal: } \beta = \frac{\ln \left( \frac{S}{\sigma_m} \sqrt{b / a} \right)}{\sqrt{\ln(a b)}}",
            r"a = 1 + \left( \frac{s_S}{S} \right)^2, \quad b = 1 + \left( \frac{s_{\sigma}}{\sigma_m} \right)^2",
            r"R = \Phi(\beta), \quad P_f = 1 - R, \quad n_c = \frac{S}{\sigma_m}",
            r"S_{req} = n_{req} \sigma_m, \quad \beta(n_{req}) = \beta_{req} = \Phi^{-1}(R_{req})",
        ],
    },
    "mechanical/M-1201": {
        "group": "machine-fatigue",
        "slug": "m-1201-shoulder-fillet",
        "featured_case": "M-1201-V1",
        "guidance": (
            "Use this wherever a shaft changes its diameter. The stress bunches up in the fillet, and most "
            "broken shafts start to crack there. A larger radius helps most. A tiny radius can triple the "
            "stress even at a small step. Take the factor to the notch factor calculation next when the load "
            "changes."
        ),
        "formulas_latex": [
            r"K_t, K_b, K_{\tau} = f\left( \frac{r}{d}, \frac{D}{d} \right), \quad 0.01 \le \frac{r}{d} \le 0.5, \; 1.01 \le \frac{D}{d} \le 3",
            r"\sigma_t = \frac{4 F}{\pi d^2}, \quad \sigma_b = \frac{32 M}{\pi d^3}, \quad \tau = \frac{16 T}{\pi d^3}",
            r"\sigma_{tk} = K_t \sigma_t, \quad \sigma_{bk} = K_b \sigma_b, \quad \tau_k = K_{\tau} \tau",
            r"\sigma_v = \sqrt{(|\sigma_{tk}| + \sigma_{bk})^2 + 3 \tau_k^2}, \quad S_F = \frac{R_e}{\sigma_v}",
        ],
    },
    "mechanical/M-1202": {
        "group": "machine-fatigue",
        "slug": "m-1202-shaft-groove",
        "featured_case": "M-1202-V1",
        "guidance": (
            "Use this for grooves with a round bottom, such as run-outs for grinding or thread cutting. A "
            "groove is worse than a shoulder of the same depth and radius, because the force has to squeeze "
            "in and spread out again. Make the radius as large as the groove allows. Grooves for retaining "
            "rings have sharp corners and lie outside this calculation."
        ),
        "formulas_latex": [
            r"K_t, K_b, K_{\tau} = f\left( \frac{r}{d}, \frac{D}{d} \right), \quad 0.01 \le \frac{r}{d} \le 0.5, \; 1.01 \le \frac{D}{d} \le 3",
            r"\sigma_t = \frac{4 F}{\pi d^2}, \quad \sigma_b = \frac{32 M}{\pi d^3}, \quad \tau = \frac{16 T}{\pi d^3}",
            r"\sigma_{tk} = K_t \sigma_t, \quad \sigma_{bk} = K_b \sigma_b, \quad \tau_k = K_{\tau} \tau",
            r"\sigma_v = \sqrt{(|\sigma_{tk}| + \sigma_{bk})^2 + 3 \tau_k^2}, \quad S_F = \frac{R_e}{\sigma_v}",
        ],
    },
    "mechanical/M-1203": {
        "group": "machine-fatigue",
        "slug": "m-1203-shaft-cross-hole",
        "featured_case": "M-1203-H1",
        "guidance": (
            "Use this for a shaft with a pin hole or an oil hole through its axis. The hole makes the section "
            "smaller and raises the stress at its edge up to three times. Give the loads to get the peak "
            "stress. Turn the hole away from the most bent fibre if you can. For changing loads the peak "
            "stress decides whether cracks start."
        ),
        "formulas_latex": [
            r"x = \frac{d_h}{d}, \; K_z = 3 - x, \quad K_b = 3 + 1.4 x - 2.8 \sqrt{x}, \quad K_t = 2.023 - 1.125 \sqrt{x}",
            r"\sigma_z = \frac{F}{\pi d^2/4 - d_h d}",
            r"\sigma_b = \frac{M_b}{\pi d^3/32 - d_h d^2/6}",
            r"\tau_t = \frac{T}{\pi d^3/16 - d_h d^2/6}",
            r"\sigma_{zmax} = K_z \sigma_z, \quad \sigma_{bmax} = K_b \sigma_b, \quad \tau_{max} = K_t \tau_t",
            r"S_F = \frac{R_e}{\sqrt{(\sigma_{zmax} + \sigma_{bmax})^2 + 3 \tau_{max}^2}}",
        ],
    },
    "mechanical/M-1204": {
        "group": "machine-fatigue",
        "slug": "m-1204-plate-hole",
        "featured_case": "M-1204-V1",
        "guidance": (
            "Use this for bolt holes, oil holes and slots in flat parts under pull. The stress at the edge of "
            "a round hole in a wide plate is three times the stress around it. In a narrow bar the metal "
            "beside the hole carries more, so the stress rises again. A slot that lies along the pull does "
            "little harm; one across it does much."
        ),
        "formulas_latex": [
            r"K_{tg} = 1 + \frac{2 d}{l} - \lambda, \quad K_s = \lambda \left( 1 + \frac{2 l}{d} \right) - 1",
            r"l = \sqrt{2 r d}, \quad r_e = \frac{l^2}{2 d}",
            r"K_{tn} = 3 - 3.0008 x + 3.5974 x^2 - 4.0878 x^3 + K_4, \quad x = \frac{d}{w}",
            r"K_4 = 8.9564 x^4 - 11.1325 x^5 + 4.7364 x^6",
            r"K_{tg} = \frac{K_{tn}}{1 - x}, \quad \sigma_n = \frac{\sigma_g}{1 - x}, \quad \sigma_g = \frac{F}{w t}",
            r"\sigma_{max} = K_{tg} \sigma_g, \quad \sigma_s = K_s \sigma_g, \quad S_F = \frac{R_e}{\max(|\sigma_{max}|, |\sigma_s|)}",
        ],
    },
    "mechanical/M-1208": {
        "group": "machine-fatigue",
        "slug": "m-1208-fatigue-notch-factor",
        "featured_case": "M-1208-V1",
        "guidance": (
            "Use this to turn an elastic stress concentration factor into the factor that counts for fatigue. "
            "A sharp notch hurts less than its elastic factor says, because the high stress reaches only a "
            "thin layer. Soft steel forgives small radii, hard steel hardly does. So a harder steel needs a "
            "larger radius, or its strength is lost at the notch."
        ),
        "formulas_latex": [
            r"K_f = 1 + \frac{K_t - 1}{1 + \frac{\pi}{\pi - \omega} \sqrt{A / r}}",
            r"q = \frac{K_f - 1}{K_t - 1}",
            r"A = A(R_m) \text{ from the curve for steel}",
            r"\sigma_{e,n} = \frac{\sigma_e}{K_f}, \quad S_D = \frac{\sigma_{e,n}}{\sigma_a}",
        ],
    },
    "mechanical/M-1209": {
        "group": "machine-fatigue",
        "slug": "m-1209-notch-support-factor",
        "featured_case": "M-1209-H1",
        "guidance": (
            "Use this to turn a stress concentration factor into a fatigue notch factor. At a sharp notch the "
            "stress falls quickly below the surface, so the material around the root helps to carry it. The "
            "sharper the notch and the softer the steel, the larger this help. Take the result into a fatigue "
            "check. Keyways and press fits need measured factors instead."
        ),
        "formulas_latex": [
            r"\text{groove: } G' = \frac{2 (1 + \varphi)}{r}, \quad \text{shoulder: } G' = \frac{2.3 (1 + \varphi)}{r}, \quad \text{hole: } G' = \frac{2.3}{r}",
            r"\text{torsion: groove } G' = \frac{1}{r}, \quad \text{shoulder } G' = \frac{1.15}{r}",
            r"\varphi = \frac{1}{4 \sqrt{t/r} + 2} \; (t \le d/4), \quad \text{otherwise } 0, \quad t = \frac{D - d}{2}",
            r"\text{DIN 743: } n = 1 + \sqrt{G'} \cdot 10^{-(0.33 + R_e/712)}, \quad \text{hard layer: } n = 1 + \sqrt{G'} \cdot 10^{-0.7}",
            r"\text{FKM: } n = 1 + G'^{\,k} \cdot 10^{-(a_G + R/b_G)}, \quad k = \tfrac{1}{2} \; (G' \le 1), \; \tfrac{1}{4} \; (G' > 1)",
            r"\text{FKM, } G' \le 0.1: \; n = 1 + G' \cdot 10^{-(a_G - 0.5 + R/b_G)}",
            r"K_f = \max(K_t/n, 1), \quad q = \frac{K_f - 1}{K_t - 1}",
        ],
    },
    "mechanical/M-1210": {
        "group": "machine-fatigue",
        "slug": "m-1210-roughness-factor",
        "featured_case": "M-1210-H1",
        "guidance": (
            "Use this to see what a rough surface costs in fatigue strength. Grooves left by turning or a "
            "rolled skin act as small notches, and strong steels suffer most. The calculation also tells you "
            "how fine the surface must be to keep a wanted share of the strength. If the loss is large, grind "
            "or roll the surface at the notch before you choose a stronger steel."
        ),
        "formulas_latex": [
            r"\text{DIN 743: } K_{F\sigma} = 1 - 0.22 \lg Rz \left(\lg\frac{R_m}{20} - 1\right), \quad K_{F\tau} = 0.575 K_{F\sigma} + 0.425",
            r"\text{FKM: } K_{F\sigma} = 1 - a_R \lg Rz \lg\frac{2 R_m}{R_{min}}, \quad K_{F\tau} = 1 - f_\tau a_R \lg Rz \lg\frac{2 R_m}{R_{min}}",
            r"K_{\sigma B} = \frac{K_{F\sigma}(Rz)}{K_{F\sigma}(Rz_B)} \le 1, \quad K_{\tau B} = \frac{K_{F\tau}(Rz)}{K_{F\tau}(Rz_B)} \le 1",
            r"\lg Rz_{max} = \frac{1 - K_{req}}{1 - K_{F\sigma}(10 \, \mu\text{m})} \le 3",
            r"\sigma_{WR} = K_{F\sigma} \sigma_W",
        ],
    },
    "mechanical/M-1211": {
        "group": "machine-fatigue",
        "slug": "m-1211-neighbouring-notches",
        "featured_case": "M-1211-H1",
        "guidance": (
            "Use this when two notches lie close together, for example an oil hole next to a shoulder. Below "
            "a distance of twice the larger radius their effects add up; farther apart only the worse one "
            "counts. The product of both factors is an upper bound for a small notch right at the root of a "
            "large one. Moving one notch away is often the cheapest way to a stronger part."
        ),
        "formulas_latex": [
            r"a_{min} = 2 \max(r_1, r_2)",
            r"a \ge a_{min}: \; K = \max(K_1, K_2)",
            r"a < a_{min}: \; K = K_s = 1 + (K_1 - 1) + (K_2 - 1)",
            r"K_p = K_1 K_2, \quad \sigma_{max} = K \sigma_n",
        ],
    },
    "mechanical/M-1212": {
        "group": "machine-fatigue",
        "slug": "m-1212-neuber-notch",
        "featured_case": "M-1212-V1",
        "guidance": (
            "Use this when the stress at a notch is above the yield strength and you need the real stress and "
            "strain there, for example before a strain-life calculation. The metal at the notch yields a "
            "little and hands the load on, so the stress rises less and the strain more than an elastic "
            "calculation says. The load cycle leaves a mean stress behind."
        ),
        "formulas_latex": [
            r"\sigma_e = K_t S, \quad \sigma_{max} \varepsilon_{max} = \frac{\sigma_e^2}{E}",
            r"\varepsilon_{max} = \frac{\sigma_{max}}{E} + \varepsilon_p, \quad \varepsilon_p = \left( \frac{\sigma_{max}}{K} \right)^{1/n}",
            r"K_{\sigma} = \frac{\sigma_{max}}{S}, \quad K_{\varepsilon} = \frac{\varepsilon_{max} E}{S}, \quad K_{\sigma} K_{\varepsilon} = K_t^2",
            r"\Delta \sigma \cdot 2 \varepsilon_a = \frac{(K_t \Delta S)^2}{E}, \quad 2 \varepsilon_a = \frac{\Delta \sigma}{E} + 2 \left( \frac{\Delta \sigma}{2 K} \right)^{1/n}",
            r"\sigma_{min} = \sigma_{max} - \Delta \sigma, \quad \sigma_m = \sigma_{max} - \frac{\Delta \sigma}{2}",
            r"P = \sqrt{\sigma_{max} \varepsilon_a E}",
        ],
    },
    "mechanical/M-1213": {
        "group": "machine-fatigue",
        "slug": "m-1213-curved-beam",
        "featured_case": "M-1213-V1",
        "guidance": (
            "Use this for hooks, C-frames, clamps and links whose radius is less than about ten times the "
            "height of the section. The stress at the inside is clearly higher than a straight beam formula "
            "gives. More width at the inside helps, which is why crane hooks have a trapezoidal section."
        ),
        "formulas_latex": [
            r"M = F l + M_0, \quad l = r_c \text{ if it is not given}",
            r"r_n = \frac{A}{\int (b / r) \, dr}, \quad e = r_c - r_n, \quad r_o = r_i + h",
            r"\sigma_i = \frac{F}{A} + \frac{M (r_n - r_i)}{A e r_i}",
            r"\sigma_o = \frac{F}{A} - \frac{M (r_o - r_n)}{A e r_o}",
            r"\text{circle: } r_n = \frac{r_c + \sqrt{r_c^2 - d^2 / 4}}{2}",
            r"\text{rectangle: } r_n = \frac{h}{\ln(r_o / r_i)}",
            r"\text{trapezoid: } r_n = \frac{A}{(b_i - s r_i) \ln(r_o / r_i) + s h}, \quad s = \frac{b_o - b_i}{h}",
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
    "mechanical/M-1305": {
        "group": "machine-fatigue",
        "slug": "m-1305-strain-life",
        "featured_case": "M-1305-V1",
        "guidance": (
            "Use this for parts that yield a little at a notch in every cycle, with lives up to about 100 000 "
            "cycles. Above that the stress-life method is simpler. Take the local strain at the notch from a "
            "strain gauge, a finite element model or a notch rule."
        ),
        "formulas_latex": [
            r"\varepsilon_a = \frac{\sigma_F - \sigma_m}{E} (2 N)^b + \varepsilon_F (2 N)^c",
            r"\varepsilon_e = \frac{\sigma_F - \sigma_m}{E} (2 N)^b, \quad \varepsilon_p = \varepsilon_F (2 N)^c, \quad \sigma_a = E \varepsilon_e",
            r"N_t = \frac{1}{2} \left( \frac{\varepsilon_F E}{\sigma_F} \right)^{1 / (b - c)}",
            r"n_c = \frac{b}{c}, \quad K_c = \frac{\sigma_F}{\varepsilon_F^{n_c}}, \quad D = \frac{n}{N}",
            r"\text{universal slopes: } 2 \varepsilon_a = 3.5 \frac{R_m}{E} N^{-0.12} + D_f^{0.6} N^{-0.6}",
            r"D_f = \ln \frac{1}{1 - Z}, \quad \sigma_F = 1.75 \cdot 2^{0.12} R_m, \quad \varepsilon_F = 2^{-0.4} D_f^{0.6}",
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
    "mechanical/M-1307": {
        "group": "machine-fatigue",
        "slug": "m-1307-rainflow-counting",
        "featured_case": "M-1307-V2",
        "guidance": (
            "Use this when a measured or calculated stress goes up and down without a pattern. Counting finds "
            "the cycles that the material really feels: small swings ride on large ones, and each closed loop "
            "does its own harm. A few large cycles usually do most of the damage, so check that the history "
            "holds the worst events of the year and not only an ordinary day."
        ),
        "formulas_latex": [
            r"\text{swing } b\text{–}c \text{ is a cycle if } |b - c| \le \min(|a - b|, |c - d|)",
            r"\Delta \sigma_i = |b - c|, \quad \sigma_{mi} = \frac{b + c}{2}, \quad n_i = 1 \text{ or } \tfrac{1}{2} \text{ for an open swing}",
            r"\sigma_{ai} = \max \left( \frac{\Delta \sigma_i}{2} + M \sigma_{mi}, 0 \right), \quad \sigma_{a1} = \max \sigma_{ai}",
            r"n = \sum n_i, \quad n_1 = \sum n_i \left( \frac{\sigma_{ai}}{\sigma_{a1}} \right)^k, \quad \sigma_{eq} = \sigma_{a1} \left( \frac{n_1}{n} \right)^{1/k}",
            r"D = \frac{\sum n_i (\sigma_{ai} / \sigma_A)^k}{N_A}, \quad L = \frac{1}{D}",
        ],
    },
    "mechanical/M-1308": {
        "group": "machine-fatigue",
        "slug": "m-1308-equivalent-load",
        "featured_case": "M-1308-V1",
        "guidance": (
            "Use this to turn a measured or planned load spectrum into one design load, for example for a "
            "gearbox or a bearing. High loads count far more than their share of the time: with an exponent "
            "of 6 a load of 1.4 does as much damage as eight cycles at 1.0. Give loads as a share of the "
            "nominal load."
        ),
        "formulas_latex": [
            r"F_{eq} = \left( \frac{\sum n_i F_i^k}{N_{ref}} \right)^{1/k} \text{ for } F_i \ge F_c",
            r"\text{ramp, } F_j = F_i + \Delta F_i: \quad F_i^k \to \frac{F_j^{k+1} - F_i^{k+1}}{(k + 1) \, \Delta F_i}",
            r"N_{max} = \sum n_i \left( \frac{F_i}{F_{max}} \right)^k",
            r"\lambda = \frac{F_{eq}}{F_{max}}, \quad K_A = \frac{F_{eq}}{F_n}",
        ],
    },
    "mechanical/M-1309": {
        "group": "machine-fatigue",
        "slug": "m-1309-multiaxial-fatigue",
        "featured_case": "M-1309-V1",
        "guidance": (
            "Use this for a point that carries bending, torsion and pressure at the same time, all rising and "
            "falling together. The amplitudes count like an equivalent stress. Of the mean stresses only the "
            "normal ones count: tension shortens the life, compression helps and a steady torque does nothing "
            "until the part yields. Check yielding as well."
        ),
        "formulas_latex": [
            r"\sigma_{va} = \sqrt{\sigma_{xa}^2 + \sigma_{ya}^2 - \sigma_{xa} \sigma_{ya} + 3 \tau_a^2}, \quad J = \sigma_{xm} + \sigma_{ym}",
            r"m = \frac{\sigma_W}{\sigma_A} - 1 \text{ or } m_s",
            r"\sigma_{zul} = \sigma_W - m J, \quad S_a = \frac{\sigma_{zul}}{\sigma_{va}}",
            r"\sigma_{eq} = \sigma_{va} + m J, \quad S = \frac{\sigma_W}{\sigma_{eq}}",
            r"\sigma_v = \sqrt{\sigma_x^2 + \sigma_y^2 - \sigma_x \sigma_y + 3 \tau^2} \text{ at mean} \pm \text{amplitude}, \quad S_F = \frac{R_e}{\sigma_v}",
        ],
    },
    "mechanical/M-1315": {
        "group": "machine-fatigue",
        "slug": "m-1315-life-distribution",
        "featured_case": "M-1315-V1",
        "guidance": (
            "Use this to read a life with a wanted reliability from a handful of tests. Parts that did not "
            "fail count too: enter them as stopped, or the life comes out too low. A shape above 1 means wear "
            "or fatigue, a shape below 1 early failures. For bearings with a known rating see "
            "mechanical/M-3108."
        ),
        "formulas_latex": [
            r"n_i = f_i + g_i, \quad r = \sum f_i, \quad n = \sum n_i",
            r"\text{Weibull: } R(t) = \exp \left[ -(t / \eta)^{\beta} \right]",
            r"\frac{\sum n_i t_i^{\beta} \ln t_i}{\sum n_i t_i^{\beta}} - \frac{1}{\beta} = \frac{1}{r} \sum f_i \ln t_i",
            r"\eta = \left( \frac{\sum n_i t_i^{\beta}}{r} \right)^{1 / \beta}",
            r"t_R = \eta (-\ln R)^{1 / \beta}, \quad t_m = \eta \, \Gamma \left( 1 + \frac{1}{\beta} \right)",
            r"\text{lognormal: } \mu = \frac{\sum f_i \ln t_i}{n}, \quad s = \sqrt{\frac{\sum f_i (\ln t_i - \mu)^2}{n - 1}}",
            r"t_R = \exp \left[ \mu - s \, \Phi^{-1}(R) \right], \quad t_m = \exp \left( \mu + \frac{s^2}{2} \right)",
            r"T_N = \frac{t_{10}}{t_{90}}",
        ],
    },
    "mechanical/M-1319": {
        "group": "machine-fatigue",
        "slug": "m-1319-impact-factor",
        "featured_case": "M-1319-V1",
        "guidance": (
            "Use this for dropped loads, stops and hits when the stiffness of the struck part is known. A "
            "soft part gets a much lower force than a stiff one. Even a load that is put on suddenly without "
            "any fall gives twice its weight. For stops with rubber or springs see mechanical/M-5606."
        ),
        "formulas_latex": [
            r"\delta_0 = \frac{m g}{k}, \quad g = 9.80665 \text{ m/s}^2",
            r"\text{falling: } K_d = 1 + \sqrt{1 + \frac{2 h}{\delta_0 (1 + \alpha)}}",
            r"\text{horizontal: } K_d = \frac{v}{\sqrt{g \delta_0 (1 + \alpha)}}",
            r"\alpha = \xi \frac{m_p}{m}, \quad \eta = \frac{1}{1 + \alpha}",
            r"\xi = \frac{1}{3} \text{ (bar end)}, \; \frac{17}{35} \text{ (beam middle)}, \; \frac{33}{140} \text{ (cantilever end)}",
            r"F_d = K_d m g, \quad \delta_d = K_d \delta_0, \quad \sigma_d = K_d \sigma_s",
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
    "mechanical/M-1405": {
        "group": "contact-lubrication",
        "slug": "m-1405-track-capacity",
        "featured_case": "M-1405-P1",
        "guidance": (
            "Use this when a cam follower or track roller runs on a rail or cam that is softer than the "
            "roller. The catalog gives the track capacity for 40 HRC. If your load needs more, harden the "
            "track or take a larger follower. A crowned ring gains the most from a harder track."
        ),
        "formulas_latex": [
            r"R_m, f_H = \text{table}(H)",
            r"F_a = f_H C_{40}, \quad u_F = \frac{F}{F_a}",
            r"p_0 = \sqrt{\frac{F E^*}{\pi R l}}, \quad R = \frac{D}{2}, \quad E^* = \frac{E}{2 (1 - \nu^2)}",
            r"u_p = \frac{p_0}{R_m}, \quad F_p = F \left( \frac{R_m}{p_0} \right)^2",
        ],
    },
    "mechanical/M-1406": {
        "group": "contact-lubrication",
        "slug": "m-1406-crane-wheel",
        "featured_case": "M-1406-V1",
        "guidance": (
            "Use this to size the wheels of a crane or trolley. Take the largest and the smallest load of the "
            "wheel as the trolley moves. A stronger wheel and a wider rail allow a smaller wheel. Look up the "
            "limiting pressure and the speed factor in the standard, then check the speed factor with the wheel speed in the result. A "
            "driven wheel slips when its drive force is above the traction limit."
        ),
        "formulas_latex": [
            r"P_{mean} = \frac{2 P_{max} + P_{min}}{3}",
            r"w = B - 2 r \text{ flat head}, \quad w = B - \frac{4 r}{3} \text{ convex head}",
            r"D = \max\left(\frac{P_{mean}}{P_L w c_1 c_2},\ \frac{P_{max}}{1.9 P_L w}\right), \quad P \text{ in N}, \; w, D \text{ in mm}",
            r"c_2 = 1.25 \text{ (M1, M2)}, \; 1.12 \text{ (M3, M4)}, \; 1 \text{ (M5)}, \; 0.9 \text{ (M6)}, \; 0.8 \text{ (M7, M8)}",
            r"P_{all} = 1.9 P_L D_w w",
            r"p_0 = \sqrt{\frac{P_{max} E}{2 \pi (1 - \nu^2) (D_w/2) w}}, \quad n = \frac{v}{\pi D_w}",
            r"F_t = \mu P_{min}, \quad \mu = 0.2 \text{ dry}, \; 0.15 \text{ damp}",
        ],
    },
    "mechanical/M-1409": {
        "group": "contact-lubrication",
        "slug": "m-1409-viscosity-index",
        "featured_case": "M-1409-P1",
        "guidance": (
            "Use this to compare how strongly oils thin out when they get warm. A high index means a small "
            "change. Ordinary mineral oils lie near 100, multigrade and synthetic oils well above. Up to 70 "
            "mm²/s at 100 °C you need two numbers from the table of the standard. Above that they follow from "
            "the equations."
        ),
        "formulas_latex": [
            r"Y > 70: \; L = 0.8353 Y^2 + 14.67 Y - 216, \quad H = 0.1684 Y^2 + 11.85 Y - 97",
            r"Y \le 70: \; L, H \text{ from table 1 of the practice}",
            r"U \ge H: \; VI = 100 \frac{L - U}{L - H}",
            r"U < H: \; N = \frac{\lg H - \lg U}{\lg Y}, \quad VI = \frac{10^N - 1}{0.00715} + 100",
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
    "mechanical/M-1416": {
        "group": "contact-lubrication",
        "slug": "m-1416-film-corrections",
        "featured_case": "M-1416-V4",
        "guidance": (
            "Use this after a film thickness from a calculation for cool, plentiful oil. At high speed the "
            "oil warms up before it enters the contact, gets thinner and builds less film. When little oil "
            "lies in front of the contact, the film shrinks again. The flooded distance tells how far ahead "
            "the oil must reach for a full film."
        ),
        "formulas_latex": [
            r"L = \frac{\beta \eta_0 u^2}{K_f}",
            r"C_t = \frac{1 - 13.2 \frac{p_H}{E'} L^{0.42}}{1 + 0.213 \left( 1 + 2.23 A_c^{0.83} \right) L^{0.64}}",
            r"m = \frac{x_i}{b}, \quad m_c = 1 + 3.06 \left[ \left( \frac{R_x}{b} \right)^2 \frac{C_t h_c}{R_x} \right]^{0.58}",
            r"m_m = 1 + 3.34 \left[ \left( \frac{R_x}{b} \right)^2 \frac{C_t h_{min}}{R_x} \right]^{0.56}, \quad m_f = \max(m_c, m_m), \quad x_f = m_f b",
            r"C_{sc} = \left( \frac{m - 1}{m_c - 1} \right)^{0.29} \le 1, \quad C_s = \left( \frac{m - 1}{m_m - 1} \right)^{0.25} \le 1",
            r"h_{c,r} = C_t C_{sc} h_c, \quad h_{min,r} = C_t C_s h_{min}, \quad p = C_t C_s",
        ],
    },
    "mechanical/M-1417": {
        "group": "contact-lubrication",
        "slug": "m-1417-hersey-number",
        "featured_case": "M-1417-V2",
        "guidance": (
            "Use this to judge if a plain bearing runs on a full oil film or rubs. Thick oil, high speed and "
            "low pressure all push it to the safe side, and only their combination counts. Every machine "
            "passes through mixed friction when it starts, stops or turns slowly; if it does so often, choose "
            "a bearing metal that can bear it."
        ),
        "formulas_latex": [
            r"p = \frac{F}{d l}, \quad H = \frac{\eta n}{p}, \quad v = \pi d n \quad (n \text{ in turns per second})",
            r"\mu = 2 \pi^2 H \frac{d}{\Delta d}, \quad T_f = \frac{\mu F d}{2}, \quad P_f = \mu F v",
            r"S = H \left( \frac{d}{\Delta d} \right)^2",
            r"k_H = \frac{H}{H_{tr}}, \quad n_{tr} = \frac{n}{k_H}, \quad F_{tr} = F k_H",
        ],
    },
    "mechanical/M-1418": {
        "group": "contact-lubrication",
        "slug": "m-1418-archard-wear",
        "featured_case": "M-1418-V1",
        "guidance": (
            "Use this for slides, bushes, seals and cam followers when you know a wear rate from a test. The "
            "result is an order of magnitude, not a promise: a drop of oil or a grain of sand changes the "
            "rate many times over. Compare two materials or two sizes rather than trusting one number."
        ),
        "formulas_latex": [
            r"k_0 = k \text{ or } \frac{K}{H}, \quad s_0 = s \text{ or } v t",
            r"V = k_0 F s_0, \quad p = \frac{F}{A}, \quad h = \frac{V}{A} = k_0 p s_0",
            r"s_L = \frac{h_{zul}}{k_0 p}, \quad t_L = \frac{s_L}{v}, \quad h_1 = k_0 p v",
        ],
    },
    "mechanical/M-1419": {
        "group": "contact-lubrication",
        "slug": "m-1419-flash-temperature",
        "featured_case": "M-1419-V1",
        "guidance": (
            "Use this for gear teeth, cams and worm drives that may scuff. The flash lasts less than a "
            "thousandth of a second but can be hotter than the oil film stands. It grows with the sliding "
            "speed and the load, and the friction coefficient decides most of it. Compare two designs with "
            "the same friction rather than trusting one number."
        ),
        "formulas_latex": [
            r"v_s = |v_1 - v_2|, \quad Q = \mu w v_s",
            r"B_1 = \sqrt{k_1 \rho_1 c_1}, \quad B_2 = \sqrt{k_2 \rho_2 c_2}",
            r"\Delta t_f = \frac{X Q}{(B_1 \sqrt{|v_1|} + B_2 \sqrt{|v_2|}) \sqrt{2 b}}, \quad X = 1.112 \text{ (Hertz)}, \; \frac{2}{\sqrt{\pi}} \text{ (even)}",
            r"t_c = t_M + \Delta t_f, \quad q_1 = \frac{B_1 \sqrt{|v_1|}}{B_1 \sqrt{|v_1|} + B_2 \sqrt{|v_2|}}",
            r"S = \frac{t_{lim} - t_M}{\Delta t_f}, \quad Pe = \min \frac{|v| b \rho c}{k}",
        ],
    },
    "mechanical/M-1420": {
        "group": "contact-lubrication",
        "slug": "m-1420-bearing-grease-selection",
        "featured_case": "M-1420-H1",
        "guidance": (
            "Use this when you choose a grease for a rolling bearing or want to check the one you have. First "
            "take the grade from the speed and the temperature. Then look up the base oil in the data sheet "
            "of the grease and see if the viscosity ratio is above 1. For most machines indoors the answer is "
            "grade 2."
        ),
        "formulas_latex": [
            r"DN = d \, n, \quad G = 1, 2, 2 \text{ (cold)}; \ 2, 2, 3 \text{ (normal)}; \ 2, 3, 3 \text{ (hot)}",
            r"\nu_1 = \frac{45000}{n^{0.83} \sqrt{d_m}} \ (n < 1000), \quad \nu_1 = \frac{4500}{\sqrt{n \, d_m}} \ (n \ge 1000), \quad d_m = \frac{d + D}{2}",
            r"\log \log (\nu + 0.7) = A - B \log (T + 273.15), \quad \kappa = \frac{\nu}{\nu_1}",
            r"\log \log (\nu_n + 0.7) = \log \log (\nu_1 + 0.7) + B \log \frac{T + 273.15}{313.15}",
        ],
    },
    "mechanical/M-1421": {
        "group": "contact-lubrication",
        "slug": "m-1421-oil-cooling-flow",
        "featured_case": "M-1421-V1",
        "guidance": (
            "Use this for the pump and the cooler of a gearbox, a bearing or a spindle with circulating oil. "
            "A small temperature rise needs a lot of oil. If the tank turns over in a few minutes the oil has "
            "little time to give off air and dirt."
        ),
        "formulas_latex": [
            r"P_0 = P_V \text{ or } P_1 (1 - \eta), \quad P_Q = P_0 - P_G",
            r"Q_0 = \frac{P_Q}{\rho c \, \Delta t} \quad \text{or} \quad \Delta t_0 = \frac{P_Q}{\rho c Q}",
            r"t_2 = t_1 + \Delta t_0, \quad q = \frac{P_Q}{P_0}",
            r"t_V = \frac{V}{Q_0}, \quad r = \frac{P_0}{\rho c V}",
        ],
    },
    "mechanical/M-1501": {
        "group": "shafts",
        "slug": "m-1501-shaft-section",
        "featured_case": "M-1501-V1",
        "guidance": (
            "Use this for the nominal stress of a shaft end with keyways or flats, or for the weight and "
            "stiffness of a hollow shaft. A normal keyway takes about 10 to 15 % off the section modulus. The "
            "notch effect of the keyway comes on top and is usually larger."
        ),
        "formulas_latex": [
            r"r = \frac{d}{2}, \quad y_0 = r - t; \quad \text{keyway: } a = \frac{b}{2}; \quad \text{flat: } a = \sqrt{r^2 - y_0^2}",
            r"A = \pi (r^2 - r_i^2) - k \int_{-a}^{a} \left( \sqrt{r^2 - x^2} - y_0 \right) dx",
            r"I_x = \frac{\pi}{4} (r^4 - r_i^4) - \frac{k}{3} \int_{-a}^{a} \left[ (r^2 - x^2)^{3/2} - y_0^3 \right] dx - A y_s^2",
            r"I_y = \frac{\pi}{4} (r^4 - r_i^4) - k \int_{-a}^{a} x^2 \left( \sqrt{r^2 - x^2} - y_0 \right) dx",
            r"k = 1: \; y_s = \frac{1}{2 A} \int_{-a}^{a} (r^2 - x^2 - y_0^2) \, dx; \quad k = 2: \; y_s = 0",
            r"Z_x = \frac{I_x}{y_{max}}, \quad Z_y = \frac{I_y}{r}, \quad \sigma_b = \frac{M}{\min(Z_x, Z_y)}",
            r"I_p = I_x + I_y, \quad i = \sqrt{\frac{\min(I_x, I_y)}{A}}, \quad m_L = \rho A",
        ],
    },
    "mechanical/M-1502": {
        "group": "machine-fatigue",
        "slug": "m-1502-bar-torsion",
        "featured_case": "M-1502-V1",
        "guidance": (
            "Use this for square and flat drive bars, hexagonal keys and other solid bars that are not round. "
            "The highest stress lies in the middle of the long side, where the edge is closest to the axis, "
            "and not in the corners. A round bar of the same area is always stiffer."
        ),
        "formulas_latex": [
            r"\tau = \frac{T}{W_t}, \quad \theta_L = \frac{T}{G J}, \quad \theta = \theta_L L, \quad l = \max(a, b), \quad s = \min(a, b)",
            r"\text{rectangle: } J = l s^3 \left[ \frac{1}{3} - \frac{64 s}{\pi^5 l} \sum_n \frac{1}{n^5} \tanh \frac{n \pi l}{2 s} \right]",
            r"\text{rectangle: } W_t = \frac{J}{s} \left[ 1 - \frac{8}{\pi^2} \sum_n \frac{1}{n^2 \cosh(n \pi l / 2 s)} \right]^{-1}, \quad n = 1, 3, 5, \dots",
            r"\text{ellipse: } J = \frac{\pi l^3 s^3}{16 (l^2 + s^2)}, \quad W_t = \frac{\pi l s^2}{16}",
            r"\text{triangle: } J = \frac{\sqrt{3} \, a^4}{80}, \quad W_t = \frac{a^3}{20}",
            r"\text{hexagon: } J = 0.115051 \, a^4, \quad W_t = 0.18767 \, a^3",
        ],
    },
    "mechanical/M-1503": {
        "group": "machine-fatigue",
        "slug": "m-1503-column-buckling",
        "featured_case": "M-1503-V1",
        "guidance": (
            "Use this for push rods, piston rods, screws and struts in machines. Long rods fail by Euler and "
            "only the stiffness counts; a stronger steel does not help. Short rods follow the parabola, where "
            "the yield strength counts. An off-centre load of a few tenths of the radius lowers the load a "
            "lot."
        ),
        "formulas_latex": [
            r"L_e = K L, \quad i = \sqrt{\frac{I}{A}}, \quad \lambda = \frac{L_e}{i}, \quad \lambda_1 = \sqrt{\frac{2 \pi^2 E}{R_e}}",
            r"\lambda \ge \lambda_1: \; \sigma_c = \frac{\pi^2 E}{\lambda^2}",
            r"\lambda < \lambda_1: \; \sigma_c = R_e - \frac{1}{E} \left( \frac{R_e \lambda}{2 \pi} \right)^2",
            r"e = 0: \; F_c = A \sigma_c; \quad e > 0: \; F_c = \min \left( A \sigma_c, \; F \text{ at } \sigma_{max} = R_e \right)",
            r"\sigma_{max} = \frac{F}{A} \left[ 1 + \frac{e d}{2 i^2} \sec \left( \frac{\lambda}{2} \sqrt{\frac{F}{E A}} \right) \right]",
            r"F_{zul} = \frac{F_c}{S}, \quad S_F = \frac{F_c}{F}, \quad F_E = \frac{\pi^2 E I}{L_e^2}",
            r"K = 1 \text{ (pinned)}, \; 0.699 \text{ (fixed and pinned)}, \; 0.5 \text{ (fixed)}, \; 2 \text{ (free end)}",
        ],
    },
    "mechanical/M-1505": {
        "group": "machine-fatigue",
        "slug": "m-1505-circular-plate",
        "featured_case": "M-1505-V1",
        "guidance": (
            "Use this for bearing covers, end plates, pistons and round lids. Screws hold a cover somewhere "
            "between supported and clamped, so look at both. Doubling the thickness cuts the stress to a "
            "quarter and the deflection to an eighth."
        ),
        "formulas_latex": [
            r"a = \frac{d_a}{2}, \quad c = \frac{d_c}{2}, \quad D_p = \frac{E t^3}{12 (1 - \nu^2)}, \quad \lambda = \ln \frac{a}{c}, \quad \psi = \frac{c^2}{a^2}",
            r"\text{supported: } M_0 = \frac{q a^2 (3 + \nu)}{16} + \frac{F}{4 \pi} \left[ (1 + \nu) \lambda + 1 - \frac{(1 - \nu) \psi}{4} \right]",
            r"w_F = \frac{F}{16 \pi D_p} \left[ \frac{3 + \nu}{1 + \nu} a^2 - c^2 \lambda - \frac{7 + 3 \nu}{4 (1 + \nu)} c^2 \right]",
            r"w_0 = \frac{q a^4 (5 + \nu)}{64 D_p (1 + \nu)} + w_F",
            r"\theta_a = \frac{1}{D_p (1 + \nu)} \left[ \frac{q a^3}{8} + \frac{F a}{4 \pi} \left( 1 - \frac{\psi}{2} \right) \right]",
            r"\text{clamped: } M_0 = (1 + \nu) \left[ \frac{q a^2}{16} + \frac{F}{4 \pi} \left( \lambda + \frac{\psi}{4} \right) \right], \; M_a = \frac{q a^2}{8} + \frac{F}{4 \pi} \left( 1 - \frac{\psi}{2} \right)",
            r"\text{clamped: } w_0 = \frac{q a^4}{64 D_p} + \frac{F (4 a^2 - 4 c^2 \lambda - 3 c^2)}{64 \pi D_p}",
            r"\sigma_0 = \frac{6 M_0}{t^2}, \quad \sigma_a = \frac{6 M_a}{t^2}, \quad \sigma_{max} = \max(\sigma_0, \sigma_a), \quad t_{req} = t \sqrt{\frac{\sigma_{max}}{\sigma_{zul}}}",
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
    "mechanical/M-2003": {
        "group": "shafts",
        "slug": "m-2003-shaft-reactions",
        "featured_case": "M-2003-V1",
        "guidance": (
            "Use this as the first step of a shaft design. Put the forces of gears and belts in as they act "
            "on the shaft, with their signs. The result gives the loads for the bearing choice and the moment "
            "for a first diameter. Then check the notches with mechanical/M-2009 and the deflection with "
            "mechanical/M-2101."
        ),
        "formulas_latex": [
            r"R_{By} = -\frac{\sum [F_{yi} (x_i - x_A) + C_{yi}]}{x_B - x_A}",
            r"R_{Ay} = -\sum F_{yi} - R_{By}, \text{ z direction in the same way}",
            r"R_A = \sqrt{R_{Ay}^2 + R_{Az}^2}, \quad R_B = \sqrt{R_{By}^2 + R_{Bz}^2}",
            r"M_y(x) = \sum_{x_i < x} [F_y (x - x_i) - C_{yi}] \text{ for all loads and reactions}",
            r"M = \sqrt{M_y^2 + M_z^2}, \quad M_v = \sqrt{M^2 + \frac{3}{4} T^2}",
            r"d_{req} = \left( \frac{32 M_v}{\pi \sigma_{zul}} \right)^{1/3}",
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
    "mechanical/M-2009": {
        "group": "shafts",
        "slug": "m-2009-shaft-diameter-criteria",
        "featured_case": "M-2009-V1",
        "guidance": (
            "Use this to compare the common design lines for one section of a shaft. Goodman is a good choice "
            "for most steels, Gerber comes closer to tests on ductile steel, and Soderberg is the strictest. "
            "A single section that is already sized with corrected fatigue limits can also be checked with "
            "mechanical/M-2007."
        ),
        "formulas_latex": [
            r"Z = \frac{\pi d^3}{32} \left[ 1 - \left( \frac{d_i}{d} \right)^4 \right]",
            r"\sigma_a = \frac{1}{Z} \sqrt{(K_f M_a)^2 + \frac{3}{4} (K_{fs} T_a)^2}",
            r"\sigma_m = \frac{1}{Z} \sqrt{(K_f M_m)^2 + \frac{3}{4} (K_{fs} T_m)^2}",
            r"\frac{1}{n_G} = \frac{\sigma_a}{\sigma_f} + \frac{\sigma_m}{R_m}, \quad \frac{1}{n_S} = \frac{\sigma_a}{\sigma_f} + \frac{\sigma_m}{R_e}",
            r"\frac{n_P \sigma_a}{\sigma_f} + \left( \frac{n_P \sigma_m}{R_m} \right)^2 = 1",
            r"n_y = \frac{R_e Z}{\sqrt{(M_a + M_m)^2 + \frac{3}{4} (T_a + T_m)^2}}",
            r"d_G = d \left( \frac{S}{n_G} \right)^{1/3}, \text{ the others in the same way}",
            r"d_{req} = \max(\text{diameter of the chosen line}, d_y)",
        ],
    },
    "mechanical/M-2010": {
        "group": "shafts",
        "slug": "m-2010-first-cycle-yield",
        "featured_case": "M-2010-V2",
        "guidance": (
            "Use this next to every fatigue check. A part can be safe for millions of cycles and still bend "
            "for good in the first one, above all under a high steady stress and a small changing one. The "
            "smaller of the two safeties counts. The crossing point tells on which side of the diagram your "
            "part lies."
        ),
        "formulas_latex": [
            r"\sigma_{max} = \sqrt{(\sigma_a + \sigma_m)^2 + 3 (\tau_a + \tau_m)^2}, \quad S_F = \frac{R_e}{\sigma_{max}}",
            r"\sigma_{va} = \sqrt{\sigma_a^2 + 3 \tau_a^2}, \quad \sigma_{vm} = \sqrt{\sigma_m^2 + 3 \tau_m^2}, \quad S_{F,s} = \frac{R_e}{\sigma_{va} + \sigma_{vm}}",
            r"\frac{1}{S_D} = \frac{\sigma_{va}}{\sigma_D} + \frac{\sigma_{vm}}{R_m}",
            r"\sigma_{m,x} = \frac{(R_e - \sigma_D) R_m}{R_m - \sigma_D}, \quad \sigma_{a,x} = R_e - \sigma_{m,x}",
        ],
    },
    "mechanical/M-2011": {
        "group": "shafts",
        "slug": "m-2011-old-asme-shaft-code",
        "featured_case": "M-2011-P1",
        "guidance": (
            "Use this only to follow an old drawing or an old textbook example, or to check a machine that "
            "was designed with the ASME code of 1927. The code was withdrawn in 1954. For a new shaft, use a "
            "fatigue calculation with notch, size and surface."
        ),
        "formulas_latex": [
            r"\tau_p = \min(0.30 \, R_e,\ 0.18 \, R_m) \cdot (0.75 \text{ with a keyway})",
            r"D^3 = \frac{16}{\pi \tau_p (1 - B^4)} \sqrt{(K_s T)^2 + \left[ K_m M + \frac{\alpha F D (1 + B^2)}{8} \right]^2}",
            r"\alpha = \frac{1}{1 - 0.0044 \, L/k} \text{ for } \frac{L}{k} \le 115, \quad \alpha = \frac{R_e (L/k)^2}{C \pi^2 E} \text{ above}",
            r"k = \frac{D \sqrt{1 + B^2}}{4}, \quad C = 1 \text{ (hinged)}, \ 2.25 \text{ (fixed)}",
        ],
    },
    "mechanical/M-2018": {
        "group": "shafts",
        "slug": "m-2018-shaft-end-torque",
        "featured_case": "M-2018-V2",
        "guidance": (
            "Use this for the end of a motor or gearbox shaft that carries a coupling, a pulley or a gear. A "
            "coupling loads the shaft with torque only. A belt or a gear also bends it, so the same shaft may "
            "pass much less torque. If you do not know the bending moment, keep the most careful choice. The "
            "keyway and changing loads need a check of their own."
        ),
        "formulas_latex": [
            r"T_a = 9.80665 \frac{\pi}{4} 10^{-3} d_1^3, \quad T \text{ in N·m}, \; d_1 \text{ in mm}",
            r"T_b = 58.8399 \cdot 10^{-5} d_1^{3.5} \le T_a",
            r"T_c = 27.45862 \cdot 10^{-5} d_1^{3.5} \le T_a",
            r"\tau = \frac{16 T}{\pi d_1^3}",
            r"d_2 = d_1 - \frac{l_2}{20}, \quad d_3 = d_1 - \frac{l_2}{10}",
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
    "mechanical/M-2102": {
        "group": "shafts",
        "slug": "m-2102-shaft-deflection-limits",
        "featured_case": "M-2102-H1",
        "guidance": (
            "Use this after the deflection of a shaft is known, to see if gears and bearings can live with "
            "it. Give the slope at the gears, the slope in the bearings, the change of the centre distance "
            "and the twist, as far as you have them. The limits are rules of thumb. The catalogue of the "
            "bearing maker comes first."
        ),
        "formulas_latex": [
            r"\theta_{g,p} = 5,\ 3,\ 1.5 \text{ or } 1 \text{ mrad}",
            r"\theta_{b,p} = 1,\ 3.5 \ldots 4.7,\ 8.7 \text{ mrad or } \frac{s}{B}",
            r"\Delta a_p = \min\left( 0.02 \, a,\ \frac{h_w}{4} \right), \quad h_w = 2 m",
            r"\varphi_p = 1^\circ \cdot \frac{L}{\max(20 d,\ 3.05 \text{ m})}",
            r"u = \max\left( \frac{\theta_g}{\theta_{g,p}},\ \frac{\theta_b}{\theta_{b,p}},\ \frac{\Delta a}{\Delta a_p},\ \frac{\varphi}{\varphi_p} \right)",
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
    "mechanical/M-2112": {
        "group": "shaft-vibration",
        "slug": "m-2112-balance-tolerance",
        "featured_case": "M-2112-P1",
        "guidance": (
            "Use this to write the balance requirement of a rotor on the drawing, or to judge the report of "
            "the balancing shop. The grade G says how careful to be: G 6.3 fits pumps, fans and motors, G 2.5 "
            "fits turbines and machine tools. The faster the rotor turns, the less unbalance may stay. The "
            "two bearing planes share the total amount by their distance to the centre of mass."
        ),
        "formulas_latex": [
            r"\Omega = \frac{\pi n}{30}, \quad e_{per} = \frac{1000 G}{\Omega}, \quad U_{per} = e_{per} m",
            r"\text{between: } L = L_A + L_B, \; 0.3 \le k \le 0.7",
            r"\text{overhung: } L = |L_A - L_B|, \; 0.3 \le k \le 1.3",
            r"k_A = \frac{L_B}{L}, \quad k_B = \frac{L_A}{L}, \quad U_A = k_A U_{per}, \quad U_B = k_B U_{per}",
            r"F_u = U_{per} \Omega^2, \quad q = \frac{F_u}{m g}, \quad \eta = \max\left(\frac{U_{rA}}{U_A}, \frac{U_{rB}}{U_B}\right), \quad m_u = \frac{U_{per}}{r}",
        ],
    },
    "mechanical/M-2113": {
        "group": "shaft-vibration",
        "slug": "m-2113-two-plane-balancing",
        "featured_case": "M-2113-V1",
        "guidance": (
            "Use this for a crankshaft, a drum or a fan shaft whose heavy spots you know from the drawing. "
            "One balancing mass only stops the rotor from falling to its heavy side; at speed it would still "
            "wobble. Two masses in two planes cancel both the force and the moment. Choose planes far apart "
            "and close to the ends."
        ),
        "formulas_latex": [
            r"\vec{U}_i = m_i r_i \, (\cos \varphi_i, \, \sin \varphi_i)",
            r"\vec{U}_A = -\sum \vec{U}_i \frac{z_B - z_i}{z_B - z_A}, \quad \vec{U}_B = -\sum \vec{U}_i \frac{z_i - z_A}{z_B - z_A}",
            r"m_A = \frac{U_A}{r_A}, \quad m_B = \frac{U_B}{r_B}, \quad U_s = \left| \sum \vec{U}_i \right|",
            r"F_1 = \omega^2 \left| \sum \vec{U}_i \frac{z_2 - z_i}{z_2 - z_1} \right|, \quad F_2 = \omega^2 \left| \sum \vec{U}_i \frac{z_i - z_1}{z_2 - z_1} \right|",
            r"\omega = 2 \pi n, \quad U = \frac{\max(U_A, U_B)}{U_{zul}}",
        ],
    },
    "mechanical/M-2114": {
        "group": "shaft-vibration",
        "slug": "m-2114-shaft-vibration-zones",
        "featured_case": "M-2114-V1",
        "guidance": (
            "Use this to judge the shaft vibration that the probes beside a bearing show. Zone A is normal "
            "for a new machine, and zone B is fine for long running. In zone C plan a repair. In zone D the "
            "machine can be damaged. Watch changes too: a jump of a quarter of the zone B limit needs a look, "
            "even if the value itself is still small."
        ),
        "formulas_latex": [
            r"S_{AB} = \frac{4800}{\sqrt{n}}, \; S_{BC} = \frac{9000}{\sqrt{n}}, \; S_{CD} = \frac{13200}{\sqrt{n}}, \quad n \text{ in r/min}, S \text{ in } \mu \text{m}",
            r"\text{zone } 1: S_{pp} \le S_{AB}, \; 2: S_{pp} \le S_{BC}, \; 3: S_{pp} \le S_{CD}, \; 4: \text{above}",
            r"\Delta S = |S_{pp} - S_0|, \quad \Delta S_{zul} = 0.25 S_{BC}",
            r"S_{al} = S_0 + 0.25 S_{BC}",
        ],
    },
    "mechanical/M-2115": {
        "group": "shafts",
        "slug": "m-2115-shaft-alignment",
        "featured_case": "M-2115-V1",
        "guidance": (
            "Use this to turn dial readings into shims under the feet of a motor or pump. Set the dial to "
            "zero at the top and read it at the bottom. Subtract the sag of the bracket, or a long coupling "
            "looks wrong when it is right. Enter how much each machine grows when it warms up; then the "
            "shafts are in line when it counts."
        ),
        "formulas_latex": [
            r"y_0 = -\frac{R_m - R_s}{2}",
            r"\text{rim and face: } s = -\frac{R_f}{D_f}",
            r"\text{reverse dials: } s = \frac{y_0 - (R_r - R_s) / 2}{a}",
            r"y_1 = y_0 + s l_1, \quad y_2 = y_0 + s l_2",
            r"h_1 = g_0 - g_1 - y_1, \quad h_2 = g_0 - g_2 - y_2",
            r"s_h = s + \frac{g_2 - g_1}{l_2 - l_1}, \quad y_h = y_1 + g_1 - g_0 - s_h l_1",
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
    "mechanical/M-2204": {
        "group": "shafts",
        "slug": "m-2204-tangential-keys",
        "featured_case": "M-2204-V1",
        "guidance": (
            "Use this for large shafts with heavy shocks and changes of direction, such as in rolling mills. "
            "Two pairs of wedges sit tight between shaft and hub, and each pair takes the torque in one "
            "direction. For shafts up to 630 mm read the key height from the table of the standard. The "
            "widths follow from it. For everyday drives a parallel key is cheaper."
        ),
        "formulas_latex": [
            r"\text{large shaft: } t = 0.068 d \text{ rounded down}; \quad \text{severe shocks: } t = 0.1 d",
            r"t_1 = t, \quad b = \sqrt{t (d - t)}",
            r"t_2 = t + 0.3 \; (t \le 10), \; t + 0.4 \; (t \le 45), \; t + 0.5 \text{ above, in mm}",
            r"b_2 = \sqrt{t_2 (d - t_2)}",
            r"l_{k1} = 1.1 l, \quad l_{k2} = 1.15 l",
            r"F = \frac{2 T}{d - t}, \quad p = \frac{F}{(t - s) l}, \quad T_{zul} = T \frac{p_{zul}}{p}",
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
    "mechanical/M-2206": {
        "group": "shafts",
        "slug": "m-2206-parallel-key-din-6892",
        "featured_case": "M-2206-H1",
        "guidance": (
            "Use this to check whether a parallel key is long enough for the torque. The pressure on its "
            "flank must stay below what the weakest of shaft, key and hub can take, often a cast iron hub. "
            "The result gives the torque the key can carry and the length it needs. If the key gets longer "
            "than about one and a half shaft diameters, use two keys, a spline or a press fit."
        ),
        "formulas_latex": [
            r"T = K_A T_n, \quad h' = 0.45 h",
            r"l' = l - b \text{ (both ends round)}, \; l - b/2 \text{ (one)}, \; l \text{ (square)}",
            r"p = \frac{2 T K_\lambda}{d \, h' l' n \varphi}, \quad \varphi = 1 \; (n = 1), \; 0.75 \; (n = 2)",
            r"\text{ductile: } p_{all} = \frac{R_e}{S_F}, \quad \text{brittle: } p_{all} = \frac{R_m}{S_B}",
            r"u = \frac{p}{\min p_{all}}, \quad T_{max} = \frac{T_n}{u}",
            r"l_{req} = l' u + (l - l')",
            r"p_{peak} = \frac{2 T_p K_\lambda}{d \, h' l' n \varphi}, \quad u_{peak} = \frac{p_{peak}}{\min p_{all}}",
        ],
    },
    "mechanical/M-2208": {
        "group": "shafts",
        "slug": "m-2208-woodruff-key",
        "featured_case": "M-2208-V1",
        "guidance": (
            "Use this for small shafts and tapered shaft ends, where a Woodruff key is easy to fit and cannot "
            "tip out. Only a narrow strip of the key stands in the hub, so the pressure there usually "
            "decides. The deep slot costs shaft strength."
        ),
        "formulas_latex": [
            r"S(y) = R^2 \arccos \frac{R - y}{R} - (R - y) \sqrt{y (D - y)}, \quad R = \frac{D}{2}",
            r"A_1 = S(t), \quad A_2 = S(h) - S(t), \quad l = 2 \sqrt{t (D - t)}",
            r"F = \frac{2 T}{d}",
            r"p_1 = \frac{F}{A_1}, \quad p_2 = \frac{F}{A_2}, \quad \tau = \frac{F}{b l}",
            r"u = \max \left( \frac{p_1}{p_W}, \frac{p_2}{p_N}, \frac{\tau}{\tau_{zul}} \right), \quad T_{zul} = \frac{T}{u}",
        ],
    },
    "mechanical/M-2209": {
        "group": "shafts",
        "slug": "m-2209-taper-key",
        "featured_case": "M-2209-V1",
        "guidance": (
            "Use this for gib-head keys and other keys with a slope that are hit in with a hammer or pressed "
            "in. The wedge carries torque by friction and by the shift of the pressure to one edge, and it "
            "holds the hub along the axis too. It pushes the hub off centre, so it suits slow and rough "
            "machines, not fast ones. Watch the pressure at the edge."
        ),
        "formulas_latex": [
            r"N = \frac{F_i}{\tan(\arctan \frac{1}{x} + \arctan \mu) + \mu}",
            r"T_R = N \left( \mu d + \frac{b}{6} \right), \quad T_f = \mu N d, \quad F_a = 2 \mu N",
            r"p = \frac{N}{b l}, \quad p_{max} = 2 p",
            r"F_o = N \left[ \mu - \tan \left( \arctan \frac{1}{x} - \arctan \mu \right) \right]",
            r"\Delta h = \frac{s}{x}; \quad \text{given torque: } N = \frac{S T}{\mu d + b / 6}",
        ],
    },
    "mechanical/M-2210": {
        "group": "shafts",
        "slug": "m-2210-sliding-key",
        "featured_case": "M-2210-V1",
        "guidance": (
            "Use this for gears and couplings that slide along a shaft on a feather key. The torque presses "
            "the hub on the key and on the shaft, and both rub when it is moved. With two keys opposite each "
            "other the shaft side is relieved and the hub moves with half the force. Push near the axis: a "
            "fork far out tilts the hub, and it jams."
        ),
        "formulas_latex": [
            r"F_t = \frac{2 T}{d}, \quad p = \frac{F_t}{z \varphi t l}, \quad \varphi = 1 \text{ for one key}",
            r"\text{one key: } N = F_t; \quad \text{two or more keys: } N = 0",
            r"F_a = \mu_k F_t + \mu_s N, \quad f = \frac{F_a}{F_t}",
            r"p_b = \frac{N}{d l}, \quad p_e = p_b + \frac{6 F_a r_f}{d l^2}",
            r"r_{max} = \frac{l}{2 \mu_s}",
            r"T_{zul} = \frac{T p_{zul}}{p}, \quad l_{req} = \frac{l p}{p_{zul}}",
        ],
    },
    "mechanical/M-2301": {
        "group": "shafts",
        "slug": "m-2301-involute-spline-dimensions",
        "featured_case": "M-2301-P1",
        "guidance": (
            "Use this to find the sizes of a toothed shaft joint from its outer diameter and the tooth size. "
            "The number of teeth follows by itself, because the profile shift may only lie within a narrow "
            "band. Many small teeth weaken the shaft less than a few large ones. Check the pressure on the "
            "flanks next, and use the measurement over pins to inspect the parts."
        ),
        "formulas_latex": [
            r"xm = \frac{d_1 - m z - 1.1 m}{2}, \quad -0.05 m \le xm \le 0.45 m",
            r"z = \left\lceil \frac{d_1}{m} - 2 \right\rceil \text{ if not given}",
            r"d_0 = m z, \quad d_b = d_0 \cos 30^{\circ}",
            r"d_2 = d_1 - 2 m, \quad d_3 = d_1 - 0.2 m, \quad d_4 = d_1 - 2.2 m",
            r"s_0 = \frac{\pi m}{2} + 2 xm \tan 30^{\circ}, \quad h = \frac{d_3 - d_2}{2} = 0.9 m",
        ],
    },
    "mechanical/M-2306": {
        "group": "shafts",
        "slug": "m-2306-spline-over-pins",
        "featured_case": "M-2306-V1",
        "guidance": (
            "Use this to check the teeth of a splined shaft or hub in the workshop with two pins and a "
            "micrometer. Put the pins in opposite spaces; with an odd number of teeth they stand a little "
            "aside, which the formula covers. The pin should touch near the middle of the flank and stand out "
            "beyond the teeth. One hundredth in thickness changes the reading by more than that."
        ),
        "formulas_latex": [
            r"d = m z, \quad d_b = d \cos \alpha, \quad \text{inv} \, \alpha = \tan \alpha - \alpha",
            r"\text{shaft: } \text{inv} \, \alpha_K = \text{inv} \, \alpha + \frac{s}{d} + \frac{D_p}{d_b} - \frac{\pi}{z}, \quad M = d_K k_z + D_p",
            r"\text{hub: } \text{inv} \, \alpha_K = \text{inv} \, \alpha + \frac{s}{d} - \frac{D_p}{d_b}, \quad M = d_K k_z - D_p",
            r"d_K = \frac{d_b}{\cos \alpha_K}, \quad k_z = 1 \text{ for even } z, \; \cos \frac{90^\circ}{z} \text{ for odd } z",
            r"d_c = \sqrt{d_b^2 + (d_b \tan \alpha_K \mp D_p)^2}",
            r"K_m = \frac{k_z \cos \alpha}{\sin \alpha_K}, \quad h_p = \pm \frac{d_K \pm D_p - D_a}{2}",
        ],
    },
    "mechanical/M-2307": {
        "group": "shafts",
        "slug": "m-2307-spline-pressure",
        "featured_case": "M-2307-V1",
        "guidance": (
            "Use this for a first check of a splined shaft with straight or involute teeth. For a joint that "
            "slides under load, as in a gearbox or a cardan shaft, use a far lower allowable pressure than "
            "for a fixed one. Long splines do not help much, because the shaft twists and the first part "
            "takes most of the torque."
        ),
        "formulas_latex": [
            r"h = \frac{d_a - d_i}{2}, \quad d_m = \frac{d_a + d_i}{2}, \quad F = \frac{2 T}{d_m}",
            r"p = \frac{F}{\psi z h l}",
            r"\tau_z = \frac{F}{\psi z s l}",
            r"\tau_t = \frac{16 T}{\pi d_f^3 \left[ 1 - (d_0 / d_f)^4 \right]}",
            r"u_p = \frac{p}{p_{zul}}, \quad u_z = \frac{\tau_z}{\tau_{zul}}, \quad u_t = \frac{\tau_t}{\tau_{zul}}",
            r"l_{req} = l u_p, \quad T_{zul} = \frac{T}{\max(u_p, u_z, u_t)}",
        ],
    },
    "mechanical/M-2311": {
        "group": "shafts",
        "slug": "m-2311-sliding-spline-pressure",
        "featured_case": "M-2311-H1",
        "guidance": (
            "Use this when a splined shaft has to slide or tilt in its hub while it carries torque. The "
            "allowable pressure is far below that of a fixed spline, because the teeth rub. If the pressure "
            "is too high, take a longer or larger spline, or harden both parts."
        ),
        "formulas_latex": [
            r"d = m \, z, \quad h = 0.9 \, m \text{ or } 1.0 \, m",
            r"p = \frac{2 T K_A K_m}{d \, z \, L \, h}",
            r"u = \frac{p}{p_{zul}}, \quad p_{zul} = \text{table}(\text{material}) \, K_w",
            r"T_{max} = \frac{T}{u}, \quad L_{req} = L \, u",
            r"F_a = \frac{2 \mu T}{d \cos \alpha}",
        ],
    },
    "mechanical/M-2312": {
        "group": "shafts",
        "slug": "m-2312-spline-shaft-torsion",
        "featured_case": "M-2312-X1",
        "guidance": (
            "Use this for the free length of a splined shaft, outside the hub. The teeth make the shaft a "
            "little stiffer than its root circle, but the notch at the root of each tooth makes it weaker. "
            "Often the shaft is no stronger than a round one that is thinner than the root. A larger fillet "
            "radius helps most. Take the smallest radius of the drawing, not the usual one. Check the teeth "
            "in the hub with mechanical/M-2307."
        ),
        "formulas_latex": [
            r"\nabla^2 \psi = 0, \quad \psi = \frac{r^2}{2} \text{ on the edge}",
            r"J_t = \int r^2 \, dA - \oint \frac{r^2}{2} \frac{\partial \psi}{\partial n} \, ds",
            r"\frac{\tau}{G \theta'} = r \cos(n, r) - \frac{\partial \psi}{\partial n} \quad \text{on the edge}",
            r"W_t = \frac{J_t}{\max(\tau / (G \theta'))}, \quad \tau_{max} = \frac{T}{W_t}, \quad \theta' = \frac{T}{G J_t}",
            r"d_\tau = \left(\frac{16 W_t}{\pi}\right)^{1/3}, \quad d_J = \left(\frac{32 J_t}{\pi} + d_b^4\right)^{1/4}",
            r"K_{ts} = \frac{\pi (d^4 - d_b^4)}{16 \, d \, W_t}",
        ],
    },
    "mechanical/M-2314": {
        "group": "shafts",
        "slug": "m-2314-polygon-p3g",
        "featured_case": "M-2314-V1",
        "guidance": (
            "Use this for hubs that must sit exactly in the middle and carry shocks without a key. The "
            "profile has no sharp notches, so the shaft is stronger than one with a keyway. It cannot slide "
            "under load: the sides are so flat that the hub would jam. A larger eccentricity lowers the "
            "pressure, but the corners get sharper. Give the hub a thick wall."
        ),
        "formulas_latex": [
            r"R = \frac{d_1}{2}, \quad h(\varphi) = R - e \cos 3 \varphi",
            r"x = h \cos \varphi - h' \sin \varphi, \quad y = h \sin \varphi + h' \cos \varphi",
            r"d_3 = d_1 - 2 e, \quad d_2 = d_1 + 2 e, \quad \rho_{min} = R - 8 e, \quad A = \pi (R^2 - 4 e^2)",
            r"p = p_{max} \sin 3 \varphi \text{ where the sides press}, \quad T = l \int p \, h' \, ds, \quad p_{max} = \frac{4 T}{3 \pi e d_1 l}",
            r"\tau = \frac{T}{W_t}, \quad \sigma_b = \frac{M_b (R + e)}{I}, \quad \sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}",
            r"T_{zul} = \frac{T p_{zul}}{p_{max}}, \quad l_{req} = \frac{l p_{max}}{p_{zul}}, \quad S = \frac{R_e}{\sigma_v}",
        ],
    },
    "mechanical/M-2315": {
        "group": "shafts",
        "slug": "m-2315-polygon-p4c",
        "featured_case": "M-2315-V1",
        "guidance": (
            "Use this for hubs that have to slide on the shaft, also under torque, and for change parts. The "
            "four sides are nearly flat, so the pressure sits near the corners and is high. The more the "
            "corners stand out over the sides, the better the profile carries. For a joint that does not "
            "slide, three sides center better."
        ),
        "formulas_latex": [
            r"R = \frac{d_2}{2} + e, \quad h(\varphi) = R - e \cos 4 \varphi",
            r"x = h \cos \varphi - h' \sin \varphi, \quad y = h \sin \varphi + h' \cos \varphi",
            r"h^2 + h'^2 = \frac{d_1^2}{4} \text{ at the end } \varphi_e \text{ of a side}",
            r"p = p_{max} \frac{h'(\varphi)}{\max(h')} \text{ on one half of every side}, \quad p_{max} = \frac{T \max(h')}{4 l \int_0^{\varphi_e} h'^2 (h + h'') \, d\varphi}",
            r"\tau = \frac{T}{W_t}, \quad \sigma_b = \frac{M_b d_1}{2 I}, \quad \sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}",
            r"T_{zul} = \frac{T p_{zul}}{p_{max}}, \quad l_{req} = \frac{l p_{max}}{p_{zul}}, \quad S = \frac{R_e}{\sigma_v}",
        ],
    },
    "mechanical/M-2316": {
        "group": "shafts",
        "slug": "m-2316-flat-shaft-ends",
        "featured_case": "M-2316-V1",
        "guidance": (
            "Use this for valve stems, crank handles, small motor shafts and tool drives. Only the outer part "
            "of each flat presses, so the pressure falls with the square of the width. A larger profile helps "
            "much more than a longer one. A D shape also pushes the shaft sideways."
        ),
        "formulas_latex": [
            r"\text{square, hexagon: } w = s \tan \frac{\pi}{n}, \; n \text{ flats}",
            r"\text{turned corners and two flats: } w = \sqrt{e^2 - s^2}",
            r"\text{D shape: } w = \sqrt{e^2 - (2 s - e)^2}",
            r"p = \frac{12 T}{n w^2 L}, \quad T_{zul} = \frac{n w^2 L p_{zul}}{12}",
            r"L_{req} = \frac{12 T}{n w^2 p_{zul}}, \quad N_f = \frac{3 T}{n w}, \quad F_s = N_f \text{ (D shape)}",
        ],
    },
    "mechanical/M-2317": {
        "group": "shafts",
        "slug": "m-2317-hirth-coupling",
        "featured_case": "M-2317-V1",
        "guidance": (
            "Use this for tool turrets, indexing tables and split shafts that must come together in exactly "
            "the same place. The leaning flanks push the halves apart under torque, so the screws have to "
            "hold more than this force. Leave friction out of the clamping force unless you have tested it."
        ),
        "formulas_latex": [
            r"\theta = \frac{\varphi}{2}, \quad d_m = \frac{2}{3} \cdot \frac{D^3 - d^3}{D^2 - d^2}, \quad F_t = \frac{2 T}{d_m}",
            r"F_a = F_t \tan(\theta - \arctan \mu), \quad F_{req} = S F_a, \quad S_o = \frac{F_V}{F_a}",
            r"A = \frac{\eta \pi (D^2 - d^2)}{8 \sin \theta}",
            r"p = \frac{1}{2 A} \left( \frac{F_V}{\sin \theta} + \frac{F_t}{\cos \theta} \right), \quad p_r = \frac{1}{2 A} \left( \frac{F_V}{\sin \theta} - \frac{F_t}{\cos \theta} \right) \ge 0",
            r"\tau = \frac{4 F_t}{\pi (D^2 - d^2)}, \quad h = \frac{\pi D}{2 z \tan \theta}, \quad F_b = \frac{F_V}{i}",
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
    "mechanical/M-2402": {
        "group": "interference-fits",
        "slug": "m-2402-required-interference",
        "featured_case": "M-2402-V1",
        "guidance": (
            "Use this to choose the fit for a hub that is pressed or shrunk onto a shaft. Start from the load "
            "and read off the smallest interference that still holds it. Rough surfaces lose part of it, "
            "because their peaks are flattened. The upper limit keeps the hub from yielding. Pick a shaft "
            "tolerance that lies between the two deviations."
        ),
        "formulas_latex": [
            r"F_R = S_r \sqrt{\left( \frac{2 T}{d} \right)^2 + F_a^2}, \quad p_{min} = \frac{F_R}{\mu \pi d l}",
            r"Q = \frac{d}{D}, \quad q = \frac{d_i}{d}",
            r"Z_{min} = p_{min} d \left[ \frac{1}{E_h} \left( \frac{1 + Q^2}{1 - Q^2} + \nu_h \right) + \frac{1}{E_s} \left( \frac{1 + q^2}{1 - q^2} - \nu_s \right) \right]",
            r"G = k_G (Rz_s + Rz_h) + \Delta U, \quad U_{min} = Z_{min} + G",
            r"\text{hub: } p_{max} = \frac{R_{eh}}{S_F} \frac{1 - Q^2}{\sqrt{3 + Q^4}}",
            r"\text{solid shaft: } p_{max} = \frac{R_{es}}{S_F}; \quad \text{hollow: } p_{max} = \frac{R_{es}}{S_F} \frac{1 - q^2}{2}",
            r"U_{max} = Z_{min} \frac{p_{max}}{p_{min}} + G, \quad \Delta U_z = U_{max} - U_{min}",
            r"ei = U_{min} + T_h, \quad es = U_{max}, \quad T_s = es - ei",
        ],
    },
    "mechanical/M-2403": {
        "group": "interference-fits",
        "slug": "m-2403-yielding-press-fit",
        "featured_case": "M-2403-V1",
        "guidance": (
            "Use this when an elastic calculation says the hub is overloaded at the bore. That is not the "
            "end: the inner part yields, the outer part still holds it together and the pressure keeps "
            "rising, only more slowly. The loosest and the tightest fit then give nearly the same torque. "
            "Choose a tough steel and leave a good part of the ring elastic."
        ),
        "formulas_latex": [
            r"p = R_e \left[ \frac{1 - (D_c / D)^2}{2} + \ln \frac{D_c}{d} \right]",
            r"\delta = d \left[ \frac{R_e (D_c / d)^2 - (1 - \nu_h) p}{E_h} + \frac{p (K_s - \nu_s)}{E_s} \right], \quad K_s = \frac{d^2 + d_i^2}{d^2 - d_i^2}",
            r"\delta_1, p_1: \; D_c = d; \quad \delta_2, p_2: \; D_c = D",
            r"q = \frac{D_c^2 - d^2}{D^2 - d^2}, \quad \varepsilon = \frac{\delta}{d} - \frac{p (K_s - \nu_s)}{E_s}",
            r"F = \mu p \pi d l, \quad T = \frac{F d}{2}, \quad \sigma_s = p \text{ or } \frac{2 p}{1 - (d_i / d)^2}",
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
    "mechanical/M-2406": {
        "group": "interference-fits",
        "slug": "m-2406-interference-fit-friction",
        "featured_case": "M-2406-H1",
        "guidance": (
            "Use this before you design a press or shrink fit, to pick the friction coefficient for your "
            "materials and your way of joining. Clean, degreased surfaces carry about half as much again as "
            "oiled ones. Take the lower value for the torque and the higher one for the press force."
        ),
        "formulas_latex": [
            r"\nu_r, \ \nu_{ll} = \text{table}(\text{joint}, \text{material}, \text{surface})",
            r"F_n = p \, \pi D L",
            r"F_r = \nu_r F_n, \quad F_{ll} = \nu_{ll} F_n",
            r"T_r = F_r \frac{D}{2}",
            r"s = 0.8 \, (Rz_i + Rz_a)",
        ],
    },
    "mechanical/M-2407": {
        "group": "interference-fits",
        "slug": "m-2407-press-fit-speed",
        "featured_case": "M-2407-V1",
        "guidance": (
            "Use this for impellers, rotors, couplings and grinding wheels that are shrunk on a shaft and run "
            "fast. The hub grows more than the shaft, so the grip falls with the square of the speed. Check "
            "also the start, when a light hub warms up before the shaft."
        ),
        "formulas_latex": [
            r"Q = \frac{d}{D}, \quad q = \frac{d_i}{d}, \quad \omega = \frac{\pi n}{30}",
            r"\sigma_1 = \frac{\rho_h \omega^2}{16} \left[ (3 + \nu_h) D^2 + (1 - \nu_h) d^2 \right]",
            r"\sigma_2 = \frac{\rho_s \omega^2}{16} \left[ (3 + \nu_s) d_i^2 + (1 - \nu_s) d^2 \right]",
            r"\Delta_n = d \left( \frac{\sigma_1}{E_h} - \frac{\sigma_2}{E_s} \right), \quad \Delta_t = d (\alpha_h \Delta t_h - \alpha_s \Delta t_s)",
            r"U_n = U - G - \Delta_t - \Delta_n",
            r"K = \frac{1}{E_h} \left( \frac{1 + Q^2}{1 - Q^2} + \nu_h \right) + \frac{1}{E_s} \left( \frac{1 + q^2}{1 - q^2} - \nu_s \right)",
            r"p = \frac{U_n}{d K}, \quad T_{max} = \frac{\pi}{2} \mu p d^2 l",
            r"n_0 = n \sqrt{\frac{U - G - \Delta_t}{\Delta_n}}",
            r"\sigma_h = p \frac{1 + Q^2}{1 - Q^2} + \sigma_1, \quad \sigma_v = \sqrt{\sigma_h^2 + \sigma_h p + p^2}",
        ],
    },
    "mechanical/M-2409": {
        "group": "interference-fits",
        "slug": "m-2409-layered-press-fit",
        "featured_case": "M-2409-V1",
        "guidance": (
            "Use this for a bush, a sleeve or an insulating ring that sits with a press fit on the shaft and "
            "inside a hub at the same time. The two joints help or hurt each other: pressing on the hub "
            "squeezes the sleeve and raises the pressure on the shaft. Calculating each joint alone gives the "
            "wrong torque."
        ),
        "formulas_latex": [
            r"a_{11} p_1 + a_{12} p_2 = \delta_1, \quad a_{21} p_1 + a_{22} p_2 = \delta_2",
            r"\text{ring from } d_i \text{ to } d_a \text{ with } p_i \text{ inside and } p_a \text{ outside:}",
            r"\sigma_i = \frac{p_i (d_a^2 + d_i^2) - 2 p_a d_a^2}{d_a^2 - d_i^2}, \quad \Delta d_i = \frac{d_i (\sigma_i + \nu p_i)}{E}",
            r"\sigma_a = \frac{2 p_i d_i^2 - p_a (d_a^2 + d_i^2)}{d_a^2 - d_i^2}, \quad \Delta d_a = \frac{d_a (\sigma_a + \nu p_a)}{E}",
            r"T_j = \frac{\mu p_j \pi d_j^2 l}{2}, \quad T = \min(T_1, T_2)",
        ],
    },
    "mechanical/M-2412": {
        "group": "interference-fits",
        "slug": "m-2412-oil-injection-taper",
        "featured_case": "M-2412-V1",
        "guidance": (
            "Use this for couplings, propellers and large gears that go on a taper without heat. Oil is "
            "pressed between the parts until the hub floats, and a hydraulic nut pushes it up. Wait until the "
            "oil has gone before you load the joint. When you take the hub off, leave the nut on: on a steep "
            "taper the hub jumps off with great force."
        ),
        "formulas_latex": [
            r"K = \frac{d}{E} \left[ \frac{D^2 + d^2}{D^2 - d^2} + \frac{d^2 + d_i^2}{d^2 - d_i^2} \right]",
            r"p = \frac{U}{K}, \quad p_o = \frac{U + 2 s_o}{K}, \quad a = \frac{U}{C}",
            r"F_p = p \pi d l \left( \frac{C}{2} + \mu_o \right), \quad F_o = \frac{p_o \pi d l C}{2}, \quad p_n = \frac{F_p}{A_n}",
            r"\sigma_t = p_o \frac{D^2 + d^2}{D^2 - d^2}, \quad \sigma_v = \frac{p_o \sqrt{3 + (d / D)^4}}{1 - (d / D)^2}, \quad S = \frac{R_e}{\sigma_v}",
        ],
    },
    "mechanical/M-2413": {
        "group": "interference-fits",
        "slug": "m-2413-taper-joint",
        "featured_case": "M-2413-V1",
        "guidance": (
            "Use this for tapered shaft ends, tool tapers and hubs that a nut pulls onto a cone. A slim cone "
            "gives a high pressure for a small force and holds itself, but it needs a puller to come off. A "
            "steep cone comes off by itself when the nut is loosened. Use the lowest likely friction for the "
            "torque and the highest for the puller."
        ),
        "formulas_latex": [
            r"\alpha = \frac{\gamma}{2} \quad \text{or} \quad \tan \alpha = \frac{C}{2}",
            r"N = \frac{F_a}{\sin \alpha + \mu \cos \alpha}",
            r"p = \frac{N \cos \alpha}{\pi d_m l}, \quad T_{max} = \frac{\mu N d_m}{2}",
            r"F_l = N (\mu \cos \alpha - \sin \alpha), \quad s = \frac{\mu}{\tan \alpha}",
            r"S_r = \frac{T_{max}}{T}, \quad F_{req} = F_a \frac{S T}{T_{max}}",
            r"Q = \frac{d_m}{D}, \quad U = \frac{2 p d_m}{E (1 - Q^2)}, \quad a = \frac{U}{2 \tan \alpha}",
            r"\sigma_v = p \frac{\sqrt{3 + Q^4}}{1 - Q^2}",
        ],
    },
    "mechanical/M-2414": {
        "group": "interference-fits",
        "slug": "m-2414-taper-ring-locking",
        "featured_case": "M-2414-V1",
        "guidance": (
            "Use this for hubs, gears and levers fixed on a plain shaft with cone rings and a clamping "
            "flange. Each further pair of rings gets only a little over half of the force of the one before, "
            "so more than four pairs hardly help. Check the hub: the rings press hard on a short length."
        ),
        "formulas_latex": [
            r"w = \tan(\beta + \arctan \mu), \quad q = \frac{w - \mu}{w + \mu}, \quad f_z = \sum_{k=0}^{z-1} q^k",
            r"N = \frac{F_V - F_0}{\mu + w}, \quad F_R = \mu N f_z, \quad T_R = \frac{F_R d}{2}",
            r"p = \frac{N}{\pi d l}, \quad p_h = \frac{N}{\pi D l}, \quad p_z = p q^{z - 1}",
            r"F_e = \sqrt{\left( \frac{2 T}{d} \right)^2 + F_a^2}, \quad S = \frac{F_R}{F_e}, \quad F_{req} = F_0 + \frac{F_e (\mu + w)}{\mu f_z}",
            r"\sigma_t = p_h \frac{D_a^2 + D^2}{D_a^2 - D^2}, \quad \sigma_v = \sqrt{\sigma_t^2 + \sigma_t p_h + p_h^2}",
            r"r = 1 \text{ if } \beta > 2 \arctan \mu",
        ],
    },
    "mechanical/M-2415": {
        "group": "interference-fits",
        "slug": "m-2415-shrink-disc",
        "featured_case": "M-2415-V1",
        "guidance": (
            "Use this for hollow-shaft gearboxes and hubs clamped on a plain shaft from the outside. Part of "
            "the clamping is lost in closing the gap between hub and shaft, so keep the fit tight and the hub "
            "wall thin. Small cone angles press harder but do not come loose by themselves; then you need "
            "screws to push the rings apart."
        ),
        "formulas_latex": [
            r"F_S = z F_V, \quad F_r = \frac{2 F_S}{\tan(\beta + \arctan \mu_c)}, \quad p_a = \frac{F_r}{\pi D l}",
            r"p_0 = \frac{s E (D^2 - d^2)}{2 d D^2}",
            r"p = \frac{2 D^2 (p_a - p_0)}{(D^2 - d^2)(K_h + K_s)}",
            r"K_h = \frac{D^2 + d^2}{D^2 - d^2}, \quad K_s = \frac{d^2 + d_i^2}{d^2 - d_i^2}",
            r"F_R = \mu p \pi d l, \quad T_R = \frac{F_R d}{2}, \quad S = \frac{F_R}{\sqrt{(2 T / d)^2 + F_a^2}}",
            r"\sigma_t = p K_h - \frac{2 p_a D^2}{D^2 - d^2}, \quad \sigma_v = \max(|\sigma_t|, |\sigma_t + p|)",
            r"r = 1 \text{ if } \beta > \arctan \mu_c",
        ],
    },
    "mechanical/M-2503": {
        "group": "shafts",
        "slug": "m-2503-pin-hub-joint",
        "featured_case": "M-2503-V1",
        "guidance": (
            "Use this for levers, collars and small gears that are held by a pin. The pin is often meant to "
            "be the weakest part and to shear first. The hole weakens the shaft, so a pin of a quarter of the "
            "shaft diameter is a common size. A lengthwise pin in the joint line needs shaft and hub of "
            "similar hardness, or the drill runs off."
        ),
        "formulas_latex": [
            r"\text{cross: } \tau = \frac{4}{z \pi d_p^2} \sqrt{\left( \frac{T}{d} \right)^2 + \left( \frac{F_a}{2} \right)^2}",
            r"\text{cross: } p_1 = \frac{1}{z} \sqrt{\left( \frac{6 T}{d_p d^2} \right)^2 + \left( \frac{F_a}{d_p d} \right)^2}",
            r"\text{cross: } p_2 = \frac{1}{z} \sqrt{\left( \frac{4 T}{d_p (D^2 - d^2)} \right)^2 + \left( \frac{F_a}{d_p (D - d)} \right)^2}",
            r"\text{lengthwise: } \tau = \frac{2 T}{z d d_p l}, \quad p_1 = p_2 = 2 \tau",
            r"u_{\tau} = \frac{\tau}{\tau_{zul}}, \quad u_1 = \frac{p_1}{p_W}, \quad u_2 = \frac{p_2}{p_N}",
            r"\text{cross: } d_{req} = d_p \max(\sqrt{u_{\tau}}, u_1, u_2); \quad \text{lengthwise: } d_{req} = d_p \max(u_{\tau}, u_1, u_2)",
            r"T_{zul} = \frac{T}{\max(u_{\tau}, u_1, u_2)}",
        ],
    },
    "mechanical/M-2506": {
        "group": "shafts",
        "slug": "m-2506-retaining-ring-load",
        "featured_case": "M-2506-V2",
        "guidance": (
            "Use this to see which part of a circlip joint gives way first. With a sharp-edged part the ring "
            "is hardly bent and the groove decides. A chamfer or a large corner radius on the part moves the "
            "force outwards, tips the ring and cuts its capacity to a fraction; a flat washer in between "
            "brings it back. Leave enough shaft beyond the groove."
        ),
        "formulas_latex": [
            r"t = \frac{|d_1 - d_2|}{2}, \quad A_N = \frac{\pi}{4} |d_1^2 - d_2^2|, \quad p_N = \frac{F}{A_N}",
            r"q = \frac{F}{\pi d_2}, \quad \sigma_b = \frac{3 q t}{n^2}, \quad \tau = \frac{q}{n}, \quad \sigma_n = \sqrt{\sigma_b^2 + 3 \tau^2}",
            r"h = \frac{t}{2} + g, \quad \psi = \frac{6 F h}{\pi E s^3 \ln(r_a / r_i)}, \quad f = \psi h",
            r"\sigma_r = \frac{E \psi s}{2 r_i}; \quad \text{shaft: } r_i = \frac{d_2}{2}, r_a = r_i + b; \; \text{bore: } r_a = \frac{d_2}{2}, r_i = r_a - b",
            r"F_N = \frac{F R_e}{S p_N}, \quad F_n = \frac{F R_e}{S \sigma_n}, \quad F_R = \frac{F R_r}{S \sigma_r}",
        ],
    },
    "mechanical/M-2507": {
        "group": "shafts",
        "slug": "m-2507-retaining-ring-speed",
        "featured_case": "M-2507-V1",
        "guidance": (
            "Use this for circlips on fast shafts. The ring holds because it is a little too small for its "
            "groove; centrifugal force widens it until it sits loose. Large thin rings come loose first. If "
            "the reserve is small, take a ring that sits tighter, a wider ring, or put the ring into a bore, "
            "where speed presses it into its groove."
        ),
        "formulas_latex": [
            r"R = \frac{d_2 + b}{2}",
            r"\omega^2 = \frac{(d_2 - d_3) E b^2}{k \rho R^5}, \quad n_{ab} = \frac{30 \omega}{\pi}, \quad v_{ab} = \omega R",
            r"k = 36 \text{ for even width}; \quad \text{tapered: } k = \frac{96 \, \Gamma(5/6) \, \Gamma(3/2)}{\pi \, \Gamma(7/3)} = 25.7",
            r"S_n = \frac{n_{ab}}{n}, \quad \eta_n = 1 - \left( \frac{n}{n_{ab}} \right)^2, \quad \varepsilon = \frac{d_2 - d_3}{d_2}",
        ],
    },
    "mechanical/M-2508": {
        "group": "shafts",
        "slug": "m-2508-retaining-ring-stress",
        "featured_case": "M-2508-V2",
        "guidance": (
            "Use this when you choose a ring yourself or wonder why a circlip sits loose after fitting. "
            "Opening it over the shaft bends it far more than sitting in the groove. If the stress passes the "
            "yield strength, the ring stays a little wider and holds less. Open it only as far as needed, "
            "push it over a cone if you can, and fit a new one after removal."
        ),
        "formulas_latex": [
            r"R = \frac{d_3 \pm b}{2}, \quad R_1 = \frac{d_1 \pm b}{2}, \quad R_2 = \frac{d_2 \pm b}{2}",
            r"\sigma_i = \frac{c E b}{2} \left| \frac{1}{R} - \frac{1}{R_i} \right|, \quad i = 1, 2",
            r"c = 1 \text{ for a tapered ring}, \; \tfrac{4}{3} \text{ for even width}",
            r"M = \frac{\sigma_1 s b^2}{6}, \quad F = \frac{M}{2 R}, \quad \Delta g = \pi |d_1 - d_3|",
            r"d_{lim}: \; \sigma_1 = R_e",
        ],
    },
    "mechanical/M-2511": {
        "group": "shafts",
        "slug": "m-2511-shaft-shoulder",
        "featured_case": "M-2511-V1",
        "guidance": (
            "Use this to see if a shoulder is high enough. Only the ring between the chamfer of the part and "
            "the edge of the shoulder carries, and it is often much narrower than the step looks. The chamfer "
            "of the part must be larger than the corner radius of the shaft, or the part rides up on the "
            "radius. A thin collar also bends."
        ),
        "formulas_latex": [
            r"d_1 = d + 2 \max(r, c_1), \quad d_2 = D - 2 c_2 \text{ or } D_p \text{ if that is less than } D",
            r"A = \frac{\pi (d_2^2 - d_1^2)}{4}, \quad p = \frac{F_a}{A}, \quad t = \frac{d_2 - d_1}{2}",
            r"d_m = \frac{2}{3} \, \frac{d_2^3 - d_1^3}{d_2^2 - d_1^2}, \quad a = \frac{d_m - d}{2}",
            r"\tau = \frac{F_a}{\pi d h}, \quad \sigma_b = \frac{6 F_a a}{\pi d h^2}, \quad \sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}",
            r"S_p = \frac{p_{zul}}{p}, \quad F_{zul} = p_{zul} A, \quad S = \frac{R_e}{\sigma_v}, \quad h_{req}: \; S = 1",
        ],
    },
    "mechanical/M-3003": {
        "group": "rolling-bearings",
        "slug": "m-3003-dynamic-load-rating",
        "featured_case": "M-3003-P5",
        "guidance": (
            "Use this for a bearing without a catalogue: an old one, a special one, or a raceway cut into "
            "your own part. Measure the balls or rollers, count them and take the pitch circle. Size counts "
            "most: larger balls gain more than extra ones. For common bearings the result lies within about "
            "one percent of the listed rating."
        ),
        "formulas_latex": [
            r"\gamma = \frac{D_w \cos \alpha}{d_m} \quad (\alpha = 90^\circ: \; D_w / d_m)",
            r"\text{ball: } C = f_{cm} (i \cos \alpha)^{0.7} Z^{2/3} D_w^{1.8}, \quad \text{above 25.4 mm: } 3.647 D_w^{1.4}",
            r"\text{roller: } C = f_{cm} (i L_{we} \cos \alpha)^{7/9} Z^{3/4} D_w^{29/27}",
            r"\text{thrust, } \alpha < 90^\circ: \; C \tan \alpha; \quad \alpha = 90^\circ: \text{ without } \cos \alpha \text{ and } \tan \alpha",
            r"f_{cm} = K \frac{\gamma^{0.3} (1 - \gamma)^{1.39}}{(1 + \gamma)^{1/3}} \left( \frac{2 f_i}{2 f_i - 1} \right)^{0.41} \left[ 1 + q^{10/3} \right]^{-0.3}",
            r"q = k \left( \frac{1 - \gamma}{1 + \gamma} \right)^{1.72} \left[ \frac{f_i (2 f_o - 1)}{f_o (2 f_i - 1)} \right]^{0.41}",
            r"\text{radial: } K = 49.66, \; k = 1.04; \quad \text{thrust: } K = 92.3 \left( 1 - \tfrac{1}{3} \sin \alpha \right), \; k = 1",
            r"\text{radial roller: } f_{cm} = 189.8 \frac{\gamma^{2/9} (1 - \gamma)^{29/27}}{(1 + \gamma)^{1/4}} \left[ 1 + q_r^{4.5} \right]^{-2/9}",
            r"q_r = 1.04 \left( \frac{1 - \gamma}{1 + \gamma} \right)^{143/108}",
            r"L_{10} = \left( \frac{C}{P} \right)^3 \text{ for balls}, \quad \left( \frac{C}{P} \right)^{10/3} \text{ for rollers}",
        ],
    },
    "mechanical/M-3004": {
        "group": "rolling-bearings",
        "slug": "m-3004-static-load-rating",
        "featured_case": "M-3004-P1",
        "guidance": (
            "Use this for bearings that stand still, swing slowly or take shocks, when no catalogue lists "
            "them. The rating is the load that leaves a dent of one ten-thousandth of the ball in the "
            "raceway. That is too small to feel in most machines, but quiet bearings need a safety of two or "
            "more."
        ),
        "formulas_latex": [
            r"\gamma = \frac{D_w \cos \alpha}{d_m}",
            r"\text{radial ball: } C_0 = f_0 i Z D_w^2 \cos \alpha, \quad \text{thrust ball: } C_0 = f_0 Z D_w^2 \sin \alpha",
            r"f_0 = \frac{Q(p_0)}{5 D_w^2}, \text{ thrust: } \frac{Q(p_0)}{D_w^2}, \quad Q(p_0) = \text{smaller Hertz load of both races}",
            r"\Sigma \rho_{i} = \frac{1}{D_w} \left[ 4 - \frac{1}{f_i} + \frac{2 \gamma}{1 - \gamma} \right], \quad \Sigma \rho_{o} = \frac{1}{D_w} \left[ 4 - \frac{1}{f_o} - \frac{2 \gamma}{1 + \gamma} \right]",
            r"\text{radial roller: } C_0 = 44 (1 - \gamma) i Z L_{we} D_w \cos \alpha",
            r"\text{thrust roller: } C_0 = 220 (1 - \gamma) Z L_{we} D_w \sin \alpha",
            r"S_0 = \frac{C_0}{P_0}, \quad p_{max} = p_0 \left( \frac{P_0}{C_0} \right)^{1/3} \text{ (balls)}, \; p_0 \left( \frac{P_0}{C_0} \right)^{1/2} \text{ (rollers)}",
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
    "mechanical/M-3006": {
        "group": "rolling-bearings",
        "slug": "m-3006-bearing-pair-axial",
        "featured_case": "M-3006-V1",
        "guidance": (
            "Use this for wheel hubs, gear shafts and spindles on two tapered or angular contact bearings. "
            "Such a bearing turns part of a radial load into an axial push, and the other bearing has to hold "
            "it. So a bearing can carry a high axial load although nothing pulls on the shaft. Take care "
            "which bearing the outer force presses together."
        ),
        "formulas_latex": [
            r"S_A = \frac{0.5 F_{rA}}{Y_A}, \quad S_B = \frac{0.5 F_{rB}}{Y_B}, \quad \text{or } S = s F_r",
            r"F_{aA} = \max(S_A, S_B + K_a)",
            r"F_{aB} = \max(S_B, S_A - K_a)",
            r"P = 0.4 F_r + Y F_a \text{ if } \frac{F_a}{F_r} > e = \frac{0.6}{Y}, \text{ else } P = F_r",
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
    "mechanical/M-3010": {
        "group": "rolling-bearings",
        "slug": "m-3010-operating-clearance",
        "featured_case": "M-3010-V1",
        "guidance": (
            "Use this to choose the clearance class of a bearing. The clearance in the box is not the "
            "clearance in the machine: press fits take a part of it, and an inner ring that runs warmer than "
            "the outer one takes another. A small rest is best. Below zero the bearing clamps itself, runs "
            "hotter and clamps even more."
        ),
        "formulas_latex": [
            r"K_i = \frac{F^2 + d^2}{F^2 - d^2}, \quad K_s = \frac{d^2 + d_h^2}{d^2 - d_h^2}, \quad p_i = \frac{\delta_i E}{d (K_i + K_s)}",
            r"\Delta G_i = \frac{2 p_i d^2 F}{(F^2 - d^2) E}",
            r"\delta_w = \delta_e + D [\alpha (t_e - 20) - \alpha_h (t_h - 20)]",
            r"K_e = \frac{D^2 + E_a^2}{D^2 - E_a^2}, \quad K_h = \frac{D_h^2 + D^2}{D_h^2 - D^2}",
            r"p_e = \frac{\delta_w}{D [(K_h + \nu_h) / E_h + (K_e - \nu) / E]}, \quad \Delta G_e = \frac{2 p_e D^2 E_a}{(D^2 - E_a^2) E}",
            r"\Delta G_t = \alpha [F (t_i - 20) + (E_a - F)(t_w - 20) - E_a (t_e - 20)]",
            r"G_{op} = G_r - \Delta G_i - \Delta G_e - \Delta G_t, \quad G_{req} = G_r - G_{op} + G_w",
        ],
    },
    "mechanical/M-3011": {
        "group": "rolling-bearings",
        "slug": "m-3011-bearing-contact-angle",
        "featured_case": "M-3011-V1",
        "guidance": (
            "Use this to see how much a shaft can move along its axis in a deep groove ball bearing, or what "
            "contact angle a clearance gives. A few micrometres of radial clearance already allow about ten "
            "times as much axial play. Take off what the press fit and a warm shaft cost."
        ),
        "formulas_latex": [
            r"A = r_i + r_e - D_w, \quad f_i = \frac{r_i}{D_w}, \quad f_e = \frac{r_e}{D_w}",
            r"\cos \alpha_0 = 1 - \frac{G_r}{2 A} \quad \text{or} \quad \sin \alpha_0 = \frac{G_a}{2 A}",
            r"G_{r0} = 2 A (1 - \cos \alpha_0), \quad G_{a0} = 2 A \sin \alpha_0",
            r"G_{r1} = G_{r0} - \Delta G_r, \quad \cos \alpha_1 = 1 - \frac{G_{r1}}{2 A}, \quad G_{a1} = 2 A \sin \alpha_1",
            r"\theta = \frac{G_{a1}}{D_{pw}}",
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
    "mechanical/M-3102": {
        "group": "rolling-bearings",
        "slug": "m-3102-modified-bearing-life",
        "featured_case": "M-3102-V1",
        "guidance": (
            "Use this when the basic life says too little about a real machine. A clean bearing with a full "
            "oil film lasts many times longer than its basic life; dirt or thin oil can cut it to a tenth. "
            "Get the viscosity ratio and the contamination factor first. Below the fatigue load limit a clean "
            "bearing hardly tires at all."
        ),
        "formulas_latex": [
            r"L_{nm} = a_1 a_{ISO} L_{10}, \quad L_{10} = \left( \frac{C}{P} \right)^p, \; p = 3 \text{ or } \tfrac{10}{3}, \quad L_h = \frac{10^6 L}{60 n}",
            r"x_C = \frac{e_C C_u}{P}",
            r"\text{ball: } a_{ISO} = 0.1 \left[ 1 - \left( 2.5671 - \frac{c}{\kappa^x} \right)^{0.83} x_C^{1/3} \right]^{-9.3}",
            r"(c, x) = \begin{cases} (2.2649, \; 0.054381) & \kappa < 0.4 \\ (1.9987, \; 0.19087) & 0.4 \le \kappa < 1 \\ (1.9987, \; 0.071739) & 1 \le \kappa \le 4 \end{cases}",
            r"\text{roller: } a_{ISO} = 0.1 \left[ 1 - \left( 1.5859 - \frac{c}{\kappa^x} \right) x_C^{0.4} \right]^{-9.185}",
            r"(c, x) = \begin{cases} (1.3993, \; 0.054381) & \kappa < 0.4 \\ (1.2348, \; 0.19087) & 0.4 \le \kappa < 1 \\ (1.2348, \; 0.071739) & 1 \le \kappa \le 4 \end{cases}",
            r"a_{ISO} \le 50, \quad \kappa \le 4",
            r"C_{req} = C \left( \frac{L_w}{L_{nmh}} \right)^{1/p}",
        ],
    },
    "mechanical/M-3103": {
        "group": "rolling-bearings",
        "slug": "m-3103-viscosity-ratio",
        "featured_case": "M-3103-V1",
        "guidance": (
            "Use this to choose the oil or grease of a rolling bearing. Fast and large bearings build their "
            "film easily and want thin oil; slow and small ones need thick oil. Aim at a ratio between 1 and "
            "4 at working temperature, not at 40 °C. Below 0.4 the metal touches and special additives are "
            "needed."
        ),
        "formulas_latex": [
            r"d_m = \frac{d + D}{2}",
            r"\nu_1 = 45000 n^{-0.83} d_m^{-0.5} \quad (n < 1000 \text{ rpm})",
            r"\nu_1 = 4500 n^{-0.5} d_m^{-0.5} \quad (n \ge 1000 \text{ rpm})",
            r"\kappa = \frac{\nu_t}{\nu_1}, \quad \nu_{req} = \kappa_w \nu_1",
            r"\nu_t: \; \log \log (\nu + 0.7) = A - B \log T \text{ through } \nu_{40}, \nu_{100}",
        ],
    },
    "mechanical/M-3104": {
        "group": "rolling-bearings",
        "slug": "m-3104-contamination-factor",
        "featured_case": "M-3104-V1",
        "guidance": (
            "Use this before the modified life of a greased bearing. Hard particles dent the raceways, and a "
            "crack starts at each dent. Small bearings suffer more, because the same particle is larger for "
            "them. A thick oil film hides part of the damage. If you are unsure between two levels, take the "
            "dirtier one."
        ),
        "formulas_latex": [
            r"e_C = a b, \quad a = c_1 \kappa^{0.68} d_m^{0.55} \le 1, \quad b = 1 - \frac{c_2}{d_m^{1/3}}",
            r"\text{high cleanliness: } c_1 = 0.0864, \; c_2 = 0.6796; \quad \text{normal: } 0.0432, \; 1.141",
            r"\text{slight to typical: } c_1 = 0.0177, \; c_2 = 1.887 \; (d_m < 500 \text{ mm}) \text{ or } 1.677",
            r"\text{severe: } c_1 = 0.0115, \; c_2 = 2.662; \quad \text{very severe: } c_1 = 0.00617, \; c_2 = 4.06",
            r"x_C = \frac{e_C C_u}{P}",
        ],
    },
    "mechanical/M-3105": {
        "group": "rolling-bearings",
        "slug": "m-3105-fatigue-load-limit",
        "featured_case": "M-3105-V1",
        "guidance": (
            "Use this when the maker does not state the fatigue load limit that the modified life needs. The "
            "quick way starts from the static rating; the other one from the balls or rollers. Large bearings "
            "get a lower value, since their steel is less even inside. Treat the result as an estimate: "
            "listed values can lie about ten percent lower."
        ),
        "formulas_latex": [
            r"C_u = \frac{\min(Q_{ui}, Q_{uo}) i Z \cos \alpha}{5} k_d",
            r"\text{rollers: } Q_u = \frac{2 \pi L_{we} p_u^2}{E' \Sigma \rho}, \quad \Sigma \rho = \frac{2}{D_w (1 \mp \gamma)}, \quad E' = \frac{E}{1 - \nu^2}",
            r"\text{balls: } Q_u \text{ from the Hertz ellipse at } p_u, \quad \gamma = \frac{D_w \cos \alpha}{d_m}",
            r"C_u = C_0 \left( \frac{p_u}{4200} \right)^3 k_d \text{ for balls}, \quad C_0 \left( \frac{p_u}{4000} \right)^2 k_d \text{ for rollers}",
            r"k_d = 1 \; (d_m \le 100 \text{ mm}), \text{ else } \left( \frac{100}{d_m} \right)^{0.5} \text{ or } \left( \frac{100}{d_m} \right)^{0.3} \text{ for rollers}",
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
    "mechanical/M-3110": {
        "group": "rolling-bearings",
        "slug": "m-3110-oscillating-bearing-life",
        "featured_case": "M-3110-V1",
        "guidance": (
            "Use this for levers, hinges, wind turbine blades and crane joints. Give the swing to one side of "
            "the middle; makers sometimes name the whole angle instead. Below the critical swing the balls "
            "always roll on the same short tracks and wear them out, whatever the calculated life says."
        ),
        "formulas_latex": [
            r"u = \frac{\theta}{90^\circ}, \quad L_{10} = \left( \frac{C}{P} \right)^p, \quad p = 3 \text{ (ball)}, \; \tfrac{10}{3} \text{ (roller)}",
            r"N_{10} = \frac{L_{10}}{u}, \quad L_h = \frac{10^6 N_{10}}{60 n_s}, \quad n_e = u n_s",
            r"C_{req} = P (N_{req} u)^{1/p}, \quad P_e = P u^{1/p}",
            r"\gamma = \frac{D_w \cos \alpha}{D_{pw}}",
            r"\theta_i = \frac{360^\circ}{Z (1 + \gamma)}, \quad \theta_e = \frac{360^\circ}{Z (1 - \gamma)}",
        ],
    },
    "mechanical/M-3111": {
        "group": "rolling-bearings",
        "slug": "m-3111-hot-hardness",
        "featured_case": "M-3111-V1",
        "guidance": (
            "Use this for bearings in ovens, turbines and hot gearboxes. Steel gets softer as it warms, and "
            "soft raceways tire sooner: one point of Rockwell hardness costs about a tenth of the life. "
            "Common bearing steel does well up to about 120 °C. Above that, tool steels keep their hardness "
            "better. Below 58 HRC the bearing should be made of another steel."
        ),
        "formulas_latex": [
            r"\Delta HRC = \alpha (t - 22)^{\beta}, \quad HRC_t = HRC_0 - \Delta HRC",
            r"\text{AISI 52100: } \alpha = 0.00092, \; \beta = 1.6, \; t \le 260 \text{ °C}",
            r"\text{AISI M-50: } \alpha = 0.00133, \; \beta = 1.4, \; t \le 538 \text{ °C}",
            r"LF = e^{0.1 (HRC_t - 60)}, \quad f_t = LF^{1/p}",
            r"C_t = f_t C, \quad L_t = LF \cdot L_{10h}",
        ],
    },
    "mechanical/M-3113": {
        "group": "rolling-bearings",
        "slug": "m-3113-bearing-load-distribution",
        "featured_case": "M-3113-V1",
        "guidance": (
            "Use this to find the load of the most loaded ball or roller for a contact stress check, or to "
            "see how clearance narrows the load zone. The often used rule Q = 5 F/n already covers a normal "
            "clearance. A slight preload spreads the load over more elements and makes the bearing stiffer."
        ),
        "formulas_latex": [
            r"\delta_j = \delta \cos \psi_j - \frac{P_d}{2}, \quad Q_j = K \delta_j^m \text{ for } \delta_j > 0, \text{ else } 0",
            r"F_r = \sum_j Q_j \cos \psi_j, \text{ solved for } \delta",
            r"m = \frac{3}{2} \text{ (ball)}, \quad m = 1 \text{ (roller)}",
            r"\psi_j = \frac{2 \pi j}{n} \quad \text{or} \quad \psi_j = \frac{2 \pi (j + 1/2)}{n}",
            r"Z_S = \frac{Q_{max} n}{F_r}, \quad \psi_L = 2 \arccos \frac{P_d}{2 \delta}, \quad c_r = \frac{F_r}{\delta}",
        ],
    },
    "mechanical/M-3117": {
        "group": "rolling-bearings",
        "slug": "m-3117-ball-race-contact",
        "featured_case": "M-3117-V1",
        "guidance": (
            "Use this for a slewing ring, a ball screw nut or a special bearing without catalogue data, or to "
            "get the stiffness of a bearing. Take the load of the most loaded ball from mechanical/M-3113 and "
            "put the constant K_n back in there. The inner ring usually has the higher pressure."
        ),
        "formulas_latex": [
            r"\gamma = \frac{D_w \cos \alpha}{D_{pw}}",
            r"\text{inner: } \frac{1}{R_x} = \frac{2}{D_w} \left( 1 + \frac{\gamma}{1 - \gamma} \right), \quad \frac{1}{R_y} = \frac{2}{D_w} - \frac{1}{r_i}",
            r"\text{outer: } \frac{1}{R_x} = \frac{2}{D_w} \left( 1 - \frac{\gamma}{1 + \gamma} \right), \quad \frac{1}{R_y} = \frac{2}{D_w} - \frac{1}{r_e}",
            r"a, \; b, \; \delta_i, \; \delta_e \text{ from the Hertz theory}",
            r"p = \frac{3 Q}{2 \pi a b}, \quad Q_{zul} = Q \left( \frac{p_{lim}}{p_{max}} \right)^3",
            r"\delta = \delta_i + \delta_e, \quad K_n = \frac{Q}{\delta^{1.5}}, \quad c_n = \frac{1.5 Q}{\delta}",
        ],
    },
    "mechanical/M-3118": {
        "group": "rolling-bearings",
        "slug": "m-3118-hybrid-bearing",
        "featured_case": "M-3118-V4",
        "guidance": (
            "Use this before you swap steel balls for ceramic ones. Ceramic balls are light and run cool, "
            "which helps at high speed. But they are stiffer, so the contact gets smaller and the stress in "
            "the steel rings goes up. At the same load the calculated life falls. In light, fast spindles "
            "that rarely matters; under heavy or static load it does."
        ),
        "formulas_latex": [
            r"e = \frac{2 a_s}{a_s + a_c}, \quad a_s = \frac{1 - \nu_s^2}{E_s}, \quad a_c = \frac{1 - \nu_c^2}{E_c}",
            r"\text{balls: } s = e^{2/3}, \; LF_r = s^{-9}; \quad \text{rollers: } s = e^{1/2}, \; LF_r = s^{-8}",
            r"x = \lambda_L^{-1.11}",
            r"\text{deep groove, roller: } LF = LF_r \left( \frac{1 + 2 x}{1 + x} \right)^{1/1.11}",
            r"\text{angular contact: } LF = LF_r \left( \frac{2 + x}{1 + x} \right)^{1/1.11}",
            r"f_C = LF^{1/p}, \; p = 3 \text{ or } 4; \quad f_0 = s^{-3} \text{ or } s^{-2} \quad \text{(balls or rollers)}",
            r"L_h = LF \cdot L_s, \quad C_h = f_C C, \quad C_{0h} = f_0 C_0, \quad p_h = s p_s",
        ],
    },
    "mechanical/M-3119": {
        "group": "rolling-bearings",
        "slug": "m-3119-spherical-plain-bearing-life",
        "featured_case": "M-3119-H1",
        "guidance": (
            "Use this to choose a steel spherical plain bearing for a cylinder end, a linkage or a lever. The "
            "life is a number of swings and is only a rough value. Grease at regular times counts for a "
            "factor of 12, so say if the bearing gets it. Take the load rating from the same maker as the "
            "method."
        ),
        "formulas_latex": [
            r"G = b_1 b_2 b_3 b_4 b_5 \, \frac{3}{D_a \beta} \cdot \frac{C}{P} \cdot 10^8",
            r"b_1 = 1 \text{ or } 5, \quad b_2 = 1 \text{ or } 0.08, \quad b_3 = 1 \text{ or } 0.7",
            r"b_4 = 1 \text{ (40 mm)},\ 2.19 \text{ (100 mm)},\ 5.48 \text{ (300 mm)}",
            r"b_5 = 0.46,\ 1,\ 2.10,\ 2.83 \text{ for } \frac{C}{P} = 0.4,\ 1,\ 10,\ 30",
            r"P = F_r + Y F_a, \quad Y = 0.8,\ 1,\ 1.5,\ 2.5,\ 3",
            r"f_s = \frac{C_0}{P}, \quad p = \frac{P}{D_a B}, \quad V = \frac{\pi D_a \beta f}{90 \cdot 60}",
        ],
    },
    "mechanical/M-3201": {
        "group": "rolling-bearings",
        "slug": "m-3201-bearing-friction-heat",
        "featured_case": "M-3201-V1",
        "guidance": (
            "Use this for the heat of a spindle, a gearbox or a sealed housing. The coefficient is a guide "
            "value for light oil and a normal load. Too much grease or oil often makes more heat than the "
            "load does, and rubbing seals can do the same."
        ),
        "formulas_latex": [
            r"M_l = \frac{\mu P d}{2}, \quad M = M_l + M_s",
            r"P_V = 2 \pi M n",
            r"\Delta t = \frac{P_V + P_o}{k A}, \quad t = t_a + \Delta t",
            r"P_{lim} = k A (t_{lim} - t_a) - P_o",
        ],
    },
    "mechanical/M-3203": {
        "group": "rolling-bearings",
        "slug": "m-3203-skf-bearing-friction",
        "featured_case": "M-3203-V1",
        "guidance": (
            "Use this for a closer look at the friction of a deep groove ball bearing than one fixed "
            "coefficient gives. The model splits the moment into rolling and sliding. Rolling friction grows "
            "with speed and with thicker oil. Sliding friction grows fast with the load. Rubbing seals often "
            "cost more than the balls, so add their moment when the bearing has them."
        ),
        "formulas_latex": [
            r"d_m = \frac{d + D}{2}, \quad \alpha_F = 24.6 \left( \frac{F_a}{C_0} \right)^{0.24} \text{ in degrees}; \; F \text{ in N}, d \text{ in mm}",
            r"F_a = 0: \; G_{rr} = R_1 d_m^{1.96} F_r^{0.54}, \quad G_{sl} = S_1 d_m^{-0.26} F_r^{5/3}",
            r"F_a > 0: \; G_{rr} = R_1 d_m^{1.96} \left( F_r + \frac{R_2}{\sin \alpha_F} F_a \right)^{0.54}",
            r"F_a > 0: \; G_{sl} = S_1 d_m^{-0.145} \left( F_r^5 + \frac{S_2 d_m^{1.5}}{\sin \alpha_F} F_a^4 \right)^{1/3}",
            r"\varphi_{ish} = \frac{1}{1 + 1.84 \cdot 10^{-9} (n d_m)^{1.28} \nu^{0.64}}",
            r"\varphi_{bl} = e^{-2.6 \cdot 10^{-8} (n \nu)^{1.4} d_m}, \quad \mu_{sl} = 0.12 \varphi_{bl} + (1 - \varphi_{bl}) \mu_{EHL}",
            r"M_{rr} = \varphi_{ish} \varphi_{rs} G_{rr} (n \nu)^{0.6}, \quad M_{sl} = G_{sl} \mu_{sl}",
            r"M = M_{rr} + M_{sl} + M_{seal}, \quad P_R = \frac{2 \pi n}{60} M, \quad M_{start} = 0.15 G_{sl} + M_{seal}",
            r"\mu = \frac{2 M}{d \sqrt{F_r^2 + F_a^2}}, \quad \mu_{EHL} = 0.05 \text{ mineral}, 0.04 \text{ synthetic}, 0.1 \text{ fluid}",
        ],
    },
    "mechanical/M-3205": {
        "group": "rolling-bearings",
        "slug": "m-3205-thermal-reference-speed",
        "featured_case": "M-3205-P3",
        "guidance": (
            "Use this to compare bearings by speed. It gives the speed at which the bearing warms up to 70 °C "
            "with a light load and thin oil. The factor for oil friction comes from the catalogue. Do not use "
            "this speed as the limit of your machine. For your own load, oil and cooling, go on with the "
            "thermally permissible speed."
        ),
        "formulas_latex": [
            r"\frac{\pi n_{\theta r}}{30000} (M_0 + M_1) = q_r A_r",
            r"M_0 = 10^{-7} f_{0r} (\nu_r n_{\theta r})^{2/3} d_m^3, \quad \nu_r = 12 \, \text{mm}^2\text{/s}, \quad d_m = \frac{D + d}{2}",
            r"M_1 = f_{1r} P_{1r} d_m, \quad P_{1r} = 0.05 \, C_{0r}",
            r"A_r = \pi B (D + d)",
            r"A_r \le 50000 \, \text{mm}^2: \; q_r = 0.016 \, \text{W/mm}^2",
            r"A_r > 50000 \, \text{mm}^2: \; q_r = 0.016 \left(\frac{A_r}{50000}\right)^{-0.34}",
            r"f_{1r} = 0.0009 \left(\frac{P_{1r}}{C_{0r}}\right)^{0.5} \quad \text{(deep groove ball bearings)}",
        ],
    },
    "mechanical/M-3206": {
        "group": "rolling-bearings",
        "slug": "m-3206-thermally-permissible-speed",
        "featured_case": "M-3206-P3",
        "guidance": (
            "Use this to see how fast a bearing may turn before it gets too hot. Friction heats it; the "
            "shaft, the housing and the oil carry the heat away. Put in the thickness of the oil at the "
            "bearing temperature, not at 40 °C. If the speed is too low, use thinner oil or let oil flow "
            "through the bearing. The catalogue speed limit holds as well, so check both."
        ),
        "formulas_latex": [
            r"\frac{\pi n_\theta}{30000} \left[10^{-7} f_0 (\nu n_\theta)^{2/3} d_m^3 + f_1 P_1 d_m\right] = \Phi",
            r"\Phi = \Phi_S + \Phi_L - \Phi_E",
            r"\Phi_S = k_q A_S (\theta - \theta_A), \quad A_S = \pi B (D + d)",
            r"\Phi_L = 28.6 \, V_L \, \Delta\theta_L \text{ in W}, \quad V_L \text{ in L/min}",
            r"K_L f_n^{5/3} + K_P f_n = 1, \quad n_\theta = f_n n_{\theta r}",
            r"K_L = \frac{\pi n_{\theta r}}{30000} \cdot \frac{10^{-7} f_0 (\nu n_{\theta r})^{2/3} d_m^3}{\Phi}, \quad K_P = \frac{\pi n_{\theta r}}{30000} \cdot \frac{f_1 P_1 d_m}{\Phi}",
            r"f_{n,a} = \frac{490.77}{1 + 498.78 K_L^{0.599} + 852.88 K_P^{0.963} - 504.5 K_L^{0.055} K_P^{0.832}}",
            r"f_1 = 0.0009 \left(\frac{P_1}{C_0}\right)^{0.5} \quad \text{(deep groove ball bearings)}",
        ],
    },
    "mechanical/M-3207": {
        "group": "rolling-bearings",
        "slug": "m-3207-bearing-limiting-speed",
        "featured_case": "M-3207-H1",
        "guidance": (
            "Use this to check a fast bearing against the speed limit of the catalogue. Take the limit for "
            "grease or for oil, as you use it. A heavy load or a large axial load lowers the limit. Above it, "
            "only special cages, closer tolerances and a jet or mist of oil help. The speed factor helps to "
            "choose the grease."
        ),
        "formulas_latex": [
            r"n \le n_{lim} = f_P f_a N_{max}",
            r"f_P \text{ from } C/P, \quad f_a \text{ from } F_a/F_r \quad \text{(charts of the maker)}",
            r"n_{hs} = k_{hs} n_{lim}, \quad k_{hs} = 1.5, \; 2 \text{ or } 2.5 \text{ by kind of bearing}",
            r"A_m = \frac{n (D + d) / 2}{10^6}, \quad A_d = \frac{n d}{10^6}",
        ],
    },
    "mechanical/M-3208": {
        "group": "rolling-bearings",
        "slug": "m-3208-grease-life",
        "featured_case": "M-3208-V1",
        "guidance": (
            "Use this to plan when a bearing needs new grease. Grease often gives up long before the steel "
            "does. Heat is its worst enemy: about 15 °C more halves its life. High speed shortens it too. "
            "Refill at a part of the calculated life, a third or a half, since single bearings differ a lot."
        ),
        "formulas_latex": [
            r"DN = \frac{N (d + D)}{2}, \quad u = \frac{k_f DN}{300000}, \quad f_N = 10^{-10^{-6} k_f DN}",
            r"\log L_G = -2.60 + \frac{2450}{t + 273} - 10^{-6} k_f DN, \quad t \ge 70 \text{ °C}",
            r"t_f = c L_G",
            r"t_{max} = \frac{2450}{\log L_w + 2.60 + 10^{-6} k_f DN} - 273",
        ],
    },
    "mechanical/M-3209": {
        "group": "rolling-bearings",
        "slug": "m-3209-bearing-grease-quantity",
        "featured_case": "M-3209-V1",
        "guidance": (
            "Use this to find out how much grease to press into a bearing. Too little lets it run dry, too "
            "much makes it churn and get hot. For the first fill, pack the bearing and leave part of the "
            "housing empty: the faster it runs, the more room it needs. For a refill a small amount is "
            "enough."
        ),
        "formulas_latex": [
            r"G = 0.005 D B \text{ in g}, \; D, B \text{ in mm}",
            r"V_B = \frac{\pi B (D^2 - d^2)}{4000} - \frac{1000 m}{7.85} \text{ in cm}^3",
            r"G_B = \rho V_B, \quad G_1 = 0.3 \rho (V_B + V_H), \quad G_2 = 0.5 \rho (V_B + V_H)",
            r"n \le 0.5 n_g: \; G_H = \left( \tfrac{1}{2} \ldots \tfrac{2}{3} \right) \rho V_H; \quad \text{faster: } \left( \tfrac{1}{3} \ldots \tfrac{1}{2} \right) \rho V_H",
        ],
    },
    "mechanical/M-3212": {
        "group": "rolling-bearings",
        "slug": "m-3212-bearing-ring-fit",
        "featured_case": "M-3212-V1",
        "guidance": (
            "Use this to choose between normal and larger bearing clearance, or to see whether a heavy fit "
            "can crack the ring. About four fifths of the working interference is lost as clearance on a "
            "solid shaft. Take off a few micrometres for the smoothing of the surfaces before you enter the "
            "interference."
        ),
        "formulas_latex": [
            r"\text{inner: } K_r = \frac{D_r^2 + d^2}{D_r^2 - d^2}, \quad K_m = \frac{d^2 + D_m^2}{d^2 - D_m^2}",
            r"\text{inner: } p = \frac{\delta}{d [(K_r + \nu) / E + (K_m - \nu_m) / E_m]}, \quad \sigma_t = p K_r",
            r"\text{outer: } K_r = \frac{d^2 + D_r^2}{d^2 - D_r^2}, \quad K_m = \frac{D_m^2 + d^2}{D_m^2 - d^2}",
            r"\text{outer: } p = \frac{\delta}{d [(K_m + \nu_m) / E_m + (K_r - \nu) / E]}, \quad \sigma_t = |\sigma_r|",
            r"|\sigma_r| = \frac{2 p d^2}{|D_r^2 - d^2|}, \quad \Delta D = \frac{|\sigma_r| D_r}{E}",
            r"G_1 = G_r - \Delta D, \quad \lambda = \frac{\Delta D}{\delta_0}",
        ],
    },
    "mechanical/M-3214": {
        "group": "rolling-bearings",
        "slug": "m-3214-bearing-preload",
        "featured_case": "M-3214-V1",
        "guidance": (
            "Use this for spindles, pinion shafts and wheel hubs. Preload makes the shaft stiffer because "
            "both bearings share an outside force until one of them lifts off. Read one point of the axial "
            "deflection curve from the catalogue. More preload than needed only makes heat and costs life."
        ),
        "formulas_latex": [
            r"k_A = \frac{F_1}{\delta_1^m}, \quad k_B = \frac{F_2}{\delta_2^m}, \quad m = \tfrac{3}{2} \text{ (ball)}, \; 1 \text{ (roller)}",
            r"\delta_A = \left( \frac{F_0}{k_A} \right)^{1/m}, \quad \delta_B = \left( \frac{F_0}{k_B} \right)^{1/m}, \quad \delta_0 = \delta_A + \delta_B",
            r"F_A = k_A (\delta_A + s_a)^m, \quad F_B = k_B (\delta_B - s_a)^m, \quad F_A - F_B = F_a",
            r"F_L = k_A \delta_0^m, \quad F_{0m} = \frac{F_0 F_a}{F_L}, \quad c_a = m F_0 \left( \frac{1}{\delta_A} + \frac{1}{\delta_B} \right)",
            r"\text{spring: } F_A = F_0 + F_a, \quad F_B = F_0, \quad s_a = \left( \frac{F_A}{k_A} \right)^{1/m} - \delta_A, \quad c_a = \frac{m F_0}{\delta_A}",
            r"s_0 = \left( \frac{F_a}{k_A} \right)^{1/m}, \quad r_s = \frac{s_a}{s_0}",
        ],
    },
    "mechanical/M-3215": {
        "group": "rolling-bearings",
        "slug": "m-3215-spring-preload",
        "featured_case": "M-3215-V1",
        "guidance": (
            "Use this for electric motors, fans and spindles whose bearings are pushed together by springs. "
            "The springs keep the balls from skidding and rattling, and heat hardly changes their force. Two "
            "limits set the force: an outside push must not lift the shaft off the fixed bearing, and the "
            "ring that is pushed must slide in its seat."
        ),
        "formulas_latex": [
            r"c = z_s c_s, \quad F_0 = c s, \quad \Delta F = \pm c \alpha_T \Delta T \, l, \; + \text{ for springs outside}",
            r"F_{min} = F_0 + \min(\Delta F, 0) - c t_s, \quad F_{max} = F_0 + \max(\Delta F, 0) + c t_s",
            r"F_A = F_0 + F_{ax}, \quad F_B = F_0, \quad F_L = F_{min} - m a",
            r"F_{A1} = F_{min} + F_{ax} - m a, \quad F_{A2} = F_{max} + F_{ax} + m a",
            r"F_{B1} = F_{min} - \mu_h F_{rB}, \quad F_{B2} = F_{max} + \mu_h F_{rB}",
            r"F_{nA} = 1.216 F_{rA} \tan \alpha, \quad F_{nB} = 1.216 F_{rB} \tan \alpha",
            r"F_n = \max(F_{nA} - F_{ax} + m a, F_{nB} + \mu_h F_{rB}, m a - F_{ax}), \quad s_n = \frac{F_n + F_0 - F_{min}}{c}",
        ],
    },
    "mechanical/M-3216": {
        "group": "rolling-bearings",
        "slug": "m-3216-taper-bore-mounting",
        "featured_case": "M-3216-V1",
        "guidance": (
            "Use this to mount a spherical roller bearing on a taper seat or an adapter sleeve. Measure the "
            "clearance with feeler gauges while you push the ring on, or count the turn of the nut. With a "
            "hydraulic nut the travel says it best. The ring can jump off when the oil goes in to release it, "
            "so leave the nut on."
        ),
        "formulas_latex": [
            r"K_i = \frac{F^2 + d^2}{F^2 - d^2}, \quad K_s = \frac{d^2 + d_h^2}{d^2 - d_h^2}",
            r"\lambda = \frac{2 d F}{(F^2 - d^2)(K_i + K_s)}, \quad \delta = \frac{G_v}{\lambda}",
            r"s = x (\delta + \delta_s), \quad \varphi = 360^\circ \frac{s}{P}, \quad G_1 = G_r - G_v",
            r"p = \frac{\delta E}{d (K_i + K_s)}, \quad \sigma_t = p K_i",
            r"F_a = \pi d B p \left( \mu + \frac{1}{2 x} \right), \quad F_l = \pi d B p \left( \mu - \frac{1}{2 x} \right)",
        ],
    },
    "mechanical/M-3301": {
        "group": "plain-bearings",
        "slug": "m-3301-journal-bearing",
        "featured_case": "M-3301-V1",
        "guidance": (
            "Use this for shafts that run on a full oil film. Take the viscosity at the mean oil temperature, "
            "add half of the temperature rise to the inlet temperature and repeat until both agree. The "
            "smallest film should be several times the roughness of shaft and bearing. An eccentricity of 0.5 "
            "to 0.8 is common."
        ),
        "formulas_latex": [
            r"S = \frac{\mu N}{p_m} \left( \frac{r}{c} \right)^2, \quad N = \frac{n}{60}, \quad r = \frac{D}{2}, \quad p_m = \frac{F}{B D}",
            r"\frac{\partial}{\partial \theta} \left( h^3 \frac{\partial p}{\partial \theta} \right) + r^2 \frac{\partial}{\partial y} \left( h^3 \frac{\partial p}{\partial y} \right) = 6 \mu \omega r^2 \frac{\partial h}{\partial \theta}",
            r"h = c (1 + \varepsilon \cos \theta), \quad h_{min} = c (1 - \varepsilon)",
            r"p = 0 \text{ at } \theta = 0 \text{ and } y = \pm \frac{B}{2}, \quad p = \frac{\partial p}{\partial \theta} = 0 \text{ at } \theta_2",
            r"\varepsilon, \varphi \text{ from the balance of the film forces with } F",
            r"T_f = \frac{2 \pi \mu \omega r^3 B}{c \sqrt{1 - \varepsilon^2}} + \frac{F c \varepsilon \sin \varphi}{2}",
            r"f = \frac{T_f}{F r}, \quad P_f = T_f \omega, \quad \Delta T = \frac{P_f}{\rho c_p Q}",
        ],
    },
    "mechanical/M-3302": {
        "group": "plain-bearings",
        "slug": "m-3302-petroff-friction",
        "featured_case": "M-3302-V1",
        "guidance": (
            "Use this for a first estimate of the drag of a fast, lightly loaded shaft, or of seals and "
            "sleeves that turn in oil. It is the lower limit for the friction with a full film. If the "
            "Sommerfeld number is below 1, the shaft is no longer near the middle; go on with "
            "mechanical/M-3301."
        ),
        "formulas_latex": [
            r"r = \frac{D}{2}, \quad \omega = \frac{\pi n}{30}, \quad \tau = \frac{\mu \omega r}{c}",
            r"F_f = 2 \pi r B \tau, \quad T_f = F_f r = \frac{2 \pi \mu \omega r^3 B}{c}",
            r"P_f = T_f \omega",
            r"p_m = \frac{F}{B D}, \quad He = \frac{\mu N}{p_m}, \quad N = \frac{n}{60}",
            r"S = He \left( \frac{r}{c} \right)^2, \quad f = \frac{F_f}{F} = \frac{2 \pi^2 S c}{r}",
        ],
    },
    "mechanical/M-3303": {
        "group": "plain-bearings",
        "slug": "m-3303-short-bearing",
        "featured_case": "M-3303-V1",
        "guidance": (
            "Use this for narrow bearings, where closed equations are handy and good enough. For a width "
            "above half the diameter, or an eccentricity above 0.8, use mechanical/M-3301, which solves the "
            "film for the real width."
        ),
        "formulas_latex": [
            r"F = \frac{\mu \omega r B^3}{4 c^2} \cdot \frac{\varepsilon}{(1 - \varepsilon^2)^2} \sqrt{16 \varepsilon^2 + \pi^2 (1 - \varepsilon^2)}, \text{ solved for } \varepsilon",
            r"h_{min} = c (1 - \varepsilon), \quad \tan \varphi = \frac{\pi \sqrt{1 - \varepsilon^2}}{4 \varepsilon}",
            r"S = \frac{\mu N}{p_m} \left( \frac{r}{c} \right)^2, \quad S_s = S \left( \frac{B}{D} \right)^2, \quad p_m = \frac{F}{B D}",
            r"p_{max} = \frac{3 \mu \omega \varepsilon B^2}{4 c^2} \cdot \frac{\sin \theta_m}{(1 + \varepsilon \cos \theta_m)^3}",
            r"\cos \theta_m = \frac{1 - \sqrt{1 + 24 \varepsilon^2}}{4 \varepsilon}",
            r"T_f = \frac{2 \pi \mu \omega r^3 B}{c \sqrt{1 - \varepsilon^2}}, \quad f = \frac{T_f}{F r}",
            r"Q = \omega r B c \varepsilon, \quad P_f = T_f \omega, \quad \Delta T = \frac{P_f}{\rho c_p Q}",
        ],
    },
    "mechanical/M-3306": {
        "group": "plain-bearings",
        "slug": "m-3306-journal-heat-balance",
        "featured_case": "M-3306-V1",
        "guidance": (
            "Use this when you do not know how hot a plain bearing will run. Friction heats the oil, the oil "
            "gets thinner, and thinner oil rubs less, so the bearing finds its own balance. A slow bearing "
            "can give its heat to the air. A fast one needs a flow of cool oil. Check the thinnest film at "
            "the temperature found here."
        ),
        "formulas_latex": [
            r"\text{air: } P_f = k A (t_f - t_a)",
            r"\text{oil: } P_f = \rho c_p Q (t_{out} - t_{in}), \quad t_f = \frac{t_{in} + t_{out}}{2}",
            r"Q = Q_{side} + Q_p",
            r"\mu = \rho \nu(t_f), \quad \log \log (\nu + 0.7) = A_{\nu} - B_{\nu} \log T",
            r"F = \mu \omega \frac{D}{2} B \left( \frac{D}{2 c} \right)^2 F^*\!\left( \varepsilon, \frac{B}{D} \right), \quad P_f = \frac{f F \omega D}{2}",
            r"h_{min} = c (1 - \varepsilon)",
        ],
    },
    "mechanical/M-3307": {
        "group": "plain-bearings",
        "slug": "m-3307-mixed-friction-speed",
        "featured_case": "M-3307-V1",
        "guidance": (
            "Use this for turbines on turning gear, slow rolls and machines that start and stop often. Below "
            "the transition speed the film is thinner than the roughness and the surfaces rub. A working "
            "speed of at least one and a half times the transition speed leaves room for hot oil and a shaft "
            "that is not quite straight."
        ),
        "formulas_latex": [
            r"h_{lim} = \Lambda \sqrt{R_{q1}^2 + R_{q2}^2} + s",
            r"\varepsilon_{tr} = 1 - \frac{h_{lim}}{c}",
            r"\omega_{tr} = \frac{F}{\mu \frac{D}{2} B \left( \frac{D}{2 c} \right)^2 F^*(\varepsilon_{tr}, B / D)}, \quad n_{tr} = \frac{30 \omega_{tr}}{\pi}",
            r"u_{tr} = \frac{\omega_{tr} D}{2}, \quad p_m = \frac{F}{B D}, \quad F_{tr} = \frac{F n}{n_{tr}}",
            r"F^*: \text{ film force from the Reynolds equation}",
        ],
    },
    "mechanical/M-3308": {
        "group": "plain-bearings",
        "slug": "m-3308-bearing-clearance",
        "featured_case": "M-3308-V1",
        "guidance": (
            "Use this to put the tolerance of the shaft on the drawing once you know how much clearance the "
            "oil film needs. The bore keeps its nominal size, and the shaft is made smaller. Then check the "
            "clearance at the working temperature. A hot shaft in a cooler bearing grows into the gap, and "
            "the bearing can seize when the machine starts."
        ),
        "formulas_latex": [
            r"S_m = \psi_m D, \quad e_s = -\left(S_m - \frac{T_B + T_S}{2}\right) \text{ rounded to } 1 \; \mu \text{m}, \quad e_i = e_s - T_S",
            r"S_{min} = -e_s, \quad S_{max} = T_B - e_i, \quad \psi_{min} = \frac{S_{min}}{D}, \quad \psi_{max} = \frac{S_{max}}{D}",
            r"10^3 \psi_n = 0.56, 0.8, 1.12, 1.32, 1.6, 1.9, 2.24, 3.15",
            r"\Delta S = D \left(\alpha_B (t_B - 20) - \alpha_S (t_S - 20)\right)",
            r"S_{wmin} = S_{min} + \Delta S, \; S_{wmax} = S_{max} + \Delta S",
        ],
    },
    "mechanical/M-3313": {
        "group": "plain-bearings",
        "slug": "m-3313-inclined-pad",
        "featured_case": "M-3313-V1",
        "guidance": (
            "Use this for thrust bearings and slides with fixed wedge faces. The taper works best when it is "
            "about 1 to 1.5 times the smallest film, so the wedge is only a few hundredths of a millimetre "
            "deep. Such a bearing needs a full film before it is loaded; add a flat land if it starts under "
            "load."
        ),
        "formulas_latex": [
            r"h = h_{min} + s_h \left( 1 - \frac{x}{L} \right), \quad m = \frac{s_h}{h_{min}}",
            r"\frac{\partial}{\partial x} \left( h^3 \frac{\partial p}{\partial x} \right) + \frac{\partial}{\partial y} \left( h^3 \frac{\partial p}{\partial y} \right) = 6 \mu v \frac{\partial h}{\partial x}, \quad p = 0 \text{ at the edges}",
            r"F_1 = \iint p \, dx \, dy, \quad F_z = z F_1, \quad p_m = \frac{F_1}{L B}",
            r"x_c = \frac{1}{F_1} \iint p x \, dx \, dy",
            r"F_f = z \left[ \frac{\mu v L B \ln(1 + m)}{m h_{min}} + \frac{F_1 s_h}{2 L} \right]",
            r"f = \frac{F_f}{F_z}, \quad P_f = F_f v",
            r"Q_s = Q_1 - Q_2, \quad \Delta T = \frac{2 P_f}{\rho c_p (Q_1 + Q_2)}",
        ],
    },
    "mechanical/M-3314": {
        "group": "plain-bearings",
        "slug": "m-3314-squeeze-film",
        "featured_case": "M-3314-V1",
        "guidance": (
            "Use this to see how long an oil film lasts when a machine stops or a shock load comes, or how "
            "long plates stick apart when they close. The time grows with the fourth power of the size and "
            "only slowly with the start film: the last few micrometres take almost all of it. Oil grooves "
            "make the time much shorter."
        ),
        "formulas_latex": [
            r"F = \frac{K \mu V}{h^3}, \quad t_s = \frac{\mu K}{2 F} \left( \frac{1}{h_2^2} - \frac{1}{h_1^2} \right)",
            r"\frac{1}{h_e^2} = \frac{1}{h_1^2} + \frac{2 F t}{\mu K}",
            r"\text{disc: } K = \frac{3 \pi R^4}{2}, \quad p_{max} = 2 p_m, \quad R = \frac{D}{2}",
            r"\text{ring: } K = \frac{3 \pi}{2} \left[ R^4 - r^4 - \frac{(R^2 - r^2)^2}{\ln(R / r)} \right], \quad r = \frac{d}{2}",
            r"\text{rectangle: } K = a^3 b \left[ 1 - \frac{192 a}{\pi^5 b} \sum_n \frac{1}{n^5} \tanh \frac{n \pi b}{2 a} \right]",
            r"a = \min(L, B), \quad b = \max(L, B), \quad n = 1, 3, 5, \dots",
        ],
    },
    "mechanical/M-3401": {
        "group": "plain-bearings",
        "slug": "m-3401-hydrostatic-pad",
        "featured_case": "M-3401-V1",
        "guidance": (
            "Use this for slides, turntables and lifting pads that must float at any speed. A recess of about "
            "half the pad diameter needs the least pump power. With a restrictor, choose the supply pressure "
            "about twice the recess pressure. Then size the restrictor with mechanical/M-3403."
        ),
        "formulas_latex": [
            r"a_f = \frac{1 - (d / D)^2}{2 \ln(D / d)}, \quad p_m = \frac{4 F}{\pi D^2}, \quad p_r = \frac{p_m}{a_f}",
            r"Q_0 = \frac{\pi h_0^3 p_r}{6 \mu \ln(D / d)}",
            r"\text{constant flow: } k = \frac{3 F}{h_0}, \quad p_s = p_r",
            r"\text{capillary: } k = \frac{3 F (1 - \beta)}{h_0}, \quad \beta = \frac{p_r}{p_s}",
            r"\text{orifice: } k = \frac{6 F (1 - \beta)}{(2 - \beta) h_0}",
            r"P_p = p_s Q_0, \quad P = P_p + P_f",
            r"T_f = \frac{\pi \mu \omega (D^4 - d^4)}{32 h_0}, \quad P_f = T_f \omega, \quad \omega = \frac{\pi n}{30}",
        ],
    },
    "mechanical/M-3403": {
        "group": "plain-bearings",
        "slug": "m-3403-hydrostatic-restrictor",
        "featured_case": "M-3403-V1",
        "guidance": (
            "Use this after mechanical/M-3401 gives the flow of a recess. A capillary keeps the film "
            "thickness the same when the oil gets warmer, because its flow follows the viscosity like that of "
            "the bearing. An orifice is stiffer and shorter but reacts to temperature. Filter the oil well."
        ),
        "formulas_latex": [
            r"\Delta p = p_s - p_r, \quad \beta = \frac{p_r}{p_s}",
            r"\text{capillary: } Q_0 = \frac{\pi d_0^4 \Delta p}{128 \mu l}, \quad Re = \frac{4 \rho Q_0}{\pi d_0 \mu}",
            r"\text{orifice: } Q_0 = C_d \frac{\pi d_0^2}{4} \sqrt{\frac{2 \Delta p}{\rho}}, \quad Re = \frac{d_0 \sqrt{2 \rho \Delta p}}{\mu}",
            r"v = \frac{4 Q_0}{\pi d_0^2}, \quad P_v = \Delta p Q_0",
        ],
    },
    "mechanical/M-3404": {
        "group": "plain-bearings",
        "slug": "m-3404-pv-check",
        "featured_case": "M-3404-V1",
        "guidance": (
            "Use this for bushes and washers that run dry, greased or slowly in oil. Pressure limits wear and "
            "creep, and pv limits the heat. All three values have to stay below the limits of the material. "
            "If pv is too high, a wider bush helps; a larger diameter does not, because the speed rises with "
            "it."
        ),
        "formulas_latex": [
            r"\text{bush: } p = \frac{F}{d B}, \quad d_m = d",
            r"\text{thrust washer: } p = \frac{4 F}{\pi (D^2 - d^2)}, \quad d_m = \frac{D + d}{2}",
            r"\text{turning: } v = \frac{\pi d_m n}{60}; \quad \text{swinging: } v = \pi d_m \cdot \frac{4 \beta}{360^{\circ}} \cdot f_s",
            r"u_p = \frac{p}{p_{zul}}, \quad u_v = \frac{v}{v_{zul}}, \quad u_{pv} = \frac{p v}{pv_{zul}}",
            r"B_{req} = \max \left( \frac{F}{d p_{zul}}, \frac{F v}{d \, pv_{zul}} \right)",
            r"T_f = \frac{\mu F d_m}{2}, \quad P_f = \mu F v",
        ],
    },
    "mechanical/M-3406": {
        "group": "plain-bearings",
        "slug": "m-3406-plastic-plain-bearing",
        "featured_case": "M-3406-P1",
        "guidance": (
            "Use this for a nylon or other plastic bush on a steel shaft. The plastic carries heat away "
            "badly, so the temperature sets the limit, not the pressure. Bore the housing as given, so that "
            "the bush still has play when it is damp and warm."
        ),
        "formulas_latex": [
            r"p = \frac{F}{d l}, \quad v = \pi d n, \quad Q = \mu F v",
            r"k = \frac{373}{s} \cdot \frac{\lambda}{0.23} + \frac{373 \cdot 8.33}{l}",
            r"\Delta\theta = \frac{Q}{k d l}, \quad \theta = \theta_0 + \Delta\theta, \quad pv_{max} = \frac{k (\theta_{max} - \theta_0)}{\mu}",
            r"h_0 = 0.004 d, \quad h_1 = 3 s \left( \varepsilon + \alpha (\theta - 20) \right), \quad h = h_0 + h_1, \quad D = d + 2 s + h",
        ],
    },
    "mechanical/M-3407": {
        "group": "plain-bearings",
        "slug": "m-3407-sintered-bearing",
        "featured_case": "M-3407-V1",
        "guidance": (
            "Use this for small bushings that hold their oil in the pores of the metal and need no grease "
            "nipple. Bronze suits fast and light work, iron suits slow and heavy work. The faster the shaft "
            "turns, the less pressure the oil film stands. If the load is too high, make the bearing longer "
            "first. Heat drives the oil out, so keep it cool."
        ),
        "formulas_latex": [
            r"p = \frac{F}{d L}, \quad v = \frac{\pi d n}{60000}, \quad pv = p v",
            r"\text{copper base: } p_{zul} = 14, 3.5, 2.5, 1.75 \text{ MPa up to } v = 0.25, 0.5, 0.75, 1 \text{ m/s}",
            r"\text{iron base: } p_{zul} = 21.6, 4.9, 2.9, 2.2 \text{ MPa up to } v = 0.25, 0.5, 0.75, 1 \text{ m/s}",
            r"v > 1 \text{ m/s}: \; p_{zul} = \frac{1.77}{v}",
            r"\text{slow and intermittent: } 21 \text{ or } 49 \text{ MPa}; \quad \text{static: } 35 \text{ or } 100 \text{ MPa}",
            r"F_{zul} = p_{zul} d L, \quad L_{req} = \frac{F}{d p_{zul}}",
        ],
    },
    "mechanical/M-3409": {
        "group": "plain-bearings",
        "slug": "m-3409-bush-bore-shrink",
        "featured_case": "M-3409-V1",
        "guidance": (
            "Use this to choose the bore of a bush so that the clearance is right after pressing in. Run it "
            "with the largest and the smallest interference of the fit. Thin bushes in stiff housings pass on "
            "80 to 100 % of the interference to the bore. For light metal housings check the warm state too: "
            "the bush can get loose."
        ),
        "formulas_latex": [
            r"\delta_T = \delta + (\alpha_b - \alpha_h) \Delta T D, \quad q = \frac{d}{D}, \quad Q = \frac{D}{D_h}",
            r"p = \frac{\delta_T}{D} \left[ \frac{1}{E_b} \left( \frac{1 + q^2}{1 - q^2} - \nu_b \right) + \frac{1}{E_h} \left( \frac{1 + Q^2}{1 - Q^2} + \nu_h \right) \right]^{-1}",
            r"\Delta d = \frac{2 p d}{E_b (1 - q^2)}, \quad \kappa = \frac{\Delta d}{\delta}",
            r"d_1 = d (1 + \alpha_b \Delta T) - \Delta d, \quad s = d_1 - d_s (1 + \alpha_s \Delta T)",
            r"\sigma_b = \frac{2 p}{1 - q^2}, \quad \sigma_h = \frac{p (1 + Q^2)}{1 - Q^2}, \quad u = \frac{\sigma_b}{R_e}",
        ],
    },
    "mechanical/M-3410": {
        "group": "plain-bearings",
        "slug": "m-3410-sliding-guide",
        "featured_case": "M-3410-V1",
        "guidance": (
            "Use this for slides, sliding gates, press rams and drawers. Every guide jams when the drive "
            "pushes too far beside it, however hard you push; more force does not help. Make the guide longer "
            "or bring the drive closer. Because the slide tilts, the pressure at its edges is much higher "
            "than the mean value."
        ),
        "formulas_latex": [
            r"Q = F_p + R, \quad M = M_0 + W x_W + Q e",
            r"|M| \le \frac{|W| L}{6}: \; R = \mu |W|",
            r"\text{else: } R = \frac{6 \mu |M|}{L^3} \left[ \left( \tfrac{L}{2} + x_0 \right)^2 + \left( \tfrac{L}{2} - x_0 \right)^2 \right], \; x_0 = \frac{|W| L^2}{12 |M|}",
            r"S_j = \frac{L}{3 \mu e}",
            r"p_m = \frac{|W|}{L b}, \quad p_{max} = p_m + \frac{6 |M|}{b L^2}, \quad p_g = \frac{6 |M|}{b L^2} - p_m \ge 0",
            r"pv = p_{max} v, \quad P_R = R v, \quad U = \frac{p_{max}}{p_{zul}}",
        ],
    },
    "mechanical/M-3501": {
        "group": "linear-motion",
        "slug": "m-3501-linear-guide-life",
        "featured_case": "M-3501-V1",
        "guidance": (
            "Use this to size the rails of a machine slide. Take the load on one carriage, not on the whole "
            "table. Shocks and vibration cost a lot: doubling the load cuts the life of a ball guide to an "
            "eighth. Check whether the maker rates the guide for 50 or for 100 km, since the numbers are not "
            "alike."
        ),
        "formulas_latex": [
            r"f = \frac{f_H f_T f_C}{f_W}",
            r"L = L_0 \left( \frac{f C}{P} \right)^p, \quad p = 3 \text{ (balls)}, \; \tfrac{10}{3} \text{ (rollers)}, \quad L_{10} = L_0 \left( \frac{C}{P} \right)^p",
            r"v_m = 2 s n, \quad L_h = \frac{1000 L}{60 v_m}",
            r"C_{req} = \frac{P}{f} \left( \frac{L_w}{L_0} \right)^{1/p}, \quad C' = C \left( \frac{L_0}{L_0'} \right)^{1/p}",
            r"S_0 = \frac{f_H f_T f_C C_0}{P_{max}}",
        ],
    },
    "mechanical/M-3503": {
        "group": "linear-motion",
        "slug": "m-3503-linear-carriage-loads",
        "featured_case": "M-3503-V1",
        "guidance": (
            "Use this to choose the size and the spacing of the carriages of a machine table. Run it once for "
            "each load case: steady running, speeding up with the inertia force at the centre of gravity, and "
            "working. A longer spacing lowers the load from tilting. Put the drive close to the line of the "
            "forces."
        ),
        "formulas_latex": [
            r"F_D = -\sum F_{xj}",
            r"M_x = \sum (y_j F_{zj} - z_j F_{yj}), \quad M_y = \sum (z_j F_{xj} - x_j F_{zj}) + z_D F_D",
            r"M_z = \sum (x_j F_{yj} - y_j F_{xj}) - y_D F_D",
            r"V_i = c_0 + c_1 x_i + c_2 y_i",
            r"\sum V_i = \sum F_{zj}, \quad \sum V_i y_i = M_x, \quad \sum V_i x_i = -M_y",
            r"H_i = h_0 + h_1 x_i, \quad \sum H_i = \sum F_{yj}, \quad \sum H_i x_i = M_z",
            r"P = \max(|V_i| + |H_i|), \quad S_0 = \frac{C_0}{P}, \quad L = L_0 \left( \frac{C}{P} \right)^p",
            r"p = 3 \text{ (ball)}, \quad p = \frac{10}{3} \text{ (roller)}",
        ],
    },
    "mechanical/M-3506": {
        "group": "linear-motion",
        "slug": "m-3506-planetary-roller-screw",
        "featured_case": "M-3506-H1",
        "guidance": (
            "Use this when a ball screw is too weak or too slow and a roller screw is planned. Take the load "
            "ratings from the catalogue. Look at the life, the torque and the heat first, then at the speed "
            "of the nut, the critical speed and the buckling of the shaft. A vertical axis needs a brake that "
            "holds the holding torque."
        ),
        "formulas_latex": [
            r"L_{10} = \left( \frac{C_a}{F_m} \right)^3 \cdot 10^6, \quad F_m = \frac{F_{min} + 2 F}{3}",
            r"\eta = \frac{1}{1 + \pi d_0 \mu / P_h}, \quad \eta_p = 0.9 \, \eta, \quad \mu = 0.010 \ (\alpha \le 7^\circ),\ 0.007 \alpha - 0.04 \ (\alpha > 7^\circ)",
            r"T = \frac{F P_h}{2000 \pi \eta_p} + \frac{F_{pr} P_h}{1000 \pi} \left( \frac{1}{\eta_p} - 1 \right), \quad P = \frac{\pi n T}{30000}",
            r"T_B = \frac{F P_h}{2000 \pi} \left( 2 - \frac{1}{\eta} \right)",
            r"n_{cr} = 490 \cdot 10^5 \, \frac{f_1 d_2}{l_1^2}, \quad n_p = 0.8 \, n_{cr}",
            r"F_c = \frac{34000 \, f_3 d_2^4}{l_2^2}, \quad R_s = \frac{165 \, d_2^2}{l_2}",
        ],
    },
    "mechanical/M-3507": {
        "group": "linear-motion",
        "slug": "m-3507-ball-spline-life",
        "featured_case": "M-3507-V3",
        "guidance": (
            "Use this for shafts that slide along their nut and carry torque at once, as in robots and "
            "drilling heads. If torque acts alone, compare it with the torque rating. If a side load joins "
            "it, both are turned into one equal side load. A tilting moment on a single nut is hard on the "
            "balls; two nuts apart from each other take it far better."
        ),
        "formulas_latex": [
            r"P_E = P_r + K M + \frac{4 T}{i d_p \cos \alpha}",
            r"\text{torque alone: } L_{10} = 50 \left( \frac{C_T}{T} \right)^3 \text{ km}; \quad \text{otherwise } 50 \left( \frac{C}{P_E} \right)^3 \text{ km}",
            r"L = L_{10} \left( \frac{f_T f_C}{f_W} \right)^3",
            r"S_0 = \frac{f_T f_C C_{0T}}{k_{max} T} \text{ or } \frac{f_T f_C C_0}{k_{max} P_E}",
            r"v_m = 2 s n, \quad L_h = \frac{1000 L}{60 v_m}",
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
    "mechanical/M-4004": {
        "group": "cylindrical-gears",
        "slug": "m-4004-internal-gear-pair",
        "featured_case": "M-4004-V1",
        "guidance": (
            "Use this for planetary gears, ring gears and compact drives with a pinion inside. The pair needs "
            "little space, turns both ways alike and has more teeth in contact than an outside pair. The tips "
            "of a ring gear must often be cut back, because the involute ends at the base circle. Check the "
            "pair for tip interference as well."
        ),
        "formulas_latex": [
            r"d = \frac{z m_n}{\cos \beta}, \quad d_b = d \cos \alpha_t, \quad \tan \alpha_t = \frac{\tan \alpha_n}{\cos \beta}",
            r"\text{inv} \, \alpha_{wt} = \text{inv} \, \alpha_t + \frac{2 \tan \alpha_n (x_2 - x_1)}{z_2 - z_1}",
            r"a_w = \frac{d_{b2} - d_{b1}}{2 \cos \alpha_{wt}}",
            r"D_{a1} = d_1 + 2 m_n (h_a^* + x_1), \quad D_{a2} = d_2 - 2 m_n (h_a^* - x_2)",
            r"d_{f1} = d_1 - 2 m_n (h_f^* - x_1), \quad d_{f2} = d_2 + 2 m_n (h_f^* + x_2)",
            r"\varepsilon_{\alpha} = \frac{\sqrt{D_{a1}^2 - d_{b1}^2} - \sqrt{D_{a2}^2 - d_{b2}^2} + 2 a_w \sin \alpha_{wt}}{2 p_{bt}}",
            r"p_{bt} = \frac{\pi m_n \cos \alpha_t}{\cos \beta}, \quad \varepsilon_{\gamma} = \varepsilon_{\alpha} + \frac{b \sin \beta}{\pi m_n}",
            r"d_{w1} = \frac{2 a_w z_1}{z_2 - z_1}, \quad d_{w2} = d_{w1} + 2 a_w, \quad u = \frac{z_2}{z_1}",
            r"c_1 = \frac{d_{f2} - D_{a1}}{2} - a_w, \quad c_2 = \frac{D_{a2} - d_{f1}}{2} - a_w",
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
    "mechanical/M-4010": {
        "group": "cylindrical-gears",
        "slug": "m-4010-internal-gear-interference",
        "featured_case": "M-4010-V1",
        "guidance": (
            "Use this when the pinion has nearly as many teeth as the ring gear. Three things can go wrong: "
            "the ring tip touches the pinion below its involute, the tips cut into each other away from the "
            "mesh, or the gears run well but the pinion can only be put in from the side. Shorter teeth, a "
            "larger pressure angle or profile shift on the ring help."
        ),
        "formulas_latex": [
            r"\Delta g = \frac{\sqrt{d_{a2}^2 - d_{b2}^2}}{2} - a_w \sin \alpha_{wt}, \quad d_{a2min} = \sqrt{d_{b2}^2 + 4 a_w^2 \sin^2 \alpha_{wt}}",
            r"\cos \theta_1 = \frac{r_{a2}^2 - r_{a1}^2 - a_w^2}{2 a_w r_{a1}}, \quad \cos \theta_2 = \frac{r_{a2}^2 - r_{a1}^2 + a_w^2}{2 a_w r_{a2}}",
            r"\Delta \theta = \theta_1 + \text{inv} \, \alpha_{a1} - \text{inv} \, \alpha_{wt} - \frac{z_2}{z_1} (\theta_2 + \text{inv} \, \alpha_{a2} - \text{inv} \, \alpha_{wt})",
            r"\sin^2 \varphi_2 = \frac{(r_{a1} / r_{a2})^2 - k^2}{1 - k^2}, \quad k = \frac{z_1}{z_2}, \quad \sin \varphi_1 = \frac{r_{a2}}{r_{a1}} \sin \varphi_2",
            r"\Delta \varphi = \varphi_1 - \psi_1 - \frac{\varphi_2 - \psi_2}{k}",
            r"\psi_1: \text{ half tip angle of pinion tooth}, \quad \psi_2: \text{ half tip angle of ring space}",
            r"\cos \alpha_a = \frac{d_b}{d_a}, \quad i_r = 1 \text{ if } \Delta g \ge 0, \Delta \theta \ge 0; \quad i_a = 1 \text{ if } \Delta \varphi \ge 0",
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
    "mechanical/M-4013": {
        "group": "cylindrical-gears",
        "slug": "m-4013-gear-root-fillet",
        "featured_case": "M-4013-V1",
        "guidance": (
            "Use this to see the foot of a gear tooth as the hob leaves it. The involute does not reach down "
            "to the root circle: below its starting diameter lies the fillet, and the tip of the mating tooth "
            "must not touch it. A large rounding on the tool makes a strong tooth. With few teeth the tool "
            "cuts into the flank; shift the profile outwards to avoid that."
        ),
        "formulas_latex": [
            r"r = \frac{z m}{2}, \quad h = (h_f^* - x - \rho_f^*) m, \quad \rho_f = \rho_f^* m, \quad d_f = 2 (r - h - \rho_f)",
            r"h_{Ff} = h + \rho_f \sin \alpha, \quad x_{min} = x + \frac{h_{Ff}}{m} - \frac{z \sin^2 \alpha}{2}",
            r"d_{Ff} = 2 \sqrt{r_b^2 + \left( r \sin \alpha - \frac{h_{Ff}}{\sin \alpha} \right)^2}; \quad \text{if undercut: crossing point}",
            r"\rho(\psi) = \rho_f + \frac{h^2}{\sin \psi (h + r \sin^2 \psi)}, \quad \rho_0 = \rho_f + \frac{h^2}{h + r}",
            r"s_{Fn}, \rho_F, d_{Fn}: \text{ point of the fillet with a tangent at } 30^\circ",
            r"q_s = \frac{s_{Fn}}{2 \rho_F}, \quad c_F = \frac{d_{Nf} - d_{Ff}}{2}",
        ],
    },
    "mechanical/M-4014": {
        "group": "gear-measurement",
        "slug": "m-4014-gear-backlash",
        "featured_case": "M-4014-P1",
        "guidance": (
            "Use this to see whether two gears will turn freely and how much play they will have. The teeth "
            "are made a little thinner than half the pitch, and the bores are never quite at the right "
            "distance. Both decide the play. If the smallest value is not above zero, the gears can jam. Add "
            "the errors of axes and teeth to compare with what the inspector will measure."
        ),
        "formulas_latex": [
            r"S_e = \frac{A_1 + A_2}{\cos \beta}, \quad S_i = \frac{A_1 - T_1 + A_2 - T_2}{\cos \beta}",
            r"j_{ai} = 2 A_{ai} \frac{\tan \alpha}{\cos \beta}, \quad j_{ae} = 2 A_{ae} \frac{\tan \alpha}{\cos \beta}",
            r"j_{min} = -S_e + j_{ai}, \quad j_{max} = -S_i + j_{ae}, \quad \Delta j = j_{max} - j_{min}",
            r"j_n = j \cos \alpha \cos \beta",
            r"j_{\Sigma} = f_{\Sigma} \frac{b}{L_G}, \quad j_{a,min} = -S_e - \sqrt{j_{ai}^2 + j_{\Sigma}^2 + j_{F1}^2 + j_{F2}^2}",
            r"j_{a,max} = -S_i \pm \sqrt{|P|}, \quad P = -j_{ae}^2 + j_{\Sigma}^2 + \frac{j_{F1}^2 + j_{F2}^2}{4}",
            r"\text{sign before the root} = \text{sign of } P",
        ],
    },
    "mechanical/M-4016": {
        "group": "cylindrical-gears",
        "slug": "m-4016-tip-shortening",
        "featured_case": "M-4016-V1",
        "guidance": (
            "Use this for gear pairs with profile shift on both gears. Their shafts move apart less than the "
            "teeth grow, so the tips come too close to the root of the other gear. Turn a little off both "
            "tips to get the clearance back. The price is a shorter contact, so look at the contact ratio. A "
            "small shortening can be left out."
        ),
        "formulas_latex": [
            r"d_{a,0} = d + 2 m_n (h_a^* + x), \quad d_f = d - 2 m_n (h_f^* - x), \quad d = \frac{z m_n}{\cos \beta}",
            r"d_{a1} = \min[d_{a1,0}, 2 (a - c^* m_n) - d_{f2}], \quad d_{a2} = \min[d_{a2,0}, 2 (a - c^* m_n) - d_{f1}]",
            r"k_1 = \frac{d_{a1,0} - d_{a1}}{2 m_n}, \quad c_1 = a - \frac{d_{a1} + d_{f2}}{2}",
            r"k = x_1 + x_2 - \frac{a - (d_1 + d_2) / 2}{m_n}",
            r"\varepsilon_{\alpha} = \frac{1}{p_{bt}} \left[ \frac{\sqrt{d_{a1}^2 - d_{b1}^2} + \sqrt{d_{a2}^2 - d_{b2}^2}}{2} - a \sin \alpha_{wt} \right]",
            r"\cos \alpha_{wt} = \frac{d_{b1} + d_{b2}}{2 a}, \quad \mathrm{inv} \, \alpha_{wt} = \mathrm{inv} \, \alpha_t + \frac{2 (x_1 + x_2) \tan \alpha_n}{z_1 + z_2}",
        ],
    },
    "mechanical/M-4017": {
        "group": "cylindrical-gears",
        "slug": "m-4017-gear-crowning",
        "featured_case": "M-4017-V1",
        "guidance": (
            "Use this to choose how much to take off the teeth so that they do not carry on their ends. "
            "Shafts bend and teeth are never quite straight, so the load wanders to one end. A slightly "
            "barrel-shaped tooth, or thinner ends, keeps it in the middle. These are guide values for gears "
            "of ordinary size. Too much relief makes the remaining width carry too much."
        ),
        "formulas_latex": [
            r"C_0 = 0.5 (f_{sh} + f_{H\beta}), \; C_{\beta} = \max(k \min(C_0, 40 \; \mu \text{m}), 10 \; \mu \text{m})",
            r"\text{stiff: } C_0 = 0.5 f_{H\beta}, \; C_{\beta} = \max(k \min(C_0, 25 \; \mu \text{m}), 10 \; \mu \text{m})",
            r"C_I = k (f_{sh} + 1.5 f_{H\beta}) \text{ through hardened, half of it surface hardened}",
            r"\text{stiff: } C_I = C_{\beta}",
            r"k = 0.65 \text{ for high-speed precision gears, otherwise } 1",
            r"\text{constant load and fast: } b_I = \min(0.1 b, m_n); \; \text{else } 0.2 b; \; b_{red} = b - 2 b_I",
            r"\delta = \frac{F_m}{b c_{\gamma}}, \quad \text{usual: } C = 3 \delta \text{ to } 4 \delta, \; b_{red2} = 0.75 b",
            r"\text{precise: } C = 2 \delta \text{ to } 3 \delta, \; b_{red2} = 0.85 b",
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
    "mechanical/M-4104": {
        "group": "cylindrical-gears",
        "slug": "m-4104-gear-flank-tolerances",
        "featured_case": "M-4104-P1",
        "guidance": (
            "Use this when a drawing names a flank tolerance class after ISO 1328-1:2013 and you need the "
            "permitted deviations, or to choose a class. A step of two classes doubles the tolerances. For "
            "blank and bore go on with M-4108."
        ),
        "formulas_latex": [
            r"d = \frac{m_n z}{\cos \beta}, \quad q = \sqrt{2}^{\,A - 5}",
            r"f_{pT} = \left( 0.001 d + 0.4 m_n + 5 \right) q, \quad F_{pT} = \left( 0.002 d + 0.55 \sqrt{d} + 0.7 m_n + 12 \right) q",
            r"f_{H\alpha T} = \left( 0.4 m_n + 0.001 d + 4 \right) q, \quad f_{f\alpha T} = \left( 0.55 m_n + 5 \right) q, \quad F_{\alpha T} = \sqrt{f_{H\alpha T}^2 + f_{f\alpha T}^2}",
            r"f_{H\beta T} = \left( 0.05 \sqrt{d} + 0.35 \sqrt{b} + 4 \right) q, \quad f_{f\beta T} = \left( 0.07 \sqrt{d} + 0.45 \sqrt{b} + 4 \right) q, \quad F_{\beta T} = \sqrt{f_{H\beta T}^2 + f_{f\beta T}^2}",
            r"F_{rT} = 0.9 F_{pT}, \quad f_{uT} = \sqrt{2} f_{pT}",
            r"F_{pkT} = f_{pT} + \frac{4 k}{z} \left( 0.001 d + 0.55 \sqrt{d} + 0.3 m_n + 7 \right) q",
        ],
    },
    "mechanical/M-4105": {
        "group": "cylindrical-gears",
        "slug": "m-4105-radial-composite-tolerance",
        "featured_case": "M-4105-H1",
        "guidance": (
            "Use this for small gears that are checked by rolling them against a master gear. Enter the "
            "measured values to see which class the gear reaches. The class numbers R30 to R50 have nothing "
            "to do with the classes 1 to 11 of part 1."
        ),
        "formulas_latex": [
            r"z_c = \min(z, 200), \quad d = \frac{m_n z}{\cos \beta}",
            r"R_x = 5 \left( 1 - 1.12^{(1 - z_c) / 1.12} \right)",
            r"F_0 = \left( \frac{0.08 z_c m_n}{\cos \beta} + 64 \right) 2^{(R - 44) / 4}, \quad f_0 = \frac{F_0}{2^{R_x / 4}}",
            r"\frac{z_k}{z} \le \frac{2}{3}: \quad F_0 \left( (1 - u) 2^{-R_x / 4} + u \right), \quad u = \frac{1.5 (z_k - 1)}{z}",
            r"F_{idT} = \operatorname{round}(F_0), \quad f_{idT} = \operatorname{round}(f_0)",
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
    "mechanical/M-4202": {
        "group": "cylindrical-gears",
        "slug": "m-4202-tooth-bending",
        "featured_case": "M-4202-V1",
        "guidance": (
            "Use this for a first size of a gear, for hand drives and for plastic or cast gears without a "
            "full rating. The form factor comes from the real tooth outline, so profile shift and other racks "
            "are covered. Check the flanks with mechanical/M-4203 as well; hardened gears usually fail at the "
            "root, soft ones at the flank."
        ),
        "formulas_latex": [
            r"F_0 = \frac{2 T}{d}, \quad d = \frac{z m_n}{\cos \beta}, \quad z_v = \frac{z}{\cos^2 \beta_b \cos \beta}",
            r"\varphi_L = \tan \alpha_L - \frac{s_b}{d_b}, \quad h_L = \frac{d_b}{2 \cos \varphi_L}",
            r"\tan \alpha_L = \frac{\sqrt{d_a^2 - d_b^2}}{d_b}, \quad \text{single contact: less } (\varepsilon_{\alpha} - 1) \frac{2 \pi}{z_v}",
            r"\text{weakest section: smallest } \frac{s^2}{h} \text{ along the outline}",
            r"Y = \frac{s_F^2}{6 h_F m_n}, \quad Y_F = \frac{\cos \varphi_L}{Y \cos \alpha_n}",
            r"\sigma_b = \frac{K F_0 Y_F}{b m_n}, \quad T_{zul} = T \frac{\sigma_{zul}}{\sigma_b}, \quad b_{req} = b \frac{\sigma_b}{\sigma_{zul}}",
        ],
    },
    "mechanical/M-4203": {
        "group": "cylindrical-gears",
        "slug": "m-4203-tooth-contact",
        "featured_case": "M-4203-V1",
        "guidance": (
            "Use this for a first size of centre distance and face width. The pressure depends on the "
            "diameter of the pinion and hardly on the module, so a finer module does not help against "
            "pitting. The pressure grows only with the root of the torque: a tenth less pressure needs a "
            "fifth less torque."
        ),
        "formulas_latex": [
            r"a = \frac{m_n (z_2 \pm z_1)}{2 \cos \beta} \text{ or } a_w, \quad \cos \alpha_{wt} = \frac{d_{b2} \pm d_{b1}}{2 a}",
            r"\rho_1 = \frac{d_{b1} \tan \alpha_{wt}}{2}, \quad \rho_2 = \frac{d_{b2} \tan \alpha_{wt}}{2}, \quad \rho_n = \frac{\rho_1 \rho_2}{(\rho_2 \pm \rho_1) \cos \beta_b}",
            r"w = \frac{2 T_1 K}{d_{b1} b}, \quad F_t = \frac{2 T_1}{d_{w1}}, \quad d_{w1} = \frac{d_{b1}}{\cos \alpha_{wt}}",
            r"\frac{1}{E_r} = \frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}",
            r"\sigma_H = \sqrt{\frac{w E_r}{\pi \rho_n}}, \quad b_H = 2 \sqrt{\frac{w \rho_n}{\pi E_r}}",
            r"T_{zul} = T_1 \left( \frac{p_{lim}}{\sigma_H} \right)^2, \quad b_{req} = b \left( \frac{\sigma_H}{p_{lim}} \right)^2",
        ],
    },
    "mechanical/M-4204": {
        "group": "cylindrical-gears",
        "slug": "m-4204-gear-sizing",
        "featured_case": "M-4204-V1",
        "guidance": (
            "Use this at the start of a design, when only torque and ratio are known. Soft gears are sized by "
            "the pressure on the flanks, hardened ones by the bending of the teeth. If contact decides, only "
            "a larger centre distance or a wider gear helps, not a larger module with fewer teeth. Round up "
            "to a standard module and then check the pair properly."
        ),
        "formulas_latex": [
            r"u = \frac{z_2}{z_1}, \quad E' = \frac{2}{(1 - \nu_1^2) / E_1 + (1 - \nu_2^2) / E_2}",
            r"m_H^3 = \frac{2 T_1 K E' (u + 1)}{\pi u \sin \alpha \cos \alpha \, \varphi_d z_1^3 p_{lim}^2}",
            r"m_F^3 = \frac{2 T_1 K Y_F}{\varphi_d z_1^2 \sigma_{zul}}, \quad Y_F: \text{ Lewis form factor, load at the tip}",
            r"m_{req} = \max(m_H, m_F), \quad b = \varphi_d m z_1, \quad a = \frac{m (z_1 + z_2)}{2}",
            r"\sigma_H = p_{lim} \left( \frac{m_H}{m} \right)^{3/2}, \quad \sigma_b = \sigma_{zul} \left( \frac{m_F}{m} \right)^3, \quad F_t = \frac{2 T_1}{m z_1}",
        ],
    },
    "mechanical/M-4303": {
        "group": "cylindrical-gears",
        "slug": "m-4303-pitting-geometry-factor",
        "featured_case": "M-4303-P1",
        "guidance": (
            "Use this when you rate gears against pitting by the AGMA method. The factor tells how gently the "
            "tooth flanks curve where they touch. A larger gear ratio and a larger pressure angle raise it "
            "and lower the stress. Helical teeth share the load between more teeth, which raises it again."
        ),
        "formulas_latex": [
            r"m_G = \frac{z_G}{z_P}, \quad \tan \varphi_t = \frac{\tan \varphi_n}{\cos \psi}",
            r"I = \frac{\cos \varphi_t \sin \varphi_t}{2 m_N} \frac{m_G}{m_G + 1}; \quad \text{internal gear: } m_G - 1",
            r"\text{spur: } m_N = 1; \quad \text{helical: } m_N = \frac{p_N}{0.95 Z}, \; p_N = \pi \cos \varphi_n",
            r"Z = e_P + e_G - (r_P + r_G) \sin \varphi_t, \quad e = \sqrt{(r + h_a^*)^2 - (r \cos \varphi_t)^2}",
            r"\sigma_c = C_p \sqrt{\frac{W_t}{d_P F I}}",
        ],
    },
    "mechanical/M-4304": {
        "group": "cylindrical-gears",
        "slug": "m-4304-bending-geometry-factor-j",
        "featured_case": "M-4304-P1",
        "guidance": (
            "Use this to get the factor J that the AGMA bending stress needs, without reading it from a "
            "chart. Give the teeth of both wheels, and the profile shift if there is one. Take the load at "
            "the tip only for rough gears; it gives a smaller J. A larger J means a lower stress. More teeth "
            "and a positive shift of the pinion raise the factor of the pinion."
        ),
        "formulas_latex": [
            r"J = \frac{Y}{K_f m_N}, \quad m_N = 1",
            r"Y = \left[\frac{\cos\varphi_L}{\cos\varphi} \left(\frac{6 h}{t^2} - \frac{\tan\varphi_L}{t}\right)\right]^{-1}",
            r"K_f = H + \left(\frac{t}{r_f}\right)^L \left(\frac{t}{h}\right)^M",
            r"\begin{gathered} H = 0.34 - 0.4583662 \varphi, \quad L = 0.316 - 0.4583662 \varphi \\ M = 0.290 + 0.4583662 \varphi \end{gathered}",
            r"r_f = r_T + \frac{(b - r_T)^2}{z/2 + b - r_T}, \quad b = b^* \mp x_P",
            r"\tan\varphi_W = \frac{\sqrt{r_a^2 - r_b^2}}{r_b}, \quad \text{single contact: } \tan\varphi_W - \frac{2 \pi (m_p - 1)}{z}",
            r"m_p = \frac{\sqrt{r_{aP}^2 - r_{bP}^2} + \sqrt{r_{aG}^2 - r_{bG}^2} - (r_P + r_G) \sin\varphi}{\pi \cos\varphi}",
            r"t, h: \; \min \frac{t^2}{h} \text{ along the root curve}",
        ],
    },
    "mechanical/M-4305": {
        "group": "cylindrical-gears",
        "slug": "m-4305-agma-dynamic-factor",
        "featured_case": "M-4305-P1",
        "guidance": (
            "Use this to see what gear quality costs or saves. Teeth are never perfect, so they knock against "
            "each other, and harder the faster they turn. The factor turns this into extra load. If the speed "
            "is above the limit for your quality, order better gears. The quality number here grows with "
            "better quality; newer papers count the other way."
        ),
        "formulas_latex": [
            r"V = \frac{\pi d n}{60000}",
            r"B = 0.25 (12 - Q_v)^{2/3}, \quad A = 50 + 56 (1 - B)",
            r"K_v = \left( \frac{A + \sqrt{196.85 V}}{A} \right)^B",
            r"V_{max} = \frac{[A + (Q_v - 3)]^2}{196.85}",
            r"W_d = K_v W_t",
        ],
    },
    "mechanical/M-4306": {
        "group": "cylindrical-gears",
        "slug": "m-4306-agma-load-distribution",
        "featured_case": "M-4306-V1",
        "guidance": (
            "Use this to judge how unevenly the load lies across the teeth. Shafts bend and housings are "
            "never quite true, so one end of the teeth carries more. Wide faces make it worse. Crowning, an "
            "accurate housing and a pinion in the middle between its bearings help. A factor above about 1.5 "
            "is a sign to change the design."
        ),
        "formulas_latex": [
            r"K_m = 1 + e_1 + e_2, \quad e_1 = C_{mc} C_{pf} C_{pm}, \quad e_2 = C_{mc} C_{ma} C_e",
            r"f = \frac{F}{25.4} \; (F \text{ in mm}), \quad q = \frac{F}{10 d_P} \ge 0.05",
            r"f \le 1: \; C_{pf} = q - 0.025",
            r"1 < f \le 17: \; C_{pf} = q - 0.0375 + 0.0125 f",
            r"17 < f \le 40: \; C_{pf} = q - 0.1109 + 0.0207 f - 0.000228 f^2",
            r"C_{ma} = A + B f + C f^2 \quad (A, B, C \text{ for the kind of gear unit})",
            r"C_{mc} = 0.8 \text{ crowned, else } 1; \quad C_e = 0.8 \text{ adjusted or lapped, else } 1",
            r"C_{pm} = 1.1 \text{ for } \frac{S_1}{S} \ge 0.175, \text{ else } 1; \quad w_{max} = \frac{K_m W_t}{F}",
        ],
    },
    "mechanical/M-4307": {
        "group": "cylindrical-gears",
        "slug": "m-4307-size-rim-factors",
        "featured_case": "M-4307-W1",
        "guidance": (
            "Use this when you want a light gear with a thin rim, or when the teeth are large. If the rim is "
            "thin, it bends together with the tooth, and a crack may run through the rim instead of through "
            "the tooth. Keep the rim at least 1.2 times as thick as the teeth are deep, and no factor is "
            "needed."
        ),
        "formulas_latex": [
            r"K_{s0} = 1.192 \left( \frac{F m \sqrt{Y}}{25.4^2} \right)^{0.0535}, \quad K_s = \max(1, K_{s0}), \quad F, m \text{ in mm}",
            r"m_B = \frac{t_R}{h_t}, \quad h_t = 2.25 m",
            r"m_B < 1.2: \; K_B = 1.6 \ln \frac{2.242}{m_B}, \quad \text{else } K_B = 1",
            r"t_{R,min} = 1.2 h_t, \quad K_{sB} = K_s K_B",
        ],
    },
    "mechanical/M-4308": {
        "group": "cylindrical-gears",
        "slug": "m-4308-agma-allowable-stress",
        "featured_case": "M-4308-V1",
        "guidance": (
            "Use this to find what stress the steel of a gear may bear. Harder steel bears more, above all "
            "against pitting. Many load cycles lower the limit slowly, and a higher reliability lowers it "
            "too. A hard pinion smooths a softer gear while running and makes it a little stronger. Compare "
            "the results with the stresses of the gear pair."
        ),
        "formulas_latex": [
            r"\text{grade 1: } S_t = 0.533 HB + 88.3, \quad S_c = 2.22 HB + 200 \text{ (MPa)}",
            r"\text{grade 2: } S_t = 0.703 HB + 113, \quad S_c = 2.41 HB + 237 \text{ (MPa)}",
            r"N \ge 3 \cdot 10^6: \; Y_N = 1.3558 N^{-0.0178}, \text{ critical } 1.6831 N^{-0.0323}; \text{ below: } a N^{-b}",
            r"a, b: \; 400 \text{ HB } 9.4518, 0.148; \; 250 \text{ HB } 4.9404, 0.1045; \; 160 \text{ HB } 2.3194, 0.0538",
            r"a, b: \; \text{case-carburized } 6.1514, 0.1192; \; \text{nitrided } 3.517, 0.0817",
            r"N \ge 10^7: \; Z_N = 1.4488 N^{-0.023}, \text{ critical } 2.466 N^{-0.056}",
            r"N < 10^7: \; Z_N = 2.466 N^{-0.056}, \text{ nitrided } 1.249 N^{-0.0138}",
            r"R < 0.99: \; K_R = 0.658 - 0.0759 \ln(1 - R), \text{ else } 0.50 - 0.109 \ln(1 - R)",
            r"C_H = 1 + A' (m_G - 1), \quad k = \frac{HB_P}{HB}",
            r"A' = \begin{cases} 0 & k < 1.2 \\ 0.00898 k - 0.00829 & 1.2 \le k \le 1.7 \\ 0.00698 & k > 1.7 \end{cases}",
            r"\sigma_{all} = \frac{S_t Y_N}{S_F K_T K_R}, \quad \sigma_{c,all} = \frac{S_c Z_N C_H}{S_H K_T K_R}",
        ],
    },
    "mechanical/M-4309": {
        "group": "cylindrical-gears",
        "slug": "m-4309-agma-gear-check",
        "featured_case": "M-4309-V1",
        "guidance": (
            "Use this for a first check of a spur gear pair in the way American textbooks do it. Each gear "
            "can fail in two ways: a tooth breaks off at its root, or the flanks become pitted. The smallest "
            "reserve decides and is named in the result. Pitting usually comes first in soft steel. A harder "
            "gear or a wider face helps then."
        ),
        "formulas_latex": [
            r"d_P = m z_P, \quad m_G = \frac{z_G}{z_P}, \quad V = \frac{\pi d_P n_P}{60000}, \quad W_t = \frac{P}{V}",
            r"K_v = \left( \frac{A + \sqrt{196.85 V}}{A} \right)^B, \; B = 0.25 (12 - Q_v)^{2/3}, \; A = 50 + 56 (1 - B)",
            r"K_m = 1 + C_{pf} + C_{ma}",
            r"I = \frac{\cos \varphi \sin \varphi}{2} \frac{m_G}{m_G + 1}",
            r"W = W_t K_o K_v K_s K_m",
            r"\sigma = \frac{W K_B}{F m J}, \quad \sigma_c = C_p \sqrt{\frac{W}{d_P F I}}",
            r"S_F = \frac{S_t Y_N}{K_T K_R \sigma}, \quad S_H = \frac{S_c Z_N C_H}{K_T K_R \sigma_c}",
            r"S = \min(S_{FP}, S_{FG}, S_{HP}^2, S_{HG}^2), \quad P_{all} = S P",
        ],
    },
    "mechanical/M-4404": {
        "group": "cylindrical-gears",
        "slug": "m-4404-gear-oil-film",
        "featured_case": "M-4404-V1",
        "guidance": (
            "Use this to see if the teeth of a gear pair are kept apart by oil. Speed and viscosity make the "
            "film, the load hardly matters. A ratio above about 2 means little contact, below 1 the peaks of "
            "the flanks meet and the additives in the oil must protect them. Slow, heavily loaded last stages "
            "often run like that. Smoother flanks help as much as thicker oil."
        ),
        "formulas_latex": [
            r"\cos \alpha_{wt} = \frac{d_{b1} + d_{b2}}{2 a}, \quad \rho_i = \frac{d_{bi} \tan \alpha_{wt}}{2}, \quad \rho_n = \frac{\rho_1 \rho_2}{(\rho_1 + \rho_2) \cos \beta_b}",
            r"u = \frac{\pi n_1 \rho_1}{30}, \quad v_t = \frac{u}{\sin \alpha_{wt}}, \quad w = \frac{2 T_1 K}{d_{b1} b}",
            r"E' = \frac{2}{(1 - \nu_1^2) / E_1 + (1 - \nu_2^2) / E_2}, \quad \sigma_H = \sqrt{\frac{w E'}{2 \pi \rho_n}}",
            r"U = \frac{\eta_0 u}{E' \rho_n}, \quad G = \alpha E', \quad W = \frac{w}{E' \rho_n}",
            r"h_{min} = 2.65 \rho_n U^{0.70} G^{0.54} W^{-0.13}, \quad h_c = 3.06 \rho_n U^{0.69} G^{0.56} W^{-0.10}",
            r"\Lambda = \frac{h_{min}}{\sqrt{R_{q1}^2 + R_{q2}^2}}",
        ],
    },
    "mechanical/M-4405": {
        "group": "cylindrical-gears",
        "slug": "m-4405-gear-scuffing-risk",
        "featured_case": "M-4405-P1",
        "guidance": (
            "Use this for fast or heavily loaded gears with thin or hot oil. The teeth slide on each other "
            "and heat up for an instant; if the contact gets too hot, the oil film fails and the flanks weld "
            "and tear. The result is the chance of that. Get the scuffing temperature from the oil maker or "
            "from an FZG test. Cooler oil, smoother flanks, tip relief and an EP oil lower the risk."
        ),
        "formulas_latex": [
            r"\theta_{fl} = 31.62 \cdot 0.8 \, \mu X_\Gamma \frac{w_n}{\sqrt{b_H}} \cdot \frac{|v_{r1} - v_{r2}|}{B_M (\sqrt{v_{r1}} + \sqrt{v_{r2}})}",
            r"\theta_M = k \theta_{oil} + 0.56 \theta_{fl}, \quad k = 1 \text{ (splash)}, \; 1.2 \text{ (spray)}",
            r"\theta_B = \theta_M + \theta_{fl}, \quad R_S = \frac{\theta_B}{\theta_S}",
            r"Q = \Phi\left(\frac{\theta_B - \theta_S}{0.15 \theta_S}\right)",
            r"\theta_{10} = \theta_S (1 - 0.15 \cdot 1.2816), \quad \theta_{f10} = \frac{\theta_{10} - k \theta_{oil}}{1.56}",
        ],
    },
    "mechanical/M-4407": {
        "group": "cylindrical-gears",
        "slug": "m-4407-gear-mesh-efficiency",
        "featured_case": "M-4407-V1",
        "guidance": (
            "Use this to estimate the friction loss of the teeth and the heat that comes with it. The loss "
            "grows with the coefficient of friction and with how far the teeth slide, so more and smaller "
            "teeth run cooler. Bearings, seals and stirred oil come on top. The coefficient of friction is "
            "the weak point; take it from a test or an oil-film calculation."
        ),
        "formulas_latex": [
            r"\varepsilon_1 = \frac{\sqrt{d_{a1}^2 - d_{b1}^2} / 2 - r_{b1} \tan \alpha_{wt}}{p_{bt}}, \quad \varepsilon_2 \text{ in the same way with the gear}",
            r"\varepsilon_{\alpha} = \varepsilon_1 + \varepsilon_2, \quad u = \frac{z_2}{z_1}",
            r"H_v = \frac{2 \pi (1 + 1 / u) s_m}{z_1 p_{bt} \cos \beta_b}",
            r"\text{equal pairs, } 1 \le \varepsilon_{\alpha} \le 2: \; s_m = \frac{p_{bt} (1 - \varepsilon_{\alpha} + \varepsilon_1^2 + \varepsilon_2^2)}{2}",
            r"\text{along lines: } s_m = \frac{p_{bt} (\varepsilon_1^2 + \varepsilon_2^2)}{2 \varepsilon_{\alpha}}",
            r"\zeta = \mu H_v, \quad \eta = 1 - \zeta, \quad P_v = \zeta P",
            r"v_g = s_m (\omega_1 + \omega_2), \quad v_{gmax} = \max(\varepsilon_1, \varepsilon_2) \, p_{bt} (\omega_1 + \omega_2)",
        ],
    },
    "mechanical/M-4408": {
        "group": "cylindrical-gears",
        "slug": "m-4408-gear-churning-loss",
        "featured_case": "M-4408-P1",
        "guidance": (
            "Use this to see how much power a gear wastes when it runs through the oil in its box. The loss "
            "heats the oil and grows fast with the speed and the depth. Put in the oil level at rest. If the "
            "loss is high, a lower oil level or plates beside the gear help. The methods differ a lot, and a real "
            "gearbox can lose several times the calculated value, so measure when the heat matters."
        ),
        "formulas_latex": [
            r"C_{ch} = \tfrac{1}{2} \rho \omega^2 S_m R_p^3 C_m k_f, \quad P_{ch} = C_{ch} \omega",
            r"S_m = R_p^2 (2 \theta - \sin 2 \theta) + D_p b \theta + \frac{2 b z \theta H_t}{\pi \cos\alpha \cos\beta}, \quad \cos\theta = 1 - \frac{h}{R_p}",
            r"\gamma < 750: \; C_m = 0.239 \left(\frac{h}{D_p}\right)^{0.45} \left(\frac{V_0}{D_p^3}\right)^{0.1} Fr^{-0.6} \left(\frac{b}{R_p}\right)^{0.21}",
            r"\gamma > 1250: \; C_m = 3.644 \left(\frac{h}{D_p}\right)^{0.1} \left(\frac{V_0}{D_p^3}\right)^{-0.35} Fr^{-0.88} \left(\frac{b}{D_p}\right)^{0.85}",
            r"\gamma = \omega^2 (R_p b m_n)^{1/3} \text{ in m/s}^2, \quad Fr = \frac{\omega^2 R_p}{g}, \quad Re = \frac{\omega R_p b}{\nu}",
            r"Re < 4000: \; 0.239 \to 1.366 \, Re^{-0.21}, \quad 3.644 \to 20.797 \, Re^{-0.21}",
            r"Re < 6000: \; k_f = 2.17 \left(\frac{D_p}{H_f}\right)^{0.75} \left(\frac{J_a}{R_p}\right)^{0.383 D_p / H_f}",
            r"Re > 9000: \; k_f = 0.76 \left(\frac{D_p}{H_f}\right)^{0.48} \left(\frac{J_a}{\sqrt{m_n b}}\right)^{0.548 D_p / H_f}",
            r"\text{Part 1: } P_{ch} = \frac{f_g \nu n^3 D_a^{4.7}}{A_g 10^{26}} \left(1.474 D_a + \frac{7.37 \, b R_f}{\sqrt{\tan\beta}}\right) \text{ kW}, \; R_f = 7.93 - \frac{4.648}{m_t}",
            r"\text{Part 2: } C_{ch} = \left(\frac{4 h_e}{3 h_c}\right)^{1.5} \frac{2 h_c}{l_h} C_1 e^{C_2 v_t / 10}, \quad C_2 = \frac{\Sigma h_e}{800} + 0.2",
            r"C_1 = 0.063 \frac{\Sigma h_e}{10} + 0.0128 \left(\frac{b}{10}\right)^3, \quad l_h = \frac{2 L_G H_G}{L_G + H_G}",
            r"P_S = 7.69 \cdot 10^{-6} \, d_{sh}^2 \, n \, i_S \quad \text{(Simrit)}",
            r"P_S = [145 - 1.6 \theta + 350 \lg \lg(\nu_{40} + 0.8)] \cdot 10^{-7} \, d_{sh}^2 \, n \, i_S \quad \text{(Linke)}",
        ],
    },
    "mechanical/M-4411": {
        "group": "cylindrical-gears",
        "slug": "m-4411-oil-jet-depth",
        "featured_case": "M-4411-V1",
        "guidance": (
            "Use this to set the oil jets of a fast gearbox. Oil sprayed into the gap where the teeth part "
            "has only a moment before the next tooth cuts it off. A faster jet gets deeper. At larger ratios "
            "the teeth of the big gear shield the pinion completely, whatever the pressure. Then give the "
            "pinion a jet of its own, aimed straight at it."
        ),
        "formulas_latex": [
            r"V = \frac{\pi m z_1 n_1}{60000}, \quad r = \frac{m z}{2}, \quad r_a = r + h m, \quad L_a = \sqrt{r_a^2 - r^2}",
            r"s = \frac{\pi m - j}{2}, \quad \delta(\rho) = \mathrm{inv}\, \alpha_{\rho} - \mathrm{inv}\, \alpha, \quad \cos \alpha_{\rho} = \frac{r \cos \alpha}{\rho}",
            r"\text{tip passed at } t_i: \; \theta_i(t_i) + \delta(r_a) = \arccos \frac{r}{r_a}",
            r"L(t) = \max_i \left[ L_{a,i} - v_j (t - t_i) \right]",
            r"\arctan \frac{L}{r} + \delta(\rho) = \theta + \frac{V t}{r}, \quad \rho = \sqrt{r^2 + L^2}",
            r"d = r_a - \rho",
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
    "mechanical/M-4505": {
        "group": "bevel-worm-gears",
        "slug": "m-4505-bevel-gear-strength",
        "featured_case": "M-4505-V1",
        "guidance": (
            "Use this for a first check of straight bevel gears. In the middle of the face width a bevel pair "
            "works like a spur pair with more teeth, and that pair is easy to calculate. The teeth get "
            "smaller towards the apex, so a very wide face brings little. Overhung pinions bend away under "
            "load and then bear only at one end; put that into the load factor."
        ),
        "formulas_latex": [
            r"\tan \delta_1 = \frac{\sin \Sigma}{z_2 / z_1 + \cos \Sigma}, \quad \delta_2 = \Sigma - \delta_1, \quad R_e = \frac{m_e z_1}{2 \sin \delta_1}",
            r"m_m = m_e \left( 1 - \frac{b}{2 R_e} \right), \quad d_{m1} = m_m z_1, \quad F_t = \frac{2 T_1}{d_{m1}}",
            r"z_{vi} = \frac{z_i}{\cos \delta_i}, \quad u_v = \frac{z_{v2}}{z_{v1}}, \quad \rho_i = \frac{m_m z_{vi} \sin \alpha}{2}, \quad \rho = \frac{\rho_1 \rho_2}{\rho_1 + \rho_2}",
            r"E' = \frac{2}{(1 - \nu_1^2) / E_1 + (1 - \nu_2^2) / E_2}, \quad \sigma_H = \sqrt{\frac{F_t K E'}{2 \pi b \rho \cos \alpha}}",
            r"\sigma_{bi} = \frac{F_t K Y_F(z_{vi})}{b m_m}, \quad Y_F: \text{ Lewis form factor, load at the tip}",
            r"T_H = T_1 \left( \frac{p_{lim}}{\sigma_H} \right)^2, \quad T_F = \frac{T_1 \sigma_{zul}}{\max(\sigma_{b1}, \sigma_{b2})}",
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
    "mechanical/M-4603": {
        "group": "bevel-worm-gears",
        "slug": "m-4603-worm-gear-rating",
        "featured_case": "M-4603-V1",
        "guidance": (
            "Use this to rate a worm gear for power and life. The wheel is usually of bronze and wears before "
            "the steel worm does. The smallest of the four torques counts. Read the speed and material "
            "factors from the standard for your materials and speeds. Then check separately that the box can "
            "get rid of its heat."
        ),
        "formulas_latex": [
            r"\tan \gamma = \frac{z_1}{q}, \quad d_1 = q m, \quad d_2 = z_2 m, \quad n_2 = \frac{n_1 z_1}{z_2}",
            r"v_s = \frac{\pi d_1 n_1}{60000 \cos \gamma}",
            r"k_c = \left( \frac{27000}{1000 + t} \right)^{1/3}, \quad k_b = \left( \frac{26200}{200 + t} \right)^{1/7}, \quad t \text{ in h}",
            r"Y = \frac{Y_z b}{2 m \sqrt{q + 1}}",
            r"T_{c1} = 0.00191 k_c X_{c1} S_{c1} Y d_2^{1.8} m, \quad T_{c2}: X_{c2} S_{c2}",
            r"l_r = (d_{a1} + 2 c) \arcsin \frac{b}{d_{a1} + 2 c}, \quad d_{a1} = m (q + 2), \quad c = 0.2 m \cos \gamma",
            r"T_{b1} = 0.0018 k_b X_{b1} S_{b1} m l_r d_2 \cos \gamma, \quad T_{b2}: X_{b2} S_{b2}",
            r"T_{zul} = \min(T_{c1}, T_{c2}, T_{b1}, T_{b2}), \quad P_2 = \frac{\pi T_{zul} n_2}{30000}, \quad S = \frac{T_{zul}}{T_2}",
            r"T_m = \min(0.00382 S_{c2} Y d_2^{1.8} m, \; 0.004 S_{b2} l_r d_2 m \cos \gamma)",
            r"\eta = \frac{\tan \gamma}{\tan(\gamma + \arctan \mu)}",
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
    "mechanical/M-4608": {
        "group": "gear-measurement",
        "slug": "m-4608-worm-gear-tolerances",
        "featured_case": "M-4608-V3",
        "guidance": (
            "Use this to write the tolerances on the drawing of a worm and its wheel, or to judge measured "
            "errors. Choose the class by the use: B for precise drives, C for ordinary industry, D for rough "
            "work. The bronze wheel grows more than the iron housing when it gets warm and uses up play. So "
            "check the backlash that is left at the working temperature."
        ),
        "formulas_latex": [
            r"f_z = \begin{cases} 5 + 1.6 \sqrt{p_z} & \text{A} \\ 8 + 2.5 \sqrt{p_z} & \text{B} \\ 13 + 4 \sqrt{p_z} & \text{C} \\ 20 + 6 \sqrt{p_z} & \text{D} \end{cases} \quad \text{lengths in mm, results in } \mu \text{m}",
            r"q = \sqrt{\frac{d_1}{z_1}}: \quad f_s = 5 + 1.5 q, \; 8 + 2.4 q, \; 13 + 3.8 q, \; 20 + 6 q",
            r"T_s = 0.8 p_x + 20, \; 1.1 p_x + 33, \; 2 p_x + 51, \; 3.2 p_x + 81",
            r"f_f = 0.25 m + 3, \; 0.4 m + 4, \; m + 6, \; 2.5 m + 15",
            r"f_p = 3 + \sqrt{p_c}, \; 6 + 2.5 \sqrt{p_c}, \; 16 + 6.5 \sqrt{p_c}, \; 41 + 16 \sqrt{p_c}",
            r"a < 150: \; F_r = 25, 50, 75, 100; \quad a \ge 150: \; F_r = 50, 75, 100, 150",
            r"j_{min} = 0.25 m (z_2 + c) + k, \; \text{1 to 5: } c = 7, 7, 15, 15, 15; \; k = 13, 13, 25, 40, 40",
            r"j_{max} = 0.25 m (z_2 + c) + k, \quad c = 20, 40, 50, 65, 80; \; k = 50, 50, 65, 100, 150",
            r"j_u = j_{min} - 0.0035 m (z_2 + 7) (t_u - 20)",
        ],
    },
    "mechanical/M-4610": {
        "group": "bevel-worm-gears",
        "slug": "m-4610-crossed-helical-gears",
        "featured_case": "M-4610-V1",
        "guidance": (
            "Use this for small drives between shafts that cross without meeting, such as oil pump and "
            "distributor drives. Shifting the shafts a little along their axes does no harm. The teeth slide "
            "strongly and touch in a point, so keep the load low and the oil good. The best efficiency comes "
            "with nearly equal helix angles."
        ),
        "formulas_latex": [
            r"\Sigma = \beta_1 + \beta_2, \quad d_1 = \frac{m_n z_1}{\cos \beta_1}, \quad d_2 = \frac{m_n z_2}{\cos \beta_2}, \quad a = \frac{d_1 + d_2}{2}",
            r"s_i: \left( \frac{d_i}{2} + s_i \sin \alpha_n \right)^2 + (s_i \cos \alpha_n \cos \beta_i)^2 = \left( \frac{d_{ai}}{2} \right)^2",
            r"\varepsilon = \frac{s_1 + s_2}{\pi m_n \cos \alpha_n}, \quad b_i = 2 \max(s_1, s_2) \cos \alpha_n |\sin \beta_i|",
            r"v_s = \frac{v_1 \sin \Sigma}{\cos \beta_2}, \quad v_1 = \pi d_1 n_1",
            r"\eta = \frac{1 - \mu' \tan \beta_2}{1 + \mu' \tan \beta_1}, \quad \mu' = \frac{\mu}{\cos \alpha_n}",
            r"F_n = \frac{F_{t1}}{\cos \alpha_n \cos \beta_1 + \mu \sin \beta_1}, \quad F_r = F_n \sin \alpha_n",
            r"F_{t2} = F_n (\cos \alpha_n \cos \beta_2 - \mu \sin \beta_2), \quad T_2 = \frac{F_{t2} d_2}{2}",
            r"F_{a1} = F_n |\cos \alpha_n \sin \beta_1 - \mu \cos \beta_1|, \quad F_{a2} = F_n |\cos \alpha_n \sin \beta_2 + \mu \cos \beta_2|",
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
    "mechanical/M-4705": {
        "group": "gear-trains",
        "slug": "m-4705-planet-load-sharing",
        "featured_case": "M-4705-V1",
        "guidance": (
            "Use this to find how unevenly the planets of a gear share the torque. An early planet takes load "
            "first; the others join only when it has given way. Errors matter most at low torque and with "
            "stiff gears. With three planets and a sun that can float, the shares even out by themselves. "
            "With four or more, soft planet pins do the same work."
        ),
        "formulas_latex": [
            r"F_m = \frac{2 T}{N d}, \quad \frac{1}{c_s} = \frac{1}{c} + \frac{1}{c_p}, \quad f_m = \frac{F_m}{c_s}",
            r"F_i = c_s \max(0, \delta + x \cos \theta_i + y \sin \theta_i + e_i), \quad \theta_i = \frac{2 \pi (i - 1)}{N}",
            r"\sum F_i = \frac{2 T}{d} \text{ gives } \delta; \quad \text{fixed: } x = y = 0",
            r"\text{floating: } \sum F_i \cos \theta_i = \sum F_i \sin \theta_i = 0 \text{ give } x, y; \quad r_s = \sqrt{x^2 + y^2}",
            r"K_{\gamma} = \frac{\max F_i}{F_m}",
        ],
    },
    "mechanical/M-4706": {
        "group": "gear-trains",
        "slug": "m-4706-compound-planetary",
        "featured_case": "M-4706-V1",
        "guidance": (
            "Use this for small gear motors, winches and actuators that need a very high ratio in little "
            "room. The ratio can be made almost as high as you like by choosing nearly equal steps, but the "
            "losses grow with it. Always enter a real mesh efficiency, such as 98 to 99 percent, before you "
            "choose such a set. Plain sets are in mechanical/M-4701."
        ),
        "formulas_latex": [
            r"i_0 = \frac{z_{p1} z_2}{z_1 z_{p2}}, \quad \frac{n_2}{n_c} = 1 - \frac{1}{i_0}",
            r"\text{carrier: } i = \frac{1}{1 - 1 / i_0}, \quad \text{gear 2: } i = 1 - \frac{1}{i_0}",
            r"\text{sun: } i = \frac{1 + z_1 / z_s}{1 - 1 / i_0}, \quad n_c = \frac{n_1}{1 + z_1 / z_s}",
            r"n_{pc} = n_c \frac{z_1}{z_{p1}}",
            r"\sum T_j (n_j - n_c) \eta_j = 0, \quad \eta_j = \eta_z \text{ into, } \frac{1}{\eta_z} \text{ out of the planet}",
            r"\sum T_j = 0",
            r"\eta = \frac{T_2}{T_1 i}",
            r"a = \frac{m (z - z_p)}{2} \text{ (ring gear)}, \quad \frac{m (z + z_p)}{2} \text{ (sun)}",
        ],
    },
    "mechanical/M-4707": {
        "group": "gear-trains",
        "slug": "m-4707-power-split-planetary",
        "featured_case": "M-4707-V1",
        "guidance": (
            "Use this for hybrid drives, tractor transmissions and variable drives with a planetary set. Put "
            "the variable part in the second path and see how much power it has to carry. If one share is "
            "negative, power runs round inside the gears; then even a good drive can lose most of its power."
        ),
        "formulas_latex": [
            r"z_s n_s + z_r n_r = (z_s + z_r) n_c",
            r"T_s : T_r : T_c = z_s : z_r : -(z_s + z_r)",
            r"n_A = n_1, \quad n_b = \frac{n_1}{i_b}, \quad i = \frac{n_1}{n_2}",
            r"\varepsilon_d = \frac{P_d}{P_1}, \quad \varepsilon_b = \frac{P_b}{P_1}, \quad \varepsilon_d + \varepsilon_b = 1",
            r"\varepsilon_g = \frac{|\varepsilon_d| + |\varepsilon_b| + 1}{2}",
            r"T_2 = T_1 i, \quad P_b = \varepsilon_b P_1, \quad P_d = \varepsilon_d P_1",
        ],
    },
    "mechanical/M-4709": {
        "group": "gear-trains",
        "slug": "m-4709-cycloidal-drive",
        "featured_case": "M-4709-V1",
        "guidance": (
            "Use this for a first layout of a cycloidal reducer. Choose the number of pins from the ratio, "
            "then the eccentricity: a larger one lowers the pin forces but makes the edge of the disc "
            "sharper. In the ideal drive half of the pins carry. A real disc needs clearance to turn and "
            "fewer pins share the load, so raise the load by a factor."
        ),
        "formulas_latex": [
            r"z_c = z_p - 1, \quad i = -z_c \text{ (fixed pins)}, \; i = z_p \text{ (fixed disc)}, \quad K = \frac{2 e z_p}{D_p}",
            r"d_{ac} = D_p + 2 e - d_p, \quad d_{fc} = D_p - 2 e - d_p",
            r"\frac{1}{\rho} = \frac{2 [1 + z_p K^2 - K (1 + z_p) \cos \varphi]}{D_p (1 + K^2 - 2 K \cos \varphi)^{3/2}}",
            r"\rho_{min} = \frac{1}{\max(1 / \rho)} - \frac{d_p}{2}, \quad d_{pmax} = \frac{2}{\max(1 / \rho)}, \quad c_p = D_p \sin \frac{\pi}{z_p} - d_p",
            r"l_j = \frac{e z_c \sin \varphi_j}{\sqrt{1 + K^2 - 2 K \cos \varphi_j}}, \quad 0 < \varphi_j < \pi",
            r"F_j = \frac{T_c l_j}{\sum l_j^2}, \quad T_c = \frac{K_{\gamma} T_2}{n_d} \; \left( \times \frac{z_c}{z_p} \text{ with a fixed disc} \right)",
            r"p_H = \sqrt{\frac{F_j E [2 / d_p + 1 / (\rho - d_p / 2)]}{2 \pi (1 - \nu^2) b}}",
            r"F_{max}, p_H: \text{ largest value over all pins and 360 crank positions}",
        ],
    },
    "mechanical/M-4710": {
        "group": "gear-trains",
        "slug": "m-4710-harmonic-drive",
        "featured_case": "M-4710-V1",
        "guidance": (
            "Use this for a first layout of a strain wave gear or to understand a bought one. The ratio comes "
            "from the difference of only two teeth. The thin cup is bent twice in every turn of the "
            "generator, even without load, so its rim must last for a very large number of cycles. A thinner "
            "rim is bent less hard but carries less torque."
        ),
        "formulas_latex": [
            r"\text{ring fixed: } i = -\frac{z_f}{z_r - z_f}; \quad \text{flexspline fixed: } i = \frac{z_r}{z_r - z_f}",
            r"w_0 = \frac{k_w m (z_r - z_f)}{2}, \quad r = \frac{d_r}{2}, \quad d_{max} = 2 (r + w_0), \quad d_{min} = 2 (r - w_0)",
            r"\sigma_a = \frac{3 E w_0 s}{2 r^2}, \quad \tau = \frac{T_2}{2 \pi r^2 s}, \quad \sigma_v = \sqrt{\sigma_a^2 + 3 \tau^2}",
            r"n_2 = \frac{n_1}{i}, \quad T_1 = \frac{T_2}{|i| \eta}",
            r"f = \frac{2 (n_1 - n_2)}{60}, \; n_2 = 0 \text{ for a fixed flexspline}; \quad N = f L_h",
            r"S_D = \frac{\sigma_A}{\sigma_a}, \quad s_{max} = s S_D",
        ],
    },
    "mechanical/M-4711": {
        "group": "gear-trains",
        "slug": "m-4711-gear-ratio-split",
        "featured_case": "M-4711-V1",
        "guidance": (
            "Use this at the start of a gearbox design, before any tooth is chosen. The first stage turns "
            "fast with little torque, so it is cheap to give it the larger ratio when weight counts. Equal "
            "wheel diameters let all wheels dip into the same oil. The minimum is flat: round the ratios to "
            "whole teeth without worry."
        ),
        "formulas_latex": [
            r"i = u_1 u_2 u_3, \quad T_1 = 1, \; T_2 = u_1, \; T_3 = u_1 u_2",
            r"d_j^3 = \frac{T_j (u_j + 1)}{u_j k_j}, \quad k_1 = 1",
            r"\text{volume: } \sum d_j^3 (1 + u_j^2) \to \min",
            r"\text{centres: } \sum \frac{d_j (1 + u_j)}{2} \to \min",
            r"\text{equal wheels: } d_1 u_1 = d_2 u_2 = d_3 u_3",
            r"a_j = \frac{d_j (1 + u_j)}{d_1 (1 + u_1)}, \quad D_j = \frac{d_j u_j}{d_1 u_1}",
        ],
    },
    "mechanical/M-4712": {
        "group": "gear-trains",
        "slug": "m-4712-gearbox-selection",
        "featured_case": "M-4712-V1",
        "guidance": (
            "Use this before you open the catalogue. Multiply the power of the machine by a service factor "
            "for shocks and running hours, and look for a gearbox with at least that rating. A gearbox stands "
            "twice its rating for a moment, so a high starting peak or a strong brake can decide instead. A "
            "small pulley on the output shaft bends it, so check that force as well."
        ),
        "formulas_latex": [
            r"i = \frac{n_1}{n_2}, \quad T_1 = \frac{30 P}{\pi n_1}, \quad T_2 = \frac{30 P}{\pi n_2}, \quad P_e = S P",
            r"P_{req} = \max\left(P_e, \frac{P_p}{2}, \frac{\pi n_1 T_b}{30}\right), \quad \text{the brake counts only if } T_b > T_1",
            r"\eta = \frac{P_{req}}{P_r}, \quad S_r = \frac{P_r}{P}",
            r"F_q = \frac{K T_2}{r}, \quad \eta_q = \frac{F_q}{F_{zul}}",
            r"K = 1 \text{ sprocket}, \; 1.25 \text{ spur pinion}, \; 1.5 \text{ V-belt pulley}, \; 3 \text{ flat belt pulley}",
        ],
    },
    "mechanical/M-4713": {
        "group": "gear-trains",
        "slug": "m-4713-gearbox-housing-dimensions",
        "featured_case": "M-4713-H1",
        "guidance": (
            "Use this for the first drawing of a gearbox housing, before any stress calculation. Give the "
            "center distance and the largest dimension too if you know them, so that the rules can be "
            "compared. Then check stiffness, heat and the load on the foundation bolts."
        ),
        "formulas_latex": [
            r"s_T = 2 \, (0.1 \, T)^{0.25} \ge 6 \text{ mm}",
            r"s_a = 0.025 \, a + 1 \text{ mm} \ge 7 \text{ mm}",
            r"s_L = k L + c",
            r"s = \max(s_T, s_a, s_L), \quad s_c = 0.9 \, s, \quad s_f = 1.5 \, s \text{ (welded: } 2 s)",
            r"d = \sqrt[3]{T} \ge 10 \text{ mm}, \quad d_f = \sqrt[3]{2 T} \ge 12 \text{ mm}",
            r"s_{ff} = 1.5 \, d_f, \quad w = 2.1 \, d \ldots 2.5 \, d, \quad t = 6 \, d \ldots 10 \, d, \quad D_h = 1.2 \, D_b",
        ],
    },
    "mechanical/M-4804": {
        "group": "cylindrical-gears",
        "slug": "m-4804-rack-drive",
        "featured_case": "M-4804-V1",
        "guidance": (
            "Use this to choose pinion, gearbox and motor for a long axis such as a gantry or a transfer "
            "unit. A small pinion needs less torque but turns faster and has weak teeth. Look at the inertia "
            "ratio: if the load is much heavier than the rotor, the axis is hard to control. Backlash shows "
            "directly in the position, so preload the pinion or use two."
        ),
        "formulas_latex": [
            r"d = \frac{m_n z}{\cos \beta}, \quad s_1 = \pi d",
            r"F_s = m g (\sin \varphi + \mu \cos \varphi) + F_x, \quad F_a = F_s + m a",
            r"T_2 = \frac{F_a d}{2}, \quad n_2 = \frac{v}{\pi d}, \quad n_1 = i n_2",
            r"T_1 = \frac{T_2}{i \eta} + \frac{2 J_M a i}{d}, \quad P = \frac{F_a v}{\eta}, \quad J_L = m \left( \frac{d}{2 i} \right)^2, \quad k_J = \frac{J_L}{J_M}",
            r"F_r = \frac{F_a \tan \alpha_n}{\cos \beta}, \quad F_{ax} = F_a \tan \beta, \quad \Delta s = \frac{j d}{2}, \quad S = \frac{F_{zul}}{F_a}",
        ],
    },
    "mechanical/M-5001": {
        "group": "springs",
        "slug": "m-5001-spring-wire-strength",
        "featured_case": "M-5001-V1",
        "guidance": (
            "Use this to look up the strength of ordinary spring wire without the table. Thin wire is "
            "stronger than thick wire of the same grade, because it was drawn further. Take S grades for "
            "springs that rest most of the time and D grades for springs that work all day. The lowest "
            "strength is the one to design with."
        ),
        "formulas_latex": [
            r"\text{SL: } R_{m,min} = 1720 - 660 \lg d, \quad R_{m,max} = 1970 - 750 \lg d \text{ (MPa, } d \text{ in mm)}",
            r"\text{SM, DM: } R_{m,min} = 1980 - 740 \lg d, \quad R_{m,max} = 2220 - 820 \lg d",
            r"\text{SH, DH: } R_{m,min} = 2230 - 820 \lg d, \quad R_{m,max} = 2470 - 900 \lg d",
        ],
    },
    "mechanical/M-5004": {
        "group": "springs",
        "slug": "m-5004-wire-strength-formula",
        "featured_case": "M-5004-V1",
        "guidance": (
            "Use this for a first design of a coil spring in one of the wires that textbooks and shops name "
            "most often. Compare the shear stress of the spring with the torsional yield strength. If the "
            "safety is below 1, the spring stays shorter after its first full stroke. Once the wire is "
            "bought, replace the estimate by the value on its certificate."
        ),
        "formulas_latex": [
            r"S_{ut} = \frac{A}{d^m}, \quad d \text{ in mm}",
            r"S_{sy} = k_s S_{ut}",
            r"n_s = \frac{S_{sy}}{\tau}",
            r"k_s = 0.45 \text{ music, drawn}; \; 0.50 \text{ tempered, alloyed}; \; 0.35 \text{ stainless, bronze}",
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
    "mechanical/M-5105": {
        "group": "springs",
        "slug": "m-5105-spring-fatigue",
        "featured_case": "M-5105-V1",
        "guidance": (
            "Use this for valve springs, clutch springs and all springs that make many strokes. The stroke "
            "counts far more than the preload. Take the endurance point from the wire maker for the same "
            "diameter and finish; shot peening raises it clearly. The safety S_h, which keeps the preload, is "
            "the one to look at."
        ),
        "formulas_latex": [
            r"w = \frac{D}{d}, \quad k = \frac{4 w - 1}{4 w - 4} + \frac{0.615}{w}",
            r"\tau_1 = k \frac{8 D F_1}{\pi d^3}, \quad \tau_2 = k \frac{8 D F_2}{\pi d^3}",
            r"\tau_a = \frac{\tau_2 - \tau_1}{2}, \quad \tau_m = \frac{\tau_2 + \tau_1}{2}",
            r"\tau_W = \frac{\tau_{Da}}{1 - \tau_{Dm} / \tau_B}, \quad \tau_A = \tau_W \left( 1 - \frac{\tau_m}{\tau_B} \right)",
            r"S_h = \frac{1 - \tau_1 / \tau_B}{\tau_a (1 / \tau_W + 1 / \tau_B)}",
            r"S_v = \frac{1}{\tau_a / \tau_W + \tau_m / \tau_B}, \quad S_S = \frac{\tau_S}{\tau_2}",
            r"F_{zul} = F_1 + (F_2 - F_1) \frac{S_h}{S}",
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
    "mechanical/M-5110": {
        "group": "springs",
        "slug": "m-5110-spring-presetting",
        "featured_case": "M-5110-V1",
        "guidance": (
            "Use this when a spring has to keep its length under a high load. Wind it longer by the loss of "
            "length, press it to solid a few times and it stays. The stress left in the wire works against "
            "the load, so the spring carries up to a third more before it sets again."
        ),
        "formulas_latex": [
            r"c = \frac{G d^4}{8 D^3 n}, \quad \tau_e = \frac{8 D c s_v}{\pi d^3}, \quad \kappa = \frac{\tau_S}{\tau_e}",
            r"F_v = \frac{4}{3} \tau_S \left( 1 - \frac{\kappa^3}{4} \right) \frac{\pi d^3}{8 D}",
            r"s_e = \frac{F_v}{c}, \quad \Delta L = s_v - s_e, \quad L_0 = L_w - \Delta L",
            r"\tau_r = \tau_S - \frac{8 D F_v}{\pi d^3}",
            r"\tau_0 = \frac{8 D F}{\pi d^3}, \quad \tau_v = \tau_0 + \tau_r, \quad S = \frac{F_v}{F}",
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
    "mechanical/M-5113": {
        "group": "springs",
        "slug": "m-5113-conical-spring",
        "featured_case": "M-5113-V2",
        "guidance": (
            "Use this where a spring should get stiffer under load or fold down to a small height. Up to the "
            "transition force it works like a cylindrical spring. Then the wide coils lie down one after the "
            "other and the rate rises. If the taper per coil is larger than the wire, the coils fit into each "
            "other."
        ),
        "formulas_latex": [
            r"R_0 = \frac{G d^4}{2 n (D_1 + D_2) (D_1^2 + D_2^2)}",
            r"h_c = \sqrt{d^2 - c^2}, \quad c = \frac{D_2 - D_1}{2 n}, \quad h_c = 0 \text{ for } c \ge d",
            r"a = p - h_c, \quad s_B = n a, \quad L_0 = n p + d, \quad L_B = n h_c + d",
            r"F_T = \frac{a G d^4}{8 D_2^3}, \quad s_T = \frac{F_T}{R_0}, \quad F_B = \frac{a G d^4}{8 D_1^3}",
            r"F_T < F < F_B: D_F = \sqrt[3]{\frac{a G d^4}{8 F}}, \quad F \le F_T: D_F = D_2",
            r"n_F = \frac{n (D_F - D_1)}{D_2 - D_1}",
            r"s_F = a (n - n_F) + \frac{2 F n_F (D_1 + D_F) (D_1^2 + D_F^2)}{G d^4}",
            r"R = \frac{G d^4}{2 n_F (D_1 + D_F) (D_1^2 + D_F^2)}",
            r"\tau_k = \frac{8 k F D_F}{\pi d^3}, \quad k = \frac{4 w - 1}{4 w - 4} + \frac{0.615}{w}, \quad w = \frac{D_F}{d}",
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
    "mechanical/M-5115": {
        "group": "springs",
        "slug": "m-5115-variable-pitch-spring",
        "featured_case": "M-5115-V1",
        "guidance": (
            "Use this for springs that must be soft for an empty machine and stiff for a full one, for "
            "example on vehicles and valves. The narrow gaps close first and take their coils out of work, so "
            "the rate climbs. Because the rate changes, the natural frequency changes too, and such springs "
            "seldom start to swing by themselves."
        ),
        "formulas_latex": [
            r"R_1 = \frac{G d^4}{8 D^3} \text{ for a single coil}",
            r"s_F = \sum n_i \min \left( \frac{F_s}{R_1}, g_i \right)",
            r"R = \frac{R_1}{n_f}, \quad n_f = \sum n_i \text{ of the coils with } g_i > \frac{F_s}{R_1}",
            r"F_1 = R_1 \min(g_i), \quad F_c = R_1 \max(g_i), \quad s_c = \sum n_i g_i",
            r"\tau_k = \frac{8 k D F_s}{\pi d^3}, \quad k = \frac{4 w - 1}{4 w - 4} + \frac{0.615}{w}, \quad w = \frac{D}{d}",
            r"W = \sum \frac{n_i R_1}{2} \min \left( \frac{F_s}{R_1}, g_i \right)^2, \quad q = \frac{F_c}{m g}",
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
    "mechanical/M-5204": {
        "group": "springs",
        "slug": "m-5204-extension-spring-fatigue",
        "featured_case": "M-5204-V1",
        "guidance": (
            "Use this for a pull spring that works all day. Such springs often break not in the coils but at "
            "the hook, where the wire is bent sharply and the force also bends it. Give the hook a large "
            "radius and the bend at its foot too. The smallest of the three safeties decides. If the hook is "
            "the weak spot, a smaller load swing helps more than thicker coils."
        ),
        "formulas_latex": [
            r"\text{coils: } \tau = k\!\left( \frac{D}{d} \right) \frac{8 D F}{\pi d^3}; \quad \text{bend: } \tau_t = k\!\left( \frac{2 r_t}{d} \right) \frac{8 D F}{\pi d^3}",
            r"k(w) = \frac{4 w - 1}{4 w - 4} + \frac{0.615}{w}",
            r"\text{hook: } \sigma = q \frac{32 F r_h}{\pi d^3} + \frac{4 F}{\pi d^2}",
            r"q = \frac{(r_n - r_i) d}{8 (r_h - r_n) r_i}, \quad r_i = r_h - \frac{d}{2}, \quad r_n = \frac{r_h + \sqrt{r_h^2 - d^2 / 4}}{2}",
            r"\tau_W = \frac{\tau_{Da}}{1 - \tau_{Dm} / \tau_B}, \quad S_K = \frac{1 - \tau_1 / \tau_B}{\tau_a (1 / \tau_W + 1 / \tau_B)}, \quad S_B: \tau_t",
            r"\sigma_W = \frac{\sigma_{Da}}{1 - \sigma_{Dm} / R_m}, \quad S_A = \frac{1 - \sigma_1 / R_m}{\sigma_a (1 / \sigma_W + 1 / R_m)}",
            r"S_h = \min(S_K, S_A, S_B), \quad F_{zul} = F_1 + (F_2 - F_1) \frac{S_h}{S}",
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
    "mechanical/M-5303": {
        "group": "springs",
        "slug": "m-5303-torsion-spring-fatigue",
        "featured_case": "M-5303-V1",
        "guidance": (
            "Use this for springs in hinges, levers and clips that turn back and forth many times. The wire "
            "is bent, and the stress is highest at the inner side of the coil. A tightly wound spring suffers "
            "more there. Load the spring so that it winds up, not so that it opens. The legs need their own "
            "check if they are bent sharply."
        ),
        "formulas_latex": [
            r"q = \frac{(r_n - r_i) d}{8 (r - r_n) r_i}, \quad r = \frac{D}{2}, \quad r_i = r - \frac{d}{2}, \quad r_n = \frac{r + \sqrt{r^2 - d^2 / 4}}{2}",
            r"\sigma_1 = q \frac{32 M_1}{\pi d^3}, \quad \sigma_2 = q \frac{32 M_2}{\pi d^3}, \quad w = \frac{D}{d}",
            r"\sigma_a = \frac{\sigma_2 - \sigma_1}{2}, \quad \sigma_m = \frac{\sigma_2 + \sigma_1}{2}",
            r"\sigma_W = \frac{\sigma_{Da}}{1 - \sigma_{Dm} / R_m}, \quad \sigma_A = \sigma_W \left( 1 - \frac{\sigma_m}{R_m} \right)",
            r"S_h = \frac{1 - \sigma_1 / R_m}{\sigma_a (1 / \sigma_W + 1 / R_m)}, \quad S_v = \frac{1}{\sigma_a / \sigma_W + \sigma_m / R_m}",
            r"M_{zul} = M_1 + (M_2 - M_1) \frac{S_h}{S}, \quad S_S = \frac{R_e \pi d^3}{32 M_2}",
        ],
    },
    "mechanical/M-5305": {
        "group": "springs",
        "slug": "m-5305-double-torsion-spring",
        "featured_case": "M-5305-V1",
        "guidance": (
            "Use this for door closers, clips, mousetraps and pedals, where the force acts in the middle "
            "between two coils. Each coil takes half of the moment, and the rate is four times that of one "
            "spring with all the coils in a row. Load it so that the coils close, and leave room for them on "
            "the rod."
        ),
        "formulas_latex": [
            r"l = \pi D n + \frac{R + R_s}{3}, \quad c = \frac{2 E \pi d^4}{64 l}",
            r"M = F R = c \varphi, \quad W = \frac{M \varphi}{2}",
            r"\sigma = \frac{32 (M / 2)}{\pi d^3}, \quad \sigma_q = q \sigma, \quad w = \frac{D}{d}",
            r"D_i = \frac{D n}{n + \varphi / 360^\circ} - d, \quad L_K = 2 d \left( n + 1 + \frac{\varphi}{360^\circ} \right)",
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
    "mechanical/M-5307": {
        "group": "springs",
        "slug": "m-5307-spiral-spring",
        "featured_case": "M-5307-V1",
        "guidance": (
            "Use this for return springs, measuring instruments, cable reels and wind-up drives. Turns cost "
            "length: twice the length gives twice the turns at the same torque and stress. In a drum a strip "
            "that fills half of the room gives the most turns."
        ),
        "formulas_latex": [
            r"I = \frac{b t^3}{12}, \quad c = \frac{E I}{L}, \quad M_1 = 2 \pi c",
            r"M_0 = 2 \pi c N, \quad \sigma_b = \frac{6 M_0}{b t^2}, \quad W = \frac{M_0^2}{2 c}",
            r"M_{zul} = \frac{\sigma_{zul} b t^2}{6}, \quad N_{zul} = \frac{M_{zul}}{M_1}, \quad \sigma_K = \frac{E t}{d_K + t}",
            r"D_1 = \sqrt{d_K^2 + \frac{4 L t}{\pi}}, \quad D_2 = \sqrt{D_H^2 - \frac{4 L t}{\pi}}",
            r"N_H = \frac{(D_1 - d_K) - (D_H - D_2)}{2 t}",
            r"f = \frac{4 L t}{\pi (D_H^2 - d_K^2)}, \quad L_{opt} = \frac{\pi (D_H^2 - d_K^2)}{8 t}",
        ],
    },
    "mechanical/M-5308": {
        "group": "springs",
        "slug": "m-5308-constant-force-spring",
        "featured_case": "M-5308-V1",
        "guidance": (
            "Use this for counterweights, cable reels, tape measures and brush holders. The pull stays the "
            "same over the whole travel because at any moment only a short piece of strip changes its "
            "curvature. Thicker strip pulls much harder but is stressed more and lasts for fewer strokes. The "
            "first bit of travel, until the strip lies flat, is softer."
        ),
        "formulas_latex": [
            r"E' = \frac{E}{1 - \nu^2}, \quad I = \frac{b t^3}{12}, \quad \kappa_n = \frac{2}{D_n}, \; \kappa_s = \frac{2}{D_s}, \; \kappa_o = \frac{2}{D_o}",
            r"\text{straight strip: } F = \frac{E' I}{2} [\kappa_n^2 - (\kappa_n - \kappa_s)^2]",
            r"\text{output drum: } F = \frac{E' I}{2} [(\kappa_n + \kappa_o)^2 - (\kappa_n - \kappa_s)^2], \quad T = \frac{F D_o}{2}",
            r"\sigma = \frac{E' t \kappa_n}{2} \text{ or } \frac{E' t (\kappa_n + \kappa_o)}{2}, \quad \sigma_0 = \frac{E' t \kappa_n}{2}, \quad \sigma_s = \frac{E' t (\kappa_n - \kappa_s)}{2}",
            r"L = s + n_d \pi D_s, \quad D_c = \sqrt{D_s^2 + \frac{4 L t}{\pi}}, \quad n_o = \frac{s}{\pi D_o}",
            r"W = F s, \quad m = \rho b t L, \quad \varepsilon = \frac{\sigma (1 - \nu^2)}{E}",
        ],
    },
    "mechanical/M-5401": {
        "group": "springs",
        "slug": "m-5401-disc-spring",
        "featured_case": "M-5401-V1",
        "guidance": (
            "Use this for bearing preload, clamping units, overload clutches and bolts that must keep their "
            "force. Discs stacked the same way add their forces, discs stacked against each other add their "
            "travel. A cone that is high for its thickness gets softer as it is pressed flat, and a very high "
            "one snaps through. Friction between the discs is left out."
        ),
        "formulas_latex": [
            r"w = \frac{D_e - D_i}{2}, \; \Lambda = \ln \frac{D_e}{D_i}, \; D_c = \frac{D_e - D_i}{\Lambda}, \; \beta = \frac{h_0}{w}, \; \varphi = \frac{s_1}{w}",
            r"A = \frac{w [(D_e + D_i) - 2 D_c]}{4}, \quad E' = \frac{E}{1 - \nu^2}",
            r"F_1 = \frac{\pi E' \varphi}{w} \left[ 2 t A \left( \beta - \frac{\varphi}{2} \right) (\beta - \varphi) + \frac{t^3 \Lambda}{6} \right]",
            r"F_s = n F_1, \quad s_g = i s_1, \quad R = \frac{n}{i} \, \frac{dF_1}{ds_1}, \quad F_c = F_s(s_1 = h_0)",
            r"\sigma_I, \sigma_{II} = -\frac{E' \varphi}{D_i} \left[ (D_c - D_i) \left( \beta - \frac{\varphi}{2} \right) \pm t \right]",
            r"\sigma_{IV}, \sigma_{III} = \frac{E' \varphi}{D_e} \left[ (D_e - D_c) \left( \beta - \frac{\varphi}{2} \right) \mp t \right], \quad \sigma_{OM} = -\frac{E' \varphi t}{D_c}",
            r"s_m = i w \left\{ \beta - \sqrt{\frac{1}{3} \left( \beta^2 - \frac{t^2 \Lambda}{6 A} \right)} \right\} \text{ if this is less than } i h_0",
            r"L_0 = i (h_0 + n t), \quad L = L_0 - s_g, \quad W = \int F_s \, ds_g",
        ],
    },
    "mechanical/M-5404": {
        "group": "springs",
        "slug": "m-5404-disc-spring-friction",
        "featured_case": "M-5404-V1",
        "guidance": (
            "Use this when a stack of disc springs has to give an exact force or damp shocks. Discs that lie "
            "in each other rub, so the force on the way in is higher than on the way back. For a valve or a "
            "clutch the lower force counts. For a buffer the friction is welcome, but the heat must get away. "
            "Grease the discs and harden the plates."
        ),
        "formulas_latex": [
            r"w = \frac{D_e - D_i}{2}, \quad F_0 = n F_{disc}(s_1), \quad s_1 = \frac{s}{i}",
            r"r_c = \frac{w}{\ln(D_e / D_i)}, \quad z_i = \frac{t}{2} + \frac{(h_0 - s_1) (r_c - D_i / 2)}{w}",
            r"z_e = \frac{t}{2} + \frac{(h_0 - s_1) (D_e / 2 - r_c)}{w}",
            r"w_M = \frac{\mu_M (n - 1) t}{w}",
            r"w_R = \frac{\mu_R \sum z}{i w}, \quad \sum z = z_i + z_e \text{ for odd } i, \; 2 z_e \text{ or } 2 z_i \text{ for even } i",
            r"F_1 = \frac{F_0}{1 - w_M - w_R}, \quad F_2 = \frac{F_0}{1 + w_M + w_R}, \quad \Delta F = F_1 - F_2",
            r"W_1 = \int F_1 \, ds, \quad W_v = \int (F_1 - F_2) \, ds, \quad q_v = \frac{W_v}{W_1}, \quad \eta = \frac{W_v}{2 \pi \int F_0 \, ds}",
        ],
    },
    "mechanical/M-5405": {
        "group": "springs",
        "slug": "m-5405-disc-spring-flats",
        "featured_case": "M-5405-V1",
        "guidance": (
            "Use this for thick disc springs with ground faces at the edges. The faces keep the discs from "
            "digging into each other, but they shorten the lever, and the disc would be too stiff. So it is "
            "made a little thinner until it gives the same force as the plain disc at three quarters of its "
            "travel. Discs with and without faces must not be mixed."
        ),
        "formulas_latex": [
            r"w = \frac{D_e - D_i}{2}, \quad w_r = w - 2 b_k, \quad h_r = l_0 - t_r, \quad \beta = \frac{h_r}{w_r}, \quad \varphi = \frac{s}{w_r}",
            r"\Lambda = \ln \frac{D_e}{D_i}, \quad D_c = \frac{2 w}{\Lambda}, \quad A = \frac{w [(D_e + D_i) - 2 D_c]}{4}, \quad E' = \frac{E}{1 - \nu^2}",
            r"F = \frac{\pi E' \varphi}{w_r} \left[ 2 t_r A \left( \beta - \frac{\varphi}{2} \right) (\beta - \varphi) + \frac{t_r^3 \Lambda}{6} \right]",
            r"t_r: \; F = F_p \text{ at } s = 0.75 (l_0 - t), \quad F_p \text{ with } t \text{ and } w",
            r"\sigma_{I, II} = -\frac{E' \varphi}{D_i} \left[ (D_c - D_i) \left( \beta - \frac{\varphi}{2} \right) \pm t_r \right]",
            r"\sigma_{IV, III} = \frac{E' \varphi}{D_e} \left[ (D_e - D_c) \left( \beta - \frac{\varphi}{2} \right) \mp t_r \right], \quad \sigma_{OM} = -\frac{E' \varphi t_r}{D_c}",
        ],
    },
    "mechanical/M-5407": {
        "group": "springs",
        "slug": "m-5407-disc-spring-guide",
        "featured_case": "M-5407-V1",
        "guidance": (
            "Use this after you have chosen the disc springs. A stack needs a rod inside or a tube outside, "
            "or it slides apart. Leave the small gap shown here, because the discs spread when they are "
            "pressed. For a spring that works many times, press it together a little when you install it. "
            "Otherwise the upper inner edge can crack."
        ),
        "formulas_latex": [
            r"\text{mandrel: } D_g = D_i - c; \quad \text{sleeve: } D_g = D_e + c",
            r"c = 0.2, 0.3, 0.4, 0.5 \text{ mm up to } 16, 20, 26, 31.5 \text{ mm}",
            r"c = 0.6, 0.8, 1, 1.6 \text{ mm up to } 50, 80, 140, 250 \text{ mm}",
            r"L_0 = i (h_0 + n t), \quad L_c = i n t",
            r"s_a = 0.15 i h_0, \quad s_b = 0.20 i h_0, \quad q = \frac{s_1}{i h_0}",
            r"L_1 = L_0 - s_1, \text{ or } L_0 - s_a \text{ if } s_1 \text{ is not given}",
        ],
    },
    "mechanical/M-5408": {
        "group": "springs",
        "slug": "m-5408-slotted-disc-spring",
        "featured_case": "M-5408-V1",
        "guidance": (
            "Use this for clutch springs and other discs with fingers. The closed ring outside is the spring; "
            "the fingers are only levers that make the force small and the travel long. A thin, steep ring "
            "gives a force that stays nearly equal over a long travel, which keeps a clutch tight as it "
            "wears. Round the ends of the slots, because cracks begin there."
        ),
        "formulas_latex": [
            r"w = \frac{D_e - D_i}{2}, \quad \beta = \frac{h_0}{w}, \quad \Lambda = \ln \frac{D_e}{D_i}, \quad D_c = \frac{2 w}{\Lambda}, \quad A = \frac{w [(D_e + D_i) - 2 D_c]}{4}",
            r"M(\varphi) = \frac{\pi E \varphi}{1 - \nu^2} \left[ 2 t A \left( \beta - \frac{\varphi}{2} \right) (\beta - \varphi) + \frac{t^3 \Lambda}{6} \right]",
            r"L = \frac{D_s - D_f}{2}, \quad F = \frac{M}{L}, \quad s_r = \varphi L, \quad s = s_r + s_f, \quad k_l = \frac{L}{w}",
            r"s_f = \frac{12 F}{E t^3} \int_{D_f / 2}^{D_i / 2} \frac{x^2}{2 \pi r - z b_s} \, dr, \quad x = r - \frac{D_f}{2}",
            r"\sigma_f = \frac{3 F (D_i - D_f)}{t^2 (\pi D_i - z b_s)}",
            r"\sigma_v = \sqrt{\sigma_I^2 + \sigma_f^2 + |\sigma_I| \sigma_f}, \quad S = \frac{R_e}{\sigma_v}",
            r"\sigma_I \ldots \sigma_{IV}: \text{ as for the plain disc spring with } D_e, D_i, t",
        ],
    },
    "mechanical/M-5409": {
        "group": "springs",
        "slug": "m-5409-wave-spring",
        "featured_case": "M-5409-V1",
        "guidance": (
            "Use this for flat rings with waves that fill a gap or preload a bearing where a coil spring "
            "would be too long. More waves make the spring much stiffer. Turns that lie crest to crest add "
            "travel, nested strips add force. The ring grows in diameter as it goes flat, so leave it room in "
            "the bore and on the shaft."
        ),
        "formulas_latex": [
            r"\alpha = \frac{\pi}{N}, \quad k = \tan \frac{\alpha}{2}, \quad V = \frac{F}{2 n N}, \quad r = \frac{D_m}{2}",
            r"M(\theta) = V r (k \cos \theta - \sin \theta), \quad T(\theta) = V r (k \sin \theta + \cos \theta - 1)",
            r"I_b = \int_0^{\alpha} (k \cos \theta - \sin \theta)^2 d\theta, \quad I_t = \int_0^{\alpha} (k \sin \theta + \cos \theta - 1)^2 d\theta",
            r"s_1 = V r^3 \left[ \frac{12 I_b}{E b t^3} + \frac{I_t}{G J} \right], \quad R = \frac{F}{i s_1}, \quad s_c = i h",
            r"\sigma_b = \frac{6 V r k}{b t^2}, \quad \tau = \frac{V r}{W_t} \left[ \frac{1}{\cos(\alpha / 2)} - 1 \right]",
            r"L_0 = i (h + n t), \quad \Delta D = \frac{(h N)^2}{4 D_m}",
        ],
    },
    "mechanical/M-5501": {
        "group": "springs",
        "slug": "m-5501-leaf-spring",
        "featured_case": "M-5501-V1",
        "guidance": (
            "Use this for flat springs, contact blades and leaf springs. A triangle has the same stress over "
            "its whole length, so it stores more energy than a rectangle of the same weight. A stack of "
            "leaves is the same triangle cut into strips. Give the allowable stress to get the largest force "
            "and travel."
        ),
        "formulas_latex": [
            r"\text{clamped: } l = L, \; F_1 = F; \quad \text{loaded in the middle: } l = \frac{L}{2}, \; F_1 = \frac{F}{2}",
            r"\text{one leaf: } k = \frac{b_1}{b}, \quad \text{stack: } k = \frac{n_1}{n}",
            r"K = \frac{3}{(1 - k)^3} \left( \frac{1}{2} - 2 k + \frac{3 k^2}{2} - k^2 \ln k \right), \quad K(1) = 1, \quad K(0) = 1.5",
            r"s_F = \frac{4 K F_1 l^3}{E n b t^3}, \quad R = \frac{F}{s_F}",
            r"\sigma_b = \frac{6 F_1 l}{n b t^2}",
            r"W = \frac{F s_F}{2}, \quad F_{max} = \frac{F \sigma_{zul}}{\sigma_b}, \quad t_{req} = \sqrt{\frac{6 F_1 l}{n b \sigma_{zul}}}",
        ],
    },
    "mechanical/M-5502": {
        "group": "springs",
        "slug": "m-5502-leaf-spring-pack",
        "featured_case": "M-5502-V1",
        "guidance": (
            "Use this for vehicle springs made of several leaves. The leaves that reach to the eyes bend more "
            "sharply and carry half as much stress again as the shorter ones. If they are made a little "
            "flatter, so that a gap is left before clamping, all leaves share the load evenly. The leaves rub "
            "on each other, which damps but also makes the ride harder."
        ),
        "formulas_latex": [
            r"l = \frac{L - e}{2}, \quad P = \frac{F}{2}, \quad n = n_f + n_g, \quad C_l = \frac{l^3}{E b t^3}",
            r"R = 2 \left[ \frac{n_f}{4 C_l} + \frac{n_g}{6 C_l} \right] = \frac{E b t^3 (3 n_f + 2 n_g)}{6 l^3}",
            r"\sigma_{f0} = \frac{18 P l}{b t^2 (3 n_f + 2 n_g)}, \quad \sigma_{g0} = \frac{2}{3} \sigma_{f0}",
            r"c_{eq} = \frac{2 P C_l}{n}, \quad P_c = \frac{c_u}{C_l (4 / n_f + 6 / n_g)}, \quad F_b = 2 P_c",
            r"\sigma_f = \sigma_{f0} - \frac{6 P_c l}{n_f b t^2}, \quad \sigma_g = \sigma_{g0} + \frac{6 P_c l}{n_g b t^2}",
            r"w = \frac{\mu t (n - 1)}{l}, \quad F_1 = F (1 + w), \quad F_2 = F (1 - w), \quad W_v = w F s",
        ],
    },
    "mechanical/M-5503": {
        "group": "springs",
        "slug": "m-5503-ring-spring",
        "featured_case": "M-5503-V1",
        "guidance": (
            "Use this for buffers, presses and overload stops, where a short and stiff spring has to swallow "
            "a blow. Friction between the cones takes up much of the energy, so the spring hardly kicks back. "
            "The cone must be steeper than the friction angle, or the rings stay stuck."
        ),
        "formulas_latex": [
            r"\rho = \arctan \mu, \quad N_u = \frac{F}{\pi \tan(\beta + \rho)}",
            r"\sigma_a = \frac{N_u}{A_a}, \quad \sigma_i = \frac{N_u}{A_i}",
            r"s = \frac{n (\sigma_a D_a + \sigma_i D_i)}{2 E \tan \beta}, \quad c = \frac{F}{s}, \quad W = \frac{F s}{2}",
            r"F_r = F \frac{\tan(\beta - \rho)}{\tan(\beta + \rho)}, \quad F_e = F \frac{\tan \beta}{\tan(\beta + \rho)}, \quad \psi = 1 - \frac{F_r}{F}",
            r"F_{zul} = \frac{F}{\max(\sigma_a / \sigma_{az}, \sigma_i / \sigma_{iz})}, \quad F_c = F \frac{s_{max}}{s}",
        ],
    },
    "mechanical/M-5504": {
        "group": "springs",
        "slug": "m-5504-wire-form",
        "featured_case": "M-5504-V2",
        "guidance": (
            "Use this for hooks, clips and snap wires of any flat shape. Write the wire as straight pieces "
            "and bends, from the clamp to the free end, and put the force on the end. The stress is highest "
            "at the clamp or inside a tight bend. For a symmetric clip calculate one half and take half of "
            "the opening. Bends with a larger radius last longer."
        ),
        "formulas_latex": [
            r"a_x = x_e - x, \quad a_y = y_e - y, \quad M_z = a_x F_y - a_y F_x",
            r"T = F_z (a_y \cos \gamma - a_x \sin \gamma), \quad M_q = -F_z (a_y \sin \gamma + a_x \cos \gamma)",
            r"I = \frac{\pi d^4}{64}, \quad u_x = -\int \frac{M_z a_y}{E I} dl, \quad u_y = \int \frac{M_z a_x}{E I} dl, \quad \theta = \int \frac{M_z}{E I} dl",
            r"u_z = \frac{1}{F_z} \int \left[ \frac{T^2}{2 G I} + \frac{M_q^2}{E I} \right] dl, \quad G = \frac{E}{2 (1 + \nu)}",
            r"F = \sqrt{F_x^2 + F_y^2 + F_z^2}, \quad s = \frac{u_x F_x + u_y F_y + u_z F_z}{F}, \quad R = \frac{F}{s}",
            r"\sigma_b = \frac{32 \sqrt{(k_b M_z)^2 + M_q^2}}{\pi d^3}, \quad \tau = \frac{16 T}{\pi d^3}, \quad \sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}",
        ],
    },
    "mechanical/M-5505": {
        "group": "springs",
        "slug": "m-5505-flat-strip-spring",
        "featured_case": "M-5505-V2",
        "guidance": (
            "Use this for clips, contact springs and small brackets cut from thin spring strip. The stress is "
            "highest at the clamp, and a sharp bend makes it higher still. Keep the inner radius of a bend "
            "above the value in the result, or the strip cracks while it is being bent. For a spring that "
            "works many times, the change of stress counts most."
        ),
        "formulas_latex": [
            r"\text{cantilever: } \sigma_b = \frac{6 F l}{b s^2}, \quad c = \frac{E b s^3}{4 l^3}",
            r"\text{two supports: } \sigma_b = \frac{3 F l}{2 b s^2}, \quad c = \frac{4 E b s^3}{l^3}",
            r"\text{clamped and supported: } \sigma_b = \frac{9 F l}{8 b s^2}, \quad c = \frac{64 E b s^3}{7 l^3}",
            r"F = c f, \quad \sigma_k = k \sigma_b, \quad e = R - \frac{s}{\ln \frac{2 R + s}{2 R - s}}, \quad k = \frac{s (s/2 - e)}{6 e (R - s/2)}",
            r"\sigma_{zul} = 0.75 R_m, \quad \eta = \frac{\sigma_k}{\sigma_{zul}}, \quad F_{zul} = \frac{F}{\eta}",
            r"\sigma_h = \sigma_k \left(1 - \frac{F_1}{F}\right), \quad \sigma_{hzul} = 0.6 \sigma_{zul}",
            r"r_{min} = 2 s \text{ soft}, \; s \text{ copper alloy}; \; \text{hardened: } 8 s, 7 s, 6 s \text{ for } s \le 0.25, 0.5, 3 \text{ mm}",
        ],
    },
    "mechanical/M-5601": {
        "group": "isolation-buffers",
        "slug": "m-5601-rubber-block-spring",
        "featured_case": "M-5601-V1",
        "guidance": (
            "Use this for machine mounts, bridge bearings and bonded buffers. Between plates a thin pad is "
            "many times stiffer in compression than in shear, because the rubber cannot get out of the way. "
            "Metal sheets inside the pad make it stiffer against pressing and leave the shear as it was."
        ),
        "formulas_latex": [
            r"S = \frac{d}{4 t} \text{ (round)}, \quad \frac{a b}{2 (a + b) t} \text{ (rectangle)}",
            r"\text{round, no change of volume: } E_c = 3 G (1 + 2 S^2)",
            r"\text{round: } E_c = 3 G + K \left[ 1 - \frac{2 I_1(x)}{x I_0(x)} \right], \quad x = \frac{d}{2 t} \sqrt{\frac{12 G}{K}}",
            r"\text{rectangle: } E_c = 3 G + \sum_n \frac{8}{n^2 \pi^2} \cdot \frac{12 G}{t^2 \kappa^2} \left[ 1 - \frac{\tanh(\kappa b / 2)}{\kappa b / 2} \right]",
            r"n = 1, 3, 5, \ldots, \quad \kappa^2 = \left( \frac{n \pi}{a} \right)^2 + \frac{12 G}{K t^2}",
            r"k_c = \frac{E_c A}{N t}, \quad k_s = \frac{G A}{N t}",
            r"f = \frac{F}{k_c}, \quad \varepsilon = \frac{f}{N t}, \quad f_s = \frac{F_s}{k_s}, \quad \gamma = \frac{f_s}{N t}",
        ],
    },
    "mechanical/M-5602": {
        "group": "isolation-buffers",
        "slug": "m-5602-rubber-bush",
        "featured_case": "M-5602-V1",
        "guidance": (
            "Use this for suspension arms, engine mounts and link ends. Across the axis the bush is many "
            "times stiffer than in twist, which is what makes it a good joint. The true radial stiffness of a "
            "bush lies between the values for a short and a long one; a bush longer than its diameter is "
            "close to the long one."
        ),
        "formulas_latex": [
            r"a = \frac{d_i}{2}, \quad b = \frac{d_e}{2}, \quad t = b - a",
            r"k_{\varphi} = \frac{4 \pi G L}{1 / a^2 - 1 / b^2}, \quad k_a = \frac{2 \pi G L}{\ln(b / a)}",
            r"k_r = \frac{2 \pi G L \kappa (\kappa + 1) (a^2 + b^2)}{\kappa^2 (a^2 + b^2) \ln(b / a) - (b^2 - a^2)}",
            r"\kappa = \tfrac{5}{3}: \; k_{r1} \text{ (short)}, \quad \kappa = 1: \; k_{r2} \text{ (long)}",
            r"\tau_t = \frac{T}{2 \pi a^2 L}, \quad \tau_a = \frac{F_a}{2 \pi a L}, \quad p = \frac{F_r}{2 a L}",
            r"\varphi = \frac{T}{k_{\varphi}}, \quad f_a = \frac{F_a}{k_a}, \quad f_r = \frac{F_r}{k_r}, \quad \gamma = \frac{\sqrt{\tau_t^2 + \tau_a^2}}{G}",
        ],
    },
    "mechanical/M-5603": {
        "group": "isolation-buffers",
        "slug": "m-5603-shore-hardness-modulus",
        "featured_case": "M-5603-V1",
        "guidance": (
            "Use this when a data sheet states only the hardness of a rubber and you need its stiffness for a "
            "mount, a seal or a buffer. A small needle measures how far the rubber gives way. The two "
            "relations differ, and real compounds scatter around both. So treat the modulus as a first "
            "estimate and test the part when the stiffness matters."
        ),
        "formulas_latex": [
            r"S = 100 \, \mathrm{erf}\!\left( 3.186 \cdot 10^{-4} \sqrt{E_{BS}} \right), \quad E_{BS} \text{ in Pa}",
            r"E_G = \frac{0.0981 (56 + 7.62336 S)}{0.137505 (254 - 2.54 S)} \text{ in MPa}",
            r"G = \frac{E_{BS}}{3}",
        ],
    },
    "mechanical/M-5604": {
        "group": "isolation-buffers",
        "slug": "m-5604-vibration-isolation",
        "featured_case": "M-5604-V1",
        "guidance": (
            "Use this to put a machine on rubber or steel spring mounts. Use the lowest exciting frequency, "
            "in most cases the speed of the shaft. Give the wanted isolation to get the stiffness, then pick "
            "a mount from a catalogue and run it again with its real stiffness. A frequency ratio of 3 or "
            "more is a good aim."
        ),
        "formulas_latex": [
            r"f_0 = \frac{1}{2 \pi} \sqrt{\frac{z k}{m}} = \frac{1}{2 \pi} \sqrt{\frac{g}{\delta}}, \quad r = \frac{f}{f_0}",
            r"T = \sqrt{\frac{1 + (2 \zeta r)^2}{(1 - r^2)^2 + (2 \zeta r)^2}}, \quad \eta = 1 - T, \quad \Delta L = -20 \log_{10} T",
            r"\text{wanted isolation: } r^2 = A + \sqrt{A^2 + \frac{1}{T^2} - 1}, \quad A = 1 + 2 \zeta^2 \left( \frac{1}{T^2} - 1 \right)",
            r"k_m = \frac{m (2 \pi f_0)^2}{z}, \quad \delta_m = \frac{g}{(2 \pi f_0)^2}, \quad F_m = \frac{m g}{z}",
            r"T_{max} = T \text{ at } r^2 = \frac{\sqrt{1 + 8 \zeta^2} - 1}{4 \zeta^2}",
            r"F_T = T F_0, \quad x_0 = \frac{F_0}{z k_m \sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
        ],
    },
    "mechanical/M-5605": {
        "group": "isolation-buffers",
        "slug": "m-5605-vibration-mount-layout",
        "featured_case": "M-5605-V1",
        "guidance": (
            "Use this when the weight of a machine is not in the middle of its feet. Aim for equal deflection "
            "of all mounts: then the machine stands level and bouncing does not turn into rocking. Choose "
            "stiffer mounts where the load is larger, or move the mounts. Give both inertias to see the "
            "rocking frequencies."
        ),
        "formulas_latex": [
            r"\delta_i = \delta_S + a (x_i - x_S) + b (y_i - y_S), \quad F_i = k_i \delta_i",
            r"\sum F_i = m g, \quad \sum F_i (x_i - x_S) = 0, \quad \sum F_i (y_i - y_S) = 0",
            r"\tan \theta = \sqrt{a^2 + b^2}",
            r"x_C = \frac{\sum k_i x_i}{\sum k_i}, \quad y_C = \frac{\sum k_i y_i}{\sum k_i}, \quad e = \sqrt{(x_C - x_S)^2 + (y_C - y_S)^2}",
            r"f_0 = \frac{1}{2 \pi} \sqrt{\frac{\sum k_i}{m}}",
            r"f_1, f_2, f_3 \text{: } \det(K - (2 \pi f)^2 M) = 0, \quad M = \mathrm{diag}(m, J_y, J_x)",
        ],
    },
    "mechanical/M-5606": {
        "group": "isolation-buffers",
        "slug": "m-5606-buffer-selection",
        "featured_case": "M-5606-V1",
        "guidance": (
            "Use this for end stops of slides, conveyors, cranes and lifts. Do not forget the drive: a motor "
            "that keeps pushing can bring more energy than the moving mass. Take the energy per stroke and "
            "per hour to the catalogue. The effective mass tells you which version of a hydraulic buffer "
            "fits."
        ),
        "formulas_latex": [
            r"v_i = v \text{ or } \sqrt{2 g h}, \quad W_k = \frac{m v_i^2}{2}",
            r"F_P = F_D + m g \sin \beta, \quad W_D = F_P s_u, \quad W = \frac{W_k + W_D}{z}",
            r"F_{max} = \frac{W}{\eta s_u}, \quad a_{max} = \frac{z F_{max} - F_P}{m}",
            r"\text{allowed deceleration: } s_u = \frac{W_k}{\eta (m a_{zul} + F_P) - F_P}",
            r"m_e = \frac{2 W}{v_i^2}, \quad W_h = c W",
        ],
    },
    "mechanical/M-5607": {
        "group": "springs",
        "slug": "m-5607-gas-spring-flap",
        "featured_case": "M-5607-V1",
        "guidance": (
            "Use this for machine covers, hatches, tailgates and kitchen flaps. A good layout stays shut by "
            "itself, needs only a light pull and stays open at the top. Check it on the coldest and the "
            "hottest day, because the gas gets weaker and stronger with the temperature. Moving a fixing "
            "point by a few centimetres often helps more than another spring."
        ),
        "formulas_latex": [
            r"x_a = r_a \cos(\varphi + \delta), \; y_a = r_a \sin(\varphi + \delta), \; l = \sqrt{(x_a - x_b)^2 + (y_a - y_b)^2}",
            r"F = \frac{F_1 (t + 273.15) / 293.15}{1 - (1 - 1 / x)(l_e - l) / s}",
            r"M = z F \frac{y_a x_b - x_a y_b}{l}, \quad G = m g r_g \cos(\varphi + \gamma)",
            r"H = \frac{G - M}{r_h}",
            r"\varphi_b: \; G = M; \quad l_e - s \le l \le l_e",
        ],
    },
    "mechanical/M-7001": {
        "group": "couplings",
        "slug": "m-7001-coupling-selection",
        "featured_case": "M-7001-V1",
        "guidance": (
            "Use this first to choose a coupling. Take the service factor from the catalogue of the maker, "
            "because each maker sets it differently. For heavy loads that start under full motor torque, give "
            "the inertias too: the coupling carries only the part of the torque that speeds up the load."
        ),
        "formulas_latex": [
            r"T_N = \frac{P}{\omega}, \quad \omega = \frac{\pi n}{30}, \quad P_N = T_N \omega",
            r"T_c = K T_N, \quad u = \frac{T_c}{T_{KN}}",
            r"T_m = \frac{T_A J_2 + T_L J_1}{J_1 + J_2}",
            r"T_S = S T_m, \quad u_S = \frac{T_S}{T_{Kmax}}",
            r"u_n = \frac{n}{n_{max}}",
        ],
    },
    "mechanical/M-7002": {
        "group": "couplings",
        "slug": "m-7002-elastic-coupling-selection",
        "featured_case": "M-7002-V1",
        "guidance": (
            "Use this to pick a coupling with a rubber or plastic insert from a catalogue. The steady torque "
            "alone is not enough. Starting a motor gives a kick, and the coupling feels the share of it that "
            "has to speed up the other side. Heat softens the insert, and many starts per hour tire it. All "
            "three ratings must hold. For piston engines look at the vibration of the whole drive first."
        ),
        "formulas_latex": [
            r"T_N = \frac{30 P}{\pi n}, \quad T_{KN,req} = T_N S_t",
            r"M_A = \frac{J_L}{J_A + J_L}, \quad M_L = \frac{J_A}{J_A + J_L}",
            r"T_{SA} = T_{AS} M_A S_A, \quad T_{SL} = T_{LS} M_L S_A",
            r"T_{Kmax,req} = \max(T_{SA}, T_{SL}) S_z S_t + T_N S_t",
            r"T_{KW,req} = T_W S_t",
            r"u_N = \frac{T_{KN,req}}{T_{KN}}, \quad u_{max} = \frac{T_{Kmax,req}}{T_{Kmax}}, \quad u_W = \frac{T_{KW,req}}{T_{KW}}",
            r"u = \max(u_N, u_{max}, u_W)",
        ],
    },
    "mechanical/M-7003": {
        "group": "couplings",
        "slug": "m-7003-sleeve-clamp-coupling",
        "featured_case": "M-7003-V1",
        "guidance": (
            "Use this for simple rigid couplings on well aligned shafts. The pinned sleeve suits small "
            "torques. The split clamp coupling can be taken off without moving the shafts; it should carry "
            "the torque by friction, and a key is then only a safeguard. Choose the contact line if you do "
            "not know how well the halves fit."
        ),
        "formulas_latex": [
            r"\tau_d = \frac{16 T}{\pi d^3}, \quad \tau_D = \frac{16 T D}{\pi (D^4 - d^4)}",
            r"\text{pins: } \tau_p = \frac{4 T}{z_p \pi d_p^2 d}",
            r"\text{pins: } p_d = \frac{6 T}{z_p d_p d^2}, \quad p_D = \frac{4 T}{z_p d_p (D^2 - d^2)}",
            r"\text{clamp: } F_C = z F_V, \quad T_R = \kappa \mu F_C d, \quad S = \frac{T_R}{T}",
            r"\kappa = 1 \text{ (line)}, \; \frac{4}{\pi} \text{ (cosine)}, \; \frac{\pi}{2} \text{ (uniform)}",
            r"F_{req} = \frac{T}{\kappa \mu d z}, \quad p_C = \frac{F_C}{d l} \text{ (uniform)}, \; \frac{4 F_C}{\pi d l} \text{ (cosine)}",
        ],
    },
    "mechanical/M-7004": {
        "group": "couplings",
        "slug": "m-7004-pin-bush-coupling",
        "featured_case": "M-7004-V1",
        "guidance": (
            "Use this to check the pins and bushes of a flexible flange coupling. The pin works as a short "
            "cantilever, so a small gap between the flanges helps. Use the design torque with its service "
            "factor. If the pressure is too high, use longer bushes or a larger pin circle."
        ),
        "formulas_latex": [
            r"F = \frac{2 T}{z \xi D_1}",
            r"p = \frac{F}{d s}",
            r"M_b = F \left( c + \frac{s}{2} \right), \quad \sigma_b = \frac{32 M_b}{\pi d^3}, \quad \tau = \frac{4 F}{\pi d^2}",
            r"u_p = \frac{p}{p_{zul}}, \quad u_b = \frac{\sigma_b}{\sigma_{zul}}, \quad T_{zul} = \frac{T}{\max(u_p, u_b)}",
        ],
    },
    "mechanical/M-7005": {
        "group": "couplings",
        "slug": "m-7005-elastomer-spider",
        "featured_case": "M-7005-V1",
        "guidance": (
            "Use this to check the rubber star of a jaw coupling and the jaws of a hub you make yourself. "
            "Only every second arm carries, because the other half works when the torque turns round. Rubber "
            "gets weak when it is warm, so take the temperature factor seriously. The stiffness is a first "
            "guess for a vibration check."
        ),
        "formulas_latex": [
            r"T_d = T K_A K_t K_z, \quad p = \frac{8 T_d}{z b (D^2 - d_i^2)}",
            r"T_{zul} = \frac{p_{zul} z b (D^2 - d_i^2)}{8}, \quad S = \frac{T_{zul}}{T_d}",
            r"F = \frac{p b (D - d_i)}{2}, \quad r_m = \frac{D + d_i}{4}",
            r"\Delta s = \frac{s p}{E_c}, \quad \varphi = \frac{\Delta s}{r_m}, \quad c = \frac{T_d}{\varphi}",
            r"\tau = \frac{8 F}{\theta (D^2 - d_i^2)}, \quad \sigma_b = \frac{6 F b}{(D - d_i)(\theta r_m)^2}",
            r"v = \pi D n",
        ],
    },
    "mechanical/M-7006": {
        "group": "couplings",
        "slug": "m-7006-gear-coupling",
        "featured_case": "M-7006-V1",
        "guidance": (
            "Use this for toothed couplings on heavy drives. If the shafts are not in line, every tooth "
            "slides to and fro once per turn, and this wears it. So the tilt matters more than the torque: "
            "halve it and the sliding speed halves too. Crowned teeth keep the contact off the ends. The "
            "friction bends both shafts, even with a small offset."
        ),
        "formulas_latex": [
            r"F_t = \frac{2 T}{d}, \quad p = \frac{F_t}{\varphi z b h}, \quad T_{zul} = \frac{T p_{zul}}{p}",
            r"s = d \theta, \quad v_m = 2 s n, \quad v_{max} = \pi s n \quad (n \text{ in turns per second})",
            r"M_{\mu} = \frac{2 \mu T}{\pi}, \quad P_v = 4 \mu T \theta n, \quad \eta = 1 - \frac{2 \mu \theta}{\pi}, \quad F_a = \mu F_t",
            r"e = R_c \theta, \quad M_c = \frac{T e}{d}, \quad R_{max} = \frac{b}{2 \theta}",
            r"M = \sqrt{M_{\mu}^2 + M_c^2}, \quad \Delta r = l_s \tan \theta",
        ],
    },
    "mechanical/M-7008": {
        "group": "couplings",
        "slug": "m-7008-coupling-reaction",
        "featured_case": "M-7008-V1",
        "guidance": (
            "Use this to see what a badly aligned coupling does to the bearings. An elastic coupling pushes "
            "back like a spring when the shafts are not in line, and this force hangs on the free end of the "
            "shaft. The bearing next to the coupling gets the most. A coupling with two joints and a long "
            "spacer takes the same offset with much less force."
        ),
        "formulas_latex": [
            r"\text{single: } F_r = C_r \Delta r, \quad M_w = C_w \Delta w, \quad \theta = \Delta w",
            r"\text{double: } \theta_s = \frac{\Delta r}{l_s}, \quad \theta = \theta_s + \Delta w, \quad M_w = C_w \theta, \quad F_r = \frac{C_w (\theta + \theta_s)}{l_s}",
            r"F_a = C_a |\Delta a|, \quad M_b = F_r a + M_w",
            r"F_2 = \frac{M_b}{l}, \quad F_1 = F_r + F_2, \quad \sigma_b = \frac{32 M_b}{\pi d^3}",
            r"M_T = T \tan \theta, \quad F_T = \frac{M_T}{l}",
            r"u = S_n \left( \frac{\Delta r}{\Delta r_{zul}} + \frac{\Delta w}{\Delta w_{zul}} + \frac{|\Delta a|}{\Delta a_{zul}} \right)",
        ],
    },
    "mechanical/M-7009": {
        "group": "couplings",
        "slug": "m-7009-coupling-resonance",
        "featured_case": "M-7009-V1",
        "guidance": (
            "Use this for engines, piston compressors and other uneven drives. The running speed should lie "
            "well above the resonance speed, by 1.5 times or more, so that the coupling keeps the vibration "
            "away from the load. The engine then passes the resonance at each start; a coupling with more "
            "damping helps there."
        ),
        "formulas_latex": [
            r"f_e = \frac{1}{2 \pi} \sqrt{\frac{C (J_1 + J_2)}{J_1 J_2}}, \quad n_R = \frac{60 f_e}{h}, \quad r = \frac{n}{n_R}",
            r"\chi = \frac{\psi}{2 \pi}, \quad V = \sqrt{\frac{1 + \chi^2}{(1 - r^2)^2 + \chi^2}}, \quad V_R = \frac{\sqrt{1 + \chi^2}}{\chi}",
            r"\text{excited on the drive side: } T_W = \frac{T_i V J_2}{J_1 + J_2}",
            r"\text{excited on the load side: } T_W = \frac{T_i V J_1}{J_1 + J_2}",
            r"T_{max} = T_m + T_W, \quad T_R \text{ as } T_W \text{ with } V_R, \quad u = \frac{T_W}{T_{KW}}",
            r"P_W = \frac{\psi T_W^2}{2 C (1 + \chi^2)} \cdot \frac{h n}{60}",
        ],
    },
    "mechanical/M-7010": {
        "group": "couplings",
        "slug": "m-7010-universal-joint",
        "featured_case": "M-7010-V1",
        "guidance": (
            "Use this for a single joint, as in hand drives, steering columns and slow machines. The driven "
            "shaft speeds up and slows down twice per turn. At 10° the speed range is 3 %, at 30° already 29 "
            "%. For fast drives use two joints that cancel each other, see mechanical/M-7011."
        ),
        "formulas_latex": [
            r"\tan \varphi_2 = \frac{\tan \varphi}{\cos \beta}, \quad i = \frac{\cos \beta}{1 - \sin^2 \beta \cos^2 \varphi}, \quad n_2 = i n",
            r"\varepsilon_2 = -\frac{\omega^2 \cos \beta \sin^2 \beta \sin 2 \varphi}{(1 - \sin^2 \beta \cos^2 \varphi)^2}, \quad \omega = \frac{\pi n}{30}",
            r"n_{max} = \frac{n}{\cos \beta}, \quad n_{min} = n \cos \beta, \quad U = \tan \beta \sin \beta",
            r"\tan \Delta_{\varphi} = \frac{1 - \cos \beta}{2 \sqrt{\cos \beta}}",
            r"\varepsilon_{max} = |\varepsilon_2(\varphi_{\varepsilon})|, \quad \cos 2 \varphi_{\varepsilon} = \sqrt{q^2 + 2} - q, \quad q = \frac{2 - \sin^2 \beta}{2 \sin^2 \beta}",
            r"T_{max} = \frac{T}{\cos \beta}, \; T_{min} = T \cos \beta, \; M_1 = T \tan \beta, \; M_2 = T \sin \beta, \; T_J = J \varepsilon_{max}",
        ],
    },
    "mechanical/M-7011": {
        "group": "couplings",
        "slug": "m-7011-cardan-shaft",
        "featured_case": "M-7011-V4",
        "guidance": (
            "Use this for drive shafts in vehicles, rolling mills and pumps. The driven shaft turns evenly if "
            "both joint angles are equal and the two forks of the middle shaft lie in one plane, for joints "
            "that bend in one plane. Check that the forks were not put together one spline tooth off. Keep "
            "the speed well below the critical speed."
        ),
        "formulas_latex": [
            r"\text{constant speed: } \beta_1 = \beta_2 \text{ and } \zeta = 0; \quad \text{parallel shafts: } \sin \beta_1 = \sin \beta_2 = \frac{e}{L}",
            r"X = \frac{(\cos \beta_1 - \cos \beta_2)^2 \cos^2 \zeta + (1 - \cos \beta_1 \cos \beta_2)^2 \sin^2 \zeta}{\cos \beta_1 \cos \beta_2}",
            r"U = \sqrt{X (X + 4)}, \quad k = 1 + \frac{X + U}{2}, \quad n_{max} = k n, \quad n_{min} = \frac{n}{k}",
            r"\cos \beta_e = \frac{1}{k}, \quad \varepsilon_3 = \text{largest acceleration behind a joint with } \beta_e \text{, see M-7010}",
            r"U_2 = \tan \beta_1 \sin \beta_1, \quad \varepsilon_2 = \text{largest acceleration behind a joint with } \beta_1",
            r"n_c = \frac{30 \pi}{L^2} \sqrt{\frac{E}{\rho}} \cdot \frac{\sqrt{D^2 + d^2}}{4}",
        ],
    },
    "mechanical/M-7012": {
        "group": "couplings",
        "slug": "m-7012-joint-capacity",
        "featured_case": "M-7012-V1",
        "guidance": (
            "Use this to choose the size of a universal joint. The needles in the four small bearings only "
            "swing by the working angle, twice per turn, so the life falls as the angle grows. Half the angle "
            "doubles the life. Below about two degrees the needles hardly roll and wear dents into the pins, "
            "so do not set the joint fully straight."
        ),
        "formulas_latex": [
            r"F(\varphi) = \frac{T}{D_k} \sqrt{1 + \tan^2 \beta \cos^2 \varphi}, \quad F_{min} = \frac{T}{D_k}, \quad F_{max} = \frac{T}{D_k \cos \beta}",
            r"F_m = \left[ \frac{1}{2 \pi} \int_0^{2 \pi} F(\varphi)^{10/3} d\varphi \right]^{3/10}",
            r"n_e = \frac{n \beta}{90^\circ}, \quad L_h = \frac{10^6}{60 n_e} \left( \frac{C}{F_m} \right)^{10/3}, \quad N_L = 60 n L_h",
            r"C_{req} = F_m \left( \frac{60 n_e L_w}{10^6} \right)^{3/10}, \quad T_L = \frac{T C}{C_{req}}, \quad S_0 = \frac{C_0}{F_{max}}",
            r"\sigma_b = \frac{32 d F_{max} s}{\pi (d^4 - d_b^4)}, \quad \tau = \frac{4 F_{max}}{\pi (d^2 - d_b^2)}, \quad \sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}",
        ],
    },
    "mechanical/M-7013": {
        "group": "couplings",
        "slug": "m-7013-safety-coupling",
        "featured_case": "M-7013-V1",
        "guidance": (
            "Use this to protect a machine against jams. The lowest release torque has to stay above the "
            "largest torque in service, and the highest one below what the weakest part stands. Pins are "
            "cheap but have to be replaced; balls snap back. Put the coupling close to the place where the "
            "jam can happen."
        ),
        "formulas_latex": [
            r"\text{shear pins: } T_R = z m \frac{\pi d^2}{4} \tau_B \frac{D}{2}",
            r"T_{Rmin} = T_R (1 - \delta_{\tau}), \quad T_{Rmax} = T_R (1 + \delta_{\tau}), \quad d_{req} = d \sqrt{\frac{T_w}{T_R}}",
            r"\text{balls: } T_R = z F \tan(\alpha + \rho) \frac{D}{2}, \quad \tan \rho = \mu",
            r"T_{Rmin} \text{ with } \mu (1 - \delta_{\mu}), \quad T_{Rmax} \text{ with } \mu (1 + \delta_{\mu}), \quad F_{req} = \frac{F T_w}{T_R}",
            r"S_1 = \frac{T_{Rmin}}{T}, \quad S_2 = \frac{T_G}{T_{Rmax}}",
        ],
    },
    "mechanical/M-7014": {
        "group": "couplings",
        "slug": "m-7014-fluid-coupling",
        "featured_case": "M-7014-V1",
        "guidance": (
            "Use this to choose a coupling for a conveyor, a mill or a fan and to see how long it stands a "
            "blocked machine. The torque grows with the square of the speed and the fifth power of the size, "
            "so the next larger size carries far more. Take the performance number from the curve of the "
            "maker at your slip and filling."
        ),
        "formulas_latex": [
            r"M = \lambda \rho \omega_P^2 D^5, \quad \omega_P = 2 \pi n_P",
            r"D = \left( \frac{M}{\lambda \rho \omega_P^2} \right)^{1/5}",
            r"n_T = n_P (1 - s), \quad \eta = 1 - s",
            r"P_P = M \omega_P, \quad P_V = s P_P, \quad P_T = P_P - P_V",
            r"q = \frac{P_V}{C_t}, \quad t = \frac{\Delta t}{q}, \quad r = \frac{M}{M_L}",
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
    "mechanical/M-6009": {
        "group": "belt-drives",
        "slug": "m-6009-pulley-crown",
        "featured_case": "M-6009-V1",
        "guidance": (
            "Use this when a flat belt wanders off its pulley. A belt climbs to the largest diameter, so a "
            "slightly raised middle keeps it in place. Less than one percent of the diameter is enough. More "
            "crown does not help. It stretches the middle of the belt and wears it out. Line up the shafts "
            "first, because a crown cannot cure crooked shafts."
        ),
        "formulas_latex": [
            r"h_r = 0.003 D \ge 0.3 \text{ mm}, \quad h = \min(h_r, h_{max})",
            r"D_e = D - 2 h, \quad R = \frac{B^2}{8 h} + \frac{h}{2}",
            r"B_f = 0.4 B, \quad e = \frac{B - b}{2}",
            r"\varepsilon = \frac{2 h}{D}, \quad \Delta \sigma = E_b \varepsilon",
        ],
    },
    "mechanical/M-6010": {
        "group": "belt-drives",
        "slug": "m-6010-belt-bending-life",
        "featured_case": "M-6010-V1",
        "guidance": (
            "Use this to see why a belt breaks early. Each time the belt runs over a pulley its outer side is "
            "stretched, and after millions of bends it cracks. The smallest pulley does most of the harm, "
            "also an idler on the slack side. Larger pulleys, a thinner belt and a longer belt all help. The "
            "S-N line has to come from the maker."
        ),
        "formulas_latex": [
            r"\sigma_1 = \frac{F_1}{b t}, \quad \sigma_c = \rho v^2, \quad \sigma_{bj} = \frac{E_b t}{D_j + t}",
            r"\sigma_j = \frac{F_j}{b t} + \sigma_c + \sigma_{bj}, \quad \sigma_{max} = \max \sigma_j",
            r"f = \frac{v}{L}, \quad f_b = z f \text{ with } z \text{ pulleys}, \quad D_{min} = \frac{E_b t}{\sigma_{zul} - F_j / (b t) - \sigma_c} - t",
            r"N_u = \frac{N_0}{\sum (\sigma_j / \sigma_N)^m}, \quad L_h = \frac{N_u}{f}",
            r"S_L = \left( \frac{L_h}{L_w} \right)^{1/m}",
        ],
    },
    "mechanical/M-6011": {
        "group": "belt-drives",
        "slug": "m-6011-round-belt-drive",
        "featured_case": "M-6011-V1",
        "guidance": (
            "Use this for small drives and roller conveyors with a stretchy round belt welded to length. No "
            "tensioner is needed: the belt is cut a few percent too short and pulls itself tight. Shorter "
            "belts carry more but load the shafts more. Keep the pulleys large enough, since a thick belt on "
            "a small pulley is bent hard. A crossed belt turns the second pulley the other way."
        ),
        "formulas_latex": [
            r"\sin \gamma = \frac{|D_2 - D_1|}{2 C}, \quad \text{crossed: } \frac{D_1 + D_2}{2 C}",
            r"\text{open: } L = 2 C \cos \gamma + \frac{\pi}{2} (D_1 + D_2) + \gamma |D_2 - D_1|, \quad \beta = \pi - 2 \gamma",
            r"\text{crossed: } L = 2 C \cos \gamma + \frac{\pi + 2 \gamma}{2} (D_1 + D_2), \quad \beta = \pi + 2 \gamma",
            r"L_0 = \frac{L}{1 + \varepsilon}, \quad F_0 = E_{\varepsilon} \varepsilon \frac{\pi d^2}{4}, \quad F_s = 2 F_0 \sin \frac{\beta}{2}",
            r"v = \frac{\pi D_1 n_1}{60}, \quad \mu' = \frac{\mu}{\sin(\varphi / 2)}, \quad m = e^{\mu' \beta}",
            r"F_{max} = 2 (F_0 - q v^2) \frac{m - 1}{m + 1}, \quad T_{max} = \frac{F_{max} D_1}{2}, \quad P_{max} = F_{max} v",
            r"F_u = \frac{P}{v}, \quad S = \frac{F_{max}}{F_u}, \quad F_1 = F_0 + \frac{F_u}{2}",
            r"\varepsilon_b = \frac{d}{\min(D_1, D_2)}, \quad \varepsilon_t = \varepsilon + \varepsilon_b",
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
    "mechanical/M-6104": {
        "group": "belt-drives",
        "slug": "m-6104-v-belt-tensioning",
        "featured_case": "M-6104-V1",
        "guidance": (
            "Use this to set the tension of V-belts in the workshop. Press on the middle of the free span "
            "with a spring scale and read how far it gives way. If the force is too small, the belt slips and "
            "gets hot; if it is too large, the bearings suffer. Set new belts tighter, because they stretch a "
            "little in the first hours. You can also pluck the belt and measure its tone."
        ),
        "formulas_latex": [
            r"a = \sqrt{\left( \frac{l}{2} \right)^2 + f^2}, \quad f = 0.016 l \text{ if not given}",
            r"\Delta F = \frac{EA (2 a - l)}{L}",
            r"F_p = \frac{2 (F_0 + \Delta F) f}{a}, \quad F_0 = \frac{F_p a}{2 f} - \Delta F",
            r"F_{pw} = \frac{2 (F_w + \Delta F) f}{a}, \quad F_{pn} = \frac{2 (k_n F_0 + \Delta F) f}{a}",
            r"F_s = 2 z F_0 \sin \frac{\beta}{2}, \quad F_z = z F_0, \quad f_1 = \frac{1}{2 l} \sqrt{\frac{F_0}{q}}",
            r"p = \frac{F_0}{F_w}, \quad c = \frac{2 \Delta F f}{a F_p}",
        ],
    },
    "mechanical/M-6105": {
        "group": "belt-drives",
        "slug": "m-6105-centre-distance-adjustment",
        "featured_case": "M-6105-V1",
        "guidance": (
            "Use this to find out how long the slots of a motor slide must be. The motor has to move in far "
            "enough to lift the belt over the rims without a lever. It has to move out far enough to tighten "
            "the belt after it has stretched. Give the machine at least these values. A belt forced over the "
            "rim can break inside where you cannot see it."
        ),
        "formulas_latex": [
            r"\text{V-belt: } i = 2 w + 0.009 L; \quad \text{joined: } i = 5.1 w + 0.009 L; \quad s = 0.02 L",
            r"\text{V-ribbed: } i = 5.1 w + 0.009 L, \quad s = (0.009 + c) L",
            r"\text{synchronous: } i = f w, \quad s = 0.005 L",
            r"f = \begin{cases} 2.5, 1.8, 1.5, 2 & \text{flange large or both, } w < 4, < 7, < 17, \ge 17 \text{ mm} \\ 1.3 & \text{small only} \\ 0.9 & \text{none} \end{cases}",
            r"\text{flat: } i = 2 \delta + 0.01 L, \quad s = 1.5 \delta + (0.01 + c) L + 0.003 (d + D)",
            r"c = 0.016 \text{ low}, \; 0.011 \text{ middle}, \; 0.005 \text{ high modulus}",
            r"E_{min} = E - i_r, \quad E_{max} = E + s_r, \quad l = i_r + s_r",
        ],
    },
    "mechanical/M-6108": {
        "group": "belt-drives",
        "slug": "m-6108-variable-speed-belt",
        "featured_case": "M-6108-V1",
        "guidance": (
            "Use this for the pulleys of a variable-speed drill, a scooter or a fan. The belt keeps its "
            "length, so when one pulley closes the other one has to open, and not by quite the same way "
            "unless the range is the same to both sides. A spring on the driven pulley takes up the "
            "difference."
        ),
        "formulas_latex": [
            r"L_p = 2 C \cos \gamma + \frac{\pi (D_1 + D_2)}{2} + \gamma |D_2 - D_1|, \quad \sin \gamma = \frac{|D_2 - D_1|}{2 C}",
            r"i = \frac{D_2}{D_1} \text{ for } i_{max}, \; i_{min}, \; i",
            r"x_1 = (D_{1b} - D_{1a}) \tan \frac{\varphi}{2}, \quad x_2 = (D_{2a} - D_{2b}) \tan \frac{\varphi}{2}",
            r"\Delta x = x_1 - x_2, \quad R = \frac{i_{max}}{i_{min}}, \quad \beta = 180^\circ - 2 \gamma",
            r"n_a = \frac{n_1}{i_{max}}, \quad n_b = \frac{n_1}{i_{min}}, \quad v = \pi D_{1b} n_1, \quad b_r = b_u - \max(x_1, x_2)",
        ],
    },
    "mechanical/M-6109": {
        "group": "belt-drives",
        "slug": "m-6109-pulley-balancing",
        "featured_case": "M-6109-V1",
        "guidance": (
            "Use this to decide how to balance a belt pulley. A narrow or slow pulley only needs its heavy "
            "side corrected in one plane. A wide pulley at high speed must be balanced in two planes on a "
            "machine. The result also gives the mass that may stay out of balance at the outside diameter. If "
            "the shop measures more than that, take material off the heavy side."
        ),
        "formulas_latex": [
            r"n_1 = \sqrt{\frac{1.58 \cdot 10^{11}}{l d}}, \quad k = 1 \text{ if } n \le n_1, \text{ else } 2, \quad l, d \text{ in mm}, \; n \text{ in r/min}",
            r"m_{zul} = \max(5 \text{ g}, 0.002 M), \quad U_s = \frac{m_{zul} d}{2}, \quad \eta = \frac{m_r}{m_{zul}}",
            r"v = \frac{\pi d n}{60000}, \quad G_2 = \frac{5 v}{M}, \quad G = \max(6.3, G_2)",
            r"U_{per} = \frac{1000 G M}{\Omega}, \quad \Omega = \frac{\pi n}{30}",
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
    "mechanical/M-6203": {
        "group": "belt-drives",
        "slug": "m-6203-synchronous-belt-width",
        "featured_case": "M-6203-V1",
        "guidance": (
            "Use this to find how wide a timing belt must be. Take the allowable tension and the mass of the "
            "belt from the standard or the maker, for the base width of that pitch. A wide belt carries a "
            "little more per millimetre than a narrow one. With fewer than six teeth in mesh the belt carries "
            "clearly less, so use a larger small pulley or a longer centre distance."
        ),
        "formulas_latex": [
            r"v = \frac{p z_1 n_1}{60}, \quad P_0 = (T_a - m v^2) v, \quad F_c = m v^2",
            r"k_z = 1 \; (z_m \ge 6), \quad k_z = 1 - 0.2 (6 - z_m) \; (z_m < 6), \quad z_m \text{ rounded down}",
            r"k_w = \left( \frac{b_s}{b_{so}} \right)^{1.14}",
            r"P = \left( k_z k_w T_a - \frac{b_s}{b_{so}} m v^2 \right) v",
            r"P_d = K P_n, \quad F_u = \frac{P_d}{v}, \quad u = \frac{P_d}{P}",
            r"b_{min}: \; P(b_{min}) = P_d",
        ],
    },
    "mechanical/M-6206": {
        "group": "belt-drives",
        "slug": "m-6206-belt-axis-stiffness",
        "featured_case": "M-6206-V1",
        "guidance": (
            "Use this for gantries, pick-and-place axes and 3D printers. The belt is softest when the "
            "carriage is in the middle of the loop, which is often one end of the stroke. A wider belt or a "
            "shorter loop helps; more pretension does not make it stiffer, it only keeps the slack side from "
            "going loose."
        ),
        "formulas_latex": [
            r"k_s = \frac{C}{L_1} + \frac{C}{L - L_1}, \quad k_{min} = \frac{4 C}{L}",
            r"\frac{1}{k} = \frac{1}{k_s} + \frac{1}{c_z z_e}",
            r"f_0 = \frac{1}{2 \pi} \sqrt{\frac{k}{m}}, \quad r = \frac{f_0}{f_R}",
            r"F = F_x + m a, \quad \Delta x = \frac{F}{k}, \quad T = \frac{F d}{2}, \quad s_u = \pi d",
            r"\Delta F = F \frac{L - L_1}{L}, \quad F_{req} = F \frac{L_1}{L} + F_{min}",
            r"F_1 = \max(F_V, F_{req}) + \Delta F, \quad F_W = 2 F_V + F \frac{L - 2 L_1}{L}",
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
    "mechanical/M-6304": {
        "group": "chain-drives",
        "slug": "m-6304-roller-chain-selection",
        "featured_case": "M-6304-H1",
        "guidance": (
            "Use this as the first step when you choose a roller chain. It turns the power of your drive into "
            "the power that you look up in the chart of a chain maker. Then give the pitch of the chain you "
            "picked to get its speed, pull and number of links. Take at least 17 teeth on the small wheel, "
            "and 25 if the drive is fast or takes blows."
        ),
        "formulas_latex": [
            r"P_0 = \frac{M n_1}{9550}, \quad i = \frac{n_1}{n_2} = \frac{z_2}{z_1}",
            r"P_c = P_0 f_1 f_2, \quad P_1 = \frac{P_c}{m}, \quad m = 1, \; 1.7, \; 2.5",
            r"f_2 = \left(\frac{z_c}{z_s}\right)^{1.08}, \quad z_s = \min(z_1, z_2)",
            r"u = \frac{P_1}{P_R}",
            r"v = \frac{n_1 z_1 p}{60000}, \quad F = \frac{P_0}{v}",
            r"X_0 = \frac{2 a_0}{p} + \frac{z_1 + z_2}{2} + \left(\frac{z_2 - z_1}{2 \pi}\right)^2 \frac{p}{a_0}, \quad X = 2 \left\lceil \frac{X_0}{2} \right\rceil",
            r"a: \; X p = \text{length around circles with the circumference } z p",
        ],
    },
    "mechanical/M-6305": {
        "group": "chain-drives",
        "slug": "m-6305-roller-chain-power-rating",
        "featured_case": "M-6305-H1",
        "guidance": (
            "Use this to see how much power a roller chain can carry at your speed. At low speed the link "
            "plates tire; at high speed the rollers break when they hit the teeth, and the rating falls "
            "again. If you are past the peak, do not take a larger chain. A smaller pitch with two or three "
            "strands runs better. Compare the result with the table of the chain maker before you order."
        ),
        "formulas_latex": [
            r"p' = \frac{p}{25.4}, \quad 1 \, \text{hp} = 0.7457 \, \text{kW}",
            r"P_{R1} = 0.0044 \, z_s n_s^{0.96} p'^{\,3 - 0.07 p'} \, \text{hp}",
            r"P_{R2} = \frac{K_r z_s^{1.5} p'^{\,0.8}}{n_s^{1.5}} \, \text{hp}, \quad K_r = 29000 \; (p \le 9.525), \; 17000 \; (p \ge 12.7)",
            r"P_R = \min(P_{R1}, P_{R2}), \quad P_{all} = \frac{m P_R}{K_1}, \quad m = 1, \; 1.7, \; 2.5, \; 3.3",
            r"u = \frac{P}{P_{all}}",
            r"n_{opt}: \; P_{R1} = P_{R2}",
            r"v = \frac{n_s z_s p}{60000}",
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
    "mechanical/M-6309": {
        "group": "chain-drives",
        "slug": "m-6309-chain-lubrication-method",
        "featured_case": "M-6309-H1",
        "guidance": (
            "Use this to choose how a roller chain gets its oil. The faster the chain and the larger its "
            "pitch, the more oil it needs. A brush or an oil can is enough for a slow chain; a fast one needs "
            "an oil bath or a pump. Bring the oil to the inside of the loop, on the slack side, so that it "
            "gets between the plates. A better supply than the least one makes the chain last longer."
        ),
        "formulas_latex": [
            r"v_0 = \frac{n z p}{60000}",
            r"v_1 = 2.8 \, p^{-0.56}, \quad v_2 = 7 \, p^{-0.56}, \quad v_3 = 35 \, p^{-0.56}",
            r"R = 1 \; (v_0 \le v_1), \quad 2 \; (v_0 \le v_2), \quad 3 \; (v_0 \le v_3), \quad 4 \; (v_0 > v_3)",
            r"\text{VG } 68 \; (t \le 5\,^\circ\text{C}), \; 100 \; (t \le 25\,^\circ\text{C}), \; 150 \; (t \le 45\,^\circ\text{C}), \; 220 \; (t \le 70\,^\circ\text{C})",
        ],
    },
    "mechanical/M-6310": {
        "group": "chain-drives",
        "slug": "m-6310-chain-wear",
        "featured_case": "M-6310-V1",
        "guidance": (
            "Use this to plan when to change a chain. Pins and bushes wear, every link gets longer and the "
            "chain climbs on the teeth until it jumps. A large chain wheel stands less wear than a small one. "
            "The best forecast comes from your own measurement: note the length and the hours. A wear "
            "coefficient from a book can be wrong by ten times."
        ),
        "formulas_latex": [
            r"\varepsilon_h = \frac{2 h_{zul} \sin(\pi / z)}{p}, \quad z = \max(z_1, z_2), \quad \varepsilon_g = \min(\varepsilon_h, \varepsilon_{zul})",
            r"h = \frac{\varepsilon p}{2 \sin(\pi / z)}, \quad \Delta L = \varepsilon_g p X",
            r"\text{measured: } q = \frac{\varepsilon_m}{t_m}, \quad t_L = \frac{\varepsilon_g}{q}, \quad t_r = \frac{\varepsilon_g - \varepsilon_m}{q}",
            r"s = \frac{d_p}{2} \left( \frac{2 \pi}{z_1} + \frac{2 \pi}{z_2} \right), \quad p_r = \frac{F_1}{d_p b}",
            r"w = \frac{k (F_1 + F_2) s}{d_p b}, \quad q = \frac{w v}{X p^2}, \quad t_L = \frac{\varepsilon_g}{q}",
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
    "mechanical/M-6312": {
        "group": "chain-drives",
        "slug": "m-6312-silent-chain-drive",
        "featured_case": "M-6312-P1",
        "guidance": (
            "Use this when a chain drive must run quietly at high speed or carry much power in a small space. "
            "Take the smallest pitch that gives a sensible width, and at least 21 teeth on the small "
            "sprocket. Move the shafts to the corrected centre distance."
        ),
        "formulas_latex": [
            r"P_d = f_s P, \quad v = p z_1 n_1, \quad F = \frac{P}{v}",
            r"b_{min} = \frac{22.3 P_d}{p v R \left( 1 - 1.34 \cdot 10^{-8} v^2 \right)} \quad \text{(RP, RPV; hp, in, ft/min)}",
            r"b_{min} = \frac{18000 P_d}{p v \left( 425 - \frac{v}{z_1 - 8} \right)} \quad \text{(SC)}",
            r"z_2 = \frac{z_1 n_1}{n_2}, \quad d = \frac{p}{\sin(180^\circ / z)}",
            r"L_0 = \frac{2 a_0}{p} + \frac{z_1 + z_2}{2} + \left( \frac{z_2 - z_1}{2 \pi} \right)^2 \frac{p}{a_0}",
            r"a = \frac{p}{4} \left( m + \sqrt{m^2 - 8 \left( \frac{z_2 - z_1}{2 \pi} \right)^2} \right), \quad m = L - \frac{z_1 + z_2}{2}",
            r"\beta_1 = 180^\circ - 2 \arcsin \frac{d_2 - d_1}{2 a}",
        ],
    },
    "mechanical/M-6313": {
        "group": "chain-drives",
        "slug": "m-6313-conveyor-chain-pull",
        "featured_case": "M-6313-V1",
        "guidance": (
            "Use this for slat, scraper and roller chain conveyors. Friction on the track and the climb set "
            "the pull; the returning chain adds its own friction. Rollers cut the friction to a fraction of "
            "that of a sliding chain. Goods that pile up while the chain runs on under them can double the "
            "pull. Few teeth on the driving wheel make the chain jerk."
        ),
        "formulas_latex": [
            r"\mu_e = \mu, \text{ or for rollers } \frac{\mu_p d_p + 2 e_r}{D_r}",
            r"F_c = g [(q_c + q_m) L (\mu_e \cos \beta + \sin \beta) + \mu_m q_m L_a \cos \beta] + F_x",
            r"F_r = g q_c L (\mu_e \cos \beta - \sin \beta), \quad F_u = F_c + F_r, \quad P = \frac{F_u v}{\eta} \text{ or } F_u v \eta \text{ if } F_u < 0",
            r"F_0 = F_v - \min(0, F_r, F_r + F_c), \quad F_1 = \max(F_0, F_0 + F_r, F_0 + F_r + F_c)",
            r"F_s = 2 F_0 + F_r + F_c, \quad F_{max} = F_1 + F_p, \quad S = \frac{n F_B}{F_{max}}",
            r"R_w = \frac{p}{2 \sin(\pi / z)}, \quad \omega = \frac{2 \pi v}{z p}, \quad F_p = (2 q_c + q_m) L \omega^2 R_w \sin \frac{\pi}{z}",
            r"T = \frac{P}{\omega}, \quad Q_m = q_m v, \quad P_h = g q_m L v \sin \beta",
        ],
    },
    "mechanical/M-6314": {
        "group": "ropes-hoists",
        "slug": "m-6314-chain-sling",
        "featured_case": "M-6314-V1",
        "guidance": (
            "Use this to check what a chain or a chain sling may lift. The flatter the legs hang, the more "
            "each one pulls, so a wide sling lifts less than a steep one. Legs that lean more than 60° are "
            "not allowed. Heat weakens the chain, and acid can crack hard chain without warning. Look at the "
            "links before each use and scrap a chain that is worn or stretched."
        ),
        "formulas_latex": [
            r"m_1 = \frac{\sigma_w}{g} \frac{\pi d^2}{2}, \quad \sigma_w = 100 \text{ (M4)}, 157.5 \text{ (S6)}, 200 \text{ (T8) MPa}",
            r"F_e = 2 \sigma_w \frac{\pi d^2}{2}, \quad F_m = 4 \sigma_w \frac{\pi d^2}{2}",
            r"m_n = k_n m_1, \quad m_{zul} = k_T m_n, \quad d_{req} = d \sqrt{\frac{m}{m_{zul}}}",
            r"\text{uniform load: } k_n = \begin{cases} 1.4 \; (\beta \le 45^{\circ}), \; 1 \; (\beta \le 60^{\circ}) & \text{2 legs} \\ 2.1 \; (\beta \le 45^{\circ}), \; 1.5 \; (\beta \le 60^{\circ}) & \text{3, 4 legs} \end{cases}",
            r"\text{trigonometric: } k_n = 2 \cos \beta \text{ (2 legs)}, \; 3 \cos \beta \text{ (3, 4 legs)}",
            r"\text{M4: } k_T = 1, 1, 0.85, 0.75, 0.5 \text{ up to } 200, 300, 350, 400, 475 \text{ °C}",
            r"\text{S6, T8: } k_T = 1, 0.9, 0.75, 0.75 \text{ up to } 200, 300, 350, 400 \text{ °C}",
            r"\text{acid: M4 only, } k_T \le 0.5; \quad s_{min} = 0.8 d, \quad d_{min} = 0.9 d",
        ],
    },
    "mechanical/M-6401": {
        "group": "ropes-hoists",
        "slug": "m-6401-crane-rope-selection",
        "featured_case": "M-6401-V1",
        "guidance": (
            "Use this to choose the rope of a crane or hoist. Start with the largest pull in one rope and the "
            "class of the drive, which says how often and how hard it works. The rope must be thick enough "
            "and strong enough. A rope that is far too thick is no gain, because it wears faster on the same "
            "drum. Then size the drum and the sheaves."
        ),
        "formulas_latex": [
            r"C = \sqrt{\frac{Z_p}{K' R_0}}, \quad d_{min} = C \sqrt{S}, \; S \text{ in N}",
            r"d_{min} \le d \le 1.25 d_{min}",
            r"F_{min} = Z_p S, \quad F_c = K' d^2 R_0",
            r"\text{running, M1 to M8: } Z_p = 3.15, 3.35, 3.55, 4.0, 4.5, 5.6, 7.1, 9.0",
            r"\text{stationary, M1 to M8: } Z_p = 2.5, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.0",
            r"\text{dangerous loads: at least M5 and } 1.25 Z_p \le 9.0",
        ],
    },
    "mechanical/M-6402": {
        "group": "ropes-hoists",
        "slug": "m-6402-drum-sheave-diameter",
        "featured_case": "M-6402-V1",
        "guidance": (
            "Use this after the rope is chosen. A rope that is bent over a small wheel breaks wire by wire. "
            "That is why the standard asks for larger wheels the harder the drive works. Sheaves need more "
            "than drums, because the rope bends twice as it runs over them. Diameters are measured to the "
            "middle of the rope; take off one rope diameter to get the bottom of the groove."
        ),
        "formulas_latex": [
            r"D_1 = h_1 t d_{min}, \quad D_2 = h_2 t d_{min}, \quad D_3 = h_3 t d_{min}",
            r"\text{M1 to M8: } h_1 = 11.2, 12.5, 14, 16, 18, 20, 22.4, 25",
            r"\text{M1 to M8: } h_2 = 12.5, 14, 16, 18, 20, 22.4, 25, 28",
            r"\text{M1 to M8: } h_3 = 11.2, 12.5, 12.5, 14, 14, 16, 16, 18",
            r"t = 1.25 \text{ (3 to 5 strands)}, \; 0.95 \text{ (8 to 10 with plastic)}, \text{ else } 1",
            r"D_{1g} = D_1 - d, \quad D_{2g} = D_2 - d",
        ],
    },
    "mechanical/M-6403": {
        "group": "ropes-hoists",
        "slug": "m-6403-rope-reeving",
        "featured_case": "M-6403-V1",
        "guidance": (
            "Use this to choose rope, drum and motor of a hoist or a winch with a tackle. More falls lower "
            "the rope pull but make the rope longer and faster, and every sheave costs a few percent. When "
            "the load goes down the rope pull at the drum is lower than when it goes up."
        ),
        "formulas_latex": [
            r"G = (m + m_0) g, \quad g = 9.80665 \text{ m/s}^2",
            r"F_1 = \frac{G}{z \, \eta^j (1 + \eta + \dots + \eta^{i-1})}",
            r"F_2 = \frac{G \eta^j}{z (1 + \eta^{-1} + \dots + \eta^{1-i})}",
            r"F_0 = \frac{G}{z i}, \quad \eta_r = \frac{F_0}{F_1}, \quad F_e = F_1 \eta^{j+i-1}",
            r"v_r = i v, \quad P = z F_1 v_r",
            r"S_1 = \frac{F_B}{F_1}, \quad F_{Breq} = S F_1",
        ],
    },
    "mechanical/M-6404": {
        "group": "ropes-hoists",
        "slug": "m-6404-capstan-rope",
        "featured_case": "M-6404-V1",
        "guidance": (
            "Use this for capstans, bollards, belt winches and friction sheaves, and to see how many dead "
            "turns take the load off a rope clamp. Each extra turn multiplies the holding power, so three "
            "turns are often enough to hold tonnes by hand. Because friction sits in the exponent, a small "
            "error in it changes the result a lot."
        ),
        "formulas_latex": [
            r"\mu_e = \frac{\mu}{\sin(\varphi / 2)}, \quad \text{no groove: } \mu_e = \mu",
            r"m = e^{2 \pi n \mu_e}, \quad S_{min} = \frac{S_1}{m}, \quad S_h = m S_1",
            r"n_{req} = \frac{\ln(S_1 / S_2)}{2 \pi \mu_e}",
            r"S_r = \frac{m S_2}{S_1}",
            r"T = \frac{(S_1 - S_2) D}{2}, \quad p = \frac{2 S_1}{D d}",
        ],
    },
    "mechanical/M-6405": {
        "group": "ropes-hoists",
        "slug": "m-6405-rope-sheave-stress",
        "featured_case": "M-6405-V1",
        "guidance": (
            "Use this to compare sheaves and rope constructions. In most hoists the bending stress is higher "
            "than the tension, which is why a rope on small sheaves breaks from fatigue long before it wears "
            "out. A larger sheave or thinner wires lower it. The groove pressure tells whether the sheave "
            "wears."
        ),
        "formulas_latex": [
            r"A = A_g \text{ or } \frac{f \pi d^2}{4}, \quad \sigma_t = \frac{F}{A}",
            r"\sigma_b = \frac{E \delta}{D}, \quad \sigma = \sigma_t + \sigma_b, \quad F_b = \sigma_b A",
            r"p_0 = \frac{2 F}{d D}, \quad p = \frac{8 F}{d D (\omega + \sin \omega)}",
            r"e = \frac{D}{d}, \quad F_S = 2 F \sin \frac{\alpha}{2}, \quad S = \frac{\sigma_u}{\sigma_t}",
        ],
    },
    "mechanical/M-6406": {
        "group": "ropes-hoists",
        "slug": "m-6406-rope-stretch",
        "featured_case": "M-6406-V1",
        "guidance": (
            "Use this to see how far a hook or a lift car sinks when it is loaded, or to get the stiffness of "
            "a rope for a vibration check. New ropes also settle by a few tenths of a percent and stay "
            "longer. Take modulus and metal area from the data sheet of the rope; both differ a lot between "
            "types."
        ),
        "formulas_latex": [
            r"A = f \frac{\pi d^2}{4}, \quad S = \frac{F}{i}",
            r"\Delta L_1 = \frac{S L}{E_r A}",
            r"\Delta L_2 = \frac{q g L^2}{2 E_r A}, \quad g = 9.80665 \text{ m/s}^2",
            r"\Delta L_3 = e_s L, \quad \Delta L_4 = \alpha \, \Delta t \, L",
            r"\Delta L = \Delta L_1 + \Delta L_2 + \Delta L_3 + \Delta L_4",
            r"c = \frac{i E_r A}{L}, \quad S_{max} = S + q g L, \quad \sigma = \frac{S_{max}}{A}",
        ],
    },
    "mechanical/M-6407": {
        "group": "ropes-hoists",
        "slug": "m-6407-rope-drum",
        "featured_case": "M-6407-V1",
        "guidance": (
            "Use this to size the drum of a winch or a hoist. In the last layer the torque is highest and the "
            "rope runs fastest, so check the motor there. The wall is squeezed by the rope like a pipe under "
            "outside pressure; for more than one layer the real stress is higher than shown."
        ),
        "formulas_latex": [
            r"z = \left\lfloor \frac{l}{p} \right\rfloor",
            r"D_k = D + d + 2 (k - 1) e, \quad e = d \text{ (stacked)}, \; \frac{\sqrt{3}}{2} d \text{ (nested)}",
            r"L_{max} = \pi z \sum_{k=1}^{m} D_k - \pi z_0 D_1",
            r"T_1 = \frac{S D_1}{2}, \quad T_m = \frac{S D_m}{2}, \quad D_a = D_m + d, \quad h = \frac{D_1}{d}",
            r"n_1 = \frac{v}{\pi D_1}, \quad n_m = \frac{v}{\pi D_m}",
            r"\sigma_t = \frac{S}{t p}, \quad t_{req} = \frac{S}{\sigma_{zul} p}",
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
    "mechanical/M-7106": {
        "group": "clutches-brakes",
        "slug": "m-7106-friction-lining-data",
        "featured_case": "M-7106-H1",
        "guidance": (
            "Use this at the start of a brake or clutch design, before you have the data sheet of a lining. "
            "Take the low friction value for the torque and the high value for shocks and heat. If your "
            "pressure is above the first limit, ask the maker for a stronger grade."
        ),
        "formulas_latex": [
            r"\mu_{min},\ \mu_{max},\ p_1,\ p_2,\ T_1,\ T_2 \text{ from the tables}",
            r"u_p = \frac{p}{p_1}, \quad \tau_f = \mu_{min} \, p",
            r"q = \mu_{max} \, p \, v",
        ],
    },
    "mechanical/M-7107": {
        "group": "clutches-brakes",
        "slug": "m-7107-lining-wear-life",
        "featured_case": "M-7107-V1",
        "guidance": (
            "Use this to plan when the linings of a brake or a clutch have to be changed. The life depends on "
            "the energy that goes through the lining, not on the time that the brake is closed. Take the wear "
            "rate from the maker and for the right temperature: a hot lining wears much faster than a cool "
            "one. Measure after the first weeks and correct it."
        ),
        "formulas_latex": [
            r"W = W_1 \text{ or } \frac{f J (2 \pi \Delta n)^2}{2}",
            r"V = A h, \quad W_V = \frac{V}{k}, \quad N = \frac{W_V}{W}, \quad L = \frac{N}{z}",
            r"h_{1000} = \frac{1000 k W}{A}, \quad q = \frac{W}{A}, \quad q_m = q z, \quad h_{req} = \frac{h L_w}{L}",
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
    "mechanical/M-7111": {
        "group": "clutches-brakes",
        "slug": "m-7111-electromagnetic-clutch",
        "featured_case": "M-7111-V1",
        "guidance": (
            "Use this for clutches and brakes that a coil pulls shut. The pull falls steeply with the gap: a "
            "worn clutch may hold well once it is closed, but no longer closes by itself. So check the pull "
            "at the open gap against the return spring. If the iron is saturated, more current only heats the "
            "coil. A higher voltage with a resistor makes the clutch faster."
        ),
        "formulas_latex": [
            r"A_i = \frac{\pi}{4} (d_2^2 - d_1^2), \quad A_a = \frac{\pi}{4} (d_4^2 - d_3^2), \quad \Theta = N I",
            r"\Phi(g) = \min \left\{ \frac{\mu_0 \Theta}{(g + g_i) (1 / A_i + 1 / A_a)}, B_s \min(A_i, A_a) \right\}",
            r"F(g) = \frac{\Phi^2}{2 \mu_0} \left( \frac{1}{A_i} + \frac{1}{A_a} \right), \quad F_c = F(g_c), \quad F_o = F(g_0)",
            r"T = \mu z (F_c - F_{sc}) r_m, \quad r_m = \frac{d_a^3 - d_i^3}{3 (d_a^2 - d_i^2)} \text{ for each ring}",
            r"R = \frac{U}{I}, \quad L = \frac{N \Phi_0}{I}, \quad \tau = \frac{L}{R}, \quad P = U I",
            r"t_1 = -\tau \ln \left[ 1 - \sqrt{F_s / F_o'} \right], \quad F_o' = F(g_0) \text{ without saturation}",
        ],
    },
    "mechanical/M-7112": {
        "group": "clutches-brakes",
        "slug": "m-7112-clutch-release",
        "featured_case": "M-7112-V1",
        "guidance": (
            "Use this for the pedal, lever or cylinder that opens a clutch. Ratio trades force for travel: a "
            "long pedal way gives a light pedal, and a stiff linkage saves way. Look also at the worn clutch. "
            "As the linings get thin the springs relax and press less, so there must be enough force left at "
            "the end of their life."
        ),
        "formulas_latex": [
            r"c = z_s c_s, \quad s = z j, \quad i = i_1 i_2 \left( \frac{d_2}{d_1} \right)^2",
            r"F_o = F_c + c s, \quad F_p = \frac{F_o}{i \eta}, \quad s_p = i s + s_0",
            r"F_b = \frac{F_o}{i_1}, \quad s_b = i_1 s, \quad p = \frac{4 F_b}{i_s \pi d_2^2}",
            r"F_w = F_c - c w, \quad S = \frac{F_w}{F_n}, \quad w_{max} = \frac{F_c - F_n}{c}",
            r"W = \frac{(F_c + F_o) s}{2 \eta}, \quad F_m = \frac{F_o s}{(s_{zul} - s_0) \eta}",
        ],
    },
    "mechanical/M-7113": {
        "group": "clutches-brakes",
        "slug": "m-7113-gearbox-synchroniser",
        "featured_case": "M-7113-V1",
        "guidance": (
            "Use this for manual gearboxes and tractor gearboxes. The cone brings the gear to the speed of "
            "the shaft, and the pointed teeth must not let the sleeve pass before that is done. If the teeth "
            "are too sharp the gears crash, if they are too blunt the shift feels stiff. Cold thick oil adds "
            "drag, which helps in one direction and hinders in the other."
        ),
        "formulas_latex": [
            r"T_c = \frac{2 \pi J \Delta n}{t_s} - T_d, \quad T_c = \frac{n_c \mu F_s d_m}{2 \sin \alpha}",
            r"T_z = \frac{F_s d_s}{2 \tan(\theta + \arctan \mu_s)}, \quad S = \frac{T_c}{T_z}",
            r"\theta_{min} = \arctan \frac{d_s \sin \alpha}{n_c \mu d_m} - \arctan \mu_s",
            r"W = \pi T_c \Delta n \, t_s, \quad A = n_c \pi d_m b, \quad q = \frac{W}{A}, \quad q_m = \frac{q}{t_s}",
            r"p = \frac{F_s}{\pi d_m b \sin \alpha}, \quad v = \pi d_m \Delta n, \quad \rho = \arctan \mu",
        ],
    },
    "mechanical/M-7114": {
        "group": "clutches-brakes",
        "slug": "m-7114-wet-clutch-drag",
        "featured_case": "M-7114-V1",
        "guidance": (
            "Use this for automatic gearboxes and machine tools, where an open clutch still wastes power. At "
            "low speed the oil fills the gaps and the drag grows with the speed. Above a certain speed the "
            "disc throws out more oil than flows in, air gets in and the drag falls again. Wider gaps and "
            "less oil help, but the oil must still cool the discs."
        ),
        "formulas_latex": [
            r"\omega_1 = 2 \pi n_1, \quad \Delta \omega = 2 \pi (n_2 - n_1), \quad r = \frac{d}{2}",
            r"T_f = \frac{z \pi \eta |\Delta \omega| (r_o^4 - r_i^4)}{2 h}",
            r"Q_f = \frac{z \pi h^3 \rho (\omega_1^2 + \omega_1 \Delta \omega + 0.3 \Delta \omega^2)(r_o^2 - r_i^2)}{12 \eta \ln(r_o / r_i)}",
            r"\varphi = \min \left( 1, \frac{Q}{Q_f} \right), \quad T = \varphi T_f, \quad P = T |\Delta \omega|, \quad P_f = T_f |\Delta \omega|",
            r"\Delta n = |n_2 - n_1| \sqrt{\frac{Q}{Q_f}}, \quad T_p = T_f \sqrt{\frac{Q}{Q_f}}, \quad \Delta t = \frac{P}{\rho c Q}",
            r"v = |\Delta \omega| r_o, \quad \gamma = \frac{v}{h}, \quad Re = \frac{\rho v h}{\eta}",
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
    "mechanical/M-7209": {
        "group": "clutches-brakes",
        "slug": "m-7209-hoist-brake",
        "featured_case": "M-7209-V1",
        "guidance": (
            "Use this for hoists, winches and lifting axes. Friction in the gears helps the brake to hold the "
            "load, but do not count on it for a new, well-run gearbox. While the brake is still closing, the "
            "load speeds up, so a slow brake costs more distance than a weak one. Check that the stop does "
            "not jerk the rope too hard."
        ),
        "formulas_latex": [
            r"r = \frac{D}{2 a i}, \quad T_L = m g r \eta, \quad S = \frac{n_B T_B}{T_L}, \quad S_1 = \frac{T_B}{T_L}, \quad S_0 = S \eta",
            r"\omega_0 = \frac{v}{r}, \quad J_t = J + m r^2 \eta, \quad \omega_{max} = \omega_0 + \frac{T_L t_d}{J_t}",
            r"t_B = \frac{J_t \omega_{max}}{n_B T_B - T_L}, \quad t = t_d + t_B",
            r"s = r \left( \omega_0 t_d + \frac{T_L t_d^2}{2 J_t} + \frac{\omega_{max} t_B}{2} \right)",
            r"b = \frac{r (n_B T_B - T_L)}{J_t}, \quad \varphi = 1 + \frac{b}{g}, \quad W = \frac{n_B T_B \omega_{max} t_B}{2}, \quad P = z W",
            r"T_D = \frac{m g D}{2 a}, \quad F = \frac{m g}{a}, \quad T_{req} = \frac{S_{req} T_L}{n_B}",
        ],
    },
    "mechanical/M-7211": {
        "group": "clutches-brakes",
        "slug": "m-7211-vehicle-braking",
        "featured_case": "M-7211-V1",
        "guidance": (
            "Use this for cars, trailers with their own frame, carts and test rigs with two axles. Braking "
            "presses the front axle down and lifts the rear one, so the front brakes have to do most of the "
            "work. If the rear wheels lock first the vehicle can turn round; then raise the front share."
        ),
        "formulas_latex": [
            r"G_V = m g \frac{L - a_v}{L}, \quad G_H = m g \frac{a_v}{L}, \quad g = 9.80665 \text{ m/s}^2",
            r"\Delta N = \frac{m a h}{L}, \quad N_V = G_V + \Delta N, \quad N_H = G_H - \Delta N",
            r"a_V = \frac{\mu g (L - a_v)}{\varphi L - \mu h}",
            r"a_H = \frac{\mu g a_v}{(1 - \varphi) L + \mu h}",
            r"a_{max} = \min(a_V, a_H), \quad \varepsilon = \frac{a_{max}}{\mu g}, \quad \varphi_0 = \frac{L - a_v + \mu h}{L}",
            r"B_V = \varphi m a, \quad B_H = (1 - \varphi) m a, \quad f_V = \frac{B_V}{N_V}, \quad f_H = \frac{B_H}{N_H}",
            r"T_V = B_V r, \quad T_H = B_H r",
            r"s_B = \frac{v^2}{2 a}, \quad s = s_B + v t_r, \quad W = \frac{m v^2}{2}",
        ],
    },
    "mechanical/M-7301": {
        "group": "drive-selection",
        "slug": "m-7301-mass-moment-inertia",
        "featured_case": "M-7301-X1",
        "guidance": (
            "Use this for the parts that a motor or brake has to speed up. Pick the shape, give the sizes and "
            "the density or the mass. For a part that turns beside its own axis add the distance. Add up the "
            "results of several parts, then refer them to the motor with mechanical/M-7302."
        ),
        "formulas_latex": [
            r"\text{cylinder: } J_x = \frac{m (D^2 + d^2)}{8}, \quad J_y = \frac{m (D^2 + d^2)}{16} + \frac{m L^2}{12}",
            r"\text{box: } J_x = \frac{m (B^2 + H^2)}{12}, \quad J_y = \frac{m (B^2 + L^2)}{12}",
            r"\text{sphere: } J_x = J_y = \frac{m (D^5 - d^5)}{10 (D^3 - d^3)}",
            r"\text{cone: } J_x = \frac{3 m D^2}{40}, \quad J_y = \frac{3 m (D^2 + L^2)}{80}",
            r"\text{torus: } J_x = m \left( \frac{D^2}{4} + \frac{3 t^2}{16} \right), \quad J_y = m \left( \frac{D^2}{8} + \frac{5 t^2}{32} \right)",
            r"J = N (J_x + m e^2) \text{ or } N (J_y + m e^2), \quad i = \sqrt{\frac{J}{N m}}",
            r"E_k = \frac{J \omega^2}{2}, \quad \omega = \frac{\pi n}{30}",
        ],
    },
    "mechanical/M-7302": {
        "group": "drive-selection",
        "slug": "m-7302-reflected-load-inertia",
        "featured_case": "M-7302-X1",
        "guidance": (
            "Use this to see a machine the way its motor sees it. A gearbox divides the inertia of the load "
            "by the square of its ratio. For a servo drive keep the ratio of load to motor inertia moderate, "
            "often below 10. The best gear ratio shown gives the highest acceleration of the load, when only "
            "inertia counts."
        ),
        "formulas_latex": [
            r"J_m = m \left( \frac{u}{2 \pi} \right)^2, \quad J_L = \frac{J_2 + J_m}{i^2}",
            r"J = J_L + J_1 + J_M, \quad k_J = \frac{J_L + J_1}{J_M}",
            r"i_{opt} = \sqrt{\frac{J_2 + J_m}{J_1 + J_M}}",
            r"T_L = \frac{1}{i \eta} \left( \frac{F u}{2 \pi} + T_2 \right)",
            r"\alpha_2 = \frac{2 \pi a}{u}, \quad T_a = \left( \frac{J_L}{\eta} + J_1 + J_M \right) i \alpha_2, \quad T = T_a + T_L",
            r"n = \frac{60 i v}{u}",
        ],
    },
    "mechanical/M-7303": {
        "group": "drive-selection",
        "slug": "m-7303-motor-starting-time",
        "featured_case": "M-7303-X1",
        "guidance": (
            "Use this for fans, pumps, mills and centrifuges that start on a motor without a drive. Read some "
            "points of the motor curve and of the load curve at the same speeds. Compare the time with the "
            "longest start the motor allows. Look at the point with the least torque left, since the start "
            "hangs there at low voltage."
        ),
        "formulas_latex": [
            r"T_B = T_M - T_L, \quad J \frac{d\omega}{dt} = T_B, \quad \omega = \frac{\pi n}{30}",
            r"\Delta t = \frac{J (\omega_2 - \omega_1)}{T_{B2} - T_{B1}} \ln \frac{T_{B2}}{T_{B1}} \text{, or } \frac{J (\omega_2 - \omega_1)}{T_B} \text{ if both are equal}",
            r"t = \sum \Delta t, \quad 2 \pi N = \int \omega \, dt",
            r"T_m = \frac{J \Delta \omega}{t}, \quad \alpha_{max} = \frac{T_{Bmax}}{J}, \quad \Delta E = \frac{J (\omega_e^2 - \omega_a^2)}{2}",
        ],
    },
    "mechanical/M-7304": {
        "group": "drive-selection",
        "slug": "m-7304-motion-profile",
        "featured_case": "M-7304-X1",
        "guidance": (
            "Use this to plan a move of an axis, a lift or a conveyor. Give the highest speed, or the time "
            "the move may take. On a short way the highest speed is not reached and the profile becomes a "
            "triangle. A jerk limit makes the move softer and somewhat longer. Take the effective "
            "acceleration to the choice of the motor."
        ),
        "formulas_latex": [
            r"\text{no jerk limit: } t_1 = \frac{v}{a}, \quad t_3 = \frac{v}{d}",
            r"\text{jerk limit: } t_1 = \frac{v}{a} + \frac{a}{j} \text{ if } v \ge \frac{a^2}{j}, \text{ else } t_1 = 2 \sqrt{\frac{v}{j}}; \text{ } t_3 \text{ likewise with } d",
            r"s_1 = \frac{v t_1}{2}, \quad s_3 = \frac{v t_3}{2}, \quad s_2 = s - s_1 - s_3 \ge 0, \quad t_2 = \frac{s_2}{v}",
            r"t = t_1 + t_2 + t_3, \quad v_m = \frac{s}{t}, \quad z_m = \frac{1}{t + t_p}",
            r"a_{rms} = \sqrt{\frac{1}{t + t_p} \int a^2 \, dt}",
        ],
    },
    "mechanical/M-7305": {
        "group": "drive-selection",
        "slug": "m-7305-motor-duty-cycle",
        "featured_case": "M-7305-X1",
        "guidance": (
            "Use this to choose a servo or geared motor for work that repeats. List the parts of one cycle "
            "with their duration, the speed at the end and the load torque at the motor shaft. The effective "
            "torque decides about heating, the peak torque about the current. If the inertia of the motor is "
            "large, choose it and run the check again."
        ),
        "formulas_latex": [
            r"T_j = T_{Lj} + J \frac{\omega_j - \omega_{j-1}}{t_j}, \quad J = J_L + J_M, \quad \omega = \frac{\pi n}{30}",
            r"T_{rms} = \sqrt{\frac{\sum T_j^2 t_j}{\sum t_j}}, \quad T_p = \max |T_j|",
            r"P_p = \max(T_j \omega), \quad k_J = \frac{J_L}{J_M}",
            r"W_M = \int T \omega \, dt \text{ where } T \omega > 0, \quad W_B = -\int T \omega \, dt \text{ where } T \omega < 0",
        ],
    },
    "mechanical/M-7306": {
        "group": "drive-selection",
        "slug": "m-7306-drive-train-power",
        "featured_case": "M-7306-V1",
        "guidance": (
            "Start here when you know what the driven machine needs. List every stage between motor and load: "
            "coupling, belt, each gear mesh, bearings. Use the count for equal stages. The result is the "
            "power, torque and speed at the motor shaft. Take the next larger standard motor."
        ),
        "formulas_latex": [
            r"\eta = \prod \eta_j^{N_j}, \quad i = \prod i_j^{N_j}",
            r"P_L = \frac{T_L \pi n_L}{30}, \quad P_M = \frac{P_L}{\eta}, \quad P_V = P_M - P_L",
            r"n_M = i n_L, \quad T_M = \frac{T_L}{i \eta}",
            r"P_d = K P_M, \quad P_e = \frac{P_M}{\eta_M}",
        ],
    },
    "mechanical/M-7307": {
        "group": "drive-selection",
        "slug": "m-7307-lifting-drive-load",
        "featured_case": "M-7307-X1",
        "guidance": (
            "Use this for hoists, lifts, inclined conveyors and winches. The angle is 90° for lifting. The "
            "result gives the force and power for steady travel and for starting, and the force that the load "
            "exerts on its way down. If that force pulls, the drive needs a brake. Size the brake with "
            "mechanical/M-7206."
        ),
        "formulas_latex": [
            r"F = (m \sin \alpha - m_G) g + \mu m g \cos \alpha + F_x, \quad F_a = F + (m + m_G) a",
            r"P = \frac{F v}{\eta}, \quad P_a = \frac{F_a v}{\eta}",
            r"F_d = (m \sin \alpha - m_G) g - \mu m g \cos \alpha - F_x",
            r"P_{down} = -F_d v \eta \text{ if } F_d > 0, \text{ else } -\frac{F_d v}{\eta}",
            r"F_s = \frac{F}{k}, \quad v_s = k v, \quad T = \frac{F_s D}{2}, \quad n = \frac{60 v_s}{\pi D}, \quad g = 9.80665 \, \mathrm{\frac{m}{s^2}}",
        ],
    },
    "mechanical/M-7308": {
        "group": "drive-selection",
        "slug": "m-7308-rolling-travel-resistance",
        "featured_case": "M-7308-V1",
        "guidance": (
            "Use this for crane trolleys, carriages, carts and vehicles. The rolling arm depends on wheel and "
            "track: hard steel on steel stays below a millimetre, rubber on a floor reaches many millimetres. "
            "Take it from the wheel maker. Add the grip between wheel and track to see whether the driven "
            "wheels spin when starting."
        ),
        "formulas_latex": [
            r"w = \frac{c (2 f + \mu_b d)}{D}, \quad \tan \varphi = p, \quad N = m g \cos \varphi",
            r"F_r = w N, \quad F_p = m g \sin \varphi, \quad F = F_r + F_p + F_w",
            r"F_a = F + k_m m a, \quad T = \frac{F D}{2}, \quad n = \frac{60 v}{\pi D}",
            r"P = \frac{F v}{\eta}, \quad P_a = \frac{F_a v}{\eta}, \quad g = 9.80665 \, \mathrm{\frac{m}{s^2}}",
            r"F_0 = \mu_0 x N, \quad U = \frac{F_a - x F_r}{F_0}",
            r"a_{max} = \frac{F_0 + x F_r - F}{k_m m}",
        ],
    },
    "mechanical/M-7309": {
        "group": "drive-selection",
        "slug": "m-7309-flywheel-inertia",
        "featured_case": "M-7309-X1",
        "guidance": (
            "Use this for engines, presses, shears and piston pumps, whose torque changes within a turn. Give "
            "the torque over one full cycle or the energy swing itself. The allowed fluctuation depends on "
            "the machine: a press takes much more than a generator. A flywheel on the faster shaft can be "
            "much smaller."
        ),
        "formulas_latex": [
            r"J = \frac{\Delta E}{\delta \omega_m^2}, \quad J_F = J - J_0, \quad \omega_m = \frac{\pi n_m}{30}",
            r"T_m = \frac{1}{\varphi_0} \int_0^{\varphi_0} T \, d\varphi, \quad k_E = \frac{\Delta E}{T_m \varphi_0}",
            r"\Delta E = \max - \min \text{ of } \int (T - T_m) \, d\varphi",
            r"n_{max} = n_m \left( 1 + \frac{\delta}{2} \right), \quad n_{min} = n_m \left( 1 - \frac{\delta}{2} \right)",
            r"m = \frac{4 J_F}{D^2}, \quad GD^2 = 4 J_F, \quad E = \frac{J \omega_m^2}{2}",
        ],
    },
    "mechanical/M-7310": {
        "group": "drive-selection",
        "slug": "m-7310-flywheel-rim-stress",
        "featured_case": "M-7310-X2",
        "guidance": (
            "Use this to check whether a flywheel with a rim is safe at its speed. The stress grows with the "
            "square of the speed and does not depend on the width. Arms hold the rim back and bend it between "
            "them; the bending value shown is an upper bound. For a plain disc use mechanical/M-7311."
        ),
        "formulas_latex": [
            r"\sigma_t = \frac{\rho \omega^2 (D_o^2 + D_o D_i + D_i^2)}{12}, \quad \omega = \frac{\pi n}{30}",
            r"\sigma_b = \frac{\rho \omega^2 r l^2}{2 h}, \quad r = \frac{D_o + D_i}{4}, \quad h = \frac{D_o - D_i}{2}, \quad l = \frac{2 \pi r}{N}",
            r"\sigma = \sigma_t + \sigma_b, \quad n_{zul} = n \sqrt{\frac{\sigma_{zul}}{\sigma}}",
            r"n_B = n \sqrt{\frac{\eta_j R_m}{\sigma_t}}, \quad S_B = \frac{n_B}{n}",
            r"m = \frac{\pi \rho b (D_o^2 - D_i^2)}{4}, \quad J_r = \frac{m (D_o^2 + D_i^2)}{8}",
            r"J = (1 + x) J_r, \quad E = \frac{J \omega^2}{2}, \quad v_o = \frac{\omega D_o}{2}",
        ],
    },
    "mechanical/M-7311": {
        "group": "drive-selection",
        "slug": "m-7311-rotating-disc-stress",
        "featured_case": "M-7311-X1",
        "guidance": (
            "Use this for discs of constant thickness, such as grinding wheel flanges, saw blades, rotors and "
            "disc flywheels. The highest stress sits at the bore. Even a tiny bore doubles the stress of the "
            "solid disc. The growth of the bore tells how much of an interference fit is lost at speed."
        ),
        "formulas_latex": [
            r"\sigma_r = \frac{3 + \nu}{32} \rho \omega^2 \left( D^2 + d^2 - \frac{D^2 d^2}{d_x^2} - d_x^2 \right)",
            r"\sigma_t = \frac{\rho \omega^2}{32} \left[ (3 + \nu) \left( D^2 + d^2 + \frac{D^2 d^2}{d_x^2} \right) - (1 + 3 \nu) d_x^2 \right]",
            r"\sigma_{tmax} = \frac{\rho \omega^2}{16} [(3 + \nu) D^2 + (1 - \nu) d^2] \text{ with a bore, half of it for a solid disc}",
            r"\sigma_{rmax} = \frac{3 + \nu}{32} \rho \omega^2 (D - d)^2 \text{ at } d_r = \sqrt{D d}",
            r"\sigma_m = \frac{\rho \omega^2 (D^2 + D d + d^2)}{12}, \quad n_B = n \sqrt{\frac{R_m}{\sigma_m}}, \quad n_{zul} = n \sqrt{\frac{\sigma_{zul}}{\sigma_{tmax}}}",
            r"\Delta_d = \frac{d \sigma_{tmax}}{E}, \quad \Delta_D = \frac{D \sigma_{ta}}{E}, \quad \omega = \frac{\pi n}{30}",
        ],
    },
    "mechanical/M-7312": {
        "group": "drive-selection",
        "slug": "m-7312-motor-duty",
        "featured_case": "M-7312-V1",
        "guidance": (
            "Use this when a motor does not run at the same load all day. A cold motor may give much more "
            "than its rated power for a short time, because it needs many minutes to get hot. Enter the cycle "
            "step by step, with the pauses. A motor cooled by its own fan cools slowly while it stands. Check "
            "the breakdown torque as well: heat is not the only limit."
        ),
        "formulas_latex": [
            r"a_j = \frac{v_0 + x_j^2}{1 + v_0} \text{ running}, \; 0 \text{ at standstill}; \quad \tau_j = \tau \text{ or } k_{\tau} \tau",
            r"h_j = a_j + (h_{j-1} - a_j) e^{-t_j / \tau_j}, \quad \text{repeating: } h_n = h_0, \; \text{single: } h_0 = 0",
            r"k: \; h_{max} = 1 \text{ with loads } k x_j, \quad x_{zul} = k x_{max}, \quad P_N = \frac{P_p}{x_{zul}}",
            r"x_{eq} = \sqrt{\frac{\sum t_j x_j^2}{\sum t_{run} + \sum t_{stop} / k_{\tau}}}",
            r"v_m = \frac{\sum t_j (v_0 + x_j^2)}{(1 + v_0) t_c}, \quad t_w = -\tau \ln \left( 1 - \frac{1 + v_0}{v_0 + x_w^2} \right)",
            r"\Delta \theta = h_{max} \Delta \theta_N, \quad \theta = \theta_a + \Delta \theta, \quad S_k = \frac{m_k}{x_{max}}",
        ],
    },
    "mechanical/M-7313": {
        "group": "drive-selection",
        "slug": "m-7313-friction-wheel-drive",
        "featured_case": "M-7313-V1",
        "guidance": (
            "Use this for turntables, drum drives, test benches and small feeders. The drive is quiet and "
            "slips when it is overloaded, but the contact force is many times the driving force and loads the "
            "bearings. V-grooves lower it at the price of more wear."
        ),
        "formulas_latex": [
            r"F_t = \frac{2 T_1}{d_1}, \quad \mu_e = \frac{\mu}{\sin(\varphi / 2)}, \quad \text{smooth: } \mu_e = \mu",
            r"F_{req} = \frac{S F_t}{\mu_e}, \quad S_r = \frac{\mu_e F_N}{F_t}",
            r"n_2 = n_1 \frac{d_1}{d_2} (1 - s), \quad i = \frac{n_1}{n_2}, \quad T_2 = T_1 \frac{d_2}{d_1}",
            r"a = \frac{d_1 + d_2}{2} \text{ (external)}, \quad a = \frac{d_2 - d_1}{2} \text{ (internal)}",
            r"F_L = \sqrt{F_N^2 + F_t^2}, \quad P_1 = \frac{\pi n_1 T_1}{30}, \quad P_2 = P_1 (1 - s)",
            r"p_0 = \sqrt{\frac{F_N}{\pi b} \cdot \frac{2 / d_1 \pm 2 / d_2}{(1 - \nu_1^2) / E_1 + (1 - \nu_2^2) / E_2}}",
        ],
    },
    "mechanical/M-8001": {
        "group": "cams",
        "slug": "m-8001-cam-motion-laws",
        "featured_case": "M-8001-X1",
        "guidance": (
            "Start here when you design a cam. Pick a law, then compare the factors for speed, acceleration "
            "and jerk. Harmonic and parabolic motion look simple but jump in acceleration. For fast cams take "
            "the cycloidal, modified sine or modified trapezoid law. The two derivatives by the cam angle "
            "feed the other cam calculations."
        ),
        "formulas_latex": [
            r"x = \frac{\varphi}{\beta}, \quad s = h f(x), \quad v = \frac{h f'(x) \omega}{\beta}, \quad a = \frac{h f''(x) \omega^2}{\beta^2}, \quad j = \frac{h f^{\prime\prime\prime}(x) \omega^3}{\beta^3}",
            r"\text{constant velocity: } f = x, \quad \text{harmonic: } f = \frac{1 - \cos \pi x}{2}",
            r"\text{parabolic: } f = 2 x^2 \text{ for } x \le \tfrac{1}{2}, \text{ then } f = 1 - 2 (1 - x)^2",
            r"\text{cycloidal: } f = x - \frac{\sin 2 \pi x}{2 \pi}",
            r"\text{3-4-5: } f = 10 x^3 - 15 x^4 + 6 x^5, \quad \text{4-5-6-7: } f = 35 x^4 - 84 x^5 + 70 x^6 - 20 x^7",
            r"\text{modified trapezoid: } f'' = C_a \sin 4 \pi x \text{ up to } \tfrac{1}{8}, \text{ } C_a \text{ up to } \tfrac{3}{8}, \text{ then cosine}",
            r"\text{modified sine: } f'' = C_a \sin 4 \pi x \text{ up to } \tfrac{1}{8}, \text{ then } C_a \cos \tfrac{4 \pi}{3} (x - \tfrac{1}{8})",
            r"C_a = \frac{8 \pi}{2 + \pi} \text{ for the modified trapezoid}, \quad C_a = \frac{4 \pi^2}{4 + \pi} \text{ for the modified sine}",
            r"v_{max} = \frac{C_v h \omega}{\beta}, \quad a_{max} = \frac{C_a h \omega^2}{\beta^2}, \quad j_{max} = \frac{C_j h \omega^3}{\beta^3}, \quad t = \frac{\beta}{\omega}, \quad \omega = \frac{\pi n}{30}",
            r"\text{return: } s = h (1 - f), \text{ with the other sign for } v, a \text{ and } j",
        ],
    },
    "mechanical/M-8003": {
        "group": "cams",
        "slug": "m-8003-disc-cam-profile",
        "featured_case": "M-8003-X1",
        "guidance": (
            "Use this for the points of a plate cam that pushes a sliding follower. Fix the base circle first "
            "with mechanical/M-8005 and mechanical/M-8006. Then run it for a row of positions, for example "
            "every 2°. For the return set the direction and the start angle. The largest pressure angle and "
            "the smallest radius cover the whole stroke."
        ),
        "formulas_latex": [
            r"r_p = \frac{D_b + D_r}{2}, \quad y = \sqrt{r_p^2 - e^2} + s, \quad \theta = \varphi_0 + \varphi",
            r"\tan \alpha = \frac{s' - e}{y}, \quad L = \sqrt{y^2 + (s' - e)^2}, \quad s' = \frac{ds}{d\varphi}, \quad s'' = \frac{d^2 s}{d\varphi^2}",
            r"\rho = \frac{L^3}{y (y - s'') + (s' - e)(2 s' - e)}, \quad \rho_c = \rho - \frac{D_r}{2}",
            r"\text{roller: } x_1 = e + \frac{D_r (s' - e)}{2 L}, \quad y_1 = y - \frac{D_r y}{2 L}",
            r"\text{flat face: } x_1 = x_k = s', \quad y_1 = \frac{D_b}{2} + s, \quad \rho_c = \frac{D_b}{2} + s + s''",
            r"\text{flat face: } w = 2 \max |s'|",
            r"x_c = x_1 \cos \theta + y_1 \sin \theta, \quad y_c = y_1 \cos \theta - x_1 \sin \theta",
            r"x_p = e \cos \theta + y \sin \theta, \quad y_p = y \cos \theta - e \sin \theta",
            r"r_c = \sqrt{x_1^2 + y_1^2}, \quad \psi_c = \theta + \arctan \frac{x_1}{y_1}",
        ],
    },
    "mechanical/M-8004": {
        "group": "cams",
        "slug": "m-8004-oscillating-cam-profile",
        "featured_case": "M-8004-X1",
        "guidance": (
            "Use this for cams that swing a lever, as in packaging and textile machines. Choose the arm so "
            "that the roller moves roughly towards and away from the cam centre. Let the cam surface run away "
            "from the pivot if you can, since the arm is then pulled and runs more quietly. Run it for a row "
            "of positions to get the profile."
        ),
        "formulas_latex": [
            r"\cos \psi_0 = \frac{l^2 + a^2 - r_p^2}{2 a l}, \quad r_p = \frac{D_b + D_r}{2}, \quad \psi = \psi_0 + \psi_s(\varphi)",
            r"x_1 = a - l \cos \psi, \quad y_1 = l \sin \psi, \quad \psi' = \frac{d\psi}{d\varphi}, \quad \psi'' = \frac{d^2 \psi}{d\varphi^2}",
            r"k = 1 \text{ for away}, \quad k = -1 \text{ for toward}",
            r"t_x = l \psi' \sin \psi + k y_1, \quad t_y = l \psi' \cos \psi - k x_1, \quad L = \sqrt{t_x^2 + t_y^2}",
            r"\cos \alpha = \frac{|t_y \sin \psi - t_x \cos \psi|}{L}",
            r"b_x = l (\psi'' \sin \psi + \psi'^2 \cos \psi) + 2 k l \psi' \cos \psi - x_1",
            r"b_y = l (\psi'' \cos \psi - \psi'^2 \sin \psi) - 2 k l \psi' \sin \psi - y_1",
            r"\rho_c = \frac{k L^3}{t_y b_x - t_x b_y} - \frac{D_r}{2}",
            r"x_2 = x_1 + \frac{k D_r t_y}{2 L}, \quad y_2 = y_1 - \frac{k D_r t_x}{2 L}, \quad \theta = k (\varphi_0 + \varphi)",
            r"x_c = x_2 \cos \theta + y_2 \sin \theta, \quad y_c = y_2 \cos \theta - x_2 \sin \theta",
            r"x_p = x_1 \cos \theta + y_1 \sin \theta, \quad y_p = y_1 \cos \theta - x_1 \sin \theta",
        ],
    },
    "mechanical/M-8005": {
        "group": "cams",
        "slug": "m-8005-cam-base-circle",
        "featured_case": "M-8005-X2",
        "guidance": (
            "Use this to find how large a cam has to be. A steep cam presses the follower sideways and can "
            "jam it. Common limits are about 30° in the rise and 45° in the return with a spring. With rise "
            "and return given, it also finds the offset of the follower that makes the cam smallest. Then "
            "check the curvature with mechanical/M-8006."
        ),
        "formulas_latex": [
            r"\text{rise: } \tan \alpha = \frac{s' - e}{y_0 + s}, \quad \text{return: } \tan \alpha = \frac{e - s'}{y_0 + s}, \quad s' = \frac{ds}{d\varphi}",
            r"y_0 \ge \max \left( \frac{s' - e}{\tan \alpha_{zul}} - s \right) \text{ over the rise}",
            r"y_0 \ge \max \left( \frac{e - s'}{\tan \alpha_{2zul}} - s \right) \text{ over the return}",
            r"r_p = \sqrt{y_0^2 + e^2}, \quad D_{bmin} = 2 r_p - D_r",
            r"\text{best } e \text{: the one with the smallest } r_p",
        ],
    },
    "mechanical/M-8006": {
        "group": "cams",
        "slug": "m-8006-cam-curvature-undercutting",
        "featured_case": "M-8006-X1",
        "guidance": (
            "Use this after the base circle is chosen. Where the path of the roller centre bends more sharply "
            "than the roller, the cutter removes part of the cam and the follower no longer moves as planned. "
            "A smaller roller or a larger base circle helps. With a flat follower the cam must not be hollow "
            "anywhere. Check rise and return."
        ),
        "formulas_latex": [
            r"\text{roller: } y = \sqrt{\frac{(D_b + D_r)^2}{4} - e^2} + s, \quad s' = \frac{ds}{d\varphi}, \quad s'' = \frac{d^2 s}{d\varphi^2}",
            r"\rho = \frac{(y^2 + (s' - e)^2)^{3/2}}{y (y - s'') + (s' - e)(2 s' - e)}",
            r"\rho_p = \min \rho \text{ where the path is convex}, \quad \rho_{min} = \rho_p - \frac{D_r}{2} \ge \rho_{zul}",
            r"\text{roller: } D_{rmax} = 2 (\rho_p - \rho_{zul})",
            r"\text{flat face: } \rho_{min} = \frac{D_b}{2} + \min(s + s''), \quad D_{bmin} = 2 (\rho_{zul} - \min(s + s'')) \ge 0",
        ],
    },
    "mechanical/M-8007": {
        "group": "cams",
        "slug": "m-8007-cam-contact-stress",
        "featured_case": "M-8007-V1",
        "guidance": (
            "Use this for the pressure between cam and roller. Check the place with the largest force and the "
            "place with the smallest radius, which are often not the same. Take the force from "
            "mechanical/M-8008 and the radius from mechanical/M-8003. A wider contact helps only if roller "
            "and cam are really parallel."
        ),
        "formulas_latex": [
            r"N = \frac{F}{\cos \alpha}, \quad F_q = N \sin \alpha, \quad q = \frac{N}{b_w}",
            r"\frac{1}{R} = \frac{1}{\rho_c} + \frac{2}{D_r}, \quad \text{without } \frac{2}{D_r} \text{ for a flat follower}",
            r"\frac{2}{E'} = \frac{1 - \nu_1^2}{E_1} + \frac{1 - \nu_2^2}{E_2}",
            r"b = \sqrt{\frac{8 q R}{\pi E'}}, \quad p_0 = \frac{2 q}{\pi b}",
            r"b_{min} = b_w \left( \frac{p_0}{p_{lim}} \right)^2, \quad F_{zul} = F \left( \frac{p_{lim}}{p_0} \right)^2",
        ],
    },
    "mechanical/M-8008": {
        "group": "cams",
        "slug": "m-8008-cam-follower-spring",
        "featured_case": "M-8008-X1",
        "guidance": (
            "Use this to choose the spring that keeps a follower on its cam. In the second half of the rise "
            "the follower slows down and wants to fly off. The force there has to stay above zero, with some "
            "reserve. A stronger spring keeps contact but loads the cam more at low speed. Size the spring "
            "itself with mechanical/M-5101."
        ),
        "formulas_latex": [
            r"F(\varphi) = F_0 + c s + F_x + m_e a, \quad a = s'' \omega^2, \quad s'' = \frac{d^2 s}{d\varphi^2}",
            r"m_e = m + \frac{m_s}{3}, \quad \omega = \frac{\pi n}{30}, \quad F_h = F_0 + c h + F_x",
            r"F_{min} = \min F(\varphi), \quad F_{max} = \max F(\varphi)",
            r"F_{0req} = \max(F_R - c s - F_x - m_e a) \text{ over the stroke, not below } 0",
            r"n_a = \frac{30}{\pi} \min \sqrt{\frac{F_0 + c s + F_x}{m_e |s''|}} \text{ where } s'' < 0",
        ],
    },
    "mechanical/M-8009": {
        "group": "cams",
        "slug": "m-8009-camshaft-torque",
        "featured_case": "M-8009-X1",
        "guidance": (
            "Use this to size the drive of a camshaft. The torque is the force on the follower times the "
            "slope of the lift. It is positive in the rise and mostly negative in the return, when the spring "
            "pushes the cam on. The peak is far above the mean, so check the motor with mechanical/M-7305 and "
            "think about a flywheel."
        ),
        "formulas_latex": [
            r"F = F_0 + c s + F_x + m_e s'' \omega^2, \quad m_e = m + \frac{m_s}{3}, \quad \omega = \frac{\pi n}{30}",
            r"T_0 = F s', \quad s' = \frac{ds}{d\varphi}, \quad s'' = \frac{d^2 s}{d\varphi^2}",
            r"T = \frac{T_0}{\eta} \text{ if } T_0 > 0, \text{ else } T = T_0 \eta",
            r"W = (F_0 + F_x) h + \frac{c h^2}{2} \text{, with a minus sign in the return}",
            r"T_m = \frac{W}{\beta}, \quad P_{max} = T_{max} \omega",
        ],
    },
    "mechanical/M-8010": {
        "group": "cams",
        "slug": "m-8010-cylindrical-cam",
        "featured_case": "M-8010-X1",
        "guidance": (
            "Use this for drum cams that move a carriage along the shaft, as in winding and indexing "
            "machines. A larger drum makes the groove flatter. Give an allowable pressure angle to get the "
            "diameter. The roller must be smaller than the sharpest bend of the groove. With the axial force "
            "it also returns the torque."
        ),
        "formulas_latex": [
            r"x_u = r \varphi, \quad r = \frac{D}{2}, \quad \tan \alpha = \frac{s'}{r}, \quad s' = \frac{ds}{d\varphi}, \quad s'' = \frac{d^2 s}{d\varphi^2}",
            r"\alpha_{max} = \arctan \frac{\max |s'|}{r}, \quad D_{req} = \frac{2 \max |s'|}{\tan \alpha_{zul}}",
            r"\rho_{min} = \min \frac{r^2 (1 + (s'/r)^2)^{3/2}}{|s''|} > \frac{D_r}{2}",
            r"N = \frac{F}{\cos \alpha_{max}}, \quad F_q = F \tan \alpha_{max}, \quad T = F_q r",
            r"n_r = \frac{n D}{D_r \cos \alpha_{max}}",
        ],
    },
    "mechanical/M-8011": {
        "group": "cams",
        "slug": "m-8011-eccentric-cam",
        "featured_case": "M-8011-X1",
        "guidance": (
            "Use this for pumps, shakers and clamps with a round disc that turns about a point beside its "
            "centre. It is the cheapest cam, but the follower never rests. With a flat face the motion is a "
            "pure sine. With a roller the follower slows down more sharply at the top than at the bottom."
        ),
        "formulas_latex": [
            r"\text{flat face: } s = e (1 - \cos \varphi), \quad v = e \omega \sin \varphi, \quad a = e \omega^2 \cos \varphi",
            r"\text{roller: } L = \frac{D + D_r}{2}, \quad w = \sqrt{L^2 - e^2 \sin^2 \varphi}, \quad s = w - e \cos \varphi - (L - e)",
            r"v = e \omega \sin \varphi \left( 1 - \frac{e \cos \varphi}{w} \right)",
            r"a = \omega^2 \left( e \cos \varphi - \frac{e^2 \cos 2 \varphi}{w} - \frac{e^4 \sin^2 \varphi \cos^2 \varphi}{w^3} \right)",
            r"h = 2 e, \quad a_u = e \omega^2 \left( 1 - \frac{e}{L} \right), \quad a_o = -e \omega^2 \left( 1 + \frac{e}{L} \right), \quad \text{flat face: } \frac{e}{L} = 0",
            r"\sin \alpha = \frac{e \sin \varphi}{L}, \quad \sin \alpha_{max} = \frac{e}{L}, \quad T = \frac{F v}{\omega}, \quad \omega = \frac{\pi n}{30}",
        ],
    },
    "mechanical/M-8013": {
        "group": "cams",
        "slug": "m-8013-cam-follower-vibration",
        "featured_case": "M-8013-V1",
        "guidance": (
            "Use this when a cam runs fast or its follower is long and soft. The cam may stand still while "
            "the end of the follower still swings, and then the machine must wait or the part is placed "
            "badly. What counts is how many natural periods fit into the stroke: with five or more the choice "
            "of the cam law hardly matters, with one or two it decides everything."
        ),
        "formulas_latex": [
            r"\omega = \sqrt{\frac{k}{m}} = 2 \pi f, \quad t_h = \frac{\beta}{2 \pi n}, \quad \lambda = f t_h",
            r"z'' + 2 \zeta \omega z' + \omega^2 z = -s''(t), \quad z = z' = 0 \text{ at the start}",
            r"z_{max} = \max |z| \text{ for } 0 \le t \le t_h",
            r"x_r = \sqrt{z^2 + \left( \frac{z' + \zeta \omega z}{\omega_d} \right)^2} \text{ at } t = t_h, \quad \omega_d = \omega \sqrt{1 - \zeta^2}",
            r"K_d = \frac{\omega^2 z_{max}}{a_{max}}, \quad a_r = \omega^2 x_r, \quad F_d = m \omega^2 z_{max}, \quad q = \frac{x_r}{h}",
            r"t_s = \frac{\ln(x_r / x_{zul})}{\zeta \omega}",
        ],
    },
    "mechanical/M-8101": {
        "group": "linkages",
        "slug": "m-8101-mechanism-mobility",
        "featured_case": "M-8101-V1",
        "guidance": (
            "Use this first when you sketch a mechanism. The result has to equal the number of drives. Count "
            "the frame as a link and a pin that holds three links as two joints. A roller that turns about "
            "its own axis adds an idle freedom. Linkages with special dimensions can move although the count "
            "says 0."
        ),
        "formulas_latex": [
            r"\text{planar: } F_0 = 3 (n - 1 - j) + j_1 + 2 j_2, \quad j = j_1 + j_2",
            r"\text{spatial: } F_0 = 6 (n - 1 - j) + j_1 + 2 j_2 + 3 j_3 + 4 j_4 + 5 j_5",
            r"F = F_0 - f_i + s, \quad L = j - n + 1",
        ],
    },
    "mechanical/M-8102": {
        "group": "linkages",
        "slug": "m-8102-four-bar-position",
        "featured_case": "M-8102-X1",
        "guidance": (
            "Use this to lay out a four-bar linkage. A positive Grashof value means that the shortest bar can "
            "turn round. If the crank is the shortest bar, the output arm swings. Keep the transmission angle "
            "above about 40°. Run it for a row of crank angles to get the path of a coupler point."
        ),
        "formulas_latex": [
            r"f^2 = a^2 + d^2 - 2 a d \cos \varphi",
            r"\cos \mu_0 = \frac{b^2 + c^2 - f^2}{2 b c}, \quad \mu = \min(\mu_0, 180° - \mu_0)",
            r"\theta_0 = \arctan \frac{-a \sin \varphi}{d - a \cos \varphi}",
            r"\theta = \theta_0 \pm \arccos \frac{b^2 + f^2 - c^2}{2 b f}, \quad + \text{ for open}, - \text{ for crossed}",
            r"\tan \psi = \frac{a \sin \varphi + b \sin \theta}{a \cos \varphi + b \cos \theta - d}",
            r"\Delta_G = \text{(sum of the two middle lengths)} - \text{(shortest + longest)}",
            r"\text{crank turns round: } |d - a| \ge |b - c| \text{ and } a + d \le b + c",
            r"\mu_{min} \text{ at } f = |d - a| \text{ or } f = a + d",
            r"\psi_h = \arccos \frac{c^2 + d^2 - (b + a)^2}{2 c d} - \arccos \frac{c^2 + d^2 - (b - a)^2}{2 c d}",
            r"\text{crank that swings: } \cos \varphi_{min} = \frac{a^2 + d^2 - (b - c)^2}{2 a d}",
            r"\text{crank that swings: } \cos \varphi_{max} = \frac{a^2 + d^2 - (b + c)^2}{2 a d}",
            r"x_P = a \cos \varphi + p \cos(\theta + \delta), \quad y_P = a \sin \varphi + p \sin(\theta + \delta)",
        ],
    },
    "mechanical/M-8103": {
        "group": "linkages",
        "slug": "m-8103-four-bar-motion",
        "featured_case": "M-8103-X1",
        "guidance": (
            "Use this after the geometry is fixed with mechanical/M-8102. The speed ratio is also the torque "
            "ratio: where the output arm moves slowly, a small torque at the crank gives a large one at the "
            "arm. The accelerations tell you the inertia loads. Near a dead centre they become very large."
        ),
        "formulas_latex": [
            r"\theta, \psi \text{: angles of coupler and output arm as in M-8102}, \quad \omega_1 = \frac{\pi n}{30}",
            r"\omega_2 = \frac{\omega_1 a \sin(\psi - \varphi)}{b \sin(\theta - \psi)}, \quad \omega_3 = \frac{\omega_1 a \sin(\theta - \varphi)}{c \sin(\theta - \psi)}, \quad i = \frac{\omega_3}{\omega_1}",
            r"A_2 = c \omega_3^2 - a \varepsilon_1 \sin(\varphi - \psi) - a \omega_1^2 \cos(\varphi - \psi) - b \omega_2^2 \cos(\theta - \psi)",
            r"A_3 = c \omega_3^2 \cos(\psi - \theta) - a \varepsilon_1 \sin(\varphi - \theta) - a \omega_1^2 \cos(\varphi - \theta) - b \omega_2^2",
            r"\varepsilon_2 = \frac{A_2}{b \sin(\theta - \psi)}, \quad \varepsilon_3 = \frac{A_3}{c \sin(\theta - \psi)}, \quad v_B = c |\omega_3|",
            r"v_P, a_P \text{: derivatives of } a (\cos \varphi, \sin \varphi) + p (\cos(\theta + \delta), \sin(\theta + \delta))",
            r"T_1 = T_3 i",
        ],
    },
    "mechanical/M-8104": {
        "group": "linkages",
        "slug": "m-8104-slider-crank",
        "featured_case": "M-8104-X1",
        "guidance": (
            "Use this for presses, pumps and compressors with a crank. Give the slider force to get the "
            "torque, or the torque to get the force. Near the dead centres a small torque holds a very large "
            "force, so check the press against overload. An offset makes one stroke slower than the other; "
            "see mechanical/M-8106."
        ),
        "formulas_latex": [
            r"\sin \beta = \frac{r \sin \varphi - e}{l}, \quad x = r \cos \varphi + l \cos \beta",
            r"H = \sqrt{(l + r)^2 - e^2} - \sqrt{(l - r)^2 - e^2}, \quad s = \sqrt{(l + r)^2 - e^2} - x",
            r"x' = -\frac{r \sin(\varphi + \beta)}{\cos \beta}, \quad h_T = |x'|",
            r"x'' = -\frac{r \cos(\varphi + \beta)}{\cos \beta} - \frac{r^2 \cos^2 \varphi}{l \cos^3 \beta}",
            r"v = x' \omega, \quad a = x'' \omega^2, \quad \omega = \frac{\pi n}{30}, \quad v_m = \frac{2 H n}{60}",
            r"F_S = \frac{F}{\cos \beta}, \quad F_N = F |\tan \beta|, \quad T_F = F h_T, \quad F_T = \frac{T}{h_T}",
        ],
    },
    "mechanical/M-8105": {
        "group": "linkages",
        "slug": "m-8105-slider-crank-balancing",
        "featured_case": "M-8105-X1",
        "guidance": (
            "Use this when a crank mechanism shakes its frame. The counterweight cancels the rotating mass "
            "fully. For the oscillating mass it only turns part of the force into the cross direction; half "
            "is the usual compromise for one cylinder. The second-order force stays, unless a second shaft "
            "runs at twice the speed."
        ),
        "formulas_latex": [
            r"m_o = m_K + \frac{m_S l_S}{l}, \quad m_r = m_S \left( 1 - \frac{l_S}{l} \right) + m_C",
            r"F_o = -m_o x'' \omega^2, \quad T_o = F_o x', \quad x', x'' \text{ as in M-8104}, \quad \omega = \frac{\pi n}{30}",
            r"F_1 = m_o r \omega^2, \quad F_r = m_r r \omega^2",
            r"F_2 = m_o r \omega^2 \left( \lambda + \frac{\lambda^3}{4} + \frac{15 \lambda^5}{128} + \ldots \right), \quad \lambda = \frac{r}{l}",
            r"U_G = (m_r + k m_o) r, \quad m_G = \frac{U_G}{r_G}",
            r"F_x = F_o - k m_o r \omega^2 \cos \varphi, \quad F_y = -k m_o r \omega^2 \sin \varphi",
            r"F_{1x} = (1 - k) m_o r \omega^2, \quad F_{1y} = k m_o r \omega^2",
        ],
    },
    "mechanical/M-8106": {
        "group": "linkages",
        "slug": "m-8106-quick-return",
        "featured_case": "M-8106-V1",
        "guidance": (
            "Use this when a tool should work slowly and return fast, as in shaping machines, saws and "
            "feeders. The slotted arm gives high time ratios. For it you can also give the wanted ratio and "
            "get the crank length. Mind the direction of rotation: the other way round the return is the slow "
            "stroke."
        ),
        "formulas_latex": [
            r"K = \frac{180° + \theta}{180° - \theta}, \quad \theta = 180° \frac{K - 1}{K + 1}",
            r"\text{slotted arm: } \theta = \psi = 2 \arcsin \frac{a}{d}, \quad H = \frac{2 c a}{d}, \quad a_{req} = d \sin \frac{\theta}{2}",
            r"\text{crank rocker: } \theta = |A(b - a) - A(b + a)|, \quad A(u) = \arccos \frac{u^2 + d^2 - c^2}{2 d u}",
            r"\psi = \arccos \frac{c^2 + d^2 - (b + a)^2}{2 c d} - \arccos \frac{c^2 + d^2 - (b - a)^2}{2 c d}",
            r"\text{offset slider: } \theta = \arccos \frac{e}{b + a} - \arccos \frac{e}{b - a}",
            r"\text{offset slider: } H = \sqrt{(b + a)^2 - e^2} - \sqrt{(b - a)^2 - e^2}",
            r"t_1 = \frac{60}{n} \cdot \frac{180° + \theta}{360°}, \quad t_2 = \frac{60}{n} \cdot \frac{180° - \theta}{360°}, \quad v_1 = \frac{H}{t_1}, \quad v_2 = \frac{H}{t_2}",
        ],
    },
    "mechanical/M-8107": {
        "group": "linkages",
        "slug": "m-8107-geneva-drive",
        "featured_case": "M-8107-X1",
        "guidance": (
            "Use this for simple indexing tables and film drives. More slots give a softer motion but a "
            "shorter dwell. Give the inertia of the table to get the force on the pin, which decides the size "
            "of pin and slot. For fast or heavy tables compare with a cam drive, mechanical/M-8001, whose "
            "acceleration does not jump."
        ),
        "formulas_latex": [
            r"\lambda = \frac{r}{C} = \sin \frac{180°}{z}, \quad R = C \cos \frac{180°}{z}, \quad h = r + R - C + \frac{d_p}{2}",
            r"\varphi_s = 180° \left( 1 - \frac{2}{z} \right), \quad t_s = \frac{60}{n} \cdot \frac{\varphi_s}{360°}",
            r"t_r = \frac{60}{n k} - t_s, \quad \tau = k \left( \frac{1}{2} - \frac{1}{z} \right) < 1",
            r"\psi = \arctan \frac{\lambda \sin \varphi}{1 - \lambda \cos \varphi}, \quad g = 1 + \lambda^2 - 2 \lambda \cos \varphi",
            r"\omega_2 = \frac{\omega \lambda (\cos \varphi - \lambda)}{g}, \quad \varepsilon_2 = -\frac{\omega^2 \lambda (1 - \lambda^2) \sin \varphi}{g^2}, \quad \omega = \frac{\pi n}{30}",
            r"\omega_{max} = \frac{\omega \lambda}{1 - \lambda}, \quad \varepsilon_0 = \omega^2 \tan \frac{180°}{z}, \quad \varepsilon_{max} = |\varepsilon_2(\varphi_{\varepsilon})|",
            r"\cos \varphi_{\varepsilon} = \sqrt{q^2 + 2} - q, \quad q = \frac{1 + \lambda^2}{4 \lambda}",
            r"T_{max} = J \varepsilon_{max} + T_R, \quad F_{max} = \max \frac{J \varepsilon_2 + T_R}{C \sqrt{g}} \text{ while the wheel speeds up}",
        ],
    },
    "mechanical/M-8108": {
        "group": "linkages",
        "slug": "m-8108-ratchet-pawl",
        "featured_case": "M-8108-X1",
        "guidance": (
            "Use this for hoists, winches and feeds that must not run back. The flank has to lean so far that "
            "the load pulls the pawl into the tooth: more than the friction angle. Two staggered pawls halve "
            "the free angle and the jolt. For high speeds a freewheel is better, see mechanical/M-7110."
        ),
        "formulas_latex": [
            r"F_t = \frac{2 T}{k D}, \quad N = \frac{F_t}{\cos \gamma}",
            r"F_r = F_t \frac{\tan \gamma - \mu}{1 + \mu \tan \gamma} = F_t \tan(\gamma - \rho), \quad \rho = \arctan \mu",
            r"p = \frac{\pi D}{z}, \quad \varphi = \frac{360°}{z}, \quad \varphi_0 = \frac{\varphi}{m}",
            r"q = \frac{F_t}{b}, \quad b_{req} = \frac{F_t}{q_{zul}}",
            r"\sigma_b = \frac{6 F_t h}{b s^2}, \quad \tau = \frac{F_t}{b s}",
        ],
    },
    "mechanical/M-8109": {
        "group": "linkages",
        "slug": "m-8109-toggle-mechanism",
        "featured_case": "M-8109-X1",
        "guidance": (
            "Use this for toggle presses, clamps and riveting tools. The force ratio climbs steeply as the "
            "links straighten, but friction in the pins sets an upper limit. Work with the ratio at the "
            "position where the force is needed, not with the largest one. Check links and pins with the link "
            "forces."
        ),
        "formulas_latex": [
            r"\sin \alpha_1 = \frac{h}{l_1}, \quad \sin \alpha_2 = \frac{h}{l_2}, \quad i_0 = \frac{1}{\tan \alpha_1 + \tan \alpha_2}",
            r"\sin \delta_1 = \frac{\mu d}{l_1}, \quad \sin \delta_2 = \frac{\mu d}{l_2}, \quad \beta_1 = \alpha_1 + \delta_1, \quad \beta_2 = \alpha_2 + \delta_2",
            r"i = \frac{1 - \mu_G \tan \beta_2}{\tan \beta_1 + \tan \beta_2}, \quad \eta = \frac{i}{i_0}, \quad i_{max} = i \text{ at } h = 0",
            r"s = l_1 (1 - \cos \alpha_1) + l_2 (1 - \cos \alpha_2)",
            r"Q_F = F i, \quad F_{req} = \frac{Q}{i}",
            r"S_0 = \frac{F}{\tan \beta_1 + \tan \beta_2}, \quad S_1 = \frac{S_0}{\cos \beta_1}, \quad S_2 = \frac{S_0}{\cos \beta_2}, \quad F_N = S_2 \sin \beta_2",
        ],
    },
    "mechanical/M-8110": {
        "group": "linkages",
        "slug": "m-8110-mechanical-clamps",
        "featured_case": "M-8110-X2",
        "guidance": (
            "Use this for jigs and fixtures. A wedge holds by itself while its angle is smaller than both "
            "friction angles together. An eccentric should hold at every angle, because workpieces differ in "
            "thickness. Take a low friction coefficient for the locking check and a high one for the hand "
            "force."
        ),
        "formulas_latex": [
            r"\text{lever, pivot between: } Q = F \frac{a - f}{b + f}, \quad f = \frac{\mu_2 d}{2}, \quad i_0 = \frac{a}{b}",
            r"\text{pivot at the end: } Q = F \frac{a + f}{b + f} \text{ for } a > b, \quad Q = F \frac{a - f}{b - f} \text{ for } a < b",
            r"\text{wedge: } Q = \frac{F}{\tan \rho_1 + \tan(\alpha + \rho_2)}, \quad i_0 = \frac{1}{\tan \alpha}",
            r"\tan \rho_1 = \mu_1, \quad \tan \rho_2 = \mu_2",
            r"\Delta_{\alpha} = \rho_1 + \rho_2 - \alpha, \quad F_L = Q (\tan \rho_1 + \tan(\rho_2 - \alpha))",
            r"\text{eccentric: } Q = \frac{F a}{e \cos \varphi + \mu_1 (D/2 + e \sin \varphi) + f}, \quad i_0 = \frac{a}{e \cos \varphi}",
            r"\Delta_h = \mu_1 \left( \frac{D}{2} + e \sin \varphi \right) + f - e \cos \varphi, \quad \Delta_{min} = \frac{\mu_1 D}{2} + f - e \sqrt{1 + \mu_1^2}",
            r"e_{max} = \frac{\mu_1 D/2 + f}{\sqrt{1 + \mu_1^2}}, \quad s = e (1 + \sin \varphi)",
        ],
    },
    "mechanical/M-8204": {
        "group": "seals",
        "slug": "m-8204-oring-groove-fill",
        "featured_case": "M-8204-V1",
        "guidance": (
            "Use this when an O-ring works in a fluid that makes it swell, or far above room temperature. "
            "Rubber grows about ten times as much as steel when it gets hot. A groove that ends up full "
            "bursts the ring or pushes the parts apart, so keep some room. Repeat it with the largest cord "
            "and the smallest groove."
        ),
        "formulas_latex": [
            r"V_R = \frac{\pi^2 d_2^2 (d_1 + d_2)}{4}, \quad V_N = \pi b t (d_3 \pm t)",
            r"d_{20}^2 (d_3 \pm d_{20}) = d_2^2 (d_1 + d_2), \quad \varepsilon = \frac{d_3 \pm d_{20}}{d_1 + d_2} - 1",
            r"g = (1 + q) (1 + \alpha_R \Delta t)^3, \quad m = (1 + \alpha_M \Delta t)^3",
            r"f_0 = \frac{V_R}{V_N}, \quad f_1 = f_0 \frac{g}{m}, \quad b_{req} = b \frac{f_1}{f_{max}}",
            r"C_0 = 1 - \frac{t}{d_{20}}, \quad C_1 = 1 - \frac{t \, m^{1/3}}{d_{20} \, g^{1/3}}",
            r"q_{max} = \frac{m}{f_0 (1 + \alpha_R \Delta t)^3} - 1",
        ],
    },
    "mechanical/M-8205": {
        "group": "seals",
        "slug": "m-8205-oring-friction",
        "featured_case": "M-8205-H1",
        "guidance": (
            "Use this to estimate how hard an O-ring brakes a piston or a rod. The friction coefficient "
            "decides the result, so measure it or try a low and a high value. The force to start after days "
            "at rest is much higher than the running friction. If the friction is too high, use less squeeze, "
            "a softer ring or a PTFE seal."
        ),
        "formulas_latex": [
            r"\varepsilon = \frac{d_2 - t}{d_2}, \quad E = 10^{0.0235 H - 0.6403} \text{ MPa}",
            r"b_0 = d_2 \sqrt{\frac{6}{\pi} \left( 1.25 \, \varepsilon^{1.5} + 50 \, \varepsilon^6 \right)}, \quad p_m = \frac{b_0}{d_2} \cdot \frac{E}{2 (1 - \nu^2)}",
            r"b_1 = b_0 + d_2 \, \frac{2 (1 - \nu^2) \cdot 0.083 \, s p}{E} \le d_2, \quad s = \frac{\nu}{1 - \nu}",
            r"q_0 = \frac{\pi}{4} b_0 p_m, \quad q_p = s \, p \, b_1",
            r"F_f = \mu \pi D n (q_0 + q_p), \quad F_1 = 2 F_f, \quad F_2 = 5 F_f, \quad Q = F_f v",
        ],
    },
    "mechanical/M-8207": {
        "group": "seals",
        "slug": "m-8207-lip-seal-friction",
        "featured_case": "M-8207-V1",
        "guidance": (
            "Use this to see how much power an oil seal costs and how hot its lip gets. The force of the lip "
            "is small, but at high speed it heats a very narrow strip of the shaft. The oil side carries most "
            "of this heat away, so splash oil on the seal helps more than anything. Rubber that runs too hot "
            "gets hard, cracks and leaks."
        ),
        "formulas_latex": [
            r"w = w_0 + \frac{2 F_g}{d} + p l_p, \quad F_r = \pi d w, \quad v = \pi d n, \quad p_c = \frac{w}{b}",
            r"F_f = \mu F_r, \text{ or with an oil film } F_f = \frac{\eta v}{h} \pi d b, \quad \mu_f = \frac{F_f}{F_r}",
            r"P = F_f v, \quad T = \frac{F_f d}{2}, \quad q = \frac{P}{\pi d}",
            r"G_o = \sqrt{\alpha_o \pi d \lambda \frac{\pi d^2}{4}}, \quad G_a \text{ with } \alpha_a, \quad \Delta \theta = \frac{P}{G_o + G_a}",
            r"\theta_l = \frac{G_o \theta_o + G_a \theta_a}{G_o + G_a} + \Delta \theta",
            r"n_{zul} = n \left[ \frac{\theta_{zul} - \theta_l + \Delta \theta}{\Delta \theta} \right]^k, \quad k = 1, \text{ with an oil film } \tfrac{1}{2}",
        ],
    },
    "mechanical/M-8208": {
        "group": "seals",
        "slug": "m-8208-mechanical-seal",
        "featured_case": "M-8208-V1",
        "guidance": (
            "Use this to compare seals for a pump or a mixer and to size the flush. A seal is called balanced "
            "when its balance ratio is below 1. A lower ratio means less heat, but too low a ratio lets the "
            "faces open. Check the pv value with the numbers of the seal maker."
        ),
        "formulas_latex": [
            r"A = \frac{\pi (d_a^2 - d_i^2)}{4}, \quad p_s = \frac{F_s}{A}",
            r"\text{outside: } k = \frac{d_a^2 - d_h^2}{d_a^2 - d_i^2}, \quad \text{inside: } k = \frac{d_h^2 - d_i^2}{d_a^2 - d_i^2}",
            r"p_f = p (k - \lambda) + p_s, \quad F_c = (p k + p_s) A",
            r"d_m = \frac{d_a + d_i}{2}, \quad v = \pi d_m n, \quad pv = p_f v",
            r"P = \mu p_f A v, \quad M = \frac{\mu p_f A d_m}{2}, \quad Q = \frac{P}{\rho c \, \Delta t}",
        ],
    },
    "mechanical/M-8209": {
        "group": "seals",
        "slug": "m-8209-seal-leakage-heat",
        "featured_case": "M-8209-V1",
        "guidance": (
            "Use this for the face seals of pumps and mixers. The faces float on a film thinner than a "
            "micrometre. It must be thick enough to carry and thin enough to seal, for the leakage grows with "
            "its third power. The film also heats the faces. If they get hotter than the boiling point of the "
            "fluid, the film turns to steam and the seal runs dry."
        ),
        "formulas_latex": [
            r"h(r) = h_i + \Delta h \frac{r - r_i}{r_a - r_i}, \quad J = \int_{r_i}^{r_a} \frac{dr}{r h^3}",
            r"Q = \frac{\pi p}{6 \eta J}; \quad \text{parallel faces: } Q = \frac{\pi p h^3}{6 \eta \ln(r_a / r_i)}, \quad Q_m = \rho Q",
            r"k_p = \frac{1}{J (r_a^2 - r_i^2)} \int_{r_i}^{r_a} \frac{|r_p^2 - r^2|}{r h^3} dr, \quad r_p: \text{ pressurised edge}",
            r"P_h = 2 \pi \eta \omega^2 \int_{r_i}^{r_a} \frac{r^3}{h} dr, \quad P_f = \mu p_f A v, \quad P = P_h + P_f",
            r"G_j = \sqrt{\alpha U \lambda_j A} \tanh \left( L \sqrt{\frac{\alpha U}{\lambda_j A}} \right), \quad \Delta \theta = \frac{P}{G_1 + G_2}",
            r"A = \pi (r_a^2 - r_i^2), \quad U = 2 \pi r \text{ on the wet side}, \quad \theta = \theta_f + \Delta \theta",
        ],
    },
    "mechanical/M-8210": {
        "group": "seals",
        "slug": "m-8210-gland-packing",
        "featured_case": "M-8210-V1",
        "guidance": (
            "Use this for valve stems, pump shafts and plungers with soft packing. Every ring takes some of "
            "the gland force away by friction, so the first rings press hard and the last ones hardly at all. "
            "More rings need more gland force and turn harder, and often seal no better."
        ),
        "formulas_latex": [
            r"\kappa = \frac{4 K (\mu d + \mu_B D)}{D^2 - d^2}, \quad \varepsilon = e^{-\kappa L}",
            r"A = \frac{\pi (D^2 - d^2)}{4}, \quad \sigma_{req} = \frac{S p}{K \varepsilon}, \quad F_{req} = \sigma_{req} A",
            r"p_L = K \sigma_0 \varepsilon, \quad s = \frac{p_L}{p}",
            r"F_R = \mu K \sigma_0 \pi d \frac{1 - \varepsilon}{\kappa}, \quad M_R = \frac{F_R d}{2}",
            r"v = \pi d n, \quad P_R = F_R v, \quad F_b = \frac{F_0}{z}",
        ],
    },
    "mechanical/M-8212": {
        "group": "seals",
        "slug": "m-8212-labyrinth-seal",
        "featured_case": "M-8212-V1",
        "guidance": (
            "Use this for blowers, compressors and turbines, where a shaft passes through a wall without "
            "rubbing. The clearance counts directly, the number of teeth only with its root: four times as "
            "many teeth halve the flow. In a straight seal the gas shoots from gap to gap, so enter a carry-"
            "over factor above 1."
        ),
        "formulas_latex": [
            r"A = \pi D \delta, \quad x = \frac{P_d}{P_u}",
            r"W = \alpha \gamma A P_u \sqrt{\frac{1 - x^2}{R T (n - \ln x)}}",
            r"x_c^2 (1 + 2 n - 2 \ln x_c) = 1, \quad x < x_c: \; W = W(x_c)",
            r"W_s = \alpha \gamma A P_u \sqrt{\frac{2 (1 - x)}{n R T}}",
            r"V = \frac{W R T}{P_d}, \quad \xi = 1 - \frac{W}{W_1}",
        ],
    },
    "mechanical/M-8301": {
        "group": "bonded-joints",
        "slug": "m-8301-bonded-joint",
        "featured_case": "M-8301-V1",
        "guidance": (
            "Use this for a first size of a glued joint. Choose the overlap so that the sheet gives way "
            "before the bond, but not much longer, because the middle of a long overlap hardly carries. Load "
            "the glue in shear and avoid peeling. The strength in the data sheet comes from a small test "
            "piece, so keep a clear reserve."
        ),
        "formulas_latex": [
            r"\text{lap: } A = n b l, \quad \tau = \frac{F}{A}, \quad n = 1 \text{ (single)}, \; 2 \text{ (double)}",
            r"\text{scarf: } A = \frac{b t}{\sin \theta}, \quad \tau = \frac{F \cos \theta}{A}, \quad \sigma_n = \frac{F \sin \theta}{A}",
            r"\text{sleeve: } A = \pi d l, \quad \tau = \sqrt{\left( \frac{F}{A} \right)^2 + \left( \frac{2 T}{d A} \right)^2}",
            r"u = \max \left( \frac{S \tau}{\tau_B}, \frac{S \sigma_n}{\sigma_B} \right), \quad \lambda = \frac{1}{u}",
            r"l_{req} = l u, \quad l_0 = \frac{S R_e t}{n \tau_B}, \quad \sigma = \frac{F}{b t}",
        ],
    },
    "mechanical/M-8302": {
        "group": "bonded-joints",
        "slug": "m-8302-bond-shear-distribution",
        "featured_case": "M-8302-V1",
        "guidance": (
            "Use this to see why a longer overlap soon stops helping. The sheets stretch, so the glue at the "
            "ends has to follow and carries the most. Thicker or stiffer sheets, a softer glue and a thicker "
            "glue line spread the stress. If the two sheets differ, the peak sits at the end of the softer "
            "one."
        ),
        "formulas_latex": [
            r"K_1 = E_1 t_1, \quad K_2 = E_2 t_2, \quad F_L = \frac{F}{b}",
            r"\text{double lap: } K_1 = \frac{E_1 t_1}{2}, \quad F_L = \frac{F}{2 b}",
            r"\omega = \sqrt{\frac{G}{s} \left( \frac{1}{K_1} + \frac{1}{K_2} \right)}, \quad l_c = \frac{1}{\omega}, \quad \tau_m = \frac{F_L}{l}",
            r"\tau_1 = \frac{F_L \omega}{K_1 + K_2} \left[ K_2 \coth(\omega l) + \frac{K_1}{\sinh(\omega l)} \right]",
            r"\tau_2 = \frac{F_L \omega}{K_1 + K_2} \left[ K_1 \coth(\omega l) + \frac{K_2}{\sinh(\omega l)} \right]",
            r"\tau(x) = \tau_1 \cosh(\omega x) + B \sinh(\omega x), \quad B = \frac{\tau_2 - \tau_1 \cosh(\omega l)}{\sinh(\omega l)}",
            r"\tau_{min} = \sqrt{\tau_1^2 - B^2} \text{ if it lies inside the overlap}",
            r"\tau_{\infty} = F_L \omega \frac{\max(K_1, K_2)}{K_1 + K_2}, \quad F_{\infty} = F \frac{\tau_{zul}}{\tau_{\infty}}",
        ],
    },
    "mechanical/M-8303": {
        "group": "bonded-joints",
        "slug": "m-8303-retaining-compound",
        "featured_case": "M-8303-V1",
        "guidance": (
            "Use this for gears, bushes and bearings glued on a shaft or into a housing. The strength on the "
            "data sheet comes from small clean steel pins at room temperature, so multiply it by factors for "
            "material, gap, heat and age. A light press fit with adhesive carries more than either alone. "
            "Long joints do not gain in full."
        ),
        "formulas_latex": [
            r"\tau_w = f \tau_B + \mu p, \quad A = \pi d L",
            r"F_B = \tau_w A, \quad T_B = \frac{\tau_w A d}{2}",
            r"F_e = \sqrt{\left( \frac{2 T}{d} \right)^2 + F_a^2}, \quad \tau = \frac{F_e}{A}, \quad S = \frac{\tau_w}{\tau}",
            r"L_{req} = \frac{S_w F_e}{\pi d \tau_w}, \quad V = \frac{\pi d L c}{2}",
        ],
    },
    "mechanical/M-8304": {
        "group": "bonded-joints",
        "slug": "m-8304-adhesive-design-strength",
        "featured_case": "M-8304-H1",
        "guidance": (
            "Use this to turn the strength in an adhesive data sheet into a strength that you can design "
            "with. The factors must come from tests: strength hot over strength cold, strength aged over "
            "strength new, and the fatigue curve at your number of cycles. Compare the result with the peak "
            "stress at the ends of the overlap."
        ),
        "formulas_latex": [
            r"\gamma = \gamma_T \, \gamma_t \, \gamma_a \, \gamma_L",
            r"\tau_a = \frac{\tau_c \, \gamma}{S_d}, \quad \sigma_a = \frac{\sigma_c \, \gamma}{S_d}",
            r"u = \sqrt{ \left( \frac{\sigma_{max}}{\sigma_a} \right)^2 + \left( \frac{\tau_{max}}{\tau_a} \right)^2 } \le 1",
        ],
    },
    "mechanical/M-8305": {
        "group": "plastic-joints",
        "slug": "m-8305-cantilever-snap",
        "featured_case": "M-8305-V2",
        "guidance": (
            "Use this for covers, battery lids and plug housings. When the strain is too high, make the hook "
            "longer first: twice the length gives a quarter of the strain. A hook that gets thinner towards "
            "its tip bends more evenly and stands more. The real joining force is often lower, because the "
            "wall behind the hook gives way too."
        ),
        "formulas_latex": [
            r"h(x) = h_L + (h - h_L) \frac{x}{L}, \quad b(x) = b_L + (b - b_L) \frac{x}{L}",
            r"I(x) = \frac{b(x) h(x)^3}{12}, \quad J = \int_0^L \frac{x^2}{I(x)} \, dx",
            r"c = \frac{E_s}{J}, \quad P = c f",
            r"\varepsilon = \frac{f}{J} \max \frac{x \, h(x)}{2 I(x)}; \quad \text{uniform: } \varepsilon = \frac{3 h f}{2 L^2}",
            r"W_1 = z P \frac{\mu + \tan \alpha_1}{1 - \mu \tan \alpha_1}, \quad W_2 = z P \frac{\mu + \tan \alpha_2}{1 - \mu \tan \alpha_2}",
            r"\text{locks if } \mu \tan \alpha_2 \ge 1",
        ],
    },
    "mechanical/M-8306": {
        "group": "plastic-joints",
        "slug": "m-8306-annular-snap",
        "featured_case": "M-8306-V1",
        "guidance": (
            "Use this for bottle caps, pen caps, ball joints and lids that snap over a bead all around. The "
            "whole ring has to stretch, so the undercut must be small. Near the open end the wall gives way "
            "four times as easily as in the middle of a long tube. A few slots turn the ring into single "
            "hooks and make it much softer."
        ),
        "formulas_latex": [
            r"\text{hub: } r = \frac{d + t}{2}; \quad \text{shaft: } r = \frac{d - t}{2}",
            r"\varepsilon = \frac{y_d}{2 r}, \quad \beta = \frac{[3 (1 - \nu^2)]^{1/4}}{\sqrt{r t}}, \quad l_w = \frac{\pi}{\beta}",
            r"k = 1 + 2 D^2 + C^2, \quad D = e^{-\beta c} \cos \beta c, \quad C = e^{-\beta c} (\cos \beta c - \sin \beta c)",
            r"q = \frac{E_s t y_d}{\beta r^2 k}, \quad P = 2 \pi r q",
            r"W_1 = P \frac{\mu + \tan \alpha_1}{1 - \mu \tan \alpha_1}, \quad W_2 = P \frac{\mu + \tan \alpha_2}{1 - \mu \tan \alpha_2}",
        ],
    },
    "mechanical/M-8307": {
        "group": "plastic-joints",
        "slug": "m-8307-plastic-press-fit",
        "featured_case": "M-8307-V1",
        "guidance": (
            "Use this for metal pins, bushes and bearings pressed into plastic. The pressure fades within "
            "weeks because plastics creep, so take the force from the later value. Too much interference "
            "splits the boss, most often at the weld line of the moulding. A knurl or a groove holds better "
            "than more interference."
        ),
        "formulas_latex": [
            r"K_h = \frac{D^2 + d^2}{D^2 - d^2}, \quad K_s = \frac{d^2 + d_h^2}{d^2 - d_h^2}",
            r"p_0 = \frac{\delta}{d [(K_h + \nu_h) / E_0 + (K_s - \nu_s) / E_s]}",
            r"\varepsilon = \frac{p_0 (K_h + \nu_h)}{E_0}, \quad \sigma_0 = p_0 K_h",
            r"\delta_t = \delta - d (\alpha_h - \alpha_s) \Delta t, \quad p_t = p_0(\delta_t, E_c), \quad \sigma_t = p_t K_h",
            r"F_0 = \mu p_0 \pi d L, \quad F_t = \mu p_t \pi d L, \quad T_t = \frac{F_t d}{2}, \quad R = \frac{p_t}{p_0}",
            r"S = \frac{F_t}{\sqrt{(2 T / d)^2 + F_a^2}}",
        ],
    },
    "mechanical/M-8308": {
        "group": "plastic-joints",
        "slug": "m-8308-plastic-screw-boss",
        "featured_case": "M-8308-V1",
        "guidance": (
            "Use this for screws that cut their own thread in a plastic part. The torque of the screwdriver "
            "must lie well above the torque that forms the thread and well below the one that tears it out. "
            "Long engagement opens this window. Plastic creeps, so only a part of the clamp force is left "
            "after some months. Test the joint with the real parts."
        ),
        "formulas_latex": [
            r"d_2 = \frac{d + d_b}{2}, \quad r_h = \frac{d_h^3 - d_c^3}{3 (d_h^2 - d_c^2)}, \quad F_s = \pi d l_e \tau_B",
            r"K_T = \frac{P}{2 \pi} + \frac{\mu_t d_2}{2 \cos(\alpha / 2)} + \mu_h r_h",
            r"T_f = R_e A_f \left( \mu_t + \frac{P}{\pi d_2} \right) \frac{d_2}{2}, \quad A_f = \frac{(d - d_b) \pi d_2 z_f}{\cos(\alpha / 2)}",
            r"T_s = T_f + F_s K_T, \quad T_u = T_f + k_T (T_s - T_f), \quad F_V = \frac{T_u - T_f}{K_T}",
            r"F_K = F_V (1 - q_r), \quad T_L = F_K \left( K_T - \frac{P}{\pi} \right)",
            r"p_t = \frac{F_V \tan(\alpha / 2)}{\pi d_2 l_e}, \quad \sigma_t = p_t \frac{D^2 + d_2^2}{D^2 - d_2^2}",
            r"\tau = \frac{F_V}{\pi d l_e}, \quad p_f = \frac{4 F_V P}{\pi (d^2 - d_b^2) l_e}, \quad p_h = \frac{4 F_V}{\pi (d_h^2 - d_c^2)}",
        ],
    },
    "mechanical/M-8309": {
        "group": "plastic-joints",
        "slug": "m-8309-living-hinge",
        "featured_case": "M-8309-V1",
        "guidance": (
            "Use this for flip-top caps, boxes and cable clips in one piece. A polypropylene hinge is folded "
            "once right after moulding; the web stretches for good, the molecules line up and from then on it "
            "lasts for a very long time. Other plastics have to stay below their yield strain, so they need a "
            "long, thin web."
        ),
        "formulas_latex": [
            r"r = \frac{l}{\theta}, \quad \varepsilon = \frac{t}{2 r} = \frac{t \theta}{2 l}",
            r"l_{min} = \frac{t \theta}{2 \varepsilon_{zul}}, \quad t_{max} = \frac{2 \varepsilon_{zul} l}{\theta}",
            r"g = (2 r - t) \sin \frac{\theta}{2}; \quad \theta \ge 180^\circ: \; g = 2 r - t",
            r"\text{elastic: } M = \frac{E b t^3}{12 r}, \quad \theta_e = \frac{2 R_e l}{E t}",
            r"\text{yielding: } M = \frac{R_e b t^2}{4} \left[ 1 - \frac{1}{3} \left( \frac{R_e}{E \varepsilon} \right)^2 \right], \quad F = \frac{M}{a}",
        ],
    },
    "mechanical/M-8310": {
        "group": "plastic-joints",
        "slug": "m-8310-plastic-insert",
        "featured_case": "M-8310-V1",
        "guidance": (
            "Use this for brass inserts that are melted, pressed or moulded into plastic housings. Let the "
            "clamped part rest on the metal of the insert, not on the plastic. Then the screw preload does "
            "not pull on the plastic at all, and it does not fade when the plastic creeps. The strength "
            "between insert and plastic comes best from a pull test."
        ),
        "formulas_latex": [
            r"F_B = q \tau_B \pi D L, \quad T_B = \frac{F_B D}{2}",
            r"F_V = \frac{M_A}{K d}, \quad T_g = T + q_G M_A, \quad F_g = F + F_V \text{ on plastic, else } F",
            r"\tau = \frac{\sqrt{F_g^2 + (2 T_g / D)^2}}{\pi D L}, \quad S = \frac{q \tau_B}{\tau}, \quad L_{req} = \frac{L S_{req}}{S}",
            r"F_R = \frac{\pi R_m (D_b^2 - D^2)}{4}, \quad S_b = \frac{F_R}{F_g}, \quad L_{max} = \frac{F_R}{q \tau_B \pi D}",
            r"s = \frac{D_b - D}{2}, \quad u = \frac{D_b}{D}",
        ],
    },
}
