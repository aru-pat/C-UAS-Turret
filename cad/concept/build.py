"""C-UAS turret concept rev C (Dec 8 caliper measurements) - parametric model (build123d). Base 253 x 230 x 119.
Direct-drive pan on a lazy susan, deck on 4 M4 rods over the PCB, U-bracket, chamfered head,
wires out the back of the head into a ring groove on the deck.
Coordinates written in viewer frame: x right, y UP, z FRONT (mm). build123d is Z-up:
three (x,y,z) -> build (x, -z, y).
"""
import json, math, os, sys
from build123d import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(f"{OUT}/models", exist_ok=True)

def B(x1, x2, y1, y2, z1, z2):
    return Pos((x1 + x2) / 2, -(z1 + z2) / 2, (y1 + y2) / 2) * Box(x2 - x1, z2 - z1, y2 - y1)

def CY(axis, c, r, h, sides=None):
    x, y, z = c
    p = Pos(x, -z, y)
    cyl = Cylinder(r, h) if sides is None else extrude(RegularPolygon(r, sides), h / 2, both=True)
    return p * (cyl if axis == "y" else Rot(0, 90, 0) * cyl if axis == "x" else Rot(90, 0, 0) * cyl)

def RING(axis, c, ro, ri, h):
    return CY(axis, c, ro, h) - CY(axis, c, ri, h + 2)

def crect(x1, x2, z1, z2, c, y):
    """chamfered-corner rectangle face at height y (three coords)."""
    pts = [(x1 + c, z1), (x2 - c, z1), (x2, z1 + c), (x2, z2 - c), (x2 - c, z2), (x1 + c, z2), (x1, z2 - c), (x1, z1 + c)]
    return Pos(0, 0, y) * Polygon(*[(x, -z) for x, z in pts], align=None)

def CBOX(x1, x2, z1, z2, c, y1, y2):
    return extrude(crect(x1, x2, z1, z2, c, y1), y2 - y1, dir=(0, 0, 1))

def safe_chamfer(shape, edges, d):
    try:
        return chamfer(edges, d)
    except Exception as e:
        print("chamfer skipped:", e)
        return shape

parts = []
def P(name, group, kind, color, shape):
    parts.append((name, group, kind, color, shape))

# ---------------------------------------------------------------- BASE (rectangle 300 x 354 x 114)
X1, X2, Z1, Z2 = -125, 125, -112, 115                 # rev C: back wall moved out 7 mm so the measured Nucleo (ends at z -105.5) clears it
plate_shape = CBOX(X1, X2, Z1, Z2, 15, 0, 5)

outer = CBOX(X1, X2, Z1, Z2, 12, 5, 124)                     # plain box, chamfered corners, flat top
inner = CBOX(X1 + 4, X2 - 4, Z1 + 4, Z2 - 4, 10, 4, 121)
cover = outer - inner
cover -= CY("y", (0, 122, 0), 84, 12)                        # Ø168 hole (Ø150 before; wider so the slack cable at r 76 clears the roof): lazy susan sits in it, wires drop through the gap
cover -= CY("x", (X2 - 2, 19, -3), 10, 12)                     # Ø20 hole: 12 V plug (body Ø10, barrel 5.5 x 2.1) reaches J1 straight through
for s in (-1, 1):                                            # vents: 4 slots per side wall, beside the Pi
    for i in range(4):
        z = 48 + i * 14
        cover -= B(s * 125 - 8, s * 125 + 8, 30, 80, z - 3, z + 3)
cover += CBOX(X1 - 1.5, X2 + 1.5, Z1 - 1.5, Z2 + 1.5, 14, 5, 13) - CBOX(X1 + 4, X2 - 4, Z1 + 4, Z2 - 4, 13, 4, 14)  # skirt
cover -= B(40, X2 - 4, 110, 130, -50, 50)                     # rectangular cutout under the tilt motor (to the inner wall)
hatch = B(34, X2, 124, 128, -56, 56) - CY("y", (0, 126, 0), 84, 8)    # lid on top, out to the right wall   # flat lid ON TOP: overlaps the cutout by 6 mm on 3 sides, held by gravity (no magnets, review #7)
hatch = safe_chamfer(hatch, hatch.edges().group_by(Axis.Z)[-1].filter_by(GeomType.LINE), 1.5)
MAGS = [(-114, -70), (114, -70), (-114, 80), (114, 80)]
for (x, z) in MAGS:
    xa, xb = (106, 121.5) if x > 0 else (-121.5, -106)          # block is built INTO the side wall (touches it)
    cover += B(xa, xb, 5, 16, z - 8, z + 8)
    cover -= CY("y", (x, 6.5, z), 5.1, 3.2)                      # magnet pocket in the block's bottom face
