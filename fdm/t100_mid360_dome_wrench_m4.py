import math
from build123d import *

# ==============================================================================
# Parametric M4 Split-Clamp Wrench for DJI Agras T100 / Livox Mid-360 LiDAR
# Locking Ring (YC.JG.QX004623) — Verified against official mid-360-asm.stp
# ==============================================================================
# Print orientation: Flat on Z=0 build plate (ZERO supports).
# Installed orientation on LiDAR: Flip upside down so Z=0 is TOP face and
# Z=TOTAL_H faces down toward the LiDAR housing (0.48 mm bottom clearance).

# Measured locking ring dimensions (from official mid-360-asm.stp)
RING_OD = 51.0            # mm, aluminum locking ring outer diameter
DOME_OD = 44.0            # mm, optical dome outer diameter
FLUTE_COUNT = 40          # 40 vertical concave flutes evenly spaced (9 deg)

# Wrench gripping bore & 40-tooth engagement (relaxed FDM clearance)
BORE_CLEARANCE_R = 0.15   # mm radial clearance when relaxed -> Ø51.30 mm bore
BORE_R = RING_OD / 2.0 + BORE_CLEARANCE_R   # 25.65 mm
TOOTH_R = 0.75            # mm convex tooth radius (mates R1.0 concave flute)
TOOTH_TIP_R = 25.42       # mm (0.12 mm radial clearance to 25.30 mm flute root)
TOOTH_CENTER_R = TOOTH_TIP_R + TOOTH_R      # 26.17 mm

# Vertical stack (print coordinates: Z=0 flat on print bed)
TOP_LIP_H = 6.0           # mm solid bridge above ring top (Ø47.0 clears Ø44 dome)
SKIRT_H = 6.0             # mm gripping skirt (ring is 6.48 mm -> 0.48 mm bottom gap)
TOTAL_H = TOP_LIP_H + SKIRT_H               # 12.0 mm
TOP_BORE_R = 23.5         # mm (Ø47.0 mm -> 1.5 mm radial gap around Ø44.0 dome)

# Outer collar & split clamp ears (+X side)
COLLAR_OR = 31.5          # mm (Ø63.0 mm -> 5.85 mm radial wall around skirt)
SPLIT_GAP = 3.2           # mm clamp split gap along +X
EAR_X_END = 47.0          # mm outer tip of clamp ears
EAR_THICK_Y = 7.5         # mm each ear thickness along Y
EAR_HALF_Y = SPLIT_GAP / 2.0 + EAR_THICK_Y  # 9.1 mm (total ear width 18.2 mm)

# M4 clamping bolt & captive DIN 934 hex nut (axis along Y, horizontal)
BOLT_X = 39.5             # mm (8.0 mm outside collar wall, 7.5 mm to ear tip)
BOLT_Z = TOTAL_H / 2.0    # 6.0 mm centered vertically
M4_CLEAR_R = 2.2          # mm (Ø4.4 mm clearance through-hole)
M4_CBORE_R = 4.3          # mm (Ø8.6 mm head counterbore on -Y ear)
M4_CBORE_D = 1.5          # mm counterbore depth (leaves 6.0 mm solid wall)
M4_NUT_AF = 7.35          # mm across flats (DIN 934 M4 = 7.0 + 0.35 FDM fit)
M4_NUT_CR = M4_NUT_AF / (2.0 * math.cos(math.radians(30.0)))  # 4.244 mm
M4_NUT_DEPTH = 3.6        # mm pocket depth on +Y ear (leaves 3.9 mm solid wall)

# Symmetric dual T-handles along +/-Y (balanced pure torque, zero tipping)
HANDLE_HALF_SPAN = 80.0   # mm (160 mm tip-to-tip span, fits 180mm+ beds)
HANDLE_W = 16.0           # mm width along X
HANDLE_H = 9.0            # mm height (Z=0..9.0 -> 3.5 mm clear above LiDAR housing)
HANDLE_BEVEL = 1.2        # mm ergonomic 45-deg top bevel on handles

