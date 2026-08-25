"""
AI-Powered Supply Chain Data Analytics Dashboard
A dark-themed Tkinter UI with embedded matplotlib charts showing
inventory levels, logistics metrics, and KPIs — styled after a
modern analytics dashboard.

Run:  python dashboard.py
Requires: matplotlib, numpy  (pip install matplotlib numpy)
"""

import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import FancyBboxPatch

# ---------------------------------------------------------------------------
# THEME
# ---------------------------------------------------------------------------
BG_MAIN     = "#0b0e14"   # app background
BG_PANEL    = "#12151f"   # card background
BG_PANEL_2  = "#161a26"   # slightly lighter card
BORDER      = "#232838"
TEXT_MAIN   = "#e8eaf0"
TEXT_DIM    = "#7b8299"
ACCENT_BLUE   = "#4fd1ff"
ACCENT_PURPLE = "#b28dff"
ACCENT_PINK   = "#ff6fb0"
ACCENT_GREEN  = "#3ee6a6"
ACCENT_YELLOW = "#ffd166"
GRID_COLOR    = "#1d2230"

FONT_TITLE = ("Segoe UI", 13, "bold")
FONT_SUB   = ("Segoe UI", 9)
FONT_KPI   = ("Segoe UI", 20, "bold")
FONT_KPI_LABEL = ("Segoe UI", 9)
FONT_SMALL = ("Segoe UI", 8)

plt.rcParams.update({
    "figure.facecolor": BG_PANEL,
    "axes.facecolor": BG_PANEL,
    "axes.edgecolor": BORDER,
    "axes.labelcolor": TEXT_DIM,
    "xtick.color": TEXT_DIM,
    "ytick.color": TEXT_DIM,
    "text.color": TEXT_MAIN,
    "grid.color": GRID_COLOR,
    "font.size": 8,
    "font.family": "Segoe UI",
})


def style_axes(ax, grid=True):
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)
    if grid:
        ax.grid(True, axis="y", linewidth=0.6, alpha=0.6)
    ax.set_axisbelow(True)


class Card(tk.Frame):
    """A rounded-look panel container with a title header."""
    def __init__(self, master, title, subtitle=None, **kw):
        super().__init__(master, bg=BG_PANEL, highlightbackground=BORDER,
                          highlightthickness=1, bd=0, **kw)
        header = tk.Frame(self, bg=BG_PANEL)
        header.pack(fill="x", padx=14, pady=(12, 4))
        tk.Label(header, text=title, font=FONT_TITLE, fg=TEXT_MAIN,
                  bg=BG_PANEL, anchor="w").pack(side="left")
        if subtitle:
            tk.Label(header, text=subtitle, font=FONT_SUB, fg=TEXT_DIM,
                      bg=BG_PANEL, anchor="e").pack(side="right")
        self.body = tk.Frame(self, bg=BG_PANEL)
        self.body.pack(fill="both", expand=True, padx=10, pady=(0, 10))


class KPICard(tk.Frame):
    def __init__(self, master, label, value, delta, delta_positive=True, **kw):
        super().__init__(master, bg=BG_PANEL_2, highlightbackground=BORDER,
                          highlightthickness=1, **kw)
        tk.Label(self, text=label, font=FONT_KPI_LABEL, fg=TEXT_DIM,
                  bg=BG_PANEL_2, anchor="w").pack(fill="x", padx=12, pady=(10, 0))
        tk.Label(self, text=value, font=FONT_KPI, fg=TEXT_MAIN,
                  bg=BG_PANEL_2, anchor="w").pack(fill="x", padx=12)
        color = ACCENT_GREEN if delta_positive else ACCENT_PINK
        arrow = "▲" if delta_positive else "▼"
        tk.Label(self, text=f"{arrow} {delta}", font=FONT_SMALL, fg=color,
                  bg=BG_PANEL_2, anchor="w").pack(fill="x", padx=12, pady=(0, 10))


