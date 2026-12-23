
import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import urllib.parse
import json
import threading
import queue
import os
import math

from datetime import datetime, timezone


class GoldStocks:

    GOLD_API = "https://api.gold-api.com/price/XAU/INR"

    YAHOO_API = (
        "https://query1.finance.yahoo.com/v8/finance/chart/{}"
    )

    TROY_OUNCE_GRAMS = 31.1034768
    REFRESH_INTERVAL = 60000

    PURITY = {
        "24K": 1.0,
        "22K": 22 / 24,
        "18K": 18 / 24
    }

    GRAM_UNITS = {
        "Gram": 1,
        "Kilogram": 1000,
        "Tola": 11.6638038
    }

    STOCK_OPTIONS = {
        "Reliance Industries": "RELIANCE.NS",
        "TCS": "TCS.NS",
        "Infosys": "INFY.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "ICICI Bank": "ICICIBANK.NS",
        "State Bank of India": "SBIN.NS",
        "ITC": "ITC.NS",
        "Bharti Airtel": "BHARTIARTL.NS",
        "Larsen & Toubro": "LT.NS",
        "Wipro": "WIPRO.NS",
        "Bajaj Finance": "BAJFINANCE.NS",
        "Maruti Suzuki": "MARUTI.NS",
        "Apple": "AAPL",
        "Microsoft": "MSFT",
        "NVIDIA": "NVDA",
        "Amazon": "AMZN",
        "Alphabet": "GOOGL",
        "Meta": "META",
        "Tesla": "TSLA",
        "AMD": "AMD"
    }

    # ========================================================
    # INITIALISATION
    # ========================================================

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app
        self.colors = app.colors

        self.frame = tk.Frame(
            parent,
            bg=self.colors["WORKSPACE"]
        )

        self.cache_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "gold_stocks_cache.json"
        )

        self.cache = self.load_cache()

        self.cache.setdefault("gold", {})
        self.cache.setdefault("stocks", {})

        self.active = True

        self.result_queue = queue.Queue()
        self.pending_requests = set()
        self.request_lock = threading.Lock()

        self.gold_price = None
        self.gold_updated = None

        self.stock_price = None
        self.stock_symbol = "RELIANCE.NS"
        self.stock_currency = None
        self.stock_updated = None

        self.current_tool = "Gold"
        self.after_ids = set()

        self.create_ui()

        self.restore_gold_cache()
        self.restore_stock_cache("RELIANCE.NS")

        self.schedule_after(300, self.process_queue)
        self.schedule_after(500, self.refresh_market)

        self.schedule_after(
            self.REFRESH_INTERVAL,
            self.schedule_refresh
        )

    # ========================================================
    # TOOLBAR COLOURS
    # ========================================================

    def apply_toolbar_selection(self, buttons, selected_name):

        for name, button in buttons.items():

            if name == selected_name:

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

    # ========================================================
    # SCHEDULING
    # ========================================================

    def schedule_after(self, delay, callback):

        if not self.active:
            return None

        holder = {}

        def execute():

            after_id = holder.get("id")

            if after_id in self.after_ids:
                self.after_ids.discard(after_id)

            if self.active:
                callback()

        after_id = self.frame.after(delay, execute)
        holder["id"] = after_id

        self.after_ids.add(after_id)

        return after_id

    # ========================================================
    # CACHE
    # ========================================================

    def load_cache(self):

        try:

            with open(
                self.cache_file,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            if isinstance(data, dict):
                return data

        except (
            OSError,
            json.JSONDecodeError
        ):
            pass

        return {
            "gold": {},
            "stocks": {}
        }

    def save_cache(self):

        try:

            temporary = self.cache_file + ".tmp"

            with open(
                temporary,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.cache,
                    file,
                    indent=4
                )

            os.replace(
                temporary,
                self.cache_file
            )

        except OSError as error:

            print("Cache error:", error)

    def restore_gold_cache(self):

        data = self.cache.get("gold", {})

        try:

            price = float(data.get("price"))

            if math.isfinite(price) and price > 0:

                self.gold_price = price
                self.gold_updated = data.get("updated")

        except (TypeError, ValueError):
            pass

        self.update_market_display()

    def restore_stock_cache(self, symbol):

        data = self.cache.get("stocks", {}).get(
            symbol,
            {}
        )

        try:

            price = float(data.get("price"))

            if not math.isfinite(price) or price <= 0:
                raise ValueError

            self.stock_price = price

            self.stock_currency = data.get(
                "currency",
                "Unknown"
            )

            self.stock_updated = data.get("updated")

        except (TypeError, ValueError):

            self.stock_price = None
            self.stock_currency = None
            self.stock_updated = None

        self.stock_symbol = symbol

        self.update_market_display()

    # ========================================================
    # NETWORK
    # ========================================================

    def fetch_json(self, url):

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json"
            }
        )

        with urllib.request.urlopen(
            request,
            timeout=15
        ) as response:

            return json.loads(
                response.read().decode("utf-8")
            )

    @staticmethod
    def timestamp():

        return datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds")

    def fetch_gold(self):

        data = self.fetch_json(self.GOLD_API)

        ounce_price = float(data["price"])

        if (
            not math.isfinite(ounce_price)
            or ounce_price <= 0
        ):
            raise ValueError("Invalid gold price.")

        return {
            "price": ounce_price / self.TROY_OUNCE_GRAMS,
            "updated": (
                data.get("updatedAt")
                or self.timestamp()
            )
        }

    def fetch_stock(self, symbol):

        encoded = urllib.parse.quote(
            symbol,
            safe=""
        )

        data = self.fetch_json(
            self.YAHOO_API.format(encoded)
        )

        results = data.get(
            "chart",
            {}
        ).get("result")

        if not results:

            raise ValueError(
                "Stock symbol unavailable."
            )

        meta = results[0].get("meta", {})

        price = meta.get("regularMarketPrice")

        if price is None:
            price = meta.get("previousClose")

        if price is None:

            raise ValueError(
                "No market price is available."
            )

        price = float(price)

        if (
            not math.isfinite(price)
            or price <= 0
        ):
            raise ValueError("Invalid stock price.")

        market_time = meta.get("regularMarketTime")

        if market_time:

            updated = datetime.fromtimestamp(
                market_time,
                timezone.utc
            ).isoformat(timespec="seconds")

        else:

            updated = self.timestamp()

        return {
            "price": price,
            "currency": meta.get(
                "currency",
                "Unknown"
            ),
            "updated": updated
        }

    # ========================================================
    # BACKGROUND FETCHING
    # ========================================================

    def refresh_market(self):

        if not self.active:
            return

        symbol = (
            self.stock_symbol_entry.get()
            .strip()
            .upper()
        )

        if not symbol:

            self.connection_label.configure(
                text="Enter a stock ticker."
            )

            return

        self.fetch_prices(symbol)

    def fetch_prices(self, symbol):

        if not self.active:
            return

        symbol = symbol.strip().upper()

        if not symbol:
            return

        with self.request_lock:

            if symbol in self.pending_requests:
                return

            self.pending_requests.add(symbol)

        self.connection_label.configure(
            text=f"Updating {symbol}..."
        )

        threading.Thread(
            target=self.fetch_worker,
            args=(symbol,),
            daemon=True
        ).start()

    def fetch_worker(self, symbol):

        result = {
            "symbol": symbol
        }

        try:

            result["gold"] = self.fetch_gold()

        except Exception as error:

            result["gold_error"] = str(error)

        try:

            result["stock"] = self.fetch_stock(symbol)

        except Exception as error:

            result["stock_error"] = str(error)

        self.result_queue.put(result)

    def process_queue(self):

        if not self.active:
            return

        try:

            while True:

                result = self.result_queue.get_nowait()
                symbol = result["symbol"]

                with self.request_lock:
                    self.pending_requests.discard(symbol)

                if "gold" in result:

                    self.cache["gold"] = result["gold"]

                    self.gold_price = result["gold"]["price"]
                    self.gold_updated = result["gold"]["updated"]

                if "stock" in result:

                    stock = result["stock"]

                    self.cache["stocks"][symbol] = stock

                    current = (
                        self.stock_symbol_entry.get()
                        .strip()
                        .upper()
                    )

                    if current == symbol:

                        self.stock_price = stock["price"]
                        self.stock_currency = stock["currency"]
                        self.stock_updated = stock["updated"]

                        self.stock_current_entry.delete(
                            0,
                            tk.END
                        )

                        self.stock_current_entry.insert(
                            0,
                            str(self.stock_price)
                        )

                self.save_cache()
                self.update_market_display()

                gold_ok = "gold" in result
                stock_ok = "stock" in result

                if gold_ok and stock_ok:

                    status = "Market data updated"

                elif gold_ok or stock_ok:

                    status = "Partially updated; cached data retained"

                else:

                    status = "Offline; showing cached data"

                self.connection_label.configure(
                    text=status
                )

                if result.get("gold_error"):
                    print("Gold:", result["gold_error"])

                if result.get("stock_error"):
                    print("Stock:", result["stock_error"])

        except queue.Empty:
            pass

        if self.active:

            self.schedule_after(
                300,
                self.process_queue
            )

    def schedule_refresh(self):

        if not self.active:
            return

        self.refresh_market()

        self.schedule_after(
            self.REFRESH_INTERVAL,
            self.schedule_refresh
        )

    # ========================================================
    # MAIN UI
    # ========================================================

    def create_ui(self):

        c = self.colors

        self.heading = tk.Label(
            self.frame,
            text="Gold & Stocks",
            font=("Segoe UI", 18, "bold"),
            bg=c["WORKSPACE"],
            fg=c["FG"]
        )

        self.heading.pack(
            anchor="w",
            padx=16,
            pady=(12, 8)
        )

        # Market information

        self.market_card = tk.Frame(
            self.frame,
            bg=c["CARD"],
            padx=12,
            pady=9
        )

        self.market_card.pack(
            fill="x",
            padx=16,
            pady=4
        )

        self.gold_market_label = tk.Label(
            self.market_card,
            text="Gold: Loading...",
            bg=c["CARD"],
            fg=c["ACCENT"],
            font=("Segoe UI", 10, "bold")
        )

        self.gold_market_label.pack(
            side="left",
            padx=(0, 20)
        )

        self.stock_market_label = tk.Label(
            self.market_card,
            text="Stock: Loading...",
            bg=c["CARD"],
            fg=c["ACCENT"],
            font=("Segoe UI", 10, "bold")
        )

        self.stock_market_label.pack(
            side="left",
            padx=10
        )

        self.connection_label = tk.Label(
            self.market_card,
            text="Connecting...",
            bg=c["CARD"],
            fg=c["MUTED"],
            font=("Segoe UI", 8)
        )

        self.connection_label.pack(side="right")

        # Main selector

        self.navigation = tk.Frame(
            self.frame,
            bg=c["WORKSPACE"]
        )

        self.navigation.pack(
            fill="x",
            padx=16,
            pady=8
        )

        self.gold_button = self.make_button(
            self.navigation,
            "Gold",
            lambda: self.show_tool("Gold")
        )

        self.gold_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 4)
        )

        self.stock_button = self.make_button(
            self.navigation,
            "Stocks",
            lambda: self.show_tool("Stocks")
        )

        self.stock_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(4, 0)
        )

        self.content = tk.Frame(
            self.frame,
            bg=c["WORKSPACE"]
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=(0, 12)
        )

        self.gold_panel = tk.Frame(
            self.content,
            bg=c["WORKSPACE"]
        )

        self.stock_panel = tk.Frame(
            self.content,
            bg=c["WORKSPACE"]
        )

        self.create_gold_panel()
        self.create_stock_panel()

        self.show_tool("Gold")

    # ========================================================
    # UI HELPERS
    # ========================================================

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
            pady=(0, 4)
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
            fg=self.colors["ACCENT"],
            activebackground=self.colors["HOVER"],
            activeforeground=self.colors["ACCENT"],
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2"
        )

    def make_result(self, parent):

        result = tk.Label(
            parent,
            text="Results appear here.",
            bg=self.colors["DISPLAY"],
            fg=self.colors["ACCENT"],
            justify="left",
            anchor="w",
            padx=9,
            pady=9,
            font=("Segoe UI", 10, "bold")
        )

        result.pack(
            fill="x",
            pady=8
        )

        return result

    @staticmethod
    def get_number(entry, name):

        try:

            value = float(entry.get().strip())

            if not math.isfinite(value):
                raise ValueError

            return value

        except (ValueError, TypeError):

            raise ValueError(
                f"Enter a valid finite value for {name}."
            )

    @staticmethod
    def money(value, currency="INR"):

        if currency == "INR":
            return f"₹{value:,.2f}"

        if currency == "USD":
            return f"${value:,.2f}"

        return f"{currency} {value:,.2f}"

    # ========================================================
    # TOOL NAVIGATION
    # ========================================================

    def show_tool(self, tool):

        self.current_tool = tool

        self.gold_panel.pack_forget()
        self.stock_panel.pack_forget()

        if tool == "Gold":

            self.gold_panel.pack(
                fill="both",
                expand=True
            )

        else:

            self.stock_panel.pack(
                fill="both",
                expand=True
            )

        self.apply_toolbar_selection(
            {
                "Gold": self.gold_button,
                "Stocks": self.stock_button
            },
            tool
        )

    # ========================================================
    # GOLD PANEL
    # ========================================================

    def create_gold_panel(self):

        self.gold_panel.grid_columnconfigure(0, weight=1)
        self.gold_panel.grid_columnconfigure(1, weight=1)

        inputs = self.make_card(
            self.gold_panel,
            "Gold valuation"
        )

        inputs.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 5)
        )

        results = self.make_card(
            self.gold_panel,
            "Valuation summary"
        )

        results.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(5, 0)
        )

        self.gold_rate = self.make_entry(
            inputs,
            ""
        )

        self.make_label(
            inputs,
            "24K spot rate per gram (₹)"
        )

        self.gold_weight = self.make_entry(
            inputs,
            "10"
        )

        self.make_label(
            inputs,
            "Weight"
        )

        self.gold_unit = tk.StringVar(value="Gram")

        self.make_label(
            inputs,
            "Weight unit"
        )

        self.gold_unit_box = ttk.Combobox(
            inputs,
            textvariable=self.gold_unit,
            values=list(self.GRAM_UNITS),
            state="readonly"
        )

        self.gold_unit_box.pack(
            fill="x",
            pady=4
        )

        self.gold_purity = tk.StringVar(value="22K")

        self.make_label(
            inputs,
            "Purity"
        )

        self.gold_purity_box = ttk.Combobox(
            inputs,
            textvariable=self.gold_purity,
            values=list(self.PURITY),
            state="readonly"
        )

        self.gold_purity_box.pack(
            fill="x",
            pady=4
        )

        self.gold_making = self.make_entry(
            inputs,
            "10"
        )

        self.make_label(
            inputs,
            "Making charge (%)"
        )

        self.gold_gst = self.make_entry(
            inputs,
            "3"
        )

        self.make_label(
            inputs,
            "GST (%)"
        )

        self.make_button(
            inputs,
            "Use live gold rate",
            self.use_gold_rate
        ).pack(
            fill="x",
            pady=5
        )

        self.gold_result = self.make_result(results)

        self.make_button(
            results,
            "Calculate gold value",
            self.calculate_gold
        ).pack(
            fill="x",
            pady=5
        )

    def use_gold_rate(self):

        if self.gold_price is None:

            messagebox.showwarning(
                "Gold price unavailable",
                "No gold price is currently available.",
                parent=self.frame
            )

            return

        self.gold_rate.delete(0, tk.END)

        self.gold_rate.insert(
            0,
            f"{self.gold_price:.2f}"
        )

    def calculate_gold(self):

        try:

            rate = self.get_number(
                self.gold_rate,
                "gold rate"
            )

            weight = self.get_number(
                self.gold_weight,
                "weight"
            )

            making = self.get_number(
                self.gold_making,
                "making charge"
            )

            gst = self.get_number(
                self.gold_gst,
                "GST"
            )

            if min(rate, weight, making, gst) < 0:

                raise ValueError(
                    "Values cannot be negative."
                )

            grams = (
                weight
                * self.GRAM_UNITS[self.gold_unit.get()]
            )

            purity = self.PURITY[self.gold_purity.get()]

            gold_value = rate * grams * purity
            making_cost = gold_value * making / 100

            subtotal = gold_value + making_cost
            gst_cost = subtotal * gst / 100

            total = subtotal + gst_cost

            self.gold_result.configure(
                text=(
                    f"Weight: {grams:.3f} grams\n"
                    f"Gold value: {self.money(gold_value)}\n"
                    f"Making charges: {self.money(making_cost)}\n"
                    f"GST: {self.money(gst_cost)}\n"
                    f"Estimated total: {self.money(total)}"
                )
            )

        except ValueError as error:

            messagebox.showerror(
                "Gold calculation",
                str(error),
                parent=self.frame
            )

    # ========================================================
    # STOCK PANEL
    # ========================================================

    def create_stock_panel(self):

        self.stock_panel.grid_columnconfigure(0, weight=1)
        self.stock_panel.grid_columnconfigure(1, weight=1)

        # Stock selection

        selector = self.make_card(
            self.stock_panel,
            "Stock selection"
        )

        selector.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 5)
        )

        self.stock_choice = tk.StringVar(
            value="Select a company..."
        )

        self.stock_selector = ttk.Combobox(
            selector,
            textvariable=self.stock_choice,
            values=list(self.STOCK_OPTIONS),
            state="readonly",
            height=10
        )

        self.stock_selector.pack(
            fill="x",
            pady=5
        )

        self.stock_selector.bind(
            "<<ComboboxSelected>>",
            self.select_stock
        )

        self.stock_symbol_entry = self.make_entry(
            selector,
            "RELIANCE.NS"
        )

        self.make_label(
            selector,
            "Custom Yahoo Finance ticker"
        )

        self.make_button(
            selector,
            "Load ticker",
            self.load_ticker
        ).pack(
            fill="x",
            pady=5
        )

        self.make_button(
            selector,
            "Refresh market price",
            self.refresh_market
        ).pack(
            fill="x",
            pady=5
        )

        self.stock_quote_label = tk.Label(
            selector,
            text="Waiting for market data...",
            bg=self.colors["CARD"],
            fg=self.colors["ACCENT"],
            justify="left",
            font=("Segoe UI", 10, "bold")
        )

        self.stock_quote_label.pack(
            anchor="w",
            pady=8
        )

        # Stock calculator container

        self.stock_tools = tk.Frame(
            self.stock_panel,
            bg=self.colors["CARD"],
            padx=10,
            pady=10
        )

        self.stock_tools.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(5, 0)
        )

        self.stock_tool_var = tk.StringVar(
            value="Valuation"
        )

        # Stock sub-toolbar

        self.stock_subtoolbar = tk.Frame(
            self.stock_tools,
            bg=self.colors["CARD"]
        )

        self.stock_subtoolbar.pack(
            fill="x",
            pady=(0, 10)
        )

        self.stock_tool_buttons = {}

        for name in (
            "Valuation",
            "Average",
            "Target"
        ):

            button = self.make_button(
                self.stock_subtoolbar,
                name,
                lambda n=name: self.show_stock_tool(n)
            )

            button.pack(
                side="left",
                fill="x",
                expand=True,
                padx=2
            )

            self.stock_tool_buttons[name] = button

        self.stock_tool_content = tk.Frame(
            self.stock_tools,
            bg=self.colors["CARD"]
        )

        self.stock_tool_content.pack(
            fill="both",
            expand=True
        )

        self.create_stock_valuation()
        self.create_stock_average()
        self.create_stock_target()

        self.show_stock_tool("Valuation")

    def select_stock(self, event=None):

        company = self.stock_choice.get()
        symbol = self.STOCK_OPTIONS.get(company)

        if not symbol:
            return

        self.stock_symbol_entry.delete(0, tk.END)
        self.stock_symbol_entry.insert(0, symbol)

        self.restore_stock_cache(symbol)
        self.fetch_prices(symbol)

    def load_ticker(self):

        symbol = (
            self.stock_symbol_entry.get()
            .strip()
            .upper()
        )

        if not symbol:

            messagebox.showwarning(
                "Stock ticker",
                "Enter a stock ticker first.",
                parent=self.frame
            )

            return

        matching = next(
            (
                name
                for name, ticker in self.STOCK_OPTIONS.items()
                if ticker == symbol
            ),
            None
        )

        self.stock_choice.set(
            matching or "Select a company..."
        )

        self.restore_stock_cache(symbol)
        self.fetch_prices(symbol)

    def show_stock_tool(self, name):

        self.stock_tool_var.set(name)

        for widget in self.stock_tool_content.winfo_children():
            widget.pack_forget()

        panels = {
            "Valuation": self.valuation_panel,
            "Average": self.average_panel,
            "Target": self.target_panel
        }

        panels[name].pack(
            fill="both",
            expand=True
        )

        self.apply_toolbar_selection(
            self.stock_tool_buttons,
            name
        )

    # ========================================================
    # STOCK VALUATION
    # ========================================================

    def create_stock_valuation(self):

        self.valuation_panel = tk.Frame(
            self.stock_tool_content,
            bg=self.colors["CARD"]
        )

        self.stock_buy_entry = self.make_entry(
            self.valuation_panel,
            "100"
        )

        self.make_label(
            self.valuation_panel,
            "Purchase price per share"
        )

        self.stock_quantity_entry = self.make_entry(
            self.valuation_panel,
            "10"
        )

        self.make_label(
            self.valuation_panel,
            "Quantity"
        )

        self.stock_current_entry = self.make_entry(
            self.valuation_panel,
            ""
        )

        self.make_label(
            self.valuation_panel,
            "Current price per share"
        )

        self.stock_fee_entry = self.make_entry(
            self.valuation_panel,
            "0"
        )

        self.make_label(
            self.valuation_panel,
            "Transaction charges"
        )

        self.valuation_result = self.make_result(
            self.valuation_panel
        )

        self.make_button(
            self.valuation_panel,
            "Use latest price",
            self.use_stock_price
        ).pack(
            fill="x",
            pady=4
        )

        self.make_button(
            self.valuation_panel,
            "Calculate profit / loss",
            self.calculate_stock
        ).pack(
            fill="x",
            pady=4
        )

    def use_stock_price(self):

        if self.stock_price is None:

            messagebox.showwarning(
                "Price unavailable",
                "No current stock price is available.",
                parent=self.frame
            )

            return

        self.stock_current_entry.delete(0, tk.END)

        self.stock_current_entry.insert(
            0,
            str(self.stock_price)
        )

    def calculate_stock(self):

        try:

            buy = self.get_number(
                self.stock_buy_entry,
                "purchase price"
            )

            quantity = self.get_number(
                self.stock_quantity_entry,
                "quantity"
            )

            current = self.get_number(
                self.stock_current_entry,
                "current price"
            )

            fees = self.get_number(
                self.stock_fee_entry,
                "fees"
            )

            if buy <= 0 or current < 0 or fees < 0:

                raise ValueError(
                    "Purchase price must be positive; "
                    "current price and fees cannot be negative."
                )

            if quantity <= 0:

                raise ValueError(
                    "Quantity must be positive."
                )

            investment = buy * quantity + fees
            value = current * quantity

            pnl = value - investment
            percentage = pnl / investment * 100

            currency = self.stock_currency or "Unknown"

            self.valuation_result.configure(
                text=(
                    f"Invested: {self.money(investment, currency)}\n"
                    f"Current value: {self.money(value, currency)}\n"
                    f"Profit / Loss: {self.money(pnl, currency)}\n"
                    f"Return: {percentage:.2f}%"
                )
            )

        except ValueError as error:

            messagebox.showerror(
                "Stock valuation",
                str(error),
                parent=self.frame
            )

    # ========================================================
    # AVERAGE PURCHASE PRICE
    # ========================================================

    def create_stock_average(self):

        self.average_panel = tk.Frame(
            self.stock_tool_content,
            bg=self.colors["CARD"]
        )

        self.avg_price_1 = self.make_entry(
            self.average_panel,
            "100"
        )

        self.make_label(
            self.average_panel,
            "First purchase price"
        )

        self.avg_qty_1 = self.make_entry(
            self.average_panel,
            "10"
        )

        self.make_label(
            self.average_panel,
            "First quantity"
        )

        self.avg_price_2 = self.make_entry(
            self.average_panel,
            "90"
        )

        self.make_label(
            self.average_panel,
            "Second purchase price"
        )

        self.avg_qty_2 = self.make_entry(
            self.average_panel,
            "10"
        )

        self.make_label(
            self.average_panel,
            "Second quantity"
        )

        self.average_result = self.make_result(
            self.average_panel
        )

        self.make_button(
            self.average_panel,
            "Calculate average",
            self.calculate_average
        ).pack(
            fill="x",
            pady=5
        )

    def calculate_average(self):

        try:

            p1 = self.get_number(
                self.avg_price_1,
                "first price"
            )

            q1 = self.get_number(
                self.avg_qty_1,
                "first quantity"
            )

            p2 = self.get_number(
                self.avg_price_2,
                "second price"
            )

            q2 = self.get_number(
                self.avg_qty_2,
                "second quantity"
            )

            if p1 <= 0 or p2 <= 0:

                raise ValueError(
                    "Purchase prices must be positive."
                )

            if q1 < 0 or q2 < 0:

                raise ValueError(
                    "Quantities cannot be negative."
                )

            total_quantity = q1 + q2

            if total_quantity <= 0:

                raise ValueError(
                    "Total quantity must be positive."
                )

            average = (
                p1 * q1 + p2 * q2
            ) / total_quantity

            total_cost = p1 * q1 + p2 * q2

            self.average_result.configure(
                text=(
                    f"Total quantity: {total_quantity:g}\n"
                    f"Total purchase cost: {total_cost:,.2f}\n"
                    f"Average purchase price: {average:.4f}"
                )
            )

        except ValueError as error:

            messagebox.showerror(
                "Average calculation",
                str(error),
                parent=self.frame
            )

    # ========================================================
    # TARGET PRICE
    # ========================================================

    def create_stock_target(self):

        self.target_panel = tk.Frame(
            self.stock_tool_content,
            bg=self.colors["CARD"]
        )

        self.target_buy_entry = self.make_entry(
            self.target_panel,
            "100"
        )

        self.make_label(
            self.target_panel,
            "Purchase price per share"
        )

        self.target_return_entry = self.make_entry(
            self.target_panel,
            "10"
        )

        self.make_label(
            self.target_panel,
            "Desired return (%)"
        )

        self.target_result = self.make_result(
            self.target_panel
        )

        self.make_button(
            self.target_panel,
            "Calculate target price",
            self.calculate_target
        ).pack(
            fill="x",
            pady=5
        )

    def calculate_target(self):

        try:

            purchase = self.get_number(
                self.target_buy_entry,
                "purchase price"
            )

            percentage = self.get_number(
                self.target_return_entry,
                "desired return"
            )

            if purchase <= 0:

                raise ValueError(
                    "Purchase price must be positive."
                )

            if percentage < -100:

                raise ValueError(
                    "Desired return cannot be below -100%."
                )

            target = purchase * (
                1 + percentage / 100
            )

            self.target_result.configure(
                text=(
                    f"Purchase price: {purchase:.2f}\n"
                    f"Desired return: {percentage:.2f}%\n"
                    f"Target selling price: {target:.2f}"
                )
            )

        except ValueError as error:

            messagebox.showerror(
                "Target calculation",
                str(error),
                parent=self.frame
            )

    # ========================================================
    # MARKET DISPLAY
    # ========================================================

    def update_market_display(self):

        if self.gold_price is not None:

            self.gold_market_label.configure(
                text=f"Gold: ₹{self.gold_price:,.2f}/g"
            )

        else:

            self.gold_market_label.configure(
                text="Gold: Unavailable"
            )

        if self.stock_price is not None:

            currency = self.stock_currency or "Unknown"

            self.stock_market_label.configure(
                text=(
                    f"{self.stock_symbol}: "
                    f"{currency} {self.stock_price:,.2f}"
                )
            )

            self.stock_quote_label.configure(
                text=(
                    f"Symbol: {self.stock_symbol}\n"
                    f"Price: {currency} {self.stock_price:,.2f}\n"
                    f"Updated: {self.stock_updated or 'Unknown'}"
                )
            )

        else:

            self.stock_market_label.configure(
                text="Stock: Unavailable"
            )

            self.stock_quote_label.configure(
                text=(
                    f"Symbol: {self.stock_symbol}\n"
                    "No price available."
                )
            )

    # ========================================================
    # THEME SUPPORT
    # ========================================================

    def on_theme_change(self, colors):

        self.colors = colors

        self.frame.configure(
            bg=colors["WORKSPACE"]
        )

        colour_map = {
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
                        bg=colour_map.get(
                            old_bg,
                            colors["CARD"]
                        )
                    )

                elif kind == "Label":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    widget.configure(
                        bg=colour_map.get(
                            old_bg,
                            colors["CARD"]
                        ),
                        fg=colour_map.get(
                            old_fg,
                            colors["FG"]
                        )
                    )

                elif kind == "Button":

                    old_bg = widget.cget("bg")
                    old_fg = widget.cget("fg")

                    widget.configure(
                        bg=colour_map.get(
                            old_bg,
                            colors["BUTTON"]
                        ),
                        fg=colour_map.get(
                            old_fg,
                            colors["FG"]
                        ),
                        activebackground=colors["HOVER"],
                        activeforeground=colors["ACCENT"]
                    )

                elif kind == "Entry":

                    widget.configure(
                        bg=colors["DISPLAY"],
                        fg=colors["FG"],
                        insertbackground=colors["FG"]
                    )

            except tk.TclError:
                pass

            for child in widget.winfo_children():
                update(child)

        update(self.frame)

        # Main backgrounds

        self.frame.configure(
            bg=colors["WORKSPACE"]
        )

        self.heading.configure(
            bg=colors["WORKSPACE"],
            fg=colors["FG"]
        )

        self.navigation.configure(
            bg=colors["WORKSPACE"]
        )

        self.content.configure(
            bg=colors["WORKSPACE"]
        )

        self.gold_panel.configure(
            bg=colors["WORKSPACE"]
        )

        self.stock_panel.configure(
            bg=colors["WORKSPACE"]
        )

        # Market information

        self.market_card.configure(
            bg=colors["CARD"]
        )

        self.gold_market_label.configure(
            bg=colors["CARD"],
            fg=colors["ACCENT"]
        )

        self.stock_market_label.configure(
            bg=colors["CARD"],
            fg=colors["ACCENT"]
        )

        self.connection_label.configure(
            bg=colors["CARD"],
            fg=colors["MUTED"]
        )

        # Stock calculator containers

        for widget in (
            self.stock_tools,
            self.stock_subtoolbar,
            self.stock_tool_content,
            self.valuation_panel,
            self.average_panel,
            self.target_panel
        ):

            widget.configure(
                bg=colors["CARD"]
            )

        self.stock_quote_label.configure(
            bg=colors["CARD"],
            fg=colors["ACCENT"]
        )

        # Result labels

        for result in (
            self.gold_result,
            self.valuation_result,
            self.average_result,
            self.target_result
        ):

            result.configure(
                bg=colors["DISPLAY"],
                fg=colors["ACCENT"]
            )

        # Restore toolbar styles after theme change

        self.show_tool(self.current_tool)

        self.show_stock_tool(
            self.stock_tool_var.get()
        )

        # Combobox theme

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

    # ========================================================
    # CLEANUP
    # ========================================================

    def close(self):

        if not self.active:
            return

        self.active = False

        for after_id in list(self.after_ids):

            try:

                self.frame.after_cancel(after_id)

            except tk.TclError:
                pass

        self.after_ids.clear()
