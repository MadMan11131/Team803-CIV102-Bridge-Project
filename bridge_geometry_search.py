import math
from itertools import product
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# =============================================================== SETTINGS (edit these)
CASE = "LC2"                 # "LC1" = 400 N train, "LC2" = 452 N base-case train
ONLY_DESIGNS_THAT_FIT = True # keep only designs that fit in one matboard sheet

T = 1.27                     # one layer of matboard [mm]
USABLE = 0.80                # ASSUMPTION: fraction of the sheet you can really use (waste, splice)
N_DIAPH = 10                  # ASSUMPTION: number of diaphragms (each w_in x web height)
BRIDGE_LEN = 1250.0          # built length [mm]

# Geometry values to try. Each combination of these is one design.
H_LIST = [100, 120]            # deck height above supports (multiple of 20 mm)
B_TOP_LIST = [100, 120]                      # top flange width
W_IN_LIST = list(range(50, 81, 5))           # outer width of the U (bottom plate width)
T_TOP_LIST = [2 * T]           # top flange thickness (layers)
T_WEB_LIST = [1 * T]                  # thickness of EACH web
T_BOT_LIST = [1 * T]                  # bottom plate thickness
B_TAB_LIST = list(range(5, 11))                         # glue tab width
T_TAB = T                                    # glue tab thickness
A_LIST = list(range(100, 401, 50))                          # diaphragm spacing (used for shear buckling)

# =============================================================== MATERIAL AND SPAN
L = 1200.0                                   # support-to-support span [mm]
x = [float(i) for i in range(1201)]          # 1 mm steps along the span

E = 4000.0
MU = 0.2
SIG_T, SIG_C = 30.0, 6.0                     # tension / compression strength [MPa]
TAU_M, TAU_G = 4.0, 2.0                      # matboard shear / glue shear strength [MPa]

SHEET_AREA = 813.0 * 1016.0                  # matboard sheet area [mm^2]
SHEET_MASS = 750.0                           # matboard sheet mass [g]

AXLES = [52.0, 228.0, 392.0, 568.0, 732.0, 908.0]   # distance from train tail [mm]
TRAIN_LEN = 960.0


# =============================================================== TRAIN LOADING (your code)
def train_loads(case="LC1"):
    if case == "LC1":
        return [400.0 / 6.0] * 6
    if case == "LC2":
        f1, f2, loco = 135.0, 135.0, 182.0
        return [f1 / 2.0, f1 / 2.0, f2 / 2.0, f2 / 2.0, loco / 2.0, loco / 2.0]
    raise ValueError("CASE must be LC1 or LC2")


def shearmax_for_point_loads(p, P):
    """Shear force V and bending moment M at every x for point loads P at positions p."""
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
    return V, M


def worst_case_demands(case):
    """Largest shear force and bending moment over every train position, both directions."""
    P0 = train_loads(case)
    max_v = 0.0
    max_m = 0.0
    for P in (P0, list(reversed(P0))):
        tail = -TRAIN_LEN
        while tail <= L:
            p = [tail + off for off in AXLES]
            if any(0.0 <= p1 <= L for p1 in p):
                V, M = shearmax_for_point_loads(p, P)
                max_v = max(max_v, max(abs(v) for v in V))
                max_m = max(max_m, max(M))
            tail += 1.0
    return max_v, max_m, sum(P0)


# =============================================================== SECTION PROPERTIES (your code)
def rectangles(H, b_top, t_top, w_in, t_web, t_bot, b_tab, t_tab):
    """(width, y_bottom, y_top) of each part, measured up from the bottom of the section."""
    y_flange_bot = H - t_top
    return [
        (w_in, 0.0, t_bot),                                 # bottom plate
        (2.0 * t_web, t_bot, y_flange_bot),                 # both webs
        (2.0 * b_tab, y_flange_bot - t_tab, y_flange_bot),  # both glue tabs
        (b_top, y_flange_bot, H),                           # top flange
    ]


def section_properties(H, b_top, t_top, w_in, t_web, t_bot, b_tab, t_tab):
    rects = rectangles(H, b_top, t_top, w_in, t_web, t_bot, b_tab, t_tab)

    A = 0.0
    first_mom = 0.0
    for w, y0, y1 in rects:
        area = w * (y1 - y0)
        A += area
        first_mom += area * 0.5 * (y0 + y1)
    ybar = first_mom / A

    I = 0.0
    for w, y0, y1 in rects:
        h = y1 - y0
        ymid = 0.5 * (y0 + y1)
        I += w * h ** 3 / 12.0 + w * h * (ymid - ybar) ** 2

    def q_below(yq):
        total = 0.0
        for w, y0, y1 in rects:
            top = min(y1, yq)
            h = max(top - y0, 0.0)
            total += w * h * (y0 + 0.5 * h - ybar)
        return abs(total)

    Q_cent = q_below(ybar)
    Q_glue = q_below(H - t_top)         # area above the glue plane = the top flange
    return A, ybar, I, Q_cent, Q_glue, H - ybar, ybar


