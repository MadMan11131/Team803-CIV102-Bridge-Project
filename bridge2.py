import math
import matplotlib.pyplot as plt

L = 1200.0                           # support-to-support span [mm]
x = [float(i) for i in range(1201)]  # 1 mm steps along span

E = 4000.0
MU = 0.2                             # matboard modulus [MPa], Poisson's ratio
SIG_T, SIG_C = 30.0, 6.0             # tension / compression strength [MPa]
TAU_M, TAU_G = 4.0, 2.0              # matboard shear / glue shear strength [MPa]

AXLES = [52.0, 228.0, 392.0, 568.0, 732.0, 908.0]  # distance from train tail [mm]
TRAIN_LEN = 960.0
H_DEFAULT = 76.27                    # overall height [mm]: 75 mm U + 1.27 mm top flange


def train_loads(case="LC1"):
    if case == "LC1":
        return [400.0 / 6.0] * 6
    if case == "LC2":
        f1, f2, loco = 135.0, 135.0, 182.0
        return [f1 / 2.0, f1 / 2.0, f2 / 2.0, f2 / 2.0, loco / 2.0, loco / 2.0]
    return [400.0 / 6.0] * 6


def shearmax_for_point_loads(p, P): #p is position and P is magnitude of point loads
    ra = 0.0
    for p1, p2 in zip(p, P):
        if 0.0 <= p1 <= L:
            ra += p2 * (L - p1) / L

    V = []
    M = []
    for xi in x:
        v_val = ra
        m_val = ra * xi
        for p1, p2 in zip(p, P):
            if 0.0 <= p1 <= L and xi > p1:
                v_val -= p2
                m_val -= p2 * (xi - p1)
        V.append(v_val)
        M.append(m_val)
    return V, M, ra


def rectangles(H=H_DEFAULT, b_top=100.0, t_top=1.27, w_in=80.0, t_web=1.27, t_bot=1.27, b_tab=5.0, t_tab=1.27):
    y_flange_bot = H - t_top
    return [
        (w_in, 0.0, t_bot),                                 # bottom plate
        (2.0 * t_web, t_bot, y_flange_bot),                 # both webs
        (2.0 * b_tab, y_flange_bot - t_tab, y_flange_bot),  # both glue tabs
        (b_top, y_flange_bot, H),                           # top flange
    ]


def section_properties(H=H_DEFAULT, b_top=100.0, t_top=1.27, w_in=80.0, t_web=1.27, t_bot=1.27, b_tab=5.0, t_tab=1.27):
    rects = rectangles(H, b_top, t_top, w_in, t_web, t_bot, b_tab, t_tab)

    A = 0.0
    first_mom = 0.0
    for w, y0, y1 in rects:
        h = y1 - y0
        area = w * h
        ymid = 0.5 * (y0 + y1)
        A += area
        first_mom += area * ymid

    ybar = first_mom / A

    I = 0.0
    for w, y0, y1 in rects:
        h = y1 - y0
        area = w * h
        ymid = 0.5 * (y0 + y1)
        I += w * (h ** 3) / 12.0 + area * ((ymid - ybar) ** 2)   # fixed: b*h^3/12, not A*h^3/12

    def q_below(yq):
        total = 0.0
        for w, y0, y1 in rects:
            top = y1 if y1 < yq else yq
            h = top - y0 if top - y0 > 0.0 else 0.0
            ymid = y0 + 0.5 * h
            total += w * h * (ymid - ybar)
        return abs(total)

    y_glue = H - t_top
    Q_cent = q_below(ybar)
    Q_glue = q_below(y_glue)
    y_top = H - ybar
    y_bot = ybar
    return A, ybar, I, Q_cent, Q_glue, y_top, y_bot


def plate_buckling(k, t, b):
    return k * (math.pi ** 2) * E / (12.0 * (1.0 - MU ** 2)) * ((t / b) ** 2)


def fos_val(cap, demand):
    if abs(demand) <= 1e-5:
        return math.inf
    return cap / demand


