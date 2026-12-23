import tkinter as tk
from tkinter import ttk, messagebox
import math


class HealthCalculator:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.active_tool = "BMI"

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
            padx=16,
            pady=(14, 10)
        )

        return card

    def make_entry(self, parent, default=""):
        entry = tk.Entry(
            parent,
            font=("Segoe UI", 10),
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

        if default != "":
            entry.insert(0, str(default))

        entry.pack(
            fill="x",
            ipady=8,
            pady=(5, 10)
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
            bg=self.color("DISPLAY"),
            fg=self.color("ACCENT"),
            justify="left",
            anchor="nw",
            padx=14,
            pady=14,
            font=("Segoe UI", 10),
            wraplength=500
        )

    def get_number(self, entry, name):

        try:
            value = float(entry.get().strip())

            if not math.isfinite(value):
                raise ValueError

            return value

        except (ValueError, TypeError):
            raise ValueError(
                f"Enter a valid number for {name}."
            )

    def show_error(self, title, error):
        messagebox.showerror(
            title,
            str(error),
            parent=self.frame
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
            pady=(16, 12)
        )

        self.make_label(
            header,
            "Health Calculator",
            18,
            True,
            bg_key="WORKSPACE"
        ).pack(anchor="w")

        self.make_label(
            header,
            "Calculate health and nutrition estimates.",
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

        tools = [
            "BMI",
            "BMR / TDEE",
            "Water",
            "Macros"
        ]

        for tool in tools:

            button = tk.Button(
                self.toolbar,
                text=tool,
                command=lambda name=tool: self.show_tool(name),
                font=("Segoe UI", 9, "bold"),
                bg=self.color("CARD"),
                fg=self.color("FG"),
                activebackground=self.color("HOVER"),
                activeforeground=self.color("FG"),
                relief="flat",
                bd=0,
                padx=12,
                pady=11,
                cursor="hand2"
            )

            button.pack(
                side="left",
                expand=True,
                fill="x"
            )

            self.tool_buttons[tool] = button

        # Content
        self.content = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )
        self.content.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 10)
        )

        self.panels = {}

        self.create_bmi_panel()
        self.create_bmr_panel()
        self.create_water_panel()
        self.create_macro_panel()

        # Disclaimer
        self.disclaimer = self.make_label(
            self.frame,
            "Estimates are for general information, not medical diagnosis or treatment.",
            8,
            color_key="MUTED",
            bg_key="WORKSPACE"
        )
        self.disclaimer.pack(
            anchor="w",
            padx=20,
            pady=(0, 10)
        )

        self.show_tool(self.active_tool)

    # =========================================================
    # NAVIGATION AND PANEL HELPERS
    # =========================================================

    def show_tool(self, name):

        if name not in self.panels:
            return

        self.active_tool = name

        for panel in self.panels.values():
            panel.pack_forget()

        self.panels[name].pack(
            fill="both",
            expand=True
        )

        for tool, button in self.tool_buttons.items():

            selected = tool == name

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

    def create_two_column_panel(
        self,
        name,
        input_title,
        result_title
    ):

        panel = tk.Frame(
            self.content,
            bg=self.color("WORKSPACE")
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)
        panel.grid_rowconfigure(0, weight=1)

        inputs = self.make_card(
            panel,
            input_title
        )
        inputs.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 7)
        )

        results = self.make_card(
            panel,
            result_title
        )
        results.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(7, 0)
        )

        self.panels[name] = panel

        return inputs, results

    def create_result_body(self, parent):
        body = tk.Frame(
            parent,
            bg=self.color("CARD")
        )
        body.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 14)
        )
        return body

    # =========================================================
    # BMI
    # =========================================================

    def create_bmi_panel(self):

        inputs, results = self.create_two_column_panel(
            "BMI",
            "Body Measurements",
            "BMI Assessment"
        )

        input_body = self.create_result_body(inputs)
        result_body = self.create_result_body(results)

        self.make_label(
            input_body,
            "Weight (kg)",
            bold=True
        ).pack(anchor="w")

        self.bmi_weight = self.make_entry(
            input_body,
            "50"
        )

        self.make_label(
            input_body,
            "Height (cm)",
            bold=True
        ).pack(anchor="w")

        self.bmi_height = self.make_entry(
            input_body,
            "165"
        )

        self.make_button(
            input_body,
            "Calculate BMI",
            self.calculate_bmi,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.bmi_result = self.make_result(result_body)
        self.bmi_result.pack(
            fill="both",
            expand=True
        )

    def calculate_bmi(self):

        try:
            weight = self.get_number(
                self.bmi_weight,
                "weight"
            )

            height = self.get_number(
                self.bmi_height,
                "height"
            )

            if weight <= 0 or height <= 0:
                raise ValueError(
                    "Weight and height must be greater than zero."
                )

            if height > 300 or weight > 1000:
                raise ValueError(
                    "Enter realistic height and weight values."
                )

            height_m = height / 100
            bmi = weight / (height_m ** 2)

            if bmi < 18.5:
                category = "Underweight"
            elif bmi < 25:
                category = "Normal weight"
            elif bmi < 30:
                category = "Overweight"
            else:
                category = "Obesity"

            minimum = 18.5 * height_m ** 2
            maximum = 24.9 * height_m ** 2

            self.bmi_result.configure(
                text=(
                    f"BMI\n"
                    f"{bmi:.2f}\n\n"
                    f"Category: {category}\n\n"
                    f"Reference weight range:\n"
                    f"{minimum:.1f} – {maximum:.1f} kg\n\n"
                    f"Uses standard adult BMI categories."
                )
            )

        except ValueError as error:
            self.show_error("BMI Calculation", error)

    # =========================================================
    # BMR / TDEE
    # =========================================================

    def create_bmr_panel(self):

        inputs, results = self.create_two_column_panel(
            "BMR / TDEE",
            "Personal Information",
            "Energy Expenditure"
        )

        input_body = self.create_result_body(inputs)
        result_body = self.create_result_body(results)

        self.make_label(
            input_body,
            "Weight (kg)",
            bold=True
        ).pack(anchor="w")

        self.bmr_weight = self.make_entry(
            input_body,
            "50"
        )

        self.make_label(
            input_body,
            "Height (cm)",
            bold=True
        ).pack(anchor="w")

        self.bmr_height = self.make_entry(
            input_body,
            "165"
        )

        self.make_label(
            input_body,
            "Age (years)",
            bold=True
        ).pack(anchor="w")

        self.bmr_age = self.make_entry(
            input_body,
            "23"
        )

        self.make_label(
            input_body,
            "Sex used by Mifflin-St Jeor equation",
            bold=True
        ).pack(anchor="w")

        self.bmr_sex = tk.StringVar(value="Male")

        self.sex_box = ttk.Combobox(
            input_body,
            textvariable=self.bmr_sex,
            values=["Male", "Female"],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.sex_box.pack(
            fill="x",
            pady=(5, 10),
            ipady=3
        )

        self.make_label(
            input_body,
            "Activity Level",
            bold=True
        ).pack(anchor="w")

        self.activity = tk.StringVar(
            value="Moderately active"
        )

        self.activity_box = ttk.Combobox(
            input_body,
            textvariable=self.activity,
            values=[
                "Sedentary",
                "Lightly active",
                "Moderately active",
                "Very active",
                "Extra active"
            ],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.activity_box.pack(
            fill="x",
            pady=(5, 10),
            ipady=3
        )

        self.make_button(
            input_body,
            "Calculate BMR / TDEE",
            self.calculate_bmr,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.bmr_result = self.make_result(result_body)
        self.bmr_result.pack(
            fill="both",
            expand=True
        )

    def calculate_bmr(self):

        try:
            weight = self.get_number(
                self.bmr_weight,
                "weight"
            )

            height = self.get_number(
                self.bmr_height,
                "height"
            )

            age = self.get_number(
                self.bmr_age,
                "age"
            )

            if min(weight, height, age) <= 0:
                raise ValueError(
                    "All measurements must be greater than zero."
                )

            if not age.is_integer():
                raise ValueError(
                    "Age must be a whole number."
                )

            if age > 120 or height > 300 or weight > 1000:
                raise ValueError(
                    "Enter realistic personal measurements."
                )

            # Mifflin-St Jeor equation
            if self.bmr_sex.get() == "Male":
                bmr = (
                    10 * weight
                    + 6.25 * height
                    - 5 * age
                    + 5
                )
            else:
                bmr = (
                    10 * weight
                    + 6.25 * height
                    - 5 * age
                    - 161
                )

            activity_factors = {
                "Sedentary": 1.2,
                "Lightly active": 1.375,
                "Moderately active": 1.55,
                "Very active": 1.725,
                "Extra active": 1.9
            }

            factor = activity_factors[
                self.activity.get()
            ]

            tdee = bmr * factor

            self.bmr_result.configure(
                text=(
                    f"BASAL METABOLIC RATE\n"
                    f"{bmr:,.0f} kcal/day\n\n"
                    f"Activity level: {self.activity.get()}\n"
                    f"Activity factor: {factor}\n\n"
                    f"TOTAL DAILY ENERGY EXPENDITURE\n"
                    f"{tdee:,.0f} kcal/day\n\n"
                    f"Approximate daily maintenance energy."
                )
            )

        except ValueError as error:
            self.show_error("BMR / TDEE Calculation", error)

    # =========================================================
    # WATER
    # =========================================================

    def create_water_panel(self):

        inputs, results = self.create_two_column_panel(
            "Water",
            "Daily Water Estimate",
            "Suggested Intake"
        )

        input_body = self.create_result_body(inputs)
        result_body = self.create_result_body(results)

        self.make_label(
            input_body,
            "Body Weight (kg)",
            bold=True
        ).pack(anchor="w")

        self.water_weight = self.make_entry(
            input_body,
            "50"
        )

        self.make_label(
            input_body,
            "Water Factor (ml per kg)",
            bold=True
        ).pack(anchor="w")

        self.water_factor = self.make_entry(
            input_body,
            "35"
        )

        self.make_button(
            input_body,
            "Calculate Water Estimate",
            self.calculate_water,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.water_result = self.make_result(result_body)
        self.water_result.pack(
            fill="both",
            expand=True
        )

    def calculate_water(self):

        try:
            weight = self.get_number(
                self.water_weight,
                "weight"
            )

            factor = self.get_number(
                self.water_factor,
                "water factor"
            )

            if weight <= 0 or factor <= 0:
                raise ValueError(
                    "Weight and water factor must be positive."
                )

            if weight > 1000 or factor > 200:
                raise ValueError(
                    "Enter realistic values."
                )

            millilitres = weight * factor
            litres = millilitres / 1000
            glasses = millilitres / 250

            self.water_result.configure(
                text=(
                    f"ESTIMATED DAILY WATER\n"
                    f"{litres:.2f} litres\n\n"
                    f"Equivalent to approximately:\n"
                    f"{glasses:.1f} glasses\n"
                    f"(250 ml each)\n\n"
                    f"Calculation: weight × water factor\n\n"
                    f"This is a rough estimate, not a fixed requirement."
                )
            )

        except ValueError as error:
            self.show_error("Water Calculation", error)

    # =========================================================
    # MACROS
    # =========================================================

    def create_macro_panel(self):

        inputs, results = self.create_two_column_panel(
            "Macros",
            "Daily Calorie Target",
            "Macronutrient Distribution"
        )

        input_body = self.create_result_body(inputs)
        result_body = self.create_result_body(results)

        self.make_label(
            input_body,
            "Daily Calories (kcal)",
            bold=True
        ).pack(anchor="w")

        self.calories_entry = self.make_entry(
            input_body,
            "2000"
        )

        self.make_label(
            input_body,
            "Protein Percentage (%)",
            bold=True
        ).pack(anchor="w")

        self.protein_percent = self.make_entry(
            input_body,
            "25"
        )

        self.make_label(
            input_body,
            "Carbohydrate Percentage (%)",
            bold=True
        ).pack(anchor="w")

        self.carbs_percent = self.make_entry(
            input_body,
            "50"
        )

        self.make_label(
            input_body,
            "Fat Percentage (%)",
            bold=True
        ).pack(anchor="w")

        self.fat_percent = self.make_entry(
            input_body,
            "25"
        )

        self.make_button(
            input_body,
            "Calculate Macros",
            self.calculate_macros,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.macro_result = self.make_result(result_body)
        self.macro_result.pack(
            fill="both",
            expand=True
        )

    def calculate_macros(self):

        try:
            calories = self.get_number(
                self.calories_entry,
                "calories"
            )

            protein = self.get_number(
                self.protein_percent,
                "protein percentage"
            )

            carbs = self.get_number(
                self.carbs_percent,
                "carbohydrate percentage"
            )

            fat = self.get_number(
                self.fat_percent,
                "fat percentage"
            )

            if calories <= 0:
                raise ValueError(
                    "Calories must be greater than zero."
                )

            if min(protein, carbs, fat) < 0:
                raise ValueError(
                    "Percentages cannot be negative."
                )

            if max(protein, carbs, fat) > 100:
                raise ValueError(
                    "An individual percentage cannot exceed 100."
                )

            total = protein + carbs + fat

            if abs(total - 100) > 0.01:
                raise ValueError(
                    "Macronutrient percentages must total 100%."
                )

            # Energy values:
            # Protein = 4 kcal/g
            # Carbohydrates = 4 kcal/g
            # Fat = 9 kcal/g

            protein_grams = (
                calories * protein / 100
            ) / 4

            carbs_grams = (
                calories * carbs / 100
            ) / 4

            fat_grams = (
                calories * fat / 100
            ) / 9

            self.macro_result.configure(
                text=(
                    f"DAILY ENERGY\n"
                    f"{calories:,.0f} kcal\n\n"
                    f"PROTEIN\n"
                    f"{protein_grams:.1f} g ({protein:.1f}%)\n\n"
                    f"CARBOHYDRATES\n"
                    f"{carbs_grams:.1f} g ({carbs:.1f}%)\n\n"
                    f"FAT\n"
                    f"{fat_grams:.1f} g ({fat:.1f}%)"
                )
            )

        except ValueError as error:
            self.show_error("Macro Calculation", error)

    # =========================================================
    # THEME SUPPORT
    # =========================================================

    def on_theme_change(self, colors):

        self.colors = colors

        # Preserve entered values and calculation results.
        state = {
            "active_tool": self.active_tool,

            "bmi_weight": self.bmi_weight.get(),
            "bmi_height": self.bmi_height.get(),
            "bmi_result": self.bmi_result.cget("text"),

            "bmr_weight": self.bmr_weight.get(),
            "bmr_height": self.bmr_height.get(),
            "bmr_age": self.bmr_age.get(),
            "bmr_sex": self.bmr_sex.get(),
            "activity": self.activity.get(),
            "bmr_result": self.bmr_result.cget("text"),

            "water_weight": self.water_weight.get(),
            "water_factor": self.water_factor.get(),
            "water_result": self.water_result.cget("text"),

            "calories": self.calories_entry.get(),
            "protein": self.protein_percent.get(),
            "carbs": self.carbs_percent.get(),
            "fat": self.fat_percent.get(),
            "macro_result": self.macro_result.cget("text")
        }

        self.create_ui()

        def restore_entry(entry, value):
            entry.delete(0, tk.END)
            entry.insert(0, value)

        restore_entry(self.bmi_weight, state["bmi_weight"])
        restore_entry(self.bmi_height, state["bmi_height"])
        self.bmi_result.configure(text=state["bmi_result"])

        restore_entry(self.bmr_weight, state["bmr_weight"])
        restore_entry(self.bmr_height, state["bmr_height"])
        restore_entry(self.bmr_age, state["bmr_age"])

        self.bmr_sex.set(state["bmr_sex"])
        self.activity.set(state["activity"])
        self.bmr_result.configure(text=state["bmr_result"])

        restore_entry(self.water_weight, state["water_weight"])
        restore_entry(self.water_factor, state["water_factor"])
        self.water_result.configure(text=state["water_result"])

        restore_entry(self.calories_entry, state["calories"])
        restore_entry(self.protein_percent, state["protein"])
        restore_entry(self.carbs_percent, state["carbs"])
        restore_entry(self.fat_percent, state["fat"])
        self.macro_result.configure(text=state["macro_result"])

        self.show_tool(state["active_tool"])

    def close(self):
        pass