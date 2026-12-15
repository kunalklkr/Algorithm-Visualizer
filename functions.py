"""
Predefined test functions for convergence analysis.
Each entry:
  f        - function f(x)
  df       - derivative f'(x)
  g        - fixed-point form x = g(x)
  interval - suggested [a, b] bracket
  desc     - short description for the UI
"""

import math

FUNCTIONS = {
    "x³ - x - 2": {
        "f":        lambda x: x**3 - x - 2,
        "df":       lambda x: 3*x**2 - 1,
        "g":        lambda x: (x + 2) ** (1/3),
        "interval": (1, 2),
        "desc":     "Classic cubic — one real root near 1.52",
    },
    "cos(x) - x": {
        "f":        lambda x: math.cos(x) - x,
        "df":       lambda x: -math.sin(x) - 1,
        "g":        lambda x: math.cos(x),
        "interval": (0, 1),
        "desc":     "Transcendental — Dottie number ≈ 0.739",
    },
    "eˣ - 3x": {
        "f":        lambda x: math.exp(x) - 3*x,
        "df":       lambda x: math.exp(x) - 3,
        "g":        lambda x: math.exp(x) / 3,
        "interval": (0, 1),
        "desc":     "Exponential vs linear — root near 0.619",
    },
    "x² - 4": {
        "f":        lambda x: x**2 - 4,
        "df":       lambda x: 2*x,
        "g":        lambda x: 4 / x if x != 0 else 1e-9,
        "interval": (1, 3),
        "desc":     "Simple quadratic — root at x = 2",
    },
    "sin(x) - x/2": {
        "f":        lambda x: math.sin(x) - x/2,
        "df":       lambda x: math.cos(x) - 0.5,
        "g":        lambda x: 2 * math.sin(x),
        "interval": (1, 2),
        "desc":     "Trig vs linear — root near 1.895",
    },
    "ln(x) - cos(x)": {
        "f":        lambda x: math.log(x) - math.cos(x) if x > 0 else float("inf"),
        "df":       lambda x: 1/x + math.sin(x) if x > 0 else float("inf"),
        "g":        lambda x: math.exp(math.cos(x)),
        "interval": (1, 2),
        "desc":     "Log vs cosine — root near 1.303",
    },
    "x⁴ - 3x² + 2": {
        "f":        lambda x: x**4 - 3*x**2 + 2,
        "df":       lambda x: 4*x**3 - 6*x,
        "g":        lambda x: (3*x**2 - 2) ** 0.5 if 3*x**2 - 2 >= 0 else 0,
        "interval": (1, 2),
        "desc":     "Quartic — roots at x = 1 and x = √2",
    },
    "x·eˣ - 1": {
        "f":        lambda x: x * math.exp(x) - 1,
        "df":       lambda x: math.exp(x) * (x + 1),
        "g":        lambda x: math.exp(-x),
        "interval": (0, 1),
        "desc":     "Product form — root near 0.567 (Omega constant)",
    },
    "tan(x) - x": {
        "f":        lambda x: math.tan(x) - x,
        "df":       lambda x: 1/math.cos(x)**2 - 1,
        "g":        lambda x: math.atan(x) + math.pi,
        "interval": (4, 4.6),
        "desc":     "Tangent intersection — root near 4.493",
    },
    "x³ - 2x - 5": {
        "f":        lambda x: x**3 - 2*x - 5,
        "df":       lambda x: 3*x**2 - 2,
        "g":        lambda x: (2*x + 5) ** (1/3),
        "interval": (2, 3),
        "desc":     "Wallis' classic example — root near 2.095",
    },
    "2x - eˣ/2": {
        "f":        lambda x: 2*x - math.exp(x)/2,
        "df":       lambda x: 2 - math.exp(x)/2,
        "g":        lambda x: math.exp(x) / 4,
        "interval": (0, 1),
        "desc":     "Linear vs exponential — root near 0.352",
    },
    "x² - sin(x) - 0.5": {
        "f":        lambda x: x**2 - math.sin(x) - 0.5,
        "df":       lambda x: 2*x - math.cos(x),
        "g":        lambda x: (math.sin(x) + 0.5) ** 0.5,
        "interval": (1, 2),
        "desc":     "Quadratic vs sine — root near 1.497",
    },
    "cosh(x) - 1 - x²/2": {
        "f":        lambda x: math.cosh(x) - 1 - x**2/2,
        "df":       lambda x: math.sinh(x) - x,
        "g":        lambda x: (2*(math.cosh(x) - 1)) ** 0.5,
        "interval": (0.5, 2),
        "desc":     "Hyperbolic — root near 1.657",
    },
    "x·ln(x) - 1": {
        "f":        lambda x: x * math.log(x) - 1 if x > 0 else float("inf"),
        "df":       lambda x: math.log(x) + 1 if x > 0 else float("inf"),
        "g":        lambda x: math.exp(1/x) if x != 0 else 1,
        "interval": (1, 2),
        "desc":     "Log product — root near 1.763",
    },
}
