
import tkinter as tk
from tkinter import ttk, messagebox
import importlib
from datetime import datetime


# ============================================================
# MODULE REGISTRY
# ============================================================

MODULES = {
    "Calculator": ("calc", "BasicCalculator"),
    "Graphs": ("graphs", "Graphs"),
    "Matrix": ("matrix", "MatrixCalculator"),
    "Interest": ("interest", "InterestCalculator"),
    "Programmer": ("programmer", "ProgrammerCalculator"),
    "Units": ("units", "UnitConverter"),
    "Gold & Stocks": ("stocks", "GoldStocks"),
    "Health": ("health", "HealthCalculator"),
    "Age & Date": ("date", "AgeDateCalculator"),
    "Notifications": ("alarms", "NotificationManager")
}


# ============================================================
# THEMES
# ============================================================

THEMES = {
    "dark": {
        "BG": "#17191F",
        "HEADER": "#20232B",
        "WORKSPACE": "#1B1E25",
        "CARD": "#252932",
        "DISPLAY": "#111318",
        "FG": "#F1F3F5",
        "MUTED": "#A0A6B1",
        "ACCENT": "#6C8CFF",
        "BUTTON": "#303541",
        "HOVER": "#414957",
        "BORDER": "#353B48",
        "SELECTED": "#435BB5",
        "TOOLBAR_BG": "#B8D0FF",
        "TOOLBAR_TEXT": "#173B83"
    },

    "light": {
        "BG": "#F2F4F8",
        "HEADER": "#FFFFFF",
        "WORKSPACE": "#F7F8FA",
        "CARD": "#FFFFFF",
        "DISPLAY": "#E9EDF3",
        "FG": "#20242C",
        "MUTED": "#687080",
        "ACCENT": "#4267D5",
        "BUTTON": "#E5E9F0",
        "HOVER": "#D5DCE8",
        "BORDER": "#D5DAE3",
        "SELECTED": "#DCE5FF",
        "TOOLBAR_BG": "#B8D0FF",
        "TOOLBAR_TEXT": "#173B83"
    }
}


# ============================================================
# MAIN APPLICATION
# ============================================================

class CalculatorApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Scientific Calculator Toolkit")
        self.root.geometry("1200x760")
        self.root.minsize(850, 550)

        self.theme = "dark"
        self.colors = THEMES[self.theme]

        self.loaded_modules = {}
        self.current_module = None
        self.current_module_name = None
        self.nav_buttons = {}

        self.clock_active = True
        self.clock_after_id = None
        self.mousewheel_active = False

        self.root.configure(bg=self.colors["BG"])
        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_rowconfigure(2, weight=0)
        self.root.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_workspace()
        self.create_toolbar()
        self.configure_styles()

        self.update_clock()
        self.open_module("Calculator")

    # ========================================================
    # HEADER
    # ========================================================

    def create_header(self):

        self.header = tk.Frame(
            self.root,
            bg=self.colors["HEADER"],
            height=65,
            padx=18,
            pady=10
        )

        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_columnconfigure(0, weight=1)

        self.title_label = tk.Label(
            self.header,
            text="Scientific Calculator Toolkit",
            font=("Segoe UI", 17, "bold"),
            bg=self.colors["HEADER"],
            fg=self.colors["FG"]
        )

        self.title_label.grid(row=0, column=0, sticky="w")

        self.clock_label = tk.Label(
            self.header,
            text="",
            font=("Segoe UI", 10),
            bg=self.colors["HEADER"],
            fg=self.colors["MUTED"]
        )

        self.clock_label.grid(row=0, column=1, padx=15)

        self.theme_button = tk.Button(
            self.header,
            text="Light Mode",
            command=self.toggle_theme,
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["BUTTON"],
            fg=self.colors["FG"],
            activebackground=self.colors["HOVER"],
            activeforeground=self.colors["FG"],
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2"
        )

        self.theme_button.grid(row=0, column=2)

    # ========================================================
    # SCROLLABLE WORKSPACE
    # ========================================================

    def create_workspace(self):

        self.workspace_container = tk.Frame(
            self.root,
            bg=self.colors["WORKSPACE"]
        )

        self.workspace_container.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.workspace_container.grid_rowconfigure(0, weight=1)
        self.workspace_container.grid_columnconfigure(0, weight=1)

        self.workspace_canvas = tk.Canvas(
            self.workspace_container,
            bg=self.colors["WORKSPACE"],
            highlightthickness=0,
            borderwidth=0
        )

        self.workspace_canvas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.workspace_scrollbar = ttk.Scrollbar(
            self.workspace_container,
            orient="vertical",
            command=self.workspace_canvas.yview
        )

        self.workspace_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.workspace_canvas.configure(
            yscrollcommand=self.workspace_scrollbar.set
        )

        self.workspace = tk.Frame(
            self.workspace_canvas,
            bg=self.colors["WORKSPACE"]
        )

        self.workspace_window = self.workspace_canvas.create_window(
            (0, 0),
            window=self.workspace,
            anchor="nw"
        )

        self.workspace.bind(
            "<Configure>",
            self.update_workspace_scrollregion
        )

        self.workspace_canvas.bind(
            "<Configure>",
            self.resize_workspace_content
        )

        self.workspace_canvas.bind(
            "<Enter>",
            self.enable_workspace_mousewheel
        )

        self.workspace_canvas.bind(
            "<Leave>",
            self.disable_workspace_mousewheel
        )

        self.workspace.bind(
            "<Enter>",
            self.enable_workspace_mousewheel
        )

        self.workspace.bind(
            "<Leave>",
            self.disable_workspace_mousewheel
        )

    def update_workspace_scrollregion(self, event=None):

        self.workspace_canvas.configure(
            scrollregion=self.workspace_canvas.bbox("all")
        )

    def resize_workspace_content(self, event):

        self.workspace_canvas.itemconfigure(
            self.workspace_window,
            width=event.width
        )

        self.update_workspace_scrollregion()

    # ========================================================
    # MOUSEWHEEL
    # ========================================================

    def enable_workspace_mousewheel(self, event=None):

        if self.mousewheel_active:
            return

        self.mousewheel_active = True

        self.root.bind_all(
            "<MouseWheel>",
            self.workspace_mousewheel
        )

        self.root.bind_all(
            "<Button-4>",
            self.workspace_mousewheel_linux
        )

        self.root.bind_all(
            "<Button-5>",
            self.workspace_mousewheel_linux
        )

    def disable_workspace_mousewheel(self, event=None):

        if not self.mousewheel_active:
            return

        self.mousewheel_active = False

        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

    def workspace_mousewheel(self, event):

        if event.delta:

            direction = int(-event.delta / 120)

            if direction == 0:
                direction = -1 if event.delta > 0 else 1

            self.workspace_canvas.yview_scroll(
                direction,
                "units"
            )

    def workspace_mousewheel_linux(self, event):

        if event.num == 4:
            self.workspace_canvas.yview_scroll(-1, "units")

        elif event.num == 5:
            self.workspace_canvas.yview_scroll(1, "units")

    # ========================================================
    # BOTTOM NAVIGATION TOOLBAR
    # ========================================================

    def create_toolbar(self):

        self.toolbar = tk.Frame(
            self.root,
            bg=self.colors["HEADER"],
            padx=5,
            pady=7,
            highlightthickness=1,
            highlightbackground=self.colors["BORDER"]
        )

        self.toolbar.grid(
            row=2,
            column=0,
            sticky="ew"
        )

        for index in range(len(MODULES)):
            self.toolbar.grid_columnconfigure(
                index,
                weight=1,
                uniform="navigation"
            )

        for index, module_name in enumerate(MODULES):

            button = tk.Button(
                self.toolbar,
                text=module_name,
                command=lambda name=module_name: self.open_module(name),
                font=("Segoe UI", 9, "bold"),
                bg=self.colors["BUTTON"],
                fg=self.colors["FG"],
                activebackground=self.colors["HOVER"],
                activeforeground=self.colors["FG"],
                relief="flat",
                padx=5,
                pady=9,
                cursor="hand2"
            )

            button.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=3,
                pady=2
            )

            self.nav_buttons[module_name] = button

    # ========================================================
    # MODULE LOADING
    # ========================================================

    def open_module(self, module_name):

        if module_name not in MODULES:
            return

        previous_module = self.current_module

        if previous_module is not None:
            previous_module.frame.pack_forget()

        if module_name in self.loaded_modules:

            module_instance = self.loaded_modules[module_name]

        else:

            module_file, class_name = MODULES[module_name]

            try:

                module = importlib.import_module(module_file)
                module_class = getattr(module, class_name)

                module_instance = module_class(
                    self.workspace,
                    self
                )

                if not hasattr(module_instance, "frame"):
                    raise AttributeError(
                        f"{class_name} does not provide a frame."
                    )

                if not isinstance(module_instance.frame, tk.Widget):
                    raise TypeError(
                        f"{class_name}.frame is not a Tkinter widget."
                    )

                self.loaded_modules[module_name] = module_instance

                if hasattr(module_instance, "on_theme_change"):
                    module_instance.on_theme_change(self.colors)

                self.refresh_widget_colours(
                    module_instance.frame,
                    THEMES["dark"],
                    self.colors
                )

            except Exception as error:

                messagebox.showerror(
                    "Module Loading Error",
                    f"Could not load {module_name}.\n\n"
                    f"Error: {error}",
                    parent=self.root
                )

                if previous_module is not None:
                    previous_module.frame.pack(
                        fill="both",
                        expand=True
                    )

                return

        self.current_module = module_instance
        self.current_module_name = module_name

        module_instance.frame.pack(
            fill="both",
            expand=True
        )

        self.workspace_canvas.yview_moveto(0)

        self.update_navigation_selection()
        self.update_workspace_scrollregion()

        self.workspace_canvas.after_idle(
            self.update_workspace_scrollregion
        )

    # ========================================================
    # NAVIGATION SELECTION
    # ========================================================

    def update_navigation_selection(self):

        for name, button in self.nav_buttons.items():

            is_selected = name == self.current_module_name

            if is_selected:

                button.configure(
                    bg=self.colors["TOOLBAR_BG"],
                    fg=self.colors["TOOLBAR_TEXT"],
                    activebackground=self.colors["TOOLBAR_BG"],
                    activeforeground=self.colors["TOOLBAR_TEXT"],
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

    # ========================================================
    # THEME SWITCHING
    # ========================================================

    def toggle_theme(self):

        self.theme = (
            "light" if self.theme == "dark" else "dark"
        )

        self.apply_theme()

    def apply_theme(self):

        old_colors = THEMES[
            "dark" if self.theme == "light" else "light"
        ]

        new_colors = THEMES[self.theme]
        self.colors = new_colors

        # ROOT

        self.root.configure(bg=new_colors["BG"])

        # HEADER

        self.header.configure(bg=new_colors["HEADER"])

        self.title_label.configure(
            bg=new_colors["HEADER"],
            fg=new_colors["FG"]
        )

        self.clock_label.configure(
            bg=new_colors["HEADER"],
            fg=new_colors["MUTED"]
        )

        self.theme_button.configure(
            text=(
                "Dark Mode"
                if self.theme == "light"
                else "Light Mode"
            ),
            bg=new_colors["BUTTON"],
            fg=new_colors["FG"],
            activebackground=new_colors["HOVER"],
            activeforeground=new_colors["FG"]
        )

        # WORKSPACE

        self.workspace_container.configure(
            bg=new_colors["WORKSPACE"]
        )

        self.workspace_canvas.configure(
            bg=new_colors["WORKSPACE"]
        )

        self.workspace.configure(
            bg=new_colors["WORKSPACE"]
        )

        # MAIN TOOLBAR

        self.toolbar.configure(
            bg=new_colors["HEADER"],
            highlightbackground=new_colors["BORDER"]
        )

        # TTK STYLES

        self.configure_styles()

        # MODULES

        for module in self.loaded_modules.values():

            try:

                if hasattr(module, "on_theme_change"):
                    module.on_theme_change(new_colors)

                self.refresh_widget_colours(
                    module.frame,
                    old_colors,
                    new_colors
                )

                module.frame.configure(
                    bg=new_colors["WORKSPACE"]
                )

            except Exception as error:

                print(
                    f"Theme update error in "
                    f"{module.__class__.__name__}: {error}"
                )

        self.update_navigation_selection()
        self.update_workspace_scrollregion()

        self.workspace_canvas.after_idle(
            self.update_workspace_scrollregion
        )

    # ========================================================
    # RECURSIVE THEME FALLBACK
    # ========================================================

    def refresh_widget_colours(
        self,
        parent,
        old_colors,
        new_colors
    ):

        colour_map = {
            old_colors[key]: new_colors[key]
            for key in old_colors
            if key in new_colors
        }

        black_backgrounds = {
            "#000000",
            "#000",
            "black"
        }

        def update(widget):

            try:

                widget_type = widget.winfo_class()

                # FRAMES

                if widget_type in ("Frame", "Labelframe"):

                    old_bg = widget.cget("bg")

                    if old_bg in colour_map:
                        widget.configure(
                            bg=colour_map[old_bg]
                        )

                    elif old_bg in black_backgrounds:
                        widget.configure(
                            bg=new_colors["CARD"]
                        )

                # LABELS

                elif widget_type == "Label":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    changes = {}

                    if old_bg in colour_map:
                        changes["bg"] = colour_map[old_bg]

                    elif old_bg in black_backgrounds:
                        changes["bg"] = new_colors["CARD"]

                    if old_fg in colour_map:
                        changes["fg"] = colour_map[old_fg]

                    if changes:
                        widget.configure(**changes)

                # BUTTONS

                elif widget_type == "Button":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    changes = {}

                    if old_bg in colour_map:
                        changes["bg"] = colour_map[old_bg]

                    if old_fg in colour_map:
                        changes["fg"] = colour_map[old_fg]

                    if changes:

                        changes["activebackground"] = (
                            new_colors["HOVER"]
                        )

                        changes["activeforeground"] = (
                            new_colors["FG"]
                        )

                        widget.configure(**changes)

                # ENTRIES AND SPINBOXES

                elif widget_type in ("Entry", "Spinbox"):

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    changes = {}

                    if old_bg in colour_map:
                        changes["bg"] = colour_map[old_bg]

                    if old_fg in colour_map:
                        changes["fg"] = colour_map[old_fg]

                    if old_bg in black_backgrounds:
                        changes["bg"] = new_colors["DISPLAY"]

                    if changes:

                        changes["insertbackground"] = (
                            new_colors["FG"]
                        )

                        widget.configure(**changes)

                # TEXT WIDGETS

                elif widget_type == "Text":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    changes = {}

                    if old_bg in colour_map:
                        changes["bg"] = colour_map[old_bg]

                    elif old_bg in black_backgrounds:
                        changes["bg"] = new_colors["DISPLAY"]

                    if old_fg in colour_map:
                        changes["fg"] = colour_map[old_fg]

                    if changes:

                        changes["insertbackground"] = (
                            new_colors["FG"]
                        )

                        widget.configure(**changes)

                # LISTBOXES

                elif widget_type == "Listbox":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    changes = {}

                    if old_bg in colour_map:
                        changes["bg"] = colour_map[old_bg]

                    elif old_bg in black_backgrounds:
                        changes["bg"] = new_colors["DISPLAY"]

                    if old_fg in colour_map:
                        changes["fg"] = colour_map[old_fg]

                    changes["selectbackground"] = (
                        new_colors["SELECTED"]
                    )

                    changes["selectforeground"] = "#FFFFFF"

                    widget.configure(**changes)

                # CANVAS

                elif widget_type == "Canvas":

                    old_bg = widget.cget("bg")

                    if old_bg in colour_map:
                        widget.configure(
                            bg=colour_map[old_bg]
                        )

                    elif old_bg in black_backgrounds:
                        widget.configure(
                            bg=new_colors["DISPLAY"]
                        )

            except (tk.TclError, AttributeError):
                pass

            # PROCESS NESTED WIDGETS

            try:

                for child in widget.winfo_children():
                    update(child)

            except tk.TclError:
                pass

        update(parent)

    # ========================================================
    # TTK STYLES
    # ========================================================

    def configure_styles(self):

        style = ttk.Style()
        colors = self.colors

        style.theme_use("clam")

        # NOTEBOOK

        style.configure(
            "TNotebook",
            background=colors["WORKSPACE"],
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background=colors["BUTTON"],
            foreground=colors["FG"],
            padding=(12, 7),
            borderwidth=0
        )

        style.map(
            "TNotebook.Tab",
            background=[
                ("selected", colors["SELECTED"]),
                ("active", colors["HOVER"])
            ],
            foreground=[
                ("selected", "#FFFFFF"),
                ("active", colors["FG"])
            ]
        )

        # COMBOBOX

        style.configure(
            "TCombobox",
            fieldbackground=colors["DISPLAY"],
            background=colors["BUTTON"],
            foreground=colors["FG"],
            arrowcolor=colors["FG"],
            bordercolor=colors["BORDER"],
            lightcolor=colors["BORDER"],
            darkcolor=colors["BORDER"],
            padding=5
        )

        style.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", colors["DISPLAY"])
            ],
            foreground=[
                ("readonly", colors["FG"])
            ],
            selectbackground=[
                ("readonly", colors["SELECTED"])
            ],
            selectforeground=[
                ("readonly", "#FFFFFF")
            ]
        )

        # TREEVIEW

        style.configure(
            "Treeview",
            background=colors["DISPLAY"],
            fieldbackground=colors["DISPLAY"],
            foreground=colors["FG"],
            bordercolor=colors["BORDER"],
            rowheight=27
        )

        style.configure(
            "Treeview.Heading",
            background=colors["BUTTON"],
            foreground=colors["FG"],
            relief="flat",
            padding=6
        )

        style.map(
            "Treeview",
            background=[
                ("selected", colors["SELECTED"])
            ],
            foreground=[
                ("selected", "#FFFFFF")
            ]
        )

        style.map(
            "Treeview.Heading",
            background=[
                ("active", colors["HOVER"])
            ],
            foreground=[
                ("active", colors["FG"])
            ]
        )

        # SCROLLBARS

        style.configure(
            "Vertical.TScrollbar",
            background=colors["BUTTON"],
            troughcolor=colors["WORKSPACE"],
            arrowcolor=colors["FG"],
            bordercolor=colors["BORDER"]
        )

        style.configure(
            "Horizontal.TScrollbar",
            background=colors["BUTTON"],
            troughcolor=colors["WORKSPACE"],
            arrowcolor=colors["FG"],
            bordercolor=colors["BORDER"]
        )

    # ========================================================
    # CLOCK
    # ========================================================

    def update_clock(self):

        if not self.clock_active:
            return

        current_time = datetime.now().strftime(
            "%d %b %Y  |  %I:%M:%S %p"
        )

        self.clock_label.configure(text=current_time)

        self.clock_after_id = self.root.after(
            1000,
            self.update_clock
        )

    # ========================================================
    # APPLICATION CLOSE
    # ========================================================

    def close_application(self):

        self.clock_active = False

        if self.clock_after_id is not None:

            try:
                self.root.after_cancel(self.clock_after_id)

            except tk.TclError:
                pass

        self.disable_workspace_mousewheel()

        for module in self.loaded_modules.values():

            try:

                if hasattr(module, "close"):
                    module.close()

            except Exception as error:

                print(
                    f"Error closing "
                    f"{module.__class__.__name__}: {error}"
                )

        self.root.destroy()


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()
    app = CalculatorApp(root)
    root.mainloop()
