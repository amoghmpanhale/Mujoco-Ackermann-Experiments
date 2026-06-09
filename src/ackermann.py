"""Core Ackermann steering math shared by the CLI and the plotting code.

These are pure functions with no I/O, so main.py (the error table) and graph.py
(the comparison figure) can both reuse them instead of duplicating the geometry.
(Single Responsibility + DRY.)
"""
import numpy as np


def exact_left(delta, s):
    """Exact Ackermann left-wheel angle for a reference steer angle `delta`.

    Bicycle model; the inner wheel turns sharper than the reference. `s = W/(2L)`
    is the track-to-wheelbase ratio that sets how strong the asymmetry is.
    """
    return np.arctan(np.tan(delta) / (1.0 - s * np.tan(delta)))


def evalpoly(coef, x):
    """Evaluate an ascending-order polynomial [a0, a1, a2, ...] at x."""
    return sum(a * x ** i for i, a in enumerate(coef))


def error_metrics(coef, delta, target):
    """Residual stats of polynomial `coef` against the exact `target`, in degrees.

    Returns (SSE, RMSE, max absolute error).
    """
    resid_deg = np.degrees(evalpoly(coef, delta) - target)
    sse  = float(np.sum(resid_deg ** 2))
    rmse = float(np.sqrt(np.mean(resid_deg ** 2)))
    mx   = float(np.max(np.abs(resid_deg)))
    return sse, rmse, mx
