import math
import matplotlib.pyplot as gra

def reaction_forces(x, axle_loads): 
    '''
    Helper function for reactions.
    Take:
        location of front axle from left side of bridge (mm).
        load at each axle (front to back), as a 6-element list (N)
    Return (left reaction force (N), right reaction force (N)).
    '''
    distances = [0, 176, 340, 516, 680, 856] # distance from axles to front axle (mm)

    # magnitude of sum of moments about left/right support of bridge, excluding other reaction force (N mm)
    # (set to moment by self-weight first)
    moments_l = .750 * 9.81 * 1200/2 # load * distance to left support
    moments_r = .750 * 9.81 * 1200/2 # load * distance to right support

    for i in range(len(distances)):
        if  0 <= x - distances[i] <= 1200:
            # add moment caused by axle
            moments_l += axle_loads[i] * (x - distances[i])
            moments_r += axle_loads[i] * (1200 - (x - distances[i]))

    # moment by supports is equal to (sum of external moments about other support) to preserve equilibrium
    # divide by distance from other pivot (1200 mm) to find force (N)
    R_l = moments_r / 1200
    R_r = moments_l / 1200

    return R_l, R_r

def shear_force(x):
    '''
    Helper function to find list of y values for shear.
    Take location of front axle from left side of bridge (mm).
    Return list of shear forces along bridge at 1 mm intervals (N).
    '''
    w = 7.35 / 1200 # uniform load due to self-weight of bridge (N/mm)
    Distances = [0, 176, 340, 516, 680, 856] # distance from axle in question to front axle (mm)
    Loads_amount = [1, 2, 3, 4, 5, 6]
    R_l, R_r = reaction_forces(x)
    load_index = -1
    shear_y = [] # list of shear force at 1 mm intervals (N)
    shear_cur_point = 0 # shear at current point (N)

    for i in range(1201):
        shear_cur_point = R_l - (w * i) # add shear from reaction force and self weight (N)

        for j in range(len(Distances)):
            if 0 <= x - Distances[j] <= i:
                load_index += 1

        if load_index != -1:
            shear_cur_point -= Loads_amount[load_index] * 66.7 # add shear from axles (N)

        shear_y.append(shear_cur_point)
        load_index = -1

    return shear_y

def shear_envelope():
    '''
    Helper function to find the numerical value of min and max shear at each point.
    Return list of min ("most negative") and max ("most positive") shear at 1 mm increments (N)
    '''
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
    '''
    Graph shear envelope.
    '''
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

def bending_moments(x):
    '''
    Helper function to find list of y values for bending moments.
    Take location of front axle from left side of bridge (mm).
    Return list of bending moments along bridge at 1 mm intervals (N mm).
    '''
    shear_y = shear_force(x) # list of shear force at 1 mm intervals (N)
    cur_moment = [0] # moment is zero when x = 0
    area = 0 # area under SFD (N mm)
    dx = 1 # interval (mm)

    w = 7.35 / 1200 # uniform load due to self weight of the bridge (N/mm)

    for i in range(1, 1201):
        area += shear_y[i-1] * dx - (w * dx * dx / 2) # left riemann sum with rectangles subtracting triangle from udl

        cur_moment.append(area) # add TOTAL area under SFD up to this point

    return cur_moment

def bending_moment_envelope():
    '''
    Helper function to find the numerical value of max bending moment at each point (N mm).
    Don't need to consider min because only sagging occurs.
    Return list of max bending moments at 1 mm intervals (N mm).
    '''
    max_bm = [-math.inf] * 1201
    cur_bm = None

    for x in range(2057):
        cur_bm = bending_moments(x)

        for i in range(len(cur_bm)):
            if cur_bm[i] > max_bm[i]:
                max_bm[i] = cur_bm[i]

    return max_bm

def bending_moment_envelope_graph():
    '''
    Graph bending moment envelope.
    '''
    max_bm = bending_moment_envelope()
    x_value = list(range(1201))
    gra.plot(x_value, max_bm, label="Maximum Bending Moment ")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Bending Moment (N mm)")
    gra.title("Bending Moment Envelope")
    gra.legend()
    gra.grid(True)
    gra.show()



