import sys
from q2_luvyou import solve_sokoban

paths = [f'input/testcase{i}.txt' for i in range(1,8)]
paths1 = [f'input/testcase6.txt']
paths2 = ['test.txt']

for file_path in paths:
    with open(file_path, 'r') as file:
        T = int(file.readline().strip())
        board = []
        for line in file:
            row = line.strip().split()
            if row:
                board.append(row)

    ans = solve_sokoban(board, T)
    if ans == -1:
        print("UNSAT")
    else:
        for char in ans:
            print(char, end=" ")
        print()