with BuildPart() as bp:
    # 1. Unified base body (collar + dual handles + clamp ears) Z=0..HANDLE_H-HANDLE_BEVEL
    with BuildSketch(Plane.XY) as sk_base:
        Circle(COLLAR_OR)
        SlotOverall(HANDLE_HALF_SPAN * 2.0, HANDLE_W, rotation=90)
        with Locations((EAR_X_END / 2.0 + 8.0, 0)):
            Rectangle(EAR_X_END - 16.0, EAR_HALF_Y * 2.0)
        outer_tips = [v for v in sk_base.vertices() if v.X > EAR_X_END - 1.0]
        if outer_tips:
            fillet(outer_tips, radius=3.0)
        handle_junc = [
            v for v in sk_base.vertices()
            if abs(v.X) > HANDLE_W / 2.0 - 1.5 and abs(v.X) < HANDLE_W / 2.0 + 1.5
            and abs(v.Y) > 22.0 and abs(v.Y) < 36.0
        ]
        if handle_junc:
            fillet(handle_junc, radius=7.0)
        ear_junc = [
            v for v in sk_base.vertices()
            if 24.0 < v.X < 33.0 and abs(v.Y) > EAR_HALF_Y - 1.5 and abs(v.Y) < EAR_HALF_Y + 1.5
        ]
        if ear_junc:
            fillet(ear_junc, radius=4.0)
    extrude(amount=HANDLE_H - HANDLE_BEVEL)

    # 2. Ergonomic 45-deg beveled top layer on handles (Z=7.8..9.0) using PRIVATE sketches
    with BuildSketch(Plane.XY.offset(HANDLE_H - HANDLE_BEVEL), mode=Mode.PRIVATE) as sk_hb:
        SlotOverall(HANDLE_HALF_SPAN * 2.0, HANDLE_W, rotation=90)
    with BuildSketch(Plane.XY.offset(HANDLE_H), mode=Mode.PRIVATE) as sk_ht:
        SlotOverall(HANDLE_HALF_SPAN * 2.0 - 2.0 * HANDLE_BEVEL, HANDLE_W - 2.0 * HANDLE_BEVEL, rotation=90)
    loft([sk_hb.sketch, sk_ht.sketch])

    # 3. Raised collar + clamp ears cap from Z=HANDLE_H-HANDLE_BEVEL..TOTAL_H
    with BuildSketch(Plane.XY.offset(HANDLE_H - HANDLE_BEVEL)) as sk_collar_top:
        Circle(COLLAR_OR)
        with Locations((EAR_X_END / 2.0 + 8.0, 0)):
            Rectangle(EAR_X_END - 16.0, EAR_HALF_Y * 2.0)
        outer_tips2 = [v for v in sk_collar_top.vertices() if v.X > EAR_X_END - 1.0]
        if outer_tips2:
            fillet(outer_tips2, radius=3.0)
        ear_junc2 = [
            v for v in sk_collar_top.vertices()
            if 24.0 < v.X < 33.0 and abs(v.Y) > EAR_HALF_Y - 1.5 and abs(v.Y) < EAR_HALF_Y + 1.5
        ]
        if ear_junc2:
            fillet(ear_junc2, radius=4.0)
    extrude(amount=TOTAL_H - (HANDLE_H - HANDLE_BEVEL))

    # 4. Cut central optical dome clearance bore (Ø47.0 mm all the way through)
    with Locations((0, 0, -1.0)):
        Cylinder(
            radius=TOP_BORE_R,
            height=TOTAL_H + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # 5. Cut gripping skirt cavity (Z=TOP_LIP_H..TOTAL_H) with 40 mating convex ribs
    with BuildSketch(Plane.XY.offset(TOP_LIP_H)) as sk_bore:
        Circle(BORE_R)
        with PolarLocations(radius=TOOTH_CENTER_R, count=FLUTE_COUNT, start_angle=0.0):
            Circle(TOOTH_R, mode=Mode.SUBTRACT)
    extrude(amount=SKIRT_H + 1.0, mode=Mode.SUBTRACT)

    # 6. Lead-in bevel at skirt opening (Z=TOTAL_H) for smooth drop-on alignment
    with Locations((0, 0, TOTAL_H - 0.6)):
        Cone(
            bottom_radius=BORE_R - 0.25,
            top_radius=BORE_R + 0.45,
            height=0.7,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # 7. Internal flexure relief on -X side of top lip (Z=0..TOP_LIP_H)
    #    Equalizes radial wall thickness opposite the split for smooth 360-deg clamping
    with BuildSketch(Plane.XY.offset(-0.5)):
        with Locations((-TOP_BORE_R - 0.2, 0)):
            SlotOverall(12.0, 4.0, rotation=90)
    extrude(amount=TOP_LIP_H + 0.5, mode=Mode.SUBTRACT)

    # 8. Cut the +X split clamp slot all the way through (Z=0..TOTAL_H)
    with Locations((35.0, 0, TOTAL_H / 2.0)):
        Box(30.0, SPLIT_GAP, TOTAL_H + 2.0, mode=Mode.SUBTRACT)

    # 9. Cut horizontal M4 bolt clearance hole along Y through both clamp ears
    bolt_plane_y = Plane(origin=(BOLT_X, 0.0, BOLT_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    with BuildSketch(bolt_plane_y.offset(-EAR_HALF_Y - 1.0)):
        Circle(M4_CLEAR_R)
    extrude(amount=EAR_HALF_Y * 2.0 + 2.0, mode=Mode.SUBTRACT)

    # 10. Cut M4 bolt-head counterbore on -Y ear outer face
    with BuildSketch(bolt_plane_y.offset(-EAR_HALF_Y - 0.5)):
        Circle(M4_CBORE_R)
    extrude(amount=M4_CBORE_D + 0.5, mode=Mode.SUBTRACT)

    # 11. Cut captive M4 DIN 934 hex nut pocket on +Y ear outer face
    #     rotation=30 puts vertical side flats (width=7.35 along X)
    #     and 60-deg self-supporting roof peak along +/-Z (height=8.488)!
    with BuildSketch(bolt_plane_y.offset(EAR_HALF_Y - M4_NUT_DEPTH), mode=Mode.PRIVATE) as sk_nut:
        RegularPolygon(radius=M4_NUT_CR, side_count=6, rotation=30.0)
    extrude(sk_nut.sketch, amount=M4_NUT_DEPTH + 1.0, mode=Mode.SUBTRACT)

    # 12. Hanging / lanyard holes (Ø6 mm) near both handle tips
    with Locations((0, HANDLE_HALF_SPAN - 9.0, -1.0), (0, -(HANDLE_HALF_SPAN - 9.0), -1.0)):
        Cylinder(
            radius=3.0,
            height=TOTAL_H + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # 13. Bold recessed CCW-loosen arrows (1.0 mm deep on Z=0 top face when installed)
    #     Installed upside-down -> CCW loosen = CW in print-bed XY plane:
    #     At +Y handle, CW points +X; at -Y handle, CW points -X.
    for sign in (1, -1):
        y_arr = sign * 53.0
        pts = [
            (sign * -5.2, y_arr - 1.6),
            (sign * 0.4,  y_arr - 1.6),
            (sign * 0.4,  y_arr - 3.8),
            (sign * 5.6,  y_arr),
            (sign * 0.4,  y_arr + 3.8),
            (sign * 0.4,  y_arr + 1.6),
            (sign * -5.2, y_arr + 1.6),
        ]
        with BuildSketch(Plane.XY.offset(-0.1)):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        extrude(amount=1.1, mode=Mode.SUBTRACT)

    bb = bp.part.bounding_box()
    print(f"Final solids={len(bp.solids())}, vol={bp.part.volume:.1f} mm^3, bbox Z=[{bb.min.Z:.3f}..{bb.max.Z:.3f}]")

part = bp.part
part.label = "T100_Mid360_Dome_Wrench_M4"

if __name__ == "__main__":
    from pathlib import Path

    out_dir = Path(__file__).resolve().parent
    export_step(part, str(out_dir / "t100_mid360_dome_wrench_m4.step"))
    export_stl(part, str(out_dir / "t100_mid360_dome_wrench_m4.stl"), tolerance=0.015)
    print(f"Exported STEP & STL to {out_dir}")