def envelopes(case="LC1", step=1.0, H=H_DEFAULT, b_top=100.0, t_top=1.27, w_in=80.0, t_web=1.27, t_bot=1.27, b_tab=5.0, t_tab=1.27, a=400.0):
    P0 = train_loads(case)
    A, ybar, I, Q_cent, Q_glue, y_top, y_bot = section_properties(
        H, b_top, t_top, w_in, t_web, t_bot, b_tab, t_tab
    )

    b_web_total = 2.0 * t_web
    b_glue_total = 2.0 * b_tab
    b_mid = w_in - 2.0 * t_web
    b_over = (b_top - w_in) / 2.0
    h_web = H - t_top - t_bot
    b_web_comp = H - t_top - ybar

    sig_buck_mid = plate_buckling(4.0, t_top, b_mid)
    sig_buck_over = plate_buckling(0.425, t_top, b_over)
    sig_buck_web = plate_buckling(6.0, t_web, b_web_comp)
    tau_buck = 5.0 * (math.pi ** 2) * E / (12.0 * (1.0 - MU ** 2)) * (
        (t_web / h_web) ** 2 + (t_web / a) ** 2
    )

    max_moment = 0.0
    max_shear = 0.0

    modes = ["tension", "compression", "matboard shear", "glue shear",
             "buckle mid", "buckle overhang", "buckle web", "buckle shear"]
    best_fos = {m: math.inf for m in modes}
    best_tail = {m: None for m in modes}      # front axle position where each min FOS occurs
    best_dir = {m: None for m in modes}       # which direction the train was going

    Venv = [0.0] * len(x)                     # shear force envelope: max |V| at every x over all train positions
    series = {m: [] for m in modes}           # (front axle position, FOS) for plotting
    moment_series = {"loco at front": [], "loco at back": []}   # (front axle position, max moment)

    directions = [("loco at front", P0), ("loco at back", list(reversed(P0)))]
    for dir_name, P in directions:
        front_pos = 0.0                       # position of the FRONT AXLE along the bridge [mm]
        front_end = L + (AXLES[-1] - AXLES[0])  # front axle position when the rear axle leaves the bridge
        while front_pos <= front_end + 1e-9:
            s = front_pos - AXLES[-1]         # tail of the train (only used to place the axles)
            p = [s + off for off in AXLES]
            any_on_beam = any(0.0 <= p1 <= L for p1 in p)

            if any_on_beam:
                V, M, ra = shearmax_for_point_loads(p, P)

                for i, v in enumerate(V):
                    if abs(v) > Venv[i]:
                        Venv[i] = abs(v)
                step_max_m = max(M)
                moment_series[dir_name].append((front_pos, step_max_m))
                step_max_v = max(abs(v) for v in V)
                if step_max_m > max_moment:
                    max_moment = step_max_m
                if step_max_v > max_shear:
                    max_shear = step_max_v

                sig_bot_max = step_max_m * y_bot / I
                sig_top_max = step_max_m * y_top / I
                tau_cent_max = step_max_v * Q_cent / (I * b_web_total)
                tau_glue_max = step_max_v * Q_glue / (I * b_glue_total)

                f = {
                    "tension": fos_val(SIG_T, sig_bot_max),
                    "compression": fos_val(SIG_C, sig_top_max),
                    "matboard shear": fos_val(TAU_M, tau_cent_max),
                    "glue shear": fos_val(TAU_G, tau_glue_max),
                    "buckle mid": fos_val(sig_buck_mid, sig_top_max),
                    "buckle overhang": fos_val(sig_buck_over, sig_top_max),
                    "buckle web": fos_val(sig_buck_web, sig_top_max),
                    "buckle shear": fos_val(tau_buck, tau_cent_max),
                }
                for m in modes:
                    series[m].append((front_pos, f[m]))
                    if f[m] < best_fos[m]:
                        best_fos[m] = f[m]
                        best_tail[m] = front_pos
                        best_dir[m] = dir_name

            front_pos += step

    W = sum(P0)
    governing = min(modes, key=lambda m: best_fos[m])

    print(f"=== {case} ({W:.0f} N train) ===")
    print(f"ybar = {ybar:.3f} mm,  I = {I:.1f} mm^4")
    print(f"Max moment:  {max_moment:.1f} N*mm")
    print(f"Max shear:   {max_shear:.2f} N")
    print("Minimum FOS for each mode (and where the front axle was):")
    for m in sorted(modes, key=lambda k: best_fos[k]):
        print(f"  {m:16s} {best_fos[m]:7.3f}   front axle at x = {best_tail[m]:7.1f} mm  ({best_dir[m]})")
    print(f"Governing mode: {governing}")
    print(f"Predicted failure load: {best_fos[governing] * W:.0f} N\n")

    plot_moment(case, moment_series)

    # shear FORCE capacities: V_fail = tau_cap * I * b / Q  (constant for a constant section)
    caps = {
        "Matboard shear failure": TAU_M * I * b_web_total / Q_cent,
        "Glue shear failure": TAU_G * I * b_glue_total / Q_glue,
        "Shear buckling failure": tau_buck * I * b_web_total / Q_cent,
    }
    print("Shear force capacities (N):", {k: round(v, 1) for k, v in caps.items()})
    plot_shear(case, Venv, caps)
    return best_fos, best_tail, series


def plot_moment(case, moment_series):
    """Max bending moment on the bridge vs position of the front axle (1 mm steps)."""
    plt.figure(figsize=(9, 4.5))
    for name, data in moment_series.items():
        if case == "LC1" and name == "loco at back":
            continue                          # LC1 axle loads are equal, so both directions are identical
        xs = [d[0] for d in data]
        ys = [d[1] / 1000.0 for d in data]    # N*mm -> N*m
        plt.plot(xs, ys, label=name if case == "LC2" else "400 N train")
    plt.axvline(0, color="gray", lw=0.8)
    plt.axvline(L, color="gray", lw=0.8)
    plt.xlabel("Front axle position along bridge (mm)")
    plt.ylabel("Max bending moment (N*m)")
    plt.title(f"{case}: max moment vs front axle position")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"max_moment_{case}.png", dpi=150)
    plt.show()


def plot_shear(case, Venv, caps):
    """Shear force envelope vs the shear force capacity of each failure mode."""
    plt.figure(figsize=(9, 4.5))
    colors = ["tab:red", "tab:green", "tab:orange"]
    for (name, cap), c in zip(caps.items(), colors):
        plt.plot([0, L], [cap, cap], color=c, label=name)
        plt.plot([0, L], [-cap, -cap], color=c)
    plt.plot(x, Venv, "k", lw=2, label="Shear force envelope")
    plt.plot(x, [-v for v in Venv], "k", lw=2)
    plt.axhline(0, color="gray", lw=0.8)
    lim = 1.1 * max(caps.values())
    plt.ylim(-lim, lim)
    plt.xlabel("Distance along bridge (mm)")
    plt.ylabel("Shear force (N)")
    plt.title(f"{case}: shear force envelope vs shear capacities")
    plt.grid(True)
    plt.legend(loc="upper right", fontsize=8)
    plt.tight_layout()
    plt.savefig(f"shear_capacity_{case}.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    envelopes("LC1", step=1.0)
    envelopes("LC2", step=1.0)