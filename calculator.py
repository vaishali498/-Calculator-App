#!/usr/bin/env python3
"""
Calc — A Modern Desktop Calculator
Built with Python's standard library only (tkinter).
Resizes/responds to window size, keyboard support, and a colorful UI
(dark navy panel + coral/mint accents — not plain black & white).

Run with:  python calculator.py
"""

import tkinter as tk

# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------
BG_OUTER = "#0f1729"
PANEL = "#16213a"
SCREEN_BG = "#0c1122"
SCREEN_TEXT = "#eaf1ff"
SCREEN_DIM = "#93a4c9"

KEY_BG = "#223154"
KEY_HOVER = "#2b3d66"
KEY_TEXT = "#e8edf9"

OP_BG = "#1c3a38"
OP_TEXT = "#7dd8c6"
OP_HOVER = "#234945"

FUNC_BG = "#3a1c26"
FUNC_TEXT = "#ff5c7a"
FUNC_HOVER = "#4a2530"

ACCENT = "#ff8a5c"
ACCENT_DARK = "#e4713f"
EQUALS_TEXT = "#1a0f08"

FONT_DISPLAY = ("Segoe UI", 34, "bold")
FONT_HISTORY = ("Segoe UI", 12)
FONT_KEY = ("Segoe UI", 16)

OPS = {"+", "-", "*", "/"}
OP_SYMBOLS = {"+": "+", "-": "\u2212", "*": "\u00d7", "/": "\u00f7"}


class RoundedButton(tk.Canvas):
    """A colorful, rounded, hover-responsive button drawn on a Canvas."""

    def __init__(self, parent, text, command, bg, fg, hover_bg, font=FONT_KEY, radius=16):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0)
        self.command = command
        self.bg = bg
        self.hover_bg = hover_bg
        self.fg = fg
        self.text = text
        self.font = font
        self.radius = radius
        self.rect = None
        self.label = None

        self.bind("<Configure>", self._draw)
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", lambda e: self._draw(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self._draw(bg=self.bg))

    def _rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _draw(self, event=None, bg=None):
        self.delete("all")
        w = self.winfo_width() or 60
        h = self.winfo_height() or 60
        fill = bg if bg else self.bg
        self._rounded_rect(2, 2, w - 2, h - 2, self.radius, fill=fill, outline="")
        self.create_text(w / 2, h / 2, text=self.text, fill=self.fg, font=self.font)

    def _on_click(self, event):
        self.command()


class CalcApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calc")
        self.geometry("380x560")
        self.minsize(300, 460)
        self.configure(bg=BG_OUTER)

        self.current = "0"
        self.expression = ""
        self.just_evaluated = False

        self._build_ui()
        self._bind_keys()
        self._render()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        outer = tk.Frame(self, bg=BG_OUTER)
        outer.pack(fill="both", expand=True, padx=18, pady=18)

        panel = tk.Frame(outer, bg=PANEL)
        panel.pack(fill="both", expand=True)

        # Brand row
        brand = tk.Frame(panel, bg=PANEL)
        brand.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(brand, text="\u25cf Calc", bg=PANEL, fg=SCREEN_DIM,
                  font=("Segoe UI", 10, "bold")).pack(side="left")

        # Screen
        screen = tk.Frame(panel, bg=SCREEN_BG)
        screen.pack(fill="x", padx=14, pady=10)

        self.history_label = tk.Label(
            screen, text=" ", bg=SCREEN_BG, fg=SCREEN_DIM,
            font=FONT_HISTORY, anchor="e", justify="right"
        )
        self.history_label.pack(fill="x", padx=16, pady=(16, 0))

        self.result_label = tk.Label(
            screen, text="0", bg=SCREEN_BG, fg=SCREEN_TEXT,
            font=FONT_DISPLAY, anchor="e", justify="right"
        )
        self.result_label.pack(fill="x", padx=16, pady=(0, 18))

        # Keypad
        pad = tk.Frame(panel, bg=PANEL)
        pad.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        for i in range(4):
            pad.columnconfigure(i, weight=1, uniform="col")
        for i in range(5):
            pad.rowconfigure(i, weight=1, uniform="row")

        layout = [
            [("AC", self.clear_all, FUNC_BG, FUNC_TEXT, FUNC_HOVER),
             ("\u232b", self.backspace, FUNC_BG, FUNC_TEXT, FUNC_HOVER),
             ("%", self.percent, FUNC_BG, FUNC_TEXT, FUNC_HOVER),
             ("\u00f7", lambda: self.input_op("/"), OP_BG, OP_TEXT, OP_HOVER)],
            [("7", lambda: self.input_digit("7"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("8", lambda: self.input_digit("8"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("9", lambda: self.input_digit("9"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("\u00d7", lambda: self.input_op("*"), OP_BG, OP_TEXT, OP_HOVER)],
            [("4", lambda: self.input_digit("4"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("5", lambda: self.input_digit("5"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("6", lambda: self.input_digit("6"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("\u2212", lambda: self.input_op("-"), OP_BG, OP_TEXT, OP_HOVER)],
            [("1", lambda: self.input_digit("1"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("2", lambda: self.input_digit("2"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("3", lambda: self.input_digit("3"), KEY_BG, KEY_TEXT, KEY_HOVER),
             ("+", lambda: self.input_op("+"), OP_BG, OP_TEXT, OP_HOVER)],
        ]

        for r, row in enumerate(layout):
            for c, (text, cmd, bg, fg, hover) in enumerate(row):
                btn = RoundedButton(pad, text, cmd, bg, fg, hover)
                btn.grid(row=r, column=c, sticky="nsew", padx=6, pady=6)

        # Bottom row: 0 (span 2), ., =
        zero_btn = RoundedButton(pad, "0", lambda: self.input_digit("0"), KEY_BG, KEY_TEXT, KEY_HOVER)
        zero_btn.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=6, pady=6)

        dot_btn = RoundedButton(pad, ".", lambda: self.input_digit("."), KEY_BG, KEY_TEXT, KEY_HOVER)
        dot_btn.grid(row=4, column=2, sticky="nsew", padx=6, pady=6)

        equals_btn = RoundedButton(pad, "=", self.calculate, ACCENT, EQUALS_TEXT, ACCENT_DARK,
                                    font=("Segoe UI", 18, "bold"))
        equals_btn.grid(row=4, column=3, sticky="nsew", padx=6, pady=6)

    def _bind_keys(self):
        self.bind("<Key>", self._on_key)

    # ------------------------------------------------------------------
    # Calculator logic
    # ------------------------------------------------------------------
    def _render(self):
        self.result_label.config(text=self._format(self.current))
        self.history_label.config(text=self.expression if self.expression else " ")

    def _format(self, val):
        if val == "Error":
            return val
        try:
            num = float(val)
        except ValueError:
            return val
        if val.endswith("."):
            return val
        if abs(num) >= 1e12:
            return f"{num:.4e}"
        if num == int(num) and "." not in val:
            return str(int(num))
        return val

    def input_digit(self, d):
        if self.just_evaluated:
            self.current = "0"
            self.expression = ""
            self.just_evaluated = False
        if self.current == "0" and d != ".":
            self.current = d
        elif d == "." and "." in self.current:
            return
        else:
            self.current += d
        self._render()

    def input_op(self, op):
        self.just_evaluated = False
        if self.expression and self.expression.strip()[-1] in OP_SYMBOLS.values():
            self.expression = self.expression.strip()[:-1].strip() + f" {OP_SYMBOLS[op]} "
        else:
            self.expression += f"{self.current} {OP_SYMBOLS[op]} "
        self.current = "0"
        self._render()

    def calculate(self):
        full = self.expression + self.current
        sanitized = full
        for sym, real in [("\u00d7", "*"), ("\u00f7", "/"), ("\u2212", "-")]:
            sanitized = sanitized.replace(sym, real)
        try:
            value = self._safe_eval(sanitized)
            self.current = str(round(value, 10))
            self.expression = full + " ="
            self.just_evaluated = True
        except Exception:
            self.current = "Error"
            self.expression = ""
            self.just_evaluated = True
        self._render()

    def _safe_eval(self, expr):
        """Evaluate a simple arithmetic string safely (digits, + - * / . and spaces only)."""
        allowed = set("0123456789+-*/. ")
        if not set(expr) <= allowed:
            raise ValueError("Invalid characters in expression")
        result = eval(expr, {"__builtins__": {}}, {})
        if not isinstance(result, (int, float)) or result != result or result in (float("inf"), float("-inf")):
            raise ValueError("Invalid result")
        return result

    def clear_all(self):
        self.current = "0"
        self.expression = ""
        self.just_evaluated = False
        self._render()

    def backspace(self):
        if self.just_evaluated:
            self.clear_all()
            return
        self.current = self.current[:-1] if len(self.current) > 1 else "0"
        self._render()

    def percent(self):
        try:
            self.current = str(float(self.current) / 100)
        except ValueError:
            pass
        self._render()

    def _on_key(self, event):
        key = event.char
        if key.isdigit():
            self.input_digit(key)
        elif key == ".":
            self.input_digit(".")
        elif key in OPS:
            self.input_op(key)
        elif event.keysym in ("Return", "KP_Enter"):
            self.calculate()
        elif event.keysym == "BackSpace":
            self.backspace()
        elif event.keysym == "Escape":
            self.clear_all()
        elif key == "%":
            self.percent()


if __name__ == "__main__":
    app = CalcApp()
    app.mainloop()
