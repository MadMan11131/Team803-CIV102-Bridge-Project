import math
import matplotlib.pyplot as gra

def reaction_forces(x, axle_loads):
    '''
    Find left and right reactions.
    Parameters:
        x:          location of front axle from left side of bridge (mm);
        axle_loads: load at each axle (front to back), as a 6-element list (N).
    Return as a tuple: left reaction force (N), right reaction force (N).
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

def shear_force(x, axle_loads):
    '''
    Find list of y values for shear.
    Parameters:
        x:          location of front axle from left side of bridge (mm);
        axle_loads: load at each axle (front to back), as a 6-element list (N)
    Return list of shear forces along bridge at 1 mm intervals (N).
    '''
    w = .750 * 9.81 / 1200 # uniform load due to self-weight of bridge (N/mm)
    distances = [0, 176, 340, 516, 680, 856] # distance from axle in question to front axle (mm)
    #Loads_amount = [1, 2, 3, 4, 5, 6]
    R_l, R_r = reaction_forces(x, axle_loads)
    load_index = -1
    shear_y = [] # list of shear force at 1 mm intervals (N)
    shear_cur_point = 0 # shear at current point (N)

    # calculate shear from the left support to x
    for i in range(1201):
        shear_cur_point = R_l - (w * i) # add shear from reaction force and self weight (N)

        # add shear from axles
        for j in range(len(distances)):
            if 0 <= x - distances[j] <= i:
                shear_cur_point -= axle_loads[j]

        shear_y.append(shear_cur_point)
        load_index = -1

    # check with right reaction force to ensure shear forces are valid
    if abs(shear_cur_point + R_r) > 0.1:
        print(f"SFD Error: Not in vertical equilibrium. Final Shear Force is {R_r + shear_cur_point}")

    return shear_y

def shear_force_diagram(x, axle_loads, load_case=''):
    '''
    Graph shear force diagram (SFD).
    Parameters:
        x:          location of front axle from left side of bridge (mm);
        axle_loads: load at each axle (front to back), as a 6-element list (N).
        load_case:  load case description (string, to put on graph title).
    Return None.
    '''

    x_value = list(range(1201))
    shear = shear_force(x, axle_loads)

    gra.plot(x_value, shear, label="Shear Force (N)")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Shear force (N)")
    gra.title(load_case + f"Shear Force Diagram for x = {x} mm")
    gra.legend()
    gra.grid(True)
    gra.show()

def shear_envelope(axle_loads):
    '''
    Find numerical value of min and max shear at each point as the train crosses.
    Parameters:
        axle_loads: load at each axle (front to back), as a 6-element list (N);
    Return list of min ("most negative") and max ("most positive") shear at 1 mm increments (N).
    '''
    min_shear = [math.inf] * 1201
    max_shear = [-math.inf] * 1201 #so we can compare each element of our list
    cur_shear = None

    for x in range(2057):
        cur_shear = shear_force(x, axle_loads)

        for i in range(len(cur_shear)):
            if cur_shear[i] > max_shear[i]:
                max_shear[i] = cur_shear[i]

            if cur_shear[i] < min_shear[i]:
                min_shear[i] = cur_shear[i]


    return max_shear, min_shear

def shear_envelope_graph(axle_loads, load_case=''):
    '''
    Graph shear envelope.
    Parameters:
        axle_loads: load at each axle (front to back), as a 6-element list (N);
        load_case:  load case description (string, to put on graph title).
    Return None.
    '''
    max_shear, min_shear = shear_envelope(axle_loads)
    x_value = list(range(1201))

    gra.plot(x_value, max_shear, label="Maximum shear")
    gra.plot(x_value, min_shear, label="Minimum shear")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Shear force (N)")
    gra.title(load_case + "Shear Force Envelope")
    gra.legend()
    gra.grid(True)
    gra.show()

def bending_moments(x, axle_loads):
    '''
    Find list of y values for bending moments.
    Parameters:
        x:          location of front axle from left side of bridge (mm);
        axle_loads: load at each axle (front to back), as a 6-element list (N).
    Return list of bending moments along bridge at 1 mm intervals (N mm).
    '''
    shear_y = shear_force(x, axle_loads) # list of shear force at 1 mm intervals (N)

    # list of moments at 1 mm intervals (N mm)
    moments = [0] # moment is zero when x = 0

    area = 0 # area under SFD (N mm)
    dx = 1 # interval (mm)

    w = .750 * 9.81 / 1200 # uniform load due to self weight of the bridge (N/mm)

    for i in range(1, 1201):
        # left riemann sum with rectangles subtracting triangle from UDL (N mm)
        area += shear_y[i-1] * dx - (w * dx * dx / 2)

        moments.append(area) # moment at location i = TOTAL area under SFD up to this point

    return moments

def bending_moment_diagram(x, axle_loads, load_case=''):
    '''
    Graph bending moment diagram (SFD).
    Parameters:
        x:          location of front axle from left side of bridge (mm);
        axle_loads: load at each axle (front to back), as a 6-element list (N).
        load_case:  load case description (string, to put on graph title).
    Return None.
    '''

    x_value = list(range(1201))
    moments = bending_moments(x, axle_loads)

    gra.plot(x_value, moments, label="Bending Moment (N mm)")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Bending Moment Diagram (N mm)")
    gra.title(load_case + f"Bending Moment Diagram for x = {x} mm")
    gra.legend()
    gra.grid(True)
    gra.gca().invert_yaxis() # invert y-axis for sign convention
    gra.show()

def bending_moment_envelope(axle_loads):
    '''
    Find the numerical value of max bending moment at each point (N mm).
    Don't need to consider min because only sagging occurs.
    Parameters:
        axle_loads: load at each axle (front to back), as a 6-element list (N).
    Return list of max bending moments at 1 mm intervals (N mm).
    '''
    max_bm = [-math.inf] * 1201
    cur_bm = None

    for x in range(2057):
        cur_bm = bending_moments(x, axle_loads)

        for i in range(len(cur_bm)):
            if cur_bm[i] > max_bm[i]:
                max_bm[i] = cur_bm[i]

    return max_bm

def bending_moment_envelope_graph(axle_loads, load_case=''):
    '''
    Graph bending moment envelope (BMD).
    Parameters:
        axle_loads: load at each axle (front to back), as a 6-element list (N).
        load_case:  load case description (string, to put on graph title).
    Return None.
    '''
    max_bm = bending_moment_envelope(axle_loads)
    x_value = list(range(1201))
    gra.plot(x_value, max_bm, label="Maximum Bending Moment (N mm)")
    gra.xlabel("Position along bridge (mm)")
    gra.ylabel("Bending Moment (N mm)")
    gra.title(load_case + "Bending Moment Envelope")
    gra.legend()
    gra.grid(True)
    gra.gca().invert_yaxis() # invert y-axis for sign convention
    gra.show()

def max_shear_and_moment(axle_loads):
    '''
    Find the largest shear force and largest bending moment anywhere on the bridge.
    Parameters:
        axle_loads: load at each axle (front to back), as a 6-element list (N).
    Return as a tuple: max shear force (N), max bending moment (N mm).
    '''
    max_shear, min_shear = shear_envelope(axle_loads)
    max_bm = bending_moment_envelope(axle_loads)

    # shear can be positive or negative, so take whichever has the bigger size
    biggest_shear = max(max(max_shear), -min(min_shear))
    biggest_moment = max(max_bm)

    return biggest_shear, biggest_moment

#print(max_shear_and_moment([91, 91, 67.5, 67.5, 67.5, 67.5]))