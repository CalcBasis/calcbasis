"""Catalog presentation of masonry structures (IDs J-1xxx to J-4xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

MASONRY_GROUPS = {
    "masonry-material": {
        "name": "Strength and stiffness of masonry",
        "name_zh": "砌体强度与变形指标",
        "description": (
            "Design strength of brick, block and grouted masonry in compression, tension, bending and "
            "shear, with the adjustment factors, and its stiffness, movement and friction."
        ),
    },
    "masonry-buildings": {
        "name": "Masonry buildings: scheme and slenderness",
        "name_zh": "砌体房屋静力方案与高厚比",
        "description": (
            "Static scheme from the cross walls, effective heights, slenderness of walls and columns, "
            "walls with pilasters or tie columns, and the moments from wind and floor beams."
        ),
    },
    "masonry-strength-checks": {
        "name": "Strength checks of plain masonry",
        "name_zh": "无筋砌体承载力",
        "description": (
            "Compression with eccentricity, T sections, local compression below loads, beam ends, pads "
            "and bearing beams, bending, and shear along the joints."
        ),
    },
    "masonry-lintels": {
        "name": "Lintels, cantilevers and canopies in masonry",
        "name_zh": "过梁、挑梁与雨篷",
        "description": (
            "Loads on lintels, brick lintels with and without bars, and the overturning and local "
            "pressure of balcony beams and canopies that a masonry wall holds."
        ),
    },
    "masonry-reinforced": {
        "name": "Composite and reinforced masonry",
        "name_zh": "组合砌体与配筋砌体",
        "description": (
            "Brick walls with concrete tie columns, and walls of grouted blocks with bars under axial "
            "force, moment and shear."
        ),
    },
    "masonry-eurocode": {
        "name": "Masonry walls to Eurocode 6",
        "name_zh": "欧标砌体墙",
        "description": (
            "Unreinforced masonry walls to EN 1996-1-1 and EN 1996-3: vertical load, beams on walls, "
            "shear walls, wind and earth pressure."
        ),
    },
    "masonry-india": {
        "name": "Masonry walls to IS 1905",
        "name_zh": "印度标准砌体墙",
        "description": (
            "Unreinforced masonry walls to the Indian code IS 1905: vertical load, and free-standing walls in the wind."
        ),
    },
    "masonry-seismic": {
        "name": "Masonry buildings in earthquakes (GB/T 50011)",
        "name_zh": "砌体房屋抗震（国标）",
        "description": (
            "Masonry buildings in earthquakes to the Chinese codes GB/T 50011 and GB 55002: limits of "
            "storeys and height, stiffness of the walls, sharing of the storey shear, and shear "
            "resistance of brick and block walls."
        ),
    },
    "masonry-strengthening": {
        "name": "Strengthening of masonry (GB 50702)",
        "name_zh": "砌体加固（国标）",
        "description": (
            "Strengthening of old masonry to the Chinese codes GB 50702 and JGJ 116: concrete and mortar "
            "layers, steel angles, prestressed struts, fibre sheets, wire ropes, pilasters and added "
            "columns."
        ),
    },
    "masonry-appraisal": {
        "name": "Testing and appraisal of old masonry",
        "name_zh": "砌体检测与鉴定",
        "description": (
            "Tests on site to GB/T 50315 with jacks, shear tests and the rebound hammer, their "
            "evaluation, the seismic index of brick buildings to GB 50023 and safety grades to GB 50292."
        ),
    },
    "masonry-arches": {
        "name": "Masonry arches",
        "name_zh": "砖石拱",
        "description": (
            "Thrust line and least thickness of circular masonry arches, the thrust of flat and segmental "
            "arches over openings with their piers, and the forces in hinged parabolic arches."
        ),
    },
}

MASONRY_SYMBOLS = {
    "f_vg": r"f_{vg}",
    "f_g0": r"f_{g0}",
    "f_tm": r"f_{tm}",
    "f_tm1": r"f_{tm1}",
    "f_tm2": r"f_{tm2}",
    "α_T": r"\alpha_T",
    "ε_s": r"\varepsilon_s",
    "ΔL_T": r"\Delta L_T",
    "ΔL_s": r"\Delta L_s",
    "β_lim": r"\beta_{lim}",
    "β_p": r"\beta_p",
    "β_w": r"\beta_w",
    "β_n": r"\beta_n",
    "μ_2w": r"\mu_{2w}",
    "μ_2n": r"\mu_{2n}",
    "M_cl": r"M_{cl}",
    "M_cu": r"M_{cu}",
    "H_0w": r"H_{0w}",
    "H_0n": r"H_{0n}",
    "H_0u": r"H_{0u}",
    "H_0c": r"H_{0c}",
    "H_0l": r"H_{0l}",
    "H_0b": r"H_{0b}",
    "H_i1": r"H_{i1}",
    "b_sp": r"b_{sp}",
    "N_ub": r"N_{ub}",
    "e_max": r"e_{max}",
    "τ_u": r"\tau_u",
    "r_σ": r"r_\sigma",
    "φ_b": r"\varphi_b",
    "φ_com": r"\varphi_{com}",
    "φ_0g": r"\varphi_{0g}",
    "f_y'": r"f_y'",
    "A_s'": r"A_s'",
    "a_s'": r"a_s'",
    "M_ov": r"M_{ov}",
    "M_max": r"M_{max}",
    "V_max": r"V_{max}",
    "r_min": r"r_{min}",
    "A_sh": r"A_{sh}",
    "f_yh": r"f_{yh}",
    "L_b": r"L_b",
    "ρ_w": r"\rho_w",
    "σ_s": r"\sigma_s",
    "f_vk0": r"f_{vk0}",
    "f_v,lim": r"f_{v,lim}",
    "f_b,u": r"f_{b,u}",
    "f_m,u": r"f_{m,u}",
    "f_xk1": r"f_{xk1}",
    "f_xk2": r"f_{xk2}",
    "k_tef": r"k_{tef}",
    "l_efm": r"l_{efm}",
    "N_Edc": r"N_{Edc}",
    "N_Rdc": r"N_{Rdc}",
    "N_Rd,i": r"N_{Rd,i}",
    "N_Rd,m": r"N_{Rd,m}",
    "M_Ed1": r"M_{Ed1}",
    "M_Ed2": r"M_{Ed2}",
    "M_Rd1": r"M_{Rd1}",
    "M_Rd2": r"M_{Rd2}",
    "e_mk": r"e_{mk}",
    "f_t1": r"f_{t1}",
    "f_t2": r"f_{t2}",
    "f_ta": r"f_{ta}",
    "SR": r"SR",
    "SR_max": r"SR_{max}",
    "W_max": r"W_{max}",
    "t_min": r"t_{min}",
    "t_pl": r"t_{pl}",
    "n_max": r"n_{max}",
    "H_max": r"H_{max}",
    "H_a": r"H_a",
    "r_max": r"r_{max}",
    "s_max": r"s_{max}",
    "ρ_o": r"\rho_o",
    "h_o": r"h_o",
    "η_o": r"\eta_o",
    "δ_b": r"\delta_b",
    "V_j": r"V_j",
    "s_j": r"s_j",
    "τ_j": r"\tau_j",
    "j_m": r"j_m",
    "τ_m": r"\tau_m",
    "V_m": r"V_m",
    "s_K": r"s_K",
    "s_G": r"s_G",
    "h_i": r"h_i",
    "b_i": r"b_i",
    "t_i": r"t_i",
    "m_i": r"m_i",
    "η_i": r"\eta_i",
    "G_i": r"G_i",
    "f_vE": r"f_{vE}",
    "f_v": r"f_v",
    "σ_0": r"\sigma_0",
    "ζ_N": r"\zeta_N",
    "ζ_t": r"\zeta_t",
    "n_c": r"n_c",
    "b_c": r"b_c",
    "s_c": r"s_c",
    "f_t": r"f_t",
    "A_s1": r"A_{s1}",
    "f_yc": r"f_{yc}",
    "V_R": r"V_R",
    "V_h": r"V_h",
    "V_c": r"V_c",
    "γ_RE": r"\gamma_{RE}",
    "ρ_h": r"\rho_h",
    "ζ_s": r"\zeta_s",
    "A_c": r"A_c",
    "A_sc": r"A_{sc}",
    "A_c1": r"A_{c1}",
    "f_y1": r"f_{y1}",
    "A_c2": r"A_{c2}",
    "A_s2": r"A_{s2}",
    "f_y2": r"f_{y2}",
    "V_k": r"V_k",
    "ζ_c": r"\zeta_c",
    "n_A": r"n_A",
    "n_V": r"n_V",
    "v_m": r"v_m",
    "V_w": r"V_w",
    "h_m": r"h_m",
    "f_m0": r"f_{m0}",
    "t_c": r"t_c",
    "N_R": r"N_R",
    "N_0": r"N_0",
    "N_e": r"N_e",
    "e_a": r"e_a",
    "V_cs": r"V_{cs}",
    "r_V": r"r_V",
    "V_sj": r"V_{sj}",
    "E_m0": r"E_{m0}",
    "A_a": r"A_a",
    "E_a": r"E_a",
    "f_a": r"f_a",
    "φ_a": r"\varphi_a",
    "N_m": r"N_m",
    "M_m": r"M_m",
    "N_a": r"N_a",
    "M_a": r"M_a",
    "σ_a": r"\sigma_a",
    "σ_R": r"\sigma_R",
    "e_m": r"e_m",
    "A_p'": r"A_p'",
    "f_py'": r"f_{py}'",
    "φ_1": r"\varphi_1",
    "σ_p'": r"\sigma_p'",
    "N_1": r"N_1",
    "N_p": r"N_p",
    "A_min": r"A_{min}",
    "φ_0": r"\varphi_0",
    "r_h": r"r_h",
    "A_f": r"A_f",
    "V_F": r"V_F",
    "f_f": r"f_f",
    "α_f": r"\alpha_f",
    "V_rw": r"V_{rw}",
    "f_rw": r"f_{rw}",
    "A_rw": r"A_{rw}",
    "α_rw": r"\alpha_{rw}",
    "b_f": r"b_f",
    "t_w": r"t_w",
    "b_p": r"b_p",
    "d_p": r"d_p",
    "f_m": r"f_m",
    "β_0": r"\beta_0",
    "h_T": r"h_T",
    "y_1": r"y_1",
    "A_m0": r"A_{m0}",
    "A_m": r"A_m",
    "t_w0": r"t_{w0}",
    "A_0": r"A_0",
    "η_P": r"\eta_P",
    "η_j": r"\eta_j",
    "η_0": r"\eta_0",
    "η_k": r"\eta_k",
    "r_A": r"r_A",
    "A_1": r"A_1",
    "A_2": r"A_2",
    "A_3": r"A_3",
    "A_4": r"A_4",
    "η_c": r"\eta_c",
    "η_m": r"\eta_m",
    "H_0": r"H_0",
    "A_s": r"A_s",
    "f_1": r"f_1",
    "f_2": r"f_2",
    "f_k": r"f_k",
    "δ_f": r"\delta_f",
    "γ_f": r"\gamma_f",
    "V_o": r"V_o",
    "V_g": r"V_g",
    "v_g": r"v_g",
    "h_1": r"h_1",
    "h_2": r"h_2",
    "h_l": r"h_l",
    "e_b": r"e_b",
    "e_h": r"e_h",
    "e_ib": r"e_{ib}",
    "e_ih": r"e_{ih}",
    "β_max": r"\beta_{max}",
    "γ_a": r"\gamma_a",
    "γ_w": r"\gamma_w",
    "γ_Q": r"\gamma_Q",
    "N_t": r"N_t",
    "h_min": r"h_{min}",
    "l_n": r"l_n",
    "l_c": r"l_c",
    "h_b": r"h_b",
    "h_w": r"h_w",
    "H_t": r"H_t",
    "b_h": r"b_h",
    "h_h": r"h_h",
    "g_b": r"g_b",
    "g_w": r"g_w",
    "q_f": r"q_f",
    "q_u": r"q_u",
    "F_u": r"F_u",
    "q_s": r"q_s",
    "l_0": r"l_0",
    "Q_1": r"Q_1",
    "Q_2": r"Q_2",
    "q_c": r"q_c",
    "h_w0": r"h_{w0}",
    "r_w": r"r_w",
    "r_b": r"r_b",
    "n_f": r"n_f",
    "M_1": r"M_1",
    "M_2": r"M_2",
    "M_1j": r"M_{1j}",
    "M_2j": r"M_{2j}",
    "M_b": r"M_b",
    "N_bt": r"N_{bt}",
    "M_bj": r"M_{bj}",
    "e_0": r"e_0",
    "α_M": r"\alpha_M",
    "η_N": r"\eta_N",
    "ψ_M": r"\psi_M",
    "α_Mj": r"\alpha_{Mj}",
    "V_1": r"V_1",
    "V_2": r"V_2",
    "V_b": r"V_b",
    "β_v": r"\beta_v",
    "V_1b": r"V_{1b}",
    "V_2b": r"V_{2b}",
    "h_t": r"h_t",
    "Q_R": r"Q_R",
    "u_V": r"u_V",
    "u_Q": r"u_Q",
    "ξ_1": r"\xi_1",
    "ξ_2": r"\xi_2",
    "b_n": r"b_n",
    "s_n": r"s_n",
    "f_n": r"f_n",
    "φ_n": r"\varphi_n",
    "φ_0n": r"\varphi_{0n}",
    "ξ_b": r"\xi_b",
    "η_s": r"\eta_s",
    "r_m": r"r_m",
    "N_u": r"N_u",
    "f_y": r"f_y",
    "f_c": r"f_c",
    "v_c": r"v_c",
    "k_c": r"k_c",
    "f_cm": r"f_{cm}",
    "ε_m": r"\varepsilon_m",
    "E_lt": r"E_{lt}",
    "u_L": r"u_L",
    "ε_σ": r"\varepsilon_{\sigma}",
    "φ_min": r"\varphi_{min}",
    "φ_max": r"\varphi_{max}",
    "ε_min": r"\varepsilon_{min}",
    "ε_max": r"\varepsilon_{max}",
    "α_min": r"\alpha_{min}",
    "α_max": r"\alpha_{max}",
    "E_1": r"E_1",
    "E_2": r"E_2",
    "E_3": r"E_3",
    "t_2": r"t_2",
    "t_3": r"t_3",
    "t_4": r"t_4",
    "l_3": r"l_3",
    "l_4": r"l_4",
    "w_3": r"w_3",
    "w_4": r"w_4",
    "M_d": r"M_d",
    "k_m": r"k_m",
    "l_a": r"l_a",
    "d_a": r"d_a",
    "q_lat": r"q_{lat}",
    "N_ad": r"N_{ad}",
    "N_md": r"N_{md}",
    "M_md": r"M_{md}",
    "M_w": r"M_w",
    "h_ef": r"h_{ef}",
    "t_ef": r"t_{ef}",
    "n_st": r"n_{st}",
    "h_s": r"h_s",
    "h_tot": r"h_{tot}",
    "b_min": r"b_{min}",
    "l_f": r"l_f",
    "l_r": r"l_r",
    "a_b": r"a_b",
    "w_Ek": r"w_{Ek}",
    "l_by": r"l_{by}",
    "l_w": r"l_w",
    "c_A": r"c_A",
    "u_s": r"u_s",
    "S_w": r"S_w",
    "S_req": r"S_{req}",
    "c_t": r"c_t",
    "V_s": r"V_s",
    "V_lim": r"V_{lim}",
    "e_Ed": r"e_{Ed}",
    "u_N": r"u_N",
    "F_k": r"F_k",
    "s_v": r"s_v",
    "n_t": r"n_t",
    "n_W": r"n_W",
    "F_Ed": r"F_{Ed}",
    "F_d": r"F_d",
    "s_h": r"s_h",
    "h_max": r"h_{max}",
    "h/t": r"h/t",
    "l/t": r"l/t",
    "l_a/t": r"l_a/t",
    "e/t": r"e/t",
    "q_Ed": r"q_{Ed}",
    "l_cl": r"l_{cl}",
    "l_ef": r"l_{ef}",
    "h_cr": r"h_{cr}",
    "t_r": r"t_r",
    "A_req": r"A_{req}",
    "M_tot": r"M_{tot}",
    "b_ef": r"b_{ef}",
    "f_vd": r"f_{vd}",
    "f_vd0": r"f_{vd0}",
    "a_v": r"a_v",
    "a_x": r"a_x",
    "A_sw": r"A_{sw}",
    "V_Rd1": r"V_{Rd1}",
    "V_Rd2": r"V_{Rd2}",
    "a_s": r"a_s",
    "f_yd": r"f_{yd}",
    "S_G1": r"S_{G1}",
    "S_G2": r"S_{G2}",
    "S_Q": r"S_{Q}",
    "ψ_c": r"\psi_{c}",
    "γ_L": r"\gamma_{L}",
    "R_d": r"R_{d}",
    "S_d": r"S_{d}",
    "S_h": r"S_{h}",
    "S_Gd": r"S_{Gd}",
    "S_Qd": r"S_{Qd}",
    "g_k": r"g_{k}",
    "β_gz": r"\beta_{gz}",
    "μ_s": r"\mu_{s}",
    "μ_z": r"\mu_{z}",
    "w_0": r"w_{0}",
    "g_Eh": r"g_{Eh}",
    "u_w": r"u_{w}",
    "u_E": r"u_{E}",
    "M_E": r"M_{E}",
    "α_x": r"\alpha_{x}",
    "α_y": r"\alpha_{y}",
    "M_A": r"M_{A}",
    "M_B": r"M_{B}",
    "M_Ae": r"M_{Ae}",
    "R_s": r"R_{s}",
    "R_w": r"R_{w}",
    "r_I": r"r_{I}",
    "q_1": r"q_{1}",
    "q_2": r"q_{2}",
    "ρ_v": r"\rho_{v}",
    "ρ_c": r"\rho_{c}",
    "ρ_hm": r"\rho_{hm}",
    "ρ_vm": r"\rho_{vm}",
    "n_o": r"n_{o}",
    "L_w": r"L_{w}",
    "y_c": r"y_{c}",
    "φ_g": r"\varphi_{g}",
    "l_l": r"l_{l}",
    "l_lc": r"l_{lc}",
    "l_h": r"l_{h}",
    "l_e": r"l_{e}",
    "u_ρ": r"u_{\rho}",
    "η_v": r"\eta_{v}",
    "d_h": r"d_{h}",
    "n_h": r"n_{h}",
    "d_v": r"d_{v}",
    "s_hm": r"s_{hm}",
    "s_vm": r"s_{vm}",
    "n_e": r"n_{e}",
    "d_e": r"d_{e}",
    "d_t": r"d_{t}",
    "λ_K": r"\lambda_{K}",
    "K_1": r"K_{1}",
    "K_2": r"K_{2}",
    "λ_max": r"\lambda_{max}",
    "K_cf": r"K_{cf}",
    "K_cw": r"K_{cw}",
    "K_b": r"K_{b}",
    "E_i": r"E_{i}",
    "I_i": r"I_{i}",
    "η_u": r"\eta_{u}",
    "K_w1": r"K_{w1}",
    "K_f1": r"K_{f1}",
    "V_f": r"V_{f}",
    "r_f": r"r_{f}",
    "V_w1": r"V_{w1}",
    "V_f1": r"V_{f1}",
    "A_sv": r"A_{sv}",
    "f_yv": r"f_{yv}",
    "V_u": r"V_{u}",
    "M_u": r"M_{u}",
    "k_e": r"k_{e}",
    "e_N": r"e_{N}",
    "x_b": r"x_{b}",
    "N_c": r"N_{c}",
    "h_f'": r"h_f'",
    "b_f'": r"b_f'",
    "z/H_b": r"z/H_b",
    "e/b": r"e/b",
    "e/h": r"e/h",
    "k_s": r"k_{s}",
    "H_1": r"H_{1}",
    "L_1": r"L_{1}",
    "C_z": r"C_{z}",
    "b_s": r"b_{s}",
    "μ_1": r"\mu_{1}",
    "μ_2": r"\mu_{2}",
    "H_0m": r"H_{0m}",
    "L_max": r"L_{max}",
    "L_t": r"L_{t}",
    "s_T": r"s_{T}",
    "s_s": r"s_{s}",
    "b_o": r"b_{o}",
    "a_o": r"a_{o}",
    "n_b": r"n_{b}",
    "n_r": r"n_{r}",
    "n_1": r"n_{1}",
    "l_t": r"l_{t}",
    "M_k": r"M_{k}",
    "M_q": r"M_{q}",
    "f_d": r"f_{d}",
    "u_d": r"u_{d}",
    "u_t": r"u_{t}",
    "I_0": r"I_{0}",
    "A_i": r"A_{i}",
    "A_b": r"A_{b}",
    "ξ_0": r"\xi_{0}",
    "ξ_0g": r"\xi_{0g}",
    "g_E": r"g_{E}",
    "k_g": r"k_{g}",
    "ψ_1": r"\psi_{1}",
    "ψ_2": r"\psi_{2}",
    "A_ij": r"A_{ij}",
    "r_K": r"r_{K}",
    "A_b0": r"A_{b0}",
    "β_c": r"\beta_{c}",
    "β_cij": r"\beta_{cij}",
    "A_bij": r"A_{bij}",
    "β_s": r"\beta_{s}",
    "η_req": r"\eta_{req}",
    "γ_0": r"\gamma_{0}",
    "r_β": r"r_{\beta}",
    "G_R": r"G_{R}",
    "G_o": r"G_{o}",
    "d_R": r"d_{R}",
    "E_u": r"E_{u}",
    "f_min": r"f_{min}",
    "f_max": r"f_{max}",
    "ξ_m": r"\xi_{m}",
    "N_v": r"N_{v}",
    "A_v": r"A_{v}",
    "f_vm": r"f_{vm}",
    "f_i": r"f_{i}",
    "G_5": r"G_{5}",
    "G_1": r"G_{1}",
    "ΔT": r"\Delta T",
    "A_h": r"A_{h}",
    "A_p": r"A_{p}",
    "A_r": r"A_{r}",
    "A_smin": r"A_{smin}",
    "A_t": r"A_{t}",
    "A_tmin": r"A_{tmin}",
    "A_x": r"A_{x}",
    "A_y": r"A_{y}",
    "E_m": r"E_{m}",
    "F_a": r"F_{a}",
    "F_c": r"F_{c}",
    "F_s": r"F_{s}",
    "F_t": r"F_{t}",
    "F_v": r"F_{v}",
    "G_m": r"G_{m}",
    "H_min": r"H_{min}",
    "H_u": r"H_{u}",
    "I_w": r"I_{w}",
    "L_2": r"L_{2}",
    "M_min": r"M_{min}",
    "M_x": r"M_{x}",
    "M_y": r"M_{y}",
    "N_x": r"N_{x}",
    "P_0": r"P_{0}",
    "Q_A": r"Q_{A}",
    "Q_c": r"Q_{c}",
    "Q_w": r"Q_{w}",
    "Q_x": r"Q_{x}",
    "S_g": r"S_{g}",
    "S_max": r"S_{max}",
    "V_A": r"V_{A}",
    "V_B": r"V_{B}",
    "W_0": r"W_{0}",
    "W_1": r"W_{1}",
    "W_2": r"W_{2}",
    "W_f": r"W_{f}",
    "W_m": r"W_{m}",
    "W_p": r"W_{p}",
    "W_q": r"W_{q}",
    "W_req": r"W_{req}",
    "W_x": r"W_{x}",
    "W_y": r"W_{y}",
    "a_P": r"a_{P}",
    "a_gS": r"a_{gS}",
    "a_p": r"a_{p}",
    "a_r": r"a_{r}",
    "b_1": r"b_{1}",
    "b_2": r"b_{2}",
    "b_4": r"b_{4}",
    "b_4min": r"b_{4min}",
    "b_5": r"b_{5}",
    "b_5min": r"b_{5min}",
    "b_a": r"b_{a}",
    "d_b": r"d_{b}",
    "d_s": r"d_{s}",
    "e_1": r"e_{1}",
    "e_g": r"e_{g}",
    "f_b": r"f_{b}",
    "f_bM": r"f_{bM}",
    "f_cc": r"f_{cc}",
    "f_ce": r"f_{ce}",
    "f_cek": r"f_{cek}",
    "f_st": r"f_{st}",
    "f_u": r"f_{u}",
    "g_Ek": r"g_{Ek}",
    "h_f": r"h_{f}",
    "h_p": r"h_{p}",
    "l_1": r"l_{1}",
    "l_av": r"l_{av}",
    "l_min": r"l_{min}",
    "l_o": r"l_{o}",
    "l_s": r"l_{s}",
    "m_D": r"m_{D}",
    "m_c": r"m_{c}",
    "m_f": r"m_{f}",
    "m_s": r"m_{s}",
    "m_w": r"m_{w}",
    "n_l": r"n_{l}",
    "n_s": r"n_{s}",
    "p_min": r"p_{min}",
    "p_x": r"p_{x}",
    "p_y": r"p_{y}",
    "q_NA": r"q_{NA}",
    "r_H": r"r_{H}",
    "r_e": r"r_{e}",
    "r_l": r"r_{l}",
    "r_o": r"r_{o}",
    "r_p": r"r_{p}",
    "r_r": r"r_{r}",
    "r_z": r"r_{z}",
    "s_e": r"s_{e}",
    "s_p": r"s_{p}",
    "t_f": r"t_{f}",
    "t_s": r"t_{s}",
    "u_P": r"u_{P}",
    "u_x": r"u_{x}",
    "u_y": r"u_{y}",
    "w_f": r"w_{f}",
    "x_1": r"x_{1}",
    "x_2": r"x_{2}",
    "γ_1": r"\gamma_{1}",
    "γ_Eh": r"\gamma_{Eh}",
    "γ_m": r"\gamma_{m}",
    "ζ_1": r"\zeta_{1}",
    "ζ_2": r"\zeta_{2}",
    "ρ_s": r"\rho_{s}",
    "ρ_t": r"\rho_{t}",
    "σ_c": r"\sigma_{c}",
    "σ_p": r"\sigma_{p}",
    "τ_max": r"\tau_{max}",
    "ω_k": r"\omega_{k}",
    "f_28": r"f_{28}",
    "n_p": r"n_{p}",
    "n_m": r"n_{m}",
    "V_l": r"V_{l}",
    "V_p": r"V_{p}",
    "N_Ed": r"N_{Ed}",
    "EI_s": r"EI_{s}",
    "α_n": r"\alpha_{n}",
    "α_lim": r"\alpha_{lim}",
    "EI_min": r"EI_{min}",
    "H_ν": r"H_{ν}",
    "e_top": r"e_{top}",
    "t_ch": r"t_{ch}",
    "b_ch": r"b_{ch}",
    "l_ch": r"l_{ch}",
    "b_tot": r"b_{tot}",
    "k_ok": r"k_{ok}",
    "t_max": r"t_{max}",
    "b_max": r"b_{max}",
    "Q_d": r"Q_{d}",
    "d_c": r"d_{c}",
    "k_r": r"k_{r}",
    "e_t": r"e_{t}",
    "M_t": r"M_{t}",
    "e_rel": r"e_{rel}",
    "e_c": r"e_{c}",
    "k_crit": r"k_{crit}",
    "t_1": r"t_{1}",
    "w_a": r"w_{a}",
    "h_g": r"h_{g}",
    "w_d": r"w_{d}",
    "h_c": r"h_{c}",
    "h_u": r"h_{u}",
    "l_b": r"l_{b}",
    "w_c": r"w_{c}",
    "a_max": r"a_{max}",
    "a_1max": r"a_{1max}",
    "a_1": r"a_{1}",
    "n_min": r"n_{min}",
    "w_cmax": r"w_{cmax}",
    "l_r1": r"l_{r1}",
    "l_max": r"l_{max}",
    "d_min": r"d_{min}",
    "l_rmax": r"l_{rmax}",
    "f_ywd": r"f_{ywd}",
    "V_Rd": r"V_{Rd}",
    "V_Ed": r"V_{Ed}",
    "γ_M": r"\gamma_{M}",
    "l_bd": r"l_{bd}",
    "l_lap": r"l_{lap}",
    "f_bod": r"f_{bod}",
    "f_bok": r"f_{bok}",
    "c_min": r"c_{min}",
    "t_j": r"t_{j}",
    "M_Ed": r"M_{Ed}",
    "f_pd": r"f_{pd}",
    "E_p": r"E_{p}",
    "M_Rd": r"M_{Rd}",
    "M_0": r"M_{0}",
    "σ_u": r"\sigma_{u}",
    "g_p": r"g_{p}",
    "g_c": r"g_{c}",
    "g_f": r"g_{f}",
    "q_a": r"q_{a}",
    "l_p": r"l_{p}",
    "g_j": r"g_{j}",
    "m_1": r"m_{1}",
    "m_2": r"m_{2}",
    "m_3": r"m_{3}",
    "M_3": r"M_{3}",
    "g_fd": r"g_{fd}",
    "l_u": r"l_{u}",
    "a_c": r"a_{c}",
    "D_1": r"D_{1}",
    "D_2": r"D_{2}",
    "s_min": r"s_{min}",
    "s_1": r"s_{1}",
    "a_2": r"a_{2}",
    "f_d1": r"f_{d1}",
    "α_t": r"\alpha_{t}",
    "e_l": r"e_{l}",
    "K_E": r"K_{E}",
    "N_Rd": r"N_{Rd}",
    "t_Fr": r"t_{Fr}",
    "e_θ": r"e_{\theta}",
    "θ_1": r"\theta_{1}",
    "θ_2": r"\theta_{2}",
    "n_w": r"n_{w}",
    "d_w": r"d_{w}",
    "n_v": r"n_{v}",
    "b_v": r"b_{v}",
    "f_70": r"f_{70}",
    "f_g,a": r"f_{g,a}",
    "f_g": r"f_{g}",
    "f_gk": r"f_{gk}",
    "r_y": r"r_{y}",
    "N_l": r"N_{l}",
    "b_b": r"b_{b}",
    "d_l": r"d_{l}",
    "N_75": r"N_{75}",
    "c_1": r"c_{1}",
    "c_2": r"c_{2}",
    "a_0": r"a_{0}",
    "h_0": r"h_{0}",
    "u_H": r"u_{H}",
    "u_M": r"u_{M}",
    "h_v": r"h_{v}",
    "t_m": r"t_{m}",
    "V_3": r"V_{3}",
    "M_l": r"M_{l}",
    "M_r": r"M_{r}",
    "V_G": r"V_{G}",
    "l_n/h": r"l_{n/h}",
    "a_sv": r"a_{sv}",
    "s_w": r"s_{w}",
    "L_0": r"L_{0}",
    "B_0": r"B_{0}",
    "B_w": r"B_{w}",
    "λ_c": r"\lambda_{c}",
    "λ_l": r"\lambda_{l}",
    "L_a": r"L_{a}",
    "B_a": r"B_{a}",
    "u_B": r"u_{B}",
    "k_w": r"k_{w}",
    "B_m": r"B_{m}",
    "ξ_3": r"\xi_{3}",
    "k_τ": r"k_{τ}",
    "f_z": r"f_{z}",
    "θ_0": r"\theta_{0}",
    "θ_f": r"\theta_{f}",
    "N_θ": r"N_{\theta}",
    "N_φ": r"N_{\varphi}",
    "σ_θ": r"\sigma_{\theta}",
    "σ_φ": r"\sigma_{\varphi}",
    "θ_n": r"\theta_{n}",
    "b_t": r"b_{t}",
    "k_u": r"k_{u}",
    "h_F": r"h_{F}",
    "σ_toe": r"\sigma_{toe}",
    "σ_heel": r"\sigma_{heel}",
    "K_t": r"K_{t}",
    "K_s": r"K_{s}",
    "H_f": r"H_{f}",
    "H_n": r"H_{n}",
    "A_w": r"A_{w}",
    "V_a": r"V_{a}",
    "C_t1": r"C_{t1}",
    "C_t2": r"C_{t2}",
    "k_f": r"k_{f}",
    "f_tt": r"f_{tt}",
    "f_tv": r"f_{tv}",
    "φ_t": r"\varphi_{t}",
    "t_u": r"t_{u}",
    "t_sc": r"t_{sc}",
    "t_a": r"t_{a}",
    "t_d": r"t_{d}",
    "t_b": r"t_{b}",
    "MU_min": r"MU_{min}",
    "f_ve": r"f_{ve}",
    "f_cue": r"f_{cue}",
    "m_fv": r"m_{fv}",
    "s_fv": r"s_{fv}",
    "δ_v": r"\delta_{v}",
    "m_cu": r"m_{cu}",
    "δ_cu": r"\delta_{cu}",
    "h_d": r"h_{d}",
    "e_k": r"e_{k}",
    "r_com": r"r_{com}",
    "r_1": r"r_{1}",
    "T_d": r"T_{d}",
    "f_yt": r"f_{yt}",
    "ε_t": r"ε_{t}",
    "E_mt": r"E_{mt}",
    "E_sh": r"E_{sh}",
    "M_Ek": r"M_{Ek}",
    "M_Wk": r"M_{Wk}",
    "G_k": r"G_{k}",
    "F_Evk": r"F_{Evk}",
    "N_n": r"N_{n}",
    "t_n": r"t_{n}",
    "F_b": r"F_{b}",
    "F_vs": r"F_{vs}",
    "F_br": r"F_{br}",
    "F_bl": r"F_{bl}",
    "E_v": r"E_{v}",
    "p_e": r"p_{e}",
    "f_r": r"f_{r}",
    "b_w": r"b_{w}",
    "t_e": r"t_{e}",
    "A_e": r"A_{e}",
    "I_g": r"I_{g}",
    "M_cr": r"M_{cr}",
    "m_cr": r"m_{cr}",
    "w_j": r"w_{j}",
    "L_c": r"L_{c}",
    "w_b": r"w_{b}",
    "w_w": r"w_{w}",
    "w_l": r"w_{l}",
    "x_p": r"x_{p}",
    "M_rm": r"M_{rm}",
    "M_rs": r"M_{rs}",
    "f_br": r"f_{br}",
    "δ_a": r"\delta_{a}",
    "f_s": r"f_{s}",
    "w_2": r"w_{2}",
    "R_a": r"R_{a}",
    "m_v": r"m_{v}",
    "F_vm": r"F_{vm}",
    "A_n": r"A_{n}",
    "δ_w": r"\delta_{w}",
    "δ_p": r"\delta_{p}",
    "δ_s": r"\delta_{s}",
    "A_st": r"A_{st}",
    "h_e": r"h_{e}",
    "p_g": r"p_{g}",
    "e_v": r"e_{v}",
    "l_be": r"l_{be}",
    "B_am": r"B_{am}",
    "B_as": r"B_{as}",
    "B_v": r"B_{v}",
    "c_e": r"c_{e}",
}

MASONRY = {
    "mechanical/J-2005": {
        "group": "masonry-buildings",
        "slug": "j-2005-multi-storey-bearing-wall",
        "guidance": (
            "Enter the storeys from the top down with design loads for one bay. The answer names the storey "
            "and the place that govern, so you can see where a stronger mortar or a thicker wall helps. Run "
            "it once more with less imposed load on the upper floors, because a smaller load from above can "
            "make the eccentricity larger. It is part of the hosted service."
        ),
    },
    "mechanical/J-2006": {
        "group": "masonry-buildings",
        "slug": "j-2006-gb-single-storey-columns",
        "guidance": (
            "The eccentricity under wind with little roof load often governs. If it is too large, use a "
            "deeper pilaster or reinforced masonry, because a stronger brick does not help. Closer cross "
            "walls make the building stiffer and cut the moments. It is part of the hosted service."
        ),
    },
    "mechanical/J-2105": {
        "group": "masonry-strength-checks",
        "slug": "j-2105-rigid-pad-size",
        "guidance": (
            "Take the stress above from the loads of the storeys over the beam. If the pad gets wider than "
            "about three times the beam, a stronger mortar or a bearing beam along the wall is often the "
            "better choice. It is part of the hosted service."
        ),
    },
    "mechanical/J-2309": {
        "group": "masonry-reinforced",
        "slug": "j-2309-gb-aerated-wall-panel",
        "guidance": (
            "Take the suction at the corners of the building, which is often twice the pressure. Cracks "
            "usually govern thin panels, so more steel does not help much there: use a thicker panel or a "
            "shorter span. The two faces need bars of their own. It is part of the hosted service."
        ),
    },
    "mechanical/J-2414": {
        "group": "masonry-eurocode",
        "slug": "j-2414-ec6-multi-storey-wall",
        "guidance": (
            "Enter the storeys from the roof down. The top storey often governs although it carries least, "
            "because there is little load to bring the reaction of the roof slab back to the axis; the "
            "lowest storey governs by its load. Compare the utilization of the three places before you "
            "change the masonry. It is part of the hosted service."
        ),
    },
    "mechanical/J-2508": {
        "group": "masonry-india",
        "slug": "j-2508-is1905-multi-storey-wall",
        "guidance": (
            "Enter the storeys from the roof down and leave mortar at find. If even H1 is not enough, "
            "stronger bricks help more than a richer mortar. A strong mortar also cracks more easily, so do "
            "not take a better grade than the one found. It is part of the hosted service."
        ),
    },
    "mechanical/J-3003": {
        "group": "masonry-lintels",
        "slug": "j-3003-concrete-lintel-design",
        "guidance": (
            "Use it for openings that are too wide for a brick lintel, or when a floor sits close above the "
            "opening. A bearing length of 240 mm is common; if the bearing check fails, a longer bearing "
            "helps more than a deeper lintel. It is part of the hosted service."
        ),
    },
    "mechanical/J-3008": {
        "group": "masonry-lintels",
        "slug": "j-3008-wall-beam-design",
        "guidance": (
            "Check the sizes with mechanical/J-3004 first. The shear of the wall usually governs the design; "
            "a ring beam on top of the wall and wider cross walls help more there than a deeper beam. With "
            "tie columns at all supports the check of the wall falls away. It is part of the hosted service."
        ),
    },
    "mechanical/J-3308": {
        "group": "masonry-reinforced",
        "slug": "j-3308-reinforced-block-wall-interaction",
        "guidance": (
            "Run it for the load case with the least axial force as well as for the largest: below the "
            "balanced point more axial force makes the wall stronger, above it weaker. Compare your force "
            "with the balanced one to see whether the wall fails with a warning. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/J-3310": {
        "group": "masonry-reinforced",
        "slug": "j-3310-gb-module-masonry-tank",
        "guidance": (
            "Water tests with no soil outside usually govern the inner bars at the foot. The outer bars "
            "there follow from the soil. For a tank that stays half buried, give the true soil height: more "
            "soil does not help the water case here. It is part of the hosted service."
        ),
    },
    "mechanical/J-4009": {
        "group": "masonry-seismic",
        "slug": "j-4009-masonry-building-seismic-check",
        "guidance": (
            "Start with the walls as they are drawn. The lowest storey governs most often, but the storey "
            "where the mortar gets weaker is the next one to look at. For the governing wall go on to "
            "mechanical/J-4005 and add bars in the joints or tie columns there. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/J-4105": {
        "group": "masonry-seismic",
        "slug": "j-4105-gb-weak-storey",
        "guidance": (
            "Aim for a ratio between 0.8 and 0.9: then the frame yields a little before the masonry breaks. "
            "The shears must come from an elastic analysis with the seismic coefficient of the rare "
            "earthquake. It is part of the hosted service."
        ),
    },
    "mechanical/J-4301": {
        "group": "masonry-eurocode",
        "slug": "j-4301-ec6-wall-fire-thickness",
        "guidance": (
            "The load level is the load in the fire over the design resistance of the wall when cold. In a "
            "building with full use of the strength it is near 0.7, so lightly loaded walls get the smaller "
            "thickness. It is part of the hosted service."
        ),
    },
    "mechanical/J-4604": {
        "group": "masonry-strength-checks",
        "slug": "j-4604-gb-brick-chimney-design",
        "guidance": (
            "Cracks under the characteristic wind mostly govern tall chimneys: the load leaves the core. "
            "More weight or a wider foot helps, while stronger brick does not. Take the wind load of each "
            "section from mechanical/L-4409 with its height and gust factors. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/J-1001": {
        "group": "masonry-material",
        "slug": "j-1001-brick-masonry-strength",
        "featured_case": "J-1001-V1",
        "guidance": (
            "Start here for walls and piers of brick. Give section_area for piers and short walls: a pier "
            "of 370 by 490 mm loses about 12 % of its strength. Choose mortar fresh for a wall that must "
            "stand before its mortar has set. For hollow blocks use mechanical/J-1002, for tension and "
            "shear mechanical/J-1005."
        ),
        "formulas_latex": [
            r"f = \frac{\gamma_a f_k}{\gamma_f}",
            r"f_k = 1.6\, k_h f_B, \quad k_h = 0.9 \text{ for } \delta > 0.30, \text{ else } 1.0",
            r"\gamma_a = A + 0.7 \;(A < 0.3\,\mathrm{m}^2), \quad \text{reinforced: } A + 0.8 \;(A < 0.2\,\mathrm{m}^2)",
            r"\times\, 0.9 \text{ for cement mortar below M5}, \quad \times\, 1.1 \text{ for the building stage}",
        ],
    },
    "mechanical/J-1002": {
        "group": "masonry-material",
        "slug": "j-1002-block-masonry-strength",
        "featured_case": "J-1002-V1",
        "guidance": (
            "For walls of hollow blocks without grout. The result refers to the gross section, so do not "
            "take the cavities off the area. Free standing piers and walls of two leaves carry 30 % less "
            "per area. When the cavities are filled with concrete go on with mechanical/J-1003."
        ),
        "formulas_latex": [
            r"f = \frac{\gamma_a f_k}{\gamma_f}",
            r"f_k = 1.6\, k_s f_B",
            r"k_s = 0.7 \text{ (pier, double leaf)},\; 0.85 \text{ (T section)}, \quad \text{light blocks: } 0.8 \text{ (double leaf)}",
            r"\gamma_a = A + 0.7 \;(A < 0.3\,\mathrm{m}^2), \quad \text{reinforced: } A + 0.8 \;(A < 0.2\,\mathrm{m}^2); \quad \times\, 1.1 \text{ for the building stage}",
        ],
    },
    "mechanical/J-1003": {
        "group": "masonry-material",
        "slug": "j-1003-grouted-block-masonry",
        "featured_case": "J-1003-V1",
        "guidance": (
            "Give the share of cavities that really get grout: every cavity 1.0, every second one 0.5, "
            "every third one 0.33. With strong grout the limit of twice the plain strength often governs, "
            "and the warning says so. JGJ/T 14 prints tables for a void ratio of 0.49 that this "
            "calculation repeats."
        ),
        "formulas_latex": [
            r"f_{g0} = f + 0.6\, \alpha f_c, \quad \alpha = \delta \rho",
            r"f_g = \gamma_a \min(f_{g0},\, 2 f)",
            r"f_{vg} = \gamma_a \cdot 0.20 \left(\frac{f_g}{\gamma_a}\right)^{0.55}",
            r"E = \frac{2000 f_g}{\gamma_a}, \quad G = 0.4 E",
        ],
    },
    "mechanical/J-1005": {
        "group": "masonry-material",
        "slug": "j-1005-masonry-tension-shear-strength",
        "featured_case": "J-1005-V1",
        "guidance": (
            "Use bending_bed for walls that stand free or span from floor to floor, and bending_toothed "
            "for panels that span from pier to pier. Above M10 the strength of the joint does not grow "
            "any more. Take the shear strength on to mechanical/J-2203 for walls under horizontal force."
        ),
        "formulas_latex": [
            r"f_t = \gamma_a \frac{1.6}{\gamma_f} k_l f_{t,B}, \quad \text{the same for } f_{tm1}",
            r"f_v = \gamma_a \frac{1.6}{\gamma_f} f_{v,B}, \quad \text{the same for } f_{tm2}",
            r"k_l = \min(r_l,\, 1)",
            r"\gamma_a = A + 0.7 \;(A < 0.3\,\mathrm{m}^2), \quad \text{reinforced: } A + 0.8 \;(A < 0.2\,\mathrm{m}^2); \quad \times\, 0.8 \text{ (cement mortar below M5)}, \quad \times\, 1.1 \text{ (building stage)}",
        ],
    },
    "mechanical/J-1006": {
        "group": "masonry-material",
        "slug": "j-1006-masonry-stiffness-movement",
        "featured_case": "J-1006-V1",
        "guidance": (
            "Use the strength before the adjustment factors γ_a, as the code asks: the output "
            "table_strength of mechanical/J-1001 or J-1002. Give the length and a temperature change to "
            "see how far a wall moves between two joints. The friction coefficient serves the sliding "
            "check of retaining walls and bearings."
        ),
        "formulas_latex": [
            r"E = k f: \quad k = 1600 \text{ (fired, concrete brick; M2.5: 1390)},\; 1060 \text{ (autoclaved)},\; 1700, 1600, 1500 \text{ (block, M10, M7.5, M5)}",
            r"\text{stone: } E = 5650, 4000, 2250\,\mathrm{MPa} \text{ (M7.5, M5, M2.5)}, \quad \text{smooth faces three times as much}",
            r"G = 0.4 E",
            r"\Delta L_T = \alpha_T \Delta T L, \quad \Delta L_s = \varepsilon_s L",
        ],
    },
    "mechanical/J-1301": {
        "group": "masonry-buildings",
        "slug": "j-1301-masonry-static-scheme",
        "featured_case": "J-1301-V1",
        "guidance": (
            "Do this first for every masonry building: the scheme decides the effective height of the "
            "walls (mechanical/J-1403) and how wind reaches the ground. In the rigid scheme floors and "
            "roof hold the walls like fixed supports. In the elastic scheme each bay stands alone as a "
            "frame. Give the data of the cross walls to check that they are stiff enough to count."
        ),
        "formulas_latex": [
            r"\text{rigid: } s < s_1, \quad \text{semi-rigid: } s_1 \le s \le s_2, \quad \text{elastic: } s > s_2",
            r"s_1, s_2 = 32,\, 72\,\mathrm{m} \text{ (concrete)}; \; 20,\, 48\,\mathrm{m} \text{ (purlin)}; \; 16,\, 36\,\mathrm{m} \text{ (tiles)}",
            r"\text{cross walls: } h \ge 180\,\mathrm{mm}, \quad r_o \le 0.5, \quad L \ge H \;(\text{several storeys: } H/2)",
        ],
    },
    "mechanical/J-1303": {
        "group": "masonry-buildings",
        "slug": "j-1303-masonry-wall-wind-moment",
        "featured_case": "J-1303-V1",
        "guidance": (
            "The wall is taken as a continuous strip over the floors, so the same moment is used at the "
            "floor and at mid height. Give the four values for the exemption to see whether you can stop "
            "here: most buildings with floors up to 4 m can. Otherwise add the moment to those of the "
            "floor beams from mechanical/J-1304."
        ),
        "formulas_latex": [
            r"M = \frac{w H_i^2}{12}, \quad w = w_d B",
            r"\text{wind left out: } r_o \le \tfrac{2}{3}, \quad g_r \ge 0.8\,\mathrm{kN/m^2}, \quad H_i \le H_{i1}, \quad H \le H_1",
            r"H_{i1}, H_1 = 4.0,\, 28 \;(w_0 \le 0.4); \; 4.0,\, 24 \;(0.5); \; 4.0,\, 18 \;(0.6); \; 3.5,\, 18\,\mathrm{m} \;(0.7\,\mathrm{kN/m^2})",
            r"\text{block walls of } h \ge 190\,\mathrm{mm}: \; H_{i1}, H_1 = 2.8,\, 19.6\,\mathrm{m} \;(w_0 \le 0.7\,\mathrm{kN/m^2})",
        ],
    },
    "mechanical/J-1304": {
        "group": "masonry-buildings",
        "slug": "j-1304-masonry-wall-beam-moment",
        "featured_case": "J-1304-V1",
        "guidance": (
            "Gives the eccentricity for the wall check in mechanical/J-2001 or, with pilasters, J-2003. "
            "The load from above counts as central in its own wall, so it only turns the moment back "
            "where the wall gets thinner upwards. For beams of more than 9 m give span, load and the wall "
            "data too, and check the wall for both results."
        ),
        "formulas_latex": [
            r"M = N_l (y - 0.4 a_0) - N_u e_u, \quad y = \tfrac{h}{2} \text{ for a plain wall}",
            r"e = \frac{M}{N}, \quad N = N_l + N_u",
            r"M_c = \gamma M_F, \quad \gamma = 0.2 \sqrt{\frac{a}{h}}, \quad M_F = \frac{q l^2}{12}",
            r"M_{cl} = M_c \frac{i_l}{i_l + i_u}, \quad i_l = \frac{h^3}{H_l}, \quad i_u = \frac{h_u^3}{H_u}",
        ],
    },
    "mechanical/J-1305": {
        "group": "masonry-buildings",
        "slug": "j-1305-wall-with-pilasters-section",
        "featured_case": "J-1305-V1",
        "guidance": (
            "First step for every wall with pilasters. Take the equivalent thickness on to "
            "mechanical/J-1402 for the slenderness and the section to mechanical/J-2003 for the load. "
            "With windows give the width of the masonry between them, which is mostly the narrowest "
            "limit."
        ),
        "formulas_latex": [
            r"\text{several storeys: } b_f = b_w \text{ (openings)}, \text{ else } b + \tfrac{2}{3} H \le l_p",
            r"\text{single storey: } b_f = b + \tfrac{2}{3} H \le b_w,\, l_p; \quad \text{footing: } b_f = l_p",
            r"h_T = 3.5\, i, \quad i = \sqrt{\frac{I}{A}}",
        ],
    },
    "mechanical/J-1401": {
        "group": "masonry-buildings",
        "slug": "j-1401-masonry-slenderness-check",
        "featured_case": "J-1401-V1",
        "guidance": (
            "Every masonry wall and column needs this check, also partitions that carry nothing. Take the "
            "effective height from mechanical/J-1403. Openings lower the limit by at most 30 %. Check the "
            "wall a second time with stage construction, since fresh mortar allows a ratio of only 14."
        ),
        "formulas_latex": [
            r"\beta = \frac{H_0}{h} \le \beta_{lim} = \mu_1 \mu_2 \beta_p",
            r"\beta_p \text{ (wall, column)}: \; 22,\, 15 \;(M2.5); \; 24,\, 16 \;(M5); \; 26,\, 17 \;(\ge M7.5); \; 30,\, 21 \text{ (reinforced block)}; \; 14,\, 11 \text{ (fresh mortar)}",
            r"\text{rubble } 0.8\beta_p, \quad \text{faced } 1.2\beta_p \le 28, \quad \text{upper part of a column } 1.3\beta_p",
            r"\mu_1 = 1.2 + 0.3\, \frac{240 - h}{150} \text{ (self-bearing, 90 to 240 mm)}, \quad \times\, 1.3 \text{ (free top)}, \quad \text{else } 1.0",
            r"\mu_2 = 1 - 0.4 \frac{b_s}{s} \ge 0.7, \quad 1.0 \text{ for } r_h \le 0.2",
            r"s_f = \beta_{lim} h",
        ],
    },
    "mechanical/J-1402": {
        "group": "masonry-buildings",
        "slug": "j-1402-pilaster-wall-slenderness",
        "featured_case": "J-1402-V1",
        "guidance": (
            "Long walls of halls and shops need stiffeners. The whole wall is checked with the thickness "
            "of the T section or with the help of the tie columns, the panel between two stiffeners with "
            "the plain thickness. If only the panel fails, move the stiffeners closer or add a ring beam "
            "at mid height."
        ),
        "formulas_latex": [
            r"\text{whole wall: } \beta_w = \frac{H_{0w}}{h_T} \le \mu_{2w} \beta_p, \quad \text{tie columns: } \beta_w = \frac{H_{0w}}{h} \le \mu_{2w} \mu_c \beta_p",
            r"\mu_c = 1 + \gamma \frac{b_c}{l}, \quad \frac{b_c}{l} \le 0.25, \quad 0 \text{ below } 0.05",
            r"\gamma = 1.5 \text{ (brick)},\; 1.0 \text{ (block, rough stone, rubble)},\; 0 \text{ (fine stone)}",
            r"\text{panel: } \beta_n = \frac{H_{0n}}{h} \le \mu_{2n} \beta_p, \quad H_{0n} \text{ with } s = l",
            r"\beta_p = 22,\, 24,\, 26 \;(M2.5,\, M5,\, \ge M7.5); \quad \text{rubble } 0.8\beta_p; \quad \mu_2 = 1 - 0.4 \frac{b_s}{s} \ge 0.7",
        ],
    },
    "mechanical/J-1403": {
        "group": "masonry-buildings",
        "slug": "j-1403-masonry-effective-height",
        "featured_case": "J-1403-V1",
        "guidance": (
            "Find the scheme with mechanical/J-1301 first. Closely spaced cross walls hold a wall at its "
            "sides and make it shorter than its height. For columns run both directions, since the one "
            "across the frame often governs without braces. Take the result on to the slenderness check "
            "and the load check."
        ),
        "formulas_latex": [
            r"\text{elastic: } H_0 = 1.5H \;(\text{several bays } 1.25H); \; \text{semi-rigid: } 1.2H \;(1.1H); \; \text{columns across the frame: } 1.0H",
            r"\text{rigid: columns } 1.0H; \; \text{walls } 1.0H \;(s > 2H), \; 0.4s + 0.2H \;(H < s \le 2H), \; 0.6s \;(s \le H)",
            r"\text{free top: } H_0 = 2H; \quad \text{columns across the frame without braces: } \times\, 1.25",
            r"H_{0u} = 2.5H_u \text{ (elastic)},\; 2.0H_u \text{ (rigid, semi-rigid)},\; 1.25H_u \text{ (across the frame)}",
            r"H_{0c} = 1.0H_l, \quad \text{across the frame } 0.8H_l, \quad H_l = H - H_u",
            r"H_{0l} = \mu H_0, \quad \mu = 1.3 - 0.3 \frac{I_u}{I_l} \text{ for } \tfrac{1}{3} < \tfrac{H_u}{H} < \tfrac{1}{2}, \text{ else } 1.0",
        ],
    },
    "mechanical/J-2001": {
        "group": "masonry-strength-checks",
        "slug": "j-2001-masonry-compression",
        "featured_case": "J-2001-V1",
        "guidance": (
            "The main check of bearing walls and brick columns. For a wall take a strip of 1 m, or the "
            "pier between two windows. Check the top of the storey with the moment of the beam and the "
            "foot with the largest force. For a column give the effective height in both directions: with "
            "a small eccentricity the thinner side often governs."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi f A",
            r"\beta = \gamma_\beta \frac{H_0}{h}",
            r"\varphi = \frac{1}{1 + 12 \left[\frac{e}{h} + \sqrt{\frac{1}{12}\left(\frac{1}{\varphi_0} - 1\right)}\,\right]^2}, \quad \varphi_0 = \frac{1}{1 + \alpha \beta^2}, \quad \varphi_0 = 1 \text{ for } \beta \le 3",
            r"\alpha = 0.0015 \;(\ge M5),\; 0.002 \;(M2.5),\; 0.009 \text{ (fresh mortar)}",
            r"\gamma_\beta = 1.0 \text{ (fired brick, grouted block)},\; 1.1 \text{ (concrete brick, block)},\; 1.2 \text{ (autoclaved brick, fine stone)},\; 1.5 \text{ (rough stone)}",
            r"e \le 0.6 y = 0.3 h",
        ],
    },
    "mechanical/J-2003": {
        "group": "masonry-strength-checks",
        "slug": "j-2003-masonry-t-section-compression",
        "featured_case": "J-2003-V1",
        "guidance": (
            "Take the flange width from mechanical/J-1305 and the eccentricity from mechanical/J-1304. A "
            "beam on the pilaster loads that side, while suction or wind may move the force to the "
            "flange. The allowed eccentricity differs from side to side, since the centre lies closer to "
            "the flange."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi f A",
            r"\beta = \gamma_\beta \frac{H_0}{h_T}, \quad h_T = 3.5\, i",
            r"\varphi = \frac{1}{1 + 12 \left[\frac{e}{h_T} + \sqrt{\frac{1}{12}\left(\frac{1}{\varphi_0} - 1\right)}\,\right]^2}, \quad \varphi_0 = \frac{1}{1 + \alpha \beta^2}, \quad \varphi_0 = 1 \text{ for } \beta \le 3",
            r"e \le e_{max} = 0.6 y, \quad y = y_1 \text{ or } y_2",
        ],
    },
    "mechanical/J-2101": {
        "group": "masonry-strength-checks",
        "slug": "j-2101-masonry-local-compression",
        "featured_case": "J-2101-V1",
        "guidance": (
            "For posts, base plates and pads that press evenly on masonry. The masonry around the loaded "
            "area holds it together, so it carries up to 2.5 times the usual stress. Near the end of a "
            "wall little of this help is left. Hollow blocks and perforated bricks without filling get no "
            "help at all."
        ),
        "formulas_latex": [
            r"N_l \le N_u = \gamma f A_l",
            r"\gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_l} - 1}",
            r"\text{inside: } A_0 = (a + c + h) h,\; \gamma \le 2.5; \quad \text{wall middle: } (b + 2h) h,\; \gamma \le 2.0",
            r"\text{corner: } A_0 = (a + h) h + (b + h_1 - h) h_1,\; \gamma \le 1.5; \quad \text{wall end: } (a + h) h,\; \gamma \le 1.25",
            r"\text{grouted block: } \gamma \le 1.5; \quad \text{open block, open perforated brick: } \gamma = 1.0",
        ],
    },
    "mechanical/J-2102": {
        "group": "masonry-strength-checks",
        "slug": "j-2102-beam-end-on-masonry",
        "featured_case": "J-2102-V1",
        "guidance": (
            "Check this wherever a beam rests on brickwork. The beam turns at its end and presses only on "
            "the effective length near the inner face. The load from above mostly finds its way around "
            "the beam and then does not count. If the check fails, a concrete pad below the beam is the "
            "usual cure."
        ),
        "formulas_latex": [
            r"\psi N_0 + N_l \le \eta \gamma f A_l",
            r"a_0 = 10 \sqrt{\frac{h_c}{f}} \le a, \quad A_l = a_0 b",
            r"\psi = 1.5 - 0.5 \frac{A_0}{A_l}, \quad 0 \text{ for } \frac{A_0}{A_l} \ge 3",
            r"N_0 = \sigma_0 A_l, \quad A_0 = (b + 2h) h",
            r"\gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_l} - 1} \le 2.0",
            r"\eta = 0.7, \quad \text{lintels and wall beams } 1.0",
        ],
    },
    "mechanical/J-2103": {
        "group": "masonry-strength-checks",
        "slug": "j-2103-rigid-pad-on-masonry",
        "featured_case": "J-2103-V1",
        "guidance": (
            "The next step when the masonry below a beam fails in mechanical/J-2102. Beams of more than "
            "4.8 m span on brick usually get a pad anyway. The depth across the wall matters most, since "
            "it brings the load closer to the middle. The effective length on the pad is shorter than on "
            "brick; use it for the moment of the wall in mechanical/J-1304."
        ),
        "formulas_latex": [
            r"N_0 + N_l \le \varphi \gamma_1 f A_b, \quad N_0 = \sigma_0 A_b, \quad A_b = a_b b_b",
            r"\varphi = \frac{1}{1 + 12 \left(\frac{e}{a_b}\right)^2}",
            r"e = \frac{N_l \left(\frac{a_b}{2} - 0.4 a_0\right)}{N_0 + N_l}",
            r"a_0 = \delta_1 \sqrt{\frac{h_c}{f}} \le a",
            r"\delta_1 = 5.4,\, 5.7,\, 6.0,\, 6.9,\, 7.8 \text{ for } \frac{\sigma_0}{f} = 0,\, 0.2,\, 0.4,\, 0.6,\, 0.8",
            r"\gamma_1 = 0.8 \gamma \ge 1, \quad \gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_b} - 1} \le 2.0",
            r"A_0 = (b_b + 2h) h \text{ (wall)}, \quad b_p h_p \text{ (pilaster)}",
        ],
    },
    "mechanical/J-2104": {
        "group": "masonry-strength-checks",
        "slug": "j-2104-bearing-beam-on-masonry",
        "featured_case": "J-2104-V1",
        "guidance": (
            "Floor beams often rest on the ring beam of the storey, which then spreads the load over a "
            "triangle of pressure. The equivalent height grows with the height of the ring beam, so 240 "
            "mm instead of 180 mm gives a third more capacity. Give its length only if it is a separate "
            "beam; a closed ring beam is always long enough."
        ),
        "formulas_latex": [
            r"N_0 + N_l \le 2.4\, \delta_2 f b_b h_0",
            r"N_0 = \frac{\pi b_b h_0 \sigma_0}{2}",
            r"h_0 = 2 \sqrt[3]{\frac{E_c I_c}{E h}}, \quad I_c = \frac{b_b h_b^3}{12}",
            r"L_0 = \pi h_0, \quad \delta_2 = 0.8 \text{ (uneven)},\; 1.0 \text{ (even)}",
        ],
    },
    "mechanical/J-2202": {
        "group": "masonry-strength-checks",
        "slug": "j-2202-masonry-bending-shear",
        "featured_case": "J-2202-V1",
        "guidance": (
            "For small retaining walls, tank walls, parapets and panels under wind, where no load presses "
            "the joints together. The moment that a wall carries grows with the square of its thickness: "
            "240 mm of M7.5 brickwork carries about 1.3 kN·m per metre along the bed joints. Choose the "
            "strength by the direction in which the wall spans."
        ),
        "formulas_latex": [
            r"M \le M_u = f_{tm} W, \quad W = \frac{b h^2}{6}",
            r"V \le V_u = f_v b z, \quad z = \frac{2h}{3}",
        ],
    },
    "mechanical/J-2203": {
        "group": "masonry-strength-checks",
        "slug": "j-2203-masonry-shear-compression",
        "featured_case": "J-2203-V1",
        "guidance": (
            "For walls that take the thrust of arches or roofs, or wind in their own plane. The "
            "compression from above closes the joints and helps, but less and less as it grows. Use the "
            "permanent load alone, since the variable load may be absent. Leave load_factor at its "
            "default unless you follow one combination strictly."
        ),
        "formulas_latex": [
            r"V \le V_u = \tau_u A, \quad \tau_u = f_v + \alpha \mu \sigma_0",
            r"\gamma_G = 1.2: \; \mu = 0.26 - 0.082 \frac{\sigma_0}{f}, \quad \alpha = 0.60 \text{ (brick)},\; 0.64 \text{ (block)}",
            r"\gamma_G = 1.35: \; \mu = 0.23 - 0.065 \frac{\sigma_0}{f}, \quad \alpha = 0.64 \text{ (brick)},\; 0.66 \text{ (block)}",
            r"\sigma_0 \le 0.8 f",
        ],
    },
    "mechanical/J-3001": {
        "group": "masonry-lintels",
        "slug": "j-3001-masonry-lintel-loads",
        "featured_case": "J-3001-V1",
        "guidance": (
            "Start of every lintel design. Masonry forms an arch over an opening, so a lintel does not "
            "carry the whole wall above it. The arch also takes the floor load once the masonry below the "
            "floor is as high as the opening is wide. For a concrete lintel use the moment and shear "
            "force in a concrete beam design, and check the bearing with mechanical/J-2102."
        ),
        "formulas_latex": [
            r"h_c = \min\left(h_w, \frac{l_n}{3}\right) \text{ (brick)}, \quad \min\left(h_w, \frac{l_n}{2}\right) \text{ (block)}",
            r"q_c = q_f \;(h_w < l_n), \quad 0 \;(h_w \ge l_n)",
            r"q = \gamma_G (g_w h_c + g_l) + q_c",
            r"M = \frac{q l_0^2}{8}, \quad V = \frac{q l_n}{2}",
        ],
    },
    "mechanical/J-3002": {
        "group": "masonry-lintels",
        "slug": "j-3002-brick-lintel-capacity",
        "featured_case": "J-3002-V1",
        "guidance": (
            "For small openings and for old buildings with brick lintels. Take the loads from "
            "mechanical/J-3001 first, and say here whether the floor load counted there. A flat arch "
            "depends on the bond of the joints alone, so its capacity is small. If the check fails, a "
            "precast concrete lintel is the usual way out."
        ),
        "formulas_latex": [
            r"h = \min\left(h_w, \frac{l_n}{3}\right); \quad h = h_w \text{ with floor load}",
            r"\text{flat arch:} \quad M \le M_u = f_{tm} \frac{b h^2}{6}",
            r"\text{reinforced:} \quad M \le M_u = 0.85 h_0 f_y A_s, \quad h_0 = h - a_s",
            r"V \le V_u = f_v b z, \quad z = \frac{2h}{3}",
            r"l_n \le 1.2\,\text{m (flat arch)}, \; 1.5\,\text{m (reinforced)}",
        ],
    },
    "mechanical/J-3009": {
        "group": "masonry-lintels",
        "slug": "j-3009-cantilever-beam-overturning",
        "featured_case": "J-3009-V1",
        "guidance": (
            "For balcony and gallery beams that run into a cross wall. The beam does not tip about the "
            "face of the wall but about a point a little inside, since the edge of the masonry gives way. "
            "Do not count variable loads on the resisting side. If the check fails, a longer tail helps "
            "most, because it adds masonry and lever arm at once."
        ),
        "formulas_latex": [
            r"x_0 = \min(0.3 h_b, 0.13 l_1) \;(l_1 \ge 2.2 h_b), \quad 0.13 l_1 \;(l_1 < 2.2 h_b); \quad 0.5 x_0 \text{ with a post}",
            r"M_{ov} = F (l + x_0) + q l \left(\frac{l}{2} + x_0\right)",
            r"M_r = 0.8 \sum G (l_2 - x_0)",
            r"l_3 = \min(H, l_1, l_w), \quad G_r = g_w \left(l_1 H + l_3 H - \frac{l_3^2}{2} - A_d\right)",
            r"M_{ov} \le M_r, \quad \frac{l_1}{l} > 1.2, \; 2 \text{ without masonry on the tail}",
        ],
    },
    "mechanical/J-3010": {
        "group": "masonry-lintels",
        "slug": "j-3010-cantilever-beam-bearing",
        "featured_case": "J-3010-V1",
        "guidance": (
            "The second check of a balcony beam, after overturning (mechanical/J-3009). Use the moment "
            "and the shear force for the bars of the beam. The masonry at the edge of the wall takes "
            "twice the load of the balcony. If it is too weak, use stronger bricks there, a pad, or a "
            "concrete tie column at the face."
        ),
        "formulas_latex": [
            r"N_l = 2R \le N_u = \eta \gamma f A_l, \quad \eta = 0.7",
            r"R = F + q l",
            r"A_l = 1.2 b h_b, \quad \gamma = 1.25 \text{ (straight wall)},\; 1.5 \text{ (tee)}",
            r"M_{max} = F (l + x_0) + q l \left(\frac{l}{2} + x_0\right), \quad V_{max} = F + q l",
            r"x_0 = \min(0.3 h_b, 0.13 l_1) \;(l_1 \ge 2.2 h_b), \quad 0.13 l_1 \;(l_1 < 2.2 h_b); \quad 0.5 x_0 \text{ with a post}",
        ],
    },
    "mechanical/J-3011": {
        "group": "masonry-lintels",
        "slug": "j-3011-canopy-overturning",
        "featured_case": "J-3011-V1",
        "guidance": (
            "For canopies above doors whose slab hangs on a beam in the wall. Only the masonry above "
            "holds it, with half the thickness of the wall as lever arm, so thin or low walls give "
            "little. If the check fails, make the beam longer into the wall on both sides, or tie the "
            "beam to a floor slab. Prop the canopy until the wall above it is finished."
        ),
        "formulas_latex": [
            r"x_0 = \min(0.3 h_b, 0.13 l_1) \;(l_1 \ge 2.2 h_b), \quad 0.13 l_1 \;(l_1 < 2.2 h_b)",
            r"M_{ov} = p B l \left(\frac{l}{2} + x_0\right) + F (l + x_0)",
            r"M_r = 0.8 G_r \left(\frac{l_1}{2} - x_0\right) \ge M_{ov}",
            r"A_w = L_b H + 2 l_3 \left(H - \frac{l_3}{2}\right) - A_o, \quad l_3 = \min\left(\frac{l_n}{2}, H\right), \quad G_r = g_w A_w + G_f",
        ],
    },
    "mechanical/J-3204": {
        "group": "masonry-reinforced",
        "slug": "j-3204-brick-wall-tie-columns",
        "featured_case": "J-3204-V1",
        "guidance": (
            "Shows what tie columns add to a bearing wall of bricks. Take the part of the wall from the "
            "middle of one panel to the middle of the next. Tie columns about 2 m apart work best. Close "
            "to 4 m they add little more than their own section. Compare with the plain wall in "
            "mechanical/J-2001."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi_{com} [f A + \eta (f_c A_c + f_y' A_s)]",
            r"\eta = \left[\frac{1}{\frac{l}{b_c} - 3}\right]^{\frac{1}{4}}, \quad \frac{l}{b_c} \ge 4",
            r"A = (l - b_c - l_o) h, \quad A_c = b_c h",
            r"\varphi_{com} = \varphi_{com}(\beta, \rho), \quad \beta = \frac{H_0}{h}, \quad \rho = \frac{A_s}{l h}",
        ],
    },
    "mechanical/J-3301": {
        "group": "masonry-reinforced",
        "slug": "j-3301-reinforced-block-axial-compression",
        "featured_case": "J-3301-V1",
        "guidance": (
            "For walls and columns of grouted blocks with bars in the cavities. Take the strength from "
            "mechanical/J-1003 first. The bars add less than they seem to, because the masonry reaches "
            "its limit early. Without ties or horizontal bars the vertical bars can buckle and do not "
            "count at all."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi_{0g} (f_g A + 0.8 f_y' A_s)",
            r"\varphi_{0g} = \frac{1}{1 + 0.001 \beta^2}, \quad \beta = \frac{H_0}{h}",
            r"A_s = 0 \text{ without ties}",
        ],
    },
    "mechanical/J-3302": {
        "group": "masonry-reinforced",
        "slug": "j-3302-reinforced-block-wall-bending",
        "featured_case": "J-3302-V1",
        "guidance": (
            "For walls of grouted blocks that carry wind along their length. Check the case with the "
            "least axial force too: with mode 1 or 2 less axial force means a smaller moment capacity. "
            "The end bars sit in the outer three cavities, which is why their distance to the edge is 300 "
            "mm. Then check the shear with mechanical/J-3304."
        ),
        "formulas_latex": [
            r"N = f_g b x + f_y A_s' - \sigma_s A_s - f_y \rho_w b (h_0 - 1.5 x)",
            r"N e_N \le f_g b x \left(h_0 - \frac{x}{2}\right) + f_y A_s' (h_0 - a_s') - \frac{f_y \rho_w b}{2} (h_0 - 1.5 x)^2",
            r"x \le \xi_b h_0: \; \sigma_s = f_y; \quad x > \xi_b h_0: \; \sigma_s = \frac{f_y}{\xi_b - 0.8} \left(\frac{x}{h_0} - 0.8\right), \; \rho_w = 0",
            r"x < 2 a_s': \; N e_N' \le f_y A_s (h_0 - a_s'), \; u \ge \frac{N e}{M_u}",
            r"e_N = e + e_a + \frac{h}{2} - a_s, \quad e_N' = e + e_a - \frac{h}{2} + a_s', \quad e = \frac{M}{N} \ge 0.05 h",
            r"e_a = \frac{\beta^2 h}{2200} (1 - 0.022 \beta), \quad \beta = \frac{H_0}{h}; \quad \xi_b = 0.57 \text{ (HPB300)},\; 0.52 \text{ (HRB400)}",
        ],
    },
    "mechanical/J-3304": {
        "group": "masonry-reinforced",
        "slug": "j-3304-reinforced-block-wall-shear",
        "featured_case": "J-3304-V1",
        "guidance": (
            "The shear check that belongs to mechanical/J-3302. Take the moment and the shear force from "
            "the same section and the same load case, and the smallest axial force that can go with them. "
            "If the section limit governs, more bars do not help: the wall has to be longer, thicker or "
            "stronger."
        ),
        "formulas_latex": [
            r"V \le V_m = 0.25 f_g b h_0",
            r"\text{compression:} \; V \le V_u = \frac{0.6 f_{vg} b h_0 + 0.12 N_c r_w}{\lambda - 0.5} + 0.9 f_{yh} \frac{A_{sh}}{s} h_0",
            r"\text{tension:} \; V \le V_u = \frac{0.6 f_{vg} b h_0 - 0.22 N r_w}{\lambda - 0.5} + 0.9 f_{yh} \frac{A_{sh}}{s} h_0",
            r"\lambda = \frac{M}{V h_0}, \quad 1.5 \le \lambda \le 2.2",
            r"f_{vg} = 0.2 f_g^{0.55}, \quad N_c \le 0.25 f_g b h",
        ],
    },
    "mechanical/J-1101": {
        "group": "masonry-material",
        "slug": "j-1101-eurocode-masonry-compressive-strength",
        "featured_case": "J-1101-V1",
        "guidance": (
            "First step for a wall by Eurocode 6. The strength of units and mortar is on the declaration "
            "of the maker; the group tells how much of the unit is holes. Check first whether your "
            "National Annex has its own K or exponents, since many countries changed them. Then divide by "
            "the partial factor for the design strength."
        ),
        "formulas_latex": [
            r"f_k = K f_b^{0.7} f_m^{0.3} \text{ (general and lightweight mortar)}",
            r"f_k = K f_b^{0.85} \text{ (thin layer)}, \quad K f_b^{0.7} \text{ (thin layer, clay groups 2 and 3)}",
            r"f_b \le 75 \text{ (general)}, \; 50\,\mathrm{MPa} \text{ (thin layer)}; \quad f_m \le \min(20, 2 f_b) \text{ (general)}, \; 10\,\mathrm{MPa} \text{ (lightweight)}",
            r"0.8 K \text{ with a joint along the wall}; \quad f_d = \frac{f_k}{\gamma_M}",
        ],
    },
    "mechanical/J-1103": {
        "group": "masonry-material",
        "slug": "j-1103-eurocode-masonry-shear-strength",
        "featured_case": "J-1103-V1",
        "guidance": (
            "Pressure on the bed joints helps a wall to resist sliding, so use the smallest vertical load "
            "that acts together with the shear force, with a partial factor of 1.0 or below. Take the "
            "mean pressure over the compressed part of the wall only. mechanical/J-2403 does all of this "
            "for a rectangular shear wall."
        ),
        "formulas_latex": [
            r"\text{filled:} \quad f_{vk} = f_{vk0} + 0.4\sigma_d \le 0.065 f_b",
            r"\text{unfilled:} \quad f_{vk} = 0.5 f_{vk0} + 0.4\sigma_d \le 0.045 f_b",
            r"\text{shell bedded:} \quad f_{vk} = \frac{g}{t} f_{vk0} + 0.4\sigma_d \text{, not above the value for unfilled}",
        ],
    },
    "mechanical/J-1104": {
        "group": "masonry-material",
        "slug": "j-1104-eurocode-masonry-flexural-strength",
        "featured_case": "J-1104-V1",
        "guidance": (
            "Needed for walls under wind. A wall that spans from floor to floor cracks along a bed joint "
            "and is weak; a wall that spans between cross walls cracks through the units or around them "
            "and is stronger. Put both values into mechanical/J-2404, which also adds the help of the "
            "vertical load."
        ),
        "formulas_latex": [
            r"f_{xk1},\, f_{xk2} \text{ from the tables in 3.6.3}",
            r"\text{aerated concrete, thin layer:} \quad f_{xk1} = 0.035 f_b, \quad f_{xk2} = 0.035 f_b \text{ (filled)}, \; 0.025 f_b \text{ (unfilled)}",
            r"f_{xk2} \le f_{bt}, \quad \mu = \frac{f_{xk1}}{f_{xk2}}",
        ],
    },
    "mechanical/J-1308": {
        "group": "masonry-buildings",
        "slug": "j-1308-eurocode-masonry-effective-height",
        "featured_case": "J-1308-V1",
        "guidance": (
            "The slenderness decides how much of the strength of the masonry a wall can use. Close cross "
            "walls help only if the wall between them is short: 30 times the thickness, or 15 times with "
            "one free edge. Give the effective height and thickness to mechanical/J-2401."
        ),
        "formulas_latex": [
            r"\lambda = \frac{h_{ef}}{t_{ef}} \le 27, \quad h_{ef} = \rho_n h",
            r"\rho_2 = 0.75 \text{ (concrete floors)}, \; 1.0 \text{ (timber floors or large eccentricity)}",
            r"\text{one side:} \quad \rho_3 = \frac{\rho_2}{1 + \left(\frac{\rho_2 h}{3 l}\right)^2} \;(h \le 3.5 l), \quad \frac{1.5 l}{h} \ge 0.3 \;(h > 3.5 l)",
            r"\text{two sides:} \quad \rho_4 = \frac{\rho_2}{1 + \left(\frac{\rho_2 h}{l}\right)^2} \;(h \le 1.15 l), \quad \frac{0.5 l}{h} \;(h > 1.15 l)",
            r"\text{cavity:} \quad t_{ef} = \sqrt[3]{k_{tef} t_1^3 + t^3}; \quad \text{piers:} \quad t_{ef} = \rho_t t \text{, Table 5.1}",
            r"\text{sides do not count for } l \ge 15t \text{ (one)}, \; 30t \text{ (two)}",
        ],
    },
    "mechanical/J-2401": {
        "group": "masonry-eurocode",
        "slug": "j-2401-eurocode-masonry-vertical-load",
        "featured_case": "J-2401-V1",
        "guidance": (
            "Main check of a bearing wall. Outer walls often fail at the top, where the floor turns and "
            "bends the wall; inner walls at mid height, where they buckle. The load at the end is that at "
            "the underside of the floor; at mid height add half of the weight of the wall. For ordinary "
            "houses mechanical/J-2407 is quicker and needs no moments."
        ),
        "formulas_latex": [
            r"N_{Ed} \le N_{Rd} = \Phi t f_d",
            r"\Phi_i = 1 - 2\frac{e_i}{t}, \quad e_i = \frac{M_{id}}{N_{id}} + e_{he} + e_{init} \ge 0.05t",
            r"e_{mk} = e_m + e_k \ge 0.05t, \quad e_m = \frac{M_{md}}{N_{md}} + e_{hm} + e_{init}, \quad e_{init} = \frac{h_{ef}}{450}",
            r"e_k = 0.002\,\varphi \lambda \sqrt{t e_m} \;(\lambda > 15), \quad 0 \;(\lambda \le 15), \quad \lambda = \frac{h_{ef}}{t_{ef}}",
            r"\Phi_m = \left(1 - 2\frac{e_{mk}}{t}\right) e^{-u^2/2}, \quad u = \frac{\lambda/\sqrt{K_E} - 0.063}{0.73 - 1.17 e_{mk}/t}",
            r"f_d (0.7 + 3A) \text{ for } A = l_w t < 0.1\,\mathrm{m^2}",
        ],
    },
    "mechanical/J-2402": {
        "group": "masonry-eurocode",
        "slug": "j-2402-eurocode-masonry-concentrated-load",
        "featured_case": "J-2402-V1",
        "guidance": (
            "Check below every beam, lintel or girder that rests on a wall. Solid units take up to 1.5 "
            "times their strength on a small area, because the masonry around helps. Near the end of a "
            "wall there is less help. If it fails, put a longer bearing or a pad of concrete below the "
            "beam."
        ),
        "formulas_latex": [
            r"N_{Edc} \le N_{Rdc} = \beta A_b f_d, \quad A_b = l_b b_b",
            r"\beta = \left(1 + 0.3\frac{a_1}{h_c}\right)\left(1.5 - 1.1\frac{A_b}{A_{ef}}\right), \quad 1.0 \le \beta \le \min\left(1.25 + \frac{a_1}{2h_c},\, 1.5\right)",
            r"A_{ef} = l_{efm} t, \quad \frac{A_b}{A_{ef}} \le 0.45; \quad \beta = 1 \text{ for other units}",
            r"l_{efm} = l_b + \min(a_1, s) + \min(a_2, s), \quad s = \frac{h_c}{2\tan 60^\circ}",
        ],
    },
    "mechanical/J-2403": {
        "group": "masonry-eurocode",
        "slug": "j-2403-eurocode-masonry-shear-wall",
        "featured_case": "J-2403-V1",
        "guidance": (
            "Checks a wall that carries wind to the ground. Take the vertical load with its smallest "
            "value, since it presses the joints together. Once the load leaves the middle third of the "
            "wall, the tension side opens and only the rest counts. Check the foot of the wall, where the "
            "moment is largest."
        ),
        "formulas_latex": [
            r"V_{Ed} \le V_{Rd} = \frac{f_{vk}}{\gamma_M} t l_c",
            r"l_c = l \;(e \le \tfrac{l}{6}), \quad 3\left(\tfrac{l}{2} - e\right) \;(e > \tfrac{l}{6}), \quad e = \frac{M_{Ed}}{N_{Ed}}",
            r"f_{vk} = f_{vk0} + 0.4\sigma_d \le 0.065 f_b \text{ (filled)}, \quad 0.5 f_{vk0} + 0.4\sigma_d \le 0.045 f_b \text{ (unfilled)}",
            r"\sigma_d = \frac{N_{Ed}}{t l_c}",
        ],
    },
    "mechanical/J-2404": {
        "group": "masonry-eurocode",
        "slug": "j-2404-eurocode-masonry-panel-wind",
        "featured_case": "J-2404-V1",
        "guidance": (
            "For outer walls and gables that carry little vertical load. Bending along the wall is "
            "stronger than bending from floor to floor, so posts or cross walls at the sides help most. A "
            "damp proof course counts as an edge that can turn, unless the wall above is heavy enough. "
            "Because the strengths and the moments have the same ratio, one check covers both directions."
        ),
        "formulas_latex": [
            r"M_{Ed2} = \alpha_2 W_{Ed} l^2 \le M_{Rd2} = \frac{f_{xk2}}{\gamma_M} \frac{t^2}{6}",
            r"M_{Ed1} = \mu \alpha_2 W_{Ed} l^2 \le M_{Rd1} = f_{xd1,app} \frac{t^2}{6}",
            r"f_{xd1,app} = \frac{f_{xk1}}{\gamma_M} + \min(\sigma_d, 0.2 f_d), \quad \mu = \frac{f_{xd1,app}}{f_{xk2}/\gamma_M}",
            r"\alpha_2 = \max_{\text{patterns}} \frac{\int \delta \, dA}{l^2 \sum \theta_n l_n}",
            r"\text{four edges, } x \le l: \quad \alpha_2 = \max_x \frac{\frac{h l}{2} - \frac{h x}{6}}{l^2 \left(\frac{h S_v}{x} + \frac{\mu l S_h}{h}\right)}, \quad S = \left(\sqrt{1 + i_1} + \sqrt{1 + i_2}\right)^2",
        ],
    },
    "mechanical/J-2405": {
        "group": "masonry-eurocode",
        "slug": "j-2405-eurocode-masonry-basement-wall",
        "featured_case": "J-2405-V1",
        "guidance": (
            "A masonry basement wall holds the earth back only because the house above presses on it. So "
            "the light parts are critical: below large windows, below terraces and while the house is "
            "being built. Do not fill in the earth before the floor above and enough load are in place. "
            "Cross walls closer than twice the height lower the load that is needed."
        ),
        "formulas_latex": [
            r"N_{max} \le N_{lim} = \frac{t f_d}{3}",
            r"N_{min} \ge N_{req} = \frac{\rho_e h h_e^2}{\beta t}",
            r"\beta = 20 \;(b_c \ge 2h), \quad 60 - 20\frac{b_c}{h} \;(h < b_c < 2h), \quad 40 \;(b_c \le h)",
        ],
    },
    "mechanical/J-2407": {
        "group": "masonry-eurocode",
        "slug": "j-2407-eurocode-masonry-simplified-method",
        "featured_case": "J-2407-V1",
        "guidance": (
            "The quick way for houses and small blocks of flats. No moments are needed, because the "
            "limits on span and height keep them small. Outer walls lose the most by a long floor span, "
            "and walls below the roof carry little load off centre, so their factor is only 0.4. If a "
            "limit is not met, go to mechanical/J-2401."
        ),
        "formulas_latex": [
            r"N_{Ed} \le N_{Rd} = \Phi_s t f_d",
            r"\Phi_s = 0.85 - 0.0011\lambda^2, \quad \lambda = \frac{\rho_n h}{t_{ef}} \le 27",
            r"\text{end support: also } \Phi_s \le 1.3 - \frac{l_{f,ef}}{8} \le 0.85; \quad \text{top floor: also } \Phi_s \le 0.4",
            r"\rho_2 = 0.75 \text{ (rigid floors, intermediate)}, \text{ else } 1.0; \quad \rho_3 = \frac{1.5 l}{h} \le \rho_2; \quad \rho_4 = \frac{l}{2h} \le \rho_2",
            r"l_{f,ef} = l_f,\; 0.7 l_f,\; 0.5 l_f \text{ in m (one span; several or both ways; both)}",
            r"l_f \le 7\,\mathrm{m} \;(N_{Ed} \le k_G t f_d), \text{ else } \min(4.5 + 10t,\, 7\,\mathrm{m};\, 6\,\mathrm{m} \text{ for } f_d \le 2.5\,\mathrm{MPa}), \quad k_G = 0.2,\, 0.1",
            r"\text{wind:} \quad t \ge \frac{c_1 q_w h^2}{N_{min}} + c_2 h, \quad c_1,\, c_2 \text{ by } \frac{N_{min}}{t f_d} \text{, Table 4.1}",
        ],
    },
    "mechanical/J-1108": {
        "group": "masonry-material",
        "slug": "j-1108-is-1905-compressive-stress",
        "featured_case": "J-1108-V1",
        "guidance": (
            "Choose the strength of the units and the grade of the mortar, then see how much slenderness "
            "takes away. Strong mortar helps little with weak bricks: from M1 upwards the stress for "
            "bricks of 5 MPa stays at 0.50 MPa. Modular bricks are as high as they are wide, so give a "
            "unit shape of 1.0 for them."
        ),
        "formulas_latex": [
            r"f_c = f_b k_s k_a k_p",
            r"k_a = 0.7 + 1.5 A \le 1 \quad (A \text{ in } \mathrm{m}^2)",
            r"k_p = 1 \text{ for units above } 15\,\mathrm{MPa}",
            r"\text{random rubble:} \quad 0.75 f_b",
        ],
    },
    "mechanical/J-1109": {
        "group": "masonry-material",
        "slug": "j-1109-is-1905-tension-shear",
        "featured_case": "J-1109-V1",
        "guidance": (
            "Masonry carries almost no tension, so the code allows it only where a crack would not bring "
            "down a load. Take the smallest dead load for the shear stress and leave live load out. For a "
            "compound wall mechanical/J-2503 uses these values directly."
        ),
        "formulas_latex": [
            r"f_s = 0.1 + \frac{f_d}{6} \le 0.5\,\mathrm{MPa} \text{ (M1 or better)}",
            r"\text{M1 or better:} \quad f_{t1} = 0.07\,\mathrm{MPa}, \; f_{t2} = 0.14\,\mathrm{MPa} \text{ (units of 10 MPa or more)}",
            r"\text{M2:} \quad f_{t1} = 0.05\,\mathrm{MPa}, \; f_{t2} = 0.10\,\mathrm{MPa} \text{ (units of 7.5 MPa or more)}",
            r"\text{boundary walls:} \quad f_{t1} = 0.10\,\mathrm{MPa} \text{ (M1)}, \; 0.07\,\mathrm{MPa} \text{ (M2)}",
        ],
    },
    "mechanical/J-1309": {
        "group": "masonry-buildings",
        "slug": "j-1309-is-1905-wall-slenderness",
        "featured_case": "J-1309-V1",
        "guidance": (
            "Start with the height, then try the length: a short wall between cross walls is often less "
            "slender that way, and the code lets you use the smaller ratio. Concrete floors that rest on "
            "the wall give the best factor, 0.75. Take the result to mechanical/J-1108 or "
            "mechanical/J-2501."
        ),
        "formulas_latex": [
            r"\text{wall:} \quad SR = \min\left(\frac{h}{t_e}, \frac{l}{t}\right)",
            r"h = 0.75H \text{ (full)}, \; 0.85H \text{ (one end partial)}, \; 1.0H \text{ (partial)}, \; 1.5H \text{ (free top)}",
            r"l = 0.8L, \; 0.9L, \; 1.0L, \; 1.5L \text{ or } 2.0L \text{ by Table 5}",
            r"t_e = k_n t \text{ (piers)}, \quad \tfrac{2}{3}(t + t_2) \text{ (cavity)}",
            r"\text{column:} \quad SR = \max\left(\frac{h_t}{t}, \frac{h_b}{b}\right) \le 12, \quad h = H \text{ if held, else } 2H",
        ],
    },
    "mechanical/J-2501": {
        "group": "masonry-india",
        "slug": "j-2501-is-1905-vertical-load",
        "featured_case": "J-2501-V1",
        "guidance": (
            "Find the slenderness first with mechanical/J-1309. Take the load at the foot of the storey "
            "with the weight of the wall. A floor on one side only pushes the load off centre, which "
            "costs twice: the reduction factor drops and the stress at the edge grows. If the wall fails, "
            "stronger bricks help more than stronger mortar."
        ),
        "formulas_latex": [
            r"e \le \frac{t}{24}: \quad f_1 = \frac{W}{b t}, \quad f_c = f_b k_s k_a k_p",
            r"\frac{t}{24} < e \le \frac{t}{6}: \quad f_1 = \frac{W}{b t}\left(1 + \frac{6e}{t}\right), \quad f_c = 1.25 f_b k_s k_a k_p",
            r"e > \frac{t}{6}: \quad t_c = 3\left(\frac{t}{2} - e\right), \quad f_1 = \frac{2W}{b t_c}, \quad f_c \text{ as before}",
            r"k_a = 0.7 + 1.5 b t \le 1 \quad (b, t \text{ in m})",
            r"U = \frac{f_1}{f_c}",
        ],
    },
    "mechanical/J-2503": {
        "group": "masonry-india",
        "slug": "j-2503-indian-free-standing-wall",
        "featured_case": "J-2503-V1",
        "guidance": (
            "The table is the quick way; the tension check is the design. The two can differ, since the "
            "table is a rule of thumb and the tension falls with the square of the thickness. A plain "
            "wall of one brick is safe only to about 1.5 m in moderate wind; piers, a staggered plan or "
            "cross walls help more than extra thickness."
        ),
        "formulas_latex": [
            r"f_t = \frac{3 p H^2}{t^2} - w H",
            r"F_1 = \frac{w t^2}{p H}, \quad F_2 = \frac{w t^2}{p H_d}",
            r"U = \max\left(\min\left(\frac{f_t}{f_{ta}}, \frac{1.5}{F_1}\right), \; \frac{1.5}{F_2} \text{ with a damp-proof course}\right)",
            r"t_{min} = \max\left(\frac{H}{r}, \frac{H_d}{0.75 r}\right)",
            r"r = 10, \; 7, \; 5, \; 4 \text{ at } p = 0.285, \; 0.575, \; 0.86, \; 1.15\,\mathrm{kN/m^2}",
        ],
    },
    "mechanical/J-1205": {
        "group": "masonry-material",
        "slug": "j-1205-brick-mortar-quantity",
        "featured_case": "J-1205-V1",
        "guidance": (
            "Take off doors and windows before you enter the area. A wall of standard bricks needs about "
            "128 bricks per square metre when it is 240 mm thick, or 529 per cubic metre. Allow 2 to 5 % "
            "for waste; a wall with many corners and openings needs more."
        ),
        "formulas_latex": [
            r"t = m b + (m - 1) j, \quad m = 1, 2, 3, 4 \text{ unit widths}",
            r"n_A = \frac{m}{(l + j)(h + j)}, \quad n_V = \frac{n_A}{t}",
            r"v_m = 1 - n_V\, l b h",
            r"N = n_A A (1 + w), \quad V_m = v_m V_w (1 + w)",
        ],
    },
    "mechanical/J-4001": {
        "group": "masonry-seismic",
        "slug": "j-4001-masonry-building-seismic-limits",
        "featured_case": "J-4001-V1",
        "guidance": (
            "Start here before any strength check: these limits often decide whether masonry is possible "
            "at all. The reductions add up, so a school with few cross walls loses two storeys and 6 m. A "
            "height of 18.4 m still counts as 18 m."
        ),
        "formulas_latex": [
            r"n_{max} = n_t - k, \quad H_{max} = H_t - 3\,\mathrm{m} \cdot k",
            r"k: \; 1 \text{ (important)} + 1 \text{ (few) or } 2 \text{ (very few cross walls)} + 1 \text{ (weak brick)}",
            r"H_a = H_{max} + 0.4\,\mathrm{m}, \text{ or } +1.0\,\mathrm{m} \text{ with a ground step over } 0.6\,\mathrm{m}",
            r"r = \frac{H}{B} \le r_{max}",
            r"U = \max\left(\frac{n}{n_{max}}, \frac{H}{H_a}, \frac{r}{r_{max}}, \frac{s}{s_{max}}\right)",
        ],
    },
    "mechanical/J-4002": {
        "group": "masonry-seismic",
        "slug": "j-4002-masonry-pier-stiffness",
        "featured_case": "J-4002-V1",
        "guidance": (
            "For sharing a storey force only the relative stiffness matters, since E is the same for all "
            "walls of a storey. For a pier beside a window take the height of the window, not that of the "
            "storey. Go on with mechanical/J-4003."
        ),
        "formulas_latex": [
            r"\rho = \frac{h}{b}",
            r"\rho < 1: \; K = \eta_o \frac{E t}{3\rho}",
            r"1 \le \rho \le 4: \; K = \eta_o \frac{E t}{\rho^3 + 3\rho}",
            r"\rho > 4: \; K = 0",
            r"\eta_o = 0.98,\; 0.94,\; 0.88 \text{ for } \rho_o = 0.10,\; 0.20,\; 0.30; \quad \times\, 0.9 \text{ off centre}",
        ],
    },
    "mechanical/J-4003": {
        "group": "masonry-seismic",
        "slug": "j-4003-storey-shear-masonry-walls",
        "featured_case": "J-4003-V1",
        "guidance": (
            "Check the wall with the highest stress and also the wall with the least vertical load, "
            "because its shear strength is lower. For precast slabs without a topping fill in the gravity "
            "loads, since half of the force follows them. Then take the force to mechanical/J-4005 or "
            "J-4006."
        ),
        "formulas_latex": [
            r"K_i = \frac{\eta_i t_i}{3\rho_i} \;(\rho_i < 1), \quad \frac{\eta_i t_i}{\rho_i^3 + 3\rho_i} \;(1 \le \rho_i \le 4), \quad 0 \;(\rho_i > 4); \quad \rho_i = \frac{h_i}{b_i}",
            r"\text{rigid: } s_j = s_K = \frac{K_j}{\sum m_i K_i}",
            r"\text{flexible: } s_j = s_G = \frac{G_j}{\sum m_i G_i}",
            r"\text{semi-rigid: } s_j = \frac{s_K + s_G}{2}",
            r"V_j = s_j V, \quad \tau_j = \frac{V_j}{b_j t_j}",
        ],
    },
    "mechanical/J-4004": {
        "group": "masonry-seismic",
        "slug": "j-4004-masonry-seismic-shear-strength",
        "featured_case": "J-4004-V1",
        "guidance": (
            "Take the dead load and half of the live load without load factors, because vertical load "
            "helps here. The top storey and walls that carry no floor have little stress, so they can be "
            "the critical ones even though their shear is small."
        ),
        "formulas_latex": [
            r"f_{vE} = \zeta_N f_v",
            r"r_\sigma = \frac{\sigma_0}{f_v}",
            r"\text{brick: } \zeta_t = \frac{\sqrt{1 + 0.45\, r_\sigma}}{1.2}",
            r"\text{block: } \zeta_t = 1 + 0.23\, r_\sigma \;(r_\sigma \le 6.5), \quad 1.52 + 0.15\, r_\sigma \;(r_\sigma \le 16)",
        ],
    },
    "mechanical/J-4005": {
        "group": "masonry-seismic",
        "slug": "j-4005-brick-wall-seismic-shear",
        "featured_case": "J-4005-V1",
        "guidance": (
            "Tie columns at both ends of the wall bring the factor of 0.90. When the wall still fails, "
            "first try a stronger mortar, then bars in the joints (0.07 to 0.17 % of the section), then "
            "tie columns in the middle no more than 3 m apart."
        ),
        "formulas_latex": [
            r"V_m = \frac{f_{vE} A}{\gamma_{RE}}, \quad A = L t",
            r"V_h = \frac{1}{\gamma_{RE}} \left(f_{vE} A + \zeta_s f_{yh} A_{sh}\right)",
            r"V_c = \frac{1}{\gamma_{RE}} \left[\eta_c f_{vE} (A - A_c) + \zeta_c f_t A_c + 0.08 f_{yc} A_{sc} + \zeta_s f_{yh} A_{sh}\right]",
            r"\zeta_c = 0.5 \text{ (one column)},\; 0.4 \text{ (more)}; \quad \eta_c = 1.1 \;(s_c \le 3\,\mathrm{m}),\; 1.0 \text{ else}",
            r"V_R = \max(V_h,\, V_c), \quad U = \frac{V}{V_R}",
        ],
    },
    "mechanical/J-4006": {
        "group": "masonry-seismic",
        "slug": "j-4006-block-wall-seismic-shear",
        "featured_case": "J-4006-V1",
        "guidance": (
            "The filled share decides in steps: with 24 % the cores count fully, with 25 % they count 10 "
            "% more. The masonry gives most of the resistance, so vertical load and mortar matter more "
            "than bars in the cores."
        ),
        "formulas_latex": [
            r"V_R = \frac{1}{\gamma_{RE}} \left[f_{vE} A + \left(0.3 f_{t1} A_{c1} + 0.3 f_{t2} A_{c2} + 0.05 f_{y1} A_{s1} + 0.05 f_{y2} A_{s2}\right)\zeta_c\right]",
            r"\zeta_c = 0 \;(\rho < 0.15), \quad 1.0 \;(\rho < 0.25), \quad 1.10 \;(\rho < 0.5), \quad 1.15 \;(\rho \ge 0.5)",
            r"U = \frac{V}{V_R}",
        ],
    },
    "mechanical/J-4401": {
        "group": "masonry-strengthening",
        "slug": "j-4401-concrete-overlay-compression",
        "featured_case": "J-4401-V1",
        "guidance": (
            "Start with 60 mm of C25 concrete, which makes a brick column carry several times its old "
            "load. For a wall enter 1000 mm as the width and the bars per metre. If the force is far from "
            "the axis, the far bars decide: enter them with care."
        ),
        "formulas_latex": [
            r"N_0 = \varphi_{com} \left(f_{m0} A_{m0} + \alpha_c f_c A_c + \alpha_s f_y' A_s'\right)",
            r"\text{central: } \alpha_c = 0.8, \; \alpha_s = 0.85 \text{ (brick)}; \quad 0.7, \; 0.75 \text{ (blocks)}",
            r"N_e = f_{m0} A_m' + \alpha_c f_c A_c' + \alpha_s f_y' A_s' - \sigma_s A_s",
            r"\text{eccentric: } \alpha_c = 0.9, \; \alpha_s = 1.0 \text{ (brick)}; \quad 0.8, \; 0.95 \text{ (blocks)}",
            r"f_{m0} S_{mN} + \alpha_c f_c S_{cN} + \alpha_s f_y' A_s' e_N' - \sigma_s A_s e_N = 0",
            r"\sigma_s = f_y \; (x/h_0 \le \xi_b), \quad \text{else } 650 - 800\, x/h_0 \text{ within } \pm f_y",
            r"e_N = e + e_a + \frac{h}{2} - a, \quad e_N' = e + e_a - \left(\frac{h}{2} - a\right)",
            r"e_a = \frac{\beta^2 h}{2200} (1 - 0.022 \beta), \quad e \ge 0.05 h",
        ],
    },
    "mechanical/J-4402": {
        "group": "masonry-strengthening",
        "slug": "j-4402-concrete-overlay-shear",
        "featured_case": "J-4402-V1",
        "guidance": (
            "Even a thin concrete layer is much stronger in shear than an old brick wall, so a few walls "
            "are enough. Spread them evenly over the plan: a stiff wall attracts more of the earthquake "
            "force, which means a new distribution with mechanical/J-4003."
        ),
        "formulas_latex": [
            r"V_{cs} = 0.44\, \alpha_c f_t b h + 0.8\, \alpha_s f_y A_s \frac{h}{s}",
            r"\alpha_c = 0.8 \text{ (brick)}, \; 0.7 \text{ (blocks)}, \quad \alpha_s = 0.9",
            r"V_R = V_m + V_{cs}, \quad \text{seismic: } V_m + \frac{V_{cs}}{0.85}",
            r"U = \frac{V}{V_R}",
        ],
    },
    "mechanical/J-4403": {
        "group": "masonry-strengthening",
        "slug": "j-4403-mortar-overlay-compression",
        "featured_case": "J-4403-V1",
        "guidance": (
            "A wall of 240 mm with 40 mm of M15 on both faces carries more than twice its old load. When "
            "50 mm are not enough, change to a concrete layer."
        ),
        "formulas_latex": [
            r"N_0 = \varphi_{com} \left(f_{m0} A_{m0} + \alpha_c f_c A_c + \alpha_s f_y' A_s'\right)",
            r"\text{central: } \alpha_c = 0.75, \; \alpha_s = 0.8 \text{ (brick)}; \quad 0.65, \; 0.7 \text{ (blocks)}",
            r"N_e = f_{m0} A_m' + \alpha_c f_c A_c' + \alpha_s f_y' A_s' - \sigma_s A_s",
            r"\text{eccentric: } \alpha_c = 0.85, \; \alpha_s = 0.9 \text{ (brick)}; \quad 0.75, \; 0.8 \text{ (blocks)}",
            r"f_{m0} S_{mN} + \alpha_c f_c S_{cN} + \alpha_s f_y' A_s' e_N' - \sigma_s A_s e_N = 0",
            r"\sigma_s = f_y \; (x/h_0 \le \xi_b), \quad \text{else } 650 - 800\, x/h_0 \text{ within } \pm f_y",
            r"e_N = e + e_a + \frac{h}{2} - a, \quad e_N' = e + e_a - \left(\frac{h}{2} - a\right)",
            r"e_a = \frac{\beta^2 h}{2200} (1 - 0.022 \beta), \quad e \ge 0.05 h",
        ],
    },
    "mechanical/J-4404": {
        "group": "masonry-strengthening",
        "slug": "j-4404-mortar-overlay-shear",
        "featured_case": "J-4404-V1",
        "guidance": (
            "Sprayed mortar counts half as much again as mortar put on by hand, on top of its higher "
            "strength. Compare with a concrete layer (mechanical/J-4402) when the gain is too small."
        ),
        "formulas_latex": [
            r"V_{sj} = k \left(0.02 f b h + 0.2 f_y A_s \frac{h}{s}\right)",
            r"k = 1 \text{ (by hand)}, \; 1.5 \text{ (sprayed)}",
            r"V_R = V_m + V_{sj}, \quad \text{seismic: } V_m + \frac{V_{sj}}{0.9}",
            r"U = \frac{V}{V_R}",
        ],
    },
    "mechanical/J-4405": {
        "group": "masonry-strengthening",
        "slug": "j-4405-steel-angle-jacket",
        "featured_case": "J-4405-V1",
        "guidance": (
            "Masonry is soft, so even small angles take a good half of the load. If the check of the "
            "masonry with its share fails, take larger angles and share the load again. Battens stand at "
            "most 500 mm apart, near the ends 250 mm."
        ),
        "formulas_latex": [
            r"N_m = \frac{k_m E_{m0} A_{m0}}{k_m E_{m0} A_{m0} + E_a A_a} N, \quad N_a = N - N_m",
            r"M_m = \frac{k_m E_{m0} I_{m0}}{k_m E_{m0} I_{m0} + 0.9 E_a I_a} M, \quad M_a = M - M_m",
            r"I_a = 0.5 A_a a^2",
            r"k_m = 0.9 \text{ (sound)}, \; 0.8 \text{ (fair)}, \; 0.65 \text{ (repaired)}, \; 0 \text{ (cracked)}",
            r"\sigma_a = \frac{N_a}{A_a} + \frac{2 M_a}{A_a a} \le \sigma_R = \psi \varphi_a f_a",
            r"\psi = 0.95 \text{ (static)}, \; 0.90 \text{ (indirect)}, \; 0.85 \text{ (direct)}",
        ],
    },
    "mechanical/J-4406": {
        "group": "masonry-strengthening",
        "slug": "j-4406-prestressed-strut-strengthening",
        "featured_case": "J-4406-V1",
        "guidance": (
            "Bend the struts 3 to 5 mm further than the pull w and close only w on site, so that they "
            "stay under pressure. The prestress makes the struts carry at once, which angles without it "
            "do not."
        ),
        "formulas_latex": [
            r"N_m = \varphi_0 f_{m0} A_{m0}, \quad N_1 = N - N_m",
            r"N_1 \le N_p = \varphi_a f_{py}' A_p'",
            r"N \le \varphi_0 (f_{m0} A_{m0} + f_{py}' A_p')",
            r"N_R = N_m + \min(\varphi_a, \varphi_0) f_{py}' A_p', \quad U = \frac{N}{N_R}",
            r"\varphi_0 = \frac{1}{1 + \alpha \beta^2}, \quad \beta = \frac{H_0}{b}",
            r"0.4 f_{py}' \le \sigma_p' \le 0.7 f_{py}', \quad \sigma_p' \le \varphi_1 f_{py}'",
            r"w = 0.5 L \sqrt{\frac{2 \sigma_p'}{0.9 E_a}} + \delta",
        ],
    },
    "mechanical/J-4407": {
        "group": "masonry-strengthening",
        "slug": "j-4407-fibre-sheet-shear",
        "featured_case": "J-4407-V1",
        "guidance": (
            "The gain ends at 40 %. When the warning about the limit shows, more fibre does not help: use "
            "a mortar or concrete layer instead. Take the calculated thickness of the cloth (0.111 or "
            "0.167 mm for usual carbon cloth) and not the thickness with glue."
        ),
        "formulas_latex": [
            r"V_F = \alpha_f f_f\, n A_f \cos\alpha",
            r"f_f = 0.28 \times \text{design strength of Table 9.1.7}",
            r"V_R = V_m + V_F \le 1.4 \alpha_v V_m, \quad \text{seismic: } V_m + \frac{V_F}{\gamma_{RE}}",
            r"\alpha_v = 1.0 \text{ or } 0.9, \quad \gamma_{RE} = 1.0, \; 0.85 \text{ (composite)}",
            r"U = \frac{V}{V_R}",
        ],
    },
    "mechanical/J-4408": {
        "group": "masonry-strengthening",
        "slug": "j-4408-wire-rope-mortar-shear",
        "featured_case": "J-4408-V1",
        "guidance": (
            "Count the level ropes over the height of the wall and double them for nets on both faces. "
            "The gain ends at 40 % of the old resistance."
        ),
        "formulas_latex": [
            r"V_{rw} = \alpha_{rw} f_{rw}\, n A_{rw}",
            r"f_{rw} = 0.28 \times \text{design strength of Table 10.1.4}",
            r"V_R = V_m + V_{rw} \le 1.4 V_m, \quad \text{seismic: } V_m + \frac{V_{rw}}{0.9}",
            r"U = \frac{V}{V_R}",
        ],
    },
    "mechanical/J-4409": {
        "group": "masonry-strengthening",
        "slug": "j-4409-added-masonry-pilaster",
        "featured_case": "J-4409-V1",
        "guidance": (
            "Pilasters help most against slenderness. Compare the new ratio with the limit in "
            "mechanical/J-1401. When the wall fails for its load and not for its slenderness, a concrete "
            "or mortar layer does more."
        ),
        "formulas_latex": [
            r"N_R = \varphi \left(f_{m0} A_{m0} + 0.8 f_m A_m\right)",
            r"\beta = \frac{H_0}{h_T}, \quad h_T = 3.5 \sqrt{\frac{I}{A}}",
            r"\varphi = \frac{1}{1 + 12 \left(\dfrac{e}{h_T} + \sqrt{\dfrac{1}{12}\left(\dfrac{1}{\varphi_0} - 1\right)}\right)^2}",
            r"\varphi_0 = \frac{1}{1 + \alpha (\gamma_\beta \beta)^2}",
            r"U = \frac{N}{N_R}",
        ],
    },
    "mechanical/J-4411": {
        "group": "masonry-strengthening",
        "slug": "j-4411-storey-seismic-gain-layers",
        "featured_case": "J-4411-V1",
        "guidance": (
            "Multiply the capacity index of the storey by η_P. For walls with different layers, run each "
            "kind on its own and add their gains (η_P - 1). The stiffness factor goes into the new "
            "sharing of the storey shear."
        ),
        "formulas_latex": [
            r"\eta_P = 1 + (\eta_j - 1) \frac{A_s}{A_0}",
            r"\eta_j = \frac{240}{t_{w0}} \left[\eta_0 + 0.075 \left(\frac{t_{w0}}{240} - 1\right) / f_{vE}\right]",
            r"\text{one face: } \eta_k = \frac{240}{t_{w0}} \eta_{k0} - 0.75 \left(\frac{240}{t_{w0}} - 1\right)",
            r"\text{both faces: } \eta_k = \frac{240}{t_{w0}} \eta_{k0} - \left(\frac{240}{t_{w0}} - 1\right)",
            r"\text{cavity wall: } 1.3\, \eta_0, \quad \eta_k = 1.67 (\eta_{k0} - 0.4)",
            r"\text{concrete layer: } \eta_j = 2.5 \text{ (M2.5, M5)}, \; 2.0 \text{ (M7.5)}, \; 1.8 \text{ (M10)}",
        ],
    },
    "mechanical/J-4412": {
        "group": "masonry-strengthening",
        "slug": "j-4412-storey-seismic-gain-columns",
        "featured_case": "J-4412-V1",
        "guidance": (
            "Added columns mostly hold the walls together; they raise the shear capacity by 30 % at most. "
            "When the storey lacks more than that, combine them with layers on some walls "
            "(mechanical/J-4411)."
        ),
        "formulas_latex": [
            r"\eta_c = 1 + \frac{\sum_{j=1}^{4} (\eta_j - 1) A_j}{A_0}",
            r"\text{up to M2.5: } \eta_1 = 1.3, \; \eta_2 = 1.2, \; \eta_3 = 1.1, \; \eta_4 = 1.2",
            r"\text{from M5: } \eta_1 = \eta_2 = \eta_4 = 1.1, \; \eta_3 = 1.0; \quad \text{class B: } \eta_4 = 1.0",
        ],
    },
    "mechanical/J-1007": {
        "group": "masonry-material",
        "slug": "j-1007-mean-characteristic-design-strength",
        "featured_case": "J-1007-V1",
        "guidance": (
            "Useful for old buildings, where the mortar was tested and lies between two grades. Enter the "
            "measured strength of the mortar and the grade of the units; the result takes the place of "
            "the table value."
        ),
        "formulas_latex": [
            r"\text{compression: } f_m = k_1 f_1^{\alpha} (1 + 0.07 f_2) k_2",
            r"k_1 = 0.78 \text{ (brick)}, \, 0.46 \text{ (block)}, \, 0.79 \text{ (dressed)}, \, 0.22 \text{ (rubble)}",
            r"\alpha = 0.5, \; \text{blocks } 0.9",
            r"k_2 = 1; \quad \text{bricks, dressed stone } 0.6 + 0.4 f_2 \; (f_2 < 1)",
            r"k_2 = 0.4 + 0.24 f_2 \text{ (rubble, } f_2 < 2.5), \quad 0.8 \text{ (blocks, } f_2 = 0)",
            r"\text{blocks: also} \times (1.1 - 0.01 f_2) \; (f_2 > 10), \; \times 0.95 \text{ (MU20)}",
            r"\text{joints: } f_m = k \sqrt{f_2}",
            r"f_k = f_m (1 - 1.645 \delta_f), \quad f = \frac{f_k}{\gamma_f}",
        ],
    },
    "mechanical/J-1206": {
        "group": "masonry-material",
        "slug": "j-1206-grout-volume-block-wall",
        "featured_case": "J-1206-V1",
        "guidance": (
            "With one filled hole in three enter 0.33. Divide the volume of the holes in the drawing of "
            "the block by its outer volume for the void ratio. The strength that the grout brings is in "
            "mechanical/J-1003."
        ),
        "formulas_latex": [
            r"\alpha = \delta \rho",
            r"v_g = \alpha t, \quad V_g = v_g A",
            r"V_o = V_g (1 + w)",
        ],
    },
    "mechanical/J-1404": {
        "group": "masonry-buildings",
        "slug": "j-1404-cavity-wall-effective-thickness",
        "featured_case": "J-1404-V1",
        "guidance": (
            "The outer leaf helps against buckling but not in strength: use the effective thickness for "
            "the height to thickness ratio, and the inner leaf alone in mechanical/J-2001."
        ),
        "formulas_latex": [
            r"h_l = \sqrt{h_1^2 + h_2^2}",
            r"\beta = \frac{H_0}{h_l}",
            r"A = h_1 \cdot 1000\,\text{mm}",
            r"s \le s_{max} = 9\,\text{m} \text{ (intensity 6)}, \; 6\,\text{m} \text{ (7)}, \; 3\,\text{m} \text{ (8, 9)}",
        ],
    },
    "mechanical/J-2002": {
        "group": "masonry-strength-checks",
        "slug": "j-2002-biaxial-eccentric-compression",
        "featured_case": "J-2002-V1",
        "guidance": (
            "Corner columns and columns with beams from two sides are the usual cases. Add up the moments "
            "of each direction and divide by the total force for each eccentricity."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi f b h",
            r"\varphi = \frac{1}{1 + 12 \left[\left(\frac{e_b + e_{ib}}{b}\right)^2 + \left(\frac{e_h + e_{ih}}{h}\right)^2\right]}",
            r"e_{ib} = \frac{b}{\sqrt{12}} \sqrt{\frac{1}{\varphi_0} - 1} \; \frac{e_b/b}{e_b/b + e_h/h}",
            r"e_{ih} = \frac{h}{\sqrt{12}} \sqrt{\frac{1}{\varphi_0} - 1} \; \frac{e_h/h}{e_b/b + e_h/h}",
            r"\varphi_0 = \frac{1}{1 + \alpha \beta^2}, \; 1 \text{ for } \beta \le 3, \quad \beta = \gamma_\beta \frac{H_0}{\min(b, h)}",
            r"e_b \le 0.25 b, \quad e_h \le 0.25 h",
        ],
    },
    "mechanical/J-2004": {
        "group": "masonry-strength-checks",
        "slug": "j-2004-fresh-masonry-construction-stage",
        "featured_case": "J-2004-V1",
        "guidance": (
            "Fresh brickwork reaches about a third of its later strength, and slenderness hurts it far "
            "more. If the check fails, wait some days before the next floor, or prop the floor beside the "
            "wall."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi f b h",
            r"f = \gamma_a f_0, \quad f_0 \text{ for mortar without strength}",
            r"\gamma_a = 1.1 \text{ (wall)}, \; 1.1 (A + 0.7) \text{ (column, } A = b h < 0.3\,\text{m}^2)",
            r"\text{column of aligned blocks: } \gamma_a \text{ also} \times 0.7",
            r"\varphi = \frac{1}{1 + 12 \left[\frac{e}{h} + \sqrt{\frac{1}{12} \left(\frac{1}{\varphi_0} - 1\right)}\right]^2}, \quad \varphi_0 = \frac{1}{1 + 0.009 (\gamma_\beta H_0/h)^2}",
            r"\beta = \frac{H_0}{h} \le \beta_{max} = 14 \text{ (walls)}, \; 11 \text{ (columns)}",
        ],
    },
    "mechanical/J-2201": {
        "group": "masonry-strength-checks",
        "slug": "j-2201-masonry-tank-hoop-tension",
        "featured_case": "J-2201-V1",
        "guidance": (
            "Masonry carries very little tension: a wall of 370 mm with mortar M10 holds only a few "
            "metres of water in a small tank. Larger tanks need steel rings or reinforced concrete."
        ),
        "formulas_latex": [
            r"p = \gamma_Q \gamma_w H",
            r"N_t = \frac{p D}{2} \le N_R = f_t h",
            r"h_{min} = \frac{N_t}{f_t}, \quad H_{max} = \frac{2 f_t h}{\gamma_Q \gamma_w D}",
        ],
    },
    "mechanical/J-3004": {
        "group": "masonry-lintels",
        "slug": "j-3004-wall-beam-layout-loads",
        "featured_case": "J-3004-V1",
        "guidance": (
            "Start here for a wall over a shop or garage. A beam of a tenth to a seventh of the span is "
            "usual. Then go on with moment and tension (mechanical/J-3005), shear of the beam "
            "(mechanical/J-3006) and the wall itself (mechanical/J-3007)."
        ),
        "formulas_latex": [
            r"l_0 = \min(1.1 l_n, l_c), \quad \text{on a frame } l_c",
            r"h_{w0} = \min(h_w, l_0), \quad H_0 = h_{w0} + 0.5 h_b",
            r"\text{floors on the wall: } Q_1 = g_b + q_f, \quad Q_2 = g_w H_t + q_u + \frac{F_u}{l_0}",
            r"\text{own wall only: } Q_1 = 0, \quad Q_2 = g_b + g_w H_t",
            r"q_c = g_b + q_s + g_w \min(H_t, l_0/3)",
            r"H_t \le 18\,\text{m}; \quad l_0 \le 9\,\text{m, own wall only } 12\,\text{m}",
            r"\frac{h_w}{l_0} \ge 0.4 \text{, own wall only } \frac{1}{3}; \quad \frac{h_b}{l_0} \ge \frac{1}{10} \text{, own wall only } \frac{1}{15}",
            r"\frac{b_h}{l_0} \le 0.3 \text{, own wall only } 0.8",
            r"h_h \le \frac{5 h_w}{6}, \; h_w - h_h \ge 0.4\,\text{m; own wall only } h_w - h_h \ge 0.5\,\text{m}",
            r"a \ge 0.15 l_0 \text{ (edge; own wall only } 0.1 l_0), \; 0.07 l_0 \text{ (middle)}",
        ],
    },
    "mechanical/J-3005": {
        "group": "masonry-lintels",
        "slug": "j-3005-wall-beam-moment-tension",
        "featured_case": "J-3005-V1",
        "guidance": (
            "The wall takes most of the moment as an arch, and the beam becomes its tie: expect a small "
            "moment and a large tension. A door near the support breaks the arch and can treble the "
            "moment."
        ),
        "formulas_latex": [
            r"M_b = M_1 + \alpha_M M_2, \quad N_{bt} = \eta_N \frac{M_2}{H_0}",
            r"\text{simple: } \alpha_M = \psi_M \left(1.7 \frac{h_b}{l_0} - 0.03\right), \; \frac{h_b}{l_0} \le \frac{1}{6}",
            r"\text{simple: } \psi_M = 4.5 - 10 \frac{a}{l_0}, \quad \eta_N = 0.44 + 2.1 \frac{h_w}{l_0}",
            r"\text{continuous: } \alpha_M = \psi_M \left(2.7 \frac{h_b}{l_0} - 0.08\right), \; \frac{h_b}{l_0} \le \frac{1}{7}",
            r"\text{continuous: } \psi_M = 3.8 - 8 \frac{a}{l_0}, \quad \eta_N = 0.8 + 2.6 \frac{h_w}{l_0}",
            r"\text{no opening: } \psi_M = 1; \quad a \le 0.35 l_0, \; h_w \le l_0, \; \alpha_M \le 1",
            r"\text{simple, own wall only: } \alpha_M \text{ and } \eta_N \times 0.8",
            r"M_{bj} = M_{1j} + \alpha_{Mj} M_{2j}, \quad \alpha_{Mj} = 0.4, \; \text{with an opening } 0.75 - \frac{a}{l_0}",
            r"H_0 = h_w + 0.5 h_b",
        ],
    },
    "mechanical/J-3006": {
        "group": "masonry-lintels",
        "slug": "j-3006-wall-beam-shear-force",
        "featured_case": "J-3006-V1",
        "guidance": (
            "Much more of the shear than of the moment stays in the beam, because the arch in the wall "
            "ends close to the supports. Then design the stirrups with mechanical/R-2102."
        ),
        "formulas_latex": [
            r"V_b = V_1 + \beta_v V_2",
            r"\beta_v = 0.6 \text{ (edge)}, \; 0.7 \text{ (middle)}; \quad \text{with an opening } 0.7, \; 0.8",
            r"\text{own wall only: } \beta_v = 0.45, \; \text{with an opening } 0.5",
            r"\text{simple beam: } V_1 = \frac{Q_1 l_n}{2}, \quad V_2 = \frac{Q_2 l_n}{2}",
        ],
    },
    "mechanical/J-3007": {
        "group": "masonry-lintels",
        "slug": "j-3007-wall-beam-wall-check",
        "featured_case": "J-3007-V1",
        "guidance": (
            "Shear of the wall often governs. Tie columns at the supports settle both checks at once and "
            "are usual in new buildings; a deeper ring beam also helps."
        ),
        "formulas_latex": [
            r"V_2 \le V_R = \xi_1 \xi_2 \left(0.2 + \frac{h_b}{l_0} + \frac{h_t}{l_0}\right) f h h_w",
            r"\xi_1 = 1 \text{ (one storey)}; \quad \text{else } 1.3 \; (b_f/h = 3) \text{ to } 1.5 \; (b_f/h \ge 7)",
            r"\xi_2 = 1; \quad \text{with an opening } 0.9 \text{ (several storeys)}, \; 0.6 \text{ (one)}",
            r"Q_2 \le Q_R = \xi f h, \quad \xi = 0.25 + 0.08 \frac{b_f}{h}",
            r"\text{simple beam: } V_2 = \frac{Q_2 l_n}{2}",
        ],
    },
    "mechanical/J-3201": {
        "group": "masonry-reinforced",
        "slug": "j-3201-mesh-reinforced-brick-compression",
        "featured_case": "J-3201-V1",
        "guidance": (
            "The mesh keeps the bricks from splitting and can raise the strength by half or more in a "
            "short column. It does nothing against buckling or bending. Keep the meshes close: one every "
            "three to five courses."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi_n f_n b h",
            r"f_n = f + 2 \left(1 - \frac{2 e}{y}\right) \rho f_y, \quad y = \frac{h}{2}, \; f_y \le 320\,\text{MPa}",
            r"\rho = \frac{(a + b_n) A_s}{a b_n s_n}, \quad A_s = \frac{\pi d^2}{4}",
            r"\varphi_n = \frac{1}{1 + 12 \left[\frac{e}{h} + \sqrt{\frac{1}{12} \left(\frac{1}{\varphi_{0n}} - 1\right)}\right]^2}",
            r"\varphi_{0n} = \frac{1}{1 + (0.0015 + 0.45 \rho) \beta^2}, \quad \beta = \gamma_\beta \frac{H_0}{h} \le 16",
            r"\frac{e}{h} \le 0.17, \quad 0.1\,\% \le \rho \le 1\,\%",
        ],
    },
    "mechanical/J-3202": {
        "group": "masonry-reinforced",
        "slug": "j-3202-composite-brick-axial-compression",
        "featured_case": "J-3202-V1",
        "guidance": (
            "For a new column with faces from the start. When faces are added to an old column, use "
            "mechanical/J-4401 or mechanical/J-4403, which reduce the strength of the new part."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi_{com} (f A + f_c A_c + \eta_s f_y' A_s')",
            r"A_c = 2 b_c t_c, \quad A = b h - A_c",
            r"\eta_s = 1.0 \text{ (concrete)}, \; 0.9 \text{ (mortar)}",
            r"\varphi_{com} \text{ from } \beta = \frac{H_0}{\min(b, h)} \text{ and } \rho = \frac{A_s'}{b h} \text{, Table 8.2.3}",
        ],
    },
    "mechanical/J-3203": {
        "group": "masonry-reinforced",
        "slug": "j-3203-composite-brick-eccentric-compression",
        "featured_case": "J-3203-V1",
        "guidance": (
            "The choice when the force lies more than 0.3·h off the axis, where plain masonry is not "
            "allowed. Crane columns of brick are the classic case. Try equal bars on both faces first, "
            "since wind and cranes push both ways."
        ),
        "formulas_latex": [
            r"N \le N_u = f A' + f_c A_c' + \eta_s f_y' A_s' - \sigma_s A_s",
            r"f S_N + f_c S_{cN} + \eta_s f_y' A_s' e_N' - \sigma_s A_s e_N = 0",
            r"e_N = e + e_a + \frac{h}{2} - a, \quad e_N' = e + e_a - \left(\frac{h}{2} - a\right)",
            r"e_a = \frac{\beta^2 h}{2200} (1 - 0.022 \beta), \quad \beta = \frac{H_0}{h}, \; e \ge 0.05 h",
            r"\sigma_s = f_y \; (\xi = x/h_0 \le \xi_b), \quad \text{else } 650 - 800 \xi \text{ within } \pm f_y",
            r"\xi_b = 0.47 \text{ (HPB300)}, \; 0.44 \text{ (HRB335)}, \; 0.36 \text{ (HRB400)}",
            r"\eta_s = 1.0 \text{ (concrete)}, \; 0.9 \text{ (mortar)}",
        ],
    },
    "mechanical/J-3205": {
        "group": "masonry-reinforced",
        "slug": "j-3205-tie-column-wall-eccentric",
        "featured_case": "J-3205-V1",
        "guidance": (
            "Take the moment out of the plane from the beam that rests on the wall (mechanical/J-1304) or "
            "from wind (mechanical/J-1303), and divide it by the force. More bars help only when the "
            "eccentricity is large."
        ),
        "formulas_latex": [
            r"\text{small, } \xi > \xi_b: \; N_e = [f (l - b_c) + f_c b_c] x + f_y A_s - \sigma_s A_s",
            r"\sigma_s = 650 - 800 \xi \text{ within } \pm f_y, \quad \xi = x/h_0",
            r"\text{large: } N_e = f (l - b_c) x - f_y A_s",
            r"x \text{ from the moments about the force, with } e_N = e + e_a + \frac{h}{2} - a",
            r"e_a = \frac{\beta^2 h}{2200} (1 - 0.022 \beta), \quad \beta = \frac{H_0}{h}, \; e \ge 0.05 h",
            r"N \le N_u = \min(N_e, N_0), \quad N_0 \text{ as in J-3204}",
        ],
    },
    "mechanical/J-1102": {
        "group": "masonry-material",
        "slug": "j-1102-normalised-unit-strength",
        "featured_case": "J-1102-V1",
        "guidance": (
            "Low, wide units look strong in a test because the plates of the press hold them; the shape "
            "factor removes this effect. Take both factors from EN 772-1. The result goes into "
            "mechanical/J-1101."
        ),
        "formulas_latex": [
            r"f_b = k_c \delta f_{cm}",
            r"f_{cm} = f_c, \; \text{or } \frac{f_c}{1 - 1.645 v_c} \text{ (characteristic)}",
        ],
    },
    "mechanical/J-1106": {
        "group": "masonry-material",
        "slug": "j-1106-masonry-stiffness-creep-movement",
        "featured_case": "J-1106-V1",
        "guidance": (
            "Use it to choose the distance between movement joints or to compare two leaves of different "
            "masonry: clay grows with moisture, concrete and calcium silicate shrink. Run it once with "
            "the high and once with the low end of each range."
        ),
        "formulas_latex": [
            r"E = K_E f_k, \quad G = 0.4 E",
            r"E_{lt} = \frac{E}{1 + \varphi}",
            r"\varepsilon_{\sigma} = \frac{\sigma}{E_{lt}}",
            r"u_L = L \left(\varepsilon_m + \alpha_t \Delta T - \varepsilon_{\sigma}\right)",
        ],
    },
    "mechanical/J-1307": {
        "group": "masonry-eurocode",
        "slug": "j-1307-floor-wall-joint-moment",
        "featured_case": "J-1307-V1",
        "guidance": (
            "Check the top and the bottom of a wall one after the other: at the top the other wall stands "
            "above the floor, at the bottom below it. The top storey is often critical, because the load "
            "is small and there is no wall above to share the moment. The moment goes into "
            "mechanical/J-2401."
        ),
        "formulas_latex": [
            r"K_i = \frac{n_i E_i I_i}{L_i}, \quad I_i = \frac{t_i^3}{12}, \quad n = 4, \; \text{hinged } 3",
            r"m_i = \frac{w_i l_i^2}{4 (n_i - 1)}",
            r"M_1 = \frac{K_1}{K_1 + K_2 + K_3 + K_4} |m_3 - m_4|",
            r"k_m = \frac{K_3 + K_4}{K_1 + K_2} \le 2, \quad \eta = 1 - \frac{k_m}{4}",
            r"e = \frac{\eta M_1}{N_{Ed}}, \quad M_d = N_{Ed} e",
            r"e > 0.45 t: \; e = \frac{1}{2} \left(t - \frac{N_{Ed}}{f_d}\right) \; \text{for } \frac{N_{Ed}}{f_d} \le 0.1 t",
        ],
    },
    "mechanical/J-2306": {
        "group": "masonry-eurocode",
        "slug": "j-2306-arching-wall-lateral",
        "featured_case": "J-2306-V1",
        "guidance": (
            "For infill walls in a stiff frame, where bending alone gives too little. Use the strength in "
            "the direction of the thrust: along the wall it is often much lower than from floor to floor."
        ),
        "formulas_latex": [
            r"r = 0.9 t - d_a",
            r"N_{ad} = 1.5 f_d \frac{t}{10}",
            r"q_{lat} = f_d \left(\frac{t}{l_a}\right)^2 \frac{r}{0.9 t}",
            r"u = \frac{W_{Ed}}{q_{lat}}",
        ],
    },
    "mechanical/J-2406": {
        "group": "masonry-eurocode",
        "slug": "j-2406-wall-vertical-and-wind",
        "featured_case": "J-2406-V1",
        "guidance": (
            "A light load is often worse than a heavy one, because the wind then gives a larger "
            "eccentricity: check the smallest vertical load with full wind too. Side supports help only "
            "as far as the wall is short."
        ),
        "formulas_latex": [
            r"k = 8 \mu \alpha \frac{l^2}{h^2} \le 1",
            r"M_w = \frac{k W_{Ed} h^2}{8}",
            r"e_m = \frac{M_{md} + M_w}{N_{md}} + \frac{h_{ef}}{450}",
            r"e_{mk} = e_m + 0.002 \varphi \lambda \sqrt{t e_m} \ge 0.05 t, \quad \text{creep for } \lambda > 15",
            r"\Phi_m = \left(1 - \frac{2 e_{mk}}{t}\right) e^{-u_{\lambda}^2/2}",
            r"u_{\lambda} = \frac{\lambda/\sqrt{K_E} - 0.063}{0.73 - 1.17 e_{mk}/t}",
            r"N_{Rd} = \Phi_m t f_d",
        ],
    },
    "mechanical/J-2408": {
        "group": "masonry-eurocode",
        "slug": "j-2408-masonry-building-three-storeys",
        "featured_case": "J-2408-V1",
        "guidance": (
            "For houses: one factor replaces the check of eccentricity. The refusal names each condition "
            "that the building breaks. The strength steps down at a slenderness of 18, so a slightly "
            "thicker wall can help a lot."
        ),
        "formulas_latex": [
            r"N_{Rd} = c_A f_d t",
            r"c_A = 0.50 \; (\lambda \le 18), \; 0.36 \; (18 < \lambda \le 21), \quad \lambda = \frac{h_{ef}}{t_{ef}}",
            r"S_w = \sum t_w l_w^2, \quad l_w > 0.2 h_{tot}",
            r"S_{req} = c_t c_i w_{Ek} l_{by} h_{tot}^2",
            r"c_i = 1.0 \text{ (rectangular)}, \; 0.67 \text{ (with flanges)}",
            r"u_s = \frac{S_{req}}{S_w}",
        ],
    },
    "mechanical/J-2409": {
        "group": "masonry-eurocode",
        "slug": "j-2409-shear-wall-simplified",
        "featured_case": "J-2409-V1",
        "guidance": (
            "It gives the same result as mechanical/J-2403 with less input about the compressed part. Use "
            "the load case with the smallest vertical force: friction and the compressed length both fall "
            "with it."
        ),
        "formulas_latex": [
            r"V_{Rd} = \min(V_s, V_{lim})",
            r"V_s = c_v \left(\frac{l}{2} - e_{Ed}\right) t \frac{f_{vk0}}{\gamma_M} + 0.4 \frac{N_{Ed}}{\gamma_M}",
            r"V_{lim} = 3 \left(\frac{l}{2} - e_{Ed}\right) t \frac{f_{vlt}}{\gamma_M}",
            r"\text{filled: } c_v = 3, \, f_{vlt} = 0.065 f_b; \quad \text{unfilled: } 1.5, \, 0.045 f_b",
            r"e_{Ed} = \frac{M_{Ed}}{N_{Ed}} \ge \frac{l}{6}",
            r"u_N = \frac{N_{Ed}}{0.5 l t f_d} \le 1",
        ],
    },
    "mechanical/J-2410": {
        "group": "masonry-eurocode",
        "slug": "j-2410-cavity-wall-ties",
        "featured_case": "J-2410-V1",
        "guidance": (
            "The least number governs in most low buildings. If the inner leaf is much stiffer than the "
            "outer one, the ties at the top and at openings take more than their share, so stay clear of "
            "the limit."
        ),
        "formulas_latex": [
            r"F_d = \frac{F_k}{\gamma_M}",
            r"n_t = \max\left(\frac{W_{Ed}}{F_d}, n_{min}\right)",
            r"F_{Ed} = \frac{W_{Ed}}{n_t}",
            r"s_h = \frac{1}{n_t s_v}",
        ],
    },
    "mechanical/J-2411": {
        "group": "masonry-eurocode",
        "slug": "j-2411-wall-height-length-limits",
        "featured_case": "J-2411-V1",
        "guidance": (
            "A quick first check for infill walls and partitions. If the wall is too high, hold a free "
            "edge or divide the length with posts before you make it thicker."
        ),
        "formulas_latex": [
            r"h \le h_{max} = r_h t",
            r"\text{four edges: } r_h = 80 \; (l/t \le 30), \; 70 \text{ to } 50 \; (30 \text{ to } 40), \; 50 \text{ to } 30 \; (40 \text{ to } 120)",
            r"\text{one side free: } r_h = 70 \; (l/t \le 20), \; 70 \text{ to } 30 \; (20 \text{ to } 60), \; 30 \; (> 60)",
            r"\text{top free: } r_h = 80 \; (l/t \le 40), \; 60 \text{ to } 20 \; (40 \text{ to } 55), \; 20 \text{ to } 15 \; (55 \text{ to } 120)",
            r"\text{top and bottom: } r_h = 30",
        ],
    },
    "mechanical/J-3101": {
        "group": "masonry-lintels",
        "slug": "j-3101-eurocode-composite-lintel",
        "featured_case": "J-3101-V1",
        "guidance": (
            "The masonry above works as the compressed part, so it needs full joints and must harden "
            "before the props go. Enter only the height that is really solid, up to a sill or an opening "
            "above."
        ),
        "formulas_latex": [
            r"l_{ef} = 1.15 l_{cl}, \quad M_{Ed} = \frac{q_{Ed} l_{ef}^2}{8}",
            r"z = \min(0.7 l_{ef}, \; 0.4 h + 0.2 l_{ef}), \quad d = 1.3 z",
            r"M_{Rd} = A_s f_{yd} z \le M_{max}",
            r"M_{max} = 0.4 f_d b d^2 \text{ (Group 1)}, \quad 0.3 f_d b d^2 \text{ (other)}",
            r"V_{Ed} = \frac{q_{Ed} l_{cl}}{2} \le V_{Rd} = f_{vd} b d",
            r"h_{cr} = 0.5 \min(l_{ef}, d)",
        ],
    },
    "mechanical/J-3401": {
        "group": "masonry-reinforced",
        "slug": "j-3401-reinforced-masonry-bending",
        "featured_case": "J-3401-V1",
        "guidance": (
            "Start with a guess for the bars and read the area that is needed. If the masonry limit "
            "governs, more bars do not help: make the section deeper or the masonry stronger."
        ),
        "formulas_latex": [
            r"M_{Rd} = A_s f_{yd} z \le M_{max}",
            r"z = d \left(1 - 0.5 \frac{A_s f_{yd}}{b_{ef} d f_d}\right) \le 0.95 d",
            r"\text{rectangle: } M_{max} = 0.4 f_d b d^2 \text{ (Group 1)}, \; 0.3 f_d b d^2 \text{ (other)}",
            r"\text{flange: } M_{max} = f_d b_{ef} t_f (d - 0.5 t_f)",
            r"\text{T: } b_{ef} = \min(b, \; t_r + 12 t_f, \; h/3)",
            r"\text{L: } b_{ef} = \min(b, \; t_r + 6 t_f, \; h/6)",
            r"M_{tot} = M_{Ed} + \frac{N_{Ed} h_{ef}^2}{2000 t} \; \text{for } \frac{h_{ef}}{t} > 12",
        ],
    },
    "mechanical/J-3403": {
        "group": "masonry-reinforced",
        "slug": "j-3403-reinforced-masonry-shear",
        "featured_case": "J-3403-V1",
        "guidance": (
            "For a pocket wall that holds earth choose beam, with the distance of the pockets as width "
            "and Annex J for the strength. Links that are weaker than the least area count for nothing, "
            "so either leave them out or use enough."
        ),
        "formulas_latex": [
            r"V_{Rd} = V_{Rd1} + V_{Rd2} \le V_{max}, \quad V_{Rd1} = f_{vd} b d",
            r"\text{wall: } V_{Rd2} = 0.9 A_{sw} f_{yd}, \quad V_{max} = 2.0\,\text{MPa} \cdot b d",
            r"\text{beam: } V_{Rd2} = 0.9 d \frac{A_{sw}}{s} f_{yd} (1 + \cot \alpha) \sin \alpha",
            r"\text{beam: } V_{max} = 0.25 f_d b d",
            r"\text{Annex J: } f_{vd} = \chi \frac{0.35 + 17.5 \rho}{\gamma_M}, \quad \le \frac{0.7}{\gamma_M} \text{ before } \chi, \; \le \frac{1.75}{\gamma_M} \text{ after}",
            r"\rho = \frac{A_s}{b d}, \quad \chi = 2.5 - 0.25 \frac{a_v}{d} \; (a_v \le 6 d)",
            r"\text{beam: } f_{vd} = f_{vd0} \min\left(\frac{2 d}{a_x}, 4\right) \le 0.3\,\text{MPa}, \; \ge f_{vd0}",
            r"A_{min} = 0.0005 b d",
        ],
    },
    "mechanical/J-3407": {
        "group": "masonry-reinforced",
        "slug": "j-3407-eurocode-confined-masonry",
        "featured_case": "J-3407-V1",
        "guidance": (
            "For walls with tie columns in earthquake or wind regions. A larger vertical force raises "
            "both results as long as the bars still yield, so check the load case with the smallest one."
        ),
        "formulas_latex": [
            r"y = \frac{N_{Ed} + A_s f_{yd}}{f_d t}",
            r"M_{Rd} = A_s f_{yd} \left(\frac{L}{2} - a_s\right) + f_d t y \frac{L - y}{2}",
            r"\varepsilon_s = \varepsilon_{mu} \frac{L - a_s - x}{x} \ge \frac{f_{yd}}{E_s}, \quad x = \frac{y}{0.8}",
            r"V_{Rd} = \frac{f_{vk}}{\gamma_M} t l_c + V_c",
            r"f_{vk} = f_{vk0} + 0.4 \frac{N_{Ed}}{t L} \le 0.065 f_b",
            r"\text{unfilled upright joints: } 0.5 f_{vk0} \text{ and } 0.045 f_b",
        ],
    },
    "mechanical/J-1302": {
        "group": "masonry-buildings",
        "slug": "j-1302-rigid-elastic-scheme-frame",
        "featured_case": "J-1302-V1",
        "guidance": (
            "The roof acts as a flat beam between the cross walls and takes part of the wind. The closer "
            "the walls and the stiffer the roof, the smaller η. Moving one cross wall can halve the "
            "moment at the foot of the long walls."
        ),
        "formulas_latex": [
            r"R = W + \frac{3}{8} (q_1 + q_2) H",
            r"M_A = \frac{q_1 H^2}{8} + \frac{\eta R H}{1 + r_I}",
            r"M_B = \frac{q_2 H^2}{8} + \frac{\eta R H r_I}{1 + r_I}",
            r"\eta \text{ from Table 4.2.4: class of the roof and } s",
            r"R_s = \eta R, \quad R_w = (1 - \eta) R",
        ],
    },
    "mechanical/J-1306": {
        "group": "masonry-buildings",
        "slug": "j-1306-masonry-load-combination-stability",
        "featured_case": "J-1306-V1",
        "guidance": (
            "For overturning take moments about the edge that the body would turn on. A free-standing "
            "wall under wind is the typical case: its own weight helps, the wind acts against it. The "
            "factor 0.8 keeps a reserve in the weight."
        ),
        "formulas_latex": [
            r"S = 1.3 S_{G2} + \gamma_L \left(\gamma_{Q1} S_{Q1} + \sum_{i \ge 2} \gamma_{Qi} \psi_{ci} S_{Qi}\right)",
            r"\text{strength: } S_d = \gamma_0 (S - 1.0\, S_{G1}) \le R_d",
            r"\text{stability: } S_d = \gamma_0 S \le S_h = 0.8\, S_{G1}",
            r"Q_1 \text{: the load that gives the largest } S",
        ],
    },
    "mechanical/J-2007": {
        "group": "masonry-strength-checks",
        "slug": "j-2007-aerated-concrete-block-compression",
        "featured_case": "J-2007-V1",
        "guidance": (
            "Thin walls lose strength fast when a floor rests on one side only: the eccentricity then "
            "lowers both φ and η. A floor that bears over the full thickness is the cheapest cure."
        ),
        "formulas_latex": [
            r"N \le N_u = 0.75\, \varphi\, \eta f b h",
            r"\beta = \gamma_\beta \frac{H_0}{h}, \quad \gamma_\beta = 1.1 \text{ (thick joints)}, \; 1.0 \text{ (thin)}",
            r"\varphi = \frac{1}{1 + 12 \left[\frac{e}{h} + \sqrt{\frac{1}{12} \left(\frac{1}{\varphi_0} - 1\right)}\right]^2}, \quad \varphi_0 = \frac{1}{1 + 0.0015 \beta^2}",
            r"h < 200 \text{ mm: } \eta = 1 - 0.9 \left(\frac{2 e}{h} - 0.4\right) \le 1",
            r"e \le 0.25 h",
        ],
    },
    "mechanical/J-2303": {
        "group": "masonry-strength-checks",
        "slug": "j-2303-aerated-concrete-infill-wall",
        "featured_case": "J-2303-V1",
        "guidance": (
            "High walls in halls and parapets fail first. A concrete band or a column in the wall "
            "shortens the span: half the span is a quarter of the moment. Tie the wall at the sides and "
            "the top, otherwise it stands as a cantilever."
        ),
        "formulas_latex": [
            r"w = 0.9 \cdot 1.5\, \beta_{gz} \mu_s \mu_z w_0",
            r"g_{Eh} = 1.3\, \zeta_1 \zeta_2 \alpha_{max} g_k, \quad \zeta_2 = 1 + \frac{z}{H_b}",
            r"\text{panel: } M = \alpha_y q H^2, \; \text{strip: } \frac{q H^2}{8}, \; \text{cantilever: } \frac{q H^2}{2}",
            r"\frac{M}{W} - \frac{N}{A} \le f_{tm}, \quad W = \frac{h^2}{6}, \; A = h",
            r"M_u = \left(f_{tm} + \frac{N}{A}\right) W, \quad N = \frac{g_k H}{2} \text{ (mid-height)}, \; g_k H \text{ (foot)}",
        ],
    },
    "mechanical/J-3206": {
        "group": "masonry-reinforced",
        "slug": "j-3206-confined-brick-wall-shear",
        "featured_case": "J-3206-V1",
        "guidance": (
            "The brickwork itself carries most of the shear. A column in the middle adds its concrete "
            "and, when the columns stand within 3 m, also raises the brickwork by a tenth. Bars in the "
            "joints matter mainly for ductility."
        ),
        "formulas_latex": [
            r"V \le V_u = f_v A + \zeta_s f_{yh} A_{sh} \quad \text{(no columns)}",
            r"\begin{aligned} V \le V_u = {} & \eta_c f_v (A - A_c) + \zeta_c f_t A_c \\ & + 0.08 f_{yc} A_{sc} + \zeta_s f_{yh} A_{sh} \end{aligned}",
            r"\zeta_c = 0.5 \text{ (one column)}, \; 0.4 \text{ (more)}; \quad \eta_c = 1.1 \; (s_c \le 3 \text{ m}), \; 1.0",
            r"\zeta_s = 0.10,\, 0.12,\, 0.14,\, 0.15,\, 0.12 \text{ for } \tfrac{H}{l} = 0.4,\, 0.6,\, 0.8,\, 1.0,\, 1.2",
            r"A_c \le 0.15 A \; (0.25 A), \quad 0.0007 \le \rho_h \le 0.0017",
        ],
    },
    "mechanical/J-3207": {
        "group": "masonry-reinforced",
        "slug": "j-3207-confined-block-wall-shear",
        "featured_case": "J-3207-V1",
        "guidance": (
            "The factor jumps with the share of grouted cavities, so one more core can count twice. Bars "
            "add little to the static shear; the grout does the work."
        ),
        "formulas_latex": [
            r"V \le V_u = f_v A + \zeta_c (0.3 f_t A_c + 0.05 f_y A_s)",
            r"\zeta_c = 0 \; (\rho_c < 0.15), \; 1.0 \; (< 0.25), \; 1.10 \; (< 0.5), \; 1.15 \; (\ge 0.5)",
            r"\rho_c = \frac{n}{n_o}, \quad A_c = n A_{c1}, \quad A_s = n A_{s1}, \quad A = l h",
        ],
    },
    "mechanical/J-3303": {
        "group": "masonry-reinforced",
        "slug": "j-3303-flanged-block-wall-bending",
        "featured_case": "J-3303-V1",
        "guidance": (
            "A flange at the pressed end keeps the compressed depth small, so the bars at the other end "
            "yield and the wall stays ductile. The gain in moment is modest when the bars govern; it is "
            "large when the masonry would fail first."
        ),
        "formulas_latex": [
            r"\text{T, I: } b_f' = \min\left(\frac{H_0}{3},\, L_w,\, b + 12 h_f',\, b_f\right)",
            r"\text{L: } b_f' = \min\left(\frac{H_0}{6},\, \frac{L_w}{2},\, b + 6 h_f',\, b_f\right)",
            r"N = f_g C + f_y A_s' - \sigma_s A_s - f_y \rho_w b (h_0 - 1.5 x)",
            r"C = b_f' x \; (x \le h_f'), \quad b x + (b_f' - b) h_f' \; (x > h_f')",
            r"N e_N \le f_g S_C + f_y A_s' (h_0 - a_s') - \tfrac{1}{2} f_y \rho_w b (h_0 - 1.5 x)^2",
            r"x > \xi_b h_0: \; \sigma_s = f_y \frac{x/h_0 - 0.8}{\xi_b - 0.8} \text{, no distributed bars}",
            r"e_N = \frac{M}{N} + e_a + h - y_c - a_s; \quad x < 2 a_s': \text{ moment about } A_s', \; u \ge \frac{M}{M_u}",
        ],
    },
    "mechanical/J-3305": {
        "group": "masonry-reinforced",
        "slug": "j-3305-reinforced-block-coupling-beam",
        "featured_case": "J-3305-V1",
        "guidance": (
            "Shear usually governs a short coupling beam. When the section limit governs, more stirrups "
            "do not help: make the beam deeper or use a concrete beam."
        ),
        "formulas_latex": [
            r"V_b \le V_m = 0.25 f_g b h_0",
            r"V_b \le V_u = 0.8 f_{vg} b h_0 + f_{yv} \frac{A_{sv}}{s} h_0",
            r"f_{vg} = 0.2 f_g^{0.55}, \quad h_0 = h - a_s",
            r"M \le M_u = f_y A_s \left(h_0 - \frac{x}{2}\right), \quad x = \frac{f_y A_s}{f_g b} \le \xi_b h_0",
        ],
    },
    "mechanical/J-3306": {
        "group": "masonry-reinforced",
        "slug": "j-3306-block-wall-eccentric-load",
        "featured_case": "J-3306-V1",
        "guidance": (
            "A floor on one side puts its load about a third of the thickness off the middle. The load "
            "from the storeys above stands in the middle again, so take the mean eccentricity of both."
        ),
        "formulas_latex": [
            r"N \le N_u = \varphi_g (f_g b h + 0.8 f_y' A_s')",
            r"\varphi_g = \frac{1}{1 + 2.5 \left[\frac{e}{b} + \sqrt{\frac{1}{2.5} \left(\frac{1}{\varphi_{0g}} - 1\right)}\right]^2}",
            r"\varphi_{0g} = \frac{1}{1 + 0.001 \beta^2}, \quad \beta = \frac{H_0}{b}",
        ],
    },
    "mechanical/J-3307": {
        "group": "masonry-reinforced",
        "slug": "j-3307-block-wall-bar-anchorage",
        "featured_case": "J-3307-V1",
        "guidance": (
            "The vertical bars are usually set after the wall stands, one storey high, so every storey "
            "needs a lap at its foot. Leave clean-out openings there. Thin bars save lap length and "
            "steel."
        ),
        "formulas_latex": [
            r"\text{cavity: } l_a = 30 d \text{ (HRB335)}, \; 35 d \text{ (HRB400)} \ge 300 \text{ mm}",
            r"l_l = 1.1 l_a \text{, close } 1.2 l_a; \quad l_{lc} = 0.7 l_a \ge 300 \text{ mm}",
            r"\text{bond beam: } l_a = 30 d, \; l_l = 35 d, \; l_h \ge 15 d,\, 200 \text{ mm}",
            r"\text{bed joint: } l_a = 50 d, \; l_l = 55 d, \; l_h \ge 20 d,\, 250 \text{ mm}",
            r"\rho = \frac{n \pi d^2}{4 b s} \ge 0.1\,\%",
        ],
    },
    "mechanical/J-4010": {
        "group": "masonry-seismic",
        "slug": "j-4010-block-wall-design-shear",
        "featured_case": "J-4010-V1",
        "guidance": (
            "The increase makes the wall yield in bending before it fails in shear. When the limit "
            "governs, use a longer or thicker wall, or a stronger block and grout; a short wall is "
            "punished twice, by the ratio and by its area."
        ),
        "formulas_latex": [
            r"V_w = \eta_v V, \quad \eta_v = 1.6,\, 1.4,\, 1.2,\, 1.0 \text{ (classes 1 to 4, bottom zone)}",
            r"\lambda > 2: \; V_w \le V_m = \frac{0.2 f_g b h_0}{\gamma_{RE}}",
            r"\lambda \le 2: \; V_w \le V_m = \frac{0.15 f_g b h_0}{\gamma_{RE}}",
            r"\lambda = \frac{M}{V h_0}, \quad h_0 = h - a_s",
        ],
    },
    "mechanical/J-4011": {
        "group": "masonry-seismic",
        "slug": "j-4011-block-wall-seismic-shear",
        "featured_case": "J-4011-V1",
        "guidance": (
            "The capacity is the static one times 0.8, over γ_RE. A wall that the earthquake lifts loses "
            "more strength than the same force adds in compression, so check both directions."
        ),
        "formulas_latex": [
            r"\begin{aligned} \text{compression: } V_w \le V_u = \frac{1}{\gamma_{RE}} \Big[ & \frac{0.48 f_{vg} b h_0 + 0.10 N_c r_w}{\lambda - 0.5} \\ & + 0.72 f_{yh} \frac{A_{sh}}{s} h_0 \Big] \end{aligned}",
            r"\text{tension: } -0.17 N r_w \text{ instead of } 0.10 N_c r_w \text{, bracket} \ge 0",
            r"\lambda = \frac{M}{V_w h_0}, \; 1.5 \le \lambda \le 2.2; \quad N_c \le 0.2 f_g b h",
            r"f_{vg} = 0.2 f_g^{0.55}",
        ],
    },
    "mechanical/J-4013": {
        "group": "masonry-seismic",
        "slug": "j-4013-block-wall-seismic-steel",
        "featured_case": "J-4013-V1",
        "guidance": (
            "Cavities of common blocks stand 200 mm apart, so the vertical bars go at 200, 400 or 600 mm. "
            "Bars of 14 mm at 600 mm in a wall of 190 mm give 0.135 %, enough for classes 2 to 4 outside "
            "intensity 9."
        ),
        "formulas_latex": [
            r"\rho_h = \frac{n_h \pi d_h^2}{4 b s_h} \ge \rho_{hm}, \quad \rho_v = \frac{\pi d_v^2}{4 b s_v} \ge \rho_{vm}",
            r"\rho_{hm},\, \rho_{vm} \text{, distances and diameters: Tables 10.5.9-1 and 10.5.9-2}",
            r"\text{intensity 9: } \rho_{vm} = 0.2\,\%",
            r"\text{edge member: 3 cavities (end, corner), 4 (junction), Table 10.5.10}",
        ],
    },
    "mechanical/J-4101": {
        "group": "masonry-seismic",
        "slug": "j-4101-frame-supported-stiffness-ratio",
        "featured_case": "J-4101-V1",
        "guidance": (
            "The ratio must lie between 1 and the limit in both directions. The ratio is easy to steer "
            "with the length of the concrete walls in the ground floor: twice the length gives far more "
            "than twice the stiffness. Cut long low walls by a slot when the ratio falls below 1."
        ),
        "formulas_latex": [
            r"K_1 = K_{cf} + K_{cw} + K_b, \quad \lambda_K = \frac{K_2}{K_1}, \quad 1 \le \lambda_K \le \lambda_{max}",
            r"\text{concrete, reinforced blocks: } K = \frac{1}{\dfrac{1.2 h}{G A} + \dfrac{h^3}{6 E I}}, \quad G = 0.4 E",
            r"\text{masonry: } K = \frac{E A}{3 h} \; \left(\tfrac{h}{b} < 1\right), \; \frac{E A}{h (3 + h^2/b^2)} \; (1 \text{ to } 4), \; 0 \; (> 4)",
            r"\text{openings of } 0.1,\, 0.2,\, 0.3: \; K \times 0.98,\, 0.94,\, 0.88",
            r"\lambda_{max} = 2.5 \; (6,\, 7), \; 2.0 \; (8); \quad \text{two frame storeys: } 2.0,\, 1.5",
        ],
    },
    "mechanical/J-4102": {
        "group": "masonry-seismic",
        "slug": "j-4102-frame-supported-storey-shear",
        "featured_case": "J-4102-V1",
        "guidance": (
            "The walls and the frames together are designed for more than the storey shear, on purpose. "
            "First the walls take everything; once they crack to a fraction of their stiffness, the frame "
            "must hold as the second line of defence."
        ),
        "formulas_latex": [
            r"V_1 = \eta V, \quad \eta = 1.2 + 0.3 \frac{\lambda_K - 1}{\lambda_{max} - 1}",
            r"\text{walls: } V_{w1} = V_1 \frac{K_{w1}}{K_{cw} + K_b}",
            r"\text{frames: } V_f = V_1 \frac{K_{cf}}{K_{cf} + 0.30 K_{cw} + 0.20 K_b}, \quad V_{f1} = V_f \frac{K_{f1}}{K_{cf}}",
            r"\lambda_{max} = 2.5 \; (6,\, 7), \; 2.0 \; (8); \quad \text{two frame storeys: } 2.0,\, 1.5",
        ],
    },
    "mechanical/J-1004": {
        "group": "masonry-material",
        "slug": "j-1004-stone-masonry-strength",
        "featured_case": "J-1004-V1",
        "guidance": (
            "Rubble carries about a quarter of what squared stones of the same rock carry, because the "
            "joints are thick and uneven. A better stone helps far less than a better shape: from MU40 to "
            "MU80 the strength grows by 41 percent only."
        ),
        "formulas_latex": [
            r"f = \gamma_a k_s f_t \frac{1.6}{\gamma_f}",
            r"f_k = 1.6\, k_s f_t",
            r"k_s = 1.4 \text{ fine}, \; 1.2 \text{ rough dressed}, \; 1.0 \text{ squared and rubble}, \; 0.8 \text{ dry}",
            r"\gamma_a = A + 0.7 \quad (A < 0.3\ \text{m}^2)",
        ],
    },
    "mechanical/J-1009": {
        "group": "masonry-material",
        "slug": "j-1009-aerated-concrete-masonry-strength",
        "featured_case": "J-1009-V1",
        "guidance": (
            "The mortar hardly counts for the compressive strength because the blocks are high and the "
            "joints few. The bond is weak: shear and bending strength are a third of those of brickwork, "
            "so ties to the frame matter more than the strength of the blocks."
        ),
        "formulas_latex": [
            r"f = C_z f_t",
            r"C_z = 0.01 \frac{H_1^2}{L_1} \le 1 \quad (H_1 < 250\ \text{mm})",
        ],
    },
    "mechanical/J-1406": {
        "group": "masonry-buildings",
        "slug": "j-1406-aerated-concrete-wall-slenderness",
        "featured_case": "J-1406-V1",
        "guidance": (
            "A free top doubles the effective height, so the fittings below the beam decide whether an "
            "infill wall passes. Columns in the wall at most as far apart as the wall is high bring H_0 "
            "down to 0.6 of their distance."
        ),
        "formulas_latex": [
            r"\beta = \frac{H_0}{h} \le \beta_{lim} = \mu_1 \mu_2 [\beta], \quad [\beta] = 24, \text{ or } 26 \text{ with thin joints}",
            r"\mu_1 = 1.3 \text{ for self-bearing walls}",
            r"\mu_2 = 1 - 0.4 \frac{b_s}{S} \ge 0.7",
            r"\text{held: } H_0 = 0.6 S \;(S \le H), \quad 0.4 S + 0.2 H \;(H < S \le 2H), \quad H \;(S > 2H)",
            r"\text{free: } H_0 = 2H",
        ],
    },
    "mechanical/J-1408": {
        "group": "masonry-buildings",
        "slug": "j-1408-masonry-expansion-joint-spacing",
        "featured_case": "J-1408-V1",
        "guidance": (
            "The table follows the roof, not the wall: a cast concrete roof without insulation moves most "
            "and halves the distance against a light roof. Blocks shrink twice as much as fired bricks, "
            "hence the factor 0.8."
        ),
        "formulas_latex": [
            r"L_{max} = k L_t, \quad k = 1.0,\ 0.8 \text{ or } 1.3",
            r"n = \left\lceil \frac{L}{L_{max}} \right\rceil - 1, \quad L_1 = \frac{L}{n + 1}",
            r"s_T = \alpha\, \Delta T\, L_1, \quad s_s = \varepsilon_s L_1",
        ],
    },
    "mechanical/J-2307": {
        "group": "masonry-buildings",
        "slug": "j-2307-infill-wall-frame-ties",
        "featured_case": "J-2307-V1",
        "guidance": (
            "In earthquake zones the code prefers walls apart from the frame, because a stiff infill "
            "pushes against the columns and can break them near the joints. Then only clips and small "
            "columns keep the wall upright, so their number matters."
        ),
        "formulas_latex": [
            r"\text{joined: rows at } 500\ \text{mm}, \; n_1 = 2, \text{ or } 3 \text{ for } t > 240\ \text{mm}, \; l_t \ge 700\ \text{mm}",
            r"\text{apart: } s_c = \min(20 t,\ 4000\ \text{mm}), \quad n_c = \left\lceil \frac{L}{s_c} \right\rceil + 1",
            r"n_b = 1 \text{ for } H > 4\ \text{m}; \text{ joined and } H > 6\ \text{m: one for each } 2\ \text{m}",
        ],
    },
    "mechanical/J-2308": {
        "group": "masonry-reinforced",
        "slug": "j-2308-reinforced-aerated-concrete-panel",
        "featured_case": "J-2308-V1",
        "guidance": (
            "Aerated concrete is so soft that the deflection often decides, not the strength. A thicker "
            "panel helps with the third power. Keep the edge tension below f_tk, because the stiffness "
            "0.85·E_c·I_0 holds for a panel without cracks only."
        ),
        "formulas_latex": [
            r"f_c b x = f_y A_s, \quad x \le 0.5 h_0",
            r"M_u = 0.75 f_c b x \left(h_0 - \frac{x}{2}\right)",
            r"V_u = 0.45 f_t b h_0",
            r"B_s = 0.85 E_c I_0, \quad B = \frac{M_k}{M_q (\theta - 1) + M_k} B_s, \quad \theta = 2",
            r"f_d = \frac{5 M_k l_0^2}{48 B} \le \frac{l_0}{200}",
        ],
    },
    "mechanical/J-4502": {
        "group": "masonry-appraisal",
        "slug": "j-4502-brick-building-seismic-index",
        "featured_case": "J-4502-V1",
        "guidance": (
            "The index compares the wall area that is there with the area that the standard asks for. The "
            "ground floor is usually lowest in the long direction, where windows cut the walls. Defects "
            "multiply: two factors of 0.9 and 0.8 need 39 percent more wall."
        ),
        "formulas_latex": [
            r"\beta = \frac{A_i}{A_b \xi_0 \lambda}, \quad \beta_c = \psi_1 \psi_2 \beta \ge 1",
            r"\xi_0 = \frac{0.16 \lambda_0 g_E}{f_{vk} \sqrt{1 + \sigma_0 / f_{vm}}} \cdot \frac{(n + i)(n - i + 1)}{n + 1}",
            r"\beta_{cij} = \psi_1 \psi_2 \frac{A_{ij}}{A_{bij} \xi_0 \lambda}",
            r"A_{bij} = r_K A_b \text{ rigid}, \; A_{b0} \text{ flexible, mean of both for medium}",
        ],
    },
    "mechanical/J-4503": {
        "group": "masonry-strengthening",
        "slug": "j-4503-strengthened-seismic-capacity-index",
        "featured_case": "J-4503-V1",
        "guidance": (
            "Bring all storeys above 1.0 without one of them standing out. A strong storey on a weak one "
            "only moves the damage. The notes give gains of 1.1 to 3.1 for faces, 1.8 to 2.5 for concrete "
            "walls and 1.1 to 1.3 for added columns."
        ),
        "formulas_latex": [
            r"\beta_s = \eta \psi_1 \psi_2 \beta_0 \ge 1",
            r"\eta_{req} = \frac{1}{\psi_1 \psi_2 \beta_0}",
        ],
    },
    "mechanical/J-4504": {
        "group": "masonry-appraisal",
        "slug": "j-4504-masonry-member-safety-grade",
        "featured_case": "J-4504-V1",
        "guidance": (
            "Any crack from load leads to grade c or worse, even when the calculation looks fine, because "
            "masonry fails without much warning. Cracks from settlement or temperature count only when "
            "they are wide."
        ),
        "formulas_latex": [
            r"r = \frac{R}{\gamma_0 S}",
            r"\begin{aligned} &a: r \ge 1.00, \quad b: r \ge 0.95 \text{ (main) or } 0.90, \\ &c: r \ge 0.90 \text{ (main) or } 0.85, \quad d: \text{below} \end{aligned}",
            r"\begin{aligned} &c \text{ or } d: r_\beta > 1.1, \; \text{cracks from load}, \\ &w > 5\ \text{mm (wall)}, \; w > 1.5\ \text{mm (column)} \end{aligned}",
        ],
    },
    "mechanical/J-4506": {
        "group": "masonry-appraisal",
        "slug": "j-4506-masonry-strength-axial-jack",
        "featured_case": "J-4506-V1",
        "guidance": (
            "The masonry between the slots is held at its sides and carries 25 percent more than a free "
            "test piece, and more again under a loaded wall. Without this correction the wall looks too "
            "strong."
        ),
        "formulas_latex": [
            r"f_u = \frac{N_u}{A}",
            r"\xi = 1.25 + 0.60 \sigma_0 \quad (\sigma_0 \text{ in MPa})",
            r"f = \frac{f_u}{\xi}, \quad f_m = \frac{1}{n_1} \sum f",
            r"E = 0.85 E_u",
        ],
    },
    "mechanical/J-4507": {
        "group": "masonry-appraisal",
        "slug": "j-4507-masonry-shear-site-test",
        "featured_case": "J-4507-V1",
        "guidance": (
            "Two joints share the load and the upright joint behind the brick helps, so the factor is "
            "0.32 and not 0.5. If the wall above is left on the brick, a small error of its stress moves "
            "the result a lot; cutting the joint above free is safer."
        ),
        "formulas_latex": [
            r"\text{single: } f_v = \frac{N_v}{A_v}",
            r"\text{double, solid: } f_v = \frac{0.32 N_v}{A_v} - 0.70 \sigma_0",
            r"\text{double, perforated: } f_v = \frac{0.29 N_v}{A_v} - 0.70 \sigma_0",
        ],
    },
    "mechanical/J-4510": {
        "group": "masonry-appraisal",
        "slug": "j-4510-mortar-strength-rebound-hammer",
        "featured_case": "J-4510-V1",
        "guidance": (
            "Carbonation makes the surface harder than the core, so the same rebound number means a "
            "weaker mortar when the depth is larger. Measure the depth at each position; guessing it can "
            "change the result by a third."
        ),
        "formulas_latex": [
            r"f = 13.97 \times 10^{-5} R^{3.57} \quad (d \le 1.0\ \text{mm})",
            r"f = 4.85 \times 10^{-4} R^{3.04} \quad (1.0 < d < 3.0\ \text{mm})",
            r"f = 6.34 \times 10^{-5} R^{3.60} \quad (d \ge 3.0\ \text{mm})",
            r"f_2 = \frac{1}{n_1} \sum f",
        ],
    },
    "mechanical/J-4512": {
        "group": "masonry-appraisal",
        "slug": "j-4512-masonry-test-data-evaluation",
        "featured_case": "J-4512-V1",
        "guidance": (
            "More zones pay off twice: the factor k falls, and from six zones on one weak zone no longer "
            "decides alone. A coefficient of variation above 0.2 usually means that two kinds of masonry "
            "were put together."
        ),
        "formulas_latex": [
            r"\delta = \frac{s}{f_m}",
            r"\text{masonry: } f_k = f_m - k s \; (n \ge 6), \; \text{else the lowest zone}",
            r"\text{mortar: new } \min(0.91 f_m,\ 1.18 f_{min}), \; \text{old } \min(f_m,\ 1.33 f_{min}), \; n < 6: f_{min}",
            r"G = \frac{\max |f_i - f_m|}{s}",
            r"G_p = \frac{n - 1}{\sqrt{n}} \sqrt{\frac{t^2}{n - 2 + t^2}}, \quad t = t_{n-2}\!\left(\frac{p}{n}\right) \text{ or } t_{n-2}\!\left(\frac{p}{2n}\right)",
        ],
    },
    "mechanical/J-1110": {
        "group": "masonry-india",
        "slug": "j-1110-confined-masonry-properties-india",
        "featured_case": "J-1110-V1",
        "guidance": (
            "Prism tests usually give more than the tables. The moduli follow the strength, so a wall "
            "that tests stronger also draws more of the earthquake load."
        ),
        "formulas_latex": [
            r"f_m = 4 f_b",
            r"E_m = 550 f_m \text{ (clay)}, \quad 850 f_m \text{ (concrete)}",
            r"G_m = 0.2 E_m",
        ],
    },
    "mechanical/J-1201": {
        "group": "masonry-material",
        "slug": "j-1201-cement-lime-mortar-mix",
        "featured_case": "J-1201-V1",
        "guidance": (
            "The lime makes the mortar easy to spread and holds its water; the cement makes the strength. "
            "The class of the site only moves the target strength by 5 percent, but a wrong cement "
            "strength moves the cement directly."
        ),
        "formulas_latex": [
            r"f_{m0} = k f_2, \quad k = 1.15 \text{ good}, \; 1.20 \text{ ordinary}, \; 1.25 \text{ poor}",
            r"Q_c = \frac{1000 \, (f_{m0} + 15.09)}{3.03 f_{ce}}",
            r"Q_D = Q_A - Q_c",
            r"\delta = \frac{\rho_c}{\rho_t} \quad \text{when they differ by more than 2 percent}",
        ],
    },
    "mechanical/J-1202": {
        "group": "masonry-material",
        "slug": "j-1202-cement-mortar-mix",
        "featured_case": "J-1202-V1",
        "guidance": (
            "Start in the middle of the range and let the trial decide. The table already includes the "
            "margin of the code, so the trial strength is a target for the test cubes and not a reason to "
            "add cement."
        ),
        "formulas_latex": [
            r"f_{m0} = k f_2, \quad k = 1.15 \text{ good}, \; 1.20 \text{ ordinary}, \; 1.25 \text{ poor}",
            r"Q_b = Q_1 + p \, (Q_2 - Q_1)",
            r"m_f = r_f Q_b V_m, \quad m_c = (1 - r_f) \, Q_b V_m",
        ],
    },
    "mechanical/J-1310": {
        "group": "masonry-india",
        "slug": "j-1310-floor-load-eccentricity-india",
        "featured_case": "J-1310-V1",
        "guidance": (
            "Carry the ratio on to mechanical/J-2501. The load from above pulls the resultant back to the "
            "middle, so the top storey, with little load from above, is often the one that decides."
        ),
        "formulas_latex": [
            r"e = \frac{\left|\sum W_i e_i\right|}{W_0 + \sum W_i}",
            r"e_1 = \frac{t}{2} - \frac{b_1}{2} \quad \left(+\frac{b_1}{6} \text{ for spans above } 30t\right)",
            r"e_1 = \frac{t}{12} \text{ with cover bricks}, \; \frac{t}{6} \text{ timber}, \; \frac{t}{3} \text{ timber above } 30t",
            r"e_1 = \frac{t}{2} + \frac{b_1}{2} \text{ on a corbel}",
        ],
    },
    "mechanical/J-1407": {
        "group": "masonry-india",
        "slug": "j-1407-stiffening-cross-walls-india",
        "featured_case": "J-1407-V1",
        "guidance": (
            "These rules replace a calculation of the stability under wind. A building that fails one of "
            "them is not unsafe by itself, but its cross walls must then be designed as shear walls with "
            "mechanical/J-2505."
        ),
        "formulas_latex": [
            r"H/B \le 2",
            r"u = \max\left(\frac{S}{S_{max}}, \frac{t_{min}}{t_s}, \frac{h_s}{h_{max}}, \frac{H}{2B}, \frac{l_{min}}{l_s}\right)",
            r"l_{min} = h_o/5",
        ],
    },
    "mechanical/J-2204": {
        "group": "masonry-buildings",
        "slug": "j-2204-boundary-wall-parapet-wind",
        "featured_case": "J-2204-V1",
        "guidance": (
            "Parapets on tall buildings feel far more wind than walls at street level. With a wall that "
            "needs the bond of its mortar, one crack at the foot is enough, so put concrete posts and a "
            "coping beam into every parapet that people walk below."
        ),
        "formulas_latex": [
            r"\omega = \gamma_1 \gamma_Q \omega_k",
            r"M = \frac{\omega H^2}{2} \le f_{tm1} \frac{h^2}{6}",
            r"V = \omega H \le \frac{2}{3} f_v h",
            r"n_o = \frac{\gamma_m H h^2}{2M}",
        ],
    },
    "mechanical/J-2301": {
        "group": "masonry-buildings",
        "slug": "j-2301-infill-wall-wind",
        "featured_case": "J-2301-V1",
        "guidance": (
            "Walls that are longer than high span upright and use only the weak bond across the bed "
            "joints. A post in the middle, or a concrete band at half height, helps more than a better "
            "mortar."
        ),
        "formulas_latex": [
            r"\omega = \gamma_1 \gamma_Q \omega_k",
            r"M_y \le f_{tm1} \frac{h^2}{6}, \quad M_x \le f_{tm2} \frac{h^2}{6}",
            r"M_x, \, M_y \text{ from } \nabla^4 w = \frac{\omega}{D} \text{ with four hinged edges}",
        ],
    },
    "mechanical/J-2302": {
        "group": "masonry-buildings",
        "slug": "j-2302-infill-parapet-earthquake",
        "featured_case": "J-2302-V1",
        "guidance": (
            "A parapet on the roof gets four times the force of an infill wall on the ground floor: twice "
            "for its height and twice for standing free. This is why parapets fall first."
        ),
        "formulas_latex": [
            r"g_{Ek} = \zeta_1 \zeta_2 \alpha_{max} g_k, \quad \zeta_2 = 1 + r_z",
            r"g_{Eh} = \gamma_{Eh} g_{Ek}",
            r"M \le \frac{f_{tm} h^2}{6 \gamma_{RE}}, \quad \gamma_{RE} = 0.75",
            r"M_y = \frac{g_{Eh} H^2}{2} \text{ for a cantilever}",
        ],
    },
    "mechanical/J-2504": {
        "group": "masonry-india",
        "slug": "j-2504-panel-wall-moment-india",
        "featured_case": "J-2504-V1",
        "guidance": (
            "A panel that is held at its sides uses the bond along the joints, which carries twice the "
            "tension. Half-brick walls rarely pass at spans above 2 to 3 m in strong wind."
        ),
        "formulas_latex": [
            r"P = p L H",
            r"M H = \frac{P L}{n} \text{ sideways}, \quad M L = \frac{P H}{8} \text{ upright}",
            r"f_t = \frac{6M}{t^2}",
        ],
    },
    "mechanical/J-2505": {
        "group": "masonry-india",
        "slug": "j-2505-shear-wall-stresses-india",
        "featured_case": "J-2505-V1",
        "guidance": (
            "Dead load helps a shear wall twice: it presses the tension away and raises the permissible "
            "shear. Check the wall with the least load as well as the one with the most."
        ),
        "formulas_latex": [
            r"f = f_a \pm \frac{M y}{I_w}",
            r"\tau_{max} = \frac{1.5 V}{t \, (L_w - l_o)}",
            r"F_v = 0.1 + \frac{f_d}{6} \le 0.5\ \text{MPa}",
            r"b_f = t + \min\left(12 t_f, \frac{H}{6}, b_a\right) \quad \text{or} \quad t + \min\left(6 t_f, \frac{H}{16}, b_a\right) \text{ at corners}",
        ],
    },
    "mechanical/J-3103": {
        "group": "masonry-india",
        "slug": "j-3103-lintel-load-triangle-india",
        "featured_case": "J-3103-V1",
        "guidance": (
            "A floor just above the lintel matters more than all the masonry. A small pier beside the "
            "opening cannot take the thrust of the arch, and the load can then be many times the load of "
            "the triangle."
        ),
        "formulas_latex": [
            r"W_m = \frac{\sqrt{3}}{4} L^2 t \gamma_m \text{ under an arch}, \quad L h_m t \gamma_m \text{ without}",
            r"W_f = w_f L \left(1 - \frac{h_f}{0.866 L}\right) \text{ under an arch}",
            r"M = \frac{W_m L}{6} \text{ for the triangle}, \quad \frac{W_m L}{8} \text{ for the full height}",
            r"b_{min} = \max(90\ \text{mm}, \; L/10)",
        ],
    },
    "mechanical/J-3501": {
        "group": "masonry-india",
        "slug": "j-3501-confined-wall-compression-india",
        "featured_case": "J-3501-V1",
        "guidance": (
            "The tie-columns carry several times the stress of the masonry, yet the factor for "
            "slenderness reduces their part as well. Count only bars that are held by closed ties."
        ),
        "formulas_latex": [
            r"P_0 = (0.25 f_m A_m + f_{cc} A_c + 0.65 A_s f_{st}) \, k_s",
            r"F_a = 0.25 f_m k_s",
            r"f_1 \le F_a, \quad f_1 + f_2 \le 1.25 F_a",
        ],
    },
    "mechanical/J-3506": {
        "group": "masonry-india",
        "slug": "j-3506-tie-column-reinforcement-india",
        "featured_case": "J-3506-V1",
        "guidance": (
            "Four bars of 10 mm satisfy a column of 200 by 200 mm up to two storeys. From three storeys "
            "on, use 12 mm. The ties at the column ends hold the column when the diagonal crack of the "
            "wall reaches it."
        ),
        "formulas_latex": [
            r"A_{smin} = 0.008 h t, \quad 0.006 h t \text{ up to two storeys}",
            r"A_{tmin} = 0.00125 s h",
            r"s_{max} = \min(200\ \text{mm}, \; 1.5 t)",
            r"s_e = s/2 \text{ over } l_e = \max\left(2h, \; 2t, \; \frac{h_o}{6}\right)",
        ],
    },
    "mechanical/J-3507": {
        "group": "masonry-india",
        "slug": "j-3507-wall-index-india",
        "featured_case": "J-3507-V1",
        "guidance": (
            "Do this check on the first sketch. The direction along the street, with its shop fronts and "
            "windows, is nearly always the one that lacks walls."
        ),
        "formulas_latex": [
            r"W_x = \frac{A_x}{A_p}, \quad W_y = \frac{A_y}{A_p}",
            r"W_{req} = n W_f",
            r"W_f = 1.1\% \text{ in zone III}, \; 1.6\% \text{ in IV}, \; 2.4\% \text{ in V}",
            r"W_f = \frac{1.5 A_h w \gamma_m}{v_m}, \quad A_h = \frac{Z I S_g}{2R}, \quad \gamma_m = 2",
        ],
    },
    "mechanical/J-3701": {
        "group": "masonry-arches",
        "slug": "j-3701-masonry-arch-thrust-line",
        "featured_case": "J-3701-V1",
        "guidance": (
            "A semicircle needs a ring of at least 10.7 percent of its radius for its own weight; a flat "
            "segment needs far less, but pushes harder on its abutments. A geometric safety of 2 to 3 is "
            "usual. An even load on the plan helps a semicircle, because it is heavier at the crown."
        ),
        "formulas_latex": [
            r"R = \frac{L^2/4 + f^2}{2f}",
            r"\rho(\theta) = \frac{H \rho_0 + S(\theta)}{H \cos\theta + V(\theta) \sin\theta}",
            r"R - \frac{t}{2} \le \rho(\theta) \le R + \frac{t}{2}, \quad 0 \le \theta \le \alpha",
            r"n_t = t/t_{min}",
        ],
    },
    "mechanical/J-3702": {
        "group": "masonry-arches",
        "slug": "j-3702-arch-lintel-thrust",
        "featured_case": "J-3702-V1",
        "guidance": (
            "A flat arch pushes several times its load sideways because its thrust line rises only a "
            "third of its depth. Even 100 mm of rise halves the thrust. The last pier at the corner of a "
            "building is where such arches fail."
        ),
        "formulas_latex": [
            r"z = r + \frac{d}{3}",
            r"H = \frac{q l^2}{8z}, \quad V = \frac{q l}{2}",
            r"\sigma_c = \frac{2H}{b d}",
            r"e = \frac{H h_p}{G + V}, \quad n_o = \frac{B}{2e}",
            r"n_s = \frac{\mu (G + V)}{H}",
        ],
    },
    "mechanical/J-3704": {
        "group": "masonry-arches",
        "slug": "j-3704-hinged-parabolic-arch",
        "featured_case": "J-3704-V1",
        "guidance": (
            "Under an even load over the whole span both arches are free of bending. The load on one half "
            "usually governs the moment and the full load governs the thrust, so run both."
        ),
        "formulas_latex": [
            r"y = \frac{4 f x (L - x)}{L^2}, \quad M = M_0 - H y",
            r"H = \frac{M_0(L/2)}{f} \quad \text{(three hinges)}",
            r"H = \frac{5}{8} \frac{P L}{f} (k - 2k^3 + k^4), \quad k = \frac{a_P}{L} \quad \text{(two hinges)}",
            r"H = \frac{5}{8} \frac{q L^2}{f} \left(\frac{\kappa^2}{2} - \frac{\kappa^4}{2} + \frac{\kappa^5}{5}\right), \quad \kappa = \frac{c}{L} \quad \text{(two hinges)}",
            r"N = H\cos\varphi + Q_0 \sin\varphi, \quad Q = Q_0\cos\varphi - H\sin\varphi",
        ],
    },
    "mechanical/J-4201": {
        "group": "masonry-eurocode",
        "slug": "j-4201-seismic-masonry-wall-rules",
        "featured_case": "J-4201-V1",
        "guidance": (
            "Short piers between windows are what usually fails here: a pier beside a door of 2.1 m needs "
            "0.84 m in plain masonry. Leave such piers out of the lateral system instead of making them "
            "thicker."
        ),
        "formulas_latex": [
            r"u = \max\left(\frac{t_{min}}{t_{ef}}, \frac{\lambda}{\lambda_{max}}, \frac{r_{min}}{r_l}\right)",
            r"\lambda = \frac{h_{ef}}{t_{ef}}, \quad r_l = \frac{l}{h}",
            r"q = 1.5 \text{ plain}, \; 2.0 \text{ confined}, \; 2.5 \text{ reinforced}; \quad 0.8q \ge 1.5 \text{ when irregular}",
        ],
    },
    "mechanical/J-4202": {
        "group": "masonry-eurocode",
        "slug": "j-4202-simple-seismic-masonry-building",
        "featured_case": "J-4202-V1",
        "guidance": (
            "The long walls pay twice: they add area and raise the factor k, which can move the building "
            "one column to the left in the table. The street side with its windows is usually the weak "
            "direction."
        ),
        "formulas_latex": [
            r"A_{min} = p_{min} A_f, \quad p_{min} \text{ from Table 9.3 for } n \text{ and } a_g S / k",
            r"k = 1 + \frac{l_{av} - 2}{4} \le 2",
            r"u = \max\left(\frac{A_{min}}{A_x}, \frac{A_{min}}{A_y}, \frac{0.25}{r_p}, \frac{r_r}{0.15}\right)",
        ],
    },
    "mechanical/J-4203": {
        "group": "masonry-india",
        "slug": "j-4203-seismic-bands-openings-india",
        "featured_case": "J-4203-V1",
        "guidance": (
            "The band at lintel level does most of the work: it ties the walls together and spans "
            "sideways between cross walls. Shorter walls between cross walls save steel in every band."
        ),
        "formulas_latex": [
            r"r_o = \frac{b_o}{l_w} \le r_{max}",
            r"u = \max\left(\frac{r_o}{r_{max}}, \frac{b_{4min}}{b_4}, \frac{b_{5min}}{b_5}\right)",
            r"A_v = \frac{\pi d_v^2}{4} \max\left(1, \frac{t}{340}\right)",
        ],
    },
    "mechanical/J-1204": {
        "group": "masonry-india",
        "slug": "j-1204-mortar-mix-grades-india",
        "featured_case": "J-1204-V1",
        "guidance": (
            "A mortar should not be stronger than the bricks need: more cement brings cracks and little "
            "extra strength of the wall. Mixes with lime hold water better and seal the joints against "
            "rain."
        ),
        "formulas_latex": [
            r"V_s = V \frac{n_s}{n_c + n_l + n_p + n_m + n_s}",
        ],
    },
    "mechanical/J-1311": {
        "group": "masonry-eurocode",
        "slug": "j-1311-sway-second-order-eurocode",
        "featured_case": "J-1311-V1",
        "guidance": (
            "Add the force from the lean to the wind before you check the shear walls. When the check "
            "fails, one longer wall helps far more than several short ones, because the stiffness grows "
            "with the cube of the length."
        ),
        "formulas_latex": [
            r"\nu = \frac{1}{100 \sqrt{h_{tot}}}, \quad h_{tot} \text{ in m}",
            r"\alpha_n = h_{tot} \sqrt{\frac{N_{Ed}}{EI_s}}",
            r"\alpha_{lim} = 0.2 + 0.1 n \le 0.6",
            r"H_\nu = \nu N_{Ed}",
        ],
    },
    "mechanical/J-2412": {
        "group": "masonry-eurocode",
        "slug": "j-2412-chases-recesses-eurocode",
        "featured_case": "J-2412-V1",
        "guidance": (
            "Upright chases are far better than level ones: a level cut takes away part of the section "
            "over its full length and moves the load off centre. In walls up to 115 mm a level chase "
            "always needs a calculation."
        ),
        "formulas_latex": [
            r"t_r = t - t_{ch}",
            r"t_{ch} \le t_{max}, \quad b_{ch} \le b_{max}",
            r"b_{max} = \frac{t - t_{ch}}{2} \text{ (horizontal)}",
            r"b_{tot} \le 0.13 L",
        ],
    },
    "mechanical/J-2413": {
        "group": "masonry-eurocode",
        "slug": "j-2413-stability-core-eccentricity-eurocode",
        "featured_case": "J-2413-V1",
        "guidance": (
            "Check the core at its foot with the total eccentricity in the direction of the bending. When "
            "the factor is above about 1.2, a wider footing helps more than a stronger wall."
        ),
        "formulas_latex": [
            r"e_t = \xi \left(\frac{M_d}{N_{Ed}} + e_c\right)",
            r"\xi = \frac{k_r}{k_r - 0.5\, h_{tot} Q_d}",
            r"e_c = \frac{Q_d}{N_{Ed}} \cdot 4.5\, d_c \left(\frac{h_{tot}}{100\, d_c}\right)^2",
        ],
    },
    "mechanical/J-2502": {
        "group": "masonry-india",
        "slug": "j-2502-cavity-faced-wall-india",
        "featured_case": "J-2502-V1",
        "guidance": (
            "The outer leaf stiffens the inner one, but it does not share its load. For a floor that "
            "rests on the inner leaf the method with the leaf alone nearly always gives the higher load, "
            "unless the wall is very slender."
        ),
        "formulas_latex": [
            r"w_a = F_c A, \quad A = t_1 + t_2 \text{ or } t_1 \text{ alone}",
            r"t_{ef} = \tfrac{2}{3}(t_1 + t_2) \text{ (cavity)}, \quad t_{ef} = t_1 + t_2 \text{ (faced)}",
            r"F_c = f_b k_s k_a k_p \text{ for } e \le \frac{t_{ef}}{24}",
            r"F_c = \frac{1.25 f_b k_s k_a k_p}{1 + 6 e/t_{ef}} \text{ above}",
        ],
    },
    "mechanical/J-2506": {
        "group": "masonry-india",
        "slug": "j-2506-basement-wall-thickness-india",
        "featured_case": "J-2506-V1",
        "guidance": (
            "The weight of the house holds a basement wall upright. Do not fill the ground against it "
            "before the floor above and the walls on it are built."
        ),
        "formulas_latex": [
            r"400\ \text{mm}: \; h_{max} = 2.50\ \text{m for } w_d > 50\ \text{kN/m, else } 2.00\ \text{m}",
            r"300\ \text{mm}: \; h_{max} = 1.75\ \text{m for } w_d > 50\ \text{kN/m, else } 1.40\ \text{m}",
        ],
    },
    "mechanical/J-2507": {
        "group": "masonry-india",
        "slug": "j-2507-brick-corbel-india",
        "featured_case": "J-2507-V1",
        "guidance": (
            "Four times the corbel load stands for the bending that the load beside the wall brings. "
            "Header courses hold a corbel better than stretchers, since more of each brick stays in the "
            "wall."
        ),
        "formulas_latex": [
            r"a_1 = \frac{a}{n} \le \min\left(\frac{h_u}{2}, \frac{l_b}{2}\right)",
            r"a \le \frac{t}{3}",
            r"f = \frac{w + 4 w_c}{t} \le F_c",
            r"w_c \le \frac{w}{2}",
        ],
    },
    "mechanical/J-3402": {
        "group": "masonry-reinforced",
        "slug": "j-3402-reinforced-span-limits-eurocode",
        "featured_case": "J-3402-V1",
        "guidance": (
            "Start a design here: the depth from these limits is often larger than the one that the "
            "strength needs. The flange width goes into mechanical/J-3401."
        ),
        "formulas_latex": [
            r"\frac{l_{ef}}{d} \le r_{max}",
            r"l_r \le \min\left(60 b_c, \frac{250 b_c^2}{d}\right)",
            r"l_r \le \min\left(25 b_c, \frac{100 b_c^2}{d}\right) \text{ (cantilever)}",
            r"b_{ef} = \min\left(t_r + 12 t_f, l_{r1}, \frac{h}{3}\right) \text{ (T)}",
            r"b_{ef} = \min\left(t_r + 6 t_f, \frac{l_{r1}}{2}, \frac{h}{6}\right) \text{ (L)}",
        ],
    },
    "mechanical/J-3404": {
        "group": "masonry-reinforced",
        "slug": "j-3404-deep-beam-shear-eurocode",
        "featured_case": "J-3404-V1",
        "guidance": (
            "Bending governs most deep beams over openings. Shear matters for short, heavily loaded "
            "openings, and links in the joints beside the supports are the usual answer."
        ),
        "formulas_latex": [
            r"l_{ef} = 1.15\, l_{cl}",
            r"z = \min(0.7 l_{ef}, 0.4 h + 0.2 l_{ef}), \quad d = 1.3 z",
            r"V_{Rd1} = f_{vd} b d",
            r"V_{Rd2} = 0.9 d \frac{A_{sw}}{s} f_{ywd} (1 + \cot\alpha) \sin\alpha",
            r"V_{Rd} = V_{Rd1} + V_{Rd2} \le 0.25 f_d b d",
        ],
    },
    "mechanical/J-3405": {
        "group": "masonry-reinforced",
        "slug": "j-3405-bar-anchorage-lap-eurocode",
        "featured_case": "J-3405-V1",
        "guidance": (
            "Ribbed bars in infill that the units enclose have up to three times the bond of the same "
            "bars in an open joint. Stagger the laps, so that fewer than 30 % of the bars are lapped at "
            "one place."
        ),
        "formulas_latex": [
            r"f_{bod} = \frac{f_{bok}}{\gamma_M}",
            r"l_b = \frac{\varphi}{4} \frac{f_{yd}}{f_{bod}}",
            r"0.7\, l_b \text{ for a bend or hook in tension}",
            r"l_{bd} = r_A l_b \ge \max(0.3 l_b, 10 \varphi, 100\ \text{mm})",
            r"l_{lap} = l_b, \; 1.4\, l_b \text{ or } 2\, l_b",
        ],
    },
    "mechanical/J-3406": {
        "group": "masonry-reinforced",
        "slug": "j-3406-prestressed-masonry-bending-eurocode",
        "featured_case": "J-3406-V1",
        "guidance": (
            "Keep the moment in use below the decompression moment, so that the wall stays closed. The "
            "moment at failure is then rarely the problem."
        ),
        "formulas_latex": [
            r"f_d b x = A_p \sigma_u + N_{Ed}",
            r"M_{Rd} = A_p \sigma_u \left(d - \frac{h}{2}\right) + f_d b x \frac{h - x}{2}",
            r"\sigma_u = \sigma_p + E_p \varepsilon_{mu} \frac{d - x}{x} \le f_{pd} \text{ (bonded)}",
            r"\sigma_u = \sigma_p \text{ (unbonded)}",
            r"M_0 = (P + N_{Ed}) \frac{h}{6} + P \left(d - \frac{h}{2}\right)",
        ],
    },
    "mechanical/J-3707": {
        "group": "masonry-india",
        "slug": "j-3707-brick-panel-floor-india",
        "featured_case": "J-3707-V1",
        "guidance": (
            "Stage II often governs the panel, because the wet concrete adds weight but no strength. Do "
            "not take the props away before the concrete has reached its strength."
        ),
        "formulas_latex": [
            r"m_1 = 1.5 g_p \frac{l_p^2}{8}",
            r"m_2 = (g_p + g_c + q_a) \frac{l_p^2}{8}, \quad q_a = \frac{q}{2}",
            r"m_3 = (g_p + g_c + g_f + q) \frac{l_p^2}{8}",
            r"M_1 = 1.5 g_j \frac{L^2}{8}",
            r"M_2 = \left(g_j + s (g_p + g_c + q_a)\right) \frac{(L/3)^2}{8}",
            r"M_3 = \left(g_j + s (g_p + g_c + g_f + q)\right) \frac{L^2}{8}",
        ],
    },
    "mechanical/J-4204": {
        "group": "masonry-india",
        "slug": "j-4204-low-strength-masonry-india",
        "featured_case": "J-4204-V1",
        "guidance": (
            "Bands at lintel and roof level help such a building more than anything else, because they "
            "tie the walls together. Cement mortar 1:6 instead of mud often allows one more storey in "
            "stone."
        ),
        "formulas_latex": [
            r"\frac{b_o}{l} \le r_{max}",
            r"t \ge \max\left(\frac{l}{16}, l_u \text{ or } 1.5\, l_u\right) \text{ (brick)}",
            r"t \le 450\ \text{mm}, \; l \le 5\ \text{m (stone)}",
            r"A_v = \frac{\pi d_v^2}{4} \max\left(1, \frac{t}{350\ \text{mm}}\right)",
        ],
    },
    "mechanical/J-4205": {
        "group": "masonry-india",
        "slug": "j-4205-earthen-house-limits-india",
        "featured_case": "J-4205-V1",
        "guidance": (
            "A small, square plan with short walls and few openings is the best protection. Buttresses at "
            "the corners and at mid-length let a wall be longer."
        ),
        "formulas_latex": [
            r"L \le \min\left(10 t, \frac{64 t^2}{h}\right)",
            r"h \le 8 t",
            r"\frac{b_o}{L} \le r_{max}",
            r"b_f = t, \; 1.5 t \text{ or } 2 t",
        ],
    },
    "mechanical/J-4206": {
        "group": "masonry-india",
        "slug": "j-4206-seismic-separation-gap-india",
        "featured_case": "J-4206-V1",
        "guidance": (
            "Keep the gap clean while you build: mortar and boards left in it carry the blow from one "
            "house to the other. A gap also splits an L-shaped house into simple parts."
        ),
        "formulas_latex": [
            r"s_1 = k \frac{A_h}{0.12}, \quad k = 15, 20 \text{ or } 30\ \text{mm}",
            r"s_{min} = \max(n s_1, 25\ \text{mm}, D_1 + D_2)",
        ],
    },
    "mechanical/J-4302": {
        "group": "masonry-eurocode",
        "slug": "j-4302-masonry-fire-residual-section",
        "featured_case": "J-4302-V1",
        "guidance": (
            "Bowing towards the fire governs tall thin walls, because it grows with the square of the "
            "height. A thicker wall helps twice: more section stays cold, and it bows less."
        ),
        "formulas_latex": [
            r"N_{Rd} = \Phi f_{d1} (A_1 + c A_2)",
            r"e_\theta = \frac{h_{ef}^2 \alpha_t (\theta_2 - 20)}{8 t_{Fr}} \le \frac{h_{ef}}{20} \text{ (one side)}",
            r"e_{mk} = e_l + \frac{h_{ef}}{450} + e_\theta \ge 0.05 t_{Fr}",
            r"\Phi = \left(1 - \frac{2 e_{mk}}{t_{Fr}}\right) e^{-u^2/2}",
            r"u = \frac{h_{ef}/(t_{Fr} \sqrt{K_E}) - 0.063}{0.73 - 1.17 e_{mk}/t_{Fr}}",
        ],
    },
    "mechanical/J-4413": {
        "group": "masonry-india",
        "slug": "j-4413-seismic-belts-retrofit-india",
        "featured_case": "J-4413-V1",
        "guidance": (
            "Fix the mesh to the raked wall with nails or through ties and cover it with cement mortar "
            "1:3. Start with the belt above the lintels: it does most of the work."
        ),
        "formulas_latex": [
            r"A_b = n_w \frac{\pi d_w^2}{4}",
        ],
    },
    "mechanical/J-1008": {
        "group": "masonry-material",
        "slug": "j-1008-stone-cube-strength-conversion",
        "featured_case": "J-1008-V1",
        "guidance": (
            "Large cubes hold more flaws and break at a lower stress, so their result is raised; small "
            "cubes are lowered. The grade is the mean strength in MPa, rounded down to the next grade of "
            "the code."
        ),
        "formulas_latex": [
            r"f_{70} = k_s f_c",
            r"f_c = \frac{1}{n} \sum \frac{F}{a^2}",
        ],
    },
    "mechanical/J-1010": {
        "group": "masonry-material",
        "slug": "j-1010-module-masonry-strength",
        "featured_case": "J-1010-V1",
        "guidance": (
            "The concrete in the holes does most of the work: from C20 to C30 the wall gains about 40 %, "
            "while a stronger module adds little. Use the value without γ_a for local bearing and for the "
            "modulus."
        ),
        "formulas_latex": [
            r"f_g = \frac{f_{gk}}{1.5}, \quad f_v = \frac{f_{vk}}{1.6}, \quad f_{tm} = \frac{f_{tmk}}{1.7}, \quad f_t = 0.9 f_{tm}",
            r"f_{vg} = 0.25 f_g^{0.55}",
            r"E = 1900 f_g, \quad G = 760 f_g",
        ],
    },
    "mechanical/J-2008": {
        "group": "masonry-strength-checks",
        "slug": "j-2008-module-wall-compression",
        "featured_case": "J-2008-V1",
        "guidance": (
            "A channel wall is loaded by soil from the side and by the cover from above. Check the state "
            "with the most soil and the least cover too: the smaller the axial force, the larger its "
            "eccentricity."
        ),
        "formulas_latex": [
            r"N \le \varphi f_g A",
            r"\begin{aligned} \varphi &= \frac{1}{1 + 12 \left[\frac{e}{h} + \sqrt{\frac{1}{12}\left(\frac{1}{\varphi_0} - 1\right)}\right]^2 \left[1 + 6 \frac{e}{h}\left(\frac{e}{h} - 0.2\right)\right]} \\ \varphi_0 &= \frac{1}{1 + 0.0015 \beta^2} \end{aligned}",
            r"\beta \le 3: \; \varphi = \frac{1}{1 + 12 (e/h)^2}",
            r"0.7 y < e \le 0.95 y: \; N \le \frac{f_{tm} A}{6 e/h - 1}",
        ],
    },
    "mechanical/J-2106": {
        "group": "masonry-strength-checks",
        "slug": "j-2106-beam-pad-aac-wall",
        "featured_case": "J-2106-V1",
        "guidance": (
            "Aerated concrete is weak, so a beam should never sit on it without a pad. If the pad gets "
            "too long, use a tie column or a ring beam below the beam instead."
        ),
        "formulas_latex": [
            r"N_0 + N_l \le \varphi f A_l, \quad A_l = a_b b_b",
            r"\varphi = \frac{1}{1 + 12 (e/a_b)^2}, \quad e = \frac{N_l (a_b/2 - d_l)}{N_0 + N_l}",
        ],
    },
    "mechanical/J-2107": {
        "group": "masonry-strength-checks",
        "slug": "j-2107-local-bearing-module-wall",
        "featured_case": "J-2107-V1",
        "guidance": (
            "Cover slabs of channels usually pass with room to spare. Beams with wheel loads right above "
            "them are the case to look at; a pad or a bearing beam helps more than a thicker wall."
        ),
        "formulas_latex": [
            r"\gamma = 1 + 0.35 \sqrt{\frac{A_0}{A_l} - 1}",
            r"\text{even: } N \le \gamma f_g A_l",
            r"\begin{aligned} \text{beam: } & \psi N_0 + N_l \le \eta \gamma f_g a_0 b \\ & a_0 = 14 \sqrt{h_c/f_g}, \quad \psi = 1.5 - 0.5 \frac{A_0}{A_l} \ge 0 \end{aligned}",
            r"\begin{aligned} \text{pad: } & N_0 + N_l \le \varphi \gamma_l f_g A_b \\ & a_0 = \delta_1 \sqrt{1.6 h_c/f_g}, \quad \gamma_l = 0.8 \gamma \ge 1 \end{aligned}",
            r"\begin{aligned} \text{bearing beam: } & N_0 + N_l \le 2.4 \delta_2 f_g b_b h_0 \\ & h_0 = 2 \sqrt[3]{\frac{E_b I_b}{E h}}, \quad N_0 = \tfrac{1}{2} \pi b_b h_0 \sigma_0 \end{aligned}",
        ],
    },
    "mechanical/J-2304": {
        "group": "masonry-strength-checks",
        "slug": "j-2304-parapet-slenderness-aac",
        "featured_case": "J-2304-V1",
        "guidance": (
            "At intensity 8 a parapet of 200 mm may be only 0.8 m high. Tie columns every 3 to 4 m with a "
            "ring beam on top are the usual way to go higher; then the wall spans between the columns."
        ),
        "formulas_latex": [
            r"\frac{H}{h} \le 8,\ 6,\ 4,\ 2 \quad \text{for intensity } 6,\ 7,\ 8,\ 9",
            r"M = \frac{q H^2}{2} \le f_{tm} \frac{h^2}{6}",
        ],
    },
    "mechanical/J-3012": {
        "group": "masonry-lintels",
        "slug": "j-3012-ring-beam-lintel",
        "featured_case": "J-3012-V1",
        "guidance": (
            "Get the moment of the lintel part from mechanical/J-3001 with the span of the opening. The "
            "four bars of the ring beam hold the building together; they must not be counted for the "
            "lintel."
        ),
        "formulas_latex": [
            r"b \ge \tfrac{2}{3} h \; (h \ge 240\ \text{mm}), \; \text{else } b \ge h; \quad h_b \ge 120\ \text{mm}",
            r"l_l = \max(2 h_v,\ 1\ \text{m}), \quad l_e = l_n + 2 l_l",
            r"M = f_c b x \left(h_0 - \frac{x}{2}\right), \quad A_s = \frac{f_c b x}{f_y}",
        ],
    },
    "mechanical/J-3309": {
        "group": "masonry-reinforced",
        "slug": "j-3309-reinforced-module-masonry",
        "featured_case": "J-3309-V1",
        "guidance": (
            "The bars sit 90 mm from the face of the module, so a 400 mm wall works with only 310 mm. "
            "Check shear at the foot of tank walls first: there are seldom shear bars in the bed joints."
        ),
        "formulas_latex": [
            r"\text{axial: } N \le \varphi_0 (f_g A + 0.7 f_y A_s'), \quad \varphi_0 = \frac{1}{1 + 0.001 \beta^2}",
            r"\text{bending: } f_g b x = 0.7 f_y A_s, \quad M \le f_g b x \left(h_0 - \frac{x}{2}\right)",
            r"\begin{aligned} \text{with } N\text{: } N &= f_g b x + 0.7 f_y A_s' - \sigma_s A_s \\ N e_N &= f_g b x \left(h_0 - \frac{x}{2}\right) + 0.7 f_y A_s' (h_0 - a_s) \end{aligned}",
            r"e_N = e + e_a + \frac{h}{2} - a_s, \quad e_a = \frac{\beta^2 h}{2200}(1 - 0.022 \beta)",
            r"\begin{aligned} \text{shear: } V &\le \frac{0.6 f_{vg} b h_0 + 0.12 N}{\lambda - 0.5} + 0.63 f_y \frac{A_{sh}}{s} h_0 \\ V &\le 0.25 f_g b h \end{aligned}",
        ],
    },
    "mechanical/J-3311": {
        "group": "masonry-reinforced",
        "slug": "j-3311-gypsum-panel-wall-capacity",
        "featured_case": "J-3311-V1",
        "guidance": (
            "The gypsum is only a mould that stays: all strength comes from the concrete cores, 94 mm "
            "thick in a 120 mm panel. The 0.64 already takes this into account, so enter the full "
            "thickness of the panel."
        ),
        "formulas_latex": [
            r"N \le \frac{\varphi A f_g}{\gamma_{RE}}, \quad f_g = 0.64 f_c",
            r"\varphi = \frac{1 - 2 e/b}{1 + 0.00048 \beta^2 + 0.000029 \beta^3}",
            r"V \le \frac{(0.05 - 0.02 \lambda) f_g b h + 0.12 N}{\gamma_{RE}}, \quad \lambda = \frac{M}{V h_0}",
            r"V \le 0.25 f_g b h; \; \text{earthquake: } \frac{0.20 f_g b h}{\gamma_{RE}} \; (\lambda > 2), \; \frac{0.15 f_g b h}{\gamma_{RE}} \; (\lambda \le 2)",
        ],
    },
    "mechanical/J-4007": {
        "group": "masonry-seismic",
        "slug": "j-4007-surface-reinforced-wall-shear",
        "featured_case": "J-4007-V1",
        "guidance": (
            "For walls with bars only in the bed joints use mechanical/J-4005: its equation is the same "
            "as 5.3.4 of this code. Mortar faces pay off where the bricks and the mortar of the wall are "
            "weak."
        ),
        "formulas_latex": [
            r"V \le \frac{1}{\gamma_{RE}} \left(0.5 f_{vE} A + 0.029 \zeta_N f_m A_m + 0.24 f_y A_s \frac{L}{s}\right)",
        ],
    },
    "mechanical/J-4008": {
        "group": "masonry-seismic",
        "slug": "j-4008-aac-wall-seismic-shear",
        "featured_case": "J-4008-V1",
        "guidance": (
            "Walls in the top storey carry the least vertical load and get the least help from it, but "
            "the force is small there. Check the ground floor and each storey where the blocks change."
        ),
        "formulas_latex": [
            r"V \le \frac{0.53}{\gamma_{RE}} (f_t \zeta_t + f_y \rho_s) A, \quad \gamma_{RE} = 1.0",
        ],
    },
    "mechanical/J-4012": {
        "group": "masonry-seismic",
        "slug": "j-4012-block-coupling-beam-seismic",
        "featured_case": "J-4012-V1",
        "guidance": (
            "The beam must bend before it shears: that is what the factor for the seismic grade is for. "
            "If the section is too small, a lower beam often passes, since its end moments drop faster "
            "than its strength."
        ),
        "formulas_latex": [
            r"V_b = \eta_v \frac{M_l + M_r}{l_n} + V_G",
            r"V_b \le \frac{0.15 f_g b h_0}{\gamma_{RE}}",
            r"V_b \le \frac{1}{\gamma_{RE}} \left(0.56 f_{vg} b h_0 + 0.7 f_{yv} \frac{A_{sv}}{s} h_0\right), \quad f_{vg} = 0.2 f_g^{0.55}",
        ],
    },
    "mechanical/J-4014": {
        "group": "masonry-seismic",
        "slug": "j-4014-adobe-house-limits-china",
        "featured_case": "J-4014-V1",
        "guidance": (
            "A light roof matters more than a thick wall: a heavy earth roof is what kills people in "
            "these houses. Let the purlins overlap on the inner walls and spread their load with a wooden "
            "plate."
        ),
        "formulas_latex": [
            r"\text{one storey: } H \le 2.5\ \text{m}, \; s_w \le 3.2\ \text{m}; \quad \text{lime earth: } n \le 2, \; H \le 6\ \text{m}",
            r"\text{vault: } l_n \le 2.5\ \text{m}; \quad \text{openings (6, 7): } b_o \le 1.5\ \text{m}",
        ],
    },
    "mechanical/J-4501": {
        "group": "masonry-appraisal",
        "slug": "j-4501-first-level-seismic-appraisal",
        "featured_case": "J-4501-V1",
        "guidance": (
            "The table supposes 12 kPa for each storey, a quarter of the cross walls and half of the long "
            "walls taken by openings. A building with light floors gets more, one with wide windows less."
        ),
        "formulas_latex": [
            r"L_a = L_0 k_g \frac{0.25}{\lambda_c}",
            r"B_a = B_0 k_g k_n \frac{0.50}{\lambda_l}, \quad k_n = 1,\ 1.4,\ 1.8",
            r"k_g = k_w k_r \frac{12\ \text{kPa}}{g_E}",
        ],
    },
    "mechanical/J-4508": {
        "group": "masonry-appraisal",
        "slug": "j-4508-push-out-mortar-strength",
        "featured_case": "J-4508-V1",
        "guidance": (
            "Look at the bed below each brick after the test and measure the mortar with a grid. A low "
            "force can come from a bed that is half empty, not from weak mortar; the factor for the "
            "fullness takes care of that."
        ),
        "formulas_latex": [
            r"f_2 = 0.30 \left(\frac{N_m}{\xi_3}\right)^{1.19}",
            r"\xi_3 = 0.45 B_m^2 + 0.90 B_m",
            r"N_m = \xi_2 \frac{1}{n_1} \sum N, \quad \xi_2 = 1.00 \text{ (fired)},\ 1.14 \text{ (autoclaved)}",
        ],
    },
    "mechanical/J-4509": {
        "group": "masonry-appraisal",
        "slug": "j-4509-tube-compression-slice-shear",
        "featured_case": "J-4509-V1",
        "guidance": (
            "The tube test needs about 4 kg of mortar from each zone, the slice test only a few pieces. "
            "The curves for the kinds of mortar lie far apart, so find out first which mortar it is; lime "
            "shows with acid."
        ),
        "formulas_latex": [
            r"\eta = \frac{t_1 + t_2}{t_1 + t_2 + t_3}",
            r"\text{cement: } f_2 = 34.58 \eta^{2.06}; \quad \text{extra fine sand: } f_2 = 21.36 \eta^{3.07}",
            r"\begin{aligned} \text{lime: } f_2 &= 6.10 \eta + 11.0 \eta^2 \\ \text{fly ash: } f_2 &= 2.52 - 9.40 \eta + 32.80 \eta^2 \\ \text{stone dust: } f_2 &= 2.70 - 13.90 \eta + 44.90 \eta^2 \end{aligned}",
            r"\text{slice: } \tau = 0.95 \frac{V}{A}, \quad f_2 = 7.17 k_\tau \tau_m",
        ],
    },
    "mechanical/J-4511": {
        "group": "masonry-appraisal",
        "slug": "j-4511-point-load-brick-rebound",
        "featured_case": "J-4511-V1",
        "guidance": (
            "With the strength of the bricks from the hammer and that of the mortar from one of the site "
            "tests, mechanical/J-1001 gives the strength of the masonry. Check both on a few cores or cut "
            "samples."
        ),
        "formulas_latex": [
            r"\text{mortar: } f_2 = (33.30 \xi_4 \xi_5 N - 1.10)^{1.09}",
            r"\xi_4 = \frac{1}{0.05 r + 1}, \quad \xi_5 = \frac{1}{0.03 t (0.10 t + 1) + 0.40}",
            r"\text{solid brick: } f_1 = 0.02 R^2 - 0.45 R + 1.25; \quad \text{perforated: } f_1 = 0.0017 R^{2.48}",
        ],
    },
    "mechanical/J-3705": {
        "group": "masonry-arches",
        "slug": "j-3705-masonry-dome-membrane-forces",
        "featured_case": "J-3705-V1",
        "guidance": (
            "Look at the foot first and then at the neutral angle: under its own weight a closed dome "
            "pushes in its rings down to about 51.8° from the top. Iron chains in old domes sit a little "
            "below that level."
        ),
        "formulas_latex": [
            r"N_\theta = \frac{g R (\cos\theta_0 - \cos\theta) + \frac{p R}{2} (\sin^2\theta - \sin^2\theta_0) + P \sin\theta_0}{\sin^2\theta}",
            r"N_\varphi = g R \cos\theta + p R \cos^2\theta - N_\theta",
            r"H = N_\theta \cos\theta_f, \quad T = H R \sin\theta_f \text{ at the foot}",
        ],
    },
    "mechanical/J-3706": {
        "group": "masonry-strength-checks",
        "slug": "j-3706-gravity-masonry-dam-pier",
        "featured_case": "J-3706-V1",
        "guidance": (
            "Check every level where the section changes, not only the base. Look at the empty state too: "
            "without water the weight sits near the upright face, and the stress there can be the largest "
            "of all."
        ),
        "formulas_latex": [
            r"G = \gamma_m h L \frac{b_t + b}{2}, \quad U = \frac{k_u \gamma_w h_w b L}{2}, \quad E = \frac{\gamma_w h_w^2 L}{2}",
            r"\sigma = \frac{V}{b L} \left(1 \pm \frac{6 e}{b}\right), \quad e \le \frac{b}{6}",
            r"\sigma_{toe} = \frac{2 V}{3 L \left(\frac{b}{2} - e\right)}, \quad e > \frac{b}{6}",
            r"K_s = \frac{\mu V}{H}",
        ],
    },
    "mechanical/J-4103": {
        "group": "masonry-seismic",
        "slug": "j-4103-ground-frame-brick-infill",
        "featured_case": "J-4103-V1",
        "guidance": (
            "Add the extra force and shear to those of the frame before you check the columns and their "
            "foundations. The wall works like a diagonal strut, so the joint at the top of the column "
            "needs dense stirrups."
        ),
        "formulas_latex": [
            r"N_a = \frac{V_w H_f}{l}, \quad V_a = V_w",
            r"V \le \frac{1}{\gamma_{REc}} \sum \frac{M_u + M_l}{H_0} + \frac{1}{\gamma_{REw}} f_{vE} A_{w0}",
            r"H_0 = H_n \text{ or } \tfrac{2}{3} H_n \text{ (walls at both sides)}; \quad A_{w0} = 1.25 A_w \text{ (no opening)}",
        ],
    },
    "mechanical/J-4305": {
        "group": "masonry-appraisal",
        "slug": "j-4305-brickwork-strength-after-fire",
        "featured_case": "J-4305-V1",
        "guidance": (
            "Take samples of bricks and mortar from the burnt side and from a side that stayed cold; "
            "their ratio is the best value for the shares left. Mortar that crumbles in the hand has lost "
            "its strength: enter 0 for it."
        ),
        "formulas_latex": [
            r"f_{tm} = 0.78 \sqrt{C_{t1} f_1} \left(1 + 0.07 C_{t2} f_2\right) k_2",
            r"f_t = \gamma_a f_{tm} \frac{1 - 1.645 \cdot 0.17}{1.6}; \quad \text{others: } k \sqrt{C_{t2} f_2}\, \frac{1 - 1.645 \cdot 0.20}{1.6}",
            r"N \le \varphi_t f_t A, \quad \varphi_t = \frac{1}{1 + \alpha \beta^2}",
        ],
    },
    "mechanical/J-4505": {
        "group": "masonry-appraisal",
        "slug": "j-4505-masonry-remaining-service-life",
        "featured_case": "J-4505-V1",
        "guidance": (
            "Test bricks and mortar at the worst places, near the ground and below leaking gutters. A new "
            "plaster coat on a sound wall buys about ten years; repairing the joints and stopping the "
            "water does more."
        ),
        "formulas_latex": [
            r"t_{sc} = \min(t_a,\ t_d,\ t_b)",
            r"t_a = 50\ (t_u \le 10),\ 30\ (t_u = 30),\ 10\ (t_u = 50); \quad +10 \text{ with plaster}",
            r"t_d = 50,\ 30,\ 20,\ 15,\ 10 \text{ by damage}; \quad -10 \text{ for one grade short}; \quad 0 \text{ for two}",
        ],
    },
    "mechanical/J-4514": {
        "group": "masonry-appraisal",
        "slug": "j-4514-drilled-core-shear-strength",
        "featured_case": "J-4514-V1",
        "guidance": (
            "Drill where the wall carries little load and let the cores dry before the test. Compare the "
            "result with the shear strength in GB 50003 for the mortar that the drawings show; the two "
            "differ most where the joints are not full."
        ),
        "formulas_latex": [
            r"\tau = \frac{N_v}{2 A}",
            r"f_v = a \tau^b, \quad f_{cu} = c \tau^d; \quad \text{fired solid: } 0.693 \tau^{0.770},\ 14.73 \tau^{0.88}",
            r"\text{lot: } f_{ve} = m_{fv} - k s_{fv}; \quad \text{member: lowest value}",
            r"\text{lot: } f_{cue} = \min(0.91 m_{cu},\ 1.18 f_{min}) \text{ (new)},\ \min(m_{cu},\ 1.33 f_{min}) \text{ (old)}",
        ],
    },
    "mechanical/J-4601": {
        "group": "masonry-strength-checks",
        "slug": "j-4601-brick-chimney-section",
        "featured_case": "J-4601-V1",
        "guidance": (
            "Check each section where the wall gets thinner and the foot. Take the least weight for the "
            "check: a light chimney lets the load wander further from the centre, and the limits for its "
            "place often govern, not the strength."
        ),
        "formulas_latex": [
            r"N \le \varphi f A",
            r"\varphi = \frac{1}{1 + \left(\frac{e_0}{i} + \beta \sqrt{\alpha}\right)^2}, \quad \beta = \frac{h_d}{d}",
            r"e_k \le r_{com} = \frac{W}{A}, \quad e_0 \le 0.6 a",
        ],
    },
    "mechanical/J-4602": {
        "group": "masonry-reinforced",
        "slug": "j-4602-chimney-hoops-ring-bars",
        "featured_case": "J-4602-V1",
        "guidance": (
            "Use the hottest gas and the coldest winter air for the temperature difference. If much steel "
            "comes out, a better lining or more insulation is cheaper than more hoops, because it lowers "
            "the difference in the brick wall."
        ),
        "formulas_latex": [
            r"\text{hoops: } A_h = 500 \frac{r_2}{f_{at}} \varepsilon_m E_{mt} \ln\left(1 + \frac{t \varepsilon_m}{r_1 \varepsilon_t}\right)",
            r"\varepsilon_t = \frac{\gamma_t t \alpha_m T_d}{r_2 \ln(r_2/r_1)}, \quad \varepsilon_m = \varepsilon_t - \frac{f_{at}}{E_{sh}}, \quad E_{sh} = \frac{E}{1 + \frac{n}{6 r_2}}",
            r"\begin{aligned} \text{bars: } A_h &= 500 \frac{r_s \eta}{f_{yt}} \varepsilon_m E_{mt} \ln\left(1 + \frac{t_0 \varepsilon_m}{r_1 \varepsilon_t}\right) \\ \varepsilon_t &= \frac{\gamma_t t_0 \alpha_m T_d}{r_s \ln(r_s/r_1)}, \quad \varepsilon_m = \varepsilon_t - \psi_{st} \frac{f_{yt}}{E} \\ t_0 &= t - a, \quad r_s = r_1 + t_0 \end{aligned}",
        ],
    },
    "mechanical/J-4603": {
        "group": "masonry-seismic",
        "slug": "j-4603-chimney-seismic-upright-bars",
        "featured_case": "J-4603-V1",
        "guidance": (
            "Take the weight on the low side: it closes the joints, so less weight means more steel. "
            "Repeat the calculation where the wall gets thinner, because the upper sections often need "
            "more bars than the foot."
        ),
        "formulas_latex": [
            r"A_s = \frac{\beta M - N_n r_p}{r_p f_{yt}}, \quad N_n = 1.0 G_k - 0.5 F_{Evk}",
            r"M = 1.3 M_{Ek} + 0.2 \cdot 1.4 M_{Wk}",
            r"\beta = \frac{\theta}{\sin\theta}, \quad \theta = \pi - \frac{\sin\theta}{a_c}, \quad a_c = \frac{M}{\varphi_0 r_p A f - N_n r_p}",
        ],
    },
    "mechanical/J-1111": {
        "group": "masonry-material",
        "slug": "j-1111-us-masonry-working-stresses",
        "featured_case": "J-1111-V1",
        "guidance": (
            "Start with the strength the manual assumes for the units, unless prism tests give more. The "
            "axial stress is the smallest of the numbers, because the manual keeps a wide margin for "
            "walls that lean or are loaded off centre."
        ),
        "formulas_latex": [
            r"F_a = 0.20 f'_m R, \quad R = 1 - \left(\frac{h}{40 t_n}\right)^3",
            r"F_b = \frac{f'_m}{3}, \quad F_v = 1.0\sqrt{f'_m}, \quad F_{vs} = 3.0\sqrt{f'_m}, \quad f_r = 2.5\sqrt{f'_m} \text{ (psi)}",
            r"p_e = \frac{n}{2 \frac{F_s}{F_b}\left(n + \frac{F_s}{F_b}\right)}, \quad n = \frac{E_s}{E_m}, \quad E_m = 1000 f'_m",
        ],
    },
    "mechanical/J-1112": {
        "group": "masonry-material",
        "slug": "j-1112-hollow-block-wall-section",
        "featured_case": "J-1112-V1",
        "guidance": (
            "Use the net area for weight from above and for shear along the wall, and the moment of "
            "inertia for deflection before the wall cracks. More grout helps the area much more than the "
            "stiffness, because the shells already lie at the edges."
        ),
        "formulas_latex": [
            r"t_e = \frac{2 t_s S + b_w (t - 2 t_s)}{S}, \quad A_e = t_e \text{ per unit length}",
            r"I_g = \frac{b t^3 - (b - b_w)(t - 2 t_s)^3}{12}, \quad b = \min(S, 6 t_{nom}, 48\ \text{in})",
            r"M_{cr} = \frac{2 I_g f_r}{t}, \quad f_r = 2.5 \sqrt{f'_m} \text{ (psi)}",
        ],
    },
    "mechanical/J-1409": {
        "group": "masonry-buildings",
        "slug": "j-1409-masonry-movement-joint-spacing",
        "featured_case": "J-1409-V1",
        "guidance": (
            "Clay brick grows and concrete blocks shrink, so a facing of brick on a wall of blocks needs "
            "joints of both kinds and ties that can move. Steel in the bed joints does not stop cracks in "
            "blocks but keeps them fine, and so the joints may be further apart."
        ),
        "formulas_latex": [
            r"\text{brick: } W_x = (0.0003 + 0.0000072\, T_d) L, \quad w_j = 2 W_x",
            r"\text{blocks: } L_c = \min(r H, L_t), \quad r = 2,\ 3 \text{ or } 4",
            r"\text{blocks out of sight: } L_c = \min(4H, 100\ \text{ft})",
        ],
    },
    "mechanical/J-3102": {
        "group": "masonry-lintels",
        "slug": "j-3102-us-reinforced-masonry-lintel",
        "featured_case": "J-3102-V1",
        "guidance": (
            "First decide whether an arch can form. If the opening is near a corner or a joint in the "
            "wall, or a floor rests low above it, take the whole wall. Choose the depth so that no shear "
            "steel is needed, because stirrups in masonry are hard to place."
        ),
        "formulas_latex": [
            r"\text{triangle under an arch: } W = \frac{w_w L^2}{4}, \quad M = \frac{w_b L^2}{8} + \frac{W L}{6}",
            r"M_{rm} = \frac{F_b k j b d^2}{2}, \quad M_{rs} = F_s A_s j d",
            r"f_v = \frac{V}{b d} \le F_v, \quad f_{br} = \frac{2V}{l_b b}",
            r"\Delta = \Delta_{live} + 3 \Delta_{dead} \le \min(L/600,\ 0.3\ \text{in})",
        ],
    },
    "mechanical/J-3601": {
        "group": "masonry-reinforced",
        "slug": "j-3601-reinforced-masonry-section-bending",
        "featured_case": "J-3601-V1",
        "guidance": (
            "With more steel than the balanced share the masonry governs, and further bars help little. A "
            "deeper section or two bars in each cell, one near each face, then does more."
        ),
        "formulas_latex": [
            r"k = \sqrt{(np)^2 + 2np} - np, \quad j = 1 - \frac{k}{3}, \quad p = \frac{A_s}{b d}",
            r"M_{rm} = \frac{F_b k j b d^2}{2}, \quad M_{rs} = F_s A_s j d",
            r"\begin{aligned} kd > t_s: \quad k &= \frac{np + r^2/2}{np + r}, \quad r = \frac{t_s}{d} \\ j &= \frac{6 - 6r + 2r^2 + r^3/(2np)}{6 - 3r} \\ M_{rm} &= F_b \left(1 - \frac{r}{2k}\right) b t_s j d \end{aligned}",
        ],
    },
    "mechanical/J-3602": {
        "group": "masonry-reinforced",
        "slug": "j-3602-reinforced-masonry-wall-wind",
        "featured_case": "J-3602-V1",
        "guidance": (
            "A bar in the middle of the wall works for wind from both sides but has only half the "
            "thickness as depth. In thick walls two bars near the faces of each grouted cell are worth "
            "more. Look at the axial stress first: if it is above a quarter of the allowed one, a thicker "
            "wall is better than more steel."
        ),
        "formulas_latex": [
            r"R_a = \frac{w h}{2} \pm \frac{P e}{h}, \quad x = \frac{R_a}{w}, \quad M = \frac{S R_a^2}{2w}",
            r"\frac{f_a}{F_a} + \frac{M}{M_{rm}} \le 1, \quad \frac{M}{M_{rs}} \le 1",
            r"f_a = \frac{P + w_2 (h - x)}{A_e}, \quad F_a = 0.2 f'_m \left(1 - \left(\frac{h}{40 t_n}\right)^3\right)",
            r"\frac{h}{t_n} > 24: \quad \Delta = \frac{5 h^2}{48 E_m}\left(\frac{\min(M_h, M_{cr})}{I_g} + \frac{\max(0, M_h - M_{cr})}{I_{cr}}\right)",
        ],
    },
    "mechanical/J-3603": {
        "group": "masonry-reinforced",
        "slug": "j-3603-us-masonry-shear-wall",
        "featured_case": "J-3603-V1",
        "guidance": (
            "Squat walls may take more stress than slender ones, so one long wall is worth more than "
            "several short piers of the same total length. Find the share of each pier with "
            "mechanical/J-3604 first."
        ),
        "formulas_latex": [
            r"f_v = \frac{V}{t_e d}, \quad m_v = \frac{M}{V d} = \frac{h}{d} \text{ or } \frac{h}{2d}",
            r"\begin{aligned} m_v < 1: \quad F_{vm} &= \tfrac{1}{3}(4 - m_v)\sqrt{f'_m} \le 80 - 45 m_v \\ F_{vs} &= \tfrac{1}{2}(4 - m_v)\sqrt{f'_m} \le 120 - 45 m_v \text{ (psi)} \end{aligned}",
            r"m_v \ge 1: \quad F_{vm} = \sqrt{f'_m} \le 35, \quad F_{vs} = 1.5\sqrt{f'_m} \le 75 \text{ (psi)}",
            r"A_n = \frac{A_v}{s} = \frac{V}{F_s d}",
        ],
    },
    "mechanical/J-3604": {
        "group": "masonry-reinforced",
        "slug": "j-3604-shear-wall-opening-rigidity",
        "featured_case": "J-3604-V1",
        "guidance": (
            "Only the ratio between walls matters when a stiff floor shares out the wind, so the strength "
            "of the masonry may be the same rough value for all. Check the pier with the largest share "
            "for shear, but look at slender piers too, because bending can govern there."
        ),
        "formulas_latex": [
            r"\text{held top: } \delta = \frac{V}{E_m t_e}\left[\left(\frac{h}{d}\right)^3 + 3\frac{h}{d}\right]",
            r"\text{free top: } \delta = \frac{V}{E_m t_e}\left[4\left(\frac{h}{d}\right)^3 + 3\frac{h}{d}\right]",
            r"\Delta = \delta_w - \delta_s + \delta_p, \quad \delta_p = \frac{1}{\sum 1/\delta_i}, \quad s_{max} = \frac{\delta_p}{\min \delta_i}",
        ],
    },
    "mechanical/J-3605": {
        "group": "masonry-reinforced",
        "slug": "j-3605-us-masonry-column-pilaster",
        "featured_case": "J-3605-V1",
        "guidance": (
            "Bring the load to the middle of the column with a seat plate if you can, since the "
            "eccentricity costs more than the load itself. A wall that spans between pilasters hands them "
            "all its wind, so take the wind on a full bay."
        ),
        "formulas_latex": [
            r"\frac{f_a}{F_a} + \frac{f_b}{F_b} \le 1, \quad f_a = \frac{P}{b t + (n-1) A_s}",
            r"F_a = (0.18 f'_m + 0.65 p_g \cdot 0.4 f_y) R, \quad R = 1 - \left(\frac{h_e}{40 t_n}\right)^3",
            r"e_v \le \frac{t}{6}: f_b = \frac{6M}{b t^2}; \quad \text{else } f_b = \frac{2M}{b d^2 j k}, \quad f_s = \frac{M}{A_{st} j d}",
        ],
    },
    "mechanical/J-3606": {
        "group": "masonry-reinforced",
        "slug": "j-3606-us-masonry-anchor-bolt",
        "featured_case": "J-3606-V1",
        "guidance": (
            "The masonry mostly governs in tension, and its strength grows with the square of the "
            "embedment, so a longer bolt helps more than a thicker one. At the top of a wall the distance "
            "to the face is the edge distance that counts."
        ),
        "formulas_latex": [
            r"B_a = \min\left(0.5 \pi l^2 \sqrt{f'_m},\ 0.2 A_b f_y\right), \quad l = \min(l_b, l_{be})",
            r"B_v = c_e \min\left(350 \sqrt[4]{f'_m A_b},\ 0.12 A_b f_y\right)",
            r"c_e = \frac{l_{be} - 1.5}{12 d_b - 1.5} \le 1, \quad u = \frac{b_a}{B_a} + \frac{b_v}{B_v} \text{ (lb, in, psi)}",
        ],
    },
}
