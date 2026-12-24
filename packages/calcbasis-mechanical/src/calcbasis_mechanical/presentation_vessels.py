"""Website presentation of the pressure vessel and heat exchanger calculations (V-1xxx to V-9xxx).

Merged into CATALOG_PRESENTATION by presentation.py; same fields as the entries there.
"""

VESSEL_GROUPS = {
    "vessel-basics": {
        "name": "Vessel design data, geometry and testing",
        "name_zh": "容器设计基础、几何与试验",
        "description": "The pressure each component sees with the liquid head, the volume and surface of heads, "
        "the liquid volume of a partly filled vessel or sphere, the mass of shells and heads, the chain from "
        "required to nominal thickness, the hydrostatic and pneumatic test pressures by ASME VIII, the European rules and GB/T 150 "
        "and the pressure rating of a component.",
    },
    "vessel-shells": {
        "name": "Pressure vessel shells and heads",
        "name_zh": "压力容器壳体与封头",
        "description": "Thickness of cylindrical, spherical and conical shells and of formed heads under "
        "internal pressure by the pressure vessel codes, the pressure an existing thickness allows, and the "
        "membrane theory behind the formulas.",
    },
    "vessel-flat-covers": {
        "name": "Flat heads, covers and plates",
        "name_zh": "平盖与平板",
        "description": "Thickness of welded and bolted flat heads and covers by the pressure vessel codes, and "
        "the plate theory for circular plates under pressure or a central force.",
    },
    "vessel-external-pressure": {
        "name": "External pressure and stiffening rings",
        "name_zh": "外压与加强圈",
        "description": "Vessels under vacuum or external pressure: the vacuum design condition, the unsupported "
        "length, elastic buckling of cylinders, spheres and formed heads by ASME VIII, the allowable axial "
        "compressive stress and the section properties of stiffening rings acting with the shell.",
    },
    "vessel-openings": {
        "name": "Openings and nozzles",
        "name_zh": "开孔与接管",
        "description": "Openings in pressure vessels and the nozzles attached to them: the minimum thickness of "
        "nozzle necks by the pressure vessel codes.",
    },
    "vessel-flanges": {
        "name": "Vessel flanges",
        "name_zh": "容器法兰",
        "description": "Bolted flange connections of pressure vessels: gasket and bolt loads, flange moments, "
        "flange stresses and rigidity by the pressure vessel codes.",
    },
    "vessel-supports": {
        "name": "Vessel supports, wind and seismic loads",
        "name_zh": "容器支座、风载与地震",
        "description": "Loads and moments from the supports of horizontal vessels on saddles; for vertical "
        "vessels and columns the natural period, the wind force and moment by sections, the skirt shell and the "
        "anchor bolts.",
    },
    "vessel-stress": {
        "name": "Stress analysis of vessels",
        "name_zh": "容器应力分析",
        "description": "Equivalent stress by von Mises and Tresca and the principal stresses at a point, as used "
        "by the design-by-analysis rules of the pressure vessel codes.",
    },
    "exchanger-mechanical": {
        "name": "Heat exchanger mechanical design",
        "name_zh": "换热器机械设计",
        "description": "Mechanical side of tubular exchangers: tube count and bundle diameter, tube "
        "characteristics, the natural frequency of tube spans, the force between shell and tubes from differential "
        "thermal expansion and the surface geometry of finned tubes.",
    },
    "exchanger-thermal": {
        "name": "Heat exchanger thermal basics",
        "name_zh": "换热器传热基础",
        "description": "The heat balance of the two streams, the log mean temperature difference and its "
        "correction factor for multi-pass exchangers, the effectiveness-NTU method, the overall heat transfer "
        "coefficient from films, fouling and tube wall, the tube wall temperature, the fouling allowance as excess "
        "area, a first estimate of area and number of tubes, the velocity, film coefficient and pressure drop in "
        "the tubes, the shell side by Kern's method, crossflow over tube banks, film condensation, fin efficiency "
        "and the time to heat or cool a batch.",
    },
}

VESSEL_SYMBOLS = {
    "Δh": r"\Delta h",
    "[σ]": r"[\sigma]",
    "[σ]^t": r"[\sigma]^t",
    "[σ]/[σ]^t": r"[\sigma]/[\sigma]^t",
    "σ_T/σ_lim": r"\sigma_T/\sigma_{lim}",
    "ΔT_lm": r"\Delta T_{lm}",
    "ΔT_am": r"\Delta T_{am}",
    "ΔT_1": r"\Delta T_1",
    "ΔT_2": r"\Delta T_2",
    "T_h1": r"T_{h1}",
    "T_h2": r"T_{h2}",
    "T_c1": r"T_{c1}",
    "T_c2": r"T_{c2}",
    "ε_∞": r"\varepsilon_{\infty}",
    "UA": r"UA",
    "f_a/f_t": r"f_a/f_t",
    "ΔT_x": r"\Delta T_x",
    "L/d_o": r"L/d_o",
    "A_f/A": r"A_f/A",
    "h'_fg": r"h'_{fg}",
    "N_p,t": r"N_{p,t}",
    "T_m,out1": r"T_{m,out1}",
    "T_m,out2": r"T_{m,out2}",
    "Re_f": r"Re_f",
    "τ_max": r"\tau_{max}",
    "τ_xy": r"\tau_{xy}",
    "τ_yz": r"\tau_{yz}",
    "τ_zx": r"\tau_{zx}",
    "ε_m": r"\varepsilon_m",
    "ΔP_t": r"\Delta P_t",
    "ΔP_f": r"\Delta P_f",
    "ΔP_r": r"\Delta P_r",
    "ΔP_n": r"\Delta P_n",
    "ΔP_s": r"\Delta P_s",
    "μ_w": r"\mu_w",
    "h_io": r"h_{io}",
    "Nu_ST": r"Nu_{ST}",
    "Re_max": r"Re_{max}",
    "V_max": r"V_{max}",
    "Pr_w": r"Pr_w",
    "ȳ": r"\bar{y}",
    "I_c/I_r": r"I_c/I_r",
    "A/A_i": r"A/A_i",
    "H/D": r"H/D",
    "Δ": r"\Delta",
    "ΔP": r"\Delta P",
    "ΔT_w": r"\Delta T_w",
    "ΔT_min": r"\Delta T_{min}",
    "ℱ": r"\mathcal{F}",
    "P_t/d_o": r"P_t/d_o",
    "N_max": r"N_{max}",
    "σ_t/(S_t·E)": r"\sigma_t/(S_t E)",
    "σ_c/S_c": r"\sigma_c/S_c",
    "σ_b/S_b": r"\sigma_b/S_b",
    "d_o/d_i": r"d_o/d_i",
    "m'": r"m'",
    "λ²": r"\lambda^2",
    "σ_x2": r"\sigma_{x2}",
    "σ_θ2": r"\sigma_{\theta 2}",
    "K_x": r"K_x",
    "K_θ": r"K_\theta",
    "l_d": r"l_d",
    "σ_thin": r"\sigma_{thin}",
    "p_b,S": r"p_{b,S}",
    "p_b,T": r"p_{b,T}",
    "p_b,N": r"p_{b,N}",
    "p_y,T": r"p_{y,T}",
    "p_c,T": r"p_{c,T}",
    "p_long": r"p_{long}",
    "p_WT": r"p_{WT}",
    "p_vM": r"p_{vM}",
    "L/L_c": r"L/L_c",
    "σ_cr": r"\sigma_{cr}",
    "p_cr": r"p_{cr}",
    "ΔD": r"\Delta D",
    "ΔL": r"\Delta L",
    "ΔV/V": r"\Delta V/V",
    "σ_max/σ_0": r"\sigma_{max}/\sigma_0",
    "H/δ": r"H/\delta",
    "ΔT_sub": r"\Delta T_{sub}",
    "h_fg": r"h_{fg}",
    "σ_x/σ_cr": r"\sigma_x/\sigma_{cr}",
    "σ_cl": r"\sigma_{cl}",
    "F_cr": r"F_{cr}",
    "M_cr": r"M_{cr}",
    "σ_x": r"\sigma_x",
    "f_c/f_c,all": r"f_c/f_{c,all}",
    "f_c,all": r"f_{c,all}",
    "f_min": r"f_{min}",
    "t_b": r"t_b",
    "Q_max": r"Q_{max}",
    "Q_min": r"Q_{min}",
    "Q_M": r"Q_M",
    "M_leg": r"M_{leg}",
    "ΔT_e": r"\Delta T_e",
    "C_sf": r"C_{sf}",
    "Pr_l": r"Pr_l",
    "q_max": r"q_{max}",
    "q/q_max": r"q/q_{max}",
    "q_b": r"q_b",
    "φ_b": r"\phi_b",
    "ψ_b": r"\psi_b",
    "R'": r"R'",
    "L_s": r"L_s",
    "τ_all": r"\tau_{all}",
    "τ/τ_all": r"\tau/\tau_{all}",
    "V_b": r"V_b",
    "A_b": r"A_b",
    "z_G": r"z_G",
    "e_G": r"e_G",
    "M_e": r"M_e",
    "W·z_G": r"W z_G",
    "σ_b": r"\sigma_b",
    "σ_b/S": r"\sigma_b/S",
    "M_max": r"M_{max}",
    "R_1": r"R_1",
    "R_2": r"R_2",
    "M_1": r"M_1",
    "M_2": r"M_2",
    "M_s": r"M_s",
    "DAF": r"DAF",
    "Re_lo": r"Re_{lo}",
    "Re_e": r"Re_e",
    "h_L": r"h_L",
    "N_c": r"N_c",
    "d_h": r"d_h",
    "Δp_c": r"\Delta p_c",
    "Δp_p": r"\Delta p_p",
    "u_p": r"u_p",
    "D_p": r"D_p",
    "N_p": r"N_p",
    "σ_max/S": r"\sigma_{max}/S",
    "w_max": r"w_{max}",
    "σ_e": r"\sigma_e",
    "σ_a": r"\sigma_a",
    "a/b": r"a/b",
    "m_e": r"m_e",
    "m_f": r"m_f",
    "m_s": r"m_s",
    "m_t": r"m_t",
    "m_x": r"m_x",
    "V_t": r"V_t",
    "V_s": r"V_s",
    "ρ_s": r"\rho_s",
    "ρ_t": r"\rho_t",
    "ρ_w": r"\rho_w",
    "t_t": r"t_t",
    "F·h_l": r"F h_l",
    "S·h_nb": r"S h_{nb}",
    "X_tt": r"X_{tt}",
    "Re_l": r"Re_l",
    "ΔP_sat": r"\Delta P_{sat}",
    "μ_v": r"\mu_v",
    "V_f": r"V_f",
    "d_r": r"d_r",
    "h_f": r"h_f",
    "t_f": r"t_f",
    "p_f": r"p_f",
    "P_t": r"P_t",
    "P_l": r"P_l",
    "k_f": r"k_f",
    "h_o": r"h_o",
    "η_f": r"\eta_f",
    "A/A_o": r"A/A_o",
    "N_r": r"N_r",
    "K_f": r"K_f",
    "K_a": r"K_a",
    "m_c": r"m_c",
    "z_c": r"z_c",
    "m_w": r"m_w",
    "z_w": r"z_w",
    "m_o": r"m_o",
    "W_e": r"W_e",
    "W_o": r"W_o",
    "W_t": r"W_t",
    "z_e": r"z_e",
    "z_o": r"z_o",
    "z_t": r"z_t",
    "m_t/m_e": r"m_t/m_e",
    "A_b/L": r"A_b/L",
    "M_b": r"M_b",
    "A_h": r"A_h",
    "M_2/M_b": r"M_2/M_b",
    "f′": r"f'",
    "D_a": r"D_a",
    "D_T": r"D_T",
    "ṁ_c": r"\dot m_c",
    "D_c": r"D_c",
    "μ_c": r"\mu_c",
    "c_pc": r"c_{pc}",
    "k_c": r"k_c",
    "h_s": r"h_s",
    "F_c": r"F_c",
    "Re_c": r"Re_c",
    "Re_crit": r"Re_{crit}",
    "ρ_i": r"\rho_i",
    "s_c": r"s_c",
    "ρ_c": r"\rho_c",
    "A_p": r"A_p",
    "m_p": r"m_p",
    "L_l": r"L_l",
    "m_l": r"m_l",
    "m_i": r"m_i",
    "m_pl": r"m_{pl}",
    "m_la": r"m_{la}",
    "V_i": r"V_i",
    "t_1": r"t_1",
    "t_2": r"t_2",
    "ṁ_a": r"\dot m_a",
    "V̇_a": r"\dot V_a",
    "A_f": r"A_f",
    "ΔT_m": r"\Delta T_m",
    "a_p": r"a_p",
    "n_p": r"n_p",
    "N_e": r"N_e",
    "N_cp": r"N_{cp}",
    "A_i": r"A_i",
    "A_i/A − 1": r"A_i/A - 1",
    "T_b": r"T_b",
    "s_w": r"s_w",
    "s_r": r"s_r",
    "k_i": r"k_i",
    "k_g": r"k_g",
    "T_g": r"T_g",
    "Q_w": r"Q_w",
    "Q_r": r"Q_r",
    "Q_b": r"Q_b",
    "T_sw": r"T_{sw}",
    "T_sr": r"T_{sr}",
    "h_w": r"h_w",
    "h_r": r"h_r",
    "MAWP/P − 1": r"MAWP/P - 1",
    "t_a": r"t_a",
    "t_p": r"t_p",
    "Δτ": r"\Delta\tau",
    "t_r": r"t_r",
    "t_0": r"t_0",
    "CR_s": r"CR_s",
    "CR_l": r"CR_l",
    "t_a − t_r": r"t_a - t_r",
    "S_c": r"S_c",
    "σ_t": r"\sigma_t",
    "σ_c": r"\sigma_c",
    "σ_t/(S·E)": r"\sigma_t/(S E)",
    "|σ_c|/S_c": r"|\sigma_c|/S_c",
    "σ_P": r"\sigma_P",
    "σ_W": r"\sigma_W",
    "σ_M": r"\sigma_M",
    "V_c": r"V_c",
    "V_c/V": r"V_c/V",
    "f_s": r"f_s",
    "t_2/t_1": r"t_2/t_1",
    "P_set": r"P_{set}",
    "P_max": r"P_{max}",
    "ΔP_acc": r"\Delta P_{acc}",
    "P_s1": r"P_{s1}",
    "P_s2": r"P_{s2}",
    "P_max/P_set − 1": r"P_{max}/P_{set} - 1",
    "a_l": r"a_l",
    "a_t": r"a_t",
    "a_v": r"a_v",
    "F_l": r"F_l",
    "F_t": r"F_t",
    "R_max": r"R_{max}",
    "R_min": r"R_{min}",
    "E_max": r"E_{max}",
    "E_min": r"E_{min}",
    "M_r/M_o": r"M_r/M_o",
    "n_r": r"n_r",
    "Δσ_ref": r"\Delta\sigma_{ref}",
    "N_ref": r"N_{ref}",
    "Δσ_max": r"\Delta\sigma_{max}",
    "Δσ_eq": r"\Delta\sigma_{eq}",
    "ΔQ": r"\Delta Q",
    "S_Q": r"S_Q",
    "ΔQ/S_Q": r"\Delta Q/S_Q",
    "σ_m + σ_b": r"\sigma_m + \sigma_b",
    "σ_m − σ_b": r"\sigma_m - \sigma_b",
    "σ_F1": r"\sigma_{F1}",
    "σ_F2": r"\sigma_{F2}",
    "CR_e": r"CR_e",
    "c_min": r"c_{min}",
    "c_i": r"c_i",
    "c_e": r"c_e",
    "μ_JT": r"\mu_{JT}",
    "T_2s": r"T_{2s}",
    "T_2h": r"T_{2h}",
    "ΔT_s": r"\Delta T_s",
    "ΔT_h": r"\Delta T_h",
    "α_i": r"\alpha_i",
    "α_o": r"\alpha_o",
    "σ_i": r"\sigma_i",
    "σ_o": r"\sigma_o",
    "Δ_f": r"\Delta_f",
    "4·e/D": r"4e/D",
    "M_x": r"M_x",
    "M_y": r"M_y",
    "ν_c": r"\nu_c",
    "ν_b": r"\nu_b",
    "α_c": r"\alpha_c",
    "α_b": r"\alpha_b",
    "|σ_c|/S_y": r"|\sigma_c|/S_y",
    "σ_c0": r"\sigma_{c0}",
    "Δε": r"\Delta\varepsilon",
    "t_nom": r"t_{nom}",
    "t_nom,min": r"t_{nom,min}",
    "t_min": r"t_{min}",
    "t_min/(t_r + c)": r"t_{min}/(t_r + c)",
    "t_r + c": r"t_r + c",
    "Δt": r"\Delta t",
    "Δt_lim": r"\Delta t_{lim}",
    "L_0": r"L_0",
    "D_e": r"D_e",
    "L_o": r"L_o",
    "C_f": r"C_f",
    "C_s": r"C_s",
    "M_t": r"M_t",
    "M_l": r"M_l",
    "ΔR": r"\Delta R",
    "F_wt": r"F_{wt}",
    "F_wl": r"F_{wl}",
    "F_e": r"F_e",
    "C_1": r"C_1",
    "C_2": r"C_2",
    "P_1": r"P_1",
    "P_2": r"P_2",
    "NTU_1": r"NTU_1",
    "d_in": r"d_{in}",
    "d_out": r"d_{out}",
    "ρ_in": r"\rho_{in}",
    "ρ_out": r"\rho_{out}",
    "K_in": r"K_{in}",
    "K_out": r"K_{out}",
    "ΔP_in": r"\Delta P_{in}",
    "ΔP_out": r"\Delta P_{out}",
    "ρv²_in": r"\rho v^2_{in}",
    "ρv²_out": r"\rho v^2_{out}",
    "v_in": r"v_{in}",
    "v_out": r"v_{out}",
    "p_atm": r"p_{atm}",
    "p_min": r"p_{min}",
    "p_e": r"p_e",
    "p_e/p_atm": r"p_e/p_{atm}",
    "A_s": r"A_s",
    "F_μ": r"F_\mu",
    "p_s": r"p_s",
    "T_in": r"T_{in}",
    "T_out": r"T_{out}",
    "φ_h": r"\varphi_h",
    "φ_f,t": r"\varphi_{f,t}",
    "φ_f,l": r"\varphi_{f,l}",
    "μ/μ_w": r"\mu/\mu_w",
    "L_c": r"L_c",
    "T_∞": r"T_\infty",
    "T_t": r"T_t",
    "ṁ_s": r"\dot m_s",
    "ṁ_2": r"\dot m_2",
    "ṁ_s/ṁ": r"\dot m_s/\dot m",
    "T_sat": r"T_{sat}",
    "σ_c,allow": r"\sigma_{c,allow}",
    "σ_c/σ_c,allow": r"\sigma_c/\sigma_{c,allow}",
    "N_s": r"N_s",
    "1/cos α": r"1/\cos\alpha",
    "T_s1": r"T_{s1}",
    "T_s2": r"T_{s2}",
    "T_t1": r"T_{t1}",
    "T_t2": r"T_{t2}",
    "T_tm": r"T_{tm}",
    "T_sm": r"T_{sm}",
    "ΔT_st": r"\Delta T_{st}",
    "R_fo": r"R_{fo}",
    "R_fi": r"R_{fi}",
    "x_t": r"x_t",
    "f_a1": r"f_{a1}",
    "f_a2": r"f_{a2}",
    "f_a3": r"f_{a3}",
    "f_e/f_a": r"f_e/f_a",
    "f_e": r"f_e",
    "c_0": r"c_0",
    "F_sbp": r"F_{sbp}",
    "S_sb": r"S_{sb}",
    "S_tb": r"S_{tb}",
    "N_ss": r"N_{ss}",
    "L_bc": r"L_{bc}",
    "L_bi": r"L_{bi}",
    "L_bo": r"L_{bo}",
    "N_ct": r"N_{ct}",
    "h_id": r"h_{id}",
    "r_lm": r"r_{lm}",
    "η_o": r"\eta_o",
    "m·l": r"m\,l",
    "n_f": r"n_f",
    "m_δ": r"m_\delta",
    "V_r": r"V_r",
    "V/V_c": r"V/V_c",
    "f_vs": r"f_{vs}",
    "f_vs/f_n": r"f_{vs}/f_n",
    "y/d": r"y/d",
    "C_L": r"C_L",
    "D_otl": r"D_{otl}",
    "D_t": r"D_t",
    "L_tp": r"L_{tp}",
    "B_c": r"B_c",
    "L_sb": r"L_{sb}",
    "L_tb": r"L_{tb}",
    "L_pl": r"L_{pl}",
    "N_cw": r"N_{cw}",
    "θ_ds": r"\theta_{ds}",
    "θ_ctl": r"\theta_{ctl}",
    "F_w": r"F_w",
    "S_w": r"S_w",
    "Δp_bi": r"\Delta p_{bi}",
    "Δp_s": r"\Delta p_s",
    "Δp_w": r"\Delta p_w",
    "Δp_e": r"\Delta p_e",
    "Δp_w/Δp_s": r"\Delta p_w/\Delta p_s",
    "G_w": r"G_w",
    "R_l": r"R_l",
    "R_b": r"R_b",
    "R_s": r"R_s",
    "Q_v": r"Q_v",
    "η_d": r"\eta_d",
    "r_ρ": r"r_\rho",
    "P_s": r"P_s",
    "P_m": r"P_m",
    "ΔT_a": r"\Delta T_a",
    "Q_v2": r"Q_{v2}",
    "Δp_2": r"\Delta p_2",
    "P_a": r"P_a",
    "L/D_o": r"L/D_o",
    "D_o/t": r"D_o/t",
    "R_o": r"R_o",
    "P_a,e": r"P_{a,e}",
    "p_cr/P_a": r"p_{cr}/P_a",
    "R_o/t": r"R_o/t",
    "K_o": r"K_o",
    "1.67·P_a": r"1.67\,P_a",
    "D_o/2h_o": r"D_o/2h_o",
    "R_c": r"R_c",
    "i_B": r"i_B",
    "t_rn": r"t_{rn}",
    "t_re": r"t_{re}",
    "t_std": r"t_{std}",
    "t_UG45": r"t_{UG45}",
    "t_av/t_UG45": r"t_{av}/t_{UG45}",
    "t_av": r"t_{av}",
    "t_b1": r"t_{b1}",
    "t_b2": r"t_{b2}",
    "t_b3": r"t_{b3}",
    "t_min+c": r"t_{min} + c",
    "t_av/t": r"t_{av}/t",
    "c_f": r"c_f",
    "S_T R_T": r"S_T R_T",
    "S_y R_y": r"S_y R_y",
    "S_Ravg": r"S_{Ravg}",
    "S_Rmin": r"S_{Rmin}",
    "S/S_T": r"S/S_T",
    "F_avg": r"F_{avg}",
    "d/d_lim": r"d/d_{lim}",
    "d_lim": r"d_{lim}",
    "L_min": r"L_{min}",
    "L/L_min": r"L/L_{min}",
    "δ_nt": r"\delta_{nt}",
    "δ_min": r"\delta_{min}",
    "exempt": r"\text{exempt}",
    "Γ_b/Γ_min": r"\Gamma_b/\Gamma_{min}",
    "Γ_min": r"\Gamma_{min}",
    "Γ_b": r"\Gamma_b",
    "Re_t": r"Re_t",
    "h_Nu": r"h_{Nu}",
    "h/D": r"h/D",
    "p/D": r"p/D",
    "L_tot": r"L_{tot}",
    "N_t": r"N_t",
    "k_w": r"k_w",
    "C_Ds": r"C_{Ds}",
    "ε_lim": r"\varepsilon_{lim}",
    "ε_f": r"\varepsilon_f",
    "ε_f/ε_lim": r"\varepsilon_f/\varepsilon_{lim}",
    "R_lim": r"R_{lim}",
    "R_f": r"R_f",
    "R_eL": r"R_{eL}",
    "R_eL^t": r"R_{eL}^t",
    "R_D^t": r"R_D^t",
    "R_n^t": r"R_n^t",
    "[σ]^t/R_m": r"[\sigma]^t/R_m",
    "R_m": r"R_m",
    "P_L+P_b": r"P_L + P_b",
    "P_L+P_b+Q": r"P_L + P_b + Q",
    "P_m/S": r"P_m/S",
    "P_L/S_PL": r"P_L/S_{PL}",
    "(P_L+P_b)/S_PL": r"(P_L + P_b)/S_{PL}",
    "(P_L+P_b+Q)/S_PS": r"(P_L + P_b + Q)/S_{PS}",
    "S_PL": r"S_{PL}",
    "S_PS": r"S_{PS}",
    "T_amb": r"T_{amb}",
    "T_mix": r"T_{mix}",
    "ΔT_air": r"\Delta T_{air}",
    "T_cr": r"T_{cr}",
    "1-x": r"1 - x",
    "T_w0": r"T_{w0}",
    "h_a": r"h_a",
    "r_fi": r"r_{fi}",
    "A_o/A_i": r"A_o/A_i",
    "q_a": r"q_a",
    "T_lim": r"T_{lim}",
    "T_s": r"T_s",
    "q/q_a": r"q/q_a",
    "L_req": r"L_{req}",
    "P/P_0": r"P/P_0",
    "D/D_0": r"D/D_0",
    "P_UM": r"P_{UM}",
    "UM": r"\text{UM}",
    "scope": r"\text{scope}",
    "S_D1": r"S_{D1}",
    "m_b": r"m_b",
    "δ_lim": r"\delta_{lim}",
    "b_r": r"b_r",
    "L/δ": r"L/\delta",
    "σ_r": r"\sigma_r",
    "σ_r/1.5S": r"\sigma_r/1.5S",
    "σ_loc": r"\sigma_{loc}",
    "K_e": r"K_e",
    "K_α": r"K_\alpha",
    "K_m": r"K_m",
    "η_3": r"\eta_3",
    "Σσ": r"\Sigma\sigma",
    "4S": r"4S",
    "P/P_max": r"P/P_{max}",
    "K/S": r"K/S",
    "t_D1": r"t_{\mathrm{VIII-1}}",
    "t_D2": r"t_{\mathrm{VIII-2}}",
    "t_EN": r"t_{\mathrm{EN}}",
    "t_GB": r"t_{\mathrm{GB}}",
    "t_AD": r"t_{\mathrm{AD}}",
    "t_PD": r"t_{\mathrm{PD}}",
    "f_D1": r"S_{\mathrm{VIII-1}}",
    "f_D2": r"S_{\mathrm{VIII-2}}",
    "f_EN": r"f_{\mathrm{EN}}",
    "f_GB": r"[\sigma]^t_{\mathrm{GB}}",
    "f_AD": r"(K/S)_{\mathrm{AD}}",
    "f_PD": r"f_{\mathrm{PD}}",
    "p_T,max": r"p_{T,max}",
    "Δp_z": r"\Delta p_z",
    "K_zt": r"K_{zt}",
    "R_f,min": r"R_{f,min}",
    "h_f,max": r"h_{f,max}",
    "A_av": r"A_{av}",
    "A_av/A": r"A_{av}/A",
    "D_lim": r"D_{lim}",
    "w_41": r"w_{41}",
    "w_42": r"w_{42}",
    "w_43": r"w_{43}",
    "A_41": r"A_{41}",
    "A_42": r"A_{42}",
    "A_43": r"A_{43}",
    "t/t_r": r"t/t_r",
    "P_a/P_e": r"P_a/P_e",
    "P_a2": r"P_{a2}",
    "t_n/t_0": r"t_n/t_0",
    "k_b": r"k_b",
    "U_min": r"U_{min}",
    "U_max": r"U_{max}",
    "A_max": r"A_{max}",
    "A_min": r"A_{min}",
    "p_L": r"p_L",
    "n_L": r"n_L",
    "S_DS": r"S_{DS}",
    "T_L": r"T_L",
    "C_s0": r"C_{s0}",
    "C_s,max": r"C_{s,max}",
    "C_s,min": r"C_{s,min}",
    "z_F": r"z_F",
    "b_max": r"b_{max}",
    "e_max": r"e_{max}",
    "ΔL_max": r"\Delta L_{max}",
    "l_t": r"l_t",
    "n_PWHT": r"n_{PWHT}",
    "x_NDT": r"x_{NDT}",
    "n_100": r"n_{100}",
    "l_min": r"l_{min}",
    "n_RT": r"n_{RT}",
    "n_UT": r"n_{UT}",
    "R_e/t": r"R_{e/t}",
    "R_m/20": r"R_{m/20}",
    "R_m/t": r"R_{m/t}",
    "f_y": r"f_y",
    "f_m": r"f_m",
    "δ_s": r"\delta_s",
    "c_+": r"c_{+}",
    "p_max": r"p_{max}",
    "t_max": r"t_{max}",
    "h_2": r"h_2",
    "h_3": r"h_3",
    "c_1": r"c_1",
    "t_n": r"t_n",
    "h_c": r"h_c",
    "ΔP/L": r"\Delta P/L",
    "c_p": r"c_p",
    "[p]": r"[p]",
    "p_c/[p]": r"p_c/[p]",
    "[p]_e": r"[p]_e",
    "R_o/δ_e": r"R_o/\delta_e",
    "δ_e": r"\delta_e",
    "E^t": r"E^t",
    "K_1": r"K_1",
    "D_o/(2·h_o)": r"D_o/(2 h_o)",
    "D_i/(2·h_i)": r"D_i/(2 h_i)",
    "δ_eh": r"\delta_{eh}",
    "δ_h": r"\delta_h",
    "δ_c": r"\delta_c",
    "δ_b": r"\delta_b",
    "δ_b,emp": r"\delta_{b,emp}",
    "[p_w]_b": r"[p_w]_b",
    "n_b": r"n_b",
    "[σ]_c^t": r"[\sigma]_c^t",
    "δ_r": r"\delta_r",
    "x_Q": r"x_Q",
    "R_i/D_i": r"R_i/D_i",
    "δ_rL": r"\delta_{rL}",
    "δ_rs": r"\delta_{rs}",
    "L_1L": r"L_{1L}",
    "L_L": r"L_L",
    "L_1s": r"L_{1s}",
    "δ_K": r"\delta_K",
    "δ_f": r"\delta_f",
    "δ_L": r"\delta_L",
    "x_1": r"x_1",
    "x_2": r"x_2",
    "D_iL": r"D_{iL}",
    "D_is": r"D_{is}",
    "Q_1": r"Q_1",
    "Q_2": r"Q_2",
    "L_e": r"L_e",
    "δ_ec": r"\delta_{ec}",
    "L_e/D_L": r"L_e/D_L",
    "D_L/δ_ec": r"D_L/\delta_{ec}",
    "δ_nc": r"\delta_{nc}",
    "r_s": r"r_s",
    "D_L": r"D_L",
    "D_s": r"D_s",
    "L_x": r"L_x",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
    "δ_p": r"\delta_p",
    "δ_p,op": r"\delta_{p,op}",
    "δ_p,a": r"\delta_{p,a}",
    "W_p": r"W_p",
    "W_a": r"W_a",
    "L_G": r"L_G",
    "d_op": r"d_{op}",
    "δ_n": r"\delta_n",
    "δ_et": r"\delta_{et}",
    "δ_t": r"\delta_t",
    "h_1a": r"h_{1a}",
    "h_2a": r"h_{2a}",
    "f_r": r"f_r",
    "A_e": r"A_e",
    "A_4,min": r"A_{4,min}",
    "(A_e+A_4)/A": r"(A_e + A_4)/A",
    "A_1": r"A_1",
    "A_2": r"A_2",
    "A_3": r"A_3",
    "A_4": r"A_4",
    "h_1": r"h_1",
    "T_dm": r"T_{dm}",
    "T_d": r"T_d",
    "[p_w]": r"[p_w]",
    "[σ]_p": r"[\sigma]_p",
    "[σ]_g": r"[\sigma]_g",
    "θ_s": r"\theta_s",
    "v_d": r"v_d",
    "v_1": r"v_1",
    "S_1": r"S_1",
    "S_2": r"S_2",
    "S_3": r"S_3",
    "d_c": r"d_c",
    "LS": r"LS",
    "L_1": r"L_1",
    "L_2": r"L_2",
    "L_3": r"L_3",
    "[σ]_cr^t": r"[\sigma]_{cr}^t",
    "σ_acr·ρ/n_ab": r"\sigma_{acr}\rho/n_{ab}",
    "σ_acr": r"\sigma_{acr}",
    "p_max,fire": r"p_{max,fire}",
    "ρv²": r"\rho v^2",
    "ρv²_s": r"\rho v^2_s",
    "ρv²_t": r"\rho v^2_t",
    "L_p,min": r"L_{p,min}",
    "A_t": r"A_t",
    "σ_st": r"\sigma_{st}",
    "l_cr": r"l_{cr}",
    "C_r": r"C_r",
    "[σ]_t^t": r"[\sigma]_t^t",
    "δ_p,Y": r"\delta_{p,Y}",
    "[Y]": r"[Y]",
    "δ_ep": r"\delta_{ep}",
    "[σ]_b^t": r"[\sigma]_b^t",
    "K_op": r"K_{op}",
    "D_G": r"D_G",
    "D_b": r"D_b",
    "p_c": r"p_c",
    "Δp_max": r"\Delta p_{max}",
    "δ_req": r"\delta_{req}",
    "δ_eq": r"\delta_{eq}",
    "δ_1": r"\delta_1",
    "δ_2": r"\delta_2",
    "[σ]_1^t": r"[\sigma]_1^t",
    "[σ]_2^t": r"[\sigma]_2^t",
    "δ_1+δ_2": r"\delta_1+\delta_2",
    "[σ]^t/[σ]_1^t": r"[\sigma]^t/[\sigma]_1^t",
    "[q]": r"[q]",
    "q/[q]": r"q/[q]",
    "C_t": r"C_t",
    "[σ]_r^t": r"[\sigma]_r^t",
    "|σ_t|": r"|\sigma_t|",
    "p_t": r"p_t",
    "σ_t,s": r"\sigma_{t,s}",
    "σ_t,t": r"\sigma_{t,t}",
    "σ_t,st": r"\sigma_{t,st}",
    "δ_min/d": r"\delta_{min}/d",
    "D_j": r"D_j",
    "v_h": r"v_h",
    "d_g": r"d_g",
    "v_S": r"v_S",
    "v_A": r"v_A",
    "p_b": r"p_b",
    "R_mave": r"R_{mave}",
    "R_mh": r"R_{mh}",
    "[σ]^T": r"[\sigma]^T",
    "p''": r"p''",
    "p'": r"p'",
    "p_b,req": r"p_{b,req}",
    "k_R": r"k_R",
    "k_C": r"k_C",
    "k_t": r"k_t",
    "p/p_max": r"p/p_{max}",
    "P_T2": r"P_{T2}",
    "P_c1,ext": r"P_{c1,ext}",
    "P_c1,int": r"P_{c1,int}",
    "P_c1,T": r"P_{c1,T}",
    "P_c2": r"P_{c2}",
    "P_c1": r"P_{c1}",
    "t_rj": r"t_{rj}",
    "t_rc": r"t_{rc}",
    "t_rc/t_c": r"t_{rc}/t_c",
    "j_max": r"j_{max}",
    "r_min": r"r_{min}",
    "Y_min": r"Y_{min}",
    "p_c2": r"p_{c2}",
    "p_c1": r"p_{c1}",
    "[σ]_j^t": r"[\sigma]_j^t",
    "t_sc": r"t_{sc}",
    "L_1/L_2": r"L_1/L_2",
    "[σ]_p^t": r"[\sigma]_p^t",
    "[σ]_g^t": r"[\sigma]_g^t",
    "a_act": r"a_{act}",
    "a/a_act": r"a/a_{act}",
    "A_w": r"A_w",
    "L/d": r"L/d",
    "t_c1": r"t_{c1}",
    "a_min": r"a_{min}",
    "b_min": r"b_{min}",
    "R_p": r"R_p",
    "ρ_l": r"\rho_l",
    "ν_l": r"\nu_l",
    "ρ_g": r"\rho_g",
    "ν_g": r"\nu_g",
    "ε_g": r"\varepsilon_g",
    "σ_t/σ_20": r"\sigma_t/\sigma_{20}",
    "δ_TP2": r"\delta_{TP2}",
    "δ_Σ": r"\delta_\Sigma",
    "ρ_TP": r"\rho_{TP}",
    "ν_TP": r"\nu_{TP}",
    "f_ε": r"f_\varepsilon",
    "f_t/f_1": r"f_t/f_1",
    "y_t/d_o": r"y_t/d_o",
    "ρ_o": r"\rho_o",
    "l_m": r"l_m",
    "I_s": r"I_s",
    "L_n": r"L_n",
    "A_n": r"A_n",
    "σ_m": r"\sigma_m",
    "F_p": r"F_p",
    "c_f,0": r"c_{f,0}",
    "ψ_λ": r"\psi_\lambda",
    "c_s·c_d": r"c_s c_d",
    "ℓ": r"\ell",
    "ℓ_s": r"\ell_s",
    "f_w": r"f_w",
    "k/b": r"k/b",
    "a_g": r"a_g",
    "S_d": r"S_d",
    "S_d/g": r"S_d/g",
    "T_B": r"T_B",
    "T_C": r"T_C",
    "T_D": r"T_D",
    "F_b": r"F_b",
    "T_1": r"T_1",
    "PS": r"PS",
    "DN": r"DN",
    "PS·V": r"PS\cdot V",
    "cat": r"\text{cat}",
    "cat_0": r"\text{cat}_0",
    "table": r"\text{table}",
}

