'''
separate test file to run any functions
'''

import geometrySearch
import SFE_and_BME
import test_to_failure

if __name__ == "__main__":
    #loads = [66.7, 66.7, 66.7, 66.7, 66.7, 66.7] # modify as necessary
    #SFE_and_BME.shear_envelope_graph(loads, load_case="Load Case 1: ")
    #SFE_and_BME.bending_moment_envelope_graph(loads, load_case="Load Case 1: ")


    #x = 1028
    #print(SFE_and_BME.reaction_forces(x, loads))
    #shear = SFE_and_BME.shear_force(x, loads)
    #SFE_and_BME.shear_force_diagram(x, loads, load_case="Load Case 2: ")
    #SFE_and_BME.bending_moment_diagram(x, loads, load_case="Load Case 1: ")

    # test load case 2 with chosen cross section
    #failure_loads = test_to_failure.test_LC2(100, 120, 2.54, 1.27, 29, 1.27, 8, 1.27, 400)
    #failure_weight = test_to_failure.train_weight(failure_loads)
    #print("Failure Axle Loads:", failure_loads)
    #print("Failure Train Weight:", failure_weight)


    # check failure axle loads w/ SFE and BME
    failure_loads = [203.8435, 203.8435, 146.65, 146.65, 161.31500000000003, 161.31500000000003]
    SFE_and_BME.bending_moment_envelope_graph(failure_loads, "Failure Load: ")
    SFE_and_BME.shear_envelope_graph(failure_loads, "Failure Load: ")
