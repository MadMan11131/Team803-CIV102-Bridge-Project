'''
separate test file to run any functions
'''

import SFE_and_BME

if __name__ == "__main__":
    #shear_envelope_graph()
    #bending_moment_envelope_graph()

    loads = [66.7, 66.7, 66.7, 66.7, 66.7, 66.7] # modify as necessary
    print(SFE_and_BME.reaction_forces(-1, loads))