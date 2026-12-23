
import tkinter as tk
from tkinter import ttk, messagebox
import calendar
from datetime import date, datetime, timedelta


class AgeDateCalculator:

    DATE_FORMAT = "%d-%m-%Y"

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.active_tool = "Age"
        self.calendar_view_month = date.today().replace(day=1)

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
            padx=15,
            pady=(13, 9)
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
            ipady=7,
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
            padx=12,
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

    def show_error(self, title, error):
        messagebox.showerror(
            title,
            str(error),
            parent=self.frame
        )

    # =========================================================
    # DATE HELPERS
    # =========================================================

    def parse_date(self, entry, name):
        value = entry.get().strip()

        try:
            return datetime.strptime(
                value,
                self.DATE_FORMAT
            ).date()

        except ValueError:
            raise ValueError(
                f"Enter a valid {name} in DD-MM-YYYY format."
            )

    @staticmethod
    def format_date(value):
        return value.strftime("%d-%m-%Y")

    @staticmethod
    def add_years(value, years):

        target_year = value.year + years

        if not 1 <= target_year <= 9999:
            raise OverflowError

        day = min(
            value.day,
            calendar.monthrange(
                target_year,
                value.month
            )[1]
        )

        return date(
            target_year,
            value.month,
            day
        )

    @staticmethod
    def add_months(value, months):

        total_months = (
            value.year * 12
            + value.month - 1
            + months
        )

        year, month_index = divmod(
            total_months,
            12
        )

        month = month_index + 1

        if not 1 <= year <= 9999:
            raise OverflowError

        day = min(
            value.day,
            calendar.monthrange(
                year,
                month
            )[1]
        )

        return date(
            year,
            month,
            day
        )

    # =========================================================
    # MAIN UI
    # =========================================================

    def create_ui(self):

        for widget in self.frame.winfo_children():
            widget.destroy()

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
            "Age & Date Calculator",
            18,
            True,
            bg_key="WORKSPACE"
        ).pack(anchor="w")

        self.make_label(
            header,
            "Calculate ages, date intervals and calendar dates.",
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

        for name in (
            "Age",
            "Date Difference",
            "Add / Subtract",
            "Calendar"
        ):

            button = tk.Button(
                self.toolbar,
                text=name,
                command=lambda n=name: self.show_tool(n),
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

            self.tool_buttons[name] = button

        self.content = tk.Frame(
            self.frame,
            bg=self.color("WORKSPACE")
        )
        self.content.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 16)
        )

        self.panels = {}

        self.create_age_panel()
        self.create_difference_panel()
        self.create_add_panel()
        self.create_calendar_panel()

        self.show_tool(self.active_tool)

    # =========================================================
    # NAVIGATION AND CARD LAYOUT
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

    def create_body(self, parent):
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
    # AGE CALCULATOR
    # =========================================================

    def create_age_panel(self):

        inputs, results = self.create_two_column_panel(
            "Age",
            "Date of Birth",
            "Age Information"
        )

        body = self.create_body(inputs)
        result_body = self.create_body(results)

        self.make_label(
            body,
            "Date of birth (DD-MM-YYYY)",
            bold=True
        ).pack(anchor="w")

        self.dob_entry = self.make_entry(
            body,
            "03-03-2003"
        )

        self.make_label(
            body,
            "Calculate age as of (DD-MM-YYYY)",
            bold=True
        ).pack(anchor="w")

        self.age_asof_entry = self.make_entry(
            body,
            date.today().strftime("%d-%m-%Y")
        )

        self.make_button(
            body,
            "Calculate Age",
            self.calculate_age,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.age_result = self.make_result(result_body)
        self.age_result.pack(
            fill="both",
            expand=True
        )

    def calculate_age(self):

        try:
            dob = self.parse_date(
                self.dob_entry,
                "date of birth"
            )

            as_of = self.parse_date(
                self.age_asof_entry,
                "calculation date"
            )

            if dob > as_of:
                raise ValueError(
                    "Date of birth cannot be after the calculation date."
                )

            years = as_of.year - dob.year

            anniversary = self.add_years(
                dob,
                years
            )

            if anniversary > as_of:
                years -= 1

            anniversary = self.add_years(
                dob,
                years
            )

            months = 0

            while months < 11:

                next_anniversary = self.add_months(
                    anniversary,
                    months + 1
                )

                if next_anniversary > as_of:
                    break

                months += 1

            month_date = self.add_months(
                anniversary,
                months
            )

            days = (as_of - month_date).days
            total_days = (as_of - dob).days

            # Determine next birthday.
            next_birthday = self.add_years(
                dob,
                as_of.year - dob.year
            )

            if next_birthday < as_of:
                next_birthday = self.add_years(
                    next_birthday,
                    1
                )

            days_until = (
                next_birthday - as_of
            ).days

            if days_until == 0:
                birthday_message = "Today is the birthday!"
            else:
                birthday_message = (
                    f"Days until birthday: {days_until}"
                )

            self.age_result.configure(
                text=(
                    f"AGE\n"
                    f"{years} years, {months} months, {days} days\n\n"
                    f"Total days lived: {total_days:,}\n"
                    f"Birth weekday: {dob.strftime('%A')}\n\n"
                    f"Next birthday: "
                    f"{self.format_date(next_birthday)}\n"
                    f"{birthday_message}"
                )
            )

        except (ValueError, OverflowError) as error:
            self.show_error("Age Calculation", error)

    # =========================================================
    # DATE DIFFERENCE
    # =========================================================

    def create_difference_panel(self):

        inputs, results = self.create_two_column_panel(
            "Date Difference",
            "Date Range",
            "Difference"
        )

        body = self.create_body(inputs)
        result_body = self.create_body(results)

        self.make_label(
            body,
            "Start date (DD-MM-YYYY)",
            bold=True
        ).pack(anchor="w")

        self.diff_start = self.make_entry(
            body,
            date.today().strftime("%d-%m-%Y")
        )

        self.make_label(
            body,
            "End date (DD-MM-YYYY)",
            bold=True
        ).pack(anchor="w")

        self.diff_end = self.make_entry(
            body,
            date.today().strftime("%d-%m-%Y")
        )

        self.make_button(
            body,
            "Calculate Difference",
            self.calculate_difference,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.diff_result = self.make_result(result_body)
        self.diff_result.pack(
            fill="both",
            expand=True
        )

    def calculate_difference(self):

        try:
            start = self.parse_date(
                self.diff_start,
                "start date"
            )

            end = self.parse_date(
                self.diff_end,
                "end date"
            )

            first, last = sorted((start, end))

            difference = (last - first).days

            weeks, remaining_days = divmod(
                difference,
                7
            )

            # Count weekdays in [first, last).
            full_weeks, extra_days = divmod(
                difference,
                7
            )

            weekdays = full_weeks * 5

            for offset in range(extra_days):
                weekday = (
                    first.weekday() + offset
                ) % 7

                if weekday < 5:
                    weekdays += 1

            inclusive_days = difference + 1

            self.diff_result.configure(
                text=(
                    f"TOTAL DIFFERENCE\n"
                    f"{difference:,} days\n\n"
                    f"Weeks: {weeks}\n"
                    f"Remaining days: {remaining_days}\n"
                    f"Weekdays (Mon–Fri): {weekdays}\n"
                    f"Inclusive calendar days: {inclusive_days}\n\n"
                    f"Start: {self.format_date(first)}\n"
                    f"End: {self.format_date(last)}\n\n"
                    f"Weekday count excludes the end date."
                )
            )

        except ValueError as error:
            self.show_error("Date Difference", error)

    # =========================================================
    # ADD / SUBTRACT DATES
    # =========================================================

    def create_add_panel(self):

        inputs, results = self.create_two_column_panel(
            "Add / Subtract",
            "Date Operation",
            "Calculated Date"
        )

        body = self.create_body(inputs)
        result_body = self.create_body(results)

        self.make_label(
            body,
            "Starting date (DD-MM-YYYY)",
            bold=True
        ).pack(anchor="w")

        self.add_base = self.make_entry(
            body,
            date.today().strftime("%d-%m-%Y")
        )

        self.make_label(
            body,
            "Operation",
            bold=True
        ).pack(anchor="w")

        self.add_operation = tk.StringVar(value="Add")

        self.operation_box = ttk.Combobox(
            body,
            textvariable=self.add_operation,
            values=["Add", "Subtract"],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.operation_box.pack(
            fill="x",
            pady=(5, 10),
            ipady=3
        )

        self.make_label(
            body,
            "Amount",
            bold=True
        ).pack(anchor="w")

        self.add_amount = self.make_entry(
            body,
            "30"
        )

        self.make_label(
            body,
            "Unit",
            bold=True
        ).pack(anchor="w")

        self.add_unit = tk.StringVar(value="Days")

        self.unit_box = ttk.Combobox(
            body,
            textvariable=self.add_unit,
            values=[
                "Days",
                "Weeks",
                "Months",
                "Years"
            ],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.unit_box.pack(
            fill="x",
            pady=(5, 10),
            ipady=3
        )

        self.make_button(
            body,
            "Calculate Date",
            self.calculate_add,
            accent=True
        ).pack(
            fill="x",
            pady=(12, 5)
        )

        self.add_result = self.make_result(result_body)
        self.add_result.pack(
            fill="both",
            expand=True
        )

    def calculate_add(self):

        try:
            base = self.parse_date(
                self.add_base,
                "starting date"
            )

            raw_amount = self.add_amount.get().strip()

            amount = int(raw_amount)

            if abs(amount) > 1000000:
                raise ValueError(
                    "Amount is too large."
                )

            signed_amount = (
                -amount
                if self.add_operation.get() == "Subtract"
                else amount
            )

            unit = self.add_unit.get()

            if unit == "Days":
                result = base + timedelta(
                    days=signed_amount
                )

            elif unit == "Weeks":
                result = base + timedelta(
                    weeks=signed_amount
                )

            elif unit == "Months":
                result = self.add_months(
                    base,
                    signed_amount
                )

            elif unit == "Years":
                result = self.add_years(
                    base,
                    signed_amount
                )

            else:
                raise ValueError(
                    "Select a valid unit."
                )

            self.add_result.configure(
                text=(
                    f"ORIGINAL DATE\n"
                    f"{self.format_date(base)}\n\n"
                    f"Operation: {self.add_operation.get()}\n"
                    f"Amount: {abs(signed_amount)} {unit}\n\n"
                    f"RESULT\n"
                    f"{self.format_date(result)}\n"
                    f"Weekday: {result.strftime('%A')}"
                )
            )

        except (ValueError, OverflowError) as error:
            self.show_error("Date Calculation", error)

    # =========================================================
    # CALENDAR
    # =========================================================

    def create_calendar_panel(self):

        panel = tk.Frame(
            self.content,
            bg=self.color("WORKSPACE")
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=2)
        panel.grid_rowconfigure(0, weight=1)

        self.panels["Calendar"] = panel

        controls = self.make_card(
            panel,
            "Calendar Settings"
        )
        controls.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 7)
        )

        calendar_card = self.make_card(
            panel,
            "Monthly Calendar"
        )
        calendar_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(7, 0)
        )

        control_body = self.create_body(controls)

        self.make_label(
            control_body,
            "Month",
            bold=True
        ).pack(anchor="w")

        self.calendar_month = tk.IntVar(
            value=self.calendar_view_month.month
        )

        self.month_box = ttk.Combobox(
            control_body,
            textvariable=self.calendar_month,
            values=list(range(1, 13)),
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.month_box.pack(
            fill="x",
            pady=(5, 10),
            ipady=3
        )

        self.make_label(
            control_body,
            "Year",
            bold=True
        ).pack(anchor="w")

        self.year_entry = self.make_entry(
            control_body,
            str(self.calendar_view_month.year)
        )

        self.make_button(
            control_body,
            "Show Calendar",
            self.render_calendar,
            accent=True
        ).pack(
            fill="x",
            pady=(5, 10)
        )

        self.calendar_result = self.make_result(control_body)
        self.calendar_result.pack(
            fill="both",
            expand=True,
            pady=(5, 0)
        )

        self.calendar_display = tk.Frame(
            calendar_card,
            bg=self.color("CARD")
        )
        self.calendar_display.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 12)
        )

        self.render_calendar()

    def change_calendar_month(self, offset):

        try:
            current = self.calendar_view_month

            self.calendar_view_month = self.add_months(
                current,
                offset
            )

            self.calendar_month.set(
                self.calendar_view_month.month
            )

            self.year_entry.delete(0, tk.END)
            self.year_entry.insert(
                0,
                str(self.calendar_view_month.year)
            )

            self.render_calendar()

        except OverflowError:
            self.show_error(
                "Calendar",
                "The calendar year is outside the supported range."
            )

    def render_calendar(self):

        try:
            month = int(self.calendar_month.get())

            year = int(
                self.year_entry.get().strip()
            )

            if not 1 <= month <= 12:
                raise ValueError("Invalid month.")

            if not 1 <= year <= 9999:
                raise ValueError(
                    "Year must be between 1 and 9999."
                )

            self.calendar_view_month = date(
                year,
                month,
                1
            )

            for widget in self.calendar_display.winfo_children():
                widget.destroy()

            # Calendar header
            navigation = tk.Frame(
                self.calendar_display,
                bg=self.color("CARD")
            )
            navigation.pack(
                fill="x",
                pady=(4, 8)
            )

            tk.Button(
                navigation,
                text="‹",
                command=lambda: self.change_calendar_month(-1),
                font=("Segoe UI", 16, "bold"),
                bg=self.color("BUTTON"),
                fg=self.color("FG"),
                activebackground=self.color("HOVER"),
                relief="flat",
                bd=0,
                width=3,
                cursor="hand2"
            ).pack(side="left")

            tk.Label(
                navigation,
                text=f"{calendar.month_name[month]} {year}",
                font=("Segoe UI", 13, "bold"),
                bg=self.color("CARD"),
                fg=self.color("ACCENT")
            ).pack(
                side="left",
                expand=True
            )

            tk.Button(
                navigation,
                text="›",
                command=lambda: self.change_calendar_month(1),
                font=("Segoe UI", 16, "bold"),
                bg=self.color("BUTTON"),
                fg=self.color("FG"),
                activebackground=self.color("HOVER"),
                relief="flat",
                bd=0,
                width=3,
                cursor="hand2"
            ).pack(side="right")

            grid = tk.Frame(
                self.calendar_display,
                bg=self.color("CARD")
            )
            grid.pack(
                anchor="center",
                expand=True
            )

            headers = [
                "Mon", "Tue", "Wed",
                "Thu", "Fri", "Sat", "Sun"
            ]

            for col, day_name in enumerate(headers):

                tk.Label(
                    grid,
                    text=day_name,
                    width=5,
                    font=("Segoe UI", 8, "bold"),
                    bg=self.color("CARD"),
                    fg=self.color("FG")
                ).grid(
                    row=0,
                    column=col,
                    padx=2,
                    pady=3
                )

            month_data = calendar.monthcalendar(
                year,
                month
            )

            today = date.today()

            for row_index, week in enumerate(
                month_data,
                start=1
            ):

                for col_index, day in enumerate(week):

                    is_today = (
                        day != 0
                        and year == today.year
                        and month == today.month
                        and day == today.day
                    )

                    if day == 0:
                        background = self.color("CARD")
                        foreground = self.color("MUTED")
                        text = ""
                    elif is_today:
                        background = self.color("SELECTED")
                        foreground = "#FFFFFF"
                        text = str(day)
                    else:
                        background = self.color("DISPLAY")
                        foreground = self.color("FG")
                        text = str(day)

                    tk.Label(
                        grid,
                        text=text,
                        width=5,
                        pady=7,
                        bg=background,
                        fg=foreground,
                        font=("Segoe UI", 9, "bold" if is_today else "normal")
                    ).grid(
                        row=row_index,
                        column=col_index,
                        padx=2,
                        pady=2
                    )

            first_weekday, days_in_month = calendar.monthrange(
                year,
                month
            )

            self.calendar_result.configure(
                text=(
                    f"Days in month: {days_in_month}\n"
                    f"First weekday: "
                    f"{calendar.day_name[first_weekday]}\n"
                    f"Leap year: "
                    f"{'Yes' if calendar.isleap(year) else 'No'}"
                )
            )

        except ValueError as error:
            self.show_error("Calendar", error)

    # =========================================================
    # THEME SUPPORT
    # =========================================================

    def on_theme_change(self, colors):

        self.colors = colors

        state = {
            "active_tool": self.active_tool,

            "dob": self.dob_entry.get(),
            "age_asof": self.age_asof_entry.get(),
            "age_result": self.age_result.cget("text"),

            "diff_start": self.diff_start.get(),
            "diff_end": self.diff_end.get(),
            "diff_result": self.diff_result.cget("text"),

            "add_base": self.add_base.get(),
            "add_operation": self.add_operation.get(),
            "add_amount": self.add_amount.get(),
            "add_unit": self.add_unit.get(),
            "add_result": self.add_result.cget("text"),

            "calendar_month": self.calendar_month.get(),
            "calendar_year": self.year_entry.get(),
            "calendar_result": self.calendar_result.cget("text")
        }

        self.create_ui()

        def restore(entry, value):
            entry.delete(0, tk.END)
            entry.insert(0, value)

        restore(self.dob_entry, state["dob"])
        restore(self.age_asof_entry, state["age_asof"])
        self.age_result.configure(text=state["age_result"])

        restore(self.diff_start, state["diff_start"])
        restore(self.diff_end, state["diff_end"])
        self.diff_result.configure(text=state["diff_result"])

        restore(self.add_base, state["add_base"])
        restore(self.add_amount, state["add_amount"])

        self.add_operation.set(state["add_operation"])
        self.add_unit.set(state["add_unit"])
        self.add_result.configure(text=state["add_result"])

        self.calendar_month.set(state["calendar_month"])
        restore(self.year_entry, state["calendar_year"])

        self.calendar_result.configure(
            text=state["calendar_result"]
        )

        self.render_calendar()
        self.show_tool(state["active_tool"])

    def close(self):
        pass
