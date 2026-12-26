"""Catalog presentation of timber structures (IDs J-5xxx to J-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

TIMBER_GROUPS = {
    "timber-material": {
        "name": "Timber strengths and factors",
        "name_zh": "木材强度与调整系数",
        "description": (
            "Design strengths of timber and wood-based boards with the factors for load duration, "
            "moisture, size and shared load, and stiffness after creep."
        ),
    },
    "timber-members": {
        "name": "Timber members",
        "name_zh": "木构件",
        "description": (
            "Timber beams, ties and columns: axial force, bearing across the grain, bending, shear, "
            "torsion, buckling, notches and deflection."
        ),
    },
    "timber-joints": {
        "name": "Timber joints to the Chinese code",
        "name_zh": "木结构连接（国标）",
        "description": (
            "Notched joints of roof trusses, bolts, dowels, nails and lag screws, washers and tie rods, "
            "and punched metal plates to GB 50005."
        ),
    },
    "timber-joints-en": {
        "name": "Timber joints to Eurocode 5",
        "name_zh": "木结构连接（欧标）",
        "description": (
            "Nails, staples, bolts, dowels and screws in timber to EN 1995-1-1: yield modes, embedment, "
            "withdrawal, rows, spacing, splitting, block shear and slip."
        ),
    },
    "timber-systems-en": {
        "name": "Timber floors, walls and bracing to Eurocode 5",
        "name_zh": "木结构体系与支撑（欧标）",
        "description": (
            "Built-up beams with slip in their joints, bracing forces, roof, floor and wall diaphragms "
            "and the vibration of timber floors to EN 1995-1-1."
        ),
    },
    "timber-fire": {
        "name": "Timber in fire",
        "name_zh": "木结构抗火",
        "description": ("Charring of bare and protected timber, the section that is left, and strengths in fire."),
    },
    "timber-systems": {
        "name": "Light timber frames and cross-laminated timber",
        "name_zh": "轻型木结构与正交胶合木（国标）",
        "description": (
            "Floors, roofs, shear walls and studs of light timber frames, trusses, cross-laminated "
            "timber, vibration and earthquake checks to GB 50005."
        ),
    },
    "timber-india": {
        "name": "Timber to the Indian code IS 883",
        "name_zh": "木结构（印度规范 IS 883）",
        "description": (
            "Permissible stresses, beams, notches, bearing, solid, box and spaced columns, combined stresses, "
            "nailed and bolted joints, nailed laminated beams, floor joists and roof trusses to Indian standards."
        ),
    },
    "timber-nds": {
        "name": "Timber to the American standard NDS",
        "name_zh": "木结构（美国标准 NDS）",
        "description": (
            "Adjusted design values, beams with their stability, shear and notches, columns, combined "
            "loads and bearing to NDS 2024."
        ),
    },
    "timber-joints-nds": {
        "name": "Timber joints to the American standard NDS",
        "name_zh": "木结构连接（美国标准 NDS）",
        "description": (
            "Bolts, lag screws, wood screws and nails in shear and withdrawal, group action and geometry "
            "factors, and wood failure around the fasteners to NDS 2024."
        ),
    },
    "timber-systems-us": {
        "name": "Timber walls and diaphragms to the American SDPWS",
        "name_zh": "木剪力墙与横隔（美国标准 SDPWS）",
        "description": (
            "Sheathed wood-frame shear walls with and without openings, their drift and tie-downs, and "
            "floor and roof diaphragms to SDPWS 2027."
        ),
    },
    "timber-heritage": {
        "name": "Old and historic timber",
        "name_zh": "既有与古建筑木结构",
        "description": (
            "Strength of old timber, stacked beams and periods of historic timber buildings to GB/T "
            "50165, and the safety grades of existing timber members to GB 50292."
        ),
    },
    "timber-bridges": {
        "name": "Timber bridges",
        "name_zh": "木桥",
        "description": (
            "Decks of laminated timber under wheels and prestress, notches between timber and concrete, "
            "fatigue, and footbridges under walking people, to EN 1995-2."
        ),
    },
}

TIMBER_SYMBOLS = {
    "k_mod": r"k_{mod}",
    "γ_M": r"\gamma_{M}",
    "γ_M,u": r"\gamma_{M,u}",
    "k_h": r"k_{h}",
    "k_sys": r"k_{sys}",
    "ρ_k": r"\rho_{k}",
    "E_mean": r"E_{mean}",
    "E_fin": r"E_{fin}",
    "k_def": r"k_{def}",
    "r_E": r"r_{E}",
    "ψ_2": r"\psi_{2}",
    "A_h": r"A_{h}",
    "l_1": r"l_{1}",
    "σ_d": r"\sigma_{d}",
    "F_Rd": r"F_{Rd}",
    "A_ef": r"A_{ef}",
    "k_c,90": r"k_{c,90}",
    "l_ef": r"l_{ef}",
    "f_m,y,d": r"f_{m,y,d}",
    "f_m,z,d": r"f_{m,z,d}",
    "σ_m,y,d": r"\sigma_{m,y,d}",
    "σ_m,z,d": r"\sigma_{m,z,d}",
    "M_Rd": r"M_{Rd}",
    "k_m": r"k_{m}",
    "f_v,d": r"f_{v,d}",
    "k_cr": r"k_{cr}",
    "τ_d": r"\tau_{d}",
    "τ_tor,d": r"\tau_{tor,d}",
    "k_shape": r"k_{shape}",
    "V_Rd": r"V_{Rd}",
    "f_0,d": r"f_{0,d}",
    "σ_0,d": r"\sigma_{0,d}",
    "U_N": r"U_{N}",
    "l_y": r"l_{y}",
    "l_z": r"l_{z}",
    "f_c,0,d": r"f_{c,0,d}",
    "f_c,0,k": r"f_{c,0,k}",
    "E_0,05": r"E_{0,05}",
    "N_Rd": r"N_{Rd}",
    "k_c,y": r"k_{c,y}",
    "k_c,z": r"k_{c,z}",
    "λ_y": r"\lambda_{y}",
    "λ_z": r"\lambda_{z}",
    "λ_rel,y": r"\lambda_{rel,y}",
    "λ_rel,z": r"\lambda_{rel,z}",
    "σ_c,0,d": r"\sigma_{c,0,d}",
    "f_m,k": r"f_{m,k}",
    "G_0,05": r"G_{0,05}",
    "U_c": r"U_{c}",
    "k_crit": r"k_{crit}",
    "λ_rel,m": r"\lambda_{rel,m}",
    "σ_m,crit": r"\sigma_{m,crit}",
    "σ_m,d": r"\sigma_{m,d}",
    "h_ef": r"h_{ef}",
    "k_v": r"k_{v}",
    "G_mean": r"G_{mean}",
    "w_c": r"w_{c}",
    "n_inst": r"n_{inst}",
    "n_net": r"n_{net}",
    "n_fin": r"n_{fin}",
    "w_inst": r"w_{inst}",
    "w_fin": r"w_{fin}",
    "w_net,fin": r"w_{net,fin}",
    "w_g": r"w_{g}",
    "w_q": r"w_{q}",
    "M_y": r"M_{y}",
    "M_z": r"M_{z}",
    "f_ck": r"f_{ck}",
    "E_k": r"E_{k}",
    "f_mk": r"f_{mk}",
    "f_c,90": r"f_{c,90}",
    "f_cα": r"f_{c\alpha}",
    "f_c,90,w": r"f_{c,90,w}",
    "f_c,90,l": r"f_{c,90,l}",
    "f_c,90,b": r"f_{c,90,b}",
    "f_m,neg": r"f_{m,neg}",
    "l_u": r"l_{u}",
    "l_e": r"l_{e}",
    "λ_B": r"\lambda_{B}",
    "λ_m": r"\lambda_{m}",
    "φ_l": r"\varphi_{l}",
    "φ_m": r"\varphi_{m}",
    "φ_x": r"\varphi_{x}",
    "φ_y": r"\varphi_{y}",
    "l_x": r"l_{x}",
    "k_l": r"k_{l}",
    "λ_lim": r"\lambda_{lim}",
    "A_n": r"A_{n}",
    "A_0": r"A_{0}",
    "W_n": r"W_{n}",
    "h_n": r"h_{n}",
    "K_B": r"K_{B}",
    "K_Zcp": r"K_{Zcp}",
    "N_c": r"N_{c}",
    "l_b": r"l_{b}",
    "M_x": r"M_{x}",
    "f_mx": r"f_{mx}",
    "f_my": r"f_{my}",
    "w_x": r"w_{x}",
    "w_y": r"w_{y}",
    "w_lim": r"w_{lim}",
    "e_0": r"e_{0}",
    "M_0": r"M_{0}",
    "N_u": r"N_{u}",
    "V_u": r"V_{u}",
    "M_u": r"M_{u}",
    "q_k": r"q_{k}",
    "k_b": r"k_{b}",
    "k_c": r"k_{c}",
    "k_t": r"k_{t}",
    "k_90": r"k_{90}",
    "k_E": r"k_{E}",
    "σ_c": r"\sigma_{c}",
    "σ_m": r"\sigma_{m}",
    "τ_v": r"\tau_{v}",
    "U_s": r"U_{s}",
    "U_b": r"U_{b}",
    "U_y": r"U_{y}",
    "d_m": r"d_{m}",
    "h_c": r"h_{c}",
    "h_c1": r"h_{c1}",
    "l_v": r"l_{v}",
    "b_v": r"b_{v}",
    "A_c": r"A_{c}",
    "ψ_v": r"\psi_{v}",
    "V_s": r"V_{s}",
    "N_b": r"N_{b}",
    "A_e": r"A_{e}",
    "f_tb": r"f_{tb}",
    "N_t": r"N_{t}",
    "f_es": r"f_{es}",
    "f_em": r"f_{em}",
    "f_yk": r"f_{yk}",
    "k_ep": r"k_{ep}",
    "t_s": r"t_{s}",
    "t_m": r"t_{m}",
    "k_1": r"k_{1}",
    "k_2": r"k_{2}",
    "k_3": r"k_{3}",
    "k_4": r"k_{4}",
    "k_min": r"k_{min}",
    "Z_d": r"Z_{d}",
    "Z_r": r"Z_{r}",
    "R_e": r"R_{e}",
    "R_t": r"R_{t}",
    "f_cu": r"f_{cu}",
    "f_cb": r"f_{cb}",
    "f_e": r"f_{e}",
    "f_e,0": r"f_{e,0}",
    "f_e,90": r"f_{e,90}",
    "W_d": r"W_{d}",
    "W_r": r"W_{r}",
    "C_eg": r"C_{eg}",
    "h_d": r"h_{d}",
    "Z_dα": r"Z_{d\alpha}",
    "e_1": r"e_{1}",
    "e_2": r"e_{2}",
    "e_1u": r"e_{1u}",
    "e_2u": r"e_{2u}",
    "l_m": r"l_{m}",
    "l_s": r"l_{s}",
    "A_w": r"A_{w}",
    "t_w": r"t_{w}",
    "f_s": r"f_{s}",
    "n_r": r"n_{r}",
    "N_r": r"N_{r}",
    "n_s": r"n_{s}",
    "N_s": r"N_{s}",
    "N_k": r"N_{k}",
    "b_t": r"b_{t}",
    "T_r": r"T_{r}",
    "T_f": r"T_{f}",
    "t_r": r"t_{r}",
    "C_r": r"C_{r}",
    "V_r1": r"V_{r1}",
    "V_r2": r"V_{r2}",
    "T_r1": r"T_{r1}",
    "T_r2": r"T_{r2}",
    "C_r1": r"C_{r1}",
    "C_r2": r"C_{r2}",
    "l_2": r"l_{2}",
    "M_r": r"M_{r}",
    "M_f": r"M_{f}",
    "w_b": r"w_{b}",
    "U_v": r"U_{v}",
    "U_t": r"U_{t}",
    "k_g": r"k_{g}",
    "C_m": r"C_{m}",
    "C_n": r"C_{n}",
    "C_t": r"C_{t}",
    "t_1": r"t_{1}",
    "t_2": r"t_{2}",
    "f_h": r"f_{h}",
    "f_h,1": r"f_{h,1}",
    "f_h,2": r"f_{h,2}",
    "f_h,0": r"f_{h,0}",
    "F_ax": r"F_{ax}",
    "F_v,k": r"F_{v,k}",
    "F_v,d": r"F_{v,d}",
    "F_ax,k": r"F_{ax,k}",
    "F_ax,d": r"F_{ax,d}",
    "F_v,E": r"F_{v,E}",
    "F_ax,E": r"F_{ax,E}",
    "F_J": r"F_{J}",
    "n_ef": r"n_{ef}",
    "k_ef": r"k_{ef}",
    "a_1": r"a_{1}",
    "a_2": r"a_{2}",
    "a_3t": r"a_{3t}",
    "a_3c": r"a_{3c}",
    "a_4t": r"a_{4t}",
    "a_4c": r"a_{4c}",
    "ρ_a": r"\rho_{a}",
    "ρ_m": r"\rho_{m}",
    "ρ_m1": r"\rho_{m1}",
    "ρ_m2": r"\rho_{m2}",
    "f_u": r"f_{u}",
    "t_pen": r"t_{pen}",
    "t_min": r"t_{min}",
    "d_h": r"d_{h}",
    "d_1": r"d_{1}",
    "d_ef": r"d_{ef}",
    "d_w": r"d_{w}",
    "f_ax": r"f_{ax}",
    "f_head": r"f_{head}",
    "f_tens": r"f_{tens}",
    "F_90,k": r"F_{90,k}",
    "F_90,d": r"F_{90,d}",
    "h_e": r"h_{e}",
    "w_pl": r"w_{pl}",
    "L_t": r"L_{t}",
    "L_v": r"L_{v}",
    "F_bs,k": r"F_{bs,k}",
    "F_bs,d": r"F_{bs,d}",
    "K_ser": r"K_{ser}",
    "K_u": r"K_{u}",
    "K_fin": r"K_{fin}",
    "u_inst": r"u_{inst}",
    "u_fin": r"u_{fin}",
    "t_ef": r"t_{ef}",
    "t_p": r"t_{p}",
    "f_t0": r"f_{t0}",
    "b_1": r"b_{1}",
    "b_2": r"b_{2}",
    "F_t": r"F_{t}",
    "b_3": r"b_{3}",
    "h_1": r"h_{1}",
    "h_2": r"h_{2}",
    "h_3": r"h_{3}",
    "E_1": r"E_{1}",
    "E_2": r"E_{2}",
    "E_3": r"E_{3}",
    "K_1": r"K_{1}",
    "K_3": r"K_{3}",
    "s_1": r"s_{1}",
    "s_3": r"s_{3}",
    "EI_ef": r"EI_{ef}",
    "γ_1": r"\gamma_{1}",
    "γ_3": r"\gamma_{3}",
    "σ_1": r"\sigma_{1}",
    "σ_2": r"\sigma_{2}",
    "σ_3": r"\sigma_{3}",
    "σ_m1": r"\sigma_{m1}",
    "σ_m2": r"\sigma_{m2}",
    "σ_m3": r"\sigma_{m3}",
    "τ_2": r"\tau_{2}",
    "F_1": r"F_{1}",
    "F_3": r"F_{3}",
    "k_s": r"k_{s}",
    "k_f1": r"k_{f1}",
    "k_f2": r"k_{f2}",
    "k_f3": r"k_{f3}",
    "N_d": r"N_{d}",
    "M_d": r"M_{d}",
    "F_d": r"F_{d}",
    "q_d": r"q_{d}",
    "F_f": r"F_{f}",
    "s_0": r"s_{0}",
    "k_d": r"k_{d}",
    "k_iq": r"k_{iq}",
    "k_n": r"k_{n}",
    "F_v2": r"F_{v2}",
    "EI_l": r"EI_{l}",
    "EI_b": r"EI_{b}",
    "f_1": r"f_{1}",
    "n_40": r"n_{40}",
    "v_u": r"v_{u}",
    "w_1": r"w_{1}",
    "β_0": r"\beta_{0}",
    "β_n": r"\beta_{n}",
    "t_ch": r"t_{ch}",
    "t_f": r"t_{f}",
    "t_a": r"t_{a}",
    "d_ch": r"d_{ch}",
    "b_min": r"b_{min}",
    "k_0": r"k_{0}",
    "h_p": r"h_{p}",
    "h_i": r"h_{i}",
    "ρ_p": r"\rho_{p}",
    "ρ_i": r"\rho_{i}",
    "b_ef": r"b_{ef}",
    "W_ef": r"W_{ef}",
    "A_r": r"A_{r}",
    "p_r": r"p_{r}",
    "k_fm": r"k_{fm}",
    "k_fc": r"k_{fc}",
    "k_ft": r"k_{ft}",
    "k_fi": r"k_{fi}",
    "f_20": r"f_{20}",
    "f_d,fi": r"f_{d,fi}",
    "E_05": r"E_{05}",
    "E_d,fi": r"E_{d,fi}",
    "R_k": r"R_{k}",
    "R_d,fi": r"R_{d,fi}",
    "γ_M,fi": r"\gamma_{M,fi}",
    "b_n": r"b_{n}",
    "u_lim": r"u_{lim}",
    "e_lim": r"e_{lim}",
    "F_2": r"F_{2}",
    "s_2": r"s_{2}",
    "f_vd": r"f_{vd}",
    "V_d": r"V_{d}",
    "V_E": r"V_{E}",
    "r_d": r"r_{d}",
    "B_e": r"B_{e}",
    "B_0": r"B_{0}",
    "M_1": r"M_{1}",
    "M_2": r"M_{2}",
    "q_e": r"q_{e}",
    "l_o": r"l_{o}",
    "b_o": r"b_{o}",
    "a_o": r"a_{o}",
    "c_o": r"c_{o}",
    "K_w": r"K_{w}",
    "H_w": r"H_{w}",
    "d_a": r"d_{a}",
    "θ_i": r"\theta_{i}",
    "K_i": r"K_{i}",
    "G_i": r"G_{i}",
    "H_i": r"H_{i}",
    "V_A": r"V_{A}",
    "V_K": r"V_{K}",
    "V_j": r"V_{j}",
    "M_v": r"M_{v}",
    "N_1": r"N_{1}",
    "N_2": r"N_{2}",
    "M_a": r"M_{a}",
    "M_b": r"M_{b}",
    "M_m": r"M_{m}",
    "q_G": r"q_{G}",
    "q_Q": r"q_{Q}",
    "P_c": r"P_{c}",
    "α_r": r"\alpha_{r}",
    "t_i": r"t_{i}",
    "E_i": r"E_{i}",
    "E_l": r"E_{l}",
    "n_b": r"n_{b}",
    "f_r": r"f_{r}",
    "τ_r": r"\tau_{r}",
    "w_s": r"w_{s}",
    "l_d": r"l_{d}",
    "h_j": r"h_{j}",
    "h_s": r"h_{s}",
    "h_t": r"h_{t}",
    "S_n": r"S_{n}",
    "K_f": r"K_{f}",
    "K_j": r"K_{j}",
    "EI_e": r"EI_{e}",
    "E_jA_j": r"E_jA_j",
    "E_jI_j": r"E_jI_j",
    "E_sA_s": r"E_sA_s",
    "E_sA_p": r"E_sA_{s,\perp}",
    "E_sI_s": r"E_sI_s",
    "E_sI_p": r"E_sI_{s,\perp}",
    "E_t": r"E_{t}",
    "ρ_t": r"\rho_{t}",
    "m_j": r"m_{j}",
    "R_f": r"R_{f}",
    "S_k": r"S_{k}",
    "γ_RE": r"\gamma_{RE}",
    "k_a": r"k_{a}",
    "α_1": r"\alpha_{1}",
    "G_eq": r"G_{eq}",
    "F_Ek": r"F_{Ek}",
    "F_i": r"F_{i}",
    "V_i": r"V_{i}",
    "f_tk": r"f_{tk}",
    "λ_x": r"\lambda_{x}",
    "I_r": r"I_{r}",
    "b_r": r"b_{r}",
    "h_r": r"h_{r}",
    "W_x": r"W_{x}",
    "W_y": r"W_{y}",
    "u_s": r"u_{s}",
    "w_k": r"w_{k}",
    "k_st": r"k_{st}",
    "K_1c": r"K_{1c}",
    "f_K": r"f_{K}",
    "U_d": r"U_{d}",
    "V_0": r"V_{0}",
    "V_p": r"V_{p}",
    "D_e": r"D_{e}",
    "N_p": r"N_{p}",
    "l_n": r"l_{n}",
    "f_c1": r"f_{c1}",
    "f_c2": r"f_{c2}",
    "f_a": r"f_{a}",
    "U_a": r"U_{a}",
    "K_2": r"K_{2}",
    "K_7": r"K_{7}",
    "K_8": r"K_{8}",
    "K_9": r"K_{9}",
    "K_10": r"K_{10}",
    "K_L": r"K_{L}",
    "K_G": r"K_{G}",
    "K_F": r"K_{F}",
    "f_b": r"f_{b}",
    "f_t": r"f_{t}",
    "f_cp": r"f_{cp}",
    "f_cn": r"f_{cn}",
    "f_c": r"f_{c}",
    "f_ab": r"f_{ab}",
    "f_ac": r"f_{ac}",
    "f_at": r"f_{at}",
    "f_hg": r"f_{hg}",
    "f_cθ": r"f_{c\theta}",
    "f_P": r"f_{P}",
    "f_Q": r"f_{Q}",
    "D_1": r"D_{1}",
    "D_2": r"D_{2}",
    "d_2": r"d_{2}",
    "d_s": r"d_{s}",
    "d_l": r"d_{l}",
    "p_1": r"p_{1}",
    "q_1": r"q_{1}",
    "W_l": r"W_{l}",
    "L_r": r"L_{r}",
    "Z_x": r"Z_{x}",
    "Z_y": r"Z_{y}",
    "E_c": r"E_{c}",
    "K_r": r"K_{r}",
    "C_D": r"C_{D}",
    "C_M": r"C_{M}",
    "C_i": r"C_{i}",
    "C_F": r"C_{F}",
    "C_V": r"C_{V}",
    "C_T": r"C_{T}",
    "C_b": r"C_{b}",
    "C_S": r"C_{S}",
    "K_e": r"K_{e}",
    "C_vr": r"C_{vr}",
    "C_L": r"C_{L}",
    "C_P": r"C_{P}",
    "R_B": r"R_{B}",
    "l_e1": r"l_{e1}",
    "l_e2": r"l_{e2}",
    "L_0": r"L_{0}",
    "F_bE": r"F_{bE}",
    "F_cE": r"F_{cE}",
    "F_cE1": r"F_{cE1}",
    "F_cE2": r"F_{cE2}",
    "f_b1": r"f_{b1}",
    "f_b2": r"f_{b2}",
    "f_v": r"f_{v}",
    "V_r": r"V_{r}",
    "d_n": r"d_{n}",
    "d_e": r"d_{e}",
    "A_1": r"A_{1}",
    "A_2": r"A_{2}",
    "w_u": r"w_{u}",
    "F_ref": r"F_{ref}",
    "F_adj": r"F_{adj}",
    "F_n": r"F_{n}",
    "U_1": r"U_{1}",
    "U_2": r"U_{2}",
    "U_n": r"U_{n}",
    "P_r": r"P_{r}",
    "C_fu": r"C_{fu}",
    "f_p": r"f_{p}",
    "F_b*": r"F_b^*",
    "F_b**": r"F_b^{**}",
    "F_c*": r"F_c^*",
    "F_b'": r"F_b'",
    "F_b1'": r"F_{b1}'",
    "F_b2'": r"F_{b2}'",
    "F_v'": r"F_v'",
    "F_c'": r"F_c'",
    "F_t'": r"F_t'",
    "F_θ'": r"F_\theta'",
    "E_min'": r"E_{min}'",
    "E_min1'": r"E_{min,1}'",
    "F_c⊥'": r"F_{c\perp}'",
    "E_min2'": r"E_{min,2}'",
    "F_a'": r"F_a'",
    "φ": r"\phi",
    "λ": r"\lambda",
    "Z_Im": r"Z_{Im}",
    "Z_Is": r"Z_{Is}",
    "Z_II": r"Z_{II}",
    "Z_IIIm": r"Z_{IIIm}",
    "Z_IIIs": r"Z_{IIIs}",
    "Z_IV": r"Z_{IV}",
    "F_em": r"F_{em}",
    "F_es": r"F_{es}",
    "F_yb": r"F_{yb}",
    "F_v": r"F_{v}",
    "R_d": r"R_{d}",
    "K_D": r"K_{D}",
    "K_θ": r"K_{\theta}",
    "D_r": r"D_{r}",
    "D_H": r"D_{H}",
    "D_h": r"D_{h}",
    "G_m": r"G_{m}",
    "G_s": r"G_{s}",
    "θ_m": r"\theta_{m}",
    "θ_s": r"\theta_{s}",
    "W_1": r"W_{1}",
    "W_H": r"W_{H}",
    "t_ns": r"t_{ns}",
    "E_m": r"E_{m}",
    "E_s": r"E_{s}",
    "A_m": r"A_{m}",
    "A_s": r"A_{s}",
    "C_g": r"C_{g}",
    "C_Δ": r"C_{\Delta}",
    "C_tn": r"C_{tn}",
    "R_EA": r"R_{EA}",
    "n_f": r"n_{f}",
    "Z_NT": r"Z_{NT}",
    "Z_RT": r"Z_{RT}",
    "Z_GT": r"Z_{GT}",
    "Z_t": r"Z_{t}",
    "Z_α": r"Z_{\alpha}",
    "P_z": r"P_{z}",
    "P_w": r"P_{w}",
    "s_r": r"s_{r}",
    "s_c": r"s_{c}",
    "e_p": r"e_{p}",
    "A_net": r"A_{net}",
    "W_a": r"W_{a}",
    "V_a": r"V_{a}",
    "Z'": r"Z'",
    "W'": r"W'",
    "Z_α'": r"Z_\alpha'",
    "γ": r"\gamma",
    "α": r"\alpha",
    "ν_n": r"\nu_{n}",
    "ν_n2": r"\nu_{n2}",
    "ν_r": r"\nu_{r}",
    "ν_max": r"\nu_{max}",
    "G_a": r"G_{a}",
    "G_a1": r"G_{a1}",
    "G_a2": r"G_{a2}",
    "k_G": r"k_{G}",
    "C_ub": r"C_{ub}",
    "C_o": r"C_{o}",
    "L_w": r"L_{w}",
    "A_o": r"A_{o}",
    "n_1": r"n_{1}",
    "n_2": r"n_{2}",
    "b_eff": r"b_{eff}",
    "Δ_a": r"\Delta_{a}",
    "Δ_c": r"\Delta_{c}",
    "δ_b": r"\delta_{b}",
    "δ_s": r"\delta_{s}",
    "δ_a": r"\delta_{a}",
    "δ_c": r"\delta_{c}",
    "w_D": r"w_{D}",
    "T_a": r"T_{a}",
    "n_d": r"n_{d}",
    "l_ed": r"l_{ed}",
    "l_eb": r"l_{eb}",
    "E_min": r"E_{min}",
    "N_f": r"N_{f}",
    "V_f": r"V_{f}",
    "P_f": r"P_{f}",
    "b_f": r"b_{f}",
    "d_f": r"d_{f}",
    "a_char": r"a_{char}",
    "a_eff": r"a_{eff}",
    "F_b": r"F_{b}",
    "F_c": r"F_{c}",
    "ν_n'": r"\nu_n'",
    "ν": r"\nu",
    "Σx": r"\sum x",
    "Σb_i": r"\sum b_i",
    "δ": r"\delta",
    "δ/h": r"\delta/h",
    "A_fhs/A_w": r"A_{fhs}/A_w",
    "A_o/A_w": r"A_o/A_w",
    "h/b": r"h/b",
    "L/W": r"L/W",
    "d_c": r"d_{c}",
    "φ_T": r"\varphi_{T}",
    "φ_B": r"\varphi_{B}",
    "l_c": r"l_{c}",
    "l_w": r"l_{w}",
    "l_t": r"l_{t}",
    "l_3": r"l_{3}",
    "C_c": r"C_{c}",
    "C_I": r"C_{I}",
    "Δ_H": r"\Delta_{H}",
    "K_x": r"K_{x}",
    "K_cr": r"K_{cr}",
    "P_b": r"P_{b}",
    "C_Pw": r"C_{Pw}",
    "C_Pt": r"C_{Pt}",
    "C_P1": r"C_{P1}",
    "w_L": r"w_{L}",
    "Δ_L": r"\Delta_{L}",
    "Δ_LT": r"\Delta_{LT}",
    "Δ_ST": r"\Delta_{ST}",
    "Δ_T": r"\Delta_{T}",
    "Δ_i": r"\Delta_{i}",
    "Δ_max": r"\Delta_{max}",
    "C_d": r"C_{d}",
    "C_st": r"C_{st}",
    "S_β": r"S_{\beta}",
    "a_u": r"a_{u}",
    "a_l": r"a_{l}",
    "a_e": r"a_{e}",
    "C_Δp": r"C_{\Delta p}",
    "C_Δq": r"C_{\Delta q}",
    "C_Δe": r"C_{\Delta e}",
    "ν_s": r"\nu_{s}",
    "b_s": r"b_{s}",
    "C_G": r"C_{G}",
    "n_v": r"n_{v}",
    "δ_p": r"\delta_{p}",
    "δ_n": r"\delta_{n}",
    "F_r": r"F_{r}",
    "F_rt'": r"F_{rt}'",
    "E'": r"E'",
    "M_r'": r"M_r'",
    "V_r'": r"V_r'",
    "R_r'": r"R_r'",
    "L/Δ_max": r"L/\Delta_{max}",
    "L/Δ": r"L/\Delta",
    "l_w/d": r"l_w/d",
    "l_t/d_t": r"l_t/d_t",
    "p/D": r"p/D",
    "N'": r"N'",
    "P'": r"P'",
    "Q'": r"Q'",
    "h/b_s": r"h/b_s",
    "Δ": r"\Delta",
    "e_n": r"e_{n}",
    "n_n": r"n_{n}",
    "p_d": r"p_{d}",
    "F_p": r"F_{p}",
    "F_e": r"F_{e}",
    "a_b": r"a_{b}",
    "l_p": r"l_{p}",
    "λ_1": r"\lambda_{1}",
    "λ_2": r"\lambda_{2}",
    "t_e": r"t_{e}",
    "c_m": r"c_{m}",
    "P_1": r"P_{1}",
    "P_s": r"P_{s}",
    "t_b": r"t_{b}",
    "n_e": r"n_{e}",
    "w_d": r"w_{d}",
    "w_l": r"w_{l}",
    "f_j": r"f_{j}",
    "H_j": r"H_{j}",
    "a_max": r"a_{max}",
    "h_min": r"h_{min}",
    "h_max": r"h_{max}",
    "D_g": r"D_{g}",
    "E_f": r"E_{f}",
    "E_w": r"E_{w}",
    "F_C": r"F_{C}",
    "F_Ed": r"F_{Ed}",
    "F_M": r"F_{M}",
    "F_R": r"F_{R}",
    "F_R,fi": r"F_{R,fi}",
    "F_c,d": r"F_{c,d}",
    "F_d,fi": r"F_{d,fi}",
    "F_v,0,Rk": r"F_{v,0,Rk}",
    "F_v,Rk": r"F_{v,Rk}",
    "F_v,α,Rk": r"F_{v,\alpha,Rk}",
    "F_x": r"F_{x}",
    "F_x,Rd": r"F_{x,Rd}",
    "F_y": r"F_{y}",
    "F_y,Rd": r"F_{y,Rd}",
    "H_φ": r"H_{\varphi}",
    "I_ef": r"I_{ef}",
    "I_p": r"I_{p}",
    "M_Ed": r"M_{Ed}",
    "M_R": r"M_{R}",
    "M_ap": r"M_{ap}",
    "M_e": r"M_{e}",
    "M_fi": r"M_{fi}",
    "M_s": r"M_{s}",
    "N_R": r"N_{R}",
    "N_fi": r"N_{fi}",
    "P_d": r"P_{d}",
    "U_90": r"U_{90}",
    "U_f": r"U_{f}",
    "U_g": r"U_{g}",
    "U_m": r"U_{m}",
    "U_p": r"U_{p}",
    "U_w": r"U_{w}",
    "V_R": r"V_{R}",
    "V_b": r"V_{b}",
    "V_c": r"V_{c}",
    "a_3": r"a_{3}",
    "a_3,t": r"a_{3,t}",
    "a_4,c": r"a_{4,c}",
    "a_4,t": r"a_{4,t}",
    "a_fi": r"a_{fi}",
    "a_x": r"a_{x}",
    "a_y": r"a_{y}",
    "b_ef,c": r"b_{ef,c}",
    "b_ef,t": r"b_{ef,t}",
    "b_fi": r"b_{fi}",
    "b_w": r"b_{w}",
    "f_90": r"f_{90}",
    "f_a,0,0,k": r"f_{a,0,0,k}",
    "f_a,90,90,k": r"f_{a,90,90,k}",
    "f_a,α,β,k": r"f_{a,\alpha,\beta,k}",
    "f_c,90,d": r"f_{c,90,d}",
    "f_c,90,k": r"f_{c,90,k}",
    "f_c,w,d": r"f_{c,w,d}",
    "f_c,α,d": r"f_{c,\alpha,d}",
    "f_f,c,d": r"f_{f,c,d}",
    "f_f,t,d": r"f_{f,t,d}",
    "f_g": r"f_{g}",
    "f_h,k": r"f_{h,k}",
    "f_k": r"f_{k}",
    "f_m": r"f_{m}",
    "f_m,d": r"f_{m,d}",
    "f_m,α,d": r"f_{m,\alpha,d}",
    "f_t,0,d": r"f_{t,0,d}",
    "f_t,0,k": r"f_{t,0,k}",
    "f_t,90,d": r"f_{t,90,d}",
    "f_t,90,k": r"f_{t,90,k}",
    "f_t,w,d": r"f_{t,w,d}",
    "f_v,0,d": r"f_{v,0,d}",
    "f_v,0,k": r"f_{v,0,k}",
    "f_v,90,d": r"f_{v,90,d}",
    "f_v,90,k": r"f_{v,90,k}",
    "h_ap": r"h_{ap}",
    "h_f": r"h_{f}",
    "h_f,c": r"h_{f,c}",
    "h_f,t": r"h_{f,t}",
    "h_fi": r"h_{fi}",
    "h_m": r"h_{m}",
    "h_w": r"h_{w}",
    "h_x": r"h_{x}",
    "k_dis": r"k_{dis}",
    "k_m,α": r"k_{m,\alpha}",
    "k_mod,fi": r"k_{mod,fi}",
    "k_p": r"k_{p}",
    "k_r": r"k_{r}",
    "k_s,red": r"k_{s,red}",
    "k_vol": r"k_{vol}",
    "m_1": r"m_{1}",
    "m_2": r"m_{2}",
    "n_p": r"n_{p}",
    "n_x": r"n_{x}",
    "n_y": r"n_{y}",
    "q_0": r"q_{0}",
    "r_1": r"r_{1}",
    "r_2": r"r_{2}",
    "r_in": r"r_{in}",
    "r_t": r"r_{t}",
    "t_1,min": r"t_{1,min}",
    "t_ch,1": r"t_{ch,1}",
    "t_ch,2": r"t_{ch,2}",
    "t_d,fi": r"t_{d,fi}",
    "t_fi": r"t_{fi}",
    "t_max": r"t_{max}",
    "t_req": r"t_{req}",
    "u_0": r"u_{0}",
    "x_0": r"x_{0}",
    "z_0": r"z_{0}",
    "α_0": r"\alpha_{0}",
    "α_ap": r"\alpha_{ap}",
    "γ_0": r"\gamma_{0}",
    "λ_ef": r"\lambda_{ef}",
    "λ_rel": r"\lambda_{rel}",
    "σ_1,b": r"\sigma_{1,b}",
    "σ_1,t": r"\sigma_{1,t}",
    "σ_ap": r"\sigma_{ap}",
    "σ_c,α": r"\sigma_{c,\alpha}",
    "σ_f": r"\sigma_{f}",
    "σ_f,c": r"\sigma_{f,c}",
    "σ_f,max": r"\sigma_{f,max}",
    "σ_f,t": r"\sigma_{f,t}",
    "σ_fi": r"\sigma_{fi}",
    "σ_m,2": r"\sigma_{m,2}",
    "σ_s": r"\sigma_{s}",
    "σ_t": r"\sigma_{t}",
    "σ_t,90,d": r"\sigma_{t,90,d}",
    "σ_w": r"\sigma_{w}",
    "τ_F": r"\tau_{F}",
    "τ_M": r"\tau_{M}",
    "τ_g": r"\tau_{g}",
    "τ_j": r"\tau_{j}",
    "C_h": r"C_{h}",
    "F_u": r"F_{u}",
    "N_θ": r"N_{\theta}",
    "P_k": r"P_{k}",
    "Q_90": r"Q_{90}",
    "R_m": r"R_{m}",
    "U_A": r"U_{A}",
    "U_r": r"U_{r}",
    "U_x": r"U_{x}",
    "W_t": r"W_{t}",
    "b_c": r"b_{c}",
    "b_h": r"b_{h}",
    "b_max": r"b_{max}",
    "c_t": r"c_{t}",
    "d_0": r"d_{0}",
    "f_c,fi": r"f_{c,fi}",
    "f_cE": r"f_{cE}",
    "f_cEx": r"f_{cEx}",
    "f_cEy": r"f_{cEy}",
    "f_m'": r"f_m'",
    "f_m,fi": r"f_{m,fi}",
    "h_a": r"h_{a}",
    "h_b": r"h_{b}",
    "h_eq": r"h_{eq}",
    "h_lim": r"h_{lim}",
    "h_z": r"h_{z}",
    "k_K": r"k_{K}",
    "k_e": r"k_{e}",
    "k_i": r"k_{i}",
    "k_i,p": r"k_{i,p}",
    "k_u": r"k_{u}",
    "l_0": r"l_{0}",
    "l_0/b": r"l_0/b",
    "n_c": r"n_{c}",
    "n_k": r"n_{k}",
    "r_A": r"r_{A}",
    "s_b": r"s_{b}",
    "y_n": r"y_{n}",
    "β_e": r"\beta_{e}",
    "θ_B": r"\theta_{B}",
    "θ_T": r"\theta_{T}",
    "λ_b": r"\lambda_{b}",
    "λ_h": r"\lambda_{h}",
    "σ_r": r"\sigma_{r}",
    "ω_c": r"\omega_{c}",
    "f_mi": r"f_{mi}",
    "f_ci": r"f_{ci}",
    "f_ti": r"f_{ti}",
    "f_vi": r"f_{vi}",
    "f_90i": r"f_{90i}",
    "k_f": r"k_{f}",
    "A_p": r"A_{p}",
    "COV_E": r"COV_{E}",
    "EI_a": r"EI_{a}",
    "EI_m": r"EI_{m}",
    "E_a": r"E_{a}",
    "F_E": r"F_{E}",
    "GA_e": r"GA_{e}",
    "G_r": r"G_{r}",
    "G_w": r"G_{w}",
    "H_max": r"H_{max}",
    "I_t": r"I_{t}",
    "K_l": r"K_{l}",
    "L_1": r"L_{1}",
    "L_2": r"L_{2}",
    "M_j": r"M_{j}",
    "M_l": r"M_{l}",
    "N_v": r"N_{v}",
    "P_Ek": r"P_{Ek}",
    "P_a": r"P_{a}",
    "P_j": r"P_{j}",
    "T_b": r"T_{b}",
    "T_l": r"T_{l}",
    "T_t": r"T_{t}",
    "T_u": r"T_{u}",
    "T_w": r"T_{w}",
    "Z_v": r"Z_{v}",
    "a_w": r"a_{w}",
    "c_b": r"c_{b}",
    "c_max": r"c_{max}",
    "f_90a": r"f_{90a}",
    "f_ca": r"f_{ca}",
    "f_ma": r"f_{ma}",
    "f_va": r"f_{va}",
    "f_vt": r"f_{vt}",
    "g_R": r"g_{R}",
    "g_k": r"g_{k}",
    "i_r": r"i_{r}",
    "k_j": r"k_{j}",
    "l_0x": r"l_{0x}",
    "l_0y": r"l_{0y}",
    "l_E": r"l_{E}",
    "l_W": r"l_{W}",
    "l_i": r"l_{i}",
    "l_min": r"l_{min}",
    "m_E": r"m_{E}",
    "n_l": r"n_{l}",
    "n_max": r"n_{max}",
    "n_min": r"n_{min}",
    "n_u": r"n_{u}",
    "q_Ek": r"q_{Ek}",
    "r_K": r"r_{K}",
    "r_R": r"r_{R}",
    "r_T": r"r_{T}",
    "s_max": r"s_{max}",
    "w_0": r"w_{0}",
    "γ_E": r"\gamma_{E}",
    "γ_w": r"\gamma_{w}",
    "σ_90": r"\sigma_{90}",
    "F_Rz": r"F_{Rz}",
    "F_Ry": r"F_{Ry}",
    "T_d": r"T_{d}",
    "λ_tot": r"\lambda_{tot}",
    "λ_f": r"\lambda_{f}",
    "F_t,Ed": r"F_{t,Ed}",
    "F_c,Ed": r"F_{c,Ed}",
    "F_t,Rd": r"F_{t,Rd}",
    "F_c,Rd": r"F_{c,Rd}",
    "F_b,Rk": r"F_{b,Rk}",
    "F_Rk": r"F_{Rk}",
    "a_min": r"a_{min}",
    "F_v,Ed": r"F_{v,Ed}",
    "t_n": r"t_{n}",
    "f_cd": r"f_{cd}",
    "f_cvd": r"f_{cvd}",
    "F_ax,Rd": r"F_{ax,Rd}",
    "τ_t": r"\tau_{t}",
    "τ_c": r"\tau_{c}",
    "F_v,Rd": r"F_{v,Rd}",
    "b_m": r"b_{m}",
    "σ_p,min": r"\sigma_{p,min}",
    "σ_p,0": r"\sigma_{p,0}",
    "μ_d": r"\mu_{d}",
    "σ_req": r"\sigma_{req}",
    "σ_max": r"\sigma_{max}",
    "σ_min": r"\sigma_{min}",
    "γ_M,fat": r"\gamma_{M,fat}",
    "n_ADT": r"n_{ADT}",
    "t_L": r"t_{L}",
    "κ_lim": r"\kappa_{lim}",
    "m_f": r"m_{f}",
    "N_obs": r"N_{obs}",
    "k_fat": r"k_{fat}",
    "f_fat,d": r"f_{fat,d}",
    "f_vert": r"f_{vert}",
    "f_hor": r"f_{hor}",
    "a_lim": r"a_{lim}",
    "a_hlim": r"a_{hlim}",
    "a_v1": r"a_{v1}",
    "a_vg": r"a_{vg}",
    "a_vs": r"a_{vs}",
    "a_vr": r"a_{vr}",
    "a_h1": r"a_{h1}",
    "a_hg": r"a_{hg}",
    "a_hs": r"a_{hs}",
    "q_t,d": r"q_{t,d}",
    "d_char": r"d_{char}",
    "d_end": r"d_{end}",
    "β_par": r"\beta_{par}",
    "t_0": r"t_{0}",
    "β_p": r"\beta_{p}",
    "t_f,test": r"t_{f,test}",
    "l_f": r"l_{f}",
    "d_char,n": r"d_{char,n}",
    "β_1": r"\beta_{1}",
    "β_2": r"\beta_{2}",
    "t_ins": r"t_{ins}",
    "t_c": r"t_{c}",
    "k_p1": r"k_{p1}",
    "k_p2": r"k_{p2}",
    "s_min": r"s_{min}",
    "u_d": r"u_{d}",
    "u_v": r"u_{v}",
    "r_h": r"r_{h}",
    "f_0": r"f_{0}",
    "f_i": r"f_{i}",
    "f_min": r"f_{min}",
    "f_tlk": r"f_{tlk}",
    "f_mjk": r"f_{mjk}",
    "f_vk": r"f_{vk}",
    "f_vk,min": r"f_{vk,min}",
    "f_mjk,min": r"f_{mjk,min}",
    "n_r0": r"n_{r0}",
    "n_r90": r"n_{r90}",
    "f_c90": r"f_{c90}",
    "u_m": r"u_{m}",
    "u_c": r"u_{c}",
    "u_t": r"u_{t}",
    "T_c": r"T_{c}",
    "T_v": r"T_{v}",
    "T_n": r"T_{n}",
    "f_t90": r"f_{t90}",
    "l_j": r"l_{j}",
    "A_g": r"A_{g}",
    "g_s": r"g_{s}",
    "r_s": r"r_{s}",
    "λ_w": r"\lambda_{w}",
    "w_t": r"w_{t}",
    "τ_s": r"\tau_{s}",
    "s_m": r"s_{m}",
    "d_i": r"d_{i}",
    "r_3": r"r_{3}",
    "I_s": r"I_{s}",
    "W_s": r"W_{s}",
    "M_k": r"M_{k}",
    "η_s": r"\eta_{s}",
    "M_w": r"M_{w}",
    "d_b": r"d_{b}",
    "d_t": r"d_{t}",
    "L_o": r"L_{o}",
    "D_G": r"D_{G}",
    "D_T": r"D_{T}",
    "L_i": r"L_{i}",
    "n_i": r"n_{i}",
    "S_1": r"S_{1}",
    "S_2": r"S_{2}",
    "F_s": r"F_{s}",
    "F_G": r"F_{G}",
    "M_p": r"M_{p}",
    "M_c": r"M_{c}",
    "z_c": r"z_{c}",
    "W_u": r"W_{u}",
    "h_F": r"h_{F}",
    "P_n": r"P_{n}",
    "σ_b": r"\sigma_{b}",
    "Z_n": r"Z_{n}",
    "s_n": r"s_{n}",
    "L_f": r"L_{f}",
    "L_g": r"L_{g}",
    "D_t": r"D_{t}",
    "D_b": r"D_{b}",
    "F_h": r"F_{h}",
    "N_cr": r"N_{cr}",
    "L_e": r"L_{e}",
    "s_x": r"s_{x}",
    "s_y": r"s_{y}",
    "p_a": r"p_{a}",
    "u_h": r"u_{h}",
    "A_max": r"A_{max}",
    "γ_F": r"\gamma_{F}",
    "σ_p": r"\sigma_{p}",
    "τ_p": r"\tau_{p}",
    "p_b": r"p_{b}",
    "τ_b": r"\tau_{b}",
    "z_r": r"z_{r}",
    "R_s": r"R_{s}",
    "H_R": r"H_{R}",
    "w_p": r"w_{p}",
    "L_s": r"L_{s}",
    "L_a": r"L_{a}",
    "θ_h": r"\theta_{h}",
    "S_t": r"S_{t}",
    "Q_m": r"Q_{m}",
    "Q_p": r"Q_{p}",
    "L_m": r"L_{m}",
    "L_p": r"L_{p}",
}

TIMBER = {
    "mechanical/J-5006": {
        "group": "timber-material",
        "slug": "j-5006-gb-imported-timber",
        "guidance": (
            "Take the grade from the stamp, then multiply the result by the factors of mechanical/J-5002 for "
            "the building and the loads. The checks of beams and columns take the values from there. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/J-5202": {
        "group": "timber-india",
        "slug": "j-5202-is883-species-stresses",
        "guidance": (
            "The same species has different values by origin, so choose the place that is closest. Teak from "
            "Uttar Pradesh is in group B and teak from Madhya Pradesh in group C. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/J-5204": {
        "group": "timber-nds",
        "slug": "j-5204-nds-lumber-design-values",
        "guidance": (
            "Give the species and grade from the stamp and the nominal size in inches. The result holds the "
            "factors that depend on size, position and moisture. Take it on to mechanical/J-5203 for load "
            "duration, or straight into the checks of beams and columns. It is part of the hosted service."
        ),
    },
    "mechanical/J-5205": {
        "group": "timber-nds",
        "slug": "j-5205-nds-glulam-design-values",
        "guidance": (
            "For a simple span under uniform load the length is the span. Use F_bV when the beam is held "
            "against lateral buckling. If it is not, find C_L with mechanical/J-6701 and use the lower of "
            "C_L and C_V. It is part of the hosted service."
        ),
    },
    "mechanical/J-6106": {
        "group": "timber-members",
        "slug": "j-6106-sawn-timber-beam-design",
        "guidance": (
            "Start with a width of about half of the depth you expect. For floors the deflection governs "
            "most of the time, so a better grade hardly helps, but a little more depth does. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/J-6204": {
        "group": "timber-members",
        "slug": "j-6204-sawn-timber-column-design",
        "guidance": (
            "Posts with a small load are ruled by the slenderness limit, not by strength. A side support in "
            "the weak direction then saves more timber than a better grade. Enter the eccentricity when a "
            "beam sits on one side of the post. It is part of the hosted service."
        ),
    },
    "mechanical/J-6412": {
        "group": "timber-members",
        "slug": "j-6412-ec5-timber-beam-design",
        "guidance": (
            "Deflection usually governs long beams and shear short ones. If bearing governs, a deeper beam "
            "does not help: make the support longer or the beam wider. Give the depth to check a beam that "
            "exists. It is part of the hosted service."
        ),
    },
    "mechanical/J-6709": {
        "group": "timber-nds",
        "slug": "j-6709-nds-beam-column-design",
        "guidance": (
            "Run the load cases with their own duration factors, because dead load alone can govern with "
            "0.9. For studs give the sheathing as support and leave unbraced_length out. Take the next size "
            "that you can buy, then check it by giving its real depth. It is part of the hosted service."
        ),
    },
    "mechanical/J-7010": {
        "group": "timber-joints",
        "slug": "j-7010-bolted-timber-joint-design",
        "guidance": (
            "Try two or three bolt sizes. Thin bolts fail by bending, which is tough and warns before the "
            "end; thick bolts in thin timber crush or split it. If the net section stops you, use fewer rows "
            "with more bolts in each. It is part of the hosted service."
        ),
    },
    "mechanical/J-7107": {
        "group": "timber-joints",
        "slug": "j-7107-truss-plate-splice-design",
        "guidance": (
            "Enter the strengths of one type of plate and compare types by the plate area. If the tension of "
            "the plate governs, a longer plate does not help: take a wider one, with a filler if it stands "
            "out from the chord. Place splices near a quarter of the panel, where the moment is small. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/J-7215": {
        "group": "timber-joints-en",
        "slug": "j-7215-ec5-bolted-joint-design",
        "guidance": (
            "Slender fasteners bend before the timber splits, so several thin dowels beat a few thick bolts. "
            "A slotted-in plate gives two shear planes and hides the steel, which also helps in a fire. If "
            "block shear governs, more rows or a longer row help more than thicker fasteners. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/J-7507": {
        "group": "timber-joints-nds",
        "slug": "j-7507-nds-bolted-joint-design",
        "guidance": (
            "Put the load duration factor into the factor and into both wood strengths. If the wood tears "
            "out first, more bolts in a row or thicker members help; if the bolts govern, try the next "
            "diameter. Mode 4 or 3 is the tough failure to aim for. It is part of the hosted service."
        ),
    },
    "mechanical/J-8011": {
        "group": "timber-systems",
        "slug": "j-8011-timber-house-lateral",
        "guidance": (
            "Hold-downs of the lowest storey usually govern short walls: longer walls help more than "
            "stronger panels. Give the drift its own characteristic force with service_share. For an "
            "earthquake take the factor of Table 4.2.10 from mechanical/J-9102. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/J-8105": {
        "group": "timber-systems",
        "slug": "j-8105-gb-light-truss-design",
        "guidance": (
            "The top chord usually governs through bending between the nodes: more panels help more than "
            "deeper wood. If the webs govern, hold them at the middle. Load on one half of the roof often "
            "gives the largest web forces. It is part of the hosted service."
        ),
    },
    "mechanical/J-8307": {
        "group": "timber-systems",
        "slug": "j-8307-gb-clt-floor-design",
        "guidance": (
            "Deflection governs most floors. More depth in the outer layers helps more than an extra cross "
            "layer. The strength comes from Annex D or Table 4.3.1-3 for the wood of the outer layers. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/J-8503": {
        "group": "timber-systems",
        "slug": "j-8503-timber-joist-span",
        "guidance": (
            "Use this to fill a span table for a floor or to see quickly whether a joist from the store will "
            "do. Include the weight of the joist itself in the dead load. It is part of the hosted service."
        ),
    },
    "mechanical/J-5101": {
        "group": "timber-material",
        "slug": "j-5101-eurocode-timber-design-strength",
        "featured_case": "J-5101-V1",
        "guidance": (
            "Take the characteristic strength from the strength class of the timber, for example 24 MPa "
            "in bending for C24. Timber is weaker under a load that stays, so run the calculation once "
            "with all loads and once with the permanent ones only. Then use the design strength in the "
            "checks for bending, shear or columns."
        ),
        "formulas_latex": [
            r"f_d = k_{mod} \frac{k f_k}{\gamma_M}",
            r"k_{mod} \text{ from Table 3.1}, \quad \gamma_M \text{ from Table 2.3}",
        ],
    },
    "mechanical/J-5102": {
        "group": "timber-material",
        "slug": "j-5102-timber-size-system-factor",
        "featured_case": "J-5102-V1",
        "guidance": (
            "Use the result for bending or tension only; compression and shear get no size factor. Floor "
            "joists under a common deck often qualify for the system factor, a single beam does not."
        ),
        "formulas_latex": [
            r"\text{solid:} \quad k_h = \min\left(\left(\frac{150}{h}\right)^{0.2}, 1.3\right) \text{ for } h < 150\,\mathrm{mm}",
            r"\text{glulam:} \quad k_h = \min\left(\left(\frac{600}{h}\right)^{0.1}, 1.1\right) \text{ for } h < 600\,\mathrm{mm}",
            r"\text{LVL:} \quad k_h = \min\left(\left(\frac{300}{h}\right)^s, 1.2\right) \text{ in bending}, \; \min\left(\left(\frac{3000}{l}\right)^{s/2}, 1.1\right) \text{ in tension}",
            r"k = k_h k_{sys}, \quad k_{sys} = 1.1 \text{ with load sharing}",
        ],
    },
    "mechanical/J-5103": {
        "group": "timber-material",
        "slug": "j-5103-eurocode-timber-creep-stiffness",
        "featured_case": "J-5103-V1",
        "guidance": (
            "Needed where parts with different creep work together, such as timber with OSB or concrete: "
            "the part that creeps more sheds load to the other. Check the structure at the start with the "
            "mean values and at the end with the final ones."
        ),
        "formulas_latex": [
            r"\text{service:} \quad E_{fin} = \frac{E_{mean}}{1 + k_{def}}",
            r"\text{ultimate:} \quad E_{fin} = \frac{E_{mean}}{1 + \psi_2 k_{def}}",
            r"k_{def} \text{ from Table 3.2}, \; +1.0 \text{ if wet timber dries under load, doubled for a joint}",
        ],
    },
    "mechanical/J-6401": {
        "group": "timber-members",
        "slug": "j-6401-timber-tension-compression-bearing",
        "featured_case": "J-6401-V1",
        "guidance": (
            "Bearing across the grain often decides the support of a timber beam, since the strength "
            "there is only a tenth of that along the grain. Give the distance to the next load: closer "
            "than twice the beam depth, the increase is lost. If it does not work, make the support "
            "longer or put a steel plate on the beam."
        ),
        "formulas_latex": [
            r"\text{along the grain:} \quad \sigma_d = \frac{F}{b h - A_h} \le f_d",
            r"\text{across the grain:} \quad \sigma_d = \frac{F}{b l_{ef}} \le k_{c,90} f_d",
            r"l_{ef} = l + \min(30, a, l) + \min(30, l, l_1/2) \quad (\mathrm{mm})",
            r"k_{c,90} = 1.25, \; 1.5 \text{ (sill: solid, glulam)}, \; 1.5, \; 1.75 \text{ (separate supports) for softwood with } l_1 \ge 2h, \text{ else } 1",
        ],
    },
    "mechanical/J-6403": {
        "group": "timber-members",
        "slug": "j-6403-eurocode-timber-bending",
        "featured_case": "J-6403-V1",
        "guidance": (
            "Start the design of a beam here, but expect deflection to decide long beams: check "
            "mechanical/J-6411 early. A purlin on a sloping roof bends about both axes, so split the load "
            "into its two parts. Turning the section upright is the cheapest gain, since the capacity "
            "grows with the square of the depth."
        ),
        "formulas_latex": [
            r"\sigma_{m,y,d} = \frac{6 M_y}{b h^2}, \quad \sigma_{m,z,d} = \frac{6 M_z}{h b^2}",
            r"\frac{\sigma_{m,y,d}}{f_{m,y,d}} + k_m \frac{\sigma_{m,z,d}}{f_{m,z,d}} \le 1",
            r"k_m \frac{\sigma_{m,y,d}}{f_{m,y,d}} + \frac{\sigma_{m,z,d}}{f_{m,z,d}} \le 1",
            r"k_m = 0.7 \text{ for timber}, \; 1.0 \text{ for boards}",
        ],
    },
    "mechanical/J-6404": {
        "group": "timber-members",
        "slug": "j-6404-eurocode-timber-shear-torsion",
        "featured_case": "J-6404-V1",
        "guidance": (
            "Shear governs short beams with heavy loads. Drying cracks near the supports are why the code "
            "counts only two thirds of the width. Torsion comes in where loads hang on one side of a "
            "beam; better remove it with a changed detail than carry it."
        ),
        "formulas_latex": [
            r"\text{rectangle:} \quad \tau_d = \frac{1.5 V}{k_{cr} b h}, \quad \text{circle:} \quad \tau_d = \frac{4 V}{3 k_{cr} A}",
            r"\tau_{tor,d} = \frac{T}{\alpha h b^2} \text{ (rectangle, by theory)}, \quad \frac{16 T}{\pi b^3} \text{ (circle)}",
            r"k_{shape} = \min\left(1 + 0.15\frac{h}{b}, 2\right) \text{ (rectangle)}, \; 1.2 \text{ (circle)}",
            r"U = \max\left(\frac{\tau_d}{f_{v,d}}, \frac{\tau_{tor,d}}{k_{shape} f_{v,d}}\right)",
        ],
    },
    "mechanical/J-6405": {
        "group": "timber-members",
        "slug": "j-6405-timber-bending-axial-section",
        "featured_case": "J-6405-V1",
        "guidance": (
            "Typical for the bottom chord of a truss that carries a ceiling, or a rafter with a tie. For "
            "tension this check is complete. For compression it covers only the most stressed section, so "
            "follow with mechanical/J-6406."
        ),
        "formulas_latex": [
            r"\text{tension:} \quad U_N = \frac{\sigma_{0,d}}{f_{0,d}}",
            r"\text{compression:} \quad U_N = \left(\frac{\sigma_{0,d}}{f_{0,d}}\right)^2",
            r"U = U_N + \max\left(\frac{\sigma_{m,y,d}}{f_{m,y,d}} + k_m \frac{\sigma_{m,z,d}}{f_{m,z,d}}, \; k_m \frac{\sigma_{m,y,d}}{f_{m,y,d}} + \frac{\sigma_{m,z,d}}{f_{m,z,d}}\right)",
        ],
    },
    "mechanical/J-6406": {
        "group": "timber-members",
        "slug": "j-6406-eurocode-timber-column-buckling",
        "featured_case": "J-6406-V1",
        "guidance": (
            "The weak axis nearly always decides, so hold the column in that direction with rails or "
            "sheathing and give the shorter buckling length. Use a strength and a modulus of the same "
            "class: 21 MPa and 7400 MPa for C24. The strength for the slenderness is the characteristic "
            "one, the check itself uses the design value."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l \sqrt{12}}{h}, \quad \lambda_{rel} = \frac{\lambda}{\pi}\sqrt{\frac{f_{c,0,k}}{E_{0,05}}}",
            r"k = 0.5\left(1 + \beta_c (\lambda_{rel} - 0.3) + \lambda_{rel}^2\right), \quad k_c = \frac{1}{k + \sqrt{k^2 - \lambda_{rel}^2}}",
            r"\frac{\sigma_{c,0,d}}{k_{c,y} f_{c,0,d}} + \frac{\sigma_{m,y,d}}{f_{m,y,d}} + k_m \frac{\sigma_{m,z,d}}{f_{m,z,d}} \le 1",
            r"\frac{\sigma_{c,0,d}}{k_{c,z} f_{c,0,d}} + k_m \frac{\sigma_{m,y,d}}{f_{m,y,d}} + \frac{\sigma_{m,z,d}}{f_{m,z,d}} \le 1",
            r"\text{both } \lambda_{rel} \le 0.3: \; \left(\frac{\sigma_{c,0,d}}{f_{c,0,d}}\right)^2 \text{ in place of the first term}; \quad \beta_c = 0.2 \text{ (solid)}, \; 0.1 \text{ (glulam, LVL)}; \quad k_m = 0.7",
        ],
    },
    "mechanical/J-6407": {
        "group": "timber-members",
        "slug": "j-6407-timber-beam-lateral-buckling",
        "featured_case": "J-6407-V1",
        "guidance": (
            "Deep and narrow glulam beams buckle during erection before the roof holds them, so check "
            "that stage with the full span. In service take the distance between purlins or bracing "
            "points as the span. Width helps far more than depth here: the critical stress grows with its "
            "square."
        ),
        "formulas_latex": [
            r"\sigma_{m,d} \le k_{crit} f_{m,y,d}, \quad \lambda_{rel,m} = \sqrt{\frac{f_{m,k}}{\sigma_{m,crit}}}",
            r"\text{softwood:} \quad \sigma_{m,crit} = \frac{0.78 b^2 E_{0,05}}{h l_{ef}}",
            r"\text{general:} \quad \sigma_{m,crit} = \frac{\pi \sqrt{E_{0,05} I_z G_{0,05} I_{tor}}}{l_{ef} W_y}",
            r"k_{crit} = 1 \;(\lambda_{rel,m} \le 0.75), \quad 1.56 - 0.75\lambda_{rel,m} \;(\le 1.4), \quad \frac{1}{\lambda_{rel,m}^2} \text{ (above)}",
            r"l_{ef} = r l + 2h \text{ (load on the compression edge)}, \; -0.5h \text{ (tension edge)}; \quad r \text{ from Table 6.1}",
            r"\text{with compression:} \quad u = \frac{\sigma_{m,d}}{k_{crit} f_{m,y,d}}, \quad U = \max(u,\, u^2 + U_c) \le 1",
        ],
    },
    "mechanical/J-6410": {
        "group": "timber-members",
        "slug": "j-6410-eurocode-timber-notched-beam",
        "featured_case": "J-6410-V1",
        "guidance": (
            "A square notch at the bottom opens a crack along the grain and can halve the strength of the "
            "beam or worse. Keep the support close to the corner, taper the notch, or move it to the top. "
            "If the beam still fails, hang it in a joist hanger rather than notching it."
        ),
        "formulas_latex": [
            r"\tau_d = \frac{1.5 V}{k_{cr} b h_{ef}} \le k_v f_{v,d}",
            r"k_v = \min\left(1, \; \frac{k_n\left(1 + \frac{1.1 i^{1.5}}{\sqrt{h}}\right)}{\sqrt{h}\left(\sqrt{\alpha(1 - \alpha)} + 0.8\frac{x}{h}\sqrt{\frac{1}{\alpha} - \alpha^2}\right)}\right)",
            r"\alpha = \frac{h_{ef}}{h}, \quad k_n = 5 \text{ (solid)}, \; 6.5 \text{ (glulam)}, \; 4.5 \text{ (LVL)}; \quad \text{notch on the opposite side:} \; k_v = 1",
        ],
    },
    "mechanical/J-6411": {
        "group": "timber-members",
        "slug": "j-6411-timber-beam-final-deflection",
        "featured_case": "J-6411-V1",
        "guidance": (
            "Deflection decides most floor joists and long roof beams, so begin with it. Under a lasting "
            "load the sag grows by 60 % in a heated room and triples in the open. A precamber hides the "
            "sag from permanent load but does not make a floor feel stiffer."
        ),
        "formulas_latex": [
            r"\text{simple:} \quad w = \frac{5 p l^4}{384 E_{mean} I} + \frac{1.2 p l^2}{8 G_{mean} A}",
            r"\text{cantilever:} \quad w = \frac{p l^4}{8 E_{mean} I} + \frac{1.2 p l^2}{2 G_{mean} A}",
            r"w_{inst} = w_g + w_q",
            r"w_{fin} = w_g (1 + k_{def}) + w_q (1 + \psi_2 k_{def}), \quad w_{net,fin} = w_{fin} - w_c",
            r"\text{limits } \frac{l}{300}, \frac{l}{250}, \frac{l}{150} \text{ (cantilever } \frac{l}{150}, \frac{l}{125}, \frac{l}{75}\text{) unless given}",
        ],
    },
    "mechanical/J-5001": {
        "group": "timber-material",
        "slug": "j-5001-gb-sawn-timber-strength",
        "featured_case": "J-5001-V1",
        "guidance": (
            "These are design values: the partial factor is already inside, so do not divide again. They "
            "hold for 50 years, dry use and normal loads. For logs, wet timber, use in the open or "
            "permanent load alone, take the factors from mechanical/J-5002."
        ),
        "formulas_latex": [
            r"f = k f_{\text{table}} \quad \text{(Table 4.3.1-3)}",
        ],
    },
    "mechanical/J-5002": {
        "group": "timber-material",
        "slug": "j-5002-gb-timber-strength-adjustment",
        "featured_case": "J-5002-V1",
        "guidance": (
            "Run it once for the full load and once with permanent load alone if that load dominates; the "
            "second check has a factor of 0.8. Multiply each table strength with its own factor. Timber "
            "of the TC and TB grades has no factor for snow or wind, while dimension lumber and glulam "
            "have."
        ),
        "formulas_latex": [
            r"\text{each factor is the product of the ones that apply}",
            r"\text{strength: open air } 0.9, \text{ heat } 0.8, \text{ permanent load } 0.8, \text{ structure } 0.9, \text{ short situation } 1.2",
            r"\text{modulus: open air } 0.85, \text{ heat } 0.8, \text{ permanent load } 0.8",
            r"\text{life: } 1.1, \; 1.05, \; 1.0, \; 0.9 \text{ for } 5, 25, 50, 100 \text{ years}",
            r"k_d = 0.83 + 0.17\rho \le 1; \quad \text{snow } 0.83, \text{ wind } 0.91 \text{ (dimension lumber, engineered timber)}",
        ],
    },
    "mechanical/J-5003": {
        "group": "timber-material",
        "slug": "j-5003-bearing-angle-to-grain",
        "featured_case": "J-5003-V1",
        "guidance": (
            "Used for the notched joint between the rafter and the tie of a truss, where the angle is the "
            "slope of the rafter. The strength falls fast between 20° and 60°, so a steep rafter needs a "
            "deeper notch."
        ),
        "formulas_latex": [
            r"\alpha \le 10^\circ: \quad f_{c\alpha} = f_c",
            r"\alpha > 10^\circ: \quad f_{c\alpha} = \frac{f_c}{1 + \left(\frac{f_c}{f_{c,90}} - 1\right)\frac{\alpha - 10^\circ}{80^\circ}\sin\alpha}",
        ],
    },
    "mechanical/J-5004": {
        "group": "timber-material",
        "slug": "j-5004-chinese-dimension-lumber-strength",
        "featured_case": "J-5004-V1",
        "guidance": (
            "For joists, studs and rafters of light timber frames from Chinese mills. The strengths in "
            "the table are for a depth of 285 mm, so smaller sections gain up to half in bending and "
            "tension. Larch is stiffer than fir, but its lower grades are weak in tension."
        ),
        "formulas_latex": [
            r"f = k_{size} f_{\text{table}} \quad \text{(Tables 4.3.4 and 4.3.9-3)}",
        ],
    },
    "mechanical/J-5005": {
        "group": "timber-material",
        "slug": "j-5005-gb-glulam-design-strength",
        "featured_case": "J-5005-V1",
        "guidance": (
            "Beams usually take a symmetric layup with strong outer layers, columns and ties one with "
            "equal layers. An asymmetric beam is weaker upside down, so mark its top and check any moment "
            "over a support with the lower value."
        ),
        "formulas_latex": [
            r"\text{strengths from Tables 4.3.6-1 to 4.3.6-5}",
            r"\text{load on the narrow edges of TCYD and TCYF:} \quad 0.7 f_m, \; 0.9 E",
        ],
    },
    "mechanical/J-6001": {
        "group": "timber-members",
        "slug": "j-6001-gb-timber-tension-member",
        "featured_case": "J-6001-V1",
        "guidance": (
            "Holes that are staggered along the grain still count together if they lie within 150 mm, "
            "since the crack jumps from one to the next. In a truss, check the tie at the notched joint "
            "of the support, where the notch and the safety bolt both take from the section."
        ),
        "formulas_latex": [
            r"\frac{N}{A_n} \le f_t",
            r"A_n = b (h - d)",
        ],
    },
    "mechanical/J-6002": {
        "group": "timber-members",
        "slug": "j-6002-gb-timber-column",
        "featured_case": "J-6002-V1",
        "guidance": (
            "The stability factor depends only on the slenderness and the group of the timber, so for "
            "sawn timber and logs no characteristic strength is needed. For a log, take the diameter at "
            "mid-height: it grows by about 9 mm per metre from the thin end."
        ),
        "formulas_latex": [
            r"\frac{N}{A_n} \le f_c, \quad \frac{N}{\varphi A_0} \le f_c",
            r"\lambda = \frac{l_0}{i}, \quad \lambda_c = c_c\sqrt{\frac{\beta E_k}{f_{ck}}}",
            r"\lambda > \lambda_c: \quad \varphi = \frac{a_c \pi^2 \beta E_k}{\lambda^2 f_{ck}}",
            r"\lambda \le \lambda_c: \quad \varphi = \frac{1}{1 + \frac{\lambda^2 f_{ck}}{b_c \pi^2 \beta E_k}}",
            r"A_0 = A, \; 0.9A \text{ (notch inside)}, \; A_n \text{ (notches on both edges)}",
        ],
    },
    "mechanical/J-6003": {
        "group": "timber-members",
        "slug": "j-6003-timber-column-slenderness",
        "featured_case": "J-6003-V1",
        "guidance": (
            "Most timber columns count as pinned at both ends. The factors are a little above the ones of "
            "theory, since no real end is fully fixed. Run it for both directions and carry the two "
            "effective lengths to mechanical/J-6002."
        ),
        "formulas_latex": [
            r"l_0 = k_l l, \quad \lambda = \frac{l_0}{i} \le \lambda_{lim}",
            r"k_l = 0.65, \; 0.8, \; 1.0, \; 1.2, \; 2.1, \; 2.4 \text{ in the order of the choices}",
            r"i = \frac{h}{\sqrt{12}} \text{ (rectangle)}, \; \frac{h}{4} \text{ (circle)}",
            r"\lambda_{lim} = 120 \text{ (main)}, \; 150 \text{ (other)}, \; 200 \text{ (bracing)}",
        ],
    },
    "mechanical/J-6007": {
        "group": "timber-members",
        "slug": "j-6007-gb-timber-bearing",
        "featured_case": "J-6007-V1",
        "guidance": (
            "Beams on narrow supports often fail this check first, since timber is weak across the grain. "
            "A longer support helps directly; a steel plate helps only if it is stiff enough to spread "
            "the load."
        ),
        "formulas_latex": [
            r"\frac{N_c}{b l_b K_B K_{Zcp}} \le f_{c,90} \text{ (across the grain)}",
            r"\frac{N_c}{b l_b} \le f_{c\alpha} \text{ (at an angle)}",
            r"f_{c\alpha} = \frac{f_c}{1 + \left(\frac{f_c}{f_{c,90}} - 1\right)\frac{\alpha - 10^\circ}{80^\circ}\sin\alpha}, \quad f_c \text{ up to } 10^\circ",
            r"K_B \text{ from Table 5.2.8-1}, \quad K_{Zcp} = 1 + 0.15(r - 1), \; 1 \text{ to } 1.15",
        ],
    },
    "mechanical/J-6101": {
        "group": "timber-members",
        "slug": "j-6101-gb-timber-beam-bending",
        "featured_case": "J-6101-V1",
        "guidance": (
            "Beams up to four times as deep as wide need no check for lateral stability. For deeper ones, "
            "purlins and decks do double duty: they raise the allowed ratio and shorten the free length. "
            "In practice deflection often sets the depth, so see mechanical/J-6104 as well."
        ),
        "formulas_latex": [
            r"\frac{M}{W_n} \le f_m, \quad \frac{M}{\varphi_l W_n} \le f_m",
            r"\lambda_B = \sqrt{\frac{l_e h}{b^2}} \le 50, \quad \lambda_m = 0.9\sqrt{\frac{\beta E_k}{f_{mk}}}",
            r"\lambda_B > \lambda_m: \quad \varphi_l = \frac{0.7 \beta E_k}{\lambda_B^2 f_{mk}}",
            r"\lambda_B \le \lambda_m: \quad \varphi_l = \frac{1}{1 + \frac{\lambda_B^2 f_{mk}}{4.9 \beta E_k}}",
            r"\varphi_l = 1 \text{ for } \frac{h}{b} \text{ up to } 4 \text{ (none)}, \; 5 \text{ (purlins)}, \; 6.5 \text{ (decked)}, \; 7.5 \text{ (decked and blocked)}, \; 9 \text{ (both edges)}",
        ],
    },
    "mechanical/J-6102": {
        "group": "timber-members",
        "slug": "j-6102-gb-timber-beam-shear",
        "featured_case": "J-6102-V1",
        "guidance": (
            "Shear seldom governs a long beam, so the standard asks for it mainly on short spans and with "
            "large loads near the supports. The load next to the support runs into it directly through "
            "the timber, which is why it does not count."
        ),
        "formulas_latex": [
            r"\frac{V S}{I b} \le f_v: \quad \tau_v = \frac{1.5 V_d}{b h} \text{ (rectangle)}, \; \frac{16 V_d}{3 \pi b^2} \text{ (circle)}",
            r"V_d = V + q\left(\frac{l}{2} - h\right), \text{ load on the top face}",
        ],
    },
    "mechanical/J-6103": {
        "group": "timber-members",
        "slug": "j-6103-gb-notched-timber-beam",
        "featured_case": "J-6103-V1",
        "guidance": (
            "The capacity falls with the cube of the net depth: a notch of a quarter leaves only 42 % of "
            "the shear capacity. Use the full shear force here, also from load close to the support."
        ),
        "formulas_latex": [
            r"\frac{3 V}{2 b h_n}\left(\frac{h}{h_n}\right)^2 \le f_v",
            r"\frac{h - h_n}{h} \le \frac{1}{4} \text{ (sawn)}, \; \frac{1}{10} \text{ (glulam)}",
        ],
    },
    "mechanical/J-6104": {
        "group": "timber-members",
        "slug": "j-6104-gb-timber-beam-deflection",
        "featured_case": "J-6104-V1",
        "guidance": (
            "Use the characteristic loads here, not the design loads. For long floor beams and purlins "
            "this check decides the depth. The stiffness grows with the cube of the depth, so a little "
            "more depth helps a lot."
        ),
        "formulas_latex": [
            r"w = \frac{5 q_k l^4}{384 E I} + \frac{P l^3}{48 E I} \le w_{lim}",
            r"\text{log:} \quad I = \frac{\pi d_m^4}{64}, \quad d_m = b + 9\,\mathrm{mm/m} \cdot \frac{l}{2}",
            r"w_{lim} = \frac{l}{n}; \quad n = 200, 250 \text{ (purlin up to 3.3 m, above)}, \; 150 \text{ (rafter)}, \; 250 \text{ (ceiling, floor)}, \; 360, 250 \text{ (stud)}, \; 120, 180, 240 \text{ (roof beam)}",
        ],
    },
    "mechanical/J-6105": {
        "group": "timber-members",
        "slug": "j-6105-gb-timber-purlin-biaxial",
        "featured_case": "J-6105-V1",
        "guidance": (
            "On a steep roof the weak axis takes a growing share, so a square section can beat a tall "
            "one. Sag rods or a stiff deck cut the bending along the roof. Snow and tiles are vertical "
            "loads; give them per metre of purlin, after the slope has been taken into account."
        ),
        "formulas_latex": [
            r"M_x = \frac{q l^2 \cos\alpha}{8}, \quad M_y = \frac{q l^2 \sin\alpha}{8}",
            r"\frac{M_x}{W_{nx} f_{mx}} + \frac{M_y}{W_{ny} f_{my}} \le 1",
            r"w = \sqrt{w_x^2 + w_y^2} \le \frac{l}{200} \text{ up to 3.3 m}, \; \frac{l}{250} \text{ above}",
        ],
    },
    "mechanical/J-6201": {
        "group": "timber-members",
        "slug": "j-6201-gb-timber-tension-bending",
        "featured_case": "J-6201-V1",
        "guidance": (
            "The usual case is a bottom chord with a ceiling hung between the joints. A notch at the "
            "joint also shifts the centre of the net section by half its depth: enter that as the "
            "eccentricity, or place the support so that the forces meet on the net axis."
        ),
        "formulas_latex": [
            r"\frac{N}{A_n f_t} + \frac{M}{W_n f_m} \le 1",
            r"A_n = b (h - d), \quad W_n = \frac{b (h - d)^2}{6} \text{ (cut from one edge)}",
        ],
    },
    "mechanical/J-6202": {
        "group": "timber-members",
        "slug": "j-6202-gb-timber-beam-column",
        "featured_case": "J-6202-V1",
        "guidance": (
            "Use it for posts in outer walls with wind, top chords with purlins between the joints, and "
            "columns with a load off centre. Sheathing that holds a wall stud in the plane of the wall "
            "allows a short effective length there. If the buckling check fails by a little, more depth "
            "helps most."
        ),
        "formulas_latex": [
            r"\frac{N}{A f_c} + \frac{M_0 + N e_0}{W f_m} \le 1",
            r"\frac{N}{\varphi_x \varphi_m A} \le f_c, \quad \varphi_m = (1 - k)^2 (1 - k_0)",
            r"k = \frac{N e_0 + M_0}{W f_m\left(1 + \sqrt{\frac{N}{A f_c}}\right)}, \quad k_0 = \frac{N e_0}{W f_m\left(1 + \sqrt{\frac{N}{A f_c}}\right)}",
            r"\frac{N}{\varphi_y A f_c} + \left(\frac{M_0 + N e_0}{\varphi_l W f_m}\right)^2 \le 1",
        ],
    },
    "mechanical/J-7001": {
        "group": "timber-joints",
        "slug": "j-7001-single-step-joint",
        "featured_case": "J-7001-V1",
        "guidance": (
            "Shear at the end of the chord fails suddenly, so it deserves more reserve than bearing. A "
            "length beyond 8 times the notch does not count. If one step is not enough, go to two steps "
            "before you cut deeper than a third of the chord."
        ),
        "formulas_latex": [
            r"\frac{N}{A_c} \le f_{c\alpha}, \quad A_c = \frac{b_v h_c}{\cos\alpha}",
            r"\frac{N\cos\alpha}{l_v b_v} \le \psi_v f_v, \quad l_v \le 8 h_c",
            r"\psi_v = 0.95,\; 0.89,\; 0.77,\; 0.70,\; 0.64 \text{ for } l_v/h_c = 4.5,\; 5,\; 6,\; 7,\; 8",
        ],
    },
    "mechanical/J-7002": {
        "group": "timber-joints",
        "slug": "j-7002-double-step-joint",
        "featured_case": "J-7002-V1",
        "guidance": (
            "Two steps share the bearing and give a longer shear plane, so the joint carries far more "
            "than one step of the same depth. The gain only comes true if both faces fit tightly, so it "
            "asks for careful work."
        ),
        "formulas_latex": [
            r"\frac{N}{A_c} \le f_{c\alpha}, \quad A_c = \frac{b_v (h_{c1} + h_c)}{\cos\alpha}",
            r"\frac{N\cos\alpha}{l_v b_v} \le \psi_v f_v, \quad l_v \le 10 h_c",
            r"\psi_v = 1.0,\; 0.93,\; 0.85,\; 0.71 \text{ for } l_v/h_c = 6,\; 7,\; 8,\; 10",
        ],
    },
    "mechanical/J-7003": {
        "group": "timber-joints",
        "slug": "j-7003-step-joint-safety-bolt",
        "featured_case": "J-7003-V1",
        "guidance": (
            "The flatter the strut, the larger the pull: at 20° it is 0.84 of the force in the strut, at "
            "30° it is 0.58. Size the washer below the nut with mechanical/J-7013."
        ),
        "formulas_latex": [
            r"N_b = N\tan(60^\circ - \alpha)",
            r"N_b \le 1.25 f_{tb}\, n A_e",
        ],
    },
    "mechanical/J-7004": {
        "group": "timber-joints",
        "slug": "j-7004-gb-dowel-type-fastener",
        "featured_case": "J-7004-V1",
        "guidance": (
            "Mode IV, with two hinges in the fastener, gives a tough joint; aim for it with thick members "
            "and slender fasteners. Modes I and II mean that the timber is too thin for the diameter, so "
            "more thin bolts do better than a few thick ones."
        ),
        "formulas_latex": [
            r"Z_d = C_m C_n C_t k_g\, k_{min} t_s d f_{es}",
            r"R_e = \frac{f_{em}}{f_{es}}, \quad R_t = \frac{t_m}{t_s}",
            r"k_1 = \frac{\min(R_e R_t, 1)}{\gamma_1} \text{ (single)}, \quad \frac{\min(R_e R_t, 2)}{2\gamma_1} \text{ (double)}",
            r"k_2 = \frac{\sqrt{R_e + 2R_e^2(1 + R_t + R_t^2) + R_t^2 R_e^3} - R_e(1 + R_t)}{\gamma_2 (1 + R_e)} \text{ (single)}",
            r"k_{3m} = \frac{R_t R_e}{\gamma_3 (1 + 2R_e)}\left[\sqrt{2(1 + R_e) + \frac{1.647(1 + 2R_e)k_{ep}f_{yk}d^2}{3R_e R_t^2 f_{es}t_s^2}} - 1\right] \text{ (single)}",
            r"k_{3s} = \frac{R_e}{\gamma_3 (2 + R_e)}\left[\sqrt{\frac{2(1 + R_e)}{R_e} + \frac{1.647\,c\,k_{ep}f_{yk}d^2}{3R_e f_{es}t_s^2}} - 1\right], \quad c = \min(1 + 2R_e,\; 2 + R_e)",
            r"k_4 = \frac{d}{\gamma_4 t_s}\sqrt{\frac{1.647 R_e k_{ep} f_{yk}}{3(1 + R_e)f_{es}}}",
        ],
    },
    "mechanical/J-7005": {
        "group": "timber-joints",
        "slug": "j-7005-gb-embedment-strength",
        "featured_case": "J-7005-V1",
        "guidance": (
            "Run it once for each member of the joint. Across the grain a thick bolt gets much less "
            "strength than a thin one, while along the grain the diameter does not matter."
        ),
        "formulas_latex": [
            r"d \ge 6 \text{ mm}: \quad f_{e,0} = 77G, \quad f_{e,90} = \frac{212 G^{1.45}}{\sqrt{d}}",
            r"f_e = \frac{f_{e,0} f_{e,90}}{f_{e,0}\sin^2\alpha + f_{e,90}\cos^2\alpha}",
            r"d < 6 \text{ mm}: \quad f_e = 115 G^{1.84}",
            r"\text{steel: } f_e = 1.1 f_{cb}; \quad \text{concrete: } f_e = 1.57 f_{cu}",
        ],
    },
    "mechanical/J-7008": {
        "group": "timber-joints",
        "slug": "j-7008-lag-screw-withdrawal",
        "featured_case": "J-7008-V1",
        "guidance": (
            "The capacity grows in step with the length of the thread, so a longer screw helps more than "
            "a thicker one. Avoid screws in end grain for lasting pull: the standard allows only three "
            "quarters."
        ),
        "formulas_latex": [
            r"W_r = 43.2 G^{3/2} d^{3/4}",
            r"W_d = C_m C_t k_g C_{eg} W_r, \quad C_{eg} = 0.75 \text{ along the grain}",
            r"Z_{d\alpha} = \frac{W_d h_d Z_d}{W_d h_d\cos^2\alpha + Z_d\sin^2\alpha}",
        ],
    },
    "mechanical/J-7009": {
        "group": "timber-joints",
        "slug": "j-7009-gb-timber-fastener-spacing",
        "featured_case": "J-7009-V1",
        "guidance": (
            "The end distance of 7 diameters on the loaded side is the one that is most often missed: "
            "with a 16 mm bolt it is 112 mm. Nails that are driven without a hole split the timber more "
            "easily and need twice the space."
        ),
        "formulas_latex": [
            r"\text{along: } e_1 = 7d \text{ (loaded) or } 4d, \; e_2 = 1.5d, \text{ for } m > 6 \text{ also } r/2, \; s = 4d, \; r = 2d",
            r"\text{across: } e_1 = 4d, \; e_2 = 4d \text{ (loaded) or } 1.5d, \; s = 4d, \; r = 2.5d \; (m \le 2), \; \tfrac{(5m + 10)d}{8}, \; 5d \; (m \ge 6)",
            r"\text{withdrawal: } e_1 = 4d, \; e_2 = 1.5d, \; s = r = 4d",
        ],
    },
    "mechanical/J-7013": {
        "group": "timber-joints",
        "slug": "j-7013-timber-tie-rod-washer",
        "featured_case": "J-7013-V1",
        "guidance": (
            "Timber is weak across the grain, so the washer is often much larger than one for steelwork. "
            "The thickness depends only on the force, not on the side: round both up to a plate you can "
            "buy."
        ),
        "formulas_latex": [
            r"N \le k\, n A_e f_t, \quad k = 1 \text{ (one rod)}, \; 0.85 \text{ (two rods)}",
            r"A_w = \frac{N}{n f_{c\alpha}}, \quad b = \sqrt{A_w + \frac{\pi d^2}{4}}",
            r"t_w = \sqrt{\frac{N}{2 n f_s}}",
        ],
    },
    "mechanical/J-7101": {
        "group": "timber-joints",
        "slug": "j-7101-truss-plate-teeth",
        "featured_case": "J-7101-V1",
        "guidance": (
            "Check each member of a joint with its own area and force. Where chords in compression are "
            "spliced, the teeth on each side must still carry 65 % of the force (6.3.13). Afterwards "
            "check the steel with mechanical/J-7102 and J-7103 and the slip with J-7104."
        ),
        "formulas_latex": [
            r"N_r = n_r k_h A",
            r"\text{heel: } k_h = 0.85 - 0.05(12\tan\alpha - 2), \; 0.65 \le k_h \le 0.85; \quad \text{else } k_h = 1",
        ],
    },
    "mechanical/J-7102": {
        "group": "timber-joints",
        "slug": "j-7102-truss-plate-tension",
        "featured_case": "J-7102-V1",
        "guidance": (
            "A plate wider than the chord gains little without a filler: only 13 mm count. Place the "
            "splice at a joint, where a web acts as filler, if the chord needs a wide plate."
        ),
        "formulas_latex": [
            r"T_r = k t_r b_t",
            r"w \le h: \quad b_t = w, \; k = 1",
            r"w > h: \quad b_t = h + x, \; x = \min(w - h,\; 13 \text{ mm or with filler } 89 \text{ mm})",
            r"\text{filler and } x > 25 \text{ mm}: \quad k = k_1 + k_2\frac{x}{h}",
        ],
    },
    "mechanical/J-7103": {
        "group": "timber-joints",
        "slug": "j-7103-truss-plate-shear",
        "featured_case": "J-7103-V1",
        "guidance": (
            "For shear along the heel joint or a chord leave the angle at 0 and give one line. For a web "
            "in tension at the chord give both lines around its corner. The shear strength changes with "
            "the direction of the slots, so read the table of the maker for each line."
        ),
        "formulas_latex": [
            r"C_r = C_{r1} l_1 + C_{r2} l_2",
            r"C_{r1} = V_{r1} + \frac{\theta}{90^\circ}(T_{r1} - V_{r1})",
            r"C_{r2} = T_{r2} + \frac{\theta}{90^\circ}(V_{r2} - T_{r2})",
            r"\text{pure shear: } V_r = V_{r1} l_1",
        ],
    },
    "mechanical/J-7104": {
        "group": "timber-joints",
        "slug": "j-7104-truss-plate-slip",
        "featured_case": "J-7104-V1",
        "guidance": (
            "Use the characteristic loads here and the design loads for mechanical/J-7101. The factor for "
            "the heel joint does not apply to slip."
        ),
        "formulas_latex": [
            r"N_s = n_s A \ge N_k",
        ],
    },
    "mechanical/J-7105": {
        "group": "timber-joints",
        "slug": "j-7105-truss-plate-bending",
        "featured_case": "J-7105-V1",
        "guidance": (
            "Splices belong near the points of zero moment, about a quarter of the panel length from a "
            "joint. If the neutral axis leaves the plate, a wider plate brings it back faster than a "
            "thicker one."
        ),
        "formulas_latex": [
            r"M_r = 0.27 t_r (0.5 w_b + y)^2 + 0.18 b f_c (0.5h - y)^2 - T_f y",
            r"y = \frac{0.25 b h f_c + 1.85 T_f - 0.5 w_b t_r}{t_r + 0.5 b f_c}",
            r"w_b = k b_t, \quad M_r \ge M_f, \quad t_r w_b \ge T_f",
        ],
    },
    "mechanical/J-7201": {
        "group": "timber-joints-en",
        "slug": "j-7201-timber-timber-dowel-joint",
        "featured_case": "J-7201-V1",
        "guidance": (
            "Aim for mode (f) or (k): two hinges per plane give a tough joint. If a mode with crushing "
            "governs, use thinner fasteners or thicker members. The force along a row of fasteners counts "
            "only with the effective number, not the full one."
        ),
        "formulas_latex": [
            r"\beta = \frac{f_{h,2}}{f_{h,1}}",
            r"\text{single: (a) } f_{h,1} t_1 d, \quad \text{(b) } f_{h,2} t_2 d",
            r"\text{(c) } \frac{f_{h,1}t_1 d}{1+\beta}\left[\sqrt{\beta + 2\beta^2\left(1 + \frac{t_2}{t_1} + \frac{t_2^2}{t_1^2}\right) + \beta^3\frac{t_2^2}{t_1^2}} - \beta\left(1 + \frac{t_2}{t_1}\right)\right] + \frac{F_{ax}}{4}",
            r"\text{(d), (j) } 1.05\frac{f_{h,1}t_1 d}{2+\beta}\left[\sqrt{2\beta(1+\beta) + \frac{4\beta(2+\beta)M_y}{f_{h,1}d t_1^2}} - \beta\right] + \frac{F_{ax}}{4}",
            r"\text{(e) } 1.05\frac{f_{h,1}t_2 d}{1+2\beta}\left[\sqrt{2\beta^2(1+\beta) + \frac{4\beta(1+2\beta)M_y}{f_{h,1}d t_2^2}} - \beta\right] + \frac{F_{ax}}{4}",
            r"\text{(f), (k) } 1.15\sqrt{\frac{2\beta}{1+\beta}}\sqrt{2M_y f_{h,1}d} + \frac{F_{ax}}{4}",
            r"\text{double: (g) } f_{h,1}t_1 d, \quad \text{(h) } 0.5 f_{h,2}t_2 d",
        ],
    },
    "mechanical/J-7202": {
        "group": "timber-joints-en",
        "slug": "j-7202-steel-timber-dowel-joint",
        "featured_case": "J-7202-V1",
        "guidance": (
            "A plate slotted into the timber with dowels is the usual strong joint: it has two shear "
            "planes per dowel and hides the steel from fire. A thick plate holds the head of the fastener "
            "and can bring up to 40 % more than a thin one."
        ),
        "formulas_latex": [
            r"\text{thin plate } (t_p \le 0.5d): \text{ (a) } 0.4 f_h t_1 d, \quad \text{(b) } 1.15\sqrt{2M_y f_h d} + \frac{F_{ax}}{4}",
            r"\text{thick plate } (t_p \ge d) \text{ or inner plate: (c), (f) } f_h t_1 d",
            r"\text{(d), (g) } f_h t_1 d\left[\sqrt{2 + \frac{4M_y}{f_h d t_1^2}} - 1\right] + \frac{F_{ax}}{4}",
            r"\text{(e), (h) } 2.3\sqrt{M_y f_h d} + \frac{F_{ax}}{4}",
            r"\text{outer plates: (j), (l) } 0.5 f_h t_1 d, \quad \text{(k) thin } 1.15\sqrt{2M_y f_h d} + \frac{F_{ax}}{4}, \quad \text{(m) thick } 2.3\sqrt{M_y f_h d} + \frac{F_{ax}}{4}",
            r"0.5d < t_p < d: \text{ straight line between thin and thick}",
        ],
    },
    "mechanical/J-7203": {
        "group": "timber-joints-en",
        "slug": "j-7203-nail-embedment-yield-moment",
        "featured_case": "J-7203-V1",
        "guidance": (
            "Take embedment and yield moment into mechanical/J-7201 or J-7202. The row counts only for a "
            "force along the grain; if you stagger neighbouring nails by one diameter, every nail counts "
            "in full."
        ),
        "formulas_latex": [
            r"\text{timber: } f_h = 0.082\rho_k d^{-0.3}, \text{ predrilled } 0.082(1 - 0.01d)\rho_k",
            r"\text{plywood } 0.11\rho_k d^{-0.3}, \quad \text{hardboard } 30 d^{-0.3}t^{0.6}, \quad \text{particleboard } 65 d^{-0.7}t^{0.1}",
            r"M_y = 0.3 f_u d^{2.6} \text{ (round)}, \; 0.45 f_u d^{2.6} \text{ (square)}",
            r"n_{ef} = n^{k_{ef}}, \quad k_{ef} = 0.5,\; 0.7,\; 0.85,\; 1 \text{ for } a_1 = 4d,\; 7d,\; 10d,\; 14d",
            r"t_{min} = \max\left(7d,\; (13d - 30)\frac{\rho_k}{400}\right)",
        ],
    },
    "mechanical/J-7204": {
        "group": "timber-joints-en",
        "slug": "j-7204-nail-withdrawal-combined-load",
        "featured_case": "J-7204-V1",
        "guidance": (
            "Smooth nails lose their grip as the timber dries, so use ring nails or screws wherever a "
            "pull lasts. The characteristic capacity also gives the rope effect in mechanical/J-7201: "
            "enter it there as axial_capacity."
        ),
        "formulas_latex": [
            r"\text{threaded: } F_{ax,k} = \min(f_{ax} d t_{pen},\; f_{head}d_h^2)",
            r"\text{smooth: } F_{ax,k} = \min(f_{ax} d t_{pen},\; f_{ax} d t + f_{head}d_h^2)",
            r"\text{smooth: } f_{ax} = 20 \cdot 10^{-6}\rho_k^2, \quad f_{head} = 70 \cdot 10^{-6}\rho_k^2",
            r"\text{short: smooth below } 12d \text{ times } \frac{t_{pen}}{4d} - 2, \text{ threaded below } 8d \text{ times } \frac{t_{pen}}{2d} - 3",
            r"\text{smooth: } \frac{F_{ax,E}}{F_{ax,d}} + \frac{F_{v,E}}{F_{v,d}} \le 1; \quad \text{threaded: the sum of the squares}",
        ],
    },
    "mechanical/J-7205": {
        "group": "timber-joints-en",
        "slug": "j-7205-staples-in-timber",
        "featured_case": "J-7205-V1",
        "guidance": (
            "Take one leg into mechanical/J-7201 as a round nail and multiply the result by the number of "
            "legs from here. Set the crown across the grain or at a steep angle to it, otherwise a staple "
            "loses 30 %."
        ),
        "formulas_latex": [
            r"d = \sqrt{b_1 b_2}",
            r"M_y = 240 d^{2.6}, \quad f_h = 0.082\rho_k d^{-0.3}",
            r"k = 2 \text{ for } \theta > 30^\circ, \; 1.4 \text{ for } \theta \le 30^\circ",
            r"a_1 = (10 + 5\cos\alpha)d \text{ for } \theta \ge 30^\circ, \; (15 + 5\cos\alpha)d \text{ below}",
            r"a_2 = 15d, \; a_{3t} = (15 + 5\cos\alpha)d, \; a_{4t} = (15 + 5\sin\alpha)d, \text{ unloaded end } 15d, \text{ unloaded edge } 10d",
        ],
    },
    "mechanical/J-7206": {
        "group": "timber-joints-en",
        "slug": "j-7206-bolt-embedment-effective-number",
        "featured_case": "J-7206-V1",
        "guidance": (
            "Take the results into mechanical/J-7201 or J-7202. Bolts in a long row share the force "
            "badly: ten bolts at a spacing of 5 diameters work like about six. More rows with fewer bolts "
            "help more than longer rows."
        ),
        "formulas_latex": [
            r"f_{h,0} = 0.082(1 - 0.01d)\rho_k",
            r"f_h = \frac{f_{h,0}}{k_{90}\sin^2\alpha + \cos^2\alpha}",
            r"k_{90} = 1.35,\; 1.30,\; 0.90 + 0.015d \text{ (softwood, LVL, hardwood)}",
            r"M_y = 0.3 f_u d^{2.6}",
            r"n_{ef} = \min\left(n,\; n^{0.9}\sqrt[4]{\frac{a_1}{13d}}\right) \text{ along the grain, } n \text{ across it}",
            r"F_{ax,k} = \min(3 f_{c,90}A_w,\; \text{tension capacity})",
        ],
    },
    "mechanical/J-7207": {
        "group": "timber-joints-en",
        "slug": "j-7207-dowelled-timber-joint",
        "featured_case": "J-7207-V1",
        "guidance": (
            "Dowels of 8 to 16 mm in timber sides of at least 4 to 5 diameters reach mode (h) with two "
            "hinges, the strongest and toughest one. Keep a few bolts in the group so that the members "
            "cannot spread."
        ),
        "formulas_latex": [
            r"F_{v,d} = 2 r n_{ef}\frac{k_{mod} F_{v,k}}{\gamma_M}",
            r"\text{plate: } F_{v,k} = \min\left(f_h t_1 d,\; f_h t_1 d\left[\sqrt{2 + \frac{4M_y}{f_h d t_1^2}} - 1\right],\; 2.3\sqrt{M_y f_h d}\right)",
            r"\text{timber: } F_{v,k} = \min\left(f_h t_1 d,\; 0.5 f_h t_2 d,\; 0.35 f_h t_1 d\left[\sqrt{4 + \frac{12M_y}{f_h d t_1^2}} - 1\right],\; 1.15\sqrt{2M_y f_h d}\right)",
            r"M_y = 0.3 f_u d^{2.6}, \quad n_{ef} = \min\left(n,\; n^{0.9}\sqrt[4]{\frac{a_1}{13d}}\right) \text{ along the grain}",
        ],
    },
    "mechanical/J-7208": {
        "group": "timber-joints-en",
        "slug": "j-7208-timber-screw-withdrawal",
        "featured_case": "J-7208-V1",
        "guidance": (
            "For shear use the effective diameter from here in mechanical/J-7201 or J-7202: up to 6 mm "
            "with the rules for nails, above it with those for bolts. The characteristic withdrawal "
            "capacity of one screw is the axial_capacity for the rope effect, which screws may use in "
            "full."
        ),
        "formulas_latex": [
            r"f = 0.52 d^{-0.5} l_{ef}^{-0.1}\rho_k^{0.8}, \quad k_d = \min\left(\frac{d}{8},\; 1\right)",
            r"F_{ax,k} = \frac{n_{ef} f d l_{ef} k_d}{1.2\cos^2\alpha + \sin^2\alpha}, \quad n_{ef} = n^{0.9}",
            r"\text{product: } F_{ax,k} = \frac{n_{ef} f_{ax} d l_{ef}}{1.2\cos^2\alpha + \sin^2\alpha}\left(\frac{\rho_k}{\rho_a}\right)^{0.8}",
            r"\text{head: } n_{ef} f_{head} d_h^2\left(\frac{\rho_k}{\rho_a}\right)^{0.8}, \quad \text{steel: } n_{ef} f_{tens}",
            r"\left(\frac{F_{ax,E}}{F_{ax,d}}\right)^2 + \left(\frac{F_{v,E}}{F_{v,d}}\right)^2 \le 1, \quad d_{ef} = 1.1 d_1",
        ],
    },
    "mechanical/J-7210": {
        "group": "timber-joints-en",
        "slug": "j-7210-timber-joint-splitting",
        "featured_case": "J-7210-V1",
        "guidance": (
            "Hang loads from the upper part of the beam: the capacity rises steeply as the farthest "
            "fastener nears the unloaded edge. If the check fails, hold the crack shut with fully "
            "threaded screws across the grain."
        ),
        "formulas_latex": [
            r"F_{90,k} = 14 b w\sqrt{\frac{h_e}{1 - \frac{h_e}{h}}}",
            r"w = \max\left(\left(\frac{w_{pl}}{100}\right)^{0.35},\; 1\right) \text{ for punched metal plates, else } 1",
            r"\max(V_1, V_2) \le F_{90,d} = \frac{k_{mod}F_{90,k}}{\gamma_M}",
        ],
    },
    "mechanical/J-7211": {
        "group": "timber-joints-en",
        "slug": "j-7211-timber-block-plug-shear",
        "featured_case": "J-7211-V1",
        "guidance": (
            "Tear-out matters for compact groups with many small fasteners near a loaded end. Spread the "
            "group, lengthen the end distance or use fewer rows with wider spacing. For an inner plate "
            "check one timber part with half of the force."
        ),
        "formulas_latex": [
            r"F_{bs,k} = \max(1.5 L_t t_1 f_{t0},\; 0.7 A_v f_v)",
            r"\text{modes c, f, j to m: } A_v = L_v t_1",
            r"\text{other modes: } A_v = \frac{L_v}{2}(L_t + 2t_{ef})",
            r"t_{ef}: \text{ (a) } 0.4t_1, \text{ (b) } 1.4\sqrt{\frac{M_y}{f_h d}}, \text{ (e), (h) } 2\sqrt{\frac{M_y}{f_h d}}, \text{ (d), (g) } t_1\left[\sqrt{2 + \frac{M_y}{f_h d t_1^2}} - 1\right]",
        ],
    },
    "mechanical/J-7212": {
        "group": "timber-joints-en",
        "slug": "j-7212-timber-fastener-spacing",
        "featured_case": "J-7212-V1",
        "guidance": (
            "The end distance under load is the one that sets the size of most joints: 80 mm at least, or "
            "7 diameters, for bolts and dowels. A wider spacing along the grain also raises the effective "
            "number of fasteners."
        ),
        "formulas_latex": [
            r"\text{nails, } \rho_k \le 420: a_1 = (5 + 5\cos\alpha)d, \text{ from 5 mm } (5 + 7\cos\alpha)d, \; a_2 = 5d",
            r"a_{3t} = (10 + 5\cos\alpha)d, \quad a_{3c} = 10d, \quad a_{4c} = 5d",
            r"a_{4t} = (5 + 2\sin\alpha)d, \text{ from 5 mm } (5 + 5\sin\alpha)d",
            r"\text{nails, } \rho_k > 420: a_1 = (7 + 8\cos\alpha)d, \; a_2 = 7d, \; a_{3t} = (15 + 5\cos\alpha)d",
            r"a_{3c} = 15d, \; a_{4t} = (7 + 2\sin\alpha)d, \text{ from 5 mm } (7 + 5\sin\alpha)d, \; a_{4c} = 7d",
            r"\text{nails, predrilled: } a_1 = (4 + \cos\alpha)d, \; a_2 = (3 + \sin\alpha)d, \; a_{3t} = (7 + 5\cos\alpha)d",
            r"a_{3c} = 7d, \; a_{4t} = (3 + 2\sin\alpha)d, \text{ from 5 mm } (3 + 4\sin\alpha)d, \; a_{4c} = 3d",
            r"\text{bolts: } a_1 = (4 + \cos\alpha)d, \; a_2 = 4d, \; a_{3c} = \max(4,\; 1 + 6\sin\alpha)d",
            r"\text{dowels: } a_1 = (3 + 2\cos\alpha)d, \; a_2 = 3d, \; a_{3c} = \max(a_{3t}\sin\alpha,\; 3d)",
            r"\text{both: } a_{3t} = \max(7d,\; 80 \text{ mm}), \; a_{4t} = \max(3,\; 2 + 2\sin\alpha)d, \; a_{4c} = 3d",
            r"\text{screws under pull: } a_1 = 7d, \; a_2 = 5d, \text{ ends } 10d, \text{ edges } 4d",
        ],
    },
    "mechanical/J-7213": {
        "group": "timber-joints-en",
        "slug": "j-7213-timber-joint-slip-modulus",
        "featured_case": "J-7213-V1",
        "guidance": (
            "Bolts slip into contact first, so a truss with bolted joints can sag by some millimetres "
            "more than its members explain. Use dowels or screws where the stiffness matters."
        ),
        "formulas_latex": [
            r"\text{dowels, bolts, screws, predrilled nails: } K_{ser} = \frac{\rho_m^{1.5}d}{23}",
            r"\text{nails: } \frac{\rho_m^{1.5}d^{0.8}}{30}, \quad \text{staples: } \frac{\rho_m^{1.5}d^{0.8}}{80}",
            r"\text{rings, shear plates, C10, C11: } \frac{\rho_m d}{2}, \quad \text{C1 to C9: } \frac{1.5\rho_m d}{4}",
            r"\rho_m = \sqrt{\rho_{m1}\rho_{m2}}, \quad \text{steel or concrete: } 2K_{ser}",
            r"K_u = \tfrac{2}{3}K_{ser}, \quad u_{inst} = c + \frac{F_J}{n K_{ser}}, \quad u_{fin} = c + \frac{F_J(1 + k_{def})}{n K_{ser}}",
        ],
    },
    "mechanical/J-6503": {
        "group": "timber-systems-en",
        "slug": "j-6503-mechanically-jointed-beam",
        "featured_case": "J-6503-V1",
        "guidance": (
            "Half of the full composite action is common for nailed joints. More fasteners near the "
            "supports, where the shear is large, raise the stiffness most; doubling the depth of the web "
            "helps more than either. The same method serves timber and concrete floors."
        ),
        "formulas_latex": [
            r"EI_{ef} = \sum\left(E_i I_i + \gamma_i E_i A_i a_i^2\right), \quad \gamma_2 = 1",
            r"\gamma_i = \frac{1}{1 + \frac{\pi^2 E_i A_i s_i}{K_i l^2}}, \quad i = 1,\; 3",
            r"a = \frac{\gamma_1 E_1 A_1 (h_1 + h_2) - \gamma_3 E_3 A_3 (h_2 + h_3)}{2\sum \gamma_i E_i A_i}",
            r"\sigma_i = \frac{\gamma_i E_i a_i M}{EI_{ef}}, \quad \sigma_{mi} = \frac{0.5 E_i h_i M}{EI_{ef}}",
            r"\tau_2 = \frac{\gamma_3 E_3 A_3 a_3 + 0.5 E_2 b_2 h^2}{b_2\, EI_{ef}}V, \quad h = \frac{h_2}{2} + a",
            r"F_i = \frac{\gamma_i E_i A_i a_i s_i V}{EI_{ef}}",
        ],
    },
    "mechanical/J-8111": {
        "group": "timber-systems-en",
        "slug": "j-8111-timber-bracing-force-stiffness",
        "featured_case": "J-8111-V1",
        "guidance": (
            "The force is small, about 2 % of the compression, but the stiffness often governs: include "
            "the slip of the nails that tie purlins to chords. Many roof failures come from bracing that "
            "was left out or that ends without an anchor."
        ),
        "formulas_latex": [
            r"F_d = \frac{N_d}{k_{f1}}, \quad k_{f1} = 50 \text{ (solid)}, \; 80 \text{ (glulam, LVL)}",
            r"C = \frac{k_s N_d}{a}",
            r"\text{beam: } N_d = (1 - k_{crit})\frac{M_d}{h}",
            r"q_d = k_l\frac{n N_d}{k_{f3}\, l}, \quad k_l = \min\left(1,\; \sqrt{\frac{15 \text{ m}}{l}}\right)",
            r"u_{lim} = \frac{l}{500}, \quad e_{lim} = \frac{a}{300} \text{ (solid)}, \; \frac{a}{500} \text{ (glulam, LVL)}",
        ],
    },
    "mechanical/J-8201": {
        "group": "timber-systems-en",
        "slug": "j-8201-timber-floor-roof-diaphragm",
        "featured_case": "J-8201-V1",
        "guidance": (
            "Check the edge beam where its boards are spliced: that joint is the usual weak point. "
            "Stagger the panels, since then the nails along the short edges may stand 1.5 times as far "
            "apart."
        ),
        "formulas_latex": [
            r"F_d = \frac{q l^2}{8b}",
            r"v = \frac{q l}{2b}",
            r"v_d = \frac{1.2 F_f}{s}",
            r"s_0 = \min\left(\frac{1.2F_f}{v},\; 150 \text{ mm}\right), \quad s_2 = \min(1.5s,\; 150 \text{ mm})",
        ],
    },
    "mechanical/J-8202": {
        "group": "timber-systems-en",
        "slug": "j-8202-timber-wall-method-a",
        "featured_case": "J-8202-V1",
        "guidance": (
            "Method A is the recommended one, but it needs a tie-down at the end of the wall. Panels with "
            "openings do not count at all, so plan full-height panels. Closer nails raise the strength in "
            "direct proportion; a second layer of sheets doubles it."
        ),
        "formulas_latex": [
            r"F_{v,d} = \sum \frac{1.2 F_f b_i c_i}{s}",
            r"c_i = \min\left(1,\; \frac{2b_i}{h}\right), \quad 0 \text{ for } b_i < \frac{h}{4}",
            r"\text{same sheets on both sides: } 2F_{v,d}",
            r"\text{other sheets: stronger side } + 0.75 \text{ or } 0.5 \text{ of the weaker}",
            r"F_t = \frac{F_i h}{b_i}",
        ],
    },
    "mechanical/J-8203": {
        "group": "timber-systems-en",
        "slug": "j-8203-timber-wall-method-b",
        "featured_case": "J-8203-V1",
        "guidance": (
            "Method B counts the vertical load and so suits walls without tie-downs at every end. Take "
            "only permanent loads and subtract the uplift of the wind. Closing up the nails helps less "
            "than in method A."
        ),
        "formulas_latex": [
            r"F_{v,d} = \frac{F_f b}{s_0}k_d k_{iq} k_s k_n",
            r"s_0 = \frac{9.7 d}{\rho_k} \quad (s_0 \text{ in m}, d \text{ in mm}, \rho_k \text{ in kg/m}^3)",
            r"k_d = \frac{b}{h} \text{ for } b \le h, \text{ else } \left(\frac{\min(b,\; 4.8 \text{ m})}{h}\right)^{0.4}",
            r"k_{iq} = 1 + (0.083q_d - 0.0008q_d^2)\left(\frac{2.4}{b}\right)^{0.4}, \quad q_d = q + \frac{2aF}{b^2}",
            r"k_s = \frac{1}{0.86\frac{s}{s_0} + 0.57}",
            r"k_n = 1, \quad \text{two sides: } \frac{F_{max} + 0.5F_{min}}{F_{max}}",
        ],
    },
    "mechanical/J-9005": {
        "group": "timber-fire",
        "slug": "j-9005-timber-charring-depth",
        "featured_case": "J-9005-V1",
        "guidance": (
            "Bare glulam loses about 42 mm on each side in an hour. Behind a board the timber chars "
            "later, then twice as fast until it has built its own layer of char, so a thin board buys "
            "less time than it seems. Take the depth into mechanical/J-9006."
        ),
        "formulas_latex": [
            r"\text{bare: } d_{ch} = \beta_n t",
            r"\text{notional } \beta_n: 0.8,\; 0.7,\; 0.7 \text{ to } 0.55; \text{ one-dimensional: } 0.65 \text{ to } 0.5",
            r"t_{ch}: \text{ gypsum } 2.8h_p - 14, \text{ open joints } 2.8h_p - 23",
            r"\text{panels } \frac{h_p}{\beta_p}, \quad \text{rock wool } 0.07(h_p - 20)\sqrt{\rho_p}",
            r"t_{ch} < t < t_f: \text{ rate } k_2\beta_n",
            r"k_2 = 1 - 0.018h_p \text{ (gypsum F)}, \; 1 \text{ to } 0.6 \text{ (rock wool)}",
            r"t_f < t < t_a: \text{ rate } 2\beta_n, \text{ then } \beta_n",
            r"t_{ch} = t_f: \; t_a = \min\left(2t_f,\; \frac{25}{2\beta_n} + t_f\right)",
            r"t_{ch} < t_f: \; t_a = \frac{25 - (t_f - t_{ch})k_2\beta_n}{2\beta_n} + t_f",
        ],
    },
    "mechanical/J-9006": {
        "group": "timber-fire",
        "slug": "j-9006-timber-section-after-fire",
        "featured_case": "J-9006-V1",
        "guidance": (
            "The reduced section method is the recommended one: put the effective section and the "
            "strength from mechanical/J-9012 into the normal checks. Wide sections survive far better "
            "than narrow ones, since each side loses the same depth."
        ),
        "formulas_latex": [
            r"\text{reduced section: } d_{ef} = d_{ch} + k_0 \cdot 7 \text{ mm}",
            r"k_0 = \min\left(\frac{t}{20 \text{ min}},\; 1\right), \text{ for } t_{ch} > 20 \text{ min: } \min\left(\frac{t}{t_{ch}},\; 1\right)",
            r"\text{reduced properties: } k = 1 - \frac{p}{A_r c}, \quad c = 200,\; 125,\; 330 \text{ m}^{-1}",
            r"\text{bare timber, } t < 20 \text{ min: } k \text{ on a straight line from 1 at } t = 0",
        ],
    },
    "mechanical/J-9012": {
        "group": "timber-fire",
        "slug": "j-9012-timber-strength-in-fire",
        "featured_case": "J-9012-V1",
        "guidance": (
            "The strength in fire is well above the cold design value, about 1.25 f_k for solid timber "
            "against 0.6 f_k, because a fire is rare and the partial factor drops to 1. That is why "
            "charred beams still stand."
        ),
        "formulas_latex": [
            r"f_{d,fi} = k_{mod}\frac{k_{fi}f_k}{\gamma_{M,fi}}",
            r"E_{d,fi} = k_{mod}\frac{k_{fi}E_{05}}{\gamma_{M,fi}}",
            r"R_{d,fi} = \eta\frac{k_{fi}R_k}{\gamma_{M,fi}}",
            r"k_{fi} = 1.25 \text{ (solid)}, \; 1.15 \text{ (glulam, panels)}, \; 1.1 \text{ (LVL)}",
            r"k_{fi} = 1.15 \text{ (joints with wood sides)}, \; 1.05 \text{ (steel sides, pull)}",
        ],
    },
    "mechanical/J-9202": {
        "group": "timber-systems-en",
        "slug": "j-9202-timber-floor-vibration",
        "featured_case": "J-9202-V1",
        "guidance": (
            "Long, light floors fail here before they fail in strength. More depth raises the frequency; "
            "a stiffer deck, blocking or a screed spreads a footstep over more joists. A stiffness of 11 "
            "GPa times the inertia of the joists over their spacing gives the value along the joists."
        ),
        "formulas_latex": [
            r"f_1 = \frac{\pi}{2l^2}\sqrt{\frac{EI_l}{m}}",
            r"v_u = \frac{4(0.4 + 0.6n_{40})}{m b l + 200}",
            r"n_{40} = \left[\left(\left(\frac{40}{f_1}\right)^2 - 1\right)\left(\frac{b}{l}\right)^4\frac{EI_l}{EI_b}\right]^{0.25}",
            r"v_u \le v_d = b_0^{f_1\zeta - 1}, \quad w_1 \le a",
            r"b_0 = 150,\; 120,\; 80,\; 50 \text{ for } a = 0.5,\; 1,\; 2,\; 4 \text{ mm/kN}",
        ],
    },
    "mechanical/J-8002": {
        "group": "timber-systems",
        "slug": "j-8002-light-frame-diaphragm-shear",
        "featured_case": "J-8002-V1",
        "guidance": (
            "Read the strength for the panel thickness, nail and nail spacing in Table P.0.3-2; blocked "
            "panels with close nails carry two to three times as much as unblocked ones. Check the edge "
            "members with mechanical/J-8003 as well."
        ),
        "formulas_latex": [
            r"V_d = f_{vd} k B_e, \quad k = k_1 k_2 r_d^2 \cdot 1.25",
            r"k_1 = 1.0 \text{ below 16 \% moisture}, \; 0.8 \text{ up to 19 \%}",
            r"k_2 = 1.0,\; 0.9,\; 0.8 \text{ or } 0.7 \text{ by the wood of the frame}",
            r"\text{factor } 1.25 \text{ only with wind or earthquake}",
        ],
    },
    "mechanical/J-8003": {
        "group": "timber-systems",
        "slug": "j-8003-light-frame-diaphragm-edges",
        "featured_case": "J-8003-V1",
        "guidance": (
            "The double top plate of the wall usually serves as the edge member: check it, and its nailed "
            "splice, for the force from here. Openings near the end of the floor cost shear width, "
            "openings near an edge add force to the edge member."
        ),
        "formulas_latex": [
            r"B_e = B - b_o \text{ for } c_o < 0.61 \text{ m}, \text{ else } B_e = B",
            r"N = \frac{M_1}{B_0} + \frac{M_2}{a_o}",
            r"M_1 = \frac{qL^2}{8}, \quad M_2 = \frac{q_e l_o^2}{12}",
            r"v = \frac{qL}{2B_e}",
        ],
    },
    "mechanical/J-8004": {
        "group": "timber-systems",
        "slug": "j-8004-light-frame-shear-wall",
        "featured_case": "J-8004-V1",
        "guidance": (
            "Table N.0.2 starts at 3.5 kN/m for thin panels with nails at 150 mm; nails at 50 mm give two "
            "and a half times as much. Panels on both sides simply add. Check the uplift next, since "
            "strong short piers fail at their anchors first."
        ),
        "formulas_latex": [
            r"V_d = \sum f_{vd} k k_3 l, \quad k = k_1 k_2 r_d^2 \cdot 1.25",
            r"\text{two sides: add the strengths of both}",
            r"\text{only piers with } \frac{h}{l} \le 3.5",
            r"k_3 = 1.0 \text{ to } 0.4 \text{ for unblocked panels, else } 1",
        ],
    },
    "mechanical/J-8005": {
        "group": "timber-systems",
        "slug": "j-8005-shear-wall-end-uplift",
        "featured_case": "J-8005-V1",
        "guidance": (
            "Short piers give large end forces, since the force grows with height over length. Take only "
            "the permanent load that is sure to be there, with a factor of 1.0 or less. Uplift adds up "
            "from storey to storey: enter the moment of the walls above."
        ),
        "formulas_latex": [
            r"N = \frac{M}{B_0}, \quad M = V_E h + M_v",
            r"N_t = \max\left(N - \frac{G}{2},\; 0\right)",
            r"N_c = N + \frac{N_v}{2}",
            r"\eta = \frac{2M}{G B_0}",
        ],
    },
    "mechanical/J-8006": {
        "group": "timber-systems",
        "slug": "j-8006-timber-shear-wall-drift",
        "featured_case": "J-8006-V1",
        "guidance": (
            "The shear part, that is the slip of the nails, usually gives most of the drift, and in short "
            "walls the hold-down adds a similar amount. Closer nails and longer walls help both. Pass the "
            "rotation of each storey on to the next one up."
        ),
        "formulas_latex": [
            r"\Delta = \Delta_1 + \Delta_2 + \Delta_3 + \Delta_4",
            r"\Delta_1 = \frac{V H_w^3}{3EI} + \frac{M H_w^2}{2EI}",
            r"\Delta_2 = \frac{V H_w}{L K_w}, \quad \Delta_3 = \frac{H_w d_a}{L}, \quad \Delta_4 = \theta_i H_w",
            r"\text{without } I: \; I = \frac{A_c L^2}{2}",
            r"\text{limit: } \Delta \le \frac{H_w}{250}",
        ],
    },
    "mechanical/J-8007": {
        "group": "timber-systems",
        "slug": "j-8007-timber-wall-force-share",
        "featured_case": "J-8007-V1",
        "guidance": (
            "A bare wood floor is flexible, so walls take what their tributary area brings, whatever "
            "their stiffness. A concrete topping makes it stiffer. When in doubt design every wall for "
            "the larger value, as the standard asks beyond 15 %."
        ),
        "formulas_latex": [
            r"V_A = V\frac{G_j}{\sum G_i}",
            r"V_K = V\frac{K_j L_j}{\sum K_i L_i}",
            r"\delta \le 0.15: \; V_j = V_A, \text{ else } V_j = \max(V_A,\; V_K)",
        ],
    },
    "mechanical/J-8008": {
        "group": "timber-systems",
        "slug": "j-8008-timber-wall-stud",
        "featured_case": "J-8008-V1",
        "guidance": (
            "Outer walls need two cases: full vertical load with wind, and wind with little vertical "
            "load. A deeper stud helps far more than closer spacing. Studs beside openings carry the load "
            "of the opening too: enter the wider spacing for them."
        ),
        "formulas_latex": [
            r"N = n s, \quad M_0 = \frac{w s l^2}{8}, \quad e = e_0 \text{ or } 0.05h",
            r"U_s = \frac{N}{A f_c} + \frac{M_0 + N e}{W f_m}",
            r"U_b = \frac{N}{\varphi \varphi_m A f_c}",
            r"\varphi_m = (1 - k)^2(1 - k_0)",
            r"w_s = \frac{5 w_k s l^4}{384EI} \le \frac{l}{360} \text{ or } \frac{l}{250}",
        ],
    },
    "mechanical/J-8101": {
        "group": "timber-systems",
        "slug": "j-8101-light-truss-member-design",
        "featured_case": "J-8101-V1",
        "guidance": (
            "Feed the results into mechanical/J-6202 for a compressed member or J-6201 for a pulled one. "
            "Long webs often need a brace in the middle: then the length out of the plane is half of the "
            "web, so enter the web as a chord with the brace distance."
        ),
        "formulas_latex": [
            r"N = \frac{N_1 + N_2}{2}",
            r"M = \max(|M_a|,\; |M_m|,\; |M_b|)",
            r"l_x = 0.8l, \quad l_y = a \text{ (chord)}, \; l \text{ (web)}",
            r"k_{sys} = 1.15 \text{ for chords of sheathed trusses, else } 1",
        ],
    },
    "mechanical/J-8107": {
        "group": "timber-systems",
        "slug": "j-8107-timber-rafter-batten-board",
        "featured_case": "J-8107-V1",
        "guidance": (
            "Short battens and boards are governed by the worker, long rafters by deflection under snow. "
            "For a batten both directions count, which can double the utilization on a steep roof. "
            "Purlins have a calculation of their own, mechanical/J-6105."
        ),
        "formulas_latex": [
            r"M_x = \frac{q\cos\alpha\, l^2}{8} + \frac{P_c\cos\alpha\, l}{4}",
            r"\text{batten: } M_y \text{ with } \sin\alpha \text{ in place of } \cos\alpha",
            r"U = \frac{M_x}{W_x f_m} + \frac{M_y}{W_y f_m}",
            r"\text{with a worker } f_m \text{ rises by } 1.2",
            r"w = \frac{5 q_k\cos\alpha\, l^4}{384EI} \le \frac{l}{150}",
        ],
    },
    "mechanical/J-8301": {
        "group": "timber-systems",
        "slug": "j-8301-clt-stiffness-bending",
        "featured_case": "J-8301-V1",
        "guidance": (
            "The outer layers do nearly all the work, so their thickness and grade decide. The "
            "three-layer panel of 40 mm boards keeps 96 % of the stiffness of a solid one. Deflection or "
            "vibration mostly govern floors, not strength."
        ),
        "formulas_latex": [
            r"EI = \sum\left(E_i I_i + E_i A_i e_i^2\right), \text{ layers along the span only}",
            r"I_i = \frac{b t_i^3}{12}, \quad A_i = b t_i",
            r"\sigma_m = \frac{M E_l h}{2EI} \le k_c f_m",
            r"k_c = 1 + 0.025n \le 1.2",
        ],
    },
    "mechanical/J-8302": {
        "group": "timber-systems",
        "slug": "j-8302-clt-rolling-shear",
        "featured_case": "J-8302-V1",
        "guidance": (
            "Rolling shear governs short, heavily loaded panels and panels on point supports. Wood shears "
            "easily across its rings, so the strength is only about a third of that along the grain. More "
            "or thicker outer layers help little; a deeper panel does."
        ),
        "formulas_latex": [
            r"\tau_r = \frac{V \Delta S}{I_{ef}\, b} \le f_r",
            r"\Delta S = \frac{\sum E_i b t_i e_i}{E_0}, \text{ layers on one side of the axis}",
            r"I_{ef} = \frac{EI}{E_0}, \quad E_0 = \frac{\sum b t_i E_i}{A}",
            r"f_r = 0.38f_v, \text{ or } 0.22f_v \text{ with grooves, a narrow panel or } p < 0.3 \text{ MPa}",
        ],
    },
    "mechanical/J-8303": {
        "group": "timber-systems",
        "slug": "j-8303-clt-deflection",
        "featured_case": "J-8303-V1",
        "guidance": (
            "Floors of 5 to 6 m usually need five layers and are governed by deflection or vibration. A "
            "second span reduces the deflection by more than half, so run the panels over the middle "
            "wall."
        ),
        "formulas_latex": [
            r"w = \frac{5 q b l^4}{384 EI}",
            r"EI = \sum\left(E_i I_i + E_i A_i e_i^2\right), \text{ layers along the span only}",
            r"w \le \frac{l}{250}",
        ],
    },
    "mechanical/J-8501": {
        "group": "timber-members",
        "slug": "j-8501-board-plywood-span",
        "featured_case": "J-8501-V1",
        "guidance": (
            "Deflection governs most floors. Take the full thickness only for solid boards and OSB; for "
            "plywood enter the section values of the maker, since the layers across the span hardly "
            "count. Formwork panels have a calculation of their own in the concrete group."
        ),
        "formulas_latex": [
            r"l_b = \sqrt{\frac{k_m f_m W}{q}}, \quad k_m = 8,\; 8,\; 10",
            r"l_v = \frac{f_v A_s}{k_v q}, \quad k_v = 0.5,\; 0.625,\; 0.6",
            r"l_d = \left(\frac{EI}{k_w q (l/w)}\right)^{1/3}, \quad k_w = \frac{5}{384},\; \frac{1}{185},\; \frac{1}{145}",
            r"W = \frac{t^2}{6}, \quad I = \frac{t^3}{12}, \quad A_s = \frac{2t}{3} \text{ per width}",
        ],
    },
    "mechanical/J-9001": {
        "group": "timber-fire",
        "slug": "j-9001-timber-char-section-gb",
        "featured_case": "J-9001-V1",
        "guidance": (
            "One hour takes about 46 mm from every exposed side, so members below 150 mm of width seldom "
            "last an hour without protection. Take the section into mechanical/J-9002. The European "
            "method in J-9006 gives 49 to 55 mm for the same hour."
        ),
        "formulas_latex": [
            r"d_{ef} = 1.2\beta_n t^{0.813} \quad (t \text{ in h})",
            r"\text{three sides: } b_r = b - 2d_{ef}, \quad h_r = h - d_{ef}",
            r"\text{four sides: } b_r = b - 2d_{ef}, \quad h_r = h - 2d_{ef}",
            r"A_r = b_r h_r, \quad W_r = \frac{b_r h_r^2}{6}",
        ],
    },
    "mechanical/J-9002": {
        "group": "timber-fire",
        "slug": "j-9002-timber-member-fire-gb",
        "featured_case": "J-9002-V1",
        "guidance": (
            "Fire design works with unfactored loads and mean strengths, so a beam that is fully used in "
            "the cold still has a reserve. Columns are worse off, because the slenderness grows as they "
            "get thinner. Leave the strengths that you do not need empty."
        ),
        "formulas_latex": [
            r"S_k \le R_f, \quad \text{mean strength } f = k f_k",
            r"k = 2.36,\, 2.36,\, 1.49 \text{ (visual)}, \; 1.49,\, 1.49,\, 1.20 \text{ (machine)}, \; 1.36 \text{ (glulam)}",
            r"(k \text{ for bending, tension, compression})",
            r"\text{tension: } \frac{N_t}{A_r f_t} + \frac{M}{W_r f_m} \le 1",
            r"\text{compression: } \frac{N}{A_r f_c} + \frac{M + N e_0}{W_r f_m} \le 1",
            r"\text{buckling: } \frac{N}{\varphi_x \varphi_m A_r f_c} \le 1",
        ],
    },
    "mechanical/J-9101": {
        "group": "timber-systems",
        "slug": "j-9101-light-timber-base-shear",
        "featured_case": "J-9101-V1",
        "guidance": (
            "Light timber buildings are short and stiff, so the standard skips the period and takes the "
            "top of the spectrum. The weight is small, which is why wind often governs: compare both. "
            "Share the storey shear among the walls with mechanical/J-8007."
        ),
        "formulas_latex": [
            r"F_{Ek} = \alpha_1 G_{eq}, \quad \alpha_1 = \alpha_{max}",
            r"G_{eq} = 0.85\sum G_i, \quad \text{one storey: } G_1",
            r"F_i = \frac{G_i H_i}{\sum G_j H_j}F_{Ek}",
            r"V_i = \sum_{j \ge i} F_j, \text{ times } 1.15 \text{ for a weak storey}",
            r"F_r = 1.2F_n",
        ],
    },
    "mechanical/J-9102": {
        "group": "timber-systems",
        "slug": "j-9102-timber-seismic-check",
        "featured_case": "J-9102-V1",
        "guidance": (
            "An earthquake is short and rare, so the resistance may be divided by 0.8 to 0.9. Do not also "
            "raise the strength of wood for short loads unless the table asks for it, as it does with "
            "1.25 for nailed walls and floors."
        ),
        "formulas_latex": [
            r"k_a S \le \frac{R}{\gamma_{RE}}",
            r"\gamma_{RE} = 0.80 \text{ (column, beam)}, \; 0.85 \text{ (tension, shear, wall)}, \; 0.90 \text{ (joint)}",
            r"\gamma_{RE} = 1 \text{ for the vertical earthquake alone}",
            r"k_a \ge 1.15 \text{ (transfer, weak storey)}, \; 1.2 \text{ (roof joint)}",
        ],
    },
    "mechanical/J-9201": {
        "group": "timber-systems",
        "slug": "j-9201-joist-vibration-span",
        "featured_case": "J-9201-V1",
        "guidance": (
            "Vibration often governs long joists. Deeper joists help most; bracing adds up to a tenth. A "
            "concrete topping makes the floor stiffer but also heavier, so check that the span really "
            "grows."
        ),
        "formulas_latex": [
            r"l \le \frac{1}{8.22}\frac{(EI_e)^{0.284}}{K_s^{0.14} m^{0.15}} \quad (\text{N, m, kg})",
            r"EI_e = EI_j + b(E_sI_s + E_tI_t) + EA_f h^2 - (EA_j + EA_f)y^2",
            r"EA_f = \frac{B}{1 + 10\frac{B}{S_n l_1^2}}, \quad B = b(E_sA_s + E_tA_t)",
            r"h = \frac{h_j}{2} + \frac{E_sA_s\frac{h_s}{2} + E_tA_t\left(h_s + \frac{h_t}{2}\right)}{E_sA_s + E_tA_t}",
            r"y = \frac{EA_f}{EA_j + EA_f}h",
            r"K_s = 0.0294 + 0.536r^{0.25} + 0.516r^{0.5} - 0.31r^{0.75}",
            r"r = \frac{K_j}{K_j + K_f}, \quad K_j = \frac{EI_e}{l^3}",
            r"K_f = \frac{0.585\, l\, EI_f}{b^3}, \; EI_f \text{ of panel and topping across the joists}",
        ],
    },
    "mechanical/J-5201": {
        "group": "timber-india",
        "slug": "j-5201-is883-permissible-stresses",
        "featured_case": "J-5201-V1",
        "guidance": (
            "Start here, then pass the stresses on to the beam and column checks. Shear and the modulus "
            "do not depend on the location. A steep grain hurts posts more than beams: at 1 in 10 a post "
            "loses a quarter of its strength."
        ),
        "formulas_latex": [
            r"f = f_{group} K_G K_L K_1 K_2",
            r"K_G = 1.16 \text{ (select)}, \; 1.0 \text{ (grade I)}, \; 0.84 \text{ (grade II)}",
            r"K_L = 1, \; \tfrac{5}{6} \text{ (outside)}, \; \tfrac{2}{3} \text{ (wet), times } 0.8 \text{ with low durability}",
            r"K_2 = 1.0,\; 1.15,\; 1.25,\; 1.33,\; 2.0",
            r"E_c = K_2 E",
        ],
    },
    "mechanical/J-5303": {
        "group": "timber-material",
        "slug": "j-5303-hankinson-timber-strength",
        "featured_case": "J-5303-V1",
        "guidance": (
            "The strength falls fast: at 30° most softwoods keep about half of their strength along the "
            "grain. Use it for the bearing of rafters and struts on a chord, and for the wood under bolts "
            "that pull at an angle."
        ),
        "formulas_latex": [
            r"f_{c\theta} = \frac{f_P f_Q}{f_P\sin^n\theta + f_Q\cos^n\theta}",
        ],
    },
    "mechanical/J-6601": {
        "group": "timber-india",
        "slug": "j-6601-is883-beam-bending-deflection",
        "featured_case": "J-6601-V1",
        "guidance": (
            "Deflection governs most floor joists, because the dead load counts twice. The effective span "
            "is the clear span plus half the needed bearing at each end. Round poles gain 18 % by the "
            "form factor, deep beams lose up to a fifth."
        ),
        "formulas_latex": [
            r"f_{ab} = \frac{M}{Z} \le K_F f_b",
            r"\text{rectangle: } K_F = 0.81\frac{D^2 + 89400}{D^2 + 55000} \text{ for } D > 300 \text{ mm, else } 1",
            r"\text{box, I: } K_F = 0.8 + 0.8y\left(\frac{D^2 + 89400}{D^2 + 55000} - 1\right) \le 1",
            r"y = p_1^2(6 - 8p_1 + 3p_1^2)(1 - q_1) + q_1, \quad p_1 = \frac{t_f}{D}, \; q_1 = \frac{t_w}{b}",
            r"\text{circle: } K_F = 1.18, \quad \text{diagonal: } K_F = 1.414",
            r"\delta = \frac{K(2W_d + W_l)L^3}{EI}, \quad K = \tfrac{5}{384},\; \tfrac{1}{48},\; \tfrac{1}{8},\; \tfrac{1}{3}",
            r"M = \frac{WL}{8},\; \frac{WL}{4},\; \frac{WL}{2},\; WL",
        ],
    },
    "mechanical/J-6602": {
        "group": "timber-india",
        "slug": "j-6602-is883-beam-shear-notch",
        "featured_case": "J-6602-V1",
        "guidance": (
            "A bottom notch at the support is worst: a fifth of the depth cut away raises the stress by "
            "more than half. Put notches in the upper face, or taper them. Shear seldom governs beams "
            "longer than 15 depths."
        ),
        "formulas_latex": [
            r"H = \frac{3V}{2bD}",
            r"\text{bottom notch: } H = \frac{3VD}{2bD_1^2}, \quad D_1 = D - D_2",
            r"\text{top notch, } e \ge D: \; H = \frac{3V}{2bD_1}",
            r"\text{top notch, } e < D: \; H = \frac{3V}{2b\left(D - \frac{D_2}{D}e\right)}",
            r"\text{even load: } V = \frac{W}{2}\left(1 - \frac{2D}{l}\right)",
            r"\text{point load: } V = \frac{10C(l - x)(x/D)^2}{9l\left(2 + (x/D)^2\right)}",
        ],
    },
    "mechanical/J-6603": {
        "group": "timber-india",
        "slug": "j-6603-is883-timber-bearing",
        "featured_case": "J-6603-V1",
        "guidance": (
            "Bearing often sets the size of a post under a heavy beam. Spread the load with a hardwood "
            "pad or a steel plate, since wood crushed across its grain dents but seldom splits. The "
            "needed length also gives the effective span of the beam."
        ),
        "formulas_latex": [
            r"\frac{N}{b l} \le K_7 f_{c\theta}",
            r"K_7 = 1.67 \ldots 1.00 \text{ for } l = 15 \ldots 150 \text{ mm (Table 13)}",
            r"\text{at the end of a member } K_7 = 1",
            r"f_{c\theta} = \frac{f_{cp} f_{cn}}{f_{cp}\sin^2\theta + f_{cn}\cos^2\theta}",
        ],
    },
    "mechanical/J-6604": {
        "group": "timber-india",
        "slug": "j-6604-is883-solid-timber-column",
        "featured_case": "J-6604-V1",
        "guidance": (
            "Above a slenderness of about 25 only the stiffness of the timber counts, so a stronger grade "
            "does not help. Both strength and modulus rise with the factor for short loads. Bracing at "
            "mid-height can raise the load up to four times."
        ),
        "formulas_latex": [
            r"\frac{S}{d} \le 11: \; f_c = f_{cp}",
            r"\frac{S}{d} \le K_8: \; f_c = f_{cp}\left[1 - \frac{1}{3}\left(\frac{S}{K_8 d}\right)^4\right]",
            r"\frac{S}{d} > K_8: \; f_c = \frac{0.329E}{(S/d)^2} \le \frac{2}{3}f_{cp}",
            r"K_8 = 0.584\sqrt{\frac{E}{f_{cp}}}",
            r"\text{circle: } d = 0.886 \text{ times the diameter}",
            r"\text{tapered: } d = d_1 + \frac{d_l - d_1}{3} \le 1.5d_1",
        ],
    },
    "mechanical/J-6605": {
        "group": "timber-india",
        "slug": "j-6605-is883-timber-box-column",
        "featured_case": "J-6605-V1",
        "guidance": (
            "A box needs much less timber than a solid post of the same stiffness, and thin planks are "
            "easier to get and to season. Keep the planks at most 5 times as wide as thick, as the Indian "
            "handbook SP 33 advises."
        ),
        "formulas_latex": [
            r"\lambda = \frac{S}{\sqrt{d_1^2 + d_2^2}}, \quad d_2 = d_1 - 2t",
            r"\lambda < 8: \; f_c = q f_{cp}",
            r"\lambda \le K_9: \; f_c = q f_{cp}\left[1 - \frac{1}{3}\left(\frac{\lambda}{K_9}\right)^4\right]",
            r"\lambda > K_9: \; f_c = \frac{0.329U_t E}{\lambda^2}",
            r"K_9 = \frac{\pi}{2}\sqrt{\frac{U_t E}{5q f_{cp}}}, \quad q = 1",
            r"U_t = 0.80 \text{ for } 25 \text{ mm}, \; 0.60 \text{ for } 50 \text{ mm}",
        ],
    },
    "mechanical/J-6606": {
        "group": "timber-india",
        "slug": "j-6606-is883-timber-spaced-column",
        "featured_case": "J-6606-V1",
        "guidance": (
            "Truss chords and posts of two planks with blocks between them are spaced columns. The end "
            "blocks clamp the members, which raises the buckling load two and a half times over loose "
            "planks. Often the width then governs."
        ),
        "formulas_latex": [
            r"\frac{S}{d} \le 11: \; f_c = f_{cp}",
            r"\frac{S}{d} \le K_{10}: \; f_c = f_{cp}\left[1 - \frac{1}{3}\left(\frac{S}{K_{10}d}\right)^4\right]",
            r"\frac{S}{d} > K_{10}: \; f_c = \frac{0.329K_r E}{(S/d)^2} \le \frac{2}{3}f_{cp}",
            r"K_{10} = 0.584\sqrt{\frac{K_r E}{f_{cp}}}, \quad K_r = 2.5 \text{ or } 3",
            r"\text{the other way: as a solid column with } \frac{S}{b}",
        ],
    },
    "mechanical/J-6607": {
        "group": "timber-india",
        "slug": "j-6607-is883-timber-combined-stress",
        "featured_case": "J-6607-V1",
        "guidance": (
            "Top chords with purlins between the nodes and posts in outer walls need this check. Wind is "
            "short, so all permissible stresses may rise by 1.33, but then check the case without wind "
            "too."
        ),
        "formulas_latex": [
            r"\text{compression: } \frac{f_{ac}}{f_c} + \frac{f_{ab}}{f_b} \le 1",
            r"\text{tension: } \frac{f_{at}}{f_t} + \frac{f_{ab}}{f_b} \le 1",
            r"f_{ac} = \frac{N}{bD}, \quad f_{at} = \frac{N}{A_n}",
            r"f_{ab} = \frac{6M_x}{bD^2} + \frac{6M_y}{Db^2}",
        ],
    },
    "mechanical/J-5203": {
        "group": "timber-nds",
        "slug": "j-5203-nds-adjusted-design-value",
        "featured_case": "J-5203-V1",
        "guidance": (
            "Pick the property, then give only the factors that belong to it; others are refused. For ASD "
            "use the shortest load of the combination, and check the permanent load alone as well. For "
            "F_b* and F_c* of the stability checks leave the stability, volume and flat use factors at 1."
        ),
        "formulas_latex": [
            r"\text{ASD: } F' = F C_D C_M C_t C_i \cdots",
            r"\text{LRFD: } F' = F K_F \phi \lambda C_M C_t C_i \cdots",
            r"C_D = 0.9,\; 1.0,\; 1.15,\; 1.25,\; 1.6,\; 2.0",
            r"\lambda = 0.6,\; 0.7,\; 0.8,\; 1.25,\; 0.8,\; 1.0",
            r"C_F = \left(\frac{12 \text{ in}}{d}\right)^{1/9} \le 1",
            r"K_F = 2.54,\; 2.70,\; 2.88,\; 2.40,\; 1.67,\; 1.76",
            r"\phi = 0.85,\; 0.80,\; 0.75,\; 0.90,\; 0.90,\; 0.85",
        ],
    },
    "mechanical/J-6701": {
        "group": "timber-nds",
        "slug": "j-6701-nds-beam-bending-stability",
        "featured_case": "J-6701-V1",
        "guidance": (
            "Joists under a nailed floor are held all along: leave the unsupported length out. For uplift "
            "the lower edge is in compression, and it is often not held. In glulam the lesser of C_L and "
            "C_V counts, never both."
        ),
        "formulas_latex": [
            r"f_b = \frac{6M}{bd^2} \le F_b' = F_b^* \min(C_L, C_V)",
            r"C_L = \frac{1 + F_{bE}/F_b^*}{1.9} - \sqrt{\left(\frac{1 + F_{bE}/F_b^*}{1.9}\right)^2 - \frac{F_{bE}/F_b^*}{0.95}}",
            r"F_{bE} = \frac{1.20E_{min}'}{R_B^2}",
            r"R_B = \sqrt{\frac{l_e d}{b^2}} \le 50",
            r"l_e \text{ by Table 3.3.3, for example } 1.63l_u + 3d \text{ for an even load}",
            r"C_V = \left(\frac{21 \text{ ft}}{L_0}\cdot\frac{12 \text{ in}}{d}\cdot\frac{5.125 \text{ in}}{b}\right)^{1/x} \le 1, \quad x = 20 \text{ or } 10",
        ],
    },
    "mechanical/J-6702": {
        "group": "timber-nds",
        "slug": "j-6702-nds-beam-shear-notch",
        "featured_case": "J-6702-V1",
        "guidance": (
            "A notch in the lower face at the support costs the cube of the depth that is left: at one "
            "quarter cut away 42 % of the shear remains. The code allows no reduction of the load near "
            "the support for a notched beam. Beams hung low from bolts split the same way."
        ),
        "formulas_latex": [
            r"\text{whole: } V_r = \tfrac{2}{3}F_v' bd, \quad \text{circle: } \tfrac{3}{4}F_v' A",
            r"\text{tension notch: } V_r = \tfrac{2}{3}F_v' b d_n\left(\frac{d_n}{d}\right)^2",
            r"\text{tension notch in a circle: } V_r = \tfrac{2}{3}F_v' A_n\left(\frac{d_n}{d}\right)^2",
            r"\text{compression notch: } V_r = \tfrac{2}{3}F_v' b\left(d - \frac{d - d_n}{d_n}e\right), \quad e \le d_n",
            r"\text{connection: } V_r = \tfrac{2}{3}F_v' b d_e\left(\frac{d_e}{d}\right)^2 \text{ within } 5d \text{ of the end, else } \tfrac{2}{3}F_v' b d_e",
            r"\text{glulam at a notch or connection: } F_v' \text{ times } C_{vr} = 0.72",
        ],
    },
    "mechanical/J-6703": {
        "group": "timber-nds",
        "slug": "j-6703-nds-wood-column-stability",
        "featured_case": "J-6703-V1",
        "guidance": (
            "Studs in a sheathed wall buckle only across the wall: give 0 for the weak direction. Above a "
            "slenderness of about 25 a better grade helps little, but bracing at mid-height helps a lot. "
            "The recommended end factors are a little above the theoretical ones."
        ),
        "formulas_latex": [
            r"f_c = \frac{P}{A} \le F_c' = F_c^* C_P",
            r"C_P = \frac{1 + F_{cE}/F_c^*}{2c} - \sqrt{\left(\frac{1 + F_{cE}/F_c^*}{2c}\right)^2 - \frac{F_{cE}/F_c^*}{c}}",
            r"F_{cE} = \frac{0.822E_{min}'}{(l_e/d)^2}",
            r"c = 0.8 \text{ (sawn)}, \; 0.85 \text{ (round poles)}, \; 0.9 \text{ (glulam)}",
            r"l_e = K_e l, \quad \frac{l_e}{d} \le 50",
            r"\text{circle: } d = \frac{\sqrt{\pi}}{2} \text{ times the diameter}",
        ],
    },
    "mechanical/J-6704": {
        "group": "timber-nds",
        "slug": "j-6704-nds-combined-bending-axial",
        "featured_case": "J-6704-V1",
        "guidance": (
            "The axial part is squared, so a little compression costs little. The growth of the moment is "
            "already in the formula: give first-order moments. For studs under wind sheathing holds the "
            "weak way, so leave length_weak and the beam length out."
        ),
        "formulas_latex": [
            r"\left(\frac{f_c}{F_c'}\right)^2 + \frac{f_{b1}}{F_{b1}'\left(1 - f_c/F_{cE1}\right)} + \frac{f_{b2}}{F_{b2}'\left[1 - f_c/F_{cE2} - (f_{b1}/F_{bE})^2\right]} \le 1",
            r"\frac{f_c}{F_{cE2}} + \left(\frac{f_{b1}}{F_{bE}}\right)^2 < 1",
            r"\text{eccentric load: } f_{b1} + f_c\frac{6e_1}{d_1}\left(1 + 0.234\frac{f_c}{F_{cE1}}\right) \text{ in place of } f_{b1}",
            r"F_{cE} = \frac{0.822E_{min}'}{(l_e/d)^2}, \quad F_{bE} = \frac{1.20E_{min}' d_2^2}{l_e d_1}",
            r"\text{tension: } \frac{f_t}{F_t'} + \frac{f_b}{F_b^*} \le 1, \quad \frac{f_b - f_t}{F_b^{**}} \le 1",
        ],
    },
    "mechanical/J-6705": {
        "group": "timber-nds",
        "slug": "j-6705-nds-wood-bearing-angle",
        "featured_case": "J-6705-V1",
        "guidance": (
            "The effective span of a beam ends at half the needed bearing length. Posts on a sill plate "
            "often crush the plate long before the post is full: compare both. The bearing area factor "
            "helps washers and narrow walls, but not beam ends."
        ),
        "formulas_latex": [
            r"\frac{P}{b l_b} \le F_\theta'",
            r"C_b = \frac{l_b + 0.375 \text{ in}}{l_b} \text{ for } l_b < 6 \text{ in}",
            r"F_\theta' = \frac{F_c^* F_{c\perp}'}{F_c^*\sin^2\theta + F_{c\perp}'\cos^2\theta}",
            r"\text{dent of } 0.02 \text{ in: } 0.73F_{c\perp}",
        ],
    },
    "mechanical/J-7501": {
        "group": "timber-joints-nds",
        "slug": "j-7501-nds-dowel-yield-limit",
        "featured_case": "J-7501-V1",
        "guidance": (
            "The smallest mode governs. Modes I and II mean a stout fastener in thin wood: thicker "
            "members help. Modes III and IV mean the fastener bends, and a larger diameter or stronger "
            "steel helps. The tables of the standard round the result to 10 lb for bolts and to 1 lb for "
            "nails."
        ),
        "formulas_latex": [
            r"\begin{aligned}Z = \min\Big(&\tfrac{D l_m F_{em}}{R_d},\ \tfrac{D l_s F_{es}}{R_d},\ \tfrac{k_1 D l_s F_{es}}{R_d},\ \tfrac{k_2 D l_m F_{em}}{(1+2R_e)R_d},\\ &\tfrac{k_3 D l_s F_{em}}{(2+R_e)R_d},\ \tfrac{D^2}{R_d}\sqrt{\tfrac{2F_{em}F_{yb}}{3(1+R_e)}}\Big)\end{aligned}",
            r"\begin{aligned}k_1 &= \tfrac{\sqrt{R_e + 2R_e^2(1+R_t+R_t^2) + R_t^2R_e^3} - R_e(1+R_t)}{1+R_e}\\ R_e &= F_{em}/F_{es},\quad R_t = l_m/l_s\end{aligned}",
            r"k_2 = -1 + \sqrt{2(1+R_e) + \frac{2F_{yb}(1+2R_e)D^2}{3F_{em}l_m^2}}",
            r"k_3 = -1 + \sqrt{\frac{2(1+R_e)}{R_e} + \frac{2F_{yb}(2+R_e)D^2}{3F_{em}l_s^2}}",
            r"\begin{aligned}F_{e\parallel} &= 11200G,\quad F_{e\perp} = 6100G^{1.45}/\sqrt{D}\\ F_e &= 16600G^{1.84}\ \text{for } D < \tfrac14\text{ in (psi, in)}\end{aligned}",
            r"F_{e\theta} = \frac{F_{e\parallel}F_{e\perp}}{F_{e\parallel}\sin^2\theta + F_{e\perp}\cos^2\theta}",
            r"\begin{aligned}R_d &= 4K_\theta,\ 3.6K_\theta,\ 3.2K_\theta,\quad K_\theta = 1 + 0.25\,\theta/90^\circ\\ R_d &= K_D = 2.2 \text{ or } 10D + 0.5\ \text{for } D < \tfrac14\text{ in}\end{aligned}",
        ],
    },
    "mechanical/J-7502": {
        "group": "timber-joints-nds",
        "slug": "j-7502-nds-screw-nail-withdrawal",
        "featured_case": "J-7502-V1",
        "guidance": (
            "Smooth nails hold poorly in light wood, and still less after it has dried: use ring shank "
            "nails or screws where the wind pulls. With thin sheathing the head often pulls through "
            "before the shank comes out, so give the head as well."
        ),
        "formulas_latex": [
            r"\text{lag screw: } W = 1800G^{3/2}D^{3/4}",
            r"\text{wood screw: } W = 2850G^2D",
            r"\text{smooth nail: } W = 1380G^{5/2}D,\quad \text{stainless: } 465G^{3/2}D",
            r"\text{ring shank nail: } W = 1800G^2D\ (\times 1.25 \text{ uncoated})",
            r"W' = W p\, k_a C_{eg} C_{tn},\quad C_{eg} = 0.75,\ C_{tn} = 0.67",
            r"W_H = 690\pi D_H G^2 t_{ns} \le 1725\pi D_H^2 G^2",
        ],
    },
    "mechanical/J-7503": {
        "group": "timber-joints-nds",
        "slug": "j-7503-nds-combined-lateral-withdrawal",
        "featured_case": "J-7503-V1",
        "guidance": (
            "Work out both values with the same factors for load duration and moisture. For hangers and "
            "ledgers under gravity and wind check the case with the larger pull too: withdrawal is mostly "
            "the weaker direction."
        ),
        "formulas_latex": [
            r"\text{screws: } Z_\alpha' = \frac{W'Z'}{W'\cos^2\alpha + Z'\sin^2\alpha}",
            r"\text{nails: } Z_\alpha' = \frac{W'Z'}{W'\cos\alpha + Z'\sin\alpha}",
            r"\tan\alpha = \frac{P_w}{V},\quad P = \sqrt{V^2 + P_w^2}",
        ],
    },
    "mechanical/J-7504": {
        "group": "timber-joints-nds",
        "slug": "j-7504-nds-group-geometry-factor",
        "featured_case": "J-7504-V1",
        "guidance": (
            "The first and last fasteners of a long row take the most load, so two short rows carry more "
            "than one long row. The smallest geometry factor of any fastener counts for all. Use 7 D to "
            "the end in tension and 4 D between bolts to avoid it."
        ),
        "formulas_latex": [
            r"Z' = Z k_a C_g C_\Delta C_{eg} C_{tn},\quad C_{eg} = 0.67,\ C_{tn} = 0.83",
            r"C_g = \frac{m(1 - m^{2n})}{n\left[(1 + R_{EA}m^n)(1 + m) - 1 + m^{2n}\right]} \cdot \frac{1 + R_{EA}}{1 - m}",
            r"m = u - \sqrt{u^2 - 1},\quad u = 1 + \gamma\frac{s}{2}\left(\frac{1}{E_mA_m} + \frac{1}{E_sA_s}\right)",
            r"R_{EA} = \min\left(\frac{E_sA_s}{E_mA_m}, \frac{E_mA_m}{E_sA_s}\right)",
            r"\gamma = 180000D^{1.5} \text{ or } 270000D^{1.5} \text{ (wood to metal)}",
            r"C_\Delta = \min\left(\frac{e_p}{e_1}, \frac{s}{s_1}\right) \le 1",
        ],
    },
    "mechanical/J-7506": {
        "group": "timber-joints-nds",
        "slug": "j-7506-nds-wood-tear-out",
        "featured_case": "J-7506-V1",
        "guidance": (
            "With large bolts close together the wood tears out before the bolts reach their value. More "
            "distance between the bolts in a row helps row tear-out, more distance between the rows helps "
            "group tear-out. Check the thinner of the joined members."
        ),
        "formulas_latex": [
            r"Z_{NT} = F_t' t (w - n_r D_h)",
            r"Z_{RT} = \sum n_i F_v' t s_c,\quad s_c = \min(e_p, s)",
            r"Z_{GT} = \frac{Z_{RT,1}}{2} + \frac{Z_{RT,n}}{2} + F_t' t (n_r - 1)(s_r - D_h)",
        ],
    },
    "mechanical/J-8204": {
        "group": "timber-systems-us",
        "slug": "j-8204-sdpws-shear-wall-capacity",
        "featured_case": "J-8204-V1",
        "guidance": (
            "A narrow wall loses strength and drifts more. When the utilization is above 1, close the "
            "nail spacing at the panel edges before you add length, because the nails set the nominal "
            "value. The seismic value is lower than the wind value for the same wall."
        ),
        "formulas_latex": [
            r"\begin{aligned}\nu_r &= \nu_n'/2.8 \text{ or } 0.5\,\nu_n' \text{ (seismic: ASD, LRFD)}\\ \nu_r &= \nu_n'/2 \text{ or } 0.8\,\nu_n' \text{ (wind: ASD, LRFD)}\end{aligned}",
            r"\nu_n' = \nu_n k_G C_{ub} k_b,\quad V_r = \nu_r b",
            r"k_b = \begin{cases}1.25 - 0.125\,h/b & \text{panels, } h/b > 2\\ 1.09 - 0.09\,h/b & \text{fiberboard, } h/b > 1\end{cases}",
            r"\text{sharing by capacity: } k_b = 2b/h \text{ or } 0.1 + 0.9\,b/h",
            r"k_G = 1 - (0.5 - G) \le 1",
            r"\text{same: } \nu_n = \min\!\left(\tfrac{\nu_{n1}}{G_{a1}}, \tfrac{\nu_{n2}}{G_{a2}}\right)(G_{a1} + G_{a2})",
            r"\begin{aligned}\text{different: } \nu_n &= \max(2\min(\nu_{n1}, \nu_{n2}),\ \nu_{n1},\ \nu_{n2})\\ \text{gypsum, wind: } \nu_n &= \nu_{n1} + \nu_{n2}\end{aligned}",
        ],
    },
    "mechanical/J-8205": {
        "group": "timber-systems-us",
        "slug": "j-8205-sdpws-diaphragm",
        "featured_case": "J-8205-V1",
        "guidance": (
            "The shear part is usually the largest, so closer nails or blocked edges stiffen a diaphragm "
            "more than bigger chords. Compare the deflection with the drift of the walls below to see if "
            "the diaphragm is flexible or rigid."
        ),
        "formulas_latex": [
            r"\begin{aligned}\nu_r &= \nu_n'/2.8 \text{ or } 0.5\,\nu_n' \text{ (seismic: ASD, LRFD)}\\ \nu_r &= \nu_n'/2 \text{ or } 0.8\,\nu_n' \text{ (wind: ASD, LRFD)}\end{aligned}",
            r"\text{span: } \nu = \frac{wL}{2W},\quad T = \frac{wL^2}{8W}",
            r"\begin{aligned}\text{cantilever: } \nu &= wL/W,\quad T = wL^2/(2W)\\ \text{load at the end: } \nu &= P/W,\quad T = PL/W\end{aligned}",
            r"\begin{aligned}\text{span: } \delta &= \frac{5\nu L^3}{8EAW} + \frac{0.25\nu L}{1000G_a} + \frac{\sum x\Delta_c}{2W}\\ &\text{(lb/ft, ft, psi, in}^2\text{, kips/in)}\end{aligned}",
            r"\text{cantilever: } \delta = \frac{3\nu L^3}{EAW} + \frac{0.5\nu L}{1000G_a} + \frac{\sum x\Delta_c}{W}",
            r"\text{load at the end: } \delta = \frac{8\nu L^3}{EAW} + \frac{\nu L}{1000G_a} + \frac{\sum x\Delta_c}{W}",
        ],
    },
    "mechanical/J-8206": {
        "group": "timber-systems-us",
        "slug": "j-8206-sdpws-perforated-shear-wall",
        "featured_case": "J-8206-V1",
        "guidance": (
            "Lower openings hurt less than tall ones, because the sheathing above and below them helps. "
            "If the strength is not enough, tie down each part and treat the parts as separate walls with "
            "J-8204, or strap the corners of the openings."
        ),
        "formulas_latex": [
            r"\begin{aligned}\nu_r &= \nu_n'/2.8 \text{ or } 0.5\,\nu_n' \text{ (seismic: ASD, LRFD)}\\ \nu_r &= \nu_n'/2 \text{ or } 0.8\,\nu_n' \text{ (wind: ASD, LRFD)}\end{aligned}",
            r"V_r = \nu_r C_o \sum b_i",
            r"C_o = \frac{A_w}{3A_o + A_{fhs}} \le 1,\quad A_w = hL_w,\ A_{fhs} = h\sum n b",
            r"\sum b_i = \sum n b k,\quad k = \begin{cases}1 & h/b \le 2\\ 2b/h & h/b \le 3.5\\ 0 & h/b > 3.5\end{cases}",
            r"\nu_{max} = \frac{V}{C_o\sum b_i},\quad T = \frac{Vh}{C_o\sum b_i}",
        ],
    },
    "mechanical/J-8207": {
        "group": "timber-systems-us",
        "slug": "j-8207-sdpws-shear-wall-deflection",
        "featured_case": "J-8207-V1",
        "guidance": (
            "In narrow walls the anchor slip often gives the largest part, since it grows with h/b. A "
            "stiffer anchor or a rod that takes up shrinkage then helps more than closer nails. Use the "
            "stiffness of each wall to share the force in a line."
        ),
        "formulas_latex": [
            r"\begin{aligned}\delta &= \frac{8\nu h^3}{EAb} + \frac{\nu h}{1000G_a} + \frac{h\Delta_a}{b}\\ &\text{(lb/ft, ft, psi, in}^2\text{, kips/in, in)}\end{aligned}",
            r"\nu = \frac{V}{C_o b},\quad \nu/C_{ub} \text{ in } \delta \text{ for unblocked panels}",
            r"\text{fiberboard, } h/b > 1:\ \delta\sqrt{h/b}",
            r"T = \frac{Vh}{C_o b_{eff}},\quad T_a = T - \frac{w_D b^2}{2b_{eff}} \ge 0",
        ],
    },
    "mechanical/J-9013": {
        "group": "timber-fire",
        "slug": "j-9013-fds-exposed-timber",
        "featured_case": "J-9013-V1",
        "guidance": (
            "The first hour costs 1.5 in of char and 1.8 in of strength per face. Slender members lose "
            "most, so a column that is well used before the fire often governs. A layer of gypsum board "
            "or wood adds time before charring starts."
        ),
        "formulas_latex": [
            r"a_{char} = \beta_n \cdot 1\,\text{h}\left(\frac{t}{1\,\text{h}}\right)^{0.813},\quad a_{eff} = 1.2a_{char}",
            r"b_f = b - n_b a_{eff},\quad d_f = d - n_d a_{eff}",
            r"M_f = 2.85F_b\min(C_L, C_V)\frac{b_f d_f^2}{6}\ \text{(glulam; else } C_L C_V)",
            r"\begin{aligned}V_f &= 2.75F_v\tfrac23 b_f d_f,\quad N_f = 2.85F_t b_f d_f\\ P_f &= 2.58F_c C_P b_f d_f\end{aligned}",
            r"\begin{aligned}C_L&:\ \alpha = \frac{2.03 \cdot 1.2E_{min}b_f^2}{l_e d_f \cdot 2.85F_b}\\ C_P&:\ \alpha = \frac{2.03 \cdot 0.822E_{min}}{(l/d)^2 \cdot 2.58F_c}\end{aligned}",
            r"C = \frac{1+\alpha}{2c} - \sqrt{\left(\frac{1+\alpha}{2c}\right)^2 - \frac{\alpha}{c}}",
            r"\frac{N_t}{N_f} + \frac{M}{2.85F_b C_V S_f} \le 1,\quad \frac{M/S_f - N_t/A_f}{2.85F_b C_L} \le 1",
        ],
    },
    "mechanical/J-6706": {
        "group": "timber-nds",
        "slug": "j-6706-nds-curved-tapered-glulam",
        "featured_case": "J-6706-V1",
        "guidance": (
            "Radial tension often governs a curved beam, because plain wood carries very little across "
            "the grain. A larger radius or screws across the layers help more than a higher grade. In a "
            "tapered beam the worst section lies between the small end and midspan."
        ),
        "formulas_latex": [
            r"\begin{aligned}\text{curved: } f_r &= \frac{3M}{2R_m b d},\quad R_m = R + d/2\\ C_c &= 1 - 2000(t/R)^2\end{aligned}",
            r"\begin{aligned}\text{ridge: } f_b &= (1 + 2.7\tan\varphi_T)\frac{6M}{bd_c^2}\\ f_r &= K_{rs}C_{rs}\frac{6M}{bd_c^2}\end{aligned}",
            r"\begin{aligned}K_{rs} &= 0.29\frac{d_c}{R_m} + 0.32\tan^{1.2}\varphi_T\\ C_{rs} &= 0.27\ln(\tan\varphi_T) + 0.28\ln\frac{L}{l_c} - 0.8\frac{d_c}{R_m} + 1 \le 1\end{aligned}",
            r"C_I = \frac{1}{\sqrt{1 + \left(\dfrac{F_b\tan\theta}{F_vC_{vr}}\right)^2 + \left(\dfrac{F_b\tan^2\theta}{F_{c\perp}'}\right)^2}}",
            r"x = \frac{Ld_e}{2d_e + L\tan\theta}",
            r"\begin{aligned}F_b' &= F_bC_c\min(C_V, C_L)\\ \text{compression taper: } F_b' &= F_b\min(C_V, C_IC_L)\\ \text{tension taper: } F_b' &= F_b\min(C_L, C_IC_V)\end{aligned}",
            r"F_r = \min(F_{rt}', F_v'/3),\quad F_v' = 0.72F_v,\quad f_v = \frac{1.5\,wL}{2bd_e}",
            r"\Delta_c = \frac{5wL^4}{32E'bd_q^3}",
            r"\begin{aligned}\text{ridge: } d_q &= (d_e + d_c)(0.5 + 0.735\tan\varphi_T) - 1.41d_c\tan\varphi_B\\ \text{tapers: } d_q &= d_e(1 + kC_y),\ C_y = (d_c - d_e)/d_e\\ k &= 0.66\ (C_y \le 1),\ 0.62 \text{ (double)}\\ k &= 0.46\ (C_y \le 1.1),\ 0.43 \text{ (single)}\end{aligned}",
            r"\Delta_H = \frac{2h\Delta_c}{L},\quad h = \frac{L}{2}\tan\varphi_T + \frac{d_e}{2} - \frac{d_c}{2}",
        ],
    },
    "mechanical/J-6707": {
        "group": "timber-nds",
        "slug": "j-6707-nds-built-up-columns",
        "featured_case": "J-6707-V1",
        "guidance": (
            "Sheathing that braces the thin direction makes K_f irrelevant, so a multi-ply stud in a wall "
            "is governed by its wide face. A free-standing nailed post loses 40 % of its stability factor "
            "in the thin direction; bolts, or one solid piece, do better."
        ),
        "formulas_latex": [
            r"C_P = K_f\left(a - \sqrt{a^2 - \alpha/c}\right),\quad a = \frac{1 + \alpha}{2c},\quad \alpha = \frac{F_{cE}}{F_c^*}",
            r"\begin{aligned}\text{built-up: } F_{cE} &= \frac{0.822E_{min}'}{(l/d)^2},\quad d_t = nt\\ K_f &= 1 \text{ (wide)},\ 0.6 \text{ nailed},\ 0.75 \text{ bolted (thin)}\end{aligned}",
            r"\text{spaced, thin: } F_{cE} = \frac{0.822K_xE_{min}'}{(l_t/t)^2},\quad K_x = \begin{cases}2.5 & e \le l_t/20\\ 3 & e \le l_t/10\end{cases}",
            r"P_r = F_c^* C_P\,n t d",
            r"\begin{aligned}P_b &= K_S\,t d,\quad K_S = k(l_t/t - 11) \le K_{max}\\ k &= 9.55,\ 8.14,\ 6.73,\ 5.32 \text{ (A to D)}\\ K_{max} &= 468,\ 399,\ 330,\ 261\ \text{psi}\end{aligned}",
        ],
    },
    "mechanical/J-6708": {
        "group": "timber-nds",
        "slug": "j-6708-nds-wood-i-joist",
        "featured_case": "J-6708-V1",
        "guidance": (
            "Deflection nearly always governs a floor of I-joists. Stay well under the usual L/360 for "
            "live load if the floor should feel stiff. Brace the top flange with the subfloor before you "
            "load it; without braces the flange buckles sideways at a small part of its strength."
        ),
        "formulas_latex": [
            r"M = \frac{wL^2}{8} \le M_r k_a C_L,\quad V = \frac{wL}{2} \le V_r k_a",
            r"C_L = C_P(\text{flange}),\quad F_{cE} = \frac{0.822E_{min}'}{(l_e/b_f)^2}",
            r"\Delta = \frac{5wL^4}{384\,EI} + \frac{wL^2}{K}",
        ],
    },
    "mechanical/J-7505": {
        "group": "timber-joints-nds",
        "slug": "j-7505-nds-split-ring-connectors",
        "featured_case": "J-7505-V1",
        "guidance": (
            "End distance costs the most: at the lowest value a joint keeps 63 % of its strength, and "
            "close spacing halves it. Lengthen the member past the last ring before you add another one."
        ),
        "formulas_latex": [
            r"P' = Pk_aC_dC_{st}C_{\Delta p},\quad Q' = Qk_aC_dC_{\Delta q}",
            r"N' = \frac{P'Q'}{P'\sin^2\theta + Q'\cos^2\theta}",
            r"\begin{aligned}Q_{90} &= 0.6Q',\quad P_\alpha = \frac{P'Q_{90}}{P'\sin^2\alpha + Q_{90}\cos^2\alpha}\\ Q_\alpha &= \frac{Q'Q_{90}}{Q'\sin^2\alpha + Q_{90}\cos^2\alpha}\end{aligned}",
            r"\text{cut end: } N' = \frac{P_\alpha Q_\alpha}{P_\alpha\sin^2\theta + Q_\alpha\cos^2\theta}",
            r"S_\beta = \frac{S_AS_B}{\sqrt{S_A^2\sin^2\beta + S_B^2\cos^2\beta}}",
            r"C_\Delta = \min(\text{edges, end, spacing}),\ \text{linear between the limits}",
            r"\text{shear plates: } P', N' \le 2900,\ 4400,\ 6000\ \text{lb}",
            r"N_r = nC_gN'",
        ],
    },
    "mechanical/J-8208": {
        "group": "timber-systems-us",
        "slug": "j-8208-sdpws-clt-shear-wall",
        "featured_case": "J-8208-V1",
        "guidance": (
            "The nailed angles set the strength, so add connectors rather than thickness. The tie-down is "
            "designed for more than the strength of the angles, so that the nails yield first. Every "
            "connector you add therefore raises the tie-down force as well."
        ),
        "formulas_latex": [
            r"\nu_s = n\,\frac{2605\ \text{lb}}{b_s}\,C_G\ \text{per face},\quad C_G = 1 - 2\,(0.42 - G) \le 1",
            r"\begin{aligned}\nu_r &= \nu_s/2.8 \text{ or } 0.5\,\nu_s \text{ (seismic: ASD, LRFD)}\\ \nu_r &= \nu_s/2 \text{ or } 0.8\,\nu_s \text{ (wind: ASD, LRFD)}\end{aligned}",
            r"V_r = \nu_r m b_s,\quad T = \frac{kV_rh}{z},\quad k = 2 \text{ (seismic)},\ 1.5 \text{ (wind)}",
            r"n_v = \lceil n\,h/b_s\rceil",
            r"\begin{aligned}\delta &= \frac{\nu b_s h^3}{3EI} + \frac{\nu h}{GA} + 3\Delta_n\\ &\quad + 2\Delta_n\frac{h}{b_s} + \Delta_a\frac{h}{m b_s}\end{aligned}",
            r"\Delta_n = \frac{V_{nail}}{6700\ \text{lb/in}},\quad V_{nail} = \frac{V}{8nm}\ \text{per face}",
        ],
    },
    "mechanical/J-9204": {
        "group": "timber-nds",
        "slug": "j-9204-nds-long-term-deflection",
        "featured_case": "J-9204-V1",
        "guidance": (
            "Creep adds half of the dead load deflection in dry lumber and doubles it in green lumber. "
            "For a beam under a brittle wall or over a door, check the part that comes after the wall is "
            "built, not only the total."
        ),
        "formulas_latex": [
            r"\Delta_T = K_{cr}\Delta_{LT} + \Delta_{ST}",
            r"K_{cr} = 1.5:\ \text{dry service}",
            r"K_{cr} = 2:\ \text{wet glulam and lumber, unseasoned lumber, panels, dry CLT}",
            r"U = \frac{\Delta_T}{L/n}",
        ],
    },
    "mechanical/J-6608": {
        "group": "timber-india",
        "slug": "j-6608-is4983-nailed-laminated-beam",
        "featured_case": "J-6608-V1",
        "guidance": (
            "A way to make long beams from short planks without glue. Slip of the nails adds to the sag "
            "with time, so build in the camber of 1/160. Place no joint near midspan and put the lower "
            "grade of planks inside."
        ),
        "formulas_latex": [
            r"f_{ab} = \frac{6M}{bD^2}, \quad M = \frac{(w_d + w_l)L^2}{8}",
            r"H = \frac{3V}{2bD}, \quad V = \frac{(w_d + w_l)L}{2}",
            r"H_j = \frac{3V_x}{2bD}\cdot\frac{n}{n - 1}, \quad V_x = V\left(1 - \frac{2x}{L}\right)",
            r"\delta = \frac{5(2w_d + w_l)L^4}{384EI}",
            r"n_n = \left\lceil \frac{V}{p} \right\rceil \ge 4",
            r"c = \frac{L}{160}",
        ],
    },
    "mechanical/J-7401": {
        "group": "timber-india",
        "slug": "j-7401-is2366-nailed-joint-strength",
        "featured_case": "J-7401-V1",
        "guidance": (
            "Use the node value of the table for a web member on a chord and the lengthening value for a "
            "splice; the node value is often half as large. Teak with nails of 3.55 mm has 1.4 kN and 0.8 "
            "kN. Check the other load durations as well."
        ),
        "formulas_latex": [
            r"p_d = K_m K_c K_2 p",
            r"K_m = 1.5 \text{ in multiple shear}, \quad K_c = 1.2 \text{ for clenched points}",
            r"F_e = (1 + e_n)F",
            r"n_n = \left\lceil \frac{F_e}{p_d} \right\rceil \ge 2",
            r"U = \frac{F_e}{n p_d}",
        ],
    },
    "mechanical/J-7402": {
        "group": "timber-india",
        "slug": "j-7402-is2366-nail-spacing-layout",
        "featured_case": "J-7402-V1",
        "guidance": (
            "At a node the chord depth decides: each further row needs 5 diameters. Where the force "
            "changes sign both edges of the chord count as loaded, so a chord should be at least 20 "
            "diameters deep: 100 mm for nails of 5 mm."
        ),
        "formulas_latex": [
            r"\text{splice in tension: } a_e = 12d, \; s_1 = 10d",
            r"\text{splice in compression: } a_e = 10d, \; s_1 = 5d",
            r"a_b = 5d, \quad s_2 = 5d",
            r"m = 1 + \left\lfloor \frac{b - 10d}{5d} \right\rfloor",
            r"l_p = 2\left(2a_e + (n_r - 1)s_1\right), \quad n_r = \left\lceil \tfrac{n}{m} \right\rceil",
            r"\text{node: } a_l = 10d, \text{ other edge } 5d, \text{ or } 10d \text{ with reversal}",
        ],
    },
    "mechanical/J-7403": {
        "group": "timber-india",
        "slug": "j-7403-is11096-bolted-joint",
        "featured_case": "J-7403-V1",
        "guidance": (
            "Choose thin bolts and more of them: up to a thickness of 3.5 diameters the wood takes its "
            "full stress along the grain, at 8 diameters only 40 %. Leave the nut some thread to tighten "
            "after a year, when the wood has dried."
        ),
        "formulas_latex": [
            r"P = f_{cp} t_e d \lambda_1",
            r"Q = f_{cn} t_e d \lambda_2 d_f \le P",
            r"F_1 = \frac{PQ}{P\sin^2\theta + Q\cos^2\theta}",
            r"\text{double shear: } t_e = t \le 2t_s",
            r"\text{else: } t_e = 2\min(t, t_s) \text{ and half the load in each plane}",
            r"s_1 = 4d, \quad A_n = 0.8\,n\,t_e d",
        ],
    },
    "mechanical/J-7404": {
        "group": "timber-india",
        "slug": "j-7404-sp33-wooden-disc-dowel",
        "featured_case": "J-7404-V1",
        "guidance": (
            "Make the disc of a dense hardwood such as babul and a little thicker than the balanced "
            "thickness. A softer member governs the pressure, so give its strength too. For a force at an "
            "angle take the strength from mechanical/J-5303."
        ),
        "formulas_latex": [
            r"P_s = \frac{\pi d^2 s}{4}",
            r"P_c = \frac{t c d}{2}",
            r"P_1 = \min(P_s, P_c)",
            r"t_b = \frac{\pi d s}{2c}",
            r"n_e = n \text{ up to } 3, \text{ a third for each more}",
            r"P = n_s n_e P_1",
        ],
    },
    "mechanical/J-8113": {
        "group": "timber-india",
        "slug": "j-8113-timber-roof-truss-proportions",
        "featured_case": "J-8113-V1",
        "guidance": (
            "Fix the panel length first, by the roof sheets or the purlins, then the height. A flat pitch "
            "makes the chords heavy: at a slope of 15° the top chord carries almost four times the lift. "
            "Then size the chords as spaced columns and ties."
        ),
        "formulas_latex": [
            r"P = q s a, \quad R = \frac{nP}{2}",
            r"\text{pitched: } C = \frac{R - P/2}{\sin\alpha}, \quad T = \frac{R - P/2}{\tan\alpha}",
            r"\text{parallel: } C = T = \frac{nPL}{8h}",
            r"\text{double pitch: } h = \tfrac{L}{8} \text{ to } \tfrac{7L}{20}",
            r"\text{mono pitch: } h = \tfrac{L}{4} \text{ to } \tfrac{7L}{10}",
            r"\text{parallel: } h = \tfrac{L}{10} \text{ to } \tfrac{L}{6}",
            r"c = \tfrac{L}{200}, \text{ or } \tfrac{L}{100} \text{ for unseasoned wood}",
        ],
    },
    "mechanical/J-8504": {
        "group": "timber-india",
        "slug": "j-8504-is3670-timber-floor-joist",
        "featured_case": "J-8504-V1",
        "guidance": (
            "Start with the depth by the rule of thumb: 170 mm for a span of 3 m. Deflection mostly "
            "governs, since the dead load counts twice. Joists over 2.5 m long need a row of strutting "
            "every 2 m. Let the joists span the short way of the room."
        ),
        "formulas_latex": [
            r"w = (g + q)s",
            r"f_{ab} = \frac{6M}{bD^2}, \quad M = \frac{wL^2}{8}",
            r"H = \frac{3V}{2bD}, \quad V = w\left(\frac{L}{2} - D\right)",
            r"\delta = \frac{5(2g + q)sL^4}{384EI} \le \frac{L}{360}",
            r"f_t = \frac{3(g + q)s^2}{4t^2}",
            r"D_g = 4L + 5, \text{ in cm with } L \text{ in m}",
        ],
    },
    "mechanical/J-6402": {
        "group": "timber-members",
        "slug": "j-6402-timber-inclined-bearing",
        "featured_case": "J-6402-V1",
        "guidance": (
            "The strength falls fast: at 45° a softwood keeps about a fifth to a quarter of its strength "
            "along the grain. In a step joint cut the front face along the bisector of the angle, so both "
            "members are pressed at the same smaller angle."
        ),
        "formulas_latex": [
            r"\sigma_{c,\alpha} = \frac{F_d}{b\,l}",
            r"f_{c,\alpha,d} = \frac{f_{c,0,d}}{\frac{f_{c,0,d}}{k_{c,90} f_{c,90,d}}\sin^2\alpha + \cos^2\alpha}",
        ],
    },
    "mechanical/J-6408": {
        "group": "timber-members",
        "slug": "j-6408-tapered-glulam-beam",
        "featured_case": "J-6408-V1",
        "guidance": (
            "The worst section is not at midspan: with an end depth of half the ridge depth it lies at a "
            "quarter of the span. Keep cut laminations on the compressed side, where the factor is far "
            "milder, and the slope below about 10°."
        ),
        "formulas_latex": [
            r"x_0 = \frac{l\,h_s}{h_s + h_1} \text{ (single)}, \quad \frac{l\,h_s}{2h_1} \text{ (double)}",
            r"M_d = \frac{q_d x_0 (l - x_0)}{2}, \quad \sigma_{m,d} = \frac{6M_d}{b h_x^2}",
            r"k_{m,\alpha} = \frac{1}{\sqrt{1 + \left(\frac{f_{m,d}\tan\alpha}{1.5f_{v,d}}\right)^2 + \left(\frac{f_{m,d}\tan^2\alpha}{f_{c,90,d}}\right)^2}} \text{ (compression)}",
            r"\text{tension: } 0.75f_{v,d},\; f_{t,90,d} \text{ replace } 1.5f_{v,d},\; f_{c,90,d}",
            r"\sigma_{m,d} \le k_{m,\alpha} f_{m,d} \text{ (tapered edge)}, \quad \sigma_{m,d} \le f_{m,d}",
        ],
    },
    "mechanical/J-6409": {
        "group": "timber-members",
        "slug": "j-6409-glulam-beam-apex",
        "featured_case": "J-6409-V1",
        "guidance": (
            "Tension across the grain governs most of these beams, because glulam carries only about 0.3 "
            "to 0.4 MPa there. A larger radius or a flatter slope helps more than more depth. Add rods or "
            "long screws where the utilization passes about 60 %."
        ),
        "formulas_latex": [
            r"\sigma_{m,d} = k_l\frac{6M_{ap}}{b h_{ap}^2} \le k_r f_{m,d}",
            r"k_l = k_1 + k_2\frac{h_{ap}}{r} + k_3\left(\frac{h_{ap}}{r}\right)^2 + k_4\left(\frac{h_{ap}}{r}\right)^3, \quad r = r_{in} + 0.5h_{ap}",
            r"k_1 = 1 + 1.4\tan\alpha + 5.4\tan^2\alpha, \quad k_2 = 0.35 - 8\tan\alpha",
            r"k_3 = 0.6 + 8.3\tan\alpha - 7.8\tan^2\alpha, \quad k_4 = 6\tan^2\alpha",
            r"\sigma_{t,90,d} = k_p\frac{6M_{ap}}{b h_{ap}^2} - 0.6\frac{p_d}{b}",
            r"\begin{aligned} k_p &= 0.2\tan\alpha + (0.25 - 1.5\tan\alpha + 2.6\tan^2\alpha)\frac{h_{ap}}{r} \\ &\quad + (2.1\tan\alpha - 4\tan^2\alpha)\left(\frac{h_{ap}}{r}\right)^2 \end{aligned}",
            r"\frac{\tau_d}{f_{v,d}} + \frac{\sigma_{t,90,d}}{k_{dis} k_{vol} f_{t,90,d}} \le 1, \quad k_{vol} = \left(\frac{0.01 \text{ m}^3}{V}\right)^{0.2}",
        ],
    },
    "mechanical/J-6501": {
        "group": "timber-systems-en",
        "slug": "j-6501-glued-thin-webbed-beam",
        "featured_case": "J-6501-V1",
        "guidance": (
            "The flanges carry the bending and the webs the shear, so put the wood far apart and keep the "
            "web just thick enough. Above 35 web thicknesses more height no longer adds shear capacity. "
            "Stiffeners at the supports and under point loads stop the web from folding."
        ),
        "formulas_latex": [
            r"EI = \frac{E_f b (H^3 - h_w^3)}{12} + \frac{E_w n_w b_w H^3}{12}, \quad H = h_w + 2h_f",
            r"\sigma_{f,max} = \frac{E_f M_d H}{2EI} \le f_{m,d}",
            r"\sigma_f = \frac{E_f M_d (h_w + h_f)}{2EI} \le f_{t,0,d},\; k_c f_{c,0,d}",
            r"k_c \text{ from } \lambda = \sqrt{12}\,\frac{l_c}{b}",
            r"V_R = n_w b_w \min(h_w,\; 35b_w)\left(1 + \frac{h_f}{h_w}\right) f_{v,0,d}, \quad h_w \le 70b_w",
            r"\tau_g = \frac{V_d E_f S_f}{EI \cdot 2h_f}, \quad S_f = \frac{b h_f (h_w + h_f)}{2}",
            r"f_g = f_{v,90,d}\min\left(1,\; \left(\frac{4b_{ef}}{h_f}\right)^{0.8}\right), \quad b_{ef} = \frac{b_w}{2} \text{ (i)},\; b_w \text{ (box)}",
        ],
    },
    "mechanical/J-6502": {
        "group": "timber-systems-en",
        "slug": "j-6502-glued-stressed-skin-panel",
        "featured_case": "J-6502-V1",
        "guidance": (
            "Sheets glued to both sides can triple the stiffness of a floor joist. The top sheet counts "
            "over 20 to 30 of its thicknesses only, so close ribs use thin sheets best. Glue pressed with "
            "screws needs controlled moisture and spacing, or the joint must be treated as slipping."
        ),
        "formulas_latex": [
            r"b_{ef} = b_{c,ef} + b_w \text{ (inner)}, \quad 0.5b_{c,ef} + b_w \text{ (edge)}",
            r"b_{c,ef} = \min(b_f,\; k_s l,\; k_b h_{f,c}), \quad b_{t,ef} = \min(b_f,\; k_s l)",
            r"k_s = 0.1 \text{ (plywood)},\; 0.15 \text{ (OSB)},\; 0.2 \text{ (other)}; \quad k_b = 20,\; 25,\; 25,\; 30",
            r"EI_{ef} = \sum\left(E_i I_i + E_i A_i (z_i - z_0)^2\right)",
            r"\sigma_i = \frac{E_i M_d |z_i - z_0|}{EI_{ef}}",
            r"\tau_g = \frac{V_d E_f A_f |z_f - z_0|}{EI_{ef}\, b_w}",
            r"\tau_g \le f_{v,90,d}\min\left(1,\; \left(\frac{k_n h_f}{b_w}\right)^{0.8}\right), \quad k_n = 8 \text{ (inner)},\; 4 \text{ (edge)}",
        ],
    },
    "mechanical/J-6504": {
        "group": "timber-systems-en",
        "slug": "j-6504-mechanically-jointed-column",
        "featured_case": "J-6504-V1",
        "guidance": (
            "A nailed column reaches perhaps half of the stiffness of a solid one in slender cases, and "
            "the joints cost less in long columns than in short ones. Closer fasteners help until the "
            "factor γ is near 0.8; after that only more depth does."
        ),
        "formulas_latex": [
            r"\lambda_{ef} = l\sqrt{\frac{A_{tot}}{I_{ef}}}",
            r"I_{ef} = 2\left(\frac{b_1 h_1^3}{12} + \gamma b_1 h_1 a^2\right) + \frac{b_2 h_2^3}{12}, \quad a = \frac{h_1 + h_2}{2}",
            r"\gamma = \frac{1}{1 + \frac{\pi^2 E_{mean} b_1 h_1 s}{K l^2}}",
            r"N_R = k_c f_{c,0,d} A_{tot}",
            r"V_d = \frac{F_{c,d}}{120k_c} \; (\lambda_{ef} < 30), \quad \frac{F_{c,d}\lambda_{ef}}{3600k_c}, \quad \frac{F_{c,d}}{60k_c} \; (\lambda_{ef} \ge 60)",
            r"F_1 = \frac{\gamma b_1 h_1 a\, s\, V_d}{I_{ef}}",
        ],
    },
    "mechanical/J-7209": {
        "group": "timber-joints-en",
        "slug": "j-7209-timber-multiple-shear-planes",
        "featured_case": "J-7209-V1",
        "guidance": (
            "Slender dowels with two hinges in every plane give a tough joint. Choose the timber outside "
            "the plates about as thick as the longest part that a hinge can still use, and the pieces "
            "between plates about twice that: more timber adds nothing."
        ),
        "formulas_latex": [
            r"\begin{aligned} F_1 = \min\Big(&f_{h,k}t_1 d,\; f_{h,k}t_1 d\Big(\sqrt{2 + \tfrac{4M_y}{f_{h,k}d\,t_1^2}} - 1\Big), \\ &2.3\sqrt{M_y f_{h,k} d}\Big) \end{aligned}",
            r"F_2 = \min\left(0.5f_{h,k}t_2 d,\; 2.3\sqrt{M_y f_{h,k} d}\right)",
            r"F_R = 2F_1 + 2(n_p - 1)F_2",
            r"F_{Rd} = \frac{k_{mod}\, n_{ef}\, F_R}{\gamma_M}",
        ],
    },
    "mechanical/J-7216": {
        "group": "timber-joints-en",
        "slug": "j-7216-timber-moment-joint",
        "featured_case": "J-7216-V1",
        "guidance": (
            "Inside the joint the timber feels a shear force several times that of the member beside it, "
            "and this often sets the depth of a frame corner. A wide ring near the edges lowers the force "
            "on the dowels and this shear at the same time."
        ),
        "formulas_latex": [
            r"F_M = \frac{M_d r_{max}}{I_p}, \quad I_p = \sum r_i^2",
            r"\text{circle: } F_d = F_M + \frac{\sqrt{V_d^2 + N_d^2}}{n}",
            r"\text{rectangle: } F_d = \sqrt{\left(\frac{M_d y}{I_p} + \frac{N_d}{n}\right)^2 + \left(\frac{M_d x}{I_p} + \frac{V_d}{n}\right)^2}",
            r"V_j = \left|V_M - \frac{V_d}{2}\right|, \quad V_M = \frac{M_d \sum n_i r_i}{\pi I_p} \text{ (circle)}",
            r"V_M = \frac{M_d \sum_{x>0} x}{I_p} \text{ (rectangle)}, \quad \tau_j = \frac{1.5V_j}{b h}",
        ],
    },
    "mechanical/J-7301": {
        "group": "timber-joints-en",
        "slug": "j-7301-punched-metal-plate-joint",
        "featured_case": "J-7301-V1",
        "guidance": (
            "Turn the plate so that its main direction follows the larger force: teeth and steel are both "
            "strongest that way. The teeth usually govern in compression and the steel in tension "
            "splices."
        ),
        "formulas_latex": [
            r"\left(\frac{\tau_F}{f_{a,\alpha,\beta,d}}\right)^2 + \left(\frac{\tau_M}{f_{a,0,0,d}}\right)^2 \le 1",
            r"\tau_F = \frac{F_{Ed}}{A_{ef}}, \quad \tau_M = \frac{4M_{Ed}}{A_{ef} d_{ef}}, \quad d_{ef} = \sqrt{\left(\frac{A_{ef}}{h_{ef}}\right)^2 + h_{ef}^2}",
            r"f_{a,\alpha,0,k} = f_{a,0,0,k} + k_1\min(\alpha,\alpha_0) + k_2\max(\alpha - \alpha_0,\; 0)",
            r"f_s = f_{a,0,0,k} - (f_{a,0,0,k} - f_{a,90,90,k})\sin(\max(\alpha,\beta))",
            r"f_{a,\alpha,\beta,k} = f_s, \text{ for } \beta \le 45^\circ \text{ at least } f_{a,\alpha,0,k} - (f_{a,\alpha,0,k} - f_{a,90,90,k})\frac{\beta}{45^\circ}",
            r"\left(\frac{F_x}{F_{x,Rd}}\right)^2 + \left(\frac{F_y}{F_{y,Rd}}\right)^2 \le 1",
            r"F_x = F_{Ed}\cos\alpha \pm \frac{4M_{Ed}\sin\gamma}{l}, \quad F_y = F_{Ed}\sin\alpha \pm \frac{4M_{Ed}\cos\gamma}{l}",
            r"F_{x,Rk} = \max\left(|f_{n,0,k}\, l \sin(\gamma - \gamma_0\sin 2\gamma)|,\; |f_{v,0,k}\, l\cos\gamma|\right)",
            r"F_{y,Rk} = \max\left(|f_{n,90,k}\, l\cos\gamma|,\; k f_{v,90,k}\, l\sin\gamma\right)",
            r"k = 1 + k_v\sin 2\gamma \text{ for } F_x > 0, \quad \text{else } 1",
        ],
    },
    "mechanical/J-7302": {
        "group": "timber-joints-en",
        "slug": "j-7302-split-ring-shear-plate",
        "featured_case": "J-7302-V1",
        "guidance": (
            "One ring carries as much as several bolts of the same joint, but it needs a long end: the "
            "full capacity at a loaded end takes two diameters. Rings suit forces along the grain; across "
            "the grain they lose about 30 %."
        ),
        "formulas_latex": [
            r"F_{v,0,Rk} = \min\left(k_1 k_2 k_3 k_4 \cdot 35d_c^{1.5},\; k_1 k_3 h_e \cdot 31.5d_c\right) \text{ in N and mm}",
            r"k_1 = \min\left(1,\; \frac{t_1}{3h_e},\; \frac{t_2}{5h_e}\right), \quad k_3 = \min\left(1.75,\; \frac{\rho_k}{350}\right)",
            r"k_2 = \min\left(k_a,\; \frac{a_{3,t}}{2d_c}\right) \text{ (loaded, } \alpha \le 30^\circ),\; k_a = 1.25 \text{ or } 1",
            r"k_4 = 1.0 \text{ (timber)},\; 1.1 \text{ (steel)}",
            r"F_{v,\alpha,Rk} = \frac{F_{v,0,Rk}}{(1.3 + 0.001d_c)\sin^2\alpha + \cos^2\alpha}",
            r"\begin{aligned} F_{Rd} &= \frac{k_{mod}}{\gamma_M}(0.2 + 0.8k_{s,red})\, n_{ef}\, n_r n_s F_{v,\alpha,Rk} \\ n_{ef} &= 2 + \left(1 - \frac{n}{20}\right)(n - 2) \end{aligned}",
        ],
    },
    "mechanical/J-8109": {
        "group": "timber-systems-en",
        "slug": "j-8109-timber-truss-chord",
        "featured_case": "J-8109-V1",
        "guidance": (
            "Check the chord twice: in the bay with the moment there and its buckling length, and at the "
            "node with the support moment and 0.6 of the longer bay. Take the axial force and the length "
            "from here to mechanical/J-6406."
        ),
        "formulas_latex": [
            r"l_{ef} = k_l l_b",
            r"k_l = 0.8 \text{ (outer)},\; 0.6 \text{ (inner, node)},\; 0 \text{ (beam end)},\; 1 \text{ (penultimate)}",
            r"k_l = 1 \text{ where } \sigma_m < 0.4\sigma_c",
            r"M_s = 0.9\max(M_1,\; M_2)",
            r"M_f = \frac{R^2}{2q_d} - 0.9M_1, \quad R = \frac{q_d l_b}{2} + \frac{0.9(M_1 - M_2)}{l_b}",
            r"N_d = 1.1N",
            r"\text{limits: } H > 0.15L, \quad H > 10h_m",
        ],
    },
    "mechanical/J-8110": {
        "group": "timber-systems-en",
        "slug": "j-8110-timber-frame-arch-imperfection",
        "featured_case": "J-8110-V1",
        "guidance": (
            "For an arch under snow on one side take the bow in opposite directions in the two halves; "
            "under even load take the shape with one long middle bow. Add the replacing loads to the real "
            "ones and run the second order analysis once."
        ),
        "formulas_latex": [
            r"\varphi = 0.005\min\left(1,\; \sqrt{\frac{5 \text{ m}}{h}}\right)",
            r"u_0 = \varphi h",
            r"e = 0.0025l",
            r"H_\varphi = \varphi P_d",
            r"q_e = \frac{8N_d e}{l^2}, \quad M_e = N_d e",
        ],
    },
    "mechanical/J-8401": {
        "group": "timber-systems-en",
        "slug": "j-8401-timber-concrete-composite-beam",
        "featured_case": "J-8401-V1",
        "guidance": (
            "A slab of 60 to 70 mm on old joists often doubles their strength and makes them three to "
            "four times as stiff. Put half of the connectors into the outer quarters of the span, where "
            "the shear is."
        ),
        "formulas_latex": [
            r"b_1 = b_2 + 2\min(0.2b_i + 0.1l,\; 0.2l,\; b_i), \quad b_i = \frac{e - b_2}{2}",
            r"\gamma_1 = \frac{1}{1 + \frac{\pi^2 E_1 A_1 s}{K l^2}}",
            r"a_2 = \frac{\gamma_1 E_1 A_1 a}{\gamma_1 E_1 A_1 + E_2 A_2}, \quad a_1 = a - a_2, \quad a = \frac{h_1}{2} + t + \frac{h_2}{2}",
            r"EI_{ef} = E_1 I_1 + \gamma_1 E_1 A_1 a_1^2 + E_2 I_2 + E_2 A_2 a_2^2",
            r"\text{concrete: } \sigma = \frac{(-\gamma_1 E_1 a_1 \pm 0.5E_1 h_1)M}{EI_{ef}}",
            r"\text{timber: } \sigma_2 = \frac{E_2 a_2 M}{EI_{ef}}, \quad \sigma_{m,2} = \frac{0.5E_2 h_2 M}{EI_{ef}}",
            r"F_1 = \frac{\gamma_1 E_1 A_1 a_1 s V}{EI_{ef}}, \quad \tau_2 = \frac{0.5E_2 \left(\frac{h_2}{2} + a_2\right)^2 V}{EI_{ef}}",
        ],
    },
    "mechanical/J-8407": {
        "group": "timber-systems-en",
        "slug": "j-8407-flitch-beam",
        "featured_case": "J-8407-V1",
        "guidance": (
            "The steel takes a share by its stiffness, not its strength: a plate of 10 mm between two "
            "planks of 50 mm carries over half of the load. Because steel is stressed n times as much as "
            "the timber at the same depth, a plate less deep than the timber is used better."
        ),
        "formulas_latex": [
            r"EI = \frac{E_t b h^3}{12} + \frac{E_s t_s h_s^3}{12}",
            r"k_s = \frac{E_s t_s h_s^3}{12EI}, \quad n = \frac{E_s}{E_t}",
            r"\sigma_t = \frac{E_t M h}{2EI}, \quad \sigma_s = \frac{E_s M h_s}{2EI}, \quad M = \frac{q l^2}{8}",
            r"w = \frac{5q l^4}{384EI}",
            r"F_b = k_s q s, \quad F_e = \frac{k_s q l}{2}",
        ],
    },
    "mechanical/J-9007": {
        "group": "timber-fire",
        "slug": "j-9007-timber-buckling-in-fire",
        "featured_case": "J-9007-V1",
        "guidance": (
            "Slender steel or thin timber bracing is gone after a few minutes, long before the beam it "
            "holds. A roof beam that was safe at 1.8 m between purlins can fail by tipping at half of its "
            "bending strength once it spans free."
        ),
        "formulas_latex": [
            r"f_{d,fi} = \frac{k_{mod,fi} k_{fi} f_k}{\gamma_{M,fi}}, \quad k_{fi} = 1.25 \text{ (solid)},\; 1.15 \text{ (glulam)},\; 1.1 \text{ (LVL)}",
            r"\text{column: } l_{ef} = L \text{ (pinned)},\; 0.7L \text{ (top)},\; 0.5L \text{ (intermediate)}",
            r"\text{column: } \lambda_{rel} = \frac{\sqrt{12}\, l_{ef}}{\pi \min(b_{fi}, h_{fi})}\sqrt{\frac{f_k}{E_{0,05}}}, \quad N_R = k_c f_{d,fi} b_{fi} h_{fi}",
            r"\text{beam: } \lambda_{rel} = \sqrt{\frac{f_k h_{fi} l_{ef}}{0.78b_{fi}^2 E_{0,05}}}, \quad M_R = \frac{k_{crit} f_{d,fi} b_{fi} h_{fi}^2}{6}",
        ],
    },
    "mechanical/J-9008": {
        "group": "timber-fire",
        "slug": "j-9008-timber-joint-in-fire",
        "featured_case": "J-9008-V1",
        "guidance": (
            "Bare joints rarely pass 30 minutes, and steel on the outside is the weakest choice. Sink the "
            "fasteners and close the holes with glued plugs as long as the extra timber, or hide the "
            "plates in slots with covered edges."
        ),
        "formulas_latex": [
            r"t_{d,fi} = 15 \text{ min};\; 20 \text{ min for dowels (Table 6.1)}",
            r"t_r = -\frac{1}{k}\ln\frac{F_{d,fi}\,\gamma_{M,fi}}{k_{fi} F_{v,Rk}} \le t_{max}",
            r"F_{R,fi} = \frac{\eta\, k_{fi} F_{v,Rk}}{\gamma_{M,fi}}, \quad \eta = e^{-k t_{req}}, \quad k_{fi} = 1.15 \text{ (wood)},\; 1.05 \text{ (steel sides)}",
            r"t_{1,min} = \max(50 \text{ mm},\; 50 \text{ mm} + 1.25(d - 12 \text{ mm}))",
            r"a_{fi} = 1.5\beta_n (t_{req} - t_{d,fi})",
            r"t_{ch} \ge t_{req} - 0.5t_{fi} \text{ (panels, A, H)}, \quad t_{req} - 1.2t_{fi} \text{ (F)}",
        ],
    },
    "mechanical/J-9105": {
        "group": "timber-systems-en",
        "slug": "j-9105-timber-behaviour-factor",
        "featured_case": "J-9105-V1",
        "guidance": (
            "The ductility comes from slender nails and dowels that bend, never from the wood. Many thin "
            "fasteners are better than a few thick ones, and a light timber frame with nailed boards "
            "earns the highest value."
        ),
        "formulas_latex": [
            r"q_0 = 1.5 \text{ (L)},\; 2 \text{ to } 2.5 \text{ (M)},\; 3 \text{ to } 5 \text{ (H) from Table 8.1}",
            r"\text{joints: } t \ge 10d,\; d \le 12 \text{ mm: } q_0; \quad t \ge 8d: \; q \le 2.5 \text{ (portal frames)}",
            r"\text{nailed sheathing: } t \ge 4d,\; d \le 3.1 \text{ mm: } q_0; \quad t \ge 3d: \; q \le 4",
            r"\text{not regular over the height: } q = \max(0.8q_0,\; 1.5)",
        ],
    },
    "mechanical/J-5007": {
        "group": "timber-material",
        "slug": "j-5007-glulam-volume-factor",
        "featured_case": "J-5007-V1",
        "guidance": (
            "A beam of 200 by 1000 mm over 20 m loses about a quarter of its bending strength by its "
            "volume. Do not combine this factor with the factor for tipping: take the smaller of the two, "
            "as the check of strength and the check of stability do."
        ),
        "formulas_latex": [
            r"k_v = \left(\frac{130\text{ mm}}{b}\cdot\frac{305\text{ mm}}{h}\cdot\frac{6400\text{ mm}}{L}\right)^{1/c} \le 1 \text{ (wide, } h > 300\text{ mm)}",
            r"k_v = \left(\frac{300\text{ mm}}{h}\right)^{1/9} \text{ (narrow, } h > 300\text{ mm)}",
            r"k_r = 1 - 2000\left(\frac{t}{R}\right)^2",
            r"f_{m,d} = k_v k_r f_m, \quad f_m' = k_r f_m",
        ],
    },
    "mechanical/J-6004": {
        "group": "timber-members",
        "slug": "j-6004-tapered-timber-column",
        "featured_case": "J-6004-V1",
        "guidance": (
            "A pinned column that grows from 150 to 250 mm counts as an even one of 194 mm. When the "
            "supports do not fit the table, a third of the taper counts, which is always safe for a foot "
            "fixed at the large end. Chinese drawings give the diameter of a log at its thin end."
        ),
        "formulas_latex": [
            r"b_n = b_{min} + (b_{max} - b_{min})\left[a - 0.15\left(1 - \frac{b_{min}}{b_{max}}\right)\right]",
            r"\begin{aligned} a &= 0.7 \text{ (fixed at large end, or pinned with two tapers)} \\ a &= 0.5 \text{ (pinned, one taper)} \\ a &= 0.3 \text{ (fixed at small end)} \end{aligned}",
            r"b_n = b_{min} + \frac{b_{max} - b_{min}}{3} \text{ (other supports)}",
            r"\text{log: } b_n = b_{min} + \frac{c_t\,l}{2}",
            r"\lambda = \sqrt{12}\,\frac{l_0}{b_n} \text{ (rectangle)}, \quad \frac{4\,l_0}{b_n} \text{ (log)}",
        ],
    },
    "mechanical/J-6005": {
        "group": "timber-members",
        "slug": "j-6005-built-up-lumber-column",
        "featured_case": "J-6005-V1",
        "guidance": (
            "Nails slip, so three nailed pieces carry only as much as 1.8 solid ones. Bolts raise that to "
            "2.25. If a post is just too weak, bolts instead of nails add a quarter at no extra timber."
        ),
        "formulas_latex": [
            r"N_u = k_n\,\varphi\,f_c\,b\,h, \quad b = n\,t",
            r"k_n = 0.60 \text{ (nails)}, \; 0.75 \text{ (bolts)}",
            r"\varphi \text{ from J-6002 with } \lambda = \sqrt{12}\,\max\left(\frac{l_x}{h}, \frac{l_y}{b}\right)",
        ],
    },
    "mechanical/J-6006": {
        "group": "timber-members",
        "slug": "j-6006-glulam-column",
        "featured_case": "J-6006-V1",
        "guidance": (
            "At l_0/b of 10 a glulam column still has most of its strength, at 20 about half. The ratio "
            "may reach 50 in use and 75 while the building goes up."
        ),
        "formulas_latex": [
            r"\frac{N}{A_n f_c} \le 1, \quad \frac{N}{\varphi\,b_c h_c f_c} \le 1",
            r"\varphi = \frac{1 + r}{1.8} - \sqrt{\left(\frac{1 + r}{1.8}\right)^2 - \frac{r}{0.9}}, \quad r = \frac{f_{cE}}{f_c}",
            r"f_{cE} = \frac{0.47E}{(l_0/b)^2}",
            r"b_c = b_{min} + (b_{max} - b_{min})\left[a - 0.15\left(1 - \frac{b_{min}}{b_{max}}\right)\right]",
            r"a = 0.7,\; 0.5 \text{ or } 0.3 \text{ by the supports; else } b_c = b_{min} + \frac{b_{max} - b_{min}}{3}",
        ],
    },
    "mechanical/J-6203": {
        "group": "timber-members",
        "slug": "j-6203-glulam-beam-column",
        "featured_case": "J-6203-V1",
        "guidance": (
            "Look at the parts: a large axial part calls for a shorter buckling length, a large part "
            "along the depth for more depth or closer holds against tipping. The squared axial term makes "
            "small loads almost free."
        ),
        "formulas_latex": [
            r"\begin{aligned} U &= \left(\frac{N}{A\,\varphi f_c}\right)^2 + \frac{M_x}{W_x f_x\left(1 - \frac{N}{A f_{cEx}}\right)} \\ &\quad + \frac{M_y}{W_y f_{my}\left[1 - \frac{N}{A f_{cEy}} - \left(\frac{M_x}{W_x f_{mE}}\right)^2\right]} \le 1 \end{aligned}",
            r"f_x = \min(k_v, \varphi_l)\,f_{mx}",
            r"f_{cEx} = \frac{0.47E}{(l_x/h)^2}, \quad f_{cEy} = \frac{0.47E}{(l_y/b)^2}",
            r"f_{mE} = \frac{0.67E}{\lambda^2}, \quad \lambda = \sqrt{\frac{l_e h}{b^2}}",
            r"U_p \text{: the same with } \varphi = \varphi_l = 1",
        ],
    },
    "mechanical/J-6301": {
        "group": "timber-members",
        "slug": "j-6301-tapered-glulam-strength",
        "featured_case": "J-6301-V1",
        "guidance": (
            "Slopes above 5° cost much bending strength, because shear and pressure act along the cut "
            "layers. The worst section lies nearer to the low end the steeper the beam is, so more depth "
            "at midspan does not help: raise the end."
        ),
        "formulas_latex": [
            r"z = \frac{l\,h_a}{2h_a + l\tan\theta}, \quad h_z = 2h_a\frac{h_a + l\tan\theta}{2h_a + l\tan\theta} \text{ (even load)}",
            r"\sigma_m = \frac{3ql^2}{4b h_a(h_a + l\tan\theta)} \text{ (even load)}",
            r"\text{point load: } z = \min\left(c, \frac{h_a}{\tan\theta}\right), \quad \sigma_m = \frac{6M}{b h_z^2}",
            r"\sigma_m \le \min(\varphi_l k_i, k_v) f_m'",
            r"k_i = \frac{1}{\sqrt{1 + \left(\frac{f_m'\tan\theta}{f_v}\right)^2 + \left(\frac{f_m'\tan^2\theta}{f_{c,90}}\right)^2}}",
            r"\sigma_m\tan\theta \le f_v, \quad \sigma_m\tan^2\theta \le f_{c,90}, \quad \frac{3V}{2b h_a} \le f_v",
        ],
    },
    "mechanical/J-6302": {
        "group": "timber-members",
        "slug": "j-6302-tapered-glulam-deflection",
        "featured_case": "J-6302-V1",
        "guidance": (
            "The table fits the integration to a few percent. Table 4.2.5 allows l/250 for floor beams "
            "and purlins above 3.3 m, l/200 for shorter purlins, l/150 for rafters and l/120 to l/240 for "
            "main roof beams."
        ),
        "formulas_latex": [
            r"h_c = k_c h_a, \quad C_h = \frac{h_b - h_a}{h_a}",
            r"\text{double: } k_c = 1 + 0.66C_h \; (C_h \le 1), \quad 1 + 0.62C_h \; (C_h \le 3)",
            r"\text{single: } k_c = 1 + 0.46C_h \; (C_h \le 1.1), \quad 1 + 0.43C_h \; (C_h \le 2)",
            r"w_q = \frac{5q_k l^4}{32Eb h_c^3}",
            r"w'' = -\frac{M(x)}{E\,I(x)} \text{ (point load and exact value)}",
        ],
    },
    "mechanical/J-6303": {
        "group": "timber-members",
        "slug": "j-6303-curved-glulam-beam",
        "featured_case": "J-6303-V1",
        "guidance": (
            "Tension across the grain usually governs a beam that is bent open: its strength is only a "
            "third of the shear strength. A larger radius or more width helps; more depth at the ridge "
            "helps little, because it also raises the radial factor."
        ),
        "formulas_latex": [
            r"\sigma_m = K_\theta\frac{6M}{b h_b^2} \le \min(\varphi_l, k_v)\,k_r f_m'",
            r"K_\theta = D + H\frac{h_b}{R_m} + F\left(\frac{h_b}{R_m}\right)^2 \text{ (pitched)}, \quad 1 \text{ (even)}",
            r"k_r = 1 - 2000\left(\frac{t}{R}\right)^2, \quad R_m = R + \frac{h_b}{2}",
            r"\sigma_r = \frac{3M}{2R_m b h_b} \le f_r \text{ (even)}",
            r"\sigma_r = K_r C_r\frac{6M}{b h_b^2} \le f_r \text{ (pitched)}, \quad K_r = A + B\frac{h_b}{R_m} + C\left(\frac{h_b}{R_m}\right)^2",
            r"C_r = \alpha + \beta\frac{h_b}{R_m} \text{ (even load)}",
            r"f_r = \frac{f_v}{3} \text{ (opens)}, \quad f_{c,90} \text{ (closes)}",
            r"\omega_c = \frac{5q_k l^4}{32E b h_{eq}^3}, \quad h_{eq} = (h_a + h_b)(0.5 + 0.735\tan\theta_T) - 1.41h_b\tan\theta_B",
        ],
    },
    "mechanical/J-6305": {
        "group": "timber-members",
        "slug": "j-6305-glulam-beam-end",
        "featured_case": "J-6305-V1",
        "guidance": (
            "A notch on the stretched side costs the cube of the depth that is left: with a tenth cut "
            "away the end carries 73 % of the shear. The same notch on the pressed side costs next to "
            "nothing, so cut there if you can choose. For a beam that hangs on bolts put them near the "
            "edge away from the force."
        ),
        "formulas_latex": [
            r"\text{tension side, connection within } 5h\text{: } \tau = \frac{3V}{2A_n}\left(\frac{h}{h_n}\right)^2 \le f_v",
            r"\text{connection farther away: } \tau = \frac{3V}{2b h_n}",
            r"\text{compression side, } y_n \le h_n\text{: } \tau = \frac{3V}{2b\left[h - \frac{y_n(h - h_n)}{h_n}\right]}",
            r"\text{compression side, } y_n > h_n\text{: } \tau = \frac{3V}{2b h_n}",
            r"h_{lim} = \min\left(\frac{h}{10}, 75\text{ mm}\right) \text{ (tension side)}, \quad \frac{2h}{5} \text{ (compression side)}",
        ],
    },
    "mechanical/J-7006": {
        "group": "timber-joints",
        "slug": "j-7006-timber-fastener-group-factor",
        "featured_case": "J-7006-V1",
        "guidance": (
            "The first and the last bolts of a long row carry the most. Eight bolts in one row through "
            "small members work like five; two rows of four do much better. Members of equal stiffness on "
            "both sides help too."
        ),
        "formulas_latex": [
            r"k_g = \frac{m(1 - m^{2n})}{n\left[(1 + R m^n)(1 + m) - 1 + m^{2n}\right]}\cdot\frac{1 + R}{1 - m}",
            r"m = u - \sqrt{u^2 - 1}, \quad u = 1 + \frac{\gamma s}{2}\left(\frac{1}{E_m A_m} + \frac{1}{E_s A_s}\right)",
            r"R = \min\left(\frac{E_m A_m}{E_s A_s}, \frac{E_s A_s}{E_m A_m}\right)",
            r"s_b > 4a\text{: two neighbouring rows count as one with } 2n",
        ],
    },
    "mechanical/J-7007": {
        "group": "timber-joints",
        "slug": "j-7007-multiple-shear-bolts",
        "featured_case": "J-7007-V1",
        "guidance": (
            "More planes help only as long as no member is thin: one thin outer member pulls every plane "
            "down to its own capacity. Put the thin members inside or make them equal."
        ),
        "formulas_latex": [
            r"F_u = n_v\,n\,Z_d, \quad Z_d = \min_i Z_{d,i}",
            r"\text{three members: } n_v = 2, \text{ double shear, weaker outer member twice}",
            r"\text{four or more: } n_v = \text{members} - 1, \text{ every plane as single shear}",
            r"Z_{d,i} = C_m C_t C_n k_g\,k_{min}\,t_s d f_{es} \text{ from J-7004}",
        ],
    },
    "mechanical/J-7011": {
        "group": "timber-joints",
        "slug": "j-7011-glulam-fastener-adjustment",
        "featured_case": "J-7011-V1",
        "guidance": (
            "Dead load alone with its factor of 0.65 often governs roofs with heavy covering: run the "
            "check twice, once with all loads and once with the dead load. Long rows cost more than a "
            "second row does."
        ),
        "formulas_latex": [
            r"Z' = k_u k_n k_e k_g Z, \quad F_u = n\,n_r Z'",
            r"\begin{aligned} k_u\text{: product of } & 0.8 \text{ (moist)}, \; 0.8 \text{ (hot)}, \; 0.9 \text{ (outdoor)}, \\ & 0.65 \text{ (permanent) or } 1.2 \text{ (construction)} \end{aligned}",
            r"k_n = 1.05 \text{ (25 years)}, \; 1 \text{ (50 years)}, \; 0.9 \text{ (100 years)}",
            r"k_e = 0.75 \text{ (lag screw pulled out)}, \; 0.67 \text{ (bolt, dowel or lag screw in shear)}",
            r"k_g \text{ by the equation of J-7006}",
        ],
    },
    "mechanical/J-7012": {
        "group": "timber-joints",
        "slug": "j-7012-timber-shear-plate",
        "featured_case": "J-7012-V1",
        "guidance": (
            "Plates in a square end carry only 60 % of the value across the grain, so a slanted cut or a "
            "steel shoe on the sides is far better. With plates on both faces the thickness of the member "
            "counts: go to 64 mm with small plates and to 88 mm with large ones."
        ),
        "formulas_latex": [
            r"N_\theta = \frac{P\,Q}{P\sin^2\theta + Q\cos^2\theta}",
            r"Q_{90} = 0.6\,Q",
            r"P_\alpha = \frac{P\,Q_{90}}{P\sin^2\alpha + Q_{90}\cos^2\alpha}, \quad Q_\alpha = \frac{Q\,Q_{90}}{Q\sin^2\alpha + Q_{90}\cos^2\alpha}",
            r"N_\alpha = \frac{P_\alpha Q_\alpha}{P_\alpha\sin^2\varphi + Q_\alpha\cos^2\varphi} \text{ (in the end)}",
            r"\begin{aligned} & P \text{ includes } k_s = 1.11,\,1.05,\,1.00 \text{ for } J_1, J_2, J_3 \text{ (102 mm on steel)} \\ & F_u = n\,k_g k_u N \end{aligned}",
        ],
    },
    "mechanical/J-7014": {
        "group": "timber-joints",
        "slug": "j-7014-timber-net-section",
        "featured_case": "J-7014-V1",
        "guidance": (
            "Put the holes behind each other along the grain: a second bolt in line costs nothing, one "
            "beside it costs its full width. Staggering helps only from 150 mm on, or from 4 diameters on "
            "in glulam."
        ),
        "formulas_latex": [
            r"A_n = b\,t - A_h, \quad N \le A_n f_t",
            r"A_h = b_h t + (b_D - b_h)\,a\,n_f",
            r"b_h, b_D\text{: width of holes and plates within } s_0, \text{ overlaps once}",
            r"s_0 = 150\text{ mm (GB 50005)}, \; < 4d_0 \text{ (glulam)}, \; D \text{ (shear plates)}",
        ],
    },
    "mechanical/J-9003": {
        "group": "timber-fire",
        "slug": "j-9003-glulam-fire-resistance",
        "featured_case": "J-9003-V1",
        "guidance": (
            "Width decides: one hour takes 91 mm off the width of a beam and 46 mm off its depth. A beam "
            "of 150 mm keeps only 59 mm and tips over easily; 200 mm and more suit one hour of bare "
            "exposure."
        ),
        "formulas_latex": [
            r"\beta_e = \frac{1.2\,\beta_n}{t^{0.187}}, \quad T = \beta_e t",
            r"b_t = b - 2T, \quad h_t = h - T \text{ (three sides)}, \; h - 2T \text{ (four)}",
            r"f_{m,fi} = \min(k_v, \varphi_l)\cdot 1.36f_{mk}, \quad f_{c,fi} = \varphi\cdot 1.36f_{ck}",
            r"f_{mE} = 1.22\cdot\frac{0.67\,(1.05E)}{\lambda^2}, \quad f_{cE} = 1.22\cdot\frac{0.47\,(1.05E)}{(l_0/b)^2}",
            r"U = \left(\frac{\sigma_c}{f_{c,fi}}\right)^2 + \frac{\sigma_m}{f_{m,fi}\left(1 - \frac{\sigma_c}{f_{cEx}}\right)} \text{ (both loads)}",
        ],
    },
    "mechanical/J-5010": {
        "group": "timber-material",
        "slug": "j-5010-incised-treated-timber",
        "featured_case": "J-5010-V1",
        "guidance": (
            "Many species take up preservative only through small cuts in the surface. For thin lumber "
            "the loss is one fifth of the strength, so sill plates and decks in treated wood often need "
            "one size more."
        ),
        "formulas_latex": [
            r"f_i = k_f f, \quad k_f = 0.8",
            r"E_i = k_m E, \quad k_m = 0.9",
        ],
    },
    "mechanical/J-7603": {
        "group": "timber-systems",
        "slug": "j-7603-timber-sill-anchor-bolts",
        "featured_case": "J-7603-V1",
        "guidance": (
            "Long walls are often ruled by the spacing of 2 m, short stiff walls by the shear. Short "
            "pieces of plate still need two bolts, since a single one lets the plate turn."
        ),
        "formulas_latex": [
            r"V_b = \frac{1.2 V}{n}, \quad T_b = \frac{1.2 T}{n}",
            r"u = \frac{V_b}{Z_v} + \frac{T_b}{Z_t} \le 1",
            r"s = \frac{L - 2 a_1}{n - 1} \le 2\text{ m}",
            r"d \ge 12\text{ mm}, \; l_e \ge 300\text{ mm}, \; 100\text{ mm} \le a_1 \le 300\text{ mm}",
        ],
    },
    "mechanical/J-8001": {
        "group": "timber-systems",
        "slug": "j-8001-prescriptive-timber-shear-walls",
        "featured_case": "J-8001-V1",
        "guidance": (
            "In quiet regions wind on the long face usually rules for the walls across it, and "
            "earthquakes rule for compact houses with several storeys. If the length does not fit between "
            "the windows, sheathing on both faces halves it."
        ),
        "formulas_latex": [
            r"l_E = k_s k_c c_E A",
            r"l_W = k_s c_W L",
            r"l_{min} = \max(l_E, l_W)",
            r"\begin{aligned} & k_s = 1,\ 0.5 \text{ (both sides)},\ 2 \text{ (gypsum) or } 3.5/f_{vt}; \\ & k_c = 1.2 \text{ with a concrete topping} \end{aligned}",
        ],
    },
    "mechanical/J-8009": {
        "group": "timber-systems",
        "slug": "j-8009-floor-joist-wall-cantilever",
        "featured_case": "J-8009-V1",
        "guidance": (
            "A wall set back by a little more than the joist depth suddenly counts in full. Moving it "
            "closer to the support, or doubling the joists below it, is the usual cure."
        ),
        "formulas_latex": [
            r"P_c = 0 \text{ if } a_w < h, \text{ else } P",
            r"V = \frac{q l}{2} + P_c \left(1 - \frac{a_w}{l}\right)",
            r"\tau = \frac{1.5 V}{b h} \le f_v",
            r"c_{max} = 400\text{ mm for } 40 \times 185\text{ mm, } 610\text{ mm from } 40 \times 235\text{ mm}",
        ],
    },
    "mechanical/J-8010": {
        "group": "timber-systems",
        "slug": "j-8010-timber-roof-uplift-ties",
        "featured_case": "J-8010-V1",
        "guidance": (
            "Light roofs with wide eaves in strong wind are the usual problem. The corners and edges of "
            "the roof see much more suction than its middle, so use the edge values for the trusses "
            "there."
        ),
        "formulas_latex": [
            r"n_u = 1.2 \left(\frac{w_u l}{2} + w_c c\right) - g \left(\frac{l}{2} + c\right)",
            r"F_t = n_u s \le R_t",
            r"s_{max} = \min\left(2.4\text{ m}, \frac{R_t}{n_u}\right)",
        ],
    },
    "mechanical/J-8014": {
        "group": "timber-systems",
        "slug": "j-8014-timber-framed-infill-wall",
        "featured_case": "J-8014-V1",
        "guidance": (
            "Wind nearly always rules, and stiffness before strength: with a brittle finish the depth of "
            "the studs follows from H/360. In a warm outer wall the insulation often asks for deeper "
            "studs anyway."
        ),
        "formulas_latex": [
            r"q_{Ek} = \beta_E \alpha_{max} g_k, \; \beta_E = 5.0; \quad P_{Ek} = \beta_E \alpha_{max} g_k H L",
            r"q_d = \max(\gamma_w w_k,\ \gamma_E q_{Ek} + 0.2 \gamma_w w_k)",
            r"M = \frac{q_d s H^2}{8}, \quad \sigma_m = \frac{6 M}{b h^2} \le f_m",
            r"\tau = \frac{1.5 q_d s H}{2 b h} \le f_v",
            r"w = \frac{5 w_k s H^4}{384 E I} \le H/360 \text{ or } H/250",
        ],
    },
    "mechanical/J-8103": {
        "group": "timber-systems",
        "slug": "j-8103-light-truss-support-bearing",
        "featured_case": "J-8103-V1",
        "guidance": (
            "Bearing across the grain is the weakest link of many light trusses. With a post above the "
            "support, nail plates on both faces of the chord bring back the full one-sided capacity."
        ),
        "formulas_latex": [
            r"\frac{N_c}{A K_B K_{Zcp}} \le f_{c,90}",
            r"A = b L_1 \text{ (one side, or both sides with nail plates)}, \quad \frac{b (L_1 + L_2)}{2} \le 1.5 b L_1 \text{ (both sides without plates)}",
            r"K_B \text{ from } 1.75 \text{ (12.5 mm) to } 1.00 \text{ (150 mm)}",
            r"K_{Zcp} = 1.00 \text{ for } b/h \le 1 \text{ to } 1.15 \text{ for } b/h \ge 2",
        ],
    },
    "mechanical/J-8104": {
        "group": "timber-systems",
        "slug": "j-8104-light-truss-deflection",
        "featured_case": "J-8104-V1",
        "guidance": (
            "Each member adds the product of its two forces, so the chords in the middle of the span "
            "matter most. A floor truss that meets the limits can still feel lively, so check its "
            "vibration as well."
        ),
        "formulas_latex": [
            r"w = \sum \frac{N n_1 l_i}{E A}",
            r"w \le w_{lim} = l/n_l",
            r"\begin{aligned} n_l = {} & 180 \text{ or } 360 \text{ (panel)},\ 120 \text{ (cantilever, overhang)}, \\ & 180 \text{ (span)},\ 360 \text{ or } 240 \text{ (span, dead or live load alone)} \end{aligned}",
        ],
    },
    "mechanical/J-8106": {
        "group": "timber-systems",
        "slug": "j-8106-sawn-timber-truss-chord",
        "featured_case": "J-8106-V1",
        "guidance": (
            "Purlins between the joints save rafters and cost chord depth. Set at the joints they take "
            "the moment out of the chord, and the slenderness between the ties is what is left to check."
        ),
        "formulas_latex": [
            r"M_l = \frac{(g + q) l^2}{8}, \quad M_j = -\frac{(g + q) l^2}{10}",
            r"P_j = (g + q) l",
            r"l_{0x} = l; \quad l_{0y} = l_y \text{ for chords, } l \text{ for web members}",
            r"\lambda = \max(l_{0x}/i_x,\ l_{0y}/i_y) \le 120 \text{ or } 150",
        ],
    },
    "mechanical/J-8108": {
        "group": "timber-systems",
        "slug": "j-8108-multi-ply-truss-nailing",
        "featured_case": "J-8108-V1",
        "guidance": (
            "The nails nearest to the loaded truss pass on the most. With three plies they carry two "
            "thirds of the load, so nail the plies one after the other and never only from the outside."
        ),
        "formulas_latex": [
            r"q_1 = q/n",
            r"F_n = q \left(\frac{n-1}{n}\right) \left(\frac{s}{n_r}\right) \le N_v",
            r"s_{max} = \frac{N_v n_r n}{q (n-1)}",
        ],
    },
    "mechanical/J-8304": {
        "group": "timber-nds",
        "slug": "j-8304-clt-wall-compression",
        "featured_case": "J-8304-V1",
        "guidance": (
            "The cross layers add no strength but hold the upright ones apart and give the stiffness. For "
            "walls of the usual height the loss from shear is some 5 to 15 %. Buckling rules thin "
            "three-layer walls, crushing thick ones."
        ),
        "formulas_latex": [
            r"EI_a = \frac{EI_e}{1 + \dfrac{K_s EI_e}{GA_e H^2}}",
            r"EI_m = k_E \, EI_a (1 - 1.645\, COV_E) \frac{1.03}{1.66}",
            r"F_{cE} = \frac{\pi^2 EI_m}{l_e^2 A_p}, \quad l_e = H \text{ or } H/2",
            r"C_P = \frac{1+\alpha}{2c} - \sqrt{\left(\frac{1+\alpha}{2c}\right)^2 - \frac{\alpha}{c}}, \quad \alpha = \frac{F_{cE}}{F_c^*}, \; c = 0.9",
            r"P_a = C_P F_c^* A_p",
        ],
    },
    "mechanical/J-9103": {
        "group": "timber-systems",
        "slug": "j-9103-timber-over-concrete-earthquake",
        "featured_case": "J-9103-V1",
        "guidance": (
            "A concrete ground floor is usually far stiffer than ten times the timber above, so the "
            "two-part method applies and saves a model. Joints between both parts then take 1.2 times "
            "their force."
        ),
        "formulas_latex": [
            r"r_K = K_l/K_u, \quad r_T = T_w/T_u",
            r"m_E = 3 \text{ if } r_K > 10 \text{ and } r_T \le 1.1; \; 1 \text{ if } r_K < 4; \text{ else } 2",
            r"G_{eq} = G_r + G_w/2",
            r"F_E = \frac{G_r}{G_{eq}} F_{Ek}",
        ],
    },
    "mechanical/J-9104": {
        "group": "timber-systems",
        "slug": "j-9104-timber-house-height-limits",
        "featured_case": "J-9104-V1",
        "guidance": (
            "Post-and-beam houses often carry a heavy earth roof on thin posts and did worst in past "
            "earthquakes, hence their low limit. A lighter roof helps more than thicker posts."
        ),
        "formulas_latex": [
            r"u = \max(H/H_{max},\ n/n_{max})",
            r"\begin{aligned} & H_{max} = 6\text{ m},\ n_{max} = 2 \text{ at 6 to 8}; \quad 3.3\text{ m and } 1 \text{ at 9}; \\ & \text{posts and beams: } 3\text{ m and } 1 \end{aligned}",
        ],
    },
    "mechanical/J-9301": {
        "group": "timber-heritage",
        "slug": "j-9301-historic-timber-strength",
        "featured_case": "J-9301-V1",
        "guidance": (
            "Old timber that stayed dry and sound keeps most of its strength; the factors cover the long "
            "loading and the brittleness of aged wood. Losses of section from rot usually matter more."
        ),
        "formulas_latex": [
            r"f_{ca} = k_1 f_c, \quad f_{ma} = k_2 f_m, \quad f_{va} = k_2 f_v",
            r"f_{90a} = k_3 f_{c,90}, \quad E_a = k_3 E",
            r"k = k_{age} k_g; \quad k_g = 0.8 \text{ for dead load alone}",
            r"\begin{aligned} k_{age}: {} & 0.95,\ 0.90,\ 0.90 \text{ at 100 years};\ 0.85,\ 0.80,\ 0.85 \text{ at 300}; \\ & 0.75,\ 0.70,\ 0.75 \text{ from 500}; \text{ new pieces } 0.85 \end{aligned}",
        ],
    },
    "mechanical/J-9302": {
        "group": "timber-heritage",
        "slug": "j-9302-stacked-timber-beams",
        "featured_case": "J-9302-V1",
        "guidance": (
            "Without joints two equal beams carry twice the load of one, not four times. The deepest beam "
            "of the stack draws the most load and has the highest stress, whatever its place."
        ),
        "formulas_latex": [
            r"k_j = \frac{I_j}{\sum I}",
            r"\sigma_m = \frac{k_j M}{W_j} \le f_m",
            r"\tau = \frac{1.5 k_j V}{A_j}, \text{ or } 4/3 \text{ for round beams, } \le f_v",
            r"k_n = 1 \text{ if the upper beams are shorter}",
        ],
    },
    "mechanical/J-9303": {
        "group": "timber-heritage",
        "slug": "j-9303-historic-timber-frame-period",
        "featured_case": "J-9303-V1",
        "guidance": (
            "A single hall with columns of 5 m swings with a period of about 0.4 s. Bracket sets and "
            "mortise joints work loose with age, so a measured period above the estimate hints at a soft "
            "frame."
        ),
        "formulas_latex": [
            r"T_t = 0.05 + 0.075 H",
            r"T_l = 0.05 + 0.072 H",
            r"T \text{ in s}, \; H \text{ in m}",
        ],
    },
    "mechanical/J-9304": {
        "group": "timber-heritage",
        "slug": "j-9304-existing-timber-safety-grade",
        "featured_case": "J-9304-V1",
        "guidance": (
            "Tap and probe the ends first: rot starts where beams enter damp walls. A deflection near the "
            "limit of l²/(3000·h) means the wood is close to splitting, whatever the calculation says."
        ),
        "formulas_latex": [
            r"a, b, c \text{ for } r_R \ge 1.00,\ 0.95,\ 0.90 \text{ (main) or } 1.00,\ 0.90,\ 0.85 \text{ (other), else } d",
            r"\begin{aligned} w_{lim} = {} & l_0/200 \text{ (truss)},\ \min(l_0^2/(3000 h),\ l_0/150) \text{ (beam)}, \\ & \min(l_0^2/(2400 h),\ l_0/120) \text{ (joist)},\ l_0/100 \text{ (rafter)} \end{aligned}",
            r"e_{lim} = l_c/200 \text{ (column) or } l_c/150 \text{ (beam)}",
            r"\begin{aligned} & \rho \le 10\,\% \text{ (tension)},\ 15\,\% \text{ (bending)},\ 20\,\% \text{ (compression)}; \\ & r_d \le 5\,\%,\ \text{piles } 10\,\% \end{aligned}",
        ],
    },
    "mechanical/J-6304": {
        "group": "timber-members",
        "slug": "j-6304-pitched-curved-glulam-deflection",
        "featured_case": "J-6304-V1",
        "guidance": (
            "The deep middle makes this beam stiffer than its ends suggest, but a steep soffit takes much "
            "of that away. The equivalent depth lies near the mean of both depths for common slopes."
        ),
        "formulas_latex": [
            r"h_{eq} = (h_a + h_b)(0.5 + 0.735 \tan\theta_T) - 1.41\, h_b \tan\theta_B",
            r"\omega_c = \frac{5 q_k l^4}{32 E b h_{eq}^3} \le \frac{l}{n_l}",
        ],
    },
    "mechanical/J-6505": {
        "group": "timber-systems-en",
        "slug": "j-6505-spaced-column-packs-gussets",
        "featured_case": "J-6505-V1",
        "guidance": (
            "Slip in the joints matters most: glued packs can double the buckling load of nailed ones. "
            "Closer packs cut the slenderness of a shaft, which counts several times in the total."
        ),
        "formulas_latex": [
            r"\lambda_{ef} = \sqrt{\lambda^2 + \eta \frac{n}{2} \lambda_1^2}",
            r"\lambda = l \sqrt{A_{tot}/I_{tot}}, \quad \lambda_1 = \sqrt{12}\, l_1/h \ge 30",
            r"F_R = k_c f_{c,0,d} A_{tot}",
            r"V_d = \frac{F_{c,d}\, \lambda_{ef}}{3600\, k_c}, \quad 30 \le \lambda_{ef} \le 60",
            r"T_d = \frac{V_d l_1}{a_1}, \quad a_1 = a + h",
        ],
    },
    "mechanical/J-6506": {
        "group": "timber-systems-en",
        "slug": "j-6506-timber-lattice-column",
        "featured_case": "J-6506-V1",
        "guidance": (
            "With well made glued nodes the column is almost as good as a solid one. Nailed nodes need "
            "many stiff nails, or the lattice gives way long before the flanges are used up."
        ),
        "formulas_latex": [
            r"\lambda_{ef} = \max(\lambda_{tot} \sqrt{1 + \mu},\ 1.05 \lambda_{tot}), \quad \lambda_{tot} = 2 l/h",
            r"\text{glued: } \mu = c \frac{e^2 A_f}{I_f} \left(\frac{h}{l}\right)^2, \; c = 4 \text{ (V) or } 1 \text{ (N)}",
            r"\text{nailed: } \mu = c \frac{h E_{mean} A_f}{l^2 n K_u \sin 2\theta}, \; c = 25 \text{ (V) or } 50 \text{ (N)}",
            r"F_R = k_c f_{c,0,d} \, 2 A_f",
            r"V_d = \frac{F_{c,d}\, \lambda_{ef}}{3600\, k_c}, \quad 30 \le \lambda_{ef} \le 60",
        ],
    },
    "mechanical/J-7214": {
        "group": "timber-joints-en",
        "slug": "j-7214-alternating-joint-force",
        "featured_case": "J-7214-V1",
        "guidance": (
            "Snow on one half of an arch or truss is the usual case where a web member changes from "
            "tension to compression. Equal forces both ways raise the design force by one half."
        ),
        "formulas_latex": [
            r"F_t = F_{t,Ed} + 0.5 F_{c,Ed}",
            r"F_c = F_{c,Ed} + 0.5 F_{t,Ed}",
            r"u = \max(F_t/F_{t,Rd},\ F_c/F_{c,Rd})",
        ],
    },
    "mechanical/J-7303": {
        "group": "timber-joints-en",
        "slug": "j-7303-toothed-plate-connector",
        "featured_case": "J-7303-V1",
        "guidance": (
            "A toothed plate stiffens a bolted joint and often doubles its strength, for the price of "
            "pressing it in. Thin members limit it: the outer one should be three times as thick as the "
            "teeth are deep."
        ),
        "formulas_latex": [
            r"F_{v,Rk} = c\, k_1 k_2 k_3 d_c^{1.5}, \; c = 18 \text{ (C1 to C9) or } 25 \text{ (C10, C11)}",
            r"k_1 = \min\left(1, \frac{t_1}{3 h_e}, \frac{t_2}{5 h_e}\right)",
            r"k_2 = \min\left(1, \frac{a_{3,t}}{1.5 d_c}\right) \text{ or } \min\left(1, \frac{a_{3,t}}{2 d_c}\right) \text{ for C10, C11}",
            r"a_{min} = \max(1.1 d_c,\ 7 d,\ 80\text{ mm}), \; 1.5 d_c \text{ for C10, C11}",
            r"k_3 = \min\left(1.5, \frac{\rho_k}{350}\right)",
            r"F_{Rd} = \frac{k_{mod}\, n (F_{v,Rk} + F_{b,Rk})}{\gamma_M}",
        ],
    },
    "mechanical/J-8402": {
        "group": "timber-bridges",
        "slug": "j-8402-timber-concrete-notch",
        "featured_case": "J-8402-V1",
        "guidance": (
            "Shear of the timber in front of the first notch, at the end of the span, usually decides. A "
            "notch of 20 to 30 mm is enough for most floors, since the timber ahead gives out before the "
            "contact face."
        ),
        "formulas_latex": [
            r"\sigma_c = \frac{F_{v,Ed}}{b\, t_n} \le \min(f_{c,0,d},\ f_{cd})",
            r"\tau_t = \frac{F_{v,Ed}}{b\, l_s} \le f_{v,d}",
            r"\tau_c = \frac{F_{v,Ed}}{b\, l_n} \le f_{cvd}",
            r"F_{t,Ed} = 0.1 F_{v,Ed}",
        ],
    },
    "mechanical/J-8403": {
        "group": "timber-bridges",
        "slug": "j-8403-laminated-deck-wheel-load",
        "featured_case": "J-8403-V1",
        "guidance": (
            "The strip is the quick way for short decks. A plate or grid analysis gives lower stresses "
            "for wide decks, since stressed and glued laminations pass more load sideways than the strip "
            "admits."
        ),
        "formulas_latex": [
            r"b_m = b_w + 2 t_p + h \tan\beta_{90}",
            r"l_m = l_w + 2 t_p + h",
            r"\begin{aligned} b_{ef} = {} & b_m + a, \; a = 0.1\text{ m (nailed)}, \\ & 0.3\text{ m (stressed, glued)},\ 0.5\text{ m (cross-laminated)} \end{aligned}",
            r"p = \frac{Q}{b_m l_m}, \quad M = \frac{Q (2 l - l_m)}{8}, \quad \sigma_m = \frac{6 M}{b_{ef} h^2}",
        ],
    },
    "mechanical/J-8404": {
        "group": "timber-bridges",
        "slug": "j-8404-stress-laminated-deck",
        "featured_case": "J-8404-V1",
        "guidance": (
            "Friction between planed dry laminations is low, so the prestress must do the work. Losses "
            "over the years are large: plan for tightening the bars and keep water out of the deck."
        ),
        "formulas_latex": [
            r"F_{v,Ed} \le F_{v,Rd} = \mu_d \sigma_{p,min} h",
            r"\sigma_{req} = \max\left(\frac{F_{v,Ed}}{\mu_d h},\ 0.35\text{ MPa}\right)",
            r"l_1 = \min(2 d,\ 30 t,\ 1.2\text{ m})",
            r"k_b = \frac{n_b - 1}{n_b}",
        ],
    },
    "mechanical/J-8405": {
        "group": "timber-bridges",
        "slug": "j-8405-timber-bridge-fatigue",
        "featured_case": "J-8405-V1",
        "guidance": (
            "Timber members rarely fail by fatigue, joints do. Nails and stressed shear planes reach "
            "their limit first, so on road bridges use tight dowels and keep the range of their force "
            "low."
        ),
        "formulas_latex": [
            r"\kappa = \frac{|\sigma_{max} - \sigma_{min}|}{f_k/\gamma_{M,fat}}",
            r"N_{obs} = 365\, n_{ADT}\, \alpha",
            r"k_{fat} = 1 - \frac{1 - R}{a (b - R)} \log_{10}(\beta N_{obs} t_L) \ge 0, \quad R = \frac{\sigma_{min}}{\sigma_{max}}",
            r"\sigma_{max} \le f_{fat,d} = k_{fat} \frac{f_k}{\gamma_{M,fat}}",
        ],
    },
    "mechanical/J-8406": {
        "group": "timber-bridges",
        "slug": "j-8406-timber-footbridge-vibration",
        "featured_case": "J-8406-V1",
        "guidance": (
            "Light timber bridges of 15 to 30 m often lie between 2 and 4 Hz, where walkers and runners "
            "meet them. Mass from an asphalt layer helps twice: it lowers the acceleration and adds "
            "damping."
        ),
        "formulas_latex": [
            r"a_{v1} = \frac{200}{M\zeta} \text{ up to 2.5 Hz}, \; \frac{100}{M\zeta} \text{ up to 5 Hz}, \quad M = m l",
            r"a_v = 0.23\, a_{v1}\, n\, k_v",
            r"a_{vr} = \frac{600}{M\zeta} \text{ from 2.5 to 3.5 Hz}",
            r"a_{h1} = \frac{50}{M\zeta} \text{ from 0.5 to 2.5 Hz}, \quad a_h = 0.18\, a_{h1}\, n\, k_h",
            r"n = 13 \text{ (group) or } 0.6\, b\, l \text{ (stream)}",
        ],
    },
    "mechanical/J-9009": {
        "group": "timber-fire",
        "slug": "j-9009-parametric-fire-charring",
        "featured_case": "J-9009-V1",
        "guidance": (
            "The total char is twice the heating rate times the heating time, however long the fire "
            "smoulders. Small windows make a slow but long fire, and that often chars deeper than a "
            "fierce short one."
        ),
        "formulas_latex": [
            r"\Gamma = \frac{(O/b_t)^2}{(0.04/1160)^2}",
            r"\beta_{par} = 1.5 \beta_n \frac{0.2\sqrt{\Gamma} - 0.04}{0.16\sqrt{\Gamma} + 0.08}",
            r"t_0 = 0.009 \frac{q_{t,d}}{O}",
            r"\begin{aligned} d_{char} = {} & \beta_{par} t; \quad \beta_{par}\left(1.5 t - \frac{t^2}{4 t_0} - \frac{t_0}{4}\right) \text{ after } t_0; \\ & 2 \beta_{par} t_0 \text{ after } 3 t_0 \end{aligned}",
            r"k_{mod,fi} = 1 - \frac{p}{200 A_r} \text{ up to } 3 t_0, \; 1 - 3.2 \frac{d_{char}}{b} \text{ at } 5 t_0",
        ],
    },
    "mechanical/J-9010": {
        "group": "timber-fire",
        "slug": "j-9010-insulated-timber-frame-fire",
        "featured_case": "J-9010-V1",
        "guidance": (
            "Rock wool guards the sides of the studs, so only the narrow face chars. Once the lining "
            "falls the rate more than doubles, so the life of the lining and the length of its screws "
            "decide the result."
        ),
        "formulas_latex": [
            r"\beta_1 = k_s k_2 \cdot 1.5 \beta_0, \quad \beta_2 = k_s k_3 \cdot 1.5 \beta_0",
            r"k_2 = 1.05 - 0.0073 h_p \text{ (no joint) or } 0.86 - 0.0037 h_p, \quad k_3 = 0.036 t_f + 1",
            r"t_f = h_p/\beta_p - 4 \text{ (wood) or } 2.8 h_p - 14 \text{ (gypsum A)}",
            r"t_f = t_{ch} + \frac{l_f - 10 - h_p}{k_s k_2 \cdot 1.5\, k_j \beta_0} \text{ (gypsum F)}",
            r"k_{mod,fi} = a_0 - a_1 \frac{d_{char,n}}{h}",
        ],
    },
    "mechanical/J-9011": {
        "group": "timber-fire",
        "slug": "j-9011-separating-timber-assembly-fire",
        "featured_case": "J-9011-V1",
        "guidance": (
            "The board on the cool side counts most when thick rock wool lies in front of it. An unbacked "
            "open joint there can cost half of the time, so set the joints on studs or fill them."
        ),
        "formulas_latex": [
            r"t_{ins} = t_1 k_{j1} + t_c + t_2 k_{j2}",
            r"\begin{aligned} t_i = {} & c\, h_i k_{pi}, \; c = 0.95 \text{ (plywood)},\ 1.1 \text{ (particleboard)}, \\ & 0.5 \text{ (panelling)},\ 1.4 \text{ (gypsum)} \end{aligned}",
            r"t_c = 5\text{ min (void)},\ 0.2 h_c k_{dens} \text{ (rock) or } 0.1 h_c k_{dens} \text{ (glass), times } k_{pos}",
            r"k_{p1} = \min(0.02 h_1 + 0.54,\ 1) \text{ before insulation}, \; 0.8 \text{ before a void}",
        ],
    },
    "mechanical/J-9106": {
        "group": "timber-systems-en",
        "slug": "j-9106-seismic-timber-joint-details",
        "featured_case": "J-9106-V1",
        "guidance": (
            "Thin nails and dowels bend and soak up energy; thick bolts split the wood first. Many thin "
            "fasteners are therefore better than a few thick ones, and carpentry joints must stay closed "
            "when the force turns."
        ),
        "formulas_latex": [
            r"d < 16\text{ mm, unless with connectors}",
            r"u_v = \frac{1.3 \tau_d}{f_{v,d}} \le 1",
            r"h/b < 4 \text{ without blocking}",
            r"s_r = \max(0.75 s,\ s_{min}) \text{ if } \alpha S \ge 0.2",
        ],
    },
    "mechanical/J-9205": {
        "group": "timber-members",
        "slug": "j-9205-glulam-camber",
        "featured_case": "J-9205-V1",
        "guidance": (
            "Half as much again as the first deflection covers the creep under dead load, so the beam "
            "ends up about level. Flat roofs need more slope than that to drain."
        ),
        "formulas_latex": [
            r"f_0 = l/200 \text{ (truss)}",
            r"f_0 = 1.5 w_d \text{ (beam)}, \quad w_d = \frac{5 g_k l^4}{32 E b h^3}",
            r"R = \frac{l^2}{8 f_0} + \frac{f_0}{2}",
        ],
    },
    "mechanical/J-5008": {
        "group": "timber-material",
        "slug": "j-5008-timber-strength-from-tests",
        "featured_case": "J-5008-V1",
        "guidance": (
            "Test pieces from several days of production, not from one stack. Twenty pieces are a good "
            "start: with ten the factor k costs much strength, while beyond fifty it hardly falls."
        ),
        "formulas_latex": [
            r"f_k = m - k S",
            r"k:\ P\left(T_{n-1;\,1.645\sqrt{n}} \le k \sqrt{n}\right) = 0.75",
        ],
    },
    "mechanical/J-5009": {
        "group": "timber-material",
        "slug": "j-5009-glulam-grade-from-tests",
        "featured_case": "J-5009-V1",
        "guidance": (
            "The way from the boards is much cheaper than breaking beams and fits daily quality control. "
            "Use whole beams to approve a new species or a new layup."
        ),
        "formulas_latex": [
            r"\text{beams: } f_{mk} = k_h (m - k S), \quad k_h = \left(\frac{300}{h}\right)^{1/9}",
            r"\text{boards: } f_{mk} = 7.5 + 1.25 f_{tlk}, \quad E_m = 1.05 E_l",
            r"\text{boards: } f_{mjk} \ge 1.2 f_{mk}",
        ],
    },
    "mechanical/J-7106": {
        "group": "timber-joints",
        "slug": "j-7106-truss-plate-test-strength",
        "featured_case": "J-7106-V1",
        "guidance": (
            "The design strengths go into the checks of the truss joints. Keep the test report with them: "
            "the values only hold for this plate, this steel and lumber of about the density that was "
            "tested."
        ),
        "formulas_latex": [
            r"n_{r0} = \frac{n_1 n_2}{n_1 \sin^2\alpha + n_2 \cos^2\alpha}, \quad n_{r90} = \frac{n'_1 n'_2}{n'_1 \sin^2\alpha + n'_2 \cos^2\alpha}",
            r"n_1, n_2, \ldots = \frac{\text{mean of the three lowest results}}{k}",
            r"n_r = n_{r0} + (n_{r90} - n_{r0}) \frac{\beta}{90^\circ}; \quad t_r = \frac{\text{mean of the two lowest}}{1.75}",
        ],
    },
    "mechanical/J-7601": {
        "group": "timber-joints",
        "slug": "j-7601-dovetail-straight-tenon",
        "featured_case": "J-7601-V1",
        "guidance": (
            "The flanks of a dovetail give way long before the neck breaks, so a wider flare helps more "
            "than a wider neck. Common dovetails open by about a tenth of their length on each side."
        ),
        "formulas_latex": [
            r"\frac{1.5 V}{b_1 h} \left(\frac{H}{h}\right)^2 \le f_v, \quad \frac{3 V l}{b_1 h^2} \le f_m, \quad \frac{V}{b_m l} \le f_{c90}",
            r"T_c = 2 f_{c\alpha} h l \tan\theta, \quad T_v = 2 f_v h l, \quad T_n = f_t b_1 h",
            r"\tan\theta = \frac{b_2 - b_1}{2 l}, \quad \alpha = 90^\circ - \theta",
        ],
    },
    "mechanical/J-7602": {
        "group": "timber-joints",
        "slug": "j-7602-glued-finger-scarf-joint",
        "featured_case": "J-7602-V1",
        "guidance": (
            "With usual fingers the glue is strong enough and the tips decide: thin tips matter more than "
            "long fingers. A scarf of 1 in 10 or flatter comes close to the strength of the board."
        ),
        "formulas_latex": [
            r"\text{finger: } \sigma_t = \frac{N}{b t (1 - b_t/p)}, \quad \tau_g = \frac{N p}{2 b t l_j}",
            r"\text{scarf: } \tau_g = \frac{N}{b t} \frac{n}{1 + n^2}, \quad \sigma_{90} = \frac{N}{b t} \frac{1}{1 + n^2}, \quad \frac{\tau_g}{f_g} + \frac{\sigma_{90}}{f_{t90}} \le 1",
            r"\text{lap: } \tau_g = \frac{N}{m b l}",
        ],
    },
    "mechanical/J-8502": {
        "group": "timber-systems",
        "slug": "j-8502-timber-stair-tread-stringer",
        "featured_case": "J-8502-V1",
        "guidance": (
            "The single load on one tread mostly decides its thickness, not the spread load. For cut "
            "stringers measure the depth from the inner corner of a cut to the lower edge."
        ),
        "formulas_latex": [
            r"\text{tread: } M = \max\left(\frac{(g + q) g_s B^2}{8},\ \frac{g g_s B^2}{8} + \frac{Q B}{4}\right)",
            r"\text{stringer: } L = n g_s, \quad w = \frac{(g + q) B}{2}, \quad M = \frac{w L^2}{8}, \quad V = \frac{w L \cos\alpha}{2}",
            r"w_s = \frac{5 w L^4}{384 \gamma E I \cos\alpha}",
        ],
    },
    "mechanical/J-9305": {
        "group": "timber-heritage",
        "slug": "j-9305-rotted-timber-post-repair",
        "featured_case": "J-9305-V1",
        "guidance": (
            "First find out why the post got wet and stop that. Keep as much old wood as the check "
            "allows: patch a rotted surface, splice a new foot, and replace the post only when both fail."
        ),
        "formulas_latex": [
            r"A_n = \frac{\pi}{4} \left((D - 2 d_s)^2 - d_i^2\right)",
            r"i = \frac{\sqrt{(D - 2 d_s)^2 + d_i^2}}{4}, \quad \lambda = \frac{l_0}{i}",
            r"N \le \varphi f_c A_n, \quad h_r \le \frac{H}{4}, \quad \frac{D - 2 d_s - d_i}{2} \ge 50\ \text{mm}, \quad d_c \le \frac{D}{3}",
        ],
    },
    "mechanical/J-9306": {
        "group": "timber-heritage",
        "slug": "j-9306-timber-beam-steel-channel",
        "featured_case": "J-9306-V1",
        "guidance": (
            "A channel that lies flat is not stiff, so it takes little of the load that is already there. "
            "Prop the beam and lift it a little before you tighten the bolts, then the steel works from "
            "the start."
        ),
        "formulas_latex": [
            r"\eta_s = \frac{E_s I_s}{E_s I_s + E_w I_w}, \quad I_w = \frac{b h^3}{12}",
            r"M_s = \eta_s M_2, \quad M_w = M_1 + (1 - \eta_s) M_2",
            r"F_b = \frac{M_s}{a}, \quad w = \frac{5 M_k L^2}{48 (E_s I_s + E_w I_w)}",
        ],
    },
    "mechanical/J-9401": {
        "group": "timber-systems",
        "slug": "j-9401-timber-pile-strength-spacing",
        "featured_case": "J-9401-V1",
        "guidance": (
            "Measure the spacing with the diameter at the head. If driving governs, use a lighter hammer "
            "with more blows or an iron shoe, not a thinner cushion."
        ),
        "formulas_latex": [
            r"\sigma_c = \frac{P}{A} \le f_{ac}, \quad A \text{ at the tip or at the head}",
            r"\frac{P_d}{A} \le 2 f_{cp}",
            r"s \ge 2.5 D \text{ on a hard layer}, \quad 3 D \text{ by friction}, \quad D \text{ around the section}",
        ],
    },
    "mechanical/J-9402": {
        "group": "timber-systems",
        "slug": "j-9402-wood-pole-overhead-line",
        "featured_case": "J-9402-V1",
        "guidance": (
            "The wires at the top give most of the moment, so shorter spans help more than a thicker top. "
            "Poles rot at the ground first: check old poles with the diameter that is left there."
        ),
        "formulas_latex": [
            r"M_p = \frac{P H^2 (D_G + 2 D_T)}{9}, \quad M_c = \sum n_i P_c L_i \frac{S_1 + S_2}{2}",
            r"F_G = \frac{\pi D_G^3}{32} \frac{R}{M_p + M_c} \ge F_s",
            r"W_n = \frac{F_s M}{H - 0.6\ \text{m}}",
        ],
    },
    "mechanical/J-9403": {
        "group": "timber-systems",
        "slug": "j-9403-nailed-timber-line-post",
        "featured_case": "J-9403-V1",
        "guidance": (
            "Keep the splices of the flanges out of the lower third, where the moment is largest. Set the "
            "foot on a concrete pillar above the ground, for small boards rot faster than a round pole."
        ),
        "formulas_latex": [
            r"M = F h_F + \frac{w H^2}{2} \le f_b Z",
            r"I = \frac{b_f h^3 - (b_f - t_w) h_w^3}{12}, \quad h = h_w + 2 t_f, \quad Z = \frac{2 I}{h}",
            r"s_n = \frac{n P_n I}{V S_f}, \quad S_f = b_f t_f \frac{h_w + t_f}{2}; \quad \frac{\sigma_c}{f_{ac}} + \frac{\sigma_b}{f_b} \le 1",
        ],
    },
    "mechanical/J-9404": {
        "group": "timber-systems",
        "slug": "j-9404-wood-pole-stay",
        "featured_case": "J-9404-V1",
        "guidance": (
            "A steep stay puts far more load on the pole and on itself. Set the anchor at least half as "
            "far from the pole as the stay is high, better the same distance."
        ),
        "formulas_latex": [
            r"F_h = \frac{M}{h_s}, \quad T = \frac{F_h}{\cos\beta}, \quad N = F_h \tan\beta + G, \quad \tan\beta = \frac{h_s}{a}",
            r"N_{cr} = \frac{4.16 d_e^4}{L_e^2}\ (\text{kgf, cm, m}), \quad L_e = L_f - L_g + 0.3\ \text{m}",
            r"d_e = D_t + \frac{L_f - L_g + 0.9}{0.9 (L_f - 1.8)} (D_b - D_t), \quad d_e \le \text{diameter at the ground}",
        ],
    },
    "mechanical/J-9405": {
        "group": "timber-systems",
        "slug": "j-9405-timber-prop-shoring",
        "featured_case": "J-9405-V1",
        "guidance": (
            "The bearing at the head often decides for thick, short props: a hardwood or steel pad helps "
            "there. For long props a level bracing at half the height gives up to four times the load."
        ),
        "formulas_latex": [
            r"N = q s_x s_y \le \varphi f_c A",
            r"\lambda = \frac{4 l_0}{d} \text{ (round)}, \quad \frac{\sqrt{12}\, l_0}{d} \text{ (rectangle)}, \quad \lambda \le 150",
            r"\frac{N}{A} \le f_{c90}, \quad \frac{N}{A_s} \le p_a",
        ],
    },
    "mechanical/J-9406": {
        "group": "timber-systems",
        "slug": "j-9406-timber-post-plank-wall",
        "featured_case": "J-9406-V1",
        "guidance": (
            "Lay gravel and a drain behind the planks, for standing water easily doubles the load. The "
            "post grows with the cube of the height, so two low walls with a step between them are "
            "cheaper than one high wall."
        ),
        "formulas_latex": [
            r"p_b = \gamma_F K (\gamma H + q), \quad V_p = \gamma_F K s \left(\frac{\gamma H^2}{2} + q H\right)",
            r"M_p = \gamma_F K s \left(\frac{\gamma H^3}{6} + \frac{q H^2}{2}\right) + V_p f",
            r"\text{plank: } \sigma_b = \frac{6 p_b s^2}{8 t^2}, \quad \tau_b = \frac{1.5 p_b s}{2 t}",
        ],
    },
    "mechanical/J-7508": {
        "group": "timber-joints-nds",
        "slug": "j-7508-us-truss-plate-joint",
        "featured_case": "J-7508-V1",
        "guidance": (
            "Size the plate for its teeth first and then check its steel at tension joints and heels. "
            "Moving the plate a little can matter as much as a larger one, because wood outside the plate "
            "does not count at the joint."
        ),
        "formulas_latex": [
            r"A_p = \max\left(\frac{P_d}{2 V_a},\ \frac{375\ \text{lb}}{2 V_p C_M}\right)",
            r"V_a = V_p C_D C_M H_R, \quad 0.65 \le H_R = 0.85 - 0.05(12\tan\theta - 2) \le 0.85",
            r"w_p = \frac{P}{2 t_1 R_t \cdot 0.6 F_y}, \quad L_s = \frac{V_s}{2 t_1 R_s \cdot 0.4 F_y}",
            r"t_1 = \frac{t_{min} - c}{0.95}, \quad h_n = \frac{P}{b F}",
        ],
    },
    "mechanical/J-8112": {
        "group": "timber-systems-us",
        "slug": "j-8112-us-truss-chord-moment",
        "featured_case": "J-8112-V1",
        "guidance": (
            "Check both places: at the panel point the wood is also weakened by the plate, and between "
            "the points the chord can buckle. If the first panel governs, move the first web toward the "
            "heel, since the moment grows with the square of the length."
        ),
        "formulas_latex": [
            r"M = \frac{w (Q L)^2}{8}",
            r"Q_m = 0.58 (\cot\theta)^{0.23} \text{ or } 0.53 (\cot\theta)^{0.36}, \quad Q_m \ge 0.74",
            r"L = \max\left(0.9 L_i,\ \frac{L_i + L_a}{2},\ 0.9 L_a\right)",
            r"L_e = \frac{Q_m L_m}{\cos\theta_h}",
        ],
    },
}
