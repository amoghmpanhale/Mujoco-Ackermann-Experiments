import numpy as np


def fit_ackermann_polycoef(L=0.12, W=1.0, delta_deg=30.0, num_samples=200, deg=4):
    """
    Least-squares quartic fit of exact Ackermann geometry over +/- delta_deg.
    Returns (inner, outer) polycoef lists [a0..a4] (ascending powers).
    """
    
    deltas = np.linspace(np.radians(-delta_deg), np.radians(delta_deg), num_samples)

    # Bicycle-model curvature: k = tan(delta)/L; radius R = 1/k.
    # Inner and outer wheel radii are R -/+ W/2; exact steer angle is arctan(L/R_wheel).
    k = np.tan(deltas) / L
    R = np.where(np.abs(k) < 1e-6, np.inf, 1.0 / k)  # guard against k≈0 (straight ahead)
    inner_exact = np.where(np.abs(k) < 1e-6, deltas, np.arctan(L / (R - W / 2.0)))
    outer_exact = np.where(np.abs(k) < 1e-6, deltas, np.arctan(L / (R + W / 2.0)))

    # np.polyfit returns descending-power coefficients; reverse for MuJoCo's ascending convention.
    inner = list(np.polyfit(deltas, inner_exact, deg)[::-1])
    outer = list(np.polyfit(deltas, outer_exact, deg)[::-1])
    return inner, outer
