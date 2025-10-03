"""
Sokoban Solver using SAT (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into CNF.
- Use PySAT to solve the CNF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""

from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}


class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with grid and time limit.

        Args:, self.var_player(i,j, t + 1), self.var_player(i,j, t + 1)
            grid (list[list[str]]): Sokoban grid.
            T (int): Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.N = len(grid)
        self.M = len(grid[0])

        self.goals = []
        self.boxes = []
        self.player_start = None

        # TODO: Parse grid to fill self.goals, self.boxes, self.player_start
        self._parse_grid()
        self.num_boxes = len(self.boxes)
        self.cnf = CNF()

    def _parse_grid(self):
        """Parse grid to find player, boxes, and goals."""
        # TODO: Implement parsing logic
        # Grid is N x M.
        box_no = 0
        for i in range(self.N):
            for j in range(self.M):
                if self.grid[i][j] == 'P':
                    self.player_start = (i,j)
                elif self.grid[i][j] == 'B':
                    self.boxes.append((i,j, box_no))
                    box_no += 1
                elif self.grid[i][j] == 'G':
                    self.goals.append((i,j))

    # ---------------- Variable Encoding ----------------
    def var_player(self, x, y, t):
        """
        Variable ID for player at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        return 2 * (t + (self.T + 1) * x + (self.T + 1) * self.N * y) + 2

    def var_box(self, b, x, y, t):
        """
        Variable ID for box b at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        return 1 + 2 * (t + (self.T + 1) * x + (self.T + 1) * self.N * y + (self.T + 1) * self.N * self.M * b)
 

    # ---------------- Encoding Logic ----------------
    def encode(self):
        """
        Build CNF constraints for Sokoban:
        - Initial state
        - Valid moves
        - Non-overlapping boxes
        - Goal condition at final timestep
        """
        # TODO: Add constraints for:
        # 1. Initial conditions
        # 2. Player movement
        # 3. Box movement (push rules)
        # 4. Non-overlap constraints
        # 5. Goal conditions
        # 6. Other conditions 

        # Initial player and box positions.
        player_init = self.var_player(self.player_start[0], self.player_start[1], 0)
        self.cnf.append([player_init])
        for box in self.boxes:
            box_id = self.var_box(box[2], box[0], box[1], 0)
            self.cnf.append([box_id])
        
        for bn in range(len(self.boxes)):
            for t in range(self.T + 1):
                box_list = []
                for i in range(self.N):
                    for j in range(self.M):
                        box_list.append(self.var_box(bn, i, j ,t))
                self.cnf.append(box_list)

        for t in range(self.T + 1):
            player_list = []
            for i in range(self.N):
                for j in range(self.M):
                    if t < self.T:
                        # If a box is here at t, but not here at t + 1, then player is here at t + 1.
                        for box_index in range(len(self.boxes)):
                            self.cnf.append([-self.var_box(box_index, i, j, t), self.var_box(box_index, i, j, t + 1), self.var_player(i, j, t + 1)])

                    player_list.append(self.var_player(i, j, t))

                    this_player = self.var_player(i,j,t)
                    for box_no in range(len(self.boxes)):
                        this_pos = self.var_box(box_no, i,j,t)
                        self.cnf.append([-this_pos, -this_player]) # Player and box cannot be on same cell.

                    # A box or player cannot be at two positions at a time
                    for i1 in range(self.N):
                        for j1 in range(self.M):
                            if i == i1 and j == j1:
                                continue

                            other_player = self.var_player(i1,j1,t)
                            self.cnf.append([-this_player, -other_player])

                            for box_no in range(len(self.boxes)):
                                this_pos = self.var_box(box_no, i,j,t)
                                other_pos = self.var_box(box_no, i1,j1,t)
                                self.cnf.append([-this_pos, -other_pos])

                    # Player or box cannot be on a wall at any time less than or equal to T.
                    player_pos = self.var_player(i,j,t)
                    if self.grid[i][j] == '#':
                        self.cnf.append([-player_pos])
                        for b in range(len(self.boxes)):
                            box_pos = self.var_box(b,i,j,t)
                            self.cnf.append([-box_pos])

                    # If player or box is in cell (i,j) at time t, then encode possible positions for t + 1.
                    if t != self.T:
                        new_pos = [-self.var_player(i, j, t), self.var_player(i,j,t+1)]
                        if i < self.N - 1: 
                            new_pos.append(self.var_player(i + 1, j, t + 1))
                        if i > 0:
                            new_pos.append(self.var_player(i - 1, j, t + 1))
                        if j > 0:
                            new_pos.append(self.var_player(i, j - 1, t + 1))
                        if j < self.M - 1:
                            new_pos.append(self.var_player(i, j + 1, t + 1))
                        self.cnf.append(new_pos)


                        old_pos = [-self.var_player(i, j, t + 1), self.var_player(i,j,t)]
                        if i < self.N - 1: 
                            old_pos.append(self.var_player(i + 1, j, t))
                        if i > 0:
                            old_pos.append(self.var_player(i - 1, j, t))
                        if j > 0:
                            old_pos.append(self.var_player(i, j - 1, t))
                        if j < self.M - 1:
                            old_pos.append(self.var_player(i, j + 1, t))
                        self.cnf.append(old_pos)

                        for bn in range(len(self.boxes)):
                            new_pos = [-self.var_box(bn,i,j,t), self.var_box(bn,i,j,t+1)]
                            if i < self.N - 1: 
                                new_pos.append(self.var_box(bn,i + 1, j, t + 1))
                            if i > 0:
                                new_pos.append(self.var_box(bn,i - 1, j, t + 1))
                            if j > 0:
                                new_pos.append(self.var_box(bn,i, j - 1, t + 1))
                            if j < self.M - 1:
                                new_pos.append(self.var_box(bn,i, j + 1, t + 1))
                            self.cnf.append(new_pos)
                            

                            # If box is in a position at time t, and an adjacent position at time t + 1, then a player must have pushed it.
                            # If a player moves to a box's position, then the box moves from there, in the same direction. 

                            self.cnf.append([-self.var_box(bn, i,j,t), -self.var_box(bn, i + 1, j, t), self.var_player(i,j,t+1)])
                            self.cnf.append([-self.var_box(bn,i,j,t), -self.var_box(bn,i+1,j,t+1), self.var_player(i-1,j,t)])
                            self.cnf.append([-self.var_box(bn, i,j,t), -self.var_box(bn, i - 1, j, t), self.var_player(i,j,t+1)])
                            self.cnf.append([-self.var_box(bn,i,j,t), -self.var_box(bn,i - 1,j,t+1), self.var_player(i + 1,j,t)])
                            self.cnf.append([-self.var_player(i - 1, j, t), -self.var_player(i,j,t+1), -self.var_box(bn,i,j,t), self.var_box(bn,i+1,j,t+1)])
                            self.cnf.append([-self.var_player(i+1, j, t), -self.var_player(i,j,t+1), -self.var_box(bn,i,j,t), self.var_box(bn,i-1,j,t+1)])


                            self.cnf.append([-self.var_box(bn, i,j,t), -self.var_box(bn, i, j + 1, t), self.var_player(i,j,t+1)])
                            self.cnf.append([-self.var_box(bn,i,j,t), -self.var_box(bn,i,j + 1,t+1), self.var_player(i,j - 1,t)])
                            self.cnf.append([-self.var_box(bn, i,j,t), -self.var_box(bn, i, j - 1, t), self.var_player(i,j,t+1)])
                            self.cnf.append([-self.var_box(bn,i,j,t), -self.var_box(bn,i,j - 1,t+1), self.var_player(i,j + 1,t)])
                            self.cnf.append([-self.var_player(i, j-1, t), -self.var_player(i,j,t+1), -self.var_box(bn,i,j,t), self.var_box(bn,i,j+1,t+1)])
                            self.cnf.append([-self.var_player(i, j+1, t), -self.var_player(i,j,t+1), -self.var_box(bn,i,j,t), self.var_box(bn,i,j-1,t+1)])
                            
                    # # If box is in a cell at time t, then it must have been in an adjacent cell OR that cell itself in t- 1.
                    # if t > 0:
                    #     for box_no in range(len(self.boxes)):
                    #         box_curr = self.var_box(box_no, i, j, t)
                    #         yoyoma = [-box_curr, self.var_box(box_no, i, j, t - 1)]
                    #         if i > 0:
                    #             yoyoma.append(self.var_box(box_no, i - 1, j, t - 1))
                    #         if i < self.N - 1:
                    #             yoyoma.append(self.var_box(box_no, i + 1, j, t - 1)) 
                    #         if j > 0:
                    #             yoyoma.append(self.var_box(box_no, i, j - 1, t - 1))
                    #         if j < self.M - 1:
                    #             yoyoma.append(self.var_box(box_no, i, j + 1, t - 1)) 
                    #         self.cnf.append(yoyoma)
                            
                    # if t < self.T-1 :
                    #     # Add conditions on movement of box with respect to movement of the player in the same dirction.
                    #     for box_no in range(len(self.boxes)):
                    #         box_curr = self.var_box(box_no, i, j, t)
                    #         player_next = self.var_player(i,j,t+1)
                    #         yoyoma = [-box_curr, -player_next, -self.var_player(i-1,j,t), self.var_box(box_no, i+1, j, t+1)]
                    #         self.cnf.append(yoyoma)   
                    #         yoyoma = [-box_curr, -player_next, -self.var_player(i+1,j,t), self.var_box(box_no, i-1, j, t+1)]    
                    #         self.cnf.append(yoyoma)   
                    #         yoyoma = [-box_curr, -player_next, -self.var_player(i,j-1,t), self.var_box(box_no, i, j+1, t+1)]
                    #         self.cnf.append(yoyoma)   
                    #         yoyoma = [-box_curr, -player_next, -self.var_player(i,j+1,t), self.var_box(box_no, i, j-1, t+1)] 
                    #         self.cnf.append(yoyoma)   


                    # Two boxes cannot be on the same cell at any time less than or equal to T.
                    for box in range(len(self.boxes)):
                        for other_box in range(box + 1, len(self.boxes)):
                            firstBoxIndex = self.var_box(box, i, j, t)
                            secondBoxIndex = self.var_box(other_box, i, j, t)
                            self.cnf.append([-firstBoxIndex, -secondBoxIndex])
            
            self.cnf.append(player_list)

        # Conversely, every box must be in a goal too!
        for bn in range(len(self.boxes)):
            clause = []
            for goal in self.goals:
                clause.append(self.var_box(bn, goal[0], goal[1], self.T))
            self.cnf.append(clause)
        return self.cnf
        

def decode(model, encoder):
    """
    Decode SAT model into list of moves ('U', 'D', 'L', 'R').

    Args:
        model (list[int]): Satisfying assignment from SAT solver.
        encoder (SokobanEncoder): Encoder object with grid info.

    Returns:
        list[str]: Sequence of moves.
    """
    N, M, T = encoder.N, encoder.M, encoder.T

    # TODO: Map player positions at each timestep to movement directions
    player_coordinates = dict()
    for number in model:
        if number >= 0 and number % 2 == 0:
            t = ((number - 2) / 2) % (T + 1) 
            y = ((((number - 2) / 2) - t) / (T + 1) ) % N
            x = (((((number - 2) / 2) - t) / (T + 1)) - y) / N 
            player_coordinates[t] = (x,y)

    ans = []
    for t in range(T):
        if player_coordinates[t][0] < player_coordinates[t + 1][0]:
            ans.append('R')
        if player_coordinates[t][0] > player_coordinates[t + 1][0]:
            ans.append('L')
        if player_coordinates[t][1] > player_coordinates[t + 1][1]:
            ans.append('U')
        if player_coordinates[t][1] < player_coordinates[t + 1][1]:
            ans.append('D')
    return ans

def solve_sokoban(grid, T):
    """
    DO NOT MODIFY THIS FUNCTION.

    Solve Sokoban using SAT encoding.

    Args:
        grid (list[list[str]]): Sokoban grid.
        T (int): Max number of steps allowed.

    Returns:
        list[str] or "unsat": Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()
    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()

        if not model:
            return -1
        return decode(model, encoder)