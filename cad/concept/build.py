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
place_motor("tiltmot", "pan", Pos(41, 0, TY) * Rot(0, -90, 0) * Rot(0, 0, 180))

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
ubr = CBOX(-48, 48, -42, 42, 10, 124, 138) - CY("y", (0, 131, 0), 3, 16)    # base of the U (14 thick), shaft hole
for a in (45, 135, 225, 315):
    r = math.radians(a)
    ubr -= CY("y", (8 * math.cos(r), 131, 8 * math.sin(r)), 1.7, 16)   # hub flange screws, 16 mm circle (listing; CHECK when the hub arrives)
for s_ in (-1, 1):
    arm = B(33, 41, 138, 238, -25, 25) if s_ > 0 else B(-41, -33, 138, 238, -25, 25)
    arm = safe_chamfer(arm, arm.edges().filter_by(Axis.X).filter_by(lambda e: e.center().Z > 200), 6)
    ubr += arm + (B(25, 33, 138, 146, -25, 25) if s_ > 0 else B(-33, -25, 138, 146, -25, 25))   # inside fillet blocks
ubr -= CY("x", (37, TY, 0), 11.5, 10)
for dy in (-15.5, 15.5):
    for dz in (-15.5, 15.5):
        ubr -= CY("x", (37, TY + dy, dz), 1.7, 10)
ubr -= CY("x", (-37, TY, 0), 11, 10)
P("ubracket", "pan", "print", "grey", ubr)
sp = Part()
for dy in (-15.5, 15.5):
    for dz in (-15.5, 15.5):
        sp += CY("x", (38, TY + dy, dz), 1.5, 12) + CY("x", (32.15, TY + dy, dz), 2.75, 1.7)   # tilt motor face screws (heads inside the arm)
P("screws_pan", "pan", "buy", "steel", sp)
P("brg608", "pan", "buy", "metal", RING("x", (-37.5, TY, 0), 11, 4, 7))
mc = B(41.2, 101, TY - 29, TY + 29, -27, 27) - B(40, 97, TY - 25, TY + 25, -23, 23)   # starts at the arm's outer face
mc = safe_chamfer(mc, [e for e in mc.edges() if e.center().X > 100.5 and e.geom_type == GeomType.LINE], 4)
mc -= B(96, 103, TY - 13, TY + 13, -12, 12)                         # screen window
mc -= B(75, 97, TY - 33, TY - 24, -10, 10)                          # cable slot at the bottom
P("motorcover", "pan", "print", "grey2", mc)

# ---------------------------------------------------------------- TILT GROUP (head v2, Dec 9: shell + push-fit door, no screws for camera/laser)
# Tight slot holds the camera (36.4 x 36.4), tight Ø6.5 bore holds the laser; the door has one horizontal bar over the middle 1/3 of the camera + a short tube behind the laser.
HXI, HXO = 21.0, 26.0                 # side wall inner / outer (5 thick: room for the hub screw heads beside the camera)
HYB, HYT = TY - 31.0, TY + 31.0       # outer bottom / top
HW = 3.0                              # top / bottom / front wall
HZF, HZB, HCT = 23.0, -12.0, 3.0      # front face, back edge of the shell, cover thickness
CY0 = HYB + HW; CY1 = CY0 + 36.0; CCY = (CY0 + CY1) / 2           # camera 36 x 36 x 11, sits on the floor
CZ1 = HZF - HW; CZ0 = CZ1 - 11.0
LENS_Y = CCY + 4.0                    # GUESS: lens ~4 mm above the board centre (first print: hole was too low). MEASURE.
BOOT_Y = CCY - 3.0                    # GUESS: cable boot position on the camera back
SQ = 24.5
LY = CY1 + 9.5                        # laser axis
LZ1 = CZ1; LZ0 = LZ1 - 13.5           # laser nose on the front wall
shell = B(-HXO, HXO, HYB, HYT, HZB, HZF)
shell = safe_chamfer(shell, [e for e in shell.edges().filter_by(Axis.Z) if e.center().Y < -HZF + 0.5], 4)        # 2 front vertical edges
shell = safe_chamfer(shell, [e for e in shell.edges() if abs(e.center().Y + HZF) < 0.5 and e.geom_type == GeomType.LINE], 2)   # front face rim
head_env = shell
shell -= B(-HXI, HXI, HYB + HW, HYT - HW, HZB - 1, HZF - HW)                   # open at the back
shell -= CY("z", (0, LENS_Y, HZF - HW / 2), 8.0, HW + 2)                        # Ø16 lens hole
shell -= B(-SQ / 2 - 0.5, SQ / 2 + 0.5, LENS_Y - SQ / 2 - 0.5, LENS_Y + SQ / 2 + 0.5, HZF - HW - 0.1, HZF - HW + 1.6)   # recess for the raised lens square
shell += B(18.2, HXI, CY0, CY1, CZ0, CZ1) + B(-HXI, -18.2, CY0, CY1, CZ0, CZ1)  # TIGHT camera slot (Dec 9, Aru): 36.4 wide (prints ~36.1 on the S1 Pro)
shell += B(-7, 7, CY1 + 0.4, HYT - HW, LZ0 + 0.5, HZF - HW)                    # solid laser block; its underside is the slot ceiling: 36.4 tall
shell -= CY("z", (0, LY, (LZ0 - 2 + LZ1) / 2), 3.25, 15.5)                     # Ø6.5 laser bore (prints ~6.2)
shell -= CY("z", (0, LY, HZF - HW / 2), 1.5, HW + 2)                           # Ø3 beam hole: laser nose stops on the wall
shell -= CY("x", (HXI + 2.5, TY, 0), 2.95, 8)                                  # shaft hole Ø5.9 (no slot through the wall)
for a in (45, 135, 225, 315):
    r = math.radians(a)
    shell -= CY("x", (HXI + 2.5, TY + 8 * math.sin(r), 8 * math.cos(r)), 1.8, 8)   # 4x Ø3.6 hub screws, 16 mm circle (listing; CHECK)
