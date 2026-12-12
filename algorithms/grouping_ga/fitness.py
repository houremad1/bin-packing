from fractions import Fraction

def create_packing(bins, items):

    # Convert bins into tuples
    new_bins = []
    for bin_items in bins:
        new_bin = tuple(bin_items)
        new_bins.append(new_bin)
    bins = tuple(new_bins)

    # Calculate the total weight of each bin
    loads = []

    for bin_items in bins:
        total_weight = 0

        for item_index in bin_items:
            total_weight += items[item_index]

        loads.append(total_weight)

    # Calculate solution quality
    total = 0
    for weight in loads:
        total += weight * weight
        
    quality = Fraction(total, len(bins))

    # Return the solution
    return {
        "bins": bins,
        "loads": tuple(loads),
        "quality": quality
    }


def result_key(p):
    number_of_bins = len(p["bins"])
    quality = p["quality"]
    return number_of_bins, -quality

