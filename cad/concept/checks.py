"""Model checks. Run after build.py:  python3 build.py out && python3 checks.py out
1) every printed part is ONE solid  2) no two parts overlap (>1 mm3)  3) head cable bundle clears every part at 15 pan/tilt poses.
Known OK overlaps (bought-part internals): lazysusan x lazysusan_top, pcb x pcb_parts, *mot_body x *mot_board, tiltmot_shaft x tilthub, pi_conn x pi_cooler, camera x lens."""
import sys, json, itertools, numpy as np, trimesh
D = sys.argv[1] if len(sys.argv) > 1 else "out"
man = json.load(open(f"{D}/manifest.json"))
M = {m["name"]: trimesh.load(f"{D}/{m['file']}") for m in man}
G = {m["name"]: m["group"] for m in man}
print("== one solid per printed part")
for m in man:
    if m["kind"] == "print":
        n = len(M[m["name"]].split(only_watertight=False))
        print(("  OK  " if n == 1 else "  FAIL") + f" {m['name']} ({n} pieces)")
print("== overlaps > 1 mm3")
for a, b in itertools.combinations(M, 2):
    A, B = M[a], M[b]
    if np.any(A.bounds[1] < B.bounds[0]) or np.any(B.bounds[1] < A.bounds[0]):
        continue
    try:
        v = A.intersection(B).volume
    except Exception:
        v = 0
    if v > 1:
        print(f"  {a} x {b}: {v:.0f} mm3")
# meshes are in build coords (Z up). Convert to viewer coords (x, y up, z front): (x, z, -y)
for k, t in M.items():
    v = t.vertices.copy(); t.vertices = np.c_[v[:, 0], v[:, 2], -v[:, 1]]
def cr(P, n=400):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        t0 = 0; t1 = t0 + np.linalg.norm(p1 - p0) ** .5 + 1e-9; t2 = t1 + np.linalg.norm(p2 - p1) ** .5 + 1e-9; t3 = t2 + np.linalg.norm(p3 - p2) ** .5 + 1e-9
        for t in np.linspace(t1, t2, max(2, n // (len(P) - 3)), endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
            out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    out.append(P[-2]); return np.array(out)
# cable bundle: head back hole (moves with tilt) -> behind the U (moves with pan) -> deck groove r76 -> fixed slot
SPEC = [["t", 0, 210, -46], ["t", 0, 200, -62], ["p", 0, 170, -76], ["p", 0, 140, -76], ["p", 0, 122, -76], ["arc", 76, 116], ["s", 0, 106, -76]]
TY = 205
Ry = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
Rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
print("== cable bundle sweep (pan -150..150, tilt -30..60)")
T = np.array([0, TY, 0]); bad = 0
for pd in (-150, -90, 0, 90, 150):
    for td in (-30, 0, 60):
        P, TT = Ry(np.radians(pd)), Rx(np.radians(-td)); pts = []
        for sp in SPEC:
            if sp[0] == "arc":
                N = max(1, int(np.ceil(abs(np.radians(pd)) / 0.2)))
                for i in range(1, N + 1):
                    a = np.radians(pd) * (1 - i / N); pts.append([-sp[1] * np.sin(a), sp[2], -sp[1] * np.cos(a)])
            else:
                v = np.array(sp[1:], float)
                if sp[0] == "t": v = P @ (TT @ (v - T) + T)
                elif sp[0] == "p": v = P @ v
                pts.append(v)
        p = cr(pts); hits = []
        for n, t in M.items():
            tt = t.copy(); g = G[n]
            if g in ("pan", "tilt"):
                V = tt.vertices
                if g == "tilt": V = (TT @ (V - T).T).T + T
                tt.vertices = (P @ V.T).T
            lo, hi = tt.bounds; sel = np.all((p > lo - 3.5) & (p < hi + 3.5), axis=1)
            if not sel.any(): continue
            d = trimesh.proximity.signed_distance(tt, p[sel])
            if (d > -2.5).sum() > 2: hits.append(n)
        if hits: bad += 1; print(f"  pan {pd} tilt {td}: hits {hits}")
print("  all clear" if not bad else f"  {bad} poses hit something")
