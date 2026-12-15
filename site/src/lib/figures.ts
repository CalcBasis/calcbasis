/**
 * Which base drawing each calculation shows, and which symbol goes in each of its label slots.
 * Every label must be a symbol of that calculation's inputs or outputs: the build fails
 * otherwise (see symbolsOf in CalcPage.astro). Calculations without an entry have no figure:
 * a figure is added wherever it helps to see what a symbol measures, not for the sake of having one.
 */
export type FigureName = 'bolted-joint' | 'thread-profile' | 'fillet-section' | 'weld-group' | 'lap-shear' | 'hole-pattern'
  | 'fillet-stress' | 'butt-weld' | 'intermittent-weld' | 'built-up-beam' | 'circular-weld' | 'skewed-fillet' | 'pjp-groove' | 'flare-groove' | 'plug-weld' | 'weld-arc' | 'groove-prep' | 'sn-curve' | 'toe-crack' | 'arc-travel';
export interface FigureSpec { figure: FigureName; title: string; labels: Record<string, string>; caption: string; cone?: boolean }

const SN = 'The resistance curve of a welded detail on logarithmic axes. ';
const joint = 'Section through the joint. Symbols match the input and output tables.';
export const FIGURES: Record<string, FigureSpec> = {
  'mechanical/B-01': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'd', pitch_dia: 'd_2', minor: 'd_1', P: 'P' },
    caption: 'Half section of the external thread with the basic profile. Diameters are measured across the thread axis. The stress area uses the mean of the pitch diameter and the root diameter, which lies slightly inside the basic minor diameter shown.',
  },
  'mechanical/B-15': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'D', pitch_dia: 'D_2', minor: 'D_1', P: 'P' },
    caption: 'Half section of the thread with the basic profile. Diameters are measured across the thread axis. The pitch is one inch divided by the number of threads per inch.',
  },
  'mechanical/B-02-long': {
    figure: 'bolted-joint', title: 'Geometry, friction surfaces and loads',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', mu_th: 'μ_th', mu_b: 'μ_b', T: 'T', F: 'F' },
    caption: 'Geometry, the two friction surfaces, tightening torque and preload. Symbols match the input table.',
  },
  'mechanical/B-02-short': {
    figure: 'bolted-joint', title: 'Tightening torque and preload',
    labels: { d: 'd', T: 'T', F: 'F' },
    caption: 'The short form lumps thread geometry and both friction surfaces into the nut factor K, so only the nominal diameter, the torque and the preload appear.',
  },
  'mechanical/B-03': {
    figure: 'bolted-joint', title: 'Geometry and tightening torque',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', T: 'T' },
    caption: 'Same geometry as the long-form torque calculation. Friction in the thread and under the head each vary between a minimum and a maximum, which is what spreads the preload.',
  },
  'mechanical/B-16': {
    figure: 'bolted-joint', title: 'Bolt during tightening',
    labels: { d: 'd', P: 'P', mu_th: 'μ_G', F: 'F_M' },
    caption: 'While the nut is turned the bolt carries the preload and, through thread friction, part of the tightening torque. ' + joint,
  },
  'mechanical/B-17': {
    figure: 'bolted-joint', title: 'Bearing surface under the head',
    labels: { d_w: 'd_w', d_h: 'd_h', F: 'F' },
    caption: 'The bolt force is carried by the ring between the hole and the outside of the head or nut bearing face.',
  },
  'mechanical/B-04': {
    figure: 'bolted-joint', title: 'Pressure cones in the clamped parts', cone: true,
    labels: { d: 'd', d_w: 'd_w', d_h: 'd_h' },
    caption: 'The clamped parts are compressed inside two cones that start at the bearing faces and meet at mid-grip (shaded). The bolt and these cones act as two springs side by side, which is what splits an external load between them.',
  },
  'mechanical/B-12': {
    figure: 'lap-shear', title: 'Bolt in a lap joint',
    labels: { F: 'F', d: 'd', t: 't' },
    caption: 'One shear plane is shown. The bolt is sheared at the plane between the plates and bears on the hole wall over the plate thickness.',
  },
  'mechanical/B-21': {
    figure: 'hole-pattern', title: 'Plate end, seen from above',
    labels: { e1: 'e_1', e2: 'e_2', p1: 'p_1', p2: 'p_2', d0: 'd_0', F: 'F_v,Ed' },
    caption: 'Distances with index 1 run along the load, those with index 2 across it. The plate continues to the left.',
  },
  'mechanical/W-01': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'z', leg2: 'z_2', throat: 'a' },
    caption: 'The throat is the height of the largest triangle that fits inside the weld, measured from the root to the weld face. Equal legs are drawn; with unequal legs the throat is still the perpendicular from the root to the face.',
  },
  'mechanical/W-10': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { throat: 'a' },
    caption: 'The resistance is based on the throat thickness, measured from the root to the weld face.',
  },
  'mechanical/W-12': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { throat: 'a' },
    caption: 'The length rules are multiples of the throat thickness, measured from the root to the weld face. Weld length runs into the page.',
  },
  'mechanical/W-11': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'w' },
    caption: 'AISC and AWS size a fillet weld by its leg. The effective throat of an equal-leg fillet is 0.707 times the leg.',
  },
  'mechanical/W-02': {
    figure: 'weld-group', title: 'Weld group as lines',
    labels: { xbar: 'x̄', ybar: 'ȳ', rmax: 'r_max' },
    caption: 'Example of a C-shaped group. Each weld is a line between two points in the x–y plane; the properties are taken about the centroid of all lines.',
  },
  'mechanical/W-03': {
    figure: 'weld-group', title: 'Weld group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'Example of a C-shaped group. Forces act at the load point and are moved to the centroid of the group, which adds moments. Forces along z and moments about x and y act out of the page and are not drawn.',
  },
  'mechanical/W-06': {
    figure: 'weld-group', title: 'Weld group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'Example of a C-shaped group. Forces act at the load point and are moved to the centroid of the group, which adds moments. Forces along z and moments about x and y act out of the page and are not drawn.',
  },
  'mechanical/W-04': {
    figure: 'fillet-stress', title: 'Stress components on the throat plane',
    labels: { sigma_perp: 'σ_⊥', tau_perp: 'τ_⊥', tau_par: 'τ_∥' },
    caption: 'The throat plane runs from the root to the weld face (dashed in the section) and is drawn out on the right. The directional method checks the normal stress across this plane and the two shear stresses in it: one across the weld axis, one along it.',
  },
  'mechanical/W-27': {
    figure: 'fillet-stress', title: 'Stress components on the throat plane',
    labels: { sigma_perp: 'σ_⊥', tau_perp: 'τ_⊥', tau_par: 'τ_∥' },
    caption: 'The throat plane runs from the root to the weld face (dashed in the section) and is drawn out on the right. The check uses the normal stress across this plane and the two shear stresses in it.',
  },
  'mechanical/W-05': {
    figure: 'butt-weld', title: 'Butt weld and loads',
    labels: { t: 't', L: 'L', N: 'N', V: 'V', M: 'M' },
    caption: 'Front view of the joint with the weld length running up the page, and a section strip showing the thickness. The normal force acts across the weld, the shear force along it, and the moment bends the joint in the plane of the plates.',
  },
  'mechanical/W-24': {
    figure: 'butt-weld', title: 'Butt weld and loads',
    labels: { t: 't', L: 'l', N: 'N', V: 'V', M: 'M' },
    caption: 'Front view of the joint with the weld length running up the page, and a section strip showing the thickness. Without run-off tabs the calculation shortens the weld length at both ends.',
  },
  'mechanical/W-13': {
    figure: 'pjp-groove', title: 'Partial-penetration groove weld',
    labels: { S: 'S', E: 'E', t: 't' },
    caption: 'A single-bevel or V groove of depth S is filled, and the root below it stays unwelded. The effective throat is the groove depth, less a deduction for some processes and groove angles.',
  },
  'mechanical/W-14': {
    figure: 'arc-travel', title: 'Arc moving along the plate',
    labels: { v: 'v', d: 'd', Q: 'Q' },
    caption: 'The heat input is the arc power that reaches the plate divided by the travel speed. A slower travel or a higher current puts more heat into each millimetre of weld, and a thick plate carries it away faster.',
  },
  'mechanical/W-15': {
    figure: 'groove-prep', title: 'Single-V butt joint preparation',
    labels: { t: 't', g: 'g', alpha: 'α', c: 'c' },
    caption: 'The single-V butt joint is shown as an example; the weld metal fills the dashed outline. Other joint types use the same symbols for thickness, gap, included angle and root face. A fillet weld is sized by its leg instead.',
  },
  'mechanical/W-16': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'h_f' },
    caption: 'GB 50017 sizes a fillet weld by its leg. The effective throat is 0.7 times the leg; the weld length runs into the page.',
  },
  'mechanical/W-17': {
    figure: 'circular-weld', title: 'Round bar welded all round',
    labels: { d: 'd', a: 'a', F: 'F', V: 'V', M: 'M', T: 'T' },
    caption: 'The weld is a circle of diameter d treated as a line. Axial force and shear spread evenly round it, bending is carried by the section modulus of the circle and torsion by its polar modulus.',
  },
  'mechanical/W-18': {
    figure: 'built-up-beam', title: 'Welded I-section in shear',
    labels: { V: 'V', Q: 'Q', a: 'a', q: 'q' },
    caption: 'The welds between flange and web carry the shear flow at that level. Q is the first moment of the part outside the welds (the shaded flange) about the neutral axis.',
  },
  'mechanical/W-19': {
    figure: 'skewed-fillet', title: 'Fillet weld in a skewed T-joint',
    labels: { Psi: 'Ψ', w: 'w', a: 'a' },
    caption: 'The obtuse side is shown. As the dihedral angle opens beyond 90°, the same leg gives a smaller throat; on the acute side the root cannot be fully reached, which is what the Z loss allows for.',
  },
  'mechanical/W-20': {
    figure: 'plug-weld', title: 'Plug and slot welds in a lap joint',
    labels: { d: 'd', b: 'b', L: 'L', V: 'V' },
    caption: 'Seen from above. The hole or slot in the upper plate is filled with weld metal; the shear area is the area of the hole or slot on the faying surface.',
  },
  'mechanical/W-21': {
    figure: 'intermittent-weld', title: 'Intermittent fillet weld',
    labels: { l: 'l', p: 'p', q: 'q' },
    caption: 'Segments of length l repeat at pitch p, measured from the start of one segment to the start of the next. The segments together must carry the force per unit length that acts along the joint.',
  },
  'mechanical/W-25': {
    figure: 'flare-groove', title: 'Flare-bevel groove weld',
    labels: { R: 'R', E: 'E' },
    caption: 'The flare-bevel case is shown: one rounded part against a flat one. The effective throat of a weld filled flush is a fraction of the radius that depends on the welding process. A flare-V groove has a rounded part on both sides.',
  },
  'mechanical/W-26': {
    figure: 'weld-arc', title: 'Weld along a circular arc',
    labels: { r: 'r', th1: 'θ_1', th2: 'θ_2', L: 'L' },
    caption: 'Angles are measured from the x axis, anticlockwise. The properties are those of the arc as a line, for use in a weld group.',
  },
  'mechanical/W-08': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'The FAT class is the stress range the detail survives for two million cycles; the applied stress range is read across to the curve and down to the number of cycles allowed.',
  },
  'mechanical/W-09': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { fat: 'FAT' },
    caption: SN + 'Each block of the load spectrum is compared with the cycles the curve allows at its stress range, and the fractions are added up to the damage sum.',
  },
  'mechanical/W-23': {
    figure: 'sn-curve', title: 'What the FAT class means',
    labels: { fat: 'FAT', m: 'm' },
    caption: SN + 'The FAT class is the stress range the detail survives for two million cycles, and m is the slope of the falling part of the curve.',
  },
  'mechanical/W-31': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ_hs', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'The structural hot-spot stress range at the weld toe is read across to the curve of the hot-spot FAT class and down to the number of cycles allowed.',
  },
  'mechanical/W-32': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { fat: 'Δ σ_C', n: 'N_R' },
    caption: SN + 'The detail category is the stress range the detail survives for two million cycles. Below the constant-amplitude limit the curve flattens, and below the cut-off limit cycles do no damage.',
  },
  'mechanical/W-33': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'Misalignment raises the stress range that is read into the curve; a favourable stress ratio raises the curve itself.',
  },
  'mechanical/W-34': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ_k', n: 'N_allow' },
    caption: SN + 'The effective notch stress range, computed with a reference radius at the weld toe or root, is read into a single curve for the material.',
  },
  'mechanical/W-35': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'Post-weld improvement of the weld toe raises the curve; the check then reads the applied stress range into the improved curve.',
  },
  'mechanical/W-36': {
    figure: 'sn-curve', title: 'Allowable stress range against cycles',
    labels: { stress: 'f_SR', n: 'N', threshold: 'F_TH' },
    caption: SN + 'Each stress category has its own curve. Below the threshold stress range the detail has unlimited life.',
  },
  'mechanical/W-38': {
    figure: 'toe-crack', title: 'Crack growing through the thickness',
    labels: { a_i: 'a_i', a_f: 'a_f', stress: 'Δ σ' },
    caption: 'The crack grows from its initial depth to its final depth under the varying stress. The life is the number of cycles this takes, found by integrating the Paris law over the crack depth.',
  },
  'mechanical/W-39': {
    figure: 'toe-crack', title: 'Crack growing from a weld toe',
    labels: { a_i: 'a_i', a_f: 'a_f', B: 'B', L: 'L', stress: 'Δ σ_m' },
    caption: 'The crack starts at the weld toe, where the attachment concentrates the stress. The factor M_k raises the stress intensity while the crack is shallow and fades as it grows deeper.',
  },
};