def plate_buckling(k, t, b):
    return k * math.pi ** 2 * E / (12.0 * (1.0 - MU ** 2)) * (t / b) ** 2


def fos_val(cap, demand):
    return math.inf if abs(demand) <= 1e-12 else cap / demand


# =============================================================== ONE DESIGN
def analyse(H, b_top, t_top, w_in, t_web, t_bot, b_tab, a, max_v, max_m, train_weight):
    """Return a dict of everything about one geometry, or None if it is not a valid shape."""
    h_web = H - t_top - t_bot            # clear web height
    b_mid = w_in - 2.0 * t_web           # clear width between the webs
    b_over = (b_top - w_in) / 2.0        # flange overhang past each web
    if h_web < 10 or b_mid < 10 or b_over < 0:
        return None

    A, ybar, I, Q_cent, Q_glue, y_top, y_bot = section_properties(
        H, b_top, t_top, w_in, t_web, t_bot, b_tab, T_TAB)

    # applied stresses from the worst-case moment and shear
    sig_top = max_m * y_top / I
    sig_bot = max_m * y_bot / I
    tau_cent = max_v * Q_cent / (I * 2.0 * t_web)
    tau_glue = max_v * Q_glue / (I * 2.0 * b_tab)

    # buckling capacities
    cap_mid = plate_buckling(4.0, t_top, b_mid)                                # flange middle
    cap_over = math.inf if b_over < 1 else plate_buckling(0.425, t_top, b_over)  # flange overhang
    b_web_comp = H - t_top - ybar                                               # compressed web depth
    cap_web = math.inf if b_web_comp < 1 else plate_buckling(6.0, t_web, b_web_comp)
    tau_buck = 5.0 * math.pi ** 2 * E / (12.0 * (1.0 - MU ** 2)) * (
        (t_web / h_web) ** 2 + (t_web / a) ** 2)

    fos = {
        "FOS tension": fos_val(SIG_T, sig_bot),
        "FOS compression": fos_val(SIG_C, sig_top),
        "FOS buckling flange middle": fos_val(cap_mid, sig_top),
        "FOS buckling flange overhang": fos_val(cap_over, sig_top),
        "FOS buckling web": fos_val(cap_web, sig_top),
        "FOS matboard shear": fos_val(TAU_M, tau_cent),
        "FOS glue shear": fos_val(TAU_G, tau_glue),
        "FOS shear buckling": fos_val(tau_buck, tau_cent),
    }
    governing = min(fos, key=fos.get)
    min_fos = fos[governing]
    p_fail = min_fos * train_weight

    # matboard used: every layer of width w over the built length, plus the diaphragms
    layers_width = (w_in * t_bot + 2.0 * h_web * t_web + 2.0 * b_tab * T_TAB
                    + b_top * t_top) / T
    area = layers_width * BRIDGE_LEN + N_DIAPH * b_mid * h_web
    mass = area * SHEET_MASS / SHEET_AREA                 # grams
    strength_to_weight = p_fail / (mass / 1000.0 * 9.81)  # failure load / bridge weight

    row = {
        "H (mm)": H, "Top flange width (mm)": b_top, "Top flange thickness (mm)": t_top,
        "U width (mm)": w_in, "Web thickness each (mm)": t_web,
        "Bottom thickness (mm)": t_bot, "Glue tab width (mm)": b_tab,
        "Glue tab thickness (mm)": T_TAB, "Diaphragm spacing (mm)": a,
        "ybar (mm)": ybar, "I (mm^4)": I, "Q centroid (mm^3)": Q_cent, "Q glue (mm^3)": Q_glue,
    }
    row.update(fos)
    row.update({
        "Min FOS": min_fos, "Governing mode": governing.replace("FOS ", ""),
        "Failure load (N)": p_fail, "Matboard area (mm^2)": area, "Mass (g)": mass,
        "Strength-to-weight": strength_to_weight,
        "Fits in sheet": "yes" if area <= USABLE * SHEET_AREA else "no",
    })
    return row


