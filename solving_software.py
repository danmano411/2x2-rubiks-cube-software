# Dan Mano
# CMU course Final Project
# 5/21/2025

# bidirectional bfs algorithm
# dummed down to a 2x2 because of python memory limits
from cmu_graphics import *  # noqa: F403  # type: ignore[wildcard-import] — framework requires wildcard to inject app into module globals
import math
import copy
from collections import deque

# class to store an individual cube state
class Cube:
    startCubes = set()
    endCubes = set()
    startStates = set()
    endStates = set()
    
    completed = False
    toProcess = []
    queue = deque()

    def __init__(self, state, start, parent=None):
        # state will store a combination that is unique to a single combination on a 2x2
        # orient the cube such as the top left corner is a green, pink, white piece with the green
        # facing you and the pink facing up (white is to the left)
        # read the faces in the order of: front, right, back, left, top, bottom
        # each face is read counter clockwise from the top right position of that face when pivoting on the intial
        # green faces horizontal and vertical axis
        # all of the states must be 1___ ____ ____ _3__ ___2 ____
        # where 1-green, 2-pink, 3-white, 4-blue, 5-orange, 6-yellow
        # for reference, the solved state is 1111 6666 4444 3333 2222 5555
        self.state = state
        self.tupleState = tuple(tuple(face) for face in state)
        
        # parent refers to the prior state
        # start is a boolean to see whether you start from the scrambled or end state
        # create a pointer to parent cube 
        self.parent = parent
        self.start = start
        
        self.intializationSequence()
    
    # add the current cube to the list and see if it triggers an end condition
    # eliminate repeats
    def intializationSequence(self):
        if (self.start and self not in Cube.startCubes):
            Cube.startCubes.add(self)
            Cube.startStates.add(self.tupleState)
            Cube.queue.append(self)
            if (self.tupleState in Cube.endStates):
                Cube.pathFound(self, self.start)
        
        if (not self.start and self not in Cube.endCubes):
            Cube.endCubes.add(self)
            Cube.endStates.add(self.tupleState)
            Cube.queue.append(self)
            if (self.tupleState in Cube.startStates):
                Cube.pathFound(self, self.start)
        
    def __repr__(self):
        return f"{self.state}"
    
    def __eq__(self, other):
        return isinstance(other, Cube) and self.tupleState == other.tupleState
    
    def __hash__(self):
        return hash(self.tupleState)
        
    # get all next possible states after the moves
    def getChildren(self):
        for move in [1, 2, 3]:
            for times in [1, 2, 3]:
                newState = copy.deepcopy(self.state)
                for _ in range(times):
                    newState = Cube.scramble(move, newState)
                newTupleState = tuple(tuple(face) for face in newState)
                
                if (self.start and newTupleState not in Cube.startStates):
                    Cube(newState, self.start, parent=self)
                elif (not self.start and newTupleState not in Cube.endStates):
                    Cube(newState, self.start, parent=self)

    # clears the class for the next scramble
    @classmethod 
    def clear(cls):
        cls.startCubes = set()
        cls.endCubes = set()
        cls.startStates = set()
        cls.endStates = set()
        
        cls.completed = False
        cls.toProcess = []
        cls.queue = deque()
        
    # simplifies the types of moves
    @classmethod
    def scramble(cls, i, state):
        if i == 1:
            return cls.rDown(state)
        elif i == 2:
            return cls.dRight(state)
        else:
            return cls.bClock(state)
    
    # end state condition that mergest the paths from each tree
    @classmethod
    def pathFound(cls, endC, start):
        startEnd, endEnd = None, None
        
        # find the end points of each tree
        if start:
            startEnd = endC
            for v in Cube.endCubes:
                if v == endC:
                    endEnd = v
                    break
        else:
            endEnd = endC
            for v in Cube.startCubes:
                if v == endC:
                    startEnd = v
                    break
        
        # merge the trees
        while (endEnd):
            if (endEnd.state not in Cube.toProcess):
                Cube.toProcess.append(endEnd.state)
            endEnd = endEnd.parent
            
        while (startEnd):
            if (startEnd.state not in Cube.toProcess):
                Cube.toProcess.insert(0, startEnd.state)
            startEnd = startEnd.parent
        
        Cube.completed = True
        
    @classmethod
    def rDown(cls, state):
        newState = copy.deepcopy(state)
        
        newState[0][1] = state[4][1]
        newState[0][2] = state[4][2]
        
        newState[4][1] = state[2][3]
        newState[4][2] = state[2][0]
        
        newState[2][3] = state[5][1]
        newState[2][0] = state[5][2]
        
        newState[5][1] = state[0][1]
        newState[5][2] = state[0][2]
        
        newState[1].append(newState[1].pop(0))
        
        return newState
    
    @classmethod
    def dRight(cls, state):
        newState = copy.deepcopy(state)
        
        newState[0][3] = state[3][3]
        newState[0][2] = state[3][2]
        
        newState[1][3] = state[0][3]
        newState[1][2] = state[0][2]
        
        newState[2][3] = state[1][3]
        newState[2][2] = state[1][2]
        
        newState[3][3] = state[2][3]
        newState[3][2] = state[2][2]
        
        newState[5].insert(0, newState[5].pop())
        
        return newState
    
    @classmethod
    def bClock(cls, state):
        newState = copy.deepcopy(state)
        
        newState[4][0] = state[3][3]
        newState[4][1] = state[3][0]
        
        newState[1][1] = state[4][0]
        newState[1][2] = state[4][1]
        
        newState[5][2] = state[1][1]
        newState[5][3] = state[1][2]
        
        newState[3][3] = state[5][2]
        newState[3][0] = state[5][3]
        
        newState[2].append(newState[2].pop(0))
        
        return newState
    
    # method to help validate states to fit algorithm
    @classmethod
    def validate(cls, state):
        # checks if the state follows convention and is reasonable (doesn't account for all cases)
        # 0,0->1, 3,1->3, 4,3->2 and all numbers appear appear exactly 4 times
        if (state[0][0] != 1 or state[3][1] != 3 or state[4][3] != 2):
            print("Improper top left piece!")
            return False
        
        amtEachAppears = [0]*6
        for i in range(len(state)):
            for j in range(len(state[i])):
                amtEachAppears[state[i][j]-1] += 1
        
        for a in amtEachAppears:
            if a != 4:
                print("Improper number of pieces: " +str(a))
                return False
        return True

