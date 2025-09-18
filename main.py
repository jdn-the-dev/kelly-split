import tkinter as tk
from tkinter import ttk
import ccxt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# --- Kelly split logic ---
def kelly_split(p: float, margin: float = 10, alpha: float = 0.8, method: str = "continuous", direction: str = "long"):
    """Calculate Kelly split based on confidence and direction."""
    if method == "table":
        if 0.55 <= p < 0.65:
            base_split = (0.55, 0.45)
        elif 0.65 <= p < 0.75:
            base_split = (0.60, 0.40)
        elif 0.75 <= p < 0.85:
            base_split = (0.65, 0.35)
        elif 0.85 <= p < 0.92:
            base_split = (0.70, 0.30)
        elif p >= 0.92:
            base_split = (0.75, 0.25)
        else:
            base_split = (0.50, 0.50)
    else:  # continuous
        w = 0.5 + alpha * (p - 0.5)
        w = max(0.5, min(0.75, w))
        base_split = (w, 1 - w)

    # Adjust split based on direction
    if direction == "short":
        split = (base_split[1], base_split[0])  # Flip the allocation
    else:
        split = base_split

    long_amt = margin * split[0]
    short_amt = margin * split[1]
    return long_amt, short_amt, split


# --- Kraken Futures API ---
exchange = ccxt.krakenfutures()


def get_price(symbol="BTC"):
    """Fetch current mark price from Kraken Futures."""
    try:
        # Convert symbol to Kraken Futures format
        kraken_symbol = f"{symbol.upper()}/USD:USD"
        ticker = exchange.fetch_ticker(kraken_symbol)
        return ticker["last"]
    except Exception as e:
        print("Error fetching price:", e)
        return None


