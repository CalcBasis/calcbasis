"""Catalog presentation of the structural steel calculations (IDs G-1xxx to G-9xxx).

Kept apart from presentation.py, which merges it in, so that the steel batches do not collide with
edits to the other domains.
"""

STEEL_GROUPS = {
    "steel-sections": {
        "name": "Steel materials and section properties",
        "name_zh": "钢材与截面性质",
        "description": "Material constants of structural steel by design code, and the geometric properties "
        "of welded and hollow sections that member checks start from.",
    },
    "steel-columns": {
        "name": "Steel members in tension and compression",
        "name_zh": "钢结构轴心受力构件",
        "description": "Effective lengths and the column buckling checks of AISC 360, EN 1993-1-1 and "
        "GB 50017 for steel members in axial compression.",
    },
}

STEEL_SYMBOLS = {
    "λ̄": r"\bar{\lambda}",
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
}