### MVC 
def onAppStart(app):
    app.colorKey = ['green', 'pink', 'white', 'blue', 'orange', 'yellow']
    app.background = "lightyellow"
    app.r = 200
    initialLine = [[
        [1, 1, 1, 1],
        [6, 6, 6, 6],
        [4, 4, 4, 4],
        [3, 3, 3, 3],
        [2, 2, 2, 2],
        [5, 5, 5, 5],
    ]]
    
    reset(app, initialLine)
    
def reset(app, allStates):
    # line and edit
    app.screenState = "line"
    
    app.curr = 0
    app.allStates = allStates
    app.currState = None
    
    app.drawVals = []
    app.frontView = True
    
    prepareCube(app)
    
    app.editPage = 0
    app.scramble = [
        [1, 1, 1, 1],
        [6, 6, 6, 6],
        [4, 4, 4, 4],
        [3, 3, 3, 3],
        [2, 2, 2, 2],
        [5, 5, 5, 5],    
    ]
    # app.scramble = [[1, 5, 1, 3], [6, 5, 4, 2], [1, 5, 4, 3], [4, 3, 2, 6], [6, 3, 1, 2], [4, 6, 5, 2]]
    app.pieceSelection = 0

def refresh(app):
    prepareCube(app)

def redrawAll(app):
    if app.screenState == "line":
        drawLabel("Use the Arrow Keys to look through each move. Press 'f' to flip the Cube", app.width/2, app.height * 0.08, size=16)
        drawLabel("Press 'n' to insert a new scramble", app.width/2, app.height * 0.13, size=16)
        drawCube(app)
        
        # drawRect(app.width*0.85, app.height/2, app.width * 0.15, app.height*0.10, align="center", fill="lightgreen", border="black")
        # drawLabel("New Scramble", app.width*0.85, app.height/2, size=20)
    elif app.screenState == "edit":
        drawLabel("Use Left and Right to see each face.", app.width/2, app.height * 0.10, size=16)
        drawLabel("Press 's' to save the scramble", app.width/2, app.height * 0.15, size=16)
        drawEditFace(app)
    elif app.screenState == "loading":
        drawLabel("Running...", app.width/2, app.height/2, size=25)

