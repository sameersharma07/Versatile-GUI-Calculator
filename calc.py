
import tkinter as tk
from tkinter import messagebox
import math
import ast
import operator


class BasicCalculator:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.expression = ""
        self.result = ""
        self.memory = 0.0
        self.shifted = False
        self.angle_mode = "DEG"
        self.just_calculated = False
        self.history = []

        self.create_ui()

        self.frame.bind_all(
            "<Key>",
            self.keyboard_input,
            add="+"
        )

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def create_ui(self):
        self.content = tk.Frame(
            self.frame,
            bg=self.colors["WORKSPACE"]
        )
        self.content.pack(
            expand=True,
            fill="both",
            padx=15,
            pady=12
        )

        self.create_display()
        self.create_control_row()
        self.create_scientific_keypad()
        self.create_main_keypad()

    def create_display(self):
        display_frame = tk.Frame(
            self.content,
            bg=self.colors["DISPLAY"],
            padx=12,
            pady=10
        )
        display_frame.pack(fill="x", pady=(0, 10))

        self.expression_display = tk.Label(
            display_frame,
            text="",
            font=("Segoe UI", 17),
            bg=self.colors["DISPLAY"],
            fg=self.colors["MUTED"],
            anchor="e"
        )
        self.expression_display.pack(
            fill="x",
            pady=(0, 8)
        )

        self.result_display = tk.Label(
            display_frame,
            text="",
            font=("Segoe UI", 27, "bold"),
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            anchor="e"
        )
        self.result_display.pack(fill="x")

        self.update_display()

    def make_button(
        self,
        parent,
        text,
        command,
        color,
        row,
        column,
        columns=1
    ):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 11, "bold"),
            bg=color,
            fg=self.colors["FG"],
            activebackground=self.colors["HOVER"],
            activeforeground=self.colors["FG"],
            relief="flat",
            bd=0,
            cursor="hand2"
        )

        button.grid(
            row=row,
            column=column,
            columnspan=columns,
            sticky="nsew",
            padx=3,
            pady=3,
            ipady=9
        )

        return button

    def create_control_row(self):
        frame = tk.Frame(
            self.content,
            bg=self.colors["WORKSPACE"]
        )
        frame.pack(fill="x", pady=3)

        for column in range(6):
            frame.grid_columnconfigure(
                column,
                weight=1,
                uniform="control"
            )

        controls = [
            ("SHIFT", self.toggle_shift),
            ("MC", self.memory_clear),
            ("MR", self.memory_recall),
            ("M+", self.memory_add),
            ("M−", self.memory_subtract)
        ]

        self.control_buttons = []

        for column, (label, command) in enumerate(controls):
            button = self.make_button(
                frame,
                label,
                command,
                self.colors["ACCENT"]
                if label == "SHIFT"
                else self.colors["BUTTON"],
                0,
                column
            )
            self.control_buttons.append(button)

        self.mode_button = self.make_button(
            frame,
            "DEG",
            self.toggle_angle_mode,
            self.colors["ACCENT"],
            0,
            5
        )

    def create_scientific_keypad(self):
        frame = tk.Frame(
            self.content,
            bg=self.colors["WORKSPACE"]
        )
        frame.pack(fill="x", pady=3)

        self.scientific_buttons = []

        for column in range(6):
            frame.grid_columnconfigure(
                column,
                weight=1,
                uniform="scientific"
            )

        keys = [
            [
                ("sin", "asin"),
                ("cos", "acos"),
                ("tan", "atan"),
                ("√", "∛"),
                ("x²", "x³"),
                ("xʸ", "√x")
            ],
            [
                ("log", "10ˣ"),
                ("ln", "eˣ"),
                ("log₂", "2ˣ"),
                ("abs", "sinh"),
                ("1/x", "cosh"),
                ("n!", "tanh")
            ],
            [
                ("π", "e"),
                ("cbrt", "fourthroot"),
                ("%", "mod"),
                ("EXP", "EXP"),
                ("HIST", "HIST"),
                ("", "")
            ]
        ]

        for row, row_keys in enumerate(keys):
            for column, (normal, shifted) in enumerate(row_keys):

                if not normal:
                    continue

                button = self.make_button(
                    frame,
                    normal,
                    lambda n=normal: self.scientific_press(n),
                    self.colors["BUTTON"],
                    row,
                    column
                )

                self.scientific_buttons.append(
                    (button, normal, shifted)
                )

    def create_main_keypad(self):
        frame = tk.Frame(
            self.content,
            bg=self.colors["WORKSPACE"]
        )
        frame.pack(fill="both", expand=True, pady=3)

        for column in range(4):
            frame.grid_columnconfigure(
                column,
                weight=1,
                uniform="main"
            )

        for row in range(5):
            frame.grid_rowconfigure(
                row,
                weight=1,
                uniform="main"
            )

        keys = [
            ["AC", "DEL", "(", ")"],
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "−"],
            ["0", ".", "=", "+"]
        ]

        self.main_buttons = []

        for row, row_keys in enumerate(keys):
            for column, key in enumerate(row_keys):

                if key == "=":
                    color = self.colors["ACCENT"]
                    command = self.calculate

                elif key in ("AC", "DEL"):
                    color = "#B94B55"
                    command = (
                        self.clear
                        if key == "AC"
                        else self.delete
                    )

                elif key in ("+", "−", "×", "÷"):
                    color = self.colors["HOVER"]
                    command = lambda k=key: self.press(k)

                else:
                    color = self.colors["BUTTON"]
                    command = lambda k=key: self.press(k)

                button = self.make_button(
                    frame,
                    key,
                    command,
                    color,
                    row,
                    column
                )

                self.main_buttons.append(button)

    # --------------------------------------------------
    # DISPLAY
    # --------------------------------------------------

    def update_display(self):
        formatted = self.expression
        formatted = formatted.replace("*", "×")
        formatted = formatted.replace("/", "÷")
        formatted = formatted.replace("pi", "π")

        self.expression_display.configure(text=formatted)
        self.result_display.configure(text=self.result)

    # --------------------------------------------------
    # INPUT
    # --------------------------------------------------

    def press(self, value):

        if self.just_calculated:

            if value in ("+", "−", "×", "÷", "%"):
                self.expression = self.result
            else:
                self.expression = ""

        self.just_calculated = False

        replacements = {
            "×": "*",
            "÷": "/",
            "−": "-"
        }

        self.expression += replacements.get(value, value)
        self.result = ""

        self.update_display()

    def clear(self):
        self.expression = ""
        self.result = ""
        self.just_calculated = False

        self.update_display()

    def delete(self):

        if self.just_calculated:
            self.expression = self.result
            self.just_calculated = False

        self.expression = self.expression[:-1]
        self.result = ""

        self.update_display()

    def keyboard_input(self, event):

        if self.app.current_module != "Calculator":
            return

        key = event.keysym
        char = event.char

        if key in ("Return", "KP_Enter"):
            self.calculate()
            return "break"

        if key == "BackSpace":
            self.delete()
            return "break"

        if key == "Escape":
            self.clear()
            return "break"

        if char and char in "0123456789":
            self.press(char)
            return "break"

        mapping = {
            "+": "+",
            "-": "−",
            "*": "×",
            "/": "÷",
            ".": ".",
            "(": "(",
            ")": ")",
            "%": "%"
        }

        if char in mapping:
            self.press(mapping[char])
            return "break"

    # --------------------------------------------------
    # SHIFT
    # --------------------------------------------------

    def toggle_shift(self):
        self.shifted = not self.shifted

        for button, normal, shifted in self.scientific_buttons:
            button.configure(
                text=shifted if self.shifted else normal
            )

        self.update_control_colours()

    # --------------------------------------------------
    # ANGLE MODE
    # --------------------------------------------------

    def toggle_angle_mode(self):
        self.angle_mode = (
            "RAD" if self.angle_mode == "DEG" else "DEG"
        )

        self.mode_button.configure(
            text=self.angle_mode
        )

    def angle_input(self, value):
        if self.angle_mode == "DEG":
            return math.radians(value)

        return value

    def angle_output(self, value):
        if self.angle_mode == "DEG":
            return math.degrees(value)

        return value

    # --------------------------------------------------
    # SCIENTIFIC FUNCTIONS
    # --------------------------------------------------

    def scientific_press(self, key):

        if self.shifted:
            key = {
                "sin": "asin",
                "cos": "acos",
                "tan": "atan",
                "√": "∛",
                "x²": "x³",
                "xʸ": "√x",
                "log": "10ˣ",
                "ln": "eˣ",
                "log₂": "2ˣ",
                "abs": "sinh",
                "1/x": "cosh",
                "n!": "tanh",
                "π": "e",
                "cbrt": "fourthroot",
                "%": "mod"
            }.get(key, key)

        if key in ("π", "e"):
            self.press("pi" if key == "π" else "e")

        elif key in ("x²", "x³", "xʸ"):

            if self.just_calculated:
                self.expression = self.result

            if not self.expression:
                return

            power = {
                "x²": "2",
                "x³": "3",
                "xʸ": ""
            }[key]

            self.expression += "**" + power
            self.just_calculated = False
            self.result = ""

            self.update_display()

        elif key in ("√", "∛", "fourthroot", "√x"):

            function = {
                "√": "sqrt",
                "∛": "cbrt",
                "fourthroot": "fourthroot",
                "√x": "sqrt"
            }[key]

            self.wrap_expression(function)

        elif key in (
            "sin", "cos", "tan",
            "asin", "acos", "atan",
            "log", "ln", "log₂",
            "10ˣ", "eˣ", "2ˣ",
            "abs", "sinh", "cosh", "tanh",
            "1/x", "n!"
        ):

            functions = {
                "log₂": "log2",
                "10ˣ": "pow10",
                "eˣ": "exp",
                "2ˣ": "pow2",
                "1/x": "reciprocal",
                "n!": "factorial"
            }

            self.wrap_expression(
                functions.get(key, key)
            )

        elif key == "%":

            if self.just_calculated:
                self.expression = self.result

            self.expression += "/100"
            self.just_calculated = False
            self.result = ""

            self.update_display()

        elif key == "mod":

            if self.just_calculated:
                self.expression = self.result

            self.expression += "%"
            self.just_calculated = False
            self.result = ""

            self.update_display()

        elif key == "EXP":

            if self.just_calculated:
                self.expression = self.result

            self.expression += "*10**"
            self.just_calculated = False
            self.result = ""

            self.update_display()

        elif key == "HIST":
            self.show_history()

    def wrap_expression(self, function):

        if self.just_calculated:
            self.expression = self.result

        if not self.expression:
            return

        self.expression = f"{function}({self.expression})"

        self.just_calculated = False
        self.result = ""

        self.update_display()

    # --------------------------------------------------
    # MEMORY
    # --------------------------------------------------

    def get_current_value(self):

        if self.just_calculated and self.result:
            return float(self.result)

        if self.expression:
            return float(self.safe_eval(self.expression))

        return 0.0

    def memory_clear(self):
        self.memory = 0.0

    def memory_recall(self):
        self.press(str(self.memory))

    def memory_add(self):

        try:
            self.memory += self.get_current_value()

        except Exception:
            messagebox.showwarning(
                "Memory",
                "There is no valid value to add."
            )

    def memory_subtract(self):

        try:
            self.memory -= self.get_current_value()

        except Exception:
            messagebox.showwarning(
                "Memory",
                "There is no valid value to subtract."
            )

    # --------------------------------------------------
    # SAFE EVALUATION
    # --------------------------------------------------

    def safe_eval(self, expression):

        if not expression.strip():
            raise ValueError("Empty expression.")

        if len(expression) > 500:
            raise ValueError("Expression is too long.")

        functions = {
            "sqrt": math.sqrt,

            "cbrt": lambda x: (
                math.copysign(abs(x) ** (1 / 3), x)
            ),

            "fourthroot": lambda x: abs(x) ** 0.25,

            "sin": lambda x: math.sin(
                self.angle_input(x)
            ),

            "cos": lambda x: math.cos(
                self.angle_input(x)
            ),

            "tan": lambda x: math.tan(
                self.angle_input(x)
            ),

            "asin": lambda x: self.angle_output(
                math.asin(x)
            ),

            "acos": lambda x: self.angle_output(
                math.acos(x)
            ),

            "atan": lambda x: self.angle_output(
                math.atan(x)
            ),

            "log": math.log10,
            "ln": math.log,
            "log2": math.log2,

            "pow10": lambda x: 10 ** x,
            "exp": math.exp,
            "pow2": lambda x: 2 ** x,

            "abs": abs,
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,

            "reciprocal": lambda x: 1 / x,
            "factorial": self.checked_factorial,

            "pi": math.pi,
            "e": math.e
        }

        operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos
        }

        node_count = [0]

        def evaluate(node):

            node_count[0] += 1

            if node_count[0] > 200:
                raise ValueError("Expression is too complex.")

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant):

                if (
                    isinstance(node.value, (int, float))
                    and not isinstance(node.value, bool)
                ):
                    return node.value

                raise ValueError("Invalid constant.")

            if isinstance(node, ast.BinOp):

                op_type = type(node.op)

                if op_type not in operators:
                    raise ValueError("Invalid operator.")

                left = evaluate(node.left)
                right = evaluate(node.right)

                if op_type is ast.Pow:

                    if abs(right) > 1000:
                        raise ValueError("Exponent too large.")

                    if abs(left) > 1 and right > 500:
                        raise ValueError("Result would be too large.")

                return operators[op_type](left, right)

            if isinstance(node, ast.UnaryOp):

                op_type = type(node.op)

                if op_type not in operators:
                    raise ValueError("Invalid unary operator.")

                return operators[op_type](
                    evaluate(node.operand)
                )

            if isinstance(node, ast.Call):

                if not isinstance(node.func, ast.Name):
                    raise ValueError("Invalid function.")

                name = node.func.id

                if name not in functions:
                    raise ValueError("Unknown function.")

                if node.keywords:
                    raise ValueError(
                        "Keyword arguments are not allowed."
                    )

                if len(node.args) != 1:
                    raise ValueError(
                        "Functions require exactly one argument."
                    )

                args = [
                    evaluate(arg)
                    for arg in node.args
                ]

                return functions[name](*args)

            if isinstance(node, ast.Name):

                if node.id in ("pi", "e"):
                    return functions[node.id]

                raise ValueError("Unknown name.")

            raise ValueError("Invalid expression.")

        tree = ast.parse(expression, mode="eval")
        answer = evaluate(tree)

        if isinstance(answer, bool):
            raise ValueError("Invalid result.")

        if isinstance(answer, (int, float)):

            if not math.isfinite(answer):
                raise ValueError("Result is not finite.")

        return answer

    @staticmethod
    def checked_factorial(value):

        if (
            not isinstance(value, (int, float))
            or not float(value).is_integer()
            or value < 0
        ):
            raise ValueError(
                "Factorial requires a non-negative integer."
            )

        if value > 1000:
            raise ValueError("Factorial input is too large.")

        return math.factorial(int(value))

    # --------------------------------------------------
    # CALCULATE
    # --------------------------------------------------

    def calculate(self):

        try:
            original_expression = self.expression

            answer = self.safe_eval(original_expression)

            if isinstance(answer, float) and answer.is_integer():
                answer = int(answer)

            self.result = str(answer)
            self.just_calculated = True

            self.history.append(
                (original_expression, self.result)
            )

        except Exception:
            self.result = "Error"
            self.just_calculated = False

        self.update_display()

    # --------------------------------------------------
    # HISTORY
    # --------------------------------------------------

    def show_history(self):

        window = tk.Toplevel(self.frame)
        window.title("Calculator History")
        window.geometry("420x350")
        window.configure(bg=self.colors["BG"])

        tk.Label(
            window,
            text="Calculation History",
            font=("Segoe UI", 15, "bold"),
            bg=self.colors["BG"],
            fg=self.colors["FG"]
        ).pack(pady=10)

        listbox = tk.Listbox(
            window,
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            selectbackground=self.colors["ACCENT"],
            selectforeground="#FFFFFF",
            font=("Consolas", 11),
            relief="flat",
            bd=0
        )

        listbox.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        for expression, result in reversed(self.history):
            listbox.insert(
                tk.END,
                f"{expression} = {result}"
            )

    # --------------------------------------------------
    # THEME
    # --------------------------------------------------

    def update_control_colours(self):

        for button in self.control_buttons:

            if button.cget("text") == "SHIFT":
                button.configure(
                    bg=self.colors["ACCENT"]
                    if self.shifted
                    else self.colors["BUTTON"]
                )

        self.mode_button.configure(
            bg=self.colors["ACCENT"]
        )

    def on_theme_change(self, colors):

        self.colors = colors

        self.frame.configure(
            bg=colors["WORKSPACE"]
        )

        self.content.configure(
            bg=colors["WORKSPACE"]
        )

        for widget in self.content.winfo_children():
            self.refresh_widget(widget)

        self.expression_display.configure(
            bg=colors["DISPLAY"],
            fg=colors["MUTED"]
        )

        self.result_display.configure(
            bg=colors["DISPLAY"],
            fg=colors["FG"]
        )

        self.update_control_colours()

        for button, normal, shifted in self.scientific_buttons:
            button.configure(
                text=shifted if self.shifted else normal,
                bg=colors["BUTTON"],
                fg=colors["FG"],
                activebackground=colors["HOVER"]
            )

    def refresh_widget(self, widget):

        if isinstance(widget, tk.Frame):
            widget.configure(
                bg=self.colors["WORKSPACE"]
            )

        if isinstance(widget, tk.Button):

            text = widget.cget("text")

            if text == "=":
                bg = self.colors["ACCENT"]

            elif text in ("AC", "DEL"):
                bg = "#B94B55"

            elif text == "SHIFT":
                bg = (
                    self.colors["ACCENT"]
                    if self.shifted
                    else self.colors["BUTTON"]
                )

            elif text in ("DEG", "RAD"):
                bg = self.colors["ACCENT"]

            elif text in ("+", "−", "×", "÷"):
                bg = self.colors["HOVER"]

            else:
                bg = self.colors["BUTTON"]

            widget.configure(
                bg=bg,
                fg=self.colors["FG"],
                activebackground=self.colors["HOVER"],
                activeforeground=self.colors["FG"]
            )

        for child in widget.winfo_children():
            self.refresh_widget(child)