P("cover", "base", "print", "grey", cover)
P("hatch", "base", "print", "grey2", hatch)


for (x, z) in [(-114, -70), (114, -70), (-114, 80), (114, 80)]:
    plate_shape -= CY("y", (x, 3.5, z), 5.1, 3.2)              # magnet pockets in the floor plate
    P(f"magnet_lo_{x}_{z}", "base", "buy", "metal", CY("y", (x, 3.5, z), 5, 3))
    P(f"magnet_hi_{x}_{z}", "base", "buy", "metal", CY("y", (x, 6.5, z), 5, 3))
RODS = [(85, -50), (-85, -50), (85, 20), (-85, 20)]           # 4x M4 rods; front pair at z 20 so they don't block the Pi USB ports
for (x, z) in RODS:
    plate_shape -= CY("y", (x, 2.5, z), 2.2, 7)              # rod holes
for (x, z) in [(-17.28, 0.17), (-18.55, -76.37)]:
    plate_shape += CY("y", (x, 8.5, z), 4, 7)                # printed PCB post Ø8 x 7 at the PCB's H1/H2 (rev C: replaces metal standoffs)
    plate_shape -= CY("y", (x, 8.5, z), 1.25, 8)             # Ø2.5 x 7 deep: the 11 mm Nucleo standoff's M3 stud goes through the PCB and self-taps in
for (px, py) in [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]:
    plate_shape += CY("y", (5 - px, 7.5, 52 + py), 3, 5)     # printed Pi post Ø6 x 5
    plate_shape -= CY("y", (5 - px, 7.5, 52 + py), 0.85, 6)  # Ø1.7 x 5 deep: M2 x 5 screw through the Pi self-taps in
for (x, z) in [(72, -40), (72, -70)]:
    plate_shape += CY("y", (x, 8.5, z), 4, 7)                # 2 printed posts (Ø8 x 7) under the PCB's free end so it can't rock
P("plate", "base", "print", "grey2", plate_shape)

# ---- deck on rods
deck = CBOX(-92, 92, -90, 88, 8, 108, 116) - CY("y", (0, 112, 0), 11.5, 12)   # 8 thick so the groove leaves a 4 mm floor    # deck bridges over the PCB, motor hangs under it
deck -= RING("y", (0, 115, 0), 82, 70, 6)                    # cable groove r 76, 12 wide, 4 deep (y 112-116): slack cable rides here when the turret pans
deck -= B(-11, 11, 106, 121, -82, -70)                       # wire slot 22 x 12 (USB-A plug is 16 wide), drops to J4-J7
for dx in (-15.5, 15.5):
    for dz in (-15.5, 15.5):
        deck -= CY("y", (dx, 112, dz), 1.7, 12)               # motor face screws
for (x, z) in RODS:
    deck -= CY("y", (x, 112, z), 2.2, 12)
P("deck", "base", "print", "print", deck)
sb = Part()
for dx in (-15.5, 15.5):
    for dz in (-15.5, 15.5):
        sb += CY("y", (dx, 111, dz), 1.5, 10) + CY("y", (dx, 116.85, dz), 2.75, 1.7)    # pan motor face screws (heads sit in the lazy susan center)
P("screws_base", "base", "buy", "steel", sb)
rods = Part()
for (x, z) in RODS:
    rods += CY("y", (x, 58, z), 2, 124)                      # M4 rod y -4..120: nut under the plate, nut on top, nut under + over the deck
    for y in (-1.6, 6.7, 106.3, 117.7):
        rods += CY("y", (x, y, z), 3.5, 3.2, sides=6)
P("rods", "base", "buy", "steel", rods)
for (x, z) in [(-110, -97), (110, -97), (-110, 100), (110, 100)]:
    P(f"foot_{x}_{z}", "base", "buy", "black", CY("y", (x, -4, z), 6, 8))   # rubber feet, 8 tall (clear the rod nuts + screw heads)
ls_lo = CBOX(-50.8, 50.8, -50.8, 50.8, 4, 116, 117.2) - CY("y", (0, 116.6, 0), 30, 4)
ls_ring = RING("y", (0, 120, 0), 34, 30, 6)
P("lazysusan", "base", "buy", "metal", ls_lo + ls_ring)
P("lazysusan_top", "pan", "buy", "metal", CBOX(-50.8, 50.8, -50.8, 50.8, 4, 122.8, 124) - CY("y", (0, 123.4, 0), 30, 4))

