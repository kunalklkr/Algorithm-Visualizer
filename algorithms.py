"""
Numerical root-finding algorithms with full convergence tracking.
Returns: root, iterations, converged, errors, history (list of x values)
"""


def bisection(f, a, b, tol=1e-6, max_iter=100):
    errors, history = [], []
    root, converged = None, False

    if f(a) * f(b) > 0:
        return {"root": None, "iterations": 0, "converged": False, "errors": [], "history": []}

    for _ in range(max_iter):
        mid = (a + b) / 2.0
        err = abs(f(mid))
        errors.append(err)
        history.append(mid)

        if err < tol or (b - a) / 2 < tol:
            root, converged = mid, True
            break

        if f(a) * f(mid) < 0:
            b = mid
        else:
            a = mid
        root = mid

    return {"root": root, "iterations": len(errors), "converged": converged,
            "errors": errors, "history": history}


def newton_raphson(f, df, x0, tol=1e-6, max_iter=100):
    errors, history = [], []
    x, converged = x0, False

    for _ in range(max_iter):
        fx = f(x)
        errors.append(abs(fx))
        history.append(x)

        if abs(fx) < tol:
            converged = True
            break

        dfx = df(x)
        if dfx == 0:
            break
        x = x - fx / dfx

    return {"root": x, "iterations": len(errors), "converged": converged,
            "errors": errors, "history": history}


def secant(f, x0, x1, tol=1e-6, max_iter=100):
    errors, history = [], []
    converged = False

    for _ in range(max_iter):
        fx0, fx1 = f(x0), f(x1)
        errors.append(abs(fx1))
        history.append(x1)

        if abs(fx1) < tol:
            converged = True
            break

        if fx1 - fx0 == 0:
            break

        x2 = x1 - fx1 * (x1 - x0) / (fx1 - fx0)
        x0, x1 = x1, x2

    return {"root": x1, "iterations": len(errors), "converged": converged,
            "errors": errors, "history": history}


def fixed_point(g, x0, tol=1e-6, max_iter=100):
    errors, history = [], []
    x, converged = x0, False

    for _ in range(max_iter):
        try:
            x_new = g(x)
        except Exception:
            break

        err = abs(x_new - x)
        errors.append(err)
        history.append(x_new)

        if err < tol:
            converged, x = True, x_new
            break
        x = x_new

    return {"root": x, "iterations": len(errors), "converged": converged,
            "errors": errors, "history": history}


def regula_falsi(f, a, b, tol=1e-6, max_iter=100):
    """False Position method — weighted bisection using function values."""
    errors, history = [], []
    root, converged = None, False

    if f(a) * f(b) > 0:
        return {"root": None, "iterations": 0, "converged": False, "errors": [], "history": []}

    for _ in range(max_iter):
        fa, fb = f(a), f(b)
        if fb - fa == 0:
            break
        c = b - fb * (b - a) / (fb - fa)
        fc = f(c)
        err = abs(fc)
        errors.append(err)
        history.append(c)

        if err < tol:
            root, converged = c, True
            break

        if fa * fc < 0:
            b = c
        else:
            a = c
        root = c

    return {"root": root, "iterations": len(errors), "converged": converged,
            "errors": errors, "history": history}


def steffensen(g, x0, tol=1e-6, max_iter=100):
    """Steffensen's method — accelerated fixed-point using Aitken's Δ² process."""
    errors, history = [], []
    x, converged = x0, False

    for _ in range(max_iter):
        try:
            gx  = g(x)
            ggx = g(gx)
            denom = ggx - 2*gx + x
            if abs(denom) < 1e-14:
                break
            x_new = x - (gx - x)**2 / denom
        except Exception:
            break

        err = abs(x_new - x)
        errors.append(err)
        history.append(x_new)

        if err < tol:
            converged, x = True, x_new
            break
        x = x_new

    return {"root": x, "iterations": len(errors), "converged": converged,
            "errors": errors, "history": history}
