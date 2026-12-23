
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import json
import os
import time


class NotificationManager:

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.active = True
        self.active_tool = "Timer"

        self.data_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "alarms.json"
        )

        self.alarms = self.load_alarms()

        # Timer state
        self.timer_running = False
        self.timer_remaining = 0.0
        self.timer_end_time = None
        self.timer_after_id = None

        # Stopwatch state
        self.stopwatch_running = False
        self.stopwatch_start = None
        self.stopwatch_elapsed = 0.0
        self.stopwatch_after_id = None
        self.laps = []

        # Alarm state
        self.alarm_after_id = None

        # Stores alarm ID + date, allowing repeating alarms
        # to trigger again on later scheduled dates.
        self.triggered_alarms = set()

        self.create_ui()

        self.update_timer_display()
        self.update_stopwatch_display()
        self.check_alarms()

    # =====================================================
    # STORAGE
    # =====================================================

    def load_alarms(self):

        try:

            with open(
                self.data_file,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            if not isinstance(data, list):
                return []

            valid_alarms = []

            for alarm in data:

                if not isinstance(alarm, dict):
                    continue

                try:

                    alarm_id = str(alarm["id"])

                    alarm_name = str(
                        alarm.get("name", "Reminder")
                    )

                    alarm_date = datetime.strptime(
                        alarm["date"],
                        "%d-%m-%Y"
                    )

                    alarm_time = datetime.strptime(
                        alarm["time"],
                        "%H:%M"
                    )

                    repeat = alarm.get(
                        "repeat",
                        "Once"
                    )

                    if repeat not in (
                        "Once",
                        "Daily",
                        "Weekdays",
                        "Weekly"
                    ):

                        repeat = "Once"

                    valid_alarms.append({
                        "id": alarm_id,
                        "name": alarm_name,
                        "date": alarm_date.strftime("%d-%m-%Y"),
                        "time": alarm_time.strftime("%H:%M"),
                        "repeat": repeat,
                        "enabled": bool(
                            alarm.get("enabled", True)
                        )
                    })

                except (
                    ValueError,
                    KeyError,
                    TypeError
                ):
                    continue

            return valid_alarms

        except (
            OSError,
            json.JSONDecodeError
        ):
            return []

    def save_alarms(self):

        temporary = self.data_file + ".tmp"

        try:

            with open(
                temporary,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.alarms,
                    file,
                    indent=4
                )

            os.replace(
                temporary,
                self.data_file
            )

        except OSError as error:

            try:

                if os.path.exists(temporary):
                    os.remove(temporary)

            except OSError:
                pass

            messagebox.showerror(
                "Storage error",
                f"Could not save alarms:\n{error}",
                parent=self.frame
            )

    # =====================================================
    # UI HELPERS
    # =====================================================

    def make_card(self, parent, title):

        card = tk.Frame(
            parent,
            bg=self.colors["CARD"],
            padx=12,
            pady=10
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["CARD"],
            fg=self.colors["FG"]
        ).pack(
            anchor="w",
            pady=(0, 8)
        )

        return card

    def make_label(self, parent, text):

        tk.Label(
            parent,
            text=text,
            bg=self.colors["CARD"],
            fg=self.colors["FG"],
            font=("Segoe UI", 9)
        ).pack(
            anchor="w",
            pady=(5, 2)
        )

    def make_entry(self, parent, default=""):

        entry = tk.Entry(
            parent,
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            insertbackground=self.colors["FG"],
            relief="flat",
            font=("Segoe UI", 10)
        )

        entry.pack(
            fill="x",
            ipady=5,
            pady=4
        )

        if default:
            entry.insert(0, default)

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
            padx=12,
            pady=7,
            cursor="hand2",
            font=("Segoe UI", 9)
        )

    def make_result(self, parent):

        result = tk.Label(
            parent,
            text="",
            bg=self.colors["DISPLAY"],
            fg=self.colors["ACCENT"],
            justify="center",
            anchor="center",
            padx=10,
            pady=12,
            font=("Consolas", 20, "bold")
        )

        result.pack(
            fill="x",
            pady=8
        )

        return result

    @staticmethod
    def format_duration(seconds):

        seconds = max(
            0,
            int(seconds)
        )

        hours, remainder = divmod(
            seconds,
            3600
        )

        minutes, seconds = divmod(
            remainder,
            60
        )

        return (
            f"{hours:02d}:"
            f"{minutes:02d}:"
            f"{seconds:02d}"
        )

    @staticmethod
    def format_stopwatch(seconds):

        seconds = max(
            0.0,
            seconds
        )

        hours = int(seconds // 3600)

        minutes = int(
            (seconds % 3600) // 60
        )

        remaining_seconds = seconds % 60

        return (
            f"{hours:02d}:"
            f"{minutes:02d}:"
            f"{remaining_seconds:05.2f}"
        )

    # =====================================================
    # MAIN UI
    # =====================================================

    def create_ui(self):

        c = self.colors

        self.heading = tk.Label(
            self.frame,
            text="Notifications & Time Tools",
            font=("Segoe UI", 18, "bold"),
            bg=c["WORKSPACE"],
            fg=c["FG"]
        )

        self.heading.pack(
            anchor="w",
            padx=16,
            pady=(12, 8)
        )

        # Sub-tool navigation

        self.toolbar = tk.Frame(
            self.frame,
            bg=c["WORKSPACE"]
        )

        self.toolbar.pack(
            fill="x",
            padx=16,
            pady=6
        )

        self.tool_buttons = {}

        for name in (
            "Timer",
            "Stopwatch",
            "Alarms"
        ):

            button = self.make_button(
                self.toolbar,
                name,
                lambda n=name: self.show_tool(n)
            )

            button.pack(
                side="left",
                expand=True,
                fill="x",
                padx=3
            )

            self.tool_buttons[name] = button

        self.content = tk.Frame(
            self.frame,
            bg=c["WORKSPACE"]
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=8
        )

        self.panels = {}

        self.create_timer_panel()
        self.create_stopwatch_panel()
        self.create_alarm_panel()

        self.show_tool(self.active_tool)

    # =====================================================
    # NAVIGATION
    # =====================================================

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
                    bg=self.colors["BUTTON"],
                    fg=self.colors["FG"],
                    activebackground=self.colors["HOVER"],
                    activeforeground=self.colors["FG"],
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
            bg=self.colors["WORKSPACE"]
        )

        panel.grid_columnconfigure(
            0,
            weight=1
        )

        panel.grid_columnconfigure(
            1,
            weight=1
        )

        inputs = self.make_card(
            panel,
            input_title
        )

        inputs.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 5)
        )

        results = self.make_card(
            panel,
            result_title
        )

        results.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(5, 0)
        )

        self.panels[name] = panel

        return inputs, results

    # =====================================================
    # TIMER
    # =====================================================

    def create_timer_panel(self):

        inputs, results = self.create_two_column_panel(
            "Timer",
            "Countdown settings",
            "Timer"
        )

        self.timer_hours = self.make_entry(
            inputs,
            "0"
        )

        self.make_label(
            inputs,
            "Hours"
        )

        self.timer_minutes = self.make_entry(
            inputs,
            "5"
        )

        self.make_label(
            inputs,
            "Minutes"
        )

        self.timer_seconds = self.make_entry(
            inputs,
            "0"
        )

        self.make_label(
            inputs,
            "Seconds"
        )

        self.timer_display = self.make_result(results)

        self.timer_status = tk.Label(
            results,
            text="Ready",
            bg=self.colors["CARD"],
            fg=self.colors["MUTED"],
            font=("Segoe UI", 9)
        )

        self.timer_status.pack(
            pady=5
        )

        controls = tk.Frame(
            results,
            bg=self.colors["CARD"]
        )

        controls.pack(
            fill="x",
            pady=5
        )

        for label, command in (
            ("Start", self.start_timer),
            ("Pause", self.pause_timer),
            ("Reset", self.reset_timer)
        ):

            self.make_button(
                controls,
                label,
                command
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=2
            )

    def start_timer(self):

        if self.timer_running:
            return

        if self.timer_remaining <= 0:

            try:

                hours = int(
                    self.timer_hours.get().strip()
                )

                minutes = int(
                    self.timer_minutes.get().strip()
                )

                seconds = int(
                    self.timer_seconds.get().strip()
                )

                if min(
                    hours,
                    minutes,
                    seconds
                ) < 0:

                    raise ValueError

                total = (
                    hours * 3600
                    + minutes * 60
                    + seconds
                )

                if total <= 0:
                    raise ValueError

                self.timer_remaining = float(total)

            except ValueError:

                messagebox.showerror(
                    "Timer",
                    "Enter valid non-negative hours, minutes and seconds. "
                    "The total must be greater than zero.",
                    parent=self.frame
                )

                return

        self.timer_running = True

        self.timer_end_time = (
            time.monotonic()
            + self.timer_remaining
        )

        self.timer_status.configure(
            text="Running"
        )

        self.update_timer_display()

    def pause_timer(self):

        if not self.timer_running:
            return

        self.timer_remaining = max(
            0.0,
            self.timer_end_time - time.monotonic()
        )

        self.timer_running = False
        self.timer_end_time = None

        self.cancel_callback(
            "timer_after_id"
        )

        self.timer_status.configure(
            text="Paused"
        )

        self.timer_display.configure(
            text=self.format_duration(
                self.timer_remaining
            )
        )

    def reset_timer(self):

        self.timer_running = False
        self.timer_remaining = 0.0
        self.timer_end_time = None

        self.cancel_callback(
            "timer_after_id"
        )

        self.timer_display.configure(
            text="00:00:00"
        )

        self.timer_status.configure(
            text="Ready"
        )

    def update_timer_display(self):

        if not self.active:
            return

        if self.timer_running:

            self.timer_remaining = max(
                0.0,
                self.timer_end_time - time.monotonic()
            )

            if self.timer_remaining <= 0:

                self.timer_running = False
                self.timer_remaining = 0.0
                self.timer_end_time = None
                self.timer_after_id = None

                self.timer_display.configure(
                    text="00:00:00"
                )

                self.timer_status.configure(
                    text="Timer completed!"
                )

                self.frame.bell()

                messagebox.showinfo(
                    "Timer complete",
                    "Your countdown has finished.",
                    parent=self.frame
                )

                return

            self.timer_display.configure(
                text=self.format_duration(
                    self.timer_remaining
                )
            )

            self.timer_after_id = self.frame.after(
                200,
                self.update_timer_display
            )

        else:

            self.timer_display.configure(
                text=self.format_duration(
                    self.timer_remaining
                )
            )

            self.timer_after_id = None

    # =====================================================
    # STOPWATCH
    # =====================================================

    def create_stopwatch_panel(self):

        inputs, results = self.create_two_column_panel(
            "Stopwatch",
            "Stopwatch controls",
            "Elapsed time"
        )

        self.stopwatch_display = self.make_result(results)

        self.stopwatch_display.configure(
            text="00:00:00.00",
            font=("Consolas", 22, "bold")
        )

        controls = tk.Frame(
            inputs,
            bg=self.colors["CARD"]
        )

        controls.pack(
            fill="x",
            pady=5
        )

        for label, command in (
            ("Start", self.start_stopwatch),
            ("Pause", self.pause_stopwatch),
            ("Reset", self.reset_stopwatch)
        ):

            self.make_button(
                controls,
                label,
                command
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=2
            )

        self.make_button(
            inputs,
            "Record lap",
            self.record_lap
        ).pack(
            fill="x",
            pady=5
        )

        self.lap_label = tk.Label(
            results,
            text="Lap history",
            bg=self.colors["CARD"],
            fg=self.colors["FG"],
            font=("Segoe UI", 10, "bold")
        )

        self.lap_label.pack(
            anchor="w",
            pady=(10, 3)
        )

        self.lap_list = tk.Listbox(
            results,
            height=7,
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            selectbackground=self.colors["SELECTED"],
            relief="flat",
            font=("Consolas", 9)
        )

        self.lap_list.pack(
            fill="both",
            expand=True
        )

    def stopwatch_elapsed_now(self):

        if self.stopwatch_running:

            return (
                self.stopwatch_elapsed
                + time.monotonic()
                - self.stopwatch_start
            )

        return self.stopwatch_elapsed

    def start_stopwatch(self):

        if self.stopwatch_running:
            return

        self.stopwatch_running = True
        self.stopwatch_start = time.monotonic()

        self.update_stopwatch_display()

    def pause_stopwatch(self):

        if not self.stopwatch_running:
            return

        self.stopwatch_elapsed = (
            self.stopwatch_elapsed_now()
        )

        self.stopwatch_running = False
        self.stopwatch_start = None

        self.cancel_callback(
            "stopwatch_after_id"
        )

        self.update_stopwatch_display()

    def reset_stopwatch(self):

        self.stopwatch_running = False
        self.stopwatch_start = None
        self.stopwatch_elapsed = 0.0

        self.cancel_callback(
            "stopwatch_after_id"
        )

        self.laps.clear()

        self.lap_list.delete(
            0,
            tk.END
        )

        self.stopwatch_display.configure(
            text="00:00:00.00"
        )

    def update_stopwatch_display(self):

        if not self.active:
            return

        elapsed = self.stopwatch_elapsed_now()

        self.stopwatch_display.configure(
            text=self.format_stopwatch(elapsed)
        )

        if self.stopwatch_running:

            self.stopwatch_after_id = self.frame.after(
                30,
                self.update_stopwatch_display
            )

        else:

            self.stopwatch_after_id = None

    def record_lap(self):

        if not self.stopwatch_running:

            messagebox.showwarning(
                "Stopwatch",
                "Start the stopwatch before recording a lap.",
                parent=self.frame
            )

            return

        elapsed = self.stopwatch_elapsed_now()

        previous = (
            self.laps[-1]
            if self.laps
            else 0.0
        )

        lap_time = elapsed - previous

        self.laps.append(elapsed)

        self.lap_list.insert(
            tk.END,
            (
                f"Lap {len(self.laps):02d}  "
                f"{self.format_stopwatch(lap_time)}  "
                f"(Total: {self.format_stopwatch(elapsed)})"
            )
        )

        self.lap_list.see(tk.END)

    # =====================================================
    # ALARMS
    # =====================================================

    def create_alarm_panel(self):

        panel = tk.Frame(
            self.content,
            bg=self.colors["WORKSPACE"]
        )

        panel.grid_columnconfigure(
            0,
            weight=1
        )

        panel.grid_columnconfigure(
            1,
            weight=2
        )

        self.panels["Alarms"] = panel

        inputs = self.make_card(
            panel,
            "Create alarm"
        )

        inputs.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 5)
        )

        listing = self.make_card(
            panel,
            "Saved alarms"
        )

        listing.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(5, 0)
        )

        self.alarm_name = self.make_entry(
            inputs,
            "Reminder"
        )

        self.make_label(
            inputs,
            "Alarm name"
        )

        self.alarm_date = self.make_entry(
            inputs,
            date.today().strftime("%d-%m-%Y")
        )

        self.make_label(
            inputs,
            "Date (DD-MM-YYYY)"
        )

        self.alarm_time = self.make_entry(
            inputs,
            "09:00"
        )

        self.make_label(
            inputs,
            "Time (HH:MM, 24-hour)"
        )

        self.alarm_repeat = tk.StringVar(
            value="Once"
        )

        self.make_label(
            inputs,
            "Repeat"
        )

        self.repeat_box = ttk.Combobox(
            inputs,
            textvariable=self.alarm_repeat,
            values=[
                "Once",
                "Daily",
                "Weekdays",
                "Weekly"
            ],
            state="readonly"
        )

        self.repeat_box.pack(
            fill="x",
            pady=4
        )

        self.make_button(
            inputs,
            "Add alarm",
            self.add_alarm
        ).pack(
            fill="x",
            pady=6
        )

        self.alarm_list = tk.Listbox(
            listing,
            height=10,
            bg=self.colors["DISPLAY"],
            fg=self.colors["FG"],
            selectbackground=self.colors["SELECTED"],
            relief="flat",
            font=("Segoe UI", 9),
            activestyle="none"
        )

        self.alarm_list.pack(
            fill="both",
            expand=True,
            pady=5
        )

        actions = tk.Frame(
            listing,
            bg=self.colors["CARD"]
        )

        actions.pack(
            fill="x",
            pady=4
        )

        self.make_button(
            actions,
            "Enable / Disable",
            self.toggle_alarm
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=2
        )

        self.make_button(
            actions,
            "Delete",
            self.delete_alarm
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=2
        )

        self.refresh_alarm_list()

    def add_alarm(self):

        try:

            name = self.alarm_name.get().strip()

            if not name:
                name = "Reminder"

            alarm_date = self.alarm_date.get().strip()
            alarm_time = self.alarm_time.get().strip()

            scheduled = datetime.strptime(
                f"{alarm_date} {alarm_time}",
                "%d-%m-%Y %H:%M"
            )

            if scheduled <= datetime.now():

                raise ValueError(
                    "Alarm must be scheduled in the future."
                )

            repeat = self.alarm_repeat.get()

            if repeat not in (
                "Once",
                "Daily",
                "Weekdays",
                "Weekly"
            ):

                raise ValueError(
                    "Invalid repeat option."
                )

            alarm = {
                "id": str(time.time_ns()),
                "name": name,
                "date": alarm_date,
                "time": alarm_time,
                "repeat": repeat,
                "enabled": True
            }

            self.alarms.append(alarm)

            self.save_alarms()
            self.refresh_alarm_list()

            self.alarm_name.delete(
                0,
                tk.END
            )

            self.alarm_name.insert(
                0,
                "Reminder"
            )

            messagebox.showinfo(
                "Alarm created",
                "Your alarm has been saved.",
                parent=self.frame
            )

        except ValueError as error:

            messagebox.showerror(
                "Alarm",
                str(error),
                parent=self.frame
            )

    def refresh_alarm_list(self):

        self.alarm_list.delete(
            0,
            tk.END
        )

        for alarm in self.alarms:

            status = (
                "ON"
                if alarm.get("enabled", True)
                else "OFF"
            )

            text = (
                f"[{status}] "
                f"{alarm.get('date', '')} "
                f"{alarm.get('time', '')}  "
                f"{alarm.get('name', 'Reminder')}  "
                f"({alarm.get('repeat', 'Once')})"
            )

            self.alarm_list.insert(
                tk.END,
                text
            )

    def selected_alarm_index(self):

        selection = self.alarm_list.curselection()

        if not selection:

            messagebox.showwarning(
                "Alarm",
                "Select an alarm first.",
                parent=self.frame
            )

            return None

        return selection[0]

    def toggle_alarm(self):

        index = self.selected_alarm_index()

        if index is None:
            return

        alarm = self.alarms[index]

        alarm["enabled"] = not alarm.get(
            "enabled",
            True
        )

        if not alarm["enabled"]:

            alarm_id = alarm.get("id")

            self.triggered_alarms = {
                key for key in self.triggered_alarms
                if key[0] != alarm_id
            }

        self.save_alarms()
        self.refresh_alarm_list()

    def delete_alarm(self):

        index = self.selected_alarm_index()

        if index is None:
            return

        alarm = self.alarms.pop(index)

        alarm_id = alarm.get("id")

        self.triggered_alarms = {
            key for key in self.triggered_alarms
            if key[0] != alarm_id
        }

        self.save_alarms()
        self.refresh_alarm_list()

    # =====================================================
    # ALARM SCHEDULER
    # =====================================================

    def check_alarms(self):

        if not self.active:
            return

        now = datetime.now()
        today = now.date()

        for alarm in self.alarms:

            if not alarm.get("enabled", True):
                continue

            alarm_id = alarm.get("id")

            repeat = alarm.get(
                "repeat",
                "Once"
            )

            try:

                alarm_date = datetime.strptime(
                    alarm["date"],
                    "%d-%m-%Y"
                ).date()

                alarm_time = datetime.strptime(
                    alarm["time"],
                    "%H:%M"
                ).time()

            except (
                ValueError,
                KeyError,
                TypeError
            ):
                continue

            scheduled_today = False

            if repeat == "Once":

                scheduled_today = (
                    today == alarm_date
                )

            elif repeat == "Daily":

                scheduled_today = (
                    today >= alarm_date
                )

            elif repeat == "Weekdays":

                scheduled_today = (
                    today >= alarm_date
                    and today.weekday() < 5
                )

            elif repeat == "Weekly":

                scheduled_today = (
                    today >= alarm_date
                    and today.weekday() == alarm_date.weekday()
                )

            if not scheduled_today:
                continue

            scheduled = datetime.combine(
                today,
                alarm_time
            )

            if now < scheduled:
                continue

            # Each repeating alarm can trigger once per date.

            trigger_key = (
                alarm_id,
                today.isoformat()
            )

            if trigger_key in self.triggered_alarms:
                continue

            self.triggered_alarms.add(
                trigger_key
            )

            self.trigger_alarm(alarm)

            if repeat == "Once":

                alarm["enabled"] = False

                self.save_alarms()
                self.refresh_alarm_list()

        self.alarm_after_id = self.frame.after(
            1000,
            self.check_alarms
        )

    def trigger_alarm(self, alarm):

        self.frame.bell()

        messagebox.showinfo(
            "Alarm",
            (
                f"{alarm.get('name', 'Reminder')}\n\n"
                f"Scheduled for "
                f"{alarm.get('time', '')}"
            ),
            parent=self.frame
        )

    # =====================================================
    # CALLBACK CLEANUP
    # =====================================================

    def cancel_callback(self, attribute):

        after_id = getattr(
            self,
            attribute,
            None
        )

        if after_id:

            try:

                self.frame.after_cancel(
                    after_id
                )

            except tk.TclError:
                pass

        setattr(
            self,
            attribute,
            None
        )

    # =====================================================
    # THEME SUPPORT
    # =====================================================

    def on_theme_change(self, colors):

        self.colors = colors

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

                if kind in (
                    "Frame",
                    "Labelframe"
                ):

                    old = widget.cget("bg")

                    widget.configure(
                        bg=palette.get(
                            old,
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
                        selectbackground=colors["SELECTED"]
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

        for display in (
            self.timer_display,
            self.stopwatch_display
        ):

            display.configure(
                bg=colors["DISPLAY"],
                fg=colors["ACCENT"]
            )

        style = ttk.Style()

        style.configure(
            "TCombobox",
            fieldbackground=colors["DISPLAY"],
            background=colors["BUTTON"],
            foreground=colors["FG"],
            arrowcolor=colors["FG"]
        )

        style.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", colors["DISPLAY"])
            ],
            foreground=[
                ("readonly", colors["FG"])
            ]
        )

        # Reapply selected toolbar styling after theme update.

        self.show_tool(
            self.active_tool
        )

    # =====================================================
    # CLEANUP
    # =====================================================

    def close(self):

        if not self.active:
            return

        self.active = False

        self.timer_running = False
        self.stopwatch_running = False

        self.timer_end_time = None
        self.stopwatch_start = None

        self.cancel_callback(
            "timer_after_id"
        )

        self.cancel_callback(
            "stopwatch_after_id"
        )

        self.cancel_callback(
            "alarm_after_id"
        )

        self.save_alarms()