# electronics (PCB at the front, rotated 180 so its connector edge faces the center)
P("pcb", "base", "buy", "pcb", B(-75, 75, 12, 13.6, -95, 5))   # KiCad X27..177, Y64..164 -> x = 102 - X, z = 69 - Y
pcbp = (B(55.5, 69.5, 13.6, 24.6, -12, 6)                       # J1 barrel jack (X39.5 Y72), opening faces +x (right wall)
        + B(63.5, 78.5, 13.6, 21, -95, -83) + B(42.5, 57.5, 13.6, 21, -95, -83)   # J6 (X31) J7 (X52), back edge
        + B(25, 33, 13.6, 21, -95, -83) + B(11, 23, 13.6, 21, -95, -83)           # J5 (X73) J4 (X85)
        + CY("y", (40, 24, -40), 9, 21) + B(45, 65, 13.6, 30, -60, -40))         # bulk cap, fuse holder (approx)
P("pcb_parts", "base", "buy", "black", pcbp)
P("pololu", "base", "buy", "blue", B(1, 26, 20, 30, -26, -6) + B(0, 3, 13.6, 20, -22, -10))   # J3 (X101 Y85), module points +x
P("nucleo", "base", "buy", "white", B(-76.48, -6.48, 24.6, 26.2, -105.5, 27.7) + B(-46.5, -34.5, 26.2, 30, 22.7, 28.7) + B(-56.5, -31.5, 26.2, 28, -5.3, 14.7))   # measured Dec 8: 70 x 133.2, holes 27.9 / 29.2 from the ends, USB at +z sticks out 1
PCB_H = [(-17.28, 0.17), (-18.55, -76.37)]                  # KiCad H1 (119.28,69.17), H2 (120.55,145.37): x = 102 - X, z = 69 - Y (shared with the Nucleo standoffs)
# (rev C) PCB standoffs are printed posts on the plate
# ---- S42C (local build coords: shaft +Z, face z=0, 6-pin side plug on +X edge) from BTT manual drawing
def s42c():
    sq = 42.0                                      # calipers Dec 8: 42 x 42, face to back of driver 51.35, boss Ø22 x 2, shaft Ø5 x ~21 past the boss, holes 31 (datasheet)
    def blk(z1, z2):
        b = Pos(0, 0, (z1 + z2) / 2) * Box(sq, sq, z2 - z1)
        return safe_chamfer(b, b.edges().filter_by(Axis.Z), 4.2)
    body = blk(-9, 0) + blk(-31, -9.5) + blk(-40, -31)
    for dx in (-15.5, 15.5):
        for dy in (-15.5, 15.5):
            body -= Pos(dx, dy, -2) * Cylinder(1.5, 4.5)
    shaft = Pos(0, 0, 1) * Cylinder(11, 2) + Pos(0, 0, 12.5) * Cylinder(2.5, 21) - Pos(2.6, 0, 14.5) * Box(1.0, 6, 17)
    board = Pos(0, 0, -44.2) * Box(40, 40, 1.6)
    board = safe_chamfer(board, board.edges().filter_by(Axis.Z), 3.5)
    board += Pos(0, 17.5, -41) * Box(12.5, 5, 4) + Pos(-18.5, 0, -46) * Box(2.5, 25, 2.5)
    oled = Pos(0, -2, -46.5) * Box(27, 16, 3) + sum([Pos(x, -16, -46) * Box(5, 4, 2) for x in (-10, 0, 10)], Part())
    plug = Pos(17.5, 0, -48.5) * Box(5, 15.5, 7) + Pos(23, 0, -48.5) * Box(6, 14.5, 6)
    return {"body": body, "shaft": shaft, "board": board, "oled": oled, "plug": plug}

def place_motor(name, group, loc):
    m = s42c()
    for k, col in (("body", "motor"), ("shaft", "steel"), ("board", "pcb"), ("oled", "black"), ("plug", "white")):
        P(f"{name}_{k}", group, "buy", col, loc * m[k])

place_motor("panmot", "base", Pos(0, 0, 108))                 # hangs under the pedestal motor plate, shaft up, plug +x
TY = 205                                                     # tilt axis height
place_motor("tiltmot", "pan", Pos(56, 0, TY) * Rot(0, -90, 0) * Rot(0, 0, 180))

