
import customtkinter as ctk
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import collections
from datetime import datetime
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class KilicCryptoTerminal(ctk.CTk):
    def __init__(self):
        super().__init__()

        
        self.title("Kilic Crypto Terminal")
        self.geometry("950x750")
        self.configure(fg_color="#0d1117") # ana arka Plan

        
        try:
            if os.path.exists("sword.ico"):
                self.after(200, lambda: self.iconbitmap("sword.ico"))
        except: pass

        # veri saklama
        self.selected_coin = "BTCUSDT"
        self.price_history = collections.deque(maxlen=30)
        self.time_history = collections.deque(maxlen=30)
        
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#161b22")
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="⚔️ KILIC CRYPTO TRACKER", font=("Segoe UI", 20, "bold"), text_color="#00ff41").pack(pady=30)

        ctk.CTkLabel(self.sidebar, text="SELECT ASSET", font=("Segoe UI", 12, "bold"), text_color="gray").pack(pady=(10,5))
        self.coin_menu = ctk.CTkComboBox(self.sidebar, values=["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "DOGEUSDT"], 
                                         command=self.change_coin, fg_color="#0d1117", border_color="#30363d", button_color="#30363d")
        self.coin_menu.pack(pady=10, padx=20)
        self.coin_menu.set("BTCUSDT")

        
        self.stats_frame = ctk.CTkFrame(self.sidebar, fg_color="#0d1117", border_width=1, border_color="#30363d")
        self.stats_frame.pack(pady=30, padx=15, fill="x")
        
        ctk.CTkLabel(self.stats_frame, text="MARKET STATS", font=("Segoe UI", 10, "bold"), text_color="gray").pack(pady=5)
        self.high_label = ctk.CTkLabel(self.stats_frame, text="High: --", font=("Consolas", 12))
        self.high_label.pack(pady=5)
        self.low_label = ctk.CTkLabel(self.stats_frame, text="Low: --", font=("Consolas", 12))
        self.low_label.pack(pady=5)
        self.change_label = ctk.CTkLabel(self.stats_frame, text="Change: --", font=("Consolas", 12, "bold"))
        self.change_label.pack(pady=10)

        
        self.header = ctk.CTkFrame(self, height=120, fg_color="transparent")
        self.header.grid(row=0, column=1, sticky="ew", padx=30)
        
        self.price_display = ctk.CTkLabel(self.header, text="$0.00", font=("Consolas", 54, "bold"), text_color="#00ff41")
        self.price_display.pack(side="left", pady=30)

        # 3. GRAPH AREA
        self.graph_frame = ctk.CTkFrame(self, fg_color="#161b22", corner_radius=15, border_width=1, border_color="#30363d")
        self.graph_frame.grid(row=1, column=1, sticky="nsew", padx=30, pady=(0, 30))

        # Matplotlib figure ayarları
        self.fig, self.ax = plt.subplots(figsize=(6, 4), dpi=100)
        self.fig.patch.set_facecolor('#161b22')
        self.ax.set_facecolor('#161b22')
        self.ax.tick_params(colors='#8b949e', labelsize=8)
        
        # Izgara çizgileri
        self.ax.grid(color='#30363d', linestyle=':', linewidth=0.5)
        
        for spine in self.ax.spines.values():
            spine.set_color('#30363d')

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=15)

        # Baslat
        self.update_data()

    def change_coin(self, choice):
        self.selected_coin = choice
        self.price_history.clear()
        self.time_history.clear()
        self.price_display.configure(text="LOADING...", text_color="gray")

    def fetch_binance_data(self):
        try:
            ticker_url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={self.selected_coin}"
            res = requests.get(ticker_url, timeout=5)
            data = res.json()
            return {
                "price": float(data['lastPrice']),
                "high": float(data['highPrice']),
                "low": float(data['lowPrice']),
                "change": float(data['priceChangePercent'])
            }
        except:
            return None

    def update_data(self):
        data = self.fetch_binance_data()
        
        if data:
            now = datetime.now().strftime("%H:%M:%S")
            self.price_history.append(data['price'])
            self.time_history.append(now)

            # renk belirleme 
            is_positive = data['change'] >= 0
            main_color = "#00ff41" if is_positive else "#ff3131"
            
            # UI gunncelleme
            self.price_display.configure(text=f"${data['price']:,.2f}", text_color=main_color)
            self.high_label.configure(text=f"High: ${data['high']:,.2f}")
            self.low_label.configure(text=f"Low: ${data['low']:,.2f}")
            self.change_label.configure(text=f"Change: {data['change']}%", text_color=main_color)

            # grafik guncelleme
            self.ax.clear()
            self.ax.set_facecolor('#161b22')
            self.ax.grid(color='#30363d', linestyle=':', linewidth=0.5)
            
            # cizgi rengi dinamigi
            current_line_color = "#00ff41" if len(self.price_history) < 2 or self.price_history[-1] >= self.price_history[-2] else "#ff3131"
            
            # cizim
            self.ax.plot(list(self.time_history), list(self.price_history), color=current_line_color, linewidth=2, marker='.', markersize=4)
            self.ax.fill_between(list(self.time_history), list(self.price_history), min(self.price_history), color=current_line_color, alpha=0.15)
            
            # X Ekseni Ayari
            plt.xticks(rotation=45)
            self.ax.tick_params(colors='#8b949e', labelsize=7)
            
            # Grafigi ekrana bas
            self.canvas.draw()

        # 3 saniyede bir dongu
        self.after(3000, self.update_data)

if __name__ == "__main__":
    app = KilicCryptoTerminal()
    app.mainloop()