# workaround for draw order vs. state order
def prepareCube(app):
    app.drawVals = []
    app.currState = app.allStates[app.curr]
    
    if (app.frontView):
        app.drawVals.append(app.currState[4][2])
        app.drawVals.append(app.currState[4][3])
        app.drawVals.append(app.currState[4][1])
        app.drawVals.append(app.currState[4][0])
        
        app.drawVals.append(app.currState[1][0])
        app.drawVals.append(app.currState[1][3])
        app.drawVals.append(app.currState[1][1])
        app.drawVals.append(app.currState[1][2])
        
        app.drawVals.append(app.currState[0][1])
        app.drawVals.append(app.currState[0][2])
        app.drawVals.append(app.currState[0][0])
        app.drawVals.append(app.currState[0][3])
    else:
        app.drawVals.append(app.currState[5][3])
        app.drawVals.append(app.currState[5][0])
        app.drawVals.append(app.currState[5][2])
        app.drawVals.append(app.currState[5][1])
        
        app.drawVals.append(app.currState[2][2])
        app.drawVals.append(app.currState[2][1])
        app.drawVals.append(app.currState[2][3])
        app.drawVals.append(app.currState[2][0])
        
        app.drawVals.append(app.currState[3][3])
        app.drawVals.append(app.currState[3][0])
        app.drawVals.append(app.currState[3][2])
        app.drawVals.append(app.currState[3][1])
    
def drawCube(app):
    
    r = app.r
    angles = [-math.pi/6, -math.pi + math.pi/6, math.pi/2]
    
    count =  0
    
    # draws the individual tiles
    for i in range(3):
        for j in range(i+1, 3):
            l1 = [app.width/2, app.height/2, app.width/2 + r*math.cos(angles[i]), app.height/2+r*math.sin(angles[i])]
            l2 = [app.width/2, app.height/2, app.width/2 + r*math.cos(angles[j]), app.height/2+r*math.sin(angles[j])]
            l1perp = [midpoint(l1)[0], midpoint(l1)[1], midpoint(l1)[0] + r*math.cos(angles[j]), midpoint(l1)[1] + r*math.sin(angles[j])]
            
            points = [app.width/2, app.height/2, midpoint(l1)[0], midpoint(l1)[1], midpoint(l1perp)[0], midpoint(l1perp)[1], midpoint(l2)[0], midpoint(l2)[1]]
            
            for shift in [(0, 0), (0, 1), (1, 0), (1, 1)]:
                newPoints = copy.copy(points)
                if (shift[0] == 1):
                    for k in range(0, len(newPoints), 2):
                        newPoints[k] = newPoints[k] + r*math.cos(angles[i])*0.5
                        newPoints[k+1] = newPoints[k+1] + r*math.sin(angles[i])*0.5
                if (shift[1] == 1):
                    for k in range(0, len(newPoints), 2):
                        newPoints[k] = newPoints[k] + r*math.cos(angles[j])*0.5
                        newPoints[k+1] = newPoints[k+1] + r*math.sin(angles[j])*0.5
                drawPolygon(*newPoints, fill=app.colorKey[app.drawVals[count]-1])
                count += 1
        
    # hexagon :D
    drawRegularPolygon(app.width/2, app.height/2, r, 6, rotateAngle=60, border="black", fill=None, borderWidth=3)

    # draws the lines
    for i in range(3):
        for j in range(3):
            l = [app.width/2, app.height/2, app.width/2 + r*math.cos(angles[i]), app.height/2+r*math.sin(angles[i])]
            if i == j:
                drawLine(*l, fill="black", lineWidth=3)
            else:
                drawLine(midpoint(l)[0], midpoint(l)[1], midpoint(l)[0] + r*math.cos(angles[j]), midpoint(l)[1] + r*math.sin(angles[j]), fill="black", lineWidth=3)
    
    # changes the reference lettering if needed
    if (app.frontView):
        drawLabel("Front", app.width/2 - r *0.55, app.height/2 + r*0.85, rotateAngle = 30, size=30)
        drawLabel("Right", app.width/2 + r *0.55, app.height/2 + r*0.85, rotateAngle = -30, size=30)
    else:
        drawLabel("Left", app.width/2 - r *0.55, app.height/2 + r*0.85, rotateAngle = 30, size=30)
        drawLabel("Back", app.width/2 + r *0.55, app.height/2 + r*0.85, rotateAngle = -30, size=30)

# helper to get the midpoint of a line
def midpoint(line):
    x = 0.5 * (line[0] + line[2])
    y = 0.5 * (line[1] + line[3])
    return (x, y)
    
