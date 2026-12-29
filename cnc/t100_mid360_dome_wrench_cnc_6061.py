import math
from build123d import *

# ==============================================================================
# Quanzhou CNC (gy2025.com / 6.8起打样 / Ai-2产线) 6061-T6 Aluminum Edition
# Smooth Ø51.25 mm Collet Bore (Zero micro-teeth, Ø4/Ø6 fast roughing, 0 NG!)
# M4 Split-Clamp Wrench for DJI Agras T100 / Livox Mid-360 Locking Ring
# ==============================================================================

PLATE_THICK = 10.000      # mm, exact Quanzhou 6061 standard plate thickness
TOP_LIP_H = 4.50          # mm, top locating bridge (Z=0..4.50)
SKIRT_H = 5.50            # mm, gripping bore depth (Z=4.50..10.00 -> 0.98mm bottom gap)

DOME_CLEAR_R = 23.50      # mm (Ø47.00 mm dome through-bore, 1.5mm clear around Ø44 dome)
BORE_R = 25.625           # mm (Ø51.25 mm smooth bore: works bare or w/ 0.13mm PVC tape)
COLLAR_OR = 30.00         # mm (Ø60.00 mm main collar outer dia)

# -X elastic flexure hinge for 6061-T6 (E=69 GPa):
#   Inner wall is EXACTLY concentric at R=BORE_R (Z=0..10, ZERO crescent sliver!)
#   Outer wall has R=16.0 concave scallop tangent at X=-(BORE_R + HINGE_WALL).
HINGE_WALL = 2.60         # mm minimum radial wall at -X hinge center
HINGE_CUT_R = 16.0        # mm smooth external concave scallop
HINGE_CUT_X = -(BORE_R + HINGE_WALL + HINGE_CUT_R)  # -44.225 mm

# +X M4 split clamp ears
SPLIT_GAP = 4.50          # mm (Ø4 endmill clean pass through 10mm plate)
EAR_THICK_Y = 6.50        # mm per ear
EAR_HALF_Y = SPLIT_GAP / 2.0 + EAR_THICK_Y          # 8.75 mm (total ear span 17.50 mm)
EAR_X_END = 44.50         # mm outer tip of ears

# Single-side M4 through-hole (axis along Y, drilled from -Y face only)
BOLT_X = 37.50            # mm (7.5mm outside collar wall, 7.0mm to ear tip)
BOLT_Z = PLATE_THICK / 2.0  # 5.00 mm centered
M4_THRU_R = 2.20          # mm (Ø4.40 mm — avoids M4=3.30 / M5=4.20 / M6=5.00 pilots)

# Compact symmetric dual handles along +/-Y (136 mm total span)
HANDLE_HALF_SPAN = 68.0   # mm (136.0 mm tip-to-tip)
HANDLE_W = 14.0           # mm width along X
HANG_HOLE_R = 3.10        # mm (Ø6.20 mm — avoids M6=5.00 / M8=6.80 pilots)


def build_outer_contour_face():
    with BuildSketch(Plane.XY) as sk:
        Circle(COLLAR_OR)
        SlotOverall(HANDLE_HALF_SPAN * 2.0, HANDLE_W, rotation=90)
        with Locations((EAR_X_END / 2.0 + 7.0, 0.0)):
            Rectangle(EAR_X_END - 14.0, EAR_HALF_Y * 2.0)

        outer_tips = [v for v in sk.vertices() if v.X > EAR_X_END - 1.0]
        if outer_tips:
            fillet(outer_tips, radius=3.5)

        handle_junc = [
            v for v in sk.vertices()
            if abs(v.X) > HANDLE_W / 2.0 - 1.5 and abs(v.X) < HANDLE_W / 2.0 + 1.5
            and abs(v.Y) > 20.0 and abs(v.Y) < 35.0
        ]
        if handle_junc:
            fillet(handle_junc, radius=6.0)

        ear_junc = [
            v for v in sk.vertices()
            if 22.0 < v.X < 32.0 and abs(v.Y) > EAR_HALF_Y - 1.5 and abs(v.Y) < EAR_HALF_Y + 1.5
        ]
        if ear_junc:
            fillet(ear_junc, radius=4.0)

        with Locations((HINGE_CUT_X, 0.0)):
            Circle(HINGE_CUT_R, mode=Mode.SUBTRACT)

        scallop_verts = [
            v for v in sk.vertices()
            if v.X < -24.0 and abs(v.Y) > 4.0 and abs(v.Y) < 18.0
        ]
        if scallop_verts:
            fillet(scallop_verts, radius=3.5)
    return sk.sketch