class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supply Chain Analytics — AI Dashboard")
        self.geometry("1500x900")
        self.configure(bg=BG_MAIN)
        self.minsize(1100, 700)

        self._build_topbar()

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=0)
        body.rowconfigure(1, weight=1)
        body.rowconfigure(2, weight=1)

        # KPI row across the top
        self._build_kpi_row(body)

        # Left column: main trend chart + inventory area chart
        left = tk.Frame(body, bg=BG_MAIN)
        left.grid(row=1, column=0, rowspan=2, sticky="nsew", padx=(0, 8))
        left.rowconfigure(0, weight=1)
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        self._build_trend_card(left).grid(row=0, column=0, sticky="nsew", pady=(12, 8))
        self._build_inventory_card(left).grid(row=1, column=0, sticky="nsew", pady=(8, 0))

        # Right column: logistics + regional bars + status
        right = tk.Frame(body, bg=BG_MAIN)
        right.grid(row=1, column=1, rowspan=2, sticky="nsew", padx=(8, 0))
        right.rowconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        right.rowconfigure(2, weight=0)
        right.columnconfigure(0, weight=1)

        self._build_logistics_card(right).grid(row=0, column=0, sticky="nsew", pady=(12, 8))
        self._build_regional_bars_card(right).grid(row=1, column=0, sticky="nsew", pady=(8, 8))
        self._build_status_card(right).grid(row=2, column=0, sticky="nsew", pady=(8, 0))

    # ------------------------------------------------------------------
    def _build_topbar(self):
        bar = tk.Frame(self, bg=BG_MAIN, height=56)
        bar.pack(fill="x", padx=16, pady=(14, 6))

        tk.Label(bar, text="⬡  Supply Chain Command Center", font=("Segoe UI", 15, "bold"),
                  fg=TEXT_MAIN, bg=BG_MAIN).pack(side="left")

        right = tk.Frame(bar, bg=BG_MAIN)
        right.pack(side="right")
        for txt in ["Live", "Export", "⚙"]:
            tk.Label(right, text=txt, font=FONT_SUB, fg=TEXT_DIM, bg=BG_PANEL_2,
                      padx=12, pady=6).pack(side="right", padx=4)
        dot = tk.Label(right, text="●", font=("Segoe UI", 10), fg=ACCENT_GREEN, bg=BG_MAIN)
        dot.pack(side="right", padx=(0, 6))

    def _build_kpi_row(self, parent):
        row = tk.Frame(parent, bg=BG_MAIN)
        row.grid(row=0, column=0, columnspan=2, sticky="ew")
        for i in range(4):
            row.columnconfigure(i, weight=1)

        kpis = [
            ("Total Inventory Value", "$4.82M", "3.4%", True),
            ("On-Time Delivery", "96.1%", "1.2%", True),
            ("Avg. Lead Time", "6.4 days", "0.6 days", False),
            ("Active Shipments", "1,284", "8.7%", True),
        ]
        for i, (label, value, delta, pos) in enumerate(kpis):
            KPICard(row, label, value, delta, pos).grid(
                row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))

    # ------------------------------------------------------------------
    def _build_trend_card(self, parent):
        card = Card(parent, "Inventory & Demand Trend", "Last 12 Weeks")
        fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
        x = np.arange(12)

        rng = np.random.default_rng(7)
        stock   = np.cumsum(rng.normal(3, 4, 12)) + 420
        demand  = np.cumsum(rng.normal(2, 3, 12)) + 380
        reorder = np.cumsum(rng.normal(0.5, 2, 12)) + 300
        backlog = np.cumsum(rng.normal(-1, 2, 12)) + 120

        for series, color, label in [
            (stock, ACCENT_PURPLE, "Stock on Hand"),
            (demand, ACCENT_BLUE, "Forecast Demand"),
            (reorder, ACCENT_YELLOW, "Reorder Point"),
            (backlog, ACCENT_PINK, "Backorders"),
        ]:
            ax.plot(x, series, color=color, linewidth=2, marker="o", markersize=3, label=label)

        style_axes(ax)
        ax.set_xticks(x)
        ax.set_xticklabels([f"W{i+1}" for i in x], fontsize=7)
        ax.legend(loc="upper left", frameon=False, fontsize=7, ncol=4,
                   bbox_to_anchor=(0, 1.18), labelcolor=TEXT_DIM)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=card.body)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return card

    def _build_inventory_card(self, parent):
        card = Card(parent, "Warehouse Stock Levels", "Region: All")
        fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
        x = np.arange(20)
        rng = np.random.default_rng(3)
        y = 200 + np.cumsum(rng.normal(0, 6, 20))
        y2 = y * 0.55 + rng.normal(0, 4, 20) + 40

        ax.fill_between(x, y, color=ACCENT_BLUE, alpha=0.25)
        ax.plot(x, y, color=ACCENT_BLUE, linewidth=2)
        ax.fill_between(x, y2, color=ACCENT_GREEN, alpha=0.20)
        ax.plot(x, y2, color=ACCENT_GREEN, linewidth=1.5)

        style_axes(ax)
        ax.set_xticks([])
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=card.body)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return card

    # ------------------------------------------------------------------
    def _build_logistics_card(self, parent):
        card = Card(parent, "Logistics Overview", "Shipments / Route")
        fig, ax = plt.subplots(figsize=(4.5, 3), dpi=100)
        rng = np.random.default_rng(11)
        x = np.arange(10)
        y = 50 + np.cumsum(rng.normal(0, 5, 10))
        ax.plot(x, y, color=ACCENT_PINK, linewidth=2, marker="D", markersize=4)
        style_axes(ax)
        ax.set_xticks([])
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=card.body)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return card

    def _build_regional_bars_card(self, parent):
        card = Card(parent, "Regional Fulfillment", "Units / Day")
        fig, ax = plt.subplots(figsize=(4.5, 3), dpi=100)
        regions = ["N.A.", "EMEA", "APAC", "S.A.", "AFR"]
        rng = np.random.default_rng(5)
        vals = rng.integers(30, 100, size=5)
        colors = [ACCENT_BLUE, ACCENT_PURPLE, ACCENT_GREEN, ACCENT_PINK, ACCENT_YELLOW]
        ax.bar(regions, vals, color=colors, width=0.55)
        style_axes(ax)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=card.body)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return card

    def _build_status_card(self, parent):
        card = tk.Frame(parent, bg=BG_PANEL, highlightbackground=BORDER,
                          highlightthickness=1)
        inner = tk.Frame(card, bg=BG_PANEL)
        inner.pack(fill="x", padx=14, pady=10)
        tk.Label(inner, text="System Status", font=FONT_TITLE, fg=TEXT_MAIN,
                  bg=BG_PANEL, anchor="w").pack(fill="x")

        items = [
            ("Data Pipeline", ACCENT_GREEN, "Healthy"),
            ("Forecast Model", ACCENT_GREEN, "Healthy"),
            ("Carrier API", ACCENT_YELLOW, "Degraded"),
        ]
        for name, color, status in items:
            row = tk.Frame(inner, bg=BG_PANEL)
            row.pack(fill="x", pady=3)
            tk.Label(row, text="●", fg=color, bg=BG_PANEL, font=("Segoe UI", 9)).pack(side="left")
            tk.Label(row, text=name, fg=TEXT_MAIN, bg=BG_PANEL, font=FONT_SUB).pack(side="left", padx=(6, 0))
            tk.Label(row, text=status, fg=TEXT_DIM, bg=BG_PANEL, font=FONT_SUB).pack(side="right")
        return card


if __name__ == "__main__":
    app = Dashboard()
    app.mainloop()
