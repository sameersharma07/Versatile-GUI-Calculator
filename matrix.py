
import tkinter as tk
from tkinter import ttk, messagebox
import math


class MatrixCalculator:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.rows_a = 2
        self.cols_a = 2
        self.rows_b = 2
        self.cols_b = 2

        self.entries_a = []
        self.entries_b = []

        self.operation = tk.StringVar(value="A + B")
        self.scalar = tk.StringVar(value="2")

        self.dimension_vars = {}

        self.create_ui()

    # =========================================================
    # THEME HELPERS
    # =========================================================

    def color(self, key):
        return self.colors.get(key, "#ffffff")

    def make_label(
        self,
        parent,
        text,
        size=9,
        bold=False,
        color_key="FG",
        bg_key="CARD"
    ):
        return tk.Label(
            parent,
            text=text,
            font=(
                "Segoe UI",
                size,
                "bold" if bold else "normal"
            ),
            bg=self.color(bg_key),
            fg=self.color(color_key)
        )

    def make_card(self, parent, title):
        card = tk.Frame(
            parent,
            bg=self.color("CARD"),
            highlightthickness=1,
            highlightbackground=self.color("BORDER")
        )

        self.make_label(
            card,
            title,
            11,
            True
        ).pack(
            anchor="w",
            padx=14,
            pady=(12, 8)
        )

        return card

    def make_button(
        self,
        parent,
        text,
        command,
        accent=False
    ):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9, "bold"),
            bg=(
                self.color("ACCENT")
                if accent
                else self.color("BUTTON")
            ),
            fg=(
                "#ffffff"
                if accent
                else self.color("FG")
            ),
            activebackground=self.color("HOVER"),
            activeforeground=self.color("FG"),
            relief="flat",
            bd=0,
            padx=12,
            pady=7,
            cursor="hand2"
        )

    def make_entry(self, parent, default="0"):
        entry = tk.Entry(
            parent,
            width=7,
            justify="center",
            font=("Consolas", 10),
            bg=self.color("DISPLAY"),
            fg=self.color("FG"),
            insertbackground=self.color("FG"),
            selectbackground=self.color("ACCENT"),
            selectforeground="#ffffff",
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.color("BORDER"),
            highlightcolor=self.color("ACCENT")
        )

        entry.insert(0, str(default))
        return entry

    # =========================================================
    # MAIN UI
    # =========================================================

    def create_ui(self):

        for widget in self.frame.winfo_children():
            widget.destroy()

        # Header
        header = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )
        header.pack(
            fill="x",
            padx=20,
            pady=(16, 12)
        )

        self.make_label(
            header,
            "Matrix Calculator",
            18,
            True,
            bg_key="WORKSPACE"
        ).pack(anchor="w")

        self.make_label(
            header,
            "Perform matrix arithmetic, transformations and linear algebra operations.",
            9,
            color_key="MUTED",
            bg_key="WORKSPACE"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        # Matrix input area
        self.matrix_area = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )
        self.matrix_area.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        self.matrix_area.grid_columnconfigure(0, weight=1)
        self.matrix_area.grid_columnconfigure(1, weight=1)

        self.card_a = self.make_card(
            self.matrix_area,
            "Matrix A"
        )
        self.card_a.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        self.card_b = self.make_card(
            self.matrix_area,
            "Matrix B"
        )
        self.card_b.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 0)
        )

        self.controls_a = tk.Frame(
            self.card_a,
            bg=self.color("CARD")
        )
        self.controls_a.pack(
            fill="x",
            padx=12,
            pady=4
        )

        self.controls_b = tk.Frame(
            self.card_b,
            bg=self.color("CARD")
        )
        self.controls_b.pack(
            fill="x",
            padx=12,
            pady=4
        )

        self.create_dimension_controls(
            self.controls_a,
            "A"
        )

        self.create_dimension_controls(
            self.controls_b,
            "B"
        )

        self.grid_a = tk.Frame(
            self.card_a,
            bg=self.color("CARD")
        )
        self.grid_a.pack(
            anchor="center",
            padx=10,
            pady=12
        )

        self.grid_b = tk.Frame(
            self.card_b,
            bg=self.color("CARD")
        )
        self.grid_b.pack(
            anchor="center",
            padx=10,
            pady=12
        )

        self.generate_matrices()

        # Operation card
        self.operation_card = self.make_card(
            self.frame,
            "Matrix Operations"
        )
        self.operation_card.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        operation_row = tk.Frame(
            self.operation_card,
            bg=self.color("CARD")
        )
        operation_row.pack(
            fill="x",
            padx=12,
            pady=(0, 12)
        )

        self.operation_box = ttk.Combobox(
            operation_row,
            textvariable=self.operation,
            values=[
                "A + B",
                "A - B",
                "A × B",
                "Transpose A",
                "Transpose B",
                "Determinant A",
                "Determinant B",
                "Inverse A",
                "Inverse B",
                "Identity A",
                "Identity B",
                "Scalar × A",
                "Scalar × B"
            ],
            state="readonly",
            width=19,
            font=("Segoe UI", 10)
        )
        self.operation_box.pack(
            side="left",
            padx=(0, 10),
            ipady=4
        )

        self.scalar_entry = tk.Entry(
            operation_row,
            textvariable=self.scalar,
            width=9,
            font=("Consolas", 10),
            bg=self.color("DISPLAY"),
            fg=self.color("FG"),
            insertbackground=self.color("FG"),
            relief="flat",
            bd=0
        )
        self.scalar_entry.pack(
            side="left",
            ipady=7,
            padx=(0, 5)
        )

        self.make_label(
            operation_row,
            "Scalar",
            color_key="MUTED"
        ).pack(
            side="left",
            padx=(0, 10)
        )

        self.make_button(
            operation_row,
            "Calculate",
            self.calculate,
            accent=True
        ).pack(
            side="right"
        )

        self.operation_box.bind(
            "<<ComboboxSelected>>",
            self.update_scalar_state
        )

        self.update_scalar_state()

        # Result area
        self.result_card = self.make_card(
            self.frame,
            "Calculation Result"
        )
        self.result_card.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 16)
        )

        result_container = tk.Frame(
            self.result_card,
            bg=self.color("CARD")
        )
        result_container.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self.result_canvas = tk.Canvas(
            result_container,
            bg=self.color("DISPLAY"),
            highlightthickness=0
        )
        self.result_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            result_container,
            orient="vertical",
            command=self.result_canvas.yview
        )
        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.result_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.result_inner = tk.Frame(
            self.result_canvas,
            bg=self.color("DISPLAY")
        )

        self.result_window = self.result_canvas.create_window(
            (8, 8),
            window=self.result_inner,
            anchor="nw"
        )

        self.result_text = tk.Label(
            self.result_inner,
            text="Select an operation and press Calculate.",
            font=("Consolas", 10),
            bg=self.color("DISPLAY"),
            fg=self.color("ACCENT"),
            justify="left",
            anchor="nw"
        )
        self.result_text.pack(
            anchor="nw",
            padx=8,
            pady=8
        )

        self.result_inner.bind(
            "<Configure>",
            self.update_result_scroll
        )

        self.result_canvas.bind(
            "<Configure>",
            self.resize_result_window
        )

        self.result_canvas.bind(
            "<MouseWheel>",
            self.scroll_result
        )

    # =========================================================
    # MATRIX DIMENSIONS
    # =========================================================

    def create_dimension_controls(self, parent, matrix):

        rows_var = tk.IntVar(value=2)
        cols_var = tk.IntVar(value=2)

        self.dimension_vars[matrix] = (
            rows_var,
            cols_var
        )

        self.make_label(
            parent,
            "Rows"
        ).pack(
            side="left",
            padx=(0, 4)
        )

        rows_box = ttk.Combobox(
            parent,
            textvariable=rows_var,
            values=list(range(1, 9)),
            state="readonly",
            width=3
        )
        rows_box.pack(
            side="left",
            padx=3
        )

        self.make_label(
            parent,
            "Columns"
        ).pack(
            side="left",
            padx=(8, 4)
        )

        cols_box = ttk.Combobox(
            parent,
            textvariable=cols_var,
            values=list(range(1, 9)),
            state="readonly",
            width=3
        )
        cols_box.pack(
            side="left",
            padx=3
        )

        def update_dimensions(event=None):

            if matrix == "A":
                self.rows_a = rows_var.get()
                self.cols_a = cols_var.get()
            else:
                self.rows_b = rows_var.get()
                self.cols_b = cols_var.get()

            self.generate_matrices()

        rows_box.bind(
            "<<ComboboxSelected>>",
            update_dimensions
        )

        cols_box.bind(
            "<<ComboboxSelected>>",
            update_dimensions
        )

    # =========================================================
    # MATRIX INPUT GENERATION
    # =========================================================

    def get_current_values(self, entries):

        values = []

        for row in entries:
            current_row = []

            for entry in row:
                try:
                    current_row.append(entry.get())
                except tk.TclError:
                    current_row.append("0")

            values.append(current_row)

        return values

    def generate_matrices(self):

        old_a = self.get_current_values(self.entries_a)
        old_b = self.get_current_values(self.entries_b)

        self.entries_a = []
        self.entries_b = []

        for widget in self.grid_a.winfo_children():
            widget.destroy()

        for widget in self.grid_b.winfo_children():
            widget.destroy()

        self.build_matrix_grid(
            self.grid_a,
            self.rows_a,
            self.cols_a,
            self.entries_a,
            old_a
        )

        self.build_matrix_grid(
            self.grid_b,
            self.rows_b,
            self.cols_b,
            self.entries_b,
            old_b
        )

    def build_matrix_grid(
        self,
        parent,
        rows,
        cols,
        entries,
        old_values
    ):

        for row in range(rows):

            entry_row = []

            for col in range(cols):

                default = "0"

                if (
                    row < len(old_values)
                    and col < len(old_values[row])
                ):
                    default = old_values[row][col]

                entry = self.make_entry(
                    parent,
                    default
                )

                entry.grid(
                    row=row,
                    column=col,
                    padx=3,
                    pady=3,
                    ipadx=2,
                    ipady=5
                )

                entry_row.append(entry)

            entries.append(entry_row)

    # =========================================================
    # VALIDATION
    # =========================================================

    @staticmethod
    def validate_number(value, description="Value"):

        try:
            number = float(value)
        except (ValueError, TypeError):
            raise ValueError(
                f"{description} must be a valid number."
            )

        if not math.isfinite(number):
            raise ValueError(
                f"{description} must be finite."
            )

        return number

    def read_matrix(self, entries, name="Matrix"):

        matrix = []

        for row_index, row in enumerate(entries, start=1):

            values = []

            for col_index, entry in enumerate(row, start=1):

                value = self.validate_number(
                    entry.get().strip(),
                    f"{name}, row {row_index}, column {col_index}"
                )

                values.append(value)

            matrix.append(values)

        return matrix

    @staticmethod
    def validate_square(matrix, operation):

        if (
            not matrix
            or len(matrix) != len(matrix[0])
        ):
            raise ValueError(
                f"{operation} requires a square matrix."
            )

    # =========================================================
    # MATRIX OPERATIONS
    # =========================================================

    @staticmethod
    def add(a, b):

        if (
            len(a) != len(b)
            or len(a[0]) != len(b[0])
        ):
            raise ValueError(
                "Matrices must have equal dimensions."
            )

        return [
            [
                a[i][j] + b[i][j]
                for j in range(len(a[0]))
            ]
            for i in range(len(a))
        ]

    @staticmethod
    def subtract(a, b):

        if (
            len(a) != len(b)
            or len(a[0]) != len(b[0])
        ):
            raise ValueError(
                "Matrices must have equal dimensions."
            )

        return [
            [
                a[i][j] - b[i][j]
                for j in range(len(a[0]))
            ]
            for i in range(len(a))
        ]

    @staticmethod
    def multiply(a, b):

        if len(a[0]) != len(b):
            raise ValueError(
                "Columns of A must equal rows of B."
            )

        result = []

        for i in range(len(a)):

            row = []

            for j in range(len(b[0])):

                value = sum(
                    a[i][k] * b[k][j]
                    for k in range(len(b))
                )

                row.append(value)

            result.append(row)

        return result

    @staticmethod
    def transpose(matrix):

        return [
            list(row)
            for row in zip(*matrix)
        ]

    @staticmethod
    def determinant(matrix):

        MatrixCalculator.validate_square(
            matrix,
            "Determinant"
        )

        a = [row[:] for row in matrix]
        n = len(a)

        scale = max(
            abs(value)
            for row in a
            for value in row
        )

        if scale == 0:
            return 0.0

        tolerance = 1e-12 * scale
        determinant = 1.0

        for i in range(n):

            pivot = max(
                range(i, n),
                key=lambda row: abs(a[row][i])
            )

            if abs(a[pivot][i]) <= tolerance:
                return 0.0

            if pivot != i:
                a[i], a[pivot] = a[pivot], a[i]
                determinant *= -1

            pivot_value = a[i][i]
            determinant *= pivot_value

            for j in range(i + 1, n):

                factor = a[j][i] / pivot_value

                for k in range(i + 1, n):
                    a[j][k] -= factor * a[i][k]

        if not math.isfinite(determinant):
            raise OverflowError(
                "Determinant is too large to represent."
            )

        return determinant

    @staticmethod
    def inverse(matrix):

        MatrixCalculator.validate_square(
            matrix,
            "Inverse"
        )

        n = len(matrix)

        a = [
            matrix[i][:] + [
                1.0 if i == j else 0.0
                for j in range(n)
            ]
            for i in range(n)
        ]

        scale = max(
            abs(value)
            for row in matrix
            for value in row
        )

        if scale == 0:
            raise ValueError(
                "Matrix is singular and cannot be inverted."
            )

        tolerance = 1e-12 * scale

        for i in range(n):

            pivot = max(
                range(i, n),
                key=lambda row: abs(a[row][i])
            )

            if abs(a[pivot][i]) <= tolerance:
                raise ValueError(
                    "Matrix is singular or numerically unstable."
                )

            if pivot != i:
                a[i], a[pivot] = a[pivot], a[i]

            pivot_value = a[i][i]

            a[i] = [
                value / pivot_value
                for value in a[i]
            ]

            for j in range(n):

                if j == i:
                    continue

                factor = a[j][i]

                a[j] = [
                    a[j][k] - factor * a[i][k]
                    for k in range(2 * n)
                ]

        result = [
            row[n:]
            for row in a
        ]

        if any(
            not math.isfinite(value)
            for row in result
            for value in row
        ):
            raise OverflowError(
                "Inverse contains values too large to represent."
            )

        return result

    @staticmethod
    def identity(rows, cols):

        if rows != cols:
            raise ValueError(
                "Identity matrix must be square."
            )

        return [
            [
                1.0 if i == j else 0.0
                for j in range(cols)
            ]
            for i in range(rows)
        ]

    @staticmethod
    def scalar_multiply(matrix, scalar):

        result = [
            [
                value * scalar
                for value in row
            ]
            for row in matrix
        ]

        if any(
            not math.isfinite(value)
            for row in result
            for value in row
        ):
            raise OverflowError(
                "Scalar multiplication produced an invalid result."
            )

        return result

    # =========================================================
    # CALCULATION
    # =========================================================

    def update_scalar_state(self, event=None):

        if self.operation.get().startswith("Scalar"):
            self.scalar_entry.configure(state="normal")
        else:
            self.scalar_entry.configure(state="disabled")

    def calculate(self):

        try:

            operation = self.operation.get()

            needs_a = operation in (
                "A + B",
                "A - B",
                "A × B",
                "Transpose A",
                "Determinant A",
                "Inverse A",
                "Scalar × A"
            )

            needs_b = operation in (
                "A + B",
                "A - B",
                "A × B",
                "Transpose B",
                "Determinant B",
                "Inverse B",
                "Scalar × B"
            )

            a = (
                self.read_matrix(self.entries_a, "Matrix A")
                if needs_a else None
            )

            b = (
                self.read_matrix(self.entries_b, "Matrix B")
                if needs_b else None
            )

            if operation == "A + B":
                result = self.add(a, b)

            elif operation == "A - B":
                result = self.subtract(a, b)

            elif operation == "A × B":
                result = self.multiply(a, b)

            elif operation == "Transpose A":
                result = self.transpose(a)

            elif operation == "Transpose B":
                result = self.transpose(b)

            elif operation == "Determinant A":
                result = self.determinant(a)

            elif operation == "Determinant B":
                result = self.determinant(b)

            elif operation == "Inverse A":
                result = self.inverse(a)

            elif operation == "Inverse B":
                result = self.inverse(b)

            elif operation == "Identity A":
                result = self.identity(
                    self.rows_a,
                    self.cols_a
                )

            elif operation == "Identity B":
                result = self.identity(
                    self.rows_b,
                    self.cols_b
                )

            elif operation == "Scalar × A":

                scalar = self.validate_number(
                    self.scalar.get().strip(),
                    "Scalar"
                )

                result = self.scalar_multiply(a, scalar)

            elif operation == "Scalar × B":

                scalar = self.validate_number(
                    self.scalar.get().strip(),
                    "Scalar"
                )

                result = self.scalar_multiply(b, scalar)

            else:
                raise ValueError(
                    "Select a valid matrix operation."
                )

            self.display_result(operation, result)

        except (
            ValueError,
            OverflowError,
            ZeroDivisionError
        ) as error:

            messagebox.showerror(
                "Matrix Calculation",
                str(error),
                parent=self.frame
            )

    # =========================================================
    # RESULT DISPLAY
    # =========================================================

    @staticmethod
    def format_number(value):

        if not math.isfinite(value):
            return str(value)

        if abs(value) < 1e-12:
            value = 0.0

        return f"{value:.6g}"

    def display_result(self, operation, result):

        if isinstance(result, list):

            lines = []

            for row in result:

                formatted = [
                    self.format_number(value)
                    for value in row
                ]

                lines.append(
                    "[ " + "    ".join(formatted) + " ]"
                )

            output = "\n".join(lines)

        else:
            output = self.format_number(result)

        self.result_text.configure(
            text=f"{operation}\n\n{output}"
        )

        self.result_canvas.yview_moveto(0)

    def update_result_scroll(self, event=None):

        self.result_canvas.configure(
            scrollregion=self.result_canvas.bbox("all")
        )

    def resize_result_window(self, event):

        self.result_canvas.itemconfigure(
            self.result_window,
            width=max(1, event.width - 16)
        )

    def scroll_result(self, event):

        if event.delta:
            self.result_canvas.yview_scroll(
                int(-event.delta / 120),
                "units"
            )

    # =========================================================
    # THEME SUPPORT
    # =========================================================

    def on_theme_change(self, colors):

        self.colors = colors

        # Preserve matrix inputs and results.
        state = {
            "a": self.get_current_values(self.entries_a),
            "b": self.get_current_values(self.entries_b),
            "operation": self.operation.get(),
            "scalar": self.scalar.get(),
            "result": self.result_text.cget("text")
        }

        self.create_ui()

        self.operation.set(state["operation"])
        self.scalar.set(state["scalar"])

        # Restore A and B values.
        for entries, values in (
            (self.entries_a, state["a"]),
            (self.entries_b, state["b"])
        ):
            for i, row in enumerate(entries):
                for j, entry in enumerate(row):
                    if (
                        i < len(values)
                        and j < len(values[i])
                    ):
                        entry.delete(0, tk.END)
                        entry.insert(0, values[i][j])

        self.result_text.configure(
            text=state["result"]
        )

        self.update_scalar_state()

    def close(self):
        pass
