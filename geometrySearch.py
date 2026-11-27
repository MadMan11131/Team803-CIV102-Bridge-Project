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

#initializing the properties of the bridge

#constant properties
bridgeLength = 1250
E = 4000
v = 0.2

tensionStrength, compressiveStrength = 30.0, 6.0
matboardShear = 4.0
glueShearStrength = 2.0

#dimensions of the cross section - used to calculate properties
sectionHeight = 125

#diagphragm spacing
a = 100

flangeWidth = 40
flangeThickness = 5

webThickness = 5
outsideYou = 10

bottomPlateThickness = 5

glueTabWidth = 2
glueTabThickness = 3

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

print(yBar)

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

print(I)

#calculating c
cTop = sectionHeight - yBar
cBottom = yBar

def compressiveStress(worstCaseMoments):
    compressiveStressList = []
    global cTop
    for m in worstCaseMoments:
        stress = (m * cTop) / I
        compressiveStressList.append(stress)

    return compressiveStressList

def tensileStress(worstCaseMoments):
    tensileStressList = []
    global cBottom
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


def compressiveStressFOS(tensileStressList):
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



def analyseGeometry(sectionHeight, flangeWidth, flangeThickness,
                    webThickness, outsideYou, bottomPlateThickness,
                    glueTabWidth, glueTabThickness, a,
                    worstCaseShears, worstCaseMoments):

    
    #constant properties
    bridgeLength = 1250
    E = 4000
    v = 0.2

    tensionStrength, compressiveStrength = 30.0, 6.0
    matboardShear = 4.0
    glueShearStrength = 2.0

    #dimensions of the cross section - used to calculate properties
    sectionHeight = 125

    #diagphragm spacing
    a = 100

    flangeWidth = 40
    flangeThickness = 5

    webThickness = 5
    outsideYou = 10

    bottomPlateThickness = 5

    glueTabWidth = 2
    glueTabThickness = 3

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

    print(yBar)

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

    print(I)

    #calculating c
    cTop = sectionHeight - yBar
    cBottom = yBar

    def compressiveStress(worstCaseMoments):
        compressiveStressList = []
        global cTop
        for m in worstCaseMoments:
            stress = (m * cTop) / I
            compressiveStressList.append(stress)

        return compressiveStressList

    def tensileStress(worstCaseMoments):
        tensileStressList = []
        global cBottom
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

    

    oneFOS = [
        compressiveStressFOS(compressiveStrength, s)
        for s in compressionStresses
    ]

    twoFOS = [
        tensileStressFOS(tensionStrength, s)
        for s in tensionStresses
    ]

    threeFOS = topFlangeBetweenWebs(
        compressionStresses, criticalFlangeBetweenWebs
    )

    fourFOS = overhang(compressionStresses, criticalOverhang)

    fiveFOS = webCompression(worstCaseMoments, criticalWeb)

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

    

    return minimumFOS


sectionHeightOptions = [80, 100, 120]
flangeWidthOptions = range(55, 86, 2)
flangeThicknessOptions = [1.27, 2.54]
webThicknessOptions = [1.27]
outsideYouOptions = range(1, 11)
bottomPlateThicknessOptions = [1.27, 2.54]
glueTabWidthOptions = range(1, 11)
glueTabThicknessOptions = [1.27, 2.54]

bestFOS = -math.inf
bestGeometry = None

a = 100

for sectionHeight in sectionHeightOptions:
    for flangeWidth in flangeWidthOptions:
        for flangeThickness in flangeThicknessOptions:
            for webThickness in webThicknessOptions:
                for outsideYou in outsideYouOptions:
                    for bottomPlateThickness in bottomPlateThicknessOptions:
                        for glueTabWidth in glueTabWidthOptions:
                            for glueTabThickness in glueTabThicknessOptions:

                                bottomWidth = flangeWidth - 2 * outsideYou
                                webHeight = sectionHeight - flangeThickness - bottomPlateThickness
                                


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
                                        "diaphragmSpacing": a
                                    }

print("Best minimum FOS:", bestFOS)
print("Best geometry:", bestGeometry)




        


        



