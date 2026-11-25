import math
import matplotlib.pyplot as gra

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

if __name__ == "__main__":
    shear_envelope_graph()
    bending_moment_envelope_graph()