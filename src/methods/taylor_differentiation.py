def ackermann_polycoef(L, W):
    """Returns (left, right) quartic polycoef [a0..a4] for Ackermann steering.

    Coefficients are the Taylor expansion of arctan(tan(d)/(1 ∓ s·tan(d))) around d=0,
    where s = W/(2L). Left/right are mirror images (odd powers flip sign).
    """
    s = W / (2.0 * L)
    # a0=0 (no offset), a1=1 (unity gain at center), a2=±s (first asymmetry), ...
    left  = [0.0, 1.0,  s, s ** 2,  s ** 3 - s / 3.0]
    right = [0.0, 1.0, -s, s ** 2,  s / 3.0 - s ** 3]
    return left, right
