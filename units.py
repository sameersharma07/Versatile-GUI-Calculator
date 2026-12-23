
import tkinter as tk
from tkinter import ttk, messagebox


class UnitConverter:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(parent, bg=self.colors["BG"])
        self.category = tk.StringVar(value="Length")
        self.amount = tk.StringVar(value="1")
        self.from_unit = tk.StringVar()
        self.to_unit = tk.StringVar()
        self.result = tk.StringVar(value="Enter a value to convert")

        self.units = {
            "Length": {
                "Millimeter (mm)": 0.001,
                "Centimeter (cm)": 0.01,
                "Meter (m)": 1,
                "Kilometer (km)": 1000,
                "Inch (in)": 0.0254,
                "Foot (ft)": 0.3048,
                "Yard (yd)": 0.9144,
                "Mile (mi)": 1609.344
            },
            "Mass": {
                "Milligram (mg)": 0.000001,
                "Gram (g)": 0.001,
                "Kilogram (kg)": 1,
                "Metric tonne (t)": 1000,
                "Ounce (oz)": 0.028349523125,
                "Pound (lb)": 0.45359237
            },
            "Area": {
                "Square millimeter (mm²)": 0.000001,
                "Square centimeter (cm²)": 0.0001,
                "Square meter (m²)": 1,
                "Square kilometer (km²)": 1000000,
                "Hectare (ha)": 10000,
                "Acre": 4046.8564224,
                "Square foot (ft²)": 0.09290304
            },
            "Volume": {
                "Milliliter (mL)": 0.001,
                "Liter (L)": 1,
                "Cubic meter (m³)": 1000,
                "US gallon": 3.785411784,
                "US cup": 0.2365882365,
                "US fluid ounce": 0.0295735295625
            },
            "Speed": {
                "Meter/second (m/s)": 1,
                "Kilometer/hour (km/h)": 1 / 3.6,
                "Mile/hour (mph)": 0.44704,
                "Knot (kn)": 0.5144444444
            },
            "Time": {
                "Millisecond (ms)": 0.001,
                "Second (s)": 1,
                "Minute (min)": 60,
                "Hour (h)": 3600,
                "Day": 86400,
                "Week": 604800
            },
            "Temperature": {
                "Celsius (°C)": "C",
                "Fahrenheit (°F)": "F",
                "Kelvin (K)": "K"
            }
        }

        self.create_ui()
        self.update_units()

    def create_ui(self):
        c = self.colors

        container = tk.Frame(self.frame, bg=c["BG"])
        container.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            container,
            text="Unit Converter",
            font=("Segoe UI", 21, "bold"),
            bg=c["BG"],
            fg=c["FG"]
        ).pack(anchor="w", pady=(0, 5))

        tk.Label(
            container,
            text="Convert values across common measurement categories.",
            font=("Segoe UI", 10),
            bg=c["BG"],
            fg=c["MUTED"]
        ).pack(anchor="w", pady=(0, 20))

        card = tk.Frame(
            container,
            bg=c["CARD"],
            highlightbackground=c["BORDER"],
            highlightthickness=1
        )
        card.pack(fill="x", anchor="n")

        inner = tk.Frame(card, bg=c["CARD"])
        inner.pack(fill="x", padx=20, pady=20)

        tk.Label(
            inner,
            text="CATEGORY",
            bg=c["CARD"],
            fg=c["MUTED"],
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        self.category_combo = ttk.Combobox(
            inner,
            textvariable=self.category,
            values=list(self.units.keys()),
            state="readonly",
            font=("Segoe UI", 11)
        )
        self.category_combo.pack(fill="x", pady=(5, 18))
        self.category_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.update_units()
        )

        tk.Label(
            inner,
            text="VALUE",
            bg=c["CARD"],
            fg=c["MUTED"],
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        self.amount_entry = tk.Entry(
            inner,
            textvariable=self.amount,
            font=("Segoe UI", 13),
            bg=c["DISPLAY"],
            fg=c["FG"],
            insertbackground=c["FG"],
            relief="flat",
            bd=0
        )
        self.amount_entry.pack(fill="x", ipady=10, pady=(5, 18))

        unit_row = tk.Frame(inner, bg=c["CARD"])
        unit_row.pack(fill="x")

        left = tk.Frame(unit_row, bg=c["CARD"])
        left.pack(side="left", fill="x", expand=True)

        right = tk.Frame(unit_row, bg=c["CARD"])
        right.pack(side="left", fill="x", expand=True, padx=(12, 0))

        tk.Label(
            left,
            text="FROM",
            bg=c["CARD"],
            fg=c["MUTED"],
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        self.from_combo = ttk.Combobox(
            left,
            textvariable=self.from_unit,
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.from_combo.pack(fill="x", pady=(5, 0))

        tk.Label(
            right,
            text="TO",
            bg=c["CARD"],
            fg=c["MUTED"],
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        self.to_combo = ttk.Combobox(
            right,
            textvariable=self.to_unit,
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.to_combo.pack(fill="x", pady=(5, 0))

        controls = tk.Frame(inner, bg=c["CARD"])
        controls.pack(fill="x", pady=(18, 0))

        self.create_button(
            controls, "Convert", self.convert, c["ACCENT"], "#FFFFFF"
        ).pack(side="left", fill="x", expand=True)

        self.create_button(
            controls, "⇄ Swap", self.swap_units, c["BUTTON"], c["FG"]
        ).pack(side="left", fill="x", expand=True, padx=6)

        self.create_button(
            controls, "Clear", self.clear, c["BUTTON"], c["FG"]
        ).pack(side="left", fill="x", expand=True)

        result_card = tk.Frame(
            container,
            bg=c["DISPLAY"],
            highlightbackground=c["BORDER"],
            highlightthickness=1
        )
        result_card.pack(fill="x", pady=(16, 0))

        tk.Label(
            result_card,
            text="CONVERSION RESULT",
            font=("Segoe UI", 9, "bold"),
            bg=c["DISPLAY"],
            fg=c["MUTED"]
        ).pack(anchor="w", padx=18, pady=(15, 5))

        self.result_label = tk.Label(
            result_card,
            textvariable=self.result,
            font=("Segoe UI", 17, "bold"),
            bg=c["DISPLAY"],
            fg=c["ACCENT"],
            wraplength=650,
            justify="left"
        )
        self.result_label.pack(anchor="w", padx=18, pady=(0, 18))

        self.amount_entry.bind("<Return>", lambda event: self.convert())

    def create_button(self, parent, text, command, bg, fg):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=bg,
            fg=fg,
            activebackground=self.colors["HOVER"],
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=12,
            pady=10,
            cursor="hand2"
        )

    def update_units(self):
        category = self.category.get()
        available = list(self.units[category].keys())

        self.from_combo["values"] = available
        self.to_combo["values"] = available

        self.from_unit.set(available[0])
        self.to_unit.set(available[1] if len(available) > 1 else available[0])

        self.result.set("Enter a value to convert")

    def convert_temperature(self, value, source, target):
        # Convert source temperature to Celsius first.
        if source == "C":
            celsius = value
        elif source == "F":
            celsius = (value - 32) * 5 / 9
        else:
            celsius = value - 273.15

        if celsius < -273.15:
            raise ValueError("Temperature is below absolute zero.")

        if target == "C":
            return celsius
        elif target == "F":
            return celsius * 9 / 5 + 32
        else:
            return celsius + 273.15

    def convert(self):
        try:
            value = float(self.amount.get())

            if not value == value or abs(value) == float("inf"):
                raise ValueError("Enter a finite number.")

            category = self.category.get()
            source = self.from_unit.get()
            target = self.to_unit.get()

            if category == "Temperature":
                result = self.convert_temperature(
                    value,
                    self.units[category][source],
                    self.units[category][target]
                )
            else:
                factors = self.units[category]
                result = value * factors[source] / factors[target]

            formatted = f"{result:,.10g}"
            self.result.set(
                f"{self.amount.get()} {source} = {formatted} {target}"
            )

        except ValueError as error:
            messagebox.showerror("Conversion Error", str(error))

    def swap_units(self):
        source = self.from_unit.get()
        target = self.to_unit.get()

        self.from_unit.set(target)
        self.to_unit.set(source)

        self.convert()

    def clear(self):
        self.amount.set("")
        self.result.set("Enter a value to convert")
        self.amount_entry.focus_set()

    def on_theme_change(self, colors):
        self.colors = colors

        for widget in self.frame.winfo_children():
            widget.destroy()

        self.create_ui()
        self.update_units()
