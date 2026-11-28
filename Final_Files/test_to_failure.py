import geometrySearch
import SFE_and_BME

def test_LC2(sectionHeight, flangeWidth, flangeThickness,
                    webThickness, outsideYou, bottomPlateThickness,
                    glueTabWidth, glueTabThickness, a, load_increment=10.0):
    '''
    Given the cross-section details, calculate the load at failure according to Load Case 2
    Parameters:
        section Height:       total height of cross-section (mm)
        flangeWidth:          width of top deck (mm)
        flangeThickness:      thickness of top deck (mm)
        webThickness:         how much of the flange is outside the middle U part (mm)
        bottomPlateThickness: bottom plate thickness (mm)
        glueTabThickness:     glue tab width (mm)
        a:                    diaphragm spacing (mm)
        load_increment:       increment in middle load for subsequent loadings. (N)
    Return a list of loads that cause failure
    '''


    # define initial axle loads
    locomotive_weight = 180.0 # base case locomotive weight (N)
    middle_weight = 133.3 # base case middle car weight (N)
    caboose_weight = 133.3 # base case caboose weight (N)
    loads = [locomotive_weight / 2.0, locomotive_weight / 2.0,
             middle_weight / 2.0, middle_weight / 2.0,
             caboose_weight / 2.0, caboose_weight / 2.0] # axle loads, from front to back (N)

    # calculate highest shear and moment
    max_shear, max_moment = SFE_and_BME.max_shear_and_moment(loads)

    # determine factor of safety for initial loads
    print("Analyzing geometry")
    FOS = geometrySearch.analyseGeometry(sectionHeight, flangeWidth, flangeThickness,
                    webThickness, outsideYou, bottomPlateThickness,
                    glueTabWidth, glueTabThickness, a,
                    [max_shear], [max_moment])

    while FOS > 1:
        # continue running until it fails

         # increase weight
        middle_weight += load_increment
        caboose_weight = middle_weight * 1.10
        locomotive_weight = middle_weight * 1.39
        loads = [locomotive_weight / 2.0, locomotive_weight / 2.0,
                    middle_weight / 2.0, middle_weight / 2.0,
                    caboose_weight / 2.0, caboose_weight / 2.0] # axle loads, from front to back (N)

        max_shear, max_moment = SFE_and_BME.max_shear_and_moment(loads)

        FOS = geometrySearch.analyseGeometry(sectionHeight, flangeWidth, flangeThickness,
                        webThickness, outsideYou, bottomPlateThickness,
                        glueTabWidth, glueTabThickness, a,
                        [max_shear], [max_moment])

        print("Current Load:", loads)
        print("Current FOS:", FOS)

    return loads



def train_weight(axle_loads):
    '''
    Given a list of the six axle loads, return the weight of the train.
    Parameters:
        axle_loads: a list of the six axle loads, from front to back (N)
    Return weight of the 3-car train (N)
    '''
    weight = 0
    for load in axle_loads:
        weight += load

    return weight