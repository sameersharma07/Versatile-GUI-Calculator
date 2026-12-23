
import tkinter as tk
from tkinter import ttk, messagebox


class ProgrammerCalculator:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.active_tool = "Number Systems"

        self.bit_width = tk.IntVar(value=32)
        self.signed_mode = tk.BooleanVar(value=False)

        self.input_base = tk.StringVar(value="Decimal")
        self.bit_width_bitwise = tk.StringVar(value="32")
        self.operation = tk.StringVar(value="AND")

        self.create_ui()

    # =========================================================
    # THEME AND UI HELPERS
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
            padx=16,
            pady=(14, 10)
        )

        return card

    def make_entry(self, parent, default=""):

        entry = tk.Entry(
            parent,
            font=("Consolas", 11),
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

        if default:
            entry.insert(0, str(default))

        entry.pack(
            fill="x",
            ipady=8,
            pady=(5, 9)
        )

        return entry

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
            padx=13,
            pady=8,
            cursor="hand2"
        )

    def make_result(self, parent):

        return tk.Label(
            parent,
            text="Results will appear here.",
            font=("Consolas", 10),
            bg=self.color("DISPLAY"),
            fg=self.color("ACCENT"),
            justify="left",
            anchor="nw",
            padx=14,
            pady=14
        )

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
            pady=(16, 10)
        )

        self.make_label(
            header,
            "Programmer Calculator",
            18,
            True,
            bg_key="WORKSPACE"
        ).pack(anchor="w")

        self.make_label(
            header,
            "Number conversions and binary-level operations.",
            9,
            color_key="MUTED",
            bg_key="WORKSPACE"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        # Sub-toolbar
        self.toolbar = tk.Frame(
            self.frame,
            bg=self.color("CARD"),
            highlightthickness=1,
            highlightbackground=self.color("BORDER")
        )

        self.toolbar.pack(
            fill="x",
            padx=20,
            pady=(0, 14)
        )

        self.tool_buttons = {}

        for tool in (
            "Number Systems",
            "Bitwise Operations"
        ):

            button = tk.Button(
                self.toolbar,
                text=tool,
                command=lambda t=tool: self.show_tool(t),
                font=("Segoe UI", 9, "bold"),
                bg=self.color("CARD"),
                fg=self.color("FG"),
                activebackground=self.color("HOVER"),
                activeforeground=self.color("FG"),
                relief="flat",
                bd=0,
                padx=18,
                pady=11,
                cursor="hand2"
            )

            button.pack(
                side="left",
                expand=True,
                fill="x"
            )

            self.tool_buttons[tool] = button

        # Main content
        self.content = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 18)
        )

        self.number_panel = tk.Frame(
            self.content,
            bg=self.color("WORKSPACE")
        )

        self.bitwise_panel = tk.Frame(
            self.content,
            bg=self.color("WORKSPACE")
        )

        self.create_number_panel()
        self.create_bitwise_panel()

        self.show_tool(self.active_tool)

    # =========================================================
    # NAVIGATION AND SUB-TOOLBAR STYLING
    # =========================================================

    def show_tool(self, tool):

        if tool not in (
            "Number Systems",
            "Bitwise Operations"
        ):
            return

        self.active_tool = tool

        self.number_panel.pack_forget()
        self.bitwise_panel.pack_forget()

        if tool == "Number Systems":

            self.number_panel.pack(
                fill="both",
                expand=True
            )

        else:

            self.bitwise_panel.pack(
                fill="both",
                expand=True
            )

        # Only the selected toolbar button changes appearance.
        for name, button in self.tool_buttons.items():

            selected = name == tool

            if selected:

                button.configure(
                    bg="#6F8FFF",
                    fg="#173B83",
                    activebackground="#6F8FFF",
                    activeforeground="#173B83",
                    font=("Segoe UI", 9, "bold")
                )

            else:

                button.configure(
                    bg=self.color("CARD"),
                    fg=self.color("FG"),
                    activebackground=self.color("HOVER"),
                    activeforeground=self.color("FG"),
                    font=("Segoe UI", 9, "bold")
                )

    # =========================================================
    # NUMBER SYSTEM CONVERTER
    # =========================================================

    def create_number_panel(self):

        self.number_panel.grid_columnconfigure(
            0,
            weight=1
        )

        self.number_panel.grid_columnconfigure(
            1,
            weight=1
        )

        self.number_panel.grid_rowconfigure(
            0,
            weight=1
        )

        # Input card
        input_card = self.make_card(
            self.number_panel,
            "Number Input"
        )

        input_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 7)
        )

        input_body = tk.Frame(
            input_card,
            bg=self.color("CARD")
        )

        input_body.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=(0, 14)
        )

        self.make_label(
            input_body,
            "Enter number",
            bold=True
        ).pack(anchor="w")

        self.number_entry = self.make_entry(
            input_body,
            "255"
        )

        self.make_label(
            input_body,
            "Input base",
            bold=True
        ).pack(anchor="w")

        self.base_box = ttk.Combobox(
            input_body,
            textvariable=self.input_base,
            values=[
                "Binary",
                "Octal",
                "Decimal",
                "Hexadecimal"
            ],
            state="readonly",
            font=("Segoe UI", 10)
        )

        self.base_box.pack(
            fill="x",
            ipady=4,
            pady=(5, 10)
        )

        self.make_label(
            input_body,
            "Bit width",
            bold=True
        ).pack(anchor="w")

        self.bit_width_box = ttk.Combobox(
            input_body,
            textvariable=self.bit_width,
            values=[8, 16, 32, 64],
            state="readonly",
            font=("Segoe UI", 10)
        )

        self.bit_width_box.pack(
            fill="x",
            ipady=4,
            pady=(5, 8)
        )

        self.signed_check = tk.Checkbutton(
            input_body,
            text="Signed integer",
            variable=self.signed_mode,
            bg=self.color("CARD"),
            fg=self.color("FG"),
            selectcolor=self.color("DISPLAY"),
            activebackground=self.color("CARD"),
            activeforeground=self.color("FG"),
            font=("Segoe UI", 9)
        )

        self.signed_check.pack(
            anchor="w",
            pady=5
        )

        self.make_button(
            input_body,
            "Convert Number",
            self.convert_number,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.make_button(
            input_body,
            "Clear",
            self.clear_number
        ).pack(fill="x")

        # Results card
        result_card = self.make_card(
            self.number_panel,
            "Conversion Results"
        )

        result_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(7, 0)
        )

        result_body = tk.Frame(
            result_card,
            bg=self.color("CARD")
        )

        result_body.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 14)
        )

        self.number_result = self.make_result(result_body)

        self.number_result.pack(
            fill="both",
            expand=True
        )

    # ---------------------------------------------------------
    # NUMBER PARSING
    # ---------------------------------------------------------

    def parse_number(self, value, base):

        base_map = {
            "Binary": 2,
            "Octal": 8,
            "Decimal": 10,
            "Hexadecimal": 16
        }

        selected_base = base_map[base]

        value = value.strip().replace("_", "")

        if not value:
            raise ValueError("Enter a number.")

        prefixes = {
            2: "0b",
            8: "0o",
            10: "",
            16: "0x"
        }

        prefix = prefixes[selected_base]

        if prefix and value.lower().startswith(prefix):
            value = value[2:]

        if not value:
            raise ValueError("Enter valid digits.")

        return int(value, selected_base)

    # ---------------------------------------------------------
    # NUMBER CONVERSION
    # ---------------------------------------------------------

    def convert_number(self):

        try:

            number = self.parse_number(
                self.number_entry.get(),
                self.input_base.get()
            )

            width = int(self.bit_width.get())
            signed = self.signed_mode.get()

            if signed:

                minimum = -(1 << (width - 1))
                maximum = (1 << (width - 1)) - 1

            else:

                minimum = 0
                maximum = (1 << width) - 1

            if not minimum <= number <= maximum:

                raise ValueError(
                    f"Allowed range: {minimum} to {maximum}."
                )

            # Fixed-width bit representation
            mask = (1 << width) - 1
            bit_pattern = number & mask

            binary = format(
                bit_pattern,
                f"0{width}b"
            )

            octal = format(bit_pattern, "o")
            hexadecimal = format(bit_pattern, "X")

            decimal = str(number)

            result = (
                f"DECIMAL\n"
                f"{decimal}\n\n"
                f"BINARY ({width}-BIT)\n"
                f"{binary}\n\n"
                f"OCTAL\n"
                f"{octal}\n\n"
                f"HEXADECIMAL\n"
                f"0x{hexadecimal}"
            )

            self.number_result.configure(text=result)

        except (ValueError, KeyError) as error:

            messagebox.showerror(
                "Conversion Error",
                str(error),
                parent=self.frame
            )

    def clear_number(self):

        self.number_entry.delete(0, tk.END)

        self.number_result.configure(
            text="Results will appear here."
        )

    # =========================================================
    # BITWISE OPERATIONS
    # =========================================================

    def create_bitwise_panel(self):

        self.bitwise_panel.grid_columnconfigure(
            0,
            weight=1
        )

        self.bitwise_panel.grid_columnconfigure(
            1,
            weight=1
        )

        self.bitwise_panel.grid_rowconfigure(
            0,
            weight=1
        )

        # Input card
        input_card = self.make_card(
            self.bitwise_panel,
            "Operation Settings"
        )

        input_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 7)
        )

        input_body = tk.Frame(
            input_card,
            bg=self.color("CARD")
        )

        input_body.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=(0, 14)
        )

        self.make_label(
            input_body,
            "First operand (decimal)",
            bold=True
        ).pack(anchor="w")

        self.bit_a = self.make_entry(
            input_body,
            "12"
        )

        self.make_label(
            input_body,
            "Second operand (decimal)",
            bold=True
        ).pack(anchor="w")

        self.bit_b = self.make_entry(
            input_body,
            "10"
        )

        self.make_label(
            input_body,
            "Bit width",
            bold=True
        ).pack(anchor="w")

        self.bitwise_width_box = ttk.Combobox(
            input_body,
            textvariable=self.bit_width_bitwise,
            values=["8", "16", "32", "64"],
            state="readonly",
            font=("Segoe UI", 10)
        )

        self.bitwise_width_box.pack(
            fill="x",
            ipady=4,
            pady=(5, 10)
        )

        self.make_label(
            input_body,
            "Operation",
            bold=True
        ).pack(anchor="w")

        operations = [
            "AND",
            "OR",
            "XOR",
            "NOT A",
            "NOT B",
            "Left Shift A",
            "Right Shift A",
            "Left Shift B",
            "Right Shift B"
        ]

        self.operation_box = ttk.Combobox(
            input_body,
            textvariable=self.operation,
            values=operations,
            state="readonly",
            font=("Segoe UI", 10)
        )

        self.operation_box.pack(
            fill="x",
            ipady=4,
            pady=(5, 10)
        )

        self.make_label(
            input_body,
            "Shift amount",
            bold=True
        ).pack(anchor="w")

        self.shift_entry = self.make_entry(
            input_body,
            "1"
        )

        self.make_button(
            input_body,
            "Calculate Operation",
            self.calculate_bitwise,
            accent=True
        ).pack(
            fill="x",
            pady=(10, 5)
        )

        self.make_button(
            input_body,
            "Clear",
            self.clear_bitwise
        ).pack(fill="x")

        # Result card
        result_card = self.make_card(
            self.bitwise_panel,
            "Operation Result"
        )

        result_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(7, 0)
        )

        result_body = tk.Frame(
            result_card,
            bg=self.color("CARD")
        )

        result_body.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 14)
        )

        self.bitwise_result = self.make_result(result_body)

        self.bitwise_result.pack(
            fill="both",
            expand=True
        )

    # ---------------------------------------------------------
    # BITWISE CALCULATIONS
    # ---------------------------------------------------------

    def calculate_bitwise(self):

        try:

            a = int(self.bit_a.get().strip(), 10)
            b = int(self.bit_b.get().strip(), 10)

            width = int(self.bit_width_bitwise.get())

            if width not in (8, 16, 32, 64):
                raise ValueError("Invalid bit width.")

            mask = (1 << width) - 1

            if not 0 <= a <= mask:

                raise ValueError(
                    f"First operand must be between 0 and {mask}."
                )

            if not 0 <= b <= mask:

                raise ValueError(
                    f"Second operand must be between 0 and {mask}."
                )

            operation = self.operation.get()

            shift = 0

            if "Shift" in operation:

                shift = int(
                    self.shift_entry.get().strip()
                )

                if not 0 <= shift < width:

                    raise ValueError(
                        f"Shift amount must be between 0 and {width - 1}."
                    )

            # Perform operation
            if operation == "AND":
                result = a & b

            elif operation == "OR":
                result = a | b

            elif operation == "XOR":
                result = a ^ b

            elif operation == "NOT A":
                result = (~a) & mask

            elif operation == "NOT B":
                result = (~b) & mask

            elif operation == "Left Shift A":
                result = (a << shift) & mask

            elif operation == "Right Shift A":
                result = a >> shift

            elif operation == "Left Shift B":
                result = (b << shift) & mask

            elif operation == "Right Shift B":
                result = b >> shift

            else:
                raise ValueError("Select a valid operation.")

            binary_a = format(a, f"0{width}b")
            binary_b = format(b, f"0{width}b")
            binary_result = format(result, f"0{width}b")

            hexadecimal = format(result, "X")
            octal = format(result, "o")

            result_text = (
                f"OPERATION\n"
                f"{operation}\n\n"
                f"OPERAND A\n"
                f"Decimal: {a}\n"
                f"Binary:  {binary_a}\n\n"
                f"OPERAND B\n"
                f"Decimal: {b}\n"
                f"Binary:  {binary_b}\n\n"
                f"RESULT\n"
                f"Decimal:     {result}\n"
                f"Hexadecimal: 0x{hexadecimal}\n"
                f"Octal:       {octal}\n"
                f"Binary:\n{binary_result}"
            )

            self.bitwise_result.configure(
                text=result_text
            )

        except ValueError as error:

            messagebox.showerror(
                "Bitwise Calculation Error",
                str(error),
                parent=self.frame
            )

    def clear_bitwise(self):

        self.bit_a.delete(0, tk.END)
        self.bit_b.delete(0, tk.END)
        self.shift_entry.delete(0, tk.END)

        self.bitwise_result.configure(
            text="Results will appear here."
        )

    # =========================================================
    # THEME SUPPORT
    # =========================================================

    def on_theme_change(self, colors):

        self.colors = colors

        # Preserve the selected tool and current inputs.
        state = {
            "active_tool": self.active_tool,
            "number": self.number_entry.get(),
            "input_base": self.input_base.get(),
            "bit_width": self.bit_width.get(),
            "signed": self.signed_mode.get(),
            "bit_a": self.bit_a.get(),
            "bit_b": self.bit_b.get(),
            "bit_width_bitwise": self.bit_width_bitwise.get(),
            "operation": self.operation.get(),
            "shift": self.shift_entry.get(),
            "number_result": self.number_result.cget("text"),
            "bitwise_result": self.bitwise_result.cget("text")
        }

        self.create_ui()

        self.number_entry.delete(0, tk.END)
        self.number_entry.insert(0, state["number"])

        self.input_base.set(state["input_base"])
        self.bit_width.set(state["bit_width"])
        self.signed_mode.set(state["signed"])

        self.bit_a.delete(0, tk.END)
        self.bit_a.insert(0, state["bit_a"])

        self.bit_b.delete(0, tk.END)
        self.bit_b.insert(0, state["bit_b"])

        self.bit_width_bitwise.set(
            state["bit_width_bitwise"]
        )

        self.operation.set(state["operation"])

        self.shift_entry.delete(0, tk.END)
        self.shift_entry.insert(0, state["shift"])

        self.number_result.configure(
            text=state["number_result"]
        )

        self.bitwise_result.configure(
            text=state["bitwise_result"]
        )

        self.show_tool(state["active_tool"])

    def close(self):
        pass
