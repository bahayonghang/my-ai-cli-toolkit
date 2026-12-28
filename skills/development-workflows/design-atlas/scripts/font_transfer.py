"""Budget a single language's initial Web font transfers in raw bytes."""


def initial_transfer(attempts):
    """Return total and verdict for one navigation's distinct requests."""
    total = None
    for source, size in attempts:
        if source == "unrequested" and size is None:
            continue
        if type(size) is not int or not (
            (source == "network" and size > 0) or (source == "confirmed-zero" and size == 0)
        ):
            return None, "unverified"
        total = (total or 0) + size
    if total is None:
        return None, "unverified"
    return total, "pass" if total <= 204800 else "over"