shell -= CY("x", (-HXO + 2.5, TY, 0), 4.15, 5)                                 # Ø8.3 tilt-pin hole, 5 deep
P("head", "tilt", "print", "grey3", shell)
cover = B(-HXO, HXO, HYB, HYT, HZB - HCT, HZB)                                  # door: push-fit lid (Dec 9, Aru: no pins, no clips)
cover = safe_chamfer(cover, [e for e in cover.edges() if abs(e.center().Y - (HCT - HZB)) < 0.5 and e.geom_type == GeomType.LINE], 1)
cover += B(-HXI + 0.15, HXI - 0.15, HYB + HW + 0.15, HYT - HW - 0.15, HZB, HZB + 4) - B(-HXI + 2.15, HXI - 2.15, HYB + HW + 2.15, HYT - HW - 2.15, HZB - 0.1, HZB + 4.1)   # 4 mm lip, 2 thick
for sx in (-1, 1):
    for ry in (HYB + 12, TY, HYT - 12):
        xa, xb = (HXI - 0.15, HXI + 0.1) if sx > 0 else (-HXI - 0.1, -HXI + 0.15)
        cover += B(xa, xb, ry - 1, ry + 1, HZB + 0.5, HZB + 4)                 # crush bumps on the lip: tight press fit, no clips
cover -= B(-6, 6, HYT - 1.5, HYT + 1, HZB - HCT - 1, HZB - 1.5)                  # fingernail notch to pull the door off
cover += B(-17.5, 17.5, CCY - 6, CCY + 6, HZB, CZ0)                             # horizontal bar (Dec 9, Aru): covers the middle 1/3 of the camera's back and holds it in its slot
cover -= CY("z", (0, BOOT_Y, (HZB + CZ0) / 2), 7.0, CZ0 - HZB + 2)                # Ø14 cut-out in the bar: cable boot is Ø12.56 (measured), 0.7 mm around it
cover += CY("z", (0, LY, (HZB + LZ0 - 0.1) / 2), 4.5, LZ0 - 0.1 - HZB)          # short tube keeps the laser from sliding back
cover -= CY("z", (0, LY, (HZB - HCT + LZ0) / 2), 2.0, LZ0 - HZB + HCT + 1)      # laser wires out through the tube
cover -= CY("z", (0, BOOT_Y, HZB - 1), 7.0, HCT + 8)                             # Ø14 hole for the camera cable boot (Ø12.56 measured)
P("head_back", "tilt", "print", "grey2", cover)
P("camera", "tilt", "buy", "black", B(-18, 18, CY0, CY1, CZ0, CZ1) + B(-SQ / 2, SQ / 2, LENS_Y - SQ / 2, LENS_Y + SQ / 2, CZ1, CZ1 + 1.5) + CY("z", (0, LENS_Y, CZ1 + 2), 7.65, 4) + CY("z", (0, BOOT_Y, CZ0 - 8), 6.28, 16))
P("lens", "tilt", "buy", "glass", CY("z", (0, LENS_Y, CZ1 + 4.1), 3, 0.2))
P("laser", "tilt", "buy", "alu", CY("z", (0, LY, (LZ0 + LZ1) / 2), 3, 13.5))
for (x, z) in [(-65.68, 0.17), (-64.35, -76.37)]:                # measured Dec 8: mirror of H1/H2 about the board center x -41.48
    spc = RING("y", (x, 19.1, z), 3, 1.7, 11)
    if z < -50:
        spc -= B(-70, -58, 12, 26, -73.9, -70)                    # flat: clears the CN10 socket end (z -73.83)
    P(f"spacer_{z}", "base", "print", "grey2", spc)
P("tilthub", "tilt", "buy", "steel", CY("x", (HXO + 3, TY, 0), 11, 6))                 # hub on the shaft, bolted to the head's right wall
P("tiltpin", "tilt", "print", "grey2", CY("x", (-31, TY, 0), 3.85, 20) + CY("x", (-42, TY, 0), 6, 2))   # Ø7.7 pin x -41..-21: through the 608 in the left arm, 5 mm into the head's left wall; Ø12 head rests on the bearing's inner race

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
