"""Choose a key by an explicit profile and key identifier."""

APPROVED = {("ML-DSA-44", "release-2026")}


def select(profile, key_id):
    if (profile, key_id) not in APPROVED:
        raise ValueError("Profile and key pair rejected")
    return profile, key_id


print("Approved:", select("ML-DSA-44", "release-2026"))
try:
    select("unknown", "release-2026")
except ValueError as error:
    print(error)
else:
    raise AssertionError("Unknown profile was accepted")
