import math
import matplotlib.pyplot as gra

E = 4000.0
MU = 0.2
SIG_T = 30.0
SIG_C = 6.0
TAU_M = 4.0
TAU_G = 2.0

# Edit these to change geometry
h_total = 76.27 #height of full thing
n_top = 1 #layers on top
w_top = 100 #width of top track
w_tab = 5 #width of glue tab
w_bot = 80 #width of bottom length
a = 400 #diaphragm spacing

def reaction_forces(x): #helper function for reactions
    Distances = [0, 176, 340, 516, 680, 856, 1028]
    Loads_amount = [1, 2, 3, 4, 5, 6]
    R_l = 3.675
    R_r = 3.675 #self-weight of bridge
    load_number = 0

    if x > 1028:
        R_r, R_l = reaction_forces(2056 - x)
        return R_l, R_r

    if x < 1028:
        for i in range(len(Distances) - 1):
            if Distances[i] <= x < Distances[i + 1]:
                load_number = Loads_amount[i]
                break

    if x == 1028:
        load_number = 6

    R_r += (load_number * 66.7 * x - 66.7 * sum(Distances[:load_number]))/1200
    R_l += load_number * 66.7 - R_r + 3.675

    return R_l, R_r

def shear_force(x): #helper function to find list of y values for shear
    w = 7.35 / 1200
    Distances = [0, 176, 340, 516, 680, 856]
    Loads_amount = [1, 2, 3, 4, 5, 6]
    R_l, R_r = reaction_forces (x)
    load_index = -1
    shear_y = []
    shear_cur_point = 0

    for i in range(1201):
        shear_cur_point = R_l - (w * i)

        for j in range(len(Distances)):
            if 0 <= x - Distances[j] <= i:
                load_index += 1

        if load_index != -1:
            shear_cur_point -= Loads_amount[load_index] * 66.7

        shear_y.append(shear_cur_point)
        load_index = -1

    return shear_y

def shear_envelope(): #helper function to find the numerical value of min and max shear at each point
    min_shear = [math.inf] * 1201
    max_shear = [-math.inf] * 1201 #so we can compare each element of our list
    cur_shear = None

    for x in range(2057):
        cur_shear = shear_force(x)

        for i in range(len(cur_shear)):
            if cur_shear[i] > max_shear[i]:
                max_shear[i] = cur_shear[i]

            if cur_shear[i] < min_shear[i]:
                min_shear[i] = cur_shear[i]


    return max_shear, min_shear

def shear_envelope_graph():
    max_shear, min_shear = shear_envelope()
    x_value = list(range(1201))

    gra.plot(x_value, max_shear, label="Maximum shear")
    gra.plot(x_value, min_shear, label="Minimum shear")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Shear force (N)")
    gra.title("Shear Force Envelope")
    gra.legend()
    gra.grid(True)
    gra.show()

def bending_moments(x): #helper function to find list of y values for bending moments
    shear_y = shear_force(x)
    cur_moment = [0] #moment is zero when x = 0
    area = 0
    dx = 1

    w = 7.35 / 1200

    for i in range(1, 1201):
        area += shear_y[i-1] * dx - w * dx * dx / 2 #left riemann sum with rectangles subtractig triangle from udl

        cur_moment.append(area)

    return cur_moment

def bending_moment_envelope(): #helper function to find the numerical value of max bending moment at each point. Don't need to consider min because only sagging occurs.
    max_bm = [-math.inf] * 1201
    cur_bm = None

    for x in range(2057):
        cur_bm = bending_moments(x)

        for i in range(len(cur_bm)):
            if cur_bm[i] > max_bm[i]:
                max_bm[i] = cur_bm[i]

    return max_bm

def bending_moment_envelope_graph():
    max_bm = bending_moment_envelope()
    x_value = list(range(1201))
    gra.plot(x_value, max_bm, label="Maximum Bending Moment ")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Bending Moment (Nmm)")
    gra.title("Bending Moment Envelope")
    gra.legend()
    gra.grid(True)
    gra.show()

def geometry(h_total, n_top, w_top, w_tab, w_bot): #takes total height, number of layers of top, width of top, and width of glue tab, all in mm.
    t = 1.27
    t_top = t*n_top
    h_sides = h_total - t_top
    return [
        (w_bot - 2*t, t, t/2),            # bottom plate (width, height, y coordinate of cent as a tuple)
        (2*t, h_sides, h_sides/2),        # both webs
        (2.0 * w_tab, t, h_sides-(t/2)),  # both glue tabs
        (w_top, t_top, h_total-(t_top/2))    # top flange
    ]

