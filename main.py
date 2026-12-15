"""
Algorithm Convergence Visualizer  ·  EdTech Edition
Graphical comparison of numerical root-finding methods
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.ticker import LogLocator
import numpy as np

from algorithms import bisection, newton_raphson, secant, fixed_point, regula_falsi
from functions import FUNCTIONS

# ── Palette ────────────────────────────────────────────────────────────────────
BG       = "#0d1117"
PANEL    = "#161b22"
CARD     = "#21262d"
BORDER   = "#30363d"
TEXT     = "#e6edf3"
SUBTEXT  = "#8b949e"
ACCENT   = "#58a6ff"
SUCCESS  = "#3fb950"
WARNING  = "#d29922"
DANGER   = "#f85149"

ALGO_COLORS = {
    "Bisection":      "#58a6ff",   # blue
    "Newton-Raphson": "#3fb950",   # green
    "Secant":         "#f0883e",   # orange
    "Fixed-Point":    "#bc8cff",   # purple
    "Regula Falsi":   "#ff7b72",   # red
}

ALGO_MARKERS = {
    "Bisection":      "o",
    "Newton-Raphson": "s",
    "Secant":         "^",
    "Fixed-Point":    "D",
    "Regula Falsi":   "v",
}

plt.rcParams.update({
    "font.family":       "monospace",
    "axes.facecolor":    "#0d1117",
    "figure.facecolor":  "#0d1117",
    "axes.edgecolor":    BORDER,
    "axes.labelcolor":   SUBTEXT,
    "xtick.color":       SUBTEXT,
    "ytick.color":       SUBTEXT,
    "grid.color":        BORDER,
    "grid.linestyle":    "--",
    "grid.alpha":        0.4,
    "legend.facecolor":  CARD,
    "legend.edgecolor":  BORDER,
    "legend.labelcolor": TEXT,
    "text.color":        TEXT,
})


# ── Styled widget helpers ───────────────────────────────────────────────────────
def label(parent, text, size=10, bold=False, color=TEXT, **kw):
    font = ("Segoe UI", size, "bold" if bold else "normal")
    kw.pop("bg", None)  # avoid duplicate if caller passes bg=
    return tk.Label(parent, text=text, bg=parent["bg"], fg=color, font=font, **kw)


def section_header(parent, text):
    f = tk.Frame(parent, bg=parent["bg"])
    f.pack(fill=tk.X, pady=(12, 4))
    tk.Frame(f, bg=BORDER, height=1).pack(fill=tk.X)
    label(f, f"  {text}", size=9, color=SUBTEXT).pack(anchor="w", pady=(3, 0))
    return f


def styled_entry(parent, var, width=22):
    e = tk.Entry(parent, textvariable=var, bg=CARD, fg=TEXT,
                 insertbackground=ACCENT, relief="flat",
                 font=("Segoe UI", 10), width=width,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=ACCENT)
    e.pack(pady=(2, 6), ipady=4)
    return e


def styled_check(parent, text, var, color):
    dot = "●"
    f = tk.Frame(parent, bg=parent["bg"], cursor="hand2")
    f.pack(anchor="w", pady=2)
    tk.Checkbutton(f, text=f" {dot} {text}", variable=var,
                   bg=parent["bg"], fg=color, selectcolor=CARD,
                   activebackground=parent["bg"], activeforeground=color,
                   font=("Segoe UI", 10), relief="flat",
                   highlightthickness=0).pack(side=tk.LEFT)
    return f


# ── Main App ───────────────────────────────────────────────────────────────────
class ConvergenceVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Algorithm Convergence Visualizer")
        self.root.geometry("1400x820")
        self.root.configure(bg=BG)
        self.root.minsize(1100, 700)

        self._style_ttk()
        self._build_ui()
        self._draw_placeholder()

    # ── TTK style ──────────────────────────────────────────────────────────────
    def _style_ttk(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TCombobox",
                    fieldbackground=CARD, background=CARD,
                    foreground=TEXT, selectbackground=ACCENT,
                    selectforeground=BG, bordercolor=BORDER,
                    arrowcolor=SUBTEXT, font=("Segoe UI", 10))
        s.map("TCombobox", fieldbackground=[("readonly", CARD)],
              foreground=[("readonly", TEXT)])
        s.configure("Treeview",
                    background=CARD, foreground=TEXT,
                    fieldbackground=CARD, rowheight=22,
                    font=("Segoe UI", 9))
        s.configure("Treeview.Heading",
                    background=PANEL, foreground=SUBTEXT,
                    font=("Segoe UI", 9, "bold"), relief="flat")
        s.map("Treeview", background=[("selected", ACCENT)],
              foreground=[("selected", BG)])

    # ── UI Layout ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Top bar ──
        topbar = tk.Frame(self.root, bg=PANEL, height=48)
        topbar.pack(fill=tk.X, side=tk.TOP)
        topbar.pack_propagate(False)
        tk.Frame(topbar, bg=ACCENT, width=4).pack(side=tk.LEFT, fill=tk.Y)
        label(topbar, "  Algorithm Convergence Visualizer",
              size=14, bold=True, color=TEXT).pack(side=tk.LEFT, padx=8)
        label(topbar, "Numerical Methods · EdTech Tool",
              size=9, color=SUBTEXT).pack(side=tk.LEFT, padx=4)

        # ── Main body ──
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)

        # Left sidebar
        sidebar = tk.Frame(body, bg=PANEL, width=300)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 1))
        sidebar.pack_propagate(False)

        self._build_sidebar(sidebar)

        # Right content
        content = tk.Frame(body, bg=BG)
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_plots(content)
        self._build_table(content)

    # ── Sidebar ────────────────────────────────────────────────────────────────
    def _build_sidebar(self, parent):
        # ── Scrollable sidebar using Canvas + Scrollbar ──
        canvas = tk.Canvas(parent, bg=PANEL, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scroll_frame = tk.Frame(canvas, bg=PANEL)
        win_id = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        def _on_frame_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(e):
            canvas.itemconfig(win_id, width=e.width)

        def _on_mousewheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

        scroll_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # ── padding wrapper ──
        inner = tk.Frame(scroll_frame, bg=PANEL)
        inner.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        # Function selector
        section_header(inner, "FUNCTION")
        self.func_var = tk.StringVar(value=list(FUNCTIONS.keys())[0])
        self.func_combo = ttk.Combobox(inner, textvariable=self.func_var,
                                       values=list(FUNCTIONS.keys()),
                                       state="readonly", width=28)
        self.func_combo.pack(pady=(2, 4))
        self.func_combo.bind("<<ComboboxSelected>>", self._on_func_change)

        self.desc_label = label(inner, FUNCTIONS[self.func_var.get()]["desc"],
                                size=8, color=SUBTEXT)
        self.desc_label.pack(anchor="w", pady=(0, 4))

        # Algorithms
        section_header(inner, "ALGORITHMS")
        self.algo_vars = {}
        for algo, color in ALGO_COLORS.items():
            var = tk.BooleanVar(value=algo in ("Bisection", "Newton-Raphson", "Secant"))
            styled_check(inner, algo, var, color)
            self.algo_vars[algo] = var

        # Parameters
        section_header(inner, "PARAMETERS")
        fn_key = self.func_var.get()
        a_def, b_def = FUNCTIONS[fn_key]["interval"]

        params = [
            ("Interval  a", str(a_def)),
            ("Interval  b", str(b_def)),
            ("Tolerance",   "1e-6"),
            ("Max Iterations", "60"),
        ]
        self.param_vars = {}
        for lbl, default in params:
            label(inner, lbl, size=9, color=SUBTEXT).pack(anchor="w")
            var = tk.StringVar(value=default)
            styled_entry(inner, var)
            self.param_vars[lbl] = var

        # Plot options
        section_header(inner, "DISPLAY OPTIONS")
        self.show_markers = tk.BooleanVar(value=True)
        self.show_fill    = tk.BooleanVar(value=True)
        self.show_cobweb  = tk.BooleanVar(value=False)
        for text, var in [("Show markers", self.show_markers),
                          ("Fill under curve", self.show_fill),
                          ("Cobweb diagram (Fixed-Point)", self.show_cobweb)]:
            tk.Checkbutton(inner, text=text, variable=var,
                           bg=PANEL, fg=SUBTEXT, selectcolor=CARD,
                           activebackground=PANEL, font=("Segoe UI", 9),
                           highlightthickness=0).pack(anchor="w", pady=1)

        # Custom equation
        section_header(inner, "CUSTOM EQUATION")
        label(inner, "f(x)  — use x, sin, cos, exp, log, pi, e",
              size=8, color=SUBTEXT).pack(anchor="w")
        self.custom_f_var = tk.StringVar(value="x**3 - x - 2")
        styled_entry(inner, self.custom_f_var)

        label(inner, "f'(x)  — derivative (for Newton-Raphson)",
              size=8, color=SUBTEXT).pack(anchor="w")
        self.custom_df_var = tk.StringVar(value="3*x**2 - 1")
        styled_entry(inner, self.custom_df_var)

        label(inner, "g(x)  — fixed-point form  x = g(x)",
              size=8, color=SUBTEXT).pack(anchor="w")
        self.custom_g_var = tk.StringVar(value="(x + 2)**(1/3)")
        styled_entry(inner, self.custom_g_var)

        tk.Button(inner, text="＋  Add Custom Equation",
                  command=self._add_custom_equation,
                  bg=CARD, fg=ACCENT,
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  highlightthickness=1, highlightbackground=ACCENT,
                  activebackground=BORDER, activeforeground=ACCENT
                  ).pack(fill=tk.X, pady=(0, 4))

        self.custom_status = label(inner, "", size=8, color=SUCCESS)
        self.custom_status.pack(anchor="w")

        # Run button
        tk.Frame(inner, bg=BORDER, height=1).pack(fill=tk.X, pady=12)
        self.run_btn = tk.Button(inner, text="▶  Run Visualization",
                                 command=self._run,
                                 bg=ACCENT, fg=BG,
                                 font=("Segoe UI", 11, "bold"),
                                 relief="flat", padx=12, pady=8,
                                 cursor="hand2", activebackground="#79c0ff",
                                 activeforeground=BG)
        self.run_btn.pack(fill=tk.X, pady=(0, 6))

        tk.Button(inner, text="⟳  Reset",
                  command=self._reset,
                  bg=CARD, fg=SUBTEXT,
                  font=("Segoe UI", 9), relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  activebackground=BORDER, activeforeground=TEXT
                  ).pack(fill=tk.X, pady=(0, 16))

    # ── Plot area ──────────────────────────────────────────────────────────────
    def _build_plots(self, parent):
        plot_frame = tk.Frame(parent, bg=BG)
        plot_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 4))

        self.fig = plt.figure(figsize=(12, 5.5))
        gs = gridspec.GridSpec(1, 3, figure=self.fig,
                               wspace=0.38, left=0.06, right=0.97,
                               top=0.88, bottom=0.13)
        self.ax_conv   = self.fig.add_subplot(gs[0])   # convergence
        self.ax_func   = self.fig.add_subplot(gs[1])   # function + roots
        self.ax_bar    = self.fig.add_subplot(gs[2])   # iteration bar chart

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        toolbar_frame = tk.Frame(plot_frame, bg=PANEL)
        toolbar_frame.pack(fill=tk.X)
        toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        toolbar.config(bg=PANEL)
        toolbar.update()

    # ── Results table ──────────────────────────────────────────────────────────
    def _build_table(self, parent):
        table_frame = tk.Frame(parent, bg=PANEL, height=130)
        table_frame.pack(fill=tk.X, padx=8, pady=(0, 8))
        table_frame.pack_propagate(False)

        label(table_frame, "  Results", size=9, bold=True, color=SUBTEXT
              ).pack(anchor="w", pady=(6, 2))

        cols = ("Algorithm", "Root", "Iterations", "Final Error", "Converged", "Speed")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=4)
        widths = (130, 160, 90, 130, 90, 90)
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0), pady=(0, 8))
        vsb.pack(side=tk.LEFT, fill=tk.Y, pady=(0, 8))

    # ── Placeholder ────────────────────────────────────────────────────────────
    def _draw_placeholder(self):
        for ax in (self.ax_conv, self.ax_func, self.ax_bar):
            ax.set_facecolor(BG)
            for sp in ax.spines.values():
                sp.set_edgecolor(BORDER)
            ax.tick_params(colors=SUBTEXT)
        self.ax_conv.set_title("Convergence Rate", color=TEXT, pad=10, fontsize=11)
        self.ax_func.set_title("Function & Roots",  color=TEXT, pad=10, fontsize=11)
        self.ax_bar.set_title("Iterations Needed",  color=TEXT, pad=10, fontsize=11)
        for ax in (self.ax_conv, self.ax_func, self.ax_bar):
            ax.text(0.5, 0.5, "Press  ▶  Run Visualization",
                    transform=ax.transAxes, ha="center", va="center",
                    color=BORDER, fontsize=12)
        self.canvas.draw()

    # ── Callbacks ──────────────────────────────────────────────────────────────
    def _on_func_change(self, _=None):
        key = self.func_var.get()
        self.desc_label.config(text=FUNCTIONS[key]["desc"])
        a, b = FUNCTIONS[key]["interval"]
        self.param_vars["Interval  a"].set(str(a))
        self.param_vars["Interval  b"].set(str(b))

    def _add_custom_equation(self):
        import math
        f_expr  = self.custom_f_var.get().strip()
        df_expr = self.custom_df_var.get().strip()
        g_expr  = self.custom_g_var.get().strip()

        if not f_expr:
            self.custom_status.config(text="⚠  f(x) is required.", fg=WARNING)
            return

        # Safe eval namespace
        ns = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        ns.update({"e": math.e, "pi": math.pi})

        try:
            f_fn = lambda x, _e=f_expr, _ns=ns: eval(_e, {**_ns, "x": x})
            f_fn(1.0)  # test call
        except Exception as ex:
            self.custom_status.config(text=f"⚠  f(x) error: {ex}", fg=DANGER)
            return

        try:
            df_fn = (lambda x, _e=df_expr, _ns=ns: eval(_e, {**_ns, "x": x})) if df_expr else lambda x: 1
            df_fn(1.0)
        except Exception as ex:
            self.custom_status.config(text=f"⚠  f'(x) error: {ex}", fg=DANGER)
            return

        try:
            g_fn = (lambda x, _e=g_expr, _ns=ns: eval(_e, {**_ns, "x": x})) if g_expr else lambda x: x
            g_fn(1.0)
        except Exception as ex:
            self.custom_status.config(text=f"⚠  g(x) error: {ex}", fg=DANGER)
            return

        # Build a display name — truncate if long
        name = f_expr if len(f_expr) <= 24 else f_expr[:22] + "…"
        name = f"Custom: {name}"

        # Avoid duplicate keys
        base = name
        i = 2
        while name in FUNCTIONS:
            name = f"{base} ({i})"
            i += 1

        FUNCTIONS[name] = {
            "f":        f_fn,
            "df":       df_fn,
            "g":        g_fn,
            "interval": (float(self.param_vars["Interval  a"].get()),
                         float(self.param_vars["Interval  b"].get())),
            "desc":     f"Custom equation: {f_expr}",
        }

        # Refresh combobox and select new entry
        self.func_combo["values"] = list(FUNCTIONS.keys())
        self.func_var.set(name)
        self.desc_label.config(text=FUNCTIONS[name]["desc"])
        self.custom_status.config(text=f'✓  Added  "{name}"', fg=SUCCESS)


    def _reset(self):
        self._draw_placeholder()
        for row in self.tree.get_children():
            self.tree.delete(row)

    # ── Run ────────────────────────────────────────────────────────────────────
    def _run(self):
        try:
            a       = float(self.param_vars["Interval  a"].get())
            b       = float(self.param_vars["Interval  b"].get())
            tol     = float(self.param_vars["Tolerance"].get())
            max_it  = int(self.param_vars["Max Iterations"].get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric parameters.")
            return

        fn_key = self.func_var.get()
        fn     = FUNCTIONS[fn_key]
        x0     = (a + b) / 2

        runners = {
            "Bisection":      lambda: bisection(fn["f"], a, b, tol, max_it),
            "Newton-Raphson": lambda: newton_raphson(fn["f"], fn["df"], x0, tol, max_it),
            "Secant":         lambda: secant(fn["f"], a, b, tol, max_it),
            "Fixed-Point":    lambda: fixed_point(fn["g"], x0, tol, max_it),
            "Regula Falsi":   lambda: regula_falsi(fn["f"], a, b, tol, max_it),
        }

        results = {}
        for name, run in runners.items():
            if self.algo_vars[name].get():
                try:
                    results[name] = run()
                except Exception as e:
                    results[name] = {"root": None, "iterations": 0,
                                     "converged": False, "errors": [], "history": []}

        if not results:
            messagebox.showwarning("No Algorithm", "Select at least one algorithm.")
            return

        self._plot(results, fn, a, b, fn_key)
        self._update_table(results)

    # ── Plotting ───────────────────────────────────────────────────────────────
    def _style_ax(self, ax, title):
        ax.clear()
        ax.set_facecolor(BG)
        for sp in ax.spines.values():
            sp.set_edgecolor(BORDER)
        ax.tick_params(colors=SUBTEXT, labelsize=8)
        ax.set_title(title, color=TEXT, pad=10, fontsize=11, fontweight="bold")
        ax.grid(True, alpha=0.3)

    def _plot(self, results, fn, a, b, fn_key):
        # ── Plot 1: Convergence ──
        self._style_ax(self.ax_conv, "Convergence Rate")
        for name, data in results.items():
            if not data["errors"]:
                continue
            color  = ALGO_COLORS[name]
            marker = ALGO_MARKERS[name] if self.show_markers.get() else None
            iters  = list(range(len(data["errors"])))
            self.ax_conv.semilogy(iters, data["errors"],
                                  label=name, color=color, linewidth=2,
                                  marker=marker, markersize=4, markevery=max(1, len(iters)//10))
            if self.show_fill.get():
                self.ax_conv.fill_between(iters, data["errors"],
                                          alpha=0.07, color=color)

        self.ax_conv.set_xlabel("Iteration", fontsize=9)
        self.ax_conv.set_ylabel("Error  |f(x)|  (log)", fontsize=9)
        self.ax_conv.axhline(y=1e-6, color=BORDER, linestyle=":", linewidth=1,
                             label="tol = 1e-6")
        leg = self.ax_conv.legend(fontsize=8, loc="upper right")
        leg.get_frame().set_alpha(0.85)

        # ── Plot 2: Function curve + roots ──
        self._style_ax(self.ax_func, f"f(x) = {fn_key}")
        margin = abs(b - a) * 0.35
        xs = np.linspace(a - margin, b + margin, 600)
        ys = []
        for x in xs:
            try:
                v = fn["f"](x)
                ys.append(v if abs(v) < 1e4 else np.nan)
            except Exception:
                ys.append(np.nan)

        self.ax_func.plot(xs, ys, color=TEXT, linewidth=2, label="f(x)", zorder=3)
        self.ax_func.axhline(0, color=BORDER, linewidth=1, zorder=2)
        self.ax_func.axvline(0, color=BORDER, linewidth=0.5, zorder=2)

        if self.show_fill.get():
            ys_arr = np.array(ys, dtype=float)
            self.ax_func.fill_between(xs, ys_arr, 0,
                                      where=ys_arr >= 0, alpha=0.06, color=SUCCESS)
            self.ax_func.fill_between(xs, ys_arr, 0,
                                      where=ys_arr < 0,  alpha=0.06, color=DANGER)

        plotted_roots = set()
        for name, data in results.items():
            if data["root"] is None:
                continue
            r = round(data["root"], 8)
            color = ALGO_COLORS[name]
            try:
                yr = fn["f"](data["root"])
            except Exception:
                yr = 0
            self.ax_func.scatter([data["root"]], [yr], color=color,
                                 s=60, zorder=5, marker=ALGO_MARKERS[name])
            if r not in plotted_roots:
                self.ax_func.axvline(data["root"], color=color,
                                     linestyle="--", linewidth=1.2, alpha=0.6,
                                     label=f"{name}  x≈{data['root']:.5f}")
                plotted_roots.add(r)

        # Cobweb diagram overlay for Fixed-Point
        if self.show_cobweb.get() and "Fixed-Point" in results:
            fp = results["Fixed-Point"]
            if fp["history"]:
                color = ALGO_COLORS["Fixed-Point"]
                prev = fp["history"][0]
                for xn in fp["history"][1:]:
                    try:
                        self.ax_func.plot([prev, prev], [fn["g"](prev), xn],
                                          color=color, alpha=0.4, linewidth=0.8)
                        self.ax_func.plot([prev, xn], [xn, xn],
                                          color=color, alpha=0.4, linewidth=0.8)
                    except Exception:
                        pass
                    prev = xn

        leg2 = self.ax_func.legend(fontsize=7, loc="upper right")
        leg2.get_frame().set_alpha(0.85)
        self.ax_func.set_xlabel("x", fontsize=9)
        self.ax_func.set_ylabel("f(x)", fontsize=9)

        # ── Plot 3: Bar chart — iterations ──
        self._style_ax(self.ax_bar, "Iterations Needed")
        names  = [n for n, d in results.items() if d["converged"]]
        iters  = [results[n]["iterations"] for n in names]
        colors = [ALGO_COLORS[n] for n in names]

        if names:
            bars = self.ax_bar.bar(names, iters, color=colors,
                                   edgecolor=BORDER, linewidth=0.8, width=0.55)
            for bar, val in zip(bars, iters):
                self.ax_bar.text(bar.get_x() + bar.get_width()/2,
                                 bar.get_height() + 0.3, str(val),
                                 ha="center", va="bottom", color=TEXT, fontsize=9)
            self.ax_bar.set_ylabel("Iterations", fontsize=9)
            self.ax_bar.set_xticks(range(len(names)))
            self.ax_bar.set_xticklabels(names, rotation=20, ha="right", fontsize=8)
            self.ax_bar.set_ylim(0, max(iters) * 1.25 + 2)

            # Highlight fastest
            min_i = iters.index(min(iters))
            bars[min_i].set_edgecolor("#ffd700")
            bars[min_i].set_linewidth(2)
            self.ax_bar.text(bars[min_i].get_x() + bars[min_i].get_width()/2,
                             -1.8, "fastest", ha="center", color="#ffd700", fontsize=7)

        not_conv = [n for n, d in results.items() if not d["converged"] and d["root"] is not None]
        if not_conv:
            self.ax_bar.text(0.5, 0.95, f"Did not converge: {', '.join(not_conv)}",
                             transform=self.ax_bar.transAxes, ha="center",
                             color=WARNING, fontsize=7)

        self.fig.subplots_adjust(left=0.06, right=0.97, top=0.88, bottom=0.18, wspace=0.38)
        self.canvas.draw()

    # ── Table ──────────────────────────────────────────────────────────────────
    def _update_table(self, results):
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Rank by iterations (converged first)
        conv   = [(n, d) for n, d in results.items() if d["converged"]]
        noconv = [(n, d) for n, d in results.items() if not d["converged"]]
        conv.sort(key=lambda x: x[1]["iterations"])

        rank_map = {n: i+1 for i, (n, _) in enumerate(conv)}

        for name, data in conv + noconv:
            root_str  = f"{data['root']:.10f}" if data["root"] is not None else "—"
            err_str   = f"{data['errors'][-1]:.2e}" if data["errors"] else "—"
            conv_str  = "✓  Yes" if data["converged"] else "✗  No"
            rank      = rank_map.get(name, "—")
            speed_str = f"#{rank}" if isinstance(rank, int) else "—"
            self.tree.insert("", "end",
                             values=(name, root_str, data["iterations"],
                                     err_str, conv_str, speed_str))


if __name__ == "__main__":
    root = tk.Tk()
    app  = ConvergenceVisualizer(root)
    root.mainloop()
