'''
separate test file to run any functions
'''

import Final_Files.SFE_and_BME as SFE_and_BME

if __name__ == "__main__":
    loads = [66.7, 66.7, 66.7, 66.7, 66.7, 66.7] # modify as necessary
    SFE_and_BME.shear_envelope_graph(loads, load_case="Load Case 1: ")
    SFE_and_BME.bending_moment_envelope_graph(loads, load_case="Load Case 1: ")


    x = 1028
    #print(SFE_and_BME.reaction_forces(x, loads))
    #shear = SFE_and_BME.shear_force(x, loads)
    #SFE_and_BME.shear_force_diagram(x, loads, load_case="Load Case 2: ")
    #SFE_and_BME.bending_moment_diagram(x, loads, load_case="Load Case 1: ")
