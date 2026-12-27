"""Catalog presentation of the structural steel calculations (IDs G-1xxx to G-9xxx).

Kept apart from presentation.py, which merges it in, so that the steel batches do not collide with
edits to the other domains.
"""

STEEL_GROUPS = {
    "steel-sections": {
        "name": "Steel materials and section properties",
        "name_zh": "钢材与截面性质",
        "description": "Material constants of structural steel by design code, the geometric properties of "
        "welded and hollow sections, and the width-to-thickness limits that classify a section.",
    },
    "steel-columns": {
        "name": "Steel members in tension and compression",
        "name_zh": "钢结构轴心受力构件",
        "description": "Tension and compression strength of the cross-section, effective lengths, buckling "
        "curve selection and the column buckling checks of AISC 360, EN 1993-1-1 and GB 50017.",
    },
    "steel-beams": {
        "name": "Steel beams: bending and lateral-torsional buckling",
        "name_zh": "钢结构受弯构件",
        "description": "Bending and shear strength of steel beam sections and lateral-torsional buckling to "
        "AISC 360, EN 1993-1-1 and GB 50017, with the moment gradient and stability factors that go with them.",
    },
    "steel-combined": {
        "name": "Steel members under combined forces",
        "name_zh": "钢结构拉弯与压弯构件",
        "description": "Axial force with bending and combined stress checks: the interaction equations of "
        "AISC 360, the beam-column strength and stability checks of GB 50017 and the yield criterion of EN 1993-1-1.",
    },
    "steel-stability": {
        "name": "Steel frames: second-order effects, imperfections and bracing",
        "name_zh": "钢结构二阶效应、初始缺陷与稳定支撑",
        "description": "Amplifiers for second-order effects, the stiffness reductions and notional loads of the "
        "direct analysis method, sway and bow imperfections, and the strength and stiffness that stability "
        "bracing needs, to AISC 360 and EN 1993-1-1.",
    },
    "steel-systems": {
        "name": "Steel trusses, frames and lifting",
        "name_zh": "钢结构桁架、框架与吊装",
        "description": "Whole-structure calculations by structural mechanics: member forces and deflections "
        "of trusses, approximate frame analysis, and the forces in slings and lifting points when steelwork "
        "is lifted.",
    },
    "steel-joints": {
        "name": "Steel joints and connection details",
        "name_zh": "钢结构节点与连接构造",
        "description": "Beam-to-column joints, panel zones, gusset plates and other joint details of steel "
        "structures: the checks on the connected parts rather than on the bolts and welds themselves.",
    },
    "steel-fire": {
        "name": "Steel in fire",
        "name_zh": "钢结构抗火",
        "description": "Fire design of steel members: how strength and stiffness fall with temperature, the "
        "load level in the fire situation, critical temperatures and member resistance at elevated temperature.",
    },
    "steel-composite": {
        "name": "Steel-concrete composite beams",
        "name_zh": "钢-混凝土组合梁",
        "description": "Steel beams acting together with a concrete slab: the effective slab width, the shear "
        "connectors that tie the two together, and the strength and stiffness of the composite section.",
    },
    "steel-plates": {
        "name": "Steel plate buckling and plate girders",
        "name_zh": "钢结构板件屈曲与板梁",
        "description": "Elastic buckling of plate panels under compression, bending and shear and their "
        "interaction, as the basis for web and flange slenderness limits, effective widths and plate girder "
        "design.",
    },
    "steel-cold-formed": {
        "name": "Cold-formed steel sections",
        "name_zh": "冷弯型钢",
        "description": "Thin-walled sections formed cold from sheet and strip: the effect of rounded corners "
        "and cold working on section properties and strength, geometric limits, and member design to "
        "EN 1993-1-3.",
    },
    "steel-stainless": {
        "name": "Stainless steel members",
        "name_zh": "不锈钢结构",
        "description": "Where stainless steel design differs from carbon steel: the non-linear stress-strain "
        "curve and its secant modulus for deflections, section classification and effective widths, and "
        "member buckling curves to EN 1993-1-4.",
    },
}

STEEL_SYMBOLS = {
    "λ̄": r"\bar{\lambda}",
    "h/t_w": r"h/t_w",
    "c/t": r"c/t",
    "b/t": r"b/t",
    "h/b": r"h/b",
    "λ̄_LT": r"\bar{\lambda}_{LT}",
    "λ̄_LT,0": r"\bar{\lambda}_{LT,0}",
    "a/h": r"a/h",
    "N'_Ex": r"N'_{Ex}",
    "M_2/M_1": r"M_2/M_1",
    "b/t_f": r"b/t_f",
    "D/t": r"D/t",
    "F_L/F_avg": r"F_L/F_{avg}",
    "M_CE/M_be": r"M_{CE}/M_{be}",
    "I_adj/I_b": r"I_{adj}/I_b",
    "t_p/t_w": r"t_p/t_w",
    "P_UF/P_ye": r"P_{UF}/P_{ye}",
    "f'_c": r"f'_c",
    "F_ny/F_nr": r"F_{ny}/F_{nr}",
    "A_n/A_g": r"A_n/A_g",
    "b/t_p": r"b/t_p",
    "E_s·I_s": r"E_s I_s",
    "ΔT_avg": r"\Delta T_{avg}",
    "ΔT_g": r"\Delta T_g",
    "φ·V_c": r"\phi V_c",
    "h_w/L_w": r"h_w/L_w",
    "L_cb/d": r"L_{cb}/d",
    "Σh": r"\Sigma h",
    "φ·P_n": r"\phi P_n",
    "P_n/Ω": r"P_n/\Omega",
    "φ·M_n": r"\phi M_n",
    "M_n/Ω": r"M_n/\Omega",
    "φ·T_n": r"\phi T_n",
    "T_n/Ω": r"T_n/\Omega",
    "φ·V_n": r"\phi V_n",
    "V_n/Ω": r"V_n/\Omega",
    "φ·R_n": r"\phi R_n",
    "φ·r_n": r"\phi r_n",
    "φ·R_g": r"\phi R_g",
    "φ·P_n2": r"\phi P_{n2}",
    "P_n2/Ω": r"P_{n2}/\Omega",
    "β_y,LT": r"\beta_{y,LT}",
    "β_LT": r"\beta_{LT}",
    "ΔT_1": r"\Delta T_{1}",
    "ΔT_2": r"\Delta T_{2}",
    "Δ_1": r"\Delta_{1}",
    "Δ_2": r"\Delta_{2}",
    "Δ_t": r"\Delta_{t}",
    "Δ_x": r"\Delta_{x}",
    "Δ_y": r"\Delta_{y}",
    "Δσ_I": r"\Delta \sigma_{I}",
    "Δσ_II": r"\Delta \sigma_{II}",
    "ΔF_n": r"\Delta F_{n}",
    "φ_cg": r"\varphi_{cg}",
    "φF": r"\varphi F",
    "ΣI": r"\sum I",
    "ΔF_TH": r"\Delta F_{TH}",
    "Δf_I": r"\Delta f_I",
    "Δf_II": r"\Delta f_{II}",
    "P_anc": r"P_{anc}",
    "k_φ": r"k_\phi",
    "k_φc": r"k_{\phi c}",
    "k_φfe": r"k_{\phi fe}",
    "k_φwe": r"k_{\phi we}",
    "k_φfg": r"k_{\phi fg}",
    "k_φwg": r"k_{\phi wg}",
    "EI_w": r"EI_w",
    "w/t_s": r"(w/t)_s",
    "w/t_u": r"(w/t)_u",
    "P_nbolt": r"P_{nbolt}",
    "φN_s": r"\phi N_{s}",
    "φN_cx": r"\phi N_{cx}",
    "φN_cy": r"\phi N_{cy}",
    "φM_sx": r"\phi M_{sx}",
    "φM_bx": r"\phi M_{bx}",
    "φM_sy": r"\phi M_{sy}",
    "φM_rx": r"\phi M_{rx}",
    "φM_ix": r"\phi M_{ix}",
    "φM_ox": r"\phi M_{ox}",
    "N*": r"N^*",
    "M_x*": r"M_x^*",
    "M_y*": r"M_y^*",
    "EXC_C": r"\mathrm{EXC}_C",
    "EXC_B": r"\mathrm{EXC}_B",
    "F_EXX": r"F_{EXX}",
    "p_0": r"p_0",
    "w_a": r"w_a",
    "B_max": r"B_{max}",
    "F_1": r"F_1",
    "F_2": r"F_2",
    "F_3": r"F_3",
    "a_1": r"a_1",
    "a_2": r"a_2",
    "a_3": r"a_3",
    "m": r"m",
    "s_m": r"s_m",
    "T_r": r"T_r",
    "s_min": r"s_{min}",
    "m_min": r"m_{min}",
    "m_r": r"m_r",
    "W_z": r"W_z",
    "m_m": r"m_m",
    "s_r": r"s_r",
    "F_y": r"F_y",
    "b/w": r"b/w",
    "w − b": r"w - b",
    "w/t": r"w/t",
    "w/t,lim": r"(w/t)_{lim}",
    "I_min": r"I_{min}",
    "b_e": r"b_e",
    "A_ef": r"A_{ef}",
    "A": r"A",
    "r_x": r"r_x",
    "r_y": r"r_y",
    "KL_x": r"KL_x",
    "Q": r"Q",
    "x_0": r"x_0",
    "J": r"J",
    "KL_t": r"KL_t",
    "F_a1": r"F_{a1}",
    "F_a2": r"F_{a2}",
    "KL/r": r"KL/r",
    "σ_TFO": r"\sigma_{TFO}",
    "S_xc": r"S_{xc}",
    "I_yc": r"I_{yc}",
    "S_e": r"S_e",
    "F_bL": r"F_{bL}",
    "N/t": r"N/t",
    "i": r"i",
    "f_bw": r"f_{bw}",
    "F_bw": r"F_{bw}",
    "U_c": r"U_c",
    "h/t,lim": r"(h/t)_{lim}",
    "F_bx": r"F_{bx}",
    "F_b1x": r"F_{b1x}",
    "C_mx": r"C_{mx}",
    "S_y": r"S_y",
    "F_b1y": r"F_{b1y}",
    "U_0": r"U_0",
    "f_a/F_a1": r"f_a/F_{a1}",
    "F_a0": r"F_{a0}",
    "f_bx": r"f_{bx}",
    "f_by": r"f_{by}",
    "F'_ex": r"F'_{ex}",
    "F'_ey": r"F'_{ey}",
    "h_l": r"h_l",
    "h_u": r"h_u",
    "r_l": r"r_l",
    "r_u": r"r_u",
    "M_L": r"M_L",
    "M_R": r"M_R",
    "V_L": r"V_L",
    "V_R": r"V_R",
    "M_l1": r"M_{l1}",
    "M_l2": r"M_{l2}",
    "M_r1": r"M_{r1}",
    "M_r2": r"M_{r2}",
    "M_u2": r"M_{u2}",
    "M_h,max": r"M_{h,max}",
    "M_s,max": r"M_{s,max}",
    "f_l": r"f_l",
    "C_f": r"C_f",
    "F_t": r"F_t",
    "d": r"d",
    "T_Rd": r"T_{Rd}",
    "h_g": r"h_g",
    "S_0": r"S_0",
    "S_Rd": r"S_{Rd}",
    "S_h": r"S_h",
    "k": r"k",
    "s": r"s",
    "I_e": r"I_e",
    "c_e": r"c_e",
    "V_y": r"V_y",
    "M_loc": r"M_{loc}",
    "f": r"f",
    "σ_f": r"\sigma_f",
    "σ_e": r"\sigma_e",
    "σ_x": r"\sigma_x",
    "σ_y": r"\sigma_y",
    "y_c": r"y_c",
    "L_n": r"L_n",
    "b": r"b",
    "c": r"c",
    "γ": r"\gamma",
    "I": r"I",
    "Z": r"Z",
    "w_o": r"w_o",
    "σ_a": r"\sigma_a",
    "f_b": r"f_b",
    "p": r"p",
    "h": r"h",
    "q": r"q",
    "r_max": r"r_{\max}",
    "γ_ov": r"\gamma_{ov}",
    "N_G": r"N_G",
    "N_E": r"N_E",
    "M_G": r"M_G",
    "M_E": r"M_E",
    "V_E": r"V_E",
    "R_fy": r"R_{fy}",
    "1.1γ_ovΩ": r"1.1\gamma_{ov}\Omega",
    "N_min": r"N_{\min}",
    "V_Ed": r"V_{Ed}",
    "V_Ed/V_pl": r"V_{Ed}/V_{pl}",
    "r_max/r_min": r"r_{\max}/r_{\min}",
    "k_M": r"k_M",
    "t": r"t",
    "p_y": r"p_y",
    "e_o": r"e_o",
    "v": r"v",
    "f_u": r"f_u",
    "KL_z": r"KL_z",
    "KL_y": r"KL_y",
    "P": r"P",
    "M_z": r"M_z",
    "c_1": r"c_1",
    "C_mz": r"C_{mz}",
    "C_my": r"C_{my}",
    "C_mLT": r"C_{mLT}",
    "U": r"U",
    "U_m": r"U_m",
    "U_v": r"U_v",
    "P_dz": r"P_{dz}",
    "P_dy": r"P_{dy}",
    "M_dz": r"M_{dz}",
    "M_dy": r"M_{dy}",
    "class": r"\text{class}",
    "f_cdz": r"f_{cd,z}",
    "f_cdy": r"f_{cd,y}",
    "f_bd": r"f_{bd}",
    "D": r"D",
    "L": r"L",
    "W": r"W",
    "E": r"E",
    "F": r"F",
    "T": r"T",
    "L_r": r"L_r",
    "W_2": r"W_2",
    "E_2": r"E_2",
    "F_a": r"F_a",
    "W_i": r"W_i",
    "Q_max": r"Q_{max}",
    "Q_min": r"Q_{min}",
    "N_1": r"N_1",
    "S_G1": r"S_{G1}",
    "S_G2": r"S_{G2}",
    "S_L": r"S_{L}",
    "S_R": r"S_{R}",
    "S_S": r"S_{S}",
    "S_W": r"S_{W}",
    "S_W2": r"S_{W2}",
    "S_T": r"S_{T}",
    "S_T2": r"S_{T2}",
    "S_Ad": r"S_{Ad}",
    "S_d1": r"S_{d1}",
    "S_d2": r"S_{d2}",
    "S_k1": r"S_{k1}",
    "S_k2": r"S_{k2}",
    "S_f1": r"S_{f1}",
    "S_f2": r"S_{f2}",
    "S_q1": r"S_{q1}",
    "S_q2": r"S_{q2}",
    "S_a1": r"S_{a1}",
    "S_a2": r"S_{a2}",
    "γ_L": r"\gamma_L",
    "G_2": r"G_2",
    "Q_i": r"Q_i",
    "Q_s": r"Q_s",
    "Q_w": r"Q_w",
    "Q_w2": r"Q_{w2}",
    "Q_t": r"Q_t",
    "Q_t2": r"Q_{t2}",
    "K_FI": r"K_{FI}",
    "γ_Gsup": r"\gamma_{G,sup}",
    "γ_Ginf": r"\gamma_{G,inf}",
    "A_d": r"A_d",
    "A_Ed": r"A_{Ed}",
    "E_max": r"E_{max}",
    "E_min": r"E_{min}",
    "E_a1": r"E_{a1}",
    "E_a2": r"E_{a2}",
    "E_e1": r"E_{e1}",
    "E_e2": r"E_{e2}",
    "E_c1": r"E_{c1}",
    "E_c2": r"E_{c2}",
    "E_f1": r"E_{f1}",
    "E_f2": r"E_{f2}",
    "E_q1": r"E_{q1}",
    "E_q2": r"E_{q2}",
    "L_c1": r"L_{c1}",
    "L_c2": r"L_{c2}",
    "L_f1": r"L_{f1}",
    "L_f2": r"L_{f2}",
    "L_1": r"L_1",
    "L_2": r"L_2",
    "X_1": r"X_1",
    "X_2": r"X_2",
    "t_l": r"t_l",
    "δ_r": r"\delta_r",
    "δ_t": r"\delta_t",
    "δ_o": r"\delta_o",
    "Δδ": r"\Delta\delta",
    "Δδ_1": r"\Delta\delta_1",
    "Δδ_2": r"\Delta\delta_2",
    "t_r": r"t_r",
    "I_x": r"I_x",
    "γ_0": r"\gamma_0",
    "U_3": r"U_3",
    "U_4": r"U_4",
    "U_5": r"U_5",
    "N_max": r"N_{max}",
    "N_up": r"N_{up}",
    "V_d": r"V_d",
    "M_d": r"M_d",
    "w_k": r"w_k",
    "f_02": r"f_{0.2}",
    "ρ_haz": r"\rho_{haz}",
    "A_haz": r"A_{haz}",
    "l_0x": r"l_{0x}",
    "l_0y": r"l_{0y}",
    "b_1/t": r"b_1/t",
    "l_y": r"l_y",
    "β_1": r"\beta_1",
    "β_2": r"\beta_2",
    "U_x": r"U_x",
    "λ_b": r"\lambda_b",
    "G_1": r"G_1",
    "B_s": r"B_s",
    "F_r": r"F_r",
    "h_t": r"h_t",
    "F_fix": r"F_{fix}",
    "W_t": r"W_t",
    "F_gk": r"F_{gk}",
    "k_j": r"k_j",
    "b_0/t": r"b_0/t",
    "N/Af": r"N/(Af)",
    "(b/t_f)_lim": r"(b/t_f)_{\lim}",
    "(h_0/t_w)_lim": r"(h_0/t_w)_{\lim}",
    "(b_0/t)_lim": r"(b_0/t)_{\lim}",
    "(D/t)_lim": r"(D/t)_{\lim}",
    "f_ak": r"f_{ak}",
    "f_a": r"f_a",
    "φ_l": r"\varphi_l",
    "φ_e": r"\varphi_e",
    "η_N": r"\eta_N",
    "η_V": r"\eta_V",
    "N_e": r"N_e",
    "N_0": r"N_0",
    "A_a": r"A_a",
    "A_c": r"A_c",
    "λ_cr": r"\lambda_{cr}",
    "φ_max": r"\varphi_{max}",
    "φ_mid": r"\varphi_{mid}",
    "M_lift": r"M_{lift}",
    "y_r": r"y_r",
    "δ_0": r"\delta_0",
    "e_l": r"e_l",
    "k_z": r"k_z",
    "u_k": r"u_k",
    "i_y/h": r"i_y/h",
    "i_z/b": r"i_z/b",
    "e_z": r"e_z",
    "e_y": r"e_y",
    "z_s": r"z_s",
    "z_c": r"z_c",
    "h_c,eff": r"h_{c,eff}",
    "δ_s,max": r"\delta_{s,max}",
    "g_d": r"g_d",
    "g_a": r"g_a",
    "q_c": r"q_c",
    "γ_Q": r"\gamma_Q",
    "w_G": r"w_G",
    "w_Q": r"w_Q",
    "w_Ed": r"w_{Ed}",
    "I_a": r"I_a",
    "M_Ed/M_Rd": r"M_{Ed}/M_{Rd}",
    "V_Ed/V_Rd": r"V_{Ed}/V_{Rd}",
    "ponding": r"\text{ponding}",
    "A_en": r"A_{en}",
    "W'_ey": r"W'_{ey}",
    "φ_ω": r"\varphi_\omega",
    "M_2/M_1,y": r"(M_2/M_1)_y",
    "B": r"B",
    "l": r"l",
    "I_y": r"I_y",
    "e_0": r"e_0",
    "i_x": r"i_x",
    "U_y": r"U_y",
    "λ_ω": r"\lambda_\omega",
    "e_x": r"e_x",
    "a²": r"a^2",
    "s²": r"s^2",
    "R'_y": r"R'_y",
    "R'": r"R'",
    "T''_dy": r"T''_{dy}",
    "T''_d": r"T''_d",
    "T'_d": r"T'_d",
    "F_i/V": r"F_i/V",
    "R_i": r"R_i",
    "λ_i": r"\lambda_i",
    "d_i": r"d_i",
    "ρ_i": r"\rho_i",
    "c_i": r"c_i",
    "T_d": r"T_d",
    "t_0": r"t_0",
    "T_m": r"T_m",
    "T_g": r"T_g",
    "ε_r": r"\varepsilon_r",
    "f_T": r"f_T",
    "E_sT": r"E_{sT}",
    "η_sT": r"\eta_{sT}",
    "χ_sT": r"\chi_{sT}",
    "σ_fi": r"\sigma_{fi}",
    "φ_T": r"\varphi_T",
    "φ_yT": r"\varphi_{yT}",
    "φ_bT": r"\varphi_{bT}",
    "φ_byT": r"\varphi_{byT}",
    "N'_ExT": r"N'_{ExT}",
    "N'_EyT": r"N'_{EyT}",
    "α_cy": r"\alpha_{cy}",
    "α_b": r"\alpha_b",
    "φ_by": r"\varphi_{by}",
    "W_nx": r"W_{nx}",
    "W_ny": r"W_{ny}",
    "A_n": r"A_n",
    "β_mx": r"\beta_{mx}",
    "β_my": r"\beta_{my}",
    "β_tx": r"\beta_{tx}",
    "β_ty": r"\beta_{ty}",
    "θ_2": r"\theta_2",
    "h_3": r"h_3",
    "b_3": r"b_3",
    "W_y1": r"W_{y1}",
    "W_x1": r"W_{x1}",
    "h_1": r"h_1",
    "η_RC": r"\eta_{RC}",
    "β_RC": r"\beta_{RC}",
    "q_0": r"q_0",
    "a_0": r"a_0",
    "Q_n": r"Q_n",
    "n_TK": r"n_{TK}",
    "N_KT": r"N_{KT}",
    "N_a": r"N_a",
    "N_3": r"N_3",
    "θ_3": r"\theta_3",
    "D_3": r"D_3",
    "N_2": r"N_2",
    "β_KT": r"\beta_{KT}",
    "N_pl": r"N_{pl}",
    "V_pl": r"V_{pl}",
    "N_tK": r"N_{tK}",
    "N_Xi·sinθ_i": r"N_{Xi} \sin\theta_i",
    "N_j": r"N_j",
    "N_ch": r"N_{ch}",
    "N_si": r"N_{si}",
    "M_iT": r"M_{iT}",
    "M_oT": r"M_{oT}",
    "M_siT": r"M_{siT}",
    "M_soT": r"M_{soT}",
    "k_r": r"k_r",
    "β_c": r"\beta_c",
    "ψ_d": r"\psi_d",
    "ψ_a": r"\psi_a",
    "Q_x": r"Q_x",
    "Q_y": r"Q_y",
    "Q_f": r"Q_f",
    "n_p": r"n_p",
    "τ_r": r"\tau_r",
    "D_i": r"D_i",
    "D_j": r"D_j",
    "θ_j": r"\theta_j",
    "M_i": r"M_i",
    "M_o": r"M_o",
    "N_0p": r"N_{0p}",
    "M_0p": r"M_{0p}",
    "t_p,req": r"t_{p,req}",
    "l_p,req": r"l_{p,req}",
    "β_p": r"\beta_p",
    "l_p": r"l_p",
    "W_1": r"W_1",
    "M": r"M",
    "A_j": r"A_j",
    "A_i": r"A_i",
    "f_yj": r"f_{yj}",
    "N_ov": r"N_{ov}",
    "b_ej": r"b_{ej}",
    "N*_u1": r"N^*_{u1}",
    "M_u1": r"M_{u1}",
    "N_uj": r"N_{uj}",
    "N_ui": r"N_{ui}",
    "N_face": r"N_{face}",
    "N_wall": r"N_{wall}",
    "N_int": r"N_{int}",
    "N_shear": r"N_{shear}",
    "N_eff": r"N_{eff}",
    "N_pun": r"N_{pun}",
    "b_ei": r"b_{ei}",
    "f_k": r"f_k",
    "N_gap": r"N_{gap}",
    "ψ_n": r"\psi_n",
    "b_i": r"b_i",
    "h_i": r"h_i",
    "t_i": r"t_i",
    "f_i": r"f_i",
    "f_yi": r"f_{yi}",
    "θ_i": r"\theta_i",
    "h_2": r"h_2",
    "N_i": r"N_i",
    "J_sx": r"J_{sx}",
    "I_sx": r"I_{sx}",
    "n_h": r"n_h",
    "σ_bcr,o": r"\sigma_{bcr,o}",
    "σ_ycr": r"\sigma_{ycr}",
    "σ_crp": r"\sigma_{crp}",
    "τ_crp": r"\tau_{crp}",
    "(a_x+a_y)/t": r"(a_x + a_y)/t",
    "a_y": r"a_y",
    "η_h": r"\eta_h",
    "γ_av": r"\gamma_{av}",
    "γ_x,lim": r"\gamma_{x,lim}",
    "γ_y,lim": r"\gamma_{y,lim}",
    "γ_x": r"\gamma_x",
    "η_j": r"\eta_j",
    "V_j": r"V_j",
    "N_ubr^j": r"N_{ubr}^j",
    "V_u^j": r"V_u^j",
    "M_u^j": r"M_u^j",
    "γ_Ff": r"\gamma_{Ff}",
    "Δσ_R": r"\Delta\sigma_R",
    "W_E,A": r"W_{E,A}",
    "W_E,B": r"W_{E,B}",
    "V_G": r"V_G",
    "λ_br": r"\lambda_{br}",
    "A_br1": r"A_{br1}",
    "A_br2": r"A_{br2}",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
    "V_P,F": r"V_{P,F}",
    "V_br,k": r"V_{br,k}",
    "N": r"N",
    "V": r"V",
    "η_red": r"\eta_{red}",
    "λ_n,br": r"\lambda_{n,br}",
    "Ω_min": r"\Omega_{min}",
    "Ω_0": r"\Omega_0",
    "β_e": r"\beta_e",
    "β_br": r"\beta_{br}",
    "β_i": r"\beta_i",
    "W_E": r"W_E",
    "M_GE": r"M_{GE}",
    "M_Ehk2": r"M_{Ehk2}",
    "M_Evk2": r"M_{Evk2}",
    "N'_br": r"N'_{br}",
    "N'_GE": r"N'_{GE}",
    "N'_Ehk2": r"N'_{Ehk2}",
    "N'_Evk2": r"N'_{Evk2}",
    "W_p,l": r"W_{p,l}",
    "V_lc": r"V_{lc}",
    "N_GE": r"N_{GE}",
    "N_Ehk2": r"N_{Ehk2}",
    "N_Evk2": r"N_{Evk2}",
    "V_GE": r"V_{GE}",
    "V_Ehk2": r"V_{Ehk2}",
    "V_Evk2": r"V_{Evk2}",
    "N_p,l": r"N_{p,l}",
    "k_τp": r"k_{\tau p}",
    "σ_bcr": r"\sigma_{bcr}",
    "σ_cr": r"\sigma_{cr}",
    "γ_σth": r"\gamma_{\sigma th}",
    "γ_τth": r"\gamma_{\tau th}",
    "β_σ": r"\beta_\sigma",
    "J_s": r"J_s",
    "n": r"n",
    "a_s": r"a_s",
    "h_s": r"h_s",
    "τ_k": r"\tau_k",
    "σ_G": r"\sigma_G",
    "ΣA_i": r"\Sigma A_i",
    "σ_b": r"\sigma_b",
    "a_x": r"a_x",
    "I_sy": r"I_{sy}",
    "τ_Rd": r"\tau_{Rd}",
    "q_s": r"q_s",
    "N_st": r"N_{st}",
    "φ_s": r"\varphi_s",
    "φ_sp": r"\varphi_{sp}",
    "λ_s": r"\lambda_s",
    "τ_cr0": r"\tau_{cr0}",
    "k_ss0": r"k_{ss0}",
    "φ_σ": r"\varphi_\sigma",
    "k_σ0": r"k_{\sigma 0}",
    "φ_bs": r"\varphi_{bs}",
    "k_b0": r"k_{b0}",
    "W_b": r"W_b",
    "l_n": r"l_n",
    "V_Gb": r"V_{Gb}",
    "M_u,sp": r"M_{u,sp}",
    "V_u,sp": r"V_{u,sp}",
    "M_u,req": r"M_{u,req}",
    "V_u,req": r"V_{u,req}",
    "M_j": r"M_j",
    "M_pc": r"M_{pc}",
    "H": r"H",
    "a_D": r"a_D",
    "a_L": r"a_L",
    "T_1": r"T_1",
    "μ_z": r"\mu_z",
    "w_0": r"w_0",
    "v_n": r"v_n",
    "v_cr": r"v_{cr}",
    "λ": r"\lambda",
    "A_br": r"A_{br}",
    "F_h": r"F_h",
    "A_1": r"A_1",
    "N_ysc": r"N_{ysc}",
    "N_ymax": r"N_{ymax}",
    "N_c,req": r"N_{c,req}",
    "ζ": r"\zeta",
    "N_cm": r"N_{cm}",
    "I_1": r"I_1",
    "I_2": r"I_2",
    "I_c": r"I_c",
    "E_c": r"E_c",
    "ρ_s": r"\rho_s",
    "K": r"K",
    "w": r"w",
    "γ_RE": r"\gamma_{RE}",
    "R_E": r"R_E",
    "R": r"R",
    "S": r"S",
    "f_yc": r"f_{yc}",
    "W_pc,l": r"W_{pc,l}",
    "N_l": r"N_l",
    "A_c,l": r"A_{c,l}",
    "W_pc,u": r"W_{pc,u}",
    "N_u": r"N_u",
    "A_c,u": r"A_{c,u}",
    "ΣW_pb": r"\Sigma W_{pb}",
    "ΣV_pb·s": r"\Sigma V_{pb} s",
    "h_b1": r"h_{b1}",
    "M_pb1": r"M_{pb1}",
    "M_pb2": r"M_{pb2}",
    "M_b1": r"M_{b1}",
    "M_b2": r"M_{b2}",
    "f_yv": r"f_{yv}",
    "ψ": r"\psi",
    "V_p": r"V_p",
    "f_ay": r"f_{ay}",
    "V_Rd": r"V_{Rd}",
    "V_l": r"V_l",
    "M_lp": r"M_{lp}",
    "f_v": r"f_v",
    "f_h": r"f_h",
    "f_t": r"f_t",
    "a_v": r"a_v",
    "a_h": r"a_h",
    "a_v,max": r"a_{v,max}",
    "a_h,max": r"a_{h,max}",
    "nP_s": r"nP_s",
    "p_s": r"p_s",
    "0.4N": r"0.4N",
    "V_key,GB": r"V_{key,GB}",
    "V_key,EN": r"V_{key,EN}",
    "F_vb,Rd": r"F_{vb,Rd}",
    "F_1,vb,Rd": r"F_{1,vb,Rd}",
    "F_2,vb,Rd": r"F_{2,vb,Rd}",
    "α_bc": r"\alpha_{bc}",
    "C_f,d": r"C_{f,d}",
    "c_f": r"c_f",
    "c_w": r"c_w",
    "c/t_f": r"c/t_f",
    "c/t_w": r"c/t_w",
    "f_y,grade": r"f_{y,grade}",
    "φ_cP_n": r"\phi_c P_n",
    "F_cr/F_y": r"F_{cr}/F_y",
    "λ_n": r"\lambda_n",
    "M̄_x": r"\bar{M}_x",
    "M̄_y": r"\bar{M}_y",
    "P̄_c": r"\bar{P}_c",
    "P_cy": r"P_{cy}",
    "r_79": r"r_{79}",
    "r_80": r"r_{80}",
    "r_81": r"r_{81}",
    "r_s": r"r_s",
    "β_x": r"\beta_x",
    "β_y": r"\beta_y",
    "M_cx": r"M_{cx}",
    "M_cy": r"M_{cy}",
    "L_LT": r"L_{LT}",
    "ΔL_E": r"\Delta L_E",
    "L_E/L_LT": r"L_E/L_{LT}",
    "L_E,1": r"L_{E,1}",
    "L_E,2": r"L_{E,2}",
    "M_tip": r"M_{tip}",
    "p_y'": r"p_y'",
    "λ_LT": r"\lambda_{LT}",
    "m_LT": r"m_{LT}",
    "β_w": r"\beta_w",
    "λ_w": r"\lambda_w",
    "F_c": r"F_c",
    "F_v": r"F_v",
    "φAf": r"\varphi A f",
    "λ/ε_k": r"\lambda/\varepsilon_k",
    "N_t^b": r"N_t^b",
    "f_t^w": r"f_t^w",
    "f_v^w": r"f_v^w",
    "N_max/N_t^b": r"N_{max}/N_t^b",
    "σ_f,h": r"\sigma_{f,h}",
    "Σy²": r"\Sigma y^2",
    "i_y0": r"i_{y0}",
    "h_p": r"h_p",
    "h_d": r"h_d",
    "H_lim": r"H_{lim}",
    "B_lim": r"B_{lim}",
    "Δb": r"\Delta b",
    "m_lim": r"m_{lim}",
    "Δ_L": r"\Delta_L",
    "Δ_S/W": r"\Delta_{S/W}",
    "Δ_D": r"\Delta_D",
    "Δ_D+L": r"\Delta_{D+L}",
    "l/n_L": r"l/n_L",
    "l/n_S/W": r"l/n_{S/W}",
    "l/n_D+L": r"l/n_{D+L}",
    "Δ_L/lim": r"\Delta_L/\text{lim}",
    "Δ_S/W/lim": r"\Delta_{S/W}/\text{lim}",
    "Δ_D+L/lim": r"\Delta_{D+L}/\text{lim}",
    "A_e": r"A_e",
    "G_e": r"G_e",
    "ψ_cQ": r"\psi_c Q",
    "ψ_fQ": r"\psi_f Q",
    "ψ_qQ": r"\psi_q Q",
    "A − A_e": r"A - A_e",
    "Q_op": r"Q_{op}",
    "μG_e": r"\mu G_e",
    "W_p": r"W_p",
    "W_r": r"W_r",
    "M_m": r"M_m",
    "σ_p": r"\sigma_p",
    "σ_r": r"\sigma_r",
    "σ_p/f": r"\sigma_p/f",
    "σ_r/f": r"\sigma_r/f",
    "h_m": r"h_m",
    "P_m": r"P_m",
    "h_m,mid": r"h_{m,mid}",
    "d_L": r"d_L",
    "M/M_c": r"M/M_c",
    "M_q": r"M_q",
    "M_P": r"M_P",
    "n_fail": r"n_{fail}",
    "c_b": r"c_b",
    "c_s": r"c_s",
    "c_c": r"c_c",
    "PFAS": r"\text{PFAS}",
    "n_rest": r"n_{rest}",
    "P_max": r"P_{max}",
    "P_min": r"P_{min}",
    "μP_max": r"\mu P_{max}",
    "βP_max": r"\beta P_{max}",
    "βP_min": r"\beta P_{min}",
    "μ": r"\mu",
    "ψ_f": r"\psi_f",
    "ψ_q": r"\psi_q",
    "T_w": r"T_w",
    "T/2": r"T/2",
    "F_L": r"F_L",
    "Q (t)": r"Q\ (\text{t})",
    "g (t)": r"g\ (\text{t})",
    "n_b": r"n_b",
    "σ_eq/f": r"\sigma_{eq}/f",
    "φ": r"\varphi",
    "τ": r"\tau",
    "C = T": r"C = T",
    "F_col": r"F_{col}",
    "v_w": r"v_w",
    "L_w": r"L_w",
    "V_w": r"V_w",
    "N_w": r"N_w",
    "M_w,d": r"M_{w,d}",
    "M_f": r"M_f",
    "M_w": r"M_w",
    "I_f/I": r"I_f/I",
    "I_f": r"I_f",
    "b_f": r"b_f",
    "v_crit": r"v_{crit}",
    "y_F,max": r"y_{F,max}",
    "Sc": r"Sc",
    "Re": r"Re",
    "v_crit/v_m": r"v_{crit}/v_m",
    "c_lat,0": r"c_{lat,0}",
    "c_lat": r"c_{lat}",
    "L_j/b": r"L_j/b",
    "K_w": r"K_w",
    "y_F/b": r"y_F/b",
    "N_E.10": r"N_{E.10}",
    "m_e": r"m_e",
    "δ_s": r"\delta_s",
    "v_m": r"v_m",
    "ε_0": r"\varepsilon_0",
    "ℓ": r"\ell",
    "P_f,t": r"P_{f,t}",
    "P_f,c": r"P_{f,c}",
    "d_m": r"d_m",
    "M/d_m": r"M/d_m",
    "H_c": r"H_c",
    "V_c": r"V_c",
    "H_b": r"H_b",
    "V_b": r"V_b",
    "M_b": r"M_b",
    "ᾱ": r"\bar\alpha",
    "θ": r"\theta",
    "ΣH": r"\Sigma H",
    "ΣV": r"\Sigma V",
    "f_n": r"f_n",
    "f_j": r"f_j",
    "f_g": r"f_g",
    "Δ_j": r"\Delta_j",
    "Δ_g": r"\Delta_g",
    "Δ_j + Δ_g": r"\Delta_j + \Delta_g",
    "L_j": r"L_j",
    "L_g": r"L_g",
    "w_j": r"w_j",
    "w_g": r"w_g",
    "I_j": r"I_j",
    "ρ_el": r"\rho_{el}",
    "ρ_B": r"\rho_B",
    "χ_w": r"\chi_w",
    "ρ_GB": r"\rho_{GB}",
    "V_cr": r"V_{cr}",
    "V_B": r"V_B",
    "V_bw": r"V_{bw}",
    "V_u": r"V_u",
    "max/min": r"\max/\min",
    "τ_cr": r"\tau_{cr}",
    "C_v2": r"C_{v2}",
    "η": r"\eta",
    "σ": r"\sigma",
    "w/w_lim": r"w/w_{lim}",
    "α": r"\alpha",
    "β": r"\beta",
    "a/δ_lim": r"a/\delta_{lim}",
    "α_cr": r"\alpha_{cr}",
    "M_max": r"M_{max}",
    "M_cr,0": r"M_{cr,0}",
    "C_1,eq": r"C_{1,eq}",
    "M_A": r"M_A",
    "M_B": r"M_B",
    "z_q": r"z_q",
    "z_P": r"z_P",
    "I_z": r"I_z",
    "M_a": r"M_a",
    "V_a": r"V_a",
    "η_a": r"\eta_a",
    "M_Rd,lap": r"M_{Rd,lap}",
    "M_Rd,span": r"M_{Rd,span}",
    "w_ser": r"w_{ser}",
    "σ/f": r"\sigma/f",
    "q_f": r"q_f",
    "q_δ": r"q_\delta",
    "1000/s": r"1000/s",
    "γM": r"\gamma_M",
    "R_k": r"R_k",
    "R_d": r"R_d",
    "1/γM": r"1/\gamma_M",
    "M_span": r"M_{span}",
    "M_sup": r"M_{sup}",
    "R_end": r"R_{end}",
    "R_int": r"R_{int}",
    "η_span": r"\eta_{span}",
    "η_sup": r"\eta_{sup}",
    "η_end": r"\eta_{end}",
    "η_int": r"\eta_{int}",
    "η_MF": r"\eta_{MF}",
    "q_Ed": r"q_{Ed}",
    "q_ser": r"q_{ser}",
    "M_c,Rd,span": r"M_{c,Rd,span}",
    "M_c,Rd,sup": r"M_{c,Rd,sup}",
    "R_w,Rd,end": r"R_{w,Rd,end}",
    "R_w,Rd,int": r"R_{w,Rd,int}",
    "L/δ_lim": r"L/\delta_{lim}",
    "w_tot": r"w_{tot}",
    "w_max": r"w_{max}",
    "w_fin": r"w_{fin}",
    "w_1": r"w_1",
    "w_2": r"w_2",
    "w_3": r"w_3",
    "w_c": r"w_c",
    "L/w_max": r"L/w_{max}",
    "L/w_3": r"L/w_3",
    "η_max": r"\eta_{max}",
    "η_3": r"\eta_3",
    "η_fin": r"\eta_{fin}",
    "u/H": r"u/H",
    "η_u": r"\eta_u",
    "u_i/H_i": r"u_i/H_i",
    "η_ui": r"\eta_{ui}",
    "L/w_max,lim": r"L/w_{max,lim}",
    "L/w_3,lim": r"L/w_{3,lim}",
    "L/w_fin,lim": r"L/w_{fin,lim}",
    "H/u_lim": r"H/u_{lim}",
    "H_i/u_i,lim": r"H_i/u_{i,lim}",
    "u_i": r"u_i",
    "H_i": r"H_i",
    "F_uk": r"F_{uk}",
    "F_k": r"F_k",
    "F_Ed/F_Rd": r"F_{Ed}/F_{Rd}",
    "γR": r"\gamma_R",
    "A_m": r"A_m",
    "g_k": r"g_k",
    "σ_uk": r"\sigma_{uk}",
    "f_lim": r"f_{lim}",
    "σ/f_lim": r"\sigma/f_{lim}",
    "F_k,ser": r"F_{k,ser}",
    "f_uk": r"f_{uk}",
    "R_r": r"R_r",
    "E_t": r"E_t",
    "E_t/E": r"E_t/E",
    "E_s": r"E_s",
    "σ_2": r"\sigma_2",
    "ζ_min": r"\zeta_{min}",
    "f_s": r"f_s",
    "f/f_s": r"f/f_s",
    "f/(2·f_s)": r"f/(2f_s)",
    "a_lim": r"a_{lim}",
    "a/a_lim": r"a/a_{lim}",
    "C_p": r"C_p",
    "C_s": r"C_s",
    "C_p + 0.9C_s": r"C_p + 0.9C_s",
    "I_d": r"I_d",
    "I_d,min": r"I_{d,min}",
    "I_s": r"I_s",
    "U_p": r"U_p",
    "U_s": r"U_s",
    "Δ_w/Δ_o": r"\Delta_w/\Delta_o",
    "δ_w/δ_o": r"\delta_w/\delta_o",
    "α_pα_s": r"\alpha_p\alpha_s",
    "f_o,p": r"f_{o,p}",
    "f_o,s": r"f_{o,s}",
    "F_b,Rd": r"F_{b,Rd}",
    "F_v,Rd": r"F_{v,Rd}",
    "F_v,Rk": r"F_{v,Rk}",
    "F_v,Ed": r"F_{v,Ed}",
    "F_t,Ed": r"F_{t,Ed}",
    "F_t,Rd": r"F_{t,Rd}",
    "F_p,Rd": r"F_{p,Rd}",
    "F_o,Rd": r"F_{o,Rd}",
    "F_Rd": r"F_{Rd}",
    "F_b,Rd,max": r"F_{b,Rd,max}",
    "β_Lf": r"\beta_{Lf}",
    "n_f": r"n_f",
    "γ_M2": r"\gamma_{M2}",
    "d_w": r"d_w",
    "t_sup": r"t_{sup}",
    "f_u,sup": r"f_{u,sup}",
    "e_1": r"e_1",
    "e_2": r"e_2",
    "p_1": r"p_1",
    "p_2": r"p_2",
    "k_pos": r"k_{pos}",
    "c_o": r"c_o",
    "η_t": r"\eta_t",
    "σ_ω": r"\sigma_\omega",
    "φ_b,0": r"\varphi_{b,0}",
    "δ_lim": r"\delta_{lim}",
    "δ_h": r"\delta_h",
    "δ_v": r"\delta_v",
    "δ_h,lim": r"\delta_{h,lim}",
    "δ_v,lim": r"\delta_{v,lim}",
    "τ_x": r"\tau_x",
    "τ_y": r"\tau_y",
    "V_xmax": r"V_{x,max}",
    "V_ymax": r"V_{y,max}",
    "b_0": r"b_0",
    "h_0": r"h_0",
    "q_k,x": r"q_{k,x}",
    "q_k,y": r"q_{k,y}",
    "L_v": r"L_v",
    "L_lim": r"L_{lim}",
    "L/L_lim": r"L/L_{lim}",
    "d_b": r"d_b",
    "d_b,lim": r"d_{b,lim}",
    "ΔL/2": r"\Delta L/2",
    "ΔT": r"\Delta T",
    "σ_max": r"\sigma_{max}",
    "σ_min": r"\sigma_{min}",
    "σ_1": r"\sigma_1",
    "ψ_c": r"\psi_c",
    "b_e1": r"b_{e1}",
    "b_e2": r"b_{e2}",
    "b_c − b_e": r"b_c - b_e",
    "b_e/t": r"b_e/t",
    "(a/t)_min": r"(a/t)_{min}",
    "a/t": r"a/t",
    "k_1": r"k_1",
    "f'": r"f'",
    "f'/f": r"f'/f",
    "l'": r"l'",
    "Σθ": r"\Sigma\theta",
    "W_ω": r"W_\omega",
    "W_ex": r"W_{ex}",
    "W_enx": r"W_{enx}",
    "W_ey": r"W_{ey}",
    "W_eny": r"W_{eny}",
    "e_a": r"e_a",
    "φ_bx": r"\varphi_{bx}",
    "φ_bx,0": r"\varphi_{bx,0}",
    "σ_st": r"\sigma_{st}",
    "η_σ": r"\eta_\sigma",
    "η_st": r"\eta_{st}",
    "η_τ": r"\eta_\tau",
    "ξ_1": r"\xi_1",
    "ξ_2": r"\xi_2",
    "l_0": r"l_0",
    "r_z": r"r_z",
    "y_o": r"y_o",
    "F_ex": r"F_{ex}",
    "F_ey": r"F_{ey}",
    "F_ez": r"F_{ez}",
    "P_n": r"P_n",
    "L_cx": r"L_{cx}",
    "L_cy": r"L_{cy}",
    "I_p": r"I_p",
    "g_p": r"g_p",
    "γ_c": r"\gamma_c",
    "h_eq": r"h_{eq}",
    "f_sd": r"f_{sd}",
    "b_r": r"b_r",
    "n_0": r"n_0",
    "n_L,P": r"n_{L,P}",
    "n_L,S": r"n_{L,S}",
    "n_L,I": r"n_{L,I}",
    "I_0": r"I_0",
    "I_L,P": r"I_{L,P}",
    "I_L,S": r"I_{L,S}",
    "z̄_0": r"\bar{z}_0",
    "z̄_P": r"\bar{z}_P",
    "N_cs": r"N_{cs}",
    "M_cs": r"M_{cs}",
    "δ_cs": r"\delta_{cs}",
    "δ_P": r"\delta_P",
    "δ_Q": r"\delta_Q",
    "φ_t": r"\varphi_t",
    "ε_cs": r"\varepsilon_{cs}",
    "E_cm": r"E_{cm}",
    "V_l,Rd": r"V_{l,Rd}",
    "N_cf": r"N_{cf}",
    "N_c": r"N_c",
    "x_pl": r"x_{pl}",
    "M_pr": r"M_{pr}",
    "M_pa": r"M_{pa}",
    "A_pe": r"A_{pe}",
    "f_yp,d": r"f_{yp,d}",
    "τ_u,Rd": r"\tau_{u,Rd}",
    "γ_Vs": r"\gamma_{Vs}",
    "L_x": r"L_x",
    "R_Ed": r"R_{Ed}",
    "e_p": r"e_p",
    "b_m": r"b_m",
    "b_em": r"b_{em}",
    "b_ev": r"b_{ev}",
    "h_p/h": r"h_p/h",
    "A_s,min": r"A_{s,min}",
    "L_p": r"L_p",
    "h_f": r"h_f",
    "Q_k": r"Q_k",
    "q_k": r"q_k",
    "S_j,ini": r"S_{j,ini}",
    "S_rigid": r"S_{rigid}",
    "S_pin": r"S_{pin}",
    "K_b/K_c": r"K_b/K_c",
    "λ̄0": r"\bar{\lambda}_0",
    "l_eff,c": r"l_{eff,c}",
    "L_b*": r"L_b^*",
    "k_13": r"k_{13}",
    "k_15": r"k_{15}",
    "k_16": r"k_{16}",
    "k_T": r"k_T",
    "e_k": r"e_k",
    "S_j": r"S_j",
    "z_T": r"z_T",
    "z_C": r"z_C",
    "t_g": r"t_g",
    "h_n": r"h_n",
    "V_n,s": r"V_{n,s}",
    "V_n,rc": r"V_{n,rc}",
    "V_n,sr": r"V_{n,sr}",
    "V_avail": r"V_{avail}",
    "V_r/V_avail": r"V_r/V_{avail}",
    "M_z,Ed": r"M_{z,Ed}",
    "B_Ed": r"B_{Ed}",
    "N_f": r"N_f",
    "k_α": r"k_\alpha",
    "k_zw": r"k_{zw}",
    "k_w": r"k_w",
    "Δσ_C": r"\Delta\sigma_C",
    "Δσ_D": r"\Delta\sigma_D",
    "Δσ_L": r"\Delta\sigma_L",
    "γ_Mf": r"\gamma_{Mf}",
    "N_R": r"N_R",
    "F_max": r"F_{max}",
    "F_min": r"F_{min}",
    "A_net": r"A_{net}",
    "F_f,Rd": r"F_{f,Rd}",
    "σ_f,Ed": r"\sigma_{f,Ed}",
    "x_e": r"x_e",
    "F_z,Ed": r"F_{z,Ed}",
    "σ_oz,Ed": r"\sigma_{oz,Ed}",
    "τ_oxz,Ed": r"\tau_{oxz,Ed}",
    "σ_oz(z)": r"\sigma_{oz}(z)",
    "σ_T,Ed": r"\sigma_{T,Ed}",
    "T_Ed": r"T_{Ed}",
    "I_f,eff": r"I_{f,eff}",
    "σ_ox0": r"\sigma_{ox,0}",
    "σ_ox1": r"\sigma_{ox,1}",
    "σ_ox2": r"\sigma_{ox,2}",
    "σ_oy0": r"\sigma_{oy,0}",
    "σ_oy1": r"\sigma_{oy,1}",
    "σ_oy,end": r"\sigma_{oy,end}",
    "λ_σ": r"\lambda_\sigma",
    "λ_τ": r"\lambda_\tau",
    "φ_fat": r"\varphi_{fat}",
    "Q_e,σ": r"Q_{e,\sigma}",
    "Q_e,τ": r"Q_{e,\tau}",
    "λ_dup,σ": r"\lambda_{dup,\sigma}",
    "λ_dup,τ": r"\lambda_{dup,\tau}",
    "L_cr,y": r"L_{cr,y}",
    "L_cr,z": r"L_{cr,z}",
    "λ_eff,v": r"\lambda_{eff,v}",
    "λ_eff,y": r"\lambda_{eff,y}",
    "λ_eff,z": r"\lambda_{eff,z}",
    "ΔN_0": r"\Delta N_0",
    "M_e": r"M_e",
    "λ_n,b": r"\lambda_{n,b}",
    "N_E2": r"N_{E2}",
    "V_pb": r"V_{pb}",
    "f_vy": r"f_{vy}",
    "f_ce": r"f_{ce}",
    "σ_ce": r"\sigma_{ce}",
    "A_ce": r"A_{ce}",
    "Y_ENA": r"Y_{ENA}",
    "I_LB": r"I_{LB}",
    "I_equiv": r"I_{equiv}",
    "S_eff": r"S_{eff}",
    "ΣQ_n": r"\Sigma Q_n",
    "[v_T]": r"[v_T]",
    "[v_Q]": r"[v_Q]",
    "F_TH": r"F_{TH}",
    "l_w": r"l_w",
    "L_conn": r"L_{conn}",
    "σ_eq": r"\sigma_{eq}",
    "β_f": r"\beta_f",
    "W_p,r": r"W_{p,r}",
    "M_p,r": r"M_{p,r}",
    "M_end": r"M_{end}",
    "S_min": r"S_{min}",
    "F_cr": r"F_{cr}",
    "F_n": r"F_n",
    "t_dp": r"t_{dp}",
    "R_n,col": r"R_{n,col}",
    "R_n,dp": r"R_{n,dp}",
    "f_yf": r"f_{yf}",
    "f_yw": r"f_{yw}",
    "φ_h": r"\phi_h",
    "l_a": r"l_a",
    "β_V": r"\beta_V",
    "κ_a,s": r"\kappa_{a,s}",
    "E_s,ser": r"E_{s,ser}",
    "E_s,1": r"E_{s,1}",
    "E_s,2": r"E_{s,2}",
    "λ̄_p": r"\bar{\lambda}_p",
    "χ_LT": r"\chi_{LT}",
    "α_LT": r"\alpha_{LT}",
    "M_cr": r"M_{cr}",
    "N_cr,T": r"N_{cr,T}",
    "N_cr,TF": r"N_{cr,TF}",
    "N_cr,T/TF": r"N_{cr,T/TF}",
    "N_cr,y": r"N_{cr,y}",
    "N_cr,z": r"N_{cr,z}",
    "λ̄_T": r"\bar{\lambda}_T",
    "N_Ed": r"N_{Ed}",
    "I_t": r"I_t",
    "y_0": r"y_0",
    "z_0": r"z_0",
    "i_0": r"i_0",
    "l_T": r"l_T",
    "F_n,Rd": r"F_{n,Rd}",
    "W_el": r"W_{el}",
    "W_eff": r"W_{eff}",
    "W_pl": r"W_{pl}",
    "λ̄_e": r"\bar{\lambda}_e",
    "λ̄_e0": r"\bar{\lambda}_{e0}",
    "λ̄_w": r"\bar{\lambda}_w",
    "f_bv": r"f_{bv}",
    "k_τ": r"k_\tau",
    "ΣI_s": r"\Sigma I_s",
    "σ_tot,Ed": r"\sigma_{tot,Ed}",
    "τ_tot,Ed": r"\tau_{tot,Ed}",
    "N_t,Rd": r"N_{t,Rd}",
    "V_b,Rd": r"V_{b,Rd}",
    "R_w,Rd": r"R_{w,Rd}",
    "M_Ed": r"M_{Ed}",
    "f_yb": r"f_{yb}",
    "f_ya": r"f_{ya}",
    "A_g,sh": r"A_{g,sh}",
    "I_g,sh": r"I_{g,sh}",
    "I_w,sh": r"I_{w,sh}",
    "Σb_p": r"\Sigma b_p",
    "b_p,min": r"b_{p,min}",
    "r_m": r"r_m",
    "g_r": r"g_r",
    "δ": r"\delta",
    "I_g": r"I_g",
    "c/b": r"c/b",
    "d/b": r"d/b",
    "λ_r,c": r"\lambda_{r,c}",
    "λ_r": r"\lambda_r",
    "(D/t)_F8": r"(D/t)_{F8}",
    "P_c": r"P_c",
    "P_p": r"P_p",
    "t_min": r"t_{min}",
    "f_p": r"f_p",
    "f'c": r"f'_c",
    "A_2": r"A_2",
    "R_n": r"R_n",
    "φR_n": r"\phi R_n",
    "R_n/Ω": r"R_n/\Omega",
    "Ω_cal": r"\Omega_{cal}",
    "Ω": r"\Omega",
    "R_u": r"R_u",
    "R_a": r"R_a",
    "L/D": r"L/D",
    "L/r": r"L/r",
    "(L/r)_max": r"(L/r)_{max}",
    "r_min": r"r_{min}",
    "L_max": r"L_{max}",
    "L_b,max": r"L_{b,max}",
    "M_n,req": r"M_{n,req}",
    "b/h": r"b/h",
    "λ_x": r"\lambda_x",
    "λ_y": r"\lambda_y",
    "class_x": r"\text{class}_x",
    "class_y": r"\text{class}_y",
    "φ_x": r"\varphi_x",
    "φ_y": r"\varphi_y",
    "l_1": r"l_1",
    "W_x": r"W_x",
    "M_x": r"M_x",
    "M_y": r"M_y",
    "φ_b": r"\varphi_b",
    "φ_b,el": r"\varphi_{b,el}",
    "β_b": r"\beta_b",
    "γ_y": r"\gamma_y",
    "η_x": r"\eta_x",
    "η_y": r"\eta_y",
    "A_p/V": r"A_p/V",
    "d_p": r"d_p",
    "c_p": r"c_p",
    "ρ_p": r"\rho_p",
    "φ_0": r"\varphi_0",
    "λ_p(A_p/V)/d_p": r"\lambda_p (A_p/V)/d_p",
    "t_fi,requ": r"t_{fi,requ}",
    "q_f,d": r"q_{f,d}",
    "α_v": r"\alpha_v",
    "α_h": r"\alpha_h",
    "A_t/A_f": r"A_t/A_f",
    "A_f": r"A_f",
    "t_fi,d": r"t_{fi,d}",
    "t_e,d": r"t_{e,d}",
    "t_e,d/t_fi,d": r"t_{e,d}/t_{fi,d}",
    "k_b": r"k_b",
    "w_f": r"w_f",
    "k_c": r"k_c",
    "b_v": r"b_v",
    "θ_g": r"\theta_g",
    "θ_m": r"\theta_m",
    "α_c": r"\alpha_c",
    "h_net": r"h_{net}",
    "h_net,c": r"h_{net,c}",
    "h_net,r": r"h_{net,r}",
    "ε_m": r"\varepsilon_m",
    "Φ": r"\Phi",
    "q_t,d": r"q_{t,d}",
    "Γ": r"\Gamma",
    "θ_max": r"\theta_{max}",
    "Δl/l": r"\Delta l/l",
    "c_a": r"c_a",
    "λ_a": r"\lambda_a",
    "Δl": r"\Delta l",
    "ρ_a": r"\rho_a",
    "ρ_a·c_a": r"\rho_a c_a",
    "Δt": r"\Delta t",
    "θ_a,0": r"\theta_{a,0}",
    "t_cr": r"t_{cr}",
    "θ_a,max": r"\theta_{a,max}",
    "k_sh·A_m/V": r"k_{sh} A_m/V",
    "A_m/V": r"A_m/V",
    "k_sh": r"k_{sh}",
    "[A_m/V]_b": r"[A_m/V]_b",
    "t_w": r"t_w",
    "t_f": r"t_f",
    "f_y": r"f_y",
    "l_fi,y": r"l_{fi,y}",
    "l_fi,z": r"l_{fi,z}",
    "i_y": r"i_y",
    "i_z": r"i_z",
    "W_y": r"W_y",
    "κ_2 case": r"\kappa_2\ \text{case}",
    "θ_a,com": r"\theta_{a,com}",
    "γ_M,fi": r"\gamma_{M,fi}",
    "N_fi,Ed": r"N_{fi,Ed}",
    "M_fi,Ed": r"M_{fi,Ed}",
    "N_fi,Rd": r"N_{fi,Rd}",
    "M_fi,Rd": r"M_{fi,Rd}",
    "k_y,θ": r"k_{y,\theta}",
    "k_E,θ": r"k_{E,\theta}",
    "M_Rd": r"M_{Rd}",
    "κ_1κ_2": r"\kappa_1\kappa_2",
    "λ̄_θ,y": r"\bar{\lambda}_{\theta,y}",
    "λ̄_θ,z": r"\bar{\lambda}_{\theta,z}",
    "χ_y,fi": r"\chi_{y,fi}",
    "χ_z,fi": r"\chi_{z,fi}",
    "χ_fi": r"\chi_{fi}",
    "λ̄_LT,θ,com": r"\bar{\lambda}_{LT,\theta,com}",
    "χ_LT,fi": r"\chi_{LT,fi}",
    "A_g": r"A_g",
    "Z_x": r"Z_x",
    "S_x": r"S_x",
    "L_b": r"L_b",
    "r_ts": r"r_{ts}",
    "h_o": r"h_o",
    "C_b": r"C_b",
    "P_u": r"P_u",
    "M_u": r"M_u",
    "φP_n(T)": r"\phi P_n(T)",
    "P_n(T)": r"P_n(T)",
    "φM_n(T)": r"\phi M_n(T)",
    "M_n(T)": r"M_n(T)",
    "F_e(T)": r"F_e(T)",
    "F_cr(T)": r"F_{cr}(T)",
    "M_p(T)": r"M_p(T)",
    "M_r(T)": r"M_r(T)",
    "L_r(T)": r"L_r(T)",
    "c_x": r"c_x",
    "k_y": r"k_y",
    "k_p": r"k_p",
    "k_E": r"k_E",
    "F_y(T)": r"F_y(T)",
    "F_p(T)": r"F_p(T)",
    "E(T)": r"E(T)",
    "θ_a,cr": r"\theta_{a,cr}",
    "μ_0": r"\mu_0",
    "E_fi,d": r"E_{fi,d}",
    "R_fi,d,0": r"R_{fi,d,0}",
    "η_fi": r"\eta_{fi}",
    "θ_a": r"\theta_a",
    "Δθ": r"\Delta\theta",
    "G_k": r"G_k",
    "Q_k,1": r"Q_{k,1}",
    "ψ_fi": r"\psi_{fi}",
    "γ_G": r"\gamma_G",
    "γ_Q,1": r"\gamma_{Q,1}",
    "ψ_0,1": r"\psi_{0,1}",
    "ξ": r"\xi",
    "E_d": r"E_d",
    "E_d,fi": r"E_{d,fi}",
    "η_fi,a": r"\eta_{fi,a}",
    "η_fi,b": r"\eta_{fi,b}",
    "Q_k,1/G_k": r"Q_{k,1}/G_k",
    "L_c": r"L_c",
    "G_A": r"G_A",
    "G_B": r"G_B",
    "K_2": r"K_2",
    "P_story": r"P_{\mathrm{story}}",
    "P_r": r"P_r",
    "Δ_H": r"\Delta_H",
    "H_col": r"H_{\mathrm{col}}",
    "P_mf": r"P_{mf}",
    "ΣP_e,n2": r"\Sigma P_{e,n2}",
    "K_n2": r"K_{n2}",
    "M_1/M_2": r"M_1/M_2",
    "ΣP_ymf": r"\Sigma P_{ymf}",
    "P_e2": r"P_{e2}",
    "K_2,min": r"K_{2,\min}",
    "R_M": r"R_M",
    "P_e": r"P_e",
    "d_h′": r"d_h'",
    "M_r": r"M_r",
    "M_c": r"M_c",
    "M_c,y": r"M_{c,y}",
    "M_c,r": r"M_{c,r}",
    "M_c,e": r"M_{c,e}",
    "Z_gross": r"Z_{\mathrm{gross}}",
    "Z_net": r"Z_{\mathrm{net}}",
    "M_j,Rd": r"M_{j,Rd}",
    "M_b,pl,Rd": r"M_{b,pl,Rd}",
    "M_c,pl,Rd": r"M_{c,pl,Rd}",
    "M_full": r"M_{\mathrm{full}}",
    "M_pin": r"M_{\mathrm{pin}}",
    "N_Ed/N_pl,Rd": r"N_{Ed}/N_{pl,Rd}",
    "M_pl,Rd": r"M_{pl,Rd}",
    "h_b": r"h_b",
    "φ_req": r"\varphi_{\mathrm{req}}",
    "φ_Cd": r"\varphi_{Cd}",
    "f_ub": r"f_{ub}",
    "t_max": r"t_{\max}",
    "d_wc/t_w": r"d_{wc}/t_w",
    "θ_s": r"\theta_s",
    "M_n": r"M_n",
    "M_p": r"M_p",
    "θ_u": r"\theta_u",
    "θ_req": r"\theta_{\mathrm{req}}",
    "K_sL/EI": r"K_s L/EI",
    "K_s": r"K_s",
    "M_n/M_p": r"M_n/M_p",
    "θ_u/θ_req": r"\theta_u/\theta_{\mathrm{req}}",
    "V_wp,Rd": r"V_{wp,Rd}",
    "V_wp,0": r"V_{wp,0}",
    "V_wp,add,Rd": r"V_{wp,add,Rd}",
    "V_wp,Ed": r"V_{wp,Ed}",
    "A_vc": r"A_{vc}",
    "A_vc,eff": r"A_{vc,\mathrm{eff}}",
    "d_c/t_w": r"d_c/t_w",
    "69ε": r"69\varepsilon",
    "d_c": r"d_c",
    "t_wc": r"t_{wc}",
    "f_y,wc": r"f_{y,wc}",
    "b_s": r"b_s",
    "t_s": r"t_s",
    "d_s": r"d_s",
    "M_pl,fc,Rd": r"M_{pl,fc,Rd}",
    "M_pl,st,Rd": r"M_{pl,st,Rd}",
    "M_b1,Ed": r"M_{b1,Ed}",
    "M_b2,Ed": r"M_{b2,Ed}",
    "V_c1,Ed": r"V_{c1,Ed}",
    "V_c2,Ed": r"V_{c2,Ed}",
    "γ_M0": r"\gamma_{M0}",
    "γ_M1": r"\gamma_{M1}",
    "F_c,wc,Rd": r"F_{c,wc,Rd}",
    "F_t,wc,Rd": r"F_{t,wc,Rd}",
    "b_eff,c,wc": r"b_{\mathrm{eff},c,wc}",
    "b_eff,t,wc": r"b_{\mathrm{eff},t,wc}",
    "ω_c": r"\omega_c",
    "ω_t": r"\omega_t",
    "k_wc": r"k_{wc}",
    "λ_p": r"\bar{\lambda}_p",
    "d_wc": r"d_{wc}",
    "h_c": r"h_c",
    "t_fc": r"t_{fc}",
    "r_c": r"r_c",
    "a_c": r"a_c",
    "t_fb": r"t_{fb}",
    "a_b": r"a_b",
    "a_p": r"a_p",
    "t_p": r"t_p",
    "s_p": r"s_p",
    "t_a": r"t_a",
    "r_a": r"r_a",
    "ℓ_eff": r"\ell_{\mathrm{eff}}",
    "σ_com,Ed": r"\sigma_{com,Ed}",
    "b_eff": r"b_{\mathrm{eff}}",
    "b_eff,min": r"b_{\mathrm{eff},\min}",
    "F_fc,Rd": r"F_{fc,Rd}",
    "F_w": r"F_w",
    "f_y,f": r"f_{y,f}",
    "f_y,p": r"f_{y,p}",
    "f_u,p": r"f_{u,p}",
    "b_p": r"b_p",
    "F_Ed": r"F_{Ed}",
    "N_crT": r"N_{crT}",
    "N_crE": r"N_{crE}",
    "L_t": r"L_t",
    "β_t": r"\beta_t",
    "R_S": r"R_S",
    "R_1": r"R_1",
    "R_2": r"R_2",
    "R_3": r"R_3",
    "R_4": r"R_4",
    "R_5": r"R_5",
    "h_max": r"h_{\max}",
    "h_h": r"h_h",
    "L_h": r"L_h",
    "L_y": r"L_y",
    "i_s": r"i_s",
    "S_req": r"S_{\mathrm{req}}",
    "C_θ,req": r"C_{\theta,\mathrm{req}}",
    "C_θ,k": r"C_{\theta,k}",
    "C_θR,k": r"C_{\theta R,k}",
    "C_θC,k": r"C_{\theta C,k}",
    "C_θD,k": r"C_{\theta D,k}",
    "K_θ": r"K_\theta",
    "M_pl,k": r"M_{pl,k}",
    "I_w": r"I_w",
    "A_eff": r"A_{\mathrm{eff}}",
    "e_N": r"e_N",
    "ΔM_Ed": r"\Delta M_{Ed}",
    "N_c,Rd": r"N_{c,Rd}",
    "L_cr": r"L_{cr}",
    "L_stable": r"L_{\mathrm{stable}}",
    "L_m": r"L_m",
    "L_k": r"L_k",
    "L_s": r"L_s",
    "C_m": r"C_m",
    "C_n": r"C_n",
    "C_1": r"C_1",
    "I_T": r"I_T",
    "W_pl,y": r"W_{pl,y}",
    "M_pl,y,Rk": r"M_{pl,y,Rk}",
    "M_N,y,Rk": r"M_{N,y,Rk}",
    "b_1": r"b_1",
    "b_2": r"b_2",
    "t_1": r"t_1",
    "t_2": r"t_2",
    "A_v": r"A_v",
    "A_w": r"A_w",
    "h_w": r"h_w",
    "n_w": r"n_w",
    "V_pl,Rd": r"V_{pl,Rd}",
    "N_f,Ed": r"N_{f,Ed}",
    "α_m": r"\alpha_m",
    "Q_m": r"Q_m",
    "λ̄_f": r"\bar{\lambda}_f",
    "λ̄_c0": r"\bar{\lambda}_{c0}",
    "i_f,z": r"i_{f,z}",
    "M_c,Rd": r"M_{c,Rd}",
    "M_b,Rd": r"M_{b,Rd}",
    "k_fl": r"k_{fl}",
    "k_σ": r"k_\sigma",
    "M_y,Ed": r"M_{y,Ed}",
    "h_wc": r"h_{wc}",
    "N_ch,Ed": r"N_{ch,Ed}",
    "M_Ed^I": r"M_{Ed}^{I}",
    "N_b,Rd": r"N_{b,Rd}",
    "A_ch": r"A_{ch}",
    "I_ch": r"I_{ch}",
    "I_eff": r"I_{\mathrm{eff}}",
    "N_cr": r"N_{cr}",
    "S_v": r"S_v",
    "M_ch": r"M_{ch}",
    "i_min": r"i_{\min}",
    "s_max": r"s_{\max}",
    "N_d": r"N_d",
    "R_n,y": r"R_{n,y}",
    "R_n,c": r"R_{n,c}",
    "N_Ed,max": r"N_{Ed,\max}",
    "M_y,Rd": r"M_{y,Rd}",
    "M_z,Rd": r"M_{z,Rd}",
    "N_Rd": r"N_{Rd}",
    "T_s": r"T_s",
    "V_s": r"V_s",
    "M_s": r"M_s",
    "F_s": r"F_s",
    "F_yw": r"F_{yw}",
    "λ_pd,w": r"\lambda_{pd,w}",
    "λ_pd,f": r"\lambda_{pd,f}",
    "λ_pd,D": r"\lambda_{pd,D}",
    "M_1'/M_2": r"M_1'/M_2",
    "R_act": r"R_{act}",
    "M_mid": r"M_{mid}",
    "L_pd": r"L_{pd}",
    "L_bx": r"L_{bx}",
    "β_act": r"\beta_{act}",
    "x̄": r"\bar{x}",
    "U_table": r"U_{\mathrm{table}}",
    "A_conn": r"A_{\mathrm{conn}}",
    "l_end": r"l_{\mathrm{end}}",
    "P_ro": r"P_{ro}",
    "M_ro": r"M_{ro}",
    "F_yb": r"F_{yb}",
    "Q_n,c": r"Q_{n,c}",
    "Q_n,s": r"Q_{n,s}",
    "e_mid-ht": r"e_{\mathrm{mid\text{-}ht}}",
    "V'_r": r"V'_r",
    "ΣQ_cv": r"\Sigma Q_{cv}",
    "R_bond": r"R_{\mathrm{bond}}",
    "H, D": r"H, D",
    "P_n,comp": r"P_{n,\mathrm{comp}}",
    "P_n,steel": r"P_{n,\mathrm{steel}}",
    "P_n,t": r"P_{n,t}",
    "P_no/P_e": r"P_{no}/P_e",
    "EI_eff": r"EI_{\mathrm{eff}}",
    "λ_max": r"\lambda_{\max}",
    "L/r_i": r"L/r_i",
    "A_e/A_g": r"A_e/A_g",
    "b_e/b": r"b_e/b",
    "ΔA": r"\Delta A",
    "d/t_w": r"d/t_w",
    "h_c/t_w": r"h_c/t_w",
    "λ_f": r"\lambda_f",
    "λ_pf": r"\lambda_{pf}",
    "λ_rf": r"\lambda_{rf}",
    "λ_pw": r"\lambda_{pw}",
    "λ_rw": r"\lambda_{rw}",
    "R_pc": r"R_{pc}",
    "R_pt": r"R_{pt}",
    "R_pg": r"R_{pg}",
    "ρ_w": r"\rho_w",
    "ρ_st": r"\rho_{st}",
    "(b/t)_st": r"(b/t)_{st}",
    "I_st,req": r"I_{st,req}",
    "αP_r/P_y": r"\alpha P_r/P_y",
    "b_s/t_s": r"b_s/t_s",
    "l_b/d": r"l_b/d",
    "ρ": r"\rho",
    "h_0/t_w": r"h_0/t_w",
    "2h_c/t_w": r"2 h_c/t_w",
    "v_G+v_Q": r"v_G + v_Q",
    "λ_t": r"\lambda_t",
    "λ_l": r"\lambda_l",
    "η_T": r"\eta_T",
    "η_Q": r"\eta_Q",
    "D_1/t_1": r"D_1/t_1",
    "e/D": r"e/D",
    "ΔN": r"\Delta N",
    "λ_lim": r"\lambda_{lim}",
    "η_ov": r"\eta_{ov}",
    "[v]": r"[v]",
    "l/[v]": r"l/[v]",
    "v/[v]": r"v/[v]",
    "l/v": r"l/v",
    "α_f·Δσ": r"\alpha_f \Delta\sigma",
    "γ_t·[Δσ]": r"\gamma_t [\Delta\sigma]",
    "Δσ": r"\Delta\sigma",
    "α_f": r"\alpha_f",
    "γ_t": r"\gamma_t",
    "s/s_max": r"s/s_{max}",
    "e/e_max": r"e/e_{max}",
    "[u]": r"[u]",
    "H/[u]": r"H/[u]",
    "u/[u]": r"u/[u]",
    "H/u": r"H/u",
    "v_l1/v_lu1": r"v_{l,1}/v_{lu,1}",
    "v_l1": r"v_{l,1}",
    "v_lu1": r"v_{lu,1}",
    "A_e·f_r/b_f": r"A_e f_r/b_f",
    "V_s/m_i": r"V_s/m_i",
    "P_k,max": r"P_{k,max}",
    "A_bh": r"A_{bh}",
    "σ_sk": r"\sigma_{sk}",
    "α_r": r"\alpha_r",
    "M/M_u": r"M/M_u",
    "M_u,r": r"M_{u,r}",
    "M/M_u,r": r"M/M_{u,r}",
    "n_r·N_v": r"n_r N_v",
    "M'": r"M'",
    "M'_u": r"M'_u",
    "M'/M'_u": r"M'/M'_u",
    "M'_s": r"M'_s",
    "h_c2": r"h_{c2}",
    "A·f": r"A f",
    "V_s/N_v": r"V_s/N_v",
    "N_v0": r"N_{v0}",
    "h_c1": r"h_{c1}",
    "l_f/t": r"l_f/t",
    "k_1·ε_k": r"k_1 \varepsilon_k",
    "k_2·ε_k": r"k_2 \varepsilon_k",
    "60·ε_k": r"60\, \varepsilon_k",
    "l_f,max": r"l_{f,max}",
    "K_m/i_b": r"K_m/i_b",
    "60/(1+G)": r"60/(1+G)",
    "φ'": r"\varphi'",
    "K_mo": r"K_{mo}",
    "R/R_max": r"R/R_{max}",
    "u_σ": r"u_{\sigma}",
    "τ_p/f_ps": r"\tau_p/f_{ps}",
    "[λ_n,s]": r"[\lambda_{n,s}]",
    "λ_n,s": r"\lambda_{n,s}",
    "t_w,min": r"t_{w,min}",
    "t_c,min": r"t_{c,min}",
    "Σ(η_i·l_i)": r"\sum (\eta_i l_i)",
    "N/N_max": r"N/N_{max}",
    "t/t_0": r"t/t_0",
    "h_f/t": r"h_f/t",
    "M_r/M_max": r"M_r/M_{max}",
    "d_0,max": r"d_{0,max}",
    "a_0,max": r"a_{0,max}",
    "h_t,min": r"h_{t,min}",
    "d_0,u": r"d_{0,u}",
    "a_0/h_t": r"a_0/h_t",
    "M_x/M_u": r"M_x/M_u",
    "N/(0.6A_nf)": r"N/(0.6 A_n f)",
    "V/V_u": r"V/V_u",
    "l_1,max": r"l_{1,max}",
    "[λ_y]": r"[\lambda_y]",
    "λ_y/[λ_y]": r"\lambda_y/[\lambda_y]",
    "M_j,min": r"M_{j,min}",
    "k_Δ": r"k_{\Delta}",
    "ΔM_C": r"\Delta M_C",
    "1/θ": r"1/\theta",
    "H_ni/G_i": r"H_{ni}/G_i",
    "e_0/l": r"e_0/l",
    "ΣN_i": r"\sum N_i",
    "ΣH_ki": r"\sum H_{ki}",
    "Δu_i": r"\Delta u_i",
    "Σ(N_f/h_f)": r"\sum (N_f/h_f)",
    "Σ(N_1/h_1)": r"\sum (N_1/h_1)",
    "ΣN_bi": r"\sum N_{bi}",
    "ΣN_0i": r"\sum N_{0i}",
    "ημ": r"\eta \mu",
    "βf": r"\beta f",
    "a_max": r"a_{max}",
    "a_n": r"a_n",
    "a/a_max": r"a/a_{max}",
    "U_1": r"U_1",
    "U_2": r"U_2",
    "U_N": r"U_N",
    "U_M": r"U_M",
    "N'_Ey": r"N'_{Ey}",
    "M_xA": r"M_{xA}",
    "M_xB": r"M_{xB}",
    "M_yA": r"M_{yA}",
    "M_yB": r"M_{yB}",
    "N/N_b": r"N/N_b",
    "0.85f": r"0.85 f",
    "[λ]": r"[\lambda]",
    "λ/[λ]": r"\lambda/[\lambda]",
    "l_0/l": r"l_0/l",
    "l_0,in": r"l_{0,in}",
    "EI_y": r"E I_y",
    "EI_y,req": r"E I_{y,req}",
    "λ_eq": r"\lambda_{eq}",
    "λ_eq/λ_y": r"\lambda_{eq}/\lambda_y",
    "[b/t]": r"[b/t]",
    "[b/t]_0": r"[b/t]_0",
    "N/(φAf)": r"N/(\varphi A f)",
    "A_e/A": r"A_e/A",
    "η_stab": r"\eta_{stab}",
    "η_str": r"\eta_{str}",
    "ρ_f": r"\rho_f",
    "I_ω": r"I_\omega",
    "l_ω": r"l_\omega",
    "N_xyz": r"N_{xyz}",
    "L/h": r"L/h",
    "M_y,r": r"M_{y,r}",
    "M_y,s": r"M_{y,s}",
    "ΣL": r"\Sigma L",
    "δ/δ_lim": r"\delta/\delta_{lim}",
    "M_e/M_u": r"M_e/M_u",
    "P/A_s": r"P/A_s",
    "σ_c,cr": r"\sigma_{c,cr}",
    "σ_b,cr": r"\sigma_{b,cr}",
    "d/t": r"d/t",
    "a/d": r"a/d",
    "S − L": r"S - L",
    "f/L": r"f/L",
    "H_2/H_1": r"H_2/H_1",
    "h/δ": r"h/\delta",
    "δ_b/δ": r"\delta_b/\delta",
    "H/Δ_f": r"H/\Delta_f",
    "ΣI_c": r"\Sigma I_c",
    "ΣI_b": r"\Sigma I_b",
    "Δf": r"\Delta f",
    "ΔH": r"\Delta H",
    "L/δ": r"L/\delta",
    "L/f": r"L/f",
    "E_eq/E": r"E_{eq}/E",
    "(q·L)_cr": r"(qL)_{cr}",
    "ΔL": r"\Delta L",
    "Δy": r"\Delta y",
    "S·L/(E·I)": r"S L/(E I)",
    "1/λ": r"1/\lambda",
    "λ·L": r"\lambda L",
    "P_cr/P_E": r"P_{cr}/P_E",
    "k/k_id": r"k/k_{id}",
    "W_x,stem": r"W_{x,stem}",
    "W_x,fl": r"W_{x,fl}",
    "β_x,approx": r"\beta_{x,approx}",
    "W_x,top": r"W_{x,top}",
    "W_x,bot": r"W_{x,bot}",
    "M_pl,x": r"M_{pl,x}",
    "M_pl,y": r"M_{pl,y}",
    "M_p,req": r"M_{p,req}",
    "M_cx,p": r"M_{cx,p}",
    "Δ_2nd/Δ_1st": r"\Delta_{2nd}/\Delta_{1st}",
    "N_i/Y_i": r"N_i/Y_i",
    "Δ/L": r"\Delta/L",
    "l/L": r"l/L",
    "B_1·M_nt": r"B_1 M_{nt}",
    "B_2·M_lt": r"B_2 M_{lt}",
    "ΣN_Ed": r"\Sigma N_{Ed}",
    "(L_c/r)_o": r"(L_c/r)_o",
    "(L_c/r)_m": r"(L_c/r)_m",
    "a/r_i": r"a/r_i",
    "L/a": r"L/a",
    "M_N,y,Rd": r"M_{N,y,Rd}",
    "M_N,z,Rd": r"M_{N,z,Rd}",
    "λ̄_v": r"\bar{\lambda}_v",
    "λ̄_eff": r"\bar{\lambda}_{eff}",
    "h_w/t_w": r"h_w/t_w",
    "h/t": r"h/t",
    "L_cy/r_y": r"L_{cy}/r_y",
    "L/r_a": r"L/r_a",
    "L/r_z": r"L/r_z",
    "L_c/r": r"L_c/r",
    "b_l/b_s": r"b_l/b_s",
    "b_f/2t_f": r"b_f/2t_f",
    "r̄_o": r"\bar{r}_o",
    "λ̄_y": r"\bar{\lambda}_y",
    "λ̄_z": r"\bar{\lambda}_z",
}

STEEL = {
    "mechanical/G-1107": {
        "group": "steel-sections",
        "slug": "g-1107-steel-physical-constants",
        "guidance": (
            "Use this to pick up the modulus of elasticity, shear modulus, Poisson's ratio, density and thermal "
            "expansion that a design code assumes for structural steel, before a buckling, deflection or "
            "thermal calculation. Choose the code the design follows: AISC 360 works with 29,000 ksi "
            "(about 200 GPa), EN 1993-1-1 with 210 GPa and GB 50017 with 206 GPa. The values are for carbon "
            "and low-alloy structural steel at room temperature, not for stainless steel or fire design."
        ),
        "formulas_latex": [
            r"E,\ G,\ \nu,\ \rho,\ \alpha = \text{values of the chosen code}",
            r"G_{iso} = \frac{E}{2\,(1 + \nu)}",
            r"\gamma = \rho\, g",
        ],
    },
    "mechanical/G-1201": {
        "group": "steel-sections",
        "slug": "g-1201-welded-i-section-properties",
        "guidance": (
            "Use this for a doubly symmetric I or H section made of three plates: a welded plate girder or "
            "column, or a first estimate of a rolled shape. Give the overall depth, flange width and the two "
            "thicknesses. It returns everything a member check needs: area, second moments, elastic and plastic "
            "moduli, radii of gyration, torsion constant and warping constant. Root fillets are not included, "
            "so a rolled section's tabulated values are a few percent higher; for unequal flanges use a "
            "calculation for monosymmetric sections."
        ),
        "formulas_latex": [
            r"h_w = h - 2\,t_f \qquad h_0 = h - t_f",
            r"A = 2\,b\,t_f + h_w\,t_w",
            r"I_x = \frac{b\,h^3 - (b - t_w)\,h_w^3}{12}",
            r"I_y = \frac{2\,t_f\,b^3 + h_w\,t_w^3}{12}",
            r"W_x = \frac{I_x}{h/2} \qquad W_y = \frac{I_y}{b/2}",
            r"W_{pl,x} = b\,t_f\,h_0 + \frac{t_w\,h_w^2}{4}",
            r"W_{pl,y} = \frac{t_f\,b^2}{2} + \frac{h_w\,t_w^2}{4}",
            r"i_x = \sqrt{\frac{I_x}{A}} \qquad i_y = \sqrt{\frac{I_y}{A}}",
            r"I_t = \frac{2\,b\,t_f^3 + h_0\,t_w^3}{3}",
            r"I_w = \frac{t_f\,b^3\,h_0^2}{24}",
        ],
    },
    "mechanical/G-1202": {
        "group": "steel-sections",
        "slug": "g-1202-box-hollow-section-properties",
        "featured_case": "G-1202-P2",
        "guidance": (
            "Use this for a rectangular box. For a box welded from four plates give the flange and web "
            "thickness and leave the corner radius at zero. For a square or rectangular hollow section give "
            "one wall thickness and the corner radii: EN 10210-2 calculates hot-finished sections with 1.5 t "
            "outside and 1.0 t inside, and with those radii the result matches the section tables. The torsion "
            "constant is the closed-section (Bredt) value, which is why a box is so much stiffer in torsion "
            "than an I section of the same size."
        ),
        "formulas_latex": [
            r"A = A_{out} - A_{in}, \qquad A(b, h, r) = b\,h - (4 - \pi)\,r^2",
            r"I_x = I_{out} - I_{in}, \qquad I(b, h, r) = \frac{b\,h^3}{12} - 4\,\left(I_{\square} - I_{\frown}\right)",
            r"W_x = \frac{I_x}{h/2} \qquad W_y = \frac{I_y}{b/2}",
            r"W_{pl,x} = S_{out} - S_{in}, \qquad S(b, h, r) = \frac{b\,h^2}{4} - 4\,\left(r^2\,y_{\square} - \frac{\pi r^2}{4}\,y_{\frown}\right)",
            r"i_x = \sqrt{\frac{I_x}{A}} \qquad i_y = \sqrt{\frac{I_y}{A}}",
            r"r_c = \frac{r_o + r_i}{2} \qquad A_m = (b - t_w)(h - t) - (4 - \pi)\,r_c^2 \qquad p = 2\,\left((b - t_w) + (h - t)\right) - 2\,(4 - \pi)\,r_c",
            r"I_t = \frac{4\,A_m^2}{\oint \mathrm{d}s / t} + \sum \frac{s\,t^3}{3}",
            r"W_t = 2\,A_m\,t_{min}",
        ],
    },
    "mechanical/G-1203": {
        "group": "steel-sections",
        "slug": "g-1203-circular-hollow-section-properties",
        "featured_case": "G-1203-P1",
        "guidance": (
            "Use this for a round tube used as a column, brace or beam. Give the outside diameter and wall "
            "thickness. It returns the area, mass, second moment, elastic and plastic moduli, radius of "
            "gyration and torsion properties, plus the outside surface per metre and D/t for section "
            "classification. The formulas are exact, so it also serves for thick-walled tubes and bars with a "
            "bore. For pressure piping, with schedules and contents, use the pipe section calculation P-105."
        ),
        "formulas_latex": [
            r"d = D - 2\,t",
            r"A = \frac{\pi\,(D^2 - d^2)}{4}",
            r"I = \frac{\pi\,(D^4 - d^4)}{64}",
            r"W = \frac{I}{D/2}",
            r"W_{pl} = \frac{D^3 - d^3}{6}",
            r"i = \sqrt{\frac{I}{A}}",
            r"I_t = 2\,I \qquad W_t = 2\,W",
            r"A_L = \pi\,D",
        ],
    },
    "mechanical/G-1401": {
        "group": "steel-sections",
        "slug": "g-1401-aisc-slender-element-limit",
        "guidance": (
            "Use this before an AISC 360 column check to see whether a flange, web, leg or wall is slender in "
            "compression. Pick the element type, give its width-to-thickness ratio as the table defines it and "
            "the yield stress. If every element is at or below its limit the member has no slender elements "
            "and section E3 applies directly; if any is above, the strength must be reduced by section E7. "
            "For a built-up flange also give h/t_w of the web. Flexure has its own limits and is not covered."
        ),
        "formulas_latex": [
            r"\lambda_r = C\,\sqrt{\frac{E}{F_y}}, \qquad C \text{ by element type}",
            r"\text{built-up flange: } \lambda_r = 0.64\,\sqrt{\frac{k_c E}{F_y}}, \qquad k_c = \frac{4}{\sqrt{h/t_w}},\ 0.35 \le k_c \le 0.76",
            r"\text{round HSS: } \lambda_r = 0.11\,\frac{E}{F_y}",
            r"\text{slender when } \lambda > \lambda_r",
        ],
    },
    "mechanical/G-1403": {
        "group": "steel-sections",
        "slug": "g-1403-en-section-classification",
        "guidance": (
            "Use this to classify a part of a steel cross-section to Eurocode 3. Pick the kind of part, give "
            "c/t (or d/t for a tube) and the yield strength. Run it for the flange and for the web; the section "
            "takes the worse class. Class 1 and 2 sections may use the plastic resistance, class 3 the elastic "
            "resistance, and class 4 needs effective widths. Webs under combined bending and compression and "
            "angles have other limits that this calculation does not cover."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{235}{f_y}}",
            r"\text{internal part, compression: } c/t \le 33\,\varepsilon,\ 38\,\varepsilon,\ 42\,\varepsilon",
            r"\text{internal part, bending: } c/t \le 72\,\varepsilon,\ 83\,\varepsilon,\ 124\,\varepsilon",
            r"\text{outstand flange, compression: } c/t \le 9\,\varepsilon,\ 10\,\varepsilon,\ 14\,\varepsilon",
            r"\text{tube: } d/t \le 50\,\varepsilon^2,\ 70\,\varepsilon^2,\ 90\,\varepsilon^2",
        ],
    },
    "mechanical/G-2002": {
        "group": "steel-columns",
        "slug": "g-2002-en-tension-resistance",
        "guidance": (
            "Use this for a steel tie, hanger or brace in tension to Eurocode 3. Give the gross area and yield "
            "strength; for a bolted member also give the net area at the holes and the ultimate strength. It "
            "returns the yield resistance of the gross section, the fracture resistance of the net section and "
            "the smaller of the two, and warns when the net section governs. An angle connected by one leg "
            "needs the reduced net-section rule of EN 1993-1-8 instead."
        ),
        "formulas_latex": [
            r"N_{pl,Rd} = \frac{A\,f_y}{\gamma_{M0}}",
            r"N_{u,Rd} = \frac{0.9\,A_{net}\,f_u}{\gamma_{M2}}",
            r"N_{t,Rd} = \min\left(N_{pl,Rd},\ N_{u,Rd}\right)",
        ],
    },
    "mechanical/G-2003": {
        "group": "steel-columns",
        "slug": "g-2003-gb-tension-strength",
        "featured_case": "G-2003-V2",
        "guidance": (
            "Use this for a steel member in axial tension to GB 50017-2017. Give the gross area and the design "
            "strength f; for a member with holes also give the net area and the tensile strength f_u. For a "
            "friction-type high-strength bolted joint add the number of bolts on one side and the number in "
            "the first row, and the net-section force is reduced for the load already passed by friction. It "
            "returns the yielding and fracture capacities and the governing one."
        ),
        "formulas_latex": [
            r"\sigma = \frac{N}{A} \le f",
            r"\sigma_n = \frac{N}{A_n} \le 0.7\,f_u",
            r"\sigma_n = \left(1 - 0.5\,\frac{n_1}{n}\right)\frac{N}{A_n} \le 0.7\,f_u",
            r"N_{max} = \min\left(A\,f,\ \frac{0.7\,f_u\,A_n}{1 - 0.5\,n_1/n}\right)",
        ],
    },
    "mechanical/G-2101": {
        "group": "steel-columns",
        "slug": "g-2101-aisc-column-buckling",
        "featured_case": "G-2101-P1",
        "guidance": (
            "Use this for the compressive strength of a steel column or brace to AISC 360 when flexural "
            "buckling governs: W shapes, HSS and other doubly symmetric members without slender elements. "
            "Give the yield stress, the effective length K·L and radius of gyration for the axis checked, the "
            "gross area and whether the loads are LRFD or ASD. Run it for each axis; the larger slenderness "
            "governs. It does not cover torsional or flexural-torsional buckling, single angles or slender "
            "elements, which have their own sections of chapter E."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_c}{r}",
            r"F_e = \frac{\pi^2 E}{\lambda^2}",
            r"F_{cr} = 0.658^{F_y/F_e}\,F_y \quad \text{when } \lambda \le 4.71\sqrt{E/F_y}",
            r"F_{cr} = 0.877\,F_e \quad \text{otherwise}",
            r"P_n = F_{cr}\,A_g",
            r"\text{LRFD: } \phi_c P_n,\ \phi_c = 0.90 \qquad \text{ASD: } P_n/\Omega_c,\ \Omega_c = 1.67",
        ],
    },
    "mechanical/G-2201": {
        "group": "steel-columns",
        "slug": "g-2201-en-compression-resistance",
        "guidance": (
            "Use this for the squash load of a steel cross-section to Eurocode 3: the area times the yield "
            "strength, or the effective area for a class 4 section. It is the upper bound of what a column can "
            "carry and the value used in interaction checks. A member of any real length must also pass the "
            "buckling check (G-2202), which usually gives the smaller resistance."
        ),
        "formulas_latex": [
            r"N_{c,Rd} = \frac{A\,f_y}{\gamma_{M0}} \quad \text{(classes 1, 2 and 3)}",
            r"N_{c,Rd} = \frac{A_{eff}\,f_y}{\gamma_{M0}} \quad \text{(class 4)}",
        ],
    },
    "mechanical/G-2202": {
        "group": "steel-columns",
        "slug": "g-2202-en-flexural-buckling",
        "featured_case": "G-2202-V1",
        "guidance": (
            "Use this for the buckling resistance of a steel column or strut to Eurocode 3. Give the yield "
            "strength, the buckling length and radius of gyration for the plane checked, the area and the "
            "buckling curve, which EN 1993-1-1 table 6.2 assigns by section type, axis, flange thickness and "
            "grade (for example curve b for a rolled H section about the major axis with h/b up to 1.2). Run it "
            "for each axis with its own curve. For a class 4 section also give the effective area. The partial "
            "factor defaults to 1.0; some National Annexes use another value."
        ),
        "formulas_latex": [
            r"\lambda_1 = \pi\sqrt{\frac{E}{f_y}}",
            r"\bar{\lambda} = \frac{L_{cr}/i}{\lambda_1}\sqrt{\frac{A_{eff}}{A}}",
            r"\Phi = 0.5\left(1 + \alpha\,(\bar{\lambda} - 0.2) + \bar{\lambda}^2\right)",
            r"\chi = \frac{1}{\Phi + \sqrt{\Phi^2 - \bar{\lambda}^2}} \le 1",
            r"N_{b,Rd} = \frac{\chi\,A_{eff}\,f_y}{\gamma_{M1}}",
            r"N_{cr} = \frac{\pi^2 E A}{(L_{cr}/i)^2}",
        ],
    },
    "mechanical/G-2302": {
        "group": "steel-columns",
        "slug": "g-2302-gb-axial-stability",
        "featured_case": "G-2302-V1",
        "guidance": (
            "Use this for the overall stability of an axially compressed steel member to GB 50017-2017. Give "
            "the design strength f and the yield strength of the steel, the effective length and radius of "
            "gyration for the axis checked, the area and the section class a, b, c or d from the code's "
            "classification tables. It returns the stability factor φ, the capacity φ·A·f and, with the axial "
            "force, the ratio N/(φ·A·f), which must not exceed 1. Run it for each axis. For singly symmetric "
            "sections the code replaces the slenderness with an equivalent one; enter that through the "
            "effective length."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_0}{i}",
            r"\lambda_n = \frac{\lambda}{\pi}\sqrt{\frac{f_y}{E}}",
            r"\varphi = 1 - \alpha_1\,\lambda_n^2 \quad (\lambda_n \le 0.215)",
            r"\varphi = \frac{(\alpha_2 + \alpha_3\lambda_n + \lambda_n^2) - \sqrt{(\alpha_2 + \alpha_3\lambda_n + \lambda_n^2)^2 - 4\lambda_n^2}}{2\,\lambda_n^2} \quad (\lambda_n > 0.215)",
            r"N_{max} = \varphi\,A\,f",
            r"\frac{N}{\varphi\,A\,f} \le 1",
        ],
    },
    "mechanical/G-2501": {
        "group": "steel-columns",
        "slug": "g-2501-effective-length-factor",
        "featured_case": "G-2501-V2",
        "guidance": (
            "Use this to turn the end restraint of an isolated column into an effective length. Pick one of "
            "the six textbook cases; it returns the theoretical K and the larger value recommended for design, "
            "because a real fixed end is never perfectly rigid. With the length it gives K·L, and with E and I "
            "the Euler load. Feed K·L into the column check of the design code. For a column in a frame, "
            "where the restraint comes from the beams, this table is only a starting point."
        ),
        "formulas_latex": [
            r"K = \text{tabulated value for the end conditions}",
            r"L_e = K\,L",
            r"P_e = \frac{\pi^2 E I}{(K L)^2}",
        ],
    },
    "mechanical/G-3001": {
        "group": "steel-beams",
        "slug": "g-3001-aisc-beam-flexural-strength",
        "featured_case": "G-3001-V1",
        "guidance": (
            "Use this for the bending strength of a rolled W shape or other compact doubly symmetric I beam to "
            "AISC 360. Take Z_x, S_x, r_y, r_ts, J and h_o from the shape tables, give the unbraced length of "
            "the compression flange and whether the loads are LRFD or ASD. It returns L_p, L_r and the strength "
            "for yielding or lateral-torsional buckling. C_b defaults to 1.0, which is safe; get a larger value "
            "from G-3013 when the moment varies along the unbraced length. Check that flange and web are "
            "compact first; channels and noncompact shapes follow other sections."
        ),
        "formulas_latex": [
            r"M_p = F_y\,Z_x",
            r"L_p = 1.76\,r_y\sqrt{\frac{E}{F_y}}",
            r"L_r = 1.95\,r_{ts}\,\frac{E}{0.7 F_y}\sqrt{\frac{J}{S_x h_o} + \sqrt{\left(\frac{J}{S_x h_o}\right)^2 + 6.76\left(\frac{0.7 F_y}{E}\right)^2}}",
            r"L_b \le L_p: \quad M_n = M_p",
            r"L_p < L_b \le L_r: \quad M_n = C_b\left[M_p - (M_p - 0.7 F_y S_x)\,\frac{L_b - L_p}{L_r - L_p}\right] \le M_p",
            r"L_b > L_r: \quad F_{cr} = \frac{C_b\,\pi^2 E}{(L_b/r_{ts})^2}\sqrt{1 + 0.078\,\frac{J}{S_x h_o}\left(\frac{L_b}{r_{ts}}\right)^2}, \quad M_n = F_{cr}\,S_x \le M_p",
            r"\text{LRFD: } \phi_b M_n,\ \phi_b = 0.90 \qquad \text{ASD: } M_n/\Omega_b,\ \Omega_b = 1.67",
        ],
    },
    "mechanical/G-3013": {
        "group": "steel-beams",
        "slug": "g-3013-aisc-cb-factor",
        "featured_case": "G-3013-P1",
        "guidance": (
            "Use this to get C_b for an AISC 360 beam check. Take the unbraced segment between two brace "
            "points, read the bending moment at its quarter point, centre and three-quarter point, and give "
            "those with the largest moment anywhere in the segment. Signs do not matter. The result is 1.0 for "
            "uniform moment, about 1.14 for a uniformly loaded span braced only at its ends, and 1.67 for a "
            "moment at one end only. Feed it into the flexural strength calculation G-3001."
        ),
        "formulas_latex": [
            r"C_b = \frac{12.5\,M_{max}}{2.5\,M_{max} + 3\,M_A + 4\,M_B + 3\,M_C}",
        ],
    },
    "mechanical/G-1402": {
        "group": "steel-sections",
        "slug": "g-1402-aisc-compact-section-limits",
        "guidance": (
            "Use this to find out whether a flange, web or wall of a steel beam is compact, noncompact or "
            "slender to AISC 360. Pick the element type and give its width-to-thickness ratio and the yield "
            "stress. Run it for the flange and for the web. If both are compact, a doubly symmetric I beam "
            "follows section F2 (G-3001) and can reach the plastic moment; otherwise sections F3 to F8 apply "
            "and the strength is lower. For members in axial compression use G-1401 instead."
        ),
        "formulas_latex": [
            r"\text{rolled flange: } \lambda_p = 0.38\sqrt{\frac{E}{F_y}},\quad \lambda_r = 1.0\sqrt{\frac{E}{F_y}}",
            r"\text{built-up flange: } \lambda_p = 0.38\sqrt{\frac{E}{F_y}},\quad \lambda_r = 0.95\sqrt{\frac{k_c E}{F_L}}",
            r"k_c = \frac{4}{\sqrt{h/t_w}},\quad 0.35 \le k_c \le 0.76,\quad F_L = 0.7 F_y",
            r"\text{angle leg: } 0.54\sqrt{\frac{E}{F_y}},\ 0.91\sqrt{\frac{E}{F_y}}",
            r"\text{tee stem: } 0.84\sqrt{\frac{E}{F_y}},\ 1.52\sqrt{\frac{E}{F_y}}",
            r"\text{I-shape web: } 3.76\sqrt{\frac{E}{F_y}},\ 5.70\sqrt{\frac{E}{F_y}}",
            r"\text{HSS flange: } 1.12\sqrt{\frac{E}{F_y}},\ 1.40\sqrt{\frac{E}{F_y}}",
            r"\text{cover plate: } 1.12\sqrt{\frac{E}{F_y}},\ 1.40\sqrt{\frac{E}{F_y}}",
            r"\text{box flange: } 1.12\sqrt{\frac{E}{F_y}},\ 1.49\sqrt{\frac{E}{F_y}}",
            r"\text{HSS or box web: } 2.42\sqrt{\frac{E}{F_y}},\ 5.70\sqrt{\frac{E}{F_y}}",
            r"\text{round HSS: } \lambda_p = 0.07\,\frac{E}{F_y},\quad \lambda_r = 0.31\,\frac{E}{F_y}",
        ],
    },
    "mechanical/G-1405": {
        "group": "steel-sections",
        "slug": "g-1405-gb-width-thickness-grade",
        "guidance": (
            "Use this to grade a plate of a steel beam or beam-column to GB 50017 table 3.5.1. Pick the kind "
            "of plate, give its width-to-thickness ratio and the nominal yield strength of the steel; for the "
            "web of a beam-column also give the stress gradient α_0. Run it for each plate; the section takes "
            "the worst grade. Grades S1 and S2 allow plastic design, S3 allows the plasticity factor γ, S4 is "
            "elastic and S5 needs an effective section."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{\frac{235}{f_y}}",
            r"\text{H-section flange: } b/t \le 9\,\varepsilon_k,\ 11\,\varepsilon_k,\ 13\,\varepsilon_k,\ 15\,\varepsilon_k;\ 20 \text{ for S5}",
            r"\text{beam web: } h_0/t_w \le 65\,\varepsilon_k,\ 72\,\varepsilon_k,\ 93\,\varepsilon_k,\ 124\,\varepsilon_k;\ 250 \text{ for S5}",
            r"\text{beam-column web, S1: } h_0/t_w \le (33 + 13\,\alpha_0^{1.3})\,\varepsilon_k",
            r"\text{beam-column web, S2: } h_0/t_w \le (38 + 13\,\alpha_0^{1.39})\,\varepsilon_k",
            r"\text{beam-column web, S3: } h_0/t_w \le (40 + 18\,\alpha_0^{1.5})\,\varepsilon_k",
            r"\text{beam-column web, S4: } h_0/t_w \le (45 + 25\,\alpha_0^{1.66})\,\varepsilon_k;\ 250 \text{ for S5}",
            r"\text{box wall, beam-column: } b_0/t \le 30\,\varepsilon_k,\ 35\,\varepsilon_k,\ 40\,\varepsilon_k,\ 45\,\varepsilon_k",
            r"\text{box flange, beam: } b_0/t \le 25\,\varepsilon_k,\ 32\,\varepsilon_k,\ 37\,\varepsilon_k,\ 42\,\varepsilon_k",
            r"\text{tube: } D/t \le 50\,\varepsilon_k^2,\ 70\,\varepsilon_k^2,\ 90\,\varepsilon_k^2,\ 100\,\varepsilon_k^2",
        ],
    },
    "mechanical/G-2203": {
        "group": "steel-columns",
        "slug": "g-2203-en-buckling-curve-selection",
        "guidance": (
            "Use this before a Eurocode 3 column check to pick the buckling curve. Choose the section type "
            "and steel grade; for I and H sections also give the axis of buckling, the flange thickness and, "
            "for rolled sections, the depth to width ratio. It returns the curve as a number (0 for a0 up to "
            "4 for d) and its imperfection factor α. Use the curve in the buckling resistance G-2202, once "
            "for each axis."
        ),
        "formulas_latex": [
            r"\text{rolled I, } h/b > 1.2,\ t_f \le 40\ \text{mm: a (y-y), b (z-z)};\quad \text{S460: } a_0,\ a_0",
            r"\text{rolled I, } h/b > 1.2,\ 40 < t_f \le 100\ \text{mm: b, c};\quad \text{S460: a, a}",
            r"\text{rolled I, } h/b \le 1.2,\ t_f \le 100\ \text{mm: b, c};\quad \text{S460: a, a}",
            r"\text{rolled I, } h/b \le 1.2,\ t_f > 100\ \text{mm: d, d};\quad \text{S460: c, c}",
            r"\text{welded I: } t_f \le 40\ \text{mm: b (y-y), c (z-z)};\quad t_f > 40\ \text{mm: c, d}",
            r"\text{hollow sections: hot finished a } (a_0 \text{ in S460}),\ \text{cold formed c}",
            r"\text{welded box: b; c with thick welds}",
            r"\text{channels, tees, solid sections: c};\quad \text{angles: b}",
            r"\alpha = 0.13\ (a_0),\ 0.21\ (a),\ 0.34\ (b),\ 0.49\ (c),\ 0.76\ (d)",
        ],
    },
    "mechanical/G-2301": {
        "group": "steel-columns",
        "slug": "g-2301-gb-compression-strength",
        "guidance": (
            "Use this for the section strength of an axially compressed member to GB 50017. Give the design "
            "force, the gross area and the design strength of the steel. If the member has holes that are not "
            "filled by bolts, add the net area and the tensile strength for the net-section check. Stability "
            "(G-2302) is a separate check and usually governs for anything but a very short member."
        ),
        "formulas_latex": [
            r"\sigma = \frac{N}{A} \le f",
            r"\sigma_n = \frac{N}{A_n} \le 0.7\,f_u \quad \text{(sections with unfilled holes)}",
        ],
    },
    "mechanical/G-3101": {
        "group": "steel-beams",
        "slug": "g-3101-en-bending-resistance",
        "featured_case": "G-3101-V1",
        "guidance": (
            "Use this for the bending resistance of a steel cross-section to Eurocode 3. Give the class of "
            "the section in bending (from G-1403), the yield strength and the section modulus that goes with "
            "the class: plastic for class 1 and 2, elastic for class 3, effective for class 4. It assumes low "
            "shear and no axial force. A beam without lateral restraint also needs the lateral-torsional "
            "buckling check (G-3104 or G-3105)."
        ),
        "formulas_latex": [
            r"\text{class 1 or 2: } M_{c,Rd} = \frac{W_{pl}\,f_y}{\gamma_{M0}}",
            r"\text{class 3: } M_{c,Rd} = \frac{W_{el,min}\,f_y}{\gamma_{M0}}",
            r"\text{class 4: } M_{c,Rd} = \frac{W_{eff,min}\,f_y}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-3104": {
        "group": "steel-beams",
        "slug": "g-3104-en-lateral-torsional-buckling",
        "featured_case": "G-3104-V1",
        "guidance": (
            "Use this for the lateral-torsional buckling resistance of a steel beam to Eurocode 3 by the "
            "general case, which applies to any cross-section. Give the section modulus for the class, the "
            "yield strength, the elastic critical moment M_cr and the buckling curve from table 6.4. M_cr has "
            "to come from a formula or software for the beam's loading and restraints. For rolled I and H "
            "sections G-3105 normally gives a higher resistance."
        ),
        "formulas_latex": [
            r"\bar{\lambda}_{LT} = \sqrt{\frac{W_y f_y}{M_{cr}}}",
            r"\Phi_{LT} = 0.5\left[1 + \alpha_{LT}\left(\bar{\lambda}_{LT} - 0.2\right) + \bar{\lambda}_{LT}^2\right]",
            r"\chi_{LT} = \frac{1}{\Phi_{LT} + \sqrt{\Phi_{LT}^2 - \bar{\lambda}_{LT}^2}} \le 1",
            r"M_{b,Rd} = \frac{\chi_{LT}\,W_y\,f_y}{\gamma_{M1}}",
            r"\alpha_{LT} = 0.21\ (a),\ 0.34\ (b),\ 0.49\ (c),\ 0.76\ (d)",
        ],
    },
    "mechanical/G-3105": {
        "group": "steel-beams",
        "slug": "g-3105-en-ltb-rolled-sections",
        "guidance": (
            "Use this for the lateral-torsional buckling resistance of a rolled I or H beam, or a welded one "
            "of similar proportions, to Eurocode 3 clause 6.3.2.3. Give the section modulus for the class, "
            "the yield strength, M_cr and the curve from table 6.5. Add k_c from table 6.6 to take credit for "
            "a moment that varies between restraints; the default 1.0 takes none. The plateau 0.4 and β = 0.75 "
            "are the recommended values; check the National Annex."
        ),
        "formulas_latex": [
            r"\bar{\lambda}_{LT} = \sqrt{\frac{W_y f_y}{M_{cr}}}",
            r"\Phi_{LT} = 0.5\left[1 + \alpha_{LT}\left(\bar{\lambda}_{LT} - \bar{\lambda}_{LT,0}\right) + \beta\,\bar{\lambda}_{LT}^2\right]",
            r"\chi_{LT} = \frac{1}{\Phi_{LT} + \sqrt{\Phi_{LT}^2 - \beta\,\bar{\lambda}_{LT}^2}},\quad \chi_{LT} \le 1,\quad \chi_{LT} \le \frac{1}{\bar{\lambda}_{LT}^2}",
            r"f = 1 - 0.5\,(1 - k_c)\left[1 - 2\left(\bar{\lambda}_{LT} - 0.8\right)^2\right] \le 1",
            r"\chi_{LT,mod} = \frac{\chi_{LT}}{f},\quad \chi_{LT,mod} \le 1,\quad \chi_{LT,mod} \le \frac{1}{\bar{\lambda}_{LT}^2}",
            r"M_{b,Rd} = \frac{\chi_{LT,mod}\,W_y\,f_y}{\gamma_{M1}}",
        ],
    },
    "mechanical/G-3201": {
        "group": "steel-beams",
        "slug": "g-3201-gb-bending-strength",
        "guidance": (
            "Use this for the bending strength of a beam section to GB 50017. Give the design moment, the net "
            "section modulus and the design strength; add the weak-axis moment and modulus for biaxial "
            "bending. The plasticity factors default to an I section of grade S1 to S3 (1.05 and 1.2). Set "
            "them to 1.0 for grade S4 or S5 sections (see G-1405) and for beams that need a fatigue check, "
            "and use 1.05 about both axes for a box section."
        ),
        "formulas_latex": [
            r"\sigma = \frac{M_x}{\gamma_x W_{nx}} + \frac{M_y}{\gamma_y W_{ny}} \le f",
            r"\text{I section, S1 to S3: } \gamma_x = 1.05,\ \gamma_y = 1.2;\quad \text{box section: } \gamma_x = \gamma_y = 1.05",
            r"\text{S4 or S5, or fatigue check: } \gamma_x = \gamma_y = 1.0",
        ],
    },
    "mechanical/G-3205": {
        "group": "steel-beams",
        "slug": "g-3205-gb-beam-stability-factor",
        "featured_case": "G-3205-V2",
        "guidance": (
            "Use this for the overall stability of a simply supported welded I or rolled H beam to GB 50017. "
            "Give β_b from table C.0.1 for the loading and lateral supports, the weak-axis slenderness "
            "l_1/i_y of the unbraced length, the area, depth, strong-axis section modulus, compression flange "
            "thickness and the yield strength. It applies the inelastic correction when φ_b is above 0.6. Add "
            "the moment and the design strength to get the check of clause 6.2.2."
        ),
        "formulas_latex": [
            r"\varphi_b = \beta_b\,\frac{4320}{\lambda_y^2}\,\frac{A h}{W_x}\left[\sqrt{1 + \left(\frac{\lambda_y t_1}{4.4 h}\right)^2} + \eta_b\right]\varepsilon_k^2",
            r"\varepsilon_k^2 = \frac{235}{f_y}",
            r"\varphi_b > 0.6: \quad \varphi_b' = 1.07 - \frac{0.282}{\varphi_b} \le 1.0",
            r"\frac{M_x}{\varphi_b W_x f} \le 1.0",
        ],
    },
    "mechanical/G-3103": {
        "group": "steel-beams",
        "slug": "g-3103-en-bending-shear-interaction",
        "guidance": (
            "Use this when a Eurocode 3 beam section carries a large shear together with its bending moment, "
            "typically at an internal support or under a point load. Give the design shear, the plastic shear "
            "resistance from G-3406, the plastic modulus and the web dimensions. Up to half the shear "
            "resistance nothing changes; above it the web's share of the bending resistance is reduced. It is "
            "for class 1 and 2 I sections with equal flanges bent about the major axis."
        ),
        "formulas_latex": [
            r"V_{Ed} \le 0.5\,V_{pl,Rd}: \quad \rho = 0",
            r"V_{Ed} > 0.5\,V_{pl,Rd}: \quad \rho = \left(\frac{2 V_{Ed}}{V_{pl,Rd}} - 1\right)^2",
            r"M_{y,V,Rd} = \left(W_{pl,y} - \frac{\rho A_w^2}{4 t_w}\right)\frac{f_y}{\gamma_{M0}} \le M_{y,c,Rd},\quad A_w = h_w t_w",
        ],
    },
    "mechanical/G-3202": {
        "group": "steel-beams",
        "slug": "g-3202-gb-shear-strength",
        "guidance": (
            "Use this for the shear stress in the web of a beam to GB 50017. Give the design shear, the first "
            "moment of area S about the neutral axis of the part of the section beyond the level checked, the "
            "second moment of area, the web thickness and the shear design strength f_v. The stress is "
            "largest at the neutral axis. Slender webs also need the local stability checks of section 6.3."
        ),
        "formulas_latex": [
            r"\tau = \frac{V S}{I\,t_w} \le f_v",
        ],
    },
    "mechanical/G-3203": {
        "group": "steel-beams",
        "slug": "g-3203-gb-equivalent-stress",
        "guidance": (
            "Use this at a point of a beam web where bending stress, shear stress and local compressive "
            "stress are large together: the edge of the web at an intermediate support, at a change of "
            "section or under a concentrated load. Give the three stresses at that point, with tension "
            "positive, and the design strength. The check allows 1.1 times f, or 1.2 times f when the bending "
            "and local stresses have opposite signs."
        ),
        "formulas_latex": [
            r"\sigma_{eq} = \sqrt{\sigma^2 + \sigma_c^2 - \sigma\,\sigma_c + 3\,\tau^2} \le \beta_1 f",
            r"\beta_1 = 1.2 \text{ when } \sigma \text{ and } \sigma_c \text{ have opposite signs};\quad \beta_1 = 1.1 \text{ otherwise}",
        ],
    },
    "mechanical/G-3401": {
        "group": "steel-beams",
        "slug": "g-3401-aisc-web-shear-strength",
        "featured_case": "G-3401-P1",
        "guidance": (
            "Use this for the shear strength of a W shape, channel or plate girder web to AISC 360 without "
            "tension field action. Give the yield stress, the depth, the web thickness and h/t_w, say whether "
            "it is a rolled I shape, and choose LRFD or ASD. For plate girders add a/h if there are "
            "transverse stiffeners. A warning tells you when web shear buckling lowers the strength."
        ),
        "formulas_latex": [
            r"V_n = 0.6\,F_y\,A_w\,C_{v1},\quad A_w = d\,t_w",
            r"\text{rolled I shape, } h/t_w \le 2.24\sqrt{\frac{E}{F_y}}: \quad C_{v1} = 1.0,\ \phi_v = 1.00,\ \Omega_v = 1.50",
            r"\text{otherwise } \phi_v = 0.90,\ \Omega_v = 1.67: \quad h/t_w \le 1.10\sqrt{\frac{k_v E}{F_y}}: \ C_{v1} = 1.0",
            r"h/t_w > 1.10\sqrt{\frac{k_v E}{F_y}}: \quad C_{v1} = \frac{1.10\sqrt{k_v E/F_y}}{h/t_w}",
            r"k_v = 5.34 \text{ (no stiffeners or } a/h > 3\text{)};\quad k_v = 5 + \frac{5}{(a/h)^2}",
        ],
    },
    "mechanical/G-3406": {
        "group": "steel-beams",
        "slug": "g-3406-en-shear-resistance",
        "guidance": (
            "Use this for the shear resistance of a steel section to Eurocode 3. Give the shear area A_v from "
            "the section tables (or from the rules in the clause) and the yield strength. Add the design "
            "shear to get the utilization; a warning appears when the shear is above half the resistance, "
            "because the bending resistance then has to be reduced (G-3103). Slender webs need a shear "
            "buckling check to EN 1993-1-5 instead."
        ),
        "formulas_latex": [
            r"V_{pl,Rd} = \frac{A_v\,(f_y/\sqrt{3})}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-4001": {
        "group": "steel-combined",
        "slug": "g-4001-aisc-combined-axial-flexure",
        "featured_case": "G-4001-V1",
        "guidance": (
            "Use this for a beam-column or a tension member with bending to AISC 360. Give the required and "
            "available axial strengths and the required and available flexural strengths about one or both "
            "axes, all on the same LRFD or ASD basis. The available strengths come from the column check "
            "(G-2101) and the beam check (G-3001); the required moments must include second-order effects. "
            "A result of 1.0 or less passes."
        ),
        "formulas_latex": [
            r"\frac{P_r}{P_c} \ge 0.2: \quad \frac{P_r}{P_c} + \frac{8}{9}\left(\frac{M_{rx}}{M_{cx}} + \frac{M_{ry}}{M_{cy}}\right) \le 1.0",
            r"\frac{P_r}{P_c} < 0.2: \quad \frac{P_r}{2 P_c} + \left(\frac{M_{rx}}{M_{cx}} + \frac{M_{ry}}{M_{cy}}\right) \le 1.0",
        ],
    },
    "mechanical/G-4111": {
        "group": "steel-combined",
        "slug": "g-4111-en-von-mises-check",
        "guidance": (
            "Use this for an elastic stress check at one point of a steel section to Eurocode 3, for example "
            "where a web meets a flange under bending and shear, or under a patch load. Give the longitudinal, "
            "transverse and shear stresses at the point and the yield strength. It is always allowed and "
            "always safe, but for class 1 and 2 sections the plastic interaction rules usually give more."
        ),
        "formulas_latex": [
            r"\left(\frac{\sigma_x}{f_{yd}}\right)^2 + \left(\frac{\sigma_z}{f_{yd}}\right)^2 - \frac{\sigma_x}{f_{yd}}\,\frac{\sigma_z}{f_{yd}} + 3\left(\frac{\tau}{f_{yd}}\right)^2 \le 1,\quad f_{yd} = \frac{f_y}{\gamma_{M0}}",
            r"\sigma_{eq} = \sqrt{\sigma_x^2 + \sigma_z^2 - \sigma_x \sigma_z + 3\,\tau^2} \le \frac{f_y}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-4201": {
        "group": "steel-combined",
        "slug": "g-4201-gb-combined-section-strength",
        "guidance": (
            "Use this for the section strength of a member with axial force and bending to GB 50017. Give the "
            "axial force, the net area, the moment and net section modulus about the x axis and the design "
            "strength; add the y-axis moment and modulus for biaxial bending. The plasticity factors default "
            "to an I section of grade S1 to S3. A member in compression also needs the stability checks "
            "(G-4202 in the plane of bending)."
        ),
        "formulas_latex": [
            r"\sigma = \frac{N}{A_n} + \frac{M_x}{\gamma_x W_{nx}} + \frac{M_y}{\gamma_y W_{ny}} \le f",
            r"\text{I section, S1 to S3: } \gamma_x = 1.05,\ \gamma_y = 1.2;\quad \text{box section: } \gamma_x = \gamma_y = 1.05",
        ],
    },
    "mechanical/G-4202": {
        "group": "steel-combined",
        "slug": "g-4202-gb-in-plane-stability",
        "featured_case": "G-4202-V1",
        "guidance": (
            "Use this for the stability of a beam-column in its plane of bending to GB 50017. Give the axial "
            "compression, the largest moment, the gross area, the stability factor φ_x from G-2302, the "
            "slenderness λ_x, the section modulus for the compression fibre and the design strength. β_mx "
            "defaults to 1.0, the safe value for uniform moment; use 0.6 + 0.4·M_2/M_1 for end moments "
            "without transverse load. Out-of-plane stability is a separate check."
        ),
        "formulas_latex": [
            r"\frac{N}{\varphi_x A f} + \frac{\beta_{mx} M_x}{\gamma_x W_{1x}\left(1 - 0.8\,\frac{N}{N'_{Ex}}\right) f} \le 1.0",
            r"N'_{Ex} = \frac{\pi^2 E A}{1.1\,\lambda_x^2}",
        ],
    },
    "mechanical/G-3005": {
        "group": "steel-beams",
        "slug": "g-3005-aisc-minor-axis-flexure",
        "featured_case": "G-3005-P1",
        "guidance": (
            "Use this for an I shape or channel bent about its weak axis to AISC 360, for example a column with a minor-axis moment or a girt. Give the yield stress, the plastic and elastic section moduli about the minor axis, the flange slenderness b/t_f and the design basis. Nearly all rolled W shapes in 50 ksi steel have compact flanges and reach the plastic moment. There is no lateral-torsional buckling about the weak axis."
        ),
        "formulas_latex": [
            r"M_p = F_y Z_y \le 1.6\,F_y S_y,\quad \lambda_{pf} = 0.38\sqrt{E/F_y},\quad \lambda_{rf} = 1.0\sqrt{E/F_y}",
            r"b/t_f \le \lambda_{pf}:\quad M_n = M_p",
            r"\lambda_{pf} < b/t_f \le \lambda_{rf}:\quad M_n = M_p - \left(M_p - 0.7\,F_y S_y\right)\frac{b/t_f - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}}",
            r"b/t_f > \lambda_{rf}:\quad M_n = F_{cr} S_y,\quad F_{cr} = \frac{0.70\,E}{(b/t_f)^2}",
            r"\phi_b = 0.90\ \text{(LRFD)},\quad \Omega_b = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3007": {
        "group": "steel-beams",
        "slug": "g-3007-aisc-round-hss-flexure",
        "featured_case": "G-3007-V1",
        "guidance": (
            "Use this for the bending strength of a round HSS or pipe to AISC 360. Give the yield stress, the outside diameter, the design wall thickness (0.93 times nominal for A500) and the design basis; the section moduli are worked out for you. Thin walls trigger the local buckling rules, and tubes with D/t of 0.45·E/F_y or more are refused."
        ),
        "formulas_latex": [
            r"D/t < 0.45\,E/F_y,\quad Z = \frac{D^3 - (D - 2t)^3}{6},\quad S = \frac{\pi\left(D^4 - (D - 2t)^4\right)}{32\,D}",
            r"D/t \le 0.07\,E/F_y:\quad M_n = M_p = F_y Z",
            r"0.07\,E/F_y < D/t \le 0.31\,E/F_y:\quad M_n = \left(\frac{0.021\,E}{D/t} + F_y\right) S \le M_p",
            r"D/t > 0.31\,E/F_y:\quad M_n = F_{cr} S,\quad F_{cr} = \frac{0.33\,E}{D/t}",
            r"\phi_b = 0.90\ \text{(LRFD)},\quad \Omega_b = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3204": {
        "group": "steel-beams",
        "slug": "g-3204-gb-beam-overall-stability",
        "featured_case": "G-3204-V1",
        "guidance": (
            "Use this for the overall (lateral-torsional) stability check of a beam to GB 50017 once you have the overall stability factor φ_b from G-3205. Give the major-axis moment, the gross section modulus for the compression fibre, φ_b and the design strength; add the minor-axis moment and modulus for an H or I section bent in both planes. Beams whose compression flange is held by a rigid deck do not need this check."
        ),
        "formulas_latex": [
            r"\frac{M_x}{\varphi_b W_x f} \le 1.0",
            r"\frac{M_x}{\varphi_b W_x f} + \frac{M_y}{\gamma_y W_y f} \le 1.0",
        ],
    },
    "mechanical/G-3301": {
        "group": "steel-beams",
        "slug": "g-3301-elastic-critical-moment",
        "featured_case": "G-3301-V1",
        "guidance": (
            "Use this for the elastic critical moment M_cr of a beam, which Eurocode 3 needs for the lateral-torsional slenderness but does not give a formula for. Give I_z, the torsion constant, the warping constant and the length between lateral restraints. C_1 defaults to 1.0 (uniform moment, safe); set C_1 and, for loads applied above the shear centre, C_2 and the load height. Take the factors from one source consistently."
        ),
        "formulas_latex": [
            r"M_{cr} = C_1 \frac{\pi^2 E I_z}{(kL)^2}\left\{\sqrt{\left(\frac{k}{k_w}\right)^2\frac{I_w}{I_z} + \frac{(kL)^2 G I_t}{\pi^2 E I_z} + s^2} - s\right\}",
            r"s = C_2 z_g - C_3 z_j",
            r"M_{cr} = C_1 \frac{\pi^2 E I_z}{L^2}\sqrt{\frac{I_w}{I_z} + \frac{L^2 G I_t}{\pi^2 E I_z}}",
        ],
    },
    "mechanical/G-3404": {
        "group": "steel-beams",
        "slug": "g-3404-aisc-hss-shear",
        "featured_case": "G-3404-V1",
        "guidance": (
            "Use this for the shear strength of a rectangular or round HSS, or a box section, to AISC 360. Choose the shape, then give the yield stress, the design wall thickness, the design basis and the depth (rectangular) or outside diameter (round). For a round section add L_v, the distance from maximum to zero shear, if the wall is thin; without it only the length-independent buckling stress is used, which is safe."
        ),
        "formulas_latex": [
            r"V_n = 0.6\,F_y A_w C_{v2},\quad A_w = 2ht,\quad h = H - 3t,\quad k_v = 5",
            r"h/t \le 1.10\sqrt{k_v E/F_y}:\quad C_{v2} = 1.0",
            r"1.10\sqrt{k_v E/F_y} < h/t \le 1.37\sqrt{k_v E/F_y}:\quad C_{v2} = \frac{1.10\sqrt{k_v E/F_y}}{h/t}",
            r"h/t > 1.37\sqrt{k_v E/F_y}:\quad C_{v2} = \frac{1.51\,k_v E}{(h/t)^2 F_y}",
            r"V_n = \frac{F_{cr} A_g}{2}",
            r"F_{cr} = \max\left[\frac{1.60\,E}{\sqrt{L_v/D}\,(D/t)^{5/4}},\ \frac{0.78\,E}{(D/t)^{3/2}}\right] \le 0.6\,F_y",
            r"\phi_v = 0.90\ \text{(LRFD)},\quad \Omega_v = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-4101": {
        "group": "steel-combined",
        "slug": "g-4101-en-reduced-moment-resistance",
        "featured_case": "G-4101-V1",
        "guidance": (
            "Use this for the cross-section check of a class 1 or 2 I, H or rectangular hollow section under axial force and bending to Eurocode 3. Give the axial force, the area and outline dimensions, the plastic modulus about y-y and the yield strength; add the plastic modulus about z-z for the minor axis and the design moments for the biaxial criterion. Small axial forces cause no reduction. Member buckling is a separate check (G-4105)."
        ),
        "formulas_latex": [
            r"n = \frac{N_{Ed}}{N_{pl,Rd}},\quad N_{pl,Rd} = \frac{A f_y}{\gamma_{M0}},\quad a = \frac{A - 2 b t_f}{A} \le 0.5",
            r"M_{N,y,Rd} = M_{pl,y,Rd}\,\frac{1 - n}{1 - 0.5a} \le M_{pl,y,Rd}",
            r"n \le a:\quad M_{N,z,Rd} = M_{pl,z,Rd}",
            r"n > a:\quad M_{N,z,Rd} = M_{pl,z,Rd}\left[1 - \left(\frac{n - a}{1 - a}\right)^2\right]",
            r"N_{Ed} \le 0.25\,N_{pl,Rd}\ \text{and}\ N_{Ed} \le \frac{0.5\,h_w t_w f_y}{\gamma_{M0}}:\quad M_{N,y,Rd} = M_{pl,y,Rd}",
            r"N_{Ed} \le \frac{h_w t_w f_y}{\gamma_{M0}}:\quad M_{N,z,Rd} = M_{pl,z,Rd}",
            r"M_{N,y,Rd} = M_{pl,y,Rd}\,\frac{1 - n}{1 - 0.5a_w},\quad a_w = \frac{A - 2 b t_f}{A} \le 0.5",
            r"M_{N,z,Rd} = M_{pl,z,Rd}\,\frac{1 - n}{1 - 0.5a_f},\quad a_f = \frac{A - 2 h t_w}{A} \le 0.5",
            r"\left(\frac{M_{y,Ed}}{M_{N,y,Rd}}\right)^{\alpha} + \left(\frac{M_{z,Ed}}{M_{N,z,Rd}}\right)^{\beta} \le 1",
            r"\text{I section: } \alpha = 2,\ \beta = 5n \ge 1",
            r"\text{hollow section: } \alpha = \beta = \frac{1.66}{1 - 1.13\,n^2} \le 6",
        ],
    },
    "mechanical/G-4105": {
        "group": "steel-combined",
        "slug": "g-4105-en-beam-column-interaction",
        "featured_case": "G-4105-V1",
        "guidance": (
            "Use this for the buckling check of a member in compression and bending to Eurocode 3 clause 6.3.3 once you have its parts: the reduction factors χ_y and χ_z (G-2202), χ_LT (G-3104), the characteristic resistances and the interaction factors k (G-4107). It evaluates both formulae and reports the larger. χ_LT defaults to 1.0 for members that cannot buckle laterally."
        ),
        "formulas_latex": [
            r"\frac{N_{Ed}}{\chi_y N_{Rk}/\gamma_{M1}} + k_{yy}\frac{M_{y,Ed}}{\chi_{LT} M_{y,Rk}/\gamma_{M1}} + k_{yz}\frac{M_{z,Ed}}{M_{z,Rk}/\gamma_{M1}} \le 1",
            r"\frac{N_{Ed}}{\chi_z N_{Rk}/\gamma_{M1}} + k_{zy}\frac{M_{y,Ed}}{\chi_{LT} M_{y,Rk}/\gamma_{M1}} + k_{zz}\frac{M_{z,Ed}}{M_{z,Rk}/\gamma_{M1}} \le 1",
        ],
    },
    "mechanical/G-4107": {
        "group": "steel-combined",
        "slug": "g-4107-en-interaction-factors",
        "featured_case": "G-4107-V1",
        "guidance": (
            "Use this for the interaction factors of the Eurocode 3 beam-column check by method 2 (Annex B). Choose the section type, plastic or elastic properties, and whether the member is susceptible to torsional deformations (open sections that can buckle laterally are). Give the axial force and resistance, χ_y, χ_z, the two slendernesses and the C_m factors from G-4108. The results go into G-4105."
        ),
        "formulas_latex": [
            r"n_y = \frac{N_{Ed}}{\chi_y N_{Rk}/\gamma_{M1}},\quad n_z = \frac{N_{Ed}}{\chi_z N_{Rk}/\gamma_{M1}},\quad \bar{\lambda}_y,\ \bar{\lambda}_z \le 1.0",
            r"k_{yy} = C_{my}\left(1 + (\bar{\lambda}_y - 0.2)\,n_y\right),\quad k_{zy} = 0.6\,k_{yy},\quad k_{yz} = 0.6\,k_{zz}",
            r"\text{I section: } k_{zz} = C_{mz}\left(1 + (2\bar{\lambda}_z - 0.6)\,n_z\right)",
            r"\text{hollow section: } k_{zz} = C_{mz}\left(1 + (\bar{\lambda}_z - 0.2)\,n_z\right)",
            r"k_{yy} = C_{my}\left(1 + 0.6\,\bar{\lambda}_y n_y\right),\quad k_{zz} = C_{mz}\left(1 + 0.6\,\bar{\lambda}_z n_z\right)",
            r"k_{yz} = k_{zz},\quad k_{zy} = 0.8\,k_{yy}",
            r"k_{zy} = 1 - \frac{0.1\,\bar{\lambda}_z n_z}{C_{mLT} - 0.25}",
            r"\bar{\lambda}_z < 0.4:\quad k_{zy} = 0.6 + \bar{\lambda}_z \le 1 - \frac{0.1\,\bar{\lambda}_z n_z}{C_{mLT} - 0.25}",
            r"k_{zy} = 1 - \frac{0.05\,\bar{\lambda}_z n_z}{C_{mLT} - 0.25}",
        ],
    },
    "mechanical/G-4108": {
        "group": "steel-combined",
        "slug": "g-4108-en-equivalent-moment-factor",
        "featured_case": "G-4108-V1",
        "guidance": (
            "Use this for the equivalent uniform moment factor C_m of Eurocode 3 table B.3, which feeds the interaction factors of G-4107. For end moments only, give ψ. With transverse load, give ψ, the larger end moment M_h and the span moment M_s with their signs, and say whether the load is uniform or concentrated. Use the moment diagram between the braced points that matter for the factor you want."
        ),
        "formulas_latex": [
            r"C_m = 0.6 + 0.4\,\psi \ge 0.4;\qquad \text{sway mode: } C_m = 0.9",
            r"\alpha_s = M_s/M_h,\ 0 \le \alpha_s \le 1:\quad C_m = 0.2 + 0.8\,\alpha_s \ge 0.4",
            r"-1 \le \alpha_s < 0,\ \psi \ge 0,\ \text{uniform load}:\quad C_m = 0.1 - 0.8\,\alpha_s \ge 0.4",
            r"-1 \le \alpha_s < 0,\ \psi \ge 0,\ \text{concentrated load}:\quad C_m = -0.8\,\alpha_s \ge 0.4",
            r"-1 \le \alpha_s < 0,\ \psi < 0,\ \text{uniform load}:\quad C_m = 0.1(1 - \psi) - 0.8\,\alpha_s \ge 0.4",
            r"-1 \le \alpha_s < 0,\ \psi < 0,\ \text{concentrated load}:\quad C_m = -0.2\,\psi - 0.8\,\alpha_s \ge 0.4",
            r"\alpha_h = M_h/M_s,\ \text{uniform load}:\quad C_m = 0.95 + 0.05\,\alpha_h",
            r"\text{concentrated load}:\quad C_m = 0.90 + 0.10\,\alpha_h",
            r"-1 \le \alpha_h < 0,\ \psi < 0,\ \text{uniform load}:\quad C_m = 0.95 + 0.05\,\alpha_h(1 + 2\psi)",
            r"-1 \le \alpha_h < 0,\ \psi < 0,\ \text{concentrated load}:\quad C_m = 0.90 + 0.10\,\alpha_h(1 + 2\psi)",
        ],
    },
    "mechanical/G-4203": {
        "group": "steel-combined",
        "slug": "g-4203-gb-out-of-plane",
        "featured_case": "G-4203-V1",
        "guidance": (
            "Use this for the stability of a beam-column out of its plane of bending to GB 50017. Give the axial compression, the largest moment in the segment, the gross area, φ_y from G-2302, the beam overall stability factor φ_b from G-3205, the section modulus for the compression fibre, the design strength and whether the section is open or closed. β_tx defaults to 1.0, the safe value; G-4204 gives smaller values for end moments."
        ),
        "formulas_latex": [
            r"\frac{N}{\varphi_y A f} + \eta\,\frac{\beta_{tx} M_x}{\varphi_b W_{1x} f} \le 1.0",
            r"\eta = 1.0\ \text{(open sections)},\quad \eta = 0.7\ \text{(closed sections)}",
        ],
    },
    "mechanical/G-4204": {
        "group": "steel-combined",
        "slug": "g-4204-gb-equivalent-moment-factors",
        "featured_case": "G-4204-V1",
        "guidance": (
            "Use this for the equivalent moment factors of the GB 50017 beam-column checks (G-4202 and G-4203), for members held at both ends or columns of non-sway frames. For end moments only, give the ratio M_2/M_1 (negative for reverse curvature). For a single midspan load or uniform load without end moments, give the axial force and the elastic critical force. Combinations of end moments and transverse load are not covered."
        ),
        "formulas_latex": [
            r"\beta_{mx} = 0.6 + 0.4\,\frac{M_2}{M_1},\quad \beta_{tx} = 0.65 + 0.35\,\frac{M_2}{M_1}",
            r"\beta_{mx} = 1 - 0.36\,\frac{N}{N_{cr}},\quad \beta_{tx} = 1.0",
            r"\beta_{mx} = 1 - 0.18\,\frac{N}{N_{cr}},\quad \beta_{tx} = 1.0",
        ],
    },
    "mechanical/G-2102": {
        "group": "steel-columns",
        "slug": "g-2102-aisc-torsional-buckling",
        "featured_case": "G-2102-V1",
        "guidance": (
            "Use this for a column that can twist: a doubly symmetric member whose torsional unbraced length is longer than its lateral one, a cruciform or built-up section, or a tee or double angle, which buckle by bending and twisting together. Give the torsion and warping constants, the torsional effective length and, by symmetry type, the second moments of area or r̄_o, H and L_cy/r_y. Check flexural buckling too (G-2101) and use the smaller strength."
        ),
        "formulas_latex": [
            r"F_e = \frac{\pi^2 E C_w/L_{cz}^2 + G J}{I_x + I_y}",
            r"F_e = \frac{F_{ey} + F_{ez}}{2H}\left[1 - \sqrt{1 - \frac{4 F_{ey} F_{ez} H}{(F_{ey} + F_{ez})^2}}\right]",
            r"F_{ey} = \frac{\pi^2 E}{(L_{cy}/r_y)^2},\quad F_{ez} = \frac{\pi^2 E C_w/L_{cz}^2 + G J}{A_g \bar{r}_o^2}",
            r"\frac{F_y}{F_e} \le 2.25:\ F_{cr} = 0.658^{F_y/F_e} F_y;\qquad \text{otherwise } F_{cr} = 0.877\,F_e",
            r"P_n = F_{cr} A_g,\quad \phi_c = 0.90\ \text{(LRFD)},\quad \Omega_c = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-2103": {
        "group": "steel-columns",
        "slug": "g-2103-aisc-single-angle-compression",
        "featured_case": "G-2103-V1",
        "guidance": (
            "Use this for a single angle used as a truss web member and connected through one leg at each end, to AISC 360. Give L/r_a about the axis parallel to the connected leg, the area, the yield stress, the kind of truss and which leg is connected. The modified slenderness covers the end eccentricity, so no separate bending check is needed. Members with an effective slenderness above 200 are refused."
        ),
        "formulas_latex": [
            r"L/r_a \le 80:\ \frac{L_c}{r} = 72 + 0.75\,\frac{L}{r_a};\qquad L/r_a > 80:\ \frac{L_c}{r} = 32 + 1.25\,\frac{L}{r_a}",
            r"L/r_a \le 75:\ \frac{L_c}{r} = 60 + 0.8\,\frac{L}{r_a};\qquad L/r_a > 75:\ \frac{L_c}{r} = 45 + \frac{L}{r_a}",
            r"+\,4\left[\left(\frac{b_l}{b_s}\right)^2 - 1\right],\quad \frac{L_c}{r} \ge 0.95\,\frac{L}{r_z}",
            r"+\,6\left[\left(\frac{b_l}{b_s}\right)^2 - 1\right],\quad \frac{L_c}{r} \ge 0.82\,\frac{L}{r_z}",
            r"F_e = \frac{\pi^2 E}{(L_c/r)^2}",
            r"\frac{F_y}{F_e} \le 2.25:\ F_{cr} = 0.658^{F_y/F_e} F_y;\qquad \text{otherwise } F_{cr} = 0.877\,F_e",
            r"P_n = F_{cr} A_g,\quad \phi_c = 0.90\ \text{(LRFD)},\quad \Omega_c = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3002": {
        "group": "steel-beams",
        "slug": "g-3002-aisc-flange-local-buckling",
        "featured_case": "G-3002-V1",
        "guidance": (
            "Use this for an I-shaped beam whose flanges are not compact, to AISC 360: a few light rolled W shapes in 50 ksi steel and many welded girders. Give the yield stress, Z_x, S_x, the flange slenderness b_f/2t_f, the web slenderness and whether the shape is rolled or built-up. The result is the strength for flange local buckling only; compare it with lateral-torsional buckling from G-3001 and use the smaller."
        ),
        "formulas_latex": [
            r"\lambda = \frac{b_f}{2 t_f},\quad \lambda_{pf} = 0.38\sqrt{E/F_y},\quad k_c = \frac{4}{\sqrt{h/t_w}},\ 0.35 \le k_c \le 0.76",
            r"\text{rolled: } \lambda_{rf} = 1.0\sqrt{E/F_y};\qquad \text{built-up: } \lambda_{rf} = 0.95\sqrt{\frac{k_c E}{0.7\,F_y}}",
            r"\lambda \le \lambda_{pf}:\quad M_n = M_p = F_y Z_x",
            r"\lambda_{pf} < \lambda \le \lambda_{rf}:\quad M_n = M_p - \left(M_p - 0.7\,F_y S_x\right)\frac{\lambda - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}}",
            r"\lambda > \lambda_{rf}:\quad M_n = \frac{0.9\,E k_c S_x}{\lambda^2}",
            r"\phi_b = 0.90\ \text{(LRFD)},\quad \Omega_b = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3006": {
        "group": "steel-beams",
        "slug": "g-3006-aisc-box-flexure",
        "featured_case": "G-3006-V1",
        "guidance": (
            "Use this for the bending strength of a square or rectangular HSS or a welded box to AISC 360. Give the section type, the yield stress, the plastic and elastic moduli about the axis of bending, and the b/t of the compression flange and h/t of the webs (both tabulated in the Manual). Compact walls reach the plastic moment; noncompact walls are reduced. Sections with slender walls are refused."
        ),
        "formulas_latex": [
            r"M_p = F_y Z",
            r"\lambda_{pf} = 1.12\sqrt{E/F_y},\ \lambda_{rf} = 1.40\sqrt{E/F_y}\ \text{(HSS)},\ 1.49\sqrt{E/F_y}\ \text{(box)};\quad \lambda_{pw} = 2.42\sqrt{E/F_y},\ \lambda_{rw} = 5.70\sqrt{E/F_y}",
            r"M_n = M_p - \left(M_p - F_y S\right)\frac{b/t_f - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}} \le M_p",
            r"b/t_f \le \lambda_{pf},\ h/t_w \le \lambda_{pw}:\quad M_n = M_p",
            r"M_n = M_p - \left(M_p - F_y S\right)\frac{h/t_w - \lambda_{pw}}{\lambda_{rw} - \lambda_{pw}} \le M_p",
            r"\phi_b = 0.90\ \text{(LRFD)},\quad \Omega_b = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3102": {
        "group": "steel-beams",
        "slug": "g-3102-en-flange-fastener-holes",
        "featured_case": "G-3102-V1",
        "guidance": (
            "Use this to decide whether bolt holes in the tension flange of a beam reduce its bending resistance to Eurocode 3. Give the gross and net areas of the tension flange and the yield and ultimate strengths. A ratio of 1.0 or more means the holes may be ignored. Higher grades, with a low f_u/f_y, fail this check with very little hole area."
        ),
        "formulas_latex": [
            r"\frac{A_{f,net}\,0.9\,f_u}{\gamma_{M2}} \ge \frac{A_f f_y}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-3208": {
        "group": "steel-beams",
        "slug": "g-3208-gb-approximate-stability-factor",
        "featured_case": "G-3208-V1",
        "guidance": (
            "Use this for a quick overall stability factor φ_b of an I-section member in uniform bending to GB 50017, mainly for the out-of-plane check of beam-columns (G-4203). Give λ_y about the weak axis and the yield strength of the grade; for unequal flanges add W_1x, the area, the depth and α_b. It applies up to λ_y = 120·ε_k and needs no correction for values above 0.6."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{235/f_y},\quad \lambda_y \le 120\,\varepsilon_k",
            r"\varphi_b = 1.07 - \frac{\lambda_y^2}{44000\,\varepsilon_k^2} \le 1.0",
            r"\varphi_b = 1.07 - \frac{W_{1x}}{(2\alpha_b + 0.1) A h}\cdot\frac{\lambda_y^2}{14000\,\varepsilon_k^2} \le 1.0",
        ],
    },
    "mechanical/G-3302": {
        "group": "steel-beams",
        "slug": "g-3302-c1-moment-factor",
        "featured_case": "G-3302-V1",
        "guidance": (
            "Use this for the factors C_1 and C_2 that go into the elastic critical moment (G-3301). For a segment with end moments only, give ψ; for uniform load or a central point load, choose the support condition. The values are those of ENV 1993-1-1 Annex F for ends free to rotate in plan; other sources differ by a percent or so."
        ),
        "formulas_latex": [
            r"C_1 = 1.88 - 1.40\,\psi + 0.52\,\psi^2 \le 2.70,\quad C_2 = 0",
            r"\text{uniform load, simple span: } C_1 = 1.132,\ C_2 = 0.459",
            r"\text{central point load, simple span: } C_1 = 1.365,\ C_2 = 0.553",
            r"\text{uniform load, fixed ends: } C_1 = 1.285,\ C_2 = 1.562",
            r"\text{central point load, fixed ends: } C_1 = 1.565,\ C_2 = 1.267",
        ],
    },
    "mechanical/G-3402": {
        "group": "steel-beams",
        "slug": "g-3402-aisc-tension-field-shear",
        "featured_case": "G-3402-V1",
        "guidance": (
            "Use this for an interior web panel of a plate girder with transverse stiffeners at a/h of 3 or less, to AISC 360, when you want to count the post-buckling strength. Give the yield stress, depth, web thickness, h/t_w, a/h and whether the flange proportions meet the three limits. End panels are not covered; check those with G-3401."
        ),
        "formulas_latex": [
            r"A_w = d\,t_w,\quad k_v = 5 + \frac{5}{(a/h)^2}",
            r"h/t_w \le 1.10\sqrt{k_v E/F_y}:\quad V_n = 0.6\,F_y A_w",
            r"V_n = 0.6\,F_y A_w\left[C_{v2} + \frac{1 - C_{v2}}{1.15\sqrt{1 + (a/h)^2}}\right]",
            r"V_n = 0.6\,F_y A_w\left[C_{v2} + \frac{1 - C_{v2}}{1.15\left(a/h + \sqrt{1 + (a/h)^2}\right)}\right]",
            r"C_{v2} = \frac{1.10\sqrt{k_v E/F_y}}{h/t_w}",
            r"C_{v2} = \frac{1.51\,k_v E}{(h/t_w)^2 F_y}",
            r"\phi_v = 0.90\ \text{(LRFD)},\quad \Omega_v = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-4102": {
        "group": "steel-combined",
        "slug": "g-4102-en-elastic-interaction",
        "featured_case": "G-4102-V1",
        "guidance": (
            "Use this for the cross-section check of a class 3 section under axial force and bending to Eurocode 3. Give the axial force, the moments, the area, the elastic section moduli and the yield strength. The stresses are added at the worst corner. Class 1 and 2 sections can use the plastic rules of G-4101 instead; member buckling is a separate check."
        ),
        "formulas_latex": [
            r"\sigma_{x,Ed} = \frac{N_{Ed}}{A} + \frac{M_{y,Ed}}{W_{el,y}} + \frac{M_{z,Ed}}{W_{el,z}}",
            r"\sigma_{x,Ed} \le \frac{f_y}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-2108": {
        "group": "steel-columns",
        "slug": "g-2108-aisc-elastic-buckling-stress",
        "featured_case": "G-2108-V1",
        "guidance": (
            "Use this when you have the elastic buckling load of a column from a frame or finite element buckling analysis and want the AISC 360 critical stress that goes with it, or to see from L_c/r whether a member buckles inelastically or elastically. Give the yield stress and either L_c/r or the buckling load with the gross area. The available strength follows as φ_c·F_cr·A_g (G-2101)."
        ),
        "formulas_latex": [
            r"F_e = \frac{\pi^2 E}{(L_c/r)^2}\quad\text{or}\quad F_e = \frac{P_e}{A_g}",
            r"\frac{F_y}{F_e} \le 2.25:\quad F_{cr} = 0.658^{F_y/F_e}\,F_y",
            r"\frac{F_y}{F_e} > 2.25:\quad F_{cr} = 0.877\,F_e",
        ],
    },
    "mechanical/G-3405": {
        "group": "steel-beams",
        "slug": "g-3405-aisc-weak-axis-shear",
        "featured_case": "G-3405-V1",
        "guidance": (
            "Use this for an I-shaped member or a tee that carries shear across its weak axis, parallel to the flanges, to AISC 360. Give the yield stress, the flange width and thickness, the shape and the design basis. The flanges of rolled shapes always reach shear yielding; very thin welded flanges are reduced for buckling."
        ),
        "formulas_latex": [
            r"V_n = n\,0.6\,F_y\,b_f\,t_f\,C_{v2},\quad n = 2\ \text{(I-shape)},\ 1\ \text{(tee)}",
            r"C_{v2}\ \text{from G2.2 with}\ \frac{h}{t_w} = \frac{b_f}{2 t_f},\quad k_v = 1.2",
            r"\frac{b_f}{2 t_f} \le 1.10\sqrt{k_v E/F_y}:\quad C_{v2} = 1.0",
            r"\phi_v = 0.90\ \text{(LRFD)},\quad \Omega_v = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3407": {
        "group": "steel-beams",
        "slug": "g-3407-en-elastic-shear-stress",
        "featured_case": "G-3407-V1",
        "guidance": (
            "Use this for an elastic shear check at one point of a cross-section to Eurocode 3, where the plastic shear resistance of clause 6.2.6(2) does not apply. Give the shear force, the first moment of area of the part beyond the point, the second moment of area, the thickness there and the yield strength. A result of 1.0 or less passes."
        ),
        "formulas_latex": [
            r"\tau_{Ed} = \frac{V_{Ed}\,S}{I\,t}",
            r"\frac{\tau_{Ed}}{f_y/(\sqrt{3}\,\gamma_{M0})} \le 1.0",
        ],
    },
    "mechanical/G-3408": {
        "group": "steel-beams",
        "slug": "g-3408-web-shear-buckling-limit",
        "featured_case": "G-3408-V1",
        "guidance": (
            "Use this to see whether a beam web without intermediate stiffeners needs a shear buckling check. Choose the rule (Eurocode 3, AISC 360 for rolled I-shapes or for other webs, or GB 50017) and give the yield strength; add the web slenderness to compare it with the limit. Above the limit, use the shear buckling rules of the same standard."
        ),
        "formulas_latex": [
            r"\text{EN 1993-1-1:}\quad \frac{h_w}{t_w} \le \frac{72\,\varepsilon}{\eta},\quad \varepsilon = \sqrt{235/f_y}",
            r"\text{AISC 360, rolled I-shapes:}\quad \frac{h}{t_w} \le 2.24\sqrt{E/F_y}",
            r"\text{AISC 360, other unstiffened webs:}\quad \frac{h}{t_w} \le 1.10\sqrt{5.34\,E/F_y}",
            r"\text{GB 50017:}\quad \frac{h_0}{t_w} \le 80\,\varepsilon_k,\quad \varepsilon_k = \sqrt{235/f_y}",
        ],
    },
    "mechanical/G-3409": {
        "group": "steel-beams",
        "slug": "g-3409-flange-web-shear-flow",
        "featured_case": "G-3409-V1",
        "guidance": (
            "Use this to size the welds or fasteners that join a flange or cover plate to the rest of a built-up beam. Give the shear force, the first moment of area of the connected part about the neutral axis and the second moment of area of the whole section. Add the number of weld lines or fastener rows, and a spacing to get the force per fastener."
        ),
        "formulas_latex": [
            r"q = \frac{V\,Q}{I}",
            r"\text{per line:}\quad \frac{q}{n}",
            r"\text{per connector:}\quad \frac{q\,s}{n}",
        ],
    },
    "mechanical/G-3501": {
        "group": "steel-beams",
        "slug": "g-3501-aisc-hss-torsion",
        "featured_case": "G-3501-V1",
        "guidance": (
            "Use this for the torsional strength of a round or rectangular HSS to AISC 360. Give the shape, the yield stress, the design wall thickness and the design basis; for a round HSS add the diameter and member length, for a rectangular one the outside width and height and the h/t of the longer wall. Torsion combined with other forces needs the interaction of section H3.2."
        ),
        "formulas_latex": [
            r"T_n = F_{cr}\,C",
            r"\text{round:}\quad C = \frac{\pi (D - t)^2 t}{2}",
            r"F_{cr} = \max\left[\frac{1.23\,E}{\sqrt{L/D}\,(D/t)^{5/4}},\ \frac{0.60\,E}{(D/t)^{3/2}}\right] \le 0.6\,F_y",
            r"\text{rectangular:}\quad C = 2 (B - t)(H - t)\,t - 4.5\,(4 - \pi)\,t^3",
            r"\frac{h}{t} \le 2.45\sqrt{E/F_y}:\quad F_{cr} = 0.6\,F_y",
            r"2.45\sqrt{E/F_y} < \frac{h}{t} \le 3.07\sqrt{E/F_y}:\quad F_{cr} = \frac{0.6\,F_y \cdot 2.45\sqrt{E/F_y}}{h/t}",
            r"3.07\sqrt{E/F_y} < \frac{h}{t} \le 260:\quad F_{cr} = \frac{0.458\,\pi^2 E}{(h/t)^2}",
            r"\phi_T = 0.90\ \text{(LRFD)},\quad \Omega_T = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3509": {
        "group": "steel-beams",
        "slug": "g-3509-closed-section-torsion",
        "featured_case": "G-3509-V1",
        "guidance": (
            "Use this for a welded box or any single-cell hollow section with a uniform wall under torque. Give the torque, the area enclosed by the mid-line of the wall, the wall thickness and the length of the mid-line. It returns the shear flow, the shear stress, the torsion constant and the twist per metre; add the yield strength to compare the stress with shear yield."
        ),
        "formulas_latex": [
            r"q = \frac{T}{2 A_m}",
            r"\tau = \frac{q}{t}",
            r"I_t = \frac{4 A_m^2\,t}{p}",
            r"\text{twist per unit length} = \frac{T}{G\,I_t}",
        ],
    },
    "mechanical/G-3606": {
        "group": "steel-beams",
        "slug": "g-3606-biaxial-bending-stress",
        "featured_case": "G-3606-V1",
        "guidance": (
            "Use this for a beam bent about both principal axes at once, such as a purlin on a roof slope or a girder with lateral load. Give the two moments, the elastic section moduli and the second moments of area. Add the two deflection components to get the resultant, and the yield strength to compare with the largest stress."
        ),
        "formulas_latex": [
            r"\sigma_{max} = \frac{M_x}{W_x} + \frac{M_y}{W_y}",
            r"\tan\beta = \frac{M_y}{M_x}\cdot\frac{I_x}{I_y}",
            r"\delta = \sqrt{\delta_1^2 + \delta_2^2}",
        ],
    },
    "mechanical/G-4104": {
        "group": "steel-combined",
        "slug": "g-4104-en-linear-interaction",
        "featured_case": "G-4104-V1",
        "guidance": (
            "Use this for a quick, safe cross-section check under axial force and bending to Eurocode 3 when you already have the three design resistances. Give the design axial force and moments and the matching resistances. A sum of 1.0 or less passes; a section that fails may still pass the more exact check of clause 6.2.9 (G-4101, G-4102)."
        ),
        "formulas_latex": [
            r"\frac{N_{Ed}}{N_{Rd}} + \frac{M_{y,Ed}}{M_{y,Rd}} + \frac{M_{z,Ed}}{M_{z,Rd}} \le 1",
        ],
    },
    "mechanical/G-2005": {
        "group": "steel-columns",
        "slug": "g-2005-aisc-threaded-rod-tension",
        "featured_case": "G-2005-V1",
        "guidance": (
            "Use this for a round rod in tension to AISC 360: hangers, sag rods, tie rods and rod bracing. Give the body diameter, the yield and tensile strengths, whether the rod is threaded, and the design basis. For a threaded rod the smaller of body yielding and the threaded-part strength governs. Fittings such as clevises and turnbuckles are rated separately."
        ),
        "formulas_latex": [
            r"A_b = \frac{\pi d^2}{4}",
            r"\text{yielding:}\quad P_n = F_y A_b,\quad \phi_t = 0.90,\quad \Omega_t = 1.67",
            r"\text{threads:}\quad R_n = 0.75\,F_u A_b,\quad \phi = 0.75,\quad \Omega = 2.00",
        ],
    },
    "mechanical/G-2104": {
        "group": "steel-columns",
        "slug": "g-2104-aisc-built-up-slenderness",
        "featured_case": "G-2104-V1",
        "guidance": (
            "Use this for a double angle, double channel or other built-up strut to AISC 360 when it buckles about the axis that shears its intermediate connectors. Give the slenderness of the member as a unit, a/r_i of one component between connectors, the kind of connector and the shape. Use the modified slenderness in the column check (G-2101), and keep the spacing ratio at or below 1.0."
        ),
        "formulas_latex": [
            r"\text{snug-tight bolts:}\quad \left(\frac{L_c}{r}\right)_m = \sqrt{\left(\frac{L_c}{r}\right)_o^2 + \left(\frac{a}{r_i}\right)^2}",
            r"\text{welded or pretensioned},\ \frac{a}{r_i} \le 40:\quad \left(\frac{L_c}{r}\right)_m = \left(\frac{L_c}{r}\right)_o",
            r"\frac{a}{r_i} > 40:\quad \left(\frac{L_c}{r}\right)_m = \sqrt{\left(\frac{L_c}{r}\right)_o^2 + \left(\frac{K_i\,a}{r_i}\right)^2}",
            r"\frac{a}{r_i} \le 0.75 \times \text{governing slenderness of the member}",
        ],
    },
    "mechanical/G-2205": {
        "group": "steel-columns",
        "slug": "g-2205-en-angle-effective-slenderness",
        "featured_case": "G-2205-V1",
        "guidance": (
            "Use this for a single angle used as a web or bracing member with each end welded or fixed by at least two bolts, to Eurocode 3. Give the non-dimensional slenderness about the v-v axis and, where they can govern, about the y-y and z-z axes. Use the largest effective slenderness with the buckling curve for angles (G-2202)."
        ),
        "formulas_latex": [
            r"\bar{\lambda}_{eff,v} = 0.35 + 0.7\,\bar{\lambda}_v",
            r"\bar{\lambda}_{eff,y} = 0.50 + 0.7\,\bar{\lambda}_y",
            r"\bar{\lambda}_{eff,z} = 0.50 + 0.7\,\bar{\lambda}_z",
        ],
    },
    "mechanical/G-3010": {
        "group": "steel-beams",
        "slug": "g-3010-aisc-bar-flexure",
        "featured_case": "G-3010-V1",
        "guidance": (
            "Use this for a solid rectangular bar or round in bending to AISC 360, for example a plate loaded on edge. Give the shape and axis, the yield stress, the depth in the plane of bending and the thickness; for a bar on edge also the unbraced length. A deep thin bar loses strength to lateral-torsional buckling as L_b·d/t² grows."
        ),
        "formulas_latex": [
            r"M_p = F_y Z \le 1.5\,F_y S_x\ \text{(rectangular)},\ 1.6\,F_y S_x\ \text{(round)},\quad M_y = F_y S_x",
            r"\text{rectangular: } S_x = \frac{t d^2}{6},\ Z = \frac{t d^2}{4};\qquad \text{round: } S = \frac{\pi d^3}{32},\ Z = \frac{d^3}{6}",
            r"\frac{L_b d}{t^2} \le \frac{0.08\,E}{F_y}:\quad M_n = M_p",
            r"\frac{0.08\,E}{F_y} < \frac{L_b d}{t^2} \le \frac{1.9\,E}{F_y}:\quad M_n = C_b\left[1.52 - 0.274\,\frac{L_b d}{t^2}\,\frac{F_y}{E}\right] M_y \le M_p",
            r"\frac{L_b d}{t^2} > \frac{1.9\,E}{F_y}:\quad M_n = F_{cr} S_x \le M_p,\quad F_{cr} = \frac{1.9\,E\,C_b}{L_b d/t^2}",
            r"\phi_b = 0.90\ \text{(LRFD)},\quad \Omega_b = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3012": {
        "group": "steel-beams",
        "slug": "g-3012-aisc-flange-holes",
        "featured_case": "G-3012-V1",
        "guidance": (
            "Use this when a beam has standard, oversized or lengthwise slotted bolt holes in its tension flange, to AISC 360. Give the yield and tensile strengths, the gross and net areas of the tension flange and the elastic section modulus. A ratio of 1.0 or more means the holes can be ignored; below 1.0 the strength at the holes is capped and returned."
        ),
        "formulas_latex": [
            r"F_u A_{fn} \ge Y_t F_y A_{fg}:\quad \text{tensile rupture does not apply}",
            r"\text{otherwise:}\quad M_n = \frac{F_u A_{fn}}{A_{fg}}\,S_x",
            r"Y_t = 1.0\ \text{for}\ F_y/F_u \le 0.8,\quad 1.1\ \text{otherwise}",
            r"\phi_b = 0.90\ \text{(LRFD)},\quad \Omega_b = 1.67\ \text{(ASD)}",
        ],
    },
    "mechanical/G-3109": {
        "group": "steel-beams",
        "slug": "g-3109-en-biaxial-bending",
        "featured_case": "G-3109-V1",
        "guidance": (
            "Use this for the cross-section check of a class 1 or 2 section bent about both axes to Eurocode 3. Give the shape, the two design moments, the two moment resistances already reduced for axial force (G-4101), and n = N_Ed/N_pl,Rd. A result of 1.0 or less passes."
        ),
        "formulas_latex": [
            r"\left[\frac{M_{y,Ed}}{M_{N,y,Rd}}\right]^{\alpha} + \left[\frac{M_{z,Ed}}{M_{N,z,Rd}}\right]^{\beta} \le 1",
            r"\text{I and H sections:}\quad \alpha = 2,\quad \beta = 5n \ge 1",
            r"\text{circular hollow sections:}\quad \alpha = \beta = 2",
            r"\text{rectangular hollow sections:}\quad \alpha = \beta = \frac{1.66}{1 - 1.13\,n^2} \le 6",
        ],
    },
    "mechanical/G-3502": {
        "group": "steel-beams",
        "slug": "g-3502-aisc-hss-combined-torsion",
        "featured_case": "G-3502-V1",
        "guidance": (
            "Use this for an HSS that carries torsion together with shear, bending about one or both axes and perhaps axial force, to AISC 360. Give each required strength with its available strength, all LRFD or all ASD: torsion from G-3501, shear from G-3404, flexure from G-3006 or G-3007. A result of 1.0 or less passes."
        ),
        "formulas_latex": [
            r"\left(\frac{P_r}{P_c} + \frac{M_{rx}}{M_{cx}} + \frac{M_{ry}}{M_{cy}}\right) + \left(\frac{V_r}{V_c} + \frac{T_r}{T_c}\right)^2 \le 1.0",
        ],
    },
    "mechanical/G-3506": {
        "group": "steel-beams",
        "slug": "g-3506-torsion-characteristic-length",
        "featured_case": "G-3506-V1",
        "guidance": (
            "Use this as the first step of a torsion check of an I-beam or channel: it tells how the section carries torque. Give the warping constant and the torsion constant, and the member length to get L/a. Short members (small L/a) resist torque by bending of the flanges, long ones by St Venant shear."
        ),
        "formulas_latex": [
            r"a = \sqrt{\frac{E\,C_w}{G\,J}}",
            r"L/a",
        ],
    },
    "mechanical/G-3601": {
        "group": "steel-beams",
        "slug": "g-3601-single-span-beam-formulas",
        "featured_case": "G-3601-V1",
        "guidance": (
            "Use this for the design moment, shear and deflection of a single-span beam. Choose the support and load case, give the span and the load, and add E and I to get the deflection. Moments at a built-in support and in the span are reported separately."
        ),
        "formulas_latex": [
            r"\text{simple, uniform:}\quad M = \frac{wL^2}{8},\quad V = \frac{wL}{2},\quad \delta = \frac{5wL^4}{384EI}",
            r"\text{simple, point at midspan:}\quad M = \frac{PL}{4},\quad V = \frac{P}{2},\quad \delta = \frac{PL^3}{48EI}",
            r"\text{simple, point at } a\ (b = L - a):\quad M = \frac{Pab}{L},\quad V = \frac{P\max(a,b)}{L}",
            r"\delta = \frac{P\,m\,(L^2 - m^2)^{3/2}}{9\sqrt{3}\,EIL},\quad m = \min(a,b)",
            r"\text{cantilever, uniform:}\quad M = \frac{wL^2}{2},\quad V = wL,\quad \delta = \frac{wL^4}{8EI}",
            r"\text{cantilever, point at end:}\quad M = PL,\quad V = P,\quad \delta = \frac{PL^3}{3EI}",
            r"\text{fixed, uniform:}\quad M = \frac{wL^2}{12}\ \text{(supports)},\ \frac{wL^2}{24}\ \text{(span)},\quad \delta = \frac{wL^4}{384EI}",
            r"\text{fixed, point at midspan:}\quad M = \frac{PL}{8},\quad V = \frac{P}{2},\quad \delta = \frac{PL^3}{192EI}",
            r"\text{propped, uniform:}\quad M = \frac{wL^2}{8},\ \frac{9wL^2}{128},\quad V = \frac{5wL}{8},\quad \delta = \frac{wL^4}{184.6\,EI}",
            r"\text{propped, point at midspan:}\quad M = \frac{3PL}{16},\ \frac{5PL}{32},\quad V = \frac{11P}{16}",
            r"\text{propped, point at midspan:}\quad \delta = \frac{PL^3}{48\sqrt{5}\,EI}",
        ],
    },
    "mechanical/G-3107": {
        "group": "steel-beams",
        "slug": "g-3107-en-ltb-exemption",
        "featured_case": "G-3107-V1",
        "guidance": (
            "Use this before a lateral-torsional buckling check to Eurocode 3, to see whether the check is needed at all. Give the section modulus used for the bending resistance, the yield strength and the elastic critical moment of the segment (G-3301); add the design moment to use the second condition. A slenderness ratio of 1.0 or less, or a moment ratio of 1.0 or less, means only the cross-section check applies."
        ),
        "formulas_latex": [
            r"\bar{\lambda}_{LT} = \sqrt{\frac{W_y f_y}{M_{cr}}}",
            r"\bar{\lambda}_{LT} \le \bar{\lambda}_{LT,0}",
            r"\text{or}\quad \frac{M_{Ed}}{M_{cr}} \le \bar{\lambda}_{LT,0}^{\,2}",
        ],
    },
    "mechanical/G-3210": {
        "group": "steel-beams",
        "slug": "g-3210-gb-box-beam-stability",
        "featured_case": "G-3210-V1",
        "guidance": (
            "Use this for a simply supported box beam to GB 50017, to see whether its overall stability has to be calculated. Give the depth, the width between the webs and the yield strength of the grade; add the unbraced length to get a utilization. Both the depth ratio and the length ratio have to be within their limits. The limits are written from memory of the standard and should be checked against the text."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{\frac{235}{f_y}}",
            r"\frac{h}{b_0} \le 6",
            r"\frac{l_1}{b_0} \le 95\,\varepsilon_k^2,\qquad l_{1,max} = 95\,\varepsilon_k^2\,b_0",
        ],
    },
    "mechanical/G-3504": {
        "group": "steel-beams",
        "slug": "g-3504-en-torsion-shear",
        "featured_case": "G-3504-V1",
        "guidance": (
            "Use this for a member under torsion to Eurocode 3. Give the kind of section, the shear stress from St Venant torsion (and from warping torsion for a channel), the plastic shear resistance and the yield strength. It returns the shear resistance left after torsion; add the design shear and the torsional moment with its resistance to get the utilizations."
        ),
        "formulas_latex": [
            r"\tau_y = \frac{f_y/\sqrt{3}}{\gamma_{M0}},\qquad \frac{T_{Ed}}{T_{Rd}} \le 1.0,\qquad \frac{V_{Ed}}{V_{pl,T,Rd}} \le 1.0",
            r"\text{I or H section:}\quad V_{pl,T,Rd} = \sqrt{1 - \frac{\tau_{t,Ed}}{1.25\,\tau_y}}\;V_{pl,Rd}",
            r"\text{channel:}\quad V_{pl,T,Rd} = \left[\sqrt{1 - \frac{\tau_{t,Ed}}{1.25\,\tau_y}} - \frac{\tau_{w,Ed}}{\tau_y}\right] V_{pl,Rd}",
            r"\text{hollow section:}\quad V_{pl,T,Rd} = \left[1 - \frac{\tau_{t,Ed}}{\tau_y}\right] V_{pl,Rd}",
        ],
    },
    "mechanical/G-3507": {
        "group": "steel-beams",
        "slug": "g-3507-flange-equivalent-bending",
        "featured_case": "G-3507-V1",
        "guidance": (
            "Use this for a first, safe-side estimate of the stress that torsion causes in an I-beam, for example under a load that sits off the web. Choose the load case, give the torque, the span and the flange dimensions, and add the stress from vertical bending to get the total at the flange tip. For long beams the estimate is very conservative."
        ),
        "formulas_latex": [
            r"h_o = h - t_f,\qquad F_f = \frac{T}{h_o}",
            r"\text{torque at midspan:}\quad M_f = \frac{F_f L}{4}",
            r"\text{uniform torque (total } T\text{):}\quad M_f = \frac{F_f L}{8}",
            r"\text{cantilever, torque at the end:}\quad M_f = F_f L",
            r"\sigma_w = \frac{M_f}{t_f b_f^2/6}",
        ],
    },
    "mechanical/G-3602": {
        "group": "steel-beams",
        "slug": "g-3602-equal-span-continuous-beam",
        "featured_case": "G-3602-V1",
        "guidance": (
            "Use this for a continuous beam of 2 to 5 equal spans under uniform load. Give the number of spans, the span, the dead load on all spans and the live load, which is placed on whichever spans give the worst value of each result. Add E and I to get the largest deflection. For unequal spans use G-3603."
        ),
        "formulas_latex": [
            r"\text{envelope of all live-load patterns}",
            r"\text{two spans, all loaded:}\quad M_s = 0.125\,wL^2,\quad M_f = 0.0703\,wL^2",
            r"\text{three spans, all loaded:}\quad M_s = 0.100\,wL^2,\quad M_f = 0.080\,wL^2",
            r"\text{largest reaction, all loaded:}\quad 1.25\,wL\ \text{(two spans)},\quad 1.10\,wL\ \text{(three spans)}",
        ],
    },
    "mechanical/G-3603": {
        "group": "steel-beams",
        "slug": "g-3603-three-moment-continuous-beam",
        "featured_case": "G-3603-V1",
        "guidance": (
            "Use this for a continuous beam with unequal spans or different uniform loads on each span. List the spans from one end to the other with the length and the load of each. Add E and I to get the largest deflection. A negative smallest reaction means the beam lifts off a support. Loads stay where you put them: run the patterns yourself, or use G-3602 for equal spans."
        ),
        "formulas_latex": [
            r"M_{k-1} L_k + 2 M_k (L_k + L_{k+1}) + M_{k+1} L_{k+1} = -\frac{w_k L_k^3 + w_{k+1} L_{k+1}^3}{4}",
            r"M_0 = M_n = 0",
            r"\text{left shear of span } k:\quad V = \frac{w_k L_k}{2} + \frac{M_k - M_{k-1}}{L_k}",
            r"\text{span moment:}\quad M_{k-1} + \frac{V^2}{2 w_k}",
        ],
    },
    "mechanical/G-3604": {
        "group": "steel-beams",
        "slug": "g-3604-moving-load-moment",
        "featured_case": "G-3604-V1",
        "guidance": (
            "Use this for a simply supported beam under a group of wheels that travels along it, such as a crane runway girder or a bridge stringer. Give the span and list the wheels in order with the load of each and its spacing from the wheel before. It returns the absolute maximum moment and where it occurs, and the largest shear. Impact factors are not applied."
        ),
        "formulas_latex": [
            r"\text{one wheel:}\quad M_{max} = \frac{PL}{4}",
            r"\text{two equal wheels } P \text{ at spacing } d \le 0.586\,L:\quad M_{max} = \frac{P\,(L - d/2)^2}{2L}",
            r"\text{general: critical wheel at } \frac{L}{2} - \frac{e}{2} \text{ from a support}",
            r"e = \text{distance from that wheel to the resultant of the wheels on the span}",
            r"\text{largest reaction: a wheel at the support, the others on the span}",
        ],
    },
    "mechanical/G-3608": {
        "group": "steel-beams",
        "slug": "g-3608-beam-shear-deflection",
        "featured_case": "G-3608-V1",
        "guidance": (
            "Use this to add the shear part to the deflection of a short deep beam, a castellated or cellular beam, or a truss treated as a beam. Give the largest moment of the simple span or cantilever and the shear area; add the bending deflection to get the total and the share from shear."
        ),
        "formulas_latex": [
            r"\delta_s = \frac{M_{max}}{G A_v}",
            r"\text{simple span, uniform load:}\quad \delta_s = \frac{wL^2}{8 G A_v}",
            r"\text{simple span, point load at midspan:}\quad \delta_s = \frac{PL}{4 G A_v}",
            r"\text{cantilever, point load at the end:}\quad \delta_s = \frac{PL}{G A_v}",
            r"\delta = \delta_b + \delta_s",
        ],
    },
    "mechanical/G-4103": {
        "group": "steel-combined",
        "slug": "g-4103-en-bending-shear-axial",
        "featured_case": "G-4103-V1",
        "guidance": (
            "Use this for the cross-section check of an I or H section to Eurocode 3 when high shear acts together with bending and axial force. Give the three design forces, the plastic shear resistance (G-3406), the section properties and the yield strength. Up to half the shear resistance the shear has no effect and G-4101 gives a less conservative answer."
        ),
        "formulas_latex": [
            r"\rho = \left(\frac{2 V_{Ed}}{V_{pl,Rd}} - 1\right)^2\ \text{when}\ V_{Ed} > 0.5\,V_{pl,Rd},\ \text{otherwise}\ 0",
            r"N_{V,Rd} = \frac{(A - \rho A_v)\,f_y}{\gamma_{M0}}",
            r"M_{y,V,Rd} = \left(W_{pl,y} - \frac{\rho\,(h_w t_w)^2}{4 t_w}\right)\frac{f_y}{\gamma_{M0}}",
            r"\frac{N_{Ed}}{N_{V,Rd}} + \frac{M_{y,Ed}}{M_{y,V,Rd}} \le 1.0",
        ],
    },
    "mechanical/G-4301": {
        "group": "steel-stability",
        "slug": "g-4301-aisc-b1-multiplier",
        "featured_case": "G-4301-V1",
        "guidance": (
            "Use this in the approximate second-order analysis of AISC 360 to amplify the no-sway moments of a beam-column. Give the axial force, the elastic buckling load of the member in the plane of bending with its ends held, whether there is load between the supports, the ratio of the end moments and the design basis. Multiply the no-sway moment by B1; sway moments take B2 (G-4302)."
        ),
        "formulas_latex": [
            r"B_1 = \frac{C_m}{1 - \alpha P_r/P_{e1}} \ge 1",
            r"C_m = 0.6 - 0.4\,\frac{M_1}{M_2}\ \text{without transverse load}",
            r"C_m = 1.0\ \text{with transverse load}",
            r"\alpha = 1.0\ \text{(LRFD)},\quad 1.6\ \text{(ASD)}",
        ],
    },
    "mechanical/G-4302": {
        "group": "steel-stability",
        "slug": "g-4302-aisc-b2-multiplier",
        "featured_case": "G-4302-V1",
        "guidance": (
            "Use this in the approximate second-order analysis of AISC 360 to amplify the sway moments and forces of a story. Give the total vertical load on the story, a story shear with the first-order drift it causes, the story height, the part of the load on moment-frame columns and the design basis. Above B2 = 1.5 the direct analysis method is required."
        ),
        "formulas_latex": [
            r"B_2 = \frac{1}{1 - \alpha P_{story}/P_{e,story}} \ge 1",
            r"P_{e,story} = R_M\,\frac{H L}{\Delta_H}",
            r"R_M = 1 - 0.15\,\frac{P_{mf}}{P_{story}}",
            r"\alpha = 1.0\ \text{(LRFD)},\quad 1.6\ \text{(ASD)}",
        ],
    },
    "mechanical/G-4303": {
        "group": "steel-stability",
        "slug": "g-4303-aisc-direct-analysis",
        "featured_case": "G-4303-V1",
        "guidance": (
            "Use this when setting up a model for the direct analysis method of AISC 360. Give the axial force and the cross-section compressive strength of a member to get the factor on its bending stiffness, and the gravity load of a level to get its notional lateral load. The reduced stiffness is for strength checks only."
        ),
        "formulas_latex": [
            r"\tau_b = 1.0\quad \text{when}\ \alpha P_r/P_{ns} \le 0.5",
            r"\tau_b = 4\,\frac{\alpha P_r}{P_{ns}}\left(1 - \frac{\alpha P_r}{P_{ns}}\right)\quad \text{otherwise}",
            r"EI^* = 0.80\,\tau_b\,EI,\qquad EA^* = 0.80\,EA",
            r"N_i = 0.002\,\alpha\,Y_i,\qquad \alpha = 1.0\ \text{(LRFD)},\ 1.6\ \text{(ASD)}",
        ],
    },
    "mechanical/G-4305": {
        "group": "steel-stability",
        "slug": "g-4305-en-critical-load-factor",
        "featured_case": "G-4305-V1",
        "guidance": (
            "Use this to decide whether a frame to Eurocode 3 needs second-order analysis. For each storey give the total horizontal and vertical design loads at its base, its height and its first-order sway under those loads. A ratio of 1.0 or less means first-order analysis is enough; between 3 and the limit the sway effects can be amplified (G-4306)."
        ),
        "formulas_latex": [
            r"\alpha_{cr} = \frac{H_{Ed}}{V_{Ed}}\cdot\frac{h}{\delta_{H,Ed}}",
            r"\alpha_{cr} \ge 10\ \text{(elastic analysis)};\qquad \alpha_{cr} \ge 15\ \text{(plastic analysis)}",
        ],
    },
    "mechanical/G-4306": {
        "group": "steel-stability",
        "slug": "g-4306-en-sway-amplification",
        "featured_case": "G-4306-V1",
        "guidance": (
            "Use this to include second-order sway effects in a first-order elastic analysis to Eurocode 3. Give the elastic critical load factor from G-4305 and, if you wish, a sway moment or horizontal load to amplify. It applies from a factor of 3 upwards; below that a full second-order analysis is needed."
        ),
        "formulas_latex": [
            r"k_{amp} = \frac{1}{1 - 1/\alpha_{cr}},\qquad \alpha_{cr} \ge 3.0",
        ],
    },
    "mechanical/G-4307": {
        "group": "steel-stability",
        "slug": "g-4307-en-sway-imperfection",
        "featured_case": "G-4307-V1",
        "guidance": (
            "Use this for the global imperfection of a frame to Eurocode 3. Give the height of the structure and the number of columns in a row; add the vertical load of a level to get the equivalent horizontal force to apply there. Add the horizontal load to see whether the imperfection may be left out."
        ),
        "formulas_latex": [
            r"\phi = \phi_0\,\alpha_h\,\alpha_m",
            r"\alpha_h = \frac{2}{\sqrt{h}},\qquad \tfrac{2}{3} \le \alpha_h \le 1.0\quad (h\ \text{in metres})",
            r"\alpha_m = \sqrt{0.5\left(1 + \frac{1}{m}\right)}",
            r"H_\phi = \phi\,N_{Ed}",
        ],
    },
    "mechanical/G-4308": {
        "group": "steel-stability",
        "slug": "g-4308-en-bow-imperfection",
        "featured_case": "G-4308-V1",
        "guidance": (
            "Use this when a member's own bow has to be put into a second-order analysis to Eurocode 3. Choose the buckling curve of the member and the kind of analysis and give the length; add the axial force to get the equivalent uniform load and its end forces."
        ),
        "formulas_latex": [
            r"e_0 = \frac{L}{n},\quad n\ \text{from table 5.1 by buckling curve and analysis}",
            r"q_0 = \frac{8\,N_{Ed}\,e_0}{L^2}",
            r"\text{end forces:}\quad \frac{4\,N_{Ed}\,e_0}{L}",
        ],
    },
    "mechanical/G-4401": {
        "group": "steel-stability",
        "slug": "g-4401-aisc-column-bracing",
        "featured_case": "G-4401-V1",
        "guidance": (
            "Use this to size a brace that shortens the buckling length of a column, to AISC 360. Choose panel or point bracing, give the column force, the unbraced length and the design basis. The brace needs both the strength and the stiffness returned; add the stiffness it provides to get a utilization."
        ),
        "formulas_latex": [
            r"\text{panel bracing:}\quad V_{br} = 0.005\,P_r,\qquad \beta_{br} = \frac{1}{\phi}\,\frac{2 P_r}{L_{br}}",
            r"\text{point bracing:}\quad P_{br} = 0.01\,P_r,\qquad \beta_{br} = \frac{1}{\phi}\,\frac{8 P_r}{L_{br}}",
            r"\phi = 0.75\ \text{(LRFD)};\qquad \text{ASD:}\ \Omega = 2.00\ \text{in place of}\ 1/\phi",
        ],
    },
    "mechanical/G-4402": {
        "group": "steel-stability",
        "slug": "g-4402-aisc-beam-bracing",
        "featured_case": "G-4402-V1",
        "guidance": (
            "Use this to size a lateral brace for the compression flange of a beam, to AISC 360. Choose panel or point bracing, give the beam moment, the distance between flange centroids, the unbraced length and the design basis. Use C_d = 2 for the brace nearest an inflection point."
        ),
        "formulas_latex": [
            r"\text{panel bracing:}\quad V_{br} = 0.01\,\frac{M_r C_d}{h_o},\qquad \beta_{br} = \frac{1}{\phi}\,\frac{4 M_r C_d}{L_{br} h_o}",
            r"\text{point bracing:}\quad P_{br} = 0.02\,\frac{M_r C_d}{h_o},\qquad \beta_{br} = \frac{1}{\phi}\,\frac{10 M_r C_d}{L_{br} h_o}",
            r"\phi = 0.75\ \text{(LRFD)};\qquad \text{ASD:}\ \Omega = 2.00\ \text{in place of}\ 1/\phi",
        ],
    },
    "mechanical/G-4405": {
        "group": "steel-stability",
        "slug": "g-4405-en-bracing-force",
        "featured_case": "G-4405-V1",
        "guidance": (
            "Use this for the load that roof or wall bracing has to carry for keeping rafters, beams or columns straight, to Eurocode 3. Give the span of the bracing, the number of members it restrains and the sum of their compression forces (M_Ed/h for a beam). Add the result to the wind load on the bracing."
        ),
        "formulas_latex": [
            r"e_0 = \alpha_m\,\frac{L}{500}",
            r"\alpha_m = \sqrt{0.5\left(1 + \frac{1}{m}\right)}",
            r"q_d = \Sigma N_{Ed}\,\frac{8\,(e_0 + \delta_q)}{L^2}",
        ],
    },
    "mechanical/G-2502": {
        "group": "steel-columns",
        "slug": "g-2502-alignment-chart-k-factor",
        "featured_case": "G-2502-V1",
        "guidance": (
            "Use this to find the effective length factor of a column in a frame, as you would read it from the alignment charts. Say whether sidesway is inhibited or not and give the stiffness ratio G at each end of the column. Use the result as K in the column check (G-2101)."
        ),
        "formulas_latex": [
            r"\frac{G_A G_B}{4}\left(\frac{\pi}{K}\right)^2 + \frac{G_A + G_B}{2}\left(1 - \frac{\pi/K}{\tan(\pi/K)}\right) + \frac{2\tan(\pi/2K)}{\pi/K} = 1",
            r"\frac{G_A G_B\,(\pi/K)^2 - 36}{6\,(G_A + G_B)} = \frac{\pi/K}{\tan(\pi/K)}",
            r"G = \frac{\sum (EI/L)_{columns}}{\sum (EI/L)_{girders}}",
        ],
    },
    "mechanical/G-2504": {
        "group": "steel-columns",
        "slug": "g-2504-wood-effective-length",
        "featured_case": "G-2504-V1",
        "guidance": (
            "Use this for the buckling length of a column in a multi-storey frame by Wood's method. Work out the distribution factor at each end from the stiffnesses of the columns and beams meeting there, choose the sway or non-sway mode, and use the buckling length in the column check (G-2201)."
        ),
        "formulas_latex": [
            r"\eta = \frac{K_c + K_1}{K_c + K_1 + K_{11} + K_{12}}",
            r"\text{non-sway:}\quad \frac{l}{L} = 0.5 + 0.14\,(\eta_1 + \eta_2) + 0.055\,(\eta_1 + \eta_2)^2",
            r"\text{sway:}\quad \frac{l}{L} = \sqrt{\frac{1 - 0.2\,(\eta_1 + \eta_2) - 0.12\,\eta_1\eta_2}{1 - 0.8\,(\eta_1 + \eta_2) + 0.6\,\eta_1\eta_2}}",
        ],
    },
    "mechanical/G-3607": {
        "group": "steel-beams",
        "slug": "g-3607-stepped-beam-deflection",
        "featured_case": "G-3607-V1",
        "guidance": (
            "Use this for the deflection of a simply supported beam whose stiffness changes along its length, for example a beam with cover plates or a tapered girder taken in steps. List the segments from left to right with their lengths and second moments of area, and give the uniform load, a midspan point load if any, and E."
        ),
        "formulas_latex": [
            r"\delta(a) = \sum_k \int \frac{M(x)\,m(x,a)}{E I_k}\,dx",
            r"M(x) = \frac{w x (L - x)}{2} + \frac{P x}{2}\quad (x \le L/2)",
            r"m(x,a) = \frac{x (L - a)}{L}\ \text{for}\ x \le a;\qquad \frac{a (L - x)}{L}\ \text{for}\ x > a",
            r"I_{eq} = \frac{5 w L^4/384 + P L^3/48}{E\,\delta_{mid}}",
        ],
    },
    "mechanical/G-4312": {
        "group": "steel-stability",
        "slug": "g-4312-seismic-stability-coefficient",
        "featured_case": "G-4312-V1",
        "guidance": (
            "Use this to check a story of a building for P-delta effects under seismic design forces to ASCE 7. Give the vertical load at and above the level, the design story drift, the story shear and height, and the deflection amplification factor of the system. A utilization above 1.0 means the story has to be stiffened."
        ),
        "formulas_latex": [
            r"\theta = \frac{P_x\,\Delta\,I_e}{V_x\,h_{sx}\,C_d}",
            r"\theta_{max} = \frac{0.5}{\beta\,C_d} \le 0.25",
            r"0.10 < \theta \le \theta_{max}:\quad \text{multiply displacements and member forces by}\ \frac{1}{1 - \theta}",
        ],
    },
    "mechanical/G-4501": {
        "group": "steel-beams",
        "slug": "g-4501-plastic-collapse-load",
        "featured_case": "G-4501-V1",
        "guidance": (
            "Use this for the plastic collapse load of a beam span: a simple span, an end span of a continuous beam, or an interior span. Give the plastic moment of the section and the span; add the applied factored load to get the load factor against collapse. The section has to be compact and braced well enough for plastic design."
        ),
        "formulas_latex": [
            r"\text{simple span:}\quad w_c = \frac{8 M_p}{L^2},\qquad P_c = \frac{4 M_p}{L}",
            r"\text{one end continuous:}\quad w_c = \frac{(6 + 4\sqrt{2})\,M_p}{L^2} = \frac{11.66\,M_p}{L^2},\qquad P_c = \frac{6 M_p}{L}",
            r"\text{both ends continuous:}\quad w_c = \frac{16 M_p}{L^2},\qquad P_c = \frac{8 M_p}{L}",
        ],
    },
    "mechanical/G-3403": {
        "group": "steel-beams",
        "slug": "g-3403-aisc-angle-tee-shear",
        "featured_case": "G-3403-V1",
        "guidance": (
            "Use this for the shear strength of a single angle or of a tee stem to AISC 360. Give the width and thickness of the leg (or stem) that carries the shear, the yield stress, and LRFD or ASD. The twist of an angle loaded away from its shear centre has to be checked separately."
        ),
        "formulas_latex": [
            r"V_n = 0.6\,F_y\,b\,t\,C_{v2}",
            r"C_{v2} = 1.0\quad \text{for}\ \frac{b}{t} \le 1.10\sqrt{\frac{k_v E}{F_y}},\qquad k_v = 1.2",
            r"C_{v2} = \frac{1.10\sqrt{k_v E/F_y}}{b/t}\quad \text{for}\ \frac{b}{t} \le 1.37\sqrt{\frac{k_v E}{F_y}}",
            r"C_{v2} = \frac{1.51\,k_v E}{(b/t)^2 F_y}\quad \text{for larger}\ b/t",
        ],
    },
    "mechanical/G-3503": {
        "group": "steel-beams",
        "slug": "g-3503-aisc-torsion-stress-check",
        "featured_case": "G-3503-V1",
        "guidance": (
            "Use this to check the stresses in a W-shape, channel, tee or angle that is twisted as well as bent. Add up the normal stresses (axial, bending, warping) and the shear stresses (flexural, pure torsion, warping) at the point considered and give the totals. Use G-3506 and G-3507 to estimate the warping stresses of an I-section."
        ),
        "formulas_latex": [
            r"f_n \le \phi_T F_y\ \text{(LRFD)}\quad \text{or}\quad \frac{F_y}{\Omega_T}\ \text{(ASD)}",
            r"f_v \le \phi_T\,0.6 F_y\quad \text{or}\quad \frac{0.6 F_y}{\Omega_T}",
            r"f \le \phi_T F_{cr}\quad \text{or}\quad \frac{F_{cr}}{\Omega_T}",
            r"\phi_T = 0.90,\qquad \Omega_T = 1.67",
        ],
    },
    "mechanical/G-4002": {
        "group": "steel-combined",
        "slug": "g-4002-aisc-separate-plane-checks",
        "featured_case": "G-4002-V1",
        "guidance": (
            "Use this for a rolled compact W-shape bent about its major axis and compressed, when you want the less conservative two-part check of AISC 360 H1.3 instead of H1.1 (G-4001). Give the required axial force and moment, the column strengths in and out of the plane of bending, the yielding moment strength, and the lateral-torsional strength found with C_b = 1.0 together with C_b."
        ),
        "formulas_latex": [
            r"\frac{P_r}{P_{cx}} \ge 0.2:\quad \frac{P_r}{P_{cx}} + \frac{8}{9}\,\frac{M_{rx}}{M_{cx,p}} \le 1.0",
            r"\frac{P_r}{P_{cx}} < 0.2:\quad \frac{P_r}{2 P_{cx}} + \frac{M_{rx}}{M_{cx,p}} \le 1.0",
            r"\frac{P_r}{P_{cy}}\left(1.5 - 0.5\,\frac{P_r}{P_{cy}}\right) + \left(\frac{M_{rx}}{C_b M_{cx}}\right)^2 \le 1.0",
        ],
    },
    "mechanical/G-4003": {
        "group": "steel-combined",
        "slug": "g-4003-aisc-stress-interaction",
        "featured_case": "G-4003-V1",
        "guidance": (
            "Use this for members that the AISC 360 H1 equations do not cover, such as unequal-leg angles. Work with stresses about the principal axes at one point of the cross-section and keep their signs (tension positive), so that stresses of opposite sense offset each other. Repeat for each critical point; the largest value governs."
        ),
        "formulas_latex": [
            r"\left|\frac{f_{ra}}{F_{ca}} + \frac{f_{rbw}}{F_{cbw}} + \frac{f_{rbz}}{F_{cbz}}\right| \le 1.0",
        ],
    },
    "mechanical/G-4304": {
        "group": "steel-stability",
        "slug": "g-4304-aisc-analysis-method-limits",
        "featured_case": "G-4304-V1",
        "guidance": (
            "Use this to see whether a frame may be designed by the effective length method or the first-order analysis method of AISC 360 appendix 7 instead of the direct analysis method. Give the largest ratio of second-order to first-order drift (or B2 from G-4302); add the column axial force and yield strength and the beam axial force and Euler load to check the first-order method, and the first-order drift to get its additional lateral load."
        ),
        "formulas_latex": [
            r"\frac{\Delta_{2nd}}{\Delta_{1st}} \le 1.5",
            r"\alpha P_r \le 0.5\,P_{ns}",
            r"\alpha P_r \le 0.08\,P_e,\quad P_e = \frac{\pi^2 E I}{L^2}\ \text{(beams of moment frames)}",
            r"N_i = 2.1\,\alpha\,\frac{\Delta}{L}\,Y_i \ge 0.0042\,Y_i",
        ],
    },
    "mechanical/G-4403": {
        "group": "steel-stability",
        "slug": "g-4403-aisc-torsional-bracing",
        "featured_case": "G-4403-V1",
        "guidance": (
            "Use this to size cross-frames or diaphragms that brace a beam against twist to AISC 360 appendix 6. Give the largest beam moment, the span, the number of braces, the out-of-plane inertia and the distance between flange centroids; add the web thickness and stiffener dimensions so that web distortion is included. Compare the required stiffness with that of your brace."
        ),
        "formulas_latex": [
            r"M_{br} = \frac{3.6\,L}{n\,E\,I_{yeff}}\left(\frac{M_r}{C_b}\right)^2 \frac{L_{br}}{500\,h_o} \ge 0.02\,M_r",
            r"\beta_{br} = \frac{\beta_T}{1 - \beta_T/\beta_{sec}}",
            r"\beta_T = \frac{1}{\phi}\,\frac{3.6\,L}{n\,E\,I_{yeff}}\left(\frac{M_r}{C_b}\right)^2,\qquad \phi = 0.75",
            r"\beta_{sec} = \frac{3.3\,E}{h_o}\left(\frac{1.5\,h_o t_w^3}{12} + \frac{t_{st} b_s^3}{12}\right)",
        ],
    },
    "mechanical/G-3009": {
        "group": "steel-beams",
        "slug": "g-3009-aisc-single-angle-flexure",
        "featured_case": "G-3009-V2",
        "guidance": (
            "Use this for the bending strength of a single angle to AISC 360. Choose the axis of bending and whether the angle is restrained against twisting, say whether the toe of the leg is in compression, and give the section modulus about that axis. For an equal-leg angle with no restraint, give the geometric-axis section modulus; the 0.80 factor is applied for you."
        ),
        "formulas_latex": [
            r"M_n = 1.5\,M_y",
            r"\frac{M_y}{M_{cr}} \le 1.0:\quad M_n = \left(1.92 - 1.17\sqrt{\frac{M_y}{M_{cr}}}\right) M_y \le 1.5\,M_y",
            r"\frac{M_y}{M_{cr}} > 1.0:\quad M_n = \left(0.92 - 0.17\,\frac{M_{cr}}{M_y}\right) M_{cr}",
            r"M_{cr} = \frac{9 E A_g r_z t C_b}{8 L_b}\left[\sqrt{1 + \left(\frac{4.4\,\beta_w r_z}{L_b t}\right)^2} + \frac{4.4\,\beta_w r_z}{L_b t}\right]",
            r"M_{cr} = \frac{0.58\,E b^4 t C_b}{L_b^2}\left[\sqrt{1 + 0.88\left(\frac{L_b t}{b^2}\right)^2} \mp 1\right]",
            r"M_n = F_y S_c\left(2.43 - 1.72\,\frac{b}{t}\sqrt{\frac{F_y}{E}}\right)",
            r"M_n = \frac{0.71\,E}{(b/t)^2}\,S_c",
        ],
    },
    "mechanical/G-3605": {
        "group": "steel-beams",
        "slug": "g-3605-beam-influence-lines",
        "featured_case": "G-3605-V4",
        "guidance": (
            "Use this to place moving or pattern loads on a beam. List the spans, choose the moment or shear at a section or the reaction at a support, and read the largest ordinates (for point loads) and the positive and negative areas (for a uniform load on the adverse lengths). Multiply the areas by the load per metre to get the extreme effect."
        ),
        "formulas_latex": [
            r"\text{simple span, moment at}\ x,\ a \le x:\quad \eta = \frac{a (L - x)}{L}",
            r"\text{simple span, moment at}\ x,\ a > x:\quad \eta = \frac{x (L - a)}{L}",
            r"\text{simple span, shear at}\ x:\quad \eta = -\frac{a}{L}\ (a < x),\qquad \frac{L - a}{L}\ (a > x)",
            r"M_{i-1} L_i + 2 M_i (L_i + L_{i+1}) + M_{i+1} L_{i+1} = -\frac{a (L_i^2 - a^2)}{L_i} - \frac{b (L_{i+1}^2 - b^2)}{L_{i+1}}",
            r"\text{effect of a uniform load}\ w = w \times \text{(positive or negative area)}",
        ],
    },
    "mechanical/G-4410": {
        "group": "steel-stability",
        "slug": "g-4410-bracing-member-forces",
        "featured_case": "G-4410-V1",
        "guidance": (
            "Use this to get the member forces in one braced bay, for column bracing in a wall or a bracing panel in a roof. Give the horizontal force brought to the top of the panel, the bay width and height, and the bracing pattern. Add the stability force from the members the bracing restrains (G-4405 or G-4401) if it acts together with the wind."
        ),
        "formulas_latex": [
            r"H = H_w + H_s",
            r"N_d = \frac{H}{n \cos\theta},\qquad n = 1\ \text{or}\ 2",
            r"\cos\theta = \frac{b}{\sqrt{b^2 + h^2}};\qquad \text{chevron:}\ \cos\theta = \frac{b/2}{\sqrt{(b/2)^2 + h^2}}",
            r"N_c = \frac{H h}{b}",
        ],
    },
    "mechanical/G-4502": {
        "group": "steel-beams",
        "slug": "g-4502-portal-frame-collapse",
        "featured_case": "G-4502-V2",
        "guidance": (
            "Use this for a first plastic check of a single-bay rectangular portal frame under a midspan vertical load and an eaves horizontal load. Give the plastic moment, the span, the column height and whether the bases are fixed or pinned. The smallest load factor of the beam, sway and combined mechanisms governs; 1.0 or more means the frame carries the loads."
        ),
        "formulas_latex": [
            r"\text{beam:}\quad \lambda\,\frac{V L}{2} = 4 M_p",
            r"\text{sway:}\quad \lambda\,H h = 4 M_p\ \text{(fixed)},\qquad 2 M_p\ \text{(pinned)}",
            r"\text{combined:}\quad \lambda\left(H h + \frac{V L}{2}\right) = 6 M_p\ \text{(fixed)},\qquad 4 M_p\ \text{(pinned)}",
            r"\lambda = \min(\lambda_{beam},\ \lambda_{sway},\ \lambda_{combined})",
        ],
    },
    "mechanical/G-1206": {
        "group": "steel-sections",
        "slug": "g-1206-built-up-section-properties",
        "featured_case": "G-1206-V2",
        "guidance": (
            "Use this for the elastic properties of a welded or reinforced section that is not in a table: a plate girder, a tee, a section with cover plates. Split it into rectangular plates and give each one's width, height and the position of its centre from any convenient datum. Check that the plates do not overlap."
        ),
        "formulas_latex": [
            r"A = \sum b_i h_i",
            r"y_c = \frac{\sum A_i y_i}{A},\qquad x_c = \frac{\sum A_i x_i}{A}",
            r"I_x = \sum\left[\frac{b_i h_i^3}{12} + A_i (y_i - y_c)^2\right]",
            r"I_y = \sum\left[\frac{h_i b_i^3}{12} + A_i (x_i - x_c)^2\right]",
            r"I_{xy} = \sum A_i (x_i - x_c)(y_i - y_c)",
            r"W_x = \frac{I_x}{c}",
        ],
    },
    "mechanical/G-1207": {
        "group": "steel-sections",
        "slug": "g-1207-polygon-section-properties",
        "featured_case": "G-1207-V3",
        "guidance": (
            "Use this when the section has inclined sides and cannot be split into upright rectangles. List the corners of the outline in order, going round once in either direction. The principal axes are returned as well, which matters for sections with no axis of symmetry."
        ),
        "formulas_latex": [
            r"c_i = x_i y_{i+1} - x_{i+1} y_i",
            r"A = \frac{1}{2}\sum c_i",
            r"x_c = \frac{\sum (x_i + x_{i+1})\,c_i}{6A},\qquad y_c = \frac{\sum (y_i + y_{i+1})\,c_i}{6A}",
            r"I_x = \frac{1}{12}\sum (y_i^2 + y_i y_{i+1} + y_{i+1}^2)\,c_i - A y_c^2",
            r"I_y = \frac{1}{12}\sum (x_i^2 + x_i x_{i+1} + x_{i+1}^2)\,c_i - A x_c^2",
            r"I_{xy} = \frac{1}{24}\sum (x_i y_{i+1} + 2 x_i y_i + 2 x_{i+1} y_{i+1} + x_{i+1} y_i)\,c_i - A x_c y_c",
        ],
    },
    "mechanical/G-1208": {
        "group": "steel-sections",
        "slug": "g-1208-plastic-modulus-plates",
        "featured_case": "G-1208-V2",
        "guidance": (
            "Use this for the plastic modulus of a section built from plates, especially one that is not symmetric about the bending axis, where the plastic neutral axis is not at the centroid. Enter the plates as for G-1206. Add the yield strength to get the plastic moments."
        ),
        "formulas_latex": [
            r"A_{above} = A_{below} = \frac{A}{2}",
            r"W_{pl} = \sum A_i\,|d_i|",
            r"k = \frac{W_{pl}}{W_{el}}",
            r"M_{pl} = f_y W_{pl}",
        ],
    },
    "mechanical/G-1209": {
        "group": "steel-sections",
        "slug": "g-1209-shape-factor-plastic-moment",
        "featured_case": "G-1209-V1",
        "guidance": (
            "Use this to see how much moment a section carries beyond first yield. Pick the shape, give its dimensions and the yield strength, and read the yield moment, the plastic moment and their ratio. For shapes not listed, build the section from plates in G-1208."
        ),
        "formulas_latex": [
            r"k = \frac{W_{pl}}{W_{el}} = \frac{M_p}{M_y}",
            r"\text{rectangle:}\quad W_{el} = \frac{b h^2}{6},\quad W_{pl} = \frac{b h^2}{4},\quad k = 1.5",
            r"\text{solid circle:}\quad W_{el} = \frac{\pi d^3}{32},\quad W_{pl} = \frac{d^3}{6},\quad k = \frac{16}{3\pi}",
            r"\text{tube:}\quad W_{el} = \frac{\pi (d^4 - d_i^4)}{32 d},\quad W_{pl} = \frac{d^3 - d_i^3}{6}",
            r"\text{diamond:}\quad W_{el} = \frac{b h^2}{24},\quad W_{pl} = \frac{b h^2}{12},\quad k = 2.0",
            r"\text{I section:}\quad W_{pl} = b t_f (h - t_f) + \frac{t_w (h - 2 t_f)^2}{4}",
        ],
    },
    "mechanical/G-1214": {
        "group": "steel-sections",
        "slug": "g-1214-principal-axes",
        "featured_case": "G-1214-V1",
        "guidance": (
            "Use this for sections with no axis of symmetry, such as unequal-leg angles and Z sections, which bend and buckle about their principal axes. Give the second moments and the product of inertia about any pair of centroidal axes (from G-1206 or G-1207, or a section table). Add the area to get the least radius of gyration for column checks."
        ),
        "formulas_latex": [
            r"I_{1,2} = \frac{I_x + I_y}{2} \pm \sqrt{\left(\frac{I_x - I_y}{2}\right)^2 + I_{xy}^2}",
            r"\tan 2\alpha = -\frac{2 I_{xy}}{I_x - I_y}",
            r"i_2 = \sqrt{\frac{I_2}{A}}",
        ],
    },
    "mechanical/G-1204": {
        "group": "steel-sections",
        "slug": "g-1204-channel-angle-properties",
        "featured_case": "G-1204-V1",
        "guidance": (
            "Use this for the properties of a channel or an angle made of flat plates: a welded or cold-formed shape, or a quick check of a rolled one. Besides the usual area and second moments it gives what buckling checks need and tables often leave out: the principal axes and least radius of gyration of an angle, the shear centre, and the polar radius about the shear centre. Rolled shapes have root fillets, so their tabulated values are a few percent higher."
        ),
        "formulas_latex": [
            r"I_x = \sum \left[\frac{b_i h_i^3}{12} + A_i (y_i - y_c)^2\right]",
            r"I_{1,2} = \frac{I_x + I_y}{2} \pm \sqrt{\left(\frac{I_x - I_y}{2}\right)^2 + I_{xy}^2}",
            r"e = \frac{3 b_0^2 t_f}{6 b_0 t_f + h_0 t_w}",
            r"r_0^2 = x_0^2 + y_0^2 + \frac{I_x + I_y}{A}",
            r"I_t = \sum  \frac{b_i t_i^3}{3}",
            r"I_w = \frac{t_f b_0^3 h_0^2}{12}\cdot \frac{3 b_0 t_f + 2 h_0 t_w}{6 b_0 t_f + h_0 t_w}",
        ],
    },
    "mechanical/G-1205": {
        "group": "steel-sections",
        "slug": "g-1205-tee-double-angle-properties",
        "featured_case": "G-1205-V1",
        "guidance": (
            "Use this for a tee or for two angles back to back acting as one member, as in truss chords and bracing. Depth is always the direction of the stem or of the legs that are back to back. The outputs include r_0 and H, which the flexural-torsional buckling check of these singly symmetric sections needs (G-2102). For angles joined only at intervals, also check the modified slenderness in G-2104."
        ),
        "formulas_latex": [
            r"y_c = \frac{\sum  A_i y_i}{\sum  A_i}",
            r"I_x = \sum \left[\frac{b_i h_i^3}{12} + A_i (y_i - y_c)^2\right]",
            r"y_0 = y_c - \frac{t_f}{2}",
            r"r_0^2 = y_0^2 + \frac{I_x + I_y}{A}",
            r"H = 1 - \frac{y_0^2}{r_0^2}",
            r"I_t = \sum  \frac{b_i t_i^3}{3}",
        ],
    },
    "mechanical/G-1210": {
        "group": "steel-sections",
        "slug": "g-1210-torsion-constant",
        "featured_case": "G-1210-V1",
        "guidance": (
            "Use this for the St Venant torsion constant of any section made of thin walls. For an open section list every plate with its length and thickness. For a box or a tube choose closed, list the walls around the cell with centre-line lengths, and give the area the centre line encloses. A closed section is typically hundreds of times stiffer in torsion than an open one of the same size. Add a torque to get the largest shear stress and the twist per metre."
        ),
        "formulas_latex": [
            r"I_t = \sum  \frac{b_i t_i^3}{3}",
            r"I_t = \frac{4 A_m^2}{\sum  l_i / t_i}",
            r"\tau_{max} = \frac{T\, t_{max}}{I_t}",
            r"\tau_{max} = \frac{T}{2 A_m t_{min}}",
            r"\theta' = \frac{T}{G I_t}",
        ],
    },
    "mechanical/G-1211": {
        "group": "steel-sections",
        "slug": "g-1211-warping-constant",
        "featured_case": "G-1211-V1",
        "guidance": (
            "Use this for the warping constant needed by lateral-torsional buckling, torsional buckling and warping torsion calculations, for the four shapes where it matters: I sections with equal or unequal flanges, channels and Z sections. Dimensions are overall; the formulas work on the plate centre lines. The torsion bending constant a tells how far a warping restraint is felt along the member."
        ),
        "formulas_latex": [
            r"I_w = \frac{t_f b^3 h_0^2}{24}",
            r"I_w = \frac{h_0^2 I_1 I_2}{I_1 + I_2}",
            r"I_w = \frac{t_f b_0^3 h_0^2}{12}\cdot \frac{3 b_0 t_f + 2 h_0 t_w}{6 b_0 t_f + h_0 t_w}",
            r"I_w = \frac{t_f b_0^3 h_0^2}{12}\cdot \frac{b_0 t_f + 2 h_0 t_w}{2 b_0 t_f + h_0 t_w}",
            r"a = \sqrt{\frac{E I_w}{G I_t}}",
        ],
    },
    "mechanical/G-1213": {
        "group": "steel-sections",
        "slug": "g-1213-monosymmetry-parameter",
        "featured_case": "G-1213-V1",
        "guidance": (
            "Use this for I sections with unequal flanges and for tees, whose lateral-torsional buckling moment depends on which flange is in compression. The monosymmetry parameter is positive when the top flange is the larger one; check the sign convention of the critical-moment formula you put it into. The shear centre offset, r_0 and H are the inputs of flexural-torsional column buckling."
        ),
        "formulas_latex": [
            r"\beta_x = \frac{1}{I_x}\int_A y\,(x^2 + y^2)\,dA - 2 y_0",
            r"\rho = \frac{I_1}{I_1 + I_2}",
            r"r_0^2 = y_0^2 + \frac{I_x + I_y}{A}",
            r"H = 1 - \frac{y_0^2}{r_0^2}",
            r"I_w = \frac{h_0^2 I_1 I_2}{I_1 + I_2}",
            r"\beta_x \approx 0.9\, h_0 (2\rho - 1)\left[1 - \left(\frac{I_y}{I_x}\right)^2\right]",
        ],
    },
    "mechanical/G-1212": {
        "group": "steel-sections",
        "slug": "g-1212-open-section-shear-centre",
        "featured_case": "G-1212-V3",
        "guidance": (
            "Use this for cold-formed and other thin-walled open shapes that have no closed formula: lipped channels, lipped Z sections, hats, sigma profiles. List the points of the wall centre line in order from one free edge to the other, with the thickness of each wall. The shear centre comes back in the same coordinates as the points. Sections with branches, such as I sections and tees, are not covered here."
        ),
        "formulas_latex": [
            r"\omega_{i+1} = \omega_i + x_i y_{i+1} - x_{i+1} y_i",
            r"x_0 = \frac{I_y I_{\omega y} - I_{xy} I_{\omega x}}{I_x I_y - I_{xy}^2}",
            r"y_0 = \frac{I_{xy} I_{\omega y} - I_x I_{\omega x}}{I_x I_y - I_{xy}^2}",
            r"\omega_s = \omega - x_0 y + y_0 x - \bar{\omega}",
            r"I_w = \int_A \omega_s^2\,dA",
            r"r_0^2 = x_0^2 + y_0^2 + \frac{I_x + I_y}{A}",
        ],
    },
    "mechanical/G-1217": {
        "group": "steel-sections",
        "slug": "g-1217-cover-plated-section",
        "featured_case": "G-1217-V2",
        "guidance": (
            "Use this when strengthening an I beam with flange cover plates. Enter the bare section and one or two plates. A plate on one flange only moves the neutral axis towards it, so the opposite flange gains little: compare the top and bottom moduli. Add the shear force to size the plate welds from the shear flow. Loads already on the beam when the plates are added are carried by the bare section."
        ),
        "formulas_latex": [
            r"y_c = \frac{\sum  A_i y_i}{\sum  A_i}",
            r"I_x = \sum \left[\frac{b_i h_i^3}{12} + A_i (y_i - y_c)^2\right]",
            r"W_x = \frac{I_x}{c}",
            r"q = \frac{V A_p d_p}{I_x}",
        ],
    },
    "mechanical/G-2511": {
        "group": "steel-columns",
        "slug": "g-2511-spring-braced-column",
        "featured_case": "G-2511-V2",
        "guidance": (
            "Use this to see what a flexible brace at mid-height is worth: a girt, a tie or a diaphragm that is not rigid. The critical load rises from the Euler load of the full length to four times that value at the ideal stiffness, and no further. The result is an elastic critical load for use in the column check of your standard. To design the brace itself, for stiffness and force, use G-4401 or G-4405."
        ),
        "formulas_latex": [
            r"P_E = \frac{\pi^2 E I}{L^2}",
            r"k = \frac{2 P_{cr} \alpha}{u - \tan u},\quad \alpha = \sqrt{\frac{P_{cr}}{E I}},\quad u = \frac{\alpha L}{2}",
            r"k_{id} = \frac{16 P_E}{L}",
            r"P_{cr} = 4 P_E \quad (k \ge k_{id})",
            r"K = \sqrt{\frac{P_E}{P_{cr}}}",
            r"P_{cr} \approx P_E + \frac{3 k L}{16}",
        ],
    },
    "mechanical/G-3609": {
        "group": "steel-beams",
        "slug": "g-3609-semi-rigid-end-beam",
        "featured_case": "G-3609-V1",
        "guidance": (
            "Use this when the beam end connections are neither pinned nor rigid, such as end plates and flange cleats. Give the rotational stiffness of the connection in kN·m per radian. The end moment relieves the midspan moment and cuts the deflection sharply even at modest stiffness. Check the end moment against what the connection and the column can take."
        ),
        "formulas_latex": [
            r"\lambda = \frac{S L}{2 E I}",
            r"M_e = \frac{\lambda}{1 + \lambda}\left(\frac{w L^2}{12} + \frac{P L}{8}\right)",
            r"M_m = \frac{w L^2}{8} + \frac{P L}{4} - M_e",
            r"\delta = \frac{5 w L^4}{384 E I} + \frac{P L^3}{48 E I} - \frac{M_e L^2}{8 E I}",
            r"\theta = \frac{M_e}{S}",
        ],
    },
    "mechanical/G-3610": {
        "group": "steel-beams",
        "slug": "g-3610-beam-elastic-foundation",
        "featured_case": "G-3610-V1",
        "guidance": (
            "Use this for a beam continuously supported on soil, grout or an elastic pad and loaded by a concentrated force: a grade beam under a column, a rail under a wheel. The characteristic length 1/λ shows how far the load spreads. The beam must be long, about three characteristic lengths on each side of the load. The subgrade modulus is the governing uncertainty, so try a low and a high value."
        ),
        "formulas_latex": [
            r"\lambda = \left(\frac{k_s b}{4 E I}\right)^{1/4}",
            r"y = \frac{P \lambda}{2 k_s b}\, e^{-\lambda x}(\cos \lambda x + \sin \lambda x)",
            r"M = \frac{P}{4 \lambda}\, e^{-\lambda x}(\cos \lambda x - \sin \lambda x)",
            r"y_{end} = \frac{2 P \lambda}{k_s b}\, e^{-\lambda x} \cos \lambda x",
            r"M_{end} = -\frac{P}{\lambda}\, e^{-\lambda x} \sin \lambda x",
            r"p = k_s y",
        ],
    },
    "mechanical/G-1218": {
        "group": "steel-sections",
        "slug": "g-1218-tapered-member-properties",
        "featured_case": "G-1218-V1",
        "guidance": (
            "Use this for web-tapered I members such as portal frame rafters, columns and haunches. Give the depths at the two ends and the constant flange and web sizes; the position picks the section to report. The equivalent second moment is a quick way to estimate deflection with prismatic beam formulas. It is not the right property for buckling checks of tapered members."
        ),
        "formulas_latex": [
            r"h(\xi) = h_1 + (h_2 - h_1)\,\xi",
            r"I_x = \frac{b h^3 - (b - t_w)(h - 2 t_f)^3}{12}",
            r"W_x = \frac{2 I_x}{h}",
            r"\gamma = \frac{h_{max}}{h_{min}} - 1",
            r"I_{eq} = \frac{5 w L^4}{384 E \delta_{mid}}",
        ],
    },
    "mechanical/G-2006": {
        "group": "steel-columns",
        "slug": "g-2006-tension-rod-sag",
        "featured_case": "G-2006-V1",
        "guidance": (
            "Use this for long tie rods and rod bracing. A lightly stressed rod sags under its own weight; the sag looks poor and makes the rod soft, because pulling on it first straightens it. Read the sag at your tension, the tension needed for a sag limit such as L/100, and the equivalent modulus to use for the brace stiffness. At working stresses above about 100 MPa the effect is negligible for usual lengths."
        ),
        "formulas_latex": [
            r"f = \frac{w L^2}{8 T}",
            r"T_{req} = \frac{w L n}{8}",
            r"E_{eq} = \frac{E}{1 + \frac{(\gamma L \cos\theta)^2 E}{12 \sigma^3}}",
            r"\Delta L = \frac{8 f^2}{3 L}",
            r"\delta = \frac{T L}{E A}",
        ],
    },
    "mechanical/G-2510": {
        "group": "steel-columns",
        "slug": "g-2510-varying-axial-force-column",
        "featured_case": "G-2510-V1",
        "guidance": (
            "Use this for tall, lightly loaded columns, masts and stacks where the weight along the height matters, or for columns that pick up load at many levels. Give the load at the top and the load per metre along the height. The result is the factor on both loads at elastic buckling and an effective length factor to use with the force at the base. A column loaded along its height is more stable than one carrying the same total at the top."
        ),
        "formulas_latex": [
            r"N(x) = P + q (L - x)",
            r"E I y'''' + \left(N(x)\, y'\right)' = 0",
            r"N_{cr} = \alpha_{cr} (P + q L)",
            r"K = \sqrt{\frac{\pi^2 E I}{N_{cr} L^2}}",
            r"(q L)_{cr} = 7.837 \frac{E I}{L^2} \quad \text{(cantilever, } q \text{ only)}",
        ],
    },
    "mechanical/G-9001": {
        "group": "steel-systems",
        "slug": "g-9001-plane-truss-forces",
        "featured_case": "G-9001-V2",
        "guidance": (
            "Use this to get the member forces of a roof truss, a lattice girder or a bracing truss before you size the members. Number the joints in the order you enter them, give loads at the joints with downward loads negative, and mark which joints are held. A simply supported truss has one joint held both ways and one held vertically. The largest tension and compression tell you which members govern; change the reported member to read any other force."
        ),
        "formulas_latex": [
            r"m + r = 2 n",
            r"\sum N_j \cos\alpha_j + R_x + P_x = 0",
            r"\sum N_j \sin\alpha_j + R_y + P_y = 0",
        ],
    },
    "mechanical/G-9003": {
        "group": "steel-systems",
        "slug": "g-9003-truss-deflection",
        "featured_case": "G-9003-V2",
        "guidance": (
            "Use this to check the deflection of a truss against a span limit and to set its camber. Enter the same joints and members as for the member forces, with the area of each member. For camber, enter the permanent loads only. Bolted trusses deflect more than this because of slip in the connections."
        ),
        "formulas_latex": [
            r"\delta = \sum \frac{N_j n_j L_j}{E A_j}",
            r"U = \sum \frac{N_j^2 L_j}{2 E A_j}",
            r"c = \delta_{max}",
        ],
    },
    "mechanical/G-9306": {
        "group": "steel-systems",
        "slug": "g-9306-sling-angle-forces",
        "featured_case": "G-9306-V2",
        "guidance": (
            "Use this when a beam, truss or module is lifted on two inclined slings. Flatter slings pull harder: at 30 degrees to the horizontal each leg carries the whole weight. The inclined legs also squeeze the lifted member between the lifting points, and a slender member can buckle under that force. Give the distances from the centre of gravity to each lifting point and the hook height or a leg angle."
        ),
        "formulas_latex": [
            r"V_a = \frac{\varphi W b}{a + b}",
            r"V_b = \frac{\varphi W a}{a + b}",
            r"T_a = \frac{V_a}{\sin\theta_a}",
            r"T_b = \frac{V_b}{\sin\theta_b}",
            r"H = \frac{\varphi W a b}{(a + b) h}",
        ],
    },
    "mechanical/G-9307": {
        "group": "steel-systems",
        "slug": "g-9307-multi-point-lift",
        "featured_case": "G-9307-V3",
        "guidance": (
            "Use this to find how much each lifting lug or sling carries when the centre of gravity is not in the middle. Give the plan position of every lifting point and of the centre of gravity. Two and three points are fixed by statics. With four or more points the answer assumes identical slings, and real lifts can put the whole load on two diagonal points, so design for that unless the rigging equalises the loads."
        ),
        "formulas_latex": [
            r"\sum R_i = \varphi W",
            r"\sum R_i x_i = \varphi W x_G",
            r"\sum R_i y_i = \varphi W y_G",
            r"R_i = a + b x_i + c y_i",
        ],
    },
    "mechanical/G-9101": {
        "group": "steel-systems",
        "slug": "g-9101-portal-frame-forces",
        "featured_case": "G-9101-V1",
        "guidance": (
            "Use this for a first analysis of a flat-roofed single-bay portal: the thrust at the bases, the eaves moments that size the connection and the sway under wind. Pick pinned or fixed bases and enter any mix of roof load, eaves point load and wind on the windward column. Signs matter with horizontal loads: a positive eaves moment puts the outside of the corner in tension."
        ),
        "formulas_latex": [
            r"k = \frac{I_b / L}{I_c / h}",
            r"H = \frac{w L^2}{4 h (2k + 3)} \quad \text{(pinned bases)}",
            r"H = \frac{w L^2}{4 h (k + 2)} \quad \text{(fixed bases)}",
            r"M_A = \frac{P h (3k + 1)}{2 (6k + 1)} \quad \text{(fixed bases)}",
            r"M_s = \frac{w L^2}{8} - \frac{M_B + M_C}{2}",
        ],
    },
    "mechanical/G-9103": {
        "group": "steel-systems",
        "slug": "g-9103-portal-method-frame",
        "featured_case": "G-9103-V1",
        "guidance": (
            "Use this for a quick hand check of a regular low-rise frame under wind or seismic storey forces, or to get starting member sizes before a frame analysis. List the storeys from the roof down with the load at each floor. The method is good for frames that are wider than they are tall; treat the bottom storey moments with care because the real contraflexure point is not at mid-height there."
        ),
        "formulas_latex": [
            r"V_s = \sum F",
            r"V_e = \frac{V_s}{2n}",
            r"V_i = \frac{V_s}{n}",
            r"M_e = \frac{V_e h}{2}",
            r"M_b = M_e + M_{e,\text{above}}",
            r"V_b = \frac{2 M_b}{L}",
            r"N_e = \sum V_b",
        ],
    },
    "mechanical/G-9104": {
        "group": "steel-systems",
        "slug": "g-9104-bent-shear-distribution",
        "featured_case": "G-9104-V1",
        "guidance": (
            "Use this for single-storey buildings where roof trusses or pinned girders tie a row of columns together. The force at roof level goes to the columns in proportion to their stiffness, so a short stiff column attracts much more than a tall slender one. Choose pinned tops for a truss or simply connected girder, rigid tops when a deep girder is rigidly connected."
        ),
        "formulas_latex": [
            r"K_i = \frac{3 E I_i}{h_i^3} \quad \text{(pinned tops)}",
            r"K_i = \frac{12 E I_i}{h_i^3} \quad \text{(rigid tops)}",
            r"\eta_i = \frac{K_i}{\sum K}",
            r"V_i = \eta_i F",
            r"\Delta = \frac{F}{\sum K}",
            r"M_i = V_i h_i",
        ],
    },
    "mechanical/G-9105": {
        "group": "steel-systems",
        "slug": "g-9105-frame-storey-drift",
        "featured_case": "G-9105-V1",
        "guidance": (
            "Use this to estimate the wind or seismic drift of a moment frame storey before a full analysis, or to see whether columns or beams control the stiffness. Add up the column inertias in the storey and the beam inertias at one floor. If the beam share is large, stiffer beams are the efficient fix. Give the four overall-bending inputs to see whether column shortening matters; it does for tall, narrow frames."
        ),
        "formulas_latex": [
            r"\delta_c = \frac{V h^2}{12 E \sum (I_c / h)}",
            r"\delta_b = \frac{V h^2}{12 E \sum (I_b / L)}",
            r"\delta = \delta_c + \delta_b",
            r"I_g = \frac{A_c B^2}{2}",
            r"\Delta_f = \frac{W H^3}{8 E I_g}",
        ],
    },
    "mechanical/G-9502": {
        "group": "steel-columns",
        "slug": "g-9502-cable-sag-tension",
        "featured_case": "G-9502-V1",
        "guidance": (
            "Use this for cables, guys and hanging rods between two supports at the same level. Choose the parabola when the load is spread along the span, the catenary when the load is the cable's own weight. For sags below about one eighth of the span the two agree closely. Enter the sag you can accept to get the tension, or the tension to get the sag."
        ),
        "formulas_latex": [
            r"H = \frac{w L^2}{8 f}",
            r"T_{max} = H \sqrt{1 + 16 \left(\frac{f}{L}\right)^2}",
            r"S \approx L \left(1 + \frac{8}{3} \left(\frac{f}{L}\right)^2\right)",
            r"f = a \left(\cosh\frac{L}{2a} - 1\right)",
            r"S = 2 a \sinh\frac{L}{2a}",
            r"T_{max} = H + w f",
        ],
    },
    "mechanical/G-9504": {
        "group": "steel-columns",
        "slug": "g-9504-cable-state-change",
        "featured_case": "G-9504-V1",
        "guidance": (
            "Use this to follow a cable or pretensioned rod from the state in which it was tensioned to another state: hotter or colder, with more load, or with an anchorage that has moved. A short stiff tie loses pretension quickly with temperature and anchorage slip; a long sagging cable is more forgiving. Enter the initial tension and load, then whatever changes."
        ),
        "formulas_latex": [
            r"H_2^2 \left(H_2 - K\right) = \frac{E A w_2^2 L^2}{24}",
            r"K = H_1 - \frac{E A w_1^2 L^2}{24 H_1^2} - E A \alpha \Delta T + \frac{E A \Delta L}{L}",
            r"f = \frac{w L^2}{8 H}",
        ],
    },
    "mechanical/G-5001": {
        "group": "steel-plates",
        "slug": "g-5001-plate-buckling-stress",
        "featured_case": "G-5001-V1",
        "guidance": (
            "Use this to find when a flange, web or stiffened panel buckles elastically, and to get the plate slenderness that effective width rules start from. Pick the edge condition of the two long edges: a web between flanges is simply supported, a flange outstand has one free edge. The result is a theoretical buckling stress; thin plates carry more after buckling and stocky plates yield first."
        ),
        "formulas_latex": [
            r"\sigma_E = \frac{\pi^2 E}{12 (1 - \nu^2)} \left(\frac{t}{b}\right)^2",
            r"\sigma_{cr} = k\, \sigma_E",
            r"k = \left(\frac{m b}{a} + \frac{a}{m b}\right)^2",
            r"k = \frac{8.2}{1.05 + \psi} \quad (1 > \psi > 0)",
            r"k = 7.81 - 6.29 \psi + 9.78 \psi^2 \quad (0 \ge \psi > -1)",
            r"k = 5.98 (1 - \psi)^2 \quad (-1 \ge \psi \ge -3)",
            r"\lambda_p = \sqrt{\frac{f_y}{\sigma_{cr}}}",
        ],
    },
    "mechanical/G-5002": {
        "group": "steel-plates",
        "slug": "g-5002-plate-shear-buckling",
        "featured_case": "G-5002-V2",
        "guidance": (
            "Use this for the web of a plate girder: it shows how much transverse stiffeners raise the shear at which the web buckles. Give the clear web depth and, if there are stiffeners, their spacing. Slender webs keep carrying shear after buckling through tension field action, so this is a lower bound for them, not the design strength."
        ),
        "formulas_latex": [
            r"\tau_{cr} = k_\tau \frac{\pi^2 E}{12 (1 - \nu^2)} \left(\frac{t}{d}\right)^2",
            r"k_\tau = 5.34 + 4.00 \left(\frac{d}{a}\right)^2 \quad (a/d \ge 1)",
            r"k_\tau = 4.00 + 5.34 \left(\frac{d}{a}\right)^2 \quad (a/d < 1)",
            r"V_{cr} = \tau_{cr}\, d\, t",
            r"\lambda_w = \sqrt{\frac{f_y}{\sqrt{3}\, \tau_{cr}}}",
        ],
    },
    "mechanical/G-5003": {
        "group": "steel-plates",
        "slug": "g-5003-plate-buckling-interaction",
        "featured_case": "G-5003-V3",
        "guidance": (
            "Use this when a web panel carries bending and shear together, with or without axial compression. Work out the critical stress of the panel for each component on its own first (G-5001 for compression and bending, G-5002 for shear), then enter the stresses that act. A sum below 1 means no elastic buckling; the load factor says how far you are from it."
        ),
        "formulas_latex": [
            r"R_c = \frac{\sigma_c}{\sigma_{c,cr}}",
            r"R_b = \frac{\sigma_b}{\sigma_{b,cr}}",
            r"R_s = \frac{\tau}{\tau_{cr}}",
            r"\Sigma = R_c + R_b^2 + R_s^2",
            r"\alpha_{cr} R_c + \alpha_{cr}^2 \left(R_b^2 + R_s^2\right) = 1",
        ],
    },
    "mechanical/G-6506": {
        "group": "steel-beams",
        "slug": "g-6506-beam-line-connection",
        "featured_case": "G-6506-V1",
        "guidance": (
            "Use this when the connection is too soft or too weak to be treated as a linear spring: flush end plates, angle cleats and similar partially restrained connections. Enter the three parameters of the connection curve from tests or a published fit. Compare the end moment with the linear value to see how much the connection has softened, and use the secant stiffness in a frame analysis at this load level."
        ),
        "formulas_latex": [
            r"M = M_F - \frac{2 E I}{L} \theta",
            r"M_F = \frac{w L^2}{12} + \frac{P L}{8}",
            r"M = \frac{S_i \theta}{\left[1 + \left(\theta / \theta_0\right)^n\right]^{1/n}}",
            r"\theta_0 = \frac{M_u}{S_i}",
            r"M_m = \frac{w L^2}{8} + \frac{P L}{4} - M_e",
            r"S_s = \frac{M_e}{\theta}",
        ],
    },
    "mechanical/G-8006": {
        "group": "steel-beams",
        "slug": "g-8006-beam-deflection-check",
        "featured_case": "G-8006-V1",
        "guidance": (
            "Use this as the quick serviceability check of a beam: pick the support condition, enter the unfactored loads and the limit from your design standard as the n of span/n. If the beam fails, the required second moment of area tells you how much stiffer the section has to be. For other load positions or continuous beams use the beam formula and continuous beam calculations."
        ),
        "formulas_latex": [
            r"\delta = \frac{k_w w L^4}{E I} + \frac{k_P P L^3}{E I}",
            r"k_w = \frac{5}{384}, \quad k_P = \frac{1}{48} \quad \text{(simply supported)}",
            r"k_w = \frac{1}{384}, \quad k_P = \frac{1}{192} \quad \text{(fixed both ends)}",
            r"k_w = \frac{1}{8}, \quad k_P = \frac{1}{3} \quad \text{(cantilever)}",
            r"\delta_{lim} = \frac{L}{n}",
            r"I_{req} = I \frac{\delta}{\delta_{lim}}",
        ],
    },
    "mechanical/G-8605": {
        "group": "steel-sections",
        "slug": "g-8605-surface-area-paint",
        "featured_case": "G-8605-V1",
        "guidance": (
            "Use this to price or order paint for steelwork and to convert between tonnage and painted area. Take the painted perimeter and mass per metre from the section table, and the volume solids from the paint data sheet. Run it once per section size and once per coat type, then add the volumes. Set a loss fraction that suits the application method; with zero loss the answer is the theoretical minimum."
        ),
        "formulas_latex": [
            r"A_m = P",
            r"A_t = \frac{1000 P}{m}",
            r"A = P L",
            r"q_0 = \frac{1000\, VS}{DFT}",
            r"q = q_0 (1 - k)",
            r"V = \frac{n A}{q}",
            r"WFT = \frac{DFT}{VS}",
        ],
    },
    "mechanical/G-7301": {
        "group": "steel-beams",
        "slug": "g-7301-purlin-biaxial-bending",
        "featured_case": "G-7301-V1",
        "guidance": (
            "Use this for roof purlins and side rails that span simply between frames. Enter the vertical load per metre of purlin and the roof slope; choose the sag rod arrangement to see how much weak-axis bending it removes. The sag rod force is what this one purlin adds to the rod, so sum it down the slope for the top rod. Check the resistance, including uplift, to your design standard."
        ),
        "formulas_latex": [
            r"q_n = q \cos\alpha",
            r"q_p = q \sin\alpha",
            r"M_x = \frac{q_n L^2}{8}",
            r"M_y = \frac{q_p L^2}{8} \quad \text{(no rod)}",
            r"M_{y,r} = \frac{q_p L^2}{32}, \quad M_{y,s} = \frac{9 q_p L^2}{512}, \quad N_r = 0.625\, q_p L",
            r"M_{y,r} = \frac{q_p L^2}{90}, \quad M_{y,s} = \frac{q_p L^2}{112.5}, \quad N_r = 0.367\, q_p L",
            r"\sigma = \frac{M_x}{W_x} + \frac{M_y}{W_y}",
        ],
    },
    "mechanical/G-8205": {
        "group": "steel-beams",
        "slug": "g-8205-crane-girder-forces",
        "featured_case": "G-8205-V1",
        "guidance": (
            "Use this for simply supported crane runway girders. List the wheels of one crane, or of two cranes with the gap between them, in order along the runway. Take the dynamic factor and the lateral force fraction from your design standard for the crane class. The column reaction is the largest load from the two girders meeting at a column, which is the crane load for the column and bracket design."
        ),
        "formulas_latex": [
            r"M_{max} = \varphi M_{wheels} + \frac{g L^2}{8}",
            r"V_{max} = \varphi V_{wheels} + \frac{g L}{2}",
            r"R_{max} = \varphi \sum P_i \left(1 - \frac{|x_i|}{L}\right) + g L",
            r"M_H = \eta M_{wheels}",
            r"H_{max} = \eta \sum P_i \left(1 - \frac{|x_i|}{L}\right)",
        ],
    },
    "mechanical/G-9601": {
        "group": "steel-sections",
        "slug": "g-9601-member-weight-summary",
        "featured_case": "G-9601-V1",
        "guidance": (
            "Use this to total the steel in a member list for estimating, transport and lifting. Enter one row per member type with its mass per metre, length and number. Add an allowance for connections if the list holds main members only. The heaviest piece tells you what the crane and the truck have to take."
        ),
        "formulas_latex": [
            r"M_0 = \sum m_i L_i n_i",
            r"M_a = a M_0",
            r"M = M_0 + M_a",
            r"W = M g",
        ],
    },
    "mechanical/G-5401": {
        "group": "steel-plates",
        "slug": "g-5401-plate-girder-sizing",
        "featured_case": "G-5401-V1",
        "guidance": (
            "Use this to start the design of a welded plate girder before any code check. Enter the design moment, the bending stress you intend to work at, and the web slenderness you are aiming for. The result gives a depth, a web thickness and a flange area to round to real plates. If deflection governs the depth, the girder is deeper than the least-weight one but only slightly heavier. Then check the rounded section to your design standard."
        ),
        "formulas_latex": [
            r"W = \frac{M}{f}",
            r"h_{opt} = \left(1.5\, W \lambda\right)^{1/3}",
            r"h_{min} = \frac{5 \sigma_s L n}{24 E}",
            r"t_w = \frac{h}{\lambda}",
            r"A_f = \frac{W}{h} - \frac{t_w h}{6}",
            r"A = 2 A_f + t_w h",
        ],
    },
    "mechanical/G-9002": {
        "group": "steel-systems",
        "slug": "g-9002-parallel-chord-truss",
        "featured_case": "G-9002-V1",
        "guidance": (
            "Use this for a quick sizing of a parallel-chord roof or floor truss with equal purlin or beam loads at the panel points. Choose the layout, the number of panels and which chord is loaded. The outputs are the largest force in each member type, enough to size chords, diagonals and verticals. For unequal loads, partial loading or other shapes, enter the truss in the general plane truss calculation."
        ),
        "formulas_latex": [
            r"R = \frac{(n - 1) P}{2}",
            r"M_j = \frac{P p\, j (n - j)}{2}",
            r"N = \frac{M_j}{h}",
            r"V_k = \frac{P (n + 1 - 2k)}{2}",
            r"D = \frac{V_k}{\sin\theta}",
            r"\tan\theta = \frac{h}{p}",
        ],
    },
    "mechanical/G-9006": {
        "group": "steel-systems",
        "slug": "g-9006-vierendeel-girder-approximate",
        "featured_case": "G-9006-V1",
        "guidance": (
            "Use this for a first sizing of a Vierendeel girder with equal chords and equal panels. The largest chord moment is in the end panels, where it acts with a small axial force; the largest chord force is at midspan. The posts next to the supports carry the largest moments, and their joints usually govern. Follow up with a frame analysis, and check deflection, before final sizes."
        ),
        "formulas_latex": [
            r"V_k = \frac{P (n + 1 - 2k)}{2}",
            r"M_c = \frac{V_k p}{4}",
            r"V_c = \frac{V_k}{2}",
            r"N_c = \frac{M_{mid}}{h}",
            r"M_p = \frac{(V_j + V_{j+1}) p}{4}",
            r"V_p = \frac{2 M_p}{h}",
        ],
    },
    "mechanical/G-3510": {
        "group": "steel-beams",
        "slug": "g-3510-i-section-warping-torsion",
        "featured_case": "G-3510-V3",
        "guidance": (
            "Use this when a load sits off the web line of an I-beam, so the beam twists as well as bends. Enter the torque as load times eccentricity, at midspan or per metre. The warping stress at the flange tips adds to the bending stress and often exceeds it, and the twist shows quickly whether an open section is workable at all. The ends must be fork supports: twist prevented, flanges free to warp."
        ),
        "formulas_latex": [
            r"a = \sqrt{\frac{E I_w}{G J}}",
            r"B = \frac{T a}{2} \tanh\frac{L}{2a} + m_t a^2 \left(1 - \frac{1}{\cosh\frac{L}{2a}}\right)",
            r"\sigma_w = \frac{6 B}{t_f b^2 h_0}",
            r"\sigma = \frac{M_x}{W_x} + \sigma_w",
            r"\varphi = \frac{1}{G J}\left[\frac{T}{2}\left(\frac{L}{2} - a \tanh\frac{L}{2a}\right) + m_t \left(\frac{L^2}{8} - a^2 \left(1 - \frac{1}{\cosh\frac{L}{2a}}\right)\right)\right]",
            r"J = \frac{2 b t_f^3 + h_0 t_w^3}{3}",
            r"I_w = \frac{t_f b^3 h_0^2}{24}",
        ],
    },
    "mechanical/G-8215": {
        "group": "steel-systems",
        "slug": "g-8215-stepped-column-bent",
        "featured_case": "G-8215-V2",
        "guidance": (
            "Use this for the transverse bent of a single-bay crane building with stepped columns. Enter the couples that the crane girder reactions put on the columns at the steps, the lateral crane forces and any force at the top, one load case at a time. The results are the force in the roof member and the column moments at the step and at the base. Combine the cases with their load factors afterwards, and take the sign convention from the assumptions."
        ),
        "formulas_latex": [
            r"\delta = \frac{H_u^3}{3 E I_u} + \frac{H^3 - H_u^3}{3 E I_l}",
            r"\Delta_M = \frac{M \left(H^2 - H_u^2\right)}{2 E I_l}",
            r"X = \frac{\Delta_{left} - \Delta_{right}}{2 \delta}",
            r"M_A = M_1 + T_1 (H - c) + (F - X) H",
            r"M_B = M_2 + T_2 (H - c) + X H",
        ],
    },
    "mechanical/G-9405": {
        "group": "steel-systems",
        "slug": "g-9405-equipment-support-legs",
        "featured_case": "G-9405-V1",
        "guidance": (
            "Use this for a tank, vessel or machine standing on three or more legs on a circle. Run the lightest load case to find uplift and the anchor force, and the heaviest to find the leg compression. The stability ratio compares the weight moment about the tipping line with the overturning moment; the value you need comes from your design standard. Size the legs for the compression together with the leg moment."
        ),
        "formulas_latex": [
            r"M = H h_H",
            r"N_{max} = \frac{W}{n} + \frac{4 M}{n D}",
            r"N_{min} = \frac{W}{n} - \frac{4 M}{n D}",
            r"V = \frac{H}{n}",
            r"M_l = V l \ \text{(pinned)}, \quad \frac{V l}{2} \ \text{(fixed)}",
            r"k = \frac{W \frac{D}{2} \cos\frac{\pi}{n}}{M}",
        ],
    },
    "mechanical/G-5004": {
        "group": "steel-plates",
        "slug": "g-5004-en-internal-effective-width",
        "featured_case": "G-5004-V2",
        "guidance": (
            "Use this for a web, a box flange or any plate held along both long edges when its width-to-thickness ratio is beyond the class 3 limit. Enter the stress ratio from the stress distribution on the element: 1 for a flange in uniform compression, about -1 for a web in bending. The effective widths at the two edges are what you keep when you build the effective section; the strip between them is left out."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{235}{f_y}}",
            r"\bar{\lambda}_p = \frac{b/t}{28.4\, \varepsilon \sqrt{k_\sigma}}",
            r"\rho = \frac{\bar{\lambda}_p - 0.055 (3 + \psi)}{\bar{\lambda}_p^2} \le 1",
            r"b_{eff} = \rho\, b_c",
            r"b_c = \frac{b}{1 - \psi}",
            r"b_{e1} = \frac{2\, b_{eff}}{5 - \psi}",
        ],
    },
    "mechanical/G-5005": {
        "group": "steel-plates",
        "slug": "g-5005-en-outstand-effective-width",
        "featured_case": "G-5005-V1",
        "guidance": (
            "Use this for a flange outstand, an angle leg or any plate held along one long edge only. Say where the largest compression acts: at the free edge, as in a flange bent about the weak axis with its tip in compression, or at the supported edge. Under uniform compression the two give the same answer. The effective width is the part you keep in the effective section."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{235}{f_y}}",
            r"\bar{\lambda}_p = \frac{c/t}{28.4\, \varepsilon \sqrt{k_\sigma}}",
            r"\rho = \frac{\bar{\lambda}_p - 0.188}{\bar{\lambda}_p^2} \le 1",
            r"b_{eff} = \rho\, b_c",
            r"b_c = \frac{c}{1 - \psi}",
            r"k_\sigma = 0.57 - 0.21 \psi + 0.07 \psi^2",
        ],
    },
    "mechanical/G-5101": {
        "group": "steel-plates",
        "slug": "g-5101-en-web-shear-buckling",
        "featured_case": "G-5101-V1",
        "guidance": (
            "Use this for the web of a plate girder or a deep welded beam whose depth-to-thickness ratio is too large for the plastic shear resistance. Leave the stiffener spacing out when there are stiffeners only at the supports. Choose the end post that matches the detail at the girder end; a panel at an interior support counts as rigid. The result is the web part only; the flange part of clause 5.4 may be added but is usually small."
        ),
        "formulas_latex": [
            r"V_{bw,Rd} = \frac{\chi_w f_{yw} h_w t}{\sqrt{3}\, \gamma_{M1}}",
            r"\bar{\lambda}_w = \frac{h_w}{86.4\, t\, \varepsilon}",
            r"\bar{\lambda}_w = \frac{h_w}{37.4\, t\, \varepsilon \sqrt{k_\tau}}",
            r"k_\tau = 5.34 + 4.00 \left(\frac{h_w}{a}\right)^2",
            r"k_\tau = 4.00 + 5.34 \left(\frac{h_w}{a}\right)^2",
            r"\varepsilon = \sqrt{\frac{235}{f_{yw}}}",
        ],
    },
    "mechanical/G-5015": {
        "group": "steel-plates",
        "slug": "g-5015-en-flange-induced-buckling",
        "featured_case": "G-5015-V1",
        "guidance": (
            "Use this early, when you choose the web thickness of a plate girder. A very thin web cannot hold a heavy compression flange in line, and the flange buckles into it. Pick the factor from what your design relies on: plastic rotation, the plastic moment or only the elastic moment. For a girder curved in elevation with the compression flange on the inside of the curve, enter the radius; the limit drops sharply."
        ),
        "formulas_latex": [
            r"\left(\frac{h_w}{t_w}\right)_{max} = \frac{k}{k_r} \frac{E}{f_{yf}} \sqrt{\frac{A_w}{A_{fc}}}",
            r"A_w = h_w t_w",
            r"k_r = \sqrt{1 + \frac{h_w E}{3 r f_{yf}}}",
            r"t_{w,min} = \left(h_w A_{fc} \left(\frac{f_{yf}}{k E}\right)^2\right)^{1/3}",
        ],
    },
    "mechanical/G-5102": {
        "group": "steel-plates",
        "slug": "g-5102-en-flange-shear-contribution",
        "featured_case": "G-5102-V1",
        "guidance": (
            "Use this after G-5101 when the web alone falls a little short in shear and the flanges are not fully used in bending. The flanges anchor the tension field in the web and add a modest amount; the more moment they already carry, the less they add. Add the result to the web contribution and keep the total below the limit that G-5101 returns."
        ),
        "formulas_latex": [
            r"V_{bf,Rd} = \frac{b_f t_f^2 f_{yf}}{c\, \gamma_{M1}} \left(1 - \left(\frac{M_{Ed}}{M_{f,Rd}}\right)^2\right)",
            r"c = a \left(0.25 + \frac{1.6\, b_f t_f^2 f_{yf}}{t\, h_w^2 f_{yw}}\right)",
            r"k_N = 1 - \frac{N_{Ed}}{2 b_f t_f f_{yf} / \gamma_{M0}}",
            r"M_{f,Rd} = \frac{b_f t_f f_{yf} (h_w + t_f)}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-5103": {
        "group": "steel-plates",
        "slug": "g-5103-en-shear-bending-interaction",
        "featured_case": "G-5103-V1",
        "guidance": (
            "Use this at sections of a plate girder where a large moment and a large shear occur together, typically over an interior support. Take the web shear resistance from G-5101. Below half of it the moment resistance is untouched. Above it, the part of the moment that the web would carry is cut back; the flanges keep theirs. Sections closer than half the web depth to a stiffened support need not be checked."
        ),
        "formulas_latex": [
            r"\eta_{MV} = \bar{\eta}_1 + \left(1 - \frac{M_{f,Rd}}{M_{pl,Rd}}\right) \left(2 \bar{\eta}_3 - 1\right)^2",
            r"\bar{\eta}_1 = \frac{M_{Ed}}{M_{pl,Rd}}",
            r"\bar{\eta}_3 = \frac{V_{Ed}}{V_{bw,Rd}}",
            r"M_{V,Rd} = M_{pl,Rd} \left(1 - \left(1 - \frac{M_{f,Rd}}{M_{pl,Rd}}\right) \left(2 \bar{\eta}_3 - 1\right)^2\right)",
        ],
    },
    "mechanical/G-5206": {
        "group": "steel-plates",
        "slug": "g-5206-en-transverse-force-resistance",
        "featured_case": "G-5206-V1",
        "guidance": (
            "Use this where a concentrated load or a reaction enters a girder through its flange and there is no stiffener under it: a crane wheel, a beam resting on the top flange, a support during launching. Choose the load type from how the force leaves the web. The stiff bearing length is the width of the load after spreading at 45 degrees through any plates on the flange. If the resistance is too low, a longer bearing or a stiffener under the load is the usual answer."
        ),
        "formulas_latex": [
            r"F_{Rd} = \frac{f_{yw} L_{eff} t_w}{\gamma_{M1}}",
            r"L_{eff} = \chi_F\, \ell_y",
            r"\chi_F = \frac{0.5}{\bar{\lambda}_F} \le 1.0",
            r"\bar{\lambda}_F = \sqrt{\frac{\ell_y t_w f_{yw}}{F_{cr}}}",
            r"F_{cr} = 0.9\, k_F E \frac{t_w^3}{h_w}",
            r"m_1 = \frac{f_{yf} b_f}{f_{yw} t_w}",
            r"m_2 = 0.02 \left(\frac{h_w}{t_f}\right)^2",
            r"\ell_y = s_s + 2 t_f \left(1 + \sqrt{m_1 + m_2}\right)",
        ],
    },
    "mechanical/G-5207": {
        "group": "steel-plates",
        "slug": "g-5207-en-transverse-force-interaction",
        "featured_case": "G-5207-V1",
        "guidance": (
            "Use this after G-5206 when the concentrated force acts where the girder is also heavily bent, with the force on the compression flange. Enter the bending utilization of the effective section as a number. The check only bites when both utilizations are high; the result also tells you how much force or bending the other one still leaves room for."
        ),
        "formulas_latex": [
            r"\eta_2 + 0.8\, \eta_1 \le 1.4",
            r"\eta_2 = \frac{F_{Ed}}{F_{Rd}}",
            r"\eta_{1,max} = \frac{1.4 - \eta_2}{0.8} \le 1.0",
            r"F_{max} = F_{Rd} \left(1.4 - 0.8\, \eta_1\right) \le F_{Rd}",
        ],
    },
    "mechanical/G-5302": {
        "group": "steel-plates",
        "slug": "g-5302-en-rigid-end-post",
        "featured_case": "G-5302-V1",
        "guidance": (
            "Use this when you rely on a rigid end post in the shear buckling check (G-5101) and need to size it. A rigid end post is a pair of double-sided stiffeners at the girder end that works as a short vertical beam and anchors the tension field of the end panel. Move the stiffeners apart to reduce the area each one needs. If you only have one stiffener at the end, the end post is non-rigid."
        ),
        "formulas_latex": [
            r"A_{e,min} = \frac{4 h_w t^2}{e}",
            r"e_{min} = 0.1\, h_w",
            r"W_{min} = 4 h_w t^2",
        ],
    },
    "mechanical/G-5305": {
        "group": "steel-plates",
        "slug": "g-5305-en-intermediate-transverse-stiffener",
        "featured_case": "G-5305-V1",
        "guidance": (
            "Use this for the stiffeners between the supports of a plate girder. To count as a rigid support in the shear buckling check, a stiffener needs a minimum second moment of area, which grows quickly as the stiffeners move closer together. Give the design shear and the web slenderness from G-5101 to get the axial force for the strut check of the stiffener."
        ),
        "formulas_latex": [
            r"I_{st,min} = \frac{1.5\, h_w^3 t^3}{a^2}",
            r"I_{st,min} = 0.75\, h_w t^3",
            r"I_{st} = \frac{t_s (2 b_s + t)^3}{12} + \frac{(b_{w,eff} - t_s)\, t^3}{12}",
            r"b_{w,eff} = 30\, \varepsilon\, t + t_s",
            r"N_{st} = V_{Ed} - \frac{f_{yw} h_w t}{\bar{\lambda}_w^2 \sqrt{3}\, \gamma_{M1}}",
            r"A_{st} = 2 b_s t_s + b_{w,eff}\, t",
        ],
    },
    "mechanical/G-5309": {
        "group": "steel-plates",
        "slug": "g-5309-en-stiffener-torsional-buckling",
        "featured_case": "G-5309-V1",
        "guidance": (
            "Use this for flat, tee, angle or bulb stiffeners on webs and compression plates. A slender open stiffener can twist about its welded edge before the plate it stiffens buckles. For a flat the check comes down to a width-to-thickness limit, about 10.5 for S355 and 13 for S235; the result gives it for your steel."
        ),
        "formulas_latex": [
            r"\frac{I_T}{I_p} \ge 5.3\, \frac{f_y}{E}",
            r"I_T = \frac{b t^3}{3}",
            r"I_p = \frac{b^3 t}{3} + \frac{b t^3}{12}",
            r"\left(\frac{b}{t}\right)_{max} = \sqrt{\frac{E}{5.3 f_y} - \frac{1}{4}}",
        ],
    },
    "mechanical/G-5008": {
        "group": "steel-plates",
        "slug": "g-5008-en-shear-lag-width",
        "featured_case": "G-5008-V1",
        "guidance": (
            "Use this for wide flanges, such as box girder flanges or the deck plate of a bridge, where the parts far from the web carry less stress than simple beam theory gives. Shear lag matters once the flange width b_0 exceeds one fiftieth of the length between points of zero moment. Use the elastic width for serviceability and fatigue, and the larger ultimate limit state width for resistance."
        ),
        "formulas_latex": [
            r"b_{eff} = \beta\, b_0",
            r"\kappa = \frac{\alpha_0 b_0}{L_e}, \quad \alpha_0 = \sqrt{1 + \frac{A_{sl}}{b_0 t}}",
            r"\kappa \le 0.02: \quad \beta = 1.0",
            r"\beta_1 = \frac{1}{1 + 6.4 \kappa^2}, \quad \beta_2 = \frac{1}{1 + 6.0 \left(\kappa - \frac{1}{2500 \kappa}\right) + 1.6 \kappa^2}",
            r"\kappa > 0.70: \quad \beta_1 = \frac{1}{5.9 \kappa}, \quad \beta_2 = \frac{1}{8.6 \kappa}",
            r"\beta_0 = \left(0.55 + \frac{0.025}{\kappa}\right) \beta_1 \le \beta_1",
            r"A_{eff} = A_{c,eff}\, \beta^{\kappa} \ge A_{c,eff}\, \beta",
            r"\frac{\sigma_2}{\sigma_1} = 1.25\, (\beta - 0.20) \ge 0",
        ],
    },
    "mechanical/G-5308": {
        "group": "steel-plates",
        "slug": "g-5308-en-web-flange-weld",
        "featured_case": "G-5308-V1",
        "guidance": (
            "Use this to get the force for the fillet welds between the web and the flanges of a welded plate girder. While the shear stays below what the web contributes to the buckling resistance, the welds only need to carry the nominal flow. Above that the web works with a tension field and the welds have to develop the full shear strength of the web. Take the result to a weld calculation to size the throat."
        ),
        "formulas_latex": [
            r"V_{lim} = \frac{\chi_w f_{yw} h_w t}{\sqrt{3}\, \gamma_{M1}}",
            r"V_{Ed} \le V_{lim}: \quad v_{Ed} = \frac{V_{Ed}}{h_w}",
            r"V_{Ed} > V_{lim}: \quad v_{Ed} = \frac{\eta f_{yw} t}{\sqrt{3}\, \gamma_{M1}}",
        ],
    },
    "mechanical/G-5410": {
        "group": "steel-plates",
        "slug": "g-5410-en-corrugated-web-girder",
        "featured_case": "G-5410-V1",
        "guidance": (
            "Use this for I-girders with a trapezoidally folded web. The folds keep a thin web from buckling in shear without stiffeners. Two modes are checked: buckling of one flat fold between fold lines, and buckling of the whole web across several folds. Deeper corrugations raise the global resistance; shorter folds raise the local one. The web carries no bending, so the moment resistance comes from the flanges alone."
        ),
        "formulas_latex": [
            r"V_{bw,Rd} = \chi_c \frac{f_{yw}}{\gamma_{M1} \sqrt{3}} h_w t_w, \quad \chi_c = \min(\chi_{c,l};\, \chi_{c,g})",
            r"\chi_{c,l} = \frac{1.15}{0.9 + \bar{\lambda}_{c,l}} \le 1.0, \quad \bar{\lambda}_{c,l} = \sqrt{\frac{f_{yw}}{\tau_{cr,l} \sqrt{3}}}",
            r"\tau_{cr,l} = 4.83\, E \left(\frac{t_w}{a_{max}}\right)^2",
            r"\chi_{c,g} = \frac{1.5}{0.5 + \bar{\lambda}_{c,g}^2} \le 1.0, \quad \bar{\lambda}_{c,g} = \sqrt{\frac{f_{yw}}{\tau_{cr,g} \sqrt{3}}}",
            r"\tau_{cr,g} = \frac{32.4}{t_w h_w^2} \sqrt[4]{D_x D_z^3}",
            r"D_x = \frac{E t_w^3}{12 (1 - \nu^2)} \frac{w}{s}, \quad D_z = \frac{E I_z}{w}",
            r"a_2 = \sqrt{a_3^2 + a_4^2}, \quad w = a_1 + a_4, \quad s = a_1 + a_2, \quad I_z = \frac{t_w a_3^2 (3 a_1 + a_2)}{12}",
            r"M_{y,Rd} = \min\left(\frac{b_2 t_2 f_{yf} f_T}{\gamma_{M0}};\, \frac{b_1 t_1 f_{yf} f_T}{\gamma_{M0}};\, \frac{b_1 t_1 \chi f_{yf}}{\gamma_{M1}}\right) \left(h_w + \frac{t_1 + t_2}{2}\right)",
            r"f_T = 1 - 0.4 \sqrt{\frac{\sigma_x(M_z)}{f_{yf} / \gamma_{M0}}}",
        ],
    },
    "mechanical/G-5208": {
        "group": "steel-plates",
        "slug": "g-5208-gb-local-compression-stress",
        "featured_case": "G-5208-V1",
        "guidance": (
            "Use this when a concentrated load, such as a crane wheel, a secondary beam or a support reaction, bears on a beam flange where the web has no bearing stiffener. The load is taken to spread through the flange (and rail) over a length l_z of web. If the stress is too high, add a bearing stiffener or thicken the web. For crane girders of heavy duty class the load is increased by 1.35."
        ),
        "formulas_latex": [
            r"\sigma_c = \frac{\psi F}{t_w l_z} \le f",
            r"l_z = 3.25 \sqrt[3]{\frac{I_R + I_f}{t_w}}",
            r"l_z = a + 5 h_y + 2 h_R",
        ],
    },
    "mechanical/G-5306": {
        "group": "steel-plates",
        "slug": "g-5306-gb-transverse-stiffener-sizing",
        "featured_case": "G-5306-V1",
        "guidance": (
            "Use this to pick or check the plate stiffeners across a beam web. The rules set how far apart they may be, how far they stand out from the web, and how thick they are for that outstand. Stiffeners on one side need to stand out 20 % more. When the web also has a longitudinal stiffener, the transverse ones must be stiff enough to support it."
        ),
        "formulas_latex": [
            r"0.5 h_0 \le a \le 2 h_0",
            r"b_s \ge \frac{h_0}{30} + 40",
            r"t_s \ge \frac{b_s}{15} \quad \text{or} \quad t_s \ge \frac{b_s}{19}",
            r"I_z \ge 3 h_0 t_w^3",
            r"I_z = \frac{t_s (2 b_s + t_w)^3}{12} \quad \text{or} \quad I_z = \frac{t_s b_s^3}{3}",
        ],
    },
    "mechanical/G-5307": {
        "group": "steel-plates",
        "slug": "g-5307-gb-longitudinal-stiffener",
        "featured_case": "G-5307-V1",
        "guidance": (
            "Use this for deep, thin webs that need a longitudinal stiffener in the compression zone. It gives where the stiffener goes, between h_c/2.5 and h_c/2 from the compression edge, and how stiff it has to be. The stiffness needed rises quickly once the transverse stiffeners are more than 0.85 web depths apart."
        ),
        "formulas_latex": [
            r"\frac{a}{h_0} \le 0.85: \quad I_y \ge 1.5 h_0 t_w^3",
            r"\frac{a}{h_0} > 0.85: \quad I_y \ge \left(2.5 - 0.45 \frac{a}{h_0}\right) \left(\frac{a}{h_0}\right)^2 h_0 t_w^3",
            r"\frac{h_c}{2.5} \le h_1 \le \frac{h_c}{2}",
        ],
    },
    "mechanical/G-5105": {
        "group": "steel-plates",
        "slug": "g-5105-gb-post-buckling-shear",
        "featured_case": "G-5105-V1",
        "guidance": (
            "Use this for welded I-beams under static load whose thin web is allowed to buckle in shear. After buckling the web still carries shear through a diagonal tension field, so the resistance is well above the buckling load. The price is extra force in the stiffeners: an axial force in the intermediate ones and a horizontal pull on the support stiffener. Not for crane girders."
        ),
        "formulas_latex": [
            r"\lambda_{n,s} \le 0.8: \quad V_u = h_w t_w f_v",
            r"0.8 < \lambda_{n,s} \le 1.2: \quad V_u = h_w t_w f_v \left[1 - 0.5 (\lambda_{n,s} - 0.8)\right]",
            r"\lambda_{n,s} > 1.2: \quad V_u = \frac{h_w t_w f_v}{\lambda_{n,s}^{1.2}}",
            r"\frac{a}{h_0} \le 1: \quad \lambda_{n,s} = \frac{h_0 / t_w}{37 \eta \sqrt{4 + 5.34 (h_0/a)^2}} \cdot \frac{1}{\varepsilon_k}",
            r"\frac{a}{h_0} > 1: \quad \lambda_{n,s} = \frac{h_0 / t_w}{37 \eta \sqrt{5.34 + 4 (h_0/a)^2}} \cdot \frac{1}{\varepsilon_k}",
            r"\tau_{cr} = f_v, \quad \left[1 - 0.59 (\lambda_{n,s} - 0.8)\right] f_v, \quad \frac{1.1 f_v}{\lambda_{n,s}^2}",
            r"N_s = V_u - \tau_{cr} h_w t_w + F",
            r"H = (V_u - \tau_{cr} h_w t_w) \sqrt{1 + (a/h_0)^2}",
            r"A_c = \frac{3 h_0 H}{16 e f}",
        ],
    },
    "mechanical/G-5106": {
        "group": "steel-plates",
        "slug": "g-5106-gb-post-buckling-moment",
        "featured_case": "G-5106-V1",
        "guidance": (
            "Use this with G-5105 for welded I-beams whose web is slender in bending. Part of the compressed web is taken as ineffective, which lowers the section modulus slightly; for most girders the loss is a few percent. Where high moment and high shear occur at the same section, the interaction limits them: shear up to half of V_u does not reduce the moment resistance, and a moment the flanges can carry alone does not reduce the shear resistance."
        ),
        "formulas_latex": [
            r"M_{eu} = \gamma_x \alpha_e W_x f",
            r"\alpha_e = 1 - \frac{(1 - \rho) h_c^3 t_w}{2 I_x}",
            r"\lambda_{n,b} \le 0.85: \quad \rho = 1.0",
            r"0.85 < \lambda_{n,b} \le 1.25: \quad \rho = 1 - 0.82 (\lambda_{n,b} - 0.85)",
            r"\lambda_{n,b} > 1.25: \quad \rho = \frac{1}{\lambda_{n,b}} \left(1 - \frac{0.2}{\lambda_{n,b}}\right)",
            r"\lambda_{n,b} = \frac{2 h_c / t_w}{177} \cdot \frac{1}{\varepsilon_k} \quad \text{or} \quad \frac{2 h_c / t_w}{138} \cdot \frac{1}{\varepsilon_k}",
            r"M_f = \left(A_{f1} \frac{h_{m1}^2}{h_{m2}} + A_{f2} h_{m2}\right) f",
            r"\left(\frac{V}{0.5 V_u} - 1\right)^2 + \frac{M - M_f}{M_{eu} - M_f} \le 1.0",
        ],
    },
    "mechanical/G-2404": {
        "group": "steel-columns",
        "slug": "g-2404-gb-lattice-equivalent-slenderness",
        "featured_case": "G-2404-V1",
        "guidance": (
            "Use this for columns built from two, three or four limbs joined by battens or lacing. About an axis that passes through the open space between limbs, the connection deforms in shear and the column buckles earlier than its plain slenderness suggests. Put the equivalent slenderness into the column stability check (G-2302). Lacing costs only a few percent; battens cost more unless the limbs are stocky between battens."
        ),
        "formulas_latex": [
            r"\lambda_{0x} = \sqrt{\lambda_x^2 + \lambda_1^2}",
            r"\lambda_{0x} = \sqrt{\lambda_x^2 + 27 \frac{A}{A_{1x}}}",
            r"\lambda_{0x} = \sqrt{\lambda_x^2 + 40 \frac{A}{A_{1x}}}, \quad \lambda_{0y} = \sqrt{\lambda_y^2 + 40 \frac{A}{A_{1y}}}",
            r"\lambda_{0x} = \sqrt{\lambda_x^2 + \frac{42 A}{A_1 (1.5 - \cos^2\theta)}}",
            r"\lambda_{0y} = \sqrt{\lambda_y^2 + \frac{42 A}{A_1 \cos^2\theta}}",
        ],
    },
    "mechanical/G-2405": {
        "group": "steel-columns",
        "slug": "g-2405-gb-lattice-limb-shear",
        "featured_case": "G-2405-V1",
        "guidance": (
            "Use this after G-2404 to design the lacing or battens of a built-up column and to check that a single limb will not buckle first. The column is given a notional shear that depends only on its area and steel grade. Split it between the connecting planes, then size the lacing bars as struts or the battens for shear and bending."
        ),
        "formulas_latex": [
            r"V = \frac{A f}{85\, \varepsilon_k}",
            r"V_1 = \frac{V}{n_p}",
            r"\lambda_1 \le 0.7\, \lambda_{max}",
            r"\lambda_1 \le 40\, \varepsilon_k, \quad \lambda_1 \le 0.5\, \lambda_{max}",
            r"N_d = \frac{V_1}{n_d \sin\alpha}",
            r"T = \frac{V_1 l_1}{c}, \quad M_b = \frac{V_1 l_1}{2}",
        ],
    },
    "mechanical/G-4407": {
        "group": "steel-stability",
        "slug": "g-4407-gb-column-bracing-force",
        "featured_case": "G-4407-V1",
        "guidance": (
            "Use this to size a brace, tie or strut whose job is to shorten the buckling length of a column or a truss chord. The force is a small fraction of the compression in the braced member, about 1/60 for one brace at mid-height. When one brace line holds several columns, their forces add up with a reduction for the number of columns. Add any other force the brace carries at the same time."
        ),
        "formulas_latex": [
            r"F_{b1} = \frac{N}{60}",
            r"F_{b1} = \frac{N}{240\, \alpha (1 - \alpha)}",
            r"F_{bm} = \frac{N}{42 \sqrt{m + 1}}",
            r"F_{bn} = \frac{\sum N_i}{60} \left(0.6 + \frac{0.4}{n}\right)",
            r"F = \frac{\sum N}{42 \sqrt{m + 1}} \left(0.6 + \frac{0.4}{n}\right)",
        ],
    },
    "mechanical/G-1406": {
        "group": "steel-sections",
        "slug": "g-1406-gb-compression-plate-slenderness",
        "featured_case": "G-1406-V1",
        "guidance": (
            "Use this to check that the web, flange, wall or leg of a column is stocky enough not to buckle locally before the column itself does. The limit grows with the slenderness of the member, because a slender column fails at a lower stress. If the column carries less than its stability resistance, enter the load ratio and the limit is relaxed. A plate over the limit needs a stiffener or the effective-section check in G-2306."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{235/f_y}, \quad 30 \le \lambda \le 100",
            r"\frac{h_0}{t_w} \le (25 + 0.5 \lambda)\, \varepsilon_k, \quad \frac{b}{t_f} \le (10 + 0.1 \lambda)\, \varepsilon_k",
            r"\frac{b}{t} \le 40\, \varepsilon_k",
            r"\frac{h_0}{t_w} \le (15 + 0.2 \lambda)\, \varepsilon_k \;\text{or}\; (13 + 0.17 \lambda)\, \varepsilon_k",
            r"\frac{w}{t} \le 15\, \varepsilon_k, \quad \frac{D}{t} \le 100\, \varepsilon_k^2",
            r"\alpha = \sqrt{\frac{\varphi A f}{N}}",
        ],
    },
    "mechanical/G-2304": {
        "group": "steel-columns",
        "slug": "g-2304-gb-torsional-equivalent-slenderness",
        "featured_case": "G-2304-V1",
        "guidance": (
            "Use this for columns and struts that can twist as they buckle: tees, double angles, single angles, channels and cruciform sections. Twisting lowers the buckling load, and the standard handles it by raising the slenderness. Put the result into the column stability check (G-2302) in place of the plain slenderness. For double angles and unequal single angles only the leg width and thickness are needed."
        ),
        "formulas_latex": [
            r"i_0^2 = i_x^2 + i_y^2 + x_s^2 + y_s^2, \quad I_0 = A\, i_0^2",
            r"\lambda_z = \sqrt{\frac{I_0}{I_t/25.7 + I_\omega/l_\omega^2}}",
            r"\lambda_{yz} = \left[\frac{(\lambda_y^2 + \lambda_z^2) + \sqrt{(\lambda_y^2 + \lambda_z^2)^2 - 4 \left(1 - \frac{y_s^2}{i_0^2}\right) \lambda_y^2 \lambda_z^2}}{2}\right]^{1/2}",
            r"\lambda_{yz} = \lambda_{large} \left[1 + k \left(\frac{\lambda_{small}}{\lambda_{large}}\right)^2\right], \quad \lambda_z = c\, \frac{b}{t}",
            r"k, c = 0.16, 3.9;\; 0.25, 5.1;\; 0.06, 3.7;\; 0.25, 4.21",
            r"\lambda_{xyz} = \pi \sqrt{\frac{E A}{N_{xyz}}}",
            r"(N_x - N)(N_y - N)(N_z - N) - N^2 (N_x - N) \frac{y_s^2}{i_0^2} - N^2 (N_y - N) \frac{x_s^2}{i_0^2} = 0",
            r"N_x = \frac{\pi^2 E A}{\lambda_x^2}, \quad N_y = \frac{\pi^2 E A}{\lambda_y^2}, \quad N_z = \frac{1}{i_0^2} \left(\frac{\pi^2 E I_\omega}{l_\omega^2} + G I_t\right)",
        ],
    },
    "mechanical/G-2306": {
        "group": "steel-columns",
        "slug": "g-2306-gb-compression-effective-section",
        "featured_case": "G-2306-V1",
        "guidance": (
            "Use this when a column has a web, box wall or angle leg thinner than the limits in G-1406 allow. The plate buckles early but keeps carrying load near its edges, so only part of its area counts. The calculation gives that fraction and the reduced area, then checks strength and stability with it. Flanges of H-sections are not reduced here and must still meet their own limit."
        ),
        "formulas_latex": [
            r"\rho = \frac{1}{\lambda_{n,p}} \left(1 - \frac{0.19}{\lambda_{n,p}}\right), \quad \lambda_{n,p} = \frac{b/t}{56.2\, \varepsilon_k}",
            r"\rho \ge (29\, \varepsilon_k + 0.25 \lambda)\, \frac{t}{b}",
            r"\rho = \frac{1}{\lambda_{n,p}} \left(1 - \frac{0.1}{\lambda_{n,p}}\right), \quad \lambda_{n,p} = \frac{w/t}{16.8\, \varepsilon_k}",
            r"\rho \ge (5\, \varepsilon_k + 0.13 \lambda)\, \frac{t}{w}",
            r"A_e = \sum \rho_i A_i",
            r"\frac{N}{A_{ne}} \le f, \quad \frac{N}{\varphi A_e f} \le 1",
        ],
    },
    "mechanical/G-2305": {
        "group": "steel-columns",
        "slug": "g-2305-gb-single-angle-connection",
        "featured_case": "G-2305-V1",
        "guidance": (
            "Use this for a single-angle web member of a truss that is bolted or welded to the gusset plate through one leg only. The load enters off-centre, so the angle bends and twists as well as shortens. The standard allows it to be designed as an axially loaded member if the strength is cut to 85 % and the buckling resistance is multiplied by a factor that depends on the angle type and its slenderness. Thin legs need one more reduction."
        ),
        "formulas_latex": [
            r"\eta = 0.6 + 0.0015 \lambda",
            r"\eta = 0.5 + 0.0025 \lambda",
            r"\eta = 0.7",
            r"\lambda \ge 20, \quad \eta \le 1.0",
            r"\rho_e = 1.3 - \frac{0.3 w}{14\, t\, \varepsilon_k}",
            r"N_b = \eta\, \rho_e\, \varphi A f",
        ],
    },
    "mechanical/G-2307": {
        "group": "steel-columns",
        "slug": "g-2307-gb-allowable-slenderness",
        "featured_case": "G-2307-V1",
        "guidance": (
            "Use this to check that a strut, tie or brace is not too slender. The limits are not about strength. They keep members from sagging under their own weight, bending during transport and erection, or vibrating under moving loads. Compression members are held to 150 or 200, tension members to between 200 and 400 depending on the kind of structure."
        ),
        "formulas_latex": [
            r"[\lambda] = 150 \;\text{or}\; 200",
            r"N \le 0.5 N_R: [\lambda] = 200; \quad L \ge 60\,\text{m}: [\lambda] = 120",
            r"[\lambda] = 350,\; 250,\; 250,\; 250",
            r"[\lambda] = 300 \;\text{or}\; 200; \quad 400 \;\text{or}\; 350",
            r"[\lambda] \le 200,\; 300,\; 250,\; 300 \,(250)",
            r"\lambda \le [\lambda]",
        ],
    },
    "mechanical/G-2308": {
        "group": "steel-columns",
        "slug": "g-2308-gb-truss-effective-length",
        "featured_case": "G-2308-V1",
        "guidance": (
            "Use this to find the buckling length of a truss chord or web member before the slenderness and stability checks. Joints give web members some end fixity in the plane of the truss, so most of them use 0.8 of their length there. Out of the plane a chord buckles between its lateral supports, which can be several panels apart. Tubular trusses with directly welded joints have their own table."
        ),
        "formulas_latex": [
            r"l_0 = l, \quad l_0 = l_1",
            r"l_0 = 0.8\, l, \quad l_0 = l, \quad l_0 = 0.9\, l",
            r"l_0 = 0.9\, l, \quad l_0 = l_1 \;\text{or}\; 0.9\, l",
            r"l_0 = l; \quad l_0 = 0.8\, l, \quad l_0 = l \;\text{or}\; 0.8\, l",
            r"\lambda = \frac{l_0}{i}",
        ],
    },
    "mechanical/G-2309": {
        "group": "steel-columns",
        "slug": "g-2309-gb-crossed-diagonal-length",
        "featured_case": "G-2309-V3",
        "guidance": (
            "Use this for two special cases of out-of-plane buckling length in a truss. A chord braced at every second joint carries a different force in each of the two panels, and the lighter panel helps the heavier one. A compression diagonal crossed by a tension diagonal is held at the crossing by the tension member, which can cut its buckling length to as little as half."
        ),
        "formulas_latex": [
            r"l_0 = l_1 \left(0.75 + 0.25 \frac{N_2}{N_1}\right) \ge 0.5\, l_1",
            r"l_0 = l \sqrt{\frac{1}{2} \left(1 - \frac{3}{4} \cdot \frac{N_0}{N}\right)} \ge 0.5\, l",
            r"l_0 = l \sqrt{1 - \frac{3}{4} \cdot \frac{N_0}{N}} \ge 0.5\, l",
            r"l_0 = 0.5\, l \quad \text{if } N_0 \ge N \text{ or } E I_y \ge \frac{3 N_0 l^2}{4 \pi^2} \left(\frac{N}{N_0} - 1\right)",
            r"l_{0,in} = \frac{l}{2}",
        ],
    },
    "mechanical/G-2408": {
        "group": "steel-columns",
        "slug": "g-2408-gb-filler-plate-spacing",
        "featured_case": "G-2408-V1",
        "guidance": (
            "Use this when two angles or two channels are joined through small filler plates to act as one member. If the fillers are close enough, each component cannot buckle on its own between them and the pair may be designed as a single solid section. The limit is a multiple of the radius of gyration of one component. A compression member always needs at least two fillers between points of lateral support."
        ),
        "formulas_latex": [
            r"a \le 40\, i",
            r"a \le 80\, i",
            r"n = \left\lceil \frac{l}{a_{max}} \right\rceil - 1, \quad a_n = \frac{l}{n + 1}",
        ],
    },
    "mechanical/G-4205": {
        "group": "steel-combined",
        "slug": "g-4205-gb-biaxial-beam-column",
        "featured_case": "G-4205-V2",
        "guidance": (
            "Use this for an I-section or box column that carries compression together with bending about both axes, such as a corner column. Two checks are made. Each takes the amplified bending about one axis and adds the lateral-torsional effect of the moment about the other. Both must stay at or below 1. The equivalent moment factors come from G-4204 and the stability factors from G-2302 and G-3205."
        ),
        "formulas_latex": [
            r"\frac{N}{\varphi_x A f} + \frac{\beta_{mx} M_x}{\gamma_x W_x \left(1 - 0.8 \frac{N}{N'_{Ex}}\right) f} + \eta \frac{\beta_{ty} M_y}{\varphi_{by} W_y f} \le 1.0",
            r"\frac{N}{\varphi_y A f} + \eta \frac{\beta_{tx} M_x}{\varphi_{bx} W_x f} + \frac{\beta_{my} M_y}{\gamma_y W_y \left(1 - 0.8 \frac{N}{N'_{Ey}}\right) f} \le 1.0",
            r"N'_{Ex} = \frac{\pi^2 E A}{1.1 \lambda_x^2}, \quad N'_{Ey} = \frac{\pi^2 E A}{1.1 \lambda_y^2}",
            r"\eta = 0.7 \;\text{or}\; 1.0",
        ],
    },
    "mechanical/G-4206": {
        "group": "steel-combined",
        "slug": "g-4206-gb-tube-beam-column",
        "featured_case": "G-4206-V1",
        "guidance": (
            "Use this for a round tube column with end moments in two directions. A tube has no strong or weak axis, so the moments at each end are combined into one resultant and the larger end governs. The pattern of moments along the member in each direction sets a reduction factor: reverse curvature is much less severe than uniform moment. For bending in one plane, leave the moments about y at zero."
        ),
        "formulas_latex": [
            r"\frac{N}{\varphi A f} + \frac{\beta M}{\gamma_m W \left(1 - 0.8 \frac{N}{N'_{Ex}}\right) f} \le 1.0",
            r"M = \max\left(\sqrt{M_{xA}^2 + M_{yA}^2},\; \sqrt{M_{xB}^2 + M_{yB}^2}\right)",
            r"\beta = \beta_x \beta_y",
            r"\beta_x = 1 - 0.35 \sqrt{N/N_E} + 0.35 \sqrt{N/N_E}\, \frac{M_{2x}}{M_{1x}}",
            r"N_E = \frac{\pi^2 E A}{\lambda^2}, \quad N'_{Ex} = \frac{N_E}{1.1}",
        ],
    },
    "mechanical/G-2406": {
        "group": "steel-columns",
        "slug": "g-2406-gb-lattice-beam-column",
        "featured_case": "G-2406-V1",
        "guidance": (
            "Use this for a laced or battened column that carries compression together with bending that pushes one limb harder than the other. The whole member is checked in the plane of the lattice on a first-yield basis. Out of that plane, the member is safe if each limb is, so the calculation also gives the axial force in each limb. Check each limb as a column in both directions with those forces."
        ),
        "formulas_latex": [
            r"\frac{N}{\varphi_x A f} + \frac{\beta_{mx} M_x}{W_{1x} \left(1 - \frac{N}{N'_{Ex}}\right) f} \le 1.0",
            r"W_{1x} = \frac{I_x}{y_0}",
            r"N'_{Ex} = \frac{\pi^2 E A}{1.1 \lambda_{0x}^2}",
            r"N_1 = \frac{N y_2 + M_x}{y_1 + y_2}, \quad N_2 = \frac{N y_1 - M_x}{y_1 + y_2}",
        ],
    },
    "mechanical/G-4207": {
        "group": "steel-combined",
        "slug": "g-4207-gb-effective-web-width",
        "featured_case": "G-4207-V1",
        "guidance": (
            "Use this when the web of an I-section or box beam-column is more slender than the grade S4 limit. Such a web buckles before the section yields, but the member still carries load on the parts of the web next to the flanges. The calculation gives the width of web that still works and where it sits. Work out the properties of the reduced section from those widths, enter them, and the strength and stability checks are made on that section."
        ),
        "formulas_latex": [
            r"\alpha_0 = \frac{\sigma_{max} - \sigma_{min}}{\sigma_{max}}, \quad h_c = h_w \;(\alpha_0 \le 1), \quad h_c = \frac{h_w}{\alpha_0} \;(\alpha_0 > 1)",
            r"k_\sigma = \frac{16}{2 - \alpha_0 + \sqrt{(2 - \alpha_0)^2 + 0.112 \alpha_0^2}}",
            r"\lambda_{n,p} = \frac{h_w / t_w}{28.1 \sqrt{k_\sigma}\, \varepsilon_k}",
            r"\rho = 1.0 \;(\lambda_{n,p} \le 0.75), \quad \rho = \frac{1}{\lambda_{n,p}} \left(1 - \frac{0.19}{\lambda_{n,p}}\right) \;(\lambda_{n,p} > 0.75), \quad h_e = \rho h_c",
            r"h_{e1} = \frac{2 h_e}{4 + \alpha_0} \;(\alpha_0 \le 1), \quad h_{e1} = 0.4 h_e \;(\alpha_0 > 1), \quad h_{e2} = h_e - h_{e1}",
            r"\frac{N}{A_{ne}} \pm \frac{M_x + N e}{\gamma_x W_{nex}} \le f",
            r"\frac{N}{\varphi_x A_e f} + \frac{\beta_{mx} M_x + N e}{\gamma_x W_{e1x} \left(1 - 0.8 \frac{N}{N'_{Ex}}\right) f} \le 1.0",
            r"\frac{N}{\varphi_y A_e f} + \eta \frac{\beta_{tx} M_x + N e}{\varphi_b W_{e1x} f} \le 1.0",
        ],
    },
    "mechanical/G-4208": {
        "group": "steel-combined",
        "slug": "g-4208-gb-truss-secondary-moment",
        "featured_case": "G-4208-V1",
        "guidance": (
            "Use this for a truss made of H-sections or box sections with welded, rigid joints. Such joints put bending into the members even when loads act only at the joints. If the bending stress is no more than a fifth of the axial stress, it can be ignored for section strength. If it is larger, the section is checked with part of the moment on its plastic modulus against a raised limit, which allows for stress redistribution."
        ),
        "formulas_latex": [
            r"\varepsilon = \frac{M A}{N W}",
            r"\varepsilon \le 0.2: \quad \frac{N}{A} \le f",
            r"\varepsilon > 0.2: \quad \frac{N}{A} + \alpha \frac{M}{W_p} \le \beta f",
            r"(\alpha, \beta) = (0.85, 1.15),\; (0.60, 1.08),\; (0.80, 1.13)",
        ],
    },
    "mechanical/G-2503": {
        "group": "steel-columns",
        "slug": "g-2503-gb-frame-column-length",
        "featured_case": "G-2503-V1",
        "guidance": (
            "Use this to find the effective length of a column in a rigid-jointed frame when the forces come from first-order analysis. The factor depends on how stiff the beams are compared with the columns at each end of the column, and on whether the frame can sway. A sway column always has a factor of at least 1; a column in a strongly braced frame has a factor between 0.5 and 1. The calculation solves the same equations the tables of the standard were built from, so no interpolation is needed."
        ),
        "formulas_latex": [
            r"x = \frac{\pi}{\mu}, \quad a = K_1 + K_2, \quad b = K_1 K_2",
            r"\text{sway: }\; (36 b - x^2) \sin x + 6 a x \cos x = 0",
            r"\text{braced: }\; (x^2 + 2 a - 4 b)\, x \sin x - 2 (a x^2 + 4 b) \cos x + 8 b = 0",
            r"\text{sway, simplified: }\; \mu = \sqrt{\frac{7.5 K_1 K_2 + 4 (K_1 + K_2) + 1.52}{7.5 K_1 K_2 + K_1 + K_2}}",
            r"\text{braced, simplified: }\; \mu = \sqrt{\frac{(1 + 0.41 K_1)(1 + 0.41 K_2)}{(1 + 0.82 K_1)(1 + 0.82 K_2)}}",
        ],
    },
    "mechanical/G-2508": {
        "group": "steel-columns",
        "slug": "g-2508-gb-leaning-column-amplification",
        "featured_case": "G-2508-V3",
        "guidance": (
            "Use this for an unbraced frame in which some columns are pinned at both ends and lean on the rigid frame for stability. Those leaning columns add to the load the frame columns must stabilise, so the effective length of the frame columns grows. The second part gives the effective length factor of one column from the sway stiffness of the whole storey. Use it when the columns of a storey are loaded unevenly for their size."
        ),
        "formulas_latex": [
            r"\eta = \sqrt{1 + \frac{\sum (N_1/h_1)}{\sum (N_f/h_f)}}",
            r"\mu_i = \sqrt{\frac{N_{Ei}}{N_i} \cdot \frac{1.2}{K} \sum \frac{N_i}{h_i}}",
            r"\mu_i = \sqrt{\frac{N_{Ei}}{N_i} \cdot \frac{1.2 \sum (N_i/h_i) + \sum (N_{1j}/h_j)}{K}}",
            r"N_{Ei} = \frac{\pi^2 E I_i}{h_i^2}, \quad \mu_i \ge 1.0",
        ],
    },
    "mechanical/G-9106": {
        "group": "steel-stability",
        "slug": "g-9106-gb-strong-bracing-criterion",
        "featured_case": "G-9106-V1",
        "guidance": (
            "Use this to decide whether braced bays or shear walls are stiff enough for the frame columns to be designed with the shorter, no-sway effective lengths. Add up the buckling resistances of all frame columns in the storey twice, once with no-sway and once with sway effective lengths. The bracing must be stiffer than the limit computed from those two sums. If it is not, design the columns as in an unbraced frame."
        ),
        "formulas_latex": [
            r"S_b \ge 4.4 \left[\left(1 + \frac{100}{f_y}\right) \sum N_{bi} - \sum N_{0i}\right]",
        ],
    },
    "mechanical/G-2507": {
        "group": "steel-columns",
        "slug": "g-2507-gb-stepped-column-length",
        "featured_case": "G-2507-V1",
        "guidance": (
            "Use this for the crane columns of a single-storey mill building, where the column changes section at the crane girder level. Each segment has its own effective length factor, found from the buckling of the whole column. The standard then reduces the factor of the bottom segment because neighbouring frames and the roof help a loaded frame, more so in multi-span buildings and with stiff roofs. The segments above take the bottom factor divided by a ratio that reflects their height, stiffness and load."
        ),
        "formulas_latex": [
            r"K_1 = \frac{I_u}{I_l} \cdot \frac{H_l}{H_u}, \quad \eta_1 = \frac{H_u}{H_l} \sqrt{\frac{N_u}{N_l} \cdot \frac{I_l}{I_u}}",
            r"\text{free top, } x = \frac{\pi}{\mu_E}: \quad \eta_1 K_1 \tan x \tan(\eta_1 x) - 1 = 0",
            r"\text{top not rotating:} \quad \tan(\eta_1 x) + \eta_1 K_1 \tan x = 0",
            r"K_2 = \frac{I_m}{I_l} \cdot \frac{H_l}{H_m}, \quad \eta_2 = \frac{H_m}{H_l} \sqrt{\frac{N_m}{N_l} \cdot \frac{I_l}{I_m}}, \quad a = \eta_1 x, \quad b = \eta_2 x",
            r"\text{free:}\; \frac{\eta_1 K_1}{\eta_2 K_2} \tan a \tan b + \eta_1 K_1 \tan a \tan x + \eta_2 K_2 \tan b \tan x - 1 = 0",
            r"\text{not rotating:}\; \frac{\eta_1 K_1}{\eta_2 K_2} \cot a \cot b + \frac{\eta_1 K_1}{(\eta_2 K_2)^2} \cot a \cot x + \frac{\cot b \cot x}{\eta_2 K_2} - 1 = 0",
            r"\mu_l = \psi \mu_E, \quad \mu_u = \frac{\mu_l}{\eta_1}, \quad \mu_m = \frac{\mu_l}{\eta_2}",
        ],
    },
    "mechanical/G-3211": {
        "group": "steel-beams",
        "slug": "g-3211-gb-beam-bottom-flange",
        "featured_case": "G-3211-V1",
        "guidance": (
            "Use this for a frame beam with a concrete floor slab, next to the column where the moment is hogging. There the bottom flange is in compression and is not held by the slab, so it can buckle sideways while the web bends. The web gives the flange some support, and the check treats the flange as a strut on that support. Stocky beams need no check. If the check fails, add knee braces or transverse stiffeners near the support."
        ),
        "formulas_latex": [
            r"\frac{M_x}{\varphi_d W_{1x} f} \le 1.0",
            r"\lambda_e = \pi \lambda_{n,b} \sqrt{\frac{E}{f_y}}, \quad \lambda_{n,b} = \sqrt{\frac{f_y}{\sigma_{cr}}}",
            r"\sigma_{cr} = \frac{3.46 b_1 t_1^3 + h_w t_w^3 (7.27 \gamma + 3.3) \varphi_1}{h_w^2 (12 b_1 t_1 + 1.78 h_w t_w)} E",
            r"\gamma = \frac{b_1}{t_w} \sqrt{\frac{b_1 t_1}{h_w t_w}}",
            r"\varphi_1 = \frac{1}{2} \left(\frac{5.436 \gamma h_w^2}{l^2} + \frac{l^2}{5.436 \gamma h_w^2}\right)",
        ],
    },
    "mechanical/G-3212": {
        "group": "steel-beams",
        "slug": "g-3212-gb-beam-lateral-support",
        "featured_case": "G-3212-V1",
        "guidance": (
            "Use this when a beam relies on lateral braces to hold its compression flange. Each brace must be strong enough to keep the flange in line, and the force it needs is a small fraction of the flange compression. The calculation also covers a simply supported beam joined to its neighbours through the web only. Such an end can twist a little, so the standard has the distance between lateral supports taken 20 % longer in the stability check."
        ),
        "formulas_latex": [
            r"l_{1d} = 1.2\, l_1",
            r"N = A_f \sigma_f",
            r"F_b = \frac{N}{240 \alpha (1 - \alpha)}",
            r"F_b = \frac{N}{42 \sqrt{m + 1}}",
        ],
    },
    "mechanical/G-4309": {
        "group": "steel-stability",
        "slug": "g-4309-gb-second-order-coefficient",
        "featured_case": "G-4309-V1",
        "guidance": (
            "Use this first when you analyse a steel frame to the Chinese standard. Vertical loads acting on a frame that has swayed add to the sway and to the moments. The coefficient measures how large that extra effect is for each storey. A small value means an ordinary first-order analysis is enough. A middle value calls for a second-order analysis. A large value means the frame is too flexible and should be stiffened or designed by direct analysis."
        ),
        "formulas_latex": [
            r"\theta = \frac{\sum N_i \cdot \Delta u_i}{\sum H_{ki} \cdot h_i}",
            r"\theta = \frac{1}{\eta_{cr}}",
            r"\theta \le 0.1: \text{first-order analysis}",
            r"0.1 < \theta \le 0.25: \text{second-order } P\text{-}\Delta \text{ or direct analysis}",
            r"\theta > 0.25: \text{stiffen or direct analysis}",
        ],
    },
    "mechanical/G-4310": {
        "group": "steel-stability",
        "slug": "g-4310-gb-notional-force-amplification",
        "featured_case": "G-4310-V1",
        "guidance": (
            "Use this when you run a second-order analysis of a frame. No frame is built perfectly plumb, and the standard covers this with a small sideways force at each floor, a fixed fraction of the gravity load of that storey. Tall frames get a smaller fraction because the errors of many storeys partly cancel. The calculation also gives the simple way to allow for sway: the moments caused by horizontal loads are scaled up, and the moments caused by vertical loads are left as they are."
        ),
        "formulas_latex": [
            r"H_{ni} = \frac{G_i}{250} \sqrt{0.2 + \frac{1}{n_s}}",
            r"\Delta_i = \frac{h_i}{250} \sqrt{0.2 + \frac{1}{n_s}}",
            r"\frac{2}{3} \le \sqrt{0.2 + \frac{1}{n_s}} \le 1.0",
            r"M_{II} = M_q + \alpha M_H, \quad \alpha = \frac{1}{1 - \theta}",
        ],
    },
    "mechanical/G-4311": {
        "group": "steel-stability",
        "slug": "g-4311-gb-member-imperfection",
        "featured_case": "G-4311-V1",
        "guidance": (
            "Use this when you model members for direct analysis. A real member is never perfectly straight and carries locked-in stresses from rolling or welding. The standard stands in for both with a single initial bow, larger for section types that buckle more easily. You can put the bow into the model as a half sine wave. You can also replace it by a small uniform sideways load with balancing reactions at the ends, which is often easier in software."
        ),
        "formulas_latex": [
            r"\frac{e_0}{l} = \frac{1}{400}\,(a), \quad \frac{1}{350}\,(b), \quad \frac{1}{300}\,(c), \quad \frac{1}{250}\,(d)",
            r"\delta_0 = e_0 \sin \frac{\pi x}{l}",
            r"q_0 = \frac{8 N_k e_0}{l^2}",
            r"R_0 = \frac{q_0 l}{2}",
        ],
    },
    "mechanical/G-4408": {
        "group": "steel-stability",
        "slug": "g-4408-gb-plastic-hinge-bracing",
        "featured_case": "G-4408-V1",
        "guidance": (
            "Use this when a beam is designed to form plastic hinges. A hinge can only turn as planned if the beam does not buckle sideways first, so the beam needs a lateral support at the hinge and another one not too far away. How far depends on how the moment changes between the two supports. If the moment stays high along the segment the supports must be close. If it reverses sign they can be further apart."
        ),
        "formulas_latex": [
            r"r = \frac{M_1}{\gamma_x W_x f}, \quad \lambda_y = \frac{l_1}{i_y}",
            r"-1 \le r \le 0.5: \quad \lambda_y \le (60 - 40 r)\, \varepsilon_k",
            r"0.5 < r \le 1: \quad \lambda_y \le (45 - 10 r)\, \varepsilon_k",
            r"\varepsilon_k = \sqrt{\frac{235}{f_y}}",
            r"M_{j,min} = 0.5\, \gamma_x W_x f",
        ],
    },
    "mechanical/G-4504": {
        "group": "steel-beams",
        "slug": "g-4504-gb-moment-redistribution",
        "featured_case": "G-4504-V1",
        "guidance": (
            "Use this for continuous beams and frame beams analysed elastically. Steel can yield at the supports and pass moment on to the span, so the standard lets you lower the support moments by a set percentage and design the span for the moment that moves there. The price is a compact section at the supports and, for the larger percentages, a small increase of the calculated sway or deflection."
        ),
        "formulas_latex": [
            r"M_{Ar} = \left(1 - \frac{\delta}{100}\right) M_A",
            r"M_{Br} = \left(1 - \frac{\delta}{100}\right) M_B",
            r"M_{Cr} = M_C + \frac{\delta}{100} \cdot \frac{M_A + M_B}{2}",
        ],
    },
    "mechanical/G-4505": {
        "group": "steel-combined",
        "slug": "g-4505-gb-plastic-hinge-strength",
        "featured_case": "G-4505-V1",
        "guidance": (
            "Use this to check the section where a plastic hinge forms. The hinge must carry the design moment while it turns. Axial force uses up part of the section, so the moment limit falls as the axial force rises, and above a set axial force no hinge is allowed at all. The web must also carry the shear, and a web that works hard in shear contributes less to bending."
        ),
        "formulas_latex": [
            r"N \le 0.6 A_n f, \quad n = \frac{N}{A_n f}",
            r"n \le 0.15: \quad M_u = 0.9\, W_{npx} f \;\text{(plastic)}, \quad M_u = \gamma_x W_x f \;\text{(redistribution)}",
            r"n > 0.15: \quad M_u = 1.05 (1 - n) W_{npx} f, \quad M_u = 1.15 (1 - n) \gamma_x W_x f",
            r"V \le V_u = h_w t_w f_v",
            r"V > 0.5 V_u: \quad f_w = (1 - \rho) f, \quad \rho = \left(\frac{2V}{V_u} - 1\right)^2",
            r"\lambda \le 130\, \varepsilon_k, \quad \varepsilon_k = \sqrt{\frac{235}{f_y}}",
        ],
    },
    "mechanical/G-2004": {
        "group": "steel-columns",
        "slug": "g-2004-gb-effective-section-factor",
        "featured_case": "G-2004-V1",
        "guidance": (
            "Use this when a member is joined through only part of its section, such as an angle bolted or welded by one leg. The force must spread from the connected part into the rest of the section, and near the joint the unconnected part carries less than its share. The standard allows for this by counting only a fraction of the area at the joint. The fraction depends on the section and on which part is connected."
        ),
        "formulas_latex": [
            r"\eta = 0.85 \;\text{(angle, one leg)}, \quad 0.90 \;\text{(I or H, flanges)}, \quad 0.70 \;\text{(I or H, web)}",
            r"N \le \eta A f",
            r"N \le 0.7 f_u\, \eta A_n",
        ],
    },
    "mechanical/G-5403": {
        "group": "steel-plates",
        "slug": "g-5403-gb-cover-plate-cutoff",
        "featured_case": "G-5403-V3",
        "guidance": (
            "Use this when a welded beam has a second flange plate only where the moment is high. The plate could stop where the beam without it is just strong enough. That is the theoretical cut-off point. The plate must run a little further, so that its welds can bring it fully into action before that point. The calculation gives the point for a simply supported beam under uniform load and the extra length the standard asks for."
        ),
        "formulas_latex": [
            r"h_f \ge 0.75 t: \quad l_1 \ge b",
            r"h_f < 0.75 t: \quad l_1 \ge 1.5 b",
            r"x_t = \frac{L}{2} \left(1 - \sqrt{1 - \frac{M_r}{M_{max}}}\right)",
            r"x_e = x_t - l_1, \quad L_p = L - 2 x_e",
        ],
    },
    "mechanical/G-5407": {
        "group": "steel-plates",
        "slug": "g-5407-gb-web-opening-limits",
        "featured_case": "G-5407-V1",
        "guidance": (
            "Use this when services pass through the web of a steel beam. An opening removes web that carries shear and leaves two small tee sections to bridge across it. The standard keeps openings within sizes and positions that are known to work: not too deep, not too long, not too close to each other or to the beam end, and with enough section left above and below. It also says when a round opening must be reinforced."
        ),
        "formulas_latex": [
            r"\text{circular:} \quad d_0 \le 0.7 h, \quad h_t \ge 0.15 h, \quad s \ge 0.25 h",
            r"\text{rectangular:} \quad d_0 \le 0.5 h, \quad a_0 \le h, \quad a_0 \le 3 d_0",
            r"\text{rectangular:} \quad h_t \ge 0.25 h, \quad s \ge h, \quad s \ge a_0",
            r"\frac{a_0}{h_t} \le 12, \quad c \ge h",
            r"\text{circular, } d_0 \le \frac{h}{3}: \quad \text{no reinforcement}",
        ],
    },
    "mechanical/G-6004": {
        "group": "steel-joints",
        "slug": "g-6004-gb-panel-zone-shear",
        "featured_case": "G-6004-V1",
        "guidance": (
            "Use this for a rigid beam-to-column joint. The beam moments enter the column as a pair of flange forces, and the piece of column web between them, the panel zone, carries those forces in shear. A stocky panel can take more than the ordinary shear strength because the column flanges help. A slender panel can take less because it may buckle. A column that is heavily loaded in compression has less to spare for shear."
        ),
        "formulas_latex": [
            r"\frac{M_{b1} + M_{b2}}{V_p} \le f_{ps}",
            r"V_p = h_{b1} h_{c1} t_w \;\text{(H)}, \quad 1.8\, h_{b1} h_{c1} t_w \;\text{(box)}, \quad \frac{\pi}{2} h_{b1} d_c t_c \;\text{(tube)}",
            r"\lambda_{n,s} \le 0.6: \quad f_{ps} = \frac{4}{3} f_v",
            r"0.6 < \lambda_{n,s} \le 0.8: \quad f_{ps} = \frac{1}{3} (7 - 5 \lambda_{n,s}) f_v",
            r"0.8 < \lambda_{n,s} \le 1.2: \quad f_{ps} = [1 - 0.75 (\lambda_{n,s} - 0.8)] f_v",
            r"n > 0.4,\; \lambda_{n,s} \le 0.8: \quad f_{ps} \sqrt{1 - n^2}",
        ],
    },
    "mechanical/G-6005": {
        "group": "steel-joints",
        "slug": "g-6005-gb-unstiffened-column-check",
        "featured_case": "G-6005-V1",
        "guidance": (
            "Use this to decide whether a column needs stiffeners where a beam is welded to its flange. The beam compression flange pushes on the column web, which can yield or buckle. The beam tension flange pulls on the column flange, which can bend away from the web. If the web and the flange are thick enough, the stiffeners can be left out. If not, fit stiffeners in line with the beam flanges."
        ),
        "formulas_latex": [
            r"t_w \ge \frac{A_{fb} f_b}{b_e f_c}, \quad b_e = t_f + 5 h_y",
            r"t_w \ge \frac{h_c}{30\, \varepsilon_{k,c}}, \quad \varepsilon_{k,c} = \sqrt{\frac{235}{f_{yc}}}",
            r"t_c \ge 0.4 \sqrt{\frac{A_{ft} f_b}{f_c}}",
        ],
    },
    "mechanical/G-6205": {
        "group": "steel-joints",
        "slug": "g-6205-gb-gusset-plate-strength",
        "featured_case": "G-6205-V1",
        "guidance": (
            "Use this for the plate that joins a member to the rest of a truss or frame. The member can tear a piece out of the plate along a line that follows the end and the sides of the connection. Parts of the line that lie across the force are pulled apart and count in full. Parts that lie along the force are sheared and count for less. For truss gussets you can also use the simpler effective width check."
        ),
        "formulas_latex": [
            r"N \le \sum (\eta_i A_i)\, f, \quad A_i = t\, l_i",
            r"\eta_i = \frac{1}{\sqrt{1 + 2 \cos^2 \alpha_i}}",
            r"\sigma = \frac{N}{b_e t} \le f",
        ],
    },
    "mechanical/G-6309": {
        "group": "steel-joints",
        "slug": "g-6309-gb-embedded-column-base",
        "featured_case": "G-6309-V1",
        "guidance": (
            "Use this for a steel column whose foot is cast into a concrete foundation. The moment and shear at the foot make the column lean on the concrete, pressing one way near the top of the embedment and the other way near the bottom. The deeper the column goes in, the lower this pressure. The calculation gives the pressure for a chosen depth and the least depth at which the concrete can take it."
        ),
        "formulas_latex": [
            r"a = \frac{V}{b_f d}, \quad b = \frac{2M}{b_f d^2}",
            r"\sigma_c = a + b + \frac{1}{2} \sqrt{(2a + 2b)^2 + 4a^2}",
            r"\sigma_c \le f_c \;\text{(H, box)}, \quad \sigma_c \le 0.8 f_c \;\text{(tube, } b_f = D\text{)}",
            r"d \ge 1.5\, h_c \;\text{or}\; 1.5\, D",
        ],
    },
    "mechanical/G-6310": {
        "group": "steel-joints",
        "slug": "g-6310-gb-socket-base-depth",
        "featured_case": "G-6310-V3",
        "guidance": (
            "Use this for a steel column that is lowered into a socket left in the foundation and then grouted in. The column must go in deep enough to act as fixed. Solid columns and two-limb lattice columns have different least depths. A lattice column also needs enough depth to stay upright while it is erected, and a limb in tension must not pull out of the grout."
        ),
        "formulas_latex": [
            r"d \ge 1.5\, h_c \;\text{or}\; 1.5\, D \quad \text{(solid)}",
            r"d \ge \max(0.5\, h_c,\; 1.5\, b_c), \quad d \ge 500\ \text{mm}, \quad d \ge \frac{L}{20} \quad \text{(lattice)}",
            r"d \ge \frac{N}{f_t S}, \quad S = \pi (D + 100)",
        ],
    },
    "mechanical/G-6311": {
        "group": "steel-joints",
        "slug": "g-6311-gb-bearing-contact",
        "featured_case": "G-6311-V1",
        "guidance": (
            "Use this for the steel bearing under the end of a beam or truss. A curved bearing or a roller touches the plate below along a line, so the steel there is squeezed very hard. A larger radius, a longer contact line or stronger steel lets it carry more. A pin bearing sits in a matching seat and is checked for the pressure on that seat."
        ),
        "formulas_latex": [
            r"R \le \frac{40\, n\, d\, l\, f^2}{E}",
            r"\sigma = \frac{2R}{d\, l} \le f",
        ],
    },
    "mechanical/G-6204": {
        "group": "steel-joints",
        "slug": "g-6204-gb-gusset-slenderness-limits",
        "featured_case": "G-6204-V1",
        "guidance": (
            "Use this when you size a truss gusset plate that a compression diagonal pushes on. A thin plate with a long unsupported stretch between the end of the diagonal and the chord can buckle, and so can a long free edge. The calculation compares both with their limits, tells you whether a full stability check is needed, and gives the least thickness."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{\frac{235}{f_y}}",
            r"\text{with a vertical:} \quad \frac{c}{t} \le 15\, \varepsilon_k \;\text{(no check)}, \quad \frac{c}{t} \le 22\, \varepsilon_k",
            r"\text{without a vertical:} \quad \frac{c}{t} \le 10\, \varepsilon_k \;\text{(simple)}, \quad \frac{c}{t} \le 17.5\, \varepsilon_k",
            r"\frac{l_f}{t} \le 60\, \varepsilon_k",
        ],
    },
    "mechanical/G-6206": {
        "group": "steel-joints",
        "slug": "g-6206-gb-gusset-plate-stability",
        "featured_case": "G-6206-V1",
        "guidance": (
            "Use this to check that a truss gusset plate does not buckle under a compression diagonal. The plate is taken to fold along a line that runs around the end of the diagonal. That line splits the plate into three strips, and each strip is checked as a short column carrying its share of the force. The strip lengths come from the joint drawing."
        ),
        "formulas_latex": [
            r"\frac{b_1}{b_1 + b_2 + b_3} N \sin\theta_1 \le l_1 t \varphi_1 f",
            r"\frac{b_2}{b_1 + b_2 + b_3} N \le l_2 t \varphi_2 f",
            r"\frac{b_3}{b_1 + b_2 + b_3} N \cos\theta_1 \le l_3 t \varphi_3 f",
            r"\lambda_1 = 2.77 \frac{m_1}{t}, \quad \lambda_2 = 2.77 \frac{c}{t}, \quad \lambda_3 = 2.77 \frac{m_3}{t}",
            r"\frac{c}{t} \le 10\, \varepsilon_k \;\text{(no vertical)}: \quad N \le 0.8\, b_e t f",
        ],
    },
    "mechanical/G-6407": {
        "group": "steel-joints",
        "slug": "g-6407-gb-tube-joint-stiffness",
        "featured_case": "G-6407-V1",
        "guidance": (
            "Use this for a joint where one round tube is welded straight onto another with no stiffeners. The wall of the main tube flexes under the branch, so the joint is neither a pin nor fully rigid. The calculation gives how stiff the joint is when the branch pushes or bends. For a Vierendeel truss it also tells you whether the joint is stiff enough to be modelled as rigid."
        ),
        "formulas_latex": [
            r"\beta = \frac{d}{D}, \quad \gamma = \frac{D}{2T}, \quad \tau = \frac{t}{T}",
            r"K_n = 0.105\, E D (\sin\theta)^{-2.36} \gamma^{-1.90} \tau^{-0.12} e^{2.44 \beta} \quad \text{(T, Y)}",
            r"K_m = 0.362\, E D^3 (\sin\theta)^{-1.47} \gamma^{-1.79} \tau^{-0.08} \beta^{2.29} \quad \text{(T, Y)}",
            r"K_n = 0.952\, E D (\sin\theta)^{-1.74} \gamma^{0.97 \beta^{2.58} - 2.65} e^{1.16 \beta} \quad \text{(X)}",
            r"K_m = 0.303\, E D^3 \beta^{2.35} \gamma^{0.3 \beta^{13.62} - 1.75} (\sin\theta)^{2.89 \beta - 2.52} \quad \text{(X)}",
            r"K_{mo} = 2.083\, E D^3 (\sin\theta)^{-1.23} (\cos\varphi')^{6.85} \gamma^{-2.44} \beta^{2.27} \quad \text{(X)}",
            r"\frac{K_m}{i_b} \ge \frac{60}{1 + G}, \quad G = \frac{i_b}{i_c}",
        ],
    },
    "mechanical/G-7501": {
        "group": "steel-composite",
        "slug": "g-7501-gb-composite-effective-width",
        "featured_case": "G-7501-V1",
        "guidance": (
            "Use this first when you design a steel beam that works together with the concrete slab on top of it. Only a strip of the slab near the beam really helps, because the slab further away lags behind. The calculation gives the width of that strip. It depends on the span, on how far away the next beam is, and on whether the beam is at the edge of the floor."
        ),
        "formulas_latex": [
            r"b_e = b_0 + b_1 + b_2",
            r"b_1 = \min\left(\frac{l_e}{6},\; S_1\right), \quad b_2 = \min\left(\frac{l_e}{6},\; \frac{S_0}{2}\right)",
            r"l_e = l,\quad 0.6\, l,\quad 0.8\, l,\quad 0.2\, (l + l_2)",
        ],
    },
    "mechanical/G-7506": {
        "group": "steel-composite",
        "slug": "g-7506-gb-shear-connector-number",
        "featured_case": "G-7506-V1",
        "guidance": (
            "Use this to find how many studs or other connectors a composite beam needs. Between the point of largest moment and a support, the connectors must pass the whole force of the slab into the steel beam. That force is the smaller of what the steel beam and the concrete slab can each carry. Dividing it by the strength of one connector gives the number, and at least half of that number is always needed."
        ),
        "formulas_latex": [
            r"V_s = \min(A f,\; b_e h_{c1} f_c) \quad \text{(to an end support)}",
            r"V_s = \min(A f,\; b_e h_{c1} f_c) + A_{st} f_{st} \quad \text{(to an interior support)}",
            r"n_f = \frac{V_s}{N_v}, \quad n_r \ge 0.5\, n_f",
        ],
    },
    "mechanical/G-7507": {
        "group": "steel-composite",
        "slug": "g-7507-gb-shear-connector-strength",
        "featured_case": "G-7507-V1",
        "guidance": (
            "Use this for the strength of one shear connector, the part welded on top of the steel beam that stops the concrete slab from sliding along it. A headed stud can fail by crushing the concrete around it or by shearing off, and the lower of the two governs. When the slab is cast on profiled steel sheeting the studs sit in narrow ribs of concrete and carry less."
        ),
        "formulas_latex": [
            r"N_{v0} = 0.43\, A_s \sqrt{E_c f_c} \le 0.7\, A_s f_u \quad \text{(stud)}",
            r"N_{v0} = 0.26\, (t + 0.5\, t_w)\, l_c \sqrt{E_c f_c} \quad \text{(channel)}",
            r"\beta_v = 0.6\, \frac{b_w}{h_e} \cdot \frac{h_d - h_e}{h_e} \le 1 \quad \text{(ribs parallel, } b_w/h_e < 1.5\text{)}",
            r"\beta_v = \frac{0.85}{\sqrt{n_0}} \cdot \frac{b_w}{h_e} \cdot \frac{h_d - h_e}{h_e} \le 1 \quad \text{(ribs across)}",
            r"N_v = \beta_v\, k_r\, N_{v0}, \quad k_r = 0.9 \;\text{(hogging)}",
        ],
    },
    "mechanical/G-7502": {
        "group": "steel-composite",
        "slug": "g-7502-gb-composite-sagging-moment",
        "featured_case": "G-7502-V1",
        "guidance": (
            "Use this for the bending strength at midspan of a steel beam that is fully tied to the concrete slab above it. At failure the slab is crushed in compression and the steel beam yields in tension. If the slab is strong enough, the whole steel beam is in tension. If not, the top part of the steel beam goes into compression too. The calculation finds which case applies and gives the moment the section can carry."
        ),
        "formulas_latex": [
            r"A f \le b_e h_{c1} f_c: \quad x = \frac{A f}{b_e f_c}, \quad M \le b_e x f_c\, y",
            r"A f > b_e h_{c1} f_c: \quad A_c = 0.5 \left(A - \frac{b_e h_{c1} f_c}{f}\right)",
            r"M \le b_e h_{c1} f_c\, y_1 + A_c f\, y_2",
        ],
    },
    "mechanical/G-7503": {
        "group": "steel-composite",
        "slug": "g-7503-gb-composite-partial-connection",
        "featured_case": "G-7503-V1",
        "guidance": (
            "Use this when a composite beam has fewer connectors than full connection needs. The slab can then take only as much force as the connectors can pass to it, so the beam is weaker than with full connection but still stronger than the steel beam alone. The calculation gives the reduced moment capacity and how complete the connection is."
        ),
        "formulas_latex": [
            r"x = \frac{n_r N_v}{b_e f_c}",
            r"A_c = \frac{A f - n_r N_v}{2 f}",
            r"M_{u,r} = n_r N_v\, y_1 + 0.5\, (A f - n_r N_v)\, y_2",
        ],
    },
    "mechanical/G-7504": {
        "group": "steel-composite",
        "slug": "g-7504-gb-composite-hogging-moment",
        "featured_case": "G-7504-V1",
        "guidance": (
            "Use this over the supports of a continuous composite beam, where the slab is in tension. Cracked concrete carries nothing, so only the reinforcing bars in the slab help the steel beam. The bars pull the neutral axis up from the middle of the steel beam and add to its plastic moment."
        ),
        "formulas_latex": [
            r"M' \le M_s + A_{st} f_{st} \left(y_3 + \frac{y_4}{2}\right)",
            r"M_s = (S_1 + S_2)\, f",
            r"f_{st} A_{st} + f (A - A_c) = f A_c",
            r"y_4 = \frac{A_{st} f_{st}}{2\, t_w f}",
            r"\text{partial connection:} \quad A_{st} f_{st} \rightarrow \min(n_r N_v,\; A_{st} f_{st})",
        ],
    },
    "mechanical/G-7511": {
        "group": "steel-composite",
        "slug": "g-7511-gb-slab-longitudinal-shear",
        "featured_case": "G-7511-V1",
        "guidance": (
            "Use this to check that the concrete slab of a composite beam does not split along the beam. The connectors push the slab lengthwise, and that force has to spread sideways into the slab through the concrete and the bars that run across the beam. The calculation compares the force on one possible splitting surface with what the concrete and the transverse bars can carry, and checks the minimum amount of transverse bars."
        ),
        "formulas_latex": [
            r"v_{l,1} = \frac{V_s}{m_i} \quad \text{(b-b, c-c, d-d)}",
            r"v_{l,1} = \max\left(\frac{V_s}{m_i} \frac{b_1}{b_e},\; \frac{V_s}{m_i} \frac{b_2}{b_e}\right) \quad \text{(a-a)}",
            r"v_{lu,1} = \min\left(0.7 f_t b_f + 0.8 A_e f_r,\; 0.25\, b_f f_c\right)",
            r"A_e = A_b + A_t,\; 2 A_b,\; 2 (A_b + A_{bh}),\; 2 A_{bh}",
            r"\frac{A_e f_r}{b_f} > 0.75\ \text{N/mm}^2",
        ],
    },
    "mechanical/G-7512": {
        "group": "steel-composite",
        "slug": "g-7512-gb-composite-rebar-stress",
        "featured_case": "G-7512-V1",
        "guidance": (
            "Use this over the supports of a continuous composite beam, where the slab is in tension and cracks. Once the concrete has cracked, only the bars in the slab and the steel beam carry the moment. The calculation gives the stress in those bars under everyday loads, which is the number the crack width check of the concrete code starts from."
        ),
        "formulas_latex": [
            r"M_k = M_e (1 - \alpha_r)",
            r"\sigma_{sk} = \frac{M_k\, y_s}{I_{cr}}",
            r"I_{cr},\ y_s: \ \text{steel beam plus } A_{st} \text{ at } h_{st} \text{ above its top}",
        ],
    },
    "mechanical/G-8203": {
        "group": "steel-beams",
        "slug": "g-8203-gb-crane-sway-force",
        "featured_case": "G-8203-V1",
        "guidance": (
            "Use this for the sideways push of a heavy-duty overhead crane on its runway girder. As the crane travels it sways and its wheels press against the rail. The force at each wheel is a set share of the largest wheel load, and the share depends on the kind of crane. It is used instead of the sideways braking force, not on top of it."
        ),
        "formulas_latex": [
            r"H_k = \alpha\, P_{k,max}",
            r"\alpha = 0.1,\ 0.15,\ 0.2",
        ],
    },
    "mechanical/G-7513": {
        "group": "steel-composite",
        "slug": "g-7513-gb-composite-connector-spacing",
        "featured_case": "G-7513-V1",
        "guidance": (
            "Use this when the top flange of the steel beam in a composite beam is too thin to count as compact on its own. The shear connectors pin the flange to the slab, and if they are close enough together and close enough to the flange edges the flange cannot buckle, so the beam may still be designed plastically. The calculation gives the largest spacing and edge distance that achieve this."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{235/f_y}",
            r"s \le 22\, t_f\, \varepsilon_k \ \text{(whole-length contact)}, \quad s \le 15\, t_f\, \varepsilon_k \ \text{(partial contact)}",
            r"e \le 9\, t_f\, \varepsilon_k",
        ],
    },
    "mechanical/G-8002": {
        "group": "steel-systems",
        "slug": "g-8002-gb-drift-limits",
        "featured_case": "G-8002-V1",
        "guidance": (
            "Use this to find how far a steel building may move sideways. Pick the kind of structure and load: a single-storey building in wind, a crane column under the sideways crane load, or a storey of a multi-storey frame. The calculation gives the allowed movement for the height you enter and, if you give the calculated movement, tells you whether it is within the limit."
        ),
        "formulas_latex": [
            r"[u] = \frac{H}{k}",
            r"[u] = 0.9\, \frac{H_c}{k} \quad \text{(workshop columns, A8 cranes)}",
        ],
    },
    "mechanical/G-8211": {
        "group": "steel-beams",
        "slug": "g-8211-gb-crane-girder-fatigue",
        "featured_case": "G-8211-V1",
        "guidance": (
            "Use this for the fatigue check of a crane runway girder. A crane rarely lifts its full load, so the largest stress swing is scaled down by a factor that depends on how hard the crane works. The scaled swing is compared with what the welded or bolted detail can take for two million cycles."
        ),
        "formulas_latex": [
            r"\alpha_f\, \Delta\sigma \le \gamma_t\, [\Delta\sigma]_{2 \times 10^6}",
            r"\alpha_f\, \Delta\tau \le [\Delta\tau]_{2 \times 10^6}",
            r"\alpha_f = 1.0,\ 0.8,\ 0.5",
            r"\gamma_t = \left(\frac{25}{t}\right)^{0.25} \ (t > 25), \quad \left(\frac{30}{d}\right)^{0.25} \ (d > 30), \quad \text{otherwise } 1.0",
        ],
    },
    "mechanical/G-6406": {
        "group": "steel-joints",
        "slug": "g-6406-gb-tube-joint-geometry",
        "featured_case": "G-6406-V1",
        "guidance": (
            "Use this before designing a welded joint between steel tubes in a truss. The strength formulas for such joints only hold when the tubes and their layout stay inside certain proportions. The calculation checks the wall slenderness, that the branch is not bigger or thicker than the chord, the angle, how far the centre lines miss each other, and the gap or overlap between branches, and lists every rule that is not met."
        ),
        "formulas_latex": [
            r"\frac{D}{t} \le 100\, \varepsilon_k^2 \ \text{(circular)}, \quad \frac{b}{t} \le 40\, \varepsilon_k \ \text{(rectangular)}",
            r"D_1 \le D, \quad t_1 \le t, \quad \theta \ge 30^\circ",
            r"-0.55 \le \frac{e}{D} \ \left(\text{or } \frac{e}{h}\right) \le 0.25, \quad M = \Delta N\, e",
            r"a \ge t_1 + t_2",
            r"25\% \le \eta_{ov} = \frac{q}{p} \le 100\%",
        ],
    },
    "mechanical/G-8210": {
        "group": "steel-beams",
        "slug": "g-8210-gb-crane-girder-deflection",
        "featured_case": "G-8210-V1",
        "guidance": (
            "Use this to find how much a crane runway girder may sag. The harder the crane works, the stiffer the girder has to be, so the limit is a smaller share of the span for heavy-duty cranes. The calculation also covers hoist rail beams, platform beams that carry rails, and the sideways limit for the braking structure beside the girder."
        ),
        "formulas_latex": [
            r"[v] = \frac{l}{k}",
            r"[v] = 0.9\, \frac{l}{k} \quad (l > 12\ \text{m, crane girders})",
            r"l \rightarrow 2\, l \quad \text{(cantilever)}",
        ],
    },
    "mechanical/G-1109": {
        "group": "steel-sections",
        "slug": "g-1109-gb-steel-quality-grade",
        "featured_case": "G-1109-V1",
        "guidance": (
            "Use this to choose the quality grade letter of Chinese structural steel, such as the C in Q345C. Steel turns brittle in the cold, and welded parts that see repeated loading are the most at risk, so they need a tougher grade. Give the steel, how the structure is built and loaded, and its lowest working temperature. The result is the lowest grade allowed, as a number from 0 for A to 4 for E."
        ),
        "formulas_latex": [
            r"\text{welded, fatigue,} \ T > 0\,^\circ\text{C}: \ \text{B}",
            r"\text{welded, fatigue,} \ -20 < T \le 0\,^\circ\text{C}: \ \text{C or D}",
            r"\text{welded, fatigue,} \ T \le -20\,^\circ\text{C}: \ \text{D or E}",
            r"\text{non-welded, fatigue: one grade lower, not below B}",
            r"\text{no fatigue: A above } 0\,^\circ\text{C}",
            r"\text{tension parts, } T \le -20: \ \text{C}, \ \text{or D for } t \ge 40\ \text{mm}",
        ],
    },
    "mechanical/G-3612": {
        "group": "steel-beams",
        "slug": "g-3612-gb-beam-camber",
        "featured_case": "G-3612-V1",
        "guidance": (
            "Use this to decide how much upward curve to build into a beam so that it ends up roughly level in service. A common choice is the sag from the permanent load plus half the sag from the live load. The calculation gives that camber and the sag that is left once the full load is on, and can compare it with the allowed deflection."
        ),
        "formulas_latex": [
            r"c_0 = v_G + 0.5\, v_Q",
            r"v_T = v_G + v_Q - c",
            r"v_T \le \frac{l}{k_T}, \quad v_Q \le \frac{l}{k_Q}",
        ],
    },
    "mechanical/G-5014": {
        "group": "steel-plates",
        "slug": "g-5014-gb-web-stiffener-arrangement",
        "featured_case": "G-5014-V1",
        "guidance": (
            "Use this early in the design of a welded plate girder to see what stiffening its web needs. A thin, deep web buckles unless it is divided into panels. Up to a certain depth-to-thickness ratio no stiffeners are needed for stability, above it vertical stiffeners are needed, and for very slender webs a horizontal stiffener in the compressed part as well."
        ),
        "formulas_latex": [
            r"\frac{h_0}{t_w} > 80\, \varepsilon_k: \ \text{transverse stiffeners}",
            r"\frac{h_0}{t_w} > 170\, \varepsilon_k \ \text{(restrained)}, \ 150\, \varepsilon_k \ \text{(not restrained)}: \ \text{longitudinal stiffeners}",
            r"\text{monosymmetric:} \ \frac{2 h_c}{t_w} \ \text{in place of} \ \frac{h_0}{t_w}",
            r"\frac{h_0}{t_w} \le 250",
        ],
    },
    "mechanical/G-5201": {
        "group": "steel-plates",
        "slug": "g-5201-aisc-flange-local-bending",
        "featured_case": "G-5201-V1",
        "guidance": (
            "Use this where something pulls on the face of a flange, such as the tension flange of a beam welded to a column flange. The pull tries to bend the column flange outward. The calculation gives the force the bare flange can take; if the pull is larger, stiffeners behind the flange are needed."
        ),
        "formulas_latex": [
            r"R_n = 6.25\, F_{yf}\, t_f^2",
            r"x < 10\, t_f: \ R_n \to 0.5\, R_n",
            r"R_c = 0.90\, R_n \ \text{(LRFD)}, \quad R_c = \frac{R_n}{1.67} \ \text{(ASD)}",
            r"b_l < 0.15\, b_f: \ \text{no check needed}",
        ],
    },
    "mechanical/G-5202": {
        "group": "steel-plates",
        "slug": "g-5202-aisc-web-local-yielding",
        "featured_case": "G-5202-V1",
        "guidance": (
            "Use this where a concentrated force enters a beam or column through its flange, such as a beam resting on a support or a column sitting on a beam. The force spreads into the web over a short length, and the web must not yield there. Give the bearing length and where the force sits along the member; near the member end the force spreads to one side only and the strength is lower."
        ),
        "formulas_latex": [
            r"R_n = F_{yw}\, t_w\, (5k + l_b), \quad x > d",
            r"R_n = F_{yw}\, t_w\, (2.5k + l_b), \quad x \le d",
            r"R_c = 1.00\, R_n \ \text{(LRFD)}, \quad R_c = \frac{R_n}{1.50} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-5203": {
        "group": "steel-plates",
        "slug": "g-5203-aisc-web-local-crippling",
        "featured_case": "G-5203-V1",
        "guidance": (
            "Use this together with the web yielding check where a compressive concentrated force bears on a flange. A thin web can crumple locally under the load before it yields. The strength depends on the web and flange thicknesses and on the bearing length compared with the member depth, and it is roughly halved close to the member end."
        ),
        "formulas_latex": [
            r"R_n = C\, t_w^2\, B \sqrt{\frac{E\, F_{yw}\, t_f}{t_w}}\, Q_f",
            r"x \ge \frac{d}{2}: \ C = 0.80, \ B = 1 + 3 \left(\frac{l_b}{d}\right) \left(\frac{t_w}{t_f}\right)^{1.5}",
            r"x < \frac{d}{2}, \ \frac{l_b}{d} \le 0.2: \ C = 0.40, \ B = 1 + 3 \left(\frac{l_b}{d}\right) \left(\frac{t_w}{t_f}\right)^{1.5}",
            r"x < \frac{d}{2}, \ \frac{l_b}{d} > 0.2: \ C = 0.40, \ B = 1 + \left(\frac{4 l_b}{d} - 0.2\right) \left(\frac{t_w}{t_f}\right)^{1.5}",
            r"R_c = 0.75\, R_n \ \text{(LRFD)}, \quad R_c = \frac{R_n}{2.00} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-5204": {
        "group": "steel-plates",
        "slug": "g-5204-aisc-web-sidesway-buckling",
        "featured_case": "G-5204-V1",
        "guidance": (
            "Use this for a beam that carries a concentrated load on its compression flange while its tension flange is not braced sideways at the load. The web can then buckle by letting the tension flange kick out sideways. Give the web and flange sizes, the unbraced length and whether the loaded flange is held against rotation. For stocky webs or long unbraced lengths the calculation gives a strength; otherwise it reports that this failure mode does not apply."
        ),
        "formulas_latex": [
            r"\rho = \frac{h/t_w}{L_b/b_f}",
            r"\text{restrained}, \ \rho \le 2.3: \ R_n = \frac{C_r\, t_w^3\, t_f}{h^2} \left(1 + 0.4 \rho^3\right)",
            r"\text{unrestrained}, \ \rho \le 1.7: \ R_n = \frac{C_r\, t_w^3\, t_f}{h^2} \left(0.4 \rho^3\right)",
            r"C_r = 6.6 \times 10^6\ \text{MPa} \ (M < M_y), \quad 3.3 \times 10^6\ \text{MPa} \ \text{otherwise}",
            r"R_c = 0.85\, R_n \ \text{(LRFD)}, \quad R_c = \frac{R_n}{1.76} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-5205": {
        "group": "steel-plates",
        "slug": "g-5205-aisc-web-compression-buckling",
        "featured_case": "G-5205-V1",
        "guidance": (
            "Use this where a web is squeezed from both sides at the same place, such as a column web between the compression flanges of two beams framing in from opposite sides. The web acts like a short strut across its depth and can buckle. The strength rises steeply with web thickness and is halved near the member end."
        ),
        "formulas_latex": [
            r"R_n = \frac{24\, t_w^3 \sqrt{E\, F_{yw}}}{h}\, Q_f",
            r"x < \frac{d}{2}: \ R_n \to 0.5\, R_n",
            r"R_c = 0.90\, R_n \ \text{(LRFD)}, \quad R_c = \frac{R_n}{1.67} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-5301": {
        "group": "steel-plates",
        "slug": "g-5301-aisc-bearing-stiffener",
        "featured_case": "G-5301-V1",
        "guidance": (
            "Use this to size the pair of plates welded to a girder web over a support or under a heavy point load. The plates and a strip of web act together as a short column carrying the load into the web, and their ends bear on the flange. The calculation gives the smaller of the column strength and the bearing strength of the fitted ends."
        ),
        "formulas_latex": [
            r"A = 2 b_s t_s + L_w t_w, \quad L_w = 25 t_w \ \text{(interior)}, \ 12 t_w \ \text{(end)}",
            r"I = \frac{t_s (2 b_s + t_w)^3}{12} + \frac{(L_w - t_s)\, t_w^3}{12}, \quad r = \sqrt{I/A}",
            r"\frac{0.75 h}{r} \le 25: \ P_n = F_y A; \ \text{otherwise chapter E}",
            r"P_c = 0.90\, P_n \ \text{(LRFD)}, \quad \frac{P_n}{1.67} \ \text{(ASD)}",
            r"R_n = 1.8\, F_y A_{pb}, \quad A_{pb} = 2 (b_s - c)\, t_s",
            r"R_b = 0.75\, R_n \ \text{(LRFD)}, \quad \frac{R_n}{2.00} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-5304": {
        "group": "steel-plates",
        "slug": "g-5304-aisc-transverse-stiffener",
        "featured_case": "G-5304-V1",
        "guidance": (
            "Use this when designing the vertical stiffeners that divide the web of a plate girder into panels. Stocky webs need none. Otherwise each stiffener must be stiff enough to keep the panel edges straight while the web buckles in shear; it needs more stiffness when the panel relies on its post-buckling strength. Enter the shears in the panel to interpolate, or leave them out for the conservative upper value."
        ),
        "formulas_latex": [
            r"\frac{h}{t_w} \le 2.54 \sqrt{\frac{E}{F_y}}: \ \text{no stiffeners needed}",
            r"\left(\frac{b}{t}\right)_{st} \le 0.56 \sqrt{\frac{E}{F_{yst}}}",
            r"I_{st} \ge I_{st2} + (I_{st1} - I_{st2})\, \rho_w",
            r"I_{st1} = \frac{h^4 \rho_{st}^{1.3}}{40} \left(\frac{F_{yw}}{E}\right)^{1.5}",
            r"I_{st2} = \left[\frac{2.5}{(a/h)^2} - 2\right] b_p t_w^3 \ge 0.5\, b_p t_w^3",
            r"\rho_{st} = \max\left(\frac{F_{yw}}{F_{yst}}, 1\right)",
            r"\rho_w = \max\left(\frac{V_r - V_{c2}}{V_{c1} - V_{c2}}, 0\right)",
        ],
    },
    "mechanical/G-6001": {
        "group": "steel-joints",
        "slug": "g-6001-aisc-panel-zone-shear",
        "featured_case": "G-6001-V1",
        "guidance": (
            "Use this at a beam-to-column moment connection to check the part of the column web between the beam flanges, which the beam moment loads in shear. A heavy axial load in the column lowers that strength. If the analysis of the frame allows for the panel zone deforming, the column flanges add some strength. If the shear is too high, a doubler plate or diagonal stiffeners are needed."
        ),
        "formulas_latex": [
            r"\alpha P_r \le 0.4 P_y: \ R_n = 0.60\, F_y d_c t_w",
            r"\alpha P_r > 0.4 P_y: \ R_n = 0.60\, F_y d_c t_w\, (1.4 - \alpha P_r/P_y)",
            r"\text{deformation considered: } R_n = 0.60\, F_y d_c t_w \left(1 + \frac{3 b_{cf} t_{cf}^2}{d_b d_c t_w}\right)",
            r"\alpha P_r > 0.75 P_y: \ \times (1.9 - 1.2\, \alpha P_r/P_y)",
            r"\alpha = 1.0 \ \text{(LRFD)}, \ 1.6 \ \text{(ASD)}; \quad P_y = F_y A_g",
            r"R_c = 0.90\, R_n \ \text{(LRFD)}, \quad \frac{R_n}{1.67} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-6314": {
        "group": "steel-joints",
        "slug": "g-6314-aisc-bearing-strength",
        "featured_case": "G-6314-V1",
        "guidance": (
            "Use this for steel parts that press directly on each other: milled column ends or bearing stiffeners on a flange, a pin bearing on the side of its hole, or a girder resting on an expansion roller or rocker. The result is the force the contact can carry before the steel yields locally."
        ),
        "formulas_latex": [
            r"R_n = 1.8\, F_y A_{pb}",
            r"d \le 630\ \text{mm}: \ R_n = \frac{1.2 (F_y - 90)\, l_b\, d}{20}",
            r"d > 630\ \text{mm}: \ R_n = \frac{30.2 (F_y - 90)\, l_b \sqrt{d}}{20}",
            r"R_c = 0.75\, R_n \ \text{(LRFD)}, \quad \frac{R_n}{2.00} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-3003": {
        "group": "steel-beams",
        "slug": "g-3003-aisc-noncompact-web-flexure",
        "featured_case": "G-3003-V1",
        "guidance": (
            "Use this for the bending strength of an I-beam that is not a standard compact rolled shape: a built-up girder with unequal flanges, or a doubly symmetric section whose web is thinner than compact. It checks yielding of the compression flange, lateral-torsional buckling, local buckling of the compression flange and yielding of the tension flange, and reports the lowest. Section properties are entered."
        ),
        "formulas_latex": [
            r"M_n = \min\left(R_{pc} M_{yc}, \ M_{LTB}, \ M_{FLB}, \ R_{pt} M_{yt}\right)",
            r"M_{yc} = F_y S_{xc}, \quad M_{yt} = F_y S_{xt}",
            r"L_p < L_b \le L_r: \ M_n = C_b \left[R_{pc} M_{yc} - (R_{pc} M_{yc} - F_L S_{xc})\, r_L\right]",
            r"r_L = \frac{L_b - L_p}{L_r - L_p}, \quad M_n \le R_{pc} M_{yc}",
            r"L_b > L_r: \ M_n = F_{cr} S_{xc} \le R_{pc} M_{yc}",
            r"F_{cr} = \frac{C_b \pi^2 E}{(L_b/r_t)^2} \sqrt{1 + 0.078 \frac{J}{S_{xc} h_o} \left(\frac{L_b}{r_t}\right)^2}",
            r"L_p = 1.1\, r_t \sqrt{\frac{E}{F_y}}",
            r"L_r = 1.95\, r_t \frac{E}{F_L} \sqrt{j + \sqrt{j^2 + 6.76 \left(\frac{F_L}{E}\right)^2}}",
            r"j = \frac{J}{S_{xc} h_o}",
            r"F_L = 0.7 F_y \ \left(\frac{S_{xt}}{S_{xc}} \ge 0.7\right), \quad F_y \frac{S_{xt}}{S_{xc}} \ge 0.5 F_y \ \text{otherwise}",
            r"R_{pc} = \frac{M_p}{M_{yc}} - \left(\frac{M_p}{M_{yc}} - 1\right) \frac{\lambda - \lambda_{pw}}{\lambda_{rw} - \lambda_{pw}} \le \frac{M_p}{M_{yc}}",
            r"R_{pc} = 1.0 \ \text{when} \ I_{yc}/I_y \le 0.23",
            r"r_t = \frac{b_{fc}}{\sqrt{12 \left(1 + a_w/6\right)}}, \quad a_w = \frac{h_c t_w}{b_{fc} t_{fc}}",
            r"M_{FLB} = R_{pc} M_{yc} - (R_{pc} M_{yc} - F_L S_{xc})\, r_f",
            r"r_f = \frac{\lambda - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}}",
            r"M_{FLB} = \frac{0.9 E k_c S_{xc}}{\lambda^2}, \quad k_c = \frac{4}{\sqrt{h/t_w}}",
            r"M_c = 0.90\, M_n \ \text{(LRFD)}, \quad \frac{M_n}{1.67} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-3004": {
        "group": "steel-beams",
        "slug": "g-3004-aisc-slender-web-flexure",
        "featured_case": "G-3004-V1",
        "guidance": (
            "Use this for the bending strength of a plate girder or any I-beam whose web is slender. A thin web buckles in bending and sheds stress to the compression flange, so the strength is cut by the factor R_pg. The calculation checks the same four limit states as for other I-beams and reports the lowest."
        ),
        "formulas_latex": [
            r"M_n = \min\left(R_{pg} F_y S_{xc}, \ R_{pg} F_{cr} S_{xc}, \ F_y S_{xt}\right)",
            r"F_{cr} = \text{lower of the LTB and FLB values}",
            r"R_{pg} = 1 - \frac{a_w}{1200 + 300 a_w} \left(\frac{h_c}{t_w} - 5.7 \sqrt{\frac{E}{F_y}}\right) \le 1.0",
            r"a_w = \frac{h_c t_w}{b_{fc} t_{fc}} \le 10",
            r"L_p < L_b \le L_r: \ F_{cr} = C_b \left[F_y - 0.3 F_y \frac{L_b - L_p}{L_r - L_p}\right] \le F_y",
            r"L_b > L_r: \ F_{cr} = \frac{C_b \pi^2 E}{(L_b/r_t)^2} \le F_y",
            r"L_p = 1.1\, r_t \sqrt{\frac{E}{F_y}}, \quad L_r = \pi r_t \sqrt{\frac{E}{0.7 F_y}}",
            r"r_t = \frac{b_{fc}}{\sqrt{12 \left(1 + a_w/6\right)}}",
            r"\text{FLB noncompact: } F_{cr} = F_y - 0.3 F_y \frac{\lambda - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}}",
            r"\text{FLB slender: } F_{cr} = \frac{0.9 E k_c}{(b_f/2 t_f)^2}",
            r"k_c = \frac{4}{\sqrt{h/t_w}}, \quad 0.35 \le k_c \le 0.76",
            r"M_c = 0.90\, M_n \ \text{(LRFD)}, \quad \frac{M_n}{1.67} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-3008": {
        "group": "steel-beams",
        "slug": "g-3008-tee-double-angle-flexure",
        "featured_case": "G-3008-V4",
        "guidance": (
            "Use this for the bending strength of a WT or a pair of angles back to back, bent so that the stem or the vertical legs stay in the plane of the load. Say whether the tip of the stem is in tension or compression: a stem in compression is much weaker, because it can buckle locally and the section twists sideways more easily. The calculation reports the lowest of yielding, lateral-torsional buckling and local buckling."
        ),
        "formulas_latex": [
            r"\text{stem in tension: } M_p = F_y Z_x \le 1.6 M_y, \quad M_y = F_y S_x",
            r"\text{stem in compression: } M_p = M_y \ \text{(tee)}, \quad 1.5 M_y \ \text{(double angle)}",
            r"L_p < L_b \le L_r: \ M_n = M_p - (M_p - M_y) \frac{L_b - L_p}{L_r - L_p}",
            r"L_b > L_r: \ M_n = M_{cr}",
            r"L_p = 1.76\, r_y \sqrt{\frac{E}{F_y}}",
            r"L_r = 1.95 \frac{E}{F_y} \frac{\sqrt{I_y J}}{S_x} \sqrt{2.36 \frac{F_y}{E} \frac{d S_x}{J} + 1}",
            r"M_{cr} = \frac{1.95 E}{L_b} \sqrt{I_y J} \left(B + \sqrt{1 + B^2}\right)",
            r"B = \pm 2.3 \frac{d}{L_b} \sqrt{\frac{I_y}{J}} \quad \text{(minus with the stem in compression)}",
            r"\text{tee stem in compression: } M_n = M_{cr} \le M_y",
            r"\text{double angles, web legs in compression: F10-2, F10-3 with } M_{cr}",
            r"\text{tee flange, noncompact: } M_n = M_p - (M_p - 0.7 F_y S_{xc})\, r \le 1.6 M_y",
            r"r = \frac{\lambda - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}}",
            r"\text{tee flange, slender: } M_n = \frac{0.7 E S_{xc}}{(b_f/2 t_f)^2}",
            r"\text{tee stem: } M_n = F_{cr} S_x",
            r"F_{cr} = F_y, \quad \left(1.43 - 0.515 \frac{d}{t_w} \sqrt{\frac{F_y}{E}}\right) F_y, \quad \frac{1.52 E}{(d/t_w)^2}",
            r"\text{double-angle legs in compression: F10-6 to F10-8 with } S_c",
        ],
    },
    "mechanical/G-4004": {
        "group": "steel-combined",
        "slug": "g-4004-aisc-flange-hole-rupture",
        "featured_case": "G-4004-V1",
        "guidance": (
            "Use this where a beam or beam-column has bolt holes in a flange and that flange is pulled by axial tension, by bending, or both. Enter the axial force as positive in tension and the moment as positive when it pulls the flange you are checking; check the other flange with the signs it sees. The ratio must not exceed 1.0."
        ),
        "formulas_latex": [
            r"\frac{P_r}{P_c} + \frac{M_{rx}}{M_{cx}} \le 1.0",
            r"P_c = 0.75\, F_u A_e \ \text{(LRFD)}, \quad \frac{F_u A_e}{2.00} \ \text{(ASD)}",
            r"F_u A_{fn} < Y_t F_y A_{fg}: \ M_n = \frac{F_u A_{fn}}{A_{fg}} S_x",
            r"\text{otherwise: } M_n = M_p = F_y Z_x",
            r"Y_t = 1.0 \ (F_y/F_u \le 0.8), \quad 1.1 \ \text{otherwise}",
            r"M_{cx} = 0.90\, M_n \ \text{(LRFD)}, \quad \frac{M_n}{1.67} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-2105": {
        "group": "steel-columns",
        "slug": "g-2105-aisc-slender-element-column",
        "featured_case": "G-2105-V1",
        "guidance": (
            "Use this for the axial compressive strength of a column with thin plates, such as a thin-walled box, a built-up section with a slender web, or a thin round tube. The member buckling stress is found first with the full section; each slender plate is then cut to its effective width at that stress, and the strength is the buckling stress times the effective area. List only the plates that might be slender."
        ),
        "formulas_latex": [
            r"P_n = F_{cr} A_e",
            r"F_e = \frac{\pi^2 E}{(L_c/r)^2}",
            r"\frac{F_y}{F_e} \le 2.25: \ F_{cr} = 0.658^{F_y/F_e} F_y",
            r"\frac{F_y}{F_e} > 2.25: \ F_{cr} = 0.877 F_e",
            r"\lambda > \lambda_r \sqrt{\frac{F_y}{F_{cr}}}: \ b_e = b \left(1 - c_1 \sqrt{\frac{F_{el}}{F_{cr}}}\right) \sqrt{\frac{F_{el}}{F_{cr}}}",
            r"F_{el} = \left(c_2 \frac{\lambda_r}{\lambda}\right)^2 F_y, \quad c_2 = \frac{1 - \sqrt{1 - 4 c_1}}{2 c_1}",
            r"A_e = A_g - \sum (b - b_e)\, t",
            r"\text{round HSS, } \frac{D}{t} \le 0.11 \frac{E}{F_y}: \ A_e = A_g",
            r"0.11 \frac{E}{F_y} < \frac{D}{t} < 0.45 \frac{E}{F_y}:",
            r"A_e = \left(\frac{0.038 E}{F_y (D/t)} + \frac{2}{3}\right) A_g \le A_g",
            r"P_c = 0.90\, P_n \ \text{(LRFD)}, \quad \frac{P_n}{1.67} \ \text{(ASD)}",
        ],
    },
    "mechanical/G-5010": {
        "group": "steel-plates",
        "slug": "g-5010-aisc-slender-effective-width",
        "featured_case": "G-5010-V1",
        "guidance": (
            "Use this to find how much of one thin plate of a column counts when the column is loaded to its buckling stress. A plate is only reduced if it is slender at the stress the member actually reaches, so a column that buckles at a low stress may keep its full width. The area lost is what you subtract from the gross area."
        ),
        "formulas_latex": [
            r"\lambda \le \lambda_r \sqrt{\frac{F_y}{F_{cr}}}: \ b_e = b",
            r"\lambda > \lambda_r \sqrt{\frac{F_y}{F_{cr}}}: \ b_e = b \left(1 - c_1 \sqrt{\frac{F_{el}}{F_{cr}}}\right) \sqrt{\frac{F_{el}}{F_{cr}}}",
            r"F_{el} = \left(c_2 \frac{\lambda_r}{\lambda}\right)^2 F_y",
            r"c_2 = \frac{1 - \sqrt{1 - 4 c_1}}{2 c_1}",
            r"c_1 = 0.18 \ \text{(stiffened)}, \ 0.20 \ \text{(rectangular HSS walls)}, \ 0.22 \ \text{(other)}",
            r"A_e = A_g - \sum (b - b_e)\, t, \quad P_n = F_{cr} A_e",
        ],
    },
    "mechanical/G-2007": {
        "group": "steel-columns",
        "slug": "g-2007-aisc-tension-tie-plates",
        "featured_case": "G-2007-V1",
        "guidance": (
            "Use this when two angles or channels are joined into one tension member by tie plates across an open side. It checks the plates are long and thick enough for the distance between their lines of welds or bolts, that the welds or bolts at the plates are close enough, and, if you give the component data, that each piece is not too slender between connectors."
        ),
        "formulas_latex": [
            r"l_p \ge \frac{2}{3} g",
            r"t_p \ge \frac{g}{50}",
            r"s \le 150\ \text{mm (6 in.)}",
            r"\text{preferably } L/r_i \le 300",
        ],
    },
    "mechanical/G-6006": {
        "group": "steel-joints",
        "slug": "g-6006-aisc-column-stiffener-design",
        "featured_case": "G-6006-V1",
        "guidance": (
            "Use this after G-6009 says a column needs stiffeners at a moment connection. Give the force the stiffeners must carry and their size; it checks the strength of the pair and the minimum width, thickness and length that J10.8 sets from the beam flange delivering the force."
        ),
        "formulas_latex": [
            r"A_{st} = 2 b_s t_s, \quad r = \sqrt{\frac{t_s \left[(2 b_s + t_w)^3 - t_w^3\right]}{12 A_{st}}}",
            r"\text{tension: } R_n = F_y A_{st}",
            r"\text{compression, } L_c/r \le 25: \ R_n = F_y A_{st}",
            r"\text{compression, } L_c/r > 25: \ R_n = F_{cr} A_{st} \ \text{(chapter E)}",
            r"\phi = 0.90, \quad \Omega = 1.67",
            r"b_s + \frac{t_w}{2} \ge \frac{b_p}{3}",
            r"t_s \ge \frac{t_p}{2}, \quad t_s \ge \frac{b_s}{16}",
            r"\text{length} \ge \frac{d}{2} \ \text{(full depth where J10.3, J10.5 or J10.7 require it)}",
        ],
    },
    "mechanical/G-6009": {
        "group": "steel-joints",
        "slug": "g-6009-aisc-column-stiffener-check",
        "featured_case": "G-6009-V1",
        "guidance": (
            "Use this at a beam-to-column moment connection to see whether the column flange and web can take the beam flange force without stiffeners. A pulling flange can bend the column flange or yield the web; a pushing flange can yield or crumple the web, and with beams on both sides it can buckle the web. The result is the governing strength and the force left over for stiffeners."
        ),
        "formulas_latex": [
            r"\text{flange local bending: } R_n = 6.25 F_{yf} t_f^2",
            r"\text{within } 10 t_f \text{ of the end: } R_n \times 0.5",
            r"\text{web local yielding: } R_n = F_{yw} t_w (5k + l_b)",
            r"\text{within } d \text{ of the end: } R_n = F_{yw} t_w (2.5k + l_b)",
            r"\text{web crippling, } d/2 \text{ or more from the end:}",
            r"R_n = 0.80\, t_w^2 \left[1 + 3 \frac{l_b}{d} \left(\frac{t_w}{t_f}\right)^{1.5}\right] \sqrt{\frac{E F_{yw} t_f}{t_w}}",
            r"\text{within } d/2 \text{ of the end: } 0.40 \text{ in place of } 0.80",
            r"\text{and, when } l_b/d > 0.2,\ (4 l_b/d - 0.2) \text{ in place of } 3 l_b/d",
            r"\text{web compression buckling: } R_n = \frac{24 t_w^3 \sqrt{E F_{yw}}}{h}",
            r"\text{within } d/2 \text{ of the end: } R_n \times 0.5",
            r"\phi = 0.90, 1.00, 0.75, 0.90; \quad \Omega = 1.67, 1.50, 2.00, 1.67",
            r"R_{st} = R_r - \min R_c \ \text{when positive}",
        ],
    },
    "mechanical/G-7601": {
        "group": "steel-composite",
        "slug": "g-7601-aisc-filled-composite-column",
        "featured_case": "G-7601-V1",
        "guidance": (
            "Use this for a steel tube (square, rectangular or round HSS, or a box) filled with concrete and loaded axially. Give the tube and concrete areas and inertias about the buckling axis, the wall slenderness and the effective length; it classifies the wall, works out the squash load, the effective stiffness and the buckling strength, and the tensile strength."
        ),
        "formulas_latex": [
            r"\text{rectangular: } \lambda_p = 2.26\sqrt{E_s/F_y}, \ \lambda_r = 3.00\sqrt{E_s/F_y}",
            r"\text{round: } \lambda_p = 0.15 E_s/F_y, \ \lambda_r = 0.19 E_s/F_y",
            r"\lambda_{\max} = 5.00\sqrt{E_s/F_y} \ \text{(rectangular)}, \ 0.31 E_s/F_y \ \text{(round)}",
            r"P_p = F_y A_s + C_2 f'_c \left(A_c + A_{sr} \frac{E_s}{E_c}\right)",
            r"C_2 = 0.85 \ \text{(rectangular)}, \ 0.95 \ \text{(round)}",
            r"P_y = F_y A_s + 0.7 f'_c \left(A_c + A_{sr} \frac{E_s}{E_c}\right)",
            r"\text{compact: } P_{no} = P_p",
            r"\text{noncompact: } P_{no} = P_p - \frac{P_p - P_y}{(\lambda_r - \lambda_p)^2} (\lambda - \lambda_p)^2",
            r"\text{slender: } P_{no} = F_{cr} A_s + 0.7 f'_c \left(A_c + A_{sr} \frac{E_s}{E_c}\right)",
            r"\text{rectangular: } F_{cr} = \frac{9 E_s}{(b/t)^2}",
            r"\text{round: } F_{cr} = \frac{0.72 F_y}{\left[(D/t) F_y / E_s\right]^{0.2}}",
            r"C_3 = 0.45 + 3 \frac{A_s + A_{sr}}{A_g} \le 0.9",
            r"EI_{\mathrm{eff}} = E_s I_s + E_s I_{sr} + C_3 E_c I_c",
            r"P_e = \frac{\pi^2 EI_{\mathrm{eff}}}{L_c^2}, \quad E_c = 0.043\, w_c^{1.5} \sqrt{f'_c} \ \text{(MPa)}",
            r"P_{no}/P_e \le 2.25: \ P_n = P_{no}\, 0.658^{P_{no}/P_e}",
            r"P_{no}/P_e > 2.25: \ P_n = 0.877 P_e",
            r"\text{compression: } \phi_c = 0.75, \ \Omega_c = 2.00",
            r"\text{tension: } P_n = A_s F_y + A_{sr} F_{ysr}, \ \phi_t = 0.90, \ \Omega_t = 1.67",
        ],
    },
    "mechanical/G-7602": {
        "group": "steel-composite",
        "slug": "g-7602-aisc-encased-composite-column",
        "featured_case": "G-7602-V1",
        "guidance": (
            "Use this for a steel shape encased in reinforced concrete and loaded axially. Give the areas and inertias of the steel shape, the bars and the concrete about the buckling axis and the effective length; it checks the minimum steel and bar ratios and the material limits, then works out the squash load, effective stiffness, buckling strength and tensile strength."
        ),
        "formulas_latex": [
            r"A_g = A_s + A_{sr} + A_c; \ A_s/A_g \ge 0.01; \ \rho_{sr} = A_{sr}/A_g \ge 0.004",
            r"P_{no} = F_y A_s + F_{ysr} A_{sr} + 0.85 f'_c A_c",
            r"E_c = 0.043\, w_c^{1.5} \sqrt{f'_c} \ \text{(MPa)}",
            r"C_1 = 0.25 + 3 \frac{A_s + A_{sr}}{A_g} \le 0.7",
            r"EI_{\mathrm{eff}} = E_s I_s + E_s I_{sr} + C_1 E_c I_c, \quad E_s = 200\,000\ \text{MPa}",
            r"P_e = \frac{\pi^2 EI_{\mathrm{eff}}}{L_c^2}",
            r"P_{no}/P_e \le 2.25: \ P_n = P_{no}\, 0.658^{P_{no}/P_e}",
            r"P_{no}/P_e > 2.25: \ P_n = 0.877 P_e",
            r"\text{compression: } \phi_c = 0.75, \ \Omega_c = 2.00",
            r"\text{tension: } P_n = F_y A_s + F_{ysr} A_{sr}, \ \phi_t = 0.90, \ \Omega_t = 1.67",
        ],
    },
    "mechanical/G-7505": {
        "group": "steel-composite",
        "slug": "g-7505-aisc-stud-anchor-strength",
        "featured_case": "G-7505-V1",
        "guidance": (
            "Use this for the shear strength of one headed stud in a composite beam, in a solid slab or on formed steel deck. Give the stud, the concrete and how the deck runs; it picks the AISC reduction factors for studs per rib and stud position, takes the lower of the concrete and stud limits, and checks the diameter, length and deck limits."
        ),
        "formulas_latex": [
            r"A_{sa} = \frac{\pi d_{sa}^2}{4}, \quad E_c = 0.043\, w_c^{1.5} \sqrt{f'_c} \ \text{(MPa)}",
            r"Q_n = 0.5 A_{sa} \sqrt{f'_c E_c} \le R_g R_p A_{sa} F_u",
            r"\text{no deck: } R_g = 1.0, \ R_p = 0.75",
            r"\text{parallel deck, } w_r/h_r \ge 1.5: \ R_g = 1.0, \ R_p = 0.75",
            r"\text{parallel deck, } w_r/h_r < 1.5, \text{ one stud: } R_g = 0.85, \ R_p = 0.75",
            r"\text{perpendicular deck: } R_g = 1.0, 0.85, 0.7 \ (1, 2, \ge 3 \text{ studs per rib})",
            r"\text{perpendicular deck: } R_p = 0.75 \text{ if } e_{\mathrm{mid\text{-}ht}} \ge 50\ \text{mm, else } 0.6",
            r"d_{sa} \le 19\ \text{mm (22 or 25 mm in solid slabs)}",
            r"d_{sa} \le 2.5 t_f \ \text{unless over the web}",
            r"h_s \ge 4 d_{sa}; \ \text{with deck: } h_r \le 75\ \text{mm}, \ w_r \ge 50\ \text{mm}, \ h_s \ge h_r + 38\ \text{mm}",
        ],
    },
    "mechanical/G-7606": {
        "group": "steel-composite",
        "slug": "g-7606-aisc-composite-load-transfer",
        "featured_case": "G-7606-V1",
        "guidance": (
            "Use this where a beam or bracket delivers force into a composite column. It works out how much of that force must pass between the steel and the concrete, depending on which part the force is applied to, and compares it with the strongest of the transfer mechanisms you give: internal bearing plates, anchors, or bond inside a filled tube."
        ),
        "formulas_latex": [
            r"\text{force on steel: } V'_r = P_r \left(1 - \frac{F_y A_s}{P_{no}}\right)",
            r"\text{force on concrete: } V'_r = P_r \frac{F_y A_s}{P_{no}}",
            r"\text{force on concrete, slender filled: } V'_r = P_r \frac{F_{cr} A_s}{P_{no}}",
            r"\text{direct bearing: } R_n = 1.7 f'_c A_1, \ \phi_B = 0.65, \ \Omega_B = 2.31",
            r"\text{shear connection: } R_c = \Sigma Q_{cv}",
            r"\text{direct bond: } R_n = p_b L_{in} F_{in}, \ \phi = 0.50, \ \Omega = 3.00",
            r"\text{rectangular: } F_{in} = \frac{2100\, t}{H^2} \le 0.7\ \text{MPa}",
            r"\text{round: } F_{in} = \frac{5300\, t}{D^2} \le 1.4\ \text{MPa}",
            r"R_c = \text{largest single mechanism (not added)}",
            r"L_{in} \le 2B \ \text{(rectangular) or } 2D \ \text{(round)}",
        ],
    },
    "mechanical/G-6207": {
        "group": "steel-joints",
        "slug": "g-6207-aisc-shear-lag-factor",
        "featured_case": "G-6207-V1",
        "guidance": (
            "Use this for the end connection of a tension member, when only part of the section is bolted or welded. Pick the Table D3.1 case that matches the connection and give the dimensions it needs; it returns the shear lag factor U, the effective net area and, if you give F_u, the net-section rupture strength."
        ),
        "formulas_latex": [
            r"A_e = A_n U",
            r"\text{case 1, case 3: } U = 1.0",
            r"\text{case 2: } U = 1 - \frac{\bar{x}}{l}",
            r"\text{case 4: } U = \frac{3l^2}{3l^2 + w^2}\left(1 - \frac{\bar{x}}{l}\right), \ l = \frac{l_1 + l_2}{2}",
            r"\text{case 5, round: } U = \left[1 + \left(\frac{\bar{x}}{l}\right)^{3.2}\right]^{-10}, \ \bar{x} = \frac{D \sin\theta}{2\theta} - \frac{t_p}{2}, \ \cos\theta = \frac{t_p}{D}",
            r"\text{case 5, rectangular: } U = 1 - \frac{\bar{x}}{l}, \ \bar{x} = b - \frac{2b^2 + tH - 2t^2}{2H + 4b - 4t}, \ b = \frac{B - t_p}{2}",
            r"\text{case 6: } U = \frac{B U_B + H U_H}{B + H}, \ U_B = \frac{3l^2}{3l^2 + B^2}, \ U_H = \frac{3l^2}{3l^2 + H^2}",
            r"\text{case 7 flange, } n \ge 3: \ U = 0.90 \ (b_f \ge 2d/3), \ 0.85 \text{ otherwise}",
            r"\text{case 7 web, } n \ge 4: \ U = 0.70",
            r"\text{case 8: } U = 0.80 \ (n \ge 4), \ 0.60 \ (n = 3)",
            r"\text{cases 7, 8: the larger of the table value and case 2 may be used}",
            r"\text{open sections: } U \ge A_{\mathrm{conn}}/A_g",
            r"P_n = F_u A_e, \quad \phi_t = 0.75, \ \Omega_t = 2.00",
        ],
    },
    "mechanical/G-6401": {
        "group": "steel-joints",
        "slug": "g-6401-aisc-plate-to-hss",
        "featured_case": "G-6401-V1",
        "guidance": (
            "Use this when a plate is welded to the wall of a round HSS, across it (a transverse plate, such as a beam flange) or along it (a longitudinal plate, such as a shear tab). It gives the force and the bending the HSS wall can take, reduced when the HSS is in compression. For a rectangular HSS it gives the effective width of a plate or branch on its face."
        ),
        "formulas_latex": [
            r"\text{transverse plate: } R_n \sin\theta = F_y t^2 \frac{5.5}{1 - 0.81 B_b/D} Q_f",
            r"\text{transverse plate, out-of-plane bending: } M_n = 0.5 B_b R_n",
            r"\text{longitudinal plate: } R_n \sin\theta = 5.5 F_y t^2 \left(1 + 0.25 \frac{l_b}{D}\right) Q_f",
            r"\text{longitudinal plate, in-plane bending: } M_n = 0.8 l_b R_n",
            r"\phi = 0.90, \quad \Omega = 1.67",
            r"Q_f = 1 \ \text{(HSS face in tension)}; \ Q_f = 1.0 - 0.3U(1 + U) \ \text{(compression)}",
            r"U = \left|\frac{P_{ro}}{F_c A_g} + \frac{M_{ro}}{F_c S}\right| \le 1.0, \ F_c = F_y \ \text{(LRFD)}, \ 0.60 F_y \ \text{(ASD)}",
            r"D/t \le 50 \ (T), \ 40 \ (\text{cross}); \ 0.2 < B_b/D \le 1.0; \ F_y \le 360\ \text{MPa}; \ F_y/F_u \le 0.8",
            r"l_{\mathrm{end}} < D\left(1.25 - \frac{B_b/D}{2}\right): \ R_c, M_c \text{ halved}",
            r"\text{rectangular HSS: } B_e = \frac{10}{B/t} \cdot \frac{F_y t}{F_{yb} t_b} B_b \le B_b; \ B_{ep} = \frac{10}{B/t} B_b \le B_b",
        ],
    },
    "mechanical/G-4404": {
        "group": "steel-stability",
        "slug": "g-4404-aisc-beam-column-bracing",
        "featured_case": "G-4404-V1",
        "guidance": (
            "Use this to size a lateral brace for a member that carries both axial compression and bending, to AISC 360. The column part and the beam part of the bracing demand are worked out separately and added. Give the axial force, the moment, the distance between flange centroids and the actual unbraced length; use C_d = 2 for the brace nearest an inflection point. If both flanges end up in compression, both need bracing."
        ),
        "formulas_latex": [
            r"\text{panel: } V_{br} = 0.005\,P_r + 0.01\,\frac{M_r C_d}{h_o}",
            r"\text{panel: } \beta_{br} = \frac{1}{\phi}\,\frac{2 P_r + 4 M_r C_d / h_o}{L_{br}}",
            r"\text{point: } P_{br} = 0.01\,P_r + 0.02\,\frac{M_r C_d}{h_o}",
            r"\text{point: } \beta_{br} = \frac{1}{\phi}\,\frac{8 P_r + 10 M_r C_d / h_o}{L_{br}}",
            r"\phi = 0.75\ \text{(LRFD)};\qquad \text{ASD: } \Omega = 2.00 \text{ in place of } 1/\phi",
        ],
    },
    "mechanical/G-4503": {
        "group": "steel-beams",
        "slug": "g-4503-aisc-plastic-hinge-requirements",
        "featured_case": "G-4503-V1",
        "guidance": (
            "Use this before relying on a plastic hinge in an inelastic or plastic analysis to AISC 360. Give the section type, the yield stress and the width-to-thickness ratios; for the hinge segment add the unbraced length, r_y and the end moments. Axial compression tightens the web limit and adds length limits about both axes and a cap of 0.75·F_y·A_g. Each requirement that fails comes back as a warning."
        ),
        "formulas_latex": [
            r"\frac{P_u}{\phi_c P_y} \le 0.125: \ \lambda_{pd} = 3.76\sqrt{\frac{E}{F_y}}\left(1 - \frac{2.75 P_u}{\phi_c P_y}\right)",
            r"\frac{P_u}{\phi_c P_y} > 0.125: \ \lambda_{pd} = 1.12\sqrt{\frac{E}{F_y}}\left(2.33 - \frac{P_u}{\phi_c P_y}\right) \ge 1.49\sqrt{\frac{E}{F_y}}",
            r"\text{box flange: } \lambda_{pd} = 0.94\sqrt{E/F_y}; \quad \text{round HSS: } \lambda_{pd} = 0.045\,E/F_y",
            r"\text{I-shape: } L_{pd} = \left(0.12 - 0.076\,\frac{M_1'}{M_2}\right)\frac{E}{F_y}\,r_y",
            r"\text{box, bar: } L_{pd} = \left(0.17 - 0.10\,\frac{M_1'}{M_2}\right)\frac{E}{F_y}\,r_y \ge 0.10\,\frac{E}{F_y}\,r_y",
            r"\text{with compression: } L_b \le 4.71\,r\sqrt{E/F_y}; \quad P_u \le 0.75\,F_y A_g",
        ],
    },
    "mechanical/G-5209": {
        "group": "steel-plates",
        "slug": "g-5209-aisc-beam-end-bearing",
        "featured_case": "G-5209-V1",
        "guidance": (
            "Use this when a beam sits on a wall, a bracket or a bearing plate at its end and you would rather not add bearing stiffeners. Give the web and flange thicknesses, the depth, k from the section table and the bearing length. It returns the lower of the web yielding and web crippling strengths and, for a given reaction, the shortest bearing length that works without stiffeners."
        ),
        "formulas_latex": [
            r"R_{n,y} = F_{yw} t_w (2.5k + l_b); \quad \phi = 1.00,\ \Omega = 1.50",
            r"\frac{l_b}{d} \le 0.2: \ R_{n,c} = 0.40\,t_w^2\left[1 + 3\frac{l_b}{d}\left(\frac{t_w}{t_f}\right)^{1.5}\right]\sqrt{\frac{E F_{yw} t_f}{t_w}}",
            r"\frac{l_b}{d} > 0.2: \ R_{n,c} = 0.40\,t_w^2\left[1 + \left(\frac{4 l_b}{d} - 0.2\right)\left(\frac{t_w}{t_f}\right)^{1.5}\right]\sqrt{\frac{E F_{yw} t_f}{t_w}}",
            r"R_c = \min(\phi_y R_{n,y},\ \phi_c R_{n,c}); \quad \phi_c = 0.75,\ \Omega_c = 2.00",
        ],
    },
    "mechanical/G-6301": {
        "group": "steel-joints",
        "slug": "g-6301-compression-splice-forces",
        "featured_case": "G-6301-V1",
        "guidance": (
            "Use this for the least force a compression splice must be designed for, to AISC 360 or EN 1993-1-8. With AISC, for a strut or chord finished to bear, give P_u, the member length and where the splice is; you get the 50 % tension option and the shear and moment from a 2 % side load, and may design for the lesser. With EN, a splice in full contact needs 25 % of the maximum compression; otherwise give the weaker section's resistances for the minimum moments and shear."
        ),
        "formulas_latex": [
            r"\text{AISC (1): } T_s = 0.5\,P_u",
            r"\text{AISC (2): } H = 0.02\,P_u, \quad V_s = H\,\frac{\max(a,\,L - a)}{L}, \quad M_s = H\,\frac{a (L - a)}{L}",
            r"\text{EN, contact bearing: } F_s = 0.25\,N_{Ed,\max}",
            r"\text{EN, no contact: } M \ge 0.25\,M_{Rd}\ (y, z), \quad V \ge 0.025\,N_{Rd}",
        ],
    },
    "mechanical/G-2401": {
        "group": "steel-columns",
        "slug": "g-2401-en-laced-column",
        "featured_case": "G-2401-V1",
        "guidance": (
            "Use this for a two-chord laced column to Eurocode 3. Give the axial force, any first-order mid-length moment, the length, the chord spacing and area, and the lacing: its Figure 6.9 layout, module length, diagonal area and number of planes. It adds the L/500 bow, amplifies the moment for the lacing flexibility and returns the chord force, the end-panel shear and the force in one diagonal. Check the chord buckling with the force returned."
        ),
        "formulas_latex": [
            r"I_{\mathrm{eff}} = 0.5\,h_0^2 A_{ch}, \quad N_{cr} = \frac{\pi^2 E I_{\mathrm{eff}}}{L^2}, \quad e_0 = \frac{L}{500}",
            r"S_v = \frac{n E A_d a h_0^2}{2 d^3}, \quad \frac{n E A_d a h_0^2}{d^3}, \quad \frac{n E A_d a h_0^2}{d^3\left(1 + \frac{A_d h_0^3}{A_v d^3}\right)}",
            r"M_{Ed} = \frac{N_{Ed} e_0 + M_{Ed}^{I}}{1 - \frac{N_{Ed}}{N_{cr}} - \frac{N_{Ed}}{S_v}}",
            r"N_{ch,Ed} = 0.5\,N_{Ed} + \frac{M_{Ed} h_0 A_{ch}}{2 I_{\mathrm{eff}}}, \quad V_{Ed} = \pi \frac{M_{Ed}}{L}",
            r"N_d = \frac{V_{Ed}\,d}{n\,h_0}; \quad \frac{N_{ch,Ed}}{N_{b,Rd}} \le 1.0",
        ],
    },
    "mechanical/G-2402": {
        "group": "steel-columns",
        "slug": "g-2402-en-battened-column",
        "featured_case": "G-2402-V1",
        "guidance": (
            "Use this for a two-chord battened column to Eurocode 3. Give the axial force, any first-order mid-length moment, the length, the chord spacing, the area and in-plane inertia of one chord, the inertia of one batten, the batten spacing and the number of batten planes. It returns the chord force at mid-length, the end-panel shear and the moments and forces in the end panel for checking the chords, battens and their joints."
        ),
        "formulas_latex": [
            r"S_v = \frac{24 E I_{ch}}{a^2\left(1 + \frac{2 I_{ch} h_0}{n I_b a}\right)} \le \frac{2\pi^2 E I_{ch}}{a^2}",
            r"I_1 = 0.5\,h_0^2 A_{ch} + 2 I_{ch}, \quad i_0 = \sqrt{\frac{I_1}{2 A_{ch}}}, \quad \lambda = \frac{L}{i_0}",
            r"\mu = 1.0\ (\lambda \le 75), \quad 2 - \frac{\lambda}{75}\ (75 < \lambda < 150), \quad 0\ (\lambda \ge 150)",
            r"I_{\mathrm{eff}} = 0.5\,h_0^2 A_{ch} + 2\mu I_{ch}",
            r"M_{Ed} = \frac{N_{Ed} e_0 + M_{Ed}^{I}}{1 - \frac{N_{Ed}}{N_{cr}} - \frac{N_{Ed}}{S_v}}, \quad e_0 = \frac{L}{500}",
            r"N_{ch,Ed} = 0.5\,N_{Ed} + \frac{M_{Ed} h_0 A_{ch}}{2 I_{\mathrm{eff}}}, \quad V_{Ed} = \pi \frac{M_{Ed}}{L}",
            r"\text{end panel: } M_{ch} = \frac{V_{Ed} a}{4}, \quad V_b = \frac{V_{Ed} a}{h_0}, \quad M_b = \frac{V_{Ed} a}{2}",
        ],
    },
    "mechanical/G-2403": {
        "group": "steel-columns",
        "slug": "g-2403-en-closely-spaced-members",
        "featured_case": "G-2403-V1",
        "guidance": (
            "Use this for back-to-back angles or channels with packing plates, or star-battened angles, to Eurocode 3. If the interconnections are close enough, the member can be checked for buckling as one solid member; otherwise treat it as a laced or battened member. Give the type, the smallest radius of gyration of one component and the spacing."
        ),
        "formulas_latex": [
            r"\text{packed (Figure 6.12): } s \le 15\,i_{\min}",
            r"\text{star battened (Figure 6.13): } s \le 70\,i_{\min}",
            r"\text{unequal-leg angles: } i_y = \frac{i_0}{1.15}",
        ],
    },
    "mechanical/G-1404": {
        "group": "steel-sections",
        "slug": "g-1404-en-bending-compression-class",
        "featured_case": "G-1404-V1",
        "guidance": (
            "Use this to classify one compression part of a cross-section to Eurocode 3 when it carries bending as well as compression. Give the part type, c/t, the yield strength and, for internal parts and outstands, α (the compressed fraction of c at the plastic stage) and ψ (the elastic stress ratio). It returns the class and the class 1, 2 and 3 limits. Angles have only a class 3 limit; use the section with the worst part as the section class."
        ),
        "formulas_latex": [
            r"\text{internal},\ \alpha > 0.5:\quad \frac{c}{t} \le \frac{396\varepsilon}{13\alpha - 1},\ \frac{456\varepsilon}{13\alpha - 1}",
            r"\text{internal},\ \alpha \le 0.5:\quad \frac{c}{t} \le \frac{36\varepsilon}{\alpha},\ \frac{41.5\varepsilon}{\alpha}",
            r"\text{class 3:}\quad \frac{42\varepsilon}{0.67 + 0.33\psi}\ (\psi > -1), \quad 62\varepsilon(1 - \psi)\sqrt{-\psi}\ (\psi \le -1)",
            r"\text{outstand:}\quad \frac{9\varepsilon}{\alpha},\ \frac{10\varepsilon}{\alpha}\ \text{(tip compressed)}; \quad \frac{9\varepsilon}{\alpha\sqrt{\alpha}},\ \frac{10\varepsilon}{\alpha\sqrt{\alpha}}\ \text{(tip in tension)}",
            r"\text{outstand class 3:}\quad \frac{c}{t} \le 21\varepsilon\sqrt{k_\sigma}",
            r"\text{angle:}\quad \frac{h}{t} \le 15\varepsilon,\ \frac{b + h}{2t} \le 11.5\varepsilon; \quad \varepsilon = \sqrt{235/f_y}",
        ],
    },
    "mechanical/G-3106": {
        "group": "steel-beams",
        "slug": "g-3106-en-compression-flange-method",
        "featured_case": "G-3106-V1",
        "guidance": (
            "Use this for a beam whose compression flange is laterally restrained at intervals, to Eurocode 3 clause 6.3.2.4. Give the design moment, the restraint spacing, W_y, f_y, the flange thickness, the depth and whether the section is rolled or welded, plus i_f,z (or the flange and compressed web sizes). If the equivalent flange is slender enough no lateral-torsional buckling check is needed; otherwise it returns the simplified buckling moment k_fl·χ·M_c,Rd."
        ),
        "formulas_latex": [
            r"\bar{\lambda}_f = \frac{k_c L_c}{i_{f,z} \lambda_1} \le \bar{\lambda}_{c0} \frac{M_{c,Rd}}{M_{y,Ed}}, \quad M_{c,Rd} = \frac{W_y f_y}{\gamma_{M1}}",
            r"\lambda_1 = \pi\sqrt{E/f_y} = 93.9\varepsilon, \quad k_c = \frac{1}{1.33 - 0.33\psi}",
            r"M_{b,Rd} = k_{fl}\,\chi\,M_{c,Rd} \le M_{c,Rd}",
            r"i_{f,z} = \sqrt{\frac{I_{f,z}}{A_f + A_{w,c}/3}}",
        ],
    },
    "mechanical/G-1215": {
        "group": "steel-sections",
        "slug": "g-1215-en-shear-area",
        "featured_case": "G-1215-V1",
        "guidance": (
            "Use this to get the shear area A_v of a steel section for the plastic shear resistance to Eurocode 3. Pick the section type and load direction and give the area and the plate sizes from the section table. It returns A_v by clause 6.2.6(3), V_pl,Rd if f_y is given, and the web area AISC 360-22 uses for the same shape so the two codes can be compared."
        ),
        "formulas_latex": [
            r"\text{rolled I, H: } A_v = A - 2bt_f + (t_w + 2r)t_f \ge \eta h_w t_w",
            r"\text{rolled channel: } A_v = A - 2bt_f + (t_w + r)t_f",
            r"\text{rolled T: } A - bt_f + (t_w + 2r)\frac{t_f}{2}; \quad \text{welded T: } t_w\left(h - \frac{t_f}{2}\right)",
            r"\text{welded: } \eta\sum h_w t_w\ \text{(parallel to web)}, \quad A - \sum h_w t_w\ \text{(parallel to flanges)}",
            r"\text{RHS: } \frac{Ah}{b + h},\ \frac{Ab}{b + h}; \quad \text{CHS: } \frac{2A}{\pi}",
            r"V_{pl,Rd} = \frac{A_v f_y}{\sqrt{3}\,\gamma_{M0}}; \quad \text{AISC: } A_w = d t_w,\ 2ht,\ A_g/2",
        ],
    },
    "mechanical/G-4406": {
        "group": "steel-stability",
        "slug": "g-4406-en-splice-hinge-bracing",
        "featured_case": "G-4406-V1",
        "guidance": (
            "Use this to size the bracing at a point where compression members or beams are spliced, or where a plastic hinge forms, to Eurocode 3. Give the member force (or the beam moment and depth) and the number of members braced there. It returns the local force from each member and their total; for plastic hinges also the 2.5 % force for the flange connection and the h/2 limit for the restraint position. Add external loads on the bracing yourself."
        ),
        "formulas_latex": [
            r"\alpha_m = \sqrt{0.5\left(1 + \frac{1}{m}\right)}, \quad N_{Ed} = \frac{M_{Ed}}{h}",
            r"\text{splice: } 2\Phi N_{Ed} = \frac{\alpha_m N_{Ed}}{100}, \quad \Phi = \frac{\alpha_m}{200}",
            r"\text{plastic hinge: } Q_m = 1.5\,\alpha_m \frac{N_{f,Ed}}{100}; \quad \text{connection} \ge 0.025\,N_{f,Ed}",
        ],
    },
    "mechanical/G-2206": {
        "group": "steel-columns",
        "slug": "g-2206-en-class4-compression",
        "featured_case": "G-2206-V1",
        "guidance": (
            "Use this for a slender (class 4) welded I or box column in compression to Eurocode 3. Give the plate sizes, f_y and optionally N_Ed and a buckling length with the gross inertia and curve. It finds the effective width of each flange and web by EN 1993-1-5, the effective area, the shift e_N of the effective centroid for unequal flanges and the moment N_Ed·e_N, N_c,Rd and N_b,Rd. With bending, use A_eff and e_N in the interaction (6.44)."
        ),
        "formulas_latex": [
            r"\text{I flange: } c = \frac{b - t_w}{2},\ k_\sigma = 0.43; \quad \text{web, box flange: } k_\sigma = 4",
            r"\bar{\lambda}_p = \frac{c/t}{28.4\varepsilon\sqrt{k_\sigma}}, \quad \rho \text{ from EN 1993-1-5 (4.2), (4.3)}, \quad A_{\mathrm{eff}} = \sum A_{i,\mathrm{eff}}",
            r"e_N = y_{\mathrm{eff}} - y_{\mathrm{gross}}, \quad \Delta M_{Ed} = N_{Ed} e_N, \quad N_{c,Rd} = \frac{A_{\mathrm{eff}} f_y}{\gamma_{M0}}",
            r"\bar{\lambda} = \sqrt{\frac{A_{\mathrm{eff}} f_y}{N_{cr}}}, \quad N_{b,Rd} = \frac{\chi A_{\mathrm{eff}} f_y}{\gamma_{M1}}",
        ],
    },
    "mechanical/G-4506": {
        "group": "steel-beams",
        "slug": "g-4506-en-plastic-stable-length",
        "featured_case": "G-4506-V1",
        "guidance": (
            "Use this in plastic design to Eurocode 3 to see how far the next restraint may be from a rotated plastic hinge. Give i_z, f_y, h and t_f, and as needed A, W_pl,y and I_T (for L_m), ψ (for L_stable of 6.3.5.3) and C_m or C_n with the plastic moments (for L_s). Lateral-torsional buckling can be ignored in segments no longer than these lengths."
        ),
        "formulas_latex": [
            r"L_{\mathrm{stable}} = 35\varepsilon i_z\ (0.625 \le \psi \le 1), \quad (60 - 40\psi)\varepsilon i_z\ (-1 \le \psi \le 0.625)",
            r"L_m = \frac{38 i_z}{\sqrt{\frac{1}{57.4}\frac{N_{Ed}}{A} + \frac{1}{756 C_1^2}\frac{W_{pl,y}^2}{A I_T}\left(\frac{f_y}{235}\right)^2}}",
            r"L_k = \frac{\left(5.4 + \frac{600 f_y}{E}\right)\frac{h}{t_f} i_z}{\sqrt{5.4\frac{f_y}{E}\left(\frac{h}{t_f}\right)^2 - 1}}",
            r"L_s = \sqrt{C_m}\,L_k \frac{M_{pl,y,Rk}}{M_{N,y,Rk} + a N_{Ed}} \quad \text{or} \quad \sqrt{C_n}\,L_k",
        ],
    },
    "mechanical/G-3307": {
        "group": "steel-beams",
        "slug": "g-3307-en-tension-flange-restraint",
        "featured_case": "G-3307-V1",
        "guidance": (
            "Use this for an I-section member whose tension flange is held laterally (for example a rafter by purlins) between torsional restraints, to Eurocode 3 annex BB.3.3. Give the torsional restraint spacing, the section properties and the restraint offset a. It returns the critical torsional buckling force N_crT and, as needed, C_m for a linear moment gradient (β_t), C_n for a non-linear one (R_1 to R_5) and the taper factor c of a tapered or haunched segment, for the stable lengths L_s (G-4506)."
        ),
        "formulas_latex": [
            r"N_{crT} = \frac{1}{i_s^2}\left(\frac{\pi^2 E I_z a^2}{L_t^2} + \frac{\pi^2 E I_w}{L_t^2} + G I_T\right)",
            r"i_s^2 = i_y^2 + i_z^2 + a^2",
            r"\eta = \frac{N_{crE}}{N_{crT}}, \quad N_{crE} = \frac{\pi^2 E I_z}{L_t^2}",
            r"C_m = \frac{1}{B_0 + B_1\beta_t + B_2\beta_t^2}",
            r"B_0 = \frac{1 + 10\eta}{1 + 20\eta}, \quad B_1 = \frac{5\sqrt{\eta}}{\pi + 10\sqrt{\eta}}, \quad B_2 = \frac{0.5}{1 + \pi\sqrt{\eta}} - \frac{0.5}{1 + 20\eta}",
            r"C_n = \frac{12}{R_1 + 3R_2 + 4R_3 + 3R_4 + R_5 + 2(R_S - R_E)}",
            r"\text{tapered: } c = 1 + \frac{3}{h/t_f - 9}\left(\frac{h_{\max}}{h_{\min}} - 1\right)^{2/3}",
            r"\text{haunched: } c = 1 + \frac{3}{h/t_f - 9}\left(\frac{h_h}{h_s}\right)^{2/3}\sqrt{\frac{L_h}{L_y}}",
        ],
    },
    "mechanical/G-4409": {
        "group": "steel-stability",
        "slug": "g-4409-en-continuous-restraint",
        "featured_case": "G-4409-V1",
        "guidance": (
            "Use this to check whether trapezoidal sheeting fixed to a beam restrains it continuously, to Eurocode 3 annex BB.2. For lateral restraint give the beam length, depth, I_z, I_w and I_T and the sheeting shear stiffness S; for torsional restraint give M_pl,k, the moment case of table BB.1 and the rotational stiffness parts. S and the stiffness parts come from EN 1993-1-3 or the sheeting supplier."
        ),
        "formulas_latex": [
            r"S \ge \left(E I_w \frac{\pi^2}{L^2} + G I_T + E I_z \frac{\pi^2}{L^2} 0.25 h^2\right)\frac{70}{h^2}; \quad \text{every second rib: } 0.20 S",
            r"C_{\theta,k} > \frac{M_{pl,k}^2}{E I_z} K_\theta K_\upsilon, \quad K_\upsilon = 0.35\ \text{(elastic)},\ 1.00\ \text{(plastic)}",
            r"\frac{1}{C_{\theta,k}} = \frac{1}{C_{\theta R,k}} + \frac{1}{C_{\theta C,k}} + \frac{1}{C_{\theta D,k}}",
        ],
    },
    "mechanical/G-5211": {
        "group": "steel-plates",
        "slug": "g-5211-en-unstiffened-flange-width",
        "featured_case": "G-5211-V1",
        "guidance": (
            "Use this when a transverse plate or beam flange is welded to an unstiffened flange of an I, H, box or channel section, to Eurocode 3 part 1-8 clause 4.10. Give the section type, web and flange thicknesses, the root radius or web weld, and the plate size and strengths. It returns the effective width b_eff, the minimum width (f_y,p/f_u,p)b_p below which the joint should be stiffened, the flange resistance F_fc,Rd of 6.2.6.4.3 and the force the plate welds must carry. Check the web separately with G-6003."
        ),
        "formulas_latex": [
            r"b_{\mathrm{eff}} = t_w + 2s + 7 k t_f, \quad s = r \ \text{or} \ \sqrt{2}a",
            r"k = \frac{t_f}{t_p}\frac{f_{y,f}}{f_{y,p}} \le 1",
            r"b_{\mathrm{eff}} \ge \frac{f_{y,p}}{f_{u,p}} b_p",
            r"b_{\mathrm{eff}} = 2t_w + 5t_f \le 2t_w + 5 k t_f \quad \text{(box or channel)}",
            r"F_{fc,Rd} = \frac{b_{\mathrm{eff}} t_p f_{y,p}}{\gamma_{M0}}, \quad F_w = \frac{b_p t_p f_{y,p}}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-6002": {
        "group": "steel-joints",
        "slug": "g-6002-en-column-web-shear",
        "featured_case": "G-6002-V1",
        "guidance": (
            "Use this for the shear resistance of the column web panel in a beam-to-column joint to Eurocode 3 part 1-8 clause 6.2.6.1. Give the clear web depth, web thickness, yield strength and shear area A_vc (G-1215). Optionally add a supplementary web plate or transverse stiffeners, and the web panel shear force, either directly or from the beam moments, lever arm z and column shears by (5.3)."
        ),
        "formulas_latex": [
            r"V_{wp,Rd} = \frac{0.9 f_{y,wc} A_{vc}}{\sqrt{3}\gamma_{M0}} + V_{wp,add,Rd}",
            r"V_{wp,add,Rd} = \frac{4M_{pl,fc,Rd}}{d_s} \le \frac{2M_{pl,fc,Rd} + 2M_{pl,st,Rd}}{d_s}",
            r"A_{vc,\mathrm{eff}} = A_{vc} + b_s t_{wc}",
            r"d_c/t_w \le 69\varepsilon, \quad \varepsilon = \sqrt{235/f_{y,wc}}",
            r"V_{wp,Ed} = \frac{M_{b1,Ed} - M_{b2,Ed}}{z} - \frac{V_{c1,Ed} - V_{c2,Ed}}{2}",
        ],
    },
    "mechanical/G-6003": {
        "group": "steel-joints",
        "slug": "g-6003-en-column-web-transverse",
        "featured_case": "G-6003-V1",
        "guidance": (
            "Use this for the resistance of an unstiffened column web to the compression and tension from a beam flange, to Eurocode 3 part 1-8 clauses 6.2.6.2 and 6.2.6.3. Choose the connection (welded, end-plate or angle cleats) and column type, give the column and beam dimensions, the shear area A_vc and the transformation parameter β of table 5.4. For bolted joints enter the T-stub effective length to get the tension resistance."
        ),
        "formulas_latex": [
            r"F_{c,wc,Rd} = \frac{\omega k_{wc} b_{\mathrm{eff},c,wc} t_{wc} f_{y,wc}}{\gamma_{M0}} \le \frac{\omega k_{wc} \rho b_{\mathrm{eff},c,wc} t_{wc} f_{y,wc}}{\gamma_{M1}}",
            r"b_{\mathrm{eff},c,wc} = t_{fb} + 2\sqrt{2}a_b + 5(t_{fc} + s) \quad \text{(welded)}",
            r"b_{\mathrm{eff},c,wc} = t_{fb} + 2\sqrt{2}a_p + 5(t_{fc} + s) + s_p \quad \text{(end-plate)}",
            r"b_{\mathrm{eff},c,wc} = 2t_a + 0.6r_a + 5(t_{fc} + s) \quad \text{(angle cleats)}",
            r"s = r_c \ \text{(rolled)}, \quad s = \sqrt{2}a_c \ \text{(welded)}",
            r"\bar{\lambda}_p = 0.932\sqrt{\frac{b_{\mathrm{eff},c,wc} d_{wc} f_{y,wc}}{E t_{wc}^2}}, \quad \rho = 1 \ \text{or} \ \frac{\bar{\lambda}_p - 0.2}{\bar{\lambda}_p^2}",
            r"k_{wc} = 1 \ (\sigma_{com,Ed} \le 0.7 f_{y,wc}), \quad k_{wc} = 1.7 - \sigma_{com,Ed}/f_{y,wc}",
            r"\omega_1 = \frac{1}{\sqrt{1 + 1.3(b_{\mathrm{eff}} t_{wc}/A_{vc})^2}}, \quad \omega_2 = \frac{1}{\sqrt{1 + 5.2(b_{\mathrm{eff}} t_{wc}/A_{vc})^2}}",
            r"0.5 < \beta < 1: \ \omega = \omega_1 + 2(1 - \beta)(1 - \omega_1)",
            r"1 \le \beta \le 2: \ \omega = \omega_1 + (\beta - 1)(\omega_2 - \omega_1)",
            r"F_{t,wc,Rd} = \frac{\omega b_{\mathrm{eff},t,wc} t_{wc} f_{y,wc}}{\gamma_{M0}}",
        ],
    },
    "mechanical/G-6502": {
        "group": "steel-joints",
        "slug": "g-6502-en-joint-strength-class",
        "featured_case": "G-6502-V1",
        "guidance": (
            "Use this to classify a beam-to-column joint by strength to Eurocode 3 part 1-8 clause 5.2.3. Give the joint's design moment resistance M_j,Rd, the plastic moment resistances of the beam and column next to it, and whether the joint is at the top of the column or within its height. It returns the class (1 full-strength, 2 partial-strength, 3 nominally pinned) and the limits it was compared with."
        ),
        "formulas_latex": [
            r"\text{top of column: } M_{\mathrm{full}} = \min(M_{b,pl,Rd},\ M_{c,pl,Rd})",
            r"\text{within column height: } M_{\mathrm{full}} = \min(M_{b,pl,Rd},\ 2M_{c,pl,Rd})",
            r"\text{full-strength: } M_{j,Rd} \ge M_{\mathrm{full}}",
            r"\text{nominally pinned: } M_{j,Rd} \le 0.25 M_{\mathrm{full}}",
        ],
    },
    "mechanical/G-6504": {
        "group": "steel-joints",
        "slug": "g-6504-en-joint-rotation-capacity",
        "featured_case": "G-6504-V1",
        "guidance": (
            "Use this to check the rotation capacity of a beam-to-column joint at a plastic hinge to Eurocode 3 part 1-8 clause 6.4. Choose which component governs the joint's moment resistance and give the yield strength (S235 to S355) and the data that case needs. M_j,Rd ≥ 1.2M_pl,Rd of the member exempts the joint from the check."
        ),
        "formulas_latex": [
            r"M_{j,Rd} \ge 1.2 M_{pl,Rd}: \ \text{no check needed}",
            r"\text{bolted, web panel: } d_{wc}/t_w \le 69\varepsilon",
            r"\text{bolted, plate bending: } t \le 0.36 d \sqrt{f_{ub}/f_y}",
            r"\text{welded, stiffened in compression: } \varphi_{Cd} = 0.025 h_c/h_b",
            r"\text{welded, unstiffened: } \varphi_{Cd} = 0.015\ \text{rad}",
        ],
    },
    "mechanical/G-6505": {
        "group": "steel-joints",
        "slug": "g-6505-aisc-connection-classification",
        "featured_case": "G-6505-V1",
        "guidance": (
            "Use this to classify a beam-to-column connection as fully restrained, partially restrained or simple to the AISC 360-22 commentary on B3.4. Give the moment and rotation of the connection at service loads, and the beam length and second moment of area. Optionally give the connection strength and the beam's plastic moment, and the rotation capacity."
        ),
        "formulas_latex": [
            r"K_s = M_s/\theta_s",
            r"K_s L/EI \ge 20: \ \text{fully restrained}; \quad K_s L/EI \le 2: \ \text{simple}",
            r"M_n < 0.2 M_p: \ \text{no flexural strength}",
            r"\theta_u \ge 0.03\ \text{rad without an accurate analysis}",
        ],
    },
    "mechanical/G-2505": {
        "group": "steel-columns",
        "slug": "g-2505-aisc-alignment-chart-adjusted",
        "featured_case": "G-2505-V1",
        "guidance": (
            "Use this to find the effective length factor K of a column in a moment frame from the alignment chart equations with the adjustments to G in the AISC 360-22 commentary on appendix 7. Enter each column and girder that frames rigidly into the top joint (1) and the bottom joint (2), with its second moment of area and length. For columns give αP_r/P_ns to apply the inelastic reduction τ_b; for girders give the far-end condition, M_F/M_N in sway frames and Q/Q_cr for axial load. A footing can be set to G = 10 (pinned) or G = 1 (fixed)."
        ),
        "formulas_latex": [
            r"G = \dfrac{\Sigma(\tau_b EI/L)_{\mathrm{col}}}{\Sigma(EI/L)'_g}",
            r"\tau_b = 1 \ (\alpha P_r/P_{ns} \le 0.5), \quad \tau_b = 4\dfrac{\alpha P_r}{P_{ns}}\left(1 - \dfrac{\alpha P_r}{P_{ns}}\right)",
            r"\text{braced: far end fixed} \times 2, \ \text{pinned} \times 1.5",
            r"\text{sway: fixed} \times \tfrac{2}{3}, \ \text{pinned} \times \tfrac{1}{2}, \ L'_g = L_g(2 - M_F/M_N)",
            r"\text{girder axial load: } (EI/L)_g \times (1 - Q/Q_{cr})",
            r"\text{footing: } G = 10 \ \text{(not rigid)}, \quad G = 1.0 \ \text{(rigid)}",
        ],
    },
    "mechanical/G-2506": {
        "group": "steel-columns",
        "slug": "g-2506-aisc-story-effective-length",
        "featured_case": "G-2506-V1",
        "guidance": (
            "Use this to find the effective length factor K_2 of a column in a sway story that also carries leaning (gravity-only) columns, by one of the three approaches in the AISC 360-22 commentary on appendix 7: story stiffness, story buckling or LeMessurier's simplified formula. Give the total story load P_story and the data the chosen approach needs; the result also gives the elastic buckling load P_e2 where the approach defines it."
        ),
        "formulas_latex": [
            r"K_2 = \sqrt{\dfrac{P_{\mathrm{story}}}{R_M P_r}\dfrac{\pi^2 EI}{L^2}\dfrac{\Delta_H}{HL}}",
            r"K_2 \ge \sqrt{\dfrac{\pi^2 EI}{L^2}\dfrac{\Delta_H}{1.7 H_{\mathrm{col}} L}}, \quad R_M = 1 - 0.15\dfrac{P_{mf}}{P_{\mathrm{story}}}",
            r"P_{e2} = \dfrac{HL}{\Delta_H}\dfrac{P_r}{P_{\mathrm{story}}} R_M \le \dfrac{1.7 H_{\mathrm{col}} L}{\Delta_H}",
            r"K_2 = \sqrt{\dfrac{\pi^2 EI/L^2}{P_r}\dfrac{P_{\mathrm{story}}}{\Sigma P_{e,n2}}} \ge \sqrt{5/8}\,K_{n2}",
            r"P_{e2} = \dfrac{P_r}{P_{\mathrm{story}}}\Sigma P_{e,n2} \le \dfrac{1.6\pi^2 EI}{(K_{n2}L)^2}",
            r"K_2 = \left[1 + (1 - M_1/M_2)^4\right]\sqrt{1 + \tfrac{5}{6}\dfrac{P_{\mathrm{story}} - P_{mf}}{P_{mf}}}",
            r"\dfrac{\Sigma P_{ymf}}{HL/\Delta_H}\dfrac{P_{\mathrm{story}}}{P_{mf}} \le 0.45",
        ],
    },
    "mechanical/G-6315": {
        "group": "steel-joints",
        "slug": "g-6315-aisc-connecting-element-flexure",
        "featured_case": "G-6315-V1",
        "guidance": (
            "Use this to find the in-plane flexural strength of a connecting plate with one line of bolt holes, such as a shear tab or splice plate, to AISC 360-22 section J4.5. Give the plate thickness and depth, F_y and F_u, the number of bolts, their pitch and the hole width. It returns the lower of gross-section yielding and net-section rupture, with the exact Z_net, and the elastic check for deflection."
        ),
        "formulas_latex": [
            r"\text{LRFD: } M_c = \min(0.9 F_y Z_{\mathrm{gross}},\ 0.75 F_u Z_{\mathrm{net}})",
            r"\text{ASD: } M_c = \min(F_y Z_{\mathrm{gross}}/1.67,\ F_u Z_{\mathrm{net}}/2.00)",
            r"Z_{\mathrm{gross}} = td^2/4, \quad S_{\mathrm{gross}} = td^2/6",
            r"n \text{ odd: } Z_{\mathrm{net}} = \tfrac{1}{4} t (s - d'_h)(n^2 s + d'_h)",
            r"n \text{ even: } Z_{\mathrm{net}} = \tfrac{1}{4} t (s - d'_h) n^2 s",
        ],
    },
    "mechanical/G-8405": {
        "group": "steel-fire",
        "slug": "g-8405-steel-fire-retention-factors",
        "featured_case": "G-8405-P1",
        "guidance": (
            "Use this to find how much of its yield strength, proportional limit and elastic modulus carbon steel keeps at a given temperature, from AISC 360-22 table A-4.2.1 or EN 1993-1-2 table 3.1. Give the standard and the steel temperature; add the ambient F_y and E to get the reduced values. Between table rows the factors are interpolated linearly."
        ),
        "formulas_latex": [
            r"F_y(T) = k_y F_y, \quad F_p(T) = k_p F_y, \quad E(T) = k_E E",
            r"k = k_1 + (T - T_1)\dfrac{k_2 - k_1}{T_2 - T_1}",
        ],
    },
    "mechanical/G-8407": {
        "group": "steel-fire",
        "slug": "g-8407-en-critical-temperature",
        "featured_case": "G-8407-P1",
        "guidance": (
            "Use this to find the critical temperature of a carbon steel member in fire to EN 1993-1-2 clause 4.2.4: the uniform steel temperature at which it fails under its fire load. Give the degree of utilization μ_0 directly, as the fire design effect over the resistance at the start of the fire, or (for tension members and beams without lateral-torsional buckling) as η_fi. Add the steel temperature reached to get the margin."
        ),
        "formulas_latex": [
            r"\theta_{a,cr} = 39.19\ln\left[\dfrac{1}{0.9674\,\mu_0^{3.833}} - 1\right] + 482",
            r"\mu_0 = E_{fi,d}/R_{fi,d,0} \ge 0.013",
            r"\text{tension members, beams without LTB: } \mu_0 = \eta_{fi}",
        ],
    },
    "mechanical/G-8410": {
        "group": "steel-fire",
        "slug": "g-8410-en-fire-load-reduction",
        "featured_case": "G-8410-V1",
        "guidance": (
            "Use this to turn a normal-temperature design force into the design force for the fire situation, E_d,fi = η_fi·E_d, to EN 1993-1-2 clause 2.4.2. Give the characteristic permanent and leading variable actions, ψ_fi and the partial factors of the EN 1990 combination you used (6.10, or 6.10a and 6.10b)."
        ),
        "formulas_latex": [
            r"E_{d,fi} = \eta_{fi} E_d",
            r"(6.10)\!: \ \eta_{fi} = \dfrac{G_k + \psi_{fi} Q_{k,1}}{\gamma_G G_k + \gamma_{Q,1} Q_{k,1}}",
            r"(6.10a)\!: \ \eta_{fi} = \dfrac{G_k + \psi_{fi} Q_{k,1}}{\gamma_G G_k + \gamma_{Q,1} \psi_{0,1} Q_{k,1}}",
            r"(6.10b)\!: \ \eta_{fi} = \dfrac{G_k + \psi_{fi} Q_{k,1}}{\xi \gamma_G G_k + \gamma_{Q,1} Q_{k,1}}",
            r"\text{6.10a/6.10b: } \eta_{fi} = \text{smaller of the two}",
        ],
    },
    "mechanical/G-8402": {
        "group": "steel-fire",
        "slug": "g-8402-en-fire-section-factor",
        "featured_case": "G-8402-V1",
        "guidance": (
            "Use this to find the section factor of a steel member for fire heating to EN 1993-1-2 clause 4.2.5: A_m/V for an unprotected I section, RHS or CHS exposed on four or three sides, with its box value and the shadow factor k_sh, or A_p/V for contour or hollow (board) protection. Give the cross-section dimensions; the area and perimeter are worked out, including root fillets."
        ),
        "formulas_latex": [
            r"A_m/V = \dfrac{\text{exposed perimeter}}{A}, \quad \text{three sides: perimeter} - b",
            r"[A_m/V]_b = \dfrac{2(b + h)}{A}, \quad \text{three sides: } \dfrac{2h + b}{A}",
            r"\text{I section: } k_{sh} = 0.9\dfrac{[A_m/V]_b}{A_m/V}",
            r"\text{other: } k_{sh} = \dfrac{[A_m/V]_b}{A_m/V}; \quad \text{convex, all sides: } k_{sh} = 1",
            r"\text{contour: } A_p/V = A_m/V; \quad \text{hollow: } A_p/V = [A_m/V]_b",
            r"A = 2bt_f + (h - 2t_f)t_w + (4 - \pi)r^2",
            r"P = 2h + 4b - 2t_w + (2\pi - 8)r",
        ],
    },
    "mechanical/G-8408": {
        "group": "steel-fire",
        "slug": "g-8408-en-fire-member-resistance",
        "featured_case": "G-8408-V1",
        "guidance": (
            "Use this to find the design resistance of a class 1, 2 or 3 steel member at a uniform temperature in fire to EN 1993-1-2 clause 4.2.3: tension, flexural buckling, bending of the cross-section with the adaptation factors κ_1 and κ_2, or lateral-torsional buckling. Give the steel temperature, f_y and the section data for the check; λ̄_LT and buckling lengths in fire are inputs."
        ),
        "formulas_latex": [
            r"N_{fi,\theta,Rd} = k_{y,\theta} N_{Rd}\,\gamma_{M0}/\gamma_{M,fi}",
            r"N_{b,fi,t,Rd} = \chi_{fi} A k_{y,\theta} f_y/\gamma_{M,fi}",
            r"\chi_{fi} = \dfrac{1}{\varphi_\theta + \sqrt{\varphi_\theta^2 - \bar{\lambda}_\theta^2}}, \quad \varphi_\theta = \tfrac{1}{2}(1 + \alpha\bar{\lambda}_\theta + \bar{\lambda}_\theta^2), \quad \alpha = 0.65\sqrt{235/f_y}",
            r"\bar{\lambda}_\theta = \bar{\lambda}\sqrt{k_{y,\theta}/k_{E,\theta}}, \quad \bar{\lambda} = \dfrac{l_{fi}/i}{\pi\sqrt{E/f_y}}",
            r"M_{fi,t,Rd} = \dfrac{k_{y,\theta} M_{Rd}\,(\gamma_{M0}/\gamma_{M,fi})}{\kappa_1\kappa_2} \le M_{Rd}",
            r"M_{b,fi,t,Rd} = \chi_{LT,fi} W_y k_{y,\theta,com} f_y/\gamma_{M,fi}, \quad \bar{\lambda}_{LT,\theta,com} = \bar{\lambda}_{LT}\sqrt{k_{y,\theta,com}/k_{E,\theta,com}}",
        ],
    },
    "mechanical/G-8412": {
        "group": "steel-fire",
        "slug": "g-8412-aisc-fire-simple-method",
        "featured_case": "G-8412-V1",
        "guidance": (
            "Use this to find the design strength of a steel member at elevated temperature by the simple method of AISC 360-22 appendix 4.2.4d: tension yielding, flexural buckling of a column, or lateral-torsional buckling of a doubly symmetric I beam. Give the steel temperature (above 200 °C), F_y and the section data for the check; properties at temperature come from table A-4.2.1."
        ),
        "formulas_latex": [
            r"\text{tension: } P_n(T) = F_y(T) A_g",
            r"F_{cr}(T) = \left[0.42^{\sqrt{F_y(T)/F_e(T)}}\right] F_y(T)",
            r"F_e(T) = \dfrac{\pi^2 E(T)}{(L_c/r)^2}",
            r"L_b \le L_r(T)\!: \ M_n(T) = C_b\{M_r(T) + [M_p(T) - M_r(T)]X\} \le M_p(T)",
            r"X = \left[1 - \dfrac{L_b}{L_r(T)}\right]^{c_x}",
            r"L_b > L_r(T)\!: \ M_n(T) = F_{cr}(T) S_x \le M_p(T)",
            r"F_{cr}(T) = \dfrac{C_b\pi^2 E(T)}{(L_b/r_{ts})^2}\sqrt{1 + 0.078\dfrac{Jc}{S_x h_o}\left(\dfrac{L_b}{r_{ts}}\right)^2}",
            r"L_r(T) = 1.95 r_{ts}\dfrac{E(T)}{F_L(T)}\sqrt{j + \sqrt{j^2 + 6.76\left[\dfrac{F_L(T)}{E(T)}\right]^2}}, \quad j = \dfrac{Jc}{S_x h_o}",
            r"M_r(T) = F_L(T) S_x, \quad F_L(T) = F_y(k_p - 0.3k_y), \quad M_p(T) = F_y(T) Z_x",
            r"c_x = 0.6 + T/250 \le 3.0\ (T\ \text{in}\ ^\circ\mathrm{C}), \quad \phi = 0.90",
        ],
    },
    "mechanical/G-8401": {
        "group": "steel-fire",
        "slug": "g-8401-en-fire-curves",
        "featured_case": "G-8401-V1",
        "guidance": (
            "Use this to find the gas temperature of a fire at a given time to EN 1991-1-2: the standard (ISO 834), external or hydrocarbon nominal curve, or the annex A parametric curve of a compartment from the opening factor O, the thermal inertia b of the boundary and the fire load density q_t,d. Give the member surface temperature as well to get the net convective and radiative heat flux to it."
        ),
        "formulas_latex": [
            r"\text{standard: } \theta_g = 20 + 345\log_{10}(8t + 1), \quad \alpha_c = 25\ \mathrm{W/m^2K}",
            r"\text{external: } \theta_g = 660(1 - 0.687e^{-0.32t} - 0.313e^{-3.8t}) + 20, \quad \alpha_c = 25",
            r"\text{hydrocarbon: } \theta_g = 1080(1 - 0.325e^{-0.167t} - 0.675e^{-2.5t}) + 20, \quad \alpha_c = 50",
            r"\theta_g = 20 + 1325(1 - 0.324e^{-0.2t^*} - 0.204e^{-1.7t^*} - 0.472e^{-19t^*})",
            r"t^* = t\,\Gamma, \quad \Gamma = \dfrac{(O/b)^2}{(0.04/1160)^2} \quad (t\ \text{in h})",
            r"t_{max} = \max(0.2\cdot10^{-3} q_{t,d}/O;\ t_{lim}); \quad t_{max} = t_{lim}\!: \ t^* = t\,\Gamma_{lim}",
            r"\Gamma_{lim} = \dfrac{(O_{lim}/b)^2}{(0.04/1160)^2}, \quad O_{lim} = 0.1\cdot10^{-3} q_{t,d}/t_{lim}",
            r"\Gamma_{lim} \times k \quad \text{if}\ O > 0.04,\ q_{t,d} < 75\ \text{and}\ b < 1160",
            r"k = 1 + \left(\dfrac{O}{0.04} - 1\right)\left(\dfrac{q_{t,d}}{75} - 1\right)\left(1 - \dfrac{b}{1160}\right)",
            r"t^*_{max} \le 0.5\!: \ \theta_g = \theta_{max} - 625(t^* - t^*_{max} x)",
            r"0.5 < t^*_{max} < 2\!: \ \theta_g = \theta_{max} - 250(3 - t^*_{max})(t^* - t^*_{max} x)",
            r"t^*_{max} \ge 2\!: \ \theta_g = \theta_{max} - 250(t^* - t^*_{max} x)",
            r"t^*_{max} = (0.2\cdot10^{-3} q_{t,d}/O)\,\Gamma, \quad x = 1\ \text{or}\ t_{lim}\Gamma/t^*_{max}",
            r"h_{net} = \alpha_c(\theta_g - \theta_m) + \Phi\varepsilon_m\varepsilon_f\sigma[(\theta_r + 273)^4 - (\theta_m + 273)^4]",
        ],
    },
    "mechanical/G-8403": {
        "group": "steel-fire",
        "slug": "g-8403-en-unprotected-steel-heating",
        "featured_case": "G-8403-V2",
        "guidance": (
            "Use this to find the temperature of an unprotected steel member after a given time in a standard, external or hydrocarbon fire, by the step-by-step method of EN 1993-1-2 clause 4.2.5.1. Give the section factor A_m/V (and k_sh for I-sections) and the exposure time; add a critical temperature to get the time at which it is reached."
        ),
        "formulas_latex": [
            r"\Delta\theta_{a,t} = k_{sh}\dfrac{A_m/V}{c_a\rho_a}\,h_{net,d}\,\Delta t, \quad \Delta t \le 5\ \mathrm{s}, \quad A_m/V \ge 10\ \mathrm{m^{-1}}",
            r"h_{net,d} = \alpha_c(\theta_g - \theta_a) + \Phi\varepsilon_m\varepsilon_f\sigma[(\theta_g + 273)^4 - (\theta_a + 273)^4]",
            r"k_{sh} = 0.9\dfrac{[A_m/V]_b}{A_m/V}\ \text{(I-sections)}, \quad k_{sh} = \dfrac{[A_m/V]_b}{A_m/V}\ \text{(other)}",
            r"c_a = c_a(\theta_a)\ \text{(EN 1993-1-2 3.4.1.2)}, \quad \rho_a = 7850\ \mathrm{kg/m^3}",
            r"\theta_g\ \text{from EN 1991-1-2 (3.4) to (3.6)}, \quad \alpha_c = 25,\ 25\ \text{or}\ 50\ \mathrm{W/m^2K}",
        ],
    },
    "mechanical/G-8406": {
        "group": "steel-fire",
        "slug": "g-8406-en-steel-thermal-properties",
        "featured_case": "G-8406-V1",
        "guidance": (
            "Use this to find the thermal properties of carbon steel at a temperature between 20 °C and 1200 °C to EN 1993-1-2 clause 3.4: relative thermal elongation, specific heat and thermal conductivity, with the unit mass, thermal diffusivity and the free elongation of a member of given length."
        ),
        "formulas_latex": [
            r"\Delta l/l = 1.2\cdot10^{-5}\theta_a + 0.4\cdot10^{-8}\theta_a^2 - 2.416\cdot10^{-4} \quad (20 \le \theta_a < 750)",
            r"\Delta l/l = 1.1\cdot10^{-2}\ (750\text{ to }860); \quad 2\cdot10^{-5}\theta_a - 6.2\cdot10^{-3}\ (860\text{ to }1200)",
            r"c_a = 425 + 0.773\theta_a - 1.69\cdot10^{-3}\theta_a^2 + 2.22\cdot10^{-6}\theta_a^3 \quad (20 \le \theta_a < 600)",
            r"c_a = 666 + \dfrac{13002}{738 - \theta_a} \quad (600 \le \theta_a < 735)",
            r"c_a = 545 + \dfrac{17820}{\theta_a - 731}\ (735 \le \theta_a < 900); \quad c_a = 650\ (900\text{ to }1200)",
            r"\lambda_a = 54 - 3.33\cdot10^{-2}\theta_a\ (20 \le \theta_a < 800); \quad \lambda_a = 27.3\ (800\text{ to }1200)",
            r"\rho_a = 7850\ \mathrm{kg/m^3}, \quad a = \dfrac{\lambda_a}{\rho_a c_a}, \quad \Delta l = (\Delta l/l)\,l",
        ],
    },
    "mechanical/G-8404": {
        "group": "steel-fire",
        "slug": "g-8404-en-protected-steel-heating",
        "featured_case": "G-8404-V2",
        "guidance": (
            "Use this to find the temperature of a steel member insulated by a fire protection material (board or spray) after a given time in a standard, external or hydrocarbon fire, by equation (4.27) of EN 1993-1-2 clause 4.2.5.2. Give A_p/V, the protection thickness and its λ_p, c_p and ρ_p from the product assessment; add a critical temperature for the time it is reached."
        ),
        "formulas_latex": [
            r"\Delta\theta_{a,t} = \dfrac{\lambda_p A_p/V\,(\theta_{g,t} - \theta_{a,t})}{d_p c_a \rho_a (1 + \varphi/3)}\Delta t - (e^{\varphi/10} - 1)\Delta\theta_{g,t}",
            r"\Delta\theta_{a,t} \ge 0\ \text{if}\ \Delta\theta_{g,t} > 0, \quad \Delta t \le 30\ \mathrm{s}",
            r"\varphi = \dfrac{c_p \rho_p}{c_a \rho_a} d_p A_p/V",
            r"c_a = c_a(\theta_a)\ \text{(EN 1993-1-2 3.4.1.2)}, \quad \rho_a = 7850\ \mathrm{kg/m^3}",
            r"\theta_g\ \text{from EN 1991-1-2 (3.4), (3.5) or (3.6)}",
        ],
    },
    "mechanical/G-8411": {
        "group": "steel-fire",
        "slug": "g-8411-en-protection-thickness",
        "featured_case": "G-8411-V1",
        "guidance": (
            "Use this to find the thickness of a fire protection material needed to keep an insulated steel member at or below its critical temperature for a required fire resistance time (for example R60, R90), by solving equation (4.27) of EN 1993-1-2 clause 4.2.5.2 for d_p. Give A_p/V, the time, the critical temperature and λ_p, c_p and ρ_p of the product."
        ),
        "formulas_latex": [
            r"\text{find } d_p: \ \theta_a(t_{fi,requ}; d_p) = \theta_{a,cr} \quad (0.1 \le d_p \le 200\ \mathrm{mm})",
            r"\Delta\theta_{a,t} = \dfrac{\lambda_p A_p/V\,(\theta_{g,t} - \theta_{a,t})}{d_p c_a \rho_a (1 + \varphi/3)}\Delta t - (e^{\varphi/10} - 1)\Delta\theta_{g,t}",
            r"\varphi = \dfrac{c_p \rho_p}{c_a \rho_a} d_p A_p/V, \quad \Delta\theta_{a,t} \ge 0\ \text{if}\ \Delta\theta_{g,t} > 0, \quad \Delta t \le 30\ \mathrm{s}",
        ],
    },
    "mechanical/G-8416": {
        "group": "steel-fire",
        "slug": "g-8416-en-equivalent-fire-time",
        "featured_case": "G-8416-V1",
        "guidance": (
            "Use this to convert the design fire load of a compartment into an equivalent time of standard fire exposure t_e,d by EN 1991-1-2 annex F, and to check it against the standard fire resistance t_fi,d of the members. Give q_f,d, the member material, and either the compartment height and opening ratios (F.3) or, for small rooms, the opening factor (F.4)."
        ),
        "formulas_latex": [
            r"t_{e,d} = q_{f,d} k_b w_f k_c\ [\mathrm{min}], \quad t_{e,d} < t_{fi,d}",
            r"k_c = 1.0\ \text{(concrete, protected steel)}, \quad k_c = 13.7\,O\ \text{(unprotected steel)}",
            r"k_b = 0.07\ (b < 720\ \text{or not assessed}); \ 0.055\ (b \le 2500); \ 0.04\ (b > 2500)",
            r"w_f = (6.0/H)^{0.3}\left[0.62 + \dfrac{90(0.4 - \alpha_v)^4}{1 + b_v \alpha_h}\right] \ge 0.5",
            r"b_v = 12.5(1 + 10\alpha_v - \alpha_v^2) \ge 10, \quad 0.025 \le \alpha_v \le 0.25",
            r"A_f < 100\ \mathrm{m^2},\ \text{no roof openings: } w_f = O^{-1/2} A_f/A_t",
        ],
    },
    "mechanical/G-2303": {
        "group": "steel-columns",
        "slug": "g-2303-gb-compression-section-class",
        "featured_case": "G-2303-V1",
        "guidance": (
            "Use this to find the section class a, b, c or d about each axis of an axially compressed member to GB 50017 tables 7.2.1-1 (t < 40 mm) and 7.2.1-2 (t ≥ 40 mm). Give the section type, plate thickness and steel grade, plus b/h for rolled I or H sections, the flange edge preparation for welded sections and the plate ratio for boxes; add slenderness to get φ."
        ),
        "formulas_latex": [
            r"\text{class from table 7.2.1-1}\ (t < 40\ \mathrm{mm})\ \text{or 7.2.1-2}\ (t \ge 40\ \mathrm{mm})",
            r"a^* = b\ (\mathrm{Q235}),\ a\ (\mathrm{Q345{-}Q460}); \quad b^* = c\ (\mathrm{Q235}),\ b\ (\mathrm{Q345{-}Q460})",
            r"\lambda_n = \dfrac{\lambda}{\pi}\sqrt{f_y/E}, \quad \varphi\ \text{from appendix D}",
        ],
    },
    "mechanical/G-3207": {
        "group": "steel-beams",
        "slug": "g-3207-gb-channel-cantilever-stability",
        "featured_case": "G-3207-V3",
        "guidance": (
            "Use this to find the overall stability factor φ_b of a simply supported rolled channel beam (GB 50017 C.0.3) or of a doubly symmetric I-section cantilever with β_b from table C.0.4 (C.0.4), with the replacement φ_b' when above 0.6 and the check M_x/(φ_b W_x f) ≤ 1."
        ),
        "formulas_latex": [
            r"\text{channel: } \varphi_b = \dfrac{570\,b\,t}{l_1 h}\varepsilon_k^2",
            r"\text{cantilever: } \varphi_b = \beta_b\dfrac{4320}{\lambda_y^2}\cdot\dfrac{Ah}{W_x}\sqrt{1 + \left(\dfrac{\lambda_y t_1}{4.4h}\right)^2}\varepsilon_k^2",
            r"\beta_b = a + b\,\xi, \quad \xi = \dfrac{l_1 t_1}{b_1 h}, \quad 0.60 \le \xi \le 3.10",
            r"\varphi_b > 0.6\!: \ \varphi_b' = 1.07 - \dfrac{0.282}{\varphi_b} \le 1.0; \quad \dfrac{M_x}{\varphi_b W_x f} \le 1.0",
        ],
    },
    "mechanical/G-3209": {
        "group": "steel-beams",
        "slug": "g-3209-gb-biaxial-beam-stability",
        "featured_case": "G-3209-V1",
        "guidance": (
            "Use this to check the overall stability of an H-section or I-section beam bent about both principal axes to GB 50017 clause 6.2.3. Give M_x, M_y, W_x, W_y, the strong-axis stability factor φ_b from appendix C, γ_y and f."
        ),
        "formulas_latex": [
            r"\dfrac{M_x}{\varphi_b W_x f} + \dfrac{M_y}{\gamma_y W_y f} \le 1.0",
        ],
    },
    "mechanical/G-1006": {
        "group": "steel-sections",
        "slug": "g-1006-aisc-lrfd-asd-conversion",
        "featured_case": "G-1006-V1",
        "guidance": (
            "Use this to turn a nominal strength R_n into the AISC 360 LRFD design strength φR_n and ASD allowable strength R_n/Ω, to get Ω = 1.5/φ from the Commentary calibration, and, with dead and live load effects, to see whether LRFD (1.2D + 1.6L) or ASD (D + L) is more demanding at that load ratio."
        ),
        "formulas_latex": [
            r"\text{LRFD: } R_u \le \phi R_n\ \text{(B3-1)}; \quad \text{ASD: } R_a \le R_n/\Omega\ \text{(B3-2)}",
            r"\phi R_n = 1.2D + 1.6L = 6D \quad \text{and} \quad R_n/\Omega = D + L = 4D \quad \text{at } L = 3D",
            r"\Omega = \dfrac{6D/\phi}{4D} = \dfrac{1.5}{\phi}\ \text{(C-B3-5)}",
            r"R_u = 1.2D + 1.6L; \quad R_a = D + L",
            r"\text{ratio} = \dfrac{R_a/(R_n/\Omega)}{R_u/(\phi R_n)} = \dfrac{\Omega\,\phi\,(D + L)}{1.2D + 1.6L}",
        ],
    },
    "mechanical/G-2001": {
        "group": "steel-columns",
        "slug": "g-2001-aisc-tension-slenderness",
        "featured_case": "G-2001-V1",
        "guidance": (
            "Use this to compare the slenderness L/r of a tension member with the limit of 300 suggested in the User Note to AISC 360 D1, and to get the smallest radius of gyration or longest length that meets it. The limit is advisory and not for rods or hangers; for a single angle use r_z. For GB 50017 use G-2307."
        ),
        "formulas_latex": [
            r"L/r \le 300 \quad \text{(suggested, D1 User Note; not for rods or hangers)}",
            r"r_{min} = L/300; \quad L_{max} = 300\,r",
        ],
    },
    "mechanical/G-3310": {
        "group": "steel-beams",
        "slug": "g-3310-aisc-max-unbraced-length",
        "featured_case": "G-3310-V1",
        "guidance": (
            "Use this to find the longest distance between lateral braces for a compact doubly symmetric I-shaped beam that must carry a given moment by AISC 360 F2, solving the inelastic or elastic lateral-torsional buckling equation for L_b; it also gives L_p, L_r and L_m. Check the chosen spacing with G-3001."
        ),
        "formulas_latex": [
            r"M_{n,req} = M_u/\phi_b\ (\phi_b = 0.90)\ \text{or}\ \Omega_b M_a\ (\Omega_b = 1.67) \le M_p = F_y Z_x",
            r"L_p = 1.76\, r_y \sqrt{E/F_y};\quad L_r\ \text{from (F2-6)}",
            r"M_{n,req}/C_b \ge 0.7 F_y S_x:",
            r"L_{b,max} = L_p + \frac{(M_p - M_{n,req}/C_b)(L_r - L_p)}{M_p - 0.7 F_y S_x} \ge L_p",
            r"\text{otherwise: } q = \frac{M_{n,req}}{S_x C_b \pi^2 E},\quad X = \frac{J}{S_x h_o}",
            r"u = \frac{0.078X + \sqrt{(0.078X)^2 + 4q^2}}{2q^2};\quad L_{b,max} = r_{ts}\sqrt{u}",
            r"L_m = L_p + \frac{(M_p - M_p/C_b)(L_r - L_p)}{M_p - 0.7 F_y S_x}",
        ],
    },
    "mechanical/G-1111": {
        "group": "steel-sections",
        "slug": "g-1111-aisc-resistance-factors",
        "featured_case": "G-1111-V1",
        "guidance": (
            "Use this to look up the LRFD resistance factor φ and the ASD safety factor Ω that AISC 360 gives for a limit state (tension, compression, flexure, shear, torsion, composite anchors, welds, bolts, slip, connecting elements, bearing, concentrated forces on webs) and to apply them to a nominal strength."
        ),
        "formulas_latex": [
            r"\text{LRFD: } R_u \le \phi R_n; \quad \text{ASD: } R_a \le R_n/\Omega",
            r"\phi,\ \Omega\ \text{from the section of AISC 360 that covers the limit state}",
        ],
    },
    "mechanical/G-1409": {
        "group": "steel-sections",
        "slug": "g-1409-round-tube-slenderness",
        "featured_case": "G-1409-V1",
        "guidance": (
            "Use this to compare the diameter-to-thickness limits of a circular hollow section in AISC 360 (table B4.1), EN 1993-1-1 (table 5.2) and GB 50017 (table 3.5.1, clause 7.3.1) for one D/t and yield strength, with the class or grade each code gives."
        ),
        "formulas_latex": [
            r"\text{AISC 360 compression: } \lambda_r = 0.11\,E/F_y",
            r"\text{AISC 360 flexure: } \lambda_p = 0.07\,E/F_y,\ \lambda_r = 0.31\,E/F_y",
            r"\text{AISC 360 F8 applies only for } D/t < 0.45\,E/F_y",
            r"\text{EN 1993-1-1: } \varepsilon^2 = 235/f_y; \quad \text{class 1, 2, 3: } d/t \le 50\varepsilon^2,\ 70\varepsilon^2,\ 90\varepsilon^2",
            r"\text{GB 50017: } \varepsilon_k^2 = 235/f_y; \quad \text{S1 to S4: } D/t \le 50,\ 70,\ 90,\ 100\,\varepsilon_k^2",
            r"\text{GB 50017 compression members: } D/t \le 100\,\varepsilon_k^2",
        ],
    },
    "mechanical/G-5210": {
        "group": "steel-beams",
        "slug": "g-5210-aisc-beam-bearing-plate",
        "featured_case": "G-5210-V1",
        "guidance": (
            "Use this to size a steel bearing plate under a beam end on a concrete wall or pier: concrete bearing by AISC 360 J8 (0.85 f'c A_1, raised by the square root of A_2/A_1 up to 2) and the plate thickness from the cantilever B/2 − k under the bearing pressure."
        ),
        "formulas_latex": [
            r"A_1 = BN; \quad P_p = 0.85 f'_c A_1 \sqrt{A_2/A_1} \le 1.7 f'_c A_1 \quad \text{(J8-1, J8-2)}",
            r"\text{LRFD: } \phi_c P_p,\ \phi_c = 0.65; \quad \text{ASD: } P_p/\Omega_c,\ \Omega_c = 2.31",
            r"f_p = R/(BN); \quad n = B/2 - k",
            r"\text{LRFD: } t_{min} = n\sqrt{\dfrac{2 f_p}{0.90 F_y}}; \quad \text{ASD: } t_{min} = n\sqrt{\dfrac{2 f_p \cdot 1.67}{F_y}}",
        ],
    },
    "mechanical/G-7001": {
        "group": "steel-cold-formed",
        "slug": "g-7001-en-cold-formed-corners",
        "featured_case": "G-7001-V1",
        "guidance": (
            "Use this to correct the area, second moment of area and warping constant of a cold-formed section computed with sharp corners for its rounded corners by EN 1993-1-3 clause 5.1, with the corner geometry of figure 5.1 and the conditions for neglecting the corners."
        ),
        "formulas_latex": [
            r"r_m = r + t/2; \quad g_r = r_m\left(\tan\dfrac{\phi}{2} - \sin\dfrac{\phi}{2}\right)",
            r"\delta = 0.43\,\dfrac{\sum r_j\,\phi_j/90^\circ}{\sum b_{p,i}} \quad (5.1\mathrm{d})",
            r"A_g \approx A_{g,sh}(1 - \delta); \quad I_g \approx I_{g,sh}(1 - 2\delta); \quad I_w \approx I_{w,sh}(1 - 4\delta)",
            r"\text{neglect for resistance if } r \le 5t \text{ and } r \le 0.10\,b_p; \quad \text{tests if } r > 0.04\,tE/f_y",
        ],
    },
    "mechanical/G-7002": {
        "group": "steel-cold-formed",
        "slug": "g-7002-en-cold-formed-yield",
        "featured_case": "G-7002-V1",
        "guidance": (
            "Use this to find the average yield strength f_ya of a cold-formed steel section raised by cold working, by EN 1993-1-3 expression (3.1), and whether f_ya or the basic yield strength f_yb applies to the check at hand."
        ),
        "formulas_latex": [
            r"f_{ya} = f_{yb} + (f_u - f_{yb})\dfrac{k\,n\,t^2}{A_g} \le \dfrac{f_u + f_{yb}}{2} \quad (3.1)",
            r"k = 7\ \text{(roll forming)},\ 5\ \text{(other methods)}",
            r"f_y = f_{ya}\ \text{for tension and for compression with } A_{eff} = A_g",
            r"f_y = f_{ya}\ \text{for bending with fully effective flanges}",
            r"f_y = f_{yb}\ \text{otherwise, or after heat treatment above } 580^\circ\mathrm{C}\ \text{for more than 1 h}",
        ],
    },
    "mechanical/G-7003": {
        "group": "steel-cold-formed",
        "slug": "g-7003-en-cold-formed-proportions",
        "featured_case": "G-7003-V1",
        "guidance": (
            "Use this to check a plane element of a cold-formed section against the maximum width-to-thickness ratios of EN 1993-1-3 table 5.1 and the lip proportions of clause 5.2(2) for design by calculation."
        ),
        "formulas_latex": [
            r"\text{no lip: } b/t \le 50; \quad \text{single lip: } b/t \le 60,\ c/t \le 50",
            r"\text{double lip: } b/t \le 90,\ c/t \le 60,\ d/t \le 50",
            r"\text{internal element: } b/t \le 500; \quad \text{web: } 45^\circ \le \phi \le 90^\circ,\ h/t \le 500\sin\phi",
            r"0.2 \le c/b \le 0.6\ (5.2\mathrm{a}); \quad 0.1 \le d/b \le 0.3\ (5.2\mathrm{b})",
        ],
    },
    "mechanical/G-7007": {
        "group": "steel-cold-formed",
        "slug": "g-7007-en-cold-formed-resistance",
        "featured_case": "G-7007-V9",
        "guidance": (
            "Use this for the cross-section resistances of a cold-formed steel member by EN 1993-1-3 clauses 6.1.2 to 6.1.6: tension, compression with the cold-working bonus when fully effective, bending with the elastic-plastic reserve, web shear with the shear buckling strength of table 6.1, and the torsion stress checks."
        ),
        "formulas_latex": [
            r"N_{t,Rd} = f_{ya}A_g/\gamma_{M0} \le F_{n,Rd} \quad (6.1)",
            r"N_{c,Rd} = A_{eff}f_{yb}/\gamma_{M0} \quad (A_{eff} < A_g) \quad (6.2)",
            r"N_{c,Rd} = A_g\left(f_{yb} + (f_{ya} - f_{yb})\,4\left(1 - \bar{\lambda}_e/\bar{\lambda}_{e0}\right)\right)/\gamma_{M0}",
            r"\le A_g f_{ya}/\gamma_{M0} \quad (A_{eff} = A_g) \quad (6.3)",
            r"M_{c,Rd} = W_{eff}f_{yb}/\gamma_{M0} \quad (W_{eff} < W_{el}) \quad (6.4)",
            r"M_{c,Rd} = f_{yb}\left(W_{el} + (W_{pl} - W_{el})\,4\left(1 - \bar{\lambda}_{e,max}/\bar{\lambda}_{e0}\right)\right)/\gamma_{M0}",
            r"\le W_{pl}f_{yb}/\gamma_{M0} \quad (6.5)",
            r"M_{c,Rd} = W_{el}f_{ya}/\gamma_{M0} \quad \text{if 6.1.4.1(2) is not met} \quad (6.6)",
            r"\bar{\lambda}_{e0} = 0.5 + \sqrt{0.25 - 0.055(3 + \psi)}\ \text{(internal)}, \quad 0.673\ \text{(outstand)}",
            r"\bar{\lambda}_{e0} = 0.673\ \text{(plane)}, \quad 0.65\ \text{(stiffened) for (6.3)}",
            r"V_{b,Rd} = \dfrac{h_w}{\sin\phi}\,t\,f_{bv}/\gamma_{M0} \quad (6.8)",
            r"\bar{\lambda}_w = 0.346\,\dfrac{s_w}{t}\sqrt{f_{yb}/E} \quad (6.10\mathrm{a})",
            r"\bar{\lambda}_w = 0.346\,\dfrac{s_d}{t}\sqrt{\dfrac{5.34f_{yb}}{k_\tau E}} \ge 0.346\,\dfrac{s_p}{t}\sqrt{f_{yb}/E} \quad (6.10\mathrm{b})",
            r"k_\tau = 5.34 + \dfrac{2.10}{t}\left(\dfrac{\Sigma I_s}{s_d}\right)^{1/3}",
            r"f_{bv} = 0.58f_{yb}\ (\bar{\lambda}_w \le 0.83); \quad 0.48f_{yb}/\bar{\lambda}_w\ (0.83 < \bar{\lambda}_w < 1.40)",
            r"f_{bv} = 0.67f_{yb}/\bar{\lambda}_w^2\ (\bar{\lambda}_w \ge 1.40), \text{ or } 0.48f_{yb}/\bar{\lambda}_w \text{ with support stiffening}",
            r"\sigma_{tot,Ed} \le f_{ya}/\gamma_{M0}; \quad \tau_{tot,Ed} \le \dfrac{f_{ya}}{\sqrt{3}\,\gamma_{M0}} \quad (6.11\mathrm{a,b})",
            r"\sqrt{\sigma_{tot,Ed}^2 + 3\tau_{tot,Ed}^2} \le 1.1\,f_{ya}/\gamma_{M0} \quad (6.11\mathrm{c})",
        ],
    },
    "mechanical/G-7008": {
        "group": "steel-cold-formed",
        "slug": "g-7008-en-web-crippling",
        "featured_case": "G-7008-V1",
        "guidance": (
            "Use this to find the web crippling resistance R_w,Rd of a cold-formed section under a local load or support reaction by EN 1993-1-3 6.1.7: a single web such as a channel or Z purlin (6.1.7.2), each web of sheeting, liner trays and hat sections (6.1.7.3), and webs with folded stiffeners (6.1.7.4)."
        ),
        "formulas_latex": [
            r"k = f_{yb}/228; \quad k_1 = 1.33 - 0.33k; \quad k_2 = 1.15 - 0.15r/t\ (0.50 \text{ to } 1.0)",
            r"k_3 = 0.7 + 0.3(\phi/90)^2; \quad k_4 = 1.22 - 0.22k; \quad k_5 = 1.06 - 0.06r/t \le 1.0",
            r"(6.15\mathrm{a})\ R_{w,Rd} = k_1k_2k_3\left[9.04 - \dfrac{h_w/t}{60}\right]\left[1 + 0.01\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.15\mathrm{b})\ k_1k_2k_3\left[5.92 - \dfrac{h_w/t}{132}\right]\left[1 + 0.01\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.15\mathrm{c})\ k_1k_2k_3\left[5.92 - \dfrac{h_w/t}{132}\right]\left[0.71 + 0.015\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.15\mathrm{d})\ k_3k_4k_5\left[14.7 - \dfrac{h_w/t}{49.5}\right]\left[1 + 0.007\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.15\mathrm{e})\ k_3k_4k_5\left[14.7 - \dfrac{h_w/t}{49.5}\right]\left[0.75 + 0.011\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.15\mathrm{f})\ k_1k_2k_3\left[6.66 - \dfrac{h_w/t}{64}\right]\left[1 + 0.01\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.15\mathrm{g})\ k_3k_4k_5\left[21.0 - \dfrac{h_w/t}{16.3}\right]\left[1 + 0.0013\dfrac{s_s}{t}\right]\dfrac{t^2f_{yb}}{\gamma_{M1}}",
            r"(6.16\mathrm{a})\ R_{w,Rd} = k_7\left[8.8 + 1.1\sqrt{s_s/t}\right]t^2f_{yb}/\gamma_{M1}",
            r"(6.16\mathrm{b})\ k_5^*k_6\left[13.2 + 2.87\sqrt{s_s/t}\right]t^2f_{yb}/\gamma_{M1}",
            r"(6.16\mathrm{c})\ k_{10}k_{11}\left[8.8 + 1.1\sqrt{s_s/t}\right]t^2f_{yb}/\gamma_{M1}",
            r"(6.16\mathrm{d})\ k_8k_9\left[13.2 + 2.87\sqrt{s_s/t}\right]t^2f_{yb}/\gamma_{M1}",
            r"k_5^* = 1.49 - 0.53k \ge 0.6; \quad k_6 = 0.88 - 0.12t/1.9; \quad k_9 = 0.82 + 0.15t/1.9",
            r"k_7 = 1 + \dfrac{h_w}{750t}\ (s_s/t < 150), \quad 1.20 \text{ otherwise}",
            r"k_8 = 1/k\ (s_s/t < 66.5), \quad \left(1.10 - \dfrac{h_w}{665t}\right)/k \text{ otherwise}",
            r"k_{10} = \left(0.98 - \dfrac{h_w}{865t}\right)/k; \quad k_{11} = 0.64 + 0.31t/1.9",
            r"(6.18)\ R_{w,Rd} = \alpha t^2\sqrt{f_{yb}E}\left(1 - 0.1\sqrt{r/t}\right)\left[0.5 + \sqrt{0.02\,l_a/t}\right]",
            r"\qquad \times \left[2.4 + (\phi/90)^2\right]/\gamma_{M1} \text{ per web}",
            r"l_a = 10 \text{ mm (category 1)};\ l_a \le 200 \text{ mm}",
            r"\text{Category 2: } l_a = s_s\ (\beta_V \le 0.2),\ 10 \text{ mm}\ (\beta_V \ge 0.3), \text{ linear between}",
            r"\beta_V = \dfrac{|V_{Ed,1}| - |V_{Ed,2}|}{|V_{Ed,1}| + |V_{Ed,2}|}",
            r"\alpha = 0.075,\ 0.057 \text{ (cat. 1)};\ 0.15,\ 0.115 \text{ (cat. 2) for sheeting, liner trays}",
            r"(6.22)\ \kappa_{a,s} = 1.45 - 0.05\,e_{max}/t \le 0.95 + 35000\,t^2 e_{min}/(b_d^2 s_p)",
        ],
    },
    "mechanical/G-7009": {
        "group": "steel-cold-formed",
        "slug": "g-7009-en-moment-bearing-interaction",
        "featured_case": "G-7009-V1",
        "guidance": (
            "Use this to check a cold-formed beam where a bending moment and a local load or support reaction act together, as over an interior support of a continuous purlin or sheet, by EN 1993-1-3 clause 6.1.11."
        ),
        "formulas_latex": [
            r"M_{Ed}/M_{c,Rd} \le 1 \quad (6.28\mathrm{a})",
            r"F_{Ed}/R_{w,Rd} \le 1 \quad (6.28\mathrm{b})",
            r"\dfrac{M_{Ed}}{M_{c,Rd}} + \dfrac{F_{Ed}}{R_{w,Rd}} \le 1.25 \quad (6.28\mathrm{c})",
        ],
    },
    "mechanical/G-2204": {
        "group": "steel-columns",
        "slug": "g-2204-en-torsional-critical-force",
        "featured_case": "G-2204-V1",
        "guidance": (
            "Use this to find the elastic critical forces of an open-section compression member for torsional buckling (6.33) and, for sections with one axis of symmetry, torsional-flexural buckling (6.35) of EN 1993-1-3, with the slenderness λ̄_T of EN 1993-1-1 6.3.1.4."
        ),
        "formulas_latex": [
            r"i_0^2 = i_y^2 + i_z^2 + y_0^2 + z_0^2 \quad (6.33\mathrm{b})",
            r"N_{cr,T} = \dfrac{1}{i_0^2}\left(G I_t + \dfrac{\pi^2 E I_w}{l_T^2}\right) \quad (6.33\mathrm{a})",
            r"N_{cr,y} = \dfrac{\pi^2 E I_y}{l_y^2}; \quad N_{cr,z} = \dfrac{\pi^2 E I_z}{l_z^2}",
            r"\beta = 1 - \left(y_0/i_0\right)^2",
            r"N_{cr,TF} = \dfrac{N_{cr,y}}{2\beta}\left[1 + \dfrac{N_{cr,T}}{N_{cr,y}}\right.",
            r"\left. - \sqrt{\left(1 - \dfrac{N_{cr,T}}{N_{cr,y}}\right)^2 + 4\left(\dfrac{y_0}{i_0}\right)^2\dfrac{N_{cr,T}}{N_{cr,y}}}\,\right] \quad (6.35)",
            r"\text{doubly symmetric: } N_{cr} = \min(N_{cr,y},\, N_{cr,z},\, N_{cr,T}) \quad (6.34)",
            r"\bar{\lambda}_T = \sqrt{A_{eff} f_y / N_{cr}}, \quad N_{cr} = N_{cr,TF} \le N_{cr,T}",
        ],
    },
    "mechanical/G-7010": {
        "group": "steel-cold-formed",
        "slug": "g-7010-en-cold-formed-buckling",
        "featured_case": "G-7010-V1",
        "guidance": (
            "Use this for the flexural, torsional or torsional-flexural buckling resistance of a cold-formed compression member, or the lateral-torsional buckling resistance of a cold-formed beam, with the buckling curve of EN 1993-1-3 table 6.3 and the reduction factor of EN 1993-1-1 6.3."
        ),
        "formulas_latex": [
            r"\text{Table 6.3: closed built-up } b\ (f_{yb}) \text{ or } c\ (f_{ya}); \text{ I built-up } a\ (y\text{-}y),\ b\ (z\text{-}z)",
            r"\text{Table 6.3: C and Z } b; \text{ angles, T and other } c; \text{ torsional modes: curve for } z\text{-}z",
            r"\text{Lateral-torsional buckling: curve } b \ (6.2.4)",
            r"\alpha = 0.21\ (a),\ 0.34\ (b),\ 0.49\ (c)",
            r"\bar{\lambda} = \sqrt{A_{eff} f_y / N_{cr}}; \quad \Phi = 0.5\left[1 + \alpha(\bar{\lambda} - 0.2) + \bar{\lambda}^2\right]",
            r"\chi = \dfrac{1}{\Phi + \sqrt{\Phi^2 - \bar{\lambda}^2}} \le 1; \quad N_{b,Rd} = \chi A_{eff} f_y/\gamma_{M1}",
            r"\bar{\lambda}_{LT} = \sqrt{W_{eff} f_y / M_{cr}}; \quad \Phi_{LT} = 0.5\left[1 + \alpha_{LT}(\bar{\lambda}_{LT} - 0.2) + \bar{\lambda}_{LT}^2\right]",
            r"\chi_{LT} = \dfrac{1}{\Phi_{LT} + \sqrt{\Phi_{LT}^2 - \bar{\lambda}_{LT}^2}} \le 1; \quad M_{b,Rd} = \chi_{LT} W_{eff} f_y/\gamma_{M1}",
        ],
    },
    "mechanical/G-7011": {
        "group": "steel-cold-formed",
        "slug": "g-7011-en-cold-formed-interaction",
        "featured_case": "G-7011-V1",
        "guidance": (
            "Use this for the simplified check of a cold-formed member under axial compression and bending by EN 1993-1-3 expression (6.36), with the buckling resistances from G-7010."
        ),
        "formulas_latex": [
            r"\left(\dfrac{N_{Ed}}{N_{b,Rd}}\right)^{0.8} + \left(\dfrac{M_{Ed}}{M_{b,Rd}}\right)^{0.8} \le 1.0 \quad (6.36)",
        ],
    },
    "mechanical/G-7402": {
        "group": "steel-stainless",
        "slug": "g-7402-en-stainless-classification",
        "featured_case": "G-7402-V1",
        "guidance": (
            "Use this to classify a stainless steel plate element (internal, outstand, angle or tube) by the width-to-thickness limits of EN 1993-1-4 table 5.2 and, for class 4 elements, to find the effective width reduction factor rho of 5.2.3."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\dfrac{235}{f_y}\cdot\dfrac{E}{210000}}",
            r"\text{Internal: bending } 56.0\varepsilon,\ 58.2\varepsilon,\ 74.8\varepsilon; \text{ compression } 25.7\varepsilon,\ 26.7\varepsilon,\ 30.7\varepsilon",
            r"\text{Internal combined, } \alpha > 0.5: \dfrac{308\varepsilon}{13\alpha - 1},\ \dfrac{320\varepsilon}{13\alpha - 1}",
            r"\text{Internal combined, } \alpha \le 0.5: \dfrac{28\varepsilon}{\alpha},\ \dfrac{29.1\varepsilon}{\alpha}; \text{ class 3: } 15.3\varepsilon\sqrt{k_\sigma}",
            r"\text{Outstand compression, cold-formed: } 10\varepsilon,\ 10.4\varepsilon,\ 11.9\varepsilon",
            r"\text{Outstand compression, welded: } 9\varepsilon,\ 9.4\varepsilon,\ 11\varepsilon",
            r"\text{Outstand combined: tip in compression } /\alpha, \text{ tip in tension } /(\alpha\sqrt{\alpha})",
            r"\text{Outstand class 3 combined: } 18.1\varepsilon\sqrt{k_\sigma} \text{ (cold-formed), } 16.7\varepsilon\sqrt{k_\sigma} \text{ (welded)}",
            r"\text{Angles class 3: } h/t \le 11.9\varepsilon \text{ and } (b + h)/2t \le 9.1\varepsilon",
            r"\text{Tubes: bending } 50\varepsilon^2,\ 70\varepsilon^2,\ 280\varepsilon^2; \text{ compression } 50\varepsilon^2,\ 70\varepsilon^2,\ 90\varepsilon^2",
            r"\bar{\lambda}_p = \dfrac{\bar{b}/t}{28.4\,\varepsilon\sqrt{k_\sigma}}",
            r"\rho = \dfrac{0.772}{\bar{\lambda}_p} - \dfrac{0.125}{\bar{\lambda}_p^2} \le 1 \text{ (internal)} \quad (5.1)",
            r"\rho = \dfrac{1}{\bar{\lambda}_p} - \dfrac{0.231}{\bar{\lambda}_p^2} \le 1 \text{ (cold-formed outstand)} \quad (5.2)",
            r"\rho = \dfrac{1}{\bar{\lambda}_p} - \dfrac{0.242}{\bar{\lambda}_p^2} \le 1 \text{ (welded outstand)} \quad (5.3)",
        ],
    },
    "mechanical/G-7403": {
        "group": "steel-stainless",
        "slug": "g-7403-en-stainless-buckling",
        "featured_case": "G-7403-V1",
        "guidance": (
            "Use this for the flexural, torsional or torsional-flexural buckling resistance of a stainless steel compression member, or the lateral-torsional buckling resistance of a stainless steel beam, with the imperfection factors and plateau slenderness of EN 1993-1-4 5.4, amendment A2 of 2020 included."
        ),
        "formulas_latex": [
            r"\bar{\lambda} = \sqrt{A f_y / N_{cr}} \ (A_{eff} \text{ for class 4}) \quad (5.8,\ 5.9)",
            r"\varphi = 0.5\left[1 + \alpha(\bar{\lambda} - \bar{\lambda}_0) + \bar{\lambda}^2\right]; \quad \chi = \dfrac{1}{\varphi + \sqrt{\varphi^2 - \bar{\lambda}^2}} \le 1 \quad (5.6,\ 5.7)",
            r"\text{Table 5.3 (A2), } \alpha/\bar{\lambda}_0\text{: cold-formed angles, channels } 0.76/0.2 \text{; lipped } 0.49/0.2",
            r"\text{Cold-formed RHS } 0.49/0.3 \text{ (ferritic } 0.49/0.2\text{); CHS } 0.49/0.2",
            r"\text{Hot-finished RHS and CHS } 0.49/0.2 \text{ (ferritic } 0.34/0.2\text{)}",
            r"\text{Rolled and welded: } 0.49/0.2 \text{ (major axis), } 0.76/0.2 \text{ (minor axis)}",
            r"\text{Torsional, torsional-flexural: values of the minor axis}",
            r"\varphi_{LT} = 0.5\left[1 + \alpha_{LT}(\bar{\lambda}_{LT} - 0.4) + \bar{\lambda}_{LT}^2\right] \quad (5.11)",
            r"\bar{\lambda}_{LT} = \sqrt{W_y f_y / M_{cr}} \quad (5.12)",
            r"\chi_{LT} = \dfrac{1}{\varphi_{LT} + \sqrt{\varphi_{LT}^2 - \bar{\lambda}_{LT}^2}} \le 1 \quad (5.10)",
            r"\alpha_{LT} = 0.34 \text{ (cold-formed, hollow)},\ 0.76 \text{ (welded open and others)}",
            r"N_{b,Rd} = \chi A f_y/\gamma_{M1}; \quad M_{b,Rd} = \chi_{LT} W_y f_y/\gamma_{M1}",
        ],
    },
    "mechanical/G-7404": {
        "group": "steel-stainless",
        "slug": "g-7404-en-stainless-secant-modulus",
        "featured_case": "G-7404-V1",
        "guidance": (
            "Use this for the secant modulus of a stainless steel member at its serviceability stresses, for deflection calculations to EN 1993-1-4 4.2, with the exponent n of table 4.1."
        ),
        "formulas_latex": [
            r"E_{s,i} = \dfrac{E}{1 + 0.002\,\dfrac{E}{\sigma_{i,Ed,ser}}\left(\dfrac{\sigma_{i,Ed,ser}}{f_y}\right)^n} \quad (4.2)",
            r"E_{s,ser} = \dfrac{E_{s,1} + E_{s,2}}{2} \quad (4.1)",
            r"n \text{ from table 4.1 for the grade and rolling direction}",
        ],
    },
    "mechanical/G-3011": {
        "group": "steel-beams",
        "slug": "g-3011-aisc-unsymmetric-flexure",
        "featured_case": "G-3011-V1",
        "guidance": (
            "Use this for the flexural strength of an unsymmetrical shape other than a single angle, such as a Z section or an unequal-flange built-up beam, by AISC 360 section F12, with buckling stresses found by analysis."
        ),
        "formulas_latex": [
            r"M_n = F_n S_{min} \quad (\mathrm{F12\text{-}1})",
            r"\text{Yielding: } F_n = F_y \quad (\mathrm{F12\text{-}2})",
            r"\text{Lateral-torsional buckling: } F_n = F_{cr} \le F_y \quad (\mathrm{F12\text{-}3})",
            r"\text{Local buckling: } F_n = F_{cr} \le F_y \quad (\mathrm{F12\text{-}4})",
            r"\text{Z shapes: } F_{cr,LTB} = 0.5\,F_{cr} \text{ of the matching channel (user note)}",
            r"M_c = 0.90\,M_n \text{ (LRFD) or } M_n/1.67 \text{ (ASD)}",
        ],
    },
    "mechanical/G-5404": {
        "group": "steel-plates",
        "slug": "g-5404-en-hybrid-girder",
        "featured_case": "G-5404-V1",
        "guidance": (
            "Use this to check a hybrid plate girder, with flanges of a higher steel grade than the web, against EN 1993-1-5 4.3(6): the limit on f_yf/f_yw, the web stress limit and the effective web found with f_yf."
        ),
        "formulas_latex": [
            r"f_{yf}/f_{yw} \le \phi_h \ (\phi_h = 2.0 \text{ recommended}) \quad 4.3(6)",
            r"\sigma_{w,Ed} \le f_{yw} \quad 4.3(6)(\mathrm{a})",
            r"\varepsilon = \sqrt{235/f_{yf}}; \quad \bar{\lambda}_p = \dfrac{\bar{b}/t_w}{28.4\,\varepsilon\sqrt{k_\sigma}} \quad 4.3(6)(\mathrm{b}),\ 4.4(2)",
            r"\rho = 1 \text{ for } \bar{\lambda}_p \le 0.5 + \sqrt{0.085 - 0.055\psi}, \text{ else } \dfrac{\bar{\lambda}_p - 0.055(3 + \psi)}{\bar{\lambda}_p^2} \le 1",
            r"\Delta\sigma \text{ limit} = 1.5 f_{yf} \quad 4.3(8)",
        ],
    },
    "mechanical/G-6007": {
        "group": "steel-joints",
        "slug": "g-6007-aisc-doubler-plate",
        "featured_case": "G-6007-V1",
        "guidance": (
            "Use this to size a doubler plate for a column web panel zone that is too weak in shear by AISC 360 J10.6, or to check a chosen doubler, its share of the shear and the shear flow its edge welds carry (J10.9)."
        ),
        "formulas_latex": [
            r"R_{n,col} \text{ from J10-9 to J10-12 (see G-6001)}",
            r"\Delta R_n = R_r/0.90 - R_{n,col} \text{ (LRFD) or } 1.67 R_r - R_{n,col} \text{ (ASD)}",
            r"t_{dp,req} = \dfrac{\Delta R_n}{0.60\,F_{y,dp}\,d_c\,n_p}, \quad n_p = 1 \text{ or } 2",
            r"R_{n,dp} = 0.60\,F_{y,dp}\,d_c\,t_{dp}\,n_p; \quad R_c = \phi(R_{n,col} + R_{n,dp}) \text{ or } (R_{n,col} + R_{n,dp})/\Omega",
            r"q_w = \dfrac{R_r\,R_{n,dp}}{(R_{n,col} + R_{n,dp})\,n_p\,d_c}",
            r"C_{v1} = 1 \text{ when } h_{dp}/t_{dp} \le 1.10\sqrt{5.34E/F_{y,dp}} \quad (\mathrm{G2.1(b)})",
        ],
    },
    "mechanical/G-6107": {
        "group": "steel-joints",
        "slug": "g-6107-gb-reduced-beam-section",
        "featured_case": "G-6107-V1",
        "guidance": (
            "Use this to check the cut geometry of a dog-bone (reduced beam section) beam-to-column joint against GB 50017 17.3.8 and get the arc radius, the plastic hinge position, the reduced plastic modulus and the 0.80 moment factor for the reduced-section check."
        ),
        "formulas_latex": [
            r"a = (0.5 \sim 0.75)b_f; \quad b = (0.65 \sim 0.85)h_b; \quad c = (0.15 \sim 0.25)b_f",
            r"r = \dfrac{4c^2 + b^2}{8c} \quad \text{(figure 17.3.8)}",
            r"M_{RBS} = 0.80\,M_{end}; \text{ drift} \times 0.95; \text{ deflection} \times 0.90; \text{ stiffness} \times 0.90",
            r"W_{p,r} = W_p - 2c\,t_f\,(h_b - t_f); \quad \text{hinge at } a + b/2",
        ],
    },
    "mechanical/G-6203": {
        "group": "steel-joints",
        "slug": "g-6203-aisc-gusset-compression",
        "featured_case": "G-6203-V1",
        "guidance": (
            "Use this for the compressive strength of a gusset or other connecting plate by AISC 360 J4.4, on the Whitmore section found with a 30 degree spread, with P_n = F_y A_g for L_c/r up to 25 and chapter E above."
        ),
        "formulas_latex": [
            r"l_w = w + 2L_{conn}\tan 30^\circ \quad \text{(Whitmore width)}",
            r"A_g = l_w t; \quad r = t/\sqrt{12}; \quad L_c = KL",
            r"L_c/r \le 25: \ P_n = F_y A_g \quad (\mathrm{J4\text{-}6})",
            r"L_c/r > 25: \ F_e = \dfrac{\pi^2 E}{(L_c/r)^2}; \ F_{cr} = 0.658^{F_y/F_e} F_y \ (F_y/F_e \le 2.25) \text{ or } 0.877F_e",
            r"P_n = F_{cr} A_g; \quad P_c = 0.90\,P_n \text{ (LRFD) or } P_n/1.67 \text{ (ASD)}",
        ],
    },
    "mechanical/G-6313": {
        "group": "steel-joints",
        "slug": "g-6313-gb-cast-steel-joint",
        "featured_case": "G-6313-V1",
        "guidance": (
            "Use this to check a point of a cast steel joint by GB 50017 12.4.2: the von Mises equivalent of the three principal stresses against beta_f times f, with beta_f set by the signs of the stresses."
        ),
        "formulas_latex": [
            r"\sigma_{eq} = \sqrt{\tfrac{1}{2}\left[(\sigma_1 - \sigma_2)^2 + (\sigma_2 - \sigma_3)^2 + (\sigma_3 - \sigma_1)^2\right]} \le \beta_f f \quad (12.4.2)",
            r"\beta_f = 1.2 \text{ (all compressive)},\ 1.0 \text{ (all tensile, } \sigma_1 \le 1.1f),\ 1.1 \text{ otherwise}",
        ],
    },
    "mechanical/G-7508": {
        "group": "steel-composite",
        "slug": "g-7508-aisc-composite-inertia",
        "featured_case": "G-7508-V2",
        "guidance": (
            "Use this for the deflection stiffness of a composite beam with steel anchors by the AISC 360 commentary to I3.2: the lower bound moment of inertia I_LB, and for partial composite action the equivalent moment of inertia and effective section modulus."
        ),
        "formulas_latex": [
            r"Y_{ENA} = \dfrac{A_s d_3 + (\Sigma Q_n/F_y)(2d_3 + d_1)}{A_s + \Sigma Q_n/F_y} \quad (\mathrm{C\text{-}I3\text{-}2})",
            r"I_{LB} = I_s + A_s(Y_{ENA} - d_3)^2 + (\Sigma Q_n/F_y)(2d_3 + d_1 - Y_{ENA})^2 \quad (\mathrm{C\text{-}I3\text{-}1})",
            r"C_f = \min(A_s F_y,\ 0.85 f'_c A_c)",
            r"I_{equiv} = I_s + \sqrt{\Sigma Q_n/C_f}\,(I_{tr} - I_s) \quad (\mathrm{C\text{-}I3\text{-}3})",
            r"S_{eff} = S_s + \sqrt{\Sigma Q_n/C_f}\,(S_{tr} - S_s); \quad \Sigma Q_n/C_f \ge 0.25",
        ],
    },
    "mechanical/G-8001": {
        "group": "steel-systems",
        "slug": "g-8001-gb-deflection-limits",
        "featured_case": "G-8001-V3",
        "guidance": (
            "Use this for the allowable deflections of crane girders, platform beams, floor and roof beams, purlins and wall framing by GB 50017 Annex B.1, and to check calculated deflections against them."
        ),
        "formulas_latex": [
            r"[v_T] = l/k_T, \quad [v_Q] = l/k_Q \quad \text{(Table B.1.1; B.1.2: } l/2200)",
            r"\text{crane girders, } l > 12\text{ m: } 0.9\,[v_T]; \quad \text{cantilevers: } l = 2 \times \text{overhang}",
        ],
    },
    "mechanical/G-8302": {
        "group": "steel-beams",
        "slug": "g-8302-fatigue-check-screening",
        "featured_case": "G-8302-V3",
        "guidance": (
            "Use this to decide whether a steel member or connection needs a fatigue check: the cycle count of GB 50017 16.1.1 or AISC 360 Appendix 3.1, and whether the stress range is below the GB cut-off limit or the AISC threshold so that no further evaluation is needed."
        ),
        "formulas_latex": [
            r"\text{GB: } n \ge 5\times10^4; \quad \text{AISC: } n > 20\,000",
            r"\Delta\sigma = \sigma_{max} - \sigma_{min} \ \text{(welded)}, \quad \sigma_{max} - 0.7\sigma_{min} \ \text{(non-welded)}",
            r"\Delta\sigma < \gamma_t [\Delta\sigma_L]_{1\times10^8}; \quad \gamma_t = (25/t)^{0.25} \text{ or } (30/d)^{0.25}",
            r"\text{AISC: } \Delta\sigma < F_{TH}; \quad \sigma_{peak} \le 0.66 F_y",
        ],
    },
    "mechanical/G-1408": {
        "group": "steel-sections",
        "slug": "g-1408-gb-seismic-ductility-limits",
        "featured_case": "G-1408-V1",
        "guidance": (
            "Use this for the GB 50017 17.3.4 to 17.3.6 seismic requirements of a steel frame by ductility grade: the lowest width-to-thickness grade and axial and shear limits at the beam-end plastic zone, the lambda_n,b limit of slab-braced I-beams, column slenderness and the panel-zone lambda_n,s."
        ),
        "formulas_latex": [
            r"\text{beam end, grades V to I: } S5 \text{ to } S1",
            r"\text{IV, III: } N_{E2} \le 0.15Af,\ V_{pb} \le 0.5h_w t_w f_v; \quad \text{II, I: } f_y,\ f_{vy}",
            r"\lambda_{n,b} \le 0.25\ (\text{I, II}),\ 0.40\ (\text{III}),\ 0.55\ (\text{IV}),\ 0.80\ (\text{V})",
            r"N_p/(Af_y) \le 0.15: \ \lambda \le 180\ (\text{V}),\ 150\ (\text{IV}),\ 120\varepsilon_k\ (\text{I to III})",
            r"N_p/(Af_y) > 0.15: \ \lambda \le 125\,[1 - N_p/(Af_y)]\,\varepsilon_k",
            r"\lambda_{n,s} \le 0.4\ (\text{I, II}),\ 0.6\ (\text{III}),\ 0.8\ (\text{IV}),\ 1.2\ (\text{V})",
        ],
    },
    "mechanical/G-5303": {
        "group": "steel-plates",
        "slug": "g-5303-gb-bearing-stiffener",
        "featured_case": "G-5303-V1",
        "guidance": (
            "Use this to check a pair of plate bearing stiffeners of a beam by GB 50017 6.3.7: out-of-plane stability as a strut of length h_0 with 15 epsilon_k t_w of web each side, and the end bearing stress when the stiffener is planed to bear."
        ),
        "formulas_latex": [
            r"l_s = t_s + 2 \cdot 15\varepsilon_k t_w \ (\text{one side at a beam end}), \quad \varepsilon_k = \sqrt{235/f_y}",
            r"A = 2b_s t_s + (l_s - t_s)t_w; \quad I_z = \dfrac{t_s(2b_s + t_w)^3}{12} + \dfrac{(l_s - t_s)t_w^3}{12}",
            r"\lambda_z = h_0/i_z; \quad \dfrac{N}{\varphi A f} \le 1 \quad (7.2.1)",
            r"\sigma_{ce} = N/A_{ce} \le f_{ce}, \quad A_{ce} = 2(b_s - \text{cut})\,t_s",
        ],
    },
    "mechanical/G-8306": {
        "group": "steel-sections",
        "slug": "g-8306-gb-brittle-fracture-detailing",
        "featured_case": "G-8306-V2",
        "guidance": (
            "Use this to check the GB 50017 16.4 detailing rules against brittle fracture for steel structures working at or below -20 degrees C, such as weld toe clearance on gussets, transition radius, splice free length, cut edges, holes and weld grades."
        ),
        "formulas_latex": [
            r"T \le -20^\circ\mathrm{C}: \ \text{weld toes} \ge 2.5t; \ r \ge 60\text{ mm}; \ \text{splice free length} \ge 5t",
            r"T \le -20^\circ\mathrm{C}: \ \text{planed edges},\ \text{drilled holes},\ \text{butt welds grade} \ge 2",
            r"T \le -30^\circ\mathrm{C}: \ \text{solid-web, not hand-welded lattice members}",
        ],
    },
    "mechanical/G-9004": {
        "group": "steel-systems",
        "slug": "g-9004-en-truss-buckling-lengths",
        "featured_case": "G-9004-V1",
        "guidance": (
            "Use this for the buckling lengths of chords and web members of steel trusses and lattice girders by EN 1993-1-1 Annex BB.1, including hollow section members and the effective slenderness of angle web members."
        ),
        "formulas_latex": [
            r"\text{chords, webs out of plane: } L_{cr} = L",
            r"\text{I/H chords: } 0.9L \text{ in plane}, \ 1.0L \text{ out of plane}",
            r"\text{restrained webs: } 0.9L; \quad \text{hollow chords: } 0.9L",
            r"\text{hollow braces: } 1.0L \text{ bolted}, \ 0.75L \text{ welded}",
            r"\lambda_{eff,v} = 0.35 + 0.7\bar{\lambda}_v; \quad \lambda_{eff,y/z} = 0.50 + 0.7\bar{\lambda}_{y/z} \quad (\mathrm{BB.1})",
        ],
    },
    "mechanical/G-9005": {
        "group": "steel-systems",
        "slug": "g-9005-en-lattice-joint-eccentricity",
        "featured_case": "G-9005-V1",
        "guidance": (
            "Use this to check the eccentricity of a lattice girder joint against EN 1993-1-8 5.1.5 and share the eccentricity moment between the compression chord members, or between all members at the joint when outside the limits, by I/L."
        ),
        "formulas_latex": [
            r"-0.55d_0 \le e \le 0.25d_0 \ (5.1a), \quad -0.55h_0 \le e \le 0.25h_0 \ (5.1b); \quad L/h \ge 6",
            r"M_e = \Delta N_0 \, |e| \quad \text{(statics)}",
            r"\text{within: } M_i = M_e \dfrac{I_i/L_i}{\Sigma(I/L)_{chord}}",
            r"\text{outside: } M_i = M_e \dfrac{I_i/L_i}{\Sigma(I/L)_{all}}",
        ],
    },
    "mechanical/G-9610": {
        "group": "steel-sections",
        "slug": "g-9610-aisc-load-test-rating",
        "featured_case": "G-9610-V1",
        "guidance": (
            "Use this to rate the live load capacity of an existing steel floor or roof from a load test by AISC 360 Appendix 5.4, and to check the 10 percent limit on deformation growth during the one-hour hold."
        ),
        "formulas_latex": [
            r"\text{tested strength} = \text{test load} + D_{in\text{-}situ} = 1.2D + 1.6L",
            r"L = (\text{tested strength} - 1.2D)/1.6 \quad (L_r, S, R \text{ for roofs})",
            r"\delta_{end}/\delta_{start} - 1 \le 0.10 \quad \text{(1 h hold at maximum load)}",
        ],
    },
    "mechanical/G-8208": {
        "group": "steel-beams",
        "slug": "g-8208-en-crane-web-stresses",
        "featured_case": "G-8208-V1",
        "guidance": (
            "Use this for the local vertical compressive stress, local shear stress and eccentricity bending stress in the web of a crane runway beam under a wheel load on the top flange, by EN 1993-6 5.7."
        ),
        "formulas_latex": [
            r"\sigma_{oz,Ed} = \dfrac{F_{z,Ed}}{\ell_{eff}\, t_w} \quad (5.1)",
            r"\ell_{eff} = 3.25 (I_{rf}/t_w)^{1/3} \ | \ 3.25 ((I_r + I_{f,eff})/t_w)^{1/3} \ | \ 4.25(\ldots)^{1/3}",
            r"b_{eff} = b_{fr} + h_r + t_f \le b; \quad \tau_{oxz,Ed} = 0.2\,\sigma_{oz,Ed}",
            r"\sigma_{oz}(z) = \dfrac{F}{(\ell_{eff} + 2z)\, t_w}\left[1 - (z/h_w)^2\right]",
            r"\sigma_{T,Ed} = \dfrac{6 T_{Ed}}{a t_w^2}\, \eta \tanh\eta; \quad T_{Ed} = F_{z,Ed}\, e_y, \ e_y = \max(0.25 b_r, 0.5 t_w)",
            r"\eta = \left[\dfrac{0.75 a t_w^3}{I_t} \cdot \dfrac{\sinh^2(\pi h_w/a)}{\sinh(2\pi h_w/a) - 2\pi h_w/a}\right]^{0.5}",
        ],
    },
    "mechanical/G-8209": {
        "group": "steel-beams",
        "slug": "g-8209-en-bottom-flange-bending",
        "featured_case": "G-8209-V1",
        "guidance": (
            "Use this for the local bending stresses in the bottom flange of an I-section monorail or underslung crane beam under trolley wheels (EN 1993-6 5.8), and for the flange resistance to the wheel load (6.7)."
        ),
        "formulas_latex": [
            r"\mu = 2n/(b - t_w) \quad (5.7)",
            r"\sigma_{ox,Ed} = c_x F_{z,Ed}/t_1^2; \quad \sigma_{oy,Ed} = c_y F_{z,Ed}/t_1^2; \quad c_{y2} = 0 \quad (5.5),\ (5.6)",
            r"\text{parallel: } c_{x0} = 0.050 - 0.580\mu + 0.148e^{3.015\mu}",
            r"\text{parallel: } c_{x1} = 2.230 - 1.490\mu + 1.390e^{-18.33\mu}",
            r"\text{parallel: } c_{x2} = 0.730 - 1.580\mu + 2.910e^{-6.000\mu}",
            r"\text{parallel: } c_{y0} = -2.110 + 1.977\mu + 0.0076e^{6.530\mu}",
            r"\text{parallel: } c_{y1} = 10.108 - 7.408\mu - 10.108e^{-1.364\mu}",
            r"\text{taper: } c_{x0} = -0.981 - 1.479\mu + 1.120e^{1.322\mu}",
            r"\text{taper: } c_{x1} = 1.810 - 1.150\mu + 1.060e^{-7.700\mu}",
            r"\text{taper: } c_{x2} = 1.990 - 2.810\mu + 0.840e^{-4.690\mu}",
            r"\text{taper: } c_{y0} = -1.096 + 1.095\mu + 0.192e^{-6.000\mu}",
            r"\text{taper: } c_{y1} = 3.965 - 4.835\mu - 3.965e^{-2.675\mu}",
            r"\sigma_{oy,end,Ed} = (5.6 - 3.225\mu - 2.8\mu^3)\, F_{z,Ed}/t_f^2 \quad (5.8)",
            r"F_{f,Rd} = \dfrac{\ell_{eff} t_f^2 f_y/\gamma_{M0}}{4m}\left[1 - \left(\dfrac{\sigma_{f,Ed}}{f_y/\gamma_{M0}}\right)^2\right] \quad (6.2)",
            r"m = 0.5(b - t_w) - 0.8r - n \ \text{(rolled)}; \quad 0.5(b - t_w) - 0.8\sqrt{2}\,a - n \ \text{(welded)}",
            r"\ell_{eff}: \ 2(m+n); \ 4\sqrt{2}(m+n) \text{ or } 2\sqrt{2}(m+n) + 0.5x_w; \ \text{end cases with } x_e",
        ],
    },
    "mechanical/G-8212": {
        "group": "steel-beams",
        "slug": "g-8212-en-crane-fatigue-factors",
        "featured_case": "G-8212-V1",
        "guidance": (
            "Use this to classify a crane by EN 1991-3 Table 2.11, take the fatigue damage equivalent factors and equivalent wheel loads of 2.12, and check fatigue damage of a crane runway detail by EN 1993-6 chapter 9."
        ),
        "formulas_latex": [
            r"S = \max(0,\ U + Q - 5) \quad \text{(Table 2.11)}",
            r"Q_e = \varphi_{fat}\, \lambda_i\, Q_{max,i} \ (2.16); \quad \varphi_{fat} = (1 + \varphi)/2 \ (2.19)",
            r"\lambda_1 \lambda_2 = (k_Q)^{1/m} (C/N)^{1/m}, \quad N = 2\times10^6, \ m = 3 \text{ or } 5",
            r"\lambda_{dup}: \text{ two classes lower (2 cranes), three lower (3 or more)}",
            r"D = \left[\dfrac{\gamma_{Ff}\Delta\sigma_{E2}}{\Delta\sigma_c/\gamma_{Mf}}\right]^3 + \left[\dfrac{\gamma_{Ff}\Delta\tau_{E2}}{\Delta\tau_c/\gamma_{Mf}}\right]^5 \le 1 \quad (9.4)",
        ],
    },
    "mechanical/G-8206": {
        "group": "steel-beams",
        "slug": "g-8206-en-crane-beam-ltb",
        "featured_case": "G-8206-V1",
        "guidance": (
            "Use this to check a simply supported crane runway beam for lateral-torsional buckling by EN 1993-6, either as the compression flange plus one fifth of the web acting as a strut (6.3.2.3) or by the Annex A interaction with warping torsion."
        ),
        "formulas_latex": [
            r"\text{strut: } A = b t_f + h_w t_w/5; \quad I_z = t_f b^3/12 + (h_w/5) t_w^3/12",
            r"N_f = M_{y,Ed}/h_f; \ \bar{\lambda} = \dfrac{L_{cr}/i_z}{\pi\sqrt{E/f_y}}; \ N_{b,Rd} = \chi A f_y/\gamma_{M1} \ \text{(curve c)}",
            r"\dfrac{M_{y,Ed}}{\chi_{LT} M_{y,Rk}/\gamma_{M1}} + \dfrac{C_{mz} M_{z,Ed}}{M_{z,Rk}/\gamma_{M1}} + \dfrac{k_w k_{zw} k_\alpha B_{Ed}}{B_{Rk}/\gamma_{M1}} \le 1",
            r"k_w = 0.7 - \dfrac{0.2 B_{Ed}}{B_{Rk}/\gamma_{M1}}; \quad k_{zw} = 1 - \dfrac{M_{z,Ed}}{M_{z,Rk}/\gamma_{M1}}",
            r"k_\alpha = \dfrac{1}{1 - M_{y,Ed}/M_{y,cr}} \quad (\mathrm{A.1})",
        ],
    },
    "mechanical/G-8305": {
        "group": "steel-joints",
        "slug": "g-8305-en-bolted-joint-fatigue",
        "featured_case": "G-8305-V1",
        "guidance": (
            "Use this for the fatigue check of the plate or member at a bolted joint by EN 1993-1-9, with the Table 8.1 detail categories for preloaded, fitted, injection and normal bolts."
        ),
        "formulas_latex": [
            r"\Delta\sigma = (\Delta F_{tension} + 0.6\,\Delta F_{compression})/A \quad \text{(7.2.1; gross or net)}",
            r"\Delta\sigma_D = (2/5)^{1/3}\Delta\sigma_C = 0.737\Delta\sigma_C; \quad \Delta\sigma_L = (5/100)^{1/5}\Delta\sigma_D = 0.549\Delta\sigma_D",
            r"N_R = 2\times10^6 \left[\dfrac{\Delta\sigma_C}{\gamma_{Ff}\gamma_{Mf}\Delta\sigma}\right]^3 \ \text{for } \gamma_{Ff}\gamma_{Mf}\Delta\sigma > \Delta\sigma_D",
            r"D = n/N_R; \quad \Delta\sigma \le 1.5 f_y \quad (8.1)",
        ],
    },
    "mechanical/G-6308": {
        "group": "steel-joints",
        "slug": "g-6308-en-column-base-stiffness",
        "featured_case": "G-6308-V1",
        "guidance": (
            "Use this for the rotational stiffness of an exposed steel column base plate under axial force and bending by the component method of EN 1993-1-8 6.3.4, for frame analysis or for the stiffness classification of the base."
        ),
        "formulas_latex": [
            r"L_b = 8d + t_g + t_p + t_w + h_n/2; \quad \text{prying if } L_b \le 8.8 m^3 A_s/(l_{eff} t_p^3)",
            r"k_{13} = \dfrac{E_c\sqrt{b_{eff} l_{eff,c}}}{1.275E}; \quad k_{15} = \dfrac{0.85 \text{ or } 0.425\, l_{eff} t_p^3}{m^3}",
            r"k_{16} = (1.6 \text{ or } 2.0) A_s/L_b; \quad k_T = 1/(1/k_{15} + 1/k_{16}); \ k_C = k_{13}",
            r"z = z_T + z_C; \quad e_k = \dfrac{z_C k_C - z_T k_T}{k_T + k_C}",
            r"S_{j,ini} = \dfrac{E z^2}{1/k_T + 1/k_C}\cdot\dfrac{e}{e \pm e_k}",
            r"\text{both tension: } z = 2z_T,\ S_{j,ini} = E z^2 k_T/2",
            r"\text{both compression: } z = 2z_C,\ S_{j,ini} = E z^2 k_C/2",
            r"\mu = 1 \text{ or } (1.5M_{Ed}/M_{j,Rd})^{2.7}; \quad S_j = S_{j,ini}/\mu",
        ],
    },
    "mechanical/G-6501": {
        "group": "steel-joints",
        "slug": "g-6501-en-joint-stiffness-class",
        "featured_case": "G-6501-V1",
        "guidance": (
            "Use this to classify a beam-to-column joint or a column base as rigid, semi-rigid or nominally pinned from its initial rotational stiffness, by EN 1993-1-8 5.2.2."
        ),
        "formulas_latex": [
            r"\text{rigid: } S_{j,ini} \ge k_b E I_b/L_b",
            r"k_b = 8 \ \text{(braced)}, \ 25 \ \text{(unbraced}, K_b/K_c \ge 0.1)",
            r"\text{nominally pinned: } S_{j,ini} \le 0.5 E I_b/L_b",
            r"\text{braced base: } \bar{\lambda}_0 \le 0.5 \ \text{rigid}",
            r"0.5 < \bar{\lambda}_0 < 3.93: \ S_{j,ini} \ge 7(2\bar{\lambda}_0 - 1) E I_c/L_c",
            r"\bar{\lambda}_0 \ge 3.93: \ S_{j,ini} \ge 48 E I_c/L_c",
            r"\text{unbraced base: } S_{j,ini} \ge 30 E I_c/L_c",
        ],
    },
    "mechanical/G-7519": {
        "group": "steel-composite",
        "slug": "g-7519-aisc-composite-shear",
        "featured_case": "G-7519-V1",
        "guidance": (
            "Use this for the available shear strength of an encased or concrete-filled composite member, or a composite beam with steel deck, by AISC 360-22 section I4. For encased members it compares the three permitted options."
        ),
        "formulas_latex": [
            r"(a)\ \phi_v V_{n,s} \text{ or } V_{n,s}/\Omega_v \quad (\phi_v = 0.90 \text{ or } 1.00)",
            r"(b)\ 0.75\, V_{n,rc} \text{ or } V_{n,rc}/2.00",
            r"(c)\ 0.75\,(V_{n,s} + V_{n,sr}) \text{ or } (V_{n,s} + V_{n,sr})/2.00",
            r"V_{avail} = \max \text{ of the options used}",
            r"\text{deck beams (I4.3): (a) only}",
            r"\text{filled: } V_n = 0.6\,A_v F_y + 0.1575\,K_c A_c \sqrt{f'_c} \text{ (MPa)};\quad 0.90\,V_n \text{ or } V_n/1.67",
            r"K_c = 10 \text{ or } 9 \ ((M_u/V_u)/d \le 0.5),\quad 1 \ (\ge 0.7),\quad \text{linear between}",
        ],
    },
    "mechanical/G-7509": {
        "group": "steel-composite",
        "slug": "g-7509-en-composite-creep-shrinkage",
        "featured_case": "G-7509-V1",
        "guidance": (
            "Use this for the long-term modular ratios of a composite beam by EN 1994-1-1 5.4.2.2, with the resulting section stiffness, primary shrinkage moment and simply supported deflections."
        ),
        "formulas_latex": [
            r"n_0 = E_a/E_{cm}; \quad n_L = n_0(1 + \psi_L\varphi_t) \quad (5.6)",
            r"\psi_L = 1.1 \ \text{permanent}, \ 0.55 \ \text{shrinkage}, \ 1.5 \ \text{imposed deformation}",
            r"\text{simplified (buildings): } n = 2E_a/E_{cm} \text{, short-term and long-term}",
            r"A = A_a + A_c/n; \quad \bar{z} = (A_a z_a + A_c z_c/n)/A",
            r"I = I_a + A_a(\bar{z} - z_a)^2 + \left(I_c + A_c(z_c - \bar{z})^2\right)/n",
            r"N_{cs} = \varepsilon_{cs}(E_a/n_{L,S})A_c; \quad M_{cs} = N_{cs}(z_c - \bar{z}_S)",
            r"\delta = \dfrac{5wL^4}{384E_aI}; \quad \delta_{cs} = \dfrac{M_{cs}L^2}{8E_aI_S}",
        ],
    },
    "mechanical/G-7515": {
        "group": "steel-composite",
        "slug": "g-7515-en-composite-slab-shear",
        "featured_case": "G-7515-V1",
        "guidance": (
            "Use this for the longitudinal shear resistance of a composite slab with profiled steel sheeting by EN 1994-1-1 9.7.3, by the m-k method or the partial connection method, from test values of m, k or tau_u,Rd."
        ),
        "formulas_latex": [
            r"V_{l,Rd} = \dfrac{b d_p}{\gamma_{Vs}}\left(\dfrac{m A_p}{b L_s} + k\right) \quad (9.7)",
            r"L_s = L/4 \ \text{(uniform; } L \to 0.8L, 0.9L \text{ if continuous)}",
            r"N_{cf} = \min(A_{pe} f_{yp,d},\ 0.85 f_{cd} b h_c)",
            r"N_c = \tau_{u,Rd} b L_x + \mu R_{Ed} \le N_{cf} \quad (9.8)",
            r"x_{pl} = \dfrac{N_c}{0.85 f_{cd} b}; \ z = h - 0.5x_{pl} - e_p + (e_p - e)\dfrac{N_c}{A_{pe} f_{yp,d}} \ (9.9)",
            r"M_{pr} = 1.25M_{pa}\left(1 - \dfrac{N_c}{A_{pe} f_{yp,d}}\right) \le M_{pa}; \ M_{Rd} = N_c z + M_{pr}",
            r"N_c = A_{pe} f_{yp,d}: \ M_{Rd} = A_{pe} f_{yp,d}(h - e - x/2)",
        ],
    },
    "mechanical/G-7516": {
        "group": "steel-composite",
        "slug": "g-7516-en-slab-load-width",
        "featured_case": "G-7516-V1",
        "guidance": (
            "Use this for the width over which a concentrated point or line load on a composite slab with profiled sheeting is distributed, by EN 1994-1-1 9.4.3, and whether nominal transverse reinforcement is enough."
        ),
        "formulas_latex": [
            r"b_m = b_p + 2(h_c + h_f) \quad (9.1)",
            r"b_{em} = b_m + 2L_p(1 - L_p/L) \quad (9.2)",
            r"b_{em} = b_m + 1.33L_p(1 - L_p/L) \quad (9.3)",
            r"b_{ev} = b_m + L_p(1 - L_p/L) \ (9.4); \ \le \text{slab width}; \ h_p/h \le 0.6",
            r"A_{s,min} = 0.2\%\, h_c; \ \text{nominal if } Q_k \le 7.5\,\text{kN}, \ q_k \le 5.0\,\text{kN/m}^2",
        ],
    },
    "mechanical/G-2106": {
        "group": "steel-columns",
        "slug": "g-2106-aisc-double-angle-compression",
        "featured_case": "G-2106-V1",
        "guidance": (
            "Use this for the available compressive strength of two angles back-to-back by AISC 360-22 E3, E4 and E6, from the leg sizes, thickness, gap and connector spacing."
        ),
        "formulas_latex": [
            r"A_g = 2t(d + b - t); \ I_y = 2\left(I_{y1} + A(\bar{x} + s/2)^2\right); \ J = \tfrac{2}{3}(d + b - t)t^3",
            r"y_o = \bar{y} - t/2; \ \bar{r}_o^2 = y_o^2 + (I_x + I_y)/A_g; \ H = 1 - y_o^2/\bar{r}_o^2",
            r"(L_c/r)_m = \sqrt{(L_{cy}/r_y)^2 + (0.50a/r_z)^2} \quad (a/r_z > 40)",
            r"F_{ex} = \dfrac{\pi^2E}{(L_{cx}/r_x)^2}; \ F_{ey} = \dfrac{\pi^2E}{(L_c/r)_m^2}; \ F_{ez} = \dfrac{GJ}{A_g\bar{r}_o^2}",
            r"F_e = \dfrac{F_{ey} + F_{ez}}{2H}\left[1 - \sqrt{1 - \dfrac{4F_{ey}F_{ez}H}{(F_{ey} + F_{ez})^2}}\right]",
            r"F_{cr} = 0.658^{F_y/F_e}F_y \ (F_y/F_e \le 2.25), \ \text{else } 0.877F_e",
            r"P_n = \min F_{cr}A_g; \quad \phi_c = 0.90, \ \Omega_c = 1.67",
        ],
    },
    "mechanical/G-7514": {
        "group": "steel-composite",
        "slug": "g-7514-en-composite-slab-bending",
        "featured_case": "G-7514-V2",
        "guidance": (
            "Use this for a composite slab with profiled steel sheeting by EN 1994-1-1: the sheeting deflection as shuttering with ponding, and the sagging and hogging moment resistance of the slab."
        ),
        "formulas_latex": [
            r"\delta = \dfrac{5wL^4}{384EI_p}; \ \delta \ge h/10: \ w \mathrel{+}= \gamma_c\,0.7\delta; \ \delta \le L/180",
            r"A_{pe}f_{yp,d} \le 0.85f_{cd}bh_c: \ x = \dfrac{A_{pe}f_{yp,d}}{0.85f_{cd}b}",
            r"M_{pl,Rd} = A_{pe}f_{yp,d}(h - e - x/2)",
            r"\text{otherwise } N_{cf} = 0.85f_{cd}bh_c",
            r"z = h - 0.5h_c - e_p + (e_p - e)\dfrac{N_{cf}}{A_{pe}f_{yp,d}} \quad (9.5)",
            r"M_{pr} = 1.25M_{pa}\left(1 - \dfrac{N_{cf}}{A_{pe}f_{yp,d}}\right) \le M_{pa}; \ M_{pl,Rd} = N_{cf}z + M_{pr}",
            r"x = \dfrac{A_sf_{sd}}{0.85f_{cd}b_r}; \quad M_{Rd} = A_sf_{sd}(d_s - x/2)",
        ],
    },
    "mechanical/G-7201": {
        "group": "steel-cold-formed",
        "slug": "g-7201-gb-effective-width",
        "featured_case": "G-7201-V2",
        "guidance": (
            "Use this for the effective width of a stiffened, lipped or unstiffened plate element of a cold-formed thin-walled member by GB/T 50018-2025 clause 5.6, including the plate-group restraint factor from the adjacent element. For a lipped flange also give the lip height and the web depth."
        ),
        "formulas_latex": [
            r"\psi = \sigma_{min}/\sigma_{max}; \ \alpha = 1.15 - 0.15\psi \ (\psi<0: 1.15); \ b_c = b \ \text{or} \ b/(1-\psi)",
            r"k \text{ by (5.6.3-1)--(5.6.3-10)}, \ \text{e.g. } k = 7.8 - 8.15\psi + 4.35\psi^2",
            r"\text{lipped, maximum at the support: } k = \dfrac{(b/\lambda_n)^2/3 + 0.142 + 10.92Ib/(\lambda_n^2t^3)}{0.083 + (0.25 + a/b)\psi}",
            r"\text{lipped, maximum at the lip: } k = \dfrac{(b/\lambda_n)^2/3 + 0.142 + 10.92Ib/(\lambda_n^2t^3)}{\psi/12 + a/b + 0.25}",
            r"I = \dfrac{a^3t(1 + 4b/a)}{12(1 + b/a)}; \ \lambda_d = \pi\left[\dfrac{b^2h}{3(3 - \psi)}\left(b + \dfrac{32.8I}{t^3}\right)\right]^{1/4}; \ \lambda_n = \min(\lambda_d, l_0)",
            r"\xi = \dfrac{c}{b}\sqrt{\dfrac{k}{k_c}}; \ k_1 = \dfrac{1}{\sqrt{\xi}} \ (\xi \le 1.1), \ 0.11 + \dfrac{0.93}{(\xi - 0.05)^2} \le k_1'",
            r"\rho = \sqrt{205k_1k/\sigma_1}",
            r"\dfrac{b}{t} \le 18\alpha\rho: b_e = b_c; \ 18\alpha\rho < \dfrac{b}{t} < 38\alpha\rho: \dfrac{b_e}{t} = \left(\sqrt{\dfrac{21.8\alpha\rho}{b/t}} - 0.1\right)\dfrac{b_c}{t}",
            r"\dfrac{b}{t} \ge 38\alpha\rho: \ \dfrac{b_e}{t} = \dfrac{25\alpha\rho}{b/t}\cdot\dfrac{b_c}{t}",
            r"b_{e1} = \dfrac{2b_e}{5 - \psi} \ (\text{stiffened}, \psi \ge 0), \ \text{else } 0.4b_e; \ b_{e2} = b_e - b_{e1}",
        ],
    },
    "mechanical/G-7202": {
        "group": "steel-cold-formed",
        "slug": "g-7202-gb-cold-formed-beam",
        "featured_case": "G-7202-V1",
        "guidance": (
            "Use this for the bending strength and overall stability of a simply supported cold-formed thin-walled beam by GB/T 50018-2025 clause 5.3, with phi_bx from appendix B.2.1 and table B.2.1. With the shear it also checks shear buckling of the web."
        ),
        "formulas_latex": [
            r"l_0 = \mu_b l; \ \lambda_y = l_0/i_y; \ \xi_1, \xi_2, \mu_b \text{ from table B.2.1}",
            r"\eta = 2\xi_2 e_a/h; \ \zeta = \dfrac{4I_\omega}{h^2I_y} + \dfrac{0.156I_t}{I_y}\left(\dfrac{l_0}{h}\right)^2",
            r"\varphi_{bx} = \dfrac{4320Ah}{\lambda_y^2W_x}\xi_1\left(\sqrt{\eta^2 + \zeta} + \eta\right)\dfrac{235}{f_y}",
            r"\varphi_{bx} > 0.7: \ \varphi'_{bx} = 1.091 - 0.274/\varphi_{bx} \le 1.0",
            r"\sigma = \dfrac{M_x}{W_{enx}} + \dfrac{M_y}{W_{eny}} + \dfrac{B}{W_\omega} \le f",
            r"\dfrac{M_x}{\varphi_{bx}W_{ex}} + \dfrac{M_y}{W_{ey}} + \dfrac{B}{W_\omega} \le f",
            r"\tau = \dfrac{VS}{It} \le f_v",
            r"\tau_m = \dfrac{V}{ht} \le \min(\tau_{cr}, f_v); \ \tau_{cr} = \dfrac{8550}{h/t}\sqrt{\dfrac{f_y}{235}} \ \left(\dfrac{h}{t} < 100\sqrt{\dfrac{235}{f_y}}\right), \ \text{else } \dfrac{855000}{(h/t)^2}",
            r"\left(\dfrac{M_x}{W_{ex}f}\right)^2 + \left(\dfrac{V_M}{V_v}\right)^2 \le 1; \ V_v = \min(\tau_{cr}, f_v)ht",
        ],
    },
    "mechanical/G-7205": {
        "group": "steel-cold-formed",
        "slug": "g-7205-gb-cold-work-strength",
        "featured_case": "G-7205-V1",
        "guidance": (
            "Use this for the raised design strength of a cold-formed thin-walled section from the cold-forming effect at its corners by GB/T 50018-2025 appendix A, for fully effective members only."
        ),
        "formulas_latex": [
            r"f' = \left[1 + \dfrac{\eta(12\gamma - 10)t}{l}\sum_{i=1}^{n}\dfrac{\theta_i}{2\pi}\right]f \quad (A.0.1)",
            r"l = A/t \ \text{or} \ l = l' + \tfrac{1}{2}\sum\theta_i(2r_i + t) \quad (A.0.2)",
            r"\eta = 1.7 \ \text{or} \ 1.0; \quad \gamma = 1.58 \ (Q235), \ 1.48 \ (Q355)",
        ],
    },
    "mechanical/G-7302": {
        "group": "steel-cold-formed",
        "slug": "g-7302-gb-purlin-wind-suction",
        "featured_case": "G-7302-V1",
        "guidance": (
            "Use this to check a simply supported solid-web cold-formed purlin by GB/T 50018-2025 clause 9.2: strength under biaxial bending, overall stability when wind suction puts the bottom flange in compression or the roof does not restrain it, and the roof deflection limit. Under wind suction say whether the purlin is a channel or a zed and whether the roof holds the top flange."
        ),
        "formulas_latex": [
            r"\sigma = \dfrac{M_x}{W_{enx}} + \dfrac{M_y}{W_{eny}} \le f \quad (9.2.1\text{-}1)",
            r"\text{unrestrained: } \dfrac{M_x}{\varphi_{bx} W_{ex}} + \dfrac{M_y}{W_{ey}} \le f \quad (9.2.1\text{-}2)",
            r"\text{wind suction: } \dfrac{M_x}{c_s\varphi_{bx} W_x} \le f, \ c_s = 0.9 \ \text{or} \ 0.72 \quad (9.2.1\text{-}3, 9.2.1\text{-}4)",
            r"\varphi_{bx} \text{ by (B.2.1-1)--(B.2.1-5)}, \ \text{uniform load}, \ \mu_b = 1.0, 0.5, 0.33",
            r"\delta = \dfrac{5q_kL^4}{384EI_x} \le \dfrac{L}{150} \ \text{or} \ \dfrac{L}{200} \quad (9.1.10)",
        ],
    },
    "mechanical/G-7306": {
        "group": "steel-cold-formed",
        "slug": "g-7306-gb-wall-girt",
        "featured_case": "G-7306-V1",
        "guidance": (
            "Use this to check a simply supported cold-formed wall girt by GB/T 50018-2025 clause 9.4: biaxial bending with an optional bimoment, the shear stresses from the vertical load and the wind, overall stability where the cladding does not ensure it, and the deflection limits."
        ),
        "formulas_latex": [
            r"\sigma = \dfrac{M_x}{W_{enx}} + \dfrac{M_y}{W_{eny}} + \dfrac{B}{W_\omega} \le f \quad (5.3.4\text{-}1)",
            r"\tau_x = \dfrac{3V_{x,max}}{4b_0t} \le f_v; \quad \tau_y = \dfrac{3V_{y,max}}{2h_0t} \le f_v \quad (9.4.1)",
            r"\tau_m = \dfrac{V_{y,max}}{ht} \le \min(\tau_{cr}, f_v); \ \tau_{cr} = \dfrac{8550}{h/t}\sqrt{\dfrac{f_y}{235}} \ \left(\dfrac{h}{t} < 100\sqrt{\dfrac{235}{f_y}}\right), \ \text{else } \dfrac{855000}{(h/t)^2}",
            r"\dfrac{M_x}{\varphi_{bx}W_{ex}} + \dfrac{M_y}{W_{ey}} + \dfrac{B}{W_\omega} \le f \quad (5.3.4\text{-}2)",
            r"\delta \le L/150 \ \text{or} \ L/200; \ \delta_v \le 10 \text{ mm over windows} \quad (9.4.4)",
        ],
    },
    "mechanical/G-8009": {
        "group": "steel-systems",
        "slug": "g-8009-gb-temperature-block-length",
        "featured_case": "G-8009-V1",
        "guidance": (
            "Use this to compare the temperature block length (expansion joint spacing) of a single-storey steel building or open-air structure with table 3.3.5 of GB 50017-2017 and to check where the column bracing sits."
        ),
        "formulas_latex": [
            r"L \le L_{lim} \ \text{(table 3.3.5)}",
            r"d_b \le 0.6L_{lim,long}",
            r"\Delta L = \alpha\,\Delta T\,L, \quad \alpha = 12\times10^{-6} \ /^\circ\text{C}",
        ],
    },
    "mechanical/G-1009": {
        "group": "steel-systems",
        "slug": "g-1009-aisc-roof-ponding",
        "featured_case": "G-1009-V2",
        "guidance": (
            "Use this to check a flat steel roof for ponding by Appendix 2 of AISC 360-16, which the 2022 edition no longer has: the simplified conditions on the flexibility coefficients and the deck stiffness, and the improved check comparing the ponding deflection ratios with the stress indexes."
        ),
        "formulas_latex": [
            r"C_p = \dfrac{504L_sL_p^4}{I_p}, \quad C_s = \dfrac{504SL_s^4}{I_s} \quad (\text{m, mm}^4)",
            r"C_p + 0.9C_s \le 0.25, \quad I_d \ge 3940S^4",
            r"U = \dfrac{0.8F_y - f_o}{f_o}",
            r"\alpha_p = \dfrac{C_p}{1 - C_p}, \ \alpha_s = \dfrac{C_s}{1 - C_s}, \ \rho = \dfrac{C_s}{C_p}",
            r"\dfrac{\Delta_w}{\Delta_o} = \dfrac{\alpha_p[1 + 0.25\pi\alpha_s + 0.25\pi\rho(1 + \alpha_s)]}{1 - 0.25\pi\alpha_p\alpha_s} \le U_p",
            r"\dfrac{\delta_w}{\delta_o} = \dfrac{\alpha_s[1 + \frac{\pi^3}{32}\alpha_p + \frac{\pi^2}{8\rho}(1 + \alpha_p) + 0.185\alpha_s\alpha_p]}{1 - 0.25\pi\alpha_p\alpha_s} \le U_s",
        ],
    },
    "mechanical/G-7310": {
        "group": "steel-cold-formed",
        "slug": "g-7310-en-fastener-shear",
        "featured_case": "G-7310-V1",
        "guidance": (
            "Use this for the bearing and net-section resistance of blind rivets, self-tapping screws and cartridge fired pins fixing cold-formed sheeting in shear, by EN 1993-1-3:2006 tables 8.1 to 8.3."
        ),
        "formulas_latex": [
            r"F_{b,Rd} = \alpha f_u d t/\gamma_{M2}",
            r"\text{rivets: } \alpha = 3.6\sqrt{t/d} \le 2.1; \ F_{b,Rd} \le f_u e_1 t/(1.2\gamma_{M2})",
            r"\text{screws: } \alpha = 3.2\sqrt{t/d} \le 2.1; \ \text{pins: } \alpha = 3.2",
            r"F_{n,Rd} = A_{net}f_u/\gamma_{M2}",
        ],
    },
    "mechanical/G-7311": {
        "group": "steel-cold-formed",
        "slug": "g-7311-en-fastener-pull-through",
        "featured_case": "G-7311-V1",
        "guidance": (
            "Use this for the pull-through and pull-out resistance of self-tapping screws and cartridge fired pins in sheeting, including wind loads, fasteners off the trough centre, and shear-tension interaction, by EN 1993-1-3:2006 8.3."
        ),
        "formulas_latex": [
            r"F_{p,Rd} = k_{pos}\,d_w t f_u/\gamma_{M2} \ (\text{static}), \ 0.5k_{pos}\,d_w t f_u/\gamma_{M2} \ (\text{wind})",
            r"F_{o,Rd} = 0.45 \text{ or } 0.65 \cdot d\,t_{sup}f_{u,sup}/\gamma_{M2}",
            r"\dfrac{F_{t,Ed}}{\min(F_{p,Rd}, F_{o,Rd})} + \dfrac{F_{v,Ed}}{\min(F_{b,Rd}, F_{n,Rd})} \le 1",
        ],
    },
    "mechanical/G-9501": {
        "group": "steel-columns",
        "slug": "g-9501-en-cable-resistance",
        "featured_case": "G-9501-V1",
        "guidance": (
            "Use this for the design tension resistance of a wire rope, strand bundle or prestressing bar by EN 1993-1-11. For a rope, enter K, d and the rope grade from EN 12385-2 or the maker, and the end termination; for a bar or parallel strands, the metallic area and tensile strength. Give the proof strength unless the rope is one where it never governs."
        ),
        "formulas_latex": [
            r"F_{Rd} = \min\left(\dfrac{F_{uk}}{1.5\gamma_R}, \dfrac{F_k}{\gamma_R}\right)",
            r"F_{uk} = A_m f_{uk} \quad (\text{bars, group C})",
            r"F_{uk} = \dfrac{K d^2 R_r}{1000} k_e \quad (\text{group B, kN})",
            r"A_m = \dfrac{\pi d^2 f}{4}",
            r"g_k = w A_m",
            r"\sigma_{uk} = \dfrac{F_{uk}}{A_m}, \quad \sigma \le f_{lim} = (0.45 \ldots 0.60)\sigma_{uk}",
        ],
    },
    "mechanical/G-9503": {
        "group": "steel-columns",
        "slug": "g-9503-en-cable-effective-modulus",
        "featured_case": "G-9503-V1",
        "guidance": (
            "Use this to model a sagging stay cable as a straight bar in a linear analysis: it reduces the modulus for the sag under self weight. Enter the cable stress under permanent load; give a second stress to get the secant modulus between two load levels."
        ),
        "formulas_latex": [
            r"E_t = \dfrac{E}{1 + \dfrac{(w l)^2 E}{12\sigma^3}}",
            r"E_s = \dfrac{E}{1 + \dfrac{(w l)^2 (\sigma_1 + \sigma_2) E}{24\sigma_1^2\sigma_2^2}}",
        ],
    },
    "mechanical/G-9505": {
        "group": "steel-columns",
        "slug": "g-9505-en-cable-vibration",
        "featured_case": "G-9505-V1",
        "guidance": (
            "Use this early in the design of a cable-stayed structure to see which stays need provision for dampers and whether a cable frequency sits too close to a deck or pylon frequency. It applies the screening rules of EN 1993-1-11 8.3; it does not predict amplitudes."
        ),
        "formulas_latex": [
            r"f_n = \dfrac{n}{2L}\sqrt{\dfrac{T}{m}}",
            r"\left|\dfrac{f}{f_s} - 1\right| > 0.2, \quad \left|\dfrac{f}{2f_s} - 1\right| > 0.2",
            r"a \le \dfrac{L}{500}",
        ],
    },
    "mechanical/G-1110": {
        "group": "steel-sections",
        "slug": "g-1110-en-partial-factors",
        "featured_case": "G-1110-V2",
        "guidance": (
            "Use this to look up the partial factor the steel Eurocodes recommend for a resistance, and to divide a characteristic resistance by it. Check the National Annex of the country where the structure is built: it may set other values."
        ),
        "formulas_latex": [
            r"R_d = \dfrac{R_k}{\gamma_M}",
        ],
    },
    "mechanical/G-7308": {
        "group": "steel-cold-formed",
        "slug": "g-7308-profiled-sheeting-spans",
        "featured_case": "G-7308-V2",
        "guidance": (
            "Use this for roof or floor sheeting over one or more equal spans under a uniform load. Enter the design load, the serviceability load and the effective second moment per metre width, and the resistances from the manufacturer or from G-7007 and G-7008; the checks follow EN 1993-1-3 6.1.11."
        ),
        "formulas_latex": [
            r"M_{i-1} + 4M_i + M_{i+1} = -\dfrac{qL^2}{2}",
            r"R_i = \sum\left(\dfrac{qL}{2} \pm \dfrac{\Delta M}{L}\right)",
            r"\delta = \delta(q_{ser}, EI_{eff})",
            r"\dfrac{M_{sup}}{M_{c,Rd}} + \dfrac{R_{int}}{R_{w,Rd}} \le 1.25",
        ],
    },
    "mechanical/G-8003": {
        "group": "steel-systems",
        "slug": "g-8003-en-deflection-definitions",
        "featured_case": "G-8003-V1",
        "guidance": (
            "Use this to combine the parts of a deflection as EN 1990 defines them and to check them, and the sway, against the limits agreed for the project or set by the National Annex. The Eurocodes give no limit values, so enter the ratios you have agreed."
        ),
        "formulas_latex": [
            r"w_{tot} = w_1 + w_2 + w_3",
            r"w_{max} = w_{tot} - w_c",
            r"w_{fin} = w_2 + w_3",
            r"w \le \dfrac{L}{n}, \quad u \le \dfrac{H}{n}, \quad u_i \le \dfrac{H_i}{n}",
        ],
    },
    "mechanical/G-3309": {
        "group": "steel-beams",
        "slug": "g-3309-energy-critical-moment",
        "featured_case": "G-3309-V2",
        "guidance": (
            "Use this when the moment diagram does not match a table of C1 values: several loads together, a point load off centre, or loads at different heights. Enter the section's minor-axis, torsion and warping constants and the loads; the beam has fork supports at both ends."
        ),
        "formulas_latex": [
            r"U = \tfrac12\int(EI_zu''^2 + GI_t\varphi'^2 + EI_w\varphi''^2)dx",
            r"\delta^2\Pi = U + \int Mu''\varphi\,dx - \tfrac12\int qz_q\varphi^2dx - \tfrac12Pz_P\varphi(a)^2",
            r"u = \sum a_n\sin\dfrac{n\pi x}{L}, \quad \varphi = \sum b_n\sin\dfrac{n\pi x}{L}",
            r"\det(K - \alpha_{cr}G) = 0, \quad M_{cr} = \alpha_{cr}M_{max}",
            r"M_{cr,0} = \dfrac{\pi}{L}\sqrt{EI_z\left(GI_t + \dfrac{\pi^2EI_w}{L^2}\right)}",
        ],
    },
    "mechanical/G-7304": {
        "group": "steel-cold-formed",
        "slug": "g-7304-semi-continuous-purlins",
        "featured_case": "G-7304-V2",
        "guidance": (
            "Use this for Z or C purlins made continuous by overlaps or sleeves. Enter the rotational stiffness of the joint from the maker's tests; without it the purlin is treated as fully continuous. Give the overlap length to get the moment and shear the single section must carry at the end of the overlap."
        ),
        "formulas_latex": [
            r"M_{i-1} + \left(4 + \dfrac{6EI}{kL}\right)M_i + M_{i+1} = -\dfrac{wL^2}{2}",
            r"n = 2: \ M_{sup} = \dfrac{wL^2/8}{1 + 1.5EI/(kL)}",
            r"M_a = M(L - a), \quad V_a = V(L - a)",
        ],
    },
    "mechanical/G-9201": {
        "group": "steel-systems",
        "slug": "g-9201-steel-grating",
        "featured_case": "G-9201-V1",
        "guidance": (
            "Use this to check a steel grating panel spanning between two supports, or to find the uniform load it can carry. Enter the bearing bar size and pitch; a point load spread over a width is shared by the bars under it."
        ),
        "formulas_latex": [
            r"Z = \dfrac{td^2}{6}, \quad I = \dfrac{td^3}{12}",
            r"M = \dfrac{qsL^2}{8} + \dfrac{PL}{4n}, \quad n = \lfloor b/s \rfloor + 1",
            r"\delta = \dfrac{5qsL^4}{384EI} + \dfrac{PL^3}{48EIn}",
            r"q_f = \dfrac{8fZ}{sL^2}",
        ],
    },
    "mechanical/G-5107": {
        "group": "steel-plates",
        "slug": "g-5107-tension-field-comparison",
        "featured_case": "G-5107-V1",
        "guidance": (
            "Use this to see how much the three common tension field models disagree for one web panel. All results are nominal, on the common basis of the web's plastic shear h_w·t_w·f_y/√3, so the ratios can be compared directly. For a design check use the code calculation for your code."
        ),
        "formulas_latex": [
            r"\tau_{cr} = k_\tau\dfrac{\pi^2E}{12(1-\nu^2)}\left(\dfrac{t_w}{h_w}\right)^2",
            r"\rho_B = 0.6\sqrt3\left[C_{v2} + \dfrac{1 - C_{v2}}{1.15\sqrt{1 + (a/h)^2}}\right]",
            r"\chi_w = \dfrac{0.83}{\bar\lambda_w}\ \text{or}\ \dfrac{1.37}{0.7 + \bar\lambda_w}, \quad \bar\lambda_w = \dfrac{h_w}{37.4t_w\varepsilon\sqrt{k_\tau}}",
            r"\rho_{GB} = 1 - 0.5(\lambda_{n,s} - 0.8)\ \text{or}\ 1/\lambda_{n,s}^{1.2}",
        ],
    },
    "mechanical/G-9202": {
        "group": "steel-systems",
        "slug": "g-9202-floor-plate",
        "featured_case": "G-9202-V1",
        "guidance": (
            "Use this to check a flat or chequer plate used as platform or floor decking. Enter the spans between supporting beams and the plain plate thickness; choose whether the plate rests on all four edges or spans one way between two."
        ),
        "formulas_latex": [
            r"D = \dfrac{Et^3}{12(1-\nu^2)}",
            r"w = \dfrac{16q}{\pi^6D}\sum_m\sum_n\dfrac{\sin\frac{m\pi}{2}\sin\frac{n\pi}{2}}{mn\left[(m/a)^2 + (n/b)^2\right]^2}",
            r"M_x = -D(w_{,xx} + \nu w_{,yy}), \quad \sigma = \dfrac{6M}{t^2}",
            r"\text{two edges: } w = \dfrac{5qa^4}{384D}, \quad M = \dfrac{qa^2}{8}",
        ],
    },
    "mechanical/G-6101": {
        "group": "steel-joints",
        "slug": "g-6101-moment-connection-flange-forces",
        "featured_case": "G-6101-V2",
        "guidance": (
            "Use this to get the design force for the flange welds, flange plates or flange bolts of a moment connection, and the concentrated force a column flange and web must take. Give the flange plate thickness if the flanges connect through plates on their outer faces."
        ),
        "formulas_latex": [
            r"d_m = d - t_f \ \text{or}\ d + t_p",
            r"P_{f,t} = \dfrac{M}{d_m} + \dfrac{N}{2}, \quad P_{f,c} = \dfrac{M}{d_m} - \dfrac{N}{2}",
        ],
    },
    "mechanical/G-6201": {
        "group": "steel-joints",
        "slug": "g-6201-uniform-force-method",
        "featured_case": "G-6201-V1",
        "guidance": (
            "Use this for a gusset plate connected to both the beam and the column at a braced frame joint. Enter where the centroid of the gusset-to-column connection sits; the calculation returns the ideal position of the gusset-to-beam connection and the forces on both interfaces. Give the actual position to get the extra moment."
        ),
        "formulas_latex": [
            r"\bar\alpha - \beta\tan\theta = e_b\tan\theta - e_c",
            r"r = \sqrt{(\alpha + e_c)^2 + (\beta + e_b)^2}",
            r"H_c = \dfrac{e_cP}{r},\ V_c = \dfrac{\beta P}{r},\ H_b = \dfrac{\alpha P}{r},\ V_b = \dfrac{e_bP}{r}",
            r"M_b = V_b(\alpha - \bar\alpha)",
        ],
    },
    "mechanical/G-8101": {
        "group": "steel-systems",
        "slug": "g-8101-floor-natural-frequency",
        "featured_case": "G-8101-V1",
        "guidance": (
            "Use this as the first step of a floor vibration check: it gives the natural frequency of a floor beam and, if you add the girder that carries it, of the beam and girder together. Enter the weight that is on the floor while it vibrates (dead load plus a realistic part of the live load), not the design load."
        ),
        "formulas_latex": [
            r"\Delta = \dfrac{5wL^4}{384EI}",
            r"f = \dfrac{\pi}{2}\sqrt{\dfrac{EIg}{wL^4}} = 0.18\sqrt{\dfrac{g}{\Delta}}",
            r"\dfrac{1}{f_n^2} = \dfrac{1}{f_j^2} + \dfrac{1}{f_g^2}",
        ],
    },
    "mechanical/G-6302": {
        "group": "steel-joints",
        "slug": "g-6302-beam-splice-forces",
        "featured_case": "G-6302-V1",
        "guidance": (
            "Use this to find the forces a bolted or welded beam splice must carry when the splice is designed for the actual moment and shear. The moment is shared between flanges and web by their stiffness; the web bolts also take the moment from their eccentricity to the splice line. Check whether your code asks for a minimum splice strength as well."
        ),
        "formulas_latex": [
            r"I_f = 2b_ft_f\left(\dfrac{d - t_f}{2}\right)^2 + \dfrac{b_ft_f^3}{6}, \quad I_w = \dfrac{t_wh_w^3}{12}",
            r"M_f = M\dfrac{I_f}{I_f + I_w}, \quad M_w = M - M_f",
            r"P_f = \dfrac{M_f}{d - t_f} \pm N\dfrac{A_f}{A}",
            r"M_{w,d} = M_w + Ve",
        ],
    },
    "mechanical/G-9403": {
        "group": "steel-systems",
        "slug": "g-9403-en-vortex-shedding",
        "featured_case": "G-9403-V1",
        "guidance": (
            "Use this for a free-standing steel chimney, mast, lighting column or pole of circular section. Enter the first natural frequency, the equivalent mass per metre near the top and the damping; the calculation tells you whether vortex shedding needs checking and, if so, how far the top moves and the cross-wind inertia load. Give a design life to get the number of load cycles for a fatigue check."
        ),
        "formulas_latex": [
            r"v_{crit} = \dfrac{bn}{St}, \quad St = 0.18",
            r"Sc = \dfrac{2\delta_sm_e}{\rho b^2}, \quad Re = \dfrac{bv_{crit}}{\nu}",
            r"\dfrac{y_{F,max}}{b} = \dfrac{KK_wc_{lat}}{St^2Sc}, \quad K = 0.13",
            r"K_w = 3\dfrac{L_j/b}{\lambda}\left[1 - \dfrac{L_j/b}{\lambda} + \dfrac13\left(\dfrac{L_j/b}{\lambda}\right)^2\right] \le 0.6",
            r"F_w = m_e(2\pi n)^2y_{F,max}",
            r"N = 2Tn\varepsilon_0\left(\dfrac{v_{crit}}{v_0}\right)^2\exp\left[-\left(\dfrac{v_{crit}}{v_0}\right)^2\right]",
        ],
    },
    "mechanical/G-9107": {
        "group": "steel-systems",
        "slug": "g-9107-diaphragm-chord-collector",
        "featured_case": "G-9107-V1",
        "guidance": (
            "Use this for a roof or floor diaphragm (deck or horizontal bracing) that spans between two walls or braced frames. It gives the force the edge members must carry as chords, the shear per metre the deck must transfer, and the collector force where the wall or frame does not run the full depth of the building."
        ),
        "formulas_latex": [
            r"R = \dfrac{wL}{2}, \quad M = \dfrac{wL^2}{8}, \quad C = T = \dfrac{M}{b}",
            r"v = \dfrac{R}{b}, \quad v_w = \dfrac{R}{L_w}",
            r"F_{col} = v(b - L_w)\ \text{(end)} \quad \text{or} \quad \dfrac{v(b - L_w)}{2}\ \text{(centre)}",
        ],
    },
    "mechanical/G-9407": {
        "group": "steel-systems",
        "slug": "g-9407-sign-post",
        "featured_case": "G-9407-V1",
        "guidance": (
            "Use this for a sign or small billboard on a single round post. Enter the design wind pressure from your wind code; if the panel hangs to one side of the post, give the offset to include torsion. Add the wind on the post itself as a line load if it matters."
        ),
        "formulas_latex": [
            r"F = qBH, \quad M = Fz + \dfrac{wL^2}{2}, \quad T = Fe, \quad V = F + wL",
            r"\sigma = \dfrac{M}{W}, \quad \tau = \dfrac{T}{2W} + \dfrac{2V}{A}, \quad \sigma_{eq} = \sqrt{\sigma^2 + 3\tau^2}",
            r"\delta = \dfrac{Fz^3}{3EI} + \dfrac{wz^2(6L^2 - 4Lz + z^2)}{24EI}, \quad \varphi = \dfrac{Tz}{GJ}",
        ],
    },
    "mechanical/G-8201": {
        "group": "steel-beams",
        "slug": "g-8201-gb-crane-vertical-loads",
        "featured_case": "G-8201-V1",
        "guidance": (
            "Use this to turn the crane maker's wheel loads into the characteristic values for crane girders (with the dynamic factor) and for the bents of a crane building (with the reduction for several cranes acting together). It also gives the crane load's combination, frequent and quasi-permanent factors."
        ),
        "formulas_latex": [
            r"\mu = 1.05\ (\text{soft hook A1–A5}) \ \text{or}\ 1.1\ (\text{A6–A8, hard hook})",
            r"\beta = 0.90/0.85/0.80\ (\text{A1–A5}),\ 0.95/0.90/0.85\ (\text{A6–A8})",
            r"\text{girder: } \mu P_{max}, \quad \text{bent: } \beta P_{max},\ \beta P_{min}",
        ],
    },
    "mechanical/G-8202": {
        "group": "steel-beams",
        "slug": "g-8202-gb-crane-horizontal-loads",
        "featured_case": "G-8202-V1",
        "guidance": (
            "Use this for the horizontal crane loads on crane girders, their braking girders and the bents: the transverse load from trolley braking and the longitudinal load from bridge braking. Enter the rated capacity and trolley weight in tonnes, as crane data sheets give them."
        ),
        "formulas_latex": [
            r"T = \alpha(Q + g)g_n, \quad \alpha = 12/10/8\,\%\ (\text{soft}),\ 20\,\%\ (\text{hard})",
            r"T_w = \dfrac{T}{2n_w}",
            r"F_L = 0.10\,n_bP_{max}",
        ],
    },
    "mechanical/G-9203": {
        "group": "steel-systems",
        "slug": "g-9203-osha-guardrail",
        "featured_case": "G-9203-V1",
        "guidance": (
            "Use this to check a platform or mezzanine guardrail against the US OSHA general-industry rule: the top rail height, the midrail or the openings, and whether the posts and top rail carry the 200 lb test load at the stress you allow. Choose the IBC option for guards in buildings, which adds the 50 plf line load. Lengths may be entered in inches."
        ),
        "formulas_latex": [
            r"39\ \text{in} \le h \le 45\ \text{in}, \quad \text{openings} \le 19\ \text{in}",
            r"P = 200\ \text{lb} = 890\ \text{N}, \quad M_p = \max(P h,\ w s h), \quad M_r = \max\left(\dfrac{P s}{4},\ \dfrac{w s^2}{8}\right)",
            r"\text{IBC: } w = 50\ \text{plf}\ (20\ \text{plf restricted}), \quad M_m = \dfrac{P_m s}{4}",
            r"\sigma = \dfrac{M}{W}, \quad \delta = \dfrac{P h^3}{3 E I_p}",
        ],
    },
    "mechanical/G-9204": {
        "group": "steel-systems",
        "slug": "g-9204-osha-stairs",
        "featured_case": "G-9204-V1",
        "guidance": (
            "Use this to check the geometry of standard, spiral, ship or alternating tread stairs against the US OSHA general-industry rule, and to find the moment a stringer must withstand from five times the live load or the 1,000 lb concentrated load."
        ),
        "formulas_latex": [
            r"\text{standard: } 30^\circ \le \theta \le 50^\circ,\ r \le 9.5\ \text{in},\ g \ge 9.5\ \text{in},\ b \ge 22\ \text{in}",
            r"\text{ship: } 50^\circ\text{–}70^\circ,\ 6.5 \le r \le 12\ \text{in},\ g \ge 4\ \text{in}; \quad \text{spiral: } b \ge 26\ \text{in},\ g \ge 7.5\ \text{in}",
            r"\text{headroom} \ge 6\ \text{ft}\ 8\ \text{in}, \quad \text{landing} \ge 30\ \text{in}",
            r"M = \max\left(\dfrac{5 q b L^2}{8 n},\ \dfrac{1000\ \text{lb} \cdot L}{4}\right)",
        ],
    },
    "mechanical/G-9205": {
        "group": "steel-systems",
        "slug": "g-9205-osha-fixed-ladder",
        "featured_case": "G-9205-V1",
        "guidance": (
            "Use this to check a fixed ladder against the US OSHA general-industry rule: rung spacing, clear width, clearances and side rail extension, and whether a climb over 24 ft needs a personal fall arrest or ladder safety system instead of a cage."
        ),
        "formulas_latex": [
            r"10\ \text{in} \le s \le 14\ \text{in}, \quad b \ge 16\ \text{in}, \quad c_b \ge 7\ \text{in}, \quad e \ge 42\ \text{in}",
            r"c_s \ge 15\ \text{in}, \quad c_c \ge 30\ \text{in}\ (24\ \text{in with deflector})",
            r"H > 24\ \text{ft}: \text{fall arrest}, \quad n_{rest} = \lceil H/150\ \text{ft} \rceil - 1",
        ],
    },
    "mechanical/G-8004": {
        "group": "steel-systems",
        "slug": "g-8004-ibc-deflection-limits",
        "featured_case": "G-8004-V1",
        "guidance": (
            "Use this to check computed deflections against the US building code limits of IBC Table 1604.3, such as l/360 under live load for floors and roofs with plaster ceilings. It applies the cantilever rule and takes the dead load as zero for steel members."
        ),
        "formulas_latex": [
            r"\text{floor: } \Delta_L \le l/360, \quad \Delta_{D+L} \le l/240",
            r"\text{walls: } \Delta_W \le l/360\ (\text{plaster}),\ l/240\ (\text{brittle}),\ l/120\ (\text{flexible}); \quad \text{metal roofing } l/60",
            r"\text{steel: } \Delta_D = 0, \quad \text{cantilever: } l = 2 \times \text{length}",
        ],
    },
    "mechanical/G-9207": {
        "group": "steel-systems",
        "slug": "g-9207-gb-platform-live-load",
        "featured_case": "G-9207-V1",
        "guidance": (
            "Use this for the live load on a steel working platform in an industrial building to GB 50009: the 2.0 kN/m² operating load outside the equipment footprint, 3.5 kN/m² for workshop stairs and visitor corridors, equipment weight with a dynamic factor, and the beam line load and combination values."
        ),
        "formulas_latex": [
            r"q = 2.0\ \text{kN/m}^2\ (\text{platform}), \quad 3.5\ \text{kN/m}^2\ (\text{stair, corridor})",
            r"Q = q(A - A_e) + \mu G_e, \quad w = q b",
            r"\psi_c \ge 0.7, \quad \psi_f \ge 0.7, \quad \psi_q \ge 0.6",
        ],
    },
    "mechanical/G-9608": {
        "group": "steel-systems",
        "slug": "g-9608-transport-envelope",
        "featured_case": "G-9608-V1",
        "guidance": (
            "Use this when planning how to ship fabricated steel by road: it adds the deck height to the piece height and checks height, width, overall length and (in China) gross mass against the limits that apply without an oversize permit, and tells how many pieces a long member must be split into."
        ),
        "formulas_latex": [
            r"H = h_d + h_b + h_p \le 4.0\ \text{m}, \quad b \le 2.55\ \text{m}\ (\text{China, EU}),\ 102\ \text{in}\ (\text{US})",
            r"L_v \le 18.1\ \text{m (China)},\ 16.50 / 18.75\ \text{m (EU)}",
            r"n = \lceil L_m / L_{max} \rceil",
        ],
    },
    "mechanical/G-6316": {
        "group": "steel-joints",
        "slug": "g-6316-gb-tube-flange",
        "featured_case": "G-6316-V2",
        "guidance": (
            "Use this to size a bolted flange joint in a steel pole, tower leg or tubular member: it finds the largest bolt tension from the moment and axial tension, the flange plate thickness with or without ribs, and the stresses in the rib welds, following the rigid flange rules of the Chinese high-rise structures code."
        ),
        "formulas_latex": [
            r"N_{max} = \frac{M y_n}{\Sigma y_i^2} + \frac{N}{n_0}, \quad \Sigma y_i^2 = \frac{n_0 D_b^2}{8}",
            r"q = \frac{N_{max}}{b\,a}, \quad b = \frac{b_1 + b_2}{2}",
            r"M_{max} = m_b\,q\,b^2\ (\text{ribs}), \quad \frac{q a^2}{2}\ (\text{no ribs})",
            r"t \ge \sqrt{5 M_{max} / f}",
            r"\tau_f = \frac{\alpha N}{t (h - S_1 - 2t)}, \quad \sigma_f = \frac{6 \alpha N e}{t (h - S_1 - 2t)^2}",
            r"\sqrt{\sigma_f^2 + 3\tau_f^2} \le 1.1 f_t^w, \quad \sigma_{f,h} = \frac{\alpha N}{t (B - S_2 - 2t)}",
        ],
    },
    "mechanical/G-9009": {
        "group": "steel-systems",
        "slug": "g-9009-gb-tower-angle-slenderness",
        "featured_case": "G-9009-V8",
        "guidance": (
            "Use this for single-angle members of a steel lattice tower or mast: pick the member and bracing layout and it gives the slenderness the Chinese high-rise structures code assigns to it, checks the allowable slenderness, and works out the stability factor and the axial capacity."
        ),
        "formulas_latex": [
            r"\lambda = k\,l / i, \quad i = i_x \text{ or } i_{y0}",
            r"\lambda \le [\lambda] = 150\ (\text{chord}),\ 180\ (\text{diagonal, horizontal})",
            r"\lambda_n = \frac{\lambda}{\pi}\sqrt{f_y / E}, \quad \varphi \text{ from appendix B}",
            r"N / (\varphi A f) \le 1",
        ],
    },
    "mechanical/G-4609": {
        "group": "steel-columns",
        "slug": "g-4609-hk-member-design",
        "featured_case": "G-4609-V1",
        "guidance": (
            "Use this for member checks to the Hong Kong steel code: it gives the compressive strength of a strut on curves a0 to d, the bending strength of a beam against lateral-torsional buckling from its equivalent slenderness, or the shear buckling strength of a web, with the resistance when the section size is given."
        ),
        "formulas_latex": [
            r"p_c = \frac{p_E p_y}{\phi + \sqrt{\phi^2 - p_E p_y}}, \quad \phi = \frac{p_y + (\eta + 1) p_E}{2}, \quad p_E = \frac{\pi^2 E}{\lambda^2}",
            r"\eta = \alpha (\lambda - \lambda_0)/1000, \quad \lambda_0 = 0.2\sqrt{\pi^2 E / p_y}, \quad \alpha = 1.8,\ 2.0,\ 3.5,\ 5.5,\ 8.0",
            r"\lambda_{LT} = u\,v\,\lambda\sqrt{\beta_w}, \quad v = \frac{1}{(1 + 0.05(\lambda/x)^2)^{0.25}}",
            r"\eta_{LT} = 7.0(\lambda_{LT} - \lambda_{L0})/1000\ (\text{rolled}), \quad \lambda_{L0} = 0.4\sqrt{\pi^2 E / p_y}",
            r"m_{LT} = 0.2 + \frac{0.15 M_2 + 0.5 M_3 + 0.15 M_4}{M_{max}} \ge 0.44, \quad m_{LT} M_x \le p_b S_x",
            r"\lambda_w = \sqrt{p_v / q_e}, \quad q_e = \left(0.75 + \frac{1}{(a/d)^2}\right)\left(\frac{1000}{d/t}\right)^2\ (a/d \le 1)",
            r"\frac{F_c}{A_g p_y} + \frac{M_x}{M_{cx}} + \frac{M_y}{M_{cy}} \le 1",
            r"\frac{F_c}{\bar{P}_c} + \frac{m_x M_x}{M_{cx}} + \frac{m_y M_y}{M_{cy}} \le 1",
            r"\frac{F_c}{P_{cy}} + \frac{m_{LT} M_{LT}}{M_b} + \frac{m_y \bar{M}_y}{M_{cy}} \le 1",
            r"\text{sway: } \frac{F_c}{P_c} + \frac{m_x \bar{M}_x}{M_{cx}} + \frac{m_y \bar{M}_y}{M_{cy}} \le 1",
            r"m = 0.6 + 0.4\beta\ (\beta \ge 0), \quad 0.6 + 0.2\beta\ (\beta < 0)",
        ],
    },
    "mechanical/G-3303": {
        "group": "steel-beams",
        "slug": "g-3303-hk-cantilever-effective-length",
        "featured_case": "G-3303-V4",
        "guidance": (
            "Use this to get the effective length of a steel cantilever for a lateral-torsional buckling check: choose how the support and the tip are restrained and whether the load sits on a free top flange, and it reads the factor from the Hong Kong steel code table and adds the increase for a dominant tip moment."
        ),
        "formulas_latex": [
            r"L_E = k\,L, \quad k \text{ from table 8.1}",
            r"\text{dominant tip moment: } L_E + \max(0.3\,k L,\ 0.3 L)",
        ],
    },
    "mechanical/G-3305": {
        "group": "steel-beams",
        "slug": "g-3305-hk-beam-effective-length",
        "featured_case": "G-3305-V3",
        "guidance": (
            "Use this to get the effective length of a simply supported beam or beam segment for a lateral-torsional buckling check, from how the compression flange is held at the supports, any intermediate lateral restraints, and whether the load is destabilizing, following the Hong Kong steel code."
        ),
        "formulas_latex": [
            r"L_E = L_{LT},\ 0.8 L_{LT},\ 1.2 L_{LT} + 2D; \quad \times 1.2 \text{ for destabilizing loads}",
            r"\text{between restraints: } L_E = 1.0 L_{LT}\ (\text{normal}),\ 1.2 L_{LT}\ (\text{destabilizing})",
            r"\text{end segment: mean of the two values}",
        ],
    },
    "mechanical/G-1410": {
        "group": "steel-sections",
        "slug": "g-1410-i-section-class-comparison",
        "featured_case": "G-1410-V2",
        "guidance": (
            "Use this to see how one I or H section is classified under the American, European and Chinese steel codes at once: give the plate sizes, whether it is rolled or welded, and whether it acts as a beam or a column, and it measures each plate the way each code does and reports compact or slender, class 1 to 4, and grade S1 to S5."
        ),
        "formulas_latex": [
            r"\text{AISC: } b = b_f/2, \quad h = d - 2t_f - 2r",
            r"\text{EN: } c_f = (b_f - t_w)/2 - r, \quad c_w = d - 2t_f - 2r, \quad \varepsilon = \sqrt{235/f_y}",
            r"\text{GB: } b = (b_f - t_w)/2 - r, \quad h_0 = d - 2t_f - 2r",
            r"\text{AISC compression: } 0.56\sqrt{E/F_y} \text{ or } 0.64\sqrt{k_c E/F_y}; \ \text{web } 1.49\sqrt{E/F_y}",
            r"\text{AISC bending: } 0.38,\ 1.0\sqrt{E/F_y}; \ \text{web } 3.76,\ 5.70\sqrt{E/F_y}",
            r"\text{EN compression: } 9\varepsilon, 10\varepsilon, 14\varepsilon; \ \text{web } 33\varepsilon, 38\varepsilon, 42\varepsilon",
            r"\text{EN bending: } 9\varepsilon, 10\varepsilon, 14\varepsilon; \ \text{web } 72\varepsilon, 83\varepsilon, 124\varepsilon",
            r"\text{GB beam: } 9, 11, 13, 15\varepsilon_k, 20; \ \text{web } 65, 72, 93, 124\varepsilon_k, 250",
            r"\text{GB column: } (10 + 0.1\lambda)\varepsilon_k; \ \text{web } (25 + 0.5\lambda)\varepsilon_k",
        ],
    },
    "mechanical/G-4610": {
        "group": "steel-columns",
        "slug": "g-4610-column-code-comparison",
        "featured_case": "G-4610-V1",
        "guidance": (
            "Use this to compare the buckling resistance of one axially loaded steel column under the American, European and Chinese codes: give the area, radius of gyration, effective length, steel strength, the EN buckling curve and the GB section class, and it returns all three resistances side by side with their ratio to the AISC value."
        ),
        "formulas_latex": [
            r"\lambda = L_c/r",
            r"\text{AISC: } F_e = \pi^2 E/\lambda^2; \quad F_{cr} = 0.658^{F_y/F_e} F_y \text{ or } 0.877 F_e",
            r"\text{AISC: } \phi_c P_n = 0.90\, F_{cr} A",
            r"\text{EN: } \bar\lambda = (\lambda/\pi)\sqrt{f_y/E}; \quad \chi \text{ from curve a0 to d}",
            r"\text{EN: } N_{b,Rd} = \chi A f_y/\gamma_{M1}",
            r"\text{GB: } \lambda_n = (\lambda/\pi)\sqrt{f_y/E}; \quad \varphi \text{ from class a to d}",
            r"\text{GB: } N_u = \varphi A f",
        ],
    },
    "mechanical/G-6306": {
        "group": "steel-joints",
        "slug": "g-6306-column-base-shear",
        "featured_case": "G-6306-V2",
        "guidance": (
            "Use this to check how the horizontal shear at an exposed steel column base gets into the foundation: give the shear, the column compression and the anchor bolts, and it shows what friction carries under GB 50017, what friction plus anchor bolts carry under EN 1993-1-8, what the anchor bolts alone carry under the Hong Kong steel code, and how much is left for a shear key."
        ),
        "formulas_latex": [
            r"\text{GB: } V \le 0.4N, \text{ else a shear key takes } V - 0.4N",
            r"\text{EN: } F_{f,Rd} = C_{f,d}\, N_{c,Ed}",
            r"\text{EN: } F_{1,vb,Rd} = \alpha_v f_{ub} A_s/\gamma_{M2}",
            r"\text{EN: } F_{2,vb,Rd} = \alpha_{bc} f_{ub} A_s/\gamma_{M2}, \quad \alpha_{bc} = 0.44 - 0.0003 f_{yb}",
            r"\text{EN: } F_{v,Rd} = F_{f,Rd} + n \min(F_{1,vb,Rd}, F_{2,vb,Rd})",
            r"\text{HK: } V \le n\, p_s A_s \ (\text{no friction})",
        ],
    },
    "mechanical/G-8111": {
        "group": "steel-systems",
        "slug": "g-8111-en-footbridge-comfort",
        "featured_case": "G-8111-V1",
        "guidance": (
            "Use this to see whether a footbridge needs a pedestrian comfort check and whether it passes: give the deck's vertical, lateral and torsional frequencies and, if you have them, the deck accelerations from your own dynamic analysis, and it applies the Eurocode frequency thresholds and recommended acceleration limits and flags frequencies in the walking ranges."
        ),
        "formulas_latex": [
            r"\text{check if } f_v < 5\ \text{Hz}; \quad f_h,\ f_t < 2.5\ \text{Hz}",
            r"a_v \le 0.7\ \text{m/s}^2",
            r"a_h \le 0.2\ \text{m/s}^2\ (\text{normal}), \quad 0.4\ \text{m/s}^2\ (\text{crowd})",
            r"\text{walking: } 1\text{--}3\ \text{Hz vertical}, \ 0.5\text{--}1.5\ \text{Hz lateral}; \ \text{joggers} \approx 3\ \text{Hz}",
        ],
    },
    "mechanical/G-6008": {
        "group": "steel-joints",
        "slug": "g-6008-gb-seismic-panel-zone",
        "featured_case": "G-6008-V1",
        "guidance": (
            "Use this to check the column panel zone of a seismic steel moment frame joint to GB 50011: give the seismic grade, the column type, the panel dimensions between flange centre lines, the web thickness and the beams' plastic moments, and optionally the design moments, and it returns the yield, thickness and strength ratios. Set code to gb50017 for GB 50017 clause 17.2.10, with the member ductility class."
        ),
        "formulas_latex": [
            r"\psi (M_{pb1} + M_{pb2}) / V_p \le \tfrac{4}{3} f_{yv}, \quad f_{yv} = 0.58 f_y",
            r"V_p = h_{b1} h_{c1} t_w \ (\text{I}), \quad 1.8\, h_{b1} h_{c1} t_w \ (\text{box}), \quad \tfrac{\pi}{2} h_{b1} h_{c1} t_w \ (\text{tube})",
            r"t_w \ge (h_b + h_c)/90",
            r"(M_{b1} + M_{b2}) / V_p \le \tfrac{4}{3} f_v / \gamma_{RE}, \quad \gamma_{RE} = 0.75",
            r"\psi = 0.7 \ (\text{grades 1, 2}), \quad 0.6 \ (\text{grades 3, 4})",
            r"\text{GB 50017, I, II: } \alpha_p (M_{pb1} + M_{pb2}) / V_p \le \tfrac{4}{3} f_{yv}",
            r"\alpha_p = 0.95 \ (\text{edge}), \quad 0.85 \ (\text{interior})",
            r"\text{GB 50017, III to V: } (M_{b1} + M_{b2}) / V_p \le f_{ps}",
        ],
    },
    "mechanical/G-8502": {
        "group": "steel-joints",
        "slug": "g-8502-gb-strong-column",
        "featured_case": "G-8502-V1",
        "guidance": (
            "Use this to check strong column, weak beam at a steel moment frame joint to GB 50011: give the seismic grade, the plastic moduli, areas and seismic axial forces of the columns above and below, and the plastic moduli of the beams, and it compares the column capacity reduced for axial force with η times the beam capacity and flags the exemptions. Set code to gb50017 for GB 50017 clause 17.2.5, with the column section class and the steels for η_y."
        ),
        "formulas_latex": [
            r"\Sigma W_{pc} (f_{yc} - N/A_c) \ge \eta\, \Sigma W_{pb} f_{yb}",
            r"\Sigma W_{pc} (f_{yc} - N/A_c) \ge \Sigma (\eta W_{pb1} f_{yb} + V_{pb} s)",
            r"\eta = 1.15 \ (\text{grade 1}), \quad 1.10 \ (\text{grade 2}), \quad 1.05 \ (\text{grade 3})",
            r"\text{GB 50017: } \Sigma W_{Ec} (f_{yc} - N_p/A_c) \ge k\, \eta_y \Sigma W_{Eb} f_{yb}",
            r"\text{changed ends: } \Sigma W_{Ec} (f_{yc} - N_p/A_c) \ge k\, \eta_y (\Sigma W_{Eb1} f_{yb} + V_{pb} s)",
            r"k = 1.0 \ (\text{S1, S2}), \quad 1.1 \ (\text{S3, S4})",
        ],
    },
    "mechanical/G-8506": {
        "group": "steel-systems",
        "slug": "g-8506-gb-eccentric-brace-link",
        "featured_case": "G-8506-V1",
        "guidance": (
            "Use this to check the link beam of a steel eccentrically braced frame to GB 50011: give the I section, the link length, the steel strengths and the link's design shear and axial force, and it returns the seismic shear ratio, the length limit under axial force and the stiffener spacing and size. Set code to gb50017 for the GB 50017 clause 17.2.8 capacity against the shear of the performance combination."
        ),
        "formulas_latex": [
            r"N \le 0.15 A f: \ V \le \varphi V_l / \gamma_{RE}, \quad V_l = \min(0.58 A_w f_{ay},\ 2 M_{lp}/a)",
            r"N > 0.15 A f: \ V \le \varphi V_{lc} / \gamma_{RE}",
            r"V_{lc} = \min\!\left(0.58 A_w f_{ay} \sqrt{1 - (N/Af)^2},\ 2.4 M_{lp} [1 - N/(Af)]/a\right)",
            r"A_w = (h - 2 t_f) t_w, \quad M_{lp} = f W_p, \quad \varphi = 0.9, \quad \gamma_{RE} = 0.75",
            r"N > 0.16 A f: \ a \le k \cdot 1.6 M_{lp}/V_l, \quad \rho = N/V",
            r"k = 1 \ (\rho A_w/A < 0.3), \quad 1.15 - 0.5 \rho A_w/A \ (\text{otherwise})",
            r"s \le 30 t_w - h/5 \ (a V_l/M_{lp} \le 1.6), \quad 52 t_w - h/5 \ (2.6 \text{ to } 5)",
            r"\text{GB 50017: } V_l = \min(A_w f_{yv},\ 2 W_p f_y / a), \quad f_{yv} = 0.58 f_y",
            r"N_{p,l} > 0.15 A f_y: \ V_{lc} = \min\!\left(A_w f_{yv} \sqrt{1 - n^2},\ 2.4 W_p f_y (1 - n)/a\right)",
            r"n = N_{p,l}/(A f_y), \quad V \le V_l \text{ or } V_{lc}",
        ],
    },
    "mechanical/G-8505": {
        "group": "steel-systems",
        "slug": "g-8505-gb-chevron-brace",
        "featured_case": "G-8505-V1",
        "guidance": (
            "Use this for a central brace of a seismic steel frame to GB 50011: give the brace layout, slenderness, section class, area and steel, and optionally the brace force, and it checks the brace with the cyclic reduction factor and gives the unbalanced force on the beam of a chevron or V brace after the compression brace buckles."
        ),
        "formulas_latex": [
            r"N / (\varphi A_{br}) \le \psi f / \gamma_{RE}, \quad \gamma_{RE} = 0.80",
            r"\psi = 1/(1 + 0.35 \lambda_n), \quad \lambda_n = (\lambda/\pi) \sqrt{f_{ay}/E}",
            r"F_v = (A_{br} f_{ay} - 0.3 \varphi A_{br} f_{ay}) \sin\theta",
            r"F_h = (A_{br} f_{ay} + 0.3 \varphi A_{br} f_{ay}) \cos\theta",
        ],
    },
    "mechanical/G-8507": {
        "group": "steel-systems",
        "slug": "g-8507-buckling-restrained-brace",
        "featured_case": "G-8507-V1",
        "guidance": (
            "Use this to design a buckling restrained brace to JGJ 99 appendix E: give the core steel and area, and optionally the brace force, the connection capacity and the restraining unit, and it returns the yield and ultimate capacities, the connection demand, the restraint ratio and the bending moment in the restraining unit."
        ),
        "formulas_latex": [
            r"N \le A_1 f, \quad N_{ysc} = \eta_y f_y A_1, \quad N_{ymax} = w N_{ysc}, \quad N_c \ge 1.2 N_{ymax}",
            r"\zeta = N_{cm}/N_{ysc} \ge 1.95, \quad N_{cm} = \pi^2 (\alpha E_1 I_1 + K E_r I_r)/L_t^2",
            r"E_r I_r = E_c I_c + E_2 I_2 \ (\text{tube}), \quad E_c I_c + E_s I_s \ (\text{RC}), \quad E_2 I_2 \ (\text{steel})",
            r"K = 1 \ (\text{tube, steel}), \quad K = B_s/(E_r I_r), \ B_s = (0.22 + 3.75 \alpha_E \rho_s) E_c I_c",
            r"M = \frac{N_{cmax} N_{cm} a}{N_{cm} - N_{cmax}} \le M_u, \quad N_{cmax} = 2 N_{ysc}, \ a = \max(L_t/500,\ b/30)",
        ],
    },
    "mechanical/G-8511": {
        "group": "steel-systems",
        "slug": "g-8511-seismic-adjustment-factor",
        "featured_case": "G-8511-V1",
        "guidance": (
            "Use this to get the seismic adjustment factor γ_RE of GB 55002 for a steel or composite member and, if you give the design resistance and the seismic combination effect, to check S against R/γ_RE."
        ),
        "formulas_latex": [
            r"S \le R / \gamma_{RE}",
            r"\gamma_{RE} = 0.75 \ (\text{steel, strength}), \quad 0.80 \ (\text{columns, braces, stability})",
            r"\text{composite: } 0.75 \ (\text{beam}; n < 0.15), \quad 0.80 \ (n \ge 0.15), \quad 0.85 \ (\text{wall; shear})",
            r"\gamma_{RE} = 1.0 \ \text{when vertical seismic action governs}",
        ],
    },
    "mechanical/G-6303": {
        "group": "steel-joints",
        "slug": "g-6303-jgj-beam-splice",
        "featured_case": "G-6303-V1",
        "guidance": (
            "Use this for the design forces of a rigid beam splice in a tall steel building to JGJ 99: give the steel grade, the beam's plastic modulus and yield strength, and optionally the axial force, clear span, gravity shear, splice capacities and inertias, and it returns the required ultimate moment and shear and the elastic flange and web moments."
        ),
        "formulas_latex": [
            r"M_{u,sp} \ge \alpha M_{pc}, \quad V_{u,sp} \ge \alpha (2 M_{pc}/l_n) + V_{Gb}",
            r"M_{pc} = M_p \ (N/N_y \le 0.13), \quad 1.15 (1 - N/N_y) M_p \ (N/N_y > 0.13)",
            r"M_f \ge (1 - \psi I_w/I_0) M_j, \quad M_w \ge \psi I_w/I_0\, M_j, \quad \psi = 0.4",
            r"M_j = M_p = W_b f_y, \ \text{or} \ge 0.5\, W_b f_y \ \text{where the moment is small}",
        ],
    },
    "mechanical/G-8010": {
        "group": "steel-systems",
        "slug": "g-8010-jgj-wind-comfort",
        "featured_case": "G-8010-V1",
        "guidance": (
            "Use this to check the wind comfort of a tall steel building to JGJ 99: give the use, the height and the top accelerations under the 10-year wind, and for a cylindrical building its diameter, period, exposure factor and basic wind pressure, and it compares them with the limits and the critical vortex speed."
        ),
        "formulas_latex": [
            r"a \le a_{lim} = 0.20\ \text{m/s}^2 \ (\text{residence}), \quad 0.28\ \text{m/s}^2 \ (\text{office, hotel})",
            r"v_n < v_{cr}, \quad v_{cr} = 5 D / T_1, \quad v_n = 40 \sqrt{\mu_z w_0}",
        ],
    },
    "mechanical/G-8110": {
        "group": "steel-systems",
        "slug": "g-8110-jgj-floor-vibration-limits",
        "featured_case": "G-8110-V1",
        "guidance": (
            "Use this to check the vertical vibration comfort of a floor to JGJ 99: give the activity, the floor frequency and, if you have it, the peak vertical acceleration, and it returns the acceleration limit at that frequency and the ratio."
        ),
        "formulas_latex": [
            r"f_n \ge 3\ \text{Hz}",
            r"a_p \le a_{lim}: \ 0.07 \ (\le 2\ \text{Hz}) \text{ to } 0.05\ \text{m/s}^2 \ (\ge 4\ \text{Hz}), \ \text{residence, office}",
            r"a_{lim}: \ 0.22 \ (\le 2\ \text{Hz}) \text{ to } 0.15\ \text{m/s}^2 \ (\ge 4\ \text{Hz}), \ \text{mall, corridor}",
        ],
    },
    "mechanical/G-8513": {
        "group": "steel-systems",
        "slug": "g-8513-jgj-plate-shear-wall",
        "featured_case": "G-8513-V1",
        "guidance": (
            "Use this to check an unstiffened steel plate shear wall panel in a tall steel building to JGJ 99 appendix B.2: give the panel width, height and thickness, the strengths and the design shear stress, and optionally post-buckling strength, gravity and bending stresses, or vertical, horizontal or two-way stiffeners, and it returns the shear resistance, the forces the tension field puts on the boundary beam and the interaction check."
        ),
        "formulas_latex": [
            r"\tau_{cr0} = k_{ss0} \frac{\pi^2 E}{12(1-\nu^2)} \left(\frac{t}{a_s}\right)^2, \quad \lambda_s = \sqrt{f_y/(\sqrt{3}\,\tau_{cr0})}",
            r"k_{ss0} = 6.5 + \frac{5}{(h_s/a_s)^2} \ (h_s \ge a_s), \quad 5 + \frac{6.5}{(h_s/a_s)^2} \ (h_s \le a_s)",
            r"\varphi_s = \frac{1}{\sqrt[3]{0.738 + \lambda_s^6}} \le 1, \quad \varphi_{sp} = \frac{1}{\sqrt[3]{0.552 + \lambda_s^{3.6}}} \le 1",
            r"\tau \le \varphi_s f_v \quad \text{or} \quad \tau \le \varphi_{sp} f_v",
            r"N = (\varphi_{sp} - \varphi_s)\, a_s t f_v, \quad q_s = (\varphi_{sp} - \varphi_s)\, t f_v",
            r"\gamma = \frac{E I_{sy}}{D a_x} \ge 60, \quad D = \frac{E t^3}{12(1-\nu^2)}",
            r"\sigma_G \le 0.3 \varphi_\sigma f, \quad \varphi_\sigma = \frac{1}{(1 + \lambda_\sigma^{2.4})^{0.833}}, \quad k_{\sigma 0} = 1.23 \left(\frac{a_s}{h_s} + \frac{h_s}{a_s}\right)^2",
            r"\sigma_b \le \varphi_{bs} f, \quad k_{b0} = 11 \frac{h_s^2}{a_s^2} + 14 + 2.2 \frac{a_s^2}{h_s^2}",
            r"\left(\frac{\tau}{\varphi_s f_v}\right)^2 + \left(\frac{\sigma_b}{\varphi_{bs} f}\right)^2 + \frac{\sigma_G}{\varphi_\sigma f} \le 1",
            r"\text{B.3: } \gamma = \frac{E I_{sy}}{D a_x}, \quad k_{\tau p} = \chi \left[5.34 + \frac{4}{(h_s/a_x)^2}\right] \ \text{or} \ \chi \left[4 + \frac{5.34}{(h_s/a_x)^2}\right]",
            r"\tau_{cr} = k_{\tau p} \frac{\pi^2 E}{12(1-\nu^2)} \frac{t^2}{a_x^2} \quad (\gamma \ge \gamma_{\tau th})",
            r"\gamma < \gamma_{\tau th}: \ k_{ss} = k_{ss0} \frac{a_x^2}{a_s^2} + \left(k_{\tau p} - k_{ss0} \frac{a_x^2}{a_s^2}\right) \left(\frac{\gamma}{\gamma_{\tau th}}\right)^{0.6}",
            r"\gamma_{\tau th} = 6 \eta_v (7\beta^2 - 5) \ge 6, \quad \eta_v = 0.42 + \frac{0.58}{[1 + 5.42 (J_{sy}/I_{sy})^{2.6}]^{0.77}}",
            r"\sigma_{cr} = \sigma_{cr0} + (\sigma_{crp} - \sigma_{cr0}) \frac{\gamma}{\gamma_{\sigma th}}, \quad k_{pan} = 4\chi, \quad k_{bpan} = 4 + 2\beta_\sigma + 2\beta_\sigma^3",
            r"\gamma_{\sigma th} = 1.5 \left(1 + \frac{1}{n_v}\right) [k_{pan} (n_v + 1)^2 - k_{\sigma 0}] \frac{h_s^2}{a_s^2}",
            r"\text{B.4: } \gamma_x = \frac{E I_{sx}}{D a_y}, \quad k_{ss} = k_{ss0} + (k_{\tau p} - k_{ss0}) \left(\frac{\gamma_x}{\gamma_{\tau th,h}}\right)^{0.6}",
            r"\gamma_{\tau th,h} = 6 \eta_h (7\beta_h^2 - 4) \ge 5, \quad \beta_h = a_s/a_y",
            r"k_{pan} = \left(\frac{a_s}{a_y} + \frac{a_y}{a_s}\right)^2, \quad K_{bpan} = 11 \left(\frac{a_y}{a_s}\right)^2 + 14 + 2.2 \left(\frac{a_s}{a_y}\right)^2",
            r"\sigma_{cr} = \sigma_{cr0} + (\sigma_{crp} - \sigma_{cr0}) \left(\frac{\gamma_x}{\gamma_{x0}}\right)^{0.6}",
            r"\gamma_{x0} = 0.3 \left(1 + \cos\frac{\pi}{n_h + 1}\right) \left(1 + \frac{a_s^2}{a_y^2}\right)^2",
            r"\text{B.5: } \frac{a_x + a_y}{t} \le 220 \ (\text{open}), \ 250 \ (\text{closed})",
            r"\gamma_x = \frac{E I_{sx}}{D a_y} \ge 33 \eta_h, \quad \gamma_y = \frac{E I_{sy}}{D a_x} \ge 40 \eta_v",
            r"\tau_{cr} = \tau_{cr0} + (\tau_{crp} - \tau_{cr0}) \left(\frac{\gamma_{av}}{36.33 \sqrt{\eta_v \eta_h}}\right)^{0.7} \le \tau_{crp}",
            r"\gamma_{av} = \sqrt{\gamma_x \gamma_y}",
            r"\sigma_{ycr} = \frac{\pi^2}{a_s^2 t} \left(\frac{h_s^2}{a_s^2} D_x + 2 D_{xy} + D_y \frac{a_s^2}{h_s^2}\right)",
            r"\sigma_{ycr} = \frac{2\pi^2}{a_s^2 t} \left(\sqrt{D_x D_y} + D_{xy}\right) \quad \left(\frac{h_s}{a_s} \ge \left(\frac{D_y}{D_x}\right)^{0.25}\right)",
            r"D_x = D + \frac{E I_{sx}}{a_y}, \quad D_y = D + \frac{E I_{sy}}{a_x}",
            r"D_{xy} = D + \frac{1}{2}\left(\frac{G J_{sx}}{a_x} + \frac{G J_{sy}}{a_y}\right)",
            r"\sigma_{bcr} = \frac{6\pi^2}{a_s^2 t} \left(\frac{a_s^2}{h_s^2} D_y + 2 D_{xy} + D_x \frac{h_s^2}{a_s^2}\right)",
            r"\sigma_{bcr} = \frac{12\pi^2}{a_s^2 t} \left(\sqrt{D_x D_y} + D_{xy}\right) \quad \left(\frac{h_s}{a_s} \ge \frac{2}{3}\left(\frac{D_y}{D_x}\right)^{0.25}\right)",
        ],
    },
    "mechanical/G-8510": {
        "group": "steel-systems",
        "slug": "g-8510-gb-performance-coefficients",
        "featured_case": "G-8510-V1",
        "guidance": (
            "Use this for the performance-based seismic design of a steel frame or braced frame to GB 50017 chapter 17: give the performance level, the fortification category, the steels and the system, and optionally the capacity and the fortification-earthquake actions of the beam end, brace or link, and it returns the minimum and actual performance coefficients, the overstrength factor and the lowest ductility class."
        ),
        "formulas_latex": [
            r"\Omega_{min} = 1.10,\ 0.9,\ 0.70,\ 0.55,\ 0.45,\ 0.35,\ 0.28 \ (\text{performance } 1 \text{ to } 7)",
            r"\Omega_i \ge \beta_e \Omega_{i,min}, \quad \beta_e = 1.0 \ (\text{plastic zone}), \ \ge 1.1 \eta_y \ (\text{others})",
            r"\text{frame: } \Omega_0 = (W_E f_y - M_{GE} - 0.4 M_{Evk2}) / M_{Ehk2}",
            r"\text{brace: } \Omega_0 = \frac{N'_{br} - N'_{GE} - 0.4 N'_{Evk2}}{(1 + 0.7 \beta_i) N'_{Ehk2}}",
            r"\text{link: } N_{p,l} = N_{GE} + 0.28 N_{Ehk2} + 0.4 N_{Evk2}",
            r"N_{p,l} \le 0.15 A f_y: \ \text{lesser of} \ \frac{W_{p,l} f_y - M_{GE} - 0.4 M_{Evk2}}{M_{Ehk2}}",
            r"\text{and} \ \frac{V_l - V_{GE} - 0.4 V_{Evk2}}{V_{Ehk2}}",
            r"N_{p,l} > 0.15 A f_y: \ 1.2 W_{p,l} f_y [1 - N_{p,l}/(A f_y)] \ \text{and} \ V_{lc}",
            r"\beta_{br,ei} = 1.1 \eta_y (1 + 0.7 \beta_i), \quad \beta_i \le 0.714",
        ],
    },
    "mechanical/G-8509": {
        "group": "steel-systems",
        "slug": "g-8509-gb-capacity-design-forces",
        "featured_case": "G-8509-V1",
        "guidance": (
            "Use this for the capacity-design forces of GB 50017 chapter 17: give the member type, the yield strength and either the end section moduli and clear length of a beam or column, or the brace areas, angles, slenderness and section class of a brace system, and it returns the plastic-hinge shear, the axial force in the brace beam or the unbalanced force on a chevron beam. It also gives the required ultimate capacity of connections (η_j of table 17.2.9) and of X or chevron brace joints."
        ),
        "formulas_latex": [
            r"V_{pb} = V_{Gb} + \frac{W_{Eb,A} f_y + W_{Eb,B} f_y}{l_n}",
            r"V_{pc} = V_{Gc} + \frac{W_{Ec,A} f_y + W_{Ec,B} f_y}{h_n}",
            r"N = A_{br1} f_y \cos\alpha_1 - \eta \varphi A_{br2} f_y \cos\alpha_2",
            r"\eta = 0.65 + 0.35 \tanh(4 - 10.5 \lambda_{n,br}), \quad \lambda_{n,br} = \frac{\lambda_{br}}{\pi} \sqrt{f_y/E}",
            r"V = \eta_{red} (1 - \eta\varphi) A_{br} f_y \sin\alpha, \quad \times 0.5 \ \text{(top storey)}",
            r"\eta_{red} = 1.25 - 0.75 \frac{V_{P,F}}{V_{br,k}}, \quad 0.3 \le \eta_{red} \le 1.0",
            r"M_u^j \ge \eta_j W_E f_y, \quad V_u^j \ge 1.2 \cdot 2 W_E f_y / l_n + V_{Gb}",
            r"N_{ubr}^j \ge \eta_j A_{br} f_y, \quad M_{ub,sp}^j \ge \eta_j W_{Ec} f_y, \quad M_{u,base}^j \ge \eta_j M_{pc}",
            r"\text{X joint: } V = \max(\eta\varphi F_1 + F_2 + V_G,\ F_1 + \eta\varphi F_2 - V_G), \quad F_i = A_{bri} f_y \sin\alpha_i",
            r"\text{chevron joint: } V = A_{br} f_y \sin\alpha + V_G, \quad \text{joint} \ge \eta_j V",
        ],
    },
    "mechanical/G-8301": {
        "group": "steel-beams",
        "slug": "g-8301-plain-material-fatigue",
        "featured_case": "G-8301-V1",
        "guidance": (
            "Use this to check fatigue of plain steel base metal: pick the EN 1993-1-9 Table 8.1 detail (rolled plate or section, seamless tube, cut edge, shear) or the AISC 360 Table A-3.1 section 1 detail (base metal, cope, weld access hole, hole), give the maximum and minimum nominal stress and the number of cycles, and it returns the stress range, the fatigue strength and the utilisation."
        ),
        "formulas_latex": [
            r"\text{EN: } \Delta\sigma_R = \Delta\sigma_C (2 \times 10^6/N)^{1/3} \ (N \le 5 \times 10^6), \quad \Delta\sigma_D = 0.737 \Delta\sigma_C",
            r"\text{spectrum: } \Delta\sigma_R = \Delta\sigma_D (5 \times 10^6/N)^{1/5}, \quad \Delta\sigma_L = 0.549 \Delta\sigma_D",
            r"\text{shear: } \Delta\tau_R = \Delta\tau_C (2 \times 10^6/N)^{1/5}, \quad \Delta\tau_L = 0.457 \Delta\tau_C",
            r"\gamma_{Ff} \Delta\sigma \le \Delta\sigma_R / \gamma_{Mf}, \quad \Delta\sigma = \Delta\sigma_t + 0.6 \Delta\sigma_c",
            r"\text{AISC: } F_{SR} = 6900 (C_f/n_{SR})^{0.333} \ge F_{TH}, \quad \Delta\sigma \le F_{SR}",
        ],
    },
    "mechanical/G-6405": {
        "group": "steel-joints",
        "slug": "g-6405-gb-rectangular-tube-joints",
        "featured_case": "G-6405-V4",
        "guidance": (
            "Use this to check a truss joint where a rectangular or circular branch is welded without stiffeners to a rectangular hollow section chord to GB 50017 13.4.2: give the joint type (T, Y, X, gapped or overlapped K and N, or gapped KT), the chord and branch sizes and strengths, the angle the chord compressive stress and any face or side plate reinforcement, and it returns the branch axial capacity with each failure mode the axial capacity of the chord in the gap, and for T joints the axial and moment interaction."
        ),
        "formulas_latex": [
            r"\beta \le 0.85: \ N_{ui} = 1.8 \left(\frac{h_i}{b C \sin\theta_i} + 2\right) \frac{t^2 f}{C \sin\theta_i} \psi_n, \quad C = (1-\beta)^{0.5}",
            r"\psi_n = 1.0 - \frac{0.25 \sigma}{\beta f} \ (\text{chord compressed}), \quad 1.0 \ (\text{tension})",
            r"\beta = 1.0: \ N_{ui} = \left(\frac{2 h_i}{\sin\theta_i} + 10 t\right) \frac{t f_k}{\sin\theta_i} \psi_n, \quad \text{X: } \frac{2 h t f_v}{\sin\theta_i}",
            r"f_k = f, \ 0.8 \varphi f \ (\text{T, Y}), \ 0.65 \sin\theta_i \varphi f \ (\text{X}), \quad \lambda = 1.73 \left(\frac{h}{t} - 2\right) \sqrt{\frac{1}{\sin\theta_i}}",
            r"N_{ui} = 2.0 (h_i - 2 t_i + b_{ei}) t_i f_i, \quad b_{ei} = \frac{10}{b/t} \frac{t f_y}{t_i f_{yi}} b_i \le b_i",
            r"N_{ui} = 2.0 \left(\frac{h_i}{\sin\theta_i} + b'_{ei}\right) \frac{t f_v}{\sin\theta_i}, \quad b'_{ei} = \frac{10}{b/t} b_i \le b_i",
            r"\text{K gap: } N_{ui} = \frac{8}{\sin\theta_i} \beta \left(\frac{b}{2t}\right)^{0.5} t^2 f \psi_n, \quad \frac{A_v f_v}{\sin\theta_i}",
            r"\text{K gap: } N_{ui} = 2.0 \left(h_i - 2 t_i + \frac{b_i + b_{ei}}{2}\right) t_i f_i",
            r"\text{K gap: } N_{ui} = 2.0 \left(\frac{h_i}{\sin\theta_i} + \frac{b_i + b'_{ei}}{2}\right) \frac{t f_v}{\sin\theta_i} \ (\beta \le 1 - 2t/b)",
            r"A_v = (2h + \alpha b) t, \quad \alpha = \sqrt{\frac{3 t^2}{3 t^2 + 4 a^2}}",
            r"N = (A - \alpha_v A_v) f, \quad \alpha_v = 1 - \sqrt{1 - (V/V_p)^2}, \quad V_p = A_v f_v",
            r"\text{overlap } 25\text{–}50\%: \ N_{ui} = 2.0 \left[(h_i - 2 t_i) \frac{\eta_{ov}}{0.5} + \frac{b_{ei} + b_{ej}}{2}\right] t_i f_i",
            r"50\text{–}80\%: \ 2.0 \left(h_i - 2 t_i + \frac{b_{ei} + b_{ej}}{2}\right) t_i f_i, \quad 80\text{–}100\%: \ \frac{b_i + b_{ej}}{2}",
            r"b_{ej} = \frac{10}{b_j/t_j} \frac{t_j f_{yj}}{t_i f_{yi}} b_i \le b_i, \quad \frac{N_{uj}}{A_j f_{yj}} \le \frac{N_{ui}}{A_i f_{yi}}",
            r"\text{13.4.3: } \left(\frac{N}{N^*_{u1}}\right)^2 + \left(\frac{M}{M_{u1}}\right)^2 \le 1 \ (\beta \le 0.85, n \le 0.6), \quad \frac{N}{N^*_{u1}} + \frac{M}{M_{u1}} \le 1",
            r"N^*_{u1} = t^2 f \left[\frac{h_1/b}{1-\beta}(2 - n^2) + \frac{4}{\sqrt{1-\beta}}(1 - n^2)\right], \quad n = \sigma/f",
            r"M_{u1} = t^2 h_1 f \left(\frac{b}{2 h_1} + \frac{2}{\sqrt{1-\beta}} + \frac{h_1/b}{1-\beta}\right)(1 - n^2)",
            r"\beta > 0.85: \ M_{u1} = \min\left(\left[W_1 - \left(1 - \frac{b_e}{b}\right) b_1 t_1 (h_1 - t_1)\right] f_1, \ M_{wall}\right)",
            r"M_{wall} = 0.595 t (h_1 + 5t)^2 (1 - 0.3n) f \ (t \le 2.75\,\text{mm})",
            r"M_{wall} = 0.0025 t (t^2 - 26.8 t + 304.6)(h_1 + 5t)^2 (1 - 0.3n) f \ (t \le 14\,\text{mm})",
            r"\text{face plate, tension: } N_{ui} = 1.8 \left(\frac{h_i}{b_p C_p \sin\theta_i} + 2\right) \frac{t_p^2 f_p}{C_p \sin\theta_i}",
            r"C_p = (1 - \beta_p)^{0.5}, \quad \beta_p = b_i/b_p",
            r"\text{face plate, compression } (\beta_p \le 0.8): \ l_p \ge \frac{2b}{\sin\theta_i}, \quad t_p \ge 4 t_1 - t",
            r"\text{face plate, K gap: } t \to t_p, \ f \to f_p",
            r"\text{side plates: } t \to t + t_p, \quad A_v = 2h(t + t_p)",
            r"\text{KT gap: K expressions with } \beta = \frac{b_1 + b_2 + b_3 + h_1 + h_2 + h_3}{6 b}",
            r"\text{KT: } N_{u1} \sin\theta_1 \ge N_2 \sin\theta_2 + N_3 \sin\theta_3, \quad N_{u1} \ge N_1",
        ],
    },
    "mechanical/G-6404": {
        "group": "steel-joints",
        "slug": "g-6404-gb-circular-tube-joints",
        "featured_case": "G-6404-V7",
        "guidance": (
            "Use this to check a truss or frame joint where a circular branch is welded without stiffeners to a circular hollow section chord to GB 50017 13.3: give the joint type (X, T or Y, gapped or overlapped K, DY, DK or KT, spatial TT, KK or KT, or T and X with a rectangular branch), the chord and branch sizes and strengths, the angles and the chord stress, and it returns the branch axial capacity with the punching shear check, and for T, Y and X joints the in-plane and out-of-plane moment capacities and the combined check."
        ),
        "formulas_latex": [
            r"\text{X: } N_{cX} = \frac{5.45}{(1 - 0.81\beta)\sin\theta} \psi_n t^2 f, \quad N_{tX} = 0.78 \left(\frac{D}{t}\right)^{0.2} N_{cX}",
            r"\beta = D_i/D, \quad \psi_n = 1 - 0.3\frac{\sigma}{f_y} - 0.3\left(\frac{\sigma}{f_y}\right)^2",
            r"\text{T, Y: } N_{cT} = \frac{11.51}{\sin\theta} \left(\frac{D}{t}\right)^{0.2} \psi_n \psi_d t^2 f",
            r"\psi_d = 0.069 + 0.93\beta \ (\beta \le 0.7), \quad 2\beta - 0.68 \ (\beta > 0.7)",
            r"N_{tT} = 1.4 N_{cT} \ (\beta \le 0.6), \quad (2 - \beta) N_{cT} \ (\beta > 0.6)",
            r"\text{K gap: } N_{cK} = \frac{11.51}{\sin\theta_c} \left(\frac{D}{t}\right)^{0.2} \psi_n \psi_d \psi_a t^2 f, \quad N_{tK} = \frac{\sin\theta_c}{\sin\theta_t} N_{cK}",
            r"\psi_a = 1 + \frac{2.19}{1 + 7.5a/D} \left(1 - \frac{20.1}{6.6 + D/t}\right)(1 - 0.77\beta)",
            r"\text{K overlap: } N = \left(\frac{29}{\psi_q + 25.2} - 0.074\right) A_i f_i",
            r"\psi_q = \beta^{\eta_{ov}} \gamma \tau^{0.8 - \eta_{ov}}, \quad \gamma = \frac{D}{2t}, \quad \tau = \frac{t_i}{t}",
            r"N_{si} = \pi \frac{1 + \sin\theta_i}{2\sin^2\theta_i} t D_i f_v",
            r"M_{iT} = Q_x Q_f \frac{D_i t^2 f}{\sin\theta}, \quad Q_x = 6.09 \beta \gamma^{0.42}",
            r"M_{oT} = Q_y Q_f \frac{D_i t^2 f}{\sin\theta}, \quad Q_y = 3.2 \gamma^{0.5\beta^2}",
            r"Q_f = 1 - 0.3 n_p - 0.3 n_p^2, \quad n_p = \frac{N_{0p}}{A f_y} + \frac{M_{0p}}{W f_y}",
            r"M_{siT} = \frac{1 + 3\sin\theta}{4\sin^2\theta} D_i^2 t f_v, \quad M_{soT} = \frac{3 + \sin\theta}{4\sin^2\theta} D_i^2 t f_v",
            r"\frac{N}{N_j} + \frac{M_i}{M_{iT}} + \frac{M_o}{M_{oT}} \le 1.0",
            r"k_r = 0.23 \tau_r^{1.18} \beta^{-0.68} + 1 \ (\text{compression}), \quad 1.13 \tau_r^{0.59} \ (\text{tension})",
            r"\text{DY: } N_{cDY} = N_{cX}",
            r"\text{DK sym.: } N_1 \sin\theta_1 + N_2 \sin\theta_2 \le \max(N_{X1} \sin\theta_1, N_{X2} \sin\theta_2)",
            r"\text{DK antisym.: } N_1 \le N_{cK}, \quad N_2 \le N_{tK}",
            r"\sqrt{\left(\frac{\sum N_i \sin\theta_i}{V_{pl}}\right)^2 + \left(\frac{N_a}{N_{pl}}\right)^2} \le 1, \quad V_{pl} = \frac{2}{\pi} A f_v, \quad N_{pl} = \pi (D - t) t f",
            r"\text{KT: } N_1 \sin\theta_1 + N_3 \sin\theta_3 \le N_{cK1} \sin\theta_1, \quad N_2 \sin\theta_2 \le N_{cK1} \sin\theta_1",
            r"\text{KT, vertical in tension: also } N_1 \le N_{cK1}; \quad \psi_a \text{ with } \beta = \frac{D_1 + D_2 + D_3}{3D}",
            r"\text{TT: } N_{cTT} = N_{tTT} = \psi_{a0} N_{cT}, \quad \psi_{a0} = 1.28 - 0.64 \frac{a_0}{D} \le 1.1",
            r"\text{KK: } \mu_{KK} N_{cK}, \ \mu_{KK} N_{tK}; \quad \mu_{KK} = 0.9, \ \text{full overlap } 0.74 \gamma^{0.1} e^{0.6 \zeta_t}, \ \zeta_t = \frac{q_0}{D}",
            r"\text{spatial KT: } N_{cKT} = Q_n \mu_{KT} N_{cK}, \quad N_{tKT} = Q_n \mu_{KT} N_{tK}",
            r"\text{T branch of spatial KT: } N_{KT} = |n_{TK}| N_{cKT}",
            r"Q_n = \frac{1}{1 + \frac{0.7 n_{TK}^2}{1 + 0.6 n_{TK}^2}}, \quad n_{TK} = \frac{N_T}{|N_{cK}|}",
            r"\mu_{KT} = 1.15 \beta_T^{0.07} e^{-0.2 \zeta_0} \ (\text{gap}), \quad 1.0 \ (\text{in-plane overlap})",
            r"\mu_{KT} = 0.74 \gamma^{0.1} e^{-0.25 \zeta_0} \ (\text{full overlap}), \quad \zeta_0 = \frac{a_0}{D} \text{ or } \frac{q_0}{D}",
            r"\text{rect. T: } N_{TR} = (4 + 20 \beta_{RC}^2)(1 + 0.25 \eta_{RC}) \psi_n t^2 f",
            r"\text{rect. X: } N_{XR} = \frac{5 (1 + 0.25 \eta_{RC})}{1 - 0.81 \beta_{RC}} \psi_n t^2 f",
            r"M_{iXR} = h_1 N_{XR}, \ M_{oXR} = 0.5 b_1 N_{XR}; \quad \beta_{RC} = \frac{b_1}{D} \ge 0.4, \ \eta_{RC} = \frac{h_1}{D} \le 4",
            r"\left(\frac{N_1}{A_1} + \frac{M_{x1}}{W_{x1}} + \frac{M_{y1}}{W_{y1}}\right) t_1 \le t f_v",
        ],
    },
    "mechanical/G-8413": {
        "group": "steel-fire",
        "slug": "g-8413-gb-fire-member-check",
        "featured_case": "G-8413-V6",
        "guidance": (
            "Use this to check a steel member in fire to GB 51249-2017 by the load-bearing capacity method of 7.1 or the critical temperature method of 7.2: give the steel temperature, structural or fire-resistant steel, the ambient design strength, the design forces in fire and the section data, with α_c or α_b from tables 7.1.2 and 7.1.4 for the stability checks, and it returns f_T and E_sT at that temperature and the utilization of the chosen check; with method critical_temperature it returns the load ratios R and R', the strength critical temperature T'_d and the critical temperature T_d (enter T''_d from tables 7.2.2, 7.2.3 or 7.2.5 for the stability checks)."
        ),
        "formulas_latex": [
            r"f_T = \eta_{sT} f, \quad E_{sT} = \chi_{sT} E_s",
            r"\eta_{sT} = 1.0 \ (T_s \le 300^\circ\text{C}), \quad 0.5 - T_s/2000 \ (800 \le T_s \le 1000^\circ\text{C})",
            r"300\text{–}800^\circ\text{C}: \ \eta_{sT} = 1.24 \times 10^{-8} T_s^3 - 2.096 \times 10^{-5} T_s^2",
            r"\quad + 9.228 \times 10^{-3} T_s - 0.2168",
            r"\chi_{sT} = \frac{7T_s - 4780}{6T_s - 4760} \ (< 600^\circ\text{C}), \quad \frac{1000 - T_s}{6T_s - 2800}",
            r"\text{fire-resistant: } \eta_{sT} = \frac{6(T_s - 768)}{5(T_s - 918)}, \quad \frac{1000 - T_s}{8(T_s - 600)} \ (\ge 700^\circ\text{C})",
            r"\text{fire-resistant: } \chi_{sT} = 1 - \frac{T_s - 20}{2520}, \quad 0.75 - \frac{7(T_s - 650)}{2500}, \quad 0.5 - 0.0005 T_s",
            r"\frac{N}{A_n} \le f_T; \quad \frac{N}{\varphi_T A} \le f_T, \quad \varphi_T = \alpha_c \varphi",
            r"\frac{M}{\gamma W_n} \le f_T; \quad \frac{M}{\varphi_{bT} W} \le f_T",
            r"\varphi_{bT} = \alpha_b \varphi_b \ (\le 0.6), \quad 1.07 - \frac{0.282}{\alpha_b \varphi_b} \le 1.0",
            r"\frac{N}{A_n} + \frac{M_x}{\gamma_x W_{nx}} + \frac{M_y}{\gamma_y W_{ny}} \le f_T",
            r"\frac{N}{\varphi_{xT} A} + \frac{\beta_{mx} M_x}{\gamma_x W_x (1 - 0.8 N/N'_{ExT})} + \eta \frac{\beta_{ty} M_y}{\varphi_{byT} W_y} \le f_T",
            r"\frac{N}{\varphi_{yT} A} + \eta \frac{\beta_{tx} M_x}{\varphi_{bxT} W_x} + \frac{\beta_{my} M_y}{\gamma_y W_y (1 - 0.8 N/N'_{EyT})} \le f_T",
            r"N'_{ExT} = \frac{\pi^2 E_{sT} A}{1.1 \lambda_x^2}, \quad N'_{EyT} = \frac{\pi^2 E_{sT} A}{1.1 \lambda_y^2}",
            r"\text{frame beam: } M \le f_T W_p; \quad \text{frame column: } \frac{N}{\varphi_T A} \le 0.7 f_T",
            r"\text{7.2: } T_m \le T_d = \min(T'_d, T''_d), \quad \eta_{sT}(T'_d) = R",
            r"R = \frac{N}{A_n f}, \quad R = \frac{M}{\gamma W_n f}, \quad R = \frac{M}{W_p f}",
            r"R' = \frac{N}{\varphi A f}, \quad R' = \frac{M}{\varphi_b W f}, \quad R' = \frac{N}{0.7 \varphi A f}",
            r"R = \frac{1}{f}\left[\frac{N}{A_n} + \frac{M_x}{\gamma_x W_{nx}} + \frac{M_y}{\gamma_y W_{ny}}\right]",
            r"R'_x = \frac{1}{f}\left[\frac{N}{\varphi_x A} + \frac{\beta_{mx} M_x}{\gamma_x W_x (1 - 0.8 N/N'_{Ex})}\right.",
            r"\left. + \eta \frac{\beta_{ty} M_y}{\varphi_{by} W_y}\right], \quad N'_{Ex} = \frac{\pi^2 E_s A}{1.1 \lambda_x^2}",
        ],
    },
    "mechanical/G-8414": {
        "group": "steel-fire",
        "slug": "g-8414-gb-fire-protection-thickness",
        "featured_case": "G-8414-V1",
        "guidance": (
            "Use this to find the temperature of a steel member in a standard or hydrocarbon fire to GB 51249-2017 6.2, unprotected or with an intumescent coating, light insulation or heavy boards, or the equivalent thermal resistance and thickness of protection that keeps the member below its critical temperature for the design fire resistance time (7.2.8): give the section factor, the time and the protection data."
        ),
        "formulas_latex": [
            r"\text{standard: } T_g = T_{g0} + 345 \lg(8t + 1)",
            r"\text{hydrocarbon: } T_g = T_{g0} + 1080 (1 - 0.325 e^{-t/6} - 0.675 e^{-2.5t})",
            r"\Delta T_s = \frac{\alpha}{\rho_s c_s} \frac{F}{V} (T_g - T_s) \Delta t, \quad \rho_s = 7850, \ c_s = 600",
            r"\text{unprotected: } \alpha = \alpha_c + \alpha_r, \quad \alpha_c = 25",
            r"\alpha_r = \varepsilon_r \sigma \frac{(T_g + 273)^4 - (T_s + 273)^4}{T_g - T_s}",
            r"\text{heavy: } \alpha = \frac{1}{1 + \frac{\rho_i c_i d_i F_i}{2 \rho_s c_s V}} \frac{\lambda_i}{d_i}",
            r"\text{intumescent: } \alpha = \frac{1}{R_i}; \quad \text{light: } \alpha = \frac{\lambda_i}{d_i}",
            r"T_s = \left(\sqrt{0.044 + 5.0 \times 10^{-5} \alpha \frac{F_i}{V}} - 0.2\right) t + T_{s0}",
            r"R_i = \frac{5 \times 10^{-5}}{\left(\frac{T_d - T_{s0}}{t_m} + 0.2\right)^2 - 0.044} \frac{F_i}{V}, \quad d_i = \lambda_i R_i",
            r"\text{test: } R_i = \frac{5 \times 10^{-5}}{\left(\frac{540 - T_{s0}}{t_0} + 0.2\right)^2 - 0.044} \frac{F_i}{V}, \quad \lambda_i = \frac{d_i}{R_i}",
        ],
    },
    "mechanical/G-7203": {
        "group": "steel-cold-formed",
        "slug": "g-7203-gb-cold-formed-columns",
        "featured_case": "G-7203-V2",
        "guidance": (
            "Use this to check a cold-formed thin-wall steel member in compression and bending to GB/T 50018-2025 5.5: strength, in-plane and out-of-plane stability, biaxial bending, the bimoment term, or the flexural-torsional slenderness λ_ω of a singly symmetric open section bent in its plane of symmetry. Give the forces, the effective section data and the stability factors φ (table B.1) and φ_b (B.2)."
        ),
        "formulas_latex": [
            r"\frac{N}{A_{en}} + \frac{M_x}{W_{enx}} + \frac{M_y}{W_{eny}} \le f",
            r"\frac{N}{\varphi A_e} + \frac{\beta_m M}{(1 - \varphi N/N'_E) W_e} \le f, \quad N'_E = \frac{\pi^2 E A}{\gamma_R \lambda^2}",
            r"\frac{N}{\varphi_y A_e} + \frac{\eta M_x}{\varphi_{bx} W_{ex}} \left(+ \frac{B}{W_\omega}\right) \le f",
            r"\beta_m = 0.6 + 0.4 \frac{M_2}{M_1} \ \text{(no sway, no transverse load)}, \quad \text{else } 1.0",
            r"\frac{N}{\varphi_x A_e} + \frac{\beta_{mx} M_x}{(1 - \varphi_x N/N'_{Ex}) W_{ex}} + \frac{\eta M_y}{\varphi_{by} W_{ey}} \le f",
            r"\frac{N}{\varphi_y A_e} + \frac{\eta M_x}{\varphi_{bx} W_{ex}} + \frac{\beta_{my} M_y}{(1 - \varphi_y N/N'_{Ey}) W_{ey}} \le f",
            r"\lambda_\omega = \lambda_x \sqrt{\frac{s^2 + a^2}{2s^2} + \sqrt{\left(\frac{s^2 + a^2}{2s^2}\right)^2 - \frac{a^2 - \alpha (e_0 - e_x)^2}{s^2}}}",
            r"a^2 = e_0^2 + i_x^2 + i_y^2 + 2 e_x \left(\frac{U_y}{2 I_y} - e_0 - \xi_2 e_a\right), \quad e_x = \pm \frac{\beta_m M}{N}",
            r"s^2 = \frac{\lambda_x^2}{A}\left(\frac{I_\omega}{l_\omega^2} + 0.039 I_t\right), \quad l_\omega = \beta l; \quad \frac{N}{\varphi_\omega A_e} \le f",
            r"\left|\frac{N}{A_e} - \frac{\beta_{my} M_y}{(1 - N/N'_{Ey}) W'_{ey}}\right| \le f",
        ],
    },
    "mechanical/G-7510": {
        "group": "steel-composite",
        "slug": "g-7510-construction-stage-beam",
        "featured_case": "G-7510-V1",
        "guidance": (
            "Use this to check the steel beam of a composite floor built without props, before the concrete has hardened: the beam alone carries the wet concrete, the deck, its own weight and the construction load. It adds the EN 1994-1-1 9.3.2 ponding allowance when the sheeting sags by 1/10 of the slab depth or more, and gives the design moment, shear, utilisation and the deflection under the wet concrete. Give M_Rd for the construction stage restraints."
        ),
        "formulas_latex": [
            r"h_{c,eff} = h_c + 0.7\delta_s \quad \text{if } \delta_s \ge h/10",
            r"w_G = (\gamma_c h_{c,eff} + g_d)\, b + g_a, \quad w_Q = q_c b",
            r"w_{Ed} = \gamma_G w_G + \gamma_Q w_Q",
            r"M_{Ed} = \frac{w_{Ed} L^2}{8}, \quad V_{Ed} = \frac{w_{Ed} L}{2}",
            r"\delta = \frac{5 w_G L^4}{384 E I_a}, \quad \delta_s \le \frac{L_s}{180}",
        ],
    },
    "mechanical/G-3306": {
        "group": "steel-beams",
        "slug": "g-3306-monosymmetric-critical-moment",
        "featured_case": "G-3306-V2",
        "guidance": (
            "Use this for a plate girder or crane beam with unequal flanges, or a tee, where the doubly symmetric M_cr formula does not apply: enter the plate sizes and the loads, and it works out the shear centre, warping constant and monosymmetry constant β_y and solves the buckling problem for your moment diagram, with each load at the top flange, shear centre, centroid or bottom flange. Fork supports at both ends."
        ),
        "formulas_latex": [
            r"U = \tfrac12\int(EI_zu''^2 + GI_t\varphi'^2 + EI_w\varphi''^2)dx",
            r"W = \tfrac12\int qz_q\varphi^2dx + \tfrac12Pz_P\varphi(a)^2",
            r"\delta^2\Pi = U + \int Mu''\varphi\,dx + \tfrac12\int M\beta_y\varphi'^2dx - W",
            r"\beta_y = \dfrac{1}{I_y}\int z(y^2 + z^2)\,dA - 2z_s",
            r"z_s = \dfrac{h_s I_{z2}}{I_{z1} + I_{z2}}, \quad I_w = \dfrac{I_{z1}I_{z2}h_s^2}{I_{z1} + I_{z2}}",
            r"M_{cr,0} = \dfrac{\pi^2EI_z}{L^2}\left[\dfrac{\beta_y}{2} + \sqrt{\dfrac{\beta_y^2}{4} + \dfrac{I_w + GI_tL^2/(\pi^2E)}{I_z}}\right]",
        ],
    },
    "mechanical/G-1219": {
        "group": "steel-sections",
        "slug": "g-1219-section-kern",
        "featured_case": "G-1219-V3",
        "guidance": (
            "Use this to see how far off centre a load may act on a column, base plate or pedestal before one side goes into tension, or to get the exact ratio of the radius of gyration to the outside size when you pick a first section. Enter the shape and its dimensions, and the force and eccentricities if you want the stresses."
        ),
        "formulas_latex": [
            r"k_z = \dfrac{2I_y}{Ah}, \quad k_y = \dfrac{2I_z}{Ab}",
            r"u_k = \dfrac{|e_z|}{k_z} + \dfrac{|e_y|}{k_y} \quad \left(\text{round: } \dfrac{\sqrt{e_z^2 + e_y^2}}{k}\right)",
            r"\sigma_1 = \dfrac{N}{A}(1 + u_k), \quad \sigma_2 = \dfrac{N}{A}(1 - u_k)",
            r"i_y = \sqrt{I_y/A}, \quad i_z = \sqrt{I_z/A}",
        ],
    },
    "mechanical/G-9308": {
        "group": "steel-systems",
        "slug": "g-9308-beam-lifting-stability",
        "featured_case": "G-9308-V2",
        "guidance": (
            "Use this before you lift a long, slender plate girder with a spreader beam: enter the plates, the length, where the slings go and how high they attach above the centroid, and it gives the factor against rolling over, the tilt from an initial sweep, and the stresses. Moving the slings in from the ends or raising the attachment helps most. Inclined slings are not covered."
        ),
        "formulas_latex": [
            r"R = \dfrac{\psi wL}{2}, \quad u'' = -\dfrac{M\varphi}{EI_z}",
            r"\int\left(GI_t\varphi'^2 + EI_w\varphi''^2\right)dx + \lambda\sum Ry_r\varphi_s^2",
            r"\quad - \lambda^2\int\dfrac{M^2\varphi^2}{EI_z}dx = 0 \;\Rightarrow\; \lambda_{cr}",
            r"\lambda_r = \dfrac{y_r}{z_0}, \quad z_0 = \dfrac{\int M^2dx}{EI_z\,\psi wL}",
        ],
    },
    "mechanical/G-7605": {
        "group": "steel-composite",
        "slug": "g-7605-gb-filled-tube-column",
        "featured_case": "G-7605-V2",
        "guidance": (
            "Use this for a steel tube column filled with concrete under the Chinese code JGJ 138: pick the shape, enter the tube, the concrete and the forces, and it gives the axial resistance at your eccentricity and the shear resistance. For a circular tube also enter the length and the effective length factor; for a rectangular tube enter the stability factor from the table in the code. Bending about two axes is not covered."
        ),
        "formulas_latex": [
            r"\theta = \dfrac{f_aA_a}{f_cA_c}",
            r"N_0 = 0.9f_cA_c(1+\alpha\theta), \quad \theta \le \dfrac{1}{(\alpha-1)^2}",
            r"N_0 = 0.9f_cA_c(1+\sqrt{\theta}+\theta), \quad \theta > \dfrac{1}{(\alpha-1)^2}",
            r"N_u = \varphi_l\varphi_eN_0, \quad \varphi_l\varphi_e \le \varphi_0",
            r"\varphi_l = 1-0.115\sqrt{\dfrac{\mu kL}{D}-4}",
            r"\varphi_e = \dfrac{1}{1+1.85e_0/r_c}, \quad \dfrac{e_0}{r_c} \le 1.55",
            r"N_c = 0.9\varphi(\alpha_1f_cA_c+f_aA_a)",
        ],
    },
    "mechanical/G-8504": {
        "group": "steel-systems",
        "slug": "g-8504-gb-brace-limits",
        "featured_case": "G-8504-V1",
        "guidance": (
            "Use this to check the proportions of steel braces under the Chinese seismic standard GB/T 50011: enter the seismic grade, the steel, the slenderness and the plate ratios of the section, and it gives each limit and the largest ratio of value to limit. It also covers the beam and the brace of eccentrically braced frames. The strength of the brace is a separate check."
        ),
        "formulas_latex": [
            r"\lambda \le 120\sqrt{\dfrac{235}{f_{ay}}}, \quad \lambda \le 180 \ \text{(tension-only, grade 4)}",
            r"\dfrac{b}{t} \le k\sqrt{\dfrac{235}{f_{ay}}}",
            r"\dfrac{D}{t} \le k\,\dfrac{235}{f_{ay}}",
            r"\dfrac{h_0}{t_w} \le 90\left(1-1.65\dfrac{N}{Af}\right)\sqrt{\dfrac{235}{f_{ay}}}, \quad \dfrac{N}{Af} \le 0.14",
            r"\dfrac{h_0}{t_w} \le 33\left(2.3-\dfrac{N}{Af}\right)\sqrt{\dfrac{235}{f_{ay}}}, \quad \dfrac{N}{Af} > 0.14",
        ],
    },
    "mechanical/G-9404": {
        "group": "steel-systems",
        "slug": "g-9404-gb-pipe-rack-loads",
        "featured_case": "G-9404-V1",
        "guidance": (
            "Use this for the loads that pipes put on a pipe rack under the Chinese petrochemical load code GB 51006: enter the pipe weight, the share of the main hot pipe and the sliding surface, and it gives the thrust on a sliding, flexible or fixed rack. With the wind pressure it also gives the wind load of pipes and cable trays on one frame. The results are characteristic loads; combine them and check the frame separately."
        ),
        "formulas_latex": [
            r"\alpha = \dfrac{G_1}{G_k}",
            r"k_j = \dfrac{13\alpha - 1}{21\alpha + 1} \ge 0.2 \quad (n \ge 4,\ \alpha \le 0.6)",
            r"F_{gk} = k_j \, \mu \, G",
            r"F_{uk} = \dfrac{3 B_s k_j \Delta}{H^3}, \quad F = \min(F_{gk}, F_{uk})",
            r"W_p = 0.7 \, (D + 0.1 L) \, s \, w",
            r"W_t = 1.3 \, (h_t + 0.1 L) \, s \, w",
        ],
    },
    "mechanical/G-7407": {
        "group": "steel-combined",
        "slug": "g-7407-gb-aluminium-member",
        "featured_case": "G-7407-V1",
        "guidance": (
            "Use this to check an aluminium alloy column, beam or beam-column under the Chinese code GB 50429: enter the alloy strength, whether it is in temper T6, the section and its buckling lengths, and it gives the strength and both stability checks. Welds are included through the heat-affected zone. If a plate is slender, the effective area has to be worked out first and entered."
        ),
        "formulas_latex": [
            r"s = 1 + \alpha (\lambda_r - \lambda_{r0}) + \lambda_r^2, \quad \lambda_r = \dfrac{\lambda}{\pi} \sqrt{\dfrac{f_{0.2}}{E}}",
            r"\varphi = \eta_e \, \eta_{haz} \, \dfrac{s - \sqrt{s^2 - 4 \lambda_r^2}}{2 \lambda_r^2}",
            r"\dfrac{N}{\varphi_x A} + \dfrac{\beta_{mx} M_x}{W_{ex} (1 - \eta_1 N / N_{Ex})} + \dfrac{\eta M_y}{W_{ey}} \le f",
            r"\dfrac{N}{\varphi_y A} + \dfrac{\eta M_x}{\varphi_b W_{ex}} + \dfrac{\beta_{my} M_y}{\gamma_y W_{ey} (1 - \eta_1 N / N_{Ey})} \le f",
            r"N_E = \dfrac{\pi^2 E A}{1.2 \lambda^2}",
            r"M_{cr} = \beta_1 \dfrac{\pi^2 E I_y}{l_y^2} \left( \beta_2 e_a + \sqrt{R} \right)",
            r"R = (\beta_2 e_a)^2 + \dfrac{I_\omega}{I_y} + \dfrac{G I_t l_\omega^2}{\pi^2 E I_y}",
        ],
    },
    "mechanical/G-9408": {
        "group": "steel-systems",
        "slug": "g-9408-gb-solar-mounting",
        "featured_case": "G-9408-V1",
        "guidance": (
            "Use this for a ground-mounted, fixed-tilt solar table on a single row of cantilever steel posts under the Chinese code GB 50797: enter the table, the wind and snow pressures and the sections, and it checks the purlins and the post and gives the uplift, shear and moment on the foundation. Earthquake and temperature are left out, and the stability of the post is a separate check."
        ),
        "formulas_latex": [
            r"w_k = \pm 1.3 \, w_0",
            r"S = 1.2 G + 1.4 W, \quad 1.0 G - 1.4 W, \quad 1.2 G + 1.4 S_k",
            r"\gamma_0 \left( \dfrac{M_x}{\varphi_b W_x} + \dfrac{M_y}{W_y} \right) \le f",
            r"M_d = 1.4 \, w_k B L \, (H \sin\alpha + e)",
            r"\gamma_0 \left( \dfrac{N}{A} + \dfrac{M_d}{W} \right) \le f",
            r"\Delta = \dfrac{w_k B L}{E I} \left( \dfrac{H^3 \sin\alpha}{3} + \dfrac{e H^2}{2} \right) \le \dfrac{H}{60}",
            r"\lambda = \dfrac{2 H}{i} \le 180",
        ],
    },
    "mechanical/G-8602": {
        "group": "steel-systems",
        "slug": "g-8602-corrosion-allowance",
        "featured_case": "G-8602-V1",
        "guidance": (
            "Use this for steel that cannot be painted again during the life of the structure: enter the corrosion rate, the life of the coating and of the structure, and it gives the loss of thickness, the thickness left and, with a required thickness, when that is reached. The hosted calculation G-8601 gives the rate and the protection efficiency by corrosion class."
        ),
        "formulas_latex": [
            r"\Delta\delta = K \left[ (1 - P) \, t_l + (t - t_l) \right]",
            r"\delta_t = \delta - n \, \Delta\delta",
            r"t_r = t_l + \dfrac{(\delta - \delta_r)/n - K (1 - P) \, t_l}{K}",
        ],
    },
    "mechanical/G-1003": {
        "group": "load-basis",
        "slug": "g-1003-eurocode-uls-combinations",
        "featured_case": "G-1003-V1",
        "guidance": (
            "Use this to combine the effects of permanent, imposed, snow, wind and temperature loads on a member at the ultimate limit state by EN 1990. Enter each effect with its sign, all of one kind such as moments in kN·m, and it tries every load as the leading one and returns the largest and smallest design value. Enter your National Annex factors where they differ. Use G-1004 for deflections."
        ),
        "formulas_latex": [
            r"(6.10): \; \sum \gamma_G G + \gamma_Q Q_1 + \sum \gamma_Q \psi_{0,i} Q_i",
            r"(6.10a): \; \sum \gamma_G G + \gamma_Q \psi_{0,1} Q_1 + \sum \gamma_Q \psi_{0,i} Q_i",
            r"(6.10b): \; \sum \xi \gamma_G G + \gamma_Q Q_1 + \sum \gamma_Q \psi_{0,i} Q_i",
            r"(6.11b): \; \sum G + A_d + \psi_{1,1} Q_1 + \sum \psi_{2,i} Q_i",
            r"(6.12b): \; \sum G + A_{Ed} + \sum \psi_{2,i} Q_i",
        ],
    },
    "mechanical/G-1004": {
        "group": "load-basis",
        "slug": "g-1004-eurocode-sls-combinations",
        "featured_case": "G-1004-V1",
        "guidance": (
            "Use this to combine deflections, stresses or other effects at the serviceability limit state by EN 1990. It returns the largest and smallest value in the characteristic, frequent and quasi-permanent combinations, trying every variable load as the leading one. Compare the result with the limit your project sets for that combination."
        ),
        "formulas_latex": [
            r"(6.14b): \; \sum G + Q_1 + \sum \psi_{0,i} Q_i",
            r"(6.15b): \; \sum G + \psi_{1,1} Q_1 + \sum \psi_{2,i} Q_i",
            r"(6.16b): \; \sum G + \sum \psi_{2,i} Q_i",
        ],
    },
    "mechanical/G-1001": {
        "group": "load-basis",
        "slug": "g-1001-asce-lrfd-combinations",
        "featured_case": "G-1001-V1",
        "guidance": (
            "Use this to combine the effects of dead, live, roof, wind, earthquake and other loads on a member for strength design by ASCE 7-02. Enter each nominal effect with its sign, all of one kind such as moments, and it returns the largest and smallest factored effect and the number of the governing combination. Check which edition your building code adopts. Use G-1002 for allowable stress design."
        ),
        "formulas_latex": [
            r"1: \; 1.4(D + F)",
            r"2: \; 1.2(D + F + T) + 1.6(L + H) + 0.5(L_r \text{ or } S \text{ or } R)",
            r"3: \; 1.2D + 1.6(L_r \text{ or } S \text{ or } R) + (L \text{ or } 0.8W)",
            r"4: \; 1.2D + 1.6W + L + 0.5(L_r \text{ or } S \text{ or } R)",
            r"5: \; 1.2D + 1.0E + L + 0.2S",
            r"6: \; 0.9D + 1.6W + 1.6H",
            r"7: \; 0.9D + 1.0E + 1.6H",
        ],
    },
    "mechanical/G-1002": {
        "group": "load-basis",
        "slug": "g-1002-asce-asd-combinations",
        "featured_case": "G-1002-V1",
        "guidance": (
            "Use this to combine nominal load effects on a member for allowable stress design by ASCE 7-02. It returns the largest and smallest effect and the number of the governing combination, with the factor 0.75 on variable loads that act together. Check which edition your building code adopts. Use G-1001 for strength design."
        ),
        "formulas_latex": [
            r"1: \; D + F",
            r"2: \; D + H + F + L + T",
            r"3: \; D + H + F + (L_r \text{ or } S \text{ or } R)",
            r"4: \; D + H + F + 0.75(L + T) + 0.75(L_r \text{ or } S \text{ or } R)",
            r"5: \; D + H + F + (W \text{ or } 0.7E)",
            r"6: \; D + H + F + 0.75(W \text{ or } 0.7E) + 0.75L + 0.75(L_r \text{ or } S \text{ or } R)",
            r"7: \; 0.6D + W + H",
            r"8: \; 0.6D + 0.7E + H",
        ],
    },
    "mechanical/G-1005": {
        "group": "load-basis",
        "slug": "g-1005-gb-load-combinations",
        "featured_case": "G-1005-V1",
        "guidance": (
            "Use this to combine load effects on a member by the Chinese codes, with the factors 1.3 and 1.5 in force since 2022. Enter each characteristic effect with its sign and the ψ factors of the floor live load, and it tries every variable load as the leading one and returns the largest and smallest value for strength and for deflection checks. Use L-8107 for the seismic combination."
        ),
        "formulas_latex": [
            r"\text{fundamental: } \gamma_0 \left( \sum \gamma_G S_G + \gamma_Q \gamma_L S_1 + \sum \gamma_Q \gamma_L \psi_c S_j \right)",
            r"\text{accidental: } \sum S_G + S_{Ad} + (\psi_f \text{ or } \psi_q) S_1 + \sum \psi_q S_j",
            r"\text{standard: } \sum S_G + S_1 + \sum \psi_c S_j",
            r"\text{frequent: } \sum S_G + \psi_f S_1 + \sum \psi_q S_j",
            r"\text{quasi-permanent: } \sum S_G + \sum \psi_q S_j",
        ],
    },
    "mechanical/G-4606": {
        "group": "steel-combined",
        "slug": "g-4606-is-800-member-design",
        "featured_case": "G-4606-V1",
        "guidance": (
            "Use this to check a rolled or welded I-section as a tie, column, beam or beam-column by the Indian standard IS 800:2007. Enter the section, the effective lengths and the factored forces, and it returns each design strength and the largest utilization. Slender sections and very deep webs are refused."
        ),
        "formulas_latex": [
            r"T_d = \min\left(\frac{A_g f_y}{\gamma_{m0}}, \frac{0.9 A_n f_u}{\gamma_{m1}}\right)",
            r"P_d = A \chi \frac{f_y}{\gamma_{m0}}",
            r"\chi = \frac{1}{\phi + \sqrt{\phi^2 - \lambda^2}}",
            r"\phi = 0.5 \left[ 1 + \alpha (\lambda - 0.2) + \lambda^2 \right]",
            r"M_d = \beta_b Z_p \chi_{LT} \frac{f_y}{\gamma_{m0}}",
            r"M_{cr} = c_1 \sqrt{\frac{\pi^2 E I_y}{L^2} \left( G I_t + \frac{\pi^2 E I_w}{L^2} \right)}",
            r"V_d = \frac{A_v f_y}{\sqrt{3} \gamma_{m0}}",
            r"\left( \frac{M_y}{M_{ndy}} \right)^{\alpha_1} + \left( \frac{M_z}{M_{ndz}} \right)^2 \le 1",
            r"\frac{P}{P_{dy}} + K_y C_{my} \frac{M_y}{M_{dy}} + K_{LT} \frac{M_z}{M_{dz}} \le 1",
            r"\frac{P}{P_{dz}} + 0.6 K_y C_{my} \frac{M_y}{M_{dy}} + K_z C_{mz} \frac{M_z}{M_{dz}} \le 1",
        ],
    },
    "mechanical/G-9409": {
        "group": "steel-systems",
        "slug": "g-9409-scaffold-upright",
        "featured_case": "G-9409-V1",
        "guidance": (
            "Use this to check one tubular upright of a scaffold, falsework or shoring tower between two ledger levels that are held by bracing or ties. Enter the tube, the lift height and the factored axial load, with wind if it acts on the tube. It returns the utilization, the largest axial load, the horizontal force for the bracing and the site tolerances."
        ),
        "formulas_latex": [
            r"\frac{F_c}{A p_y} + \frac{M}{M_c} \le 1",
            r"M = \frac{F_c \delta}{1 - F_c / N_{cr}} + F_c e_o \sec u + \frac{w E I}{F_c} (\sec u - 1)",
            r"u = \frac{\pi}{2} \sqrt{\frac{F_c}{N_{cr}}}",
            r"\delta = \frac{L}{500 \sqrt{n}}",
            r"\phi = \begin{cases} 0.01 & H \le 10\ \text{m} \\ 0.1 / H & H > 10\ \text{m} \end{cases}",
            r"F_h = \phi F_c",
        ],
    },
    "mechanical/G-8512": {
        "group": "steel-systems",
        "slug": "g-8512-en-capacity-design-forces",
        "featured_case": "G-8512-V1",
        "guidance": (
            "Use this after the seismic analysis of a steel building in ductility class DCM or DCH. Enter the smallest ratio of plastic resistance to design force among the dissipative zones, and the member forces from the non-seismic and the seismic actions. It returns the raised forces for the columns and braces that must stay elastic, the connection resistance and the section class."
        ),
        "formulas_latex": [
            r"\Omega = r_{\min} \quad \text{or} \quad 1.5\,r_{\min} \text{ for links}",
            r"N_{Ed} = N_G + 1.1\,\gamma_{ov}\,\Omega\,N_E",
            r"M_{Ed} = M_G + k_M M_E, \quad V_{Ed} = V_G + k_M V_E",
            r"k_M = \begin{cases} 1.1\,\gamma_{ov}\,\Omega & \text{moment frame, inverted pendulum} \\ 1 & \text{braced frame} \end{cases}",
            r"R_d \ge 1.1\,\gamma_{ov}\,R_{fy}",
        ],
    },
    "mechanical/G-9208": {
        "group": "steel-systems",
        "slug": "g-9208-masonry-lintel",
        "featured_case": "G-9208-V1",
        "guidance": (
            "Use this for a loose steel angle, channel or small beam that carries masonry over a door or window. Say whether the wall can arch over the opening, enter the wall, the opening and the section properties, and it returns the bending stress, the deflection and the pressure on the bearings. Take the load angle and the limits from your masonry code."
        ),
        "formulas_latex": [
            r"L = L_n + b",
            r"h = \frac{L}{2} \tan\theta, \quad p = \gamma t h",
            r"w = w_o + \gamma t H \quad \text{(no arching)}",
            r"M = \frac{w L^2}{8} + \frac{p L^2}{12}",
            r"R = \frac{w L}{2} + \frac{p L}{4}",
            r"\delta = \frac{5 w L^4}{384 E I} + \frac{p L^4}{120 E I}",
            r"\sigma = \frac{M}{Z}, \quad f_b = \frac{R}{b c}",
        ],
    },
    "mechanical/G-8207": {
        "group": "steel-beams",
        "slug": "g-8207-surge-girder",
        "featured_case": "G-8207-V1",
        "guidance": (
            "Use this for the horizontal structure beside a crane runway girder that takes the side thrust of the crane. Choose a surge plate with an edge member or a horizontal truss, enter the vertical and lateral moments, and it returns the combined stress in the top flange, the stress in the edge member and the lateral deflection. Find the moments first with the crane girder calculation."
        ),
        "formulas_latex": [
            r"\sigma_f = \frac{M_x}{W_x} + \sigma_y",
            r"\text{Plate: } \sigma_y = \frac{M_y (y_c + b_f / 2)}{I}",
            r"\text{Plate: } \sigma_e = \frac{M_y (s + c_e - y_c)}{I}",
            r"\text{Truss: } N = \frac{M_y}{s}, \quad \sigma_y = \frac{N}{b_f t_f} + \frac{6 M_{loc}}{t_f b_f^2}",
            r"\text{Truss: } \sigma_e = \frac{N}{A_e}, \quad D = \frac{V_y}{\sin\alpha}",
            r"\delta = \frac{5 (M_y / \gamma) L^2}{48 E I}",
        ],
    },
    "mechanical/G-9607": {
        "group": "steel-systems",
        "slug": "g-9607-erection-column-wind",
        "featured_case": "G-9607-V1",
        "guidance": (
            "Use this when a steel column has to stand alone for a night or a weekend before beams and bracing are in place. Enter the wind for the erection period and the column, and choose whether it stands on its anchor bolts or is held by guys. It returns the bolt tension or the guy force with the forces on the base and the ground anchors."
        ),
        "formulas_latex": [
            r"q = p C_f b",
            r"M_1 = \frac{q H^2}{2} + F_t H",
            r"k = \frac{1}{1 - W / W_{cr}}, \quad W_{cr} = \frac{7.837 E I}{H^2}",
            r"M = k M_1, \quad T = \frac{1}{n} \max\left(0, \frac{M}{d} - \frac{W}{2}\right)",
            r"\delta = \frac{k}{E I} \left( \frac{q H^4}{8} + \frac{F_t H^3}{3} \right)",
            r"S = \frac{M_1}{h_g \cos\alpha} + S_0",
            r"N = W + (S + S_0) \sin\alpha, \quad V = |q H + F_t - S_h + S_0 \cos\alpha|",
        ],
    },
    "mechanical/G-9102": {
        "group": "steel-systems",
        "slug": "g-9102-floor-frame-gravity",
        "featured_case": "G-9102-V1",
        "guidance": (
            "Use this to size beams and columns of a multi-storey rigid frame for vertical load before a full model exists. Enter the bays and columns of one floor with their stiffness and loads. The floor is solved with the columns above and below it, and the calculation returns the end, span and column moments of the bay you choose. Run it for each floor and add the column moments of the two floors that meet in a storey."
        ),
        "formulas_latex": [
            r"\sum K_c \theta_i + \sum k_b (4 \theta_i + 2 \theta_j) = \sum \pm \frac{w L^2}{12}",
            r"K_c = 4 \left(1 - \frac{r}{2}\right) \frac{E I_c}{h}",
            r"M_{far} = 2 (1 - 2 r) \frac{E I_c \theta}{h}",
            r"M_L = \frac{w L^2}{12} - k_b (4 \theta_L + 2 \theta_R)",
            r"M_R = \frac{w L^2}{12} + k_b (4 \theta_R + 2 \theta_L)",
            r"V_L = \frac{w L}{2} + \frac{M_L - M_R}{L}",
            r"M_s = \frac{V_L^2}{2 w} - M_L",
        ],
    },
    "mechanical/G-7101": {
        "group": "steel-cold-formed",
        "slug": "g-7101-is-effective-width",
        "featured_case": "G-7101-V1",
        "guidance": (
            "Use this for each flat part of a cold-formed section in compression. Choose how its edges are held and enter the flat width, the thickness and the yield point. A stiffened part gets an effective width, a part with a free edge gets a lower allowable stress. The rules are those of IS 801:1975, an allowable stress method. For European or Chinese design use the calculations for EN 1993-1-3 or GB 50018."
        ),
        "formulas_latex": [
            r"\frac{b}{t} = \frac{2120}{\sqrt{f}} \left[1 - \frac{465}{(w/t) \sqrt{f}}\right]",
            r"\frac{b}{t} = \frac{2710}{\sqrt{f}} \left[1 - \frac{600}{(w/t) \sqrt{f}}\right]",
            r"\frac{b_e}{t} = \frac{b}{t} - 0.10 \left(\frac{w}{t} - 60\right)",
            r"F_c = F_y \left[0.767 - 3.15 \times 10^{-4} \frac{w}{t} \sqrt{F_y}\right]",
            r"F_c = \frac{562000}{(w/t)^2}",
        ],
    },
    "mechanical/G-7102": {
        "group": "steel-cold-formed",
        "slug": "g-7102-is-lip-stiffeners",
        "featured_case": "G-7102-V1",
        "guidance": (
            "Use this when you choose the lip of a channel or Z-section, or a fold in a wide flange. It returns the smallest lip depth or moment of inertia that lets the flat part count as stiffened, and the part of the stiffener area that is effective. The effective width itself, with all kinds of edges, is in mechanical/G-7101."
        ),
        "formulas_latex": [
            r"I_{min} = 1.83\, t^4 \sqrt{(w/t)^2 - \frac{281200}{F_y}} \ge 9.2\, t^4",
            r"d_{min} = 2.8\, t \left[(w/t)^2 - \frac{281200}{F_y}\right]^{1/6} \ge 4.8\, t",
            r"\alpha = 3 - \frac{2 b_e}{w} - \frac{1}{30} \left(1 - \frac{b_e}{w}\right) \frac{w}{t}",
            r"A_{ef} = \alpha A_{st}",
        ],
    },
    "mechanical/G-7103": {
        "group": "steel-cold-formed",
        "slug": "g-7103-is-axial-compression",
        "featured_case": "G-7103-V1",
        "guidance": (
            "Use this for studs, struts and truss members of cold-formed steel in axial compression. For a channel, hat or T-section that is free to twist, choose singly_symmetric and enter the torsion properties, since twisting often governs. The factor Q brings in local buckling and comes from the effective widths of mechanical/G-7101. The method is the allowable stress design of IS 801:1975."
        ),
        "formulas_latex": [
            r"F_{a1} = \frac{12}{23} Q F_y - \frac{3 (Q F_y\, KL/r)^2}{23 \pi^2 E}",
            r"F_{a1} = \frac{12 \pi^2 E}{23 (KL/r)^2}",
            r"C_c = \sqrt{\frac{2 \pi^2 E}{F_y}}",
            r"F_{a2} = 0.522\, Q F_y - \frac{(Q F_y)^2}{7.67\, \sigma_{TFO}}",
            r"\sigma_{TFO} = \frac{(\sigma_{ex} + \sigma_t) - \sqrt{(\sigma_{ex} + \sigma_t)^2 - 4 \beta \sigma_{ex} \sigma_t}}{2 \beta}",
            r"\sigma_t = \frac{1}{A r_0^2} \left[G J + \frac{\pi^2 E C_w}{(KL_t)^2}\right]",
            r"P_a = A \min(F_{a1}, F_{a2})",
        ],
    },
    "mechanical/G-7104": {
        "group": "steel-cold-formed",
        "slug": "g-7104-is-lateral-buckling",
        "featured_case": "G-7104-V1",
        "guidance": (
            "Use this for purlins, joists and other cold-formed beams whose compression flange is held only at some points. It returns the allowable bending stress and moment, and the largest brace spacing at which the full stress still holds. Enter an unstiffened flange's own allowable stress from mechanical/G-7101 as well. The method is the allowable stress design of IS 801:1975."
        ),
        "formulas_latex": [
            r"\lambda_b = \frac{L^2 S_{xc}}{d\, I_{yc}}",
            r"\lambda_1 = \frac{0.36 \pi^2 E C_b}{F_y}",
            r"\lambda_2 = \frac{1.8 \pi^2 E C_b}{F_y}",
            r"F_b = \frac{2}{3} F_y - \frac{F_y^2 \lambda_b}{5.4 \pi^2 E C_b}",
            r"F_b = \frac{0.6 \pi^2 E C_b}{\lambda_b}",
            r"C_b = 1.75 + 1.05 \frac{M_1}{M_2} + 0.3 \left(\frac{M_1}{M_2}\right)^2 \le 2.3",
        ],
    },
    "mechanical/G-7109": {
        "group": "steel-cold-formed",
        "slug": "g-7109-is-web-crippling",
        "featured_case": "G-7109-V1",
        "guidance": (
            "Use this where a cold-formed beam rests on a support or carries a concentrated load without a stiffener. Enter the web, the bend radius and the bearing length. If the allowable load is too small, use a longer bearing, a cleat, or two channels back to back. The method is the allowable stress design of IS 801:1975; EN 1993-1-3 is in mechanical/G-7008."
        ),
        "formulas_latex": [
            r"B_e = 98 + 4.20 \frac{N}{t} - 0.022 \frac{N}{t} \frac{h}{t} - 0.011 \frac{h}{t}",
            r"P_{max} = 70\, t^2 B_e (1.33 - 0.33 k)\, k \left(1.15 - 0.15 \frac{R}{t}\right)",
            r"B_i = 305 + 2.30 \frac{N}{t} - 0.009 \frac{N}{t} \frac{h}{t} - 0.5 \frac{h}{t}",
            r"P_{max} = 70\, t^2 B_i (1.22 - 0.22 k)\, k \left(1.06 - 0.06 \frac{R}{t}\right)",
            r"P_{max} = t^2 F_y \left(4.44 + 0.558 \sqrt{N/t}\right)",
            r"P_{max} = t^2 F_y \left(6.66 + 1.146 \sqrt{N/t}\right)",
            r"k = \frac{F_y}{2320}",
        ],
    },
    "mechanical/G-7110": {
        "group": "steel-cold-formed",
        "slug": "g-7110-is-web-shear-bending",
        "featured_case": "G-7110-V1",
        "guidance": (
            "Use this for the thin web of a cold-formed beam where shear and bending are both large, for example at the interior support of a continuous purlin. Enter the shear force and the bending stress at the edge of the web in the same section. Check the support reaction as well, with mechanical/G-7109. The method is the allowable stress design of IS 801:1975."
        ),
        "formulas_latex": [
            r"F_v = \frac{1275 \sqrt{F_y}}{h/t} \le 0.40 F_y",
            r"F_v = \frac{5850000}{(h/t)^2}",
            r"F_{bw} = \frac{36560000}{(h/t)^2} \le 0.60 F_y",
            r"f_v = \frac{V}{n h t}",
            r"U_c = \sqrt{\left(\frac{f_{bw}}{F_{bw}}\right)^2 + \left(\frac{f_v}{F_v}\right)^2}",
        ],
    },
    "mechanical/G-7112": {
        "group": "steel-cold-formed",
        "slug": "g-7112-is-combined-stress",
        "featured_case": "G-7112-V1",
        "guidance": (
            "Use this for a cold-formed member with axial compression and bending, such as a wall stud under wind or the top chord of a truss. Find the allowable column stress with mechanical/G-7103 and the allowable bending stresses with mechanical/G-7104 first. An open channel or hat section that is free to twist needs further checks that are not covered here. The method is the allowable stress design of IS 801:1975."
        ),
        "formulas_latex": [
            r"U_m = \frac{f_a}{F_{a1}} + \sum \frac{C_m f_b}{(1 - f_a/F'_e) F_b}",
            r"U_s = \frac{f_a}{F_{a0}} + \sum \frac{f_b}{F_{b1}}",
            r"U_0 = \frac{f_a}{F_{a1}} + \sum \frac{f_b}{F_b}",
            r"F'_e = \frac{12 \pi^2 E}{23 (KL_b/r_b)^2}",
            r"f_b = \frac{M}{S}",
        ],
    },
    "mechanical/G-8102": {
        "group": "steel-systems",
        "slug": "g-8102-walking-floor-acceleration",
        "featured_case": "G-8102-V1",
        "guidance": (
            "Use this for an office, home, mall or indoor bridge floor with a slab, once you know its natural frequency from mechanical/G-8101. It works out how much floor moves with the beam, the peak acceleration when someone walks, and the limit for comfort. The formula is the simplified one of the Chinese code JGJ 3-2010. For dancing, sport or a crowd use mechanical/G-8106."
        ),
        "formulas_latex": [
            r"a_p = \frac{F_p\, g}{\beta w}",
            r"F_p = p_0 e^{-0.35 f_n}",
            r"w = w_a B L",
            r"B = C L",
            r"a_p \le a_{lim}",
        ],
    },
    "mechanical/G-8106": {
        "group": "steel-systems",
        "slug": "g-8106-crowd-floor-vibration",
        "featured_case": "G-8106-V1",
        "guidance": (
            "Use this for a dance floor, gym, stand or hall where many people move together. Enter the floor as one mode with its frequency, damping, area and mass, and the number of people. It searches the load frequencies of the Chinese load standard GB/T 51228-2017 for the worst one. A result near resonance depends strongly on the damping, so try more than one value."
        ),
        "formulas_latex": [
            r"F_i = \alpha_i Q N C_i",
            r"a_i = \frac{c_1 F_i}{M} \frac{r_i^2}{\sqrt{(1 - r_i^2)^2 + (2 \zeta r_i)^2}}",
            r"r_i = \frac{i f}{f_n}",
            r"M = c_2 m A",
            r"a_{max} = \max \left| \sum a_i \sin(2 \pi i f t - \varphi_i - \theta_i) \right|",
        ],
    },
    "mechanical/G-8603": {
        "group": "steel-systems",
        "slug": "g-8603-galvanizing-thickness-life",
        "featured_case": "G-8603-V1",
        "guidance": (
            "Use this to set or check the zinc on galvanized steel. Give the kind of part and its thickness to get the least coating. With the yearly loss of zinc at the site it returns the life, or the thickness that a target life needs. The least values are those of the Indian standard IS 4759:1996. ISO 1461 and ASTM A123 use other classes, so check which standard your order names."
        ),
        "formulas_latex": [
            r"m_{min} = \text{table 1 (product, } t)",
            r"s = \frac{m}{7047}",
            r"T = \frac{s}{r}",
            r"s_r = r\, T_r",
            r"W_z = m A",
        ],
    },
    "mechanical/G-6304": {
        "group": "steel-joints",
        "slug": "g-6304-seated-beam-connection",
        "featured_case": "G-6304-V1",
        "guidance": (
            "Use this for a beam end that rests on a welded angle or on a bracket with a vertical stiffener. Enter the reaction, the beam and the seat. It first finds how much bearing the beam web needs, then puts the reaction there and checks the seat and its weld. The column or girder behind the seat needs its own check. For the beam end alone use mechanical/G-5209."
        ),
        "formulas_latex": [
            r"l_b = \max\left(k,\ \frac{R}{\phi F_{yb} t_w} - 2.5 k,\ l_{b,crippling}\right)",
            r"e = c + \frac{l_b}{2} \text{ (angle)}, \quad e = W - \frac{l_b}{2} \text{ (stiffened)}",
            r"U_m = \frac{R (e - k_a)}{\phi F_y L t^2 / 4}",
            r"f_s = \frac{R}{W t_s} \left(1 + \frac{6 |e - W/2|}{W}\right)",
            r"q = \sqrt{\left(\frac{R}{L_w}\right)^2 + \left(\frac{R e y}{I_w}\right)^2}",
        ],
    },
    "mechanical/G-6307": {
        "group": "steel-joints",
        "slug": "g-6307-base-plate-shear-lug",
        "featured_case": "G-6307-V1",
        "guidance": (
            "Use this for a plate welded under a base plate to carry the shear that friction and anchor bolts do not take; mechanical/G-6306 gives that part. Enter the lug, the grout and the bearing stress that your concrete code allows. It returns how far the concrete, the plate and the welds are used, and the depth and thickness needed. Near a concrete edge, breakout may govern and must be checked apart."
        ),
        "formulas_latex": [
            r"V_l = V - V_f",
            r"p = \frac{V_l}{b (h_l - g)}",
            r"M = V_l \left(g + \frac{h_l - g}{2}\right)",
            r"t_r = \sqrt{\frac{4 M}{\phi F_y b}}",
            r"q = \sqrt{\left(\frac{M}{(t + w) b}\right)^2 + \left(\frac{V_l}{2 b}\right)^2}",
        ],
    },
    "mechanical/G-4313": {
        "group": "steel-stability",
        "slug": "g-4313-portal-frame-sway-stability",
        "featured_case": "G-4313-V1",
        "guidance": (
            "Use this for a quick check of a single-span portal frame, flat or pitched. Enter the span, heights, the two second moments of area and the vertical load. It returns the critical load factor, the buckling length of the columns and, with a horizontal force, the sway. The rafter counts as free of axial force; for a long low pitched roof or a frame with several spans use mechanical/G-4314."
        ),
        "formulas_latex": [
            r"s = \sqrt{(L/2)^2 + f^2}, \quad \rho = \frac{3 I_r h}{I_c s}",
            r"\varphi \tan \varphi = \rho \text{ (pinned)}, \quad \tan \varphi = -\frac{\varphi}{\rho} \text{ (fixed)}",
            r"\alpha_{cr} = \frac{2 \varphi^2 E I_c}{h^2 V}",
            r"\delta = \frac{H h^3}{6 E I_c} \left(1 + \frac{3}{\rho}\right) \text{ (pinned)}",
            r"\delta = \frac{H h^3}{24 E I_c} \cdot \frac{\rho + 4}{\rho + 1} \text{ (fixed)}",
            r"\alpha_s = \frac{H h}{V \delta}",
            r"M_e = M_a + M_s, \quad M_{e2} = |M_a - M_s|",
        ],
    },
    "mechanical/G-1311": {
        "group": "steel-sections",
        "slug": "g-1311-european-hollow-sections",
        "featured_case": "G-1311-V1",
        "guidance": (
            "Use this for the section properties of a European square, rectangular or circular hollow section. Choose hot finished or cold formed and enter the outside size and the wall. The corner radii are set for you; for other radii use mechanical/G-1202. It returns area, mass, second moments, elastic and plastic moduli, torsion and shear area."
        ),
        "formulas_latex": [
            r"r_o = 1.5 t, \quad r_i = 1.0 t \text{ (hot finished)}",
            r"\begin{aligned} r_o &= 2.0 t,\ 2.5 t,\ 3.0 t \text{ for } t \le 6,\ t \le 10,\ t > 10 \text{ mm} \\ r_i &= r_o - t \text{ (cold formed)} \end{aligned}",
            r"A = 2 t (b + h - 2 t) - (4 - \pi)(r_o^2 - r_i^2)",
            r"I_t = \frac{4 A_m^2 t}{p} + \frac{p t^3}{3}",
            r"W_t = \frac{I_t}{t + 2 A_m / p}",
            r"A_v = \frac{A h}{b + h} \text{ (square, rectangular)}, \quad A_v = \frac{2 A}{\pi} \text{ (circular)}",
            r"A = \frac{\pi (d^2 - d_i^2)}{4}, \quad I = \frac{\pi (d^4 - d_i^4)}{64}, \quad W_{pl} = \frac{d^3 - d_i^3}{6} \text{ (circular)}",
        ],
    },
    "mechanical/G-1320": {
        "group": "steel-sections",
        "slug": "g-1320-plate-grating-mass",
        "featured_case": "G-1320-V1",
        "guidance": (
            "Use this for the mass of steel plate, chequered plate, perforated plate or bar grating, per square metre and per piece. For a chequered plate, enter the mass of the pattern from the product table. For the strength of a grating use mechanical/G-9201, and for a floor plate mechanical/G-9202."
        ),
        "formulas_latex": [
            r"m_A = \rho t \text{ (flat)}, \quad \rho t + m_p \text{ (ribbed)}, \quad \rho t (1 - \varphi_o) \text{ (perforated)}",
            r"m_A = \rho \left(\frac{d_b t_b}{s_b} + \frac{A_c}{s_c}\right) \text{ (grating)}",
            r"m_1 = m_A L B + 2 \rho d_b t_b B \text{ (second term only for a banded grating)}",
            r"m_n = n m_1",
        ],
    },
    "mechanical/G-3014": {
        "group": "steel-beams",
        "slug": "g-3014-moment-length-curve",
        "featured_case": "G-3014-V1",
        "guidance": (
            "Use this to see how the moment strength of a compact I shape falls with the distance between lateral braces, and to find the greatest brace spacing for a given moment. For the strength at one length use mechanical/G-3001, and for C_b mechanical/G-3013."
        ),
        "formulas_latex": [
            r"M_n = F_y Z_x \text{ for } L_b \le L_p",
            r"M_n = C_b \left(M_p - (M_p - 0.7 F_y S_x) \frac{L_b - L_p}{L_r - L_p}\right) \le M_p \text{ for } L_p < L_b \le L_r",
            r"M_n = S_x C_b \pi^2 E \left(\frac{r_{ts}}{L_b}\right)^2 \sqrt{1 + \frac{0.078 J}{S_x h_o} \left(\frac{L_b}{r_{ts}}\right)^2} \le M_p \text{ above } L_r",
            r"M_n(L_{b,max}) = \frac{M_r}{0.90} \text{ (LRFD)}, \quad 1.67 M_r \text{ (ASD)}",
            r"BF = \frac{0.90 (M_p - 0.7 F_y S_x)}{L_r - L_p} \text{ (LRFD, } 1/1.67 \text{ for ASD)}",
        ],
    },
    "mechanical/G-3108": {
        "group": "steel-beams",
        "slug": "g-3108-semi-compact-moment-capacity",
        "featured_case": "G-3108-V1",
        "guidance": (
            "Use this for the class and the moment capacity of an I section or a tube by the Hong Kong steel code. A class 3 section gets more than its elastic capacity, through the effective plastic modulus. Shear must be low, and the beam must be restrained against lateral-torsional buckling."
        ),
        "formulas_latex": [
            r"M_c = p_y S \le 1.2 p_y Z \text{ (class 1, 2)}",
            r"M_c = p_y S_{eff}, \quad S_{eff} = Z + k (S - Z) \text{ (class 3)}",
            r"k = \min\left(\frac{(\beta_{3w}/(d/t))^2 - 1}{(\beta_{3w}/\beta_{2w})^2 - 1}, \frac{\beta_{3f}/(b/T) - 1}{\beta_{3f}/\beta_{2f} - 1}\right) \text{ (I, major axis)}",
            r"k = \min\left(\frac{\beta_{3w}/(d/t) - 1}{\beta_{3w}/\beta_{2w} - 1}, \frac{\beta_{3f}/(b/t) - 1}{\beta_{3f}/\beta_{2f} - 1}\right) \text{ (rectangular tube)}",
            r"k = 1.45 \left(\varepsilon \sqrt{\frac{140}{D/t}} - 1\right) \text{ (circular tube)}",
            r"M_c = \left(\frac{\beta_3}{\beta}\right)^2 p_y Z \text{ (class 4)}",
        ],
    },
    "mechanical/G-8005": {
        "group": "steel-systems",
        "slug": "g-8005-hk-drift-limits",
        "featured_case": "G-8005-V1",
        "guidance": (
            "Use this for the drift limit of a building or a storey under wind, or the deflection limit of a beam, truss, crane girder, composite slab, deck or cladding, by the Hong Kong steel code. Enter your deflection to get the ratio to the limit. For the Chinese limits use mechanical/G-8001 and G-8002, for the US limits mechanical/G-8004."
        ),
        "formulas_latex": [
            r"\delta_{lim} = \min\left(\frac{L}{n}, \delta_{max}\right)",
            r"U = \frac{\delta - \delta_0}{\delta_{lim}}",
        ],
    },
    "mechanical/G-7105": {
        "group": "steel-cold-formed",
        "slug": "g-7105-dsm-column-strength",
        "featured_case": "G-7105-V1",
        "guidance": (
            "Use this when a finite strip program gave you the elastic buckling loads of a cold-formed column. No effective widths are needed. For bending use mechanical/G-7106."
        ),
        "formulas_latex": [
            r"P_y = A_g F_y",
            r"\lambda_c = \sqrt{\frac{P_y}{P_{cre}}}, \quad \lambda_l = \sqrt{\frac{P_{ne}}{P_{crl}}}, \quad \lambda_d = \sqrt{\frac{P_y}{P_{crd}}}",
            r"P_{ne} = \begin{cases} 0.658^{\lambda_c^2} P_y & \lambda_c \le 1.5 \\ \dfrac{0.877}{\lambda_c^2} P_y & \lambda_c > 1.5 \end{cases}",
            r"P_{nl} = \left[1 - 0.15 \left(\frac{P_{crl}}{P_{ne}}\right)^{0.4}\right] \left(\frac{P_{crl}}{P_{ne}}\right)^{0.4} P_{ne} \quad (\lambda_l > 0.776)",
            r"P_{nd} = \left[1 - 0.25 \left(\frac{P_{crd}}{P_y}\right)^{0.6}\right] \left(\frac{P_{crd}}{P_y}\right)^{0.6} P_y \quad (\lambda_d > 0.561)",
            r"P_n = \min(P_{ne}, P_{nl}, P_{nd})",
        ],
    },
    "mechanical/G-7106": {
        "group": "steel-cold-formed",
        "slug": "g-7106-dsm-beam-strength",
        "featured_case": "G-7106-V1",
        "guidance": (
            "Use this when a finite strip program gave you the elastic buckling moments of a cold-formed beam, purlin or joist. No effective widths are needed. For compression use mechanical/G-7105."
        ),
        "formulas_latex": [
            r"M_y = S_f F_y",
            r"\lambda_e = \sqrt{\frac{M_y}{M_{cre}}}, \quad \lambda_l = \sqrt{\frac{M_{ne}}{M_{crl}}}, \quad \lambda_d = \sqrt{\frac{M_y}{M_{crd}}}",
            r"M_{ne} = \frac{10}{9} M_y \left(1 - \frac{10 M_y}{36 M_{cre}}\right) \quad (0.60 < \lambda_e \le 1.336)",
            r"M_{ne} = M_{cre} \quad (\lambda_e > 1.336)",
            r"M_{nl} = \left[1 - 0.15 \left(\frac{M_{crl}}{M_{ne}}\right)^{0.4}\right] \left(\frac{M_{crl}}{M_{ne}}\right)^{0.4} M_{ne} \quad (\lambda_l > 0.776)",
            r"M_{nd} = \left[1 - 0.22 \left(\frac{M_{crd}}{M_y}\right)^{0.5}\right] \left(\frac{M_{crd}}{M_y}\right)^{0.5} M_y \quad (\lambda_d > 0.673)",
            r"M_n = \min(M_{ne}, M_{nl}, M_{nd})",
        ],
    },
    "mechanical/G-8503": {
        "group": "steel-systems",
        "slug": "g-8503-expected-brace-strength",
        "featured_case": "G-8503-V1",
        "guidance": (
            "Use this for the forces that a yielding and buckling brace puts on beams, columns and connections. Take R_y from AISC 341 for the brace material. The result is a demand, not the design strength of the brace; that is in mechanical/G-2101. For the beam of a V-braced frame go on with mechanical/G-7727."
        ),
        "formulas_latex": [
            r"F_{ye} = R_y F_y",
            r"F_e = \frac{\pi^2 E}{(L_c/r)^2}",
            r"F_{ne} = \begin{cases} 0.658^{F_{ye}/F_e} F_{ye} & F_{ye}/F_e \le 2.25 \\ 0.877 F_e & F_{ye}/F_e > 2.25 \end{cases}",
            r"P_{ut} = F_{ye} A_g",
            r"P_{uc} = \min\left(F_{ye} A_g, \frac{F_{ne} A_g}{0.877}\right)",
            r"P_{pb} = 0.3 P_{uc}",
            r"Q_v = (P_{ut} - P_{pb}) \sin\theta, \quad Q_b = (P_{uc} - P_{pb}) \sin\theta",
            r"V_1 = (P_{ut} + P_{uc}) \cos\theta, \quad V_2 = (P_{ut} + P_{pb}) \cos\theta",
            r"P_{ct} = \frac{P_{ut}}{\alpha_s}, \quad P_{cc} = \frac{P_{uc}}{\alpha_s}, \quad M_c = \frac{1.1 R_y F_y Z}{\alpha_s}",
        ],
    },
    "mechanical/G-9609": {
        "group": "steel-systems",
        "slug": "g-9609-execution-class",
        "featured_case": "G-9609-V1",
        "guidance": (
            "Use this to choose the execution class that goes on drawings and in the specification. The consequence class comes from EN 1990. Annex C of EN 1993-1-1 is the normative choice; the older matrix of EN 1090-2 is shown when you enter how the structure is made."
        ),
        "formulas_latex": [
            r"\mathrm{EXC}_C = f(CC, \text{loading})",
            r"\mathrm{EXC}_B = f(CC, SC, PC)",
        ],
    },
    "mechanical/G-7113": {
        "group": "steel-cold-formed",
        "slug": "g-7113-ssma-stud-properties",
        "featured_case": "G-7113-V1",
        "guidance": (
            "Use this when a drawing gives a stud, joist or track by its SSMA designation and you need the gross properties. The torsion values go into mechanical/G-7103. Effective properties are not given."
        ),
        "formulas_latex": [
            r"D = d \text{ (stud)}, \quad D = d + 2t + R \text{ (track)}",
            r"A = t L",
            r"I_x = t \int y^2 \, ds, \quad I_y = t \int (x - x_c)^2 \, ds",
            r"J = \frac{A t^2}{3}",
            r"C_w = t \int \omega^2 \, ds",
            r"x_o = x_c + m",
            r"r_o = \sqrt{r_x^2 + r_y^2 + x_o^2}, \quad \beta = 1 - \left(\frac{x_o}{r_o}\right)^2",
        ],
    },
    "mechanical/G-8604": {
        "group": "steel-systems",
        "slug": "g-8604-weathering-steel-loss",
        "featured_case": "G-8604-V1",
        "guidance": (
            "Use this for the extra thickness of unpainted weathering steel. The first-year loss and the exponent come from exposure data of the region. If the steady rate is above 6 µm a year, paint the steel."
        ),
        "formulas_latex": [
            r"D = A T^n \quad (T \le 20)",
            r"D = A \left[20^n + n \, 20^{n-1} (T - 20)\right] \quad (T > 20)",
            r"v_s = A n \, 20^{n-1}",
            r"\Delta T = k D, \quad t_r = t_0 - \Delta T, \quad s = \frac{\Delta T}{t_0}",
        ],
    },
    "mechanical/G-7107": {
        "group": "steel-cold-formed",
        "slug": "g-7107-channel-elastic-buckling",
        "featured_case": "G-7107-V1",
        "guidance": (
            "Use this for the elastic buckling loads that mechanical/G-7105 and G-7106 need. It analyses the whole channel, so flange, web and lip help each other. For sizes from an SSMA designation use mechanical/G-7113."
        ),
        "formulas_latex": [
            r"\det\left(K(L) - \alpha K_g(L)\right) = 0",
            r"\alpha_l = \min \alpha(L) \text{ (first minimum)}, \quad \alpha_d = \min \alpha(L) \text{ (last minimum)}",
            r"P_y = A F_y, \quad M_y = S F_y",
            r"P_{cr} = \alpha P_y, \quad M_{cr} = \alpha M_y",
        ],
    },
    "mechanical/G-8508": {
        "group": "steel-systems",
        "slug": "g-8508-smf-beam-bracing",
        "featured_case": "G-8508-V1",
        "guidance": (
            "Use this for beams of special moment frames (highly ductile) and of intermediate moment frames or braced frames (moderately ductile) in the United States. Take R_y from AISC 341 for the beam material. For beams without seismic detailing use mechanical/G-3014 for the spacing and G-4402 for the brace."
        ),
        "formulas_latex": [
            r"L_{b,max} = \frac{0.086 r_y E}{R_y F_y} \text{ (341-22, highly ductile)}",
            r"L_{b,max} = \frac{0.17 r_y E}{R_y F_y} \text{ (341-22, moderately ductile)}",
            r"L_{b,max} = \frac{0.095 r_y E}{R_y F_y} \text{ (341-16)}",
            r"L_{b,max} = \frac{0.086 r_y E}{F_y} \text{ (341-05)}",
            r"N = \left\lceil \frac{L}{L_{b,max}} \right\rceil, \quad s = \frac{L}{N}",
            r"M_r = \frac{R_y F_y Z_x}{\alpha_s}, \quad \alpha_s = 1.0 \text{ (LRFD)}, \ 1.5 \text{ (ASD)}",
            r"P_f = \frac{M_r}{h_o}",
            r"P_{rb} = 0.06 P_f, \quad M_{rb} = 0.06 M_r",
        ],
    },
    "mechanical/G-7305": {
        "group": "steel-cold-formed",
        "slug": "g-7305-sag-rod-forces",
        "featured_case": "G-7305-V1",
        "guidance": (
            "Use this for the rods between purlins of a sloping roof and for the diagonal rods that end them. The bending of the purlin itself is in mechanical/G-7301."
        ),
        "formulas_latex": [
            r"q_p = q \sin\alpha",
            r"N_1 = 0.625 q_p L \text{ (one line)}, \quad N_1 = 0.367 q_p L \text{ (two lines)}",
            r"N_s = n N_1",
            r"\tan\beta = \frac{s}{L/2} \text{ (one line)}, \quad \tan\beta = \frac{s}{L/3} \text{ (two lines)}",
            r"N_d = \frac{N_s}{2 \sin\beta}, \quad N_c = 0 \text{ (one line)}",
            r"N_d = \frac{N_s}{\sin\beta}, \quad N_c = \frac{N_s}{\tan\beta} \text{ (two lines)}",
            r"A_s = \frac{N_s}{f}, \quad A_d = \frac{N_d}{f}",
        ],
    },
    "mechanical/G-9301": {
        "group": "steel-systems",
        "slug": "g-9301-spreader-beam",
        "featured_case": "G-9301-V1",
        "guidance": (
            "Use this to size a lifting beam or a spreader beam. The design factor is yours to choose from the rule for your lifting device. Lugs and pins are in mechanical/B-705."
        ),
        "formulas_latex": [
            r"V = \varphi \left(\frac{W}{2} + \frac{g L}{2}\right)",
            r"T = \frac{V}{\sin\theta}, \quad C = \frac{V}{\tan\theta}, \quad M = C e + \frac{\varphi g L^2}{8} \text{ (spreader)}",
            r"C = 0, \quad M = \varphi \left(\frac{W L}{4} + \frac{g L^2}{8}\right) \text{ (lifting beam)}",
            r"f_a = \frac{C}{A}, \quad f_b = \frac{M}{S_x}",
            r"F_a = \frac{F_{cr}(F_y, F_e)}{N_d}, \quad F_b = \frac{F_{cr}(F_y, M_{cr}/S_x)}{N_d}",
            r"F_{cr}(F_y, F) = \begin{cases} 0.658^{F_y/F} F_y & F_y/F \le 2.25 \\ 0.877 F & F_y/F > 2.25 \end{cases}",
            r"U = \frac{f_a}{F_a} + \frac{f_b}{F_b (1 - N_d f_a / F_e)}",
        ],
    },
    "mechanical/G-9606": {
        "group": "steel-systems",
        "slug": "g-9606-bending-radius-strain",
        "featured_case": "G-9606-V1",
        "guidance": (
            "Use this to judge a bent flange or a member that shall be curved cold. Enter the radius, or a chord and its offset measured on the member. For the inside radius of cold-formed sheet use mechanical/G-9605."
        ),
        "formulas_latex": [
            r"R_y = \frac{E y_{max}}{F_y}",
            r"R_b = \frac{c^2}{8 d} + \frac{d}{2}",
            r"\varepsilon_{max} = \frac{y_{max}}{R_b}, \quad \varepsilon_y = \frac{F_y}{E}",
            r"\mu = \frac{\varepsilon_{max}}{\varepsilon_y}",
            r"R_{min} = \frac{E y_{max}}{\mu_{lim} F_y}",
        ],
    },
    "mechanical/G-6408": {
        "group": "steel-joints",
        "slug": "g-6408-round-tube-end-plate",
        "featured_case": "G-6408-V1",
        "guidance": (
            "Use this for a round tube in tension with a plain round plate welded to its end. For a slotted tube end use mechanical/G-6207, and for flanges to GB 50135 use mechanical/G-6316."
        ),
        "formulas_latex": [
            r"r_1 = \frac{D}{2} + b + a, \quad r_2 = \frac{D}{2} + b, \quad r_3 = \frac{D - t}{2}",
            r"k_1 = \ln\frac{r_2}{r_3}, \quad k_3 = k_1 + 2",
            r"f_3 = \frac{k_3 + \sqrt{k_3^2 - 4 k_1}}{2 k_1}",
            r"P_u \le 0.38 F_{up} t_p^2 \pi f_3",
            r"q = 1 - \frac{1}{f_3} + \frac{1}{f_3 \ln(r_1/r_2)}",
            r"n \ge \frac{P_u q}{B_c}",
            r"s = 2 r_2 \sin\frac{\pi}{n}",
        ],
    },
    "mechanical/G-6208": {
        "group": "steel-joints",
        "slug": "g-6208-gusset-fold-clearance",
        "featured_case": "G-6208-V1",
        "guidance": (
            "Use this to place the end of a brace on a corner gusset in a frame that must absorb earthquake energy. The strength of the gusset itself is in mechanical/G-6203."
        ),
        "formulas_latex": [
            r"l_{2t} = \min(a \cos\alpha, b \sin\alpha) - 2 t",
            r"a_e = a - 8 t, \quad b_e = b - 8 t",
            r"\eta = o \pm \frac{w}{2}",
            r"x = l \cos\alpha + \eta \sin\alpha, \quad y = l \sin\alpha - \eta \cos\alpha",
            r"\left(\frac{x}{a_e}\right)^2 + \left(\frac{y}{b_e}\right)^2 = 1",
            r"d = a \cos\alpha + b \sin\alpha - l",
            r"N_s = \frac{\min(a \cos\alpha, b \sin\alpha) - l}{t}",
        ],
    },
    "mechanical/G-1306": {
        "group": "steel-sections",
        "slug": "g-1306-american-hss-properties",
        "featured_case": "G-1306-V1",
        "guidance": (
            "Use this for the section properties of an American square, rectangular or round HSS, or of steel pipe. Enter the outside size and the nominal wall in inches or millimetres. The design wall of AISC 360 is applied for you. For European tubes use mechanical/G-1311."
        ),
        "formulas_latex": [
            r"t = 0.93 t_{nom} \text{ (A500, A53)}, \quad t = t_{nom} \text{ (A1085, A1065)}",
            r"r_o = 2 t, \quad r_i = t",
            r"A = 2 t (B + H - 2 t) - (4 - \pi)(r_o^2 - r_i^2)",
            r"J = \frac{4 A_m^2 t}{p} + \frac{p t^3}{3}",
            r"C = 2 (B - t)(H - t) t - 4.5 (4 - \pi) t^3",
            r"b = B - 3 t, \quad h = H - 3 t, \quad A_w = 2 h t",
            r"A = \frac{\pi (H^2 - H_i^2)}{4}, \quad J = 2 I, \quad C = \frac{2 J}{H}, \quad A_w = \frac{A}{2} \text{ (round)}",
        ],
    },
    "mechanical/G-1407": {
        "group": "steel-sections",
        "slug": "g-1407-aisc-seismic-slenderness",
        "featured_case": "G-1407-V1",
        "guidance": (
            "Use this to see whether a flange, a web or an HSS wall meets the highly ductile or moderately ductile limit of AISC 341. Choose the edition of your building code, the element, F_y and R_y. Webs of beams and columns also need the axial force ratio C_a. For the ordinary limits of AISC 360 use mechanical/G-1401 and mechanical/G-1402."
        ),
        "formulas_latex": [
            r"q = \frac{E}{R_y F_y}",
            r"\lambda = c \sqrt{q} \text{ (flat)}, \quad \lambda = c q \text{ (round HSS)}",
            r"c_{hd} = 2.57 (1 - 1.04 C_a), \quad c_{md} = 3.96 (1 - 3.04 C_a)",
            r"c_{hd} = 0.88 (2.68 - C_a), \quad c_{md} = 1.29 (2.12 - C_a), \quad c \ge 1.57",
            r"c_{hd} = 2.5 (1 - C_a)^{2.3}, \quad c_{md} = 5.4 (1 - C_a)^{2.3}",
            r"c_{hd} = 2.45 (1 - 1.04 C_a), \quad c_{md} = 3.76 (1 - 3.05 C_a)",
            r"c_{hd} = 2.26 (1 - 0.38 C_a), \quad c_{md} = 2.61 (1 - 0.49 C_a), \quad c \ge 1.56",
        ],
    },
    "mechanical/G-4603": {
        "group": "steel-combined",
        "slug": "g-4603-as-member-capacity",
        "featured_case": "G-4603-V1",
        "guidance": (
            "Use this to check a doubly symmetric steel beam, column or beam-column to AS 4100. Take the section properties, k_f and Z_e from a section table such as mechanical/G-1317. The result gives the section and member capacities and one utilisation for compression with bending about one or both axes. For the Indian standard use mechanical/G-4606."
        ),
        "formulas_latex": [
            r"N_s = k_f A_n f_y, \quad N_c = \alpha_c N_s",
            r"\lambda_n = \frac{l_e}{r} \sqrt{\frac{k_f f_y}{250}}, \quad \lambda = \lambda_n + \alpha_a \alpha_b",
            r"\alpha_a = \frac{2100 (\lambda_n - 13.5)}{\lambda_n^2 - 15.3 \lambda_n + 2050}",
            r"\alpha_c = \xi \left[ 1 - \sqrt{1 - \left( \frac{90}{\xi \lambda} \right)^2} \right]",
            r"\xi = \frac{(\lambda / 90)^2 + 1 + \eta}{2 (\lambda / 90)^2}, \quad \eta = 0.00326 (\lambda - 13.5) \ge 0",
            r"M_s = Z_e f_y, \quad M_b = \alpha_m \alpha_s M_s \le M_s",
            r"\alpha_s = 0.6 \left[ \sqrt{\left( \frac{M_s}{M_o} \right)^2 + 3} - \frac{M_s}{M_o} \right] \le 1",
            r"M_o = \sqrt{\frac{\pi^2 E I_y}{l_e^2} \left( G J + \frac{\pi^2 E I_w}{l_e^2} \right)}",
            r"\begin{aligned} M_{rx} &= M_{sx} \left( 1 - \frac{N^*}{\phi N_s} \right) \ \text{compact: } M_{rx} &= 1.18 M_{sx} \left( 1 - \frac{N^*}{\phi N_s} \right) \le M_{sx} \end{aligned}",
            r"\begin{aligned} M_{ix} &= M_{sx} \left( 1 - \frac{N^*}{\phi N_{cx}} \right) \ M_{ox} &= M_{bx} \left( 1 - \frac{N^*}{\phi N_{cy}} \right) \end{aligned}",
            r"\frac{N^*}{\phi N_s} + \frac{M_x^*}{\phi M_{sx}} + \frac{M_y^*}{\phi M_{sy}} \le 1",
            r"\left( \frac{M_x^*}{\phi M_{cx}} \right)^{1.4} + \left( \frac{M_y^*}{\phi M_{iy}} \right)^{1.4} \le 1, \quad M_{cx} = \min(M_{ix}, M_{ox})",
        ],
    },
    "mechanical/G-4605": {
        "group": "steel-combined",
        "slug": "g-4605-bs-member-design",
        "featured_case": "G-4605-V1",
        "guidance": (
            "Use this to check a rolled universal beam or column in an existing building that was designed to BS 5950-1:2000. Take the moduli, u and x from a section table and choose the class of the section yourself. The result gives P_c, M_c, M_b and the simplified checks for compression with bending. For new design in the UK use the Eurocode calculations, for example mechanical/G-2101."
        ),
        "formulas_latex": [
            r"p = \frac{p_E p_y}{\phi + \sqrt{\phi^2 - p_E p_y}}",
            r"\phi = \frac{p_y + (\eta + 1) p_E}{2}, \quad p_E = \frac{\pi^2 E}{\lambda^2}",
            r"p_c: \quad \eta = \frac{a (\lambda - \lambda_0)}{1000} \ge 0, \quad \lambda_0 = 0.2 \sqrt{\frac{\pi^2 E}{p_y}}",
            r"p_b: \quad \eta_{LT} = \frac{7 (\lambda_{LT} - \lambda_{L0})}{1000} \ge 0, \quad \lambda_{L0} = 0.4 \sqrt{\frac{\pi^2 E}{p_y}}",
            r"\lambda_{LT} = u v \lambda \sqrt{\beta_W}, \quad v = \left[ 1 + 0.05 \left( \frac{\lambda}{x} \right)^2 \right]^{-0.25}, \quad \lambda = \frac{L_E}{r_y}",
            r"P_c = A_g p_c, \quad M_b = p_b S_x \le M_{cx}",
            r"M_c = p_y S \le 1.2 p_y Z \text{ (simple) or } 1.5 p_y Z",
            r"\frac{F_c}{A_g p_y} + \frac{M_x}{M_{cx}} + \frac{M_y}{M_{cy}} \le 1",
            r"\frac{F_c}{P_c} + \frac{m_x M_x}{p_y Z_x} + \frac{m_y M_y}{p_y Z_y} \le 1",
            r"\frac{F_c}{P_{cy}} + \frac{m_{LT} M_x}{M_b} + \frac{m_y M_y}{p_y Z_y} \le 1",
        ],
    },
    "mechanical/G-4602": {
        "group": "steel-combined",
        "slug": "g-4602-csa-beam-column",
        "featured_case": "G-4602-V1",
        "guidance": (
            "Use this to check a rolled W-shape or a welded wide-flange member of a braced frame to CSA S16. Enter Z_x and Z_y for class 1 and 2, or S_x and S_y for class 3. The result gives C_r, M_r with lateral torsional buckling and the three strength checks. For the American specification use mechanical/G-4005."
        ),
        "formulas_latex": [
            r"C_r = \phi A F_y \left( 1 + \lambda^{2n} \right)^{-1/n}, \quad \lambda = \frac{KL}{r} \sqrt{\frac{F_y}{\pi^2 E}}",
            r"M_p = Z F_y, \quad M_{rx} = \phi M_p",
            r"M_u > 0.67 M_p: \quad M_{rL} = 1.15 \phi M_p \left( 1 - \frac{0.28 M_p}{M_u} \right) \le \phi M_p",
            r"M_u \le 0.67 M_p: \quad M_{rL} = \phi M_u",
            r"M_u = \frac{\omega_2 \pi}{L} \sqrt{E I_y G J + \left( \frac{\pi E}{L} \right)^2 I_y C_w}",
            r"U_1 = \frac{\omega_1}{1 - C_f / C_e}, \quad C_e = \frac{\pi^2 E I}{(KL)^2}",
            r"\frac{C_f}{C_r} + \frac{U_{1x} M_{fx}}{M_{rx}} + \frac{U_{1y} M_{fy}}{M_{ry}} \le 1",
        ],
    },
    "mechanical/G-4607": {
        "group": "steel-combined",
        "slug": "g-4607-aij-allowable-stress",
        "featured_case": "G-4607-V1",
        "guidance": (
            "Use this to check a Japanese H-section by allowable stress design. Enter F, the section properties, for example from mechanical/G-1316, the buckling lengths and whether the loads are long-term or short-term. The result gives the allowable stresses f_c, f_b, f_t and f_s and the stress ratios."
        ),
        "formulas_latex": [
            r"f_t = \frac{F}{1.5}, \quad f_s = \frac{F}{1.5 \sqrt{3}}",
            r"\lambda \le \Lambda: \quad f_c = \frac{F}{\nu} \left[ 1 - 0.4 \left( \frac{\lambda}{\Lambda} \right)^2 \right], \quad \nu = \frac{3}{2} + \frac{2}{3} \left( \frac{\lambda}{\Lambda} \right)^2",
            r"\lambda > \Lambda: \quad f_c = \frac{18}{65} \cdot \frac{F}{(\lambda / \Lambda)^2}",
            r"\Lambda = \sqrt{\frac{\pi^2 E}{0.6 F}}",
            r"\begin{aligned} \lambda_b \le \lambda_p: \quad f_b &= \frac{F}{\nu_b} \\ \nu_b &= \frac{3}{2} + \frac{2}{3} \left( \frac{\lambda_b}{\lambda_e} \right)^2, \quad \lambda_e = \frac{1}{\sqrt{0.6}} \end{aligned}",
            r"\lambda_p < \lambda_b \le \lambda_e: \quad f_b = \frac{F}{\nu_b} \left[ 1 - 0.4 \frac{\lambda_b - \lambda_p}{\lambda_e - \lambda_p} \right]",
            r"\lambda_b > \lambda_e: \quad f_b = \frac{F}{2.17 \lambda_b^2}",
            r"\lambda_b = \sqrt{\frac{F Z_x}{M_e}}",
            r"M_e = C \sqrt{\frac{\pi^4 E I_y E I_w}{l_b^4} + \frac{\pi^2 E I_y G J}{l_b^2}}",
            r"\begin{aligned} C &= 1.75 + 1.05 \frac{M_2}{M_1} + 0.3 \left( \frac{M_2}{M_1} \right)^2 \le 2.3 \\ \lambda_p &= 0.6 + 0.3 \frac{M_2}{M_1} \end{aligned}",
            r"\frac{N}{A f_c} + \frac{M_x}{Z_x f_b} + \frac{M_y}{Z_y f_t} \le 1",
            r"\frac{M_x / Z_x + M_y / Z_y - N / A}{f_t} \le 1, \quad \frac{Q}{A_w f_s} \le 1",
        ],
    },
    "mechanical/G-4608": {
        "group": "steel-combined",
        "slug": "g-4608-sp-member-design",
        "featured_case": "G-4608-V1",
        "guidance": (
            "Use this to check a rolled I-section by the Russian steel code SP 16.13330, the update of SNiP II-23-81. Enter the design resistance R_y of the steel, the section properties and the effective lengths. The result gives the buckling factor φ, the lateral buckling factor φ_b and the capacities. Compression with bending at the same time is not covered."
        ),
        "formulas_latex": [
            r"\bar\lambda = \frac{l}{i} \sqrt{\frac{R_y}{E}}",
            r"\varphi = \frac{0.5 \left( \delta - \sqrt{\delta^2 - 39.48 \bar\lambda^2} \right)}{\bar\lambda^2}",
            r"\delta = 9.87 (1 - a + b \bar\lambda) + \bar\lambda^2",
            r"\begin{aligned} \text{type a:} &\ a = 0.03,\ b = 0.06 \\ \text{type b:} &\ a = 0.04,\ b = 0.09 \\ \text{type c:} &\ a = 0.04,\ b = 0.14 \end{aligned}",
            r"N_b = \varphi A R_y \gamma_c, \quad N_t = A_n R_y \gamma_c",
            r"\alpha = 1.54 \frac{I_t}{I_y} \left( \frac{l_{ef}}{h} \right)^2",
            r"\varphi_1 = \psi \frac{I_y}{I_x} \left( \frac{h}{l_{ef}} \right)^2 \frac{E}{R_y}",
            r"\varphi_b = \begin{cases} \varphi_1 & \varphi_1 \le 0.85 \\ 0.68 + 0.21 \varphi_1 \le 1 & \varphi_1 > 0.85 \end{cases}",
            r"M_b = \varphi_b W_x R_y \gamma_c",
            r"\psi = 1.60 + 0.08 \alpha \quad (\text{uniform load, compression flange},\ \alpha \le 40)",
        ],
    },
    "mechanical/G-7111": {
        "group": "steel-cold-formed",
        "slug": "g-7111-aisi-bending-web-crippling",
        "featured_case": "G-7111-V1",
        "guidance": (
            "Use this at a support or a point load of a cold-formed beam, where a moment and a concentrated load act on the same web. Enter the nominal web crippling strength and the nominal moment strength. Choose nested_z for purlins that overlap at the support. The available moment can come from mechanical/G-7106."
        ),
        "formulas_latex": [
            r"0.91 \frac{P}{P_n} + \frac{M}{M_{no}} \le 1.33 \phi \quad (\text{single web})",
            r"0.88 \frac{P}{P_n} + \frac{M}{M_{no}} \le 1.46 \phi \quad (\text{back to back})",
            r"0.86 \frac{P}{P_n} + \frac{M}{M_{no}} \le 1.65 \phi \quad (\text{nested Z})",
            r"\phi = 0.90\ \text{(LRFD)}, \quad \frac{1}{\Omega} = \frac{1}{1.70}\ \text{(ASD)}",
            r"M \le M_{ao} = \phi_b M_{no},\ \phi_b = 0.90\ \text{or}\ \tfrac{1}{1.67}; \quad P \le P_a",
        ],
    },
    "mechanical/G-7115": {
        "group": "steel-cold-formed",
        "slug": "g-7115-aisi-web-shear",
        "featured_case": "G-7115-V1",
        "guidance": (
            "Use this for the shear strength of the web of a cold-formed C-, Z- or built-up beam by AISI S100-16. Add a hole depth for studs with punchouts, or the spacing of transverse stiffeners. Add a moment and the nominal moment strength to check shear and bending together."
        ),
        "formulas_latex": [
            r"V_y = 0.6 h t F_y",
            r"V_{cr} = h t \frac{\pi^2 E k_v}{12 (1 - \mu^2) (h/t)^2}",
            r"k_v = \begin{cases} 5.34 & \text{no stiffeners} \\ 4.00 + 5.34 / (a/h)^2 & a/h \le 1 \\ 5.34 + 4.00 / (a/h)^2 & a/h > 1 \end{cases}",
            r"V_n = \begin{cases} V_y & \lambda_v \le 0.815 \\ 0.815 \sqrt{V_{cr} V_y} & 0.815 < \lambda_v \le 1.227 \\ V_{cr} & \lambda_v > 1.227 \end{cases}",
            r"\begin{aligned} V_n &= \left[ 1 - 0.15 \left( \frac{V_{cr}}{V_y} \right)^{0.4} \right] \left( \frac{V_{cr}}{V_y} \right)^{0.4} V_y \\ &\quad (\text{stiffeners},\ a/h \le 2,\ \lambda_v > 0.776) \end{aligned}",
            r"q_s = \frac{c}{54 t} \quad (5 \le c/t < 54)",
            r"c = \frac{h}{2} - \frac{d_h}{2.83}\ \text{(circular)}, \quad \frac{h}{2} - \frac{d_h}{2}\ \text{(noncircular)}",
            r"\begin{aligned} V_a &= \phi_v V_n\ \text{or}\ \frac{V_n}{\Omega_v} \\ \phi_v &= 0.95\ \text{(LRFD)},\ 0.80\ \text{(LSD)}, \quad \Omega_v = 1.60 \end{aligned}",
            r"\left( \frac{M}{M_{ao}} \right)^2 + \left( \frac{V}{V_a} \right)^2 \le 1 \quad (\text{no stiffeners})",
            r"\begin{aligned} &0.6 \frac{M}{M_{ao}} + \frac{V}{V_a} \le 1.3 \\ &(\text{stiffeners},\ M/M_{ao} > 0.5,\ V/V_a > 0.7) \end{aligned}",
        ],
    },
    "mechanical/G-7117": {
        "group": "steel-cold-formed",
        "slug": "g-7117-aisi-effective-width",
        "featured_case": "G-7117-V1",
        "guidance": (
            "Use this for one flat element of a cold-formed section by the effective width method of AISI S100-16. Take the stress F_n from mechanical/G-7118 for a column or mechanical/G-7119 for a beam. For a deflection, enter the service stress. Add up the elements for the effective area or section modulus."
        ),
        "formulas_latex": [
            r"b = \rho w, \quad \rho = \begin{cases} 1 & \lambda \le 0.673 \\ \dfrac{1 - 0.22 / \lambda}{\lambda} & \lambda > 0.673 \end{cases}",
            r"\lambda = \sqrt{\frac{f}{F_{cr}}}, \quad F_{cr} = \frac{k \pi^2 E}{12 (1 - \mu^2)} \left( \frac{t}{w} \right)^2",
            r"k = 4\ \text{(stiffened)}, \quad 0.43\ \text{(unstiffened)}",
            r"k = 4 + 2 (1 + \psi)^3 + 2 (1 + \psi), \quad \psi = \left| \frac{f_2}{f} \right| \quad (f_2\ \text{in tension})",
            r"k = 4 + 2 (1 - \psi)^3 + 2 (1 - \psi) \quad (f_2\ \text{in compression})",
            r"b_1 = \frac{b_e}{3 + \psi}, \quad b_2 = \frac{b_e}{2} \quad (h_o / b_o \le 4,\ \psi > 0.236)",
            r"b_2 = \frac{b_e}{1 + \psi} - b_1 \quad (h_o / b_o > 4)",
            r"b = \frac{w}{\lambda} \left( 1 - \frac{0.22}{\lambda} - \frac{0.8 d_h}{w} + \frac{0.085 d_h}{w \lambda} \right) \le w - d_h \quad (\text{circular hole})",
            r"\begin{aligned} S &= 1.28 \sqrt{\frac{E}{f}} \\ I_a &= 399 t^4 \left( \frac{w/t}{S} - 0.328 \right)^3 \le t^4 \left( 115 \frac{w/t}{S} + 5 \right) \end{aligned}",
            r"k = \begin{cases} 3.57 R_I^n + 0.43 \le 4 & D/w \le 0.25 \\ (4.82 - 5 D/w) R_I^n + 0.43 \le 4 & 0.25 < D/w \le 0.8 \end{cases}",
            r"n = 0.582 - \frac{w/t}{4 S} \ge \frac{1}{3}, \quad R_I = \frac{I_s}{I_a} \le 1, \quad I_s = \frac{d^3 t \sin^2 \theta}{12}",
        ],
    },
    "mechanical/G-7118": {
        "group": "steel-cold-formed",
        "slug": "g-7118-aisi-column-strength",
        "featured_case": "G-7118-V1",
        "guidance": (
            "Use this for a stud, post or brace of cold-formed steel in compression by AISI S100-16. Run it once to get the stress F_n, find the effective area with mechanical/G-7117, then enter that area. Or enter the elastic local and distortional buckling loads for the direct strength method, for example from mechanical/G-7107."
        ),
        "formulas_latex": [
            r"\sigma_{ex} = \frac{\pi^2 E}{(K L_x / r_x)^2}, \quad \sigma_{ey} = \frac{\pi^2 E}{(K L_y / r_y)^2}",
            r"\sigma_t = \frac{1}{A_g r_o^2} \left( G J + \frac{\pi^2 E C_w}{(K L_t)^2} \right), \quad r_o^2 = r_x^2 + r_y^2 + x_o^2",
            r"\begin{aligned} F_{ft} &= \frac{\sigma_{ex} + \sigma_t - \sqrt{(\sigma_{ex} + \sigma_t)^2 - 4 \beta \sigma_{ex} \sigma_t}}{2 \beta} \\ \beta &= 1 - \left( \frac{x_o}{r_o} \right)^2 \end{aligned}",
            r"F_n = \begin{cases} 0.658^{\lambda_c^2} F_y & \lambda_c \le 1.5 \\ \dfrac{0.877}{\lambda_c^2} F_y & \lambda_c > 1.5 \end{cases}, \quad \lambda_c = \sqrt{\frac{F_y}{F_{cre}}}",
            r"P_{ne} = A_g F_n",
            r"P_{nl} = A_e F_n \quad (\text{effective width method})",
            r"P_{nl} = \left[ 1 - 0.15 \left( \frac{P_{crl}}{P_{ne}} \right)^{0.4} \right] \left( \frac{P_{crl}}{P_{ne}} \right)^{0.4} P_{ne} \quad (\lambda_l > 0.776)",
            r"P_{nd} = \left[ 1 - 0.25 \left( \frac{P_{crd}}{P_y} \right)^{0.6} \right] \left( \frac{P_{crd}}{P_y} \right)^{0.6} P_y \quad (\lambda_d > 0.561)",
            r"\begin{aligned} P_a &= \phi_c P_n\ \text{or}\ \frac{P_n}{\Omega_c} \\ &\phi_c = 0.85\ \text{(LRFD)},\ 0.80\ \text{(LSD)}, \quad \Omega_c = 1.80 \end{aligned}",
        ],
    },
    "mechanical/G-7119": {
        "group": "steel-cold-formed",
        "slug": "g-7119-aisi-beam-strength",
        "featured_case": "G-7119-V1",
        "guidance": (
            "Use this for a purlin, girt, joist, box or round tube of cold-formed steel in bending by AISI S100-16. Run it once to get the stress F_n, then enter the effective section modulus, or enter the elastic local and distortional buckling moments. Check shear with mechanical/G-7115 and concentrated loads with mechanical/G-7116."
        ),
        "formulas_latex": [
            r"F_{cre} = \frac{C_b r_o A}{S_f} \sqrt{\sigma_{ey} \sigma_t} \ \text{(symmetric)}, \quad \text{half of it for Z-sections}",
            r"\sigma_{ey} = \frac{\pi^2 E}{(K L_y / r_y)^2}",
            r"\sigma_t = \frac{1}{A r_o^2} \left( G J + \frac{\pi^2 E C_w}{(K L_t)^2} \right), \quad r_o^2 = r_x^2 + r_y^2 + x_o^2",
            r"F_{cre} = \frac{C_b \pi}{K L_y S_f} \sqrt{E G J I_y} \quad (\text{closed box})",
            r"L_u = \frac{0.36 C_b \pi}{F_y S_f} \sqrt{E G J I_y}; \quad F_n = F_y \ \text{up to}\ L_u",
            r"F_n = \begin{cases} F_y & F_{cre} \ge 2.78 F_y \\ F_{cre} & F_{cre} \le 0.56 F_y \end{cases}",
            r"F_n = \frac{10}{9} F_y \left( 1 - \frac{10 F_y}{36 F_{cre}} \right) \quad (0.56 F_y < F_{cre} < 2.78 F_y)",
            r"F_n = 1.25 F_y \quad (D/t \le 0.0714 E / F_y,\ \text{round tube})",
            r"F_n = \left( 0.970 + 0.020 \frac{E / F_y}{D/t} \right) F_y \quad (D/t \le 0.318 E / F_y)",
            r"F_n = \frac{0.328 E}{D/t} \quad (D/t \le 0.441 E / F_y)",
            r"M_{ne} = S_f F_n, \quad M_{nl} = S_e F_n \ (\text{effective width method})",
            r"M_{nl} = \left[ 1 - 0.15 \left( \frac{M_{crl}}{M_{ne}} \right)^{0.4} \right] \left( \frac{M_{crl}}{M_{ne}} \right)^{0.4} M_{ne} \quad (\lambda_l > 0.776)",
            r"M_{nd} = \left[ 1 - 0.22 \left( \frac{M_{crd}}{M_y} \right)^{0.5} \right] \left( \frac{M_{crd}}{M_y} \right)^{0.5} M_y \quad (\lambda_d > 0.673)",
            r"\begin{aligned} M_a &= \phi_b M_n\ \text{or}\ \frac{M_n}{\Omega_b} \\ &\phi_b = 0.90\ (\text{round tube LRFD}\ 0.95), \quad \Omega_b = 1.67 \end{aligned}",
        ],
    },
    "mechanical/G-7120": {
        "group": "steel-cold-formed",
        "slug": "g-7120-aisi-screw-connection",
        "featured_case": "G-7120-V1",
        "guidance": (
            "Use this for a self-drilling or self-tapping screw between two steel sheets by AISI S100-16. Enter the sheet under the screw head first. Add the shear and tension per screw to check them alone and together. Take the strength of the screw itself from its maker, as it can govern in thick sheets."
        ),
        "formulas_latex": [
            r"P_{nv} = \min \begin{cases} 4.2 \sqrt{t_2^3 d} F_{u2} \\ 2.7 t_1 d F_{u1} \\ 2.7 t_2 d F_{u2} \end{cases} \quad (t_2 / t_1 \le 1)",
            r"P_{nv} = \min(2.7 t_1 d F_{u1},\ 2.7 t_2 d F_{u2}) \quad (t_2 / t_1 \ge 2.5,\ \text{linear in between})",
            r"P_{not} = 0.85 t_c d F_{u2}, \quad t_c = \min(t_p, t_2)",
            r"\begin{aligned} P_{nov} &= 1.5 t_1 d'_w F_{u1} \\ d'_w &= d_h + 2 t_w + t_1 \le d_w\ \text{(washer)}, \quad d_h \le 19.1\ \text{mm} \end{aligned}",
            r"V_a, T_a = \phi P_n\ \text{or}\ \frac{P_n}{\Omega}, \quad \phi = 0.50\ \text{(LRFD)},\ 0.40\ \text{(LSD)}, \quad \Omega = 3.00",
            r"\begin{aligned} &\frac{V}{2.7 t_1 d F_{u1}} + \frac{0.71 T}{1.5 t_1 d_w F_{u1}} \le 1.10 \phi \\ &\phi = 0.65,\ 0.55, \quad \Omega = 2.35 \end{aligned}",
            r"\begin{aligned} &\frac{V}{4.2 \sqrt{t_2^3 d} F_{u2}} + \frac{T}{P_{not}} \le 1.15 \phi \\ &\phi = 0.60,\ 0.50, \quad \Omega = 2.55 \end{aligned}",
            r"\frac{V}{P_{nvs}} + \frac{T}{P_{nts}} \le 1.3 \phi, \quad \phi = 0.50,\ 0.40, \quad \Omega = 3.00",
            r"s_{min} = 3 d, \quad e_{min} = 1.5 d",
        ],
    },
    "mechanical/G-7121": {
        "group": "steel-cold-formed",
        "slug": "g-7121-aisi-arc-spot-weld",
        "featured_case": "G-7121-V1",
        "guidance": (
            "Use this for puddle welds that hold steel deck or sheet on a beam, and for arc seam welds. Enter the visible diameter from above. Add the yield strength of the sheet to get the uplift strength, then the forces per weld to check them together. Screws are in mechanical/G-7120."
        ),
        "formulas_latex": [
            r"d_e = 0.7 d - 1.5 t \ (\le 0.55 d\ \text{for a spot}), \quad d_a = d - t",
            r"P_{nv2} = 0.75 F_{xx} \frac{\pi d_e^2}{4}, \quad \phi = 0.60,\ 0.50, \quad \Omega = 2.55",
            r"\begin{aligned} &P_{nv1} = 2.20 t d_a F_u \quad (d_a / t \le 0.815 \sqrt{E / F_u}) \\ &\phi = 0.70,\ 0.60, \quad \Omega = 2.20 \end{aligned}",
            r"\begin{aligned} &P_{nv1} = 0.280 \left( 1 + 5.59 \frac{\sqrt{E / F_u}}{d_a / t} \right) t d_a F_u \\ &\phi = 0.55,\ 0.45, \quad \Omega = 2.80 \end{aligned}",
            r"\begin{aligned} &P_{nv1} = 1.40 t d_a F_u \quad (d_a / t \ge 1.397 \sqrt{E / F_u}) \\ &\phi = 0.50,\ 0.40, \quad \Omega = 3.05 \end{aligned}",
            r"P_{nv2} = 0.75 F_{xx} \left( \frac{\pi d_e^2}{4} + L d_e \right) \quad (\text{seam},\ L \le 3 d)",
            r"\begin{aligned} &P_{nv1} = 2.5 t F_u (0.25 L + 0.96 d_a) \quad (\text{seam}) \\ &\phi = 0.60,\ 0.50, \quad \Omega = 2.55 \end{aligned}",
            r"\begin{aligned} &P_{nv1} = 1.65 t d_a F_u \quad (\text{sheet to sheet}) \\ &\phi = 0.70,\ 0.60, \quad \Omega = 2.20 \end{aligned}",
            r"P_{nt} = \min \left( F_{xx} \frac{\pi d_e^2}{4},\ 0.8 \left( \frac{F_u}{F_y} \right)^2 t d_a F_u \right)",
            r"\left( \frac{V}{P_{av}} \right)^{1.5} + \left( \frac{T}{P_{at}} \right)^{1.5} \le 1 \quad \text{where}\ \left( \frac{T}{P_{at}} \right)^{1.5} > 0.15",
            r"e_{min} = 1.5 d",
        ],
    },
    "mechanical/G-7122": {
        "group": "steel-cold-formed",
        "slug": "g-7122-aisi-sheet-weld",
        "featured_case": "G-7122-V1",
        "guidance": (
            "Use this for welds between thin sheets, where the sheet tears beside the weld before the weld fails. Choose the weld and the direction of the load. Above 2.54 mm thickness also enter the electrode and the leg or bend radius, as the throat can then govern."
        ),
        "formulas_latex": [
            r"\begin{aligned} &P_{nv} = \left( 1 - \frac{0.01 L}{t} \right) L t F_u \quad (L/t < 25,\ \text{fillet, along}) \\ &\phi = 0.60,\ 0.50, \quad \Omega = 2.55 \end{aligned}",
            r"\begin{aligned} &P_{nv} = 0.75 t L F_u \quad (L/t \ge 25,\ \text{fillet, along}) \\ &\phi = 0.50,\ 0.40, \quad \Omega = 3.05 \end{aligned}",
            r"P_{nv} = t L F_u, \quad \phi = 0.65,\ 0.60, \quad \Omega = 2.35 \quad (\text{fillet, across})",
            r"P_{nv} = 0.833 t L F_u, \quad \phi = 0.60,\ 0.50, \quad \Omega = 2.55 \quad (\text{flare bevel, across})",
            r"P_{nv} = 0.75 t L F_u, \quad \phi = 0.55,\ 0.45, \quad \Omega = 2.80 \quad (\text{flare, along})",
            r"P_{nv} = 1.50 t L F_u \quad (t_w \ge 2 t\ \text{and}\ h \ge L,\ \text{flare, along})",
            r"P_{nv} = \begin{cases} 5.51 t^{1.47}\ \text{kN} & t < 3.56\ \text{mm} \\ 7.6 t + 8.57\ \text{kN} & t \ge 3.56\ \text{mm} \end{cases} \quad (\text{resistance spot})",
            r"P_n = 0.75 t_w L F_{xx}, \quad \phi = 0.60,\ 0.50, \quad \Omega = 2.55 \quad (t > 2.54\ \text{mm})",
            r"\begin{aligned} t_w &= 0.707 w\ \text{(fillet)} \\ t_w &= \tfrac{5}{16} R,\ \tfrac{5}{8} R\ \text{(flare bevel)} \\ t_w &= \tfrac{5}{8} R,\ \tfrac{3}{4} R,\ \tfrac{1}{2} R\ \text{(flare V)} \end{aligned}",
        ],
    },
    "mechanical/G-7123": {
        "group": "steel-cold-formed",
        "slug": "g-7123-aisi-bolted-sheet",
        "featured_case": "G-7123-V1",
        "guidance": (
            "Use this for bolts in cold-formed sections and sheets up to 4.76 mm. Check each sheet on its own: the outside sheets of double shear, and the inside sheet. Enter the sheet width for the net section of a flat strap, and the nominal shear strength of the bolt to include the bolt."
        ),
        "formulas_latex": [
            r"P_{nb} = C m_f d t F_u, \quad \phi = 0.60,\ 0.50, \quad \Omega = 2.50",
            r"C = \begin{cases} 3 & d/t < 10 \\ 4 - 0.1 d/t & 10 \le d/t \le 22 \\ 1.8 & d/t > 22 \end{cases} \quad (\text{standard holes})",
            r"C = \begin{cases} 3 & d/t < 7 \\ 1 + \dfrac{14}{d/t} & 7 \le d/t \le 18 \\ 1.8 & d/t > 18 \end{cases} \quad (\text{other holes})",
            r"\begin{aligned} &P_{nb2} = (0.1828 t + 1.53) d t F_u, \quad t\ \text{in mm} \\ &\phi = 0.65,\ 0.55, \quad \Omega = 2.22 \end{aligned}",
            r"P_{nv} = 0.6 F_u 2 t e_{net}, \quad \phi = 0.65,\ 0.75, \quad \Omega = 2.22",
            r"e_{net} = \min \left( e - \frac{l_h}{2},\ p - l_h \right)",
            r"P_{nt} = U_{sl} (W - n_b d_h) t F_u, \quad U_{sl} = 0.9 + 0.1 \frac{d n_b}{W}",
            r"P_{nbolt} = F_{nv} \frac{\pi d^2}{4}, \quad \phi = 0.75, \quad \Omega = 2.00",
            r"P_a = \min(n_b n_r \min(\text{per bolt}),\ \text{net section})",
        ],
    },
    "mechanical/G-7114": {
        "group": "steel-cold-formed",
        "slug": "g-7114-stud-joist-selection",
        "featured_case": "G-7114-V1",
        "guidance": (
            "Use this to pick a light steel stud or joist, as in a manufacturer's height or span table. Enter the available strengths of the profile, from its table or from mechanical/G-7118 and mechanical/G-7119. Without axial force it gives the greatest span and spacing. With axial force it checks the height you enter."
        ),
        "formulas_latex": [
            r"M = \frac{p s L^2}{8}, \quad R = \frac{p s L}{2}",
            r"\delta = \frac{5 p_s s L^4}{384 E I_x} \le \frac{L}{n}",
            r"L_m = \sqrt{\frac{8 M_a}{p s}}, \quad L_v = \frac{2 V_a}{p s}, \quad L_r = \frac{2 R_a}{p s}",
            r"L_d = \left( \frac{384 E I_x}{5 p_s s n} \right)^{1/3}",
            r"L_{max} = \min(L_m, L_v, L_r, L_d), \quad s_{max} = \frac{s}{U}",
            r"\frac{P}{P_a} + \frac{B_1 p_1 s L^2}{8 M_a} \le 1",
            r"\begin{aligned} &B_1 = \frac{1}{1 - \alpha P / P_e}, \quad P_e = \frac{\pi^2 E I_x}{L^2} \\ &\alpha = 1.0\ \text{(LRFD, LSD)},\ 1.6\ \text{(ASD)} \end{aligned}",
        ],
    },
    "mechanical/G-7124": {
        "group": "steel-cold-formed",
        "slug": "g-7124-aisi-distortional-buckling",
        "featured_case": "G-7124-V1",
        "guidance": (
            "Use this to get the distortional buckling load or moment that mechanical/G-7118 and mechanical/G-7119 ask for. Leave out the sheathing data for a free flange. With sheathing, enter its rigidity, the member spacing and the joint stiffness. Brace distance and end moments raise the result."
        ),
        "formulas_latex": [
            r"F_{crd} = \beta \frac{k_{\phi fe} + k_{\phi we} + k_\phi}{k_{\phi fg} + k_{\phi wg}}",
            r"\begin{aligned} k_{\phi fe} &= \left( \frac{\pi}{L} \right)^4 E (x - h)^2 \left( I_x - \frac{I_{xy}^2}{I_y} \right) \\ &+ \left( \frac{\pi}{L} \right)^2 G J \end{aligned}",
            r"\begin{aligned} k_{\phi fg} &= \left( \frac{\pi}{L} \right)^2 \{ A [ (x - h)^2 c^2 - 2 y (x - h) c + h^2 + y^2 ] \\ &+ I_x + I_y \}, \quad c = \frac{I_{xy}}{I_y} \end{aligned}",
            r"k_{\phi we} = \frac{E t^3}{6 h_o (1 - \mu^2)}, \quad k_{\phi wg} = \left( \frac{\pi}{L} \right)^2 \frac{t h_o^3}{60} \quad \text{(compression)}",
            r"\begin{aligned} k_{\phi we} = \frac{E t^3}{12 (1 - \mu^2)} &\left[ \frac{3}{h_o} + \left( \frac{\pi}{L} \right)^2 \frac{19 h_o}{60} \right. \\ &\left. + \left( \frac{\pi}{L} \right)^4 \frac{h_o^3}{240} \right] \quad \text{(bending)} \end{aligned}",
            r"k_{\phi wg} = \frac{h_o t \pi^2}{13440} \cdot \frac{N}{D} \quad \text{(bending)}, \quad r = \left( \frac{L}{h_o} \right)^2",
            r"\begin{aligned} N &= [45360 (1 - \xi) + 62160] r + 448 \pi^2 \\ &+ [53 + 3 (1 - \xi)] \frac{\pi^4}{r} \end{aligned}",
            r"D = \pi^4 + 28 \pi^2 r + 420 r^2",
            r"\begin{aligned} L_{crd}^4 &= \frac{6 \pi^4 h_o (1 - \mu^2)}{t^3} (x - h)^2 \left( I_x - \frac{I_{xy}^2}{I_y} \right) \\ &\text{(compression)} \end{aligned}",
            r"\begin{aligned} L_{crd}^4 &= \frac{4 \pi^4 h_o (1 - \mu^2)}{t^3} (x - h)^2 \left( I_x - \frac{I_{xy}^2}{I_y} \right) \\ &+ \frac{\pi^4 h_o^4}{720} \quad \text{(bending)} \end{aligned}",
            r"\beta = 1 + 0.4 \left( \frac{L}{L_m} \right)^{0.7} \left( 1 + \frac{M_1}{M_2} \right)^{0.7} \le 1.3",
            r"\frac{1}{k_\phi} = \frac{1}{k_{\phi w}} + \frac{1}{k_{\phi c}}, \quad k_{\phi w} = \frac{2 EI_w}{s}\ \text{per side}",
        ],
    },
    "mechanical/G-7125": {
        "group": "steel-cold-formed",
        "slug": "g-7125-stud-track-connection",
        "featured_case": "G-7125-V1",
        "guidance": (
            "Use this for the ends of wind-loaded studs. Choose screwed where both flanges are fixed to the track. Choose deflection track where the head must let the floor move: then enter the gap and the stud spacing. Use the strength as the end strength in mechanical/G-7114."
        ),
        "formulas_latex": [
            r"\begin{aligned} P_{nst} = C t^2 F_y &\left( 1 - 0.19 \sqrt{R/t} \right) \left( 1 + 0.74 \sqrt{N/t} \right) \\ &\left( 1 - 0.019 \sqrt{h/t} \right) \end{aligned}",
            r"C = 3.70\ \text{(single, interior)},\ 2.78\ \text{or}\ 1.85\ \text{(single, at an opening)}",
            r"C = 7.40\ \text{(two studs)},\ 5.55\ \text{(toe to toe at an opening)}",
            r"P_{nt} = 0.6 t_t (20 t_t + 14.2\ \text{mm}) F_{ut} \quad (\text{single interior stud},\ t_t < t)",
            r"P_{nt} = 15.2 t^2 F_{ut} \quad (\text{back to back},\ t_t \ge t)",
            r"P_{nt} = \frac{w_{dt} t_t^2 F_{yt}}{4 e} \quad (\text{deflection track})",
            r"w_{dt} = 71.0 \frac{e^{0.5}}{t_t^{1.5}} + 139.7 \le S \quad (\text{mm})",
            r"P_a = \min(\phi P_n)\ \text{or}\ \min(P_n / \Omega)",
        ],
    },
    "mechanical/G-7126": {
        "group": "steel-cold-formed",
        "slug": "g-7126-aisi-bearing-stiffener",
        "featured_case": "G-7126-V1",
        "guidance": (
            "Use this where the web of a joist or beam cripples at a support or under a wall above. Choose the stiffener: fitted, a piece of stud or track, or a clip angle at the rim. Take the web strength without stiffener from mechanical/G-7116."
        ),
        "formulas_latex": [
            r"P_{n1} = \min(F_{yw}, F_{ys}) (18 t^2 + A_s)\ \text{(interior)}, \quad 10 t^2\ \text{at an end}",
            r"P_{n2} = F_n (b_w t + A_s)",
            r"b_w = 25 t \left( 0.0024 \frac{L_{st}}{t} + 0.72 \right) \le 25 t \quad \text{(interior)}",
            r"b_w = 12 t \left( 0.0044 \frac{L_{st}}{t} + 0.83 \right) \le 12 t \quad \text{(end)}",
            r"(w/t)_s = 1.28 \sqrt{\frac{E}{F_{ys}}}, \quad (w/t)_u = 0.42 \sqrt{\frac{E}{F_{ys}}}",
            r"P_n = 0.7 (P_{wc} + A_s F_{ys}) \ge P_{wc} \quad \text{(stud or track)}",
            r"P_n = 0.9 (P_{wc} + P_t + 0.5 A_s F_{ys}) \quad \text{(clip angle)}",
            r"P_a = \phi P_n\ \text{or}\ P_n / \Omega",
        ],
    },
    "mechanical/G-7127": {
        "group": "steel-cold-formed",
        "slug": "g-7127-power-actuated-fastener",
        "featured_case": "G-7127-V1",
        "guidance": (
            "Use this for pins shot through steel deck or framing into a steel beam, and for framing track pinned to concrete. For tension also enter the washer diameter and a tested pull-out strength, since the specification gives no formula for it. Compare the result with the approval of the product."
        ),
        "formulas_latex": [
            r"F_{uh} = 455 e^{HRC/40}\ \text{MPa}",
            r"P_{nvp} = 0.6 \frac{\pi d_{ae}^2}{4} F_{uh}, \quad \phi = 0.60,\ 0.55, \quad \Omega = 2.65",
            r"P_{nb} = \alpha_b d_s t_1 F_{u1}, \quad \phi = 0.80,\ 0.65, \quad \Omega = 2.05",
            r"\begin{aligned} &P_{nos} = \frac{d_{ae}^{1.8} t_2^{0.2} (F_{y2} E^2)^{1/3}}{30} \\ &\phi = 0.60,\ 0.50, \quad \Omega = 2.55 \end{aligned}",
            r"\begin{aligned} &P_{nv} = 1.2 t_1 \left( e - \frac{d_s}{2} \right) F_{u1} \\ &\phi = 0.50,\ 0.75, \quad \Omega = 3.00 \end{aligned}",
            r"P_{ntp} = \frac{\pi d_{ae}^2}{4} F_{uh}, \quad \phi = 0.60,\ 0.50, \quad \Omega = 2.65",
            r"\begin{aligned} &P_{nov} = \alpha_w t_1 d_w F_{u1}, \quad d_w \le 15.2\ \text{mm} \\ &\phi = 0.50,\ 0.40, \quad \Omega = 3.00 \end{aligned}",
            r"P_{not}\ \text{from tests}, \quad \phi = 0.40,\ 0.30, \quad \Omega = 4.00",
            r"P_{nc} = 6.45\ \text{kN (track on concrete)}, \quad \phi = 0.50,\ 0.40, \quad \Omega = 3.25",
        ],
    },
    "mechanical/G-7128": {
        "group": "steel-cold-formed",
        "slug": "g-7128-aisi-combined-forces",
        "featured_case": "G-7128-V1",
        "guidance": (
            "Use this after the single strengths are known, from mechanical/G-7118 and mechanical/G-7119. Choose compression, tension or torsion. Enter the elastic buckling loads to amplify first-order moments, or leave them out when the moments already come from a second-order analysis. Shear with bending is in mechanical/G-7115."
        ),
        "formulas_latex": [
            r"\frac{P}{P_a} + \frac{B_{1x} M_x}{M_{ax}} + \frac{B_{1y} M_y}{M_{ay}} \le 1 \quad \text{(compression)}",
            r"\begin{aligned} &B_1 = \frac{C_m}{1 - \alpha P / P_e} \ge 1 \\ &\alpha = 1.0\ \text{(LRFD, LSD)},\ 1.6\ \text{(ASD)} \end{aligned}",
            r"\frac{M_x}{M_{axt}} + \frac{M_y}{M_{ayt}} + \frac{P}{P_a} \le 1 \quad \text{(tension)}",
            r"\frac{M_x}{M_{ax}} + \frac{M_y}{M_{ay}} - \frac{P}{P_a} \le 1 \quad \text{(tension)}",
            r"R = \frac{f_{bmax}}{f_b + f_t} \le 1, \quad 1.15 R \le 1\ \text{at the web-flange corner}",
            r"M_{aR} = R M_{ax} \ge M_x",
        ],
    },
    "mechanical/G-7129": {
        "group": "steel-cold-formed",
        "slug": "g-7129-aisi-connection-rupture",
        "featured_case": "G-7129-V1",
        "guidance": (
            "Use this for the end of a thin tension member: a strap brace, an angle by one leg or a channel by its web. Enter the net areas of the block to check block shear too. Bearing of bolts is in mechanical/G-7123, screws are in mechanical/G-7120."
        ),
        "formulas_latex": [
            r"\begin{aligned} &P_{nt} = U_{sl} A_n F_u \\ &A_n = A_g - n_b d_h t + n_d t \frac{s_1^2}{4 g + 2 d_h} \end{aligned}",
            r"U_{sl} = 0.9 + 0.1 \frac{d n_b}{W}\ \text{(flat sheet)}, \quad 1.0\ \text{with staggered holes}",
            r"U_{sl} = \frac{1}{1.1 + \dfrac{0.5 b_1}{b_2 + b_1} + \dfrac{2 x}{L}} \quad \text{(bolted angle)}",
            r"U_{sl} = \frac{1}{1.1 + \dfrac{b_1}{b_2 + 2 b_1} + \dfrac{x}{L}} \quad \text{(bolted channel)}",
            r"0.4 \le U_{sl} = 1 - 1.20 \frac{x}{L} \le 0.9 \quad \text{(welded angle)}",
            r"0.5 \le U_{sl} = 1 - 0.36 \frac{x}{L} \le 0.9 \quad \text{(welded channel)}",
            r"P_{nr} = \min(0.6 F_y A_{gv},\ 0.6 F_u A_{nv}) + U_{bs} F_u A_{nt}",
            r"P_{nv} = 0.6 F_u A_{nr}, \quad T_n = A_g F_y",
            r"T_a = \min(\phi P_n)\ \text{or}\ \min(P_n / \Omega)",
        ],
    },
    "mechanical/G-7130": {
        "group": "steel-cold-formed",
        "slug": "g-7130-aisi-built-up-section",
        "featured_case": "G-7130-V1",
        "guidance": (
            "Use this for double joists, double studs and cover plates. It gives the greatest spacing of the screws or welds that hold the parts together. For a column it also gives the modified slenderness: enter that as the effective length over the radius in mechanical/G-7118."
        ),
        "formulas_latex": [
            r"s_{max} = \min \left( \frac{L}{6},\ \frac{2 g T_s}{m q} \right), \quad q = \max \left( 3 w,\ \frac{P_s}{N} \right)",
            r"T_r = \frac{P_s m}{2 g} \quad \text{if}\ N < s",
            r"\lambda_m = \sqrt{\lambda_o^2 + \left( \frac{s}{r_i} \right)^2}, \quad \frac{s}{r_i} \le 0.5 \lambda_g",
            r"T_r = 0.025 P_a \quad \text{(column)}",
            r"\begin{aligned} &s_a = \frac{V_s}{q_v}, \quad s_b = 1.5 t \sqrt{\frac{E}{\alpha f_c}} \\ &\alpha = 1.67\ \text{(ASD)},\ 1.0\ \text{(LRFD, LSD)} \end{aligned}",
            r"\begin{aligned} &s_c = \max(3 w_f,\ c t \sqrt{E / F_y}) \\ &c = 1.11\ \text{for}\ w_f / t < 0.50 \sqrt{E / F_y},\ \text{else}\ 1.33 \end{aligned}",
        ],
    },
    "mechanical/G-7131": {
        "group": "steel-cold-formed",
        "slug": "g-7131-steel-deck-diaphragm-strength",
        "featured_case": "G-7131-V1",
        "guidance": (
            "Use this for a roof or wall of bare steel deck that carries wind or seismic shear. List the place of every end fastener across one panel, then the side lap connections along its length. Take the fastener strengths from mechanical/G-7121, mechanical/G-7120 or the product report. Stiffness is in mechanical/G-7132."
        ),
        "formulas_latex": [
            r"S_{ni} = [2 A (\lambda - 1) + \beta] \frac{P_{nf}}{L}",
            r"\lambda = 1 - \frac{D_d L_v}{369 \sqrt{t}} \ge 0.7 \quad (L_v\ \text{in m}, \ D_d\ \text{and}\ t\ \text{in mm})",
            r"\beta = n_s \frac{P_{ns}}{P_{nf}} + 2 n_p \frac{\sum x_p^2}{w^2} + 4 \frac{\sum x_e^2}{w^2}",
            r"S_{nc} = \frac{N \beta P_{nf}}{\sqrt{L^2 N^2 + \beta^2}}",
            r"S_{ne} = \frac{1}{L} \left[ \left( \frac{2 \sum |x_e|}{w} + \frac{n_p \sum |x_p|}{w} \right) P_{nf} + n_e P_{nfs} \right]",
            r"S_{np} = \min \left( \frac{n_d}{w_t} \right) P_{nf}",
            r"\begin{aligned} &S_{no} = \frac{4.20}{L_v^2} \left( \frac{I_{xg}^3 t^3 d}{s} \right)^{0.25} \\ &\text{in kN/m},\ L_v\ \text{in m, others in mm} \end{aligned}",
            r"S_{nl} = P_{nw} \frac{d - b_f / 2}{D_d d}",
            r"\begin{aligned} P_{nw} = 4.36 t^2 F_y \sin \theta &\left( 1 - 0.04 \sqrt{R/t} \right) \\ &\left( 1 + 0.25 \sqrt{N_{ext}/t} \right) \left( 1 - 0.025 \sqrt{h/t} \right) \end{aligned}",
            r"S_a = \min(\phi S)\ \text{or}\ \min(S / \Omega)",
        ],
    },
    "mechanical/G-7132": {
        "group": "steel-cold-formed",
        "slug": "g-7132-steel-deck-diaphragm-stiffness",
        "featured_case": "G-7132-V1",
        "guidance": (
            "Use this for the stiffness G' of a bare steel deck roof, to find its deflection or to tell a flexible diaphragm from a rigid one. Use the same panel and fastener pattern as in mechanical/G-7131. Add the span, depth and load of the diaphragm to get the deflection at midspan."
        ),
        "formulas_latex": [
            r"G' = \frac{E t K}{c_1 + c_2 + C}",
            r"c_1 = 2 (1 + \mu) \frac{s}{d}, \quad c_2 = \gamma_c \frac{D}{L}",
            r"C = \frac{E t}{w} \cdot \frac{2 L S_f}{2 \dfrac{\sum |x_e|}{w} + n_p \dfrac{\sum |x_p|}{w} + 2 n_s \dfrac{S_f}{S_s}}",
            r"D = \frac{\sum U_i D_i}{\sum U_i}, \quad D_i = \frac{\gamma_i f}{i d t^{1.5}}",
            r"S_f = \frac{28.8 c}{1000 \sqrt{t}}, \quad c = 1.15\ \text{(weld)},\ 1.3\ \text{(screw)},\ 1.5\ \text{(wood)}",
            r"\begin{aligned} &S_s = \frac{28.8 c}{1000 \sqrt{t}} \\ &c = 1.25\ \text{(weld)},\ 3.0\ \text{(screw)},\ 30\ \text{(button punch)} \end{aligned}",
            r"K = 1\ \text{(lap down)},\ S_f / S_s\ \text{(lap up)},\ 0.5\ \text{(wood)}",
            r"\delta_v = \frac{q L_d^2}{8 B G'}, \quad \delta_b = \frac{5 q L_d^4}{384 E A_c B^2 / 2}",
        ],
    },
    "mechanical/G-7133": {
        "group": "steel-cold-formed",
        "slug": "g-7133-steel-sheet-shear-wall",
        "featured_case": "G-7133-V1",
        "guidance": (
            "Use this for a stud wall with thin steel sheet on one face that carries wind or seismic shear. Take the strength of one sheathing screw from mechanical/G-7120. Compare the result with the tabulated value of the standard when your assembly is in its table. The deflection is in mechanical/G-7134."
        ),
        "formulas_latex": [
            r"\begin{aligned} &v_n = \frac{k \cos \alpha}{w} \min(P_n, w_e t F_y), \quad \alpha = \arctan \frac{h}{w} \\ &k = 1.33\ \text{(seismic)}\ \text{or}\ 1.23 \end{aligned}",
            r"w_e = \rho \frac{w}{\sin \alpha}, \quad \rho = 1\ \text{for}\ \lambda \le 0.0819",
            r"\rho = \frac{1 - 0.55 (\lambda - 0.08)^{0.12}}{\lambda^{0.12}}",
            r"\lambda = 1.736 \frac{\alpha_1 \alpha_2}{\beta_1 \beta_2 \beta_3^2 (h/w)}",
            r"\begin{aligned} &\alpha_1 = \frac{F_{ush}}{310.3}, \quad \alpha_2 = \frac{F_{uf}}{310.3} \\ &\beta_1 = \frac{t}{0.457}, \quad \beta_2 = \frac{t_f}{0.457}, \quad \beta_3 = \frac{s}{152.4} \end{aligned}",
            r"P_n = n P_{ns}, \quad n = 1 + \left\lfloor \frac{w_e}{2 s \sin \alpha} \right\rfloor + \left\lfloor \frac{w_e}{2 s \cos \alpha} \right\rfloor",
            r"V_n = v_n w \min \left( 1, \frac{2 w}{h} \right)",
            r"\text{Seismic:}\ V_a = 0.60 V_n\ \text{(LRFD)}\ \text{or}\ \frac{V_n}{2.50}\ \text{(ASD)}",
            r"\text{Wind and other:}\ V_a = 0.65 V_n\ \text{(LRFD)}\ \text{or}\ \frac{V_n}{2.00}\ \text{(ASD)}",
            r"\Omega_E = \frac{1.1 v_n + v_{fin}}{v_n} \le 1.8, \quad v_{fin} \ge 0.1 v_n",
            r"V_E = \Omega_E V_n, \quad C_E = V_E \frac{h}{w}\ \text{(seismic)}\ \text{or}\ V \frac{h}{w}",
        ],
    },
    "mechanical/G-7134": {
        "group": "steel-cold-formed",
        "slug": "g-7134-shear-wall-deflection",
        "featured_case": "G-7134-V1",
        "guidance": (
            "Use this for the drift of a stud wall sheathed with wood panels or thin steel sheet. Take the hold-down deformation from its product report at the force of the wall. Check the strength first, because the equation holds only up to the nominal strength."
        ),
        "formulas_latex": [
            r"\delta = \delta_1 + \delta_2 + \delta_3 + \delta_4, \quad v = \frac{V}{b}",
            r"\delta_1 = \frac{2 v h^3}{3 E A_c b}",
            r"\delta_2 = \omega_1 \omega_2 \frac{v h}{\rho G t_s}",
            r"\delta_3 = \omega_1^{5/4} \omega_2 \omega_3 \omega_4 \left( \frac{v}{\beta} \right)^2",
            r"\delta_4 = \frac{h}{b} \delta_a",
            r"\omega_1 = \frac{s}{152.4}, \quad \omega_2 = \frac{0.838}{t_{st}}, \quad \omega_3 = \sqrt{\frac{h/b}{2}}",
            r"\text{Steel:}\ \omega_4 = \sqrt{\frac{227.5}{F_y}}, \quad \beta = 1.01 \frac{t_s}{0.457}, \quad \rho = 0.075 \frac{t_s}{0.457}",
            r"\begin{aligned} &\text{Wood:}\ \omega_4 = 1 \\ &\text{plywood}\ \beta = 2.35,\ \rho = 1.85 \\ &\text{OSB and CSP}\ \beta = 1.91,\ \rho = 1.05 \end{aligned}",
        ],
    },
    "mechanical/G-7135": {
        "group": "steel-cold-formed",
        "slug": "g-7135-strap-braced-wall",
        "featured_case": "G-7135-V1",
        "guidance": (
            "Use this for a stud wall braced by flat diagonal straps. Size the strap from the shear force, then use the expected strength for the end studs, the hold-downs and the strap connections. For a wall higher than 1.9 times its length, add the track and stud properties to get the stud moments."
        ),
        "formulas_latex": [
            r"V_n = \frac{T_n w}{\sqrt{h^2 + w^2}}, \quad T_n = A_g F_y, \quad A_g = n_f b_s t_s",
            r"V_a = 0.90 V_n\ \text{(LRFD, LSD)}\ \text{or}\ \frac{V_n}{1.67}\ \text{(ASD)}",
            r"\begin{aligned} &\Omega_E = R_y + \frac{v_{fin} w}{V_n} \le 1.8, \quad v_{fin} \ge \frac{0.2 V_n}{w} \\ &\text{Canada:}\ \Omega_E = R_y \end{aligned}",
            r"V_E = \Omega_E V_n, \quad T_E = R_y T_n, \quad C_E = V_E \frac{h}{w}",
            r"r_1 = \frac{R_t F_u}{R_y F_y} \ge 1.2, \quad r_2 = \frac{R_t A_n F_u}{R_y A_g F_y} > 1",
            r"k_T = \left[ \frac{h^3}{w^2 E A_c} + \frac{(h^2 + w^2)^{1.5}}{w^2 E A_g} \right]^{-1}",
            r"k_F = \frac{24 E I_c}{h^3} \cdot \frac{6 I_b / I_c + w / h}{6 I_b / I_c + 4 w / h}",
            r"V_F = R_y V_n \frac{k_F}{k_F + k_T}",
            r"M_b = \frac{V_F h}{2} \cdot \frac{3 i + 1}{6 i + 1}, \quad i = \frac{I_b h}{I_c w}",
            r"M_h = M_b - 0.5 V_F h_0",
        ],
    },
    "mechanical/G-7136": {
        "group": "steel-cold-formed",
        "slug": "g-7136-box-header",
        "featured_case": "G-7136-V1",
        "guidance": (
            "Use this for a header of two C-sections boxed with tracks over a door or window. Get the web crippling strength from mechanical/G-7116 and the shear strength from mechanical/G-7119, each for both webs. Check the section below each stud that lands on the header."
        ),
        "formulas_latex": [
            r"M_n = S_e F_y, \quad M_a = 0.90 M_n\ \text{or}\ \frac{M_n}{1.67}",
            r"\alpha = 2.3 \frac{0.879}{t_c} \ge 1\ \text{within the limits, else}\ 1",
            r"P_a = \phi \alpha P_n\ \text{or}\ \frac{\alpha P_n}{\Omega}, \quad \phi = 0.85,\ 0.80\ \text{(LSD)},\ \Omega = 1.80",
            r"U_{MP} = \left( \frac{P}{\alpha P_n} + \frac{M}{M_n} \right) \frac{1}{1.5 \phi}\ \text{or}\ \frac{\Omega}{1.5}, \quad \Omega = 1.85",
            r"\begin{aligned} &\text{Flanges up:} \\ &U_{MP} = \left( 0.91 \frac{P}{P_n} + \frac{M}{M_n} \right) \frac{1}{1.33 \phi}\ \text{or}\ \frac{\Omega}{1.33} \end{aligned}",
            r"\text{Flanges up:}\ \phi = 0.90,\ 0.75\ \text{(LSD)},\ \Omega = 1.70",
            r"\begin{aligned} &U_M = \frac{M}{M_a}, \quad U_P = \frac{P}{P_a}, \quad U_V = \frac{V}{V_a} \\ &U_{MV} = \sqrt{U_M^2 + U_V^2} \end{aligned}",
        ],
    },
    "mechanical/G-7137": {
        "group": "steel-cold-formed",
        "slug": "g-7137-l-header",
        "featured_case": "G-7137-V1",
        "guidance": (
            "Use this for a light header of one or two long-legged angles over a door or window. Give the effective section modulus of the angles for the top flange. For uplift on a roof, use two angles or add inverted ones."
        ),
        "formulas_latex": [
            r"M_{no} = S_{xc} F_y",
            r"\begin{aligned} &\text{Double:}\ M_{ng} = M_{no} \\ &0.9 M_{no}\ \text{for}\ L_h > 203\ \text{mm and}\ L/L_h < 10 \end{aligned}",
            r"M_{nu} = R M_{ng}, \quad 0.20 \le R = 0.25 - 0.0025 \left( \frac{L_h}{t} - 150 \right) \le 0.25",
            r"\text{Single:}\ M_{ng} = M_{no}\ \text{for}\ L_h \le 152\ \text{mm, else}\ 0.9 M_{no}",
            r"\begin{aligned} &\text{Gravity:}\ \phi = 0.90,\ 0.85\ \text{(LSD)},\ \Omega = 1.67 \\ &\text{double},\ L_h > 203\ \text{mm:}\ 0.70,\ 0.65,\ 2.25 \end{aligned}",
            r"\text{Uplift:}\ \phi = 0.80,\ 0.75\ \text{(LSD)},\ \Omega = 2.0",
            r"\text{Double with inverted angles:}\ M_n = M_{ng} + M_{nu}",
            r"q = \frac{8 M_a}{L^2}",
        ],
    },
    "mechanical/G-7138": {
        "group": "steel-cold-formed",
        "slug": "g-7138-c-z-brace-force",
        "featured_case": "G-7138-V1",
        "guidance": (
            "Use this for the bridging of wall studs, girts and purlins that have no sheathing to hold them. Enter the loads near one brace, then the axial force if there is one. Multiply by the number of members between anchors, because the forces of a row add up."
        ),
        "formulas_latex": [
            r"\begin{aligned} &P_{L1} = f \left( W_y K' - \frac{W_x}{2} + \frac{M_z}{d} \right) \\ &P_{L2} = f \left( W_y K' - \frac{W_x}{2} - \frac{M_z}{d} \right) \end{aligned}",
            r"f = 1.5,\ W = w a\ \text{(uniform load)}, \quad f = 1.0\ \text{(point loads)}",
            r"M_z = -W_x e_{sy} + W_y e_{sx}, \quad e_{sx} = m + e_w\ \text{(C)}\ \text{or}\ e_w\ \text{(Z)}",
            r"K' = 0\ \text{(C)}, \quad K' = \frac{I_{xy}}{2 I_x}\ \text{(Z)}",
            r"\text{Share of a point load:}\ 1\ (l \le 0.3 a), \quad 1.4 \left( 1 - \frac{l}{a} \right)\ (l \le a)",
            r"P_{rb} = 0.02 P\ \text{(stud)}\ \text{or}\ 0.01 P",
            r"\begin{aligned} &\beta_{rb} = \frac{2 (4 - 2/n)}{a} \Omega P\ \text{or}\ \frac{2 (4 - 2/n)}{a} \cdot \frac{P}{\phi} \\ &\Omega = 2.0,\ \phi = 0.75,\ 0.70\ \text{(LSD)} \end{aligned}",
            r"P_b = \max(|P_{L1}|, |P_{L2}|) + P_{rb}, \quad P_{anc} = n_m P_b",
        ],
    },
    "mechanical/G-7139": {
        "group": "steel-cold-formed",
        "slug": "g-7139-concrete-filled-deck-diaphragm",
        "featured_case": "G-7139-V1",
        "guidance": (
            "Use this for a floor slab on steel deck, or an insulating concrete roof, that carries wind or seismic shear in its plane. For insulating fill take the strength of the connections from mechanical/G-7131. Add the slip part from mechanical/G-7132 to count the stiffness of the deck."
        ),
        "formulas_latex": [
            r"\text{Structural:}\ S_n = 0.266 \lambda_{LW} t_e \sqrt{f_c}, \quad t_e = t_a + \frac{E}{E_c} t \frac{d}{s}",
            r"\lambda_{LW} = 1.0,\ 0.85\ \text{(sand-lightweight)},\ 0.75\ \text{(lightweight)}",
            r"\begin{aligned} &\text{Insulating:}\ S_n = S_d + 0.111 d_c \sqrt{f_c} \\ &\text{with board:}\ S_n = S_d + 11.2 \sqrt{f_c} \end{aligned}",
            r"S_a = \phi S_n\ \text{or}\ \frac{S_n}{\Omega}",
            r"\text{Structural:}\ \phi = 0.80,\ 0.75\ \text{(LSD)},\ \Omega = 2.00",
            r"\text{Insulating:}\ \phi = 0.50,\ 0.45\ \text{(LSD)},\ \Omega = 3.25",
            r"G' = \frac{E t}{2.6 s / d + C} + K_3, \quad K_3 = 0.786 d_c f_c^{0.7}",
            r"K_4 = 0.40 t_e \sqrt{f_c}",
            r"a_s = \frac{\phi Q_n}{v}\ (\phi = 0.55,\ \text{LSD}\ 0.50)\ \text{or}\ \frac{Q_n}{3.00 v}",
        ],
    },
    "mechanical/G-7140": {
        "group": "steel-cold-formed",
        "slug": "g-7140-deck-fastener-uplift",
        "featured_case": "G-7140-V1",
        "guidance": (
            "Use this when wind lifts a steel deck roof while the deck also works as a diaphragm. Take the strengths of the single fastener from mechanical/G-7120, mechanical/G-7121 or mechanical/G-7127. Put the reduced shear strength into mechanical/G-7131."
        ),
        "formulas_latex": [
            r"P_{nft} = r P_{nf}, \quad r = \min(\text{shares}) \le 1",
            r"\text{Weld:}\ r_w = 1\ \text{for}\ \left( \frac{T}{\phi_t P_{nov}} \right)^{1.5} \le 0.15",
            r"\text{Weld:}\ r_w = \left[ 1 - \left( \frac{T}{\phi_t P_{nov}} \right)^{1.5} \right]^{1/1.5}\ \text{above}",
            r"\text{Weld:}\ \phi_t = 0.60,\ 0.50\ \text{(LSD)},\ \Omega_t = 2.5",
            r"\begin{aligned} &\text{Screw:}\ r_{ov} = \frac{1.10 \phi - 0.71 T / P_{nov}}{\phi_d} \\ &\phi = 0.65,\ 0.55\ \text{(LSD)},\ \Omega = 2.35 \end{aligned}",
            r"\begin{aligned} &\text{Screw:}\ r_{ot} = \frac{1.15 \phi - T / P_{not}}{\phi_d} \\ &\phi = 0.60,\ 0.50\ \text{(LSD)},\ \Omega = 2.55 \end{aligned}",
            r"\begin{aligned} &\text{Screw:}\ r_s = 1.3 - \frac{T}{\phi_t P_{nts}} \\ &\phi_t = 0.50,\ 0.40\ \text{(LSD)},\ \Omega_t = 3.0 \end{aligned}",
            r"\begin{aligned} &\phi_d\ \text{wind:}\ 0.80,\ 0.75\ \text{(LSD)},\ \Omega_d = 2.00 \\ &\phi_d\ \text{other:}\ 0.70,\ 0.55\ \text{(LSD)},\ \Omega_d = 2.30 \end{aligned}",
            r"\text{Power-actuated:}\ r_p = 1 - \frac{T}{\min(\phi_{ov} P_{nov}, P_{aot})}",
            r"\text{Power-actuated:}\ \phi_{ov} = 0.50,\ 0.40\ \text{(LSD)},\ \Omega_{ov} = 3.00",
        ],
    },
    "mechanical/G-7141": {
        "group": "steel-cold-formed",
        "slug": "g-7141-purlin-uplift-bending",
        "featured_case": "G-7141-V1",
        "guidance": (
            "Use this for roof purlins and wall girts under wind suction, with the panel on the tension flange. Take the local buckling strength from mechanical/G-7119 with full bracing. For axial force in the same purlin use mechanical/G-7142."
        ),
        "formulas_latex": [
            r"M_n = R r M_{nlo}",
            r"\text{Simple span:}\ R = 0.70\ (d \le 165\ \text{mm}),\ 0.65\ (d \le 216\ \text{mm})",
            r"\text{Simple span},\ 216 < d \le 305\ \text{mm:}\ R = 0.50\ \text{(Z)},\ 0.40\ \text{(C)}",
            r"\text{Continuous:}\ R = 0.60\ \text{(C)},\ 0.70\ \text{(Z)}",
            r"r = 1 - 0.0004 t_i\ \text{(simple span)},\ 1\ \text{(continuous)}",
            r"M_a = 0.90 M_n\ \text{(LRFD, LSD)}\ \text{or}\ \frac{M_n}{1.67}\ \text{(ASD)}",
        ],
    },
    "mechanical/G-7142": {
        "group": "steel-cold-formed",
        "slug": "g-7142-purlin-sheathed-compression",
        "featured_case": "G-7142-V1",
        "guidance": (
            "Use this for a purlin or girt that also carries wind or seismic compression along the building. The strong axis strength comes from mechanical/G-7118 with the weak axis braced. With bending at the same time go on to mechanical/G-7128."
        ),
        "formulas_latex": [
            r"\text{Fastened through:}\ P_n = \frac{C_1 C_2 C_3 A E}{29500}, \quad E = 203000\ \text{MPa}",
            r"C_1 = 0.79 x + 0.54, \quad x = \frac{a}{b}\ \text{(Z)},\ \frac{b - a}{b}\ \text{(C)}",
            r"C_2 = 1.17 \cdot 0.0394 t + 0.93",
            r"C_3 = 0.0394 (2.5 b - 1.63 d) + 22.8",
            r"\text{Standing seam:}\ P_n = k_{af} R F_y A",
            r"\begin{aligned} k_{af} &= 0.36\ (d/t \le 90) \\ &= 0.72 - \frac{d}{250 t}\ (90 < d/t \le 130) \\ &= 0.20\ \text{above} \end{aligned}",
            r"P_{ay} = 0.85 P_n\ \text{(LRFD)},\ 0.80 P_n\ \text{(LSD)},\ \frac{P_n}{1.80}\ \text{(ASD)}",
            r"P_a = \min(P_{ay}, P_{ax})",
        ],
    },
    "mechanical/G-7143": {
        "group": "steel-cold-formed",
        "slug": "g-7143-purlin-roof-anchorage",
        "featured_case": "G-7143-V1",
        "guidance": (
            "Use this for a C- or Z-purlin roof under gravity load, to size the anti-roll clips or other anchors that stop the purlins from rolling. The six coefficients come from tables I6.4.1-1 to I6.4.1-3 of AISI S100. Without a panel on the purlins use mechanical/G-7138."
        ),
        "formulas_latex": [
            r"P_i = C_1 w_i L (\alpha_i \tau \cos \theta - \sigma)",
            r"\tau = \frac{C_2}{1000} \frac{I_{xy} L}{I_x d} + C_3 \frac{(m + 0.25 b) t}{d^2}, \quad \sigma = C_4 \sin \theta",
            r"K_{eff,ij} = \left[ \frac{1}{K_a} + \frac{|s_i - s_j|}{C_6 L A_p E} \right]^{-1}",
            r"K_{sys} = \frac{C_5}{1000} N_p \frac{E L t^2}{d^2}",
            r"K_{tot,i} = \sum_j K_{eff,ij} + K_{sys}",
            r"P_{L,j} = \sum_i P_i \frac{K_{eff,ij}}{K_{tot,i}}",
            r"K_{req} = \Omega \frac{20 |\Sigma P_i|}{d}\ (\Omega = 2.00)\ \text{or}\ \frac{20 |\Sigma P_i|}{\phi d}",
            r"\phi = 0.75\ \text{(LRFD)},\ 0.70\ \text{(LSD)}",
        ],
    },
    "mechanical/G-7144": {
        "group": "steel-cold-formed",
        "slug": "g-7144-deck-sidelap-weld",
        "featured_case": "G-7144-V1",
        "guidance": (
            "Use this for the connections between two deck sheets, away from the supports. Put the nominal strength into mechanical/G-7131 and the flexibility into mechanical/G-7132. Side lap screws come from mechanical/G-7120."
        ),
        "formulas_latex": [
            r"\text{Arc spot:}\ P_{ns} = 1.65 t d_a F_u, \quad d_a = d - t, \quad s_{min} = 2.75 d",
            r"\text{Other welds:}\ P_{ns} = \kappa L_w t F_u",
            r"\begin{aligned} &\text{Fillet:}\ \kappa = 1 - 0.01 \frac{L_w}{t}\ \left( \frac{L_w}{t} < 25 \right),\ 0.75\ \text{above} \\ &s_{min} = 1.4 L_w \end{aligned}",
            r"\text{Flare groove:}\ \kappa = 0.75, \quad s_{min} = 1.15 L_w",
            r"\text{Top arc seam:}\ \kappa = \left( 4 \frac{F_u}{F_y} - 1.52 \right) \left( \frac{t}{L_w} \right)^{0.33}",
            r"\text{Top arc seam:}\ s_{min} = \left( 6.67 \frac{F_u}{F_y} - 2.53 \right) L_w \left( \frac{t}{L_w} \right)^{0.33}",
            r"\text{Button punch:}\ P_{ns} = 0.45\ \text{kN}\ (D_d \le 76.2\ \text{mm}),\ \text{else}\ 0",
            r"\begin{aligned} &S_s = \frac{28.8 k}{1000 \sqrt{t}} \\ &k = 1.25\ \text{(arc spot)},\ 30\ \text{(button punch)} \end{aligned}",
            r"\text{Top arc seam:}\ k = 1.12 \left( \frac{L_w}{38} \right)^{0.25}",
        ],
    },
    "mechanical/G-7145": {
        "group": "steel-cold-formed",
        "slug": "g-7145-special-bolted-moment-frame",
        "featured_case": "G-7145-V1",
        "guidance": (
            "Use this for one-storey platforms and mezzanines with hollow section columns and C-beams, joined by eight snug-tight bolts. It gives the moment that beam and column must carry elastically in an earthquake. The storey drift comes from the building code."
        ),
        "formulas_latex": [
            r"V_e = V_S + V_B, \quad M_e = h V_e",
            r"V_S = 0.33 G_S N T, \quad \Delta_S = \frac{2 h_{os} h}{d_{max}}",
            r"V_{B,max} = G_B N R_0, \quad R_0 = \min(d t R_t F_u)",
            r"\Delta_{B,max} = C_{DB} \cdot 8.636\ \text{mm} \cdot \frac{h}{d_{max}}",
            r"C_{DB} = 1 - 0.588 \ln \left( 1 - 0.817 RBS^{1.82} \right)",
            r"RBS = \frac{(t F_u)_{weaker}}{(t F_u)_{stronger}}, \quad t = t_w + t_p\ \text{(beam)}",
            r"\left( \frac{V_B}{V_{B,max}} \right)^2 + \left( 1 - \frac{\Delta_B}{\Delta_{B,max}} \right)^{1.43} = 1",
            r"\Delta_B = \Delta - \Delta_S - \frac{n V_e}{K}",
            r"G_S = \frac{\Sigma d_i}{h + y_0}, \quad G_B = \frac{\Sigma d_i R_i / R_0}{h + y_0}",
            r"R_i = 2.1 R_0 (1 - e^{-5 \delta_i})^{0.55}\ (\delta_i\ \text{in inches})",
            r"V_{bp} = \frac{V_e}{N} \frac{t_p}{t_w + t_p}",
        ],
    },
    "mechanical/G-7146": {
        "group": "steel-cold-formed",
        "slug": "g-7146-perforated-shear-wall",
        "featured_case": "G-7146-V1",
        "guidance": (
            "Use this for a sheathed wall with doors or windows that has hold-downs only at its two ends. Take the unit strength of the sheathing from tests or from mechanical/G-7133. A wall without openings, or with a hold-down at every segment, is checked segment by segment."
        ),
        "formulas_latex": [
            r"V_n = C_a v_n L_{eff}",
            r"C_a = \frac{F L}{\Sigma L_i} \le 1, \quad F = \frac{r}{3 - 2 r}",
            r"r = \frac{1}{1 + \frac{A_o}{h \Sigma L_i}}, \quad A_o = h_o (L - \Sigma L_i)",
            r"L_{eff} = \Sigma L_i \min \left( 1, \frac{2 L_i}{h} \right)",
            r"V_a = 0.65 V_n\ \text{(LRFD)},\ 0.70 V_n\ \text{(LSD)},\ \frac{V_n}{2.00}\ \text{(ASD)}",
            r"v = \frac{V}{C_a \Sigma L_i}, \quad C = \frac{V h}{C_a \Sigma L_i}",
        ],
    },
    "mechanical/G-7147": {
        "group": "steel-cold-formed",
        "slug": "g-7147-truss-web-member",
        "featured_case": "G-7147-V1",
        "guidance": (
            "Use this for diagonals and verticals of light steel trusses that are screwed back-to-back to the chord. The strengths come from mechanical/G-7118 and mechanical/G-7119. Check the chord at the joint with mechanical/G-7150."
        ),
        "formulas_latex": [
            r"\eta_1 = \frac{R P}{P_a} + \frac{C_{my} R P e}{M_{ay} \alpha_y} \le 1",
            r"R = - \left( \frac{L / r_y}{173} \right)^2 + \frac{L / r_y}{88} - 0.22 \ge 0.6",
            r"\alpha_y = 1 - \frac{c P}{P_{Ey}}, \quad c = 1.80\ \text{(ASD)},\ 1.0\ \text{(LRFD, LSD)}",
            r"P_{Ey} = \frac{\pi^2 E A}{(L / r_y)^2}, \quad E = 203000\ \text{MPa}",
            r"\eta = \max \left( \eta_1, \frac{P}{P_a} \right)",
        ],
    },
    "mechanical/G-7148": {
        "group": "steel-cold-formed",
        "slug": "g-7148-truss-gusset-plate",
        "featured_case": "G-7148-V1",
        "guidance": (
            "Use this for flat gusset plates of 1.4 to 2.6 mm at the heel or ridge of a light steel truss. The fasteners come from mechanical/G-7120. For plates of hot-rolled trusses use the gusset calculations of the joint group."
        ),
        "formulas_latex": [
            r"P_n = R_g b t F_y",
            r"R_g = 0.47 \frac{W_{min}}{L_{eff}} + 0.3\ \left( \frac{W_{min}}{L_{eff}} \le 1.5 \right),\ 1.0\ \text{above}",
            r"W_{min} = \min(W_p, g + 2 l_c \tan 30^\circ)",
            r"b = \rho W_{min}, \quad \rho = 1\ (\lambda \le 0.673),\ \frac{1 - 0.22 / \lambda}{\lambda}\ \text{above}",
            r"\lambda = \sqrt{\frac{F_y}{F_{cr}}}, \quad F_{cr} = \frac{4 \pi^2 E}{12 (1 - 0.3^2)} \left( \frac{t}{W_{min}} \right)^2",
            r"P_a = 0.60 P_n\ \text{(LRFD)},\ 0.50 P_n\ \text{(LSD)},\ \frac{P_n}{2.50}\ \text{(ASD)}",
        ],
    },
    "mechanical/G-7149": {
        "group": "steel-cold-formed",
        "slug": "g-7149-coped-truss-heel",
        "featured_case": "G-7149-V1",
        "guidance": (
            "Use this where the flange of a C-shaped chord is cut back at the support or at a pitch break. Take the web crippling strength without cope from mechanical/G-7116 and the bearing stiffener from mechanical/G-7126."
        ),
        "formulas_latex": [
            r"\begin{aligned} &I_{min} \ge 6.7\ \text{cm}^4:\ R_a = R V_{a0} \\ &R = 0.976 - \frac{0.556 c}{h} - \frac{0.532 d_c}{h} \le 1 \end{aligned}",
            r"\begin{aligned} &I_{min} < 6.7\ \text{cm}^4:\ R_a = R P_{a0} \\ &R = 1.036 - \frac{0.668 c}{h} - \frac{0.0505 d_c}{h} \le 1 \end{aligned}",
        ],
    },
    "mechanical/G-7150": {
        "group": "steel-cold-formed",
        "slug": "g-7150-truss-chord-panel-point",
        "featured_case": "G-7150-V1",
        "guidance": (
            "Use this where a purlin or another load presses on the C-shaped compression chord at a panel point. The nominal strengths come from mechanical/G-7118, mechanical/G-7119 and mechanical/G-7116, before any safety or resistance factor."
        ),
        "formulas_latex": [
            r"\Sigma = \frac{P}{P_{no}} + \frac{M_x}{M_{nxo}} + \frac{R}{R_n} \le \Sigma_{lim}",
            r"\Sigma_{lim} = \frac{1.49}{1.95}\ \text{(ASD)},\ 1.49 \cdot 0.85\ \text{(LRFD)},\ 1.49 \cdot 0.80\ \text{(LSD)}",
            r"\eta = \frac{\Sigma}{\Sigma_{lim}}",
        ],
    },
    "mechanical/G-7151": {
        "group": "steel-cold-formed",
        "slug": "g-7151-cold-formed-round-tube",
        "featured_case": "G-7151-V1",
        "guidance": (
            "Use this for round tubes that are cold-formed from sheet, with a thin wall. For open C- and Z-sections use mechanical/G-7118 and mechanical/G-7119. Thicker walls give the strength of a tube without local buckling."
        ),
        "formulas_latex": [
            r"\kappa = \frac{D}{t} \frac{F_y}{E} \le 0.441, \quad E = 203000\ \text{MPa}",
            r"F_{cre} = \frac{\pi^2 E}{(K L / r)^2}, \quad \lambda_c = \sqrt{\frac{F_y}{F_{cre}}}",
            r"F_n = 0.658^{\lambda_c^2} F_y\ (\lambda_c \le 1.5),\ \frac{0.877 F_y}{\lambda_c^2}\ \text{above}",
            r"A_o = \left( \frac{0.037}{\kappa} + 0.667 \right) A \le A, \quad R = \frac{F_y}{2 F_{cre}} \le 1",
            r"A_e = A_o + R (A - A_o), \quad P_n = A_e F_n",
            r"M_n = S_f F_{nb}, \quad F_{nb} = 1.25 F_y\ (\kappa \le 0.0714)",
            r"F_{nb} = \left( 0.970 + \frac{0.020}{\kappa} \right) F_y\ (\kappa \le 0.318),\ \frac{0.328 F_y}{\kappa}\ \text{above}",
            r"P_a = 0.85 P_n\ \text{(LRFD)},\ 0.80 P_n\ \text{(LSD)},\ \frac{P_n}{1.80}\ \text{(ASD)}",
            r"M_a = 0.95 M_n\ \text{(LRFD)},\ 0.90 M_n\ \text{(LSD)},\ \frac{M_n}{1.67}\ \text{(ASD)}",
            r"\eta = \frac{P}{P_a} + \frac{M}{M_a}",
        ],
    },
    "mechanical/G-7152": {
        "group": "steel-cold-formed",
        "slug": "g-7152-cold-formed-fatigue",
        "featured_case": "G-7152-V1",
        "guidance": (
            "Use this for sheet steel members and their welds, screws and bolts under repeated load, such as crane, machine or vehicle loads. For hot-rolled members and plates use the fatigue calculations of the welding and steel groups."
        ),
        "formulas_latex": [
            r"F_{SR} = \max(F_c, F_{TH}), \quad F_c = \left( \frac{327 C_f}{N} \right)^{0.333}\ \text{(MPa)}",
            r"C_f, F_{TH}: \text{from table M1-1 for the stress category, or}",
            r"\text{Fasteners in shear: } C_f = 22 \cdot 10^{8}, \quad F_{TH} = 48\ \text{MPa}",
            r"\text{Threads in tension: } C_f = 3.9 \cdot 10^{8}, \quad F_{TH} = 48\ \text{MPa}",
            r"N_f = \frac{327 C_f}{f_r^{1/0.333}} \quad (f_r > F_{TH})",
        ],
    },
    "mechanical/G-7153": {
        "group": "steel-cold-formed",
        "slug": "g-7153-resistance-factor-from-tests",
        "featured_case": "G-7153-V1",
        "guidance": (
            "Use this when no formula covers a part, or to check a design formula against tests. Enter at least three tests of the same kind. For tests against a formula, enter the strength that the formula gives for the measured sizes and steel."
        ),
        "formulas_latex": [
            r"\varphi = C_\varphi M_m F_m P_m e^{-\beta_o V}, \quad \Omega = \frac{1.6}{\varphi}",
            r"V = \sqrt{V_M^2 + V_F^2 + C_P V_P^2 + 0.21^2}",
            r"C_\varphi = 1.52\ \text{(LRFD)},\ 1.42\ \text{(LSD)}",
            r"\begin{aligned} &\beta_o = 2.5\ \text{(members)},\ 3.5\ \text{(connections), LRFD} \\ &\beta_o = 3.0\ \text{(members)},\ 4.0\ \text{(connections), LSD} \end{aligned}",
            r"C_P = \left( 1 + \frac{1}{n} \right) \frac{m}{m - 2}, \quad m = n - 1, \quad C_P = 5.7\ \text{for}\ n = 3",
            r"V_P = \frac{s}{\bar{x}} \ge 0.065, \quad x = R_t\ \text{or}\ \frac{R_t}{R_n}",
            r"P_m = 1\ \text{without a model, else}\ \frac{1}{n} \sum \frac{R_{t,i}}{R_{n,i}}",
        ],
    },
    "mechanical/G-7154": {
        "group": "steel-cold-formed",
        "slug": "g-7154-cold-formed-inelastic-reserve",
        "featured_case": "G-7154-V1",
        "guidance": (
            "Use this for stocky sections whose elastic buckling moments lie well above the yield moment. mechanical/G-7106 stops at the yield moment. The distortional buckling moment of C- and Z-sections can come from mechanical/G-7124."
        ),
        "formulas_latex": [
            r"M_y = S_f F_y, \quad M_p = Z_f F_y",
            r"\begin{aligned} &M_{ne} = M_p - (M_p - M_y) \frac{\sqrt{M_y / M_{cre}} - 0.23}{0.37} \le M_p \\ &M_{cre} > 2.78 M_y \end{aligned}",
            r"M_{nl} = M_y + \left( 1 - \frac{1}{C_{yl}^2} \right) (M_p - M_y), \quad C_{yl} = \sqrt{\frac{0.776}{\lambda_l}} \le 3",
            r"M_{nd} = M_y + \left( 1 - \frac{1}{C_{yd}^2} \right) (M_p - M_y), \quad C_{yd} = \sqrt{\frac{0.673}{\lambda_d}} \le 3",
            r"\lambda_l = \sqrt{\frac{M_y}{M_{crl}}} \le 0.776, \quad \lambda_d = \sqrt{\frac{M_y}{M_{crd}}} \le 0.673",
            r"\begin{aligned} &M_n = \min(M_{ne}, M_{nl}, M_{nd}) \\ &M_a = 0.90 M_n\ \text{(LRFD, LSD)},\ \frac{M_n}{1.67}\ \text{(ASD)} \end{aligned}",
        ],
    },
    "mechanical/G-7155": {
        "group": "steel-cold-formed",
        "slug": "g-7155-cold-formed-column-holes",
        "featured_case": "G-7155-V1",
        "guidance": (
            "Use this for studs and columns with punched web holes. Take the elastic buckling loads from a model that has the holes. For a column without holes use mechanical/G-7105 or mechanical/G-7118."
        ),
        "formulas_latex": [
            r"P_y = A_g F_y, \quad P_{ynet} = A_{net} F_y, \quad \lambda_c = \sqrt{\frac{P_y}{P_{cre}}}",
            r"P_{ne} = 0.658^{\lambda_c^2} P_y\ (\lambda_c \le 1.5),\ \frac{0.877 P_y}{\lambda_c^2}\ \text{above}",
            r"P_{nl} = \left[ 1 - 0.15 \left( \frac{P_{crl}}{P_{ne}} \right)^{0.4} \right] \left( \frac{P_{crl}}{P_{ne}} \right)^{0.4} P_{ne} \le P_{ynet}",
            r"\lambda_l = \sqrt{\frac{P_{ne}}{P_{crl}}}, \quad P_{nl} = \min(P_{ne}, P_{ynet})\ \text{for}\ \lambda_l \le 0.776",
            r"f(\lambda) = \left( 1 - \frac{0.25}{\lambda^{1.2}} \right) \frac{P_y}{\lambda^{1.2}}, \quad \lambda_d = \sqrt{\frac{P_y}{P_{crd}}}",
            r"\lambda_{d1} = 0.561 \frac{P_{ynet}}{P_y}, \quad \lambda_{d2} = 0.561 \left[ 14 \left( \frac{P_y}{P_{ynet}} \right)^{0.4} - 13 \right]",
            r"P_{nd} = P_{ynet}\ (\lambda_d \le \lambda_{d1}),\ f(\lambda_d)\ (\lambda_d > \lambda_{d2})",
            r"P_{nd} = P_{ynet} - \frac{P_{ynet} - f(\lambda_{d2})}{\lambda_{d2} - \lambda_{d1}} (\lambda_d - \lambda_{d1})\ \text{between}",
            r"P_n = \min(P_{nl}, P_{nd})",
            r"P_a = 0.85 P_n\ \text{(LRFD)},\ 0.80 P_n\ \text{(LSD)},\ \frac{P_n}{1.80}\ \text{(ASD)}",
        ],
    },
    "mechanical/G-7156": {
        "group": "steel-cold-formed",
        "slug": "g-7156-cold-formed-beam-holes",
        "featured_case": "G-7156-V1",
        "guidance": (
            "Use this for joists and purlins with punched web holes. Take the elastic buckling moments from a model that has the holes. For a beam without holes use mechanical/G-7106 or mechanical/G-7119."
        ),
        "formulas_latex": [
            r"M_y = S_f F_y, \quad M_{ynet} = S_{fnet} F_y",
            r"M_{ne} = M_y\ (M_{cre} \ge 2.78 M_y),\ M_{cre}\ (M_{cre} \le 0.56 M_y)",
            r"M_{ne} = \frac{10}{9} M_y \left( 1 - \frac{10 M_y}{36 M_{cre}} \right)\ \text{between}",
            r"M_{nl} = \left[ 1 - 0.15 \left( \frac{M_{crl}}{M_{ne}} \right)^{0.4} \right] \left( \frac{M_{crl}}{M_{ne}} \right)^{0.4} M_{ne} \le M_{ynet}",
            r"\lambda_l = \sqrt{\frac{M_{ne}}{M_{crl}}}, \quad M_{nl} = \min(M_{ne}, M_{ynet})\ \text{for}\ \lambda_l \le 0.776",
            r"f(\lambda) = \left( 1 - \frac{0.22}{\lambda} \right) \frac{M_y}{\lambda}\ (\lambda > 0.673), \quad \lambda_d = \sqrt{\frac{M_y}{M_{crd}}}",
            r"\begin{aligned} &\lambda_{d1} = 0.673 \left( \frac{M_{ynet}}{M_y} \right)^3 \\ &\lambda_{d2} = 0.673 \left[ 1.7 \left( \frac{M_y}{M_{ynet}} \right)^{2.7} - 0.7 \right] \end{aligned}",
            r"M_{nd} = M_{ynet}\ (\lambda_d \le \lambda_{d1}),\ f(\lambda_d)\ (\lambda_d > \lambda_{d2})",
            r"\begin{aligned} &M_{nd} = M_{ynet} - \frac{M_{ynet} - f(\lambda_{d2})}{\lambda_{d2} - \lambda_{d1}} (\lambda_d - \lambda_{d1}) \\ &M_{nd} \le f(\lambda_d)\ \text{between} \end{aligned}",
            r"\begin{aligned} &M_n = \min(M_{nl}, M_{nd}) \\ &M_a = 0.90 M_n\ \text{(LRFD, LSD)},\ \frac{M_n}{1.67}\ \text{(ASD)} \end{aligned}",
        ],
    },
    "mechanical/G-7157": {
        "group": "steel-cold-formed",
        "slug": "g-7157-cold-work-yield-stress",
        "featured_case": "G-7157-V1",
        "guidance": (
            "Use this for compact cold-formed sections, where the corners are a large share of the area. Take the result as the yield stress in mechanical/G-7118 or mechanical/G-7119, but only if local and distortional buckling do not reduce the strength."
        ),
        "formulas_latex": [
            r"F_{ya} = C F_{yc} + (1 - C) F_{yf} \le F_{uv}",
            r"F_{yc} = \frac{B_c F_{yv}}{(R / t)^m}, \quad \frac{R}{t} \le 7, \quad \frac{F_{uv}}{F_{yv}} \ge 1.2",
            r"B_c = 3.69 \frac{F_{uv}}{F_{yv}} - 0.819 \left( \frac{F_{uv}}{F_{yv}} \right)^2 - 1.79",
            r"m = 0.192 \frac{F_{uv}}{F_{yv}} - 0.068",
            r"C = \frac{A_c}{A}, \quad A_c = n \frac{\theta}{180^\circ} \pi \left( R + \frac{t}{2} \right) t",
        ],
    },
    "mechanical/G-7158": {
        "group": "steel-cold-formed",
        "slug": "g-7158-intermediate-stiffener-width",
        "featured_case": "G-7158-V1",
        "guidance": (
            "Use this for the compression flange of steel deck, hat sections and panels with ribs along the span. For flat elements without ribs, or with a lip on one edge, use mechanical/G-7117."
        ),
        "formulas_latex": [
            r"b_e = \frac{\rho A_g}{t}, \quad \rho = 1\ (\lambda \le 0.673),\ \frac{1 - 0.22 / \lambda}{\lambda}\ \text{above}",
            r"\lambda = \sqrt{\frac{f}{F_{cr}}}, \quad F_{cr} = \frac{k \pi^2 E}{12 (1 - 0.3^2)} \left( \frac{t}{b_o} \right)^2",
            r"k = \min(R_w k_d, k_{loc}), \quad k_{loc} = 4 \left( \frac{b_o}{b_p} \right)^2",
            r"R_w = 2\ \left( \frac{b_o}{h} < 1 \right),\ \frac{11 - b_o / h}{5} \ge 0.5\ \text{above}",
            r"k_d = \frac{(1 + \beta^2)^2 + 2 \sum \gamma_i \omega_i}{\beta^2 (1 + 2 \sum \delta_i \omega_i)}",
            r"\beta = \left( 2 \sum \gamma_i \omega_i + 1 \right)^{0.25} \le \frac{L_{br}}{b_o}",
            r"\gamma_i = \frac{10.92 I_{sp,i}}{b_o t^3}, \quad \delta_i = \frac{A_{s,i}}{b_o t}, \quad \omega_i = \sin^2 \left( \frac{\pi c_i}{b_o} \right)",
        ],
    },
    "mechanical/G-7159": {
        "group": "steel-cold-formed",
        "slug": "g-7159-flange-curling",
        "featured_case": "G-7159-V1",
        "guidance": (
            "Use this for pans, panels and hat sections with very wide thin flanges, where the flange moves towards the neutral axis in bending. Get the effective width for the average stress from mechanical/G-7117 or mechanical/G-7158."
        ),
        "formulas_latex": [
            r"w_0 = \sqrt{\frac{0.061 t d E}{f_{av}}}, \quad E = 203000\ \text{MPa}",
            r"c_f = \frac{d}{100} \left( \frac{w_f}{w_0} \right)^4",
            r"w_{f,max} = w_0 \left( \frac{100 c_{lim}}{d} \right)^{0.25}",
            r"\eta = \frac{c_f}{c_{lim}}",
        ],
    },
    "mechanical/G-7160": {
        "group": "steel-cold-formed",
        "slug": "g-7160-cold-formed-deflection",
        "featured_case": "G-7160-V1",
        "guidance": (
            "Use this for joists and purlins whose web or flange buckles locally already under service load. Take the elastic buckling moments from a finite strip analysis, the same as for mechanical/G-7106."
        ),
        "formulas_latex": [
            r"I_{eff} = \frac{I_g M_d}{M} \le I_g, \quad M_d = \min(M_{nl}, M_{nd}), \quad M \le M_y = S_f F_y",
            r"M_{ne} = M\ (M_{cre} \ge 2.78 M),\ M_{cre}\ (M_{cre} \le 0.56 M)",
            r"M_{ne} = \frac{10}{9} M \left( 1 - \frac{10 M}{36 M_{cre}} \right)\ \text{between}",
            r"M_{nl} = M_{ne}\ (\lambda_l \le 0.776), \quad \lambda_l = \sqrt{\frac{M_{ne}}{M_{crl}}}",
            r"M_{nl} = \left[ 1 - 0.15 \left( \frac{M_{crl}}{M_{ne}} \right)^{0.4} \right] \left( \frac{M_{crl}}{M_{ne}} \right)^{0.4} M_{ne}\ \text{above}",
            r"\begin{aligned} &M_{nd} = M\ (\lambda_d \le 0.673),\ \frac{1 - 0.22 / \lambda_d}{\lambda_d} M\ \text{above} \\ &\lambda_d = \sqrt{\frac{M}{M_{crd}}} \end{aligned}",
            r"\delta = \frac{5 M L^2}{48 E I_{eff}}, \quad E = 203000\ \text{MPa}",
        ],
    },
    "mechanical/G-7161": {
        "group": "steel-cold-formed",
        "slug": "g-7161-global-buckling-holes",
        "featured_case": "G-7161-V1",
        "guidance": (
            "Use this for studs and joists with punched web holes, before mechanical/G-7155 or mechanical/G-7156. Take the gross and net section properties from a section program. For a member without holes enter a hole length of zero and the gross values twice."
        ),
        "formulas_latex": [
            r"X_{avg} = X_g \left( 1 - \frac{L_{net}}{L} \right) + X_n \frac{L_{net}}{L} \quad (X = A, I_x, I_y, J, x_o, y_o)",
            r"r_o^2 = x_o^2 + y_o^2 + \frac{I_{x,avg} + I_{y,avg}}{A_{avg}}",
            r"\sigma_{ex} = \frac{\pi^2 E I_{x,avg}}{A_g (KL_x)^2}, \quad \sigma_{ey} = \frac{\pi^2 E I_{y,avg}}{A_g (KL_y)^2}",
            r"\sigma_t = \frac{1}{A_g r_o^2} \left[ G J_{avg} + \frac{\pi^2 E C_{wn}}{(KL_t)^2} \right]",
            r"D = (F - \sigma_{ex})(F - \sigma_{ey})(F - \sigma_t)",
            r"D - F^2 (F - \sigma_{ey}) \frac{x_o^2}{r_o^2} - F^2 (F - \sigma_{ex}) \frac{y_o^2}{r_o^2} = 0",
            r"P_{cre} = A_g F_{cre}, \quad F_{cre} = \text{smallest root } F",
            r"M_{cre} = C_s C_b \frac{\pi}{KL_y} \sqrt{E I_{y,avg} \left[ G J_{avg} + \frac{\pi^2 E C_{wn}}{(KL_t)^2} \right]}",
            r"C_s = 1\ \text{(C, I, box)},\ 0.5\ \text{(Z)}, \quad C_{wn} = 0\ \text{(box)}",
        ],
    },
    "mechanical/G-7162": {
        "group": "steel-cold-formed",
        "slug": "g-7162-deck-fastener-wood",
        "featured_case": "G-7162-V1",
        "guidance": (
            "Use this for metal roof and wall panels on wood purlins or framing. Put the nominal strength into mechanical/G-7131 and the flexibility into mechanical/G-7132. For steel supports use mechanical/G-7120."
        ),
        "formulas_latex": [
            r"P_{nf} = \min(P_w, P_s, P_{ss})",
            r"P_w = k_h p_w G_w, \quad k_h = \frac{h}{h_f} \le 1",
            r"\text{Screw: } h_f = 7 d,\ h \ge 4 d. \quad \text{Nail: } h \ge \frac{h_f}{3}",
            r"P_s = k_s t d F_u",
            r"P_a = 0.55 P_{nf}\ \text{(LRFD)},\ 0.50 P_{nf}\ \text{(LSD)},\ \frac{P_{nf}}{3.00}\ \text{(ASD)}",
            r"S_f = \frac{1.5 \cdot 28.8}{1000 \sqrt{t}} \quad (t\ \text{in mm},\ S_f\ \text{in mm/kN})",
        ],
    },
    "mechanical/G-7163": {
        "group": "steel-cold-formed",
        "slug": "g-7163-perforated-deck-stiffness",
        "featured_case": "G-7163-V1",
        "guidance": (
            "Use this for acoustic roof deck with holes in the webs or flats. For deck without holes use mechanical/G-7132, and for deck with a bottom plate mechanical/G-7164. The strength comes from mechanical/G-7131."
        ),
        "formulas_latex": [
            r"k = 0.9 + p_o^2 - 1.875 p_o\ (0.2 \le p_o \le 0.58), \quad k = 1 - 2.175 p_o\ (p_o < 0.2)",
            r"s = b_f + 2 w_w + f + (E_p + 2 W_p + F_p) \left( \frac{1}{k} - 1 \right)",
            r"b \to b K^{1/3}, \quad K = 1 + A^3 \left( \frac{1}{k} - 1 \right)",
            r"A = \frac{\text{width of the band with holes}}{\text{width of the flat}}",
            r"G' = \frac{E t K_l}{2.6 \frac{s}{d} + \gamma_c \frac{D}{L} + C}",
        ],
    },
    "mechanical/G-7164": {
        "group": "steel-cold-formed",
        "slug": "g-7164-cellular-deck-stiffness",
        "featured_case": "G-7164-V1",
        "guidance": (
            "Use this for cellular floor deck, a fluted sheet on a flat bottom plate. For open deck use mechanical/G-7132, and for perforated open deck mechanical/G-7163."
        ),
        "formulas_latex": [
            r"G' = \frac{E t}{A_a + C}",
            r"A_a = 2.6 \frac{s}{d} \rho, \quad \rho = \frac{1}{1 + \frac{s t_b}{d_b t}}",
            r"s = 2 e + 2 w_w + f, \quad w_d = d - (b_f - 2 e)",
            r"d_b = w_d + w_{dp} \left( \frac{1}{k} - 1 \right)",
            r"k = 0.9 + p_o^2 - 1.875 p_o\ (0.2 \le p_o \le 0.58), \quad k = 1 - 2.175 p_o\ (p_o < 0.2)",
            r"C = \frac{E t}{w} \cdot \frac{2 L S_f}{2 \sum \frac{|x_e|}{w} + n_p \sum \frac{|x_p|}{w} + 2 n_s \frac{S_f}{S_s}}",
            r"S_f \text{ from } t + t_b, \quad S_s \text{ from the thinner sheet}",
        ],
    },
    "mechanical/G-7165": {
        "group": "steel-cold-formed",
        "slug": "g-7165-deck-over-insulation",
        "featured_case": "G-7165-V1",
        "guidance": (
            "Use this for metal building roofs and walls with insulation between panel and purlin. Put the reduced screw strengths into mechanical/G-7131. For wood supports use mechanical/G-7167."
        ),
        "formulas_latex": [
            r"P_i = R_i P_{nf}, \quad P_e = R_e P_{nf}",
            r"g \le 9.53\ \text{mm}: \quad R_i = R_e = 0.95\ \text{(wind)},\ 0.80\ \text{(other)}",
            r"g > 9.53\ \text{mm}: \quad R_i = 0,\ R_e = 1",
            r"\text{Lap up and } g > 9.53\ \text{mm}: \quad S_{nf} = \frac{n_s P_{ns}}{L}",
        ],
    },
    "mechanical/G-7166": {
        "group": "steel-cold-formed",
        "slug": "g-7166-double-skin-panel-shear",
        "featured_case": "G-7166-V1",
        "guidance": (
            "Use this for a liner panel on the supports with sub-purlins and a second panel above. First get the diaphragm strength of the liner panel from mechanical/G-7131."
        ),
        "formulas_latex": [
            r"S = \min(S_a, S_w)",
            r"S_w = 0.95 S_{nw}\ \text{(LRFD)},\ 0.80 S_{nw}\ \text{(LSD)},\ \frac{S_{nw}}{1.60}\ \text{(ASD)}",
            r"\begin{aligned} S_{nw} &= t \tau_y & (\lambda \le 0.815) \\ S_{nw} &= 0.815 t \sqrt{\tau_{cr} \tau_y} & (\lambda \le 1.227) \\ S_{nw} &= t \tau_{cr} & (\lambda > 1.227) \end{aligned}",
            r"\tau_y = 0.6 F_y, \quad \tau_{cr} = \frac{5.34 \pi^2 E}{12 (1 - \mu^2) (w/t)^2}, \quad \lambda = \sqrt{\frac{\tau_y}{\tau_{cr}}}",
        ],
    },
    "mechanical/G-7167": {
        "group": "steel-cold-formed",
        "slug": "g-7167-top-flat-wood-fastener",
        "featured_case": "G-7167-V1",
        "guidance": (
            "Use this for lap screws and nails through the ribs of metal roofing into wood purlins. For fasteners through the bottom flat use mechanical/G-7162."
        ),
        "formulas_latex": [
            r"P_{nf} = \min(\max(P_h, P_{ns}), P_{ss})\ \text{(screw)},\ \min(P_h, P_{ss})\ \text{(nail)}",
            r"P_h = k_h p_t t, \quad k_h = \frac{h}{h_f} \le 1",
            r"\text{Screw: } h_f = 7 d,\ h \ge 4 d. \quad \text{Nail: } h \ge \frac{h_f}{3}",
            r"P_a = 0.55 P_{nf}\ \text{(LRFD)},\ 0.50 P_{nf}\ \text{(LSD)},\ \frac{P_{nf}}{3.00}\ \text{(ASD)}",
            r"\alpha_s = \frac{P_{ns}}{P_{nf}}",
        ],
    },
    "mechanical/G-7168": {
        "group": "steel-cold-formed",
        "slug": "g-7168-cold-formed-frame-stability",
        "featured_case": "G-7168-V1",
        "guidance": (
            "Use this for cold-formed steel frames and racks of columns after AISI S100. For hot-rolled frames after AISC 360 use mechanical/G-4302. Check the member with the results in mechanical/G-7128."
        ),
        "formulas_latex": [
            r"M = B_1 M_{nt} + B_2 M_{lt}, \quad P = P_{nt} + B_2 P_{lt}",
            r"B_1 = \frac{C_m}{1 - \alpha \frac{P_{nt} + P_{lt}}{P_{e1}}} \ge 1",
            r"B_2 = \frac{1}{1 - \alpha \frac{P_{st}}{P_{es}}} \ge 1",
            r"P_{es} = \frac{R_M H F}{\Delta_F}, \quad R_M = 1 - 0.15 \frac{P_{mf}}{P_{st}}",
            r"P_{e1} = \frac{\pi^2 \kappa E I}{(K_1 L)^2}, \quad \kappa = 0.90 \tau_b",
            r"\tau_b = 1\ (r_y \le 0.5), \quad \tau_b = 4 r_y (1 - r_y)\ (r_y > 0.5), \quad r_y = \frac{\alpha P}{A_g F_y}",
            r"C_m = 0.6 - 0.4 r_M \text{, or 1 with load between the ends}",
            r"N_i = \frac{\alpha Y}{240} \text{, with } \frac{1}{1000} \text{ more in place of } \tau_b",
            r"\alpha = 1.0\ \text{(LRFD, LSD)},\ 1.6\ \text{(ASD)}",
        ],
    },
    "mechanical/G-7169": {
        "group": "steel-cold-formed",
        "slug": "g-7169-web-crippling-holes",
        "featured_case": "G-7169-V1",
        "guidance": (
            "Use this for punched studs and joists with a hole near a support or a point load. First get the strength without the hole, for example from mechanical/G-7111."
        ),
        "formulas_latex": [
            r"P_h = R_c P_0",
            r"\text{End: } R_c = 1.01 - 0.325 \frac{d_h}{h} + 0.083 \frac{x}{h} \le 1, \quad N \ge 25.4\ \text{mm}",
            r"\text{Interior: } R_c = 0.90 - 0.047 \frac{d_h}{h} + 0.053 \frac{x}{h} \le 1, \quad N \ge 76.2\ \text{mm}",
            r"x_0 = \text{distance } x \text{ at which } R_c = 1",
        ],
    },
    "mechanical/G-7170": {
        "group": "steel-cold-formed",
        "slug": "g-7170-cover-plate-width",
        "featured_case": "G-7170-V1",
        "guidance": (
            "Use this for the flat plate of cellular deck in compression when the welds or screws along the span are far apart. For the spacing that avoids this use mechanical/G-7130."
        ),
        "formulas_latex": [
            r"b = \rho w, \quad F_c = \frac{3.29 E}{(s/t)^2}, \quad s_0 = t \sqrt{\frac{3.29 E}{f}}",
            r"F_{crl} = \frac{4 \pi^2 E}{12 (1 - \mu^2)} \left( \frac{t}{w} \right)^2",
            r"f < F_c: \quad \rho = \frac{1 - 0.22 / \lambda}{\lambda}, \quad \lambda = \sqrt{\frac{f}{F_{crl}}}",
            r"f \ge F_c: \quad \rho = \rho_t \rho_m, \quad \rho_t = \frac{1 - 0.22 / \lambda_t}{\lambda_t}, \quad \lambda_t = \sqrt{\frac{F_c}{F_{crl}}}",
            r"\rho_m = 8 \frac{F_y}{f} \sqrt{\frac{t F_c}{d f}} \le 1",
            r"\rho = 1, \ \rho_t = 1 \quad \text{up to } \lambda = 0.673",
            r"f \ge F_c: \quad w_e = 2 e + \min(0.75 s, w), \quad f_e = \max(\rho_m f, F_c)",
        ],
    },
    "mechanical/G-7171": {
        "group": "steel-cold-formed",
        "slug": "g-7171-slotted-hole-effective-width",
        "featured_case": "G-7171-V1",
        "guidance": (
            "Use this for punched studs and joists by the Effective Width Method. For elements without holes or with round holes in compression use mechanical/G-7117, and for the Direct Strength Method mechanical/G-7155 or mechanical/G-7156."
        ),
        "formulas_latex": [
            r"b = \sum \rho c, \quad \rho = \frac{1 - 0.22 / \lambda}{\lambda} \le 1 \text{ for each strip}",
            r"\lambda = \sqrt{\frac{f}{F_{cr}}}, \quad F_{cr} = \frac{0.43 \pi^2 E}{12 (1 - \mu^2)} \left( \frac{t}{c} \right)^2",
            r"\text{Compression: } c_a + c_b = w - d_h",
            r"\text{Bending: } c_a = \min \left( h_c, \frac{w - d_h}{2} \right), \quad h_c = \frac{w}{1 + \psi}, \quad \frac{d_h}{w} \ge 0.38",
        ],
    },
    "mechanical/G-7172": {
        "group": "steel-cold-formed",
        "slug": "g-7172-diaphragm-perimeter-load",
        "featured_case": "G-7172-V1",
        "guidance": (
            "Use this when the wind load of the wall enters the deck through its end fasteners, without a collector. Get the connection factor β from mechanical/G-7131."
        ),
        "formulas_latex": [
            r"\left( \frac{q}{N} + \frac{S_a L}{\beta} \right)^2 + \left( \frac{S_a}{N} \right)^2 = (\phi P_{nf})^2",
            r"S_{nf} = \frac{S_a}{\phi}, \quad r = \frac{S_a}{S_0}, \quad S_0 = S_a \text{ for } q = 0",
            r"\eta = \frac{1}{\phi P_{nf}} \sqrt{\left( \frac{q}{N} + \frac{v L}{\beta} \right)^2 + \left( \frac{v}{N} \right)^2}",
            r"m_x = q y_b, \quad \text{with } \frac{1}{\Omega} \text{ for } \phi \text{ in ASD}",
        ],
    },
    "mechanical/G-7173": {
        "group": "steel-cold-formed",
        "slug": "g-7173-panel-shear-wall",
        "featured_case": "G-7173-V1",
        "guidance": (
            "Use this for a stud wall with OSB, plywood or gypsum board and no openings. Read the unit strength for your panel, screws and studs from the table of the standard. The deflection is in mechanical/G-7134, and a wall with openings in mechanical/G-7146."
        ),
        "formulas_latex": [
            r"V_n = v_s w k_s, \quad k_s = \frac{2 w}{h} \le 1",
            r"\text{One face: } v_s = v_1",
            r"\text{Both faces: } v_s = \max(2 v_{min}, v_{max})",
            r"\text{Mixed along the wall: } v_s = \max \left( v_{min}, v_{max} \frac{w_s}{w} \right)",
            r"\begin{aligned} &\text{S240: } V_a = 0.65 V_n\ \text{(LRFD)}, \quad \frac{V_n}{2.00}\ \text{(ASD)}, \\ &0.70 V_n\ \text{(LSD; 0.60 without wood)} \end{aligned}",
            r"\text{S400: } V_a = 0.60 V_n\ \text{(LRFD)}, \quad \frac{V_n}{2.50}\ \text{(ASD)}, \quad 0.70 V_n\ \text{(LSD)}",
            r"E_v = \Omega_E V_n, \quad \Omega_E = \frac{1.1 v_1 + v_f}{v_1} \le 1.8, \quad v_f \ge 0.1 v_1",
            r"\Omega_E = 1.33\ \text{or}\ 1.45\ \text{(Canada)}, \quad 1.5\ \text{(gypsum, fiberboard)}",
            r"C = \frac{V h}{L}, \quad C_E = \frac{E_v h}{L}",
        ],
    },
    "mechanical/G-7174": {
        "group": "steel-cold-formed",
        "slug": "g-7174-wood-panel-diaphragm",
        "featured_case": "G-7174-V1",
        "guidance": (
            "Use this for floors and roofs of plywood or OSB on steel joists. For steel deck use mechanical/G-7131 and mechanical/G-7132. Take the shear modulus from the product standard of the panel."
        ),
        "formulas_latex": [
            r"\delta_b = \delta_1 + \delta_2 + \delta_3 + \delta_4, \quad v = \frac{V}{2 b}",
            r"\delta = \delta_b\ \text{(blocked)}, \quad 2.5 \delta_b\ \text{(unblocked)}",
            r"\delta_1 = \frac{0.052 v L^3}{E A_c b}",
            r"\delta_2 = \omega_1 \omega_2 \frac{v L}{\rho G t_s}",
            r"\delta_3 = \omega_1^{5/4} \omega_2 \alpha \left( \frac{v}{2 \beta} \right)^2",
            r"\delta_4 = \frac{\sum \Delta_c X}{2 b}",
            r"\omega_1 = \frac{s}{152.4}, \quad \omega_2 = \frac{0.838}{t_f}",
            r"\begin{aligned} &\text{Plywood: } \beta = 2.35,\ \rho = 1.85 \\ &\text{OSB and CSP: } \beta = 1.91,\ \rho = 1.05 \end{aligned}",
            r"\begin{aligned} &v_a = 0.65 k_d v_n\ \text{(LRFD)}, \quad \frac{k_d v_n}{2.00}\ \text{(ASD)} \\ &k_d = 1,\ 0.75\ \text{(normal)},\ 0.67\ \text{(permanent)} \end{aligned}",
            r"C = \frac{V L}{8 b}",
        ],
    },
    "mechanical/G-7175": {
        "group": "steel-cold-formed",
        "slug": "g-7175-lipped-flange-stiffeners",
        "featured_case": "G-7175-V1",
        "guidance": (
            "Use this for wide C- and Z-section flanges with a lip and one or two stiffeners. Without stiffeners use mechanical/G-7117. For a flange between two webs use mechanical/G-7158."
        ),
        "formulas_latex": [
            r"\frac{b_o}{t} \le 0.328 S: \text{ fully effective}, \quad S = 1.28 \sqrt{\frac{E}{f}}",
            r"k_l = c_D R_I^n + 0.43 \le 4, \quad n = 0.582 - \frac{b_o / t}{4 S} \ge \frac{1}{3}",
            r"c_D = 3.57\ (D / b_o \le 0.25), \quad 4.82 - 5 \frac{D}{b_o}\ \text{(up to 0.8)}",
            r"R_I = \frac{I_s}{I_a} \le 1, \quad I_s = \frac{d^3 t \sin^2 \theta}{12}",
            r"I_a = 399 t^4 \left( \frac{b_o / t}{S} - 0.328 \right)^3 \le t^4 \left( 115 \frac{b_o / t}{S} + 5 \right)",
            r"\begin{aligned} &k_l < 4: \quad b_e = \rho b_o\ \text{with}\ k = k_l, \\ &b_1 = \frac{b_e R_I}{2}, \quad b_2 = b_e - b_1 \end{aligned}",
            r"k_l = 4: \quad b_e = \frac{\rho A_g}{t}, \quad k = \min(R_w k_d, k_{loc}), \quad R_w \le 1",
            r"k_{loc} = 4 \left( \frac{b_o}{b_p} \right)^2, \quad R_w = \frac{11 - b_o / h}{5} \ge 0.5",
            r"k_d \text{ as in mechanical/G-7158}, \quad \rho = \frac{1 - 0.22 / \lambda}{\lambda} \le 1, \quad \lambda = \sqrt{\frac{f}{F_{cr}}}",
            r"F_{cr} = \frac{k \pi^2 E}{12 (1 - 0.3^2)} \left( \frac{t}{b_o} \right)^2",
            r"d_s = \rho_l d R_I",
        ],
    },
    "mechanical/G-7176": {
        "group": "steel-cold-formed",
        "slug": "g-7176-unstiffened-stress-gradient",
        "featured_case": "G-7176-V1",
        "guidance": (
            "Use this for lips of beams and for channel flanges bent about the weak axis. For an even stress, or a web in bending, use mechanical/G-7117."
        ),
        "formulas_latex": [
            r"b = \rho w, \quad \psi = \left| \frac{f_2}{f_1} \right|, \quad \lambda = \sqrt{\frac{f}{F_{cr}}}, \quad F_{cr} = \frac{k \pi^2 E}{12 (1 - 0.3^2)} \left( \frac{t}{w} \right)^2",
            r"\text{Both edges compressed: } \rho = \frac{1 - 0.22 / \lambda}{\lambda} \le 1",
            r"\begin{aligned} &k = \frac{0.578}{\psi + 0.34}\ \text{(more at the web)}, \\ &k = 0.57 - 0.21 \psi + 0.07 \psi^2\ \text{(more at the free edge)} \end{aligned}",
            r"\text{Free edge compressed, tension at the web: } k = 0.57 + 0.21 \psi + 0.07 \psi^2",
            r"\rho = (1 + \psi) \frac{1 - 0.22 (1 + \psi) / \lambda}{\lambda}\ \text{for}\ \lambda > 0.673 (1 + \psi)",
            r"\text{Web side compressed, tension at the free edge: } k = 1.70 + 5 \psi + 17.1 \psi^2",
            r"\rho = (1 - \psi) \frac{1 - 0.22 / \lambda}{\lambda} + \psi\ \text{for}\ \lambda > 0.673,\ \psi < 1",
            r"\text{Plain C-section: } k = 0.145 \frac{b_o}{h_o} + 1.256, \quad \rho = \frac{0.925}{\sqrt{\lambda}}\ \text{for}\ \lambda > 0.856",
        ],
    },
    "mechanical/G-7177": {
        "group": "steel-cold-formed",
        "slug": "g-7177-distortional-buckling-holes",
        "featured_case": "G-7177-V1",
        "guidance": (
            "Use this for punched studs, joists and rack columns. Put the result in the strength checks of mechanical/G-7155 for columns or mechanical/G-7156 for beams. Without holes use mechanical/G-7124."
        ),
        "formulas_latex": [
            r"F_{crd} = \frac{k_{\phi fe} + k_{\phi we} + k_{\phi}}{k_{\phi fg} + k_{\phi wg}}, \quad L = \min(L_{crd}, L_m)",
            r"\text{Single holes: } t_r = t \left( 1 - \frac{L_h}{L_{crd}} \right)^{1/3}, \quad L_{crd}\ \text{with}\ t",
            r"\text{Pattern: } t_r = t r_w^{1/3}, \quad L_{crd}\ \text{with}\ t_r",
            r"k_{\phi we} = \frac{E t_r^3}{6 h_o (1 - \mu^2)}, \quad k_{\phi wg} = \left( \frac{\pi}{L} \right)^2 \frac{t_r h_o^3}{60}\ \text{(compression)}",
            r"k_{\phi we} = \frac{E t_r^3}{12 (1 - \mu^2)} \left[ \frac{3}{h_o} + \left( \frac{\pi}{L} \right)^2 \frac{19 h_o}{60} + \left( \frac{\pi}{L} \right)^4 \frac{h_o^3}{240} \right]\ \text{(bending)}",
            r"\begin{aligned} &k_{\phi wg}\ \text{in bending},\ k_{\phi fe}\ \text{and}\ k_{\phi fg}\ \text{as in mechanical/G-7124}, \\ &\text{with}\ t_r\ \text{for the web only} \end{aligned}",
        ],
    },
    "mechanical/G-5405": {
        "group": "steel-plates",
        "slug": "g-5405-box-girder-flange",
        "featured_case": "G-5405-V1",
        "guidance": (
            "Use this for the bottom flange over the piers of a box or tub girder. Enter the full width between the webs when there are no stiffeners. The shear stress from torsion lowers the resistance."
        ),
        "formulas_latex": [
            r"f_v = \frac{T}{2 A_o t_f} \le F_{vr} = \frac{0.75 \phi_v F_{yc}}{\sqrt{3}}, \quad \Delta = \sqrt{1 - 3 \left( \frac{f_v}{F_{yc}} \right)^2}",
            r"\begin{aligned} &k = 4\ (n = 0), \quad \left( \frac{8 I_s}{w t_f^3} \right)^{1/3}\ (n = 1), \\ &\left( \frac{I_s}{1.12 w t_f^3} \right)^{1/3}\ (n = 2), \quad k \le 4 \end{aligned}",
            r"k_s = \frac{5.34 + 2.84 \left( \frac{I_s}{w t_f^3} \right)^{1/3}}{(n + 1)^2} \le 5.34",
            r"\lambda_f = \frac{w}{t_f}, \quad \lambda_p = 0.57 \sqrt{\frac{E k}{F_{yc} \Delta}}, \quad \lambda_r = 0.95 \sqrt{\frac{E k}{F_{yr}}}",
            r"F_{yr} = (\Delta - r) F_{yc} \le F_{yw}",
            r"\lambda_f \le \lambda_p: \quad F_{cb} = R_b R_h F_{yc} \Delta",
            r"\lambda_f \le \lambda_r: \quad F_{cb} = R_b R_h F_{yc} \left[ \Delta - \left( \Delta - \frac{\Delta - r}{R_h} \right) \frac{\lambda_f - \lambda_p}{\lambda_r - \lambda_p} \right]",
            r"\lambda_f > \lambda_r: \quad F_{cb} = \frac{0.9 E R_b k}{\lambda_f^2}",
            r"\begin{aligned} &F_{nc} = F_{cb} \sqrt{1 - \left( \frac{f_v}{\phi_v F_{cv}} \right)^2}, \\ &F_{cv} = 0.58 F_{yc}\ \text{for}\ \lambda_f \le 1.12 \sqrt{\frac{E k_s}{F_{yc}}} \end{aligned}",
        ],
    },
    "mechanical/G-7178": {
        "group": "steel-stability",
        "slug": "g-7178-cross-frame-stiffness",
        "featured_case": "G-7178-V1",
        "guidance": (
            "Use this for cross-frames and diaphragms between bridge girders before the deck hardens. Give the web parts above and below the brace: they often govern. For a narrow group with a long span also check mechanical/G-7179."
        ),
        "formulas_latex": [
            r"\frac{1}{\beta_T} = \frac{1}{\beta_b} + \sum \frac{1}{\beta_i} + \frac{1}{\beta_g} + \frac{2}{\beta_{conn}}",
            r"\beta_{req} = \frac{2.4 L M_f^2}{\phi n E I_{eff} C_{bb}^2 \cos^2 \theta}, \quad I_{eff} = I_{yc} + \frac{t}{c} I_{yt}",
            r"M_{br} = \frac{0.005 L_b L M_f^2}{n E I_{eff} C_{bb}^2 h_o \cos \theta}, \quad F = \frac{M_{br}}{h_b}, \quad S = \frac{S_g}{\cos \theta}",
            r"\text{Tension-only X: } \beta_b = \frac{E S^2 h_b^2}{2 L_d^3 / A_d + S^3 / A_h}, \quad F_d = \frac{2 F L_d}{S}",
            r"\text{X, both diagonals: } \beta_b = \frac{A_d E S^2 h_b^2}{L_d^3}, \quad F_d = \frac{F L_d}{S}",
            r"\text{K: } \beta_b = \frac{2 E S^2 h_b^2}{8 L_d^3 / A_d + S^3 / A_h}, \quad F_d = \frac{2 F L_d}{S}",
            r"\text{Lean-on: } \beta_b = \frac{E S^2 h_b^2}{n_{gc} L_d^3 / A_d + (n_{gc} - 1)^2 S^3 / A_h}",
            r"\text{Lean-on: } F_d = \frac{n_{gc} F L_d}{S}, \quad F_h = (n_{gc} - 1) F",
            r"\text{Diaphragm: } \beta_b = \frac{6 E I_b}{S}\ \text{(same sway)}, \quad \frac{2 E I_b}{S}\ \text{(opposite sway)}",
            r"\beta_i = \frac{3.3 E}{h_i} \left( \frac{h_o}{h_i} \right)^2 \frac{1.5 h_i t_w^3 + t_s b_s^3}{12}",
            r"\beta_g = \frac{24 (n_g - 1)^2}{n_g} \frac{S_g^2 E I_x}{L^3}\ \text{(12 for lean-on)}",
        ],
    },
    "mechanical/G-7179": {
        "group": "steel-stability",
        "slug": "g-7179-girder-system-buckling",
        "featured_case": "G-7179-V1",
        "guidance": (
            "Use this when two to four girders stand alone during erection or deck casting. If the moment is too high, add girders, widen the spacing or add a lateral truss near the ends."
        ),
        "formulas_latex": [
            r"M_{gs} = \frac{\pi^2 S_o E}{L_g^2} \sqrt{I_{eff} I_x}",
            r"I_{eff} = c_n I_{yc} + \frac{t}{c} I_{yt}",
            r"c_n = 1, \tfrac{3}{2}, 2 \quad \text{and} \quad S_o = S, 2 S, 3 S \quad \text{for 2, 3 and 4 girders}",
            r"U = \frac{M_u}{M_{gs}}, \quad L_{max} = \frac{L_g}{\sqrt{U}}",
        ],
    },
    "mechanical/G-7180": {
        "group": "steel-systems",
        "slug": "g-7180-tub-girder-lateral-truss",
        "featured_case": "G-7180-V1",
        "guidance": (
            "Use this for tub girders before the deck hardens. Take the panel with the largest torque for the diagonals, and the panel with the largest bending stress as a second run. The bottom flange itself is in mechanical/G-5405."
        ),
        "formulas_latex": [
            r"\begin{aligned} &t_{eq} = \frac{2.60 s w}{N}, \quad L_d = \sqrt{s^2 + w^2}, \\ &A_t = b_f t_f + \frac{h_w t_w}{4}, \quad h_w = \sqrt{h^2 + \left( \frac{w - b_b}{2} \right)^2} \end{aligned}",
            r"\text{Warren: } N = \frac{L_d^3}{A_d} + \frac{s^3}{3} \frac{2}{A_t}",
            r"\text{Pratt: } N = \frac{L_d^3}{A_d} + \frac{w^3}{A_s} + \frac{s^3}{12} \frac{2}{A_t}",
            r"\text{X: } N = \frac{L_d^3}{2 A_d} + \frac{s^3}{12} \frac{2}{A_t}",
            r"J = \frac{4 A_o^2}{w / t_{eq} + 2 h_w / t_w + b_b / t_b}, \quad A_o = \frac{h (w + b_b)}{2}",
            r"J_o = \sum \frac{b t^3}{3}, \quad \theta' = \frac{T}{G J}, \quad G = \frac{E}{2.6}",
            r"F_{dT} = \frac{q w}{\sin \alpha}\ \text{(X: half)}, \quad q = \frac{T}{2 A_o}",
            r"F_{sT} = |F_1 - F_2| \sin \alpha\ \text{(Warren)}, \quad F_1 \sin \alpha\ \text{(Pratt)}, \quad 0\ \text{(X)}",
            r"\text{Warren: } D_b = \frac{f_x s \cos \alpha}{\frac{L_d}{A_d} + \frac{w \sin^2 \alpha}{A_s} + \frac{s^3 \sin^2 \alpha}{2 b_f^3 t_f}}",
            r"\text{Warren: } S_b = D_b \sin \alpha, \quad f_L = \frac{1.5 s S_b}{b_f^2 t_f}",
            r"\text{X: } D_b = \frac{f_x s \cos \alpha}{\frac{L_d}{A_d} + \frac{2 w \sin^2 \alpha}{A_s}}, \quad S_b = 2 D_b \sin \alpha",
            r"\text{Sloping webs: } f = \frac{p}{2} \frac{w - b_b}{2 h}, \quad F_p = f s, \quad f_L = \frac{f s^2}{2 b_f^2 t_f}",
            r"\text{X: } A_g = 0.03 w\ \text{(inches)}",
        ],
    },
    "mechanical/G-7181": {
        "group": "steel-joints",
        "slug": "g-7181-girder-field-splice",
        "featured_case": "G-7181-V1",
        "guidance": (
            "Use this for the forces first, then size the plates and bolts. Run it for the largest positive and the largest negative live load moment, with the controlling flange first. For building beams use mechanical/G-6302 or mechanical/G-6303."
        ),
        "formulas_latex": [
            r"F_{cf} = \frac{1}{2} \left( \frac{|f_{cf}|}{R_h} + \alpha \phi_f F_{yf} \right) \ge 0.75 \alpha \phi_f F_{yf}, \quad P_{cf} = F_{cf} A_e",
            r"\begin{aligned} &F_{ncf} = R_{cf} \frac{|f_{ncf}|}{R_h} \ge 0.75 \alpha \phi_f F_{yf2}, \\ &R_{cf} = \frac{F_{cf}}{|f_{cf}|}, \quad P_{ncf} = F_{ncf} A_{e2} \end{aligned}",
            r"\begin{aligned} &M_{uw} = \frac{t_w D^2}{12} |R_h F_{cf} - R_{cf} f_{ncf}|, \\ &H_{uw} = \frac{t_w D}{2} |R_h F_{cf} + R_{cf} f_{ncf}| \end{aligned}",
            r"F_{cf}\ \text{in}\ M_{uw}\ \text{and}\ H_{uw}\ \text{has the sign of}\ f_{cf}",
            r"V_{uw} = 1.5 V_u\ (V_u < 0.5 V_r), \quad \frac{V_u + V_r}{2}\ \text{otherwise}",
            r"M_t = M_{uw} + V_{uw} e",
            r"\text{Slip: } P_{fs} = 0.8 P_{cf}, \quad P_{fs2} = 0.8 P_{ncf}, \quad V_{ws} = 0.8 V_{uw}",
            r"\text{Slip: } M_{ts} = \frac{t_w D^2}{12} |f_s - f_{os}| + V_{ws} e, \quad H_s = \frac{t_w D}{2} |f_s + f_{os}|",
            r"I_p = \frac{n m}{12} \left[ s^2 (n^2 - 1) + g^2 (m^2 - 1) \right], \quad N_b = n m",
            r"P_r = \sqrt{\left( \frac{V_{uw}}{N_b} + \frac{M_t x}{I_p} \right)^2 + \left( \frac{H_{uw}}{N_b} + \frac{M_t y}{I_p} \right)^2}",
            r"x = \frac{(m - 1) g}{2}, \quad y = \frac{(n - 1) s}{2}",
        ],
    },
    "mechanical/G-7182": {
        "group": "steel-plates",
        "slug": "g-7182-bridge-web-shear",
        "featured_case": "G-7182-V1",
        "guidance": (
            "Use this for the web of a bridge girder. Start with an unstiffened web. If it is not enough, add transverse stiffeners and check the end panel and the first interior panel."
        ),
        "formulas_latex": [
            r"V_p = 0.58 F_{yw} D t_w, \quad V_{cr} = C V_p, \quad V_{ui} = \frac{V_u}{\cos \theta}",
            r"\begin{aligned} &k = 5\ \text{(unstiffened or } d_o > 3 D), \\ &k = 5 + \frac{5}{(d_o / D)^2}\ \text{(stiffened)} \end{aligned}",
            r"\frac{D}{t_w} \le 1.12 \sqrt{\frac{E k}{F_{yw}}}: \quad C = 1",
            r"\frac{D}{t_w} \le 1.40 \sqrt{\frac{E k}{F_{yw}}}: \quad C = \frac{1.12}{D / t_w} \sqrt{\frac{E k}{F_{yw}}}",
            r"\frac{D}{t_w} > 1.40 \sqrt{\frac{E k}{F_{yw}}}: \quad C = \frac{1.57}{(D / t_w)^2} \frac{E k}{F_{yw}}",
            r"\text{Unstiffened and end panels: } V_n = C V_p",
            r"\text{Interior, } r_A \le 2.5: \quad V_n = V_p \left[ C + \frac{0.87 (1 - C)}{\sqrt{1 + (d_o / D)^2}} \right]",
            r"\text{Interior, } r_A > 2.5: \quad V_n = V_p \left[ C + \frac{0.87 (1 - C)}{\sqrt{1 + (d_o / D)^2} + d_o / D} \right]",
            r"r_A = \frac{2 D t_w}{\sum A_f}",
        ],
    },
    "mechanical/G-7183": {
        "group": "steel-stability",
        "slug": "g-7183-flange-lateral-bending",
        "featured_case": "G-7183-V1",
        "guidance": (
            "Use this for the outer girder during deck casting, for wind on the bottom flange and for curved girders. Then enter the stress as the lateral stress in mechanical/G-7184, which adds the second-order effect."
        ),
        "formulas_latex": [
            r"F_{l,tot} = F_l + p_v \frac{a}{h}, \quad P_{l,tot} = P_l + P_v \frac{a}{h}",
            r"M_1 = \frac{F_{l,tot} L_b^2}{12}, \quad M_2 = \frac{P_{l,tot} L_b}{8}",
            r"M_w = \frac{W L_b^2}{10}",
            r"M_{LAT} = \frac{M L_b^2}{N R D}",
            r"M_l = M_1 + M_2 + M_w + M_{LAT}",
            r"f_l = \frac{AF \cdot M_l}{S_f} \le 0.6 F_{yf}, \quad S_f = \frac{t_f b_f^2}{6}",
        ],
    },
    "mechanical/G-7184": {
        "group": "steel-stability",
        "slug": "g-7184-girder-compression-flange",
        "featured_case": "G-7184-V1",
        "guidance": (
            "Use this for the top flange during construction and for the bottom flange at the piers. Take the lateral bending stress from mechanical/G-7183 and the factors R_b and R_h from mechanical/G-7185. Keep R_b = 1 during construction."
        ),
        "formulas_latex": [
            r"\lambda_f = \frac{b_{fc}}{2 t_{fc}}, \quad \lambda_{pf} = 0.38 \sqrt{\frac{E}{F_{yc}}}, \quad \lambda_{rf} = 0.56 \sqrt{\frac{E}{F_{yr}}}",
            r"F_{yr} = \min(0.7 F_{yc}, F_{yw}) \ge 0.5 F_{yc}",
            r"\text{FLB: } F_{nc} = R_b R_h F_{yc} \left[ 1 - \left( 1 - \frac{F_{yr}}{R_h F_{yc}} \right) \frac{\lambda_f - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}} \right]",
            r"r_t = \frac{b_{fc}}{\sqrt{12 \left( 1 + \frac{D_c t_w}{3 b_{fc} t_{fc}} \right)}}",
            r"L_p = r_t \sqrt{\frac{E}{F_{yc}}}, \quad L_r = \pi r_t \sqrt{\frac{E}{F_{yr}}}",
            r"C_b = 1.75 - 1.05 \frac{f_1}{f_2} + 0.3 \left( \frac{f_1}{f_2} \right)^2 \le 2.3",
            r"\begin{aligned} &\text{LTB: } F_{nc} = C_b R_b R_h F_{yc} \\ &\quad \times \left[ 1 - \left( 1 - \frac{F_{yr}}{R_h F_{yc}} \right) \frac{L_b - L_p}{L_r - L_p} \right] \end{aligned}",
            r"\begin{aligned} &L_b > L_r: \quad F_{nc} = F_{cr} = \frac{C_b R_b \pi^2 E}{(L_b / r_t)^2}, \\ &\text{all } F_{nc} \le R_b R_h F_{yc} \end{aligned}",
            r"\begin{aligned} &AF = \frac{0.85}{1 - f_{bu} / F_{cr}} \ge 1\ \text{for}\ L_b > L_1, \\ &L_1 = 1.2 L_p \sqrt{\frac{C_b R_b F_{yc}}{f_{bu}}} \end{aligned}",
            r"\begin{aligned} &F_{crw} = \frac{0.9 E k}{(D / t_w)^2} \le R_h F_{yc}\ \text{and}\ \frac{F_{yw}}{0.7}, \\ &k = \frac{9}{(D_c / D)^2} \end{aligned}",
            r"U_1 = \frac{f_{bu} + f_l / 3}{\phi_f F_{nc}}, \quad f_l = AF \cdot f_{l1}",
            r"U_2 = \frac{f_{bu} + f_l}{\phi_f R_h F_{yc}}, \quad U_3 = \frac{f_{bu}}{\phi_f F_{crw}}",
        ],
    },
    "mechanical/G-7185": {
        "group": "steel-plates",
        "slug": "g-7185-hybrid-load-shedding",
        "featured_case": "G-7185-V1",
        "guidance": (
            "Use this before mechanical/G-7184 when the web is of lower strength than the flanges, or slender. For the European rule on hybrid girders use mechanical/G-5404."
        ),
        "formulas_latex": [
            r"R_h = \frac{12 + \beta (3 \rho - \rho^3)}{12 + 2 \beta}",
            r"\beta = \frac{2 D_n t_w}{A_{fn}}, \quad \rho = \frac{F_{yw}}{f_n} \le 1",
            r"R_b = 1 - \frac{a_{wc}}{1200 + 300 a_{wc}} \left( \frac{2 D_c}{t_w} - \lambda_{rw} \right) \le 1",
            r"a_{wc} = \frac{2 D_c t_w}{b_{fc} t_{fc}}, \quad \lambda_{rw} = 5.7 \sqrt{\frac{E}{F_{yc}}}",
        ],
    },
    "mechanical/G-7186": {
        "group": "steel-plates",
        "slug": "g-7186-bridge-transverse-stiffener",
        "featured_case": "G-7186-V1",
        "guidance": (
            "Use this after mechanical/G-7182. Enter the shear, V_cr and V_n of the panel when it uses the tension field. Leave them out for unstiffened strength or end panels."
        ),
        "formulas_latex": [
            r"b_t \ge 50.8\ \text{mm} + \frac{D}{30}\ \text{and}\ \frac{b_f}{4}, \quad t_p \ge \frac{b_t}{16}",
            r"I_{t1} = \min(d_o, D)\, t_w^3 J, \quad J = \frac{2.5}{(d_o / D)^2} - 2 \ge 0.5",
            r"I_{t2} = \frac{D^4 \rho_t^{1.3}}{40} \left( \frac{F_{yw}}{E} \right)^{1.5}",
            r"\rho_t = \frac{F_{yw}}{F_{crs}} \ge 1, \quad F_{crs} = \frac{0.31 E}{(b_t / t_p)^2} \le F_{ys}",
            r"\text{Without tension field: } I_{t,req} = \min(I_{t1}, I_{t2})",
            r"\begin{aligned} &\text{With tension field, } I_{t2} > I_{t1}: \\ &I_{t,req} = I_{t1} + (I_{t2} - I_{t1}) \rho_w, \quad \text{otherwise } I_{t2} \end{aligned}",
            r"\rho_w = \frac{V_u - \phi_v V_{cr}}{\phi_v V_n - \phi_v V_{cr}}",
            r"\text{Single: } I_t = \frac{t_p b_t^3}{3}",
            r"\text{Pair: } I_t = \frac{t_p \left[ (2 b_t + t_w)^3 - t_w^3 \right]}{12}",
        ],
    },
    "mechanical/G-7187": {
        "group": "steel-plates",
        "slug": "g-7187-bridge-bearing-stiffener",
        "featured_case": "G-7187-V1",
        "guidance": (
            "Use this at every bearing of a bridge girder. Start with one pair of plates as wide as the flange allows. Add a second pair when the bearing on the flange governs."
        ),
        "formulas_latex": [
            r"b_t \le 0.48 t_p \sqrt{\frac{E}{F_{ys}}}",
            r"R_{sb} = 1.4 A_{pn} F_{ys}, \quad A_{pn} = 2 n (b_t - c) t_p",
            r"A_s = 2 n b_t t_p + t_w \left[ 18 t_w + (n - 1) s \right]",
            r"I_s = \frac{n t_p (2 b_t + t_w)^3}{12}, \quad r_s = \sqrt{\frac{I_s}{A_s}}, \quad K l = 0.75 D",
            r"P_e = \frac{\pi^2 E A_s}{(K l / r_s)^2}, \quad P_o = F_{ys} A_s",
            r"\begin{aligned} &P_e \ge 0.44 P_o: \quad P_n = 0.658^{P_o / P_e} P_o, \\ &\text{otherwise } P_n = 0.877 P_e \end{aligned}",
            r"R_r = \min(\phi_b R_{sb}, \phi_c P_n)",
        ],
    },
    "mechanical/G-7188": {
        "group": "steel-composite",
        "slug": "g-7188-composite-positive-bending",
        "featured_case": "G-7188-V1",
        "guidance": (
            "Use this at midspan of a composite bridge girder. For a tub girder enter both top flanges together and 2/cos θ webs. In a continuous span also enter the section moduli and the moments before the live load."
        ),
        "formulas_latex": [
            r"\begin{aligned} &P_s = 0.85 f'_c b_{eff} t_s, \quad P_c = F_{yc} b_c t_c, \\ &P_w = F_{yw} n_w D t_w, \quad P_t = F_{yt} b_t t_t \end{aligned}",
            r"D_p\ \text{from equal compression and tension}, \quad M_p = \sum P_i d_i",
            r"\begin{aligned} &D_p \le 0.1 D_t: \quad M_n = M_p, \\ &\text{otherwise } M_n = M_p \left( 1.07 - 0.7 \frac{D_p}{D_t} \right) \end{aligned}",
            r"\begin{aligned} &F_{yt} = \frac{M_{D1}}{S_{NC}} + \frac{M_{D2}}{S_{LT}} + \frac{M_{AD}}{S_{ST}}, \\ &M_y = M_{D1} + M_{D2} + M_{AD} \end{aligned}",
            r"\text{Continuous: } M_n \le 1.3 R_h M_y",
            r"D_p \le 0.42 D_t",
            r"\frac{2 D_{cp}}{t_w} \le 3.76 \sqrt{\frac{E}{F_{yc}}}",
            r"U = \frac{M_u + f_l S_{xt} / 3}{\phi_f M_n}, \quad S_{xt} = \frac{M_y}{F_{yt}}",
        ],
    },
    "mechanical/G-7189": {
        "group": "steel-composite",
        "slug": "g-7189-bridge-shear-studs",
        "featured_case": "G-7189-V1",
        "guidance": (
            "Use this once for each region between the largest positive moment and a support. Fatigue often governs near the supports. Take the shear range from the fatigue truck with its impact and load factor."
        ),
        "formulas_latex": [
            r"Z_r = 5.5 d^2\ \text{(kip, inches)} = 37.92\ \text{MPa} \cdot d^2",
            r"V_{sr} = \sqrt{\left( \frac{V_f Q}{I} \right)^2 + F_{fat}^2}, \quad p_f = \frac{n Z_r}{V_{sr}}",
            r"\begin{aligned} &Q_r = 0.5 \phi_{sc} A_{sc} \sqrt{f'_c E_c} \le \phi_{sc} A_{sc} F_u, \\ &A_{sc} = \frac{\pi d^2}{4} \end{aligned}",
            r"P_p = \min(0.85 f'_c b_s t_s, P_{2p})",
            r"\begin{aligned} &P_n = \min(0.45 f'_c b_s t_s, P_{1n})\ \text{(to pier)}, \\ &P_n = 0\ \text{(to end)} \end{aligned}",
            r"P = \sqrt{(P_p + P_n)^2 + F^2}, \quad N = \frac{P}{Q_r}",
            r"n_r = \left\lceil \frac{N}{n} \right\rceil, \quad p_s = \frac{L}{n_r - 1}",
            r"p = \min(p_f, p_s, 610\ \text{mm}) \ge 6 d",
        ],
    },
    "mechanical/G-7190": {
        "group": "steel-systems",
        "slug": "g-7190-bridge-load-rating",
        "featured_case": "G-7190-V1",
        "guidance": (
            "Use this for an existing bridge. Take the resistances from mechanical/G-7191, mechanical/G-7188 and mechanical/G-7182 with the section as inspected. Rate for the design load first, then for legal loads when the rating factor is below 1."
        ),
        "formulas_latex": [
            r"RF = \frac{C - \gamma_{DC} DC - \gamma_{DW} DW}{\gamma_L (LL + IM)}",
            r"\text{Bending: } C = \varphi_c \varphi_s \phi_f M_n, \quad \varphi_c \varphi_s \ge 0.85",
            r"\text{Shear: } C = \varphi_c \phi_v V_n, \quad \varphi_c \ge 0.85",
            r"\text{Service II: } C = f_R, \quad \gamma_{DC} = \gamma_{DW} = 1",
            r"RT = RF \cdot W",
        ],
    },
    "mechanical/G-7191": {
        "group": "steel-stability",
        "slug": "g-7191-compact-web-bending",
        "featured_case": "G-7191-V1",
        "guidance": (
            "Use this at the pier of a straight bridge when the web is not slender. It gives more than mechanical/G-7184. When the pier section is still too weak, go on with mechanical/G-7192."
        ),
        "formulas_latex": [
            r"\lambda_w = \frac{2 D_c}{t_w} \le \lambda_{rw} = 5.7 \sqrt{\frac{E}{F_{yc}}}",
            r"\lambda_{pw,p} = \frac{\sqrt{E / F_{yc}}}{\left( 0.54 \frac{M_p}{R_h M_y} - 0.09 \right)^2} \le \lambda_{rw} \frac{D_{cp}}{D_c}",
            r"\frac{2 D_{cp}}{t_w} \le \lambda_{pw,p}: \quad R_{pc} = \frac{M_p}{M_{yc}}, \quad R_{pt} = \frac{M_p}{M_{yt}}",
            r"\text{Otherwise } R_p = \left[ 1 - \left( 1 - \frac{R_h M_y}{M_p} \right) \frac{\lambda_w - \lambda_{pw}}{\lambda_{rw} - \lambda_{pw}} \right] \frac{M_p}{M_y}",
            r"\lambda_{pw} = \lambda_{pw,p} \frac{D_c}{D_{cp}} \le \lambda_{rw}",
            r"F_{yr} = \min\left( 0.7 F_{yc},\ R_h F_{yt} \frac{S_{xt}}{S_{xc}},\ F_{yw} \right) \ge 0.5 F_{yc}",
            r"\text{FLB: } M_{nc} = \left[ 1 - (1 - \rho) \frac{\lambda_f - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}} \right] R_{pc} M_{yc}",
            r"\rho = \frac{F_{yr} S_{xc}}{R_{pc} M_{yc}}, \quad \lambda_f = \frac{b_{fc}}{2 t_{fc}}",
            r"\lambda_{pf} = 0.38 \sqrt{\frac{E}{F_{yc}}}, \quad \lambda_{rf} = 0.95 \sqrt{\frac{k_c E}{F_{yr}}}",
            r"k_c = \frac{4}{\sqrt{D / t_w}}, \quad 0.35 \le k_c \le 0.76\ \text{(rolled: 0.76)}",
            r"L_p = r_t \sqrt{\frac{E}{F_{yc}}}, \quad x = \frac{J}{S_{xc} h}, \quad h = D + \frac{t_{fc} + t_{ft}}{2}",
            r"L_r = 1.95 r_t \frac{E}{F_{yr}} \sqrt{x} \sqrt{1 + \sqrt{1 + 6.76 \left( \frac{F_{yr}}{E x} \right)^2}}",
            r"\text{LTB: } M_{nc} = C_b \left[ 1 - (1 - \rho) \frac{L_b - L_p}{L_r - L_p} \right] R_{pc} M_{yc}",
            r"\begin{aligned} &L_b > L_r: \\ &M_{nc} = S_{xc} \frac{C_b \pi^2 E}{(L_b / r_t)^2} \sqrt{1 + 0.078 x \left( \frac{L_b}{r_t} \right)^2} \end{aligned}",
            r"C_b = 1.75 - 1.05 \frac{M_1}{M_2} + 0.3 \left( \frac{M_1}{M_2} \right)^2 \le 2.3",
            r"J = \frac{1}{3} \left[ D t_w^3 + \sum b_f t_f^3 \left( 1 - 0.63 \frac{t_f}{b_f} \right) \right]",
            r"U = \max\left( \frac{M_u + f_l S_{xc} / 3}{\phi_f M_{nc}},\ \frac{M_u}{\phi_f R_{pt} M_{yt}} \right)",
        ],
    },
    "mechanical/G-7192": {
        "group": "steel-composite",
        "slug": "g-7192-pier-moment-redistribution",
        "featured_case": "G-7192-V1",
        "guidance": (
            "Use this when the pier section of a continuous straight girder is a little too weak. Take M_n from mechanical/G-7191. Then add the moved moment to the spans and check them with mechanical/G-7188."
        ),
        "formulas_latex": [
            r"M_{pe} = k_{pe} M_n \le M_n",
            r"\begin{aligned} &k_{pe} = 2.63 - 2.3 c - 0.35 \frac{D}{b_{fc}} + 0.39 c \frac{D}{b_{fc}}, \\ &c = \frac{b_{fc}}{t_{fc}} \sqrt{\frac{F_{yc}}{E}} \end{aligned}",
            r"M_{rd} = M_e + \frac{f_l S_x}{3} - \phi_f M_{pe}, \quad 0 \le M_{rd} \le 0.2 M_e",
            r"\frac{D}{t_w} \le 150, \quad \frac{2 D_c}{t_w} \le 6.8 \sqrt{\frac{E}{F_{yc}}}, \quad D_{cp} \le 0.75 D",
            r"\frac{b_{fc}}{2 t_{fc}} \le 0.38 \sqrt{\frac{E}{F_{yc}}}, \quad b_{fc} \ge \frac{D}{4.25}",
            r"L_b \le \left( 0.1 - 0.06 \frac{M_1}{M_2} \right) \frac{r_t E}{F_{yc}}",
            r"V \le \phi_v V_{cr}",
        ],
    },
    "mechanical/G-7193": {
        "group": "steel-stability",
        "slug": "g-7193-stepped-flange-buckling",
        "featured_case": "G-7193-V1",
        "guidance": (
            "Use this when the bottom flange changes size between the pier and the first brace. For a uniform flange use mechanical/G-7184. Take R_b and R_h of both sections from mechanical/G-7185."
        ),
        "formulas_latex": [
            r"\alpha_2 = \frac{L_2}{L_b}, \quad \beta = \frac{t_{fc2} b_{fc2}^3}{t_{fc1} b_{fc1}^3}",
            r"\begin{aligned} &\frac{\tan[k_1 (1 - \alpha_2)]}{k_1} + \frac{\tan(k_2 \alpha_2)}{k_2} = 0, \\ &k_2 = \pi \sqrt{\chi}, \quad k_1 = \pi \sqrt{\chi \beta} \end{aligned}",
            r"C_b = 1.75 - 1.05 \frac{M_1}{M_2} + 0.3 \left( \frac{M_1}{M_2} \right)^2 \le 2.3",
            r"F_{cr2} = \chi \frac{C_b R_{b2} \pi^2 E}{(L_b / r_{t2})^2}",
            r"\frac{M_s}{M_2} = 1 + \alpha_2 \left( \frac{M_1}{M_2} - 1 \right)",
            r"F_{crs} = F_{cr2} \frac{S_{xc2}}{S_{xcs}} \frac{R_{b1}}{R_{b2}} \frac{M_s}{M_2}",
            r"F_{cr} \ge \pi^2 F_{yc}: \quad F_{nc} = R_b R_h F_{yc}",
            r"\begin{aligned} &F_{yr} \le F_{cr} < \pi^2 F_{yc}: \\ &F_{nc} = \left[ 1 - \left( 1 - \frac{F_{yr}}{R_h F_{yc}} \right) \kappa \right] R_b R_h F_{yc} \end{aligned}",
            r"\kappa = \frac{\pi \sqrt{F_{yc} / F_{cr}} - 1}{\pi \sqrt{F_{yc} / F_{yr}} - 1}",
            r"\begin{aligned} &F_{cr} < F_{yr}: \quad F_{nc} = F_{cr}, \\ &F_{yr} = \min(0.7 F_{yc}, F_{yw}) \ge 0.5 F_{yc} \end{aligned}",
            r"M_{n2} = \min\left( F_{nc2} S_{xc2},\ \frac{F_{ncs} S_{xcs}}{M_s / M_2} \right)",
        ],
    },
    "mechanical/G-7194": {
        "group": "steel-composite",
        "slug": "g-7194-bridge-service-stress",
        "featured_case": "G-7194-V1",
        "guidance": (
            "Use this after the strength check of mechanical/G-7188. It often decides the bottom flange of compact composite sections. Leave out the web stress for positive bending with D/t_w up to 150."
        ),
        "formulas_latex": [
            r"f = \frac{M_{D1}}{S_{NC}} + \frac{M_{D2}}{S_{LT}} + \frac{\gamma_L M_{LL}}{S_{ST}}",
            r"\text{Top flange: } f_t \le 0.95 R_h F_{yt}",
            r"\text{Bottom flange: } f_b + \frac{f_l}{2} \le 0.95 R_h F_{yb}",
            r"\text{Compression flange: } f_c \le F_{crw}",
        ],
    },
    "mechanical/G-7195": {
        "group": "steel-systems",
        "slug": "g-7195-bridge-fatigue-check",
        "featured_case": "G-7195-V1",
        "guidance": (
            "Use this for welds of stiffeners and connection plates, studs and bolted joints in tension. Take the threshold and the constant A from the detail category table. Check infinite life first."
        ),
        "formulas_latex": [
            r"\Delta f = f_{LL,t} + f_{LL,c}",
            r"\text{Fatigue I: } \Delta f_I = 1.5 \Delta f \le \Delta F_{TH}",
            r"\text{Fatigue II: } \Delta f_{II} = 0.75 \Delta f \le \Delta F_n = \left( \frac{A}{N} \right)^{1/3}",
            r"N = 365 \, Y n \, ADTT_{SL}, \quad ADTT_{SL} = p \cdot ADTT",
            r"ADTT_{lim} = \frac{A}{(\Delta F_{TH} / 2)^3 \cdot 365 \, Y n}",
            r"\begin{aligned} &ADTT_{SL} < ADTT_{lim}: \quad U = \min(U_I, U_{II}), \\ &\text{otherwise } U = U_I \end{aligned}",
            r"Y_f = \frac{A}{(0.75 \Delta f)^3 \cdot 365 \, n \, ADTT_{SL}}",
            r"\text{No check is needed for } f_{DC} > 1.5 f_{LL,t}",
        ],
    },
    "mechanical/G-7196": {
        "group": "steel-plates",
        "slug": "g-7196-longitudinal-web-stiffener",
        "featured_case": "G-7196-V1",
        "guidance": (
            "Use this for deep webs with D/t_w above 150. Put the stiffener at 0.4·D_c from the compression flange first. Then take R_b from mechanical/G-7185 and size the transverse stiffeners with mechanical/G-7186."
        ),
        "formulas_latex": [
            r"F_{crw} = \frac{0.9 E k}{(D / t_w)^2} \le \min\left( R_h F_{yc},\ \frac{F_{yw}}{0.7} \right)",
            r"\frac{d_s}{D_c} \ge 0.4: \quad k = \frac{5.17}{(d_s / D)^2} \ge \frac{9}{(D_c / D)^2}",
            r"\frac{d_s}{D_c} < 0.4: \quad k = \frac{11.64}{[(D_c - d_s) / D]^2}",
            r"f_s = f_{bu} \left( 1 - \frac{d_s}{D_c} \right) \le \phi_f R_h F_{ys}",
            r"b_l \le 0.48 t_s \sqrt{\frac{E}{F_{ys}}}",
            r"I_l \ge D t_w^3 \left[ 2.4 \left( \frac{d_o}{D} \right)^2 - 0.13 \right] \beta",
            r"r \ge \frac{0.16 d_o \sqrt{F_{ys} / E}}{\sqrt{1 - 0.6 \frac{F_{yc}}{R_h F_{ys}}}}",
            r"\text{Web strip for } I_l, r: \quad 18 t_w \min\left( \frac{F_{yw}}{F_{ys}},\ 1 \right)",
            r"\text{Straight: } \beta = 1. \quad \text{Curved: } Z = \frac{0.95 d_o^2}{R t_w} \le 10",
            r"\text{Outer side: } \beta = \frac{Z}{6} + 1. \quad \text{Inner side: } \beta = \frac{Z}{12} + 1",
        ],
    },
    "mechanical/G-7197": {
        "group": "steel-joints",
        "slug": "g-7197-bridge-tension-member",
        "featured_case": "G-7197-V1",
        "guidance": (
            "Use this for truss diagonals, cross-frame members and tie plates of bridges. Check fatigue with mechanical/G-7195 as well, because it often decides the size."
        ),
        "formulas_latex": [
            r"\phi_y P_{ny} = 0.95 F_y A_g",
            r"\phi_u P_{nu} = 0.80 F_u A_n R_p U_e",
            r"A_n = A_g - n_h d_e t + \frac{n_z t s^2}{4 g} \le A_g",
            r"U_e = U \ \text{or}\ 1 - \frac{x_e}{l_c}, \quad U_e \ge \frac{A_{con}}{A_g}",
            r"R_p = 0.90 \ \text{for holes punched to full size, otherwise } 1.0",
            r"\frac{L}{r} \le 140 \ \text{(stress reversal)},\ 200 \ \text{(main)},\ 240 \ \text{(bracing)}",
        ],
    },
    "mechanical/G-7198": {
        "group": "steel-joints",
        "slug": "g-7198-eyebar-pin-plate",
        "featured_case": "G-7198-V1",
        "guidance": (
            "Use this for pin-and-hanger details, links and old eyebar trusses. Check the pin itself for bending and shear separately. Pin plates may be counted only when they are fully connected."
        ),
        "formulas_latex": [
            r"\begin{aligned} &\text{Both: } P_{ry} = 0.95 F_y w t_m, \quad P_{rb} = d_p T F_y, \\ &w \le 8 t_m \end{aligned}",
            r"\text{Eyebar: } D \ge 1.35 w, \quad a \ge 0.75 w, \quad r \ge D, \quad T = t_m",
            r"\text{Pin plate: } T = t_m + 2 t_p, \quad c = 1.6\ \text{mm}",
            r"P_{rn} = \frac{0.80 F_u [w - (d_h + c) - 2 (d_{h2} + c)] T}{1.4}",
            r"P_{re} = 0.80 F_u [a - (d_{h2} + c)] T",
            r"T \ge 0.12 \left[ \frac{w}{2} - \frac{d_h + c}{2} - (d_{h2} + c) \right]",
            r"F_y > 485\ \text{MPa: } d_h \le 5 T",
        ],
    },
    "mechanical/G-7199": {
        "group": "steel-columns",
        "slug": "g-7199-bridge-compression-member",
        "featured_case": "G-7199-V1",
        "guidance": (
            "Use this for truss chords, cross-frame members and steel towers. For a box member with bending take M_n from mechanical/G-7609. For a concrete-filled tube use mechanical/G-7608."
        ),
        "formulas_latex": [
            r"\begin{aligned} &P_e \ge 0.44 P_o: \quad P_n = 0.658^{P_o / P_e} P_o, \\ &\text{otherwise } P_n = 0.877 P_e \end{aligned}",
            r"P_o = Q_a F_y A_g, \quad Q_a = 1 - \frac{\sum n (b - b_e) t}{A_g}",
            r"\begin{aligned} &\text{Box: } b_e = 1.92 t \sqrt{\frac{E}{F_y}} \left( 1 - \frac{0.38}{b / t} \sqrt{\frac{E}{F_y}} \right), \\ &\frac{b}{t} \ge 1.40 \sqrt{\frac{E}{F_y}} \end{aligned}",
            r"\begin{aligned} &\text{Other: } b_e = 1.92 t \sqrt{\frac{E}{F_y}} \left( 1 - \frac{0.34}{b / t} \sqrt{\frac{E}{F_y}} \right), \\ &\frac{b}{t} \ge 1.49 \sqrt{\frac{E}{F_y}} \end{aligned}",
            r"\text{Plates held on one edge: } \frac{b}{t} \le 0.64 \sqrt{\frac{k_c E}{F_y}}",
            r"P_{ex} = \frac{\pi^2 E A_g}{\lambda_x^2}, \quad P_{ey} = \frac{\pi^2 E A_g}{\lambda_y^2}",
            r"\begin{aligned} &\text{Built-up: } \lambda_y^2 = \left( \frac{K L_y}{r_y} \right)^2 + \frac{0.82 \alpha^2}{1 + \alpha^2} \left( \frac{a}{r_{ib}} \right)^2, \\ &\alpha = \frac{h}{2 r_{ib}} \end{aligned}",
            r"\begin{aligned} &P_{ez} = \frac{1}{r_o^2} \left[ \frac{\pi^2 E C_w}{(K L_z)^2} + G J \right], \\ &r_o^2 = y_o^2 + \frac{I_x + I_y}{A_g} \end{aligned}",
            r"P_{eTF} = \frac{P_{ey} + P_{ez}}{2 H} \left[ 1 - \sqrt{1 - \frac{4 P_{ey} P_{ez} H}{(P_{ey} + P_{ez})^2}} \right]",
            r"H = 1 - \frac{y_o^2}{r_o^2}, \quad P_{eTF} = P_{ez} \ \text{for } y_o = 0",
            r"\frac{P_u}{\phi_c P_n} < 0.2: \quad U = \frac{P_u}{2 \phi_c P_n} + m_x + m_y",
            r"\text{Otherwise } U = \frac{P_u}{\phi_c P_n} + \frac{8}{9} (m_x + m_y)",
        ],
    },
    "mechanical/G-7608": {
        "group": "steel-composite",
        "slug": "g-7608-bridge-composite-column",
        "featured_case": "G-7608-V1",
        "guidance": (
            "Use this for composite piers and arch ribs in axial compression under AASHTO. For buildings use the AISC calculations of composite columns instead."
        ),
        "formulas_latex": [
            r"F_{my} = F_y + c_1 F_{yrs} \frac{A_{rs}}{A_s} + c_2 f'_c \frac{A_c}{A_s}",
            r"E_m = E + c_3 E_c \frac{A_c}{A_s}, \quad r_m = \max(r_s,\ 0.3 B_c)",
            r"\text{Encased: } c_1 = 0.7, \quad c_2 = 0.6, \quad c_3 = 0.2",
            r"\text{Filled: } c_1 = 1.0, \quad c_2 = 0.85, \quad c_3 = 0.4",
            r"P_o = F_{my} A_s, \quad P_e = \frac{\pi^2 E_m A_s}{(K L / r_m)^2}",
            r"\begin{aligned} &P_e \ge 0.44 P_o: \quad P_n = 0.658^{P_o / P_e} P_o, \\ &\text{otherwise } P_n = 0.877 P_e \end{aligned}",
            r"A_s \ge 0.04 (A_s + A_c)",
            r"\text{Filled: } \frac{b}{t} \le 1.7 \sqrt{\frac{E}{F_y}}, \quad \frac{D}{t} \le 2.8 \sqrt{\frac{E}{F_y}}",
        ],
    },
    "mechanical/G-7609": {
        "group": "steel-beams",
        "slug": "g-7609-box-member-bending",
        "featured_case": "G-7609-V1",
        "guidance": (
            "Use this for box chords, arch ribs and tie girders. Take the axial part from mechanical/G-7199 and add the two there with the moment ratio."
        ),
        "formulas_latex": [
            r"M_n = M_{yc} (1 - \delta), \quad M_{yc} = F_y S_x",
            r"\delta = \frac{0.064 M_{yc} L_b}{A_o E} \sqrt{\frac{\sum (b / t)}{I_y}}",
            r"\begin{aligned} &A_o = (b + t_w)(D + t_f), \quad \sum \frac{b}{t} = 2 \left( \frac{b}{t_f} + \frac{D}{t_w} \right), \\ &J = \frac{4 A_o^2}{\sum (b / t)} \end{aligned}",
            r"\frac{D}{t_w} \le 1.25 \sqrt{\frac{E}{f_a}}",
            r"\frac{b}{t_f} \le 1.06 \sqrt{\frac{E}{f_a + f_b}}",
            r"\frac{b_o}{t_f} \le 0.41 \sqrt{\frac{E}{f_a + f_b}} \le 12",
        ],
    },
    "mechanical/G-7610": {
        "group": "steel-stability",
        "slug": "g-7610-nonprismatic-member",
        "featured_case": "G-7610-V1",
        "guidance": (
            "Use this for tapered or stepped members when a program gives the elastic buckling load factors. Give one row for each section where the stress may be largest. For one flange step between braces use mechanical/G-7193."
        ),
        "formulas_latex": [
            r"\rho_o = \max_i \frac{P_u}{Q F_y A_g}, \quad \rho_b = \max_i \frac{M_u}{S_{xc} F_y}",
            r"\kappa_a = \rho_o \gamma_e, \quad \kappa_b = \rho_b \gamma_{eLTB}",
            r"\kappa_a \ge 0.44: \quad U_P = \frac{\rho_o}{\phi_c \cdot 0.658^{1 / \kappa_a}}",
            r"\kappa_a < 0.44: \quad U_P = \frac{1}{0.877 \gamma_e \phi_c}",
            r"\kappa_b \ge \pi^2: \quad \nu = R_b R_h",
            r"\begin{aligned} &\kappa_r < \kappa_b < \pi^2: \\ &\nu = \left[ 1 - \left( 1 - \frac{\kappa_r}{R_h} \right) \frac{\pi / \sqrt{\kappa_b} - 1}{\pi / \sqrt{\kappa_r} - 1} \right] R_b R_h \end{aligned}",
            r"\kappa_b \le \kappa_r: \quad \nu = R_b \kappa_b, \quad \kappa_r = \min\left( 0.7,\ \frac{F_{yw}}{F_y} \right) \ge 0.5",
            r"U_M = \frac{\rho_b}{\phi_f \nu}",
            r"\begin{aligned} &U_P < 0.2: \quad U = \frac{U_P}{2} + U_M, \\ &\text{otherwise } U = U_P + \frac{8}{9} U_M \end{aligned}",
        ],
    },
    "mechanical/G-7611": {
        "group": "steel-systems",
        "slug": "g-7611-live-load-distribution",
        "featured_case": "G-7611-V1",
        "guidance": (
            "Use this first for a straight steel girder bridge. Multiply the moment and shear of one lane from mechanical/G-7613 by these factors. Use the fatigue factors for mechanical/G-7195."
        ),
        "formulas_latex": [
            r"S, L, d_e \ \text{in ft}, \quad t_s \ \text{in inches}, \quad K_g \ \text{in in}^4",
            r"k_s = \left( \frac{K_g}{12 L t_s^3} \right)^{0.1}, \quad K_g = n (I + A e_g^2)",
            r"g_1 = 0.06 + \left( \frac{S}{14} \right)^{0.4} \left( \frac{S}{L} \right)^{0.3} k_s",
            r"g_2 = 0.075 + \left( \frac{S}{9.5} \right)^{0.6} \left( \frac{S}{L} \right)^{0.2} k_s",
            r"g_{m,int} = \max(g_1,\ g_2)",
            r"g_{v,int} = \max\left[ 0.36 + \frac{S}{25},\ 0.2 + \frac{S}{12} - \left( \frac{S}{35} \right)^2 \right]",
            r"e_m = 0.77 + \frac{d_e}{9.1}, \quad e_v = 0.6 + \frac{d_e}{10}",
            r"R_1 = 0.5 \frac{S + d_e - 2}{S} + 0.5 \frac{S + d_e - 8}{S}, \quad \text{terms} \ge 0",
            r"R_s = \max_N\ m \left( \frac{N}{N_b} + \frac{X_{ext} \sum e}{\sum x^2} \right)",
            r"g_{m,ext} = \max(1.2 R_1,\ e_m g_2,\ R_s)",
            r"g_{v,ext} = \max(1.2 R_1,\ e_v g_{v2},\ R_s)",
            r"m = 1.2,\ 1.0,\ 0.85 \ \text{for 1, 2, 3 lanes}",
            r"\text{Fatigue: one lane, without } m. \quad DF = \frac{m N_L}{N_b}",
        ],
    },
    "mechanical/G-7612": {
        "group": "steel-systems",
        "slug": "g-7612-tub-girder-distribution",
        "featured_case": "G-7612-V1",
        "guidance": (
            "Use this for straight bridges with two or more steel tubs. Take the lane moment and shear from mechanical/G-7613. For I-girders use mechanical/G-7611."
        ),
        "formulas_latex": [
            r"g = 0.05 + 0.85 \frac{N_L}{N_b} + \frac{0.425}{N_L}",
            r"0.5 \le \frac{N_L}{N_b} \le 1.5",
            r"\text{One lane: } g_1 = 0.05 + \frac{0.85}{N_b} + 0.425",
            r"M = g M_1, \quad V = g V_1",
            r"V_i = \frac{V}{2 \cos\theta}, \quad \tan\theta = s_w",
        ],
    },
    "mechanical/G-7613": {
        "group": "steel-systems",
        "slug": "g-7613-hl93-simple-span",
        "featured_case": "G-7613-V1",
        "guidance": (
            "Use this for the live load of one lane on a simple span. Then multiply by the distribution factors of mechanical/G-7611 and by the load factor of the limit state."
        ),
        "formulas_latex": [
            r"\text{Truck: } 35.6,\ 142.3,\ 142.3\ \text{kN, axles } 4.27\ \text{m apart}",
            r"\text{Tandem: } 2 \times 111.2\ \text{kN, axles } 1.22\ \text{m apart}",
            r"\text{Lane load: } w = 9.34\ \text{kN/m}",
            r"M = \max\left[ (1 + IM) M_{axles} + \frac{w x (L - x)}{2} \right]",
            r"M_{axles}(x) = \sum \frac{P_i \min(x_i, x) \left[ L - \max(x_i, x) \right]}{L}",
            r"V = \max\left[ (1 + IM) \sum \frac{P_i (L - x_i)}{L} + \frac{w (L - x)^2}{2 L} \right]",
            r"\text{Fatigue truck: rear axles } 9.14\ \text{m apart, no lane load, } IM = 0.15",
            r"M_g = g_m M, \quad V_g = g_v V",
        ],
    },
    "mechanical/G-7614": {
        "group": "steel-systems",
        "slug": "g-7614-construction-wind-girders",
        "featured_case": "G-7614-V1",
        "guidance": (
            "Use this for the time between erection and casting of the deck. When the deflection is too large, add a braced panel near the piers and use the end condition propped or fixed."
        ),
        "formulas_latex": [
            r"W = \gamma_W P_D h_{exp}",
            r"\begin{aligned} &\text{Simple: } M_s = \frac{W L_e^2}{8}, \quad V_e = \frac{W L_e}{2}, \\ &\delta = \frac{5 W L_e^4}{384 E \sum I} \end{aligned}",
            r"\text{Propped: } M_s = \frac{9 W L_e^2}{128}, \quad M_e = \frac{W L_e^2}{8}, \quad V_e = \frac{5 W L_e}{8}",
            r"\text{Propped: } \delta = \frac{W L_e^4}{185 E \sum I}",
            r"\begin{aligned} &\text{Fixed: } M_s = \frac{W L_e^2}{24}, \quad M_e = \frac{W L_e^2}{12}, \\ &V_e = \frac{W L_e}{2}, \quad \delta = \frac{W L_e^4}{384 E \sum I} \end{aligned}",
            r"\sum I = N_g (I_t + I_b), \quad I = \frac{t b^3}{12}",
            r"M_t = M_s \frac{I_t}{\sum I}, \quad M_b = M_s \frac{I_b}{\sum I}",
            r"f_l = \frac{6 M}{t b^2} \le 0.6 F_{yf}",
            r"P_d = \frac{V_e \sqrt{s_p^2 + S^2}}{S}",
        ],
    },
    "mechanical/G-7615": {
        "group": "steel-systems",
        "slug": "g-7615-v-load-curved-girders",
        "featured_case": "G-7615-V1",
        "guidance": (
            "Use this for a first design of a curved bridge or as a check of a grid model. Then check the outer girder with mechanical/G-7616 and the flanges with mechanical/G-7183."
        ),
        "formulas_latex": [
            r"d = \frac{L}{n_p}, \quad x_o = \frac{(N_g - 1) S}{2}",
            r"\begin{aligned} &V = \frac{\sum M_p \, d}{R} \cdot \frac{x_o}{\sum x^2} = \frac{\sum M_p \, d}{R C D}, \\ &D = (N_g - 1) S \end{aligned}",
            r"\text{At the cross-frame at } z L: \quad 4 V z (1 - z)",
            r"M_V = V L \sum 2 z (1 - z) \min(z,\ 1 - z), \quad z = \frac{i}{n_p}",
            r"M_{out} = M_{p,out} + M_V, \quad M_{in} = M_{p,in} - M_V",
            r"M_{lat} = \frac{M_{out} d^2}{N (R + x_o) h}",
            r"f_l = \frac{6 M_{lat}}{t_f b_f^2}",
            r"\frac{L_b}{R} \le 0.1",
        ],
    },
    "mechanical/G-7616": {
        "group": "steel-composite",
        "slug": "g-7616-noncompact-composite-section",
        "featured_case": "G-7616-V1",
        "guidance": (
            "Use this for curved girders and for sections that miss a limit of the compact class. Take the moments of a curved bridge from mechanical/G-7615. For the Service II check use mechanical/G-7194."
        ),
        "formulas_latex": [
            r"f_{bu} = \frac{M_{D1}}{S_{NC}} + \frac{M_{D2}}{S_{LT}} + \frac{M_{LL}}{S_{ST}}",
            r"\text{Top flange: } f_{bu,t} \le \phi_f F_{nc}, \quad F_{nc} = R_b R_h F_{yc}",
            r"\text{Bottom flange: } f_{bu,b} + \frac{f_l}{3} \le \phi_f F_{nt}, \quad F_{nt} = R_h F_{yt}",
            r"f_l \le 0.6 F_{yt}",
            r"D_p \le 0.42 D_t",
            r"f_c \le 0.6 f'_c",
        ],
    },
    "mechanical/G-7617": {
        "group": "steel-systems",
        "slug": "g-7617-bridge-centrifugal-force",
        "featured_case": "G-7617-V1",
        "guidance": (
            "Use this for bridges in a curve. Put the wheel factors into the grid model, or use the outer factor in the lever rule. The moments from curvature itself come from mechanical/G-7615."
        ),
        "formulas_latex": [
            r"C = \frac{f v^2}{g R}, \quad f = \frac{4}{3}, \quad \text{for fatigue } f = 1",
            r"F_o = 2 \left( 0.5 - \frac{h}{s} e + \frac{C h}{s} \right)",
            r"F_i = 2 - F_o",
            r"CF = C W",
        ],
    },
    "mechanical/G-7618": {
        "group": "steel-plates",
        "slug": "g-7618-tub-pier-diaphragm",
        "featured_case": "G-7618-V1",
        "guidance": (
            "Use this at the piers and abutments of tub girders. Take the shear buckling ratio from mechanical/G-7182 and check the bearing stiffeners with mechanical/G-7187."
        ),
        "formulas_latex": [
            r"q_i = \frac{T_i}{2 A_{oi}}, \quad i = 1 \ \text{(steel tub)},\ 2 \ \text{(composite)}",
            r"V_b = \sum (V_i - q_i D)",
            r"f_v = \frac{\sum q_i}{t_w} + \frac{V_b}{D t_w}",
            r"M_d = V_b a, \quad \sigma_y = \frac{M_d c}{I}",
            r"\sigma_1, \sigma_2 = \frac{\sigma_y}{2} \pm \sqrt{\left( \frac{\sigma_y}{2} \right)^2 + f_v^2}",
            r"\begin{aligned} \sigma_c &= \sqrt{\sigma_1^2 - \sigma_1 \sigma_2 + \sigma_2^2} \\ &= \sqrt{\sigma_y^2 + 3 f_v^2} \le F_y \end{aligned}",
            r"V_b \le \phi_v V_n = \phi_v C \cdot 0.58 F_y D t_w",
        ],
    },
    "mechanical/G-7619": {
        "group": "steel-systems",
        "slug": "g-7619-bridge-wind-pressure",
        "featured_case": "G-7619-V1",
        "guidance": (
            "Use this for the wind on the finished bridge under the 2014 rules. For the bare steel before the deck is cast, put the pressure into mechanical/G-7614."
        ),
        "formulas_latex": [
            r"\begin{aligned} &Z > 9.14\ \text{m: } V_{DZ} = 2.5 V_o \frac{V_{30}}{V_B} \ln \frac{Z}{Z_o}, \\ &\text{otherwise } V_{DZ} = V_{30} \end{aligned}",
            r"V_B = 160.9\ \text{km/h (100 mph)}",
            r"P_D = P_B \left( \frac{V_{DZ}}{V_B} \right)^2",
            r"WS = P_D h_{exp} \ge 4.38\ \text{kN/m (0.3 kip/ft)}",
            r"WL = 1.46\ \text{kN/m (0.1 kip/ft)}",
            r"WS_v = 0.958\ \text{kPa} \cdot w \ \text{(0.020 kip/ft}^2\text{)}",
        ],
    },
    "mechanical/G-7620": {
        "group": "steel-plates",
        "slug": "g-7620-tub-girder-distortion",
        "featured_case": "G-7620-V1",
        "guidance": (
            "Run it once without the chart factors to get β·L_b and q, read C_t and C_w from the charts, then run it again. The stress from pure torsion comes from mechanical/G-5405."
        ),
        "formulas_latex": [
            r"D_a = \frac{E_c t_a^3}{12 (1 - 0.2^2)}, \quad D_b = \frac{E t_b^3}{12 (1 - 0.3^2)}",
            r"D_c = \frac{E I_s}{d}, \quad \text{or } \frac{E t_w^3}{12 (1 - 0.3^2)} \text{ without stiffeners}",
            r"d_o = \frac{d \tanh (5.6 d / c)}{5.6 (d / c)(1 - 0.3^2)}",
            r"v = \frac{\dfrac{(2a + b) a b c}{D_c} + \dfrac{b a^3}{D_a}}{(a + b) \left[ \dfrac{a^3}{D_a} + \dfrac{2c (a^2 + a b + b^2)}{D_c} + \dfrac{b^3}{D_b} \right]}",
            r"\begin{aligned} \delta_1 = \frac{a b}{24 (a + b)} \Big\{ &\frac{c}{D_c} \left[ \frac{2 a b}{a + b} - v (2a + b) \right] \\ &+ \frac{a^2}{D_a} \left[ \frac{b}{a + b} - v \right] \Big\} \end{aligned}",
            r"\beta = \left( \frac{1}{E I \delta_1} \right)^{1/4}",
            r"\delta_b = \frac{2 (1 + a/b)}{\sqrt{1 + \left( \frac{a + b}{2h} \right)^2}} \, \delta_1",
            r"q = \frac{E A_b \delta_b^2}{L_d L_b \delta_1}",
            r"F_{db} = \frac{b v}{2S}, \quad F_{dt} = \frac{a}{2S} \left( \frac{b}{a + b} - v \right)",
            r"\sigma_t = C_t \max(F_{db}, F_{dt}) \, \beta \, \frac{T_r}{2a}",
            r"\sigma_{dw} = \frac{C_w y}{I \beta a} \, T_r",
        ],
    },
    "mechanical/G-7621": {
        "group": "steel-systems",
        "slug": "g-7621-curved-single-girder",
        "featured_case": "G-7621-V1",
        "guidance": (
            "Use this for a ramp or an erection stage with one box or tub girder in a curve. For several I-girders use mechanical/G-7615."
        ),
        "formulas_latex": [
            r"\alpha = \frac{L}{2R}, \quad m = q e_q, \quad T_0 = P e_P",
            r"M_{max} = (q R^2 + m R) \left( \frac{1}{\cos \alpha} - 1 \right) + \frac{(P R + T_0) \tan \alpha}{2}",
            r"\begin{aligned} T_{end} = \ &(q R^2 + m R) \tan \alpha - q R^2 \alpha \\ &+ \frac{P R + T_0}{2 \cos \alpha} - \frac{P R}{2} \end{aligned}",
            r"R_v = \frac{q L + P}{2}",
            r"R_o = \frac{R_v}{2} + \frac{T_{end}}{s}, \quad R_i = \frac{R_v}{2} - \frac{T_{end}}{s}",
            r"M_0 = \frac{q L^2}{8} + \frac{P L}{4}",
            r"T_{MR} = \frac{q L^3}{24 R} + \frac{P L^2}{16 R} + \frac{m L + T_0}{2}",
        ],
    },
    "mechanical/G-7622": {
        "group": "steel-systems",
        "slug": "g-7622-bridge-live-load-deflection",
        "featured_case": "G-7622-V1",
        "guidance": (
            "Use this for the optional deflection check of a finished bridge. The inertia is that of the short-term composite cross-section, shared by all girders."
        ),
        "formulas_latex": [
            r"DF = \frac{m N_L}{N_b}, \quad m = 1.2,\ 1.0,\ 0.85,\ 0.65 \ \text{for 1, 2, 3, more lanes}",
            r"\Delta_1 = DF (1 + IM) \sum \frac{P_i a_i (3 L^2 - 4 a_i^2)}{48 E I}, \ \text{largest for any truck position}",
            r"a_i = \text{distance from axle } i \text{ to the nearer support}",
            r"\Delta_2 = DF \, \frac{5 w L^4}{384 E I} + 0.25 \Delta_1",
            r"\Delta = \max(\Delta_1, \Delta_2) \le \Delta_{lim} = \frac{L}{800}",
        ],
    },
    "mechanical/G-7623": {
        "group": "steel-composite",
        "slug": "g-7623-curved-deck-radial-force",
        "featured_case": "G-7623-V1",
        "guidance": (
            "Use this for curved girders before the stud design. Put the results into mechanical/G-7189 as radial_range and radial_force."
        ),
        "formulas_latex": [
            r"F_{fat1} = \frac{A_{bot} \Delta\sigma \, l}{w R}, \quad F_{fat2} = \frac{F_{rc}}{w}",
            r"F_{fat} = \max(F_{fat1}, F_{fat2})",
            r"P_p = \min(0.85 f'_c b_s t_s, P_{2p}), \quad F_p = \frac{P_p L_p}{R}",
            r"P_e = \sqrt{P_p^2 + F_p^2}",
            r"P_n = \min(0.45 f'_c b_s t_s, P_{1n}), \quad P_T = P_p + P_n",
            r"F_T = \frac{P_T L_n}{R}, \quad P_i = \sqrt{P_T^2 + F_T^2}",
        ],
    },
    "mechanical/G-7624": {
        "group": "steel-joints",
        "slug": "g-7624-bridge-truss-gusset-plate",
        "featured_case": "G-7624-V1",
        "guidance": (
            "Run it once for each member of the joint. Where the chord is spliced inside the gusset, add mechanical/G-7625. For existing bridges see mechanical/G-7626."
        ),
        "formulas_latex": [
            r"w = g + 2 L_c \tan 30^\circ, \quad A_g = n_p w t_g",
            r"P_e = \frac{3.29 E A_g}{(L_{mid} / t_g)^2}, \quad P_o = F_y A_g",
            r"\begin{aligned} &P_e \ge 0.44 P_o\text{: } P_{cg} = \varphi_{cg} \, 0.658^{P_o / P_e} P_o, \\ &\text{otherwise } P_{cg} = \varphi_{cg} \cdot 0.877 P_e \end{aligned}",
            r"P_v = \frac{\varphi_{vy} \cdot 0.58 F_y n_p L_{v1} t_g \cdot 0.88}{\cos \theta}",
            r"P_y = \varphi_y F_y A_g",
            r"\begin{aligned} P_{u,r} &= \varphi_u F_u R_p \min(A_n, 0.85 A_g), \\ R_p &= 0.9 \text{ punched}, \ 1.0 \text{ drilled} \end{aligned}",
            r"\begin{aligned} P_{bs} = \varphi_{bs} n_p \min[ &R_p (0.58 F_u A_{vn} + F_u A_{tn}), \\ &0.58 F_y A_{vg} + F_u A_{tn} ] \end{aligned}",
            r"V_r = \min(\varphi_{vy} \cdot 0.58 F_y A_v \cdot 0.88, \ \varphi_{vu} \cdot 0.58 R_p F_u A_{vn2})",
            r"L_{e,max} = 2.06 t_g \sqrt{E / F_y}",
        ],
    },
    "mechanical/G-7625": {
        "group": "steel-joints",
        "slug": "g-7625-gusset-chord-splice",
        "featured_case": "G-7625-V1",
        "guidance": (
            "Use this where two chord members end inside the gusset, so that gusset and splice plates carry the chord force. The rest of the gusset is checked with mechanical/G-7624."
        ),
        "formulas_latex": [
            r"P_g = \varphi_{cs} F_y \frac{A_g S_g}{S_g + e_p A_g}",
            r"P_n = \varphi_{cs} F_u \frac{A_n S_n}{S_n + e_p A_n}",
            r"\text{Compression: } P_r = P_g, \quad \lambda = \frac{0.5 L_s \sqrt{12}}{t_g} < 12",
            r"\text{Tension: } P_r = \min(P_g, P_n)",
        ],
    },
    "mechanical/G-7626": {
        "group": "steel-joints",
        "slug": "g-7626-gusset-plate-load-rating",
        "featured_case": "G-7626-V1",
        "guidance": (
            "Use this for old riveted or bolted truss bridges. Run it for each member of the joint, then rate the shear planes with mechanical/G-7627. The smallest factor governs."
        ),
        "formulas_latex": [
            r"\begin{aligned} R_v &= \varphi F \frac{\pi d^2}{4}, \quad \varphi F = 18, 21, 27 \text{ or } 32 \text{ ksi}, \\ &\text{times } 0.8 \text{ for } L_c > 50 \text{ in} \end{aligned}",
            r"R_b = 0.8 \min(1.2 L_{ct}, 2.4 d) \, t F_u",
            r"R_f = N \min(R_v, R_b)",
            r"w = g + 2 L_c \tan 30^\circ, \quad A_g = w t",
            r"R_y = 0.95 F_y A_g, \quad R_u = 0.8 F_u A_n",
            r"R_{bs} = 0.8 (0.58 F_y A_{vg} + F_u A_{tn}) \ \text{for } A_{tn} \ge 0.58 A_{vn}",
            r"R_{bs} = 0.8 (0.58 F_u A_{vn} + F_y A_{tg}) \ \text{otherwise}",
            r"\begin{aligned} \lambda &= \frac{12 F_y}{E} \left[ \frac{K (L_1 + L_2 + L_3)}{3 \pi t} \right]^2 \le 2.25, \\ R_c &= 0.9 \cdot 0.66^{\lambda} F_y A_g \end{aligned}",
            r"RF_i = \frac{\varphi_c \varphi_s R - 1.25 DC - 1.5 DW}{1.75 LL}",
            r"RF_o = \frac{\varphi_c \varphi_s R - 1.25 DC - 1.5 DW}{1.35 LL}",
        ],
    },
    "mechanical/G-7627": {
        "group": "steel-joints",
        "slug": "g-7627-gusset-shear-rating",
        "featured_case": "G-7627-V1",
        "guidance": (
            "Use this together with mechanical/G-7626. For the horizontal plane above the chord add the horizontal parts of both diagonals."
        ),
        "formulas_latex": [
            r"V_y = 0.95 \cdot 0.58 F_y L_v t \Omega",
            r"V_u = 0.8 \cdot 0.58 F_u (L_v - n_h d_h) t",
            r"V_r = \min(V_y, V_u)",
            r"RF_i = \frac{\varphi_c \varphi_s V_r - 1.25 DC - 1.5 DW}{1.75 LL}",
            r"RF_o = \frac{\varphi_c \varphi_s V_r - 1.25 DC - 1.5 DW}{1.35 LL}",
        ],
    },
    "mechanical/G-7628": {
        "group": "steel-joints",
        "slug": "g-7628-elastomeric-bridge-bearing",
        "featured_case": "G-7628-V1",
        "guidance": (
            "Use this for the usual rubber bearing under a beam. Enter the strains if you have the chart. For larger loads or rotations see mechanical/G-7629."
        ),
        "formulas_latex": [
            r"\begin{aligned} S &= \frac{L W}{2 h_{ri} (L + W)}, \quad \frac{S^2}{n} < 22, \\ n &= n_i + 1 \text{ for } h_{rc} \ge h_{ri}/2, \text{ else } n_i \end{aligned}",
            r"\begin{aligned} \sigma_s &= \frac{P_s}{L W} \le \sigma_{lim} = \min(1.25 G S, 8.62\ \text{MPa}), \\ &\text{times 1.1 without shear} \end{aligned}",
            r"h_{rt} = n_i h_{ri} + 2 h_{rc} \ge 2 \Delta_s",
            r"h = h_{rt} + (n_i + 1) h_s \le \frac{\min(L, W)}{3}",
            r"h_{req} = \max \left( \frac{3 h_{ri} \sigma_s}{F_y}, \frac{2 h_{ri} \sigma_L}{\Delta F_{TH}}, 1.59\ \text{mm} \right), \ \sigma_L = \frac{P_L}{L W}",
            r"\varepsilon_d + \varepsilon_L \le 0.09",
            r"\delta_L = \varepsilon_L h_{rt}, \quad \delta_{lt} = (1 + \alpha_{cr}) \varepsilon_d h_{rt}",
            r"H = \frac{G L W \Delta_s}{h_{rt}}",
        ],
    },
    "mechanical/G-7629": {
        "group": "steel-joints",
        "slug": "g-7629-pot-bearing",
        "featured_case": "G-7629-V1",
        "guidance": (
            "Start with the pot diameter at the pressure limit, round it up and read the smallest dimensions. The sliding surface and the guides are separate checks."
        ),
        "formulas_latex": [
            r"\sigma_s = \frac{4 P_s}{\pi D_p^2} \le 24.1\ \text{MPa (3.5 ksi)}",
            r"h_r = 3.33 D_p \theta_u",
            r"t_w = \max \left( \frac{D_p \sigma_s}{1.25 F_y}, 19.05\ \text{mm}, \sqrt{\frac{25 H_u \theta_u}{F_y}} \right)",
            r"\text{Concrete: } t_b = \max \left( \sqrt{\frac{25 H_u \theta_u}{F_y}}, 0.06 D_p, 19.05\ \text{mm} \right)",
            r"\text{Steel: } t_b = \max \left( \sqrt{\frac{25 H_u \theta_u}{F_y}}, 0.04 D_p, 12.7\ \text{mm} \right)",
            r"t_p = 0.06 D_p",
            r"h_w = \max \left( \frac{1.5 H_u}{D_p F_y}, 3.175\ \text{mm}, 0.03 D_p \right)",
            r"c = \max \left[ \theta_u \left( h_w - \frac{D_p \theta_u}{2} \right), 0.508\ \text{mm} \right]",
            r"b_r = \max(0.02 D_p, 6.35\ \text{mm}), \quad d_r = \max(0.0175 D_p, 3.97\ \text{mm})",
            r"P_r = 0.7 \cdot 0.85 f'_c A_1 m",
        ],
    },
    "mechanical/G-7630": {
        "group": "steel-joints",
        "slug": "g-7630-curved-sliding-bearing",
        "featured_case": "G-7630-V1",
        "guidance": (
            "Use this for spherical and cylindrical bearings with PTFE. If the horizontal ratio is above 1, take the horizontal load with an outer restraint."
        ),
        "formulas_latex": [
            r"\text{Spherical: } P_r = \frac{\pi L^2}{4} \sigma_{ss}",
            r"\text{Cylindrical: } P_r = L W \sigma_{ss}",
            r"\begin{aligned} \psi &= \arcsin \frac{L}{2R}, \quad \beta = \arctan \frac{H_s}{P_D}, \\ \gamma &= \psi - \beta - \theta_u \end{aligned}",
            r"\text{Spherical: } H_r = \pi R^2 \sigma_{ss} \sin^2 \gamma \sin \beta",
            r"\text{Cylindrical: } H_r = 2 R W \sigma_{ss} \sin \gamma \sin \beta",
        ],
    },
    "mechanical/G-7631": {
        "group": "steel-joints",
        "slug": "g-7631-rocker-roller-bearing",
        "featured_case": "G-7631-V1",
        "guidance": (
            "Use this for old bridges with steel rockers or rollers, and for new line rockers. The service load is compared, without load factors."
        ),
        "formulas_latex": [
            r"\begin{aligned} D_{eq} &= \frac{D_1}{1 - D_1 / D_2}, \\ &\text{flat: } D_{eq} = D_1, \ \text{convex: } D_2 \text{ negative} \end{aligned}",
            r"\text{Cylindrical: } P_r = 8 W D_{eq} \frac{F_y^2}{E}",
            r"\text{Spherical: } P_r = 40 D_{eq}^2 \frac{F_y^3}{E^2}",
        ],
    },
    "mechanical/G-7632": {
        "group": "steel-joints",
        "slug": "g-7632-disc-bearing",
        "featured_case": "G-7632-V1",
        "guidance": (
            "Start with the diameter at the pressure limit and round it up. Take the deflections from the maker. The anchor rods are in mechanical/G-7633."
        ),
        "formulas_latex": [
            r"\sigma_s = \frac{4 P_s}{\pi (D_d^2 - d_o^2)} \le 34.5\ \text{MPa (5.0 ksi)}",
            r"\text{On steel: } t_{PL} = 0.045 D_d",
            r"\text{On concrete: } t_{PL} = 0.06 D_d",
            r"h_{ring} = 0.03 D_d",
            r"H = \max(H_u, H_{EQ}, 0.15 P_s)",
            r"\delta_i \le 0.10 t_d, \quad \delta_{cr} \le 0.08 t_d",
        ],
    },
    "mechanical/G-7633": {
        "group": "steel-joints",
        "slug": "g-7633-bearing-anchor-rods",
        "featured_case": "G-7633-V1",
        "guidance": (
            "Use this once the bearing is chosen. Enter the largest factored horizontal load. Uplift and concrete breakout need their own check."
        ),
        "formulas_latex": [
            r"H = \max(k_{EQ} P_D, H_u)",
            r"R_r = \phi_s k_t n \frac{\pi d^2}{4} F_{ub}",
            r"k_t = 0.48, \text{ or } 0.38 \text{ with threads in the shear plane}",
            r"f_b = \phi_b \cdot 0.85 f'_c m",
            r"A_1 = \frac{2 H}{n f_b}, \quad L_{req} = \frac{A_1}{d}",
        ],
    },
    "mechanical/G-7634": {
        "group": "steel-plates",
        "slug": "g-7634-orthotropic-panel-buckling",
        "featured_case": "G-7634-V1",
        "guidance": (
            "Use this for the deck or a box flange with closed ribs under compression along the ribs. Add the moment and deflection if wheels also load the panel."
        ),
        "formulas_latex": [
            r"b_e = 1.92 t \sqrt{\frac{E}{F_y}} \left[ 1 - 0.38 \frac{t}{b} \sqrt{\frac{E}{F_y}} \right] \le b",
            r"b_e = b \text{ for } b/t < 1.4 \sqrt{E/F_y}",
            r"Q = \frac{A_{eff}}{A}",
            r"\lambda = \frac{K L}{\sqrt{I/A}}, \quad F_e = \frac{\pi^2 E}{\lambda^2}",
            r"\text{Stocky: } F_{cr} = Q \cdot 0.658^{Q F_y / F_e} F_y",
            r"\text{Slender: } F_{cr} = 0.877 F_e",
            r"\text{Stocky means } \lambda \le 4.71 \sqrt{\frac{E}{Q F_y}}",
            r"\psi = \frac{\pi^2 \delta_o E I}{M_o L^2} - 1",
            r"B_1 = \frac{1 + \psi f_u / F_e}{1 - f_u / F_e}",
            r"M_u = B_1 M_o",
        ],
    },
    "mechanical/G-7635": {
        "group": "steel-plates",
        "slug": "g-7635-orthotropic-deck-fatigue",
        "featured_case": "G-7635-V1",
        "guidance": (
            "Take the stresses from a shell model at half and one and a half plate thicknesses from the weld toe. For girder details use mechanical/G-7195."
        ),
        "formulas_latex": [
            r"\sigma = 1.5 \sigma_1 - 0.5 \sigma_2, \quad \Delta\sigma = |\sigma_{max} - \sigma_{min}|",
            r"\Delta\sigma_I = \gamma_I (1 + IM) \Delta\sigma \le \Delta F_{TH}",
            r"\gamma_I = 2.25 \text{ at the deck plate and at the cut-out, else } 1.5",
            r"\Delta\sigma_{II} = 0.75 (1 + IM) \Delta\sigma \le \Delta F_n",
            r"\Delta F_n = \left( \frac{A_c}{N} \right)^{1/3}",
            r"\begin{aligned} N &= 365 \cdot Y n \cdot ADTT_{SL}, \\ n &= 5 \text{ at the deck plate, else } 1 \end{aligned}",
        ],
    },
    "mechanical/G-7636": {
        "group": "steel-systems",
        "slug": "g-7636-cross-frame-joint-force",
        "featured_case": "G-7636-V1",
        "guidance": (
            "Take both member forces of a live load case from the same load position. Use the result for the gusset and the welds of the connection plate."
        ),
        "formulas_latex": [
            r"H_i = C_i + D_i \cos\alpha, \quad V_i = D_i \sin\alpha",
            r"F_H = \gamma_p H_D + \gamma_L H_i, \quad F_V = \gamma_p V_D + \gamma_L V_i",
            r"F = \sqrt{F_H^2 + F_V^2}, \text{ largest for } \gamma_{p,max} \text{ and } \gamma_{p,min}",
            r"R_s = 1.14 \cdot \frac{3.33 M_{lat}}{l}",
            r"R_c = \frac{1.1 M l}{R D_w}",
        ],
    },
    "mechanical/G-7637": {
        "group": "steel-systems",
        "slug": "g-7637-curved-girder-lifting",
        "featured_case": "G-7637-V1",
        "guidance": (
            "Use this to plan the first trial lift of a curved piece. Then enter the real pick points to see how far it hangs out of plumb."
        ),
        "formulas_latex": [
            r"\begin{aligned} \theta &= \frac{L}{R}, \quad r_c = \frac{2R}{\theta} \sin\frac{\theta}{2}, \\ x_c &= r_c - R \cos\frac{\theta}{2} \end{aligned}",
            r"\begin{aligned} \varphi &= \arccos\frac{r_c}{R}, \quad a = \frac{L}{2} - R \varphi, \\ s_p &= 2 R \sin\varphi \end{aligned}",
            r"\begin{aligned} \varphi_u &= \frac{L/2 - a_u}{R}, \quad e = r_c - R \cos\varphi_u, \\ \omega &= \arctan\frac{e}{h_o} \end{aligned}",
            r"P = \frac{w L}{2}, \quad M_a = \frac{w a^2}{2}",
            r"M_m = \frac{w L}{2} \left( \frac{L}{4} - a \right)",
            r"M_a \text{ and } M_m \text{ use } a_u \text{ if it is given}",
        ],
    },
    "mechanical/G-7638": {
        "group": "steel-plates",
        "slug": "g-7638-bridge-cover-plate",
        "featured_case": "G-7638-V1",
        "guidance": (
            "Find the theoretical end first: there the flange alone carries the factored moment. Extend the plate by the larger of the two distances."
        ),
        "formulas_latex": [
            r"L_{min} = \frac{d}{6} + 3\ \text{ft} \quad (d \text{ in inches}, L \text{ in feet})",
            r"t_{cp} \le 2 t_f",
            r"F_{cp} = f_{cp} b_{cp} t_{cp}",
            r"a_t = \frac{F_{cp}}{2 r_w}",
            r"1.5 \Delta f \le \Delta F_{TH}",
            r"\text{Bolted ends: } \Delta F_{TH} = 110\ \text{MPa (category B)}",
            r"t_f > 20.3\ \text{mm: } \Delta F_{TH} = 17.9\ \text{MPa (category E}'\text{)}",
            r"\text{Wider plate without end weld: also } 17.9\ \text{MPa}",
            r"\text{Other welded ends: } \Delta F_{TH} = 31.0\ \text{MPa (category E)}",
        ],
    },
    "mechanical/G-7639": {
        "group": "steel-systems",
        "slug": "g-7639-bearing-thermal-movement",
        "featured_case": "G-7639-V1",
        "guidance": ("Pick one fixed point and point all guides at it. Run this once for each bearing."),
        "formulas_latex": [
            r"L_r = \sqrt{x^2 + y^2}, \quad \beta = \arctan\frac{|y|}{|x|}",
            r"\Delta_1 = \alpha \Delta T_1 L_r, \quad \Delta_2 = \alpha \Delta T_2 L_r",
            r"\Delta_t = \Delta_1 + \Delta_2",
            r"\begin{aligned} \Delta_x &= \max(\Delta_1, \Delta_2) \frac{|x|}{L_r}, \\ \Delta_y &= \max(\Delta_1, \Delta_2) \frac{|y|}{L_r} \end{aligned}",
            r"H_\mu = \mu N",
        ],
    },
    "mechanical/G-7640": {
        "group": "steel-combined",
        "slug": "g-7640-tee-bracing-member",
        "featured_case": "G-7640-V1",
        "guidance": (
            "Take the centroid, moments of inertia and torsion constant from the section table. For lateral bracing, check the deck casting stage first: it often governs."
        ),
        "formulas_latex": [
            r"P_{ex} = \frac{\pi^2 E A}{(K_x L / r_x)^2}, \quad P_{ey} = \frac{\pi^2 E A}{(K_y L / r_y)^2}",
            r"P_{ez} = \frac{0.385 E J}{r_o^2}",
            r"P_{ft} = \frac{P_{ey} + P_{ez}}{2 H} \left[ 1 - \sqrt{1 - \frac{4 P_{ey} P_{ez} H}{(P_{ey} + P_{ez})^2}} \right]",
            r"\begin{aligned} P_n &= 0.658^{P_o / P_e} P_o \quad (P_e \ge 0.44 P_o), \\ P_n &= 0.877 P_e \quad (P_e < 0.44 P_o), \quad P_o = Q F_y A \end{aligned}",
            r"M_u = \frac{P_u (y_c + e_c)}{1 - P_u / P_{ex}}",
            r"M_n = F_y Z_x \le 1.6 M_y \text{ (stem in tension)}, \ M_y \text{ (compression)}",
            r"\begin{aligned} M_{lt} &= \frac{\pi \sqrt{E I_y G J}}{L} \left( B + \sqrt{1 + B^2} \right), \\ B &= \pm 2.3 \frac{d}{L} \sqrt{\frac{I_y}{J}} \end{aligned}",
            r"\begin{aligned} \eta &= \frac{P_u}{P_r} + \frac{8 M_u}{9 M_r} \quad (P_u / P_r \ge 0.2), \\ \eta &= \frac{P_u}{2 P_r} + \frac{M_u}{M_r} \quad (P_u / P_r < 0.2) \end{aligned}",
        ],
    },
    "mechanical/G-7641": {
        "group": "steel-composite",
        "slug": "g-7641-staged-deck-casting",
        "featured_case": "G-7641-V1",
        "guidance": (
            "Run it at the point of largest moment, at the end of each earlier cast, and with the reactions of each end support."
        ),
        "formulas_latex": [
            r"M_f = \gamma \max \left| \sum M_n \right|, \quad f_t = \frac{M_f}{S_t}, \quad f_b = \frac{M_f}{S_b}",
            r"f_d = \frac{\gamma |M_d| y_d}{I_c n}, \quad M_d = \min \sum M_c",
            r"f_{lim} = 0.9 \cdot 0.24 \sqrt{f'_c} \quad (f'_c \text{ in ksi})",
            r"T_d = f_d b_s t_s, \quad L_t = \frac{b_s}{2}, \quad N_s = \frac{T_d}{Q_r}",
            r"R_{min} = \min \left( 0.9 \sum R_{up} - \sum R_{down} \right)",
        ],
    },
    "mechanical/G-7642": {
        "group": "steel-systems",
        "slug": "g-7642-girder-equivalent-torsion",
        "featured_case": "G-7642-V1",
        "guidance": (
            "Give the interior value to all elements between cross-frames and the end value to the first and last part of the girder."
        ),
        "formulas_latex": [
            r"x_b = L_b \sqrt{\frac{G J}{E C_w}}",
            r"J_{int} = \frac{J}{1 - \dfrac{\tanh(x_b / 2)}{x_b / 2}}",
            r"J_{end} = \frac{J}{1 - \dfrac{\tanh x_b}{x_b}}",
            r"K = \frac{G J_{eq}}{L_b}",
            r"I_C = \frac{15000}{R (n_{cf} + 1)} \quad (R \text{ in ft})",
            r"I_S = \frac{w_g \tan\theta}{L_s}",
        ],
    },
    "mechanical/G-7643": {
        "group": "steel-systems",
        "slug": "g-7643-cross-frame-equivalent-beam",
        "featured_case": "G-7643-V1",
        "guidance": (
            "Use the inertia and the shear area in the 2D model. Then come back with the shear and moment of one load case to get the member forces."
        ),
        "formulas_latex": [
            r"I_{eq} = \frac{M S}{E \theta} \quad (\text{couple } M = 1 \cdot h)",
            r"A_{seq} = \frac{2.6 S}{E \Delta - S^3 / (3 I_{eq})}",
            r"\text{K-frame: } I_{eq} = \frac{h^2}{1/A_1 + 1/A_2}",
            r"\text{X-frame: } F_d = \frac{V L_d}{2 h}, \quad \text{K-frame: } F_d = \frac{V L_d}{h}",
            r"F_c = \left| \frac{V S}{2 h} - \frac{M_1}{h} \right| \text{ or } \left| \frac{M_2}{h} - \frac{V S}{2 h} \right|",
            r"\text{K-frame: } F_s = \frac{\max(|M_1|, |M_2|)}{h}",
            r"M_2 = V S - M_1",
        ],
    },
    "mechanical/G-7644": {
        "group": "steel-composite",
        "slug": "g-7644-bridge-girder-section-properties",
        "featured_case": "G-7644-V1",
        "guidance": (
            "Use the bare steel for the wet deck, 3n for later permanent loads and n for live load. The moduli go straight into the flexure checks."
        ),
        "formulas_latex": [
            r"y = \frac{\sum A_i y_i}{\sum A_i}, \quad I = \sum \left[ I_{oi} + A_i (y_i - y)^2 \right]",
            r"A_d = \frac{b_s t_s}{n} \text{ (short-term)}, \quad \frac{b_s t_s}{k_c n} \text{ (long-term)}",
            r"S_t = \frac{I}{h - y}, \quad S_b = \frac{I}{y}",
            r"S_d = \frac{I_n n}{h + g + t_s - y_n}",
            r"A_w = t_w D \sqrt{1 + \frac{1}{s_w^2}}, \quad I_o = \frac{A_w D^2}{12}",
            r"A_{r,min} = 0.01 b_s t_s",
        ],
    },
    "mechanical/G-7645": {
        "group": "steel-joints",
        "slug": "g-7645-bridge-bolted-connection",
        "featured_case": "G-7645-V1",
        "guidance": (
            "Take the tension of a bolt with prying. Check slip with Service II loads and the rest with the strength loads."
        ),
        "formulas_latex": [
            r"R_n = 0.48 A_b F_{ub} N_s \text{ (threads excluded)}, \quad 0.38 A_b F_{ub} N_s \text{ (included)}",
            r"L_j > 1270\ \text{mm}: \quad 0.8 R_n",
            r"R_{fil} = \frac{1 + \gamma_f}{1 + 2 \gamma_f}",
            r"R_{b1} = 1.2 L_c t F_u \le 2.4 d t F_u",
            r"\text{Long slot across: } R_{b1} = L_c t F_u \le 2.0 d t F_u",
            r"T_n = 0.76 A_b F_{ub} \quad (P_{u1} / R_n \le 0.33)",
            r"T_n = 0.76 A_b F_{ub} \sqrt{1 - \left( \frac{P_{u1}}{\varphi_s R_n} \right)^2}",
            r"R_{f1} = K_h K_s N_s P_t \left( 1 - \frac{T_{II}}{P_t} \right)",
        ],
    },
    "mechanical/G-7646": {
        "group": "steel-joints",
        "slug": "g-7646-bracing-connection-fatigue",
        "featured_case": "G-7646-V1",
        "guidance": (
            "Take the force range from the fatigue truck in the analysis model. The allowed force range shows at once how much is left."
        ),
        "formulas_latex": [
            r"U = 1 - \frac{x_c}{L_c}",
            r"\Delta f = \frac{\Delta P}{U A_g}",
            r"\eta_1 = \frac{1.5 \Delta f}{F_{th}}",
            r"\eta_2 = \frac{0.75 \Delta f}{(A / N)^{1/3}}",
            r"N_{max} = \frac{A}{(0.75 \Delta f)^3}",
            r"\begin{aligned} E &: 4.5\ \text{ksi},\ 11 \cdot 10^8\ \text{ksi}^3; \quad E': 2.6\ \text{ksi},\ 3.9 \cdot 10^8 \\ B &: 16\ \text{ksi},\ 120 \cdot 10^8; \quad D: 7\ \text{ksi},\ 22 \cdot 10^8 \end{aligned}",
        ],
    },
    "mechanical/G-7647": {
        "group": "steel-joints",
        "slug": "g-7647-bridge-fillet-welds",
        "featured_case": "G-7647-V1",
        "guidance": (
            "Fill one row per stage: steel dead load with the bare section, later dead load with 3n and live load with n. The least size often governs."
        ),
        "formulas_latex": [
            r"R_r = 0.6 \varphi_{e2} F_{exx}",
            r"V_r = 0.707 a R_r",
            r"s_u = \sum \frac{V Q}{I} + s_o, \quad \eta_s = \frac{s_u}{n_w V_r}",
            r"R_g = n_w V_r L_w",
            r"a_{min} = \begin{cases} 6.35\ \text{mm} & T \le 19.05\ \text{mm} \\ 7.94\ \text{mm} & T > 19.05\ \text{mm} \end{cases} \quad (\le t)",
            r"a_{max} = \begin{cases} t & t < 6.35\ \text{mm} \\ t - 1.59\ \text{mm} & t \ge 6.35\ \text{mm} \end{cases}",
            r"L_{min} = \max(4 a,\ 38.1\ \text{mm})",
            r"V_b = 0.58 \varphi_{vu} F_u t",
        ],
    },
    "mechanical/G-7648": {
        "group": "steel-systems",
        "slug": "g-7648-bridge-deck-joint",
        "featured_case": "G-7648-V1",
        "guidance": (
            "Take the expansion length to the fixed point. Run it again with the real temperature on the day the joint is set."
        ),
        "formulas_latex": [
            r"\Delta_T = \alpha L (T_{max} - T_{min})",
            r"\Delta = \gamma_{TU} \Delta_T + \Delta_o",
            r"W_{max} = n_g W_{min} + \Delta \cos\theta, \quad \Delta_r = \Delta \sin\theta",
            r"W_{set} = n_g W_{min} + \gamma_{TU} \alpha L (T_{max} - T_{set}) \cos\theta",
            r"W_1 = \frac{W_{max}}{n_g} \le 101.6\ \text{mm (one gap)}, \quad 76.2\ \text{mm (modular)}",
            r"L_o = L_f - W_{max} \ge 38.1\ \text{mm}",
            r"b_f \le \begin{cases} 50.8\ \text{mm} & W_{max} > 203.2\ \text{mm} \\ 76.2\ \text{mm} & W_{max} \le 203.2\ \text{mm} \end{cases}",
        ],
    },
    "mechanical/G-7649": {
        "group": "steel-systems",
        "slug": "g-7649-hl93-continuous-girder",
        "featured_case": "G-7649-V1",
        "guidance": (
            "Run it at 0.4 of the end span, at each pier and at the middle of the inner spans. Then multiply by the distribution factor."
        ),
        "formulas_latex": [
            r"M_{max} = (1 + IM) \max \sum P_i y_i + w_l \int y \, dx, \quad y > 0",
            r"\text{Truck: } 35.6,\ 142.3,\ 142.3\ \text{kN}, \quad 4.27\ \text{m and } 4.27 \ldots 9.14\ \text{m apart}",
            r"\text{Tandem: } 2 \times 111.2\ \text{kN}, \quad 1.22\ \text{m apart}",
            r"w_l = 9.34\ \text{kN/m}",
            r"0.9 \left[ (1 + IM) \sum_{\text{two trucks}} P_i y_i + w_l \int y \, dx \right] \text{ (hogging, piers)}",
            r"\text{Two trucks: } \ge 15.24\ \text{m apart}, \quad \text{axles } 4.27\ \text{m apart}",
            r"\text{Fatigue truck: axles } 4.27\ \text{m and } 9.14\ \text{m apart}",
            r"M_{i-1} L_i + 2 M_i (L_i + L_{i+1}) + M_{i+1} L_{i+1} = -\frac{P a b (a + L)}{L}",
        ],
    },
    "mechanical/G-7650": {
        "group": "steel-systems",
        "slug": "g-7650-bridge-bearing-uplift",
        "featured_case": "G-7650-V1",
        "guidance": (
            "Check the end supports of short end spans and the acute corners of skewed and curved bridges first."
        ),
        "formulas_latex": [
            r"R_d = 0.9 R_{DC} + 0.65 R_{DW}",
            r"S = 1.25 R_{DC,u} + 1.5 R_{DW,u} + 1.75 R_{LL}",
            r"U_1 = S + 0.5 (R_{TG} + R_{TU} + R_{WS} + R_{WL})",
            r"U_2 = S + R_{TG} + R_{TU}",
            r"U = R_{DC,u} + R_{DW,u} + R_{LL} + 0.5 R_{TG} + R_{TU} \text{ (stability not at risk)}",
            r"U \ge R_d \Rightarrow \text{lift-off}",
            r"R_u = S + 0.5 (R_{TG} + R_{TU}) - R_d",
        ],
    },
    "mechanical/G-7651": {
        "group": "steel-plates",
        "slug": "g-7651-bridge-girder-proportions",
        "featured_case": "G-7651-V1",
        "guidance": ("Start with the span alone. Then enter round plate sizes and look for ratios above 1."),
        "formulas_latex": [
            r"\text{Straight: } D_{min} = 0.033 L \text{ (simple)}, \quad 0.027 L \text{ (continuous)}",
            r"\text{With deck: } h_{min} = 0.040 L \text{ (simple)}, \quad 0.032 L \text{ (continuous)}",
            r"\text{Curved: } D_{min} = 0.04 L_{as} \sqrt{\frac{F_{yt}}{345}}, \quad F_{yt} \ge 345\ \text{MPa}",
            r"L_{as} = L \text{ (simple)}, \quad 0.9 L \text{ (end span)}, \quad 0.8 L \text{ (interior span)}",
            r"\frac{D_w}{t_w} \le 150, \quad 300 \text{ with a longitudinal stiffener}",
            r"b_f \ge \max\left(\frac{D_w}{6},\ 305\ \text{mm}\right), \quad b_c \ge \frac{L_p}{85}",
            r"\frac{b_f}{2 t_f} \le 12, \quad t_f \ge \max(1.1 t_w,\ 19\ \text{mm})",
            r"0.1 \le \frac{I_{yc}}{I_{yt}} \le 10, \quad I_y = \frac{t_f b_f^3}{12}",
        ],
    },
    "mechanical/G-7652": {
        "group": "steel-plates",
        "slug": "g-7652-curved-flange-cutting",
        "featured_case": "G-7652-V1",
        "guidance": (
            "Compare one row with several rows, then with two pieces per flange. The scrap shows the best layout at once."
        ),
        "formulas_latex": [
            r"H = R - \sqrt{R^2 - \left( \frac{L}{2 n_p} \right)^2}",
            r"w = \max(H + n_r b_f + c_w,\ w_{min})",
            r"N_p = \left\lceil \frac{N}{n_r} \right\rceil",
            r"m_p = N_p \rho t_f w (L + c_L)",
            r"m_w = m_p - N \rho t_f b_f L",
            r"m_1 = \frac{m_p|_{n_p = 1} - m_p}{N (n_p - 1)}",
        ],
    },
    "mechanical/G-7653": {
        "group": "steel-beams",
        "slug": "g-7653-tub-girder-torsion-shear",
        "featured_case": "G-7653-V1",
        "guidance": (
            "Enter the torque before the deck hardens and the torque after it apart. They act on different enclosed areas."
        ),
        "formulas_latex": [
            r"A_s = h_s \frac{b_t + b_b}{2}, \quad A_c = h_c \frac{b_t + b_b}{2}",
            r"f = \frac{T_s}{2 A_s} + \frac{T_c}{2 A_c}",
            r"f_v = \frac{f}{t_b} \le F_{vr} = 0.75 \varphi_v \frac{F_{yf}}{\sqrt{3}}",
            r"D_w = \sqrt{h_s^2 + \left( \frac{b_t - b_b}{2} \right)^2}, \quad \cos\theta = \frac{h_s}{D_w}",
            r"V_{ui} = \frac{V}{2 \cos\theta} + f D_w, \quad V_{uo} = \frac{V}{2 \cos\theta} - f D_w",
            r"\tau_w = \frac{V_{ui}}{D_w t_w}",
            r"J = \frac{4 A_s^2}{\dfrac{b_t}{t_{eq}} + \dfrac{b_b}{t_b} + \dfrac{2 D_w}{t_w}}",
            r"\vartheta = \frac{T_s}{G J}",
        ],
    },
    "mechanical/G-7654": {
        "group": "steel-beams",
        "slug": "g-7654-tension-flange-holes",
        "featured_case": "G-7654-V1",
        "guidance": ("Look at the harmless hole width first. It shows how many bolts fit in a line without a loss."),
        "formulas_latex": [
            r"A_g = b_f t_f, \quad A_n = (b_f - n_h d_h) t_f",
            r"\text{Bolt holes: } F_{lim} = 0.84 \frac{A_n}{A_g} F_u \le F_{yt}, \quad f_t = f_o",
            r"\text{Access hole: } F_{lim} = 0.33 F_{yt}, \quad f_t = f_o \frac{A_g}{A_n}",
            r"\Sigma d_0 = b_f \left( 1 - \frac{F_{yt}}{0.84 F_u} \right)",
            r"\eta = \frac{f_t}{F_{lim}}, \quad P_f = F_{lim} A_w",
        ],
    },
    "mechanical/G-7655": {
        "group": "steel-plates",
        "slug": "g-7655-charpy-critical-crack",
        "featured_case": "G-7655-V1",
        "guidance": (
            "Leave the stress empty to use the yield strength. Enter a Charpy energy to get the critical crack."
        ),
        "formulas_latex": [
            r"K = W Y \sigma \sqrt{\pi a}, \quad a = \frac{c}{2},\ Y = 1 \text{ (center)}, \quad a = c,\ Y = 1.12 \text{ (edge)}",
            r"K_{Id} = 12.5 \sqrt{CVN} \quad (\text{ksi}\sqrt{\text{in}},\ \text{ft·lb})",
            r"CVN_r = \left( \frac{K}{12.5} \right)^2",
            r"T_{sh} = 215 - 1.5 F_y \ge 0 \quad (°\text{F},\ \text{ksi})",
            r"T_{CVN} = T_s + 0.75 T_{sh}",
            r"a_{cr} = \frac{1}{\pi} \left( \frac{K_{Id}}{W Y \sigma} \right)^2",
            r"\eta = \frac{K}{K_{Id}}",
        ],
    },
    "mechanical/G-7656": {
        "group": "steel-plates",
        "slug": "g-7656-fatigue-crack-growth",
        "featured_case": "G-7656-V1",
        "guidance": ("Give a final crack, or a toughness with the peak stress. Add cycles per day to get years."),
        "formulas_latex": [
            r"K_r = W Y \sigma_{re} \sqrt{\pi a}, \quad \frac{da}{dN} = C K_r^3",
            r"a = \frac{c}{2},\ Y = 1 \text{ (center)}, \quad a = c,\ Y = 1.12 \text{ (edge)}",
            r"N = \frac{2}{C \sigma_{re}^3 (W Y)^3 \pi^{3/2}} \left( \frac{1}{\sqrt{a_i}} - \frac{1}{\sqrt{a_f}} \right)",
            r"\sigma_{re} = \left( \frac{\sum \gamma_i \sigma_{r,i}^3}{\sum \gamma_i} \right)^{1/3}",
            r"a_{cr} = \frac{1}{\pi} \left( \frac{K_c}{W Y \sigma_{max}} \right)^2",
            r"Y = \frac{N}{365 n_d}",
        ],
    },
    "mechanical/G-7657": {
        "group": "steel-systems",
        "slug": "g-7657-bridge-remaining-fatigue-life",
        "featured_case": "G-7657-V1",
        "guidance": (
            "Run the minimum life first. If it is used up, change the life level and add the mean life factor for a detail without cracks."
        ),
        "formulas_latex": [
            r"R_p = 0.988 + 6.87 \cdot 10^{-5} L + 4.01 \cdot 10^{-6} ADTT + \frac{0.0107}{n_L}",
            r"f_{eff} = R_p R_s \cdot 0.8 f_r, \quad f_{max} = R_p \cdot 1.75 f_r",
            r"\text{Measured: } f_{eff} = R_s f_m, \quad f_{max} = 2.2 f_m",
            r"Y = \frac{\ln \left( \dfrac{R_R A}{365 n\, ADTT_{SL} f_{eff}^3} g (1+g)^{a-1} + 1 \right)}{\ln (1+g)}",
            r"Q = \frac{Y - a}{\max(Y, 100)} G R I",
            r"P = \Phi \left( \frac{\ln \frac{a}{2.19 Y_m} + 0.27}{0.73} \right)",
            r"Y_u = 2.19 Y_m \exp \left( 0.73 \Phi^{-1}(x (1-P) + P) - 0.27 \right)",
        ],
    },
    "mechanical/G-7658": {
        "group": "steel-composite",
        "slug": "g-7658-pier-deck-reinforcement",
        "featured_case": "G-7658-V1",
        "guidance": (
            "Use the first three inputs for the bar area. Add the moment of a section to see if the bars may stop there."
        ),
        "formulas_latex": [
            r"A_d = W t_s + A_x, \quad A_s = 0.01 A_d, \quad a_{s,min} = \frac{A_s}{W}",
            r"a_{top} = \frac{2}{3} a_{s,min}, \quad A_{rs} = a_{s,min} b_e",
            r"s_t = \frac{\pi d_b^2}{4 a_{top}} \le 305\ \text{mm}, \quad s_b = 2 s_t \le 305\ \text{mm}",
            r"f_{deck} = \frac{M y_t}{n I} \le 0.9 f_r",
            r"f_r = 0.24 \sqrt{f_c} \quad (\text{ksi})",
            r"f_s = \frac{f_r}{\rho}",
        ],
    },
    "mechanical/G-7659": {
        "group": "steel-systems",
        "slug": "g-7659-skewed-girder-twist",
        "featured_case": "G-7659-V1",
        "guidance": (
            "Enter the deflection of one stage, such as the steel weight. Repeat for the full dead load to choose the fit."
        ),
        "formulas_latex": [
            r"\varphi_y = 3.2 \frac{\delta}{L}, \quad \varphi_s = \varphi_y \tan\theta, \quad e_s = \varphi_s D",
            r"a_s = S \tan\theta",
            r"f(\xi) = 3.2 (\xi - 2 \xi^3 + \xi^4)",
            r"\delta_d = \delta f\left( \frac{a_s}{L} \right)",
            r"\varphi_m = \frac{\delta_d}{S}, \quad e_m = \varphi_m D",
            r"o_{min} = \max(1.5 D,\ 0.4 L_b)",
        ],
    },
    "mechanical/G-7660": {
        "group": "steel-systems",
        "slug": "g-7660-impact-damage-strain",
        "featured_case": "G-7660-V1",
        "guidance": (
            "Measure the straight parts on both sides first. Then take three offsets at the sharpest point of the bend."
        ),
        "formulas_latex": [
            r"\varphi_d = \arctan \frac{r_1}{L_1} + \arctan \frac{r_2}{L_2}",
            r"\frac{1}{R} = \frac{\left| y_a - 2 y_b + y_c \right|}{s^2}",
            r"R = \frac{c_d}{2 \sin(\varphi_d / 2)} \quad \text{(average)}",
            r"\varepsilon_{max} = \frac{D}{2R}, \quad R_y = \frac{E D}{2 F_y}",
            r"\mu = \frac{R_y}{R}, \quad \eta = \frac{\mu}{100}",
            r"S = 0.005 D \varphi_d \quad (\varphi_d \text{ in degrees},\ \le 24°)",
        ],
    },
    "mechanical/G-7661": {
        "group": "steel-systems",
        "slug": "g-7661-vee-heat-rotation",
        "featured_case": "G-7661-V1",
        "guidance": ("Start with section plate. For a rolled shape add the modulus ratio and the three dimensions."),
        "formulas_latex": [
            r"\varphi_p = F_l F_s F_a F_t \varphi_b, \quad \varphi_b = 0.0147 \sin \frac{\theta}{3}",
            r"F_l = 0.6 + 2k",
            r"F_s = 1 + \frac{b_s d_s}{2 d^2}",
            r"F_a = \left[ 1 - 2 \left( 1 - \frac{2}{3} Z_r \right) k \right] (1 - f_r)",
            r"Z_r = 1.5 \text{ (plate)}, \quad z \text{ (beam, channel)}, \quad F_s z \text{ (angle)}",
            r"F_t = 0.5 + 0.00225 (C - 427) \le 1",
            r"n = \left\lceil \frac{\varphi_d}{\varphi_p} \right\rceil",
        ],
    },
    "mechanical/G-7662": {
        "group": "steel-systems",
        "slug": "g-7662-composite-girder-jacking",
        "featured_case": "G-7662-V1",
        "guidance": ("Take the moment per force from an elastic analysis of the flange between its diaphragms."),
        "formulas_latex": [
            r"M_p = \frac{F_y b_f^2 t_f}{4}",
            r"\gamma = \frac{d/t_w}{10000} \left( 15 + 2.75 \frac{d}{t_w} \right) \le 1",
            r"M_f = k_f M_p - M_r, \quad M_j = \frac{M_f}{\gamma}",
            r"P_j = \frac{M_j}{j}, \quad j = \frac{L}{4} \text{ without an analysis}",
            r"P_1 = \frac{P_j}{2} \quad \text{(first two heats)}",
            r"\varphi_c = \left( \frac{d}{46 t_w} \right)^2 \left( 0.6 + 2 \frac{M_f}{M_p} \right) 0.0147 \sin \frac{\theta}{3}",
            r"n = \left\lceil \frac{\varphi_d}{\varphi_c} \right\rceil",
        ],
    },
    "mechanical/G-7663": {
        "group": "steel-systems",
        "slug": "g-7663-loaded-column-jacking",
        "featured_case": "G-7663-V1",
        "guidance": ("Repeat the calculation after each heat with the new deflection."),
        "formulas_latex": [
            r"P_a = P_j + P_{ec}",
            r"P_j = \frac{k M_p L}{a b}, \quad b = L - a",
            r"P_{ec} = \frac{P e L}{a b}",
            r"\sigma_a = \frac{P}{A}, \quad \sigma_{o,t} = \sigma_a \pm \frac{k M_p}{W}",
            r"\sigma_i = \sigma_a - \frac{P e}{W}",
        ],
    },
    "mechanical/G-7664": {
        "group": "steel-systems",
        "slug": "g-7664-vee-heat-layout",
        "featured_case": "G-7664-V1",
        "guidance": ("Enter the span to get the deflection that marks the allowed jacking force before heating."),
        "formulas_latex": [
            r"h = d_r W, \quad V = 2 h \tan \frac{\theta}{2}",
            r"V_{max} = \min \left( \frac{W}{2},\ 254\ \text{mm} \right), \quad \theta_{max} = 2 \arctan \frac{V_{max}}{2h}",
            r"n_v = \left\lfloor \frac{L_z}{W} \right\rfloor + 1",
            r"\delta_{max} = \frac{k F_y L^2}{12 E (W/2)} \quad \text{(simple ends)}",
            r"\delta_{max} = \frac{k F_y L^2}{24 E (W/2)} \quad \text{(fixed ends)}",
        ],
    },
    "mechanical/G-7665": {
        "group": "steel-systems",
        "slug": "g-7665-cable-corrosion-map",
        "featured_case": "G-7665-V1",
        "guidance": (
            "Group neighbouring rings with the same observations into one row. The last row ends at the center."
        ),
        "formulas_latex": [
            r"X = \left\lceil \sqrt{\frac{N}{\pi}} + 0.5 \right\rceil",
            r"n_x = \frac{2 x (N - 1)}{X (X + 1)}, \quad x = X + 1 - d",
            r"N_{sk} = \sum n_x \frac{o_k}{o_1 + o_2 + o_3 + o_4}",
            r"p_{sk} = \frac{N_{sk}}{N}",
            r"n_b = \left\lceil n_{b1} \frac{d_0}{2} \right\rceil",
        ],
    },
    "mechanical/G-7666": {
        "group": "steel-systems",
        "slug": "g-7666-cable-wire-strength",
        "featured_case": "G-7666-V1",
        "guidance": ("Run it once for each sample wire. Then average the lowest strengths of each group."),
        "formulas_latex": [
            r"\mu_s = \frac{1}{n} \sum x_i",
            r"\sigma_s = \sqrt{\frac{\sum (x_i - \mu_s)^2}{n - 1}}",
            r"k_L = \Phi^{-1} \left( \frac{L_0}{L} \right)",
            r"x_1 = \mu_s + k_L \sigma_s \ge 0",
            r"x_1 = \min(x_i) \quad \text{(cracked wire)}",
            r"F_1 = x_1 \frac{\pi d_w^2}{4}",
        ],
    },
    "mechanical/G-7667": {
        "group": "steel-systems",
        "slug": "g-7667-suspension-cable-strength",
        "featured_case": "G-7667-V1",
        "guidance": (
            "Take the wire counts from the corrosion map and the strengths from the wire tests. Run each inspected panel."
        ),
        "formulas_latex": [
            r"N_n = N_b - N_r \ge 0",
            r"N_5 = \lceil p_{c3} N_{3s} \rceil + \lceil p_{c4} (N_{4s} - N_n) \rceil",
            r"p_k = \frac{N_k}{N_u}, \quad \mu_s = \sum p_k \mu_k",
            r"\sigma_s = \sqrt{\sum p_k (\sigma_k^2 + \mu_k^2) - \mu_s^2}",
            r"R = N_u a_w \mu_s K",
            r"K = \frac{e^{-(1 + \ln m)/m}}{\Gamma(1 + 1/m)}, \quad m \text{ from } \frac{\sigma_s}{\mu_s}",
            r"R_b = a_w \max_s \left[ s \sum N_k (1 - F_k(s)) \right]",
            r"SF = \frac{R}{T}",
        ],
    },
    "mechanical/G-7668": {
        "group": "steel-systems",
        "slug": "g-7668-isolated-bridge-response",
        "featured_case": "G-7668-V1",
        "guidance": (
            "Add up the isolators of each abutment or pier in one row. Enter 0 for the stiffness of a rigid support."
        ),
        "formulas_latex": [
            r"D_i = \frac{K_s D - Q_d}{K_s + K_d}, \quad D_i = D \text{ (rigid support)}",
            r"K_j = \frac{Q_d + K_d D_i}{D}, \quad K_{eff} = \sum K_j",
            r"T_{eff} = 2 \pi \sqrt{\frac{W}{g K_{eff}}}",
            r"h = \frac{2 \sum Q_d (D_i - D_y)}{\pi K_{eff} D^2} \quad \text{(energy)}",
            r"h = \frac{2 \sum Q_d (D - D_y)}{\pi K_{eff} D^2} \quad \text{(system)}",
            r"B_L = \left( \frac{h}{0.05} \right)^{0.3} \le 1.7",
            r"D = 254\ \text{mm} \cdot \frac{S_{D1} T_{eff}}{B_L}",
            r"F = K_{eff} D, \quad F_j = K_j D",
            r"\eta_r = \frac{0.025 W}{D \sum K_d}",
        ],
    },
    "mechanical/G-7669": {
        "group": "steel-systems",
        "slug": "g-7669-lead-rubber-isolator",
        "featured_case": "G-7669-V1",
        "guidance": (
            "Start from the displacement of the bridge calculation. Bolt the bearing if the rollover warning shows."
        ),
        "formulas_latex": [
            r"Q_d = 0.9 f_{yL} \frac{\pi d_L^2}{4}",
            r"K_d = 1.1 \frac{G A_b}{T_r}, \quad A_b = \frac{\pi (d_b^2 - d_L^2)}{4}, \quad T_r = n t_i",
            r"F = Q_d + K_d D, \quad K_{eff} = \frac{F}{D}, \quad h = \frac{2 Q_d}{\pi F}",
            r"S = \frac{d_b^2 - d_L^2}{4 d_b t_i}",
            r"\gamma_c = \frac{P}{A_b G S}, \quad \gamma_s = \frac{D}{T_r}, \quad \gamma_r = \frac{0.375 d_b^2 \theta}{t_i T_r}",
            r"\eta = \frac{\gamma_c + \gamma_s + 0.5 \gamma_r}{5.5}",
            r"E_c = \left( \frac{1}{6 G S^2} + \frac{4}{3 \kappa} \right)^{-1}, \quad K_c = \frac{E_c A_b}{T_r}",
            r"P_{cr} = \sqrt{\frac{\pi^2 E_c I G A}{3 T_r^2}}, \quad SF_1 = \frac{P_{cr}}{P}",
            r"SF_2 = \frac{P_{cr} (\delta - \sin\delta)}{\pi P_E}, \quad \delta = 2 \arccos \frac{k_D D}{d_b}",
            r"D_{cr} = \frac{P_E d_b - Q_d H}{P_E + K_d H}",
        ],
    },
    "mechanical/G-7670": {
        "group": "steel-systems",
        "slug": "g-7670-concave-friction-isolator",
        "featured_case": "G-7670-V1",
        "guidance": ("Choose the radius for the wanted period. Repeat with the lowest and highest friction."),
        "formulas_latex": [
            r"Q_d = \mu W, \quad K_d = \frac{W}{R}",
            r"F = \mu W + \frac{W D}{R}, \quad K_{eff} = \frac{F}{D}",
            r"T_d = 2 \pi \sqrt{\frac{R}{g}}",
            r"T_{eff} = 2 \pi \sqrt{\frac{W}{g K_{eff}}}",
            r"h = \frac{2}{\pi} \cdot \frac{\mu}{\mu + D/R}",
            r"\eta_r = \frac{0.025 R}{D}",
            r"d_s = \sqrt{\frac{4 W}{\pi p}}, \quad d_o = d_s + 2 D + 2 s",
            r"v = R - \sqrt{R^2 - D^2}",
        ],
    },
    "mechanical/G-7671": {
        "group": "steel-systems",
        "slug": "g-7671-steel-buckling-ductility",
        "featured_case": "G-7671-V1",
        "guidance": ("Check each flange, web and wall in turn. Add the member slenderness for braces and struts."),
        "formulas_latex": [
            r"\lambda_p = k_p \sqrt{\frac{E}{F_y}}, \quad \lambda_r = k_r \sqrt{\frac{E}{F_y}}",
            r"\lambda_p = 3.14 \sqrt{\frac{E}{F_y}} \, (1 - 1.54 p) \quad \text{(web, } p \le 0.125 \text{)}",
            r"\lambda_p = \max(1.12 (2.33 - p); \; 1.49) \sqrt{\frac{E}{F_y}} \quad \text{(web, } p > 0.125 \text{)}",
            r"\lambda_r = 5.70 \sqrt{\frac{E}{F_y}} \, (1 - 0.74 p) \quad \text{(web)}",
            r"\lambda_p = 0.44 \sqrt{\frac{k E}{F_y}}, \quad \lambda_r = 0.66 \sqrt{\frac{k E}{F_y}} \quad \text{(stiffened plate)}",
            r"\lambda_p = \frac{0.044 E}{F_y}, \quad \lambda_r = \frac{0.09 E}{F_y} \quad \text{(round tube)}",
            r"\mu_l = 6 - 5 \cdot \frac{b/t - \lambda_p}{\lambda_r - \lambda_p}, \quad 1 \le \mu_l \le 6",
            r"\lambda = \frac{\lambda_m^2 F_y}{\pi^2 E}",
            r"\mu_m = \mu_0 - (\mu_0 - 1) \cdot \frac{\lambda - 1}{1.25}, \quad 1 \le \mu_m \le \mu_0, \quad \mu_0 = 3 \text{ or } 4",
            r"\mu_g = \min(\mu_l; \; \mu_m)",
        ],
    },
    "mechanical/G-7672": {
        "group": "steel-systems",
        "slug": "g-7672-falsework-steel-beam",
        "featured_case": "G-7672-V1",
        "guidance": ("Enter the unbraced length of the top flange. Give the web bearing length to check crippling."),
        "formulas_latex": [
            r"M = \frac{w L_s^2}{8}, \quad V = \frac{w L_s}{2}",
            r"f_b = \frac{M}{S}",
            r"F_b = \frac{12\,000\,000\ \text{psi}}{L d / (b t)} \le 22\,000\ \text{psi}",
            r"f_v = \frac{V}{d t_w} \le 14\,500\ \text{psi}",
            r"f_w = \frac{V}{t_w l_w} \le 16\,000\ \text{psi}",
            r"\delta = \frac{5 w_c L_s^4}{384 E I} \le \frac{L_s}{240}",
            r"\eta = \max\left( \frac{f_b}{F_b}; \; \frac{f_v}{F_v}; \; \frac{f_w}{F_w}; \; \frac{240 \delta}{L_s} \right)",
        ],
    },
    "mechanical/G-7673": {
        "group": "steel-systems",
        "slug": "g-7673-falsework-steel-post",
        "featured_case": "G-7673-V1",
        "guidance": (
            "Use the least radius of gyration. Choose the traffic option for posts over or beside an open road."
        ),
        "formulas_latex": [
            r"F_a = c \left( 16\,000 - 0.38 \left( \frac{L}{r} \right)^2 \right) \text{psi}, \quad \frac{L}{r} \le 120",
            r"F_b = c \cdot \min\left( \frac{12\,000\,000}{L d / (b t)}; \; 22\,000 \right) \text{psi}",
            r"c = 1 \text{ or } 1.33 \text{ (with wind)}",
            r"f_a = \frac{k P}{A}, \quad k = 1.5 \text{ (open road) or } 1",
            r"f_b = \frac{M}{S}",
            r"\eta = \frac{f_a}{F_a} + \frac{f_b}{F_b} \le 1",
            r"P_a = \frac{F_a A}{k}",
        ],
    },
    "mechanical/G-7674": {
        "group": "steel-systems",
        "slug": "g-7674-falsework-overturning",
        "featured_case": "G-7674-V1",
        "guidance": ("Run it for both directions of the bent. A ratio below 1.2 means external bracing."),
        "formulas_latex": [
            r"Q = 1 + 0.2 W \le 10 \quad (W \text{ in ft})",
            r"p_i = (1.5 + 0.5 i + 0.5 j) Q \ \text{psf}",
            r"i = 0 \ldots 3 \text{ (from 0, 30, 50, 100 ft)}, \quad j = 0 \ldots 3 \text{ (70 to 100 mph)}",
            r"F_w = \sum p_i B_f h_i, \quad M_w = \max\left( \sum p_i B_f h_i z_i; \; F_w h \right)",
            r"H = \max(H_a; \; 0.02 G)",
            r"M = H h \text{ or } M_w \text{ where } F_w > H",
            r"SF = \frac{G B}{2 M} \ge 1.2",
        ],
    },
    "mechanical/G-7675": {
        "group": "steel-systems",
        "slug": "g-7675-bridge-joint-restrainers",
        "featured_case": "G-7675-V1",
        "guidance": (
            "Take the seat width after the joint gap and cover on both faces. For simple spans, each span is one frame."
        ),
        "formulas_latex": [
            r"D_y = \frac{f_y L_r}{E}, \quad D_r = D_y + D_{rs}",
            r"\xi = 0.05 + \frac{1 - 0.95/\sqrt{\mu} - 0.05 \sqrt{\mu}}{\pi}, \quad c_d = \frac{1.5}{40 \xi + 1} + 0.5",
            r"T_i = 2 \pi \sqrt{\frac{W_i \mu}{g K_i}}, \quad D_i = \left( \frac{T_i}{2 \pi} \right)^2 g c_d S_a(T_i)",
            r"S_a = \min\left( \frac{S_{D1}}{T}; \; S_{DS} \right)",
            r"\rho = \frac{8 \xi^2 (1 + \beta) \beta^{1.5}}{(1 - \beta^2)^2 + 4 \xi^2 \beta (1 + \beta)^2}, \quad \beta = \frac{T_2}{T_1}",
            r"D_{eq0} = \sqrt{D_1^2 - 2 \rho D_1 D_2 + D_2^2}",
            r"D_{eq}(K_r) = D_r \quad \text{(two masses joined by } K_r \text{)}",
            r"N_r = \frac{K_r D_r}{f_y A_r \cos\alpha}",
            r"K_s = K_m \left( 0.5 + \frac{0.5 - \eta^2}{\eta} \right), \quad \eta = \frac{D_r}{D_{eq0}}",
            r"K_m = \frac{K_1 K_2}{\mu (K_1 + K_2)}",
        ],
    },
    "mechanical/G-7676": {
        "group": "steel-systems",
        "slug": "g-7676-column-steel-jacket",
        "featured_case": "G-7676-V1",
        "guidance": (
            "Start with the simplified thickness. Enter the strain demand of a push-over analysis to check a thinner jacket."
        ),
        "formulas_latex": [
            r"t_{min} = \frac{2.07 D}{400} \text{ (lap splice)}, \quad 0.833 \cdot \frac{2.07 D}{400} \text{ (no splice)}",
            r"f_l = \frac{2 t f_{ys}}{D}",
            r"f_{cc} = f_c \left( -1.254 + 2.254 \sqrt{1 + \frac{7.94 f_l}{f_c}} - \frac{2 f_l}{f_c} \right)",
            r"\varepsilon_{cu} = 0.004 + \frac{5.6 t f_{ys} \varepsilon_{su}}{D f_{cc}}",
            r"l_p = s_g + 2 \chi d_b",
            r"\rho_v = \frac{4 t}{D}, \quad n = \frac{E_s}{E_c}",
            r"\theta = \arctan\left( \frac{\rho_v n + c \rho_v / \rho_l}{1 + \rho_v n} \right)^{1/4} \ge \alpha",
            r"c = 1.26 \text{ or } 0.46",
            r"V_{sj} = \frac{\pi}{2} \cdot \frac{t f_{ys} D}{\tan\theta}",
        ],
    },
    "mechanical/G-7677": {
        "group": "steel-systems",
        "slug": "g-7677-ductile-end-diaphragm",
        "featured_case": "G-7677-V1",
        "guidance": (
            "Include the girders in the stiffness of the diaphragm. Add the flange data to size the lateral bracing."
        ),
        "formulas_latex": [
            r"k = \frac{K_d}{K_s}",
            r"R = \frac{\mu + k}{1 + k}, \quad \mu \le 4",
            r"F_d = \frac{F_e}{R}",
            r"\Delta = \frac{\mu F_d}{K_d} \le 0.02 h_g",
            r"\Delta_t = \Delta + \frac{F_d}{K_s}",
            r"F_b = 0.06 b_f t_f f_y",
            r"L_b = \frac{200 b_f}{\sqrt{f_y}}",
        ],
    },
    "mechanical/G-7678": {
        "group": "steel-composite",
        "slug": "g-7678-post-installed-connectors",
        "featured_case": "G-7678-V1",
        "guidance": (
            "Count the connectors between the point of zero moment and the point of greatest moment. Enter unfactored moments."
        ),
        "formulas_latex": [
            r"Q_n = 0.5 \cdot 0.8 \cdot \frac{\pi d_{sc}^2}{4} F_u",
            r"\begin{aligned} C_{full} &= \min( 0.85 f_c b_{eff} t_d; \; A_s F_y ) \\ N_{full} &= \frac{C_{full}}{Q_n}, \quad \eta = \frac{N}{N_{full}} \le 1 \end{aligned}",
            r"C_f = \min( C_{full}; \; N Q_n ), \quad a = \frac{C_f}{0.85 f_c b_{eff}}",
            r"\begin{aligned} z &= \frac{C_f}{2 F_y t_w} \\ M_p &= Z_x F_y + C_f \frac{d - z}{2} + C_f \left( t_d - \frac{a}{2} \right) \end{aligned}",
            r"y = \frac{A_s F_y - C_f}{2 F_y b_f}",
            r"M_p = A_s F_y \frac{d}{2} - (A_s F_y - C_f) \frac{y}{2} + C_f \left( t_d - \frac{a}{2} \right)",
            r"S_{eff} = S_x + \sqrt{\eta} (S_{tr} - S_x), \quad n = \frac{E_s}{E_c}",
            r"f_O = \frac{M_{D1}}{S_x} + \frac{M_{D2}}{S_{LT}} + \gamma_{LO} \frac{M_L}{S_{ST}} \le 0.95 F_y",
            r"M_u = \gamma_D (M_{D1} + M_{D2}) + \gamma_{LM} M_L + M_{rd} \le M_p",
            r"RF_O = \frac{0.95 F_y - f_D}{\gamma_{LO} f_L}",
            r"RF_M = \frac{M_p - \gamma_D (M_{D1} + M_{D2}) - M_{rd}}{\gamma_{LM} M_L}",
        ],
    },
    "mechanical/G-7679": {
        "group": "steel-composite",
        "slug": "g-7679-post-installed-connector-fatigue",
        "featured_case": "G-7679-V1",
        "guidance": ("Use the critical connector, which is often the one nearest to an interior support."),
        "formulas_latex": [
            r"ADTT_{lim} = \frac{8\,700\,000}{Y n}",
            r"N = 365 Y n ADTT",
            r"f_n = \left( \frac{4.24 \times 10^{15}}{N} \right)^{1/7} \text{ ksi}, \quad ADTT \le ADTT_{lim}",
            r"f_n = 15 \text{ ksi} = 103.4 \text{ MPa}, \quad ADTT > ADTT_{lim}",
            r"Y_a = \frac{4.24 \times 10^{15}}{365 n ADTT (\Delta f)^7}",
        ],
    },
    "mechanical/G-7680": {
        "group": "steel-systems",
        "slug": "g-7680-crack-stop-hole",
        "featured_case": "G-7680-V1",
        "guidance": (
            "For a crack inside a plate, enter half of its length. For a crack from an edge, enter its full length."
        ),
        "formulas_latex": [
            r"K_r = S_r \sqrt{\pi a}",
            r"\frac{K_r}{\sqrt{\rho}} \le 10.5 \sqrt{\sigma_y}",
            r"D_c = 2 \rho = \frac{2}{\sigma_y} \left( \frac{K_r}{10.5} \right)^2",
            r"D_c = 1.25 \cdot \frac{2}{\sigma_y} \left( \frac{K_r}{10.5} \right)^2 \text{ (edge)}",
            r"D_{min} = \max( D_c; \; 25.4 \text{ mm} )",
        ],
    },
    "mechanical/G-7681": {
        "group": "steel-joints",
        "slug": "g-7681-cracked-flange-splice",
        "featured_case": "G-7681-V1",
        "guidance": (
            "Enter the slip resistance for your bolt grade and faces. Place the same number of bolts on both sides of the crack."
        ),
        "formulas_latex": [
            r"A_f = b_f t_f, \quad A_{req} = A_f + n_r d_h t_f",
            r"A_{pl} = b_o t_o + 2 b_i t_i \ge A_{req}",
            r"P_f = A_f F_y",
            r"R_s = n_s \frac{\pi d_b^2}{4} F_v",
            r"n_b = \left\lceil \frac{P_f}{R_s} \right\rceil",
        ],
    },
    "mechanical/G-7682": {
        "group": "steel-joints",
        "slug": "g-7682-connection-angle-thickness",
        "featured_case": "G-7682-V1",
        "guidance": (
            "Measure the gauge from the back of the angle to the bolts or rivets in the leg on the girder web."
        ),
        "formulas_latex": [
            r"t \le \frac{12 g^2}{L}",
            r"g_{min} = \sqrt{\frac{t L}{12}}",
            r"S_m < 165 \text{ MPa}",
        ],
    },
    "mechanical/G-7683": {
        "group": "steel-systems",
        "slug": "g-7683-corrugated-steel-culvert",
        "featured_case": "G-7683-V1",
        "guidance": (
            "Take the wall properties and the seam strength from the pipe maker. Enter the pressure at the crown."
        ),
        "formulas_latex": [
            r"T = \frac{P S}{2}",
            r"K = \frac{0.22 S_b}{r}, \quad S_b = S \text{ or } 2 r_t",
            r"\begin{aligned} f_{cr} &= f_u - \frac{f_u^2 K^2}{48 E}, & K &< \sqrt{24 E / f_u} \\ f_{cr} &= \frac{12 E}{K^2}, & K &\ge \sqrt{24 E / f_u} \end{aligned}",
            r"f_a = \frac{\min(f_y; f_{cr})}{2}, \quad S_{req} = 3 T",
            r"f_a = \varphi_m \min(f_y; f_{cr}), \quad S_{req} = \frac{T}{\varphi_m}",
            r"A_{req} = \frac{T}{f_a}",
            r"F_F = \frac{S_b^2}{E I}",
            r"H_{min} = \max\left( \frac{S}{8}; \; 0.305 \text{ m} \right)",
            r"a_{min} = \min\left( \frac{S}{2}; \; 0.914 \text{ m} \right), \quad S > 1.219 \text{ m}",
            r"P_c = \frac{T}{r_c}",
        ],
    },
    "mechanical/G-7684": {
        "group": "steel-beams",
        "slug": "g-7684-king-post-strengthened-beam",
        "featured_case": "G-7684-V1",
        "guidance": (
            "Enter the load that the bare beam carries before the rods are tightened as dead load. All other loads act on the beam with its tie."
        ),
        "formulas_latex": [
            r"l = \sqrt{a^2 + h^2}, \quad s = \frac{h}{l}, \quad c = \frac{a}{l}",
            r"D_b = \frac{s^2}{E I} \left( \frac{2 a^3}{3} + a^2 (L - 2 a) \right)",
            r"D_a = \frac{c^2 L}{E A}",
            r"D_t = \frac{2 l + c^2 (L - 2 a)}{E_t A_t}",
            r"B = \frac{w_2 a (L^3 - 2 a^2 L + a^3)}{12} + \frac{P a (3 L^2 - 4 a^2)}{24}",
            r"X = \frac{s B}{E I (D_b + D_a + D_t)}, \quad T = T_0 + X",
            r"M(x) = \frac{(w_1 + w_2) x (L - x)}{2} + \frac{P x}{2} - T s \min(x; a)",
            r"N_b = T c, \quad f_B = \frac{N_b}{A} + \frac{\max |M|}{S}",
            r"V_p = 2 T s \text{ (one post)}, \quad T s \text{ (two posts)}",
        ],
    },
    "mechanical/G-7685": {
        "group": "steel-systems",
        "slug": "g-7685-cantilever-sign-fatigue",
        "featured_case": "G-7685-V1",
        "guidance": (
            "Enter each sign, each signal head and each piece of the arm as a row. Put the 3.7 m strip above the truck lane in a row of its own when its centre differs from that of the sign."
        ),
        "formulas_latex": [
            r"P_G = 21\,\text{psf} \cdot I_F, \quad F_G = P_G \sum A_g",
            r"P_{NW} = 5.2\,\text{psf} \cdot I_F, \quad F_{NW} = P_{NW} \sum C_d A_f",
            r"P_{TG} = 18.8\,\text{psf} \cdot I_F, \quad F_{TG} = P_{TG} \sum k_h C_d A_u",
            r"k_h = \frac{10\,\text{m} - h}{4\,\text{m}}, \quad 0 \le k_h \le 1",
            r"M = \sum F_i x_i",
            r"f_r = \frac{M_{max}}{S} \le F_{TH}",
        ],
    },
    "mechanical/G-7686": {
        "group": "steel-systems",
        "slug": "g-7686-high-mast-tower-fatigue",
        "featured_case": "G-7686-V1",
        "guidance": (
            "Use the effective projected area from the maker of the lamp ring. It already contains the drag coefficient."
        ),
        "formulas_latex": [
            r"V_m \le 9\,\text{mph}: \quad P_F = 6.5\,\text{psf} \ (L_r \le H), \quad 5.8\,\text{psf} \ (L_r > H)",
            r"9\,\text{mph} < V_m \le 11\,\text{mph}: \quad P_F = 6.5\,\text{psf}; \quad V_m > 11\,\text{mph}: \quad P_F = 7.2\,\text{psf}",
            r"D_t = D - k H, \quad F_L = P_F A_E, \quad F_P = P_F C_d H \frac{D + D_t}{2}",
            r"y = \frac{H}{3} \cdot \frac{D + 2 D_t}{D + D_t}",
            r"M = F_L H + F_P y, \quad f_r = \frac{M}{S}",
            r"S = \frac{\pi (D^4 - (D - 2 t)^4)}{32 D}",
            r"f_b = \frac{4 M}{n D_b A_t} \le 7\,\text{ksi}",
        ],
    },
    "mechanical/G-7687": {
        "group": "steel-joints",
        "slug": "g-7687-anchor-rod-pretension",
        "featured_case": "G-7687-V1",
        "guidance": (
            "Enter the plate thickness, the nut width and the thread pitch to also get the stiffness ratio and the elastic turn."
        ),
        "formulas_latex": [
            r"F = 0.5 f_y A_t \text{ (grade 36)}, \quad 0.6 f_y A_t \text{ (grades 55, 105)}",
            r"T_v = K d F, \quad T_r = 1.1 T_v, \quad F_a = \frac{T_a}{K d}",
            r"\theta = 60^\circ \ (d \le 1.5\,\text{in}), \quad 30^\circ \text{ above (grade 36)}",
            r"\theta = 120^\circ \ (d \le 1.5\,\text{in}), \quad 60^\circ \text{ above (grades 55, 105)}",
            r"l = t_p + 2 t_w, \quad k_r = \frac{A_t E}{l + p}",
            r"a = l \tan 30^\circ",
            r"k_b = \frac{\pi E d \tan 30^\circ}{2 \ln \frac{(a + d_w - d)(d_w + d)}{(a + d_w + d)(d_w - d)}}",
            r"C = \frac{k_r}{k_r + k_b}",
            r"\theta_e = \frac{360^\circ (F - 0.1 f_y A_t)}{p} \left( \frac{1}{k_r} + \frac{1}{k_b} \right)",
        ],
    },
    "mechanical/G-7688": {
        "group": "steel-systems",
        "slug": "g-7688-tunnel-steel-rib",
        "featured_case": "G-7688-V1",
        "guidance": (
            "Enter the radius of the rock surface, not that of the rib. The rib sits inside it by the thickness of the blocks."
        ),
        "formulas_latex": [
            r"\vartheta = \frac{a_b}{2 r_i}, \quad r = r_i - t_B - \frac{X}{2}",
            r"F_B = 2 p S_r \vartheta r_i, \quad N = \frac{F_B}{2 \sin \vartheta}",
            r"M_1 = N r \left( \frac{\sin \vartheta}{\vartheta} - \cos \vartheta \right), \quad M_2 = N r \left( 1 - \frac{\sin \vartheta}{\vartheta} \right)",
            r"f = \max \left( \frac{N \cos \vartheta}{A} + \frac{M_1}{S}; \ \frac{N}{A} + \frac{M_2}{S} \right), \quad S = \frac{2 I}{X}",
            r"g = \vartheta + \sin \vartheta \cos \vartheta",
            r"u = \frac{F_B r}{4 E \sin^2 \vartheta} \left( \frac{g}{A} + \frac{r^2 (g - 2 \sin^2 \vartheta / \vartheta)}{I} \right) + \frac{F_B t_B}{E_B W^2}",
            r"K = \frac{p r_i}{u}, \quad p_{max} = \frac{p f_a}{f}",
        ],
    },
    "mechanical/G-7689": {
        "group": "steel-columns",
        "slug": "g-7689-steel-pile-resistance",
        "featured_case": "G-7689-V1",
        "guidance": (
            "For an H-pile, enter the section values from the table of the maker. For a pipe pile, the diameter and the wall are enough."
        ),
        "formulas_latex": [
            r"d_f = 1.4 \left( \frac{E I_y}{67 s_u} \right)^{0.25} \text{ (clay)}",
            r"d_f = 1.8 \left( \frac{E I_y}{n_h} \right)^{0.2} \text{ (sand)}",
            r"l = L_0 + d_f, \quad r = \sqrt{\frac{I_y}{A_g}}, \quad \lambda = \frac{K l}{r} \le 120",
            r"P_e = \frac{\pi^2 E A_g}{\lambda^2}",
            r"P_{ez} = \left( \frac{\pi^2 E C_w}{(K_z l)^2} + 0.385 E J \right) \frac{A_g}{I_x + I_y}, \quad C_w = \frac{I_y (d - t_f)^2}{4}",
            r"\begin{aligned} P_n &= 0.658^{P_o / P_e} P_o \quad (P_e \ge 0.44 P_o), \\ P_n &= 0.877 P_e \quad (P_e < 0.44 P_o), \quad P_o = F_y A_g \end{aligned}",
            r"P_r = \varphi_c P_n, \quad \varphi_c = 0.60, 0.50 \text{ (H)}, \ 0.70, 0.60 \text{ (pipe)}",
            r"P_{rc} = \varphi P_n, \quad \varphi = 0.70 \text{ (H)}, \ 0.80 \text{ (pipe)}",
            r"M_{ry} = 1.5 F_y S_y, \quad \frac{b_f}{2 t_f} \le 0.38 \sqrt{\frac{E}{F_y}}",
            r"M_{ry} = \left( 1 - \left( 1 - \frac{S_y}{Z_y} \right) \frac{\lambda_f - 0.38 \sqrt{E / F_y}}{0.45 \sqrt{E / F_y}} \right) F_y Z_y",
            r"M_r = F_y Z \ \left( \frac{D}{t} \le \frac{0.07 E}{F_y} \right), \quad \left( \frac{0.021 E t}{D} + F_y \right) S \text{ above}",
            r"V_r = 0.58 F_y d t_w, \quad \sigma_{dr} = 0.9 F_y",
            r"\eta_{PM} = \frac{P_u}{2 P_{rc}} + m \ (P_u < 0.2 P_{rc}), \quad \frac{P_u}{P_{rc}} + \frac{8 m}{9} \text{ above}, \quad m = \frac{M_{ux}}{M_{rx}} + \frac{M_{uy}}{M_{ry}}",
        ],
    },
    "mechanical/G-7690": {
        "group": "steel-beams",
        "slug": "g-7690-blast-steel-beam",
        "featured_case": "G-7690-V1",
        "guidance": (
            "Enter the pressure on the surface and the width that loads the beam. Compare the strain rate in the results with the one behind your dynamic increase factor."
        ),
        "formulas_latex": [
            r"f_{ds} = c a f_y, \quad P = p b",
            r"M_p = \frac{f_{ds} (S + Z)}{2} \ (\mu \le 3), \quad M_p = f_{ds} Z \ (\mu > 3)",
            r"r_u = \frac{k_r M_p}{L^2}, \quad k_r = 8, 12, 16",
            r"K_E = \frac{k_K E I}{L^4}, \quad k_K = \frac{384}{5}, 160, 307",
            r"T_N = 2 \pi \sqrt{\frac{K_{LM} (m_b + m_c b)}{K_E}}, \quad K_{LM} = 0.72, 0.72, 0.715",
            r"\frac{P}{r_u}, \frac{T}{T_N} \rightarrow \mu, t_m, t_E",
            r"X_E = \frac{r_u}{K_E}, \quad X_m = \mu X_E, \quad \tan \Theta = \frac{2 X_m}{L}",
            r"V = k_V r_u \min(1, \mu) L, \quad k_V = 0.5, 0.625, 0.5",
            r"V_p = 0.55 f_{ds} (d - 2 t_f) t_w",
            r"\varepsilon_r = \frac{f_{ds} \min(1, \mu)}{E t_E}",
        ],
    },
    "mechanical/G-7691": {
        "group": "steel-plates",
        "slug": "g-7691-blast-door-plate",
        "featured_case": "G-7691-V1",
        "guidance": ("Enter the clear opening. The plate rests on the frame outside of it."),
        "formulas_latex": [
            r"f_{ds} = c a f_y, \quad M_p = \frac{f_{ds}}{2} \left( \frac{t^2}{6} + \frac{t^2}{4} \right)",
            r"r_u = \frac{8 M_p}{H^2}, \quad K_E = \frac{384 E t^3}{60 H^4}, \quad K_{LM} = 0.72 \text{ (two edges)}",
            r"r_u = \frac{5 M_p}{x^2} = \frac{8 M_p (3 L - x)}{H^2 (3 L - 4 x)} \text{ (four edges)}",
            r"K_E = \frac{E t^3}{12 (1 - \nu^2) \gamma H^4}",
            r"K_e = 0.63 + 0.16 \left( \frac{L}{H} - 1 \right) \le 0.79",
            r"K_p = \frac{x}{2 L} + \frac{(L - x)(2 L - 3 x)}{L (3 L - 4 x)}, \quad K_{LM} = \frac{K_e + K_p}{2}",
            r"T_N = 2 \pi \sqrt{\frac{K_{LM} (\rho t + m_c)}{K_E}}",
            r"\frac{P}{r_u}, \frac{T}{T_N} \rightarrow \mu, t_m, t_E",
            r"X_m = \frac{\mu r_u}{K_E}, \quad \tan \Theta = \frac{2 X_m}{H}",
            r"V = \frac{r_u H}{2} \text{ (two)}, \quad V = \max \left( \frac{3 r_u x}{5}; \ \frac{3 r_u H (1 - x / L)}{2 (3 - x / L)} \right) \text{ (four)}",
            r"V_p = 0.55 f_{ds} t",
        ],
    },
    "mechanical/G-7692": {
        "group": "steel-combined",
        "slug": "g-7692-blast-beam-column",
        "featured_case": "G-7692-V1",
        "guidance": (
            "Take the axial force and the moments from a dynamic analysis of the frame. Do not multiply them by load factors of static design."
        ),
        "formulas_latex": [
            r"f_{ds} = c a f_y, \quad C_c = \sqrt{\frac{2 \pi^2 E}{f_{ds}}} \ge \lambda = \max \left( \frac{K l}{r} \right)",
            r"s = \frac{\lambda}{C_c}, \quad F_a = \frac{(1 - s^2 / 2) f_{ds}}{5/3 + 3 s / 8 - s^3 / 8}",
            r"P_u = 1.7 A F_a, \quad P_p = A f_{ds}, \quad P_e = \frac{\pi^2 E A}{(K l / r)^2}",
            r"M_p = f_{ds} Z, \quad M_m = M_p \text{ (braced)}",
            r"M_{mx} = \left( 1.07 - \frac{l_y}{r_y} \frac{\sqrt{f_{ds}}}{3160} \right) M_{px} \le M_{px} \text{ (unbraced, ksi)}",
            r"\eta_1 = \frac{P}{P_u} + \frac{C_{mx} M_x}{(1 - P / P_{ex}) M_{mx}} + \frac{C_{my} M_y}{(1 - P / P_{ey}) M_{my}}",
            r"\frac{P}{P_p} \ge 0.15: \ \eta_2 = \frac{P}{P_p} + \frac{M_x}{1.18 M_{px}} + \frac{M_y}{1.18 M_{py}}",
            r"\frac{P}{P_p} < 0.15: \ \eta_2 = \frac{M_x}{M_{px}} + \frac{M_y}{M_{py}}",
        ],
    },
    "mechanical/G-7693": {
        "group": "steel-stability",
        "slug": "g-7693-blast-beam-bracing",
        "featured_case": "G-7693-V1",
        "guidance": (
            "Take the ductility from the dynamic analysis, for example G-7690. For a ductility up to 3, enter the radius of gyration of the compression flange as well."
        ),
        "formulas_latex": [
            r"f_{ds} = c a f_y \text{ (in ksi below)}",
            r"\mu \le 3: \ l_{cr} = r_T \sqrt{\frac{102\,000 \, C_b}{f_{ds}}}",
            r"\mu > 3, \ \frac{M}{M_p} > -0.5: \ l_{cr} = \frac{r_y}{\beta} \left( \frac{1375}{f_{ds}} + 25 \right)",
            r"\mu > 3, \ \frac{M}{M_p} \le -0.5: \ l_{cr} = \frac{1375 r_y}{\beta f_{ds}}, \quad \beta = 0.86 + 0.0974 \mu",
            r"\frac{b_f}{2 t_f} \le 8.5, 8.0, 7.4, 7.0, 6.6, 6.3, 6.0",
            r"\frac{d}{t_w} \le \frac{412}{\sqrt{f_y}} \left( 1 - 1.4 \frac{P}{P_y} \right) \ (P \le 0.27 P_y), \quad \frac{257}{\sqrt{f_y}} \text{ above}",
            r"f = 1.67 \left( \frac{2}{3} - \frac{f_{ds} (l / r_T)^2}{1\,530\,000 \, C_b} \right) f_{ds} \le f_{ds}",
        ],
    },
    "mechanical/G-7694": {
        "group": "steel-cold-formed",
        "slug": "g-7694-blast-steel-panel",
        "featured_case": "G-7694-V1",
        "guidance": ("Take the effective section values from the table of the panel maker, per metre width."),
        "formulas_latex": [
            r"f_{ds} = a c f_y, \quad M_{up} = f_{ds} S_p, \quad M_{un} = f_{ds} S_n",
            r"r_u = \frac{7.2 M_{up}}{L^2} \text{ (single)}, \quad r_u = \frac{3.6 (M_{un} + 2 M_{up})}{L^2} \text{ (continuous)}",
            r"X_E = \frac{k r_u L^4}{E I_{20}}, \quad k = 0.0130, \ 0.0062",
            r"T_N = 2 \pi \sqrt{\frac{0.74 m X_E}{r_u}}",
            r"\frac{P}{r_u}, \frac{T}{T_N} \rightarrow \mu, t_m, t_E",
            r"\tan \Theta = \frac{2 \mu X_E}{L}",
            r"V_e = 0.5 r_u L \text{ or } 0.45 r_u L, \quad V_i = 0.55 r_u L",
            r"f_{dv} = \min \left( 0.5 f_{ds}; \ \frac{190 \sqrt{f_{ds}}}{h / t}; \ \frac{107\,000}{(h / t)^2} \right) \text{ (ksi)}",
            r"Q_e = 1.5 f_{ds} t^2 \left( 4.44 + 0.558 \sqrt{\frac{N_e}{t}} \right) n_w",
            r"Q_i = 1.5 f_{ds} t^2 \left( 6.66 + 1.446 \sqrt{\frac{N_i}{t}} \right) \frac{n_w}{2}",
        ],
    },
    "mechanical/G-7695": {
        "group": "steel-plates",
        "slug": "g-7695-fragment-steel-plate",
        "featured_case": "G-7695-V1",
        "guidance": ("Enter the speed at the plate, which is lower than the speed at the explosion."),
        "formulas_latex": [
            r"\text{in, oz, 1000 ft/s}",
            r"x = C W_f^{0.33} V_s^{1.22}, \quad C = 0.21, \ 0.30",
            r"V_x = \left( \frac{t}{C W_f^{0.33}} \right)^{1 / 1.22}",
            r"V_r = \frac{V_s \sqrt{1 - (V_x / V_s)^2}}{1 + t / d}",
        ],
    },
    "mechanical/G-7696": {
        "group": "steel-systems",
        "slug": "g-7696-blast-frame-mechanisms",
        "featured_case": "G-7696-V1",
        "guidance": (
            "Start with a ratio of 2 for the inner columns and more than 2 for the outer ones. Then change both until a frame mechanism governs."
        ),
        "formulas_latex": [
            r"w_1 = D_1 q_v, \quad w_2 = D_2 q_v, \quad \alpha = \frac{q_h}{q_v}, \quad R_u = \alpha w_2 H",
            r"F = m A_b f_{db} H \cos \gamma, \quad j = (n - 1) \min(C_1; 2)",
            r"b = b_2 = 0 \text{ (pinned)}, \quad b = 2 C + (n - 1) C_1, \ b_2 = b + C \text{ (fixed)}",
            r"M_1 = \frac{w_1 L^2}{16}, \quad M_2 = \frac{\alpha w_1 H^2}{4 (2 C + 1)} \text{ (pinned)}, \ \frac{\alpha w_1 H^2}{4 (3 C + 1)} \text{ (fixed)}",
            r"M_3 = \frac{R_u H / 2 - F}{2 + j + b}",
            r"M_4 = \frac{R_u H / 2 - F + n w_2 L^2 / 4}{4 n + b}",
            r"M_5 = \frac{3 R_u H / 4 - F}{2 C + 1 + j + b_2}",
            r"M_6 = \frac{3 R_u H / 4 - F + (n - 1) w_2 L^2 / 4}{2 C + 4 n - 3 + b_2}",
            r"M_p = \max(M_1, \ldots, M_6), \quad M_o = C M_p, \quad M_i = C_1 M_p",
            r"V_g = \frac{w_1 L}{2}, \quad P_o = \frac{w_1 L}{2} + F_v, \quad P_i = w_1 L + F_v, \quad F_v = A_b f_{db} \sin \gamma",
        ],
    },
    "mechanical/G-7697": {
        "group": "steel-systems",
        "slug": "g-7697-blast-frame-sidesway",
        "featured_case": "G-7697-V1",
        "guidance": (
            "Take the resistance from G-7696 or from a plastic analysis with the sections that you have chosen."
        ),
        "formulas_latex": [
            r"D = \frac{I_g / L}{I_c (0.75 + 0.25 \beta) / H}",
            r"K = \frac{E I_c C_2}{H^3} \left( 1 + (0.7 - 0.1 \beta)(n - 1) \right)",
            r"C_2 = 3.06, 4.65, 6.04 \ (\beta = 0), \quad 26.7, 32.0, 37.3 \ (\beta = 1), \quad D = 0.25, 0.5, 1",
            r"K_L = 0.55 (1 - 0.25 \beta), \quad K_b = \frac{m A_b E \cos^3 \gamma}{L}",
            r"T_N = 2 \pi \sqrt{\frac{m_r + m_w / 3}{K K_L + K_b}}",
            r"\frac{P}{R_u}, \frac{T}{T_N} \rightarrow \mu, t_m",
            r"X_E = \frac{R_u}{K} \text{ or } \frac{R_u}{K K_L + K_b}, \quad \delta = \mu X_E",
            r"\mu_b = \frac{\delta E \cos^2 \gamma}{L f_{db}}, \quad r_b = \frac{\sqrt{L^2 + H^2}}{600}",
        ],
    },
    "mechanical/G-7698": {
        "group": "steel-beams",
        "slug": "g-7698-inclined-blast-beam",
        "featured_case": "G-7698-V1",
        "guidance": (
            "For a purlin on a sloped roof, the angle is that between the normal of the roof and the web. A small angle already costs much strength."
        ),
        "formulas_latex": [
            r"\tan \alpha = \frac{I_x}{I_y} \tan \varphi, \quad S_x = \frac{2 I_x}{d}, \quad S_y = \frac{2 I_y}{b_f}",
            r"S = \frac{S_x S_y}{S_y \cos \varphi + S_x \sin \varphi}",
            r"Z = \min_{\psi} \frac{\int |y \cos \psi - x \sin \psi| \, dA}{\cos(\psi - \varphi)}",
            r"M_p = \frac{c a f_y (S + Z)}{2}, \quad r_u = \frac{8 M_p}{L^2}, \quad P = p b",
            r"K_E = \frac{384 E}{5 L^4} \left( \left( \frac{\cos \varphi}{I_x} \right)^2 + \left( \frac{\sin \varphi}{I_y} \right)^2 \right)^{-1/2}",
            r"T_N = 2 \pi \sqrt{\frac{0.72 (m_b + m_c b)}{K_E}}, \quad X_E = \frac{r_u}{K_E}",
            r"\frac{P}{r_u}, \frac{T}{T_N} \rightarrow \mu, t_m, t_E",
            r"X_m = \mu X_E, \quad \tan \Theta = \frac{2 X_m}{L}",
            r"V = \frac{r_u \min(1, \mu) L}{2}, \quad V_p = 0.55 f_{ds} (d - 2 t_f) t_w, \quad f_{ds} = c a f_y",
        ],
    },
    "mechanical/G-7699": {
        "group": "steel-systems",
        "slug": "g-7699-blast-steel-joist",
        "featured_case": "G-7699-V1",
        "guidance": (
            "Look first at what limits the table load of the joist. One that is limited by its end reaction must stay elastic."
        ),
        "formulas_latex": [
            r"f_{ds} = c a f_y, \quad m = m_b + m_c b, \quad P = p b",
            r"r_u = 1.7 a c (w_s - m g)",
            r"K_E = \frac{384 E I}{5 L^4}, \quad T_N = 2 \pi \sqrt{\frac{K_{LM} m}{K_E}}, \quad K_{LM} = 0.72 \text{ or } 0.78",
            r"\frac{P}{r_u}, \frac{T}{T_N} \rightarrow \mu, t_m, t_E",
            r"X_m = \mu \frac{r_u}{K_E}, \quad \tan \Theta = \frac{2 X_m}{L}, \quad V = \frac{\min(1; \mu) r_u L}{2}",
            r"N = \frac{\min(1; \mu) r_u L^2}{8 d}, \quad N_r = \frac{r_r L^2}{8 d}",
            r"C_c = \sqrt{\frac{2 \pi^2 E}{f_{ds}}} \ge \lambda, \quad s = \frac{\lambda}{C_c}",
            r"F_a = \frac{(1 - s^2 / 2) f_{ds}}{5/3 + 3 s / 8 - s^3 / 8}, \quad N_t = 1.7 A_t F_a, \quad N_b = 1.7 A_b F_a",
            r"\lambda_t = \frac{l}{r_t}, \quad \lambda_b = \max \left( \frac{l}{r_x}; \frac{l_b}{r_y} \right)",
            r"M_t = \frac{\min(1; \mu) r_u l^2}{12}, \quad M_m = f_{ds} Z_t \min \left( 1; 1.07 - \frac{\lambda_t \sqrt{f_{ds}}}{3160} \right)",
            r"\eta_t = \frac{N}{N_t} + \frac{0.85 M_t}{(1 - N / N_e) M_m}, \quad N_e = \frac{\pi^2 E A_t}{\lambda_t^2}",
        ],
    },
    "mechanical/G-7700": {
        "group": "steel-plates",
        "slug": "g-7700-blast-door-stiffener",
        "featured_case": "G-7700-V1",
        "guidance": (
            "Choose the plate thickness with G-7691 first. Then size the stiffeners and the edge members here."
        ),
        "formulas_latex": [
            r"A_i, y_i, I_i \ (i = p, w, f)",
            r"y = \frac{\sum A_i y_i}{\sum A_i}, \quad I = \sum \left( I_i + A_i (y_i - y)^2 \right), \quad S = \frac{I}{\max(y; h_t - y)}",
            r"Z = \int |z - y_p| \, dA",
            r"\mu \le 3: M_p = \frac{c a f_y (S + Z)}{2}, \quad \mu > 3: M_p = c a f_y Z",
            r"r_u = \frac{8 M_p}{L^2}, \quad P = p b",
            r"m = \rho (h t_w + b_f t_f + t_p b) + m_c b",
            r"K_E = \frac{384 E I}{5 L^4}, \quad T_N = 2 \pi \sqrt{\frac{0.72 m}{K_E}}",
            r"\frac{P}{r_u}, \frac{T}{T_N} \rightarrow \mu, t_m, t_E",
            r"X_m = \mu \frac{r_u}{K_E}, \quad \tan \Theta = \frac{2 X_m}{L}, \quad V = \frac{\min(1; \mu) r_u L}{2}",
            r"V_p = 0.55 f_{ds} h t_w, \quad q_w = \frac{V b_p t_p (y - t_p / 2)}{I}",
        ],
    },
    "mechanical/G-7701": {
        "group": "steel-systems",
        "slug": "g-7701-collapse-tie-forces",
        "featured_case": "G-7701-V1",
        "guidance": (
            "Start with the slab: the reinforcement over the steel deck usually carries the internal and edge ties. The columns need splices for the vertical tie."
        ),
        "formulas_latex": [
            r"w_F = 1.2 D + 0.5 L, \quad w_{Fp} = w_F + \frac{1.2 f}{L_p}, \quad L_p = 0.914 \text{ m}",
            r"F_1 = 3 w_F L_1, \quad F_2 = 3 w_F L_2",
            r"F_{p1} = 6 w_{Fp} L_1 L_p, \quad F_{p2} = 6 w_{Fp} L_2 L_p",
            r"F_v = w_F A + 1.2 f l_f, \quad F_b = \max(F_1; F_2) s",
            r"s_1 = 0.2 L_2, \quad s_2 = 0.2 L_1",
            r"\eta = \max \left( \frac{\max(F_1; F_2)}{R_i}; \frac{\max(F_{p1}; F_{p2})}{R_p} \right)",
        ],
    },
    "mechanical/G-7702": {
        "group": "steel-joints",
        "slug": "g-7702-collapse-connection-static",
        "featured_case": "G-7702-V1",
        "guidance": (
            "Remove one column in an elastic frame model and read the moment and shear at the connection for unfactored dead and live load."
        ),
        "formulas_latex": [
            r"m = m_a - m_b d",
            r"m_{LIF} = \min(m; m_o)",
            r"\Omega_{LD} = 0.9 m_{LIF} + 1.1, \quad \Omega_{LF} = 2",
            r"Q_{UD} = \Omega_{LD} (\gamma M_D + 0.5 M_L) + M_o, \quad M_c = \varphi m Q_{CE}",
            r"Q_{UF} = \Omega_{LF} (\gamma V_D + 0.5 V_L) + V_o",
            r"\eta_M = \frac{Q_{UD}}{M_c}, \quad \eta_V = \frac{Q_{UF}}{V_c}",
        ],
    },
    "mechanical/G-7703": {
        "group": "steel-systems",
        "slug": "g-7703-lost-column-frame",
        "featured_case": "G-7703-V1",
        "guidance": (
            "Use it to size the beams of a moment frame before you build the full model for the loss of a column."
        ),
        "formulas_latex": [
            r"\theta_a = a - b d",
            r"\theta_y = \frac{f_{ye} Z \max(L_1; L_2)}{6 E I}, \quad \rho = \min \left( \frac{\theta_a}{\theta_y}; \rho_o \right)",
            r"\Omega_N = 1.08 + \frac{0.76}{\rho + 0.83}",
            r"G_N = \Omega_N (\gamma D + 0.5 L)",
            r"M_h = \varphi \min(f_{ye} Z; M_c)",
            r"w_p = \frac{4 M_h}{L_1 L_2}",
            r"\delta_a = (\theta_a + \theta_y) \min(L_1; L_2)",
            r"V = \frac{G_N \max(L_1; L_2)}{2} + \frac{2 M_h}{\min(L_1; L_2)}",
            r"\eta = \frac{G_N}{w_p}, \quad \eta_{\theta} = \frac{\theta_p}{\theta_a}",
        ],
    },
    "mechanical/G-7704": {
        "group": "steel-columns",
        "slug": "g-7704-enhanced-local-resistance",
        "featured_case": "G-7704-V1",
        "guidance": (
            "Check the shear in the direction out of the facade. For a column that bends about its weak axis, enter the two flanges as the web."
        ),
        "formulas_latex": [
            r"M_p = f_{ye} Z, \quad q = \frac{k M_p}{H^2}",
            r"(k; s) = (8; 0.5), \ (12; 0.625), \ (16; 0.5)",
            r"q_r = q \ \text{(II, III)}, \quad q_r = \max \left( q; \frac{2 k f_{ye} Z_g}{H^2} \right) \ \text{(IV)}",
            r"V_u = s q_r H, \quad V_2 = (1 - s) q_r H, \quad V_n = 0.6 f_{ye} h t_w",
            r"t = \frac{k s Z / H - 0.6 h t_w}{0.6 h - k s h^2 / (4 H)}",
        ],
    },
    "mechanical/G-7705": {
        "group": "steel-cold-formed",
        "slug": "g-7705-strap-shear-panel",
        "featured_case": "G-7705-V1",
        "guidance": (
            "Start here for a strap-braced stud wall. The greatest shear from this page loads the columns, the strap ends and the anchors."
        ),
        "formulas_latex": [
            r"A_s = n_s b_s t_s, \quad \cos \alpha = \frac{W}{\sqrt{H^2 + W^2}}, \quad \sin \alpha = \frac{H}{\sqrt{H^2 + W^2}}",
            r"Q_{sy} = A_s F_{sy} \cos \alpha, \quad V_d = \varphi Q_{sy}, \quad V = V_x + Q_t",
            r"\delta_{sy} = \frac{F_{sy}}{E} \cdot \frac{H^2 + W^2}{W}, \quad k_s = \frac{Q_{sy}}{\delta_{sy}}",
            r"\delta_{xe} = \delta_{sy} \frac{V}{Q_{sy}}, \quad \Delta = \frac{C_d \delta_{xe}}{I}",
            r"\begin{aligned} \theta &= \frac{P_x \Delta}{V H C_d}, \quad \theta_m = \min \left( 0.25; \frac{0.5}{C_d} \right) \\ &\theta > 0.1 \text{: } \Delta / (1 - \theta) \end{aligned}",
            r"\eta_V = \frac{V}{V_d}, \quad \eta_D = \frac{\Delta}{r H}",
            r"V_{ym} = A_s F_{ym} \cos \alpha, \quad V_{um} = A_s F_{um} \cos \alpha",
        ],
    },
    "mechanical/G-7706": {
        "group": "steel-cold-formed",
        "slug": "g-7706-strap-panel-column",
        "featured_case": "G-7706-V1",
        "guidance": (
            "Take the section values of the stud pack from the maker or from a section calculation, with the bending in the plane of the wall first."
        ),
        "formulas_latex": [
            r"A_s = n_s b_s t_s, \quad \cos \alpha = \frac{W}{\sqrt{H^2 + W^2}}, \quad \sin \alpha = \frac{H}{\sqrt{H^2 + W^2}}",
            r"P_u = \frac{G}{2} + A_s F_{um} \sin \alpha, \quad V_a = A_s F_{um} \cos \alpha - V_c \ge 0",
            r"\begin{aligned} F_e &= \frac{\pi^2 E}{(K H / r)^2}, \quad F_n = 0.658^{F_{cy} / F_e} F_{cy} \\ F_n &= 0.877 F_e \quad (F_{cy} / F_e > 2.25) \end{aligned}",
            r"w = d_s - 4 t_c, \quad \lambda = 0.526 \frac{w}{t_c} \sqrt{\frac{F_n}{E}}",
            r"\begin{aligned} b &= w - d_h \quad (\lambda \le 0.673) \\ b &= \frac{w (1 - 0.22 / \lambda - 0.8 d_h / w)}{\lambda} \quad (\lambda > 0.673) \end{aligned}",
            r"\begin{aligned} A_e &= A_c - n t_c (w - b), \quad P_d = 0.85 A_e F_n \\ V_c &= 0.6 F_{cy} h_c n_s t_c \end{aligned}",
            r"\delta_m = \frac{F_{ym}}{E} \cdot \frac{H^2 + W^2}{W}, \quad M_a = \frac{6 E I_c \delta_m}{H^2} + P_u \delta_m",
            r"M_n = \frac{F_{cy} I_c}{h_c - c}, \quad \eta_N = \frac{P_u}{P_d}, \quad \eta_M = \frac{P_u}{F_{cy} A_c} + \frac{M_a}{M_n}",
            r"V_m = \frac{2 F_{cy} I_c}{H c}, \quad q = \frac{V_m A_1 y_1}{I_c}, \quad s_w = \frac{1.5 \cdot 0.55 \, t_c F_{cu} L_w}{q}",
        ],
    },
    "mechanical/G-7707": {
        "group": "steel-cold-formed",
        "slug": "g-7707-strap-panel-connection",
        "featured_case": "G-7707-V1",
        "guidance": (
            "Count first with the screw data of the maker, then draw the pattern and enter the net areas along the line where the strap would tear."
        ),
        "formulas_latex": [
            r"P_{um} = n_s b_s t_s F_{um}, \quad P_y = n_s b_s t_s F_{sy}",
            r"\begin{aligned} P_b &= 2.7 d \min(t_s F_{su}; t_c F_{cu}) \\ P_a &= \min \left( 4.2 \sqrt{t_c^3 d} \, F_{cu}; P_b \right) \end{aligned}",
            r"P_{ns} = P_a + (P_b - P_a) \frac{t_c / t_s - 1}{1.5}, \quad 1 \le \frac{t_c}{t_s} \le 2.5",
            r"\begin{aligned} P_o &= 1.5 t_s d_w F_{su}, \quad P_s = 0.5 \min(P_{ns}; P_o; P_t) \\ n_r &\ge \frac{P_{um}}{n_s P_s} \end{aligned}",
            r"R_n = n_s F_{su} (0.6 A_{nv} + 0.8 A_{ns} + A_{nt}), \quad \varphi_a = \frac{P_y}{R_n}",
            r"P_w = n_s t F_u (\beta L_1 + 0.6 L_2 + 0.505 L_3)",
            r"\begin{aligned} \beta &= 0.6 \left( 1 - \frac{0.01 L_1}{t} \right) \quad (L_1 / t < 25) \\ \beta &= 0.413 \quad (L_1 / t \ge 25) \end{aligned}",
            r"\begin{aligned} \text{screws: } \eta &= \max \left( \frac{P_{um}}{n_s P_s n_1}; \varphi_a \right) \\ \text{welds: } \eta &= \frac{P_y}{P_w} \end{aligned}",
        ],
    },
    "mechanical/G-7708": {
        "group": "steel-cold-formed",
        "slug": "g-7708-strap-panel-anchor",
        "featured_case": "G-7708-V1",
        "guidance": (
            "Raise the plate thickness until the bending uplift is above zero, then see if welds and bolts still hold."
        ),
        "formulas_latex": [
            r"A_s = n_s b_s t_s, \quad \cos \alpha = \frac{W}{\sqrt{H^2 + W^2}}, \quad \sin \alpha = \frac{H}{\sqrt{H^2 + W^2}}",
            r"P_y = A_s F_{ym}, \quad V_u = A_s F_{um} \cos \alpha",
            r"P_v = P_y \sin \alpha - \frac{G}{2}, \quad a = d_c - k - \frac{s_n}{2}",
            r"M_A = \frac{0.9 F_{ay} b_c (t_a^2 + t_p^2)}{4}, \quad P_M = \frac{2 M_A}{a} - \frac{P_v}{2}",
            r"P_e = \frac{P_y e}{h_c + t_a + k}, \quad P_c = P_M - P_e",
            r"\begin{aligned} P_A &= 0.6 t_c b_c F_{cu} + 0.55 \beta t_c L_v F_{cu} \\ \beta &= 1.5 \ (t_w \ge 2 t_c), \quad \beta = 0.75 \ (t_w < 2 t_c) \end{aligned}",
            r"\eta_w = \frac{P_v / 2 + P_M}{P_A}, \quad \eta_V = \frac{A_s F_{um} \cos \alpha}{V_c + 1.2 F_{ay} b_c t_a}",
            r"T_b = \frac{(\max(P_c; 0) + P_e + P_v / 2) (l_a - t_a / 2)}{(l_a - d_c) \, n / 2}",
            r"\eta_v = \frac{A_s F_{um} \cos \alpha}{0.75 n F_v A_b}, \quad \eta_t = \frac{T_b}{0.75 F_t A_b}, \quad A_b = \frac{\pi d_b^2}{4}",
            r"A_n = \sqrt{2} \pi l_b^2, \quad n = 4: \ A_n \le \frac{l_b (\pi l_b + 2 s_b)}{\sqrt{2}}",
            r"N_c = 4 \cdot 0.85 \sqrt{f_c} A_n, \quad m = d_b \sqrt{\frac{F_t}{73 \sqrt{f_c}}}",
            r"\eta_c = \frac{T_b}{N_c}",
        ],
    },
    "mechanical/G-7709": {
        "group": "steel-cold-formed",
        "slug": "g-7709-veneer-stud-wall",
        "featured_case": "G-7709-V1",
        "guidance": (
            "Deflection governs most of these walls. Choose the stud for L/600 first, then read the capacity that the anchors need."
        ),
        "formulas_latex": [
            r"M_s = \frac{W_d s L^2}{8}, \quad M_a = \frac{k_w F_y S_x}{1.67}",
            r"\delta = \frac{5 W_d s L^4}{384 E_s I_s}, \quad \delta_a = \frac{L}{600}",
            r"W_{cr} = 0.001644 \left( \frac{t_n}{L} \right)^2, \quad I_b = \frac{s t_b^3}{12}",
            r"W_{tot} = W_{cr} \frac{E_b I_b + E_s I_s}{E_b I_b}",
            r"W_{tot} \le W_d \text{: } A_{max} = \frac{W_{cr} L s}{2}",
            r"W_{tot} > W_d \text{: } A_{max} = \frac{W_d L s}{2} \cdot \frac{E_b I_b}{E_b I_b + E_s I_s}",
            r"A_{seis} = 2 S_{DS} V_w A_r",
            r"\begin{aligned} A_{cap} &= 1.25 \max(A_{max}; A_{seis}) \quad (K \le 350 \text{ N/mm}) \\ A_{cap} &= 2 \max(A_{max}; A_{seis}) \quad (K > 350 \text{ N/mm}) \end{aligned}",
        ],
    },
    "mechanical/G-7710": {
        "group": "steel-cold-formed",
        "slug": "g-7710-slip-track",
        "featured_case": "G-7710-V1",
        "guidance": (
            "Take the gap from the deflection of the floor above plus some reserve. A double track is worth it when the gap is large."
        ),
        "formulas_latex": [
            r"\text{single: } b_e = \min \left( s; W_s + \frac{2 (e + D)}{\tan 30^\circ} \right)",
            r"\text{double: } b_e = s",
            r"t_r = \sqrt{\frac{7.5338 P e}{F_y b_e}} \ge t_s",
            r"P_a = \frac{t^2 F_y b_e}{7.5338 e}, \quad \eta = \frac{P}{P_a}",
        ],
    },
    "mechanical/G-7711": {
        "group": "steel-cold-formed",
        "slug": "g-7711-joist-floor-walking",
        "featured_case": "G-7711-V1",
        "guidance": (
            "Use it in the first layout of a floor in a house. A thicker board often helps as much as a deeper joist."
        ),
        "formulas_latex": [
            r"\delta_1 = \frac{F L^3}{48 E I}, \quad F = 1.134 \text{ kN}",
            r"D_x = \frac{E_c t^3}{12}, \quad D_y = \frac{E I}{S}, \quad x_o = 1.06 \left( \frac{D_x}{D_y} \right)^{0.25} L",
            r"N_e = 1 + 2 \sum_{x_i < x_o} \cos \frac{\pi x_i}{2 x_o}, \quad x_i = i S",
            r"\delta_o = \frac{\delta_1}{N_e}",
            r"y_c = \frac{37.32}{L^{1.3}} \ \text{(inches)}",
            r"\eta = \frac{\delta_o}{y_c}",
        ],
    },
    "mechanical/G-7712": {
        "group": "steel-cold-formed",
        "slug": "g-7712-stud-wall-brace",
        "featured_case": "G-7712-V1",
        "guidance": (
            "Use it for the walls of a light steel building where wind and earthquake are small and the gravity load still has to stay upright."
        ),
        "formulas_latex": [
            r"L = \sqrt{B^2 + h^2}, \quad F_{br} = \frac{0.004 P L}{B}",
            r"A_b = \frac{C P L^3}{E h B^2}, \quad C = 4 \ \text{(ASD)}, \ 2.67 \ \text{(LRFD)}",
            r"F = F_{br} + \frac{H L}{B}",
            r"A_s = \frac{F}{f_d}, \quad A_r = \max(A_b; A_s), \quad \eta = \frac{A_r}{A}",
        ],
    },
    "mechanical/G-7713": {
        "group": "steel-systems",
        "slug": "g-7713-elevator-guide-rail",
        "featured_case": "G-7713-V1",
        "guidance": (
            "Check both directions of the rail. The direction toward one rail often governs for stress, the other for deflection."
        ),
        "formulas_latex": [
            r"P = \frac{2}{3} c F_p",
            r"M = \frac{P s}{4}, \quad \sigma = \frac{M}{S_r}",
            r"\delta_r = \frac{P s^3}{48 E I_r} \le 12.7 \text{ mm}",
            r"\delta_b = \frac{P a^3}{3 E I_b} \le 6.4 \text{ mm}",
            r"\eta_f = \frac{\sigma}{f_b}, \quad \eta_r = \frac{\delta_r}{12.7 \text{ mm}}, \quad \eta_b = \frac{\delta_b}{6.4 \text{ mm}}",
            r"\begin{aligned} n_s &= 0 \ (s \le 3.0 \text{ m}), \quad n_s = 1 \ (s \le 4.3 \text{ m}) \\ n_s &= 2 \ (s > 4.3 \text{ m}) \end{aligned}",
        ],
    },
    "mechanical/G-7714": {
        "group": "steel-systems",
        "slug": "g-7714-steel-pole-class",
        "featured_case": "G-7714-V1",
        "guidance": (
            "Run it once for each load case. Extreme wind often governs in the end, although the district loads carry larger factors."
        ),
        "formulas_latex": [
            r"d = d_e \ \text{or} \ 0.1 L + 0.61 \text{ m}, \quad x_g = L - d, \quad x_f = 0.93 L",
            r"M_w(x) = \sum_{x_i < x} F_i (x - x_i)",
            r"M(x) = M_w(x) + W_p (x - x_p) + M_v + p M_w(x_g)",
            r"P_r = \max_{x = x_g, x_f} \frac{M(x)}{x - 0.61 \text{ m}}",
            r"x_i > 1.52 \text{ m: } P_r \ge \frac{(1 + p) M_w(x_i)}{x_i - 0.61 \text{ m}}",
            r"M_t = (1 + p) M_w(1.52 \text{ m}), \quad P_e = k_w P_w, \quad P_r \ge P_e",
            r"\eta = \frac{P_r}{P_S} \le 1, \quad \eta_t = \frac{M_t}{M_S} \le 1",
            r"\delta_a = 0.15 x_f",
        ],
    },
    "mechanical/G-7715": {
        "group": "steel-plates",
        "slug": "g-7715-diagonal-tension-web",
        "featured_case": "G-7715-V1",
        "guidance": (
            "Enter the shear at working or factored level, because the share of diagonal tension grows with the load and results do not scale."
        ),
        "formulas_latex": [
            r"\tau = \frac{V}{h_e t}, \quad k = \tanh\left(0.5 \log_{10} \frac{\tau}{\tau_c}\right), \quad k = 0 \text{ if } \tau \le \tau_c",
            r"\tau_c = k_s E \left(\frac{t}{s}\right)^2 \left[R_1 + \frac{R_2 - R_1}{2} \left(\frac{s}{l}\right)^3\right]",
            r"k_s = \frac{\pi^2 (5.34 + 4 (s/l)^2)}{12 (1 - \nu^2)}",
            r"A_e = \frac{A_U}{1 + (e/\rho)^2}, \quad r_U = \frac{A_e}{d t} + 0.5 (1 - k)",
            r"r_F = \frac{2 A_F}{h_e t} + 0.5 (1 - k)",
            r"\sigma_U = \frac{k \tau \tan \alpha}{r_U}, \quad \sigma_F = \frac{k \tau \cot \alpha}{r_F}, \quad P_U = \sigma_U A_e",
            r"\tan^2 \alpha = \frac{E \varepsilon + \sigma_F}{E \varepsilon + \sigma_U}",
            r"E \varepsilon = \tau \left[\frac{2 k}{\sin 2\alpha} + (1 - k)(1 + \nu) \sin 2\alpha\right]",
            r"\sigma_m = \sigma_U \left[1 + (1 - k)\left(0.78 - 0.65 \min\left(1, \frac{d}{h_U}\right)\right)\right]",
            r"\lambda_U = \frac{h_U}{\rho \sqrt{1 + k^2 (3 - 2 d/h_U)}} \text{ (pairs)}",
            r"\lambda_U = \frac{h_U}{2 \rho} \text{ (one side)}, \quad \sigma_E = \frac{\pi^2 E}{\lambda_U^2}",
            r"\sigma_1 = \left[\frac{2 k \tau}{\sin 2\alpha} + \tau (1 - k) \sin 2\alpha\right] (1 + k C_2)",
            r"\begin{aligned} \sigma_2 &= -\tau (1 - k) \sin 2\alpha \, (1 + k C_2) \\ \sigma_v &= \sqrt{\sigma_1^2 - \sigma_1 \sigma_2 + \sigma_2^2} \end{aligned}",
            r"q_R = \frac{V}{h_e} (1 + 0.414 k), \quad M_F = \frac{k V d^2 \tan \alpha}{12 h_e}",
            r"\frac{1}{g} = 1 - k + \frac{k}{2 (1 + \nu)} \left(\frac{4}{\sin^2 2\alpha} + \frac{\tan^2 \alpha}{r_U} + \frac{\cot^2 \alpha}{r_F}\right)",
            r"\omega_d = 0.7 d \sqrt[4]{\frac{t}{h_e I_s}}",
        ],
    },
    "mechanical/G-7716": {
        "group": "steel-plates",
        "slug": "g-7716-gate-skin-plate",
        "featured_case": "G-7716-V1",
        "guidance": (
            "Take the lowest panel first, where the water pressure is largest. Upper panels can keep the same plate with a wider spacing."
        ),
        "formulas_latex": [
            r"p_u = \gamma p + p_t, \quad \sigma_L = \alpha \phi f_y",
            r"b = \min(S, s), \quad a = \max(S, s)",
            r"t_n = b \sqrt{\frac{0.5 p_u}{\sigma_L \left(1 + 0.623 (b/a)^6\right)}}, \quad \eta_p = \left(\frac{t_n}{t}\right)^2",
            r"\delta = \frac{0.0284 p b^4}{E t^3 \left(1 + 1.056 (b/a)^5\right)}, \quad \eta_d = \frac{\delta}{0.4 t}",
            r"c = \frac{b}{2}, \quad q = 2 c p_u, \quad f = \frac{S}{2} - c, \quad V_i = q \left(\frac{c}{2} + f\right)",
            r"M_i = \frac{V_i G}{2} - \frac{q c}{2} \left(f + \frac{c}{3}\right) - \frac{q f^2}{2}",
            r"b_e = \min\left(s, \frac{2 t \cdot 95}{\sqrt{f_y}}\right), \quad f_y \text{ in ksi}",
            r"M_r = \alpha \phi f_y W, \quad \eta_i = \frac{M_i}{M_r}",
        ],
    },
    "mechanical/G-7717": {
        "group": "steel-systems",
        "slug": "g-7717-miter-gate-girder",
        "featured_case": "G-7717-V1",
        "guidance": (
            "Move the work line towards the neutral axis to raise the moment, or towards the lower side to lower it. The thrust stays nearly the same."
        ),
        "formulas_latex": [
            r"V = \frac{w L}{2}, \quad H = \frac{V}{m}, \quad N = H + w d_w, \quad R = \sqrt{V^2 + H^2}",
            r"M_1 = \left| \frac{w L^2}{8} - H e - w d_w \left(e - \frac{d_w}{2}\right) \right|",
            r"\lambda = \max\left(\frac{L}{r_x}, \frac{K_y L_b}{r_y}\right), \quad \lambda_c = \frac{\lambda}{\pi} \sqrt{\frac{f_y}{E}}",
            r"F_c = 0.658^{\lambda_c^2} f_y \ (\lambda_c \le 1.5), \quad F_c = \frac{0.877}{\lambda_c^2} f_y \ (\lambda_c > 1.5)",
            r"N_d = \alpha \phi_c F_c A, \quad M_d = \alpha \phi f_y Z",
            r"N_e = \frac{\pi^2 E A}{(L/r_x)^2}, \quad B_1 = \frac{1}{1 - N/N_e}, \quad M = B_1 M_1",
            r"\eta = \frac{N}{N_d} + \frac{8}{9} \frac{M}{M_d}, \quad \frac{N}{N_d} \ge 0.2",
            r"\eta = \frac{N}{2 N_d} + \frac{M}{M_d}, \quad \frac{N}{N_d} < 0.2",
            r"\eta_v = \frac{V}{\alpha \phi \cdot 0.6 f_y A_w}",
        ],
    },
    "mechanical/G-7718": {
        "group": "steel-systems",
        "slug": "g-7718-brb-adjusted-strength",
        "featured_case": "G-7718-V1",
        "guidance": (
            "Use the smallest core yield stress to size the core and the largest one for the forces on the rest of the frame. For the beam of a V-braced frame go on with mechanical/G-7727."
        ),
        "formulas_latex": [
            r"A_n = \frac{P_u}{\phi F_1}, \quad P_d = \phi F_1 A_c, \quad \eta = \frac{A_n}{A_c}",
            r"\theta_d = \frac{D}{h}, \quad \theta_e = \max(0.02, 2 \theta_d)",
            r"\varepsilon = \frac{\theta \sin 2\alpha}{2 Y}, \quad \theta = \theta_d \text{ or } \theta_e",
            r"D_b = \theta_e h \cos \alpha, \quad L_w = \frac{h}{\sin \alpha}, \quad \mu = \frac{\varepsilon_e E}{F_1}",
            r"T = \omega F_2 A_c, \quad C = \beta T, \quad P_c = \frac{C}{\alpha_s}, \quad \alpha_s = 1.0 \text{ (LRFD)}, \ 1.5 \text{ (ASD)}",
            r"V_b = (C - T) \sin \alpha, \quad V_s = (C + T) \cos \alpha",
            r"k = \frac{K_F E A_c}{L_w}, \quad k_h = k \cos^2 \alpha",
        ],
    },
    "mechanical/G-5011": {
        "group": "steel-plates",
        "slug": "g-5011-gb-web-stresses",
        "featured_case": "G-5011-V1",
        "guidance": (
            "Use this to see which stress makes a web panel weak. Closer stiffeners raise the shear and the local critical stress, but not the bending one."
        ),
        "formulas_latex": [
            r"\varepsilon_k = \sqrt{235/f_y}",
            r"\lambda_{n,b} = \frac{2 h_c}{177 t_w \varepsilon_k} \text{ (restrained)}, \quad \frac{2 h_c}{138 t_w \varepsilon_k} \text{ (free)}",
            r"\sigma_{cr} = \begin{cases} f & \lambda_{n,b} \le 0.85 \\ (1 - 0.75(\lambda_{n,b} - 0.85)) f & \lambda_{n,b} \le 1.25 \\ 1.1 f/\lambda_{n,b}^2 & \lambda_{n,b} > 1.25 \end{cases}",
            r"\lambda_{n,s} = \frac{h_0/t_w}{37 \eta \varepsilon_k \sqrt{4 + 5.34 (h_0/a)^2}}, \quad a \le h_0",
            r"\lambda_{n,s} = \frac{h_0/t_w}{37 \eta \varepsilon_k \sqrt{5.34 + 4 (h_0/a)^2}}, \quad a > h_0",
            r"\tau_{cr} = \begin{cases} f_v & \lambda_{n,s} \le 0.8 \\ (1 - 0.59(\lambda_{n,s} - 0.8)) f_v & \lambda_{n,s} \le 1.2 \\ 1.1 f_v/\lambda_{n,s}^2 & \lambda_{n,s} > 1.2 \end{cases}",
            r"\lambda_{n,c} = \frac{h_0/t_w}{28 \varepsilon_k \sqrt{10.9 + 13.4 (1.83 - a/h_0)^3}}, \quad a \le 1.5 h_0",
            r"\lambda_{n,c} = \frac{h_0/t_w}{28 \varepsilon_k \sqrt{18.9 - 5 a/h_0}}, \quad a > 1.5 h_0",
            r"\sigma_{c,cr} = \begin{cases} f & \lambda_{n,c} \le 0.9 \\ (1 - 0.79(\lambda_{n,c} - 0.9)) f & \lambda_{n,c} \le 1.2 \\ 1.1 f/\lambda_{n,c}^2 & \lambda_{n,c} > 1.2 \end{cases}",
        ],
    },
    "mechanical/G-5012": {
        "group": "steel-plates",
        "slug": "g-5012-gb-web-panel",
        "featured_case": "G-5012-V1",
        "guidance": (
            "Check the panel with the largest moment and the panel next to the support. If the bending part is large, add a longitudinal stiffener. If the shear part is large, move the stiffeners closer."
        ),
        "formulas_latex": [
            r"\eta_w = \left(\frac{\sigma}{\sigma_{cr}}\right)^2 + \left(\frac{\tau}{\tau_{cr}}\right)^2 + \frac{\sigma_c}{\sigma_{c,cr}} \le 1",
            r"\tau = \frac{V}{h_0 t_w}",
            r"\sigma_{cr}, \tau_{cr}, \sigma_{c,cr}: \text{see G-5011}",
        ],
    },
    "mechanical/G-5013": {
        "group": "steel-plates",
        "slug": "g-5013-gb-longitudinal-stiffener-panels",
        "featured_case": "G-5013-V1",
        "guidance": (
            "Use this for deep crane girders and plate girders. Place the longitudinal stiffener about a fifth to a quarter of the web depth below the compressed edge."
        ),
        "formulas_latex": [
            r"\eta_1 = \frac{\sigma}{\sigma_{cr1}} + \left(\frac{\sigma_c}{\sigma_{c,cr1}}\right)^2 + \left(\frac{\tau}{\tau_{cr1}}\right)^2 \le 1",
            r"\lambda_{n,b1} = \frac{h_1}{75 t_w \varepsilon_k} \text{ (restrained)}, \quad \frac{h_1}{64 t_w \varepsilon_k} \text{ (free)}",
            r"\lambda_{n,c1} = \frac{h_1}{56 t_w \varepsilon_k} \text{ (restrained)}, \quad \frac{h_1}{40 t_w \varepsilon_k} \text{ (free)}",
            r"\text{short stiffeners: } \lambda_{n,c1} = \frac{a_1}{87 t_w \varepsilon_k} \text{ (restrained)}, \quad \frac{a_1}{73 t_w \varepsilon_k} \text{ (free)}",
            r"a_1 > 1.2 h_1: \ \lambda_{n,c1} \text{ divided by } \sqrt{0.4 + 0.5 a_1/h_1}",
            r"\eta_2 = \left(\frac{\sigma_2}{\sigma_{cr2}}\right)^2 + \left(\frac{\tau}{\tau_{cr2}}\right)^2 + \frac{0.3 \sigma_c}{\sigma_{c,cr2}} \le 1",
            r"h_2 = h_0 - h_1, \quad \sigma_2 = \sigma \frac{h_c - h_1}{h_c}, \quad \lambda_{n,b2} = \frac{h_2}{194 t_w \varepsilon_k}",
            r"I_z = 3 h_0 t_w^3",
            r"I_y = \begin{cases} 1.5 h_0 t_w^3 & a \le 0.85 h_0 \\ (2.5 - 0.45 a/h_0)(a/h_0)^2 h_0 t_w^3 & a > 0.85 h_0 \end{cases}",
        ],
    },
    "mechanical/G-6109": {
        "group": "steel-joints",
        "slug": "g-6109-gb-portal-end-plate",
        "featured_case": "G-6109-V1",
        "guidance": (
            "The bolts outside the flange usually set the plate thickness. Ribs or a smaller bolt distance make the plate thinner."
        ),
        "formulas_latex": [
            r"t_1 = \sqrt{\frac{6 e_f N_t}{b f_p}}",
            r"t_3 = \sqrt{\frac{3 e_w N_t}{(0.5 a + e_w) f_p}}",
            r"\text{extended: } t_2 = \sqrt{\frac{6 e_f e_w N_t}{(e_w b + 2 e_f (e_f + e_w)) f_p}}",
            r"\text{flush: } t_2 = \sqrt{\frac{12 e_f e_w N_t}{(e_w b + 4 e_f (e_f + e_w)) f_p}}",
            r"t_4 = \sqrt{\frac{6 e_f e_w N_t}{(e_w (b + 2 b_s) + 4 e_f^2) f_p}}",
            r"t_n = \max(t_1, t_2, t_3, t_4, 16 \text{ mm}, 0.8 d)",
            r"\sigma_w = \frac{\max(0.4 P, N_{t2})}{e_w t_w}",
            r"\tau = \frac{M}{d_b d_c t_c}",
        ],
    },
    "mechanical/G-7208": {
        "group": "steel-plates",
        "slug": "g-7208-gb-tapered-web",
        "featured_case": "G-7208-V1",
        "guidance": (
            "Use this for the thin webs of light portal frames. The effective width gives the section for the bending check, the shear strength covers tapered panels."
        ),
        "formulas_latex": [
            r"h_w = \frac{h_{w1} + h_{w0}}{2}, \quad \beta = \frac{\sigma_2}{\sigma_1}, \quad h_c = h_w \ (\beta \ge 0), \ \frac{h_w}{1 - \beta} \ (\beta < 0)",
            r"k_\sigma = \frac{16}{\sqrt{(1 + \beta)^2 + 0.112 (1 - \beta)^2} + 1 + \beta}",
            r"\lambda_p = \frac{h_w/t_w}{28.1 \sqrt{k_\sigma} \sqrt{235/f_y}}",
            r"\rho = \frac{1}{(0.243 + \lambda_p^{1.25})^{0.9}} \le 1, \quad h_e = \rho h_c",
            r"h_{e1} = \frac{2 h_e}{5 - \beta} \ (\beta \ge 0), \quad 0.4 h_e \ (\beta < 0)",
            r"\alpha = \frac{a}{h_{w1}}, \quad \gamma_p = \frac{h_{w1}}{h_{w0}} - 1, \quad \chi_{tap} = 1 - 0.35 \alpha^{0.2} \gamma_p^{2/3}",
            r"\omega_1 = 0.41 - 0.897 \alpha + 0.363 \alpha^2 - 0.041 \alpha^3, \quad \eta_s = 1 - \omega_1 \sqrt{\gamma_p}",
            r"k_\tau = \begin{cases} 4 + 5.34/\alpha^2 & \alpha < 1 \\ \eta_s (5.34 + 4/\alpha^2) & \alpha \ge 1 \\ 5.34 \eta_s & \text{no stiffeners} \end{cases}",
            r"\lambda_s = \frac{h_{w1}/t_w}{37 \sqrt{k_\tau} \sqrt{235/f_y}}",
            r"\varphi_{ps} = \frac{1}{(0.51 + \lambda_s^{3.2})^{1/2.6}} \le 1",
            r"V_d = \chi_{tap} \varphi_{ps} h_{w1} t_w f_v \le h_{w0} t_w f_v",
            r"\varphi_s = \frac{1}{\sqrt[3]{0.738 + \lambda_s^6}} \le 1, \quad N_s = V - 0.9 \varphi_s h_w t_w f_v",
        ],
    },
    "mechanical/G-7209": {
        "group": "steel-stability",
        "slug": "g-7209-gb-fly-brace",
        "featured_case": "G-7209-V1",
        "guidance": (
            "Use this for the diagonal braces between purlins and the inner flange of a rafter or column. Braces in pairs share the force."
        ),
        "formulas_latex": [
            r"\text{single: } N = \frac{A_f f_f}{60 \cos\theta}",
            r"\text{pair: } N = \frac{A_f f_f}{120 \cos\theta}",
            r"N_p = N \cos\theta",
            r"\lambda = \frac{l}{i}",
            r"N_R = \psi \varphi A f",
        ],
    },
    "mechanical/G-7210": {
        "group": "steel-systems",
        "slug": "g-7210-gb-portal-limits",
        "featured_case": "G-7210-V1",
        "guidance": (
            "Use characteristic loads without load factors. The span of a rafter is the full span of the frame."
        ),
        "formulas_latex": [
            r"[u] = \frac{h}{n_u}",
            r"[v] = \frac{L}{n_v}",
            r"\text{cantilever: } [v] = \frac{2L}{n_v}",
            r"\text{girt of a masonry wall: } [v] = \min\left(\frac{L}{180}, 50 \text{ mm}\right)",
        ],
    },
    "mechanical/G-7719": {
        "group": "steel-stability",
        "slug": "g-7719-gb-braced-rafter",
        "featured_case": "G-7719-V1",
        "guidance": (
            "Use this near the columns, where the lower flange of the rafter is compressed. Stiffer purlins and closer braces raise the critical moment."
        ),
        "formulas_latex": [
            r"M_{cr} = \frac{G J + 2 e \sqrt{k_b (E I_y e_1^2 + E I_\omega)}}{2 (e_1 - \beta_x)}",
            r"\frac{1}{k_b l_{kk}} = \delta_1 + \delta_2 + \delta_3",
            r"\delta_1 = \frac{(1 - 2\beta) l_p}{2 E A_p}",
            r"\delta_2 = \frac{(a + h)(3 - 4\beta) \beta l_p^2 \tan\alpha}{6 E I_p}",
            r"\delta_3 = \frac{l_k^2}{\beta l_p E A_k \cos\alpha}",
            r"\beta_x = \frac{0.45 h (I_1 - I_2)}{I_y}",
            r"I_\omega = \frac{I_1 I_2 h^2}{I_1 + I_2} \text{ when not entered}",
            r"l_k = \frac{\beta l_p}{\cos\alpha} \text{ when not entered}",
        ],
    },
    "mechanical/G-7405": {
        "group": "steel-stainless",
        "slug": "g-7405-aisc-stainless-column",
        "featured_case": "G-7405-V1",
        "guidance": (
            "Take the four coefficients from Table E3.1 of AISC 370 for your type of member. A section with slender parts also needs the effective area from G-7720."
        ),
        "formulas_latex": [
            r"F_e = \frac{\pi^2 E}{(L_c/r)^2}",
            r"\frac{F_y}{F_e} \le \left(\frac{\beta_0}{\pi}\right)^2: \ F_{cr} = F_y",
            r"\frac{F_y}{F_e} \le 3.20: \ F_{cr} = 1.2 \beta_1^{(F_y/F_e)^{\alpha}} F_y",
            r"\frac{F_y}{F_e} > 3.20: \ F_{cr} = \beta_2 F_e",
            r"P_n = F_{cr} A_g, \text{ or } F_{cr} A_e \text{ with slender parts}",
            r"\phi P_n = 0.90 P_n, \quad P_n/\Omega = P_n/1.67",
        ],
    },
    "mechanical/G-7720": {
        "group": "steel-stainless",
        "slug": "g-7720-aisc-stainless-width",
        "featured_case": "G-7720-V1",
        "guidance": (
            "First find the critical stress of the member on its gross area with G-7405. Then come here for each slender part, and put the effective area back into G-7405."
        ),
        "formulas_latex": [
            r"\lambda = \frac{b}{t}, \quad \lambda_r = c_r \sqrt{\frac{E}{F_y}}, \quad \lambda_{lim} = \lambda_r \sqrt{\frac{F_y}{F_{cr}}}",
            r"F_{el} = \frac{k \pi^2 E}{12 (1 - \nu^2) \lambda^2}, \quad k = 4 \text{ (stiffened)}, \ 0.425 \text{ (unstiffened)}",
            r"\lambda \le \lambda_{lim}: \ b_e = b",
            r"\text{general: } b_e = 0.772 b \left(1 - 0.10 \sqrt{\frac{F_{el}}{F_{cr}}}\right) \sqrt{\frac{F_{el}}{F_{cr}}}",
            r"\text{cold-formed tube: } b_e = b \left(1 - 0.22 \sqrt{\frac{F_{el}}{F_{cr}}}\right) \sqrt{\frac{F_{el}}{F_{cr}}}",
            r"A_e = A_g - n (b - b_e) t",
        ],
    },
    "mechanical/G-7721": {
        "group": "steel-stainless",
        "slug": "g-7721-aisc-stainless-beam",
        "featured_case": "G-7721-V1",
        "guidance": (
            "Take the three coefficients from Table F2.1 of AISC 370 for austenitic or duplex steel. If the unbraced length sets the strength, a brace at midspan helps most."
        ),
        "formulas_latex": [
            r"C_b \le 1.67",
            r"r_{ts}^2 = \frac{\sqrt{I_y C_w}}{S_x}",
            r"X = \frac{J c}{S_x h_o}, \quad c = 1 \text{ (I-shape)}, \ \frac{h_o}{2} \sqrt{\frac{I_y}{C_w}} \text{ (channel)}",
            r"L_p = \beta_{p,LT} r_{ts} \sqrt{\frac{E}{F_y}}",
            r"L_y = 1.95 \beta_{y,LT} r_{ts} \frac{\beta_{LT} E}{F_y} \sqrt{X + \sqrt{X^2 + 6.76 \left(\frac{F_y}{\beta_{LT} E}\right)^2}}",
            r"L_r = 1.95 r_{ts} \frac{\beta_{LT} E}{0.3 F_y} \sqrt{X + \sqrt{X^2 + 6.76 \left(\frac{0.3 F_y}{\beta_{LT} E}\right)^2}}",
            r"L_b \le L_p: \ M_n = M_p = F_y Z_x",
            r"L_b \le L_y: \ M_n = C_b \left(M_p - (M_p - M_y) \frac{L_b - L_p}{L_y - L_p}\right) \le M_p",
            r"L_b \le L_r: \ M_n = C_b \left(M_y - 0.7 M_y m^{0.6 - 0.4 m}\right) \le M_p, \quad m = \frac{L_b - L_y}{L_r - L_y}",
            r"L_b > L_r: \ M_n = \beta_{LT} F_{cr} S_x \le M_p",
            r"F_{cr} = \frac{C_b \pi^2 E}{(L_b/r_{ts})^2} \sqrt{1 + 0.078 X \left(\frac{L_b}{r_{ts}}\right)^2}",
            r"\phi M_n = 0.90 M_n, \quad M_n/\Omega = M_n/1.67",
        ],
    },
    "mechanical/G-7722": {
        "group": "steel-stainless",
        "slug": "g-7722-aisc-stainless-shear",
        "featured_case": "G-7722-V1",
        "guidance": (
            "Try the web without stiffeners first. Stiffeners closer than the web depth raise the strength of a slender web most."
        ),
        "formulas_latex": [
            r"k_v = 5.34 \text{ without stiffeners or } a/h > 3, \quad 5 + \frac{5}{(a/h)^2} \text{ with them}",
            r"\lambda_v = 0.59 \sqrt{\frac{k_v E}{F_y}}",
            r"\frac{h}{t_w} \le \lambda_v: \ C_{v1} = 1.2",
            r"\frac{h}{t_w} > \lambda_v: \ C_{v1} = \frac{1.55 \sqrt{k_v E/F_y}}{0.7 \sqrt{k_v E/F_y} + h/t_w}",
            r"V_n = 0.6 F_y d t_w C_{v1}",
            r"\phi V_n = 0.90 V_n, \quad V_n/\Omega = V_n/1.67",
        ],
    },
    "mechanical/G-8105": {
        "group": "steel-systems",
        "slug": "g-8105-sensitive-floor-walking",
        "featured_case": "G-8105-V1",
        "guidance": (
            "Use this for laboratories, operating rooms and floors with microscopes. A heavier floor lowers the response to footfall impulses more than a stiffer one does."
        ),
        "formulas_latex": [
            r"W \text{ in lbf}, \quad a, A \text{ as a part of } g, \quad V \text{ in } 10^{-6} \text{ in/s}",
            r"f_n \le f_L: \ a_p = \frac{21.5}{\beta W} e^{-\gamma f_n}",
            r"A_{NB} = \frac{7.2}{\beta W} e^{-\gamma f_n}, \quad V_{1/3} = \frac{175 \cdot 10^6}{\beta W \sqrt{f_n}} e^{-\gamma f_n}",
            r"f_n > f_U: \ a_p = \frac{308}{W} \frac{f_{step}^{1.43}}{f_n^{0.3}}",
            r"A_{NB} = \frac{7.93}{\beta W} \frac{f_{step}^{2.43}}{f_n^{1.3}} \left(1 - e^{-2 \pi \beta f_n/f_{step}}\right)",
            r"V_{1/3} = \frac{252 \cdot 10^6}{\beta W} \frac{f_{step}^{2.43}}{f_n^{1.8}} \left(1 - e^{-2 \pi \beta f_n/f_{step}}\right)",
            r"f_L < f_n \le f_U: \text{ linear between resonance at } f_L \text{ and impulse at } f_U",
            r"\text{at the equipment: value at mid-bay} \cdot \phi_e \phi_w",
        ],
    },
    "mechanical/G-8007": {
        "group": "steel-beams",
        "slug": "g-8007-brick-lintel-limits",
        "featured_case": "G-8007-V1",
        "guidance": (
            "Use service loads with the weight of the brick and the lintel. If the deflection is too large, a deeper vertical leg helps most."
        ),
        "formulas_latex": [
            r"\Delta = \frac{5 w L^4}{384 E I}",
            r"\Delta_{lim} = \min\left(\frac{L}{600}, 7.62 \text{ mm}\right)",
            r"I_{req} = I \frac{\Delta}{\Delta_{lim}}, \quad w_{lim} = w \frac{\Delta_{lim}}{\Delta}",
            r"\delta_{lim} = \frac{25.4}{16} = 1.59 \text{ mm}",
            r"R = \frac{w L}{2}, \quad F = \frac{R}{f_m b} \ge 76.2 \text{ mm}",
        ],
    },
    "mechanical/G-9108": {
        "group": "steel-systems",
        "slug": "g-9108-steel-weight-estimate",
        "featured_case": "G-9108-V1",
        "guidance": (
            "Use this to compare grids before sizing members. Change the spans and beam depths and watch which part of the weight moves."
        ),
        "formulas_latex": [
            r"k = \frac{W}{A h} = \frac{1 - \omega}{2} + \frac{\omega}{6}",
            r"M_1 = \frac{q s L_1^2}{8}, \quad M_2 = \frac{q L_1 L_2^2}{8}",
            r"\text{strength: } A = \frac{M}{f k h}",
            r"\text{deflection: } I = \frac{5 p L^3 n_d}{384 E}, \quad A = \frac{2 I}{k h^2}",
            r"p = q_s s \text{ (secondary)}, \quad q_s L_1 \text{ (primary)}",
            r"g_1 = \frac{\rho A_1}{s}, \quad g_2 = \frac{\rho A_2}{L_1}",
            r"g_c = \frac{\rho H q (n + 1)}{2 \chi f}",
            r"g = (g_1 + g_2 + g_c + g_b)(1 + c), \quad G = g A",
        ],
    },
    "mechanical/G-4601": {
        "group": "steel-combined",
        "slug": "g-4601-aisc-asd-member",
        "featured_case": "G-4601-V1",
        "guidance": (
            "Use this to check an old building against the rules it was designed with. If a member fails here, check it again with the present AISC 360 before you strengthen it."
        ),
        "formulas_latex": [
            r"F, f \text{ in ksi}, \quad l \text{ in inches}, \quad E = 29000 \text{ ksi}",
            r"C_c = \sqrt{\frac{2 \pi^2 E}{F_y}}",
            r"\frac{Kl}{r} \le C_c: \ F_a = \frac{(1 - \rho^2/2) F_y}{5/3 + 3 \rho/8 - \rho^3/8}, \quad \rho = \frac{Kl/r}{C_c}",
            r"\frac{Kl}{r} > C_c: \ F_a = \frac{12 \pi^2 E}{23 (Kl/r)^2}",
            r"l \le L_c = \min\left(\frac{76 b_f}{\sqrt{F_y}}, \frac{20000}{(d/A_f) F_y}\right), \text{ compact}: \ F_b = 0.66 F_y",
            r"l \le L_u = \max\left(r_T \sqrt{\frac{102000 C_b}{F_y}}, \frac{20000 C_b}{(d/A_f) F_y}\right): \ F_b = 0.60 F_y",
            r"\left(\frac{l}{r_T}\right)^2 \le \frac{510000 C_b}{F_y}: \ F_{b1} = \left(\frac{2}{3} - \frac{F_y (l/r_T)^2}{1530000 C_b}\right) F_y",
            r"\left(\frac{l}{r_T}\right)^2 > \frac{510000 C_b}{F_y}: \ F_{b1} = \frac{170000 C_b}{(l/r_T)^2}",
            r"l > L_u: \ F_b = \max\left(F_{b1}, \frac{12000 C_b}{l d/A_f}\right) \le 0.60 F_y",
            r"F_{by} = 0.75 F_y \text{ (compact)}",
            r"\frac{f_a}{F_a} + \sum \frac{C_m f_b}{(1 - f_a/F_e) F_b} \le 1, \quad F_e = \frac{12 \pi^2 E}{23 (Kl/r)^2}",
            r"\frac{f_a}{0.60 F_y} + \sum \frac{f_b}{F_b} \le 1",
            r"\frac{f_a}{F_a} \le 0.15: \ \frac{f_a}{F_a} + \sum \frac{f_b}{F_b} \le 1",
            r"F_v = \frac{F_y C_v}{2.89} \le 0.40 F_y",
            r"C_v = \frac{45000 k}{F_y (h/t)^2}, \text{ or } \frac{190}{h/t} \sqrt{\frac{k}{F_y}} \text{ when above } 0.8",
        ],
    },
    "mechanical/G-3110": {
        "group": "steel-beams",
        "slug": "g-3110-eurocode-2022-ltb",
        "featured_case": "G-3110-V1",
        "guidance": (
            "Get the critical moment first. Compare the result with G-3105 to see what the new rule changes for your beam."
        ),
        "formulas_latex": [
            r"\lambda_{LT} = \sqrt{\frac{W_y f_y}{M_{cr}}}",
            r"N_{cr,z} = \frac{\pi^2 E I_z}{L_{cr,z}^2}, \quad \lambda_z = \sqrt{\frac{A f_y}{N_{cr,z}}}",
            r"\text{rolled}, \ h/b > 1.2, \ t_f \le 40 \text{ mm}: \ \alpha_{LT} = 0.12 \sqrt{\frac{W_{el,y}}{W_{el,z}}} \le 0.34",
            r"\Phi_{LT} = 0.5 \left(1 + f_M \left(\left(\frac{\lambda_{LT}}{\lambda_z}\right)^2 \alpha_{LT} (\lambda_z - 0.2) + \lambda_{LT}^2\right)\right)",
            r"\chi_{LT} = \frac{f_M}{\Phi_{LT} + \sqrt{\Phi_{LT}^2 - f_M \lambda_{LT}^2}} \le 1",
            r"f_M = 1.0 \text{ (uniform)}, \ 1.05 \text{ (uniform load)}, \ 1.10 \text{ (point load)}",
            r"\text{one end fixed}, \ m = \frac{M_0}{M_h} < 1.47: \ f_M = 1.25 + 0.5 m^2 - 0.275 m^4",
            r"\text{one end fixed}, \ m \ge 1.47: \ f_M = 1.05",
            r"M_{b,Rd} = \frac{\chi_{LT} W_y f_y}{\gamma_{M1}}",
        ],
    },
    "mechanical/G-2207": {
        "group": "steel-stability",
        "slug": "g-2207-eurocode-2022-changes",
        "featured_case": "G-2207-V1",
        "guidance": (
            "Use this before you move a design to the new Eurocode 3. Webs in compression can drop a class, while class 3 beams gain bending resistance."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{235}{f_y}}",
            r"\text{web in bending: } 72 \varepsilon, \ 83 \varepsilon, \ 121 \varepsilon \text{ (present } 124 \varepsilon)",
            r"\text{web in compression: } 28 \varepsilon, \ 34 \varepsilon, \ 38 \varepsilon \text{ (present } 33 \varepsilon, 38 \varepsilon, 42 \varepsilon)",
            r"\text{flange outstand: } 9 \varepsilon, \ 10 \varepsilon, \ 14 \varepsilon",
            r"\beta = \max\left(\frac{c_w/(t_w \varepsilon) - 83}{38}, \frac{c_f/(t_f \varepsilon) - 10}{4}, 0\right)",
            r"W_{ep} = W_{pl} - (W_{pl} - W_{el}) \beta, \quad M_{ep,Rd} = \frac{W_{ep} f_y}{\gamma_{M0}}",
            r"e_0 = \frac{\alpha}{\varepsilon} \beta_0 L",
            r"\beta_0 = \frac{1}{110} (y), \ \frac{1}{200} (z) \text{ elastic}; \quad \frac{1}{75} (y), \ \frac{1}{68} (z) \text{ plastic}",
            r"e_{0,LT} = \beta_{LT} \frac{L}{\varepsilon}, \quad \beta_{LT} = \frac{1}{250} \text{ to } \frac{1}{100}",
            r"\varphi_0 = \frac{1}{200} \text{ (plastic)}, \ \frac{1}{400} \text{ (elastic)}",
            r"\text{first order analysis: } \alpha_{cr,ns} \ge k_0 \text{ and } \alpha_{cr,sw} \ge 10",
        ],
    },
    "mechanical/G-9303": {
        "group": "steel-systems",
        "slug": "g-9303-pinned-lifting-plate",
        "featured_case": "G-9303-V1",
        "guidance": (
            "Keep the pin close to the size of the hole. If the plate dishes, a thicker plate or a shorter end distance helps."
        ),
        "formulas_latex": [
            r"b_e = \frac{W - D_h}{2}",
            r"C_r = 1 - 0.275 \sqrt{1 - \frac{D_p^2}{D_h^2}}",
            r"b_{eff} = 0.6 b_e \frac{F_u}{F_y} \sqrt{\frac{D_h}{b_e}} \le b_e",
            r"P_t = 2 b_{eff} t F_u C_r",
            r"P_b = F_u C_r t \left(1.13 a + \frac{0.92 b_e}{1 + b_e/D_h}\right)",
            r"\varphi = 55^\circ \frac{D_p}{D_h}, \quad l_v = a + \frac{D_p}{2} (1 - \cos \varphi)",
            r"P_v = 2 \cdot 0.7 F_u l_v t",
            r"P_p = 1.25 F_y D_p t, \text{ half of it above 20,000 turns}",
            r"P_a = \frac{\min(P_t, P_b, P_v, P_p)}{N_d}",
            r"s_d = \frac{a/t}{0.19 (D_p/D_h) \sqrt{E/F_y}}",
        ],
    },
    "mechanical/G-6312": {
        "group": "steel-joints",
        "slug": "g-6312-eurocode-rocker-roller",
        "featured_case": "G-6312-V1",
        "guidance": (
            "Use a larger radius before a stronger steel: the resistance of a point rocker grows with the square of its radius. Check the plates above and below on their own."
        ),
        "formulas_latex": [
            r"n_{Rk} = 23 R \frac{f_u^2}{E_d} \quad (\text{line contact})",
            r"N_{Rd} = \frac{n_{Rk}}{\gamma_m^2} n L, \text{ times } \frac{2}{3} \text{ with more than two rollers}",
            r"N_{Rk} = 220 R_{eff}^2 \frac{f_u^3}{E_d^2} \quad (\text{point contact})",
            r"R_{eff} = R \text{ on a flat plate}, \ \frac{R_1 R}{R_1 - R} \text{ in a seat}",
            r"N_{Rd} = \frac{N_{Rk}}{\gamma_m^3}",
        ],
    },
    "mechanical/G-9008": {
        "group": "steel-systems",
        "slug": "g-9008-space-grid-forces",
        "featured_case": "G-9008-V1",
        "guidance": (
            "Use the forces to pick first bar sizes, then analyse the grid bar by bar. A square plan shares the load best between the two directions."
        ),
        "formulas_latex": [
            r"K \frac{\partial^4 w}{\partial x^4} + k K \frac{\partial^4 w}{\partial y^4} = q",
            r"w = \sum_{n = 1, 3, 5} X_n(x) \sin \frac{n \pi y}{b}",
            r"K \frac{d^4 X_n}{dx^4} + k K \left(\frac{n \pi}{b}\right)^4 X_n = \frac{4 q}{n \pi}",
            r"N_x = \frac{m_x s}{h}, \quad N_y = \frac{m_y s}{h}",
            r"l_d = \sqrt{h^2 + \frac{s^2}{2}} \text{ pyramids}, \ \sqrt{h^2 + s^2} \text{ crossed trusses}",
            r"D = \frac{R l_d}{2 h} \text{ pyramids}, \ \frac{R l_d}{h} \text{ crossed trusses}",
            r"K = \frac{E A_t A_b}{A_t + A_b} \frac{h^2}{s}",
        ],
    },
    "mechanical/G-9410": {
        "group": "steel-systems",
        "slug": "g-9410-pallet-rack-down-aisle",
        "featured_case": "G-9410-V1",
        "guidance": (
            "The connectors rule the result, so take their stiffness from a test report. If the critical load factor is low, stiffen the base plates or add bracing along the aisle."
        ),
        "formulas_latex": [
            r"k_{be} = \frac{6 E I_b}{L}, \quad k_{ce} = \frac{4 E I_c}{H}",
            r"k_{bu} = \frac{k_c k_{be}}{k_c + k_{be}}, \quad k_u = \frac{k_b k_{ce}}{k_b + k_{ce}}",
            r"K = N_c k_{bu} + N_b k_u",
            r"\alpha = \frac{\sum W h}{K}, \quad \alpha_{cr} = \frac{1}{\alpha}",
            r"T_1 = 2 \pi \sqrt{\frac{\psi \sum W h^2}{g K}}",
            r"D_{max} = (1 + \alpha) \frac{g S_{M1}}{4 \pi^2 B} T_1 \cdot 1 \text{ s}",
            r"\theta = \frac{D_{max}}{0.72 h_{top}}",
        ],
    },
    "mechanical/G-5016": {
        "group": "steel-plates",
        "slug": "g-5016-new-eurocode-patch-loading",
        "featured_case": "G-5016-V1",
        "guidance": (
            "Use this to see what the new edition changes for your girder. The change is often a loss or gain of up to ten percent. For other load positions stay with G-5206."
        ),
        "formulas_latex": [
            r"F_{cr} = 0.9 k_F E \frac{t_w^3}{h_w}, \quad k_F = 6 + 2 \left(\frac{h_w}{a}\right)^2",
            r"\text{with stiffener: } k_F = 6 + 2 \left(\frac{h_w}{a}\right)^2 + \left(5.44 \frac{b_1}{a} - 0.21\right) \sqrt{\gamma_s}",
            r"\gamma_s = \frac{10.9 I_{sl}}{h_w t_w^3} \le 13 \left(\frac{a}{h_w}\right)^3 + 210 \left(0.3 - \frac{b_1}{a}\right)",
            r"l_y = s_s + 2 t_f \left(1 + \sqrt{\frac{f_{yf} b_f}{f_{yw} t_w}}\right) \le a",
            r"\lambda_F = \sqrt{\frac{l_y t_w f_{yw}}{F_{cr}}}",
            r"\varphi_F = 0.5 \left(1 + 0.75 (\lambda_F - 0.5) + \lambda_F\right)",
            r"\chi_F = \frac{1}{\varphi_F + \sqrt{\varphi_F^2 - \lambda_F}} \le 1",
            r"F_{Rd} = \frac{\chi_F l_y f_{yw} t_w}{\gamma_{M1}}",
            r"\text{2006: } + 0.02 \left(\frac{h_w}{t_f}\right)^2 \text{ under the root of } l_y, \quad \chi_F = \frac{0.5}{\lambda_F}",
        ],
    },
    "mechanical/G-8213": {
        "group": "steel-beams",
        "slug": "g-8213-crane-rail-clips-stops",
        "featured_case": "G-8213-V1",
        "guidance": (
            "Get the lateral force from mechanical/G-8203 and the buffer force from mechanical/K-1306. A rail with a wide base needs less from its clips."
        ),
        "formulas_latex": [
            r"T = \frac{\max(H - \mu P;\ 0)}{n}",
            r"U = \frac{\max(H h_R - P b_R/2;\ 0)}{b_R n}",
            r"N_b = \frac{U (a + c)}{c m}, \quad V_b = \frac{T}{m}",
            r"M_c = U a",
            r"P_0 = \frac{2 H h_R}{b_R}",
            r"M_s = F h",
            r"N_s = \frac{M_s}{z n_t}, \quad V_s = \frac{F}{n_s}",
        ],
    },
    "mechanical/G-7723": {
        "group": "steel-systems",
        "slug": "g-7723-aisc-strong-column",
        "featured_case": "G-7723-V1",
        "guidance": (
            "Use this at each joint of a special moment frame. Take the hinge distance from mechanical/G-7725 for a reduced beam section. If the ratio is too low, a heavier column or a deeper cut in the beam flange helps."
        ),
        "formulas_latex": [
            r"C_{pr} = \frac{F_y + F_u}{2 F_y} \le 1.2",
            r"M_{pr} = C_{pr} R_y F_y Z_e",
            r"V_h = \frac{2 M_{pr}}{L_h} + \alpha_s V_g",
            r"\Sigma M_{be} = \sum \left[ M_{pr} + V_h \left( S_h + \frac{d_c}{2} \right) \right]",
            r"\Sigma M_{pc} = \sum Z_c \left( F_{yc} - \frac{\alpha_s P_r}{A_g} \right)",
            r"R = \frac{\Sigma M_{pc}}{\Sigma M_{be}} > 1.0",
            r"\eta = \max \frac{\alpha_s P_r}{A_g F_{yc}}",
        ],
    },
    "mechanical/G-7724": {
        "group": "steel-joints",
        "slug": "g-7724-aisc-smf-panel-zone",
        "featured_case": "G-7724-V1",
        "guidance": (
            "Take the moments at the column face from mechanical/G-7729 or G-7725. Without seismic detailing use mechanical/G-6001 instead."
        ),
        "formulas_latex": [
            r"R_u = \frac{M_{f1} + M_{f2}}{d_b - t_{bf}} - V_c",
            r"t_{min} = \frac{d_z + w_z}{90}, \quad d_z = d_b - 2 t_{bf}, \quad w_z = d_c - 2 t_{cf}",
            r"\text{not included: } R_n = 0.6 F_{yc} d_c t k_a, \quad k_a = 1.4 - \eta \le 1",
            r"\text{included: } R_n = 0.6 F_{yc} \left( d_c t + \frac{3 b_{cf} t_{cf}^2}{d_b} \right) k_a, \quad k_a = 1.9 - 1.2 \eta \le 1",
            r"t = t_{cw} + n_d t_d, \quad \phi_v = 1.0",
            r"R_n(t_{req}) = R_u, \quad t_{d,req} = t_{req} - t_{cw} \ge 0",
            r"s_1 + s_2 = 90 \min(t_{cw}, t_d)",
            r"q_d = 0.6 F_{yc} t_d",
            r"\eta = \frac{P_r}{A_g F_{yc}}",
        ],
    },
    "mechanical/G-7725": {
        "group": "steel-joints",
        "slug": "g-7725-aisc-reduced-beam-section",
        "featured_case": "G-7725-V1",
        "guidance": (
            "Start in the middle of the permitted ranges for a, b and c. If the moment at the column face is too high, cut deeper up to 0.25 b_f. The results go into the column check G-7723 and the panel zone check G-7724."
        ),
        "formulas_latex": [
            r"0.5 b_f \le a \le 0.75 b_f, \quad 0.65 d \le b \le 0.85 d, \quad 0.1 b_f \le c \le 0.25 b_f",
            r"Z_{RBS} = Z_x - 2 c t_f (d - t_f)",
            r"C_{pr} = \frac{F_y + F_u}{2 F_y} \le 1.2, \quad M_{pr} = C_{pr} R_y F_y Z_{RBS}",
            r"S_h = a + \frac{b}{2}, \quad L_h = L_{cl} - 2 S_h",
            r"V_h = \frac{2 M_{pr}}{L_h} + \frac{w L_h}{2}, \quad V_u = V_h + w S_h",
            r"M_f = M_{pr} + V_h S_h",
            r"M_{pe} = R_y F_y Z_x, \quad \frac{M_f}{M_{pe}} \le 1",
            r"R = \frac{4 c^2 + b^2}{8 c}",
            r"b_e = b_f - 2 \left( c - R + \sqrt{R^2 - (b/3)^2} \right), \quad \frac{b}{2t} = \frac{b_e}{2 t_f}",
            r"\lambda = 0.30 \sqrt{\frac{E}{R_y F_y}} \text{ (SMF)}, \quad 0.38 \sqrt{\frac{E}{R_y F_y}} \text{ (IMF)}",
            r"k_d = 1 + \frac{0.4 c}{b_f}",
            r"L_{pz} = a + b, \quad L_{br} = a + b + \frac{d}{2}",
        ],
    },
    "mechanical/G-7726": {
        "group": "steel-systems",
        "slug": "g-7726-aisc-seismic-brace-requirements",
        "featured_case": "G-7726-V1",
        "guidance": (
            "Choose the brace with this page and its strength with mechanical/G-2101, then take the forces for beams, columns and joints from mechanical/G-8503."
        ),
        "formulas_latex": [
            r"\text{SCBF: } \frac{L_c}{r} \le 200",
            r"\text{OCBF with V: } \frac{L_c}{r} \le 4 \sqrt{\frac{E}{F_y}}",
            r"\text{rectangular HSS: } \lambda_f = \lambda_w = c \sqrt{\frac{E}{R_y F_y}}, \quad c = 0.65 \text{ (SCBF)}, \ 0.76 \text{ (OCBF)}",
            r"\text{round HSS: } \lambda_f = \frac{c E}{R_y F_y}, \quad c = 0.053 \text{ (SCBF)}, \ 0.062 \text{ (OCBF)}",
            r"\text{I-shape: } \lambda_f = c \sqrt{\frac{E}{R_y F_y}}, \quad c = 0.30 \text{ (SCBF)}, \ 0.38 \text{ (OCBF)}",
            r"\text{I-shape: } \lambda_w = 1.49 \sqrt{\frac{E}{R_y F_y}}",
            r"\Delta A = A_g - A_e \ge 0",
            r"a_{max} = 0.4 \frac{L_c}{r} r_i",
        ],
    },
    "mechanical/G-7727": {
        "group": "steel-systems",
        "slug": "g-7727-aisc-v-braced-beam",
        "featured_case": "G-7727-V1",
        "guidance": (
            "Take the brace forces from mechanical/G-8503 for special frames and from mechanical/G-7718 for buckling-restrained braces. A two-storey X arrangement avoids the large moment in the beam."
        ),
        "formulas_latex": [
            r"\text{SCBF: } (T, C) \text{ and } (T, 0.3 C)",
            r"\text{beam yielding: the same with } T \le C",
            r"\text{OCBF: } (T, 0.3 C), \quad \text{BRBF: } (T, C)",
            r"Q = \pm (T - C) \sin\theta",
            r"M_g = \frac{w L^2}{8} + \frac{P L}{4}",
            r"M = M_g + \frac{Q L}{4}, \quad M_r = \max |M|",
            r"V_r = \frac{|Q + P|}{2} + \frac{w L}{2}",
            r"N = \frac{(T + C) \cos\theta}{2}",
            r"Z_{req} = \frac{M_r}{0.9 F_y}",
        ],
    },
    "mechanical/G-7728": {
        "group": "steel-systems",
        "slug": "g-7728-aisc-ebf-link",
        "featured_case": "G-7728-V1",
        "guidance": (
            "Short links that yield in shear are stiffer and may rotate four times as much as long ones. Aim for a length ratio below 1.6. Use the adjusted shear for the braces, columns and the beam outside the link."
        ),
        "formulas_latex": [
            r"A_{lw} = (d - 2 t_f) t_w \text{ (I-shape)}, \quad 2 (d - 2 t_f) t_w \text{ (box)}",
            r"\eta = \frac{\alpha_s P_r}{F_y A_g}",
            r"\eta > 0.15: \ V_p = 0.6 F_y A_{lw} \sqrt{1 - \eta^2}, \quad M_p = \frac{F_y Z (1 - \eta)}{0.85}",
            r"V_n = \min\left(V_p, \frac{2 M_p}{e}\right), \quad V_c = 0.90 V_n \text{ or } \frac{V_n}{1.67}",
            r"\rho = \frac{e}{M_p / V_p}, \quad e_s = \frac{1.6 M_p}{V_p}",
            r"\gamma_{max} = 0.08 \ (\rho \le 1.6), \quad 0.02 \ (\rho \ge 2.6)",
            r"V_a = 1.25 R_y V_n \text{ (I-shape)}, \quad 1.4 R_y V_n \text{ (box)}",
            r"M_a = \frac{V_a e}{2}, \quad V_b = 0.88 V_a",
            r"s = \left(52 - 22 \frac{\gamma_p - 0.02}{0.06}\right) t_w - \frac{d}{5}, \quad \rho < 2.6",
            r"s_e = 1.5 b_f, \quad 1.6 < \rho \le 5",
            r"\text{box, } \rho \le 1.6: \ s = 20 t_w - \frac{d - 2 t_f}{8}",
            r"\eta > 0.15: \ e_{max} = e_s (1.15 - 0.3 \rho') \le e_s, \quad \rho' = \frac{P_r / P_y}{V_r / V_y}",
            r"t_{es} = \max(0.75 t_w, 10 \text{ or } 13), \quad b_{es} = \frac{b_f - 2 t_w}{2}, \quad t_{is} = \max(t_w, 10)",
        ],
    },
    "mechanical/G-7729": {
        "group": "steel-systems",
        "slug": "g-7729-aisc-beam-hinge-shear",
        "featured_case": "G-7729-V1",
        "guidance": (
            "Use this for the shear of the beam and of its web joint, and for the moment at the column face. The moment goes into mechanical/G-7724. For a reduced beam section mechanical/G-7725 does the same with the cut."
        ),
        "formulas_latex": [
            r"\text{SMF: } k = \frac{F_y + F_u}{2 F_y} \le 1.2, \quad \text{IMF, OMF: } k = 1.1",
            r"M_{pr} = k R_y F_y Z_e",
            r"\text{both ends: } L_h = L_{cl} - 2 S_h, \quad E_{cl} = \frac{2 M_{pr}}{L_h}",
            r"\text{one end: } L_h = L_{cl} - S_h, \quad E_{cl} = \frac{M_{pr}}{L_h}",
            r"V_g = \frac{w L_h}{2} + \frac{P (L_h + S_h - x_P)}{L_h}",
            r"V_h = E_{cl} + V_g, \quad V_u = V_h + w S_h",
            r"M_f = M_{pr} + V_h S_h",
        ],
    },
    "mechanical/G-7732": {
        "group": "steel-stainless",
        "slug": "g-7732-aisc-stainless-tension",
        "featured_case": "G-7732-V1",
        "guidance": (
            "A longer joint, or one that takes hold of more of the section, raises the shear lag factor. Check block shear and the plate with mechanical/G-7742 and the bolt holes with mechanical/G-7740."
        ),
        "formulas_latex": [
            r"P_{ny} = F_y A_g, \quad \phi = 0.90, \ \Omega = 1.67 \text{ (PH rods: } 0.80, \ 1.88)",
            r"P_{nu} = F_u A_e, \quad A_e = A_n U_{lag}, \quad \phi = 0.75, \ \Omega = 2.00",
            r"\text{some parts connected: } U_{lag} = 1 - \frac{\bar{x}}{l}",
            r"\text{longitudinal welds: } U_{lag} = \frac{3 l^2}{3 l^2 + w^2} \left(1 - \frac{\bar{x}}{l}\right)",
            r"\text{round tube: } x_u = \frac{R \sin\theta}{\theta} - \frac{t_p}{2}, \quad R = \frac{B}{2}, \quad U_{lag} = \left(1 + \left(\frac{x_u}{l}\right)^{3.2}\right)^{-10}",
            r"\text{rectangular tube: } x_u = b - \frac{2 b^2 + t H - 2 t^2}{2 H + 4 b - 4 t}, \quad U_{lag} = 1 - \frac{x_u}{l}",
            r"b = \frac{B - t_p}{2}",
            r"\text{side plates: } U_{lag} = \frac{B U_B + H U_H}{B + H}",
            r"U_B = \frac{3 l^2}{3 l^2 + B^2}, \quad U_H = \frac{3 l^2}{3 l^2 + H^2}",
            r"\text{open sections: } U_{lag} \ge \frac{A_{con}}{A_g}",
        ],
    },
    "mechanical/G-7733": {
        "group": "steel-stainless",
        "slug": "g-7733-aisc-stainless-tube-bending",
        "featured_case": "G-7733-V1",
        "guidance": (
            "Take Z, S and the flat widths from the producer's table. A thicker wall helps most when the flange is slender. Combine the result with an axial force in mechanical/G-7737."
        ),
        "formulas_latex": [
            r"M_p = F_y Z",
            r"\lambda_f = \frac{b}{t_f}, \quad \lambda_w = \frac{h}{t_w}",
            r"q = \sqrt{\frac{E}{F_y}}, \quad \lambda_{pf} = 1.17 q, \ \lambda_{rf} = 1.24 q, \ \lambda_{pw} = 2.54 q, \ \lambda_{rw} = 3.01 q",
            r"\lambda_{pf} < \lambda_f \le \lambda_{rf}: \ M_f = M_p - (M_p - F_y S) \frac{\lambda_f - \lambda_{pf}}{\lambda_{rf} - \lambda_{pf}}",
            r"\lambda_f > \lambda_{rf}: \ M_f = F_y S_e",
            r"b_e = 0.772 b (1 - 0.10 s) s \le b, \quad s = \sqrt{F_{el}/F_y}",
            r"F_{el} = \frac{4 \pi^2 E}{12 (1 - 0.3^2) \lambda_f^2}",
            r"\lambda_{pw} < \lambda_w \le \lambda_{rw}: \ M_w = M_p - (M_p - F_y S) \frac{\lambda_w - \lambda_{pw}}{\lambda_{rw} - \lambda_{pw}}",
            r"\lambda_w > \lambda_{rw}: \ M_w = R_{pg} F_y \min(S, S_e)",
            r"R_{pg} = 1 - \frac{a_w (\lambda_w - \lambda_{rw})}{1200 + 300 a_w} \le 1, \quad a_w = \frac{2 h t_w}{b t_f} \le 10",
            r"M_n = \min(M_p, M_f, M_w), \quad \phi = 0.90, \ \Omega = 1.67",
        ],
    },
    "mechanical/G-7734": {
        "group": "steel-stainless",
        "slug": "g-7734-aisc-stainless-round-tube",
        "featured_case": "G-7734-V1",
        "guidance": (
            "Most stock tubes of austenitic steel are compact and reach the plastic moment. Combine the result with an axial force in mechanical/G-7737 or with torsion in mechanical/G-7738."
        ),
        "formulas_latex": [
            r"D_i = D - 2 t",
            r"S = \frac{\pi (D^4 - D_i^4)}{32 D}, \quad Z = \frac{D^3 - D_i^3}{6}",
            r"\lambda = \frac{D}{t}, \quad \lambda_p = \frac{0.08 E}{F_y}, \quad \lambda_r = \frac{0.31 E}{F_y}",
            r"\lambda \le \lambda_p: \ M_n = M_p = F_y Z",
            r"\lambda_p < \lambda \le \lambda_r: \ M_n = \left(\frac{0.068 \lambda_r}{\lambda} + 1\right) F_y S \le M_p",
            r"\phi = 0.90, \quad \Omega = 1.67",
        ],
    },
    "mechanical/G-7735": {
        "group": "steel-stainless",
        "slug": "g-7735-aisc-stainless-weak-axis",
        "featured_case": "G-7735-V1",
        "guidance": (
            "There is no lateral-torsional buckling about the weak axis. For the strong axis use mechanical/G-7721, and combine both moments in mechanical/G-7737."
        ),
        "formulas_latex": [
            r"M_p = F_y Z_y",
            r"\text{flanges: } \lambda = \frac{b}{t_f}, \quad b = \frac{b_f}{2} \text{ (I-shape)}, \ b_f \text{ (channel)}",
            r"\text{flanges: } \lambda_p = 0.33 \sqrt{\frac{E}{F_y}}, \quad \lambda_r = 0.41 \sqrt{\frac{E}{F_y}}",
            r"\text{channel web: } \lambda = \frac{h}{t_w}, \quad \lambda_p = 1.17 \sqrt{\frac{E}{F_y}}, \quad \lambda_r = 1.24 \sqrt{\frac{E}{F_y}}",
            r"\lambda_p < \lambda \le \lambda_r: \ M_b = M_p - (M_p - F_y S_y) \frac{\lambda - \lambda_p}{\lambda_r - \lambda_p}",
            r"\text{slender flanges: } M_b = F_y S_{ye}",
            r"b_e = 0.772 b (1 - 0.10 s) s \le b, \quad s = \sqrt{F_{el}/F_y}",
            r"F_{el} = \frac{0.425 \pi^2 E}{12 (1 - 0.3^2) \lambda^2}",
            r"\text{slender channel web, } \lambda \le 1.5 \lambda_r: \ M_b = F_y S_y",
            r"M_n = \min(M_p, M_b), \quad \phi = 0.90, \ \Omega = 1.67",
        ],
    },
    "mechanical/G-7736": {
        "group": "steel-stainless",
        "slug": "g-7736-aisc-stainless-slender-web",
        "featured_case": "G-7736-V1",
        "guidance": (
            "Use this for girders with a web deeper than the slender limit; for a stockier web mechanical/G-7721 applies. Check the web in shear with mechanical/G-7722 and at the supports with mechanical/G-7743."
        ),
        "formulas_latex": [
            r"M_{yf} = R_{pg} F_y S_{xc}",
            r"\lambda_w = \frac{h_c}{t_w}, \quad \lambda_{rw} = 3.01 \sqrt{\frac{E}{F_y}}, \quad a_w = \frac{h_c t_w}{b_{fc} t_{fc}} \le 10",
            r"R_{pg} = 1 - \frac{a_w (\lambda_w - \lambda_{rw})}{1200 + 300 a_w} \le 1",
            r"x = \frac{L_b - L_y}{L_r - L_y}",
            r"L_y < L_b \le L_r: \ M_{LT} = C_b M_{yf} \left(1 - 0.70 x^{0.60 - 0.40 x}\right) \le M_{yf}",
            r"L_b > L_r: \ M_{LT} = \beta_{LT} R_{pg} F_{cr} S_{xc} \le M_{yf}",
            r"j = \frac{J}{S_{xc} h_o}, \quad F_{cr} = \frac{C_b \pi^2 E}{(L_b/r_t)^2} \sqrt{1 + 0.078 j \left(\frac{L_b}{r_t}\right)^2}",
            r"p(F) = \frac{F}{\beta_{LT} E}, \quad g(F) = \frac{1.95 r_t}{p} \sqrt{j + \sqrt{j^2 + 6.76 p^2}}",
            r"L_y = \beta_{y,LT} \, g(F_y), \quad L_r = g(0.30 F_y)",
            r"\text{equal flanges: } r_t = \sqrt{\frac{I_y h_o}{2 S_{xc}}}, \quad \text{other: } r_t = \frac{b_{fc}}{\sqrt{12 (1 + a_w/6)}}",
            r"\text{slender flange: } M_f = R_{pg} F_y S_{xe}, \quad b_e = 0.772 b_{fc} (1 - 0.10 s) s \le b_{fc}",
            r"s = \sqrt{\frac{F_{el}}{F_y}}, \quad F_{el} = \frac{0.425 \pi^2 E}{12 (1 - 0.3^2) (b_{fc} / 2 t_{fc})^2}",
            r"S_{xt} < S_{xc}: \ M_t = F_y S_{xt}",
            r"M_n = \min(M_{yf}, M_{LT}, M_f, M_t), \quad \phi = 0.90, \ \Omega = 1.67",
        ],
    },
    "mechanical/G-7737": {
        "group": "steel-stainless",
        "slug": "g-7737-aisc-stainless-combined",
        "featured_case": "G-7737-V1",
        "guidance": (
            "Take the axial strength from mechanical/G-7405 or G-7732 and the bending strengths from G-7721 or G-7733 to G-7736. The moments must already include the second-order effects."
        ),
        "formulas_latex": [
            r"u_a = \frac{P_r}{P_c}, \quad u_b = \frac{M_{rx}}{M_{cx}} + \frac{M_{ry}}{M_{cy}}",
            r"\text{symmetric, } u_a \ge 0.2: \ U = u_a + \frac{8}{9} u_b",
            r"\text{symmetric, } u_a < 0.2: \ U = \frac{u_a}{2} + u_b",
            r"\text{unsymmetric in compression: } U = u_a + u_b",
            r"\text{unsymmetric in tension: } U = \max(U_t, u_b - u_a)",
            r"U_t = \frac{M_{rx}}{M_{ctx}} + \frac{M_{ry}}{M_{cty}} + u_a",
            r"\text{tension: } k_b = \sqrt{1 + \frac{\alpha P_r}{P_{ey}}}, \quad P_{ey} = \frac{\pi^2 E I_y}{L_b^2}, \quad \alpha = 1.0 \text{ (LRFD)}, \ 1.6 \text{ (ASD)}",
            r"\text{bolt holes: } M_n = \frac{F_u A_{fn}}{A_{fg}} S_x \text{ if } F_u A_{fn} < F_y A_{fg}, \quad \text{otherwise } M_n = F_y Z_x",
            r"M_{ch} = 0.90 M_n \text{ (LRFD)}, \quad \frac{M_n}{1.67} \text{ (ASD)}",
            r"U_h = \pm \frac{P_r}{P_{cr}} + \frac{M_{rx}}{M_{ch}}",
        ],
    },
    "mechanical/G-7738": {
        "group": "steel-stainless",
        "slug": "g-7738-aisc-stainless-tube-torsion",
        "featured_case": "G-7738-V1",
        "guidance": (
            "Torsion up to 20 % of its strength may be left out of the combination. Take the bending strength from mechanical/G-7733 or G-7734 and the axial strength from mechanical/G-7405 or G-7732."
        ),
        "formulas_latex": [
            r"T_n = 0.6 C C_v F_y, \quad \phi = 0.90, \ \Omega = 1.67",
            r"\text{round: } C = \frac{\pi (D - t)^2 t}{2}, \quad \lambda = \frac{D}{t}, \quad q = \frac{E}{F_y}",
            r"\text{rectangular: } C = 2 (B - t)(H - t) t - 4.5 (4 - \pi) t^3",
            r"\begin{gathered} \text{round, } \frac{L}{D} \le 4.21 \sqrt{\lambda}: \ p = \frac{q}{\sqrt{L/D}}, \\ m = 1.25, \quad \lambda_1 = 0.26 p^{0.8}, \ \lambda_2 = 3.77 p^{0.8} \end{gathered}",
            r"C_v = 1; \quad 1 - 0.61 \left(0.54 \sqrt{\frac{\lambda^m}{p}} - 0.23\right); \quad \frac{2.05 p}{\lambda^m}",
            r"\text{round, longer: } p = q, \quad m = 1.50, \quad \lambda_1 = 0.20 q^{0.67}, \ \lambda_2 = 1.87 q^{0.67}",
            r"C_v = 1; \quad 1 - 0.61 \left(0.77 \sqrt{\frac{\lambda^m}{q}} - 0.23\right); \quad \frac{q}{\lambda^m}",
            r"\begin{gathered} \text{rectangular: } \frac{\lambda}{\sqrt{q}} \le 0.74: \ C_v = 1.2; \\ \le 2.17: \ C_v = 1.2 - 0.28 \left(\frac{\lambda}{\sqrt{q}} - 0.74\right) \end{gathered}",
            r"\frac{\lambda}{\sqrt{q}} \le 5.99: \ C_v = \frac{11.23 \sqrt{q} - \lambda}{3.62 \sqrt{q} + 3.55 \lambda}; \quad \text{above: } \frac{7.56 q}{\lambda^2}",
            r"\text{round: } V_n = \frac{0.6 C_{vs} F_y A_g}{2}, \quad L_v \text{ for } L",
            r"\text{short: } 0.32, \ 4.65, \ 0.47, \ 2.67 \text{ for } 0.26, \ 3.77, \ 0.54, \ 2.05",
            r"\text{long: } 0.24, \ 2.23, \ 0.68, \ 1.30 \text{ for } 0.20, \ 1.87, \ 0.77, \ 1.00",
            r"\text{rectangular: } V_n = 0.6 F_y (2 h t) C_{vs}, \quad w = \frac{h}{t \sqrt{5 q}}",
            r"w \le 0.33: \ C_{vs} = 1.2; \quad w \le 0.97: \ C_{vs} = 1.2 - 0.62 (w - 0.33)",
            r"w \le 2.68: \ C_{vs} = \frac{5.02 - w}{1.62 + 3.55 w}; \quad \text{above: } C_{vs} = \frac{1.51}{w^2}",
            r"u_T > 0.2: \ U = u_a + u_b + (u_V + u_T)^2",
            r"u_T \le 0.2: \ U = u_a + \frac{8}{9} u_b \ (u_a \ge 0.2), \quad \frac{u_a}{2} + u_b \ (u_a < 0.2)",
        ],
    },
    "mechanical/G-7739": {
        "group": "steel-stainless",
        "slug": "g-7739-aisc-stainless-bolt",
        "featured_case": "G-7739-V1",
        "guidance": (
            "This is the strength of one bolt. Pass the shear strength to mechanical/G-7740, which checks the holes and adds up the group. Most stainless bolts are used without a slip check."
        ),
        "formulas_latex": [
            r"A_b = \frac{\pi d^2}{4}, \quad F_{nt} = 0.75 F_u",
            r"\begin{gathered} F_{nv} = c F_u, \\ F_u \le 825 \text{ MPa: } c = 0.45 \text{ (threads in the plane)}, \ 0.56 \text{ (excluded)} \end{gathered}",
            r"F_u > 825 \text{ MPa: } c = 0.40, \ 0.50; \quad L_j > 950 \text{ mm: } 0.833 c",
            r"V_n = F_{nv} A_b n_s k_f, \quad T_n = F_{nt} A_b",
            r"k_f = 1 - 0.0154 (t_{fl} - 6) \ge 0.85 \text{ for } t_{fl} > 6 \text{ mm}",
            r"V_c = \phi V_n \text{ or } \frac{V_n}{\Omega}, \quad T_c = \phi T_n \text{ or } \frac{T_n}{\Omega}, \quad \phi = 0.75, \ \Omega = 2.00",
            r"\text{precipitation hardening: } \phi = 0.67, \ \Omega = 2.25",
            r"f_v = \frac{V_r}{A_b n_s k_f}, \quad F'_{nt} = 1.3 F_{nt} - \frac{F_{nt} f_v}{\phi F_{nv}} \le F_{nt}",
            r"T_{cr} = \phi F'_{nt} A_b \quad (\text{ASD: } 1/\Omega \text{ for } \phi)",
            r"T_b = 0.7 F_{yb} A_s, \quad k_{sc} = 1 - \frac{\alpha T_r}{T_b} \ge 0, \quad \alpha = 1 \text{ (LRFD)}, \ 1.5 \text{ (ASD)}",
            r"\begin{gathered} R_s = \phi_s \mu h_f T_b n_s k_{sc}, \\ \mu = 0.20, \ 0.40, \ 0.50 \text{ (SSB, SSC, SSD)}, \quad h_f = 1 \text{ or } 0.85 \end{gathered}",
            r"\begin{gathered} \phi_s, \Omega_s = 1.00, 1.50 \text{ (standard)}; \ 0.85, 1.76 \text{ (oversized)}; \\ 0.70, 2.14 \text{ (long slot)} \end{gathered}",
        ],
    },
    "mechanical/G-7740": {
        "group": "steel-stainless",
        "slug": "g-7740-aisc-stainless-bolt-bearing",
        "featured_case": "G-7740-V1",
        "guidance": (
            "Stainless steel stretches a lot, so the hole deformation is usually limited. An end distance and a spacing that give full bearing make the best use of the plate. Bolt strengths come from mechanical/G-7739."
        ),
        "formulas_latex": [
            r"l_1 = l_e \text{ (end bolt)}, \ \frac{s}{2} \text{ (inner bolt)}, \quad l_2 = \min\left(l_s, \frac{g}{2}\right)",
            r"\text{limited: } r_b = 1.25 d t F_u, \quad r_t = 1.25 \frac{l_1}{2 d_h} d t F_u",
            r"\text{not limited: } r_b = 2.5 d t F_u \ \left(\frac{l_2}{d_h} > 1.5\right), \quad 2.0 d t F_u \text{ (otherwise)}",
            r"\text{not limited: } r_t = 2.5 \frac{l_1}{3 d_h} d t F_u",
            r"\text{long slot across: } r_b = 1.04 d t F_u, \quad r_t = 1.04 \frac{l_1}{2 d_h} d t F_u",
            r"\text{through bolt: } r_b = 1.8 F_y d t",
            r"r_e = \min(r_b, r_t(l_e)), \quad r_i = \min\left(r_b, r_t\left(\frac{s}{2}\right)\right)",
            r"R_n = m (r_e + (n - 1) r_i), \quad \phi = 0.75, \ \Omega = 2.00",
            r"\phi R_g = m \left(\min(\phi r_e, \phi r_n) + (n - 1) \min(\phi r_i, \phi r_n)\right)",
        ],
    },
    "mechanical/G-7741": {
        "group": "steel-stainless",
        "slug": "g-7741-aisc-stainless-weld",
        "featured_case": "G-7741-V1",
        "guidance": (
            "The plate beside the weld has its own strength: check it with mechanical/G-7742. Annealed plate strengths count next to a weld, also for cold-worked steel."
        ),
        "formulas_latex": [
            r"\text{fillet: } t_e = \frac{w}{\sqrt{2}}, \quad A_{we} = n t_e l_{eff}",
            r"R_n = 0.60 F_{EXX} A_{we} k_{ds}, \quad k_{ds} = 1 + 0.50 \sin^{1.5}\theta \text{ or } 1.0",
            r"\begin{gathered} \text{end-loaded, } l > 100 w: \ l_{eff} = \left(1.2 - \frac{0.002 l}{w}\right) l \le l; \\ l > 300 w: \ l_{eff} = 180 w \end{gathered}",
            r"l < 4 w: \ w = \frac{l}{4}",
            r"\text{group: } A_l = n t_e l_{eff}, \quad A_t = t_e l_t",
            r"R_n = 0.60 F_{EXX} \max(A_l + A_t, \ 0.85 A_l + 1.5 A_t)",
            r"\text{groove welds: } A_{we} = n t_e l; \quad \text{tension (CJP): } R_n = F_{EXX} A_{we}",
            r"\text{groove shear and PJP tension: } R_n = 0.60 F_{EXX} A_{we}",
            r"\text{PJP compression: } R_n = 0.90 F_{EXX} A_{we}",
            r"\phi = 0.75, \ \Omega = 2.00; \quad \text{PJP tension and compression: } \phi = 0.80, \ \Omega = 1.88",
        ],
    },
    "mechanical/G-7742": {
        "group": "steel-stainless",
        "slug": "g-7742-aisc-stainless-connecting-plate",
        "featured_case": "G-7742-V1",
        "guidance": (
            "Enter only the areas of the checks that apply. Go through each possible block for block shear. Bolts and welds are in mechanical/G-7739 to G-7741."
        ),
        "formulas_latex": [
            r"R_{ty} = 0.90 F_y A_g \quad (\Omega = 1.67)",
            r"R_{tu} = 0.75 F_u A_e \quad (\Omega = 2.00)",
            r"R_{vy} = 0.90 (0.60) C_v F_y A_{gv}, \quad C_v = 1.2 \quad (\Omega = 1.67)",
            r"R_{vu} = 0.75 (0.60) F_u A_{nv} \quad (\Omega = 2.00)",
            r"R_{bs} = 0.75 \left(\min(0.60 F_u A_{nv}, \ 0.60 C_v F_y A_{gv}) + U_{bs} F_u A_{nt}\right) \quad (\Omega = 2.00)",
            r"U_{bs} = 1.0 \text{ (uniform)}, \ 0.5 \text{ (nonuniform)}",
            r"\phi R_n = \text{the least of the strengths that were checked}",
        ],
    },
    "mechanical/G-7743": {
        "group": "steel-stainless",
        "slug": "g-7743-aisc-stainless-concentrated-force",
        "featured_case": "G-7743-V1",
        "guidance": (
            "If the web is not enough, a longer bearing plate is the cheapest remedy; stiffeners or a doubler plate come next. For square and rectangular tubes use mechanical/G-7744."
        ),
        "formulas_latex": [
            r"R_{fb} = 0.90 (6.25) F_{yf} t_f^2 \text{ (half for } x < 10 t_f), \quad \Omega = 1.67",
            r"R_{wy} = 1.00 F_{yw} t_w (5 k + l_b), \quad 2.5 k \text{ for } x \le d, \quad \Omega = 1.50",
            r"c = t_w^2 \sqrt{\frac{E F_{yw} t_f}{t_w}}, \quad r = \left(\frac{t_w}{t_f}\right)^{1.5}",
            r"x \ge \frac{d}{2}: \ R_{wc} = 0.75 (0.80) \left(1 + 3 \frac{l_b}{d} r\right) c, \quad \Omega = 2.00",
            r"x < \frac{d}{2}, \ \frac{l_b}{d} \le 0.2: \ R_{wc} = 0.75 (0.40) \left(1 + 3 \frac{l_b}{d} r\right) c",
            r"x < \frac{d}{2}, \ \frac{l_b}{d} > 0.2: \ R_{wc} = 0.75 (0.40) \left(1 + \left(\frac{4 l_b}{d} - 0.2\right) r\right) c",
            r"R_{wb} = \frac{0.90 (24) t_w^3 \sqrt{E F_{yw}}}{h} \text{ (half for } x < d/2), \quad \Omega = 1.67, \quad h = d - 2 k",
            r"q_s = \frac{h/t_w}{L_b/b_f}, \quad C_r = 6.6 \times 10^6 \text{ MPa} \ (3.3 \times 10^6 \text{ when yielded})",
            r"\text{restrained, } q_s \le 2.3: \ R_{ws} = \frac{0.85 C_r t_w^3 t_f}{h^2} (1 + 0.4 q_s^3), \quad \Omega = 1.76",
            r"\text{not restrained, } q_s \le 1.7: \ R_{ws} = \frac{0.85 C_r t_w^3 t_f}{h^2} (0.4 q_s^3)",
            r"R_{st} = R_u - \phi R_n \ge 0",
        ],
    },
    "mechanical/G-7744": {
        "group": "steel-stainless",
        "slug": "g-7744-aisc-stainless-tube-crippling",
        "featured_case": "G-7744-V1",
        "guidance": (
            "Take the four coefficients from Table J12.1 of AISC 370 for your load case: at the end or in the span, from one side or from both. The strength counts for the whole tube."
        ),
        "formulas_latex": [
            r"h = H - 2 (t + r), \quad r = 2 t \text{ if not known}",
            r"R_n = C t^2 F_y \left(1 - C_r \sqrt{\frac{r}{t}}\right) \left(1 + C_l \sqrt{\frac{l_b}{t}}\right) \left(1 - C_h \sqrt{\frac{h}{t}}\right)",
            r"\frac{h}{t} \le 60, \quad \frac{l_b}{t} \le 55, \quad \frac{l_b}{h} \le 3, \quad \frac{r}{t} \le 2",
            r"l_n = 1.5 h",
            r"\phi = 0.90, \quad \Omega = 1.67",
        ],
    },
    "mechanical/G-7745": {
        "group": "steel-stainless",
        "slug": "g-7745-aisc-stainless-panel-zone",
        "featured_case": "G-7745-V1",
        "guidance": (
            "The shear in the panel is the flange force of the beams less the shear of the column above. Check the web at the beam flanges with mechanical/G-7743."
        ),
        "formulas_latex": [
            r"u_a = \frac{\alpha P_r}{F_y A_g}, \quad \alpha = 1.0 \text{ (LRFD)}, \ 1.6 \text{ (ASD)}",
            r"R_n = 0.60 F_y (d_c t_w + x) k_a",
            r"\text{not in analysis: } x = 0, \quad k_a = 1 \ (u_a \le 0.4), \ 1.4 - u_a \text{ (above)}",
            r"\text{in analysis: } x = \frac{3 b_{cf} t_{cf}^2}{d_b}, \quad k_a = 1 \ (u_a \le 0.75), \ 1.9 - 1.2 u_a \text{ (above)}",
            r"V_c = 0.90 R_n \text{ (LRFD)}, \quad \frac{R_n}{1.67} \text{ (ASD)}",
            r"t_{req} = \frac{1}{d_c} \left(\frac{V_r R_n}{0.60 V_c F_y k_a} - x\right)",
            r"t_d = t_{req} - t_w \ge 0",
        ],
    },
    "mechanical/G-7746": {
        "group": "steel-stainless",
        "slug": "g-7746-aisc-stainless-round-truss",
        "featured_case": "G-7746-V1",
        "guidance": (
            "A chord with a thicker wall and wide branches make the joint strong. An overlap raises the strength of a K-joint but costs more to cut. For square tubes use mechanical/G-7747."
        ),
        "formulas_latex": [
            r"\beta = \frac{D_b}{D}, \quad \gamma = \frac{D}{2 t}",
            r"\text{T, Y: } P_c \sin\theta = F_y t^2 (3.1 + 15.6 \beta^2) \gamma^{0.2} Q_f",
            r"\text{cross: } P_c \sin\theta = F_y t^2 \frac{5.7}{1 - 0.81 \beta} Q_f",
            r"\text{K: } P_c \sin\theta = F_y t^2 (2.0 + 11.33 \beta) Q_g Q_f",
            r"Q_g = \gamma^{0.2} \left(1 + \frac{0.024 \gamma^{1.2}}{e^{0.5 g/t - 1.33} + 1}\right)",
            r"Q_f = 1 - 0.3 U_c (1 + U_c) \text{ (compression)}, \quad 1 \text{ (tension)}",
            r"D_b < D - 2 t: \ P_v = 0.6 F_y t \pi D_b \frac{1 + \sin\theta}{2 \sin^2\theta}",
            r"\phi, \Omega = 0.90, 1.67 \ (P_c); \quad 0.95, 1.58 \ (P_v)",
            r"l_{end} < D \left(1.25 - \frac{\beta}{2}\right): \ 50\,\% \text{ of the strength}",
            r"a = \frac{D_b}{2 \sin\theta} + \frac{D_{b2}}{2 \sin\theta_2} + g",
            r"e = \frac{a \sin\theta \sin\theta_2}{\sin(\theta + \theta_2)} - \frac{D}{2}",
            r"O_v = \frac{-100 g \sin\theta_i}{D_{bi}}",
        ],
    },
    "mechanical/G-7747": {
        "group": "steel-stainless",
        "slug": "g-7747-aisc-stainless-square-truss",
        "featured_case": "G-7747-V1",
        "guidance": (
            "Start with a gap joint and a chord of B/t below 25. If the strength is too low, a thicker chord helps more than thicker branches. For round tubes use mechanical/G-7746."
        ),
        "formulas_latex": [
            r"\beta_{eff} = \frac{B_{b1} + B_{b2}}{2 B}, \quad \gamma = \frac{B}{2 t}",
            r"\text{gap: } P_n \sin\theta = 9.8 F_y t^2 \beta_{eff} \gamma^{0.5} Q_f, \quad \phi = 0.90, \ \Omega = 1.67",
            r"0.4 \le Q_f = 1.3 - \frac{0.4 U_c}{\beta_{eff}} \le 1 \text{ (compression)}, \quad 1 \text{ (tension)}",
            r"\text{overlap: } i \text{ overlapping}, \ j \text{ other branch}, \quad \phi = 0.95, \ \Omega = 1.58",
            r"O_v < 50: \ P_{ni} = F_{yi} t_i \left(\frac{O_v}{50} (2 B_i - 4 t_i) + B_{eoi} + B_{eov}\right)",
            r"50 \le O_v < 80: \ P_{ni} = F_{yi} t_i (2 B_i - 4 t_i + B_{eoi} + B_{eov})",
            r"O_v \ge 80: \ P_{ni} = F_{yi} t_i (2 B_i - 4 t_i + B_i + B_{eov})",
            r"B_{eoi} = \frac{10}{B/t} \frac{F_y t}{F_{yi} t_i} B_i \le B_i",
            r"B_{eov} = \frac{10}{B_j/t_j} \frac{F_{yj} t_j}{F_{yi} t_i} B_i \le B_i",
            r"P_{nj} = P_{ni} \frac{F_{yj} A_j}{F_{yi} A_i}",
            r"a = \frac{B_{b1}}{2 \sin\theta_1} + \frac{B_{b2}}{2 \sin\theta_2} + g",
            r"e = \frac{a \sin\theta_1 \sin\theta_2}{\sin(\theta_1 + \theta_2)} - \frac{B}{2}",
            r"O_v = \frac{-100 g \sin\theta_i}{B_i}",
        ],
    },
    "mechanical/G-7748": {
        "group": "steel-joints",
        "slug": "g-7748-aisc-extended-end-plate",
        "featured_case": "G-7748-V1",
        "guidance": (
            "Choose the bolts first, then the plate. The hinge distance changes the moment at the column face, so run mechanical/G-7729 again with the value of this page. Then check the column with mechanical/G-7749."
        ),
        "formulas_latex": [
            r"h_o = d - \frac{t_{bf}}{2} + p_{fo}, \quad h_i = d - 1.5 t_{bf} - p_{fi}; \quad \text{8ES: also } h_o + p_b, \ h_i - p_b",
            r"d_{b,req} = \sqrt{\frac{2 M_f}{\pi \phi_n F_{nt} \Sigma h}}, \quad \phi_n = 0.90",
            r"t_{p,req} = \sqrt{\frac{1.11 M_f}{\phi_d F_{yp} Y_p}}, \quad \phi_d = 1.00",
            r"s = \frac{\sqrt{b_p g}}{2}, \quad p = \min(p_{fi}, s), \quad Y_i = h_i \left[\frac{b_p}{2}\left(\frac{1}{p} + \frac{1}{s}\right) + \frac{2}{g}(p + s)\right]",
            r"\text{4E: } Y_p = Y_i + \frac{b_p}{2}\left(\frac{h_o}{p_{fo}} - \frac{1}{2}\right)",
            r"\text{4ES, } d_e \le s: \ Y_p = Y_i + h_o \left[\frac{b_p}{2}\left(\frac{1}{p_{fo}} + \frac{1}{2 d_e}\right) + \frac{2}{g}(d_e + p_{fo})\right]",
            r"\text{4ES, } d_e > s: \ Y_p = Y_i + h_o \left[\frac{b_p}{2}\left(\frac{1}{s} + \frac{1}{p_{fo}}\right) + \frac{2}{g}(s + p_{fo})\right]",
            r"\text{8ES: } Y_p = \frac{b_p}{2}\left(\frac{h_1}{x} + \frac{h_2}{p_{fo}} + \frac{h_3}{p} + \frac{h_4}{s}\right) + \frac{2}{g} Y_e + g",
            r"Y_e = h_1 (e + \alpha p_b) + h_2 (p_{fo} + \beta p_b) + h_3 (p + \alpha p_b) + h_4 (s + \beta p_b)",
            r"d_e \le s: \ x = 2 d_e, \ e = d_e, \ \alpha = \tfrac{3}{4}, \ \beta = \tfrac{1}{4}; \quad \text{else: } x = e = s, \ \alpha = \tfrac{1}{4}, \ \beta = \tfrac{3}{4}",
            r"F_{fu} = \frac{M_f}{d - t_{bf}}",
            r"\text{4E: } \frac{F_{fu}}{2} \le \min\left(0.6 F_{yp} b_p t_p, \ 0.90 \cdot 0.6 F_{up} t_p (b_p - 2 (d_b + 3))\right)",
            r"h_{st} = p_{fo} + d_e \ (+ p_b), \quad L_{st} = \frac{h_{st}}{\tan 30^\circ}",
            r"t_s \ge \max\left(t_{bw} \frac{F_{yb}}{F_{ys}}, \ \frac{h_{st}}{0.56 \sqrt{E/F_{ys}}}\right)",
            r"\text{4E: } S_h = \min\left(\frac{d}{2}, 3 b_{bf}\right); \quad \text{stiffened: } S_h = L_{st} + t_p",
            r"U_s = \frac{V_u}{0.90 n_b F_{nv} A_b}, \quad n_b = 4 \text{ or } 8",
        ],
    },
    "mechanical/G-7749": {
        "group": "steel-joints",
        "slug": "g-7749-aisc-end-plate-column",
        "featured_case": "G-7749-V1",
        "guidance": (
            "Run it without continuity plates first. If the column flange is too thin, enter the plate thickness. When the flange is still too thin, only a heavier column helps."
        ),
        "formulas_latex": [
            r"\begin{gathered} h_o = d - \frac{t_{bf}}{2} + p_{fo}, \quad h_i = d - 1.5 t_{bf} - p_{fi}, \\ c = p_{fi} + t_{bf} + p_{fo}, \quad s = \frac{\sqrt{b_{cf} g}}{2} \end{gathered}",
            r"\text{four bolts: } Y_c = \frac{b_{cf}}{2} \frac{h_i + h_o}{s} + \frac{2}{g}\left[h_i \left(s + \frac{3 c}{4}\right) + h_o \left(s + \frac{c}{4}\right) + \frac{c^2}{2}\right] + \frac{g}{2}",
            r"\text{with plates: } Y_{cs} = \frac{b_{cf}}{2}\left[h_i \left(\frac{1}{s} + \frac{1}{p_{si}}\right) + h_o \left(\frac{1}{s} + \frac{1}{p_{so}}\right)\right] + \frac{2}{g} Y_a",
            r"Y_a = h_i (s + p_{si}) + h_o (s + p_{so})",
            r"\text{eight bolts: } h_1 = h_o + p_b, \ h_2 = h_o, \ h_3 = h_i, \ h_4 = h_i - p_b",
            r"\text{eight bolts: } Y_c = \frac{b_{cf}}{2} \frac{h_1 + h_4}{s} + \frac{2}{g} Y_b + \frac{g}{2}",
            r"Y_b = h_1 \left(p_b + \frac{c}{2} + s\right) + h_2 \left(\frac{p_b}{2} + \frac{c}{4}\right) + h_3 \left(\frac{p_b}{2} + \frac{c}{2}\right) + h_4 s",
            r"\text{with plates: } Y_{cs} = \frac{b_{cf}}{2}\left(\frac{h_1}{s} + \frac{h_2}{p_{so}} + \frac{h_3}{p_{si}} + \frac{h_4}{s}\right) + \frac{2}{g} Y_d + g",
            r"Y_d = h_1 \left(s + \frac{p_b}{4}\right) + h_2 \left(p_{so} + \frac{3 p_b}{4}\right) + h_3 \left(p_{si} + \frac{p_b}{4}\right) + h_4 \left(s + \frac{3 p_b}{4}\right) + p_b^2",
            r"p_{si} = p_{fi} + \frac{t_{bf} - t_{cp}}{2} \le s, \quad p_{so} = p_{fo} + \frac{t_{bf} - t_{cp}}{2}",
            r"t_{cf,req} = \sqrt{\frac{1.11 M_f}{\phi_d F_{yc} Y}}, \quad \phi_d = 1.00",
            r"R_{cf} = \frac{F_{yc} Y_c t_{cf}^2}{d - t_{bf}}, \quad F_{fu} = \frac{M_f}{d - t_{bf}}",
            r"\begin{gathered} l_b = t_{bf} + 2 w + 2 t_p, \quad R_{wy} = (6 C_t k_c + l_b) F_{yc} t_{cw}, \\ C_t = 0.5 \ (x < d_c), \ 1 \text{ (else)} \end{gathered}",
            r"c_w = t_{cw}^2 \sqrt{\frac{E F_{yc} t_{cf}}{t_{cw}}}, \quad r = \left(\frac{t_{cw}}{t_{cf}}\right)^{1.5}",
            r"x \ge \frac{d_c}{2}: \ R_{wc} = 0.75 \cdot 0.80 \left(1 + 3 \frac{l_b}{d_c} r\right) c_w",
            r"\begin{gathered} x < \frac{d_c}{2}: \ R_{wc} = 0.75 \cdot 0.40 \left(1 + 3 \frac{l_b}{d_c} r\right) c_w; \\ \frac{l_b}{d_c} > 0.2: \ 4 \frac{l_b}{d_c} - 0.2 \text{ in place of } 3 \frac{l_b}{d_c} \end{gathered}",
            r"F_{su} = F_{fu} - \min(R_{cf}, R_{wy}, R_{wc}) \ge 0",
        ],
    },
    "mechanical/G-7750": {
        "group": "steel-joints",
        "slug": "g-7750-aisc-double-tee",
        "featured_case": "G-7750-V1",
        "guidance": (
            "Check the holes in the beam flange with mechanical/G-7754 before you choose the bolts. A thicker tee flange reduces prying. The joint must also be stiff enough, see mechanical/G-7751."
        ),
        "formulas_latex": [
            r"F_f = \frac{M_f}{d + t_{st}}, \quad L_{vb} = s_{vb} \left(\frac{n_{vb}}{2} - 1\right), \quad S_h = S_1 + L_{vb}",
            r"r_v = \min\left(0.90 F_{nv} \frac{\pi d_{vb}^2}{4}, \ 2.4 d_{vb} t_{bf} F_{ub}, \ 2.4 d_{vb} t_{st} F_{ut}\right), \quad R_{vb} = n_{vb} r_v",
            r"W_w = 2 L_{vb} \tan 30^\circ + g_{vb}, \quad W = \min(W_T, W_w)",
            r"R_{sy} = F_{yt} W t_{st}, \quad R_{su} = 0.90 F_{ut} (W - 2 (d_{vht} + 2)) t_{st}",
            r"\lambda = \frac{2.60 (S_1 - t_{ft})}{t_{st}}; \quad \lambda \le 25: \ R_{sc} = R_{sy}",
            r"\lambda > 25: \ R_{sc} = 0.90 F_{cr} W t_{st}, \quad F_e = \frac{\pi^2 E}{\lambda^2}",
            r"F_{cr} = 0.658^{F_{yt}/F_e} F_{yt} \text{ for } \frac{F_{yt}}{F_e} \le 2.25, \quad \text{else } 0.877 F_e",
            r"\begin{gathered} b = \frac{1}{2}\left(g_{tb} - k_1 - \frac{t_{st}}{2}\right), \quad a = \frac{b_{ft} - g_{tb}}{2} \le 1.25 b, \\ b' = b - \frac{d_{tb}}{2}, \quad a' = a + \frac{d_{tb}}{2} \end{gathered}",
            r"p = \frac{2 W_T}{n_{tb}}, \quad \delta = 1 - \frac{d_{tht}}{p}, \quad T_3 = 0.90 F_{nt} \frac{\pi d_{tb}^2}{4}",
            r"T_1 = \frac{(1 + \delta) p F_{yt} t_{ft}^2}{4 b'}",
            r"T_2 = \frac{T_3 a' + p F_{yt} t_{ft}^2 / 4}{a' + b'}",
            r"R_{tf} = n_{tb} \min(T_1, T_2, T_3)",
            r"s = \frac{\sqrt{b_{fc} g_{ic}}}{2}, \quad p_s = \frac{g_{tb} - t_{cp}}{2} \le s, \quad b_c = \frac{g_{ic}}{2}, \quad a_c = \frac{b_{fc} - g_{ic}}{2}",
            r"Y_C = \frac{2}{b_c}\left[s + p_s + (a_c b_c + b_c^2)\left(\frac{1}{s} + \frac{1}{p_s}\right)\right]",
            r"t_{fc,req} = \sqrt{\frac{1.11 F_f}{\phi_d F_{yc} Y_C}}, \quad \phi_d = 1.00",
        ],
    },
    "mechanical/G-7751": {
        "group": "steel-joints",
        "slug": "g-7751-aisc-double-tee-stiffness",
        "featured_case": "G-7751-V1",
        "guidance": (
            "If the ratio is below 1, the frame analysis must count the joint as a spring with the stiffness of this page. The tee flange is usually the softest part."
        ),
        "formulas_latex": [
            r"\begin{gathered} b = \frac{1}{2}\left(g_{tb} - k_1 - \frac{t_{st}}{2}\right), \quad a = \frac{b_{ft} - g_{tb}}{2} \le 1.25 b, \\ b' = b - \frac{d_{tb}}{2}, \quad a' = a + \frac{d_{tb}}{2} \end{gathered}",
            r"p = \frac{2 W_T}{n_{tb}}, \quad I_{ft} = \frac{p t_{ft}^3}{12}",
            r"\beta_a = 1 + \frac{12 E I_{ft}}{G p t_{ft} a'^2}, \quad \beta_b = 1 + \frac{12 E I_{ft}}{G p t_{ft} b'^2}",
            r"K_{fl} = \frac{12 n_{tb} E I_{ft} (a' \beta_a + 3 b' \beta_b)}{b'^3 \beta_b (4 a' \beta_a + 3 b' \beta_b)}",
            r"K_{st} = \frac{t_{st} E (W_T - b_{fb})^2}{L_{stem} \left(W_T - b_{fb} + b_{fb} \ln(b_{fb}/W_T)\right)}",
            r"\begin{gathered} P_{slip} = n_{vb} \alpha \, 0.70 F_{nt} A_{vb} \mu, \quad \alpha = 1.00 \text{ (A325)}, \ 0.88 \text{ (A490)}, \\ K_{sl} = \frac{P_{slip}}{0.19 \text{ mm}} \end{gathered}",
            r"K_{ten} = \left(\frac{1}{K_{fl}} + \frac{1}{K_{st}} + \frac{1}{K_{sl}}\right)^{-1}, \quad K_{comp} = \left(\frac{1}{K_{st}} + \frac{1}{K_{sl}}\right)^{-1}",
            r"K_i = \frac{d^2 K_{ten} K_{comp}}{K_{ten} + K_{comp}}",
            r"K_{req} = \frac{18 E I_b}{L_o}, \quad R = \frac{K_i}{K_{req}}",
        ],
    },
    "mechanical/G-7752": {
        "group": "steel-joints",
        "slug": "g-7752-aisc-slotted-web",
        "featured_case": "G-7752-V1",
        "guidance": (
            "Choose the plate length first, because it sets the hinge distance and the slot length. Then size the welds of the shear plate for the shear and moment of this page."
        ),
        "formulas_latex": [
            r"C_{pr} = \frac{F_y + F_u}{2 F_y} \le 1.2, \quad M_{pr} = C_{pr} R_y F_y Z_b",
            r"S_h = l_p, \quad V_h = \frac{2 M_{pr}}{L_{cl} - 2 l_p} + V_g, \quad M_f = M_{pr} + V_h l_p",
            r"l_s = \min\left(1.5 b_f, \ 0.60 t_{bf} \sqrt{\frac{E}{R_y F_y}}, \ \frac{d}{2}, \ l_p + \frac{L_{cl}/2 - l_p}{10}\right)",
            r"0.9 l_s \le \text{slot length} \le 1.1 l_s",
            r"\frac{l_s}{3} \le l_p \le \min\left(\frac{l_s}{2}, 150 \text{ mm}\right)",
            r"25 \text{ mm} \le T - h \le 75 \text{ mm}",
            r"t_p \ge \max\left(\frac{2}{3} t_w, \ 10 \text{ mm}, \ C_{pr} \frac{6}{h^2} \frac{Z_b l_p}{L_{cl}/2 - l_p}\right)",
            r"\eta_p = \frac{t_p}{t_p + t_w}, \quad M_w = C_{pr} \eta_p \left(\frac{h}{T}\right)^2 \frac{t_w T^2}{4} R_y F_y",
            r"V_w = V_h \eta_p, \quad e_x = \frac{M_w}{V_w}",
        ],
    },
    "mechanical/G-7753": {
        "group": "steel-joints",
        "slug": "g-7753-aisc-cast-bolted-bracket",
        "featured_case": "G-7753-V1",
        "guidance": (
            "Take the size of the bracket from the maker and the tables of AISC 358. If the column flange is too thin, continuity plates or a heavier column are needed. Check the holes in a bolted beam flange with mechanical/G-7754."
        ),
        "formulas_latex": [
            r"r_{ut} = \frac{M_f}{d_{eff} n_{cb}} \le \phi_n F_{nt} \frac{\pi d_b^2}{4}, \quad \phi_n = 0.90",
            r"b_{cf} \ge \frac{2 (d_b + 3)}{1 - \frac{R_y F_{yf}}{R_t F_{uf}}}",
            r"t_{cf} \ge \sqrt{\frac{1.11 M_f}{\phi_d F_{yf} d_{eff} Y_m}}, \quad \phi_d = 1.00, \quad Y_m = 5.9, \ 6.5, \ 7.5 \text{ (2, 4, 6 bolts)}",
            r"F_{uf} = \frac{M_f}{d}",
            r"\begin{gathered} \text{welded: } l_w = 2 (L_{bb} - 64 - l), \\ l = 0 \ (b_{bf} \ge b_{bb}), \ 125 \text{ mm (narrower beam flange)} \end{gathered}",
            r"U_w = \frac{F_{uf}}{\phi_n \, 0.60 F_{EXX} l_w \, 0.707 w}",
            r"\text{bolted: } r_n = \min\left(F_{nv} \frac{\pi d_{bb}^2}{4}, \ 2.4 F_{ub} d_{bb} t_f, \ 1.2 l_c F_{ub} t_f\right)",
            r"R_{bb} = \phi_n \left(2 r_n(l_{ce}) + (n_{bb} - 2) r_n(l_{ci})\right)",
        ],
    },
    "mechanical/G-7754": {
        "group": "steel-joints",
        "slug": "g-7754-aisc-beam-flange-holes",
        "featured_case": "G-7754-V1",
        "guidance": (
            "Steel with a low ratio of yield to tensile strength allows larger holes. If the hole is too large, use smaller bolts of a higher grade or more rows."
        ),
        "formulas_latex": [
            r"Z_{net} = Z_b - 2 (d_{hole} + 2) t_{bf} (d - t_{bf})",
            r"M_u = R_t F_u Z_{net}, \quad M_p = R_y F_y Z_b",
            r"R = \frac{M_u}{M_p} \ge 1",
            r"d_{max} = \frac{Z_b}{2 t_{bf} (d - t_{bf})} \left(1 - \frac{R_y F_y}{R_t F_u}\right) - 2",
        ],
    },
    "mechanical/G-7755": {
        "group": "steel-joints",
        "slug": "g-7755-aisc-seismic-column-splice",
        "featured_case": "G-7755-V1",
        "guidance": (
            "Use this for all columns of a building with seismic detailing, also for gravity columns: the shear rule applies to them too. Then design the plates and bolts, for example with mechanical/G-6301."
        ),
        "formulas_latex": [
            r"V_x = \frac{F_y Z_x}{\alpha_s H} \ge V_o, \quad V_y = \frac{F_y Z_y}{\alpha_s H}",
            r"\text{complete penetration: } R_f = \max\left(\frac{0.5 R_y F_y b_f t_f}{\alpha_s}, T_f\right)",
            r"\text{partial penetration: } R_f = \max\left(\frac{0.5 R_y F_y b_f t_f}{\alpha_s}, 2 T_f\right)",
            r"\text{moment frame, bolted: } M_s = \frac{R_y F_y Z_x}{\alpha_s}, \quad V_w = \frac{F_y (Z_x + Z_{x2})}{\alpha_s H_c}",
            r"\text{moment frame, partial penetration: } E_f = 0.85 t_f",
            r"a_{min} = 1.2 \text{ m}; \quad \frac{H_c}{2} \ (H_c < 2.4 \text{ m}); \quad d_c \text{ (complete penetration)}",
        ],
    },
    "mechanical/G-7756": {
        "group": "steel-joints",
        "slug": "g-7756-aisc-seismic-column-base",
        "featured_case": "G-7756-V1",
        "guidance": (
            "Use the results as loads for the base plate, the anchor rods and the shear key. Check both axes of the column. If the anchorage cannot carry the full moment, a ductile base with yielding rods may use the smaller moment."
        ),
        "formulas_latex": [
            r"V_h = \frac{2 R_y F_y Z}{\alpha_s H}, \quad V_c = \min(V_h, V_o)",
            r"V_{min} = \frac{0.7 F_y Z}{\alpha_s H}, \quad 0 \text{ for ordinary systems}",
            r"V_b = \max(V_c + H_{br}, V_{min})",
            r"M_h = \frac{1.1 R_y F_y Z}{\alpha_s}",
            r"M_b = M_h + M_{br}; \quad \text{ductile base: } M_b = \min(M_h, M_o) + M_{br}",
            r"\text{single storey, simple connections: } V_b = V_o + H_{br}",
        ],
    },
    "mechanical/G-7757": {
        "group": "steel-joints",
        "slug": "g-7757-aisc-ordinary-frame-joint",
        "featured_case": "G-7757-V1",
        "guidance": (
            "For special moment frames use mechanical/G-7729 instead. Design the welds and the web joint for the moment and shear of this page."
        ),
        "formulas_latex": [
            r"M_p = F_y Z_b",
            r"\text{ordinary, rigid: } M_{min} = M_e = 1.1 R_y M_p",
            r"\begin{gathered} \text{ordinary, partially restrained: } M_{min} = 0.5 M_p \ (\text{one storey: } 0.5 M_{pc}), \\ M_e = 1.1 R_y M_n \end{gathered}",
            r"\text{intermediate: } M_{min} = 0.8 M_p \text{ at } 0.02 \text{ rad}, \quad M_e = 1.1 R_y M_p",
            r"E_{cl} = \frac{2 M_e}{L_c}, \quad V_r = E_{cl} + V_g",
            r"R = \frac{M_n}{M_{min}} \ge 1",
        ],
    },
    "mechanical/G-7758": {
        "group": "steel-systems",
        "slug": "g-7758-aisc-ordinary-truss-frame",
        "featured_case": "G-7758-V1",
        "guidance": (
            "A deeper truss lowers the chord force when column bending governs. Design the truss members for the end moment of this page together with the gravity loads."
        ),
        "formulas_latex": [
            r"F_1 = \frac{R_y F_y A_g}{\alpha_s}",
            r"F_2 = \frac{1.1 R_{yc} F_{yc} Z_c}{\alpha_s h}",
            r"F_3 = \frac{0.6 R_{yc} F_{yc} d_c t_w}{\alpha_s}",
            r"F_c = \min(F_1, F_2, F_3), \quad M_e = F_c h",
            r"V_e = \frac{2 M_e}{L}, \quad V_r = V_e + V_g",
        ],
    },
    "mechanical/G-7759": {
        "group": "steel-systems",
        "slug": "g-7759-aisc-special-truss-frame",
        "featured_case": "G-7759-V1",
        "guidance": (
            "Size the special segment for the required shear first. Then design all other truss members and the columns for the expected shear. A longer segment lowers the expected shear and the forces outside it."
        ),
        "formulas_latex": [
            r"V_1 = \frac{3.60 R_{yc} M_{nc}}{L_s}",
            r"V_2 = 0.036 E I \frac{L}{L_s^3}",
            r"V_3 = R_{yd} (P_{nt} + 0.3 P_{nc}) \sin\alpha, \quad \tan\alpha = \frac{h n}{L_s}",
            r"V_e = V_1 + V_2 + V_3, \quad M_e = \frac{V_e L}{2}",
            r"\phi V_c = \frac{4 \phi M_{nc}}{L_s}, \quad \phi = 0.90",
            r"\phi V_n = \phi V_c + \phi (P_{nt} + 0.3 P_{nc}) \sin\alpha",
            r"U_v = \frac{V_u}{\phi V_n}, \quad R_c = \frac{\phi V_c}{V_u} \ge 0.25",
            r"r = \frac{L_s}{n h}, \quad 0.67 \le r \le 1.5, \quad 0.1 \le \frac{L_s}{L} \le 0.5",
        ],
    },
    "mechanical/G-7760": {
        "group": "steel-systems",
        "slug": "g-7760-aisc-truss-segment-details",
        "featured_case": "G-7760-V1",
        "guidance": (
            "Use this after mechanical/G-7759, when the chords and diagonals are known. Each flange of both chords needs a brace at each end of the special segment."
        ),
        "formulas_latex": [
            r"P_{b1} = \frac{0.06 R_y F_y A_f}{\alpha_s}",
            r"P_{b2} = \frac{0.02 R_y P_{nc}}{\alpha_s}",
            r"\text{LRFD: } \beta_{br} = \frac{8 R_y P_{nc}}{0.75 L_{br}}; \quad \text{ASD: } \beta_{br} = 2.00 \frac{8 R_y P_{nc}}{1.5 L_{br}}",
            r"\text{LRFD: } U_a = \frac{2.2 P_u}{0.90 F_y A_g}; \quad \text{ASD: } U_a = \frac{2.2 P_u \cdot 1.67}{F_y A_g}",
            r"s_{max} = \frac{0.04 E r_y}{F_y}",
            r"P_e = \frac{R_{yd} F_{yd} b t}{\alpha_s}",
            r"P_x = 0.25 F_{yd} b t, \quad P_g = \frac{0.03 F_{yd} b t}{\alpha_s}, \quad \frac{b}{t} \le 2.5",
        ],
    },
    "mechanical/G-7761": {
        "group": "steel-systems",
        "slug": "g-7761-aisc-cantilever-column",
        "featured_case": "G-7761-V1",
        "guidance": (
            "A round or square tube avoids the bracing question. If the axial force is too high, use a larger section, because the limit does not depend on the length."
        ),
        "formulas_latex": [
            r"P_{max} = \frac{0.15 F_{yc} A_g}{\alpha_s}, \quad U_a = \frac{P_{rc}}{P_{max}}",
            r"\frac{M(z)}{M_{base}} = 1 - (1 - m) \frac{z}{H}, \quad s = \frac{H}{n}, \quad \mu = \frac{M_{upper}}{M_{lower}}",
            r"\text{I-section: } L_{bc} = (0.12 - 0.076 \mu) \frac{r_y E}{R_y F_{yc}}",
            r"\text{box: } L_{bc} = (0.17 - 0.10 \mu) \frac{r_y E}{R_y F_{yc}} \ge 0.10 \frac{r_y E}{R_y F_{yc}}",
            r"U_b = \max \frac{s}{L_{bc}}",
            r"H_0 = \frac{L_{bc}(\mu = m)}{2}, \quad L_p = 2 d",
        ],
    },
    "mechanical/G-7762": {
        "group": "steel-composite",
        "slug": "g-7762-aisc-composite-wall-plates",
        "featured_case": "G-7762-V1",
        "guidance": (
            "Choose the plate thickness from the bending strength in mechanical/G-7763 first. Studs between the ties shorten the free length of the plate. Thicker tie bars allow a wider spacing for the empty module."
        ),
        "formulas_latex": [
            r"\text{flange plates, coupled: } b_{max} = 1.05 t \sqrt{\frac{E}{R_y F_y}}, \quad U_p = \frac{b}{b_{max}}",
            r"\text{flange plates, coupled: } w_{max} = 0.38 t \sqrt{\frac{E}{2 \alpha + 1}} \le t_{sc}",
            r"\alpha = 1.7 \left(\frac{t_{sc}}{t} - 2\right) \left(\frac{t}{d_{tie}}\right)^4",
            r"\text{round ends: } w_{max} = 1.8 t \sqrt{\frac{E}{F_y}} \le t_{sc}",
            r"\text{round ends: } U_D = \frac{D/t_h}{0.044 E/F_y}",
            r"\text{round ends: } T_1 = 2 \frac{w_2}{w_1} t^2 F_y",
            r"T_2 = \frac{t F_y t_{sc}}{4} \frac{w_2}{w_1} \frac{6}{18 (t_{sc}/w_{min})^2 + 1}",
            r"T_{req} = T_1 + T_2, \quad U_t = \frac{T_{req}}{F_{yt} \pi d_{tie}^2 / 4}",
        ],
    },
    "mechanical/G-7763": {
        "group": "steel-composite",
        "slug": "g-7763-aisc-composite-wall-bending",
        "featured_case": "G-7763-V1",
        "guidance": (
            "Compression up to a point raises the moment strength, tension lowers it, so check the smallest and the largest axial force. Then check shear with mechanical/G-7764 and the plates with mechanical/G-7762."
        ),
        "formulas_latex": [
            r"f_d = 0.85 f'_c, \quad t_c = t_{sc} - 2 t",
            r"C = \frac{N + 2 t F_y b - f_d (A_{ce} - A_x)}{4 t F_y + f_d t_c}",
            r"M_n = 2 A_e F_{ye} \left(\frac{b}{2} + x_s\right) + 2 t F_y C (b - C) + M_c",
            r"M_c = f_d \left[A_{ce} \left(\frac{b}{2} + x_c\right) + \frac{t_c C (b - C)}{2} - A_x \left(\frac{b}{2} - x_x\right)\right]",
            r"\text{flange plates: } A_e = t_{sc} t_e, \quad x_s = \frac{t_e}{2}, \quad A_{ce} = A_x = 0",
            r"\text{half round: } A_e = \frac{\pi (D^2 - d_i^2)}{8}, \quad x_s = \frac{D^3 - d_i^3}{12 A_e}, \quad d_i = D - 2 t_e",
            r"\text{half round: } A_{ce} = \frac{\pi d_i^2}{8}, \quad x_c = \frac{2 d_i}{3 \pi}, \quad A_x = 0",
            r"\text{full round: } A_e = \frac{\pi (D^2 - d_i^2)}{4}, \quad A_{ce} = \frac{\pi d_i^2}{4}, \quad x_s = x_c = \frac{\sqrt{D^2 - t_c^2}}{2}",
            r"\text{full round: } A_x = \frac{D^2}{4} \arcsin\frac{t_c}{D} - \frac{x_s t_c}{2}, \quad x_x = \frac{t_c^3}{12 A_x} - x_s",
            r"\phi = 0.90; \quad M_{pe}: \ F_y \to R_y F_y, \ f'_c \to 1.3 f'_c",
            r"M_f = 1.1 M_{pe}, \quad \text{coupled walls } 1.2 M_{pe}",
        ],
    },
    "mechanical/G-7764": {
        "group": "steel-composite",
        "slug": "g-7764-aisc-composite-wall-shear",
        "featured_case": "G-7764-V1",
        "guidance": (
            "Put the three stiffness values into the frame model first. The shear strength is usually high; bending in mechanical/G-7763 governs tall walls."
        ),
        "formulas_latex": [
            r"A_{sw} = 2 t b, \quad A_s = A_{sw} + 2 t_{sc} t_f, \quad A_c = b t_c, \quad t_c = t_{sc} - 2 t",
            r"E_c = 0.043 w_c^{1.5} \sqrt{f'_c}, \quad E_s = 200000 \text{ MPa}, \quad G_s = 77200 \text{ MPa}",
            r"K_s = G_s A_{sw}, \quad K_{sc} = \frac{0.7 E_c A_c E_s A_{sw}}{4 E_s A_{sw} + E_c A_c}",
            r"V_n = \frac{K_s + K_{sc}}{\sqrt{3 K_s^2 + K_{sc}^2}} A_{sw} F_y, \quad \phi = 0.90",
            r"EI_{eff} = E_s I_s + 0.35 E_c I_c",
            r"EA_{eff} = E_s A_s + 0.45 E_c A_c, \quad GA_{eff} = K_s + 0.4 E_c A_c",
            r"P_{no} = F_y A_s + 0.85 f'_c A_c, \quad P_e = \frac{\pi^2 EI_y}{L_c^2}",
            r"\frac{P_{no}}{P_e} \le 2.25: \ P_n = 0.658^{P_{no}/P_e} P_{no}; \quad \text{else } P_n = 0.877 P_e",
            r"\phi T_n = 0.90 F_y A_s, \quad \phi P_n = 0.90 P_n",
        ],
    },
    "mechanical/G-7765": {
        "group": "steel-composite",
        "slug": "g-7765-aisc-composite-coupling-beam",
        "featured_case": "G-7765-V1",
        "guidance": (
            "Aim for a moment use close to 1. A stronger beam than needed raises the forces of the walls in mechanical/G-7766. If shear governs, use thicker webs and thinner flanges."
        ),
        "formulas_latex": [
            r"h_c = d - 2 t_f, \quad b_c = b - 2 t_w, \quad f_d = 0.85 f'_c",
            r"C = \frac{2 t_w F_y h_c}{4 t_w F_y + f_d b_c}",
            r"M_n = F_y b t_f (d - t_f) + \left(2 t_w F_y + \frac{f_d b_c}{2}\right) C (h_c - C)",
            r"V_n = 0.6 F_y \, 2 t_w h_c + 0.1575 h_c b_c \sqrt{f'_c} \text{ (MPa)}, \quad \phi = 0.90",
            r"M_{pe}, V_{ne}: \ F_y \to R_y F_y, \ f'_c \to 1.3 f'_c",
            r"M_j = 1.2 M_{pe}, \quad V_j = \frac{2.4 M_{pe}}{L_{cb}}, \quad R_v = \frac{V_j}{V_{ne}} \le 1",
            r"U_f = \frac{b_c/t_f}{2.37 \sqrt{E/(R_y F_y)}}, \quad U_w = \frac{h_c/t_w}{2.66 \sqrt{E/(R_y F_y)}}",
        ],
    },
    "mechanical/G-7766": {
        "group": "steel-composite",
        "slug": "g-7766-aisc-coupled-wall-forces",
        "featured_case": "G-7766-V1",
        "guidance": (
            "Run it for both directions of the earthquake if the walls differ. Then check each wall with mechanical/G-7763 for its own axial force and moment, and with mechanical/G-7764 for the shear."
        ),
        "formulas_latex": [
            r"\gamma_1 = \frac{\Sigma (1.2 M_{pe})}{\Sigma M_{ucb}}",
            r"P_w = \frac{2.4 n M_{pe}}{L_{cb}}",
            r"M_a = \gamma_1 M_{ot}, \quad \kappa = \frac{P_w L_w}{M_a}",
            r"M_1 = \frac{EI_1}{EI_1 + EI_2} (M_a - P_w L_w), \quad M_2 = M_a - P_w L_w - M_1",
            r"P_1 = P_g + P_w, \quad P_2 = P_g - P_w",
            r"V_1 = 4 \gamma_1 V_{base} \frac{EI_1}{EI_1 + EI_2}, \quad V_2 = 4 \gamma_1 V_{base} - V_1",
        ],
    },
    "mechanical/G-7775": {
        "group": "steel-sections",
        "slug": "g-7775-aisc-existing-steel-tests",
        "featured_case": "G-7775-P1",
        "guidance": (
            "Use one set of results for one kind of steel, and separate yield from tensile strength. With few coupons the factor k is large, so a few more tests often raise the strength that you may use. Without tests, start from the default values of mechanical/G-7767."
        ),
        "formulas_latex": [
            r"F_L = F_{avg} - k \sigma_t",
            r"F_e = F_{avg}",
            r"\begin{gathered} P(T \le k \sqrt{n}) = 0.90, \\ T \text{: noncentral } t, \ n - 1 \text{ degrees of freedom}, \ \delta = 1.645 \sqrt{n} \end{gathered}",
        ],
    },
    "mechanical/G-7776": {
        "group": "steel-combined",
        "slug": "g-7776-aisc-existing-beam-column",
        "featured_case": "G-7776-V1",
        "guidance": (
            "Take the factors m from mechanical/G-7769 for the same axial force and performance level. Give the moments of the linear analysis as they are, because the factors m already count the yielding. If the axial limit governs, more ductility does not help: the column needs more area or less load."
        ),
        "formulas_latex": [
            r"p = \frac{P_{UF}}{P_{ye}}, \quad c = \frac{P_{UF}}{P_C}",
            r"f(r) = 1 - \frac{r}{2} \text{ for } r < 0.2 \kappa, \quad \frac{9}{8} (1 - r) \text{ above}",
            r"M_{pcx} = f(p) M_{pex}, \quad M_{pcy} = f(p) M_{pey}",
            r"\text{wide flange: } M_{pcy} = \left(1 - \frac{p}{4}\right) M_{pey} \text{ for } p < 0.4 \kappa, \quad \frac{3}{2} (1 - p) M_{pey} \text{ above}",
            r"U_s = \frac{1}{\kappa} \left(\frac{M_x}{m_x M_{pcx}} + \frac{M_y}{m_y M_{pcy}}\right)",
            r"M_{Cx} = f(c) \min(M_{LTB}, M_{LBx}), \quad M_{Cy} = M_{pcy} \text{ or } f(c) M_{LBy}",
            r"m_e = m - (m - 1) \frac{M_{pe} - M_{CE}}{M_{pe} - 0.7 M_{y1}} \ge 1",
            r"U_m = \frac{1}{\kappa} \left(\frac{M_x}{m_{ex} M_{Cx}} + \frac{M_y}{m_{ey} M_{Cy}}\right)",
            r"\text{compression: } U_y = \frac{P_{UF}}{0.75 \kappa P_{ye}}, \quad U_b = \frac{P_{UF}}{\kappa P_C}",
            r"\text{tension yielding: } U_t = \frac{P_{UD}}{m_t \kappa P_C}",
            r"U = \max(U_s, U_m, U_y, U_b, U_t)",
        ],
    },
    "mechanical/G-7777": {
        "group": "steel-joints",
        "slug": "g-7777-aisc-partially-restrained-joint",
        "featured_case": "G-7777-V1",
        "guidance": (
            "The result also names the part that fails first. Give this part to mechanical/G-7772 to get the factor m and the permitted rotation. Use the reduced stiffness of the beam in the frame model, otherwise the drift comes out too small."
        ),
        "formulas_latex": [
            r"M_{CE} = \min(M_1, M_2, M_3, M_4)",
            r"M_1 = R_v d_b",
            r"M_2 = \min(F_{ye} A_g, F_{ue} A_e) (d_b + t)",
            r"\text{angle: } M_3 = R_t (d_b + b), \quad M_4 = \frac{w t^2 F_{ye}}{2 (b - t/2)} (d_b + b)",
            r"\text{tee: } M_3 = R_t (d_b + t), \quad M_4 = \frac{w t_f^2 F_{ye}}{b - t/2} (d_b + t)",
            r"I_{adj} = \frac{1}{\frac{6 E}{L K_\theta} + \frac{1}{I_b}}, \quad E = 200\,000 \text{ MPa}",
        ],
    },
    "mechanical/G-7778": {
        "group": "steel-joints",
        "slug": "g-7778-aisc-partial-penetration-splice",
        "featured_case": "G-7778-V1",
        "guidance": (
            "The depth of the unwelded part matters most, so measure it by ultrasonic testing if you can. Take the fracture toughness from a test at the lowest service temperature. Old weld metal can be brittle, see the default toughness in mechanical/G-7767."
        ),
        "formulas_latex": [
            r"x = \frac{a_0}{t_{fu}}, \quad F = (2.3 - 1.6 x) \, 4.6 x",
            r"\sigma_f = \frac{K_{IC}}{F \sqrt{\pi a_0}}",
            r"\sigma_n = F_{ue} (1 - x)",
            r"\sigma_{cr} = \min(\sigma_f, \sigma_n, F_{ye})",
            r"\sigma_{UF} = \frac{P_{UF}}{A_g} + \frac{M_x}{S_x} + \frac{M_y}{S_y}",
            r"U = \frac{\sigma_{UF}}{\kappa \sigma_{cr}}",
        ],
    },
    "mechanical/G-7779": {
        "group": "steel-joints",
        "slug": "g-7779-aisc-existing-gusset-plate",
        "featured_case": "G-7779-V1",
        "guidance": (
            "A thick gusset with little free length cannot rotate, and then the brace loses ductility. Give the ductility limit of this page to mechanical/G-7773 for the brace. Stronger welds at the edges of the gusset are often the cheapest repair."
        ),
        "formulas_latex": [
            r"K_\theta = \frac{E B_w t_p^3}{3 L_{avg}}, \quad E = 200\,000 \text{ MPa}",
            r"M_{CE} = \frac{F_{ye} B_w t_p^2}{6}",
            r"\lambda = \frac{K L_{avg} \sqrt{12}}{t_p}, \quad K = 0.65 \text{ (corner)}, \ 1.2 \text{ (midspan)}",
            r"\begin{gathered} F_e = \frac{\pi^2 E}{\lambda^2}, \quad F_{cr} = 0.658^{F_{yL}/F_e} F_{yL} \text{ for } \frac{F_{yL}}{F_e} \le 2.25, \\ \text{else } 0.877 F_e \end{gathered}",
            r"\begin{gathered} T_{CL} = q F_{yL} B_w t_p, \quad P_{CL} = q F_{cr} B_w t_p, \\ q = 1, \text{ or } 0.75 \text{ without weld toughness} \end{gathered}",
            r"r_w = \max\left(\frac{F_{ye} t_p}{f_{tCE}}, 0.75\right), \quad 0.75 \text{ for full-penetration welds}",
            r"\theta_{gp} = 0.11 \min\left(\frac{L_{ell}}{t_p}, 8\right)^{0.33} r_w^{-0.57}",
            r"n_p = \frac{L_c \theta_{gp}^2}{2 \Delta_C} \ge 1",
            r"U_t = \frac{T_{UF}}{\kappa T_{CL}} \le 1.2 \ (1.0 \text{ without rotation}), \quad U_c = \frac{P_{UF}}{\kappa P_{CL}} \le 1",
        ],
    },
    "mechanical/G-7780": {
        "group": "steel-systems",
        "slug": "g-7780-aisc-existing-braced-frame",
        "featured_case": "G-7780-V1",
        "guidance": (
            "Take the expected strengths of the brace first. In old V-braced frames the beam is often too weak for the unbalanced force; a column under the joint or a stronger beam solves this. Check the braces themselves with mechanical/G-7773."
        ),
        "formulas_latex": [
            r"Q_1 = (T_{CE} - 0.3 P_{CE}) \sin\theta, \quad H_1 = (T_{CE} + 0.3 P_{CE}) \cos\theta",
            r"Q_2 = (T_{CE} - P_{CE}) \sin\theta, \quad H_2 = (T_{CE} + P_{CE}) \cos\theta",
            r"M_{beam} = \frac{w L^2}{8} \pm \frac{Q L}{4} \quad (+ \text{ inverted V}, \ - \text{ V})",
            r"m = 2.5 - 1.5 s, \quad m = 1 \text{ for immediate occupancy}",
            r"s = \max\left(\frac{\lambda - \lambda_p}{\lambda_r - \lambda_p}, \frac{L_b - L_p}{L_r - L_p}\right), \quad 0 \le s \le 1",
            r"U = \frac{M_{beam}}{m \kappa M_C}",
            r"V_{link} = \min\left(V_{CE}, \frac{2 M_{CE}}{e}\right), \quad V_{cap} = 1.25 V_{link}, \quad M_{cap} = \frac{V_{cap} e}{2}",
            r"\rho_e = \frac{e V_{CE}}{M_{CE}}",
            r"P_{ysc} = A_{core} F_{ye}, \quad T_{max} = \omega P_{ysc}, \quad P_{max} = \beta \omega P_{ysc}",
        ],
    },
    "mechanical/G-7781": {
        "group": "steel-columns",
        "slug": "g-7781-aisc-iron-column",
        "featured_case": "G-7781-V1",
        "guidance": (
            "Find out first whether the column is cast or wrought iron. Drill small holes to measure the wall, because old cast cores often shifted and one side is thin. Cast iron must stay in compression, so keep eccentric loads and drift moments away from it."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_c}{r}, \quad F_e = \frac{\pi^2 E}{\lambda^2}",
            r"\text{cast iron, } E = 138\,000 \text{ MPa: } F_{cr} = 117 \text{ MPa for } \lambda \le 108, \quad F_e \text{ above}",
            r"\text{wrought iron, } E = 170\,000 \text{ MPa, } \frac{F_{yL}}{F_e} \le 2.25: \ F_{cr} = 0.658^{F_{yL}/F_e} F_{yL}",
            r"\text{wrought iron, } \frac{F_{yL}}{F_e} > 2.25: \ F_{cr} = 0.877 F_e",
            r"P_{CL} = F_{cr} A_g, \quad U = \frac{P_{UF}}{\kappa P_{CL}}",
            r"\sigma_{min} = \frac{P_{UF}}{A_g} - \frac{M_{UF}}{S}, \quad \sigma_{max} = \frac{P_{UF}}{A_g} + \frac{M_{UF}}{S}",
            r"\text{cast iron: } \sigma_{min} \ge 0, \quad M_0 = \frac{P_{UF} S}{A_g}",
        ],
    },
    "mechanical/G-7782": {
        "group": "steel-composite",
        "slug": "g-7782-aisc-sc-wall-detailing",
        "featured_case": "G-7782-V1",
        "guidance": (
            "Start here for a new wall. Choose ties that yield before they break, because the wall then gets better factors in all later checks. Next find the stiffness with mechanical/G-7783 and the strengths with mechanical/G-7784."
        ),
        "formulas_latex": [
            r"\rho = \frac{2 t_p}{t_{sc}}, \quad 0.015 \le \rho \le 0.10",
            r"f_{c,min} = \max(28 \text{ MPa}, (0.04 + 0.80 \rho) F_y)",
            r"\lambda_{max} = 1.20 \sqrt{\frac{E_s}{F_y}}, \quad 1.0 \sqrt{\frac{E_s}{F_y}} \text{ next to joints}",
            r"s_1 = c_1 \sqrt{\frac{Q_{cv} L_d}{T_p}}, \quad T_p = F_y t_p \text{ (LRFD)}, \ \frac{F_y t_p}{1.5} \text{ (ASD)}",
            r"s_2 = c_1 \sqrt{\frac{2.5 Q_{cv} t_{sc}}{F_y t_p}}",
            r"c_1 = 1.0 \text{ (yielding)}, \ 0.7 \text{ (nonyielding)}, \quad s_{max} = \min(s_1, s_2)",
            r"\alpha = 1.7 \left(\frac{t_{sc}}{t_p} - 2\right) \left(\frac{t_p}{D_{tie}}\right)^4, \quad D_{tie} = \sqrt{\frac{4 A_{tie}}{\pi}}",
            r"s_{t,max} = \min\left(0.38 t_p \sqrt{\frac{E_s}{2 \alpha + 1}}, \ t_{sc}\right)",
            r"\text{tie yields: } F_{ny} \le 0.85 F_{nr}",
        ],
    },
    "mechanical/G-7783": {
        "group": "steel-composite",
        "slug": "g-7783-aisc-sc-wall-stiffness",
        "featured_case": "G-7783-V1",
        "guidance": (
            "Give the thickness, modulus and density of the equivalent wall to the elastic shell elements. The shear stiffness depends on the shear force, so run the model once, put the force in here and run it again. Use separate models for normal operation and for accident heat."
        ),
        "formulas_latex": [
            r"E_c = 0.043 w_c^{1.5} \sqrt{f'_c}, \quad t_c = t_{sc} - 2 t_p",
            r"I_s = \frac{t_p (t_{sc} - t_p)^2}{2}, \quad I_c = \frac{t_c^3}{12}",
            r"c_2 = 0.48 \rho \frac{E_s}{E_c} + 0.10, \quad \rho = \frac{2 t_p}{t_{sc}}",
            r"EI_{eff} = (E_s I_s + c_2 E_c I_c) \left(1 - \frac{\Delta T_{avg}}{83}\right) \ge E_s I_s",
            r"GA_{un} = G_s A_s + G_c A_c, \quad G_c = 2000 \sqrt{f'_c}, \quad A_s = 2 t_p, \quad A_c = t_c",
            r"S_{cr} = \frac{0.17 \sqrt{f'_c}}{G_c} GA_{un}",
            r"GA_{cr} = 0.5 \bar\rho_s^{-0.42} G_s A_s, \quad \bar\rho_s = \frac{A_s F_y}{83 A_c \sqrt{f'_c}}",
            r"\begin{gathered} S_{rxy} \le S_{cr}: \ GA_{eff} = GA_{un}; \\ S_{rxy} > 2 S_{cr} \text{ or accident heat: } GA_{eff} = GA_{cr} \end{gathered}",
            r"\text{between: } GA_{eff} = GA_{un} - (GA_{un} - GA_{cr}) \frac{S_{rxy} - S_{cr}}{S_{cr}}",
            r"t_m = \sqrt{\frac{6 EI_{eff}}{(1 + \nu) GA_{eff}}}, \quad E_m = \frac{12 EI_{eff}}{t_m^3}",
            r"\gamma_m = \frac{7850 \cdot 2 t_p + w_c t_c}{t_m}",
            r"M_{th} = \frac{EI_{eff} \alpha_s \Delta T_g}{t_{sc}}",
        ],
    },
    "mechanical/G-7784": {
        "group": "steel-composite",
        "slug": "g-7784-aisc-sc-wall-strength",
        "featured_case": "G-7784-V1",
        "guidance": (
            "First check the wall with mechanical/G-7782, because these strengths hold only for a wall that follows the detailing rules. Out-of-plane shear is often the weak point, and closer ties raise it most. Then use the strengths in mechanical/G-7785 for forces that act together."
        ),
        "formulas_latex": [
            r"A_s = 2 t_p, \quad A_{sn} = A_s \frac{A_n}{A_g}, \quad t_c = t_{sc} - 2 t_p",
            r"T_n = \min(F_y A_s, F_u A_{sn}), \quad \phi = 0.90 \text{ and } 0.75, \ \Omega = 1.67 \text{ and } 2.00",
            r"P_{no} = F_y A_{sn} + 0.85 f'_c t_c, \quad P_e = \frac{\pi^2 (E_s I_s + 0.60 E_c I_c)}{L_c^2}",
            r"\begin{gathered} P_n = 0.658^{P_{no}/P_e} P_{no} \text{ for } \frac{P_{no}}{P_e} \le 2.25, \quad \text{else } 0.877 P_e, \\ \phi = 0.75, \ \Omega = 2.00 \end{gathered}",
            r"M_n = F_y t_p t_{sc}, \quad \phi = 0.90, \ \Omega = 1.67",
            r"V_{ni} = \frac{K_s + K_{sc}}{\sqrt{3 K_s^2 + K_{sc}^2}} F_y A_s \le F_y A_s, \quad \phi = 0.90, \ \Omega = 1.67",
            r"K_s = G_s A_s, \quad K_{sc} = \frac{0.7 (E_c A_c)(E_s A_s)}{4 E_s A_s + E_c A_c}",
            r"V_{conc} = 0.166 \sqrt{f'_c} \, t_c, \quad \text{ties up to } \frac{t_{sc}}{2} \text{ apart: } V_{no} = V_{conc} + V_s",
            r"V_s = \xi \frac{t_c}{s_{tl}} \frac{F_t}{s_{tt}}, \quad \xi = 1.0 \text{ (yielding)}, \ 0.5 \text{ (nonyielding)}",
            r"\text{ties further apart: } V_{no} = \max\left(V_{conc}, \frac{F_t}{s_{tt}}\right)",
            r"\begin{gathered} \text{out of plane: } \phi = 0.90, \ \Omega = 1.67 \text{ with yielding ties}, \\ 0.75 \text{ and } 2.00 \text{ otherwise} \end{gathered}",
        ],
    },
    "mechanical/G-7785": {
        "group": "steel-composite",
        "slug": "g-7785-aisc-sc-wall-interaction",
        "featured_case": "G-7785-V1",
        "guidance": (
            "Take the forces from the elastic model with the stiffness of mechanical/G-7783, averaged over a panel no larger than twice the wall thickness (once near openings and joints). Take the strengths from mechanical/G-7784. Run every load combination of mechanical/G-7788, because the worst one is not always the largest force."
        ),
        "formulas_latex": [
            r"S'_x = \frac{S_{rx}}{2} \pm \frac{M_{rx}}{j_x t_{sc}}, \quad S'_y = \frac{S_{ry}}{2} \pm \frac{M_{ry}}{j_y t_{sc}}",
            r"S'_{xy} = \frac{S_{rxy}}{2} \pm \frac{M_{rxy}}{0.67 t_{sc}}",
            r"j = 0.9, \text{ or } 0.67 \text{ for a membrane force} \le -0.6 P_{no}",
            r"S_{max}, S_{min} = \frac{S'_x + S'_y}{2} \pm \sqrt{\left(\frac{S'_x - S'_y}{2}\right)^2 + S'^2_{xy}}",
            r"T_{ci} = \frac{1.00 T_{ni}}{2}, \quad P_{ci} = \frac{0.80 P_{no}}{2}, \quad V_{ci} = \frac{0.95 V_{ni}}{2}",
            r"\text{ASD: } T_{ci} = \frac{T_{ni}}{3.00}, \quad P_{ci} = \frac{P_{no}}{3.76}, \quad V_{ci} = \frac{V_{ni}}{3.16}",
            r"S_{max} + S_{min} \ge 0: \ U_h = \frac{S_{max} + S_{min}}{2 T_{ci}} + \frac{S_{max} - S_{min}}{2 V_{ci}}",
            r"S_{max} > 0 \text{ and } S_{max} + S_{min} < 0: \ U_h = \frac{S_{max}}{V_{ci}} - \frac{S_{max} + S_{min}}{P_{ci}}",
            r"S_{max} \le 0: \ U_h = \frac{-S_{min}}{P_{ci}}",
            r"\begin{gathered} V_{cx} = 0.75 V_{nx}, \quad V_{cc} = 0.75 V_{conc} \quad (\text{ASD: } /2.00), \\ U_v = \max\left(\frac{V_{rx}}{V_{cx}}, \frac{V_{ry}}{V_{cy}}\right) \end{gathered}",
            r"r_t = \frac{V_{rx} - V_{cc}}{V_{cx} - V_{cc}} + \frac{V_{ry} - V_{cc}}{V_{cy} - V_{cc}}",
            r"r_s = \frac{\sqrt{V_{rx}^2 + V_{ry}^2} \, s^2}{0.9 t_{sc} \Psi Q_{cv}}, \quad \Psi = 1.0 \text{ (yielding connectors)}, \ 0.5",
            r"\begin{gathered} U_{vs} = r_t^n + r_s^n, \quad n = 2 \text{ (yielding ties)}, \ \tfrac{5}{3} \text{ (nonyielding)}, \\ \text{if } V_{rx} \text{ and } V_{ry} > V_{cc} \end{gathered}",
            r"U_m = \max(U_h \text{ of both halves}), \quad U = \max(U_m, U_v, U_{vs})",
        ],
    },
    "mechanical/G-7787": {
        "group": "steel-composite",
        "slug": "g-7787-aisc-sc-wall-missile",
        "featured_case": "G-7787-V1",
        "guidance": (
            "Use the missile list of the site licence, and check each missile on its own. If the wall fails, more concrete slows the missile much better than a thicker plate. Check the bending of the wall under the impact too, with the ductility limits of mechanical/G-7786."
        ),
        "formulas_latex": [
            r"K_p = \frac{14.95}{\sqrt{f'_c}}, \quad W_p = 9.81 m_p",
            r"x_c = 0.511 \sqrt{K_p N W_p d \left(\frac{V_i}{d}\right)^{1.8}} \text{ for } \frac{x_c}{d} \le 2",
            r"x_c = 0.0652 K_p N W_p \left(\frac{V_i}{d}\right)^{1.8} + d \text{ above}",
            r"K_{psc} = 2.073 - 0.661 K_p + 0.688 \frac{\alpha_p d}{t_c} + 0.835 \frac{x_c}{t_c}, \quad x_{sc} = K_{psc} x_c",
            r"q = \frac{t_c}{\alpha_p d}, \quad B = \frac{d}{K_p W_p N K_{psc}}",
            r"q \le 2.65: \ V_p = 3.724 d \left(\frac{B}{K_{psc}} \left(2.2 - \sqrt{4.84 - 1.2 q}\right)^2\right)^{5/9}",
            r"q < 3.27: \ V_p = 2.10 d \left(\frac{B}{K_{psc}} \left(\frac{q}{1.29} - 0.53\right)^2\right)^{5/9}",
            r"q \ge 3.27: \ V_p = 4.56 d \left(B \left(\frac{q}{1.29} - 0.53 - K_{psc}\right)\right)^{5/9}",
            r"\theta = \frac{45^\circ}{(t_c/d)^{1/3}}, \quad r_2 = r_1 + (t_c - x_{sc}) \tan\theta",
            r"m_{cf} = \frac{\pi}{3} \rho_c (t_c - x_{sc}) (r_1^2 + r_1 r_2 + r_2^2), \quad 0 \text{ for } x_{sc} \ge t_c",
            r"V_r = \sqrt{\frac{V_i^2 - V_p^2}{1 + m_{cf}/m_p}}",
            r"t_{p,min} = \frac{458 V_r^2 (m_p + m_{cf})}{d^2 \sigma_r}",
            r"\sigma_r = 5.1 F_y + 696 \text{ for } t_p \ge 6 \text{ mm}, \quad 3.9 F_y + 441 \text{ below (MPa)}",
        ],
    },
    "mechanical/G-7788": {
        "group": "steel-systems",
        "slug": "g-7788-aisc-nuclear-load-combinations",
        "featured_case": "G-7788-V1",
        "guidance": (
            "Enter the force that each load gives in one member, with its sign. Run it once for each kind of force, such as the axial force and the moment. Look at both the largest and the smallest value, because a change of sign can govern bolts and anchors."
        ),
        "formulas_latex": [
            r"Q = \max(L_r, S, R), \quad Y = Y_r + Y_j + Y_m",
            r"\text{NB2-1: } 1.4 (D + R_o + F) + T_o + C",
            r"\text{NB2-2: } 1.2 (D + R_o + F) + 1.6 (L + H) + 0.5 Q + 1.2 T_o + 1.4 C",
            r"\text{NB2-3: } 1.2 (D + R_o + F) + 1.6 Q + 0.8 (L + H) + 1.2 T_o + 1.4 C",
            r"\text{NB2-4: } 1.2 (D + F + R_o) + W + 0.8 L + 1.6 H + 0.5 Q + T_o + C",
            r"\text{NB2-5: } 1.2 (D + F + R_o) + 1.6 E_o + 0.8 L + 1.6 H + 0.2 Q + T_o + C",
            r"\text{NB2-6: } D + 0.8 L + C + T_o + R_o + E_s + F + H",
            r"\text{NB2-7: } D + 0.8 L + T_o + R_o + W_t + F + H",
            r"\text{NB2-8: } D + 0.8 L + C + 1.2 P_a + R_a + T_a + F + H",
            r"\text{NB2-9: } D + 0.8 L + P_a + R_a + T_a + Y + 0.7 E_s + F + H",
            r"\text{NB2-10: } D + L + R_o + F + H + T_o + C",
            r"\text{NB2-11: } D + Q + R_o + F + H + T_o + C",
            r"\text{NB2-12: } D + F + 0.75 (L + H + Q) + T_o + C",
            r"\text{NB2-13: } D + R_o + F + 0.6 W + 0.75 (L + H + Q) + C + T_o",
            r"\text{NB2-14: } D + R_o + F + E_o + 0.75 (L + H + Q) + C + T_o",
            r"\text{NB2-15: } D + L + C + R_o + T_o + E_s + F + H",
            r"\text{NB2-16: } D + L + R_o + T_o + W_t + F + H",
            r"\text{NB2-17: } D + L + C + P_a + R_a + T_a + F + H",
            r"\text{NB2-18: } D + L + P_a + R_a + T_a + Y + 0.7 E_s + F + H",
            r"D \text{ or } F \text{ that stabilizes: } 0.90 \text{ of its factor (LRFD)}, \ 0.60 \text{ (ASD)}",
        ],
    },
}
