from sys import argv

T = int(argv[1])
M = int(argv[2])
N = int(argv[3])

while (True):
    number = int(input().strip())
    if (number % 2 == 0):
            t = ((number - 2) / 2) % (T + 1) 
            y = ((((number - 2) / 2) - t) / (T + 1) ) % N
            x = (((((number - 2) / 2) - t) / (T + 1)) - y) / N 
            print(f"Player: t = {t}, x = {x}, y = {y}")
    else:
            t = ((number - 1) / 2) % (T + 1) 
            y = ((((number - 1) / 2) - t) / (T + 1) ) % N
            x = ((((((number - 1) / 2) - t) / (T + 1)) - y) / N) % M
            b =  ((((((number - 1) / 2) - t) / (T + 1)) - x) / N) // M 
            print(f"Box {b}: t = {t}, x = {x}, y = {y}")