_PMAX = r"t = t_n - c"

VESSELS = {
    "mechanical/V-1001": {
        "group": "vessel-basics",
        "slug": "v-1001-design-pressure-basis",
        "guidance": (
            "Use this at the start of a vessel design to GB/T 150 to turn the highest working pressure into a "
            "safety valve set pressure and a design pressure, or to get the external design pressure of a "
            "vacuum vessel with or without a vacuum relief valve."
        ),
        "formulas_latex": [
            r"p_z = k\,p_w\ \text{or the lowest value}\ p_w + 0.05\ \text{MPa},\ 1.10\,p_w,\ 1.07\,p_w\ "
            r"\text{(by range of}\ p_w\text{)},\qquad p \ge p_z",
            r"\Delta p_z = 0.015\ \text{MPa}\ (p_w < 0.5\ \text{MPa}),\ 0.03\,p_z\ \text{(above)};\qquad "
            r"p_{max} = p + \max(0.1\,p,\ 0.02\ \text{MPa}),\ 1.21\,p\ \text{(fire)}",
            r"p = \min(1.25\,\Delta p,\ 0.1\ \text{MPa})\ \text{(vacuum, with relief)},\qquad p = 0.1\ "
            r"\text{MPa}\ \text{(without)}",
        ],
    },
    "mechanical/V-1002": {
        "group": "vessel-basics",
        "slug": "v-1002-vessel-static-head",
        "guidance": (
            "Use this to find the pressure for which a shell course, head or nozzle below the liquid surface "
            "must be designed: the pressure at the top of the vessel plus the head of the liquid above the "
            "component. Use the density of the heaviest liquid the vessel will hold, and the water density "
            "for the hydrostatic test."
        ),
        "formulas_latex": [
            r"P_s = \rho\,g\,h",
            r"P_c = P_{top} + P_s",
        ],
    },
    "mechanical/V-1004": {
        "group": "vessel-basics",
        "slug": "v-1004-minimum-shell-thickness",
        "guidance": (
            "Use this when a low-pressure vessel calculates out very thin: it gives the code minimum "
            "thickness of shells and heads to ASME VIII-1 UG-16(b) or GB/T 150.1, adds corrosion allowance, "
            "and checks the plate you chose after tolerance and forming."
        ),
        "formulas_latex": [
            r"t = \max(t_r,\ t_{min}) + c",
            r"t_{av} = t_n - c_1 - c_f",
        ],
    },
    "mechanical/V-1005": {
        "group": "vessel-basics",
        "slug": "v-1005-weld-joint-efficiency",
        "guidance": (
            "Use this to pick the joint efficiency that goes into the shell and head thickness formulas: "
            "choose the code, the joint type and how much of the weld is examined, and it returns E (or the "
            "coefficient the code calls φ or z)."
        ),
        "formulas_latex": [
            r"E = E(\text{code},\ \text{joint type},\ \text{examination})",
        ],
    },
    "mechanical/V-1008": {
        "group": "vessel-basics",
        "slug": "v-1008-ped-equipment-category",
        "guidance": (
            "Use this to find which conformity assessment category of the EU Pressure Equipment Directive a "
            "vessel, steam generator or pipe falls in, or whether it stays under Article 4(3) and needs only "
            "sound engineering practice. Give the maximum allowable pressure, the volume or nominal size, "
            "whether the fluid counts as a gas or a liquid and its fluid group. Classify the fluid first; "
            "this calculation does not do that."
        ),
        "formulas_latex": [
            r"\text{Table 1, } V > 1\ \text{L}:\ PS\cdot V \le 25 \to \text{Art. 4(3)};\ \le 50 \to \text{I};"
            r"\ \le 200 \to \text{II};\ \le 1000 \to \text{III};\ \text{else IV}.\quad V \le 1\ \text{L}:\ PS "
            r"\le 200 \to \text{Art. 4(3)};\ \le 1000 \to \text{III};\ \text{else IV}",
            r"\text{Table 2, } V > 1\ \text{L}:\ PS\cdot V \le 50 \to \text{Art. 4(3)};\ \le 200 \to "
            r"\text{I};\ \le 1000 \to \text{II};\ \le 3000 \text{ or } PS \le 4 \to \text{III};\ \text{else "
            r"IV}.\quad V \le 1\ \text{L}:\ PS \le 1000 \to \text{Art. 4(3)};\ \le 3000 \to \text{III};\ "
            r"\text{else IV}",
            r"\text{Table 3, } V > 1\ \text{L}:\ PS\cdot V \le 200 \to \text{Art. 4(3)};\ \text{else } PS \le "
            r"10 \to \text{I};\ \le 500 \to \text{II};\ \text{else III}.\quad V \le 1\ \text{L}:\ PS \le 500 "
            r"\to \text{Art. 4(3)};\ \text{else II}",
            r"\text{Table 4, } V > 10\ \text{L}:\ PS \le 10 \text{ or } PS\cdot V \le 10000 \to \text{Art. "
            r"4(3)};\ \text{else } PS \le 500 \to \text{I};\ \text{else II}.\quad V \le 10\ \text{L}:\ PS \le "
            r"1000 \to \text{Art. 4(3)};\ \text{else I}",
            r"\text{Table 5}:\ V \le 2\ \text{L} \to \text{Art. 4(3)};\ PS > 32 \text{ or } V > 1000\ \text{L}"
            r" \to \text{IV};\ \text{else } PS\cdot V \le 50 \to \text{I};\ \le 200 \to \text{II};\ \le 3000 "
            r"\to \text{III};\ \text{else IV}",
            r"\text{Table 6}:\ DN \le 25 \to \text{Art. 4(3)};\ DN \le 100:\ PS\cdot DN \le 1000 \to "
            r"\text{I},\ \text{else II};\ DN \le 350 \text{ and } PS\cdot DN \le 3500 \to \text{II};\ "
            r"\text{else III}",
            r"\text{Table 7}:\ DN \le 32 \text{ or } PS\cdot DN \le 1000 \to \text{Art. 4(3)};\ DN \le 100 "
            r"\text{ or } PS\cdot DN \le 3500 \to \text{I};\ DN \le 250 \text{ or } PS\cdot DN \le 5000 \to "
            r"\text{II};\ \text{else III}",
            r"\text{Table 8}:\ DN \le 25 \text{ or } PS\cdot DN \le 2000 \to \text{Art. 4(3)};\ \text{else } "
            r"PS \le 10 \to \text{I};\ \le 500 \to \text{II};\ \text{else III}",
            r"\text{Table 9}:\ PS \le 10 \text{ or } DN \le 200 \text{ or } PS\cdot DN \le 5000 \to \text{Art."
            r" 4(3)};\ \text{else } PS \le 500 \to \text{I};\ \text{else II}",
        ],
    },
    "mechanical/V-1009": {
        "group": "vessel-basics",
        "slug": "v-1009-asme-scope-limits",
        "guidance": (
            "Use this at the start of a job to see whether a small or low-pressure vessel is inside the scope "
            "of ASME VIII-1: it checks the 15 psi and 6 inch exclusions, the water-service exclusion, and the "
            "small-vessel exemption from inspection."
        ),
        "formulas_latex": [
            r"P > 100\ \text{kPa}\ \text{and}\ D > 152\ \text{mm}\quad \left(\text{water: } P > 2\ \text{MPa "
            r"or } T > 99\,^{\circ}\text{C}\right)",
            r"V \le 0.14\ \text{m}^3,\ P \le 1.7\ \text{MPa};\quad V \le 0.08\ \text{m}^3,\ P \le 2.4\ "
            r"\text{MPa};\quad V \le 0.04\ \text{m}^3,\ P \le 4.1\ \text{MPa}",
        ],
    },
    "mechanical/V-1010": {
        "group": "vessel-basics",
        "slug": "v-1010-corrosion-allowance-life",
        "guidance": (
            "Use this at the start of a design to set the corrosion allowance: give the expected corrosion "
            "rate and the design life, and the rate on the outside if that surface corrodes too. A minimum "
            "from the code or the specification can be applied."
        ),
        "formulas_latex": [
            r"c = \max\left(CR\,\tau + CR_e\,\tau,\ c_{min}\right)",
        ],
    },
    "mechanical/V-1011": {
        "group": "vessel-basics",
        "slug": "v-1011-vessel-head-volume",
        "guidance": (
            "Use this for the capacity of one head, the plate area to line, clad or paint, or the depth a "
            "torispherical head adds to the vessel. Give inside dimensions. For a standard 2:1 ellipsoidal "
            "head the depth is a quarter of the diameter; for a torispherical head give the crown and "
            "knuckle radii and the depth follows."
        ),
        "formulas_latex": [
            r"V = \tfrac{2}{3}\,\pi\left(\frac{D}{2}\right)^2 h",
            r"h_i = L - \sqrt{(L - r)^2 - \left(\frac{D}{2} - r\right)^2}",
            r"V = \frac{\pi\,h_i}{3}\left(R^2 + R\,R_d + R_d^2\right),\quad h_i = \frac{D - d}{2\tan\alpha}",
            r"A = \pi\,a^2 + \frac{\pi\,b^2}{2\,e}\ln\frac{1 + e}{1 - e},\quad a = \frac{D}{2},\ b = h,\ "
            r"e = \sqrt{1 - \frac{b^2}{a^2}}",
        ],
    },
    "mechanical/V-1012": {
        "group": "vessel-basics",
        "slug": "v-1012-horizontal-vessel-volume",
        "guidance": (
            "Use this for the contents of a horizontal drum or tank at a given level, for a level-to-volume "
            "table, or to find the level at which a required volume is reached. Give the level from the "
            "bottom of the shell, or give the volume and get the level. The length is between the tangent "
            "lines of the two heads."
        ),
        "formulas_latex": [
            r"V_{cyl} = L_t\left[R^2\arccos\frac{R - h}{R} - (R - h)\sqrt{2\,R\,h - h^2}\right],\quad R = \frac{D}{2}",
            r"V_{heads} = \frac{\pi\,a\,h^2\,(3\,R - h)}{3\,R}",
            r"V_{heads} = 2\int A_{seg}\big(\rho(x),\ h - R + \rho(x)\big)\,dx",
            r"V = V_{cyl} + V_{heads},\quad f = \frac{V}{V_t}",
        ],
    },
    "mechanical/V-1013": {
        "group": "vessel-basics",
        "slug": "v-1013-vertical-vessel-volume",
        "guidance": (
            "Use this for the contents of a vertical vessel, column bottom or cone-bottom tank at a given "
            "level, or for the level at which a required volume is reached. The level is measured from the "
            "lowest point of the bottom head. Choose flat for the top head of an open tank."
        ),
        "formulas_latex": [
            r"V(z) = \frac{\pi\,R^2\,z^2\,(3\,a - z)}{3\,a^2}",
            r"V(z) = \frac{\pi\,z}{3}\left(R_d^2 + R_d\,\rho + \rho^2\right),\quad \rho = R_d + z\tan\alpha",
            r"V = V_{bottom} + \pi\,R^2\,(z - a)",
            r"V = V_{bottom} + \pi\,R^2\,L_t + V_{top}(z - a - L_t),\quad f = \frac{V}{V_t}",
        ],
    },
    "mechanical/V-1016": {
        "group": "vessel-basics",
        "slug": "v-1016-din-head-dimensions",
        "guidance": (
            "Use this to get the depth, heights, volume and inside area of a standard German Klöpper or "
            "Korbbogen head from its outside diameter and wall, for layout drawings, volume and nozzle "
            "elevation work."
        ),
        "formulas_latex": [
            r"\text{Kl\"opper: } R = D_a,\ r = 0.1\,D_a;\quad \text{Korbbogen: } R = 0.8\,D_a,\ r = 0.154\,D_a",
            r"h_2 = R - \sqrt{(R - r)^2 - (D_a/2 - s - r)^2}",
            r"h_3 = h_1 + h_2,\quad H = h_3 + s",
        ],
    },
    "mechanical/V-1017": {
        "group": "vessel-basics",
        "slug": "v-1017-vessel-weight-cases",
        "guidance": (
            "Use this to put the three weights every vessel data sheet asks for side by side: empty, "
            "operating and full of water for the hydrostatic test, each with its centre of gravity. The "
            "results feed the support, foundation, lifting and seismic calculations."
        ),
        "formulas_latex": [
            r"m_e = \sum m_i,\qquad m_o = m_e + m_c,\qquad m_t = m_e + m_w",
            r"z_e = \frac{\sum m_i z_i}{m_e},\qquad z_o = \frac{\sum m_i z_i + m_c z_c}{m_o},\qquad z_t = "
            r"\frac{\sum m_i z_i + m_w z_w}{m_t}",
            r"W = m\,g",
        ],
    },
    "mechanical/V-1018": {
        "group": "vessel-basics",
        "slug": "v-1018-attachment-mass-estimate",
        "guidance": (
            "Use this to add up what hangs on the outside of a vessel or column for the weight summary: "
            "insulation and its cladding from the dimensions, platforms and ladders from their size and a "
            "unit mass. Leave out the items that do not apply."
        ),
        "formulas_latex": [
            r"m_i = \rho_i\left\{\frac{\pi}{4}\left[(D + 2s)^2 - D^2\right] L + A_h\,s\right\}",
            r"m_c = \rho_c\,s_c\left[\pi\,(D + 2s)\,L + A_h\left(\frac{D + 2s}{D}\right)^2\right]",
            r"m_{pl} = A_p\,m_p,\qquad m_{la} = L_l\,m_l",
        ],
    },
    "mechanical/V-1019": {
        "group": "vessel-basics",
        "slug": "v-1019-shell-fabrication-tolerances",
        "guidance": (
            "Use this in fabrication or inspection of a GB/T 150 vessel to get the allowed joint offset, "
            "peaking, difference of diameters and straightness for a shell course, and to check measured "
            "values against them."
        ),
        "formulas_latex": [
            r"\text{A: } b \le \delta_s/4\ (\delta_s \le 12),\ 3\ \text{mm}\ (12 < \delta_s \le 50),\ "
            r"\min(\delta_s/16,\ 10\ \text{mm})\ (\delta_s > 50)",
            r"\text{B: } b \le \delta_s/4\ (\delta_s \le 20),\ 5\ \text{mm}\ (20 < \delta_s \le 40),\ "
            r"\delta_s/8\ (40 < \delta_s \le 50),\ \min(\delta_s/8,\ 20\ \text{mm})\ (\delta_s > 50)",
            r"\text{Clad plate: } b \le \min(\delta_c/2,\ 2\ \text{mm})",
            r"E \le \min(\delta_s/10 + 2\ \text{mm},\ 5\ \text{mm}),\quad l_t = \max(D_i/6,\ 300\ \text{mm})",
            r"e \le \min(0.01\,D_i + 0.02\,d,\ 25\ \text{mm})",
            r"\Delta L \le L/1000;\quad \Delta L \le 0.5\,L/1000 + 15\ \text{mm}\ (\text{vertical},\ L > 30\ "
            r"\text{m})",
        ],
    },
    "mechanical/V-1020": {
        "group": "vessel-basics",
        "slug": "v-1020-cold-forming-strain",
        "guidance": (
            "Use this when rolling a thick shell course, pressing a head or bending pipe cold: it gives the "
            "extreme fibre elongation by the ASME VIII-1 formulas and compares it with the strain above which "
            "heat treatment after forming has to be considered."
        ),
        "formulas_latex": [
            r"\varepsilon_f = \frac{50\,t}{R_f}\left(1 - \frac{R_f}{R_o}\right)",
            r"\varepsilon_f = \frac{75\,t}{R_f}\left(1 - \frac{R_f}{R_o}\right)",
            r"\varepsilon_f = \frac{100\,r}{R}",
        ],
    },
    "mechanical/V-1021": {
        "group": "vessel-basics",
        "slug": "v-1021-pwht-requirement",
        "guidance": (
            "Use this to decide whether a welded joint of a GB/T 150 vessel must be post-weld heat treated, "
            "from the steel, the joint thickness and the service, before writing the fabrication "
            "requirements."
        ),
        "formulas_latex": [
            r"\text{PWHT if } \delta_{PWHT} > \delta_{lim}(\text{steel, preheat, } T)\ \text{or stress corrosion or "
            r"extremely toxic medium}",
        ],
    },
    "mechanical/V-1022": {
        "group": "vessel-basics",
        "slug": "v-1022-examination-extent",
        "guidance": (
            "Use this to decide between full and spot radiographic or ultrasonic examination of the butt "
            "joints of a GB/T 150 vessel and to get the acceptance level, which also settles the joint "
            "coefficient that may be used."
        ),
        "formulas_latex": [
            r"x_{NDT} = 1\ \text{(any condition of 10.3.1)};\quad \text{otherwise } 0.2\ (0.5\ \text{low "
            r"temperature}),\ l \ge 250\ \text{mm}",
            r"x_2 = 0.2\ (R_m > 540\ \text{MPa},\ \delta > 20\ \text{mm});\quad \text{otherwise } 0",
        ],
    },
    "mechanical/V-1102": {
        "group": "vessel-basics",
        "slug": "v-1102-allowable-stress-criteria",
        "guidance": (
            "Use this to see where an ASME VIII-1 allowable stress comes from, or to estimate one for a "
            "material not in the tables: it applies tensile over 3.5, two thirds of yield and the creep and "
            "rupture criteria, and names the one that governs."
        ),
        "formulas_latex": [
            r"S = \min\left(\frac{S_T}{3.5},\ \frac{1.1\,S_T R_T}{3.5},\ \frac{2 S_y}{3},\ \frac{2 S_y "
            r"R_y}{3}\ \text{or}\ 0.9\,S_y R_y,\ S_c,\ F_{avg}\,S_{Ravg},\ 0.8\,S_{Rmin}\right)",
        ],
    },
    "mechanical/V-1103": {
        "group": "vessel-basics",
        "slug": "v-1103-division-2-allowable-stress",
        "guidance": (
            "Use this to see how an ASME VIII-2 allowable stress is derived and how much it gains over "
            "Division 1: it applies tensile over 2.4, yield over 1.5 and the creep and rupture criteria, and "
            "names the one that governs."
        ),
        "formulas_latex": [
            r"S = \min\left(\frac{S_T}{2.4},\ \frac{S_y}{1.5},\ \frac{S_y R_y}{1.5}\ \text{or}\ 0.9\,S_y R_y,"
            r"\ S_c,\ F_{avg}\,S_{Ravg},\ 0.8\,S_{Rmin}\right)",
        ],
    },
    "mechanical/V-1107": {
        "group": "vessel-basics",
        "slug": "v-1107-european-design-stress",
        "guidance": (
            "Use this to get the nominal design stress f for an EN 13445 or PED calculation from the strength "
            "values of the material standard, for ferritic, austenitic or cast steel or aluminium in normal "
            "operation."
        ),
        "formulas_latex": [
            r"f = \min\!\left(\tfrac{2}{3} R_{e/t},\ \tfrac{5}{12} R_{m/20}\right)\quad \text{(ferritic steel,"
            r" aluminium alloys)}",
            r"f = \tfrac{2}{3} R_{e/t}\ (A > 30\,\%);\quad f = \max\!\left[\tfrac{2}{3} R_{e/t},\ "
            r"\min\!\left(\tfrac{5}{6} R_{e/t},\ \tfrac{1}{3} R_{m/t}\right)\right]\ (A > 35\,\%)",
            r"f = \min\!\left(\tfrac{10}{19} R_{e/t},\ \tfrac{1}{3} R_{m/20}\right)\ \text{(cast steel)};\quad"
            r" f = \tfrac{2}{3} R_{e/t}\ \text{(aluminium)}",
        ],
    },
    "mechanical/V-1111": {
        "group": "vessel-basics",
        "slug": "v-1111-gb-allowable-stress",
        "guidance": (
            "Use this to see how a GB/T 150 allowable stress is derived, or to estimate one for a material "
            "outside the tables: it applies tensile over 2.7, yield over 1.5 and the rupture and creep "
            "criteria of GB/T 150.1 Table 1, and names the one that governs."
        ),
        "formulas_latex": [
            r"[\sigma]^t = \min\left(\frac{R_m}{2.7},\ \frac{R_{eL}}{1.5},\ \frac{R_{eL}^t}{1.5}\ \text{or}\ "
            r"0.9\,R_{p0.2}^t,\ \frac{R_D^t}{1.5},\ \frac{R_n^t}{1.0}\right)",
        ],
    },
    "mechanical/V-1115": {
        "group": "vessel-basics",
        "slug": "v-1115-gb-clad-plate-allowable",
        "guidance": (
            "Use this when a GB/T 150 vessel is made of clad plate and the cladding is to be counted in the "
            "strength: it gives the allowable stress to use with the total thickness of base and cladding."
        ),
        "formulas_latex": [
            r"[\sigma]^t = \dfrac{[\sigma]_1^t\,\delta_1 + [\sigma]_2^t\,\delta_2}{\delta_1 + \delta_2}",
            r"\delta_{eq} = \dfrac{[\sigma]^t(\delta_1 + \delta_2)}{[\sigma]_1^t}",
        ],
    },
    "mechanical/V-1118": {
        "group": "vessel-basics",
        "slug": "v-1118-plate-thickness-tolerance",
        "guidance": (
            "Use this to get the minus and plus thickness tolerance of an EN 10029 plate for the class "
            "ordered, so that the minus tolerance can be taken into the thickness chain of a shell or head."
        ),
        "formulas_latex": [
            r"t_{min} = t_n - c_1,\quad t_{max} = t_n + c_{+}",
        ],
    },
    "mechanical/V-1208": {
        "group": "vessel-basics",
        "slug": "v-1208-gb-low-temperature-stress",
        "guidance": (
            "Use this for a carbon or low-alloy steel part of a GB/T 150 vessel designed below −20 °C: it "
            "tells you whether the low-temperature low-stress condition applies and at which adjusted "
            "temperature the material is then chosen."
        ),
        "formulas_latex": [
            r"\sigma \le 50\ \text{MPa and}\ \sigma/[\sigma] \le 0.25\ \text{(membrane-governed)};\quad "
            r"p_c/[p_w] \le 0.25\ \text{(other parts)}",
            r"T_{dm} = T_d + 50\ ^\circ\text{C (post-weld heat treated)},\quad T_d + 40\ ^\circ\text{C (as "
            r"welded)}",
        ],
    },
    "mechanical/V-1211": {
        "group": "vessel-basics",
        "slug": "v-1211-depressuring-gas-temperature",
        "guidance": (
            "Use this when choosing the minimum design metal temperature of a gas vessel that can be blown "
            "down: it gives how cold the gas left inside can get, and with a Joule-Thomson coefficient how "
            "cold the gas is after the valve. Both are bounds on the gas, not the wall temperature."
        ),
        "formulas_latex": [
            r"T_{2s} = T_1\left(\frac{P_2}{P_1}\right)^{(k-1)/k}",
            r"T_{2h} = T_1 - \mu_{JT}\left(P_1 - P_2\right)",
        ],
    },
    "mechanical/V-1301": {
        "group": "vessel-basics",
        "slug": "v-1301-hydrostatic-test-pressure",
        "guidance": (
            "Use this for the minimum hydrostatic test pressure at the top of a vessel built to ASME VIII "
            "Division 1. Give the maximum allowable working pressure and the allowable stresses of the "
            "governing material at test and at design temperature. Add the water head to get the pressure "
            "at lower components, and check that no part is stressed beyond what the test allows."
        ),
        "formulas_latex": [
            r"LSR = \frac{S_t}{S_d}",
            r"P_T = 1.3\,P_{MAWP}\,LSR",
        ],
    },
    "mechanical/V-1302": {
        "group": "vessel-basics",
        "slug": "v-1302-pneumatic-test-pressure",
        "guidance": (
            "Use this for the minimum pneumatic test pressure of a vessel built to ASME VIII Division 1, "
            "where a hydrostatic test is not practical. A gas under pressure stores far more energy than "
            "water, so the test needs the staged pressurising and the safety distances the code and the "
            "site rules call for."
        ),
        "formulas_latex": [
            r"LSR = \frac{S_t}{S_d}",
            r"P_T = 1.1\,P_{MAWP}\,LSR",
        ],
    },
    "mechanical/V-1307": {
        "group": "vessel-basics",
        "slug": "v-1307-test-stress-check",
        "guidance": (
            "Use this before a pressure test at more than the standard test pressure, or when a tall vessel "
            "is tested full of water: list each cylinder and sphere with its liquid head in the test "
            "position, and it shows which one comes closest to the GB/T 150.1 test stress limit and the "
            "highest test pressure they all allow."
        ),
        "formulas_latex": [
            r"\sigma_T = \frac{(p_T + p_h)(D_i + \delta_e)}{2\,\delta_e}\ \text{(cylinder)},\qquad \sigma_T = "
            r"\frac{(p_T + p_h)(D_i + \delta_e)}{4\,\delta_e}\ \text{(sphere)}",
            r"\sigma_T \le 0.9\,R_{eL}\,\varphi\ \text{(hydraulic)},\qquad \sigma_T \le 0.8\,R_{eL}\,\varphi\ "
            r"\text{(pneumatic)}",
            r"p_{T,max} = \min\left(\frac{\sigma_{lim}\,m\,\delta_e}{D_i + \delta_e} - p_h\right)",
        ],
    },
    "mechanical/V-1308": {
        "group": "vessel-basics",
        "slug": "v-1308-leak-test-pressure",
        "guidance": (
            "Use this when writing the test requirements of a GB/T 150 vessel: it tells whether the standard "
            "calls for a leak test after the pressure test and gives the gas tightness test pressure."
        ),
        "formulas_latex": [
            r"p_L = p",
        ],
    },
    "mechanical/V-1311": {
        "group": "vessel-basics",
        "slug": "v-1311-vessel-mawp-summary",
        "guidance": (
            "Use this after the component calculations to find the MAWP that goes on the nameplate: list the "
            "MAWP of each shell, head, nozzle and flange with the liquid head at its location. It returns the "
            "lowest value at the top of the vessel and tells you which component limits it."
        ),
        "formulas_latex": [
            r"MAWP = \min_i\left(MAWP_i - p_{h,i}\right)",
        ],
    },
    "mechanical/V-1312": {
        "group": "vessel-basics",
        "slug": "v-1312-gb-proof-burst-test",
        "guidance": (
            "Use this when a vessel or pressure part cannot be calculated by the design rules and a proof "
            "burst test to GB/T 150.1 annex C is made instead: from the burst or stop pressure it gives the "
            "maximum allowable working pressure, corrected for material strength, joint efficiency, corrosion "
            "allowance and design temperature."
        ),
        "formulas_latex": [
            r"p'' = \dfrac{p_b\,R_m\,\varphi}{4\,R_{mave}}\ \text{(specimens tested)};\quad p'' = "
            r"\dfrac{p_b\,R_m\,\varphi}{4\,R_{mh}}\ \text{(otherwise)}",
            r"p' = p''\left(\dfrac{t_{min} - C_2}{t_{min}}\right)^n;\quad n = 1\ \text{(membrane)},\ 2\ "
            r"\text{(bending)}",
            r"p_{max} = p'\,\dfrac{[\sigma]^t}{[\sigma]^T}",
            r"p_{T,max} = 1.25\,p",
        ],
    },
    "mechanical/V-1313": {
        "group": "vessel-basics",
        "slug": "v-1313-overpressure-set-limits",
        "guidance": (
            "Use this when setting relief devices on a vessel built to ASME rules: from the MAWP it gives the "
            "highest pressure allowed during relief and the highest set pressures for a single device, "
            "several devices or the fire case, and the overpressure left for a device at your set pressure."
        ),
        "formulas_latex": [
            r"P_{max} = MAWP + \max\left(a\,MAWP,\ \Delta P_{min}\right),\qquad a = 0.10,\ 0.16,\ 0.21",
            r"\Delta P_{min} = 3\ \text{psi (single)},\ 4\ \text{psi (multiple)}",
            r"P_{s1} = MAWP,\qquad P_{s2} = 1.05\,MAWP\ \text{(multiple)},\ 1.10\,MAWP\ \text{(fire)}",
        ],
    },
    "mechanical/V-1314": {
        "group": "vessel-basics",
        "slug": "v-1314-corrosion-remaining-life",
        "guidance": (
            "Use this after a thickness survey of a vessel in service: from two readings and the required "
            "thickness it gives the corrosion rate, the years left before the required thickness is reached "
            "and the longest interval to the next inspection by the half-life rule."
        ),
        "formulas_latex": [
            r"CR_s = \frac{t_p - t_a}{\Delta\tau},\qquad CR_l = \frac{t_0 - t_a}{\tau}",
            r"RL = \frac{t_a - t_r}{CR}",
            r"I = \min\left(\frac{RL}{2},\ 10\right)\qquad (RL < 4:\ I = \min(RL,\ 2))",
        ],
    },
    "mechanical/V-2001": {
        "group": "vessel-shells",
        "slug": "v-2001-membrane-stress-shells",
        "guidance": (
            "Use this to see what stress a pressure produces in a thin shell, before or beside a code "
            "calculation: a cylinder, a sphere, a cone at a given section, or any point of a head from its two "
            "radii of curvature. It is theory, not a code check, and it does not hold near junctions, nozzles "
            "and supports."
        ),
        "formulas_latex": [
            r"\sigma_\varphi = \frac{P\,r_\theta}{2\,t}",
            r"\sigma_\theta = \frac{P\,r_\theta}{t}\left(1 - \frac{r_\theta}{2\,r_\varphi}\right)",
            r"\text{cylinder: } r_\theta = r,\ r_\varphi = \infty;\quad \text{sphere: } r_\theta = r_\varphi = r;"
            r"\quad \text{cone: } r_\theta = \frac{r}{\cos\alpha},\ r_\varphi = \infty",
            r"\sigma_e = \sqrt{\sigma_\theta^2 - \sigma_\theta\,\sigma_\varphi + \sigma_\varphi^2}",
        ],
    },
    "mechanical/V-2002": {
        "group": "vessel-shells",
        "slug": "v-2002-asme-cylinder-thickness",
        "guidance": (
            "Use this for a cylindrical shell course of a vessel designed to ASME VIII Division 1. Give the "
            "design pressure at that course, the diameter, the allowable stress at temperature and the joint "
            "efficiency of the long seams. Add the nominal thickness to get the pressure the course allows "
            "when corroded. Wind, weight and support loads need their own checks."
        ),
        "formulas_latex": [
            r"t_c = \frac{P\,R}{S\,E - 0.6\,P} \quad\text{or}\quad t_c = \frac{P\,R_o}{S\,E + 0.4\,P}",
            r"t_l = \frac{P\,R}{2\,S\,E_c + 0.4\,P} \quad\text{or}\quad t_l = \frac{P\,R_o}{2\,S\,E_c + 1.4\,P}",
            r"t = \max(t_c,\ t_l),\quad t_m = t + c",
            r"P_{\max} = \frac{S\,E\,t}{R + 0.6\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2003": {
        "group": "vessel-shells",
        "slug": "v-2003-asme-sphere-thickness",
        "guidance": (
            "Use this for a spherical vessel or a spherical shell section designed to ASME VIII Division 1. "
            "A sphere needs about half the thickness of a cylinder of the same diameter. For a storage sphere "
            "add the liquid head to the pressure for the lower zones."
        ),
        "formulas_latex": [
            r"t = \frac{P\,R}{2\,S\,E - 0.2\,P} \quad\text{or}\quad t = \frac{P\,R_o}{2\,S\,E + 0.8\,P}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{R + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2004": {
        "group": "vessel-shells",
        "slug": "v-2004-asme-thick-shells",
        "guidance": (
            "Use this when the pressure is above the range of the ordinary shell formulas: above 0.385 S·E "
            "for a cylinder or 0.665 S·E for a sphere, where the wall is no longer thin. The formulas keep "
            "the elastic stress at the bore within S·E. Below those limits use the thin-shell calculations, "
            "which are the code formulas there."
        ),
        "formulas_latex": [
            r"Z = \frac{S\,E + P}{S\,E - P},\quad t = R\left(\sqrt{Z} - 1\right) = R_o\,\frac{\sqrt{Z} - 1}{\sqrt{Z}}",
            r"Z = \frac{P}{S\,E_c} + 1,\quad t_l = R\left(\sqrt{Z} - 1\right)",
            r"Y = \frac{2\,(S\,E + P)}{2\,S\,E - P},\quad t = R\left(Y^{1/3} - 1\right) = R_o\,\frac{Y^{1/3} - 1}{Y^{1/3}}",
            r"P_{\max} = S\,E\,\frac{Z - 1}{Z + 1},\ Z = \left(\frac{R_o}{R}\right)^2 \quad\text{or}\quad "
            r"P_{\max} = 2\,S\,E\,\frac{Y - 1}{Y + 2},\ Y = \left(\frac{R_o}{R}\right)^3",
            r"t_m = t + c",
        ],
    },
    "mechanical/V-2005": {
        "group": "vessel-shells",
        "slug": "v-2005-division-2-shells",
        "guidance": (
            "Use this for the wall thickness of a cylinder or sphere under internal pressure when the vessel "
            "is built to ASME VIII-2: it applies the exponential design-by-rule formulas and gives the "
            "maximum allowable pressure of the plate you chose."
        ),
        "formulas_latex": [
            r"t = \frac{D}{2}\left(e^{P/(S E)} - 1\right)",
            r"t = \frac{D}{2}\left(e^{0.5 P/(S E)} - 1\right)",
            r"P_{max} = S E \ln\frac{D_o}{D}\ \text{(cylinder)},\qquad P_{max} = 2\,S E \ln\frac{D_o}{D}\ "
            r"\text{(sphere)}",
        ],
    },
    "mechanical/V-2006": {
        "group": "vessel-shells",
        "slug": "v-2006-en-shell-thickness",
        "guidance": (
            "Use this for the wall thickness of a cylinder or sphere under internal pressure to EN 13445-3: "
            "it applies clauses 7.4.2 and 7.4.3 with the nominal design stress and joint coefficient, and "
            "gives the maximum pressure of the plate you chose."
        ),
        "formulas_latex": [
            r"e = \frac{P D_i}{2 f z - P}\quad \text{or}\quad e = \frac{P D_e}{2 f z + P}",
            r"e = \frac{P D_i}{4 f z - P}\quad \text{or}\quad e = \frac{P D_e}{4 f z + P}",
            r"P_{max} = \frac{2 f z\,e_a}{D_m}\ \text{(cylinder)},\qquad P_{max} = \frac{4 f z\,e_a}{D_m}\ "
            r"\text{(sphere)}",
        ],
    },
    "mechanical/V-2007": {
        "group": "vessel-shells",
        "slug": "v-2007-gb-shell-thickness",
        "guidance": (
            "Use this for the calculated thickness of a cylinder or sphere under internal pressure to GB/T "
            "150.3: it applies the chapter 3 formulas with the allowable stress and welded joint coefficient, "
            "and gives the maximum allowable working pressure of the plate you chose."
        ),
        "formulas_latex": [
            r"\delta = \frac{p_c D_i}{2[\sigma]^t\phi - p_c}\quad \text{or}\quad \delta = \frac{p_c "
            r"D_o}{2[\sigma]^t\phi + p_c}",
            r"\delta = \frac{p_c D_i}{4[\sigma]^t\phi - p_c}\quad \text{or}\quad \delta = \frac{p_c "
            r"D_o}{4[\sigma]^t\phi + p_c}",
            r"[p_w] = \frac{2\,\delta_e [\sigma]^t\phi}{D_i + \delta_e}\ \text{(cylinder)},\qquad [p_w] = "
            r"\frac{4\,\delta_e [\sigma]^t\phi}{D_i + \delta_e}\ \text{(sphere)}",
        ],
    },
    "mechanical/V-2008": {
        "group": "vessel-shells",
        "slug": "v-2008-ad2000-shell-thickness",
        "guidance": (
            "Use this for the wall thickness of a cylinder or sphere under internal pressure to AD "
            "2000-Merkblatt B 1: it applies the formulas with the design strength over safety factor and the "
            "weld factor, and gives the maximum pressure of the plate you chose."
        ),
        "formulas_latex": [
            r"s = \frac{D_a\,p}{2\,(K/S)\,v + p}",
            r"s = \frac{D_a\,p}{4\,(K/S)\,v + p}",
            r"p_{max} = \frac{2\,(K/S)\,v\,s}{D_a - s}\ \text{(cylinder)},\qquad p_{max} = "
            r"\frac{4\,(K/S)\,v\,s}{D_a - s}\ \text{(sphere)}",
        ],
    },
    "mechanical/V-2009": {
        "group": "vessel-shells",
        "slug": "v-2009-pd5500-shell-thickness",
        "guidance": (
            "Use this for the wall thickness of a cylinder or sphere under internal pressure to PD 5500: it "
            "applies the section 3.5.1 formulas with the design strength, and gives the maximum pressure of "
            "the plate you chose."
        ),
        "formulas_latex": [
            r"e = \frac{p D_i}{2 f - p}\quad \text{or}\quad e = \frac{p D_o}{2 f + p}",
            r"e = \frac{p D_i}{4 f - 1.2\,p}\quad \text{or}\quad e = \frac{p D_o}{4 f + 0.8\,p}",
            r"p_{max} = \frac{2 f e}{D_i + e}\ \text{(cylinder)},\qquad p_{max} = \frac{4 f e}{D_i + 1.2\,e}\ "
            r"\text{(sphere)}",
        ],
    },
    "mechanical/V-2010": {
        "group": "vessel-shells",
        "slug": "v-2010-code-thickness-comparison",
        "guidance": (
            "Use this to see how much the required wall thickness of the same cylinder or sphere differs "
            "between ASME VIII-1, ASME VIII-2, EN 13445-3, GB/T 150.3, AD 2000 and PD 5500: enter the "
            "allowable stress each code gives for your material and it lists the thickness by code and the "
            "spread."
        ),
        "formulas_latex": [
            r"e = \frac{P D_i}{m f E - a P},\qquad m = 2\ \text{(cylinder) or}\ 4\ \text{(sphere)}",
            r"t = \frac{D_i}{2}\left(e^{P/(S E)} - 1\right)",
            r"\Delta = \frac{t_{max}}{t_{min}} - 1",
        ],
    },
    "mechanical/V-2011": {
        "group": "vessel-shells",
        "slug": "v-2011-shell-longitudinal-stress",
        "guidance": (
            "Use this at any cross section of a column, a tall vessel or a horizontal vessel between saddles: "
            "it adds the longitudinal stresses from pressure, weight and the wind, earthquake or saddle "
            "moment on both sides of the shell. Run it for each load case, with and without pressure."
        ),
        "formulas_latex": [
            r"\sigma_P = \frac{P\,D_m}{4\,t},\qquad \sigma_W = \frac{W}{\pi\,D_m\,t},\qquad \sigma_M = "
            r"\frac{4\,M}{\pi\,D_m^2\,t},\qquad D_m = D + t",
            r"\sigma_t = \sigma_P + \sigma_W + \sigma_M,\qquad \sigma_c = \sigma_P + \sigma_W - \sigma_M",
        ],
    },
    "mechanical/V-2012": {
        "group": "vessel-shells",
        "slug": "v-2012-pipe-shell-undertolerance",
        "guidance": (
            "Use this when a shell or nozzle neck is made from pipe: pipe can be thinner than its nominal "
            "wall by the mill tolerance, so the nominal wall must be chosen larger. Give the required "
            "thickness, the corrosion allowance and the under-tolerance of the pipe specification."
        ),
        "formulas_latex": [
            r"t_{nom,min} = \frac{t_r + c}{1 - u}",
            r"t_{min} = t_{nom}\,(1 - u),\qquad t_a = t_{min} - c",
        ],
    },
    "mechanical/V-2013": {
        "group": "vessel-shells",
        "slug": "v-2013-unequal-thickness-taper",
        "guidance": (
            "Use this where a thicker head or shell course is butt welded to a thinner one: it tells you "
            "whether the thickness difference needs a tapered transition under ASME VIII-1 or GB/T 150.4 and "
            "how long the taper must be."
        ),
        "formulas_latex": [
            r"\Delta t = t_1 - t_2,\qquad y = \Delta t\ \text{or}\ \frac{\Delta t}{2}",
            r"\Delta t_{lim} = \min\left(\frac{t_2}{4},\ 3.2\right)\ \text{(ASME)};\qquad \Delta t_{lim} = 3\ "
            r"(t_2 \le 10),\ \min(0.3\,t_2,\ 5)\ (t_2 > 10)\ \text{(GB)}",
            r"L = n\,y,\qquad n \ge 3",
        ],
    },
    "mechanical/V-2014": {
        "group": "vessel-shells",
        "slug": "v-2014-edge-bending-discontinuity",
        "guidance": (
            "Use this to estimate the local bending stresses where a cylinder meets a hemispherical head or a "
            "thicker or thinner course, and how far from the junction they reach. Use it to place welds, "
            "nozzles and attachments outside the affected zone and to supply the secondary stress for a "
            "stress categorisation. It is shell theory, not a code check."
        ),
        "formulas_latex": [
            r"\beta = \frac{[3\,(1-\nu^2)]^{1/4}}{\sqrt{R\,t}},\qquad D = \frac{E\,t^3}{12\,(1-\nu^2)},\qquad "
            r"l_d = \frac{\pi}{\beta}",
            r"w_i(x) = e^{-\beta_i x}\left(A_i\cos\beta_i x + B_i\sin\beta_i x\right)",
            r"\delta_{cyl} = \frac{P R^2}{E\,t}\left(1-\frac{\nu}{2}\right),\qquad \delta_{sph} = \frac{P "
            r"R^2\,(1-\nu)}{2\,E\,t}",
            r"A_i,\ B_i:\ \text{equal } w,\ w',\ D\,w'',\ D\,w''' \text{ at the junction}",
            r"\sigma_x = \sigma_{x,m} \pm \frac{6\,D\,|w''|}{t^2},\qquad \sigma_\theta = \sigma_{\theta,m} + "
            r"\frac{E\,w}{R} \pm \nu\,\frac{6\,D\,|w''|}{t^2}",
        ],
    },
    "mechanical/V-2015": {
        "group": "vessel-shells",
        "slug": "v-2015-radial-growth-volume",
        "guidance": (
            "Use this to find how much a shell grows under pressure: for clearances to platforms, insulation "
            "and internals, for comparing a strain gauge or a diameter measurement during a pressure test "
            "with the expected value, and for the extra liquid the shell takes up when pressurised."
        ),
        "formulas_latex": [
            r"\text{cylinder: } \varepsilon_\theta = \frac{P R}{E\,t}\left(1-\frac{\nu}{2}\right),\qquad "
            r"\varepsilon_x = \frac{P R\,(1-2\nu)}{2\,E\,t}",
            r"\text{sphere: } \varepsilon = \frac{P R\,(1-\nu)}{2\,E\,t}",
            r"\delta = \varepsilon_\theta R,\qquad \Delta D = 2\,\delta,\qquad \Delta L = \varepsilon_x L",
            r"\frac{\Delta V}{V} = 2\,\varepsilon_\theta + \varepsilon_x \ \text{(cylinder)},\qquad "
            r"3\,\varepsilon \ \text{(sphere)}",
        ],
    },
    "mechanical/V-2016": {
        "group": "vessel-shells",
        "slug": "v-2016-wall-thermal-stress",
        "guidance": (
            "Use this when heat flows steadily through a vessel or pipe wall, as in a heated or jacketed "
            "vessel, a furnace tube or a cryogenic line: it gives the thermal stress at both surfaces from "
            "the two metal surface temperatures. Add it to the pressure stress as a secondary stress. For "
            "start-up and thermal shock the transient stress is higher."
        ),
        "formulas_latex": [
            r"\sigma_{thin} = \frac{E\,\alpha\,(T_i - T_o)}{2\,(1-\nu)},\qquad K = \frac{D_i + 2\,t}{D_i}",
            r"\text{cylinder: } \sigma_i = \frac{\sigma_{thin}}{\ln K}\left[1 - \frac{2K^2\ln "
            r"K}{K^2-1}\right],\quad \sigma_o = \frac{\sigma_{thin}}{\ln K}\left[1 - \frac{2\ln "
            r"K}{K^2-1}\right]",
            r"\text{sphere: } \sigma_i = -\sigma_{thin}\,\frac{K\,(K-1)(1+2K)}{K^3-1},\quad \sigma_o = "
            r"\sigma_{thin}\,\frac{(K-1)(2+K)}{K^3-1}",
        ],
    },
    "mechanical/V-2101": {
        "group": "vessel-shells",
        "slug": "v-2101-ellipsoidal-head-thickness",
        "guidance": (
            "Use this for an ellipsoidal head of a vessel designed to ASME VIII Division 1. Leave the depth "
            "out for the standard 2:1 head, which needs about the thickness of the shell it closes; give the "
            "depth for a deeper or shallower head. The thickness is the minimum after forming."
        ),
        "formulas_latex": [
            r"K = \frac{1}{6}\left[2 + \left(\frac{D}{2\,h}\right)^2\right]",
            r"t = \frac{P\,D\,K}{2\,S\,E - 0.2\,P} \quad\text{or}\quad t = \frac{P\,D_o\,K}{2\,S\,E + 2\,P\,(K - 0.1)}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{K\,D + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2102": {
        "group": "vessel-shells",
        "slug": "v-2102-torispherical-head-thickness",
        "guidance": (
            "Use this for a torispherical (flanged and dished) head of a vessel designed to ASME VIII "
            "Division 1. Give the inside crown and knuckle radii; the standard head has a crown radius equal "
            "to the skirt diameter and a knuckle of 6 % of it, and needs about 1.77 times the thickness of "
            "the shell. A larger knuckle radius lowers the thickness."
        ),
        "formulas_latex": [
            r"M = \frac{1}{4}\left(3 + \sqrt{\frac{L}{r}}\right)",
            r"t = \frac{P\,L\,M}{2\,S\,E - 0.2\,P}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{L\,M + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2103": {
        "group": "vessel-shells",
        "slug": "v-2103-hemispherical-head-thickness",
        "guidance": (
            "Use this for a hemispherical head of a vessel designed to ASME VIII Division 1. It needs about "
            "half the thickness of the shell, which is why it is used at high pressure and large diameter "
            "despite the cost of forming."
        ),
        "formulas_latex": [
            r"t = \frac{P\,R}{2\,S\,E - 0.2\,P} \quad\text{or}\quad t = \frac{P\,R_o}{2\,S\,E + 0.8\,P}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{R + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2108": {
        "group": "vessel-shells",
        "slug": "v-2108-gb-formed-heads",
        "guidance": (
            "Use this to size an ellipsoidal or torispherical head of a GB/T 150 vessel for internal "
            "pressure, including the 2024 edition's check whether a thin head may buckle in the knuckle."
        ),
        "formulas_latex": [
            r"\delta_c = \dfrac{K p_c D_i}{2[\sigma]^t\phi - 0.5 p_c},\quad K = \dfrac{1}{6}\left[2 + "
            r"\left(\dfrac{D_i}{2 h_i}\right)^2\right]\quad \text{(ellipsoidal)}",
            r"\delta_c = \dfrac{M p_c R_i}{2[\sigma]^t\phi - 0.5 p_c},\quad M = \dfrac{1}{4}\left(3 + "
            r"\sqrt{\dfrac{R_i}{r}}\right)\quad \text{(torispherical)}",
            r"\dfrac{D_i}{2 h_i} \ge 1640\left(\dfrac{D_i}{\delta_e}\right)^{-1.414} + 1.48\quad "
            r"\text{or}\quad \dfrac{R_i}{r} \ge 4.6\times10^{5}\left(\dfrac{D_i}{\delta_e}\right)^{-2.1} + "
            r"2.17",
            r"\delta_b = D_i\left[\dfrac{p_c}{23 R_{eL}^t}\left(\dfrac{D_i}{2 "
            r"h_i}\right)^{1.93}\right]^{0.77}\quad \text{or}\quad \delta_b \ge 0.0015\,D_i\ "
            r"\left(\tfrac{D_i}{2 h_i} \le 2\right),\ 0.0030\,D_i",
            r"\delta_b = D_i\left[\dfrac{p_c}{120 "
            r"R_{eL}^t}\,\dfrac{(R_i/D_i)^{1.32}}{(r/D_i)^{0.47}}\right]^{0.6}\quad \text{or}\quad \delta_b "
            r"\ge 0.0015\,D_i\ \left(\tfrac{R_i}{r} \le 5.5\right),\ 0.0030\,D_i",
            r"[p_w] = \dfrac{2[\sigma]^t\phi\,\delta_{eh}}{K D_i + 0.5\,\delta_{eh}}\quad \text{or}\quad "
            r"\dfrac{2[\sigma]^t\phi\,\delta_{eh}}{M R_i + 0.5\,\delta_{eh}}",
            r"[p_w] \le 23 R_{eL}^t\left(\dfrac{\delta_{eh}}{D_i}\right)^{1.29}\left(\dfrac{D_i}{2 "
            r"h_i}\right)^{-1.93}\quad \text{or}\quad 120 "
            r"R_{eL}^t\left(\dfrac{\delta_{eh}}{D_i}\right)^{1.67}\left(\dfrac{R_i}{D_i}\right)^{-1.32}\left(\dfrac{r}{D_i}\right)^{0.47}",
        ],
    },
    "mechanical/V-2109": {
        "group": "vessel-shells",
        "slug": "v-2109-gb-spherical-cap-head",
        "guidance": (
            "Use this for a spherical cap head welded straight to the cylinder, as an end head or between two "
            "chambers, to get the cap thickness and the thickness and length of the reinforced edge once Q is "
            "read from the standard."
        ),
        "formulas_latex": [
            r"\delta_h = \dfrac{2 p_c R_i}{4[\sigma]^t\phi - p_c}",
            r"\delta = \dfrac{p_c D_i}{2[\sigma]_c^t\phi - p_c};\quad \delta = 0.001\,D_i\ \text{where}\ "
            r"2\delta/D_i < 0.002",
            r"\delta_r = Q\,\delta,\quad L_{min} = \sqrt{2 D_i \delta_r}",
        ],
    },
    "mechanical/V-2201": {
        "group": "vessel-shells",
        "slug": "v-2201-conical-shell-thickness",
        "guidance": (
            "Use this for a conical head, a conical bottom or a conical transition between two shell "
            "diameters in a vessel designed to ASME VIII Division 1, when half the apex angle is 30° or less. "
            "Give the diameter at the large end. The junctions with the cylinders need a separate "
            "reinforcement check."
        ),
        "formulas_latex": [
            r"t = \frac{P\,D}{2\cos\alpha\,(S\,E - 0.6\,P)} \quad\text{or}\quad "
            r"t = \frac{P\,D_o}{2\cos\alpha\,(S\,E + 0.4\,P)}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t\cos\alpha}{D + 1.2\,t\cos\alpha},\quad " + _PMAX,
        ],
    },
    "mechanical/V-1003": {
        "group": "vessel-basics",
        "slug": "v-1003-vessel-thickness-chain",
        "guidance": (
            "Use this after a strength formula has given the required thickness, to find the plate to order, "
            "or to find what an existing plate leaves for the strength check. Give the corrosion allowance "
            "and the undertolerance of the plate standard; add a forming allowance for heads. Give a rounding "
            "step to pick the next plate thickness, or a nominal thickness to check."
        ),
        "formulas_latex": [
            r"\delta_d = \delta + C_2",
            r"\delta_{min} = \delta_d + C_1 + C_3",
            r"\delta_n = \Delta\left\lceil\frac{\delta_{min}}{\Delta}\right\rceil",
            r"\delta_e = \delta_n - C_1 - C_2 - C_3",
        ],
    },
    "mechanical/V-1014": {
        "group": "vessel-basics",
        "slug": "v-1014-sphere-partial-volume",
        "guidance": (
            "Use this for the contents of a storage sphere or spherical vessel at a given level, or for the "
            "level at which a required volume is reached. The level is measured from the lowest point inside. "
            "The wetted area is the surface in contact with the liquid, as used for heat input in a fire case."
        ),
        "formulas_latex": [
            r"V = \frac{\pi\,h^2\,(3\,R - h)}{3},\quad R = \frac{D}{2}",
            r"V_t = \tfrac{4}{3}\,\pi\,R^3,\quad f = \frac{V}{V_t}",
            r"A_w = 2\,\pi\,R\,h",
        ],
    },
    "mechanical/V-1015": {
        "group": "vessel-basics",
        "slug": "v-1015-shell-head-mass",
        "guidance": (
            "Use this for the mass of one shell course, head or cone for a weight estimate, a lifting plan "
            "or a material order, and for the size of plate it is made from. Give inside dimensions and the "
            "nominal thickness. The head blank is a starting figure; the head maker adds the trimming "
            "allowance."
        ),
        "formulas_latex": [
            r"m = \rho\,t\,A_m",
            r"A_m = \pi\,(D + t)\,L,\quad l_d = \pi\,(D + t)",
            r"D_b = \sqrt{\frac{4\,A_m}{\pi}}",
            r"A_m = \pi\,(R_m + r_m)\,s,\quad R_s = \frac{R_m}{\sin\alpha},\ r_s = \frac{r_m}{\sin\alpha},\ "
            r"\theta = 360^\circ\sin\alpha",
        ],
    },
    "mechanical/V-1309": {
        "group": "vessel-basics",
        "slug": "v-1309-component-mawp",
        "guidance": (
            "Use this to rate an existing or chosen component: what pressure at the top of the vessel does "
            "its thickness allow, corroded and at design temperature. Run it for each shell course and head; "
            "the lowest value, together with flanges and nozzles, is the MAWP of the vessel."
        ),
        "formulas_latex": [
            r"P_a = \frac{S\,E\,t}{R + 0.6\,t}",
            r"P_a = \frac{2\,S\,E\,t}{R + 0.2\,t}",
            r"P_a = \frac{2\,S\,E\,t}{K\,D + 0.2\,t},\quad K = \frac{1}{6}\left[2 + \left(\frac{D}{2\,h}\right)^2\right]",
            r"P_a = \frac{2\,S\,E\,t}{L\,M + 0.2\,t},\quad M = \frac{1}{4}\left(3 + \sqrt{\frac{L}{r}}\right)",
            r"P_a = \frac{2\,S\,E\,t\cos\alpha}{D + 1.2\,t\cos\alpha}",
            r"t = t_n - c,\quad P_{MAWP} = P_a - P_s",
        ],
    },
    "mechanical/V-1310": {
        "group": "vessel-basics",
        "slug": "v-1310-component-map-new-cold",
        "guidance": (
            "Use this for the pressure a component allows when new and at ambient temperature, with its full "
            "thickness. The lowest value over the vessel is the MAP, which the code allows as the basis of "
            "the hydrostatic test instead of the MAWP. Enter the allowable stress at ambient temperature."
        ),
        "formulas_latex": [
            r"P_a = \frac{S\,E\,t}{R + 0.6\,t}",
            r"P_a = \frac{2\,S\,E\,t}{R + 0.2\,t}",
            r"P_a = \frac{2\,S\,E\,t}{K\,D + 0.2\,t},\quad K = \frac{1}{6}\left[2 + \left(\frac{D}{2\,h}\right)^2\right]",
            r"P_a = \frac{2\,S\,E\,t}{L\,M + 0.2\,t},\quad M = \frac{1}{4}\left(3 + \sqrt{\frac{L}{r}}\right)",
            r"P_a = \frac{2\,S\,E\,t\cos\alpha}{D + 1.2\,t\cos\alpha}",
        ],
    },
    "mechanical/V-2207": {
        "group": "vessel-shells",
        "slug": "v-2207-gb-conical-shell",
        "guidance": (
            "Use this to size a cone or reducer of a GB/T 150 vessel for internal pressure: the cone itself, "
            "a large end with a knuckle, and the thicker sections at the large and small junctions once Q is "
            "read from the standard."
        ),
        "formulas_latex": [
            r"\delta_c = \dfrac{p_c D_{iL}}{2[\sigma]^t\phi - p_c}\cdot\dfrac{1}{\cos\alpha}",
            r"\delta_r = \max(Q\,\delta,\ \delta_c,\ 0.0015\,D_i),\quad \delta = \dfrac{p_c D_i}{2[\sigma]^t\phi - p_c}",
            r"\delta_r = \max\left[\dfrac{K p_c D_{iL}}{2[\sigma]^t\phi - 0.5 p_c},\ \dfrac{f p_c "
            r"D_{iL}}{[\sigma]^t\phi - 0.5 p_c}\right]",
            r"f = \dfrac{1 - \dfrac{2r}{D_{iL}}(1 - \cos\alpha)}{2\cos\alpha},\quad K = \dfrac{f}{4}\left(3 + "
            r"\sqrt{\dfrac{f D_{iL}}{r}}\right)",
            r"L_1 = \sqrt{\dfrac{2 D_i \delta_r}{\cos\alpha}},\quad L = \sqrt{2 D_i \delta_r}",
        ],
    },
    "mechanical/V-2208": {
        "group": "vessel-shells",
        "slug": "v-2208-gb-forged-reducing-head",
        "guidance": (
            "Use this to check a forged reducing closure head, the thick end of a high-pressure vessel that "
            "necks in to a small bolted opening, to GB/T 150.3: it gives the bending moment on the section "
            "through the axis, the section modulus and the bending stress against 0.8 times the allowable "
            "stress. Work out the centroid and second moment of the section from its simple parts first. A "
            "conical reducer is checked with the cone calculations."
        ),
        "formulas_latex": [
            r"F_D = \dfrac{\pi}{4} D_i^2 p_c;\quad F = \dfrac{\pi}{4} D_G^2 p_c;\quad F_p = 2\pi D_G\,"
            r" b\, m\, p_c;\quad L_o = L_c - L_n",
            r"M = \dfrac{1}{2\pi}\left[\left(\delta_e + \dfrac{D_i}{3}\right) F_D - \left(D_b - "
            r"\dfrac{2 D_G}{3}\right) F - (D_b - D_G) F_p\right] - p_c A_n L_o",
            r"I = 2 I_s;\quad Z = \dfrac{I}{L_c}\ (L_c \ge H/2),\quad \dfrac{I}{H - L_c}\ (L_c < H/2)",
            r"\sigma_m = \dfrac{|M|}{Z} \le 0.8\,[\sigma]^t",
        ],
    },
    "mechanical/V-2211": {
        "group": "vessel-shells",
        "slug": "v-2211-gb-eccentric-cone",
        "guidance": (
            "Use this for an eccentric reducer between two parallel cylinders of a GB/T 150 vessel: it finds "
            "the largest angle from the offset and length and sizes the cone and both junctions at that "
            "angle."
        ),
        "formulas_latex": [
            r"\tan\alpha_1 = \dfrac{(D_{iL} - D_{is})/2 + L}{H},\quad \tan\alpha_2 = \dfrac{(D_{iL} - "
            r"D_{is})/2 - L}{H}",
            r"\delta = \max(\delta_c,\ \delta_{rL},\ \delta_{rs})\ \text{at}\ \alpha = \alpha_1",
        ],
    },
    "mechanical/V-2212": {
        "group": "vessel-shells",
        "slug": "v-2212-cone-development-mass",
        "guidance": (
            "Use this to lay out the plate for a conical head, a hopper bottom or a reducer between two shell "
            "diameters: it gives the two radii and the angle of the flat sector, the width of plate it needs, "
            "and the mass. Work with mid-thickness diameters."
        ),
        "formulas_latex": [
            r"s = \sqrt{H^2 + \left(\frac{D_1 - D_2}{2}\right)^2},\qquad \tan\alpha = \frac{D_1 - D_2}{2\,H}",
            r"R_1 = \frac{s\,D_1}{D_1 - D_2},\qquad R_2 = R_1 - s",
            r"\theta = 360^\circ\,\frac{D_1/2}{R_1},\qquad c = 2\,R_1\sin\frac{\theta}{2}",
            r"A = \frac{\pi\,(D_1 + D_2)\,s}{2},\qquad m = A\,t\,\rho",
        ],
    },
    "mechanical/V-2301": {
        "group": "vessel-flat-covers",
        "slug": "v-2301-flat-head-thickness",
        "guidance": (
            "Use this for a circular flat head welded to or forged with the shell of a vessel designed to "
            "ASME VIII Division 1. Take the factor C and the diameter d from the sketch of Figure UG-34 that "
            "matches the attachment; there is no default. A flat head is several times thicker than a formed "
            "head for the same pressure, so it suits small diameters and low pressures."
        ),
        "formulas_latex": [
            r"t = d\sqrt{\frac{C\,P}{S\,E}}",
            r"t_m = t + c",
            r"P_{\max} = \frac{S\,E}{C}\left(\frac{t}{d}\right)^2,\quad t = t_n - c",
        ],
    },
    "mechanical/V-2302": {
        "group": "vessel-flat-covers",
        "slug": "v-2302-bolted-flat-cover",
        "guidance": (
            "Use this for a blind flange or bolted flat cover of a vessel designed to ASME VIII Division 1. "
            "The bolts bend the cover about the gasket, so the bolt loads and the gasket moment arm from the "
            "flange design are needed. Both the operating condition and gasket seating are checked and the "
            "thicker result governs."
        ),
        "formulas_latex": [
            r"t_o = d\sqrt{\frac{0.3\,P}{S\,E} + \frac{1.9\,W_o\,h_G}{S\,E\,d^3}}",
            r"t_g = d\sqrt{\frac{1.9\,W_g\,h_G}{S_a\,E\,d^3}}",
            r"t = \max(t_o,\ t_g),\quad t_m = t + c",
        ],
    },
    "mechanical/V-2308": {
        "group": "vessel-flat-covers",
        "slug": "v-2308-gb-flat-cover",
        "guidance": (
            "Use this to size a welded or bolted flat cover of a GB/T 150 vessel, circular or not, from the "
            "structural factor K of its attachment; for a cover bolted with a gasket it checks operation and "
            "gasket seating."
        ),
        "formulas_latex": [
            r"\delta_p = D_c\sqrt{\dfrac{K p_c}{[\sigma]^t\phi}}",
            r"\delta_p = a\sqrt{\dfrac{K Z p_c}{[\sigma]^t\phi}},\quad Z = 3.4 - 2.4\,\dfrac{a}{b} \le 2.5",
            r"K = 0.3 + \dfrac{1.78\,W L_G}{p_c D_c^3}\ \text{(operation)},\quad K = \dfrac{1.78\,W L_G}{p_c "
            r"D_c^3}\ \text{(seating)}",
            r"K = 0.3 Z + \dfrac{6\,W L_G}{p_c L a^2}\ \text{(operation)},\quad K = \dfrac{6\,W L_G}{p_c L "
            r"a^2}\ \text{(seating)}",
        ],
    },
    "mechanical/V-2311": {
        "group": "vessel-flat-covers",
        "slug": "v-2311-circular-plate-bending",
        "guidance": (
            "Use this for the deflection and bending stress of a round cover, diaphragm, base plate or "
            "window that is not sized by a code formula. Real edges lie between simply supported and "
            "clamped, so run both and take the worse. The theory holds while the deflection stays below "
            "about half the thickness."
        ),
        "formulas_latex": [
            r"D = \frac{E\,t^3}{12\,(1 - \nu^2)}",
            r"w = \frac{q\,a^4}{64\,D},\quad \sigma_e = \frac{3\,q\,a^2}{4\,t^2},\quad "
            r"\sigma_c = \frac{3\,(1 + \nu)\,q\,a^2}{8\,t^2}",
            r"w = \frac{(5 + \nu)\,q\,a^4}{64\,(1 + \nu)\,D},\quad \sigma_c = \frac{3\,(3 + \nu)\,q\,a^2}{8\,t^2}",
            r"w = \frac{W\,a^2}{16\,\pi\,D},\quad \sigma_e = \frac{3\,W}{2\,\pi\,t^2}",
            r"w = \frac{(3 + \nu)\,W\,a^2}{16\,\pi\,(1 + \nu)\,D}",
        ],
    },
    "mechanical/V-1305": {
        "group": "vessel-basics",
        "slug": "v-1305-gb-pressure-test",
        "guidance": (
            "Use this for the minimum hydraulic, pneumatic or combined test pressure of a vessel built to "
            "GB/T 150, and to check that the shell is not overstressed at that pressure. Give the design "
            "pressure and the allowable stresses of the governing material at test and design temperature. "
            "Add the shell diameter, effective thickness, yield strength and joint coefficient to get the "
            "stress check."
        ),
        "formulas_latex": [
            r"p_T = \eta\,p\,\frac{[\sigma]}{[\sigma]^t},\quad \eta = 1.25\ \text{or}\ 1.1",
            r"\sigma_T = \frac{(p_T + p_h)\,(D_i + \delta_e)}{2\,\delta_e}",
            r"\sigma_T \le 0.9\,\varphi\,R_{eL}\ \text{(liquid)},\quad \sigma_T \le 0.8\,\varphi\,R_{eL}\ \text{(gas)}",
        ],
    },
    "mechanical/V-2312": {
        "group": "vessel-flat-covers",
        "slug": "v-2312-rectangular-plate-bending",
        "guidance": (
            "Use this for a flat rectangular panel under pressure: the wall or cover of a rectangular tank or "
            "duct, an access cover, a panel between stiffeners. Pick the edge condition that fits; when in "
            "doubt take the stress from the clamped case at the edge and the simply supported case at the "
            "centre."
        ),
        "formulas_latex": [
            r"\sigma_{max} = \beta\,\frac{q\,b^2}{t^2}",
            r"w_{max} = \alpha\,\frac{q\,b^4}{E\,t^3}",
            r"w = \frac{16\,q}{\pi^6 D}\sum_{m,n\ \mathrm{odd}}\frac{\sin(m\pi x/a)\,\sin(n\pi "
            r"y/b)}{m\,n\left(m^2/a^2 + n^2/b^2\right)^2},\qquad D = \frac{E\,t^3}{12\,(1-\nu^2)}",
        ],
    },
    "mechanical/V-2406": {
        "group": "vessel-flat-covers",
        "slug": "v-2406-stayed-flat-plate",
        "guidance": (
            "Use this for a flat wall held by stays or staybolts, such as a stayed jacket or a flat-sided "
            "vessel, to size the plate for a stay pitch or to find the largest pitch for a chosen plate."
        ),
        "formulas_latex": [
            r"t_r = p\,\sqrt{\dfrac{P}{S\,C}}",
            r"P_{max} = \dfrac{t^2\,S\,C}{p^2},\quad p_{max} = t\,\sqrt{\dfrac{S\,C}{P}}",
        ],
    },
    "mechanical/V-2407": {
        "group": "vessel-shells",
        "slug": "v-2407-gb-stays",
        "guidance": (
            "Use this for a flat plate, head or jacket wall supported by stays under GB/T 150.3 clause 7.12: "
            "it gives the required plate thickness for the stay pitch and kind of attachment, the load on one "
            "stay, the stay cross-section needed and the weld shear area."
        ),
        "formulas_latex": [
            r"L = \max(L_1,\ L_2,\ L_3)\ \text{(regular)};\quad L = \dfrac{d_c}{\sqrt{2}}\ \text{(irregular)}",
            r"\delta_p = L\sqrt{\dfrac{p_c}{[\sigma]_p^t\,K}}",
            r"W = p_c\,(A_s - A_h)",
            r"a = \dfrac{1.1\,W}{[\sigma]_g^t};\quad A_w \ge 1.4\,a",
        ],
    },
    "mechanical/V-2501": {
        "group": "vessel-shells",
        "slug": "v-2501-gb-jacket-pressures",
        "guidance": (
            "Use this at the start of a jacketed vessel design to GB/T 150.3: from the design pressures of "
            "the inner vessel and the jacket, vacuum included, it gives the pressures to design the jacket, "
            "the inner vessel and the wall shared by both chambers for, including the external pressure of "
            "the jacket test."
        ),
        "formulas_latex": [
            r"P_1 \ge 0,\ P_2 \ge 0:\quad P_{c1,int} = P_1,\quad P_{c1,ext} = P_2",
            r"P_1 < 0,\ P_2 \ge 0:\quad P_{c1,ext} = P_2 - P_1",
            r"P_1 \ge 0,\ P_2 < 0:\quad P_{c1,int} = P_1 - P_2",
            r"P_1 < 0,\ P_2 < 0:\quad P_{c1,int} = -P_2,\quad P_{c1,ext} = -P_1",
            r"P_{c1,T} = P_{T2};\quad P_{c2} = P_2;\quad P_{c1} = P_1\ \text{(parts outside the jacket)}",
        ],
    },
    "mechanical/V-2502": {
        "group": "vessel-shells",
        "slug": "v-2502-gb-jacket-closure",
        "guidance": (
            "Use this to size the closure that seals a full jacket to the inner vessel under GB/T 150.3 annex "
            "G: it gives the required closure thickness for a radiused, knuckle or flat ring closure and, for "
            "a ring closure, the largest jacket space the inner shell allows."
        ),
        "formulas_latex": [
            r"\text{radiused:}\quad t_{rc} = t_{rj}\ (\le 16\ \mathrm{mm});\quad r \ge 3t_c;\quad Y \ge "
            r"0.7t_c\ \text{(type 1)},\ 0.83t_c\ \text{(types 2, 4)}",
            r"\text{knuckle:}\quad t_{rc} = \max\left(t_{rj},\ "
            r"0.707\,j\sqrt{\dfrac{P_2}{\varphi[\sigma]_c^t}}\right);\quad r \ge 3t_c",
            r"\text{ring, type 1:}\quad t_{rc} = \max\left(2t_{rj},\ "
            r"0.707\,j\sqrt{\dfrac{P_2}{\varphi[\sigma]_c^t}}\right)",
            r"\text{ring, types 2 to 5:}\quad t_{rc} = 1.414\sqrt{\dfrac{P_2 "
            r"R_s\,j}{\varphi[\sigma]_c^t}};\quad j \le \dfrac{2[\sigma]_c^t\,t_s^2}{P_2 R_j} - \dfrac{t_s"
            r" + t_j}{2},\quad R_j = R_s + j",
            r"j_{max}:\quad \left(j + \dfrac{t_s + t_j}{2}\right)(R_s + j) = \dfrac{2[\sigma]_c^t\,t_s^2}{P_2}",
        ],
    },
    "mechanical/V-2503": {
        "group": "vessel-shells",
        "slug": "v-2503-gb-jacket-penetration",
        "guidance": (
            "Use this where a nozzle of the inner vessel passes through a jacket designed to GB/T 150.3 annex "
            "G: it gives the required thickness of a radiused closure or of a flexible element between jacket "
            "and nozzle, and the least weld dimensions."
        ),
        "formulas_latex": [
            r"\text{nozzle wall as closure:}\quad a \ge 2t_j,\quad b \ge t_j",
            r"\text{radiused:}\quad t_{rc} = t_{rj},\quad r \ge 3t_j",
            r"\text{flexible torus:}\quad t_{rc} = \dfrac{P_2\,r}{\varphi[\sigma]_c^t - 0.5P_2}",
            r"\text{flexible element with cylinder:}\quad t_{rc} = \dfrac{P_2 R_p}{\varphi[\sigma]_c^t - "
            r"0.5P_2};\quad a \ge 2t_j,\ b \ge t_j,\ c \ge 1.25\,t_{c1}",
        ],
    },
    "mechanical/V-2505": {
        "group": "vessel-shells",
        "slug": "v-2505-gb-honeycomb-jacket",
        "guidance": (
            "Use this for a honeycomb jacket tied to the vessel by short stay tubes under GB/T 150.3 annex "
            "G.5: from the tube pitch and diameter it gives the required thickness of the inner shell and of "
            "the jacket plate in the stayed zone and checks the pitch limits."
        ),
        "formulas_latex": [
            r"L = \max(L_1,\ L_2,\ L_3)",
            r"K_1 = \dfrac{\pi}{2}\left[1 + 1.3\,\dfrac{1.8 + 2.3\,d_o/L}{\ln(L/d_o)}\right]",
            r"t_{sc} = L\sqrt{\dfrac{p_{c2}}{[\sigma]^t K_1} + \left(\dfrac{p_{c1} D_i}{2[\sigma]^t L}\right)^2}",
            r"\delta_p = L\sqrt{\dfrac{p_{c2}}{[\sigma]_j^t\,K}},\quad K = 2.2",
        ],
    },
    "mechanical/V-2508": {
        "group": "vessel-shells",
        "slug": "v-2508-jacket-differential-expansion",
        "guidance": (
            "Use this for a jacketed vessel whose inner shell and jacket run at different temperatures or are "
            "of different materials: it gives the axial force locked between them and the stress in each. Add "
            "the pressure stresses and check the compressed one for buckling."
        ),
        "formulas_latex": [
            r"F = \frac{\alpha_i\,(T_i - T_0) - \alpha_o\,(T_o - T_0)}{\dfrac{1}{E_i A_i} + \dfrac{1}{E_o A_o}}",
            r"\sigma_i = -\frac{F}{A_i},\qquad \sigma_o = \frac{F}{A_o},\qquad A = \pi\,(D - t)\,t,\qquad \text{output } |F|",
            r"\Delta_f = \left[\alpha_i\,(T_i - T_0) - \alpha_o\,(T_o - T_0)\right] L",
        ],
    },
    "mechanical/V-2601": {
        "group": "vessel-shells",
        "slug": "v-2601-thick-cylinder-burst",
        "guidance": (
            "Use this for high-pressure cylinders, tubing and test rigs to see how far the working or test "
            "pressure is from first yield, from full plasticity and from bursting, and to plan a burst test "
            "or an autofrettage pressure. The results are failure pressures with no margin; a design pressure "
            "comes from a code."
        ),
        "formulas_latex": [
            r"K = \frac{D_o}{D_i}",
            r"p_y = \frac{\sigma_y\,(K^2-1)}{\sqrt{3}\,K^2},\qquad \text{Tresca: } "
            r"\frac{\sigma_y\,(K^2-1)}{2\,K^2}",
            r"p_c = \frac{2}{\sqrt{3}}\,\sigma_y\ln K,\qquad \text{Tresca: } \sigma_y\ln K",
            r"\text{Faupel: } p_b = \frac{2}{\sqrt{3}}\,\sigma_y\ln K\left(2 - \frac{\sigma_y}{\sigma_u}\right)",
            r"\text{Svensson: } p_b = \sigma_u\,\frac{0.25}{n + 0.227}\left(\frac{e}{n}\right)^{n}\ln K",
            r"\text{Turner: } \sigma_u\ln K,\qquad \text{Nadai: } \frac{2}{\sqrt{3}}\,\sigma_u\ln K",
        ],
    },
    "mechanical/V-3001": {
        "group": "vessel-external-pressure",
        "slug": "v-3001-external-pressure-length",
        "guidance": (
            "Use this before an external pressure or vacuum check of a cylinder: it gives the unsupported "
            "length between heads or stiffening rings, adding a third of each head depth, and the L/D_o and "
            "D_o/t ratios for the charts."
        ),
        "formulas_latex": [
            r"L = L_s + \frac{h_1}{3} + \frac{h_2}{3}",
        ],
    },
    "mechanical/V-3003": {
        "group": "vessel-external-pressure",
        "slug": "v-3003-sphere-external-pressure",
        "guidance": (
            "Use this for a sphere or hemispherical head under vacuum or external pressure to ASME VIII-1: it "
            "gives factor A for the material chart and the allowable external pressure from your chart "
            "reading B, or from the elastic formula when the shell is thin."
        ),
        "formulas_latex": [
            r"A = \frac{0.125}{R_o/t}",
            r"P_a = \frac{B}{R_o/t}",
            r"P_a = \frac{0.0625\,E}{(R_o/t)^2}\quad \text{(elastic range)}",
            r"p_{cr} = \frac{2E}{\sqrt{3\,(1 - \nu^2)}}\left(\frac{t}{R}\right)^2",
        ],
    },
    "mechanical/V-3010": {
        "group": "vessel-external-pressure",
        "slug": "v-3010-gb-sphere-external-pressure",
        "guidance": (
            "Use this to check a spherical shell of a GB/T 150 vessel under vacuum or jacket pressure: it "
            "gives factor A to enter the material chart and the allowable external pressure from factor B."
        ),
        "formulas_latex": [
            r"A = \dfrac{0.125}{R_o/\delta_e}",
            r"[p] = \dfrac{B}{R_o/\delta_e};\quad B = \dfrac{2 A E^t}{3}\ \text{to the left of the material line}",
        ],
    },
    "mechanical/V-3013": {
        "group": "vessel-external-pressure",
        "slug": "v-3013-cylinder-elastic-buckling",
        "guidance": (
            "Use this to understand a vacuum or external-pressure design before going to the code charts: "
            "whether the shell behaves as a long or a short cylinder, what the theoretical buckling pressure "
            "is, and how much closer stiffening rings would raise it. Divide by the code factor, or use the "
            "code procedure, for an allowable pressure."
        ),
        "formulas_latex": [
            r"p_{long} = \frac{2\,E}{1-\nu^2}\left(\frac{t}{D}\right)^3",
            r"p_{WT} = \frac{2.42\,E\,(t/D)^{2.5}}{(1-\nu^2)^{0.75}\left[L/D - 0.45\,(t/D)^{0.5}\right]}",
            r"L_c = 1.21\,(1-\nu^2)^{1/4}\,D\,\sqrt{D/t}",
            r"p_{vM} = \min_n \frac{E\,t/R}{n^2 - 1 + Z^2/2}\left\{\frac{1}{(n^2/Z^2+1)^2} + "
            r"\frac{t^2\,(n^2-1+Z^2)^2}{12\,R^2\,(1-\nu^2)}\right\},\quad Z = \frac{\pi R}{L}",
            r"\sigma_{cr} = \frac{p_{cr}\,D}{2\,t},\qquad D = D_o - t",
        ],
    },
    "mechanical/V-3014": {
        "group": "vessel-external-pressure",
        "slug": "v-3014-vacuum-design-condition",
        "guidance": (
            "Use this to decide what external pressure a vessel must be designed for: it gives the lowest "
            "pressure inside after steam condenses in the closed vessel, or after liquid is drained with the "
            "vent shut, and the difference to atmospheric pressure."
        ),
        "formulas_latex": [
            r"p_{min} = p_{sat}(T)\quad \text{(steam condensing)}",
            r"p_{min} = \frac{p_1\,V_1}{V_1 + \Delta V}\quad \text{(drain without vent)}",
            r"p_e = p_{atm} - p_{min}",
        ],
    },
    "mechanical/V-3101": {
        "group": "vessel-external-pressure",
        "slug": "v-3101-head-external-pressure",
        "guidance": (
            "Use this for a dished head with pressure on its convex side to ASME VIII-1: it converts an "
            "ellipsoidal or torispherical head into an equivalent sphere, gives factor A for the material "
            "chart and the allowable external pressure."
        ),
        "formulas_latex": [
            r"R_o = \frac{D_o}{2}\ \text{(hemispherical)},\qquad R_o = K_o\,D_o\ \text{(ellipsoidal)},\qquad "
            r"R_o = R_c\ \text{(torispherical)}",
            r"A = \frac{0.125}{R_o/t}",
            r"P_a = \frac{B}{R_o/t}\quad \text{or}\quad P_a = \frac{0.0625\,E}{(R_o/t)^2}",
        ],
    },
    "mechanical/V-3105": {
        "group": "vessel-external-pressure",
        "slug": "v-3105-gb-head-external-pressure",
        "guidance": (
            "Use this to check an ellipsoidal, torispherical, spherical cap or hemispherical head of a GB/T "
            "150 vessel with pressure on the convex side, as an equivalent sphere under external pressure."
        ),
        "formulas_latex": [
            r"R_o = K_1 D_o\ \text{(ellipsoidal)};\quad R_o = \text{crown outside radius (torispherical, "
            r"spherical cap)};\quad R_o = D_o/2\ \text{(hemispherical)}",
            r"A = \dfrac{0.125}{R_o/\delta_e}",
            r"[p] = \dfrac{B}{R_o/\delta_e};\quad B = \dfrac{2 A E^t}{3}\ \text{to the left of the material line}",
        ],
    },
    "mechanical/V-3106": {
        "group": "vessel-external-pressure",
        "slug": "v-3106-gb-cone-external-pressure",
        "guidance": (
            "Use this to check a cone of a GB/T 150 vessel under vacuum or jacket pressure: it gives the "
            "equivalent length and thickness for reading factor A and the allowable external pressure from "
            "factor B."
        ),
        "formulas_latex": [
            r"L_e = \dfrac{L_x}{2}\left(1 + \dfrac{D_s}{D_L}\right) + (r + \delta_r)\sin\alpha + "
            r"r_s\dfrac{D_s}{D_L}\sin\alpha",
            r"\delta_{ec} = (\delta_{nc} - C)\cos\alpha",
            r"[p] = \dfrac{B}{D_L/\delta_{ec}};\quad B = \dfrac{2 A E^t}{3}\ \text{to the left of the material"
            r" line}",
        ],
    },
    "mechanical/V-3201": {
        "group": "vessel-external-pressure",
        "slug": "v-3201-stiffening-ring-section",
        "guidance": (
            "Use this when sizing a stiffening ring for a vessel under vacuum or external pressure: it gives "
            "the moment of inertia of the ring together with the strip of shell that acts with it, which "
            "the codes compare with the required moment of inertia. Enter a flat bar by its height and "
            "thickness, or any rolled section by its area, moment of inertia and centroid."
        ),
        "formulas_latex": [
            r"L_e = 1.10\sqrt{D_o\,t}",
            r"e = c + \frac{t}{2},\qquad \bar{y} = \frac{A_r\,e}{A_r + L_e\,t}",
            r"I_c = I_r + A_r\,(e-\bar{y})^2 + \frac{L_e\,t^3}{12} + L_e\,t\,\bar{y}^2",
            r"A_r = b\,h,\qquad I_r = \frac{b\,h^3}{12},\qquad c = \frac{h}{2}\quad\text{(flat bar)}",
        ],
    },
    "mechanical/V-3301": {
        "group": "vessel-external-pressure",
        "slug": "v-3301-axial-compression-allowable",
        "guidance": (
            "Use this to get the allowable compressive stress for a shell or skirt under weight and bending "
            "to ASME VIII-1: the smaller of the tensile allowable and factor B, which you read from the "
            "material chart at the factor A given here."
        ),
        "formulas_latex": [
            r"A = \frac{0.125}{R_o/t}",
            r"B = \frac{A\,E}{2}\quad \text{(elastic range; otherwise from the chart)}",
            r"S_c = \min(S,\ B)",
        ],
    },
    "mechanical/V-3304": {
        "group": "vessel-external-pressure",
        "slug": "v-3304-gb-axial-compression-allowable",
        "guidance": (
            "Use this for the axial compression check of a GB/T 150 cylinder, such as a tower shell or skirt "
            "under weight, wind and earthquake: it gives the allowable compressive stress from the shell "
            "geometry, the modulus and the yield strength at temperature."
        ),
        "formulas_latex": [
            r"\sigma_{cr} = \dfrac{E^t\,\delta_e}{R_o\sqrt{3(1-\nu^2)}},\quad \beta = "
            r"\dfrac{R_{eL}^t}{\sigma_{cr}},\quad \omega = \dfrac{L}{\sqrt{R_o\delta_e}}",
            r"\sigma_{acr} = R_{eL}^t\ (\beta \le 0.2);\quad \sigma_{cr}(-0.020 + 1.124\beta - 0.254\beta^2)\ "
            r"(0.2 < \beta \le 1.2);\quad \sigma_{cr}\left(1.012 + 2.226\,e^{-\omega/2.220}\right)\ (\beta > "
            r"1.2)",
            r"\rho = 0.9\ (\omega \le \omega_P);\quad \rho(\omega_E)\dfrac{\omega - \omega_P}{\omega_E - "
            r"\omega_P} + 0.9\,\dfrac{\omega_E - \omega}{\omega_E - \omega_P}\ (\omega_P < \omega \le "
            r"\omega_E);\quad 0.207 + 0.602\,e^{-0.067\omega}\ (\omega > \omega_E)",
            r"[\sigma]_{cr}^t = \dfrac{\sigma_{acr}\,\rho}{2.0} \le [\sigma]^t",
        ],
    },
    "mechanical/V-3305": {
        "group": "vessel-external-pressure",
        "slug": "v-3305-axial-buckling-knockdown",
        "guidance": (
            "Use this to see how close a thin cylinder is to buckling under axial load or bending: a tall "
            "column under wind, a skirt, a silo or tank wall, or a duct. It gives the textbook buckling "
            "stress and the much lower value that allows for imperfect shape. Apply your code's safety factor "
            "to the result."
        ),
        "formulas_latex": [
            r"\sigma_{cl} = \frac{E\,t}{r\sqrt{3\,(1-\nu^2)}}",
            r"\phi = \frac{1}{16}\sqrt{\frac{r}{t}},\qquad \gamma = 1 - 0.901\left(1 - e^{-\phi}\right)\ "
            r"\text{(axial)},\quad 1 - 0.731\left(1 - e^{-\phi}\right)\ \text{(bending)}",
            r"\sigma_{cr} = \gamma\,\sigma_{cl}",
            r"F_{cr} = 2\pi\,r\,t\,\sigma_{cr},\qquad M_{cr} = \pi\,r^2\,t\,\sigma_{cr}",
        ],
    },
    "mechanical/V-4001": {
        "group": "vessel-openings",
        "slug": "v-4001-exempt-openings",
        "guidance": (
            "Use this for a small nozzle to find out whether a reinforcement calculation is needed at all: it "
            "checks the opening size, nozzle wall, pressure limit and spacing to the next opening against "
            "ASME VIII-1 UG-36(c)(3) or GB/T 150.3."
        ),
        "formulas_latex": [
            r"d_{lim} = 89\ \text{mm}\ (t_r \le 10\ \text{mm}),\qquad d_{lim} = 60\ \text{mm}\ \text{otherwise}",
            r"L_{min} = d + d_2,\qquad L_{min} = (1 + 1.5\cos\theta)(d + d_2)\ \text{or}\ 2.5\,(d + d_2)\ "
            r"\text{in a cluster}",
            r"p \le 2.5\ \text{MPa},\qquad d \le 89\ \text{mm},\qquad L_{min} = d + d_2\ \text{or}\ 2.5\,(d + d_2)",
        ],
    },
    "mechanical/V-4002": {
        "group": "vessel-openings",
        "slug": "v-4002-nozzle-area-reinforcement",
        "guidance": (
            "Use this to check whether a nozzle inserted in a shell under internal pressure has enough "
            "reinforcement by the ASME area replacement rule, with or without a reinforcing pad, and to see "
            "which term (shell, nozzle, welds or pad) supplies it."
        ),
        "formulas_latex": [
            r"A = d\,t_r F + 2\,t_n t_r F\,(1 - f_{r1})",
            r"f_{r1} = f_{r2} = \min(1, S_n/S_v),\quad f_{r3} = \min\!\left(1, \frac{\min(S_n, "
            r"S_p)}{S_v}\right),\quad f_{r4} = \min(1, S_p/S_v)",
            r"A_1 = \max\!\left[d,\ 2(t + t_n)\right](E_1 t - F t_r) - 2\,t_n (E_1 t - F t_r)(1 - f_{r1})",
            r"A_2 = \min\!\left[5\,(t_n - t_{rn})\,f_{r2}\,t,\ 2\,(t_n - t_{rn})\,f_{r2}\,(2.5\,t_n + t_e)\right]",
            r"A_3 = \min\!\left(5\,t\,t_i f_{r2},\ 5\,t_i^2 f_{r2},\ 2\,h\,t_i f_{r2}\right)",
            r"A_{41} = w_{41}^2 f_{r3},\quad A_{42} = w_{42}^2 f_{r4},\quad A_{43} = w_{43}^2 f_{r2}",
            r"A_5 = \left(\min(D_p, D_{lim}) - d - 2\,t_n\right) t_e f_{r4},\quad D_{lim} = 2\max\!\left(d,\ "
            r"\tfrac{d}{2} + t_n + t\right)",
        ],
    },
    "mechanical/V-4004": {
        "group": "vessel-openings",
        "slug": "v-4004-external-pressure-reinforcement",
        "guidance": (
            "Use this for a nozzle in a shell or jacketed wall under vacuum or external pressure: the "
            "required area is half the internal-pressure value, based on the wall thickness the external "
            "pressure needs."
        ),
        "formulas_latex": [
            r"A = 0.5\left[d\,t_r + 2\,t_n t_r (1 - f_{r1})\right],\quad F = 1",
            r"f_{r1} = f_{r2} = \min(1, S_n/S_v),\quad f_{r3} = \min\!\left(1, \frac{\min(S_n, "
            r"S_p)}{S_v}\right),\quad f_{r4} = \min(1, S_p/S_v)",
            r"A_1 = \max\!\left[d,\ 2(t + t_n)\right](E_1 t - F t_r) - 2\,t_n (E_1 t - F t_r)(1 - f_{r1})",
            r"A_2 = \min\!\left[5\,(t_n - t_{rn})\,f_{r2}\,t,\ 2\,(t_n - t_{rn})\,f_{r2}\,(2.5\,t_n + t_e)\right]",
            r"A_3 = \min\!\left(5\,t\,t_i f_{r2},\ 5\,t_i^2 f_{r2},\ 2\,h\,t_i f_{r2}\right)",
            r"A_{41} = w_{41}^2 f_{r3},\quad A_{42} = w_{42}^2 f_{r4},\quad A_{43} = w_{43}^2 f_{r2}",
            r"A_5 = \left(\min(D_p, D_{lim}) - d - 2\,t_n\right) t_e f_{r4},\quad D_{lim} = 2\max\!\left(d,\ "
            r"\tfrac{d}{2} + t_n + t\right)",
        ],
    },
    "mechanical/V-4006": {
        "group": "vessel-openings",
        "slug": "v-4006-nozzle-neck-thickness",
        "guidance": (
            "Use this to choose the wall thickness of a nozzle neck to ASME VIII-1: it applies the UG-45 rule "
            "that the neck must be at least as thick as the shell requires, capped at standard-weight pipe "
            "less 12.5 percent, and checks the pipe you picked."
        ),
        "formulas_latex": [
            r"t_a = t_{rn} + c",
            r"t_{b1} = \max(t_r,\ 1.5) + c,\qquad t_{b2} = \max(t_{re},\ 1.5) + c,\qquad t_{b3} = "
            r"0.875\,t_{std} + c",
            r"t_b = \min\left(t_{b3},\ \max(t_{b1},\ t_{b2})\right)",
            r"t_{UG45} = \max(t_a,\ t_b)",
        ],
    },
    "mechanical/V-4012": {
        "group": "vessel-openings",
        "slug": "v-4012-gb-opening-reinforcement",
        "guidance": (
            "Use this to check a single nozzle opening of a GB/T 150 vessel by the equal-area method: it "
            "gives the required area, the area available in shell, nozzle and welds, and how much pad or "
            "extra metal is still needed."
        ),
        "formulas_latex": [
            r"A = d_{op}\delta + 2\delta\,\delta_{et}(1 - f_r)\quad \text{(half of it under external "
            r"pressure)}",
            r"B = \max(2 d_{op},\ d_{op} + 2\delta_n + 2\delta_{nt}),\quad h_1, h_2 = "
            r"\min\left(\sqrt{d_{op}\delta_{nt}},\ \text{actual projection}\right)",
            r"A_1 = (B - d_{op})(\delta_e - \delta) - 2\delta_{et}(\delta_e - \delta)(1 - f_r)",
            r"A_2 = 2 h_1(\delta_{et} - \delta_t) f_r + 2 h_2(\delta_{et} - C_2) f_r",
            r"A_e = A_1 + A_2 + A_3,\quad A_4 \ge A - A_e",
        ],
    },
    "mechanical/V-4201": {
        "group": "vessel-openings",
        "slug": "v-4201-gb-ligament-efficiency",
        "guidance": (
            "Use this when a cylinder is drilled with rows of tube holes: it gives the ligament efficiency "
            "that replaces the joint efficiency in the cylinder thickness formula, for longitudinal, "
            "diagonal, circumferential and staggered rows."
        ),
        "formulas_latex": [
            r"v_1 = \dfrac{S_1 - d_{op}}{S_1}\quad\text{or}\quad \dfrac{S_2 - n\,d_{op}}{S_2}",
            r"v_2 = \dfrac{\sec^2\theta + 1 - \dfrac{\sec\theta}{S_3/d_{op}}\sqrt{3 + \sec^2\theta}}{1.5 + "
            r"0.5\sec^2\theta}",
            r"v_3 = \dfrac{J + 0.25 - (1 - v_1)\sqrt{0.75 + J}}{0.375 + 0.5J},\quad J = "
            r"\left(\dfrac{S_3}{S_1}\right)^2",
            r"v = \min(v_1, v_2, v_3)\quad (\times 1.25\ \text{over a length of one inside radius})",
        ],
    },
    "mechanical/V-6001": {
        "group": "vessel-supports",
        "slug": "v-6001-saddle-reactions-moments",
        "guidance": (
            "Use this for a horizontal vessel or tank on two saddles: the load on each saddle and the "
            "bending moments in the shell over the saddles and at mid-span, to place the saddles and to "
            "check the longitudinal stress. Run it for the operating weight and for the vessel full of "
            "water. The local stresses at the saddle need the full Zick analysis."
        ),
        "formulas_latex": [
            r"Q = \frac{m\,g}{2},\qquad w = \frac{2Q}{L + 4H/3}",
            r"M_1 = Q\,A\left[1 - \frac{1 - \dfrac{A}{L} + \dfrac{R^2 - H^2}{2AL}}{1 + \dfrac{4H}{3L}}\right]",
            r"M_2 = \frac{Q\,L}{4}\left[\frac{1 + \dfrac{2\,(R^2 - H^2)}{L^2}}{1 + \dfrac{4H}{3L}} - \frac{4A}{L}\right]",
            r"V = Q\,\frac{L - 2A}{L + 4H/3}",
        ],
    },
    "mechanical/V-6002": {
        "group": "vessel-supports",
        "slug": "v-6002-saddle-position",
        "guidance": (
            "Use this when laying out a horizontal vessel to decide how far from the heads the two saddles "
            "go: it gives the position with equal moments over the saddles and at mid-span, and the moments "
            "with the saddles tucked in close to the heads, which is the usual choice for thin-walled "
            "vessels."
        ),
        "formulas_latex": [
            r"M_1(A_b) = M_2(A_b)",
            r"A_h = \frac{R}{2}",
        ],
    },
    "mechanical/V-6010": {
        "group": "vessel-supports",
        "slug": "v-6010-saddle-friction-force",
        "guidance": (
            "Use this for a horizontal vessel or exchanger that runs hot or cold: it gives the force the "
            "sliding saddle puts on both saddles when the shell expands, how far the sliding end moves (for "
            "the slotted holes), and the shear on the anchor bolts of the fixed saddle. Try a PTFE slide "
            "plate if the force is too large."
        ),
        "formulas_latex": [
            r"F = \mu\,Q",
            r"\Delta L = \alpha\,L_s\,|\Delta T|",
            r"M = F\,h",
            r"V_b = \frac{F}{n},\qquad \tau = \frac{V_b}{A_b}",
        ],
    },
    "mechanical/V-6011": {
        "group": "vessel-supports",
        "slug": "v-6011-horizontal-vessel-wind-seismic",
        "guidance": (
            "Use this for a horizontal vessel outdoors or in a seismic zone: with the wind pressure and "
            "seismic coefficient from the loading code it gives the governing horizontal force across and "
            "along the vessel and the resulting moments and load changes at the saddles."
        ),
        "formulas_latex": [
            r"F_{wt} = q\,C_f\,D_e\,L_o,\qquad F_{wl} = q\,C_f\,\frac{\pi D_e^2}{4},\qquad F_e = C_s\,W",
            r"F_t = \max(F_{wt},\ F_e),\qquad F_l = \max(F_{wl},\ F_e)",
            r"M_t = \frac{F_t\,h}{2},\qquad E = \frac{W}{4} \pm \frac{M_t}{b}",
            r"M_l = F_l\,h,\qquad \Delta R = \frac{F_l\,h}{L}",
        ],
    },
    "mechanical/V-6101": {
        "group": "vessel-supports",
        "slug": "v-6101-skirt-shell-thickness",
        "guidance": (
            "Use this for the skirt of a column or vertical vessel once the weight and the wind or seismic "
            "moment at the base are known. Run it twice: with the smallest weight for the tension side and "
            "with the largest for the compression side. The allowable stresses come from your design code."
        ),
        "formulas_latex": [
            r"\sigma_t = \frac{4M}{\pi D^2 t} - \frac{W}{\pi D t},\qquad \sigma_c = \frac{4M}{\pi D^2 t} + "
            r"\frac{W}{\pi D t},\qquad D = D_o - t,\quad W = m\,g",
            r"t_r = \max\left[\frac{n_M - n_W}{S_t E},\ \frac{n_M + n_W}{S_c}\right],\qquad "
            r"n_M = \frac{4M}{\pi D^2},\quad n_W = \frac{W}{\pi D}",
        ],
    },
    "mechanical/V-6104": {
        "group": "vessel-supports",
        "slug": "v-6104-anchor-bolts-simplified",
        "guidance": (
            "Use this for a first sizing of the anchor bolts of a tower, column or vertical vessel: the "
            "largest bolt tension from the overturning moment less the relief from the weight. Use the "
            "smallest weight that can occur together with the moment. The base ring and the concrete need "
            "the full method."
        ),
        "formulas_latex": [
            r"T = \frac{4M}{N\,D_b} - \frac{W}{N},\qquad W = m\,g\quad (T \ge 0)",
            r"A_{req} = \frac{T}{S_b},\qquad \sigma_b = \frac{T}{A_b}",
        ],
    },
    "mechanical/V-6107": {
        "group": "vessel-supports",
        "slug": "v-6107-base-ring-bearing",
        "guidance": (
            "Use this to size the base ring of a skirt: it gives the largest pressure on the concrete from "
            "the weight and the wind or earthquake moment, to compare with the allowable bearing stress, and "
            "the plate thickness a base ring without gussets needs. Run it with the heaviest load case."
        ),
        "formulas_latex": [
            r"A = \frac{\pi\,(D_o^2 - D_i^2)}{4},\qquad Z = \frac{\pi\,(D_o^4 - D_i^4)}{32\,D_o}",
            r"f_c = \frac{W}{A} + \frac{M}{Z},\qquad f_{min} = \frac{W}{A} - \frac{M}{Z},\qquad W = m\,g",
            r"t_b = l\,\sqrt{\frac{3\,f_c}{S}}",
        ],
    },
    "mechanical/V-6108": {
        "group": "vessel-supports",
        "slug": "v-6108-conical-skirt-stress",
        "guidance": (
            "Use this for a flared skirt under a column: it gives the compressive and tensile stress at a "
            "section of the cone, the thickness for your allowable buckling stress, and the horizontal thrust "
            "that the junction with the vessel or the base ring must carry."
        ),
        "formulas_latex": [
            r"N_s = \frac{1}{\cos\alpha}\left[\frac{W}{\pi D} + \frac{4M}{\pi D^2}\right]",
            r"\sigma_c = \frac{N_s}{t},\qquad \sigma_t = \frac{1}{t\cos\alpha}\left[\frac{4M}{\pi D^2} - "
            r"\frac{W}{\pi D}\right]",
            r"t_r = \frac{N_s}{\sigma_{c,allow}}",
            r"H = \left[\frac{W}{\pi D} + \frac{4M}{\pi D^2}\right]\tan\alpha,\qquad Q = \frac{H\,D}{2}",
        ],
    },
    "mechanical/V-6201": {
        "group": "vessel-supports",
        "slug": "v-6201-leg-support-loads",
        "guidance": (
            "Use this for a small vertical vessel on legs: it shares the weight and the wind or earthquake "
            "moment among the legs and returns the largest compression, the uplift on the opposite leg, and "
            "the shear and bending moment each leg takes. Check compression with the operating mass and "
            "uplift with the empty mass."
        ),
        "formulas_latex": [
            r"M = F\,H",
            r"Q_{max} = \frac{W}{N} + \frac{4\,M}{N\,D},\qquad Q_{min} = \frac{W}{N} - "
            r"\frac{4\,M}{N\,D},\qquad W = m\,g",
            r"V = \frac{F}{N},\qquad M_{leg} = \frac{F\,L}{N}",
        ],
    },
    "mechanical/V-6301": {
        "group": "vessel-supports",
        "slug": "v-6301-asce-velocity-pressure",
        "guidance": (
            "Use this for the wind velocity pressure on a vessel, tower or stack designed to ASCE 7-16: give "
            "the basic wind speed, exposure category and height, and it returns the exposure coefficient and "
            "the velocity pressure to which gust and force coefficients are then applied."
        ),
        "formulas_latex": [
            r"q_z = 0.613\,K_z K_{zt} K_d K_e V^2",
            r"K_z = 2.01\left(\frac{\max(z,\ 4.6\ \text{m})}{z_g}\right)^{2/\alpha}",
            r"K_e = e^{-0.000119\,z_e}",
        ],
    },
    "mechanical/V-6303": {
        "group": "vessel-supports",
        "slug": "v-6303-en-wind-force-cylinder",
        "guidance": (
            "Use this for the wind force on a vertical vessel, column or stack to Eurocode 1: it gives the "
            "force coefficient of the cylinder from the Reynolds number, the surface roughness and the "
            "slenderness, and the force on the whole cylinder or on one section. Take the peak velocity "
            "pressure at the top of the section from the Eurocode velocity pressure calculation, and add "
            "platforms, ladders and piping separately."
        ),
        "formulas_latex": [
            r"v = \sqrt{\dfrac{2 q_p}{\rho}};\quad Re = \dfrac{b\,v}{\nu},\quad \nu = 15\cdot 10^{-6}\ "
            r"\text{m}^2/\text{s}",
            r"c_{f,0} = \min\left\{1.2,\ \max\left[\dfrac{0.11}{(Re/10^6)^{1.4}},\ 1.2 + "
            r"\dfrac{0.18\log(10\,k/b)}{1 + 0.4\log(Re/10^6)},\ 0.4\right]\right\},\quad k/b \ge 10^{-5}",
            r"\lambda = \min\left(\kappa\,\dfrac{\ell}{b},\ 70\right),\quad \kappa = 1\ (\ell < 15\ "
            r"\text{m}),\ 0.7\ (\ell \ge 50\ \text{m})",
            r"\psi_\lambda = 0.60 + 0.10\log\lambda\ (\lambda \le 10);\quad \psi_\lambda = 0.70 + "
            r"0.215\,\dfrac{\log(\lambda/10)}{\log 7}\ (10 < \lambda \le 70)",
            r"c_f = c_{f,0}\,\psi_\lambda;\quad F_w = c_s c_d\, c_f\, q_p\, \ell_s\, b",
        ],
    },
    "mechanical/V-6304": {
        "group": "vessel-supports",
        "slug": "v-6304-wind-force-sections",
        "guidance": (
            "Use this to turn the design wind pressures of your wind code into the shear and overturning "
            "moment of a tower: list the height sections with their pressure and their effective diameter, "
            "which includes insulation, ladders, platforms and piping. Ask for any elevation to design the "
            "shell at that level."
        ),
        "formulas_latex": [
            r"F_i = p_i\,D_{e,i}\,h_i\quad\text{at the mid-height of section } i",
            r"V(z) = \sum F_i,\qquad M(z) = \sum F_i\,(z_i - z)\quad\text{(sections above } z\text{)}",
        ],
    },
    "mechanical/V-6305": {
        "group": "vessel-supports",
        "slug": "v-6305-vertical-vessel-period",
        "guidance": (
            "Use this for the fundamental period of a tower, column, vertical vessel on a skirt or a steel "
            "stack, which the wind (gust and vortex shedding) and seismic calculations need. List the "
            "sections from the base upwards with the mass each carries; one row is enough for a uniform "
            "vessel."
        ),
        "formulas_latex": [
            r"T_1 = \frac{2\pi}{\omega},\qquad f_1 = \frac{1}{T_1}",
            r"\omega = 3.5160\sqrt{\frac{E\,I}{m'\,H^4}}\quad\text{(uniform section, } m' = m/H\text{)}",
            r"I = \frac{\pi\,(D_o^4 - D_i^4)}{64}",
            r"E\,I\,y'' = M(x),\quad \omega^2 \text{ from the inertia load } m'\omega^2 y "
            r"\text{ by successive approximation}\quad\text{(stepped section)}",
        ],
    },
    "mechanical/V-6306": {
        "group": "vessel-supports",
        "slug": "v-6306-vortex-shedding-speed",
        "guidance": (
            "Use this for tall slender columns and stacks to see whether steady wind can make them vibrate "
            "across the wind: give the natural frequency and the diameter of the upper part. If the critical "
            "speed is below the design wind speed, the vibration needs a closer check or strakes."
        ),
        "formulas_latex": [
            r"V_c = \frac{f\,D}{St}",
            r"f_s = \frac{St\,V}{D}",
            r"Re = \frac{V_c\,D}{\nu}",
        ],
    },
    "mechanical/V-6308": {
        "group": "vessel-supports",
        "slug": "v-6308-tower-top-deflection",
        "guidance": (
            "Use this to check how far the top of a column sways under the design wind, against the limit in "
            "the project specification, and to see how much a thicker lower course or skirt helps. Take the "
            "load per metre of each section from the wind calculation."
        ),
        "formulas_latex": [
            r"\delta = \sum_i \int \frac{M(z)\,(H - z)}{E\,I_i}\,dz",
            r"M(z) = P\,(H - z) + \sum_i q_i\,l_i(z)\,a_i(z)",
            r"I = \frac{\pi\left[D_o^4 - (D_o - 2\,t)^4\right]}{64}",
            r"\text{one uniform section: } \delta = \frac{q\,H^4}{8\,E\,I} + \frac{P\,H^3}{3\,E\,I}",
        ],
    },
    "mechanical/V-6309": {
        "group": "vessel-supports",
        "slug": "v-6309-helical-strakes-sizing",
        "guidance": (
            "Use this when a tall column or stack needs helical strakes against vortex shedding: it gives the "
            "strake height, pitch and covered length from the usual proportions, the length and mass of plate "
            "to order, and the extra wind force on the straked part."
        ),
        "formulas_latex": [
            r"h = \left(\frac{h}{D}\right) D,\qquad p = \left(\frac{p}{D}\right) D,\qquad L_c = f\,H",
            r"L_1 = \frac{L_c}{p}\sqrt{(\pi D)^2 + p^2},\qquad L_{tot} = n\,L_1",
            r"m_s = L_{tot}\,h\,t\,\rho",
            r"k_w = \frac{C_{Ds}}{C_D},\qquad D_e = k_w\,D",
        ],
    },
    "mechanical/V-6401": {
        "group": "vessel-supports",
        "slug": "v-6401-seismic-lateral-force",
        "guidance": (
            "Use this to get the earthquake base shear, the force at each mass level and the base overturning "
            "moment of a vessel or its supporting structure by ASCE 7, once the site accelerations, R, the "
            "importance factor and the period are known."
        ),
        "formulas_latex": [
            r"C_s = \frac{S_{DS}}{R/I_e} \le \frac{S_{D1}}{T\,(R/I_e)}\ (T \le T_L),\quad "
            r"\frac{S_{D1}\,T_L}{T^2\,(R/I_e)}\ (T > T_L)",
            r"C_s \ge \max(0.044\,S_{DS}\,I_e,\ 0.01),\quad C_s \ge \frac{0.5\,S_1}{R/I_e}\ \text{where}\ S_1 "
            r"\ge 0.6",
            r"V = C_s W,\quad W = \sum w_i",
            r"F_x = V\,\frac{w_x h_x^{k}}{\sum w_i h_i^{k}},\quad k = 1 + \frac{T - 0.5}{2}\ (1 \le k \le 2)",
            r"M_0 = \sum F_x h_x",
        ],
    },
    "mechanical/V-6403": {
        "group": "vessel-supports",
        "slug": "v-6403-en-spectrum-base-shear",
        "guidance": (
            "Use this for the seismic base shear of a vessel, column or structure to Eurocode 8 by the "
            "lateral force method: it reads the design spectrum at the fundamental period for the ground "
            "type, spectrum type and behaviour factor, and multiplies by the mass. Get the period from the "
            "natural period calculation, and take the behaviour factor from the part of Eurocode 8 for the "
            "structure."
        ),
        "formulas_latex": [
            r"0 \le T \le T_B:\quad S_d = a_g S\left[\dfrac{2}{3} + \dfrac{T}{T_B}\left(\dfrac{2.5}{q} - "
            r"\dfrac{2}{3}\right)\right]",
            r"T_B \le T \le T_C:\quad S_d = a_g S\,\dfrac{2.5}{q}",
            r"T_C \le T \le T_D:\quad S_d = \max\left(a_g S\,\dfrac{2.5}{q}\,\dfrac{T_C}{T},\ \beta a_g\right)",
            r"T_D \le T:\quad S_d = \max\left(a_g S\,\dfrac{2.5}{q}\,\dfrac{T_C T_D}{T^2},\ \beta a_g\right)",
            r"F_b = S_d(T_1)\,m\,\lambda",
        ],
    },
    "mechanical/V-6502": {
        "group": "vessel-supports",
        "slug": "v-6502-mass-centre-gravity",
        "guidance": (
            "Use this to add up the parts of a vessel or column for one load case and find where its centre "
            "of gravity is: needed for seismic forces, for lifting and transport, and for the moment that "
            "platforms, piping or a reboiler hung on one side put on the support."
        ),
        "formulas_latex": [
            r"m = \sum m_i,\qquad W = m\,g",
            r"z_G = \frac{\sum m_i z_i}{m},\qquad e_G = \frac{\sum m_i e_i}{m}",
            r"M_e = W\,e_G",
        ],
    },
    "mechanical/V-6503": {
        "group": "vessel-supports",
        "slug": "v-6503-eccentric-attached-loads",
        "guidance": (
            "Use this when a reboiler, platforms or heavy piping hang off one side of a column: list the "
            "vessel and each item with its offset from the axis, and it returns the total weight, the moment "
            "to carry down to the support and whether a circular section stays in compression."
        ),
        "formulas_latex": [
            r"W = g \sum m_i",
            r"M_x = g \sum m_i\,x_i,\qquad M_y = g \sum m_i\,y_i,\qquad M = \sqrt{M_x^2 + M_y^2}",
            r"e = \frac{M}{W},\qquad e \le \frac{D}{4}",
        ],
    },
    "mechanical/V-6504": {
        "group": "vessel-supports",
        "slug": "v-6504-tray-support-beam",
        "guidance": (
            "Use this for the internals of a tray column: it checks a tray support beam for bending stress "
            "and deflection under the tray, liquid and maintenance load, gives the end reaction for the "
            "clips, and checks the support ring as a cantilever."
        ),
        "formulas_latex": [
            r"w = p\,b + m_b\,g",
            r"M = \frac{w L^2}{8},\qquad \sigma_b = \frac{M}{Z},\qquad R = \frac{w L}{2}",
            r"\delta = \frac{5\,w L^4}{384\,E I}",
            r"q = p\,b_r,\qquad \sigma_r = \frac{6\,q\,a}{t_r^2}",
        ],
    },
    "mechanical/V-6603": {
        "group": "vessel-supports",
        "slug": "v-6603-lifting-bending-stress",
        "guidance": (
            "Use this when a vessel or column is lifted or transported lying down on two points: it gives the "
            "load in each sling and the bending stress in the shell, so you can choose where to put the "
            "lifting lugs or transport saddles. Overhangs of about a fifth of the length give the smallest "
            "stress."
        ),
        "formulas_latex": [
            r"w = \frac{DAF\,m\,g}{L}",
            r"R_2 = \frac{w\,L\,(L/2 - a)}{L - a - b},\qquad R_1 = w\,L - R_2",
            r"M_1 = -\frac{w\,a^2}{2},\qquad M_2 = -\frac{w\,b^2}{2},\qquad M_s = R_1\,(x_0 - a) - "
            r"\frac{w\,x_0^2}{2},\quad x_0 = \frac{R_1}{w}",
            r"\sigma_b = \frac{M_{max}}{Z},\qquad Z = \frac{\pi\,(D_o^4 - D_i^4)}{32\,D_o}",
        ],
    },
    "mechanical/V-6604": {
        "group": "vessel-supports",
        "slug": "v-6604-transport-saddle-loads",
        "guidance": (
            "Use this when a horizontal vessel travels by road, rail or sea on two saddles: with the "
            "acceleration factors from the carrier it gives the forces the lashings must hold, the highest "
            "and lowest saddle loads and whether a saddle or one side of its base lifts."
        ),
        "formulas_latex": [
            r"F_l = a_l\,W,\qquad F_t = a_t\,W,\qquad W = m\,g",
            r"R_{max} = \frac{W\,(1 + a_v)}{2} + \frac{F_l\,h}{L},\qquad R_{min} = \frac{W\,(1 - a_v)}{2} - "
            r"\frac{F_l\,h}{L}",
            r"E = \frac{W\,(1 \pm a_v)}{4} \pm \frac{F_t\,h}{2\,b}",
            r"\frac{M_r}{M_o} = \frac{W\,(1 - a_v)\,b}{2\,F_t\,h}",
        ],
    },
    "mechanical/V-7012": {
        "group": "vessel-stress",
        "slug": "v-7012-rainflow-cycle-counting",
        "guidance": (
            "Use this when the stress at a point does not cycle at one constant range: give the sequence of "
            "peaks and valleys and it counts the cycles by the rainflow method, lists them, and reduces them "
            "to an equivalent range and, with one point of an S-N line, a damage sum."
        ),
        "formulas_latex": [
            r"\Delta\sigma_{eq} = \left(\frac{\sum n_i\,\Delta\sigma_i^{\,m}}{\sum n_i}\right)^{1/m}",
            r"D = \frac{n_r \sum n_i\,\Delta\sigma_i^{\,m}}{N_{ref}\,\Delta\sigma_{ref}^{\,m}}",
        ],
    },
    "mechanical/V-7013": {
        "group": "vessel-stress",
        "slug": "v-7013-thermal-ratchet-limit",
        "guidance": (
            "Use this for a shell that sees a temperature difference through its wall on every start-up or "
            "shutdown while under pressure: it gives the largest thermal stress range that will not make the "
            "wall grow a little with every cycle, and how much of it your range uses."
        ),
        "formulas_latex": [
            r"X = \frac{P_m}{S_y},\qquad S_Q = Y\,S_y",
            r"\text{linear:}\quad Y = \frac{1}{X}\ (X < 0.5),\qquad Y = 4\,(1 - X)\ (0.5 \le X \le 1)",
            r"\text{parabolic:}\quad Y = \frac{1}{0.1224 + 0.9944\,X^2}\ (X < 0.615),\qquad Y = 5.2\,(1 - X)\ "
            r"(0.615 \le X \le 1)",
        ],
    },
    "mechanical/V-7014": {
        "group": "vessel-stress",
        "slug": "v-7014-misalignment-stress-factor",
        "guidance": (
            "Use this when a butt weld has offset or peaking and you need its effect on stress for a fatigue "
            "or fitness-for-service assessment: it gives the stress magnification factor from the offset and "
            "from the angular misalignment."
        ),
        "formulas_latex": [
            r"K_e = \frac{3 e}{t}",
            r"y = \frac{l\,\alpha}{2},\qquad \beta = \frac{2 l}{t}\sqrt{\frac{3\,\sigma_m}{E}}",
            r"K_\alpha = \frac{3 y}{t}\,\frac{\tanh(\beta/2)}{\beta/2}\ \text{(fixed)},\qquad K_\alpha = "
            r"\frac{6 y}{t}\,\frac{\tanh\beta}{\beta}\ \text{(pinned)}",
            r"K_m = 1 + K_e + K_\alpha",
        ],
    },
    "mechanical/V-7015": {
        "group": "vessel-stress",
        "slug": "v-7015-thermal-shock-stress",
        "guidance": (
            "Use this to screen a sudden temperature change, such as cold liquid entering a hot vessel, "
            "quenching, or steam admitted to a cold line: it gives the largest surface stress, first as the "
            "upper bound and then reduced for the real heat transfer coefficient. Use the result in a fatigue "
            "or brittle fracture assessment."
        ),
        "formulas_latex": [
            r"\sigma_0 = \frac{E\,\alpha\,|\Delta T|}{1-\nu}",
            r"Bi = \frac{h\,a}{k}",
            r"\sigma_{max} = \frac{\sigma_0}{1.5 + 3.25/Bi - 0.5\,e^{-16/Bi}}",
        ],
    },
    "mechanical/V-7018": {
        "group": "vessel-stress",
        "slug": "v-7018-larson-miller-parameter",
        "guidance": (
            "Use this to compare creep exposure at different temperatures: it turns a temperature and a time "
            "into the Larson-Miller parameter and gives the time at another temperature that uses up the same "
            "rupture life, for example to judge what a period of overheating has cost."
        ),
        "formulas_latex": [
            r"P = \frac{T_1\left(C + \log_{10} t_1\right)}{1000}",
            r"t_2 = 10^{\,1000\,P/T_2 - C}",
        ],
    },
    "mechanical/V-7101": {
        "group": "vessel-stress",
        "slug": "v-7101-stress-category-limits",
        "guidance": (
            "Use this after a finite element stress linearization to check the results against the ASME "
            "VIII-2 elastic analysis limits: general membrane against S, local membrane and membrane plus "
            "bending against 1.5 S, and the primary plus secondary range against 3 S."
        ),
        "formulas_latex": [
            r"P_m \le S",
            r"P_L \le S_{PL},\qquad P_L + P_b \le S_{PL},\qquad S_{PL} = 1.5\,S\ \left(\text{or}\ "
            r"\max(1.5\,S,\ S_y)\right)",
            r"P_L + P_b + Q \le S_{PS},\qquad S_{PS} = 3\,S\ \left(\text{or}\ \max(3\,S,\ 2\,S_y)\right)",
        ],
    },
    "mechanical/V-7102": {
        "group": "vessel-stress",
        "slug": "v-7102-stress-linearization",
        "guidance": (
            "Use this on finite element results: give one stress component at points along a line through the "
            "wall and it splits it into the membrane, bending and peak parts that design-by-analysis limits "
            "are written for. Repeat for each component, then combine them."
        ),
        "formulas_latex": [
            r"\sigma_m = \frac{1}{t}\int_0^t \sigma\,dx",
            r"\sigma_b = \frac{6}{t^2}\int_0^t \sigma\left(\frac{t}{2} - x\right)dx",
            r"\sigma_F = \sigma_{surface} - \left(\sigma_m \pm \sigma_b\right)",
        ],
    },
    "mechanical/V-7103": {
        "group": "vessel-stress",
        "slug": "v-7103-equivalent-stress-von-mises",
        "guidance": (
            "Use this to turn the stress components at a point into one value to compare with an allowable "
            "or yield stress: von Mises for the European and current ASME design-by-analysis rules, Tresca "
            "(stress intensity) for the older ASME rules and GB/T 4732. For a shell under pressure enter the "
            "hoop, axial and radial stresses; leave the shear stresses out when the axes are principal axes."
        ),
        "formulas_latex": [
            r"\sigma_e = \sqrt{\sigma_x^2 + \sigma_y^2 + \sigma_z^2 - \sigma_x\sigma_y - \sigma_y\sigma_z "
            r"- \sigma_z\sigma_x + 3\,(\tau_{xy}^2 + \tau_{yz}^2 + \tau_{zx}^2)}",
            r"\sigma_1 \ge \sigma_2 \ge \sigma_3:\ \text{eigenvalues of the stress tensor}",
            r"S = \sigma_1 - \sigma_3,\qquad \tau_{max} = \frac{S}{2}",
        ],
    },
    "mechanical/V-7104": {
        "group": "vessel-stress",
        "slug": "v-7104-triaxial-stress-limit",
        "guidance": (
            "Use this in an ASME VIII-2 elastic design-by-analysis check for protection against local "
            "failure: it adds the three primary principal stresses at a point and compares the sum with four "
            "times the allowable stress."
        ),
        "formulas_latex": [
            r"\sigma_1 + \sigma_2 + \sigma_3 \le 4\,S",
        ],
    },
    "mechanical/V-7109": {
        "group": "vessel-stress",
        "slug": "v-7109-shell-revolution-membrane",
        "guidance": (
            "Use this to see how the membrane stress varies over a head or a toroidal shell: where an "
            "ellipsoidal or torispherical head goes into hoop compression, how much higher the stress is on "
            "the inside of a bend or toroidal vessel, or the stress at a given section of a cone. It is the "
            "theory behind the head formulas of the codes, not a code check."
        ),
        "formulas_latex": [
            r"\sigma_\varphi = \frac{P\,r_\theta}{2\,t},\qquad \sigma_\theta = \frac{P\,r_\theta}{t}\left(1 - "
            r"\frac{r_\theta}{2\,r_\varphi}\right)",
            r"\text{ellipsoid: } r_\theta = \frac{\sqrt{a^4 - x^2\,(a^2-b^2)}}{b},\qquad r_\varphi = "
            r"\frac{r_\theta^3\,b^2}{a^4}",
            r"\text{torispherical: crown } r_\theta = r_\varphi = L \text{ for } x \le \frac{L\,(D/2 - r_k)}{L"
            r" - r_k};\quad \text{knuckle } r_\varphi = r_k,\ r_\theta = \frac{x\,r_k}{x - D/2 + r_k}",
            r"\text{torus: } \sigma_\varphi = \frac{P\,r}{2\,t}\,\frac{x + R_0}{x},\qquad \sigma_\theta = "
            r"\frac{P\,r}{2\,t}",
            r"\text{cone: } r_\theta = \frac{x}{\cos\alpha},\qquad r_\varphi = \infty",
            r"\sigma_e = \sqrt{\sigma_\theta^2 - \sigma_\theta\,\sigma_\varphi + \sigma_\varphi^2}",
        ],
    },
    "mechanical/V-7110": {
        "group": "vessel-stress",
        "slug": "v-7110-clad-thermal-stress",
        "guidance": (
            "Use this for clad or weld-overlaid shells: from the two expansion coefficients and the "
            "temperature change since the stress-free state it gives the stress in the cladding and in the "
            "base metal. Compare the cladding stress with its yield strength to see if it cycles plastically."
        ),
        "formulas_latex": [
            r"\Delta\varepsilon = \left(\alpha_b - \alpha_c\right)\left(T - T_0\right)",
            r"\sigma_c = \frac{\Delta\varepsilon}{\dfrac{1 - \nu_c}{E_c} + \dfrac{t_c}{t_b}\,\dfrac{1 - "
            r"\nu_b}{E_b}}",
            r"\sigma_b = -\sigma_c\,\frac{t_c}{t_b}",
        ],
    },
    "mechanical/V-8007": {
        "group": "exchanger-mechanical",
        "slug": "v-8007-gb-tube-stability-stress",
        "guidance": (
            "Use this when the tubes of a fixed-tubesheet or floating-head exchanger go into axial "
            "compression: it gives the allowable compressive stress of a plain tube from its section, the "
            "unsupported spans between tubesheets and baffles, the modulus and the yield strength."
        ),
        "formulas_latex": [
            r"C_r = \pi\sqrt{\dfrac{2E^t}{R_{eL}^t}},\quad i = 0.25\sqrt{d^2 + (d - 2\delta_t)^2}",
            r"l_{cr} = \dfrac{L}{2}\ \text{(no baffles)};\quad l_{cr} = \max\left(\dfrac{a}{\sqrt{2}},\ "
            r"c\right)\ \text{(baffled)}",
            r"[\sigma]_{cr}^t = \dfrac{\pi^2 E^t}{1.5\,(l_{cr}/i)^2}\ \left(C_r \le "
            r"\dfrac{l_{cr}}{i}\right);\quad [\sigma]_{cr}^t = \dfrac{R_{eL}^t}{1.5}\left(1 - "
            r"\dfrac{l_{cr}/i}{2C_r}\right)\ \left(C_r > \dfrac{l_{cr}}{i}\right)",
            r"[\sigma]_{cr}^t \le [\sigma]_t^t",
        ],
    },
    "mechanical/V-8008": {
        "group": "exchanger-mechanical",
        "slug": "v-8008-differential-expansion-force",
        "guidance": (
            "Use this for a fixed-tubesheet exchanger to see how large the thermal load between shell and "
            "tubes is when they run at different metal temperatures or are made of different materials, "
            "and so whether an expansion joint, a floating head or U-tubes should be considered. It treats "
            "the tubesheets as rigid and leaves the pressure loads out."
        ),
        "formulas_latex": [
            r"F = \frac{\alpha_t\,(T_t - T_0) - \alpha_s\,(T_s - T_0)}{\dfrac{1}{E_s A_s} + \dfrac{1}{E_t A_t}}",
            r"\sigma_s = \frac{F}{A_s},\qquad \sigma_t = -\frac{F}{A_t}",
            r"A_s = \frac{\pi}{4}\left[D_o^2 - (D_o - 2t_s)^2\right],\qquad "
            r"A_t = N_t\,\frac{\pi}{4}\left[d_o^2 - (d_o - 2t_t)^2\right]",
            r"\Delta = \left[\alpha_t\,(T_t - T_0) - \alpha_s\,(T_s - T_0)\right] L",
        ],
    },
    "mechanical/V-8111": {
        "group": "exchanger-mechanical",
        "slug": "v-8111-gb-tubesheet-minimum-thickness",
        "guidance": (
            "Use this before or after the tubesheet strength calculation of a GB/T 151 exchanger: it gives "
            "the minimum tubesheet thickness for the tube diameter and the kind of tube joint, and the "
            "smallest nominal thickness once corrosion allowances and groove depths are added."
        ),
        "formulas_latex": [
            r"\delta_{min} = d\ \text{(expanded, explosive or highly toxic media)};\quad 0.75d\ (d \le 25),\ "
            r"0.70d\ (25 < d < 50),\ 0.65d\ (d \ge 50\ \mathrm{mm})\ \text{(expanded, other media)}",
            r"\delta_{min} = 12\ \mathrm{mm}\ \text{(welded)}",
            r"\delta_n \ge \max(\delta,\ \delta_{min}) + C_s + C_t",
        ],
    },
    "mechanical/V-8112": {
        "group": "exchanger-mechanical",
        "slug": "v-8112-tube-count-layout",
        "guidance": (
            "Use this at the start of an exchanger design to see how many tubes a shell holds, or how large "
            "the bundle and shell must be for the tubes the heat transfer needs. It covers triangular and "
            "square layouts with up to eight tube passes. The final count comes from the tube layout drawing."
        ),
        "formulas_latex": [
            r"N_t = K_1\left(\frac{D_b}{d_o}\right)^{n_1}\left(\frac{1.25\,d_o}{P_t}\right)^2,\qquad "
            r"D_b = d_o\left[\frac{N_t}{K_1\,(1.25\,d_o/P_t)^2}\right]^{1/n_1}",
            r"N_{max} = \frac{0.78\,(D_b - d_o)^2}{C_1\,P_t^2},\qquad C_1 = 0.866 \text{ (triangular) or } 1 "
            r"\text{ (square)}",
            r"N_r = \frac{D_b}{P_t},\qquad D_s = D_b + c",
        ],
    },
    "mechanical/V-8306": {
        "group": "exchanger-mechanical",
        "slug": "v-8306-gb-pass-partition-thickness",
        "guidance": (
            "Use this to size the pass partition plate of an exchanger channel for the pressure difference "
            "between tube passes, with the dimension factor B read from table 8-2 of GB/T 151 for the edge "
            "conditions."
        ),
        "formulas_latex": [
            r"\delta = b\sqrt{\dfrac{\Delta p\,B}{1.5\,[\sigma]^t}}",
            r"\Delta p_{max} = \dfrac{1.5\,[\sigma]^t\,\delta_n^2}{B\,b^2}",
        ],
    },
    "mechanical/V-8307": {
        "group": "exchanger-mechanical",
        "slug": "v-8307-gb-impingement-entrance-area",
        "guidance": (
            "Use this at a shell-side nozzle of a shell-and-tube exchanger: it tells from the nozzle momentum "
            "flux whether an impingement plate or rods are required, gives the smallest plate size, and "
            "checks the shell and bundle entrance or exit areas against the momentum flux limit."
        ),
        "formulas_latex": [
            r"\rho v^2 > 2230\ \text{(non-erosive single phase)}\ \text{or}\ 740\ \text{(erosive or boiling "
            r"liquid)}\ \mathrm{kg/(m\,s^2)}:\ \text{protection required}",
            r"L_p \ge \max(d_i + 50\ \mathrm{mm},\ 1.2\,d_i)",
            r"A_s = \pi d_i h + F_1\,\dfrac{\pi d_i^2}{4}\,\dfrac{S - d}{F_2 S}",
            r"A_t = B_s (D_i - D_L) + (B_s K - A_p)\,\dfrac{S - d}{F_2 S} + A_L",
            r"\rho v^2\ \text{through}\ A_s\ \text{and}\ A_t \le 5950\ \mathrm{kg/(m\,s^2)}",
        ],
    },
    "mechanical/V-8308": {
        "group": "exchanger-mechanical",
        "slug": "v-8308-gb-channel-cover-thickness",
        "guidance": (
            "Use this for the bolted flat cover of an exchanger channel: it gives the thickness for the "
            "operating and bolt-up cases, the thickness that limits the deflection when the channel has a "
            "pass partition, and the centre deflection of a chosen thickness."
        ),
        "formulas_latex": [
            r"L_G = \dfrac{D_b - D_G}{2},\quad K_{op} = 0.3 + \dfrac{1.78\,W_p L_G}{p_c D_G^3},\quad K_a = "
            r"\dfrac{1.78\,W_a L_G}{p_c D_G^3}",
            r"\delta_p = \max\left(D_G\sqrt{\dfrac{K_{op}\,p_c}{[\sigma]^t\phi}},\ "
            r"D_G\sqrt{\dfrac{K_a\,p_c}{[\sigma]\phi}}\right)",
            r"\delta_p \ge D_G\left[\dfrac{D_G}{E^t [Y]}\left(0.0435\,p_c + \dfrac{0.5\,[\sigma]_b^t A_b "
            r"L_G}{D_G^3}\right)\right]^{1/3}\ \text{(with a partition)}",
            r"[Y] = 0.8\ \mathrm{mm}\ (DN \le 600);\quad \dfrac{DN}{800}\ \mathrm{mm} \le 2.0\ \mathrm{mm}\ "
            r"(DN > 600)",
            r"y = \dfrac{D_G}{E^t \delta_{ep}^3}\left[0.0435\,D_G^3 p_c + 0.25\,[\sigma]_b^t A_b (D_b - "
            r"D_G)\right]",
        ],
    },
    "mechanical/V-8312": {
        "group": "exchanger-mechanical",
        "slug": "v-8312-tube-wall-pressure",
        "guidance": (
            "Use this to confirm that a chosen exchanger tube gauge carries the tube-side pressure inside and "
            "the shell-side pressure outside after mill tolerance and corrosion, including thick tubes with "
            "Do/t below 10."
        ),
        "formulas_latex": [
            r"t = t_n (1 - u) - c",
            r"t_r = \frac{P\,D_o/2}{S E + 0.4 P},\quad P_{max} = \frac{S E\,t}{D_o/2 - 0.4\,t}",
            r"D_o/t \ge 10:\quad P_a = \frac{4 B}{3\,(D_o/t)}",
            r"D_o/t < 10:\quad P_a = \min\!\left[\left(\frac{2.167}{D_o/t} - 0.0833\right) B,\ \frac{2 "
            r"S'}{D_o/t}\left(1 - \frac{1}{D_o/t}\right)\right],\quad S' = \min(2 S,\ 0.9\,S_y)",
        ],
    },
    "mechanical/V-8313": {
        "group": "exchanger-mechanical",
        "slug": "v-8313-u-bend-wall-thickness",
        "guidance": (
            "Use this when choosing the tube gauge for the inner rows of a U-tube bundle: it gives the wall "
            "needed before bending so that the thinned outside of the bend still meets the straight-tube "
            "requirement."
        ),
        "formulas_latex": [
            r"t_0 = t_1\left(1 + \frac{d_o}{4 R}\right)",
            r"t_b = \frac{t_n}{1 + d_o/(4 R)},\quad \tau = 1 - \frac{1}{1 + d_o/(4 R)}",
        ],
    },
    "mechanical/V-8314": {
        "group": "exchanger-mechanical",
        "slug": "v-8314-tube-characteristics",
        "guidance": (
            "Use this in place of a tube data table: enter the outside diameter and the wall thickness or "
            "BWG gauge and read the bore, flow area, surface per metre, mass per metre and the section "
            "properties needed for velocity, area and vibration calculations."
        ),
        "formulas_latex": [
            r"d_i = d_o - 2s,\qquad A_i = \frac{\pi d_i^2}{4},\qquad A_m = \frac{\pi\,(d_o^2 - d_i^2)}{4}",
            r"a_o = \pi d_o,\qquad a_i = \pi d_i,\qquad m' = \rho_m\,A_m",
            r"I = \frac{\pi\,(d_o^4 - d_i^4)}{64},\qquad r = \sqrt{I/A_m}",
        ],
    },
    "mechanical/V-8315": {
        "group": "exchanger-mechanical",
        "slug": "v-8315-gb-tube-pullout-load",
        "guidance": (
            "Use this for a U-tube exchanger to check the tube-to-tubesheet joint: it gives the axial stress "
            "in the tubes from shell-side and tube-side pressure, the pull-out load on the joint and the "
            "allowable pull-out load for an expanded or welded joint."
        ),
        "formulas_latex": [
            r"a = \pi\,\delta_t\,(d - \delta_t)",
            r"\sigma_t = -(p_s - p_t)\dfrac{\pi d^2}{4a} - p_t\quad (p_t = 0;\ p_s = 0;\ \text{both})",
            r"q = \dfrac{|\sigma_t|\,a}{\pi d\,l} \le [q]\ \text{(welded, ungrooved expanded)};\quad "
            r"|\sigma_t| \le [q]\ \text{(grooved expanded)}",
            r"[q] = (0.5,\ 0.6\ \text{or}\ 0.7)\cdot\min([\sigma]_r^t,\ [\sigma]_t^t)\ \text{by kind of "
            r"joint};\quad 2\ \mathrm{MPa}\ \text{(ungrooved expansion)}",
        ],
    },
    "mechanical/V-8316": {
        "group": "exchanger-mechanical",
        "slug": "v-8316-mean-metal-temperatures",
        "guidance": (
            "Use this before the tubesheet or expansion joint design of a fixed tubesheet exchanger: it gives "
            "the mean metal temperature of the tubes and of the shell from the stream temperatures and the "
            "film and fouling resistances."
        ),
        "formulas_latex": [
            r"\text{smaller-range stream at its arithmetic mean; the other } \Delta T_m \text{ away}",
            r"x_t = \frac{\frac{d_o}{d_i}\left(\frac{1}{h_i} + R_{fi}\right) + "
            r"\frac{R_w}{2}}{\frac{d_o}{d_i}\left(\frac{1}{h_i} + R_{fi}\right) + R_w + R_{fo} + "
            r"\frac{1}{h_o}}",
            r"T_{tm} = T_t + x_t\,(T_s - T_t),\qquad T_{sm} = T_s",
        ],
    },
    "mechanical/V-8317": {
        "group": "exchanger-mechanical",
        "slug": "v-8317-gb-longitudinal-baffle-thickness",
        "guidance": (
            "Use this for the longitudinal baffle of a two-pass shell: it gives the minimum thickness by the "
            "way the baffle is sealed to the shell and the thickness needed for the pressure difference "
            "between the two shell passes."
        ),
        "formulas_latex": [
            r"\delta = b\sqrt{\dfrac{\Delta p\,B}{1.5\,[\sigma]^t}}",
            r"\delta_{req} = \max(\delta,\ 6\ \mathrm{mm}\ \text{(sealing strips)},\ 8\ \mathrm{mm}\ "
            r"\text{(welded)})",
            r"\Delta p_{max} = \dfrac{1.5\,[\sigma]^t\,\delta_n^2}{B\,b^2}",
        ],
    },
    "mechanical/V-8319": {
        "group": "exchanger-mechanical",
        "slug": "v-8319-exchanger-mass-estimate",
        "guidance": (
            "Use this early in a project to estimate what a shell-and-tube exchanger weighs empty and full of "
            "water, for the layout, the crane and the foundation, and to get the tube-side and shell-side "
            "volumes. Add an allowance for heads, tubesheets, baffles and nozzles."
        ),
        "formulas_latex": [
            r"m_s = \frac{\pi\,(D_o^2 - D_i^2)}{4}\,L\,\rho_s,\qquad m_t = N\,\frac{\pi\,(d_o^2 - "
            r"d_i^2)}{4}\,l\,\rho_t",
            r"V_t = N\,\frac{\pi\,d_i^2}{4}\,l,\qquad V_s = \frac{\pi\,D_i^2}{4}\,L - N\,\frac{\pi\,d_o^2}{4}\,l",
            r"m_e = m_s + m_t + m_x,\qquad m_f = m_e + (V_t + V_s)\,\rho_w",
        ],
    },
    "mechanical/V-8320": {
        "group": "exchanger-mechanical",
        "slug": "v-8320-bundle-pulling-force",
        "guidance": (
            "Use this for an exchanger with a removable bundle: it gives the force to design the pulling eyes "
            "and the extractor for, as the larger of sliding friction and the multiple of the bundle weight "
            "your specification asks for, and the bearing pressure under the skid bars."
        ),
        "formulas_latex": [
            r"W = m\,g,\qquad F_\mu = \mu\,W",
            r"F = \max\left(F_\mu,\ n\,W\right),\qquad F_e = \frac{F}{N}",
            r"p_s = \frac{W}{A_s}",
        ],
    },
    "mechanical/V-8401": {
        "group": "exchanger-mechanical",
        "slug": "v-8401-tube-natural-frequency",
        "guidance": (
            "Use this as the first step of a tube vibration check: the natural frequency of the longest "
            "unsupported span, usually in the inlet, outlet or window region. Compare it with the vortex "
            "shedding and buffeting frequencies and use it for the critical velocity of fluid-elastic "
            "instability."
        ),
        "formulas_latex": [
            r"f_0 = \frac{\lambda^2}{2\pi L^2}\sqrt{\frac{E\,I}{m_e}},\qquad \lambda^2 = 9.870,\ 15.42,\ 22.37",
            r"m_e = \rho_m\frac{\pi\,(d_o^2 - d_i^2)}{4} + \rho_i\frac{\pi d_i^2}{4} + C_m\,\rho_o\frac{\pi d_o^2}{4}",
            r"f_n = f_0\sqrt{1 + \frac{F}{F_{cr}}},\qquad F_{cr} = \frac{K^2 E\,I}{L^2},\quad K = \pi,\ 4.493,\ 2\pi",
            r"I = \frac{\pi\,(d_o^4 - d_i^4)}{64}",
        ],
    },
    "mechanical/V-8402": {
        "group": "exchanger-mechanical",
        "slug": "v-8402-gb-tube-damping",
        "guidance": (
            "Use this to estimate the logarithmic decrement of a heat exchanger tube for a vibration check to "
            "GB/T 151 annex C: in a gas it needs only the baffle thickness and the spans; in a liquid or a "
            "two-phase mixture also the tube mass, its natural frequency and the fluid properties. The result "
            "feeds the fluidelastic instability and amplitude calculations."
        ),
        "formulas_latex": [
            r"\delta_V = 0.314\,\dfrac{n-1}{n}\left(\dfrac{t_b}{l_m}\right)^{0.5}\ \text{(gas)}",
            r"\delta = 5.57\,\dfrac{d_o}{m}\left(\dfrac{\rho_l^2\nu_l}{f_1}\right)^{0.5} C_e + "
            r"138.2\,\dfrac{n-1}{n}\,\dfrac{\rho_l d_o^2}{f_1 m}\left(\dfrac{t_b}{l_m}\right)^{0.6} "
            r"\ge 0.0377\ \text{(liquid)}",
            r"\delta_{TP} = 5.57\,\dfrac{d_o}{m}\left(\dfrac{\rho_{TP}^2\nu_{TP}}{f_1}\right)^{0.5} "
            r"C_e + 0.314\,\dfrac{\rho_l "
            r"d_o^2}{m}\,f(\varepsilon_g)\,C_e\,\dfrac{\sigma_t}{\sigma_{20}} + \delta_V\ "
            r"\text{(two-phase)}",
            r"\rho_{TP} = \rho_l(1-\varepsilon_g) + \rho_g\varepsilon_g;\quad \nu_{TP} = "
            r"\dfrac{1}{(1-\varepsilon_g)/\nu_l + \varepsilon_g/\nu_g}",
        ],
    },
    "mechanical/V-8404": {
        "group": "exchanger-mechanical",
        "slug": "v-8404-fluidelastic-instability-velocity",
        "guidance": (
            "Use this in a tube vibration check: it gives the crossflow velocity above which the tubes of a "
            "span become unstable and compares your shell-side velocity with it. Run it for every unsupported "
            "span."
        ),
        "formulas_latex": [
            r"V_c = K\,f_n\,d\,\sqrt{\frac{m\,\delta}{\rho\,d^2}}",
        ],
    },
    "mechanical/V-8405": {
        "group": "exchanger-mechanical",
        "slug": "v-8405-tube-vortex-shedding",
        "guidance": (
            "Use this in a tube vibration check: it gives the vortex shedding frequency for your crossflow "
            "velocity, tells you how close it is to the tube natural frequency, and estimates the amplitude "
            "if the tube locks in."
        ),
        "formulas_latex": [
            r"f_{vs} = \frac{S\,V}{d}",
            r"y = \frac{C_L\,\rho\,d\,V^2}{2\pi^2\,\delta\,f_n^2\,m}",
        ],
    },
    "mechanical/V-8406": {
        "group": "exchanger-mechanical",
        "slug": "v-8406-gb-turbulent-buffeting",
        "guidance": (
            "Use this for the turbulent buffeting check of a tube bundle in gas crossflow to GB/T 151 annex "
            "C: it gives the dominant buffeting frequency, its ratio to the tube natural frequency and, with "
            "the damping and tube mass, the amplitude to compare with 2 % of the tube diameter."
        ),
        "formulas_latex": [
            r"f_t = \dfrac{V d_o}{l\,T}\left[3.05\left(1-\dfrac{d_o}{T}\right)^2 + 0.28\right]",
            r"y_t = \dfrac{C_F\,\rho_o d_o V^2}{8\pi\,\delta^{0.5} f_1^{1.5} m}",
            r"C_F = 0.022\ (f_1 \le 40),\quad 0.04 - 0.00045 f_1\ (40 < f_1 < 88),\quad 0\ (f_1 \ge "
            r"88)\ \text{at the inlet}",
            r"C_F = 0.012\ (f_1 \le 40),\quad 0.022 - 0.00025 f_1\ (40 < f_1 < 88),\quad 0\ (f_1 \ge "
            r"88)\ \text{away from the inlet}",
            r"y_t \le 0.02\,d_o",
        ],
    },
    "mechanical/V-8407": {
        "group": "exchanger-mechanical",
        "slug": "v-8407-acoustic-resonance-frequency",
        "guidance": (
            "Use this for an exchanger or air heater with gas on the shell side: it gives the acoustic "
            "frequencies of the gas across the shell and tells you whether a vortex shedding frequency is "
            "close enough to one of them to cause loud resonance."
        ),
        "formulas_latex": [
            r"c = \sqrt{\frac{\gamma P}{\rho}}",
            r"\sigma = 0.9069\left(\frac{d}{p}\right)^2 \text{ or } 0.7854\left(\frac{d}{p}\right)^2,\qquad "
            r"c_e = \frac{c}{\sqrt{1 + \sigma}}",
            r"f_{an} = \frac{n\,c_e}{2w},\qquad n = 1, 2, 3",
            r"0.8 \le \frac{f_e}{f_{an}} \le 1.2 \;\Rightarrow\; \text{resonance possible}",
        ],
    },
    "mechanical/V-8504": {
        "group": "exchanger-mechanical",
        "slug": "v-8504-finned-tube-geometry",
        "guidance": (
            "Use this for finned tubes of air coolers, economisers and gas heaters: the outside surface per "
            "metre, the finned-area ratio and the share of fin area needed for the fin efficiency, and for "
            "a bundle the total surface, the face area and the free-flow fraction for the air velocity."
        ),
        "formulas_latex": [
            r"A_f = n\left[\frac{\pi\,(d_f^2 - d_r^2)}{2} + \pi\,d_f\,t\right]",
            r"A_r = \pi\,d_r\,(1 - n\,t),\qquad A = A_f + A_r",
            r"\beta = \frac{A}{\pi\,d_r}",
            r"\sigma = \frac{S_T - d_r - n\,t\,(d_f - d_r)}{S_T}",
            r"A_b = A\,L\,N_w\,N_L,\qquad A_{fr} = N_w\,S_T\,L",
        ],
    },
    "mechanical/V-9001": {
        "group": "exchanger-thermal",
        "slug": "v-9001-stream-heat-duty",
        "guidance": (
            "Use this first when sizing or checking a heat exchanger: the heat one stream takes up or gives "
            "off from its flow, specific heat and temperatures, or the outlet temperature it reaches for a "
            "known duty. Run it for the hot and the cold side; the two duties must agree. For a stream that "
            "condenses or boils add the latent heat and the fraction that changes phase."
        ),
        "formulas_latex": [
            r"Q = \dot{m}\,c_p\,|T_2 - T_1| + \dot{m}\,x\,h_{fg}",
            r"T_2 = T_1 \pm \frac{Q - \dot{m}\,x\,h_{fg}}{\dot{m}\,c_p}",
            r"C = \dot{m}\,c_p",
        ],
    },
    "mechanical/V-9002": {
        "group": "exchanger-thermal",
        "slug": "v-9002-log-mean-temperature-difference",
        "guidance": (
            "Use this for the driving temperature difference of a heat exchanger when all four inlet and "
            "outlet temperatures are known. Counterflow gives the largest value for given temperatures. "
            "For shell-and-tube exchangers with several tube passes, multiply the counterflow value by the "
            "correction factor F."
        ),
        "formulas_latex": [
            r"\Delta T_{lm} = \frac{\Delta T_1 - \Delta T_2}{\ln(\Delta T_1/\Delta T_2)}",
            r"\Delta T_1 = T_{h1} - T_{c2},\quad \Delta T_2 = T_{h2} - T_{c1}",
            r"\Delta T_1 = T_{h1} - T_{c1},\quad \Delta T_2 = T_{h2} - T_{c2}",
        ],
    },
    "mechanical/V-9003": {
        "group": "exchanger-thermal",
        "slug": "v-9003-lmtd-correction-factor",
        "guidance": (
            "Use this for a shell-and-tube exchanger with two or more tube passes: it gives the factor F "
            "that reduces the counterflow log mean temperature difference, in place of reading the F chart. "
            "Start with one shell pass; if F is below about 0.75 to 0.8, or no result is possible, raise the "
            "number of shells in series."
        ),
        "formulas_latex": [
            r"P = \frac{T_{c2} - T_{c1}}{T_{h1} - T_{c1}},\quad R = \frac{T_{h1} - T_{h2}}{T_{c2} - T_{c1}},\quad "
            r"S = \sqrt{R^2 + 1}",
            r"W = \left(\frac{1 - P\,R}{1 - P}\right)^{1/N},\quad P_1 = \frac{W - 1}{W - R};\qquad "
            r"P_1 = \frac{P}{N - (N - 1)\,P}\ \ (R = 1)",
            r"F = \frac{S\,\ln\dfrac{1 - P_1}{1 - R\,P_1}}"
            r"{(R - 1)\,\ln\dfrac{2 - P_1\,(R + 1 - S)}{2 - P_1\,(R + 1 + S)}}",
            r"F = \frac{\sqrt{2}\,P_1}{(1 - P_1)\,\ln\dfrac{2 - P_1\,(2 - \sqrt{2})}{2 - P_1\,(2 + \sqrt{2})}}"
            r"\ \ (R = 1)",
            r"\Delta T_m = F\,\Delta T_{lm}",
        ],
    },
    "mechanical/V-9006": {
        "group": "exchanger-thermal",
        "slug": "v-9006-effectiveness-ntu-method",
        "guidance": (
            "Use this when the outlet temperatures are not known: give the UA of an existing exchanger and "
            "the heat capacity rates of the two streams to get its effectiveness, the duty and both outlet "
            "temperatures. Or give the effectiveness you need and get the NTU and UA to provide. The heat "
            "capacity rate is mass flow times specific heat."
        ),
        "formulas_latex": [
            r"NTU = \frac{UA}{C_{min}},\quad C_r = \frac{C_{min}}{C_{max}},\quad "
            r"Q = \varepsilon\,C_{min}\,(T_{h1} - T_{c1})",
            r"\varepsilon = \frac{1 - e^{-NTU\,(1 - C_r)}}{1 - C_r\,e^{-NTU\,(1 - C_r)}};\qquad "
            r"\varepsilon = \frac{NTU}{1 + NTU}\ \ (C_r = 1)",
            r"\varepsilon = \frac{1 - e^{-NTU\,(1 + C_r)}}{1 + C_r}",
            r"\varepsilon_1 = 2\left[1 + C_r + S\,\frac{1 + e^{-NTU_1 S}}{1 - e^{-NTU_1 S}}\right]^{-1},\quad "
            r"S = \sqrt{1 + C_r^2},\quad NTU_1 = \frac{NTU}{n}",
            r"\varepsilon = \frac{G - 1}{G - C_r},\quad G = \left(\frac{1 - \varepsilon_1 C_r}{1 - \varepsilon_1}"
            r"\right)^n;\qquad \varepsilon = \frac{n\,\varepsilon_1}{1 + (n - 1)\,\varepsilon_1}\ \ (C_r = 1)",
            r"\varepsilon = 1 - \exp\left[\frac{NTU^{0.22}}{C_r}\left(e^{-C_r\,NTU^{0.78}} - 1\right)\right]",
            r"\varepsilon = \frac{1}{C_r}\left\{1 - \exp\left[-C_r\left(1 - e^{-NTU}\right)\right]\right\}",
            r"\varepsilon = 1 - \exp\left[-\frac{1}{C_r}\left(1 - e^{-C_r\,NTU}\right)\right]",
            r"\varepsilon = 1 - e^{-NTU}\ \ (C_r = 0)",
        ],
    },
    "mechanical/V-9007": {
        "group": "exchanger-thermal",
        "slug": "v-9007-tema-shell-effectiveness",
        "guidance": (
            "Use this to rate a shell-and-tube exchanger whose shell is not a plain E type with two tube "
            "passes: for split-flow (G, H) and divided-flow (J) shells it returns the temperature "
            "effectiveness, the equivalent F factor and, with the inlet temperatures, the outlets and the "
            "duty."
        ),
        "formulas_latex": [
            r"R_1 = \frac{C_1}{C_2},\qquad NTU_1 = \frac{UA}{C_1},\qquad P_1 = f(NTU_1,\ R_1),\qquad P_2 = "
            r"P_1\,R_1",
            r"P_1 = \frac{2}{1 + R_1 + \sqrt{1 + R_1^2}\,\coth\left(\dfrac{NTU_1\sqrt{1 + "
            r"R_1^2}}{2}\right)}\quad \text{(E shell, 2 passes)}",
            r"F = \frac{1}{(1 - R_1)\,NTU_1}\,\ln\frac{1 - R_1 P_1}{1 - P_1}",
            r"T_2 = T_1 - P_1\,(T_1 - t_1),\qquad t_2 = t_1 + P_2\,(T_1 - t_1),\qquad Q = P_1\,C_1\,|T_1 - t_1|",
        ],
    },
    "mechanical/V-9008": {
        "group": "exchanger-thermal",
        "slug": "v-9008-overall-heat-transfer-coefficient",
        "guidance": (
            "Use this to combine the film coefficients on the two sides of a tube, the fouling resistances "
            "and the tube wall into the overall coefficient U used in Q = U·A·ΔT. The result is on the "
            "outside tube surface, the usual basis for shell-and-tube exchangers. It also shows which "
            "resistance controls."
        ),
        "formulas_latex": [
            r"\frac{1}{U_o} = \frac{1}{h_o} + R_{fo} + \frac{d_o\,\ln(d_o/d_i)}{2\,k} + "
            r"\frac{d_o}{d_i}\left(R_{fi} + \frac{1}{h_i}\right)",
            r"\frac{1}{U_c} = \frac{1}{h_o} + \frac{d_o\,\ln(d_o/d_i)}{2\,k} + \frac{d_o}{d_i\,h_i}",
            r"U_i = U_o\,\frac{d_o}{d_i},\quad d_i = d_o - 2\,s",
        ],
    },
    "mechanical/V-9009": {
        "group": "exchanger-thermal",
        "slug": "v-9009-fouling-resistance-data",
        "guidance": (
            "Use this when you need a fouling resistance for the overall heat transfer coefficient and have "
            "no plant data or client specification: pick the fluid and take the typical range from Coulson "
            "and Richardson, designing with the dirty end."
        ),
        "formulas_latex": [
            r"R_f = \frac{1}{h_f}",
        ],
    },
    "mechanical/V-9010": {
        "group": "exchanger-thermal",
        "slug": "v-9010-typical-overall-coefficients",
        "guidance": (
            "Use this for a first estimate of the overall coefficient when sizing a shell and tube exchanger "
            "before any film coefficients are known: pick the fluid pair and take the typical range, then "
            "confirm with V-9008."
        ),
        "formulas_latex": [
            r"A_{max} = \frac{Q}{U_{min}\,\Delta T_m},\quad A_{min} = \frac{Q}{U_{max}\,\Delta T_m}",
        ],
    },
    "mechanical/V-9011": {
        "group": "exchanger-thermal",
        "slug": "v-9011-fouling-allowance-excess-area",
        "guidance": (
            "Use this to compare fouling allowances stated in different ways. Give the clean overall "
            "coefficient and one of: fouling resistance, fouled coefficient, cleanliness factor or percent "
            "excess area; the other three are returned. Excess area is the fairest measure: the same "
            "fouling resistance costs far more area on a high coefficient than on a low one."
        ),
        "formulas_latex": [
            r"\frac{1}{U_d} = \frac{1}{U_c} + R_f",
            r"CF = \frac{U_d}{U_c}",
            r"OS = \frac{U_c}{U_d} - 1 = U_c\,R_f",
            r"OD = \frac{U_d}{U_{req}} - 1",
        ],
    },
    "mechanical/V-1304": {
        "group": "vessel-basics",
        "slug": "v-1304-en-hydrostatic-test-pressure",
        "guidance": (
            "Use this for the minimum hydrostatic test pressure of a vessel under the European Pressure "
            "Equipment Directive, designed for example to EN 13445. Give the maximum allowable pressure and "
            "the nominal design stresses at test and design temperature. The factor 1.43 governs unless the "
            "design stress falls by more than about 13 % at the design temperature."
        ),
        "formulas_latex": [
            r"P_t = \max\left(1.25\,PS\,\frac{f_a}{f_t},\ 1.43\,PS\right)",
            r"\frac{f_a}{f_t} > \frac{1.43}{1.25} = 1.144",
        ],
    },
    "mechanical/V-9004": {
        "group": "exchanger-thermal",
        "slug": "v-9004-crossflow-correction-factor",
        "guidance": (
            "Use this for the mean temperature difference of a single-pass crossflow exchanger: an air "
            "cooler or finned coil with one tube row or pass, or a plate-fin core. Choose whether each "
            "fluid is mixed: a fluid inside separate tubes or fin channels is unmixed; a fluid flowing "
            "freely across bare tubes is mixed."
        ),
        "formulas_latex": [
            r"P = \frac{T_{c2} - T_{c1}}{T_{h1} - T_{c1}},\quad R = \frac{T_{h1} - T_{h2}}{T_{c2} - T_{c1}}",
            r"F = \frac{NTU_{cf}}{NTU_x},\quad NTU_{cf} = \frac{1}{1 - R}\ln\frac{1 - P\,R}{1 - P};\qquad "
            r"NTU_{cf} = \frac{P}{1 - P}\ \ (R = 1)",
            r"\varepsilon(NTU_x,\,C_r) = P\ \ \text{(the stream with the smaller heat capacity rate)}",
            r"\varepsilon = \frac{1}{C_r\,NTU}\sum_{k=0}^{\infty}\left[1 - e^{-NTU}\sum_{j=0}^{k}\frac{NTU^j}{j!}\right]"
            r"\left[1 - e^{-C_r NTU}\sum_{j=0}^{k}\frac{(C_r\,NTU)^j}{j!}\right]",
            r"\varepsilon = \frac{1}{C_r}\left\{1 - \exp\left[-C_r\left(1 - e^{-NTU}\right)\right]\right\};\qquad "
            r"\varepsilon = 1 - \exp\left[-\frac{1}{C_r}\left(1 - e^{-C_r\,NTU}\right)\right]",
            r"\frac{1}{\varepsilon} = \frac{1}{1 - e^{-NTU}} + \frac{C_r}{1 - e^{-C_r\,NTU}} - \frac{1}{NTU}",
            r"\Delta T_m = F\,\Delta T_{lm}",
        ],
    },
    "mechanical/V-9005": {
        "group": "exchanger-thermal",
        "slug": "v-9005-temperature-cross-shells",
        "guidance": (
            "Use this at the start of a shell-and-tube design to see whether the outlet temperatures cross "
            "and how many shells in series the duty needs. Give the four terminal temperatures and the "
            "lowest correction factor you accept, usually 0.75 to 0.8."
        ),
        "formulas_latex": [
            r"\Delta T_x = T_{c2} - T_{h2}",
            r"N = \min\{n : F(P, R, n) \ge F_{min}\}",
            r"\Delta T_m = F\,\Delta T_{lm}",
        ],
    },
    "mechanical/V-9012": {
        "group": "exchanger-thermal",
        "slug": "v-9012-tube-wall-temperature",
        "guidance": (
            "Use this for the metal temperature of a tube for the mechanical design, or for the surface "
            "temperature a fluid sees, to judge boiling, freezing, coking or the viscosity at the wall. "
            "Give the bulk temperatures of both fluids at the section of interest. The wall lies closer to "
            "the fluid with the higher film coefficient."
        ),
        "formulas_latex": [
            r"q_o = U_o\,(T_o - T_i),\quad \frac{1}{U_o} = \frac{1}{h_o} + R_{fo} + \frac{d_o\ln(d_o/d_i)}{2\,k} + "
            r"\frac{d_o}{d_i}\left(R_{fi} + \frac{1}{h_i}\right)",
            r"T_{so} = T_o - \frac{q_o}{h_o},\quad T_{wo} = T_{so} - q_o\,R_{fo}",
            r"T_{wi} = T_{wo} - q_o\,\frac{d_o\ln(d_o/d_i)}{2\,k},\quad T_{si} = T_{wi} - q_o\,\frac{d_o}{d_i}\,R_{fi}",
            r"T_{fo} = \frac{T_o + T_{so}}{2},\quad T_{fi} = \frac{T_i + T_{si}}{2},\quad "
            r"T_{wm} = \frac{T_{wo} + T_{wi}}{2}",
        ],
    },
    "mechanical/V-9013": {
        "group": "exchanger-thermal",
        "slug": "v-9013-preliminary-exchanger-sizing",
        "guidance": (
            "Use this for a first estimate of the size of a tubular exchanger: the area from the duty, an "
            "assumed overall coefficient and the mean temperature difference, then the number of tubes of "
            "a chosen length. Repeat it once the film coefficients, and with them the real overall "
            "coefficient, are known."
        ),
        "formulas_latex": [
            r"A = \frac{Q}{U\,\Delta T_m}",
            r"N_t = \frac{A}{\pi\,d_o\,L}\quad\text{or}\quad L = \frac{A}{N_t\,\pi\,d_o}",
            r"A_{inst} = N_t\,\pi\,d_o\,L",
        ],
    },
    "mechanical/V-9014": {
        "group": "exchanger-thermal",
        "slug": "v-9014-weighted-temperature-difference",
        "guidance": (
            "Use this for a condenser with desuperheating or subcooling, a vaporiser with preheating, or any "
            "exchanger whose temperature curve has a kink, where one log mean temperature difference over "
            "the end temperatures is wrong. Split the duty at the kinks, enter each zone as a row, and read "
            "the surface of each zone, the total and the weighted temperature difference."
        ),
        "formulas_latex": [
            r"\Delta T_i = \frac{\Delta T_1 - \Delta T_2}{\ln(\Delta T_1/\Delta T_2)}\quad\text{for each zone, "
            r"counterflow}",
            r"A = \sum_i \frac{Q_i}{U_i\,\Delta T_i}",
            r"\Delta T_w = \frac{Q}{\sum_i Q_i/\Delta T_i},\qquad Q = \sum_i Q_i",
            r"U_m = \frac{Q}{A\,\Delta T_w}",
        ],
    },
    "mechanical/V-9015": {
        "group": "exchanger-thermal",
        "slug": "v-9015-property-reference-temperature",
        "guidance": (
            "Use this before looking up fluid properties for a heat transfer calculation: it gives the mean, "
            "film and caloric temperatures of a stream and the factors that correct the film coefficient and "
            "the friction factor for the different viscosity at the wall."
        ),
        "formulas_latex": [
            r"T_m = \frac{T_{in} + T_{out}}{2},\qquad T_f = \frac{T_m + T_w}{2},\qquad T_c = T_{low} + "
            r"F_c\,(T_{high} - T_{low})",
            r"\varphi_h = \left(\frac{\mu}{\mu_w}\right)^{0.14}",
            r"\varphi_f = \left(\frac{\mu}{\mu_w}\right)^{-0.14}\ \text{(turbulent)},\qquad "
            r"\left(\frac{\mu}{\mu_w}\right)^{-0.25}\ \text{(laminar)}",
        ],
    },
    "mechanical/V-9016": {
        "group": "exchanger-thermal",
        "slug": "v-9016-natural-convection-coefficient",
        "guidance": (
            "Use this for the heat loss or gain of a surface in still air or liquid: tank and vessel walls, "
            "roofs and bottoms, bare pipes and ducts, heating coils and immersed bodies. Take the fluid "
            "properties at the mean of surface and fluid temperature. In air, add the radiation coefficient."
        ),
        "formulas_latex": [
            r"Ra = Gr\,Pr,\qquad Gr = \frac{g\,\beta\,|T_s - T_f|\,L^3}{\nu^2},\qquad \nu = \frac{\mu}{\rho},"
            r"\qquad Pr = \frac{c_p\,\mu}{k}",
            r"Nu = \left\{0.825 + \frac{0.387\,Ra^{1/6}}{\left[1 + (0.492/Pr)^{9/16}\right]^{8/27}}\right\}^2"
            r"\quad\text{(vertical plate)}",
            r"Nu = \left\{0.60 + \frac{0.387\,Ra^{1/6}}{\left[1 + (0.559/Pr)^{9/16}\right]^{8/27}}\right\}^2"
            r"\quad\text{(horizontal cylinder)}",
            r"Nu = 2 + \frac{0.589\,Ra^{1/4}}{\psi^{4/9}}\left[1 + \frac{7.44\times10^{-8}\,Ra}{\psi^{16/9}}"
            r"\right]^{1/12},\quad \psi = 1 + (0.469/Pr)^{9/16}\quad\text{(sphere)}",
            r"Nu = 0.54\,Ra^{1/4}\ (Ra \le 10^7)\ \text{or}\ 0.15\,Ra^{1/3}\quad\text{(horizontal plate, layer "
            r"free to leave)};\qquad Nu = 0.27\,Ra^{1/4}\quad\text{(layer trapped)}",
            r"h = \frac{Nu\,k}{L}",
        ],
    },
    "mechanical/V-9017": {
        "group": "exchanger-thermal",
        "slug": "v-9017-radiation-two-surfaces",
        "guidance": (
            "Use this for the radiant heat flow between two surfaces: a hot vessel or pipe and the room, two "
            "facing walls, an inner and an outer shell, or any pair with a known view factor. The radiation "
            "coefficient it returns can be added to the convection coefficient of the same surface."
        ),
        "formulas_latex": [
            r"Q = A_1\,\mathcal{F}\,\sigma\,(T_1^4 - T_2^4),\quad T \text{ in K}",
            r"\frac{1}{\mathcal{F}} = \frac{1-\varepsilon_1}{\varepsilon_1} + \frac{1}{F_{12}} + "
            r"\frac{A_1}{A_2}\,\frac{1-\varepsilon_2}{\varepsilon_2}",
            r"\text{parallel plates: } F_{12} = 1,\ A_1 = A_2;\quad \text{enclosed body: } F_{12} = 1;\quad "
            r"\text{small body: } \mathcal{F} = \varepsilon_1",
            r"h_r = \mathcal{F}\,\sigma\,(T_1^2 + T_2^2)(T_1 + T_2)",
        ],
    },
    "mechanical/V-9018": {
        "group": "exchanger-thermal",
        "slug": "v-9018-lumped-transient-conduction",
        "guidance": (
            "Use this to estimate how fast a wall, a flange or another metal part follows a change of fluid "
            "temperature: it gives the temperature after a time or the time to reach a temperature, and the "
            "Biot number that says whether treating the part as uniform is justified."
        ),
        "formulas_latex": [
            r"Bi = \frac{h\,L_c}{k},\qquad \tau = \frac{\rho\,c\,L_c}{h}",
            r"T = T_\infty + \left(T_0 - T_\infty\right) e^{-t/\tau}",
            r"t_t = -\tau\,\ln\frac{T_t - T_\infty}{T_0 - T_\infty}",
        ],
    },
    "mechanical/V-9101": {
        "group": "exchanger-thermal",
        "slug": "v-9101-tube-side-velocity-passes",
        "guidance": (
            "Use this to check the velocity in the tubes of a shell-and-tube exchanger for a chosen number "
            "of tubes and tube passes, or to find how many passes bring the velocity up to a target. Liquids "
            "in steel tubes usually run at about 1 to 2.5 m/s; the Reynolds number tells whether the flow "
            "is turbulent, which the usual film coefficient correlations need."
        ),
        "formulas_latex": [
            r"a_p = \frac{N_t}{N_p}\,\frac{\pi\,d_i^2}{4},\qquad d_i = d_o - 2s",
            r"G = \frac{\dot m}{a_p},\qquad v = \frac{G}{\rho}",
            r"Re = \frac{G\,d_i}{\mu}",
        ],
    },
    "mechanical/V-9102": {
        "group": "exchanger-thermal",
        "slug": "v-9102-tube-side-film-coefficient",
        "guidance": (
            "Use this for the film coefficient inside the tubes of a shell-and-tube or double-pipe exchanger "
            "once the tube count and passes are chosen. It covers turbulent, transitional and laminar flow "
            "and corrects for the viscosity at the wall. The result, referred to the outside surface, goes "
            "into the overall coefficient."
        ),
        "formulas_latex": [
            r"Re = \frac{G\,d_i}{\mu},\qquad G = \frac{\dot m\,N_p}{N_t\,\pi d_i^2/4},\qquad Pr = \frac{c_p\,\mu}{k}",
            r"Nu = \frac{(f/8)(Re-1000)\,Pr}{1 + 12.7\sqrt{f/8}\,(Pr^{2/3}-1)}"
            r"\left[1 + \left(\frac{d_i}{L}\right)^{2/3}\right]\varphi,\quad f = (0.790\ln Re - 1.64)^{-2}"
            r"\quad (Re \ge 2300)",
            r"Nu = \left[3.66 + \frac{0.0668\,Gz}{1 + 0.04\,Gz^{2/3}}\right]\varphi,\quad "
            r"Gz = Re\,Pr\,\frac{d_i}{L}\quad (Re < 2300)",
            r"\varphi = \left(\frac{\mu}{\mu_w}\right)^{0.14};\ \text{without } L \text{ the entry factor is } 1",
            r"h_i = \frac{Nu\,k}{d_i},\qquad h_{io} = h_i\,\frac{d_i}{d_o}",
        ],
    },
    "mechanical/V-9103": {
        "group": "exchanger-thermal",
        "slug": "v-9103-tube-side-pressure-drop",
        "guidance": (
            "Use this to check the tube-side pressure drop of a shell-and-tube exchanger against the "
            "allowed value: friction in the tubes, the losses in the headers at each pass and the nozzles. "
            "The header losses are entered as velocity heads per pass, since the design texts differ; with "
            "many passes they can be most of the total."
        ),
        "formulas_latex": [
            r"\Delta P_f = f\,\frac{N_p\,L}{d_i}\,\frac{\rho v^2}{2}\,\frac{1}{\varphi},\quad "
            r"\varphi = \left(\frac{\mu}{\mu_w}\right)^m,\quad m = 0.14\ \text{turbulent},\ 0.25\ \text{laminar}",
            r"\Delta P_r = K_r\,N_p\,\frac{\rho v^2}{2}",
            r"\Delta P_n = K_n\,\frac{\rho v_n^2}{2}",
            r"\Delta P_t = \Delta P_f + \Delta P_r + \Delta P_n",
        ],
    },
    "mechanical/V-9201": {
        "group": "exchanger-thermal",
        "slug": "v-9201-kern-shell-side-coefficient",
        "guidance": (
            "Use this for a first estimate of the shell-side film coefficient of a baffled shell-and-tube "
            "exchanger with 25 % cut segmental baffles. Kern's method is quick but ignores leakage and "
            "bypass streams, so treat the result as approximate and check the final design with a "
            "stream-analysis method."
        ),
        "formulas_latex": [
            r"a_s = \frac{D_s\,(P_t - d_o)\,B}{P_t},\qquad G_s = \frac{\dot m}{a_s}",
            r"D_e = \frac{4P_t^2}{\pi d_o} - d_o\ \text{(square)},\qquad "
            r"D_e = \frac{2\sqrt{3}\,P_t^2}{\pi d_o} - d_o\ \text{(triangular)}",
            r"Re = \frac{G_s\,D_e}{\mu},\qquad Pr = \frac{c_p\,\mu}{k}",
            r"h_o = 0.36\,\frac{k}{D_e}\,Re^{0.55}\,Pr^{1/3}\left(\frac{\mu}{\mu_w}\right)^{0.14}",
        ],
    },
    "mechanical/V-9202": {
        "group": "exchanger-thermal",
        "slug": "v-9202-kern-shell-pressure-drop",
        "guidance": (
            "Use this for a first estimate of the shell-side pressure drop of a baffled shell-and-tube "
            "exchanger, to see how baffle spacing and tube pitch trade pressure drop against the film "
            "coefficient. Kern's method tends to overestimate the pressure drop; nozzle losses are extra."
        ),
        "formulas_latex": [
            r"\Delta P_s = \frac{f\,G_s^2\,(N_b+1)\,D_s}{2\,\rho\,D_e\,\varphi},\qquad "
            r"\varphi = \left(\frac{\mu}{\mu_w}\right)^{0.14}",
            r"f = \exp(0.576 - 0.19\ln Re),\qquad Re = \frac{G_s\,D_e}{\mu}",
            r"G_s = \frac{\dot m}{a_s},\qquad a_s = \frac{D_s\,(P_t - d_o)\,B}{P_t}",
        ],
    },
    "mechanical/V-9203": {
        "group": "exchanger-thermal",
        "slug": "v-9203-tube-bank-crossflow-zukauskas",
        "guidance": (
            "Use this for a gas or liquid flowing across a bank of plain tubes in a duct, as in economisers, "
            "air heaters and tubular coolers: it gives the mean film coefficient on the tubes for aligned "
            "or staggered rows. For the shell side of a baffled exchanger use Kern's method instead."
        ),
        "formulas_latex": [
            r"Nu = C_2\,C\,Re_{max}^{\,m}\,Pr^{0.36}\left(\frac{Pr}{Pr_w}\right)^{0.25},\qquad h = \frac{Nu\,k}{d_o}",
            r"Re_{max} = \frac{\rho\,V_{max}\,d_o}{\mu},\qquad V_{max} = V\,\frac{S_T}{S_T - d_o}",
            r"V_{max} = V\,\frac{S_T}{2\,(S_D - d_o)}\ \text{ when }\ "
            r"S_D = \sqrt{S_L^2 + (S_T/2)^2} < \frac{S_T + d_o}{2}\quad\text{(staggered)}",
        ],
    },
    "mechanical/V-9204": {
        "group": "exchanger-thermal",
        "slug": "v-9204-tube-bank-pressure-drop",
        "guidance": (
            "Use this for the pressure a gas or liquid loses crossing a bank of plain tubes, as in "
            "economisers, air heaters and tube coils in ducts. Give the approach velocity, the pitches and "
            "the number of rows; allow a margin, since published correlations differ."
        ),
        "formulas_latex": [
            r"\Delta p = 4\,f'\,N_L\,\frac{\rho\,V_{max}^2}{2}\left(\frac{\mu_w}{\mu}\right)^{0.14}",
            r"f' = \left[0.25 + \frac{0.118}{\left((S_T - d_o)/d_o\right)^{1.08}}\right] Re_{max}^{-0.16}",
            r"f' = \left[0.044 + \frac{0.08\,S_L/d_o}{\left((S_T - d_o)/d_o\right)^{0.43 + "
            r"1.13\,d_o/S_L}}\right] Re_{max}^{-0.15}",
            r"Re_{max} = \frac{\rho\,V_{max}\,d_o}{\mu},\qquad V_{max} = V\,\frac{S_T}{S_T - d_o}",
        ],
    },
    "mechanical/V-9205": {
        "group": "exchanger-thermal",
        "slug": "v-9205-shell-side-geometry",
        "guidance": (
            "Use this to get the shell-side areas of a baffled bundle from its drawing dimensions: the "
            "crossflow, window, leakage and bypass areas and the tube rows crossed, which the Bell-Delaware "
            "factors and pressure drop need as inputs."
        ),
        "formulas_latex": [
            r"D_{ctl} = D_{otl} - D_t,\qquad \theta_{ds} = 2\arccos(1 - 2B_c),\qquad \theta_{ctl} = "
            r"2\arccos\frac{D_s\,(1 - 2B_c)}{D_{ctl}}",
            r"S_m = L_{bc}\left[(D_s - D_{otl}) + \frac{D_{ctl}}{X_t}\,g\right]",
            r"F_w = \frac{\theta_{ctl} - \sin\theta_{ctl}}{2\pi},\qquad F_c = 1 - 2F_w",
            r"S_{tb} = \frac{\pi}{4}\left[(D_t + L_{tb})^2 - D_t^2\right]N_t\,(1 - F_w),\qquad S_{sb} = \pi "
            r"D_s\,\frac{L_{sb}}{2}\left(1 - \frac{\theta_{ds}}{2\pi}\right)",
            r"F_{sbp} = \frac{L_{bc}\left[(D_s - D_{otl}) + L_{pl}\right]}{S_m}",
            r"S_w = \frac{\pi}{4}D_s^2\,\frac{\theta_{ds} - \sin\theta_{ds}}{2\pi} - N_t\,F_w\,\frac{\pi}{4}D_t^2",
            r"N_c = \frac{D_s\,(1 - 2B_c)}{X_l},\qquad N_{cw} = \frac{0.8}{X_l}\left[D_s B_c - \frac{D_s - "
            r"D_{ctl}}{2}\right]",
        ],
    },
    "mechanical/V-9207": {
        "group": "exchanger-thermal",
        "slug": "v-9207-bell-delaware-corrections",
        "guidance": (
            "Use this to turn an ideal tube bank coefficient into the real shell-side coefficient of a "
            "baffled exchanger: it gives the five Bell-Delaware factors and shows which one (leakage, bypass, "
            "baffle cut, end spacing or laminar flow) costs the most."
        ),
        "formulas_latex": [
            r"J_c = 0.55 + 0.72\,F_c",
            r"J_l = 0.44\,(1 - r_s) + \left[1 - 0.44\,(1 - r_s)\right]e^{-2.2\,r_{lm}},\qquad r_{lm} = "
            r"\frac{S_{sb} + S_{tb}}{S_m},\quad r_s = \frac{S_{sb}}{S_{sb} + S_{tb}}",
            r"J_b = \exp\left\{-C\,F_{sbp}\left[1 - "
            r"\left(\frac{2N_{ss}}{N_c}\right)^{1/3}\right]\right\},\qquad C = 1.25\ (1.35 \text{ for } Re < "
            r"100)",
            r"J_s = \frac{(N_b - 1) + (L_{bi}/L_{bc})^{1-n} + (L_{bo}/L_{bc})^{1-n}}{(N_b - 1) + L_{bi}/L_{bc}"
            r" + L_{bo}/L_{bc}},\qquad n = 0.6\ (1/3 \text{ for } Re < 100)",
            r"J_r = \left(\frac{10}{N_{ct}}\right)^{0.18}\ (Re < 20),\qquad J_r = 1\ (Re > 100),\qquad J_r \ge 0.4",
            r"h_s = h_{id}\,J_c\,J_l\,J_b\,J_s\,J_r",
        ],
    },
    "mechanical/V-9208": {
        "group": "exchanger-thermal",
        "slug": "v-9208-bell-delaware-pressure-drop",
        "guidance": (
            "Use this for the shell-side pressure drop of a baffled exchanger once you have the pressure drop "
            "of an ideal tube bank section: it adds the crossflow sections, the windows and the end zones "
            "with their leakage and bypass corrections and shows where the pressure drop is spent."
        ),
        "formulas_latex": [
            r"R_l = \exp\left[-1.33\,(1 + r_s)\,r_{lm}^{\,p}\right],\qquad p = 0.8 - 0.15\,(1 + r_s)",
            r"R_b = \exp\left\{-3.7\,F_{sbp}\left[1 - \left(\frac{2N_{ss}}{N_c}\right)^{1/3}\right]\right\}",
            r"R_s = \left(\frac{L_{bc}}{L_{bi}}\right)^{1.8} + \left(\frac{L_{bc}}{L_{bo}}\right)^{1.8}",
            r"\Delta p_c = (N_b - 1)\,\Delta p_{bi}\,R_b\,R_l",
            r"\Delta p_w = N_b\,(2 + 0.6\,N_{cw})\,\frac{G_w^2}{2\rho}\,R_l,\qquad G_w = \frac{\dot "
            r"m}{\sqrt{S_m\,S_w}}",
            r"\Delta p_e = \Delta p_{bi}\left(1 + \frac{N_{cw}}{N_c}\right)R_b\,R_s",
            r"\Delta p_s = \Delta p_c + \Delta p_w + \Delta p_e",
        ],
    },
    "mechanical/V-9211": {
        "group": "exchanger-thermal",
        "slug": "v-9211-nozzle-pressure-drop",
        "guidance": (
            "Use this when sizing exchanger nozzles: it gives the velocity, the momentum flux and the "
            "pressure lost in the inlet and outlet nozzles, to add to the tube-side or shell-side pressure "
            "drop, and flags when the inlet momentum flux calls for impingement protection."
        ),
        "formulas_latex": [
            r"v = \frac{\dot m}{\rho\,\pi d^2/4}",
            r"\Delta P_n = K_{in}\,\frac{\rho_{in} v_{in}^2}{2} + K_{out}\,\frac{\rho_{out} v_{out}^2}{2}",
        ],
    },
    "mechanical/V-9301": {
        "group": "exchanger-thermal",
        "slug": "v-9301-film-condensation-nusselt",
        "guidance": (
            "Use this for the condensing film coefficient of a pure vapour on a vertical wall or tube, or on "
            "the outside of horizontal tubes in a bundle, for a first design of a condenser. It is the "
            "laminar film theory; it does not cover vapour with non-condensable gas, high vapour velocity "
            "or condensation inside horizontal tubes."
        ),
        "formulas_latex": [
            r"h = 0.943\left[\frac{\rho_l(\rho_l-\rho_v)\,g\,h_{fg}\,k_l^3}{\mu_l\,(T_{sat}-T_w)\,L}\right]^{1/4}"
            r"\quad\text{(vertical)}",
            r"h_1 = 0.729\left[\frac{\rho_l(\rho_l-\rho_v)\,g\,h_{fg}\,k_l^3}{\mu_l\,(T_{sat}-T_w)\,d_o}\right]^{1/4},"
            r"\quad h = h_1\,N^{-1/6}\quad\text{(horizontal tubes)}",
            r"h'_{fg} = h_{fg} + 0.68\,c_p\,(T_{sat}-T_w)",
            r"\Gamma = \frac{q\,L}{h_{fg}},\qquad Re_f = \frac{4\,\Gamma}{\mu_l}\quad\text{(vertical)}",
        ],
    },
    "mechanical/V-9302": {
        "group": "exchanger-thermal",
        "slug": "v-9302-condensation-inside-tubes",
        "guidance": (
            "Use this for vapour condensing inside tubes, as in air-cooled condensers, tube-side condensers "
            "and refrigerant condensers: give the flow in one tube, the vapour fraction and the liquid "
            "properties. The value is local, so evaluate it at several vapour fractions along the tube and "
            "average."
        ),
        "formulas_latex": [
            r"G = \frac{\dot m}{\pi D^2/4},\qquad Re_{lo} = \frac{G\,D}{\mu_l}",
            r"\text{Shah: } h = 0.023\,Re_{lo}^{0.8}\,Pr_l^{0.4}\,\frac{k_l}{D}\left[(1-x)^{0.8} + "
            r"\frac{3.8\,x^{0.76}(1-x)^{0.04}}{P_r^{0.38}}\right]",
            r"\text{Akers: } Re_e = Re_{lo}\left[(1-x) + x\sqrt{\rho_l/\rho_v}\right],\quad Nu = "
            r"0.0265\,Re_e^{0.8}Pr_l^{1/3}\ (Re_e > 5\times10^4),\ \ 5.03\,Re_e^{1/3}Pr_l^{1/3}",
            r"\text{Boyko-Kruzhilin: } h = 0.021\,\frac{k_l}{D}\,Re_{lo}^{0.8}\,Pr_l^{0.43}\sqrt{1 + "
            r"x\left(\frac{\rho_l}{\rho_v} - 1\right)}",
        ],
    },
    "mechanical/V-9304": {
        "group": "exchanger-thermal",
        "slug": "v-9304-nucleate-pool-boiling",
        "guidance": (
            "Use this to estimate the boiling coefficient on the outside of a tube or a heated surface in a "
            "kettle reboiler, evaporator or boiler: give the wall superheat or the heat flux and one of three "
            "correlations. Compare two methods, since they scatter widely, and check the heat flux against "
            "the critical value."
        ),
        "formulas_latex": [
            r"\text{Rohsenow: } q = "
            r"\mu_l\,h_{fg}\sqrt{\frac{g\,(\rho_l-\rho_v)}{\sigma}}\left[\frac{c_p\,\Delta "
            r"T_e}{C_{sf}\,h_{fg}\,Pr_l^{\,n}}\right]^3",
            r"\text{Mostinski: } h = 0.00417\,P_c^{0.69}\,q^{0.7}\left(1.8\,P_r^{0.17} + 4\,P_r^{1.2} + "
            r"10\,P_r^{10}\right)",
            r"\text{Cooper: } h = 55\,P_r^{\,0.12 - 0.2\log_{10} R_p}\left(-\log_{10} P_r\right)^{-0.55} "
            r"M^{-0.5}\,q^{0.67}",
            r"h = \frac{q}{\Delta T_e}",
        ],
    },
    "mechanical/V-9305": {
        "group": "exchanger-thermal",
        "slug": "v-9305-critical-heat-flux",
        "guidance": (
            "Use this to find the heat flux at which nucleate boiling breaks down and a vapour film covers "
            "the surface, for a plate, a single horizontal tube or a kettle reboiler bundle. Keep the design "
            "heat flux well below it; the calculation returns the ratio when you give the operating heat "
            "flux."
        ),
        "formulas_latex": [
            r"q_{max} = K\,h_{fg}\sqrt{\rho_v}\left[\sigma\,g\,(\rho_l-\rho_v)\right]^{1/4}",
            r"R' = \frac{D_o}{2}\sqrt{\frac{g\,(\rho_l-\rho_v)}{\sigma}},\qquad K = 0.118\ (R' > 1.17),\quad "
            r"0.123\,R'^{-1/4}\ \text{otherwise}",
            r"\text{Mostinski: } q_{max} = 367\,P_c\,P_r^{0.35}\,(1-P_r)^{0.9}",
            r"\psi_b = \frac{D_b}{N\,D_o},\qquad \phi_b = \min(3.1\,\psi_b,\ 1),\qquad q_b = \phi_b\,q_{max}",
        ],
    },
    "mechanical/V-9306": {
        "group": "exchanger-thermal",
        "slug": "v-9306-flow-boiling-chen",
        "guidance": (
            "Use this for liquid boiling as it flows up a tube, as in thermosiphon reboilers and evaporators: "
            "it adds the convective part, raised by the vapour, to the nucleate boiling part, held back by "
            "the flow. Evaluate it at several vapour fractions along the tube."
        ),
        "formulas_latex": [
            r"h = S\,h_{nb} + F\,h_l",
            r"h_l = 0.023\,Re_l^{0.8}\,Pr_l^{0.4}\,\frac{k_l}{D},\qquad Re_l = \frac{G\,(1-x)\,D}{\mu_l}",
            r"X_{tt} = "
            r"\left(\frac{1-x}{x}\right)^{0.9}\left(\frac{\rho_v}{\rho_l}\right)^{0.5}\left(\frac{\mu_l}{\mu_v}\right)^{0.1},\qquad"
            r" F = \left(1 + X_{tt}^{-0.5}\right)^{1.78}",
            r"h_{nb} = \frac{0.00122\,k_l^{0.79}\,c_p^{0.45}\,\rho_l^{0.49}\,\Delta T_e^{0.24}\,\Delta "
            r"P_{sat}^{0.75}}{\sigma^{0.5}\,\mu_l^{0.29}\,h_{fg}^{0.24}\,\rho_v^{0.24}}",
            r"S = 0.9622 - 0.5822\,\arctan\!\left(\frac{Re_l\,F^{1.25}}{61\,800}\right)",
        ],
    },
    "mechanical/V-9309": {
        "group": "exchanger-thermal",
        "slug": "v-9309-falling-film-evaporation",
        "guidance": (
            "Use this for a falling-film evaporator with the liquid running down inside vertical tubes: it "
            "gives the film heat transfer coefficient by Chun and Seban, the wetting rate per tube perimeter, "
            "and whether the film at the bottom stays above the minimum wetting rate."
        ),
        "formulas_latex": [
            r"\Gamma = \frac{m}{N\,\pi\,d_i},\qquad Re = \frac{4\,\Gamma}{\mu},\qquad Pr = \frac{c_p\,\mu}{k}",
            r"h = 0.822\,Re^{-0.22}\,k\left(\frac{g}{\nu^2}\right)^{1/3}\quad (Re < 5800\,Pr^{-1.06})",
            r"h = 0.0038\,Re^{0.4}\,Pr^{0.65}\,k\left(\frac{g}{\nu^2}\right)^{1/3}",
            r"\Gamma_{min} = 1.69\left(\frac{\mu\,\rho}{g}\right)^{1/5}\left[\sigma\,(1 - \cos\theta)\right]^{3/5}",
        ],
    },
    "mechanical/V-9310": {
        "group": "exchanger-thermal",
        "slug": "v-9310-steam-consumption-condensate",
        "guidance": (
            "Use this to size the steam supply, control valve and steam trap of a heater, reboiler, jacket or "
            "coil: give the heat duty and the pressure in the steam space and it returns the steam flow and "
            "the condensate flow. Use the pressure after the control valve, where the latent heat is larger "
            "than at boiler pressure."
        ),
        "formulas_latex": [
            r"q = x\,h_{fg} + (h_f - h_c)",
            r"m_s = \frac{Q}{q}",
            r"V_c = m_s\,v_c",
        ],
    },
    "mechanical/V-9401": {
        "group": "exchanger-thermal",
        "slug": "v-9401-air-cooler-sizing",
        "guidance": (
            "Use this early in a project to see how big an air cooler will be: give the duty, the process "
            "temperatures, the design air temperature, an estimated overall coefficient and a number of rows. "
            "It returns the air flow, the face area and the number of tubes; try several numbers of rows."
        ),
        "formulas_latex": [
            r"Q = \dot m_a\,c_p\,(t_2 - t_1) = U\,A\,F\,\Delta T_{lm}",
            r"\Delta T_{lm} = \frac{(T_1 - t_2) - (T_2 - t_1)}{\ln\left[(T_1 - t_2)/(T_2 - t_1)\right]}",
            r"A_f = \frac{\dot m_a}{\rho_1\,V_f},\qquad A = N_r\,\frac{\pi\,d_o}{P_t}\,A_f",
            r"N_t = \frac{A}{\pi\,d_o\,L},\qquad W = \frac{A_f}{L}",
        ],
    },
    "mechanical/V-9402": {
        "group": "exchanger-thermal",
        "slug": "v-9402-fin-efficiency",
        "guidance": (
            "Use this for finned tubes, air coolers and other extended surfaces: the fin efficiency of a "
            "straight fin, a pin or an annular fin on a tube, and with the share of fin area the efficiency "
            "of the whole finned surface that goes into the overall coefficient. The annular fin uses "
            "Schmidt's approximation, good to a few percent."
        ),
        "formulas_latex": [
            r"\eta_f = \frac{\tanh X}{X}",
            r"X = m\left(L + \frac{t}{2}\right),\quad m = \sqrt{\frac{2h}{k\,t}}\quad\text{(straight fin)}",
            r"X = m\left(L + \frac{d}{4}\right),\quad m = \sqrt{\frac{4h}{k\,d}}\quad\text{(pin fin)}",
            r"X = m\,r_i\,\varphi,\quad \varphi = \left(\frac{r_{oc}}{r_i}-1\right)"
            r"\left[1 + 0.35\ln\frac{r_{oc}}{r_i}\right]\quad\text{(annular fin)}",
            r"\eta_o = 1 - \frac{A_f}{A}\,(1-\eta_f)",
        ],
    },
    "mechanical/V-9403": {
        "group": "exchanger-thermal",
        "slug": "v-9403-air-side-coefficient",
        "guidance": (
            "Use this for the air side of an air-cooled heat exchanger or any bank of round tubes with high "
            "circular fins: give the face velocity and the fin and tube dimensions. With the fin conductivity "
            "it also returns the coefficient on the bare tube surface, ready for the overall coefficient."
        ),
        "formulas_latex": [
            r"V_{max} = \frac{V_f\,P_t}{\min\left[P_t - d_r - \frac{2 h_f t_f}{p_f},\ \ 2\left(\sqrt{P_l^2 + "
            r"P_t^2/4} - d_r - \frac{2 h_f t_f}{p_f}\right)\right]}",
            r"Nu = "
            r"0.134\,Re^{0.681}\,Pr^{1/3}\left(\frac{s}{h_f}\right)^{0.2}\left(\frac{s}{t_f}\right)^{0.1134},\qquad"
            r" s = p_f - t_f",
            r"h = \frac{Nu\,k}{d_r}",
            r"h_o = h\,\frac{\eta_f A_f + A_r}{A_o}",
        ],
    },
    "mechanical/V-9404": {
        "group": "exchanger-thermal",
        "slug": "v-9404-air-side-pressure-drop",
        "guidance": (
            "Use this to find the static pressure the fan of an air-cooled heat exchanger must overcome "
            "across the finned tube bundle, from the face velocity, the fin and tube dimensions and the "
            "number of rows. Add the losses of the plenum, fan ring and any louvres."
        ),
        "formulas_latex": [
            r"K_f = "
            r"4.567\,Re^{-0.242}\left(\frac{A}{A_o}\right)^{0.504}\left(\frac{P_t}{d_r}\right)^{-0.376}\left(\frac{P_l}{d_r}\right)^{-0.546}",
            r"K_a = 1 + \sigma^2",
            r"\Delta p = \left(K_a + N_r K_f\right)\frac{\rho\,V_{max}^2}{2}",
        ],
    },
    "mechanical/V-9405": {
        "group": "exchanger-thermal",
        "slug": "v-9405-air-cooler-correction",
        "guidance": (
            "Use this for an air cooler or finned coil with a few tube rows, to get the mean temperature "
            "difference from the terminal temperatures for the actual number of rows and passes instead of "
            "the ideal crossflow of V-9004."
        ),
        "formulas_latex": [
            r"P = \dfrac{\Delta T_{outside}}{T_{h1} - T_{c1}},\quad R = \dfrac{\Delta T_{tube}}{\Delta "
            r"T_{outside}},\quad K = 1 - e^{-NTU/N}",
            r"P = \dfrac{1}{R}\left[1 - e^{-K R}\right]\quad \text{(one row)}",
            r"P = \dfrac{1}{R}\left[1 - e^{-2 K R}\left(1 + R K^2\right)\right]\quad \text{(two rows, one pass)}",
            r"P = \dfrac{1}{R}\left\{1 - e^{-3 K R}\left[1 + R K^2 (3 - K) + \tfrac{3}{2} R^2 "
            r"K^4\right]\right\}\quad \text{(three rows, one pass)}",
            r"P = \dfrac{1}{R}\left\{1 - e^{-4 K R}\left[1 + R K^2 (6 - 4K + K^2) + 4 R^2 K^4 (2 - K) + "
            r"\tfrac{8}{3} R^3 K^6\right]\right\}\quad \text{(four rows, one pass)}",
            r"P = \dfrac{1}{R}\left\{1 - \dfrac{1}{K/2 + (1 - K/2)\, e^{2 K R}}\right\}\quad \text{(two rows, "
            r"two passes)}",
            r"\xi = K\left[1 - \tfrac{K}{4} - R K \left(1 - \tfrac{K}{2}\right)\right] e^{K R} + \left(1 - "
            r"\tfrac{K}{2}\right)^2 e^{3 K R},\quad P = \dfrac{1}{R}\left(1 - \dfrac{1}{\xi}\right)\quad "
            r"\text{(three rows, three passes)}",
            r"\xi = \dfrac{\tfrac{R}{2} K^3 (4 - K + 2 R K^2) + e^{4 K R} + K\left(1 - \tfrac{K}{2} + "
            r"\tfrac{K^2}{8}\right)\left(1 - e^{4 K R}\right)}{(1 + R K^2)^2}\quad \text{(four rows, two "
            r"passes)}",
            r"\xi = \tfrac{K}{2}\left(1 - \tfrac{K}{2} + \tfrac{K^2}{4}\right) + K\left(1 - "
            r"\tfrac{K}{2}\right)\left[1 - 2 R K\left(1 - \tfrac{K}{2}\right)\right] e^{2 K R} + \left(1 - "
            r"\tfrac{K}{2}\right)^3 e^{4 K R}\quad \text{(four rows, four passes)}",
            r"F = \dfrac{NTU_{cf}}{NTU},\quad NTU_{cf} = \dfrac{\ln\left[(1 - P R)/(1 - P)\right]}{1 - R}\ "
            r"\left(\dfrac{P}{1 - P}\ \text{for } R = 1\right),\quad \Delta T_m = F\, \Delta T_{lm}",
        ],
    },
    "mechanical/V-9406": {
        "group": "exchanger-thermal",
        "slug": "v-9406-air-cooler-fan-power",
        "guidance": (
            "Use this for the fans of an air cooler: it gives the shaft and motor power for the air flow and "
            "pressure rise, the temperature rise of the air for the duty, and what a change of fan speed or "
            "air density does to flow, pressure and power."
        ),
        "formulas_latex": [
            r"P_a = Q_v\,\Delta p,\qquad P_s = \frac{P_a}{\eta_f},\qquad P_m = \frac{P_s}{\eta_d}",
            r"\Delta T_a = \frac{Q}{\rho\,Q_v\,c_p},\qquad T_2 = T_1 + \Delta T_a",
            r"Q_{v2} = Q_v\,n,\qquad \Delta p_2 = \Delta p\,n^2\,r_\rho,\qquad P_{s2} = P_s\,n^3\,r_\rho",
        ],
    },
    "mechanical/V-9407": {
        "group": "exchanger-thermal",
        "slug": "v-9407-air-cooler-recirculation",
        "guidance": (
            "Use this for an air cooler that must not freeze or wax up in winter: it gives the share of warm "
            "exhaust air to recirculate for a chosen bundle inlet temperature, and the tube wall temperature "
            "at the cold end against the pour or freezing point."
        ),
        "formulas_latex": [
            r"T_{out} = T_{mix} + \Delta T_{air}",
            r"x = \frac{T_{mix} - T_{amb}}{T_{out} - T_{amb}}",
            r"T_w = T_{mix} + (T_p - T_{mix})\,\frac{1/h_a}{1/h_a + \left(1/h_i + r_{fi}\right) A_o/A_i}",
        ],
    },
    "mechanical/V-9501": {
        "group": "exchanger-thermal",
        "slug": "v-9501-plate-exchanger-coefficient",
        "guidance": (
            "Use this to estimate the film coefficient on one side of a chevron plate heat exchanger, to "
            "check a supplier's rating or to size a unit roughly. Run it once for each stream and combine the "
            "two with the plate wall and fouling in the overall coefficient."
        ),
        "formulas_latex": [
            r"u = \frac{\dot m}{\rho\,N_c\,b\,w},\qquad d_h = \frac{2\,b}{\Phi},\qquad Re = "
            r"\frac{\rho\,u\,d_h}{\mu}",
            r"\frac{1}{\sqrt{f/4}} = \frac{\cos\phi}{\sqrt{0.045\tan\phi + 0.09\sin\phi + "
            r"f_0/\cos\phi}} + \frac{1-\cos\phi}{\sqrt{3.8\,f_1}}",
            r"Nu = 0.122\,Pr^{1/3}\left(\frac{\mu}{\mu_w}\right)^{1/6}\left(f\,Re^2\sin 2\phi\right)^{0.374}",
            r"h = \frac{Nu\,k}{d_h}",
        ],
    },
    "mechanical/V-9502": {
        "group": "exchanger-thermal",
        "slug": "v-9502-plate-exchanger-pressure-drop",
        "guidance": (
            "Use this to estimate the pressure drop of one stream through a chevron plate heat exchanger: "
            "friction in the channels plus the loss in the ports. Use it to check a quotation or to see how "
            "the chevron angle and the number of channels trade pressure drop against heat transfer."
        ),
        "formulas_latex": [
            r"u = \frac{\dot m}{\rho\,N_c\,b\,w},\qquad d_h = \frac{2\,b}{\Phi},\qquad Re = "
            r"\frac{\rho\,u\,d_h}{\mu}",
            r"\Delta p_c = N_p\,f\,\frac{L}{d_h}\,\frac{\rho\,u^2}{2}",
            r"\Delta p_p = 1.4\,N_p\,\frac{\rho\,u_p^2}{2},\qquad u_p = \frac{4\,\dot m}{\rho\,\pi\,D_p^2}",
            r"\Delta p = \Delta p_c + \Delta p_p",
        ],
    },
    "mechanical/V-9503": {
        "group": "exchanger-thermal",
        "slug": "v-9503-plate-exchanger-sizing",
        "guidance": (
            "Use this to turn a duty into a plate count for a gasketed plate heat exchanger: give the four "
            "temperatures, the overall coefficient and the area of one plate. Then check the coefficient and "
            "the pressure drop for the channels per pass it returns."
        ),
        "formulas_latex": [
            r"A = \frac{Q}{U\,F\,\Delta T_{lm}}",
            r"N_e = \left\lceil A/a_p \right\rceil,\qquad N = N_e + 2,\qquad N_c = \frac{N - 1}{2}",
            r"A_i = (N - 2)\,a_p",
        ],
    },
    "mechanical/V-9504": {
        "group": "exchanger-thermal",
        "slug": "v-9504-offset-strip-fin",
        "guidance": (
            "Use this for a brazed plate-fin exchanger or cold plate with offset strip (serrated) fins to get "
            "the film coefficient and core pressure gradient from the fin dimensions and the mass velocity."
        ),
        "formulas_latex": [
            r"D_h = \dfrac{4 s h l}{2 (s l + h l + t h) + t s},\quad Re = \dfrac{G D_h}{\mu},\quad \alpha = "
            r"\dfrac{s}{h},\ \delta = \dfrac{t}{l},\ \gamma = \dfrac{t}{s}",
            r"j = 0.6522\, Re^{-0.5403} \alpha^{-0.1541} \delta^{0.1499} \gamma^{-0.0678} \left[1 + "
            r"5.269\times10^{-5}\, Re^{1.340} \alpha^{0.504} \delta^{0.456} \gamma^{-1.055}\right]^{0.1}",
            r"f = 9.6243\, Re^{-0.7422} \alpha^{-0.1856} \delta^{0.3053} \gamma^{-0.2659} \left[1 + "
            r"7.669\times10^{-8}\, Re^{4.429} \alpha^{0.920} \delta^{3.767} \gamma^{0.236}\right]^{0.1}",
            r"h_c = \dfrac{j\, G\, c_p}{Pr^{2/3}},\quad \dfrac{\Delta P}{L} = \dfrac{2 f G^2}{\rho D_h}",
        ],
    },
    "mechanical/V-9505": {
        "group": "exchanger-thermal",
        "slug": "v-9505-plate-fin-geometry",
        "guidance": (
            "Use this for a brazed plate-fin exchanger layer: from fin pitch, fin height and fin thickness it "
            "gives the hydraulic diameter and the area per volume, and with a film coefficient the fin "
            "efficiency and the overall surface efficiency."
        ),
        "formulas_latex": [
            r"d_h = \frac{4\,(p - t)(b - t)}{2\,(p - t) + 2\,(b - t)}",
            r"\beta = \frac{2\,(p - t) + 2\,(b - t)}{p\,b},\qquad \sigma = \frac{(p - t)(b - t)}{p\,b},\qquad "
            r"\frac{A_f}{A} = \frac{b - t}{(p - t) + (b - t)}",
            r"\eta_f = \frac{\tanh(m\,l)}{m\,l},\qquad m = \sqrt{\frac{2h}{k\,t}},\qquad l = \frac{b - t}{2}",
            r"\eta_o = 1 - \frac{A_f}{A}\,(1 - \eta_f)",
        ],
    },
    "mechanical/V-9601": {
        "group": "exchanger-thermal",
        "slug": "v-9601-double-pipe-annulus",
        "guidance": (
            "Use this for the annulus stream of a double-pipe or hairpin exchanger: its film coefficient on "
            "the inner pipe and its pressure drop through hairpins in series or in parallel banks. The "
            "stream in the inner pipe is calculated as a plain tube. Choose the equivalent diameter for "
            "heat transfer deliberately; the two conventions differ by a factor of two and more."
        ),
        "formulas_latex": [
            r"A_a = \frac{\pi\,(D_2^2 - D_1^2)}{4},\qquad G = \frac{\dot m}{n\,A_a},\qquad v = \frac{G}{\rho}",
            r"D_e = \frac{D_2^2 - D_1^2}{D_1}\ \text{(heated perimeter) or}\ D_2 - D_1\ \text{(hydraulic)},"
            r"\qquad D_h = D_2 - D_1",
            r"Re = \frac{G\,D_e}{\mu};\ Re \ge 2300:\ Nu_{\text{Gnielinski}},\ f = (0.790\ln Re - 1.64)^{-2},"
            r"\ \times\left[1 + \left(\frac{D_e}{L}\right)^{2/3}\right]\left(\frac{\mu}{\mu_w}\right)^{0.14}",
            r"Re < 2300:\ Nu = \left[3.66 + \frac{0.0668\,Gz}{1 + 0.04\,Gz^{2/3}}\right]"
            r"\left(\frac{\mu}{\mu_w}\right)^{0.14},\ Gz = \frac{Re\,Pr\,D_e}{L},\quad h_o = \frac{Nu\,k}{D_e}",
            r"\Delta P_f = f\,\frac{2\,L\,N_h/n}{D_h}\,\frac{\rho v^2}{2}\left(\frac{\mu}{\mu_w}\right)^{-m},"
            r"\quad f = f\!\left(\frac{G\,D_h}{\mu},\frac{\varepsilon}{D_h}\right),\quad m = 0.14\ (0.25 "
            r"\text{ laminar})",
            r"\Delta P_r = K_r\,\frac{N_h}{n}\,\frac{\rho v^2}{2},\qquad \Delta P = \Delta P_f + \Delta P_r",
        ],
    },
    "mechanical/V-9602": {
        "group": "exchanger-thermal",
        "slug": "v-9602-batch-heating-cooling-time",
        "guidance": (
            "Use this for the time to heat or cool the contents of a stirred vessel through a jacket or "
            "coil: with condensing steam or another medium at constant temperature, or with a medium that "
            "flows through and changes temperature (give its heat capacity rate). It also gives the heat "
            "rate at the start and the end, which sets the peak demand on the utility."
        ),
        "formulas_latex": [
            r"t = \frac{M\,c_p}{U\,A}\,\ln\frac{T_m - T_1}{T_m - T_2}\quad\text{(isothermal medium)}",
            r"t = \frac{M\,c_p\,K}{C_m\,(K-1)}\,\ln\frac{T_m - T_1}{T_m - T_2},\quad "
            r"K = e^{U A/C_m}\quad\text{(medium with flow)}",
            r"Q = M\,c_p\,|T_2 - T_1|",
        ],
    },
    "mechanical/V-9603": {
        "group": "exchanger-thermal",
        "slug": "v-9603-agitated-vessel-coefficient",
        "guidance": (
            "Use this for the liquid side of a jacketed stirred vessel or reactor: pick the impeller type, "
            "give its diameter and speed and the liquid properties. Combine the result with the jacket side "
            "and the wall to get the overall coefficient, then the heating or cooling time."
        ),
        "formulas_latex": [
            r"Nu = \frac{h\,D_T}{k} = a\,Re^{b}\,Pr^{1/3}\left(\frac{\mu}{\mu_w}\right)^{m}",
            r"Re = \frac{\rho\,N\,D_a^2}{\mu},\qquad Pr = \frac{c_p\,\mu}{k}",
        ],
    },
    "mechanical/V-9604": {
        "group": "exchanger-thermal",
        "slug": "v-9604-jacket-side-coefficient",
        "guidance": (
            "Use this for the heating or cooling side of a jacketed vessel with a plain annular jacket: it "
            "gives the film coefficient of the liquid in the jacket from the flow, the jacket gap and the "
            "inlet nozzle, ready to combine with the inside coefficient into an overall coefficient."
        ),
        "formulas_latex": [
            r"Nu = \dfrac{0.03\,Re^{0.75}\,Pr}{1 + 1.74\,(Pr - "
            r"1)\,Re^{-0.125}}\left(\dfrac{\mu}{\mu_w}\right)^{0.14};\quad h = \dfrac{Nu\,k}{d_g}",
            r"\delta = \dfrac{D_j - D_t}{2};\quad d_g = \sqrt{8/3}\,\delta;\quad Re = \dfrac{\rho\,v_h\,d_g}{\mu}",
            r"v_h = \sqrt{v_S\,v_{in}} + v_A;\quad v_S = \dfrac{Q}{H\,\delta};\quad v_{in} = \dfrac{Q}{\pi "
            r"d_{in}^2/4};\quad Q = \dfrac{\dot m}{\rho}",
            r"v_A = \pm 0.5\sqrt{2\,g\,H\,\beta\,\Delta T}\ \text{(radial inlet)};\quad v_A = 0\ "
            r"\text{(tangential inlet)}",
        ],
    },
    "mechanical/V-9605": {
        "group": "exchanger-thermal",
        "slug": "v-9605-vessel-coil-coefficients",
        "guidance": (
            "Use this for a helical cooling or heating coil inside a stirred vessel: it gives the film "
            "coefficient on the outside of the coil from the paddle speed and the coefficient inside the coil "
            "with the curvature factor. Combine the two with the tube wall and fouling for the overall "
            "coefficient."
        ),
        "formulas_latex": [
            r"\frac{h_o\,D_T}{k} = 0.87\,Re^{0.62}\,Pr^{1/3}\left(\frac{\mu}{\mu_w}\right)^{0.14},\qquad Re = "
            r"\frac{\rho\,N\,D_a^2}{\mu}",
            r"h_i = 0.027\,Re_c^{0.8}\,Pr_c^{1/3}\,\frac{k_c}{d_i}\left(1 + 3.5\,\frac{d_i}{D_c}\right),\qquad"
            r" Re_c = \frac{4\,\dot m_c}{\pi\,d_i\,\mu_c}",
            r"Re_{crit} = 2100\left(1 + 12\sqrt{d_i/D_c}\right)",
        ],
    },
    "mechanical/V-9606": {
        "group": "exchanger-thermal",
        "slug": "v-9606-tank-heating-coil",
        "guidance": (
            "Use this to size a steam or hot-water coil lying in an unstirred storage tank: the liquid moves "
            "past the tubes by natural convection only, which for viscous oils sets the coil length. Give the "
            "liquid properties at the film temperature."
        ),
        "formulas_latex": [
            r"Nu = \left\{0.60 + \frac{0.387\,Ra^{1/6}}{\left[1 + "
            r"(0.559/Pr)^{9/16}\right]^{8/27}}\right\}^2,\qquad h = \frac{Nu\,k}{d_o}",
            r"Ra = \frac{g\,\beta\,(T_s - T_b)\,d_o^3}{\nu^2}\,Pr",
            r"A = \frac{Q}{h\,(T_s - T_b)},\qquad L = \frac{A}{\pi\,d_o}",
        ],
    },
    "mechanical/V-9607": {
        "group": "exchanger-thermal",
        "slug": "v-9607-tank-heat-loss",
        "guidance": (
            "Use this for the heat a heated storage tank loses in wind or still air, to size its heater or to "
            "compare insulation thicknesses on wall and roof. For bare tanks it is an upper estimate, because "
            "the films inside the tank are left out."
        ),
        "formulas_latex": [
            r"Q_w = \pi\,D\,H\,h_w\,(T_{sw} - T_a),\qquad Q_r = \frac{\pi D^2}{4}\,h_r\,(T_{sr} - T_a)",
            r"(T - T_s)\,\frac{k_i}{s} = h\,(T_s - T_a)",
            r"h = \left(h_n^4 + h_f^4\right)^{1/4} + \varepsilon\,\sigma\,(T_s^2 + T_a^2)(T_s + T_a)",
            r"Q_b = 2\,D\,k_g\,(T - T_g)",
            r"Q = Q_w + Q_r + Q_b",
        ],
    },
    "mechanical/V-9608": {
        "group": "exchanger-thermal",
        "slug": "v-9608-electric-heater-load",
        "guidance": (
            "Use this when sizing an electric immersion or circulation heater: it gives the surface load of "
            "the elements, the heated length needed to stay within the load the maker allows for your fluid, "
            "and the sheath temperature from the film coefficient."
        ),
        "formulas_latex": [
            r"A = n\,\pi\,d\,L,\qquad q = \frac{P}{A}",
            r"L_{req} = L\,\frac{q}{q_a}",
            r"T_s = T_f + \frac{q}{h}",
        ],
    },
    "mechanical/V-9609": {
        "group": "exchanger-thermal",
        "slug": "v-9609-direct-steam-injection",
        "guidance": (
            "Use this when water or a water-like liquid is heated by blowing steam straight into it: it gives "
            "the steam flow needed, the flow leaving with the condensate added, and how much the liquid is "
            "diluted."
        ),
        "formulas_latex": [
            r"Q = \dot m\,c_p\,(T_2 - T_1)",
            r"\dot m_s = \frac{Q}{h_f + x\,h_{fg} - h_w(T_2)}",
            r"\dot m_2 = \dot m + \dot m_s",
        ],
    },
}
