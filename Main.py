import pygame , math
from Map import *

pygame.init()

'''
    Dobule Hashtaged code is all responsible for 2D rendering, it is there for reference
    and debugging, it is not used in the 3D rendering pipeline at all.
'''

#variables
ScreenWidth , ScreenHeight = 800 , 600


CTable = []
Multiplier = 100


#create Window
window = pygame.display.set_mode((ScreenWidth,ScreenHeight))
pygame.display.set_caption("Raycasting 8.0")
clock = pygame.time.Clock()

#variables
angle=math.radians(90)
FOV=math.radians(70)
speed = 10
Xone , Yone = 400 , 300
Xtwo , Ytwo = 400 , 310
RenderDistance = 400

#algorithms

def Rotate():
    global Xtwo , Ytwo
    length = math.hypot(Xtwo - Xone, Ytwo - Yone)
    if length < 8:
        length = 10

    Xtwo = Xone + length * math.cos(angle)
    Ytwo = Yone + length * math.sin(angle)

def Move(Direction=True):
    global Xone , Yone , Xtwo ,Ytwo
    DX = math.cos(angle)
    DY = math.sin(angle)

    #Saves origanal state incase it needs to back
    PXtwo = Xtwo
    PYtwo = Ytwo
    PXone = Xone
    PYone = Yone

    if Direction:
        #Moves character Forwards
        Xone = Xone + DX * speed
        Yone = Yone + DY * speed
        Xtwo = Xtwo + DX * speed
        Ytwo = Ytwo + DY * speed
    else:
        #Moves character backwards
        Xone = Xone - DX * speed
        Yone = Yone - DY * speed
        Xtwo = Xtwo - DX * speed
        Ytwo = Ytwo - DY * speed

    #Collision Detection  ¬ [[600, 0]TL, [700, 0]TR, [700, 100]BR, [600, 100]BL] <- Format
    for i in CTable:
        if i[0][0] <= Xtwo <= i[1][0] and i[1][1] <= Ytwo <= i[2][1]:
            Xtwo = PXtwo
            Ytwo = PYtwo
            Xone = PXone
            Yone = PYone


#pass in angle and start point of array and outputs end point of the ray
def RayCast(a,StartPoint):
    POSX , POSY = StartPoint
    DX = math.cos(a)
    DY = math.sin(a)
    loop = True
    itteration = 0
    while loop:
        #this loop is iterating per collision attempt
        for j in CTable:
            #Checks if the coordinates of POSX POSY is inbetween vertacies of the current collider
            if j[3][0] <= POSX <= j[2][0] and j[0][1] <= POSY <= j[3][1]:
                loop = False
                break

        else:
            #moves the cooridnate forward based on the vector depending on the angle
            POSX = POSX + DX * 2
            POSY = POSY + DY * 2
            itteration += 1

        #checks if the ray has gone outside the screen limits, if so pre-emptivly stops ray from going further
        if POSX > ScreenWidth or POSY > ScreenHeight or POSX < 0 or POSY < 0:
            break
        #if ray goes past view distance it stops.
        elif itteration > RenderDistance:
            break

    #This part runs when the POSX and POSY have valid points
    return POSX , POSY


#Clears the screen and renders the walls
def Background():
    window.fill((0,0,0))


    '''
    #Render Map
    
    for j in range(len(TileGrid)):
        for i in range (len(TileGrid[0])):
            if TileGrid[j][i] == 1:
                pygame.draw.polygon(
                        window,
                        (0,255,0),
                        [(i*Multiplier,j*Multiplier),((i*Multiplier)+Multiplier,j*Multiplier),((i*Multiplier)+Multiplier,(j*Multiplier)+Multiplier),(i*Multiplier,(j*Multiplier)+Multiplier)],
                        1
                     )

    '''
                

def Render(Xindex,StartPoint,EndPoint,RayAngle,cameraAngle):
    Dx = EndPoint[0] - StartPoint[0]
    Dy = EndPoint[1] - StartPoint[1]

    distance = math.hypot(Dx,Dy)
    perpDistance = distance * math.cos(RayAngle - cameraAngle)
    try:
        lineHeight = ScreenHeight / perpDistance *20
    except ZeroDivisionError:
        return

    #works out on screen coordinates
    drawStart = (ScreenHeight /2) - (lineHeight /2)
    drawEnd = (ScreenHeight / 2) + (lineHeight /2)  


    #Draws the line for the render
    muliplier = 255/RenderDistance
    colour = distance * muliplier
    try:
        pygame.draw.line(window,(255-colour,255-colour,255-colour),(Xindex,drawStart),(Xindex,drawEnd),5)
    except:
        pass


#Happens once at game start
#Generates the area where collisions are
for j in range(len(TileGrid)):
        for i in range (len(TileGrid[0])):
            if TileGrid[j][i] == 1:
                CTable.append([
                    [i*Multiplier,j*Multiplier],
                    [(i*Multiplier)+Multiplier,j*Multiplier],
                    [(i*Multiplier)+Multiplier,(j*Multiplier)+Multiplier],
                    [i*Multiplier,(j*Multiplier)+Multiplier]
                ])

#
#The Mainloop
#

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
                  
    #Keys for movment
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        Move()
    if keys[pygame.K_DOWN]:
        Move(False)
    if keys[pygame.K_LEFT]:
        angle -= 0.1
    if keys[pygame.K_RIGHT]:
        angle += 0.1

    Rotate()
    Background()


    #loop iterates for each vertical slither of the screen
    #Combins RayCast and Render to create an image on the screen
    for i in range(0,ScreenWidth,5):
        cameraX = 2 * i / ScreenWidth -1
        RayAngle = angle + math.atan(cameraX * math.tan(FOV /2))
        EndPoints = RayCast(RayAngle,[Xone,Yone])
        Render(i,[Xone,Yone],EndPoints,RayAngle,angle)


    #draws the player
    ##pygame.draw.line(window,(255,0,0),(Xone,Yone),(Xtwo,Ytwo),10)
    ##pygame.draw.line(window,(0,255,0),(Xtwo,Ytwo),(Xtwo,Ytwo),10)
    

    #conrols the FPS
    pygame.display.flip()
    clock.tick(30)
    #print(clock.get_fps())
        
pygame.quit()