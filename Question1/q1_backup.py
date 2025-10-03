"""
sudoku_solver.py

Implement the function `solve_sudoku(grid: List[List[int]]) -> List[List[int]]` using a SAT solver from PySAT.
"""

from pysat.formula import CNF
from pysat.solvers import Solver
from typing import List

def solve_sudoku(grid: List[List[int]]) -> List[List[int]]:
    """Solves a Sudoku puzzle using a SAT solver. Input is a 2D grid with 0s for blanks."""

    # TODO: implement encoding and solving using PySAT
    cnf = CNF()

    # Making clauses for the cells already filled.
    for i in range(9):
        for j in range(9):
            rowList = [] # Each row must have all numbers.
            colList = [] # Each column must have all numbers.
            if grid[i][j] != 0:
                cnf.append([100 * i + 10 * j + grid[i][j]])
            for k in range(9):
                rowList.append(100 * i + 10 * k + j + 1)
                colList.append(100 * k + 10 * i + j + 1)
            cnf.append(rowList)
            cnf.append(colList)
    
    for number in range(1,10):
        for row in range(3):
            for col in range(3):
                boxList = [] # Each 3x3 box must contains all numbers. 
                for counter in range(3):
                    boxList.append(100 * (3 * row) + 10 * (3 * col + counter) + number)
                    boxList.append(100 * (3 * row + 1) + 10 * (3 * col + counter) + number)
                    boxList.append(100 * (3 * row + 2) + 10 * (3 * col + counter) + number)
                cnf.append(boxList)

    for i in range(9):
        for j in range(9):
            for number in range(1,10):
                curr_ind = -(100 * i + 10 * j + number)
                for other_no in range(number + 1,10):
                    cnf.append([curr_ind, -(100 * i + 10 * j + other_no)])

    with Solver(name='glucose3') as solver:
        solver.append_formula(cnf.clauses)
        if solver.solve():
            model = solver.get_model()
            ans = [[0 for _ in range(9)] for _ in range(9)]
            for number in model:
                if number > 0:
                    ans[(number // 100)][(number % 100) // 10] = number % 10
            return ans
        else:
            print("UNSAT") 
            return list([])
