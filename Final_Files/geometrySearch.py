import math
import matplotlib.pyplot as gra

#assume that we are given a list of the bending moments
#and shear force along each mm of the bridge


#a list of the worst case shears
#considering every position of the train on the bridge
#worstCaseShear = shear_envelope()

#a list of the worst case moments
#considering every position of the train on the bridge
#worstCaseMoments = bending_moment_envelope()

worstCaseShears = [307.78208333333333]
worstCaseMoments = [79200.50597083333]

#initializing the properties of the bridge

#constant properties
bridgeLength = 1250 # length of bridge (mm)
E = 4000 # Young's Modulus (MPa)
v = 0.2 # Poisson's Ratio (dimensionless)

tensionStrength, compressiveStrength = 30.0, 6.0 # (MPa)
matboardShear = 4.0 # (MPa)
glueShearStrength = 2.0 # (MPa)

def analyseGeometry(sectionHeight, flangeWidth, flangeThickness,
                    webThickness, outsideYou, bottomPlateThickness,
                    glueTabWidth, glueTabThickness, a,
                    worstCaseShears, worstCaseMoments):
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
        worstCaseShears: _____
        worstCaseMoments: _____
    '''
    
    #constant properties
    bridgeLength = 1250
    E = 4000
    v = 0.2

    tensionStrength, compressiveStrength = 30.0, 6.0
    matboardShear = 4.0
    glueShearStrength = 2.0

    #calculating properties

    webHeight = sectionHeight - bottomPlateThickness - flangeThickness
    bottomPlateWidth = flangeWidth - (2 * outsideYou)

    #calculating area
    flangeArea = flangeWidth * flangeThickness
    webArea = 2 * (webThickness * webHeight)
    glueTabArea = 2 * (glueTabWidth * glueTabThickness)
    bottomPlateArea = (bottomPlateWidth * bottomPlateThickness)

    #Note: all y's are calculated from bottom
    yFlange = sectionHeight - (flangeThickness / 2)
    yWeb = bottomPlateThickness + (webHeight / 2)
    yGlueTab = sectionHeight - flangeThickness - (glueTabThickness / 2)
    ybottomPlate = bottomPlateThickness / 2

    #calculating ybar
    totalArea = flangeArea + webArea + glueTabArea + bottomPlateArea

    yBar = ((flangeArea * yFlange) + (webArea * yWeb) + (glueTabArea * yGlueTab) +(bottomPlateArea * ybottomPlate)) / totalArea

    #calculating I for each part, then adding them together
    I_flange = (
        flangeWidth * flangeThickness**3 / 12
        + flangeArea * (yFlange - yBar)**2
    )

    I_webs = (
        2 * webThickness * webHeight**3 / 12
        + webArea * (yWeb - yBar)**2
    )

    I_tabs = (
        2 * glueTabWidth * glueTabThickness**3 / 12
        + glueTabArea * (yGlueTab - yBar)**2
    )

    I_bottom = (
        bottomPlateWidth * bottomPlateThickness**3 / 12
        + bottomPlateArea * (ybottomPlate - yBar)**2
    )

    I = I_flange + I_webs + I_tabs + I_bottom

    #calculating c
    cTop = sectionHeight - yBar
    cBottom = yBar

    def compressiveStress(worstCaseMoments):
        compressiveStressList = []
        for m in worstCaseMoments:
            stress = (m * cTop) / I
            compressiveStressList.append(stress)

        return compressiveStressList

    def tensileStress(worstCaseMoments):
        tensileStressList = []
        for m in worstCaseMoments:
            stress = (m * cBottom) / I
            tensileStressList.append(stress)
            
        return tensileStressList

    def compressiveStressFOS(compressiveStressList):
        oneFOS = []
        for s in compressiveStressList:
            FOS = compressiveStrength / s
            oneFOS.append(FOS)
        return oneFOS


    def tensileStressFOS(tensileStressList):
        twoFOS = []
        for s in tensileStressList:
            FOS = tensionStrength / s
            twoFOS.append(FOS)
        return twoFOS
            


    #initializing the critical stress for this case

    b = bottomPlateWidth - 2 * webThickness

    criticalFlangeBetweenWebs = (
        (4 * math.pi**2 * E) / (12 * (1 - v**2))
        * (flangeThickness / b)**2
    )

    def topFlangeBetweenWebs(compressiveStressList, criticalFlangeBetweenWebs):
        threeFOS = []
        for s in compressiveStressList:
            FOS = criticalFlangeBetweenWebs / s
            threeFOS.append(FOS)
        return threeFOS

    #initializing the critical stress for this case
    criticalOverhang = (
        (0.425 * math.pi**2 * E) / (12 * (1 - v**2))
        * (flangeThickness / outsideYou)**2
    )

    def overhang(compressiveStressList, criticalOverhang):
        fourFOS = []
        for s in compressiveStressList:
            FOS = criticalOverhang / s
            fourFOS.append(FOS)
        return fourFOS

    #compressedWebHeight is the height ABOVE the neutral axis
    compressedWebHeight = sectionHeight - flangeThickness - yBar

    criticalWeb = (
        (6 * math.pi**2 * E) / (12 * (1 - v**2))
        * (webThickness / compressedWebHeight)**2
    )

    def webCompression(compressiveStressList, criticalWeb):
        fiveFOS = []
        for s in compressiveStressList:
            FOS = criticalWeb / s
            fiveFOS.append(FOS)
        return fiveFOS

    #calculating Q
    Q_flange = flangeArea * (yFlange - yBar)
    Q_tabs = glueTabArea * (yGlueTab - yBar)
    upperWebArea = 2 * webThickness * compressedWebHeight
    Q_webs = upperWebArea * (compressedWebHeight / 2)

    Q = Q_flange + Q_tabs + Q_webs
    b = webThickness * 2

    def matBoardShear(worstCaseShears, Q, I, b):
        sixFOS = []
        for s in worstCaseShears:
            shearStress = (s * Q / (I * b))
            FOS = matboardShear / shearStress
            sixFOS.append(FOS)
        return sixFOS

    bondedWidth = 2 * glueTabWidth
    Q_glue = Q_flange

    def glueShear(worstCaseShears, Q_glue, I, bondedWidth):
        sevenFOS = []
        for s in worstCaseShears:
            shearStress = (s * Q_glue / (I * bondedWidth))
            FOS = glueShearStrength / shearStress
            sevenFOS.append(FOS)
        return sevenFOS

    #setup for shear buckling

    criticalShearBuckling = (
        (5 * math.pi**2 * E) / (12 * (1 - v**2))
        * (
            (webThickness / webHeight)**2
            + (webThickness / a)**2
        )
    )

    def shearBuckling(worstCaseShears, Q, I, b, criticalShearBuckling):
        eightFOS = []
        for s in worstCaseShears:
            shearStress = (s * Q / (I * b))
            FOS = criticalShearBuckling / shearStress
            eightFOS.append(FOS)
        return eightFOS
    #calling functions

    compressionStresses = compressiveStress(worstCaseMoments)
    tensionStresses = tensileStress(worstCaseMoments)

    

    oneFOS = compressiveStressFOS(compressionStresses)

    twoFOS = tensileStressFOS(tensionStresses)

    threeFOS = topFlangeBetweenWebs(
        compressionStresses, criticalFlangeBetweenWebs
    )

    fourFOS = overhang(compressionStresses, criticalOverhang)

    fiveFOS = webCompression(compressionStresses, criticalWeb)

    sixFOS = matBoardShear(worstCaseShears, Q, I, b)

    sevenFOS = glueShear(worstCaseShears, Q_glue, I, bondedWidth)

    eightFOS = shearBuckling(
        worstCaseShears, Q, I, b, criticalShearBuckling
    )
    minimumFOS = min(
        min(oneFOS),
        min(twoFOS),
        min(threeFOS),
        min(fourFOS),
        min(fiveFOS),
        min(sixFOS),
        min(sevenFOS),
        min(eightFOS)
    )

    
    #print("minimum FOS:", minimumFOS)
    return minimumFOS

if __name__ == '__main__':
    sectionHeightOptions = [80, 100, 120, 140]
    topFlangeWidthOptions = [100, 120]
    flangeThicknessOptions = [1.27, 2.54, 3.81]
    webThicknessOptions = [1.27, 2.54]
    bottomPlateThicknessOptions = [1.27]
    glueTabWidthOptions = range(5, 11)
    glueTabThicknessOptions = [1.27]

    usableArea = 0.9 #change on how good we think we can do

    bestFOS = -math.inf
    bestGeometry = None

    diaphramSpacingOptions = [100, 200, 300, 400, 500, 600]
    for a in diaphramSpacingOptions:
        for sectionHeight in sectionHeightOptions:
            for flangeWidth in topFlangeWidthOptions:
                for flangeThickness in flangeThicknessOptions:
                    for webThickness in webThicknessOptions:
                        for outsideYou in range((flangeWidth - 74) // 2, (flangeWidth - 60) // 2 + 1):
                            for bottomPlateThickness in bottomPlateThicknessOptions:
                                for glueTabWidth in glueTabWidthOptions:
                                    for glueTabThickness in glueTabThicknessOptions:
        
                                        bottomWidth = flangeWidth - 2 * outsideYou
                                        webHeight = sectionHeight - flangeThickness - bottomPlateThickness
                                        
                                        # matboard area: width x (thickness / 1.27) x bridge length
                                        layerWidth = (flangeWidth * flangeThickness
                                                    + bottomWidth * bottomPlateThickness
                                                    + 2 * webHeight * webThickness
                                                    + 2 * glueTabWidth * glueTabThickness) / 1.27
                                        numDiaphragms = 1200 // a + 1
                                        matboardArea = (layerWidth * bridgeLength
                                                        + numDiaphragms * (bottomWidth - 2 * webThickness) * webHeight)
        
                                        if matboardArea > usableArea * 813 * 1016:      # does not fit in one sheet (0.9 is an estimate of how much we can use)
                                            continue
        
        
                                        currentFOS = analyseGeometry(
                                            sectionHeight,
                                            flangeWidth,
                                            flangeThickness,
                                            webThickness,
                                            outsideYou,
                                            bottomPlateThickness,
                                            glueTabWidth,
                                            glueTabThickness,
                                            a,
                                            worstCaseShears,
                                            worstCaseMoments
                                        )
        
                                        if currentFOS > bestFOS:
                                            bestFOS = currentFOS
        
                                            bestGeometry = {
                                                "sectionHeight": sectionHeight,
                                                "flangeWidth": flangeWidth,
                                                "flangeThickness": flangeThickness,
                                                "webThickness": webThickness,
                                                "outsideYou": outsideYou,
                                                "bottomPlateThickness": bottomPlateThickness,
                                                "glueTabWidth": glueTabWidth,
                                                "glueTabThickness": glueTabThickness,
                                                "diaphragmSpacing": a,
                                                "matboardArea": matboardArea
                                            }

    print("Best minimum FOS:", bestFOS)
    print("Best geometry:", bestGeometry)
    print("Usable Area:", str(100*usableArea) + "%")




            


            