def build_top_lip_bore_face():
    # Ø47.00 mm dome bore + concentric R=BORE_R -X hinge sector (slanted 158->144 deg)
    with BuildSketch(Plane.XY) as sk:
        Circle(DOME_CLEAR_R)
        a_out_1 = math.radians(180.0 - 22.0)
        a_out_2 = math.radians(180.0 + 22.0)
        a_in_1 = math.radians(180.0 - 36.0)
        a_in_2 = math.radians(180.0 + 36.0)
        p_out_1 = (BORE_R * math.cos(a_out_1), BORE_R * math.sin(a_out_1))
        p_mid = (-BORE_R, 0.0)
        p_out_2 = (BORE_R * math.cos(a_out_2), BORE_R * math.sin(a_out_2))
        p_in_1 = ((DOME_CLEAR_R - 1.0) * math.cos(a_in_1), (DOME_CLEAR_R - 1.0) * math.sin(a_in_1))
        p_in_2 = ((DOME_CLEAR_R - 1.0) * math.cos(a_in_2), (DOME_CLEAR_R - 1.0) * math.sin(a_in_2))
        with BuildLine():
            Line((0, 0), p_in_1)
            Line(p_in_1, p_out_1)
            ThreePointArc(p_out_1, p_mid, p_out_2)
            Line(p_out_2, p_in_2)
            Line(p_in_2, (0, 0))
        make_face()
        outer_v = [v for v in sk.vertices() if math.hypot(v.X, v.Y) > 24.5]
        if outer_v:
            fillet(outer_v, radius=2.50)
        inner_v = [v for v in sk.vertices() if math.hypot(v.X, v.Y) < 24.5]
        if inner_v:
            fillet(inner_v, radius=1.50)
    return sk.sketch


outer_2d = build_outer_contour_face()
lip_bore_2d = build_top_lip_bore_face()

with BuildPart() as bp:
    # 1. Lower plate section Z=0..TOP_LIP_H (with dome bore + flush -X hinge relief)
    with BuildSketch(Plane.XY):
        add(outer_2d)
        add(lip_bore_2d, mode=Mode.SUBTRACT)
    extrude(amount=TOP_LIP_H)

    # 2. Upper gripping skirt section Z=TOP_LIP_H..PLATE_THICK (with Ø51.25 smooth bore)
    with BuildSketch(Plane.XY.offset(TOP_LIP_H)):
        add(outer_2d)
        Circle(BORE_R, mode=Mode.SUBTRACT)
    extrude(amount=SKIRT_H)

    # 3. Cut +X split clamp slot all the way through (width 4.50 mm, Z=0..10)
    with Locations((35.0, 0.0, PLATE_THICK / 2.0)):
        Box(30.0, SPLIT_GAP, PLATE_THICK + 2.0, mode=Mode.SUBTRACT)

    # 4. Cut SINGLE straight M4 clearance through-hole along Y (ONLY 1 side face!)
    bolt_plane_y = Plane(origin=(BOLT_X, 0.0, BOLT_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    with BuildSketch(bolt_plane_y.offset(-EAR_HALF_Y - 1.0)):
        Circle(M4_THRU_R)
    extrude(amount=EAR_HALF_Y * 2.0 + 2.0, mode=Mode.SUBTRACT)

    # 5. Clean Ø6.20 mm lanyard / hanging holes near both handle tips
    with Locations((0.0, HANDLE_HALF_SPAN - 8.5, -1.0), (0.0, -(HANDLE_HALF_SPAN - 8.5), -1.0)):
        Cylinder(
            radius=HANG_HOLE_R,
            height=PLATE_THICK + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

part = bp.part
part.label = "T100_Mid360_Dome_Wrench_CNC_6061"

bb = part.bounding_box()
print(f"CNC 6061 Clean bbox: {bb.size.X:.3f} x {bb.size.Y:.3f} x {bb.size.Z:.3f} mm")
print(f"Volume: {part.volume:.1f} mm^3, Mass (6061): {part.volume * 0.0027:.1f} g")

if __name__ == "__main__":
    from pathlib import Path

    out_dir = Path(__file__).resolve().parent
    export_step(part, str(out_dir / "t100_mid360_dome_wrench_cnc_6061.step"))
    print(f"Exported STEP to {out_dir}")