# ---- Raspberry Pi 5 + Active Cooler (official drawing, +-1 mm); ports face the back door
def pi5():
    brd = Pos(42.5, 28, 0.8) * Box(85, 56, 1.6)
    brd = safe_chamfer(brd, brd.edges().filter_by(Axis.Z), 3)
    for (x, y) in [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]:
        brd -= Pos(x, y, 0.8) * Cylinder(1.35, 3)
    conn = (Pos(32.5, 52.5, 5.85) * Box(50.8, 5.1, 8.5) + Pos(78.75, 9, 9.6) * Box(17.5, 13.1, 16)
            + Pos(78.75, 27, 9.6) * Box(17.5, 13.1, 16) + Pos(76.75, 45.75, 8.4) * Box(21.5, 16, 13.6)
            + Pos(11.2, 2.5, 3.2) * Box(9, 7.5, 3.2) + Pos(25.8, 2.6, 3.35) * Box(7.5, 7, 3.5)
            + Pos(39.2, 2.6, 3.35) * Box(7.5, 7, 3.5) + Pos(4, 28, -0.7) * Box(14, 12, 1.4))
    chips = Pos(30, 26, 2.3) * Box(17, 17, 1.4) + Pos(56, 26, 2.2) * Box(11, 11, 1.2)
    hs = Pos(34, 28, 10.1) * Box(56, 44, 9)
    for i in range(9):
        hs -= Pos(10 + i * 4.6, 28, 13.1) * Box(2.2, 46, 7)
    return {"board": brd, "conn": conn, "chips": chips, "cooler": hs + Pos(56, 16, 12.1) * Cylinder(14, 6)}
pi_loc = Pos(5, -52, 10) * Rot(0, 0, 180)                   # Pi: x -80..5, z 40..96, USB end faces the left wall
pm = pi5()
for k, col in (("board", "pi"), ("conn", "metal"), ("chips", "black"), ("cooler", "alu")):
    P(f"pi_{k}", "base", "buy", col, pi_loc * pm[k])
# (rev C) Pi standoffs are printed posts on the plate

# ---------------------------------------------------------------- PAN GROUP
P("panhub", "pan", "buy", "steel", RING("y", (0, 120.5, 0), 11, 2.5, 7))   # 5 mm flange hub, bolted under the U-bracket
ubr = CBOX(-58, 58, -42, 42, 10, 124, 138) - CY("y", (0, 131, 0), 3, 16)    # base of the U (14 thick), shaft hole
for a in (45, 135, 225, 315):
    r = math.radians(a)
    ubr -= CY("y", (8 * math.cos(r), 131, 8 * math.sin(r)), 1.7, 16)   # hub flange screws, 16 mm circle (listing; CHECK when the hub arrives)
for s_ in (-1, 1):
    arm = B(48, 56, 138, 238, -25, 25) if s_ > 0 else B(-56, -48, 138, 238, -25, 25)
    arm = safe_chamfer(arm, arm.edges().filter_by(Axis.X).filter_by(lambda e: e.center().Z > 200), 6)
    ubr += arm + (B(40, 48, 138, 146, -25, 25) if s_ > 0 else B(-48, -40, 138, 146, -25, 25))   # inside fillet blocks
ubr -= CY("x", (52, TY, 0), 11.5, 10)
for dy in (-15.5, 15.5):
    for dz in (-15.5, 15.5):
        ubr -= CY("x", (52, TY + dy, dz), 1.7, 10)
ubr -= CY("x", (-52, TY, 0), 11, 10)
P("ubracket", "pan", "print", "grey", ubr)
sp = Part()
for dy in (-15.5, 15.5):
    for dz in (-15.5, 15.5):
        sp += CY("x", (53, TY + dy, dz), 1.5, 12) + CY("x", (47.15, TY + dy, dz), 2.75, 1.7)   # tilt motor face screws (heads inside the arm)
P("screws_pan", "pan", "buy", "steel", sp)
P("brg608", "pan", "buy", "metal", RING("x", (-52.5, TY, 0), 11, 4, 7))
mc = B(56.2, 116, TY - 29, TY + 29, -27, 27) - B(55, 112, TY - 25, TY + 25, -23, 23)   # starts at the arm's outer face
mc = safe_chamfer(mc, [e for e in mc.edges() if e.center().X > 115.5 and e.geom_type == GeomType.LINE], 4)
mc -= B(111, 118, TY - 13, TY + 13, -12, 12)                         # screen window
mc -= B(90, 112, TY - 33, TY - 24, -10, 10)                          # cable slot at the bottom
P("motorcover", "pan", "print", "grey2", mc)