# --- GUI App ---
class KellyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fractional Kelly Criterion")
        self.root.configure(bg="#1a1a1a")
        self.root.geometry("900x1200")
        self.root.minsize(900, 1200)

        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background="#1a1a1a", foreground="#ffffff", font=("Arial", 10))
        style.configure('TEntry', font=("Arial", 10))
        style.configure('TButton', font=("Arial", 10, "bold"))
        style.configure('Heading.TLabel', font=("Arial", 12, "bold"), foreground="#00ccff")

        # Create main frame with padding
        main_frame = ttk.Frame(root, padding="15")
        main_frame.grid(row=0, column=0, sticky="nsew")
        root.grid_rowconfigure(0, weight=1)
        root.grid_columnconfigure(0, weight=1)

        # --- Market Settings Section ---
        market_frame = ttk.LabelFrame(main_frame, text="Market Settings", padding="8")
        market_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 8))
        main_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(market_frame, text="Symbol:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.symbol_var = tk.StringVar(value="BTC")
        ttk.Entry(market_frame, textvariable=self.symbol_var, width=15).grid(row=0, column=1, sticky="w", padx=(0, 20))

        ttk.Label(market_frame, text="Leverage:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.leverage_var = tk.DoubleVar(value=50.0)
        ttk.Entry(market_frame, textvariable=self.leverage_var, width=15).grid(row=0, column=3, sticky="w", padx=(0, 20))

        ttk.Label(market_frame, text="Update Interval (sec):").grid(row=0, column=4, sticky="w", padx=(0, 5))
        self.interval_var = tk.IntVar(value=5)
        ttk.Entry(market_frame, textvariable=self.interval_var, width=15).grid(row=0, column=5, sticky="w")

        # --- Kelly Strategy Section ---
        kelly_frame = ttk.LabelFrame(main_frame, text="Kelly Strategy", padding="8")
        kelly_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 8))

        ttk.Label(kelly_frame, text="Confidence (0.5-1.0):").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.confidence_var = tk.DoubleVar(value=0.80)
        ttk.Entry(kelly_frame, textvariable=self.confidence_var, width=12).grid(row=0, column=1, sticky="w", padx=(0, 15))

        ttk.Label(kelly_frame, text="Direction:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.direction_var = tk.StringVar(value="long")
        direction_frame = ttk.Frame(kelly_frame)
        direction_frame.grid(row=0, column=3, sticky="w", padx=(0, 15))
        ttk.Radiobutton(direction_frame, text="Long", variable=self.direction_var, value="long").pack(side="left", padx=(0, 8))
        ttk.Radiobutton(direction_frame, text="Short", variable=self.direction_var, value="short").pack(side="left")

        ttk.Label(kelly_frame, text="Method:").grid(row=1, column=0, sticky="w", padx=(0, 5), pady=(8, 0))
        method_frame = ttk.Frame(kelly_frame)
        method_frame.grid(row=1, column=1, sticky="w", padx=(0, 15), pady=(8, 0))
        self.method_var = tk.StringVar(value="continuous")
        ttk.Radiobutton(method_frame, text="Table", variable=self.method_var, value="table").pack(side="left", padx=(0, 8))
        ttk.Radiobutton(method_frame, text="Continuous", variable=self.method_var, value="continuous").pack(side="left")

        ttk.Label(kelly_frame, text="Alpha (0.6-1.0):").grid(row=1, column=2, sticky="w", padx=(0, 5), pady=(8, 0))
        self.alpha_var = tk.DoubleVar(value=0.8)
        ttk.Scale(kelly_frame, from_=0.6, to=1.0, orient="horizontal", variable=self.alpha_var, length=120).grid(row=1, column=3, sticky="w", pady=(8, 0))

        ttk.Label(kelly_frame, text="Margin ($):").grid(row=2, column=0, sticky="w", padx=(0, 5), pady=(8, 0))
        self.margin_var = tk.DoubleVar(value=10)
        ttk.Entry(kelly_frame, textvariable=self.margin_var, width=12).grid(row=2, column=1, sticky="w", pady=(8, 0))

        # --- Entry Prices Section ---
        entry_frame = ttk.LabelFrame(main_frame, text="Entry Prices", padding="8")
        entry_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(0, 8))

        ttk.Label(entry_frame, text="Long Entry Price:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.long_entry_var = tk.DoubleVar(value=20000.0)
        ttk.Entry(entry_frame, textvariable=self.long_entry_var, width=20).grid(row=0, column=1, sticky="w", padx=(0, 50))

        ttk.Label(entry_frame, text="Short Entry Price:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.short_entry_var = tk.DoubleVar(value=21000.0)
        ttk.Entry(entry_frame, textvariable=self.short_entry_var, width=20).grid(row=0, column=3, sticky="w")

        # --- Live Data Section ---
        data_frame = ttk.LabelFrame(main_frame, text="Live Market Data", padding="10")
        data_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        self.result_label = ttk.Label(data_frame, text="Click Start to begin live tracking...", font=("Arial", 11, "bold"), foreground="#00ccff")
        self.result_label.grid(row=0, column=0, columnspan=3, pady=(0, 5))

        # Kelly split ratio display
        self.split_ratio_label = ttk.Label(data_frame, text="Split Ratio: 50/50 => 5L 5S", font=("Arial", 10, "bold"), foreground="#ffaa00")
        self.split_ratio_label.grid(row=1, column=0, columnspan=3, pady=(0, 5))

        # --- PnL and Recommendations Section ---
        pnl_frame = ttk.LabelFrame(main_frame, text="Performance & Signals", padding="10")
        pnl_frame.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        # PnL displays
        pnl_display_frame = ttk.Frame(pnl_frame)
        pnl_display_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        pnl_display_frame.grid_columnconfigure(0, weight=1)
        pnl_display_frame.grid_columnconfigure(1, weight=1)
        pnl_display_frame.grid_columnconfigure(2, weight=1)

        self.long_pnl_label = ttk.Label(pnl_display_frame, text="Long PnL: $0.00", font=("Arial", 11, "bold"))
        self.long_pnl_label.grid(row=0, column=0, pady=3, sticky="ew")

        self.short_pnl_label = ttk.Label(pnl_display_frame, text="Short PnL: $0.00", font=("Arial", 11, "bold"))
        self.short_pnl_label.grid(row=0, column=1, pady=3, sticky="ew")

        self.recommendations_label = ttk.Label(pnl_display_frame, text="2RR: -", font=("Arial", 10, "bold"))
        self.recommendations_label.grid(row=0, column=2, pady=3, sticky="ew")

        # --- Control Buttons ---
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(0, 10))

        start_btn = ttk.Button(button_frame, text="🚀 Start Tracking", command=self.start_tracking)
        start_btn.pack(side="left", padx=(0, 10))

        stop_btn = ttk.Button(button_frame, text="⏹ Stop Tracking", command=self.stop_tracking)
        stop_btn.pack(side="left")

        # --- Chart Section ---
        chart_frame = ttk.LabelFrame(main_frame, text="Position Allocation (Dynamic)", padding="10")
        chart_frame.grid(row=6, column=0, columnspan=3, sticky="nsew", pady=(0, 10))
        main_frame.grid_rowconfigure(6, weight=1)

        self.fig, self.ax = plt.subplots(figsize=(8, 3))
        self.fig.patch.set_facecolor('#2d2d2d')
        self.ax.set_facecolor('#2d2d2d')
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # State
        self.running = False
        self.long_amt = 0
        self.short_amt = 0
        self.total_pnl = 0

    def update(self):
        if not self.running:
            return

        symbol = self.symbol_var.get()
        p = self.confidence_var.get()
        margin = self.margin_var.get()
        alpha = self.alpha_var.get()
        method = self.method_var.get()
        direction = self.direction_var.get()
        leverage = self.leverage_var.get()

        # Get live price
        price = get_price(symbol)
        if price is None:
            self.result_label.config(text="Error fetching price")
            return

        # Kelly split
        base_long, base_short, split = kelly_split(p, margin, alpha, method, direction)

        # PnL calculations with leverage
        entry_long = self.long_entry_var.get()
        entry_short = self.short_entry_var.get()

        pnl_long = (price - entry_long) / entry_long * base_long * leverage
        pnl_short = (entry_short - price) / entry_short * base_short * leverage

        self.long_amt = base_long + pnl_long
        self.short_amt = base_short + pnl_short
        self.total_pnl = pnl_long + pnl_short

        # Update PnL displays with color coding
        long_pnl_color = "#00AA00" if pnl_long >= 0 else "#FF0000"
        short_pnl_color = "#00AA00" if pnl_short >= 0 else "#FF0000"

        self.long_pnl_label.config(
            text=f"Long PnL: ${pnl_long:.2f}",
            foreground=long_pnl_color
        )

        self.short_pnl_label.config(
            text=f"Short PnL: ${pnl_short:.2f}",
            foreground=short_pnl_color
        )

        # Calculate 2RR recommendations
        recommendations = []

        # Calculate 2RR prices for long and short positions
        long_risk = entry_long * 0.01  # 1% risk per dollar
        short_risk = entry_short * 0.01  # 1% risk per dollar

        long_2rr_price = entry_long + (2 * long_risk)  # 2R reward = entry + 2%
        short_2rr_price = entry_short - (2 * short_risk)  # 2R reward = entry - 2%

        # Check if we're at 2RR for either position
        if price >= long_2rr_price and pnl_long > 0:
            recommendations.append("TRIM LONG")
        elif price <= entry_long * 0.98:  # If price below long entry, suggest DCA
            recommendations.append("DCA LONG")

        if price <= short_2rr_price and pnl_short > 0:
            recommendations.append("TRIM SHORT")
        elif price >= entry_short * 1.02:  # If price above short entry, suggest DCA
            recommendations.append("DCA SHORT")

        rec_text = " | ".join(recommendations) if recommendations else "-"
        rec_color = "#FF8800" if recommendations else "#666666"  # Orange for active recommendations

        self.recommendations_label.config(
            text=f"2RR: {rec_text}",
            foreground=rec_color
        )

        # Calculate and display split ratio
        split_percentage = (int(split[0] * 100), int(split[1] * 100))
        split_units = (int(split[0] * 10), int(split[1] * 10))
        self.split_ratio_label.config(
            text=f"Split Ratio: {split_percentage[0]}/{split_percentage[1]} => {split_units[0]}L {split_units[1]}S"
        )

        self.result_label.config(
            text=f"{symbol} @ ${price:.2f} | Long: ${self.long_amt:.2f}, Short: ${self.short_amt:.2f} | {leverage}x"
        )
        self.update_chart()

        # Schedule next update
        self.root.after(self.interval_var.get() * 1000, self.update)

    def start_tracking(self):
        self.running = True
        self.update()

    def stop_tracking(self):
        self.running = False

    def update_chart(self):
        self.ax.clear()

        # Enhanced colors for dark theme
        long_color = "#00ff7f" if self.long_amt >= 0 else "#ff6b6b"  # Spring green / Light red
        short_color = "#ff4757" if self.short_amt >= 0 else "#2ed573"  # Red / Green

        bars = self.ax.bar(["Long Position", "Short Position"], [self.long_amt, self.short_amt],
                          color=[long_color, short_color], alpha=0.8, edgecolor='white', linewidth=1)

        # Add value labels on bars
        for bar, value in zip(bars, [self.long_amt, self.short_amt]):
            height = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width()/2., height + (abs(height) * 0.02),
                        f'${value:.2f}', ha='center', va='bottom' if height >= 0 else 'top',
                        color='white', fontweight='bold', fontsize=12)

        # Styling
        self.ax.set_ylabel("Margin ($)", color='white', fontsize=12, fontweight='bold')
        self.ax.set_title("Position Allocation (Dynamic)", color='#00ccff', fontsize=14, fontweight='bold', pad=20)
        self.ax.axhline(y=0, color='white', linestyle='-', linewidth=1, alpha=0.7)

        # Customize appearance
        self.ax.tick_params(colors='white', labelsize=10)
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white')
        self.ax.spines['right'].set_color('white')
        self.ax.spines['left'].set_color('white')

        # Add grid
        self.ax.grid(True, alpha=0.3, color='white')

        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = KellyApp(root)
    root.mainloop()
