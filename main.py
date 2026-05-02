import ctypes
import sys
import threading
import socket
from datetime import datetime
import customtkinter as ctk
import pydivert
from scapy.all import IP

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ZapretGUI:
    def __init__(self):
        # Защита от нескольких запусков
        if not self.is_single_instance():
            print("Программа уже запущена!")
            sys.exit(0)

        self.root = ctk.CTk()
        self.root.title("Python Zapret — DPI Bypass")
        self.root.geometry("560x480")
        self.root.resizable(False, False)

        self.running = False
        self.thread = None
        self.sock = None  # для блокировки экземпляра

        self.create_widgets()
        self.request_admin_rights()

    def is_single_instance(self):
        """Проверка, запущена ли уже программа"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.bind(("127.0.0.1", 65432))  # фиксированный порт
            return True
        except:
            return False  # уже запущена

    def request_admin_rights(self):
        if not self.is_admin():
            try:
                ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, 
                                                  f'"{sys.argv[0]}"', None, 1)
                sys.exit(0)
            except:
                sys.exit(1)

    def is_admin(self):
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False

    def create_widgets(self):
        title = ctk.CTkLabel(self.root, text="Python Zapret", 
                            font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(pady=15)

        subtitle = ctk.CTkLabel(self.root, text="Обход DPI • YouTube • Roblox • Gemini • Discord", 
                               font=ctk.CTkFont(size=14), text_color="lightblue")
        subtitle.pack(pady=(0, 10))

        # Стратегии
        frame = ctk.CTkFrame(self.root)
        frame.pack(pady=10, padx=40, fill="x")

        ctk.CTkLabel(frame, text="Стратегия:", font=ctk.CTkFont(size=15)).pack(anchor="w", padx=20, pady=(15,5))

        self.strategy_var = ctk.StringVar(value="YouTube Optimal")

        strategies = [
            "YouTube Optimal",
            "Roblox Optimal",
            "Gemini (Google)",
            "Discord Voice/Video",
            "Universal (Все сервисы)",
            "Aggressive TTL",
            "Fake TLS"
        ]

        self.strategy_menu = ctk.CTkOptionMenu(frame, values=strategies, 
                                              variable=self.strategy_var, 
                                              font=ctk.CTkFont(size=14), height=40)
        self.strategy_menu.pack(pady=8, padx=20, fill="x")

        self.status_label = ctk.CTkLabel(self.root, text="Статус: Остановлен", 
                                        font=ctk.CTkFont(size=16), text_color="gray")
        self.status_label.pack(pady=12)

        # Кнопки
        btn_frame = ctk.CTkFrame(self.root)
        btn_frame.pack(pady=10, padx=50, fill="x")

        self.start_btn = ctk.CTkButton(btn_frame, text="▶ ЗАПУСТИТЬ", fg_color="#00CC00", 
                                      hover_color="#00AA00", height=50, 
                                      font=ctk.CTkFont(size=18, weight="bold"),
                                      command=self.start_zapret)
        self.start_btn.pack(pady=8, fill="x")

        self.stop_btn = ctk.CTkButton(btn_frame, text="⏹ ОСТАНОВИТЬ", fg_color="#CC0000", 
                                     hover_color="#AA0000", height=50, 
                                     font=ctk.CTkFont(size=18, weight="bold"),
                                     command=self.stop_zapret, state="disabled")
        self.stop_btn.pack(pady=8, fill="x")

        # Логи
        log_frame = ctk.CTkFrame(self.root)
        log_frame.pack(pady=15, padx=40, fill="both", expand=True)

        ctk.CTkLabel(log_frame, text="Логи:", font=ctk.CTkFont(size=14)).pack(anchor="w", padx=15, pady=(10,5))

        self.log_text = ctk.CTkTextbox(log_frame, height=160, font=ctk.CTkFont(size=13))
        self.log_text.pack(padx=15, pady=(0,15), fill="both", expand=True)

        ctk.CTkButton(self.root, text="✕ Закрыть программу", fg_color="gray", 
                     command=self.on_close, height=35).pack(pady=10)

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_msg = f"[{timestamp}] {message}\n"
        self.root.after(0, lambda: self.log_text.insert("end", log_msg))
        self.root.after(0, lambda: self.log_text.see("end"))
        print(log_msg.strip())

    def start_zapret(self):
        self.running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_label.configure(text="Статус: Работает", text_color="#00FF00")
        
        self.log(f"🚀 Запущена стратегия → {self.strategy_var.get()}")
        
        self.thread = threading.Thread(target=self.zapret_loop, daemon=True)
        self.thread.start()

    def stop_zapret(self):
        self.running = False
        self.log("⏹ Остановка...")
        self.status_label.configure(text="Статус: Останавливается...", text_color="orange")

    def zapret_loop(self):
        try:
            with pydivert.WinDivert("tcp.DstPort == 80 or tcp.SrcPort == 80 or tcp.DstPort == 443 or tcp.SrcPort == 443") as w:
                self.log("✅ Перехват пакетов активен")
                
                for packet in w:
                    if not self.running:
                        break
                    try:
                        scapy_pkt = IP(packet.raw)
                        strategy = self.strategy_var.get()

                        if "YouTube" in strategy:
                            scapy_pkt[IP].ttl = 60 if IP in scapy_pkt else None
                        elif "Roblox" in strategy:
                            scapy_pkt[IP].ttl = 55 if IP in scapy_pkt else None
                        elif "Gemini" in strategy:
                            scapy_pkt[IP].ttl = 65 if IP in scapy_pkt else None
                        elif "Discord" in strategy:
                            scapy_pkt[IP].ttl = 50 if IP in scapy_pkt else None
                        else:
                            scapy_pkt[IP].ttl = 42 if IP in scapy_pkt else None

                        modified = pydivert.Packet(scapy_pkt.build(), packet.interface, packet.direction)
                        w.send(modified)
                    except:
                        w.send(packet)
        except Exception as e:
            self.log(f"❌ Ошибка: {e}")
        finally:
            self.running = False
            self.root.after(0, lambda: self.status_label.configure(text="Статус: Остановлен", text_color="gray"))
            self.root.after(0, lambda: self.start_btn.configure(state="normal"))
            self.root.after(0, lambda: self.stop_btn.configure(state="disabled"))
            self.log("✅ Перехват остановлен")

    def on_close(self):
        self.running = False
        if self.sock:
            self.sock.close()
        self.root.destroy()
        sys.exit(0)

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()


if __name__ == "__main__":
    app = ZapretGUI()
    app.run()