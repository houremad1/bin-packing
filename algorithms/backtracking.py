import math


def read_input():
    capacity=int(input("enter the capacity of bins\n"))   
    size=int(input("enter the size of your item if you need to stop enter -1\n"))
    items=[]
    while(size!=-1):
        if size<=0 or size>capacity:                     
           print("size must be > 0 and <= capacity")
           size=int(input("enter the size of your item if you need to stop enter -1\n"))
           continue

        items.append(size)
        size=int(input("enter the size of your item if you need to stop enter -1\n"))
    return items,capacity

def backtracking(items, capacity, bins):
    global best
    # Pruning (Lower bound)
    free = sum(b[0] for b in bins)
    need = math.ceil(max(0, sum(items) - free) / capacity)
    if best is not None and len(bins) + need >= len(best):
        return
    # Base case
    if len(items) == 0:
        best =[] 
        for b in bins:
            best.append(b[1:])
        return

    value = items[0]

    for i in range(len(bins)):
        if value <= bins[i][0]:
            bins[i].append(value)
            bins[i][0] -= value
            backtracking(items[1:], capacity, bins)
            bins[i].pop()
            bins[i][0] += value

    
    bins.append([capacity - value, value])
    backtracking(items[1:], capacity, bins)
    bins.pop()


if __name__ == "__main__":
    items, capacity = read_input()
    best = None
    backtracking(sorted(items, reverse=True), capacity, [])
    print(len(best), best)