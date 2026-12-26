"""Catalog presentation of the load calculations (IDs L-1xxx to L-9xxx).

Kept apart from presentation.py, which merges it in, so that the load batches do not collide with
edits to the other domains.
"""

LOAD_GROUPS = {
    "load-basis": {
        "name": "Design basis, dead and live loads",
        "name_zh": "荷载基础、恒载与活载",
        "description": "Return periods and probabilities of exceedance, conversion of wind and snow values "
        "between return periods, the dead and live loads that every structure starts from, and "
        "temperature actions.",
    },
    "wind-asce": {
        "name": "Wind loads to ASCE 7",
        "name_zh": "风荷载（ASCE 7）",
        "description": "Exposure coefficients, velocity pressure and the factors of the ASCE 7 wind "
        "provisions. Most calculations follow the 2002 edition; exposure coefficient and velocity pressure also cover 7-16 and 7-22.",
    },
    "wind-eurocode": {
        "name": "Wind actions to EN 1991-1-4",
        "name_zh": "风荷载（欧标 EN 1991-1-4）",
        "description": "Wind velocity profile, turbulence and peak velocity pressure of Eurocode 1 by "
        "terrain category, orography, pressure and force coefficients, friction, natural frequency, vortex shedding, "
        "galloping, divergence and acceleration, with the recommended values of the code as defaults.",
    },
    "snow-asce": {
        "name": "Snow and ice loads to ASCE 7-02",
        "name_zh": "雪荷载与覆冰（美标 ASCE 7-02）",
        "description": "Flat and sloped roof snow, partial and unbalanced loads, drifts, sliding snow and ice of the "
        "2002 edition of ASCE 7. Check the edition that your building code adopts.",
    },
    "snow-eurocode": {
        "name": "Snow loads to EN 1991-1-3",
        "name_zh": "雪荷载（欧标 EN 1991-1-3）",
        "description": "Roof snow load, shape coefficients for pitched, multi-span and cylindrical roofs, drifts "
        "at steps and obstructions, and local effects of Eurocode 1 with the recommended values as defaults.",
    },
    "seismic-asce": {
        "name": "Earthquake loads to ASCE 7-02",
        "name_zh": "地震作用（美标 ASCE 7-02）",
        "description": "Site class, design spectrum, design category, base shear, vertical distribution, "
        "irregularities, drift, anchorage and "
        "component forces of the 2002 edition of ASCE 7, and parts of the 2015 NEHRP Provisions. Check the edition that your building code adopts.",
    },
    "seismic-eurocode": {
        "name": "Seismic actions to EN 1998-1",
        "name_zh": "地震作用（欧标 EN 1998-1）",
        "description": "Ground acceleration, elastic and design response spectra, base shear, storey forces, drift and "
        "P-Δ checks of buildings to Eurocode 8 with the recommended values as defaults.",
    },
    "load-dynamics": {
        "name": "Structural dynamics and impact",
        "name_zh": "结构动力学基础与冲击",
        "description": "Natural frequency and damping, amplification under harmonic loads, pulses and falling "
        "objects, and the conversion and combination of response spectrum results.",
    },
    "load-accidental": {
        "name": "Accidental actions and construction loads",
        "name_zh": "偶然作用与施工荷载",
        "description": "Vehicle, forklift, lift and helicopter impact, gas explosions, tie forces against "
        "progressive collapse, loads while concrete is cast, flowing water, ice, floods and waves.",
    },
    "snow-gb": {
        "name": "Snow and ice loads to GB 50009 and GB 50135",
        "name_zh": "雪荷载与覆冰（国标 GB 50009、GB 50135）",
        "description": "Roof snow distribution coefficients and the characteristic roof snow load of the "
        "Chinese load code from the basic snow pressure.",
    },
    "seismic-gb": {
        "name": "Seismic action to GB 50011 and GB 55002",
        "name_zh": "地震作用（国标 GB 50011、GB 55002）",
        "description": "Seismic influence coefficients, the design response curve, gravity representative values, "
        "the base shear method and the minimum seismic shear of the Chinese seismic codes.",
    },
    "load-petro-gb": {
        "name": "Petrochemical structure loads to GB 51006",
        "name_zh": "石油化工构筑物荷载（国标 GB 51006）",
        "description": "Wind on open frames, pipe racks, cable trays, towers, exchangers, spheres and air coolers, "
        "platform live loads and thermal thrust of pipes and equipment.",
    },
    "load-india": {
        "name": "Loads to other codes (Canada, India, Japan, Australia, UBC, towers and lines)",
        "name_zh": "其它规范的荷载（加拿大、印度、日本、澳新、UBC、铁塔与线路）",
        "description": "Wind, snow and earthquake loads and load combinations to the National Building Code of Canada, the Indian standards "
        "IS 875 and IS 1893, the Building Standard Law of Japan, AS 1170.4, AS/NZS 1170.2 and the 1997 Uniform Building Code, wind on antenna towers "
        "and highway signs, icing to ISO 12494 and ice with wind on conductors. Check the edition that is in force for the "
        "project.",
    },
    "wind-gb": {
        "name": "Wind loads to GB 50009",
        "name_zh": "风荷载（国标 GB 50009）",
        "description": "Height variation factor, characteristic wind load, vibration factors, cross-wind resonance, load "
        "cases and accelerations of the Chinese load code GB 50009.",
    },
}

LOAD_SYMBOLS = {
    "GC_r,v": r"GC_{r,v}",
    "S_DS": r"S_{DS}",
    "S_D1": r"S_{D1}",
    "S_av": r"S_{av}",
    "S_aMv": r"S_{aMv}",
    "S_av0": r"S_{av,0}",
    "S_a/2": r"S_a/2",
    "PGA_M": r"PGA_M",
    "F_PGA": r"F_{PGA}",
    "h_x/h_n": r"h_x/h_n",
    "w_px": r"w_{px}",
    "F_px": r"F_{px}",
    "F_col": r"F_{col}",
    "C_px": r"C_{px}",
    "C_p0": r"C_{p0}",
    "C_pn": r"C_{pn}",
    "C_s2": r"C_{s2}",
    "Γ_m1": r"\Gamma_{m1}",
    "Γ_m2": r"\Gamma_{m2}",
    "τ'": r"\tau'",
    "T_0'": r"T_0'",
    "V'": r"V'",
    "G'": r"G'",
    "V_ult": r"V_{ult}",
    "V_asd": r"V_{asd}",
    "V_eq": r"V_{eq}",
    "C_v V d": r"C_v V d",
    "φ_ice": r"\varphi_{ice}",
    "φ g_i": r"\varphi g_i",
    "a_maxII": r"a_{maxII}",
    "T_gII": r"T_{gII}",
    "a_max1": r"a_{max1}",
    "a_max2": r"a_{max2}",
    "a_max3": r"a_{max3}",
    "T_g2": r"T_{g2}",
    "F_sp": r"F_{sp}",
    "L_u": r"L_u",
    "M_lee": r"M_{lee}",
    "C_fig": r"C_{fig}",
    "C_dyn": r"C_{dyn}",
    "V_sit": r"V_{sit}",
    "V_des": r"V_{des}",
    "E_r": r"E_r",
    "q_m": r"q_m",
    "F_ST": r"F_{ST}",
    "G_h": r"G_h",
    "K_z": r"K_z",
    "t_iz": r"t_{iz}",
    "w_r": r"w_r",
    "w_v": r"w_v",
    "R_μ": r"R_\mu",
    "A_FLX-H": r"A_{FLX,H}",
    "A_RIG-H": r"A_{RIG,H}",
    "A_FLX-V": r"A_{FLX,V}",
    "A_RIG-V": r"A_{RIG,V}",
    "S_α,RP": r"S_{\alpha,RP}",
    "S_β,RP": r"S_{\beta,RP}",
    "v_s,H": r"v_{s,H}",
    "H_800": r"H_{800}",
    "S_α": r"S_\alpha",
    "S_α/F_A": r"S_\alpha/F_A",
    "F_α": r"F_\alpha",
    "F_T": r"F_T",
    "p_h": r"p_h",
    "Δ_ph,s": r"\Delta_{ph,s}",
    "Δ_ph,so": r"\Delta_{ph,so}",
    "α_Ek": r"\alpha_{Ek}",
    "C_v": r"C_v",
    "δ_S": r"\delta_S",
    "T_A": r"T_A",
    "V_T": r"V_T",
    "V_ρ": r"V_\rho",
    "R_0": r"R_0",
    "hu²": r"h u^2",
    "m_d": r"m_d",
    "B_d": r"B_d",
    "F_dm": r"F_{dm}",
    "B_1": r"B_1",
    "S_o": r"S_o",
    "S_n": r"S_n",
    "Q_3": r"Q_3",
    "p_x": r"p_x",
    "x_m": r"x_m",
    "x_n": r"x_n",
    "x_u": r"x_u",
    "x_p": r"x_p",
    "x_30": r"x_{30}",
    "α_l": r"\alpha_l",
    "α_s": r"\alpha_s",
    "C_7": r"C_7",
    "C_l": r"C_l",
    "A_0": r"A_0",
    "b/2": r"b/2",
    "b/4": r"b/4",
    "b/8": r"b/8",
    "F_ws": r"F_{ws}",
    "C_T": r"C_T",
    "U_roof": r"U_{roof}",
    "V_ws": r"V_{ws}",
    "T_ws": r"T_{ws}",
    "C_a": r"C_a",
    "C_a0": r"C_{a0}",
    "C_au": r"C_{a,u}",
    "S_s": r"S_s",
    "S_r": r"S_r",
    "S/2": r"S/2",
    "S_u": r"S_u",
    "x_d": r"x_d",
    "l_c": r"l_c",
    "n_c": r"n_c",
    "w_s1": r"w_{s1}",
    "l_s1": r"l_{s1}",
    "w_s2": r"w_{s2}",
    "w_s3": r"w_{s3}",
    "l_s3": r"l_{s3}",
    "h_p1": r"h_{p1}",
    "h_p2": r"h_{p2}",
    "I_W": r"I_W",
    "C_g": r"C_g",
    "C_gi": r"C_{gi}",
    "C_pw": r"C_{p,w}",
    "C_pl": r"C_{p,l}",
    "F_g": r"F_g",
    "σ/μ": r"\sigma/\mu",
    "V_H": r"V_H",
    "H_h": r"H_h",
    "f_nD": r"f_{nD}",
    "C_0": r"C_0",
    "C_i": r"C_i",
    "P_B": r"P_B",
    "W_B": r"W_B",
    "R_t": r"R_t",
    "S_k3": r"S_{k3}",
    "S_p": r"S_{p}",
    "S_max": r"S_{max}",
    "S_tot": r"S_{tot}",
    "Q_d": r"Q_{d}",
    "h_e": r"h_{e}",
    "w_e": r"w_{e}",
    "w_b1": r"w_{b1}",
    "w_b2": r"w_{b2}",
    "μ_r1": r"\mu_{r1}",
    "μ_r2": r"\mu_{r2}",
    "μ_r3": r"\mu_{r3}",
    "C_e": r"C_{e}",
    "C_e,EN": r"C_{e,EN}",
    "C_t,EN": r"C_{t,EN}",
    "S_D1,EN": r"S_{D1,EN}",
    "S_D1,GB": r"S_{D1,GB}",
    "S_DS,EN": r"S_{DS,EN}",
    "S_DS,GB": r"S_{DS,GB}",
    "S_EN": r"S_{EN}",
    "S_GB": r"S_{GB}",
    "S_US": r"S_{US}",
    "c_scd": r"c_{scd}",
    "p_EN": r"p_{EN}",
    "p_EN,d": r"p_{EN,d}",
    "p_GB": r"p_{GB}",
    "p_GB,d": r"p_{GB,d}",
    "p_US": r"p_{US}",
    "p_US,d": r"p_{US,d}",
    "r_EN": r"r_{EN}",
    "r_GB": r"r_{GB}",
    "r_US": r"r_{US}",
    "s_0": r"s_{0}",
    "s_EN": r"s_{EN}",
    "s_EN,d": r"s_{EN,d}",
    "s_GB": r"s_{GB}",
    "s_GB,d": r"s_{GB,d}",
    "s_US": r"s_{US}",
    "s_US,d": r"s_{US,d}",
    "s_k": r"s_{k}",
    "v_b": r"v_{b}",
    "C_pe": r"C_{pe}",
    "C_pi": r"C_{pi}",
    "D_0": r"D_{0}",
    "F_Ek": r"F_{Ek}",
    "F_Eki": r"F_{Eki}",
    "G_D": r"G_{D}",
    "G_E": r"G_{E}",
    "G_a": r"G_{a}",
    "G_d": r"G_{d}",
    "G_eq": r"G_{eq}",
    "G_j": r"G_{j}",
    "H_1": r"H_{1}",
    "H_2": r"H_{2}",
    "K_D": r"K_{D}",
    "K_i": r"K_{i}",
    "M_h": r"M_{h}",
    "M_in": r"M_{in}",
    "M_out": r"M_{out}",
    "P_N": r"P_{N}",
    "Q_i": r"Q_{i}",
    "T_j": r"T_{j}",
    "V_h": r"V_{h}",
    "W_h": r"W_{h}",
    "a_0/g": r"a_{0}/g",
    "d_z": r"d_{z}",
    "f_1": r"f_{1}",
    "k_2": r"k_{2}",
    "k_3": r"k_{3}",
    "k_ζ": r"k_{\zeta}",
    "m_3": r"m_{3}",
    "m_4": r"m_{4}",
    "m_L": r"m_{L}",
    "n_a": r"n_{a}",
    "p_n": r"p_{n}",
    "p_z": r"p_{z}",
    "v_H": r"v_{H}",
    "α_E": r"\alpha_{E}",
    "β_s": r"\beta_{s}",
    "ζ_d": r"\zeta_{d}",
    "ζ_s": r"\zeta_{s}",
    "μ_H": r"\mu_{H}",
    "A_e": r"A_{e}",
    "A_f": r"A_{f}",
    "A_v": r"A_{v}",
    "B_s": r"B_{s}",
    "D_e": r"D_{e}",
    "D_o": r"D_{o}",
    "F + q_2": r"F + q_{2}",
    "F_1": r"F_{1}",
    "F_2": r"F_{2}",
    "F_B": r"F_{B}",
    "F_L": r"F_{L}",
    "F_dk": r"F_{dk}",
    "F_e": r"F_{e}",
    "F_f": r"F_{f}",
    "F_gk": r"F_{gk}",
    "F_k": r"F_{k}",
    "F_l": r"F_{l}",
    "F_uk": r"F_{uk}",
    "F_vk": r"F_{vk}",
    "F_y": r"F_{y}",
    "G_1": r"G_{1}",
    "G_k": r"G_{k}",
    "I_0": r"I_{0}",
    "I_d": r"I_{d}",
    "I_m": r"I_{m}",
    "L_b": r"L_{b}",
    "d_e": r"d_{e}",
    "f_t": r"f_{t}",
    "h_0": r"h_{0}",
    "h_s": r"h_{s}",
    "k_j": r"k_{j}",
    "k_t": r"k_{t}",
    "n_t": r"n_{t}",
    "q_0": r"q_{0}",
    "q_2": r"q_{2}",
    "q_a": r"q_{a}",
    "q_d": r"q_{d}",
    "q_k": r"q_{k}",
    "q_l": r"q_{l}",
    "t_0": r"t_{0}",
    "t_i": r"t_{i}",
    "w_0": r"w_{0}",
    "w_d": r"w_{d}",
    "w_k": r"w_{k}",
    "γ_I": r"\gamma_{I}",
    "η_e": r"\eta_{e}",
    "η_f": r"\eta_{f}",
    "μ_sw": r"\mu_{sw}",
    "1.3 F_c": r"1.3 F_{c}",
    "A_o/A": r"A_{o}/A",
    "A_p": r"A_{p}",
    "A_s": r"A_{s}",
    "BFE-G": r"BFE - G",
    "C_B": r"C_{B}",
    "C_D": r"C_{D}",
    "C_da": r"C_{da}",
    "C_db": r"C_{db}",
    "D_c": r"D_{c}",
    "D_p": r"D_{p}",
    "D_p,max": r"D_{p,max}",
    "D_p0": r"D_{p0}",
    "ELF": r"\text{ELF}",
    "E_1": r"E_{1}",
    "E_100/30": r"E_{100/30}",
    "E_2": r"E_{2}",
    "E_x": r"E_{x}",
    "E_y": r"E_{y}",
    "F_c": r"F_{c}",
    "F_h": r"F_{h}",
    "F_max": r"F_{max}",
    "F_s": r"F_{s}",
    "F_s/F_p": r"F_{s}/F_{p}",
    "F_st": r"F_{st}",
    "F_t": r"F_{t}",
    "F_t/w_p": r"F_{t}/w_{p}",
    "F_w": r"F_{w}",
    "H_b": r"H_{b}",
    "IF": r"\text{IF}",
    "I_a": r"I_{a}",
    "I_b": r"I_{b}",
    "I_i": r"I_{i}",
    "K_p": r"K_{p}",
    "K_zt^0.35": r"K_{zt}^{0.35}",
    "L_s": r"L_{s}",
    "M_a": r"M_{a}",
    "M_b": r"M_{b}",
    "M_o": r"M_{o}",
    "M_w": r"M_{w}",
    "N_c": r"N_{c}",
    "N_t": r"N_{t}",
    "P_i": r"P_{i}",
    "P_max": r"P_{max}",
    "Q_c": r"Q_{c}",
    "Q_c/Q_E": r"Q_{c}/Q_{E}",
    "Q_m": r"Q_{m}",
    "Q_px": r"Q_{px}",
    "R_DL": r"R_{DL}",
    "SA": r"\text{SA}",
    "T_p": r"T_{p}",
    "U_a": r"U_{a}",
    "U_b": r"U_{b}",
    "V/W": r"V/W",
    "V_a": r"V_{a}",
    "V_b": r"V_{b}",
    "V_i/V_i+1": r"V_{i}/V_{i+1}",
    "W_1": r"W_{1}",
    "W_1/(W_1+W_2)": r"W_{1}/(W_{1}+W_{2})",
    "W_2": r"W_{2}",
    "W_a": r"W_{a}",
    "W_b": r"W_{b}",
    "W_d": r"W_{d}",
    "W_e": r"W_{e}",
    "W_i": r"W_{i}",
    "W_s": r"W_{s}",
    "W_sn": r"W_{sn}",
    "b_i": r"b_{i}",
    "b_i/b_j": r"b_{i}/b_{j}",
    "c_x": r"c_{x}",
    "c_y": r"c_{y}",
    "d_f": r"d_{f}",
    "d_s0": r"d_{s0}",
    "f_a": r"f_{a}",
    "f_p": r"f_{p}",
    "f_z": r"f_{z}",
    "g_1": r"g_{1}",
    "g_2": r"g_{2}",
    "g_3": r"g_{3}",
    "g_i": r"g_{i}",
    "g_p": r"g_{p}",
    "g_s": r"g_{s}",
    "g_w": r"g_{w}",
    "h_g": r"h_{g}",
    "h_r": r"h_{r}",
    "h_t": r"h_{t}",
    "h_x": r"h_{x}",
    "h_y": r"h_{y}",
    "k_i": r"k_{i}",
    "k_i/k_avg": r"k_{i}/k_{avg}",
    "k_i/k_i+1": r"k_{i}/k_{i+1}",
    "q_w": r"q_{w}",
    "rule": r"\text{rule}",
    "s_min": r"s_{min}",
    "s_min/s": r"s_{min}/s",
    "t_d": r"t_{d}",
    "w_i/w_j": r"w_{i}/w_{j}",
    "w_p": r"w_{p}",
    "w_w": r"w_{w}",
    "w_x": r"w_{x}",
    "x_g": r"x_{g}",
    "x_i": r"x_{i}",
    "y_g": r"y_{g}",
    "y_i": r"y_{i}",
    "z/h": r"z/h",
    "Δ_1": r"\Delta_{1}",
    "Δ_aA/h_sx": r"\Delta_{aA}/h_{sx}",
    "Δ_aB/h_sx": r"\Delta_{aB}/h_{sx}",
    "Δ_max/Δ_avg": r"\Delta_{max}/\Delta_{avg}",
    "Δk/k": r"\Delta k/k",
    "α_h": r"\alpha_{h}",
    "α_v": r"\alpha_{v}",
    "γ_max": r"\gamma_{max}",
    "γ_min": r"\gamma_{min}",
    "γ_w": r"\gamma_{w}",
    "δ_a": r"\delta_{a}",
    "δ_b": r"\delta_{b}",
    "δ_ea": r"\delta_{ea}",
    "δ_eb": r"\delta_{eb}",
    "δ_y": r"\delta_{y}",
    "ρ_i": r"\rho_{i}",
    "φP_n": r"\phi P_{n}",
    "φR_c": r"\phi R_{c}",
    "A_B": r"A_{B}",
    "A_i": r"A_{i}",
    "A_x": r"A_{x}",
    "C_d": r"C_{d}",
    "C_s": r"C_{s}",
    "C_s,min": r"C_{s,min}",
    "C_s1": r"C_{s1}",
    "C_u": r"C_{u}",
    "C_u T_a": r"C_{u} T_{a}",
    "C_vx": r"C_{vx}",
    "C_w": r"C_{w}",
    "D_i": r"D_{i}",
    "E_+": r"E_{+}",
    "E_-": r"E_{-}",
    "E_m+": r"E_{m+}",
    "E_m-": r"E_{m-}",
    "E_mh": r"E_{mh}",
    "E_v": r"E_{v}",
    "F_a": r"F_{a}",
    "F_i": r"F_{i}",
    "F_p,max": r"F_{p,max}",
    "F_p,min": r"F_{p,min}",
    "F_p/W_p": r"F_{p}/W_{p}",
    "F_p0": r"F_{p0}",
    "F_pv": r"F_{pv}",
    "F_px,max": r"F_{px,max}",
    "F_px,min": r"F_{px,min}",
    "F_px0": r"F_{px0}",
    "F_tr": r"F_{tr}",
    "F_v": r"F_{v}",
    "F_x": r"F_{x}",
    "I_p": r"I_{p}",
    "M_f": r"M_{f}",
    "M_t+": r"M_{t+}",
    "M_t-": r"M_{t-}",
    "M_t0": r"M_{t0}",
    "M_ta": r"M_{ta}",
    "M_x": r"M_{x}",
    "N_i": r"N_{i}",
    "Q_E": r"Q_{E}",
    "Q_cap": r"Q_{cap}",
    "R_p": r"R_{p}",
    "SDC": r"\text{SDC}",
    "SDC_1": r"\text{SDC}_{1}",
    "SDC_s": r"\text{SDC}_{s}",
    "SUG": r"\text{SUG}",
    "S_1": r"S_{1}",
    "S_M1": r"S_{M1}",
    "S_MS": r"S_{MS}",
    "S_S": r"S_{S}",
    "S_a": r"S_{a}",
    "S_a0": r"S_{a0}",
    "T_0": r"T_{0}",
    "T_S": r"T_{S}",
    "T_a": r"T_{a}",
    "T_calc": r"T_{calc}",
    "V_el": r"V_{el}",
    "V_x": r"V_{x}",
    "W_p": r"W_{p}",
    "a_d": r"a_{d}",
    "a_p": r"a_{p}",
    "d_i": r"d_{i}",
    "eq": r"\text{eq}",
    "h_n": r"h_{n}",
    "h_sx": r"h_{sx}",
    "l_w": r"l_{w}",
    "part": r"\text{part}",
    "s_u": r"s_{u}",
    "s_ui": r"s_{ui}",
    "v_s": r"v_{s}",
    "v_si": r"v_{si}",
    "w_i": r"w_{i}",
    "Δ/h_sx": r"\Delta/h_{sx}",
    "Δ/Δ_a": r"\Delta/\Delta_{a}",
    "Δ_2": r"\Delta_{2}",
    "Δ_a": r"\Delta_{a}",
    "Δ_a/h_sx": r"\Delta_{a}/h_{sx}",
    "ΣF/Σw": r"\sum F/\sum w",
    "Ω_0": r"\Omega_{0}",
    "δ_max": r"\delta_{max}",
    "δ_min": r"\delta_{min}",
    "δ_x": r"\delta_{x}",
    "δ_x,b": r"\delta_{x,b}",
    "δ_xe": r"\delta_{xe}",
    "δ_xe,b": r"\delta_{xe,b}",
    "θ/θ_max": r"\theta/\theta_{max}",
    "θ_max": r"\theta_{max}",
    "ρ Q_E": r"\rho  Q_{E}",
    "ρ_calc": r"\rho_{calc}",
    "ρ_x": r"\rho_{x}",
    "p_c": r"p_{c}",
    "M_2x": r"M_{2x}",
    "V_f": r"V_{f}",
    "M_d": r"M_{d}",
    "e_x": r"e_{x}",
    "A_eff": r"A_{eff}",
    "M_n": r"M_{n}",
    "p_r": r"p_{r}",
    "h_c": r"h_{c}",
    "p_s,net": r"p_{s,net}",
    "q_z": r"q_{z}",
    "A_round": r"A_{round}",
    "F_d": r"F_{d}",
    "b_eff": r"b_{eff}",
    "F_2y": r"F_{2y}",
    "P_y": r"P_{y}",
    "p_l": r"p_{l}",
    "k_r": r"k_{r}",
    "p_d": r"p_{d}",
    "A_t": r"A_{t}",
    "p_w,net": r"p_{w,net}",
    "F_4y": r"F_{4y}",
    "p_r,net": r"p_{r,net}",
    "F_par": r"F_{par}",
    "F_min": r"F_{min}",
    "p_r2": r"p_{r2}",
    "C_f": r"C_{f}",
    "F_2x": r"F_{2x}",
    "low": r"\text{low}",
    "M_4": r"M_{4}",
    "w_n": r"w_{n}",
    "p_w2": r"p_{w2}",
    "C_p,r": r"C_{p,r}",
    "e_y": r"e_{y}",
    "V_0": r"V_{0}",
    "L_d": r"L_{d}",
    "p_w": r"p_{w}",
    "F_3y": r"F_{3y}",
    "F_3x": r"F_{3x}",
    "B_y": r"B_{y}",
    "ground": r"\text{ground}",
    "q_h": r"q_{h}",
    "M_0": r"M_{0}",
    "p_l,i": r"p_{l,i}",
    "F_1x": r"F_{1x}",
    "p_l,net": r"p_{l,net}",
    "F_r": r"F_{r}",
    "ratio": r"\text{ratio}",
    "C_p,c": r"C_{p,c}",
    "h_i": r"h_{i}",
    "R_d": r"R_{d}",
    "C_p,l": r"C_{p,l}",
    "P_x": r"P_{x}",
    "p/p_min": r"p/p_{min}",
    "M_2y": r"M_{2y}",
    "F_1y": r"F_{1y}",
    "k_d": r"k_{d}",
    "A_flat": r"A_{flat}",
    "A_f,eff": r"A_{f,eff}",
    "p_s": r"p_{s}",
    "C_p,w": r"C_{p,w}",
    "C_p,w2": r"C_{p,w2}",
    "F_4x": r"F_{4x}",
    "a_min": r"a_{min}",
    "p_w,i": r"p_{w,i}",
    "p_w-p_l": r"p_{w}-p_{l}",
    "B_x": r"B_{x}",
    "V_n": r"V_{n}",
    "K_d": r"K_d",
    "K_d I": r"K_d I",
    "x_1": r"x_1",
    "x_2": r"x_2",
    "x_B": r"x_B",
    "x_D": r"x_D",
    "x_in": r"x_{in}",
    "exposure": r"\text{exposure}",
    "class": r"\text{class}",
    "L_h": r"L_h",
    "K_1": r"K_1",
    "K_2": r"K_2",
    "K_3": r"K_3",
    "H/L_h": r"H/L_h",
    "n_1": r"n_1",
    "G_0": r"G_0",
    "I_z": r"I_z",
    "L_z": r"L_z",
    "z_e": r"z_e",
    "G_f": r"G_f",
    "g_R": r"g_R",
    "V_z": r"V_z",
    "m_h": r"m_h",
    "C_fx": r"C_{fx}",
    "a_max": r"a_{max}",
    "a_mg": r"a_{mg}",
    "σ_a": r"\sigma_a",
    "X_max": r"X_{max}",
    "m_1": r"m_1",
    "A_g": r"A_g",
    "A_o": r"A_o",
    "A_r": r"A_r",
    "A_ro": r"A_{ro}",
    "GC_pi": r"GC_{pi}",
    "A_og": r"A_{og}",
    "V_i": r"V_i",
    "q_i": r"q_i",
    "R_i": r"R_i",
    "p_i+": r"p_{i+}",
    "p_i-": r"p_{i-}",
    "h_p": r"h_p",
    "C_p": r"C_p",
    "l_o": r"l_o",
    "p_p,w": r"p_{p,w}",
    "p_p,l": r"p_{p,l}",
    "F_p": r"F_p",
    "F_p,w": r"F_{p,w}",
    "F_p,l": r"F_{p,l}",
    "M_p": r"M_p",
    "p_u": r"p_u",
    "p_b": r"p_b",
    "p_t": r"p_t",
    "F_u": r"F_u",
    "p_f,r": r"p_{f,r}",
    "p_f,1": r"p_{f,1}",
    "p_min": r"p_{min}",
    "Δp_r": r"\Delta p_r",
    "p_g": r"p_g",
    "p_f": r"p_f",
    "θ_1": r"\theta_1",
    "p_ice": r"p_{ice}",
    "M_span": r"M_{span}",
    "M_sup": r"M_{sup}",
    "M_span,b": r"M_{span,b}",
    "M_sup,b": r"M_{sup,b}",
    "R_max": r"R_{max}",
    "w_s": r"w_s",
    "a_l": r"a_l",
    "a_r": r"a_r",
    "p_lee": r"p_{lee}",
    "p_wind": r"p_{wind}",
    "θ_min": r"\theta_{min}",
    "θ_e": r"\theta_e",
    "θ_c": r"\theta_c",
    "p_30": r"p_{30}",
    "p_s,e": r"p_{s,e}",
    "h_d,lee": r"h_{d,lee}",
    "h_d,wind": r"h_{d,wind}",
    "p_d,e": r"p_{d,e}",
    "p_max": r"p_{max}",
    "l_u": r"l_u",
    "l_l": r"l_l",
    "l_p": r"l_p",
    "b_p": r"b_p",
    "p_sl": r"p_{sl}",
    "P_sl": r"P_{sl}",
    "p_tot": r"p_{tot}",
    "b_s": r"b_s",
    "b_l": r"b_l",
    "L_o": r"L_o",
    "A_T": r"A_T",
    "L/L_o": r"L/L_o",
    "P_L": r"P_L",
    "K_LL A_T": r"K_{LL} A_T",
    "K_LL": r"K_{LL}",
    "P_Lr": r"P_{Lr}",
    "L_r": r"L_r",
    "R_1": r"R_1",
    "R_2": r"R_2",
    "r_1": r"r_1",
    "R_s": r"R_s",
    "d_s": r"d_s",
    "d_h": r"d_h",
    "case": r"\text{case}",
    "b_tx": r"b_{tx}",
    "b_ty": r"b_{ty}",
    "b_cx": r"b_{cx}",
    "b_cy": r"b_{cy}",
    "b'": r"b'",
    "q_eM": r"q_{eM}",
    "q_eV": r"q_{eV}",
    "s_b": r"s_b",
    "M_max": r"M_{max}",
    "V_max": r"V_{max}",
    "F_n": r"F_n",
    "μ_d": r"\mu_d",
    "q_o": r"q_o",
    "q_min": r"q_{min}",
    "q_max": r"q_{max}",
    "x_A": r"x_A",
    "x_lim": r"x_{lim}",
    "i_s": r"i_s",
    "i_w": r"i_w",
    "(h/d)_lim": r"(h/d)_{lim}",
    "a/b_u": r"a/b_u",
    "25 b_u": r"25 b_u",
    "b_u": r"b_u",
    "ΣA_i/A_0": r"\sum A_i/A_0",
    "h_m": r"h_m",
    "H_G": r"H_G",
    "S_θ": r"S_\theta",
    "ξ_x": r"\xi_x",
    "N_x,used": r"N_{x,used}",
    "S_q,z": r"S_{q,z}",
    "ΔT_z": r"\Delta T_z",
    "H_d": r"H_d",
    "S_t": r"S_t",
    "μ_r,m": r"\mu_{r,m}",
    "s_max": r"s_{max}",
    "s_full": r"s_{full}",
    "s_un": r"s_{un}",
    "s_half": r"s_{half}",
    "R_full": r"R_{full}",
    "R_half": r"R_{half}",
    "V_mid": r"V_{mid}",
    "q_f,k": r"q_{f,k}",
    "q_f,d": r"q_{f,d}",
    "δ_q1": r"\delta_{q1}",
    "δ_q2": r"\delta_{q2}",
    "δ_n": r"\delta_n",
    "RHR_f": r"RHR_f",
    "A_fi": r"A_{fi}",
    "h_eq": r"h_{eq}",
    "Q_max": r"Q_{max}",
    "Q_fuel": r"Q_{fuel}",
    "Q_vent": r"Q_{vent}",
    "ψ_0,used": r"\psi_{0,used}",
    "ψ_1,used": r"\psi_{1,used}",
    "ψ_2,used": r"\psi_{2,used}",
    "ψ_0 Q_k": r"\psi_0 Q_k",
    "ψ_1 Q_k": r"\psi_1 Q_k",
    "ψ_2 Q_k": r"\psi_2 Q_k",
    "G_er": r"G_{er}",
    "c_pe,n": r"c_{pe,n}",
    "A_shed": r"A_{shed}",
    "F_h,min": r"F_{h,min}",
    "μ_lim": r"\mu_{lim}",
    "l_s2": r"l_{s2}",
    "λ α_max": r"\lambda \alpha_{max}",
    "m_rec": r"m_{rec}",
    "m_rot": r"m_{rot}",
    "F_rot": r"F_{rot}",
    "e_used": r"e_{used}",
    "K_FI": r"K_{FI}",
    "K_FI γ_F": r"K_{FI} \gamma_F",
    "β_50": r"\beta_{50}",
    "P_f,50": r"P_{f,50}",
    "P_f,1": r"P_{f,1}",
    "t_tot": r"t_{tot}",
    "g_max": r"g_{max}",
    "ΣG": r"\sum G",
    "ΣQ": r"\sum Q",
    "ΣQ_red": r"\sum Q_{red}",
    "z_P": r"z_P",
    "σ_max": r"\sigma_{max}",
    "p_he": r"p_{he}",
    "p_we": r"p_{we}",
    "n_z,e": r"n_{z,e}",
    "p_hf": r"p_{hf}",
    "p_wf": r"p_{wf}",
    "p_vf": r"p_{vf}",
    "n_z,f": r"n_{z,f}",
    "C_op": r"C_{op}",
    "h_c/d_c": r"h_c / d_c",
    "P_AE": r"P_{AE}",
    "ΔP_AE": r"\Delta P_{AE}",
    "K_AE": r"K_{AE}",
    "P_AE,h": r"P_{AE,h}",
    "h_AE": r"h_{AE}",
    "β_min": r"\beta_{min}",
    "η_used": r"\eta_{used}",
    "w_0,used": r"w_{0,used}",
    "type": r"\text{type}",
    "v_s,30": r"v_{s,30}",
    "N_SPT": r"N_{SPT}",
    "plan": r"\text{plan}",
    "elev": r"\text{elev}",
    "u_plan": r"u_{plan}",
    "u_elev": r"u_{elev}",
    "A_r/A": r"A_r / A",
    "e_ox": r"e_{ox}",
    "e_oy": r"e_{oy}",
    "ΔL/L": r"\Delta L / L",
    "ΣΔL/L": r"\sum \Delta L / L",
    "α_u/α_1": r"\alpha_u / \alpha_1",
    "(α_u/α_1)_used": r"(\alpha_u / \alpha_1)_{used}",
    "v_b,exe": r"v_{b,exe}",
    "T_max,p": r"T_{max,p}",
    "T_min,p": r"T_{min,p}",
    "r_max": r"r_{max}",
    "r_min": r"r_{min}",
    "T_air": r"T_{air}",
    "T_in": r"T_{in}",
    "T_in,used": r"T_{in,used}",
    "T_out": r"T_{out}",
    "ΔT_u": r"\Delta T_u",
    "ΔT_M": r"\Delta T_M",
    "R_in": r"R_{in}",
    "R_out": r"R_{out}",
    "R_tot": r"R_{tot}",
    "F_dx": r"F_{dx}",
    "F_dy": r"F_{dy}",
    "h_low": r"h_{low}",
    "h_high": r"h_{high}",
    "p_stat": r"p_{stat}",
    "A_v/V": r"A_v / V",
    "β_used": r"\beta_{used}",
    "φ_dyn": r"\varphi_{dyn}",
    "F_dyn": r"F_{dyn}",
    "Δt": r"\Delta t",
    "y_req": r"y_{req}",
    "y_req/y_0": r"y_{req} / y_0",
    "g_k + ψ q_k": r"g_k + \psi q_k",
    "γ_c": r"\gamma_c",
    "q_cc": r"q_{cc}",
    "q_cf": r"q_{cf}",
    "q_in": r"q_{in}",
    "q_out": r"q_{out}",
    "q_ca,in": r"q_{ca,in}",
    "q_ca": r"q_{ca}",
    "v_wa": r"v_{wa}",
    "ρ_wa": r"\rho_{wa}",
    "A_deb": r"A_{deb}",
    "k_deb": r"k_{deb}",
    "F_wa": r"F_{wa}",
    "M_wa": r"M_{wa}",
    "F_deb": r"F_{deb}",
    "v_min": r"v_{min}",
    "n_s": r"n_s",
    "a_low": r"a_{low}",
    "a_very low": r"a_{very\,low}",
    "W_Q": r"W_Q",
    "ψ_E": r"\psi_E",
    "L_e": r"L_e",
    "e_ai": r"e_{ai}",
    "M_ai": r"M_{ai}",
    "δ E": r"\delta E",
    "E_Edx": r"E_{Edx}",
    "E_Edy": r"E_{Edy}",
    "E_Edz": r"E_{Edz}",
    "E_SRSS": r"E_{SRSS}",
    "E_30": r"E_{30}",
    "E_x+": r"E_{x+}",
    "E_y+": r"E_{y+}",
    "E_z+": r"E_{z+}",
    "d_s2": r"d_{s2}",
    "w_min": r"w_{min}",
    "w_min/w": r"w_{min} / w",
    "δ_st": r"\delta_{st}",
    "ω_n": r"\omega_n",
    "c_cr": r"c_{cr}",
    "ζ_used": r"\zeta_{used}",
    "λ_n": r"\lambda_n",
    "m_eq": r"m_{eq}",
    "m_l": r"m_l",
    "D F_0": r"D F_0",
    "D_max": r"D_{max}",
    "u_st": r"u_{st}",
    "t_d/T": r"t_d / T",
    "F_eq": r"F_{eq}",
    "u_max": r"u_{max}",
    "S_d,out": r"S_{d,out}",
    "S_v,out": r"S_{v,out}",
    "S_a,out": r"S_{a,out}",
    "S_a/g": r"S_a / g",
    "E_CQC": r"E_{CQC}",
    "E_ABS": r"E_{ABS}",
    "T_j/T_i": r"T_j / T_i",
    "ρ_max": r"\rho_{max}",
    "a_g/g": r"a_g / g",
    "a_gR": r"a_{gR}",
    "a_vg": r"a_{vg}",
    "γ_I,used": r"\gamma_{I,used}",
    "S_e,max": r"S_{e,max}",
    "S_d,max": r"S_{d,max}",
    "S_d/g": r"S_d / g",
    "S_De": r"S_{De}",
    "S_ve": r"S_{ve}",
    "S_vd": r"S_{vd}",
    "T_B,used": r"T_{B,used}",
    "T_C,used": r"T_{C,used}",
    "T_D,used": r"T_{D,used}",
    "F_b/(m g)": r"F_b / (m g)",
    "T_lim": r"T_{lim}",
    "1/(1 − θ)": r"1/(1 - \theta)",
    "θ/0.3": r"\theta / 0.3",
    "ν d_r/d_lim": r"\nu d_r / d_{lim}",
    "ν d_r": r"\nu d_r",
    "ν_used": r"\nu_{used}",
    "w_e − w_i": r"w_e - w_i",
    "σ_a,x": r"\sigma_{a,x}",
    "Φ_1,x": r"\Phi_{1,x}",
    "N_calc": r"N_{calc}",
    "v_crit/v_0": r"v_{crit} / v_0",
    "2 v_m/v_div": r"2\, v_m / v_{div}",
    "dc_M/dθ": r"dc_M/d\theta",
    "c_M'": r"c_M'",
    "x_t/d": r"x_t/d",
    "v_H/v_cr": r"v_H / v_{cr}",
    "H_1/H": r"H_1 / H",
    "φ_j(z)": r"\varphi_j(z)",
    "0.6 F_Dk": r"0.6\, F_{Dk}",
    "φ_L1(z)": r"\varphi_{L1}(z)",
    "ζ_1 + ζ_a1": r"\zeta_1 + \zeta_{a1}",
    "η_a,used": r"\eta_{a,used}",
    "ΔT_a": r"\Delta T_a",
    "ΔT_k,rise": r"\Delta T_{k,rise}",
    "ΔT_k,drop": r"\Delta T_{k,drop}",
    "ψ_red q_k": r"\psi_{red} q_k",
    "q_a,d + max(s_k, q_r)": r"q_{a,d} + \max(s_k, q_r)",
    "max(s_k, q_r)": r"\max(s_k, q_r)",
    "q_h s h": r"q_h s h",
    "1.4 P_k": r"1.4 P_k",
    "P_k/a²": r"P_k / a^2",
    "q_eq,min": r"q_{eq,min}",
    "η_r S_E": r"\eta_r S_E",
    "N_cr,1": r"N_{cr,1}",
    "V_m,max": r"V_{m,max}",
    "θ_i/0.1": r"\theta_i / 0.1",
    "δ_max/δ_avg": r"\delta_{max} / \delta_{avg}",
    "K_i/K_i+1": r"K_i / K_{i+1}",
    "K_i/K_avg3": r"K_i / \bar K_3",
    "Δb/B": r"\Delta b / B",
    "V_ui/V_ui+1": r"V_{ui} / V_{ui+1}",
    "V_min/V_0": r"V_{min} / V_0",
    "V_avg/V_0": r"\bar V / V_0",
    "η_t S_E": r"\eta_t S_E",
    "η_t,2": r"\eta_{t,2}",
    "R/γ_RE": r"R / \gamma_{RE}",
    "S γ_RE/R": r"S \gamma_{RE} / R",
    "Δu_e": r"\Delta u_e",
    "[θ_e]": r"[\theta_e]",
    "[θ_e] h": r"[\theta_e] h",
    "Δu_e/h": r"\Delta u_e / h",
    "θ/[θ_e]": r"\theta / [\theta_e]",
    "1/[θ_e]": r"1 / [\theta_e]",
    "Δ_frame": r"\Delta_{frame}",
    "1.5 N_Ev": r"1.5 N_{Ev}",
    "ΔF_n": r"\Delta F_n",
    "3F_n": r"3 F_n",
    "ΣψQ": r"\sum \psi Q",
    "ΣG_j": r"\sum G_j",
    "V_Ek/ΣG_j": r"V_{Ek} / \sum G_j",
    "P_n": r"P_n",
    "c_prob": r"c_{prob}",
    "x_10": r"x_{10}",
    "x_100": r"x_{100}",
    "K_zt": r"K_{zt}",
    "μ_z": r"\mu_z",
    "μ_s": r"\mu_s",
    "β_z": r"\beta_z",
    "ζ_1": r"\zeta_1",
    "φ_1(z)": r"\varphi_1(z)",
    "B(H)/B(0)": r"B(H)/B(0)",
    "β_gz,50009": r"\beta_{gz,50009}",
    "Q_{k,dyn}": r"Q_{k,dyn}",
    "Q_{k,dyn}/2": r"Q_{k,dyn}/2",
    "φ Q_k": r"\varphi Q_k",
    "0.3 Q_k": r"0.3\, Q_k",
    "q_k + q_p": r"q_k + q_p",
    "α q_k": r"\alpha q_k",
    "q l_x l_y": r"q\, l_x l_y",
    "M_{span,max}": r"M_{span,max}",
    "M_{sup,max}": r"M_{sup,max}",
    "M_{span,all}": r"M_{span,all}",
    "M_{sup,all}": r"M_{sup,all}",
    "G_k/N_{w,k}": r"G_k/N_{w,k}",
    "ΔG": r"\Delta G",
    "h_w/3": r"h_w/3",
    "ψ_a": r"\psi_a",
    "μ_i": r"\mu_i",
    "μ_1": r"\mu_1",
    "μ_2": r"\mu_2",
    "μ_3": r"\mu_3",
    "μ_w": r"\mu_w",
    "μ_end": r"\mu_{end}",
    "μ_1(α_1)": r"\mu_1(\alpha_1)",
    "μ_1(α_2)": r"\mu_1(\alpha_2)",
    "0.5 μ_1(α_1)": r"0.5\,\mu_1(\alpha_1)",
    "0.5 μ_1(α_2)": r"0.5\,\mu_1(\alpha_2)",
    "μ_2(ᾱ)": r"\mu_2(\bar\alpha)",
    "ᾱ": r"\bar\alpha",
    "μ_3,max": r"\mu_{3,max}",
    "0.5 μ_3": r"0.5\,\mu_3",
    "β_e": r"\beta_e",
    "F_s e": r"F_s e",
    "C_esl": r"C_{esl}",
    "s_Ad": r"s_{Ad}",
    "b_α": r"b_\alpha",
    "h_strip": r"h_{strip}",
    "c_s c_d": r"c_s c_d",
    "1.25 v_m": r"1.25\, v_m",
    "1.25 v_m/v_CG": r"1.25\, v_m / v_{CG}",
    "v_CG/v_crit": r"v_{CG} / v_{crit}",
    "a_G,used": r"a_{G,used}",
    "c_pe,D": r"c_{pe,D}",
    "c_pe,E": r"c_{pe,E}",
    "c_pe,1": r"c_{pe,1}",
    "c_pe,10": r"c_{pe,10}",
    "c_pi,2": r"c_{pi,2}",
    "c_f,0": r"c_{f,0}",
    "c_f,x": r"c_{f,x}",
    "c_f,z": r"c_{f,z}",
    "f_w,x": r"f_{w,x}",
    "f_w,y": r"f_{w,y}",
    "F_w,x": r"F_{w,x}",
    "F_w,y": r"F_{w,y}",
    "F_w,z": r"F_{w,z}",
    "ψ_λ": r"\psi_\lambda",
    "ψ_r": r"\psi_r",
    "v_CIG/v_m": r"v_{CIG} / v_m",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
}

