def l2_bound(items, capacity):

    half = capacity // 2
    thresholds = {0, half}

    big = []
    small = []

    # 1. Group items and generate alpha thresholds
    for weight in items:

        if weight > half:
            big.append(weight)
            alpha = capacity - weight + 1
        else:
            small.append(weight)
            alpha = weight + 1

        if alpha <= half:
            thresholds.add(alpha)

    # 2. Initialize the minimum number of bins
    best = len(big)

    # 3. Calculate the lower bound for each alpha
    for alpha in thresholds:

        # Calculate available space in big bins
        free = 0

        for weight in big:
            if capacity - weight >= alpha:
                free += capacity - weight

        # Calculate eligible small items' weight
        small_weight = 0

        for weight in small:
            if weight >= alpha:
                small_weight += weight

        # Calculate remaining weight
        excess = small_weight - free

        # Calculate additional required bins
        additional_bins = 0

        if excess > 0:
            additional_bins = (excess + capacity - 1) // capacity

        # Calculate current lower bound
        current_bound = len(big) + additional_bins

        # Keep the highest lower bound
        if current_bound > best:
            best = current_bound

    return best