def section_properties(h_total, n_top, w_top, w_tab, w_bot):
    geom = geometry(h_total, n_top, w_top, w_tab, w_bot)

    A = 0.0
    first_mom = 0.0
    for w, h, ymid in geom:
        area = w * h
        A += area
        first_mom += area * ymid

    b_top=100.0
    ybar = first_mom/A

    I = 0.0
    for w, h, ymid in geom:
        area = w * h
        I += w * (h ** 3) / 12.0 + area * ((ymid - ybar) ** 2)   # bh^3/12 + Ad^2

    def q_below(yq):
        total = 0.0
        for w, h, ymid in geom:
            y0 = ymid - h / 2
            y1 = ymid + h / 2
            top = y1 if y1 < yq else yq
            h_clipped = top - y0 if top - y0 > 0.0 else 0.0
            ymid_clipped = y0 + 0.5 * h_clipped
            total += w * h_clipped * (ymid_clipped - ybar)
        return abs(total)

    t = 1.27
    t_top = t * n_top
    y_glue = h_total - t_top
    Q_cent = q_below(ybar)
    Q_glue = q_below(y_glue)
    y_top = h_total - ybar
    y_bot = ybar
    return A, ybar, I, Q_cent, Q_glue, y_top, y_bot

def plate_buckling(k, t, b):
    return k * (math.pi ** 2) * E / (12.0 * (1.0 - MU ** 2)) * ((t / b) ** 2)

def fos_val(capacity, demand):
    if abs(demand) <= 1e-5:
        return math.inf
    return capacity/demand

def navier(m_max, y, I):
    return (m_max * y) / I

def factor_of_safety_calculations(step, h_total, n_top, w_top, w_tab, w_bot, diaphragm_spacing):
    A, ybar, I, Q_cent, Q_glue, y_top, y_bot = section_properties(h_total, n_top, w_top, w_tab, w_bot)
    max_shear, min_shear = shear_envelope()
    shear_max = max(max(max_shear), abs(min(min_shear)))
    global E, MU, SIG_C, SIG_T, TAU_M, TAU_G

    m_max = max(bending_moment_envelope())
    t = 1.27
    t_top = t*n_top
    t_bot = t
    b_web_total = 2.0 * t
    b_glue_total = 2.0 * w_tab
    w_between_webs = w_bot - 2.0 * t
    w_flange_overhang = (w_top - w_bot) / 2.0
    h_web_clear = h_total - t_top - t_bot
    h_web_comp = max(0.0, h_total - t_top - ybar)

    sig_buck_mid = plate_buckling(4.0, t_top, w_between_webs)
    sig_buck_over = plate_buckling(0.425, t_top, w_flange_overhang)
    sig_buck_web = plate_buckling(6.0, t, h_web_comp)
    sig_bot_max = m_max * y_bot / I
    sig_top_max = m_max * y_top / I
    tau_cent_max = shear_max * Q_cent / (I * b_web_total)
    tau_glue_max =shear_max * Q_glue / (I * b_glue_total)
    tau_buck = 5.0 * (math.pi ** 2) * E / (12.0 * (1.0 - MU ** 2)) * ((w_between_webs / h_web_clear) ** 2 + (w_between_webs / diaphragm_spacing) ** 2)

    values = {
    "tension": fos_val(SIG_T, sig_bot_max),
    "compression": fos_val(SIG_C, sig_top_max),
    "matboard shear": fos_val(TAU_M, tau_cent_max),
    "glue shear": fos_val(TAU_G, tau_glue_max),
    "buckle mid": fos_val(sig_buck_mid, sig_top_max),
    "buckle overhang": fos_val(sig_buck_over, sig_top_max),
    "buckle web": fos_val(sig_buck_web, sig_top_max),
    "buckle shear": fos_val(tau_buck, tau_cent_max),
    }

    return values


if __name__ == "__main__":
    print(section_properties(h_total, n_top, w_top, w_tab, w_bot))
    shear_envelope_graph()
    bending_moment_envelope_graph()
    print(factor_of_safety_calculations(1, h_total, n_top, w_top, w_tab, w_bot, a))