LOADS = {
    "mechanical/L-4311": {
        "group": "load-india",
        "slug": "l-4311-nbc-low-building-wind",
        "guidance": (
            "Use this for the frames and the bracing of a low hall or shed in Canada. The pressure q comes "
            "from mechanical/L-5211. Every corner has to be taken in turn as the windward one, and both load "
            "cases have to be checked. For purlins, girts and cladding use mechanical/L-4312. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-4312": {
        "group": "load-india",
        "slug": "l-4312-nbc-cladding-wind",
        "guidance": (
            "Use this for one element of the skin of a low building in Canada, such as a panel, a purlin, a "
            "girt or a fastener. Give its tributary area and its zone. Roof corners and edges have much "
            "higher suction than the field. For the main frames use mechanical/L-4311. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/L-8309": {
        "group": "load-india",
        "slug": "l-8309-nbc-nonstructural-components",
        "guidance": (
            "Use this for equipment, ceilings, cladding, pipes, tanks and racks in a building in Canada, and "
            "for their anchors. Take the peak ground acceleration for the site designation from the 2025 NBC "
            "Seismic Hazard Tool. The base shear of the building itself is in mechanical/L-8303. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/L-5211": {
        "group": "load-india",
        "slug": "l-5211-nbc-canada-climatic-data",
        "guidance": (
            "Use this for the ground snow load, the wind pressure and the design temperatures of a place in "
            "Canada. The values go into the snow load of mechanical/L-5207 and the wind load of "
            "mechanical/L-4301. Check with the local authority whether the province has other values. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/L-8303": {
        "group": "load-india",
        "slug": "l-8303-nbc-canada-static-forces",
        "guidance": (
            "Use this for the static earthquake forces of a building in Canada. The six spectral values come "
            "from the 2025 NBC Seismic Hazard Tool for the site designation of the ground. The result gives "
            "the Seismic Category and warns where the system is not permitted, too high or needs a dynamic "
            "analysis. It is part of the hosted service."
        ),
    },
    "mechanical/L-8304": {
        "group": "load-india",
        "slug": "l-8304-as-1170-static-forces",
        "guidance": (
            "Use this for the static earthquake forces of a building in Australia. Give the town and the "
            "annual probability of exceedance, or your own hazard and probability factors. Check first that "
            "the earthquake design category allows static analysis. It is part of the hosted service."
        ),
    },
    "mechanical/L-4110": {
        "group": "wind-gb",
        "slug": "l-4110-portal-frame-wind-load",
        "guidance": (
            "Use this for the main frames of light steel halls in China up to 18 m high. Run it for wind "
            "across and along the building and for both signs of the internal pressure. Purlins, girts and "
            "panels are in L-4111, and the snow on these roofs is in L-5205. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-4111": {
        "group": "wind-gb",
        "slug": "l-4111-portal-cladding-wind-load",
        "guidance": (
            "Use this for purlins, girts, roof and wall panels and their screws on light steel halls in "
            "China. Run it once for each zone of the roof or wall. The main frames are in L-4110. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/L-1101": {
        "group": "load-basis",
        "slug": "l-1101-building-material-weights",
        "guidance": (
            "Use this for the self-weight of a material, wall, roof, ceiling or floor finish after EN "
            "1991-1-1, GB 50009 or ASCE 7. Send part of the name first, such as EN steel, to get the names "
            "in the table. Add up layers with L-1102. It is part of the hosted service."
        ),
    },
    "mechanical/L-1103": {
        "group": "load-basis",
        "slug": "l-1103-stored-material-weights",
        "guidance": (
            "Use this for the load of goods, bulk material or liquids on a floor, and for the height to "
            "which a floor can be stacked. Send part of the name first, such as EN wheat, to get the names "
            "in the table. Building materials are in L-1101. It is part of the hosted service."
        ),
    },
    "mechanical/L-2109": {
        "group": "wind-asce",
        "slug": "l-2109-asce-building-wind-set",
        "guidance": (
            "Use this to get pressures, floor forces, base shear, overturning moment and uplift of a whole "
            "building in a US project from the wind speed in one call. For low-rise gable buildings the "
            "envelope method in L-2110 often gives less. Single pressures are in L-2101. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/L-2202": {
        "group": "wind-asce",
        "slug": "l-2202-asce-wall-cladding",
        "guidance": (
            "Use this for windows, wall panels, girts and fasteners on a building up to 60 ft high in a US "
            "project. Take the velocity pressure at mean roof height from L-2007. To find the zone from the "
            "position as well, use L-2213. It is part of the hosted service."
        ),
    },
    "mechanical/L-2203": {
        "group": "wind-asce",
        "slug": "l-2203-asce-roof-cladding",
        "guidance": (
            "Use this for roofing, purlins, fasteners and overhangs of a flat, gable or hip roof up to 60 ft "
            "high in a US project. Take the velocity pressure at mean roof height from L-2007. Other roof "
            "shapes are in L-2204. It is part of the hosted service."
        ),
    },
    "mechanical/L-2204": {
        "group": "wind-asce",
        "slug": "l-2204-asce-other-roof-cladding",
        "guidance": (
            "Use this for roofing and purlins of a monoslope, multispan gable, sawtooth or stepped roof up "
            "to 60 ft high in a US project. Single gable and hip roofs are in L-2203. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/L-2205": {
        "group": "wind-asce",
        "slug": "l-2205-asce-dome-cladding",
        "guidance": (
            "Use this for panels and fasteners on a dome with a circular base in a US project. Take the "
            "velocity pressure at the top of the dome from L-2007. It is part of the hosted service."
        ),
    },
    "mechanical/L-2206": {
        "group": "wind-asce",
        "slug": "l-2206-asce-tall-building-cladding",
        "guidance": (
            "Use this for curtain walls, windows and roofing of a building higher than 60 ft in a US "
            "project. Take the velocity pressures at roof height and at the component from L-2007. Lower "
            "buildings are in L-2202 and L-2203. It is part of the hosted service."
        ),
    },
    "mechanical/L-2208": {
        "group": "wind-asce",
        "slug": "l-2208-asce-parapet-cladding",
        "guidance": (
            "Use this for the panels and fasteners of a parapet in a US project. Take the velocity pressure "
            "at the top of the parapet from L-2007. The loads of the parapet on the main frame are in "
            "L-2104. It is part of the hosted service."
        ),
    },
    "mechanical/L-2213": {
        "group": "wind-asce",
        "slug": "l-2213-asce-cladding-set",
        "guidance": (
            "Use this to go from wind speed, building size and position of a window, girt, purlin or "
            "fastener to its design wind pressure in one call. It finds the zone, the effective wind area "
            "and the figure. For a given zone use L-2202, L-2203 or L-2206. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-3108": {
        "group": "wind-eurocode",
        "slug": "l-3108-en-vault-dome",
        "guidance": (
            "Use this for a barrel roof, an arched hall or a dome in Eurocode countries. Take the velocity "
            "pressure at height h + f from L-3005 and the walls from L-3101. Add the internal pressure with "
            "L-3109. It is part of the hosted service."
        ),
    },
    "mechanical/L-3112": {
        "group": "wind-eurocode",
        "slug": "l-3112-en-building-wind-set",
        "guidance": (
            "Use this to get wall and roof pressures, the total wind force, friction, overturning moment and "
            "uplift of a whole building to Eurocode in one call. Run it for both wind directions. Pressures "
            "of all zones are in L-3101, L-3103 and L-3105. It is part of the hosted service."
        ),
    },
    "mechanical/L-3211": {
        "group": "wind-eurocode",
        "slug": "l-3211-en-lattice-scaffold",
        "guidance": (
            "Use this for trusses, lattice masts, bridges for pipes and scaffolds in Eurocode countries. "
            "Take the velocity pressure from L-3005 and the end-effect factor from L-3213. A single member "
            "is in L-3206 or L-3208. It is part of the hosted service."
        ),
    },
    "mechanical/L-5018": {
        "group": "snow-asce",
        "slug": "l-5018-asce-roof-snow-set",
        "guidance": (
            "Use this to get balanced, unbalanced, drift, sliding and rain-on-snow loads of a roof in a US "
            "project in one call. Give the step to add a lower roof. The ground snow load comes from the "
            "map. Single rules are in L-5002, L-5008, L-5010 and L-5013. It is part of the hosted service."
        ),
    },
    "mechanical/L-6011": {
        "group": "seismic-asce",
        "slug": "l-6011-site-specific-spectrum",
        "guidance": (
            "Use this when a ground motion study gives its own spectra for the site and you need S_DS and "
            "S_D1 for design after ASCE 7. The general procedure without a study is in L-6003. Scaling of "
            "ground motions is in L-6215. It is part of the hosted service."
        ),
    },
    "mechanical/L-6215": {
        "group": "seismic-asce",
        "slug": "l-6215-response-history-rules",
        "guidance": (
            "Use this for a linear response history analysis under ASCE 7: the scale factor of the ground "
            "motions, and the design values from the results of each motion. The Chinese rules are in "
            "L-8117. The site spectrum is in L-6011. It is part of the hosted service."
        ),
    },
    "mechanical/L-6216": {
        "group": "seismic-asce",
        "slug": "l-6216-seismic-isolation",
        "guidance": (
            "Use this for a building on isolators under ASCE 7: displacement of the isolators and the shear "
            "below and above them. Take S_DS and S_D1 from L-6003 or L-6011. Repeat with the stiffness and "
            "damping at the displacement that comes out. It is part of the hosted service."
        ),
    },
    "mechanical/L-6217": {
        "group": "seismic-asce",
        "slug": "l-6217-soil-structure-interaction",
        "guidance": (
            "Use this to reduce the base shear of L-6104 for a building on flexible soil, or to get its "
            "longer period. Give the stiffness of the foundation, or the shear wave velocity for a mat on "
            "the soil surface. It is part of the hosted service."
        ),
    },
    "mechanical/L-9009": {
        "group": "load-dynamics",
        "slug": "l-9009-damping-ratio-table",
        "guidance": (
            "Use this to find a damping ratio for wind, earthquake or floor vibration in European, Chinese "
            "or Indian codes. Send part of the name first, such as EN wind or GB 50191, to get the names in "
            "the table. Use the value in L-9005 or L-9001. It is part of the hosted service."
        ),
    },
    "mechanical/L-9104": {
        "group": "load-accidental",
        "slug": "l-9104-surface-explosion-blast-wave",
        "guidance": (
            "Use this for the blast wave that a building must resist, from the TNT mass of the design "
            "explosion and its distance. The loads on the faces of a building are in L-9108, the dynamic "
            "factor of a member is in L-9006, and gas explosions inside a room are in L-9103. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-9108": {
        "group": "load-accidental",
        "slug": "l-9108-blast-loads-on-building",
        "guidance": (
            "Use this for blast resistant design of a closed rectangular building: front wall, roof or side "
            "wall strip, and rear wall. Give the TNT mass and distance, or the pressure and impulse of the "
            "design basis. The free wave alone is in L-9104. It is part of the hosted service."
        ),
    },
    "mechanical/L-1201": {
        "group": "load-basis",
        "slug": "l-1201-asce-floor-live-loads",
        "guidance": (
            "Use this to get the least uniform and concentrated floor live load of a room in a US project. "
            "Then reduce it for the influence area with L-1205. Roof live loads are in L-1208. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-1203": {
        "group": "load-basis",
        "slug": "l-1203-floor-live-loads",
        "guidance": (
            "Use this to pick the floor live load of a building in China. Choose the use of the room; for "
            "car parks and fire lanes also give the slab system and its short span. Then reduce the load for "
            "beams and columns with mechanical/L-1207. It is part of the hosted service."
        ),
    },
    "mechanical/L-2106": {
        "group": "wind-asce",
        "slug": "l-2106-asce-low-rise-pressures",
        "guidance": (
            "Use this for the frame of a building up to 60 ft high to get the wind pressure on each zone of "
            "walls and roof. Take the velocity pressure at mean roof height from L-2007. For total shear, "
            "uplift and torsion use L-2110. It is part of the hosted service."
        ),
    },
    "mechanical/L-2110": {
        "group": "wind-asce",
        "slug": "l-2110-asce-low-rise-forces",
        "guidance": (
            "Use this to get the total wind shear, uplift and torsional moment of a low-rise gable or flat "
            "roof building in one call. Take the velocity pressure at mean roof height from L-2007. The "
            "pressures of single zones are in L-2106. It is part of the hosted service."
        ),
    },
    "mechanical/L-2302": {
        "group": "wind-asce",
        "slug": "l-2302-asce-chimney-tank-force",
        "guidance": (
            "Use this for the wind force on a chimney, tank, stack or rooftop unit in a US project. Take the "
            "velocity pressure from L-2007 and the gust factor from L-2008 or L-2009. Split tall structures "
            "into parts and give the area of each part. It is part of the hosted service."
        ),
    },
    "mechanical/L-2303": {
        "group": "wind-asce",
        "slug": "l-2303-asce-open-sign-lattice",
        "guidance": (
            "Use this for the wind force on an open sign or a single plane lattice frame in a US project. "
            "For signs with less than 30 % openings use L-2301, and for trussed towers L-2304. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-4101": {
        "group": "wind-gb",
        "slug": "l-4101-open-roof-shape-coefficients",
        "guidance": (
            "Use this for sheds, canopies, petrol station roofs, domes, stay cables and fences in China. "
            "Open roofs feel pressure and suction in turn, so check both signs. Multiply the coefficient by "
            "the pressure in mechanical/L-4005. Enclosed buildings are in mechanical/L-4102. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-4102": {
        "group": "wind-gb",
        "slug": "l-4102-enclosed-roof-shape-coefficients",
        "guidance": (
            "Use this for factory halls and houses in China with walls on all sides. Choose the roof type "
            "and give the slope or the rise of the arch. A windward slope near 30 degrees can go either way, "
            "so check both signs. For purlins and cladding use mechanical/L-4006. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-4103": {
        "group": "wind-gb",
        "slug": "l-4103-tall-building-shape-coefficients",
        "guidance": (
            "Use this for the wind on tall buildings in China by the shape of the plan. The overall "
            "coefficient gives the total force, the face values give the pressure on each side. For all "
            "storeys of a rectangular building in one run use mechanical/L-4211. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-4104": {
        "group": "wind-gb",
        "slug": "l-4104-circular-section-shape-coefficients",
        "guidance": (
            "Use this for stacks, silos, tanks, poles and overhead pipes in China. Give the ribs or ladders "
            "as roughness, because they can double the coefficient. The local value at an angle is for ring "
            "bending of the shell. Check vortex shedding with mechanical/L-4205. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-4105": {
        "group": "wind-gb",
        "slug": "l-4105-truss-tower-shape-coefficients",
        "guidance": (
            "Use this for roof trusses, pipe bridges, signs and lattice towers in China. Measure the net "
            "area of the members of one face and the area inside the outline. Tubes catch less wind than "
            "angles. Transmission and TV towers follow GB 50135, see mechanical/L-4210. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/L-5201": {
        "group": "load-basis",
        "slug": "l-5201-china-city-climate-loads",
        "guidance": (
            "Use this first for any building in China to look up the wind pressure, snow pressure and air "
            "temperature of the city. Give the city in Chinese as the code prints it. Carry the wind "
            "pressure to mechanical/L-4005, the snow pressure to mechanical/L-5202 and the temperatures to "
            "mechanical/L-5402. It is part of the hosted service."
        ),
    },
    "mechanical/L-6003": {
        "group": "seismic-asce",
        "slug": "l-6003-asce-site-coefficients",
        "guidance": (
            "Use this to turn the mapped accelerations and the site class into the design values S_DS and "
            "S_D1. It replaces L-6004 when you do not have the site coefficients. The site class comes from "
            "L-6001. It is part of the hosted service."
        ),
    },
    "mechanical/L-6101": {
        "group": "seismic-asce",
        "slug": "l-6101-asce-system-factors",
        "guidance": (
            "Use this to look up R, the overstrength factor and C_d of a building system before the base "
            "shear in L-6104 or the full lateral force set in L-6112, and to check whether the system and "
            "height are allowed. Tanks, stacks and racks are in L-6401. It is part of the hosted service."
        ),
    },
    "mechanical/L-6112": {
        "group": "seismic-asce",
        "slug": "l-6112-equivalent-lateral-force-complete",
        "guidance": (
            "Use this for the whole equivalent lateral force procedure in one run, from S_DS, S_D1 and a "
            "storey table to shears, drifts and the P-delta check. Read R, C_d and the allowable drift from "
            "the tables of the standard. The single steps are in mechanical/L-6103, L-6104, L-6106, L-6109 "
            "and L-6110. It is part of the hosted service."
        ),
    },
    "mechanical/L-6214": {
        "group": "seismic-asce",
        "slug": "l-6214-modal-analysis-procedure",
        "guidance": (
            "Use this when the equivalent lateral force procedure is not permitted or too heavy, for example "
            "for tall frames with an even plan. The results already contain the factor that lifts the base "
            "shear to 85 percent of the static value. The static procedure is in mechanical/L-6112. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/L-6305": {
        "group": "seismic-asce",
        "slug": "l-6305-asce-equipment-factors",
        "guidance": (
            "Use this for equipment, piping, ducts and cable trays to look up a_p and R_p. Give S_DS and the "
            "height ratio as well to get the seismic force at once. For shallow anchors use L-6301. "
            "Partitions and ceilings are in L-6306. It is part of the hosted service."
        ),
    },
    "mechanical/L-6306": {
        "group": "seismic-asce",
        "slug": "l-6306-asce-architectural-factors",
        "guidance": (
            "Use this for partitions, parapets, cladding, ceilings and signs to look up a_p and R_p. Give "
            "S_DS and the height ratio as well to get the seismic force at once. Equipment and piping are in "
            "L-6305. It is part of the hosted service."
        ),
    },
    "mechanical/L-6401": {
        "group": "seismic-asce",
        "slug": "l-6401-asce-nonbuilding-factors",
        "guidance": (
            "Use this to look up R, the overstrength factor and C_d of a tank, vessel, stack, tower, rack or "
            "sign before the base shear in L-6402. Building systems are in L-6101. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-7113": {
        "group": "seismic-eurocode",
        "slug": "l-7113-modal-response-spectrum",
        "guidance": (
            "Use this for buildings in Europe whose period is too long for the lateral force method or that "
            "are irregular over the height. Leave out modes_used to combine all modes. Multiply the results "
            "by the torsion factor of mechanical/L-7106. The simpler method is in mechanical/L-7116. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/L-7114": {
        "group": "seismic-eurocode",
        "slug": "l-7114-pushover-target-displacement",
        "guidance": (
            "Use this after a pushover analysis to find how far the building moves in the design earthquake. "
            "Give the curve up to about 1.5 times the expected displacement and run it for both lateral load "
            "patterns. Then check the member rotations of your model at that displacement. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/L-7116": {
        "group": "seismic-eurocode",
        "slug": "l-7116-lateral-force-complete",
        "guidance": (
            "Use this for regular buildings in Europe when you want the lateral force method in one run: "
            "from ground type and storey table to forces, shears, drifts and both checks. The single steps "
            "are in mechanical/L-7104, L-7105, L-7110 and L-7111. Above the period limit use "
            "mechanical/L-7113. It is part of the hosted service."
        ),
    },
    "mechanical/L-8001": {
        "group": "seismic-gb",
        "slug": "l-8001-china-town-seismic-intensity",
        "guidance": (
            "Use this first for any seismic design in China to look up the intensity, the design basic "
            "acceleration and the earthquake group of the town. If you do not know the exact name, pass a "
            "part of it, and the reply lists the towns that contain it. Add the site class to get the "
            "characteristic period as well. It is part of the hosted service."
        ),
    },
    "mechanical/L-8110": {
        "group": "seismic-gb",
        "slug": "l-8110-elastoplastic-drift",
        "guidance": (
            "Use this to check that a concrete frame in China does not collapse in the rare earthquake. Get "
            "the shear capacity of every storey from the actual reinforcement and characteristic strengths. "
            "A storey much weaker than its neighbours gets up to 1.5 times the drift. The elastic check in "
            "the frequent earthquake is in mechanical/L-8113. It is part of the hosted service."
        ),
    },
    "mechanical/L-8113": {
        "group": "seismic-gb",
        "slug": "l-8113-modal-response-spectrum",
        "guidance": (
            "Use this for buildings above 40 m or with uneven stiffness in China, where the base shear "
            "method no longer applies. Leave out modes_used to combine all modes. The storey values are in "
            "the message storey_values. For regular low buildings mechanical/L-8115 is enough. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-8116": {
        "group": "seismic-gb",
        "slug": "l-8116-seismic-grade",
        "guidance": (
            "Use this at the start of a design in China to find the seismic grade that sets the detailing. "
            "Grade 1 is the strictest. Give the local intensity; the step up for key buildings is made for "
            "you. Close to a height limit decide the grade with the regularity and the ground. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-3101": {
        "group": "wind-eurocode",
        "slug": "l-3101-building-wall-pressure",
        "guidance": (
            "Use this for wind on the walls of a rectangular building in Eurocode countries: cladding and "
            "fixings from the zones A to E, the frame from net_coefficient. The velocity pressure comes from "
            "mechanical/L-3005 at the reference heights of mechanical/L-3110. For one-storey sheds do not "
            "add the correlation factor twice, net_coefficient already has it. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-3103": {
        "group": "wind-eurocode",
        "slug": "l-3103-flat-roof-pressure",
        "guidance": (
            "Use this for flat roofs up to a pitch of 5° in Eurocode countries: roofing, ballast, fixings "
            "and solar panels need the zones, purlins and beams the area they carry. A parapet lowers the "
            "suction at the edges. Check zone I with suction and with pressure. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-3104": {
        "group": "wind-eurocode",
        "slug": "l-3104-monopitch-roof-pressure",
        "guidance": (
            "Use this for single-slope roofs in Eurocode countries. Run it for all three wind directions: "
            "wind on the high eave often gives the largest suction. Below 5° take mechanical/L-3103. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/L-3105": {
        "group": "wind-eurocode",
        "slug": "l-3105-duopitch-roof-pressure",
        "guidance": (
            "Use this for gable and trough roofs in Eurocode countries, with wind across and along the "
            "ridge. For the frame combine the suction or pressure of the windward face with that of the "
            "leeward face, four cases in all. For rows of such roofs go on with mechanical/L-3107. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/L-3106": {
        "group": "wind-eurocode",
        "slug": "l-3106-hipped-roof-pressure",
        "guidance": (
            "Use this for hipped roofs in Eurocode countries. Run it once for wind on the long side with the "
            "pitch of that face and once for wind on the hip end with the pitch of the hip. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/L-3201": {
        "group": "wind-eurocode",
        "slug": "l-3201-canopy-roof-wind",
        "guidance": (
            "Use this for roofs without walls in Eurocode countries: petrol stations, carports, platform "
            "roofs, open barns. Take a blockage of 0 when nothing stands below and 1 for goods stacked to "
            "the eaves; check both when the use may change. Uplift usually governs the foundations. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/L-3202": {
        "group": "wind-eurocode",
        "slug": "l-3202-free-standing-wall-wind",
        "guidance": (
            "Use this for garden walls, noise barriers, site hoardings and parapets in Eurocode countries. "
            "The end of the wall gets much more wind than the middle, a return corner reduces this. For "
            "signboards on posts take mechanical/L-3203. It is part of the hosted service."
        ),
    },
    "mechanical/L-3207": {
        "group": "wind-eurocode",
        "slug": "l-3207-polygonal-pole-wind",
        "guidance": (
            "Use this for lighting columns, masts and poles with 5 to 18 sides in Eurocode countries. Take "
            "the end-effect factor from mechanical/L-3213. Set smooth_rounded only for galvanised or painted "
            "poles with rounded corners. For round poles take mechanical/L-3208. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-3302": {
        "group": "wind-eurocode",
        "slug": "l-3302-cscd-procedure-1",
        "guidance": (
            "Use this for buildings above 15 m, chimneys and towers that do not meet the simple conditions "
            "of mechanical/L-3301. Multiply the peak pressures or the wind force by structural_factor. Take "
            "the damping from Annex F of the code; less damping gives more resonance. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/L-3303": {
        "group": "wind-eurocode",
        "slug": "l-3303-cscd-procedure-2",
        "guidance": (
            "Use this when the National Annex asks for procedure 2, or to check mechanical/L-3302: both "
            "differ by about 5 % at most. Choose parabolic over the height for chimneys and linear for "
            "buildings. It is part of the hosted service."
        ),
    },
    "mechanical/L-3307": {
        "group": "wind-eurocode",
        "slug": "l-3307-vortex-amplitude-approach-2",
        "guidance": (
            "Use this for steel chimneys and masts whose critical velocity is reached, above all in cold "
            "regions with calm, layered air. A Scruton number below 4π·K_a means large movements: add a "
            "damper or mass. Approach 1 is mechanical/V-6307. It is part of the hosted service."
        ),
    },
    "mechanical/L-4202": {
        "group": "wind-gb",
        "slug": "l-4202-mode-shape-coefficients",
        "guidance": (
            "Use this to get the mode shape value for mechanical/L-4201 and L-4205 before a dynamic analysis "
            "exists. With a finished analysis take its mode shapes instead. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-4206": {
        "group": "wind-gb",
        "slug": "l-4206-cross-wind-tall-building",
        "guidance": (
            "Use this for tall rectangular buildings, about 150 m and higher or slender above 5, where the "
            "wind load across the wind can exceed the load along it. Get the period from a dynamic analysis. "
            "Cut corners lower the load. It is part of the hosted service."
        ),
    },
    "mechanical/L-4207": {
        "group": "wind-gb",
        "slug": "l-4207-torsional-wind-load",
        "guidance": (
            "Use this for tall buildings with a deep plan, D/B of 1.5 and more. Run it first without "
            "spectrum_energy_factor to get the reduced frequency, read F_T from Figure H.3.4 of the code and "
            "run it again. The torque goes into load case 3 of mechanical/L-4208. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/L-4211": {
        "group": "wind-gb",
        "slug": "l-4211-building-wind-loads",
        "guidance": (
            "Use this to get the wind forces of a whole building in China in one run, ready for the frame "
            "model. The forces of all floors are in the message floor_forces. A plain rectangular tall "
            "building has a shape coefficient of about 1.3 (JGJ 3). Single steps are in mechanical/L-4201 "
            "and L-4005. It is part of the hosted service."
        ),
    },
    "mechanical/L-8115": {
        "group": "seismic-gb",
        "slug": "l-8115-base-shear-complete",
        "guidance": (
            "Use this for regular buildings up to 40 m in China when you want the whole base shear method in "
            "one run: from site data and storey table to forces, shears and drifts. The single steps are in "
            "mechanical/L-8003, L-8004, L-8005 and L-8101. It is part of the hosted service."
        ),
    },
    "mechanical/L-9004": {
        "group": "load-dynamics",
        "slug": "l-9004-shear-building-modes",
        "guidance": (
            "Use this for the periods of a frame building before a full model exists, and as input for a "
            "modal response spectrum analysis: combine the modes with mechanical/L-9010. Take at least the "
            "number of modes in modes_for_90_percent. It is part of the hosted service."
        ),
    },
    "mechanical/L-9007": {
        "group": "load-dynamics",
        "slug": "l-9007-record-response-spectrum",
        "guidance": (
            "Use this to compare a recorded or artificial earthquake with a design spectrum at one period. "
            "Run it at several periods for the whole curve. For rules on choosing records in China see "
            "mechanical/L-8117. It is part of the hosted service."
        ),
    },
    "mechanical/L-1002": {
        "group": "load-basis",
        "slug": "l-1002-en-consequence-class",
        "featured_case": "L-1002-V1",
        "guidance": ("Use this to choose the consequences class of a structure and the factor on its partial factors."),
        "formulas_latex": [
            r"K_{FI} = 0.9,\ 1.0,\ 1.1\ \text{for CC1, CC2, CC3}",
            r"\beta_{50} = 3.3,\ 3.8,\ 4.3; \quad \beta_1 = 4.2,\ 4.7,\ 5.2",
            r"P_f = \Phi(-\beta)",
        ],
    },
    "mechanical/L-1003": {
        "group": "load-basis",
        "slug": "l-1003-gb-importance-life-factors",
        "featured_case": "L-1003-V3",
        "guidance": (
            "Use this at the start of a design to Chinese codes for the two factors that depend on how "
            "important the structure is and how long it must last: γ0 multiplies the design load effect, γL "
            "multiplies the floor and roof live load. Choose the safety class and give the design working "
            "life; lives between 5, 50 and 100 years are interpolated. Wind and snow are not adjusted with "
            "γL: use the returned return period with mechanical/L-1006. The values are the least the code "
            "allows; a client may ask for more."
        ),
        "formulas_latex": [
            r"\gamma_0 = 1.1,\ 1.0,\ 0.9 \quad \text{(safety class I, II, III; persistent, transient)}",
            r"\gamma_0 = 1.0 \quad \text{(accidental, seismic)}",
            r"\gamma_L = 0.9,\ 1.0,\ 1.1 \quad (T_L = 5,\ 50,\ 100\ \text{years, linear between})",
        ],
    },
    "mechanical/L-1004": {
        "group": "seismic-gb",
        "slug": "l-1004-gb-protection-category",
        "featured_case": "L-1004-V1",
        "guidance": (
            "Use this first for earthquake design in China, to fix the intensity for measures, details and actions."
        ),
        "formulas_latex": [
            r"\text{measures: } I_m = I_0 + 1 \text{ (special, key)}, \ I_m = I_0 \text{ (standard, moderate)}",
            r"\text{details, site class I: } I_d = I_0 \text{ (special, key)}, \ \max(6,\ I_0 - 1) \text{ (standard)}; \ \text{otherwise } I_d = I_m",
            r"\text{actions: } I_a = I_0 \text{; special: approved safety evaluation, above } I_0",
            r"\text{urban bridges: } \gamma_I \ge 2.0,\ 1.7,\ 1.3,\ 1.0",
        ],
    },
    "mechanical/L-1005": {
        "group": "load-basis",
        "slug": "l-1005-return-period-exceedance-probability",
        "featured_case": "L-1005-V1",
        "guidance": (
            "Use this to move between the three ways a design event is described: its return period, its "
            "chance of being exceeded in one year, and its chance of being exceeded during the life of the "
            "structure. Give any one of them; add the design life to get the probability over that life, or "
            "to turn a statement such as 10 % in 50 years into a return period. It answers how likely the "
            "event is, not how large the load is: for the size of a wind or snow load at another return "
            "period use mechanical/L-1006."
        ),
        "formulas_latex": [
            r"p = \frac{1}{T}",
            r"P_n = 1 - (1 - p)^{n}",
            r"T = \frac{1}{1 - (1 - P_n)^{1/n}}",
        ],
    },
    "mechanical/L-1006": {
        "group": "load-basis",
        "slug": "l-1006-wind-snow-return-period",
        "featured_case": "L-1006-V1",
        "guidance": (
            "Use this when the design needs a wind or snow value for a return period other than 50 years: a "
            "100-year value for a sensitive structure, or a shorter period for a temporary one. With "
            "gb_50009 give the 10-year and 100-year pressures of the site from the city table of the code "
            "and the target return period. With en_1991_1_4 give the return period or the annual "
            "probability and it returns c_prob for the basic wind velocity; square it for pressures, which "
            "is also returned. The site values themselves are not looked up here."
        ),
        "formulas_latex": [
            r"x_R = x_{10} + (x_{100} - x_{10}) \left( \frac{\ln R}{\ln 10} - 1 \right)",
            r"c_{prob} = \left( \frac{1 - K \ln(-\ln(1 - p))}{1 - K \ln(-\ln 0.98)} \right)^{n}",
            r"p = \frac{1}{R}",
        ],
    },
    "mechanical/L-1007": {
        "group": "load-basis",
        "slug": "l-1007-en-execution-return-period",
        "featured_case": "L-1007-V1",
        "guidance": (
            "Use this for wind, snow and temperature on a structure that is still being built or that is temporary."
        ),
        "formulas_latex": [
            r"R = 2,\ 5,\ 10,\ 50\ \text{years for}\ \le 3\ \text{days},\ \le 3\ \text{months},\ \le 1\ \text{year},\ > 1\ \text{year}",
            r"p = \dfrac{1}{R}",
            r"c_{prob} = \left[\dfrac{1 - K \ln(-\ln(1 - p))}{1 - K \ln(-\ln 0.98)}\right]^n, \quad K = 0.2,\ n = 0.5",
            r"v_{b,exe} = c_{prob}\, v_b \ge v_{min}\ \text{for}\ \le 3\ \text{months}",
        ],
    },
    "mechanical/L-1008": {
        "group": "load-basis",
        "slug": "l-1008-representative-values",
        "featured_case": "L-1008-V1",
        "guidance": ("Use this to reduce a characteristic variable load before a load combination."),
        "formulas_latex": [
            r"\text{combination value} = \psi_0 Q_k",
            r"\text{frequent value} = \psi_1 Q_k",
            r"\text{quasi-permanent value} = \psi_2 Q_k",
        ],
    },
    "mechanical/L-1010": {
        "group": "load-india",
        "slug": "l-1010-nbc-load-combinations",
        "featured_case": "L-1010-V1",
        "guidance": (
            "Use this for the governing factored effect on a member in Canada. Enter the unfactored effect "
            "of each load, such as an axial force or a moment, with one sign convention. The number tells "
            "the case of the table; 10 is added for the crane table."
        ),
        "formulas_latex": [
            r"1: \quad 1.4 D",
            r"2: \quad (1.25 D \text{ or } 0.9 D) + 1.5 L + (0.7 S \text{ or } 0.3 W)",
            r"3: \quad (1.25 D \text{ or } 0.9 D) + 1.0 S + (1.0 L \text{ or } 0.3 W)",
            r"4: \quad (1.25 D \text{ or } 0.9 D) + 1.0 W + (0.5 L \text{ or } 0.35 S)",
            r"5: \quad 1.0 D + 1.0 E + 0.5 L + 0.15 S",
            r"11: \quad (1.25 D \text{ or } 0.9 D) + 1.5 C + 1.0 L + (0.7 S \text{ or } 0.3 W)",
            r"12: \quad (1.25 D \text{ or } 0.9 D) + 1.5 L + 1.0 C + (0.7 S \text{ or } 0.3 W)",
            r"13: \quad (1.25 D \text{ or } 0.9 D) + 1.0 S + 1.0 C + 1.0 L",
            r"14: \quad (1.25 D \text{ or } 0.9 D) + 1.0 W + 1.0 C + 0.5 L",
            r"15: \quad (1.25 D \text{ or } 0.9 D) + C_7",
            r"16: \quad 1.0 D + 1.0 E + 1.0 C_d + 0.5 L + 0.15 S",
            r"\alpha_s = 1.5, \quad 1 + \dfrac{0.6}{h_s} \ge 1.25 \ (h_s > 1.2 \text{ m})",
            r"\text{companion } L_s: +0.5, \quad 1.5 H \text{ in } 2 \text{ to } 4,\ 11 \text{ to } 15",
        ],
    },
    "mechanical/L-1102": {
        "group": "load-basis",
        "slug": "l-1102-layered-dead-load",
        "featured_case": "L-1102-V1",
        "guidance": ("Use this for the dead load of a floor, roof or wall that is built up of several layers."),
        "formulas_latex": [
            r"g = \sum t_i \gamma_i + g_a",
            r"g_p = \dfrac{g}{\cos\alpha}",
            r"G = g_p A",
            r"G_w = g h_w",
        ],
    },
    "mechanical/L-1104": {
        "group": "load-basis",
        "slug": "l-1104-equipment-weights",
        "featured_case": "L-1104-V1",
        "guidance": ("Use this for the loads of a vessel, tank or pipe on its support, structure or foundation."),
        "formulas_latex": [
            r"m_o = \sum f V \rho, \quad m_t = \rho_t \sum V",
            r"G_o = g \left(\sum m_e + \sum m_i + m_o\right)",
            r"G_t = g \left(\sum m_e + s_i \sum m_i + m_t\right)",
            r"G_e = g \left(\sum m_e + \sum m_i\right), \quad G_{er} = g \sum m_e",
        ],
    },
    "mechanical/L-1107": {
        "group": "load-basis",
        "slug": "l-1107-tributary-load-transfer",
        "featured_case": "L-1107-V1",
        "guidance": (
            "Use this to pass a slab area load to its edge beams: triangles on the short beams, trapezoids on the long beams, with the uniform loads that give the same fixed-end moments."
        ),
        "formulas_latex": [
            r"p = q l_x/2, \quad W_y = p(2l_y - l_x)/2, \quad W_x = p\,l_x/2",
            r"q_{e,x} = \tfrac{5}{8}p, \quad q_{e,y} = (1 - 2\alpha^2 + \alpha^3)p, \ \alpha = l_x/(2l_y)",
        ],
    },
    "mechanical/L-1108": {
        "group": "load-basis",
        "slug": "l-1108-column-load-takedown",
        "featured_case": "L-1108-V1",
        "guidance": ("Use this for the axial load of a column or footing that carries several floors."),
        "formulas_latex": [
            r"\sum Q_{red} = \sum Q - (1 - \alpha_n) \sum s_i Q_i",
            r"N_k = \sum G + \sum Q_{red}",
            r"N_d = \gamma_G \sum G + \gamma_Q \sum Q_{red}",
        ],
    },
    "mechanical/L-1202": {
        "group": "load-basis",
        "slug": "l-1202-en-floor-imposed-load",
        "featured_case": "L-1202-V1",
        "guidance": (
            "Use this for the recommended imposed floor loads of EN 1991-1-1 by use category, with the uniform allowance for light movable partitions. Check the National Annex of the project country."
        ),
        "formulas_latex": [
            r"q_k,\ Q_k\ \text{from Tables 6.2, 6.4 (recommended values)}",
            r"q_p = 0.5,\ 0.8,\ 1.2\ \text{kN/m}^2\ \text{for partitions} \le 1,\ \le 2,\ \le 3\ \text{kN/m}",
        ],
    },
    "mechanical/L-1204": {
        "group": "load-basis",
        "slug": "l-1204-gb-equivalent-load",
        "featured_case": "L-1204-V1",
        "guidance": (
            "Use this to turn a machine or a stack of goods into a uniform live load for a floor slab or secondary beam."
        ),
        "formulas_latex": [
            r"b_{cx} = b_{tx} + 2 s + h, \quad b_{cy} = b_{ty} + 2 s + h",
            r"b_{cx} \ge b_{cy}\text{: } b = b_{cy} + 0.7 l\ (b_{cy} \le 0.6 l),\ \text{else } 0.6 b_{cy} + 0.94 l",
            r"b_{cx} < b_{cy}\text{: } b = \tfrac{2}{3} b_{cy} + 0.73 l\ (b_{cy} \le 2.2 l),\ \text{else } b_{cy}",
            r"\text{free edge: } b' = \dfrac{b}{2} + d; \quad \text{second load: } b' = \dfrac{b}{2} + \dfrac{e}{2}; \quad \text{cantilever: } b = b_{cy} + 2 x",
            r"F_n = \mu_d F - q_o b_{tx} b_{ty}, \quad M = \dfrac{F_n l}{4}\left(1 - \dfrac{b_{cx}}{2 l}\right); \quad \text{cantilever: } M = F_n x",
            r"q_e = \dfrac{8 M}{b' l^2}; \quad \text{cantilever: } q_e = \dfrac{2 M}{b' l^2}",
            r"\text{secondary beam: } q_e = \max\left(\dfrac{8 M_{max}}{s_b l^2},\ \dfrac{2 V_{max}}{s_b l}\right)",
        ],
    },
    "mechanical/L-1205": {
        "group": "load-basis",
        "slug": "l-1205-asce-live-load-reduction",
        "featured_case": "L-1205-V1",
        "guidance": (
            "Use this for the floor live load of a beam, column or slab with a large tributary area. Give the unreduced load of the occupancy."
        ),
        "formulas_latex": [
            r"L = L_o \left(0.25 + \dfrac{15}{\sqrt{K_{LL} A_T}}\right), \quad K_{LL} A_T \ge 400\ \text{ft}^2",
            r"L \ge 0.50 L_o\ \text{(one floor)}, \quad L \ge 0.40 L_o\ \text{(two or more)}",
            r"L_o > 100\ \text{lb/ft}^2 \text{ or garage: } L = 0.8 L_o\ \text{for two or more floors, else } L_o",
            r"\text{one-way slab: } A_T \le 1.5\, l^2",
            r"P_L = L A_T",
        ],
    },
    "mechanical/L-1206": {
        "group": "load-basis",
        "slug": "l-1206-en-imposed-load-reduction",
        "featured_case": "L-1206-V1",
        "guidance": (
            "Use this to reduce EN 1991-1-1 imposed loads for floor members with a large loaded area (αA) or for columns and walls under several storeys (αn). Give ψ0 from EN 1990 or its National Annex."
        ),
        "formulas_latex": [
            r"\alpha_A = \tfrac{5}{7}\psi_0 + A_0/A \le 1.0, \quad A_0 = 10\ \text{m}^2,\ \ge 0.6\ \text{for C, D}",
            r"\alpha_n = \dfrac{2 + (n-2)\psi_0}{n}, \quad n > 2",
        ],
    },
    "mechanical/L-1208": {
        "group": "load-basis",
        "slug": "l-1208-asce-roof-live-load",
        "featured_case": "L-1208-V1",
        "guidance": (
            "Use this for the maintenance live load of a roof member. Snow, rain and wind are separate loads."
        ),
        "formulas_latex": [
            r"L_r = 20 R_1 R_2\ \text{lb/ft}^2, \quad 12 \le L_r \le 20",
            r"R_1 = 1.2 - 0.001 A_t, \quad 0.6 \le R_1 \le 1.0",
            r"R_2 = 1.2 - 0.05 F, \quad 0.6 \le R_2 \le 1.0",
            r"F = 12 \tan\theta; \quad \text{arch or dome: } F = \dfrac{32 f}{l}",
            r"\text{promenade: } 60\ \text{lb/ft}^2; \quad \text{roof garden or assembly: } 100\ \text{lb/ft}^2",
        ],
    },
    "mechanical/L-1210": {
        "group": "load-basis",
        "slug": "l-1210-en-roof-imposed-load",
        "featured_case": "L-1210-V1",
        "guidance": (
            "Use this for roofs accessible only for maintenance (category H) and for helicopter landing roofs (category K) under EN 1991-1-1."
        ),
        "formulas_latex": [
            r"\text{H: } q_k = 0.4\ \text{kN/m}^2\ (A = 10\ \text{m}^2),\ Q_k = 1.0\ \text{kN};\ 1.5\ \text{kN on 50 mm square}",
            r"\text{K: } Q_k = 20\ \text{kN (HC1, 0.2 m)},\ 60\ \text{kN (HC2, 0.3 m)};\ \varphi = 1.40",
        ],
    },
    "mechanical/L-1214": {
        "group": "load-basis",
        "slug": "l-1214-vehicle-traffic-area-load",
        "featured_case": "L-1214-V1",
        "guidance": (
            "Use this for car park floors and vehicle lanes: GB 55001 Table 4.2.3 for cars and fire trucks by floor system and span, or EN 1991-1-1 categories F and G with the axle load."
        ),
        "formulas_latex": [
            r"\text{GB: car } 4.0,\ 5.5 - 0.5L,\ 2.5;\ \text{fire truck } 35.0,\ 50.0 - 5.0L,\ 20.0\ \text{kN/m}^2",
            r"\text{EN: F } q_k = 2.5,\ Q_k = 20\ \text{kN};\ \text{G } q_k = 5.0,\ Q_k = 90\ \text{kN};\ 1.80\ \text{m apart}",
        ],
    },
    "mechanical/L-1215": {
        "group": "load-basis",
        "slug": "l-1215-en-forklift-load",
        "featured_case": "L-1215-V1",
        "guidance": (
            "Use this for floors carrying forklifts: pick the class FL1 to FL6 and the tyre type to get the dynamic axle load, the wheel load and the horizontal braking load."
        ),
        "formulas_latex": [
            r"Q_{k,dyn} = \varphi Q_k, \quad \varphi = 1.40\ \text{(pneumatic)},\ 2.00\ \text{(solid)}",
            r"H = 0.30\, Q_k",
        ],
    },
    "mechanical/L-1218": {
        "group": "load-basis",
        "slug": "l-1218-pattern-live-load",
        "featured_case": "L-1218-V1",
        "guidance": (
            "Use this to find which spans of a continuous beam to load with imposed load for the largest span and support moments, compared with loading every span."
        ),
        "formulas_latex": [
            r"M_{i-1}L_i + 2M_i(L_i + L_{i+1}) + M_{i+1}L_{i+1} = -\dfrac{w_iL_i^3 + w_{i+1}L_{i+1}^3}{4}",
            r"w_j = \gamma_G g + \gamma_Q q\,p_j, \ p_j \in \{0, 1\}",
        ],
    },
    "mechanical/L-1219": {
        "group": "load-petro-gb",
        "slug": "l-1219-gb-petrochemical-platform-load",
        "featured_case": "L-1219-V1",
        "guidance": (
            "Use this for the live load on slabs, frame beams, columns and foundations of process structures and plant buildings."
        ),
        "formulas_latex": [
            r"q_d = \eta q_0, \quad Q = q_d A",
            r"\text{structure platforms: } \eta = 0.5 \text{ for main members}",
            r"\text{buildings, } A > 50\ \text{m}^2 \text{, operation: } \eta = 0.7",
            r"\text{maintenance: } \eta = 0.7 \ (q \le 10), \ q_d = \max(0.5 q,\ 7) \ (q > 10); \ \text{storage } 0.85",
            r"q_0 \ge 5.0,\ 3.0,\ 3.5,\ 2.0\ \text{kN/m}^2 \text{ (storage, laboratory, stairs, other)}",
        ],
    },
    "mechanical/L-1221": {
        "group": "load-india",
        "slug": "l-1221-nbc-live-load-reduction",
        "featured_case": "L-1221-V1",
        "guidance": (
            "Use this for the live load of a beam, column or footing in Canada. Give the specified load of "
            "the floor use and the tributary area. For columns that carry several floors of the same use, "
            "add the areas."
        ),
        "formulas_latex": [
            r"r = 0.3 + \sqrt{\dfrac{9.8}{A}} \quad (A > 20 \text{ m}^2)",
            r"r = 0.5 + \sqrt{\dfrac{20}{A}} \quad (A > 80 \text{ m}^2, \text{ storage, retail, garage, assembly} \ge 4.8 \text{ kPa})",
            r"r = 1 \quad (\text{assembly} < 4.8 \text{ kPa, minimum roof load, slabs})",
            r"L = r L_0, \quad P_L = L A",
        ],
    },
    "mechanical/L-1301": {
        "group": "load-basis",
        "slug": "l-1301-gb-active-earth-pressure",
        "featured_case": "L-1301-V1",
        "guidance": (
            "Use this for the active earth pressure on a retaining wall by GB 50007, with a sloping wall back or backfill, wall friction, cohesion and surcharge."
        ),
        "formulas_latex": [
            r"k_a = \dfrac{\sin(\alpha+\beta)}{\sin^2\alpha\,\sin^2(\alpha+\beta-\varphi-\delta)}\{k_q[\ldots] + 2\eta\sin\alpha\cos\varphi\cos(\alpha+\beta-\varphi-\delta) - 2\sqrt{\ldots}\}",
            r"k_q = 1 + \dfrac{2q}{\gamma h}\dfrac{\sin\alpha\cos\beta}{\sin(\alpha+\beta)}, \ \eta = \dfrac{2c}{\gamma h}; \quad E_a = \tfrac12\psi_a\gamma h^2 k_a",
        ],
    },
    "mechanical/L-1302": {
        "group": "load-basis",
        "slug": "l-1302-surcharge-wall-pressure",
        "featured_case": "L-1302-V1",
        "guidance": ("Use this for a basement or retaining wall with traffic, storage or a strip footing beside it."),
        "formulas_latex": [
            r"\text{uniform: } \sigma_h = K q, \quad P_q = K q H",
            r"\text{strip: } \sigma_h = m \dfrac{q}{\pi} [\beta - \sin\beta \cos(\theta_1 + \theta_2)], \quad \beta = \theta_2 - \theta_1, \quad \tan\theta_1 = \dfrac{a}{z}, \quad \tan\theta_2 = \dfrac{a + b}{z}",
            r"\text{strip: } P_q = m \dfrac{q H}{\pi} \left[\arctan\dfrac{a + b}{H} - \arctan\dfrac{a}{H}\right]",
            r"m = 2\ \text{(rigid wall)},\ 1\ \text{(flexible wall)}",
            r"M_q = P_q (H - z_P)",
        ],
    },
    "mechanical/L-1303": {
        "group": "load-basis",
        "slug": "l-1303-hydrostatic-uplift",
        "featured_case": "L-1303-V1",
        "guidance": (
            "Use this for the water pressure and buoyancy on a basement or tank below the water table and the uplift check with the ballast still needed."
        ),
        "formulas_latex": [
            r"p_w = \gamma_w h_w, \quad N_{w,k} = p_w A, \quad F_w = \gamma_w h_w^2/2",
            r"G_k/N_{w,k} \ge k_w = 1.05; \quad \Delta G = \max(0,\ k_w N_{w,k} - G_k)",
        ],
    },
    "mechanical/L-1304": {
        "group": "load-basis",
        "slug": "l-1304-en-silo-wall-pressure",
        "featured_case": "L-1304-V1",
        "guidance": ("Use this for the wall of a silo or bin for grain, cement, coal or another bulk solid."),
        "formulas_latex": [
            r"z_o = \dfrac{A / U}{K \mu}, \quad \dfrac{A}{U} = \dfrac{d_c}{4}",
            r"p_{ho} = \gamma K z_o",
            r"\text{slender: } Y = 1 - e^{-z / z_o}, \quad z_V = z_o Y",
            r"\text{squat: } Y = 1 - \left[\dfrac{z - h_o}{z_o - h_o} + 1\right]^n, \quad n = -(1 + \tan\varphi_r)\left(1 - \dfrac{h_o}{z_o}\right), \quad h_o = \dfrac{d_c \tan\varphi_r}{6}\ \text{or}\ \dfrac{d_c \tan\varphi_r}{4}",
            r"\text{squat: } z_V = h_o - \dfrac{1}{n + 1} \left[z_o - h_o - \dfrac{(z + z_o - 2 h_o)^{n+1}}{(z_o - h_o)^n}\right]",
            r"p_{hf} = p_{ho} Y, \quad p_{wf} = \mu p_{hf}, \quad p_{vf} = \gamma z_V, \quad n_{z,f} = \mu p_{ho} (z - z_V)",
            r"p_{he} = C_h p_{hf}, \quad p_{we} = C_w p_{wf}, \quad n_{z,e} = C_w n_{z,f}",
            r"\text{class 2, 3: } C_h = 1 + 0.15 C_S, \quad C_w = 1 + 0.10 C_S, \quad C_S = \dfrac{h_c}{d_c} - 1, \quad 0 \le C_S \le 1",
        ],
    },
    "mechanical/L-1305": {
        "group": "load-basis",
        "slug": "l-1305-asce-rain-load",
        "featured_case": "L-1305-V1",
        "guidance": ("Use this for a roof with parapets, where water can collect when the primary drains are blocked."),
        "formulas_latex": [
            r"R = 5.2 (d_s + d_h)\ \text{lb/ft}^2\ \text{(in.)}",
            r"R_s = 5.2\, d_s",
            r"d = d_s + d_h",
            r"Q = A i",
        ],
    },
    "mechanical/L-1309": {
        "group": "load-basis",
        "slug": "l-1309-seismic-active-pressure",
        "featured_case": "L-1309-V1",
        "guidance": ("Use this for a retaining wall that can move, in a seismic area."),
        "formulas_latex": [
            r"\tan\psi = \dfrac{k_h}{1 - k_v}",
            r"K_{AE} = \dfrac{\cos^2(\varphi - \theta - \psi)}{\cos\psi \cos^2\theta \cos(\delta + \theta + \psi) \left[1 + \sqrt{\dfrac{\sin(\varphi + \delta) \sin(\varphi - \beta - \psi)}{\cos(\delta + \theta + \psi) \cos(\beta - \theta)}}\right]^2}",
            r"P_{AE} = \tfrac{1}{2} \gamma H^2 (1 - k_v) K_{AE}",
            r"P_A = \tfrac{1}{2} \gamma H^2 K_A, \quad K_A = K_{AE}(\psi = 0)",
            r"\Delta P_{AE} = P_{AE} - P_A",
            r"h_{AE} = \dfrac{P_A H / 3 + \Delta P_{AE}\, \eta_h H}{P_{AE}}",
        ],
    },
    "mechanical/L-1310": {
        "group": "load-india",
        "slug": "l-1310-is-1893-reservoir-pressure",
        "featured_case": "L-1310-V1",
        "guidance": (
            "Use this for the extra water pressure on dams, intake walls and other rigid walls that hold back a reservoir."
        ),
        "formulas_latex": [
            r"C_s = \dfrac{C_m}{2} \left[\dfrac{y}{h}\left(2 - \dfrac{y}{h}\right) + \sqrt{\dfrac{y}{h}\left(2 - \dfrac{y}{h}\right)}\right]",
            r"p = C_s \alpha_h w h",
            r"V_h = 0.726 p y, \quad M_h = 0.299 p y^2, \quad h_p = \dfrac{M_h}{V_h}",
            r"W_h = V_h \tan\theta",
        ],
    },
    "mechanical/L-2002": {
        "group": "wind-asce",
        "slug": "l-2002-asce-directionality-importance",
        "featured_case": "L-2002-V1",
        "guidance": ("Use this for K_d and I before the velocity pressure of ASCE 7-02."),
        "formulas_latex": [
            r"K_d = 0.85\ \text{(buildings, arched roofs, signs, lattice frames, triangular or rectangular towers)}",
            r"K_d = 0.90\ \text{(square)},\ 0.95\ \text{(hexagonal, round) chimneys and tanks}; \ 0.95\ \text{(other towers)}",
            r"I = 0.87,\ 1.00,\ 1.15,\ 1.15\ \text{(I to IV)}; \quad \text{category I, hurricane, } V > 100\ \text{mph: } 0.77",
            r"\text{other load combinations: } K_d = 1.0",
        ],
    },
    "mechanical/L-2003": {
        "group": "wind-asce",
        "slug": "l-2003-asce-exposure-category",
        "featured_case": "L-2003-V1",
        "guidance": ("Use this first for a wind load to ASCE 7, once for each wind direction."),
        "formulas_latex": [
            r"\text{B: } x_1 \ge \max(2630\ \text{ft},\ 10 h); \quad 1500\ \text{ft for } h \le 30\ \text{ft}",
            r"\text{D: } x_1 \ge \max(5000\ \text{ft},\ 10 h),\ \text{and inland up to } \max(660\ \text{ft},\ 10 h)",
            r"\text{C: all other cases}",
        ],
    },
    "mechanical/L-2004": {
        "group": "wind-asce",
        "slug": "l-2004-asce-topographic-factor",
        "featured_case": "L-2004-V1",
        "guidance": ("Use this for a building on or near a hill, ridge or escarpment. On level ground K_zt is 1.0."),
        "formulas_latex": [
            r"K_{zt} = (1 + K_1 K_2 K_3)^2",
            r"K_1 = k \dfrac{H}{L_h}",
            r"K_2 = 1 - \dfrac{x}{\mu L_h} \ge 0",
            r"K_3 = e^{-\gamma z / L_h}",
            r"\dfrac{H}{L_h} > 0.5\text{: } K_1 \text{ with } 0.5, \ L_h \to 2 H \text{ in } K_2, K_3",
        ],
    },
    "mechanical/L-2006": {
        "group": "wind-asce",
        "slug": "l-2006-asce-exposure-coefficient-kz",
        "featured_case": "L-2006-V6",
        "guidance": (
            "Use this to get K_z at a height, or K_h at the mean roof height, for an ASCE 7 wind "
            "calculation. Choose the edition the project is designed to, the exposure category of the site "
            "and the height. The two editions give nearly the same value near the ground; at height "
            "ASCE 7-22 is lower in Exposure B and C. Below 15 ft the value at 15 ft applies. The result is "
            "the K_z input of the velocity pressure, mechanical/L-2007."
        ),
        "formulas_latex": [
            r"K_z = c \left( \frac{z}{z_g} \right)^{2/\alpha}, \quad 15\ \text{ft} \le z \le z_g",
            r"c = 2.41\ \text{(ASCE 7-22)}, \quad c = 2.01\ \text{(ASCE 7-16)}",
        ],
    },
    "mechanical/L-2007": {
        "group": "wind-asce",
        "slug": "l-2007-asce-velocity-pressure",
        "featured_case": "L-2007-V1",
        "guidance": (
            "Use this for the velocity pressure q_z or q_h that every ASCE 7 wind pressure starts from. Give "
            "the basic wind speed for the risk category, K_z from mechanical/L-2006 and the edition. For "
            "ASCE 7-16 also give K_d, which is inside the velocity pressure in that edition; in ASCE 7-22 "
            "K_d is applied later with the pressure coefficients. K_zt is 1.0 on level ground. Give the "
            "ground elevation to take credit for thinner air at altitude; left out, K_e is 1.0."
        ),
        "formulas_latex": [
            r"q_z = 0.00256\, K_z K_{zt} K_e V^2 \quad \text{(lb/ft}^2\text{, V in mi/h), ASCE 7-22}",
            r"q_z = 0.00256\, K_z K_{zt} K_d K_e V^2 \quad \text{(lb/ft}^2\text{, V in mi/h), ASCE 7-16}",
            r"q_z = 0.00256\, K_z K_{zt} K_d V^2 I \quad \text{(lb/ft}^2\text{, V in mi/h), ASCE 7-02}",
            r"q_z = 0.613\, K_z K_{zt} K_e V^2 \quad \text{(N/m}^2\text{, V in m/s), SI form}",
            r"K_e = e^{-0.0000362\, z_e}, \quad z_e\ \text{in ft}",
        ],
    },
    "mechanical/L-2008": {
        "group": "wind-asce",
        "slug": "l-2008-asce-rigid-gust-factor",
        "featured_case": "L-2008-V1",
        "guidance": (
            "Use this for buildings with a natural frequency of at least 1 Hz, when 0.85 is not enough or too much."
        ),
        "formulas_latex": [
            r"z_e = \max(0.6 h,\ z_{min})",
            r"I_z = c \left(\dfrac{33}{z_e}\right)^{1/6}",
            r"L_z = \ell \left(\dfrac{z_e}{33}\right)^{\varepsilon}",
            r"Q = \sqrt{\dfrac{1}{1 + 0.63 \left(\dfrac{B + h}{L_z}\right)^{0.63}}}",
            r"G = 0.925\, \dfrac{1 + 1.7 \cdot 3.4\, I_z Q}{1 + 1.7 \cdot 3.4\, I_z}",
        ],
    },
    "mechanical/L-2009": {
        "group": "wind-asce",
        "slug": "l-2009-asce-flexible-gust-factor",
        "featured_case": "L-2009-V1",
        "guidance": ("Use this for tall or slender buildings with a natural frequency below 1 Hz."),
        "formulas_latex": [
            r"V_z = \bar{b} \left(\dfrac{z_e}{33}\right)^{\bar{\alpha}} V",
            r"N_1 = \dfrac{n_1 L_z}{V_z}, \quad R_n = \dfrac{7.47 N_1}{(1 + 10.3 N_1)^{5/3}}",
            r"R_l = \dfrac{1}{\eta} - \dfrac{1 - e^{-2\eta}}{2 \eta^2}; \quad \eta = \dfrac{4.6 n_1 h}{V_z},\ \dfrac{4.6 n_1 B}{V_z},\ \dfrac{15.4 n_1 L}{V_z}",
            r"R = \sqrt{\dfrac{1}{\beta} R_n R_h R_B (0.53 + 0.47 R_L)}",
            r"g_R = \sqrt{2 \ln(3600 n_1)} + \dfrac{0.577}{\sqrt{2 \ln(3600 n_1)}}",
            r"G_f = 0.925\, \dfrac{1 + 1.7 I_z \sqrt{3.4^2 Q^2 + g_R^2 R^2}}{1 + 1.7 \cdot 3.4\, I_z}",
        ],
    },
    "mechanical/L-2011": {
        "group": "wind-asce",
        "slug": "l-2011-asce-enclosure-classification",
        "featured_case": "L-2011-V1",
        "guidance": ("Use this before the internal pressure. List every wall with its openings."),
        "formulas_latex": [
            r"\text{open: } A_o \ge 0.8 A_g \text{ for every wall}",
            r"\text{partially enclosed: } A_o > 1.10 A_{oi},\ A_o > \min(0.37\ \text{m}^2,\ 0.01 A_g),\ \dfrac{A_{oi}}{A_{gi}} \le 0.20",
            r"A_{oi} = \sum A_o - A_o\ \text{(windward wall)}, \quad A_{gi} = \sum A_g - A_g",
            r"GC_{pi} = 0,\ \pm 0.55,\ \pm 0.18",
        ],
    },
    "mechanical/L-2012": {
        "group": "wind-asce",
        "slug": "l-2012-asce-internal-pressure",
        "featured_case": "L-2012-V1",
        "guidance": ("Use this for the internal pressure that is added to the external wind pressure of a building."),
        "formulas_latex": [
            r"GC_{pi} = 0,\ \pm 0.55 R_i,\ \pm 0.18",
            r"R_i = 0.5 \left(1 + \dfrac{1}{\sqrt{1 + \dfrac{V_i}{22800 A_{og}}}}\right) \le 1.0",
            r"p_i = \pm GC_{pi}\, q_i",
        ],
    },
    "mechanical/L-2013": {
        "group": "wind-asce",
        "slug": "l-2013-wind-averaging-period",
        "featured_case": "L-2013-V2",
        "guidance": (
            "Use this when a wind speed has another averaging time than the code or the supplier uses, such "
            "as a 1-minute typhoon speed against a 10-minute mean. The factors are for tropical cyclones. "
            "Give the period in which the speed is the highest of its kind."
        ),
        "formulas_latex": [
            r"V_{\tau,T_0} = G_{\tau,T_0} V_m",
            r"V' = V \dfrac{G'}{G}, \quad G = 1 \text{ where } \tau = T_0",
        ],
    },
    "mechanical/L-2015": {
        "group": "wind-asce",
        "slug": "l-2015-asce-wind-speed-editions",
        "featured_case": "L-2015-V1",
        "guidance": (
            "Use this when a product or an old report is rated by the other kind of wind speed. For the "
            "design itself take the speed from the map of the edition in force."
        ),
        "formulas_latex": [
            r"V_{asd} = V_{ult} \sqrt{0.6}",
            r"V_{eq} = \dfrac{V_{ult}}{\sqrt{1.6}} \quad \text{or} \quad V_{asd} \sqrt{1.6 I}",
            r"r_p = \left(\dfrac{V_{asd}}{V_{ult}}\right)^2 = 0.6",
            r"r_w = \dfrac{1.0 V_{ult}^2}{1.6 I V_{asd}^2}",
        ],
    },
    "mechanical/L-2101": {
        "group": "wind-asce",
        "slug": "l-2101-asce-wall-roof-pressure",
        "featured_case": "L-2101-V1",
        "guidance": ("Use this for the wall and flat roof pressures of the main frame, one height at a time."),
        "formulas_latex": [
            r"p = q G C_p - q_i\, GC_{pi}",
            r"C_p = 0.8\ \text{(windward)},\ -0.7\ \text{(side)},\ -0.5,\ -0.3,\ -0.2\ \text{(leeward, } L/B \le 1,\ 2,\ \ge 4)",
            r"\dfrac{h}{L} \le 0.5\text{: } C_p = -0.9\ (x \le h),\ -0.5\ (x \le 2 h),\ -0.3\ \text{(beyond)}",
            r"\dfrac{h}{L} \ge 1\text{: } C_p = -1.3\ (x \le h/2),\ -0.7\ \text{(beyond)}",
        ],
    },
    "mechanical/L-2102": {
        "group": "wind-asce",
        "slug": "l-2102-asce-arched-roof",
        "featured_case": "L-2102-V1",
        "guidance": ("Use this for arched roofs and barrel vaults with the wind across the arch."),
        "formulas_latex": [
            r"r = \dfrac{f}{L}",
            r"\text{elevated: } C_{p,w} = -0.9\ (r < 0.2),\ 1.5 r - 0.3\ (0.2 \le r < 0.3),\ 2.75 r - 0.7\ (0.3 \le r \le 0.6)",
            r"0.2 \le r \le 0.3\text{: also } C_{p,w} = 6 r - 2.1",
            r"\text{from the ground: } C_{p,w} = 1.4 r",
            r"C_{p,c} = -0.7 - r, \quad C_{p,l} = -0.5",
            r"p = q_h G C_p",
        ],
    },
    "mechanical/L-2104": {
        "group": "wind-asce",
        "slug": "l-2104-asce-parapet-overhang",
        "featured_case": "L-2104-V1",
        "guidance": ("Use this for the main frame of a building with parapets or roof overhangs."),
        "formulas_latex": [
            r"p_p = q\, GC_{pn}, \quad GC_{pn} = +1.8\ \text{(windward)},\ -1.1\ \text{(leeward)}",
            r"F_p = (1.8 + 1.1) q h_p, \quad M_p = \dfrac{1.8 q h_p^2}{2}",
            r"p_b = 0.8 G q, \quad p_t = G C_p q",
            r"p_u = p_b - p_t, \quad F_u = p_u l_o",
        ],
    },
    "mechanical/L-2105": {
        "group": "wind-asce",
        "slug": "l-2105-asce-wind-load-cases",
        "featured_case": "L-2105-V1",
        "guidance": ("Use this after the wall pressures to get the forces and torsion that the frame must resist."),
        "formulas_latex": [
            r"\text{case 1: } F_x = P_x B_x \ \text{or}\ F_y = P_y B_y",
            r"\text{case 2: } 0.75 F, \quad M_T = 0.75 P B e, \quad e = \pm 0.15 B",
            r"\text{case 3: } 0.75 F_x \ \text{and}\ 0.75 F_y",
            r"\text{case 4: } 0.563 F_x,\ 0.563 F_y, \quad M_T = 0.563 (P_x B_x e_x + P_y B_y e_y)",
        ],
    },
    "mechanical/L-2108": {
        "group": "wind-asce",
        "slug": "l-2108-asce-minimum-wind-load",
        "featured_case": "L-2108-V1",
        "guidance": (
            "Use this as the last check of a wind load to ASCE 7: small calculated loads are raised to the minimum."
        ),
        "formulas_latex": [
            r"p_{min} = 10\ \text{lb/ft}^2 = 0.479\ \text{kN/m}^2",
            r"F_d = \max(|p| A,\ p_{min} A)",
            r"\text{cladding: } p_d = \max(|p|,\ p_{min})",
        ],
    },
    "mechanical/L-2111": {
        "group": "wind-asce",
        "slug": "l-2111-wind-floor-forces",
        "featured_case": "L-2111-V1",
        "guidance": (
            "Use this to turn wall pressures of any wind code into floor forces, storey shears and diaphragm loads."
        ),
        "formulas_latex": [
            r"F_n = \dfrac{B}{2} \left[h_n (p_{w,n} + p_{l,n}) + h_{n+1} (p_{w,n+1} + p_{l,n+1})\right]",
            r"V_n = \sum_{i \ge n} F_i, \quad M_n = \sum_{i \ge n} F_i (z_i - z_{n-1})",
            r"M_0 = \sum F_i z_i, \quad V_0 = \sum F_i + \dfrac{B h_1 (p_{w,1} + p_{l,1})}{2}",
            r"w_n = \dfrac{F_n}{B}, \quad M_d = \dfrac{w_n L_d^2}{8}, \quad R_d = \dfrac{w_n L_d}{2}",
        ],
    },
    "mechanical/L-2201": {
        "group": "wind-asce",
        "slug": "l-2201-asce-effective-wind-area",
        "featured_case": "L-2201-V1",
        "guidance": (
            "Use this before reading the pressure coefficient GC_p of a girt, purlin, mullion, panel or fastener."
        ),
        "formulas_latex": [
            r"b_{eff} = \max\left(s,\ \dfrac{L}{3}\right)",
            r"A_{eff} = L\, b_{eff}",
            r"\text{fastener: } A_{f,eff} = \min(A_t,\ A_{eff})",
        ],
    },
    "mechanical/L-2212": {
        "group": "wind-asce",
        "slug": "l-2212-asce-edge-zone-width",
        "featured_case": "L-2212-V1",
        "guidance": ("Use this to lay out the edge, corner and end zones of a building up to 60 ft high."),
        "formulas_latex": [
            r"a = \min(0.1 b,\ 0.4 h), \quad b = \min(L, B)",
            r"a \ge \max(0.04 b,\ 3\ \text{ft})",
            r"\text{low-rise: } h \le 60\ \text{ft and } h \le b",
        ],
    },
    "mechanical/L-2301": {
        "group": "wind-asce",
        "slug": "l-2301-asce-sign-wall-force",
        "featured_case": "L-2301-V1",
        "guidance": ("Use this for billboards, signs and free-standing walls or fences without a roof."),
        "formulas_latex": [
            r"F = q_z G C_f A_f, \quad A_f = B s - A_o",
            r"h_c < 0.25 s\text{: } \dfrac{s}{B}; \quad \text{otherwise } \dfrac{\max(B, s)}{\min(B, s)}",
            r"e = 0.2 B, \quad T = F e",
            r"M = F \left(h_c + \dfrac{s}{2}\right)",
            r"\text{solid sign: } A_o < 0.3 B s",
        ],
    },
    "mechanical/L-2304": {
        "group": "wind-asce",
        "slug": "l-2304-asce-trussed-tower",
        "featured_case": "L-2304-V1",
        "guidance": ("Use this for each segment of a square or triangular lattice tower or mast."),
        "formulas_latex": [
            r"\varepsilon = \dfrac{A_{flat} + A_{round}}{A_g}",
            r"C_f = 4.0 \varepsilon^2 - 5.9 \varepsilon + 4.0\ \text{(square)}, \quad 3.4 \varepsilon^2 - 4.7 \varepsilon + 3.4\ \text{(triangle)}",
            r"k_r = 0.51 \varepsilon^2 + 0.57 \le 1.0, \quad k_d = 1 + 0.75 \varepsilon \le 1.2",
            r"F = q_z G C_f (A_{flat} + k_r A_{round}), \quad F_d = k_d F",
        ],
    },
    "mechanical/L-2305": {
        "group": "wind-asce",
        "slug": "l-2305-rooftop-equipment-wind",
        "featured_case": "L-2305-V1",
        "guidance": (
            "Use this for air handlers, chillers, fans and screens on a roof, to size the anchors. Take the "
            "velocity pressure at the mean roof height from mechanical/L-2007."
        ),
        "formulas_latex": [
            r"F_h = q_h (GC_r) A_f, \quad GC_r = 1.9",
            r"F_v = q_h (GC_r) A_r, \quad GC_r = 1.5",
            r"M = F_h e",
        ],
    },
    "mechanical/L-2404": {
        "group": "wind-asce",
        "slug": "l-2404-asce-along-wind-acceleration",
        "featured_case": "L-2404-V1",
        "guidance": (
            "Use this for the sway and the comfort check of a tall building, with a wind speed of short return period."
        ),
        "formulas_latex": [
            r"m_1 = \dfrac{m_h h}{2 \xi + 1}, \quad \varphi = \left(\dfrac{z}{h}\right)^{\xi}, \quad K = \dfrac{1.65^{\hat{\alpha}}}{\hat{\alpha} + \xi + 1}",
            r"X_{max} = \dfrac{\varphi \rho B h C_{fx} \hat{V}^2}{2 m_1 (2 \pi n_1)^2} K G_f, \quad \hat{V} = \hat{b} \left(\dfrac{z_e}{33}\right)^{\hat{\alpha}} V",
            r"\sigma_a = \dfrac{0.85 \varphi \rho B h C_{fx} V_z^2}{m_1} I_z K R",
            r"a_{max} = g_a \sigma_a, \quad g_a = \sqrt{2 \ln(n_1 T)} + \dfrac{0.577}{\sqrt{2 \ln(n_1 T)}}",
        ],
    },
    "mechanical/L-3001": {
        "group": "wind-eurocode",
        "slug": "l-3001-en-basic-wind-velocity",
        "featured_case": "L-3001-V2",
        "guidance": (
            "Use this to turn the fundamental basic wind velocity read from the National Annex map into the "
            "basic wind velocity v_b of EN 1991-1-4. The directional and season factors default to the "
            "recommended 1.0; give national values when the Annex has them. For a return period other than "
            "50 years give it, or the annual probability, and the probability factor is applied. The result "
            "goes into mechanical/L-3004 and mechanical/L-3005."
        ),
        "formulas_latex": [
            r"v_b = c_{dir}\, c_{season}\, v_{b,0}\, c_{prob}",
            r"c_{prob} = \left( \frac{1 - K \ln(-\ln(1 - p))}{1 - K \ln(-\ln 0.98)} \right)^{n}",
            r"q_b = \frac{\rho\, v_b^2}{2}",
        ],
    },
    "mechanical/L-3002": {
        "group": "wind-eurocode",
        "slug": "l-3002-en-roughness-factor",
        "featured_case": "L-3002-V2",
        "guidance": (
            "Use this for the roughness factor c_r(z) of a terrain category at a height, with the terrain "
            "factor, roughness length and minimum height of Table 4.1. Choose the category from the upwind "
            "ground cover: 0 for sea, II for open country, III for suburbs and forest, IV for towns. Below "
            "z_min the factor stays at its z_min value. For the wind velocity itself use mechanical/L-3004."
        ),
        "formulas_latex": [
            r"k_r = 0.19 \left( \frac{z_0}{0.05} \right)^{0.07}",
            r"c_r = k_r \ln\frac{z}{z_0}, \quad z \ge z_{min}",
        ],
    },
    "mechanical/L-3003": {
        "group": "wind-eurocode",
        "slug": "l-3003-en-orography-factor",
        "featured_case": "L-3003-V1",
        "guidance": (
            "Use this for a site on or near an isolated hill, ridge, cliff or escarpment, to raise the mean wind velocity by the orography factor."
        ),
        "formulas_latex": [
            r"\Phi = H/L_u, \quad L_e = L_u\ (\Phi < 0.3),\ H/0.3\ (\Phi \ge 0.3)",
            r"c_o = 1\ (\Phi < 0.05), \quad 1 + 2 s \Phi\ (\Phi < 0.3), \quad 1 + 0.6 s\ (\Phi \ge 0.3)",
            r"s = A\, e^{B x/L_u}\ (x \le 0), \quad s = A\, e^{B x/L_d}\ \text{(hills, } x > 0)",
        ],
    },
    "mechanical/L-3004": {
        "group": "wind-eurocode",
        "slug": "l-3004-en-mean-wind-turbulence",
        "featured_case": "L-3004-V1",
        "guidance": (
            "Use this when the mean wind velocity or the turbulence intensity at a height is wanted on its "
            "own: for the structural factor, for vortex shedding, or to check a wind profile. Give v_b, the "
            "terrain category and the height; on hills give the orography factor. For the peak velocity "
            "pressure that wind pressures are built on use mechanical/L-3005."
        ),
        "formulas_latex": [
            r"v_m = c_r(z)\, c_o\, v_b",
            r"I_v = \frac{k_I}{c_o \ln(z/z_0)}, \quad z \ge z_{min}",
            r"\sigma_v = I_v\, v_m",
        ],
    },
    "mechanical/L-3005": {
        "group": "wind-eurocode",
        "slug": "l-3005-en-peak-velocity-pressure",
        "featured_case": "L-3005-V1",
        "guidance": (
            "Use this for the peak velocity pressure q_p(z) that Eurocode wind pressures and forces are "
            "built on. Give the basic wind velocity v_b of the site, the terrain category and the reference "
            "height. It follows the recommended procedure and values of EN 1991-1-4; where the National "
            "Annex gives its own profile, map of q_p or values of k_I and ρ, use those instead or override "
            "the defaults. Below z_min of the category the value at z_min applies. On hills and "
            "escarpments give the orography factor."
        ),
        "formulas_latex": [
            r"k_r = 0.19 \left( \frac{z_0}{0.05} \right)^{0.07}",
            r"c_r = k_r \ln\frac{z}{z_0}, \quad z \ge z_{min}",
            r"v_m = c_r\, c_o\, v_b",
            r"I_v = \frac{k_I}{c_o \ln(z/z_0)}",
            r"q_p = (1 + 7 I_v)\, \frac{\rho\, v_m^2}{2}",
            r"c_e = \frac{q_p}{q_b}, \quad q_b = \frac{\rho\, v_b^2}{2}",
        ],
    },
    "mechanical/L-3006": {
        "group": "wind-eurocode",
        "slug": "l-3006-en-terrain-transition",
        "featured_case": "L-3006-V1",
        "guidance": (
            "Use this before the wind pressure when the terrain changes upwind, for example near a coast or at the edge of a town."
        ),
        "formulas_latex": [
            r"\text{procedure 1: } x_{lim} = 2\ \text{km (category 0)},\ 1\ \text{km (I to III)}",
            r"\text{procedure 2: } x_{lim} = x_A\ \text{of Table A.1}",
            r"x < x_{lim}\text{: smoother upwind category}; \quad x \ge x_{lim}\text{: category of the site}",
        ],
    },
    "mechanical/L-3007": {
        "group": "wind-eurocode",
        "slug": "l-3007-en-displacement-height",
        "featured_case": "L-3007-V1",
        "guidance": (
            "Use this for a building behind closely spaced lower buildings, or for a low structure beside a much taller one."
        ),
        "formulas_latex": [
            r"h_{dis} = \min(0.8 h_{ave},\ 0.6 h)\ (x \le 2 h_{ave}), \quad \min(1.2 h_{ave} - 0.2 x,\ 0.6 h)\ (x < 6 h_{ave})",
            r"z_n = \tfrac{1}{2} r\ (x \le r), \quad z_n = \tfrac{1}{2}\left[r - (1 - 2h/r)(x - r)\right]\ (r < x < 2r)",
            r"r = \min(h_{high},\ 2 d_{large})",
        ],
    },
    "mechanical/L-3009": {
        "group": "wind-eurocode",
        "slug": "l-3009-en-reference-height",
        "featured_case": "L-3009-V1",
        "guidance": (
            "Use this to find the height at which to take the velocity pressure for each part of a windward wall of a tall building."
        ),
        "formulas_latex": [
            r"h \le b:\ z_e = h",
            r"b < h \le 2b:\ z_e = b\ (z \le b),\ h\ (z > b)",
            r"h > 2b:\ z_e = b,\ b + i\,(h - 2b)/n,\ h",
        ],
    },
    "mechanical/L-3102": {
        "group": "wind-eurocode",
        "slug": "l-3102-en-cpe-loaded-area",
        "featured_case": "L-3102-V1",
        "guidance": (
            "Use this for cladding, purlins and fixings whose loaded area lies between 1 and 10 square metres."
        ),
        "formulas_latex": [
            r"c_{pe} = c_{pe,1} - (c_{pe,1} - c_{pe,10}) \log_{10} A",
            r"w_e = q_p\, c_{pe}",
        ],
    },
    "mechanical/L-3107": {
        "group": "wind-eurocode",
        "slug": "l-3107-en-multispan-roof",
        "featured_case": "L-3107-V1",
        "guidance": ("Use this after the pressure coefficients of the single roof, for halls with several spans."),
        "formulas_latex": [
            r"c_{pe,n} = k_n c_{pe}",
            r"\text{a, d, b with } c_{pe} < 0\text{: } k_n = 1.0,\ 0.8,\ 0.6,\ 0.6 \ldots; \quad \text{c: } k_n = 1.0,\ 1.0,\ 0.6,\ 0.6 \ldots",
            r"\text{b with } c_{pe} > 0\text{: } c_{pe,n} = -0.4\ \text{for } n \ge 2",
            r"w_e = c_{pe,n} q_p",
            r"F_{h,min} = 0.05\, q_p A_{shed}",
        ],
    },
    "mechanical/L-3109": {
        "group": "wind-eurocode",
        "slug": "l-3109-en-internal-pressure",
        "featured_case": "L-3109-V1",
        "guidance": (
            "Use this for the internal pressure that acts together with the external pressure on walls and roofs."
        ),
        "formulas_latex": [
            r"c_{pi} = 0.75\, c_{pe}\ (R_A = 2), \quad 0.90\, c_{pe}\ (R_A \ge 3)",
            r"c_{pi}(\mu):\ 0.35 \to -0.3\ (h/d \le 0.25),\ 0.35 \to -0.5\ (h/d \ge 1)",
            r"w_i = q_p\, c_{pi}",
        ],
    },
    "mechanical/L-3110": {
        "group": "wind-eurocode",
        "slug": "l-3110-en-double-skin-pressure",
        "featured_case": "L-3110-V1",
        "guidance": (
            "Use this for rainscreen cladding and other walls or roofs with a closed cavity, to get the wind pressure on each skin."
        ),
        "formulas_latex": [
            r"w_e = q_p\, c_{pe}, \quad w_i = q_{p,i}\, c_{pi}",
            r"\text{outer permeable: } w_{outer} = \tfrac{2}{3} w_e\ (w_e > 0),\ \tfrac{1}{3} w_e\ (w_e < 0), \quad w_{inner} = w_e - w_i",
            r"\text{inner permeable: } w_{outer} = w_e - w_i, \quad w_{inner} = \tfrac{1}{3} w_i",
            r"\text{both impermeable: rigid skin } w_e - w_i, \quad \text{softer outer skin } w_e",
        ],
    },
    "mechanical/L-3111": {
        "group": "wind-eurocode",
        "slug": "l-3111-en-lack-of-correlation",
        "featured_case": "L-3111-V1",
        "guidance": ("Use this for the overall wind force on a building from windward and leeward walls together."),
        "formulas_latex": [
            r"k_c = 0.85\ (h/d \le 1), \quad 1.0\ (h/d \ge 5)",
            r"c_{net} = k_c\,(c_{pe,D} - c_{pe,E})",
            r"w_{net} = q_p\, c_{net}",
        ],
    },
    "mechanical/L-3203": {
        "group": "wind-eurocode",
        "slug": "l-3203-en-signboard",
        "featured_case": "L-3203-V1",
        "guidance": (
            "Use this for the wind force, torsion and overturning moment of a free-standing sign or billboard."
        ),
        "formulas_latex": [
            r"F_w = c_s c_d\, c_f\, q_p\, b\, h, \quad c_f = 1.8",
            r"z_e = z_g + h/2, \quad M_w = F_w z_e",
            r"e = \pm 0.25\, b, \quad T_w = F_w e",
        ],
    },
    "mechanical/L-3204": {
        "group": "wind-eurocode",
        "slug": "l-3204-en-wind-friction",
        "featured_case": "L-3204-V1",
        "guidance": (
            "Use this for wind blowing along a long building, where friction on walls and roof adds to the longitudinal force."
        ),
        "formulas_latex": [
            r"x_{fr} = \min(2b,\ 4h)",
            r"A_{fr} = \left[2 h_e + 2\sqrt{(b/2)^2 + (h - h_e)^2}\right](d - x_{fr})",
            r"F_{fr} = c_{fr}\, q_p\, A_{fr}",
        ],
    },
    "mechanical/L-3205": {
        "group": "wind-eurocode",
        "slug": "l-3205-en-rectangular-section-force",
        "featured_case": "L-3205-V1",
        "guidance": (
            "Use this for square and rectangular hollow sections, columns and slender buildings with wind normal to a face."
        ),
        "formulas_latex": [
            r"c_f = c_{f,0}\, \psi_r\, \psi_\lambda",
            r"c_{f,0}(d/b):\ 2.0\ (0.2),\ 2.4\ (0.7),\ 2.1\ (1),\ 1.65\ (2),\ 1.0\ (5),\ 0.9\ (10)",
            r"\psi_r = 1 - 2.5\, r/b \ge 0.5",
            r"f_w = c_f\, q_p\, b, \quad F_w = f_w l",
        ],
    },
    "mechanical/L-3206": {
        "group": "wind-eurocode",
        "slug": "l-3206-en-sharp-edged-force",
        "featured_case": "L-3206-V1",
        "guidance": ("Use this for exposed rolled sections such as beams, angles and channels in open frames."),
        "formulas_latex": [
            r"c_f = c_{f,0}\, \psi_\lambda, \quad c_{f,0} = 2.0",
            r"f_{w,x} = c_f\, q_p\, b",
            r"f_{w,y} = c_f\, q_p\, d",
            r"F_w = f_w l",
        ],
    },
    "mechanical/L-3208": {
        "group": "wind-eurocode",
        "slug": "l-3208-en-cylinder-force",
        "featured_case": "L-3208-V1",
        "guidance": ("Use this for the wind load on pipes, chimneys, tanks and round members."),
        "formulas_latex": [
            r"Re = \dfrac{b\, v_p}{\nu}, \quad v_p = \sqrt{\dfrac{2 q_p}{\rho}}",
            r"c_{f,0} = \max\left\{\min\left[1.2,\ \dfrac{0.11}{(Re/10^6)^{1.4}}\right],\ 1.2 + \dfrac{0.18 \log(10\, k/b)}{1 + 0.4 \log(Re/10^6)},\ 0.4\right\}",
            r"c_f = c_{f,0}\, \psi_\lambda",
            r"f_w = c_f\, q_p\, b, \quad F_w = f_w l",
        ],
    },
    "mechanical/L-3209": {
        "group": "wind-eurocode",
        "slug": "l-3209-en-cylinder-row-factor",
        "featured_case": "L-3209-V1",
        "guidance": ("Use this when several stacks, silos or vessels of the same diameter stand in a row."),
        "formulas_latex": [
            r"\kappa = 1.15\ (a/b < 3.5), \quad \dfrac{210 - a/b}{180}\ (3.5 \le a/b \le 30), \quad 1.0",
            r"c_f = c_{f,0}\, \psi_\lambda\, \kappa",
            r"f_w = c_f\, q_p\, b",
        ],
    },
    "mechanical/L-3210": {
        "group": "wind-eurocode",
        "slug": "l-3210-en-sphere-force",
        "featured_case": "L-3210-V1",
        "guidance": (
            "Use this for the wind force on spherical tanks and other spheres, including the uplift near the ground."
        ),
        "formulas_latex": [
            r"Re = \dfrac{b}{\nu}\sqrt{\dfrac{2 q_p}{\rho}}",
            r"c_{f,x}:\ 0.6 \to 0.2,\ 0.3,\ 0.4\ (k/b = 10^{-5},\ 10^{-4},\ 10^{-3}); \quad \times 1.6\ (z_g \le b/2)",
            r"c_{f,z} = 0\ (z_g > b/2), \quad 0.6\ (z_g \le b/2)",
            r"F_w = c_f\, q_p\, \dfrac{\pi b^2}{4}, \quad z_e = z_g + \dfrac{b}{2}",
        ],
    },
    "mechanical/L-3212": {
        "group": "wind-eurocode",
        "slug": "l-3212-en-flag-force",
        "featured_case": "L-3212-V1",
        "guidance": (
            "Use this for the force that a flag or banner puts on its pole, including the effect of fluttering for free flags."
        ),
        "formulas_latex": [
            r"A_{ref} = h l, \quad 0.5\, h l\ \text{(tapered)}",
            r"c_f = 1.8\ \text{(fixed)}",
            r"c_f = 0.02 + 0.7\, \dfrac{m_f}{\rho h}\left(\dfrac{A_{ref}}{h^2}\right)^{-1.25}\ \text{(free)}",
            r"F_w = c_f\, q_p\, A_{ref}",
        ],
    },
    "mechanical/L-3213": {
        "group": "wind-eurocode",
        "slug": "l-3213-en-end-effect-factor",
        "featured_case": "L-3213-V1",
        "guidance": ("Use this to reduce the force coefficient of members, masts and chimneys with a free end."),
        "formulas_latex": [
            r"\text{circular: } \lambda = \min(k\, l/b,\ 70), \quad k = 1.0 \to 0.7",
            r"\text{other: } \lambda = \min(k\, l/b,\ 70), \quad k = 2.0 \to 1.4",
            r"\text{end plates: } \lambda = \max(k\, l/b,\ 70)",
            r"\psi_\lambda = f(\lambda, \varphi)",
        ],
    },
    "mechanical/L-3301": {
        "group": "wind-eurocode",
        "slug": "l-3301-en-cscd-unity",
        "featured_case": "L-3301-V1",
        "guidance": (
            "Use this first to see whether the dynamic response can be left out before going into the detailed procedure."
        ),
        "formulas_latex": [
            r"\text{building: } h < 15\ \text{m}",
            r"\text{framed building: } h < 100\ \text{m},\ h < 4d",
            r"\text{chimney: } h < 60\ \text{m},\ h < 6.5 b",
            r"\text{facade or roof element: } n_1 > 5\ \text{Hz}",
        ],
    },
    "mechanical/L-3304": {
        "group": "wind-eurocode",
        "slug": "l-3304-en-along-wind-acceleration",
        "featured_case": "L-3304-V1",
        "guidance": (
            "Use this for the serviceability check of a flexible building, tower or chimney, when you know the resonant response R."
        ),
        "formulas_latex": [
            r"\sigma_{a,x} = \dfrac{c_f\, \rho\, b\, I_v\, v_m^2}{m_{1,x}}\, R\, K_x\, \Phi_{1,x}",
            r"K_x = \dfrac{(2\zeta + 1)\{(\zeta + 1)[\ln(z_s/z_0) + 0.5] - 1\}}{(\zeta + 1)^2 \ln(z_s/z_0)}",
            r"k_p = \max\left\{\sqrt{2 \ln(600\, n_{1,x})} + \dfrac{0.6}{\sqrt{2 \ln(600\, n_{1,x})}},\ 3\right\}",
            r"a_{max} = k_p\, \sigma_{a,x}, \quad \Phi_{1,x} = (z/h)^{\zeta}",
        ],
    },
    "mechanical/L-3305": {
        "group": "wind-eurocode",
        "slug": "l-3305-en-fundamental-frequency",
        "featured_case": "L-3305-V1",
        "guidance": ("Use this for a first estimate of the natural frequency that the dynamic wind checks need."),
        "formulas_latex": [
            r"n_1 = \dfrac{1}{2\pi}\sqrt{\dfrac{g}{x_1}}",
            r"n_1 = \dfrac{46}{h}",
            r"n_1 = \dfrac{\varepsilon_1 b}{h_{eff}^2}\sqrt{\dfrac{W_s}{W_t}}, \quad h_{eff} = h_1 + \dfrac{h_2}{3}",
            r"n_{1,0} = 0.492\sqrt{\dfrac{t^3 E}{\mu_s (1 - \nu^2) b^4}}",
        ],
    },
    "mechanical/L-3306": {
        "group": "wind-eurocode",
        "slug": "l-3306-en-vortex-shedding",
        "featured_case": "L-3306-V1",
        "guidance": (
            "Use this for slender chimneys, masts and members to see whether vortex shedding has to be investigated."
        ),
        "formulas_latex": [
            r"v_{crit} = \dfrac{b\, n_y}{St}",
            r"v_{crit} > 1.25\, v_m",
            r"Sc = \dfrac{2\, \delta_s\, m_e}{\rho\, b^2}",
            r"Re = \dfrac{b\, v_{crit}}{\nu}",
        ],
    },
    "mechanical/L-3308": {
        "group": "wind-eurocode",
        "slug": "l-3308-en-vortex-load-cycles",
        "featured_case": "L-3308-V1",
        "guidance": (
            "Use this for the number of stress cycles in the fatigue check of a chimney or mast that vibrates across the wind."
        ),
        "formulas_latex": [
            r"T = 3.2 \cdot 10^7\, T_{life}",
            r"v_0 = 0.2\, v_m",
            r"N = 2\, T\, n_y\, \varepsilon_0 \left(\dfrac{v_{crit}}{v_0}\right)^2 \exp\left[-\left(\dfrac{v_{crit}}{v_0}\right)^2\right] \ge 10^4",
        ],
    },
    "mechanical/L-3309": {
        "group": "wind-eurocode",
        "slug": "l-3309-en-galloping",
        "featured_case": "L-3309-V1",
        "guidance": ("Use this for flexible members with non-circular sections that may gallop across the wind."),
        "formulas_latex": [
            r"Sc = \dfrac{2\, \delta_s\, m_e}{\rho\, b^2}",
            r"v_{CG} = \dfrac{2\, Sc\, n_y\, b}{a_G}",
            r"v_{CG} > 1.25\, v_m",
        ],
    },
    "mechanical/L-3310": {
        "group": "wind-eurocode",
        "slug": "l-3310-en-interference-galloping",
        "featured_case": "L-3310-V1",
        "guidance": ("Use this for twin or grouped chimneys and masts that stand closer than three diameters."),
        "formulas_latex": [
            r"Sc = \dfrac{2\, \delta_s\, m_e}{\rho\, b^2}",
            r"v_{CIG} = 3.5\, n_y\, b \sqrt{\dfrac{(a/b)\, Sc}{a_{IG}}}, \quad a/b < 3",
        ],
    },
    "mechanical/L-3311": {
        "group": "wind-eurocode",
        "slug": "l-3311-en-divergence-velocity",
        "featured_case": "L-3311-V1",
        "guidance": ("Use this for thin signboards, canopies and similar plates that can twist in the wind."),
        "formulas_latex": [
            r"v_{div} = \sqrt{\dfrac{2\, k_\theta}{\rho\, d^2\, dc_M/d\theta}}",
            r"\dfrac{dc_M}{d\theta} = -6.3 \left(\dfrac{b}{d}\right)^2 - 0.38\, \dfrac{b}{d} + 1.6",
            r"v_{div} > 2\, v_m",
            r"\text{prone if } b/d < 0.25,\ x_t \ge d/4,\ n_\theta < 2\, n_b",
        ],
    },
    "mechanical/L-3312": {
        "group": "wind-eurocode",
        "slug": "l-3312-en-wake-buffeting",
        "featured_case": "L-3312-V1",
        "guidance": ("Use this for a slender building or chimney that stands behind or beside another one."),
        "formulas_latex": [
            r"\text{clause applies: } \dfrac{h}{d} > 4\ \text{(buildings)}, \quad \dfrac{h}{d} > 6.5\ \text{(chimneys)}",
            r"\text{negligible: } a > 25 b_u \ \text{or}\ n_1 > 1\ \text{Hz}",
        ],
    },
    "mechanical/L-4001": {
        "group": "wind-gb",
        "slug": "l-4001-gb-basic-wind-pressure",
        "featured_case": "L-4001-V2",
        "guidance": (
            "Use this to get the basic wind pressure w_0 from a basic wind speed, for example from a wind "
            "study or a site not in the city table. Give the 50-year, 10-minute wind speed at 10 m; the air "
            "density defaults to sea level, so give the site altitude on high ground, or temperature and "
            "pressure, or the density itself. The design value is raised to 0.3 kN/m² when lower. The city "
            "table of basic wind pressures is not included."
        ),
        "formulas_latex": [
            r"w_0 = \frac{\rho\, v_0^2}{2}",
            r"\rho = \frac{0.001276}{1 + 0.00366\, t} \cdot \frac{p - 0.378\, p_{vap}}{100000} \quad (\text{t/m}^3)",
            r"\rho = 0.00125\, e^{-0.0001 z} \quad (\text{t/m}^3)",
            r"w_{0,d} = \max(w_0,\ 0.3\ \text{kN/m}^2)",
        ],
    },
    "mechanical/L-4002": {
        "group": "wind-gb",
        "slug": "l-4002-gb-roughness-category",
        "featured_case": "L-4002-V1",
        "guidance": ("Use this first for a wind load to GB 50009, before the height factor and the gust factors."),
        "formulas_latex": [
            r"h_m = \dfrac{\sum h_i A_i}{\sum A_i}, \quad A_0 = \dfrac{\pi (2000\ \text{m})^2}{2}",
            r"\text{city: } h_m \ge 18\ \text{m: D}; \quad 9 < h_m < 18\ \text{m: C}; \quad h_m \le 9\ \text{m: B}",
            r"\text{sea, coast, lake shore, desert: A}; \quad \text{open country: B}",
        ],
    },
    "mechanical/L-4003": {
        "group": "wind-gb",
        "slug": "l-4003-gb-wind-height-factor",
        "featured_case": "L-4003-V1",
        "guidance": (
            "Use this for the height variation factor μ_z of a wind load to GB 50009. Choose the ground "
            "roughness category A to D of the site and give the height above ground. Near the ground the "
            "factor is constant up to the cut-off height of the category, and above the gradient height "
            "it stays at 2.91. The result is computed from the profile, so it can differ from the rounded "
            "table value in the second decimal. Hills and offshore islands need the terrain correction of "
            "clause 8.2.2 on top."
        ),
        "formulas_latex": [
            r"\mu_z = 1.284 \left( \frac{z}{10} \right)^{0.24} \text{(A)}, \quad 1.000 \left( \frac{z}{10} \right)^{0.30} \text{(B)}",
            r"\mu_z = 0.544 \left( \frac{z}{10} \right)^{0.44} \text{(C)}, \quad 0.262 \left( \frac{z}{10} \right)^{0.60} \text{(D)}",
            r"z \ge 5,\ 10,\ 15,\ 30\ \text{m}; \quad z \le 300,\ 350,\ 450,\ 550\ \text{m (A, B, C, D)}",
        ],
    },
    "mechanical/L-4004": {
        "group": "wind-gb",
        "slug": "l-4004-gb-terrain-factor",
        "featured_case": "L-4004-V2",
        "guidance": (
            "Use this for the terrain factor η that multiplies μ_z for a building on a hill, an escarpment, in "
            "a valley, at a gorge entrance or offshore. For hills and escarpments give the windward slope, "
            "the height of the hill, the height of the point above the local ground and, away from the "
            "crest, the horizontal distance to it. Where the code gives a range the upper end is returned "
            "with the lower; choose within it for the site. The factor goes on μ_z in mechanical/L-4005 and "
            "mechanical/L-4006."
        ),
        "formulas_latex": [
            r"\eta_B = \left[ 1 + \kappa \tan\alpha \left( 1 - \frac{z}{2.5 H} \right) \right]^2, \quad \kappa = 2.2\ \text{hill},\ 1.4\ \text{escarpment}",
            r"\tan\alpha \le 0.3, \quad z \le 2.5 H",
            r"\eta_A = \eta_C = 1, \ \text{linear between}",
        ],
    },
    "mechanical/L-4005": {
        "group": "wind-gb",
        "slug": "l-4005-gb-main-wind-load",
        "featured_case": "L-4005-V1",
        "guidance": (
            "Use this for the characteristic wind load per unit area on the main structure to GB 50009. "
            "Give the basic wind pressure of the site and the shape coefficient of the surface, and either "
            "μ_z or the roughness category and height. β_z is 1.0 unless along-wind vibration has to be "
            "considered, which GB 50009 asks for in tall or flexible structures; then give the β_z of the "
            "height considered. A negative shape coefficient returns suction. For cladding use the gust "
            "factor expression instead."
        ),
        "formulas_latex": [
            r"w_k = \beta_z\, \mu_s\, \mu_z\, w_0",
        ],
    },
    "mechanical/L-4006": {
        "group": "wind-gb",
        "slug": "l-4006-gb-cladding-wind-load",
        "featured_case": "L-4006-V1",
        "guidance": (
            "Use this for the wind load on cladding, curtain walls, windows and their fixings to GB 50009. "
            "Give the basic wind pressure, the local shape coefficient of the zone combined with the "
            "internal pressure, and either the roughness category and height or μ_z and β_gz. A computed "
            "β_gz is raised to the GB 55001 minimum where needed; a given one below it is flagged. Negative "
            "coefficients return suction. For the main structure use mechanical/L-4005."
        ),
        "formulas_latex": [
            r"w_k = \beta_{gz}\, \mu_{s1}\, \mu_z\, w_0",
            r"\beta_{gz} \ge 1 + \frac{0.7}{\sqrt{\mu_z}}",
        ],
    },
    "mechanical/L-4007": {
        "group": "wind-gb",
        "slug": "l-4007-gb-wind-factor-limits",
        "featured_case": "L-4007-V1",
        "guidance": (
            "Use this after the gust or vibration factor, to check it against the lower limits of the general code."
        ),
        "formulas_latex": [
            r"\beta_{min} = 1.2\ \text{(main structure)}, \quad 1 + \dfrac{0.7}{\sqrt{\mu_z}}\ \text{(cladding)}",
            r"\beta_{used} = \max(\beta,\ \beta_{min})",
            r"w_k = \beta_{used}\, \mu_s \mu_z\, \eta\, \lambda_d\, w_0, \quad w_0 \ge 0.30\ \text{kN/m}^2",
        ],
    },
    "mechanical/L-4201": {
        "group": "wind-gb",
        "slug": "l-4201-gb-along-wind-factor",
        "featured_case": "L-4201-V1",
        "guidance": (
            "Use this for the along-wind vibration factor β_z of a tall building or tower to GB 50009, which "
            "the code asks for above 30 m with a height-to-width ratio over 1.5 or a period over 0.25 s. "
            "Give the roughness category, building or tower, the total height, the level considered, the "
            "windward width, the first natural frequency, the damping ratio, w_0 and the first mode shape "
            "value at that level. For a tower that tapers give the width ratios. The result is the β_z of "
            "mechanical/L-4005."
        ),
        "formulas_latex": [
            r"\beta_z = 1 + 2 g I_{10} B_z \sqrt{1 + R^2}",
            r"R = \sqrt{\frac{\pi}{6 \zeta_1} \cdot \frac{x_1^2}{(1 + x_1^2)^{4/3}}}, \quad x_1 = \frac{30 f_1}{\sqrt{k_w w_0}}",
            r"B_z = k H^{a_1} \rho_x \rho_z \frac{\varphi_1(z)}{\mu_z}",
            r"\rho_z = \frac{10 \sqrt{H + 60 e^{-H/60} - 60}}{H}",
            r"\rho_x = \frac{10 \sqrt{B + 50 e^{-B/50} - 50}}{B}",
        ],
    },
    "mechanical/L-4203": {
        "group": "wind-gb",
        "slug": "l-4203-gb-gust-factor",
        "featured_case": "L-4203-V4",
        "guidance": (
            "Use this for the gust factor β_gz of cladding to GB 50009 at a height, for roughness A to D. "
            "It also gives the least value 1 + 0.7/√μ_z that GB 55001 sets for cladding, which governs at "
            "great height in open country, and returns the larger as the design value. The result goes "
            "into the cladding wind load of mechanical/L-4006."
        ),
        "formulas_latex": [
            r"\beta_{gz} = 1 + 2 g I_{10} \left( \frac{z}{10} \right)^{-\alpha}, \quad g = 2.5",
            r"I_{10} = 0.12,\ 0.14,\ 0.23,\ 0.39; \quad \alpha = 0.12,\ 0.15,\ 0.22,\ 0.30 \quad \text{(A, B, C, D)}",
            r"\beta_{gz,min} = 1 + \frac{0.7}{\sqrt{\mu_z}}",
        ],
    },
    "mechanical/L-4108": {
        "group": "wind-gb",
        "slug": "l-4108-gb-local-coefficient-area",
        "featured_case": "L-4108-V1",
        "guidance": (
            "Use this to get the local shape coefficient μ_s1 for a cladding element or its support. Give "
            "the zone value from Table 8.3.3 for walls and roofs, or choose a projecting part (−2.0) or "
            "another building (1.25 μ_s). For purlins, girts and curtain wall frames, which are not loaded "
            "directly, give the tributary area to apply the reduction of 8.3.4. Add the internal pressure "
            "with mechanical/L-4109."
        ),
        "formulas_latex": [
            r"\mu_{s1}(A) = \mu_{s1}(1) + [\mu_{s1}(25) - \mu_{s1}(1)] \frac{\log A}{1.4}",
            r"\mu_{s1}(25) = 0.8\,\mu_{s1}(1)\ \text{wall}, \quad 0.6\,\mu_{s1}(1)\ \text{roof with}\ |\mu_{s1}| > 1",
            r"A \le 1\ \text{m}^2: \text{no reduction}; \quad A \ge 25\ \text{m}^2: \mu_{s1}(25)",
        ],
    },
    "mechanical/L-4109": {
        "group": "wind-gb",
        "slug": "l-4109-gb-internal-pressure",
        "featured_case": "L-4109-V2",
        "guidance": (
            "Use this for the internal pressure to combine with the external local coefficient of cladding. "
            "An enclosed building takes ±0.2. If one wall has a dominant opening that stays open in a storm, "
            "give its opening ratio and the external μ_s1 at the opening. Give the external coefficient of "
            "the surface to get the net coefficients for both signs of the internal pressure."
        ),
        "formulas_latex": [
            r"\mu_{si} = \pm 0.2 \quad \text{(enclosed)}",
            r"\mu_{si} = 0.4,\ 0.6,\ 0.8\,\mu_{s1} \quad (0.02 < \psi \le 0.10,\ \le 0.30,\ > 0.30)",
            r"\mu_{s1,net} = \mu_{s1,e} - \mu_{si}",
        ],
    },
    "mechanical/L-4204": {
        "group": "wind-gb",
        "slug": "l-4204-gb-fundamental-period",
        "featured_case": "L-4204-V1",
        "guidance": (
            "Use this for a first estimate of the fundamental period of a chimney, tower or tall building, "
            "for example to decide whether wind vibration matters or to get f_1 for mechanical/L-4201. "
            "Choose the structure type and give the dimensions it asks for. Where the code gives a range "
            "both ends are returned. For final design the period should come from a dynamic analysis."
        ),
        "formulas_latex": [
            r"T_1 = (0.007 \sim 0.013)\, H",
            r"T_1 = 0.23 + 0.22 \times 10^{-2} \frac{H^2}{d} \quad \text{(brick chimney)}",
            r"T_1 = 0.41 + 0.10 \times 10^{-2} \frac{H^2}{d}, \quad 0.53 + 0.08 \times 10^{-2} \frac{H^2}{d} \quad \text{(concrete chimney)}",
            r"T_1 = 0.35 + 0.85 \times 10^{-3} \frac{H^2}{D_0}, \ 0.25 + 0.99 \times 10^{-3} \frac{H^2}{D_0}, \ 0.56 + 0.40 \times 10^{-3} \frac{H^2}{D_0}",
            r"T_1 = (0.10 \sim 0.15)\, n \ \text{(steel)}, \quad (0.05 \sim 0.10)\, n \ \text{(concrete)}",
            r"T_1 = 0.25 + 0.53 \times 10^{-3} \frac{H^2}{\sqrt[3]{B}}, \quad 0.03 + 0.03 \frac{H}{\sqrt[3]{B}}",
        ],
    },
    "mechanical/L-4205": {
        "group": "wind-gb",
        "slug": "l-4205-gb-circular-vortex-resonance",
        "featured_case": "L-4205-V1",
        "guidance": (
            "Use this for chimneys, towers and other round structures, to see whether vortex resonance must be designed for."
        ),
        "formulas_latex": [
            r"v_{cr} = \dfrac{D}{T_j\, St}, \quad St = 0.2",
            r"Re = 69000\, v_{cr} D",
            r"v_H = \sqrt{\dfrac{2000\, \mu_H w_0}{\rho}}",
            r"Re \ge 3.5 \cdot 10^6, \quad 1.2\, v_H > v_{cr}",
            r"H_1 = H \left(\dfrac{v_{cr}}{1.2\, v_H}\right)^{1/\alpha}",
            r"w_{Lk} = \dfrac{|\lambda_j|\, v_{cr}^2\, \varphi_j(z)}{12800\, \zeta_j}",
        ],
    },
    "mechanical/L-4208": {
        "group": "wind-gb",
        "slug": "l-4208-gb-wind-load-combinations",
        "featured_case": "L-4208-V1",
        "guidance": (
            "Use this for tall buildings that need cross-wind or torsional wind loads, to get the three load cases."
        ),
        "formulas_latex": [
            r"F_{Dk} = (w_{k1} - w_{k2})\, B",
            r"F_{Lk} = w_{Lk}\, B",
            r"T_{Tk} = w_{Tk}\, B^2",
            r"(1)\ F_{Dk}; \quad (2)\ 0.6\, F_{Dk} + F_{Lk}; \quad (3)\ T_{Tk}",
        ],
    },
    "mechanical/L-4209": {
        "group": "wind-gb",
        "slug": "l-4209-gb-wind-acceleration",
        "featured_case": "L-4209-V1",
        "guidance": ("Use this for the comfort check of a tall building under wind of a chosen return period."),
        "formulas_latex": [
            r"a_{D,z} = \dfrac{2\, g\, I_{10}\, w_R\, \mu_s\, \mu_z\, B_z\, \eta_a\, B}{m}",
            r"\eta_a \approx \sqrt{\dfrac{\pi}{6 \zeta_1} \dfrac{x_1^2}{(1 + x_1^2)^{4/3}}}, \quad x_1 = \dfrac{30 f_1}{\sqrt{k_w w_0}}",
            r"a_{L,z} = \dfrac{2.8\, g\, w_R\, \mu_H B}{m}\, \varphi_{L1}(z) \sqrt{\dfrac{\pi\, S_{F_L} C_{sm}}{4(\zeta_1 + \zeta_{a1})}}",
        ],
    },
    "mechanical/L-4210": {
        "group": "wind-gb",
        "slug": "l-4210-gb-lattice-tower-wind",
        "featured_case": "L-4210-V1",
        "guidance": ("Use this panel by panel for telecom towers, flare towers and guyed masts."),
        "formulas_latex": [
            r"w_k = \beta_z \mu_s \mu_z w_d, \quad w_d = \max(w_0,\ 0.35), \quad F = w_k A",
            r"\text{angles: } \mu_s = \mu_a; \quad \text{tubes, round bars: } \mu_s = k_r \mu_a",
            r"m = \mu_z w_d d^2\text{: } k_r = 0.8 \ (m \le 0.002), \ 0.6 \ (m \ge 0.015), \text{ linear between}",
            r"\text{masts up to 150 m: } \beta_z = 1.6, \ 2.1 \text{ above the last guys}",
        ],
    },
    "mechanical/L-4301": {
        "group": "load-india",
        "slug": "l-4301-nbc-wind-load",
        "featured_case": "L-4301-V2",
        "guidance": (
            "Use this for the main structure of a rectangular building in Canada. The 1-in-500-year pressure q "
            "comes from Table C-2 of the code. Take the dynamic procedure below 1 Hz, above 60 m or above "
            "four widths. The snow is in L-5207 and the earthquake in L-8303."
        ),
        "formulas_latex": [
            r"p = I_W q C_e C_t C_g C_p, \quad p_i = I_W q C_{ei} C_t C_{gi} C_{pi}",
            r"C_e = \left(\dfrac{h}{10}\right)^{0.2} \ge 0.9, \quad 0.7 \left(\dfrac{h}{12}\right)^{0.3} \ge 0.7, \quad C_g = 2.0",
            r"C_e = \left(\dfrac{h}{10}\right)^{0.28}, \quad 0.5 \left(\dfrac{h}{12.7}\right)^{0.5}, \quad C_e \le 2.5",
            r"C_g = 1 + g_p \dfrac{\sigma}{\mu}, \quad \dfrac{\sigma}{\mu} = \sqrt{\dfrac{K}{C_{eH}} \left(B + \dfrac{s F_g}{\beta}\right)}, \quad g_p = \sqrt{2 \ln \nu T} + \dfrac{0.577}{\sqrt{2 \ln \nu T}}",
            r"s = \dfrac{\pi / 3}{\left(1 + \frac{8 f_{nD} H}{3 V_H}\right) \left(1 + \frac{10 f_{nD} w}{V_H}\right)}, \quad F_g = \dfrac{x_0^2}{(1 + x_0^2)^{4/3}}, \quad x_0 = \dfrac{1220 f_{nD}}{V_H}",
            r"\nu = f_{nD} \sqrt{\dfrac{s F_g}{s F_g + \beta B}}, \quad V_H = \sqrt{\dfrac{2 I_W q C_{eH}}{\rho}}",
            r"C_t = \left(1 + \dfrac{\Delta S}{C_g}\right) (1 + \Delta S), \quad \Delta S = \Delta S_{max} \left(1 - \dfrac{|x|}{k L_h}\right) e^{-\alpha z / L_h}",
            r"F = w \int_0^H (p_w - p_l) \, dz, \quad M = w \int_0^H (p_w - p_l) z \, dz",
        ],
    },
    "mechanical/L-4302": {
        "group": "load-india",
        "slug": "l-4302-asnzs-1170-site-wind",
        "featured_case": "L-4302-V2",
        "guidance": (
            "Use this for wind loads in Australia and New Zealand. Take the regional speed and the terrain "
            "multiplier from the tables of the standard, and calculate each wind direction. The 2021 edition "
            "has replaced this one, so use the result for reference only."
        ),
        "formulas_latex": [
            r"V_{sit} = V_R M_d M_z M_s M_t",
            r"V_{des} = \max(V_{sit},\ 30 \text{ m/s}), \quad 25 \text{ m/s for up to 5 years}",
            r"p = 0.5 \cdot 1.2 V_{des}^2 C_{fig} C_{dyn}",
            r"s = \dfrac{h (10/n_s + 5)}{\sqrt{h_s b_s}}, \quad M_s = 0.7 \ (s \le 1.5),\ 0.8 \ (3),\ 0.9 \ (6),\ 1.0 \ (\ge 12)",
            r"M_h = 1 + \dfrac{H}{3.5 (z + L_1)} \left(1 - \dfrac{x}{L_2}\right), \quad L_1 = \max(0.36 L_u,\ 0.4 H), \quad L_2 = 4 L_1 \text{ or } 10 L_1",
            r"\text{separation zone: } M_h = 1 + 0.71 \left(1 - \dfrac{x}{L_2}\right)",
            r"M_t = \max(M_h,\ M_{lee}), \quad M_t = M_h M_{lee} (1 + 0.00015 E) \ (E > 500 \text{ m})",
        ],
    },
    "mechanical/L-4303": {
        "group": "load-india",
        "slug": "l-4303-is-875-wind-load",
        "featured_case": "L-4303-V1",
        "guidance": (
            "Use this for the wind on buildings and structures in India, height by height, with the coefficients of the code. The factors K reduce the pressure; leave them at 1.0 to stay on the safe side."
        ),
        "formulas_latex": [
            r"V_z = V_b k_1 k_2 k_3 k_4 \ (\times 1.15 \text{ offshore})",
            r"p_z = 0.6 V_z^2 \ (\text{N/m}^2)",
            r"p_d = K_d K_a K_c p_z \ge 0.70 p_z",
            r"K_a = 1.0 \ (\le 10\ \text{m}^2), \ 0.9 \ (25\ \text{m}^2), \ 0.8 \ (\ge 100\ \text{m}^2)",
            r"k_1 = \dfrac{A - B \ln\left[-\frac{1}{N} \ln(1 - P_N)\right]}{A + 4 B}",
            r"p_n = (C_{pe} - C_{pi}) p_d, \quad F_s = p_n A, \quad F = C_f p_d A",
        ],
    },
    "mechanical/L-4306": {
        "group": "load-india",
        "slug": "l-4306-japan-wind-pressure",
        "featured_case": "L-4306-V1",
        "guidance": (
            "Use this for the wind force on the frame of a building in Japan. Take the reference wind speed "
            "of the place and the force coefficient from the notice. For cladding, multiply the mean "
            "velocity pressure by the peak force coefficient."
        ),
        "formulas_latex": [
            r"q = 0.6 E V_0^2, \quad E = E_r^2 G_f",
            r"E_r = 1.7 \left(\dfrac{\max(H,\ Z_b)}{Z_G}\right)^{\alpha}",
            r"G_f: \quad \text{II } 2.2 \to 2.0, \quad \text{III } 2.5 \to 2.1 \quad (H = 10 \to 40 \text{ m})",
            r"p = q C_f, \quad P = p A",
            r"q_m = 0.6 E_r^2 V_0^2",
        ],
    },
    "mechanical/L-4307": {
        "group": "wind-gb",
        "slug": "l-4307-hk-along-wind-load",
        "featured_case": "L-4307-V1",
        "guidance": (
            "Use this for the overall wind load of a building in Hong Kong. Take the damping ratio from Appendix C2 of the code."
        ),
        "formulas_latex": [
            r"Q_z = S_t S_\theta \cdot 3.7 \left(\dfrac{Z_e}{500}\right)^{0.16}, \quad Z_e = \max(Z - H_d,\ 0.25 Z) \ge 2.5\ \text{m}",
            r"C_f = 1.1 + \dfrac{0.055 H_e/D}{\exp\left(\left|\ln\left[0.6 \dfrac{B}{D}\left(1 - 0.011 \dfrac{H_e}{D}\right)\right]\right|^{1.7 - 0.0013 (H_e/D)^2}\right)}; \quad \text{circular plan: } 0.75",
            r"S_s(L) = \exp(0.17 - 0.07 L^{0.32})",
            r"H < 50\ \text{m: } S_q = 1.1 S_s\left(\dfrac{H}{1.5} + 2 B\right)",
            r"S_{q,h} = 0.5 + \sqrt{(S_s(B) - 0.5)^2 + \dfrac{0.25}{B^{0.5} H N_x^2 \xi_x}}, \quad S_{q,z} = S_{q,h} - 1.2\left[S_{q,h} - \left(\dfrac{10}{H}\right)^{0.14}\right]\left(1 - \dfrac{Z}{H}\right)",
            r"W_z = Q_z C_f S_{q,z} B, \quad V_b = \int_0^H W_z\,dZ, \quad M_b = \int_0^H W_z Z\,dZ",
            r"\Delta T_z = e W_z, \quad e = 0.05 B\ (B/D \le 1)\ \text{to}\ 0.20 B\ (B/D = 6)",
        ],
    },
    "mechanical/L-4308": {
        "group": "load-india",
        "slug": "l-4308-tia-222g-tower-wind",
        "featured_case": "L-4308-V1",
        "guidance": (
            "Use this for one section of an antenna tower, guyed mast or pole. Split the structure into "
            "sections, calculate each one and add antennas and lines on their own. Later editions have "
            "replaced TIA-222-G, so use the result for existing towers or for reference."
        ),
        "formulas_latex": [
            r"q_z = 0.00256 K_z K_{zt} K_d V^2 I \ (\text{lb/ft}^2,\ V \text{ in mph})",
            r"K_z = 2.01 \left(\dfrac{z}{z_g}\right)^{2/\alpha}, \quad K_{zmin} \le K_z \le 2.01",
            r"K_{zt} = \left[1 + \dfrac{K_e K_t}{K_h}\right]^2, \quad K_h = e^{f z / H}",
            r"F_{ST} = q_z G_h A_e",
            r"A_e = C_f (D_f A_f + D_r A_r R_r), \quad \varepsilon = \dfrac{A_f + A_r}{A_g}",
            r"C_f = 4.0 \varepsilon^2 - 5.9 \varepsilon + 4.0 \ (\text{square}), \quad 3.4 \varepsilon^2 - 4.7 \varepsilon + 3.4 \ (\text{triangular})",
            r"A_e = C_f A_p, \quad C = \sqrt{I K_z K_{zt}}\, V D \ (\text{pole})",
            r"G_h = 0.85 + 0.15 \left(\dfrac{h}{150 \text{ ft}} - 3.0\right), \quad 0.85 \le G_h \le 1.00",
            r"t_{iz} = 2.0 t_i I K_{iz} K_{zt}^{0.35}, \quad K_{iz} = \left(\dfrac{z}{33 \text{ ft}}\right)^{0.10} \le 1.4",
        ],
    },
    "mechanical/L-4309": {
        "group": "load-india",
        "slug": "l-4309-highway-sign-wind",
        "featured_case": "L-4309-V1",
        "guidance": (
            "Use this for each part of a sign bridge, light pole or signal mast arm, then add the forces. "
            "Take the wind speed from the map for the recurrence interval of the support: 1700 years for a "
            "high risk, 700 years as a rule, 10 years for service."
        ),
        "formulas_latex": [
            r"P_z = 0.00256 K_z K_d G V^2 C_d \ (\text{lb/ft}^2,\ V \text{ in mph})",
            r"K_z = 2.0 \left(\dfrac{z}{900 \text{ ft}}\right)^{2/9.5}, \quad z \ge 15 \text{ ft}",
            r"\text{round:} \ C_d = 1.10 \ (C_v V d \le 39), \quad \dfrac{129}{(C_v V d)^{1.3}}, \quad 0.45 \ (\ge 78)",
            r"\text{12 sides:} \ C_d = 1.20,\ \dfrac{10.8}{(C_v V d)^{0.6}},\ 0.79, \quad \text{8 sides:} \ 1.2",
            r"\text{16 sides, } r_c < 0.26: \ C_d = 1.10,\ 1.37 + 1.08 r_c - \dfrac{C_v V d}{145} - \dfrac{C_v V d\, r_c}{36},\ 0.83 - 1.08 r_c",
            r"\text{16 sides, } r_c \ge 0.26: \ C_d = 1.10,\ 0.55 + \dfrac{78.2 - C_v V d}{71},\ 0.55",
            r"\text{panel:} \ C_d = 1.12,\ 1.19,\ 1.20,\ 1.23,\ 1.30 \ (L/W = 1,\ 2,\ 5,\ 10,\ 15), \quad F_w = P_z A",
        ],
    },
    "mechanical/L-4310": {
        "group": "load-basis",
        "slug": "l-4310-wind-code-comparison",
        "featured_case": "L-4310-V1",
        "guidance": (
            "Use this when a project moves between countries, or to check a design to a code you know less well."
        ),
        "formulas_latex": [
            r"p_{US} = 0.613 K_z \cdot 0.85 I V^2 G (0.8 + C_L)",
            r"p_{EN} = q_p(h)\, c_{scd} k_c (c_D + c_E)",
            r"p_{GB} = 1.3 \beta_z \mu_z w_0, \quad w_0 \ge 0.3\ \text{kN/m}^2",
            r"p_{US,d} = 1.6 p_{US}, \quad p_{EN,d} = 1.5 p_{EN}, \quad p_{GB,d} = 1.5 p_{GB}",
        ],
    },
    "mechanical/L-4401": {
        "group": "load-petro-gb",
        "slug": "l-4401-gb-open-frame-wind",
        "featured_case": "L-4401-V1",
        "guidance": (
            "Use this level by level for steel or concrete frames that carry vessels and exchangers in the open."
        ),
        "formulas_latex": [
            r"F_f = \eta_f \mu_{sw} \beta_z \mu_z w_d A_s, \quad \eta_f = 1 - 0.2 \dfrac{A_f}{A_s}",
            r"F_e = \eta_e \beta_z \mu_z w_d A_e, \quad \eta_e = \exp\left[-1.4 (\mu_{sw} \phi)^{1.5}\right]",
            r"F = F_f + F_e, \quad F_y = 0.5 F_c",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4402": {
        "group": "load-petro-gb",
        "slug": "l-4402-gb-pipe-rack-wind",
        "featured_case": "L-4402-V1",
        "guidance": ("Use this for each pipe level of a pipe rack, per rack frame."),
        "formulas_latex": [
            r"d_e = D_{max} + 2 t_i + 0.1 L_b",
            r"A_p = d_e s, \quad F_p = 0.7 \mu_z w_d A_p",
            r"A_v = 0.9 L_b h_r, \quad F_r = 1.3 \mu_z w_d A_v",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4403": {
        "group": "load-petro-gb",
        "slug": "l-4403-gb-cable-tray-wind",
        "featured_case": "L-4403-V1",
        "guidance": ("Use this for the cable level of a pipe rack or for a separate cable bridge."),
        "formulas_latex": [
            r"\text{single layer: } A_t = (h_t + 0.1 L_b) s",
            r"\text{stacked: } A_t = h_t s",
            r"F_t = 1.3 \mu_z w_d A_t, \quad f_t = \dfrac{F_t}{s}",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4404": {
        "group": "load-petro-gb",
        "slug": "l-4404-gb-vertical-vessel-wind",
        "featured_case": "L-4404-V1",
        "guidance": ("Use this section by section over the height of a column, reactor or small vertical vessel."),
        "formulas_latex": [
            r"F = k \mu_s \beta_z \mu_z w_d D_e h",
            r"\mu_s = 0.6 \text{ (tower)}, \ 0.5 \text{ or } 0.6 \text{ (reactor, } H/D_o \le 7 \text{ or above)}, \ 0.7 \text{ (small)}",
            r"\text{tower with platforms: } k = k_t \min\left(1,\ \dfrac{3.5}{h_s}\right) \ge 1, \quad D_e = D_o + 2 t_i",
            r"\text{reactor: } k = 1.2 \ (D_i \ge 8.5), \ 1.3 \ (D_i \le 5.0), \ 1.25 \text{ between}, \quad D_e = D_o + 2 t_i",
            r"\text{no platforms: } k = 1, \quad D_e = D_o + 2 t_i + 0.45\ \text{m}",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4405": {
        "group": "load-petro-gb",
        "slug": "l-4405-gb-horizontal-vessel-wind",
        "featured_case": "L-4405-V1",
        "guidance": (
            "Use this for drums and exchangers on a frame or on their own foundation, for wind across and along them."
        ),
        "formulas_latex": [
            r"D_e = D_o + 2 t_i + 0.45\ \text{m}",
            r"F_1 = \mu_s \beta_z \mu_z w_d D_e L n_t, \quad \mu_s = 0.7 \text{ (one)}, \ 1.2 \text{ (stacked)}",
            r"F_t = \min(n,\ 3)\, F_1",
            r"F_l = 1.3 \beta_z \mu_z w_d \dfrac{\pi}{4} D_e^2 n_t",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4406": {
        "group": "load-petro-gb",
        "slug": "l-4406-gb-sphere-wind",
        "featured_case": "L-4406-V1",
        "guidance": (
            "Use this for LPG and other pressurised spheres that stand on columns, with braces and platforms added on their own."
        ),
        "formulas_latex": [
            r"A = \dfrac{\pi (D_o + 2 t_i)^2}{4}",
            r"F = 0.45 \beta_z \mu_z w_d A",
            r"M = F h_0",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4407": {
        "group": "load-petro-gb",
        "slug": "l-4407-gb-air-cooler-loads",
        "featured_case": "L-4407-V1",
        "guidance": ("Use this for the frame below air coolers, for the wind and for the running fans."),
        "formulas_latex": [
            r"F_L = 1.3 \beta_z \mu_z w_d L h, \quad F_B = 1.3 \beta_z \mu_z w_d B h",
            r"F_{vk} = 1.5 G_k",
            r"F_{dk} = 0.3 G_k \ (n = 1), \ 0.6 G_k \ (n = 2), \ 0.3 G_k \max(2,\ \sqrt{n}) \ (n > 2)",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4408": {
        "group": "load-petro-gb",
        "slug": "l-4408-gb-member-ladder-wind",
        "featured_case": "L-4408-V1",
        "guidance": ("Use this for the bare steel of a frame or platform, item by item."),
        "formulas_latex": [
            r"F = \mu_s \beta_z \mu_z w_d A",
            r"\mu_s = 0.7 \text{ (tube)}, \ 1.3 \text{ (sections, ladders, stairs)}, \ 1.3 \text{ or } 1.0 \text{ (handrail)}",
            r"A = 0.26 l \text{ (handrail)}, \ 0.13 l \text{ (ladder)}, \ 0.20 l \text{ (caged ladder)}, \ 1.0 l \text{ (stair, side)}",
            r"A = b l \text{ (member)}, \quad A = 0.5 b l \text{ (stair, front)}",
            r"w_d = \max(w_0,\ 0.35), \ 0.15 \text{ in the water test}, \ 0.30 \text{ with an outdoor crane}",
        ],
    },
    "mechanical/L-4409": {
        "group": "wind-gb",
        "slug": "l-4409-gb-chimney-wind",
        "featured_case": "L-4409-V1",
        "guidance": (
            "Use this section by section for concrete and steel chimneys, and once per mode for the resonance check."
        ),
        "formulas_latex": [
            r"w_d = \max(w_0,\ 0.35) \ (\times 1.1 \text{ for safety class 1})",
            r"w_k = \beta_z \mu_s \mu_z w_d, \quad q_k = w_k d_z",
            r"M_{in} = 0.314 \mu_z w_d r^2, \quad M_{out} = 0.272 \mu_z w_d r^2",
            r"v_{cr} = \dfrac{d}{S_t T_j}, \quad v_H = 40 \sqrt{\mu_H w_d}, \quad Re = 69000 v_{cr} d",
            r"H_1 = H \left(\dfrac{v_{cr}}{1.2 v_H}\right)^{1/\alpha_r}, \quad H_2 = H \left(\dfrac{1.3 v_{cr}}{v_H}\right)^{1/\alpha_r} \le H",
        ],
    },
    "mechanical/L-4410": {
        "group": "wind-gb",
        "slug": "l-4410-gb-scaffold-wind-load",
        "featured_case": "L-4410-V1",
        "guidance": (
            "Use this for scaffolds tied to a building, for the wall ties and for guard nets and edge formwork at the working level."
        ),
        "formulas_latex": [
            r"w_k = \beta_z \mu_z \mu_s w_0, \quad \varphi = \dfrac{1.2 A_n}{A_w}",
            r"\text{closed with net, } \varphi \ge 0.8\text{: } \mu_s = 1.0 \varphi \text{ or } 1.3 \varphi \le 1.0",
            r"\text{open frame: } \mu_s = 1.2 \varphi; \quad \text{guard net } 1.0; \quad \text{formwork } 1.3",
            r"q_k = w_k l_a, \quad N_w = w_k n_a l_a h_w",
        ],
    },
    "mechanical/L-5002": {
        "group": "snow-asce",
        "slug": "l-5002-asce-flat-roof-snow",
        "featured_case": "L-5002-V1",
        "guidance": (
            "Use this first for snow on a roof to ASCE 7-02. The other snow calculations start from its result."
        ),
        "formulas_latex": [
            r"p_{f,1} = 0.7 C_e C_t I p_g",
            r"p_{min} = I \min(p_g,\ 20\ \text{lb/ft}^2)",
            r"\text{monoslope } \theta < 15^\circ; \quad \text{hip, gable } \theta \le \dfrac{70}{W} + 0.5; \quad \text{curved} < 10^\circ",
            r"p_f = \max(p_{f,1},\ p_{min})\ \text{for low slopes, else } p_{f,1}",
            r"\Delta p_r = 5\ \text{lb/ft}^2 - (p_f - p_{f,1}) \ge 0",
        ],
    },
    "mechanical/L-5005": {
        "group": "snow-asce",
        "slug": "l-5005-asce-sloped-roof-snow",
        "featured_case": "L-5005-V1",
        "guidance": ("Use this after the flat roof snow load, for the balanced load on a sloped or curved roof."),
        "formulas_latex": [
            r"C_s = 1 - \dfrac{\theta - \theta_1}{70^\circ - \theta_1}, \quad 0 \le C_s \le 1",
            r"C_t \le 1.0\text{: } \theta_1 = 5^\circ, 30^\circ; \quad C_t = 1.1\text{: } 10^\circ, 37.5^\circ; \quad C_t = 1.2\text{: } 15^\circ, 45^\circ",
            r"p_s = C_s p_f",
            r"p_{ice} = 2 p_f",
        ],
    },
    "mechanical/L-5007": {
        "group": "snow-asce",
        "slug": "l-5007-asce-partial-snow",
        "featured_case": "L-5007-V1",
        "guidance": (
            "Use this for continuous purlins and roof beams, and for beams with cantilevers, after the balanced snow load is known."
        ),
        "formulas_latex": [
            r"w_s = p_s b",
            r"\text{case 1: } w_s \text{ on one exterior span}, \ \tfrac{1}{2} w_s \text{ on all others}",
            r"\text{case 2: } \tfrac{1}{2} w_s \text{ on one exterior span}, \ w_s \text{ on all others}",
            r"\text{case 3: } w_s \text{ on two adjacent spans}, \ \tfrac{1}{2} w_s \text{ on all others}",
            r"M_{i-1} L_i + 2 M_i (L_i + L_{i+1}) + M_{i+1} L_{i+1} = -\dfrac{w_i L_i^3 + w_{i+1} L_{i+1}^3}{4}",
        ],
    },
    "mechanical/L-5008": {
        "group": "snow-asce",
        "slug": "l-5008-asce-unbalanced-gable-snow",
        "featured_case": "L-5008-V1",
        "guidance": ("Use this for the frame and roof members of a gable or hip roof, beside the balanced snow load."),
        "formulas_latex": [
            r"\theta_{min} = \dfrac{70}{W} + 0.5",
            r"W \le 20\ \text{ft: } p_{lee} = \dfrac{1.5 p_s}{C_e}, \quad p_{wind} = 0",
            r"W > 20\ \text{ft: } p_{lee} = 1.2 \left(1 + \dfrac{\beta}{2}\right) \dfrac{p_s}{C_e}, \quad p_{wind} = 0.3 p_s",
            r"\beta = 1.5 - 0.025 p_g, \quad 0.5 \le \beta \le 1.0",
        ],
    },
    "mechanical/L-5009": {
        "group": "snow-asce",
        "slug": "l-5009-asce-curved-roof-snow",
        "featured_case": "L-5009-V1",
        "guidance": ("Use this for arch, vault, dome and sawtooth roofs, beside the balanced snow load."),
        "formulas_latex": [
            r"\text{curved: } p_c = 0.5 p_f; \quad \text{windward side: } 0",
            r"\theta_e < 30^\circ\text{: } p_e = \dfrac{2 p_f C_s(\theta_e)}{C_e}",
            r"\theta_e \ge 30^\circ\text{: } p_{30} = \dfrac{2 p_f C_s(30^\circ)}{C_e}, \quad p_e = \dfrac{2 p_f C_s(\theta_e)}{C_e}",
            r"\text{sawtooth: } p_c = 0.5 p_f, \quad p_v = \dfrac{2 p_f}{C_e} \le p_c + \gamma h_r",
            r"\gamma = 0.13 p_g + 14 \le 30",
        ],
    },
    "mechanical/L-5010": {
        "group": "snow-asce",
        "slug": "l-5010-asce-snow-drift",
        "featured_case": "L-5010-V1",
        "guidance": (
            "Use this wherever a roof is next to something higher: a roof step, a taller building, a parapet or rooftop equipment."
        ),
        "formulas_latex": [
            r"\gamma = 0.13 p_g + 14 \le 30, \quad h_b = \dfrac{p_b}{\gamma}, \quad h_c = h - h_b",
            r"h_d(l) = 0.43 \sqrt[3]{l}\, \sqrt[4]{p_g + 10} - 1.5",
            r"\text{step: } h_d = \max(h_d(l_u),\ 0.75 h_d(l_l)); \quad \text{parapet, projection: } h_d = 0.75 h_d(l_p)",
            r"h_d \le h_c\text{: } w = 4 h_d; \quad h_d > h_c\text{: } w = \dfrac{4 h_d^2}{h_c} \le 8 h_c",
            r"p_d = \gamma h_d; \quad \text{adjacent structure: } \times \dfrac{20 - s}{20}",
        ],
    },
    "mechanical/L-5013": {
        "group": "snow-asce",
        "slug": "l-5013-asce-sliding-snow",
        "featured_case": "L-5013-V1",
        "guidance": ("Use this for a lower roof or canopy under the eave of a sloped roof."),
        "formulas_latex": [
            r"\text{slippery: } \theta > \tfrac{1}{4}\ \text{on } 12; \quad \text{other: } \theta > 2\ \text{on } 12",
            r"P_0 = 0.4 p_f W",
            r"p_{sl} = \dfrac{P_0}{15\ \text{ft}}",
            r"P_{sl} = P_0 \dfrac{b_l}{15\ \text{ft}}\ \text{for } b_l < 15\ \text{ft}",
            r"p_{tot} = p_b + p_{sl}",
        ],
    },
    "mechanical/L-5101": {
        "group": "snow-eurocode",
        "slug": "l-5101-en-ground-snow-load",
        "featured_case": "L-5101-V1",
        "guidance": ("Use this first for a site in Europe, before the snow load on the roof."),
        "formulas_latex": [
            r"\text{Alpine: } s_k = (0.642 Z + 0.009)\left[1 + \left(\dfrac{A}{728}\right)^2\right]; \quad \text{Central East: } (0.264 Z - 0.002)\left[1 + \left(\dfrac{A}{256}\right)^2\right]",
            r"\text{Greece: } (0.420 Z - 0.030)\left[1 + \left(\dfrac{A}{917}\right)^2\right]; \quad \text{Iberian: } (0.190 Z - 0.095)\left[1 + \left(\dfrac{A}{524}\right)^2\right]; \quad \text{Mediterranean: } (0.498 Z - 0.209)\left[1 + \left(\dfrac{A}{452}\right)^2\right]",
            r"\text{Central West: } s_k = 0.164 Z - 0.082 + \dfrac{A}{966}; \quad \text{Sweden, Finland: } 0.790 Z + 0.375 + \dfrac{A}{336}; \quad \text{UK, Ireland: } 0.140 Z - 0.1 + \dfrac{A}{501}",
        ],
    },
    "mechanical/L-5102": {
        "group": "snow-eurocode",
        "slug": "l-5102-en-roof-snow-load",
        "featured_case": "L-5102-V1",
        "guidance": (
            "Use this to turn the ground snow load into the roof snow load with the shape, exposure and thermal coefficients, including the exceptional snow and exceptional drift situations."
        ),
        "formulas_latex": [
            r"s = \mu_i C_e C_t s_k, \quad s = \mu_i C_e C_t C_{esl} s_k, \quad s = \mu_i s_k",
            r"C_e = 0.8,\ 1.0,\ 1.2; \quad C_{esl} = 2.0",
        ],
    },
    "mechanical/L-5104": {
        "group": "snow-eurocode",
        "slug": "l-5104-en-pitched-roof-snow",
        "featured_case": "L-5104-V1",
        "guidance": (
            "Use this for the snow shape coefficient of monopitch and pitched roofs and the two drifted cases with half the load on one slope."
        ),
        "formulas_latex": [
            r"\mu_1 = 0.8\ (\alpha \le 30^\circ),\ 0.8(60 - \alpha)/30,\ 0\ (\alpha \ge 60^\circ)",
            r"\text{(ii) } 0.5\mu_1(\alpha_1) \mid \mu_1(\alpha_2); \quad \text{(iii) } \mu_1(\alpha_1) \mid 0.5\mu_1(\alpha_2)",
        ],
    },
    "mechanical/L-5105": {
        "group": "snow-eurocode",
        "slug": "l-5105-en-multispan-roof-snow",
        "featured_case": "L-5105-V1",
        "guidance": (
            "Use this for the extra snow in the valleys of multi-span roofs from the mean slope of the two sides."
        ),
        "formulas_latex": [
            r"\bar\alpha = (\alpha_1 + \alpha_2)/2",
            r"\mu_2 = 0.8 + 0.8\bar\alpha/30\ (\bar\alpha \le 30^\circ),\ 1.6\ (30^\circ < \bar\alpha \le 60^\circ)",
        ],
    },
    "mechanical/L-5106": {
        "group": "snow-eurocode",
        "slug": "l-5106-en-cylindrical-roof-snow",
        "featured_case": "L-5106-V1",
        "guidance": (
            "Use this for barrel-vault and arched roofs: the drifted coefficient from the rise-to-span ratio and the width over which it acts."
        ),
        "formulas_latex": [
            r"\mu_3 = 0.2 + 10h/b \le 2.0\ (\beta \le 60^\circ)",
            r"R = \dfrac{b^2/4 + h^2}{2h}, \quad l_s = 2R\sin(\min(60^\circ, \beta_e))",
        ],
    },
    "mechanical/L-5107": {
        "group": "snow-eurocode",
        "slug": "l-5107-en-abutting-roof-drift",
        "featured_case": "L-5107-V1",
        "guidance": (
            "Use this for the snow drift on a lower roof next to a taller building, including snow sliding off a steep upper roof."
        ),
        "formulas_latex": [
            r"\mu_w = \dfrac{b_1 + b_2}{2h} \le \dfrac{\gamma h}{s_k}, \ 0.8 \le \mu_w \le 4; \quad l_s = 2h,\ 5 \le l_s \le 15\ \text{m}",
            r"\mu_2 = \mu_s + \mu_w, \quad \mu_s = 0\ (\alpha \le 15^\circ)",
        ],
    },
    "mechanical/L-5108": {
        "group": "snow-eurocode",
        "slug": "l-5108-en-obstruction-drift",
        "featured_case": "L-5108-V1",
        "guidance": ("Use this for snow drifting against parapets, plant rooms and other obstructions on flat roofs."),
        "formulas_latex": [
            r"\mu_1 = 0.8, \quad \mu_2 = \gamma h/s_k,\ 0.8 \le \mu_2 \le 2.0",
            r"l_s = 2h,\ 5 \le l_s \le 15\ \text{m}",
        ],
    },
    "mechanical/L-5109": {
        "group": "snow-eurocode",
        "slug": "l-5109-en-snow-overhang",
        "featured_case": "L-5109-V1",
        "guidance": (
            "Use this for the extra line load at the edge of a cantilevered roof from snow overhanging the eaves."
        ),
        "formulas_latex": [
            r"s_e = k s^2/\gamma, \quad \gamma = 3\ \text{kN/m}^3",
            r"k = 3/d \le d\gamma",
        ],
    },
    "mechanical/L-5110": {
        "group": "snow-eurocode",
        "slug": "l-5110-en-snowguard-force",
        "featured_case": "L-5110-V1",
        "guidance": ("Use this for the force on snowguards or other obstacles from snow sliding down a pitched roof."),
        "formulas_latex": [
            r"F_s = s\,b\sin\alpha",
            r"F = F_s e",
        ],
    },
    "mechanical/L-5111": {
        "group": "snow-eurocode",
        "slug": "l-5111-en-exceptional-drift",
        "featured_case": "L-5111-V1",
        "guidance": ("Use this where the National Annex asks for exceptional snow drifts as an accidental load."),
        "formulas_latex": [
            r"s_d = \mu_d s_k",
            r"\text{valley: } \mu = \min\left[\dfrac{2 h}{s_k},\ \dfrac{2 b_3}{l_{s1} + l_{s2}},\ 5\right], \quad l_{s1} = b_1,\ l_{s2} = b_2",
            r"\text{taller structure, parapet: } \mu = \min\left[\dfrac{2 h}{s_k},\ \dfrac{2 b}{l_s},\ 8\right], \quad l_s = \min(5 h,\ b_1,\ 15\ \text{m}), \quad b = \max(b_1,\ b_2)",
            r"\text{obstruction: } \mu = \min\left[\dfrac{2 h}{s_k},\ 5\right], \quad \text{canopy also } \dfrac{2 b}{l_s}; \quad l_s = \min(5 h,\ b_1)",
            r"\text{taller structure: } \mu_d = \mu \dfrac{60 - \alpha}{30}\ (30° < \alpha < 60°), \quad \mu_r = \mu \dfrac{30 - \alpha}{15}\ (15° < \alpha \le 30°)",
        ],
    },
    "mechanical/L-5113": {
        "group": "snow-eurocode",
        "slug": "l-5113-en-snow-density",
        "featured_case": "L-5113-V1",
        "guidance": (
            "Use this for the bulk weight density of snow by age and the snow depth that goes with a snow load."
        ),
        "formulas_latex": [
            r"\gamma = 1.0,\ 2.0,\ 2.5\text{–}3.5,\ 4.0\ \text{kN/m}^3",
            r"d = s/\gamma",
        ],
    },
    "mechanical/L-5202": {
        "group": "snow-gb",
        "slug": "l-5202-gb-roof-snow-load",
        "featured_case": "L-5202-V2",
        "guidance": (
            "Use this for the characteristic snow load on a roof to Chinese codes. Give the basic snow "
            "pressure of the site and either μ_r or the roof shape and slope. For light or long-span roofs "
            "that are sensitive to snow give the 100-year snow pressure; for mountain sites without local "
            "data choose mountain. The snow zone gives the quasi-permanent factor. City snow pressures are "
            "not included."
        ),
        "formulas_latex": [
            r"s_k = \mu_r\, s_0",
            r"s_0 \to s_{100}\ \text{(snow-sensitive)}, \quad \times 1.2\ \text{(mountain, no data)}",
        ],
    },
    "mechanical/L-5203": {
        "group": "snow-gb",
        "slug": "l-5203-gb-snow-distribution",
        "featured_case": "L-5203-V3",
        "guidance": (
            "Use this for the roof snow distribution coefficient μ_r of single-pitch, duopitch and arch "
            "roofs, uniform and non-uniform. Give the slope of a pitched roof, or the rise and span of an "
            "arch. Steep roofs from 60° carry no snow where it can slide off. Multiply by the basic snow "
            "pressure in mechanical/L-5202; other roof shapes are other items of Table 7.2.1."
        ),
        "formulas_latex": [
            r"\mu_r = 1.0\ (\alpha \le 25^\circ) \ \ldots\ 0\ (\alpha \ge 60^\circ)",
            r"\text{duopitch, non-uniform: } 0.75\,\mu_r,\ 1.25\,\mu_r",
            r"\mu_r = \frac{l}{8 f},\ 0.4 \le \mu_r \le 1.0; \quad \mu_{r,m} = 0.2 + 10 \frac{f}{l} \le 2.0",
        ],
    },
    "mechanical/L-5204": {
        "group": "snow-gb",
        "slug": "l-5204-gb-snow-load-cases",
        "featured_case": "L-5204-V1",
        "guidance": (
            "Use this after the roof snow coefficients, to see which snow distributions each member must carry."
        ),
        "formulas_latex": [
            r"\text{slab, purlin: } s = \mu_{r,m} s_0",
            r"\text{truss, arch: } s = \mu_r s_0\ \text{(full span)}, \quad \mu_{r,m} s_0\ \text{(uneven)}, \quad \mu_r s_0\ \text{on half of the span}",
            r"\text{frame, column: } s = \mu_r s_0\ \text{(full span)}",
            r"R_{full} = \dfrac{\mu_r s_0 b L}{2}, \quad R_{half} = \dfrac{3 \mu_r s_0 b L}{8}, \quad V_{mid} = \dfrac{\mu_r s_0 b L}{8}",
        ],
    },
    "mechanical/L-5205": {
        "group": "snow-gb",
        "slug": "l-5205-gb-portal-frame-snow",
        "featured_case": "L-5205-V2",
        "guidance": (
            "Use this for the snow on light steel halls in China, with the drift beside a higher roof, a close "
            "building or a parapet. The basic snow pressure must have a return period of 100 years. The wind on the "
            "same halls is in L-4110 and L-4111."
        ),
        "formulas_latex": [
            r"S_k = \mu_r S_0",
            r"h_b = \dfrac{100 S_0}{\rho}",
            r"h_d = \max\left(0.416 \sqrt[3]{w_{b1}},\ 0.208 \sqrt[3]{w_{b2}}\right) \sqrt[4]{S_0 + 0.479} - 0.457",
            r"h_e = \min(h_d,\ h_r - h_b) \dfrac{6 - s}{6}, \quad \text{sliding snow: } 1.4 h_d",
            r"w_d = 4 h_d \ (h_d \le h_r - h_b), \ \text{else } \dfrac{4 h_d^2}{h_r - h_b} \le 8 (h_r - h_b), \quad w_e = w_d - s",
            r"S_{max} = \dfrac{h_e \rho}{100}, \quad S_{tot} = S_0 + S_{max}, \quad Q_d = \dfrac{S_{max} w_e}{2}",
        ],
    },
    "mechanical/L-5206": {
        "group": "snow-gb",
        "slug": "l-5206-gb-mountain-snow-pressure",
        "featured_case": "L-5206-V1",
        "guidance": (
            "Use this for a mountain site without snow measurements, or to get a snow pressure from snow depth and density."
        ),
        "formulas_latex": [
            r"\text{mountain site without data: } s = 1.2 s_0",
            r"s = h \rho g, \quad g = 9.8\ \text{m/s}^2",
            r"s_k = \mu_r s",
        ],
    },
    "mechanical/L-5207": {
        "group": "load-india",
        "slug": "l-5207-nbc-snow-load",
        "featured_case": "L-5207-V3",
        "guidance": (
            "Use this for the snow on a roof in Canada. S_s, S_r, T_ws and V_ws come from Table C-2 of the 2025 "
            "code. For a roof beside a higher one give step_height and the plan of the higher roof; add the lower "
            "roof areas for the cases II and III."
        ),
        "formulas_latex": [
            r"S = I_s \left[S_s C_b C_w C_s C_a C_T + S_r\right], \quad S_r \le S_s C_b C_w C_s C_a C_T",
            r"C_b = 0.8 \ (l_c \le 70), \quad 1 - 0.2 \exp\left(-\dfrac{l_c - 70}{100}\right), \quad l_c = 2 w - \dfrac{w^2}{l}",
            r"C_w = 1.25 - 0.00075 (-T_{ws})^{0.75} V_{ws}^3 \ge 0.5, \quad C_T = 1 - 0.01 T_{in} U_{roof} \sqrt{S_s}",
            r"F_{ws} = 0.019 (-T_{ws})^{0.45} V_{ws}^{1.6} + 0.45, \quad \gamma = \min(4.0,\ 0.43 S_s + 2.2)",
            r"C_{a0} = \min\left(\dfrac{\beta \gamma h}{C_b C_w S_s},\ \dfrac{F}{C_b C_w}\right), \quad F = 0.43 \beta F_{ws} \sqrt{\dfrac{\gamma (l_{cs} - 5 h_p')}{S_s}} + C_b C_w",
            r"x_d = 5 \dfrac{C_b C_w S_s}{\gamma} (C_{a0} - 1), \quad C_a = C_{a0} - (C_{a0} - 1) \dfrac{x}{x_d}",
            r"h_p' = h_p - \dfrac{0.8 S_s}{\gamma}, \quad 0 \le h_p' \le \dfrac{l_{cs}}{5}",
            r"C_a = F_{ws} \left(0.25 + \dfrac{\alpha}{20}\right) \ (\alpha \le 20^\circ), \quad 1.25 F_{ws} \ (\alpha > 20^\circ)",
        ],
    },
    "mechanical/L-5210": {
        "group": "load-basis",
        "slug": "l-5210-snow-code-comparison",
        "featured_case": "L-5210-V1",
        "guidance": ("Use this to see how far the roof snow loads of the three codes lie apart for one roof slope."),
        "formulas_latex": [
            r"s_{US} = 0.7 C_s C_e C_t I p_g \ge I \min(p_g,\ 0.96) \text{ below } 15^\circ",
            r"s_{EN} = \mu_1 C_{e,EN} C_{t,EN} s_k",
            r"s_{GB} = \mu_r s_0",
            r"s_{US,d} = 1.6 s_{US}, \quad s_{EN,d} = 1.5 s_{EN}, \quad s_{GB,d} = 1.5 s_{GB}",
        ],
    },
    "mechanical/L-5212": {
        "group": "load-india",
        "slug": "l-5212-nbc-snow-roof-projection",
        "featured_case": "L-5212-V1",
        "guidance": (
            "Use this for the snow drift beside a penthouse, chimney or rooftop unit in Canada. Give the "
            "height and the longest side of the projection. S_s, S_r, T_ws and V_ws come from "
            "mechanical/L-5211. Beside a higher roof use mechanical/L-5207."
        ),
        "formulas_latex": [
            r"C_{a0} = \min\left(\dfrac{0.67 \gamma h}{C_b C_w S_s},\ \dfrac{F_{ws} \gamma l_0}{7.5 C_b C_w S_s} + 1\right)",
            r"x_d = \min\left(3.35 h,\ \tfrac{2}{3} l_0\right)",
            r"C_a = C_{a0} - (C_{a0} - 1) \dfrac{x}{x_d}",
            r"S = I_s \left[S_s C_b C_w C_s C_a C_T + S_r\right], \quad S_r \le S_s C_b C_w C_s C_a C_T",
            r"F_{ws} = 0.019 (-T_{ws})^{0.45} V_{ws}^{1.6} + 0.45, \quad \gamma = \min(4.0,\ 0.43 S_s + 2.2)",
        ],
    },
    "mechanical/L-5213": {
        "group": "load-india",
        "slug": "l-5213-nbc-arch-dome-snow",
        "featured_case": "L-5213-V2",
        "guidance": (
            "Use this for the snow on a barrel roof or a dome in Canada. Give rise and span; the calculation "
            "finds the slopes, the uniform load and the unbalanced load on the downwind half. Without a "
            "distance the point is the edge."
        ),
        "formulas_latex": [
            r"S = I_s \left[S_s C_b C_w C_s C_a C_T + S_r\right], \quad S_r \le S_s C_b C_w C_s C_a C_T",
            r"\alpha_e \le 30^\circ: \quad C_a = \dfrac{F_{ws} x h}{0.03 C_b C_w b^2} \ \left(\dfrac{h}{b} \le 0.12\right), \quad \dfrac{4 F_{ws} x}{C_b C_w b}",
            r"\alpha_e > 30^\circ,\ x < x_{30}: \quad C_a = \dfrac{F_{ws} x h}{0.06 C_b C_w x_{30} b} \ \left(\dfrac{h}{b} \le 0.12\right), \quad \dfrac{2 F_{ws} x}{C_b C_w x_{30}}",
            r"\alpha_e > 30^\circ,\ x \ge x_{30}: \quad C_a = \dfrac{F_{ws} h}{0.06 C_b C_w b} \ \left(\dfrac{h}{b} \le 0.12\right), \quad \dfrac{2 F_{ws}}{C_b C_w}",
            r"C_a(x, y) = C_a(x, 0) \left(1 - \dfrac{y}{r}\right)",
            r"R = \dfrac{b^2 / 4 + h^2}{2 h}, \quad \sin \alpha = \dfrac{x}{R}",
        ],
    },
    "mechanical/L-5214": {
        "group": "load-india",
        "slug": "l-5214-nbc-valley-snow",
        "featured_case": "L-5214-V1",
        "guidance": (
            "Use this for the valley between two roof slopes in Canada. Give the horizontal distance from "
            "the valley to the peak; calculate each side on its own. Check all three cases for the rafters "
            "and the valley beam."
        ),
        "formulas_latex": [
            r"S = I_s \left[S_s C_b C_w C_s C_a C_T + S_r\right], \quad S_r \le S_s C_b C_w C_s C_a C_T",
            r"\text{II}: \quad C_a = \dfrac{1}{C_b} \ \left(x \le \dfrac{b}{4}\right), \quad \dfrac{0.5}{C_b} \ \left(x \le \dfrac{b}{2}\right)",
            r"\text{III}: \quad C_a = \dfrac{1.5}{C_b} \ \left(x \le \dfrac{b}{8}\right), \quad \dfrac{0.5}{C_b} \ \left(x \le \dfrac{b}{2}\right)",
        ],
    },
    "mechanical/L-5215": {
        "group": "load-india",
        "slug": "l-5215-nbc-sliding-snow",
        "featured_case": "L-5215-V1",
        "guidance": (
            "Use this for a lower roof below a sloped upper roof in Canada. Take the drift length and the "
            "peak drift load from mechanical/L-5207 and add the sliding snow of this calculation."
        ),
        "formulas_latex": [
            r"S = I_s \left[S_s C_b C_w C_s C_a C_T + S_r\right], \quad S_r \le S_s C_b C_w C_s C_a C_T",
            r"Q_s = 0.5 S l_u, \quad C_a = 1.0",
            r"p_0 = \dfrac{2 Q_s}{x_d}, \quad p_x = p_0 \left(1 - \dfrac{x}{x_d}\right)",
        ],
    },
    "mechanical/L-5216": {
        "group": "load-india",
        "slug": "l-5216-nbc-solar-panel-snow",
        "featured_case": "L-5216-V5",
        "guidance": (
            "Use this for a roof with solar panels in Canada. Give the panel width along its slope, the gaps "
            "and the height above the roof. The calculation finds which of the three panel classes applies. "
            "Compare the loads with those of the roof without panels."
        ),
        "formulas_latex": [
            r"S = I_s \left[S_s C_b C_w C_s C_a C_T + S_r\right], \quad S_r \le S_s C_b C_w C_s C_a C_T",
            r"d_s = \dfrac{C_b C_w S_s}{\gamma}, \quad h_e = h_g + w_p \sin \theta + t \cos \theta",
            r"\text{flush, } w_g \ge w_p: \quad C_a = 0 \text{ on panels}, \quad 2 \text{ over } w_p",
            r"\text{flush, } w_g < w_p: \quad C_a = 0 \text{ over } w_g, \quad 1 \text{ on the rest}, \quad 2 \text{ in gaps}",
            r"\text{raised, flat}: \quad C_a = 1, \quad x_u = \min(2 h_g,\ 2 w_g)",
            r"\text{raised, sloped}: \quad S_{max} = S_p(x - w_p) + S",
            r"\text{tilted}: \quad C_a = 2 \text{ over } w_p \cos \theta",
            r"C_n = 1.25, \quad 1.294 - 0.1471 (h_g - d_s), \quad 1.0; \quad x_n = 5 (h_e - d_s)",
        ],
    },
    "mechanical/L-5301": {
        "group": "snow-asce",
        "slug": "l-5301-asce-ice-thickness",
        "featured_case": "L-5301-V1",
        "guidance": (
            "Use this for lattice towers, guyed masts, cables, pipe bridges, signs and open platforms in freezing rain areas."
        ),
        "formulas_latex": [
            r"f_z = \left(\dfrac{z}{10}\right)^{0.10} \ (z \le 275\ \text{m}), \quad 1.4 \text{ above}",
            r"t_d = 2.0\, t\, I_i f_z K_{zt}^{0.35}",
        ],
    },
    "mechanical/L-5302": {
        "group": "snow-asce",
        "slug": "l-5302-asce-ice-weight",
        "featured_case": "L-5302-V1",
        "guidance": ("Use this after the design ice thickness, for each member, pipe, cable or plate."),
        "formulas_latex": [
            r"A_i = \pi t_d (D_c + t_d), \quad w_i = \rho_i g A_i",
            r"\text{plate: } V_i = \pi t_d A_s \times 0.8 \text{ (vertical) or } 0.6 \text{ (horizontal)}",
            r"\text{sphere, dome: } V_i = \pi t_d A_s, \ A_s = \pi r^2",
            r"W_i = \rho_i g V_i",
            r"b_i = b + 2 t_d",
        ],
    },
    "mechanical/L-5303": {
        "group": "snow-gb",
        "slug": "l-5303-gb-tower-ice-load",
        "featured_case": "L-5303-V1",
        "guidance": ("Use this for lattice towers, guyed masts, guys and cables in ice zones."),
        "formulas_latex": [
            r"t = \alpha_1 \alpha_2 b, \quad q_l = \pi t (d + t) \gamma",
            r"t = \alpha_2 b, \quad q_a = 0.6 \alpha_2 b \gamma",
            r"d_i = d + 2 t",
        ],
    },
    "mechanical/L-5304": {
        "group": "load-india",
        "slug": "l-5304-iso-atmospheric-icing",
        "featured_case": "L-5304-V2",
        "guidance": (
            "Use this for towers, masts, cables and wind turbines when the ice class of the site is known. "
            "Combine the reduced ice load with the full wind, and the full ice load with a reduced wind."
        ),
        "formulas_latex": [
            r"m = \rho \dfrac{\pi}{4} \left[(d + 2 t)^2 - d^2\right] \ \text{(glaze, } \rho = 900 \text{ kg/m}^3\text{)}, \quad m \text{ by class (rime)}",
            r"K_h = e^{0.01 H}",
            r"D = \sqrt{d^2 + \dfrac{4 m}{\pi \gamma}}",
            r"w = k q C D",
        ],
    },
    "mechanical/L-5305": {
        "group": "load-india",
        "slug": "l-5305-iced-conductor-wind",
        "featured_case": "L-5305-V2",
        "guidance": (
            "Use this for the load on a conductor, ground wire or guy with ice and wind at the same time. "
            "Give the ice and wind of the site, or one of the American loading districts. Use the resultant "
            "for sag and tension, and the transverse and vertical loads for the support."
        ),
        "formulas_latex": [
            r"w_i = \rho g \dfrac{\pi}{4} \left[(d + 2 t)^2 - d^2\right]",
            r"w_v = w_c + w_i, \quad w_t = p (d + 2 t)",
            r"w_r = \sqrt{w_v^2 + w_t^2} + K, \quad \tan \varphi = \dfrac{w_t}{w_v}",
            r"F_t = w_t L_w, \quad F_v = w_v L_v",
        ],
    },
    "mechanical/L-5402": {
        "group": "load-basis",
        "slug": "l-5402-gb-uniform-temperature",
        "featured_case": "L-5402-V1",
        "guidance": (
            "Use this for the temperature rise and drop that a building frame or an outdoor steel structure is designed for."
        ),
        "formulas_latex": [
            r"\text{exposed: } T_{s,max} = T_{max} + \Delta T_a, \quad T_{s,min} = T_{min} - \Delta T_a",
            r"\text{enclosed: } T_s = \dfrac{T_{out} + T_{in}}{2}",
            r"\Delta T_{k,rise} = T_{s,max} - T_{0,min}",
            r"\Delta T_{k,drop} = T_{s,min} - T_{0,max}",
        ],
    },
    "mechanical/L-5403": {
        "group": "load-basis",
        "slug": "l-5403-en-shade-air-temperature",
        "featured_case": "L-5403-V1",
        "guidance": (
            "Use this for the maximum and minimum air temperature before the temperature of a building element or bridge."
        ),
        "formulas_latex": [
            r"p = \dfrac{1}{R}",
            r"r_{max} = 0.781 - 0.056 \ln(-\ln(1 - p))",
            r"r_{min} = 0.393 - 0.156 \ln(-\ln(1 - p))",
            r"T_{max,p} = r_{max} T_{max} - 1.0\, \dfrac{H}{100}",
            r"T_{min,p} = r_{min} T_{min} - 0.5\, \dfrac{H}{100}",
        ],
    },
    "mechanical/L-5404": {
        "group": "load-basis",
        "slug": "l-5404-en-element-temperature",
        "featured_case": "L-5404-V1",
        "guidance": (
            "Use this for the temperature of a wall, roof or frame member and its uniform temperature component."
        ),
        "formulas_latex": [
            r"T_{out} = T_{air} + \Delta T_{solar}\ \text{(summer)}, \quad T_{air}\ \text{(winter)}",
            r"T(x) = T_{in} - \dfrac{R(x)}{R_{tot}} (T_{in} - T_{out})",
            r"R_{tot} = R_{in} + \sum \dfrac{h_i}{\lambda_i} + R_{out}",
            r"T = \tfrac{1}{2}(T_{in} + T_{out})\ \text{or}\ \tfrac{1}{2}(T_1 + T_2)",
            r"\Delta T_u = T - T_0",
        ],
    },
    "mechanical/L-5405": {
        "group": "load-basis",
        "slug": "l-5405-restrained-thermal-stress",
        "featured_case": "L-5405-V1",
        "guidance": (
            "Use this for the thermal movement of a structural member and the force on its supports when it cannot move freely."
        ),
        "formulas_latex": [
            r"\delta_0 = \alpha\, \Delta T\, L",
            r"\kappa = \dfrac{1}{1 + E A/(k_r L)}, \quad \kappa = 1\ \text{(rigid ends)}",
            r"\sigma = -\kappa\, E\, \dfrac{|\delta_0| - g}{L}\, \mathrm{sign}(\delta_0), \quad \sigma = 0\ (|\delta_0| \le g)",
            r"N = \sigma A",
            r"\delta = \delta_0 + \dfrac{\sigma L}{E}",
        ],
    },
    "mechanical/L-5406": {
        "group": "load-petro-gb",
        "slug": "l-5406-gb-rack-thermal-thrust",
        "featured_case": "L-5406-V1",
        "guidance": (
            "Use this for the horizontal load along the pipes on rack beams and columns, and for sliding vessel supports."
        ),
        "formulas_latex": [
            r"\text{equipment: } F_k = \mu G_k \ (T \ge 80\ ^\circ\text{C})",
            r"\text{rack: } F_{gk} = k_j \mu G_k, \quad F_{uk} = \dfrac{3 B_s k_j \Delta}{H^3}, \quad F_k = \min(F_{gk},\ F_{uk})",
            r"a = \dfrac{G_1}{G_k}; \quad n < 3\text{: } k_j = 1; \quad n = 3\text{: } 0.5 \ (a \le 0.5) \text{ to } 1 \ (a \ge 0.7)",
            r"n \ge 4\text{: } k_j = \dfrac{13 a - 1}{21 a + 1} \ge 0.2 \ (a \le 0.6), \text{ linear to } 1 \text{ at } a = 0.8",
            r"F_k = 0 \text{ for } T \le 40\ ^\circ\text{C}, \text{ for } n \ge 10 \text{ with } T < 130\ ^\circ\text{C}, \text{ or for } a < 0.15",
        ],
    },
    "mechanical/L-6001": {
        "group": "seismic-asce",
        "slug": "l-6001-asce-site-class",
        "featured_case": "L-6001-V1",
        "guidance": ("Use this first for earthquake loads to ASCE 7, with the soil data of the top 30 m."),
        "formulas_latex": [
            r"\bar{v}_s = \dfrac{\sum d_i}{\sum d_i / v_{si}}; \quad \text{likewise } \bar{N},\ \bar{s}_u",
            r"\bar{v}_s > 1500\text{: A}, \ > 760\text{: B}, \ > 370\text{: C}, \ > 180\text{: D}, \ \text{otherwise E (m/s)}",
            r"\bar{N} > 50\text{: C}, \ 15\ldots 50\text{: D}, \ < 15\text{: E}; \quad \bar{s}_u > 100\text{: C}, \ 50\ldots 100\text{: D}, \ < 50\text{: E (kPa)}",
            r"\text{more than 3 m of soft clay: at least E; special soils: F}",
        ],
    },
    "mechanical/L-6004": {
        "group": "seismic-asce",
        "slug": "l-6004-asce-design-acceleration",
        "featured_case": "L-6004-V1",
        "guidance": (
            "Use this after the site class, with S_S and S_1 from the hazard maps and F_a and F_v from the site tables."
        ),
        "formulas_latex": [
            r"S_{MS} = F_a S_S, \quad S_{M1} = F_v S_1",
            r"S_{DS} = \dfrac{2}{3} S_{MS}, \quad S_{D1} = \dfrac{2}{3} S_{M1}",
            r"T_S = \dfrac{S_{D1}}{S_{DS}}",
        ],
    },
    "mechanical/L-6005": {
        "group": "seismic-asce",
        "slug": "l-6005-asce-design-spectrum",
        "featured_case": "L-6005-V1",
        "guidance": (
            "Use this to read the design spectral acceleration at one period, for example for modal analysis."
        ),
        "formulas_latex": [
            r"T_S = \dfrac{S_{D1}}{S_{DS}}, \quad T_0 = 0.2 T_S",
            r"T < T_0\text{: } S_a = S_{DS} \left(0.4 + 0.6 \dfrac{T}{T_0}\right)",
            r"T_0 \le T \le T_S\text{: } S_a = S_{DS}",
            r"T > T_S\text{: } S_a = \dfrac{S_{D1}}{T}",
        ],
    },
    "mechanical/L-6007": {
        "group": "seismic-asce",
        "slug": "l-6007-vertical-spectrum",
        "featured_case": "L-6007-V1",
        "guidance": (
            "Use this for tanks, long spans, cantilevers and equipment that respond to vertical motion. For "
            "ordinary buildings the vertical effect in the load combinations is enough: see "
            "mechanical/L-6201."
        ),
        "formulas_latex": [
            r"S_{av} = 0.3 C_v S_{DS} \ (T_v \le 0.025), \quad 20 C_v S_{DS} (T_v - 0.025) + 0.3 C_v S_{DS} \ (T_v \le 0.05)",
            r"S_{av} = 0.8 C_v S_{DS} \ (T_v \le 0.15), \quad 0.8 C_v S_{DS} \left(\dfrac{0.15}{T_v}\right)^{0.75} \ (T_v \le 2.0)",
            r"S_{av} \ge \dfrac{S_a}{2}",
            r"S_{aMv} = 1.5 S_{av}",
        ],
    },
    "mechanical/L-6008": {
        "group": "seismic-asce",
        "slug": "l-6008-asce-seismic-design-category",
        "featured_case": "L-6008-V1",
        "guidance": ("Use this once S_DS and S_D1 are known: the category decides which rules and limits apply."),
        "formulas_latex": [
            r"S_{DS} < 0.167\text{: A}, \ < 0.33\text{: B}, \ < 0.50\text{: C}, \ \text{otherwise D}",
            r"S_{D1} < 0.067\text{: A}, \ < 0.133\text{: B}, \ < 0.20\text{: C}, \ \text{otherwise D}",
            r"\text{Seismic Use Group III: C in place of B, D in place of C}",
            r"S_1 \ge 0.75\text{: E (groups I, II), F (group III)}",
            r"I = 1.0,\ 1.25,\ 1.5\ \text{(groups I, II, III)}",
        ],
    },
    "mechanical/L-6010": {
        "group": "seismic-asce",
        "slug": "l-6010-pga-liquefaction",
        "featured_case": "L-6010-V1",
        "guidance": (
            "Use this to get the ground acceleration for a liquefaction check. Take the mapped value from "
            "the maps of the edition in force."
        ),
        "formulas_latex": [
            r"PGA_M = F_{PGA} \, PGA",
        ],
    },
    "mechanical/L-6012": {
        "group": "seismic-asce",
        "slug": "l-6012-asce-index-force",
        "featured_case": "L-6012-V1",
        "guidance": (
            "Use this for buildings in design category A, and for the minimum tie force between parts of any structure."
        ),
        "formulas_latex": [
            r"F_x = 0.01\, w_x, \quad V = 0.01\, W",
            r"F_t = \max(0.133 S_{DS},\ 0.05)\, w_p",
            r"F_c = 0.05 R_{DL}",
        ],
    },
    "mechanical/L-6102": {
        "group": "seismic-asce",
        "slug": "l-6102-asce-effective-seismic-weight",
        "featured_case": "L-6102-V1",
        "guidance": ("Use this before the base shear, once for the building or once per level."),
        "formulas_latex": [
            r"W = D + 0.25 L_s + \max(g_p,\ 0.48)\, A_p + W_e + W_{sn}",
            r"W_{sn} = 0.2 p_f A_r \ (p_f > 1.44\ \text{kN/m}^2), \ \text{otherwise } 0",
        ],
    },
    "mechanical/L-6103": {
        "group": "seismic-asce",
        "slug": "l-6103-asce-approximate-period",
        "featured_case": "L-6103-V1",
        "guidance": (
            "Use this for the period in the seismic base shear when no analysis is available, or to limit a calculated period."
        ),
        "formulas_latex": [
            r"T_a = C_t h_n^x \quad (h_n \text{ in ft; steel frame } 0.028,\ 0.8; \text{ concrete frame } 0.016,\ 0.9; \text{ eccentric bracing } 0.03,\ 0.75; \text{ other } 0.02,\ 0.75)",
            r"T_a = 0.1 N",
            r"T_a = \dfrac{0.0019 h_n}{\sqrt{C_w}}, \quad C_w = \dfrac{100}{A_B} \sum \left(\dfrac{h_n}{h_i}\right)^2 \dfrac{A_i}{1 + 0.83 (h_i / D_i)^2}",
            r"T = \min(T_{calc},\ C_u T_a)",
        ],
    },
    "mechanical/L-6104": {
        "group": "seismic-asce",
        "slug": "l-6104-asce-seismic-base-shear",
        "featured_case": "L-6104-V1",
        "guidance": (
            "Use this for the total horizontal seismic force of a building by the equivalent lateral force procedure."
        ),
        "formulas_latex": [
            r"C_s = \dfrac{S_{DS}}{R / I} \le \dfrac{S_{D1}}{T (R / I)}",
            r"C_s \ge 0.044 S_{DS} I; \quad \text{categories E, F: } C_s \ge \dfrac{0.5 S_1}{R / I}",
            r"V = C_s W",
        ],
    },
    "mechanical/L-6106": {
        "group": "seismic-asce",
        "slug": "l-6106-asce-vertical-distribution",
        "featured_case": "L-6106-V1",
        "guidance": ("Use this after the base shear to get the force at each level."),
        "formulas_latex": [
            r"F_x = C_{vx} V, \quad C_{vx} = \dfrac{w_x h_x^k}{\sum w_i h_i^k}",
            r"k = 1\ (T \le 0.5\ \text{s}),\ 2\ (T \ge 2.5\ \text{s}),\ \text{straight line between}",
            r"V_x = \sum_{i \ge x} F_i, \quad M_x = \sum_{i \ge x} F_i (h_i - h_x)",
            r"M_f = 0.75 M_0",
        ],
    },
    "mechanical/L-6108": {
        "group": "seismic-asce",
        "slug": "l-6108-asce-accidental-torsion",
        "featured_case": "L-6108-V1",
        "guidance": ("Use this for the torsional moment of each storey when the floors are not flexible diaphragms."),
        "formulas_latex": [
            r"M_{ta} = 0.05 B F_x, \quad M_{t0} = e F_x",
            r"A_x = \left(\dfrac{\delta_{max}}{1.2\, \delta_{avg}}\right)^2, \quad 1 \le A_x \le 3",
            r"M_t = M_{t0} \pm A_x M_{ta}",
        ],
    },
    "mechanical/L-6109": {
        "group": "seismic-asce",
        "slug": "l-6109-asce-storey-drift",
        "featured_case": "L-6109-V1",
        "guidance": (
            "Use this to turn elastic deflections under the seismic forces into the design drift and check it."
        ),
        "formulas_latex": [
            r"\delta_x = \dfrac{C_d \delta_{xe}}{I}",
            r"\Delta = (\delta_x - \delta_{x,b})\, a_d",
            r"\Delta \le \Delta_a = \left(\dfrac{\Delta_a}{h_{sx}}\right) h_{sx}",
        ],
    },
    "mechanical/L-6110": {
        "group": "seismic-asce",
        "slug": "l-6110-asce-p-delta",
        "featured_case": "L-6110-V1",
        "guidance": ("Use this for each storey after the drift check to see if P-delta effects count."),
        "formulas_latex": [
            r"\theta = \dfrac{P_x \Delta}{V_x h_{sx} C_d}",
            r"\theta_{max} = \dfrac{0.5}{\beta C_d} \le 0.25",
            r"0.10 < \theta \le \theta_{max}\text{: } \Delta_2 = \dfrac{\Delta}{1 - \theta}",
        ],
    },
    "mechanical/L-6111": {
        "group": "seismic-asce",
        "slug": "l-6111-asce-simplified-analysis",
        "featured_case": "L-6111-V1",
        "guidance": ("Use this for ordinary buildings of up to two storeys, or three when light-framed."),
        "formulas_latex": [
            r"V = \dfrac{1.2 S_{DS}}{R} W",
            r"F_x = \dfrac{1.2 S_{DS}}{R} w_x",
            r"\Delta = 0.01 h_{sx}",
        ],
    },
    "mechanical/L-6201": {
        "group": "seismic-asce",
        "slug": "l-6201-asce-seismic-load-effect",
        "featured_case": "L-6201-V1",
        "guidance": ("Use this to form the seismic term of the load combinations for one member."),
        "formulas_latex": [
            r"E = \rho Q_E + 0.2 S_{DS} D",
            r"E = \rho Q_E - 0.2 S_{DS} D",
            r"\text{special: } E = \Omega_0 Q_E \pm 0.2 S_{DS} D",
        ],
    },
    "mechanical/L-6203": {
        "group": "seismic-asce",
        "slug": "l-6203-asce-redundancy-factor",
        "featured_case": "L-6203-V1",
        "guidance": (
            "Use this for each storey and direction in design categories D, E and F, and take the largest value."
        ),
        "formulas_latex": [
            r"\rho_x = 2 - \dfrac{20}{r_{max} \sqrt{A_x}} \quad (A_x \text{ in ft}^2)",
            r"r_{max} = \dfrac{V_{el}}{V_x}; \quad \text{shear wall: } \times \dfrac{10}{l_w} \quad (l_w \text{ in ft})",
            r"\text{dual system: } 0.8 \rho_x",
            r"1.0 \le \rho \le 1.5; \quad \text{categories A, B, C: } \rho = 1.0",
        ],
    },
    "mechanical/L-6204": {
        "group": "seismic-asce",
        "slug": "l-6204-asce-plan-irregularity",
        "featured_case": "L-6204-V1",
        "guidance": (
            "Use this early in design: irregular plans change the permitted analysis and raise some design forces."
        ),
        "formulas_latex": [
            r"\text{1a: } \dfrac{\Delta_{max}}{\Delta_{avg}} > 1.2, \quad \text{1b: } > 1.4",
            r"\text{2: both projections} > 15\,\%",
            r"\text{3: openings or stiffness change} > 50\,\%",
            r"\text{4: out-of-plane offset; 5: nonparallel system}",
        ],
    },
    "mechanical/L-6205": {
        "group": "seismic-asce",
        "slug": "l-6205-asce-vertical-irregularity",
        "featured_case": "L-6205-V1",
        "guidance": (
            "Use this with the stiffness, weight, width and strength of each storey, from the bottom to the top."
        ),
        "formulas_latex": [
            r"\text{1a: } k_i < 0.7 k_{i+1} \text{ or } 0.8 k_{avg}; \quad \text{1b: } k_i < 0.6 k_{i+1} \text{ or } 0.7 k_{avg}",
            r"\text{2: } w_i > 1.5 w_j",
            r"\text{3: } b_i > 1.3 b_j",
            r"\text{5: } V_i < 0.8 V_{i+1}",
        ],
    },
    "mechanical/L-6206": {
        "group": "seismic-asce",
        "slug": "l-6206-asce-analysis-procedure",
        "featured_case": "L-6206-V1",
        "guidance": (
            "Use this after the irregularity checks to see if the equivalent lateral force procedure is enough."
        ),
        "formulas_latex": [
            r"\text{A: all procedures}",
            r"\text{B, C: all but the index force; simplified for low buildings of group I}",
            r"\text{D, E, F: equivalent lateral force for } T < 3.5 T_S \text{, light frames and low buildings}",
        ],
    },
    "mechanical/L-6207": {
        "group": "seismic-asce",
        "slug": "l-6207-asce-orthogonal-combination",
        "featured_case": "L-6207-V1",
        "guidance": ("Use this for corner columns and other members that take earthquake forces from both directions."),
        "formulas_latex": [
            r"E_1 = E_x + 0.3 E_y, \quad E_2 = 0.3 E_x + E_y",
            r"\text{needed for nonparallel systems (C to F) and shared members with } E \ge 0.2 \phi P_n \text{ (D to F)}",
        ],
    },
    "mechanical/L-6208": {
        "group": "seismic-asce",
        "slug": "l-6208-asce-diaphragm-force",
        "featured_case": "L-6208-V1",
        "guidance": (
            "Use this for the floor and roof diaphragms, which see larger forces than the storey distribution gives."
        ),
        "formulas_latex": [
            r"F_{px} = \dfrac{\sum_{i \ge x} F_i}{\sum_{i \ge x} w_i} w_{px}",
            r"0.2 S_{DS} I w_{px} \le F_{px} \le 0.4 S_{DS} I w_{px}",
            r"\text{plus the transfer force } F_{tr}",
        ],
    },
    "mechanical/L-6209": {
        "group": "seismic-asce",
        "slug": "l-6209-diaphragm-forces-rs",
        "featured_case": "L-6209-V1",
        "guidance": (
            "Use this for precast concrete diaphragms, and where you want the other method for cast-in-place "
            "concrete or wood. The usual method is in mechanical/L-6208. Run it once for each level."
        ),
        "formulas_latex": [
            r"F_{px} = \dfrac{C_{px}}{R_s} w_{px} \ge 0.2 S_{DS} I_e w_{px}, \quad F_{col} = 1.5 F_{px}",
            r"C_{p0} = 0.4 S_{DS} I_e, \quad C_{pn} = \sqrt{(\Gamma_{m1} \Omega_0 C_s)^2 + (\Gamma_{m2} C_{s2})^2}",
            r"C_{s2} = \min\left[(0.15 n + 0.25) I_e S_{DS},\ I_e S_{DS},\ \dfrac{I_e S_{D1}}{0.03 (n - 1)}\right], \quad C_{s2} = 0 \ (n = 1)",
            r"\Gamma_{m1} = 1 + \dfrac{z_s}{2}\left(1 - \dfrac{1}{n}\right), \quad \Gamma_{m2} = 0.9 z_s \left(1 - \dfrac{1}{n}\right)^2",
            r"C_{px} = C_{p0} + (C_{pn} - C_{p0}) \dfrac{h_x}{h_n} \ (n \le 2), \quad C_{p0} \ (h_x \le 0.8 h_n) \text{ then linear to } C_{pn} \ (n \ge 3)",
        ],
    },
    "mechanical/L-6210": {
        "group": "seismic-asce",
        "slug": "l-6210-asce-collector-force",
        "featured_case": "L-6210-V1",
        "guidance": ("Use this for the beams that drag diaphragm shear into braced frames or shear walls."),
        "formulas_latex": [
            r"Q_m = \Omega_0 Q_E \le Q_{cap}",
            r"\text{A, B: } Q_c = Q_E; \quad \text{C: } Q_c = Q_m; \quad \text{D, E, F: } Q_c = \max(Q_m,\ Q_{px})",
            r"\text{light-frame walls: } Q_c = \max(Q_E,\ Q_{px}), \ 1.25 Q_E \text{ when irregular}",
        ],
    },
    "mechanical/L-6211": {
        "group": "seismic-asce",
        "slug": "l-6211-asce-wall-anchorage",
        "featured_case": "L-6211-V1",
        "guidance": ("Use this for the ties between heavy walls and the floors or roof that hold them."),
        "formulas_latex": [
            r"w_w = g_w h_t",
            r"f_a \ge \max(0.133 S_{DS},\ 0.05)\, w_w, \quad f_a \ge 4.09\ \text{kN/m}",
            r"\text{B up: } f_a \ge \max(0.4 S_{DS} I w_w,\ 0.1 w_w,\ 5.84 S_{DS} I)",
            r"\text{C up: } f_a \ge 0.8 S_{DS} I w_w \text{ (flexible)}, \ f_a \ge F_p \text{ with } a_p = 1,\ R_p = 2.5 \text{ (rigid)}",
            r"F_a = f_a s, \quad F_{st} = 1.4 F_a",
        ],
    },
    "mechanical/L-6212": {
        "group": "seismic-asce",
        "slug": "l-6212-asce-building-separation",
        "featured_case": "L-6212-V1",
        "guidance": (
            "Use this for seismic joints, with the elastic deflections of both structures at the same height."
        ),
        "formulas_latex": [
            r"\delta_a = \dfrac{C_{da} \delta_{ea}}{I_a}, \quad \delta_b = \dfrac{C_{db} \delta_{eb}}{I_b}",
            r"s_{min} = \delta_a + \delta_b",
        ],
    },
    "mechanical/L-6301": {
        "group": "seismic-asce",
        "slug": "l-6301-asce-component-force",
        "featured_case": "L-6301-V1",
        "guidance": ("Use this for the anchorage of equipment, tanks, pipes, ceilings and walls in or on a building."),
        "formulas_latex": [
            r"F_p = \dfrac{0.4 a_p S_{DS} W_p}{R_p / I_p} \left(1 + 2 \dfrac{z}{h}\right)",
            r"0.3 S_{DS} I_p W_p \le F_p \le 1.6 S_{DS} I_p W_p",
            r"F_{pv} = \pm 0.2 S_{DS} W_p",
        ],
    },
    "mechanical/L-6308": {
        "group": "seismic-asce",
        "slug": "l-6308-seismic-anchor-reactions",
        "featured_case": "L-6308-V1",
        "guidance": (
            "Use this after the component force to size the anchor bolts of pumps, cabinets, tanks and skids."
        ),
        "formulas_latex": [
            r"M_o = F_p h_g",
            r"N_t = M_o \left| S^{-1} r_i \right| - (\gamma_{min} W_p - F_{pv}) \left(\dfrac{1}{n} + r_i^T S^{-1} e\right), \quad S = \sum r_i r_i^T",
            r"N_c = M_o \left| S^{-1} r_i \right| + (\gamma_{max} W_p + F_{pv}) \left(\dfrac{1}{n} + r_i^T S^{-1} e\right)",
            r"V_a = \max_u \left| \dfrac{F_p u}{n} + \dfrac{F_p (e \times u)\, k \times r_i}{\sum r^2} \right|",
        ],
    },
    "mechanical/L-6309": {
        "group": "seismic-asce",
        "slug": "l-6309-asce-anchor-design-force",
        "featured_case": "L-6309-V1",
        "guidance": (
            "Use this for anchors embedded in concrete or masonry, after the force in the connected part is known."
        ),
        "formulas_latex": [
            r"F_a = \min(\phi R_c,\ 1.3 F_c,\ F_{max})",
        ],
    },
    "mechanical/L-6310": {
        "group": "seismic-asce",
        "slug": "l-6310-asce-isolated-equipment",
        "featured_case": "L-6310-V1",
        "guidance": ("Use this for fans, chillers and generators on spring isolators."),
        "formulas_latex": [
            r"F_s = 2 F_p \ (g_s > 6.35\ \text{mm}), \quad \text{otherwise } F_s = F_p",
            r"T_p = 2\pi \sqrt{\dfrac{W_p}{K_p g}}",
        ],
    },
    "mechanical/L-6311": {
        "group": "seismic-asce",
        "slug": "l-6311-asce-relative-displacement",
        "featured_case": "L-6311-V1",
        "guidance": ("Use this for pipes, cladding and stairs that span between floors or between two buildings."),
        "formulas_latex": [
            r"\text{same structure: } D_p = \delta_x - \delta_y \le (h_x - h_y) \dfrac{\Delta_{aA}}{h_{sx}}",
            r"\text{separate structures: } D_p = |\delta_x| + |\delta_y| \le h_x \dfrac{\Delta_{aA}}{h_{sx}} + h_y \dfrac{\Delta_{aB}}{h_{sx}}",
        ],
    },
    "mechanical/L-6313": {
        "group": "seismic-asce",
        "slug": "l-6313-asce-ceiling-access-floor",
        "featured_case": "L-6313-V1",
        "guidance": ("Use this for the bracing of suspended ceilings and raised floors."),
        "formulas_latex": [
            r"\text{ceiling: } w_p = g_1 + g_2 \ge 0.19\ \text{kN/m}^2",
            r"\text{access floor: } w_p = g_1 + g_2 + 0.25 g_3",
            r"f_p = \dfrac{0.4 a_p S_{DS} w_p}{R_p / I_p} \left(1 + 2 \dfrac{z}{h}\right), \quad 0.3 S_{DS} I_p w_p \le f_p \le 1.6 S_{DS} I_p w_p",
            r"F_p = f_p A",
        ],
    },
    "mechanical/L-6315": {
        "group": "seismic-asce",
        "slug": "l-6315-ac156-test-spectrum",
        "featured_case": "L-6315-V1",
        "guidance": (
            "Use this before a shake table test of equipment that needs a seismic certificate for the United "
            "States. Take S_DS of the project, or of the region the equipment is sold in, and z/h = 1 for "
            "every level of a building."
        ),
        "formulas_latex": [
            r"\text{2021 IBC:} \quad A_{FLX,H} = S_{DS} \left(1 + 2 \dfrac{z}{h}\right) \le \min(1.6 S_{DS},\ 3.2), \quad A_{RIG,H} = 0.4 S_{DS} \left(1 + 2 \dfrac{z}{h}\right)",
            r"\text{2024 IBC:} \quad A_{FLX,H} = S_{DS} \dfrac{H_f}{R_\mu} \le \max(1.6 S_{DS},\ 3.2), \quad A_{RIG,H} = 0.4 S_{DS} \dfrac{H_f}{R_\mu}",
            r"H_f = 1 + 2.5 \dfrac{z}{h}",
            r"A_{FLX,V} = \tfrac{2}{3} S_{DS}, \quad A_{RIG,V} = 0.4 \cdot \tfrac{2}{3} S_{DS}",
        ],
    },
    "mechanical/L-6402": {
        "group": "seismic-asce",
        "slug": "l-6402-asce-nonbuilding-base-shear",
        "featured_case": "L-6402-V1",
        "guidance": (
            "Use this for vessels, stacks, pipe racks, towers and rigid equipment that stand on their own foundation."
        ),
        "formulas_latex": [
            r"T < 0.06\ \text{s: } V = 0.30 S_{DS} W I",
            r"C_s = \dfrac{S_{DS}}{R / I} \le \dfrac{S_{D1}}{T (R / I)}",
            r"R \text{ of Table 9.14.5.1.1: } C_s \ge 0.14 S_{DS} I; \quad \text{E, F: } C_s \ge \dfrac{0.8 S_1}{R / I}",
            r"R \text{ of Table 9.5.2.2: } C_s \ge 0.044 S_{DS} I; \quad \text{E, F: } C_s \ge \dfrac{0.5 S_1}{R / I}",
            r"V = C_s W",
        ],
    },
    "mechanical/L-6404": {
        "group": "seismic-asce",
        "slug": "l-6404-asce-supported-structure",
        "featured_case": "L-6404-V1",
        "guidance": ("Use this first when a vessel, tank or silo sits on a steel or concrete structure."),
        "formulas_latex": [
            r"\dfrac{W_1}{W_1 + W_2} < 0.25\text{: component force } F_p",
            r"\text{otherwise one analysis: } R = \min(R_s,\ 3) \ (T_p \ge 0.06\ \text{s}), \ R = R_s \ (T_p < 0.06\ \text{s})",
        ],
    },
    "mechanical/L-6407": {
        "group": "seismic-asce",
        "slug": "l-6407-asce-storage-rack",
        "featured_case": "L-6407-V1",
        "guidance": (
            "Use this for pallet racks: both load cases are needed, because the top-loaded case often governs the uplift."
        ),
        "formulas_latex": [
            r"\text{a: } w_i = g_i + 0.67 P_i; \quad \text{b: } w_i = g_i, \ P \text{ at the top only}",
            r"V = C_s \sum w_i",
            r"F_i = V \dfrac{w_i h_i}{\sum w_i h_i}, \quad M = \sum F_i h_i",
            r"U = \dfrac{M}{d} - \dfrac{\sum w_i}{2} \ge 0",
        ],
    },
    "mechanical/L-7001": {
        "group": "seismic-eurocode",
        "slug": "l-7001-en-ground-type",
        "featured_case": "L-7001-V1",
        "guidance": ("Use this first, before the elastic or design response spectrum of Eurocode 8."),
        "formulas_latex": [
            r"v_{s,30} = \dfrac{30}{\sum h_i / v_i}",
            r"\text{A: } v_{s,30} > 800; \quad \text{B: } 360 \text{ to } 800; \quad \text{C: } 180 \text{ to } 360; \quad \text{D: } < 180\ \text{m/s}",
            r"N_{SPT}\text{: B} > 50,\ \text{C } 15 \text{ to } 50,\ \text{D} < 15; \quad c_u\text{: B} > 250,\ \text{C } 70 \text{ to } 250,\ \text{D} < 70\ \text{kPa}",
            r"\text{E: } 5 \text{ to } 20\ \text{m with } v_s \le 360\ \text{m/s on } v_s > 800\ \text{m/s}",
        ],
    },
    "mechanical/L-7002": {
        "group": "seismic-eurocode",
        "slug": "l-7002-en-design-ground-acceleration",
        "featured_case": "L-7002-V1",
        "guidance": (
            "Use this first for a Eurocode 8 design, to turn the zone map value into the design ground acceleration."
        ),
        "formulas_latex": [
            r"a_g = \gamma_I\, a_{gR}, \quad \gamma_I = 0.8,\ 1.0,\ 1.2,\ 1.4\ \text{(I to IV)}",
        ],
    },
    "mechanical/L-7003": {
        "group": "seismic-eurocode",
        "slug": "l-7003-en-elastic-response-spectrum",
        "featured_case": "L-7003-V1",
        "guidance": (
            "Use this for elastic spectral acceleration and displacement, for example for isolated structures, displacement checks or damping other than 5 %."
        ),
        "formulas_latex": [
            r"0 \le T \le T_B:\ S_e = a_g S \left[1 + \dfrac{T}{T_B}(2.5\, \eta - 1)\right]",
            r"T_B \le T \le T_C:\ S_e = 2.5\, a_g S\, \eta",
            r"T_C \le T \le T_D:\ S_e = 2.5\, a_g S\, \eta\, \dfrac{T_C}{T}",
            r"T_D \le T \le 4\,\mathrm{s}:\ S_e = 2.5\, a_g S\, \eta\, \dfrac{T_C T_D}{T^2}",
            r"\eta = \sqrt{\dfrac{10}{5 + \xi}} \ge 0.55",
            r"S_{De} = S_e \left(\dfrac{T}{2\pi}\right)^2, \quad d_g = 0.025\, a_g S\, T_C T_D",
        ],
    },
    "mechanical/L-7005": {
        "group": "seismic-eurocode",
        "slug": "l-7005-en-vertical-spectrum",
        "featured_case": "L-7005-V1",
        "guidance": (
            "Use this for long spans, cantilevers and prestressed members, where the vertical earthquake can matter."
        ),
        "formulas_latex": [
            r"a_{vg} = 0.90\, a_g\ \text{(Type 1)}, \quad 0.45\, a_g\ \text{(Type 2)}",
            r"S_{ve} = a_{vg}\left[1 + \tfrac{T}{T_B}(3.0\, \eta - 1)\right],\ 3.0\, a_{vg} \eta,\ 3.0\, a_{vg} \eta \tfrac{T_C}{T},\ 3.0\, a_{vg} \eta \tfrac{T_C T_D}{T^2}",
            r"S_{vd} = a_{vg}\left[\tfrac{2}{3} + \tfrac{T}{T_B}\left(\tfrac{2.5}{q} - \tfrac{2}{3}\right)\right],\ \tfrac{2.5\, a_{vg}}{q},\ \tfrac{2.5\, a_{vg}}{q} \tfrac{T_C}{T},\ \tfrac{2.5\, a_{vg}}{q} \tfrac{T_C T_D}{T^2} \ge \beta\, a_{vg}",
            r"T_B = 0.05\,\mathrm{s}, \quad T_C = 0.15\,\mathrm{s}, \quad T_D = 1.0\,\mathrm{s}",
        ],
    },
    "mechanical/L-7006": {
        "group": "seismic-eurocode",
        "slug": "l-7006-en-design-spectrum",
        "featured_case": "L-7006-V1",
        "guidance": ("Use this to get the spectral acceleration for a force-based design with the behaviour factor q."),
        "formulas_latex": [
            r"0 \le T \le T_B:\ S_d = a_g S \left[\dfrac{2}{3} + \dfrac{T}{T_B}\left(\dfrac{2.5}{q} - \dfrac{2}{3}\right)\right]",
            r"T_B \le T \le T_C:\ S_d = \dfrac{2.5\, a_g S}{q}",
            r"T_C \le T \le T_D:\ S_d = \dfrac{2.5\, a_g S}{q} \dfrac{T_C}{T} \ge \beta\, a_g",
            r"T_D \le T:\ S_d = \dfrac{2.5\, a_g S}{q} \dfrac{T_C T_D}{T^2} \ge \beta\, a_g",
        ],
    },
    "mechanical/L-7008": {
        "group": "seismic-eurocode",
        "slug": "l-7008-en-low-seismicity",
        "featured_case": "L-7008-V1",
        "guidance": ("Use this first to see whether Eurocode 8 must be applied at all for a site."),
        "formulas_latex": [
            r"\text{low: } a_g \le 0.08\, g\ \text{or}\ a_g S \le 0.10\, g",
            r"\text{very low: } a_g \le 0.04\, g\ \text{or}\ a_g S \le 0.05\, g",
        ],
    },
    "mechanical/L-7009": {
        "group": "seismic-eurocode",
        "slug": "l-7009-en-2024-response-spectrum",
        "featured_case": "L-7009-V2",
        "guidance": (
            "Use this to see the spectrum of the new Eurocode 8. Take S_α and S_β from the hazard map of the "
            "country. With a measured shear wave speed and bedrock depth the site factors are calculated; "
            "otherwise give the site category. While EN 1998-1:2004 is in force use mechanical/L-7003."
        ),
        "formulas_latex": [
            r"S_\alpha = F_T F_\alpha S_{\alpha,RP}, \quad S_\beta = F_T F_\beta S_{\beta,RP}",
            r"T_A = 0.02 \text{ s}, \quad T_C = \dfrac{S_\beta T_\beta}{S_\alpha}, \quad T_\beta = 1 \text{ s}, \quad T_B = \dfrac{T_C}{4}, \ 0.05 \text{ s} \le T_B \le 0.10 \text{ s}",
            r"T_D = 2 \text{ s} \ (S_{\beta,RP} \le 1 \text{ m/s}^2), \quad 1 + S_{\beta,RP}",
            r"T \le T_A: \quad S_e = \dfrac{S_\alpha}{2.5}",
            r"T_A < T < T_B: \quad S_e = \dfrac{S_\alpha}{T_B - T_A} \left[(T - T_A) + \dfrac{T_B - T}{2.5}\right]",
            r"T_B \le T \le T_C: \ S_e = S_\alpha, \quad T_C < T \le T_D: \ S_e = \dfrac{S_\beta T_\beta}{T}, \quad T > T_D: \ S_e = \dfrac{T_D S_\beta T_\beta}{T^2}",
            r"\text{B, C, D:} \quad F_\alpha = \left(\dfrac{v_{s,H}}{800}\right)^{-0.40 r_\alpha}, \quad F_\beta = \left(\dfrac{v_{s,H}}{800}\right)^{-0.70 r_\beta}",
            r"r_\alpha = 1 - \dfrac{S_{\alpha,RP}/g}{v_{s,H}/150}, \quad r_\beta = 1 - \dfrac{S_{\beta,RP}/g}{v_{s,H}/150}",
            r"\text{E:} \ \text{exponents} \times \tfrac{H}{30}\left(4 - \tfrac{H}{10}\right),\ \tfrac{H}{30}, \quad \text{F:} \ \text{factors} \times 0.90,\ 1.25",
        ],
    },
    "mechanical/L-7101": {
        "group": "seismic-eurocode",
        "slug": "l-7101-en-structural-regularity",
        "featured_case": "L-7101-V1",
        "guidance": ("Use this before the analysis: it decides the model, the method and a factor on q."),
        "formulas_latex": [
            r"\lambda = \dfrac{L_{max}}{L_{min}} \le 4, \quad \dfrac{A_r}{A} \le 0.05",
            r"e_{ox} \le 0.30\, r_x, \quad r_x \ge l_s\ \text{(same for } y)",
            r"\dfrac{\Delta L}{L} \le 0.20\ \text{(gradual)},\ 0.50\ \text{(single, lowest 15 \%)},\ 0.10\ \text{each and } 0.30\ \text{in total (unsymmetric)}",
            r"k_q = 1.0\ \text{(regular in elevation)},\ 0.8\ \text{(not regular)}",
        ],
    },
    "mechanical/L-7102": {
        "group": "seismic-eurocode",
        "slug": "l-7102-en-seismic-mass",
        "featured_case": "L-7102-V1",
        "guidance": ("Use this for the mass of each storey before the period and base shear."),
        "formulas_latex": [
            r"W = G + \psi_E Q + \psi_{2,s} S, \quad m = W/g",
            r"\psi_E = \varphi\, \psi_2",
            r"\varphi = 1.0,\ 0.8,\ 0.5\ \text{(A to C)}, \quad 1.0\ \text{(D to F and archives)}",
        ],
    },
    "mechanical/L-7103": {
        "group": "seismic-eurocode",
        "slug": "l-7103-en-building-period",
        "featured_case": "L-7103-V1",
        "guidance": ("Use this for a first estimate of the period before the base shear, or to check a dynamic model."),
        "formulas_latex": [
            r"T_1 = C_t H^{3/4}, \quad C_t = 0.085,\ 0.075,\ 0.050, \quad H \le 40\,\mathrm{m}",
            r"C_t = \dfrac{0.075}{\sqrt{A_c}}",
            r"A_c = \sum A_i \left[0.2 + \left(\dfrac{l_{wi}}{H}\right)^2\right], \quad \dfrac{l_{wi}}{H} \le 0.9",
            r"T_1 = 2\sqrt{d}, \quad d\ \text{in m}",
        ],
    },
    "mechanical/L-7104": {
        "group": "seismic-eurocode",
        "slug": "l-7104-en-base-shear",
        "featured_case": "L-7104-V1",
        "guidance": (
            "Use this for the total horizontal earthquake force on a regular building by the lateral force method."
        ),
        "formulas_latex": [
            r"F_b = S_d(T_1)\, m\, \lambda",
            r"\lambda = 0.85\ \text{if}\ T_1 \le 2\, T_C\ \text{and}\ n > 2, \quad \text{otherwise}\ 1.0",
            r"T_1 \le \min(4\, T_C,\ 2.0\,\mathrm{s})",
        ],
    },
    "mechanical/L-7105": {
        "group": "seismic-eurocode",
        "slug": "l-7105-en-storey-seismic-forces",
        "featured_case": "L-7105-V1",
        "guidance": ("Use this after the base shear, to get the force at each floor and the storey shears."),
        "formulas_latex": [
            r"F_i = F_b \dfrac{z_i m_i}{\sum z_j m_j}\ \text{(linear)}",
            r"F_i = F_b \dfrac{s_i m_i}{\sum s_j m_j}\ \text{(given)}",
            r"V_i = \sum_{j \ge i} F_j, \quad M_b = \sum F_j z_j",
        ],
    },
    "mechanical/L-7106": {
        "group": "seismic-eurocode",
        "slug": "l-7106-en-accidental-torsion",
        "featured_case": "L-7106-V1",
        "guidance": ("Use this after the storey forces, to include accidental torsion in the walls and frames."),
        "formulas_latex": [
            r"\delta = 1 + 0.6\, \dfrac{x}{L_e}, \quad 1.2\ \text{for two planar models}",
            r"e_{ai} = \pm 0.05\, L_i",
            r"M_{ai} = e_{ai} F_i",
        ],
    },
    "mechanical/L-7107": {
        "group": "seismic-eurocode",
        "slug": "l-7107-en-behaviour-factor",
        "featured_case": "L-7107-V1",
        "guidance": ("Use this for the behaviour factor that the design spectrum needs."),
        "formulas_latex": [
            r"\text{concrete: } q = q_o k_w \ge 1.5, \quad \text{steel: } q = q_o",
            r"q_o = \text{table value} \times \dfrac{\alpha_u}{\alpha_1}\ \text{where the table says so}",
            r"\text{not regular in elevation: } q_o \to 0.8\, q_o",
            r"\text{not regular in plan: } \dfrac{\alpha_u}{\alpha_1} \to \dfrac{1}{2}\left(1 + \dfrac{\alpha_u}{\alpha_1}\right)",
            r"k_w = \dfrac{1 + \alpha_o}{3}, \quad 0.5 \le k_w \le 1",
            r"\text{DCL: } q = 1.5",
        ],
    },
    "mechanical/L-7108": {
        "group": "seismic-eurocode",
        "slug": "l-7108-en-seismic-component-combination",
        "featured_case": "L-7108-V1",
        "guidance": ("Use this to combine the results of separate analyses for each direction of the earthquake."),
        "formulas_latex": [
            r"E_{SRSS} = \sqrt{E_{Edx}^2 + E_{Edy}^2 + E_{Edz}^2}",
            r"E_{30} = \max \begin{cases} E_{Edx} + 0.3\, E_{Edy} + 0.3\, E_{Edz} \\ 0.3\, E_{Edx} + E_{Edy} + 0.3\, E_{Edz} \\ 0.3\, E_{Edx} + 0.3\, E_{Edy} + E_{Edz} \end{cases}",
        ],
    },
    "mechanical/L-7110": {
        "group": "seismic-eurocode",
        "slug": "l-7110-en-second-order-sensitivity",
        "featured_case": "L-7110-V1",
        "guidance": (
            "Use this for each storey after the seismic analysis, to see whether P-Δ effects must be included."
        ),
        "formulas_latex": [
            r"d_r = q_d\, d_e",
            r"\theta = \dfrac{P_{tot}\, d_r}{V_{tot}\, h} \le 0.3",
            r"\theta \le 0.1:\ \text{ignore}; \quad 0.1 < \theta \le 0.2:\ \text{factor}\ \dfrac{1}{1 - \theta}",
        ],
    },
    "mechanical/L-7111": {
        "group": "seismic-eurocode",
        "slug": "l-7111-en-interstorey-drift-limit",
        "featured_case": "L-7111-V1",
        "guidance": ("Use this for the damage limitation check of each storey under the more frequent earthquake."),
        "formulas_latex": [
            r"d_r = q_d\, d_e",
            r"\nu = 0.5\ \text{(I, II)}, \quad 0.4\ \text{(III, IV)}",
            r"\nu\, d_r \le 0.005\, h,\ 0.0075\, h,\ 0.010\, h",
        ],
    },
    "mechanical/L-7112": {
        "group": "seismic-eurocode",
        "slug": "l-7112-en-seismic-joint-width",
        "featured_case": "L-7112-V1",
        "guidance": ("Use this for the gap between two buildings or two parts of one building."),
        "formulas_latex": [
            r"d_s = q_d\, d_e",
            r"w_{min} = \sqrt{d_s^2 + d_{s2}^2}\ \text{(one property)}, \quad d_s\ \text{(property line)}",
            r"w_{min} \rightarrow 0.7\, w_{min}\ \text{(aligned floors)}",
        ],
    },
    "mechanical/L-7115": {
        "group": "seismic-eurocode",
        "slug": "l-7115-en-nonstructural-seismic-force",
        "featured_case": "L-7115-V1",
        "guidance": (
            "Use this for parapets, partitions, signs, tanks and equipment fixed to a building, to design them and their anchors."
        ),
        "formulas_latex": [
            r"F_a = \dfrac{S_a W_a \gamma_a}{q_a}",
            r"S_a = \alpha S \left[\dfrac{3(1 + z/H)}{1 + (1 - T_a/T_1)^2} - 0.5\right] \ge \alpha S",
            r"\alpha = \dfrac{a_g}{g}",
        ],
    },
    "mechanical/L-7117": {
        "group": "seismic-eurocode",
        "slug": "l-7117-en-silo-seismic-pressure",
        "featured_case": "L-7117-V1",
        "guidance": (
            "Use this for the wall pressure of grain, cement or other bulk solids in an earthquake. Take the "
            "acceleration from an analysis of the silo, or from a design spectrum such as mechanical/L-7006, "
            "and the static pressure from EN 1991-4. Check several heights."
        ),
        "formulas_latex": [
            r"\Delta_{ph,so} = \alpha \gamma \min(r_s;\ 3 x), \quad r_s = \min(h_b;\ d_c / 2)",
            r"\text{hopper:} \quad \Delta_{ph,so} = \dfrac{\alpha \gamma \min(r_s;\ 3 x)}{\cos \beta}",
            r"\text{circular:} \quad \Delta_{ph,s} = \Delta_{ph,so} \cos \theta",
            r"\text{rectangular:} \quad \Delta_{ph,s} = \Delta_{ph,so} \ (0^\circ), \quad -\Delta_{ph,so} \ (180^\circ), \quad 0 \ (90^\circ)",
            r"W_s = 0.80 W, \quad F_s = \alpha W_s",
        ],
    },
    "mechanical/L-8003": {
        "group": "seismic-gb",
        "slug": "l-8003-gb-seismic-alpha-max",
        "featured_case": "L-8003-V1",
        "guidance": (
            "Use this for αmax from the design basic acceleration of the site (intensity 6 to 9) and the "
            "earthquake level. Frequent is for member strength checks, rare for deformation checks of weak "
            "storeys. The acceleration of a town comes from GB 18306 and is an input. Go on to "
            "mechanical/L-8005 for α at the structural period."
        ),
        "formulas_latex": [
            r"\alpha_{max} = 0.04,\ 0.08,\ 0.12,\ 0.16,\ 0.24,\ 0.32 \quad \text{(frequent; 0.05g to 0.40g)}",
            r"\alpha_{max} = 0.12,\ 0.23,\ 0.34,\ 0.45,\ 0.68,\ 0.90 \quad \text{(fortification)}",
            r"\alpha_{max} = 0.28,\ 0.50,\ 0.72,\ 0.90,\ 1.20,\ 1.40 \quad \text{(rare)}",
        ],
    },
    "mechanical/L-8004": {
        "group": "seismic-gb",
        "slug": "l-8004-gb-characteristic-period",
        "featured_case": "L-8004-V1",
        "guidance": (
            "Use this for the characteristic period Tg from the design seismic group and the site class. For "
            "rare earthquakes 0.05 s is added. Site classification is not done here; give the class from the "
            "geotechnical report."
        ),
        "formulas_latex": [
            r"T_g = 0.20,\ 0.25,\ 0.35,\ 0.45,\ 0.65\ \text{s} \quad \text{(group 1; I}_0\text{, I}_1\text{, II, III, IV)}",
            r"T_g = 0.25 \ldots 0.75\ \text{s (group 2)}, \quad 0.30 \ldots 0.90\ \text{s (group 3)}",
            r"T_{g,rare} = T_g + 0.05\ \text{s}",
        ],
    },
    "mechanical/L-8005": {
        "group": "seismic-gb",
        "slug": "l-8005-gb-seismic-coefficient-curve",
        "featured_case": "L-8005-V1",
        "guidance": (
            "Use this for the seismic influence coefficient α at a period up to 6 s, for any damping ratio. "
            "Give αmax and Tg if known, or the design acceleration, group and site class to take them from the "
            "tables. The result times the gravity load gives the base shear in mechanical/L-8101; for modal "
            "analysis run it for each mode period."
        ),
        "formulas_latex": [
            r"\alpha = [0.45 + 10 (\eta_2 - 0.45) T]\, \alpha_{max}\ (T < 0.1\ \text{s}); \quad \alpha = \eta_2 \alpha_{max}\ (0.1\ \text{s} \le T \le T_g)",
            r"\alpha = \left( \frac{T_g}{T} \right)^{\gamma} \eta_2 \alpha_{max}\ (T \le 5 T_g); \quad \alpha = [\eta_2 0.2^{\gamma} - \eta_1 (T - 5 T_g)]\, \alpha_{max}\ (T \le 6\ \text{s})",
            r"\gamma = 0.9 + \frac{0.05 - \zeta}{0.3 + 6 \zeta}",
            r"\eta_1 = 0.02 + \frac{0.05 - \zeta}{4 + 32 \zeta} \ge 0, \quad \eta_2 = 1 + \frac{0.05 - \zeta}{0.08 + 1.6 \zeta} \ge 0.55",
        ],
    },
    "mechanical/L-8006": {
        "group": "seismic-gb",
        "slug": "l-8006-gb-gravity-representative-value",
        "featured_case": "L-8006-V1",
        "guidance": (
            "Use this for the gravity load representative value G_E of a storey or of the whole building for "
            "seismic calculations. Give the self-weight and each variable load that applies; roof live load "
            "and soft-hook crane loads are left out by the code. Use the result per storey in "
            "mechanical/L-8101 and summed in mechanical/L-8103."
        ),
        "formulas_latex": [
            r"G_E = G_k + \sum \psi_{E,i}\, Q_{k,i}",
            r"\psi_E = 0.5\ \text{snow, dust}; \ 1.0,\ 0.8,\ 0.5\ \text{floor}; \ 0.3\ \text{hard-hook crane}; \ 0\ \text{roof live, soft-hook crane}",
        ],
    },
    "mechanical/L-8007": {
        "group": "seismic-gb",
        "slug": "l-8007-gb-18306-site-adjustment",
        "featured_case": "L-8007-V1",
        "guidance": (
            "Use this to turn the acceleration and period of the zonation map into values for the site "
            "class, and for frequent, rare and very rare earthquakes. For the design spectrum of a building "
            "use mechanical/L-8003 to L-8005."
        ),
        "formulas_latex": [
            r"a_{max} = F_a a_{maxII}",
            r"a_{maxII,i} = n_i a_{maxII}, \quad n_1 \ge \tfrac{1}{3}, \quad 1.6 \le n_2 \le 2.3, \quad 2.7 \le n_3 \le 3.2",
            r"T_g = f(\text{zone},\ \text{site class}), \quad T_{g2} = T_g + \Delta T_g, \quad \Delta T_g \ge 0.05 \text{ s}",
        ],
    },
    "mechanical/L-8009": {
        "group": "seismic-gb",
        "slug": "l-8009-gb-topographic-amplification",
        "featured_case": "L-8009-V1",
        "guidance": ("Use this for a building on a hill, ridge or near the edge of a slope or terrace."),
        "formulas_latex": [
            r"\lambda = 1 + \xi a, \quad 1.1 \le \lambda \le 1.6",
            r"a = 0.1 (i + j), \quad i\text{: } H \ge 5,\ 15,\ 25\ \text{m (soil) or } 20,\ 40,\ 60\ \text{m (rock)}, \quad j\text{: } \dfrac{H}{L} \ge 0.3,\ 0.6,\ 1.0",
            r"\xi = 1.0\ (L_1/H < 2.5),\ 0.6\ (2.5 \le L_1/H < 5),\ 0.3\ (L_1/H \ge 5)",
        ],
    },
    "mechanical/L-8101": {
        "group": "seismic-gb",
        "slug": "l-8101-gb-base-shear-method",
        "featured_case": "L-8101-V1",
        "guidance": (
            "Use this for regular buildings up to about 40 m that deform mainly in shear. List the storey "
            "gravity loads and heights from the base, choose the structure type and give α1, or T1, Tg and "
            "αmax to read it from the curve. Ask for a storey number to get its force and shear; the forces of "
            "all storeys are listed in the notes. Check the result against the minimum shear with "
            "mechanical/L-8103."
        ),
        "formulas_latex": [
            r"F_{Ek} = \alpha_1 G_{eq}, \quad G_{eq} = 0.85 \sum G_i",
            r"F_i = \frac{G_i H_i}{\sum G_j H_j} F_{Ek} (1 - \delta_n), \quad \Delta F_n = \delta_n F_{Ek}",
            r"\delta_n = 0.08 T_1 + 0.07,\ 0.08 T_1 + 0.01,\ 0.08 T_1 - 0.02 \quad (T_1 > 1.4 T_g)",
            r"V_i = \sum_{j \ge i} F_j + \Delta F_n; \quad \text{roof projection: } 3 F_n",
        ],
    },
    "mechanical/L-8103": {
        "group": "seismic-gb",
        "slug": "l-8103-gb-minimum-seismic-shear",
        "featured_case": "L-8103-V1",
        "guidance": (
            "Use this to check the shear-to-weight ratio of each storey under the frequent earthquake. Give the "
            "design acceleration and fundamental period; add the storey shear and the gravity load of the "
            "storey and everything above to get the ratio and the factor needed to raise all storey shears."
        ),
        "formulas_latex": [
            r"V_{Ek,i} \ge \lambda \sum G_j",
            r"\lambda_0 = 0.008,\ 0.016,\ 0.024,\ 0.032,\ 0.048,\ 0.064",
            r"\lambda = \lambda_0\ (T_1 < 3.5\ \text{s}), \quad \frac{9.5 - T_1}{6} \lambda_0, \quad 0.75 \lambda_0\ (T_1 > 5\ \text{s})",
            r"\lambda \times 1.15 \ \text{(weak storey)}",
        ],
    },
    "mechanical/L-8105": {
        "group": "seismic-gb",
        "slug": "l-8105-gb-edge-frame-torsion",
        "featured_case": "L-8105-V1",
        "guidance": (
            "Use this when a regular structure is analysed without torsional coupling, to raise the seismic "
            "effects of the edge frames parallel to the action. Choose the side; corner members take the "
            "factors of both directions. Irregular structures need a coupled modal analysis instead."
        ),
        "formulas_latex": [
            r"\eta_t = 1.15\ \text{(short side)}, \quad 1.05\ \text{(long side)}",
            r"\eta_t \ge 1.3\ \text{(perimeter, small torsional stiffness)}",
        ],
    },
    "mechanical/L-8106": {
        "group": "seismic-gb",
        "slug": "l-8106-gb-vertical-seismic-action",
        "featured_case": "L-8106-V1",
        "guidance": (
            "Use this for the vertical seismic action of tall buildings at intensity 9, of roof trusses and "
            "space grids over 24 m, and of long cantilevers and long spans at intensity 8 and 9. Choose the "
            "method and give what it asks for; combine the result with mechanical/L-8107."
        ),
        "formulas_latex": [
            r"F_{Evk} = 0.65\, \alpha_{max} \cdot 0.75 \sum G_i, \quad F_{vi} = \frac{G_i H_i}{\sum G_j H_j} F_{Evk}",
            r"\text{storey effects} \times 1.5",
            r"F_{Evk} = \alpha_v G_E \quad \text{(Table 5.3.2)}",
            r"F_{Evk} = 0.10,\ 0.15,\ 0.20\, G_E \quad \text{(8, 8 at 0.30g, 9)}",
        ],
    },
    "mechanical/L-8107": {
        "group": "seismic-gb",
        "slug": "l-8107-gb-seismic-load-combination",
        "featured_case": "L-8107-V1",
        "guidance": (
            "Use this to combine the gravity, seismic and (where wind governs) wind effects of a member for "
            "the seismic check. Give effects of one kind with their signs, choose the action case, and "
            "divide the resistance by γRE of mechanical/L-8108."
        ),
        "formulas_latex": [
            r"S = \gamma_G S_{GE} + \gamma_{Eh} S_{Ehk} + \gamma_{Ev} S_{Evk} + \psi_w \gamma_w S_{wk}",
            r"\gamma_G = 1.3\ \text{or}\ 1.0, \quad \gamma_w = 1.5",
            r"(\gamma_{Eh}, \gamma_{Ev}) = (1.4, 0),\ (0, 1.4),\ (1.4, 0.5),\ (0.5, 1.4)",
            r"\psi_w = 0\ \text{or}\ 0.2",
        ],
    },
    "mechanical/L-8108": {
        "group": "seismic-gb",
        "slug": "l-8108-gb-seismic-adjustment-factor",
        "featured_case": "L-8108-V1",
        "guidance": (
            "Use this for γRE of a steel, masonry, concrete, composite or timber member in the seismic "
            "check. Choose the member and action; give R and S to get R/γRE and the utilisation."
        ),
        "formulas_latex": [
            r"S \le R / \gamma_{RE}",
            r"\gamma_{RE} = 0.75\ \text{steel strength},\ 0.80\ \text{stability};\ 0.75 \ldots 1.00\ \text{masonry}",
            r"\gamma_{RE} = 0.75,\ 0.80,\ 0.85\ \text{concrete};\ 0.80 \ldots 0.90\ \text{timber}",
            r"\gamma_{RE} = 1.0\ \text{(vertical action dominant)}",
        ],
    },
    "mechanical/L-8109": {
        "group": "seismic-gb",
        "slug": "l-8109-gb-elastic-drift-limit",
        "featured_case": "L-8109-V1",
        "guidance": (
            "Use this to check the largest elastic storey drift under the frequent earthquake. Choose the "
            "structure type and give the storey height and, if known, the computed drift with torsion and "
            "partial factors of 1.0."
        ),
        "formulas_latex": [
            r"\Delta u_e \le [\theta_e]\, h",
            r"[\theta_e] = 1/550,\ 1/800,\ 1/1000\ \text{(concrete)}, \quad 1/250\ \text{(steel)}",
        ],
    },
    "mechanical/L-8114": {
        "group": "seismic-gb",
        "slug": "l-8114-gb-seismic-joint-width",
        "featured_case": "L-8114-V1",
        "guidance": (
            "Use this for the least width of a seismic joint between two buildings. Give the height of the "
            "lower building, the intensity and the structural system needing the wider joint; choose steel "
            "for steel buildings."
        ),
        "formulas_latex": [
            r"\Delta_{frame} = 100 + 20\, \frac{H - 15}{s}\ \text{mm}, \quad s = 5,\ 4,\ 3,\ 2\ \text{m}",
            r"\Delta = \max(k\, \Delta_{frame},\ 100\ \text{mm}),\ k = 1.0,\ 0.7,\ 0.5; \quad \times 1.5\ \text{steel}",
        ],
    },
    "mechanical/L-8202": {
        "group": "seismic-gb",
        "slug": "l-8202-gb-pipe-brace-spacing",
        "featured_case": "L-8202-V1",
        "guidance": (
            "Use this for the seismic braces of pipes, ducts and cable trays in China. Take the category "
            "factor from Table 3.4.1 and the largest spacing from Table 8.2.3, and calculate lateral and "
            "longitudinal braces separately."
        ),
        "formulas_latex": [
            r"\alpha_{Ek} = \gamma \eta \zeta_1 \zeta_2 \alpha_{max}",
            r"l = \dfrac{l_0}{\alpha_1 k}, \quad \alpha_1 = \max(\alpha_{Ek},\ 1.0)",
            r"k = 1.00 \ (r = 1.00), \quad 1.67 \ (r \le 1.50), \quad 2.33 \ (r \le 2.00)",
            r"F = \max(\alpha_{Ek},\ 0.5)\, g\, l_a, \quad F_d = 1.3 F",
            r"L = \dfrac{L_1 + l}{2} + 0.6 \text{ m}",
        ],
    },
    "mechanical/L-8203": {
        "group": "seismic-gb",
        "slug": "l-8203-gb-equipment-foundation-seismic",
        "featured_case": "L-8203-V1",
        "guidance": (
            "Use this for the foundations and frames below towers, spheres and drums in chemical and petrochemical plants."
        ),
        "formulas_latex": [
            r"\text{tower, cylinder: } T = 1.15 \left(0.35 + 0.85 \times 10^{-3} \dfrac{h^2}{D_0}\right) \text{ for } \dfrac{h^2}{D_0} < 700, \text{ else } 1.15 \left(0.25 + 0.99 \times 10^{-3} \dfrac{h^2}{D_0}\right)",
            r"\text{tower, frame: } T = 1.15 \left(0.56 + 0.40 \times 10^{-3} \dfrac{h^2}{D_0}\right)",
            r"\text{sphere: } m_{eq} = m_1 + \varphi_L m_L + 0.5 m_3 + m_4, \quad T = 2 \pi \sqrt{\dfrac{m_{eq}}{K}}, \quad F_{Ek} = \alpha m_{eq} g",
            r"\text{horizontal vessel: } F_{Ek} = \alpha_{max} (G_a + 0.5 G_j)",
        ],
    },
    "mechanical/L-8204": {
        "group": "seismic-gb",
        "slug": "l-8204-gb-pipe-support-seismic",
        "featured_case": "L-8204-V1",
        "guidance": ("Use this for the supports of overhead pipelines, once along the pipes and once across them."),
        "formulas_latex": [
            r"G_E = G_n + \sum \left(\dfrac{H_i}{H_n}\right)^2 G_i",
            r"T = 2 \pi \sqrt{\dfrac{G_E}{g K}}, \quad F_{Ek} = \alpha_E G_E",
            r"\zeta_s = \dfrac{\alpha_E G_E K_d}{G_D K_D \mu}",
            r"\zeta_s \ge 0.5\text{: } K = K_D - K_d + K_e, \quad K_e = \dfrac{28.41 G_d}{H_n} \le K_d",
            r"F_{Eki} = F_{Ek} \dfrac{K_i}{K_s}",
        ],
    },
    "mechanical/L-8206": {
        "group": "seismic-gb",
        "slug": "l-8206-gb-electrical-equipment-seismic",
        "featured_case": "L-8206-V1",
        "guidance": (
            "Use this for breakers, bushings, post insulators, cabinets and other electrical equipment that is anchored to a support or a floor."
        ),
        "formulas_latex": [
            r"f_1 > 33\ \text{Hz: } \alpha = \dfrac{a_0}{g}",
            r"f_1 \le 33\ \text{Hz: } \alpha = \eta_3 \alpha(T), \quad T = \dfrac{1}{f_1}",
            r"V = \beta \alpha G_{eq}, \quad M = V (H_0 - h)",
            r"\beta = 1.2 \text{ (low support)}, \ 2.0 \text{ (second or third floor, transformer, reactor)}",
        ],
    },
    "mechanical/L-8301": {
        "group": "load-india",
        "slug": "l-8301-ubc-1997-base-shear",
        "featured_case": "L-8301-V1",
        "guidance": (
            "Use this only where a contract or a local rule still names the 1997 Uniform Building Code. Take "
            "C_a, C_v, N_v and R from the tables of the code. The International Building Code has replaced "
            "it: for a current American design use ASCE 7."
        ),
        "formulas_latex": [
            r"V = \dfrac{C_v I W}{R T} \le \dfrac{2.5 C_a I W}{R}",
            r"V \ge 0.11 C_a I W, \quad \text{zone 4: } V \ge \dfrac{0.8 Z N_v I W}{R}",
            r"T_A = C_t h_n^{3/4} \ (h_n \text{ in ft}), \quad T_B \le 1.3 T_A \text{ (zone 4)}, \ 1.4 T_A",
            r"F_t = 0.07 T V \le 0.25 V, \quad F_t = 0 \ (T \le 0.7 \text{ s})",
            r"F_x = \dfrac{(V - F_t) w_x h_x}{\sum w_i h_i}",
            r"\rho = 2 - \dfrac{20}{r_{max} \sqrt{A_B}} \ (A_B \text{ in ft}^2), \quad 1.0 \le \rho \le 1.5",
            r"\delta_M = 0.7 R \delta_S, \quad \delta_M \le 0.025 \ (T < 0.7 \text{ s}),\ 0.020",
        ],
    },
    "mechanical/L-8302": {
        "group": "load-india",
        "slug": "l-8302-ubc-1997-component-force",
        "featured_case": "L-8302-V1",
        "guidance": (
            "Use this only where a contract or a local rule still names the 1997 Uniform Building Code. Take "
            "a_p, R_p and I_p from its tables. For a current American design use mechanical/L-6301 or the "
            "edition of ASCE 7 in force."
        ),
        "formulas_latex": [
            r"F_p = 4.0 C_a I_p W_p",
            r"F_p = \dfrac{a_p C_a I_p}{R_p} \left(1 + 3 \dfrac{h_x}{h_r}\right) W_p",
            r"0.7 C_a I_p W_p \le F_p \le 4.0 C_a I_p W_p",
        ],
    },
    "mechanical/L-8305": {
        "group": "load-india",
        "slug": "l-8305-is-1893-base-shear",
        "featured_case": "L-8305-V1",
        "guidance": (
            "Use this for the static earthquake design of regular buildings in India, once for each direction. Outside zone II, or from 15 m height, the code asks for a dynamic analysis; the base shear from here is then its lower bound."
        ),
        "formulas_latex": [
            r"A_h = \dfrac{Z}{2} \dfrac{I}{R} \dfrac{S_a}{g} \ge \rho, \quad A_v = \dfrac{2}{3} \dfrac{Z}{2} \dfrac{I}{R} \cdot 2.5",
            r"\dfrac{S_a}{g} = 2.5, \text{ then } \dfrac{1.00}{T},\ \dfrac{1.36}{T} \text{ or } \dfrac{1.67}{T}, \text{ constant from } 4\ \text{s}",
            r"T_a = 0.075 h^{0.75} \text{ (RC frame)}, \ 0.080 h^{0.75} \text{ (composite)}, \ 0.085 h^{0.75} \text{ (steel frame)}, \ \dfrac{0.09 h}{\sqrt{d}} \text{ (other)}",
            r"\text{RC walls: } \dfrac{0.09 h}{\sqrt{d}} \le T_a = \dfrac{0.075 h^{0.75}}{\sqrt{A_w}} \le 0.075 h^{0.75}, \quad A_w = \sum A_{wi}\left[0.2 + \left(\dfrac{L_{wi}}{h}\right)^2\right]",
            r"V_B = A_h W",
            r"Q_i = V_B \dfrac{W_i h_i^2}{\sum W_j h_j^2}",
        ],
    },
    "mechanical/L-8306": {
        "group": "load-india",
        "slug": "l-8306-japan-storey-shear",
        "featured_case": "L-8306-V3",
        "guidance": (
            "Use this for the earthquake forces of a building in Japan. C_0 = 0.2 gives the forces for "
            "allowable stresses, C_0 = 1.0 the elastic demand for the ultimate check, which you multiply by "
            "D_s and F_es yourself."
        ),
        "formulas_latex": [
            r"Q_i = C_i \sum_{j \ge i} W_j, \quad C_i = Z R_t A_i C_0",
            r"T = h (0.02 + 0.01 \alpha)",
            r"R_t = 1 \ (T < T_c), \quad 1 - 0.2 \left(\dfrac{T}{T_c} - 1\right)^2 \ (T < 2 T_c), \quad \dfrac{1.6 T_c}{T}",
            r"A_i = 1 + \left(\dfrac{1}{\sqrt{\alpha_i}} - \alpha_i\right) \dfrac{2 T}{1 + 3 T}",
            r"P_i = Q_i - Q_{i+1}",
            r"k = 0.1 \left(1 - \dfrac{H}{40}\right) Z, \quad H \le 20 \text{ m}",
        ],
    },
    "mechanical/L-8307": {
        "group": "load-basis",
        "slug": "l-8307-response-spectrum-comparison",
        "featured_case": "L-8307-V1",
        "guidance": (
            "Use this to turn Chinese or European seismic data into the parameters that a supplier who works to ASCE 7 asks for, and to compare the spectra at the period of the structure."
        ),
        "formulas_latex": [
            r"S_{US} = S_{DS}\left(0.4 + 0.6 \dfrac{T}{T_0}\right),\ S_{DS},\ \dfrac{S_{D1}}{T}; \quad T_S = \dfrac{S_{D1}}{S_{DS}},\ T_0 = 0.2 T_S",
            r"S_{EN} = \dfrac{a_g S}{g} \text{ to } \dfrac{2.5 a_g S}{g}, \text{ then } \times \dfrac{T_C}{T},\ \times \dfrac{T_C T_D}{T^2}",
            r"S_{GB} = \alpha(T)\text{: } 0.45 \alpha_{max},\ \alpha_{max},\ \left(\dfrac{T_g}{T}\right)^{0.9} \alpha_{max}, \text{ then linear}",
            r"S_{DS,EN} = \dfrac{2.5 a_g S}{g}, \quad S_{D1,EN} = T_C S_{DS,EN}, \quad S_{DS,GB} = \alpha_{max}, \quad S_{D1,GB} = \alpha(1\ \text{s})",
        ],
    },
    "mechanical/L-8308": {
        "group": "seismic-gb",
        "slug": "l-8308-gb-instrumental-intensity",
        "featured_case": "L-8308-V1",
        "guidance": (
            "Use this to turn a strong motion record into an intensity of the Chinese scale. Filter the "
            "record from 0.1 to 10 Hz and take the largest vector sum of the three components first."
        ),
        "formulas_latex": [
            r"I_A = 3.17 \lg PGA + 6.59",
            r"I_V = 3.00 \lg PGV + 9.77",
            r"I_I = I_V \ (I_A \ge 6.0 \text{ and } I_V \ge 6.0), \quad \dfrac{I_A + I_V}{2} \text{ otherwise}, \quad 1.0 \le I_I \le 12.0",
        ],
    },
    "mechanical/L-9001": {
        "group": "load-dynamics",
        "slug": "l-9001-sdof-period-damping",
        "featured_case": "L-9001-V1",
        "guidance": (
            "Use this for a quick frequency of a structure or machine that moves as one mass, and to convert damping data."
        ),
        "formulas_latex": [
            r"\omega_n = \sqrt{\dfrac{k}{m}} = \sqrt{\dfrac{g}{\delta_{st}}}",
            r"f_n = \dfrac{\omega_n}{2\pi}, \quad T = \dfrac{1}{f_n}",
            r"c_{cr} = 2\, m\, \omega_n, \quad \zeta = \dfrac{c}{c_{cr}}",
            r"f_d = f_n \sqrt{1 - \zeta^2}, \quad \Lambda = \dfrac{2\pi \zeta}{\sqrt{1 - \zeta^2}}",
        ],
    },
    "mechanical/L-9002": {
        "group": "load-dynamics",
        "slug": "l-9002-beam-natural-frequency",
        "featured_case": "L-9002-V1",
        "guidance": ("Use this for the bending frequency of a beam, column, pole or platform member."),
        "formulas_latex": [
            r"\omega_n = \left(\dfrac{\lambda_n}{L}\right)^2 \sqrt{\dfrac{E I}{m_l}}",
            r"\cos\lambda \cosh\lambda = -1; \quad \sin\lambda = 0; \quad \tan\lambda = \tanh\lambda; \quad \cos\lambda \cosh\lambda = 1",
            r"\omega_1 = \sqrt{\dfrac{k}{m_{eq}}}, \quad m_{eq} = M + c\, m_l L",
            r"k = \left\{3,\ 48,\ \tfrac{768}{7},\ 192\right\} \dfrac{E I}{L^3}, \quad c = \tfrac{33}{140},\ \tfrac{17}{35},\ \tfrac{764}{1715},\ \tfrac{13}{35}",
        ],
    },
    "mechanical/L-9003": {
        "group": "load-dynamics",
        "slug": "l-9003-rayleigh-dunkerley-period",
        "featured_case": "L-9003-V1",
        "guidance": (
            "Use this for the period of a frame or tower when you have its displacements from a static analysis."
        ),
        "formulas_latex": [
            r"T_1 = 2\pi \sqrt{\dfrac{\sum m_i d_i^2}{\sum F_i d_i}}\ \text{(Rayleigh)}",
            r"\dfrac{1}{f_1^2} = \sum \dfrac{1}{f_i^2}\ \text{(Dunkerley)}",
        ],
    },
    "mechanical/L-9005": {
        "group": "load-dynamics",
        "slug": "l-9005-harmonic-dynamic-amplification",
        "featured_case": "L-9005-V1",
        "guidance": ("Use this for a structure under a rotating machine or another steady vibration."),
        "formulas_latex": [
            r"r = \dfrac{f}{f_n}",
            r"D = \dfrac{1}{\sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
            r"TR = D \sqrt{1 + (2 \zeta r)^2}",
            r"\tan\varphi = \dfrac{2 \zeta r}{1 - r^2}",
            r"D_{max} = \dfrac{1}{2 \zeta \sqrt{1 - \zeta^2}}, \quad \zeta < \tfrac{1}{\sqrt{2}}",
        ],
    },
    "mechanical/L-9006": {
        "group": "load-dynamics",
        "slug": "l-9006-pulse-dynamic-load-factor",
        "featured_case": "L-9006-V1",
        "guidance": ("Use this to turn a short or sudden load into an equivalent static load for elastic design."),
        "formulas_latex": [
            r"\text{step: } DLF = 2",
            r"\text{ramp: } DLF = 1 + \dfrac{|\sin(\pi t_d/T)|}{\pi t_d/T}",
            r"\text{rectangular: } DLF = 2 \sin(\pi t_d/T), \quad 2\ \text{for}\ t_d \ge T/2",
            r"\text{triangular: } DLF = \max\left[1 - \cos\omega t + \dfrac{\sin\omega t}{\omega t_d} - \dfrac{t}{t_d}\right]",
            r"\text{half sine: } DLF = \max\left[\dfrac{\sin(\pi t/t_d) - \beta \sin\omega t}{1 - \beta^2}\right], \quad \beta = \dfrac{T}{2 t_d}",
        ],
    },
    "mechanical/L-9008": {
        "group": "load-dynamics",
        "slug": "l-9008-pseudo-spectra-conversion",
        "featured_case": "L-9008-V1",
        "guidance": (
            "Use this to convert a spectrum value, for example to get the displacement from the spectral acceleration."
        ),
        "formulas_latex": [
            r"\omega = \dfrac{2\pi}{T}",
            r"S_a = \omega\, S_v = \omega^2 S_d",
        ],
    },
    "mechanical/L-9010": {
        "group": "load-dynamics",
        "slug": "l-9010-modal-combination",
        "featured_case": "L-9010-V1",
        "guidance": ("Use this to combine the results of a modal response spectrum analysis for one action effect."),
        "formulas_latex": [
            r"E_{SRSS} = \sqrt{\sum E_i^2}",
            r"E_{CQC} = \sqrt{\sum_j \sum_k \rho_{jk} E_j E_k}",
            r"\rho_{jk} = \dfrac{8 \sqrt{\zeta_j \zeta_k}\, (\zeta_j + r \zeta_k)\, r^{1.5}}{(1 - r^2)^2 + 4 \zeta_j \zeta_k r (1 + r^2) + 4 (\zeta_j^2 + \zeta_k^2) r^2}, \quad r = \dfrac{T_k}{T_j}",
            r"E_{ABS} = \sum |E_i|",
        ],
    },
    "mechanical/L-9011": {
        "group": "load-dynamics",
        "slug": "l-9011-machine-unbalance-force",
        "featured_case": "L-9011-V1",
        "guidance": ("Use this for the dynamic load of a machine on its foundation or floor."),
        "formulas_latex": [
            r"\omega = \dfrac{2 \pi n}{60}, \quad f = \dfrac{n}{60}",
            r"\text{rotating: } F_{dyn} = S_f m_r e\, \omega^2, \quad e = \dfrac{G}{\omega}",
            r"\text{reciprocating: } F_1 = m_{rec} r \omega^2, \quad F_2 = F_1 \dfrac{r}{l}, \quad F_{rot} = m_{rot} r \omega^2",
            r"\text{reciprocating: } F_{dyn} = S_f \left[F_1 \left(1 + \dfrac{r}{l}\right) + F_{rot}\right]",
        ],
    },
    "mechanical/L-9012": {
        "group": "load-dynamics",
        "slug": "l-9012-rhythmic-crowd-loads",
        "featured_case": "L-9012-V5",
        "guidance": (
            "Use this for floors and stands where people dance, jump or cheer together. Give the weight and "
            "frequency of the floor and try several step frequencies. For the comfort check of a floor to "
            "Chinese codes see mechanical/G-8106."
        ),
        "formulas_latex": [
            r"a_i = \dfrac{1.3 \alpha_i w_p / w_t}{\sqrt{\left[\left(\dfrac{f_n}{i f_s}\right)^2 - 1\right]^2 + \left(\dfrac{2 \beta f_n}{i f_s}\right)^2}}, \quad w_t = w_0 + w_p",
            r"a_{max} = \left(\sum a_i^{1.5}\right)^{2/3}",
            r"p_e = \sum \dfrac{\alpha_i w_p}{\sqrt{\left[1 - \left(\dfrac{i f_s}{f_n}\right)^2\right]^2 + \left(\dfrac{2 \beta i f_s}{f_n}\right)^2}}",
            r"f_{min} = \max_i\ i f_s \sqrt{1 + \dfrac{K}{a_0} \dfrac{\alpha_i w_p}{w_t}}, \quad K = 1.7,\ 2.0 \text{ (aerobics)}",
        ],
    },
    "mechanical/L-9101": {
        "group": "load-accidental",
        "slug": "l-9101-vehicle-impact-force",
        "featured_case": "L-9101-V1",
        "guidance": ("Use this for a column, wall or beam that a car or lorry can hit."),
        "formulas_latex": [
            r"\text{GB: } F_{dx} = \dfrac{m v}{t}, \quad F_{dy} = 0.5\, F_{dx}",
            r"\text{EN: } F_{dx} = 1000,\ 750,\ 500,\ 150,\ 50\ \text{kN}, \quad F_{dy} = 0.5\, F_{dx}",
            r"\text{EN superstructure: } F = r_F F_{dx}, \quad r_F = \dfrac{h_1 - h}{h_1 - h_0}, \quad 0 \le r_F \le 1",
        ],
    },
    "mechanical/L-9102": {
        "group": "load-accidental",
        "slug": "l-9102-forklift-impact-force",
        "featured_case": "L-9102-V1",
        "guidance": ("Use this for columns, walls and rack frames in a building where forklifts drive."),
        "formulas_latex": [
            r"W = G_n + Q_h",
            r"F = 5 W",
        ],
    },
    "mechanical/L-9103": {
        "group": "load-accidental",
        "slug": "l-9103-gas-explosion-pressure",
        "featured_case": "L-9103-V1",
        "guidance": ("Use this for walls, floors and key elements around a room with a natural gas supply."),
        "formulas_latex": [
            r"p_1 = 3 + p_{stat}",
            r"p_2 = 3 + \dfrac{p_{stat}}{2} + \dfrac{0.04}{(A_v/V)^2}",
            r"p_d = \max(p_1,\ p_2) \le 50\ \text{kN/m}^2",
        ],
    },
    "mechanical/L-9105": {
        "group": "load-accidental",
        "slug": "l-9105-lift-helicopter-impact",
        "featured_case": "L-9105-V1",
        "guidance": ("Use this for the floor under a lift pit, or a roof with a helipad."),
        "formulas_latex": [
            r"\text{lift: } P_k = \beta G, \quad 4 \le \beta \le 6",
            r"\text{helicopter: } P_k = 3 \sqrt{m}\ \text{(kN, kg)}",
            r"p_k = \dfrac{P_k}{2\ \text{m} \times 2\ \text{m}}",
        ],
    },
    "mechanical/L-9106": {
        "group": "load-accidental",
        "slug": "l-9106-en-impact-dynamics",
        "featured_case": "L-9106-V1",
        "guidance": ("Use this when the mass, speed and stiffness of the moving object are known."),
        "formulas_latex": [
            r"d_b = c_s\, \dfrac{v_0^2}{2 a} \sin\varphi",
            r"v_r = v_0 \sqrt{1 - \dfrac{d}{d_b}}",
            r"F_{dyn} = v_r \sqrt{k m}",
            r"F_d = \varphi_{dyn} F_{dyn}",
            r"\Delta t = \sqrt{\dfrac{m}{k}}",
            r"y_{req} = \dfrac{m v_r^2}{2 F_0}",
        ],
    },
    "mechanical/L-9107": {
        "group": "load-accidental",
        "slug": "l-9107-en-robustness-ties",
        "featured_case": "L-9107-V1",
        "guidance": ("Use this for the ties of a multi-storey frame or load-bearing wall building."),
        "formulas_latex": [
            r"\text{frame: } T_i = 0.8 (g_k + \psi q_k) s L \ge 75\ \text{kN}, \quad T_p = 0.4 (g_k + \psi q_k) s L \ge 75\ \text{kN}",
            r"\text{walls: } F_t = \min(60,\ 20 + 4 n_s)\ \text{kN/m}, \quad t_p = F_t",
            r"\text{walls: } t_i = \max\left[F_t,\ \dfrac{F_t (g_k + \psi q_k)}{7.5}\, \dfrac{z}{5}\right], \quad z = \min(5 H,\ L)",
            r"\text{vertical: } t_v = \max\left[\dfrac{34 A}{8000} \left(\dfrac{H}{t}\right)^2,\ 100\ \text{kN/m}\right]",
        ],
    },
    "mechanical/L-9109": {
        "group": "load-dynamics",
        "slug": "l-9109-falling-object-impact",
        "featured_case": "L-9109-V1",
        "guidance": ("Use this for a dropped load on a floor, beam, cover or protective roof."),
        "formulas_latex": [
            r"v = \sqrt{2 g h}, \quad W_i = m g h\, \dfrac{m}{m + m_e}",
            r"K = 1 + \sqrt{1 + \dfrac{2 h}{\delta_{st}} \dfrac{m}{m + m_e}}, \quad \delta_{st} = \dfrac{m g}{k}",
            r"K = 1 + \dfrac{h}{s} \dfrac{m}{m + m_e}\ \text{(stopped over } s)",
            r"F = K m g, \quad \delta = K \delta_{st}\ \text{or}\ s",
        ],
    },
    "mechanical/L-9110": {
        "group": "load-accidental",
        "slug": "l-9110-en-fire-load-density",
        "featured_case": "L-9110-V1",
        "guidance": (
            "Use this for the design fire of a compartment. The fire load goes into the parametric temperature curve."
        ),
        "formulas_latex": [
            r"q_{f,d} = q_{f,k}\, m\, \delta_{q1} \delta_{q2} \delta_n, \quad \delta_n = \prod \delta_{ni}",
            r"\text{growth: } Q = \left(\dfrac{t}{t_\alpha}\right)^2\ \text{MW}, \quad t_\alpha = 600,\ 300,\ 150,\ 75\ \text{s}",
            r"Q_{max} = \min\left(RHR_f A_{fi},\ 0.10\, m H_u A_v \sqrt{h_{eq}}\right), \quad H_u = 17.5\ \text{MJ/kg}",
            r"E = q_{f,d} A_{fi}, \quad t_1 = t_\alpha \sqrt{Q_{max}}",
            r"t_2 = t_1 + \dfrac{0.7 E - Q_{max} t_1/3}{Q_{max}}, \quad t_3 = t_2 + \dfrac{0.6 E}{Q_{max}}",
            r"\text{no plateau: } t_1 = t_2 = (2.1 E t_\alpha^2)^{1/3}, \quad Q_{max} = \left(\dfrac{t_1}{t_\alpha}\right)^2",
        ],
    },
    "mechanical/L-9201": {
        "group": "load-accidental",
        "slug": "l-9201-en-construction-loads",
        "featured_case": "L-9201-V1",
        "guidance": ("Use this for formwork, falsework and steel decking while the slab is cast."),
        "formulas_latex": [
            r"q_{cf} = \gamma_c h",
            r"q_{ca,in} = 0.10\, q_{cf}, \quad 0.75 \le q_{ca,in} \le 1.5\ \text{kN/m}^2; \quad q_{ca} = 0.75\ \text{kN/m}^2",
            r"q_{in} = q_{cf} + q_{cc} + q_{ca,in}",
            r"q_{out} = q_{cf} + q_{cc} + q_{ca}",
            r"L_w = \min(3\ \text{m},\ L)",
        ],
    },
    "mechanical/L-9202": {
        "group": "load-accidental",
        "slug": "l-9202-gb-formwork-pressure",
        "featured_case": "L-9202-V1",
        "guidance": ("Use this to size the sheathing, studs, walers and ties of wall and column formwork."),
        "formulas_latex": [
            r"F_1 = 0.28 \gamma_c t_0 \beta \sqrt{V}, \quad F_2 = \gamma_c H",
            r"F = \min(F_1,\ F_2); \quad F = F_2 \text{ for } V > 10\ \text{m/h or a slump above } 180\ \text{mm}",
            r"t_0 = \dfrac{200}{T + 15}; \quad \beta = 0.85,\ 0.9,\ 1.0 \text{ (slump up to 90, 130, 180 mm)}",
            r"h = \dfrac{F}{\gamma_c}, \quad P = F \left(H - \dfrac{h}{2}\right) + q_2 h",
        ],
    },
    "mechanical/L-9203": {
        "group": "load-accidental",
        "slug": "l-9203-asce-flood-loads",
        "featured_case": "L-9203-V1",
        "guidance": ("Use this for walls and foundations in a river flood zone with water speeds up to 3 m/s."),
        "formulas_latex": [
            r"d = d_f + 0.30\ \text{m}",
            r"d_h = \dfrac{a V^2}{2 g}",
            r"F_s = \dfrac{1}{2} \gamma_w d^2 b, \quad F_h = \gamma_w d_h d b, \quad F = F_s + F_h",
            r"p_b = \gamma_w (d + d_h), \quad M_b = F_s \dfrac{d}{3} + F_h \dfrac{d}{2}",
            r"F_i = \dfrac{\pi W_d V C_I C_O C_D C_B R_{max}}{2 g \Delta t}",
        ],
    },
    "mechanical/L-9204": {
        "group": "load-accidental",
        "slug": "l-9204-asce-breaking-wave",
        "featured_case": "L-9204-V1",
        "guidance": ("Use this for piles, columns and walls in coastal flood zones."),
        "formulas_latex": [
            r"d_s = 0.65 (BFE - G), \quad H_b = 0.78 d_s",
            r"F_w = 0.5 \gamma_w C_D D H_b^2",
            r"P_{max} = (C_p + 1.2)\, \gamma_w d_s",
            r"F_t = (1.1 C_p + 2.4)\, \gamma_w d_s^2 \quad (1.9 \text{ with water behind the wall})",
            r"F_t \sin^2 \alpha_v \sin^2 \alpha_h",
        ],
    },
    "mechanical/L-9205": {
        "group": "load-accidental",
        "slug": "l-9205-en-water-current-force",
        "featured_case": "L-9205-V1",
        "guidance": ("Use this for the force of a river or tidal current on a pier, pile or cofferdam."),
        "formulas_latex": [
            r"p = k\, \rho_{wa} v_{wa}^2, \quad k = 1.44\ \text{(rectangular)},\ 0.70\ \text{(circular)}",
            r"F_{wa} = \tfrac{1}{2}\, k\, \rho_{wa}\, h\, b\, v_{wa}^2",
            r"z_F = \tfrac{2}{3} h, \quad M_{wa} = F_{wa} z_F",
            r"F_{deb} = k_{deb} A_{deb} v_{wa}^2",
        ],
    },
    "mechanical/L-8201": {
        "group": "seismic-gb",
        "slug": "l-8201-gb-nonstructural-lateral-force",
        "featured_case": "L-8201-V1",
        "guidance": (
            "Use this for the seismic force on a non-structural component or building equipment by the "
            "equivalent lateral force method. Give its weight with contents, αmax of the frequent "
            "earthquake, γ and η from appendix M.2, its state and its height in the building."
        ),
        "formulas_latex": [
            r"F = \gamma\, \eta\, \zeta_1 \zeta_2\, \alpha_{max} G",
            r"\zeta_1 = 2.0\ \text{or}\ 1.0, \quad \zeta_2 = 1 + z/H",
        ],
    },
    "mechanical/L-8002": {
        "group": "seismic-gb",
        "slug": "l-8002-gb-site-class",
        "featured_case": "L-8002-V1",
        "guidance": (
            "Use this to classify a site for the seismic action from the shear-wave velocities of the soil "
            "layers and the overburden thickness. List the layers from the surface down to the computing "
            "depth; feed the class to mechanical/L-8004 for Tg."
        ),
        "formulas_latex": [
            r"v_{se} = d_0 / t, \quad t = \sum d_i / v_{si}, \quad d_0 = \min(d_{ov}, 20\ \text{m})",
            r"\text{class I}_0 \ldots \text{IV from } v_{se},\ d_{ov}\ \text{(GB 55002 Table 3.1.3)}",
        ],
    },
    "mechanical/L-8008": {
        "group": "seismic-gb",
        "slug": "l-8008-gb-liquefaction-index",
        "featured_case": "L-8008-V1",
        "guidance": (
            "Use this to check saturated sand and silt for liquefaction by the standard penetration test and "
            "to grade a borehole by its liquefaction index. Give each SPT point with the thickness and mid-"
            "depth of the soil it represents."
        ),
        "formulas_latex": [
            r"N_{cr} = N_0 \beta \left[\ln(0.6 d_s + 1.5) - 0.1 d_w\right] \sqrt{3/\rho_c}",
            r"I_{lE} = \sum \left(1 - N_i / N_{cri}\right) d_i W_i",
        ],
    },
    "mechanical/L-8102": {
        "group": "seismic-gb",
        "slug": "l-8102-gb-roof-projection-factor",
        "featured_case": "L-8102-V1",
        "guidance": (
            "Use this for penthouses, parapets and chimneys on the roof when the base shear method of "
            "mechanical/L-8101 is used: their seismic effects are tripled locally, not passed down."
        ),
        "formulas_latex": [
            r"S_{E,roof} = 3\, S_E\ \text{(base shear method)}",
        ],
    },
    "mechanical/L-8104": {
        "group": "seismic-gb",
        "slug": "l-8104-gb-storey-shear-distribution",
        "featured_case": "L-8104-V1",
        "guidance": (
            "Use this to share a storey seismic shear among frames or walls: by stiffness for rigid concrete "
            "floors, by tributary gravity for timber floors, and the mean of the two for precast floors."
        ),
        "formulas_latex": [
            r"V_m = V\, K_m / \sum K\ \text{(rigid)}, \quad V\, G_m / \sum G\ \text{(flexible)}, \quad \text{mean (semi-rigid)}",
        ],
    },
    "mechanical/L-8111": {
        "group": "seismic-gb",
        "slug": "l-8111-gb-gravity-second-order",
        "featured_case": "L-8111-V1",
        "guidance": (
            "Use this to decide whether a storey needs gravity second-order (P-delta) effects under the "
            "earthquake. Give the gravity above the storey, the mean storey drift, the storey shear and the "
            "height."
        ),
        "formulas_latex": [
            r"\theta_i = \frac{M_a}{M_0} = \frac{\sum G_i \Delta u_i}{V_i h_i} > 0.1",
        ],
    },
    "mechanical/L-8112": {
        "group": "seismic-gb",
        "slug": "l-8112-gb-regularity-check",
        "featured_case": "L-8112-V1",
        "guidance": (
            "Use this to classify a concrete or steel building as regular or irregular in plan and "
            "elevation. Give whichever ratios you have; each is checked against its limit in Tables 3.4.3-1 "
            "and 3.4.3-2."
        ),
        "formulas_latex": [
            r"\delta_{max}/\delta_{avg} > 1.2; \quad b/B > 0.30; \quad b_e/b < 0.50\ \text{or}\ A_o/A > 0.30",
            r"K_i/K_{i+1} < 0.70\ \text{or}\ K_i/\bar K_3 < 0.80; \quad \Delta b/B > 0.25; \quad V_{ui}/V_{ui+1} < 0.80",
        ],
    },
    "mechanical/L-8117": {
        "group": "seismic-gb",
        "slug": "l-8117-gb-time-history-rules",
        "featured_case": "L-8117-V1",
        "guidance": (
            "Use this when planning or checking an elastic time-history analysis: whether it is required, "
            "the peak acceleration to scale records to, how many must be real records, and whether the base "
            "shears pass."
        ),
        "formulas_latex": [
            r"H > 100,\ 80,\ 60\ \text{m}\ \Rightarrow\ \text{time history required}",
            r"n_{real} \ge 2n/3, \quad V_k \ge 0.65 V_0, \quad \bar V \ge 0.80 V_0",
        ],
    },
    "mechanical/L-1207": {
        "group": "load-basis",
        "slug": "l-1207-gb-live-load-reduction",
        "featured_case": "L-1207-V1",
        "guidance": (
            "Use this to reduce floor live loads for beams, columns, walls and foundations. Choose the "
            "occupancy and member, then give the beam tributary area, the storeys above or the car-park "
            "floor system as asked."
        ),
        "formulas_latex": [
            r"\psi = 0.9\ (A > 25\ \text{or}\ 50\ \text{m}^2), \quad 0.8,\ 0.6\ \text{car-park beams}",
            r"\psi = 0.85,\ 0.70,\ 0.65,\ 0.60,\ 0.55\ \text{by storeys above}",
        ],
    },
    "mechanical/L-1209": {
        "group": "load-basis",
        "slug": "l-1209-gb-roof-live-load",
        "featured_case": "L-1209-V1",
        "guidance": (
            "Use this for the minimum roof live load and its ψ factors by roof use. Compare with the snow "
            "load: the inaccessible-roof value is not combined with snow or wind."
        ),
        "formulas_latex": [
            r"q_k = 0.5,\ 2.0,\ 3.0,\ 4.5\ \text{kN/m}^2; \quad \psi_c = 0.7",
        ],
    },
    "mechanical/L-1211": {
        "group": "load-basis",
        "slug": "l-1211-gb-roof-dust-load",
        "featured_case": "L-1211-V1",
        "guidance": (
            "Use this for the dust load on roofs of foundries, steelworks and cement plants once the base "
            "value is read from Table 5.4.1. Give the roof slope and any heap location to get the design "
            "value and the total with snow or roof live load."
        ),
        "formulas_latex": [
            r"q_{a,d} = k_\alpha k_h q_a, \quad k_\alpha = (45 - \alpha)/20\ \text{between 25° and 45°}",
            r"k_h = 2.0\ (\le 2\Delta h \le 6\ \text{m}),\ 1.4\ (3\ \text{m gutter}); \quad + \max(s_k, q_r)",
        ],
    },
    "mechanical/L-1212": {
        "group": "load-basis",
        "slug": "l-1212-gb-construction-maintenance-load",
        "featured_case": "L-1212-V1",
        "guidance": (
            "Use this for the construction or maintenance point load on roof slabs, purlins, eaves and "
            "canopies, and the construction load on basement roofs."
        ),
        "formulas_latex": [
            r"P_k = 1.0\ \text{kN}, \ \text{one per 1.0 m (strength) or 2.5–3.0 m (overturning)}",
            r"q_c = 5.0\ \text{kN/m}^2\ \text{(basement roof)}",
        ],
    },
    "mechanical/L-1213": {
        "group": "load-basis",
        "slug": "l-1213-gb-railing-load",
        "featured_case": "L-1213-V1",
        "guidance": (
            "Use this for the design loads on railings of stairs, stands, balconies and accessible roofs. "
            "Give the post spacing and height to get the force and moment on one post."
        ),
        "formulas_latex": [
            r"q_h = 1.0\ \text{kN/m}\ (1.5\ \text{schools}), \quad q_v = 1.2\ \text{kN/m}\ \text{separately}",
            r"\text{EN 1991-1-1: } q_h = 0.5\ \text{(A, B, C1)},\ 1.0\ \text{(C2 to C4, D)},\ 3.0\ \text{(C5)},\ 2.0\ \text{kN/m (E)}",
            r"F = q_h s, \quad M = q_h s h \quad (\text{EN 1991-1-1: } h \le 1.2\ \text{m})",
        ],
    },
    "mechanical/L-1216": {
        "group": "load-basis",
        "slug": "l-1216-gb-helipad-load",
        "featured_case": "L-1216-V1",
        "guidance": (
            "Use this for a rooftop helipad when the helicopter type is unknown: the local wheel load and "
            "its area, the minimum equivalent uniform load and the dynamic factor for slabs and beams."
        ),
        "formulas_latex": [
            r"P_k = 20,\ 40,\ 60\ \text{kN on } a = 0.20,\ 0.25,\ 0.30\ \text{m}; \quad q_{eq} \ge 5.0\ \text{kN/m}^2",
            r"P_d = 1.4\, P_k",
        ],
    },
    "mechanical/L-1217": {
        "group": "load-basis",
        "slug": "l-1217-gb-dynamic-factor",
        "featured_case": "L-1217-V1",
        "guidance": (
            "Use this to turn handling, vehicle braking, helicopter or machine loads into static loads with "
            "a dynamic factor of at least 1.1."
        ),
        "formulas_latex": [
            r"Q_d = \mu Q, \quad \mu \ge 1.1;\ 1.1\text{–}1.3\ \text{handling};\ 1.4\ \text{helicopters}",
        ],
    },
    "mechanical/L-9206": {
        "group": "load-accidental",
        "slug": "l-9206-tsunami-loads",
        "featured_case": "L-9206-V1",
        "guidance": (
            "Use this for a first estimate of tsunami forces on a wall, a column or a whole shelter near the "
            "coast. Take the runup from the inundation map of the site. Combine only forces that act at the "
            "same time."
        ),
        "formulas_latex": [
            r"R = 1.3 R_0, \quad h_{max} = R - z",
            r"h u^2 = g R^2 \left[0.125 - 0.235 \dfrac{z}{R} + 0.11 \left(\dfrac{z}{R}\right)^2\right], \quad u = \sqrt{2 g R \left(1 - \dfrac{z}{R}\right)}",
            r"F_d = \tfrac{1}{2} \rho_s C_d B\, h u^2, \quad F_s = 1.5 F_d",
            r"F_h = \tfrac{1}{2} \rho_s g B h^2, \quad F_h = \rho_s g \left(h - \dfrac{h_w}{2}\right) h_w B, \quad h = R - z_w",
            r"F_i = 1.3 u \sqrt{k m_d (1 + c)}, \quad \dfrac{1}{k} = \dfrac{1}{k_s} + \dfrac{1}{k_d}",
            r"F_{dm} = \tfrac{1}{2} \rho_s C_d B_d\, h u^2, \quad B_d \ge 12 \text{ m}",
            r"F_b = \rho_s g V_w, \quad f_r = \rho_s g \min(h_{max} - h_1,\ h_b)",
        ],
    },
    "mechanical/L-9207": {
        "group": "load-accidental",
        "slug": "l-9207-ice-forces",
        "featured_case": "L-9207-V1",
        "guidance": (
            "Use this for bridge piers, intake towers, docks and dam gates in rivers and lakes that freeze. "
            "Take the ice thickness from records. For a wide sloping face give the bending strength of the "
            "ice and the ride-up height too."
        ),
        "formulas_latex": [
            r"F_c = C_a p D h, \quad C_a = \sqrt{\dfrac{5 h}{D} + 1}",
            r"F_b = 0.5 \tan(\alpha + 15^\circ) p h^2, \quad \alpha < 75^\circ",
            r"F = \min(F_c,\ F_b) \ (D/h \le 6), \quad F_c \ (D/h > 6)",
            r"p_A = \dfrac{8.1}{\sqrt{A}} \ge 1.5 \text{ MPa} \quad \text{or} \quad \dfrac{13}{\sqrt{A}} \ge 2 \text{ MPa}, \quad A = D h",
            r"W = \dfrac{\rho_i g h z}{\sin \alpha}, \quad T = W (\sin \alpha + \mu \cos \alpha), \quad A = \left[\dfrac{E h^3}{12 (1 - \nu^2) \rho_w g}\right]^{1/4}",
            r"C_V = \dfrac{\sigma h^2 + 6 A e^{-\pi/4} T \sin \alpha + T h \cos \alpha}{6 A e^{-\pi/4} - h \tan(\alpha + \arctan \mu)}",
            r"H = D \left[C_V \tan(\alpha + \arctan \mu) + T \cos \alpha\right]",
            r"F_{sp} = 3.3 h K_{1c} \sqrt{l}",
            r"E_k = \tfrac{1}{2} \rho_i h l^2 (1 + c) v^2, \quad \delta = \dfrac{E_k}{F_c}",
        ],
    },
}
