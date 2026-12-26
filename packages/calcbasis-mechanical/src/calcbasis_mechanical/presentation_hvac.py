"""Catalog presentation of heating, ventilation, air conditioning and cooling towers (IDs N-1xxx to N-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

HVAC_GROUPS = {
    "thermal-comfort": {
        "name": "Thermal comfort and heat stress",
        "name_zh": "热舒适与热应激",
        "description": (
            "Predicted mean vote and percentage dissatisfied after ISO 7730, mean radiant and operative "
            "temperature, adaptive comfort of buildings without cooling, draughts, local discomfort by "
            "floors, ceilings and walls, wet bulb globe temperature and heat index."
        ),
    },
    "building-loads": {
        "name": "Heating and cooling loads of buildings",
        "name_zh": "建筑冷热负荷",
        "description": (
            "Outdoor temperature of the design day, degree days, heat loss of rooms with additions, cold "
            "air through gaps, cooling load of walls, windows, persons, light and machines, fresh air, "
            "infiltration, and the sum for zones, system and coil."
        ),
    },
    "ventilation": {
        "name": "Ventilation and indoor air",
        "name_zh": "通风与室内空气品质",
        "description": (
            "Fresh air for persons, carbon dioxide and pollutants in a room, general and emergency "
            "ventilation, air balance of workshops, natural ventilation by wind and warm air, plant "
            "rooms, garages, kitchens, clean rooms and air tightness tests."
        ),
    },
    "room-air-distribution": {
        "name": "Room air distribution and ducts",
        "name_zh": "气流组织与风管",
        "description": (
            "Air jets from grilles, slots, nozzles and diffusers, their throw and drop, draught and air "
            "diffusion indices, displacement and underfloor supply, return grilles, and the size and "
            "leakage of ducts."
        ),
    },
    "smoke-control": {
        "name": "Smoke control in buildings",
        "name_zh": "建筑防烟与排烟",
        "description": (
            "Design fires, flames and the smoke of plumes in rooms and atria, clear height, filling time, "
            "exhaust flow of zones, garages and systems, inlets, vents and make-up air, air that holds "
            "smoke back, supply air of escape stairs and lobbies, forces at doors, leakage of gaps and "
            "walls, and pressures by warm air, fire, lifts and fans."
        ),
    },
    "air-conditioning-processes": {
        "name": "Air conditioning processes",
        "name_zh": "空气处理过程",
        "description": (
            "Supply air for the loads of a room, apparatus dew point and bypass factor of cooling coils, "
            "systems with return air, fresh air and reheat, several zones, variable air volume terminals, "
            "winter operation with humidifiers, evaporative cooling, dedicated outdoor air, heat "
            "recovery, filters in series, condensate drains and traps, and the pressure and power of "
            "fans."
        ),
    },
    "heating-cooling-terminals": {
        "name": "Radiators and radiant surfaces",
        "name_zh": "散热器与辐射末端",
        "description": (
            "Area, sections, output and water flow of radiators, and floors, ceilings and walls with "
            "pipes: heat per area, surface temperature, pipe length and loops, and cooling without "
            "condensation."
        ),
    },
    "hydronic-systems": {
        "name": "Chilled and heating water systems",
        "name_zh": "空调与供暖水系统",
        "description": (
            "Water flow of loads, pipe size and friction, gravity head, index loop with direct and "
            "reverse return, balance of loops, balancing and control valves, electricity of the pumps, "
            "make-up water and buffer tanks."
        ),
    },
    "refrigeration-heat-pumps": {
        "name": "Refrigeration, heat pumps and thermal storage",
        "name_zh": "制冷、热泵与蓄能",
        "description": (
            "Single-stage refrigeration cycle, Carnot limit, compressor and condenser, refrigerant lines, "
            "air and water source heat pumps, IPLV and SCOP of chiller plants, ice and water storage, and "
            "the loads of cold stores."
        ),
    },
    "cooling-towers": {
        "name": "Cooling towers",
        "name_zh": "冷却塔",
        "description": (
            "Range, approach and effectiveness, Merkel number, air flow and fill height of counterflow "
            "towers, cold water at other weather, load or fan speed, evaporation, cycles of "
            "concentration, blowdown and make-up water."
        ),
    },
}

HVAC_SYMBOLS = {
    "t_wp": r"t_{wp}",
    "t_sh": r"t_{sh}",
    "t_lp": r"t_{lp}",
    "t_pmin": r"t_{pmin}",
    "t_rp": r"t_{rp}",
    "t_srp": r"t_{srp}",
    "t_smax": r"t_{smax}",
    "t_wn": r"t_{wn}",
    "t_wnr": r"t_{wnr}",
    "t_wk": r"t_{wk}",
    "t_wkr": r"t_{wkr}",
    "t_wf": r"t_{wf}",
    "t_wfr": r"t_{wfr}",
    "t_wgr": r"t_{wgr}",
    "t_ws": r"t_{ws}",
    "t_wsr": r"t_{wsr}",
    "t_wpr": r"t_{wpr}",
    "r": r"r",
    "t_h": r"t_h",
    "Q_g": r"Q_g",
    "E_h": r"E_h",
    "PMV": r"PMV",
    "PPD": r"PPD",
    "t_cl": r"t_{cl}",
    "v_ar": r"v_{ar}",
    "E_b": r"E_b",
    "S_F": r"S_F",
    "Δt_ra": r"\Delta t_{ra}",
    "t_o": r"t_o",
    "f_cl": r"f_{cl}",
    "A_Du": r"A_{Du}",
    "A_cl": r"A_{cl}",
    "Q_e": r"Q_e",
    "Q_sen": r"Q_{sen}",
    "Q_st": r"Q_{st}",
    "p_v": r"p_v",
    "p_sb": r"p_{sb}",
    "t_rm": r"t_{rm}",
    "t_L1": r"t_{L1}",
    "t_U1": r"t_{U1}",
    "t_L2": r"t_{L2}",
    "t_U2": r"t_{U2}",
    "t_L3": r"t_{L3}",
    "t_U3": r"t_{U3}",
    "Δt_v": r"\Delta t_v",
    "aPMV": r"aPMV",
    "G": r"G",
    "DR_a": r"DR_a",
    "DR": r"DR",
    "t_F": r"t_F",
    "PD_v": r"PD_v",
    "PD_F": r"PD_F",
    "PD_r": r"PD_r",
    "PD": r"PD",
    "WBGT": r"WBGT",
    "WBGT_m": r"WBGT_m",
    "t_HI": r"t_{HI}",
    "n_H": r"n_H",
    "v_p": r"v_p",
    "v_f": r"v_f",
    "c_l": r"c_l",
    "P_eo": r"P_{eo}",
    "P_er": r"P_{er}",
    "M_g": r"M_g",
    "Q_a": r"Q_a",
    "G_p": r"G_p",
    "G_pm": r"G_{pm}",
    "G_pmp": r"G_{pmp}",
    "G_pmo": r"G_{pmo}",
    "g_A": r"g_A",
    "g_V": r"g_V",
    "RH_r": r"RH_r",
    "RH_m": r"RH_m",
    "G_cp": r"G_{cp}",
    "k_rh": r"k_{rh}",
    "G_x": r"G_x",
    "C": r"C",
    "y_2": r"y_2",
    "C_in": r"C_{in}",
    "C_out": r"C_{out}",
    "Q_o": r"Q_o",
    "Q_bm": r"Q_{bm}",
    "q_g": r"q_g",
    "μ_q": r"\mu_q",
    "x": r"x",
    "τ_90": r"\tau_{90}",
    "τ_99": r"\tau_{99}",
    "τ_999": r"\tau_{999}",
    "ε_I": r"\varepsilon_I",
    "H_r": r"H_r",
    "x_h": r"x_h",
    "x_j": r"x_j",
    "ΔC_f": r"\Delta C_f",
    "ρ_wn": r"\rho_{wn}",
    "q_v": r"q_v",
    "Q_j": r"Q_j",
    "Q_h": r"Q_h",
    "Q_q": r"Q_q",
    "Q_l": r"Q_l",
    "K_pj": r"K_{pj}",
    "V_inf": r"V_{inf}",
    "ACH": r"ACH",
    "V_vent": r"V_{vent}",
    "Q_si": r"Q_{si}",
    "Q_li": r"Q_{li}",
    "Q_sv": r"Q_{sv}",
    "Q_lv": r"Q_{lv}",
    "Δt_y": r"\Delta t_y",
    "Q_0": r"Q_0",
    "x_s": r"x_s",
    "C_zm": r"C_{zm}",
    "Q_z": r"Q_z",
    "t_zp": r"t_{zp}",
    "n_z": r"n_z",
    "φ_o": r"\varphi_o",
    "t_wo": r"t_{wo}",
    "Q_u": r"Q_u",
    "m_a": r"m_a",
    "H_p": r"H_p",
    "J_p": r"J_p",
    "Δt_1s": r"\Delta t_{1s}",
    "t_zs": r"t_{zs}",
    "t_1s": r"t_{1s}",
    "CL": r"CL",
    "g": r"g",
    "a": r"a",
    "TR": r"TR",
    "P_it": r"P_{it}",
    "q_p": r"q_p",
    "P_env": r"P_{env}",
    "v_q": r"v_q",
    "q_A": r"q_A",
    "q_r": r"q_r",
    "ΔCLTD": r"\Delta CLTD",
    "CLTD_m": r"CLTD_m",
    "CLF_p": r"CLF_p",
    "CLF_l": r"CLF_l",
    "CLF_a": r"CLF_a",
    "Q_ps": r"Q_{ps}",
    "Q_pl": r"Q_{pl}",
    "Q_as": r"Q_{as}",
    "Q_al": r"Q_{al}",
    "Q_lat": r"Q_{lat}",
    "SHF": r"SHF",
    "SHGF_c": r"SHGF_c",
    "I_DN": r"I_{DN}",
    "I_D": r"I_D",
    "F_WS": r"F_{WS}",
    "F_WG": r"F_{WG}",
    "Q_lr": r"Q_{lr}",
    "X": r"X",
    "Q_sd": r"Q_{sd}",
    "Q_ld": r"Q_{ld}",
    "s_f": r"s_f",
    "Q_sc": r"Q_{sc}",
    "Q_lc": r"Q_{lc}",
    "Q_se": r"Q_{se}",
    "Q_le": r"Q_{le}",
    "Q_sf": r"Q_{sf}",
    "Q_lf": r"Q_{lf}",
    "x_c": r"x_c",
    "t_x": r"t_x",
    "t_∞": r"t_∞",
    "t_τ": r"t_τ",
    "dt": r"dt",
    "Δt_Q": r"\Delta t_Q",
    "LF": r"LF",
    "e": r"e",
    "n_q": r"n_q",
    "t_q": r"t_q",
    "P_q": r"P_q",
    "B_r": r"B_r",
    "I_sn": r"I_{sn}",
    "W_4": r"W_4",
    "Q_4": r"Q_4",
    "E_e": r"E_e",
    "EP_h": r"EP_h",
    "EP_c": r"EP_c",
    "EP_w": r"EP_w",
    "E_rd": r"E_{rd}",
    "E_R": r"E_R",
    "E_E": r"E_E",
    "REP_p": r"REP_p",
    "E_g": r"E_g",
    "EP_t": r"EP_t",
    "W_j": r"W_j",
    "G_n": r"G_n",
    "G_3": r"G_3",
    "G_zj": r"G_{zj}",
    "G_zp": r"G_{zp}",
    "C_p1": r"C_{p1}",
    "C_p2": r"C_{p2}",
    "ξ_j": r"ξ_j",
    "ρ_np": r"\rho_{np}",
    "ρ_wf": r"\rho_{wf}",
    "F_j": r"F_j",
    "Δt_H": r"\Delta t_H",
    "t_pg": r"t_{pg}",
    "t_pm": r"t_{pm}",
    "Q_2p": r"Q_{2p}",
    "F_z": r"F_z",
    "v_t": r"v_t",
    "v_lo": r"v_{lo}",
    "v_hi": r"v_{hi}",
    "V_v": r"V_v",
    "TLV": r"TLV",
    "m_g": r"m_g",
    "LEL": r"LEL",
    "τ_L": r"\tau_L",
    "F_0": r"F_0",
    "A_L": r"A_L",
    "v_L": r"v_L",
    "L_12": r"L_{12}",
    "L_q": r"L_q",
    "F_o": r"F_o",
    "v_o": r"v_o",
    "y_a": r"y_a",
    "G_c": r"G_c",
    "Q_t1": r"Q_{t1}",
    "m_H": r"m_H",
    "V_O": r"V_O",
    "t_k": r"t_k",
    "t_py": r"t_{py}",
    "Δh_1": r"\Delta h_1",
    "Δh_2": r"\Delta h_2",
    "H_g": r"H_g",
    "q_R": r"q_R",
    "q_L": r"q_L",
    "q_V": r"q_V",
    "u": r"u",
    "A_u": r"A_u",
    "x_o": r"x_o",
    "N_o": r"N_o",
    "G_v": r"G_v",
    "t_100": r"t_{100}",
    "V_e": r"V_e",
    "C_nm": r"C_{nm}",
    "N_g": r"N_g",
    "N_L": r"N_L",
    "V_S": r"V_S",
    "x_q": r"x_q",
    "N_50": r"N_{50}",
    "q_50": r"q_{50}",
    "ΔP_x": r"\Delta P_x",
    "ELA": r"ELA",
    "ELA_A": r"ELA_A",
    "NL": r"NL",
    "v_r": r"v_r",
    "ACH_I": r"ACH_I",
    "L_in": r"L_{in}",
    "L_out": r"L_{out}",
    "z_n": r"z_n",
    "n_in": r"n_{in}",
    "ΔP_0": r"\Delta P_0",
    "Y": r"Y",
    "L_jc": r"L_{jc}",
    "L_cj": r"L_{cj}",
    "F_jc": r"F_{jc}",
    "F_cj": r"F_{cj}",
    "Δρ": r"\Delta \rho",
    "P_3": r"P_3",
    "P_4": r"P_4",
    "L_4": r"L_4",
    "C_3": r"C_3",
    "C_4": r"C_4",
    "C_x": r"C_x",
    "G_t": r"G_t",
    "V_met": r"V_{met}",
    "H_met": r"H_{met}",
    "p_m": r"p_m",
    "χ_c": r"\chi_c",
    "Z_1": r"Z_1",
    "Z_b": r"Z_b",
    "Z_w": r"Z_w",
    "z_f": r"z_f",
    "z": r"z",
    "H_s": r"H_s",
    "H_q": r"H_q",
    "z_b": r"z_b",
    "v_i": r"v_i",
    "v_v": r"v_v",
    "S_m": r"S_m",
    "z_a": r"z_a",
    "z_h": r"z_h",
    "A_l": r"A_l",
    "H_m": r"H_m",
    "H_v": r"H_v",
    "H_k": r"H_k",
    "y": r"y",
    "A_bo": r"A_{bo}",
    "Δp_bo": r"\Delta p_{bo}",
    "Δp_bf": r"\Delta p_{bf}",
    "n_g": r"n_g",
    "A_ir": r"A_{ir}",
    "A_io": r"A_{io}",
    "A_rs": r"A_{rs}",
    "Δp_g": r"\Delta p_g",
    "Δp_ri": r"\Delta p_{ri}",
    "Δp_so": r"\Delta p_{so}",
    "t_sg": r"t_{sg}",
    "RSHF": r"RSHF",
    "t_ADP": r"t_{ADP}",
    "t_Dg": r"t_{Dg}",
    "X_g": r"X_g",
    "t_D": r"t_D",
    "CSHF": r"CSHF",
    "m_og": r"m_{og}",
    "t_cg": r"t_{cg}",
    "Q_cs": r"Q_{cs}",
    "Q_cl": r"Q_{cl}",
    "W_c": r"W_c",
    "V_ot": r"V_{ot}",
    "V_st": r"V_{st}",
    "t_wr": r"t_{wr}",
    "f_o": r"f_o",
    "L_Q": r"L_Q",
    "L_W": r"L_W",
    "m_k": r"m_k",
    "v_y": r"v_y",
    "v_ρ": r"v_ρ",
    "d_o": r"d_o",
    "A_fr": r"A_{fr}",
    "t_wb": r"t_{wb}",
    "Δt_max": r"\Delta t_{max}",
    "ε_i": r"\varepsilon_i",
    "W_3": r"W_3",
    "t_wx": r"t_{wx}",
    "E_n": r"E_n",
    "t_y": r"t_y",
    "D_y": r"D_y",
    "C_y": r"C_y",
    "B_o": r"B_o",
    "H_o": r"H_o",
    "a_q": r"a_q",
    "Δp_ex": r"\Delta p_{ex}",
    "s_in": r"s_{in}",
    "G_u": r"G_u",
    "COP_h": r"COP_h",
    "COP_c": r"COP_c",
    "EATR": r"EATR",
    "OACF": r"OACF",
    "U_e": r"U_e",
    "t_z": r"t_z",
    "t_lw": r"t_{lw}",
    "t_lc": r"t_{lc}",
    "m_lu": r"m_{lu}",
    "m_lb": r"m_{lb}",
    "x_l": r"x_l",
    "η_CD": r"\eta_{CD}",
    "u_W": r"u_W",
    "q_n": r"q_n",
    "SFP_i": r"SFP_i",
    "SFP_l": r"SFP_l",
    "η_tm": r"\eta_{tm}",
    "η_vu": r"\eta_{vu}",
    "SPI": r"SPI",
    "pef": r"pef",
    "SEC": r"SEC",
    "AEC": r"AEC",
    "AHS": r"AHS",
    "Q_defr": r"Q_{defr}",
    "MRE": r"MRE",
    "COP_l": r"COP_l",
    "v_x": r"v_x",
    "s_X": r"s_X",
    "q_x": r"q_x",
    "Ar_0": r"Ar_0",
    "z_K": r"z_K",
    "x_z": r"x_z",
    "s_L": r"s_L",
    "v_z": r"v_z",
    "Δt_L": r"\Delta t_L",
    "K_n": r"K_n",
    "y_m": r"y_m",
    "ADPI": r"ADPI",
    "N_h": r"N_h",
    "c_R": r"c_R",
    "c_z": r"c_z",
    "τ_n": r"\tau_n",
    "Δt_min": r"\Delta t_{min}",
    "ρ_j": r"\rho_j",
    "Gr": r"Gr",
    "Φ_k": r"Φ_k",
    "g_t": r"g_t",
    "y_v": r"y_v",
    "y_t": r"y_t",
    "v_l": r"v_l",
    "s_V": r"s_V",
    "u_n": r"u_n",
    "Q_N": r"Q_N",
    "ΔT_N": r"\Delta T_N",
    "Q_Nn": r"Q_{Nn}",
    "t_ps": r"t_{ps}",
    "t_fj": r"t_{fj}",
    "t_pj": r"t_{pj}",
    "Δd_w": r"\Delta d_w",
    "ΔP_j": r"\Delta P_j",
    "I_n": r"I_n",
    "t_sm": r"t_{sm}",
    "t_wm": r"t_{wm}",
    "d_j": r"d_j",
    "s_g": r"s_g",
    "x_a": r"x_a",
    "ΔP_max": r"\Delta P_{max}",
    "ΔP_min": r"\Delta P_{min}",
    "x_G": r"x_G",
    "p_p": r"p_p",
    "ΔP_v": r"\Delta P_v",
    "K_vs": r"K_{vs}",
    "R_v": r"R_v",
    "ΔP_o": r"\Delta P_o",
    "ΔP_c": r"\Delta P_c",
    "P_v": r"P_v",
    "G_q": r"G_q",
    "ρ_2c": r"\rho_{2c}",
    "t_ao": r"t_{ao}",
    "UA_0": r"UA_0",
    "EHR": r"EHR",
    "EHR_a": r"EHR_a",
    "ECR": r"ECR",
    "ECR_a": r"ECR_a",
    "V_pipe": r"V_{pipe}",
    "ΔP_w": r"\Delta P_w",
    "k_P": r"k_P",
    "k_W": r"k_W",
    "t_gd": r"t_{gd}",
    "t_hd": r"t_{hd}",
    "ΔP_p": r"\Delta P_p",
    "r_q": r"r_q",
    "h_2s": r"h_{2s}",
    "t_H": r"t_H",
    "t_H2": r"t_{H2}",
    "η_II": r"\eta_{II}",
    "COP_C2": r"COP_{C2}",
    "COP_2": r"COP_2",
    "p_i": r"p_i",
    "h_4": r"h_4",
    "h_5": r"h_5",
    "h_7": r"h_7",
    "r_L": r"r_L",
    "W_L": r"W_L",
    "Δh_l": r"\Delta h_l",
    "Δh_h": r"\Delta h_h",
    "P_h": r"P_h",
    "c_v": r"c_v",
    "t_1x": r"t_{1x}",
    "t_3x": r"t_{3x}",
    "Δt_sh": r"\Delta t_{sh}",
    "Δt_sc": r"\Delta t_{sc}",
    "q_ex": r"q_{ex}",
    "g_q": r"g_q",
    "COP_x": r"COP_x",
    "ξ_L": r"ξ_L",
    "η_cl": r"\eta_{cl}",
    "V_sw": r"V_{sw}",
    "V_sn": r"V_{sn}",
    "D_n": r"D_n",
    "t_ds": r"t_{ds}",
    "EER": r"EER",
    "HRR": r"HRR",
    "U_o": r"U_o",
    "r2": r"r2",
    "t_bo": r"t_{bo}",
    "c_h": r"c_h",
    "L_sc": r"L_{sc}",
    "m_n": r"m_n",
    "Δv_e": r"\Delta v_e",
    "x_w": r"x_w",
    "h_10": r"h_{10}",
    "h_8": r"h_8",
    "Q_rej": r"Q_{rej}",
    "ξ_s": r"ξ_s",
    "ξ_w": r"ξ_w",
    "ξ_g": r"ξ_g",
    "ξ_r": r"ξ_r",
    "ξ_l": r"ξ_l",
    "Δh_e": r"\Delta h_e",
    "COP_r": r"COP_r",
    "t_bp": r"t_{bp}",
    "Q_bp": r"Q_{bp}",
    "Q_hp": r"Q_{hp}",
    "SCOP": r"SCOP",
    "COP_s": r"COP_s",
    "Q_aux": r"Q_{aux}",
    "s_aux": r"s_{aux}",
    "E_hp": r"E_{hp}",
    "E_aux": r"E_{aux}",
    "t_bal": r"t_{bal}",
    "Q_L": r"Q_L",
    "EER_s": r"EER_s",
    "t_wl": r"t_{wl}",
    "t_wh": r"t_{wh}",
    "Q_ex": r"Q_{ex}",
    "s_q": r"s_q",
    "COP_w": r"COP_w",
    "E_in": r"E_{in}",
    "E_out": r"E_{out}",
    "E_im": r"E_{im}",
    "r_im": r"r_{im}",
    "e_in": r"e_{in}",
    "e_out": r"e_{out}",
    "s_d": r"s_d",
    "COP_t": r"COP_t",
    "E_ref": r"E_{ref}",
    "PER": r"PER",
    "e_u": r"e_u",
    "E_sv": r"E_{sv}",
    "s_sv": r"s_{sv}",
    "COP_A": r"COP_A",
    "COP_B": r"COP_B",
    "COP_D": r"COP_D",
    "IPLV_r": r"IPLV_r",
    "IPLV": r"IPLV",
    "s_BC": r"s_{BC}",
    "T_100": r"T_{100}",
    "EER_B": r"EER_B",
    "C_Dc": r"C_{Dc}",
    "q_H1": r"q_{H1}",
    "P_H1": r"P_{H1}",
    "q_H2": r"q_{H2}",
    "P_H2": r"P_{H2}",
    "q_H3": r"q_{H3}",
    "P_H3": r"P_{H3}",
    "C_Dh": r"C_{Dh}",
    "t_off": r"t_{off}",
    "t_on": r"t_{on}",
    "T_test": r"T_{test}",
    "SEER2": r"SEER2",
    "HSPF2": r"HSPF2",
    "PLF": r"PLF",
    "F_def": r"F_{def}",
    "BL_d": r"BL_d",
    "HSPF_s": r"HSPF_s",
    "P_A": r"P_A",
    "r_B": r"r_B",
    "r_C": r"r_C",
    "r_D": r"r_D",
    "IEER": r"IEER",
    "IEER_i": r"IEER_i",
    "EER_A": r"EER_A",
    "EER_C": r"EER_C",
    "EER_D": r"EER_D",
    "EER_f": r"EER_f",
    "x_C": r"x_C",
    "φ_ful(35)": r"\varphi_{ful(35)}",
    "P_ful(35)": r"P_{ful(35)}",
    "φ_ful(29)": r"\varphi_{ful(29)}",
    "P_ful(29)": r"P_{ful(29)}",
    "SEER": r"SEER",
    "CSTL": r"CSTL",
    "CSTE": r"CSTE",
    "Σn": r"Σn",
    "f_L": r"f_L",
    "f_R": r"f_R",
    "f_D": r"f_D",
    "COP_0": r"COP_0",
    "SCOP_r": r"SCOP_r",
    "COP_1": r"COP_1",
    "EER_1": r"EER_1",
    "e_t1": r"e_{t1}",
    "e_k1": r"e_{k1}",
    "Q_so": r"Q_{so}",
    "q_ice": r"q_{ice}",
    "Q_day": r"Q_{day}",
    "Σq": r"Σq",
    "ECR_l": r"ECR_l",
    "Σm": r"Σm",
    "COP_d": r"COP_d",
    "COP_n": r"COP_n",
    "r_0": r"r_0",
    "ΔW_y": r"\Delta W_y",
    "η_cd": r"\eta_{cd}",
    "U_L": r"U_L",
    "U_hx": r"U_{hx}",
    "A_hx": r"A_{hx}",
    "Q_YR": r"Q_{YR}",
    "A_IN": r"A_{IN}",
    "f_x": r"f_x",
    "J_u": r"J_u",
    "Q_H": r"Q_H",
    "J_T": r"J_T",
    "A_C": r"A_C",
    "C_c0": r"C_{c0}",
    "Eff": r"Eff",
    "DJ": r"DJ",
    "F_co2": r"F_{co2}",
    "SAV": r"SAV",
    "PI": r"PI",
    "Q_co2": r"Q_{co2}",
    "ΔQ_k": r"\Delta Q_k",
    "Δγ": r"\Delta γ",
    "GCR": r"GCR",
    "n_3": r"n_3",
    "n_4": r"n_4",
    "n_5": r"n_5",
    "Q_S": r"Q_S",
    "Q_Sm": r"Q_{Sm}",
    "g_v": r"g_v",
    "G_g": r"G_g",
    "G_b": r"G_b",
    "g_l": r"g_l",
    "t_tu": r"t_{tu}",
    "λ_tu": r"\lambda_{tu}",
    "C_k": r"C_k",
    "Q_tu": r"Q_{tu}",
    "K_tu": r"K_{tu}",
    "T_h": r"T_h",
    "N_OG": r"N_{OG}",
    "Δh_m": r"\Delta h_m",
    "Δh_a": r"\Delta h_a",
    "h_La": r"h_{La}",
    "Z_f": r"Z_f",
    "R_g": r"R_g",
    "T_hg": r"T_{hg}",
    "r_G": r"r_G",
    "Ka": r"Ka",
    "p_F": r"p_F",
    "P_F": r"P_F",
    "ρ_mix": r"\rho_{mix}",
    "Me": r"Me",
    "δT": r"δT",
    "t_wb1": r"t_{wb1}",
    "x_E": r"x_E",
    "r_g": r"r_g",
    "B_g": r"B_g",
    "x_M": r"x_M",
    "C_ms": r"C_{ms}",
    "C_rs": r"C_{rs}",
    "C_ss": r"C_{ss}",
    "C_mi": r"C_{mi}",
    "C_ri": r"C_{ri}",
    "C_si": r"C_{si}",
    "g_o": r"g_o",
}

HVAC = {
    "mechanical/N-1001": {
        "group": "building-loads",
        "slug": "n-1001-summer-day-temperature",
        "featured_case": "N-1001-V1",
        "guidance": (
            "Use this for the outdoor temperature at the hour of the peak load, or for all 24 hours by "
            "repeating it. Both temperatures are in annex A of the code or in the weather data of the "
            "place."
        ),
        "formulas_latex": [
            r"\Delta t_r = \frac{t_{wg} - t_{wp}}{0.52}",
            r"t_{sh} = t_{wp} + \beta \, \Delta t_r",
            r"t_{\min} = t_{wp} - 0.47 \, \Delta t_r, \quad t_{\max} = t_{wp} + 0.52 \, \Delta t_r",
        ],
    },
    "mechanical/N-1002": {
        "group": "building-loads",
        "slug": "n-1002-simplified-design-temperatures",
        "featured_case": "N-1002-V1",
        "guidance": (
            "Use this where the record of the station is too short for the ranking. For the ranking "
            "itself use mechanical/N-1003."
        ),
        "formulas_latex": [
            r"t_{wn} = 0.57 t_{lp} + 0.43 t_{p,min}",
            r"t_{wk} = 0.30 t_{lp} + 0.70 t_{p,min}",
            r"t_{wf} = 0.71 t_{rp} + 0.29 t_{max}",
            r"t_{wg} = 0.47 t_{rp} + 0.53 t_{max}",
            r"t_{ws} = \kappa t_{s,rp} + (1 - \kappa) t_{s,max}, \quad \kappa = 0.72, \ 0.75, \ 0.80",
            r"t_{wp} = 0.80 t_{rp} + 0.20 t_{max}",
        ],
    },
    "mechanical/N-1003": {
        "group": "building-loads",
        "slug": "n-1003-design-parameter-ranks",
        "featured_case": "N-1003-V1",
        "guidance": (
            "Use this for which value of the record a design parameter takes. For the simplified way use "
            "mechanical/N-1002."
        ),
        "formulas_latex": [
            r"r = 5n + 1 \ \text{(heating, summer daily mean)}",
            r"r = n + 1 \ \text{(winter air conditioning)}",
            r"r = 50n + 1 \ \text{(summer dry bulb, wet bulb)}",
            r"r = 7n + 1 \ \text{(summer enthalpy)}",
        ],
    },
    "mechanical/N-1007": {
        "group": "building-loads",
        "slug": "n-1007-degree-days",
        "featured_case": "N-1007-V1",
        "guidance": (
            "Use this to compare climates or to estimate the energy for heating. Enter the mean "
            "temperatures by day, or by month for a first estimate. With the loss of the building and its "
            "gains you get the balance point."
        ),
        "formulas_latex": [
            r"D_h = \sum d_j \max (t_h - t_m, \ 0)",
            r"D_c = \sum d_j \max (t_m - t_c, \ 0)",
            r"t_b = t_n - \frac{1000 \, Q_g}{H_t}",
            r"D_b = \sum d_j \max (t_b - t_m, \ 0)",
            r"E_h = \frac{24 \, H_t D_b}{1000 \, \eta}",
            r"d_t = \sum d_j",
        ],
    },
    "mechanical/N-1101": {
        "group": "thermal-comfort",
        "slug": "n-1101-pmv-ppd",
        "featured_case": "N-1101-V1",
        "guidance": (
            "Use this for offices, homes and other moderate rooms, with one mean velocity and "
            "temperature. ISO 7730:1984 recommended votes between −0.5 and +0.5, where at most 10 % are "
            "dissatisfied. Clothing and activity count as much as the temperature, so try the values of "
            "light and warm clothes."
        ),
        "formulas_latex": [
            r"M = 58.15 \, M_t, \quad I_{cl} = 0.155 \, I_c, \quad H = M - W",
            r"f_{cl} = 1 + 1.29 \, I_{cl} \ (I_{cl} \le 0.078), \quad f_{cl} = 1.05 + 0.645 \, I_{cl} \ (I_{cl} > 0.078)",
            r"h_c = \max \left( 2.38 |t_{cl} - t_a|^{0.25}, \ 12.1 \sqrt{v_{ar}} \right)",
            r"\begin{gathered} R_c = 3.96 \cdot 10^{-8} f_{cl} [(t_{cl} + 273)^4 - (t_r + 273)^4] \\ C_c = f_{cl} h_c (t_{cl} - t_a) \end{gathered}",
            r"t_{cl} = 35.7 - 0.028 H - I_{cl} (R_c + C_c)",
            r"E_s = 3.05 \cdot 10^{-3} (5733 - 6.99 H - p_a) + \max [0.42 (H - 58.15), 0]",
            r"E_b = 1.7 \cdot 10^{-5} M (5867 - p_a) + 0.0014 M (34 - t_a)",
            r"S = H - E_s - E_b - R_c - C_c",
            r"PMV = (0.303 \, e^{-0.036 M} + 0.028) S",
            r"PPD = 100 - 95 \exp (-0.03353 \, PMV^4 - 0.2179 \, PMV^2)",
        ],
    },
    "mechanical/N-1102": {
        "group": "thermal-comfort",
        "slug": "n-1102-mean-radiant-temperature",
        "featured_case": "N-1102-V1",
        "guidance": (
            "Use this to turn the reading of a black globe into the radiant temperature that comfort and "
            "heat stress need. Wait until the reading is steady and measure the velocity at the globe. "
            "The result goes into mechanical/N-1101 or mechanical/N-1104."
        ),
        "formulas_latex": [
            r"h_n = 1.4 \left( \frac{|t_g - t_a|}{D_g} \right)^{0.25}",
            r"h_f = \frac{6.3 \, v_a^{0.6}}{D_g^{0.4}}",
            r"h_g = \max (h_n, h_f)",
            r"t_r = \left[ (t_g + 273.15)^4 + \frac{h_g (t_g - t_a)}{\varepsilon_g \sigma} \right]^{0.25} - 273.15",
            r"\Delta t_r = t_r - t_g",
        ],
    },
    "mechanical/N-1103": {
        "group": "thermal-comfort",
        "slug": "n-1103-radiant-temperature-surfaces",
        "featured_case": "N-1103-V1",
        "guidance": (
            "Use this when you know the temperature of each surface around a person. From a globe "
            "thermometer use mechanical/N-1102."
        ),
        "formulas_latex": [
            r"S_F = \sum F_j",
            r"t_r = \left[ \frac{\sum F_j (t_j + 273.15)^4}{S_F} \right]^{0.25} - 273.15",
            r"t_l = \frac{\sum F_j t_j}{S_F}",
            r"t_{min} = \min t_j, \quad t_{max} = \max t_j",
            r"\Delta t_{ra} = t_r - t_a",
        ],
    },
    "mechanical/N-1104": {
        "group": "thermal-comfort",
        "slug": "n-1104-operative-temperature",
        "featured_case": "N-1104-V1",
        "guidance": (
            "Use this when a rule gives its limits as operative temperature, or to compare a room with "
            "cold walls and warm air with one that has the same temperature all over. The steps are those "
            "of ISO 7730."
        ),
        "formulas_latex": [
            r"t_o = A_w t_a + (1 - A_w) t_r",
            r"\begin{gathered} A_w = 0.5 \ (v_a < 0.2), \quad A_w = 0.6 \ (0.2 \le v_a < 0.6) \\ A_w = 0.7 \ (0.6 \le v_a \le 1.0 \ \text{m/s}) \quad \text{(weights)} \end{gathered}",
            r"A_w = \frac{\sqrt{10 v_a}}{1 + \sqrt{10 v_a}} \quad \text{(root)}",
            r"A_w = \frac{h_c}{h_c + h_r} \quad \text{(coefficients)}",
            r"\Delta t_o = t_o - t_a",
        ],
    },
    "mechanical/N-1105": {
        "group": "thermal-comfort",
        "slug": "n-1105-metabolic-heat",
        "featured_case": "N-1105-V1",
        "guidance": (
            "Use this for the heat one person gives off. For whether the room is comfortable use mechanical/N-1101."
        ),
        "formulas_latex": [
            r"A_{Du} = 0.202 \, m^{0.425} h^{0.725}",
            r"M = \text{met} \cdot 58.2 \, A_{Du}",
            r"Q_c = 14.8 \, V^{0.5} (t_b - t)",
            r"Q_r = 11.603 \, (t_b - t_s)",
            r"Q_e = 181.76 \, V^{0.4} (p_{sb} - p_v)",
            r"Q_{sk} = Q_c + Q_r + Q_e",
            r"Q_{st} = M - Q_{sk}",
        ],
    },
    "mechanical/N-1106": {
        "group": "thermal-comfort",
        "slug": "n-1106-adaptive-comfort",
        "featured_case": "N-1106-V1",
        "guidance": (
            "Use this for buildings with windows that open and no cooling, to see whether they get too "
            "hot in summer. Put the daily means of the last week into the table, yesterday first. For "
            "cooled rooms use mechanical/N-1101."
        ),
        "formulas_latex": [
            r"t_m = \frac{\sum \alpha_r^{i-1} t_{di}}{\sum \alpha_r^{i-1}} \quad \text{or} \quad t_m = t_{rm}",
            r"\begin{gathered} t_n = 0.31 \, t_m + 17.8 \quad \text{(ASHRAE 55)} \\ t_n = 0.33 \, t_m + 18.8 \quad \text{(EN 16798-1)} \\ t_n = 0.534 \, t_m + 12.9 \quad \text{(Humphreys)} \end{gathered}",
            r"\begin{gathered} t_L = t_n - 2.5, \ t_n - 3.5 \quad \text{(ASHRAE 55)} \\ t_L = t_n - 3, \ t_n - 4, \ t_n - 5 \quad \text{(EN 16798-1)} \end{gathered}",
            r"\begin{gathered} t_U = t_n + 2.5 + \Delta t_v, \ t_n + 3.5 + \Delta t_v \quad \text{(ASHRAE 55)} \\ t_U = t_n + 2 + \Delta t_v, \ t_n + 3 + \Delta t_v, \ t_n + 4 + \Delta t_v \quad \text{(EN 16798-1)} \end{gathered}",
            r"\Delta t_v = 1.2 \ (0.6 \ \text{m/s}), \ 1.8 \ (0.9 \ \text{m/s}), \ 2.2 \ \text{K} \ (1.2 \ \text{m/s}), \quad t_o \ge 25 \, ^\circ\text{C}",
            r"\Delta t_n = t_o - t_n",
        ],
    },
    "mechanical/N-1107": {
        "group": "thermal-comfort",
        "slug": "n-1107-adaptive-pmv",
        "featured_case": "N-1107-V1",
        "guidance": (
            "Use this for a room that is not cooled or heated by machine. For the vote of Fanger itself "
            "use mechanical/N-1101."
        ),
        "formulas_latex": [
            r"aPMV = \frac{PMV}{1 + \lambda \, PMV}",
            r"\text{severe cold and cold: } \lambda = 0.24 \ (PMV \ge 0), \ -0.50 \ (PMV < 0)",
            r"\text{education } 0.21 / -0.29; \ \text{other zones } 0.21 / -0.49, \ \text{education } 0.17 / -0.28",
            r"\Delta = aPMV - PMV",
        ],
    },
    "mechanical/N-1108": {
        "group": "thermal-comfort",
        "slug": "n-1108-draught-rate",
        "featured_case": "N-1108-V1",
        "guidance": (
            "Use this at desks near air outlets, windows and doors, with the velocity at the neck. Give "
            "the share you accept to get the highest velocity. Colder and more unsteady air is felt "
            "sooner."
        ),
        "formulas_latex": [
            r"DR = \frac{(34 - t_a)(v - 0.05)^{0.62} (0.37 \, v \cdot 100 \, T_u + 3.14)}{100} \le 1",
            r"v = \max (v_a, \ 0.05 \ \text{m/s})",
            r"DR(v_m) = DR_a",
        ],
    },
    "mechanical/N-1109": {
        "group": "thermal-comfort",
        "slug": "n-1109-local-discomfort",
        "featured_case": "N-1109-V1",
        "guidance": (
            "Use this after the room as a whole is comfortable, for floor heating, heated or cooled "
            "ceilings, large windows and displacement ventilation. Give only the values that matter; the "
            "largest share decides."
        ),
        "formulas_latex": [
            r"PD_v = \frac{100}{1 + \exp (5.76 - 0.856 \, \Delta t_h)}",
            r"PD_F = 100 - 94 \exp (-1.387 + 0.118 \, t_F - 0.0025 \, t_F^2)",
            r"PD_r = \frac{100}{1 + \exp (2.84 - 0.174 \, \Delta t_p)} - 5.5 \quad \text{(warm ceiling, } \Delta t_p < 23 \ \text{K)}",
            r"PD_r = \frac{100}{1 + \exp (6.61 - 0.345 \, \Delta t_p)} \quad \text{(cool wall, } \Delta t_p < 15 \ \text{K)}",
            r"PD_r = \frac{100}{1 + \exp (9.93 - 0.50 \, \Delta t_p)} \quad \text{(cool ceiling, } \Delta t_p < 15 \ \text{K)}",
            r"PD_r = \frac{100}{1 + \exp (3.72 - 0.052 \, \Delta t_p)} - 3.5 \quad \text{(warm wall, } \Delta t_p < 35 \ \text{K)}",
            r"PD = \max (PD_v, PD_F, PD_r)",
        ],
    },
    "mechanical/N-1110": {
        "group": "thermal-comfort",
        "slug": "n-1110-wet-bulb-globe-temperature",
        "featured_case": "N-1110-V1",
        "guidance": (
            "Use this for work in foundries, laundries, greenhouses and outdoors in summer. Weight the "
            "places by the minutes spent there. The limit depends on how hard the work is and comes from "
            "the rule that applies to you."
        ),
        "formulas_latex": [
            r"WBGT_i = 0.7 \, t_{nw} + 0.3 \, t_g \quad \text{(no sun)}",
            r"WBGT_i = 0.7 \, t_{nw} + 0.2 \, t_g + 0.1 \, t_a \quad \text{(sun)}",
            r"WBGT = \frac{\sum w_i \, WBGT_i}{\sum w_i}",
            r"\Delta t_l = t_{lim} - WBGT",
        ],
    },
    "mechanical/N-1111": {
        "group": "thermal-comfort",
        "slug": "n-1111-heat-index",
        "featured_case": "N-1111-V1",
        "guidance": (
            "Use this to say how hot a humid day feels to people in the shade, for warnings and events. "
            "It is not made for work or sport: there use mechanical/N-1110."
        ),
        "formulas_latex": [
            r"F = 1.8 \, t_a + 32, \quad R = 100 \, RH",
            r"HI = 1.1 F - 10.3 + 0.047 R \quad \text{(when this is below 79)}",
            r"\begin{gathered} HI = -42.379 + 2.04901523 F + 10.14333127 R - 0.22475541 F R \\ {} - 6.83783 \cdot 10^{-3} F^2 - 5.481717 \cdot 10^{-2} R^2 + 1.22874 \cdot 10^{-3} F^2 R \\ {} + 8.5282 \cdot 10^{-4} F R^2 - 1.99 \cdot 10^{-6} F^2 R^2 \end{gathered}",
            r"HI - \frac{13 - R}{4} \sqrt{\frac{17 - |F - 95|}{17}} \quad (R \le 13, \ 80 \le F \le 112)",
            r"HI + 0.02 (R - 85)(87 - F) \quad (R > 85, \ 80 \le F \le 87)",
            r"t_{HI} = \frac{HI - 32}{1.8}",
        ],
    },
    "mechanical/N-1201": {
        "group": "ventilation",
        "slug": "n-1201-fresh-air",
        "featured_case": "N-1201-V1",
        "guidance": (
            "Use this for the fresh air of each room before the air conditioning is sized. For rooms with "
            "many persons take the flow per person from the table of the code for their density. Add "
            "exhaust from toilets and hoods, since that air has to come from somewhere."
        ),
        "formulas_latex": [
            r"F_p = \frac{A_f}{n_p}",
            r"\begin{gathered} n_b = 0.70 \ (F_p \le 10 \ \text{m}^2), \ 0.60 \ (\le 20 \ \text{m}^2) \\ n_b = 0.50 \ (\le 50 \ \text{m}^2), \ 0.45 \ (> 50 \ \text{m}^2) \end{gathered}",
            r"L_h = \max (n_p v_p, \ n_b V_r)",
            r"L_m = L_e + L_z",
            r"L_f = \max (L_h, \ L_m, \ L_d)",
            r"n_f = \frac{L_f}{V_r}, \quad v_f = \frac{L_f}{n_p}",
        ],
    },
    "mechanical/N-1203": {
        "group": "ventilation",
        "slug": "n-1203-carbon-dioxide",
        "featured_case": "N-1203-V1",
        "guidance": (
            "Use this for classrooms, meeting rooms and offices, to choose the flow of fresh air or to "
            "see how soon the windows must be opened. Take the carbon dioxide per person from the "
            "standard that sets your limit."
        ),
        "formulas_latex": [
            r"G = n_p g_c",
            r"L_n = \frac{G}{c_l - c_o}, \quad v_n = \frac{L_n}{n_p}",
            r"c_e = c_o + \frac{G}{L_f}",
            r"t_c = \frac{V_r}{L_f}",
            r"c_t = c_e + (c_s - c_e) \, e^{-t_d / t_c}",
            r"c_t = c_s + \frac{G \, t_d}{V_r} \ (L_f = 0)",
            r"t_l = t_c \ln \frac{c_e - c_s}{c_e - c_l}",
        ],
    },
    "mechanical/N-1204": {
        "group": "ventilation",
        "slug": "n-1204-room-pollutant",
        "featured_case": "N-1204-V1",
        "guidance": (
            "Use this for fine dust or a gas such as formaldehyde in a room, to compare filters, fresh "
            "air and an air cleaner. The last output tells how much clean air an air cleaner must still "
            "deliver."
        ),
        "formulas_latex": [
            r"P_{eo} = (1 - \eta_o)(1 - \eta_s), \quad P_{er} = (1 - \eta_r)(1 - \eta_s)",
            r"S = \frac{G}{V_r} + a_l P_l C_o + a_o P_{eo} C_o",
            r"k = a_l + a_o + a_r (1 - P_{er}) + \frac{Q_c}{V_r}",
            r"C_e = \frac{S}{k}",
            r"C_t = C_e + (C_s - C_e) \, e^{-k t_d}",
            r"t_l = \frac{1}{k} \ln \frac{C_s - C_e}{C_l - C_e}",
            r"Q_x = V_r \left( \frac{S}{C_l} - k \right)",
        ],
    },
    "mechanical/N-1205": {
        "group": "ventilation",
        "slug": "n-1205-tracer-gas-decay",
        "featured_case": "N-1205-V1",
        "guidance": (
            "Use this for readings of a tracer gas or of carbon dioxide after the source has stopped. For "
            "the fresh air a room needs use mechanical/N-1206."
        ),
        "formulas_latex": [
            r"y_j = \ln (c_j - c_b)",
            r"n_a = - \frac{\sum (\tau_j - \tau_m)(y_j - y_m)}{\sum (\tau_j - \tau_m)^2}",
            r"c_0 = \exp (y_m + n_a \tau_m)",
            r"R_2 = 1 - \frac{\sum [y_j - y_m + n_a (\tau_j - \tau_m)]^2}{\sum (y_j - y_m)^2}",
            r"s_n = \left\{ \frac{\sum [y_j - y_m + n_a (\tau_j - \tau_m)]^2}{(J - 2) \sum (\tau_j - \tau_m)^2} \right\}^{0.5}",
            r"V_o = n_a V_r",
            r"\tau_c = \frac{1}{n_a}",
            r"\tau_x = - \frac{\ln (1 - \eta_x)}{n_a}",
        ],
    },
    "mechanical/N-1206": {
        "group": "ventilation",
        "slug": "n-1206-fresh-air-efficiency",
        "featured_case": "N-1206-V1",
        "guidance": (
            "Use this for an office or another room where the materials give off pollutants too. For a "
            "dwelling use mechanical/N-1210."
        ),
        "formulas_latex": [
            r"Q_p = n_p v_p",
            r"q_a = 0, \ 2.16 \ \text{or} \ 3.24 \ \text{m}^3/(\text{h} \cdot \text{m}^2) \ \text{for grade 1, 2 or 3}",
            r"Q_a = q_a A_f",
            r"Q_b = Q_p + Q_a",
            r"M = M_g, \ \text{or table D.0.1}",
            r"Q_f = \frac{Q_b}{M}",
            r"v_f = \frac{Q_f}{n_p}",
        ],
    },
    "mechanical/N-1207": {
        "group": "ventilation",
        "slug": "n-1207-pm25-source",
        "featured_case": "N-1207-V1",
        "guidance": (
            "Use this for the dust the people in a room give off. For the dust that comes in with the "
            "outdoor air use mechanical/N-1205."
        ),
        "formulas_latex": [
            r"G_{pm} = \sum G_{pm,i}",
            r"G_{pmp} = n \, G_p \quad (d > 0.4 \ \mathrm{m^{-2}}, \ \text{or } v_p < 6.25 \ \mathrm{m^3})",
            r"d = \frac{n}{A}, \quad v_p = \frac{A H}{n}",
        ],
    },
    "mechanical/N-1208": {
        "group": "ventilation",
        "slug": "n-1208-emission-rate",
        "featured_case": "N-1208-V1",
        "guidance": (
            "Use this for the rate a material gives off a pollutant. For what the room then settles at "
            "use mechanical/N-1204."
        ),
        "formulas_latex": [
            r"G_{cp,j} = \sum E_{cp,i,j} L_{cp,i,j}",
            r"k_t = \exp \left[ -R \left( \frac{1}{T_r} - \frac{1}{T_m} \right) \right]",
            r"k_{rh} = 1 + B (RH_r - RH_m)",
            r"k_s = k_t \, k_{rh}",
            r"E_\tau = E_{\tau 0} \, e^{-\kappa \tau}",
        ],
    },
    "mechanical/N-1209": {
        "group": "ventilation",
        "slug": "n-1209-clean-air-position",
        "featured_case": "N-1209-V1",
        "guidance": (
            "Use this to size a particle filter or an air cleaner by the position it sits in. For the "
            "class of a clean room use mechanical/N-3301."
        ),
        "formulas_latex": [
            r"C_e = \frac{G/V_r + a_l P_l C_o + a_o C_o}{a_l + a_o}",
            r"E_x = G + V_r (a_l P_l + a_o) C_o - V_r (a_l + a_o) C",
            r"L_r = \frac{E_x}{C}, \quad \eta_r = \frac{L_r}{a_r V_r}",
            r"L_o = \frac{E_x}{C_o}, \quad \eta_o = \frac{L_o}{a_o V_r}",
            r"L_s = \frac{E_x (a_r + a_o)}{a_r C + a_o C_o}, \quad \eta_s = \frac{L_s}{(a_r + a_o) V_r}",
        ],
    },
    "mechanical/N-1210": {
        "group": "ventilation",
        "slug": "n-1210-dwelling-fresh-air",
        "featured_case": "N-1210-V1",
        "guidance": ("Use this for a dwelling. For an office, where the materials count too, use mechanical/N-1206."),
        "formulas_latex": [
            r"F_p = \frac{A_f}{n_p}",
            r"n = 0.70 \ (F_p \le 10 \ \text{m}^2), \ 0.60 \ (\le 20), \ 0.50 \ (\le 50), \ 0.45 \ (> 50) \ \text{h}^{-1}",
            r"Q_{min} = A_f h_r n",
            r"Q_{bi} = \max \left[ A_i h_r n, \ \frac{n_i g_c}{1000 (y_2 - y_0)} \right], \quad Q_{bm} = \max Q_{bi}",
            r"Q_w = A_w h_r n",
            r"Q_r = \sum Q_{bi} + Q_w",
            r"Q_o = \max (Q_{min}, \ Q_r)",
            r"E_p = 1 - \frac{C_{in}}{C_{out}}",
        ],
    },
    "mechanical/N-1211": {
        "group": "ventilation",
        "slug": "n-1211-airborne-infection-risk",
        "featured_case": "N-1211-V1",
        "guidance": (
            "Use this to judge a room or to find the clean air that holds the risk down. The clean air of "
            "a filter in a given position is in mechanical/N-1209."
        ),
        "formulas_latex": [
            r"Q_t = Q_v + Q_c",
            r"\mu_q = \frac{I_p q_g p_b t_d (1 - \eta_1)(1 - \eta_2)}{Q_t}",
            r"P_i = 1 - \exp (- \mu_q)",
            r"T_n = n_s P_i",
            r"Q_n = \frac{\mu_q Q_t}{- \ln (1 - P_a)}",
            r"Q_x = \max (Q_n - Q_t, \ 0)",
        ],
    },
    "mechanical/N-1212": {
        "group": "ventilation",
        "slug": "n-1212-purge-time",
        "featured_case": "N-1212-V1",
        "guidance": (
            "Use this for the time a room needs to clear itself. For the level it settles at while "
            "something keeps making the pollutant use mechanical/N-1204."
        ),
        "formulas_latex": [
            r"\lambda = \frac{n}{k} + \kappa",
            r"C(\tau) = C_s + (C_0 - C_s) \, e^{-\lambda \tau}",
            r"\tau = -\frac{\ln (1 - x)}{\lambda}",
            r"\tau_e = \frac{1}{\lambda}",
        ],
    },
    "mechanical/N-1214": {
        "group": "ventilation",
        "slug": "n-1214-ventilation-superposition",
        "featured_case": "N-1214-V1",
        "guidance": (
            "Use this to add a fan's flow to the infiltration of a house. For the infiltration itself use "
            "mechanical/N-3403."
        ),
        "formulas_latex": [
            r"N_t = N_b + \sqrt{N_u^2 + N_i^2}",
            r"N_e = N_b + \sqrt{N_u^2 + \varepsilon_I^2 N_i^2}",
            r"N_m = N_b + N_u",
            r"Q = N V",
        ],
    },
    "mechanical/N-2001": {
        "group": "building-loads",
        "slug": "n-2001-room-heating-load",
        "featured_case": "N-2001-V1",
        "guidance": (
            "Use this to size radiators or floor heating room by room. Enter each part with its U value, "
            "the factor for the space behind it and the sum of its additions. Add the cold air from "
            "mechanical/N-2003."
        ),
        "formulas_latex": [
            r"Q_b = \sum \alpha K F (t_n - t_{wn})",
            r"Q_x = \sum \alpha K F (t_n - t_{wn})(1 + x_a)",
            r"\begin{gathered} x_h = \min (0.02 (H_r - 4), \ 0.15) \ \text{(radiators)} \\ x_h = \min (0.01 (H_r - 4), \ 0.08) \ \text{(floor heating)} \end{gathered}",
            r"Q_e = Q_x (1 + x_h)(1 + x_j)",
            r"x_j = 0, \ 0.2 \ \text{or} \ 0.3",
            r"Q_r = Q_e + Q_a - Q_g, \quad q_f = \frac{Q_r}{A_f}",
        ],
    },
    "mechanical/N-2003": {
        "group": "building-loads",
        "slug": "n-2003-cold-air-through-gaps",
        "featured_case": "N-2003-V1",
        "guidance": (
            "Use this for each direction and storey of a building with windows that can be opened. In "
            "tall buildings the low storeys take in most cold air. Take the direction factor from annex G "
            "of the code."
        ),
        "formulas_latex": [
            r"L_0 = \alpha_1 \left( \frac{\rho_w v_0^2}{2} \right)^b",
            r"C_h = 0.3 \, h^{0.4}",
            r"C = 70 \, \frac{H_b / 2 - h}{\Delta C_f v_0^2 h^{0.4}} \cdot \frac{t_s - t_{wn}}{273 + t_s}",
            r"m = C_r \Delta C_f \left( n_f^{1/b} + C \right) C_h \ge 0",
            r"L = L_0 l_1 m^b",
            r"Q_a = 0.28 \cdot 1.01 \, \rho_w L (t_n - t_{wn})",
        ],
    },
    "mechanical/N-2004": {
        "group": "building-loads",
        "slug": "n-2004-infiltration-air-changes",
        "featured_case": "N-2004-V1",
        "guidance": (
            "Use this for the gaps of an ordinary heated building. For the air that comes in through open "
            "doors use mechanical/N-2003."
        ),
        "formulas_latex": [
            r"L = k V",
            r"Q = 0.28 c_p \rho_{wn} L (t_n - t_{wn})",
            r"Q_p = p \, Q_w",
            r"\rho_{wn} = \frac{353}{273.15 + t_{wn}}",
        ],
    },
    "mechanical/N-2007": {
        "group": "building-loads",
        "slug": "n-2007-dwelling-interheat",
        "featured_case": "N-2007-V1",
        "guidance": (
            "Use this for a room of a dwelling that is metered on its own. For the load of the room "
            "itself use mechanical/N-2001."
        ),
        "formulas_latex": [
            r"Q = \alpha \, Q_j + q_h M",
            r"Q_s = 1.1 \, Q_j \quad \text{(risers and whole building)}",
        ],
    },
    "mechanical/N-2008": {
        "group": "building-loads",
        "slug": "n-2008-local-radiant-load",
        "featured_case": "N-2008-V1",
        "guidance": (
            "Use this when the floor heats only part of a room. For a floor that heats the whole room use "
            "mechanical/N-2001."
        ),
        "formulas_latex": [
            r"K = \frac{A_h}{A_r}",
            r"k: 1 \ (K \ge 0.75), \ 0.72 \ (0.55), \ 0.54 \ (0.40), \ 0.38 \ (0.25), \ 0.30 \ (K \le 0.20)",
            r"\beta_h = \min \left( 0.01 \, \frac{H - 4 \ \text{m}}{\text{m}}, \ 0.08 \right), \quad H > 4 \ \text{m}",
            r"Q = k \, Q_q (1 + \beta_h)",
            r"t_r = t_c - 2 \ \text{K}",
        ],
    },
    "mechanical/N-2009": {
        "group": "building-loads",
        "slug": "n-2009-ground-floor-loss",
        "featured_case": "N-2009-V1",
        "guidance": (
            "Use this for a floor laid on the ground. For an insulated floor work the layers out with "
            "mechanical/H-3101."
        ),
        "formulas_latex": [
            r"Q_2 = F_d \, K_{pj,d} (t_n - t_w)",
            r"\beta_h = \min \left( 0.02 \, \frac{h - 4 \ \text{m}}{\text{m}}, \ 0.15 \right), \quad h > 4 \ \text{m}",
        ],
    },
    "mechanical/N-2011": {
        "group": "building-loads",
        "slug": "n-2011-heating-load-steady-state",
        "featured_case": "N-2011-V1",
        "guidance": (
            "Use this for the American steady state way of adding up a heating load. For the Chinese way "
            "with its additions use mechanical/N-2001."
        ),
        "formulas_latex": [
            r"Q_f = \sum U A f (t_i - t_o)",
            r"V_i = ACH \cdot V",
            r"Q_{s,inf} = \frac{\rho V_i}{3600} c_p (t_i - t_o) \cdot 1000",
            r"Q_{l,inf} = \frac{\rho V_i}{3600} h_{fg} (W_i - W_o) \cdot 1000",
            r"Q = Q_f + Q_{s,inf} + Q_{l,inf} + Q_{s,vent} + Q_{l,vent}",
            r"Q_d = k \, Q",
        ],
    },
    "mechanical/N-2012": {
        "group": "building-loads",
        "slug": "n-2012-minimum-thermal-resistance",
        "featured_case": "N-2012-V1",
        "guidance": (
            "Use this for the floor the standard sets against condensation. For the heat loss itself use "
            "mechanical/N-2001."
        ),
        "formulas_latex": [
            r"R_{o,min} = \frac{k \alpha (t_n - t_e)}{\Delta t_y \alpha_n}",
            r"R_{o,min} = \frac{k \alpha (t_n - t_e) R_n}{\Delta t_y}, \quad R_n = \frac{1}{\alpha_n}",
            r"K_{max} = \frac{1}{R_{o,min}}",
            r"t_i = t_n - \frac{(t_n - t_e) \alpha R_n}{R_o}",
        ],
    },
    "mechanical/N-2013": {
        "group": "building-loads",
        "slug": "n-2013-preheat-load",
        "featured_case": "N-2013-V1",
        "guidance": (
            "Use this for the warm up of a building after a setback. For the steady load use mechanical/N-2001."
        ),
        "formulas_latex": [
            r"t(\tau) = t_w + \frac{Q_p}{UA} + \left( t_b - t_w - \frac{Q_p}{UA} \right) e^{-\tau/T}",
            r"T = \frac{C}{UA}",
            r"\tau = T \ln \frac{Q_p/UA + t_w - t_b}{Q_p/UA + t_w - t_n}",
            r"Q_p = UA \, \frac{\theta_n - \theta_b e^{-\tau/T}}{1 - e^{-\tau/T}}, \quad \theta = t - t_w",
        ],
    },
    "mechanical/N-2014": {
        "group": "building-loads",
        "slug": "n-2014-workshop-heat-balance",
        "featured_case": "N-2014-V1",
        "guidance": (
            "Use this for a workshop where fans take air out. For the air that leaks through gaps alone "
            "use mechanical/N-2003."
        ),
        "formulas_latex": [
            r"L_j = \max(L_p - L_s, \ 0)",
            r"Q_j = \frac{\rho c_p L_j (t_n - t_w)}{3.6}",
            r"Q_s = \frac{\rho c_p L_s (t_s - t_w)}{3.6}",
            r"Q_c = \frac{\rho c_p L_s (t_n - t_s)}{3.6}",
            r"Q_n = Q_w + Q_j + Q_c - Q_i",
            r"Q = Q_n + Q_s",
        ],
    },
    "mechanical/N-2101": {
        "group": "building-loads",
        "slug": "n-2101-envelope-cooling-load",
        "featured_case": "N-2101-V1",
        "guidance": (
            "Use this for the hand calculation of the code, hour by hour. Repeat it for the hours of the "
            "day and add the results with mechanical/N-2109. The mean shading shows how much sun your "
            "blinds and glass let in."
        ),
        "formulas_latex": [
            r"Q_t = \sum K F (t_{wl} - t_n)",
            r"Q_s = \sum C_{cl} C_w C_n C_s D_j F_c",
            r"Q_c = Q_t + Q_s, \quad x_s = \frac{Q_s}{Q_c}",
            r"C_z = \frac{\sum C_w C_n C_s D_j F_c}{\sum D_j F_c}",
            r"q_f = \frac{Q_c}{A_f}",
        ],
    },
    "mechanical/N-2104": {
        "group": "building-loads",
        "slug": "n-2104-internal-gains",
        "featured_case": "N-2104-V1",
        "guidance": (
            "Use this for offices, shops, classrooms and kitchens. Enter only what is on at the same "
            "time. The moisture decides how cold the coil has to be."
        ),
        "formulas_latex": [
            r"Q_p = C_p \varphi n_p q_s",
            r"Q_z = C_l C_{zm} P_l",
            r"Q_m = \sum C_m C_{sb} P_m",
            r"Q_s = Q_p + Q_z + Q_m",
            r"Q_l = \varphi n_p q_l + \sum q_m + \frac{r G_o}{3.6}",
            r"G_w = \frac{3.6 \, Q_l}{r}, \quad r = 2501 \ \text{kJ/kg}",
            r"Q_c = Q_s + Q_l, \quad x_s = \frac{Q_s}{Q_c}, \quad q_f = \frac{Q_c}{A_f}",
        ],
    },
    "mechanical/N-2106": {
        "group": "building-loads",
        "slug": "n-2106-steady-cooling-load",
        "featured_case": "N-2106-V1",
        "guidance": (
            "Use this for heavy walls and for rooms beside kitchens, stores or corridors without cooling. "
            "The difference for the room next door is in the explanation of the code or follows from its "
            "own heat."
        ),
        "formulas_latex": [
            r"t_{zp} = t_{wp} + \frac{\rho_s J_p}{\alpha_w}",
            r"Q_o = \sum K F (t_{zp} - t_n)",
            r"Q_i = \sum K F (t_{wp} + \Delta t_{ls} - t_n)",
            r"Q_c = Q_o + Q_i",
        ],
    },
    "mechanical/N-2109": {
        "group": "building-loads",
        "slug": "n-2109-cooling-load-summary",
        "featured_case": "N-2109-V1",
        "guidance": (
            "Use this after the hourly loads of all rooms are known. The air system and the chiller are "
            "sized by the largest sum at one hour, not by the sum of the peaks, as long as each room has "
            "its own control."
        ),
        "formulas_latex": [
            r"Q_m = \max_\tau \sum_i Q_j",
            r"Q_p = \sum_i \max_\tau Q_j",
            r"x_m = \frac{Q_m}{Q_p}",
            r"Q_z = Q_m \ \text{(automatic)}, \ Q_p \ \text{(none)}",
            r"Q_0 = k_s Q_z + Q_f + Q_h + Q_x",
            r"q_f = \frac{1000 \, Q_0}{A_f}",
        ],
    },
    "mechanical/N-2110": {
        "group": "building-loads",
        "slug": "n-2110-fresh-air-load",
        "featured_case": "N-2110-V1",
        "guidance": (
            "Use this to see what fresh air costs in summer and winter, and what heat recovery would "
            "save. For the whole coil with return air use mechanical/N-5004."
        ),
        "formulas_latex": [
            r"m_a = \frac{\rho_a L_f}{3600}",
            r"Q_u = m_a (h_o - h_i)",
            r"Q_s = (1 - \eta_t) \, m_a (1.006 + 1.86 \, W_o)(t_o - t_i)",
            r"Q_l = (1 - \eta_w) \, m_a (W_o - W_i)(2501 + 1.86 \, t_i)",
            r"Q_f = Q_s + Q_l",
            r"G_w = 3600 \, (1 - \eta_w) \, m_a (W_o - W_i)",
        ],
    },
    "mechanical/N-2111": {
        "group": "building-loads",
        "slug": "n-2111-temperature-rise-load",
        "featured_case": "N-2111-V1",
        "guidance": (
            "Use this for what the transport adds to the load of the chiller. For the gain of a duct "
            "through a warm space use mechanical/H-3108."
        ),
        "formulas_latex": [
            r"\Delta t_f = \frac{0.0008 \, H \, \eta}{\eta_1 \eta_2}",
            r"\eta = 1 \ \text{(motor in the air)}, \quad \eta = \eta_2 \ \text{(outside)}",
            r"Q_f = \frac{\rho c_p L \, \Delta t_f}{3600}",
            r"\Delta t_p = \frac{g H_p}{c_w \eta_p}",
            r"Q_p = \frac{\rho_w c_w G \, \Delta t_p}{3600}",
            r"\beta_l = 0.10 \ (l > 20 \ \text{m}), \ 0.05 \ (10 \ \text{to} \ 20 \ \text{m}), \ 0",
            r"Q = Q_0 + Q_f + Q_p + Q_l",
        ],
    },
    "mechanical/N-2113": {
        "group": "building-loads",
        "slug": "n-2113-industrial-sol-air-load",
        "featured_case": "N-2113-V1",
        "guidance": (
            "Use this for the envelope of an industrial building hour by hour. For the solar gain of its "
            "glass use mechanical/N-2110."
        ),
        "formulas_latex": [
            r"t_{zs} = t_{sh} + \frac{\rho J}{\alpha_w}",
            r"t_{zp} = t_{wp} + \frac{\rho J_p}{\alpha_w}",
            r"t_{1s} = t_{wp} + \Delta t_{1s}",
            r"CL = K F (t_o - t_n)",
        ],
    },
    "mechanical/N-2114": {
        "group": "building-loads",
        "slug": "n-2114-rule-of-thumb-load",
        "featured_case": "N-2114-V1",
        "guidance": (
            "Use this for a first estimate before the building is drawn. For a load you can design on use "
            "mechanical/N-2101."
        ),
        "formulas_latex": [
            r"Q = \left( \frac{\mathrm{TR}}{1000 \ \mathrm{ft^2}} \right) \frac{A}{1000 \ \mathrm{ft^2}} \cdot 3.5169 \ \frac{\mathrm{kW}}{\mathrm{TR}}",
            r"\text{offices: } 3.5, \ 4.5, \ 5.0 \ \mathrm{TR} \ \text{at } 25, \ 50, \ 75 \ \% \ \text{glass}",
            r"\text{hotels: } 0.6 \ \mathrm{TR} \ \text{a single}, \ 1.0 \ \text{a double}; \ \text{theatres } 0.07 \ \mathrm{TR} \ \text{a seat}",
        ],
    },
    "mechanical/N-2116": {
        "group": "building-loads",
        "slug": "n-2116-data-room-load",
        "featured_case": "N-2116-V1",
        "guidance": (
            "Use this for a server room or a data hall. For the air a room needs in general use mechanical/N-5010."
        ),
        "formulas_latex": [
            r"Q_e = P_{it} \left( \frac{1}{\eta_e} - 1 \right)",
            r"Q = P_{it} + Q_e + P_l + \frac{N q_p}{1000} + P_{env}",
            r"\Delta t = t_r - t_s, \quad V = \frac{3600 \, Q}{\rho c_p \Delta t}",
            r"Q_d = k \, Q, \quad q_A = \frac{1000 \, Q}{A}",
        ],
    },
    "mechanical/N-2201": {
        "group": "building-loads",
        "slug": "n-2201-cltd-wall-roof",
        "featured_case": "N-2201-V1",
        "guidance": (
            "Use this with the CLTD tables of the ASHRAE handbooks. For the Chinese way use mechanical/N-2101."
        ),
        "formulas_latex": [
            r"Q = \sum U A \, (CLTD + \Delta CLTD)",
            r"U_m = \frac{\sum U A}{\sum A}, \quad CLTD_m = \frac{Q}{\sum U A}",
            r"q = \frac{Q}{\sum A}, \quad q_f = \frac{Q}{A_f}",
        ],
    },
    "mechanical/N-2202": {
        "group": "building-loads",
        "slug": "n-2202-glass-and-internal-gains",
        "featured_case": "N-2202-V1",
        "guidance": (
            "Use this for the sun through glass and for what is inside the room. For the conduction of "
            "the walls use mechanical/N-2201."
        ),
        "formulas_latex": [
            r"Q_g = \sum A \cdot SHGF \cdot SC \cdot CLF",
            r"Q_{ps} = N q_s CLF_p, \quad Q_{pl} = N q_l",
            r"Q_l = W_l F_u F_b CLF_l",
            r"Q_{as} = W_a F_a (1 - f_l) CLF_a, \quad Q_{al} = W_a F_a f_l",
            r"SHGF_c = I_t \left( \tau + \frac{\alpha U}{h_o} \right)",
            r"SHF = \frac{Q_s}{Q_s + Q_{lat}}",
        ],
    },
    "mechanical/N-2204": {
        "group": "building-loads",
        "slug": "n-2204-clear-sky-radiation",
        "featured_case": "N-2204-V1",
        "guidance": (
            "Use this where no measured radiation is at hand. For the position of the sun use "
            "mechanical/H-4301, and for the angles on a surface mechanical/H-4302."
        ),
        "formulas_latex": [
            r"m = \frac{1}{\sin \beta}",
            r"I_{DN} = A \exp \left( - \frac{B}{\sin \beta} \right)",
            r"I_D = I_{DN} \cos \theta",
            r"F_{WS} = \frac{1 + \cos \Sigma}{2}, \quad I_d = C \, I_{DN} F_{WS}",
            r"F_{WG} = \frac{1 - \cos \Sigma}{2}, \quad I_r = (I_{DN} + I_d) \rho_g F_{WG}",
            r"I_t = I_D + I_d + I_r",
        ],
    },
    "mechanical/N-2206": {
        "group": "building-loads",
        "slug": "n-2206-infiltration-load",
        "featured_case": "N-2206-V1",
        "guidance": (
            "Use this when the air tightness is known only by air changes, or from a test with a blower "
            "door. Enter the pressures with their signs: outdoors above indoors is positive."
        ),
        "formulas_latex": [
            r"L_i = n_a V_r",
            r"\Delta p = \Delta p_w + \Delta p_s + \Delta p_b",
            r"L_i = L_t \left( \frac{\Delta p}{p_t} \right)^{n_e}, \quad L_i = 0 \ (\Delta p \le 0)",
            r"m_a = \frac{\rho_o L_i}{3600}",
            r"Q_s = 1000 \, m_a (1.006 + 1.86 \, W_o)(t_o - t_i)",
            r"Q_l = 1000 \, m_a (W_o - W_i)(2501 + 1.86 \, t_i)",
            r"Q_i = Q_s + Q_l, \quad n_r = \frac{L_i}{V_r}",
        ],
    },
    "mechanical/N-2207": {
        "group": "building-loads",
        "slug": "n-2207-coil-load-bypass",
        "featured_case": "N-2207-V1",
        "guidance": (
            "Use this for the last step of a load calculation. The effective factor counts the outdoor "
            "air that slips through the coil as a load of the room. Use it to pick the dew point of the "
            "coil."
        ),
        "formulas_latex": [
            r"Q_{sf} = \frac{\rho L_f}{3600} (1.006 + 1.86 \, W_o)(t_o - t_i)",
            r"Q_{lf} = \frac{\rho L_f}{3600} \cdot 2501 \, (W_o - W_i)",
            r"Q_{se} = Q_{sr} + X Q_{sf}, \quad Q_{le} = Q_{lr} + X Q_{lf}",
            r"Q_{sc} = Q_{se} + (1 - X) Q_{sf} + Q_{sd}",
            r"Q_{lc} = Q_{le} + (1 - X) Q_{lf} + Q_{ld}",
            r"Q_c = Q_{sc} + Q_{lc}, \quad Q_0 = s_f Q_c",
            r"\begin{gathered} x_r = \frac{Q_{sr}}{Q_{sr} + Q_{lr}}, \quad x_e = \frac{Q_{se}}{Q_{se} + Q_{le}} \\ x_c = \frac{Q_{sc}}{Q_c} \end{gathered}",
        ],
    },
    "mechanical/N-2210": {
        "group": "building-loads",
        "slug": "n-2210-room-free-running",
        "featured_case": "N-2210-V1",
        "guidance": (
            "Use this for how fast a room cools down or warms up when the plant is off. For a wall on its "
            "own use mechanical/H-7405."
        ),
        "formulas_latex": [
            r"t_c = \frac{C}{3.6 \, UA}",
            r"t_\infty = t_o + \frac{Q}{UA}",
            r"t(\tau) = t_\infty + (t_0 - t_\infty) \exp \left( - \frac{\tau}{t_c} \right)",
            r"\tau_x = t_c \ln \frac{t_0 - t_\infty}{t_x - t_\infty}",
            r"t_{1/2} = t_c \ln 2",
        ],
    },
    "mechanical/N-2303": {
        "group": "building-loads",
        "slug": "n-2303-equivalent-full-load-hours",
        "featured_case": "N-2303-V1",
        "guidance": (
            "Use this for a quick estimate of the energy over a year. Where the part load matters use the "
            "bins of mechanical/N-8206."
        ),
        "formulas_latex": [
            r"h = \sum f_i h_i",
            r"E_d = Q_d h",
            r"E = \frac{E_d}{\eta}",
            r"E_a = P_a \sum h_i",
            r"E_t = E + E_a + P_s \cdot 8760 \ \text{h}",
            r"LF = \frac{h}{8760 \ \text{h}}",
        ],
    },
    "mechanical/N-2304": {
        "group": "building-loads",
        "slug": "n-2304-pool-hall-moisture",
        "featured_case": "N-2304-V1",
        "guidance": (
            "Use this for the moisture a pool hall gives off. For the heat its water loses use mechanical/N-2305."
        ),
        "formulas_latex": [
            r"W_1 = 0.001 \, n \, n_q \, g",
            r"W_2 = 0.0171 (t_g - t_q) F n_s",
            r"W_3 = 0.0075 (0.0178 + 0.0125 v_w)(P_b - P_q) A_s \frac{B}{B'}",
            r"W_4 = \frac{G_x (I_x \delta_x - I_{sn} \delta_n)}{1000}",
        ],
    },
    "mechanical/N-2305": {
        "group": "building-loads",
        "slug": "n-2305-pool-heating-load",
        "featured_case": "N-2305-V1",
        "guidance": (
            "Use this for the heat a pool needs. For the moisture its hall has to carry away use mechanical/N-2304."
        ),
        "formulas_latex": [
            r"m_s = \frac{\rho (0.0174 v_w + 0.0229)(P_b - P_q) A_s \frac{B}{B'}}{133.32}",
            r"Q_s = m_s \gamma",
            r"Q_t = k \, Q_s",
            r"Q_b = \frac{\rho V_b C (T_d - T_f)}{t_h}",
            r"Q = Q_s + Q_t + Q_b",
        ],
    },
    "mechanical/N-2306": {
        "group": "ventilation",
        "slug": "n-2306-kitchen-ventilation",
        "featured_case": "N-2306-V1",
        "guidance": (
            "Use this for a commercial kitchen. For the make-up air of a room in general use mechanical/N-3112."
        ),
        "formulas_latex": [
            r"Q = Q_1 + Q_2 + Q_3 + Q_4",
            r"L_b = \frac{3600 \, Q}{\rho c_p (t_p - t_s)}",
            r"L_h = 1000 \, P H",
            r"L_v = 3600 \, A_h v",
            r"L_n = n V",
            r"L = \max (L_b, L_c, L_n), \quad L_m = f L",
        ],
    },
    "mechanical/N-2307": {
        "group": "building-loads",
        "slug": "n-2307-nearly-zero-energy",
        "featured_case": "N-2307-V1",
        "guidance": (
            "Use this for the indicators of a nearly zero energy building. For the load of the building "
            "itself use mechanical/N-2101."
        ),
        "formulas_latex": [
            r"E_E = \frac{E_h f_h + E_c f_c + E_l f_e + E_w f_w + E_e f_e}{A}",
            r"E = E_E - \frac{E_r f_e + E_{rd} f_e}{A}",
            r"REP_p = \frac{EP_h + EP_c + EP_w + (E_r + E_{rd}) f_e}{Q_h + Q_c + Q_w + (E_l + E_e) f_e}",
            r"\eta_e = \frac{|E_E - E_R|}{E_R}, \quad \eta_p = \frac{|E - E_R|}{E_R}",
        ],
    },
    "mechanical/N-2308": {
        "group": "building-loads",
        "slug": "n-2308-greenhouse-load",
        "featured_case": "N-2308-V1",
        "guidance": (
            "Use this for a greenhouse, whose cover loses much more than a wall. For an ordinary building "
            "use mechanical/N-2001."
        ),
        "formulas_latex": [
            r"Q_c = U A_c (t_i - t_o), \quad Q_v = \frac{\rho c_p N V (t_i - t_o)}{3600}",
            r"Q_h = Q_c + Q_v",
            r"Q_s = I \tau (1 - s)(1 - \lambda) A_f",
            r"L = \frac{3600 Q_s}{\rho c_p \Delta t}",
        ],
    },
    "mechanical/N-3001": {
        "group": "ventilation",
        "slug": "n-3001-general-ventilation",
        "featured_case": "N-3001-V1",
        "guidance": (
            "Use this when heat, moisture or fumes cannot be caught where they arise. Mark vapours of "
            "solvents and irritant gases as adding up. Capture at the source comes first, since it needs "
            "much less air."
        ),
        "formulas_latex": [
            r"G_1 = \frac{3600 \, Q}{1.01 (t_p - t_j)}",
            r"G_2 = \frac{G_w}{W_p - W_j}",
            r"L_j = \frac{M_j}{c_y - c_i}",
            r"\begin{gathered} G_3 = \rho \max \left( \sum L_j \ (k_j = 1), \right. \\ \left. \max L_j \ (k_j = 0) \right) \end{gathered}",
            r"G_n = \max (G_1, \ G_2, \ G_3)",
            r"L_n = \frac{G_n}{\rho}, \quad n_a = \frac{L_n}{V_r}",
        ],
    },
    "mechanical/N-3003": {
        "group": "ventilation",
        "slug": "n-3003-workshop-air-balance",
        "featured_case": "N-3003-V1",
        "guidance": (
            "Use this for halls with strong exhaust in winter, where cold air is drawn in when the supply "
            "is too small. The heat for the supply air is often larger than that lost by the walls."
        ),
        "formulas_latex": [
            r"G_{zj} = \max (G_p - G_j, \ 0), \quad G_{zp} = \max (G_j - G_p, \ 0)",
            r"\begin{gathered} Q_h + c \, (G_p t_p + G_{zp} t_n) = Q_f \\ \qquad + c \, (G_j t_j + G_{zj} t_w) + c \, G_x (t_x - t_n) \end{gathered}",
            r"Q_j = c \, G_j (t_j - t_w)",
            r"Q_v = c \, (G_j + G_{zj})(t_n - t_w)",
            r"x_j = \frac{G_j}{G_p}, \quad c = 1.01 \ \text{kJ/(kg}\cdot\text{K)}",
        ],
    },
    "mechanical/N-3004": {
        "group": "ventilation",
        "slug": "n-3004-stack-ventilation",
        "featured_case": "N-3004-V1",
        "guidance": (
            "Use this for halls with heat sources, atria and stair towers with openings low and high. "
            "Enter the heat when the inside temperature is not known. More area at the top moves the "
            "neutral level up."
        ),
        "formulas_latex": [
            r"\Delta p_s = g H (\rho_w - \rho_n), \quad \rho = \frac{p}{287.05 \, T}",
            r"m_a = \sqrt{\frac{\Delta p_s}{\frac{1}{2 \rho_1 (C_d A_1)^2} + \frac{1}{2 \rho_2 (C_d A_2)^2}}}",
            r"p_1 = -\frac{m_a^2}{2 \rho_1 (C_d A_1)^2}, \quad p_2 = p_1 + \Delta p_s",
            r"h_n = -\frac{p_1 H}{\Delta p_s}",
            r"Q_a = 1.006 \, m_a (t_n - t_w)",
            r"L_w = \frac{3600 \, m_a}{\rho_w}, \quad n_a = \frac{L_w}{V_r}",
        ],
    },
    "mechanical/N-3005": {
        "group": "ventilation",
        "slug": "n-3005-wind-ventilation",
        "featured_case": "N-3005-V1",
        "guidance": (
            "Use this for a first estimate of cross ventilation through windows on two sides. The smaller "
            "opening governs. With pressure coefficients from a table, a test or a flow simulation choose "
            "the second method."
        ),
        "formulas_latex": [
            r"R_a = \sqrt{\frac{2}{1 + (A_s / A_g)^2}}, \quad A_s = \min (A_1, A_2), \ A_g = \max (A_1, A_2)",
            r"L_w = 3600 \, C R_a A_s V_w, \quad C = 0.55 \ \text{or} \ 0.30",
            r"\Delta p_w = (C_{p1} - C_{p2}) \frac{\rho V_w^2}{2}",
            r"L_w = 3600 \, C_d \frac{A_1 A_2}{\sqrt{A_1^2 + A_2^2}} \sqrt{\frac{2 \Delta p_w}{\rho}}",
            r"v_1 = \frac{L_w}{3600 \, A_1}, \quad n_a = \frac{L_w}{V_r}",
        ],
    },
    "mechanical/N-3006": {
        "group": "ventilation",
        "slug": "n-3006-wind-and-stack",
        "featured_case": "N-3006-V1",
        "guidance": (
            "Use this to see whether wind helps or hinders the roof vents of a hall. The wind speed of "
            "balance shows when fumes are pushed back. Try the coefficients for each direction of the "
            "wind."
        ),
        "formulas_latex": [
            r"\Delta p_s = g H (\rho_w - \rho_n)",
            r"\Delta p_w = (C_{p1} - C_{p2}) \frac{\rho_w V_w^2}{2}",
            r"\Delta p_t = \Delta p_s + \Delta p_w",
            r"m_a = \pm \sqrt{\frac{|\Delta p_t|}{\frac{1}{2 \rho_1 (C_d A_1)^2} + \frac{1}{2 \rho_2 (C_d A_2)^2}}}",
            r"V_b = \sqrt{\frac{2 \Delta p_s}{\rho_w (C_{p2} - C_{p1})}}",
            r"L_w = \frac{3600 \, m_a}{\rho_w}, \quad n_a = \frac{|L_w|}{V_r}",
        ],
    },
    "mechanical/N-3007": {
        "group": "ventilation",
        "slug": "n-3007-natural-ventilation-flow",
        "featured_case": "N-3007-V1",
        "guidance": (
            "Use this for the air a hot workshop moves by itself. For the effective heat coefficient use "
            "mechanical/N-3008."
        ),
        "formulas_latex": [
            r"G = \frac{Q}{\alpha c_p (t_p - t_{wf})}, \quad \alpha = 0.28",
            r"G = \frac{m Q}{\alpha c_p (t_n - t_{wf})}",
            r"F_j = \frac{G}{3600 \sqrt{2 g \rho_{wf} h_j (\rho_{wf} - \rho_{np}) / \xi_j}}",
            r"F_p = \frac{G}{3600 \sqrt{2 g \rho_p h_p (\rho_{wf} - \rho_{np}) / \xi_p}}",
        ],
    },
    "mechanical/N-3008": {
        "group": "ventilation",
        "slug": "n-3008-effective-heat-coefficient",
        "featured_case": "N-3008-V1",
        "guidance": (
            "Use this for the share of the heat that reaches the work place. For the air the shop moves "
            "use mechanical/N-3007."
        ),
        "formulas_latex": [
            r"m = m_1 m_2 m_3",
            r"t_p = t_n + \Delta t_H (H - 2)",
            r"t_p = t_{wf} + \frac{t_n - t_{wf}}{m}",
        ],
    },
    "mechanical/N-3010": {
        "group": "ventilation",
        "slug": "n-3010-industrial-ventilation-air",
        "featured_case": "N-3010-V1",
        "guidance": (
            "Use this for the air a workshop needs for its heat and its moisture. For the heat balance of "
            "a heated workshop use mechanical/N-2014."
        ),
        "formulas_latex": [
            r"Q_1 = \frac{3.462 \, K_s}{t}",
            r"\text{as printed in 4.3.1.3: } Q_{2p} = \frac{4800 \, K_l}{h}",
            r"m_w = \frac{K_l}{r}, \quad \Delta d = \frac{0.622 \, h}{p}",
            r"Q_2 = \frac{m_w}{\rho \, \Delta d}",
            r"Q = \max (Q_1, \ Q_2)",
        ],
    },
    "mechanical/N-3011": {
        "group": "thermal-comfort",
        "slug": "n-3011-ceiling-fan",
        "featured_case": "N-3011-V1",
        "guidance": (
            "Use this for a fan that keeps people comfortable. For the comfort it buys use mechanical/N-1101."
        ),
        "formulas_latex": [
            r"\text{table 40.1: } 42 \ \text{in for } 150 \ \mathrm{ft^2}, \ 48 \ \text{for } 225, \ 52 \ \text{for } 375",
            r"W_f = \frac{Q_f \, \Delta P_f}{\eta_f}",
            r"\Delta t = t_1 - t_0",
        ],
    },
    "mechanical/N-3012": {
        "group": "ventilation",
        "slug": "n-3012-night-cooling",
        "featured_case": "N-3012-V1",
        "guidance": (
            "Use this for the cool a night of ventilation puts into the structure. For the load the next "
            "day use mechanical/N-2101."
        ),
        "formulas_latex": [
            r"C_L = \frac{\rho c_p L}{3600}, \quad C = c_A A",
            r"\tau = \frac{C}{3600 C_L}",
            r"t_e = t_n + (t_0 - t_n) e^{-\theta / \tau}",
            r"Q_s = \frac{C (t_0 - t_e)}{3600}",
        ],
    },
    "mechanical/N-3104": {
        "group": "ventilation",
        "slug": "n-3104-receiving-hood-flow",
        "featured_case": "N-3104-V1",
        "guidance": (
            "Use this for a hood that receives a rising stream. For a hood that has to capture a source "
            "use mechanical/N-3103."
        ),
        "formulas_latex": [
            r"L = L_z + v F",
            r"F = F_h - F_z",
        ],
    },
    "mechanical/N-3106": {
        "group": "ventilation",
        "slug": "n-3106-spray-booth-exhaust",
        "featured_case": "N-3106-V1",
        "guidance": (
            "Use this for a spray booth after the American rule. For a general dilution job use mechanical/N-3105."
        ),
        "formulas_latex": [
            r"R = \frac{4 (100 - 100 L) V_r}{100 L}",
            r"L_d = R V_l",
            r"L_f = 3600 v_t A",
            r"L_g = \max (L_d, \ L_f)",
        ],
    },
    "mechanical/N-3109": {
        "group": "ventilation",
        "slug": "n-3109-solvent-dilution",
        "featured_case": "N-3109-V1",
        "guidance": (
            "Use this for the air that dilutes a solvent to its limit. For a hood that catches it at the "
            "source use mechanical/N-3101."
        ),
        "formulas_latex": [
            r"q = \frac{24 \times 10^6 \, k}{M \cdot TLV}",
            r"Q = q \, G",
            r"C = \frac{24 \times 10^6 \, G}{M \, Q}",
        ],
    },
    "mechanical/N-3110": {
        "group": "ventilation",
        "slug": "n-3110-explosion-dilution",
        "featured_case": "N-3110-V1",
        "guidance": (
            "Use this for a room where a flammable gas or vapour can leak in. For a battery room use mechanical/N-3207."
        ),
        "formulas_latex": [
            r"V_g = \frac{m_g R T}{M p}",
            r"c_a = k \cdot LEL",
            r"L_0 = V_g \frac{1 - c_a}{c_a}",
            r"L = K L_0",
            r"\tau = \frac{c_a V}{V_g}, \quad \tau_L = \frac{LEL \cdot V}{V_g}",
        ],
    },
    "mechanical/N-3111": {
        "group": "ventilation",
        "slug": "n-3111-air-shower-outlet",
        "featured_case": "N-3111-V1",
        "guidance": ("Use this for an air shower blown at a work place. For the whole shop use mechanical/N-3007."),
        "formulas_latex": [
            r"d_s = 6.8 (a s + 0.145 d_0)",
            r"d_s = 6.8 (a s + 0.164 \sqrt{AB})",
            r"v_0 = \frac{v_g}{b} \left( \frac{a s}{d_0} + 0.145 \right)",
            r"t_0 = t_n - \frac{t_n - t_g}{c} \left( \frac{a s}{d_0} + 0.145 \right)",
            r"L = 3600 F_0 v_0",
        ],
    },
    "mechanical/N-3112": {
        "group": "ventilation",
        "slug": "n-3112-exhaust-makeup-pressure",
        "featured_case": "N-3112-V1",
        "guidance": ("Use this for the pressure a room settles at. For several rooms at once use mechanical/N-3406."),
        "formulas_latex": [
            r"\Delta L = L_p - L_s",
            r"v_L = \frac{\Delta L}{3600 \, C_d A_L}",
            r"\Delta P = -\frac{\rho \, v_L^2}{2}",
            r"n = \frac{L_p}{V}",
        ],
    },
    "mechanical/N-3113": {
        "group": "ventilation",
        "slug": "n-3113-emergency-ventilation",
        "featured_case": "N-3113-V1",
        "guidance": (
            "Use this for rooms where toxic or explosive gas can escape suddenly. For chillers use "
            "mechanical/N-3201. Work out the release for the largest credible leak; the 12 air changes "
            "are only the least."
        ),
        "formulas_latex": [
            r"V_c = A_f \min (H_r, \ 6 \ \text{m}) \ \text{(industrial)}, \quad V_c = A_f H_r \ \text{(civil)}",
            r"L_{12} = 12 \, V_c",
            r"L_g = \frac{1000 \, M}{c_y - c_i}",
            r"L_s = \max (L_{12}, \ L_g)",
            r"L_x = \max (L_s - L_a, \ 0), \quad n_a = \frac{L_s}{V_c}",
        ],
    },
    "mechanical/N-3201": {
        "group": "ventilation",
        "slug": "n-3201-refrigeration-plant-room",
        "featured_case": "N-3201-V1",
        "guidance": (
            "Use this for the machine room of chillers. Enter the charge of the largest single system, "
            "not of all machines. For other gases use mechanical/N-3113."
        ),
        "formulas_latex": [
            r"L_q = \frac{3600 \, Q}{1.01 \, \rho \, \Delta t}",
            r"L_d = \max (9 A_f, \ L_q), \quad L_d = n_d V_r \ \text{without} \ Q",
            r"L_d \ge 3 V_r \ \text{(ammonia, oil)}, \quad L_d \ge 6 V_r \ \text{(gas)}",
            r"L_g = 247.8 \sqrt{G}, \quad F_o = 0.138 \sqrt{G}",
            r"L_m = 12 V_r \ \text{(fluorocarbon, gas)}, \quad L_m = 6 V_r \ \text{(oil)}",
            r"L_m = \max (183 A_f, \ 34\,000 \ \text{m}^3\text{/h}) \ \text{(ammonia)}",
            r"L_s = \max (L_m, \ L_g), \quad n_s = \frac{L_s}{V_r}",
            r"L_z = L_d + L_c, \quad V_r = A_f H_r",
        ],
    },
    "mechanical/N-3202": {
        "group": "ventilation",
        "slug": "n-3202-equipment-room",
        "featured_case": "N-3202-V1",
        "guidance": (
            "Use this for transformer rooms, pump rooms, heat stations and generator rooms. For "
            "compressors see mechanical/Q-8207, for a cabinet mechanical/H-9106."
        ),
        "formulas_latex": [
            r"L_q = \frac{3600 \, Q}{1.01 \, \rho \, (t_p - t_j)}",
            r"L_n = n_a V_r",
            r"L_p = \max (L_q, \ L_n)",
            r"L_c = 7 P_e + L_o",
            r"L_j = L_p + L_c",
            r"F_o = \frac{L_j}{3600 \, v_o}, \quad n_p = \frac{L_p}{V_r}",
        ],
    },
    "mechanical/N-3203": {
        "group": "ventilation",
        "slug": "n-3203-garage-ventilation",
        "featured_case": "N-3203-V1",
        "guidance": (
            "Use this for closed garages. Enter the data of the cars to check the carbon monoxide, since "
            "the air changes alone do not know how many engines run. For jet fans see mechanical/Q-6206."
        ),
        "formulas_latex": [
            r"V_c = A_f \min (H_r, \ 3 \ \text{m})",
            r"L_r = n V_c, \quad n = 6, \ 5, \ 4 \ \text{(single)}",
            r"L_r = q \, n_k, \quad q = 500, \ 400, \ 300 \ \text{(stacked)}",
            r"G_c = n_k k_u t_r m_g y_g",
            r"L_g = \frac{G_c}{y_a - y_o}",
            r"L_p = \max (L_r, \ L_g), \quad L_j = x_s L_p",
            r"n_a = \frac{L_p}{V_c}, \quad L_k = \frac{L_p}{n_k}",
        ],
    },
    "mechanical/N-3204": {
        "group": "ventilation",
        "slug": "n-3204-kitchen-ventilation",
        "featured_case": "N-3204-V1",
        "guidance": (
            "Use this for restaurant and canteen kitchens. A hood close to the stove with few open sides "
            "needs least air. Check that the air drawn from the dining room stays slow."
        ),
        "formulas_latex": [
            r"\begin{gathered} P_h = 2 (l_h + b_h) \ \text{(free)} \\ P_h = l_h + 2 b_h \ \text{(wall)}, \quad P_h = l_h + b_h \ \text{(corner)} \end{gathered}",
            r"L_e = 1000 \, P_h H",
            r"L_f = 3600 \, v_f l_h b_h",
            r"L_1 = \max (L_e, \ L_f)",
            r"L_q = \frac{3600 \, Q}{1.01 \, \rho \, (t_p - t_j)}",
            r"L_p = \max (n_h L_1, \ L_q)",
            r"L_j = x_s L_p, \quad L_z = L_p - L_j, \quad v_o = \frac{L_z}{3600 \, A_o}",
        ],
    },
    "mechanical/N-3205": {
        "group": "ventilation",
        "slug": "n-3205-vehicle-shop-exhaust",
        "featured_case": "N-3205-V1",
        "guidance": ("Use this for a vehicle maintenance building. For an ordinary car park use mechanical/N-3201."),
        "formulas_latex": [
            r"Q_1 = 0.75 \ \mathrm{cfm/ft^2} \cdot A = 13.72 \ \frac{\mathrm{m^3}}{\mathrm{h \cdot m^2}} \cdot A",
            r"Q_2 = 1.50 \ \mathrm{cfm/ft^2} \cdot A = 27.43 \ \frac{\mathrm{m^3}}{\mathrm{h \cdot m^2}} \cdot A",
            r"Q_v = n_e q_e, \quad n_d = \lceil n_b / 8 \rceil",
            r"A_d = \frac{Q_v}{3600 v_t}, \quad Q_r = 0.75 q_s, \quad Q_c = 0.25 q_d",
        ],
    },
    "mechanical/N-3206": {
        "group": "ventilation",
        "slug": "n-3206-toilet-bath-ventilation",
        "featured_case": "N-3206-V1",
        "guidance": (
            "Use this for the air of a toilet or a bath room. For the air of a kitchen use mechanical/N-3207."
        ),
        "formulas_latex": [
            r"L = \sum A H n",
            r"L_s = \varphi L, \quad L_d = L - L_s",
            r"L_f = k L",
            r"A_s = \frac{L}{3600 \, v}",
        ],
    },
    "mechanical/N-3207": {
        "group": "ventilation",
        "slug": "n-3207-battery-room-hydrogen",
        "featured_case": "N-3207-V1",
        "guidance": (
            "Use this for a room of vented cells on charge. For any other flammable gas use mechanical/N-3110."
        ),
        "formulas_latex": [
            r"q = I f_g \cdot 3600 \ \text{s}",
            r"N = \frac{q}{2 F}",
            r"V_H = n \, N \frac{R T}{p}",
            r"V_O = \frac{V_H}{2}, \quad m_H = n N \cdot 2.016 \ \text{g/mol}",
            r"L_0 = V_H \frac{1 - c_a}{c_a}, \quad L = K L_0",
            r"\tau = \frac{c_a V}{V_H}, \quad \tau_L = \frac{0.04 \, V}{V_H}",
        ],
    },
    "mechanical/N-3208": {
        "group": "ventilation",
        "slug": "n-3208-boiler-room-air",
        "featured_case": "N-3208-V1",
        "guidance": (
            "Use this for the air of a boiler room and of its burners. For the chimney itself use mechanical/N-8309."
        ),
        "formulas_latex": [
            r"L_n = n_n V, \quad L_e = n_e V",
            r"L_s = L_n + Q_g",
            r"Q_g = 1.1 \, V_g \frac{273 + t_k}{273} \cdot \frac{101.32}{b}",
            r"Q_y = 1.1 \, V_y \frac{273 + t_{py}}{273} \cdot \frac{101.32}{b}",
            r"H_g = 1.2 \, (\Delta h_1 + \Delta h_2) \frac{101.32}{b}",
        ],
    },
    "mechanical/N-3209": {
        "group": "ventilation",
        "slug": "n-3209-fume-hood-group",
        "featured_case": "N-3209-V1",
        "guidance": ("Use this to size the exhaust of a laboratory. For one hood on its own use mechanical/N-3103."),
        "formulas_latex": [
            r"L_i = 3600 \, A_i v_i",
            r"L_f = \sum L_i, \quad L_d = D L_f",
            r"L_t = \sum f_i L_i, \quad L_r = n_{min} A h",
            r"L_{min} = \max (L_t, L_r), \quad R = \frac{L_d}{L_{min}}",
            r"L_m = f_m L_d",
        ],
    },
    "mechanical/N-3210": {
        "group": "ventilation",
        "slug": "n-3210-isolated-protection",
        "featured_case": "N-3210-V1",
        "guidance": (
            "Use this for the time a shelter may stay shut. For the air it needs on its filters use mechanical/N-3211."
        ),
        "formulas_latex": [
            r"T = \frac{1000 V_0 (C - C_0)}{N C_1}",
            r"q = \frac{N C_1}{1000}",
            r"v = \frac{V_0}{N}",
        ],
    },
    "mechanical/N-3211": {
        "group": "ventilation",
        "slug": "n-3211-filtered-air-supply",
        "featured_case": "N-3211-V1",
        "guidance": (
            "Use this for the air a shelter takes through its filters. For the time it may stay shut use "
            "mechanical/N-3210."
        ),
        "formulas_latex": [
            r"Q_1 = q_R N",
            r"Q_2 = q_L + K V + q_c, \quad q_L = k_L V_0",
            r"Q = \max (Q_1, \ Q_2), \quad Q_f = k_f Q",
        ],
    },
    "mechanical/N-3212": {
        "group": "ventilation",
        "slug": "n-3212-metro-station-fresh-air",
        "featured_case": "N-3212-V1",
        "guidance": (
            "Use this for the fresh air of an underground station. For the fresh air of ordinary rooms "
            "use mechanical/N-1201."
        ),
        "formulas_latex": [
            r"L_x = 12.6 \, n \ \text{(closed mode, passengers)}",
            r"L_x = 30 \, n \ \text{(open mode, and staff rooms)}",
            r"L_m = 0.1 \, L_s",
            r"C = C_o + \frac{n \, g}{1000 \, L_x}",
            r"C \le 0.15 \ \% \ \text{(public)}, \quad C \le 0.10 \ \% \ \text{(staff rooms)}",
        ],
    },
    "mechanical/N-3301": {
        "group": "ventilation",
        "slug": "n-3301-clean-room-class",
        "featured_case": "N-3301-V1",
        "guidance": (
            "Use this to find the limit of a clean room class, or the class of a measured concentration. "
            "For the air flow of the room use mechanical/N-3302."
        ),
        "formulas_latex": [
            r"C_n = 10^N \left( \frac{0.1}{D} \right)^{2.08}",
            r"C_r = C_n \ \text{(three digits)}",
            r"C_l = \frac{C_n}{1000}",
            r"N_m = \lg \frac{C_m}{(0.1/D)^{2.08}}",
            r"N_r = \frac{\lceil 10 \, N_m \rceil}{10}",
            r"u = \frac{C_m}{C_n}",
        ],
    },
    "mechanical/N-3302": {
        "group": "ventilation",
        "slug": "n-3302-clean-room-air",
        "featured_case": "N-3302-V1",
        "guidance": (
            "Use this to compare the air changes that the sources of particles need with those that the "
            "code asks for at least. Persons are mostly the largest source. For ISO class 5 and cleaner "
            "choose unidirectional flow."
        ),
        "formulas_latex": [
            r"G_v = \frac{n_p g_p + g_s A_f}{A_f H_r}",
            r"N_s = (1 - \eta_h)(1 - \eta_v) [x_o N_o + (1 - x_o) N_a]",
            r"n_a = \frac{60 \, \psi \, G_v}{N_a - N_s}",
            r"L_s = n_a A_f H_r \ \text{(mixed)}",
            r"L_s = 3600 \, v_u A_u, \quad n_a = \frac{L_s}{A_f H_r} \ \text{(unidirectional)}",
            r"L_f = x_o L_s, \quad t_{100} = \frac{60 \ln 100}{n_a}",
        ],
    },
    "mechanical/N-3303": {
        "group": "ventilation",
        "slug": "n-3303-unidirectional-cleanroom",
        "featured_case": "N-3303-V1",
        "guidance": (
            "Use this for a room with a unidirectional flow. For a turbulent one, where the air changes "
            "decide, use mechanical/N-3301."
        ),
        "formulas_latex": [
            r"L = 3600 \, A v",
            r"A_n = \frac{L}{3600 \, v_f}, \quad N = \left\lceil \frac{A_n}{A_f} \right\rceil",
            r"r = \frac{N A_f}{A}, \quad n = \frac{L}{V}",
            r"f = \frac{V_o}{L}, \quad L_r = L - V_o",
        ],
    },
    "mechanical/N-3304": {
        "group": "ventilation",
        "slug": "n-3304-pressure-air",
        "featured_case": "N-3304-V1",
        "guidance": (
            "Use this for the air that keeps a clean room under pressure. The whole supply air of the "
            "room is in mechanical/N-3302."
        ),
        "formulas_latex": [
            r"Q_g = a \sum q_i L_i",
            r"Q_n = n V",
            r"Q = Q_g \ \text{or} \ Q_n",
            r"V_f = Q + V_e",
            r"\Delta p_r = 5 \ \text{Pa}, \ 10 \ \text{Pa (outdoors)}",
            r"n_e = \frac{Q}{V}",
        ],
    },
    "mechanical/N-3305": {
        "group": "ventilation",
        "slug": "n-3305-clean-room-sampling",
        "featured_case": "N-3305-V1",
        "guidance": ("Use this to plan the particle count of a clean room. To judge the counts use mechanical/N-3306."),
        "formulas_latex": [
            r"N_L = \lceil \sqrt{A} \ \rceil",
            r"V_S = \frac{20}{C_{n,m}} \times 1000",
            r"V_u = \max (V_S, \ 2 \ \mathrm{L})",
            r"t_s = \frac{V_u}{q}",
        ],
    },
    "mechanical/N-3306": {
        "group": "ventilation",
        "slug": "n-3306-clean-room-evaluation",
        "featured_case": "N-3306-V1",
        "guidance": ("Use this to judge the counts of a clean room test. To plan the test use mechanical/N-3305."),
        "formulas_latex": [
            r"\bar{x} = \frac{\sum x_i}{n}",
            r"s = \sqrt{\frac{\sum (x_i - \bar{x})^2}{n - 1}}",
            r"s_e = \frac{s}{\sqrt{n}}",
            r"U = \bar{x} + t \, s_e",
        ],
    },
    "mechanical/N-3308": {
        "group": "ventilation",
        "slug": "n-3308-operating-room-supply",
        "featured_case": "N-3308-V1",
        "guidance": (
            "Use this for the supply face of a class I operating room. For the air changes of other rooms "
            "use mechanical/N-3301."
        ),
        "formulas_latex": [
            r"r = \frac{F_c}{F_s}",
            r"\beta = \frac{\sqrt{\sum (v_i - \bar{v})^2 / k}}{\bar{v}}",
            r"v_f = \frac{L}{3600 F_s}",
        ],
    },
    "mechanical/N-3309": {
        "group": "ventilation",
        "slug": "n-3309-isolation-room-pressure",
        "featured_case": "N-3309-V1",
        "guidance": (
            "Use this for the air of an isolation room. For the time any room needs to clear itself use "
            "mechanical/N-1212."
        ),
        "formulas_latex": [
            r"L_p = n V, \quad \Delta L = 3600 \, C_d A_L \sqrt{\frac{2 \, \Delta P}{\rho}}",
            r"L_s = L_p - \Delta L",
            r"n_e = \frac{n}{k}",
            r"\tau = -\frac{\ln (1 - x)}{n_e}",
        ],
    },
    "mechanical/N-3310": {
        "group": "ventilation",
        "slug": "n-3310-filter-leak-scan",
        "featured_case": "N-3310-V1",
        "guidance": (
            "Use this for the leak scan of a filter after it is installed. For the air changes of the "
            "room use mechanical/N-3301."
        ),
        "formulas_latex": [
            r"P = \frac{C_d}{C_u}",
            r"\eta = (1 - P) \times 100 \ \%",
            r"C_u \ge 4000 \ \mathrm{pc/L} \ (\ge 0.5 \ \mu\mathrm{m})",
            r"C_d > 3 \ \mathrm{pc/L} \ \text{or} \ P > 0.01 \ \% \ \Rightarrow \ \text{leak}",
            r"\eta < 99.99 \ \% \ \Rightarrow \ \text{the filter fails}",
        ],
    },
    "mechanical/N-3401": {
        "group": "ventilation",
        "slug": "n-3401-blower-door",
        "featured_case": "N-3401-V1",
        "guidance": (
            "Use this to evaluate a test with a fan in the door. Enter over- and underpressure points in "
            "one table. The flow at the pressure of a normal winter day gives the air changes for the "
            "heat load, see mechanical/H-7408."
        ),
        "formulas_latex": [
            r"\ln L = \ln C + n \ln |p| \ \text{(least squares)}",
            r"L(p) = C |p|^n",
            r"N_o = \frac{L_o(50 \ \text{Pa})}{V_r}, \quad N_u = \frac{L_u(50 \ \text{Pa})}{V_r}",
            r"N_{50} = \frac{N_o + N_u}{2}, \quad L_{50} = N_{50} V_r",
            r"q_{50} = \frac{L_{50}}{A_e}",
            r"L_x = \frac{L_o(p_x) + L_u(p_x)}{2}, \quad N_x = \frac{L_x}{V_r}",
            r"A_L = \frac{L_x}{3600} \sqrt{\frac{\rho}{2 p_x}}",
            r"u_N = \frac{N_{50}}{N_l}",
        ],
    },
    "mechanical/N-3402": {
        "group": "ventilation",
        "slug": "n-3402-leakage-area",
        "featured_case": "N-3402-V1",
        "guidance": (
            "Use this to turn a pressurisation test into a leakage area. For the fit of several measured "
            "points use mechanical/N-3401."
        ),
        "formulas_latex": [
            r"\kappa = \frac{Q_f}{\Delta P_f^{\,n}}, \quad Q = \kappa \, \Delta P^n",
            r"ELA = \kappa \, \Delta P_r^{\,n} \frac{1}{C_d} \sqrt{\frac{\rho}{2 \Delta P_r}}",
            r"NL = 1000 \, \frac{ELA}{A_f} \left( \frac{H}{2.5 \ \text{m}} \right)^{0.3}",
            r"Q_x = \kappa \, \Delta P_x^{\,n}, \quad N_f = \frac{Q_f}{V}",
        ],
    },
    "mechanical/N-3403": {
        "group": "ventilation",
        "slug": "n-3403-infiltration-model",
        "featured_case": "N-3403-V1",
        "guidance": (
            "Use this for the air that leaks into a house by itself. For a zone with fans and several "
            "openings use mechanical/N-3404."
        ),
        "formulas_latex": [
            r"s = \sqrt{f_s^2 \, \Delta T + f_w^2 \, v^2}",
            r"Q = ELA \cdot s",
            r"ACH = \frac{Q}{V}",
            r"NL = 1000 \, \frac{ELA}{A_f} \left( \frac{H}{2.5 \ \text{m}} \right)^{0.3}",
            r"ACH_I = 1.44 \ \frac{\text{s}}{\text{h} \cdot \text{m}} \cdot NL \cdot s",
        ],
    },
    "mechanical/N-3404": {
        "group": "ventilation",
        "slug": "n-3404-single-zone-infiltration",
        "featured_case": "N-3404-V1",
        "guidance": (
            "Use this for one room or one house with several openings and fans. For the wind pressure on "
            "each wall use mechanical/N-3408."
        ),
        "formulas_latex": [
            r"\Delta P_j = \tfrac{1}{2} \rho_o V_H^2 C_{p,j} - P_i + g z_j (\rho_i - \rho_o)",
            r"C_{b,j} = ELA_j C_d \sqrt{2 \rho} \, \Delta P_r^{\,0.5 - n_j}",
            r"F_j = C_{b,j} \, \mathrm{sign}(\Delta P_j) \, |\Delta P_j|^{n_j}",
            r"\sum F_j + \rho_o L_s - \rho_i L_e = 0",
            r"z_n = \frac{P_i}{g (\rho_i - \rho_o)}",
        ],
    },
    "mechanical/N-3405": {
        "group": "ventilation",
        "slug": "n-3405-large-opening",
        "featured_case": "N-3405-V1",
        "guidance": (
            "Use this for an open door or hatch between two rooms. For a crack or a small vent use mechanical/N-3404."
        ),
        "formulas_latex": [
            r"\rho = \frac{p_b}{R T}, \quad \Delta \rho = \rho_i - \rho_j",
            r"Y = \frac{\Delta P_0}{g \, \Delta \rho}",
            r"G = \tfrac{2}{3} W C_d \sqrt{2 g |\Delta \rho|}",
            r"f_a = \left| \tfrac{H}{2} - Y \right|^{3/2}, \quad f_b = \left| \tfrac{H}{2} + Y \right|^{3/2}",
            r"|Y| < \tfrac{H}{2}: \quad F_a = G \sqrt{\rho_j} \, f_a, \quad F_b = G \sqrt{\rho_i} \, f_b",
            r"|Y| \ge \tfrac{H}{2}: \quad F = G \sqrt{\rho} \, |f_a - f_b|",
            r"\Delta P_0 = 0: \quad F = \frac{C_d}{3} W \sqrt{\rho \, \Delta \rho \, g H^3}",
        ],
    },
    "mechanical/N-3406": {
        "group": "ventilation",
        "slug": "n-3406-multizone-network",
        "featured_case": "N-3406-V1",
        "guidance": (
            "Use this for the pressures and flows of a few rooms at once. For one room against the places "
            "around it use mechanical/N-3112."
        ),
        "formulas_latex": [
            r"F = C \, \mathrm{sign} (\Delta P) \, |\Delta P|^n",
            r"\Delta P = (P_a - \rho_a g z) - (P_b - \rho_b g z)",
            r"\sum F_{\to i} = 0 \quad \text{for every room}",
            r"\{P\}^* = \{P\} - \{C\}, \quad [J] \{C\} = \{B\}",
        ],
    },
    "mechanical/N-3407": {
        "group": "ventilation",
        "slug": "n-3407-multizone-contaminant",
        "featured_case": "N-3407-V1",
        "guidance": (
            "Use this for a pollutant that spreads between rooms. For the flows themselves use mechanical/N-3406."
        ),
        "formulas_latex": [
            r"\text{in: } \sum (1 - \eta) F_{j \to i} C_j + G_i",
            r"\text{out: } \sum F_{i \to j} C_i + \kappa_i V_i C_i",
            r"\text{steady state: the two are equal in every room}",
            r"\tau_i = \frac{V_i}{\sum F_{i \to j}}",
        ],
    },
    "mechanical/N-3408": {
        "group": "ventilation",
        "slug": "n-3408-wind-pressure",
        "featured_case": "N-3408-V1",
        "guidance": (
            "Use this to bring a wind speed from a weather station to a wall. For the load on the "
            "structure use the load calculations instead."
        ),
        "formulas_latex": [
            r"V_o = A_o V_{met}, \quad V_H = V_o \left( \frac{H}{H_{met}} \right)^{a}",
            r"C_h = A_o^2 \left( \frac{H}{H_{met}} \right)^{2a}",
            r"P_w = \tfrac{1}{2} \rho V_{met}^2 \, C_h \, f(\theta) = \tfrac{1}{2} \rho V_H^2 C_p",
            r"\theta = \theta_w - \theta_s",
        ],
    },
    "mechanical/N-4001": {
        "group": "smoke-control",
        "slug": "n-4001-fire-heat-release",
        "featured_case": "N-4001-V1",
        "guidance": (
            "Use this first in every smoke calculation. Take the kind of building for the least value of "
            "the standard, or the time until the sprinklers hold the fire. Give both to get the larger "
            "one."
        ),
        "formulas_latex": [
            r"Q_g = \alpha_g t_g^2",
            r"Q = \max (Q_g, \ Q_m)",
            r"Q_c = \chi_c Q",
            r"t_d = \sqrt{\frac{Q}{\alpha_g}}",
            r"t_1 = \sqrt{\frac{1055}{\alpha_g}}",
        ],
    },
    "mechanical/N-4002": {
        "group": "smoke-control",
        "slug": "n-4002-axisymmetric-plume",
        "featured_case": "N-4002-V1",
        "guidance": (
            "Use this for a fire in the middle of a room or atrium. Take the height of the plume from "
            "mechanical/N-4101. The result is the smoke that fans or vents have to remove."
        ),
        "formulas_latex": [
            r"Q_c = \chi_c Q",
            r"Z_1 = 0.166 \, Q_c^{2/5}",
            r"\begin{gathered} M = 0.071 \, Q_c^{1/3} Z^{5/3} + 0.0018 \, Q_c, \quad Z > Z_1 \\ M = 0.032 \, Q_c^{3/5} Z, \quad Z \le Z_1 \end{gathered}",
            r"\Delta t_s = \frac{K Q_c}{M c_p}, \quad K = 1 \ \text{(fans) or } 0.5 \ \text{(vents)}, \ c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"t_s = t_0 + \Delta t_s",
            r"V = \frac{3600 \, M (t_s + 273.15)}{\rho_0 (t_0 + 273.15)}, \quad \rho_0 (t_0 + 273.15) = 1.2 \cdot 293.15",
        ],
    },
    "mechanical/N-4003": {
        "group": "smoke-control",
        "slug": "n-4003-balcony-plume",
        "featured_case": "N-4003-V1",
        "guidance": (
            "Use this for a shop or room that opens to an atrium below a gallery. The smoke is far more "
            "than from a free plume of the same fire. Screens under the gallery can make the plume "
            "narrower."
        ),
        "formulas_latex": [
            r"W = w + b",
            r"M = 0.36 \, (Q W^2)^{1/3} (Z_b + 0.25 \, H_1)",
            r"Q_c = \chi_c Q",
            r"\Delta t_s = \frac{K Q_c}{M c_p}, \quad K = 1 \ \text{(fans) or } 0.5 \ \text{(vents)}, \ c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"t_s = t_0 + \Delta t_s",
            r"V = \frac{3600 \, M (t_s + 273.15)}{\rho_0 (t_0 + 273.15)}, \quad \rho_0 (t_0 + 273.15) = 1.2 \cdot 293.15",
        ],
    },
    "mechanical/N-4004": {
        "group": "smoke-control",
        "slug": "n-4004-window-plume",
        "featured_case": "N-4004-V1",
        "guidance": (
            "Use this for a room in full fire whose only window or door opens to a larger space. The size "
            "of the opening sets the smoke, the heat release only its temperature."
        ),
        "formulas_latex": [
            r"\alpha_w = 2.4 \, A_w^{2/5} H_w^{1/5} - 2.1 \, H_w",
            r"M = 0.68 \left( A_w \sqrt{H_w} \right)^{1/3} (Z_w + \alpha_w)^{5/3} + 1.59 \, A_w \sqrt{H_w}",
            r"Q_c = \chi_c Q",
            r"\Delta t_s = \frac{K Q_c}{M c_p}, \quad K = 1 \ \text{(fans) or } 0.5 \ \text{(vents)}, \ c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"t_s = t_0 + \Delta t_s",
            r"V = \frac{3600 \, M (t_s + 273.15)}{\rho_0 (t_0 + 273.15)}, \quad \rho_0 (t_0 + 273.15) = 1.2 \cdot 293.15",
        ],
    },
    "mechanical/N-4006": {
        "group": "smoke-control",
        "slug": "n-4006-flame-height",
        "featured_case": "N-4006-V1",
        "guidance": (
            "Use this to see how far the flames reach and where the virtual origin of the plume lies. "
            "Give one of the diameter, the area or the heat per area of the fire. The virtual origin goes "
            "into mechanical/N-4007."
        ),
        "formulas_latex": [
            r"D = D_f, \ \text{or} \ 2 \sqrt{\frac{A_f}{\pi}}, \ \text{or} \ 2 \sqrt{\frac{Q}{\pi q_f}}",
            r"q = \frac{4Q}{\pi D^2}",
            r"z_f = 0.235 \, Q^{2/5} - 1.02 \, D",
            r"z_0 = 0.083 \, Q^{2/5} - 1.02 \, D",
            r"z_s = 0.166 \, (\chi_c Q)^{2/5}",
        ],
    },
    "mechanical/N-4007": {
        "group": "smoke-control",
        "slug": "n-4007-plume-temperature",
        "featured_case": "N-4007-V1",
        "guidance": (
            "Use this for the state of the smoke at one height above a fire: at a detector, a beam or a "
            "roof. Take the virtual origin from mechanical/N-4006 or leave it at 0. For the exhaust of an "
            "atrium use mechanical/N-4111."
        ),
        "formulas_latex": [
            r"Q_c = \chi_c Q",
            r"M = 0.071 \, Q_c^{1/3} (z - z_0)^{5/3} \left[ 1 + 0.026 \, Q_c^{2/3} (z - z_0)^{-5/3} \right]",
            r"t_c = t_0 + 9.1 \left( \frac{T_0}{g c_p^2 \rho_0^2} \right)^{1/3} \frac{Q_c^{2/3}}{(z - z_0)^{5/3}}, \quad T_0 = t_0 + 273.15",
            r"t_p = t_0 + \frac{Q_c}{M c_p}",
            r"\rho_0 = \frac{p_a}{R T_0}, \quad V = \frac{M R (t_p + 273.15)}{p_a}, \quad\ R = 287 \ \text{J/(kg·K)}",
            r"D_p = \frac{z}{2}",
            r"z_s = 0.166 \, Q_c^{2/5}",
        ],
    },
    "mechanical/N-4101": {
        "group": "smoke-control",
        "slug": "n-4101-clear-height",
        "featured_case": "N-4101-V1",
        "guidance": (
            "Use this to place the smoke curtains and the exhaust inlets. For a space over several "
            "storeys give the floor and the height of the highest storey that people use to escape. The "
            "plume height goes into mechanical/N-4002."
        ),
        "formulas_latex": [
            r"\begin{gathered} H_q = 0.5 \, H', \quad H' \le 3 \ \text{m} \\ H_q = 1.6 + 0.1 \, H', \quad H' > 3 \ \text{m} \\ H' = H_n \ \text{(one storey) or} \ H_s \end{gathered}",
            r"z_b = h_s + H_q",
            r"d_1 = \max (x H_n, \ 0.5 \ \text{m}), \quad x = 0.1 \ \text{(fans) or} \ 0.2 \ \text{(vents)}",
            r"d_2 = H_n - z_b",
            r"Z = H_n - d - h_f, \quad d = d_p \ \text{or else} \ d_2",
        ],
    },
    "mechanical/N-4102": {
        "group": "smoke-control",
        "slug": "n-4102-zone-exhaust",
        "featured_case": "N-4102-V1",
        "guidance": (
            "Use this for the exhaust of each smoke zone. Up to 6 m the floor area is enough. Above 6 m "
            "give the fire, the plume height and the least value of table 4.6.3. Then combine the zones "
            "with mechanical/N-4108."
        ),
        "formulas_latex": [
            r"V = \max (V_m, \ V_p)",
            r"\begin{gathered} V_m = \max (60 A_f, \ 15000) \ \text{(rooms up to 6 m)} \\ V_m = V_t \ \text{(rooms above 6 m)} \\ V_m = \max (60 A_f, \ 13000) \ \text{or} \ 13000 \ \text{(corridors)} \\ V_m = \max (2 V_n, \ 107000) \ \text{(atria)} \\ V_m = 40000 \ \text{(atria with a gallery)} \end{gathered}",
            r"V_p = \frac{3600 \, M (T_0 + \Delta t_s)}{\rho_0 T_0}",
            r"\begin{gathered} M = 0.071 \, Q_c^{1/3} Z^{5/3} + 0.0018 \, Q_c \\ M = 0.032 \, Q_c^{3/5} Z \ \text{(in the flames)} \\ Q_c = \chi_c Q \end{gathered}",
            r"\Delta t_s = \frac{K Q_c}{1.01 \, M}",
            r"\begin{gathered} A_v = 0.02 \, A_f \ \text{(up to 6 m)} \\ A_v = \frac{V}{3600 \, v}, \quad v = v_w, \ 0.5 \ \text{or} \ 0.4 \ \text{m/s} \end{gathered}",
        ],
    },
    "mechanical/N-4104": {
        "group": "smoke-control",
        "slug": "n-4104-exhaust-inlets",
        "featured_case": "N-4104-V1",
        "guidance": (
            "Use this after the exhaust flow and the depth of the smoke layer are known. Many small "
            "inlets work better than a few large ones. In a wall or near one an inlet takes only half."
        ),
        "formulas_latex": [
            r"V_1 = 3600 \cdot 4.16 \, \gamma d_b^{5/2} \left( \frac{\Delta t_s}{T_0} \right)^{1/2}",
            r"D_e = \frac{2ab}{a + b}",
            r"\begin{gathered} \gamma = 1, \quad l_w \ge 2 D_e \\ \gamma = 0.5 \ \text{nearer to a wall or in it} \end{gathered}",
            r"n_i = \left\lceil \frac{V}{V_1} \right\rceil",
            r"V_i = \frac{V}{n_i}",
            r"v_i = \frac{V_i}{3600 \, a b}",
        ],
    },
    "mechanical/N-4105": {
        "group": "smoke-control",
        "slug": "n-4105-natural-vent-area",
        "featured_case": "N-4105-V1",
        "guidance": (
            "Use this for smoke vents in a roof or high in a wall. Give the doors and windows that let "
            "air in, or the ratio you aim for. The equation needs no trial here, even with given inlets."
        ),
        "formulas_latex": [
            r"\Delta t_u = \Delta t_s \ \text{or} \ \frac{0.5 \, \chi_c Q}{1.01 \, M}",
            r"A_e = A_v C_v = \frac{M}{\rho_0} \left[ \frac{T^2 + r_v^2 T T_0}{2 g d_b \Delta t_u T_0} \right]^{1/2}",
            r"\begin{gathered} r_v = \frac{A_v C_v}{A_0 C_0} \\ A_e^2 = \frac{(M / \rho_0)^2 T^2}{2 g d_b \Delta t_u T_0 - (M / \rho_0)^2 T T_0 / (A_0 C_0)^2} \ \text{(given inlets)} \end{gathered}",
            r"A_i = \frac{A_e}{r_v C_0}",
            r"V = \frac{3600 \, M T}{\rho_0 T_0}",
            r"v_v = \frac{V}{3600 \, A_v}",
            r"v_0 = \frac{M}{\rho_0 A_i}",
        ],
    },
    "mechanical/N-4106": {
        "group": "smoke-control",
        "slug": "n-4106-vent-coefficient",
        "featured_case": "N-4106-V1",
        "guidance": (
            "Use this to turn the test of a smoke vent into its coefficient and effective area. Enter all "
            "runs of the test. The effective area is what counts in mechanical/N-4105."
        ),
        "formulas_latex": [
            r"C_i = \frac{M_i}{A_v \sqrt{2 \rho_0 \Delta p_i}}",
            r"C_m = \frac{1}{n} \sum C_i, \quad C_{min} \le C_i \le C_{max}",
            r"C_v = C_m \ \text{rounded to two digits}",
            r"A_e = C_v A_v",
            r"n_v = \left\lceil \frac{A_r}{A_e} \right\rceil",
        ],
    },
    "mechanical/N-4107": {
        "group": "smoke-control",
        "slug": "n-4107-makeup-air",
        "featured_case": "N-4107-V1",
        "guidance": (
            "Use this for doors, windows or fans that replace the smoke. Without enough air the exhaust "
            "does not reach its flow and doors are hard to open."
        ),
        "formulas_latex": [
            r"V_b = x_m V",
            r"v_m = 10 \ \text{m/s (fan)}, \ 5 \ \text{m/s (crowded places)}, \ 3 \ \text{m/s (natural)}",
            r"A_m = \frac{V_b}{3600 \, v_m}",
            r"v_o = \frac{V_b}{3600 \, A_o}",
        ],
    },
    "mechanical/N-4108": {
        "group": "smoke-control",
        "slug": "n-4108-combined-exhaust",
        "featured_case": "N-4108-V1",
        "guidance": (
            "Use this for a fan and shaft that serve several zones. List the zones storey by storey in "
            "the order in which they lie next to each other. For each section of the duct enter only the "
            "zones behind it."
        ),
        "formulas_latex": [
            r"V_h = \max V_j \ \text{for} \ H_j > 6 \ \text{m}",
            r"V_l = \max (V_j + V_{j+1}) \ \text{for} \ H_j \le 6 \ \text{m}, \ k_j = k_{j+1}",
            r"V_s = \max (V_h, \ V_l)",
            r"V_f = k_f V_s",
            r"A_d = \frac{V_f}{3600 \, v_d}",
        ],
    },
    "mechanical/N-4109": {
        "group": "smoke-control",
        "slug": "n-4109-inlet-spacing",
        "featured_case": "N-4109-V1",
        "guidance": (
            "Use this after the number of exhaust inlets is known from mechanical/N-4104. Give the "
            "distance you have to see how much each inlet may take."
        ),
        "formulas_latex": [
            r"V_i = \frac{V}{n_i}",
            r"S_m = 0.9 \left( \frac{V_i}{3600} \right)^{1/2}",
            r"V_x = 3600 \left( \frac{S}{0.9} \right)^2",
        ],
    },
    "mechanical/N-4110": {
        "group": "smoke-control",
        "slug": "n-4110-smoke-filling",
        "featured_case": "N-4110-V1",
        "guidance": (
            "Use this for a high space without exhaust: how long until the smoke comes down to people, or "
            "how low it hangs after a time. Compare with the time to escape. If it is too short, size an "
            "exhaust with mechanical/N-4111."
        ),
        "formulas_latex": [
            r"s = \frac{A}{H^2}",
            r"\text{steady:} \ \frac{z}{H} = 1.11 - 0.28 \ln \left( \frac{t \, Q^{1/3} H^{-4/3}}{s} \right)",
            r"\text{growing:} \ \frac{z}{H} = 0.91 \left[ t \, t_1^{-2/5} H^{-4/5} s^{-3/5} \right]^{-1.45}",
            r"t_f = t(z = z_a)",
            r"t_b = t(z = H)",
        ],
    },
    "mechanical/N-4111": {
        "group": "smoke-control",
        "slug": "n-4111-atrium-exhaust",
        "featured_case": "N-4111-V1",
        "guidance": (
            "Use this for the exhaust fans of an atrium after the American method. Give the height that "
            "must stay clear, or the exhaust you have to find the height it keeps clear. For Chinese "
            "projects use mechanical/N-4102."
        ),
        "formulas_latex": [
            r"Q_c = \chi_c Q",
            r"M = 0.071 \, Q_c^{1/3} z^{5/3} + 0.0018 \, Q_c",
            r"t_p = t_0 + \frac{Q_c}{M c_p}",
            r"V = \frac{M R (t_p + 273.15)}{p_a}, \quad V_0 = \frac{M R (t_0 + 273.15)}{p_a}, \quad\ R = 287 \ \text{J/(kg·K)}",
            r"\begin{gathered} z = z_h \\ M = \frac{V_g p_a / R - Q_c / c_p}{t_0 + 273.15} \ \text{solved for} \ z \end{gathered}",
            r"z_s = 0.166 \, Q_c^{2/5}, \quad D_p = \frac{z}{2}",
        ],
    },
    "mechanical/N-4112": {
        "group": "smoke-control",
        "slug": "n-4112-hot-layer",
        "featured_case": "N-4112-V1",
        "guidance": (
            "Use this for a high hall whose roof is heated by the sun or by lights. If the plume is "
            "colder than the hot air, smoke detectors under the roof do not see it. Then use beams across "
            "the hall below the hot air."
        ),
        "formulas_latex": [
            r"Q_c = \chi_c Q",
            r"t_p = t_0 + \frac{Q_c}{M_h c_p}, \quad M_h = 0.071 \, Q_c^{1/3} z_h^{5/3} + 0.0018 \, Q_c",
            r"z_e = \left\{ \left[ \frac{1}{c_p (t_h - t_0)} - 0.0018 \right] \frac{Q_c^{2/3}}{0.071} \right\}^{3/5}",
            r"Q_b = \frac{1}{\chi_c} \left[ \frac{0.071 \, z_h^{5/3}}{\frac{1}{c_p (t_h - t_0)} - 0.0018} \right]^{3/2}",
            r"x_b = \frac{H_b}{4}",
        ],
    },
    "mechanical/N-4113": {
        "group": "smoke-control",
        "slug": "n-4113-opposed-airflow",
        "featured_case": "N-4113-V1",
        "guidance": (
            "Use this for an open door or corridor through which smoke must not flow. The air need is "
            "large, so a closed door with pressure is often better. Choose the case that fits the place "
            "of the fire."
        ),
        "formulas_latex": [
            r"\text{corridor:} \ v_c = 0.0292 \left( \frac{1000 \, Q}{W} \right)^{1/3}",
            r"\text{next room:} \ v_c = 0.64 \left[ \frac{g H (t_f - t_0)}{t_f + 273.15} \right]^{1/2}",
            r"\text{atrium fire:} \ v_c = 0.057 \left( \frac{Q}{z} \right)^{1/3}",
            r"v = v_c, \quad v \le 1 \ \text{m/s for a fire in the atrium}",
            r"V = v W H",
        ],
    },
    "mechanical/N-4114": {
        "group": "smoke-control",
        "slug": "n-4114-garage-smoke-exhaust",
        "featured_case": "N-4114-V1",
        "guidance": (
            "Use this for garages and motor repair shops in China. The height sets the flow of each smoke "
            "zone. For other rooms use mechanical/N-4102."
        ),
        "formulas_latex": [
            r"\begin{gathered} V_z = 30000, \quad H_n \le 3 \ \text{m} \\ V_z = 30000 + 1500 \, (H_n - 3), \quad 3 \ \text{m} < H_n \le 9 \ \text{m} \\ V_z = 40500, \quad H_n > 9 \ \text{m} \end{gathered}",
            r"n_z = \left\lceil \frac{A_f}{2000} \right\rceil",
            r"V_m = x_m V_z",
            r"A_d = \frac{V_z}{3600 \, v_d}, \quad v_d = 20 \ \text{m/s (metal)}, \ 15 \ \text{m/s (smooth other ducts)}",
            r"A_i = \frac{V_z}{3600 \cdot 10}",
        ],
    },
    "mechanical/N-4201": {
        "group": "smoke-control",
        "slug": "n-4201-stair-pressurisation",
        "featured_case": "N-4201-V1",
        "guidance": (
            "Use this for the supply air of an escape stair, a lobby or a fire lift lobby, each with its "
            "own system. Above 24 m compare with table 3.4.2 of the standard and enter its value."
        ),
        "formulas_latex": [
            r"L = \max (L_1 + L_2, \ V_t), \ \times 1.2 \ \text{with direct supply}",
            r"L_1 = 3600 \, n_d B_d H_d v N_1",
            r"\begin{gathered} L_2 = 3600 \cdot 0.827 \, A_s \Delta p^{1/2} \cdot 1.25 \, n_d N_2 \ \text{(stairs)} \\ L_2 = 3600 \cdot 0.083 \, A_f N_2 \ \text{(lobbies)} \end{gathered}",
            r"\begin{gathered} v = 0.7 \ \text{m/s with stair and lobby supplied} \\ v = 1.0 \ \text{m/s for a stair alone or a fire lift lobby} \\ v = 0.6 \left( \frac{A_l}{A_g} + 1 \right) \ \text{for a lobby alone} \end{gathered}",
            r"N_1 = 3; \ \text{stairs: 2 below 24 m, 1 below ground}",
            r"N_2 = n_f - N_1",
            r"A_s = \delta_g (2 B_d + 2 H_d), \ + \delta_g H_d \ \text{for two leaves}",
            r"L_f = 1.2 \, L",
        ],
    },
    "mechanical/N-4203": {
        "group": "smoke-control",
        "slug": "n-4203-door-pressure",
        "featured_case": "N-4203-V1",
        "guidance": (
            "Use this to check that people can still open the doors of a pressurised stair or lobby. If "
            "they cannot, take a weaker closer or a relief damper."
        ),
        "formulas_latex": [
            r"F_c = \frac{M_c}{W_m - d_m}",
            r"p_m = \frac{2 (F_p - F_c)(W_m - d_m)}{W_m A_m}, \quad A_m = W_m H_m",
            r"F_n = F_c + \frac{p_d W_m A_m}{2 (W_m - d_m)}",
            r"M_m = F_p (W_m - d_m) - \frac{p_d W_m A_m}{2}",
        ],
    },
    "mechanical/N-4204": {
        "group": "smoke-control",
        "slug": "n-4204-door-opening-force",
        "featured_case": "N-4204-V1",
        "guidance": (
            "Use this to check that people can open a door against the pressure of a smoke control "
            "system, or for the largest pressure the door allows. For the limits of the Chinese standard "
            "use mechanical/N-4203."
        ),
        "formulas_latex": [
            r"F_p = \frac{W (W H) \Delta p}{2 (W - d)}",
            r"F = F_c + F_p",
            r"\Delta p_m = \frac{2 (F_a - F_c)(W - d)}{W (W H)}",
        ],
    },
    "mechanical/N-4205": {
        "group": "smoke-control",
        "slug": "n-4205-gap-leakage",
        "featured_case": "N-4205-V1",
        "guidance": (
            "Use this for the air that a pressurised room, lobby or shaft loses with its doors closed. "
            "List doors as gaps with the ratio 1, and walls and floors with their leakage ratio."
        ),
        "formulas_latex": [
            r"A_e = \sum n_j r_j A_j",
            r"L = 3600 \, C A_e \sqrt{\frac{2 \Delta p}{\rho}}",
            r"\Delta p_h = \Delta p, \ \text{or} \ \frac{\rho}{2} \left( \frac{L_s}{3600 \, C A_e} \right)^2",
            r"v = \frac{L}{3600 \, A_e}",
        ],
    },
    "mechanical/N-4206": {
        "group": "smoke-control",
        "slug": "n-4206-effective-flow-area",
        "featured_case": "N-4206-V1",
        "guidance": (
            "Use this when air has to pass several barriers one after the other, such as stair, lobby and "
            "floor. Number the barriers in the order of the flow. Gaps in the same barrier add up."
        ),
        "formulas_latex": [
            r"A_k = \sum n_j A_j \ \text{of the gaps in barrier} \ k",
            r"A_e = \left( \sum \frac{1}{A_k^2} \right)^{-1/2}",
            r"A_t = \min A_k",
            r"x_t = \left( \frac{A_e}{A_t} \right)^2, \quad \Delta p_t = x_t \Delta p",
            r"L = 3600 \, C A_e \sqrt{\frac{2 \Delta p}{\rho}}",
        ],
    },
    "mechanical/N-4207": {
        "group": "smoke-control",
        "slug": "n-4207-stack-effect",
        "featured_case": "N-4207-V1",
        "guidance": (
            "Use this for stairs, lift shafts and tall buildings in winter or summer. Give the way the "
            "shaft leaks to find its neutral plane, or give the plane if you know it. Below the plane air "
            "flows into a warm shaft, above it out."
        ),
        "formulas_latex": [
            r"b = \frac{g p_a}{R} \left( \frac{1}{T_o} - \frac{1}{T_s} \right), \quad\ R = 287 \ \text{J/(kg·K)}",
            r"\Delta p = b (y - H_n), \quad \Delta p_a = b (H - H_n), \quad \Delta p_b = -b H_n",
            r"\text{even:} \ H_n = \frac{H}{1 + (T_w / T_c)^{1/3}}",
            r"\text{two openings:} \ H_n = \frac{H}{1 + (T_w / T_c)(A_b / A_a)^2}",
            r"\text{vented:} \ \frac{2 A_g}{3 H} (H - H_n)^{3/2} + A_v (H_v - H_n)^{1/2} = \frac{2 A_g}{3 H} H_n^{3/2} \left( \frac{T_w}{T_c} \right)^{1/2}",
            r"\Delta p_r = \frac{\Delta p}{1 + r_a^2}",
        ],
    },
    "mechanical/N-4208": {
        "group": "smoke-control",
        "slug": "n-4208-fire-room-pressure",
        "featured_case": "N-4208-V1",
        "guidance": (
            "Use this to see which pressure a smoke control system has to overcome at the door of a room "
            "on fire. In a room with open doors or windows the expansion hardly adds pressure."
        ),
        "formulas_latex": [
            r"\Delta p_b = \frac{g p_a}{R} \left( \frac{1}{T_0} - \frac{1}{T_f} \right) h, \quad\ R = 287 \ \text{J/(kg·K)}",
            r"x_v = \frac{T_f}{T_0}",
            r"V_s = x_v V_i",
            r"\Delta p_e = \frac{\rho_f}{2} \left( \frac{V_s}{C A_e} \right)^2, \quad \rho_f = \frac{p_a}{R T_f}",
        ],
    },
    "mechanical/N-4209": {
        "group": "smoke-control",
        "slug": "n-4209-stairwell-pressure-profile",
        "featured_case": "N-4209-V1",
        "guidance": (
            "Use this for a pressurised stair without open doors after the American method. If the stair "
            "is taller than the limit, split it or supply it at several levels. For Chinese projects use "
            "mechanical/N-4201."
        ),
        "formulas_latex": [
            r"b = \frac{g p_a}{R} \left( \frac{1}{T_o} - \frac{1}{T_i} \right), \quad\ R = 287 \ \text{J/(kg·K)}",
            r"\Delta p_t = \Delta p_b + \frac{b H}{1 + (A_{sb} / A_{bo})^2}",
            r"L = 3600 \cdot \frac{2}{3} N C A_{sb} \sqrt{\frac{2}{\rho}} \, \frac{\Delta p_t^{3/2} - \Delta p_b^{3/2}}{\Delta p_t - \Delta p_b}",
            r"\Delta p_m = \frac{4}{9} \left( \frac{\Delta p_t^{3/2} - \Delta p_b^{3/2}}{\Delta p_t - \Delta p_b} \right)^2",
            r"H_m = \frac{R}{g p_a} \, \frac{\Delta p_{max} - \Delta p_{min}}{\left| 1/T_o - 1/T_i \right|} \left[ 1 + \left( \frac{A_{sb}}{A_{bo}} \right)^2 \right]",
            r"A_e = \frac{A_{sb} A_{bo}}{\sqrt{A_{sb}^2 + A_{bo}^2}}",
        ],
    },
    "mechanical/N-4210": {
        "group": "smoke-control",
        "slug": "n-4210-smoke-zone-vent",
        "featured_case": "N-4210-V1",
        "guidance": (
            "Use this for a storey on fire that is vented to the outdoors while the rest of the building "
            "keeps its pressure. Give the vent to get the pressure, or the pressure to get the vent or "
            "the exhaust fan."
        ),
        "formulas_latex": [
            r"x_p = \frac{(A_v / A_e)^2}{1 + (A_v / A_e)^2}",
            r"\Delta p_{bf} = x_p \Delta p_{bo}",
            r"L_v = 3600 \, C A_e \sqrt{\frac{2 \Delta p_{bf}}{\rho}}",
            r"A_n = A_e \left( \frac{\Delta p_w}{\Delta p_{bo} - \Delta p_w} \right)^{1/2}",
            r"L_x = 3600 \, C A_e \sqrt{\frac{2 \Delta p_w}{\rho}}",
        ],
    },
    "mechanical/N-4211": {
        "group": "smoke-control",
        "slug": "n-4211-smoke-purging",
        "featured_case": "N-4211-V1",
        "guidance": (
            "Use this for the time to clear a lobby, a refuge or a room after its door was closed again. "
            "Give two of the level, the time and the air change. While smoke still enters, purging cannot "
            "keep a room clear."
        ),
        "formulas_latex": [
            r"c = c_0 e^{-n t / 60}",
            r"n = \frac{60}{t} \ln \frac{c_0}{c}",
            r"t = \frac{60}{n} \ln \frac{c_0}{c}",
            r"d_c = \frac{c_0}{c}",
            r"L = n V_r",
        ],
    },
    "mechanical/N-4212": {
        "group": "smoke-control",
        "slug": "n-4212-elevator-piston-effect",
        "featured_case": "N-4212-V1",
        "guidance": (
            "Use this when smoke could be drawn into a lift shaft or lobby by a moving car. Give the "
            "pressure of the system to see whether it holds and which car speed it allows."
        ),
        "formulas_latex": [
            r"A_e = \left( \frac{1}{A_{rs}^2} + \frac{1}{A_{ir}^2} + \frac{1}{A_{io}^2} \right)^{-1/2}",
            r"\Delta p_c = \frac{\rho}{2} \left( \frac{A_s A_e v}{A_a A_{ir} C_c} \right)^2",
            r"\Delta p_{so} = \frac{\rho}{2} \left\{ \frac{A_s v}{N_a C A_e + C_c A_a \left[ 1 + (N_a / N_b)^2 \right]^{1/2}} \right\}^2",
            r"\Delta p_{ri} = \Delta p_{so} \left( \frac{A_e}{A_{ir}} \right)^2",
            r"C_c = 0.83 \ \text{(single car)}, \ 0.94 \ \text{(shaft with several)}",
            r"v_m = \frac{A_a A_{ir} C_c}{A_s A_e} \left( \frac{2 \Delta p_g}{\rho} \right)^{1/2}",
        ],
    },
    "mechanical/N-5001": {
        "group": "air-conditioning-processes",
        "slug": "n-5001-supply-air-state",
        "featured_case": "N-5001-V1",
        "guidance": (
            "Use this first in the design of an air conditioning system, room by room. Take the peak "
            "sensible load and the latent load of the same hour. When the warning for reheat appears, "
            "choose a warmer room line, dry the air further or go to mechanical/N-5004."
        ),
        "formulas_latex": [
            r"c_p = 1.006 + 1.86 \, W_i",
            r"m_s = \frac{Q_s}{c_p (t_i - t_s)}, \quad t_s = t_i - \Delta t_s",
            r"W_s = W_i - \frac{Q_l}{2501 \, m_s}, \quad Q_l = 2501 \, m_w",
            r"h = 1.006 \, t + W (2501 + 1.86 \, t)",
            r"RSHF = \frac{Q_s}{Q_s + Q_l}, \quad \varepsilon_h = \frac{Q_s + Q_l}{m_w}",
            r"V_s = m_s v_s",
            r"W_{sat}(t_{ADP}) = W_i - \frac{(W_i - W_s)(t_i - t_{ADP})}{t_i - t_s}",
        ],
    },
    "mechanical/N-5003": {
        "group": "air-conditioning-processes",
        "slug": "n-5003-coil-bypass-factor",
        "featured_case": "N-5003-V1",
        "guidance": (
            "Use this to judge a cooling coil from measured air, or to find the air behind a coil with a "
            "known bypass factor. The load of the coil with its condensate is in mechanical/D-1009."
        ),
        "formulas_latex": [
            r"X = \frac{t_2 - t_D}{t_1 - t_D}, \quad \beta_c = 1 - X",
            r"W_2 = W_D + X (W_1 - W_D), \quad W_D = W_{sat}(t_D)",
            r"W_{sat}(t_D) = W_1 - \frac{(W_1 - W_2)(t_1 - t_D)}{t_1 - t_2}",
            r"\Delta h = h_1 - h_2",
            r"CSHF = \frac{(1.006 + 1.86 \, W_1)(t_1 - t_2)}{\Delta h}",
        ],
    },
    "mechanical/N-5004": {
        "group": "air-conditioning-processes",
        "slug": "n-5004-mixed-air-cooling-load",
        "featured_case": "N-5004-V1",
        "guidance": (
            "Use this to size the cooling coil of an air handling unit with return and fresh air in "
            "summer. Leave out the coil outlet temperature when there is no reheat. The bypass factor in "
            "the result has to fit the coil you buy."
        ),
        "formulas_latex": [
            r"m_s = \frac{Q_s}{(1.006 + 1.86 \, W_i)(t_i - t_s)}, \quad W_s = W_i - \frac{Q_l}{2501 \, m_s}",
            r"m_o = x_o m_s",
            r"h_m = x_o h_o + (1 - x_o) h_i, \quad W_m = x_o W_o + (1 - x_o) W_i",
            r"Q_c = m_s (h_m - h_c), \quad W_c = W_s",
            r"Q_{cl} = 2501 \, m_s (W_m - W_s), \quad Q_{cs} = Q_c - Q_{cl}, \quad CSHF = \frac{Q_{cs}}{Q_c}",
            r"Q_r = m_s (h_i - h_s), \quad Q_o = m_o (h_o - h_i), \quad Q_h = m_s (h_s - h_c)",
            r"Q_c = Q_r + Q_o + Q_h",
            r"W_{sat}(t_D) = W_m - \frac{(W_m - W_s)(t_m - t_D)}{t_m - t_c}, \quad X = \frac{t_c - t_D}{t_m - t_D}",
        ],
    },
    "mechanical/N-5005": {
        "group": "air-conditioning-processes",
        "slug": "n-5005-second-return-air",
        "featured_case": "N-5005-V1",
        "guidance": (
            "Use this for a system that mixes return air in behind the coil instead of reheating. The "
            "system with reheat is in mechanical/N-5004."
        ),
        "formulas_latex": [
            r"m_s = \frac{Q_s}{(1.006 + 1.86 W_i)(t_i - t_s)}, \quad W_s = W_i - \frac{Q_l}{2501 m_s}",
            r"h_c = h_i - z (h_i - h_s), \quad W_c = W_i - z (W_i - W_s), \quad \varphi (t_c, W_c) = \varphi_c",
            r"m_c = \frac{m_s}{z}, \quad m_2 = m_s - m_c",
            r"m_o = x_o m_s, \quad m_1 = m_c - m_o",
            r"Q_c = m_o h_o + m_1 h_i - m_c h_c",
            r"Q_h = m_s (h_s - h_d), \quad \varphi (t_d, W_s) = \varphi_c",
            r"s_c = \frac{Q_h}{Q_c + Q_h}",
        ],
    },
    "mechanical/N-5007": {
        "group": "air-conditioning-processes",
        "slug": "n-5007-winter-air-conditioning",
        "featured_case": "N-5007-V1",
        "guidance": (
            "Use this for the heating coil and the humidifier of an air handling unit at the winter "
            "design point. Steam keeps the temperature nearly the same, water has to be paid for with a "
            "larger coil. When fog is reported, preheat the fresh air before it is mixed."
        ),
        "formulas_latex": [
            r"t_s = t_i + \frac{Q_s}{m_s (1.006 + 1.86 \, W_i)}",
            r"W_s = \max \left( W_i + \frac{m_w}{m_s}, \ W_m \right)",
            r"\begin{gathered} W_m = x_o W_o + (1 - x_o) W_i \\ h_m = x_o h_o + (1 - x_o) h_i \end{gathered}",
            r"m_h = m_s (W_s - W_m)",
            r"h_v = 2501 + 1.86 \, t_w \ \text{(steam)}, \quad h_v = 4.186 \, t_w \ \text{(water)}",
            r"Q_h = m_s (h_s - h_m) - m_h h_v",
            r"h_a = h_m + \frac{Q_h}{m_s}, \quad t_a = \frac{h_a - 2501 \, W_m}{1.006 + 1.86 \, W_m}",
            r"Q_o = x_o m_s (h_i - h_o)",
        ],
    },
    "mechanical/N-5008": {
        "group": "air-conditioning-processes",
        "slug": "n-5008-several-zones-fresh-air",
        "featured_case": "N-5008-V1",
        "guidance": (
            "Use this for one air handler with return air that serves zones with different needs, such as "
            "offices and a meeting room. For one room use mechanical/N-1201."
        ),
        "formulas_latex": [
            r"V_{st} = \sum V_{si}, \quad X = \frac{\sum V_{oi}}{V_{st}}",
            r"Z = \max \frac{V_{oi}}{V_{si}}",
            r"Y = \frac{X}{1 + X - Z}",
            r"V_{ot} = Y \, V_{st}",
            r"V_{sv} = (Z - Y) \, V_{st}",
        ],
    },
    "mechanical/N-5009": {
        "group": "air-conditioning-processes",
        "slug": "n-5009-winter-mixing",
        "featured_case": "N-5009-V1",
        "guidance": (
            "Use this to check a mixing box in winter and to find the preheat it needs. The heat up to "
            "the supply air is in mechanical/N-5007."
        ),
        "formulas_latex": [
            r"h_m = x_o h_o + (1 - x_o) h_r, \quad W_m = x_o W_o + (1 - x_o) W_r",
            r"t_m = \frac{h_m - 2501 W_m}{1.006 + 1.86 W_m}",
            r"\varphi_m = \varphi (t_m, W_m)",
            r"t_f = \max [t_m, \ t_l, \ t (\varphi = 1, W_m)]",
            r"h_p = \frac{h (t_f, W_m) - (1 - x_o) h_r}{x_o}, \quad t_p = \frac{h_p - 2501 W_o}{1.006 + 1.86 W_o}",
            r"Q_p = x_o m_s (h_p - h_o)",
            r"x_m: \ t_m (x_m) = t_l",
        ],
    },
    "mechanical/N-5010": {
        "group": "air-conditioning-processes",
        "slug": "n-5010-supply-air-criteria",
        "featured_case": "N-5010-V1",
        "guidance": (
            "Use this to see which criterion really sets the supply air. For the state of that air use "
            "mechanical/N-5001."
        ),
        "formulas_latex": [
            r"L_Q = \frac{3600 \, Q_s}{\rho c_p (t_i - t_s)}",
            r"L_W = \frac{W}{\rho (W_i - W_s)}",
            r"L_o = \frac{V_o}{E_v f_o}",
            r"L_n = n_{min} V",
            r"L_p = V_e + V_l",
            r"L = \max (L_Q, L_W, L_o, L_n, L_p), \quad k = \frac{L}{L_Q}",
            r"Q_r = \frac{\rho c_p (L - L_Q)(t_i - t_s)}{3600}",
        ],
    },
    "mechanical/N-5101": {
        "group": "air-conditioning-processes",
        "slug": "n-5101-chilled-water-coil",
        "featured_case": "N-5101-V1",
        "guidance": (
            "Use this when you know the heat transfer of the coil on both sides. To pick the supply state "
            "of a system first use mechanical/N-5003."
        ),
        "formulas_latex": [
            r"\text{dry:} \ Q_d = \varepsilon_d C_{min} (t_1 - t_{w1}), \quad C_a = m_a c_p",
            r"NTU = \frac{1}{(1/U_a + 1/U_w) C_{min}}, \quad r = \frac{C_{min}}{C_{max}}",
            r"\text{wet:} \ Q_e = \varepsilon_w m_a [h_1 - h_{sat} (t_{w1})]",
            r"NTU_w = \frac{1}{(c_p/U_a + c_s/U_w) m_a}, \quad r_w = \frac{m_a c_s}{m_w c_w}",
            r"c_s = \frac{h_{sat} (t_{w2}) - h_{sat} (t_{w1})}{t_{w2} - t_{w1}}",
            r"t_{w2} = t_{w1} + \frac{Q_e}{m_w c_w}",
            r"\varepsilon = \frac{1 - \exp [-NTU (1 - r)]}{1 - r \exp [-NTU (1 - r)]}",
            r"Q_t = \max (Q_d, \ Q_e)",
            r"h_e = h_1 - \frac{Q_t/m_a}{1 - \exp (-N_a)}, \quad h_{sat} (t_e) = h_e",
            r"N_a = \frac{U_a}{m_a c_p}",
            r"t_2 = t_e + (t_1 - t_e) \exp (-N_a)",
            r"W_2 = \frac{h_1 - Q_t/m_a - 1.006 \, t_2}{2501 + 1.86 \, t_2}",
            r"Q_s = m_a c_p (t_1 - t_2), \quad Q_l = Q_t - Q_s",
            r"SHF = \frac{Q_s}{Q_t}, \quad \xi = \frac{Q_t}{Q_s}",
            r"m_k = 3600 \, m_a (W_1 - W_2)",
            r"u = \frac{Q_n}{Q_t}",
        ],
    },
    "mechanical/N-5102": {
        "group": "air-conditioning-processes",
        "slug": "n-5102-heating-coil",
        "featured_case": "N-5102-V1",
        "guidance": ("Use this for an air heating coil with hot water. For the coil that cools use mechanical/N-5101."),
        "formulas_latex": [
            r"Q = \frac{V_a \rho_a c_p (t_2 - t_1)}{3600}, \quad c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"G = \frac{3600 \, Q}{4.187 \cdot 1000 \, (t_{w1} - t_{w2})}",
            r"\Delta t_m = F_c \frac{(t_{w1} - t_2) - (t_{w2} - t_1)}{\ln \frac{t_{w1} - t_2}{t_{w2} - t_1}}",
            r"A_n = \frac{(1 + m_g) \cdot 1000 \, Q}{K \, \Delta t_m}",
            r"u = \frac{A_n}{A_g}",
            r"v_y = \frac{V_a}{3600 \, A_y}, \quad v_\rho = v_y \rho_a",
            r"w = \frac{G}{3600 \, f_w}",
        ],
    },
    "mechanical/N-5103": {
        "group": "air-conditioning-processes",
        "slug": "n-5103-fin-coil-air-side",
        "featured_case": "N-5103-V1",
        "guidance": (
            "Use this for the air side of a coil or of a condenser. For the capacity of the whole coil "
            "use mechanical/N-5101."
        ),
        "formulas_latex": [
            r"A_b = \frac{\pi d_o (D - t)}{D B}, \quad A_f = \frac{2}{D} \left( C - \frac{\pi d_o^2}{4 B} \right), \quad A_o = A_b + A_f",
            r"A_c = \frac{D - t}{D} \left( 1 - \frac{d_o}{B} \right), \quad D_h = \frac{4 C A_c}{A_o}",
            r"A_i = \frac{\pi d_i}{B}",
            r"V_c = \frac{V_f}{A_c}, \quad Re = \frac{\rho V_c D_h}{\mu}",
            r"Nu = 0.117 \, Re^{0.65} Pr^{1/3}, \quad h_o = \frac{Nu \lambda}{D_h}",
            r"h_s = 38 \, V_f^{0.5}",
            r"\Delta p = N \, a(n_f) \, V_f^{1.56}, \quad n_f = \frac{1000}{D}",
            r"V_{max} = \frac{V_f B}{B - d_o}",
            r"Re = \frac{\rho V_{max} d_o}{\mu}, \quad Nu = C_g Re^n Pr^{1/3}, \quad h_o = \frac{Nu \lambda}{d_o}",
            r"f = Re^{-0.15} \left[ 0.176 + \frac{0.32 \, b}{(a - 1)^{0.43} + 1.13/b} \right]",
            r"f = Re^{-0.16} \left[ 1.0 + \frac{0.47}{(a - 1)^{1.08}} \right], \quad a = \frac{B}{d_o}, \ b = \frac{C}{d_o}",
            r"\Delta p = \frac{f N \rho V_{max}^2}{2}",
            r"A_t = A_o N A_{fr}, \quad V = 3600 \, V_f A_{fr}",
        ],
    },
    "mechanical/N-5107": {
        "group": "air-conditioning-processes",
        "slug": "n-5107-direct-evaporative-cooler",
        "featured_case": "N-5107-V1",
        "guidance": (
            "Use this for a direct evaporative cooler or an air washer. For two stages use mechanical/N-5109."
        ),
        "formulas_latex": [
            r"\varepsilon = \frac{t_o - t_s}{t_o - t_{wb}}",
            r"t_s = t_o - \varepsilon (t_o - t_{wb})",
            r"h_s = h_o, \quad W_s = \frac{h_o - 1.006 \, t_s}{2501 + 1.86 \, t_s}",
            r"m_s = \frac{Q_t}{h_i - h_s}",
            r"m_w = m_s (W_s - W_o)",
        ],
    },
    "mechanical/N-5108": {
        "group": "air-conditioning-processes",
        "slug": "n-5108-indirect-evaporative-cooling",
        "featured_case": "N-5108-V1",
        "guidance": (
            "Use this in dry climates, where evaporating water replaces part or all of the refrigeration. "
            "Exhaust air from a cooled room often has a lower wet bulb temperature than the outdoor air "
            "and makes the better second stream. For a direct cooler alone use mechanical/D-1004."
        ),
        "formulas_latex": [
            r"t_2 = t_1 - \varepsilon_i (t_1 - t_{w2})",
            r"t_{wb} = t_{wb}(t_2, W_1)",
            r"t_3 = t_2 - \varepsilon_d (t_2 - t_{wb})",
            r"W_3 = W(t_3, t_{wb})",
            r"\Delta t = t_1 - t_3",
            r"Q_i = m_a (1.006 + 1.86 \, W_1)(t_1 - t_2)",
            r"m_d = m_a (W_3 - W_1)",
        ],
    },
    "mechanical/N-5109": {
        "group": "air-conditioning-processes",
        "slug": "n-5109-two-stage-evaporative",
        "featured_case": "N-5109-V1",
        "guidance": (
            "Use this for an indirect stage followed by a direct one. For the direct stage alone use mechanical/N-5107."
        ),
        "formulas_latex": [
            r"t_1 = t_o - \varepsilon_i (t_o - t_{wx})",
            r"t_2 = t_1 - \varepsilon_d (t_1 - t_{w1})",
            r"h_2 = h_1, \quad W_2 = \frac{h_1 - 1.006 \, t_2}{2501 + 1.86 \, t_2}",
            r"\Delta t_w = t_{wo} - t_2",
        ],
    },
    "mechanical/N-5110": {
        "group": "air-conditioning-processes",
        "slug": "n-5110-filters-in-series",
        "featured_case": "N-5110-V1",
        "guidance": (
            "Use this to choose the filters for fresh air in cities with fine dust. Enter the "
            "efficiencies for the same particles, for example PM2.5. The value for a missing stage is "
            "what the next filter has to reach."
        ),
        "formulas_latex": [
            r"P = \prod (1 - E_j), \quad E = 1 - P",
            r"C_c = P \, C_o",
            r"E_n = 1 - \frac{C_{in}}{C_o}",
            r"E_x = 1 - \frac{C_{in}}{C_c}",
            r"D_f = E \, C_o Q_d t_f, \quad D_1 = E_1 C_o Q_d t_f",
        ],
    },
    "mechanical/N-5111": {
        "group": "air-conditioning-processes",
        "slug": "n-5111-filter-dust-load",
        "featured_case": "N-5111-V1",
        "guidance": (
            "Use this for the dust a filter of a fresh air system holds. For the concentration that "
            "reaches each stage use mechanical/N-5110."
        ),
        "formulas_latex": [
            r"D = \frac{C_x E_x Q_d t}{1000}",
            r"t_c = \frac{1000 \, D_c}{C_x E_x Q_d}",
            r"n_y = \frac{t_y}{t_c}",
            r"C_2 = C_x (1 - E_x)",
        ],
    },
    "mechanical/N-5112": {
        "group": "air-conditioning-processes",
        "slug": "n-5112-filter-change-time",
        "featured_case": "N-5112-V1",
        "guidance": (
            "Use this to compare filters and to see when a filter is better changed. The fan power of the "
            "unit is in mechanical/N-5212."
        ),
        "formulas_latex": [
            r"p(t) = p_1 + (p_2 - p_1) \left( \frac{t}{t_f} \right)^{n_e}",
            r"p_m = p_1 + \frac{p_2 - p_1}{n_e + 1}",
            r"E_y = \frac{V_a p_m h_y}{3.6 \cdot 10^6 \eta_f}",
            r"C_e = E_y k_e, \quad C_c = \frac{C_f h_y}{t_f}, \quad C_y = C_e + C_c",
            r"t_b = t_f \left[ \frac{C_f (n_e + 1) \cdot 3.6 \cdot 10^6 \eta_f}{k_e V_a (p_2 - p_1) n_e t_f} \right]^{\frac{1}{n_e + 1}}",
            r"p_b = p (t_b)",
            r"C_b = C_y (t_b)",
        ],
    },
    "mechanical/N-5113": {
        "group": "air-conditioning-processes",
        "slug": "n-5113-unit-cross-section",
        "featured_case": "N-5113-V1",
        "guidance": ("Use this to lay a unit out. The pressure that its fan must give is in mechanical/Q-6109."),
        "formulas_latex": [
            r"A_n = \frac{V_a}{3600 \, v_d}",
            r"H_n = \frac{A_n}{B}",
            r"v = \frac{V_a}{3600 \, B H}",
            r"v_m = \max \frac{v}{f_i}",
            r"L_t = \sum l_i + 2 s_p",
            r"B_o = B + 2 s_p, \quad H_o = H + 2 s_p",
            r"a_q = A_n^{0.5}",
        ],
    },
    "mechanical/N-5114": {
        "group": "air-conditioning-processes",
        "slug": "n-5114-air-handler-pressure",
        "featured_case": "N-5114-V1",
        "guidance": (
            "Use this to order an air handling unit: it gives the external pressure and the total "
            "pressure of the fan. Find the losses of the ducts with mechanical/Q-6105."
        ),
        "formulas_latex": [
            r"\Delta p_{in} = \sum \Delta p_i",
            r"\Delta p_{ex} = \Delta p_s + \Delta p_r",
            r"p_t = (1 + m_p)(\Delta p_{in} + \Delta p_{ex})",
            r"p_e = p_t - \Delta p_{in}",
            r"s_{in} = \frac{\Delta p_{in}}{\Delta p_{in} + \Delta p_{ex}}",
            r"p_{st} = p_t - \frac{\rho v_f^2}{2}",
        ],
    },
    "mechanical/N-5116": {
        "group": "air-conditioning-processes",
        "slug": "n-5116-condensate-pipe",
        "featured_case": "N-5116-V1",
        "guidance": (
            "Use this to size the drain pipe of cooling coils. Give the air before and after the coil, or "
            "only the cooling load. For the trap at the drain pan use mechanical/N-5117."
        ),
        "formulas_latex": [
            r"M_w = \frac{\rho V (w_1 - w_2)}{1000} \ \text{or} \ g_w Q",
            r"\varphi = 2 \arccos(1 - 2 h_d)",
            r"A = \frac{d^2 (\varphi - \sin \varphi)}{8}, \quad R = \frac{d}{4} \left( 1 - \frac{\sin \varphi}{\varphi} \right)",
            r"M_d = 3.6 \cdot 10^6 \, \frac{A R^{2/3} \sqrt{i}}{n_m}",
            r"d_m = d \left( \frac{M_w}{M_d} \right)^{3/8}",
            r"v = \frac{R^{2/3} \sqrt{i}}{n_m}",
            r"u = \frac{M_w}{M_d}",
        ],
    },
    "mechanical/N-5117": {
        "group": "air-conditioning-processes",
        "slug": "n-5117-condensate-trap",
        "featured_case": "N-5117-V1",
        "guidance": (
            "Use this for the drain of every cooling coil. A pan on the suction side without a deep "
            "enough trap does not drain and floods the unit. Add a reserve, since the seal dries out and "
            "the filters get dirty."
        ),
        "formulas_latex": [
            r"h_p = \frac{|p_g|}{\rho g}, \quad \rho = 1000 \ \text{kg/m}^3, \ g = 9.80665 \ \text{m/s}^2",
            r"H_a = h_p + s_r \ (p_g < 0), \quad H_a = s_r \ (p_g \ge 0)",
            r"H_b = \frac{h_p}{2} + s_r \ (p_g < 0), \quad H_b = h_p + s_r \ (p_g \ge 0)",
            r"H_t = H_a + H_b",
        ],
    },
    "mechanical/N-5201": {
        "group": "air-conditioning-processes",
        "slug": "n-5201-heat-recovery-efficiency",
        "featured_case": "N-5201-V1",
        "guidance": (
            "Use this to check a heat exchanger or wheel on site from three measured states of air. "
            "Measure in steady operation with nearly equal flows. For the design from given efficiencies "
            "use mechanical/N-5202."
        ),
        "formulas_latex": [
            r"\eta_t = \frac{t_1 - t_2}{t_1 - t_3}",
            r"\eta_w = \frac{W_1 - W_2}{W_1 - W_3}",
            r"\eta_h = \frac{h_1 - h_2}{h_1 - h_3}",
            r"\Delta h = h_2 - h_1, \quad Q_f = m_f \, \Delta h",
        ],
    },
    "mechanical/N-5202": {
        "group": "air-conditioning-processes",
        "slug": "n-5202-exhaust-air-heat-recovery",
        "featured_case": "N-5202-V1",
        "guidance": (
            "Use this to size what is left for the coils behind a heat exchanger, and to see whether the "
            "exhaust air condenses or freezes. Run it for summer and winter. The efficiency counts on the "
            "side of the fresh air."
        ),
        "formulas_latex": [
            r"t_2 = t_1 - \eta_t (t_1 - t_3)",
            r"W_2 = W_1 - \eta_w (W_1 - W_3)",
            r"Q_f = m_f (h_2 - h_1)",
            r"\eta_h = \frac{h_1 - h_2}{h_1 - h_3}",
            r"Q_n = m_f (h_3 - h_2)",
            r"h_4 = h_3 - \frac{Q_f}{m_e}, \quad W_4 = W_3 - \frac{m_f}{m_e} (W_2 - W_1)",
            r"t_4 = t(h_4, W_4)",
        ],
    },
    "mechanical/N-5203": {
        "group": "air-conditioning-processes",
        "slug": "n-5203-recovery-net-saving",
        "featured_case": "N-5203-V1",
        "guidance": (
            "Use this to judge whether a heat recovery device pays off. Its efficiency at one point of "
            "operation is in mechanical/N-5202."
        ),
        "formulas_latex": [
            r"Q_w = \frac{V_a \rho_a \cdot 1.01 \, \eta_w G_w}{3600}",
            r"Q_u = \frac{V_a \rho_a \eta_u G_u}{3600}",
            r"P_x = \frac{V_a (\Delta p_1 + \Delta p_2)}{3.6 \cdot 10^6 \eta_f} + P_d",
            r"E_f = P_x h_y",
            r"E_s = \frac{Q_w}{COP_h} + \frac{Q_u}{COP_c}",
            r"E_n = E_s - E_f",
            r"r_e = \frac{Q_w + Q_u}{E_f}",
            r"\Delta t_b = \frac{3600 \, P_x COP_h}{V_a \rho_a \cdot 1.01 \, \eta_w}",
            r"C_y = E_n k_e, \quad n_y = \frac{C_i}{C_y}",
        ],
    },
    "mechanical/N-5204": {
        "group": "air-conditioning-processes",
        "slug": "n-5204-wheel-carry-over",
        "featured_case": "N-5204-V1",
        "guidance": (
            "Use this for the air a heat wheel carries from one side to the other. For the heat it "
            "recovers use mechanical/N-5201."
        ),
        "formulas_latex": [
            r"V_m = \frac{\pi D^2}{4} d \varepsilon",
            r"L_c = 60 V_m n \frac{180^\circ - \varphi}{360^\circ}",
            r"L_p = 60 V_m n \frac{\varphi}{360^\circ} + \eta_p L_c",
            r"L_t = (1 - \eta_p) L_c + L_l, \quad EATR = \frac{L_t}{L_s}",
        ],
    },
    "mechanical/N-5205": {
        "group": "air-conditioning-processes",
        "slug": "n-5205-run-around-coils",
        "featured_case": "N-5205-V1",
        "guidance": (
            "Use this for two coils joined by a loop of brine. For a wheel or a plate exchanger use mechanical/N-5202."
        ),
        "formulas_latex": [
            r"C_f = 1.006 \, m_f, \quad C_e = 1.006 \, m_e, \quad C_l = c_l m_l",
            r"\varepsilon = \frac{1 - \exp [-N (1 - r)]}{1 - r \exp [-N (1 - r)]} \ \text{for each coil}",
            r"N = \frac{U}{C_{min}}, \quad r = \frac{C_{min}}{C_{max}}",
            r"X = \frac{1}{\varepsilon_f \min (C_f, C_l)} + \frac{1}{\varepsilon_e \min (C_e, C_l)} - \frac{1}{C_l}",
            r"Q = \frac{|t_3 - t_1|}{X}",
            r"\eta_t = \frac{Q}{C_f |t_3 - t_1|}",
            r"t_2 = t_1 \pm \frac{Q}{C_f}, \quad t_4 = t_3 \mp \frac{Q}{C_e}",
            r"t_{lw} = t_1 \pm \frac{Q}{\varepsilon_f \min (C_f, C_l)}, \quad t_{lc} = t_3 \mp \frac{Q}{\varepsilon_e \min (C_e, C_l)}",
            r"\eta_b = \max \eta_t \ \text{over} \ m_l, \ \text{at} \ m_{lb}",
        ],
    },
    "mechanical/N-5206": {
        "group": "air-conditioning-processes",
        "slug": "n-5206-air-economizer",
        "featured_case": "N-5206-V1",
        "guidance": (
            "Use this for the hours of a weather file sorted into bins. The state behind the coil comes "
            "from mechanical/N-5003."
        ),
        "formulas_latex": [
            r"\text{open:} \ x_j = \frac{t_r - t_c}{t_r - t_j} \ \text{within} \ x_l \ \text{and} \ x_h, \ \text{or} \ x_h \ (t_j > t_c)",
            r"\text{closed:} \ x_j = x_l",
            r"h_m = x_j h_o + (1 - x_j) h_r, \quad W_m = x_j W_o + (1 - x_j) W_r",
            r"\text{wet:} \ q_j = m_s (h_m - h_c) \ (W_m > W_c)",
            r"\text{dry:} \ q_j = m_s (1.006 + 1.86 W_m)(t_m - t_c)",
            r"Q_b = \sum q_j h_j, \quad Q_a \ \text{the same with} \ x_j = x_l",
            r"Q_v = Q_a - Q_b, \quad s_v = \frac{Q_v}{Q_a}",
            r"E_v = \frac{Q_v}{COP_c}",
        ],
    },
    "mechanical/N-5207": {
        "group": "air-conditioning-processes",
        "slug": "n-5207-dedicated-outdoor-air",
        "featured_case": "N-5207-V1",
        "guidance": (
            "Use this when radiant ceilings, chilled beams or dry fan coils cool the room and the fresh "
            "air has to keep it dry. The lower the air flow per person, the drier the air must be. Check "
            "the ceilings with mechanical/N-7011."
        ),
        "formulas_latex": [
            r"m_f = \frac{V_f}{v_i}",
            r"W_s = W_i - \frac{m_w}{m_f}",
            r"W_{sat}(t_{dp}) = W_s",
            r"\varphi(t_c, W_s) = \varphi_c",
            r"Q_c = m_f (h_o - h_c)",
            r"m_k = m_f (W_o - W_s)",
            r"Q_a = m_f (1.006 + 1.86 \, W_s)(t_i - t_c)",
        ],
    },
    "mechanical/N-5208": {
        "group": "air-conditioning-processes",
        "slug": "n-5208-vav-terminal",
        "featured_case": "N-5208-V1",
        "guidance": (
            "Use this to choose a terminal and its set points. Give the fresh air need to see whether it "
            "rules the smallest flow, and the heat loss for the reheat coil."
        ),
        "formulas_latex": [
            r"V_{max} = \frac{3600 \, Q_s}{\rho c_p (t_n - t_s)}, \quad c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"V_f = \frac{V_o}{Y}",
            r"V_{min} = \max(k_m V_{max}, \ V_f)",
            r"k = \frac{V_{min}}{V_{max}}",
            r"Q_{min} = \frac{\rho c_p V_{min} (t_n - t_s)}{3600}",
            r"t_h = t_w + \frac{3600 \, Q_h}{\rho c_p V_{min}}",
            r"Q_r = \frac{\rho c_p V_{min} (t_h - t_s)}{3600}",
        ],
    },
    "mechanical/N-5209": {
        "group": "air-conditioning-processes",
        "slug": "n-5209-vav-terminal-reheat",
        "featured_case": "N-5209-V1",
        "guidance": ("Use this for a box with a reheat coil. For which criterion sets the flow use mechanical/N-5010."),
        "formulas_latex": [
            r"L_{min} = f_{min} L_d, \quad Q_{min} = \frac{\rho c_p L_{min} (t_i - t_p)}{3600}",
            r"L = \max \left( L_{min}, \ \frac{3600 \, Q}{\rho c_p (t_i - t_p)} \right)",
            r"Q_r = Q_{min} - Q",
            r"t_s = t_i - \frac{3600 \, Q}{\rho c_p L}",
        ],
    },
    "mechanical/N-5210": {
        "group": "air-conditioning-processes",
        "slug": "n-5210-static-pressure-reset",
        "featured_case": "N-5210-V1",
        "guidance": (
            "Use this for what resetting the static pressure saves. For the fan power itself use mechanical/N-5209."
        ),
        "formulas_latex": [
            r"p(x) = p_t + (p_d - p_t) x^2",
            r"P = \frac{L p}{3600 \cdot 1000 \cdot \eta}",
            r"P_f(x) = \frac{L_d x p_d}{3600 \cdot 1000 \cdot \eta}",
            r"P_r(x) = \frac{L_d x \, p(x)}{3600 \cdot 1000 \cdot \eta}",
        ],
    },
    "mechanical/N-5211": {
        "group": "air-conditioning-processes",
        "slug": "n-5211-specific-fan-power",
        "featured_case": "N-5211-V1",
        "guidance": (
            "Use this to check an air system against GB 50189 or the limit of another rule. Enter the "
            "external pressure of the air handling unit as the maker gives it. Lower pressure helps most: "
            "shorter ducts, larger filters and coils."
        ),
        "formulas_latex": [
            r"W_s = \frac{P_f}{3600 \, \eta_{CD} \eta_F}",
            r"N_f = W_s V_a, \quad E_f = N_f n_h",
            r"P_l = 3600 \, \eta_{CD} \eta_F W_l",
            r"u_W = \frac{W_s}{W_l}",
        ],
    },
    "mechanical/N-5212": {
        "group": "air-conditioning-processes",
        "slug": "n-5212-sfp-internal",
        "featured_case": "N-5212-V1",
        "guidance": (
            "Use this to check a unit against the European ecodesign limit. The pressure of the whole "
            "system is in mechanical/Q-6109."
        ),
        "formulas_latex": [
            r"SFP_i = \frac{\Delta p_1}{\eta_1} + \frac{\Delta p_2}{\eta_2}",
            r"E = 3000 (\eta_t - \eta_{tm}), \ \text{not below 0}; \quad \eta_{tm} = 0.73, \ \text{or} \ 0.68 \ \text{(run-around)}",
            r"F = 0, \ 150 \ \text{(medium missing)}, \ 190 \ \text{(fine missing)}, \ 340 \ \text{(both)}",
            r"\text{bidirectional:} \ SFP_l = 1100 + E - 150 \, q_n - F \ (q_n < 2), \ 800 + E - F",
            r"\text{run-around:} \ SFP_l = 1600 + E - 150 \, q_n - F \ (q_n < 2), \ 1300 + E - F",
            r"\text{unidirectional:} \ SFP_l = 230",
            r"\eta_{vu} = 0.062 \ln P_n + 0.42 \ (P_n \le 30 \ \text{kW}), \ 0.631",
            r"u = \frac{SFP_i}{SFP_l}",
        ],
    },
    "mechanical/N-5213": {
        "group": "air-conditioning-processes",
        "slug": "n-5213-ventilation-sec",
        "featured_case": "N-5213-V1",
        "guidance": (
            "Use this for the label figure of a home ventilation unit. For the heat its exchanger "
            "recovers use mechanical/N-5201."
        ),
        "formulas_latex": [
            r"SEC = t_a \, pef \, q_{net} \, MISC \cdot CTRL^x \, SPI - AHS + Q_{defr}",
            r"AHS = \frac{t_h \Delta T_h c_{air}}{\eta_h} \left[ q_{ref} - q_{net} CTRL \cdot MISC (1 - \eta_t) \right]",
            r"Q_{defr} = t_{defr} \Delta T_{defr} c_{air} q_{net} \, pef",
            r"Q_{defr} = 0 \ \text{unless the unit is bidirectional with a recuperative exchanger}",
            r"AEC = t_a q_{net} MISC \cdot CTRL^x \, SPI + Q_{defr}",
        ],
    },
    "mechanical/N-5214": {
        "group": "air-conditioning-processes",
        "slug": "n-5214-moisture-removal",
        "featured_case": "N-5214-V1",
        "guidance": (
            "Use this to compare dehumidifiers and wheels, and to find the energy of a season. The coil "
            "of a unit is in mechanical/N-5101."
        ),
        "formulas_latex": [
            r"m_w = 3600 \, m_a (W_1 - W_2)",
            r"P_t = P_1 + P_2 + P_3 + \frac{Q_h}{COP_h}",
            r"MRE = \frac{m_w}{P_t}",
            r"Q_t = m_a (h_1 - h_2)",
            r"Q_l = 2501 \, m_a (W_1 - W_2)",
            r"COP = \frac{Q_t}{P_t}, \quad COP_l = \frac{Q_l}{P_t}",
            r"E_y = \frac{M_w}{MRE}, \quad h_y = \frac{M_w}{m_w}",
        ],
    },
    "mechanical/N-6001": {
        "group": "room-air-distribution",
        "slug": "n-6001-round-jet",
        "featured_case": "N-6001-V1",
        "guidance": (
            "Use this for a round or square outlet or a nozzle that blows into open space at room "
            "temperature. For cold or warm air see mechanical/N-6003, along a ceiling mechanical/N-6005."
        ),
        "formulas_latex": [
            r"A_0 = \frac{\pi d_0^2}{4}",
            r"v_0 = v_s \ \text{or} \ \frac{V}{3600 A_0}",
            r"v_x = \frac{7.41 \, v_0 \sqrt{A_0}}{x}",
            r"v_r = \frac{v_x}{(1 + 57.5 \, r^2 / x^2)^2}",
            r"n_x = \frac{0.405 \, x}{\sqrt{A_0}}, \quad V_x = 3600 \, n_x v_0 A_0",
            r"X = \frac{7.41 \, v_0 \sqrt{A_0}}{v_e}",
            r"s_X = \frac{X}{L}",
        ],
    },
    "mechanical/N-6002": {
        "group": "room-air-distribution",
        "slug": "n-6002-slot-jet",
        "featured_case": "N-6002-V1",
        "guidance": (
            "Use this for long slots and linear diffusers that blow into open space. Give the flow per "
            "metre of slot or the velocity in the slot."
        ),
        "formulas_latex": [
            r"v_0 = v_s \ \text{or} \ \frac{q}{b}",
            r"v_x = 2.40 \, v_0 \sqrt{\frac{b}{x}}",
            r"v_y = v_x \left[ 1 - \tanh^2 \left( 7.67 \frac{y}{x} \right) \right]",
            r"n_x = \frac{2 \cdot 2.40}{7.67} \sqrt{\frac{x}{b}}, \quad q_x = n_x v_0 b",
            r"X = b \left( \frac{2.40 \, v_0}{v_e} \right)^2",
            r"s_X = \frac{X}{L}",
        ],
    },
    "mechanical/N-6003": {
        "group": "room-air-distribution",
        "slug": "n-6003-jet-trajectory",
        "featured_case": "N-6003-V1",
        "guidance": (
            "Use this for nozzles and grilles that blow cold or warm air through a hall: how far it gets "
            "and how much it drops. Give the outlet height to find where a cold jet reaches the occupied "
            "zone."
        ),
        "formulas_latex": [
            r"v_0 = v_s \ \text{or} \ \frac{V}{3600 A_0}",
            r"Ar_0 = \frac{g \, |t_s - t_r| \sqrt{A_0}}{(t_r + 273.15) \, v_0^2}",
            r"z_b = 0.47 \, \frac{K_2}{K_1^2} \, Ar_0 \sqrt{A_0} \left( \frac{x}{\sqrt{A_0}} \right)^3",
            r"z = x \tan \alpha_0 \mp z_b \quad (\text{cold} \ -, \ \text{warm} \ +)",
            r"v_x = \frac{v_0 K_1 \sqrt{A_0}}{x} \le v_0",
            r"t_x = t_r + (t_s - t_r) \frac{K_2 \sqrt{A_0}}{x}",
            r"z_K = \frac{0.02 \, |t_s - t_r| \, A_0}{\sqrt{2} \, K_1 v_0^2} \left( \frac{x}{\sqrt{A_0}} \right)^3",
            r"h_x = h_0 + z",
            r"h_z = h_0 + x_z \tan \alpha_0 - 0.47 \, \frac{K_2}{K_1^2} \, Ar_0 \sqrt{A_0} \left( \frac{x_z}{\sqrt{A_0}} \right)^3",
        ],
    },
    "mechanical/N-6004": {
        "group": "room-air-distribution",
        "slug": "n-6004-attached-length",
        "featured_case": "N-6004-V1",
        "guidance": (
            "Use this to see whether cold air stays at the ceiling long enough. Take the constants of the "
            "outlet along a ceiling from its maker. The jet should stay attached for about 60 % of the "
            "room."
        ),
        "formulas_latex": [
            r"v_0 = v_s \ \text{or} \ \frac{V}{3600 A_0}, \quad a = \sqrt{A_0} \ \text{or} \ b",
            r"Ar_0 = \frac{g \, |t_s - t_r| \, a}{(t_r + 273.15) \, v_0^2}",
            r"\text{compact:} \ x_s = \frac{0.55 \, K_1 \sqrt{A_0}}{\sqrt{K_2 Ar_0}}",
            r"\text{radial:} \ x_s = \frac{0.45 \, K_1 \sqrt{A_0}}{\sqrt{K_2 Ar_0}}",
            r"\text{linear:} \ x_s = \frac{0.4 \, K_1^{4/3} \, b}{(K_2 Ar_0)^{2/3}}",
            r"s_L = \frac{x_s}{L}",
            r"v_n = v_0 \frac{0.6}{s_L} \ \ \text{or} \ \ v_0 \left( \frac{0.6}{s_L} \right)^{3/4} \text{(slot)}",
        ],
    },
    "mechanical/N-6005": {
        "group": "room-air-distribution",
        "slug": "n-6005-side-wall-outlets",
        "featured_case": "N-6005-V1",
        "guidance": (
            "Use this to choose the number of side wall grilles. Take the velocity constant along the "
            "ceiling from the maker. Then check with mechanical/N-6004 that the cold jet stays at the "
            "ceiling."
        ),
        "formulas_latex": [
            r"v_0 = \frac{V}{3600 \, n A_0}",
            r"v_L = \frac{K_a v_0 \sqrt{A_0}}{L}",
            r"v_z = k_r v_L",
            r"X = \frac{K_a v_0 \sqrt{A_0}}{v_e}, \quad s_X = \frac{X}{L}",
            r"n_m = \left\lceil \frac{k_r K_a V}{3600 \sqrt{A_0} \, L \, v_a} \right\rceil",
            r"\Delta t_L = \Delta t_0 \frac{v_L}{v_0}",
        ],
    },
    "mechanical/N-6006": {
        "group": "room-air-distribution",
        "slug": "n-6006-ceiling-diffusers",
        "featured_case": "N-6006-V1",
        "guidance": (
            "Use this to choose the number of ceiling diffusers. The jet goes along the ceiling and then "
            "down to the head height; its velocity there must be low enough."
        ),
        "formulas_latex": [
            r"v_0 = \frac{V}{3600 \, n A_0}",
            r"x_z = l + H - h_z",
            r"v_z = \frac{K_r v_0 \sqrt{A_0}}{x_z}",
            r"X = \frac{K_r v_0 \sqrt{A_0}}{v_a}",
            r"n_m = \left\lceil \frac{K_r V}{3600 \sqrt{A_0} \, x_z v_a} \right\rceil",
            r"q_f = \frac{V}{3.6 \, A_f}",
            r"N = \frac{V}{A_f H}",
        ],
    },
    "mechanical/N-6008": {
        "group": "room-air-distribution",
        "slug": "n-6008-perforated-plate",
        "featured_case": "N-6008-V1",
        "guidance": (
            "Use this for a perforated plate or a perforated ceiling. For a plain grille use mechanical/N-6001."
        ),
        "formulas_latex": [
            r"A_0 = \frac{L}{3600 v_0}, \quad n = \frac{A_0}{\pi d^2 / 4}",
            r"f = \frac{A_0}{A_p}, \quad s = \sqrt{\frac{A_p}{n}}",
            r"\Delta p = \frac{\rho v_0^2}{2 \mu^2}",
            r"v_x = \frac{6.2 v_0 \sqrt{a}}{x}",
        ],
    },
    "mechanical/N-6009": {
        "group": "room-air-distribution",
        "slug": "n-6009-vertical-jet",
        "featured_case": "N-6009-V1",
        "guidance": (
            "Use this for warm air blown down in a high hall, or cold air blown up from the floor. The "
            "reach must go well past the height of people."
        ),
        "formulas_latex": [
            r"v_0 = v_s \ \text{or} \ \frac{V}{3600 A_0}, \quad a = \sqrt{A_0} \ \text{or} \ b",
            r"Ar_0 = \frac{g \, |t_s - t_r| \, a}{(t_r + 273.15) \, v_0^2}",
            r"\text{compact:} \ K_n = \left[ 1 \pm 2.5 \, \frac{K_2}{K_1^2} \, Ar_0 \left( \frac{y}{\sqrt{A_0}} \right)^2 \right]^{1/3}",
            r"\text{slot:} \ K_n = \left[ 1 \pm 1.8 \, \frac{K_2}{K_1^2} \, Ar_0 \left( \frac{y}{b} \right)^{3/2} \right]^{1/3}",
            r"v_y = \frac{v_0 K_1 K_n \sqrt{A_0}}{y} \ \ \text{or} \ \ v_0 K_1 K_n \sqrt{\frac{b}{y}}",
            r"t_y = t_r + (t_s - t_r) \frac{K_2 \sqrt{A_0}}{K_n \, y} \ \ \text{or} \ \ t_r + (t_s - t_r) \frac{K_2}{K_n} \sqrt{\frac{b}{y}}",
            r"y_m = y(K_n = 0)",
        ],
    },
    "mechanical/N-6101": {
        "group": "room-air-distribution",
        "slug": "n-6101-effective-draft-temperature",
        "featured_case": "N-6101-V1",
        "guidance": (
            "Use this for one point: is it too cool, too warm or draughty? For a whole room with many "
            "points use mechanical/N-6102. For the share of persons bothered by draught use "
            "mechanical/N-1106."
        ),
        "formulas_latex": [
            r"\theta_v = -8.0 \, (v_x - 0.15)",
            r"\theta = (t_x - t_c) + \theta_v",
            r"c_x = 1 \ \text{if} \ -1.7 \le \theta \le 1.1 \ \text{K and} \ v_x < 0.35 \ \text{m/s}",
            r"v_m = 0.15 + \frac{t_x - t_c + 1.7}{8.0} \le 0.35 \ \text{m/s}",
        ],
    },
    "mechanical/N-6102": {
        "group": "room-air-distribution",
        "slug": "n-6102-air-diffusion-index",
        "featured_case": "N-6102-V1",
        "guidance": (
            "Use this after measuring or simulating temperature and velocity at many points in the "
            "occupied zone. 80 % or more is good."
        ),
        "formulas_latex": [
            r"\theta_i = (t_x - t_c) - 8.0 \, (v_x - 0.15), \quad t_c = t_r \ \text{or} \ t_m",
            r"-1.7 \le \theta_i \le 1.1 \ \text{K and} \ v_x < 0.35 \ \text{m/s}",
            r"ADPI = 100 \, \frac{N_c}{N_t}",
            r"t_m = \frac{\sum t_x}{N_t}, \quad v_m = \frac{\sum v_x}{N_t}",
        ],
    },
    "mechanical/N-6103": {
        "group": "room-air-distribution",
        "slug": "n-6103-ventilation-effectiveness",
        "featured_case": "N-6103-V1",
        "guidance": (
            "Use this to judge how well the air of a room is used. Give concentrations, temperatures or "
            "the age of the air; each group gives its own index."
        ),
        "formulas_latex": [
            r"\varepsilon_c = \frac{c_R - c_0}{c_z - c_0}",
            r"\varepsilon_t = \frac{t_e - t_s}{t_z - t_s}",
            r"\tau_n = \frac{60 \, V_r}{V}, \quad N = \frac{V}{V_r}",
            r"\varepsilon_a = \frac{\tau_n}{2 \tau_m}",
        ],
    },
    "mechanical/N-6104": {
        "group": "room-air-distribution",
        "slug": "n-6104-supply-temperature-difference",
        "featured_case": "N-6104-V1",
        "guidance": (
            "Use this for the first estimate of the supply air of a room in China. Leave out the "
            "difference to use the largest recommended one. The full state of the supply air comes from "
            "mechanical/N-5001."
        ),
        "formulas_latex": [
            r"\Delta t_{min}, \ \Delta t_{max} \ \text{(clause 7.4.10)}",
            r"\Delta t_s = \Delta t_g \ \text{or} \ \Delta t_{max}",
            r"V = \frac{3600 \, Q_s}{\rho c_p \Delta t_s}, \quad c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"t_s = t_n - \Delta t_s",
            r"N = \frac{V}{V_r}",
        ],
    },
    "mechanical/N-6105": {
        "group": "room-air-distribution",
        "slug": "n-6105-return-grille",
        "featured_case": "N-6105-V1",
        "guidance": (
            "Use this to size a return grille, or to check one. The velocity in front falls so fast that "
            "a return grille hardly moves the air of the room."
        ),
        "formulas_latex": [
            r"v_{max} \ \text{(clause 7.4.13)}",
            r"A_n = \frac{V}{3600 \, v_{max}}",
            r"v_g = \frac{V}{3600 \, A_g}",
            r"v_x = \frac{V}{3600 \, (A_g + 2 \pi x^2)}",
            r"x_c = \sqrt{\frac{V / (3600 \cdot 0.25) - A_g}{2 \pi}}",
        ],
    },
    "mechanical/N-6106": {
        "group": "room-air-distribution",
        "slug": "n-6106-outlet-velocity",
        "featured_case": "N-6106-V1",
        "guidance": ("Use this for the size of a grille or a louver. For the jet it throws use mechanical/N-6001."),
        "formulas_latex": [
            r"A_f = k A",
            r"v_f = \frac{L}{3600 \, A_f}, \quad v_a = \frac{L}{3600 \, A}",
            r"A_{min} = \frac{L}{3600 \, k \, v_{max}}",
        ],
    },
    "mechanical/N-6107": {
        "group": "room-air-distribution",
        "slug": "n-6107-displacement-ventilation",
        "featured_case": "N-6107-V1",
        "guidance": (
            "Use this to find the supply air that keeps the zone of people clean. List persons and "
            "machines with the heat they give to the air. For one plume see mechanical/N-6111."
        ),
        "formulas_latex": [
            r"V = 3600 \sum n_j \cdot 0.006 \, \Phi_j^{1/3} (h_s - h_j + y_j)^{5/3}",
            r"q_f = \frac{V}{A_f}",
            r"N = \frac{V}{A_f H}",
            r"q_s = \frac{1000 \, Q_s}{A_f}",
            r"t_e = t_s + \frac{3600 \, Q_s}{\rho c_p V}, \quad c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"PD = \frac{100}{1 + \exp(5.76 - 0.856 \, \Delta t_v)}",
        ],
    },
    "mechanical/N-6108": {
        "group": "room-air-distribution",
        "slug": "n-6108-underfloor-supply",
        "featured_case": "N-6108-V1",
        "guidance": (
            "Use this for rooms with a raised floor as air plenum. Split the sensible load into the "
            "occupied zone and the space above it."
        ),
        "formulas_latex": [
            r"V = \frac{3.6 \, Q_z}{c_p \rho (t_n - t_o)}, \quad c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"t_h = t_n + \frac{3.6 \, Q_f}{c_p \rho V}",
            r"\Delta t_p = g_p l_p",
            r"t_p = t_o - \Delta t_p",
            r"q_f = \frac{V}{A_f}",
        ],
    },
    "mechanical/N-6109": {
        "group": "room-air-distribution",
        "slug": "n-6109-air-curtain-momentum",
        "featured_case": "N-6109-V1",
        "guidance": (
            "Use this for the jet an air curtain has to blow. For the air that crosses an open door use "
            "mechanical/N-3204."
        ),
        "formulas_latex": [
            r"\Delta p(y) = (\rho_w - \rho_n) g (y - y_0) + p_w",
            r"F = \int_0^H |\Delta p(y)| \, \mathrm{d}y",
            r"J = \rho_j b v_0^2",
            r"v_r = \sqrt{\frac{k F}{\rho_j b}}",
            r"L = 3600 \, b \, B \, v_0",
        ],
    },
    "mechanical/N-6110": {
        "group": "room-air-distribution",
        "slug": "n-6110-cold-downdraught",
        "featured_case": "N-6110-V1",
        "guidance": (
            "Use this for high glass walls in winter: is it draughty near the floor, and how far from the "
            "glass? Take the surface temperature from mechanical/H-7202 or a window calculation."
        ),
        "formulas_latex": [
            r"\Delta t_w = t_r - t_w",
            r"x < 0.4 \ \text{m:} \ v_x = 0.055 \sqrt{H \Delta t_w}",
            r"0.4 \le x \le 2 \ \text{m:} \ v_x = \frac{0.095 \sqrt{H \Delta t_w}}{x + 1.32}",
            r"x > 2 \ \text{m:} \ v_x = 0.028 \sqrt{H \Delta t_w}",
            r"t_x = t_r - (0.30 - 0.034 \, x) \, \Delta t_w",
            r"H_m = H \left( \frac{v_a}{v_x} \right)^2",
            r"Gr = \frac{g \, \Delta t_w H^3}{(t_r + 273.15) \, \nu^2}, \ \nu = 15 \cdot 10^{-6} \ \text{m}^2/\text{s}",
        ],
    },
    "mechanical/N-6111": {
        "group": "room-air-distribution",
        "slug": "n-6111-thermal-plume",
        "featured_case": "N-6111-V1",
        "guidance": (
            "Use this for the warm air above a person, a machine or a cooker, for example to size a hood "
            "or an air layer. For fires use mechanical/N-4007."
        ),
        "formulas_latex": [
            r"y_v = y_0 \ \text{or} \ 2d",
            r"V_y = 3600 \, C N^{1/3} \Phi_k^{1/3} (y + y_v)^{5/3}, \quad C = 0.006, \ 0.0032, \ 0.002",
            r"\Delta t_m = \frac{3.6 \, N \Phi_k}{\rho c_p V_y}, \quad c_p = 1.01 \ \text{kJ/(kg·K)}",
            r"y_t = 0.74 \, \Phi_k^{1/4} g_t^{-3/8} - y_v",
            r"y_m = 0.98 \, \Phi_k^{1/4} g_t^{-3/8} - y_v",
        ],
    },
    "mechanical/N-6201": {
        "group": "room-air-distribution",
        "slug": "n-6201-duct-velocity",
        "featured_case": "N-6201-V1",
        "guidance": (
            "Use this for the first size of a duct. Then find the pressure loss with mechanical/Q-6105 "
            "and go to a standard size."
        ),
        "formulas_latex": [
            r"v_l, \ v_h, \ v_{max} \ \text{(table 6.6.3)}",
            r"A_{min} = \frac{V}{3600 \, v_{max}}",
            r"A_r = \frac{V}{3600 \, v_h}, \quad D_r = \sqrt{\frac{4 A_r}{\pi}}",
            r"v = \frac{V}{3600 \, a b} \ \ \text{or} \ \ \frac{4V}{3600 \, \pi D^2}",
            r"a_r = \frac{A_r}{b}",
            r"r_s = \frac{\max(a, b)}{\min(a, b)}",
        ],
    },
    "mechanical/N-6202": {
        "group": "room-air-distribution",
        "slug": "n-6202-duct-leakage-gb",
        "featured_case": "N-6202-V1",
        "guidance": (
            "Use this for projects in China: how much may the ducts leak, and does the test pass? For "
            "European and American classes use mechanical/Q-6107."
        ),
        "formulas_latex": [
            r"C_L = 0.1056, \ 0.0352, \ 0.0117",
            r"L_a = f \, C_L \, p_w^{0.65}, \quad f = 1 \ \text{or} \ 0.5",
            r"Q_a = L_a A_d",
            r"\eta_L = \frac{Q_m}{Q_a}",
            r"s_V = \frac{Q_a}{V}",
        ],
    },
    "mechanical/N-6203": {
        "group": "room-air-distribution",
        "slug": "n-6203-duct-insulation-condensation",
        "featured_case": "N-6203-V1",
        "guidance": (
            "Use this for the insulation a cold duct needs. For the heat a duct gains through a warm "
            "space use heat/H-3108."
        ),
        "formulas_latex": [
            r"q = \frac{t_a - t_d}{\delta / \lambda + 1 / \alpha}",
            r"t_s = t_a - \frac{q}{\alpha}",
            r"\delta_{min} = \frac{\lambda}{\alpha} \left( \frac{t_a - t_d}{t_a - t_{dp} - \Delta t} - 1 \right)",
        ],
    },
    "mechanical/N-6204": {
        "group": "room-air-distribution",
        "slug": "n-6204-fabric-duct",
        "featured_case": "N-6204-V1",
        "guidance": (
            "Use this for a fabric duct that sends air out of its holes. For a metal duct with diffusers "
            "use mechanical/N-6201."
        ),
        "formulas_latex": [
            r"v_0 = \mu \sqrt{\frac{2 p_s}{\rho}}, \quad A_0 = \frac{L}{3600 v_0}",
            r"n = \frac{A_0}{\pi d^2 / 4}, \quad s = \frac{1000 \, m \, l}{n}",
            r"p_e = p_s + \frac{\rho v_d^2}{2}, \quad k_e = \sqrt{\frac{p_e}{p_s}}",
            r"x = \frac{6.2 v_0 \sqrt{\pi d^2 / 4}}{0.5}",
        ],
    },
    "mechanical/N-7001": {
        "group": "heating-cooling-terminals",
        "slug": "n-7001-radiator-area",
        "featured_case": "N-7001-V1",
        "guidance": (
            "Use this for sectional radiators with a known coefficient of heat transfer. The coefficient "
            "rises with the difference of temperature, so take the one for your water. For radiators with "
            "a rating in watts go to mechanical/N-7002."
        ),
        "formulas_latex": [
            r"F = \frac{Q \, \beta_1 \beta_2 \beta_3}{K (t_p - t_n)}",
            r"n_x = \frac{F}{f_1}",
            r"n = \lfloor n_x \rfloor \ \text{if} \ 1 - \frac{\lfloor n_x \rfloor}{n_x} < x_r, \ \text{otherwise} \ \lceil n_x \rceil",
            r"u_n = \frac{n}{n_x}",
        ],
    },
    "mechanical/N-7002": {
        "group": "heating-cooling-terminals",
        "slug": "n-7002-radiator-output",
        "featured_case": "N-7002-V1",
        "guidance": (
            "Use this when an existing radiator gets cooler water, for example from a heat pump, or to "
            "turn a rating at 50 K into one at 44.5 K. The exponent comes with the test report of the "
            "radiator."
        ),
        "formulas_latex": [
            r"\Delta T = \frac{t_f + t_r}{2} - t_n \quad \text{(arithmetic)}",
            r"\Delta T = \frac{t_f - t_r}{\ln \frac{t_f - t_n}{t_r - t_n}} \quad \text{(logarithmic)}",
            r"f_Q = \left( \frac{\Delta T}{\Delta T_N} \right)^n",
            r"Q = f_Q Q_N",
            r"Q_{Nn} = \frac{Q_n}{f_Q}, \quad u_Q = \frac{Q}{Q_n}",
        ],
    },
    "mechanical/N-7003": {
        "group": "heating-cooling-terminals",
        "slug": "n-7003-radiator-water-flow",
        "featured_case": "N-7003-V1",
        "guidance": (
            "Use this to balance a heating system or to see what a throttled valve does to the return "
            "temperature. A low return needs a large radiator or a small flow."
        ),
        "formulas_latex": [
            r"Q = Q_N \left( \frac{\Delta T}{\Delta T_N} \right)^n",
            r"Q = \frac{G_w}{3600} \cdot 4187 \, (t_f - t_r)",
            r"\begin{gathered} \Delta T = \frac{t_f - t_r}{\ln \frac{t_f - t_n}{t_r - t_n}} \\ \text{or} \quad \Delta T = \frac{t_f + t_r}{2} - t_n \end{gathered}",
            r"Q_{max} = Q_N \left( \frac{t_f - t_n}{\Delta T_N} \right)^n",
        ],
    },
    "mechanical/N-7004": {
        "group": "heating-cooling-terminals",
        "slug": "n-7004-radiant-surface-heat",
        "featured_case": "N-7004-V1",
        "guidance": (
            "Use this for the heat of a floor, ceiling or wall with pipes from its surface temperature, "
            "or the other way round. Cold windows and outer walls lower the mean temperature of the other "
            "surfaces and raise the radiation."
        ),
        "formulas_latex": [
            r"q = q_f + q_d",
            r"q_f = 5 \cdot 10^{-8} [(t_{pj} + 273)^4 - (t_{fj} + 273)^4]",
            r"q_d = 0.134 (t_{pj} - t_n)^{1.25} \quad \text{(heated ceiling)}",
            r"\begin{gathered} q_d = 2.13 |t_{pj} - t_n|^{0.31} (t_{pj} - t_n) \\ \text{(heated floor, cooled ceiling)} \end{gathered}",
            r"q_d = 1.78 |t_{pj} - t_n|^{0.32} (t_{pj} - t_n) \quad \text{(wall)}",
            r"q_d = -0.87 (t_n - t_{pj})^{1.25} \quad \text{(cooled floor)}",
            r"\alpha_t = \frac{q}{t_{pj} - t_n}",
        ],
    },
    "mechanical/N-7006": {
        "group": "heating-cooling-terminals",
        "slug": "n-7006-floor-heating-demand",
        "featured_case": "N-7006-V1",
        "guidance": (
            "Use this first when planning floor heating, room by room. When the floor would be too warm, "
            "the extra heat tells how large a second heater must be. Go on with mechanical/N-7008 for the "
            "pipes."
        ),
        "formulas_latex": [
            r"Q_1 = Q - Q_2",
            r"q_1 = \frac{\beta Q_1}{F_r}",
            r"t_{pj} = t_n + 9.82 \left( \frac{q_1}{100} \right)^{0.969} \quad \text{(heated floor)}",
            r"t_{pj} = t_n - 0.171 \, q_1^{0.989} \quad \text{(cooled floor)}",
            r"t_{pj} = t_n - 0.175 \, q_1^{0.976} \quad \text{(cooled ceiling)}",
            r"\begin{gathered} t_{lim} = 29 \ ^\circ\text{C (regular stay)}, \ 32 \ ^\circ\text{C (short stay)} \\ t_{lim} = 42 \ ^\circ\text{C (nobody)} \end{gathered}",
            r"q_m = 100 \left( \frac{t_{lim} - t_n}{9.82} \right)^{1/0.969}",
            r"Q_x = \max \left( Q_1 - \frac{q_m F_r}{\beta}, \ 0 \right)",
        ],
    },
    "mechanical/N-7008": {
        "group": "heating-cooling-terminals",
        "slug": "n-7008-floor-heating-loops",
        "featured_case": "N-7008-V1",
        "guidance": (
            "Use this after the heat per area is known, to order pipe and choose the manifold. Loops of "
            "nearly the same length are easier to balance. A smaller drop of temperature gives a faster "
            "flow."
        ),
        "formulas_latex": [
            r"n_l = \left\lceil \frac{F_r}{s_p (l_{max} - l_a)} \right\rceil",
            r"l_1 = \frac{F_r}{n_l s_p} + l_a",
            r"L_t = n_l l_1",
            r"Q_t = F_r (q + q_u)",
            r"G = \frac{3600 \, Q_t}{4187 \, \Delta t}",
            r"v = \frac{4 \, G}{3600 \cdot 995 \, \pi d_i^2 n_l}",
        ],
    },
    "mechanical/N-7009": {
        "group": "hydronic-systems",
        "slug": "n-7009-plastic-pipe-friction",
        "featured_case": "N-7009-V1",
        "guidance": (
            "Use this for floor heating loops and other small heating pipes. For the length of the loops "
            "use mechanical/N-7008, for steel pipes of chilled water mechanical/N-7102."
        ),
        "formulas_latex": [
            r"d_c = d_n \ \text{or} \ 0.5 \, (2 d_w + \Delta d_w - 4 \delta - 2 \Delta \delta)",
            r"v = \frac{4G}{3600 \, \pi d_c^2}, \quad Re = \frac{d_c v}{\mu_t}",
            r"b = 1 + \frac{\lg Re}{\lg(500 \, d_c / k_d)} \le 2, \quad k_d = 10^{-5} \ \text{m}",
            r"\lambda = \left\{ \frac{0.5}{\lg(3.7 \, d_c / k_d)} \left[ \frac{b}{2} + \frac{1.312 (2 - b) \lg(3.7 \, d_c / k_d)}{\lg Re - 1} \right] \right\}^2",
            r"\text{copper:} \ \frac{1}{\sqrt{\lambda}} = -2 \lg \left( \frac{2.51}{Re \sqrt{\lambda}} + \frac{K}{3.72 \, d_c} \right)",
            r"R = \frac{\lambda \rho v^2}{2 d_c}",
            r"\Delta P_j = \zeta \frac{\rho v^2}{2}, \quad \Delta P = R \, l + \Delta P_j",
        ],
    },
    "mechanical/N-7010": {
        "group": "heating-cooling-terminals",
        "slug": "n-7010-heating-cable",
        "featured_case": "N-7010-V1",
        "guidance": (
            "Use this for an electric cable in a floor. For the heat the floor gives off use mechanical/N-7001."
        ),
        "formulas_latex": [
            r"L \ge \frac{(1 + \delta) \beta \, Q_1}{P_x}",
            r"S \approx 1000 \, \frac{F_r}{L}",
            r"P = L \, P_x",
            r"I = \frac{P}{U}",
        ],
    },
    "mechanical/N-7011": {
        "group": "heating-cooling-terminals",
        "slug": "n-7011-radiant-cooling-dew-point",
        "featured_case": "N-7011-V1",
        "guidance": (
            "Use this for chilled ceilings, cooled floors and dry fan coils, at the most humid state that "
            "the room may reach. Colder water needs drier air, see mechanical/N-5207."
        ),
        "formulas_latex": [
            r"W_{sat}(t_{dp}) = W_i",
            r"t_{sm} = t_{dp} + \Delta t_m",
            r"t_{wm} = t_{sm} - \alpha_t R_w (t_i - t_{sm})",
            r"q_m = \alpha_t (t_i - t_{sm})",
            r"t_s = \frac{t_{wg} + \alpha_t R_w t_i}{1 + \alpha_t R_w}",
            r"\Delta t_r = t_s - t_{dp}",
        ],
    },
    "mechanical/N-7012": {
        "group": "heating-cooling-terminals",
        "slug": "n-7012-ceiling-radiant-panel",
        "featured_case": "N-7012-V1",
        "guidance": ("Use this for hot water panels under a roof. For a radiant floor use mechanical/N-7001."),
        "formulas_latex": [
            r"k_a: 1 \ (0°), \ 1.022 \ (10°), \ 1.043 \ (20°), \ 1.066 \ (30°), \ 1.088 \ (40°)",
            r"Q_e = k_a Q_m, \quad \text{divided by } 1.18 \text{ below the least flow}",
            r"n = \lceil Q / Q_e \rceil",
            r"t_{pj} = \frac{t_g + t_h}{2}",
            r"G = \frac{Q}{1.163 (t_g - t_h)}",
            r"x_p = \frac{n A_p}{A_c}",
        ],
    },
    "mechanical/N-7013": {
        "group": "heating-cooling-terminals",
        "slug": "n-7013-unit-heater-layout",
        "featured_case": "N-7013-V1",
        "guidance": ("Use this for small hung unit heaters. For the jet of a grille use mechanical/N-6001."),
        "formulas_latex": [
            r"\frac{Q}{Q_m} = \frac{t_p - t_n}{t_p - 15 \ \text{°C}}",
            r"n_q = \lceil Q_r / Q \rceil, \quad n_v = \lceil 1.5 \, V / L \rceil",
            r"n = \max(n_q, \ n_v)",
            r"\Delta t = \frac{Q}{\rho c_p L / 3600}, \quad t_s = t_n + \Delta t",
            r"X = 11.3 \, V_o D",
        ],
    },
    "mechanical/N-7101": {
        "group": "hydronic-systems",
        "slug": "n-7101-water-flow",
        "featured_case": "N-7101-V1",
        "guidance": (
            "Use this for each pipe section of a chilled or heating water system. Then find the pipe with "
            "mechanical/N-7102."
        ),
        "formulas_latex": [
            r"G_s = \sum \frac{n_j Q_j}{1.163 \, \Delta t_j}",
            r"G = \min(G_s, \ G_p)",
            r"Q = \sum n_j Q_j",
            r"\Delta t = \frac{Q}{1.163 \, G_s}",
            r"M = \frac{G}{3.6}",
            r"k_G = \frac{G}{G_s}",
        ],
    },
    "mechanical/N-7102": {
        "group": "hydronic-systems",
        "slug": "n-7102-water-pipe-size",
        "featured_case": "N-7102-V1",
        "guidance": (
            "Use this for steel pipes of chilled and cooling water. Take the water flow from "
            "mechanical/N-7101 and check the loops with mechanical/N-7106."
        ),
        "formulas_latex": [
            r"R = 105000 \, C_h^{-1.85} d_j^{-4.87} q^{1.85}, \quad q = \frac{G}{3600}",
            r"C_h = 120 \ \text{(closed)}, \ 100 \ \text{(open)}",
            r"d_1 = d(R_1), \quad d_2 = d(R_2)",
            r"v = \frac{4q}{\pi d_j^2}",
            r"\Delta P = \frac{R \, l}{1000}",
        ],
    },
    "mechanical/N-7103": {
        "group": "hydronic-systems",
        "slug": "n-7103-gravity-head",
        "featured_case": "N-7103-V1",
        "guidance": (
            "Use this for two-pipe systems over several storeys, and for natural circulation. Then "
            "compare the loops with mechanical/N-7104."
        ),
        "formulas_latex": [
            r"p_g = h \, (\rho_h - \rho_g) \, g",
            r"H_g = \frac{2}{3} \, p_g",
            r"s_g = \frac{H_g}{1000 \, \Delta P}",
            r"g = 9.81 \ \text{m/s}^2",
        ],
    },
    "mechanical/N-7104": {
        "group": "hydronic-systems",
        "slug": "n-7104-loop-balance",
        "featured_case": "N-7104-V1",
        "guidance": (
            "Use this after the pressure losses of the loops are known. mechanical/N-7106 finds them from "
            "the pipe sections; mechanical/N-7107 gives the balancing valve."
        ),
        "formulas_latex": [
            r"\Delta P_{max} = \max \Delta P_i, \quad \Delta P_{min} = \min \Delta P_i",
            r"x_m = 100 \, \frac{\Delta P_{max} - \Delta P_{min}}{\Delta P_{max}}",
            r"\Delta P_x = \Delta P_{max} - \Delta P_{min}",
            r"x_G = 100 \left( \sqrt{\frac{\Delta P_{max}}{\Delta P_{min}}} - 1 \right)",
            r"n_x: \ 100 \left( 1 - \frac{\Delta P_i}{\Delta P_{max}} \right) > x_a",
            r"u = \frac{x_m}{x_a}",
        ],
    },
    "mechanical/N-7105": {
        "group": "hydronic-systems",
        "slug": "n-7105-single-pipe-riser",
        "featured_case": "N-7105-V1",
        "guidance": (
            "Use this for radiators one after another on a riser. For the curve of the whole system use "
            "mechanical/N-7207."
        ),
        "formulas_latex": [
            r"G = \frac{Q}{1.163 (t_g - t_h)}",
            r"t_{i+1} = t_i - \frac{Q_i}{1.163 \, G}",
            r"\Delta t_i = \frac{t_i + t_{i+1}}{2} - t_{n,i}",
            r"f_i = \left( \frac{\Delta t_0}{\Delta t_i} \right)^{1 + b}",
            r"f = \frac{\sum f_i Q_i}{\sum Q_i}",
        ],
    },
    "mechanical/N-7106": {
        "group": "hydronic-systems",
        "slug": "n-7106-index-loop",
        "featured_case": "N-7106-V1",
        "guidance": (
            "Use this for a main with several branches. Give the loss of each section at design flow, in "
            "the order in which the supply water reaches the branches."
        ),
        "formulas_latex": [
            r"\text{direct:} \ \Delta P_j = \sum_{i \le j} (\Delta P_{si} + \Delta P_{ri}) + \Delta P_{bj}",
            r"\text{reverse:} \ \Delta P_j = \sum_{i \le j} \Delta P_{si} + \Delta P_{bj} + \sum_{i \ge j} \Delta P_{ri}",
            r"\Delta P = \Delta P_0 + \max \Delta P_j",
            r"p_p = (1 + m_p) \, \Delta P",
            r"H = \frac{1000 \, p_p}{\rho g}, \ \rho = 1000 \ \text{kg/m}^3",
            r"x_m = 100 \left( 1 - \frac{\Delta P_{min}}{\Delta P_{max}} \right)",
        ],
    },
    "mechanical/N-7107": {
        "group": "hydronic-systems",
        "slug": "n-7107-balancing-valve",
        "featured_case": "N-7107-V1",
        "guidance": (
            "Use this for a static balancing valve that takes the excess pressure found by "
            "mechanical/N-7104. For a control valve use mechanical/N-7109."
        ),
        "formulas_latex": [
            r"K_v = \frac{316 \, G}{\sqrt{1000 \, \Delta P_v}}",
            r"\varphi = \frac{K_v}{K_{vs}}",
            r"l_v = 100 \left( 1 + \frac{\ln \varphi}{\ln R_v} \right) \ \text{(equal percentage)}",
            r"l_v = 100 \, \varphi \ \text{(linear)}",
            r"\Delta P_o = \frac{1}{1000} \left( \frac{316 \, G}{K_{vs}} \right)^2",
        ],
    },
    "mechanical/N-7108": {
        "group": "hydronic-systems",
        "slug": "n-7108-bypass-valve",
        "featured_case": "N-7108-V1",
        "guidance": (
            "Use this for the bypass that holds the pressure of a water system. For a control valve on a "
            "coil use mechanical/N-7109."
        ),
        "formulas_latex": [
            r"G_t = x_t G_0, \quad G_p = \max(G_{min} - G_t, \ 0)",
            r"K_v = \frac{316 \, G_p}{\sqrt{\Delta P_v \ \text{[Pa]}}} = \frac{G_p}{\sqrt{\Delta P_v \ \text{[bar]}}}",
            r"C_v = 1.167 \, K_v",
            r"P_v = \frac{\Delta P_v}{\Delta P_v + \Delta P_c}",
            r"w = \frac{G_p}{3600 \, \pi d^2 / 4}",
        ],
    },
    "mechanical/N-7109": {
        "group": "hydronic-systems",
        "slug": "n-7109-control-valve-authority",
        "featured_case": "N-7109-V1",
        "guidance": (
            "Use this for the control valve of an air handler, fan coil unit or heat exchanger. For a "
            "valve behind a pump with its curve use mechanical/Q-2008."
        ),
        "formulas_latex": [
            r"\Delta P_t = \Delta P_c \frac{S_t}{1 - S_t}",
            r"K_v = \frac{316 \, G}{\sqrt{1000 \, \Delta P_t}}",
            r"\Delta P_{min} = \frac{1}{1000} \left( \frac{316 \, G}{K_{vs}} \right)^2",
            r"\Delta P = \Delta P_{min} + \Delta P_c, \quad S = \frac{\Delta P_{min}}{\Delta P}",
            r"\varphi = R_v^{l_v/100 - 1} \ \text{or} \ \frac{l_v}{100} \ \text{(linear)}",
            r"q_l = \frac{100}{\sqrt{1 - S + S/\varphi^2}}",
        ],
    },
    "mechanical/N-7110": {
        "group": "hydronic-systems",
        "slug": "n-7110-steam-valve-capacity",
        "featured_case": "N-7110-V1",
        "guidance": ("Use this for a control valve on steam. For a valve on water use mechanical/N-7109."),
        "formulas_latex": [
            r"K_v = \frac{10 \, G_q}{\sqrt{\rho_2 (P_1 - P_2)}}, \quad P_2 > 0.5 P_1",
            r"K_v = \frac{14.14 \, G_q}{\sqrt{\rho_{2c} P_1}}, \quad P_2 \le 0.5 P_1",
            r"C_v = 1.167 \, K_v",
            r"\rho = \frac{p}{R T}, \quad R = 461.5 \ \text{J/(kg·K)}",
        ],
    },
    "mechanical/N-7111": {
        "group": "hydronic-systems",
        "slug": "n-7111-coil-valve-match",
        "featured_case": "N-7111-V1",
        "guidance": (
            "Use this for the line of output against valve opening. For the authority of the valve alone "
            "use mechanical/N-7109."
        ),
        "formulas_latex": [
            r"\varphi_i = R^{x - 1} \ \text{(equal percentage)}, \quad \varphi_i = x \ \text{(linear)}",
            r"\varphi = \frac{\varphi_i}{\sqrt{P_v + (1 - P_v) \varphi_i^2}}",
            r"UA = UA_0 \, \varphi^{\,m}",
            r"\varepsilon = \frac{1 - e^{-NTU(1 - C_r)}}{1 - C_r e^{-NTU(1 - C_r)}}",
            r"Q = \varepsilon \, C_{min} (t_w - t_a)",
        ],
    },
    "mechanical/N-7112": {
        "group": "hydronic-systems",
        "slug": "n-7112-heating-pump-electricity",
        "featured_case": "N-7112-V1",
        "guidance": (
            "Use this for the circulating pumps of radiator and floor heating. For chilled water and hot "
            "water of air conditioning use mechanical/N-7113."
        ),
        "formulas_latex": [
            r"EHR = \frac{0.003096}{Q} \sum \frac{n_i G_i H_i}{\eta_i}",
            r"EHR_a = \frac{A (B + \alpha \, \Sigma L)}{\Delta T}",
            r"A = 0.004225, \ 0.003858, \ 0.003749 \ \text{for} \ G_i \le 60, \ \le 200, \ > 200 \ \text{m}^3/\text{h}",
            r"B = 17 \ \text{(primary)}, \ 21 \ \text{(secondary)}",
            r"\alpha = 0.0115; \ 0.003833 + \frac{3.067}{\Sigma L}; \ 0.0069",
            r"N_e = EHR \cdot Q",
            r"u = \frac{EHR}{EHR_a}",
        ],
    },
    "mechanical/N-7113": {
        "group": "hydronic-systems",
        "slug": "n-7113-chilled-water-pump-electricity",
        "featured_case": "N-7113-V1",
        "guidance": (
            "Use this for chilled water pumps and for hot water pumps of air conditioning. For radiator "
            "and floor heating use mechanical/N-7112."
        ),
        "formulas_latex": [
            r"ECR = \frac{0.003096}{Q} \sum \frac{n_i G_i H_i}{\eta_i}",
            r"ECR_a = \frac{A (B + \alpha \, \Sigma L)}{\Delta T}",
            r"A = 0.004225, \ 0.003858, \ 0.003749 \ \text{for} \ G_i \le 60, \ \le 200, \ > 200 \ \text{m}^3/\text{h}",
            r"B = 28 + 5 (n_s - 1) \ \text{(cooling)}; \ 22, \ 27 \ \text{or} \ 21, \ 25 \ \text{(heating)}",
            r"\Delta T = 5 \ \text{K (cooling)}; \ 15, \ 10, \ 5 \ \text{K (heating)}; \ \text{or} \ \Delta T_u",
            r"\alpha = 0.02; \ 0.016 + \frac{1.6}{\Sigma L}; \ 0.013 + \frac{4.6}{\Sigma L} \ \text{(cooling)}",
            r"N_e = ECR \cdot Q",
            r"u = \frac{ECR}{ECR_a}",
        ],
    },
    "mechanical/N-7201": {
        "group": "hydronic-systems",
        "slug": "n-7201-system-water-volume",
        "featured_case": "N-7201-V1",
        "guidance": (
            "Use this before sizing an expansion vessel with mechanical/S-1101, or to check that a "
            "chiller has water enough not to cycle."
        ),
        "formulas_latex": [
            r"V_{pipe} = \sum \frac{\pi d_i^2 L}{4000}",
            r"V_c = V_{pipe} + V_p + V_t + V_b + V_o",
            r"V = k V_c",
            r"v = \frac{V}{Q}, \quad V_x = v_i Q, \quad \Delta V = V_x - V",
            r"m = \frac{V \rho(t)}{1000}",
        ],
    },
    "mechanical/N-7202": {
        "group": "hydronic-systems",
        "slug": "n-7202-make-up-water",
        "featured_case": "N-7202-V1",
        "guidance": (
            "Use this for closed chilled and heating water systems. For the expansion tank use "
            "mechanical/S-7002 or mechanical/S-7003."
        ),
        "formulas_latex": [
            r"V_s = V_c \ \text{or} \ \frac{v_c A_f}{1000}",
            r"G_m = 0.01 \, V_s",
            r"G_p = k_p V_s",
            r"p_0 = \frac{\rho g h_s}{1000} + p_a, \ \rho = 1000 \ \text{kg/m}^3",
            r"p_p = p_0 + \Delta p_m + \Delta p_l - \frac{\rho g h_t}{1000}",
            r"H = \frac{1000 \, p_p}{\rho g}",
            r"V_t = \frac{G_p \tau}{60}",
            r"\tau_f = \frac{V_s}{G_p}",
        ],
    },
    "mechanical/N-7203": {
        "group": "hydronic-systems",
        "slug": "n-7203-glycol-correction",
        "featured_case": "N-7203-V1",
        "guidance": (
            "Use this when a water system is filled with glycol. For the pipe friction itself use mechanical/P-201."
        ),
        "formulas_latex": [
            r"G = \frac{3600 \, Q}{\rho c \, \Delta t}",
            r"k_G = \frac{\rho_w c_w}{\rho c}",
            r"k_P = \frac{\rho}{\rho_w} \left( \frac{\mu}{\mu_w} \right)^{0.25} k_G^{1.75}",
            r"k_W = k_P k_G",
            r"k_h = \left( \frac{\rho}{\rho_w} \right)^{0.8} \left( \frac{c}{c_w} \right)^{0.4} \left( \frac{\lambda}{\lambda_w} \right)^{0.6} \left( \frac{\mu_w}{\mu} \right)^{0.4} k_G^{0.8}",
        ],
    },
    "mechanical/N-7204": {
        "group": "hydronic-systems",
        "slug": "n-7204-buffer-tank",
        "featured_case": "N-7204-V1",
        "guidance": (
            "Use this when the lowest stage of a chiller or heat pump gives more than the load. For "
            "storage over hours use another method."
        ),
        "formulas_latex": [
            r"V_n = \frac{60 \, \tau \, (Q_{min} - Q_l)}{4186.8 \, \Delta t_b}",
            r"V_b = \max(V_n - V_s, \ 0)",
            r"\tau_a = \frac{4186.8 \, (V_s + V_t) \, \Delta t_b}{60 \, (Q_{min} - Q_l)}",
            r"n_h = \frac{3600 \, Q_{min}}{4 \cdot 4186.8 \, (V_s + V_t) \, \Delta t_b}",
        ],
    },
    "mechanical/N-7205": {
        "group": "hydronic-systems",
        "slug": "n-7205-substation-exchangers",
        "featured_case": "N-7205-V1",
        "guidance": (
            "Use this to choose the exchangers of a substation. For the exchanger itself use mechanical/V-9501."
        ),
        "formulas_latex": [
            r"Q = k \, Q_0, \quad k \ \text{from table 8.11.3}",
            r"Q_i = \frac{Q}{n}",
            r"Q_r = \max \left( \frac{Q}{n}, \ \frac{x_0 Q_0}{n - 1} \right)",
            r"Q_n = (n - 1) Q_r",
            r"G = \frac{Q_0}{1.163 \, \Delta t}",
        ],
    },
    "mechanical/N-7206": {
        "group": "hydronic-systems",
        "slug": "n-7206-mixing-station",
        "featured_case": "N-7206-V1",
        "guidance": (
            "Use this for a station that mixes hot water down for a low temperature circuit. For the heat "
            "of the floor use mechanical/N-7001."
        ),
        "formulas_latex": [
            r"u = \frac{t_1 - t_2}{t_2 - t_3}",
            r"G_2 = \frac{Q}{1.163 (t_2 - t_3)}",
            r"G_1 = \frac{G_2}{1 + u}",
            r"G_u = G_2 - G_1 = u \, G_1",
        ],
    },
    "mechanical/N-7207": {
        "group": "hydronic-systems",
        "slug": "n-7207-heating-curve",
        "featured_case": "N-7207-V1",
        "guidance": (
            "Use this for the water temperatures at part load. For one riser of radiators use mechanical/N-7105."
        ),
        "formulas_latex": [
            r"\bar{Q} = \frac{t_n - t_w}{t_n - t_{wd}}",
            r"\Delta t = \Delta t_d \, \bar{Q}^{\,1/(1 + b)}",
            r"t_g = t_n + \Delta t + \frac{t_{gd} - t_{hd}}{2} \cdot \frac{\bar{Q}}{\bar{G}}",
            r"t_h = t_n + \Delta t - \frac{t_{gd} - t_{hd}}{2} \cdot \frac{\bar{Q}}{\bar{G}}",
            r"\text{quantity control: } t_g = t_{gd}, \ \bar{G} \ \text{follows}",
        ],
    },
    "mechanical/N-7208": {
        "group": "hydronic-systems",
        "slug": "n-7208-heat-meter",
        "featured_case": "N-7208-V1",
        "guidance": ("Use this to size a heat meter. For the flow of the circuit itself use mechanical/N-7201."),
        "formulas_latex": [
            r"q = \frac{3600 \, Q}{\rho c \, \Delta t}",
            r"\Delta P = \Delta P_p \left( \frac{q}{q_p} \right)^2",
            r"q_i = \frac{q_p}{r_d}",
            r"Q_i = \frac{\rho c \, q_i \Delta t}{3600}",
            r"E = Q \tau",
        ],
    },
    "mechanical/N-8001": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8001-vapour-compression-cycle",
        "featured_case": "N-8001-V1",
        "guidance": (
            "Use this when you have the enthalpies of the refrigerant from a table or a pressure-enthalpy "
            "diagram and know the cooling load. From the displacement of a compressor use "
            "mechanical/Q-7111."
        ),
        "formulas_latex": [
            r"q_e = h_e - h_3",
            r"m_r = \frac{Q_e}{q_e}",
            r"w = \frac{h_{2s} - h_1}{\eta_s}",
            r"h_2 = h_1 + w",
            r"W = m_r w, \quad P = \frac{W}{\eta_m}",
            r"Q_c = m_r (h_2 - h_3)",
            r"COP = \frac{Q_e}{P}, \quad COP_h = \frac{Q_c}{P}",
            r"V_1 = m_r v_1",
            r"q_v = \frac{q_e}{v_1}",
        ],
    },
    "mechanical/N-8002": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8002-carnot-cop",
        "featured_case": "N-8002-V1",
        "guidance": (
            "Use this for the limit between two temperatures and to judge a machine or estimate it at "
            "other temperatures. For a cycle with its refrigerant use mechanical/N-8001."
        ),
        "formulas_latex": [
            r"\Delta t_L = t_H - t_L, \quad T = t + 273.15",
            r"COP_C = \frac{T_L}{\Delta t_L} \ \text{(cooling)}, \ \frac{T_H}{\Delta t_L} \ \text{(heating)}",
            r"\eta_{II} = \frac{COP}{COP_C}",
            r"w_{min} = \frac{1}{COP_C}",
            r"COP_{C2} = \frac{T_{L2}}{t_{H2} - t_{L2}} \ \text{(cooling)}, \ \frac{T_{H2}}{t_{H2} - t_{L2}} \ \text{(heating)}",
            r"COP_2 = \eta_{II} \, COP_{C2}",
        ],
    },
    "mechanical/N-8003": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8003-two-stage-intercooling",
        "featured_case": "N-8003-V1",
        "guidance": (
            "Use this for a cycle that compresses in two stages with a flash vessel. For one stage use "
            "mechanical/N-8001."
        ),
        "formulas_latex": [
            r"p_i = \sqrt{p_e p_c}",
            r"r_L = \frac{p_i}{p_e}, \quad r_H = \frac{p_c}{p_i}, \quad r = \frac{p_c}{p_e}",
            r"m_L = \frac{Q_e}{h_1 - h_7}",
            r"f_m = \frac{m_H}{m_L} = \frac{h_2 - h_7}{h_3 - h_5}",
            r"W = m_L (h_2 - h_1) + m_H (h_4 - h_3)",
            r"Q_c = m_H (h_4 - h_5)",
            r"COP = \frac{Q_e}{W}",
            r"x_f = \frac{m_H - m_L}{m_H}",
        ],
    },
    "mechanical/N-8004": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8004-cascade-cycle",
        "featured_case": "N-8004-V1",
        "guidance": (
            "Use this for two circuits in series with different refrigerants. For one circuit with two "
            "stages use mechanical/N-8003."
        ),
        "formulas_latex": [
            r"COP_l = \eta_l \frac{T_e}{T_m - T_e}, \quad COP_h = \eta_h \frac{T_m - \Delta t_c}{T_c - T_m + \Delta t_c}",
            r"P_l = \frac{Q_e}{COP_l}, \quad Q_m = Q_e + P_l",
            r"P_h = \frac{Q_m}{COP_h}, \quad Q_c = Q_m + P_h",
            r"COP = \frac{Q_e}{P_l + P_h}, \quad T_m \approx \sqrt{T_e T_c}",
        ],
    },
    "mechanical/N-8005": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8005-liquid-suction-exchanger",
        "featured_case": "N-8005-V1",
        "guidance": ("Use this for a suction line heat exchanger. For the cycle around it use mechanical/N-8001."),
        "formulas_latex": [
            r"C_v = m_r c_v, \quad C_l = m_r c_l, \quad C_{min} = \min (C_v, C_l)",
            r"Q_{max} = C_{min} (t_3 - t_1), \quad Q_x = \varepsilon Q_{max}",
            r"q_x = \frac{Q_x}{m_r}",
            r"\Delta t_{sh} = \frac{Q_x}{C_v}, \quad t_{1x} = t_1 + \Delta t_{sh}",
            r"\Delta t_{sc} = \frac{Q_x}{C_l}, \quad t_{3x} = t_3 - \Delta t_{sc}",
            r"q_{ex} = q_e + q_x",
            r"COP_x = \frac{q_{ex}}{w + q_x}, \quad g_q = \frac{q_x}{q_e}",
        ],
    },
    "mechanical/N-8006": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8006-volumetric-efficiency",
        "featured_case": "N-8006-V1",
        "guidance": (
            "Use this to size a reciprocating refrigeration compressor or to see how clearance and "
            "pressure ratio lower its flow. The flow that must be drawn in comes from mechanical/N-8001."
        ),
        "formulas_latex": [
            r"r_p = \frac{p_c}{p_e}",
            r"\eta_{cl} = 1 - \varepsilon \left( r_p^{1/\gamma} - 1 \right)",
            r"\eta_v = \eta_{cl} \frac{t_s + 273.15}{t_{sc} + 273.15} - \xi_L",
            r"r_{max} = \left( 1 + \frac{1}{\varepsilon} \right)^{\gamma}",
            r"V_{sw} = \frac{\pi D^2}{4} L \, n \, \frac{N}{60}",
            r"V_e = \eta_v V_{sw}",
            r"V_{sn} = \frac{V_w}{\eta_v}",
            r"D_n = \left( \frac{4 \cdot 60 \, V_{sn}}{\pi \theta n N} \right)^{1/3}, \quad \theta = \frac{L}{D} \ \text{or} \ 1",
        ],
    },
    "mechanical/N-8007": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8007-compressor-discharge-temperature",
        "featured_case": "N-8007-V1",
        "guidance": (
            "Use this to see how hot the discharge gets. For the work of the compressor use mechanical/N-8001."
        ),
        "formulas_latex": [
            r"r_p = \frac{p_c}{p_e}",
            r"n_e = \frac{\gamma - 1}{\gamma}",
            r"T_{ds} = T_e \, r_p^{n_e}",
            r"T_d = T_e + \frac{T_{ds} - T_e}{\eta_s}",
            r"\Delta t_d = t_d - t_e",
            r"\Delta t_m = t_{lim} - t_d",
        ],
    },
    "mechanical/N-8008": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8008-compressor-map-polynomial",
        "featured_case": "N-8008-V1",
        "guidance": (
            "Use this with the coefficients that the maker publishes. For the whole system use mechanical/N-8009."
        ),
        "formulas_latex": [
            r"X = C_1 + C_2 S + C_3 D + C_4 S^2 + C_5 S D + C_6 D^2",
            r"\qquad + \, C_7 S^3 + C_8 D S^2 + C_9 S D^2 + C_{10} D^3",
            r"S, D \ \text{in} \ ^\circ \text{F (ahri) or} \ ^\circ \text{C (si)}",
            r"COP = \frac{Q_e}{P}, \quad EER = 3.412 \, COP",
            r"q_e = \frac{3600 \, Q_e}{m_r}",
            r"\Delta t = D - S",
        ],
    },
    "mechanical/N-8009": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8009-system-balance-point",
        "featured_case": "N-8009-V1",
        "guidance": (
            "Use this to find where the three characteristics meet. For one working point of the "
            "compressor use mechanical/N-8008."
        ),
        "formulas_latex": [
            r"Q_{cp} = a_1 + a_2 t_e + a_3 t_e^2 + a_4 t_c + a_5 t_c^2",
            r"\qquad + \, a_6 t_e t_c + a_7 t_e^2 t_c + a_8 t_e t_c^2 + a_9 t_e^2 t_c^2",
            r"Q_{cd} = G (t_c - t_{wi})",
            r"Q_{ev} = c_0 (t_{bi} - t_e) + c_1 (t_{bi} - t_e)^2",
            r"Q_{cp} = Q_{cd} = Q_{ev}",
            r"COP = \frac{Q_e}{W}",
            r"Q_c = Q_e + W",
        ],
    },
    "mechanical/N-8101": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8101-heat-rejection",
        "featured_case": "N-8101-V1",
        "guidance": (
            "Use this for the heat that cooling water, tower or air must take from a refrigeration "
            "machine. Then use mechanical/N-9001 for the tower."
        ),
        "formulas_latex": [
            r"W_c = W \ \text{or} \ \frac{Q_e}{COP}",
            r"Q_c = Q_e + (1 - f_l) W_c",
            r"HRR = \frac{Q_c}{Q_e}",
            r"m_c = m_w \ \text{or} \ \frac{Q_c}{c_w \Delta t_w}",
            r"\Delta t_c = \frac{Q_c}{m_c c_w}",
            r"t_2 = t_1 + \Delta t_c",
            r"t_c = t_2 + \frac{\Delta t_c}{\exp \left( \frac{UA}{m_c c_w} \right) - 1}",
            r"\Delta t_m = \frac{Q_c}{UA}",
        ],
    },
    "mechanical/N-8102": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8102-air-cooled-condenser",
        "featured_case": "N-8102-V1",
        "guidance": ("Use this for a condenser cooled by air. For one cooled by water use mechanical/N-8103."),
        "formulas_latex": [
            r"Q_c = Q_e + W = HRR \cdot Q_e, \quad HRR = 1 + \frac{1}{COP}",
            r"m_a = \frac{Q_c}{c_{pa} \Delta t_a}, \quad V_a = \frac{3600 \, m_a}{\rho_a}",
            r"t_o = t_i + \Delta t_a",
            r"\Delta t_m = \frac{t_o - t_i}{\ln \frac{t_c - t_i}{t_c - t_o}}",
            r"A_o = \frac{Q_c}{U_o \Delta t_m}",
            r"A_{fr} = \frac{V_a}{3600 \, V_f}",
        ],
    },
    "mechanical/N-8103": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8103-water-cooled-condenser",
        "featured_case": "N-8103-V1",
        "guidance": (
            "Use this for a shell and tube or another water cooled condenser. For an air cooled one use "
            "mechanical/N-8102."
        ),
        "formulas_latex": [
            r"Q_c = Q_e + W = HRR \cdot Q_e",
            r"m_w = \frac{Q_c}{c_{pw} \Delta t_w}, \quad V_w = 3.6 \, m_w",
            r"t_{wo} = t_{wi} + \Delta t_w",
            r"\Delta t_m = \frac{t_{wo} - t_{wi}}{\ln \frac{t_c - t_{wi}}{t_c - t_{wo}}}",
            r"A_o = \frac{Q_c}{U_o \Delta t_m}",
            r"n_t = \frac{4 \, m_w}{1000 \, \pi d_i^2 v_w}",
            r"\Delta t_2 = t_c - t_{wo}",
        ],
    },
    "mechanical/N-8104": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8104-wilson-plot",
        "featured_case": "N-8104-V1",
        "guidance": (
            "Use this to split a measured overall coefficient into its two sides. For the coefficient "
            "inside the tube from a correlation use heat/H-1203."
        ),
        "formulas_latex": [
            r"Q = m c_p \Delta t = U_o A_o \cdot LMTD",
            r"\frac{1}{U_o} = C_1 + \frac{C_4}{v^n}",
            r"C_1 = \frac{1}{h_o} + \frac{A_o}{A_i} \frac{r_i \ln (d_o / d_i)}{k_w}",
            r"h_i = \frac{A_o / A_i}{C_4 / v^n}",
        ],
    },
    "mechanical/N-8105": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8105-evaporator-area",
        "featured_case": "N-8105-V1",
        "guidance": (
            "Use this for a chiller or brine evaporator. For a coil that also dries the air use mechanical/N-5101."
        ),
        "formulas_latex": [
            r"Q_e = m_b c_p (t_{bi} - t_{bo})",
            r"\Delta t_m = \frac{t_{bi} - t_{bo}}{\ln \frac{t_{bi} - t_e}{t_{bo} - t_e}}",
            r"A_o = \frac{Q_e}{U_o \Delta t_m}",
            r"V_b = \frac{3600 \, m_b}{\rho}",
            r"q_o = \frac{Q_e}{A_o}",
            r"\Delta t_1 = t_{bi} - t_e, \quad \Delta t_2 = t_{bo} - t_e",
        ],
    },
    "mechanical/N-8106": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8106-capillary-tube-length",
        "featured_case": "N-8106-V1",
        "guidance": (
            "Use this to size a capillary tube from a property table. For a valve instead use mechanical/N-8108."
        ),
        "formulas_latex": [
            r"G = \frac{4 \, m_r}{\pi D^2}",
            r"x_i = \frac{h_0 - h_{f,i}}{h_{g,i} - h_{f,i}}, \quad v_i = x_i v_{g,i} + (1 - x_i) v_{f,i}",
            r"\mu_i = x_i \mu_{g,i} + (1 - x_i) \mu_{f,i}, \quad Re_i = \frac{G D}{\mu_i}",
            r"f_i = 0.32 \, Re_i^{-0.25}, \quad V_i = G v_i",
            r"\Delta L_i = \frac{(p_i - p_{i+1}) - G (V_{i+1} - V_i)}{\frac{G}{2D} \cdot \frac{f_i V_i + f_{i+1} V_{i+1}}{2}}",
            r"L = \sum \Delta L_i",
            r"\text{choked:} \ (p_i - p_{i+1}) \le G (V_{i+1} - V_i)",
            r"L_{sc} = \frac{\Delta p_{sc}}{\frac{G}{2D} f_0 V_0}",
        ],
    },
    "mechanical/N-8107": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8107-orifice-flow",
        "featured_case": "N-8107-V1",
        "guidance": (
            "Use this for a fixed orifice or for a valve at a known opening. For the superheat that opens "
            "a valve use mechanical/N-8108."
        ),
        "formulas_latex": [
            r"A_2 = \frac{\pi d_2^2}{4}, \quad \beta = \frac{d_2}{d_1}",
            r"M = \frac{1}{\sqrt{1 - \beta^4}}",
            r"K = C_D M",
            r"\Delta P = P_1 - P_2",
            r"m_r = K \rho_1 Y A_2 \sqrt{\frac{2 \Delta P}{\rho_1}}",
            r"V_2 = \frac{m_r}{\rho_1 A_2}",
            r"m_n = \frac{Q_e}{q_e}",
        ],
    },
    "mechanical/N-8108": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8108-thermostatic-expansion-valve",
        "featured_case": "N-8108-V1",
        "guidance": (
            "Use this to set the superheat of a thermostatic expansion valve. For the flow through its "
            "orifice use mechanical/N-8107."
        ),
        "formulas_latex": [
            r"F_p = A_b P_p, \quad F_e = A_b P_e",
            r"F_s = F_p - F_e = A_b (P_p - P_e)",
            r"\Delta P = \frac{F_s}{A_b}",
            r"\Delta t_s = \frac{\Delta P}{s_p}",
            r"P_p = P_e + \Delta P",
            r"\Delta t_v = \frac{\Delta p_v}{s_p}",
        ],
    },
    "mechanical/N-8109": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8109-refrigerant-line",
        "featured_case": "N-8109-V1",
        "guidance": (
            "Use this for suction, discharge and liquid lines with one phase. Take density, viscosity and "
            "the slope of the saturation curve from a table of the refrigerant."
        ),
        "formulas_latex": [
            r"v = \frac{4 m_r}{\pi d^2 \rho}",
            r"Re = \frac{v d \rho}{\mu}",
            r"\lambda = \frac{64}{Re} \ (Re \le 2300), \quad \frac{1}{\sqrt{\lambda}} = -2 \lg \left( \frac{k}{3.7 d} + \frac{2.51}{Re \sqrt{\lambda}} \right)",
            r"R = \frac{\lambda}{d} \frac{\rho v^2}{2}",
            r"\Delta p = R (l + l_f) + \rho g H",
            r"\beta = \beta_s \ \text{or} \ \frac{r_e}{(t_e + 273.15) \, \Delta v_e}",
            r"\Delta t_s = \frac{\Delta p}{\beta}",
            r"u = \frac{\Delta t_s}{\Delta t_a}",
        ],
    },
    "mechanical/N-8112": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8112-static-head-evaporation",
        "featured_case": "N-8112-V1",
        "guidance": (
            "Use this for a flooded evaporator or a riser of liquid refrigerant. For the pipe loss itself "
            "use the piping calculations."
        ),
        "formulas_latex": [
            r"\Delta p_s = \frac{\rho_l (1 - \alpha_v) g H}{1000}",
            r"\Delta p_n = \Delta p_s - \Delta p_f",
            r"\Delta t_s = \frac{\Delta p_n}{s_p}",
            r"t_b = t_e + \Delta t_s",
            r"t_m = t_e + \frac{\Delta t_s}{2}",
            r"\Delta Q = \frac{U_o A_o \Delta t_s}{2000}",
        ],
    },
    "mechanical/N-8201": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8201-absorption-cycle-balance",
        "featured_case": "N-8201-V1",
        "guidance": (
            "Use this for a single-effect lithium bromide chiller with enthalpies from a chart. For a "
            "compression cycle use mechanical/N-8001."
        ),
        "formulas_latex": [
            r"m_r = \frac{Q_e}{h_{10} - h_8}",
            r"f = \frac{m_d}{m_r} = \frac{x_s}{x_s - x_w}",
            r"m_d = f m_r, \quad m_c = m_d - m_r",
            r"h_2 = h_1 + \frac{Q_x}{m_d}, \quad h_4 = h_3 - \frac{Q_x}{m_c}",
            r"Q_g = m_r h_7 + m_c h_3 - m_d h_2",
            r"Q_a = m_r h_{10} + m_c h_4 - m_d h_1",
            r"Q_c = m_r (h_7 - h_8)",
            r"COP = \frac{Q_e}{Q_g}",
            r"e_b = \frac{Q_g + Q_e + W_p - Q_a - Q_c}{Q_g}",
        ],
    },
    "mechanical/N-8202": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8202-ammonia-water-cycle",
        "featured_case": "N-8202-V1",
        "guidance": (
            "Use this for an ammonia-water machine with a rectifier. For a lithium bromide machine use "
            "mechanical/N-8201."
        ),
        "formulas_latex": [
            r"f = \frac{\xi_r - \xi_w}{\xi_s - \xi_w}",
            r"m_r = \frac{Q_e}{\Delta h_e}",
            r"\frac{m_d}{m_r} = \frac{\xi_r - \xi_g}{\xi_g - \xi_l}",
            r"m_g = m_r + m_d, \quad m_s = f \, m_r, \quad m_w = m_s - m_r",
            r"Q_g = m_g q_g, \ Q_a = m_r q_a, \ Q_c = m_r q_c, \ Q_d = m_d q_d",
            r"COP = \frac{Q_e}{Q_g + W_p}",
        ],
    },
    "mechanical/N-8204": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8204-air-source-heat-pump",
        "featured_case": "N-8204-V1",
        "guidance": (
            "Use this to choose the number of air source heat pumps for the winter design temperature. "
            "For the temperature at which they just meet the load use mechanical/N-8205."
        ),
        "formulas_latex": [
            r"Q = q k_1 k_2",
            r"k_2 = 1.0, \ 0.9, \ 0.8 \ \text{or} \ k_d",
            r"n = \left\lceil \frac{Q_h}{Q} \right\rceil",
            r"Q_n = n Q",
            r"s = \frac{Q_n}{Q_h}",
            r"COP = \frac{Q}{P}",
            r"COP_r = 2.00 \ \text{(water)}, \ 1.80 \ \text{(direct)}",
        ],
    },
    "mechanical/N-8205": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8205-balance-point",
        "featured_case": "N-8205-V1",
        "guidance": (
            "Use this for a heat pump with a second heat source. Correct its capacities for defrosting "
            "first with mechanical/N-8204."
        ),
        "formulas_latex": [
            r"K_b = \frac{Q_d}{t_0 - t_d}",
            r"k_c = \frac{Q_b - Q_a}{t_b - t_a}",
            r"t_{bp} = \frac{K_b t_0 - Q_a + k_c t_a}{K_b + k_c}",
            r"Q_{bp} = K_b (t_0 - t_{bp})",
            r"Q_{hp} = Q_a + k_c (t_d - t_a)",
            r"Q_x = \max(Q_d - Q_{hp}, \ 0)",
            r"s_h = \min \left( \frac{Q_{hp}}{Q_d}, \ 1 \right)",
        ],
    },
    "mechanical/N-8206": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8206-seasonal-cop-bins",
        "featured_case": "N-8206-V1",
        "guidance": (
            "Use this for a season split into bins of outdoor temperature. For one working point use mechanical/N-8205."
        ),
        "formulas_latex": [
            r"Q_j \tau_j \ \text{per bin, covered} \ \min (Q_j, C_j) \tau_j",
            r"X_j = \min \left( 1, \frac{Q_j}{C_j} \right), \quad PLF_j = 1 - C_d (1 - X_j)",
            r"E_{hp,j} = \frac{\min (Q_j, C_j) \tau_j}{COP_j \, PLF_j}",
            r"Q_{aux,j} = \max (0, Q_j - C_j) \tau_j, \quad E_{aux,j} = \frac{Q_{aux,j}}{\eta_b}",
            r"SCOP = \frac{\sum Q_j \tau_j}{\sum E_{hp,j} + \sum E_{aux,j}}",
            r"COP_s = \frac{\sum \min (Q_j, C_j) \tau_j}{\sum E_{hp,j}}",
            r"t_{bal}: \ Q_j - C_j = 0",
            r"h_f = \frac{Q_t}{\max C_j}",
        ],
    },
    "mechanical/N-8207": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8207-water-loop-heat-pump",
        "featured_case": "N-8207-V1",
        "guidance": (
            "Use this for a water loop heat pump system by clause 5.13.6 of the technical measures. For "
            "the tower use mechanical/N-9001."
        ),
        "formulas_latex": [
            r"N_r = \frac{Q_r}{COP} \ \text{or} \ 0.25 \, Q_r",
            r"N_L = \frac{Q_L}{EER} \ \text{or} \ 0.3 \, Q_L",
            r"Q_{ex} = Q_r - N_r, \quad Q_{in} = Q_L + N_L",
            r"Q = Q_r - N_r \ \text{or} \ Q = 0.75 \, Q_r",
            r"Q = Q_r - (Q_L + N_L + N_r) \ \text{or} \ Q = 0.75 \, Q_r - 1.3 \, Q_L",
            r"Q_{rej} = Q_s \left( 1 + \frac{1}{EER_s} \right)",
            r"\Delta t = \frac{Q}{1.163 \, V_w}",
            r"\Delta t_a = t_{wh} - t_{wl}",
        ],
    },
    "mechanical/N-8208": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8208-source-water",
        "featured_case": "N-8208-V1",
        "guidance": (
            "Use this for ground, river, lake or loop water of a heat pump. For the water on the side of "
            "the building use mechanical/N-7101."
        ),
        "formulas_latex": [
            r"P = \frac{Q}{COP}",
            r"Q_w = Q - P \ \text{(heating)}, \ Q + P \ \text{(cooling)}",
            r"G = \frac{Q_w}{1.163 \, \Delta t}",
            r"t_2 = t_1 - \Delta t \ \text{(heating)}, \ t_1 + \Delta t \ \text{(cooling)}",
            r"u = \frac{G}{G_a}",
            r"Q_{max} = \frac{Q}{u}",
        ],
    },
    "mechanical/N-8209": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8209-ground-heat-balance",
        "featured_case": "N-8209-V1",
        "guidance": (
            "Use this to check the yearly balance of the ground. For the length of the boreholes use mechanical/H-6202."
        ),
        "formulas_latex": [
            r"E_{in} = Q_c \left( 1 + \frac{1}{EER} \right) - Q_o",
            r"E_{out} = Q_h \left( 1 - \frac{1}{COP} \right) + Q_w \left( 1 - \frac{1}{COP_w} \right)",
            r"E_{im} = E_{in} - E_{out}",
            r"r_{im} = \frac{E_{im}}{\max (E_{in}, E_{out})}",
            r"e_m = \frac{E_{im}}{L_b}, \quad q_m = \frac{1000 \, E_{im}}{8760 \, L_b}",
            r"Q_x = \frac{E_{im}}{1 + 1/EER}, \quad Q_y = \frac{- E_{im}}{1 - 1/COP}",
        ],
    },
    "mechanical/N-8210": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8210-heat-recovery-chiller",
        "featured_case": "N-8210-V1",
        "guidance": ("Use this for a chiller that also makes hot water. To compare the plants use mechanical/N-8211."),
        "formulas_latex": [
            r"W = \frac{Q_e}{EER}",
            r"Q_c = Q_e + W",
            r"Q_r = Q_c \ \text{or} \ s_d Q_c",
            r"Q_u = \min (Q_r, Q_d)",
            r"Q_t = Q_c - Q_u",
            r"V_w = \frac{3.6 \, Q_u}{4.187 (t_{wo} - t_{wi})}",
            r"COP_t = \frac{Q_e + Q_u}{W}, \quad COP_h = \frac{Q_u}{W}",
            r"Q_f = \frac{Q_u}{\eta_b}, \quad s_r = \frac{Q_u}{Q_c}",
        ],
    },
    "mechanical/N-8211": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8211-primary-energy-ratio",
        "featured_case": "N-8211-V1",
        "guidance": (
            "Use this to compare plants on the primary energy they use. For the season of a heat pump use "
            "mechanical/N-8206."
        ),
        "formulas_latex": [
            r"E_s = \sum E_i, \quad E_p = \sum f_i E_i",
            r"PER = \frac{Q_u}{E_p}, \quad \eta_s = \frac{Q_u}{E_s}",
            r"m_c = \sum e_i E_i, \quad e_u = \frac{m_c}{Q_u}",
            r"E_{sv} = E_{ref} - E_p, \quad s_{sv} = \frac{E_{sv}}{E_{ref}}",
        ],
    },
    "mechanical/N-8301": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8301-iplv-chiller",
        "featured_case": "N-8301-V1",
        "guidance": (
            "Use this for one electric chiller with its four part load values. For the whole plant at "
            "rated conditions use mechanical/N-8309."
        ),
        "formulas_latex": [
            r"IPLV = 0.012 \, COP_A + 0.328 \, COP_B + 0.397 \, COP_C + 0.263 \, COP_D",
            r"r_A = \frac{IPLV}{COP_A}",
            r"s_{BC} = \frac{0.328 \, COP_B + 0.397 \, COP_C}{IPLV}",
            r"u = \frac{IPLV_r}{IPLV}",
        ],
    },
    "mechanical/N-8302": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8302-chiller-part-load",
        "featured_case": "N-8302-V1",
        "guidance": (
            "Use this for the part load figure of a chiller. For its full load efficiency at one "
            "condition use mechanical/N-8301."
        ),
        "formulas_latex": [
            r"IPLV = 0.01 A + 0.42 B + 0.45 C + 0.12 D",
            r"C_D = 1.13 - 0.13 \, LF, \quad LF = \frac{\%Load \cdot Q_{100\%}}{Q_{min}}",
            r"\text{water cooled: } 85, \ 75, \ 65, \ 65 \ ^\circ\mathrm{F} \ \text{entering}",
            r"\text{air cooled: } 95, \ 80, \ 65, \ 55 \ ^\circ\mathrm{F} \ \text{entering}",
            r"\text{corrected efficiency} = \frac{\text{measured efficiency}}{C_D}",
            r"\text{non-standard: a straight line up to } T_{100\%}",
        ],
    },
    "mechanical/N-8303": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8303-seer2-hspf2",
        "featured_case": "N-8303-V1",
        "guidance": (
            "Use this for the seasonal figures of a single stage unit. For the full load efficiency ratio "
            "use mechanical/N-8302."
        ),
        "formulas_latex": [
            r"SEER2 = PLF(0.5) \cdot EER2_B, \quad PLF(0.5) = 1 - 0.5 \, C_{Dc}",
            r"BL(t_j) = \frac{t_{zl} - t_j}{t_{zl} - t_{OD}} C \dot{q}_A",
            r"\text{between the test points } q(t_j) \text{ and } P(t_j) \text{ run through H3 and H1}",
            r"\text{above } 45 \ \mathrm{^\circ F} \text{ and below } 17 \ \mathrm{^\circ F}, \text{ and through H3 and H2 between them}",
            r"E(t_j) = \frac{HLF \, \delta \, P}{PLF} n_j, \quad RH(t_j) = \left[ BL - \dot{q} \, HLF \, \delta \right] n_j",
            r"HSPF2 = \frac{\sum n_j BL(t_j)}{\sum E(t_j) + \sum RH(t_j)} F_{def}",
        ],
    },
    "mechanical/N-8304": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8304-wshp-ieer",
        "featured_case": "N-8304-V1",
        "guidance": (
            "Use this for a water source heat pump after AHRI 600. For an air cooled unit use mechanical/N-8302."
        ),
        "formulas_latex": [
            r"PL_{IFT} = \frac{q_x}{q_{A,FL}} \cdot 100, \quad LF = \frac{PL_{IEER}}{PL_{IFT}}",
            r"q = LF \, q_x, \quad P = LF \, C_D P_T",
            r"C_D = -0.13 LF + 1.13",
            r"P = P_T + q \cdot PTPR",
            r"IEER = 0.020 EER_A + 0.617 EER_B + 0.238 EER_C + 0.125 EER_D",
        ],
    },
    "mechanical/N-8306": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8306-room-air-conditioner-seer",
        "featured_case": "N-8306-V1",
        "guidance": (
            "Use this for a room air conditioner with a fixed speed compressor. For the American figure "
            "use mechanical/N-8303."
        ),
        "formulas_latex": [
            r"L_c(t_j) = \phi_{ful}(35) \frac{t_j - 23}{35 - 23}",
            r"\phi_{ful}(t_j) = \phi_{ful}(35) + \frac{\phi_{ful}(29) - \phi_{ful}(35)}{35 - 29} (35 - t_j)",
            r"X(t_j) = \frac{L_c(t_j)}{\phi_{ful}(t_j)}, \quad PLF(t_j) = 1 - C_D [1 - X(t_j)]",
            r"CSTE = \sum \frac{X(t_j) P_{ful}(t_j) n_j}{PLF(t_j)}",
            r"CSTL = \sum L_c(t_j) n_j \ \text{below the balance point}, \ \sum \phi_{ful}(t_j) n_j \ \text{above it}",
            r"SEER = \frac{CSTL}{CSTE}",
        ],
    },
    "mechanical/N-8307": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8307-multi-split-correction",
        "featured_case": "N-8307-V1",
        "guidance": (
            "Use this for the capacity a multi split system really gives. For its seasonal figure use "
            "mechanical/N-8306."
        ),
        "formulas_latex": [
            r"Q = Q_0 f_L f_R f_D",
            r"COP = \frac{Q}{N_0 f_R f_D}",
            r"R = \frac{Q_i}{Q_0}",
            r"COP \ge 2.80 \ \text{at the longest pipe, or} \ L \le 70 \ \mathrm{m}",
        ],
    },
    "mechanical/N-8309": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8309-plant-scop",
        "featured_case": "N-8309-V1",
        "guidance": (
            "Use this for a chiller plant with its cooling water pumps and towers. The chilled water "
            "pumps are checked with mechanical/N-7113."
        ),
        "formulas_latex": [
            r"Q_c = \sum n_i Q_i",
            r"E_p = \sum \frac{n_p \rho g G_p H_p}{3.6 \cdot 10^6 \, \eta_p}, \quad \rho = 1000 \ \text{kg/m}^3",
            r"E_t = \sum n_t P_t",
            r"E_e = \sum n_i P_i + E_p + E_t",
            r"SCOP = \frac{Q_c}{E_e}",
            r"COP = \frac{Q_c}{\sum n_i P_i}",
            r"s_x = \frac{E_p + E_t}{E_e}",
            r"u = \frac{SCOP_r}{SCOP}",
        ],
    },
    "mechanical/N-8310": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8310-efficiency-units",
        "featured_case": "N-8310-V1",
        "guidance": (
            "Use this to compare data sheets in different units. It does not turn a seasonal value into "
            "one at full load."
        ),
        "formulas_latex": [
            r"EER_1 = 3.412142 \, COP_1",
            r"e_{t1} = \frac{3.516853}{COP_1}",
            r"e_{k1} = \frac{COP_1}{1.163}",
            r"P = \frac{Q}{COP_1}",
            r"Q_t = \frac{Q}{3.516853}",
        ],
    },
    "mechanical/N-8401": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8401-ice-storage",
        "featured_case": "N-8401-V1",
        "guidance": (
            "Use this to size a plant with ice storage from the hourly loads of the design day. For water "
            "storage use mechanical/N-8402."
        ),
        "formulas_latex": [
            r"Q_{day} = \sum q_i, \quad q_p = \max q_i",
            r"\text{full:} \ q_c = \frac{Q_{day}}{n_1 c_f}, \quad q_d = q_p",
            r"\text{partial:} \ q_c = \frac{Q_{day}}{n_2 + n_1 c_f}, \quad q_d = q_p - q_c",
            r"Q_s = n_1 c_f q_c",
            r"\eta_{max} Q_s < q_d: \ Q_s = \frac{q_d}{\eta_{max}}, \quad q_c = \frac{Q_s}{n_1 c_f}",
            r"Q_{so} = \varepsilon Q_s",
            r"q_{ice} = c_f q_c",
            r"s_c = \frac{q_c}{q_p}",
            r"s_s = \min \left( \frac{Q_s}{Q_{day}}, \ 1 \right)",
        ],
    },
    "mechanical/N-8402": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8402-water-storage",
        "featured_case": "N-8402-V1",
        "guidance": (
            "Use this for a tank that stores chilled or hot water over hours. For a buffer tank against "
            "short cycling use mechanical/N-7204."
        ),
        "formulas_latex": [
            r"L = \frac{3600 \, Q}{K \rho c \, \Delta t}",
            r"L_0 = K L",
            r"q_L = \frac{Q}{L}",
            r"D = \sqrt{\frac{4L}{\pi H}}",
            r"r_H = \frac{H}{D}",
            r"q_1 = \frac{Q}{K n_1}",
            r"G_1 = \frac{L}{n_1}",
        ],
    },
    "mechanical/N-8403": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8403-storage-rate",
        "featured_case": "N-8403-V1",
        "guidance": (
            "Use this to say how much of a cycle the store carries. For the money it saves use mechanical/N-8407."
        ),
        "formulas_latex": [
            r"SR = \frac{Q_s}{\sum_{i=1}^{n} q_i}",
            r"q_m = \sum q_i - Q_s",
            r"c_p = \frac{\min(Q_s, q_p)}{q_p}",
        ],
    },
    "mechanical/N-8404": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8404-secondary-pump-ecr",
        "featured_case": "N-8404-V1",
        "guidance": (
            "Use this for the glycol pumps of an ice storage plant. For the chilled water pumps use mechanical/N-7104."
        ),
        "formulas_latex": [
            r"ECR = \frac{N}{Q} = 11.136 \sum \frac{m H}{\eta_b Q}",
            r"ECR \le \frac{A B}{C_p \Delta T}",
            r"N = \sum \frac{9.81 \, m H}{\eta_b \cdot 0.90 \cdot 0.98}",
        ],
    },
    "mechanical/N-8405": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8405-expansion-volume",
        "featured_case": "N-8405-V1",
        "guidance": (
            "Use this for the expansion device of the glycol of an ice storage plant. For ordinary "
            "chilled water use the expansion calculations of the S group."
        ),
        "formulas_latex": [
            r"V = \frac{\beta V_s \left( \frac{\rho_1}{\rho_2} - 1 \right)}{1 - \frac{P_1}{P_2}}",
            r"V = V_s \left( \frac{\rho_1}{\rho_2} - 1 \right)",
            r"V = \frac{1.2 \times 0.09 \, n V_c}{1 - \frac{P_1}{P_2}}",
            r"V = 0.09 \, n V_c",
        ],
    },
    "mechanical/N-8406": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8406-electric-boiler-power",
        "featured_case": "N-8406-V1",
        "guidance": (
            "Use this for an electric boiler that charges a store in the valley hours. For the volume of "
            "a water store use mechanical/N-8402."
        ),
        "formulas_latex": [
            r"N = \frac{k \sum_{i=1}^{n} q_i}{n_1 \eta}",
            r"W = N n_1",
            r"Q_s = k \sum q_i",
            r"Q_c = \frac{Q_s}{\eta_s}",
        ],
    },
    "mechanical/N-8407": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8407-storage-payback",
        "featured_case": "N-8407-V1",
        "guidance": (
            "Use this to compare a storage plant with a plain one under a time of use tariff. For the "
            "storage rate itself use mechanical/N-8403."
        ),
        "formulas_latex": [
            r"W_n = \frac{Q_s}{COP_n}, \quad W_d = \frac{Q_s}{COP_d}",
            r"s_d = W_d p_p - W_n p_v",
            r"S = n_d s_d + S_d - M",
            r"T = \frac{I}{S}",
            r"r_0 = \frac{COP_d}{COP_n}",
        ],
    },
    "mechanical/N-8408": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8408-solar-cooling-collectors",
        "featured_case": "N-8408-V1",
        "guidance": ("Use this for solar cooling. For solar heating of a building use mechanical/N-8409."),
        "formulas_latex": [
            r"Q_{YR} = \frac{Q \cdot r}{COP}",
            r"A_c = \frac{Q_{YR}}{J \eta_{cd} (1 - \eta_L)}",
            r"A_{IN} = A_c \left( 1 + \frac{U_L A_c}{U_{hx} A_{hx}} \right)",
            r"G_s = g A",
        ],
    },
    "mechanical/N-8409": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8409-solar-heating-collectors",
        "featured_case": "N-8409-V1",
        "guidance": (
            "Use this only for reference: the edition of 2019 replaces the one it follows. For solar "
            "cooling use mechanical/N-8408."
        ),
        "formulas_latex": [
            r"A_C = \frac{86400 \, Q_H f}{J_T \eta_{cd} (1 - \eta_L)}",
            r"A_{IN} = A_C \left( 1 + \frac{U_L A_C}{U_{hx} A_{hx}} \right)",
        ],
    },
    "mechanical/N-8410": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8410-solar-loss-rate",
        "featured_case": "N-8410-V1",
        "guidance": (
            "Use this for what the pipes and the tank of a solar system lose. For what the system saves "
            "use mechanical/N-8411."
        ),
        "formulas_latex": [
            r"q_l = \frac{t - t_a}{\frac{D_0}{2 \lambda} \ln \frac{D_0}{D_i} + \frac{1}{a_0}}",
            r"q = \frac{t - t_a}{\frac{\delta}{\lambda} + \frac{1}{a}}",
            r"\eta_L = \frac{q_l A_1 + q A_2}{G A_C \eta_{cd}}",
            r"\delta = \frac{D_0 - D_i}{2}",
        ],
    },
    "mechanical/N-8411": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8411-solar-benefit",
        "featured_case": "N-8411-V1",
        "guidance": (
            "Use this for what a solar heating system saves over its life. For what its pipes lose use "
            "mechanical/N-8410."
        ),
        "formulas_latex": [
            r"\Delta Q_{save} = A_c J_T (1 - \eta_c) \eta_{cd}",
            r"PI = \frac{1}{d - e} \left[ 1 - \left( \frac{1 + e}{1 + d} \right)^n \right], \quad PI = \frac{n}{1 + d} \ (d = e)",
            r"C_c = \frac{C'_c}{q \cdot Eff}",
            r"SAV = PI (\Delta Q_{save} C_c - A \cdot DJ) - A",
            r"B = \frac{A}{\Delta Q_{save} \, n}",
            r"Q_{CO_2} = \frac{\Delta Q_{save} \, n}{W \cdot Eff} F_{CO_2}",
        ],
    },
    "mechanical/N-8413": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8413-collector-row-spacing",
        "featured_case": "N-8413-V1",
        "guidance": (
            "Use this to space rows of collectors so they do not shade each other. For the position of "
            "the sun use mechanical/H-4301."
        ),
        "formulas_latex": [
            r"h = L \sin \beta, \quad b = L \cos \beta",
            r"S = \frac{h \cos \Delta \gamma}{\tan \alpha}",
            r"D = b + S, \quad d = S",
            r"GCR = \frac{L}{D}",
            r"W_f = (N - 1) D + b",
        ],
    },
    "mechanical/N-8501": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8501-cold-room-loads",
        "featured_case": "N-8501-V1",
        "guidance": (
            "This follows an old edition of the code: use it for reference only. Find the heat of goods "
            "with mechanical/N-8504 and of air with mechanical/N-8505."
        ),
        "formulas_latex": [
            r"Q_S = \sum (Q_1 + p Q_2 + Q_3 + Q_4 + Q_5)",
            r"Q_{Sm} = \max(Q_1 + p Q_2 + Q_3 + Q_4 + Q_5)",
            r"S_1 = \sum Q_1, \ S_2 = \sum Q_2, \ S_3 = \sum Q_3, \ S_4 = \sum Q_4, \ S_5 = \sum Q_5",
            r"Q_j = (n_1 S_1 + n_2 S_2 + n_3 S_3 + n_4 S_4 + n_5 S_5) R",
            r"R = 1.07 \ \text{(direct)}, \ 1.12 \ \text{(indirect)}",
        ],
    },
    "mechanical/N-8502": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8502-cold-store-capacity",
        "featured_case": "N-8502-V1",
        "guidance": (
            "Use this for the capacity a cold store counts as. For what a freezing room works through use "
            "mechanical/N-8503."
        ),
        "formulas_latex": [
            r"G = \frac{\sum_{i=1}^{n} V_i \eta_i \rho_i}{1000}",
            r"\eta = 0.40 \ (500 \ \text{to} \ 1000 \ \mathrm{m^3}), \ 0.50, \ 0.55",
            r"\eta = 0.60 \ (\text{to} \ 15000 \ \mathrm{m^3}), \ 0.62 \ (\text{above})",
            r"\eta_{veg} = 0.8 \, \eta",
        ],
    },
    "mechanical/N-8503": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8503-freezing-room-capacity",
        "featured_case": "N-8503-V1",
        "guidance": (
            "Use this for what a freezing room works through in a day. For the capacity of the store use "
            "mechanical/N-8502."
        ),
        "formulas_latex": [
            r"G_d = \frac{l \, g}{1000} \cdot \frac{24}{\tau}",
            r"G_d = \frac{N \, G'_g}{1000} \cdot \frac{24}{\tau}",
            r"n_c = \frac{24}{\tau}",
        ],
    },
    "mechanical/N-8504": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8504-goods-cooling",
        "featured_case": "N-8504-V1",
        "guidance": (
            "Use this for the heat of goods in a cold store. Then sum the loads of the rooms with mechanical/N-8501."
        ),
        "formulas_latex": [
            r"q_1 = c_1 [t_1 - \max(t_2, t_f)]",
            r"q_f = 333.55 \, w \, \omega \quad (t_2 < t_f)",
            r"q_2 = c_2 (t_f - t_2) \quad (t_2 < t_f)",
            r"q = q_1 + q_f + q_2",
            r"E_p = \frac{m_p c_p (t_1 - t_2)}{3600}",
            r"E_r = \frac{q_r m \tau}{10^6} \quad (t_2 \ge t_f)",
            r"E = \frac{m q}{3600} + E_p + E_r",
            r"Q = \frac{E}{\tau}",
        ],
    },
    "mechanical/N-8505": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8505-cold-room-air",
        "featured_case": "N-8505-V1",
        "guidance": (
            "Use this for the air that comes into a cold room. Then sum the loads of the rooms with mechanical/N-8501."
        ),
        "formulas_latex": [
            r"\Delta h = h_o - h_r",
            r"V_d = (1 - E) \frac{C_d}{3} W H \sqrt{\frac{g H \, \Delta \rho}{\rho_m}}, \quad \rho_m = \frac{\rho_o + \rho_r}{2}",
            r"G_o = \frac{V_d}{v_o}",
            r"Q_o = G_o \, \Delta h",
            r"Q_d = D_t Q_o",
            r"Q_v = \frac{n_a V_r \, \Delta h}{86400 \, v_o}",
            r"Q = Q_v + Q_d",
            r"M_w = 86400 \, \frac{Q}{\Delta h} (w_o - w_r)",
        ],
    },
    "mechanical/N-8506": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8506-cold-store-floor-heating",
        "featured_case": "N-8506-V1",
        "guidance": (
            "Use this for a cold store floor ventilated with warm air. For the capacity of the store use "
            "mechanical/N-8502."
        ),
        "formulas_latex": [
            r"Q_r = F_d (t_r - t_n) K_d",
            r"Q_{tu} = F_d (t_{tu} - t_r) K_{tu}",
            r"K_{tu} = \frac{1}{\frac{\delta_{tu}}{\lambda_{tu}} + \sum \frac{\delta_{i-n}}{\lambda_{i-n}}}",
            r"Q_f = a (Q_r - Q_{tu}) \frac{24}{T}",
            r"V_s = 1.15 \times \frac{3.6 Q_f}{C_k \rho_k (t_s - t_p)}",
        ],
    },
    "mechanical/N-8507": {
        "group": "refrigeration-heat-pumps",
        "slug": "n-8507-plank-freezing-time",
        "featured_case": "N-8507-V1",
        "guidance": (
            "Use this for the time a piece of food needs to freeze. For the load the cold store then "
            "needs use mechanical/N-8504."
        ),
        "formulas_latex": [
            r"\tau = \frac{\rho L}{t_f - t_m} \left( \frac{P a}{h} + \frac{R a^2}{k} \right)",
            r"\text{slab: } P = \tfrac{1}{2}, \ R = \tfrac{1}{8}",
            r"\text{cylinder: } P = \tfrac{1}{4}, \ R = \tfrac{1}{16}",
            r"\text{sphere: } P = \tfrac{1}{6}, \ R = \tfrac{1}{24}",
        ],
    },
    "mechanical/N-9001": {
        "group": "cooling-towers",
        "slug": "n-9001-tower-range-approach",
        "featured_case": "N-9001-V1",
        "guidance": (
            "Use this for the duty of a tower and to compare readings on site. The smaller the approach, "
            "the larger the tower: it grows without limit towards the wet bulb temperature. For the size "
            "of the fill go on to mechanical/N-9002."
        ),
        "formulas_latex": [
            r"R_w = T_h - T_c",
            r"A_w = T_c - t_{wb}",
            r"\eta_t = \frac{R_w}{R_w + A_w}",
            r"Q = 4.186 \, L R_w",
        ],
    },
    "mechanical/N-9002": {
        "group": "cooling-towers",
        "slug": "n-9002-merkel-number",
        "featured_case": "N-9002-V1",
        "guidance": (
            "Use this to say how hard a cooling task is, or to rate a tower from a test. A fill is large "
            "enough when its own characteristic at the same ratio of water to air is at least this "
            "number."
        ),
        "formulas_latex": [
            r"h_2 = h_1 + 4.186 \, \lambda (T_h - T_c)",
            r"h(T) = h_1 + 4.186 \, \lambda (T - T_c)",
            r"M_e = \int_{T_c}^{T_h} \frac{4.186 \, dT}{h_s(T) - h(T)}",
            r"\begin{gathered} M_4 = \frac{4.186 (T_h - T_c)}{4} \sum \frac{1}{h_s(T_j) - h(T_j)} \\ T_j = T_c + (0.1, \ 0.4, \ 0.6, \ 0.9)(T_h - T_c) \end{gathered}",
            r"N_{OG} = \lambda M_e",
            r"\Delta h_a = \frac{4.186 (T_h - T_c)}{M_e}",
        ],
    },
    "mechanical/N-9003": {
        "group": "cooling-towers",
        "slug": "n-9003-tower-air-flow",
        "featured_case": "N-9003-V1",
        "guidance": (
            "Use this at the start of a tower design to choose the air flow, or to see how far a fan may "
            "be slowed down. The two worked examples of the source take 1.25 and 1.5 times the least "
            "flow."
        ),
        "formulas_latex": [
            r"\lambda_m = \min_{T_c < T \le T_h} \frac{h_s(T) - h_1}{4.186 (T - T_c)}",
            r"G_m = \frac{L_w}{\lambda_m}",
            r"G = k_g G_m, \quad k_a = \frac{G}{G_m}",
            r"\lambda = \frac{L_w}{G}",
            r"h_2 = h_1 + 4.186 \, \lambda (T_h - T_c)",
            r"V_1 = G v_1",
        ],
    },
    "mechanical/N-9004": {
        "group": "cooling-towers",
        "slug": "n-9004-tower-fill-height",
        "featured_case": "N-9004-V1",
        "guidance": (
            "Use this with the coefficient of a fill from its maker or from tests. Leave out the "
            "coefficient of the water film when the overall one is known, which is the usual case."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_a}{G_a}, \quad h_2 = h_1 + 4.186 \, \lambda (T_h - T_c)",
            r"H_G = \frac{G_a}{K_a}",
            r"N_G = \int_{h_1}^{h_2} \frac{dh}{h_i - h}",
            r"h_i = h_s(T) \quad \text{(overall coefficient)}",
            r"h_i = h_s(T_i), \quad \frac{h_i - h}{T - T_i} = \frac{3600 \, h_{La}}{K_a} \quad \text{(water film)}",
            r"Z_f = N_G H_G (1 + s_m)",
            r"M_e = \frac{N_G}{\lambda}",
        ],
    },
    "mechanical/N-9005": {
        "group": "cooling-towers",
        "slug": "n-9005-tower-cold-water",
        "featured_case": "N-9005-V1",
        "guidance": (
            "Use this for an existing tower: colder weather, a different load or a slower fan. Take the "
            "characteristic from the design data with mechanical/N-9002. Give the range when the heat "
            "load is fixed."
        ),
        "formulas_latex": [
            r"M_e = M_d \left( \frac{\lambda}{\lambda_d} \right)^{-n_t}",
            r"\int_{T_c}^{T_h} \frac{4.186 \, dT}{h_s(T) - h_1 - 4.186 \, \lambda (T - T_c)} = M_e",
            r"T_h = T_c + R_g \quad \text{or} \quad T_h = T_{hg}",
            r"R_w = T_h - T_c, \quad A_w = T_c - t_{wb}",
            r"h_2 = h_1 + 4.186 \, \lambda R_w",
        ],
    },
    "mechanical/N-9006": {
        "group": "cooling-towers",
        "slug": "n-9006-tower-outlet-air",
        "featured_case": "N-9006-V1",
        "guidance": (
            "Use this for the air that leaves a tower and the air flow of a rule of thumb design. For the "
            "least air flow use mechanical/N-9003."
        ),
        "formulas_latex": [
            r"t_2 = \frac{T_h + T_c}{2}",
            r"h_2 = h_{sat}(t_2), \quad W_2 = W_{sat}(t_2)",
            r"\lambda = \frac{L}{G} = \frac{h_2 - h_1}{c_w (T_h - T_c)}",
            r"E = G (W_2 - W_1)",
            r"Q = L c_w (T_h - T_c)",
        ],
    },
    "mechanical/N-9007": {
        "group": "cooling-towers",
        "slug": "n-9007-tower-characteristic-curve",
        "featured_case": "N-9007-V1",
        "guidance": (
            "Use this to move a tower characteristic to another ratio of water to air. For the Merkel "
            "number of a duty use mechanical/N-9002."
        ),
        "formulas_latex": [
            r"\frac{KaV}{L} = C \lambda^{M}",
            r"C = \frac{(KaV/L)_d}{\lambda_d^{M}}",
            r"r_K = \left( \frac{\lambda}{\lambda_d} \right)^{M}",
            r"\frac{1}{2} \lambda_d \le \lambda \le \frac{3}{2} \lambda_d",
        ],
    },
    "mechanical/N-9008": {
        "group": "cooling-towers",
        "slug": "n-9008-tower-loading-and-size",
        "featured_case": "N-9008-V1",
        "guidance": (
            "Use this for the base area and the fill height from a loading factor. For the fill height "
            "from a chosen fill use mechanical/N-9004."
        ),
        "formulas_latex": [
            r"B = \frac{L}{\ell}",
            r"Z = \frac{KaV}{L} \cdot \frac{\ell}{Ka}",
            r"V = B Z",
            r"B_1 = \frac{B}{N}, \quad a = \sqrt{r B_1}, \quad b = \frac{B_1}{a}",
        ],
    },
    "mechanical/N-9009": {
        "group": "cooling-towers",
        "slug": "n-9009-tower-fan-pump-power",
        "featured_case": "N-9009-V1",
        "guidance": (
            "Use this for a first estimate of the power of a tower. For a fan chosen from its curve use "
            "the fan calculations of the Q group."
        ),
        "formulas_latex": [
            r"F = G (v_a + H_t v_w), \quad v = \frac{R T}{p_b}",
            r"P_F = p_F F",
            r"H_p = Z + \Delta H",
            r"P_p = \frac{L g H_p}{\eta}",
            r"P = P_F + P_p",
        ],
    },
    "mechanical/N-9010": {
        "group": "cooling-towers",
        "slug": "n-9010-crossflow-tower",
        "featured_case": "N-9010-V1",
        "guidance": (
            "Use this for a tower where the air crosses the falling water. For a counterflow tower use "
            "mechanical/N-9005."
        ),
        "formulas_latex": [
            r"\Delta t_w = \frac{Me \, (h_s(t_w) - h_a)}{n}, \quad \text{per cell}",
            r"\Delta h_a = \frac{Me \, \lambda \, (h_s(t_w) - h_a)}{n}, \quad \text{per cell}",
            r"T_c = \text{mean of the columns}, \quad h_2 = \text{mean of the rows}",
            r"\text{the water falls down the rows, the air crosses the columns}",
            r"\varepsilon = \frac{T_h - T_c}{T_h - t_{wb}}",
        ],
    },
    "mechanical/N-9012": {
        "group": "cooling-towers",
        "slug": "n-9012-closed-circuit-tower",
        "featured_case": "N-9012-V1",
        "guidance": (
            "Use this for a tower where the fluid stays inside a coil. For an open tower use mechanical/N-9005."
        ),
        "formulas_latex": [
            r"\mathrm{d}Q = \frac{UA (t_f - t_s)}{n} = \frac{K_a (h_s(t_s) - h_a)}{n}",
            r"\mathrm{d}t_f = \frac{\mathrm{d}Q}{m_f c_f}, \quad \mathrm{d}h_a = \frac{\mathrm{d}Q}{m_a}",
            r"Q = m_f c_f (t_1 - t_2)",
            r"\text{the film settles where the two are equal, which fixes } t_s \ \text{in each step}",
            r"m_e \approx \frac{Q}{2450}",
        ],
    },
    "mechanical/N-9013": {
        "group": "cooling-towers",
        "slug": "n-9013-natural-draught-tower",
        "featured_case": "N-9013-V1",
        "guidance": ("Use this for the air a shell draws by itself. For the air a fan moves use mechanical/N-9003."),
        "formulas_latex": [
            r"\rho = \frac{(1 + w) p}{R T (1 + 1.608 w)}",
            r"\Delta p = (\rho_1 - \rho_2) g H",
            r"\Delta p = \frac{\xi \rho_m v^2}{2}",
            r"v = \sqrt{\frac{2 \Delta p}{\xi \rho_m}}, \quad V = A v",
        ],
    },
    "mechanical/N-9101": {
        "group": "cooling-towers",
        "slug": "n-9101-tower-evaporation-loss",
        "featured_case": "N-9101-V1",
        "guidance": (
            "Use the rule of thumb for a first estimate and the balance for the water use over a year, "
            "since winter needs less. The result goes into mechanical/N-9102 for the make-up."
        ),
        "formulas_latex": [
            r"E_r = 0.00085 \cdot 1.8 (T_h - T_c) V_w",
            r"E_m = \frac{4.186 (T_h - T_c) V_w}{r}, \quad r = 2501 - 2.361 \, \frac{T_h + T_c}{2}",
            r"h_s(t_2) - h_1 - (W_2 - W_1) \, 4.186 \, T_c = 4.186 \, \lambda (T_h - T_c), \quad W_2 = W_{sat}(t_2)",
            r"E = \frac{V_w (W_2 - W_1)}{\lambda}",
            r"x_l = \frac{E}{E_m}",
        ],
    },
    "mechanical/N-9102": {
        "group": "cooling-towers",
        "slug": "n-9102-tower-makeup-water",
        "featured_case": "N-9102-V1",
        "guidance": (
            "Use this for the water bill and for the setting of the blowdown valve. Going from three to "
            "six cycles saves a fifth of the water; beyond that each further cycle saves less, while the "
            "salts in the water keep rising."
        ),
        "formulas_latex": [
            r"r = r_g, \quad r = \frac{C_2}{C_1} \quad \text{or} \quad r = \frac{E + B_g + D}{B_g + D}",
            r"B = \frac{E - D (r - 1)}{r - 1} \ge 0",
            r"M_w = B + D + E",
            r"r = \frac{M_w}{B + D}",
            r"M_0 = \max \left[ \frac{E r_0}{r_0 - 1}, \ E + D \right]",
            r"\Delta M = M_0 - M_w, \quad x_M = \frac{\Delta M}{M_0}",
        ],
    },
    "mechanical/N-9103": {
        "group": "cooling-towers",
        "slug": "n-9103-cooling-water-make-up",
        "featured_case": "N-9103-V1",
        "guidance": (
            "Use this for the water an open cooling system loses and takes in. For the volume it holds "
            "use mechanical/N-9105."
        ),
        "formulas_latex": [
            r"Q_m = Q_e + Q_b + Q_w",
            r"Q_e = k \, \Delta t \, Q_r, \quad k = 0.0008 \ \text{to} \ 0.0016",
            r"N = \frac{Q_m}{Q_b + Q_w}, \quad Q_m = \frac{Q_e N}{N - 1}",
            r"Q_b = Q_m - Q_e - Q_w",
            r"Q_{si} = \frac{Q_m C_{mi} - (Q_b + Q_w) C_{ri}}{C_{ri} - C_{si}}",
            r"Q_{sf} = \frac{Q_m C_{ms} + K_s A C - (Q_b + Q_w) C_{rs}}{C_{rs} - C_{ss}}",
        ],
    },
    "mechanical/N-9104": {
        "group": "cooling-towers",
        "slug": "n-9104-open-system-makeup",
        "featured_case": "N-9104-V1",
        "guidance": (
            "Use this for the water balance after the Chinese code. mechanical/N-9102 does it from a "
            "known evaporation, and mechanical/N-9101 finds the evaporation from the air."
        ),
        "formulas_latex": [
            r"k = 0.0008, \ 0.0010, \ 0.0012 \ \text{at} \ -10, \ 0, \ 10 \ °\text{C}",
            r"k = 0.0014, \ 0.0015, \ 0.0016 \ \text{at} \ 20, \ 30, \ 40 \ °\text{C}",
            r"Q_e = k \, \Delta t \, Q_r",
            r"Q_w = w_d Q_r",
            r"Q_b = \frac{Q_e}{N - 1} - Q_w \ge 0",
            r"Q_m = Q_e + Q_b + Q_w",
            r"s_m = \frac{Q_m}{Q_r}",
            r"V_a = Q_m \tau_a",
        ],
    },
    "mechanical/N-9105": {
        "group": "cooling-towers",
        "slug": "n-9105-system-water-volume",
        "featured_case": "N-9105-V1",
        "guidance": (
            "Use this for the water a cooling system holds. For the water it loses and takes in use mechanical/N-9103."
        ),
        "formulas_latex": [
            r"T_d = \frac{V}{Q_b + Q_w}",
            r"V = V_e + V_r + V_t \ \text{(open system)}",
            r"V = V_p + V_e + V_r + V_k \ \text{(closed system)}",
            r"G_f = \frac{V g}{1000}",
        ],
    },
    "mechanical/N-9106": {
        "group": "cooling-towers",
        "slug": "n-9106-water-treatment-dosing",
        "featured_case": "N-9106-V1",
        "guidance": (
            "Use this for the chemicals a cooling system needs. For the water it loses use mechanical/N-9103."
        ),
        "formulas_latex": [
            r"G_f = \frac{V g}{1000}",
            r"G_r = \frac{(Q_b + Q_w) g}{1000} \ \text{(open system)}",
            r"G_r = \frac{Q_m g}{1000} \ \text{(closed system)}",
            r"G_o = \frac{Q_r g_o}{1000}",
            r"A_c = \frac{(M_m - M_r / N) Q_m}{1000}",
        ],
    },
    "mechanical/N-9108": {
        "group": "cooling-towers",
        "slug": "n-9108-basin-volume",
        "featured_case": "N-9108-V1",
        "guidance": (
            "Use this for the water a tower and its system hold. For the water it loses use mechanical/N-9006."
        ),
        "formulas_latex": [
            r"V_d = V_r + V_f, \quad V_p = \frac{Q \theta}{60}",
            r"V_o = A_b h_o, \quad V_b = A_b (h_o + h_f) + V_d",
            r"\Delta h = \frac{V_d}{A_b}",
            r"V_t = V_o + V_d + V_s",
        ],
    },
}
