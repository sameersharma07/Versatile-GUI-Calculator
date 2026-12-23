
import tkinter as tk
from tkinter import ttk, messagebox
import math


class InterestCalculator:

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.active_tool = "Simple Interest"
        self.entries = {}
        self.result_frame = None
        self.result_labels = []

        self.create_ui()

    # ---------------------------------------------------------
    # THEME HELPERS
    # ---------------------------------------------------------

    def color(self, key):
        return self.colors.get(
            key,
            self.colors.get("FG", "#ffffff")
        )

    def make_label(
        self,
        parent,
        text,
        size=10,
        bold=False,
        color_key="FG"
    ):

        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", size, "bold" if bold else "normal"),
            bg=parent.cget("bg"),
            fg=self.color(color_key)
        )

    def make_entry(self, parent, key, default=""):

        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            bg=self.color("DISPLAY"),
            fg=self.color("FG"),
            insertbackground=self.color("FG"),
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.color("BORDER"),
            highlightcolor=self.color("ACCENT")
        )

        entry.insert(0, str(default))
        self.entries[key] = entry

        return entry

    def make_button(
        self,
        parent,
        text,
        command,
        accent=False,
        width=None
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=self.color("ACCENT") if accent else self.color("BUTTON"),
            fg="#ffffff" if accent else self.color("FG"),
            activebackground=self.color("HOVER"),
            activeforeground=self.color("FG"),
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            cursor="hand2",
            width=width
        )

    # ---------------------------------------------------------
    # SUB-TOOLBAR STYLING
    # ---------------------------------------------------------

    def update_tool_selection(self):

        for name, button in self.tool_buttons.items():

            if name == self.active_tool:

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

    # ---------------------------------------------------------
    # MAIN UI
    # ---------------------------------------------------------

    def create_ui(self):

        for widget in self.frame.winfo_children():
            widget.destroy()

        self.entries = {}
        self.result_labels = []

        header = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )

        header.pack(fill="x", padx=20, pady=(18, 12))

        self.make_label(
            header,
            "Interest & Investment Calculator",
            18,
            True
        ).pack(anchor="w")

        self.make_label(
            header,
            "Calculate interest, deposits, loan repayments and investment growth.",
            9,
            color_key="MUTED"
        ).pack(anchor="w", pady=(4, 0))

        # SUB-TOOLBAR

        toolbar = tk.Frame(
            self.frame,
            bg=self.color("CARD"),
            highlightthickness=1,
            highlightbackground=self.color("BORDER")
        )

        toolbar.pack(fill="x", padx=20, pady=(0, 16))

        tools = [
            "Simple Interest",
            "Compound Interest",
            "FD",
            "RD",
            "Loan / EMI",
            "Investment Growth"
        ]

        self.tool_buttons = {}

        for tool in tools:

            button = tk.Button(
                toolbar,
                text=tool,
                command=lambda t=tool: self.switch_tool(t),
                font=("Segoe UI", 9, "bold"),
                bg=self.color("CARD"),
                fg=self.color("FG"),
                activebackground=self.color("HOVER"),
                activeforeground=self.color("FG"),
                relief="flat",
                bd=0,
                padx=10,
                pady=11,
                cursor="hand2"
            )

            button.pack(
                side="left",
                expand=True,
                fill="x"
            )

            self.tool_buttons[tool] = button

        self.update_tool_selection()

        self.content = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        self.build_tool()

    def switch_tool(self, tool):

        self.active_tool = tool

        self.update_tool_selection()
        self.build_tool()

    # ---------------------------------------------------------
    # TOOL LAYOUT
    # ---------------------------------------------------------

    def build_tool(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        self.entries = {}
        self.result_labels = []

        tool_config = {

            "Simple Interest": {
                "description": "Calculate simple interest and total payable amount.",
                "fields": [
                    ("Principal Amount (₹)", "principal", "10000"),
                    ("Annual Interest Rate (%)", "rate", "8"),
                    ("Time (Years)", "time", "2")
                ],
                "action": self.calculate_simple_interest
            },

            "Compound Interest": {
                "description": "Calculate compound interest using a selected compounding frequency.",
                "fields": [
                    ("Principal Amount (₹)", "principal", "10000"),
                    ("Annual Interest Rate (%)", "rate", "8"),
                    ("Time (Years)", "time", "2")
                ],
                "action": self.calculate_compound_interest,
                "frequency": True
            },

            "FD": {
                "description": "Estimate the maturity value of a fixed deposit.",
                "fields": [
                    ("Deposit Amount (₹)", "principal", "50000"),
                    ("Annual Interest Rate (%)", "rate", "7"),
                    ("Duration (Years)", "time", "2")
                ],
                "action": self.calculate_fd,
                "frequency": True
            },

            "RD": {
                "description": "Estimate the maturity value of regular monthly deposits.",
                "fields": [
                    ("Monthly Deposit (₹)", "deposit", "2000"),
                    ("Annual Interest Rate (%)", "rate", "7"),
                    ("Duration (Months)", "months", "24")
                ],
                "action": self.calculate_rd
            },

            "Loan / EMI": {
                "description": "Calculate monthly loan instalments and repayment details.",
                "fields": [
                    ("Loan Amount (₹)", "principal", "500000"),
                    ("Annual Interest Rate (%)", "rate", "9"),
                    ("Loan Duration (Years)", "time", "5")
                ],
                "action": self.calculate_emi
            },

            "Investment Growth": {
                "description": "Estimate investment growth with an initial amount and monthly contributions.",
                "fields": [
                    ("Initial Investment (₹)", "principal", "10000"),
                    ("Monthly Contribution (₹)", "deposit", "2000"),
                    ("Expected Annual Return (%)", "rate", "12"),
                    ("Duration (Years)", "time", "10")
                ],
                "action": self.calculate_investment
            }
        }

        config = tool_config[self.active_tool]

        heading = tk.Frame(
            self.content,
            bg=self.color("WORKSPACE")
        )

        heading.pack(fill="x", pady=(0, 14))

        self.make_label(
            heading,
            self.active_tool,
            15,
            True
        ).pack(anchor="w")

        self.make_label(
            heading,
            config["description"],
            9,
            color_key="MUTED"
        ).pack(anchor="w", pady=(3, 0))

        # INPUT CARD

        card = tk.Frame(
            self.content,
            bg=self.color("CARD"),
            highlightthickness=1,
            highlightbackground=self.color("BORDER")
        )

        card.pack(fill="x", pady=(0, 14))

        input_grid = tk.Frame(
            card,
            bg=self.color("CARD")
        )

        input_grid.pack(fill="x", padx=18, pady=16)

        for index, (label_text, key, default) in enumerate(config["fields"]):

            row = index // 2
            col = index % 2

            field = tk.Frame(
                input_grid,
                bg=self.color("CARD")
            )

            field.grid(
                row=row,
                column=col,
                sticky="ew",
                padx=(0, 18) if col == 0 else (0, 0),
                pady=7
            )

            self.make_label(
                field,
                label_text,
                9,
                True
            ).pack(anchor="w", pady=(0, 6))

            entry = self.make_entry(field, key, default)
            entry.pack(fill="x", ipady=8)

        input_grid.grid_columnconfigure(0, weight=1)
        input_grid.grid_columnconfigure(1, weight=1)

        if config.get("frequency"):

            frequency_frame = tk.Frame(
                card,
                bg=self.color("CARD")
            )

            frequency_frame.pack(
                fill="x",
                padx=18,
                pady=(0, 14)
            )

            self.make_label(
                frequency_frame,
                "Compounding Frequency",
                9,
                True
            ).pack(anchor="w", pady=(0, 6))

            self.frequency_var = tk.StringVar(
                value="Quarterly"
            )

            frequency_options = [
                "Annually",
                "Semi-annually",
                "Quarterly",
                "Monthly",
                "Daily"
            ]

            self.frequency_combo = ttk.Combobox(
                frequency_frame,
                textvariable=self.frequency_var,
                values=frequency_options,
                state="readonly",
                font=("Segoe UI", 10)
            )

            self.frequency_combo.pack(
                fill="x",
                ipady=3
            )

        # ACTION BUTTONS - UNCHANGED

        actions = tk.Frame(
            self.content,
            bg=self.color("WORKSPACE")
        )

        actions.pack(fill="x", pady=(0, 14))

        self.make_button(
            actions,
            "Calculate",
            config["action"],
            accent=True
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            actions,
            "Clear",
            self.clear_inputs
        ).pack(side="left")

        # RESULT CARD

        self.result_frame = tk.Frame(
            self.content,
            bg=self.color("CARD"),
            highlightthickness=1,
            highlightbackground=self.color("BORDER")
        )

        self.result_frame.pack(
            fill="both",
            expand=True
        )

        self.make_label(
            self.result_frame,
            "Calculation Results",
            12,
            True
        ).pack(anchor="w", padx=18, pady=(14, 8))

        self.result_body = tk.Frame(
            self.result_frame,
            bg=self.color("CARD")
        )

        self.result_body.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 14)
        )

        self.show_result(
            "Enter the required values and select Calculate.",
            muted=True
        )

    # ---------------------------------------------------------
    # INPUT AND RESULT HELPERS
    # ---------------------------------------------------------

    def get_number(self, key, label):

        try:

            value = float(
                self.entries[key].get().strip()
            )

            if not math.isfinite(value):
                raise ValueError

            return value

        except (ValueError, KeyError):

            raise ValueError(
                f"Enter a valid number for {label}."
            )

    def validate_common(self, principal, rate, time):

        if principal < 0:
            raise ValueError("Principal amount cannot be negative.")

        if rate < 0:
            raise ValueError("Interest rate cannot be negative.")

        if time < 0:
            raise ValueError("Duration cannot be negative.")

    def money(self, value):
        return f"₹{value:,.2f}"

    def show_result(self, message, muted=False):

        for widget in self.result_body.winfo_children():
            widget.destroy()

        label = tk.Label(
            self.result_body,
            text=message,
            font=("Segoe UI", 10),
            bg=self.color("CARD"),
            fg=self.color("MUTED") if muted else self.color("FG"),
            justify="left",
            anchor="w",
            wraplength=850
        )

        label.pack(fill="x", pady=5)

    def display_results(self, results):

        for widget in self.result_body.winfo_children():
            widget.destroy()

        for title, value in results:

            row = tk.Frame(
                self.result_body,
                bg=self.color("CARD")
            )

            row.pack(fill="x", pady=5)

            tk.Label(
                row,
                text=title,
                font=("Segoe UI", 10),
                bg=self.color("CARD"),
                fg=self.color("MUTED"),
                anchor="w"
            ).pack(side="left", fill="x", expand=True)

            tk.Label(
                row,
                text=str(value),
                font=("Segoe UI", 10, "bold"),
                bg=self.color("CARD"),
                fg=self.color("ACCENT"),
                anchor="e"
            ).pack(side="right")

    def clear_inputs(self):

        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.show_result(
            "Inputs cleared. Enter new values to calculate.",
            muted=True
        )

    def run_calculation(self, function):

        try:
            function()

        except (ValueError, ZeroDivisionError, OverflowError) as error:

            messagebox.showerror(
                "Calculation Error",
                str(error),
                parent=self.frame
            )

    # ---------------------------------------------------------
    # SIMPLE INTEREST
    # ---------------------------------------------------------

    def calculate_simple_interest(self):

        def calculation():

            principal = self.get_number("principal", "Principal Amount")
            rate = self.get_number("rate", "Interest Rate")
            time = self.get_number("time", "Time")

            self.validate_common(principal, rate, time)

            interest = principal * rate * time / 100
            total = principal + interest

            self.display_results([
                ("Principal Amount", self.money(principal)),
                ("Interest Earned", self.money(interest)),
                ("Total Amount", self.money(total)),
                ("Annual Interest Rate", f"{rate:.2f}%"),
                ("Duration", f"{time:g} years")
            ])

        self.run_calculation(calculation)

    # ---------------------------------------------------------
    # COMPOUND INTEREST
    # ---------------------------------------------------------

    def get_frequency(self):

        frequency_map = {
            "Annually": 1,
            "Semi-annually": 2,
            "Quarterly": 4,
            "Monthly": 12,
            "Daily": 365
        }

        return frequency_map[self.frequency_var.get()]

    def calculate_compound_interest(self):

        def calculation():

            principal = self.get_number("principal", "Principal Amount")
            rate = self.get_number("rate", "Interest Rate")
            time = self.get_number("time", "Time")

            self.validate_common(principal, rate, time)

            frequency = self.get_frequency()

            amount = principal * (
                1 + rate / (100 * frequency)
            ) ** (frequency * time)

            interest = amount - principal

            self.display_results([
                ("Principal Amount", self.money(principal)),
                ("Compound Interest", self.money(interest)),
                ("Maturity Amount", self.money(amount)),
                ("Compounding Frequency", self.frequency_var.get()),
                ("Duration", f"{time:g} years")
            ])

        self.run_calculation(calculation)

    # ---------------------------------------------------------
    # FIXED DEPOSIT
    # ---------------------------------------------------------

    def calculate_fd(self):

        def calculation():

            principal = self.get_number("principal", "Deposit Amount")
            rate = self.get_number("rate", "Interest Rate")
            time = self.get_number("time", "Duration")

            self.validate_common(principal, rate, time)

            frequency = self.get_frequency()

            maturity = principal * (
                1 + rate / (100 * frequency)
            ) ** (frequency * time)

            interest = maturity - principal

            self.display_results([
                ("Deposit Amount", self.money(principal)),
                ("Interest Earned", self.money(interest)),
                ("Estimated Maturity Value", self.money(maturity)),
                ("Interest Rate", f"{rate:.2f}% p.a."),
                ("Compounding Frequency", self.frequency_var.get()),
                ("Duration", f"{time:g} years")
            ])

        self.run_calculation(calculation)

    # ---------------------------------------------------------
    # RECURRING DEPOSIT
    # ---------------------------------------------------------

    def calculate_rd(self):

        def calculation():

            deposit = self.get_number("deposit", "Monthly Deposit")
            rate = self.get_number("rate", "Interest Rate")
            months = self.get_number("months", "Duration in Months")

            if deposit < 0 or rate < 0 or months < 0:
                raise ValueError("Values cannot be negative.")

            if not months.is_integer():
                raise ValueError(
                    "Duration must be a whole number of months."
                )

            months = int(months)

            monthly_rate = rate / (100 * 12)

            if monthly_rate == 0:
                maturity = deposit * months

            else:
                maturity = deposit * (
                    ((1 + monthly_rate) ** months - 1)
                    / monthly_rate
                )

            invested = deposit * months
            interest = maturity - invested

            self.display_results([
                ("Monthly Deposit", self.money(deposit)),
                ("Total Deposits", self.money(invested)),
                ("Estimated Interest", self.money(interest)),
                ("Estimated Maturity Value", self.money(maturity)),
                ("Annual Interest Rate", f"{rate:.2f}%"),
                ("Duration", f"{months} months")
            ])

        self.run_calculation(calculation)

    # ---------------------------------------------------------
    # LOAN / EMI
    # ---------------------------------------------------------

    def calculate_emi(self):

        def calculation():

            principal = self.get_number("principal", "Loan Amount")
            rate = self.get_number("rate", "Interest Rate")
            years = self.get_number("time", "Loan Duration")

            self.validate_common(principal, rate, years)

            months = years * 12
            monthly_rate = rate / (12 * 100)

            if months == 0:
                raise ValueError(
                    "Loan duration must be greater than zero."
                )

            if monthly_rate == 0:
                emi = principal / months

            else:
                emi = (
                    principal
                    * monthly_rate
                    * (1 + monthly_rate) ** months
                    / ((1 + monthly_rate) ** months - 1)
                )

            total_payment = emi * months
            total_interest = total_payment - principal

            self.display_results([
                ("Loan Amount", self.money(principal)),
                ("Monthly EMI", self.money(emi)),
                ("Total Interest", self.money(total_interest)),
                ("Total Repayment", self.money(total_payment)),
                ("Number of Instalments", f"{months:g} months"),
                ("Annual Interest Rate", f"{rate:.2f}%")
            ])

        self.run_calculation(calculation)

    # ---------------------------------------------------------
    # INVESTMENT GROWTH
    # ---------------------------------------------------------

    def calculate_investment(self):

        def calculation():

            principal = self.get_number("principal", "Initial Investment")
            deposit = self.get_number("deposit", "Monthly Contribution")
            rate = self.get_number("rate", "Expected Annual Return")
            years = self.get_number("time", "Duration")

            if principal < 0 or deposit < 0 or rate < 0 or years < 0:
                raise ValueError("Values cannot be negative.")

            months = int(round(years * 12))
            monthly_rate = rate / (100 * 12)

            if monthly_rate == 0:
                future_initial = principal
                future_contributions = deposit * months

            else:
                future_initial = principal * (
                    (1 + monthly_rate) ** months
                )

                future_contributions = deposit * (
                    ((1 + monthly_rate) ** months - 1)
                    / monthly_rate
                )

            future_value = future_initial + future_contributions
            invested = principal + deposit * months
            estimated_returns = future_value - invested

            self.display_results([
                ("Initial Investment", self.money(principal)),
                ("Monthly Contribution", self.money(deposit)),
                ("Total Invested", self.money(invested)),
                ("Estimated Returns", self.money(estimated_returns)),
                ("Estimated Future Value", self.money(future_value)),
                ("Expected Annual Return", f"{rate:.2f}%"),
                ("Investment Duration", f"{years:g} years")
            ])

        self.run_calculation(calculation)

    # ---------------------------------------------------------
    # THEME UPDATE
    # ---------------------------------------------------------

    def on_theme_change(self, colors):

        self.colors = colors

        current_tool = self.active_tool

        self.create_ui()
        self.switch_tool(current_tool)

    def close(self):
        pass
