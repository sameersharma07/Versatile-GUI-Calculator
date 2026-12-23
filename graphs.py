
import tkinter as tk
from tkinter import messagebox, filedialog
import ast
import math
import operator
import importlib.util


# ============================================================
# DEPENDENCY LOADING
# ============================================================

def load_plotting_dependencies():

    missing = []

    if importlib.util.find_spec("numpy") is None:
        missing.append("numpy")

    if importlib.util.find_spec("matplotlib") is None:
        missing.append("matplotlib")

    if missing:
        raise RuntimeError(
            "Required packages are missing:\n"
            + ", ".join(missing)
            + "\n\nInstall them using:\n"
            + "python -m pip install numpy matplotlib"
        )

    import numpy as np

    from matplotlib.figure import Figure

    from matplotlib.backends.backend_tkagg import (
        FigureCanvasTkAgg,
        NavigationToolbar2Tk
    )

    return np, Figure, FigureCanvasTkAgg, NavigationToolbar2Tk


# ============================================================
# GRAPH PLOTTER
# ============================================================

class Graphs:

    # ========================================================
    # INITIALISATION
    # ========================================================

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.np, Figure, FigureCanvasTkAgg, NavigationToolbar2Tk = (
            load_plotting_dependencies()
        )

        self.Figure = Figure
        self.FigureCanvasTkAgg = FigureCanvasTkAgg
        self.NavigationToolbar2Tk = NavigationToolbar2Tk

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.functions = []
        self.function_counter = 0

        self.x_min = -10
        self.x_max = 10
        self.y_min = -10
        self.y_max = 10

        self.plot_points = 1000
        self.closed = False

        self.create_ui()
        self.plot_graph()

    # ========================================================
    # UI HELPERS
    # ========================================================

    def make_card(self, parent, title):

        card = tk.Frame(
            parent,
            bg=self.colors["CARD"],
            padx=10,
            pady=8
        )

        tk.Label(
            card,
            text=title,
            bg=self.colors["CARD"],
            fg=self.colors["FG"],
            font=("Segoe UI", 10, "bold")
        ).pack(
            anchor="w",
            pady=(0, 6)
        )

        return card

    def make_label(self, parent, text):

        tk.Label(
            parent,
            text=text,
            bg=self.colors["CARD"],
            fg=self.colors["FG"],
            font=("Segoe UI", 8)
        ).pack(
            anchor="w",
            pady=(4, 1)
        )

    def make_entry(self, parent, default=""):

        entry = tk.Entry(
            parent,
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            insertbackground=self.colors["FG"],
            relief="flat",
            font=("Consolas", 9)
        )

        entry.pack(
            fill="x",
            ipady=4,
            pady=3
        )

        if default != "":
            entry.insert(0, str(default))

        return entry

    def make_button(self, parent, text, command):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=self.colors["BUTTON"],
            fg=self.colors["FG"],
            activebackground=self.colors["HOVER"],
            activeforeground=self.colors["FG"],
            relief="flat",
            padx=8,
            pady=6,
            cursor="hand2",
            font=("Segoe UI", 9)
        )

    # ========================================================
    # MAIN UI
    # ========================================================

    def create_ui(self):

        c = self.colors

        self.heading = tk.Label(
            self.frame,
            text="Graph Plotter",
            font=("Segoe UI", 18, "bold"),
            bg=c["WORKSPACE"],
            fg=c["FG"]
        )

        self.heading.pack(
            anchor="w",
            padx=16,
            pady=(12, 8)
        )

        self.main_area = tk.Frame(
            self.frame,
            bg=c["WORKSPACE"]
        )

        self.main_area.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self.main_area.grid_columnconfigure(
            0,
            weight=0
        )

        self.main_area.grid_columnconfigure(
            1,
            weight=1
        )

        self.main_area.grid_rowconfigure(
            0,
            weight=1
        )

        # Left control panel

        self.sidebar = tk.Frame(
            self.main_area,
            bg=c["WORKSPACE"],
            width=230
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="ns",
            padx=(0, 8)
        )

        self.sidebar.grid_propagate(False)

        self.create_function_controls()
        self.create_range_controls()
        self.create_display_controls()

        # Right graph area

        self.graph_container = tk.Frame(
            self.main_area,
            bg=c["CARD"],
            padx=6,
            pady=6
        )

        self.graph_container.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.graph_container.grid_rowconfigure(
            0,
            weight=1
        )

        self.graph_container.grid_columnconfigure(
            0,
            weight=1
        )

        self.create_graph_area()

    # ========================================================
    # FUNCTION CONTROLS
    # ========================================================

    def create_function_controls(self):

        card = self.make_card(
            self.sidebar,
            "Functions"
        )

        card.pack(
            fill="x",
            pady=(0, 6)
        )

        self.function_entry = self.make_entry(
            card,
            "x**2"
        )

        self.make_label(
            card,
            "Function of x"
        )

        self.make_button(
            card,
            "Add function",
            self.add_function
        ).pack(
            fill="x",
            pady=4
        )

        self.make_button(
            card,
            "Remove selected",
            self.remove_function
        ).pack(
            fill="x",
            pady=2
        )

        self.make_button(
            card,
            "Clear all graphs",
            self.clear_graphs
        ).pack(
            fill="x",
            pady=2
        )

        self.function_list = tk.Listbox(
            card,
            height=6,
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            selectbackground=self.colors["SELECTED"],
            selectforeground="#FFFFFF",
            relief="flat",
            font=("Consolas", 9),
            exportselection=False
        )

        self.function_list.pack(
            fill="x",
            pady=(6, 2)
        )

        self.function_status = tk.Label(
            card,
            text="No functions added.",
            bg=self.colors["CARD"],
            fg=self.colors["MUTED"],
            font=("Segoe UI", 8),
            wraplength=190
        )

        self.function_status.pack(
            anchor="w",
            pady=3
        )

        tk.Label(
            card,
            text=(
                "Examples:\n"
                "x**2\n"
                "sin(x)\n"
                "cos(x)\n"
                "sqrt(abs(x))\n"
                "2*x + 3"
            ),
            bg=self.colors["CARD"],
            fg=self.colors["MUTED"],
            justify="left",
            font=("Consolas", 8)
        ).pack(
            anchor="w",
            pady=5
        )

        self.function_entry.bind(
            "<Return>",
            lambda event: self.add_function()
        )

    # ========================================================
    # RANGE CONTROLS
    # ========================================================

    def create_range_controls(self):

        card = self.make_card(
            self.sidebar,
            "Graph range"
        )

        card.pack(
            fill="x",
            pady=4
        )

        self.x_min_entry = self.make_entry(card, "-10")
        self.make_label(card, "X minimum")

        self.x_max_entry = self.make_entry(card, "10")
        self.make_label(card, "X maximum")

        self.y_min_entry = self.make_entry(card, "-10")
        self.make_label(card, "Y minimum")

        self.y_max_entry = self.make_entry(card, "10")
        self.make_label(card, "Y maximum")

        self.make_button(
            card,
            "Apply range",
            self.apply_range
        ).pack(
            fill="x",
            pady=5
        )

        self.make_button(
            card,
            "Reset range",
            self.reset_range
        ).pack(
            fill="x",
            pady=2
        )

    # ========================================================
    # DISPLAY CONTROLS
    # ========================================================

    def create_display_controls(self):

        card = self.make_card(
            self.sidebar,
            "Display settings"
        )

        card.pack(
            fill="x",
            pady=4
        )

        self.show_grid = tk.BooleanVar(value=True)
        self.show_axes = tk.BooleanVar(value=True)
        self.show_legend = tk.BooleanVar(value=True)

        for text, variable in (
            ("Show grid", self.show_grid),
            ("Show axes", self.show_axes),
            ("Show legend", self.show_legend)
        ):

            tk.Checkbutton(
                card,
                text=text,
                variable=variable,
                command=self.plot_graph,
                bg=self.colors["CARD"],
                fg=self.colors["FG"],
                selectcolor=self.colors["DISPLAY"],
                activebackground=self.colors["CARD"],
                activeforeground=self.colors["FG"],
                font=("Segoe UI", 9)
            ).pack(
                anchor="w",
                pady=2
            )

        self.make_button(
            card,
            "Save graph as PNG",
            self.save_graph
        ).pack(
            fill="x",
            pady=5
        )

    # ========================================================
    # GRAPH AREA
    # ========================================================

    def create_graph_area(self):

        self.figure = self.Figure(
            figsize=(7, 5),
            dpi=100,
            facecolor=self.colors["CARD"]
        )

        self.ax = self.figure.add_subplot(111)

        self.canvas = self.FigureCanvasTkAgg(
            self.figure,
            master=self.graph_container
        )

        self.canvas_widget = self.canvas.get_tk_widget()

        self.canvas_widget.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.toolbar_frame = tk.Frame(
            self.graph_container,
            bg=self.colors["CARD"]
        )

        self.toolbar_frame.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        self.toolbar = self.NavigationToolbar2Tk(
            self.canvas,
            self.toolbar_frame,
            pack_toolbar=False
        )

        self.toolbar.update()

        self.toolbar.pack(fill="x")

    # ========================================================
    # SAFE FUNCTION EVALUATION
    # ========================================================

    def safe_evaluate(self, expression, x):

        np = self.np

        allowed_functions = {
            "sin": np.sin,
            "cos": np.cos,
            "tan": np.tan,
            "asin": np.arcsin,
            "acos": np.arccos,
            "atan": np.arctan,
            "sinh": np.sinh,
            "cosh": np.cosh,
            "tanh": np.tanh,
            "sqrt": np.sqrt,
            "abs": np.abs,
            "log": np.log,
            "log10": np.log10,
            "exp": np.exp,
            "floor": np.floor,
            "ceil": np.ceil
        }

        allowed_constants = {
            "pi": np.pi,
            "e": np.e
        }

        operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod
        }

        if not expression.strip():
            raise ValueError("Empty expression.")

        if len(expression) > 200:
            raise ValueError("Function expression is too long.")

        tree = ast.parse(
            expression,
            mode="eval"
        )

        node_count = [0]

        def evaluate(node):

            node_count[0] += 1

            if node_count[0] > 100:
                raise ValueError("Expression is too complex.")

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant):

                if isinstance(node.value, bool):
                    raise ValueError("Boolean values are not allowed.")

                if isinstance(node.value, (int, float)):
                    return node.value

                raise ValueError("Unsupported constant.")

            if isinstance(node, ast.Name):

                if node.id == "x":
                    return x

                if node.id in allowed_constants:
                    return allowed_constants[node.id]

                raise ValueError(
                    f"Unknown variable or constant: {node.id}"
                )

            if isinstance(node, ast.BinOp):

                operation_type = type(node.op)

                if operation_type not in operators:
                    raise ValueError("Unsupported operator.")

                left = evaluate(node.left)
                right = evaluate(node.right)

                if operation_type is ast.Pow:

                    if np.any(np.abs(right) > 100):
                        raise ValueError("Exponent is too large.")

                    if np.any(np.abs(left) > 1) and np.any(right > 100):
                        raise ValueError("Power calculation is too large.")

                with np.errstate(all="ignore"):

                    return operators[operation_type](
                        left,
                        right
                    )

            if isinstance(node, ast.UnaryOp):

                operand = evaluate(node.operand)

                if isinstance(node.op, ast.UAdd):
                    return +operand

                if isinstance(node.op, ast.USub):
                    return -operand

                raise ValueError("Unsupported unary operator.")

            if isinstance(node, ast.Call):

                if not isinstance(node.func, ast.Name):
                    raise ValueError("Unsupported function call.")

                function_name = node.func.id

                if function_name not in allowed_functions:
                    raise ValueError(
                        f"Function not allowed: {function_name}"
                    )

                if node.keywords:
                    raise ValueError(
                        "Keyword arguments are not supported."
                    )

                if len(node.args) != 1:
                    raise ValueError(
                        "Functions must have exactly one argument."
                    )

                arguments = [
                    evaluate(argument)
                    for argument in node.args
                ]

                with np.errstate(all="ignore"):

                    return allowed_functions[function_name](
                        arguments[0]
                    )

            raise ValueError(
                "Expression contains an unsupported operation."
            )

        return evaluate(tree)

    # ========================================================
    # FUNCTION MANAGEMENT
    # ========================================================

    def validate_function(self, expression):

        np = self.np

        test_x = np.array([
            -2.0,
            -1.0,
            0.0,
            1.0,
            2.0
        ])

        result = self.safe_evaluate(
            expression,
            test_x
        )

        result = np.asarray(
            result,
            dtype=float
        )

        if result.ndim == 0:
            result = np.full_like(
                test_x,
                float(result)
            )

        if result.shape != test_x.shape:
            raise ValueError(
                "Function must produce one result per x value."
            )

        if not np.any(np.isfinite(result)):
            raise ValueError(
                "Function does not produce finite values."
            )

    def add_function(self):

        expression = self.function_entry.get().strip()

        if not expression:

            messagebox.showwarning(
                "Graph",
                "Enter a function first.",
                parent=self.frame
            )

            return

        try:
            self.validate_function(expression)

        except Exception as error:

            messagebox.showerror(
                "Invalid function",
                str(error),
                parent=self.frame
            )

            return

        self.function_counter += 1

        function = {
            "id": self.function_counter,
            "expression": expression
        }

        self.functions.append(function)

        self.refresh_function_list()

        self.function_entry.delete(
            0,
            tk.END
        )

        self.plot_graph()

    def remove_function(self):

        selection = self.function_list.curselection()

        if not selection:

            messagebox.showwarning(
                "Graph",
                "Select a function to remove.",
                parent=self.frame
            )

            return

        index = selection[0]

        self.functions.pop(index)

        self.refresh_function_list()
        self.plot_graph()

    def clear_graphs(self):

        if not self.functions:
            return

        confirm = messagebox.askyesno(
            "Clear graphs",
            "Remove all plotted functions?",
            parent=self.frame
        )

        if not confirm:
            return

        self.functions.clear()

        self.refresh_function_list()
        self.plot_graph()

    def refresh_function_list(self):

        self.function_list.delete(
            0,
            tk.END
        )

        for function in self.functions:

            self.function_list.insert(
                tk.END,
                (
                    f"f{function['id']}(x) = "
                    f"{function['expression']}"
                )
            )

        count = len(self.functions)

        self.function_status.configure(
            text=(
                f"{count} function(s) plotted."
                if count
                else "No functions added."
            )
        )

    # ========================================================
    # GRAPH RANGE
    # ========================================================

    def apply_range(self):

        try:

            x_min = float(self.x_min_entry.get())
            x_max = float(self.x_max_entry.get())

            y_min = float(self.y_min_entry.get())
            y_max = float(self.y_max_entry.get())

            values = [
                x_min,
                x_max,
                y_min,
                y_max
            ]

            if not all(math.isfinite(value) for value in values):
                raise ValueError(
                    "Graph limits must be finite."
                )

            if x_min >= x_max:
                raise ValueError(
                    "X minimum must be less than X maximum."
                )

            if y_min >= y_max:
                raise ValueError(
                    "Y minimum must be less than Y maximum."
                )

            if x_max - x_min > 1000000:
                raise ValueError(
                    "X range is too large."
                )

            if y_max - y_min > 1000000:
                raise ValueError(
                    "Y range is too large."
                )

            self.x_min = x_min
            self.x_max = x_max

            self.y_min = y_min
            self.y_max = y_max

            self.plot_graph()

        except ValueError as error:

            messagebox.showerror(
                "Graph range",
                str(error),
                parent=self.frame
            )

    def reset_range(self):

        self.x_min = -10
        self.x_max = 10

        self.y_min = -10
        self.y_max = 10

        for entry, value in (
            (self.x_min_entry, "-10"),
            (self.x_max_entry, "10"),
            (self.y_min_entry, "-10"),
            (self.y_max_entry, "10")
        ):

            entry.delete(0, tk.END)
            entry.insert(0, value)

        self.plot_graph()

    # ========================================================
    # PLOT
    # ========================================================

    def plot_graph(self):

        if self.closed or not hasattr(self, "ax"):
            return

        np = self.np

        self.ax.clear()

        self.figure.patch.set_facecolor(
            self.colors["CARD"]
        )

        self.ax.set_facecolor(
            self.colors["DISPLAY"]
        )

        x = np.linspace(
            self.x_min,
            self.x_max,
            self.plot_points
        )

        plotted_any = False
        failed_functions = []

        for function in self.functions:

            expression = function["expression"]

            try:

                y = self.safe_evaluate(
                    expression,
                    x
                )

                y = np.asarray(
                    y,
                    dtype=float
                )

                if y.ndim == 0:
                    y = np.full_like(
                        x,
                        float(y)
                    )

                if y.shape != x.shape:
                    raise ValueError(
                        "Function returned an invalid shape."
                    )

                y = np.where(
                    np.isfinite(y),
                    y,
                    np.nan
                )

                if not np.any(np.isfinite(y)):
                    raise ValueError(
                        "No finite values in the selected range."
                    )

                self.ax.plot(
                    x,
                    y,
                    linewidth=1.8,
                    label=(
                        f"f{function['id']}(x) = "
                        f"{expression}"
                    )
                )

                plotted_any = True

            except Exception as error:

                failed_functions.append(
                    f"f{function['id']}: {error}"
                )

        self.ax.set_xlim(
            self.x_min,
            self.x_max
        )

        self.ax.set_ylim(
            self.y_min,
            self.y_max
        )

        if self.show_axes.get():

            self.ax.axhline(
                0,
                color=self.colors["MUTED"],
                linewidth=0.8,
                alpha=0.7
            )

            self.ax.axvline(
                0,
                color=self.colors["MUTED"],
                linewidth=0.8,
                alpha=0.7
            )

        self.ax.grid(
            self.show_grid.get(),
            color=self.colors["BORDER"],
            alpha=0.45,
            linestyle="--"
        )

        if self.show_legend.get() and plotted_any:

            legend = self.ax.legend(
                fontsize=8,
                facecolor=self.colors["CARD"],
                edgecolor=self.colors["BORDER"]
            )

            for text in legend.get_texts():
                text.set_color(self.colors["FG"])

        self.ax.set_xlabel(
            "X",
            color=self.colors["FG"]
        )

        self.ax.set_ylabel(
            "Y",
            color=self.colors["FG"]
        )

        self.ax.tick_params(
            colors=self.colors["FG"]
        )

        for spine in self.ax.spines.values():
            spine.set_color(self.colors["BORDER"])

        self.ax.set_title(
            "Function Plot",
            color=self.colors["FG"]
        )

        if not plotted_any:

            self.ax.text(
                0.5,
                0.5,
                "No graphs plotted\nAdd a function to begin",
                transform=self.ax.transAxes,
                ha="center",
                va="center",
                color=self.colors["MUTED"],
                fontsize=12
            )

        if failed_functions:
            self.function_status.configure(
                text=(
                    f"{len(failed_functions)} function(s) "
                    "could not be plotted."
                )
            )

        self.figure.tight_layout()

        self.canvas.draw_idle()

    # ========================================================
    # SAVE GRAPH
    # ========================================================

    def save_graph(self):

        if not self.functions:

            messagebox.showwarning(
                "Save graph",
                "There are no graphs to save.",
                parent=self.frame
            )

            return

        path = filedialog.asksaveasfilename(
            parent=self.frame,
            title="Save graph",
            defaultextension=".png",
            filetypes=[
                ("PNG image", "*.png"),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        try:

            self.figure.savefig(
                path,
                dpi=200,
                facecolor=self.figure.get_facecolor(),
                bbox_inches="tight"
            )

            messagebox.showinfo(
                "Graph saved",
                f"Graph saved successfully:\n{path}",
                parent=self.frame
            )

        except Exception as error:

            messagebox.showerror(
                "Save error",
                str(error),
                parent=self.frame
            )

    # ========================================================
    # THEME SUPPORT
    # ========================================================

    def on_theme_change(self, colors):

        self.colors = colors

        self.frame.configure(
            bg=colors["WORKSPACE"]
        )

        palette = {
            "#17191F": colors["BG"],
            "#20232B": colors["HEADER"],
            "#1B1E25": colors["WORKSPACE"],
            "#252932": colors["CARD"],
            "#111318": colors["DISPLAY"],
            "#F1F3F5": colors["FG"],
            "#A0A6B1": colors["MUTED"],
            "#6C8CFF": colors["ACCENT"],
            "#303541": colors["BUTTON"],
            "#414957": colors["HOVER"],
            "#353B48": colors["BORDER"],
            "#435BB5": colors["SELECTED"],

            "#F2F4F8": colors["BG"],
            "#FFFFFF": colors["HEADER"],
            "#F7F8FA": colors["WORKSPACE"],
            "#E9EDF3": colors["DISPLAY"],
            "#20242C": colors["FG"],
            "#687080": colors["MUTED"],
            "#4267D5": colors["ACCENT"],
            "#E5E9F0": colors["BUTTON"],
            "#D5DCE8": colors["HOVER"],
            "#D5DAE3": colors["BORDER"],
            "#DCE5FF": colors["SELECTED"]
        }

        def update(widget):

            try:

                kind = widget.winfo_class()

                if kind in ("Frame", "Labelframe"):

                    old_bg = widget.cget("bg")

                    widget.configure(
                        bg=palette.get(
                            old_bg,
                            colors["WORKSPACE"]
                        )
                    )

                elif kind == "Label":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    widget.configure(
                        bg=palette.get(
                            old_bg,
                            colors["CARD"]
                        ),
                        fg=palette.get(
                            old_fg,
                            colors["FG"]
                        )
                    )

                elif kind == "Button":

                    widget.configure(
                        bg=colors["BUTTON"],
                        fg=colors["FG"],
                        activebackground=colors["HOVER"],
                        activeforeground=colors["FG"]
                    )

                elif kind == "Entry":

                    widget.configure(
                        bg=colors["DISPLAY"],
                        fg=colors["FG"],
                        insertbackground=colors["FG"]
                    )

                elif kind == "Listbox":

                    widget.configure(
                        bg=colors["DISPLAY"],
                        fg=colors["FG"],
                        selectbackground=colors["SELECTED"],
                        selectforeground="#FFFFFF"
                    )

                elif kind == "Checkbutton":

                    widget.configure(
                        bg=colors["CARD"],
                        fg=colors["FG"],
                        selectcolor=colors["DISPLAY"],
                        activebackground=colors["CARD"],
                        activeforeground=colors["FG"]
                    )

            except tk.TclError:
                pass

            for child in widget.winfo_children():
                update(child)

        update(self.frame)

        self.heading.configure(
            bg=colors["WORKSPACE"],
            fg=colors["FG"]
        )

        self.figure.patch.set_facecolor(
            colors["CARD"]
        )

        self.graph_container.configure(
            bg=colors["CARD"]
        )

        self.toolbar_frame.configure(
            bg=colors["CARD"]
        )

        self.plot_graph()

    # ========================================================
    # CLEANUP
    # ========================================================

    def close(self):

        if self.closed:
            return

        self.closed = True

        try:
            self.toolbar.destroy()
        except (tk.TclError, AttributeError):
            pass

        try:
            self.figure.clear()
        except Exception:
            pass

