def read_input():
    capacity=int(input("enter the capacity of bins\n"))   
    itemid=int(input("enter your item id if you need to stop enter -1\n"))
    items={}
    while(itemid!=-1):
        if itemid in items:                              
          print("this id already exists")
          itemid=int(input("enter your item id if you need to stop enter -1\n"))
          continue

        size=int(input("enter the size of your item\n"))

        if size<=0 or size>capacity:                     
           print("size must be > 0 and <= capacity")
           itemid=int(input("enter your item id if you need to stop enter -1\n"))
           continue

        items[itemid]=size
        itemid=int(input("enter your item id if you need to stop enter -1\n"))
    return items,capacity

def backtracking(items, capacity, bins):
    global best
    # Pruning
    if best is not None and len(bins) >= len(best):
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


best = None

if __name__ == "__main__":
    items, capacity = read_input()
    backtracking(list(items.values()), capacity, [])
    print(len(best), best)