# ---------------------------------------------------------------- TILT GROUP (compact head)
HX, HY1, HY2, HZ1, HZ2 = 40, TY - 35, TY + 35, -40, 45
head = B(-HX, HX, HY1, HY2, HZ1, HZ2)
head = safe_chamfer(head, head.edges().filter_by(Axis.X).filter_by(lambda e: e.center().Y < 0), 9)   # chamfer the 2 FRONT edges only; back stays square so the back plate fits
cav = B(-HX + 3, HX - 3, HY1 + 3, HY2 - 3, HZ1 - 5, HZ2 - 3)
cav = safe_chamfer(cav, cav.edges().filter_by(Axis.X).filter_by(lambda e: e.center().Y < 0), 6)     # inside follows the outside chamfer: 3 mm wall everywhere (no slit)
head_env = head                                               # outer shape: inside features get trimmed to it (review #13)
head -= cav
head += B(-HX + 3, HX - 3, HY1 + 3, HY2 - 3, HZ1 + 3, HZ1 + 5) - B(-HX + 6, HX - 6, HY1 + 6, HY2 - 6, HZ1 + 2, HZ1 + 6)   # inside lip the back plate presses against
head -= CY("z", (0, TY - 7, 43.5), 8, 8)                        # Ø16 lens hole (lens Ø15.3)
head -= B(-12.9, 12.9, TY - 19.9, TY + 5.9, 41, 44)              # 25.5 sq recess, 2 deep, for the raised lens square (24.5)
head -= CY("z", (0, TY + 22, 43.5), 4, 8)                        # laser port: Ø8 < Ø12 laser = front stop
head += RING("z", (0, TY + 22, 26), 8, 6.4, 32) & head_env  # sleeve bore Ø12.8 (Dec 9: +0.4, printed holes come out small), tube z 10..42
head += CY("y", (0, TY + 31.5, 30), 4.5, 3) & head_env                # boss joining the slot to the top wall
head -= CY("y", (0, TY + 30, 30), 1.4, 16)                    # M3 clamp screw hole, reached from the TOP of the head
head += (B(-22, 22, TY - 32, TY - 25, 26, 42) + B(-22, -18.5, TY - 29, TY - 21, 26, 42) + B(18.5, 22, TY - 29, TY - 21, 26, 42)) & head_env   # camera shelf: floor + side lips, OPEN at the back for the cable boot (Ø12.6); camera held with foam tape
for (xa, xb) in [(-18.5, -13.5), (13.5, 18.5)]:                 # rear corner stops (Dec 9): stepped 2 mm ramp, camera slides up it and clicks past; flat front face at z 31 stops it sliding back; middle 27 mm open for the cable boot
    head += B(xa, xb, TY - 25.5, TY - 24, 27, 31) + B(xa, xb, TY - 25.5, TY - 23, 29, 31)
head -= CY("x", (38.5, TY, 0), 2.95, 6)                      # shaft hole Ø5.9, right wall
for a in (45, 135, 225, 315):
    head -= CY("x", (38.5, TY + 8 * math.sin(math.radians(a)), 8 * math.cos(math.radians(a))), 1.8, 6)   # 4x Ø3.6: M3 screws into the hub flange, 16 mm circle (listing; CHECK when it arrives)
