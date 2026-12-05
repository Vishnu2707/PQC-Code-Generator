"""A tiny modular arithmetic worksheet."""

MODULUS = 17


def candidates(observations, tolerance):
    matches = []
    for secret in range(MODULUS):
        distances = [(factor * secret - outcome) % MODULUS for factor, outcome in observations]
        if all(min(distance, MODULUS - distance) <= tolerance for distance in distances):
            matches.append(secret)
    return matches


print("Exact", candidates([(3, 4), (7, 15)], tolerance=0))
print("Noisy", candidates([(3, 3), (7, 16)], tolerance=2))
