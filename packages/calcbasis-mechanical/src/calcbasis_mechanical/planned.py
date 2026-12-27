"""Catalog entries for calculations that this open-source pack does not implement.

The public catalog lists every calculation, including the closed-tier ones (PRD section 11.5).
These entries say what each one does; no implementation is included here. They feed CATALOG.md and
catalog.json only. On the hosted service the closed-tier pack registers the real calculations
under the same ids, and search, describe and run then serve those.
"""

from calcbasis import PlannedCalculation, register_planned

_PLANNED = (
    PlannedCalculation(
        id="mechanical/B-04",
        name="Bolt and clamped-part stiffness, load factor",
        tier="cloud",
        availability="hosted",
        summary=(
            "Axial stiffness of the bolt and of the clamped parts, and the load factor Φ: the share of an external "
            "axial load that the bolt carries. Φ is the input bolt_load_fraction of mechanical/B-05."
        ),
        methods=("Pressure-cone (frustum) model of the clamped parts, standard machine-design theory.",),
        keywords=("stiffness", "load factor", "joint stiffness", "pressure cone", "刚度", "载荷系数"),
        related=("mechanical/B-01", "mechanical/B-05", "mechanical/B-06", "mechanical/B-08", "mechanical/B-59"),
    ),
    PlannedCalculation(
        id="mechanical/B-06",
        name="Joint separation and transverse slip checks",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks that a preloaded joint does not open under the external axial load and does not slip under "
            "the transverse load, using the minimum preload and the friction in the joint faces."
        ),
        methods=("Standard machine-design theory of preloaded joints.",),
        keywords=("joint separation", "slip", "clamp load", "分离", "滑移"),
        related=("mechanical/B-03", "mechanical/B-04", "mechanical/B-05", "mechanical/B-09"),
    ),
    PlannedCalculation(
        id="mechanical/B-08",
        name="Bolt fatigue check",
        tier="cloud",
        availability="hosted",
        summary=(
            "Alternating stress amplitude in the bolt thread under a varying external load, compared with a "
            "permissible amplitude."
        ),
        methods=("Stress-amplitude method for preloaded bolts.",),
        keywords=("fatigue", "alternating stress", "stress amplitude", "疲劳", "应力幅"),
        related=("mechanical/B-04", "mechanical/B-05", "mechanical/B-06", "mechanical/B-14"),
    ),
    PlannedCalculation(
        id="mechanical/B-09",
        name="Bolt group load distribution",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces on the individual bolts of a bolt pattern under an eccentric load: direct shear, shear from the "
            "in-plane moment, and tension from the out-of-plane moment."
        ),
        methods=("Elastic bolt-group analysis, standard machine-design theory.",),
        keywords=("bolt group", "bolt pattern", "eccentric load", "螺栓组", "偏心载荷"),
        related=("mechanical/B-05", "mechanical/B-06", "mechanical/B-08", "mechanical/W-03"),
    ),
    PlannedCalculation(
        id="mechanical/B-13",
        name="Preload change in service (embedding and temperature)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Loss of preload from embedding of the contact surfaces and change of preload from a temperature "
            "difference between the bolt and the clamped parts, from the stiffness of both."
        ),
        methods=("Resilience model of the preloaded joint, standard machine-design theory.",),
        keywords=("preload loss", "embedding", "relaxation", "thermal", "预紧力损失", "嵌入"),
        related=("mechanical/B-04", "mechanical/B-06", "mechanical/B-14", "mechanical/B-58"),
    ),
    PlannedCalculation(
        id="mechanical/B-14",
        name="Complete bolted joint check",
        tier="cloud",
        availability="hosted",
        summary=(
            "One call that runs the steps of a systematic bolted-joint calculation in sequence: thread geometry, "
            "tightening torque and preload scatter, stiffness and load factor, preload change in service, bolt "
            "stress, bearing pressure, joint separation, slip and fatigue."
        ),
        methods=("Chains mechanical/B-01, B-02-long, B-04, B-05, B-06, B-08 and B-13.",),
        keywords=("bolted joint", "systematic calculation", "joint check", "螺栓连接校核"),
        related=("mechanical/B-01", "mechanical/B-02-long", "mechanical/B-03", "mechanical/B-04", "mechanical/B-05", "mechanical/B-06", "mechanical/B-08", "mechanical/B-09", "mechanical/B-13", "mechanical/B-58", "mechanical/B-59"),
    ),
    PlannedCalculation(
        id="mechanical/B-30",
        name="Prying action in a bolted T-stub or angle flange",
        tier="cloud",
        availability="hosted",
        summary=(
            "Prying force on bolts loaded in tension through a flexible flange (T-stub, hanger, angle): the "
            "tension available per bolt for the flange thickness, the prying force, and the flange thickness "
            "that works with prying or avoids it. LRFD or ASD."
        ),
        methods=("Prying action procedure of the AISC Steel Construction Manual.",),
        keywords=("prying action", "T-stub", "hanger", "flange thickness", "撬力", "T 形件"),
        related=("mechanical/B-09", "mechanical/B-18", "mechanical/B-19", "mechanical/B-22", "mechanical/B-14"),
    ),
    PlannedCalculation(
        id="mechanical/B-31",
        name="Bolt group in eccentric shear, instantaneous-centre method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ultimate strength of a bolt group loaded in its plane by an eccentric force: the coefficient C such "
            "that the group strength is C times the strength of one bolt, using the non-linear load-deformation "
            "behaviour of the bolts. Higher than the elastic method of mechanical/B-09."
        ),
        methods=("Instantaneous centre of rotation method of the AISC Steel Construction Manual.",),
        keywords=("instantaneous center of rotation", "eccentric shear", "bolt group coefficient C", "瞬时转动中心", "螺栓群"),
        related=("mechanical/B-09", "mechanical/B-12", "mechanical/B-19", "mechanical/B-22", "mechanical/W-30"),
    ),
    PlannedCalculation(
        id="mechanical/B-32",
        name="Eccentrically clamped and loaded bolted joint",
        tier="cloud",
        availability="hosted",
        summary=(
            "Single-bolt joint in which the bolt axis and the line of action of the working load are offset from the axis of symmetry of the clamped parts, by the method of VDI 2230: the load factor with the bending resilience of the clamped body, the clamp load needed to prevent one-sided opening of the interface, the minimum preload that follows, and the tensile stress in the bolt including the additional bending stress, with its amplitude for the fatigue check. Complements mechanical/B-14, which covers the concentric joint."
        ),
        methods=("Eccentric clamping and loading model of VDI 2230 Part 1.",),
        keywords=("eccentric bolted joint", "VDI 2230", "one-sided opening", "bending stress", "偏心螺栓连接", "偏心夹紧"),
        related=("mechanical/B-04", "mechanical/B-14", "mechanical/B-08", "mechanical/B-30", "mechanical/B-59"),
    ),
    PlannedCalculation(
        id="mechanical/B-33",
        name="Bolt loads of a gasketed flange joint (ASME Appendix 2 method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Required bolt load and bolt area of a flange joint with a ring gasket inside the bolt circle, by the method of ASME Section VIII Division 1 Appendix 2: effective gasket width and gasket reaction diameter, bolt load for operating conditions (pressure end force plus the load that keeps the gasket tight, from the gasket factor m) and for gasket seating (from the seating stress y), required bolt area, and, with the actual bolting, the flange design bolt load and a gasket crushing check. The gasket factors m and y are inputs."
        ),
        methods=("Bolt load rules for flanges with ring type gaskets of ASME Section VIII Division 1, Appendix 2.",),
        keywords=("gasketed flange", "gasket factor m", "seating stress y", "bolt load", "法兰垫片", "螺栓载荷"),
        related=("mechanical/B-35", "mechanical/B-02-long", "mechanical/B-05", "mechanical/B-13"),
    ),
    PlannedCalculation(
        id="mechanical/B-34",
        name="Bolt group in bending with a compression zone",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bolt tensions in a bracket, end plate or base plate that is bent about an axis parallel to its bolt rows, when the plate bears on the support on the compression side: finds the neutral axis from the balance of the bearing area and the bolts in tension, then the tension in the most loaded bolt, the edge bearing pressure and the total tension. Also returns the bolt tension of the simpler method with the neutral axis at the centroid of the bolts, for comparison."
        ),
        methods=("Elastic analysis of a bolt group in bending with a compression zone in the contact face.",),
        keywords=("bolt group bending", "compression zone", "neutral axis", "end plate", "受弯螺栓群", "受压区"),
        related=("mechanical/B-09", "mechanical/B-18", "mechanical/B-30", "mechanical/B-35"),
    ),
    PlannedCalculation(
        id="mechanical/B-35",
        name="Bolt circle under moment, axial force, torque and shear",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces on the bolts of a circular flange with equally spaced bolts from external loads: the largest and smallest axial bolt force from a bending moment and an axial force, and the largest bolt shear from a torque and a transverse force. With the gasket reaction diameter it also converts moment and axial force to the equivalent pressure used to check a pressure flange for external loads."
        ),
        methods=("Elastic distribution of moment, axial force, torque and shear over a circular bolt pattern, and the equivalent pressure method for flanges.",),
        keywords=("bolt circle", "flange bolts", "overturning moment", "equivalent pressure", "螺栓圆", "法兰螺栓"),
        related=("mechanical/B-09", "mechanical/B-33", "mechanical/B-34", "mechanical/B-05"),
    ),
    PlannedCalculation(
        id='mechanical/B-300',
        name='Bolt and clamped-part resiliences, variable cone angle (VDI 2230)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Elastic resiliences of a bolt and of the parts it clamps by the method of VDI 2230 Part 1: the bolt as a chain of head, plain shank sections, free thread, engaged thread and nut; the clamped parts as a pressure cone whose angle depends on the grip and on the width of the parts, turning into a sleeve where the parts are narrower than the cone. Returns both stiffnesses and the load factor. For a quick estimate with a fixed 30° cone and several materials use mechanical/B-04.'
        ),
        methods=('VDI 2230 Part 1, Systematic calculation of highly stressed bolted joints',),
        keywords=('VDI 2230 resilience', 'variable cone angle', 'bolt stiffness', 'clamped part stiffness', '螺栓柔度', '被连接件刚度', '变锥角'),
        related=('mechanical/B-04', 'mechanical/B-32', 'mechanical/B-14', 'mechanical/B-59', 'mechanical/B-13'),
    ),
    PlannedCalculation(
        id='mechanical/B-400',
        name='T-stub flange in tension, three failure modes (EN 1993-1-8)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Design tension resistance of an equivalent T-stub flange by EN 1993-1-8 section 6.2.4, the basic component of end-plate and column-flange connections and of base plates in tension: mode 1 complete flange yielding (method 1 or 2), mode 2 bolt failure with flange yielding and prying, mode 3 bolt failure. It finds the governing mode, the prying force in mode 2, and whether prying can develop with long bolts. The effective lengths of the yield lines are inputs. For the AISC approach use mechanical/B-30.'
        ),
        methods=('EN 1993-1-8, Eurocode 3: Design of steel structures — Part 1-8: Design of joints, section 6.2.4 (equivalent T-stub in tension)',),
        keywords=('T-stub', 'EN 1993-1-8 6.2.4', 'end plate', 'prying', 'failure modes', 'T 形件', '撬力', '端板'),
        related=('mechanical/B-30', 'mechanical/B-19', 'mechanical/B-34', 'mechanical/B-950'),
    ),
    PlannedCalculation(
        id='mechanical/B-800',
        name='Flange stresses and rigidity (ASME VIII-1 Appendix 2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Longitudinal hub stress, radial and tangential flange stress of a bolted flange with a ring gasket, for the operating and the gasket seating condition, by ASME VIII-1 Mandatory Appendix 2: integral flanges (weld neck, slip-on welded as integral), loose flanges with a hub and loose ring flanges. Checks the five stress limits and the rigidity index. Takes the bolt loads W_m1 and W and the gasket reaction diameter G from mechanical/B-33; the hub factors F, V, f are inputs for tapered hubs and built in for a hub of uniform thickness.'
        ),
        methods=('ASME Boiler and Pressure Vessel Code, Section VIII Division 1, Mandatory Appendix 2: rules for bolted flange connections with ring type gaskets (bolt loads and gasket seating)',),
        keywords=('ASME Appendix 2', 'flange stress', 'hub stress', 'rigidity index', '法兰应力', 'ASME 附录 2'),
        related=('mechanical/B-33', 'mechanical/B-35', 'mechanical/B-801'),
    ),
    PlannedCalculation(
        id='mechanical/B-801',
        name='Assembly bolt stress for a gasketed flange joint (after ASME PCC-1 Appendix O)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Chooses the assembly (target) bolt stress of a gasketed flange joint between the limits set by the bolts, the flanges and the gasket, in the way of ASME PCC-1 Appendix O: at least the bolt minimum, enough to seat the gasket, and enough that the gasket keeps its minimum operating stress after relaxation and pressure unloading; at most the bolt maximum, the flange limit and the gasket crushing stress. Gives the bolt force and, with a nut factor, the tightening torque (T = K·F·d).'
        ),
        methods=('ASME PCC-1, Guidelines for Pressure Boundary Bolted Flange Joint Assembly, Appendix O (assembly bolt stress determination) and Appendix K (nut factor torque calculation)',),
        keywords=('PCC-1', 'assembly bolt stress', 'target bolt stress', 'flange torque', '法兰装配', '目标螺栓应力'),
        related=('mechanical/B-33', 'mechanical/B-800', 'mechanical/B-02-long', 'mechanical/B-51'),
    ),
    PlannedCalculation(
        id='mechanical/B-950',
        name='Column base plate under axial load and moment: anchor tension and bearing (AISC Design Guide 1)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Anchor rod tension and concrete bearing of a column base plate under an axial compression and a bending moment, by the uniform bearing stress method of AISC Design Guide 1. For a small moment the bearing block lies within the plate and the anchors carry no tension; for a large moment the bearing stress reaches its limit and the anchors on the tension side carry the rest. The concrete bearing limit follows AISC 360 J8 (LRFD or ASD). Also works for a pure moment.'
        ),
        methods=('AISC Design Guide 1, Base Connection Design for Steel Structures (2nd/3rd edition), design of base plates for axial load and moment with a uniform bearing stress distribution; concrete bearing strength from ANSI/AISC 360 section J8',),
        keywords=('base plate', 'anchor rod tension', 'column base moment', 'Design Guide 1', '柱脚', '锚栓拉力', '底板'),
        related=('mechanical/B-34', 'mechanical/B-400', 'mechanical/B-22'),
    ),
    PlannedCalculation(
        id="mechanical/W-08",
        name="Weld fatigue check (FAT class method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue assessment of a welded detail from its nominal stress range and its fatigue class, giving the "
            "permissible stress range or the number of cycles."
        ),
        methods=("Nominal-stress FAT class method of the IIW fatigue recommendations.",),
        keywords=("weld fatigue", "FAT class", "stress range", "S-N curve", "焊缝疲劳", "应力幅"),
        related=("mechanical/W-23", "mechanical/W-03", "mechanical/W-05"),
    ),
    PlannedCalculation(
        id="mechanical/W-09",
        name="Weld fatigue under a variable-amplitude load spectrum",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cumulative fatigue damage of a welded detail under a spectrum of stress ranges and cycle counts, "
            "with the equivalent constant-amplitude stress range."
        ),
        methods=("Linear damage accumulation (Palmgren-Miner) with the S-N curves of the IIW fatigue "
                 "recommendations.",),
        keywords=("weld fatigue", "load spectrum", "Miner", "cumulative damage", "累积损伤", "载荷谱"),
        related=("mechanical/W-08", "mechanical/W-23", "mechanical/W-03", "mechanical/W-05"),
    ),
    PlannedCalculation(
        id="mechanical/W-30",
        name="Fillet weld group in eccentric shear, instantaneous-centre method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength of a fillet weld group loaded in its plane by an eccentric force by the instantaneous "
            "centre of rotation method: nominal and available strength (LRFD or ASD) for any layout of straight "
            "weld segments of one size, with the elastic result for comparison."
        ),
        methods=("Instantaneous centre of rotation method of AISC 360 for fillet weld groups.",),
        keywords=("instantaneous center of rotation", "weld group", "eccentric shear", "瞬时转动中心", "焊缝群"),
        related=("mechanical/W-03", "mechanical/W-11", "mechanical/B-31"),
    ),
    PlannedCalculation(
        id="mechanical/W-31",
        name="Weld toe fatigue check (structural hot-spot stress method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue assessment of a weld toe from finite element or strain gauge results: extrapolates the "
            "surface stress to the weld toe and checks it against the hot-spot S-N curve, giving allowable "
            "cycles, permissible stress range, utilization and damage."
        ),
        methods=("Structural hot-spot stress method of the IIW fatigue recommendations.",),
        keywords=("hot spot stress", "weld toe fatigue", "finite element", "热点应力", "焊趾疲劳"),
        related=("mechanical/W-08", "mechanical/W-09", "mechanical/W-23"),
    ),
    PlannedCalculation(
        id="mechanical/W-32",
        name="Fatigue check by detail category (EN 1993-1-9)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue assessment of a steel detail by Eurocode 3 Part 1-9: from the detail category and a stress-range spectrum (one block for constant amplitude) it gives the design fatigue strength, the constant amplitude fatigue limit and cut-off limit, the Palmgren-Miner damage sum on the curve with slopes 3 and 5, and the equivalent stress range at two million cycles. Partial factors for load and resistance and the size factor are applied. The detail category is an input, taken from the tables of the standard."
        ),
        methods=("Fatigue strength curves and damage summation of EN 1993-1-9.",),
        keywords=("EN 1993-1-9", "detail category", "fatigue", "Palmgren-Miner", "细节类别", "疲劳验算"),
        related=("mechanical/W-08", "mechanical/W-09", "mechanical/W-31"),
    ),
    PlannedCalculation(
        id="mechanical/W-33",
        name="Weld fatigue check with stress ratio and misalignment corrections",
        tier="cloud",
        availability="hosted",
        summary=(
            "Constant-amplitude weld fatigue check by the IIW FAT class method with the two corrections that mechanical/W-08 leaves out: the enhancement of the fatigue class for a low or negative stress ratio R when residual stresses are low, and the stress magnification k_m from axial misalignment (offset of the plates) beyond what the fatigue class of the joint type already covers. Returns the corrected stress range and fatigue class and the allowable cycles, utilisation and damage."
        ),
        methods=("Stress ratio enhancement and misalignment magnification of the IIW fatigue recommendations.",),
        keywords=("stress ratio", "misalignment", "FAT class", "stress magnification", "应力比", "错边"),
        related=("mechanical/W-08", "mechanical/W-09", "mechanical/W-31", "mechanical/W-23"),
    ),
    PlannedCalculation(
        id="mechanical/W-34",
        name="Weld fatigue check (effective notch stress method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue check of a weld toe or weld root from the effective notch stress range, the elastic peak stress computed in a finite element model in which the toe or root is rounded with a 1 mm reference radius. One S-N curve applies to all details: FAT 225 for steel and FAT 71 for aluminium. Returns the allowable cycles and, for a required life, the permissible stress range, utilisation and damage. Applies the rule that the notch stress is at least 1.6 times the structural stress."
        ),
        methods=("Effective notch stress method of the IIW fatigue recommendations (reference radius, FAT 225).",),
        keywords=("effective notch stress", "FAT 225", "weld root fatigue", "finite element", "有效缺口应力", "焊根疲劳"),
        related=("mechanical/W-08", "mechanical/W-31", "mechanical/W-09"),
    ),
    PlannedCalculation(
        id="mechanical/W-35",
        name="Weld fatigue check with post-weld improvement",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue check of a steel welded detail whose weld toe has been improved by burr grinding, TIG dressing, hammer peening or needle peening, by the IIW rules: the fatigue class is raised by a factor of 1.3 (1.5 for peened steel with yield strength of 355 MPa or more) up to a highest class, and for peening the stress range depends on the stress ratio. Returns the improved class, the allowable cycles and, for a required life, the utilisation and damage."
        ),
        methods=("Post-weld improvement rules of the IIW recommendations (grinding, TIG dressing, hammer and needle peening, HFMI).",),
        keywords=("post-weld improvement", "HFMI", "burr grinding", "TIG dressing", "焊后处理", "高频冲击"),
        related=("mechanical/W-08", "mechanical/W-33", "mechanical/W-31", "mechanical/W-23"),
    ),
    PlannedCalculation(
        id="mechanical/W-36",
        name="Allowable fatigue stress range (AISC 360 Appendix 3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Allowable stress range of a steel detail for a number of load cycles by Appendix 3 of the AISC specification, from its stress category (A, B, B′, C, D, E, E′ or F): the value from the S-N curve of the category, not less than the threshold of the category. With the applied stress range it also returns the utilisation and the number of cycles the detail can sustain."
        ),
        methods=("Design stress range for fatigue of AISC 360 Appendix 3.",),
        keywords=("AISC 360 Appendix 3", "stress category", "allowable stress range", "threshold", "应力类别", "疲劳应力幅"),
        related=("mechanical/W-08", "mechanical/W-32", "mechanical/W-11"),
    ),
    PlannedCalculation(
        id="mechanical/W-37",
        name="Weld fatigue under combined normal and shear stress",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue check of a welded detail that sees a normal stress range and a shear stress range in the same load cycles, by the IIW interaction formula (squared ratios against a comparison value that is lower for non-proportional loading of steel) or by the Eurocode 3 Part 1-9 rule (damage from normal stress plus damage from shear stress not above 1). Returns the two terms, their sum, the limit and the utilisation."
        ),
        methods=("Interaction of normal and shear stress ranges in fatigue by the IIW recommendations and EN 1993-1-9.",),
        keywords=("combined fatigue", "normal and shear stress", "interaction", "multiaxial", "正应力剪应力组合", "疲劳相互作用"),
        related=("mechanical/W-08", "mechanical/W-32", "mechanical/W-09", "mechanical/W-23"),
    ),
    PlannedCalculation(
        id="mechanical/W-38",
        name="Fatigue crack growth life (Paris law)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of constant-amplitude load cycles for a crack to grow from an initial to a final size by the Paris law da/dN = C·ΔK^m with ΔK = Y·Δσ·√(π·a) and a constant geometry factor Y, integrated in closed form. Uses the IIW characteristic constants for steel or aluminium or your own, and compares the initial stress intensity range with the threshold and, optionally, the final one with the fracture toughness."
        ),
        methods=("Fatigue crack growth by the Paris law with the parameters of the IIW recommendations or user values.",),
        keywords=("fatigue crack growth", "Paris law", "fracture mechanics", "stress intensity factor", "裂纹扩展", "断裂力学"),
        related=("mechanical/W-08", "mechanical/W-34", "mechanical/W-09"),
    ),
    PlannedCalculation(
        id="mechanical/W-39",
        name="Fatigue crack growth from a weld toe (with M_k)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of constant-amplitude cycles for a crack at the toe of a transverse weld (butt weld, attachment or cruciform joint) to grow through the plate, by the Paris law integrated numerically with the weld toe magnification M_k, which raises the stress intensity of shallow cracks and decays with depth. Handles membrane and bending stress ranges, uses the IIW constants for steel or aluminium, and returns the life without M_k for comparison."
        ),
        methods=("Fatigue crack growth from a weld toe by the Paris law with the weld toe magnification M_k.",),
        keywords=("weld toe crack", "crack growth", "M_k factor", "Paris law", "焊趾裂纹", "裂纹扩展"),
        related=("mechanical/W-38", "mechanical/W-08", "mechanical/W-31"),
    ),
    PlannedCalculation(
        id='mechanical/W-600',
        name='Fatigue check of a welded joint (BS 7608)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Fatigue assessment of a welded steel joint by the S-N curves of BS 7608: the design curve is the mean curve of the joint class shifted down by d standard deviations of log N (d = 2 is the usual design curve). Constant amplitude ranges below S0, the stress at 10⁷ cycles, do no damage; for variable amplitude the curve continues below S0 with slope m + 2. Gives the Miner damage sum, the life, the knee stress and the strength at 2·10⁶ cycles, with the thickness correction for thick joints. The class constants (m, log C0, standard deviation) are inputs.'
        ),
        methods=('BS 7608:2014+A1:2015, Guide to fatigue design and assessment of steel products',),
        keywords=('BS 7608', 'fatigue of welded steel', 'weld class', 'S-N curve', '焊缝疲劳', 'BS 7608'),
        related=('mechanical/W-604', 'mechanical/W-08', 'mechanical/W-09', 'mechanical/W-32', 'mechanical/W-601'),
    ),
    PlannedCalculation(
        id='mechanical/W-601',
        name='Fatigue check of a welded detail (DNV-RP-C203)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Fatigue damage of a welded or plain steel detail by the S-N curves of DNV-RP-C203, for offshore and other structures: a two-slope curve (in air or in seawater with cathodic protection) or the single-slope curve for free corrosion, with the thickness effect (t/t_ref)^k, a stress concentration factor and the design fatigue factor DFF. Gives the Miner damage sum, D·DFF, the knee of the curve and the strength at 10⁷ cycles. The curve constants of the detail class (B1 to W3, T) are inputs.'
        ),
        methods=('DNV-RP-C203, Fatigue design of offshore steel structures',),
        keywords=('DNV-RP-C203', 'offshore fatigue', 'S-N curve', 'thickness effect', 'seawater cathodic protection', '海工疲劳', 'DNV'),
        related=('mechanical/W-605', 'mechanical/W-08', 'mechanical/W-31', 'mechanical/W-32', 'mechanical/W-600'),
    ),
    PlannedCalculation(
        id='mechanical/W-602',
        name='Fatigue check of steel members and connections (GB 50017-2017)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Fatigue check by chapter 16 of the Chinese steel design standard GB 50017-2017: first the quick check against the stress range at 10⁸ cycles, then the allowable stress range [Δσ] for the number of cycles (slope β up to 5·10⁶ cycles, β + 2 up to 10⁸, cut-off beyond) for constant amplitude, or the equivalent stress range at 2·10⁶ cycles for variable amplitude. Normal stress (categories Z1 to Z14) and shear (J1 to J3). The category constants C and β and the thickness factor γ_t are inputs.'
        ),
        methods=('GB 50017-2017 钢结构设计标准 (Standard for design of steel structures), chapter 16 fatigue',),
        keywords=('GB 50017 fatigue', 'steel structure fatigue', 'stress range', '钢结构疲劳', 'GB 50017 第 16 章', '容许应力幅'),
        related=('mechanical/W-606', 'mechanical/W-16', 'mechanical/W-24', 'mechanical/W-32', 'mechanical/W-600'),
    ),
    PlannedCalculation(
        id='mechanical/W-603',
        name='Root fatigue of load-carrying fillet welds (cruciform and T joints)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Fatigue of a cruciform or T joint where the load passes through two fillet welds (one on each side of the loaded plate): the stress range on the weld throat, Δσ_w = Δσ·t/(2a), is checked against the root detail category (36 in EN 1993-1-9 and IIW) on the EN 1993-1-9 curve, and, when a toe category is given, the toe is checked with the plate stress so that the governing failure mode is found. Also gives the throat needed for toe failure to govern. Partial penetration adds to the throat.'
        ),
        methods=('EN 1993-1-9, Eurocode 3: Design of steel structures — Part 1-9: Fatigue',),
        keywords=('weld root fatigue', 'load-carrying fillet weld', 'root cracking', '焊根疲劳', '承载角焊缝'),
        related=('mechanical/W-08', 'mechanical/W-32', 'mechanical/W-33', 'mechanical/W-37'),
    ),
    PlannedCalculation(
        id='mechanical/W-660',
        name='Failure assessment diagram for a crack-like flaw (BS 7910 Option 1 / API 579 Level 2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Places a crack-like flaw on the failure assessment diagram: K_r from the primary and secondary stress intensity factors over the fracture toughness, with the plasticity interaction factor ρ, and L_r from the reference stress over the yield strength. Uses the Option 1 curve of BS 7910 (the Level 2 curve of API 579-1) with the cut-off L_r,max, says whether the flaw is acceptable, and gives the factor on the primary loads that brings the point onto the curve. Stress intensity factors and the reference stress are inputs from the flaw and geometry solutions.'
        ),
        methods=('BS 7910:2019, Guide to methods for assessing the acceptability of flaws in metallic structures',),
        keywords=('failure assessment diagram', 'FAD', 'BS 7910', 'API 579', 'fitness for service', '失效评定图', '合于使用'),
        related=('mechanical/W-38', 'mechanical/W-39'),
    ),
    PlannedCalculation(
        id='mechanical/W-900',
        name='Nozzle attachment weld strength paths (ASME VIII-1 UG-41)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Checks the welds that attach a set-in nozzle (with or without a reinforcing pad) to a pressure vessel shell along the failure paths of ASME VIII-1 UG-41: the total load W the reinforcement must carry, the load along each path, and the strength of each path from fillet welds in shear (0.49 S), groove welds in tension (0.74 S) and the nozzle wall in shear (0.70 S_n), each over half the circumference. The reinforcement areas of UG-37 are inputs.'
        ),
        methods=('ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-41 (strength of reinforcement), UW-15 and Nonmandatory Appendix L (examples)',),
        keywords=('nozzle reinforcement weld', 'UG-41', 'weld strength paths', 'ASME VIII-1 nozzle', '接管补强', '焊缝强度路径'),
        related=('mechanical/B-800', 'mechanical/W-01'),
    ),
    PlannedCalculation(
        id='mechanical/P-323',
        name='Pipe network analysis: flows and heads in looped and branched networks',
        tier="cloud",
        availability="hosted",
        summary=(
            "Steady incompressible flow in a network of pipes with any number of loops, branches, demands and fixed-head sources (reservoirs, tanks, pump discharge at a known head). Solves the junction balances and the Darcy-Weisbach head losses together by Newton's iteration (global gradient method; the Hardy Cross problem), with the friction factor of every pipe updated at its own flow. Returns the flow, velocity and head loss of every pipe and the head and pressure at every node."
        ),
        methods=('Todini, E. and Pilati, S., A gradient algorithm for the analysis of pipe networks, in Computer Applications in Water Supply, vol. 1 (1988); Cross, H., Analysis of flow in networks of conduits or conductors, University of Illinois Engineering Experiment Station Bulletin 286 (1936)', 'Network equations: mass balance at junctions and Darcy-Weisbach head loss in pipes (own derivation)', 'Colebrook, C. F., Turbulent flow in pipes, with particular reference to the transition region between the smooth and rough pipe laws, J. Inst. Civil Engineers 11 (1939) 133–156'),
        keywords=('pipe network', 'Hardy Cross', 'looped network', 'global gradient method', '管网水力计算', '管网平差', '环状管网'),
        related=('mechanical/P-321', 'mechanical/P-320', 'mechanical/P-304', 'mechanical/P-303', 'mechanical/P-341'),
    ),
    PlannedCalculation(
        id='mechanical/P-426',
        name='Two-phase flow in inclined pipes: Beggs-Brill holdup and pressure drop',
        tier="cloud",
        availability="hosted",
        summary=(
            'Gas-liquid flow in a pipe at any angle from vertical downward to vertical upward by the Beggs-Brill correlation: the horizontal flow pattern (segregated, transition, intermittent or distributed) from the no-slip holdup and the mixture Froude number, the liquid holdup corrected for inclination, the two-phase friction factor f_tp = f_n·exp(S), and the pressure drop as the sum of friction and static head, divided by 1 − E_k for acceleration when the pressure is given.'
        ),
        methods=('Beggs and Brill, A Study of Two-Phase Flow in Inclined Pipes, Journal of Petroleum Technology 25 (1973), as restated in Brill and Beggs, Two-Phase Flow in Pipes, and Shoham, Mechanistic Modeling of Gas-Liquid Two-Phase Flow in Pipes (SPE, 2006)', 'Colebrook, C. F., Turbulent flow in pipes, with particular reference to the transition region between the smooth and rough pipe laws, J. Inst. Civil Engineers 11 (1939) 133–156'),
        keywords=('Beggs-Brill', 'liquid holdup', 'two-phase flow pattern', 'inclined pipe two-phase pressure drop', '两相流', '持液率', '倾斜管两相压降'),
        related=('mechanical/P-423', 'mechanical/P-424', 'mechanical/P-425'),
    ),
    PlannedCalculation(
        id='mechanical/P-508',
        name='Water hammer transient by the method of characteristics (valve closure, column separation)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Time-domain simulation of the pressure transient in a pipeline fed from a reservoir when the valve at its downstream end closes: method of characteristics with pipe friction, a closure law τ = (1 − t/t_c)^m, and vapour cavities where the head falls to the vapour head (column separation). Returns the highest and lowest head at the valve and along the pipe, when and where they occur, the cavity volume, and the Joukowsky value for comparison.'
        ),
        methods=('Method of characteristics for unsteady flow in pipes, with the discrete vapour cavity model for column separation (for example Wylie and Streeter, Fluid Transients in Systems; Chaudhry, Applied Hydraulic Transients)', 'Joukowsky relation ΔH = a·Δv/g for a sudden change of velocity'),
        keywords=('method of characteristics', 'water hammer simulation', 'transient analysis', 'column separation', '特征线法', '水锤瞬变分析', '液柱分离'),
        related=('mechanical/P-501', 'mechanical/P-502', 'mechanical/P-503', 'mechanical/P-504', 'mechanical/P-505', 'mechanical/P-303'),
    ),
    PlannedCalculation(
        id='mechanical/P-904',
        name='Relief valve sizing for two-phase and flashing flow (omega method)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Required effective discharge area of a pressure relief valve when the relieving stream is a two-phase mixture, a flashing liquid or a subcooled liquid that flashes in the valve, by the omega method used in API 520 Part I. The expansion of the fluid is described by one parameter ω, from the density at the inlet and after a flash to 90 % of the pressure. Gives the critical pressure ratio, whether the flow is critical, the mass flux and the area, for saturated or two-phase inlets and for low and high subcooling.'
        ),
        methods=('API Standard 520 Part I, Sizing, Selection and Installation of Pressure-relieving Devices, annex on sizing for two-phase liquid/vapour relief (omega method), after Leung, J. C., Easily size relief devices and piping for two-phase flow, Chemical Engineering Progress 92 (12), 1996', 'Homogeneous-equilibrium nozzle flow with the omega equation of state (own derivation)'),
        keywords=('omega method', 'two-phase relief valve', 'flashing liquid relief', 'API 520 two-phase', '两相流安全阀', 'omega 法', '闪蒸泄放'),
        related=('mechanical/P-901', 'mechanical/P-903', 'mechanical/P-905', 'mechanical/P-913', 'mechanical/P-914', 'mechanical/P-415'),
    ),
    PlannedCalculation(
        id='mechanical/P-237',
        name='Remaining strength of corroded pipe by the effective area method (RSTRENG)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Level 2 assessment of corrosion metal loss in a pipeline from its measured depth profile along the pipe axis (the river-bottom profile). Every stretch between two readings is evaluated with its own missing area and Folias factor; the stretch with the lowest failure stress governs. Gives the failure pressure, the safe pressure with a safety factor, where the governing stretch lies, and the modified B31G (0.85 dL) result for comparison.'
        ),
        methods=('ASME B31G, Manual for Determining the Remaining Strength of Corroded Pipelines, Level 2 evaluation (effective area method); Kiefner, J. F. and Vieth, P. H., A Modified Criterion for Evaluating the Remaining Strength of Corroded Pipe (RSTRENG), AGA Pipeline Research Committee, Project PR 3-805 (1989)',),
        keywords=('RSTRENG', 'effective area method', 'B31G Level 2', 'river-bottom profile', '有效面积法', '腐蚀缺陷剩余强度', '腐蚀管道评价'),
        related=('mechanical/P-236', 'mechanical/P-239', 'mechanical/P-205', 'mechanical/P-204'),
    ),
    PlannedCalculation(
        id='mechanical/P-509',
        name='Surge tank and air vessel sizing (mass oscillation)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Mass oscillation of the liquid in a pipeline protected by an open surge tank or a closed air vessel, by integrating the rigid-column equations in time with pipe friction. Surge tank: highest and lowest level after sudden stoppage of the flow, the frictionless amplitude and period, and the Thoma area for stability. Air vessel after pump trip: lowest and highest head at the vessel, the largest gas volume and the liquid reserve left in a vessel of given size.'
        ),
        methods=('Rigid water column (mass oscillation) equations of a pipeline with a surge tank or an air vessel (own derivation)', 'Surge tank and air chamber theory in hydraulic transients texts (for example Chaudhry, Applied Hydraulic Transients; Wylie and Streeter, Fluid Transients in Systems; Thoma, D., Zur Theorie des Wasserschlosses bei selbsttätig geregelten Turbinenanlagen, 1910)'),
        keywords=('surge tank', 'air vessel', 'surge vessel sizing', 'mass oscillation', 'Thoma area', '调压塔', '气压罐', '停泵水锤防护'),
        related=('mechanical/P-508', 'mechanical/P-502', 'mechanical/P-506', 'mechanical/P-501'),
    ),
    PlannedCalculation(
        id='mechanical/P-216',
        name='Branch reinforcement by the pressure area method',
        tier="cloud",
        availability="hosted",
        summary=(
            'Checks a right-angle branch opening in a pipe under internal pressure by balancing the pressure on the cut bore area against the metal of main pipe, branch and pad within their reinforcing lengths. Gives the pressure the opening can carry, the utilisation at the design pressure, the areas and lengths used, and the metal that is missing when the opening is too weak.'
        ),
        methods=('Force balance on the longitudinal section through a branch opening (pressure area method)', 'EN 13480-3, Metallic industrial piping, Part 3: Design and calculation, clause 8 (openings and branch connections); GB/T 20801.3, Pressure piping code, industrial piping, Part 3: Design and calculation'),
        keywords=('pressure area method', 'branch reinforcement', 'opening reinforcement', 'EN 13480-3 branch', 'reinforcing pad', '压力面积法', '支管补强', '开孔补强'),
        related=('mechanical/P-214', 'mechanical/P-201', 'mechanical/P-607', 'mechanical/W-900'),
    ),
    PlannedCalculation(
        id='mechanical/P-625',
        name='Piping flexibility and stress analysis with beam elements',
        tier="cloud",
        availability="hosted",
        summary=(
            'Solves a three-dimensional piping system of straight beam elements between nodes, with anchors and supports that hold chosen directions, for thermal expansion and for weight. Gives the displacement stress range and the sustained stress with their locations, the largest movements, and the loads on every restraint.'
        ),
        methods=('Direct stiffness method with two-node space frame elements (own implementation)', 'ASME B31.3, Process Piping, paragraphs 319.4.4 and 320.2; ASME B31.1, Power Piping, paragraph 104.8'),
        keywords=('pipe stress analysis', 'piping flexibility analysis', 'beam element', 'stiffness method', 'anchor loads', '管道应力分析', '柔性分析', '梁单元', '固定点推力'),
        related=('mechanical/P-607', 'mechanical/P-604', 'mechanical/P-605', 'mechanical/P-606', 'mechanical/P-613', 'mechanical/P-614'),
    ),
    PlannedCalculation(
        id='mechanical/P-710',
        name='Pipe wall stress at saddle supports',
        tier="cloud",
        availability="hosted",
        summary=(
            'Checks a pipe that spans between saddle supports: the localized bending stress in the pipe wall at the saddle horns from the support reaction, the beam bending stress and deflection of the span, and the hoop and longitudinal stress with internal pressure. The saddle coefficient is that for ductile iron pipe, for steel pipe, or one you give.'
        ),
        methods=('Bonds, R. W., Design of Ductile Iron Pipe on Supports, Ductile Iron Pipe Research Association (2025)', 'AWWA Manual M11, Steel Pipe: A Guide for Design and Installation, chapter on supports for pipe', 'Bending moments and deflections of uniformly loaded beams (elementary beam theory)'),
        keywords=('saddle support', 'localized stress at saddle', 'pipe on supports', 'saddle angle', 'AWWA M11 saddle', '鞍座支承', '鞍座局部应力', '鞍座包角'),
        related=('mechanical/P-701', 'mechanical/P-702', 'mechanical/P-703'),
    ),
    PlannedCalculation(
        id='mechanical/P-720',
        name='Upheaval buckling of a buried pipeline',
        tier="cloud",
        availability="hosted",
        summary=(
            'Finds the downward load per length needed to keep a hot, pressurised, axially restrained pipeline from lifting off an overbend of the trench bottom, by the method of Palmer and co-authors, and compares it with the weight of the pipe plus the uplift resistance of the cover. Gives the compressive axial force, the required and available download, and the soil resistance still needed.'
        ),
        methods=('Palmer, A. C., Ellinas, C. P., Richards, D. M. and Guijt, J., Design of Submarine Pipelines Against Upheaval Buckling, Offshore Technology Conference, OTC 6335 (1990)', 'Restrained axial force, pipe held to a cosine-shaped hill, and pipe draped over a point prop (own derivations)', 'Schaminée, P. E. L., Zorn, N. F. and Schotman, G. J. M., Soil Response for Pipeline Upheaval Buckling Analyses: Full-Scale Laboratory Tests and Modelling, OTC 6486 (1990)'),
        keywords=('upheaval buckling', 'required download', 'overbend imperfection', 'uplift resistance', '隆起屈曲', '埋地管道', '抗拔力', '覆土深度'),
        related=('mechanical/P-602', 'mechanical/P-717', 'mechanical/P-719', 'mechanical/P-713'),
    ),
    PlannedCalculation(
        id='mechanical/P-721',
        name='Pulling force for horizontal directional drilling',
        tier="cloud",
        availability="hosted",
        summary=(
            'Estimates the tension needed to pull a pipe through a drilled path made of straight and curved segments, from friction against the hole wall, drag of the drilling fluid and the submerged weight of the pipe, with the capstan effect in curves. Gives the peak pulling force, the tension at the end of each segment, the submerged weight, and the tensile and bending stresses in the pipe.'
        ),
        methods=('Force balance along a pipe pulled through a drilled path (own derivation)', 'Installation of Pipelines by Horizontal Directional Drilling, An Engineering Design Guide, PRCI report PR-227-9424 (1995); ASTM F1962, Standard Guide for Use of Maxi-Horizontal Directional Drilling for Placement of Polyethylene Pipe or Conduit Under Obstacles'),
        keywords=('HDD pullback force', 'horizontal directional drilling', 'pulling load', 'capstan effect', '定向钻回拖力', '水平定向钻', '回拖', '穿越'),
        related=('mechanical/P-719', 'mechanical/P-220', 'mechanical/P-603'),
    ),
    PlannedCalculation(
        id='mechanical/V-1110',
        name='Allowable stress of pressure vessel steels: plates, pipes, forgings and studs (GB/T 150.2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Looks up the allowable stress of a pressure vessel steel at the design temperature from GB/T 150.2-2024 annex C: carbon, low-alloy and low-temperature plate by thickness (table C.1), stainless plate by its unified numbering code (table C.2), pipes by pipe standard and wall thickness (tables C.3 and C.4), forgings by nominal thickness (tables C.5 and C.6) and studs by thread diameter (tables C.7 and C.8), with linear interpolation between the listed temperatures, and returns the room-temperature strength values of the row.'
        ),
        methods=('GB/T 150.2-2024, Pressure vessels, Part 2: Materials, annex C, tables C.1 to C.8, and 4.2 (interpolation between temperatures)',),
        keywords=('allowable stress', 'GB/T 150.2', 'Q345R', 'Q245R', 'S30408', 'S31603', '15CrMoR', '16MnDR', 'pressure vessel plate', 'pipe allowable stress', 'forging allowable stress', 'stud allowable stress', '16Mn forging', '35CrMo stud', 'stainless pipe allowable stress', '钢管许用应力', '不锈钢管许用应力', '不锈钢锻件许用应力', '锻件许用应力', '螺柱许用应力', '许用应力', '国标许用应力', '钢板许用应力', '压力容器钢板'),
        related=('mechanical/V-1111', 'mechanical/V-1115', 'mechanical/V-1004', 'mechanical/V-1305'),
    ),
    PlannedCalculation(
        id='mechanical/V-8302',
        name='Minimum thickness of baffles and support plates (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Looks up the minimum nominal thickness of a baffle or support plate of a shell-and-tube heat exchanger from GB/T 151-2026 table 7-29, by the nominal diameter and the unsupported tube span between plates, and compares a chosen thickness with it.'
        ),
        methods=('GB/T 151-2026, Heat exchangers, 7.8.2.2.3, 7.8.2.2.4 and table 7-29',),
        keywords=('baffle thickness', 'support plate thickness', 'GB/T 151', 'shell and tube', 'minimum baffle thickness', '折流板厚度', '支持板厚度', '折流板最小厚度'),
        related=('mechanical/V-8303', 'mechanical/V-8304', 'mechanical/V-8305', 'mechanical/V-8401'),
    ),
    PlannedCalculation(
        id='mechanical/V-8303',
        name='Baffle spacing limits and maximum unsupported tube span (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Gives the maximum unsupported span of straight heat exchanger tubes from GB/T 151-2026 table 7-40 for the tube diameter and material group, with linear interpolation between the listed diameters and the reduction with the fourth root of the elastic modulus ratio above the temperature limit, and the minimum baffle spacing (one fifth of the shell inside diameter, at least 50 mm).'
        ),
        methods=('GB/T 151-2026, Heat exchangers, 7.8.2.3 and table 7-40',),
        keywords=('maximum unsupported span', 'baffle spacing', 'unsupported tube length', 'GB/T 151', 'tube support', '最大无支撑跨距', '折流板间距', '无支撑跨距', '换热管跨距'),
        related=('mechanical/V-8302', 'mechanical/V-8304', 'mechanical/V-8401', 'mechanical/V-8404', 'mechanical/V-8405'),
    ),
    PlannedCalculation(
        id='mechanical/V-8304',
        name='Baffle outside diameter and tube hole diameter with tolerances (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Looks up the nominal outside diameter of baffles and support plates and its tolerance from GB/T 151-2026 table 7-28, and the tube hole diameter and tolerance in the plates of steel tube bundles from tables 7-30 to 7-32, and returns the nominal and largest diametral clearances between plate and shell and between tube and hole.'
        ),
        methods=('GB/T 151-2026, Heat exchangers, 7.8.2.2.1, 7.8.2.2.5 and tables 7-28, 7-30, 7-31 and 7-32',),
        keywords=('baffle clearance', 'baffle outside diameter', 'baffle tube hole', 'shell to baffle clearance', 'tube to baffle clearance', 'GB/T 151', '折流板外径', '折流板管孔', '折流板间隙', '管孔直径'),
        related=('mechanical/V-8302', 'mechanical/V-8303', 'mechanical/V-9207', 'mechanical/V-9205'),
    ),
    PlannedCalculation(
        id='mechanical/V-8305',
        name='Diameter and number of tie rods (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Looks up the tie rod diameter for the tube size and the number of tie rods for the nominal diameter of a shell-and-tube heat exchanger from GB/T 151-2026 tables 7-41 and 7-42, gives their total cross-section, and converts to another rod diameter with at least the same total cross-section (not under 10 mm, not fewer than 4 rods).'
        ),
        methods=('GB/T 151-2026, Heat exchangers, 7.8.5.1 to 7.8.5.3 and tables 7-41, 7-42 and 7-43',),
        keywords=('tie rod', 'tie rods and spacers', 'number of tie rods', 'tie rod diameter', 'GB/T 151', '拉杆', '拉杆数量', '拉杆直径', '定距管'),
        related=('mechanical/V-8302', 'mechanical/V-8303', 'mechanical/V-8304'),
    ),
    PlannedCalculation(
        id='mechanical/V-2113',
        name='Thinning of formed heads and blank thickness (GB/T 25198)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Looks up the typical thinning of an ellipsoidal or torispherical head in forming from the informative table I.1 of GB/T 25198-2023, by diameter, plate thickness and forming method, and returns the thickness left after forming for a given plate, or the plate thickness that leaves a required thickness after forming.'
        ),
        methods=('GB/T 25198-2023, Heads for pressure vessels, annex I (informative), table I.1',),
        keywords=('head thinning', 'forming thinning', 'blank thickness', 'minimum formed thickness', 'dished head forming', 'GB/T 25198', '封头减薄率', '封头成形减薄量', '下料厚度', '投料厚度', '成形厚度'),
        related=('mechanical/V-1110',),
    ),
    PlannedCalculation(
        id='mechanical/V-8113',
        name='Tubesheet tube hole diameter, tolerance and ligament width (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Looks up the tube hole diameter in the tubesheet and its permitted deviations from GB/T 151-2026 tables 7-12 to 7-25 for steel, aluminium, copper, titanium, nickel and zirconium tubes and the bundle grade, and with the tube pitch gives the nominal ligament width with its tolerance (table 9-2) or, for steel grade II bundles, the permitted and the minimum ligament width after drilling.'
        ),
        methods=('GB/T 151-2026, Heat exchangers, 7.5.1.1 to 7.5.1.6 with tables 7-12 to 7-25, and 9.4.5 with table 9-2 and formulas (9-1), (9-2)',),
        keywords=('tubesheet hole', 'tube hole diameter', 'tube hole tolerance', 'ligament width', 'tubesheet drilling', 'drill drift', 'GB/T 151', '管板管孔', '管孔直径', '管孔允许偏差', '孔桥宽度', '管桥宽度'),
        related=('mechanical/V-8304', 'mechanical/V-8305', 'mechanical/V-8302'),
    ),
    PlannedCalculation(
        id='mechanical/V-3009',
        name='Cylinder under external pressure with A and B looked up (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Allowable external pressure of a cylinder to GB/T 150.3-2024 clause 6.3 without reading charts: finds the strain factor A from the standard's table for L/Do and Do/δe, picks the B chart of the material and design temperature from table 6-1, reads the stress factor B and returns [p], for Do/δe of 20 and more and for thicker cylinders."
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 6.3 and tables 6-1 to 6-14',),
        keywords=('external pressure cylinder', 'vacuum vessel', 'factor A', 'factor B', 'allowable external pressure', 'GB/T 150.3', '外压圆筒', '外压计算', '外压应变系数', '外压应力系数', '许用外压力', '真空容器'),
        related=('mechanical/V-3206', 'mechanical/V-3013', 'mechanical/V-3001', 'mechanical/V-1110'),
    ),
    PlannedCalculation(
        id='mechanical/V-3206',
        name='Stiffening ring for external pressure (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Required moment of inertia of a stiffening ring on a cylinder under external pressure to GB/T 150.3-2024 clause 6.5.1: computes B from the pressure and the ring, reads A back from the B chart of the shell material without a chart, returns the required moment of inertia of the ring and shell section and the shell width that may be counted, and compares a given section.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 6.5.1 and tables 6-1, 6-3 to 6-14',),
        keywords=('stiffening ring', 'stiffener ring', 'required moment of inertia', 'external pressure', 'vacuum ring', 'GB/T 150.3', '加强圈', '外压加强圈', '加强圈惯性矩', '所需惯性矩', '真空加强圈'),
        related=('mechanical/V-3009', 'mechanical/V-3201', 'mechanical/V-3013'),
    ),
    PlannedCalculation(
        id='mechanical/V-5001',
        name='Narrow-face flange: bolt loads, stresses and rigidity (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks a bolted narrow-face flange under internal or external pressure to GB/T 150.3-2024 clause 9.5: gasket and bolt loads, required bolt area, seating and operating moments, the flange factors computed from the standard's formulas instead of read from charts, hub, radial and tangential stresses against their limits, and the rigidity index. Integral, hubbed loose, loose and lap joint flanges."
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 9.5, tables 9-4 and 9-7, figure 9-8', 'Pressure Vessel Engineering Ltd., Loads on Flanges (sample flange sheet to ASME VIII-1 Appendix 2)'),
        keywords=('flange design', 'flange stress', 'Waters method', 'bolt load', 'flange rigidity', 'gasket seating', 'GB/T 150.3', '法兰计算', '法兰应力校核', '整体法兰', '松式法兰', '活套法兰', '螺栓载荷', '法兰力矩', '法兰刚度', '外压法兰', 'external pressure flange'),
        related=('mechanical/V-2302', 'mechanical/V-1110', 'mechanical/B-14'),
    ),
    PlannedCalculation(
        id='mechanical/V-5002',
        name='Reverse flange and full-face flange (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Two special vessel flanges to GB/T 150.3-2024. Reverse flanges (clause 9.6), where the ring points inward from the shell: bolt loads, moments, the reverse-flange factors, hub, radial and tangential stresses at the outer and the inner edge, and the rigidity index. Full-face flanges with soft gaskets (clause 9.8): gasket and bolt loads with the balancing reaction outside the bolt circle, required bolt area and required flange thickness.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clauses 9.6 and 9.8',),
        keywords=('reverse flange', 'full-face flange', 'full face gasket', 'flat face flange soft gasket', 'flange thickness', 'GB/T 150.3', '反向法兰', '宽面法兰', '全平面垫片法兰', '法兰厚度', '法兰应力校核'),
        related=('mechanical/V-5001', 'mechanical/V-2302', 'mechanical/V-1110'),
    ),
    PlannedCalculation(
        id='mechanical/V-4013',
        name='Neighbouring openings and combined reinforcement (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Two or more openings close together in a pressure vessel shell or in a flat cover, to GB/T 150.3-2024 clauses 8.3.1, 8.4.1 and 8.4.3. It tells whether each opening may still be reinforced on its own, and if not it checks the combined reinforcement: total area against the sum of the required areas, the area between the two openings against half of that sum, the least centre distance for three or more openings, how an overlapping area is shared, and the diameter of one assumed opening that encloses both. For a flat cover it applies the size limits, the spacing band for combined reinforcement and the least distance to the cylinder wall.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clauses 8.3.1, 8.4.1 and 8.4.3',),
        keywords=('multiple openings', 'adjacent nozzles', 'combined reinforcement', 'nozzle spacing', 'opening centre distance', 'GB/T 150.3', '多孔补强', '联合补强', '相邻开孔', '开孔中心距', '接管间距', 'flat cover openings', '平盖多孔', '平盖开孔间距'),
        related=('mechanical/V-4012', 'mechanical/V-4201', 'mechanical/V-4014', 'mechanical/V-4001'),
    ),
    PlannedCalculation(
        id='mechanical/V-4014',
        name='Radial nozzle in a cylinder by the analysis method (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Opening reinforcement of a cylinder with one radial nozzle under internal pressure by the analysis method of GB/T 150.3-2024 clause 8.6. It works out the mid-surface diameters, the opening ratio and the parameter that the charts of the standard are entered with, checks the range of the method, and compares the equivalent membrane stress and the equivalent total stress with their limits. The two stress factors are read from the charts by the user. It also gives the largest factors that would pass, for adjusting the thicknesses.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 8.6',),
        keywords=('nozzle reinforcement analysis method', 'large opening cylinder', 'radial nozzle stress', 'opening ratio', 'equivalent membrane stress', 'GB/T 150.3', '开孔补强分析法', '圆筒径向接管', '大开孔补强', '应力分析法补强', '开孔率'),
        related=('mechanical/V-4012', 'mechanical/V-4013', 'mechanical/V-2002'),
    ),
    PlannedCalculation(
        id='mechanical/V-2305',
        name='Welded flat cover with a large central opening (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'A circular flat cover welded to (or in one piece with) a cylinder, with one central opening larger than half the cover diameter, with or without a nozzle, to GB/T 150.3-2024 clause 8.5.2. The cover is treated as a flange loaded by pressure; the calculation finds the moment the shell takes at the edge and gives the stresses at the shell junction and at the opening against their limits. The flange factors are computed, not read from charts.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 8.5.2',),
        keywords=('flat head large opening', 'flat cover central opening', 'integral flat head with opening', 'annular flat cover', 'GB/T 150.3', '平盖大开孔', '平盖中心开孔', '带开孔平盖', '平盖开孔补强', '环形平盖'),
        related=('mechanical/V-2308', 'mechanical/V-5001', 'mechanical/V-5002', 'mechanical/V-4012'),
    ),
    PlannedCalculation(
        id='mechanical/V-2506',
        name='Half-pipe jacket: thickness and allowable jacket pressure (GB/T 150.3 annex G)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Required thickness of a half-pipe (limpet coil) jacket and the largest jacket pressure the inner shell allows under it, to GB/T 150.3-2024 annex G.6, with the jacket factor taken from the standard's coefficient table for DN50, DN80 and DN100 half pipes."
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex G clause G.6 (half-pipe jackets) and table G.4',),
        keywords=('half-pipe jacket', 'half pipe coil', 'limpet coil', 'jacket maximum pressure', 'GB/T 150.3 annex G', '半管夹套', '半圆管夹套', '半管夹套最大允许压力', '外盘管', '夹套容器'),
        related=('mechanical/V-2508',),
    ),
    PlannedCalculation(
        id='mechanical/V-2606',
        name='Flat steel ribbon wound cylinder: thickness, layers and winding (GB/T 150.3 annex B)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Thickness of a flat steel ribbon wound high-pressure cylinder, the split between inner shell and ribbon layers, the number of layers, the mean winding angle and lead, and the number of ribbons and the gap between them in each layer, to GB/T 150.3-2024 annex B.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex B (flat steel ribbon wound cylinders)',),
        keywords=('ribbon wound vessel', 'flat steel ribbon wound cylinder', 'cross-helically wound', 'winding angle', 'winding lead', 'GB/T 150.3 annex B', '钢带错绕筒体', '扁平钢带', '钢带缠绕倾角', '绕带容器', '钢带层数'),
        related=('mechanical/V-2601',),
    ),
    PlannedCalculation(
        id='mechanical/V-2607',
        name='Double-cone seal: ring, bolt loads and cover section (GB/T 150.3 annex C)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks the proportions of a double-cone sealing ring and gives the main bolt loads for seating and operation, with the self-sealing and spring-back forces of the ring, and optionally the stress of the flat cover's section at the ring, to GB/T 150.3-2024 annex C.3."
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex C clause C.3 (double-cone seal) and table C.1',),
        keywords=('double-cone seal', 'double cone ring', 'high pressure closure', 'self-energised seal', 'bolt load', 'GB/T 150.3 annex C', '双锥密封', '双锥环', '高压密封', '主螺栓载荷', '自紧密封'),
        related=('mechanical/V-5001', 'mechanical/V-2606'),
    ),
    PlannedCalculation(
        id='mechanical/V-2607-wood',
        name='Wood seal: loads and strength of its parts (GB/T 150.3 annex C)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Axial loads of a Wood (pressure-energised wedge gasket) closure and the stress checks of its parts to GB/T 150.3-2024 annex C.4: restraining ring, four-segment ring, cover and vessel end. Each part is checked when its inputs are given.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex C clause C.4 (Wood seal) and table C.1',),
        keywords=('Wood seal', 'wedge gasket closure', 'restraining ring', 'four-segment ring', 'split ring', 'high pressure closure', 'GB/T 150.3 annex C', '伍德密封', '牵制环', '四合环', '压垫', '高压密封'),
        related=('mechanical/V-2607',),
    ),
    PlannedCalculation(
        id='mechanical/V-2607-casale',
        name='Casale seal: loads and strength of its parts (GB/T 150.3 annex C)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Axial loads of a Casale (wedge gasket with press ring and threaded sleeve) closure and the stress checks of its parts to GB/T 150.3-2024 annex C.5: press ring, cover and its interrupted thread, vessel end and threaded sleeve. Each part is checked when its inputs are given.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex C clause C.5 (Casale seal)',),
        keywords=('Casale seal', 'wedge gasket closure', 'press ring', 'threaded sleeve', 'interrupted sawtooth thread', 'buttress thread closure', 'high pressure closure', 'GB/T 150.3 annex C', '卡扎里密封', '压环', '螺纹套筒', '锯齿形螺纹', '高压密封'),
        related=('mechanical/V-2607', 'mechanical/V-2607-wood'),
    ),
    PlannedCalculation(
        id='mechanical/V-2405',
        name='Unreinforced vessel of non-circular cross-section (GB/T 150.3 annex A)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Membrane and bending stresses under internal pressure in an unreinforced vessel of rectangular (equal or unequal long plates), rounded-rectangular, obround or elliptical cross-section to GB/T 150.3-2024 annex A.4, checked against the limits of clause A.3.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex A (vessels of non-circular cross-section), clauses A.3 and A.4 with tables A.1 and A.2',),
        keywords=('non-circular vessel', 'rectangular vessel', 'obround vessel', 'elliptical vessel', 'rounded rectangular cross-section', 'header box', 'GB/T 150.3 annex A', '非圆形截面容器', '矩形截面容器', '长圆形截面容器', '椭圆形截面容器', '矩形容器'),
        related=('mechanical/V-2406', 'mechanical/V-2407'),
    ),
    PlannedCalculation(
        id='mechanical/V-2405-stiffened',
        name='Non-circular vessel with external stiffeners (GB/T 150.3 annex A)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Largest stiffener spacing, effective plate width, combined section and the membrane and total stresses of a rectangular, rounded rectangular or obround vessel with external stiffeners under internal pressure to GB/T 150.3-2024 annex A.5.1 to A.5.3, checked against the limits of clause A.3.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex A (vessels of non-circular cross-section), clauses A.3 and A.5.1 to A.5.3 with tables A.1, A.3 and A.4',),
        keywords=('stiffened rectangular vessel', 'reinforced rectangular vessel', 'stiffener spacing', 'stiffened obround vessel', 'reinforced rounded rectangular vessel', 'effective plate width', 'stiffening frame', 'header box', 'GB/T 150.3 annex A', '外加强矩形截面容器', '外加强长圆形截面容器', '外加强带圆角矩形容器', '加强件间距', '矩形容器加强筋', '非圆形截面容器', '有效宽度'),
        related=('mechanical/V-2405',),
    ),
    PlannedCalculation(
        id='mechanical/V-2405-stayed',
        name='Non-circular vessel with stay plates (GB/T 150.3 annex A)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Membrane and total stresses of the side plates and the membrane stress of the stay plates of a rectangular vessel with one or two stay plates or an obround vessel with one stay plate under internal pressure to GB/T 150.3-2024 annex A.6, checked against the limits of clause A.3.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex A (vessels of non-circular cross-section), clauses A.3 and A.6 with table A.1',),
        keywords=('stayed rectangular vessel', 'stay plate', 'stayed obround vessel', 'partition plate vessel', 'multi-compartment rectangular vessel', 'header box with stay', 'GB/T 150.3 annex A', '拉撑加强矩形截面容器', '拉撑板', '单拉撑', '双拉撑', '拉撑加强长圆形截面容器', '非圆形截面容器'),
        related=('mechanical/V-2405', 'mechanical/V-2405-stiffened'),
    ),
    PlannedCalculation(
        id='mechanical/V-8105',
        name='U-tube heat exchanger tubesheet (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Radial bending stresses of a U-tube heat exchanger tubesheet at its centre, at the edge of the tubed region and at its rim, the tube axial stress and the tube-joint load to GB/T 151-2026 clause 8.4.4, for a tubesheet gasketed on both sides, integral with the shell, the channel or both, or extended as a bolted flange; the coefficients of the standard's charts are computed from the plate model."
        ),
        methods=('GB/T 151-2026, Heat exchangers, clause 8.4 (tubesheet calculation): 8.4.4 U-tube heat exchanger tubesheets, 8.4.8 tubed-region parameters, with tables 8-7 to 8-10 and figures 8-3 and 8-7 to 8-10',),
        keywords=('U-tube tubesheet', 'tubesheet thickness', 'tubesheet stress', 'U-tube heat exchanger', 'integral tubesheet', 'gasketed tubesheet', 'tubesheet extended as flange', 'tube-to-tubesheet joint load', 'GB/T 151', 'U形管式换热器管板', '管板计算', '管板兼作法兰', '管板厚度', '管板应力', '换热管轴向应力', '拉脱力'),
        related=('mechanical/V-8113', 'mechanical/V-8111', 'mechanical/V-5001'),
    ),
    PlannedCalculation(
        id='mechanical/V-8105-floating',
        name='Floating-head and stuffing-box heat exchanger tubesheet (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Radial bending stress and required thickness of the stationary tubesheet of a floating-head or outside-packed stuffing-box heat exchanger, the tube axial stress for each pressure case against the tensile and buckling limits, and the tube-joint load to GB/T 151-2026 clause 8.4.5; the coefficients of the standard's charts are computed from the plate-on-tube-bundle model."
        ),
        methods=('GB/T 151-2026, Heat exchangers, clause 8.4.5 (tubesheets of floating-head and stuffing-box heat exchangers), with clause 8.3.2 (tube buckling), clause 8.4.8 (tubed-region parameters), table 8-16 and figures 8-11 to 8-13',),
        keywords=('floating head tubesheet', 'floating-head heat exchanger', 'stuffing box tubesheet', 'outside packed floating head', 'tubesheet thickness', 'tubesheet stress', 'tube axial stress', 'tube buckling', 'tube-to-tubesheet joint load', 'GB/T 151', '浮头式换热器管板', '填料函式换热器管板', '管板计算', '管板厚度', '换热管轴向应力', '换热管稳定许用压应力', '拉脱力'),
        related=('mechanical/V-8105', 'mechanical/V-8113', 'mechanical/V-8111'),
    ),
    PlannedCalculation(
        id='mechanical/V-8106',
        name='Fixed tubesheet heat exchanger (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Tubesheet bending and shear stress, shell axial stress, tube axial stress against tensile and buckling limits, tube-joint load and, for a tubesheet extended as a flange, the flange stress of a fixed tubesheet heat exchanger for the load cases of GB/T 151-2026 clause 8.4.6, with pressure and differential thermal expansion and an optional expansion joint; the coefficients of the standard's charts are computed from the plate-on-tube-bundle model."
        ),
        methods=('GB/T 151-2026, Heat exchangers, clause 8.4.6 (tubesheets of fixed tubesheet heat exchangers), with clause 8.3.2 (tube buckling), clause 8.4.8 (tubed-region parameters), tables 8-11 and 8-17 and figures 8-14 to 8-18',),
        keywords=('fixed tubesheet', 'fixed tubesheet heat exchanger', 'tubesheet thickness', 'tubesheet stress', 'differential thermal expansion', 'expansion joint', 'shell axial stress', 'tube axial stress', 'tube buckling', 'tube-to-tubesheet joint load', 'GB/T 151', '固定管板式换热器', '固定管板', '管板计算', '管板应力', '膨胀节', '热膨胀差', '壳程圆筒轴向应力', '换热管轴向应力', '拉脱力'),
        related=('mechanical/V-8105', 'mechanical/V-8105-floating', 'mechanical/V-8113', 'mechanical/V-5001'),
    ),
    PlannedCalculation(
        id='mechanical/V-8309',
        name='Floating head cover: spherical cap head and floating flange (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Checks the floating head cover of a floating-head heat exchanger to GB/T 151-2026 clause 8.2: the thickness of the spherical cap head under tube-side pressure, the bolt loads and bolt area, the flange moments at bolt-up, under tube-side pressure and under shell-side pressure with the radial thrust of the head, and the flange thickness each of them needs.'
        ),
        methods=('GB/T 151-2026, Heat exchangers, clauses 8.2.1 to 8.2.3 (floating head cover: spherical cap head and floating flange) and table 8-5, with GB/T 150.3-2024 chapter 9 for the gasket and bolt loads',),
        keywords=('floating head cover', 'floating head flange', 'spherical cap head', 'spherically dished cover', 'dished cover with ring flange', 'floating head heat exchanger', 'GB/T 151', '浮头盖', '浮头法兰', '球冠形封头', '浮头式换热器', '浮头法兰厚度'),
        related=('mechanical/V-8310', 'mechanical/V-8105-floating', 'mechanical/V-5001', 'mechanical/V-3010'),
    ),
    PlannedCalculation(
        id='mechanical/V-8310',
        name='Hook ring of a floating head (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Calculation thickness of the hook ring (split backing ring) behind the floating tubesheet to GB/T 151-2026 clause 8.2.4: type A from the bolt load in operation and the ring factor Y, type B from the thickness of the tubesheet rim, with the shear check of the type B neck in operation and at bolt-up.'
        ),
        methods=('GB/T 151-2026, Heat exchangers, clause 8.2.4 (hook ring), table 8-6, figure 8-1 and formulas (8-9) and (8-10), with the ring factor Y of GB/T 150.3-2024 chapter 9',),
        keywords=('hook ring', 'backing ring', 'split backing ring', 'floating head backing device', 'floating head heat exchanger', 'GB/T 151', '钩圈', '浮头钩圈', '钩圈厚度', 'A 型钩圈', 'B 型钩圈'),
        related=('mechanical/V-8309', 'mechanical/V-8105-floating', 'mechanical/V-5001'),
    ),
    PlannedCalculation(
        id='mechanical/V-8408',
        name='Flow-induced vibration check of exchanger tubes by zone (GB/T 151)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Vibration check of a straight exchanger tube in one zone of the bundle to GB/T 151 annex C: the natural frequencies of the tube on its unequal spans, the damping, the vortex shedding and turbulent buffeting frequencies, the critical velocity of fluidelastic instability, the amplitudes against 2 % of the tube diameter and, for a gas, the acoustic resonance check.'
        ),
        methods=('GB/T 151-2026, Heat exchangers, annex C (flow-induced vibration): clauses C.1 to C.5, formulas (C-1) to (C-30), tables C-1 to C-6, figure C-8, and the worked example of clause C.7',),
        keywords=('flow-induced vibration', 'tube vibration', 'fluidelastic instability', 'vortex shedding', 'turbulent buffeting', 'acoustic resonance', 'natural frequency', 'critical velocity', 'heat exchanger', 'GB/T 151', '流体诱发振动', '管束振动', '换热管固有频率', '临界横流速度', '卡门旋涡', '湍流抖振', '声共振', '流体弹性不稳定'),
        related=('mechanical/V-8401', 'mechanical/V-8404', 'mechanical/V-8405', 'mechanical/V-8407'),
    ),
    PlannedCalculation(
        id='mechanical/V-2313',
        name='Circular flat cover with radial stiffening ribs (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Thickness of a circular flat cover stiffened by six or more radial ribs and a central ring, and the section modulus the rib needs together with the cover, to GB/T 150.3-2024 clause 7.9.5.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 7.9.5 (stiffened circular flat covers)',),
        keywords=('stiffened flat cover', 'ribbed flat head', 'radial stiffening ribs', 'reinforced flat cover', 'rib section modulus', 'GB/T 150.3 7.9.5', '加筋平盖', '加筋圆形平盖', '加强筋平盖', '筋板抗弯模量', '带筋平盖厚度'),
        related=('mechanical/V-2305',),
    ),
    PlannedCalculation(
        id='mechanical/V-2112',
        name='Bolted spherical cap head with a flange, head forms 2 and 3 (GB/T 150.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Thickness of the spherical cap and of its flange for a bolted dished cover to GB/T 150.3-2024 clause 7.11: head form 2 (cap welded to a flat ring flange) and head form 3 (one-piece cap with a flanged rim), narrow-face or full-face gasket, round or slotted bolt holes, pressure on the concave or the convex side.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 7.11 (dished heads with a flange), with clause 9.5.3 for the flange design moment',),
        keywords=('spherical cap head with flange', 'bolted dished cover', 'flanged spherical head', 'dished cover flange thickness', 'spherically dished cover', 'GB/T 150.3 7.11', '带法兰凸形封头', '带法兰球冠形封头', '球冠形盖', '带法兰无折边球面封头', '封头法兰厚度'),
        related=('mechanical/V-8309', 'mechanical/V-5001', 'mechanical/V-2313'),
    ),
    PlannedCalculation(
        id='mechanical/V-1208-fracture',
        name='Minimum allowable temperature of a vessel component against brittle fracture (GB/T 150.3 annex F)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Minimum allowable temperature of a pressure vessel component of carbon or low-alloy steel plate by grade, heat treatment condition and governing thickness, and its reduction for a low stress ratio, to GB/T 150.3-2024 annex F.'
        ),
        methods=('GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex F (check against low-temperature brittle fracture): clauses F.3 to F.6, table F.2 and figures F.1 to F.3',),
        keywords=('minimum allowable temperature', 'brittle fracture', 'low temperature', 'impact test exemption', 'stress ratio reduction', 'governing thickness', 'GB/T 150.3 annex F', '防脆断校核', '低温脆断', '最低允许使用温度', '控制厚度', '应力比', '免做冲击试验'),
        related=('mechanical/V-1208', 'mechanical/V-1110'),
    ),
    PlannedCalculation(
        id='mechanical/V-6307',
        name='Vortex-induced cross-wind amplitude of a vertical vessel or stack (EN 1991-1-4 annex E)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Largest cross-wind displacement of a cantilevered circular cylinder at vortex resonance, with the critical velocity, Scruton number, lateral force coefficient, correlation length and the inertia force per unit length, to EN 1991-1-4 annex E, approach 1.'
        ),
        methods=('EN 1991-1-4:2005+A1:2010, Eurocode 1: Actions on structures, Part 1-4: Wind actions, annex E (informative): clauses E.1.2 to E.1.5.2 (approach 1), tables E.1 and E.3 to E.5, figure E.2',),
        keywords=('vortex shedding amplitude', 'cross-wind vibration', 'vortex-induced vibration', 'Scruton number', 'lateral force coefficient', 'correlation length', 'EN 1991-1-4 annex E', 'stack vibration', '涡激共振振幅', '横风向共振', '横风向振幅', '斯克拉顿数', '塔器涡激振动'),
        related=('mechanical/V-6306', 'mechanical/V-6305', 'mechanical/V-6303', 'mechanical/V-6309'),
    ),
    PlannedCalculation(
        id='mechanical/V-6405',
        name='Liquid sloshing in a ground-supported tank or vessel under earthquake (Housner model)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Impulsive and convective (sloshing) masses of the liquid in a cylindrical or rectangular tank on the ground, their heights, the sloshing period, the two horizontal forces, base shear, overturning moments with and without the pressure on the bottom, and the wave height, by Housner's model."
        ),
        methods=('Nuclear Reactors and Earthquakes, TID-7024, chapter 6: Dynamic pressure on fluid containers (sections 6.2 to 6.5, equations 6.1 to 6.22, examples 1 and 2)',),
        keywords=('Housner sloshing', 'liquid sloshing', 'impulsive mass', 'convective mass', 'sloshing period', 'sloshing wave height', 'hydrodynamic pressure tank earthquake', 'TID-7024', '液体晃动', '储液晃动', '脉冲质量', '对流质量', '晃动周期', '晃动波高', '豪斯纳模型'),
        related=('mechanical/V-6403', 'mechanical/V-6401'),
    ),
    PlannedCalculation(
        id='mechanical/V-7108',
        name='Edge shear and moment at a cylinder junction under internal pressure (NASA TR R-103)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Discontinuity shear force and bending moment per unit circumference where a pressurised cylinder changes thickness or meets a hemispherical or part-spherical head or a flat head, with the resulting stresses, displacement and rotation at the edge of the cylinder, by the closed-form solutions of NASA TR R-103.'
        ),
        methods=('R. H. Johns and T. W. Orange, Theoretical elastic stress distributions arising from discontinuities and edge loads in several shell-type structures, NASA Technical Report R-103, 1961: equations 1 to 3, 17 to 22 and 26 to 30',),
        keywords=('discontinuity stress', 'edge shear and moment', 'shell junction', 'edge bending', 'cylinder hemispherical head junction', 'cylinder flat head junction', 'thickness change', 'NASA TR R-103', '边缘力', '边缘弯矩', '不连续应力', '边缘应力', '结构不连续', '筒体与封头连接'),
        related=('mechanical/V-7109', 'mechanical/V-7101', 'mechanical/V-7103'),
    ),
    PlannedCalculation(
        id='mechanical/V-6105',
        name='Anchor bolts and concrete bearing of a base ring by the shifted neutral axis method',
        tier="cloud",
        availability="hosted",
        summary=(
            'Largest anchor bolt stress and force, largest concrete bearing stress and the position of the neutral axis for a circular base ring under vertical load and overturning moment, with the bolts in tension on one side and the concrete in compression on the other.'
        ),
        methods=('Equilibrium of a thin circular ring section that carries compression on concrete and tension on bolts (own derivation of the shifted neutral axis method)',),
        keywords=('anchor bolts neutral axis', 'shifted neutral axis method', 'base ring concrete bearing', 'anchor bolt tension overturning moment', 'cracked section base ring', 'skirt base anchor bolts', '地脚螺栓', '中性轴移动法', '中性轴', '基础环', '混凝土承压应力', '裙座地脚螺栓'),
        related=('mechanical/V-6104', 'mechanical/V-6107', 'mechanical/V-6101'),
    ),
    PlannedCalculation(
        id='mechanical/V-6602',
        name='Tail lug and top lug loads while a vertical vessel is upended',
        tier="cloud",
        availability="hosted",
        summary=(
            'Loads carried by the tail lug and by the top lifting point at any angle while a vessel is turned from horizontal to vertical on two cranes, their components along and across the vessel axis, and the largest values over the whole lift.'
        ),
        methods=('Statics of a rigid vessel hung from two vertical lift lines while it is turned from horizontal to vertical (own derivation)',),
        keywords=('tailing lug load', 'upending loads', 'erection of vertical vessel', 'lifting lug load versus angle', 'tail crane load', 'trunnion load during upending', '尾部吊耳', '翻身载荷', '溜尾吊耳', '塔器吊装', '吊耳受力', '主吊与溜尾'),
        related=('mechanical/V-6603', 'mechanical/V-6604'),
    ),
    PlannedCalculation(
        id='mechanical/G-1102',
        name='Nominal yield and tensile strength of hot-rolled structural steel (EN 1993-1-1 table 3.1)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Nominal f_y and f_u of a hot-rolled steel grade of EN 10025-2 to -6 (S235 to S460) for the element thickness up to 80 mm, from EN 1993-1-1 table 3.1, with f_u/f_y and the material factor ε.'
        ),
        methods=('EN 1993-1-1:2005 table 3.1, hot-rolled steels of EN 10025-2 to -6',),
        keywords=('S355 yield strength', 'S235 fy fu', 'Eurocode steel grade strength', 'EN 1993-1-1 table 3.1', 'EN 10025 yield strength thickness', 'nominal yield strength thickness', '欧标钢材屈服强度', 'S355 屈服强度', '欧标钢材强度 板厚'),
        related=('mechanical/G-1103', 'mechanical/G-1107', 'mechanical/G-2002'),
    ),
    PlannedCalculation(
        id='mechanical/G-1103',
        name='Nominal yield and tensile strength of structural hollow sections (EN 1993-1-1 table 3.1)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Nominal f_y and f_u of a hot-finished (EN 10210-1) or cold-formed (EN 10219-1) hollow section grade for the wall thickness, from the second sheet of EN 1993-1-1 table 3.1, with f_u/f_y and ε.'
        ),
        methods=('EN 1993-1-1:2005 table 3.1 (continued), hollow sections of EN 10210-1 and EN 10219-1',),
        keywords=('hollow section yield strength', 'S355H fy', 'EN 10210 strength', 'EN 10219 strength', 'cold formed hollow section steel strength', 'RHS SHS CHS steel grade', '欧标空心型钢强度', '冷成型钢管 屈服强度', '热成型钢管 屈服强度'),
        related=('mechanical/G-1102', 'mechanical/G-1202', 'mechanical/G-1203'),
    ),
    PlannedCalculation(
        id='mechanical/G-7401',
        name='Stainless steel strengths and stress-strain curve (EN 1993-1-4)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Nominal f_y and f_u of a structural stainless steel grade of EN 10088 for the product form and thickness (EN 1993-1-4 table 2.1), its E and G, the coefficient n of table 4.1, the two-stage Ramberg-Osgood stress-strain curve of annex C, and the secant modulus for deflections (4.2).'
        ),
        methods=('EN 1993-1-4:2006 table 2.1, table 4.1, 4.2 and annex C',),
        keywords=('stainless steel yield strength', 'EN 1993-1-4 table 2.1', 'Ramberg-Osgood stainless', 'stainless steel stress strain curve', 'secant modulus stainless deflection', '1.4301 yield strength', '1.4404 1.4462 duplex strength', '不锈钢 屈服强度', '不锈钢 应力应变曲线', '不锈钢 割线模量', 'Ramberg-Osgood 模型'),
        related=('mechanical/G-1102', 'mechanical/G-1107'),
    ),
    PlannedCalculation(
        id='mechanical/G-8417',
        name='Steel strength and stiffness in a lasting high-temperature environment, 100 to 600 °C (GB 50017)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Reduction of the design strength and of the elastic modulus of structural steel that works for a long time at a raised temperature, such as flues, furnace and hot-process structures, from the table in the commentary to GB 50017-2017 clause 18.3.2, with the free thermal expansion and the 150 °C limit for high-strength bolts. It is not for fire.'
        ),
        methods=('GB 50017-2017 18.3 and commentary table 24; GB 55006-2021 6.3.4',),
        keywords=('high temperature environment steel', 'steel strength reduction temperature', 'elevated temperature design strength', 'hot process steel structure', 'GB 50017 18.3', '高温环境', '高温工作环境', '钢材强度设计值折减', '高温弹性模量', '隔热', '烟道钢结构'),
        related=('mechanical/G-8405', 'mechanical/G-1107', 'mechanical/G-8413'),
    ),
    PlannedCalculation(
        id='mechanical/G-3206',
        name='Overall stability factor of a simply supported rolled I-beam from the table (GB 50017 table C.0.2)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Reads the overall (lateral-torsional) stability factor φ_b of a simply supported hot-rolled ordinary I-beam (GB/T 706 numbers 10 to 63) from GB 50017-2017 table C.0.2 by the loading, the section number and the free length of the compression flange, scales it for the steel grade and replaces values above 0.6 by φ'_b."
        ),
        methods=('GB 50017-2017 appendix C, table C.0.2 and formula (C.0.1-7)',),
        keywords=('rolled I-beam stability factor', 'phi_b table rolled I beam', 'GB 50017 table C.0.2', 'lateral torsional buckling GB rolled I section', '普通工字钢 整体稳定系数', '轧制普通工字钢简支梁 φb', '工字钢梁 稳定系数 查表'),
        related=('mechanical/G-3205', 'mechanical/G-3201'),
    ),
    PlannedCalculation(
        id='mechanical/G-8409',
        name='Steel beam-column in fire, class 1 to 3 sections: buckling and lateral-torsional interaction (EN 1993-1-2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Fire check of a steel member under axial compression and bending about one or both axes, class 1, 2 or 3 section at a uniform temperature, by the interaction expressions (4.21a) to (4.21d) of EN 1993-1-2 4.2.3.5: flexural buckling with k_y and k_z, and lateral-torsional buckling with k_LT and χ_LT,fi, using the reduction factors of table 3.1.'
        ),
        methods=('EN 1993-1-2:2005 4.2.3.5, expressions (4.21a) to (4.21d), figure 4.2, table 3.1',),
        keywords=('beam column fire', 'combined bending and compression fire', 'fire interaction formula', 'EN 1993-1-2 4.2.3.5', 'lateral torsional buckling fire', 'k_LT fire', '火灾下压弯构件', '抗火 压弯 相关公式', '火灾 侧扭屈曲', '欧标 抗火 压弯'),
        related=('mechanical/G-8408', 'mechanical/G-8405', 'mechanical/G-8407', 'mechanical/G-4107'),
    ),
    PlannedCalculation(
        id='mechanical/G-4106',
        name='Beam-column interaction factors k_ij, method 1, with checks (6.61) and (6.62) (EN 1993-1-1 Annex A)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Interaction factors k_yy, k_yz, k_zy and k_zz of method 1 (EN 1993-1-1 Annex A, table A.1 with the AC2 corrections) for a member in compression and biaxial bending, with the auxiliary terms C_ij, the equivalent moment factors C_my, C_mz and C_mLT of table A.2, and the member checks (6.61) and (6.62).'
        ),
        methods=('EN 1993-1-1:2005 incl. AC:2009 Annex A, tables A.1 and A.2; 6.3.3 (6.61), (6.62)',),
        keywords=('interaction factors method 1', 'annex A kij', 'Eurocode beam column method 1', 'EN 1993-1-1 annex A', 'C_mLT', '压弯构件 相互作用系数 方法1', '欧标 附录A kij', '压弯 稳定 欧标'),
        related=('mechanical/G-4105', 'mechanical/G-4107', 'mechanical/G-4108', 'mechanical/G-2202'),
    ),
    PlannedCalculation(
        id='mechanical/G-4109',
        name='General method for lateral and lateral-torsional buckling of structural components (EN 1993-1-1 6.3.4)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Out-of-plane buckling check of a member or plane frame by the general method of EN 1993-1-1 6.3.4: global slenderness λ̄_op from the load amplifiers α_ult,k and α_cr,op (for example from a finite element analysis), χ_op as the lesser of χ and χ_LT or interpolated between them, and the check χ_op·α_ult,k/γ_M1 ≥ 1.'
        ),
        methods=('EN 1993-1-1:2005 incl. AC:2009 6.3.4 (6.63) to (6.66); tables 6.1 and 6.3',),
        keywords=('general method 6.3.4', 'alpha ult k alpha cr op', 'global slenderness lambda op', 'out of plane buckling frame Eurocode', 'tapered member lateral torsional buckling', '欧标 一般方法 6.3.4', '平面外屈曲 一般方法', '变截面构件 侧扭屈曲 欧标'),
        related=('mechanical/G-3104', 'mechanical/G-3301', 'mechanical/G-4106', 'mechanical/G-4107'),
    ),
    PlannedCalculation(
        id='mechanical/G-5009',
        name='Reduced stress method for stiffened and unstiffened plates (EN 1993-1-5 section 10)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Buckling check of a plate panel under σ_x, σ_z and τ acting together by the reduced stress method of EN 1993-1-5 section 10: α_ult,k from the von Mises criterion (10.3), α_cr given or built from the component amplifiers (10.6), λ̄_p, the reduction factors ρ_x, ρ_z and χ_w, and the check (10.4) or (10.5).'
        ),
        methods=('EN 1993-1-5:2006 incl. AC:2009 section 10 (10.1) to (10.6); 4.4(2); table 5.1',),
        keywords=('reduced stress method', 'EN 1993-1-5 section 10', 'plate buckling combined stresses', 'alpha ult k plate', '板件 折减应力法', '欧标 板件屈曲 组合应力', '腹板 组合应力 屈曲 欧标'),
        related=('mechanical/G-5004', 'mechanical/G-5005', 'mechanical/G-5101', 'mechanical/G-5001'),
    ),
    PlannedCalculation(
        id='mechanical/G-6503',
        name='Initial rotational stiffness of a beam-to-column joint by the component method (EN 1993-1-8 6.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Rotational stiffness S_j,ini and S_j of a single-sided or double-sided beam-to-column joint with a welded or bolted end-plate connection by the component method of EN 1993-1-8 6.3: stiffness coefficients k1 to k5 and k10 of table 6.11, the equivalent coefficient k_eq and lever arm z_eq for two or three bolt-rows (6.29 to 6.31), and μ for the moment level (6.28).'
        ),
        methods=('EN 1993-1-8:2005 incl. AC:2009 6.3.1 to 6.3.3 (6.27) to (6.31); tables 5.4, 6.8 to 6.11',),
        keywords=('joint rotational stiffness', 'Sj,ini component method', 'EN 1993-1-8 6.3', 'stiffness coefficients k1 k2 k3', 'keq zeq end plate', '欧标 节点 初始转动刚度', '组件法 刚度系数', '梁柱节点 刚度 欧标'),
        related=('mechanical/G-6501', 'mechanical/G-6308'),
    ),
    PlannedCalculation(
        id='mechanical/G-7604',
        name='Composite column by the simplified method (EN 1994-1-1 6.7.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Encased, partially encased or concrete filled composite column by the simplified method of EN 1994-1-1 6.7.3: N_pl,Rd, δ, (EI)_eff with creep, N_cr, λ̄ and χ from the buckling curve of table 6.5 for the axial check (6.44); with M_pl,Rd also the second-order moment by (6.43) with the member imperfection, μ_d from the polygonal interaction curve and the check (6.45).'
        ),
        methods=('EN 1994-1-1:2004 incl. AC:2009 6.7.3 (6.27) to (6.45); tables 6.4 and 6.5',),
        keywords=('composite column simplified method', 'EN 1994-1-1 6.7.3', 'concrete filled tube column eurocode', 'encased composite column', '欧标 组合柱 简化法', '钢管混凝土柱 欧标', '型钢混凝土柱 欧标'),
        related=('mechanical/G-7601', 'mechanical/G-7602', 'mechanical/G-4109'),
    ),
    PlannedCalculation(
        id='mechanical/G-5007',
        name='Plate and column type buckling of a compressed plate panel (EN 1993-1-5 4.5)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Reduction factor ρ_c of a compressed unstiffened or longitudinally stiffened plate by EN 1993-1-5 4.5: plate type ρ from λ̄_p (σ_cr,p given, from the orthotropic plate of Annex A.1 or the one-stiffener strut of A.2.2), column type χ_c from σ_cr,c with the increased imperfection factor α_e, and the interpolation (4.13).'
        ),
        methods=('EN 1993-1-5:2006 incl. AC:2009 4.5.2 to 4.5.4 (4.7) to (4.13); Annex A.1, A.2.2',),
        keywords=('column-like plate buckling', 'stiffened plate rho c', 'EN 1993-1-5 4.5', 'longitudinal stiffener interpolation', '欧标 加劲板 柱型屈曲', '板型 柱型 插值 ρc'),
        related=('mechanical/G-5004', 'mechanical/G-5009', 'mechanical/G-5001'),
    ),
    PlannedCalculation(
        id='mechanical/G-7004',
        name='Distortional buckling of a flange with an edge stiffener (EN 1993-1-3 5.5.3.2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Reduction factor χ_d and reduced thickness t_red of a single edge fold (lip) of a cold-formed C or Z flange by EN 1993-1-3 5.5.3.2: initial effective widths b_e2 and c_eff, spring stiffness K by (5.10b) or given, σ_cr,s by (5.15), χ_d by (5.12) and the optional iteration with λ̄_p,red = λ̄_p·√χ_d.'
        ),
        methods=('EN 1993-1-3:2006 incl. AC:2009 5.5.3.1, 5.5.3.2 (5.10b), (5.12) to (5.17)',),
        keywords=('distortional buckling edge stiffener', 'lipped channel chi d', 'EN 1993-1-3 5.5.3.2', 'reduced thickness t red', '冷弯 卷边 畸变屈曲', '边缘加劲 弹簧刚度 χd'),
        related=('mechanical/G-7003', 'mechanical/G-7007', 'mechanical/G-5004', 'mechanical/G-5005'),
    ),
    PlannedCalculation(
        id='mechanical/G-7005',
        name='Distortional buckling of an element with an intermediate stiffener (EN 1993-1-3 5.5.3.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Reduction factor χ_d and reduced thickness t_red of one intermediate stiffener (groove or bend) in a compressed plane element by EN 1993-1-3 5.5.3.3: effective widths b_1,e2 and b_2,e1, A_s (5.18), K from (5.11) with no rotational restraint or given, σ_cr,s (5.19), χ_d (5.12) and the optional iteration (5.20).'
        ),
        methods=('EN 1993-1-3:2006 incl. AC:2009 5.5.3.1 (5.11), 5.5.3.3 (5.18) to (5.21)',),
        keywords=('intermediate stiffener distortional buckling', 'groove stiffener chi d', 'EN 1993-1-3 5.5.3.3', 'stiffened flange sheeting', '冷弯 中间加劲肋 畸变屈曲', '中间加劲 折减厚度'),
        related=('mechanical/G-7004', 'mechanical/G-7007', 'mechanical/G-5004'),
    ),
    PlannedCalculation(
        id='mechanical/G-5006',
        name='Effective section properties of a class 4 I-section (EN 1993-1-5 4.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'A_eff, the centroid shift e_N and W_eff of a welded or rolled I-section with unequal flanges by EN 1993-1-5 4.3 and 4.4: flange outstands and web reduced by ρ of (4.2) and (4.3) for axial compression, and for major-axis bending with the top flange compressed, using ψ of the web from the effective compression flange and the gross web.'
        ),
        methods=('EN 1993-1-5:2006 incl. AC:2009 4.3, 4.4 (4.1) to (4.3), tables 4.1 and 4.2',),
        keywords=('class 4 effective section', 'effective area A eff e N', 'effective section modulus W eff', 'EN 1993-1-5 4.3', '欧标 第4类截面 有效截面', '有效面积 形心偏移 eN'),
        related=('mechanical/G-5004', 'mechanical/G-5005', 'mechanical/G-5007', 'mechanical/G-1410'),
    ),
    PlannedCalculation(
        id='mechanical/G-7006',
        name='Effective section of a lipped C section (EN 1993-1-3 5.5)',
        tier="cloud",
        availability="hosted",
        summary=(
            'A_eff with the centroid shift e_N for axial compression, and I_eff and W_eff for major-axis bending, of a cold-formed lipped channel by EN 1993-1-3 5.5: local buckling of web, flanges and lips by EN 1993-1-5, distortional buckling of the edge stiffeners by 5.5.3.2 with the reduced thickness t_red.'
        ),
        methods=('EN 1993-1-3:2006 incl. AC:2009 5.5.2, 5.5.3.2; EN 1993-1-5 4.3, 4.4',),
        keywords=('lipped channel effective section', 'cold-formed C section A eff W eff', 'EN 1993-1-3 5.5', 'effective section modulus purlin', '冷弯 卷边槽钢 有效截面', 'C型钢 有效截面模量'),
        related=('mechanical/G-7004', 'mechanical/G-7003', 'mechanical/G-7007', 'mechanical/G-7010'),
    ),
    PlannedCalculation(
        id='mechanical/G-7307',
        name='Compression flange of trapezoidal sheeting with intermediate stiffeners (EN 1993-1-3 5.5.3.4.2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Distortional buckling of the compression flange of a trapezoidal profiled sheet with one central or two symmetric intermediate stiffeners by EN 1993-1-3 5.5.3.4.2: A_s and I_s by figure 5.11, σ_cr,s by (5.22) or (5.23a) with the web restraint k_w of (5.24) to (5.28) or 1.0, χ_d, A_s,red (5.29) and t_red. For three or more equal stiffeners, the effective area of the whole flange by (5.23b), (5.23c) and EN 1993-1-5 Annex E.'
        ),
        methods=('EN 1993-1-3:2006 incl. AC:2009 5.5.3.4.2, (5.22) to (5.29), figure 5.11', 'EN 1993-1-5:2006 Annex E.1, (E.1)'),
        keywords=('trapezoidal sheeting flange stiffener', 'profiled sheet distortional buckling', 'EN 1993-1-3 5.5.3.4', 'k_w rotational restraint sheeting', '压型钢板 中间加劲 畸变屈曲', '梯形压型板 受压翼缘 有效截面'),
        related=('mechanical/G-7005', 'mechanical/G-7308', 'mechanical/G-7004'),
    ),
    PlannedCalculation(
        id='mechanical/G-7303',
        name='Purlin restrained by sheeting: free flange method (EN 1993-1-3 10.1)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Purlin with its top flange fastened to sheeting, checked by the equivalent lateral load method of EN 1993-1-3 10.1: q_h,Ed = k_h·q_Ed on the free flange, lateral spring K (10.13), R (10.6), M_fz,Ed from table 10.1, cross-section stresses (10.3a), (10.3b) and free flange buckling (10.7) with l_fz of (10.9) or (10.10a).'
        ),
        methods=('EN 1993-1-3:2006 incl. AC:2009 10.1.4, 10.1.5.1, tables 10.1, 10.2a, 10.2b',),
        keywords=('purlin free flange lateral load', 'sheeting restrained purlin eurocode', 'EN 1993-1-3 10.1', 'k_h equivalent lateral load', '檩条 自由翼缘 等效侧向荷载', '受屋面板约束的檩条'),
        related=('mechanical/G-7302', 'mechanical/G-7304', 'mechanical/G-7301'),
    ),
    PlannedCalculation(
        id='mechanical/G-7309',
        name='Sheeting diaphragm: shear stiffness and stressed skin checks (EN 1993-1-3 10.1.1, 10.3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Shear stiffness of trapezoidal sheeting (10.1b) or liner trays (10.24), the lateral restraint condition for a purlin (10.1a), and the stressed skin rules of EN 1993-1-3 10.3: diaphragm shear stress ≤ 0.25f_yb/γ_M1, fastener failure hierarchy (25 % and 40 % margins), openings, seam spacing, and liner tray T_v,Rd (10.22) and T_v,Cd (10.23).'
        ),
        methods=('EN 1993-1-3:2006 incl. AC:2009 10.1.1 (10.1a), (10.1b); 10.3.4, 10.3.5 (10.22) to (10.24)',),
        keywords=('stressed skin diaphragm sheeting', 'sheeting shear stiffness purlin restraint', 'EN 1993-1-3 10.3', 'liner tray shear flow', '蒙皮效应 压型钢板 抗剪', '屋面板 剪切刚度 檩条侧向约束'),
        related=('mechanical/G-7303', 'mechanical/G-7310', 'mechanical/G-7308'),
    ),
    PlannedCalculation(
        id='mechanical/G-8204',
        name='Crane actions on runway beams: dynamic factors, drive and skewing forces (EN 1991-3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Characteristic crane actions to EN 1991-3: dynamic factors φ_1 to φ_7 (tables 2.4, 2.5, 2.6, 2.10, (2.13)), drive force K (2.5) with the longitudinal and transverse forces H_L and H_T (2.2) to (2.4), skewing forces S and H_S (2.6) to (2.12) with tables 2.7 to 2.9, and the buffer force H_B,1 (2.15).'
        ),
        methods=('EN 1991-3:2006 2.6, 2.7.2 to 2.7.4, 2.10, 2.11.1, tables 2.4 to 2.10',),
        keywords=('crane skewing force eurocode', 'crane dynamic factor phi', 'EN 1991-3 crane actions', 'crane drive force runway', '欧标 吊车荷载 动力系数', '吊车 歪斜力 导向力'),
        related=('mechanical/G-8201', 'mechanical/G-8202', 'mechanical/G-8212'),
    ),
    PlannedCalculation(
        id='mechanical/G-1216',
        name='Sectorial coordinates and warping constant of a thin-walled open section',
        tier="cloud",
        availability="hosted",
        summary=(
            'For an unbranched thin-walled open section given as a chain of up to seven midline segments: area, centroid, second moments, shear centre, normalised sectorial coordinate ω at each node, warping constant I_w, torsion constant I_t and the largest sectorial static moment S_ω for warping shear.'
        ),
        methods=('Thin-walled open section theory (Vlasov): sectorial coordinate, shear centre, warping constant',),
        keywords=('sectorial coordinate warping constant', 'shear centre thin-walled open section', 'warping constant channel lipped section', 'sectorial static moment', '扇性坐标 扇性静矩', '翘曲常数 剪心 薄壁开口截面'),
        related=('mechanical/G-3309', 'mechanical/G-7006'),
    ),
    PlannedCalculation(
        id='mechanical/G-3505',
        name='Warping torsion of a thin-walled open-section beam: twist, bimoment and stresses',
        tier="cloud",
        availability="hosted",
        summary=(
            'Non-uniform torsion of a single-span I, channel or Z beam with fork, fixed (warping prevented) or free ends under a concentrated torque at any point and/or a uniform distributed torque, solved exactly by Vlasov theory: the largest twist, bimoment, warping and St Venant torques, values at a chosen point, and the warping normal, warping shear and St Venant shear stresses from ω, S_ω and t.'
        ),
        methods=('Non-uniform torsion of thin-walled open sections (Vlasov), exact solution',),
        keywords=('warping torsion bimoment', 'non-uniform torsion open section', 'torsion of I beam twist angle', 'warping normal stress', '约束扭转 双力矩', '翘曲正应力 扭转角'),
        related=('mechanical/G-1216', 'mechanical/G-3309'),
    ),
    PlannedCalculation(
        id='mechanical/G-4314',
        name='Second-order elastic analysis and α_cr of a plane frame (matrix displacement method)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Linear and second-order elastic analysis of a small rigid-jointed plane frame (up to 6 nodes and 6 members, node loads and downward member loads): the elastic critical load factor α_cr, the first- and second-order largest moments and sway, the moment amplification and the EN 1993-1-1 5.2.1 and 5.2.2 checks (α_cr ≥ 10, amplifier 1/(1 − 1/α_cr)).'
        ),
        methods=('Matrix displacement method with geometric stiffness; EN 1993-1-1 5.2',),
        keywords=('second order frame analysis', 'alpha cr elastic critical load factor', 'P-delta frame stiffness matrix', 'frame buckling load factor', '二阶弹性分析 框架', '临界荷载系数 αcr'),
        related=('mechanical/G-4301', 'mechanical/G-4302'),
    ),
    PlannedCalculation(
        id='mechanical/G-3611',
        name='Horizontally curved beam under vertical load (bending and torsion)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Deflection, bending moment and torque in a single-span beam curved in plan (circular arc) under a uniform vertical load and/or a point load, with each end fixed, torsionally restrained (free to rotate in bending), pinned or free: largest values, midspan values, end reactions and end moments.'
        ),
        methods=('Curved-element stiffness method (flexibility of the true arc), bending and St Venant torsion',),
        keywords=('horizontally curved beam', 'curved girder torsion', 'beam curved in plan', '平面曲梁 弯扭', '水平曲梁'),
        related=('mechanical/G-3505', 'mechanical/G-1216'),
    ),
    PlannedCalculation(
        id='mechanical/G-3308',
        name='Elastic critical moment of a web-tapered I-beam (energy method)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Elastic critical moment of a doubly symmetric welded I-beam whose depth varies linearly along the span (equal flanges), with fork supports, under end moments, a uniform load and a point load at chosen heights: Rayleigh-Ritz energy solution with section properties varying along the span; reports the load factor, M_cr at the largest moment and the prismatic M_cr of the shallow and deep ends.'
        ),
        methods=('Rayleigh-Ritz energy method with section properties varying along the span',),
        keywords=('tapered beam critical moment', 'web tapered Mcr', 'lateral torsional buckling tapered member', '变截面梁 临界弯矩', '楔形梁 侧扭屈曲'),
        related=('mechanical/G-3309', 'mechanical/G-3307'),
    ),
    PlannedCalculation(
        id='mechanical/G-3508',
        name='I-beam with an eccentric load: combined bending and torsion stresses',
        tier="cloud",
        availability="hosted",
        summary=(
            'Simply supported doubly symmetric I-beam carrying a point load and/or a uniform load applied off the shear centre: bending stresses plus warping and St Venant torsion stresses (exact Vlasov solution, ends fork or warping-fixed) at the flange tip, flange-web junction and web mid-depth along the span, checked with the EN 1993-1-1 6.2.1(5) elastic yield criterion.'
        ),
        methods=('Statics for bending plus exact Vlasov solution for torsion, checked with the EN 1993-1-1 (6.1) yield criterion',),
        keywords=('eccentric load beam torsion', 'bending and torsion combined stress', 'warping stress I beam', '偏心荷载 弯扭组合应力', '工字钢 偏心 扭转'),
        related=('mechanical/G-3505', 'mechanical/G-3309'),
    ),
    PlannedCalculation(
        id='mechanical/G-7108',
        name='Finite strip method: local, distortional and global elastic buckling (signature curve)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Elastic buckling of a thin-walled lipped or plain channel, lipped Z or rectangular hollow section under uniform compression or major-axis bending by the semi-analytical finite strip method: the signature curve of buckling stress against half-wavelength gives the local and distortional critical stresses and half-wavelengths, and the global critical stress at the member length, for use in the direct strength or effective width methods.'
        ),
        methods=('Semi-analytical finite strip method (signature curve)',),
        keywords=('finite strip method', 'signature curve buckling', 'distortional buckling stress', 'cold formed local buckling stress', '有限条法 屈曲', '畸变屈曲 临界应力'),
        related=('mechanical/G-7004', 'mechanical/G-1216'),
    ),
    PlannedCalculation(
        id='mechanical/G-5406',
        name='Single rectangular web opening: Vierendeel stresses in the tees',
        tier="cloud",
        availability="hosted",
        summary=(
            'Elastic stresses around one rectangular opening in the web of a doubly symmetric I-beam, unreinforced or with horizontal bars at the opening edges, centred or off mid-depth: axial couple from the global moment, shear shared by tee stiffness, Vierendeel bending of each tee, normal and shear stresses at the flange face, opening edge and tee neutral axis at both opening ends, checked with the EN 1993-1-1 6.2.1(5) yield criterion.'
        ),
        methods=('Vierendeel analysis of the tees, checked with the EN 1993-1-1 (6.1) yield criterion',),
        keywords=('web opening beam Vierendeel', 'rectangular web penetration stresses', '腹板开孔 空腹弯矩', '梁腹板开洞 应力'),
        related=('mechanical/G-3508',),
    ),
    PlannedCalculation(
        id='mechanical/G-9406',
        name='Silo: Janssen wall pressures and wall forces (vertical part)',
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressures of a stored granular solid on the vertical wall of a circular or rectangular silo by Janssen's theory: vertical stress, horizontal wall pressure, wall friction traction and the vertical force carried by the wall at a depth below the equivalent surface, with the hoop and axial membrane stresses of a circular steel wall. The lateral pressure ratio K and wall friction μ are your input."
        ),
        methods=('Janssen slice equilibrium with membrane wall stresses (own derivation)',),
        keywords=('Janssen silo pressure', 'silo wall friction force', '筒仓 Janssen 压力', '筒仓 侧压力 摩擦力'),
        related=(),
    ),
    PlannedCalculation(
        id='mechanical/G-5408',
        name='Cellular beam: Vierendeel and web-post stresses at circular openings',
        tier="cloud",
        availability="hosted",
        summary=(
            'Elastic stresses in a doubly symmetric I-beam with regularly spaced, centred circular web openings: the tees above and below an opening are checked at cuts every degree around the opening for the axial couple from the global moment and the Vierendeel bending from the shear, and the web post between two openings for the horizontal shear it transfers, all with the EN 1993-1-1 6.2.1(5) yield criterion. Web-post buckling is not covered.'
        ),
        methods=('Vierendeel and web-post statics with least work (own derivation), checked with the EN 1993-1-1 (6.1) yield criterion',),
        keywords=('cellular beam Vierendeel', 'castellated circular openings web post', '蜂窝梁 圆孔 空腹弯矩', '圆孔梁 腹板墩柱 水平剪力'),
        related=('mechanical/G-5406',),
    ),
    PlannedCalculation(
        id='mechanical/G-9412',
        name='Bin or tank wall panel: rectangular plate under linearly varying lateral pressure',
        tier="cloud",
        availability="hosted",
        summary=(
            'Deflection, bending moments and surface stress of a flat rectangular steel plate panel between stiffeners under a pressure that varies linearly over its height, as on a bin, hopper or tank wall, with simply supported or clamped sides and a simply supported, clamped or free top and bottom edge, checked with the EN 1993-1-1 6.2.1(5) yield criterion.'
        ),
        methods=('Ritz solution of thin-plate bending (own derivation), checked with the EN 1993-1-1 (6.1) yield criterion',),
        keywords=('bin wall plate panel', 'plate hydrostatic pressure', 'out-of-plane loaded plate', '料仓壁板 侧压力', '加劲板区格 面外荷载'),
        related=('mechanical/G-9406',),
    ),
    PlannedCalculation(
        id='mechanical/G-6402',
        name='Welded HSS truss connections: T, Y, cross and K, gapped or overlapped (AISC 360 K3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Available axial strength of the branches of welded hollow-section truss connections by AISC 360-22 Section K3, LRFD or ASD: round T, Y, cross, gapped K and overlapped K (chord plastification, punching), and rectangular gapped K (plastification, punching, chord side wall shear, uneven load) and overlapped K, with the chord stress factor and every limit of tables K3.1A and K3.2A.'
        ),
        methods=('AISC 360-22 Section K3, tables K3.1 to K3.2A',),
        keywords=('HSS truss connection', 'AISC 360 K3', 'HSS K-connection gap overlap', 'chord plastification', 'round HSS T Y cross connection', '美标 HSS 桁架节点', '空心型钢 K 形节点 美标', '钢管桁架 相贯节点 AISC'),
        related=('mechanical/G-6401', 'mechanical/G-6404', 'mechanical/G-6405'),
    ),
    PlannedCalculation(
        id='mechanical/G-6403',
        name='Welded HSS moment connections: T, Y and cross, bending with axial force (AISC 360 K4)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Available flexural strength of welded hollow-section moment connections by AISC 360-22 Section K4, LRFD or ASD: round T, Y and cross-connections in and out of plane (chord plastification, punching) with the axial strength of table K3.1 and the interaction of axial force and both moments; rectangular T and cross-connections by chord sidewall yielding and chord distortional failure. Limits of tables K4.1A and K4.2A enforced.'
        ),
        methods=('AISC 360-22 Section K4, tables K4.1 to K4.2A',),
        keywords=('HSS moment connection', 'AISC 360 K4', 'Vierendeel girder HSS joint', 'in-plane out-of-plane bending branch', 'chord distortional failure', '美标 HSS 抗弯节点', '空心型钢 支管受弯 美标', '空腹桁架 钢管节点 AISC'),
        related=('mechanical/G-6402', 'mechanical/G-6401', 'mechanical/G-6407'),
    ),
    PlannedCalculation(
        id='mechanical/G-7603',
        name='Concrete-filled HSS beam-column: axial force and bending, plastic interaction curve (AISC 360 I5)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Combined compression and bending of compact concrete-filled rectangular, square and round steel tubes by AISC 360-22, LRFD or ASD: points A, B, C and D of the plastic stress distribution, slenderness reduction, the simplified interaction curve of Commentary I5 (method 2, uniaxial or biaxial) and, for comparison, the interaction equations of Section H1.1.'
        ),
        methods=('AISC 360-22 Section I5, Commentary I5 method 2, plastic stress distribution method I1.2a',),
        keywords=('concrete filled HSS beam-column', 'composite column N-M interaction', 'AISC 360 I5', 'plastic stress distribution method', 'CFT column bending', '钢管混凝土柱 压弯 美标', '组合柱 N-M 曲线', '矩形钢管混凝土 压弯相关'),
        related=('mechanical/G-7601', 'mechanical/G-7606', 'mechanical/G-7604', 'mechanical/G-4001'),
    ),
    PlannedCalculation(
        id='mechanical/G-4005',
        name='I-shaped beam-column: classification, compression, bending and interaction (AISC 360 E, F, H)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a doubly symmetric rolled or built-up I shape in compression and bending about one or both axes by AISC 360-22, LRFD or ASD: section class, column strength with slender plates (E3, E4, E7), major-axis bending by the section of chapter F that applies (F2 to F5), minor-axis bending (F6), and the interaction ratio by H1.1 and, where it is permitted, H1.3.'
        ),
        methods=('AISC 360-22 chapters E (E3, E4, E7), F (F2 to F6) and H (H1.1, H1.3)',),
        keywords=('AISC beam-column design', 'combined compression and bending W shape', 'AISC 360 H1-1a H1-1b', 'AISC 360 H1.3', 'steel column with moment check', 'wide flange beam-column', '美标 梁柱 成套校核', '压弯构件 美标', 'H型钢 压弯 AISC'),
        related=('mechanical/G-4001', 'mechanical/G-4002', 'mechanical/G-2101', 'mechanical/G-3001'),
    ),
    PlannedCalculation(
        id='mechanical/G-4209',
        name='I-shaped beam-column: section grade, strength and stability in both planes (GB 50017 chapter 8)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a doubly symmetric rolled H or welded I section in compression and bending about one or both axes by GB 50017-2017: width-to-thickness grade with the stress gradient of the web, section strength (8.1.1), and stability in and out of the plane of bending (8.2.1, 8.2.5) with the column and beam factors worked out from the dimensions.'
        ),
        methods=('GB 50017-2017 clauses 3.5.1, 7.2.1, 8.1.1, 8.2.1, 8.2.5 and C.0.5',),
        keywords=('GB 50017 beam-column design', 'Chinese steel code beam-column', '压弯构件 成套校核', '国标 压弯构件 稳定', 'H型钢柱 压弯 验算', '弯矩作用平面内稳定 平面外稳定', '双向压弯 工字形', 'GB 50017 8.2.5'),
        related=('mechanical/G-4205', 'mechanical/G-4204', 'mechanical/G-4207', 'mechanical/G-4005'),
    ),
    PlannedCalculation(
        id='mechanical/G-4110',
        name='I-shaped beam-column: class, cross-section and member buckling with annex B (EN 1993-1-1)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a doubly symmetric rolled or welded I section in compression and bending about one or both axes by EN 1993-1-1: section class under the actual stresses, cross-section resistance (6.2.9), flexural, torsional and lateral-torsional buckling (6.3.1, 6.3.2) and the member interaction formulae (6.61) and (6.62) with annex B.'
        ),
        methods=('EN 1993-1-1 clauses 5.5.2, 6.2.9, 6.3.1, 6.3.2 and 6.3.3 with annex B',),
        keywords=('Eurocode 3 beam-column design', 'EN 1993-1-1 6.3.3 check', '6.61 6.62 annex B', 'IPE HEA HEB column with moment', 'combined bending and axial compression Eurocode', '欧标 压弯构件 成套校核', '欧标 梁柱 稳定 附录 B', 'H型钢柱 欧标 压弯'),
        related=('mechanical/G-4105', 'mechanical/G-4106', 'mechanical/G-4101', 'mechanical/G-4209'),
    ),
    PlannedCalculation(
        id='mechanical/G-5402',
        name='Welded plate girder: bending, shear, stiffeners and flange welds (AISC 360 F, G, J)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a doubly symmetric welded plate girder by AISC 360-22, LRFD or ASD: web proportion limits (F13.2), bending with slender web and flange effects (F2 to F5), shear with or without tension field action (G2), intermediate stiffeners (G2.4), web-to-flange fillet welds (J2.4) and bearing stiffeners at the support (J10.8).'
        ),
        methods=('ANSI/AISC 360-22 sections F2 to F5, F13.2, G2, J2.4, J4 and J10.8',),
        keywords=('plate girder design AISC', 'welded plate girder check', 'slender web girder', 'tension field action girder', 'transverse stiffener plate girder', 'web to flange weld', '美标 板梁 成套设计', '焊接工字形板梁', '腹板加劲肋 翼缘焊缝'),
        related=('mechanical/G-3004', 'mechanical/G-3402', 'mechanical/G-5304', 'mechanical/G-5301'),
    ),
    PlannedCalculation(
        id='mechanical/G-7517',
        name='Composite beam with headed studs: bending, shear, studs, construction stage, deflection (AISC 360 I)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a simply supported composite beam with a solid slab or formed steel deck by AISC 360-22, LRFD or ASD: effective slab width, headed stud strength, full or partial composite action, plastic moment, shear of the steel section, the bare steel beam during construction, and deflection with the lower bound moment of inertia.'
        ),
        methods=('ANSI/AISC 360-22 sections I3.1, I3.2, I4.3 and I8.2 with commentary I3.2',),
        keywords=('composite beam design AISC', 'partial composite action', 'headed stud composite floor beam', 'steel deck composite beam', 'lower bound moment of inertia deflection', 'effective slab width', '美标 组合梁 成套设计', '钢-混凝土组合梁 栓钉', '部分抗剪连接 组合梁'),
        related=('mechanical/G-7505', 'mechanical/G-7508', 'mechanical/G-7510', 'mechanical/G-3401'),
    ),
    PlannedCalculation(
        id='mechanical/G-2407',
        name='Two-limb laced or battened column: stability, limbs, lacing bars or battens (GB 50017)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a steel lattice column with two equal limbs by GB 50017-2017: equivalent slenderness about the open axis, member stability in compression, or for a laced column in compression and bending, limb slenderness, lacing bars or battens under the larger of the actual and the code shear, and the limb spacing for equal slenderness about both axes.'
        ),
        methods=('GB 50017-2017 clauses 7.2.1, 7.2.3 to 7.2.7, 7.6.1 and 8.2.2',),
        keywords=('lattice column design', 'laced column check', 'battened column check', 'built-up column GB 50017', 'double channel column', 'lacing bar force', '格构柱 成套设计', '缀条柱 缀板柱', '换算长细比 分肢'),
        related=('mechanical/G-2404', 'mechanical/G-2405', 'mechanical/G-2406', 'mechanical/G-2305'),
    ),
    PlannedCalculation(
        id='mechanical/G-7607',
        name='Steel-reinforced concrete beam or column with encased steel (JGJ 138)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Resistance of a rectangular concrete beam or column with an encased steel I-section, or a cross-shaped section in a column, by the Chinese code JGJ 138-2016: bending of beams, axial and eccentric compression of columns, and shear with its section limits, for persistent and seismic design situations.'
        ),
        methods=('JGJ 138-2016 clauses 5.2.1 to 5.2.5 and 6.2.1 to 6.2.18',),
        keywords=('steel reinforced concrete column', 'SRC column', 'SRC beam', 'encased steel section JGJ 138', 'concrete encased steel China', '型钢混凝土柱', '型钢混凝土梁', '劲性混凝土', '十字形型钢', '组合结构设计规范 JGJ 138'),
        related=('mechanical/G-7602', 'mechanical/G-7604'),
    ),
    PlannedCalculation(
        id='mechanical/G-6106',
        name='Rigid beam-to-column connection (JGJ 99)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Check of a rigid connection between an H-shaped beam and an H, box or circular column by the Chinese specification JGJ 99-2015, with welded flanges and a welded or bolted web: design moment, ultimate moment against the beam plastic moment, required ultimate shear and the web bolts.'
        ),
        methods=('JGJ 99-2015 clauses 8.1.3 to 8.2.5 and F.1',),
        keywords=('rigid beam to column connection', 'welded flange bolted web', 'ultimate moment of connection', 'connection factor JGJ 99', 'strong connection weak member', '梁柱刚性连接', '栓焊混合连接', '极限受弯承载力', '连接系数', '高层民用建筑钢结构技术规程 JGJ 99'),
        related=('mechanical/G-6004', 'mechanical/G-6008'),
    ),
    PlannedCalculation(
        id='mechanical/G-9401',
        name='Self-supporting steel stack (GB 50051)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Check of a self-supporting cylindrical steel stack by the Chinese chimney code GB 50051-2013: period, critical wind speed and vortex resonance load, then strength, local shell buckling and overall stability at the base with temperature reduction, minimum wall thickness and anchor bolt force.'
        ),
        methods=('GB 50051-2013 clauses 4.3.6, 5.2.4 and 10.3.1 to 10.3.5',),
        keywords=('steel stack design', 'self-supporting steel chimney', 'vortex shedding resonance', 'critical wind speed chimney', 'shell buckling stack GB 50051', '自立式钢烟囱', '横风向风振', '涡激共振 临界风速', '烟囱设计规范 GB 50051'),
        related=('mechanical/G-2302',),
    ),
    PlannedCalculation(
        id='mechanical/G-9506',
        name='Single suspension cable of a roof (JGJ 257)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Check of a shallow single cable or tie rod between two supports by the Chinese specification JGJ 257-2012: tension under uniform and half-span loads with support movement and temperature, resistance of the cable, deflection limit, node design force and the first natural frequencies.'
        ),
        methods=('JGJ 257-2012 clauses 3.2.13, 5.6.1, 5.6.2, 6.1.3, appendix B and E.0.1',),
        keywords=('suspension cable roof', 'single cable half span load', 'cable tension resistance JGJ 257', 'natural frequency of a suspended cable', '索结构技术规程 JGJ 257', '单索', '悬索屋盖', '拉索抗拉力设计值', '索的自振频率'),
        related=('mechanical/G-9502', 'mechanical/G-9504'),
    ),
    PlannedCalculation(
        id='mechanical/G-9402',
        name='Panel of a square lattice tower (GB 50135)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Leg and brace forces in one X-braced panel of a square, straight or tapered steel lattice tower, with the least brace force, stability, strength and slenderness checks of the Chinese standard GB 50135-2019.'
        ),
        methods=('GB 50135-2019 clauses 5.2.3, 5.5.1, 5.5.2, 5.5.4 and appendix B',),
        keywords=('lattice tower leg force', 'square lattice tower bracing', 'telecom tower panel check', 'Eiffel effect least brace force', 'GB 50135 high-rising structures', '格构塔', '钢塔架 塔柱', '斜杆最小内力', '通信塔 电视塔 高耸结构设计标准'),
        related=('mechanical/G-2302',),
    ),
    PlannedCalculation(
        id="mechanical/F-2111",
        name="Axial piston pump: moment on the swash plate and control force",
        tier="cloud",
        availability="hosted",
        summary=(
            "Mean moment of the pistons about the tilting axis of a swash plate, its swing with every piston and the force the control piston needs, from pressures, speed and the transitions of the valve plate."
        ),
        methods=("Piston forces on the tilted plate over one turn",),
        keywords=("swash plate moment", "swivel torque", "pump control piston force", "yoke moment", "pressure carry-over angle", "displacement control of a pump", "斜盘力矩", "变量机构力", "变量活塞力", "斜盘倾覆", "配流盘过渡角", "柱塞泵变量",),
        related=("mechanical/F-2104", "mechanical/F-2110", "mechanical/F-2112",),
    ),
    PlannedCalculation(
        id="mechanical/F-2112",
        name="Slipper of an axial piston pump: hydrostatic balance, oil film, leakage and friction",
        tier="cloud",
        availability="hosted",
        summary=(
            "How much of the piston force the oil under the slipper carries, the film on which an overbalanced slipper floats, its leakage and friction, and the film with the lowest loss."
        ),
        methods=("Hydrostatic bearing theory of a slipper with orifice and sealing land",),
        keywords=("slipper balance", "hydrostatic slipper", "swash plate pump slipper", "balance ratio", "slipper film thickness", "滑靴静压平衡", "滑靴油膜厚度", "剩余压紧系数", "柱塞泵滑靴", "静压支承",),
        related=("mechanical/F-2110", "mechanical/F-2104", "mechanical/F-2108",),
    ),
    PlannedCalculation(
        id="mechanical/F-3207",
        name="Load capacity of a pin-mounted hydraulic cylinder: weight, eccentric pins and play until the rod yields",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pushing force at which the piston rod of an extended cylinder starts to yield, with the stiffness of tube, rod and gland, the weight of a level or inclined cylinder, eccentric pins and the play of the guides, and the deflection and stress at a given force."
        ),
        methods=("ISO/TS 13725 method for pin-mounted cylinders",),
        keywords=("hydraulic cylinder load capacity", "ISO/TS 13725", "cylinder self weight buckling", "eccentric rod load", "gland play misalignment", "液压缸承载能力", "液压缸自重挠度", "水平安装液压缸", "偏心受压活塞杆", "导向间隙",),
        related=("mechanical/F-3208", "mechanical/F-3202", "mechanical/F-3205", "mechanical/F-3206",),
    ),
    PlannedCalculation(
        id="mechanical/F-3208",
        name="Buckling of a hydraulic cylinder as a stepped column: tube, rod and gland",
        tier="cloud",
        availability="hosted",
        summary=(
            "Critical load of an extended hydraulic cylinder with the real stiffness of the tube, the rod and the joint between piston and gland, for pinned, clamped or free ends. It shows how much is gained over the usual check that counts the whole length as rod."
        ),
        methods=("Stepped column of tube and rod, exact buckling condition",),
        keywords=("stepped column buckling", "cylinder tube and rod buckling", "hydraulic cylinder critical load", "gland and piston overlap", "阶梯压杆", "液压缸临界力", "缸筒和活塞杆屈曲", "变截面压杆稳定",),
        related=("mechanical/F-3207", "mechanical/F-3202", "mechanical/F-3204",),
    ),
    PlannedCalculation(
        id="mechanical/F-3210",
        name="Buckling of a telescopic hydraulic cylinder with several stages",
        tier="cloud",
        availability="hosted",
        summary=(
            "Exact elastic buckling load of an extended telescopic cylinder, given as a list of sections with their diameters and lengths, and the bending stress and deflection that the play of the guides causes under a load."
        ),
        methods=("Column of several sections, exact buckling condition",),
        keywords=("telescopic cylinder", "multi-stage cylinder", "stepped column buckling", "tipper cylinder", "guide clearance", "伸缩缸", "多级缸", "多级伸缩缸屈曲", "伸缩油缸稳定性", "变截面压杆", "导向间隙", "自卸车伸缩缸失稳", "多级伸缩缸全伸",),
        related=("mechanical/F-3208", "mechanical/F-3207", "mechanical/F-3202",),
    ),
    PlannedCalculation(
        id="mechanical/F-3309",
        name="Ideal cylinder cushion: throttle area over the stroke for constant deceleration",
        tier="cloud",
        availability="hosted",
        summary=(
            "Throttle area at each place of the cushion stroke that brakes a hydraulic cylinder evenly, with the lowest possible cushion pressure, for a tapered spear or a row of holes, and how much worse a fixed throttle is."
        ),
        methods=("Constant deceleration with the orifice equation",),
        keywords=("constant deceleration cushion", "ideal cushion profile", "metering pin", "tapered cushion spear", "row of holes cushion", "恒减速缓冲", "理想节流型线", "变节流缓冲", "多孔缓冲", "缓冲柱塞锥度",),
        related=("mechanical/F-3301", "mechanical/F-3304", "mechanical/F-3305", "mechanical/F-3306",),
    ),
    PlannedCalculation(
        id="mechanical/F-3407",
        name="Best pivot points of a lifting cylinder for the smallest force",
        tier="cloud",
        availability="hosted",
        summary=(
            "Searches the base pin and the pin on the arm of a cylinder that lifts a hinged arm, inside the space you allow, for the smallest peak force over the whole lift, with a cylinder that really fits between its pins."
        ),
        methods=("Lever arm of a cylinder between two pins, smallest peak force",),
        keywords=("cylinder mounting position", "pivot point optimization", "boom cylinder", "lifting arm", "smallest cylinder force", "tipping cylinder", "铰点位置优化", "铰点优化", "变幅油缸", "最省力的铰点", "举升机构", "三铰点",),
        related=("mechanical/F-3401", "mechanical/F-3403", "mechanical/F-3208",),
    ),
    PlannedCalculation(
        id="mechanical/F-4113",
        name="Direct-acting relief valve: chatter and damping",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks whether a direct-acting relief valve runs steadily or chatters at a given flow, with its natural frequency, damping ratio and the damping it needs."
        ),
        methods=("Linearised poppet and oil volume with the Routh criterion",),
        keywords=("relief valve chatter", "relief valve stability", "valve squeal", "poppet valve vibration", "damping of a relief valve", "溢流阀啸叫", "溢流阀稳定性", "溢流阀振动", "溢流阀动态", "阀芯振荡", "阻尼设计",),
        related=("mechanical/F-4101", "mechanical/F-4102", "mechanical/F-4303",),
    ),
    PlannedCalculation(
        id="mechanical/F-4308",
        name="Load-sensing system: how several sections share the pump flow",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pump pressure, flow of every section and power loss of a load-sensing circuit with several movements at the same time, also when the pump is too small, for compensators in front of or behind the spools."
        ),
        methods=("Orifice equation and flow balance of parallel sections",),
        keywords=("load sensing", "flow sharing", "pre-compensated valve", "post-compensated valve", "LUDV", "individual pressure compensator", "负载敏感", "流量分配", "抗流量饱和", "阀前补偿", "阀后补偿", "多路阀",),
        related=("mechanical/F-4206", "mechanical/F-8005", "mechanical/F-8003",),
    ),
    PlannedCalculation(
        id="mechanical/F-4413",
        name="Double nozzle-flapper pilot stage: control pressure, gains at null, leakage and flapper force",
        tier="cloud",
        availability="hosted",
        summary=(
            "Control pressures of a servo valve pilot stage with two nozzles and two fixed orifices over the position of the flapper, its flow and pressure gain at null, the oil it always uses and the force of the jets."
        ),
        methods=("Orifice bridge of two fixed and two variable orifices",),
        keywords=("nozzle flapper", "flapper valve", "servo valve pilot stage", "null leakage", "pressure gain at null", "喷嘴挡板", "喷嘴挡板阀", "伺服阀先导级", "零位压力增益", "零位泄漏",),
        related=("mechanical/F-4402", "mechanical/F-4404", "mechanical/F-4407",),
    ),
    PlannedCalculation(
        id="mechanical/F-4505",
        name="Crossing bores in a manifold: stress at the corner and pressure fatigue",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stress at the edge where a cross bore meets a pressurised bore, from the stress concentration in a thick wall, with a check against yielding and, for a pulsating pressure, against the Goodman line."
        ),
        methods=("Lamé stresses with a small cross hole, Goodman line",),
        keywords=("cross bore", "intersecting bores", "manifold fatigue", "stress concentration at a cross hole", "crossed drillings", "交叉孔", "相贯孔", "集成块疲劳", "交叉孔应力集中", "阀块强度", "脉冲疲劳",),
        related=("mechanical/F-4503", "mechanical/F-3102",),
    ),
    PlannedCalculation(
        id="mechanical/F-6120",
        name="Accumulator heat loss and storage efficiency with a thermal time constant",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressure, gas temperature and lost energy of an accumulator that is charged, holds, gives its oil back and rests, for one cycle or a settled repeated one, with the heat flow to the wall described by a time constant."
        ),
        methods=("Ideal gas with a thermal time constant",),
        keywords=("accumulator efficiency", "accumulator heat loss", "thermal time constant", "energy recovery accumulator", "hydraulic hybrid storage", "gas temperature accumulator", "蓄能器热损失", "蓄能器效率", "热时间常数", "能量回收蓄能器", "蓄能器保压压力下降",),
        related=("mechanical/F-6103", "mechanical/F-6003", "mechanical/F-6002", "mechanical/F-6001",),
    ),
    PlannedCalculation(
        id="mechanical/F-8310",
        name="Servo valve and cylinder area for a sinusoidal motion: load locus and supply pressure",
        tier="cloud",
        availability="hosted",
        summary=(
            "Rated flow a servo valve needs so that its curve encloses the whole load locus of a mass, spring and damper moved back and forth, the cylinder area that needs the smallest valve, and the point of the cycle that decides."
        ),
        methods=("Load locus of a sinusoidal motion against the valve parabola",),
        keywords=("load locus", "servo valve selection", "sinusoidal motion", "power matching", "valve and load matching", "shaker test cylinder", "负载轨迹", "负载匹配", "伺服阀选型", "正弦运动", "功率匹配", "动力机构匹配",),
        related=("mechanical/F-4403", "mechanical/F-4402", "mechanical/F-4407", "mechanical/F-8301",),
    ),
    PlannedCalculation(
        id="mechanical/F-8311",
        name="Pump-controlled cylinder or motor: dynamics and gain of the position loop",
        tier="cloud",
        availability="hosted",
        summary=(
            "Natural frequency, damping ratio, speed loss under load and highest stable position gain of a cylinder or motor in a closed circuit with a variable pump."
        ),
        methods=("One-sided oil spring with leakage, Routh criterion",),
        keywords=("pump-controlled drive", "displacement control", "hydrostatic transmission dynamics", "closed circuit variable pump", "position loop gain", "electro-hydrostatic actuator", "泵控马达", "泵控缸", "泵控系统", "容积控制", "闭式回路动态", "电静液作动器",),
        related=("mechanical/F-8303", "mechanical/F-8302", "mechanical/F-8308", "mechanical/F-8314",),
    ),
    PlannedCalculation(
        id="mechanical/F-8312",
        name="Force control of a hydraulic cylinder: gain limit, error and bandwidth",
        tier="cloud",
        availability="hosted",
        summary=(
            "Highest stable gain, steady error and bandwidth of a force loop with a servo valve, for a cylinder that pushes a mass against a spring, with a proportional or an integral controller."
        ),
        methods=("Linear force loop with valve, oil volume and load",),
        keywords=("force control", "force loop", "pressure control loop", "test rig force servo", "load simulator", "force servo gain", "力控制", "力伺服", "加载系统", "力闭环", "压力闭环", "材料试验机",),
        related=("mechanical/F-8306", "mechanical/F-8308", "mechanical/F-4402",),
    ),
    PlannedCalculation(
        id="mechanical/F-8313",
        name="Servo cylinder: position step followed in time",
        tier="cloud",
        availability="hosted",
        summary=(
            "Follows a valve-controlled cylinder in its position loop through a step: settling time, overshoot, speed, and the pressure peaks and lows in both chambers."
        ),
        methods=("Runge-Kutta integration of valve, chambers and piston",),
        keywords=("valve-controlled cylinder simulation", "servo cylinder step response", "overshoot", "nonlinear hydraulic simulation", "阀控缸仿真", "阶跃响应", "定位时间", "超调", "液压伺服缸", "液压轴仿真",),
        related=("mechanical/F-8306", "mechanical/F-4405", "mechanical/F-8301", "mechanical/F-8307",),
    ),
    PlannedCalculation(
        id="mechanical/F-8314",
        name="Pressure waves in a long hydraulic line: frequency response and resonance",
        tier="cloud",
        availability="hosted",
        summary=(
            "Response of a line to a pressure or flow that swings at a given frequency, from the wave equation with laminar friction that depends on the frequency, for a closed end, an orifice-like resistance or a volume."
        ),
        methods=("Wave equations with frequency-dependent friction",),
        keywords=("transmission line dynamics", "distributed parameter line", "line resonance", "pressure pulsation in a hydraulic line", "sensing line response", "pipe impedance", "管路动态特性", "分布参数管路", "长管路", "管路谐振", "压力脉动传递", "测压管路频响", "长油管压力脉动", "油管末端放大",),
        related=("mechanical/F-8311", "mechanical/F-1413", "mechanical/F-8201", "mechanical/F-6108",),
    ),
    PlannedCalculation(
        id="mechanical/F-9118",
        name="Pneumatic cylinder stroke time by simulation of filling and emptying",
        tier="cloud",
        availability="hosted",
        summary=(
            "Follows the stroke of an air cylinder in time: one chamber fills through its valve, the other empties, and the piston moves with its load and friction. Gives stroke time, start delay, speeds, end pressures and impact energy."
        ),
        methods=("Mass and energy balance of both chambers, ISO 6358 flow",),
        keywords=("pneumatic cylinder stroke time", "cylinder simulation", "filling and emptying", "impact speed air cylinder", "piston speed simulation", "气缸行程时间", "气缸仿真", "充排气模型", "气缸动作时间", "气缸末端速度", "气缸动态",),
        related=("mechanical/F-9213", "mechanical/F-9215", "mechanical/F-9206", "mechanical/F-9205", "mechanical/F-9104",),
    ),
    PlannedCalculation(
        id='mechanical/G-9411',
        name='Cylindrical shell buckling under combined loads (NASA SP-8007)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Elastic buckling of an unstiffened circular steel cylinder, such as a chimney, mast or silo wall, under axial compression, bending, external or internal pressure and torsion, with the lower-bound correlation factors and the linear interaction of NASA SP-8007.'
        ),
        methods=('NASA SP-8007 (1968) sections 4.2.1 to 4.2.5, equations 1 to 35',),
        keywords=('cylindrical shell buckling', 'shell buckling interaction axial bending pressure torsion', 'NASA SP-8007 knockdown factor', 'steel chimney shell local buckling', '圆柱壳屈曲', '圆柱钢壳稳定', '轴压环压剪切组合屈曲', '薄壁圆筒局部稳定'),
        related=('mechanical/V-3305', 'mechanical/G-9401', 'mechanical/G-9406'),
    ),
    PlannedCalculation(
        id='mechanical/G-8601',
        name='Corrosion class and coating thickness of building steel (JGJ/T 251)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Atmospheric corrosion class of steel in buildings from the type of air and its humidity by the Chinese specification JGJ/T 251-2011, with the corrosion rate, the protection efficiency of a coating and the least thickness of paint or sprayed metal for the planned coating life.'
        ),
        methods=('JGJ/T 251-2011 tables 3.1.2, 3.1.5, 3.3.5 and 3.4.3',),
        keywords=('atmospheric corrosion class steel', 'coating thickness for steel structure', 'zinc aluminium thermal spray thickness', 'JGJ/T 251 corrosion protection', '钢结构防腐 涂层厚度', '大气腐蚀性等级', '金属热喷涂 最小厚度', '建筑钢结构防腐蚀技术规程 JGJ/T 251'),
        related=('mechanical/G-8602',),
    ),
    PlannedCalculation(
        id='mechanical/G-1104',
        name='Design strength of structural steel by grade and thickness (GB 50017)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Design strength in tension, compression, bending, shear and end bearing of Chinese structural steel Q235, Q345, Q390, Q420, Q460 and Q345GJ by plate thickness, with the yield and tensile strength and the grade factor, from GB 50017-2017 tables 4.4.1 and 4.4.2.'
        ),
        methods=('GB 50017-2017 tables 4.4.1 and 4.4.2',),
        keywords=('Q235 design strength', 'Q345 design strength thickness', 'Q355 Q390 Q420 Q460 strength', 'Chinese steel strength table', 'GB 50017 table 4.4.1', '钢材强度设计值', 'Q345 强度设计值 厚度', 'Q355 抗拉抗压抗弯强度设计值', 'Q345GJ 强度', '钢号修正系数'),
        related=('mechanical/G-1105', 'mechanical/G-1109', 'mechanical/G-1102'),
    ),
    PlannedCalculation(
        id='mechanical/G-1105',
        name='Design strength of seamless structural tubes and steel castings (GB 50017)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Design strength in tension, compression, bending, shear and end bearing of Chinese seamless structural tubes Q235 to Q460 by wall thickness, and of steel castings such as ZG270-500 and ZG340-550H, from GB 50017-2017 tables 4.4.3 and 4.4.4.'
        ),
        methods=('GB 50017-2017 tables 4.4.3 and 4.4.4',),
        keywords=('seamless structural tube design strength', 'steel casting design strength', 'ZG270-500 strength', 'ZG340-550H', 'GB 50017 table 4.4.3', '结构用无缝钢管 强度设计值', '铸钢件 强度设计值', '铸钢节点 强度'),
        related=('mechanical/G-1104', 'mechanical/G-1109'),
    ),
    PlannedCalculation(
        id='mechanical/G-9605',
        name='Least inside bend radius of cold-formed steel (Hong Kong steel code)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Least inside radius for cold bending structural steel S275JRC, S355J0C and the MC and NC grades by thickness, from the sheet pile rules of the Hong Kong steel code 2011, with the strain in the outer fibre of the bend.'
        ),
        methods=('Hong Kong steel code 2011 tables 11.6 and 11.7',),
        keywords=('minimum bend radius steel plate', 'cold bending inside radius S355', 'press brake bend radius structural steel', 'S355MC minimum bend radius', 'cold-formed sheet pile radius', '折弯最小内半径', '钢板冷弯 最小弯曲半径', 'S355 折弯半径'),
        related=('mechanical/G-7203',),
    ),
    PlannedCalculation(
        id='mechanical/G-9602',
        name='Shop tolerances of portal frame columns and beams (JG/T 144)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Allowed deviations of length, twist, sweep, end plate and bolt hole distance for the columns and rafters of light portal frame buildings, from the Chinese product standard JG/T 144-2016, with a check of a measured length.'
        ),
        methods=('JG/T 144-2016 tables 7, 11 and 12',),
        keywords=('steel fabrication tolerance column length', 'beam sweep tolerance', 'bolt hole spacing tolerance', 'end plate tilt tolerance', 'portal frame shop tolerance', '钢柱 外形尺寸 允许偏差', '焊接实腹梁 允许偏差', '螺栓孔距 允许偏差', '侧弯矢高 允许偏差'),
        related=('mechanical/G-9603',),
    ),
    PlannedCalculation(
        id='mechanical/G-9603',
        name='Flange tilt, web offset and web flatness limits of welded H-sections (JG/T 144)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Allowed flange tilt, web offset, web flatness and size deviation of a welded H-section for light portal frames, at connections and elsewhere, from the Chinese product standard JG/T 144-2016, with a check of measured values.'
        ),
        methods=('JG/T 144-2016 tables 11 and 12',),
        keywords=('welded H-section tolerance', 'flange tilt tolerance', 'web eccentricity tolerance built-up section', 'web flatness tolerance', 'flange out of square', '焊接 H 型钢 翼缘倾斜 允许偏差', '腹板偏心 允许偏差', '腹板平面度', '翼缘板垂直度'),
        related=('mechanical/G-9602',),
    ),
    PlannedCalculation(
        id='mechanical/G-8304',
        name='Fatigue moment range and cycles of a road bridge girder (EN 1991-2 Fatigue Load Model 3)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Moment and stress range of a simply supported road bridge girder as the four-axle vehicle of Fatigue Load Model 3 crosses, by EN 1991-2, with the number of vehicles over the design life, the cycles of each passage and the equivalent range at 2 million cycles.'
        ),
        methods=('EN 1991-2:2003 4.6.1, 4.6.4 and table 4.5; rainflow counting',),
        keywords=('fatigue load model 3', 'FLM3 EN 1991-2', 'bridge fatigue vehicle moment range', 'number of heavy vehicles per year fatigue', 'fatigue cycles estimate bridge girder', '疲劳荷载模型 3', '公路桥 疲劳车辆 应力幅', '循环次数估算 重车', '桥梁疲劳 EN 1991-2'),
        related=('mechanical/G-8302', 'mechanical/G-8212', 'mechanical/G-8305'),
    ),
    PlannedCalculation(
        id='mechanical/G-7204',
        name='Cold-formed steel section properties (GB/T 50018 square tubes, lipped channels and Z sections)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Area, mass, second moments of area, section moduli, radii of gyration, shear centre, torsion and warping constants of 74 cold-formed square tubes, lipped channels and Z sections from appendix D of GB/T 50018-2025.'
        ),
        methods=('GB/T 50018-2025 appendix D, tables D.1.1, D.1.4, D.1.5 and D.1.6',),
        keywords=('GB 50018 section properties', 'Chinese cold-formed C section table', 'lipped channel C160x60x20x2.5', 'Z purlin section properties China', 'cold-formed square tube properties GB', '冷弯薄壁型钢 截面特性表', 'C 型钢 截面特性', 'Z 型钢 檩条 截面特性', '斜卷边 Z 形钢', '方管 惯性矩 截面模量'),
        related=('mechanical/G-7201', 'mechanical/G-7108', 'mechanical/G-7203'),
    ),
    PlannedCalculation(
        id='mechanical/G-9206',
        name='Steel platform: first sizes of beams, girders, columns and bracing (AISC 360-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Picks the lightest sections from your own list for the beams, girders and columns of a regular steel platform or mezzanine, by strength and deflection to AISC 360-22, and gives the brace force with the area the brace needs and the steel mass per area.'
        ),
        methods=('AISC 360-22 D2, E3, F2, G2.1; ASCE 7-02 2.3 and 2.4',),
        keywords=('steel platform design', 'mezzanine framing preliminary sizing', 'platform beam girder column selection', 'lightest section platform beams', 'equipment platform bracing force', '钢平台 初选截面', '平台梁柱 柱间支撑', '操作平台 钢结构估算', '钢平台 用钢量', '夹层平台 次梁 主梁'),
        related=('mechanical/G-3001', 'mechanical/G-2101', 'mechanical/G-9201', 'mechanical/G-8002'),
    ),
    PlannedCalculation(
        id='mechanical/G-9604',
        name='Rolling tolerances of hot-rolled beams, channels and angles (IS 1852)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Allowed deviations of depth, flange or leg width, flange squareness, web position, camber, sweep and mass of hot-rolled beams, channels and angles, from the Indian Standard IS 1852:1985, with a check of measured values.'
        ),
        methods=('IS 1852:1985 4.1 to 4.3',),
        keywords=('hot rolled section tolerances', 'rolling tolerance beam depth flange width', 'IS 1852 tolerance', 'camber and sweep tolerance rolled beam', 'flange out of square tolerance', 'mass tolerance rolled steel sections', '热轧型钢 尺寸偏差', '工字钢 截面高度 允许偏差', '翼缘斜度 弯曲度 偏差', '角钢 边宽 允许偏差'),
        related=('mechanical/G-9602', 'mechanical/G-9603', 'mechanical/G-4606'),
    ),
    PlannedCalculation(
        id='mechanical/G-1106',
        name='High strength steel S500 to S700 (EN 1993-1-12)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Nominal strength of steel grades S500 to S700 by thickness, tension resistance with the net section rule of EN 1993-1-12, and fillet weld strength with matched or undermatched filler metal.'
        ),
        methods=('EN 1993-1-12:2007 tables 1 and 2, 6.2.3, 4.5.3.2',),
        keywords=('S690 yield strength', 'S700MC strength', 'high strength steel Eurocode', 'EN 1993-1-12', 'S690QL tension member net section', 'undermatched weld filler S690', '高强钢 S690 屈服强度', 'S700MC 强度', '高强钢 抗拉 低匹配焊缝'),
        related=('mechanical/G-1102', 'mechanical/G-1110', 'mechanical/G-2002'),
    ),
    PlannedCalculation(
        id='mechanical/G-8415',
        name='Composite beam in fire (EN 1994-1-2)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Sagging moment and shear resistance of a simply supported composite beam after 30 to 240 minutes of standard fire, with the temperatures of flanges and web, the hot layers of the slab and the shear studs, by EN 1994-1-2. For bare, sprayed or boxed steel beams under a solid slab or a slab on profiled sheeting.'
        ),
        methods=('EN 1994-1-2:2005 4.3.4.2, Annex D.4 and E.1',),
        keywords=('composite beam fire resistance', 'EN 1994-1-2 moment resistance', 'Eurocode 4 fire design beam', 'shear stud resistance in fire', 'unprotected composite beam R30', 'concrete slab temperature in fire', '组合梁 抗火', '组合梁 耐火极限 欧标', '栓钉 高温 承载力'),
        related=('mechanical/G-8403', 'mechanical/G-8404', 'mechanical/G-8405', 'mechanical/G-8408'),
    ),
    PlannedCalculation(
        id='mechanical/G-9007',
        name='Open web steel joist selection, KCS series (SJI 1994)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Lightest KCS open web steel joist for uniform, partial and point loads on a simple span, with moment, shear, deflection and rows of bridging by the SJI table of 1994.'
        ),
        methods=('SJI standard specifications and load tables 1994, KCS joists',),
        keywords=('open web steel joist', 'bar joist', 'KCS joist', 'K-series joist', 'SJI', 'steel joist selection', 'joist load table', 'bridging rows', 'roof joist', '空腹钢格栅梁', '钢搁栅 选型'),
        related=('mechanical/G-9206', 'mechanical/G-8001', 'mechanical/G-9003'),
    ),
    PlannedCalculation(
        id="mechanical/S-2003",
        name="Complete size of a vertical gas-liquid separator",
        tier="cloud",
        availability="hosted",
        summary=(
            "Diameter, height, levels and inlet nozzle of an upright separator from the flows, the pressure and the liquid times. The diameter follows from the gas and grows in steps until the vessel is not too slender."
        ),
        methods=("Souders-Brown velocity, level and height rules, steps of the diameter",),
        keywords=("vertical separator sizing", "two-phase separator design", "complete separator sizing", "Svrcek Monnery vertical separator", "knock-out drum sizing", "separator diameter and height", "立式气液分离器设计", "立式分离器定径", "两相分离器尺寸", "分离器直径和高度", "分液罐设计",),
        related=("mechanical/S-2001", "mechanical/S-1005", "mechanical/S-2101", "mechanical/S-1201",),
    ),
    PlannedCalculation(
        id="mechanical/S-2103",
        name="Complete size of a horizontal gas-liquid separator",
        tier="cloud",
        availability="hosted",
        summary=(
            "Diameter, length and levels of a lying separator from the flows, the pressure and the liquid times. The liquid level is placed so that the time of the liquid and the fall of the droplets in the gas need the shortest drum, and the smallest drum that is not too slender is taken."
        ),
        methods=("Settling in the gas space against liquid time, best level",),
        keywords=("horizontal separator sizing", "horizontal two-phase separator design", "horizontal drum sizing", "Svrcek Monnery horizontal separator", "separator diameter and length", "reflux drum sizing", "卧式气液分离器设计", "卧式分离器定径", "卧式两相分离器尺寸", "分离器直径和长度", "回流罐尺寸",),
        related=("mechanical/S-2101", "mechanical/S-2102", "mechanical/S-1005", "mechanical/S-1003",),
    ),
    PlannedCalculation(
        id="mechanical/S-2307",
        name="Slug catcher: slug volume and storage bottles",
        tier="cloud",
        availability="hosted",
        summary=(
            "Length and volume of the largest slug from a two-phase pipeline, the volume that a finger-type slug catcher has to store while its outlet runs, and the number and length of its bottles."
        ),
        methods=("Brill slug length and volume balance",),
        keywords=("slug catcher sizing", "finger-type slug catcher", "slug length", "slug volume", "Brill slug length", "multiple pipe slug catcher", "pipeline liquid slug", "段塞流捕集器", "指状段塞流捕集器", "段塞长度", "段塞体积", "液塞捕集器",),
        related=("mechanical/S-2101", "mechanical/P-331", "mechanical/S-1003",),
    ),
    PlannedCalculation(
        id="mechanical/S-3101",
        name="Horizontal three-phase separator with a weir",
        tier="cloud",
        availability="hosted",
        summary=(
            "Diameter, length, weir height and interface level of a lying gas, oil and water separator with one weir: the water leaves in front of the weir, the oil flows over it. The levels are placed so that times and droplets need the shortest drum."
        ),
        methods=("Settling and residence times in both layers, best levels",),
        keywords=("three-phase separator", "horizontal three-phase separator", "three-phase separator with weir", "overflow weir separator", "production separator sizing", "free water separator", "卧式三相分离器", "溢流堰三相分离器", "三相分离器定径", "油水界面高度", "堰板高度", "油气水分离",),
        related=("mechanical/S-3001", "mechanical/S-3002", "mechanical/S-3004", "mechanical/S-2101",),
    ),
    PlannedCalculation(
        id="mechanical/S-3102",
        name="Horizontal separator with a water boot",
        tier="cloud",
        availability="hosted",
        summary=(
            "Diameter, length and levels of a lying separator for gas, oil and little water, with diameter and water height of the boot below it. Water droplets must fall to the bottom of the drum, and in the boot the water must sink slower than the oil droplets rise."
        ),
        methods=("Settling of water droplets, sinking velocity in the boot",),
        keywords=("three-phase separator", "water boot sizing", "separator with boot", "reflux drum with boot", "overhead drum water boot", "horizontal three-phase separator", "boot diameter", "集液包尺寸", "分水包", "带水包回流罐", "卧式三相分离器", "集液包直径", "油气水分离",),
        related=("mechanical/S-3001", "mechanical/S-3002", "mechanical/S-2101", "mechanical/S-2102",),
    ),
    PlannedCalculation(
        id="mechanical/S-3103",
        name="Three-phase separator with oil bucket and water weir",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size of a lying gas, oil and water separator in which two weirs set the interface without an interface controller: oil flows into a bucket, water passes below it and over its own weir. With the heights of both weirs and how far the interface moves for an error in them."
        ),
        methods=("Settling times and balance of the liquid columns",),
        keywords=("three-phase separator", "bucket and weir separator", "oil bucket water weir", "interface without level control", "weir height difference", "horizontal three-phase separator", "桶堰式三相分离器", "油槽水堰", "油堰水堰高度差", "卧式三相分离器", "三相分离器定径", "油气水分离",),
        related=("mechanical/S-3001", "mechanical/S-3002", "mechanical/S-3004", "mechanical/S-2101",),
    ),
    PlannedCalculation(
        id="mechanical/S-3104",
        name="Vertical three-phase separator",
        tier="cloud",
        availability="hosted",
        summary=(
            "Diameter, height and levels of an upright gas, oil and water separator. The cross-section is set by the gas, by the oil droplets that rise against the water or by the water droplets that fall against the oil; the times of the liquids set the layers."
        ),
        methods=("Gas velocity and droplet velocities against the cross-section",),
        keywords=("three-phase separator", "vertical three-phase separator", "vertical oil water gas separator", "upright three-phase separator sizing", "three-phase separator diameter", "立式三相分离器", "立式油气水分离器", "三相分离器定径", "油水界面高度", "三相分离器高度", "油气水分离",),
        related=("mechanical/S-3001", "mechanical/S-3002", "mechanical/S-2001", "mechanical/S-1005",),
    ),
    PlannedCalculation(
        id="mechanical/S-4009",
        name="Operating range of a sieve tray (performance diagram)",
        tier="cloud",
        availability="hosted",
        summary=(
            "How far vapour and liquid can rise and fall together on a sieve tray before it floods, backs up in the downcomer, carries bubbles down or weeps. With the limit that comes first and the turndown ratio."
        ),
        methods=("Flooding, downcomer and weeping limits along constant liquid-to-vapour ratio",),
        keywords=("tray performance diagram", "operating range of a tray", "sieve tray turndown", "tray operating window", "turndown ratio", "distillation tray hydraulics", "负荷性能图", "塔板操作弹性", "筛板塔操作范围", "塔板负荷性能图", "漏液线液泛线",),
        related=("mechanical/S-4001", "mechanical/S-4003", "mechanical/S-4004", "mechanical/S-4005",),
    ),
    PlannedCalculation(
        id='mechanical/G-1101',
        name='American structural steel strengths: A36, A992, A572, A500 and others',
        tier="cloud",
        availability="hosted",
        summary=(
            'Least yield and tensile strength of 59 ASTM and API structural steels by table 3.1 of AWS D1.1:2000, with the steel group, the matching weld metal and the tension strength of a member.'
        ),
        methods=('AWS D1.1:2000 table 3.1; AISC 360-22 D2',),
        keywords=('ASTM A36 yield strength', 'ASTM A992 Fy Fu', 'A572 grade 50 yield strength', 'A500 grade B strength', 'structural steel Fy Fu table', 'matching filler metal group', '美标 钢材强度', 'A36 A992 屈服强度', 'A572 抗拉强度'),
        related=('mechanical/G-1102', 'mechanical/G-1104', 'mechanical/G-1106', 'mechanical/G-1111'),
    ),
    PlannedCalculation(
        id='mechanical/G-6102',
        name='Bolted flange plate moment connection to a column (AISC 360-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a moment connection with flange plates bolted to the beam and welded to the column by AISC 360-22, LRFD or ASD: bolts, plates, block shear, beam holes, weld, column stiffeners and panel zone.'
        ),
        methods=('AISC 360-22 J2, J3, J4, J10 and F13.1',),
        keywords=('flange plate moment connection', 'bolted flange plate connection AISC', 'BFP moment connection', 'beam to column flange plate', 'block shear flange plate', 'moment connection bolts beam flange', '美标 翼缘板 抗弯连接', '栓接 翼缘盖板 梁柱刚接', '翼缘板 块状撕裂'),
        related=('mechanical/G-6103', 'mechanical/G-6101', 'mechanical/G-3012', 'mechanical/G-6001', 'mechanical/G-6006'),
    ),
    PlannedCalculation(
        id='mechanical/G-6103',
        name='Welded flange moment connection to a column (AISC 360-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a moment connection with beam flanges welded to the column flange by AISC 360-22, LRFD or ASD: flange force, flange and web welds, column flange and web, stiffeners and panel zone.'
        ),
        methods=('AISC 360-22 J2, J4 and J10',),
        keywords=('directly welded flange moment connection', 'welded beam to column moment connection AISC', 'continuity plates', 'column stiffener moment connection', 'panel zone doubler plate', 'CJP flange weld', '美标 梁柱刚接', '翼缘 焊接 抗弯连接', '节点域 加劲肋'),
        related=('mechanical/G-6102', 'mechanical/G-6101', 'mechanical/G-6001', 'mechanical/G-6006', 'mechanical/G-6009'),
    ),
    PlannedCalculation(
        id='mechanical/G-8107',
        name='Floor vibration under sensitive equipment (GB 50868)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Checks a floor under microscopes, lithography, metrology or nano equipment against the root mean square limits of GB 50868-2013, from measured one-third octave velocities or from people walking.'
        ),
        methods=('GB 50868-2013',),
        keywords=('vibration sensitive equipment floor', 'vibration criterion curve', 'electron microscope floor vibration', 'laboratory floor vibration', 'cleanroom floor vibration', 'one-third octave velocity limit', '精密设备 容许振动', '电子显微镜 楼盖振动', '微振动 楼板'),
        related=('mechanical/G-8101', 'mechanical/G-8102', 'mechanical/G-8106'),
    ),
    PlannedCalculation(
        id='mechanical/G-1301',
        name='American wide flange shapes W and HP: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 287 W shapes from W4X13 to W44X408 and nine HP shapes, calculated from the metric nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape; AISC 360-22 G2.1',),
        keywords=('W shape properties', 'wide flange beam dimensions', 'W12X26 section properties', 'AISC W shapes table', 'HP bearing pile dimensions', '美标 H 型钢', 'W 型钢 截面特性', 'W12x26 惯性矩', '宽翼缘 型钢表'),
        related=('mechanical/G-1201', 'mechanical/G-1308', 'mechanical/G-1312', 'mechanical/G-3001'),
    ),
    PlannedCalculation(
        id='mechanical/G-1307',
        name='European I beams IPE and IPN: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of IPE 80 to IPE 600 and IPN 80 to IPN 600, calculated from the nominal dimensions with the fillets and the sloped flanges of IPN.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('IPE dimensions', 'IPE 300 section properties', 'IPN beam table', 'INP profile', 'European I beam', '欧标 工字钢 IPE', 'IPE 型钢 截面特性', 'IPE300 惯性矩', 'IPN 尺寸'),
        related=('mechanical/G-1201', 'mechanical/G-1308', 'mechanical/G-1309', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1308',
        name='European wide flange sections HEA, HEB, HEM and HD: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of HEA, HEB and HEM 100 to 1000 and of 38 HD columns, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('HEA dimensions', 'HEB 200 section properties', 'HEM column table', 'HD column section', 'wide flange column H section', '欧标 H 型钢 HEA HEB', 'HEB 截面特性', 'HEB300 惯性矩', 'HEM HD 柱 型钢表'),
        related=('mechanical/G-1201', 'mechanical/G-1307', 'mechanical/G-1301', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1309',
        name='European channels UPE and UPN: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions, centroid and section properties of UPE 80 to UPE 400 with parallel flanges and UPN 50 to UPN 400 with sloped flanges.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('UPN dimensions', 'UPE 200 section properties', 'European channel table', 'UNP profile', 'C channel steel dimensions', '欧标 槽钢 UPN UPE', 'UPN 截面特性', '槽钢 尺寸表'),
        related=('mechanical/G-1204', 'mechanical/G-1212', 'mechanical/G-1307', 'mechanical/G-1312'),
    ),
    PlannedCalculation(
        id='mechanical/G-1310',
        name='European equal and unequal angles: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions, centroid, principal axes and section properties of 125 hot-rolled angles from L20x20x3 to L250x250x35, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape',),
        keywords=('angle section properties', 'L100x100x10 dimensions', 'equal angle table', 'unequal angle L150x100x12', 'minor principal axis radius of gyration angle', 'EN 10056', '欧标 角钢', '等边角钢 截面特性', '不等边角钢 尺寸表'),
        related=('mechanical/G-1204', 'mechanical/G-1205', 'mechanical/G-1214', 'mechanical/G-1309'),
    ),
    PlannedCalculation(
        id='mechanical/G-1312',
        name='British sections UB, UC and PFC: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 110 universal beams, 62 universal columns and 12 parallel flange channels, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('universal beam dimensions', 'UB 457x191x67 section properties', 'universal column table', 'UC 203x203x46', 'PFC channel dimensions', '英标 型钢 UB UC', 'UB 截面特性', 'UC PFC 尺寸表'),
        related=('mechanical/G-1201', 'mechanical/G-1204', 'mechanical/G-1308', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1318',
        name='Lightest rolled I or H section for a required section modulus or inertia',
        tier="cloud",
        availability="hosted",
        summary=(
            'Finds the lightest W, HP, IPE, HE, HD, UB or UC shape with at least the required plastic or elastic modulus, second moment, area or radius of gyration, within a limit on depth and width.'
        ),
        methods=('search over nominal shape tables',),
        keywords=('lightest beam selection', 'select steel section by section modulus', 'beam size for required inertia', 'most economical W shape', 'steel beam selection table', '选型钢 最轻', '按截面模量选梁', '型钢 选型 惯性矩'),
        related=('mechanical/G-1301', 'mechanical/G-1307', 'mechanical/G-1308', 'mechanical/G-1312', 'mechanical/G-1319'),
    ),
    PlannedCalculation(
        id='mechanical/G-1319',
        name='Equivalent steel section of another standard: W, IPE, HEA, HEB, UB and UC',
        tier="cloud",
        availability="hosted",
        summary=(
            'Finds the nearest shape of another series for a rolled I or H shape, for example a European section for a W shape, and gives the ratios of area, second moments, plastic modulus and shear area.'
        ),
        methods=('search over nominal shape tables',),
        keywords=('equivalent steel section', 'W shape to HEB equivalent', 'convert UB to IPE', 'substitute steel profile', 'metric equivalent of W beam', '型钢 替换', '等效 型钢 代换', '买不到 用哪个 型钢 代替', '美标 欧标 H 型钢 对照'),
        related=('mechanical/G-1318', 'mechanical/G-1301', 'mechanical/G-1307', 'mechanical/G-1308', 'mechanical/G-1312'),
    ),
    PlannedCalculation(
        id='mechanical/G-2107',
        name='Lightest W-shape column for an axial force and effective length (AISC 360)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Finds the lightest W or HP shape whose available compressive strength by AISC 360-22 is at least the required axial force at the given effective lengths. It also gives the strength of one named shape.'
        ),
        methods=('AISC 360-22 E3, E4, E7',),
        keywords=('lightest W shape column selection', 'select steel column by axial load', 'available strength in axial compression W shape', 'column load table AISC', 'KL effective length column', '美标 选柱 最轻 W 型钢', '按轴力选钢柱', '受压承载力表 W 型钢', '计算长度 选型'),
        related=('mechanical/G-2101', 'mechanical/G-2105', 'mechanical/G-3015', 'mechanical/G-4005', 'mechanical/G-1301'),
    ),
    PlannedCalculation(
        id='mechanical/G-3015',
        name='Lightest W-shape beam for a moment and unbraced length (AISC 360)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Finds the lightest W or HP shape whose available flexural strength by AISC 360-22, with its unbraced length, is at least the required moment. Shear, inertia and depth can be limited too. It also checks one named shape.'
        ),
        methods=('AISC 360-22 F2 to F5, G2.1',),
        keywords=('lightest W shape beam selection', 'select W beam by required moment', 'beam design AISC unbraced length', 'Zx table beam selection', 'available flexural strength W shape', '美标 选梁 最轻 W 型钢', '按弯矩选钢梁', '按 Zx 选梁', '无支撑长度 受弯承载力'),
        related=('mechanical/G-3001', 'mechanical/G-3013', 'mechanical/G-1318', 'mechanical/G-2107'),
    ),
    PlannedCalculation(
        id='mechanical/G-1108',
        name='Comparable structural steel grades: Q355, S355, A572 Gr. 50, A992, SN490',
        tier="cloud",
        availability="hosted",
        summary=(
            'Finds the steel grades of the European, Chinese, American and Japanese standards whose yield strength is nearest to a given grade at the same thickness.'
        ),
        methods=('Least yield strengths of EN, GB, ASTM and JIS grades',),
        keywords=('equivalent steel grade', 'Q355 equivalent S355', 'A572 grade 50 equivalent', 'S275 equivalent ASTM', 'steel grade comparison chart', 'SN490 equivalent', '钢材牌号 对照', 'Q355 对应 国外 牌号', 'S355 相当于 国标', '各国钢材 近似牌号'),
        related=('mechanical/G-1101', 'mechanical/G-1102', 'mechanical/G-1104', 'mechanical/G-1106'),
    ),
    PlannedCalculation(
        id='mechanical/G-1316',
        name='Japanese H sections (JIS): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 63 Japanese H sections, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('JIS H beam dimensions', 'H400x200x8x13 section properties', 'JIS G 3192 H section table', 'H-300x300x10x15', 'Japanese wide flange shapes', '日标 H 型钢', '日本 H 型钢 截面特性', 'JIS H 型钢 尺寸表'),
        related=('mechanical/G-1201', 'mechanical/G-1204', 'mechanical/G-1312', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1317',
        name='Australian sections UB, UC and PFC: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 28 Australian universal beams, 13 universal columns and 10 parallel flange channels, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('Australian universal beam dimensions', '310UB40.4 section properties', 'Australian universal column table', '200UC46.2', 'AS/NZS 3679.1 sections', '澳标 型钢 UB UC', '澳大利亚 工字钢 截面特性', '澳标 槽钢 PFC'),
        related=('mechanical/G-1201', 'mechanical/G-1204', 'mechanical/G-1312', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-7406',
        name='Continuous strength method (CSM): cross-section strength with strain hardening',
        tier="cloud",
        availability="hosted",
        summary=(
            'Compression and bending strength of I-sections and square or rectangular hollow sections from the strain that local buckling allows, with strain hardening. For carbon steel, stainless steel and aluminium.'
        ),
        methods=('Continuous strength method, Gardner and others',),
        keywords=('continuous strength method', 'CSM cross-section resistance', 'strain hardening bending resistance', 'deformation based design steel', 'stainless steel CSM moment', 'base curve local slenderness strain', '连续强度法', '应变硬化 截面承载力', '不锈钢 连续强度法 受弯'),
        related=('mechanical/G-7108', 'mechanical/G-7401'),
    ),
    PlannedCalculation(
        id='mechanical/G-1302',
        name='American S shapes (standard I-beams): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 28 American S shapes with sloped flanges, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape',),
        keywords=('S shape dimensions', 'S12X31.8 section properties', 'American standard beam table', 'S beam tapered flange', 'monorail beam S shape properties', '美标 工字钢 S 型钢', 'S 型钢 截面特性', '美标 斜翼缘 工字钢'),
        related=('mechanical/G-1201', 'mechanical/G-1204', 'mechanical/G-1312', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1303',
        name='American C shapes (standard channels): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 29 American standard channels with sloped flanges, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape',),
        keywords=('C shape dimensions', 'C10X15.3 section properties', 'American standard channel table', 'C channel centroid', 'steel channel tapered flange', '美标 槽钢 C 型', '美标 槽钢 截面特性', '美标 槽钢 形心'),
        related=('mechanical/G-1201', 'mechanical/G-1204', 'mechanical/G-1312', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1304',
        name='American angles L and double angles 2L: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions, centroid and section properties of 131 American angles from L2X2 to L8X8, with the radii of gyration of a pair of angles back to back at a given gap.'
        ),
        methods=('section properties of two rectangular legs',),
        keywords=('American angle section properties', 'L6X4X1/2 dimensions', 'L4X4X1/4 radius of gyration rz', 'double angle 2L properties', '2L back to back gusset gap', 'steel angle table inch', '美标 角钢', '美标 双角钢 2L', '角钢 最小回转半径 rz'),
        related=('mechanical/G-1310', 'mechanical/G-1205', 'mechanical/G-2103', 'mechanical/G-2106'),
    ),
    PlannedCalculation(
        id='mechanical/G-1305',
        name='American WT tees cut from W shapes: dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 287 structural tees split from American W shapes, with the centroid, both moduli of the strong axis and the constants for flexural-torsional buckling.'
        ),
        methods=('section properties from the outline of the shape; AISC 360-22 E4',),
        keywords=('WT shape section properties', 'structural tee table', 'WT9X17.5', 'tee cut from W shape', 'split tee centroid', 'WT flexural constant H', '美标 T 型钢 WT', '剖分 T 型钢 截面特性', 'T 型钢 形心'),
        related=('mechanical/G-1301', 'mechanical/G-1201', 'mechanical/G-2103'),
    ),
    PlannedCalculation(
        id='mechanical/G-1313',
        name='Chinese hot-rolled H sections (HW, HM, HN, HT): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 115 Chinese hot-rolled H sections of the wide, middle, narrow and thin-wall series, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape; EN 1993-1-1 6.2.6(3)',),
        keywords=('Chinese H beam dimensions', 'HN400x200x8x13 section properties', 'GB/T 11263 H section table', 'HW300x300x10x15', 'HW HM HN HT series', '国标 热轧 H 型钢', 'H 型钢 HW HM HN 截面特性', 'H 型钢 规格表 理论重量'),
        related=('mechanical/G-1201', 'mechanical/G-1316', 'mechanical/G-1312', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1314',
        name='Chinese I-beams and channels (GB/T 706): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions and section properties of 45 Chinese I-beams from I10 to I63c and 41 channels from C5 to C40c, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape',),
        keywords=('Chinese I-beam dimensions', 'I20a section properties', 'GB/T 706 I-beam table', 'Chinese channel steel C20a', 'GB 706 channel dimensions', '国标 工字钢', '国标 槽钢 截面特性', '工字钢 槽钢 规格表'),
        related=('mechanical/G-1201', 'mechanical/G-1313', 'mechanical/G-1312', 'mechanical/G-1215'),
    ),
    PlannedCalculation(
        id='mechanical/G-1321',
        name='Chinese equal and unequal angles (GB/T 706): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dimensions, centroid, principal axes and section properties of 186 Chinese hot-rolled angles from L20x20x3 to L250x250x35, calculated from the nominal dimensions with the fillets.'
        ),
        methods=('section properties from the outline of the shape',),
        keywords=('Chinese angle steel dimensions', 'GB/T 706 angle table', 'L100x100x10 GB section properties', 'L125x80x10 unequal angle GB', '国标 角钢', '国标 等边角钢 截面特性', '国标 不等边角钢 规格表'),
        related=('mechanical/G-1310', 'mechanical/G-1204', 'mechanical/G-1214', 'mechanical/G-1314'),
    ),
    PlannedCalculation(
        id="mechanical/M-1001",
        name="Standard tolerance IT01 to IT18 of a nominal size (ISO 286-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tolerance in micrometres of any IT grade for sizes up to 3150 mm, or the coarsest grade that stays within an allowed tolerance, with the values of the standard table."
        ),
        methods=("ISO 286-1 table of standard tolerances",),
        keywords=("IT grade", "standard tolerance", "IT7 tolerance", "ISO 286 tolerance table", "tolerance grade", "international tolerance grade", "标准公差", "公差等级", "IT7 公差值", "标准公差数值表",),
        related=("mechanical/M-1002", "mechanical/M-1003", "mechanical/M-1007", "mechanical/M-1013",),
    ),
    PlannedCalculation(
        id="mechanical/M-1002",
        name="Limit deviations of a tolerance class for holes and shafts, such as H7 or g6 (ISO 286)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Upper and lower limit deviation, limits of size and tolerance of any class from a to zc and from A to ZC for sizes up to 3150 mm, and the margin of a measured size to the nearer limit."
        ),
        methods=("ISO 286-1 fundamental deviations and standard tolerances",),
        keywords=("H7 tolerance", "g6 shaft limits", "limit deviations", "fundamental deviation", "ISO 286 hole and shaft table", "tolerance class", "极限偏差", "基本偏差", "孔轴公差带", "H7 上下偏差", "k6 偏差",),
        related=("mechanical/M-1001", "mechanical/M-1003", "mechanical/M-1017", "mechanical/M-1014",),
    ),
    PlannedCalculation(
        id="mechanical/M-1007",
        name="General tolerances for lengths, edges and angles (ISO 2768-1, classes f, m, c, v)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted deviation of a dimension that has no tolerance on the drawing: lengths and diameters, chamfers and edge radii, and angles, with the resulting limits of size."
        ),
        methods=("ISO 2768-1 tables of general tolerances",),
        keywords=("ISO 2768-m", "general tolerance", "untoleranced dimensions", "ISO 2768 medium", "chamfer tolerance", "angle tolerance", "一般公差", "未注公差", "线性尺寸未注公差", "角度未注公差", "GB/T 1804",),
        related=("mechanical/M-1008", "mechanical/M-1001", "mechanical/M-1010",),
    ),
    PlannedCalculation(
        id="mechanical/M-1008",
        name="General geometrical tolerances: flatness, squareness, symmetry, run-out (ISO 2768-2, H, K, L)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Straightness, flatness, perpendicularity, symmetry, circular run-out, circularity and parallelism that apply when a drawing says, for example, ISO 2768-mK and the feature has no geometrical tolerance."
        ),
        methods=("ISO 2768-2 tables of general geometrical tolerances",),
        keywords=("ISO 2768-mK", "general geometrical tolerances", "flatness tolerance", "perpendicularity tolerance", "symmetry tolerance", "circular run-out", "未注几何公差", "未注形位公差", "平面度 未注公差", "垂直度 未注公差", "GB/T 1184",),
        related=("mechanical/M-1007", "mechanical/M-1016", "mechanical/M-1015",),
    ),
    PlannedCalculation(
        id="mechanical/M-1207",
        name="Relief groove (undercut) at a shoulder: types E, F, G and H (DIN 509)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Radius, depth and width of the relief groove for a shaft diameter, its size before grinding, and the countersink that the mating part needs."
        ),
        methods=("DIN 509 table of undercuts, types E, F, G and H",),
        keywords=("relief groove", "undercut DIN 509", "DIN 509 E F", "IS 3428", "grinding undercut", "shaft shoulder undercut dimensions", "thread relief shoulder groove", "砂轮越程槽", "退刀槽尺寸", "卸载槽", "轴肩退刀槽", "GB/T 6403.5",),
        related=("mechanical/M-1202", "mechanical/M-1201", "mechanical/M-3213", "mechanical/M-2019",),
    ),
    PlannedCalculation(
        id="mechanical/M-2019",
        name="Centre hole size for a shaft: types A, B and R (ISO 6411, DIN 332)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Centre hole for turning and grinding between centres, chosen by the diameter or mass of the workpiece: pilot, mouth, depth, length to part off, and the pressure under an axial force."
        ),
        methods=("ISO 6411 and DIN 332 tables of centre holes",),
        keywords=("centre hole dimensions", "center hole size", "ISO 6411", "DIN 332", "IS 2473", "center drill size for shaft", "60 degree centre hole", "中心孔尺寸", "中心钻规格", "A型中心孔", "B型中心孔", "GB/T 145",),
        related=("mechanical/M-2018", "mechanical/M-1018", "mechanical/M-1207",),
    ),
    PlannedCalculation(
        id="mechanical/M-2201",
        name="Parallel key and keyway dimensions for a shaft diameter (DIN 6885-1, ISO/R 773)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Key section, depth of the keyway in shaft and hub, width tolerances for three fits, corner radii, range of lengths and a preferred length for the hub, for shafts from over 6 mm to 500 mm."
        ),
        methods=("ISO R773 and R774 table of parallel keys",),
        keywords=("parallel key size", "keyway dimensions", "keyway depth", "DIN 6885", "key size for shaft diameter", "keyway tolerance", "P9 N9 JS9 keyway", "平键尺寸", "键槽尺寸", "键槽深度", "轴径 键宽 键高", "GB/T 1096", "GB/T 1095",),
        related=("mechanical/M-2205", "mechanical/M-2210", "mechanical/M-2208", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-2203",
        name="Woodruff key: size, keyway and tolerances for a shaft (ISO 3912, DIN 6888)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Woodruff key for a shaft diameter with the groove depths, tolerances and radii for the drawing, and the pressure and shear stress of the key under a torque."
        ),
        methods=("ISO 3912 table of Woodruff keys",),
        keywords=("Woodruff key size", "half moon key", "Woodruff keyway dimensions", "ISO 3912", "DIN 6888", "IS 2294", "semicircular key", "半圆键尺寸", "半圆键键槽", "半圆键选用", "GB/T 1098", "GB/T 1099.1",),
        related=("mechanical/M-2201", "mechanical/M-2205", "mechanical/M-1202", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-2304",
        name="Straight-sided spline: dimensions, tolerances and fit (ISO 14)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of teeth, major diameter, tooth width and all limit deviations of a straight-sided spline that is centred on the minor diameter, light and medium series, d from 11 to 112 mm."
        ),
        methods=("ISO 14 tables of straight-sided splines",),
        keywords=("straight sided spline dimensions", "parallel spline", "spline shaft size table", "ISO 14", "DIN ISO 14", "IS 2327", "6 spline shaft", "矩形花键尺寸", "矩形花键公差", "花键轴标准", "GB/T 1144",),
        related=("mechanical/M-2307", "mechanical/M-2305", "mechanical/M-2301", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-2305",
        name="Straight-sided serrations: dimensions and tolerances (IS 3654, DIN 5481)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of teeth, diameters, pitch, angle and tolerances of a serrated shaft and hub from 7 x 8 to 120 x 125 mm, and the flank pressure under a torque."
        ),
        methods=("IS 3654 and DIN 5481 tables of serrations",),
        keywords=("serrated shaft dimensions", "serration table", "DIN 5481", "IS 3654", "serration teeth number", "torsion bar serration", "三角花键尺寸", "细齿花键", "锯齿花键", "扭杆花键",),
        related=("mechanical/M-2304", "mechanical/M-2307", "mechanical/M-2301",),
    ),
    PlannedCalculation(
        id="mechanical/M-2501",
        name="Parallel and taper pins: dimensions and tolerances (ISO 2338, ISO 2339)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Limit deviations, end shape, standard length and length limits of parallel pins and of taper pins 1:50 from 0.6 to 50 mm, with the large end of the taper pin, the mass and the shear stress."
        ),
        methods=("ISO 2338 and ISO 2339 tables of pins",),
        keywords=("dowel pin size", "parallel pin dimensions", "taper pin dimensions", "ISO 2338", "ISO 2339", "DIN 7", "DIN 1", "taper pin 1:50", "圆柱销尺寸", "圆锥销尺寸", "定位销规格", "GB/T 119.1", "GB/T 117",),
        related=("mechanical/M-2503", "mechanical/M-2504", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-2505",
        name="Circlips for shafts and bores: groove, ring and axial load (DIN 471, DIN 472)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Groove diameter, width and tolerances, ring dimensions, room for fitting and axial load capacity of normal and heavy circlips for shafts of 3 to 300 mm and bores of 8 to 300 mm."
        ),
        methods=("DIN 471 and DIN 472 tables of retaining rings",),
        keywords=("circlip size", "retaining ring groove dimensions", "DIN 471", "DIN 472", "snap ring groove", "circlip load capacity", "external circlip", "internal circlip", "弹性挡圈尺寸", "轴用弹性挡圈", "孔用弹性挡圈", "卡簧槽尺寸", "GB/T 894", "GB/T 893", "轴用挡圈", "孔用挡圈", "挡圈沟槽",),
        related=("mechanical/M-2506", "mechanical/M-2507", "mechanical/M-2508", "mechanical/M-1202",),
    ),
    PlannedCalculation(
        id="mechanical/M-3002",
        name="Boundary dimensions of radial rolling bearings by dimension series (ISO 15)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Outside diameter, width and smallest chamfer of a radial rolling bearing from its bore, diameter series and width series, with the next bores of the series and the rules for sizes above the plan."
        ),
        methods=("ISO 15 general plan of boundary dimensions",),
        keywords=("bearing dimensions", "bearing size table", "bearing outside diameter", "bearing width", "dimension series", "diameter series", "width series", "ISO 15", "deep groove ball bearing dimensions", "cylindrical roller bearing dimensions", "GB/T 273.3", "轴承外形尺寸", "轴承尺寸表", "轴承外径 宽度", "直径系列", "宽度系列", "尺寸系列",),
        related=("mechanical/M-3009", "mechanical/M-3008", "mechanical/M-3003",),
    ),
    PlannedCalculation(
        id="mechanical/M-3008",
        name="Radial internal clearance of rolling bearings: C2, CN, C3, C4, C5 (ISO 5753)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least and largest radial clearance of deep groove ball, self-aligning ball and cylindrical roller bearings by bore and clearance group, before and after a loss from fit and heat."
        ),
        methods=("ISO 5753 tables of radial internal clearance",),
        keywords=("bearing internal clearance table", "C3 clearance", "C4 bearing clearance", "bearing clearance group", "ISO 5753", "IS 5935", "CN clearance", "radial internal clearance", "轴承游隙表", "C3 游隙", "径向游隙", "游隙组别", "GB/T 4604.1",),
        related=("mechanical/M-3212", "mechanical/M-3010", "mechanical/M-3011", "mechanical/M-1003",),
    ),
    PlannedCalculation(
        id="mechanical/M-3009",
        name="Rolling bearing tolerances by class: normal, 6, 5, 4, 2 (ISO 492, ISO 199)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Limits of bore, outside diameter and width, roundness and run-out of radial, tapered roller and thrust bearings for the tolerance classes normal (P0), 6 (P6), 6X, 5 (P5), 4 (P4) and 2 (P2)."
        ),
        methods=("ISO 492 and ISO 199 tables of bearing tolerances",),
        keywords=("bearing tolerance class", "bearing tolerances", "ISO 492", "ISO 199", "ABEC", "P6 P5 P4 bearing", "bearing bore tolerance", "bearing outside diameter tolerance", "bearing run-out", "tapered roller bearing tolerance", "thrust bearing tolerance", "GB/T 307.1", "轴承公差等级", "轴承精度等级", "轴承内径公差", "轴承外径公差", "轴承跳动",),
        related=("mechanical/M-3002", "mechanical/M-3008", "mechanical/M-3010", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-3213",
        name="Rolling bearing seat: largest fillet radius, chamfers and shoulder contact (ISO 582)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest fillet radius of shaft and housing at a rolling bearing, the largest chamfers of the ring, and the contact that is left on a shoulder of given height."
        ),
        methods=("ISO 582 table of chamfer limits",),
        keywords=("bearing fillet radius", "ISO 582", "IS 5934", "bearing chamfer dimension", "rs min bearing", "shaft shoulder for bearing", "ra max fillet", "abutment height", "轴承倒角尺寸", "轴肩圆角半径", "轴承安装圆角", "挡肩高度", "GB/T 274",),
        related=("mechanical/M-1207", "mechanical/M-1201", "mechanical/M-3212", "mechanical/M-1003",),
    ),
    PlannedCalculation(
        id="mechanical/M-4208",
        name="Dynamic factor K_v of cylindrical gears (ISO 6336 method B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Extra tooth load from vibration of a spur or helical pair: resonance speed of the pair, position of the running speed against it, and the factor from pitch and profile deviations, tip relief, mesh stiffness and masses."
        ),
        methods=("ISO 6336-1 method B with the resonance speed",),
        keywords=("dynamic factor", "K_v", "internal dynamic load", "gear resonance speed", "ISO 6336-1 method B", "动载系数", "齿轮动载荷", "齿轮临界转速", "动载系数Kv",),
        related=("mechanical/M-4211", "mechanical/M-4209", "mechanical/M-4305", "mechanical/M-4412",),
    ),
    PlannedCalculation(
        id="mechanical/M-4209",
        name="Face load factors K_Hβ and K_Fβ of cylindrical gears (ISO 6336 method C2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Uneven load over the face width from bending and twisting of the pinion shaft and from helix deviations, with the effect of crowning, helix correction, end relief and running in, for contact and for tooth root stress."
        ),
        methods=("ISO 6336-1 method C2 for the mesh misalignment",),
        keywords=("face load factor", "K_Hbeta", "K_Fbeta", "load distribution along the face width", "crowning", "helix deviation", "齿向载荷分布系数", "齿向载荷", "偏载", "鼓形", "螺旋线修形", "齿面偏载", "载荷偏向一端", "轴弯曲",),
        related=("mechanical/M-4211", "mechanical/M-4208", "mechanical/M-4210", "mechanical/M-4306",),
    ),
    PlannedCalculation(
        id="mechanical/M-4210",
        name="Transverse load factors K_Hα and K_Fα of cylindrical gears (ISO 6336 method B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Uneven sharing of the load between the tooth pairs in contact, from the base pitch deviation left after running in, the mesh stiffness and the line load, with the limits for contact and tooth root stress."
        ),
        methods=("ISO 6336-1 method B for the load sharing between tooth pairs",),
        keywords=("transverse load factor", "K_Halpha", "K_Falpha", "load sharing between teeth", "base pitch deviation", "齿间载荷分配系数", "齿间载荷", "基节偏差", "齿距误差", "两对齿受力不均",),
        related=("mechanical/M-4007", "mechanical/M-4209", "mechanical/M-4211", "mechanical/M-4212",),
    ),
    PlannedCalculation(
        id="mechanical/M-4211",
        name="Tooth and mesh stiffness of cylindrical gears (ISO 6336 method B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stiffness of one tooth pair and mean stiffness of the mesh of a steel spur or helical pair, from the numbers of teeth, the profile shifts, the rack and the gear bodies. The dynamic and load distribution factors use it."
        ),
        methods=("ISO 6336-1 method B for the mesh stiffness",),
        keywords=("mesh stiffness", "gear tooth stiffness", "single stiffness c'", "c gamma", "ISO 6336-1", "啮合刚度", "齿轮刚度", "单对齿刚度", "轮齿刚度", "啮合刚度",),
        related=("mechanical/M-4007", "mechanical/M-4208", "mechanical/M-4209", "mechanical/M-4210",),
    ),
    PlannedCalculation(
        id="mechanical/M-4212",
        name="Gear contact stress and safety against pitting (ISO 6336 method B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Contact stress of an external spur or helical pair with all load factors, the pitting strength of pinion and wheel with oil, speed, roughness and life, the safety factors, and the torque that the flanks can carry."
        ),
        methods=("ISO 6336-2 method B",),
        keywords=("gear contact stress", "pitting safety factor", "surface durability", "ISO 6336-2", "sigma_H", "S_H", "齿面接触强度", "接触应力", "点蚀", "接触疲劳安全系数", "齿轮校核",),
        related=("mechanical/M-4213", "mechanical/M-4203", "mechanical/M-4208", "mechanical/M-4209", "mechanical/M-4210",),
    ),
    PlannedCalculation(
        id="mechanical/M-4213",
        name="Gear tooth root stress and safety against breakage (ISO 6336 method B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tooth root stress of an external spur or helical pair with form, notch and load factors, the root strength of pinion and wheel with notch sensitivity, roughness, size and life, the safety factors, and the torque limit."
        ),
        methods=("ISO 6336-3 method B",),
        keywords=("tooth root stress", "gear bending strength", "tooth breakage safety factor", "ISO 6336-3", "sigma_F", "S_F", "齿根弯曲强度", "弯曲应力", "断齿", "弯曲疲劳安全系数", "齿轮校核", "断齿", "齿根折断",),
        related=("mechanical/M-4214", "mechanical/M-4212", "mechanical/M-4202", "mechanical/M-4309",),
    ),
    PlannedCalculation(
        id="mechanical/M-4214",
        name="Form factor Y_F and stress correction factor Y_S of gear teeth (ISO 6336 method B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shape of the tooth root for both gears of an external pair: width of the 30° section, lever arm of the load at the outer point of single pair contact, fillet radius, and the two factors for the tooth root stress."
        ),
        methods=("ISO 6336-3 method B, 30 degree tangent at the root fillet",),
        keywords=("form factor", "Y_F", "Y_S", "stress correction factor", "30 degree tangent", "tooth root section", "齿形系数", "应力修正系数", "齿根危险截面", "30度切线", "滚刀齿顶圆角", "齿形系数",),
        related=("mechanical/M-4213", "mechanical/M-4013", "mechanical/M-4202", "mechanical/M-4007",),
    ),
    PlannedCalculation(
        id="mechanical/M-5002",
        name="Strength of oil tempered spring wire: FDC, TDC, VDC, CrV and SiCr (EN 10270-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Lowest and highest tensile strength of oil hardened and tempered spring steel wire by grade and diameter, with the diameter tolerance, the reduction of area and the torsion test."
        ),
        methods=("EN 10270-2 tables of oil tempered spring wire",),
        keywords=("oil tempered spring wire", "EN 10270-2", "IS 4454-2", "VDSiCr strength", "FDSiCr", "valve spring wire", "chrome silicon wire tensile strength", "chrome vanadium spring wire", "油淬火回火弹簧钢丝", "油淬火钢丝抗拉强度", "阀门弹簧钢丝", "GB/T 18983",),
        related=("mechanical/M-5001", "mechanical/M-5003", "mechanical/M-5004", "mechanical/M-5101",),
    ),
    PlannedCalculation(
        id="mechanical/M-5003",
        name="Strength of stainless spring wire: 302, 304 and 316 types (EN 10270-3, ISO 6931-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Lowest and highest tensile strength of cold drawn stainless spring wire of three grades by diameter, with the moduli for the spring rate and the tolerances of the wire."
        ),
        methods=("EN 10270-3 and ISO 6931-1 tables of stainless spring wire",),
        keywords=("stainless spring wire strength", "EN 10270-3", "ISO 6931-1", "IS 4454-4", "302 stainless spring wire", "316 spring wire tensile strength", "1.4310 wire", "shear modulus of stainless spring wire", "不锈弹簧钢丝", "不锈钢弹簧丝抗拉强度", "304 弹簧钢丝", "GB/T 24588",),
        related=("mechanical/M-5001", "mechanical/M-5002", "mechanical/M-5101", "mechanical/M-5201",),
    ),
    PlannedCalculation(
        id="mechanical/M-5111",
        name="Compression spring tolerances: coil diameter, load, free length and ends (DIN 2095, EN 15800)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted deviations of a cold coiled compression spring in three grades: coil diameter, load at a length, free length, spring rate, squareness and parallelism of ground ends."
        ),
        methods=("DIN 2095 and EN 15800 tolerances of compression springs",),
        keywords=("compression spring tolerance", "DIN 2095", "EN 15800", "IS 7906-2", "spring load tolerance", "spring free length tolerance", "coil diameter tolerance", "squareness of spring ends", "压缩弹簧公差", "弹簧负荷公差", "弹簧自由高度公差", "弹簧制造精度", "GB/T 1239.2",),
        related=("mechanical/M-5101", "mechanical/M-5103", "mechanical/M-5205", "mechanical/M-5102",),
    ),
    PlannedCalculation(
        id="mechanical/M-5205",
        name="Extension spring tolerances: coil diameter, load, free length and hook angle (DIN 2097)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted deviations of a cold coiled extension spring in three grades: coil diameter, load, free length with and without initial tension, spring rate and the angle between the hooks."
        ),
        methods=("DIN 2097 tolerances of extension springs",),
        keywords=("extension spring tolerance", "DIN 2097", "IS 7907-2", "tension spring load tolerance", "hook position tolerance", "free length tolerance of extension spring", "拉伸弹簧公差", "拉簧负荷公差", "钩环角度偏差", "拉簧自由长度公差", "GB/T 1239.1",),
        related=("mechanical/M-5201", "mechanical/M-5203", "mechanical/M-5202", "mechanical/M-5111",),
    ),
    PlannedCalculation(
        id="mechanical/M-5402",
        name="Standard disc springs: series A, B and C (DIN 2093)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions, tolerances, load and stresses of the standard disc springs from 8 to 250 mm, by diameter or as the smallest spring that carries a load."
        ),
        methods=("DIN 2093 tables of disc springs",),
        keywords=("DIN 2093", "disc spring size table", "Belleville washer sizes", "EN 16983", "disc spring series A B C", "standard disc spring", "IS 12511", "碟形弹簧尺寸", "碟簧系列", "碟簧选型", "GB/T 1972",),
        related=("mechanical/M-5401", "mechanical/M-5404", "mechanical/M-5405", "mechanical/M-5407",),
    ),
    PlannedCalculation(
        id="mechanical/M-6101",
        name="V-belt pulley groove dimensions (IS 3142, ISO 4183)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Groove angle, widths, depths, spacing and face width of a pulley for the belts Z, A, B, C, D, E, SPZ, SPA, SPB and SPC, with the outside diameter and the nearest standard pitch diameters."
        ),
        methods=("IS 3142 and ISO 4183 tables of pulley grooves",),
        keywords=("V-belt pulley dimensions", "sheave groove dimensions", "pulley groove angle", "SPA pulley groove", "SPB pulley groove", "ISO 4183", "DIN 2211", "IS 3142", "V 带轮槽尺寸", "带轮轮槽", "带轮槽角", "皮带轮尺寸", "GB/T 13575.1",),
        related=("mechanical/M-6103", "mechanical/M-6104", "mechanical/M-6105", "mechanical/M-6109",),
    ),
    PlannedCalculation(
        id="mechanical/M-6102",
        name="Power rating of classical V-belts Z, A, B, C, D, E (IS 2494-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Power that one classical V-belt carries for a pulley diameter, speed and speed ratio, with the factors for belt length and arc of contact."
        ),
        methods=("IS 2494-1 tables of power ratings",),
        keywords=("V-belt power rating", "basic power rating V-belt", "kW per belt", "classical V-belt", "A section belt rating", "B section belt rating", "additional power per belt", "belt length correction factor", "arc of contact factor", "IS 2494", "ISO 5292", "DIN 2218", "GB/T 13575.1", "V带额定功率", "单根V带功率", "普通V带", "三角带功率",),
        related=("mechanical/M-6103", "mechanical/M-6101", "mechanical/M-6106", "mechanical/M-6104",),
    ),
    PlannedCalculation(
        id="mechanical/M-6106",
        name="Narrow V-belt drive SPZ, SPA, SPB, SPC: number of belts (IS 14261)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of narrow V-belts for a drive, with the power of one belt, the standard belt length, the centre distance and all factors taken from the standard."
        ),
        methods=("IS 14261 tables of power ratings",),
        keywords=("narrow V-belt", "wedge belt selection", "SPZ belt power rating", "SPA belt power rating", "SPB belt power rating", "SPC belt power rating", "number of belts", "V-belt drive design", "service factor V-belt", "IS 14261", "ISO 5292", "DIN 7753", "窄V带选型", "窄V带", "窄V带功率", "SPA带", "SPB带",),
        related=("mechanical/M-6101", "mechanical/M-6104", "mechanical/M-6103", "mechanical/M-6105",),
    ),
    PlannedCalculation(
        id="mechanical/M-6201",
        name="Synchronous belt dimensions MXL, XL, L, H, XH, XXH (ISO 5296-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pitch, tooth form, standard length, width, height and tolerances of a trapezoidal synchronous belt with inch pitch, with the force for measuring its length."
        ),
        methods=("ISO 5296-1 tables of synchronous belts",),
        keywords=("timing belt dimensions", "synchronous belt pitch", "MXL belt", "XL belt", "L belt 9.525", "H belt 12.7", "XH belt", "timing belt length table", "timing belt tooth profile", "ISO 5296", "GB/T 11616", "同步带尺寸", "同步带齿形", "同步带节距", "梯形齿同步带",),
        related=("mechanical/M-6205", "mechanical/M-6202", "mechanical/M-6203",),
    ),
    PlannedCalculation(
        id="mechanical/M-6205",
        name="Synchronous belt pulley dimensions MXL to XXH (ISO 5294)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pitch and outside diameter, tooth space, least face width, flanges and tolerances of a pulley for trapezoidal synchronous belts with inch pitch."
        ),
        methods=("ISO 5294 tables of synchronous belt pulleys",),
        keywords=("timing pulley dimensions", "synchronous pulley", "timing pulley outside diameter", "timing pulley tooth space", "pulley flange height", "timing pulley tolerance", "XL pulley", "L pulley", "H pulley", "ISO 5294", "GB/T 11361", "同步带轮尺寸", "同步带轮挡边", "同步带轮外径", "同步带轮齿形",),
        related=("mechanical/M-6201", "mechanical/M-6202", "mechanical/M-6203", "mechanical/M-6109",),
    ),
    PlannedCalculation(
        id="mechanical/M-6301",
        name="Roller chain dimensions and breaking load (ISO 606, 05B to 72B and 08A to 48A)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pitch, rollers, pins, plates, width over the pins and least breaking load of short-pitch roller chains with one to three strands, with length limits, safety against breaking and pressure in the pins."
        ),
        methods=("ISO 606 tables of short-pitch roller chains",),
        keywords=("roller chain dimensions", "ISO 606", "ANSI roller chain size", "08B chain", "16A chain breaking load", "chain pitch", "duplex chain width", "滚子链尺寸", "滚子链 抗拉强度", "链条节距", "GB/T 1243", "08B 链条",),
        related=("mechanical/M-6302", "mechanical/M-6303", "mechanical/M-6307", "mechanical/M-6310",),
    ),
    PlannedCalculation(
        id="mechanical/M-8201",
        name="O-ring size and groove for a piston, rod or face (ISO 3601 metric sizes)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the standard metric O-ring for a bore, a rod or a face groove from 8 to 670 mm and gives the groove diameter, depth, width, radii, clearance, stretch and squeeze."
        ),
        methods=("ISO 3601 metric sizes and groove dimensions",),
        keywords=("O-ring size chart", "O-ring selection", "O-ring groove dimensions", "ISO 3601", "IS 9975", "o ring for piston", "o ring for rod", "face seal o ring groove", "O 形圈尺寸", "O 形圈选型", "O 形圈沟槽尺寸", "密封圈规格", "GB/T 3452.1", "GB/T 3452.3",),
        related=("mechanical/M-8204", "mechanical/M-8207",),
    ),
    PlannedCalculation(
        id='mechanical/G-1315',
        name='Chinese square and rectangular steel tubes (cold formed): dimensions and section properties',
        tier="cloud",
        availability="hosted",
        summary=(
            'Section properties and weight of 287 Chinese cold-formed square and rectangular hollow sections, calculated from the nominal size with rounded corners.'
        ),
        methods=('section properties of a rounded rectangular tube',),
        keywords=('Chinese square tube section properties', 'Chinese rectangular hollow section', 'GB/T 6728 hollow section table', 'square tube 200x200x8 weight', 'cold formed square tube China', '国标 方管 截面特性', '国标 矩形管 规格表', '方矩管 理论重量', '冷弯空心型钢 惯性矩'),
        related=('mechanical/G-1202', 'mechanical/G-1203', 'mechanical/G-1201', 'mechanical/G-1313'),
    ),
    PlannedCalculation(
        id='mechanical/G-8501',
        name='Expected steel strength for seismic design, Ry and Rt (AISC 341)',
        tier="cloud",
        availability="hosted",
        summary=(
            'R_y and R_t of American structural steels, plates and reinforcement in four editions of AISC 341, with the expected yield and tensile strength, the expected yield force and the expected plastic moment.'
        ),
        methods=('ANSI/AISC 341, table A3.2, 2022 edition and earlier values as quoted in published tables',),
        keywords=('Ry Rt AISC 341', 'expected yield stress RyFy', 'expected tensile strength RtFu', 'Ry for A992', 'Ry for A500 HSS brace', 'expected plastic moment RyMp', 'AISC 341 table A3.2', '预期强度系数 Ry Rt', '美标 抗震 预期屈服强度',),
        related=('mechanical/G-8503', 'mechanical/G-1101', 'mechanical/G-1407',),
    ),
    PlannedCalculation(
        id='mechanical/G-7116',
        name='Web crippling of cold-formed steel C, Z, hat, deck and built-up sections (AISI S100)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Web crippling strength at a support or a concentrated load by AISI S100-16 section G5, with all coefficient tables, the overhang factor and the factor for web holes.'
        ),
        methods=('AISI S100-16 G5 and G6, equation G5-1',),
        keywords=('web crippling AISI S100', 'cold-formed web crippling strength', 'C-section web crippling end one flange', 'Z purlin web crippling support', 'deck web crippling', 'stud joist bearing strength web hole', '美标冷弯型钢 腹板压屈', 'AISI S100 腹板局部承压', '檩条 支座 腹板压屈 美标'),
        related=('mechanical/G-7109', 'mechanical/G-7008', 'mechanical/G-7113', 'mechanical/G-7108'),
    ),
    PlannedCalculation(
        id="mechanical/M-1012",
        name="Two-dimensional tolerance chain with angles (vector loop, Monte Carlo)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Gap at the end of a plane chain of lengths and angles with tolerances: worst case, root sum square and a Monte Carlo simulation with the share of assemblies outside the limits, and the dimension that matters most."
        ),
        methods=("CalcBasis derivation of a plane vector loop, with a seeded Monte Carlo run",),
        keywords=("Monte Carlo tolerance analysis", "vector loop", "2D tolerance stack-up", "angular tolerance chain", "assembly simulation", "tolerance sensitivity", "reject rate of an assembly", "蒙特卡罗公差分析", "二维尺寸链", "矢量环", "角度尺寸链", "平面尺寸链", "装配公差仿真",),
        related=("mechanical/M-1010", "mechanical/M-1011", "mechanical/M-1013",),
    ),
    PlannedCalculation(
        id="mechanical/M-1310",
        name="Multiaxial fatigue with stresses out of phase (Findley and Dang Van)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue check for normal and shear stresses at a free surface that alternate at the same frequency but not in step, with the critical plane after Findley and the local shear stress after Dang Van, both set from two fatigue limits."
        ),
        methods=("Findley and Dang Van criteria",),
        keywords=("multiaxial fatigue", "non-proportional loading", "critical plane", "Findley criterion", "Dang Van criterion", "out-of-phase bending and torsion", "phase shift", "high cycle fatigue", "biaxial fatigue", "多轴疲劳", "非比例加载", "临界平面法", "弯扭异相", "相位差", "疲劳准则",),
        related=("mechanical/M-1309", "mechanical/M-1301", "mechanical/M-1302", "mechanical/M-1303",),
    ),
    PlannedCalculation(
        id="mechanical/M-2108",
        name="Critical speeds of a stepped shaft with several disks and elastic supports",
        tier="cloud",
        availability="hosted",
        summary=(
            "First three bending critical speeds of a rotor with steps, tapers and bores, any number of disks with gyroscopic effect and two or more rigid or elastic supports, with the mass of the shaft and shear deflection."
        ),
        methods=("Beam elements with gyroscopic disks, checked against NASA TN D-7385",),
        keywords=("critical speed", "rotor dynamics", "multi-disk rotor", "transfer matrix method", "Prohl method", "gyroscopic effect", "bearing stiffness", "stepped shaft", "bending vibration of a rotor", "whirling speed", "临界转速", "多盘转子", "传递矩阵法", "阶梯轴临界转速", "陀螺效应", "支承刚度",),
        related=("mechanical/M-2104", "mechanical/M-2105", "mechanical/M-2107", "mechanical/M-3309",),
    ),
    PlannedCalculation(
        id="mechanical/M-2302",
        name="Involute splines, 30°: standard sizes, tolerances and measurements (DIN 5480 system)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Teeth, diameters, space width and tooth thickness of involute splines of module 1 to 10 mm, with the tolerance zones of qualities 7 to 10, the clearance of the fit and the limits for pins and for the span over several teeth."
        ),
        methods=("IS 3665:1966, tables of 30 degree involute splines (after the draft of DIN 5480)",),
        keywords=("involute spline", "DIN 5480", "IS 3665", "spline tolerance", "spline fit 9H 8f", "measurement over pins", "span measurement", "effective clearance", "30 degree spline", "渐开线花键", "花键公差", "跨棒距", "公法线长度", "GB/T 3478",),
        related=("mechanical/M-2301", "mechanical/M-2306", "mechanical/M-2307",),
    ),
    PlannedCalculation(
        id="mechanical/M-2313",
        name="Crowned spline or gear coupling under angular misalignment",
        tier="cloud",
        availability="hosted",
        summary=(
            "Load sharing among the teeth, contact pressure, shift of the contact towards the tooth end, bending moment and friction loss of a crowned external spline that runs at an angle in a straight internal spline."
        ),
        methods=("CalcBasis derivation of tilted crowned teeth in a straight internal spline",),
        keywords=("crowned spline", "gear coupling misalignment", "barrel shaped teeth", "spline angular misalignment", "load sharing of splines", "gear coupling bending moment", "tooth contact of gear couplings", "鼓形齿花键", "鼓形齿联轴器", "齿式联轴器", "角度偏差", "花键载荷分布",),
        related=("mechanical/M-2307", "mechanical/M-7001", "mechanical/M-7007", "mechanical/M-1401",),
    ),
    PlannedCalculation(
        id="mechanical/M-2410",
        name="Press fit under bending: opening at the ends and micro-slip",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressure left at the ends of a press fit under bending moment and radial force, the least joint pressure against opening, and the length and amount of the micro-slip that causes fretting."
        ),
        methods=("CalcBasis derivation of a press fit with bending moment",),
        keywords=("press fit bending moment", "shrink fit opening", "gaping of a press fit", "fretting of press fits", "micro-slip", "interference fit rotating bending", "hub creep", "过盈配合 弯矩", "过盈连接张开", "微动滑移", "微动磨损", "过盈配合端部",),
        related=("mechanical/M-2401", "mechanical/M-2402", "mechanical/M-1301", "mechanical/M-2404",),
    ),
    PlannedCalculation(
        id="mechanical/M-2502",
        name="Spiral spring pins: size, tolerances and shear force (DIN 7343, DIN 7344)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions, hole tolerance, preferred lengths and least shear force of coiled spring pins of 0.8 to 16 mm in medium and heavy duty, and the smallest pin for a given force."
        ),
        methods=("IS 8379:1977 and IS 8351:1977, spiral pins (derived from DIN 7343 and DIN 7344)",),
        keywords=("spiral pin", "coiled spring pin", "spring pin shear strength", "roll pin shear load", "DIN 7343", "DIN 7344", "ISO 8750", "ISO 8748", "double shear pin", "弹性圆柱销", "卷制弹性销", "弹性销剪切力", "GB/T 879",),
        related=("mechanical/M-2501", "mechanical/M-2503", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-2509",
        name="E-type circlips for shafts: size, groove and axial load (DIN 6799)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size of an E-type circlip (snap-on retaining washer) for a shaft of 1 to 42 mm with groove, tolerances, outside diameter, axial load capacity and speed limit."
        ),
        methods=("IS 3075-3:1986, E-type circlips for shafts (in line with DIN 6799)",),
        keywords=("E-clip size", "E-type circlip", "DIN 6799", "retaining washer groove", "radial retaining ring", "snap-on retaining ring", "E-clip load capacity", "开口挡圈尺寸", "E 形挡圈", "E型卡簧", "GB/T 896", "开口挡圈沟槽",),
        related=("mechanical/M-2505", "mechanical/M-2506", "mechanical/M-2507", "mechanical/M-1202",),
    ),
    PlannedCalculation(
        id="mechanical/M-2510",
        name="Lock nuts and lock washers for rolling bearings, M10 to Tr280 (ISO 2982)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions and tolerances of slotted lock nuts of the narrow series and their washers with a straight inner tab, the groove in the shaft, the tightening step and the pressure under an axial force."
        ),
        methods=("IS 6731:1977, lock nuts and lock washers (conforms to ISO 2982)",),
        keywords=("bearing lock nut dimensions", "locknut KM", "lock washer MB", "ISO 2982", "DIN 981", "DIN 5406", "tab washer for bearings", "slotted round nut", "shaft groove for lock washer", "圆螺母尺寸", "止动垫圈", "锁紧螺母", "GB/T 812", "GB/T 858", "轴承锁紧螺母",),
        related=("mechanical/M-2511", "mechanical/M-3213", "mechanical/M-3002",),
    ),
    PlannedCalculation(
        id="mechanical/M-3012",
        name="Boundary dimensions of metric tapered roller bearings (ISO 355)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Outside diameter, widths of bearing, cone and cup, smallest chamfers, contact angle and cup inside diameter of a single row tapered roller bearing from its bore and dimension series such as 2FB, with the factors e, Y and Y0 that follow from the angle."
        ),
        methods=("ISO 355 general plan of tapered roller bearings",),
        keywords=("tapered roller bearing dimensions", "taper roller bearing size", "ISO 355", "dimension series 2FB", "contact angle tapered roller bearing", "cone width", "cup width", "30206 dimensions", "32210 dimensions", "GB/T 273.1", "GB/T 297", "圆锥滚子轴承尺寸", "圆锥滚子轴承外形尺寸", "圆锥滚子轴承接触角", "圆锥滚子轴承宽度",),
        related=("mechanical/M-3002", "mechanical/M-3009", "mechanical/M-3006", "mechanical/M-3005",),
    ),
    PlannedCalculation(
        id="mechanical/M-3013",
        name="Boundary dimensions of thrust ball bearings, single and double direction (ISO 104)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Outside diameter, height and chamfer of a thrust ball bearing with flat seats from its bore and dimension series such as 11, 12, 13, 14 or 22, with the centre washer of double-direction bearings and the next bores of the series."
        ),
        methods=("ISO 104 general plan of thrust ball bearings",),
        keywords=("thrust ball bearing dimensions", "thrust bearing size", "thrust bearing height", "ISO 104", "axial ball bearing dimensions", "double direction thrust bearing", "51105 dimensions", "51208 dimensions", "52206 dimensions", "GB/T 273.2", "GB/T 301", "推力球轴承尺寸", "推力轴承外形尺寸", "双向推力球轴承", "推力轴承高度",),
        related=("mechanical/M-3002", "mechanical/M-3012", "mechanical/M-3009",),
    ),
    PlannedCalculation(
        id="mechanical/M-3014",
        name="Adapter and withdrawal sleeves for rolling bearings with a 1:12 taper",
        tier="cloud",
        availability="hosted",
        summary=(
            "Sleeve for a bearing with tapered bore from bore or shaft diameter and dimension series: length, thread, nut, and the least axial drive-up for a wanted reduction of the bearing clearance."
        ),
        methods=("IS 8656:1977 and IS 8657:1977, adapter and withdrawal sleeves (conform to ISO/R 113)",),
        keywords=("adapter sleeve", "withdrawal sleeve", "H 210 sleeve", "AH sleeve", "tapered bore bearing", "taper 1:12", "axial drive-up", "ISO 113", "ISO 2982-1", "DIN 5415", "DIN 5416", "紧定套", "退卸套", "圆锥孔轴承", "轴向推进量", "GB/T 9160.1",),
        related=("mechanical/M-2510", "mechanical/M-3002", "mechanical/M-3008", "mechanical/M-3010",),
    ),
    PlannedCalculation(
        id="mechanical/M-3015",
        name="Plummer block housings: boundary dimensions (ISO 113) and bolt forces",
        tier="cloud",
        availability="hosted",
        summary=(
            "Centre height, bolt distance, slots and outside dimensions of a plummer block for bearings of 52 to 290 mm outside diameter, with the foot forces and the bolt preload for a load in any direction."
        ),
        methods=("ISO 113:1994 (as IS 4773:2002), plummer block housings",),
        keywords=("plummer block dimensions", "pillow block housing", "split bearing housing", "SN 510 housing", "SNL housing", "ISO 113", "bearing housing bolts", "holding down bolts", "剖分式轴承座", "滚动轴承座尺寸", "立式轴承座", "轴承座地脚螺栓", "GB/T 7813",),
        related=("mechanical/M-3002", "mechanical/M-3014", "mechanical/M-2510",),
    ),
    PlannedCalculation(
        id="mechanical/M-3309",
        name="Oil film stiffness and damping of a journal bearing and onset of oil whirl",
        tier="cloud",
        availability="hosted",
        summary=(
            "Eight stiffness and damping coefficients of a plain cylindrical journal bearing with the short-bearing theory, the whirl ratio, the largest stable rotor mass, and the speed at which a rigid or elastic rotor starts to whirl in the oil film."
        ),
        methods=("Linearised short-bearing film with a stability check",),
        keywords=("oil whirl", "oil whip", "journal bearing stiffness", "journal bearing damping", "dynamic coefficients", "stability threshold speed", "whirl frequency ratio", "critical mass", "short bearing", "rotor bearing stability", "油膜刚度", "油膜阻尼", "油膜涡动", "油膜振荡", "滑动轴承动特性系数", "失稳转速",),
        related=("mechanical/M-3303", "mechanical/M-3301", "mechanical/M-2108", "mechanical/M-2104",),
    ),
    PlannedCalculation(
        id="mechanical/M-3315",
        name="Lubrication holes, grooves and pockets of plain bearings (ISO 12128)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Hole, countersink, groove of type C to J and pocket for the wall thickness of a bearing bush, and the oil that flows out of a ring groove under its supply pressure."
        ),
        methods=("ISO 12128:2001 (as IS 15625:2005), lubrication holes, grooves and pockets",),
        keywords=("lubrication groove", "oil groove", "oil hole", "grease groove", "lubrication pocket", "ISO 12128", "circumferential groove flow", "bearing bush", "润滑油槽", "油孔", "油槽尺寸", "轴套油槽", "供油量",),
        related=("mechanical/M-3301", "mechanical/M-3308", "mechanical/M-3408",),
    ),
    PlannedCalculation(
        id="mechanical/M-3316",
        name="Multilayer materials of plain bearings: composition, hardness and shaft (ISO 4383)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Composition limits, hardness of the bearing metal and least hardness of the shaft for 13 lining alloys, two bronzes with a polymer surface and three overlays, and a check of a measured analysis against them."
        ),
        methods=("ISO 4383:2000 (as IS 15620:2005), multilayer materials for plain bearings",),
        keywords=("bearing metal", "white metal", "babbitt", "lead bronze", "aluminium tin alloy", "bearing lining", "overlay", "shaft hardness for plain bearing", "ISO 4383", "轴承合金", "巴氏合金", "多层轴承材料", "铜铅合金", "铝锡合金", "轴颈硬度",),
        related=("mechanical/M-3301", "mechanical/M-3408", "mechanical/M-3315",),
    ),
    PlannedCalculation(
        id="mechanical/M-3408",
        name="Wrapped bushes for plain bearings: sizes, tolerances and clearance (ISO 3547)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Housing, shaft, wall and width of wrapped (rolled) plain bearing bushes for housings of 6 to 150 mm, with the bore after fitting, the clearance to the shaft, oil hole, groove and checking load."
        ),
        methods=("IS 4757:1980, wrapped bushes (conforms to ISO 3547)",),
        keywords=("wrapped bush", "rolled bushing dimensions", "ISO 3547", "DIN 1494", "DU bush housing bore", "split bush size", "plain bearing bush clearance", "bimetal bush", "卷制衬套", "卷制轴套尺寸", "复合衬套", "GB/T 12613", "衬套座孔", "衬套间隙",),
        related=("mechanical/M-3404", "mechanical/M-3409", "mechanical/M-3308", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-4022",
        name="Non-circular gears: pitch curves, centre distance and ratio",
        tier="cloud",
        availability="hosted",
        summary=(
            "Centre distance, pitch curves, ratio range, curvature, undercut and pressure angle of a pair of non-circular gears with one turn to one turn: elliptical gears about their focal points or gears with a sine-shaped transmission function."
        ),
        methods=("Pitch curves of non-circular gears, arXiv:1905.02642",),
        keywords=("non-circular gears", "elliptical gears", "noncircular gear pitch curve", "variable ratio gears", "centrode", "transmission function", "oval gear", "undercut of non-circular gears", "非圆齿轮", "椭圆齿轮", "节曲线", "变传动比齿轮", "传动比函数",),
        related=("mechanical/M-4003", "mechanical/M-4008", "mechanical/M-4007",),
    ),
    PlannedCalculation(
        id="mechanical/M-4023",
        name="Face gear drive with a spur pinion: limits of the face width",
        tier="cloud",
        availability="hosted",
        summary=(
            "Inner and outer limit of the teeth of a face gear (crown gear) that runs with an involute spur pinion: where the teeth are undercut, where they become pointed, and how the pressure angle changes in between."
        ),
        methods=("NASA/CR-2000-209909, Handbook on Face Gear Drives With a Spur Involute Pinion",),
        keywords=("face gear", "crown gear", "face gear drive", "undercut of face gears", "pointed teeth", "face gear inner and outer radius", "Litvin", "contrate gear", "面齿轮", "端面齿轮", "冠齿轮", "面齿轮根切", "齿顶变尖",),
        related=("mechanical/M-4501", "mechanical/M-4003", "mechanical/M-4022",),
    ),
    PlannedCalculation(
        id="mechanical/M-4106",
        name="Tolerances of a cylindrical gear by quality 1 to 12, for example 7 (DIN 3962)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted deviations of profile, pitch, run-out, tooth thickness, helix and composite tests of a gear from its module, reference diameter, face width and quality, and the quality that measured deviations reach."
        ),
        methods=("DIN 3961 to DIN 3963 tables of gear tolerances, as given in IS 3681",),
        keywords=("gear tolerance", "gear quality grade", "gear accuracy", "DIN 3961", "DIN 3962", "DIN 3963", "IS 3681", "pitch deviation tolerance", "gear run-out tolerance", "profile deviation", "helix deviation", "double flank composite test", "齿轮精度", "齿轮公差", "齿轮精度等级", "齿距偏差", "齿圈径向跳动", "齿廓偏差", "螺旋线偏差",),
        related=("mechanical/M-4109", "mechanical/M-4012", "mechanical/M-4101", "mechanical/M-4102",),
    ),
    PlannedCalculation(
        id="mechanical/M-4109",
        name="Backlash of a gear pair from the tooth thickness fit, for example cd 25 (DIN 3967)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tooth thickness allowances and tolerances of pinion and gear from their series, and the smallest and largest theoretical and acceptance backlash with the centre distance tolerance, the skew of the axes and the errors of the teeth."
        ),
        methods=("DIN 3967 system of gear fits, as given in IS 3681",),
        keywords=("gear backlash tolerance", "tooth thickness allowance", "tooth thickness tolerance", "DIN 3967", "DIN 3964", "IS 3681", "cd25", "gear fit system", "centre distance tolerance js7", "acceptance backlash", "齿厚偏差", "齿厚公差", "齿轮侧隙", "齿厚极限偏差", "中心距偏差", "侧隙计算",),
        related=("mechanical/M-4014", "mechanical/M-4012", "mechanical/M-4101", "mechanical/M-4102",),
    ),
    PlannedCalculation(
        id="mechanical/M-4611",
        name="Crossed helical gears: contact pressure of the teeth",
        tier="cloud",
        availability="hosted",
        summary=(
            "Contact ellipse and largest pressure of two helical gears on crossed shafts at the pitch point and where one pair of teeth carries alone, with the torque for an allowable pressure and the friction loss."
        ),
        methods=("CalcBasis derivation from involute helicoids with Hertz theory",),
        keywords=("crossed helical gears strength", "screw gear contact stress", "point contact gears", "Hertz ellipse of gear teeth", "skew gears load capacity", "交错轴斜齿轮强度", "螺旋齿轮接触应力", "点接触齿轮", "螺旋齿轮承载能力",),
        related=("mechanical/M-4610", "mechanical/M-1403", "mechanical/M-4212",),
    ),
    PlannedCalculation(
        id="mechanical/M-5006",
        name="Permissible static stress of helical springs",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permissible shear stress of a compression spring at solid length and of an extension spring at its largest load, for cold and hot coiled springs, and the initial tension that can be coiled into an extension spring."
        ),
        methods=("IS 7906-1 and IS 7907-1 (after DIN 2089), permissible stresses and initial tension",),
        keywords=("allowable spring stress", "permissible shear stress of a spring", "initial tension", "initial shear stress", "solid length stress", "hot coiled spring stress", "弹簧许用应力", "弹簧许用切应力", "拉簧初拉力", "初切应力", "压并应力",),
        related=("mechanical/M-5101", "mechanical/M-5201", "mechanical/M-5202", "mechanical/M-5117",),
    ),
    PlannedCalculation(
        id="mechanical/M-5008",
        name="Relaxation of a compression spring at temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "Share of its force that a compression spring loses in 48 hours at constant length and temperature, for seven groups of spring wire, and the largest force that keeps the loss below a limit."
        ),
        methods=("IS 7906-1 (after DIN 2089-1), relaxation diagrams",),
        keywords=("spring relaxation", "loss of spring force", "spring creep", "hot setting", "spring at high temperature", "弹簧松弛", "弹簧应力松弛", "弹簧高温", "弹力损失", "弹簧蠕变",),
        related=("mechanical/M-5006", "mechanical/M-5110", "mechanical/M-5117",),
    ),
    PlannedCalculation(
        id="mechanical/M-5106",
        name="Compression spring endurance with the diagrams of the standard",
        tier="cloud",
        availability="hosted",
        summary=(
            "Safety of a compression spring under alternating load from the fatigue diagrams for cold drawn, oil tempered, valve and stainless spring wire and for hot coiled bars, with or without shot peening."
        ),
        methods=("IS 7906-1 (after DIN 2089-1), fatigue strength diagrams",),
        keywords=("spring fatigue", "Goodman diagram for springs", "spring endurance", "valve spring fatigue", "shot peened spring", "DIN 2089", "IS 7906", "弹簧疲劳", "弹簧疲劳强度图", "弹簧寿命", "喷丸弹簧", "气门弹簧",),
        related=("mechanical/M-5105", "mechanical/M-5117", "mechanical/M-5107",),
    ),
    PlannedCalculation(
        id="mechanical/M-5117",
        name="Compression spring: complete check",
        tier="cloud",
        availability="hosted",
        summary=(
            "One check of a helical compression spring: rate and lengths, stress at solid length, gaps between the coils, buckling, endurance and natural frequency, with the smallest safety and the check that decides."
        ),
        methods=("IS 7906-1 (after DIN 2089-1), all checks of a compression spring",),
        keywords=("compression spring check", "spring design verification", "spring safety", "helical spring calculation", "spring solid stress", "DIN 2089", "压缩弹簧校核", "弹簧整套校核", "弹簧设计验算", "螺旋弹簧校核",),
        related=("mechanical/M-5101", "mechanical/M-5006", "mechanical/M-5106", "mechanical/M-5008",),
    ),
    PlannedCalculation(
        id="mechanical/M-7007",
        name="Diaphragm coupling: stiffness and stresses of the diaphragm",
        tier="cloud",
        availability="hosted",
        summary=(
            "Axial, angular and torsional stiffness of one flat or contoured coupling diaphragm, and its steady and alternating stresses under torque, speed, axial travel and angular misalignment."
        ),
        methods=("CalcBasis derivation of a coupling diaphragm as a thin plate with large deflections",),
        keywords=("diaphragm coupling", "membrane coupling", "contoured diaphragm", "flexible diaphragm stress", "axial stiffness of a diaphragm", "angular misalignment stress", "coupling for turbomachinery", "API 671", "膜片联轴器", "膜盘联轴器", "膜盘应力", "膜盘轴向刚度", "角向不对中应力",),
        related=("mechanical/M-7001", "mechanical/M-7008", "mechanical/M-7010", "mechanical/M-1302",),
    ),
    PlannedCalculation(
        id="mechanical/M-8012",
        name="Globoidal indexing cam (roller gear cam): pressure angle, undercut and contact pressure",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest pressure angle, largest roller without undercut, contact pressure and cam torque of an indexing drive with a globoidal cam and a turret with radial cylindrical rollers."
        ),
        methods=("CalcBasis derivation of the globoidal cam surface with Hertz theory",),
        keywords=("globoidal cam", "roller gear cam", "Ferguson index", "indexing drive", "cam indexer", "undercut of cam", "pressure angle of indexing cam", "弧面分度凸轮", "弧面凸轮分度机构", "滚子齿形凸轮", "凸轮分割器", "分度凸轮压力角",),
        related=("mechanical/M-8001", "mechanical/M-8010", "mechanical/M-8007",),
    ),
    PlannedCalculation(
        id="mechanical/S-4104",
        name="Packing factors of random packings",
        tier="cloud",
        availability="hosted",
        summary=(
            "Packing factor of Raschig rings, Pall rings, Berl saddles, Intalox saddles and Tri-Packs from the kind, the material and the nominal size, and how much more gas the next larger size can take before the column floods."
        ),
        methods=("Table of packing factors by kind, material and size",),
        keywords=("packing factor table", "Pall ring packing factor", "Raschig ring packing factor", "Berl saddle packing factor", "Intalox saddle packing factor", "Tri-Packs", "random packing data", "填料因子表", "鲍尔环填料因子", "拉西环填料因子", "矩鞍环填料因子", "弧鞍填料因子", "散堆填料数据",),
        related=("mechanical/S-4102", "mechanical/S-4103", "mechanical/S-4106",),
    ),
    PlannedCalculation(
        id="mechanical/M-1103",
        name="Strength of quenched and tempered steels by bar diameter (IS 5517)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tensile strength, proof strength, elongation and Izod impact energy of 33 hardened and tempered steels for a bar diameter, and the mildest heat treatment that reaches a needed strength."
        ),
        methods=("IS 5517:1993, table of 33 quenched and tempered steels",),
        keywords=("quenched and tempered steel", "heat treatable steel properties", "42CrMo4", "40Cr", "C45", "yield strength of shaft steel", "limiting ruling section", "tensile strength by diameter", "调质钢", "调质钢力学性能", "钢材屈服强度", "尺寸对强度的影响", "极限截面",),
        related=("mechanical/M-1116", "mechanical/M-1102", "mechanical/M-2001",),
    ),
    PlannedCalculation(
        id="mechanical/M-1104",
        name="Strength of cast iron and cast steel grades (IS 210, 1865, 14329, 1030)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tensile strength, proof strength, elongation, hardness and impact energy of 44 grades of grey, ductile and malleable iron and cast steel, with the effect of the wall thickness and typical elastic and fatigue data of grey iron."
        ),
        methods=("IS 210, IS 1865, IS 14329 and IS 1030, tables of cast irons and cast steel",),
        keywords=("cast iron properties", "grey cast iron strength", "gray iron", "ductile iron", "nodular iron", "malleable iron", "cast steel strength", "wall thickness of casting", "elastic modulus of cast iron", "灰铸铁", "球墨铸铁", "可锻铸铁", "铸钢", "铸铁力学性能", "铸件壁厚",),
        related=("mechanical/M-1105", "mechanical/M-1103", "mechanical/M-1113",),
    ),
    PlannedCalculation(
        id="mechanical/M-1105",
        name="Strength of cast aluminium alloys and leaded tin bronzes (IS 617, IS 318)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest tensile strength and elongation of 21 cast aluminium alloys by temper and six leaded tin bronzes, from sand and chill moulds."
        ),
        methods=("IS 617:1994 and IS 318:1981, tables of cast aluminium and bronze",),
        keywords=("cast aluminium properties", "aluminum casting alloy strength", "sand casting", "gravity die casting", "temper T6", "leaded tin bronze", "bearing bronze strength", "copper alloy castings", "铸造铝合金", "铸铝强度", "锡青铜", "铅锡青铜", "铜合金力学性能", "砂型铸造", "金属型铸造",),
        related=("mechanical/M-1117", "mechanical/M-1104", "mechanical/M-3316",),
    ),
    PlannedCalculation(
        id="mechanical/M-1116",
        name="Case hardening steels: core strength and heat treatment (IS 4432)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tensile strength, yield strength and ductility of the core of 17 carburising steels by diameter, with the temperatures for carburising, hardening and tempering."
        ),
        methods=("IS 4432:1988, tables of 17 case hardening steels",),
        keywords=("case hardening steel", "carburizing steel", "carburising temperature", "core strength", "gear steel properties", "16MnCr5", "20MnCr5", "20CrMnTi", "渗碳钢", "渗碳钢心部强度", "渗碳温度", "渗碳淬火", "齿轮钢",),
        related=("mechanical/M-1103", "mechanical/M-1102", "mechanical/M-4207",),
    ),
    PlannedCalculation(
        id="mechanical/M-1117",
        name="Strength of wrought aluminium bars and sections by temper and size (IS 733)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Proof strength, tensile strength and elongation of 16 extruded aluminium alloys by condition and thickness, with safety factors for a given stress."
        ),
        methods=("IS 733:1983, table of 16 wrought alloys",),
        keywords=("aluminium alloy strength", "aluminum bar properties", "extruded aluminium section", "6061 T6", "6082", "6063", "7075", "2014", "aluminium temper", "铝合金力学性能", "铝型材强度", "铝棒", "铝合金屈服强度", "变形铝合金",),
        related=("mechanical/M-1105", "mechanical/M-1103", "mechanical/M-1113",),
    ),
    PlannedCalculation(
        id="mechanical/M-3112",
        name="Reference rating life of a rolling bearing with clearance and misalignment",
        tier="cloud",
        availability="hosted",
        summary=(
            "Rating life L_10r of a ball or roller bearing from the load of every ball or roller slice, after the method of ISO/TS 16281: clearance, misalignment, combined load and roller profile are included, which L_10 = (C/P)^p leaves out."
        ),
        methods=("Method of ISO/TS 16281 with the load of every ball or roller slice",),
        keywords=("reference rating life", "L10r", "ISO 16281", "bearing life with misalignment", "bearing life with clearance", "load distribution", "slice method", "lamina", "轴承参考额定寿命", "轴承倾斜", "内外圈倾斜",),
        related=("mechanical/M-3115", "mechanical/M-3101", "mechanical/M-3113", "mechanical/M-3117",),
    ),
    PlannedCalculation(
        id="mechanical/M-3115",
        name="Stiffness matrix of a rolling bearing with five degrees of freedom",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the position of the inner ring of a ball or roller bearing under radial and axial loads and moments, and the 5 × 5 stiffness matrix at that position for shaft and rotor models, with clearance, load zone and contact angles that change under load."
        ),
        methods=("Equilibrium of the inner ring with Hertz contacts, solved for five degrees of freedom",),
        keywords=("bearing stiffness matrix", "five degrees of freedom", "angular contact bearing stiffness", "cylindrical roller bearing stiffness", "rotor dynamics", "tilting stiffness", "bearing displacement", "轴承刚度矩阵", "五自由度",),
        related=("mechanical/M-3112", "mechanical/M-3113", "mechanical/M-3117", "mechanical/M-2010",),
    ),
    PlannedCalculation(
        id="mechanical/M-3310",
        name="Tilting-pad and multi-lobe journal bearing",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shaft position, smallest film, pad load, friction, oil flow, and stiffness and damping of a journal bearing with tilting pads or with fixed lobes, with preload, from a numerical solution of the Reynolds equation."
        ),
        methods=("Numerical solution of the Reynolds equation",),
        keywords=("tilting pad journal bearing", "multi-lobe bearing", "three-lobe bearing", "elliptical bearing", "lemon bore bearing", "offset halves bearing", "preload", "dynamic coefficients", "partial arc bearing", "DIN 31657", "可倾瓦轴承", "多油楔轴承", "三油楔轴承", "椭圆轴承", "预负荷系数",),
        related=("mechanical/M-3301", "mechanical/M-3309", "mechanical/M-2108", "mechanical/M-3308",),
    ),
    PlannedCalculation(
        id="mechanical/M-3311",
        name="Thrust bearing with fixed sector pads",
        tier="cloud",
        availability="hosted",
        summary=(
            "Film thickness or load, pressure, stiffness, friction, oil flow and temperature rise of a thrust bearing with sector-shaped pads that have a taper and a flat land or a tilted flat face."
        ),
        methods=("Numerical solution of the Reynolds equation on sector pads",),
        keywords=("tapered land thrust bearing", "fixed pad thrust bearing", "sector pad", "hydrodynamic thrust bearing", "thrust collar bearing", "ISO 12131", "DIN 31653", "Reynolds equation", "推力滑动轴承", "固定瓦推力轴承", "扇形瓦", "斜面平台瓦",),
        related=("mechanical/M-3313", "mechanical/M-3312", "mechanical/M-3401",),
    ),
    PlannedCalculation(
        id="mechanical/M-3312",
        name="Thrust bearing with tilting sector pads",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tilt, film thickness or load, pressure, stiffness, friction, oil flow and temperature rise of a thrust bearing with flat sector pads that tilt freely on point pivots."
        ),
        methods=("Numerical solution of the Reynolds equation on sector pads that tilt freely",),
        keywords=("tilting pad thrust bearing", "Michell bearing", "Kingsbury bearing", "pivoted pad", "sector pad", "hydrodynamic thrust bearing", "ISO 12130", "DIN 31654", "Reynolds equation", "可倾瓦推力轴承", "米切尔轴承", "扇形瓦", "支点位置",),
        related=("mechanical/M-3311", "mechanical/M-3313", "mechanical/M-3404",),
    ),
    PlannedCalculation(
        id="mechanical/M-3402",
        name="Hydrostatic journal bearing",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shaft position, recess pressures, oil flow, power, and stiffness and damping of a journal bearing with recesses that are fed through capillaries or orifices, at rest or turning, from a numerical solution of the Reynolds equation."
        ),
        methods=("Numerical solution of the Reynolds equation with recesses, capillaries and orifices",),
        keywords=("hydrostatic journal bearing", "hybrid journal bearing", "externally pressurized bearing", "multi-recess bearing", "capillary", "orifice", "pressure ratio", "machine tool spindle bearing", "ISO 12167", "ISO 12168", "静压径向轴承", "动静压轴承", "油腔", "节流器", "液体静压主轴",),
        related=("mechanical/M-3401", "mechanical/M-3403", "mechanical/M-3309", "mechanical/M-3310",),
    ),
    PlannedCalculation(
        id="mechanical/M-4401",
        name="Gear scuffing, flash temperature method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Flash temperature along the path of contact of a spur or helical gear pair, contact temperature of the teeth, and the probability of scuffing."
        ),
        methods=("Flash temperature method, as in ISO/TS 6336-20 and AGMA 925",),
        keywords=("scuffing", "scoring", "flash temperature", "contact temperature", "Blok", "AGMA 925", "ISO/TS 6336-20", "tip relief", "load sharing factor", "scuffing probability", "齿轮胶合", "闪温法", "接触温度", "胶合概率",),
        related=("mechanical/M-1419", "mechanical/M-4404", "mechanical/M-4208", "mechanical/M-4407",),
    ),
    PlannedCalculation(
        id="mechanical/M-6315",
        name="Conveyor chain and sprocket dimensions (ISO 1977, M20 to M900 and MC28 to MC224)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tensile strength, link and attachment dimensions of solid and hollow pin conveyor chains, with preferred pitches, test length and the complete sprocket: pitch, tip and root circles, tooth width, pressure angle and run-out."
        ),
        methods=("ISO 1977:2000 (as IS 15530:2004), tables of conveyor chains",),
        keywords=("conveyor chain dimensions", "ISO 1977", "M112 conveyor chain", "hollow pin chain", "conveyor chain sprocket", "K attachment chain", "flanged roller chain", "conveyor chain breaking load", "输送链尺寸", "输送链链轮", "空心销轴输送链", "GB/T 8350", "输送链 K 型附件",),
        related=("mechanical/M-6313", "mechanical/M-6301", "mechanical/M-6302",),
    ),
    PlannedCalculation(
        id="mechanical/M-6409",
        name="Minimum breaking force and mass of steel wire ropes (IS 2266)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Minimum breaking force, aggregate force of the wires and mass per metre of 23 rope constructions with fibre or steel core in the grades 1570, 1770 and 1960; also selects the smallest rope for a pull and a safety factor."
        ),
        methods=("IS 2266:2002, tables of 23 rope constructions",),
        keywords=("wire rope breaking force", "wire rope breaking load table", "6x36 wire rope strength", "6x19 rope", "non-rotating rope 18x7", "wire rope weight per metre", "steel core rope IWRC", "wire rope selection", "钢丝绳破断力", "钢丝绳重量", "钢丝绳规格表", "钢芯钢丝绳", "纤维芯钢丝绳",),
        related=("mechanical/M-6401", "mechanical/M-6402", "mechanical/M-6403", "mechanical/M-6410",),
    ),
    PlannedCalculation(
        id="mechanical/M-6410",
        name="Lifting hook with shank: capacity, dimensions and proof load (IS 15560)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest point hook with shank for a load and steel grade L, M, S or T from 0.063 to 160 t, with its limiting dimensions, proof load, breaking test load and stress in the shank."
        ),
        methods=("IS 15560:2005 with amendment 1, table of point hooks with shank",),
        keywords=("crane hook selection", "lifting hook capacity", "shank hook dimensions", "point hook", "hook proof load", "crane hook throat opening", "grade T hook", "吊钩选型", "起重吊钩尺寸", "直柄吊钩", "吊钩试验载荷", "吊钩开口度",),
        related=("mechanical/M-6409", "mechanical/M-6411", "mechanical/M-6401",),
    ),
    PlannedCalculation(
        id="mechanical/M-6411",
        name="Lifting eyebolt with collar: capacity and dimensions (IS 4190)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Selects or checks forged collar eyebolts M8 to M100 for a straight lift with one eyebolt or an inclined lift with a pair, with forces, proof and breaking force and dimensions."
        ),
        methods=("IS 4190:1984, tables of collar eyebolts",),
        keywords=("eyebolt capacity", "lifting eye bolt", "eye bolt working load limit", "collar eyebolt dimensions", "eyebolt angular load", "sling angle eyebolt", "吊环螺钉", "吊环螺钉承载", "吊环尺寸", "吊环螺栓选型", "斜拉吊环",),
        related=("mechanical/M-6410", "mechanical/M-6409",),
    ),
    PlannedCalculation(
        id="mechanical/M-8206",
        name="Rotary shaft lip seal size, shaft and housing dimensions (ISO 16589-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Housing bore, width and tolerances of the standard lip seal for a shaft of 6 to 480 mm, with the lead-in chamfers, bore depth, corner radius and interference in the housing."
        ),
        methods=("ISO 16589-1:2001 (as IS 15545-1:2004), tables of rotary shaft lip seals",),
        keywords=("rotary shaft seal dimensions", "oil seal size", "lip seal housing bore", "radial shaft seal", "ISO 6194", "DIN 3760", "PTFE lip seal", "shaft seal lead-in chamfer", "油封尺寸", "旋转轴唇形密封圈", "油封安装孔", "骨架油封", "GB/T 13871",),
        related=("mechanical/M-8207", "mechanical/M-8201", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/L-3101",
        name="Wind pressure on the walls of a building (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients of the side walls (zones A, B, C), the windward wall (D) and the leeward wall (E) of a building with rectangular plan after EN 1991-1-4 Table 7.1, for any h/d and loaded area, with the lengths of the zones and the pressures."
        ),
        methods=("EN 1991-1-4 Table 7.1, zones A to E",),
        keywords=("EN 1991-1-4 Table 7.1", "vertical walls cpe", "wall zones A B C D E", "cpe,10 cpe,1 walls", "windward leeward wall coefficient", "欧标墙面风压", "墙面外压系数", "侧墙风吸力分区",),
        related=("mechanical/L-3102", "mechanical/L-3111", "mechanical/L-3009", "mechanical/L-3103",),
    ),
    PlannedCalculation(
        id="mechanical/L-3103",
        name="Wind pressure on a flat roof (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients of zones F, G, H and I of a flat roof (pitch below 5°) after EN 1991-1-4 Table 7.2, with sharp eaves, parapets, curved eaves or mansard eaves, the size of the zones and the largest suction."
        ),
        methods=("EN 1991-1-4 Table 7.2",),
        keywords=("EN 1991-1-4 Table 7.2", "flat roof cpe", "roof zones F G H I", "parapet wind suction", "curved eaves", "mansard eaves", "欧标平屋面风压", "平屋面外压系数", "女儿墙屋面风吸力",),
        related=("mechanical/L-3101", "mechanical/L-3102", "mechanical/L-3202", "mechanical/L-3105",),
    ),
    PlannedCalculation(
        id="mechanical/L-3104",
        name="Wind pressure on a monopitch roof (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients of all zones of a monopitch roof from 5° to 75° after EN 1991-1-4 Tables 7.3a and 7.3b, for wind on the low eave, on the high eave or along the eaves, with the size of the zones and the largest suction and pressure."
        ),
        methods=("EN 1991-1-4 Tables 7.3a and 7.3b",),
        keywords=("EN 1991-1-4 Table 7.3a", "monopitch roof cpe", "single slope roof wind", "roof zones F G H", "low eave high eave", "欧标单坡屋面风压", "单坡屋面外压系数",),
        related=("mechanical/L-3101", "mechanical/L-3103", "mechanical/L-3105", "mechanical/L-3102",),
    ),
    PlannedCalculation(
        id="mechanical/L-3105",
        name="Wind pressure on a duopitch roof (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients of zones F to J of a duopitch roof after EN 1991-1-4 Tables 7.4a and 7.4b, for ridge roofs from 5° to 75° and trough roofs from −5° to −45°, with wind across or along the ridge, the size of the zones and the largest suction and pressure."
        ),
        methods=("EN 1991-1-4 Tables 7.4a and 7.4b",),
        keywords=("EN 1991-1-4 Table 7.4a", "duopitch roof cpe", "gable roof wind Eurocode", "trough roof", "roof zones F G H I J", "欧标双坡屋面风压", "双坡屋面外压系数", "屋脊风吸力",),
        related=("mechanical/L-3101", "mechanical/L-3103", "mechanical/L-3106", "mechanical/L-3107",),
    ),
    PlannedCalculation(
        id="mechanical/L-3106",
        name="Wind pressure on a hipped roof (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients of zones F to N of a hipped roof from 5° to 75° after EN 1991-1-4 Table 7.5, for wind on the long side or on the hip end, with the size of the zones and the largest suction and pressure."
        ),
        methods=("EN 1991-1-4 Table 7.5",),
        keywords=("EN 1991-1-4 Table 7.5", "hipped roof cpe", "hip roof wind Eurocode", "roof zones F to N", "欧标四坡屋面风压", "四坡屋面外压系数",),
        related=("mechanical/L-3101", "mechanical/L-3103", "mechanical/L-3105", "mechanical/L-3102",),
    ),
    PlannedCalculation(
        id="mechanical/L-3201",
        name="Wind on an open canopy roof (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Overall force coefficients and net pressure coefficients of monopitch and duopitch canopies without walls after EN 1991-1-4 Tables 7.6 to 7.8, for any roof angle, blockage below the roof and bay of a multibay canopy, with the zones, the place of the resultant and the forces."
        ),
        methods=("EN 1991-1-4 Tables 7.6 to 7.8",),
        keywords=("EN 1991-1-4 Table 7.6", "canopy roof wind load", "free roof Eurocode", "petrol station canopy", "blockage", "multibay canopy", "欧标雨篷风荷载", "开敞雨篷", "加油站罩棚风荷载",),
        related=("mechanical/L-3005", "mechanical/L-3204", "mechanical/L-3105", "mechanical/L-3103",),
    ),
    PlannedCalculation(
        id="mechanical/L-3202",
        name="Wind on free-standing walls, fences and parapets (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net pressure coefficients of zones A to D of a free-standing wall or parapet after EN 1991-1-4 Table 7.9, by length, solidity and return corner, with the shelter factor of an upwind wall, the zone lengths, the force and the moment at the base."
        ),
        methods=("EN 1991-1-4 Table 7.9 with the shelter factor",),
        keywords=("EN 1991-1-4 Table 7.9", "free-standing wall wind load", "boundary wall", "fence wind load", "parapet net pressure", "shelter factor", "欧标围墙风荷载", "独立墙净压系数", "女儿墙风荷载", "围墙遮挡系数",),
        related=("mechanical/L-3203", "mechanical/L-3103", "mechanical/L-3005", "mechanical/L-3009",),
    ),
    PlannedCalculation(
        id="mechanical/L-3207",
        name="Wind force on polygonal poles and columns (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Force coefficient of members with a regular polygonal section of 5 to 18 sides after EN 1991-1-4 Table 7.11, by Reynolds number, corner radius and surface, and the wind load per metre."
        ),
        methods=("EN 1991-1-4 Table 7.11",),
        keywords=("EN 1991-1-4 Table 7.11", "polygonal section force coefficient", "octagonal pole wind load", "dodecagonal mast", "lighting column", "欧标多边形截面力系数", "八边形杆风荷载", "多棱锥形杆", "路灯杆",),
        related=("mechanical/L-3208", "mechanical/L-3213", "mechanical/L-3004", "mechanical/L-3206",),
    ),
    PlannedCalculation(
        id="mechanical/L-3302",
        name="Structural factor c_s c_d, procedure 1 (EN 1991-1-4 Annex B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Structural factor c_s c_d of buildings, chimneys and towers after EN 1991-1-4 6.3 with Annex B: turbulent length scale, spectrum, background and resonance response, peak factor, and the size and dynamic factors on their own."
        ),
        methods=("EN 1991-1-4 Annex B",),
        keywords=("EN 1991-1-4 Annex B", "structural factor cscd", "size factor cs", "dynamic factor cd", "background response", "resonance response", "欧标结构系数cscd", "欧标风振系数", "附录B方法1",),
        related=("mechanical/L-3303", "mechanical/L-3301", "mechanical/L-3304", "mechanical/L-3305",),
    ),
    PlannedCalculation(
        id="mechanical/L-3303",
        name="Structural factor c_s c_d, procedure 2 (EN 1991-1-4 Annex C)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Structural factor c_s c_d after EN 1991-1-4 6.3 with Annex C, which takes the mode shape over the height and the width into account: background and resonance response, size reduction, peak factor, and the size and dynamic factors on their own."
        ),
        methods=("EN 1991-1-4 Annex C",),
        keywords=("EN 1991-1-4 Annex C", "structural factor cscd procedure 2", "size reduction function", "mode shape constants", "chimney dynamic factor", "欧标结构系数方法2", "附录C风振", "振型影响cscd",),
        related=("mechanical/L-3302", "mechanical/L-3301", "mechanical/L-3305", "mechanical/L-3306",),
    ),
    PlannedCalculation(
        id="mechanical/L-3307",
        name="Vortex-induced amplitude of chimneys and masts, approach 2 (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest cross-wind displacement of a circular or square chimney or mast in vortex resonance after the spectral approach 2 of EN 1991-1-4 E.1.5.3, with the critical velocity, the Scruton number, the peak factor and the inertia force at the top."
        ),
        methods=("EN 1991-1-4 E.1.5.3, approach 2",),
        keywords=("EN 1991-1-4 E.1.5.3", "vortex shedding amplitude", "approach 2", "aerodynamic damping Ka", "Scruton number", "lock-in", "chimney cross-wind vibration", "涡激共振振幅方法2", "烟囱横风向振动", "锁定效应",),
        related=("mechanical/L-3306", "mechanical/V-6307", "mechanical/L-3308", "mechanical/L-3305",),
    ),
    PlannedCalculation(
        id="mechanical/L-4202",
        name="Mode shape coefficients of towers and tall buildings (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Approximate mode shape coefficients φ(z) of modes 1 to 4 of towers and of tall buildings, and of the first mode of tapered towers, after GB 50009-2012 Tables G.0.2 to G.0.4, at any height."
        ),
        methods=("GB 50009-2012 Appendix G",),
        keywords=("GB 50009 Appendix G", "mode shape coefficient", "Table G.0.3", "tapered tower mode shape", "振型系数", "附录G振型系数", "高层建筑振型系数", "高耸结构振型系数",),
        related=("mechanical/L-4201", "mechanical/L-4204", "mechanical/L-4205", "mechanical/L-9004",),
    ),
    PlannedCalculation(
        id="mechanical/L-4206",
        name="Cross-wind load of rectangular tall buildings (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Equivalent static cross-wind load w_Lk of rectangular tall buildings at any height after GB 50009-2012 H.2, with the generalised force spectrum from the expressions of the commentary, the aerodynamic damping and the factors for chamfered or recessed corners."
        ),
        methods=("GB 50009-2012 Appendix H.2",),
        keywords=("GB 50009 Appendix H", "cross-wind load tall building", "across-wind response", "force spectrum S_FL", "chamfered corners", "横风向风振", "矩形截面高层建筑横风向", "横风向等效风荷载", "削角凹角修正",),
        related=("mechanical/L-4207", "mechanical/L-4208", "mechanical/L-4209", "mechanical/L-4205",),
    ),
    PlannedCalculation(
        id="mechanical/L-4207",
        name="Torsional wind load of rectangular tall buildings (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Equivalent static torsional wind load w_Tk of rectangular tall buildings at any height after GB 50009-2012 H.3 and the torque per metre of height, with the reduced frequency at which the energy factor is read from Figure H.3.4."
        ),
        methods=("GB 50009-2012 Appendix H.3",),
        keywords=("GB 50009 Appendix H.3", "torsional wind load", "wind torque tall building", "torsional vibration", "扭转风振", "扭转风振等效风荷载", "风致扭矩", "高层建筑扭转风荷载",),
        related=("mechanical/L-4206", "mechanical/L-4208", "mechanical/L-4201", "mechanical/L-4204",),
    ),
    PlannedCalculation(
        id="mechanical/L-4211",
        name="Wind loads of a whole building floor by floor (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Along-wind loads of a tall building in one run after GB 50009-2012 chapter 8: vibration factor β_z with the mode shape of Appendix G, load w_k and force at every floor, storey shear, base shear and overturning moment."
        ),
        methods=("GB 50009-2012 Clauses 8.1 to 8.4, floor by floor",),
        keywords=("GB 50009 building wind load", "storey wind forces", "base shear wind China", "overturning moment wind", "整栋建筑风荷载", "楼层风力", "风荷载基底剪力", "风荷载倾覆力矩", "风荷载成套计算",),
        related=("mechanical/L-4201", "mechanical/L-4005", "mechanical/L-4204", "mechanical/L-4206",),
    ),
    PlannedCalculation(
        id="mechanical/L-8115",
        name="Base shear method from site data to storey drifts (GB 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete base shear method of GB/T 50011-2010 for the frequent earthquake: α_max and T_g from the site data, period from the storey stiffnesses or given, storey forces and shears with the least shear of GB 55002, overturning moment, roof displacement and largest storey drift."
        ),
        methods=("GB 50011-2010 Clauses 5.1, 5.2 and 5.5",),
        keywords=("GB 50011 base shear method", "Chinese seismic design set", "storey shear", "storey drift", "minimum shear coefficient", "底部剪力法成套计算", "底部剪力法全流程", "楼层地震剪力", "剪重比调整", "弹性层间位移角",),
        related=("mechanical/L-8101", "mechanical/L-8103", "mechanical/L-8109", "mechanical/L-9004",),
    ),
    PlannedCalculation(
        id="mechanical/L-9004",
        name="Periods and modes of a multi-storey shear building",
        tier="cloud",
        availability="hosted",
        summary=(
            "Natural periods, mode shapes, participation factors and effective modal masses of a building modelled as storey masses on storey springs, for up to 60 storeys, with the number of modes that collect 90 % of the mass."
        ),
        methods=("Eigenvalue solution of the shear building model (CalcBasis derivation)",),
        keywords=("shear building model", "natural period multi-storey", "mode shapes eigenvalue", "modal mass participation", "storey stiffness", "多层剪切模型周期", "振型计算", "振型参与质量系数", "层刚度模型", "自振周期",),
        related=("mechanical/L-9001", "mechanical/L-9003", "mechanical/L-9010", "mechanical/L-8115",),
    ),
    PlannedCalculation(
        id="mechanical/L-9007",
        name="Response spectrum value from an accelerogram (Newmark)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest displacement, velocity and acceleration of a damped single-mass oscillator under a recorded ground acceleration, integrated with the Newmark average acceleration method: one point of the elastic response spectrum, with the pseudo values and the amplification."
        ),
        methods=("Newmark average acceleration method",),
        keywords=("elastic response spectrum", "Newmark method", "accelerogram", "time history SDOF", "spectral acceleration from record", "pseudo acceleration", "弹性反应谱", "地震波反应谱", "Newmark法", "加速度时程",),
        related=("mechanical/L-9001", "mechanical/L-9008", "mechanical/L-8117", "mechanical/L-9004",),
    ),
    PlannedCalculation(
        id="mechanical/L-1201",
        name="Floor live loads by occupancy or use (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least uniform live load L_0 and least concentrated live load for 61 occupancies and uses after ASCE 7-02 Table 4-1, with the area of the concentrated load."
        ),
        methods=("ASCE 7-02 Table 4-1",),
        keywords=("ASCE 7-02", "Table 4-1", "minimum uniform live load", "concentrated live load", "office live load psf", "garage live load", "occupancy or use", "美标楼面活荷载", "均布活荷载", "集中活荷载",),
        related=("mechanical/L-1205", "mechanical/L-1208", "mechanical/L-1202", "mechanical/L-1203",),
    ),
    PlannedCalculation(
        id="mechanical/L-1203",
        name="Floor live loads by use of the building (GB 55001)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least characteristic floor live load and its combination, frequent and quasi-permanent factors by use of the room, for civil buildings, car parks, fire lanes and light industry, after GB 55001-2021 Tables 4.2.2, 4.2.3 and 4.2.7."
        ),
        methods=("GB 55001-2021 Tables 4.2.2, 4.2.3 and 4.2.7",),
        keywords=("GB 55001 Table 4.2.2", "GB 50009 Table 5.1.1", "floor live load", "car park live load", "fire truck live load", "楼面活荷载标准值", "民用建筑楼面均布活荷载", "消防车活荷载", "停车库活荷载", "准永久值系数",),
        related=("mechanical/L-1207", "mechanical/L-1209", "mechanical/L-1204", "mechanical/L-1202",),
    ),
    PlannedCalculation(
        id="mechanical/L-2106",
        name="Wind pressures on low-rise buildings by zone, main frame (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients GC_pf and pressures of the ten zones of a low-rise building (mean roof height up to 60 ft) after ASCE 7-02 Figure 6-10, with the end zone width and the largest net wall pressure and roof suction."
        ),
        methods=("ASCE 7-02 Figure 6-10",),
        keywords=("ASCE 7-02", "low-rise building wind", "GCpf", "envelope procedure", "Figure 6-10", "MWFRS low-rise", "end zone 2a", "美标低矮房屋风荷载", "包络法", "门式刚架风压",),
        related=("mechanical/L-2110", "mechanical/L-2101", "mechanical/L-2007", "mechanical/L-2012", "mechanical/L-2108",),
    ),
    PlannedCalculation(
        id="mechanical/L-2110",
        name="Total wind forces on a low-rise gable building (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Base shear in both directions, roof uplift, torsional moment and load per metre on the main frames of a low-rise building with a gable or flat roof, worked in one pass after ASCE 7-02 Figure 6-10 with end zones and least loads."
        ),
        methods=("ASCE 7-02 Figure 6-10, summed over the surfaces",),
        keywords=("ASCE 7-02", "low-rise building base shear", "wind force gable building", "metal building wind load", "roof uplift total", "torsional load case", "envelope procedure", "美标低矮房屋", "整栋风荷载", "基底剪力",),
        related=("mechanical/L-2106", "mechanical/L-2108", "mechanical/L-2101", "mechanical/L-2007", "mechanical/L-2105",),
    ),
    PlannedCalculation(
        id="mechanical/L-2302",
        name="Wind force on chimneys, tanks and rooftop equipment (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Force coefficient C_f of round, square, hexagonal and octagonal chimneys, tanks, rooftop equipment and similar structures after ASCE 7-02 Figure 6-19, and the wind force on the whole structure or on a part of it."
        ),
        methods=("ASCE 7-02 Figure 6-19",),
        keywords=("ASCE 7-02", "force coefficient Cf", "chimney wind load", "tank wind load", "rooftop equipment wind", "stack wind force", "Figure 6-19", "美标烟囱风荷载", "储罐风荷载", "屋顶设备风力",),
        related=("mechanical/L-2007", "mechanical/L-2008", "mechanical/L-2303", "mechanical/L-2304", "mechanical/L-3208",),
    ),
    PlannedCalculation(
        id="mechanical/L-2303",
        name="Wind force on open signs and lattice frameworks (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Force coefficient C_f of open signs and single plane lattice frames with flat-sided or round members after ASCE 7-02 Figure 6-21, and the wind force on the solid area."
        ),
        methods=("ASCE 7-02 Figure 6-21",),
        keywords=("ASCE 7-02", "open sign wind load", "lattice framework wind", "solidity ratio", "force coefficient Cf", "Figure 6-21", "round members", "美标风荷载", "格构框架风力", "开敞标志牌",),
        related=("mechanical/L-2301", "mechanical/L-2302", "mechanical/L-2304", "mechanical/L-2007",),
    ),
    PlannedCalculation(
        id="mechanical/L-4101",
        name="Shape coefficients of open roofs, canopies, domes, cables and walls (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wind shape coefficients μs of open and partly open duopitch buildings, canopies on columns, domes, stay cables, free-standing walls and section bars after GB 50009-2012 Table 8.3.1, items 26 to 29, 32, 34, 36, 39."
        ),
        methods=("GB 50009-2012 Table 8.3.1, items 26 to 29, 32, 34, 36 and 39",),
        keywords=("GB 50009 Table 8.3.1", "open building wind coefficient", "canopy shape coefficient", "dome wind coefficient", "stay cable wind", "风荷载体型系数", "开敞式屋面体型系数", "雨棚体型系数", "旋转壳顶", "拉索体型系数", "围墙体型系数",),
        related=("mechanical/L-4005", "mechanical/L-4102", "mechanical/L-4104", "mechanical/L-4109",),
    ),
    PlannedCalculation(
        id="mechanical/L-4102",
        name="Shape coefficients of enclosed buildings by roof type (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wind shape coefficients μs of the walls and roof of enclosed duopitch, monopitch, stepped, arched, monitor, two-span, parapet and sunken-skylight buildings after GB 50009-2012 Table 8.3.1, items 1 to 8, 15 and 18."
        ),
        methods=("GB 50009-2012 Table 8.3.1, items 1 to 8, 15 and 18",),
        keywords=("GB 50009 Table 8.3.1", "shape coefficient", "enclosed duopitch roof wind", "arched roof wind coefficient", "风荷载体型系数", "封闭式双坡屋面", "拱形屋面体型系数", "单坡屋面体型系数", "带天窗屋面",),
        related=("mechanical/L-4005", "mechanical/L-4101", "mechanical/L-4103", "mechanical/L-4109",),
    ),
    PlannedCalculation(
        id="mechanical/L-4103",
        name="Shape coefficients of tall buildings by plan (GB 50009, JGJ 3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wind shape coefficients of each face of tall buildings with rectangular, polygonal, Y, L, U, cross and cut triangle plans after GB 50009-2012 Table 8.3.1 items 30 and 31, and the overall coefficient of JGJ 3-2010 4.2.3."
        ),
        methods=("GB 50009-2012 Table 8.3.1, items 30 and 31; JGJ 3-2010 4.2.3",),
        keywords=("GB 50009 Table 8.3.1", "JGJ 3 4.2.3", "tall building shape coefficient", "Y-shaped plan wind", "高层建筑体型系数", "矩形高层体型系数", "Y形平面体型系数", "L形平面体型系数", "十字形平面体型系数", "正多边形体型系数",),
        related=("mechanical/L-4005", "mechanical/L-4102", "mechanical/L-4206", "mechanical/L-4211",),
    ),
    PlannedCalculation(
        id="mechanical/L-4104",
        name="Shape coefficients of circular structures and pipes (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Overall and local wind shape coefficients of chimneys, towers, tanks and overhead pipes with a circular section, from μz·w0·d², surface roughness and slenderness, after GB 50009-2012 Table 8.3.1 items 37 and 38, with the force per metre."
        ),
        methods=("GB 50009-2012 Table 8.3.1, items 37 and 38",),
        keywords=("GB 50009 Table 8.3.1", "circular section wind coefficient", "chimney shape coefficient", "overhead pipe wind load", "two pipes in tandem wind", "圆截面构筑物体型系数", "烟囱体型系数", "架空管道体型系数", "管道风荷载",),
        related=("mechanical/L-4005", "mechanical/L-4105", "mechanical/L-4205", "mechanical/L-4409",),
    ),
    PlannedCalculation(
        id="mechanical/L-4105",
        name="Shape coefficients of trusses and lattice towers (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wind shape coefficients of single and parallel trusses and of square and triangular lattice towers from the solidity ratio, with angle or round members, after GB 50009-2012 Table 8.3.1 items 33 and 35, and the wind force."
        ),
        methods=("GB 50009-2012 Table 8.3.1, items 33 and 35",),
        keywords=("GB 50009 Table 8.3.1", "truss wind coefficient", "lattice tower shape coefficient", "solidity ratio shielding factor", "parallel trusses wind", "桁架体型系数", "塔架体型系数", "挡风系数", "平行桁架", "角钢塔架",),
        related=("mechanical/L-4005", "mechanical/L-4101", "mechanical/L-4104", "mechanical/L-4210",),
    ),
    PlannedCalculation(
        id="mechanical/L-5201",
        name="Basic wind pressure, snow pressure and air temperature by Chinese city (GB 50009)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Climate data of 667 cities and stations of GB 50009-2012 Table E.5: basic wind pressure and basic snow pressure for a return period of 10 to 100 years, highest and lowest basic air temperature, altitude, and the quasi-permanent factor of the snow load."
        ),
        methods=("GB 50009-2012 Table E.5 and E.3.4",),
        keywords=("GB 50009 Table E.5", "GB 50009 appendix E", "basic wind pressure by city", "basic snow pressure by city", "basic air temperature by city", "Chinese city wind pressure", "全国各城市风压雪压", "基本风压查询", "基本雪压查询", "基本气温查询", "重现期换算", "雪荷载准永久值系数分区",),
        related=("mechanical/L-4001", "mechanical/L-4005", "mechanical/L-5202", "mechanical/L-5402",),
    ),
    PlannedCalculation(
        id="mechanical/L-6003",
        name="Site coefficients F_a and F_v with S_DS and S_D1 (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Site coefficients F_a and F_v from the site class and the mapped accelerations after ASCE 7-02 Tables 9.4.1.2.4a and b, with straight-line interpolation, and the design spectral accelerations S_DS and S_D1."
        ),
        methods=("ASCE 7-02 Tables 9.4.1.2.4a and 9.4.1.2.4b",),
        keywords=("ASCE 7-02", "site coefficient Fa", "site coefficient Fv", "Table 9.4.1.2.4a", "site class", "SDS SD1", "SMS SM1", "美标场地系数", "场地类别", "设计谱加速度",),
        related=("mechanical/L-6001", "mechanical/L-6004", "mechanical/L-6005", "mechanical/L-6008",),
    ),
    PlannedCalculation(
        id="mechanical/L-6101",
        name="Seismic system factors R, Ω_0, C_d and height limits (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Response modification factor R, overstrength factor Ω_0, deflection amplification factor C_d and height limit of 72 seismic force-resisting systems after ASCE 7-02 Table 9.5.2.2, for the Seismic Design Category."
        ),
        methods=("ASCE 7-02 Table 9.5.2.2",),
        keywords=("ASCE 7-02", "response modification factor R", "overstrength factor", "deflection amplification factor Cd", "Table 9.5.2.2", "seismic force resisting system", "building height limit", "美标结构体系系数", "反应修正系数", "高度限制",),
        related=("mechanical/L-6104", "mechanical/L-6112", "mechanical/L-6109", "mechanical/L-6401", "mechanical/L-6008",),
    ),
    PlannedCalculation(
        id="mechanical/L-6112",
        name="Equivalent lateral force procedure, complete (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete equivalent lateral force procedure of ASCE 7-02 9.5.5: period with its upper limit, base shear, forces and shears of the storeys, overturning moment, design drifts with C_d and the P-delta check in one run."
        ),
        methods=("ASCE 7-02 Section 9.5.5",),
        keywords=("ASCE 7-02 equivalent lateral force procedure", "ELF complete building", "seismic storey forces and drifts", "P-delta stability", "allowable story drift", "美标等效侧力法成套计算", "美标地震全流程", "美标层间位移",),
        related=("mechanical/L-6103", "mechanical/L-6104", "mechanical/L-6106", "mechanical/L-6110",),
    ),
    PlannedCalculation(
        id="mechanical/L-6214",
        name="Modal analysis procedure on a storey model (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete modal analysis procedure of ASCE 7-02 9.5.6 in one direction: modes from the storey table, C_sm of every mode, storey shears, moment and drifts by SRSS or CQC, scaling to 85 % of the equivalent lateral force base shear and the P-delta check."
        ),
        methods=("ASCE 7-02 Section 9.5.6",),
        keywords=("ASCE 7-02 modal analysis procedure", "modal response spectrum analysis", "85 percent base shear scaling", "modal seismic design coefficient Csm", "90 percent mass participation", "美标振型分解反应谱", "美标多振型分析", "85% 基底剪力调整",),
        related=("mechanical/L-6005", "mechanical/L-6112", "mechanical/L-9004", "mechanical/L-9010",),
    ),
    PlannedCalculation(
        id="mechanical/L-6305",
        name="Seismic factors a_p and R_p of mechanical and electrical equipment (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Component amplification factor a_p and response modification factor R_p of mechanical and electrical equipment, piping, ducts and machinery after ASCE 7-02 Table 9.6.3.2, and on request the seismic design force."
        ),
        methods=("ASCE 7-02 Table 9.6.3.2",),
        keywords=("ASCE 7-02", "component amplification factor ap", "component response modification factor Rp", "Table 9.6.3.2", "equipment seismic factors", "piping seismic Rp", "cable tray seismic", "美标设备抗震系数", "机电设备", "管道抗震",),
        related=("mechanical/L-6301", "mechanical/L-6306", "mechanical/L-6310", "mechanical/L-6004",),
    ),
    PlannedCalculation(
        id="mechanical/L-6306",
        name="Seismic factors a_p and R_p of architectural components (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Component amplification factor a_p and response modification factor R_p of partitions, parapets, cladding, ceilings, access floors and other architectural components after ASCE 7-02 Table 9.6.2.2, and on request the seismic force."
        ),
        methods=("ASCE 7-02 Table 9.6.2.2",),
        keywords=("ASCE 7-02", "component amplification factor ap", "component response modification factor Rp", "Table 9.6.2.2", "parapet seismic", "curtain wall seismic", "ceiling seismic", "美标非结构构件系数", "隔墙女儿墙抗震", "吊顶幕墙",),
        related=("mechanical/L-6301", "mechanical/L-6305", "mechanical/L-6310", "mechanical/L-6004",),
    ),
    PlannedCalculation(
        id="mechanical/L-6401",
        name="Seismic factors R, Ω_0 and C_d of nonbuilding structures (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Response modification factor R, overstrength factor Ω_0, deflection amplification factor C_d and height limit of tanks, vessels, stacks, towers, racks, signs and other nonbuilding structures after ASCE 7-02 Table 9.14.5.1.1."
        ),
        methods=("ASCE 7-02 Table 9.14.5.1.1",),
        keywords=("ASCE 7-02", "nonbuilding structure R factor", "tank seismic response factor", "chimney seismic R", "storage rack seismic", "Table 9.14.5.1.1", "cooling tower seismic", "美标非建筑结构", "储罐抗震系数", "烟囱塔架反应修正系数",),
        related=("mechanical/L-6402", "mechanical/L-6101", "mechanical/L-6404", "mechanical/L-6407", "mechanical/L-6305",),
    ),
    PlannedCalculation(
        id="mechanical/L-7113",
        name="Modal response spectrum analysis on a storey model (EN 1998-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete modal response spectrum analysis of EN 1998-1 4.3.3.3 for a building in one direction: modes from the storey table, design spectrum with q, storey shears, base moment and displacements by SRSS or CQC, the 90 % mass rule, second-order effects and damage limitation."
        ),
        methods=("EN 1998-1 4.3.3.3",),
        keywords=("EN 1998-1 modal response spectrum analysis", "Eurocode 8 modal analysis", "90 % effective modal mass", "SRSS CQC Eurocode", "multi-mode seismic analysis", "欧标振型分解反应谱", "欧标多振型地震分析", "有效振型质量 90%",),
        related=("mechanical/L-7006", "mechanical/L-7116", "mechanical/L-9004", "mechanical/L-9010",),
    ),
    PlannedCalculation(
        id="mechanical/L-7114",
        name="Target displacement of a pushover analysis, N2 method (EN 1998-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Target displacement of the control point of a pushover analysis by EN 1998-1 Annex B: equivalent single mass, elastic-perfectly plastic curve of equal energy, its period, and the displacement demand of the elastic spectrum for short and long periods."
        ),
        methods=("EN 1998-1 Annex B",),
        keywords=("pushover target displacement", "N2 method", "EN 1998-1 Annex B", "nonlinear static analysis", "capacity curve bilinear", "equivalent SDOF", "推覆分析目标位移", "静力弹塑性分析", "能力曲线", "等效单自由度",),
        related=("mechanical/L-7004", "mechanical/L-7113", "mechanical/L-8110",),
    ),
    PlannedCalculation(
        id="mechanical/L-7116",
        name="Lateral force method from ground data to storey drifts (EN 1998-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete lateral force method of EN 1998-1 4.3.3.2: period from the storey table or given, design spectrum, base shear with λ, storey forces and shears, overturning moment, design drifts, second-order effects and damage limitation in one run."
        ),
        methods=("EN 1998-1 4.3.3.2 and 4.4",),
        keywords=("EN 1998-1 lateral force method set", "Eurocode 8 equivalent static analysis", "seismic storey forces and drifts", "complete Eurocode 8 building check", "欧标侧向力法成套计算", "欧标底部剪力全流程", "欧标层间位移验算",),
        related=("mechanical/L-7104", "mechanical/L-7105", "mechanical/L-7110", "mechanical/L-7111",),
    ),
    PlannedCalculation(
        id="mechanical/L-8001",
        name="Seismic intensity, design acceleration and earthquake group by Chinese town (GB 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fortification intensity, design basic acceleration and design earthquake group of 2884 Chinese counties, districts and towns after GB/T 50011-2010 Appendix A, with the largest seismic influence coefficients and the characteristic period of the site class."
        ),
        methods=("GB/T 50011-2010 Appendix A",),
        keywords=("GB 50011 Appendix A", "seismic fortification intensity by city", "design basic acceleration by city", "design earthquake group", "Chinese city seismic intensity", "抗震设防烈度查询", "全国主要城镇抗震设防烈度", "设计基本地震加速度", "设计地震分组", "地震分组查询",),
        related=("mechanical/L-8002", "mechanical/L-8003", "mechanical/L-8004", "mechanical/L-8101", "mechanical/L-8116",),
    ),
    PlannedCalculation(
        id="mechanical/L-8110",
        name="Elastoplastic storey drift in the rare earthquake (GB 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Simplified check of a reinforced concrete frame of up to 12 storeys in the rare earthquake by GB/T 50011-2010 5.5.4: elastic storey shears, yield strength coefficients, weak storeys, increase factor η_p and the elastoplastic drift against 1/50."
        ),
        methods=("GB/T 50011-2010 5.5.4",),
        keywords=("elastoplastic storey drift", "rare earthquake deformation check", "yield strength coefficient", "weak storey", "GB 50011 5.5.4", "弹塑性层间位移", "罕遇地震变形验算", "楼层屈服强度系数", "薄弱层验算", "大震不倒",),
        related=("mechanical/L-8109", "mechanical/L-8113", "mechanical/L-9004",),
    ),
    PlannedCalculation(
        id="mechanical/L-8113",
        name="Modal response spectrum method on a storey model (GB 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete modal response spectrum method of GB/T 50011-2010 5.2.2 for the frequent earthquake: modes from the storey table, α of every mode, storey shears, base moment, roof displacement and drifts by SRSS or CQC, with the least storey shear of GB 55002."
        ),
        methods=("GB/T 50011-2010 5.2.2",),
        keywords=("GB 50011 modal response spectrum", "mode superposition response spectrum method", "Chinese seismic modal analysis", "SRSS storey shear", "振型分解反应谱法", "振型分解法成套计算", "多振型地震剪力", "剪重比", "平方和开方组合",),
        related=("mechanical/L-8005", "mechanical/L-8115", "mechanical/L-9004", "mechanical/L-9010",),
    ),
    PlannedCalculation(
        id="mechanical/L-8116",
        name="Seismic grade of concrete and steel buildings (GB 55002)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Seismic grade (1 to 4) of frames, walls, transfer frames and tubes of concrete buildings and of steel buildings, from structural system, height, intensity and protection category, after GB 55002-2021 Tables 5.2.1 and 5.3.1."
        ),
        methods=("GB 55002-2021 Tables 5.2.1 and 5.3.1",),
        keywords=("GB 55002 Table 5.2.1", "GB 50011 Table 6.1.2", "seismic grade", "steel seismic grade", "抗震等级", "混凝土结构抗震等级", "钢结构抗震等级", "框架抗震等级", "剪力墙抗震等级",),
        related=("mechanical/L-1004", "mechanical/L-8110", "mechanical/L-8113", "mechanical/L-8115",),
    ),
    PlannedCalculation(
        id="mechanical/M-1009",
        name="General tolerances of castings: steel, grey, malleable and nodular iron (IS 4897, IS 5519, IS 8349, IS 8350)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted deviation of a casting dimension, wall or centre distance that has no tolerance on the drawing, and the mass; for steel also the machining allowance, the raw dimension and the draft."
        ),
        methods=("IS 4897, IS 5519, IS 8349 and IS 8350, tables of casting tolerances",),
        keywords=("casting tolerance", "untoleranced casting dimensions", "machining allowance casting", "steel casting tolerance", "grey iron casting tolerance", "ductile iron casting tolerance", "draft of castings", "casting mass tolerance", "raw casting dimension", "铸件公差", "铸件未注公差", "铸件尺寸公差", "机械加工余量", "拔模斜度", "铸件重量公差",),
        related=("mechanical/M-1007", "mechanical/M-1008", "mechanical/M-1104",),
    ),
    PlannedCalculation(
        id="mechanical/M-1019",
        name="Limits and fits for sizes above 3150 mm up to 10000 mm (IS 8841)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Limit deviations of hole and shaft, limits of size and clearance or interference of large fits, for the letters d to s and D to S in the grades IT6 to IT16."
        ),
        methods=("IS 8841, tables of tolerances and deviations above 3150 mm",),
        keywords=("large diameter fit", "tolerance above 3150 mm", "limits and fits large sizes", "fit up to 10000 mm", "IS 8841", "large bearing ring tolerance", "H8 tolerance 5000 mm", "大尺寸公差与配合", "大于3150公差", "3150~10000 公差", "大直径配合",),
        related=("mechanical/M-1002", "mechanical/M-1001", "mechanical/M-1003", "mechanical/M-1014",),
    ),
    PlannedCalculation(
        id="mechanical/M-1020",
        name="Open die steel forgings: machining allowances and tolerances (IS 10604-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forged size and tolerances of a shaft, stepped shaft, flat bar, disc or ring from its finished size, for press and hammer forgings of carbon and low alloy steel, with the mass of the forging."
        ),
        methods=("IS 10604-1, tables of machining allowances and tolerances",),
        keywords=("forging allowance", "open die forging tolerance", "machining allowance forging", "free forging", "forged shaft allowance", "forged ring allowance", "forged disc", "eccentricity allowance", "自由锻余量", "自由锻公差", "锻件机械加工余量", "锻件公差", "锻造余量", "环形锻件", "台阶轴锻件",),
        related=("mechanical/M-1009", "mechanical/M-1007", "mechanical/M-1104",),
    ),
    PlannedCalculation(
        id="mechanical/M-1021",
        name="Standard cones, Morse and other tapers, and cone tolerances AT1 to AT12 (ISO 1119, ISO 1947)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cone angle and diameters of a taper 1:x, a Morse, Jacobs or 7:24 taper, the nearest standard cone, and the angle and diameter tolerances with the axial shift that they cause."
        ),
        methods=("ISO 1119 and IS 7615 (after ISO 1947), tables of standard tapers and cone angle tolerances",),
        keywords=("cone tolerance", "taper angle tolerance", "AT6", "ISO 1947", "ISO 1119", "standard taper", "Morse taper angle", "Jacobs taper", "7:24 taper", "圆锥公差", "锥角公差", "标准锥度", "莫氏锥度", "锥度 1:10",),
        related=("mechanical/M-1018", "mechanical/M-1001", "mechanical/M-2405",),
    ),
    PlannedCalculation(
        id="mechanical/M-2022",
        name="Propeller shaft of small vessels: diameter, taper 1:10, keyway and hub",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest diameter of the intermediate or tail shaft of a fishing boat after IS 14762, and the taper, thread, keyway and propeller hub of IS 8173 and IS 8114, with a check of the key."
        ),
        methods=("IS 14762, IS 8173 and IS 8114, propeller shafts of small vessels",),
        keywords=("propeller shaft diameter", "tail shaft", "stern shaft", "intermediate shaft", "propeller taper 1:10", "propeller hub keyway", "IS 14762", "IS 8173", "IS 8114", "螺旋桨轴", "尾轴", "艉轴", "中间轴 船舶", "桨毂锥孔",),
        related=("mechanical/M-2005", "mechanical/M-2201", "mechanical/M-1018",),
    ),
    PlannedCalculation(
        id="mechanical/M-2023",
        name="Threaded centre holes in shaft ends, forms D, DR and DS (DIN 332-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Thread, drill, countersink and depths of a threaded 60° centre hole for a shaft end of 7 to 130 mm, with the stress in the pulling screw and the pressure on the seat of the centre."
        ),
        methods=("IS 2540 (in line with DIN 332-2), threaded centre holes",),
        keywords=("threaded centre hole", "threaded center hole shaft end", "tapped centre hole", "DIN 332-2", "IS 2540", "centre hole form DR", "centre hole form DS", "motor shaft end thread", "coupling pull-on thread", "带螺纹中心孔", "轴端螺纹中心孔", "C型中心孔", "轴端螺孔",),
        related=("mechanical/M-2019", "mechanical/M-2512", "mechanical/M-2201",),
    ),
    PlannedCalculation(
        id="mechanical/M-2318",
        name="Straight-sided spline with 4 or 6 teeth for machine tools: dimensions, tolerances and undercuts (IS 2610)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Outside diameter, tooth width, limit deviations, undercuts, chamfers and radii of splines with 4 teeth from 11 to 68 mm and 6 teeth from 21 to 130 mm inside diameter, and the pressure on the flanks."
        ),
        methods=("IS 2610, tables of straight-sided splines for machine tools",),
        keywords=("machine tool spline", "4 spline shaft", "four tooth spline dimensions", "6 spline shaft machine tool", "DIN 5471", "DIN 5472", "IS 2610", "spline undercut", "机床花键", "四齿矩形花键", "六齿矩形花键", "机床用矩形花键尺寸",),
        related=("mechanical/M-2304", "mechanical/M-2307", "mechanical/M-2305", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-2512",
        name="Thread run-out, thread undercut and depth of a blind tapped hole (ISO 3508, ISO 4755)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Run-out, distance of the last full thread from the head, undercut (thread relief groove) and drilling depth of a blind tapped hole for metric threads with a pitch of 0.2 to 6 mm."
        ),
        methods=("ISO 3508 and ISO 4755 (as IS 1369), thread run-outs and undercuts",),
        keywords=("thread run-out", "thread undercut", "thread relief groove", "blind tapped hole depth", "tap drill depth", "ISO 3508", "ISO 4755", "DIN 76", "IS 1369", "incomplete thread length", "螺纹收尾", "螺纹退刀槽", "盲孔螺纹深度", "螺纹孔钻孔深度", "GB/T 3",),
        related=("mechanical/M-1207", "mechanical/M-2023", "mechanical/M-1202",),
    ),
    PlannedCalculation(
        id="mechanical/M-2513",
        name="Grooved pins: expanded diameter, tolerances and shear force (ISO 8739 to ISO 8745)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Expanded diameter, hole, tolerances, end shape and least shear force of six types of steel grooved pins of 1.5 to 25 mm, and the smallest pin for a shear force."
        ),
        methods=("ISO 8739 to ISO 8745 (as IS 7384 and others), grooved pins",),
        keywords=("grooved pin", "groove pin shear strength", "expanded diameter", "half length taper grooved pin", "ISO 8739", "ISO 8740", "ISO 8741", "ISO 8742", "ISO 8744", "ISO 8745", "DIN 1473", "槽销", "全长平行沟槽销", "锥槽销", "槽销剪切力", "GB/T 13829",),
        related=("mechanical/M-2503", "mechanical/M-2501", "mechanical/M-2502",),
    ),
    PlannedCalculation(
        id="mechanical/M-2514",
        name="T-slot and T-nut: dimensions, spacing, pressure and strength of the slot (ISO 299, DIN 508)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions and spacing of the T-slots 5 to 54 mm of machine tables with the T-nut and thread that fit, and the pressure, shear and bending stress in the lips of the slot under a clamping force."
        ),
        methods=("ISO 299 (as IS 2013) and IS 2015, T-slots and T-nuts",),
        keywords=("T-slot", "tee slot", "T-nut", "T-slot nut", "ISO 299", "DIN 650", "DIN 508", "machine table slot", "clamping force T-slot", "T-slot spacing", "T形槽", "T型槽", "T形槽螺母", "机床工作台槽", "GB/T 158",),
        related=("mechanical/M-2512", "mechanical/B-01",),
    ),
    PlannedCalculation(
        id="mechanical/M-3016",
        name="Rolling bearing chamfers: largest chamfer and largest fillet of shaft and housing (ISO 582)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest single chamfer dimension of a rolling bearing in the radial and axial direction from its smallest one, the largest fillet radius of the seat, and the height of the shoulder that still touches the ring."
        ),
        methods=("ISO 582 and IS 5934, tables of chamfer limits",),
        keywords=("bearing chamfer", "bearing corner radius", "shaft fillet radius bearing", "housing fillet radius", "ISO 582", "r_s min", "shoulder height bearing", "轴承倒角", "轴承倒角尺寸", "轴肩圆角半径", "最大圆角半径", "轴肩高度",),
        related=("mechanical/M-3002", "mechanical/M-3012", "mechanical/M-3013",),
    ),
    PlannedCalculation(
        id="mechanical/M-3017",
        name="Bearing with locating snap ring: groove and ring dimensions (ISO 464)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Snap ring groove, locating snap ring and chamfer of radial bearings of series 18, 19, 0, 2, 3 and 4 by outside diameter, with the mean pressures of an axial force."
        ),
        methods=("ISO 464:1995 (as IS 11904), tables of locating snap rings and grooves",),
        keywords=("locating snap ring", "snap ring groove", "bearing NR suffix", "ISO 464", "bearing outer ring groove", "6205 N", "6205 NR", "轴承止动环", "止动槽", "带止动槽轴承", "外圈止动环",),
        related=("mechanical/M-3002", "mechanical/M-3016", "mechanical/M-2505",),
    ),
    PlannedCalculation(
        id="mechanical/M-3120",
        name="Slewing ring check: ball or roller load, raceway stress, case depth, bolts and turning torque",
        tier="cloud",
        availability="hosted",
        summary=(
            "Static check of a four-point or eight-point ball slewing ring or a crossed roller ring under radial force, axial force and tilting moment, with the hardened depth, the mounting bolts and the friction torque."
        ),
        methods=("NREL DG03, static check of yaw and pitch bearings; own derivation of the subsurface stress",),
        keywords=("slewing ring", "slewing bearing", "yaw bearing", "pitch bearing", "four-point contact ball bearing", "crossed roller bearing", "tilting moment", "turntable bearing", "case depth", "回转支承", "转盘轴承", "四点接触球轴承", "交叉滚子轴承", "倾覆力矩", "偏航轴承",),
        related=("mechanical/M-1404", "mechanical/M-1401", "mechanical/M-3108",),
    ),
    PlannedCalculation(
        id="mechanical/M-3411",
        name="Thick-walled bushes for plain bearings, plain and flanged: sizes and fits (IS 14478)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Outside diameter, widths, flange, chamfer, tolerances and interference of solid plain bearing bushes with a bore of 6 to 200 mm, and the bore that is left after pressing in."
        ),
        methods=("IS 14478, thick-walled plain bearing bushes",),
        keywords=("thick-walled bush", "solid bronze bush size", "flanged bush dimensions", "plain bearing bush press fit", "copper alloy bush", "ISO 4379", "IS 14478", "bush tolerance E6 s6", "厚壁衬套", "整体轴套", "铜套尺寸", "带法兰衬套", "翻边轴套", "GB/T 18324",),
        related=("mechanical/M-3404", "mechanical/M-3408", "mechanical/M-3409", "mechanical/M-3308",),
    ),
    PlannedCalculation(
        id="mechanical/M-3412",
        name="Thin-walled half bearing shell: dimensions, nip, checking load and seating pressure (ISO 3548)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wall, bore, tolerances, locating nick, notch, joint relief and checking load of a thin-walled half bearing for a housing of 20 to 200 mm, and from the nip the hoop stress, the pressure on the housing and the force that closes the joint."
        ),
        methods=("ISO 3548 (as IS 4774) and ISO 6524 (as IS 11145), thin-walled half bearings",),
        keywords=("half bearing", "bearing shell", "thin-walled half bearing", "ISO 3548", "ISO 6524", "bearing crush", "bearing nip", "connecting rod bearing", "main bearing shell", "engine bearing", "locating lug", "薄壁轴瓦", "轴瓦过盈", "连杆轴瓦", "主轴瓦", "轴瓦余面高度", "GB/T 3162",),
        related=("mechanical/M-3411", "mechanical/M-3308",),
    ),
    PlannedCalculation(
        id="mechanical/M-3508",
        name="Ball screw accuracy: travel deviation, run-out and preload torque (ISO 3408-3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted travel deviation and travel variation of a positioning or transport ball screw in tolerance grades 1 to 10, with run-outs of shaft and nut, tolerance of the preload torque and rigidity from a test."
        ),
        methods=("IS 14872-2 and IS 14872-3 (after ISO 3408), tables of ball screw accuracy",),
        keywords=("ball screw accuracy", "ball screw tolerance grade", "travel deviation", "travel variation v300", "lead accuracy", "ISO 3408", "ball screw run-out", "preload drag torque tolerance", "滚珠丝杠精度", "滚珠丝杠公差等级", "行程偏差", "行程变动量", "导程精度", "丝杠跳动公差", "预紧转矩公差",),
        related=("mechanical/M-3501", "mechanical/M-3507",),
    ),
    PlannedCalculation(
        id="mechanical/M-3509",
        name="Trapezoidal screw thread Tr: dimensions, tolerances and play (ISO 2901 to ISO 2904)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pitch, lead, pitch and minor diameters of a trapezoidal thread from Tr 8 to Tr 300, limits of size of bolt and nut for the tolerance classes 7H/7e to 9H/9c, and the smallest and largest play."
        ),
        methods=("ISO 2901 to ISO 2904 (as IS 7008), tables of trapezoidal threads",),
        keywords=("trapezoidal thread", "Tr thread", "Tr 40x7", "lead screw thread", "ISO 2904", "ISO 2903", "7H/7e", "multi-start thread", "DIN 103", "梯形螺纹", "梯形丝杠", "Tr40x7", "螺纹公差", "多线螺纹", "导程",),
        related=("mechanical/B-54", "mechanical/M-3508",),
    ),
    PlannedCalculation(
        id="mechanical/M-3510",
        name="Buttress (saw-tooth) thread S: dimensions, tolerances, play and flank pressure (DIN 513)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pitch, lead, diameters and root radius of a metric buttress thread from 10 to 640 mm, limits of size of bolt and nut for the classes 7H/7e to 9H/9c, the axial play, and the pressure on the 3° flank."
        ),
        methods=("DIN 513 (as IS 4696), metric buttress threads",),
        keywords=("buttress thread", "saw tooth thread", "sawtooth thread", "DIN 513", "S 40x7", "press screw thread", "3/30 degree thread", "one-sided load thread", "axial play of thread", "锯齿形螺纹", "锯齿螺纹", "GB/T 13576", "压力机丝杠螺纹", "单向受力螺纹",),
        related=("mechanical/M-3509", "mechanical/B-54",),
    ),
    PlannedCalculation(
        id="mechanical/M-3511",
        name="Knuckle (round) thread Rd: dimensions, tolerances and flank pressure (DIN 405)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pitch, diameters and radii of a general purpose knuckle thread from Rd 8 to Rd 200, limits of size of bolt and nut for 7H/7e or 7H/7h, play along the axis and pressure on the narrow flanks."
        ),
        methods=("DIN 405 (as IS 4695), general purpose knuckle threads",),
        keywords=("knuckle thread", "round thread", "Rd thread", "DIN 405", "Rd 40x1/6", "coupling thread rail", "dirt resistant thread", "thread 6 per inch round", "圆螺纹", "圆弧螺纹", "Rd40", "DIN 405 螺纹", "车钩螺纹",),
        related=("mechanical/M-3509", "mechanical/M-3510", "mechanical/B-07",),
    ),
    PlannedCalculation(
        id="mechanical/M-4001",
        name="Gear modules and basic rack tooth profile (ISO 54, ISO 53)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Next standard modules of series I and II for a module, diametral pitch or pitch, and all dimensions of the basic rack tooth profile types A, B, C and D."
        ),
        methods=("ISO 54 and ISO 53 (as IS 2535), modules and basic rack profiles",),
        keywords=("standard module", "gear module series", "basic rack", "basic rack tooth profile", "ISO 53", "ISO 54", "diametral pitch to module", "fillet radius of the rack", "标准模数", "模数系列", "基本齿廓", "基本齿条", "径节换算", "齿根圆角半径",),
        related=("mechanical/M-4002", "mechanical/M-4003", "mechanical/M-4004",),
    ),
    PlannedCalculation(
        id="mechanical/M-6008",
        name="Flat belt drive: selection and power rating of rubber friction belting (IS 1370)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of plies or width of a fabric-reinforced rubber flat belt for a given power, from the rating tables for 3 to 10 plies, with service factor, arc of contact, belt length and smallest pulley."
        ),
        methods=("IS 1370, power rating tables of friction surface rubber belting",),
        keywords=("flat belt selection", "flat belt power rating", "transmission belting", "rubber flat belt", "belt plies", "belt width", "service factor flat belt", "minimum pulley diameter flat belt", "平带选型", "平带额定功率", "平带宽度", "胶带层数", "橡胶传动带", "最小带轮直径",),
        related=("mechanical/M-6001", "mechanical/M-6003", "mechanical/M-6005", "mechanical/M-6009",),
    ),
    PlannedCalculation(
        id="mechanical/M-6110",
        name="Automotive V-belt drive for engine accessories: AV10 and AV13 belt tension (IS 5635)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tensions in the belt that drives the alternator, fan and pumps of an engine, with the inertia of the pulleys, and whether one AV10 or AV13 belt is enough."
        ),
        methods=("IS 5635, automotive V-belt drives",),
        keywords=("automotive V-belt", "fan belt", "alternator belt", "accessory drive", "AV10", "AV13", "ISO 2790", "serpentine", "engine belt tension", "汽车 V 带", "风扇皮带", "发电机皮带", "发动机附件传动", "皮带张力",),
        related=("mechanical/M-6001", "mechanical/M-6004", "mechanical/M-6102",),
    ),
    PlannedCalculation(
        id="mechanical/M-6111",
        name="V-ribbed belts and pulleys PH, PJ, PK, PL, PM: dimensions and drive geometry",
        tier="cloud",
        availability="hosted",
        summary=(
            "Groove and belt dimensions, pulley tolerances and belt length tolerances of V-ribbed belts after ISO 9982 and ISO 9981, with speed ratio, centre distance and arc of contact."
        ),
        methods=("ISO 9982 and ISO 9981 (as IS 15151 and IS 15149), V-ribbed belts and pulleys",),
        keywords=("V-ribbed belt", "poly-V belt", "serpentine belt", "6PK belt", "PJ belt", "micro-V", "ISO 9982", "ISO 9981", "DIN 7867", "多楔带", "多沟带", "多楔带轮", "多楔带轮槽",),
        related=("mechanical/M-6101", "mechanical/M-6110", "mechanical/M-6109",),
    ),
    PlannedCalculation(
        id="mechanical/M-6112",
        name="Variable-speed V-belt HG to HO: section, length tolerance and pulley data (ISO 3410)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Section, length tolerance, measuring set-up and least pulley diameter of the wide V-belts HG, HH, HI, HJ, HK, HL, HM, HN and HO, and the travel of the movable disc and speed range of a variable pulley."
        ),
        methods=("ISO 3410 (as IS 8777), endless variable-speed V-belts",),
        keywords=("variable speed belt", "variator belt", "agricultural V-belt", "ISO 3410", "HI belt", "HJ belt", "HK belt", "HM belt", "combine variator belt", "disc travel variator", "wide V-belt 26 degree", "变速V带", "农机变速带", "无级变速带", "收割机变速带", "GB/T 10821",),
        related=("mechanical/M-6108", "mechanical/M-6111",),
    ),
    PlannedCalculation(
        id="mechanical/M-6316",
        name="Double-pitch roller chain and sprocket dimensions (ISO 1275)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions, tensile strength and K attachment plates of the double-pitch transmission and conveyor chains 208A to 232B, and the sprocket for a number of teeth."
        ),
        methods=("ISO 1275 (as IS 15509), tables of double-pitch chains",),
        keywords=("double-pitch chain", "extended pitch chain", "conveyor chain", "C208A", "C2040", "ISO 1275", "K1 attachment", "K2 attachment", "double-cut sprocket", "双节距链", "双节距滚子链", "输送链", "链轮", "大滚子链",),
        related=("mechanical/M-6301", "mechanical/M-6302",),
    ),
    PlannedCalculation(
        id="mechanical/M-6317",
        name="Leaf chains LH and LL with clevises and sheaves: size, strength and dimensions (ISO 4347)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions, tensile strength, proof force, clevis and sheave of leaf (fork-lift) chains of 12.7 to 76.2 mm pitch, the safety under a load, and the smallest chain for a load."
        ),
        methods=("ISO 4347 (as IS 1072), leaf chains, clevises and sheaves",),
        keywords=("leaf chain", "forklift chain", "mast chain", "lift truck chain strength", "ISO 4347", "BL chain", "LH1234", "LL chain", "leaf chain clevis", "leaf chain sheave", "板式链", "叉车链条", "起重链 板式", "板式链连接环", "GB/T 6074",),
        related=("mechanical/M-6301", "mechanical/M-6316", "mechanical/M-6414",),
    ),
    PlannedCalculation(
        id="mechanical/M-6318",
        name="Agricultural steel roller chain type S and C with sprocket: dimensions and strength (ISO 487)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions, tensile strength, preload and length of the chains S32 to S88, C550 and C620 for farm machines and conveyors, and root, tip and shroud diameter, measurement over pins and tooth profile of the sprocket."
        ),
        methods=("ISO 487 (as IS 2637), steel roller chains types S and C",),
        keywords=("agricultural chain", "S55 chain", "S52 chain", "S62 chain", "C550", "ISO 487", "combine harvester chain", "steel roller chain type S", "conveyor chain farm machinery", "sprocket for S55", "detachable chain", "农机链条", "收割机链条", "S型钢制滚子链", "C型钢制滚子链", "GB/T 10857",),
        related=("mechanical/M-6301", "mechanical/M-6316", "mechanical/M-6317",),
    ),
    PlannedCalculation(
        id="mechanical/M-6412",
        name="Ramshorn hook 40 t to 250 t: dimensions, proof loads and shank stress (IS 5749)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest forged ramshorn (double) hook for a load, with all dimensions and tolerances of the table, vertical and sideways proof load, force on each side, and the stresses in shank and thread."
        ),
        methods=("IS 5749, tables of forged ramshorn hooks",),
        keywords=("ramshorn hook", "double hook", "ramshorn hook dimensions", "crane double hook 100 t", "hook proof load", "hook shank thread", "DIN 15402", "山字钩", "双钩", "双头吊钩", "起重双钩尺寸", "吊钩螺纹应力",),
        related=("mechanical/M-6410", "mechanical/M-6411", "mechanical/M-6409",),
    ),
    PlannedCalculation(
        id="mechanical/M-6413",
        name="Wire rope sling: safe working load and selection (IS 2762)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Safe working load of wire rope slings with one to four legs, single part, endless or grommet, hand or ferrule spliced, by angle, choke hitch and temperature; also selects the rope and gives rings, proof loads and least length."
        ),
        methods=("IS 2762, wire rope slings and sling legs",),
        keywords=("wire rope sling capacity", "sling safe working load", "SWL wire rope sling", "WLL steel wire sling", "two leg sling angle factor", "four leg sling", "choker hitch sling", "endless sling", "grommet sling", "sling master link size", "钢丝绳索具", "钢丝绳吊索", "吊索额定载荷", "钢丝绳吊具选型", "四腿吊索", "无接头绳圈",),
        related=("mechanical/M-6409", "mechanical/M-6410", "mechanical/M-6411", "mechanical/M-6314",),
    ),
    PlannedCalculation(
        id="mechanical/M-6414",
        name="Short link lifting chain, grade 6: size, dimensions, tolerances and test forces",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size of a grade S (6) round link chain for a load, and its link dimensions, tolerances, proof force, breaking force and working load limit, for calibrated hoist chain and non-calibrated chain."
        ),
        methods=("IS 6296 and IS 6217 (after ISO 3075), short link chain grade S (6)",),
        keywords=("calibrated load chain", "hoist chain", "short link chain dimensions", "round link chain pitch", "chain block load chain", "ISO 3075", "IS 6296", "IS 6217", "chain pitch tolerance", "短环链", "圆环链尺寸", "校准链", "葫芦链条", "手拉葫芦 起重链",),
        related=("mechanical/M-6314", "mechanical/M-6403", "mechanical/M-6410",),
    ),
    PlannedCalculation(
        id="mechanical/M-6415",
        name="Wire rope thimbles: ordinary, reeving, solid and open type (IS 2315)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Thimble size and dimensions for a wire rope of 8 to 70 mm, bend ratio of the rope in the eye, and the pressure of rope and pin."
        ),
        methods=("IS 2315, thimbles for wire ropes",),
        keywords=("wire rope thimble", "thimble dimensions", "rope eye", "solid thimble", "reeving thimble", "IS 2315", "钢丝绳套环", "心形环", "鸡心环", "三角圈", "绳环尺寸",),
        related=("mechanical/M-6413", "mechanical/M-6405", "mechanical/M-6409",),
    ),
    PlannedCalculation(
        id="mechanical/T-2002",
        name="API 650 shell thickness by the variable-design-point method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Thickness of all courses of a large storage tank shell for the product and the water test by the variable-design-point method of API 650, with the steel saved against the 1-foot method."
        ),
        methods=("API 650 variable-design-point method, 5.6.4",),
        keywords=("variable design point method", "API 650 5.6.4", "large tank shell thickness", "tank above 61 m diameter", "variable-design-point shell courses", "变设计点法", "大型储罐壁厚", "变点法罐壁", "储罐各圈壁板厚度",),
        related=("mechanical/T-2001", "mechanical/T-1101", "mechanical/T-3001",),
    ),
    PlannedCalculation(
        id="mechanical/T-2105",
        name="API 620 low-pressure tank wall forces and thickness",
        tier="cloud",
        availability="hosted",
        summary=(
            "Meridional and latitudinal unit forces at one level of a low-pressure storage tank and the thickness for them, for cylinders, spheres, cones, ellipsoids and other shapes, under pressure or vacuum (API 620, 5.10)."
        ),
        methods=("API 620 5.10 unit forces and thickness",),
        keywords=("API 620 wall thickness", "meridional and latitudinal unit forces T1 T2", "low-pressure storage tank shell", "API 620 roof thickness vacuum", "ellipsoidal tank roof membrane forces", "biaxial compression tank roof", "低压储罐壁厚", "低压储罐经向力 纬向力", "API 620 罐顶厚度",),
        related=("mechanical/T-9102", "mechanical/T-9101", "mechanical/T-2107",),
    ),
    PlannedCalculation(
        id="mechanical/T-3105",
        name="API 653 tank shell settlement: tilt and out-of-plane",
        tier="cloud",
        availability="hosted",
        summary=(
            "Splits the measured settlement around a tank shell into uniform settlement, tilt and out-of-plane settlement, and compares the bending of the shell with the limit of API 653, Appendix B."
        ),
        methods=("API 653 Appendix B shell settlement",),
        keywords=("API 653 Appendix B shell settlement", "out-of-plane settlement tank", "tank tilt optimum cosine curve", "differential settlement tank shell", "tank settlement survey evaluation", "储罐不均匀沉降", "罐壁平面外沉降", "储罐整体倾斜", "在役储罐沉降评定",),
        related=("mechanical/T-3106", "mechanical/T-3103", "mechanical/T-7010",),
    ),
    PlannedCalculation(
        id="mechanical/T-3106",
        name="API 653 tank bottom: edge settlement and bulges",
        tier="cloud",
        availability="hosted",
        summary=(
            "Allowable edge settlement of a tank bottom next to the shell, with the direction of the lap welds, and allowable depth of a hollow or bulge in the bottom, by API 653, Appendix B."
        ),
        methods=("API 653 Appendix B bottom settlement",),
        keywords=("API 653 edge settlement", "tank bottom bulge limit", "Figure B-10 edge settlement lap weld", "tank bottom depression depth", "bottom settlement near shell", "罐底边缘沉降", "罐底鼓包", "罐底凹陷允许深度", "在役罐底沉降评定",),
        related=("mechanical/T-3105", "mechanical/T-7005", "mechanical/T-3001",),
    ),
    PlannedCalculation(
        id="mechanical/T-5202",
        name="API 650 Appendix V stiffening rings: number and spacing",
        tier="cloud",
        availability="hosted",
        summary=(
            "How many stiffening rings a storage tank shell needs under vacuum and wind, and how far below the top each ring sits when the courses have different thicknesses."
        ),
        methods=("API 650 Appendix V, V.8.2.1",),
        keywords=("tank shell stiffener rings vacuum", "API 650 V.8.2.1", "intermediate stiffener spacing external pressure", "transformed shell stiffeners", "vacuum ring spacing tank", "储罐外压加强圈数量", "负压储罐加强圈间距", "罐壁抗真空加强圈",),
        related=("mechanical/T-5206", "mechanical/T-5203", "mechanical/T-5201",),
    ),
    PlannedCalculation(
        id="mechanical/T-5203",
        name="API 650 Appendix V stiffening rings: size and weld",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moment of inertia, area and weld load of a stiffening ring on a storage tank shell under vacuum, for rings between the ends and for the rings at the roof and at the bottom."
        ),
        methods=("API 650 Appendix V, V.8.2.2 to V.8.2.4",),
        keywords=("API 650 V.8.2.2 ring moment of inertia", "tank vacuum stiffener size", "end stiffener tank external pressure", "stiffener attachment weld V.8.2.4", "ring area tank shell vacuum", "外压加强圈惯性矩", "罐壁加强圈截面积", "负压储罐加强圈尺寸",),
        related=("mechanical/T-5202", "mechanical/T-5204", "mechanical/T-5004",),
    ),
    PlannedCalculation(
        id="mechanical/T-6012",
        name="API 650 Appendix E complete earthquake check of a tank",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete earthquake check of a welded storage tank from ground motion and geometry in one run: accelerations, base shear and moment, hoop stress in all courses, uplift or anchors, shell compression, sliding and freeboard."
        ),
        methods=("API 650 Appendix E, complete check",),
        keywords=("API 650 Appendix E complete check", "tank seismic design all in one", "storage tank earthquake design", "tank seismic verification courses anchors freeboard", "储罐抗震完整校核", "储罐抗震一次算完", "API 650 附录 E 抗震", "储罐地震验算",),
        related=("mechanical/T-6004", "mechanical/T-6006", "mechanical/T-6005",),
    ),
    PlannedCalculation(
        id="mechanical/T-9101",
        name="API 620 compression ring at roof or bottom",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ring force, needed steel area and needed width at the corner between a conical or spherical roof or bottom and the cylindrical wall of a low-pressure storage tank, by API 620, 5.12."
        ),
        methods=("API 620 5.12 compression-ring region",),
        keywords=("API 620 compression ring", "compression-ring region roof to shell", "low-pressure tank roof corner area", "API 620 5.12.4 circumferential force Q", "dome roof tank compression bar", "低压储罐抗压环", "API 620 抗压环面积", "低压储罐罐顶连接处加强",),
        related=("mechanical/T-2105", "mechanical/T-4003", "mechanical/T-9102",),
    ),
    PlannedCalculation(
        id="mechanical/T-9302",
        name="EN 1991-4 silo discharge: patch load and eccentric outlet",
        tier="cloud",
        availability="hosted",
        summary=(
            "Uneven pressure on the wall of a slender circular metal silo during discharge by EN 1991-4: patch load, the uniform increase that can replace it, and the pressures of an eccentric flow channel."
        ),
        methods=("EN 1991-4 5.2.2 to 5.2.4",),
        keywords=("EN 1991-4 patch load", "eccentric discharge silo", "silo flow channel pressure", "silo outlet eccentricity", "discharge factor silo wall", "筒仓偏心卸料", "料仓局部附加压力", "筒仓卸料超压系数",),
        related=("mechanical/L-1304", "mechanical/T-9301", "mechanical/T-9303",),
    ),
    PlannedCalculation(
        id="mechanical/L-1101",
        name="Unit weight of construction materials and components (EN 1991-1-1, GB 50009, ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Self-weight of 660 materials, walls, roofs, ceilings and floor finishes as printed in EN 1991-1-1 Annex A, GB 50009-2012 Appendix A and ASCE 7-02 Tables C3-1 and C3-2: value or range, and the dead load per area for a thickness."
        ),
        methods=("EN 1991-1-1 Tables A.1 to A.6, GB 50009-2012 Appendix A, ASCE 7-02 Tables C3-1 and C3-2",),
        keywords=("EN 1991-1-1 Annex A", "GB 50009 appendix A", "ASCE 7 Table C3-1", "ASCE 7 Table C3-2", "unit weight table", "density of building materials", "self-weight of materials", "dead load of partition roof ceiling", "常用材料和构件的自重", "材料重度表", "建筑材料容重", "隔墙自重",),
        related=("mechanical/L-1102", "mechanical/L-1103", "mechanical/L-1104",),
    ),
    PlannedCalculation(
        id="mechanical/L-1103",
        name="Unit weight and angle of repose of stored materials (EN 1991-1-1, GB 50009, ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Unit weight and, where printed, angle of repose of 324 stored materials, liquids, foods and fuels of EN 1991-1-1 Annex A, GB 50009-2012 Appendix A and ASCE 7-02 Table C3-2, with the floor load for a storage height, the height a floor can take and the size of a free cone."
        ),
        methods=("EN 1991-1-1 Tables A.7 to A.12, GB 50009-2012 Appendix A, ASCE 7-02 Table C3-2",),
        keywords=("EN 1991-1-1 Table A.7", "EN 1991-1-1 Table A.8", "GB 50009 appendix A", "angle of repose", "stored material density", "bulk density table", "storage floor load", "stacking height", "储存物料重度", "内摩擦角", "休止角", "堆料荷载",),
        related=("mechanical/L-1101", "mechanical/L-1104",),
    ),
    PlannedCalculation(
        id="mechanical/L-2109",
        name="Wind loads on a whole building, directional method (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wall and roof pressures, floor forces, storey shears, base shear, overturning moment, uplift and torsion of an enclosed building with a flat or gable roof, from the basic wind speed to ASCE 7-02 6.5.12.2.1 in one pass."
        ),
        methods=("ASCE 7-02 6.5.12.2.1 and Figure 6-6",),
        keywords=("ASCE 7-02", "whole building wind load", "directional procedure", "MWFRS base shear", "wind floor forces", "wind overturning moment", "roof uplift gable", "美标风荷载", "整栋建筑风荷载", "楼层风力",),
        related=("mechanical/L-2101", "mechanical/L-2105", "mechanical/L-2110", "mechanical/L-2111", "mechanical/L-2009",),
    ),
    PlannedCalculation(
        id="mechanical/L-2202",
        name="Wind pressure on wall cladding up to 60 ft (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net design wind pressures inward and outward on wall cladding, girts, windows and fasteners in zones 4 and 5 of a building up to 60 ft high, from the effective wind area to ASCE 7-02 Figure 6-11A."
        ),
        methods=("ASCE 7-02 Figure 6-11A",),
        keywords=("ASCE 7-02", "components and cladding walls", "GCp zone 4 zone 5", "effective wind area", "window wind pressure", "girt wind load", "美标围护风压", "墙面围护", "幕墙风压",),
        related=("mechanical/L-2007", "mechanical/L-2203", "mechanical/L-2206", "mechanical/L-2213",),
    ),
    PlannedCalculation(
        id="mechanical/L-2203",
        name="Wind pressure on gable and hip roof cladding up to 60 ft (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net design wind pressures on roofing, purlins and fasteners in zones 1, 2 and 3 and on overhangs of flat, gable and hip roofs of buildings up to 60 ft high, from slope and effective wind area to ASCE 7-02 Figure 6-11."
        ),
        methods=("ASCE 7-02 Figures 6-11B to 6-11D",),
        keywords=("ASCE 7-02", "components and cladding roof", "GCp zone 1 zone 2 zone 3", "roof uplift purlin", "roof corner suction", "overhang wind pressure", "美标围护风压", "屋面围护", "檩条风吸力", "屋面角区",),
        related=("mechanical/L-2007", "mechanical/L-2202", "mechanical/L-2204", "mechanical/L-2213",),
    ),
    PlannedCalculation(
        id="mechanical/L-2204",
        name="Wind pressure on stepped, multispan, monoslope and sawtooth roof cladding (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net design wind pressures on roofing and purlins of stepped, multispan gable, monoslope and sawtooth roofs of buildings up to 60 ft high, by zone and effective wind area, to ASCE 7-02 Figures 6-12 to 6-15."
        ),
        methods=("ASCE 7-02 Figures 6-12 to 6-15",),
        keywords=("ASCE 7-02", "components and cladding monoslope roof", "sawtooth roof wind", "multispan gable roof cladding", "stepped roof wind pressure", "GCp roof zones", "美标围护风压", "单坡屋面", "锯齿形屋面", "多跨双坡",),
        related=("mechanical/L-2007", "mechanical/L-2203", "mechanical/L-2202",),
    ),
    PlannedCalculation(
        id="mechanical/L-2205",
        name="Wind pressure on dome cladding (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net design wind pressures inward and outward on the cladding of a dome with a circular base at any point between spring line and top, to ASCE 7-02 Figure 6-16."
        ),
        methods=("ASCE 7-02 Figure 6-16",),
        keywords=("ASCE 7-02", "dome cladding wind", "domed roof GCp", "components and cladding dome", "美标围护风压", "穹顶风压", "球形屋面",),
        related=("mechanical/L-2007", "mechanical/L-2102", "mechanical/L-2203",),
    ),
    PlannedCalculation(
        id="mechanical/L-2206",
        name="Wind pressure on cladding of buildings above 60 ft (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net design wind pressures on wall cladding in zones 4 and 5 and on flat roofs in zones 1, 2 and 3 of buildings higher than 60 ft, from the effective wind area to ASCE 7-02 Figure 6-17."
        ),
        methods=("ASCE 7-02 Figure 6-17",),
        keywords=("ASCE 7-02", "high-rise cladding wind pressure", "curtain wall wind load", "components and cladding h > 60 ft", "GCp tall building", "roof corner suction tall", "美标围护风压", "高层幕墙风压", "高层屋面风吸力",),
        related=("mechanical/L-2007", "mechanical/L-2202", "mechanical/L-2208", "mechanical/L-2213",),
    ),
    PlannedCalculation(
        id="mechanical/L-2208",
        name="Wind pressure on parapet cladding (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Net wind pressure on a parapet for load cases A (windward) and B (leeward), and the pressures on each face of it, from wall and roof coefficients of ASCE 7-02 Figures 6-11 and 6-17."
        ),
        methods=("ASCE 7-02 6.5.12.4.4",),
        keywords=("ASCE 7-02", "parapet wind pressure", "components and cladding parapet", "parapet load case A B", "parapet panel", "美标围护风压", "女儿墙风压", "女儿墙围护",),
        related=("mechanical/L-2104", "mechanical/L-2202", "mechanical/L-2203", "mechanical/L-2206",),
    ),
    PlannedCalculation(
        id="mechanical/L-2213",
        name="Design wind pressure of a cladding component (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Zone, effective wind area, coefficients and net design pressures of one window, panel, girt, purlin or fastener from the wind speed, the building and its position on wall, roof or overhang, to ASCE 7-02 6.5.12.4."
        ),
        methods=("ASCE 7-02 6.5.12.4",),
        keywords=("ASCE 7-02", "components and cladding", "cladding design pressure", "zone selection wall roof", "window design pressure", "purlin girt wind load", "roof overhang cladding", "美标围护风压", "围护构件成套计算", "门窗风压",),
        related=("mechanical/L-2202", "mechanical/L-2203", "mechanical/L-2206", "mechanical/L-2109",),
    ),
    PlannedCalculation(
        id="mechanical/L-3108",
        name="Wind pressure on vaulted roofs and domes (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressure coefficients c_pe,10 of zones A, B and C of a circular cylindrical roof or a dome with a circular base after EN 1991-1-4 Figures 7.11 and 7.12, with interpolation by wall height, the arc lengths of the zones and the wind pressures."
        ),
        methods=("EN 1991-1-4 Figures 7.11 and 7.12",),
        keywords=("EN 1991-1-4 7.2.8", "EN 1991-1-4 Figure 7.11", "EN 1991-1-4 Figure 7.12", "vaulted roof wind", "barrel roof wind load", "arched roof wind pressure", "dome wind pressure", "tank dome roof wind", "欧标拱形屋面风压", "筒壳屋面", "穹顶风压系数",),
        related=("mechanical/L-3101", "mechanical/L-3103", "mechanical/L-3109", "mechanical/L-3005",),
    ),
    PlannedCalculation(
        id="mechanical/L-3112",
        name="Wind loads on a whole building (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wall and roof pressures, total horizontal force, friction, overturning moment and uplift of a rectangular building with a flat or duopitch roof, from the basic wind velocity to EN 1991-1-4 in one pass."
        ),
        methods=("EN 1991-1-4 5.3, 7.2 and 7.5",),
        keywords=("EN 1991-1-4", "whole building wind load", "total wind force building", "wind overturning moment", "duopitch roof wind force", "wind uplift roof", "wind friction", "欧标风荷载", "整栋建筑风荷载", "总风力",),
        related=("mechanical/L-3101", "mechanical/L-3103", "mechanical/L-3105", "mechanical/L-3109", "mechanical/L-3204",),
    ),
    PlannedCalculation(
        id="mechanical/L-3211",
        name="Wind force on lattice structures and scaffoldings (EN 1991-1-4)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Force coefficient of plane, square and triangular lattices of angles or round members by solidity ratio and Reynolds number after EN 1991-1-4 Figures 7.33 to 7.35, with the end-effect factor, the reference area and the wind force."
        ),
        methods=("EN 1991-1-4 7.11, Figures 7.33 to 7.35",),
        keywords=("EN 1991-1-4 7.11", "EN 1991-1-4 Figure 7.33", "EN 1991-1-4 Figure 7.34", "EN 1991-1-4 Figure 7.35", "lattice force coefficient", "scaffolding wind load Eurocode", "truss wind load", "solidity ratio", "lattice girder tubes Reynolds number", "欧标格构结构风荷载", "脚手架风荷载 欧标", "桁架力系数 实积比",),
        related=("mechanical/L-3213", "mechanical/L-3208", "mechanical/L-3206", "mechanical/L-3005",),
    ),
    PlannedCalculation(
        id="mechanical/L-5018",
        name="Roof snow loads in one pass (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Balanced, unbalanced and rain-on-snow loads of a gable or flat roof and, when a lower roof stands beside it, the balanced load, drift and sliding snow there, worked in one pass from the ground snow load to ASCE 7-02."
        ),
        methods=("ASCE 7-02 chapter 7",),
        keywords=("ASCE 7-02", "roof snow load", "snow load package", "snow drift lower roof", "unbalanced snow gable", "sliding snow", "rain-on-snow", "美标雪荷载", "屋面雪荷载成套计算", "堆雪",),
        related=("mechanical/L-5002", "mechanical/L-5005", "mechanical/L-5008", "mechanical/L-5010", "mechanical/L-5013",),
    ),
    PlannedCalculation(
        id="mechanical/L-6011",
        name="Design values from a site-specific response spectrum (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "S_DS, S_D1 and the design spectrum from a site-specific ground motion study after ASCE 7-02 9.4.1.3: deterministic limit, two-thirds rule, the floor of 80 % of the general spectrum and the rules at 0.2, 1 and 2 s."
        ),
        methods=("ASCE 7-02 Section 9.4.1.3",),
        keywords=("ASCE 7-02 9.4.1.3", "site-specific response spectrum", "site-specific ground motion", "deterministic limit", "maximum considered earthquake", "80 percent of general spectrum", "SDS SD1 site specific", "场地专项反应谱", "场地地震安全性评价", "美标地震", "设计反应谱",),
        related=("mechanical/L-6003", "mechanical/L-6005", "mechanical/L-6215",),
    ),
    PlannedCalculation(
        id="mechanical/L-6215",
        name="Response history analysis: scaling of motions and design values (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Scale factor for a suite of ground motions so that its average spectrum reaches the design spectrum from 0.2T to 1.5T, and the design base shear, member force and drift from the results of each motion, after ASCE 7-02 9.5.7."
        ),
        methods=("ASCE 7-02 Section 9.5.7",),
        keywords=("ASCE 7-02 9.5.7", "linear response history analysis", "time history analysis", "ground motion scaling", "0.2T to 1.5T", "SRSS spectrum 1.3", "seven ground motions", "minimum base shear scaling", "美标时程分析", "地震波调幅", "地震动选取", "时程分析结果取值",),
        related=("mechanical/L-6011", "mechanical/L-6104", "mechanical/L-8117",),
    ),
    PlannedCalculation(
        id="mechanical/L-6216",
        name="Seismically isolated structure, equivalent lateral force (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design and maximum displacement of an isolation system with torsion, the shear below and above the isolators, the limits on the shear above and the force at each level, after ASCE 7-02 9.13.3."
        ),
        methods=("ASCE 7-02 Section 9.13.3",),
        keywords=("ASCE 7-02 9.13", "seismic isolation", "base isolation", "isolator displacement", "design displacement DD", "maximum displacement DM", "damping coefficient BD", "lead rubber bearing", "friction pendulum", "美标隔震", "基础隔震", "隔震支座位移", "隔震层剪力",),
        related=("mechanical/L-6104", "mechanical/L-6004", "mechanical/L-6217",),
    ),
    PlannedCalculation(
        id="mechanical/L-6217",
        name="Soil-structure interaction, equivalent lateral force (ASCE 7-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Longer period, foundation damping and reduced base shear of a building on flexible soil after ASCE 7-02 9.5.9.2, from foundation stiffnesses or for a mat on the soil surface, with the deflection of a level."
        ),
        methods=("ASCE 7-02 Section 9.5.9.2",),
        keywords=("ASCE 7-02 9.5.9", "soil-structure interaction", "SSI", "foundation damping", "effective period", "base shear reduction", "rocking stiffness", "mat foundation", "土与结构相互作用", "地基与结构相互作用", "基础阻尼", "基底剪力折减", "美标地震",),
        related=("mechanical/L-6104", "mechanical/L-6106", "mechanical/L-6216",),
    ),
    PlannedCalculation(
        id="mechanical/L-9009",
        name="Damping ratios of structures (EN 1991-1-4, GB and IS codes)",
        tier="cloud",
        availability="hosted",
        summary=(
            "105 damping ratios for wind, earthquake and floor vibration as printed in EN 1991-1-4, nine Chinese codes and three Indian standards, with the logarithmic decrement and the amplification at resonance."
        ),
        methods=("EN 1991-1-4 Table F.2, nine Chinese codes, three Indian standards",),
        keywords=("damping ratio table", "structural damping", "logarithmic decrement", "EN 1991-1-4 Table F.2", "damping of steel structure", "damping of concrete structure", "damping of chimney", "seismic damping", "阻尼比取值", "结构阻尼比表", "钢结构阻尼比", "烟囱阻尼比", "对数衰减率",),
        related=("mechanical/L-9001", "mechanical/L-9005", "mechanical/L-9008",),
    ),
    PlannedCalculation(
        id="mechanical/L-9104",
        name="Blast wave of a surface explosion for protective design (UFC 3-340-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Air-blast load that a building must resist when an explosion of a given TNT mass happens on the ground at a distance: incident and reflected pressure and impulse, arrival time, duration and equivalent triangle, from the curves of UFC 3-340-02, with the equivalent static pressure of GB 50009 10.2.2."
        ),
        methods=("UFC 3-340-02 Figure 2-15 and GB 50009-2012 Clause 10.2.2",),
        keywords=("UFC 3-340-02", "blast load", "surface burst", "Kingery-Bulmash", "TNT equivalent", "reflected pressure", "blast impulse", "accidental explosion load", "GB 50009 10.2.2", "爆炸荷载", "空气冲击波超压", "地面爆炸", "等效静力荷载",),
        related=("mechanical/L-9108", "mechanical/L-9006", "mechanical/L-9103",),
    ),
    PlannedCalculation(
        id="mechanical/L-9108",
        name="Blast loads on a closed rectangular building (UFC 3-340-02)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design loads on the front wall, the roof or a side wall, and the rear wall of a closed rectangular building from an outside explosion after UFC 3-340-02 2-15.3: clearing of the reflected pressure, governing impulse, equivalent uniform pressure, rise time and duration."
        ),
        methods=("UFC 3-340-02 Section 2-15.3",),
        keywords=("UFC 3-340-02", "blast load on building", "external explosion", "clearing time", "front wall reflected pressure", "equivalent uniform roof pressure", "side wall and rear wall blast load", "blast resistant design", "爆炸荷载 建筑物", "抗爆设计", "前墙 屋面 侧墙 后墙 爆炸荷载", "绕流时间",),
        related=("mechanical/L-9104", "mechanical/L-9006",),
    ),
    PlannedCalculation(
        id="mechanical/T-1102",
        name="API 650 minimum design metal temperature of tank plates",
        tier="cloud",
        availability="hosted",
        summary=(
            "Lowest design metal temperature of a tank plate without impact tests, from its API 650 material group and thickness, and the largest thickness for a given cold climate (Figure 4-1)."
        ),
        methods=("API 650 Figure 4-1 impact test exemption",),
        keywords=("API 650 Figure 4-1", "tank plate impact test exemption", "minimum design metal temperature storage tank", "API 650 material group I II III IV V VI", "lowest one-day mean temperature tank steel", "储罐最低设计金属温度", "储罐钢板免冲击试验", "API 650 材料组别", "低温地区储罐选材",),
        related=("mechanical/T-1101", "mechanical/T-2201", "mechanical/T-2204",),
    ),
    PlannedCalculation(
        id="mechanical/T-2011",
        name="API 650 shell stress by elastic analysis",
        tier="cloud",
        availability="hosted",
        summary=(
            "Hoop stress in every course of a large storage tank shell by elastic shell analysis, with a yielding bottom plate, for tanks outside the variable-design-point method (API 650, 5.6.5)."
        ),
        methods=("API 650 5.6.5 elastic analysis",),
        keywords=("API 650 5.6.5 elastic analysis", "tank shell elastic analysis", "stepped shell hoop stress", "tank above 60 m L/H greater than 1000/6", "shell bottom junction plastic moment", "罐壁弹性分析", "大型储罐罐壁应力", "阶梯壁厚罐壁应力", "罐壁环向应力",),
        related=("mechanical/T-2002", "mechanical/T-2001", "mechanical/T-2207", "mechanical/T-3001",),
    ),
    PlannedCalculation(
        id="mechanical/T-2205",
        name="API 650 flush-type cleanout fitting and shell connection",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reinforcement over a flush-type cleanout or flush shell connection at the bottom of a tank shell, the bottom reinforcing plate and the cover plate (API 650, 5.7.7 and 5.7.8)."
        ),
        methods=("API 650 5.7.7 and 5.7.8 flush-type openings",),
        keywords=("flush-type cleanout fitting", "flush-type shell connection", "API 650 5.7.7 reinforcement", "tank cleanout door cover plate thickness", "Figure 5-11 K1 coefficient", "齐平型清扫孔", "储罐清扫孔补强", "齐平型罐壁接管", "清扫孔盖板厚度",),
        related=("mechanical/T-2201", "mechanical/T-2204", "mechanical/T-2206",),
    ),
    PlannedCalculation(
        id="mechanical/T-2206",
        name="API 650 Appendix P limit loads on a tank shell nozzle",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest pipe force and moments on a low nozzle of a large storage tank, a check of the given pipe loads, and the shell stiffness for the pipe stress analysis (API 650, Appendix P.2)."
        ),
        methods=("API 650 Appendix P.2 nozzle limit loads",),
        keywords=("API 650 Appendix P nozzle loads", "allowable piping loads tank nozzle", "tank shell nozzle limit load nomogram", "stiffness coefficients KR KL KC tank nozzle", "external loads on tank shell openings", "储罐接管许用外载荷", "罐壁接管管道载荷", "储罐管口刚度系数", "API 650 附录 P",),
        related=("mechanical/T-2207", "mechanical/T-2201", "mechanical/V-4301",),
    ),
    PlannedCalculation(
        id="mechanical/T-4105",
        name="API 650 framing layout of a supported cone roof",
        tier="cloud",
        availability="hosted",
        summary=(
            "Numbers of rafters, bending moments of rafters and girders, needed section moduli, and loads and lengths of all columns for a whole supported cone roof from the rings of columns (API 650, 5.10.4)."
        ),
        methods=("API 650 5.10.4 supported cone roof",),
        keywords=("supported cone roof framing layout", "tank roof rafters girders columns", "API 650 5.10.4", "roof column load tank", "number of columns tank roof", "支承式锥顶布置", "储罐罐顶骨架", "罐顶立柱载荷", "椽子檩梁立柱整体计算",),
        related=("mechanical/T-4101", "mechanical/T-4102", "mechanical/T-4103", "mechanical/T-4104",),
    ),
    PlannedCalculation(
        id="mechanical/T-9304",
        name="Smallest silo hopper outlet against arching and piping",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest circular, square or slot outlet of a silo hopper so that a cohesive bulk solid does not form an arch or a stable pipe, from the measured flow function and the flow factor (Jenike's method in IS 9178-3)."
        ),
        methods=("IS 9178 Part 3 outlet size after Jenike",),
        keywords=("minimum hopper outlet size", "arching dimension Jenike", "critical outlet diameter bulk solid", "flow function flow factor intersection", "rat-hole diameter funnel flow silo", "料斗最小卸料口", "料仓防结拱", "粉体卸料口尺寸", "流动函数 流动因数",),
        related=("mechanical/T-9301", "mechanical/T-9302", "mechanical/T-9303",),
    ),
    PlannedCalculation(
        id="mechanical/M-1312",
        name="Fatigue strength of a notched part by the FKM nominal stress method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Endurance limit of a steel, cast iron or aluminium part in axial load, bending or torsion from its tensile strength, with size, roughness, stress gradient, temperature and mean stress, and the life at a given stress."
        ),
        methods=("Nominal stress method of the FKM guideline, after McKelvey, Lee and Barkey 2012",),
        keywords=("FKM guideline", "nominal stress fatigue", "endurance limit estimate", "fatigue notch factor", "stress gradient", "mean stress sensitivity", "S-N curve component", "FKM-Richtlinie", "名义应力法", "疲劳极限估算", "FKM 疲劳", "零件疲劳寿命",),
        related=("mechanical/M-1316", "mechanical/M-2012", "mechanical/M-1301",),
    ),
    PlannedCalculation(
        id="mechanical/M-1316",
        name="Fatigue strength gain by surface hardening, rolling and shot peening",
        tier="cloud",
        availability="hosted",
        summary=(
            "Factor by which nitriding, case hardening, carbonitriding, rolling, shot peening or induction hardening raises the fatigue limit of a smooth or notched part, by diameter (DIN 743 and FKM)."
        ),
        methods=("DIN 743 and FKM ranges of the surface treatment factor",),
        keywords=("shot peening fatigue factor", "surface treatment factor", "nitriding fatigue strength", "K_V DIN 743", "deep rolling", "surface strengthening factor", "case hardening fatigue", "表面强化系数", "喷丸强化", "滚压强化", "渗氮疲劳强度", "感应淬火疲劳",),
        related=("mechanical/M-2012", "mechanical/M-1312", "mechanical/M-1301",),
    ),
    PlannedCalculation(
        id="mechanical/M-2012",
        name="Shaft fatigue safety by DIN 743",
        tier="cloud",
        availability="hosted",
        summary=(
            "Safety factor of a steel shaft or axle against fatigue fracture under tension, bending and torsion, with notch, size, roughness, hardening and mean stress, for 37 steels or given strengths."
        ),
        methods=("DIN 743 as taught at Hochschule Anhalt",),
        keywords=("DIN 743", "shaft fatigue safety", "shaft strength verification", "fatigue notch factor shaft", "keyway fatigue", "press fit fatigue", "Tragfähigkeitsnachweis Welle", "Dauerbruch", "轴疲劳强度校核", "轴安全系数", "DIN 743 疲劳", "键槽疲劳",),
        related=("mechanical/M-2013", "mechanical/M-1316", "mechanical/M-2007", "mechanical/M-1312",),
    ),
    PlannedCalculation(
        id="mechanical/M-2013",
        name="Shaft yield safety by DIN 743",
        tier="cloud",
        availability="hosted",
        summary=(
            "Safety factor of a steel shaft against permanent deformation under the largest axial force, bending moment and torque, and of a hardened layer against cracks."
        ),
        methods=("DIN 743 as taught at Hochschule Anhalt",),
        keywords=("DIN 743", "shaft yield safety", "static shaft strength", "permanent deformation shaft", "overload shaft check", "bleibende Verformung Welle", "Bauteilfließgrenze", "轴静强度校核", "轴屈服安全系数", "DIN 743 屈服",),
        related=("mechanical/M-2012", "mechanical/M-2010", "mechanical/M-2006",),
    ),
    PlannedCalculation(
        id="mechanical/M-2020",
        name="Crankshaft fatigue strength by IACS UR M53",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stress concentration factors, equivalent alternating stress, fatigue strength and acceptability factor of a crankthrow at the pin fillet, the journal fillet and the oil bore."
        ),
        methods=("IACS UR M53 Rev.3, sections 2 to 7",),
        keywords=("crankshaft strength", "IACS M53", "crankshaft fatigue", "crankpin fillet stress", "crankshaft stress concentration factor", "acceptability factor crankshaft", "marine diesel crankshaft", "曲轴强度", "曲轴疲劳", "曲柄销圆角应力", "船用柴油机曲轴", "曲轴应力集中系数",),
        related=("mechanical/M-2012", "mechanical/M-1312", "mechanical/M-1301",),
    ),
    PlannedCalculation(
        id="mechanical/M-3211",
        name="Rolling bearing fits for shaft and housing",
        tier="cloud",
        availability="hosted",
        summary=(
            "Recommended tolerance class of the shaft or housing bore for a radial bearing by load and size, its limit deviations, the least and greatest interference, and the clearance that the fit costs."
        ),
        methods=("NSK catalogue E9010c with ISO 286 tolerances",),
        keywords=("bearing fit selection", "shaft tolerance for bearing", "housing tolerance for bearing", "k6 m6 H7 bearing", "bearing interference range", "bearing seat tolerance", "Lagerpassung", "轴承配合选择", "轴承与轴配合", "轴承座孔公差带", "轴承过盈量", "k6 m6 轴承",),
        related=("mechanical/M-3212", "mechanical/M-3008", "mechanical/M-3009", "mechanical/M-1002",),
    ),
    PlannedCalculation(
        id="mechanical/M-4206",
        name="Allowable stress numbers of gear materials by ISO 6336-5",
        tier="cloud",
        availability="hosted",
        summary=(
            "Contact and tooth root stress numbers σ_Hlim, σ_Flim and σ_FE of fourteen gear materials from the surface hardness, for the material qualities ML, MQ and ME."
        ),
        methods=("ISO 6336-5:2016 table 1",),
        keywords=("sigma Hlim", "sigma Flim", "ISO 6336-5", "gear material strength", "allowable stress number gear", "gear endurance limit", "MQ ME ML quality", "齿轮材料疲劳极限", "接触疲劳极限", "弯曲疲劳极限", "齿轮许用应力",),
        related=("mechanical/M-4212", "mechanical/M-4213", "mechanical/M-4201",),
    ),
    PlannedCalculation(
        id='mechanical/G-7206',
        name='In-plane stability of a tapered portal frame column (GB 51022)',
        tier="cloud",
        availability="hosted",
        summary=(
            'In-plane stability check and effective length factor of a tapered portal frame column with a pinned base, with the rotational restraint of a tapered rafter and the effect of leaning columns, by GB 51022-2015 clause 7.1.3 and appendix A.'
        ),
        methods=('GB 51022-2015, 7.1.3 and appendix A',),
        keywords=('GB 51022 7.1.3', 'tapered column effective length factor', 'portal frame column in-plane stability', 'GB 51022 appendix A', 'tapered portal frame column', '变截面柱 计算长度系数', '门式刚架柱 平面内稳定', '楔形柱 计算长度', 'GB 51022 附录A', '摇摆柱 放大系数'),
        related=('mechanical/G-7207', 'mechanical/G-7208', 'mechanical/G-2302'),
    ),
    PlannedCalculation(
        id='mechanical/G-7207',
        name='Out-of-plane stability of a tapered rafter or column (GB 51022)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Lateral torsional buckling of a tapered welded I-section under a linear moment, alone or with axial force, for portal frame rafters and columns between lateral supports, by GB 51022-2015 clauses 7.1.4 and 7.1.5.'
        ),
        methods=('GB 51022-2015, 7.1.4 and 7.1.5',),
        keywords=('GB 51022 7.1.4', 'GB 51022 7.1.5', 'tapered beam lateral torsional buckling', 'tapered column out-of-plane stability', 'portal frame rafter stability', '变截面梁 整体稳定', '楔形梁 整体稳定系数', '门式刚架 平面外稳定', '变截面柱 平面外稳定', '楔形变截面 临界弯矩'),
        related=('mechanical/G-7206', 'mechanical/G-7208', 'mechanical/G-3205', 'mechanical/G-2302'),
    ),
    PlannedCalculation(
        id='mechanical/G-7518',
        name='Large web opening in a composite steel beam (SCI P355)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Checks of a composite beam at a large unstiffened circular or rectangular web opening by SCI P355: bending, shear, Vierendeel bending of the Tees with local composite action, and shear, bending and buckling of the web-post between openings.'
        ),
        methods=('SCI P355, section 3 and appendix A',),
        keywords=('SCI P355 web openings', 'composite beam with web opening', 'cellular beam web post buckling', 'Vierendeel bending Tee', 'castellated beam opening check', 'rectangular opening in steel beam web', 'service opening beam web', '开孔组合梁', '腹板开洞 空腹弯矩', '蜂窝梁 孔间腹板屈曲', '组合梁 腹板开孔 SCI P355'),
        related=('mechanical/G-7501', 'mechanical/G-7510', 'mechanical/G-5407'),
    ),
    PlannedCalculation(
        id='mechanical/G-8108',
        name='Floor response factor from walking (SCI P354 simplified method)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Response factor R of a steel framed floor under one walking person by the simplified method of SCI P354: modal mass, weighted rms acceleration for low and high frequency floors, and the number of crossings from the vibration dose value.'
        ),
        methods=('SCI P354, chapter 7 (simplified assessment)',),
        keywords=('SCI P354 response factor', 'floor vibration response factor', 'BS 6472 multiplying factor', 'walking vibration steel floor UK', 'modal mass composite floor', 'vibration dose value floor', 'VDV crossings', '楼盖振动 响应系数', '英国法 楼板振动 SCI P354', '人行振动 模态质量'),
        related=('mechanical/G-8101', 'mechanical/G-8102', 'mechanical/G-8106'),
    ),
    PlannedCalculation(
        id='mechanical/G-6104',
        name='Extended moment end plate, four or eight tension bolts',
        tier="cloud",
        availability="hosted",
        summary=(
            'Design strength of an extended end-plate moment connection by yield lines, with thick and thin plates, bolt prying and the column flange, for four bolts, four bolts with a stiffener and eight bolts with a stiffener.'
        ),
        methods=('Sumner (2003), extended end plates, and Borgsmiller (1995)',),
        keywords=('end-plate moment connection', 'moment end plate', '端板连接 美标', 'AISC end plate', 'extended end plate', 'four bolt extended end plate 4E', 'eight bolt extended stiffened 8ES', 'thick plate thin plate end plate', 'bolt prying moment end plate', 'AISC Design Guide 4', 'column flange bending end plate', '外伸端板 抗弯连接', '端板厚度 屈服线', '厚板法 薄板法 端板', '八栓 外伸端板'),
        related=('mechanical/G-6105', 'mechanical/G-6108', 'mechanical/G-6102', 'mechanical/G-6103'),
    ),
    PlannedCalculation(
        id='mechanical/G-6105',
        name='Flush and multiple row extended moment end plates',
        tier="cloud",
        availability="hosted",
        summary=(
            'Design strength of a flush end plate with two, four or six tension bolts, and of an extended end plate with one outer row and two or three inner rows, by yield lines with bolt prying.'
        ),
        methods=('Borgsmiller (1995), simplified method for moment end plates',),
        keywords=('end-plate moment connection', 'moment end plate', '端板连接 美标', 'AISC end plate', 'flush end plate', 'flush moment end plate two bolt', 'multiple row extended end plate', 'MRE 1/3 end plate', 'AISC Design Guide 16', 'metal building end plate connection', 'end plate thickness yield line', '平齐端板 抗弯', '多排螺栓 外伸端板', '门式刚架 端板 美标', '平端板 撬力'),
        related=('mechanical/G-6104', 'mechanical/G-6109', 'mechanical/G-6110'),
    ),
    PlannedCalculation(
        id='mechanical/G-6108',
        name='Seismic moment joints: RBS, WUF-W and bolted flange plate (AISC 358-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Capacity design of a prequalified beam-to-column joint: moment and shear at the plastic hinge and at the column face, bolts and plates of the bolted flange plate joint, panel zone and continuity plates, AISC 358-22 and 341-22.'
        ),
        methods=('ANSI/AISC 358-22, chapters 5, 7 and 8', 'ANSI/AISC 341-22, sections E2 and E3',),
        keywords=('prequalified seismic moment connection', 'AISC 358', 'FEMA 350', 'WUF-W connection', 'bolted flange plate connection', 'BFP moment connection', 'reduced beam section connection', 'RBS dogbone', 'special moment frame joint', 'probable plastic moment at hinge', 'panel zone doubler plate seismic', 'continuity plate requirement', '狗骨式节点', '骨形连接', '抗震 梁柱刚接 预认证', '翼缘盖板 螺栓连接 刚接节点', '翼缘削弱型节点',),
        related=('mechanical/G-7725', 'mechanical/G-7724', 'mechanical/G-7723', 'mechanical/G-6104',),
    ),
    PlannedCalculation(
        id='mechanical/G-7730',
        name='Special plate shear wall: web strength, boundary stiffness and tension field loads (AISC 341-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Shear strength of the thin web of a steel plate shear wall, solid or perforated, the least stiffness of its columns and beams, and the loads and weld forces from the yielding web, AISC 341-22 section F5.'
        ),
        methods=('ANSI/AISC 341-22, section F5',),
        keywords=('special plate shear wall AISC 341', 'SPSW web plate strength', 'steel plate shear wall tension field', '0.42FytwLcf sin2a', 'VBE HBE stiffness', 'perforated steel plate shear wall', 'web plate connection expected strength', '钢板剪力墙 美标', '薄钢板剪力墙 拉力带', 'AISC 341 F5 钢板墙', '开孔钢板剪力墙',),
        related=('mechanical/G-8513', 'mechanical/G-7723', 'mechanical/G-7724',),
    ),
    PlannedCalculation(
        id='mechanical/G-7731',
        name='Fabrication and erection tolerances of structural and stainless steel (AISC 303-22, 313-25)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Permitted deviations of carbon and stainless steel members from the AISC Codes of Standard Practice: length, camber, base plate holes, column plumbness and position, exterior columns, elevator shafts and beam elevation. A measured deviation can be compared.'
        ),
        methods=('ANSI/AISC 303-22, sections 11.2 and 11.3.1', 'AISC 313-25, sections 11.2 and 11.3.1',),
        keywords=('AISC 303 tolerances', 'AISC 313 stainless steel tolerances', 'stainless steel erection tolerance', '不锈钢结构 安装允许偏差 美标', 'steel erection tolerance', 'column plumbness 1/500', 'column out of plumb tolerance', 'beam camber tolerance', 'fabrication length tolerance', 'Code of Standard Practice tolerance', 'exterior column envelope', '钢结构安装允许偏差 美标', '钢柱垂直度 允许偏差 AISC', '钢梁 起拱 偏差', '构件长度 偏差 AISC 303',),
        related=('mechanical/G-9609', 'mechanical/G-9606',),
    ),
    PlannedCalculation(
        id='mechanical/G-7767',
        name='Default strengths of old structural steel, wrought iron, rivets, bolts and welds (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Lower-bound and expected yield stress and tensile strength of the steel, wrought iron, rivets, bolts or weld metal of an existing building, from the year and the standard in the construction documents, and the default notch toughness of old welds.'
        ),
        methods=('ANSI/AISC 342-22, section A5',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'default material properties existing steel building', 'ASTM A7 A9 A36 historical yield stress', 'expected strength old steel Rye', 'rivet tensile strength existing building', 'existing weld default strength', 'wrought iron default strength', 'weld CVN toughness default pre-Northridge', '旧钢材 默认强度', '历史钢材 A7 A9 A36 屈服强度', '铆钉 默认强度', '既有焊缝 默认强度', '熟铁 强度',),
        related=('mechanical/G-7775', 'mechanical/G-7781', 'mechanical/G-8501',),
    ),
    PlannedCalculation(
        id='mechanical/G-7768',
        name='Beam of an existing building: m-factors and permissible rotation in bending and shear (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Factors m of the linear procedure and the parameters a, b, c with the permissible plastic rotation of the nonlinear procedure, for a steel beam in bending and in shear, at immediate occupancy, life safety or collapse prevention.'
        ),
        methods=('ANSI/AISC 342-22, section C2',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'm-factor steel beam', 'permissible plastic rotation beam', 'modeling parameters a b c steel beam', 'ASCE 41 steel beam acceptance criteria', 'yield chord rotation theta_y beam', 'beam expected strength nonlinear hinge', '钢梁 m 系数 既有建筑', '钢梁 塑性转角 限值', '塑性铰参数 a b c 钢梁', 'ASCE 41 钢梁 性能目标',),
        related=('mechanical/G-7769', 'mechanical/G-7771', 'mechanical/G-1407',),
    ),
    PlannedCalculation(
        id='mechanical/G-7769',
        name='Column or brace of an existing building: m-factors and permissible rotation with axial force (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Factors m of the linear procedure and the parameters a, b, c with the permissible plastic rotation of the nonlinear procedure, for a steel column, brace or beam-column in bending and shear under compression or tension.'
        ),
        methods=('ANSI/AISC 342-22, section C3',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'm-factor steel column', 'permissible plastic rotation column', 'modeling parameters a b c steel column', 'column plastic hinge axial load ratio', 'deep column nonlinear hinge', 'HSS column plastic rotation', 'beam-column acceptance criteria ASCE 41', '钢柱 m 系数 轴压比', '钢柱 塑性转角 限值', '塑性铰参数 a b c 钢柱', '压弯构件 允许变形 既有建筑',),
        related=('mechanical/G-7776', 'mechanical/G-7768', 'mechanical/G-1407',),
    ),
    PlannedCalculation(
        id='mechanical/G-7770',
        name='Panel zone of an existing moment frame: strength, m-factor and permissible shear deformation (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Expected shear strength of the panel zone at a beam-to-column joint of an existing steel frame, its factor m for the linear procedure and the parameters and permissible plastic shear deformation for the nonlinear procedure.'
        ),
        methods=('ANSI/AISC 342-22, section C4',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'panel zone m-factor', 'panel zone permissible shear deformation', 'panel zone nonlinear spring existing building', 'gamma y panel zone', 'VPZ over Vye', 'column flange kink weld fracture', '节点域 m 系数 既有建筑', '节点域 剪切变形 限值', '节点域 非线性弹簧 参数', '梁柱节点域 评估',),
        related=('mechanical/G-7771', 'mechanical/G-7769', 'mechanical/G-6108',),
    ),
    PlannedCalculation(
        id='mechanical/G-7771',
        name='Rigid beam-to-column joint of an existing building: m-factor and permissible rotation (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Factor m and permissible plastic rotation of a fully restrained beam-to-column moment joint in an existing steel frame: welded joints from before 1995, haunches, cover plates, flange plates and joints to AISC 358, with all reductions for the column, panel zone, slenderness and span.'
        ),
        methods=('ANSI/AISC 342-22, section C5',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'pre-Northridge connection acceptance criteria', 'WUF-B connection m-factor', 'welded unreinforced flange plastic rotation', 'FR moment connection modeling parameters', 'haunch retrofit connection rotation', 'reduced beam section m-factor ASCE 41', 'moment frame joint permissible rotation existing building', '既有刚接节点 塑性转角', '北岭地震前 焊接节点 转角限值', '梁柱刚接节点 m 系数', '加腋加固节点 转角', '狗骨节点 性能目标',),
        related=('mechanical/G-7770', 'mechanical/G-7768', 'mechanical/G-7772', 'mechanical/G-6108',),
    ),
    PlannedCalculation(
        id='mechanical/G-7772',
        name='Semi-rigid beam-to-column joint of an existing building: m-factor and permissible rotation (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Factor m and permissible plastic rotation of a partially restrained joint in an existing steel frame, by the part that governs: flange angles, split tees, bolted flange plates, end plates, composite joints with a bottom angle, and shear connections with or without a slab.'
        ),
        methods=('ANSI/AISC 342-22, section C5',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'PR connection m-factor', 'riveted clip angle connection acceptance criteria', 'partially restrained connection plastic rotation', 'split tee connection modeling parameters', 'shear tab rotation capacity existing building', 'gravity connection backup rotation', 'bolted end plate m-factor', '半刚性节点 塑性转角', '铆接角钢节点 m 系数', 'T 形件节点 转角限值', '剪力板连接 转动能力', '端板节点 性能目标 AISC 342',),
        related=('mechanical/G-7777', 'mechanical/G-7771', 'mechanical/G-7768',),
    ),
    PlannedCalculation(
        id='mechanical/G-7773',
        name='Brace or column of an existing building: axial m-factors and permissible deformation (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Factor m and permissible axial deformation of buckling braces in compression and tension, buckling-restrained braces and columns in tension, with the ductility n from the slenderness of the brace and of its walls.'
        ),
        methods=('ANSI/AISC 342-22, sections C3 and E1 to E3',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'm-factor brace compression', 'buckling brace acceptance criteria', 'permissible axial deformation brace', 'buckling-restrained brace m-factor', 'BRB core strain limit', 'HSS brace fracture ductility', 'concentrically braced frame ASCE 41 brace', '支撑 m 系数 既有建筑', '支撑 允许轴向变形', '屈曲约束支撑 性能目标 AISC 342', '中心支撑 评估 延性', '柱 受拉 m 系数',),
        related=('mechanical/G-7780', 'mechanical/G-7779', 'mechanical/G-7776',),
    ),
    PlannedCalculation(
        id='mechanical/G-7774',
        name='Steel deck diaphragm of an existing building: strength, m-factor and permissible shear (AISC 342-22)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Expected and lower-bound shear strength of a bare steel deck or a deck with unreinforced concrete as a floor or roof diaphragm, with the factor m and the permissible shear deformation by type of connection.'
        ),
        methods=('ANSI/AISC 342-22, chapter G',),
        keywords=('AISC 342', 'existing building seismic evaluation', '既有结构 抗震评估 AISC 342', 'steel deck diaphragm m-factor', 'bare metal deck diaphragm evaluation', 'roof deck diaphragm existing building', 'deck with unreinforced concrete topping diaphragm', 'AISI S310 nominal strength expected strength', 'button punch side-lap diaphragm', 'diaphragm shear acceptance criteria ASCE 41', '压型钢板 楼盖 水平刚度 抗震评估', '屋面压型钢板 隔板 m 系数', '组合楼板 隔板 剪切 限值', '既有楼盖 平面内抗剪',),
        related=('mechanical/G-7162', 'mechanical/G-7167', 'mechanical/G-7770',),
    ),
    PlannedCalculation(
        id='mechanical/G-7786',
        name='Impact and blast on steel in nuclear facilities: dynamic strength, compactness and ductility (AISC N690-24)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Dynamic increase factors of steel, reinforcement and concrete, the limiting width-to-thickness ratios and the permitted ductility ratio of steel members under impact and impulse loads, ANSI/AISC N690-24 appendix N10.'
        ),
        methods=('ANSI/AISC N690-24, appendix N10',),
        keywords=('AISC N690', 'nuclear facility steel structure', '核设施 钢结构 AISC N690', 'dynamic increase factor steel', 'DIF impactive impulsive loads', 'permissible ductility ratio steel beam blast', 'missile impact ductility nuclear', 'strain rate yield strength increase', 'pipe rupture jet impact steel ductility', '动力提高系数 钢材', '冲击荷载 延性比 限值', '爆炸荷载 钢梁 延性比', '核电厂 飞射物 钢结构 延性',),
        related=('mechanical/G-7787', 'mechanical/G-7788', 'mechanical/G-1407',),
    ),
    PlannedCalculation(
        id='mechanical/G-6110',
        name='Haunched moment joint: haunch flange, sharp end and welds (SCI P398)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Forces in the haunch of a bolted eaves, apex or beam-to-column joint: compression at the column, force at the sharp end, transverse force on the beam web, stiffeners and welds, SCI P398 step 8.'
        ),
        methods=('SCI P398, step 8',),
        keywords=('haunched connection', 'eaves haunch design', 'portal frame haunch', 'apex haunch', 'haunch flange force', 'SCI P398 haunch', 'SCI P399 haunch', 'haunch sharp end weld', '加腋节点', '门式刚架 檐口 加腋', '屋脊节点 加腋', '加腋 翼缘 受力', '梁端加腋'),
        related=('mechanical/G-6106', 'mechanical/G-6105', 'mechanical/G-7207'),
    ),
    PlannedCalculation(
        id='mechanical/G-6202',
        name='Bracing gusset with a moved work point or shifted beam shear',
        tier="cloud",
        availability="hosted",
        summary=(
            'Forces on the edges of a bracing gusset when the brace does not aim at the crossing of the beam and column axes, or when part of the vertical force is moved from the beam to the column, with the moments that the beam and the column must take.'
        ),
        methods=('SCNZ CON1301 (2013), uniform force method',),
        keywords=('uniform force method special case', 'non-concentric work point', 'gusset eccentric brace', 'special case 1', 'special case 2 minimise beam shear', 'work point at gusset corner', '支撑节点板 工作点偏移', '均力法 特殊情况', '节点板 偏心支撑力 附加弯矩', '支撑 梁端剪力转移'),
        related=('mechanical/G-6201', 'mechanical/G-6209', 'mechanical/G-6208'),
    ),
    PlannedCalculation(
        id='mechanical/G-6209',
        name='Vertical bracing gusset: complete check (uniform force method, AISC 360)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a gusset welded to beam and column: edge forces by the uniform force method, the plate at the end of the brace in tension and compression, block shear, both edges, both fillet welds, and yielding and crippling of the beam and column webs, AISC 360-22 chapter J.'
        ),
        methods=('AISC 360-22, chapter J, with the uniform force method',),
        keywords=('vertical bracing connection', 'gusset plate design', 'uniform force method complete check', 'corner gusset', 'Whitmore section', 'block shear gusset', 'gusset weld', 'web crippling at gusset', 'AISC Design Guide 29', '支撑节点板 成套设计', '垂直支撑 节点设计', '节点板 焊缝 验算', '支撑连接 美标'),
        related=('mechanical/G-6201', 'mechanical/G-6202', 'mechanical/G-6203'),
    ),
    PlannedCalculation(
        id='mechanical/G-8214',
        name='Crane runway girder: complete check (GB 50017)',
        tier="cloud",
        availability="hosted",
        summary=(
            'Complete check of a simply supported welded crane girder: forces from the moving wheels of one or two cranes, bending with the lateral force, shear, wheel load on the web, combined stress, overall stability, deflection and fatigue, GB 50017-2017 with the loads of GB 50009-2012 and GB 55001-2021.'
        ),
        methods=('GB 50017-2017, GB 50009-2012 and GB 55001-2021',),
        keywords=('crane girder design', 'crane runway beam', 'runway girder complete check', 'GB 50017 crane girder', 'crane beam deflection', 'crane beam fatigue', 'moving wheel loads girder', '吊车梁 成套校核', '吊车梁设计', '吊车梁 验算', '行车梁 计算', '吊车梁 强度 稳定 挠度 疲劳', '轮压 吊车梁'),
        related=('mechanical/G-8205', 'mechanical/G-8211', 'mechanical/G-8207', 'mechanical/G-5206'),
    ),
    PlannedCalculation(
        id="mechanical/M-1314",
        name="Fatigue life from the local strain, FKM nonlinear",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of passes of a load sequence until the first crack at a notch, from the elastic stress there: local yielding by the extended Neuber rule, loops with material memory and the damage parameter P_RAM of the FKM nonlinear guideline."
        ),
        methods=("FKM nonlinear guideline as coded in pyLife",),
        keywords=("FKM nonlinear", "local strain fatigue", "strain-life approach", "low cycle fatigue notch", "P_RAM damage parameter", "Neuber rule fatigue life", "crack initiation life", "elastic-plastic fatigue", "FKM 非线性", "局部应变法", "低周疲劳", "缺口应变疲劳", "裂纹萌生寿命", "Neuber 公式",),
        related=("mechanical/M-1312", "mechanical/M-1307", "mechanical/M-1303", "mechanical/M-1310",),
    ),
    PlannedCalculation(
        id="mechanical/M-4312",
        name="High-speed gear unit rating",
        tier="cloud",
        availability="hosted",
        summary=(
            "Allowable power of a high-speed helical gear set for pitting and bending after API 613 (and API 677), ANSI/AGMA 6011 or API 617, with the service factor."
        ),
        methods=("API 613, AGMA 6011 and API 617 ratings as given in open papers",),
        keywords=("high-speed gear", "API 613", "API 677", "API 617", "AGMA 6011", "special purpose gear unit", "service factor", "K factor", "tooth pitting index", "turbo gearbox", "gear power rating", "高速齿轮箱", "齿轮箱额定功率", "压缩机齿轮",),
        related=("mechanical/M-4301", "mechanical/M-4302", "mechanical/M-4304", "mechanical/M-4712",),
    ),
    PlannedCalculation(
        id="mechanical/M-4402",
        name="Gear scuffing, integral temperature method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Mean contact temperature of a spur or helical gear pair over the path of contact, the scuffing temperature of the oil from an FZG or Ryder gear test, and the safety against scuffing."
        ),
        methods=("Integral temperature method after Winter and Michaelis, as in DIN 3990-4",),
        keywords=("scuffing", "scoring", "integral temperature", "mean flash temperature", "FZG test", "load stage", "Ryder test", "EP oil", "DIN 3990-4", "ISO/TS 6336-21", "welding factor", "积分温度法", "齿轮胶合", "胶合安全系数", "FZG 载荷级",),
        related=("mechanical/M-4401", "mechanical/M-4405", "mechanical/M-4404", "mechanical/M-4209",),
    ),
    PlannedCalculation(
        id="mechanical/M-4409",
        name="Gearbox oil temperature and thermal power",
        tier="cloud",
        availability="hosted",
        summary=(
            "Steady oil temperature of a gearbox from its losses and the housing, by the published housing model of ISO/TR 14179-2 with free and forced convection, radiation and fins, and the power it can transmit at the permissible oil temperature."
        ),
        methods=("ISO/TR 14179 heat balance of a gear unit as quoted in open sources",),
        keywords=("thermal rating", "thermal power", "gearbox temperature", "oil sump temperature", "oil temperature gearbox", "heat dissipation housing", "ISO/TR 14179", "gearbox cooling", "cooling fins housing", "热功率", "油温", "齿轮箱温升", "箱体散热", "减速器散热",),
        related=("mechanical/M-4408", "mechanical/M-4407", "mechanical/M-3203", "mechanical/M-4712",),
    ),
    PlannedCalculation(
        id="mechanical/M-4612",
        name="Plastic worm wheel strength",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shear stress in the teeth of a plastic wheel at the tip of the worm, contact pressure of the point contact, forces and efficiency of a cylindrical worm with a helical plastic wheel."
        ),
        methods=("VDI 2736-3 formulas as quoted in an open paper",),
        keywords=("plastic worm wheel", "polymer worm gear", "crossed helical gear", "VDI 2736", "steel worm", "tooth shear", "point contact", "actuator gear", "self-locking", "塑料蜗轮", "塑料交错轴斜齿轮", "蜗轮剪切", "蜗杆效率",),
        related=("mechanical/M-4611", "mechanical/M-4610", "mechanical/M-4602", "mechanical/M-4801",),
    ),
    PlannedCalculation(
        id="mechanical/M-4801",
        name="Plastic gear tooth temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "Root and flank temperature of plastic spur and helical gears from the friction heat, the speed and the housing, and the torque at the permissible temperature."
        ),
        methods=("VDI 2736-2 temperature formulas as quoted in open papers",),
        keywords=("plastic gear", "polymer gear", "tooth temperature", "flank temperature", "root temperature", "Hachmann Strickle", "VDI 2736", "POM", "PA66", "塑料齿轮", "齿面温度", "齿根温度",),
        related=("mechanical/M-4802", "mechanical/M-4407", "mechanical/M-1419",),
    ),
    PlannedCalculation(
        id="mechanical/M-4802",
        name="Plastic gear strength, wear and deflection",
        tier="cloud",
        availability="hosted",
        summary=(
            "Root stress, contact pressure, flank wear and tip deflection of spur and helical gears of plastic, running against plastic or steel, with the safety factors."
        ),
        methods=("VDI 2736-2 strength and wear formulas as quoted in open papers",),
        keywords=("plastic gear", "polymer gear", "VDI 2736", "tooth root stress", "flank pressure", "gear wear", "tooth deflection", "tooth deformation", "POM gear", "PA66 gear", "nylon gear", "塑料齿轮", "塑料齿轮强度", "塑料齿轮磨损", "尼龙齿轮",),
        related=("mechanical/M-4801", "mechanical/M-4212", "mechanical/M-4213", "mechanical/M-4407",),
    ),
    PlannedCalculation(
        id="mechanical/L-4110",
        name="Wind load on light portal frames (GB 51022)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wind coefficients μw and characteristic wind pressures on the main frames of light gabled or monopitch portal frame buildings after GB 51022-2015 4.2: wind across and along the building, enclosed, partially enclosed and open, with end zones and the line loads of an inner frame."
        ),
        methods=("GB 51022-2015 Section 4.2.2, Tables 4.2.2-1 and 4.2.2-2",),
        keywords=("GB 51022", "portal frame wind load", "light steel building wind", "gabled frame wind coefficient", "end zone 1E 2E 3E 4E", "partially enclosed building wind", "门式刚架风荷载", "门式刚架风荷载系数", "主刚架横向风荷载系数", "主刚架纵向风荷载系数", "轻型房屋风荷载", "部分封闭式",),
        related=("mechanical/L-4111", "mechanical/L-4102", "mechanical/L-4003", "mechanical/L-5205",),
    ),
    PlannedCalculation(
        id="mechanical/L-4111",
        name="Wind load on purlins, girts and panels of portal frame buildings (GB 51022)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Wind coefficients μw and pressures on purlins, girts, roof and wall panels and their fixings of light portal frame buildings after GB 51022-2015 4.2: walls, gable, multispan gable, monopitch and sawtooth roofs and eaves overhangs, by zone and effective area, for suction and inward pressure."
        ),
        methods=("GB 51022-2015 Sections 4.2.2 and 4.2.3, Tables 4.2.2-3a to 4.2.2-7b",),
        keywords=("GB 51022", "purlin wind load", "girt wind load", "roof panel wind uplift", "cladding wind coefficient", "effective wind area", "sawtooth roof wind", "檩条风荷载", "墙梁风荷载", "屋面板风吸力", "围护结构风荷载系数", "有效风荷载面积", "挑檐风荷载系数", "锯齿形屋面风荷载",),
        related=("mechanical/L-4110", "mechanical/L-4007", "mechanical/L-4108",),
    ),
    PlannedCalculation(
        id="mechanical/L-8303",
        name="Equivalent static earthquake forces (NBC Canada 2025)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Base shear, floor forces and overturning moments of a building in Canada by the equivalent static force procedure of the National Building Code 2025, with the Seismic Category, R_d and R_o, higher mode factor and height limits taken from the tables."
        ),
        methods=("NBC Canada 2025 4.1.8.11",),
        keywords=("NBCC 2025 seismic", "National Building Code of Canada earthquake", "equivalent static force procedure Canada", "RdRo force modification factors", "higher mode factor Mv", "seismic category SC1 SC4 Canada", "加拿大规范地震作用", "加拿大等效静力法", "延性系数 Rd 超强系数 Ro",),
        related=("mechanical/L-6104", "mechanical/L-7104", "mechanical/L-8304", "mechanical/L-8305",),
    ),
    PlannedCalculation(
        id="mechanical/L-8304",
        name="Equivalent static earthquake forces (AS 1170.4, Australia)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Base shear and floor forces of a building in Australia by the equivalent static analysis of AS 1170.4-2007, with the hazard factor of the town, probability factor, spectral shape and ductility taken from the tables."
        ),
        methods=("AS 1170.4-2007 Section 6",),
        keywords=("AS 1170.4", "Australian earthquake code", "equivalent static analysis Australia", "hazard factor Z Sydney Melbourne Perth", "spectral shape factor Ch(T)", "structural ductility factor mu Sp", "澳洲地震作用", "澳大利亚规范 AS 1170.4", "地震危险系数 Z",),
        related=("mechanical/L-6104", "mechanical/L-7104", "mechanical/L-8303", "mechanical/L-8305",),
    ),
    PlannedCalculation(
        id="mechanical/M-1313",
        name="Fatigue check with the local elastic stress at a notch (FKM)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue limit of the notch surface for the elastic stress of a finite element model, from tensile strength, size, stress gradient and roughness, and the damage, life and stress reserve for one load or a load spectrum."
        ),
        methods=("FKM guideline local stress method as given in an open paper",),
        keywords=("FKM local stress", "notch stress fatigue", "finite element fatigue check", "pseudo-stress life curve", "stress gradient support factor", "load spectrum damage", "FKM örtliche Spannungen", "局部应力法", "有限元疲劳校核", "缺口应力疲劳", "FKM 局部应力", "应力梯度支撑系数",),
        related=("mechanical/M-1312", "mechanical/M-1314", "mechanical/M-1316", "mechanical/M-1310",),
    ),
    PlannedCalculation(
        id="mechanical/D-2102",
        name="Multiple effect evaporator with forward feed: steam and areas",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete design of a forward feed evaporator with two to five effects of equal area: live steam, steam economy, vapour, temperatures and mass fractions of every effect and the heating surface, from the heat balances with steam properties and boiling point rise."
        ),
        methods=("Heat balances with steam properties, equal areas",),
        keywords=("triple effect evaporator", "double effect evaporator", "forward feed evaporator", "multiple effect evaporator design", "equal area evaporator", "evaporator steam consumption effects", "三效蒸发器", "双效蒸发器", "并流蒸发", "多效蒸发计算", "等面积蒸发器",),
        related=("mechanical/D-2103", "mechanical/D-2101", "mechanical/D-2001", "mechanical/D-2105",),
    ),
    PlannedCalculation(
        id="mechanical/D-2103",
        name="Multiple effect evaporator with backward, mixed or parallel feed",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete design of an evaporator with two to five effects of equal area in which the liquid runs against the vapour, in any mixed order, or enters every effect on its own: steam, economy, vapour, temperatures, mass fractions and heating surface, with forward feed for comparison."
        ),
        methods=("Heat balances with steam properties, any liquid path",),
        keywords=("backward feed evaporator", "mixed feed evaporator", "parallel feed evaporator", "multiple effect evaporator feed arrangement", "backward versus forward feed", "逆流蒸发", "平流蒸发", "错流蒸发", "多效蒸发加料方式", "逆流加料",),
        related=("mechanical/D-2102", "mechanical/D-2101", "mechanical/D-2106",),
    ),
    PlannedCalculation(
        id="mechanical/D-3207",
        name="Crystallizers in series: crystal size distribution",
        tier="cloud",
        availability="hosted",
        summary=(
            "Mean, median and Sauter size, width of the distribution and magma density of the crystals leaving up to five mixed crystallizers in series, from the residence time, growth rate and nucleation rate of each stage."
        ),
        methods=("Population balance of stirred stages in series",),
        keywords=("MSMPR cascade", "crystallizers in series", "multistage crystallizer size distribution", "crystal size distribution cascade", "continuous crystallization stages", "多级串联结晶器", "多级MSMPR", "晶体粒度分布", "结晶器串联",),
        related=("mechanical/D-3201", "mechanical/D-3202", "mechanical/D-3208", "mechanical/D-3206",),
    ),
    PlannedCalculation(
        id="mechanical/D-3208",
        name="Crystallizer with fines destruction and classified product removal",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size distribution of a mixed crystallizer that dissolves its fines and lets coarse crystals leave faster: mean and median size, width, nucleation rate it needs, mass dissolved again, and the plain crystallizer for comparison."
        ),
        methods=("Population balance with size dependent removal",),
        keywords=("fines destruction", "fines dissolving crystallizer", "classified product removal", "DTB crystallizer size distribution", "R-z crystallizer model", "clear liquor advance", "细晶消除", "分级排料", "细晶溶解", "DTB结晶器粒度", "晶体粒度分布",),
        related=("mechanical/D-3201", "mechanical/D-3207", "mechanical/D-3202", "mechanical/D-3206",),
    ),
    PlannedCalculation(
        id="mechanical/D-3211",
        name="Batch cooling crystallizer: supersaturation, size and yield over the batch",
        tier="cloud",
        availability="hosted",
        summary=(
            "Simulates a stirred batch crystallizer during cooling with the moments of the population balance: peak supersaturation, yield, growth of the seeds, share and size of new crystals and width of the distribution, for linear or controlled cooling."
        ),
        methods=("Moments of the population balance, integrated over the batch",),
        keywords=("batch crystallization simulation", "population balance moments", "seeded cooling crystallization", "cooling profile crystallizer", "batch crystallizer nucleation growth", "method of moments", "间歇结晶", "矩方法", "粒数衡算", "降温曲线", "加晶种冷却结晶",),
        related=("mechanical/D-3209", "mechanical/D-3302", "mechanical/D-3104", "mechanical/D-3101",),
    ),
    PlannedCalculation(
        id="mechanical/D-4208",
        name="Rotary dryer: complete design in counter flow",
        tier="cloud",
        availability="hosted",
        summary=(
            "From the material and the gas temperatures to the whole dryer: gas flow, heater duty, shell diameter, heat transfer in three zones, length, speed, flights, residence time and filling, with checks of every step."
        ),
        methods=("Heat balance, transfer units and residence time",),
        keywords=("rotary dryer design", "rotary drum dryer sizing", "direct heat rotary dryer", "rotary dryer diameter and length", "rotary kiln dryer design", "转筒干燥器设计", "回转干燥机设计", "转筒干燥器尺寸", "滚筒烘干机选型", "回转圆筒干燥",),
        related=("mechanical/D-4201", "mechanical/D-4202", "mechanical/D-4203", "mechanical/D-4204", "mechanical/D-4207",),
    ),
    PlannedCalculation(
        id="mechanical/D-4305",
        name="Deep bed corn drying: simulation layer by layer",
        tier="cloud",
        availability="hosted",
        summary=(
            "Simulates hot air drying of shelled corn in a fixed bed, a crossflow column or a concurrent flow dryer: average, lowest and highest moisture, time to a target, grain temperature, exhaust air and heat per water."
        ),
        methods=("Thompson, Peart and Foster 1968",),
        keywords=("deep bed drying simulation", "corn dryer", "grain dryer", "maize drying time", "crossflow grain dryer", "concurrent flow grain dryer", "Thompson drying model", "深床干燥模拟", "玉米干燥", "粮食烘干机", "谷物干燥时间", "横流烘干", "顺流烘干",),
        related=("mechanical/D-1104", "mechanical/D-4007", "mechanical/D-4004", "mechanical/D-1001",),
    ),
    PlannedCalculation(
        id="mechanical/D-2104",
        name="Multiple effect evaporator with preheaters and condensate flash",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forward feed evaporator with two to five effects of equal area in which vapour from the effects preheats the feed and the condensate flashes from one effect to the next. The result is compared with the plain evaporator."
        ),
        methods=("Heat balances with vapour bleeding and condensate flash",),
        keywords=("evaporator feed preheater", "vapour bleeding evaporator", "condensate flash evaporator", "evaporator heat recovery", "steam economy improvement", "extra steam", "多效蒸发预热器", "抽汽预热", "冷凝水闪蒸", "额外蒸汽", "蒸发器节能",),
        related=("mechanical/D-2102", "mechanical/D-2103", "mechanical/D-2108", "mechanical/D-2201",),
    ),
    PlannedCalculation(
        id="mechanical/D-2204",
        name="Multistage flash plant, stage by stage: steam, brine flows and areas",
        tier="cloud",
        availability="hosted",
        summary=(
            "Balance of every stage of a multistage flash plant for seawater, with brine circulation and heat rejection stages or once-through: gain ratio, circulation, cooling water and the areas of condensers and brine heater, with the properties of seawater and its boiling point rise."
        ),
        methods=("Stage by stage balances with seawater properties",),
        keywords=("multistage flash design", "MSF stage by stage", "MSF heat transfer area", "heat rejection section", "heat recovery section", "once-through MSF", "brine recirculation MSF", "多级闪蒸设计", "多级闪蒸逐级计算", "热排放段", "热回收段", "闪蒸海水淡化传热面积",),
        related=("mechanical/D-2202", "mechanical/D-2201", "mechanical/D-2205", "mechanical/D-1201",),
    ),
    PlannedCalculation(
        id="mechanical/D-2205",
        name="Multiple effect distillation of seawater: gain ratio and area",
        tier="cloud",
        availability="hosted",
        summary=(
            "Low temperature multiple effect distillation with the same feed to each effect: distillate per steam, heating surface per effect and per distillate, brine, condenser and cooling water. Brine and distillate flash from effect to effect."
        ),
        methods=("Balances of every effect with equal areas",),
        keywords=("multiple effect distillation", "MED desalination", "low temperature MED", "MED gain output ratio", "MED specific area", "seawater evaporator effects", "低温多效蒸馏", "多效蒸馏海水淡化", "多效造水比", "LT-MED", "比传热面积",),
        related=("mechanical/D-2204", "mechanical/D-2102", "mechanical/D-2303", "mechanical/D-1201",),
    ),
    PlannedCalculation(
        id="mechanical/D-2302",
        name="Evaporator with mechanical vapour recompression: heat balance and area",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete balance of a single effect evaporator with vapour compressor and feed preheater: heating surface, power per tonne of water, live steam needed on top or vapour to vent, and the temperature of the preheated feed."
        ),
        methods=("Heat balance of evaporator, compressor and preheater",),
        keywords=("MVR evaporator design", "mechanical vapor recompression evaporator", "mechanical vapour compression distillation", "MVR heat balance", "MVR power consumption", "vapour compressor evaporator", "MVR蒸发器计算", "机械蒸汽再压缩蒸发器", "MVR热平衡", "MVR吨水电耗", "蒸汽压缩机蒸发", "MVR换热面积",),
        related=("mechanical/D-2301", "mechanical/D-2303", "mechanical/D-2101", "mechanical/D-2102",),
    ),
    PlannedCalculation(
        id="mechanical/D-5104",
        name="Countercurrent extraction with partly miscible liquids (Hunter-Nash)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ideal stages of a countercurrent extraction in a ternary system, or the raffinate for a number of stages, from measured tie lines. Solvent that dissolves in the raffinate and carrier that passes into the extract are part of the balances."
        ),
        methods=("Hunter and Nash, solved as balances",),
        keywords=("Hunter-Nash method", "ternary extraction stages", "triangular diagram extraction", "tie lines", "partially miscible solvent", "countercurrent extraction stages", "Hunter-Nash", "三元体系萃取", "三角相图萃取级数", "部分互溶萃取", "联结线", "逆流萃取级数",),
        related=("mechanical/D-5103", "mechanical/D-5106", "mechanical/D-5102",),
    ),
    PlannedCalculation(
        id="mechanical/D-6003",
        name="Countercurrent leaching with variable underflow, stage by stage",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ideal stages of a countercurrent leaching cascade, or its recovery for a number of stages, when the solids keep more or less solution as it gets richer. Each stage is balanced one after the other."
        ),
        methods=("Stage by stage balances of solution and solute",),
        keywords=("variable underflow leaching", "leaching stages stage by stage", "solid liquid extraction stages", "solution retained by solids", "oil extraction stages", "变底流浸取", "逐级浸取计算", "固液萃取级数", "底流含液量", "油脂浸出级数",),
        related=("mechanical/D-6002", "mechanical/D-6001", "mechanical/D-6005",),
    ),
    PlannedCalculation(
        id="mechanical/D-4502",
        name="Agitated contact dryer under vacuum: drying time by the penetration model",
        tier="cloud",
        availability="hosted",
        summary=(
            "Drying time, drying rates and end temperature of a granular bed that is mixed on a heated wall, as in paddle, disc, tray and drum dryers under vacuum. Between two mixings a drying front moves into the bed."
        ),
        methods=("Penetration model with a drying front between two mixings",),
        keywords=("vacuum contact dryer", "paddle dryer drying time", "agitated vacuum dryer", "penetration model", "conduction dryer", "indirect dryer", "rake dryer", "真空耙式干燥", "桨叶干燥机", "搅拌真空干燥时间", "渗透模型", "传导干燥", "圆盘干燥机",),
        related=("mechanical/D-4501", "mechanical/D-4503", "mechanical/D-4505",),
    ),
    PlannedCalculation(
        id="mechanical/D-5109",
        name="Metal solvent extraction and stripping circuit",
        tier="cloud",
        availability="hosted",
        summary=(
            "Steady state of a closed solvent extraction circuit: raffinate, loaded and stripped organic phase, rich electrolyte and every mixer-settler stage, from the isotherms, the flows and the stage efficiencies."
        ),
        methods=("Stage balances of both sections, coupled by the organic phase",),
        keywords=("solvent extraction circuit", "extraction and stripping", "copper solvent extraction", "mixer-settler", "McCabe-Thiele extraction stripping", "stripped organic", "loaded organic", "hydrometallurgy", "萃取与反萃回路", "溶剂萃取", "反萃取", "铜萃取", "混合澄清槽", "负载有机相", "湿法冶金",),
        related=("mechanical/D-5102", "mechanical/D-5103", "mechanical/D-5104",),
    ),
    PlannedCalculation(
        id="mechanical/D-6102",
        name="Supercritical extraction curve with broken and intact cells",
        tier="cloud",
        availability="hosted",
        summary=(
            "Extract over time from a fixed bed of milled plant material in supercritical carbon dioxide: constant rate, falling rate and slow diffusion from intact cells, with the time for a wanted yield."
        ),
        methods=("Broken and intact cell model after Sovová (1994)",),
        keywords=("supercritical extraction curve", "Sovova model", "broken and intact cells", "SFE kinetics", "supercritical CO2 extraction time", "extraction yield curve", "超临界萃取曲线", "Sovová模型", "破碎与完整细胞模型", "超临界CO2萃取时间", "萃取动力学",),
        related=("mechanical/D-6101", "mechanical/D-6103",),
    ),
    PlannedCalculation(
        id="mechanical/D-2006",
        name="Typical overall heat transfer coefficients of evaporators",
        tier="cloud",
        availability="hosted",
        summary=(
            "Range of the overall heat transfer coefficient for seven kinds of evaporator, and the range of the heating surface for a given duty. For a first estimate only."
        ),
        methods=("Table of typical values, NPTEL design of evaporators",),
        keywords=("evaporator heat transfer coefficient", "typical U value evaporator", "overall heat transfer coefficient range", "falling film evaporator U", "calandria U value", "蒸发器传热系数", "典型总传热系数", "蒸发器K值", "升膜蒸发器", "降膜蒸发器", "刮膜蒸发器",),
        related=("mechanical/D-2001", "mechanical/D-2009", "mechanical/D-2405",),
    ),
    PlannedCalculation(
        id="mechanical/D-2406",
        name="Circulation of a natural circulation evaporator",
        tier="cloud",
        availability="hosted",
        summary=(
            "Flow that circulates by itself through the heated tubes and the downtake of a calandria or long tube evaporator, with the inlet velocity, the vapour at the tube exit and where boiling starts."
        ),
        methods=("Balance of driving head and losses, integrated up the tube",),
        keywords=("natural circulation evaporator", "calandria circulation", "circulation velocity", "standard evaporator", "Robert evaporator", "thermosiphon evaporator", "circulation ratio", "自然循环蒸发器", "循环速度", "中央循环管蒸发器", "标准式蒸发器", "外加热式蒸发器", "循环倍率",),
        related=("mechanical/D-2405", "mechanical/D-2403", "mechanical/D-2001",),
    ),
    PlannedCalculation(
        id="mechanical/D-5311",
        name="Height of an extraction column with axial mixing",
        tier="cloud",
        availability="hosted",
        summary=(
            "Height of a countercurrent extraction column for a wanted raffinate when both phases mix along the column, from the diffusion model, next to the height for plug flow."
        ),
        methods=("Diffusion model with dispersion in both phases",),
        keywords=("axial mixing extraction column", "axial dispersion", "backmixing", "diffusion model", "Peclet number column height", "extraction column scale-up", "轴向混合", "轴向返混", "萃取塔高", "扩散模型", "萃取塔放大", "表观传质单元高度",),
        related=("mechanical/D-5310", "mechanical/D-5305", "mechanical/D-5103",),
    ),
    PlannedCalculation(
        id="mechanical/M-1112",
        name="Friction coefficients of material pairs, dry and greasy",
        tier="cloud",
        availability="hosted",
        summary=(
            "Static and sliding friction coefficients of 48 material pairs, dry or with one of 23 lubricants, with the lowest and highest test value, and the friction forces that follow from a normal force."
        ),
        methods=("Test values of Marks' Handbook as reprinted in NASA RP-1228",),
        keywords=("coefficient of friction table", "static friction coefficient steel on steel", "sliding friction coefficient", "friction coefficient cast iron bronze", "PTFE friction coefficient", "greasy friction coefficient", "摩擦系数表", "钢对钢摩擦系数", "静摩擦系数", "动摩擦系数", "材料副摩擦系数",),
        related=("mechanical/M-1415", "mechanical/M-1416", "mechanical/M-3301",),
    ),
    PlannedCalculation(
        id="mechanical/M-2017",
        name="Shaft steels: strength, fatigue limit and allowable stress",
        tier="cloud",
        availability="hosted",
        summary=(
            "Typical tensile, yield and fatigue strength of 26 SAE carbon and alloy steels for shafts, from 1018 to 4340, and the allowable bending stress for a wanted life, fatigue factor and safety."
        ),
        methods=("NASA RP-1123 table of shaft steels and S-N line",),
        keywords=("shaft material properties", "shaft steel strength", "SAE 1045 properties", "4140 fatigue limit", "4340 yield strength", "allowable stress shaft steel", "轴的常用材料", "轴的许用应力", "1045 钢 强度", "4140 疲劳极限", "轴用钢材性能",),
        related=("mechanical/M-1103", "mechanical/M-2007", "mechanical/M-2009",),
    ),
    PlannedCalculation(
        id="mechanical/M-4218",
        name="Tooth flank fracture of case-hardened gears: exposure below the flank",
        tier="cloud",
        availability="hosted",
        summary=(
            "Highest material exposure inside the tooth below a rolling flank contact, from contact pressure, relative radius, hardness curve and residual stress, with its depth and the contact pressure that is allowed."
        ),
        methods=("Material exposure below the flank, after open papers on ISO/TS 6336-4",),
        keywords=("tooth flank fracture", "tooth flank breakage", "subsurface fatigue gear", "ISO/TS 6336-4", "case hardening depth check", "material exposure", "Flankenbruch", "Zahnflankenbruch", "齿面断裂", "齿面次表面疲劳", "渗碳层深度校核", "深层疲劳",),
        related=("mechanical/M-4212", "mechanical/M-4213", "mechanical/M-1401", "mechanical/M-1310",),
    ),
    PlannedCalculation(
        id="mechanical/M-4406",
        name="Slow-speed wear of lubricated gears: flank loss and service life (Winter and Plewe)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Flank wear of slow spur and helical gears from the oil film thickness, the contact stress, the size and the sliding of the teeth, with the wear after the running time and the life until the allowed wear."
        ),
        methods=("Winter and Plewe wear coefficient from the oil film thickness",),
        keywords=("slow speed gear wear", "low speed wear of gears", "gear abrasive wear life", "Plewe wear coefficient", "Verschleiß Zahnrad", "Langsamlaufverschleiß", "wear of ring gear", "低速磨损", "齿轮磨损寿命", "齿面磨损量", "开式齿轮磨损", "齿面磨掉", "慢速大齿轮磨损",),
        related=("mechanical/M-4404", "mechanical/M-4405", "mechanical/M-4212", "mechanical/M-4218",),
    ),
    PlannedCalculation(
        id="mechanical/M-4502",
        name="Face-milled spiral and Zerol bevel gear geometry",
        tier="cloud",
        availability="hosted",
        summary=(
            "Blank dimensions of a spiral or Zerol bevel gear set with parallel tooth depth, the blade point radii of the face-mill cutters, and the basic machine settings of a conjugate pair."
        ),
        methods=("Face-milled geometry after Stadtfeld, Gear Technology 2015",),
        keywords=("spiral bevel gear geometry", "Zerol bevel gear", "face milled bevel gear", "bevel gear blank dimensions", "cutter radius spiral bevel", "machine settings bevel gear", "Spiralkegelrad Geometrie", "弧齿锥齿轮几何", "零度锥齿轮", "螺旋锥齿轮尺寸", "铣刀盘半径",),
        related=("mechanical/M-4501", "mechanical/M-4504", "mechanical/M-4505",),
    ),
    PlannedCalculation(
        id="mechanical/M-4609",
        name="Double-enveloping (globoid) worm gear geometry",
        tier="cloud",
        availability="hosted",
        summary=(
            "Main dimensions of a double-enveloping worm gear from centre distance and numbers of teeth: diameters, pitch, lead angle, base circle, tooth depth, worm length and the arc of the worm."
        ),
        methods=("Double-enveloping worm gear dimensions after open sources",),
        keywords=("double enveloping worm gear", "globoid worm", "hourglass worm", "cone drive geometry", "Globoidschnecke", "base circle worm gear", "环面蜗杆", "包络环面蜗杆", "直廓环面蜗杆", "球面蜗杆尺寸",),
        related=("mechanical/M-4601", "mechanical/M-4602", "mechanical/M-4603",),
    ),
    PlannedCalculation(
        id="mechanical/M-1106",
        name="SAE carbon and alloy steels: strength by condition and bar size",
        tier="cloud",
        availability="hosted",
        summary=(
            "Typical tensile and yield strength, elongation, reduction of area, Brinell hardness and Izod energy of 11 SAE steels from 1018 to 8620, hot rolled, annealed, normalized, quenched and tempered or case hardened, for bars up to 4 in."
        ),
        methods=("EMJ reference book, mechanical properties of steel bars",),
        keywords=("SAE steel properties", "AISI steel strength", "4140 4142 strength", "4340 strength", "8620 core strength", "mass effect", "quenched and tempered strength by size", "1018 yield strength", "美标钢材性能", "美标碳钢 合金钢 强度", "调质钢 尺寸效应", "4140 屈服强度", "SAE 钢 硬度",),
        related=("mechanical/M-2017", "mechanical/M-1103", "mechanical/M-1105",),
    ),
    PlannedCalculation(
        id="mechanical/M-2207",
        name="Parallel keys: surface pressure and safety after method B of DIN 6892",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressure on shaft keyway, hub keyway and key for the lasting and the maximum torque, with chamfers, uneven load along the key, stepped hubs, one or two keys and the friction of the fit, and the safety of each part."
        ),
        methods=("DIN 6892 method B as given in the eAssistant handbook",),
        keywords=("parallel key calculation", "DIN 6892 method B", "key surface pressure", "keyway bearing stress", "feather key strength", "load distribution factor key", "two keys", "平键强度", "平键挤压应力", "键连接计算", "DIN 6892", "键槽压强",),
        related=("mechanical/M-2201", "mechanical/M-2203", "mechanical/M-4205",),
    ),
    PlannedCalculation(
        id="mechanical/M-4205",
        name="Application factor K_A of gear drives (DIN 3990-1 and ship rules)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Application factor for the shocks of the driving and the driven machine, from the names of the machines or their shock class, or from the ship rules for main and auxiliary gears, and the equivalent torque."
        ),
        methods=("DIN 3990-1 table and ship rules for the application factor",),
        keywords=("application factor", "K_A", "service factor gear", "shock factor", "DIN 3990", "ISO 6336-6 application factor", "gear overload factor", "使用系数", "工况系数", "KA", "齿轮使用系数", "冲击系数",),
        related=("mechanical/M-4212", "mechanical/M-4213", "mechanical/M-4204", "mechanical/M-4216",),
    ),
    PlannedCalculation(
        id="mechanical/M-4215",
        name="Thin gear rims and internal gears: fillet stresses and safety against rim cracks (DNV 41.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Rim bending, tension and tooth bending at the 75° tangent of the root fillets of a thin rim, an internal gear or a planet, the permissible stress ranges, and the simple thin rim factor Y_B for comparison."
        ),
        methods=("DNV Classification Notes 41.2, thin rims",),
        keywords=("thin rim gear", "rim thickness factor", "internal gear root stress", "annulus stress", "ring gear strength", "planet gear rim", "Y_B factor", "薄轮缘齿轮", "内齿圈强度", "齿圈断裂", "轮缘厚度系数", "行星齿轮轮缘",),
        related=("mechanical/M-4213", "mechanical/M-4214", "mechanical/M-4217", "mechanical/M-4216",),
    ),
    PlannedCalculation(
        id="mechanical/M-4216",
        name="Gear life under a load spectrum (Miner sum, DNV 41.2 curves)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Damage sums of the flanks and the tooth root of one gear for a table of torques and load cycles, the real safety factors for this spectrum, the life compared with the planned one, and equivalent torques."
        ),
        methods=("DNV Classification Notes 41.2, load spectrum",),
        keywords=("gear load spectrum", "gear cumulative damage", "Palmgren-Miner gear", "ISO 6336-6", "gear service life", "equivalent torque gear", "齿轮载荷谱", "齿轮累积损伤", "齿轮寿命", "变载荷齿轮", "等效扭矩",),
        related=("mechanical/M-4212", "mechanical/M-4213", "mechanical/M-4217", "mechanical/M-1306", "mechanical/M-1308",),
    ),
    PlannedCalculation(
        id="mechanical/M-4217",
        name="Gear static strength under rare peak loads (DNV 41.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Static safety of the flanks and the tooth root of one gear for up to 1000 peak loads, such as starting, braking or short circuit, from the stresses of the normal rating, and the largest overload that the gear can take."
        ),
        methods=("DNV Classification Notes 41.2, static strength",),
        keywords=("gear static strength", "gear overload", "peak torque gear", "gear yielding", "static safety factor gear", "jacking gear", "ISO 6336 static", "齿轮静强度", "齿轮过载", "尖峰载荷", "启动扭矩校核", "齿根屈服",),
        related=("mechanical/M-4212", "mechanical/M-4213", "mechanical/M-4214", "mechanical/M-4216",),
    ),
    PlannedCalculation(
        id="mechanical/M-4506",
        name="Spiral bevel gears: contact stress and safety against pitting (DNV 41.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Contact stress of a spiral bevel gear pair on its virtual helical gears at mid-face, the pitting strength of pinion and wheel with oil, speed, roughness, hardness and life, the safety factors and the torque limit."
        ),
        methods=("DNV Classification Notes 41.2, bevel gears",),
        keywords=("bevel gear contact strength", "spiral bevel gear pitting", "ISO 10300-2", "DNV classification note 41.2", "bevel gear surface durability", "marine bevel gear", "锥齿轮接触强度", "弧齿锥齿轮", "螺旋锥齿轮点蚀", "伞齿轮齿面强度", "船用齿轮",),
        related=("mechanical/M-4507", "mechanical/M-4505", "mechanical/M-4502", "mechanical/M-4504", "mechanical/M-4212",),
    ),
    PlannedCalculation(
        id="mechanical/M-4507",
        name="Spiral bevel gears: tooth root stress and safety against breakage (DNV 41.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tooth root stress of a spiral bevel gear pair on its virtual spur gears at mid-face, the root strength of pinion and wheel with notch, surface, size, load reversal and life, the safety factors and the torque limit."
        ),
        methods=("DNV Classification Notes 41.2, bevel gears",),
        keywords=("bevel gear bending strength", "spiral bevel tooth root stress", "ISO 10300-3", "DNV classification note 41.2", "bevel gear tooth breakage", "marine bevel gear", "锥齿轮弯曲强度", "弧齿锥齿轮", "螺旋锥齿轮断齿", "伞齿轮齿根强度", "船用齿轮",),
        related=("mechanical/M-4506", "mechanical/M-4505", "mechanical/M-4502", "mechanical/M-4504", "mechanical/M-4213",),
    ),
    PlannedCalculation(
        id="mechanical/M-6408",
        name="Wire ropes over sheaves: bending cycles until discard and breakage (Feyrer)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of simple bending cycles that a running wire rope lasts, as mean value and with at most 10 % failures, for 11 rope constructions, from rope force, sheave diameter, bending length and groove."
        ),
        methods=("Feyrer bending cycle formula for wire ropes over sheaves",),
        keywords=("wire rope bending fatigue", "rope life over sheaves", "Feyrer equation", "bending cycles wire rope", "rope discard number", "crane rope life", "D/d ratio rope life", "钢丝绳弯曲寿命", "钢丝绳疲劳寿命", "弯曲次数", "滑轮直径比", "钢丝绳报废",),
        related=("mechanical/M-6409", "mechanical/M-6413", "mechanical/M-6410",),
    ),
    PlannedCalculation(
        id="mechanical/M-5010",
        name="Standard diameter and tolerance of spring wire (EN 10270-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Picks the standard diameter of cold drawn spring wire next to a calculated one, with its tolerance, its neighbours in the series and the effect on the spring rate and the stress."
        ),
        methods=("IS 4454-1 tables of standard wire diameters and their tolerances",),
        keywords=("standard spring wire sizes", "preferred wire diameters", "spring wire diameter tolerance", "EN 10270-1 diameter tolerance", "IS 4454-1", "music wire metric sizes", "wire ovality", "弹簧钢丝 标准直径", "标准线径系列", "弹簧线径 公差", "GB/T 4357",),
        related=("mechanical/M-5001", "mechanical/M-5002", "mechanical/M-5003", "mechanical/M-5101",),
    ),
    PlannedCalculation(
        id="mechanical/M-5304",
        name="Manufacturing tolerances of torsion springs (GB/T 1239.3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tolerances of the torque, the coil diameter, the free angle, the free length and the arms of a cold coiled torsion spring in three grades of accuracy."
        ),
        methods=("GB/T 1239.3 tables of torsion spring tolerances",),
        keywords=("torsion spring tolerance", "torsion spring torque tolerance", "free angle tolerance", "GB/T 1239.3", "DIN 2194", "torsion spring manufacturing grade", "spring coil diameter tolerance", "扭转弹簧 制造公差", "扭簧 公差", "扭簧 扭矩偏差", "扭簧 自由角度公差", "弹簧 精度等级",),
        related=("mechanical/M-5301", "mechanical/M-5302", "mechanical/M-5303",),
    ),
    PlannedCalculation(
        id="mechanical/M-8213",
        name="Groove of a reciprocating hydraulic seal (ISO 7425 style)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Groove diameter, width and radius, the O-ring section, the largest clearance and the lead-in chamfer for a PTFE rod or piston seal that is energised by an O-ring."
        ),
        methods=("Trelleborg installation tables of rod and piston seals",),
        keywords=("hydraulic seal groove dimensions", "ISO 7425", "ISO 5597", "Stepseal groove", "Glyd Ring groove", "rod seal housing", "piston seal housing", "PTFE seal groove", "extrusion gap rod seal", "液压密封沟槽尺寸", "往复密封 沟槽", "斯特封 沟槽", "格莱圈 沟槽", "活塞杆密封 沟槽",),
        related=("mechanical/M-8201", "mechanical/M-8203", "mechanical/M-8206",),
    ),
    PlannedCalculation(
        id="mechanical/M-1004",
        name="Choose a preferred fit from the clearance or interference you allow",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds which of the ten preferred fits, from H11/c11 to H7/u6, stays between the least and the most clearance you allow, with its limit deviations and the same fit on the other basis."
        ),
        methods=("Search of the preferred ISO fits by the limits of clearance",),
        keywords=("choose a fit", "preferred fits selection", "which ISO fit for clearance", "hole basis to shaft basis conversion", "H7/g6 or H8/f7", "recommended fits", "优先配合 选择", "常用配合推荐", "基孔制 基轴制 换算", "按间隙选配合", "按过盈量选配合",),
        related=("mechanical/M-1006", "mechanical/M-1002", "mechanical/M-1003", "mechanical/M-1014", "mechanical/M-2401",),
    ),
    PlannedCalculation(
        id="mechanical/M-1005",
        name="Inch fits RC, LC, LT, LN and FN: limits of hole and shaft (ANSI B4.1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Limits of hole and shaft and the largest and smallest clearance or interference of the 34 inch fits RC1 to RC9, LC1 to LC11, LT1 to LT6, LN1 to LN3 and FN1 to FN5, for sizes up to 19.69 in."
        ),
        methods=("ANSI B4.1 tables of inch fits",),
        keywords=("ANSI B4.1", "ASME B4.1 inch fits", "RC running and sliding fit", "LC locational clearance fit", "LT transition fit", "LN locational interference fit", "FN force and shrink fit", "FN2 press fit interference", "RC4 clearance", "英制配合", "RC LC LT LN FN 配合", "美标英制公差配合", "英制过盈配合 FN2",),
        related=("mechanical/M-1003", "mechanical/M-1006", "mechanical/M-1014", "mechanical/M-2401",),
    ),
    PlannedCalculation(
        id="mechanical/M-1006",
        name="Preferred metric fits: limits of hole and shaft (ANSI B4.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Limits of hole and shaft and the largest and smallest clearance of the ten preferred metric fits, from loose running to force fit, on the hole basis or the shaft basis, for sizes up to 500 mm."
        ),
        methods=("ANSI B4.2 tables of preferred metric fits",),
        keywords=("ANSI B4.2", "preferred metric fits", "H7/g6 sliding fit limits", "H7/p6 press fit limits", "H8/f7 running fit", "locational clearance fit", "medium drive fit", "force fit H7/u6", "优先配合", "美标公制配合", "H7/g6 极限间隙", "H7/p6 过盈量",),
        related=("mechanical/M-1002", "mechanical/M-1003", "mechanical/M-1004", "mechanical/M-2401",),
    ),
    PlannedCalculation(
        id="mechanical/M-2202",
        name="Inch keys and keyseats for a shaft diameter (ANSI B17.1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Width and height of the square or rectangular inch key for a shaft from 5/16 to 13 in, the depth of the keyseat, the dimensions to measure on shaft and hub, and the stresses in the key."
        ),
        methods=("ANSI B17.1 tables of keys and keyseats",),
        keywords=("ANSI B17.1", "ASME B17.1 key size", "inch key size for shaft diameter", "keyway dimensions inch", "keyseat depth", "square key rectangular key", "keyway depth S and T dimension", "英制平键尺寸", "英制键槽 尺寸", "美标 平键 键槽深度",),
        related=("mechanical/M-2201", "mechanical/M-2203", "mechanical/M-2205",),
    ),
    PlannedCalculation(
        id="mechanical/M-4403",
        name="Gear micropitting: specific oil film and safety factor",
        tier="cloud",
        availability="hosted",
        summary=(
            "Specific oil film along the path of contact of a spur or helical gear pair with the film equation of ISO/TS 6336-22, and the safety against micropitting from the failure load stage of the oil."
        ),
        methods=("Local film thickness and permissible film after open papers on ISO/TS 6336-22",),
        keywords=("micropitting", "grey staining", "gray staining", "frosting of gear teeth", "ISO/TS 6336-22", "ISO/TR 15144-1", "specific lubricant film thickness", "FVA 54 micropitting test", "failure load stage SKS", "lambda ratio gear teeth", "齿轮微点蚀", "灰斑", "微点蚀安全系数", "比膜厚",),
        related=("mechanical/M-4401", "mechanical/M-4402", "mechanical/M-4404", "mechanical/M-4405",),
    ),
    PlannedCalculation(
        id="mechanical/M-3304",
        name="Journal bearing with full oil film: load, friction, oil flow and temperature (ISO 7902)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Film temperature, eccentricity, smallest film, friction power and oil flow of a plain journal bearing with an arc of 360°, 180°, 150°, 120° or 90°, cooled by air or by the oil, with the tables of ISO 7902-2."
        ),
        methods=("ISO 7902-1 procedure with the ISO 7902-2 tables",),
        keywords=("ISO 7902", "DIN 31652", "journal bearing calculation", "Sommerfeld number table", "partial arc bearing", "hydrodynamic plain bearing heat balance", "minimum film thickness journal bearing", "oil flow journal bearing", "滑动轴承计算", "动压径向滑动轴承", "液体动压滑动轴承", "索氏数", "部分瓦轴承", "最小油膜厚度", "GB/T 21466",),
        related=("mechanical/M-3305", "mechanical/M-3306", "mechanical/M-3301", "mechanical/M-3308",),
    ),
    PlannedCalculation(
        id="mechanical/M-3305",
        name="Smallest allowed oil film of a journal bearing (ISO 7902-3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Limit of the oil film thickness of a plain journal bearing from the empirical table for shaft diameter and speed, and from roughness, tilt, bending and waviness of the surfaces."
        ),
        methods=("ISO 7902-3 table and roughness, tilt and bending of the surfaces",),
        keywords=("minimum permissible film thickness", "h_lim plain bearing", "ISO 7902-3", "DIN 31652-3", "transition to mixed friction film thickness", "bearing waviness", "allowable oil film thickness", "许用最小油膜厚度", "滑动轴承油膜厚度限值", "最小油膜厚度许用值", "轴承表面波纹度",),
        related=("mechanical/M-3304", "mechanical/M-3306", "mechanical/M-3307",),
    ),
    PlannedCalculation(
        id="mechanical/M-2021",
        name="Shaft system check: shaft fatigue, bearing life and key from one set of loads",
        tier="cloud",
        availability="hosted",
        summary=(
            "A shaft with one gear, two rolling bearings and a coupling end: gear forces, bearing reactions, fatigue and yield safety of all sections, life of both bearings, key pressure, and the torque that the weakest part allows."
        ),
        methods=("own statics, NASA RP-1123 shaft fatigue, ISO 281 bearing life and key pressure",),
        keywords=("shaft system", "shaft design check", "gear shaft", "shaft with bearings and key", "gearbox shaft", "weakest part of a shaft", "轴系校核", "轴系设计", "轴、轴承和键", "齿轮轴校核", "减速器轴", "轴承寿命",),
        related=("mechanical/M-2003", "mechanical/M-2007", "mechanical/M-3005", "mechanical/M-3101", "mechanical/M-2205", "mechanical/M-1301",),
    ),
    PlannedCalculation(
        id="mechanical/M-4509",
        name="Spiral bevel gears: scuffing by the flash temperature (DNV 41.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Flash temperature along the path of contact of a spiral bevel gear pair, tooth and contact temperature, the scuffing temperature from the FZG load stage of the oil, and the safety against scuffing."
        ),
        methods=("DNV Classification Notes 41.2, flash temperature of bevel gears",),
        keywords=("bevel gear scuffing", "spiral bevel gear scoring", "flash temperature bevel gear", "ISO/TR 13989", "ISO/TS 10300-20", "DNV classification note 41.2", "FZG load stage", "scuffing temperature", "锥齿轮胶合", "弧齿锥齿轮胶合", "螺旋锥齿轮闪温", "伞齿轮胶合强度", "锥齿轮闪温法",),
        related=("mechanical/M-4506", "mechanical/M-4507", "mechanical/M-4401", "mechanical/M-4502", "mechanical/M-1419",),
    ),
    PlannedCalculation(
        id="mechanical/M-4607",
        name="Wear rating of a worm gear pair (AGMA 6034)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Allowable output torque, output power and input power of a cylindrical worm gear pair with a bronze wheel and a hardened steel worm by the wear rating of ANSI/AGMA 6034, with friction loss and efficiency."
        ),
        methods=("AGMA 6034 wear rating of worm gears with size, ratio and velocity factors",),
        keywords=("AGMA 6034", "worm gear rating", "worm gear power rating", "worm gear torque capacity", "worm gearbox wear rating", "bronze worm wheel", "ratio correction factor", "worm gear efficiency AGMA", "蜗杆传动额定功率", "蜗轮磨损强度", "蜗轮许用转矩", "蜗杆减速器功率", "美标蜗杆",),
        related=("mechanical/M-4601", "mechanical/M-4603", "mechanical/M-4604", "mechanical/M-4605",),
    ),
    PlannedCalculation(
        id="mechanical/M-4708",
        name="Planetary gear set strength: pitting and tooth breakage of sun, planets and ring (DNV 41.2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Contact and tooth root stress in both meshes of a planetary stage from the sun torque, with load sharing, planets bent both ways and the internal ring gear, the safety factors of all gears and the torque limit."
        ),
        methods=("DNV 41.2 flank and root rating of both meshes with load sharing",),
        keywords=("planetary gear strength", "epicyclic gear rating", "planet gear bending", "ring gear strength", "sun gear pitting", "ISO 6336 planetary", "行星齿轮强度", "行星传动强度校核", "太阳轮接触强度", "行星轮弯曲强度", "内齿圈强度", "行星减速器",),
        related=("mechanical/M-4703", "mechanical/M-4705", "mechanical/M-4702", "mechanical/M-4212", "mechanical/M-4213", "mechanical/M-4215",),
    ),
    PlannedCalculation(
        id="mechanical/M-5406",
        name="Fatigue life of a disc spring",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of load cycles of a disc spring (Belleville washer) between two deflections from the stresses at its lower face and the strength diagrams of DIN 2093, with the largest stroke for a required life."
        ),
        methods=("DIN 2092 stresses at the lower face and the fatigue diagrams of DIN 2093",),
        keywords=("disc spring fatigue", "Belleville washer fatigue life", "Belleville spring cycles", "DIN 2093", "DIN EN 16983", "DIN EN 16984", "EN 16984", "disc spring endurance", "disc spring service life", "碟簧疲劳寿命", "碟形弹簧疲劳", "碟簧循环次数", "碟簧疲劳强度", "GB/T 1972",),
        related=("mechanical/M-5401", "mechanical/M-5404", "mechanical/M-5407",),
    ),
    PlannedCalculation(
        id="mechanical/M-2310",
        name="Involute spline strength: tooth sides, tooth shear, shaft and hub",
        tier="cloud",
        availability="hosted",
        summary=(
            "Complete strength check of an involute spline after Dudley: pressure and wear of the tooth sides, shear of the teeth, torsion of the shaft under the teeth and bursting of the hub, with factors for shock, misalignment and life, and the torque that the weakest part allows."
        ),
        methods=("Dudley formulas for shear, compression, wear and bursting of splines with Lewis bending",),
        keywords=("spline strength", "spline load capacity", "Dudley spline", "spline wear life", "spline fatigue life factor", "spline misalignment", "bursting of internal spline", "GB/T 17855", "花键强度", "花键承载能力", "渐开线花键强度", "花键磨损", "内花键胀裂", "花键齿面压力",),
        related=("mechanical/M-2307", "mechanical/M-2312", "mechanical/M-2313", "mechanical/M-2301",),
    ),
    PlannedCalculation(
        id="mechanical/L-5211",
        name="Ground snow load, wind pressure and temperature by Canadian place (NBC 2025)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Climatic design data of 680 places in Canada from Table C-2 of the National Building Code 2025: ground snow and rain load, hourly wind pressure, winter wind and temperature for drifts, design temperatures and rain."
        ),
        methods=("NBC Canada 2025 Table C-2",),
        keywords=("NBC 2025 Table C-2", "NBCC climatic data", "ground snow load by city Canada", "hourly wind pressure by city Canada", "Ss Sr q50 Toronto Montreal Vancouver Calgary", "1/500 wind pressure", "1/1000 snow load", "Canadian design temperature January July", "加拿大城市雪压风压", "加拿大气候设计数据", "多伦多 温哥华 蒙特利尔 雪荷载 风压",),
        related=("mechanical/L-8303", "mechanical/L-5201",),
    ),
    PlannedCalculation(
        id="mechanical/A-1101",
        name="Design strength of aluminium alloys, heat-affected zones and welds (GB 50429)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design strength in tension, compression, bending and shear of 6061, 6063, 6063A, 5083, 3003 and 3004 aluminium, of the heat-affected zone beside welds and of the welds themselves, from GB 50429-2007."
        ),
        methods=("GB 50429-2007 tables 4.3.4 and 4.3.6",),
        keywords=("GB 50429 design strength table", "6061-T6 design strength Chinese code", "6063-T5 design strength China", "aluminium weld design strength GB 50429", "铝合金 强度设计值 表", "6061-T6 强度设计值", "6063-T5 强度设计值", "铝合金 热影响区 强度设计值", "铝合金 焊缝 强度设计值",),
        related=("mechanical/A-1102", "mechanical/A-6003", "mechanical/A-1001", "mechanical/A-1201",),
    ),
    PlannedCalculation(
        id="mechanical/A-1102",
        name="Minimum proof and tensile strength of structural aluminium products (GB 50429 appendix A)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Minimum 0.2 % proof strength, tensile strength and elongation of Chinese aluminium plate, strip, bar, tube and profiles by alloy, temper and size, with the design strengths that follow, from appendix A of GB 50429-2007."
        ),
        methods=("GB 50429-2007 appendix A",),
        keywords=("GB 50429 appendix A", "6061-T6 proof strength extrusion China", "6063-T6 minimum tensile strength", "3004 H34 sheet strength", "characteristic strength aluminium Chinese code", "铝合金 强度标准值 附录A", "铝合金 名义屈服强度 f0.2", "铝合金板 力学性能 标准值", "铝合金型材 抗拉强度 标准值",),
        related=("mechanical/A-1101", "mechanical/A-1001", "mechanical/A-1201",),
    ),
    PlannedCalculation(
        id="mechanical/A-1103",
        name="Strength of aluminium sheet and plate with heat-affected zone (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Proof and tensile strength of aluminium sheet, strip and plate by alloy, temper and thickness, with the strengths beside a weld, the buckling class and the hardening exponent, from table 3.2a of EN 1999-1-1:2007."
        ),
        methods=("EN 1999-1-1:2007 table 3.2a",),
        keywords=("EN 1999-1-1 table 3.2a", "5083-H22 plate strength Eurocode 9", "6082-T6 plate proof strength HAZ", "aluminium sheet characteristic strength Eurocode", "buckling class aluminium plate", "欧标 铝板 强度 热影响区", "欧标 铝合金 屈曲类别 板材", "EN 1999 表3.2a",),
        related=("mechanical/A-1104", "mechanical/A-1203", "mechanical/A-1204", "mechanical/A-6404",),
    ),
    PlannedCalculation(
        id="mechanical/A-1104",
        name="Strength of aluminium extrusions and drawn tube with heat-affected zone (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Proof and tensile strength of extruded aluminium profiles, tube, rod and bar and of drawn tube by alloy, temper and thickness, with the strengths beside a weld, the buckling class and the hardening exponent, from table 3.2b of EN 1999-1-1:2007."
        ),
        methods=("EN 1999-1-1:2007 table 3.2b",),
        keywords=("EN 1999-1-1 table 3.2b", "6082-T6 extrusion proof strength", "6060-T66 characteristic strength", "6063-T6 fo fu haz Eurocode 9", "EN AW-6005A T6 hollow profile strength", "欧标 铝型材 强度 热影响区", "欧标 6082-T6 屈服强度", "EN 1999 表3.2b",),
        related=("mechanical/A-1103", "mechanical/A-1203", "mechanical/A-1204", "mechanical/A-6404",),
    ),
    PlannedCalculation(
        id="mechanical/A-1105",
        name="Strength of aluminium forgings with heat-affected zone (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Proof and tensile strength of forgings in 5754, 5083 and 6082 along and across the grain, with the strengths beside a weld and the buckling class, from table 3.2c of EN 1999-1-1:2007."
        ),
        methods=("EN 1999-1-1:2007 table 3.2c",),
        keywords=("EN 1999-1-1 table 3.2c", "6082-T6 forging strength", "aluminium forging characteristic strength Eurocode", "欧标 铝合金锻件 强度", "EN 1999 表3.2c",),
        related=("mechanical/A-1103", "mechanical/A-1104", "mechanical/A-1106",),
    ),
    PlannedCalculation(
        id="mechanical/A-1106",
        name="Strength and stress check of aluminium castings (EN 1999-1-1 annex C)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Characteristic and design strength of gravity castings such as EN AC-42100-T6 by alloy, casting process and temper, and the check of the equivalent stress, from table 3.3 and annex C of EN 1999-1-1:2007."
        ),
        methods=("EN 1999-1-1:2007 table 3.3 and annex C",),
        keywords=("EN 1999-1-1 table 3.3 castings", "EN AC-42100 T6 design strength", "cast aluminium design Eurocode 9 annex C", "aluminium casting equivalent stress check", "欧标 铝铸件 强度", "铸造铝合金 设计强度 等效应力", "EN AC-43300 砂型 强度",),
        related=("mechanical/A-1104", "mechanical/A-1105", "mechanical/A-1004",),
    ),
    PlannedCalculation(
        id="mechanical/A-1107",
        name="Minimum strengths of aluminum products (US specification, 1967)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Minimum tensile, compressive, shear and bearing strengths and the modulus of aluminum sheet, plate, extrusions, bar, tube and pipe by alloy, temper and thickness, from table 3.3.1a of the US specification of 1967. An old edition, for reference only."
        ),
        methods=("Aluminum Association specification of 1967, table 3.3.1a",),
        keywords=("6061-T6 minimum mechanical properties Aluminum Association", "aluminum alloy Ftu Fty Fcy Fsu table", "6063-T5 yield strength ksi extrusion", "5083-H321 plate strength ksi", "bearing strength aluminum alloy Fbu Fby", "美标 铝合金 最低强度 表", "6061-T6 美标 屈服强度 抗拉强度", "美国铝业协会 1967 材料强度",),
        related=("mechanical/A-1006", "mechanical/A-1205", "mechanical/A-3201", "mechanical/A-6201",),
    ),
    PlannedCalculation(
        id="mechanical/A-1109",
        name="Strengths and permissible stresses of Indian aluminium alloys (IS 8147)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Minimum strengths, modulus and density of 64430, 65032, 63400, 54300 and four secondary alloys by condition, form and thickness, with the permissible stresses in tension, compression, bending, shear and bearing, from IS 8147:1976."
        ),
        methods=("IS 8147:1976 tables 1, 4, 24 and 25",),
        keywords=("IS 8147 table 4 permissible stress", "64430 WP permissible stress", "63400 WP allowable stress aluminium India", "IS 8147 table 1 principal alloys", "H30 WP aluminium proof stress", "印标 铝合金 许用应力 表", "IS 8147 64430 强度", "印度 铝合金 63400 许用应力",),
        related=("mechanical/A-1113", "mechanical/A-1007", "mechanical/A-2401", "mechanical/A-1207",),
    ),
    PlannedCalculation(
        id="mechanical/A-6003",
        name="Design strength of bolts and rivets in aluminium joints (GB 50429)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design strength in tension, shear and bearing for aluminium, stainless and steel bolts and aluminium rivets in aluminium members, and the plate thickness at which bearing equals single shear, from GB 50429-2007."
        ),
        methods=("GB 50429-2007 table 4.3.5",),
        keywords=("GB 50429 bolt design strength", "A2-70 bolt aluminium structure strength China", "aluminium rivet shear strength GB 50429", "bearing strength 6061-T6 bolt", "铝合金结构 螺栓 强度设计值", "不锈钢螺栓 A2-70 强度设计值", "铝合金铆钉 抗剪强度设计值", "铝合金 孔壁承压 强度设计值",),
        related=("mechanical/A-6001", "mechanical/A-6002", "mechanical/A-1101",),
    ),
    PlannedCalculation(
        id="mechanical/A-6404",
        name="Weld metal strength for aluminium by alloy and filler (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Characteristic strength of the weld metal for an aluminium alloy, or a joint of two alloys, with filler 5356, 4043A and similar wires, and the design stresses of butt welds, from table 8.8 of EN 1999-1-1:2007."
        ),
        methods=("EN 1999-1-1:2007 table 8.8",),
        keywords=("EN 1999-1-1 table 8.8", "weld metal strength fw aluminium", "5356 or 4043A filler strength 6082", "aluminium filler metal strength Eurocode 9", "欧标 铝合金 焊缝金属强度", "5356 4043A 焊丝 强度 欧标", "EN 1999 表8.8",),
        related=("mechanical/A-6405", "mechanical/A-6406", "mechanical/A-6407", "mechanical/A-1104",),
    ),
    PlannedCalculation(
        id="mechanical/A-9404",
        name="Design strength of aluminium profiles in glass curtain walls (JGJ 102)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design strength in tension, compression, shear and local bearing of 6061, 6063 and 6063A profiles for curtain wall mullions and transoms, from table 5.2.2 of JGJ 102-2003."
        ),
        methods=("JGJ 102-2003 table 5.2.2",),
        keywords=("JGJ 102 aluminium design strength", "curtain wall mullion 6063-T5 design strength", "6063-T6 curtain wall strength China", "幕墙 铝型材 强度设计值", "JGJ 102 表5.2.2", "玻璃幕墙 6063-T5 强度设计值", "幕墙立柱 铝合金 强度设计值",),
        related=("mechanical/A-1101", "mechanical/A-9401", "mechanical/A-9405",),
    ),
    PlannedCalculation(
        id="mechanical/A-1403",
        name="Effective section of slender aluminium I-sections and boxes (GB 50429, EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Effective area, section moduli and second moments of area of an extruded aluminium I-section or box after local buckling, with the neutral axis found by iteration, by GB 50429-2007 or Eurocode 9."
        ),
        methods=("GB 50429-2007 clause 5.4, EN 1999-1-1:2007 6.1.5",),
        keywords=("effective section properties aluminium", "aluminum class 4 section effective modulus", "effective thickness neutral axis iteration", "铝合金 有效截面模量", "铝合金 有效截面特性 迭代 中和轴", "铝型材 有效截面面积",),
        related=("mechanical/A-1601", "mechanical/A-1605", "mechanical/A-3005", "mechanical/A-3107",),
    ),
    PlannedCalculation(
        id="mechanical/A-3005",
        name="Complete check of a simply supported aluminium beam (GB 50429)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending, shear, lateral buckling and deflection of a simply supported extruded aluminium I-beam or box by GB 50429-2007, from the dimensions and the load, with the effective section for local buckling."
        ),
        methods=("GB 50429-2007 clauses 5.4, 6.1 and 6.2",),
        keywords=("aluminium beam design GB 50429", "aluminum beam complete check China", "aluminium I-beam strength stability deflection", "铝合金梁 成套校核", "铝合金梁 强度 稳定 挠度 国标", "GB 50429 铝合金简支梁 计算",),
        related=("mechanical/A-1403", "mechanical/A-3002", "mechanical/A-3003", "mechanical/A-1101",),
    ),
    PlannedCalculation(
        id="mechanical/A-3107",
        name="Complete check of a simply supported aluminium beam (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Section class, bending, shear, lateral buckling and deflection of a simply supported extruded aluminium I-beam or box by Eurocode 9, from the dimensions and the load, with the effective section of class 4."
        ),
        methods=("EN 1999-1-1:2007 6.2, 6.3.2 and 7.2.4",),
        keywords=("aluminium beam design Eurocode 9", "aluminum beam complete check EN 1999", "aluminium I-beam section class bending shear deflection", "欧标铝合金梁 成套校核", "EN 1999 铝合金梁 强度 稳定 挠度", "欧标 铝合金简支梁 计算",),
        related=("mechanical/A-1403", "mechanical/A-3101", "mechanical/A-3102", "mechanical/A-1104",),
    ),
    PlannedCalculation(
        id="mechanical/A-4005",
        name="Complete check of an aluminium beam-column from its dimensions (GB 50429)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength and stability of an extruded aluminium I-section or box under compression and bending about both axes by GB 50429-2007, from the dimensions, with the effective section for local buckling."
        ),
        methods=("GB 50429-2007 clauses 5.4, 7.2 and 8.1 to 8.2",),
        keywords=("aluminium beam-column design GB 50429", "aluminum column with bending effective section", "aluminium profile compression bending complete check", "铝合金压弯构件 成套校核", "国标 铝合金柱 压弯 有效截面", "铝型材立柱 压弯 按尺寸计算",),
        related=("mechanical/A-1403", "mechanical/G-7407", "mechanical/A-4004", "mechanical/A-1101",),
    ),
    PlannedCalculation(
        id="mechanical/A-4106",
        name="Complete check of an aluminium beam-column from its dimensions (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Section strength, flexural, lateral and torsional buckling of an extruded aluminium I-section or box under compression and bending about both axes by Eurocode 9, from the dimensions, for classes 1 to 4."
        ),
        methods=("EN 1999-1-1:2007 6.3.3",),
        keywords=("aluminium beam-column design Eurocode 9", "aluminum compression and bending complete check EN 1999", "aluminium column class 4 bending buckling", "欧标 铝合金压弯构件 成套校核", "EN 1999 铝合金柱 压弯 按尺寸计算", "欧标铝型材立柱 稳定 成套",),
        related=("mechanical/A-1403", "mechanical/A-4103", "mechanical/A-4104", "mechanical/A-1104",),
    ),
    PlannedCalculation(
        id="mechanical/A-7008",
        name="Fatigue damage of aluminium details under a load spectrum (EN 1999-1-3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Damage sum, safe life and inspection times of an aluminium detail under stress ranges of changing size, by Eurocode 9 part 1-3 with two slopes, cut-off limit and partial factors."
        ),
        methods=("EN 1999-1-3:2007 2.2.1, A.2 and annex L",),
        keywords=("aluminium fatigue load spectrum damage sum", "aluminum variable amplitude fatigue Eurocode 9", "Palmgren-Miner EN 1999-1-3", "铝合金 变幅疲劳 累积损伤", "EN 1999-1-3 载荷谱 损伤", "铝合金 疲劳 安全寿命 检查间隔",),
        related=("mechanical/A-7006", "mechanical/A-7007", "mechanical/M-1307", "mechanical/W-09",),
    ),
    PlannedCalculation(
        id="mechanical/A-8205",
        name="Critical temperature and fire protection thickness of aluminium members (EN 1999-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature at which a loaded aluminium member fails, the time a bare member takes to reach it, and the thickness of insulation that a fire resistance time needs, by Eurocode 9 part 1-2."
        ),
        methods=("EN 1999-1-2:2007 3.2.1 and 4.2",),
        keywords=("critical temperature aluminium member fire", "aluminum fire protection thickness required", "fire insulation thickness aluminium EN 1999-1-2", "铝合金构件 临界温度", "铝合金 防火保护层厚度 计算", "EN 1999-1-2 临界温度 保护厚度",),
        related=("mechanical/A-8001", "mechanical/A-8101", "mechanical/A-8102", "mechanical/A-8103",),
    ),
    PlannedCalculation(
        id="mechanical/A-8206",
        name="Complete fire check of an aluminium member from its dimensions (EN 1999-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature, strength, buckling, critical temperature and fire resistance time of an extruded aluminium I-section or box in compression, bending or both, bare or insulated, by Eurocode 9 part 1-2."
        ),
        methods=("EN 1999-1-2:2007 4.2",),
        keywords=("aluminium member fire design complete check", "aluminum beam-column fire resistance time", "EN 1999-1-2 fire design aluminium section", "欧标 铝合金构件 耐火 成套校核", "EN 1999-1-2 铝合金 耐火极限 计算", "铝合金 压弯构件 火灾 承载力",),
        related=("mechanical/A-4106", "mechanical/A-8205", "mechanical/A-8103", "mechanical/A-8204",),
    ),
    PlannedCalculation(
        id="mechanical/A-7015",
        name="Damage tolerant aluminium: crack inspection interval (EN 1999-1-3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Longest interval between crack inspections of an aluminium detail, from the time a crack needs to grow from a detectable to the critical length, by Eurocode 9 part 1-3, A.3."
        ),
        methods=("EN 1999-1-3:2007 A.3 and annex B",),
        keywords=("aluminium damage tolerant design inspection interval", "aluminum fatigue crack inspection detectable crack length", "EN 1999-1-3 annex A.3 damage tolerance", "铝合金 损伤容限 检查间隔", "铝合金 裂纹 可检长度 临界长度", "EN 1999-1-3 损伤容限设计",),
        related=("mechanical/A-7016", "mechanical/A-7008", "mechanical/A-7007",),
    ),
    PlannedCalculation(
        id="mechanical/A-7016",
        name="Crack growth life of aluminium under a load spectrum (EN 1999-1-3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Time and cycles in which a crack in aluminium grows from a first to a final size under a stress spectrum, with the growth curves of Eurocode 9 part 1-3, annex B."
        ),
        methods=("EN 1999-1-3:2007 annex B, tables B.1 to B.4",),
        keywords=("aluminium fatigue crack growth life", "aluminum fracture mechanics da/dN crack propagation", "EN 1999-1-3 annex B crack growth", "铝合金 裂纹扩展 寿命", "铝合金 断裂力学 疲劳裂纹 扩展速率", "EN 1999-1-3 附录B 裂纹扩展",),
        related=("mechanical/A-7015", "mechanical/A-7008", "mechanical/W-38", "mechanical/G-7656",),
    ),
    PlannedCalculation(
        id="mechanical/A-9007",
        name="Complete check of an aluminium roof or wall panel (GB 50429)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending, web shear, crushing at supports, combined checks, lift by wind, clips and deflection of an aluminium standing seam, trapezoidal or corrugated panel over one to three spans, by GB 50429-2007."
        ),
        methods=("GB 50429-2007 chapter 11",),
        keywords=("aluminium roof panel complete check", "aluminum standing seam roof design wind uplift clip", "profiled aluminium sheeting GB 50429 chapter 11", "铝合金屋面板 成套 校核", "直立锁边 屋面板 风吸 支托 验算", "铝合金墙面板 强度 挠度 GB 50429",),
        related=("mechanical/A-9001", "mechanical/A-9002", "mechanical/A-9005", "mechanical/A-9006", "mechanical/A-9010",),
    ),
    PlannedCalculation(
        id="mechanical/A-9410",
        name="Complete check of an aluminium curtain wall mullion (JGJ 102)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Loads, strength, stability, shear, deflection, bracket bolts and movement joint of an aluminium mullion from wind, weight and earthquake, over one or more spans, by JGJ 102-2003."
        ),
        methods=("JGJ 102-2003 chapters 5 and 6",),
        keywords=("curtain wall mullion design complete", "aluminum facade mullion wind load to bolts", "JGJ 102 mullion load combination earthquake", "幕墙立柱 成套 计算", "铝合金立柱 风荷载 地震作用 组合 挠度", "幕墙立柱 连接螺栓 伸缩缝 JGJ 102",),
        related=("mechanical/A-9401", "mechanical/A-9404", "mechanical/A-9405", "mechanical/A-9406", "mechanical/A-9412",),
    ),
    PlannedCalculation(
        id="mechanical/A-3209",
        name="Complete check of a simply supported aluminium beam (Aluminum Association 1967)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending, sideways buckling, local buckling, shear and deflection of a simply supported extruded aluminium I-beam or box by the allowable stresses of the 1967 Aluminum Association specification. Old edition."
        ),
        methods=("Specifications for Aluminum Structures, 1967",),
        keywords=("aluminum beam complete check allowable stress 1967", "Aluminum Association 1967 I-beam design", "ASD aluminum beam lateral buckling shear deflection", "美标 1967 铝合金梁 成套校核", "美国铝业协会 铝合金梁 容许应力",),
        related=("mechanical/A-3201", "mechanical/A-3202", "mechanical/A-3204", "mechanical/A-3404", "mechanical/A-1107", "mechanical/A-3107",),
    ),
    PlannedCalculation(
        id="mechanical/A-4204",
        name="Complete check of an aluminium beam-column (Aluminum Association 1967)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Extruded aluminium I-section or box under axial compression and a load across its span, checked for buckling, bending, shear and deflection by the 1967 Aluminum Association specification. Old edition."
        ),
        methods=("Specifications for Aluminum Structures, 1967",),
        keywords=("aluminum beam-column complete check 1967", "Aluminum Association 1967 combined compression and bending member design", "ASD aluminum column with lateral load", "美标 1967 铝合金压弯构件 成套校核", "美国铝业协会 铝合金 偏压柱 容许应力",),
        related=("mechanical/A-3209", "mechanical/A-4201", "mechanical/A-4202", "mechanical/A-2301", "mechanical/A-1107", "mechanical/A-4106",),
    ),
    PlannedCalculation(
        id="mechanical/A-4502",
        name="Continuous aluminium beam by the plastic hinge method (EN 1999-1-1 annex H)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Collapse load of a continuous extruded aluminium beam with plastic hinges, with the correction factor of Eurocode 9 annex H for ductility and hardening, compared with an elastic analysis."
        ),
        methods=("EN 1999-1-1:2007+A1:2009 annex H",),
        keywords=("plastic hinge method continuous aluminium beam", "EN 1999 annex H correction factor eta", "plastic collapse load aluminium beam mechanism", "铝合金 连续梁 塑性 极限荷载", "EN 1999 附录 H 修正系数",),
        related=("mechanical/A-3105", "mechanical/A-3107", "mechanical/A-3403", "mechanical/A-1103", "mechanical/A-1503",),
    ),
    PlannedCalculation(
        id="mechanical/A-5202",
        name="Aluminium plate girder with a stiffener along the web (EN 1999-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending resistance of a welded aluminium plate girder whose slender web has one stiffener along it in the compressed part: sub-panels, stiffener as a column and effective section by Eurocode 9."
        ),
        methods=("EN 1999-1-1:2007+A1:2009, 6.7.3",),
        keywords=("longitudinal web stiffener aluminium plate girder", "EN 1999 6.7.3 longitudinally stiffened web", "aluminium girder longitudinal stiffener column buckling", "铝合金 板梁 腹板 纵向加劲肋", "欧标 铝板梁 纵肋 抗弯",),
        related=("mechanical/A-5201", "mechanical/A-5203", "mechanical/A-5205", "mechanical/A-5301", "mechanical/A-1605",),
    ),
    PlannedCalculation(
        id="mechanical/A-6111",
        name="Aluminium beam end plate connection by components (EN 1999-1-1 annex B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moment and shear resistance of a bolted end plate at an aluminium I-beam: T-stubs of the plate, bolts with prying, web, compression flange and fillet welds, to Eurocode 9."
        ),
        methods=("EN 1999-1-1:2007+A1:2009, annex B",),
        keywords=("aluminium end plate connection moment resistance", "bolted beam splice end plate aluminum component method", "EN 1999-1-1 annex B end plate T-stub rows", "铝合金 端板连接 组件法", "铝合金梁 端板 螺栓 抗弯承载力",),
        related=("mechanical/A-6101", "mechanical/A-6103", "mechanical/A-6109", "mechanical/A-6110", "mechanical/A-6406",),
    ),
    PlannedCalculation(
        id="mechanical/A-8105",
        name="Aluminium column outside a building in fire (EN 1999-1-2 annex B)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Highest temperature of an aluminium column in front of a facade when the room behind it burns, from the radiation of windows and flames and the cooling by air, to Eurocode 9 part 1-2."
        ),
        methods=("EN 1999-1-2:2007, annex B",),
        keywords=("external aluminium column fire temperature", "EN 1999-1-2 annex B heat transfer external members", "flames from windows aluminium facade column", "铝合金 外部柱 火灾温度", "窗口火焰 外部铝构件 受火传热", "建筑外面 铝合金柱子 室内着火 温度",),
        related=("mechanical/A-8001", "mechanical/A-8101", "mechanical/A-8204", "mechanical/G-8401",),
    ),
    PlannedCalculation(
        id="mechanical/A-9207",
        name="Stiffened or corrugated aluminium cylinder (EN 1999-1-5 annex A.5)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Buckling of an aluminium silo or tank wall with stringers, rings or corrugations around it, under compression along the axis and external pressure, to Eurocode 9 part 1-5."
        ),
        methods=("EN 1999-1-5:2007, A.5",),
        keywords=("stiffened aluminium cylindrical shell buckling", "corrugated aluminium silo wall stringer stiffeners", "EN 1999-1-5 A.5 orthotropic shell", "铝合金 加劲圆柱壳 屈曲", "波纹 铝筒仓 壁板 稳定",),
        related=("mechanical/A-9201", "mechanical/A-9202", "mechanical/A-9203", "mechanical/A-9209",),
    ),
    PlannedCalculation(
        id="mechanical/A-9705",
        name="One aluminium beam to four codes side by side (GB, EN, US 1967, IS)",
        tier="cloud",
        availability="hosted",
        summary=(
            "The same extruded aluminium beam checked for strength, stability and deflection to GB 50429, Eurocode 9, the 1967 US specification and IS 8147, with the load factors and strengths of each code."
        ),
        methods=("GB 50429-2007, EN 1999-1-1:2007, Aluminum Association 1967, IS 8147:1976",),
        keywords=("compare aluminium design codes beam", "GB 50429 vs Eurocode 9 vs Aluminum Association vs IS 8147", "aluminium beam code comparison utilization", "铝合金梁 四部规范 对比", "国标 欧标 美标 印标 铝合金 比较",),
        related=("mechanical/A-3005", "mechanical/A-3107", "mechanical/A-3209", "mechanical/A-3301", "mechanical/A-3302",),
    ),
    PlannedCalculation(
        id="mechanical/C-2002",
        name="Soil pressure under a rectangular footing with moments in both directions",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest pressure, corner pressures, zero line and part in contact of a rectangular footing with biaxial eccentricity, also where a corner or a side lifts off and the usual formula no longer holds."
        ),
        methods=("Balance of a rigid rectangular base without tension",),
        keywords=("biaxial eccentric footing", "double eccentricity", "partial contact", "neutral axis under footing", "corner uplift footing", "双向偏心基础", "基底零应力区", "基底压力 双向弯矩", "角点脱开",),
        related=("mechanical/C-2001", "mechanical/C-2107", "mechanical/C-2009", "mechanical/C-4107",),
    ),
    PlannedCalculation(
        id="mechanical/C-2006",
        name="Soil pressure under a base of any polygon with moments in both directions",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest, smallest and mean soil pressure under a rigid base of any outline, such as L, T, trapezoid or triangle, also with an opening, for an off-centre load and moments in both directions, with lift-off."
        ),
        methods=("Balance of a rigid base of any outline without tension",),
        keywords=("irregular footing soil pressure", "polygon footing", "L-shaped footing pressure", "triangular footing", "trapezoidal footing biaxial", "footing with opening bearing pressure", "biaxial bending no tension base", "异形基础 基底压力", "任意形状基础 双向偏心", "多边形基础", "L形基础 基底反力", "零应力区",),
        related=("mechanical/C-2002", "mechanical/C-2001", "mechanical/C-2005", "mechanical/C-6006",),
    ),
    PlannedCalculation(
        id="mechanical/C-2107",
        name="Size of a rectangular footing from the bearing capacity (GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest base of an isolated footing that keeps the mean and the largest soil pressure within the corrected bearing capacity, for a centred load or moments in one or both directions, with the weight of the footing and the width correction of the capacity found along the way."
        ),
        methods=("GB 50007-2011, 5.2",),
        keywords=("footing size", "required footing area", "size spread footing", "allowable bearing pressure footing dimensions", "biaxial moment footing size", "基础底面尺寸", "由承载力求基础面积", "独立基础 底面积", "偏心受压基础尺寸",),
        related=("mechanical/C-2101", "mechanical/C-2002", "mechanical/C-2104", "mechanical/C-4107",),
    ),
    PlannedCalculation(
        id="mechanical/C-2404",
        name="Overall stability with slip circles for footings near slopes and on soft ground (GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Smallest safety factor of all slip circles through layered ground below a footing, a slope or both, with ground water, by the simple slice method or Bishop's method, and the place of the critical circle."
        ),
        methods=("GB 50007-2011, 5.4, slices and Bishop",),
        keywords=("slip circle", "slope stability footing", "overall stability of foundation", "Fellenius slices", "Bishop simplified", "footing at top of slope", "global stability soft clay", "圆弧滑动面法", "地基整体稳定性", "坡顶建筑 稳定", "瑞典条分法", "毕肖普法", "软土地基 整体滑动",),
        related=("mechanical/C-2405", "mechanical/C-2406", "mechanical/C-2101", "mechanical/C-9512",),
    ),
    PlannedCalculation(
        id="mechanical/C-3202",
        name="Settlement over time of clay in several layers",
        tier="cloud",
        availability="hosted",
        summary=(
            "Degree of consolidation and settlement at any time for clay in several layers with their own stiffness, consolidation coefficient and added stress, with drainage at one or both faces and a load that grows over time."
        ),
        methods=("One-dimensional consolidation through layers, solved step by step",),
        keywords=("consolidation multi-layer", "layered clay consolidation time", "settlement time curve", "Terzaghi consolidation numerical", "time rate of settlement layers", "ramp loading consolidation", "多层土固结", "成层地基 固结度", "沉降与时间关系", "沉降随时间发展曲线", "工后沉降",),
        related=("mechanical/C-3201", "mechanical/C-3203", "mechanical/C-3204", "mechanical/C-3001",),
    ),
    PlannedCalculation(
        id="mechanical/C-4107",
        name="Complete design of an isolated footing (GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Isolated footing below one column in one step: size of the base and height if they are not given, soil pressure against the corrected bearing capacity, punching or shear at the column, bending moments, bars in both directions and, with soil layers, the settlement."
        ),
        methods=("GB 50007-2011, chapters 5 and 8",),
        keywords=("isolated footing design", "spread footing design", "pad footing complete", "footing size and reinforcement", "column footing GB 50007", "独立基础设计", "柱下独立基础 成套", "独立基础 配筋 冲切 沉降", "扩展基础 计算书",),
        related=("mechanical/C-2107", "mechanical/C-4101", "mechanical/C-4102", "mechanical/C-4103", "mechanical/C-4104", "mechanical/C-3001",),
    ),
    PlannedCalculation(
        id="mechanical/C-4406",
        name="Strip footing beam below columns on elastic soil (GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, shears, soil pressure and settlement of a strip footing beam of T shape below any number of columns, on springs that only push, with the bars at the bottom and the top and the stirrups at the column faces."
        ),
        methods=("GB 50007-2011, 8.3, beam on springs",),
        keywords=("strip footing beam", "beam on elastic foundation several columns", "grade beam under columns", "combined footing elastic", "Winkler foundation beam design", "柱下条形基础", "弹性地基梁法", "基础梁 内力 配筋", "条形基础梁 基床系数",),
        related=("mechanical/C-5004", "mechanical/C-4404", "mechanical/C-4405", "mechanical/C-4408", "mechanical/C-5001",),
    ),
    PlannedCalculation(
        id="mechanical/C-4609",
        name="Eight-sided foundation of a tower (GB 50135)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Eight-sided slab with a pedestal below a tower or stack in one step: width and height if they are not given, soil pressure with lift-off, tipping and sliding, punching, bars at the bottom and the top, and the anchor bolts."
        ),
        methods=("GB 50135-2019, chapter 7",),
        keywords=("octagonal foundation design", "octagon tower footing", "process tower foundation", "stack foundation", "vertical vessel octagonal foundation", "八边形塔基础", "塔基础设计 成套", "高耸结构基础", "八角形基础 配筋",),
        related=("mechanical/C-2005", "mechanical/C-2009", "mechanical/C-4601", "mechanical/C-4603", "mechanical/C-8601", "mechanical/V-6105",),
    ),
    PlannedCalculation(
        id="mechanical/C-5005",
        name="Beam on elastic soil with changing stiffness and lift-off",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, shears, soil pressure and settlement of a beam on springs that only push, where soil stiffness, width and bending stiffness change from part to part, for any point loads, moments and line loads."
        ),
        methods=("Beam elements on springs that only press",),
        keywords=("beam on elastic foundation numerical", "variable subgrade modulus beam", "compression only springs beam", "grade beam over soft spot", "beam over void", "Winkler beam finite element", "弹性地基梁 数值解", "变基床系数", "分段基床系数 地基梁", "只受压弹簧", "地基梁 脱空",),
        related=("mechanical/C-5004", "mechanical/C-4406", "mechanical/C-5001", "mechanical/C-5002",),
    ),
    PlannedCalculation(
        id="mechanical/C-6006",
        name="Loads of any pile group with piles that lift off",
        tier="cloud",
        availability="hosted",
        summary=(
            "Load on the piles below a rigid cap for any layout and moments in both directions when the piles cannot pull, or pull only up to a limit, so that the pressed piles take over the rest. The piles may differ in stiffness."
        ),
        methods=("Balance of a rigid cap on piles with limited tension",),
        keywords=("pile group no tension", "pile uplift redistribution", "piles lift off cap", "biaxial moment pile group", "irregular pile layout", "nonlinear pile group load", "群桩 双向偏心", "桩受拉脱开", "不能受拉的桩 内力重分布", "任意布桩 桩顶反力", "桩顶最大反力 拉桩退出工作",),
        related=("mechanical/C-6001", "mechanical/C-6002", "mechanical/C-2006", "mechanical/C-6605",),
    ),
    PlannedCalculation(
        id="mechanical/C-6102",
        name="Side and tip resistance of piles from soil data (JGJ 94 tables)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ultimate side and tip resistance of precast, slurry bored and dry bored piles for a soil and its liquidity index, void ratio or blow count, as a range and as a value read between the ends of the class."
        ),
        methods=("JGJ 94-2008, Tables 5.3.5-1 and 5.3.5-2",),
        keywords=("pile side resistance table", "pile tip resistance table", "ultimate skin friction by soil type", "end bearing by soil type", "JGJ 94 table 5.3.5", "qsik qpk", "桩侧阻力标准值 表", "桩端阻力标准值 表", "极限侧阻力 经验值", "极限端阻力 经验值",),
        related=("mechanical/C-6101", "mechanical/C-6103", "mechanical/C-6501", "mechanical/C-7012",),
    ),
    PlannedCalculation(
        id="mechanical/C-6604",
        name="Bending of a laterally loaded pile along its depth (m method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Movement, turn, bending moment, shear and soil pressure of a single pile under a lateral load and a moment, at any depth and at their largest values, with a free or a fixed head, a free height above the ground, and a tip in soil, on rock or in rock."
        ),
        methods=("JGJ 94-2008, Appendix C",),
        keywords=("laterally loaded pile", "m method", "pile bending moment along depth", "pile deflection lateral load", "beam on elastic foundation pile", "subgrade reaction pile", "m法 桩身内力", "水平受荷桩 弯矩", "桩身位移 沿深度", "桩身最大弯矩位置",),
        related=("mechanical/C-6601", "mechanical/C-6602", "mechanical/C-6608", "mechanical/C-6612", "mechanical/C-6803",),
    ),
    PlannedCalculation(
        id="mechanical/C-7012",
        name="Complete design of a pile cap below one column (JGJ 94)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Rectangular pile cap with any symmetric pile pattern in one step: pile loads against their capacity, punching by the column and by the corner piles, shear at every row of piles, bending moments and bars in both directions, with the smallest height if none is given."
        ),
        methods=("JGJ 94-2008, 5.9",),
        keywords=("pile cap design", "pile cap punching shear bending", "pile cap thickness", "four pile cap", "nine pile cap", "JGJ 94 pile cap", "承台设计 成套", "桩基承台 冲切 受剪 配筋", "柱下多桩承台", "承台厚度 计算",),
        related=("mechanical/C-6001", "mechanical/C-7001", "mechanical/C-7003", "mechanical/C-7004", "mechanical/C-7006", "mechanical/C-7010",),
    ),
    PlannedCalculation(
        id="mechanical/C-8105",
        name="Block foundation of a reciprocating compressor (GB 50040)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Whole vibration design of a rigid block below a reciprocating compressor, on natural ground or on piles: centre of gravity, stiffness, damping, natural frequencies, and displacement and velocity in three directions from all forces of the first and second order."
        ),
        methods=("GB 50040-2020, chapters 3 and 5",),
        keywords=("reciprocating compressor foundation", "compressor block foundation design", "machine foundation vibration package", "block foundation six degrees of freedom", "往复式压缩机基础", "活塞式压缩机基础", "压缩机基础 动力计算", "大块式基础 成套计算", "一谐 二谐 扰力",),
        related=("mechanical/L-9011", "mechanical/C-8001", "mechanical/C-8004", "mechanical/C-8101", "mechanical/C-8103", "mechanical/C-8104",),
    ),
    PlannedCalculation(
        id="mechanical/C-8601",
        name="Foundation of a vertical vessel for all its load cases (GB 50135)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Eight-sided, round or square foundation below a column or a vertical vessel, checked for erection, operation, water test, shutdown and earthquake together, each with its own limit for the lift-off. Finds width and height if they are left out."
        ),
        methods=("GB 50135-2019 and GB 50007-2011",),
        keywords=("vertical vessel foundation", "process column foundation", "distillation column footing", "vessel foundation empty operating test", "tower foundation load cases", "塔器基础设计", "立式容器基础", "塔器 空重 操作 试水 检修", "石油化工塔基础",),
        related=("mechanical/C-4609", "mechanical/C-2009", "mechanical/C-2501", "mechanical/C-4107", "mechanical/V-6105",),
    ),
    PlannedCalculation(
        id="mechanical/C-8602",
        name="Piers and footings of a horizontal vessel on two saddles (GB 50007, GB 51006)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Two equal piers with footings below a horizontal vessel or heat exchanger, checked for operation with thermal friction, the empty vessel, bundle pulling, water test and earthquake together: soil pressure in both directions, tipping, sliding, footing and bars of footing and pier. Finds the size if it is left out."
        ),
        methods=("GB 50007-2011 and GB 51006-2014",),
        keywords=("horizontal vessel foundation", "heat exchanger pier design", "saddle pier footing", "bundle pull foundation", "exchanger foundation thermal friction", "卧式容器基础", "卧式容器支墩", "换热器基础 抽芯力", "鞍座支墩 热胀推力", "卧式设备基础设计",),
        related=("mechanical/C-8603", "mechanical/C-2002", "mechanical/C-4107", "mechanical/C-4501", "mechanical/V-6010", "mechanical/L-5406",),
    ),
    PlannedCalculation(
        id="mechanical/C-9402",
        name="Complete design of a cantilever retaining wall (GB 50330, GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reinforced concrete cantilever wall in one step: length of the heel if it is not given, sliding, tipping, eccentricity and soil pressure, then moment, shear, bars and crack width of stem, toe and heel."
        ),
        methods=("GB 50330-2013 and GB 50007-2011",),
        keywords=("cantilever retaining wall design", "reinforced concrete retaining wall", "retaining wall stem toe heel", "L-shaped retaining wall", "retaining wall reinforcement", "悬臂式挡墙设计", "钢筋混凝土挡土墙 成套", "挡墙 立板 墙趾板 墙踵板 配筋", "悬臂挡土墙 计算书",),
        related=("mechanical/C-9401", "mechanical/C-9404", "mechanical/C-1403", "mechanical/C-1406", "mechanical/C-1414", "mechanical/L-1301",),
    ),
    PlannedCalculation(
        id="mechanical/C-9503",
        name="Temperature through mass concrete over time (GB 50496)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature through the thickness of mass concrete on the ground, day by day, with the heat of the cement, insulation on top and the cooling into the soil: peak, difference between core and surface, and cooling speed."
        ),
        methods=("GB 50496-2018, Appendix B",),
        keywords=("mass concrete temperature history", "core temperature of thick slab", "one-dimensional finite difference concrete temperature", "core to surface temperature difference", "cooling rate mass concrete", "大体积混凝土 温度场", "一维差分法", "里表温差", "降温速率", "温升峰值", "混凝土中心温度",),
        related=("mechanical/C-9501", "mechanical/C-9506", "mechanical/C-9504", "mechanical/C-9505",),
    ),
    PlannedCalculation(
        id="mechanical/C-3307",
        name="Differential settlement of columns with a frame that evens it out",
        tier="cloud",
        availability="hosted",
        summary=(
            "Separate footings, the soil between them and the frame above work together: settlement of every column with and without the stiffness of the frame, slope between columns, loads that move from one column to another, and the moments that the settlement brings into the beams."
        ),
        methods=("Springs of the soil below each column, joined by the beams of the frame",),
        keywords=("differential settlement frame stiffness", "soil structure interaction footings", "relative stiffness settlement", "load redistribution settlement", "beam moment from settlement", "柱基 沉降差 共同作用", "上部结构 基础 地基 共同作用", "相对刚度 沉降差", "沉降引起 内力重分布",),
        related=("mechanical/C-3001", "mechanical/C-3003", "mechanical/C-3101", "mechanical/C-3301", "mechanical/C-5203", "mechanical/C-5112",),
    ),
    PlannedCalculation(
        id="mechanical/C-4305",
        name="Complete design of a pad footing (Eurocode 2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size, height and bottom bars of a pad footing below a column with a moment, to EN 1992-1-1: soil pressure, bending, one-way shear, punching on all perimeters, anchorage of the bars, their number and spacing, and bearing below the column. The size of the base and the height can be found by the calculation."
        ),
        methods=("EN 1992-1-1:2004 and EN 1990:2002",),
        keywords=("pad footing design", "isolated footing Eurocode", "spread footing EN 1992", "footing size and reinforcement", "punching shear footing", "column base design Eurocode 2", "欧标独立基础设计", "欧标 独立基础 配筋", "独立基础 成套设计 欧洲规范", "基础底面尺寸 欧标", "基础冲切 欧标",),
        related=("mechanical/C-4301", "mechanical/C-4303", "mechanical/C-1409", "mechanical/C-1412", "mechanical/C-4308", "mechanical/C-4107", "mechanical/C-4309",),
    ),
    PlannedCalculation(
        id="mechanical/C-4308",
        name="Complete design of a pad footing (IS 456, IS 6403)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size, height and bottom bars of a pad footing below a column with a moment, to IS 456:2000, with the bearing capacity of the soil to IS 6403: pressure, bending, one-way and two-way shear, development length, number and spacing of the bars, central band and dowels. The size of the base and the height can be found by the calculation."
        ),
        methods=("IS 456:2000 and IS 6403:1981",),
        keywords=("isolated footing design IS 456", "pad footing Indian code", "footing design IS 6403", "footing size and reinforcement", "safe bearing capacity footing", "dowel bars footing", "印度规范 独立基础设计", "IS 456 独立基础 配筋", "印度标准 基础尺寸", "独立基础 成套设计 印度",),
        related=("mechanical/C-4307", "mechanical/C-2304", "mechanical/C-2305", "mechanical/C-1412", "mechanical/C-4305", "mechanical/C-4309",),
    ),
    PlannedCalculation(
        id="mechanical/C-4605",
        name="Shell foundation of a chimney: cone on an upturned cone (GB 50051)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Foundation of a chimney from an upper cone that widens downward and a lower cone across it: radii from the soil pressure, thickness, punching, forces of the upper shell, ring tension and moments of the lower shell, bars and ring beam, to GB 50051-2013, 12.5."
        ),
        methods=("GB 50051-2013, 12.5",),
        keywords=("shell foundation chimney", "conical shell foundation", "combined cone shell foundation", "inverted cone foundation", "chimney foundation shell forces", "正倒锥组合壳体基础", "烟囱 壳体基础", "倒锥壳 环向拉力", "组合壳 基础 环梁",),
        related=("mechanical/C-4601", "mechanical/C-4602", "mechanical/C-4603", "mechanical/C-4604", "mechanical/C-9005", "mechanical/C-4606",),
    ),
    PlannedCalculation(
        id="mechanical/C-4607",
        name="Ring foundation slab, rigid and on springs (IS 11089)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Soil pressure and largest radial and hoop moments of a ring foundation below a round wall or a ring of columns with vertical load and overturning moment, by the rigid method of IS 11089 with the pressure that changes around the ring, by its simple even pressure p_1 + 0.5·p_2, and as an elastic plate on springs."
        ),
        methods=("IS 11089:1984 and the plate equation on springs",),
        keywords=("ring foundation", "annular raft", "IS 11089", "chimney foundation ring", "water tank foundation", "ring slab on elastic foundation", "circular ring footing moment", "环形基础", "环板基础 弯矩", "印度规范 环形基础", "弹性地基 环形板", "水塔 环形基础", "烟囱 环形基础 倾覆弯矩",),
        related=("mechanical/C-4602", "mechanical/C-4608", "mechanical/C-4603", "mechanical/C-5001", "mechanical/C-5007",),
    ),
    PlannedCalculation(
        id="mechanical/C-5112",
        name="Raft of varying height as a plate on springs that only press",
        tier="cloud",
        availability="hosted",
        summary=(
            "Settlement, soil pressure and bending moments of a rectangular raft below any columns and walls by finite elements: zones of other height such as column pads, zones of other soil, and springs that let go where the raft lifts."
        ),
        methods=("Plate elements on springs that only press",),
        keywords=("raft finite element", "mat foundation plate on elastic foundation", "compression only springs", "Winkler raft", "raft uplift eccentric", "raft with drop panels", "variable thickness raft", "筏板 有限元", "弹性地基板", "变厚度筏板", "只受压弹簧 筏板", "筏板 弯矩 基底反力", "文克尔地基 筏板",),
        related=("mechanical/C-5101", "mechanical/C-5105", "mechanical/C-5001", "mechanical/C-5005", "mechanical/C-4607",),
    ),
    PlannedCalculation(
        id="mechanical/C-5203",
        name="Box foundation: overall bending with the building frame and local bending (JGJ 6)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Overall bending of a box foundation as a beam that works together with the lowest storeys of a frame, on springs or under given soil reactions, and the bars of the bottom slab for local and overall bending, to JGJ 6-2011, 6.3.7 and 6.3.8."
        ),
        methods=("JGJ 6-2011, 6.3",),
        keywords=("box foundation overall bending", "soil structure interaction box foundation", "equivalent stiffness of superstructure", "box raft local bending", "cellular raft", "箱形基础 整体弯曲", "箱基 局部弯曲", "上部结构 共同作用", "上部结构等代刚度", "箱形基础 内力", "箱基底板 配筋", "地基反力系数 箱基",),
        related=("mechanical/C-5201", "mechanical/C-5204", "mechanical/C-5005", "mechanical/C-5112", "mechanical/C-1403",),
    ),
    PlannedCalculation(
        id="mechanical/C-5405",
        name="Pad footings with a thin slab between them: shared load, ground water and bars (JGJ 476)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Share of the column load that a thin basement slab takes from the pad footings, its moments from this share and from ground water by finite elements, the bars for the larger of both, punching, and the soft layer beside the footing."
        ),
        methods=("JGJ 476-2019 and plate elements on springs",),
        keywords=("footing with waterproof slab", "pad footing and slab load sharing", "slab between footings", "uplift slab with isolated footings", "soft layer beside footing", "hydrostatic slab envelope", "独立基础加防水板", "独基加防水板", "防水板 荷载分担", "抗浮板 联合设计", "抗水板", "软垫层 聚苯板 厚度", "防水板 包络",),
        related=("mechanical/C-5404", "mechanical/C-4107", "mechanical/C-2412", "mechanical/C-5112", "mechanical/C-1403",),
    ),
    PlannedCalculation(
        id="mechanical/C-6113",
        name="Bearing layer, length and number of piles from several boreholes (JGJ 94)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tries every soil layer as bearing layer and every number of piles, and finds the pile length that satisfies all boreholes with the least concrete: capacity to JGJ 94-2008, 5.3.5, embedment and cover over weak layers to 3.3.3, depth of the boreholes to 3.2.2."
        ),
        methods=("JGJ 94-2008",),
        keywords=("pile length optimization", "bearing layer selection", "pile toe level boreholes", "number of piles and length", "least pile concrete", "桩端持力层选择", "桩长优化", "多钻孔 桩长", "桩端标高 桩数",),
        related=("mechanical/C-6101", "mechanical/C-6102", "mechanical/C-6103", "mechanical/C-6006", "mechanical/C-6110", "mechanical/C-6701", "mechanical/C-6801",),
    ),
    PlannedCalculation(
        id="mechanical/C-6212",
        name="Pile driving by the wave equation: blow count, stresses and energy (FHWA)",
        tier="cloud",
        availability="hosted",
        summary=(
            "One blow of an impact hammer on a pile, followed in time through ram, cushions, helmet, pile and soil: movement per blow, blow count, largest compression and tension in the pile, energy into the pile, and the driving resistance for an observed movement per blow."
        ),
        methods=("Smith's one-dimensional wave equation",),
        keywords=("wave equation analysis of pile driving", "pile driveability", "blow count from resistance", "bearing graph pile", "driving stress wave equation", "Smith model quake damping", "WEAP", "波动方程打桩分析", "可打性分析", "打桩应力 波动方程", "贯入度 承载力 波动方程",),
        related=("mechanical/C-6210", "mechanical/C-6810", "mechanical/C-6811", "mechanical/C-6206", "mechanical/C-8504",),
    ),
    PlannedCalculation(
        id="mechanical/C-6605",
        name="Pile group, cap and soil acting together under lateral load",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shift, settlement and turn of a rigid cap on rows of piles under a vertical load, a lateral load and a moment, with the axial load, shear and moment of the piles. A low cap may lean on the soil at its side and below it; a high cap stands on piles with a free height."
        ),
        methods=("JGJ 94-2008 and GB 50330-2013",),
        keywords=("pile group lateral load", "pile cap soil interaction", "rigid cap pile stiffness", "high pile cap", "low pile cap", "m method pile group", "承台 基桩 协同工作", "低承台桩基 水平荷载", "高承台桩基 计算", "承台变位 桩顶内力", "群桩 m法 附录C",),
        related=("mechanical/C-6601", "mechanical/C-6602", "mechanical/C-6603", "mechanical/C-6604", "mechanical/C-6611", "mechanical/C-6612",),
    ),
    PlannedCalculation(
        id="mechanical/C-6609",
        name="Laterally loaded pile on nonlinear p-y springs (FHWA GEC 9)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Movement, bending moment and shear of a single pile under lateral load, moment and axial load in layered ground with the nonlinear p-y curves of FHWA GEC 9 for clay, sand, weak rock and liquefied sand. The pile may change its stiffness along the depth."
        ),
        methods=("p-y springs of FHWA GEC 9, solved step by step",),
        keywords=("p-y analysis", "laterally loaded pile", "nonlinear soil springs", "LPILE", "COM624", "finite difference pile", "drilled shaft lateral load", "layered soil pile", "p-y 曲线法", "水平受荷桩 非线性", "单桩水平位移 迭代", "分层土 水平承载",),
        related=("mechanical/C-6608", "mechanical/C-6610", "mechanical/C-6604", "mechanical/C-6606", "mechanical/C-6607",),
    ),
    PlannedCalculation(
        id="mechanical/C-6703",
        name="Settlement of single piles, pile rows and widely spaced piles",
        tier="cloud",
        availability="hosted",
        summary=(
            "Settlement of a pile in a small or widely spaced group: the soil below the tip in layers under the stresses of all piles nearby (Mindlin, with the width of the pile) and of the cap (Boussinesq), and the shortening of the pile."
        ),
        methods=("JGJ 94-2008",),
        keywords=("single pile settlement", "pile row settlement", "widely spaced piles settlement", "Mindlin stress pile", "Geddes stress", "layerwise summation pile", "composite pile foundation settlement", "单桩沉降", "单排桩 沉降计算", "疏桩基础 沉降", "复合桩基 沉降", "明德林解 考虑桩径", "一柱一桩 沉降",),
        related=("mechanical/C-6701", "mechanical/C-6702", "mechanical/C-6705", "mechanical/C-6704",),
    ),
    PlannedCalculation(
        id="mechanical/C-7106",
        name="Cap on any group of piles: automatic struts and ties (EN 1992-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Lays out a space truss in a cap on 2 to 30 piles at any place, with a column load and moments: loads of the piles, struts to the column, ties between neighbouring piles with the least energy, steel of the ties and concrete at the nodes to EN 1992-1-1, 5.6.4 and 6.5."
        ),
        methods=("EN 1992-1-1:2004, 6.5",),
        keywords=("strut and tie pile cap many piles", "automatic strut and tie model", "space truss pile cap", "irregular pile cap", "tie forces between piles", "多桩承台 拉压杆", "空间桁架 承台", "拉压杆 自动布置", "欧标 多桩承台 配筋",),
        related=("mechanical/C-7102", "mechanical/C-7105", "mechanical/C-7101", "mechanical/C-7012", "mechanical/C-6001",),
    ),
    PlannedCalculation(
        id="mechanical/C-7207",
        name="Base slab held down by anchors: forces of the anchors and moments (JGJ 476)",
        tier="cloud",
        availability="hosted",
        summary=(
            "How a base slab shares the uplift of the ground water among its anchors: the slab is an elastic plate, the anchors only pull, the ground only presses. Gives the force of the worst anchor, the lift and the moments."
        ),
        methods=("Plate elements on springs that only press, held by anchors",),
        keywords=("uplift anchors raft", "tie-down anchors base slab", "anti-flotation anchor layout", "anchor springs slab stiffness", "basement slab hydrostatic uplift", "抗浮锚杆 布置", "抗浮锚杆 底板 协同", "锚杆弹簧 底板 有限元", "抗浮板 弯矩", "锚杆受力不均匀",),
        related=("mechanical/C-2412", "mechanical/C-7202", "mechanical/C-7203", "mechanical/C-5112", "mechanical/C-1403",),
    ),
    PlannedCalculation(
        id="mechanical/C-8114",
        name="Forced vibration of a rigid block in six directions",
        tier="cloud",
        availability="hosted",
        summary=(
            "Six natural frequencies of a rigid foundation block on springs and its vibration at any point under forces and moments of one speed, with the centre of gravity, the supports and the forces anywhere, so that all six motions are coupled."
        ),
        methods=("Balance of a rigid block in six directions",),
        keywords=("six degree of freedom block", "machine foundation eccentric", "coupled vibration all directions", "rigid body on springs", "vibration isolation six modes", "spring supported inertia block", "natural frequencies block foundation", "六自由度 块式基础", "偏心基础 振动", "隔振台座 固有频率", "刚体 弹簧支承 受迫振动", "机器基础 耦合振动",),
        related=("mechanical/C-8101", "mechanical/C-8102", "mechanical/C-8103", "mechanical/C-8104", "mechanical/C-8111", "mechanical/C-8112", "mechanical/C-8115",),
    ),
    PlannedCalculation(
        id="mechanical/C-8205",
        name="Natural frequencies and vibration of a space frame foundation (GB 50040)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Natural frequencies of a frame foundation for a turbine, compressor or other rotating machine as a space frame with masses at the nodes, and its largest vibration in a range around the working speed under forces that grow with the square of the speed."
        ),
        methods=("GB 50040-2020",),
        keywords=("frame foundation modal analysis", "turbine generator foundation", "tabletop foundation compressor", "space frame natural frequency", "mode superposition frame foundation", "lumped mass beam model", "汽轮发电机基础 动力计算", "框架式基础 空间多自由度", "框架式基础 自振频率", "压缩机框架基础 振动位移", "振型分解法 机器基础", "附录B 框架式基础",),
        related=("mechanical/C-8202", "mechanical/C-8203", "mechanical/C-8204", "mechanical/C-8208", "mechanical/C-8209", "mechanical/C-8115",),
    ),
    PlannedCalculation(
        id="mechanical/C-8605",
        name="Ring beam foundation below the legs of a spherical tank (GB 50191, GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Leg loads of a spherical tank from its weight and a horizontal force, and the ring foundation below: soil pressure, bending, torsion and shear of the curved beam on springs, bars, links, flange and the detailing rules."
        ),
        methods=("Beam elements of the ring on springs that only press",),
        keywords=("spherical tank foundation", "sphere foundation ring beam", "ring beam on elastic foundation", "curved beam torsion foundation", "tank legs ring foundation", "Horton sphere foundation", "球罐基础", "球形储罐基础", "环形基础梁", "环梁 弯矩 扭矩", "球罐支柱 反力", "圆环形基础 弹性地基",),
        related=("mechanical/L-8203", "mechanical/L-4406", "mechanical/C-4607", "mechanical/C-4408", "mechanical/C-4406",),
    ),
    PlannedCalculation(
        id="mechanical/C-9006",
        name="Round slab foundation of a wind turbine: lift-off, tilting stiffness and fatigue",
        tier="cloud",
        availability="hosted",
        summary=(
            "Round gravity foundation of a wind turbine under operating and extreme moments: soil pressure with lift-off, stiffness against tilting and what lift-off leaves of it, moments of the slab at the pedestal, and the fatigue of bars and concrete for a spectrum of moments with S-N curves and the sum of damage."
        ),
        methods=("EN 1992-1-1:2004 and GB 50135-2019",),
        keywords=("wind turbine gravity foundation", "wind turbine foundation fatigue", "gapping of foundation", "rotational stiffness lift-off", "Palmgren-Miner foundation bars", "风机扩展基础", "风力发电机 基础 脱开", "风机基础 疲劳", "动态转动刚度 脱开", "重力式风机基础",),
        related=("mechanical/C-9007", "mechanical/C-2003", "mechanical/C-4601", "mechanical/C-4609", "mechanical/C-1418", "mechanical/C-3302",),
    ),
    PlannedCalculation(
        id="mechanical/C-9403",
        name="Complete design of a counterfort retaining wall (GB 50330, GB 50007)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reinforced concrete wall with counterforts in one step: length of the heel if it is not given, sliding, tipping and soil pressure, then stem and heel as plates held on three sides, the toe, and the counterforts with their bars and ties."
        ),
        methods=("GB 50330-2013 and GB 50007-2011",),
        keywords=("counterfort retaining wall design", "retaining wall with counterforts", "buttressed retaining wall", "tall reinforced concrete retaining wall", "counterfort reinforcement", "扶壁式挡墙设计", "扶壁式挡土墙 成套", "扶壁 立板 墙踵板 三边固定 配筋", "扶壁挡墙 计算书",),
        related=("mechanical/C-9402", "mechanical/C-9401", "mechanical/C-5402", "mechanical/C-1403", "mechanical/C-1414", "mechanical/L-1301",),
    ),
    PlannedCalculation(
        id="mechanical/C-9409",
        name="Rectangular pit or open caisson: walls, base slab and floating (GB 50069, GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Closed rectangular pit below ground in one step: earth and water pressure in layers, moments of the walls around the corners, moments of the base slab, bars, crack width and shear, safety against floating, and for a caisson the weight against the friction while it sinks."
        ),
        methods=("GB 50069-2002 and GB/T 50010-2010",),
        keywords=("open caisson design", "equipment pit design", "sump pit walls and base slab", "underground rectangular tank empty", "pump station pit reinforcement", "caisson sinking", "沉井设计", "设备地坑 侧壁 底板 配筋", "集水坑 地坑 计算书", "矩形沉井 井壁 封底",),
        related=("mechanical/C-5402", "mechanical/C-5403", "mechanical/C-5406", "mechanical/C-5407", "mechanical/C-2412", "mechanical/C-9408",),
    ),
    PlannedCalculation(
        id="mechanical/M-4015",
        name="Centre distance and axis parallelism tolerances of spur and helical gears (JGMA 1101, ISO/TR 10064-3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Permitted deviation of the centre distance of a gear pair by accuracy grade N3 to N12, the recommended one-sided limits, and the permitted deviation of the axes from parallel, in their common plane and out of it, over the bearing distance."
        ),
        methods=("JGMA 1101-01:2000 and JGMA 1102-01:2000 tables, as given by two gear makers",),
        keywords=("gear centre distance tolerance", "center distance tolerance gears", "gearbox housing tolerance", "axis parallelism gears", "shaft parallelism tolerance", "JGMA 1101", "JGMA 1102", "ISO/TR 10064-3", "housing bore position", "gear mounting accuracy", "中心距公差", "中心距极限偏差", "轴线平行度", "齿轮箱孔距公差", "齿轮安装精度",),
        related=("mechanical/M-4109", "mechanical/M-4104", "mechanical/M-4005", "mechanical/M-4014", "mechanical/M-4107",),
    ),
    PlannedCalculation(
        id="mechanical/M-4107",
        name="Tooth contact pattern of cylindrical, bevel and worm gears (JGMA 1002-01)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least length and height of the contact marking on the tooth flanks for the classes A, B and C, in percent and in mm, and the check of a measured marking."
        ),
        methods=("JGMA 1002-01:2003 table of the tooth contact, as given by two gear makers",),
        keywords=("tooth contact pattern", "tooth bearing", "contact marking", "gear contact check", "blue marking gears", "JGMA 1002-01", "JIS B 1741", "contact percentage face width", "worm wheel contact pattern", "bevel gear contact pattern", "齿面接触斑点", "接触斑点", "涂色检验", "接触率", "锥齿轮接触区",),
        related=("mechanical/M-4015", "mechanical/M-4104", "mechanical/M-4109", "mechanical/M-4017",),
    ),
    PlannedCalculation(
        id="mechanical/L-4311",
        name="Wind on the structure of a low building (NBC Canada 2025)",
        tier="cloud",
        availability="hosted",
        summary=(
            "External pressures on all surfaces of a low gable or flat building in Canada for the wind across and along the ridge, with the end zones, the horizontal force and the uplift of the main structure, from Table 4.1.7.6 of the National Building Code 2025."
        ),
        methods=("NBC Canada 2025 4.1.7.6, Table 4.1.7.6 and Figure 4.1.7.6.-A",),
        keywords=("NBCC 2025 low building wind", "NBCC low-rise building wind load end zone", "CgCp Canada", "Figure 4.1.7.6.-A", "metal building frame wind Canada", "load case A load case B wind", "end zone 1E 2E 3E 4E", "加拿大低层建筑风荷载", "加拿大门式刚架风荷载", "轻钢厂房风荷载 加拿大",),
        related=("mechanical/L-4312", "mechanical/L-4301", "mechanical/L-5211",),
    ),
    PlannedCalculation(
        id="mechanical/L-4312",
        name="Wind on cladding of a low building (NBC Canada 2025)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Outward and inward wind pressure on cladding, purlins, girts and fasteners of a low building in Canada, by zone and tributary area, for walls and for flat, gable, hip, multi-ridge, monoslope and sawtooth roofs, from the curves of the National Building Code 2025."
        ),
        methods=("NBC Canada 2025 4.1.7.6, Figures 4.1.7.6.-B to -H",),
        keywords=("NBCC 2025 cladding wind", "components and cladding Canada", "Figure 4.1.7.6.-C", "CgCp tributary area", "purlin girt wind Canada", "roof corner uplift Canada", "加拿大围护结构风荷载", "加拿大檩条墙梁风荷载", "屋面角区风吸力 加拿大",),
        related=("mechanical/L-4311", "mechanical/L-4301", "mechanical/L-5211",),
    ),
    PlannedCalculation(
        id="mechanical/L-8309",
        name="Earthquake force on non-structural components (NBC Canada 2025)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Lateral earthquake force on cladding, parapets, ceilings, equipment, tanks, pipes, cable trays and racks in a building in Canada, and on their connections, with C_p, A_r and R_p from the table of the National Building Code 2025."
        ),
        methods=("NBC Canada 2025 4.1.8.18 and Table 4.1.8.18",),
        keywords=("NBCC 2025 non-structural components", "Vp = PGA IE Sp Wp", "Sp = Cp Ar Ax / Rp", "seismic restraint equipment Canada", "Table 4.1.8.18", "operational and functional components", "加拿大非结构构件地震力", "加拿大设备抗震支架", "吊顶 管道 设备 地震力 加拿大",),
        related=("mechanical/L-8303", "mechanical/L-6101", "mechanical/L-8304",),
    ),
    PlannedCalculation(
        id="mechanical/A-1305",
        name="Typical strength of aluminium alloys in long service at high temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "Typical tensile strength, yield strength and elongation of 52 aluminium alloys and tempers from 24 to 371 °C after up to 10 000 hours at temperature, with the ratios to room temperature."
        ),
        methods=("Aluminum Standards and Data 1982, table 2.2",),
        keywords=("aluminum strength at elevated temperature", "6061-T6 yield strength at 200 °C", "aluminium alloy tensile strength 300 F 400 F", "aluminium long term service temperature strength loss", "Aluminum Standards and Data table 2.2", "铝合金 高温 长期使用 强度", "6061-T6 200度 屈服强度", "铝合金 工作温度 强度下降",),
        related=("mechanical/A-1307", "mechanical/A-8001", "mechanical/A-1301",),
    ),
    PlannedCalculation(
        id="mechanical/A-1307",
        name="Typical strength of aluminium alloys at low temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "Typical tensile strength, yield strength and elongation of 50 aluminium alloys and tempers from 24 °C down to −196 °C, with the ratios to room temperature. The strength grows as the metal gets colder."
        ),
        methods=("Aluminum Standards and Data 1982, table 2.2",),
        keywords=("aluminum cryogenic strength", "5083-O strength at -196 °C", "aluminium alloy low temperature tensile strength", "aluminium liquid nitrogen temperature yield strength", "铝合金 低温 强度提高", "5083 液氮温度 强度", "铝合金 深冷 抗拉强度",),
        related=("mechanical/A-1305", "mechanical/A-1301",),
    ),
    PlannedCalculation(
        id="mechanical/A-9702",
        name="Smallest bend radius of aluminium sheet and plate in cold forming",
        tier="cloud",
        availability="hosted",
        summary=(
            "Recommended smallest inside radius for a cold bend of 90 degrees in aluminium sheet and plate up to 12.7 mm, for 25 alloys by temper and thickness, with a check of a chosen radius."
        ),
        methods=("Aluminum Standards and Data 1982, table 7.6",),
        keywords=("aluminum minimum bend radius", "6061-T6 bend radius sheet", "5052-H32 minimum inside bend radius", "press brake aluminium cold bending cracking", "Aluminum Standards and Data table 7.6", "铝板 最小折弯半径", "铝板 冷弯 内半径", "5052-H32 折弯 开裂",),
        related=("mechanical/A-9701", "mechanical/A-1107",),
    ),
    PlannedCalculation(
        id="mechanical/A-1108",
        name="Typical mechanical properties of wrought aluminium alloys (US data, 1982)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Typical tensile, yield and shear strength, elongation, Brinell hardness, endurance limit and modulus of 170 wrought aluminium alloys and tempers at room temperature, to compare alloys."
        ),
        methods=("Aluminum Standards and Data 1982, table 2.1",),
        keywords=("aluminum typical mechanical properties", "6061-T6 typical tensile yield strength hardness", "7075-T6 shear strength", "aluminium alloy fatigue endurance limit 5e8 cycles", "aluminium Brinell hardness by temper", "Aluminum Standards and Data table 2.1", "铝合金 典型力学性能", "6061-T6 布氏硬度 抗剪强度", "铝合金 疲劳极限 典型值",),
        related=("mechanical/A-1107", "mechanical/A-1305", "mechanical/M-1117",),
    ),
    PlannedCalculation(
        id="mechanical/A-9703",
        name="Straightness, twist, angle and flatness tolerances of extruded aluminium (US data, 1982)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Standard tolerances for bow, twist, length, angles and flat surfaces of extruded aluminium rod, bar and shapes, with a check of a measured bow and twist."
        ),
        methods=("Aluminum Standards and Data 1982, tables 11.3 to 11.12",),
        keywords=("aluminum extrusion straightness tolerance", "aluminium extrusion twist tolerance degrees per foot", "extruded shape flatness angularity tolerance", "allowable bow of extruded aluminium profile", "Aluminum Standards and Data table 11.4 11.5", "铝型材 直线度 允许偏差", "铝型材 扭拧度 允许偏差", "铝型材 弯曲度 平面间隙 角度偏差",),
        related=("mechanical/A-9702", "mechanical/A-9701",),
    ),
    PlannedCalculation(
        id="mechanical/A-8004",
        name="Aluminium alloy properties at high temperature (Shanghai draft standard 2021)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design strength, modulus of elasticity, specific heat and thermal conductivity of 14 aluminium alloys in a fire, and the critical temperature for a stress, by the 2021 draft of the Shanghai fire standard."
        ),
        methods=("Shanghai fire standard for long-span aluminium structures, consultation draft 2021, chapter 5",),
        keywords=("aluminium strength at high temperature China", "6061-T6 strength reduction factor fire Shanghai standard", "aluminum alloy elastic modulus reduction elevated temperature", "DG/TJ 08-2420 aluminium fire material", "上海 铝合金结构防火 高温材料参数", "铝合金 高温强度折减系数 kT", "铝合金 高温弹性模量 折减",),
        related=("mechanical/A-8001", "mechanical/A-8002", "mechanical/A-8003", "mechanical/A-8208",),
    ),
    PlannedCalculation(
        id="mechanical/A-8106",
        name="Heating of an aluminium member by a fire in a large hall (Shanghai draft standard 2021)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Air temperature in a large hall with a local fire and the temperature of an aluminium member there, with the radiation of the flame, by the 2021 draft of the Shanghai fire standard."
        ),
        methods=("Shanghai fire standard for long-span aluminium structures, consultation draft 2021, chapter 6",),
        keywords=("aluminium roof temperature large space fire", "aluminum member heating atrium fire flame radiation", "large hall fire air temperature aluminium structure", "DG/TJ 08-2420 aluminium member temperature", "大空间 铝合金构件 升温", "上海 铝合金结构防火 大空间火灾 温度", "铝合金 火源 火焰辐射 构件温度",),
        related=("mechanical/A-8103", "mechanical/A-8208", "mechanical/A-8101", "mechanical/G-8413",),
    ),
    PlannedCalculation(
        id="mechanical/A-8208",
        name="Aluminium member check at high temperature (Shanghai draft standard 2021)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength, buckling and critical temperature of an extruded aluminium I-section or box in compression, bending or both at a given metal temperature, by the 2021 draft of the Shanghai fire standard."
        ),
        methods=("Shanghai fire standard for long-span aluminium structures, consultation draft 2021, chapter 7",),
        keywords=("aluminium column critical temperature Shanghai standard", "aluminum beam-column fire resistance China", "aluminium member buckling elevated temperature", "DG/TJ 08-2420 aluminium member fire check", "上海 铝合金结构防火 构件验算", "铝合金 高温 轴心受压 稳定系数", "铝合金 压弯构件 高温 临界温度",),
        related=("mechanical/A-8004", "mechanical/A-8106", "mechanical/A-4005", "mechanical/A-8206",),
    ),
    PlannedCalculation(
        id="mechanical/A-1613",
        name="Two-span aluminium box beam by the continuous strength method (CSM)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Load that a two-span beam of aluminium box section carries when strain hardening and the shift of moments between support and span are used, with the strain that local buckling allows."
        ),
        methods=("Su, Young and Gardner 2016, continuous strength method",),
        keywords=("continuous strength method aluminium continuous beam", "CSM aluminum two-span beam collapse load", "moment redistribution aluminium hollow section strain hardening", "铝合金 连续强度法 两跨梁", "铝合金方管 弯矩重分布", "铝合金方管 两跨梁 应变硬化 极限荷载",),
        related=("mechanical/G-7406", "mechanical/A-4502", "mechanical/G-7108",),
    ),
    PlannedCalculation(
        id="mechanical/A-2406",
        name="Aluminium member in axial compression, factor φ (Russian code SP 128)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Buckling factor φ and compression that an aluminium member can carry by SP 128.13330, for eleven Russian alloys, with twisting of open U-sections."
        ),
        methods=("SP 128.13330.2016 clause 7.1, tables Г.1 to Г.3",),
        keywords=("SP 128.13330 aluminium compression buckling factor", "Russian code aluminium column phi", "AD31T1 column buckling coefficient", "коэффициент устойчивости центрально сжатых элементов алюминий СП 128", "продольный изгиб алюминиевые стержни", "俄标 铝合金 受压 稳定系数", "俄罗斯规范 铝结构 轴心受压 АД31",),
        related=("mechanical/A-2101", "mechanical/A-2405",),
    ),
    PlannedCalculation(
        id="mechanical/A-4304",
        name="Aluminium member in compression and bending (Russian code SP 128)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Check of an aluminium member with compression and a moment about one axis by SP 128.13330: strength, buckling in the plane of bending with φ_e, and buckling out of it."
        ),
        methods=("SP 128.13330.2016 clause 7.4, tables 16, 17 and Е.1 to Е.3",),
        keywords=("SP 128.13330 aluminium beam-column eccentric compression", "Russian code aluminium compression and bending phi e", "внецентренно сжатые сжато-изгибаемые элементы алюминий СП 128", "приведенный относительный эксцентриситет алюминий", "俄标 铝合金 压弯 偏心受压", "俄罗斯规范 铝结构 偏心受压 稳定系数",),
        related=("mechanical/A-2406", "mechanical/A-4301", "mechanical/A-4303",),
    ),
    PlannedCalculation(
        id="mechanical/A-9301",
        name="Round gusset plate joint of an aluminium lattice shell (TEMCOR type)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Force that the round top and bottom plates of a joint with six aluminium I-beams can carry: block tearing at the bolts and buckling of the middle of the plate, cold or in a fire."
        ),
        methods=("Formulas of Guo and others for aluminium gusset joints",),
        keywords=("aluminium gusset joint reticulated shell resistance", "TEMCOR joint aluminium dome gusset plate", "gusset plate block tearing buckling aluminium", "aluminium gusset joint elevated temperature", "铝合金板式节点 承载力", "盘形节点 铝合金网壳 节点板", "节点板 块状拉剪 中心区屈曲",),
        related=("mechanical/A-9304", "mechanical/A-9305",),
    ),
    PlannedCalculation(
        id="mechanical/A-9608",
        name="Aluminium beam that acts together with a concrete slab: plastic moment",
        tier="cloud",
        availability="hosted",
        summary=(
            "Plastic moment of an aluminium I-beam with a concrete slab on top, position of the neutral axis, number of shear connectors for full interaction, and stiffness of the pair."
        ),
        methods=("EN 1994-1-1 method applied to aluminium (Polus and Szumigala)",),
        keywords=("aluminium concrete composite beam moment resistance", "aluminium beam concrete slab shear connectors", "composite aluminium girder plastic neutral axis", "铝合金 混凝土 组合梁", "铝梁 混凝土板 组合 抗弯承载力", "铝合金-混凝土组合梁 剪力连接件 数量",),
        related=("mechanical/A-3105", "mechanical/A-1308",),
    ),
    PlannedCalculation(
        id="mechanical/R-1201",
        name="Durability of concrete for carbonation and frost (GB/T 50476)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Lowest concrete grade, largest water-binder ratio, least cover and crack width for a service life of 30, 50 or 100 years in the general environment and in frost, to GB/T 50476-2019."
        ),
        methods=("GB/T 50476-2019, chapters 4 and 5",),
        keywords=("durability cover GB/T 50476", "carbonation cover", "freeze thaw concrete", "air entrained concrete grade", "100 year service life cover", "混凝土耐久性设计", "一般环境 保护层", "冻融环境 混凝土", "引气混凝土 含气量", "最大水胶比",),
        related=("mechanical/R-1202", "mechanical/C-1416", "mechanical/C-1417",),
    ),
    PlannedCalculation(
        id="mechanical/R-1202",
        name="Durability of concrete in sea water and de-icing salt (GB/T 50476)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Exposure class, lowest concrete grade, largest water-binder ratio, least cover, crack width and chloride diffusion for a service life of 30, 50 or 100 years in chlorides, to GB/T 50476-2019."
        ),
        methods=("GB/T 50476-2019, chapter 6",),
        keywords=("chloride cover GB/T 50476", "marine concrete durability", "de-icing salt cover", "splash zone concrete", "chloride diffusion coefficient limit", "氯化物环境 保护层", "海洋环境 混凝土耐久性", "除冰盐 混凝土", "浪溅区 保护层", "氯离子扩散系数 限值",),
        related=("mechanical/R-1201", "mechanical/C-1417",),
    ),
    PlannedCalculation(
        id="mechanical/R-3105",
        name="Two-way slab by moment coefficients (IS 456 Annex D)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments in the middle and over the edges of a rectangular slab on four sides, for nine kinds of edges with held corners and for corners that may lift, and the bars with the torsion bars of the corners, to IS 456:2000."
        ),
        methods=("IS 456:2000, Annex D",),
        keywords=("two-way slab moment coefficients", "IS 456 Table 26", "IS 456 Table 27", "restrained slab", "torsion reinforcement corner", "Annex D", "印度规范 双向板", "双向板 弯矩系数", "角部抗扭钢筋", "IS 456 附录D",),
        related=("mechanical/R-3101", "mechanical/R-2701", "mechanical/R-2704", "mechanical/R-3107",),
    ),
    PlannedCalculation(
        id="mechanical/R-4111",
        name="Section of any shape under force and moments about two axes (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength of a reinforced concrete section with any outline, a hole and any bars, for an axial force together with moments about two axes, to GB/T 50010, annex E."
        ),
        methods=("GB/T 50010, Annex E, exact integration along the edges",),
        keywords=("biaxial bending any section", "fibre section analysis", "P-M-M interaction surface", "arbitrary concrete section strength", "hollow section column", "任意截面 双向压弯", "纤维法 正截面承载力", "N-Mx-My 曲面", "双向偏心受压", "GB 50010 附录E",),
        related=("mechanical/R-4109", "mechanical/R-4401", "mechanical/R-5010",),
    ),
    PlannedCalculation(
        id="mechanical/R-4401",
        name="L-, T- and cross-shaped column under biaxial bending (JGJ 149)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength of an L-, T- or cross-shaped concrete column with any bars, for an axial force together with moments about two axes, with the added eccentricity and the bending of the column, to JGJ 149-2017."
        ),
        methods=("JGJ 149-2017, chapter 5",),
        keywords=("L-shaped column biaxial bending", "T-shaped column strength", "specially shaped column", "cross-shaped column interaction", "异形柱 双向偏心受压", "异形柱 正截面承载力", "L形柱 承载力", "T形柱 纤维法", "十字形柱 压弯", "JGJ 149",),
        related=("mechanical/R-4402", "mechanical/R-4403", "mechanical/R-4404", "mechanical/R-4111",),
    ),
    PlannedCalculation(
        id="mechanical/R-4802",
        name="Seismic factors for the bent of a one-storey factory (GB/T 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Period, and factors on the seismic shear and moment of the concrete columns, for the action in space, the twist, the step between high and low bays and the crane bridge, when a one-storey factory is analysed as a flat bent."
        ),
        methods=("GB/T 50011-2010, Annex J",),
        keywords=("one-storey factory earthquake", "industrial building bent seismic factor", "space action factor", "crane bridge seismic factor", "high low bay column", "单层厂房 抗震", "横向平面排架 地震作用调整", "空间工作 扭转影响 调整系数", "高低跨 上柱 增大系数", "GB/T 50011 附录J",),
        related=("mechanical/R-4801", "mechanical/R-4805",),
    ),
    PlannedCalculation(
        id="mechanical/R-4805",
        name="Seismic forces along a one-storey factory (GB/T 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Period along the building and the seismic force at the top and at the crane girder of each row of columns, by the corrected stiffness method for one-storey factories with concrete columns."
        ),
        methods=("GB/T 50011-2010, Annex K",),
        keywords=("factory longitudinal earthquake", "corrected stiffness method", "column row seismic force", "bracing between columns seismic", "industrial building period", "单层厂房 纵向抗震", "修正刚度法", "柱列 地震作用", "柱间支撑 影响系数", "GB/T 50011 附录K",),
        related=("mechanical/R-4802", "mechanical/R-4801",),
    ),
    PlannedCalculation(
        id="mechanical/R-5010",
        name="Wall group or core under biaxial bending (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength of a group of concrete walls that act as one section, such as an L, T, U, a core or a tube, for an axial force together with moments about two axes, to GB/T 50010, annex E."
        ),
        methods=("GB/T 50010, Annex E, exact integration along the edges",),
        keywords=("core wall biaxial bending", "wall group interaction", "flanged shear wall strength", "U-shaped wall", "composite wall section P-M", "组合墙肢 压弯", "核心筒 双向压弯", "带翼缘剪力墙 正截面承载力", "任意形状墙肢 纤维法", "剪力墙 组合截面",),
        related=("mechanical/R-5001", "mechanical/R-5003", "mechanical/R-4111",),
    ),
    PlannedCalculation(
        id="mechanical/R-8402",
        name="Fire resistance of a concrete beam by table (EN 1992-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least width, axis distance and web of a reinforced or prestressed concrete beam for a standard fire of 30 to 240 minutes, simply supported or continuous, and the highest class that the beam reaches."
        ),
        methods=("EN 1992-1-2:2004, 5.6",),
        keywords=("fire resistance beam table", "minimum width axis distance", "R 60", "R 90", "R 120", "EN 1992-1-2 Table 5.5", "EN 1992-1-2 Table 5.6", "tabulated data", "梁 耐火极限", "查表法 梁", "轴线距离", "欧标 抗火 梁",),
        related=("mechanical/R-8401", "mechanical/R-8403", "mechanical/R-8406", "mechanical/R-8409", "mechanical/R-8410",),
    ),
    PlannedCalculation(
        id="mechanical/R-8403",
        name="Fire resistance of slabs, walls and ties by table (EN 1992-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least thickness and axis distance of solid, flat and ribbed slabs, partitions, bearing walls, fire walls and concrete ties for a standard fire of 30 to 240 minutes, and the highest class that the member reaches."
        ),
        methods=("EN 1992-1-2:2004, 5.4, 5.5 and 5.7",),
        keywords=("fire resistance slab table", "fire resistance wall thickness", "REI 60", "REI 90", "REI 120", "flat slab fire", "ribbed slab fire", "fire wall", "EN 1992-1-2 Table 5.8", "EN 1992-1-2 Table 5.4", "板 耐火极限", "墙 耐火极限", "防火墙 厚度", "查表法 板",),
        related=("mechanical/R-8402", "mechanical/R-8401", "mechanical/R-8406", "mechanical/R-8409",),
    ),
    PlannedCalculation(
        id="mechanical/R-8412",
        name="Fire resistance of concrete members by table (IS 456)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least size and nominal cover of beams, slabs, ribbed floors, columns and walls for a fire resistance of half an hour to four hours, and the time that the member reaches, to IS 456:2000."
        ),
        methods=("IS 456:2000, 21 and Table 16A",),
        keywords=("fire resistance IS 456", "nominal cover fire", "Table 16A", "minimum dimensions fire", "2 hour fire rating", "印度规范 耐火", "耐火极限 保护层", "最小尺寸 耐火", "IS 456 表16A",),
        related=("mechanical/R-8402", "mechanical/R-8403", "mechanical/R-8401",),
    ),
    PlannedCalculation(
        id="mechanical/R-9009",
        name="Stress and extra bars at an opening in a silo wall (GB 50077)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stress along the edge and near the corners of a square or oblong opening in the wall of a round concrete silo, and the extra bars beside it, to GB 50077-2017."
        ),
        methods=("GB 50077-2017, Annex G",),
        keywords=("silo wall opening", "stress around rectangular opening", "opening reinforcement silo", "corner stress concentration opening", "筒仓 仓壁洞口", "洞口应力", "洞口附加钢筋", "矩形洞口 应力集中", "GB 50077 附录G",),
        related=("mechanical/R-9001", "mechanical/R-9004",),
    ),
    PlannedCalculation(
        id="mechanical/R-9506",
        name="Largest height and slenderness of tall concrete buildings (JGJ 3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest height of class A and class B and largest ratio of height to width of a tall concrete building, by structural system and earthquake zone, to JGJ 3-2010, 3.3."
        ),
        methods=("JGJ 3-2010, 3.3",),
        keywords=("maximum building height", "height to width ratio", "tall building class A height", "class B height", "JGJ 3 Table 3.3.1", "最大适用高度", "高宽比", "A级高度", "B级高度", "超限高层", "高层建筑",),
        related=("mechanical/L-8116", "mechanical/R-9501", "mechanical/R-9502", "mechanical/R-9505",),
    ),
    PlannedCalculation(
        id="mechanical/R-9602",
        name="Moment-curvature curve and ductility of a section (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and curvatures at yield, at the largest moment and at the end for a rectangular or T-shaped concrete section with an axial force, and its curvature ductility, with the material curves of GB/T 50010, annex C."
        ),
        methods=("GB/T 50010, Annex C, equilibrium of plane sections",),
        keywords=("moment curvature", "curvature ductility", "yield curvature", "ultimate curvature", "section ductility factor", "plastic hinge section analysis", "弯矩曲率", "曲率延性系数", "屈服曲率", "极限曲率", "截面延性", "GB 50010 附录C",),
        related=("mechanical/R-1002", "mechanical/R-4109", "mechanical/R-9601", "mechanical/R-4111",),
    ),
    PlannedCalculation(
        id="mechanical/R-9708",
        name="Properties of concrete at low temperature (GB 51081)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength, elastic modulus, stress-strain curve, thermal expansion, conductivity, specific heat and Poisson's ratio of concrete from −40 °C to −197 °C, as in tanks for liquid natural gas, to GB 51081-2015."
        ),
        methods=("GB 51081-2015",),
        keywords=("cryogenic concrete", "LNG tank concrete properties", "low temperature concrete strength", "concrete at -165 C", "thermal conductivity cold concrete", "低温环境混凝土", "液化天然气储罐 混凝土", "低温 弹性模量", "低温 热膨胀系数", "GB 51081",),
        related=("mechanical/R-1002",),
    ),
    PlannedCalculation(
        id="mechanical/R-9801",
        name="Concrete strength from rebound hammer readings (JGJ/T 23)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Estimated compressive strength of the concrete in a member or a batch from rebound numbers and carbonation depth, with the corrections for the angle of the hammer, to JGJ/T 23-2011."
        ),
        methods=("JGJ/T 23-2011",),
        keywords=("rebound hammer", "Schmidt hammer strength", "in-situ concrete strength", "carbonation depth correction", "JGJ/T 23", "回弹法", "回弹值 强度换算", "混凝土强度推定值", "泵送混凝土 测强曲线", "碳化深度 修正",),
        related=("mechanical/R-9802", "mechanical/R-9803",),
    ),
    PlannedCalculation(
        id="mechanical/K-3210",
        name="Crane girder with posts and no diagonals (Vierendeel girder)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and forces in chords and posts of a crane bridge girder without diagonals, with a trolley load that runs along the upper chord and an even load, and its deflection."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("vierendeel girder crane bridge", "open frame girder without diagonals", "crane girder posts moment chord", "vierendeel truss moving load", "空腹桁架 主梁 起重机", "空腹梁 内力 计算", "无斜杆 桁架 桥架", "空腹桁架 移动载荷 挠度",),
        related=("mechanical/K-5104", "mechanical/K-5103", "mechanical/K-2501",),
    ),
    PlannedCalculation(
        id="mechanical/K-3309",
        name="Trolley frame as a grid of side beams and cross beams",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, wheel loads and sinking of the frame of a crane trolley with two side beams on four wheels and any number of cross beams, with loads from the drum, the sheaves and the drives."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("crane trolley frame grid beam", "trolley frame cross beam moment", "hoist trolley side beam strength", "trolley wheel loads frame stiffness", "小车架 强度 计算", "小车架 纵梁 横梁 弯矩", "起重小车 车架 平面梁格", "小车架 刚度 变形",),
        related=("mechanical/K-3308", "mechanical/K-3306", "mechanical/K-3307", "mechanical/K-3312", "mechanical/K-6312",),
    ),
    PlannedCalculation(
        id="mechanical/K-3311",
        name="Bridge crane with two girders and rigid end carriages as a grid",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, torque, deflections and wheel loads of a crane bridge with two girders that are joined rigidly to the end carriages, with different trolley loads on the two girders."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("double girder bridge crane grid", "rigid end carriage girder clamp moment", "load share two crane girders", "bridge crane end carriage torsion stiffness", "双梁桥架 载荷分配", "主梁 端梁 刚性连接 弯矩", "桥架 整体刚度 端梁 扭转", "桥式起重机 空间 梁格",),
        related=("mechanical/K-3302", "mechanical/K-3006", "mechanical/K-2501", "mechanical/K-3305",),
    ),
    PlannedCalculation(
        id="mechanical/K-3403",
        name="Gantry crane leg in its own plane: L, C, U and A legs",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, forces and corner loads of a gantry crane leg in the plane across the girder, for legs in the shape of L, C, U or A, from the girder load beside the middle and a force along the rails."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("gantry crane leg plane moment", "L leg gantry crane single girder", "C leg gantry moment knee", "A frame gantry leg forces braking", "U frame gantry leg sill beam", "支腿平面 内力 门式起重机", "L形支腿 弯矩", "C形支腿 计算", "A形支腿 U形支腿 门吊",),
        related=("mechanical/K-3402", "mechanical/K-3408", "mechanical/K-3409", "mechanical/K-3411", "mechanical/K-2407",),
    ),
    PlannedCalculation(
        id="mechanical/K-4005",
        name="Lattice boom with side load: second-order moment and shift",
        tier="cloud",
        availability="hosted",
        summary=(
            "Sideways shift of the head of a lattice boom and the moment at its foot, with the axial force on the bent boom, the own weight, side wind, a lean from the start and the ropes that pull the head back."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("lattice boom side load deflection second order", "boom side deflection limit 2 percent", "crane boom sideways moment p-delta", "boom amplification axial force side load", "桁架臂 侧向载荷 二阶弯矩", "起重臂 旁弯 挠度 放大", "臂架 侧载 臂头 位移", "臂架 回转平面 二阶 效应",),
        related=("mechanical/K-4004", "mechanical/K-4001", "mechanical/K-4002", "mechanical/K-4012",),
    ),
    PlannedCalculation(
        id="mechanical/K-4010",
        name="Jib on a crane boom: stays, strut and forces on the boom head",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces in the front stay, back stay, strut and jib of a crane boom with a fixed or luffing jib at its head, and what they do to the boom, from the load, the jib weight and the angles."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("fixed jib crane boom stay force", "luffing jib strut back stay", "fly jib forces boom head", "jib mast pendant force crawler crane", "副臂 拉索 撑杆 内力", "固定副臂 塔式副臂 受力", "主臂 臂头 副臂 压力", "履带吊 副臂 前拉板 后拉板",),
        related=("mechanical/K-4001", "mechanical/K-4012", "mechanical/K-4004", "mechanical/K-4205", "mechanical/K-5107",),
    ),
    PlannedCalculation(
        id="mechanical/K-4110",
        name="Telescopic boom deflection with play and axial force",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shift of the head of a telescopic boom from bending of its sections, play at the overlaps and the axial force on the bent boom, in the luffing plane or to the side, with the largest moment."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("telescopic boom deflection play overlap", "telescopic boom second order moment", "boom section clearance head deflection", "truck crane boom deflection calculation", "伸缩臂 挠度 计算", "伸缩臂 搭接间隙 附加挠度", "吊臂 二阶 弯矩 轴向力", "多节臂 臂头 位移",),
        related=("mechanical/K-4106", "mechanical/K-4101", "mechanical/K-4102", "mechanical/K-4104", "mechanical/K-4109",),
    ),
    PlannedCalculation(
        id="mechanical/K-5002",
        name="Free standing tower crane: moments with the bent shape",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments along the mast of a free standing tower crane with the vertical load on the bent mast, own weight, wind, a lean and a base that can turn, with top shift, buckling factor and leg forces."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("tower crane mast second order moment", "free standing tower crane p-delta", "tower crane base moment deflection", "mast bending moment over height tower crane", "塔身 弯矩 二阶 效应", "塔机 独立高度 塔身 弯矩包络", "塔身 顶部 位移 附加弯矩", "塔吊 独立状态 塔身 主肢 内力",),
        related=("mechanical/K-5201", "mechanical/K-5202", "mechanical/K-5009", "mechanical/K-4005",),
    ),
    PlannedCalculation(
        id="mechanical/K-5202",
        name="Tower crane mast on elastic wall ties",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tie forces, moments and shift of a tower crane mast when wall ties and the wall give way a little, with ties at any height and of any stiffness, compared with stiff ties."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("tower crane mast elastic ties reaction", "wall tie stiffness tower crane", "tower crane tie force spring support", "mast on elastic supports tie-in", "塔机 附着 弹性支承 反力", "附着点 刚度 塔身 弯矩", "附着杆 变形 附着力", "塔吊 附墙 弹性 支座 计算",),
        related=("mechanical/K-5201", "mechanical/K-5203", "mechanical/K-5204", "mechanical/K-5002",),
    ),
    PlannedCalculation(
        id="mechanical/K-5206",
        name="Tower crane: free height above the top tie and number of ties",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest height of a tower crane mast that stands free and above its top wall tie, from the moment that the mast can carry and a safety against buckling, and the number of ties for a wanted height."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("tower crane maximum free height above tie", "tower crane number of ties height", "free standing height mast moment limit", "tie spacing tower crane mast", "塔机 附着间距 计算", "塔吊 最大自由高度", "塔机 独立高度 反算", "附着 道数 起升高度",),
        related=("mechanical/K-5201", "mechanical/K-5202", "mechanical/K-5002", "mechanical/K-5205", "mechanical/K-5009",),
    ),
    PlannedCalculation(
        id="mechanical/K-6002",
        name="Outrigger loads of a mobile crane with a chassis that twists",
        tier="cloud",
        availability="hosted",
        summary=(
            "Loads of the four outriggers of a mobile crane when the chassis twists and the feet give way by different amounts, for one slew angle or the worst one, compared with a stiff chassis."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("outrigger load flexible chassis", "mobile crane outrigger reaction torsion stiffness frame", "four outriggers uneven ground stiffness", "truck crane support load chassis twist", "支腿 反力 车架 柔度", "汽车吊 支腿 压力 车架 扭转", "四支点 支腿反力 弹性", "支腿 载荷 车架 刚度 分配",),
        related=("mechanical/K-6001", "mechanical/K-6003", "mechanical/K-6004", "mechanical/K-7002",),
    ),
    PlannedCalculation(
        id="mechanical/K-6302",
        name="Pretension of a guy rope and its pull after the mast head moves",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pull in a guy rope when the head of the mast moves toward or away from its anchor, with stretch and sag of the rope, and sag and swing frequency for checking the pretension on site."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("guy rope pretension sag", "guyed mast rope pull displacement", "Ernst modulus guy rope", "缆风绳 初拉力", "缆风绳 垂度 张力", "桅杆 缆风 刚度",),
        related=("mechanical/K-6301", "mechanical/K-6306", "mechanical/K-6304", "mechanical/K-7106",),
    ),
    PlannedCalculation(
        id="mechanical/K-6308",
        name="Track rope of a cable crane: pull after load and temperature change",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pull and sag of the fixed track rope of a cable crane or cableway when a load comes on it, the temperature changes or an anchor moves, from the pull that was measured without load."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("track rope tension temperature change load", "cable crane rope state equation", "cableway rope sag anchored both ends", "suspended rope tension from stringing to loaded", "缆索起重机 承载索 张力 温度", "承载索 状态方程", "缆索吊 主索 垂度 张力", "主索 安装张力 荷载 温度 变化",),
        related=("mechanical/K-6306", "mechanical/K-6307", "mechanical/K-6302",),
    ),
    PlannedCalculation(
        id="mechanical/K-2214",
        name="Fatigue life of a crane girder under a moving trolley",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of lifts and years until a welded detail of a crane girder fails in fatigue, from the lifts of a working day, the stress history while the trolley moves, rainflow counting and the damage sum."
        ),
        methods=("EN 1993-1-9:2005 fatigue lines; linear damage sum with rainflow counting",),
        keywords=("行车主梁 还能用多少年", "主梁 剩余 使用年限 每年 吊几次", "crane girder fatigue life moving trolley", "rainflow miner damage crane girder", "remaining fatigue life overhead crane girder", "load spectrum trolley stress history", "起重机主梁 疲劳寿命", "主梁 设计寿命 雨流计数 累积损伤", "移动小车 应力谱 Miner", "桥式起重机 疲劳 载荷谱",),
        related=("mechanical/K-2201", "mechanical/K-2208", "mechanical/K-3012", "mechanical/K-8206", "mechanical/G-8301",),
    ),
    PlannedCalculation(
        id="mechanical/K-2314",
        name="Web panels of a crane box girder: buckling along the whole span",
        tier="cloud",
        availability="hosted",
        summary=(
            "Buckling safety of every web panel and of the top flange of a crane box girder, panel by panel along the span, with the worst place of the trolley for each panel, by IS 807."
        ),
        methods=("IS 807:2006",),
        keywords=("行车主梁 腹板 加劲肋 间距 沿全跨 哪一格 最危险", "crane box girder web panel buckling along span", "moving trolley web plate stability check", "IS 807 clause 16 web panels stiffeners", "longitudinal stiffener box girder buckling", "主梁 腹板 区格 稳定 逐格", "箱形梁 腹板 局部稳定 移动小车", "横向加劲肋 纵向加劲肋 区格校核", "起重机 主梁 腹板 屈曲",),
        related=("mechanical/K-2301", "mechanical/K-3012", "mechanical/K-2309", "mechanical/K-3102", "mechanical/K-3015",),
    ),
    PlannedCalculation(
        id="mechanical/K-3012",
        name="Box girder of a bridge crane: strength at several sections",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending, shear, wheel pressure and combined stress of a crane box girder at middle, quarter, support and other sections, each with the worst trolley place and the factors of IS 807."
        ),
        methods=("IS 807:2006",),
        keywords=("crane box girder strength check middle quarter support", "bridge crane girder stress moving trolley sections", "IS 807 girder strength impact duty factor", "box girder combined stress wheel load", "起重机主梁 强度 成套校核", "箱形主梁 跨中 四分之一跨 支承处", "桥式起重机 主梁 应力 移动小车", "主梁 截面 强度 利用率",),
        related=("mechanical/K-3007", "mechanical/K-2314", "mechanical/K-2002", "mechanical/K-3101", "mechanical/K-3015", "mechanical/K-2501",),
    ),
    PlannedCalculation(
        id="mechanical/K-3015",
        name="Lightest box girder for a bridge crane",
        tier="cloud",
        availability="hosted",
        summary=(
            "Depth, width and plate thicknesses of the lightest box girder of a bridge crane that meets strength, plate buckling, deflection and the proportions of IS 807 at the same time."
        ),
        methods=("IS 807:2006",),
        keywords=("行车主梁 截面 取多大", "最轻 主梁 截面 吨 米跨", "lightest crane box girder design", "minimum weight bridge crane girder optimization", "optimum box girder depth plate thickness", "crane girder sizing strength deflection buckling", "箱形主梁 最小自重 优化", "起重机主梁 截面 选型 自动", "主梁 梁高 板厚 优化设计", "桥式起重机 主梁 轻量化",),
        related=("mechanical/K-3012", "mechanical/K-2314", "mechanical/K-2501", "mechanical/K-2309", "mechanical/K-2214",),
    ),
    PlannedCalculation(
        id="mechanical/K-3208",
        name="Bridge crane girder made of four trusses: member forces",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces in the main truss below the rail, the outer truss at the walkway and the two horizontal trusses of a four-truss bridge crane, with the bending of the rail chord between the nodes."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("four truss bridge crane girder", "lattice bridge crane main truss auxiliary truss", "horizontal truss of a crane bridge", "crane truss girder rail chord bending", "crane lattice girder member forces trolley", "四桁架 桥架 内力", "主桁架 辅助桁架 水平桁架", "桁架式桥式起重机 杆件内力", "起重机 桁架主梁 上弦 局部弯曲",),
        related=("mechanical/K-3305", "mechanical/K-3007", "mechanical/K-2406", "mechanical/K-3012", "mechanical/K-2002",),
    ),
    PlannedCalculation(
        id="mechanical/K-4013",
        name="Lattice boom: load by the strength of the chords",
        tier="cloud",
        availability="hosted",
        summary=(
            "Load that a lattice boom can carry at a given angle before its most loaded chord reaches its limit, with own weight, luffing ropes, side load, wind and the bent shape in both planes, and the largest radius for a wanted load."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("lattice boom load chart strength", "crawler crane boom capacity chord force", "boom rated load structural limit radius", "lattice boom second order side load capacity", "桁架臂 起重量 特性曲线 强度", "履带吊 臂架 强度控制 起重量", "起重臂 主弦杆 承载 起重量 幅度", "起重性能表 结构强度 段",),
        related=("mechanical/K-4005", "mechanical/K-4001", "mechanical/K-4003", "mechanical/K-4010", "mechanical/K-7003", "mechanical/K-5004",),
    ),
    PlannedCalculation(
        id="mechanical/K-5211",
        name="Tower crane climbing cage: rollers, crossbeam and steps",
        tier="cloud",
        availability="hosted",
        summary=(
            "Roller forces of the climbing cage of a tower crane, and the strength of the crossbeam below the ram, the steps on the mast with their welds, and the cage legs."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("tower crane climbing cage strength", "climbing frame guide roller force", "tower crane climbing crossbeam", "mast step climbing lug weld", "jacking of a tower crane unbalanced moment", "塔机 顶升套架 强度", "顶升横梁 计算", "踏步 焊缝 强度", "顶升 滚轮 反力 不平衡力矩",),
        related=("mechanical/K-5210", "mechanical/K-5208", "mechanical/K-5201", "mechanical/K-5003", "mechanical/K-2101",),
    ),
    PlannedCalculation(
        id="mechanical/K-6005",
        name="Mobile crane chassis on four jacks: bending and torsion",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending, torsion and combined stress of the chassis frame of a mobile crane on four jacks for all slewing angles, with the loads on the jacks and the moment of the outrigger beams."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("mobile crane chassis frame strength", "carrier frame torsion outriggers", "truck crane frame bending and torsion", "outrigger jack loads elastic frame", "one outrigger lifts off mobile crane", "汽车起重机 车架 强度 计算", "底盘大梁 弯扭", "支腿反力 车架扭转刚度", "起重机 车架 四支腿 三支腿",),
        related=("mechanical/K-6001", "mechanical/K-6003", "mechanical/K-6004", "mechanical/K-6002",),
    ),
    PlannedCalculation(
        id="mechanical/K-6105",
        name="Quay crane: moments of girder and hinged boom, stays and supports",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest moments of the girder and of the hinged boom of a ship to shore crane while the trolley moves from the back reach to the tip, with the forces of fore stays, back stay, mast and legs."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("ship to shore crane boom girder moment", "quay crane girder moving trolley moment envelope", "container crane forestay force boom hinge", "STS crane boom tip deflection", "岸桥 前大梁 后大梁 内力", "岸边集装箱起重机 大梁 弯矩包络", "岸桥 前拉杆 小车 移动载荷", "岸桥 大梁 铰点 挠度",),
        related=("mechanical/K-6106", "mechanical/K-6109", "mechanical/K-3405", "mechanical/K-3004", "mechanical/K-2214",),
    ),
    PlannedCalculation(
        id="mechanical/K-8207",
        name="Uprating a crane: structure at a higher rated load",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks the results of an old calculation at a higher rated load, gives the largest load that every check allows, and the lifts that are left before fatigue ends the life."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("旧行车 改成 更大吨位", "行车 加大 吨位 结构 重新核对", "crane uprating structural check", "increase rated capacity of a crane", "crane modernization higher load", "crane derating largest allowable load", "remaining life after uprating", "起重机 增容 改造 结构复核", "提高额定起重量 校核", "起重机 降载使用 允许起重量", "改造后 剩余寿命",),
        related=("mechanical/K-8206", "mechanical/K-8201", "mechanical/K-8209", "mechanical/K-8210", "mechanical/K-2214",),
    ),
    PlannedCalculation(
        id="mechanical/K-8211",
        name="Bridge crane girder: full check report",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength, wheel pressure, plate buckling, deflection, proportions and fatigue of a welded box girder of a bridge crane in one report, with the governing check."
        ),
        methods=("IS 807:2006",),
        keywords=("行车主梁 强度 稳定 挠度 疲劳 一次 校核 完", "bridge crane girder calculation report", "complete check of a crane box girder", "IS 807 crane girder verification", "overhead crane girder strength stability deflection fatigue", "crane structure check summary", "桥式起重机 主梁 校核报告", "起重机 金属结构 成套计算", "箱形主梁 强度 稳定 刚度 疲劳", "主梁 计算书",),
        related=("mechanical/K-3012", "mechanical/K-2314", "mechanical/K-3015", "mechanical/K-2214", "mechanical/K-2501",),
    ),
    PlannedCalculation(
        id="mechanical/R-1414",
        name="Forces in a plane concrete frame (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, shear and axial forces and drifts of a regular plane concrete frame with up to 8 bays and 20 storeys by the displacement method, with factors for cracked sections, flanges, rigid joints and shear deformation, and with the live load in the worst bays."
        ),
        methods=("Displacement method; GB/T 50010-2010; JGJ 3-2010",),
        keywords=("frame analysis", "plane frame", "stiffness method", "matrix displacement method", "rigid end zone", "cracked stiffness", "live load pattern", "storey drift", "GB/T 50010", "JGJ 3", "平面框架内力", "矩阵位移法", "刚域", "刚度折减", "活荷载不利布置", "层间位移",),
        related=("mechanical/R-1411", "mechanical/R-1413", "mechanical/R-4102", "mechanical/R-1403", "mechanical/G-4314",),
    ),
    PlannedCalculation(
        id="mechanical/R-2404",
        name="Least height of a beam and its bars for strength, cracks and deflection (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the lowest rectangular or T-beam that meets bending strength, crack width and deflection together, and the bars with the least steel for it, to GB/T 50010."
        ),
        methods=("GB/T 50010-2010, 6.2, 7.1 and 7.2",),
        keywords=("beam depth selection", "least beam height", "beam size for deflection", "bars for crack control", "梁高 反算", "满足挠度 裂缝 梁高", "梁截面 自动选择", "梁配筋 选择", "GB 50010",),
        related=("mechanical/R-2001", "mechanical/R-2401", "mechanical/R-2403", "mechanical/R-2908",),
    ),
    PlannedCalculation(
        id="mechanical/R-2908",
        name="Complete design of a continuous beam (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and shears of a continuous beam of up to seven spans with live load in the worst places and redistribution, and from them the bars, stirrups, cracks and deflections, to GB/T 50010."
        ),
        methods=("GB/T 50010-2010, chapters 5 to 8",),
        keywords=("continuous beam design", "multi-span beam", "live load patterns envelope", "moment redistribution design", "beam reinforcement schedule", "连续梁 成套设计", "多跨连续梁 配筋", "活荷载最不利布置", "弯矩调幅 配筋", "连续梁 裂缝 挠度", "GB 50010",),
        related=("mechanical/R-1403", "mechanical/R-2001", "mechanical/R-2102", "mechanical/R-2401", "mechanical/R-2403",),
    ),
    PlannedCalculation(
        id="mechanical/R-2909",
        name="Complete design of a continuous beam (EN 1992-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and shears of a continuous beam of up to seven spans with live load in the worst places and redistribution, and from them the bars, links, cracks and deflections, to EN 1992-1-1."
        ),
        methods=("EN 1992-1-1:2004, chapters 5 to 9",),
        keywords=("continuous beam design", "multi-span beam Eurocode", "live load patterns envelope", "moment redistribution design", "EN 1992", "Eurocode 2", "欧标 连续梁 成套设计", "欧洲规范 多跨连续梁 配筋", "活荷载最不利布置", "弯矩重分布",),
        related=("mechanical/R-1404", "mechanical/R-2501", "mechanical/R-2502", "mechanical/R-2509", "mechanical/R-2513",),
    ),
    PlannedCalculation(
        id="mechanical/R-2910",
        name="Complete design of a continuous beam (IS 456)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and shears of a continuous beam of up to seven spans with live load in the worst places and redistribution, and from them the bars, links, cracks and deflections, to IS 456."
        ),
        methods=("IS 456:2000",),
        keywords=("continuous beam design", "multi-span beam IS 456", "live load patterns envelope", "moment redistribution design", "IS 456", "印度标准 连续梁 成套设计", "印标 多跨连续梁 配筋", "活荷载最不利布置", "弯矩重分布",),
        related=("mechanical/R-2701", "mechanical/R-2702", "mechanical/R-2704", "mechanical/R-2705",),
    ),
    PlannedCalculation(
        id="mechanical/R-2911",
        name="One beam section to four codes: GB/T 50010, EN 1992, ACI 318-95 and IS 456",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending steel and stirrups of the same beam section under the same dead and live load to GB/T 50010, Eurocode 2, ACI 318-95 and IS 456, each with its own load and strength factors."
        ),
        methods=("GB/T 50010, EN 1992-1-1, ACI 318-95 and IS 456",),
        keywords=("compare concrete codes", "beam GB against Eurocode", "reinforcement by code", "code comparison beam", "多规范对比", "梁 配筋 中欧美对比", "国标 欧标 美标 印度 对比", "规范比较 梁截面", "同一弯矩 配筋差别",),
        related=("mechanical/R-2001", "mechanical/R-2102", "mechanical/R-2501", "mechanical/R-2502", "mechanical/R-2601", "mechanical/R-2602", "mechanical/R-2701", "mechanical/R-2702",),
    ),
    PlannedCalculation(
        id="mechanical/R-3009",
        name="Thickness and bars of a one-way slab, chosen automatically (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the thinnest one-way slab of one to five equal spans that meets bending, shear, crack width and deflection, and the bar size and spacing with the least steel, to GB/T 50010."
        ),
        methods=("GB/T 50010-2010",),
        keywords=("one-way slab design", "slab thickness selection", "slab bar spacing choice", "least steel slab", "单向板 自动配筋", "板厚 选择", "楼板 配筋方案", "连续板 设计", "GB 50010",),
        related=("mechanical/R-3001", "mechanical/R-3002", "mechanical/R-2908", "mechanical/R-3110",),
    ),
    PlannedCalculation(
        id="mechanical/R-3110",
        name="Complete design of a two-way slab (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Elastic moments with live load on alternate panels, spacing of the bottom and top bars, crack widths, deflection and shear of a rectangular two-way slab with simple or fixed edges, to GB/T 50010."
        ),
        methods=("GB/T 50010-2010; elastic plate theory",),
        keywords=("two-way slab design", "slab reinforcement", "rectangular slab fixed edges", "panel slab bars", "双向板 成套设计", "双向板 配筋", "楼板 弹性内力 配筋", "双向板 裂缝 挠度", "GB 50010",),
        related=("mechanical/R-3101", "mechanical/R-3109", "mechanical/R-3002", "mechanical/R-3009",),
    ),
    PlannedCalculation(
        id="mechanical/R-3111",
        name="Slab with openings or an odd shape by finite elements",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, deflection and support forces of a slab with openings, cut-out corners, columns and walls under even and patch loads, by finite elements for thin plates, with design moments for bars both ways."
        ),
        methods=("Finite elements for thin plates; design moments after Wood and Armer",),
        keywords=("slab with opening", "finite element slab", "L-shaped slab", "irregular slab", "slab on columns and walls", "plate with hole moments", "开洞板", "楼板开大洞 内力", "异形板 有限元", "L形板 弯矩", "不规则楼板",),
        related=("mechanical/R-3101", "mechanical/R-3110", "mechanical/R-2001", "mechanical/R-3301",),
    ),
    PlannedCalculation(
        id="mechanical/R-3312",
        name="Punching design of a slab at a column, with stirrups, studs or a drop panel (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks a flat slab at an inner, edge or corner column for punching with the moment, and sizes stirrups, headed studs and a drop panel to choose from, to GB/T 50010 and JGJ 92."
        ),
        methods=("GB/T 50010-2010, 6.5 and Annex F; JGJ 92-2016",),
        keywords=("punching shear design", "flat slab column joint", "drop panel size", "headed studs punching", "punching stirrups", "冲切 成套设计", "板柱节点 设计", "托板 尺寸", "抗冲切 箍筋 栓钉", "无梁楼盖 冲切", "GB 50010",),
        related=("mechanical/R-3301", "mechanical/R-3302", "mechanical/R-3303", "mechanical/R-3310",),
    ),
    PlannedCalculation(
        id="mechanical/R-4310",
        name="Complete seismic design of a frame column (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Raised moments and shears, number of bars for biaxial bending, axial force ratio, ties at the ends and between them for a rectangular frame column under up to 20 load combinations with an earthquake, to GB/T 50010."
        ),
        methods=("GB/T 50010-2010, 6.2 and 11.4",),
        keywords=("seismic column design", "frame column reinforcement", "biaxial column bars", "strong column weak beam", "column ties design", "抗震柱 成套设计", "框架柱 配筋设计", "双向压弯 柱配筋", "柱箍筋加密区 设计", "强柱弱梁 强剪弱弯", "GB 50010",),
        related=("mechanical/R-4301", "mechanical/R-4303", "mechanical/R-4306", "mechanical/R-4111",),
    ),
    PlannedCalculation(
        id="mechanical/R-4510",
        name="Complete design of a rectangular column (EN 1992-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Slenderness, imperfections, second-order moments, number of bars for bending about both axes and ties of a rectangular column under up to 20 load combinations, to EN 1992-1-1."
        ),
        methods=("EN 1992-1-1:2004, 5.2, 5.8, 6.1 and 9.5",),
        keywords=("column design Eurocode 2", "slender column reinforcement", "biaxial column bars EC2", "nominal curvature method", "欧标柱 成套设计", "欧标 柱配筋", "欧标 细长柱 二阶弯矩", "双向压弯 欧标", "EN 1992-1-1",),
        related=("mechanical/R-4501", "mechanical/R-4504", "mechanical/R-4505", "mechanical/R-4506",),
    ),
    PlannedCalculation(
        id="mechanical/R-5109",
        name="Complete design of a shear wall (JGJ 3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Raised forces, axial force ratio, kind and length of the ends, bars at the ends, level and upright spread bars, sliding and buckling of a straight concrete wall under up to 20 load combinations, to JGJ 3-2010."
        ),
        methods=("JGJ 3-2010, chapter 7",),
        keywords=("shear wall design", "structural wall reinforcement", "boundary element design", "wall end bars", "剪力墙 成套设计", "剪力墙 配筋设计", "约束边缘构件 设计", "构造边缘构件", "剪力墙 分布钢筋", "墙肢 内力调整", "JGJ 3",),
        related=("mechanical/R-5001", "mechanical/R-5003", "mechanical/R-5004", "mechanical/R-5103", "mechanical/R-5010",),
    ),
    PlannedCalculation(
        id="mechanical/R-6304",
        name="Deep beam with web openings by strut and tie (EN 1992-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Struts above and below an opening in each half of a simply supported deep beam, the ties at the bottom and above the opening, and the largest load whose struts fit around it, with the limits of EN 1992-1-1, 6.5."
        ),
        methods=("EN 1992-1-1:2004, 6.5",),
        keywords=("deep beam with opening", "web opening strut and tie", "transfer beam with hole", "load path around opening", "wall beam door opening", "开洞深梁", "带洞口深梁 拉压杆模型", "深梁开洞 压杆绕洞口", "转换梁 洞口",),
        related=("mechanical/R-6301", "mechanical/R-6302", "mechanical/R-6303", "mechanical/R-2706",),
    ),
    PlannedCalculation(
        id="mechanical/R-7209",
        name="Design of a prestressed continuous beam with bonded tendons (GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of strands, bars, losses, secondary moments, cracks, shear, deflection and the stresses while stressing of a post-tensioned beam with one to seven spans, to GB/T 50010 and JGJ 369."
        ),
        methods=("GB/T 50010-2010, chapter 10; JGJ 369-2016",),
        keywords=("post-tensioned continuous beam design", "prestressed beam number of strands", "secondary moment prestress design", "bonded tendon beam", "预应力连续梁 设计", "后张法 有粘结 连续梁", "预应力梁 钢绞线 根数", "次弯矩 预应力 成套", "预应力框架梁", "GB 50010 prestress",),
        related=("mechanical/R-7208", "mechanical/R-7111", "mechanical/R-7101", "mechanical/R-7204", "mechanical/R-2908",),
    ),
    PlannedCalculation(
        id="mechanical/R-8408",
        name="Slender column in a fire, curvature method (EN 1992-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "First order moment that a rectangular concrete column with fire on four sides can still take next to its load, with second order effects from the curvature of the hot section, to EN 1992-1-2, Annex B.3. The temperatures come from the flow of heat in two directions."
        ),
        methods=("EN 1992-1-2:2004, Annex B.3",),
        keywords=("fire", "slender column", "buckling", "second order", "moment-curvature", "nominal curvature", "concrete column", "EN 1992-1-2", "Annex B.3", "Annex C", "抗火", "火灾下细长柱", "二阶弯矩", "弯矩曲率", "柱抗火",),
        related=("mechanical/R-8411", "mechanical/R-8401", "mechanical/R-8407", "mechanical/R-8404", "mechanical/R-8413",),
    ),
    PlannedCalculation(
        id="mechanical/R-8411",
        name="Temperatures inside a concrete section in a fire (EN 1992-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature field of a rectangular concrete slab, wall, beam or column in the standard fire from the flow of heat in two directions, with the concrete properties of EN 1992-1-2: temperatures of bars and points, depth of the 500 °C isotherm, and zone temperatures."
        ),
        methods=("EN 1992-1-2:2004, 3.3; finite volumes in two directions",),
        keywords=("fire", "temperature field", "temperature profile", "500 °C isotherm", "heat conduction", "concrete", "EN 1992-1-2", "Annex A", "ISO 834", "抗火", "截面温度场", "二维导热", "标准火", "等温线", "钢筋温度",),
        related=("mechanical/R-8405", "mechanical/R-8406", "mechanical/R-8407", "mechanical/R-8409", "mechanical/R-8410",),
    ),
    PlannedCalculation(
        id="mechanical/R-8611",
        name="Ways to strengthen one concrete beam or column side by side (GB 50367)",
        tier="cloud",
        availability="hosted",
        summary=(
            "How much of each method one weak beam or column needs: new concrete and bars, glued steel plate or angles, carbon fibre and external tendons, with the added weight and size."
        ),
        methods=("GB 50367-2013",),
        keywords=("compare strengthening methods", "concrete beam retrofit options", "column strengthening options", "steel plate or carbon fibre", "加固方案比选", "梁加固方案比较", "柱加固方案比较", "增大截面 粘钢 碳纤维 对比", "外包型钢 围束 对比",),
        related=("mechanical/R-8501", "mechanical/R-8503", "mechanical/R-8505", "mechanical/R-8601", "mechanical/R-8602", "mechanical/R-8606", "mechanical/R-8608",),
    ),
    PlannedCalculation(
        id="mechanical/R-9108",
        name="Complete design of an open rectangular concrete tank (GB 50069, GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bars of the walls and the base slab of an open rectangular tank when it is full, and when it is empty with soil and ground water outside, with crack widths, shear, floating and soil pressure, to GB 50069 and GB/T 50010."
        ),
        methods=("GB 50069-2002; GB/T 50010-2010",),
        keywords=("rectangular water tank design", "concrete tank wall reinforcement", "pool wall and base slab", "tank floating check", "矩形水池 成套设计", "水池 池壁 配筋", "水池 抗浮", "水池 裂缝", "GB 50069",),
        related=("mechanical/R-9102", "mechanical/R-9103", "mechanical/R-9110", "mechanical/R-9109",),
    ),
    PlannedCalculation(
        id="mechanical/R-9109",
        name="Complete design of an open round concrete tank (GB 50069, GB/T 50010)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ring bars, upright bars and slab bars of an open round tank when it is full, and when it is empty with soil and ground water outside, with crack checks, shear, floating and soil pressure, to GB 50069 and GB/T 50010."
        ),
        methods=("GB 50069-2002; GB/T 50010-2010",),
        keywords=("round water tank design", "circular concrete tank reinforcement", "ring bars of a tank wall", "cylindrical reservoir design", "圆形水池 成套设计", "圆形水池 环向配筋", "水池 抗裂 抗浮", "GB 50069",),
        related=("mechanical/R-9101", "mechanical/R-9103", "mechanical/R-9104", "mechanical/R-9108",),
    ),
    PlannedCalculation(
        id="mechanical/R-9509",
        name="Check list of a tall concrete building: storeys and whole structure (JGJ 3)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks a tall concrete building from its table of storeys: drift, torsion, soft and weak storeys, mass, least earthquake shear, stability, height and slenderness, to JGJ 3 and GB 55002."
        ),
        methods=("JGJ 3-2010, chapters 3 to 5; GB 55002-2021",),
        keywords=("tall building check list", "storey table check", "global indices of a building", "shear weight ratio", "soft storey check", "高层 整体指标", "整体指标 检查表", "剪重比", "层间位移角 刚度比 受剪承载力比", "刚重比 周期比 位移比", "超限 判断", "JGJ 3",),
        related=("mechanical/R-9501", "mechanical/R-9502", "mechanical/R-9503", "mechanical/R-9504", "mechanical/R-9505", "mechanical/R-9506",),
    ),
    PlannedCalculation(
        id="mechanical/R-9604",
        name="Pushover analysis of a concrete frame (EN 1998-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Nonlinear static (pushover) analysis of a plane concrete frame with plastic hinges at the bar ends: capacity curve, target displacement for the elastic spectrum of EN 1998-1 (Annex B), and the drifts, hinges and plastic turns at that displacement."
        ),
        methods=("EN 1998-1:2004, 4.3.3.4.2 and Annex B",),
        keywords=("pushover", "nonlinear static analysis", "plastic hinge", "capacity curve", "capacity spectrum", "target displacement", "N2 method", "concrete frame", "performance based design", "EN 1998-1", "推覆分析", "静力弹塑性分析", "能力谱法", "塑性铰", "目标位移", "性能化设计",),
        related=("mechanical/L-7114", "mechanical/R-9603", "mechanical/R-9605", "mechanical/R-9601", "mechanical/R-1414",),
    ),
    PlannedCalculation(
        id="mechanical/A-6505",
        name="Welded T, Y, X and K joints of aluminium hollow sections",
        tier="cloud",
        availability="hosted",
        summary=(
            "Force that a square or round aluminium tube can bring into the face of a square chord tube, from the rules for steel tubes and the softening beside the weld, as compared with tests of aluminium trusses."
        ),
        methods=("EN 1993-1-8 clause 7.5 with a reduction for the heat-affected zone",),
        keywords=("aluminium hollow section K joint chord face failure", "aluminum square tube truss joint T Y X resistance", "aluminium lattice girder welded brace HAZ", "铝方管 T 形 K 形 焊接节点 承载力", "铝合金 方管桁架 相贯节点", "铝管 节点 弦杆表面 塑性破坏",),
        related=("mechanical/A-6406", "mechanical/A-6407", "mechanical/A-1203",),
    ),
    PlannedCalculation(
        id="mechanical/A-9408",
        name="Solid aluminium facade panel with ribs: stress and deflection (JGJ 133)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending stress and deflection of a solid aluminium sheet panel under wind and earthquake load, with the effect of large deflections, and the check of its ribs, by JGJ 133-2001."
        ),
        methods=("JGJ 133-2001 and DGJ 08-56-2012",),
        keywords=("aluminum sheet cladding panel thickness wind", "solid aluminium cassette panel stiffener rib check", "JGJ 133 metal panel stress large deflection", "铝单板 强度 挠度 计算", "铝单板 加劲肋 中肋", "JGJ 133 金属板 折减系数 弯矩系数",),
        related=("mechanical/A-9411", "mechanical/A-5005", "mechanical/A-9401",),
    ),
    PlannedCalculation(
        id="mechanical/A-9411",
        name="Aluminium composite and honeycomb facade panels: stress and deflection (JGJ 133)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending stress and deflection of aluminium composite panels (4 and 6 mm) and aluminium honeycomb panels (10 to 20 mm) under wind and earthquake load, by JGJ 133-2001."
        ),
        methods=("JGJ 133-2001 and DGJ 08-56-2012",),
        keywords=("ACM aluminum composite panel wind load check", "aluminium honeycomb facade panel stress deflection", "JGJ 133 composite panel strength 70 MPa", "铝塑复合板 强度 挠度", "蜂窝铝板 幕墙 面板 计算", "JGJ 133 铝塑板 蜂窝板 弹性模量",),
        related=("mechanical/A-9408", "mechanical/A-9401", "mechanical/A-9409",),
    ),
    PlannedCalculation(
        id="mechanical/A-9505",
        name="Aluminium modular scaffold: standards and ledger nodes (Layher Allround Aluminium)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks the standard of an aluminium modular scaffold against the maker's working loads, and the wedge node of ledgers and braces against the resistances of the German approval."
        ),
        methods=("Resistances of the Layher Allround aluminium brochure, 12.2019",),
        keywords=("aluminium modular scaffold standard load", "Layher Allround aluminium ledger connection moment", "Z-8.22-64.1 rosette wedge node resistance", "铝合金 盘扣 脚手架 立杆 承载力", "铝脚手架 立杆 横杆 节点", "雷亚 铝合金 脚手架",),
        related=("mechanical/A-9508", "mechanical/A-9506", "mechanical/A-2101",),
    ),
    PlannedCalculation(
        id="mechanical/K-3010",
        name="Crane box girder: distortion between diaphragms",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stresses in a box girder that loses its shape when the crane rail stands over one web: warping stress along the girder, bending in the corners, and shear in the diaphragms."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("box girder distortion stress crane", "distortional warping stress eccentric rail", "beam on elastic foundation analogy box girder", "diaphragm spacing crane box girder", "cross section distortion torsion box", "箱形梁 畸变 应力", "横隔板 间距 畸变", "偏轨箱形梁 翘曲正应力", "弹性地基梁 比拟法 箱梁",),
        related=("mechanical/K-3012", "mechanical/K-3101", "mechanical/K-3102", "mechanical/K-2309", "mechanical/K-2314",),
    ),
    PlannedCalculation(
        id="mechanical/K-4014",
        name="Boom with superlift mast and counterweight",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces in boom, boom ropes, superlift mast and back stay of a lattice boom crane, and the pull of the superlift counterweight that gives the wanted safety against tipping."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("superlift mast crane forces", "superlift counterweight calculation", "derrick mast crawler crane back stay", "heavy lift attachment boom force", "crane suspended counterweight", "超起装置 桅杆 受力", "超起配重 计算", "履带起重机 超起工况", "超起桅杆 变幅拉板 拉力",),
        related=("mechanical/K-4013", "mechanical/K-4005", "mechanical/K-4010", "mechanical/K-7003", "mechanical/K-7008",),
    ),
    PlannedCalculation(
        id="mechanical/K-6006",
        name="Crane turntable: moments and stresses at the slewing ring",
        tier="cloud",
        availability="hosted",
        summary=(
            "Bending, shear and combined stress of the two main beams of a crane turntable in front of and behind the slewing ring, from the forces of boom, luffing gear, winches and counterweight."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("crane turntable frame strength", "slewing platform main beam crane", "superstructure frame of a mobile crane", "turntable bending at the slewing ring", "crane revolving deck stress", "转台 结构 强度", "起重机 转台 主梁", "回转平台 弯矩", "转台 回转支承 处 应力",),
        related=("mechanical/K-6005", "mechanical/K-6002", "mechanical/K-8001", "mechanical/K-4001", "mechanical/K-6012",),
    ),
    PlannedCalculation(
        id="mechanical/K-6101",
        name="Portal of a harbour crane: crossed frames",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and stresses in the two crossed frames that carry the slewing ring of a harbour portal crane, with the loads on the four corners, the pull in the ties and the tilt of the ring for all slewing angles."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("portal crane gantry frame strength", "harbour crane portal legs", "crossed frame portal of a level luffing crane", "portal crane corner load slewing angle", "tilt of the slewing ring portal", "门座起重机 门架 内力", "交叉门架 计算", "门座起重机 支腿 拉杆", "门架 刚度 回转支承 倾斜",),
        related=("mechanical/K-6109", "mechanical/K-6001", "mechanical/K-3411", "mechanical/K-3305", "mechanical/K-3403",),
    ),
    PlannedCalculation(
        id="mechanical/K-6107",
        name="Quay crane portal: sway along the rail",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments and stresses in the portal frame of a ship-to-shore crane along the rail, with the loads on both legs, the sway stiffness and the period of the first sway."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("ship to shore crane portal frame", "quay crane sway stiffness gantry travel", "container crane portal beam moment", "sill beam portal frame crane", "natural period of a quay crane along the rail", "岸桥 门框 内力", "岸边集装箱起重机 大车方向 刚度", "门框 联系横梁 弯矩", "岸桥 自振周期",),
        related=("mechanical/K-6105", "mechanical/K-6109", "mechanical/K-6110", "mechanical/K-3403", "mechanical/K-2505",),
    ),
    PlannedCalculation(
        id="mechanical/K-6113",
        name="Grab unloader or loading bridge: main girder",
        tier="cloud",
        availability="hosted",
        summary=(
            "Moments, stresses, stress ranges, leg loads and sinking of a girder on two legs with overhangs at both ends under a trolley that travels its whole length."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("grab ship unloader girder moment", "loading bridge main girder cantilever", "crane girder with two overhangs moving trolley", "stockyard bridge crane girder", "stress range of a cantilever crane girder", "桥式抓斗卸船机 主梁 内力", "装卸桥 主梁 悬臂 弯矩", "双悬臂 主梁 小车 移动载荷", "卸船机 前伸臂 挠度",),
        related=("mechanical/K-6105", "mechanical/K-3403", "mechanical/K-2214", "mechanical/K-3012", "mechanical/K-2501",),
    ),
    PlannedCalculation(
        id="mechanical/K-8007",
        name="Slewing ring of a crane: raceway pressure of a four-point ball bearing",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest ball load and Hertz pressure in a slewing ring with one row of four-point balls under axial load, tilting moment and radial load, and the tilting moment that the raceway allows."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation); Hertz contact",),
        keywords=("slewing ring raceway contact pressure", "four point contact ball slewing bearing load", "slewing bearing limiting load curve", "static capacity slewing ring crane", "ball load distribution slewing bearing", "回转支承 滚道 接触应力", "四点接触球 回转支承 承载曲线", "回转支承 最大 滚球 载荷", "回转支承 静承载 能力 倾覆力矩",),
        related=("mechanical/K-8001", "mechanical/K-8006", "mechanical/M-1403", "mechanical/M-1404", "mechanical/K-6006",),
    ),
    PlannedCalculation(
        id="mechanical/K-4111",
        name="Telescopic boom buckling with extension cylinder and ropes",
        tier="cloud",
        availability="hosted",
        summary=(
            "Buckling factors of a telescopic boom to the side and in the luffing plane when extension cylinders, extension ropes and the hoist rope take part of the push or add to it."
        ),
        methods=("Statics of rigid bodies and elastic beams (own derivation)",),
        keywords=("telescopic boom extension cylinder buckling", "extension rope effect on boom stability", "telescopic boom buckling factor luffing plane", "hoist rope force stabilizes boom", "stepped column with inner cylinder", "伸缩臂 伸缩油缸 稳定", "伸缩绳 对 伸缩臂 稳定 影响", "伸缩臂 变幅平面 屈曲", "起升绳 稳定作用 吊臂",),
        related=("mechanical/K-4106", "mechanical/K-4110", "mechanical/K-4101", "mechanical/K-4109", "mechanical/K-4004",),
    ),
    PlannedCalculation(
        id="mechanical/K-8212",
        name="Lattice luffing boom: full check report",
        tier="cloud",
        availability="hosted",
        summary=(
            "Chords, diagonals, buckling in both planes, slenderness, luffing ropes, foot pins and head shift of a lattice crane boom in one report, with the governing check."
        ),
        methods=("IS 807:2006; own statics",),
        keywords=("luffing boom calculation report", "complete check of a lattice crane boom", "IS 807 jib structure verification", "crane boom chord lacing pin rope check", "boom type crane structure check summary", "臂架 校核报告", "臂架型起重机 金属结构 成套计算", "桁架臂 弦杆 腹杆 稳定 销轴 校核", "起重臂 计算书",),
        related=("mechanical/K-4013", "mechanical/K-4005", "mechanical/K-5004", "mechanical/K-2406", "mechanical/K-7008", "mechanical/K-8211",),
    ),
    PlannedCalculation(
        id="mechanical/Q-2007",
        name="Best number of equal pumps for a flow",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of equal pumps in parallel that needs the least power for a wanted flow, with all pumps on speed control, one pump on speed control or a throttle valve, and the energy over a load profile against running all pumps."
        ),
        methods=("Affinity laws and parabolic curves (own derivation)",),
        keywords=("optimal number of pumps", "pump staging", "parallel pumps variable speed", "multi pump control", "pump sequencing energy", "when to start the next pump", "least power pump combination", "水泵台数优化", "多台泵并联变频", "最优运行台数", "加减泵", "泵组节能", "变频恒压供水",),
        related=("mechanical/Q-2003", "mechanical/Q-2006", "mechanical/Q-1104", "mechanical/Q-1105", "mechanical/P-341",),
    ),
    PlannedCalculation(
        id="mechanical/Q-2305",
        name="Efficiency of centrifugal pumps after GB/T 13007-2011",
        tier="cloud",
        availability="hosted",
        summary=(
            "Efficiency that GB/T 13007-2011 asks of a single stage, multistage or petrochemical centrifugal pump at its best point and at the lowest point of the allowable range, from flow and specific speed."
        ),
        methods=("GB/T 13007-2011",),
        keywords=("GB/T 13007-2011", "required pump efficiency", "efficiency of centrifugal pumps", "pump efficiency table", "specific speed correction", "离心泵效率", "泵效率标准", "离心泵规定效率", "单级离心水泵效率", "多级离心泵效率", "石油化工离心泵", "比转速修正",),
        related=("mechanical/Q-2304", "mechanical/Q-1005", "mechanical/Q-2306",),
    ),
    PlannedCalculation(
        id="mechanical/Q-6108",
        name="Balancing of duct branches with dampers",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressure that a fan must give for a branched duct system, the loss, loss factor and angle that the damper of an outlet must have for its design flow, and the flows that would arise without any damper."
        ),
        methods=("Pressure balance of parallel branches (own derivation)",),
        keywords=("duct balancing", "branch damper setting", "balancing damper loss coefficient", "unbalanced duct flow", "index run", "air distribution branches", "damper angle", "风管平衡", "支路平衡", "风阀开度", "并联支路阻力平衡", "风量调节阀", "风系统平衡", "水力不平衡",),
        related=("mechanical/Q-6104", "mechanical/Q-6105", "mechanical/Q-6106", "mechanical/P-323",),
    ),
    PlannedCalculation(
        id="mechanical/Q-6301",
        name="Energy efficiency grades of fans in China (GB 19761-2020)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Efficiency that a centrifugal or axial fan must reach for grades 1, 2 and 3 of GB 19761-2020, from its pressure coefficient, specific speed, hub ratio and size, with the grade of a tested fan."
        ),
        methods=("GB 19761-2020",),
        keywords=("GB 19761-2020", "fan efficiency grade", "minimum allowable fan efficiency", "China energy label fan", "pressure coefficient", "specific speed of a fan", "forward curved fan", "通风机能效等级", "通风机能效限定值", "离心通风机效率", "轴流通风机效率", "节能风机", "比转速", "压力系数",),
        related=("mechanical/Q-6303", "mechanical/Q-6001", "mechanical/Q-6004",),
    ),
    PlannedCalculation(
        id="mechanical/Q-6306",
        name="Energy efficiency grades of blowers in China (GB 28381-2026)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Efficiency or specific work that a centrifugal, axial, magnetic or air bearing, Roots or screw blower must reach for grades 1, 2 and 3 of GB 28381-2026, in force from 1 April 2027, with the grade of a tested blower."
        ),
        methods=("GB 28381-2026",),
        keywords=("GB 28381-2026", "blower efficiency grade", "minimum allowable blower efficiency", "Roots blower specific work", "screw blower", "magnetic bearing turbo blower", "air bearing blower", "aeration blower China", "polytropic efficiency", "鼓风机能效等级", "鼓风机能效限定值", "罗茨鼓风机能效", "螺杆鼓风机容积比能", "磁悬浮鼓风机效率", "离心鼓风机多变效率",),
        related=("mechanical/Q-6301", "mechanical/Q-8201", "mechanical/Q-7009",),
    ),
    PlannedCalculation(
        id="mechanical/Q-8013",
        name="Interstage pressures of a piston compressor off its design point",
        tier="cloud",
        availability="hosted",
        summary=(
            "Flow, interstage pressures, temperatures and power that settle in a piston compressor of given cylinders when suction pressure, discharge pressure, speed, cooling or clearance change."
        ),
        methods=("Compression of an ideal gas and crank kinematics (own derivation)",),
        keywords=("interstage pressure", "off design reciprocating compressor", "multistage piston compressor", "changed suction pressure", "rating of compressor cylinders", "stage pressure ratio shift", "往复压缩机变工况", "级间压力", "多级压缩机", "吸气压力变化", "各级压力比", "压缩机复算",),
        related=("mechanical/Q-8002", "mechanical/Q-8006", "mechanical/Q-8009", "mechanical/Q-7009", "mechanical/Q-7010",),
    ),
    PlannedCalculation(
        id="mechanical/Q-8014",
        name="Design of a multistage piston compressor",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of stages, cylinder diameters, interstage pressures, rod loads, power and cooler duty of a multistage double acting piston compressor for a flow, with the state that settles after the diameters are rounded."
        ),
        methods=("Compression of an ideal gas and crank kinematics (own derivation)",),
        keywords=("reciprocating compressor design", "multistage compressor sizing", "number of stages discharge temperature", "cylinder bores of all stages", "rod load check", "intercooler duty", "往复压缩机设计", "多级往复压缩机", "级数选择", "气缸直径", "活塞杆载荷", "级间冷却", "压缩机选型",),
        related=("mechanical/Q-8013", "mechanical/Q-8003", "mechanical/Q-8006", "mechanical/Q-7009", "mechanical/Q-7010",),
    ),
    PlannedCalculation(
        id="mechanical/Q-8201",
        name="Energy efficiency grades of air compressors in China (GB 19153-2019)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Specific power that a packaged rotary or piston air compressor must not exceed for grades 1, 2 and 3 of GB 19153-2019, with the weighted specific power of a variable speed machine, the grade of a tested one and its isentropic efficiency."
        ),
        methods=("GB 19153-2019",),
        keywords=("GB 19153-2019", "air compressor efficiency grade", "specific power", "specific energy requirement", "variable speed screw compressor", "oil free piston compressor", "China energy label compressor", "空气压缩机能效等级", "空压机能效", "机组比功率", "螺杆空压机一级能效", "变频空压机", "能效限定值", "往复活塞空气压缩机",),
        related=("mechanical/Q-8102", "mechanical/Q-8202", "mechanical/Q-8003",),
    ),
    PlannedCalculation(
        id="mechanical/Q-9103",
        name="Energy efficiency grades of electric motors in China (GB 18613-2020)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Efficiency that a three phase, single phase or air conditioner fan motor must reach for grades 1, 2 and 3 of GB 18613-2020 at its rated power, with the input power for each grade and the grade of a tested motor."
        ),
        methods=("GB 18613-2020",),
        keywords=("GB 18613-2020", "motor efficiency grade", "minimum allowable motor efficiency", "three phase induction motor", "single phase motor", "brushless DC fan motor", "China energy label motor", "电动机能效等级", "电机能效", "三相异步电动机效率", "高效电机", "能效限定值", "单相电动机", "一级能效电机",),
        related=("mechanical/Q-9101", "mechanical/Q-9102", "mechanical/Q-9104",),
    ),
    PlannedCalculation(
        id="mechanical/Q-4203",
        name="Deep well jet pump with a pump at the surface: flow that it delivers",
        tier="cloud",
        availability="hosted",
        summary=(
            "Common working point of a jet pump in a well and the centrifugal pump at the surface that drives it, with the drive and return pipes, the water delivered, the power, and the suction limits of the jet and of the pump."
        ),
        methods=("NASA TN D-6453 and network equations (own derivation)",),
        keywords=("deep well jet pump", "convertible jet pump", "two pipe jet pump", "well ejector pump", "recirculating jet pump", "water well pump", "深井喷射泵", "双管喷射泵", "深井射流泵", "喷射泵与离心泵联合工作", "井用喷射泵", "联合工作点",),
        related=("mechanical/Q-4201", "mechanical/Q-4204", "mechanical/Q-3104", "mechanical/P-337",),
    ),
    PlannedCalculation(
        id="mechanical/Q-5209",
        name="Several pump stations on one pipe network: which pumps to run",
        tier="cloud",
        availability="hosted",
        summary=(
            "Flows, heads and power of up to four pump stations that feed one pipe network together, for every combination of running pumps, with the combination that keeps the least pressure everywhere for the least power."
        ),
        methods=("Global gradient method (own derivation)",),
        keywords=("pump station scheduling", "several pump stations", "multi source network", "pump combination", "parallel pump stations", "water supply network pumps", "least power pumping", "多泵站联合运行", "多水源管网", "泵站优化调度", "水泵组合", "开机方案", "管网平差", "供水管网",),
        related=("mechanical/P-323", "mechanical/Q-5205", "mechanical/Q-5202", "mechanical/Q-3104",),
    ),
    PlannedCalculation(
        id="mechanical/Q-7302",
        name="Losses and efficiency of a centrifugal compressor stage",
        tier="cloud",
        availability="hosted",
        summary=(
            "Incidence, blade loading, skin friction, disk friction and recirculation losses of a centrifugal compressor impeller by the NASA model, with the impeller efficiency and pressure ratio, and the efficiency of the stage from the pressure recovery of the diffuser."
        ),
        methods=("NASA TN D-7487",),
        keywords=("centrifugal compressor loss model", "impeller losses", "blade loading loss", "skin friction loss", "recirculation loss", "disk friction loss", "diffusion factor", "predicted compressor efficiency", "off design compressor", "离心压缩机损失模型", "叶轮损失", "叶片载荷损失", "轮盘摩擦损失", "回流损失", "离心压缩机效率预估", "扩散因子",),
        related=("mechanical/Q-7301", "mechanical/Q-7303", "mechanical/Q-3003", "mechanical/Q-3006", "mechanical/Q-7101",),
    ),
    PlannedCalculation(
        id="mechanical/Q-8402",
        name="Multistage steam ejector with intercondensers",
        tier="cloud",
        availability="hosted",
        summary=(
            "Motive steam, cooling water and pressures of a steam ejector set with one to six stages that draws moist air from a vacuum, with condensers between the stages wherever they can condense steam."
        ),
        methods=("Ejector balances (own derivation)",),
        keywords=("multistage steam ejector", "steam jet vacuum system", "intercondenser", "barometric condenser", "motive steam consumption", "vacuum steam ejector", "aftercondenser", "多级蒸汽喷射泵", "蒸汽喷射真空系统", "中间冷凝器", "蒸汽耗量", "喷射泵级数", "冷却水量",),
        related=("mechanical/Q-8401", "mechanical/D-2304", "mechanical/Q-9205", "mechanical/Q-8301",),
    ),
    PlannedCalculation(
        id="mechanical/Q-7306",
        name="First layout of a multistage axial compressor",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number of stages, annulus, blade heights and stage pressure ratios of a multistage axial compressor from flow, pressure ratio and speed, with the diffusion factors of all rotors and stators kept below a limit."
        ),
        methods=("NASA SP-36 and balances along the mean radius (own derivation)",),
        keywords=("axial compressor design", "number of stages", "multistage compressor", "annulus", "hub to tip ratio", "diffusion factor", "stage loading", "blade height", "mean line design", "轴流压气机设计", "多级轴流压缩机", "级数", "流道", "轮毂比", "扩散因子", "叶片高度",),
        related=("mechanical/Q-7304", "mechanical/Q-7307", "mechanical/Q-7009", "mechanical/Q-7308",),
    ),
    PlannedCalculation(
        id="mechanical/Q-7308",
        name="Working point of a compressor driven by its turbine",
        tier="cloud",
        availability="hosted",
        summary=(
            "Common working point of a compressor and the turbine on the same shaft from one speed line of each map, by the balance of flow, power and speed, with the pressure behind the turbine or the surplus power and the distance to surge."
        ),
        methods=("NASA SP-36, chapter XVII",),
        keywords=("compressor turbine matching", "gas generator", "turbocharger matching", "gas turbine off design", "component map", "corrected flow", "surge margin", "swallowing capacity", "压气机透平匹配", "燃气发生器", "涡轮增压器匹配", "特性曲线匹配", "折合流量", "喘振裕度",),
        related=("mechanical/Q-7304", "mechanical/Q-7002", "mechanical/Q-7202", "mechanical/Q-9003",),
    ),
    PlannedCalculation(
        id="mechanical/Q-9003",
        name="Losses and efficiency of a radial inflow turbine",
        tier="cloud",
        availability="hosted",
        summary=(
            "Size, velocities and efficiency of a radial inflow turbine for a given power, flow and speed by the NASA design program, with the losses of nozzle vanes, rotor, disk friction, tip clearance and leaving velocity."
        ),
        methods=("NASA TN D-8164",),
        keywords=("radial inflow turbine losses", "turboexpander efficiency", "radial turbine design", "tip clearance loss", "disk friction", "windage", "exit kinetic energy", "nozzle loss", "向心透平损失", "透平膨胀机效率", "径流式涡轮", "轮盘摩擦", "间隙损失", "余速损失",),
        related=("mechanical/Q-9001", "mechanical/Q-9002", "mechanical/Q-7302",),
    ),
    PlannedCalculation(
        id="mechanical/H-1206",
        name="Thermal bridge: steady heat flow through a section of rectangles",
        tier="cloud",
        availability="hosted",
        summary=(
            "Two-dimensional steady heat conduction in a section made of rectangles of different materials with several surfaces at given temperatures and surface coefficients: heat flow per length, thermal coupling, linear thermal transmittance and the coldest inner surface."
        ),
        methods=("Finite volume method (own derivation)",),
        keywords=("two-dimensional heat conduction", "thermal bridge", "linear thermal transmittance psi", "thermal coupling coefficient", "2D steady conduction finite volume", "multi material section heat flow", "temperature factor surface condensation", "二维稳态导热", "热桥计算", "线传热系数", "多材料截面导热", "节点结露温度", "温度场计算",),
        related=("mechanical/H-1001", "mechanical/H-1005", "mechanical/H-1202", "mechanical/H-7002",),
    ),
    PlannedCalculation(
        id="mechanical/H-2012",
        name="Unsteady heat conduction through layers with variable conductivity",
        tier="cloud",
        availability="hosted",
        summary=(
            "Heating or cooling with time of a wall, pipe or sphere of several layers whose conductivities may depend on the temperature, with a different fluid or fixed temperature on each side: face and interface temperatures, heat flows and heat stored, and the time to reach a temperature at a depth."
        ),
        methods=("Finite volume method (own derivation)",),
        keywords=("transient heat conduction multilayer wall", "unsteady conduction layered pipe", "variable thermal conductivity transient", "composite wall heating time", "implicit finite volume conduction", "insulation warm up time", "多层壁非稳态导热", "变导热系数瞬态导热", "复合壁升温时间", "圆筒壁瞬态传热", "隐式差分导热", "保温层冷却时间",),
        related=("mechanical/H-2004", "mechanical/H-2005", "mechanical/H-2006", "mechanical/H-2008", "mechanical/H-8008",),
    ),
    PlannedCalculation(
        id="mechanical/H-4107",
        name="View factor between two flat polygons in any position",
        tier="cloud",
        availability="hosted",
        summary=(
            "View factor of radiation between two flat surfaces with any number of corners at any place and angle in space, by the integral around both rims; parts that lie behind the other surface are cut off."
        ),
        methods=("Contour integral, NASA SP-164 volume II",),
        keywords=("view factor polygons", "configuration factor arbitrary surfaces", "shape factor inclined plates", "contour integral view factor", "radiation exchange two plates any angle", "angle factor", "任意多边形角系数", "角系数计算", "倾斜平面辐射角系数", "围线积分法", "两平面辐射换热角系数", "视角系数",),
        related=("mechanical/H-4101", "mechanical/H-4103", "mechanical/H-4105", "mechanical/H-4106", "mechanical/H-4108", "mechanical/H-4004",),
    ),
    PlannedCalculation(
        id="mechanical/H-4108",
        name="View factor between two surfaces with screens in between",
        tier="cloud",
        availability="hosted",
        summary=(
            "View factor of radiation between two flat surfaces when up to four flat screens, pipes drawn as strips or other bodies stand partly in the way, with the share of the free view factor that they take."
        ),
        methods=("Area integration with blocked rays (own derivation)",),
        keywords=("view factor with obstruction", "blocked view factor", "shadowing radiation exchange", "partially obstructed configuration factor", "radiation screen between plates", "blocking surface view factor", "遮挡角系数", "有遮挡的辐射换热", "遮蔽角系数", "障碍物辐射角系数", "部分遮挡角系数",),
        related=("mechanical/H-4107", "mechanical/H-4003", "mechanical/H-4004", "mechanical/H-4101",),
    ),
    PlannedCalculation(
        id="mechanical/H-4204",
        name="Fired chamber as one well stirred gas: heat to the load and gas temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "Heat that a fired chamber gives to tubes or a load when the gas is well mixed: the gas temperature at which the heat of the fuel equals the heat to the load, through the walls and in the flue gas, with reradiation of the refractory."
        ),
        methods=("Well stirred zone with a radiation network (own derivation)",),
        keywords=("well stirred furnace model", "one zone furnace radiation", "furnace heat balance gas temperature", "firebox radiant heat absorption", "bridgewall temperature", "refractory reradiation furnace", "全混炉膛模型", "零维炉膛传热", "炉膛出口温度", "炉膛辐射换热", "加热炉热平衡", "耐火墙重辐射",),
        related=("mechanical/H-4201", "mechanical/H-4202", "mechanical/H-4203", "mechanical/H-8101", "mechanical/H-8103",),
    ),
    PlannedCalculation(
        id="mechanical/H-7004",
        name="Thermal resistance of a closed air layer (GB 50176)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Thermal resistance of a closed air layer in a wall, roof or floor from table B.3 of GB 50176-2016, for its thickness, position, direction of the heat flow, temperatures and the emissivities of its two faces, with straight steps between the values of the table."
        ),
        methods=("GB 50176-2016, table B.3",),
        keywords=("air layer thermal resistance", "air gap R value", "cavity wall resistance GB 50176", "reflective air space", "aluminium foil air gap", "enclosed air space", "封闭空气间层热阻", "空气层热阻", "空气间层", "铝箔空气层", "热反射膜空气层", "GB 50176 表B.3",),
        related=("mechanical/H-7001", "mechanical/H-7002", "mechanical/H-7008", "mechanical/H-7103",),
    ),
    PlannedCalculation(
        id="mechanical/H-7008",
        name="Thermal properties of building materials (GB 50176)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Density, thermal conductivity, heat storage coefficient, specific heat and vapour permeability of 121 building materials from table B.1 of GB 50176-2016, with the correction of insulation of table B.2 and the resistance and thermal inertia of a layer."
        ),
        methods=("GB 50176-2016, tables B.1 and B.2",),
        keywords=("building material thermal conductivity table", "GB 50176 material properties", "heat storage coefficient table", "insulation correction factor", "design thermal conductivity China", "建筑材料热物理性能", "导热系数表", "蓄热系数表", "修正系数", "计算导热系数", "蒸汽渗透系数", "GB 50176 表B.1",),
        related=("mechanical/H-7001", "mechanical/H-7005", "mechanical/H-7302", "mechanical/H-7103",),
    ),
    PlannedCalculation(
        id="mechanical/H-7103",
        name="Summer heat insulation: highest inner surface temperature of a wall or roof (GB 50176)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Highest inner surface temperature of an outer wall or roof on the hottest day, from the hourly outdoor temperature and solar radiation with one-dimensional unsteady conduction, and its check against the limits of GB 50176-2016 and GB 55016-2021 for rooms with natural ventilation or air conditioning."
        ),
        methods=("GB 50176-2016, clauses 6.1.1, 6.2.1 and C.3",),
        keywords=("summer thermal design wall", "inner surface temperature limit GB 50176", "heat insulation of roof", "periodic heat transfer wall", "sol-air temperature inner surface", "隔热设计", "内表面最高温度", "外墙隔热验算", "屋面隔热验算", "夏季隔热", "周期传热", "非稳态传热计算",),
        related=("mechanical/H-7004", "mechanical/H-7005", "mechanical/H-7006", "mechanical/H-7007", "mechanical/H-7008", "mechanical/H-7104",),
    ),
    PlannedCalculation(
        id="mechanical/H-7104",
        name="Planted roof: thermal resistance and inertia (GB 50176)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Thermal resistance, thermal inertia index and transmittance of a green roof with its plants, soil and drainage layer in summer or winter to clause 6.2.5 of GB 50176-2016, and the gain over the bare roof."
        ),
        methods=("GB 50176-2016, clause 6.2.5 and tables B.7",),
        keywords=("green roof thermal resistance", "planted roof GB 50176", "vegetated roof insulation", "roof garden U value", "soil layer thermal resistance", "种植屋面热阻", "绿化屋面", "种植屋面热惰性指标", "屋顶绿化隔热", "植被层附加热阻", "覆土屋面传热系数",),
        related=("mechanical/H-7001", "mechanical/H-7005", "mechanical/H-7008", "mechanical/H-7103",),
    ),
    PlannedCalculation(
        id="mechanical/H-8008",
        name="Lining of an intermittent furnace: heating, cooling and heat stored per cycle",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperatures in the layers of a furnace lining over repeated firing cycles, the heat that the hot face takes up and gives back in each cycle, the loss of the shell and its highest temperature."
        ),
        methods=("Finite volume method (own derivation)",),
        keywords=("intermittent furnace lining", "batch furnace heat storage transient", "refractory heating up curve", "kiln cycle heat loss", "furnace wall unsteady conduction", "shell temperature cyclic firing", "间歇炉炉衬升温", "炉墙非稳态传热", "炉衬蓄热周期", "窑炉升温曲线", "炉壳最高温度", "间歇窑热损失",),
        related=("mechanical/H-8001", "mechanical/H-8007", "mechanical/H-2012", "mechanical/H-8104",),
    ),
    PlannedCalculation(
        id="mechanical/H-9002",
        name="Foam with multilayer insulation of variable density in vacuum",
        tier="cloud",
        availability="hosted",
        summary=(
            "Heat flux through foam covered by blankets of shields with a different layer density in each blanket, the insulation of liquid hydrogen tanks, with one balance for every shield and with the Lockheed equation for each blanket, and the temperatures between the blankets."
        ),
        methods=("NASA/TM-2004-213175",),
        keywords=("variable density MLI", "layer by layer MLI model", "foam and multilayer insulation", "liquid hydrogen tank insulation", "McIntosh MLI equation", "modified Lockheed equation segments", "变密度多层绝热", "泡沫加多层绝热", "液氢贮箱绝热", "逐层模型", "多层绝热漏热计算", "复合绝热",),
        related=("mechanical/H-9001", "mechanical/H-9003", "mechanical/H-9006", "mechanical/H-9007",),
    ),
    PlannedCalculation(
        id="mechanical/H-9205",
        name="Heat pipe with control gas: vapour temperature against heat load",
        tier="cloud",
        availability="hosted",
        summary=(
            "Variable conductance heat pipe with a plug of inert gas and a reservoir: the amount of gas for a full load, and the vapour temperature and the open length of the condenser at another load or sink temperature, by the flat front theory."
        ),
        methods=("Flat front theory (Marcus and Fleischman)",),
        keywords=("variable conductance heat pipe", "gas loaded heat pipe", "gas controlled heat pipe reservoir", "heat pipe temperature control", "flat front theory", "non-condensable gas heat pipe", "可变导热管", "充气热管", "气体储室热管", "热管控温", "平面界面模型", "不凝气体热管",),
        related=("mechanical/H-9201", "mechanical/H-9202", "mechanical/H-9203", "mechanical/H-9204",),
    ),
    PlannedCalculation(
        id="mechanical/Q-7005",
        name="Polytropic work of a real gas from the end points and a middle point",
        tier="cloud",
        availability="hosted",
        summary=(
            "Polytropic work and efficiency of a compressor test with a real gas by the methods of Schultz, Sandberg and Colby, Mallen and Saville, and Huntington with three points, from gas properties of a reference equation of state, and how far the methods differ."
        ),
        methods=("Schultz, Sandberg-Colby, Mallen-Saville and Huntington as restated by Evans and Huble",),
        keywords=("Huntington three point method", "Mallen Saville", "Sandberg Colby", "Schultz", "polytropic head", "compressor performance test", "real gas", "PTC 10", "多变压头", "三点法", "真实气体", "压缩机性能试验", "多变效率", "端点法",),
        related=("mechanical/Q-7004", "mechanical/Q-7006", "mechanical/Q-7104",),
    ),
    PlannedCalculation(
        id="mechanical/Q-7006",
        name="Compression of a real gas in small steps",
        tier="cloud",
        availability="hosted",
        summary=(
            "Discharge temperature or polytropic efficiency, polytropic work and power of an uncooled compressor for a real gas or mixture, stepped along the path with constant efficiency and the equation of state of Peng-Robinson or Soave-Redlich-Kwong."
        ),
        methods=("Small stage method with Peng-Robinson or Soave-Redlich-Kwong",),
        keywords=("small stage method", "Peng-Robinson", "Soave Redlich Kwong", "real gas compression", "equation of state", "numerical integration", "CO2 compressor", "discharge temperature", "真实气体压缩", "状态方程", "逐步积分", "小级法", "排气温度", "二氧化碳压缩",),
        related=("mechanical/Q-7005", "mechanical/Q-7004", "mechanical/Q-7009",),
    ),
    PlannedCalculation(
        id="mechanical/Q-7207",
        name="Recycle valve time and pipe volume that keep a compressor out of surge at a trip",
        tier="cloud",
        availability="hosted",
        summary=(
            "Longest time a centrifugal compressor stays out of surge after its driver trips, by the impedance method, with the valve delay, the pipe length and the gas volume between recycle valve and compressor that this time allows."
        ),
        methods=("Impedance method of Botros, Hill and Grose",),
        keywords=("impedance method", "emergency shutdown", "recycle valve pre-stroke delay", "anti-surge valve", "hot recycle", "fast stop", "surge control design", "compressor trip", "防喘振阀", "紧急停车", "热旁通", "阀门延迟", "循环管路容积", "喘振控制",),
        related=("mechanical/Q-7203", "mechanical/Q-7202", "mechanical/Q-7201",),
    ),
    PlannedCalculation(
        id="mechanical/H-6202",
        name="Length of a field of vertical borehole heat exchangers",
        tier="cloud",
        availability="hosted",
        summary=(
            "Depth and total length of a rectangular field of boreholes for a ground source heat pump, so that the fluid stays within its limit at the end of the last year: three steps of load (year, month, peak), interaction of the boreholes, ends of the boreholes."
        ),
        methods=("Finite line sources in a field with steps of load (own derivation)",),
        keywords=("borehole heat exchanger length", "ground source heat pump sizing", "borehole field sizing", "vertical ground loop length", "finite line source", "geothermal borehole depth", "thermal interference of boreholes", "g-function rectangular field", "地埋管长度", "地源热泵钻孔长度", "垂直地埋管换热器设计", "钻孔间距热干扰", "有限长线热源",),
        related=("mechanical/H-6203",),
    ),
    PlannedCalculation(
        id="mechanical/H-4009",
        name="Solar absorptance of outer surfaces of buildings (GB 50176)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Solar absorptance of 27 finishes of walls and roofs from table B.5 of GB 50176-2016, and with the irradiance the heat absorbed and the rise of the sol-air temperature above the air."
        ),
        methods=("GB 50176-2016, table B.5 and clause 3.4.11",),
        keywords=("solar absorptance table", "solar absorptance of building materials", "absorptance of roof finish", "absorptivity of wall paint", "GB 50176 table B.5", "solar reflectance opaque surface", "太阳辐射吸收系数表", "太阳辐射吸收系数", "常用围护结构表面吸收系数", "外墙涂料吸收系数", "屋面太阳吸收率",),
        related=("mechanical/H-7006", "mechanical/H-7005", "mechanical/H-7103",),
    ),
    PlannedCalculation(
        id="mechanical/Y-1203",
        name="Specific cutting force of material groups (Iscar table)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Specific cutting force kc1 and exponent mc of 31 material groups of steel, stainless steel, cast iron, superalloy, titanium and hardened metal, with the cutting force and power that follow for a chip."
        ),
        methods=("Iscar catalogue, material groups with kc1 and mc",),
        keywords=("kc1.1 table", "specific cutting force table", "material group", "VDI 3323", "mc exponent", "cutting force by material", "单位切削力表", "材料组", "比切削力", "切削力系数表", "切削功率",),
        related=("mechanical/Y-1201", "mechanical/Y-1204", "mechanical/Y-1205", "mechanical/Y-1406",),
    ),
    PlannedCalculation(
        id="mechanical/Y-1406",
        name="Best cutting speed and feed in turning under limits",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cutting speed and feed with the lowest cost or the shortest time per part in turning, within the limits of power, cutting force, roughness, spindle speed, feed and tool life; names the limit that decides."
        ),
        methods=("Taylor tool life and specific cutting force under limits (own derivation)",),
        keywords=("optimum cutting parameters", "machining economics", "cost per part", "power limit", "roughness limit", "extended Taylor", "切削参数优化", "最低成本", "最高生产率", "功率约束", "粗糙度约束",),
        related=("mechanical/Y-1401", "mechanical/Y-1403", "mechanical/Y-1404", "mechanical/Y-2001",),
    ),
    PlannedCalculation(
        id="mechanical/Y-1407",
        name="Best split of turning stock into passes",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number and depth of the roughing passes in turning, with one finishing pass, that give the shortest time or the lowest cost per part within the limits of power, force, cutting speed and depth."
        ),
        methods=("Dynamic programming over turning passes (own derivation)",),
        keywords=("multi-pass turning", "depth of cut allocation", "roughing passes", "finishing pass", "machining economics", "dynamic programming", "多道次车削", "余量分配", "粗加工次数", "精车余量", "背吃刀量优化",),
        related=("mechanical/Y-1406", "mechanical/Y-1401", "mechanical/Y-1403", "mechanical/Y-2006",),
    ),
    PlannedCalculation(
        id="mechanical/Y-2105",
        name="Milling force over one turn of the cutter",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces in feed and cross direction, torque and power of an end mill while its teeth turn through the cut, with helix angle and edge forces; gives the peaks, the means and the values at a chosen angle."
        ),
        methods=("Mechanistic force model of a helical end mill (own derivation)",),
        keywords=("milling force", "instantaneous force", "end mill", "helix angle", "peak force", "torque ripple", "mechanistic model", "铣削力", "瞬时切削力", "螺旋角", "切削力波动", "峰值力",),
        related=("mechanical/Y-1201", "mechanical/Y-2103", "mechanical/Y-2108", "mechanical/Y-4003",),
    ),
    PlannedCalculation(
        id="mechanical/Y-4003",
        name="Stability lobes of milling: depth of cut without chatter",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest axial depth of an end mill or face mill without regenerative chatter at a spindle speed, the depth that is stable at every speed, and the speed within a range that allows the deepest cut."
        ),
        methods=("Averaged directional factors, zero order solution (own derivation)",),
        keywords=("chatter", "stability lobe", "milling stability", "regenerative chatter", "spindle speed", "zero order", "颤振", "稳定叶瓣图", "铣削稳定性", "临界切深", "主轴转速",),
        related=("mechanical/Y-4004", "mechanical/Y-4005", "mechanical/Y-2105", "mechanical/Y-4001",),
    ),
    PlannedCalculation(
        id="mechanical/Y-4006",
        name="Error of a milled wall from the vibration of the cutter",
        tier="cloud",
        availability="hosted",
        summary=(
            "Material left on, or cut too deep from, a wall milled with an end mill that vibrates with the teeth: error over the height of the wall at a spindle speed, and the speed in a range with the smallest error."
        ),
        methods=("Forced vibration of the cutter as a Fourier series (own derivation)",),
        keywords=("surface location error", "milling accuracy", "overcut", "undercut", "forced vibration", "tool deflection", "表面定位误差", "铣削加工误差", "过切", "欠切", "受迫振动", "让刀",),
        related=("mechanical/Y-2105", "mechanical/Y-4003", "mechanical/Y-4001", "mechanical/Y-4002",),
    ),
    PlannedCalculation(
        id="mechanical/Y-5010",
        name="Nesting of a blank with any outline on the strip",
        tier="cloud",
        availability="hosted",
        summary=(
            "Angle, pitch and strip width that waste the least sheet when a blank with any outline is punched in one row, all the same way round or in turns head to tail, with a bridge between the blanks."
        ),
        methods=("Closest pitch of two polygons on a strip (own derivation)",),
        keywords=("nesting", "strip layout", "blank layout", "material utilisation", "pitch", "bridge", "head to tail", "排样", "异形件排样", "材料利用率", "搭边", "对排", "冲裁步距",),
        related=("mechanical/Y-5008", "mechanical/Y-5009", "mechanical/Y-5007", "mechanical/Y-5001",),
    ),
    PlannedCalculation(
        id="mechanical/Y-5109",
        name="Springback of hardening sheet, with tension",
        tier="cloud",
        availability="hosted",
        summary=(
            "Springback of a wide bend in sheet that hardens by a power law, with or without a pull along the sheet; gives the bending moment, the final radius and angle, or the tool radius for a wanted radius."
        ),
        methods=("Bending of a hardening sheet with tension (own derivation)",),
        keywords=("springback", "strain hardening", "stretch bending", "power law", "overbend", "bending moment", "回弹", "硬化指数", "拉弯", "幂硬化", "弯矩",),
        related=("mechanical/Y-5108", "mechanical/Y-5210", "mechanical/Y-5101", "mechanical/Y-5304",),
    ),
    PlannedCalculation(
        id="mechanical/Y-5211",
        name="Deep drawing of a cup from blank to last draw",
        tier="cloud",
        availability="hosted",
        summary=(
            "Whole plan for a round cup: blank, number of draws, diameter, depth, force and tearing load of each draw with strain hardening, with or without annealing between the draws, and the drawing work."
        ),
        methods=("Equal surface, ideal drawing work and plane strain necking (own derivation)",),
        keywords=("deep drawing process", "multi-stage drawing", "redrawing", "drawing force", "strain hardening", "annealing", "多道次拉深", "拉深工艺计算", "再拉深", "拉深力", "中间退火", "毛坯尺寸",),
        related=("mechanical/Y-5201", "mechanical/Y-5206", "mechanical/Y-5203", "mechanical/Y-5204", "mechanical/Y-5207",),
    ),
    PlannedCalculation(
        id="mechanical/Y-6006",
        name="Closed-die forging load from the flash",
        tier="cloud",
        availability="hosted",
        summary=(
            "Load at the end of closed-die forging from the stress that the thin flash builds up at the edge of the cavity, for round and for long parts, by the simple rule of constant pressure and by the slab method."
        ),
        methods=("Slab method for the flash; report AD0752588",),
        keywords=("closed-die forging", "impression die", "flash land", "flash stress", "forging load", "slab method", "模锻力", "飞边槽", "飞边应力", "飞边桥部", "闭式模锻", "开式模锻",),
        related=("mechanical/Y-6005", "mechanical/Y-6003", "mechanical/Y-6011", "mechanical/Y-6008",),
    ),
    PlannedCalculation(
        id="mechanical/Y-6104",
        name="Cold rolling force with strip tension and roll flattening",
        tier="cloud",
        availability="hosted",
        summary=(
            "Roll force, torque, neutral point and forward slip of a cold rolling pass from the friction hill, with hardening of the strip, tension on both sides and flattening of the rolls (Bland and Ford, Hitchcock)."
        ),
        methods=("Slab equation with friction hill, strip tension and flattened roll (own derivation)",),
        keywords=("cold rolling", "roll force", "Bland Ford", "strip tension", "roll flattening", "Hitchcock", "forward slip", "neutral point", "冷轧", "轧制力", "前张力", "后张力", "轧辊压扁", "前滑", "中性角",),
        related=("mechanical/Y-6102", "mechanical/Y-6103", "mechanical/Y-6101", "mechanical/Y-6108",),
    ),
    PlannedCalculation(
        id="mechanical/Y-6107",
        name="Hot rolling pass schedule with loss of temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "Splits the reduction of a hot rolled plate over the passes so that force, torque or reduction is equal in all of them, and follows the temperature through radiation, contact with the rolls and the heat of deformation."
        ),
        methods=("Slab method with sticking friction and heat balance (own derivation)",),
        keywords=("pass schedule", "hot rolling", "reduction per pass", "temperature drop", "radiation loss", "rolling force", "压下规程", "道次压下分配", "热轧温降", "轧制力", "辐射温降", "等负荷分配",),
        related=("mechanical/Y-6101", "mechanical/Y-6102", "mechanical/Y-6103", "mechanical/Y-6011",),
    ),
    PlannedCalculation(
        id="mechanical/Y-9204",
        name="Line of two machines with a buffer: output and buffer size",
        tier="cloud",
        availability="hosted",
        summary=(
            "Efficiency and output of two machines that break down at random with a buffer of limited size between them, the mean stock, the time blocked or starved, and the buffer that a wanted output needs."
        ),
        methods=("Markov chain of two unreliable machines with a buffer (own derivation)",),
        keywords=("buffer size", "transfer line", "two machine line", "decoupling", "blocking", "starvation", "availability", "缓冲容量", "缓冲区", "产线平衡", "故障", "在制品", "节拍",),
        related=("mechanical/Y-9201", "mechanical/Y-9202", "mechanical/Y-9203", "mechanical/Y-9004",),
    ),
    PlannedCalculation(
        id="mechanical/Z-1002",
        name="Bulk material data: density, angle of repose and greatest belt inclination",
        tier="cloud",
        availability="hosted",
        summary=(
            "Loose bulk density, angle of repose, recommended greatest belt inclination and handling class of about 460 bulk materials after IS 8730:2023, with the volume flow for a given mass flow and a check of the conveyor slope."
        ),
        methods=("IS 8730:2023, tables 1 to 3",),
        keywords=("bulk material properties", "bulk density table", "angle of repose", "maximum belt inclination", "material code", "flowability", "abrasiveness", "IS 8730", "散料特性", "松散密度", "堆积密度", "堆积角", "安息角", "最大倾角", "物料特性表", "煤 密度", "矿石 密度",),
        related=("mechanical/Z-1101", "mechanical/Z-2001", "mechanical/Z-2006", "mechanical/L-1103",),
    ),
    PlannedCalculation(
        id="mechanical/Z-2402",
        name="Belt conveyor with several slopes, loading and unloading points: tensions and power",
        tier="cloud",
        availability="hosted",
        summary=(
            "Belt tension at every point of a conveyor with several slopes, feeds and discharges, for the belt as fed, empty, and loaded only where the material hinders or only where it drives, with the take-up tension that prevents slip and sag in all four cases and the greatest pulley power."
        ),
        methods=("Balance of each section of the belt in four load cases",),
        keywords=("undulating belt conveyor", "multi-slope conveyor", "point by point tension", "downhill conveyor", "regenerative conveyor", "several loading points", "extendable conveyor", "多坡段", "逐点张力", "起伏线路", "下运输送机", "多点加料", "多点卸料", "可伸缩输送机", "带式输送机整机计算",),
        related=("mechanical/Z-2101", "mechanical/Z-3001", "mechanical/Z-2104", "mechanical/Z-2106", "mechanical/Z-3301", "mechanical/Z-3303", "mechanical/Z-3204",),
    ),
    PlannedCalculation(
        id="mechanical/Z-3204",
        name="Starting and stopping of a long belt conveyor with an elastic belt",
        tier="cloud",
        availability="hosted",
        summary=(
            "Tension waves in the belt of a long conveyor during a controlled start, a controlled stop or a coasting stop with or without brake, from the waves that run along the carrying and return side: highest and lowest tension with place and time, peak drive force, movement of the take-up and the time until the belt rests."
        ),
        methods=("Method of characteristics for the elastic belt",),
        keywords=("belt conveyor dynamics", "dynamic simulation", "elastic belt", "belt start-up", "emergency stop", "coasting stop", "take-up travel", "low tension", "输送带动力学", "动态分析", "动张力", "起动", "紧急停机", "自由停车", "低张力", "拉紧行程", "多质量弹簧模型",),
        related=("mechanical/Z-3102", "mechanical/Z-3104", "mechanical/Z-3106", "mechanical/Z-3111", "mechanical/Z-3201", "mechanical/Z-2402",),
    ),
    PlannedCalculation(
        id="mechanical/Z-4012",
        name="Idler set for a belt width: roller length, mounting and spindle ends",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions of a carrying or return idler set after IS 8598:2019: roller length, mounting distances, bolt and slot, clearance under the roller, spindle end, tilt, gap and permissible run-out, with the edge distance of the belt and the speed of the roller."
        ),
        methods=("IS 8598:2019, tables 1 to 9",),
        keywords=("idler dimensions", "roller length", "idler frame", "spindle end", "mounting dimensions", "run-out", "IS 8598", "roller diameter", "return idler", "托辊尺寸", "托辊长度", "轴端尺寸", "安装尺寸", "托辊径向跳动", "托辊架", "托辊选型",),
        related=("mechanical/Z-4001", "mechanical/Z-4008", "mechanical/Z-2007",),
    ),
    PlannedCalculation(
        id="mechanical/Z-6310",
        name="Twin-strand scraper chain: pretension and uneven load on the strands",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pretension that keeps a twin-strand scraper chain with fixed shafts taut under load, chain forces at both sprockets with a head and a tail drive, and the share of the load that the shorter strand carries when the strands differ in length."
        ),
        methods=("Elastic balance of the chain loop between fixed shafts",),
        keywords=("armoured face conveyor", "AFC", "twin inboard chain", "double strand chain", "chain pretension", "slack chain", "uneven chain load", "scraper conveyor", "刮板输送机", "双链", "预紧力", "不均载", "链条松弛", "负荷分配", "中双链", "边双链",),
        related=("mechanical/Z-6301", "mechanical/Z-6304", "mechanical/Z-6303",),
    ),
    PlannedCalculation(
        id="mechanical/Z-8106",
        name="Dilute pneumatic conveying line, section by section, under pressure or vacuum",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressure along a dilute phase conveying line with bends, risers and larger pipes towards the end, with the expansion of the air in every step, for a line that blows into a silo or one that sucks from the open air: pressure at the blower or vacuum pump, air speeds, and flow and power for its selection."
        ),
        methods=("Pressure gradient of dilute phase conveying integrated along the pipe",),
        keywords=("dilute phase conveying", "pressure conveying", "vacuum conveying", "pressure drop along line", "blower selection", "vacuum pump selection", "stepped pipeline", "气力输送", "稀相", "正压输送", "负压输送", "吸送", "逐段压降", "罗茨风机选型", "真空泵选型", "变径管",),
        related=("mechanical/Z-8001", "mechanical/Z-8004", "mechanical/Z-8102", "mechanical/Z-8108", "mechanical/Z-7105", "mechanical/Z-8303",),
    ),
    PlannedCalculation(
        id="mechanical/Z-9011",
        name="Stackers and reclaimers: load combinations and allowable stresses",
        tier="cloud",
        availability="hosted",
        summary=(
            "Governing load case at one point of the steel structure of a stacker, reclaimer or ship loader: the stresses of the single loads are combined for load cases I, II and III 1 to III 9 of ISO 5049-1 in the most unfavourable way and compared with the allowable stresses."
        ),
        methods=("ISO 5049-1:1994, table 4 and clause 5.3",),
        keywords=("ISO 5049-1", "IS 13148", "load combination", "load case", "stacker", "reclaimer", "ship loader", "bucket wheel", "allowable stress", "equivalent stress", "载荷组合", "许用应力", "堆取料机钢结构", "装船机", "斗轮机", "工况组合", "折算应力",),
        related=("mechanical/Z-9012", "mechanical/Z-9007",),
    ),
    PlannedCalculation(
        id="mechanical/U-1206",
        name="Chemical equilibrium of a gas mixture with many reactions (Gibbs energy)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Composition of an ideal gas mixture at equilibrium for all reactions between its gases at once, by the smallest Gibbs energy, at a given temperature or adiabatic, with the heat and the carbon activity."
        ),
        methods=("Smallest Gibbs energy, gas data of NASA/TP-2002-211556",),
        keywords=("simultaneous equilibrium", "Gibbs energy minimization", "multiple reaction equilibrium", "equilibrium composition gas", "adiabatic flame temperature with dissociation", "syngas composition", "Gibbs reactor", "多反应平衡", "吉布斯自由能最小化", "平衡组成", "同时平衡", "合成气平衡组成", "绝热平衡温度", "equilibrium of several gas reactions at once", "几个反应同时平衡 气体组成",),
        related=("mechanical/U-1203", "mechanical/U-1201", "mechanical/U-1105", "mechanical/U-1212",),
    ),
    PlannedCalculation(
        id="mechanical/U-1208",
        name="Steam reforming of methane: equilibrium composition, methane slip and heat",
        tier="cloud",
        availability="hosted",
        summary=(
            "Gas behind a steam reformer from the steam to carbon ratio, temperature and pressure with reforming and shift at equilibrium or with an approach to it: methane slip, hydrogen yield, carbon activity and heat."
        ),
        methods=("Equilibrium of reforming and shift, gas data of NASA/TP-2002-211556",),
        keywords=("steam methane reforming", "reformer equilibrium", "methane slip", "steam to carbon ratio", "approach to equilibrium", "hydrogen production", "synthesis gas", "甲烷蒸汽重整", "水碳比", "甲烷转化率", "残余甲烷", "平衡温距", "制氢", "合成气", "methane slip of a steam reformer from the steam to carbon ratio", "蒸汽重整 水碳比 残余甲烷",),
        related=("mechanical/U-1207", "mechanical/U-1212", "mechanical/U-1201", "mechanical/U-1105",),
    ),
    PlannedCalculation(
        id="mechanical/U-2106",
        name="Nonlinear fit of kinetics to many tests: rate constant, activation energy and order with confidence limits",
        tier="cloud",
        availability="hosted",
        summary=(
            "Rate constant, activation energy and order of a power law fitted at once by least squares to tests with different start concentrations, times and temperatures, with standard errors, confidence limits, correlation and the worst test."
        ),
        methods=("Nonlinear least squares (own derivation)",),
        keywords=("nonlinear regression kinetics", "least squares rate constant", "confidence interval activation energy", "kinetic parameter estimation", "fit reaction order", "isothermal batch data fit", "parameter correlation", "非线性拟合", "动力学参数估计", "最小二乘法", "置信区间", "反应级数拟合", "活化能拟合", "fit rate constant activation energy and order together", "拟合 反应级数 活化能 置信区间",),
        related=("mechanical/U-2101", "mechanical/U-2102", "mechanical/U-2002", "mechanical/U-2103",),
    ),
    PlannedCalculation(
        id="mechanical/U-3208",
        name="Membrane reactor: conversion with removal of a product",
        tier="cloud",
        availability="hosted",
        summary=(
            "Gas reaction A = B + C in a tube whose wall lets the product B through: conversion compared with the tube without a membrane and with the equilibrium, product collected and flows at the outlet."
        ),
        methods=("Mole balances with permeation (own derivation)",),
        keywords=("membrane reactor", "product removal equilibrium shift", "hydrogen permeable membrane", "dehydrogenation membrane", "permeate", "sweep gas", "膜反应器", "边反应边分离", "突破平衡转化率", "透氢膜", "脱氢反应", "吹扫气", "reactor whose wall lets hydrogen through", "膜反应器 移走产物 转化率",),
        related=("mechanical/U-3202", "mechanical/U-1203", "mechanical/U-3201",),
    ),
    PlannedCalculation(
        id="mechanical/U-3306",
        name="Network of reactions: concentrations in a batch, tubular or stirred tank reactor",
        tier="cloud",
        availability="hosted",
        summary=(
            "Concentrations of up to eight species that take part in up to eight reactions of any order, after a time in a batch or tubular reactor or at steady state in a stirred tank, with yield, selectivity and the best time for a product."
        ),
        methods=("Mole balances (own derivation)",),
        keywords=("reaction network", "multiple reactions reactor", "series parallel reactions", "selectivity and yield", "concentration profile", "optimum time intermediate", "ODE kinetics", "complex reactions", "反应网络", "复杂反应", "平行串联反应", "浓度分布", "选择性", "收率", "中间产物最佳时间", "several reactions in series and parallel in a reactor", "平行串联反应 浓度 选择性",),
        related=("mechanical/U-3304", "mechanical/U-3007", "mechanical/U-1004", "mechanical/U-3101",),
    ),
    PlannedCalculation(
        id="mechanical/U-4107",
        name="Conversion from a measured residence time distribution: maximum mixedness model",
        tier="cloud",
        availability="hosted",
        summary=(
            "Conversion of a real reactor whose liquid mixes as early as its measured residence time distribution allows, for any rate law, with the other bound (full segregation) and an ideal tube and tank for comparison."
        ),
        methods=("Maximum mixedness (Zwietering)",),
        keywords=("maximum mixedness model", "Zwietering", "micromixing bounds", "conversion bounds RTD", "early mixing", "life expectancy", "intensity function", "最大混合模型", "最早混合", "微观混合", "转化率上下限", "停留时间分布", "earliest mixing for a residence time distribution", "最大混合 微观混合 转化率",),
        related=("mechanical/U-4106", "mechanical/U-4001", "mechanical/U-4101", "mechanical/U-4110",),
    ),
    PlannedCalculation(
        id="mechanical/U-4109",
        name="Real stirred tank as two tanks with interchange",
        tier="cloud",
        availability="hosted",
        summary=(
            "Conversion of a stirred tank with a well stirred part and a quiet part that exchange liquid, for any rate law, and the size of the parts and the exchange fitted to a measured tracer curve."
        ),
        methods=("Two stirred tanks with interchange",),
        keywords=("two CSTRs with interchange", "two parameter model", "poorly mixed tank", "exchange volume", "tracer fit", "stagnant zone exchange", "两釜交换模型", "双参数模型", "混合不良", "滞流区交换", "示踪拟合", "非理想搅拌釜", "stirred tank with a quiet zone that exchanges liquid", "两釜交换 滞流区 转化率",),
        related=("mechanical/U-4108", "mechanical/U-4101", "mechanical/U-3101", "mechanical/U-4002",),
    ),
    PlannedCalculation(
        id="mechanical/U-5007",
        name="Batch reactor with cooling: temperature and conversion over time",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature and conversion of a batch reactor whose jacket or coil removes the heat of reaction: highest temperature and when it comes, time to a conversion, cooling load and heat removed."
        ),
        methods=("Heat and mole balance (own derivation)",),
        keywords=("batch reactor temperature profile", "jacketed batch reactor exothermic", "cooled batch reactor", "peak temperature", "cooling load batch", "non-isothermal batch", "间歇釜温度曲线", "夹套冷却", "放热反应", "最高温度", "冷却负荷", "非等温间歇反应", "peak temperature of a jacketed batch reactor", "夹套间歇釜 放热反应 最高温度",),
        related=("mechanical/U-5006", "mechanical/U-5001", "mechanical/U-5012", "mechanical/U-8104",),
    ),
    PlannedCalculation(
        id="mechanical/U-5008",
        name="Semi-batch reactor with cooling: temperature, accumulation and MTSR",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature, conversion and unreacted feed of a cooled vessel while one reactant is fed slowly, with the cooling load and the highest temperature that a cooling failure at the worst moment would bring (MTSR)."
        ),
        methods=("Heat and mole balance (own derivation)",),
        keywords=("semi-batch reactor temperature", "fed-batch exothermic reaction", "MTSR", "accumulation", "cooling failure", "dosing controlled reaction", "jacketed semibatch", "半间歇釜温度", "滴加反应温度", "合成反应最高温度", "冷却失效", "物料累积", "夹套冷却", "temperature while a reactant is fed into a cooled vessel", "滴加 釜温 MTSR 冷却失效",),
        related=("mechanical/U-3005", "mechanical/U-8003", "mechanical/U-8002", "mechanical/U-5009",),
    ),
    PlannedCalculation(
        id="mechanical/U-5102",
        name="Tubular reactor with cooling: temperature and conversion along the tube",
        tier="cloud",
        availability="hosted",
        summary=(
            "Conversion and temperature of a tubular reactor with a jacket at one temperature or with a coolant that flows with or against the reactants: outlet, hot spot and where it lies, coolant outlet and heat removed."
        ),
        methods=("Heat and mole balance (own derivation)",),
        keywords=("cooled tubular reactor", "plug flow reactor heat exchange", "hot spot", "countercurrent coolant reactor", "co-current coolant", "non-isothermal PFR", "jacketed tube reactor", "管式反应器冷却", "热点温度", "逆流冷却", "并流冷却", "非等温平推流", "hot spot of a jacketed plug flow reactor", "带冷却 管式反应器 热点",),
        related=("mechanical/U-5101", "mechanical/U-5109", "mechanical/U-5108", "mechanical/U-3201",),
    ),
    PlannedCalculation(
        id="mechanical/U-5104",
        name="Best inlet temperatures of adiabatic beds with cooling in between",
        tier="cloud",
        availability="hosted",
        summary=(
            "Inlet temperatures and conversions of up to five adiabatic beds in series that reach a wanted conversion of a reversible exothermic reaction with the least catalyst, with the share of each bed."
        ),
        methods=("Conditions for the least catalyst (own derivation)",),
        keywords=("optimal interstage temperatures", "multi-bed converter optimization", "minimum catalyst volume", "reversible exothermic reaction beds", "sulphur dioxide converter optimum", "optimum bed split", "多段绝热床优化", "最佳进口温度", "催化剂最少", "段间冷却优化", "可逆放热反应", "各段催化剂分配", "least catalyst for beds with cooling in between", "多段床 最佳温度 催化剂分配",),
        related=("mechanical/U-5103", "mechanical/U-5106", "mechanical/U-5105", "mechanical/U-1205",),
    ),
    PlannedCalculation(
        id="mechanical/U-5107",
        name="Autothermal reactor: steady states with a feed-effluent heat exchanger",
        tier="cloud",
        availability="hosted",
        summary=(
            "Steady states of an adiabatic tubular reactor or bed whose product heats the feed in a countercurrent exchanger, the feed temperature at which it lights and that at which it goes out."
        ),
        methods=("Heat balance of reactor and exchanger (own derivation)",),
        keywords=("autothermal reactor", "feed effluent heat exchanger", "ignition extinction", "blow-out temperature", "heat integrated reactor", "multiple steady states exchanger", "自热式反应器", "进出料换热", "着火与熄火", "换热器传热单元数", "自热平衡", "多重稳态", "reactor that heats its own feed", "自热 反应器 进出料换热 熄火",),
        related=("mechanical/U-5101", "mechanical/U-5004", "mechanical/U-5103", "mechanical/U-9211",),
    ),
    PlannedCalculation(
        id="mechanical/U-5108",
        name="Multitubular fixed bed reactor: hot spot, conversion and number of tubes",
        tier="cloud",
        availability="hosted",
        summary=(
            "Conversion and temperature along catalyst-filled tubes in a cooling bath: hot spot and where it lies, outlet, heat removed, number of tubes and mass of catalyst for the gas flow."
        ),
        methods=("One-dimensional pseudo-homogeneous model (own derivation)",),
        keywords=("multitubular reactor", "fixed bed hot spot", "shell and tube reactor catalyst", "molten salt cooled reactor", "wall cooled packed bed", "partial oxidation reactor", "number of reactor tubes", "列管式固定床反应器", "热点温度", "熔盐冷却", "催化剂列管", "反应管根数", "飞温", "catalyst tubes in a salt bath", "列管 固定床 热点 管数", "how many tubes for a multitubular reactor", "列管式反应器 多少根管子",),
        related=("mechanical/U-5109", "mechanical/U-5102", "mechanical/U-5112", "mechanical/U-3206",),
    ),
    PlannedCalculation(
        id="mechanical/U-5110",
        name="Runaway of a cooled fixed bed: sensitivity of the hot spot and critical bath temperature",
        tier="cloud",
        availability="hosted",
        summary=(
            "How strongly the hot spot of a multitubular reactor answers to the bath temperature, the bath temperature at which it is most sensitive and the reactor is about to run away, and the distance to it."
        ),
        methods=("Sensitivity of the hot spot (own derivation)",),
        keywords=("parametric sensitivity", "thermal runaway fixed bed", "critical coolant temperature", "hot spot sensitivity", "runaway criterion", "safe operation multitubular reactor", "参数敏感性", "固定床飞温", "临界冷却温度", "热点敏感性", "失控判据", "安全裕度", "bath temperature at which a catalyst tube runs away", "飞温 临界 盐浴温度 敏感性",),
        related=("mechanical/U-5108", "mechanical/U-5109", "mechanical/U-5112",),
    ),
    PlannedCalculation(
        id="mechanical/U-5111",
        name="Cooled fixed bed with radial profiles: hot spot on the axis of the tube",
        tier="cloud",
        availability="hosted",
        summary=(
            "Temperature and conversion of a multitubular reactor over length and radius, with heat conduction and mixing across the bed: hot spot on the axis, where it lies, and the difference to the usual model with one temperature per cross-section."
        ),
        methods=("Two-dimensional pseudo-homogeneous model (own derivation)",),
        keywords=("two-dimensional fixed bed model", "radial temperature profile", "effective radial conductivity", "wall heat transfer coefficient", "hot spot axis", "orthogonal collocation", "二维固定床模型", "径向温度分布", "径向有效导热系数", "壁面传热系数", "轴心热点", "列管反应器", "temperature over the radius of a catalyst tube", "二维模型 固定床 轴心温度",),
        related=("mechanical/U-5108", "mechanical/U-5110", "mechanical/U-5109", "mechanical/U-6101",),
    ),
    PlannedCalculation(
        id="mechanical/U-6006",
        name="Effectiveness factor of a non-isothermal catalyst pellet",
        tier="cloud",
        availability="hosted",
        summary=(
            "Effectiveness factor of a slab, cylinder or sphere in which the heat of reaction makes the centre hotter or colder than the surface, with all steady states, the hottest centre and the sizes at which the pellet lights and goes out."
        ),
        methods=("Diffusion with heat of reaction (own derivation)",),
        keywords=("non-isothermal effectiveness factor", "Prater number", "Prater temperature", "internal temperature rise pellet", "Thiele modulus exothermic", "multiple steady states pellet", "非等温有效因子", "普拉特数", "颗粒内部温升", "催化剂颗粒", "西勒模数", "颗粒多重稳态", "pellet hotter inside than at its surface", "普拉特 颗粒温升 有效因子大于1",),
        related=("mechanical/U-6003", "mechanical/U-6011", "mechanical/U-6008", "mechanical/U-6009",),
    ),
    PlannedCalculation(
        id="mechanical/U-6104",
        name="Radial flow reactor: flow distribution over the height of the bed",
        tier="cloud",
        availability="hosted",
        summary=(
            "How evenly the gas passes a ring-shaped catalyst bed between an outer annulus and a centre pipe, from friction and recovery of momentum in both channels, the pressure loss of the bed (Ergun) and of the screens."
        ),
        methods=("Momentum balance of the channels (own derivation)",),
        keywords=("radial flow reactor", "flow maldistribution", "centre pipe", "Z flow U flow arrangement", "axial-radial converter", "momentum recovery header", "径向流反应器", "气体分布不均", "中心管", "Z型流动", "U型流动", "径向床压降", "ring-shaped bed between annulus and centre pipe", "径向流 中心管 分布不均",),
        related=("mechanical/U-6101", "mechanical/U-3206", "mechanical/U-6105",),
    ),
    PlannedCalculation(
        id="mechanical/U-6204",
        name="Bubbling fluidized bed reactor: height and catalyst for a conversion (Kunii-Levenspiel)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Height, catalyst mass and conversion of a bubbling fluidized bed for a first order reaction with the bubble size at half the height found by iteration: from the wanted conversion or from the catalyst charged."
        ),
        methods=("Kunii-Levenspiel bubbling bed",),
        keywords=("fluidized bed reactor design", "Kunii Levenspiel design", "catalyst charge fluidized bed", "bubbling bed height", "fluidized bed conversion", "expanded bed height", "流化床反应器设计", "鼓泡流化床", "催化剂装量", "床层高度", "膨胀床高", "气泡直径迭代", "height and catalyst charge of a bubbling fluidized bed", "流化床 反应器设计 床高", "catalyst mass bubbling fluidized bed reactor conversion", "流化床反应器 转化率 需要多少催化剂",),
        related=("mechanical/U-6201", "mechanical/U-6205", "mechanical/S-6302", "mechanical/U-3206",),
    ),
    PlannedCalculation(
        id="mechanical/U-7011",
        name="Bubble column reactor: volume for an absorption with reaction",
        tier="cloud",
        availability="hosted",
        summary=(
            "Volume, diameter and height of a bubble column in which a gas dissolves and reacts in the mixed liquid, for a wanted removal from the gas, or the removal for a given volume, with the concentration left in the liquid."
        ),
        methods=("Balances of gas and liquid (own derivation)",),
        keywords=("bubble column reactor design", "gas liquid reactor volume", "absorption with reaction", "mass transfer limited reaction", "bubble column height", "oxidation reactor sizing", "鼓泡塔反应器设计", "气液反应器体积", "传质控制", "鼓泡塔高度", "气体吸收反应", "氧化反应器", "size of a bubble column with a reaction in the liquid", "鼓泡塔 反应器 体积 高度",),
        related=("mechanical/U-7004", "mechanical/U-7001", "mechanical/U-7201", "mechanical/S-7009",),
    ),
    PlannedCalculation(
        id="mechanical/U-8008",
        name="Semi-batch reactor: target temperature line and safe coolant temperature (Steensma and Westerterp)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Course of a cooled semi-batch reactor with a slow second-order reaction in one or two liquid phases, compared with the target temperature line: does the reaction light at once, stay cold, or store reactant and run away, and which coolant temperatures lead to that."
        ),
        methods=("Target temperature line (Steensma and Westerterp)",),
        keywords=("semibatch runaway criterion", "target temperature line", "Steensma Westerterp", "accumulation of reactant", "coolant temperature limits", "liquid-liquid reaction safety", "QFS ignition", "半间歇反应器失控", "目标温度线", "反应物累积", "冷却介质温度范围", "液液反应安全", "加料期失控", "is my dosing safe or does reactant collect", "半间歇 冷却温度 范围 累积",),
        related=("mechanical/U-8003", "mechanical/U-5008", "mechanical/U-8002", "mechanical/U-8005",),
    ),
    PlannedCalculation(
        id="mechanical/U-8207",
        name="Relief of a runaway reactor over time (tempered system)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Pressure and temperature of a boiling runaway reaction while a vent of a given size is open, for a well mixed two-phase outflow or for vapour alone, with the peak pressure, the content left and the smallest vent for an allowed pressure."
        ),
        methods=("Heat and mass balance of the boiling vessel (own derivation)",),
        keywords=("dynamic vent sizing", "runaway relief simulation", "tempered reaction vent", "two-phase venting model", "peak pressure during relief", "homogeneous vessel venting", "all vapour venting", "泄放动态模拟", "失控反应泄放", "两相泄放", "最高压力", "泄放口面积", "蒸气压体系", "pressure over time while a runaway reactor vents", "泄放过程 压力 随时间",),
        related=("mechanical/U-8201", "mechanical/U-8202", "mechanical/U-8203", "mechanical/U-8206",),
    ),
    PlannedCalculation(
        id="mechanical/U-9010",
        name="Chain length distribution of a polymer: batch or tube against a stirred tank",
        tier="cloud",
        availability="hosted",
        summary=(
            "Mean chain lengths and polydispersity of step-growth, living and free-radical polymers made in a batch (or tube) and in a continuous stirred tank at the same conversion, with the weight fraction of a chosen chain length."
        ),
        methods=("Balances of chains (own derivation)",),
        keywords=("molecular weight distribution reactor type", "polydispersity batch vs CSTR", "Flory distribution", "Poisson distribution living polymer", "weight average degree of polymerization", "step growth CSTR", "分子量分布", "多分散系数", "间歇与连续聚合", "重均聚合度", "活性聚合", "自由基聚合", "全混釜聚合", "polydispersity batch against continuous stirred tank", "多分散系数 全混釜 间歇",),
        related=("mechanical/U-9001", "mechanical/U-9005", "mechanical/U-9004", "mechanical/U-4003",),
    ),
    PlannedCalculation(
        id="mechanical/U-9303",
        name="Disinfection of drinking water: log inactivation from the CT tables of the US EPA",
        tier="cloud",
        availability="hosted",
        summary=(
            "Log inactivation of Giardia and viruses by free chlorine, chlorine dioxide, ozone or chloramines from the CT tables of the US EPA, with the CT value and the contact time needed, by the conservative reading or by interpolation."
        ),
        methods=("CT tables of the US EPA",),
        keywords=("CT tables", "CT99.9", "CT99.99", "Giardia inactivation", "virus inactivation", "free chlorine", "chlorine dioxide", "ozone", "chloramines", "surface water treatment rule", "CT值表", "消毒", "贾第鞭毛虫灭活", "病毒灭活", "游离氯", "二氧化氯", "臭氧", "氯胺", "CT99.9 table free chlorine temperature pH", "CT值表 臭氧 二氧化氯 氯胺",),
        related=("mechanical/U-9301", "mechanical/U-9302", "mechanical/U-9304",),
    ),
    PlannedCalculation(
        id="mechanical/X-1009",
        name="Vapour pressure and boiling point of 415 substances from stored constants",
        tier="cloud",
        availability="hosted",
        summary=(
            "Vapour pressure at a temperature, boiling point at a pressure, heat of vaporization and Antoine constants of a substance from a list of 415."
        ),
        methods=("Vapour pressure curves of the ChemSep collection",),
        keywords=("vapour pressure database", "Antoine constants table", "vapor pressure of common chemicals", "boiling point at reduced pressure", "Antoine coefficients lookup", "saturation pressure solvent", "蒸气压 查询", "安托因常数 表", "物质沸点 查询", "减压沸点", "饱和蒸气压 数据",),
        related=("mechanical/X-1001", "mechanical/X-1010", "mechanical/X-1401", "mechanical/X-1002",),
    ),
    PlannedCalculation(
        id="mechanical/X-1010",
        name="Critical constants, boiling point and acentric factor of 431 substances",
        tier="cloud",
        availability="hosted",
        summary=(
            "Molar mass, critical temperature, pressure and volume, acentric factor, melting and boiling point of a substance from a list of 431, with its reduced state."
        ),
        methods=("Constants of the ChemSep collection",),
        keywords=("critical temperature table", "critical pressure lookup", "acentric factor table", "critical constants of chemicals", "molar mass lookup", "reduced temperature and pressure", "临界温度 查询", "临界压力 表", "偏心因子 查询", "临界参数 数据", "物性常数 查询",),
        related=("mechanical/X-1009", "mechanical/X-1003", "mechanical/X-1301", "mechanical/X-1007",),
    ),
    PlannedCalculation(
        id="mechanical/X-1209",
        name="Regression of NRTL or Wilson constants from measured vapour-liquid data of two substances",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least squares fit of the two binary constants of NRTL or Wilson to measured boiling points or pressures, with or without vapour compositions, with their uncertainty and the deviations that remain."
        ),
        methods=("Least squares fit of activity coefficient models",),
        keywords=("regression of VLE data", "fit NRTL parameters to experimental data", "Wilson parameters from data", "least squares activity model", "T-x-y data regression", "P-x data Barker method", "汽液平衡数据 回归", "NRTL 参数 拟合", "威尔逊参数 回归", "试验数据 最小二乘", "活度系数 参数 回归",),
        related=("mechanical/X-1204", "mechanical/X-1210", "mechanical/X-1211", "mechanical/X-1203",),
    ),
    PlannedCalculation(
        id="mechanical/X-1211",
        name="Binary parameters of NRTL, Wilson and UNIQUAC from a table, with activity coefficients",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stored binary parameters of NRTL, Wilson or UNIQUAC for two substances: constants at a temperature, activity coefficients, vapour above the liquid and azeotrope."
        ),
        methods=("Binary parameters of the ChemSep collection",),
        keywords=("NRTL parameters table", "Wilson parameters lookup", "UNIQUAC interaction parameters", "binary interaction parameters database", "activity coefficient ethanol water", "azeotrope of two substances", "NRTL 参数 查询", "威尔逊参数 表", "二元交互参数 查询", "活度系数 参数", "共沸 查询",),
        related=("mechanical/X-1204", "mechanical/X-1206", "mechanical/X-1203", "mechanical/X-1213",),
    ),
    PlannedCalculation(
        id="mechanical/X-1212",
        name="Activity coefficients from the structure of the molecules: UNIFAC for up to four of 310 substances",
        tier="cloud",
        availability="hosted",
        summary=(
            "Activity coefficients of a liquid mixture estimated from the groups of the molecules, with the coefficients at high dilution, the boiling pressure and the vapour."
        ),
        methods=("UNIFAC",),
        keywords=("UNIFAC", "group contribution activity coefficient", "estimate activity coefficients without data", "predict VLE without measurements", "infinite dilution activity coefficient estimate", "UNIFAC 基团贡献法", "活度系数 估算", "无试验数据 汽液平衡 预测", "基团贡献 活度系数", "无限稀释活度系数 估算",),
        related=("mechanical/X-1204", "mechanical/X-1211", "mechanical/X-1407", "mechanical/X-1214",),
    ),
    PlannedCalculation(
        id="mechanical/X-1214",
        name="Do two liquids mix? Miscibility gap and heterogeneous azeotrope from NRTL or Margules constants",
        tier="cloud",
        availability="hosted",
        summary=(
            "Whether a liquid of two substances splits in two layers, the compositions and amounts of the layers, and the heterogeneous azeotrope above them, from the constants of NRTL or Margules."
        ),
        methods=("Equal activities in two liquids",),
        keywords=("liquid-liquid equilibrium binary", "miscibility gap", "mutual solubility from NRTL", "phase split two liquids", "heterogeneous azeotrope composition", "spinodal and binodal", "液液平衡 两组分", "液液分层 判别", "互溶度 NRTL", "非均相共沸 组成", "分层组成",),
        related=("mechanical/X-1204", "mechanical/X-1211", "mechanical/X-2302", "mechanical/X-1407",),
    ),
    PlannedCalculation(
        id="mechanical/X-1304",
        name="Interaction parameter k_ij of Peng-Robinson from a table, with the fugacities of a pair",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stored interaction parameter k_12 of the Peng-Robinson equation for two substances, with the K-values, bubble point pressure and vapour of a mixture at high pressure."
        ),
        methods=("Peng-Robinson with interaction parameters of the ChemSep collection",),
        keywords=("kij Peng-Robinson table", "binary interaction parameter lookup", "cubic equation of state kij", "high pressure bubble point", "carbon dioxide methane kij", "PR 方程 交互系数", "kij 查询", "二元交互系数 表", "高压 泡点压力",),
        related=("mechanical/X-1301", "mechanical/X-1010", "mechanical/X-1003",),
    ),
    PlannedCalculation(
        id="mechanical/X-1407",
        name="Three-phase flash of up to four substances: vapour and two liquids with UNIFAC",
        tier="cloud",
        availability="hosted",
        summary=(
            "Number, amounts and compositions of the phases of a mixture at a temperature and a pressure, with up to two liquids and a vapour, with activity coefficients by UNIFAC."
        ),
        methods=("Three-phase flash with a stability test",),
        keywords=("three phase flash", "VLLE flash", "vapour liquid liquid equilibrium", "two liquid phases and vapour", "decanter and vapour split", "heterogeneous mixture flash", "三相闪蒸", "汽液液平衡", "液液分层 闪蒸", "汽液液三相", "两液相 闪蒸",),
        related=("mechanical/X-1212", "mechanical/X-1403", "mechanical/X-1409", "mechanical/X-2302",),
    ),
    PlannedCalculation(
        id="mechanical/X-1408",
        name="High pressure flash of hydrocarbons and gases with Peng-Robinson and stored constants",
        tier="cloud",
        availability="hosted",
        summary=(
            "Vapour and liquid of up to eight hydrocarbons and gases at a temperature and a pressure by the Peng-Robinson equation, with stored critical data and interaction parameters: amounts, compositions and densities."
        ),
        methods=("Isothermal flash with the Peng-Robinson equation",),
        keywords=("Peng-Robinson flash", "high pressure flash", "equation of state flash", "natural gas liquids flash", "LPG flash calculation", "phi-phi flash", "PR 方程 闪蒸", "状态方程 闪蒸", "高压 闪蒸 烃类", "天然气 凝液 闪蒸", "液化气 闪蒸",),
        related=("mechanical/X-1301", "mechanical/X-1304", "mechanical/X-1403", "mechanical/X-1010",),
    ),
    PlannedCalculation(
        id="mechanical/X-1503",
        name="Henry constants of 24 gases in water from a table",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stored Henry constant of a gas in water at a temperature in the usual units, with the dissolved gas at a partial pressure and the heat of solution."
        ),
        methods=("Henry constants of gases in water",),
        keywords=("Henry constant table water", "Henry law constant oxygen", "solubility of gases in water", "Henry constant temperature dependence", "dissolved oxygen saturation", "亨利常数 查询", "气体溶解度 水", "亨利系数 表", "氧 水 溶解度", "二氧化碳 亨利常数",),
        related=("mechanical/X-1501", "mechanical/X-1502", "mechanical/X-6301", "mechanical/X-6307",),
    ),
    PlannedCalculation(
        id="mechanical/X-2104",
        name="Shortcut design of a multicomponent column with stored properties: temperatures, volatilities, stages and duties",
        tier="cloud",
        availability="hosted",
        summary=(
            "Shortcut design of a column for up to eight substances from a list: top and bottom temperature, relative volatilities, least reflux, stages, feed stage and duties from stored vapour pressures and heats."
        ),
        methods=("Fenske-Underwood-Gilliland with stored properties",),
        keywords=("shortcut distillation with properties", "Fenske Underwood Gilliland automatic volatility", "multicomponent column design", "column temperatures and duties", "DSTWU", "depentanizer benzene toluene xylene column", "多组分精馏 简捷计算", "塔顶温度 塔釜温度", "自动 相对挥发度", "精馏塔 初步设计", "FUG 法",),
        related=("mechanical/S-4011", "mechanical/X-2106", "mechanical/X-2101", "mechanical/X-7001",),
    ),
    PlannedCalculation(
        id="mechanical/X-2106",
        name="Rigorous multicomponent column: stage by stage balances of mass, equilibrium and heat",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stage by stage calculation of a column with up to eight substances and constant pressure loss per stage: products, temperatures, flows and duties for given stages, reflux and distillate."
        ),
        methods=("Bubble point method (Wang-Henke)",),
        keywords=("rigorous distillation calculation", "MESH equations", "bubble point method", "Wang Henke", "column simulation multicomponent", "tray by tray with heat balance", "RADFRAC", "严格精馏计算", "逐板计算 热量衡算", "泡点法", "MESH 方程", "多组分精馏 模拟",),
        related=("mechanical/X-2104", "mechanical/X-2105", "mechanical/X-2009", "mechanical/S-4011",),
    ),
    PlannedCalculation(
        id="mechanical/X-2107",
        name="Rigorous column for mixtures that are not ideal, such as alcohols with water, with UNIFAC",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stage by stage calculation of a column with up to six substances and activity coefficients by UNIFAC: products, temperatures, flows and duties for given stages, reflux and distillate."
        ),
        methods=("Rigorous column with activity coefficients",),
        keywords=("rigorous distillation non-ideal", "ethanol water column simulation", "azeotropic column rigorous", "Naphtali Sandholm", "simultaneous correction method", "UNIFAC column", "RADFRAC NRTL column", "非理想体系 精馏 严格计算", "乙醇 水 精馏塔 模拟", "同时校正法", "甲醇 水 精馏 逐板",),
        related=("mechanical/X-2106", "mechanical/X-2108", "mechanical/X-1212", "mechanical/X-2303",),
    ),
    PlannedCalculation(
        id="mechanical/X-2108",
        name="Rigorous column with several feeds, side draws and intermediate heat exchangers",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stage by stage calculation of a column with up to six substances, five feeds, three side draws and heaters or coolers on any stage: products, temperatures, flows and duties."
        ),
        methods=("Newton's method for all stages together",),
        keywords=("rigorous distillation side draw", "multiple feed column simulation", "side stream column", "intercooler pumparound column", "intermediate reboiler column rigorous", "complex column MESH", "侧线采出 精馏 严格计算", "多进料 精馏塔 模拟", "中间再沸器 精馏", "中间冷凝器 塔 计算", "复杂塔 严格计算",),
        related=("mechanical/X-2106", "mechanical/X-2107", "mechanical/X-2004", "mechanical/X-7106",),
    ),
    PlannedCalculation(
        id="mechanical/X-2209",
        name="Batch distillation of several substances with cuts: composition of every fraction over time",
        tier="cloud",
        availability="hosted",
        summary=(
            "Course of a batch column with up to six substances and constant reflux in every cut: composition of the cuts, residue, temperatures, vapour and time."
        ),
        methods=("Batch column followed over time",),
        keywords=("multicomponent batch distillation simulation", "batch distillation cuts", "slop cut intermediate fraction", "batch column fractions", "solvent recovery batch still", "多组分 间歇精馏", "间歇精馏 切割方案", "馏分 过渡馏分", "间歇精馏 动态模拟", "溶剂回收 间歇精馏",),
        related=("mechanical/X-2204", "mechanical/X-2202", "mechanical/X-2206", "mechanical/X-2208",),
    ),
    PlannedCalculation(
        id="mechanical/X-2405",
        name="Reactive distillation: rigorous column with one liquid reaction on some of the stages",
        tier="cloud",
        availability="hosted",
        summary=(
            "Stage by stage calculation of a column with up to six substances and a reversible catalysed reaction in the liquid of chosen stages: conversion, products, temperatures, flows and duties."
        ),
        methods=("Rigorous column with a reaction on some stages",),
        keywords=("reactive distillation", "reactive distillation column simulation", "catalytic distillation", "MTBE column", "methyl acetate reactive distillation", "equilibrium stage reaction column", "esterification column", "反应精馏", "反应精馏 逐板计算", "催化精馏", "MTBE 反应精馏", "酯化 反应精馏塔",),
        related=("mechanical/X-2108", "mechanical/X-2107", "mechanical/X-1212",),
    ),
    PlannedCalculation(
        id="mechanical/X-3306",
        name="Preliminary design of a sieve tray column: diameter, tray layout, pressure loss, weeping, downcomer, efficiency and height",
        tier="cloud",
        availability="hosted",
        summary=(
            "Goes from flows, densities and ideal stages to the whole column: trays, diameter in steps of the maker, hole pattern, pressure loss, weeping at part load, entrainment, filling of the downcomer and height."
        ),
        methods=("Sieve tray design with Fair's flooding velocity",),
        keywords=("sieve tray column design", "tray column preliminary design", "distillation column sizing complete", "tray layout design", "tray hydraulics check", "tower sizing sieve trays", "板式塔 设计", "筛板塔 初步设计", "塔板 布置 计算", "塔板 水力学 校核", "精馏塔 塔径 塔高 设计",),
        related=("mechanical/X-3002", "mechanical/X-3302", "mechanical/X-3301", "mechanical/S-4003", "mechanical/S-4009",),
    ),
    PlannedCalculation(
        id="mechanical/X-4110",
        name="Height of a packed distillation column for two substances from the film heights, without HETP",
        tier="cloud",
        availability="hosted",
        summary=(
            "Integrates the exchange of matter between vapour and liquid along a packed column for two real substances: height of both sections, transfer units, compositions at the interface and the plate height that would give the same."
        ),
        methods=("Two-film integration over the packing",),
        keywords=("rate-based packed column", "non-equilibrium stage model", "two film theory packed distillation", "transfer units distillation", "HETP from transfer units", "packed height binary distillation", "填料精馏塔 高度", "非平衡级 模型", "传质单元 填料塔 精馏", "双膜理论 填料塔", "等板高度 计算",),
        related=("mechanical/X-4102", "mechanical/X-4106", "mechanical/S-4105", "mechanical/X-2009",),
    ),
    PlannedCalculation(
        id="mechanical/X-4209",
        name="Preliminary design of a packed column: diameter, beds, pressure loss, wetting, liquid distributor, weight and height",
        tier="cloud",
        availability="hosted",
        summary=(
            "Goes from flows, densities and the packing to the whole column: diameter in steps of the maker, height and number of beds, pressure loss, wetting, pour points and holes of the distributor, weight and total height."
        ),
        methods=("Packed column design with the Eckert correlation",),
        keywords=("packed column design", "packed tower sizing complete", "random packing column preliminary design", "scrubber sizing", "packed bed absorber design", "stripper sizing packing", "填料塔 设计", "填料塔 塔径 床高 计算", "填料吸收塔 初步设计", "液体分布器 填料塔", "洗涤塔 设计",),
        related=("mechanical/S-4101", "mechanical/S-4103", "mechanical/S-4109", "mechanical/X-4010", "mechanical/X-4208",),
    ),
    PlannedCalculation(
        id="mechanical/X-5208",
        name="Packed absorber with a chemical reaction: enhancement factor, temperature and height, segment by segment",
        tier="cloud",
        availability="hosted",
        summary=(
            "Follows gas and liquid along a packed column in which the absorbed gas reacts at once with a dissolved reactant, with the enhancement factor, the heat of reaction and the evaporation of water at every height."
        ),
        methods=("Film model with a fast second order reaction, along the packing",),
        keywords=("chemical absorption column", "reactive absorption packed column", "enhancement factor absorber profile", "caustic scrubber packed height", "amine absorber rate based", "CO2 absorption sodium hydroxide column", "化学吸收 填料塔", "增强因子 逐段计算", "碱液 吸收 二氧化碳", "反应吸收 塔高", "胺液 吸收塔 温度",),
        related=("mechanical/X-5203", "mechanical/X-5302", "mechanical/X-4101", "mechanical/X-6001",),
    ),
    PlannedCalculation(
        id="mechanical/X-5302",
        name="Temperature profile of a packed absorber with heat of absorption and evaporation of water",
        tier="cloud",
        availability="hosted",
        summary=(
            "Solves the exchange of gas, water vapour and heat along a packed column with an aqueous solvent: temperature bulge, outlet gas and liquid, removal and evaporated water."
        ),
        methods=("Heat and mass balances along the packing",),
        keywords=("temperature bulge absorber", "absorber temperature profile", "non-isothermal absorption packed column", "heat of absorption packed column", "ammonia absorption temperature rise", "adiabatic absorber rate based", "吸收塔 温度分布", "温度鼓包", "非等温 吸收", "吸收热 填料塔", "氨 吸收 温升",),
        related=("mechanical/X-5301", "mechanical/X-5304", "mechanical/X-4101", "mechanical/X-6001",),
    ),
    PlannedCalculation(
        id="mechanical/X-6013",
        name="Amine unit for sour gas: circulation, temperatures, heat exchanger, reboiler, coolers and pump together",
        tier="cloud",
        availability="hosted",
        summary=(
            "Closes the mass and heat balances of a whole amine unit: solution flow, rich solution temperature, lean-rich exchanger, regenerator, condenser, lean cooler, pump and steam."
        ),
        methods=("Mass and heat balances of an amine unit",),
        keywords=("amine unit design", "gas sweetening plant balance", "amine treating complete calculation", "MEA DEA MDEA plant", "acid gas removal unit", "lean rich exchanger reboiler duty circulation", "CO2 capture amine energy", "胺法脱硫 计算", "醇胺 脱碳 装置", "天然气 脱硫 全流程", "胺液 循环量 再沸器",),
        related=("mechanical/X-6001", "mechanical/X-6002", "mechanical/X-6003", "mechanical/X-6004", "mechanical/X-6011",),
    ),
    PlannedCalculation(
        id="mechanical/X-7108",
        name="Heat integration of a distillation column with a process: place against the pinch and saving",
        tier="cloud",
        availability="hosted",
        summary=(
            "Puts the condenser and reboiler of a column into the heat balance of hot and cold streams by temperature: least utilities with and without it, the pinch, the saving, and the shift of temperature that saves most."
        ),
        methods=("Pinch analysis with a column",),
        keywords=("column heat integration", "grand composite curve distillation column", "pinch analysis column", "appropriate placement distillation", "problem table algorithm column", "heat cascade reboiler condenser", "塔的热集成", "夹点分析 精馏塔", "总组合曲线", "精馏塔 热集成 位置", "夹点技术 公用工程",),
        related=("mechanical/X-7101", "mechanical/X-7104", "mechanical/X-7103", "mechanical/X-7201",),
    ),
    PlannedCalculation(
        id="mechanical/J-2005",
        name="Bearing wall of a multi-storey building, checked storey by storey (GB 50003)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Takes the loads down a bearing wall of a building with a rigid scheme. In each storey it checks the section below the floor with its eccentricity, the foot of the wall and the masonry under the beam."
        ),
        methods=("GB 50003-2011, 4.2, 5.1 and 5.2",),
        keywords=("multi-storey masonry wall", "load bearing wall", "storey by storey", "wall eccentricity floor beam", "load rundown", "多层房屋", "承重墙", "逐层验算", "纵墙承载力", "偏心受压", "masonry", "砌体结构", "GB 50003",),
        related=("mechanical/J-2001", "mechanical/J-2102", "mechanical/J-1304", "mechanical/J-1401", "mechanical/J-1303",),
    ),
    PlannedCalculation(
        id="mechanical/J-2006",
        name="Brick columns of a single storey hall: frame forces and all checks (GB 50003)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the moments in the two brick columns of a one-bay hall from the roof and the wind, for the elastic, semi-rigid or rigid scheme, and checks the columns along their height for strength, eccentricity and slenderness."
        ),
        methods=("GB 50003-2011, 4.2, 5.1 and 6.1",),
        keywords=("brick column single storey building", "masonry bent frame", "pilaster wall wind", "one-bay hall brick piers", "单层厂房砖柱", "壁柱", "排架计算", "弹性方案", "刚弹性方案", "砖柱验算", "GB 50003", "masonry", "砌体结构",),
        related=("mechanical/J-1301", "mechanical/J-1302", "mechanical/J-1305", "mechanical/J-1401", "mechanical/J-1403", "mechanical/J-2001", "mechanical/J-2003",),
    ),
    PlannedCalculation(
        id="mechanical/J-2105",
        name="Smallest rigid pad under a beam on masonry (GB 50003)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the narrowest rigid concrete pad that keeps the masonry under a beam end safe, or tells that no pad is needed."
        ),
        methods=("GB 50003-2011, 5.2.4 and 5.2.5",),
        keywords=("bearing pad size", "padstone", "rigid pad", "beam bearing on masonry", "concrete pad under beam", "刚性垫块", "垫块尺寸", "梁垫设计", "局部受压", "masonry", "砌体结构", "GB 50003",),
        related=("mechanical/J-2103", "mechanical/J-2102", "mechanical/J-2104",),
    ),
    PlannedCalculation(
        id="mechanical/J-2309",
        name="Outer wall panel of reinforced aerated concrete: wind, earthquake and longest span (JGJ/T 17)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks a reinforced aerated concrete panel in an outer wall under wind pressure, suction and earthquake for bending, shear, cracks and deflection, and gives the longest span and the force on its fixings."
        ),
        methods=("JGJ/T 17-2020, 5.4 and 5.3.4",),
        keywords=("AAC wall panel wind", "ALC panel design", "autoclaved aerated concrete cladding panel", "加气混凝土墙板", "ALC 板", "外墙板抗风", "墙板连接件", "JGJ/T 17", "蒸压加气混凝土板", "masonry", "砌体结构",),
        related=("mechanical/J-2308", "mechanical/J-2303",),
    ),
    PlannedCalculation(
        id="mechanical/J-2414",
        name="Bearing wall of a multi-storey building, storey by storey (EN 1996)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Takes the floors down a bearing wall, finds the moments at each joint of wall and floor from the frame of Annex C, and checks the top, the middle and the foot of the wall in every storey."
        ),
        methods=("EN 1996-1-1:2005, 6.1.2, 5.5.1 and Annex C",),
        keywords=("multi-storey masonry wall eurocode", "EN 1996-1-1 wall design", "load rundown masonry", "floor wall joint moment", "storey by storey wall check", "欧标砌体墙", "多层承重墙", "逐层验算", "墙与楼板节点弯矩", "EN 1996", "masonry", "砌体结构",),
        related=("mechanical/J-1307", "mechanical/J-2401", "mechanical/J-1101", "mechanical/J-2406", "mechanical/J-2005",),
    ),
    PlannedCalculation(
        id="mechanical/J-2508",
        name="Bearing wall of a multi-storey building with choice of the mortar (IS 1905)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Takes the loads down a bearing wall by IS 1905, finds the basic stress that each storey needs, and chooses the weakest mortar of the code that gives it with your bricks."
        ),
        methods=("IS 1905:1987, 5.4 and 5.5",),
        keywords=("IS 1905 load bearing wall design", "multi storey brick building", "basic compressive stress", "choose mortar grade", "SP 20 example", "印度规范", "多层砖房", "承重墙设计", "砂浆等级选择", "load bearing masonry India", "masonry", "砌体结构",),
        related=("mechanical/J-2501", "mechanical/J-1108", "mechanical/J-1309", "mechanical/J-2505", "mechanical/J-1310",),
    ),
    PlannedCalculation(
        id="mechanical/J-3003",
        name="Reinforced concrete lintel in a masonry wall: loads, bars, stirrups and bearing (GB 50003)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Designs a concrete lintel over an opening: the part of the wall and floor that loads it, bending bars, stirrups and the masonry under its ends."
        ),
        methods=("GB 50003-2011, 7.2, and GB/T 50010",),
        keywords=("reinforced concrete lintel", "lintel design", "lintel over window opening", "lintel bearing", "lintel reinforcement", "钢筋混凝土过梁", "过梁配筋", "门窗过梁", "过梁荷载", "过梁支承", "masonry", "砌体结构", "GB 50003",),
        related=("mechanical/J-3001", "mechanical/J-3002", "mechanical/J-2101", "mechanical/J-3011",),
    ),
    PlannedCalculation(
        id="mechanical/J-3008",
        name="Wall beam: complete design of the concrete beam and the wall on it (GB 50003)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Designs a concrete beam that carries a masonry wall and the floors above, simple, continuous or on a frame: forces with composite action, bars, stirrups, and the shear and bearing of the wall."
        ),
        methods=("GB 50003-2011, 7.3",),
        keywords=("wall beam design", "transfer beam masonry wall", "composite wall beam", "frame supported wall beam", "continuous wall beam", "墙梁设计", "托梁配筋", "框支墙梁", "连续墙梁", "简支墙梁", "masonry", "砌体结构", "GB 50003",),
        related=("mechanical/J-3004", "mechanical/J-3005", "mechanical/J-3006", "mechanical/J-3007", "mechanical/J-4102",),
    ),
    PlannedCalculation(
        id="mechanical/J-3308",
        name="Reinforced block wall: axial force and moment interaction curve (GB 50003)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Traces the curve of axial force and in-plane moment that a grouted, reinforced block wall carries, gives its key points, and shows where your load lies."
        ),
        methods=("GB 50003-2011, 9.2",),
        keywords=("reinforced masonry interaction diagram", "block shear wall N-M curve", "axial force moment interaction", "balanced point masonry", "grouted block wall", "配筋砌块剪力墙", "N-M相关曲线", "界限轴力", "偏心受压承载力", "灌孔砌块", "masonry", "砌体结构", "GB 50003",),
        related=("mechanical/J-3301", "mechanical/J-3302", "mechanical/J-3303", "mechanical/J-3304", "mechanical/J-1003",),
    ),
    PlannedCalculation(
        id="mechanical/J-3310",
        name="Tank or chamber of reinforced concrete modules: walls and floating (CJJ/T 230)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks the walls of a rectangular tank or chamber of grouted concrete modules for water inside with no soil outside, and for soil and ground water outside with the tank empty, and the tank against floating."
        ),
        methods=("CJJ/T 230-2015, 5.2 and 5.4",),
        keywords=("reinforced block masonry tank", "concrete module manhole", "masonry water tank wall", "septic tank wall design", "模块砌体水池", "检查井", "化粪池", "调蓄池", "池壁配筋", "抗浮", "CJJ/T 230", "masonry", "砌体结构",),
        related=("mechanical/J-1010", "mechanical/J-3309", "mechanical/J-2107", "mechanical/C-5407",),
    ),
    PlannedCalculation(
        id="mechanical/J-4009",
        name="Multi-storey masonry building: seismic check of all walls in one direction (GB/T 50011)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the seismic forces of a multi-storey masonry building by the base shear method, shares each storey shear among the walls, and checks every wall in every storey."
        ),
        methods=("GB/T 50011-2010 (2024 edition), 5.2 and 7.2",),
        keywords=("masonry building seismic design", "base shear method masonry", "storey shear distribution walls", "seismic check brick building", "multi-storey brick house earthquake", "多层砌体房屋", "底部剪力法", "抗震验算", "楼层剪力分配", "墙段抗震承载力", "masonry", "砌体结构", "GB 50011",),
        related=("mechanical/J-4001", "mechanical/J-4002", "mechanical/J-4003", "mechanical/J-4004", "mechanical/J-4005",),
    ),
    PlannedCalculation(
        id="mechanical/J-4105",
        name="Weak storey of a masonry building on a ground-floor frame in a rare earthquake (JGJ 248)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Works out the ultimate shear capacity of the frame storeys and of the first masonry storey above them, compares each with the shear of the rare earthquake, and tells which storey is the weak one."
        ),
        methods=("JGJ 248-2012, chapter 7 and Annex C",),
        keywords=("soft storey masonry over frame", "weak storey check", "ultimate storey shear capacity", "yield strength coefficient", "薄弱层判别", "层间极限受剪承载力", "屈服强度系数", "底部框架抗震墙", "JGJ 248 附录 C", "罕遇地震", "masonry", "砌体结构",),
        related=("mechanical/J-4101", "mechanical/J-4102", "mechanical/J-4103",),
    ),
    PlannedCalculation(
        id="mechanical/J-4301",
        name="Least thickness of masonry walls for fire resistance (EN 1996-1-2)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reads the least thickness of a separating masonry wall for fire resistance of 30 to 240 minutes, for clay, calcium silicate, aggregate concrete and aerated concrete units, and rates a given wall."
        ),
        methods=("EN 1996-1-2:2005, Annex B",),
        keywords=("masonry wall fire resistance thickness", "REI 120 brick wall", "EI 60 block wall", "EN 1996-1-2 Annex B", "fire wall thickness Eurocode 6", "minimum wall thickness fire", "耐火极限", "砌体墙耐火", "防火墙厚度", "欧标砌体耐火", "EN 1996-1-2", "masonry", "砌体结构",),
        related=("mechanical/J-4302", "mechanical/J-4305",),
    ),
    PlannedCalculation(
        id="mechanical/J-4604",
        name="Brick chimney section by section: weight, wind, strength and hoops (GB 50051)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Adds up the weight and the wind moment of a tapered brick chimney from the top down, checks strength, cracks and the place of the load at the foot of every section, and sizes the steel against heat."
        ),
        methods=("GB 50051-2013, chapter 6",),
        keywords=("brick chimney design", "masonry stack wind check", "chimney hoops", "砖烟囱", "烟囱分节计算", "环向钢箍", "筒壁计算", "截顶圆锥", "GB 50051", "masonry", "砌体结构",),
        related=("mechanical/J-4601", "mechanical/J-4602", "mechanical/J-4603", "mechanical/L-4409", "mechanical/C-9005",),
    ),
    PlannedCalculation(
        id="mechanical/J-5006",
        name="Design values of imported structural timber (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reads the design strengths and the modulus of elasticity of sawn timbers and machine graded lumber from North America, of European classes C14 to C40 and of New Zealand classes SG6 to SG15, with their size factors."
        ),
        methods=("GB 50005-2017, Annex D",),
        keywords=("imported timber design value China", "GB 50005 appendix D", "C24 design strength GB", "进口木材强度设计值", "进口结构材", "北美方木", "机械分级规格材", "欧洲结构材 C24", "新西兰结构材 SG8", "花旗松落叶松", "铁杉冷杉", "GB 50005", "timber", "木结构",),
        related=("mechanical/J-5001", "mechanical/J-5002", "mechanical/J-5004", "mechanical/J-6106", "mechanical/J-6204",),
    ),
    PlannedCalculation(
        id="mechanical/J-5202",
        name="Permissible stresses by species (IS 883)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reads density, modulus of elasticity and permissible stresses of 146 kinds of Indian timber by species and origin, and applies the factors for location, grade, slope of grain, durability and duration of load."
        ),
        methods=("IS 883:2016, Table 1",),
        keywords=("IS 883 species table", "sal timber stress", "teak permissible stress", "deodar", "Indian timber species", "permissible stresses of timber species", "IS 883 Table 1", "印度木材", "树种容许应力", "柚木", "娑罗双", "雪松", "timber", "India",),
        related=("mechanical/J-5201", "mechanical/J-6601", "mechanical/J-6603",),
    ),
    PlannedCalculation(
        id="mechanical/J-5204",
        name="Design values of sawn lumber by species and grade (NDS)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reads the reference design values of 45 North American species and all their grades, for dimension lumber and for timbers, and applies the factors of the tables for size, flat use, repetitive members and wet service."
        ),
        methods=("NDS Supplement, Tables 4A, 4B and 4D",),
        keywords=("NDS design values table", "lumber species and grade", "Douglas fir-larch No. 2", "southern pine design values", "spruce-pine-fir", "hem-fir", "Fb Ft Fv Fc E Emin", "Table 4A 4B 4D", "NDS Supplement", "锯材设计值", "树种等级", "花旗松", "南方松", "美国木结构", "timber",),
        related=("mechanical/J-5203", "mechanical/J-5205", "mechanical/J-6701", "mechanical/J-6703", "mechanical/J-6709",),
    ),
    PlannedCalculation(
        id="mechanical/J-5205",
        name="Design values of glulam beams by stress class (NDS)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reads the reference design values of the softwood glulam stress classes 16F to 30F for bending about both axes and for axial load, with the factors for volume, flat use and wet service."
        ),
        methods=("NDS Supplement, Table 5A",),
        keywords=("glulam design values", "glulam stress class", "24F-1.8E", "24F-V4", "glulam volume factor", "Table 5A", "NDS Supplement", "ANSI 117", "胶合木设计值", "胶合木强度等级", "体积系数", "美国胶合木", "glulam", "timber",),
        related=("mechanical/J-5203", "mechanical/J-5204", "mechanical/J-6701", "mechanical/J-6706",),
    ),
    PlannedCalculation(
        id="mechanical/J-6106",
        name="Timber beam: smallest depth for bending, shear and deflection (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the smallest depth of a sawn timber beam on two supports that satisfies bending with lateral buckling, shear and deflection, or checks a given depth."
        ),
        methods=("GB 50005-2017, 5.2",),
        keywords=("timber beam design", "sawn timber beam size", "wood beam depth", "beam section selection", "joist size", "木梁设计", "木梁截面选择", "方木梁", "选截面", "挠度控制", "timber", "木结构", "GB 50005",),
        related=("mechanical/J-6101", "mechanical/J-6102", "mechanical/J-6104", "mechanical/J-8503", "mechanical/J-5002",),
    ),
    PlannedCalculation(
        id="mechanical/J-6204",
        name="Timber column: smallest section for axial load and bending (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the smallest square, round or rectangular sawn timber column for a load, with or without bending, from its length and its ends, or checks a given size."
        ),
        methods=("GB 50005-2017, 5.1 and 5.3",),
        keywords=("timber column design", "wood post size", "sawn timber post", "column section selection", "timber beam column", "木柱设计", "木柱截面选择", "圆木柱", "压弯木柱", "长细比", "timber", "木结构", "GB 50005",),
        related=("mechanical/J-6002", "mechanical/J-6003", "mechanical/J-6202", "mechanical/J-6106",),
    ),
    PlannedCalculation(
        id="mechanical/J-6412",
        name="Timber beam: choice of the depth for strength, stability and deflection (EN 1995-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the least depth of a simple timber beam under an even load to Eurocode 5, or checks a given one: bending with lateral buckling, shear, bearing at the support and deflection with creep."
        ),
        methods=("EN 1995-1-1:2004+A1:2008, 6.1, 6.3.3 and 7.2",),
        keywords=("timber beam design eurocode 5", "joist size", "beam depth EN 1995", "C24 beam", "glulam beam design", "lateral torsional buckling timber", "final deflection creep", "木梁设计", "木梁截面选择", "梁高计算", "EN 1995", "Eurocode 5", "timber", "木结构", "欧标",),
        related=("mechanical/J-5101", "mechanical/J-6403", "mechanical/J-6404", "mechanical/J-6407", "mechanical/J-6411",),
    ),
    PlannedCalculation(
        id="mechanical/J-6709",
        name="Wood beam or beam-column: choice of the depth (NDS 2024)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the least depth of a simple wood beam, with or without axial compression, to the NDS, or checks a given one: bending, shear, bearing, buckling, combined stress and deflection."
        ),
        methods=("ANSI/AWC NDS-2024, chapter 3",),
        keywords=("wood beam design NDS", "beam-column wood design", "joist size lumber", "stud design axial and bending", "long-term deflection wood", "美标木梁", "木柱设计", "压弯木构件", "截面选择", "ASD wood design", "NDS 2024", "AWC", "timber", "木结构", "美标",),
        related=("mechanical/J-5203", "mechanical/J-6701", "mechanical/J-6702", "mechanical/J-6703", "mechanical/J-6704",),
    ),
    PlannedCalculation(
        id="mechanical/J-7010",
        name="Bolted timber splice: number of bolts, rows and spacing (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Designs a bolted joint that pulls along the grain, with timber or steel side plates: the fewest bolts, their rows, spacing and end distances, and the net section of the timber."
        ),
        methods=("GB 50005-2017, 6.2",),
        keywords=("bolted timber joint design", "timber splice", "number of bolts", "bolt group", "steel side plate", "螺栓连接设计", "木夹板", "钢夹板", "螺栓数量", "受拉接头", "timber", "木结构", "GB 50005",),
        related=("mechanical/J-7004", "mechanical/J-7005", "mechanical/J-7006", "mechanical/J-7009", "mechanical/J-7014",),
    ),
    PlannedCalculation(
        id="mechanical/J-7107",
        name="Chord splice with toothed plates: choice of the plate size (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the smallest pair of toothed plates for a splice in a truss chord: teeth, tension and bending of the plates, slip in service and the net section of the chord."
        ),
        methods=("GB 50005-2017, 6.3",),
        keywords=("truss plate splice design", "toothed plate size", "nail plate chord splice", "light wood truss joint", "metal plate connector", "齿板设计", "弦杆对接", "齿板尺寸", "轻型木桁架节点", "板齿承载力", "timber", "木结构", "GB 50005",),
        related=("mechanical/J-7101", "mechanical/J-7102", "mechanical/J-7104", "mechanical/J-7105", "mechanical/J-7106",),
    ),
    PlannedCalculation(
        id="mechanical/J-7215",
        name="Bolted or dowelled tension joint: number and layout of the fasteners (EN 1995-1-1)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the fewest bolts or dowels for a timber member in tension along the grain to Eurocode 5, with timber sides, outer steel plates or a slotted-in plate, and checks the net section and block shear."
        ),
        methods=("EN 1995-1-1:2004+A1:2008, 8.2, 8.5, 8.6 and Annex A",),
        keywords=("bolted timber connection eurocode 5", "dowelled joint design", "slotted-in steel plate", "number of bolts timber", "block shear timber", "effective number of bolts", "欧标螺栓连接", "木结构销连接", "内插钢板", "螺栓群设计", "EN 1995", "Eurocode 5", "timber", "木结构", "欧标",),
        related=("mechanical/J-7201", "mechanical/J-7202", "mechanical/J-7206", "mechanical/J-7207", "mechanical/J-7211",),
    ),
    PlannedCalculation(
        id="mechanical/J-7507",
        name="Bolted wood splice in double shear: number and layout of the bolts (NDS 2024)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Finds the fewest bolts for a load along the grain to the NDS, with wood or steel side members: yield limits, group action, spacing for the full design value, net section and tear-out."
        ),
        methods=("ANSI/AWC NDS-2024, 11.3.6, 12.3, 12.5 and Appendix E",),
        keywords=("bolted wood connection design NDS", "number of bolts wood splice", "group action factor", "row tear-out", "steel side plates wood", "double shear bolts", "美标螺栓连接", "木结构螺栓数量", "群栓系数", "撕裂验算", "NDS 2024", "AWC", "timber", "木结构", "美标",),
        related=("mechanical/J-7501", "mechanical/J-7504", "mechanical/J-7506", "mechanical/J-5203", "mechanical/J-7010",),
    ),
    PlannedCalculation(
        id="mechanical/J-8011",
        name="Light timber frame building under wind or earthquake: floors, walls, hold-downs and drift (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Takes the horizontal forces of up to three storeys down through floors and shear walls: shares each storey force among the walls, and checks shear, hold-downs, floor shear and drift for the whole building."
        ),
        methods=("GB 50005-2017, chapter 9",),
        keywords=("light timber frame lateral design", "wood shear wall building", "hold-down force multi-storey", "shear wall drift stack", "轻型木结构抗侧力", "剪力墙成套设计", "抗拔件", "楼盖抗剪", "木结构房屋抗震", "木结构抗风", "GB 50005", "timber", "木结构", "国标",),
        related=("mechanical/J-8002", "mechanical/J-8003", "mechanical/J-8004", "mechanical/J-8005", "mechanical/J-8006", "mechanical/J-8007", "mechanical/J-9102",),
    ),
    PlannedCalculation(
        id="mechanical/J-8105",
        name="Light timber roof truss: forces, members, bearing and deflection (JGJ/T 265)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Analyses a pitched roof truss of dimension lumber as a frame with continuous chords and hinged webs, for full load and load on one half, and checks chords, webs, bearing and deflection."
        ),
        methods=("JGJ/T 265-2012, chapters 5 and 6",),
        keywords=("light wood truss design", "fink truss analysis", "howe truss timber", "king post truss", "roof truss member forces", "轻型木桁架", "齿板桁架", "屋架内力", "芬克桁架", "JGJ/T 265", "规格材桁架", "GB 50005", "timber", "木结构", "国标",),
        related=("mechanical/J-8101", "mechanical/J-8103", "mechanical/J-8104", "mechanical/J-6201", "mechanical/J-6202", "mechanical/J-7101", "mechanical/J-7107",),
    ),
    PlannedCalculation(
        id="mechanical/J-8307",
        name="Floor of cross-laminated timber: all checks and the longest span (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Checks a simply supported floor or roof panel of cross-laminated timber for bending, rolling shear and deflection, with the permanent load alone as a second case, and gives the longest span of the layup."
        ),
        methods=("GB 50005-2017, Annex G and 8.0.3",),
        keywords=("CLT floor design", "cross-laminated timber slab span", "CLT panel longest span", "CLT 楼板", "正交胶合木楼板", "正交胶合木跨度", "滚剪", "GB 50005 附录 G", "mass timber floor", "GB 50005", "timber", "木结构", "国标",),
        related=("mechanical/J-8301", "mechanical/J-8302", "mechanical/J-8303", "mechanical/J-5002",),
    ),
    PlannedCalculation(
        id="mechanical/J-8503",
        name="Largest span of a timber joist or beam for a floor load (GB 50005)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Largest span of a joist with one span for given floor loads, spacing and section, from bending, shear and the limit of the deflection."
        ),
        methods=("GB 50005-2017, 5.2",),
        keywords=("joist span", "maximum span timber joist", "floor joist span table", "allowable span", "joist spacing", "木搁栅跨度", "搁栅最大跨度", "楼盖搁栅", "搁栅间距", "允许跨度", "timber", "木结构", "GB 50005",),
        related=("mechanical/J-6106", "mechanical/J-9201", "mechanical/J-6104", "mechanical/J-5002",),
    ),
    PlannedCalculation(
        id="mechanical/Y-2504",
        name="Hobbing force, torque and power from the generated chips",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cutting force, torque and power when a spur gear is hobbed in one cut: every chip of the generating motion is worked out from the profile of the hob, with the peak and the mean over one turn of the hob."
        ),
        methods=("Generating chips of a rack hob in a spur gear gap (own derivation)",),
        keywords=("hobbing force", "hobbing power", "hob torque", "gear hobbing", "generating motion", "chip thickness hobbing", "滚齿切削力", "滚齿功率", "滚刀扭矩", "展成法", "滚齿切屑",),
        related=("mechanical/Y-2501", "mechanical/Y-2503", "mechanical/Y-1201", "mechanical/Y-1203",),
    ),
    PlannedCalculation(
        id="mechanical/Y-3404",
        name="Plasma cutting parameters from a cut chart (45 to 105 A)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cutting speed, arc voltage, kerf width, pierce height and pierce delay for air plasma cutting of mild steel, stainless steel and aluminium at 45 to 105 A, from the cut charts of a maker, with the cutting time of a contour."
        ),
        methods=("Hypertherm cut charts guide 810500MU rev. 4 (2024)",),
        keywords=("plasma cut chart", "plasma cutting speed", "kerf width", "pierce delay", "arc voltage", "Powermax", "等离子切割参数表", "等离子切割速度", "割缝宽度", "穿孔时间", "弧压",),
        related=("mechanical/Y-3401", "mechanical/Y-3402",),
    ),
    PlannedCalculation(
        id="mechanical/Y-9306",
        name="Single sampling plan for a lot by AQL (MIL-STD-105E)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Sample size, acceptance and rejection number for a lot from the inspection level, the AQL and normal, tightened or reduced inspection after MIL-STD-105E, whose tables GB/T 2828.1 and ISO 2859-1 grew out of, with the chance of acceptance and the limiting quality of the plan."
        ),
        methods=("MIL-STD-105E",),
        keywords=("AQL", "sampling plan", "acceptance sampling", "MIL-STD-105E", "ISO 2859-1", "GB/T 2828.1", "sample size code letter", "抽样方案", "抽样检验", "接收质量限", "样本量字码", "验收抽样",),
        related=("mechanical/Y-9301", "mechanical/Y-9305",),
    ),
    PlannedCalculation(
        id="mechanical/X-2109",
        name="Dividing wall column (Petlyuk): least vapour, split of liquid and vapour at the wall, and energy saved",
        tier="cloud",
        availability="hosted",
        summary=(
            "Least vapour of one column that makes three products, for up to ten components, how liquid and vapour divide on both sides of the wall, and the saving against two ordinary columns."
        ),
        methods=("Minimum vapour diagram of a Petlyuk column",),
        keywords=("dividing wall column", "divided wall column", "Petlyuk column", "fully thermally coupled column", "Vmin diagram", "minimum energy mountain", "prefractionator preferred split", "three product column", "隔壁塔", "分隔壁精馏塔", "热耦合精馏", "Petlyuk 塔 最小汽量", "隔壁塔 节能",),
        related=("mechanical/X-2102", "mechanical/X-2110", "mechanical/X-7108", "mechanical/X-2107",),
    ),
    PlannedCalculation(
        id="mechanical/X-2305",
        name="Extractive distillation: least solvent, smallest and largest reflux ratio",
        tier="cloud",
        availability="hosted",
        summary=(
            "How much of a heavy solvent an extractive column needs at least to split an azeotrope, and between which reflux ratios it works. Too much reflux spoils the product as well as too little."
        ),
        methods=("Pinches of the extractive section",),
        keywords=("extractive distillation minimum solvent", "extractive distillation reflux range", "maximum reflux ratio", "minimum entrainer flow", "entrainer to feed ratio", "extractive column design limits", "萃取精馏 最小溶剂量", "萃取精馏 回流比 范围", "最大回流比", "溶剂比 萃取精馏", "萃取精馏塔 操作范围",),
        related=("mechanical/X-2304", "mechanical/X-2306", "mechanical/X-2107", "mechanical/X-1213",),
    ),
    PlannedCalculation(
        id="mechanical/X-3009",
        name="Valve tray: performance diagram and operating range (F1 valves)",
        tier="cloud",
        availability="hosted",
        summary=(
            "The five limits of a tray with heavy F1 valves: entrainment, filling of the downcomer, too much liquid, weeping and too little liquid. With points to draw the diagram, the operating range and its limits."
        ),
        methods=("Hydraulic limits of a tray with F1 valves",),
        keywords=("valve tray performance diagram", "F1 valve tray operating range", "float valve tray hydraulics", "valve tray turndown", "valve tray downcomer flooding", "浮阀塔板 负荷性能图", "浮阀塔 操作弹性", "F1 型浮阀 水力学计算", "浮阀塔板 压降", "雾沫夹带线 液泛线 漏液线",),
        related=("mechanical/S-4008", "mechanical/S-4009", "mechanical/X-3306", "mechanical/S-4001",),
    ),
    PlannedCalculation(
        id="mechanical/H-5016",
        name="Properties and conductivity of insulation materials (GB 50264)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Thermal conductivity at the mean temperature, density, highest and recommended service temperature and least compressive strength of 49 insulation products for hot and cold equipment and pipe, from annex A of GB 50264-2013, with a check of the temperature of the pipe."
        ),
        methods=("GB 50264-2013, annex A and clauses 5.8.3, 5.8.5 and 6.2.4",),
        keywords=("insulation material conductivity equation", "thermal conductivity of rock wool at temperature", "calcium silicate conductivity", "glass wool conductivity equation", "aluminium silicate blanket conductivity", "foam glass conductivity low temperature", "polyurethane foam conductivity equation", "GB 50264 annex A", "recommended service temperature of insulation", "绝热材料性能", "绝热材料导热系数方程", "岩棉导热系数", "硅酸钙导热系数", "玻璃棉导热系数", "硅酸铝棉导热系数", "泡沫玻璃导热系数", "橡塑导热系数", "推荐使用温度", "GB 50264 附录A",),
        related=("mechanical/H-5001", "mechanical/H-5003", "mechanical/H-5106", "mechanical/H-5012",),
    ),
    PlannedCalculation(
        id="mechanical/H-5017",
        name="Air temperature, humidity, wind and dew point of Chinese cities for insulation design (GB 50264)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Design values of the air for the insulation of outdoor pipe and equipment in 79 Chinese cities from annex C of GB 50264-2013: temperatures for economic thickness, burn protection, condensation and freezing, humidity, wind, and the dew point."
        ),
        methods=("GB 50264-2013, annex C and clauses 5.8.2, 5.8.4 and 5.9.1",),
        keywords=("design ambient temperature for insulation", "climate data Chinese cities insulation", "dew point table", "dew point ambient temperature humidity China", "annual mean temperature city insulation thickness", "GB 50264 annex C", "各地环境温度", "环境温度相对湿度露点", "城市年平均温度", "露点查询", "防结露环境温度", "冬季极端最低温度平均值", "保温设计气象参数", "GB 50264 附录C",),
        related=("mechanical/H-5005", "mechanical/H-5001", "mechanical/H-5012", "mechanical/H-5013",),
    ),
    PlannedCalculation(
        id="mechanical/H-5018",
        name="Permitted heat loss of insulated pipe and equipment and check (GB 50264)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Highest permitted heat loss per square metre of the outer face of the insulation, for operation all year or seasonal operation, from annex B of GB 50264-2013, with a check of a calculated or measured heat loss."
        ),
        methods=("GB 50264-2013, annex B and clause 5.3.3",),
        keywords=("permitted heat loss insulation", "maximum allowable heat loss", "insulation heat loss limit GB", "heat loss compliance check pipe", "GB 50264 annex B", "最大允许热损失量", "允许热损失", "保温限额", "散热损失达标判定", "季节运行热损失", "常年运行热损失", "GB 50264 附录B",),
        related=("mechanical/H-5003", "mechanical/H-5012", "mechanical/H-5011",),
    ),
    PlannedCalculation(
        id="mechanical/H-7406",
        name="Cold store walls, roofs and floors: thermal resistance and insulation (GB 50072)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Total thermal resistance that GB 50072-2021 asks for in outer walls, roofs, ceilings, partitions, floors and ground floors of cold stores, and the thickness of insulation that gives it, with the corrections for the temperature difference and the conductivity."
        ),
        methods=("GB 50072-2021, clauses 4.3.3 to 4.3.14",),
        keywords=("cold store insulation thickness", "cold storage wall thermal resistance", "freezer room insulation", "cold room floor insulation", "refrigerated warehouse insulation", "GB 50072 cold store", "冷库隔热层厚度", "冷库围护结构热阻", "冷库总热阻", "冷库地面热阻", "冷间外墙", "冷间隔墙", "冷库保温隔热", "冷库设计标准 GB 50072",),
        related=("mechanical/H-7001", "mechanical/H-5202", "mechanical/N-8506", "mechanical/H-7008",),
    ),
    PlannedCalculation(
        id="mechanical/N-1005",
        name="Outdoor air design parameters of a Chinese station from annex A of GB 50736",
        tier="cloud",
        availability="hosted",
        summary=(
            "Reports the outdoor air design parameters that annex A of GB 50736-2012 prints for one of its 294 stations: the heating, ventilation and air-conditioning temperatures, the humidities, the wind, the atmospheric pressures, the heating period and the extremes."
        ),
        methods=("GB 50736-2012 Design code for heating ventilation and air conditioning of civil buildings, Annex A, outdoor air design parameters of the main cities, and table 19 of its commentary", ),
        keywords=("outdoor design temperature", "GB 50736 annex A", "heating design temperature", "summer wet bulb temperature", "atmospheric pressure of a city", "heating period days", "室外空气计算参数", "供暖室外计算温度", "夏季空调室外计算湿球温度", "大气压力", "最多风向", "供暖期天数", ),
        related=("mechanical/N-1001", "mechanical/N-1006", "mechanical/N-8010", ),
    ),
    PlannedCalculation(
        id="mechanical/N-1006",
        name="Solar irradiance and the part through standard glass from annexes C and D of GB 50736",
        tier="cloud",
        availability="hosted",
        summary=(
            "Total solar irradiance on a wall of a given orientation, from annex C of GB 50736, and the direct and diffuse parts that reach the room through standard 3 mm window glass, from annex D, read for a northern latitude, an atmospheric transparency grade, an hour of local solar time and an orientation, with the day total of the annex C column."
        ),
        methods=("GB 50736-2012 Design code for heating ventilation and air conditioning of civil buildings, Annex C, tables C-1 to C-7, total solar irradiance, and annex D, tables D-1 to D-7, irradiance through standard glass", ),
        keywords=("solar irradiance table", "GB 50736 annex C", "GB 50736 annex D", "irradiance through standard glass", "transparency grade", "太阳总辐射照度", "透过标准玻璃的太阳辐射照度", "大气透明度等级", "太阳辐射照度表", "朝向辐射照度", ),
        related=("mechanical/N-1005", "mechanical/N-2105", ),
    ),
    PlannedCalculation(
        id="mechanical/N-1202",
        name="Minimum fresh air of a room from the tables of GB 50736",
        tier="cloud",
        availability="hosted",
        summary=(
            "Minimum fresh air the four tables of clause 3.0.6 of GB 50736 ask for: the rate a person needs in an office, a guest room or a lobby, the air changes of a dwelling by the floor area each person has, the air changes of the rooms of a hospital, and the rate a person needs in a densely occupied building at its occupant density, with the flow the room then needs."
        ),
        methods=("GB 50736-2012 Design code for heating ventilation and air conditioning of civil buildings, Clause 3.0.6 with tables 3.0.6-1 to 3.0.6-4", ),
        keywords=("minimum fresh air table", "GB 50736 clause 3.0.6", "outdoor air per person", "air changes dwelling", "hospital air changes", "densely occupied building", "最小新风量表", "人均新风量", "高密人群建筑", "换气次数", "新风量取值", ),
        related=("mechanical/N-1201", "mechanical/N-1203", "mechanical/N-1207", "mechanical/N-3201", ),
    ),
    PlannedCalculation(
        id="mechanical/N-2105",
        name="Hourly cooling load of a room from the tables of annex H of GB 50736",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cooling-load temperature of an outside wall, a roof and a window, the solar cooling-load coefficient of the glass and the coefficients for people, lighting and equipment, read from the tables of annex H of GB 50736 for a city and an hour of the day, and the hourly cooling load each of them gives."
        ),
        methods=("GB 50736-2012 Design code for heating ventilation and air conditioning of civil buildings, Annex H, tables H.0.1-1 to H.0.1-6, H.0.2, H.0.3, H.0.4 and H.0.5-1 to H.0.5-3", ),
        keywords=("cooling load temperature table", "GB 50736 annex H", "solar cooling load coefficient", "hourly cooling load", "cooling load coefficient", "冷负荷计算温度", "冷负荷系数", "逐时冷负荷", "太阳辐射冷负荷系数", "外墙屋面冷负荷", ),
        related=("mechanical/N-2101", "mechanical/N-2104", "mechanical/N-2106", ),
    ),
    PlannedCalculation(
        id="mechanical/N-4103",
        name="Smoke exhaust a space needs, from the tables of GB 51251",
        tier="cloud",
        availability="hosted",
        summary=(
            "The two tables of GB 51251 that a smoke exhaust design is read off: annex A, which gives the temperature rise of the smoke layer and the volume flow for nine fire sizes against the mass flow of the plume, and table 4.6.3, which gives the smallest exhaust of a smoke zone higher than 6 m by what the space is used for and whether it has sprinklers, with the air speed at the natural vent and the vent area that follows."
        ),
        methods=("GB 51251-2017 Technical standard for smoke management systems in buildings, Table 4.6.3 and annex A, with clauses 4.6.3, 4.6.12 and 4.6.13", ),
        keywords=("smoke exhaust table", "GB 51251 annex A", "table 4.6.3", "smoke layer temperature rise", "natural smoke vent area", "排烟量表", "机械排烟量", "烟层温升", "自然排烟窗面积", "防烟分区排烟量", ),
        related=("mechanical/N-4101", "mechanical/N-4102", "mechanical/N-4104", "mechanical/N-4105", ),
    ),
    PlannedCalculation(
        id="mechanical/N-4202",
        name="Pressurisation air flow of a stair or a lobby, from table 3.4.2 of GB 51251",
        tier="cloud",
        availability="hosted",
        summary=(
            "Air flow the four tables of clause 3.4.2 of GB 51251 give a pressurised stair, lobby or fire lift lobby by the height the system carries, with the 0.75 of a single-leaf door, the 1.2 of clause 3.4.1 that turns the calculated flow into the design flow, and the larger of the table and the calculated flow that the clause asks for."
        ),
        methods=("GB 51251-2017 Technical standard for smoke management systems in buildings, Clauses 3.4.1 and 3.4.2 with tables 3.4.2-1 to 3.4.2-4", ),
        keywords=("pressurisation air flow table", "GB 51251 table 3.4.2", "stair pressurisation", "fire lift lobby", "smoke-proof stair", "加压送风量表", "防烟楼梯间", "前室加压送风", "消防电梯前室", "系统负担高度", ),
        related=("mechanical/N-4001", "mechanical/N-4002", "mechanical/N-4003", "mechanical/N-4201", ),
    ),
    PlannedCalculation(
        id="mechanical/N-7007",
        name="Floor heat output of a concrete-filled radiant floor, from annex B of JGJ 142",
        tier="cloud",
        availability="hosted",
        summary=(
            "Upward heat output and downward heat loss of a concrete-filled hot-water radiant floor, read from the nineteen tables of annex B of JGJ 142 by insulation layer, pipe material, surface layer, mean water temperature, room air temperature and pipe spacing, with linear interpolation between the printed values."
        ),
        methods=("JGJ 142-2012 Technical specification for radiant heating and cooling, Annex B, tables B.1.1-1 to B.1.3-4 and B.2.1-1 to B.2.2-4", ),
        keywords=("radiant floor heat output table", "JGJ 142 annex B", "floor heating output", "downward heat loss", "pipe spacing", "地面散热量表", "低温热水地面辐射供暖", "向上供热量", "向下传热量", "加热管间距", ),
        related=("mechanical/N-7004", "mechanical/N-7006", "mechanical/N-7008", ),
    ),
    PlannedCalculation(
        id="mechanical/N-8010",
        name="Saturation properties of a refrigerant at a temperature or a pressure",
        tier="cloud",
        availability="hosted",
        summary=(
            "Saturation pressure, densities, enthalpies, entropies and specific heats of twelve common refrigerants, read at a saturation temperature or at a saturation pressure from a table generated with the published reference equation of state of each fluid."
        ),
        methods=("CoolProp 8.1.0, reference equations of state of the refrigerants, Pure and pseudo-pure fluid properties, saturation states", ),
        keywords=("refrigerant saturation table", "saturation pressure of a refrigerant", "latent heat of a refrigerant", "refrigerant property table", "temperature glide", "制冷剂饱和性质", "制冷剂物性表", "饱和压力", "汽化潜热", "温度滑移", ),
        related=("mechanical/N-8001", "mechanical/N-8002", "mechanical/N-8006", ),
    ),
)  # fmt: skip

for _entry in _PLANNED:
    register_planned(_entry)