head -= B(30, 41.5, TY - 2.8, TY + 2.8, -46, 0)              # shaft slot from the shaft hole to the back edge: head slides forward onto the tilt shaft (review #1)
head += CY("x", (-34, TY, 0), 7, 6)                          # boss inside the left wall for the pin
head -= CY("x", (-36, TY, 0), 4.15, 8)                       # Ø8.3 x 8 deep pin hole (x -40..-32)
P("head", "tilt", "print", "grey3", head)
back = B(-HX + 3.2, HX - 3.2, HY1 + 3.2, HY2 - 3.2, HZ1, HZ1 + 3)
back -= CY("z", (0, TY + 5, HZ1 + 1.5), 11, 6)                  # wire exit Ø22 (USB-A plug 16 wide fits through)
back += B(-10, 10, TY - 33, TY - 28, HZ1 - 5, HZ1)            # pull tab   # slide rails
P("head_back", "tilt", "print", "grey2", back)
P("camera", "tilt", "buy", "black", B(-18, 18, TY - 25, TY + 11, 31, 42) + B(-12.25, 12.25, TY - 19.25, TY + 5.25, 42, 43.5) + CY("z", (0, TY - 7, 44.5), 7.65, 2) + CY("z", (0, TY - 13, 26), 6.28, 10))   # 36 x 36 x 11, lens Ø15.3 out 4, cable boot Ø12.6 out the back
P("lens", "tilt", "buy", "glass", CY("z", (0, TY - 7, 45.6), 3, 0.2))
P("laser", "tilt", "buy", "alu", CY("z", (0, TY + 22, 34.25), 3, 13.5))   # Ø6 x 13.1-13.5 (measured), nose on the sleeve's front wall
sleeve = CY("z", (0, TY + 22, 32), 6, 20) - CY("z", (0, TY + 22, 31), 3.3, 20) - CY("z", (0, TY + 22, 41.5), 2, 2)   # OD 12, ID 6.6 (Dec 9: 6.2 printed too tight), 1 mm front wall with Ø4 beam hole
sleeve -= B(-1.7, 1.7, TY + 24.9, TY + 29, 24, 38)              # top slot: the M3 clamp screw goes through it and pinches the laser
P("sleeve", "tilt", "print", "grey2", sleeve)
for (x, z) in [(-65.68, 0.17), (-64.35, -76.37)]:                # measured Dec 8: mirror of H1/H2 about the board center x -41.48
    spc = RING("y", (x, 19.1, z), 3, 1.7, 11)
    if z < -50:
        spc -= B(-70, -58, 12, 26, -73.9, -70)                    # flat: clears the CN10 socket end (z -73.83)
    P(f"spacer_{z}", "base", "print", "grey2", spc)
P("tilthub", "tilt", "buy", "steel", CY("x", (44, TY, 0), 11, 6))
P("tiltpin", "tilt", "print", "grey2", CY("x", (-44, TY, 0), 3.85, 24) + CY("x", (-57, TY, 0), 6, 2))   # Ø7.9 pin x -56..-32 through the 608 into the head, Ø12 head on the 608 inner race   # x 41..47, between head and arm

# ---------------------------------------------------------------- EXPORT
manifest = []
for name, group, kind, color, shp in parts:
    fn = f"models/{name}.stl"
    export_stl(shp, f"{OUT}/{fn}", tolerance=0.15, angular_tolerance=0.25)
    manifest.append({"name": name, "group": group, "kind": kind, "color": color, "file": fn})
json.dump(manifest, open(f"{OUT}/manifest.json", "w"))
for name, group, kind, color, shp in parts:
    shp.label = name
export_step(Compound(children=[p[4] for p in parts], label="cuas_turret_concept_v3"), f"{OUT}/turret-concept-v3.step")

def face_paths(face, mapf):
    out = []
    for w in [face.outer_wire()] + list(face.inner_wires()):
        try:
            es = w.order_edges()
        except Exception:
            es = w.edges()
        pts = []
        for e in es:
            n = 2 if e.geom_type == GeomType.LINE else 24
            pts += [mapf(e.position_at(i / (n - 1))) for i in range(n)]
        if pts:
            out.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z")
    return " ".join(out)

def do_section(plane, mapf):
    res = []
    for name, group, kind, color, shp in parts:
        try:
            sk = section(shp, section_by=plane)
        except Exception:
            continue
        for f in (sk.faces() if sk is not None else []):
            if f.area >= 0.05:
                res.append({"n": name, "k": kind, "d": face_paths(f, mapf)})
    return res
json.dump({"front": do_section(Plane.XZ, lambda v: (v.X, -v.Z)),
           "side": do_section(Plane.YZ, lambda v: (-v.Y, -v.Z))}, open(f"{OUT}/sections.json", "w"))

base_parts = [p[4] for p in parts if p[1] == "base" and p[0] not in ("cover", "door", "plate")]
vis, hid = Compound(children=base_parts).project_to_viewport((0, 0, 1000), viewport_up=(0, 1, 0), look_at=(0, 0, 0))
def e2p(edges):
    out = []
    for e in edges:
        n = 2 if e.geom_type == GeomType.LINE else 20
        out.append("M" + " L".join(f"{p.X:.2f} {-p.Y:.2f}" for p in (e.position_at(i / (n - 1)) for i in range(n))))
    return out
json.dump({"vis": e2p(vis), "hid": e2p(hid)}, open(f"{OUT}/topview.json", "w"))
print("parts", len(parts))