# =============================================================== SPREADSHEET
def write_sheet(ws, rows, columns):
    ws.append(["Rank"] + columns)
    for rank, row in enumerate(rows, start=1):
        ws.append([rank] + [row[c] for c in columns])

    header_fill = PatternFill("solid", start_color="1F3864")
    for cell in ws[1]:
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    ws.row_dimensions[1].height = 45

    for r in ws.iter_rows(min_row=2):
        for cell in r:
            cell.font = Font(name="Arial")
    for col_idx, name in enumerate(["Rank"] + columns, start=1):
        letter = get_column_letter(col_idx)
        ws.column_dimensions[letter].width = 13
        for r in range(2, ws.max_row + 1):
            c = ws.cell(row=r, column=col_idx)
            if name in ("I (mm^4)", "Q centroid (mm^3)", "Q glue (mm^3)", "Matboard area (mm^2)"):
                c.number_format = "#,##0"
            elif name == "Failure load (N)" or name == "Mass (g)":
                c.number_format = "0"
            elif isinstance(c.value, float):
                c.number_format = "0.00"
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


def main():
    print(f"Finding the worst-case shear and moment for {CASE} (takes a few seconds)...")
    max_v, max_m, train_weight = worst_case_demands(CASE)
    print(f"  max shear = {max_v:.1f} N, max moment = {max_m:.0f} N*mm, train = {train_weight:.0f} N")

    rows = []
    for H, b_top, t_top, w_in, t_web, t_bot, b_tab, a in product(
            H_LIST, B_TOP_LIST, T_TOP_LIST, W_IN_LIST, T_WEB_LIST, T_BOT_LIST, B_TAB_LIST, A_LIST):
        if w_in > b_top:
            continue
        row = analyse(float(H), float(b_top), t_top, float(w_in), t_web, t_bot,
                      float(b_tab), float(a), max_v, max_m, train_weight)
        if row and (row["Fits in sheet"] == "yes" or not ONLY_DESIGNS_THAT_FIT):
            rows.append(row)
    print(f"  {len(rows)} designs kept")

    columns = [c for c in rows[0]]
    by_fos = sorted(rows, key=lambda r: (-r["Min FOS"], -r["Strength-to-weight"]))
    by_sw = sorted(rows, key=lambda r: (-r["Strength-to-weight"], -r["Min FOS"]))

    wb = Workbook()
    ws1 = wb.active
    ws1.title = "By failure FOS"
    write_sheet(ws1, by_fos, columns)
    write_sheet(wb.create_sheet("By strength-to-weight"), by_sw, columns)

    # reference: Design 0 under the same loads
    d0 = analyse(76.27, 100.0, T, 80.0, T, T, 5.0, 400.0, max_v, max_m, train_weight)

    notes = wb.create_sheet("Assumptions")
    lines = [
        ("Load case", CASE + f" ({train_weight:.0f} N train); worst shear {max_v:.1f} N, worst moment {max_m:.0f} N*mm"),
        ("Cross-section", "Constant along the span. Extra layers are full-width laminations."),
        ("Failure load", "Min FOS x train weight (base-case train; later passes use heavier cars)"),
        ("Strength-to-weight", "Failure load / bridge weight, where weight = mass x 9.81"),
        ("Mass", f"Matboard area x {SHEET_MASS:.0f} g / {SHEET_AREA:.0f} mm^2. Ignores glue."),
        ("Usable sheet fraction", f"{USABLE:.0%} (guess for waste and splice). 'Fits in sheet' uses this."),
        ("Diaphragms", f"{N_DIAPH} diaphragms, each (U width - 2 webs) x web height"),
        ("Not modelled", "Splice, local wheel loading, stress concentrations, glue peeling"),
        ("Web / flange buckling widths", "Flange middle b = clear width between webs; overhang b = (flange width - U width)/2; web b = depth above the centroid"),
        ("Design 0 reference", f"Min FOS {d0['Min FOS']:.2f} ({d0['Governing mode']}), failure load {d0['Failure load (N)']:.0f} N, mass {d0['Mass (g)']:.0f} g"),
    ]
    notes.append(["Item", "Note"])
    for line in lines:
        notes.append(list(line))
    for cell in notes[1]:
        cell.font = Font(name="Arial", bold=True)
    for r in notes.iter_rows(min_row=2):
        for cell in r:
            cell.font = Font(name="Arial")
    notes.column_dimensions["A"].width = 30
    notes.column_dimensions["B"].width = 120

    out_path = Path.home() / "Downloads" / "bridge_designs.xlsx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    print(f"Saved {out_path}")
    best = by_fos[0]
    print(f"Best by FOS: min FOS {best['Min FOS']:.2f} ({best['Governing mode']}), "
          f"{best['Failure load (N)']:.0f} N, {best['Mass (g)']:.0f} g")


if __name__ == "__main__":
    main()