# drawing the 2D faces
def drawEditFace(app):
    order = ("Front", "Right", "Back", "Left", "Top", "Bottom")
    orientationData = (
        ("Bottom", "Top"),
        ("Bottom", "Top"),
        ("Bottom", "Top"),
        ("Bottom", "Top"),
        ("Front", "Back"),
        ("Back", "Front"),
    
    )
    selection = ["Top Left", "Top Right", "Bottom Right", "Bottom Left"]
    
    # 4 tiles
    drawRect(app.width/3-app.r, app.height/2+app.height*0.08-app.r, app.r, app.r, fill=app.colorKey[app.scramble[app.editPage][0]-1])
    drawRect(app.width/3, app.height/2+app.height*0.08-app.r, app.r, app.r, fill=app.colorKey[app.scramble[app.editPage][1]-1])
    drawRect(app.width/3, app.height/2+app.height*0.08, app.r, app.r, fill=app.colorKey[app.scramble[app.editPage][2]-1])
    drawRect(app.width/3-app.r, app.height/2+app.height*0.08, app.r, app.r, fill=app.colorKey[app.scramble[app.editPage][3]-1])
    
    # square and the two lines
    drawRect(app.width/3, app.height/2+app.height*0.08, app.r*2, app.r*2, align="center", fill=None, border="black")
    drawLine(app.width/3, app.height/2+app.height*0.08 - app.r, app.width/3, app.height/2+app.height*0.08 + app.r)
    drawLine(app.width/3 -app.r, app.height/2+app.height*0.08, app.width/3 + app.r, app.height/2+app.height*0.08)
    
    # lettering to help
    drawLabel(orientationData[app.editPage][0], app.width/3, app.height/2+app.height*0.08 + app.r + 20, size=20)
    drawLabel(orientationData[app.editPage][1], app.width/3, app.height/2+app.height*0.08 - app.r - 20, size=20)
    
    # the data on the right
    drawLabel(order[app.editPage] + " Face", app.width*0.76, app.height*0.3, size=25)
    drawLabel(f"Current Selection: {selection[app.pieceSelection]}", app.width*0.76, app.height*0.35, size=20)
    
    drawLabel("Press '1', '2', '3', or '4' to change the selected piece", app.width*0.76, app.height*0.45, size=16)
    drawLabel("Use Up and Down to change the color", app.width*0.76, app.height*0.50, size=16)
    
    drawLabel("*The top left piece MUST be a green-pink-white piece", app.width*0.76, app.height*0.80)
    drawLabel("with GREEN in FRONT, PINK on TOP, and WHITE to the LEFT", app.width*0.76, app.height*0.85)

def onKeyPress(app, key):
    if (app.screenState == "line"):
        if key == "f":
            app.frontView = not app.frontView
        elif key == "right":
            if (app.curr + 1 < len(app.allStates)):
                app.curr += 1
        elif key == "left":
            if (app.curr - 1 >= 0):
                app.curr -= 1
        elif key == "n":
            app.screenState = "edit"
        
        refresh(app)
    elif app.screenState == "edit":
        if key == "s":
            runAlgorithm(app)
        elif key == "right":
            if (app.editPage + 1 < 6):
                app.editPage += 1
        elif key == "left":
            if (app.editPage - 1 >= 0):
                app.editPage -= 1
        elif key == "1":
            app.pieceSelection = 0
        elif key == "2":
            app.pieceSelection = 1
        elif key == "3":
            app.pieceSelection = 2
        elif key == "4":
            app.pieceSelection = 3
        elif key == "up":
            app.scramble[app.editPage][app.pieceSelection] += 1
            if (app.scramble[app.editPage][app.pieceSelection] == 7):
                app.scramble[app.editPage][app.pieceSelection] = 1
        elif key == "down":
            app.scramble[app.editPage][app.pieceSelection] -= 1
            if (app.scramble[app.editPage][app.pieceSelection] == 0):
                app.scramble[app.editPage][app.pieceSelection] = 6

# runs the algorithm with the given scramble state (stored in app.scramble)
def runAlgorithm(app):
    solvedState = [
        [1, 1, 1, 1],
        [6, 6, 6, 6],
        [4, 4, 4, 4],
        [3, 3, 3, 3],
        [2, 2, 2, 2],
        [5, 5, 5, 5],
    ]
    
    Cube.clear()
    
    # print(app.scramble)
    
    solvedCube = Cube(solvedState, False)
    scrambledCube = Cube(app.scramble, True)
    
    print("Running...")
    app.screenState = "loading"
    
    while(Cube.queue and Cube.completed == False):
        c = Cube.queue.popleft()
        c.getChildren()
    
    print("Completed")
    print(str(len(Cube.toProcess)-1) + " move solve")
    reset(app, Cube.toProcess)

### End of MVC

def main():
    runApp(1000, 600)
    
main()
    