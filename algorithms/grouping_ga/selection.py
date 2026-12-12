def parent_pairs(ranked, n_pairs, protected, rng):
    # 1. Select good parents
    top_candidates = ranked[:2 * n_pairs]

    good = rng.sample(top_candidates, n_pairs)

    # 2. Create random parent pool
    pool = []

    for i in ranked:
        if i not in protected:
            pool.append(i)

    randoms = rng.sample(pool, n_pairs)

    # 3. Repair self-pairs
    for j in range(len(good)):

        i = good[j]

        if i == randoms[j]:

            options = []

            for k in range(len(randoms)):

                other = randoms[k]

                if k != j and other != i and good[k] != i:
                    options.append(k)

            # Solution 1: Swap random parents
            if options:

                k = rng.choice(options)

                temp = randoms[j]
                randoms[j] = randoms[k]
                randoms[k] = temp

            else:

                unused = []

                for other in pool:
                    if other not in randoms and other != i:
                        unused.append(other)

                # Solution 2: Select an unused random parent
                if unused:
                    randoms[j] = rng.choice(unused)

                # Solution 3: Replace the good parent
                else:
                    for x in top_candidates:
                        if x != i and x not in good:
                            good[j] = x
                            break

    # 4. Construct parent pairs
    pairs = []

    for j in range(n_pairs):
        pairs.append((good[j], randoms[j]))

    return pairs

