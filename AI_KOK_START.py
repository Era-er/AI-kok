import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
import g4f
import threading
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class AIKokApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI-KOK | Система Космической Аналитики")
        self.root.geometry("1400x900")
        
        try:
            icon_file = resource_path("logo.ico")
            if os.path.exists(icon_file):
                self.root.iconbitmap(icon_file)
        except:
            pass

        self.color_bg = "#000000"
        self.color_panel = "#121212"
        self.color_border = "#333333"
        self.color_text_main = "#ffffff"
        self.color_text_sec = "#a0a0a0"
        self.color_btn = "#252525"

        self.root.configure(bg=self.color_bg)
        self.path_old = ""; self.path_new = ""
        self.setup_ui()

    def setup_ui(self):
        header = tk.Frame(self.root, bg=self.color_panel, height=60, bd=0, highlightbackground=self.color_border, highlightthickness=1)
        header.pack(fill=tk.X, pady=(0, 10))
        tk.Label(header, text="🛰 AI-KOK | ГЕОПРОСТРАНСТВЕННЫЙ ИНТЕЛЛЕКТ", font=("Helvetica", 16, "bold"), bg=self.color_panel, fg=self.color_text_main).pack(pady=15)

        main_frame = tk.Frame(self.root, bg=self.color_bg)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.left_col = tk.Frame(main_frame, bg=self.color_panel, width=750, bd=0, highlightbackground=self.color_border, highlightthickness=1)
        self.left_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        self.tabs_frame = tk.Frame(self.left_col, bg=self.color_panel)
        self.tabs_frame.pack(fill=tk.X)

        self.btn_v = tk.Button(self.tabs_frame, text="🛰 АНАЛИЗ СНИМКОВ", command=self.show_vision_tab, bg=self.color_btn, fg=self.color_text_main, font=("Arial", 10, "bold"), relief=tk.FLAT, pady=12)
        self.btn_v.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.btn_i = tk.Button(self.tabs_frame, text="📊 ПОИСК ПО РЕГИОНУ", command=self.show_info_tab, bg=self.color_bg, fg=self.color_text_sec, font=("Arial", 10, "bold"), relief=tk.FLAT, pady=12)
        self.btn_i.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.container = tk.Frame(self.left_col, bg=self.color_panel)
        self.container.pack(fill=tk.BOTH, expand=True, pady=15)

        right_col = tk.Frame(main_frame, bg=self.color_panel, width=500, bd=0, highlightbackground=self.color_border, highlightthickness=1)
        right_col.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10)
        
        tk.Label(right_col, text="🤖 ТЕРМИНАЛ ИИ", bg=self.color_panel, fg=self.color_text_main, font=("Courier", 12, "bold")).pack(pady=15)
        self.chat_box = scrolledtext.ScrolledText(right_col, bg=self.color_bg, fg=self.color_text_sec, font=("Consolas", 10), wrap=tk.WORD, bd=0, padx=10, pady=10, insertbackground="white")
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        input_f = tk.Frame(right_col, bg=self.color_panel)
        input_f.pack(fill=tk.X, padx=15, pady=20)
        self.entry_msg = tk.Entry(input_f, bg=self.color_bg, fg="white", font=("Arial", 11), insertbackground="white", bd=1, highlightthickness=1, highlightbackground=self.color_border)
        self.entry_msg.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        self.entry_msg.bind("<Return>", lambda e: self.send_to_gpt())
        tk.Button(input_f, text="ПУСК", command=self.send_to_gpt, bg=self.color_text_main, fg=self.color_bg, font=("Arial", 9, "bold"), padx=20).pack(side=tk.LEFT, padx=10)

        self.show_vision_tab()

    def show_vision_tab(self):
        for widget in self.container.winfo_children(): widget.destroy()
        self.btn_v.config(bg=self.color_btn, fg=self.color_text_main)
        self.btn_i.config(bg=self.color_bg, fg=self.color_text_sec)
        tk.Label(self.container, text="СРАВНЕНИЕ ОБЪЕКТОВ", bg=self.color_panel, fg=self.color_text_main, font=("Helvetica", 12, "bold")).pack(pady=15)
        img_grid = tk.Frame(self.container, bg=self.color_panel)
        img_grid.pack(pady=10)
        self.canvas_old = tk.Canvas(img_grid, width=320, height=320, bg=self.color_bg, highlightbackground=self.color_border, highlightthickness=1); self.canvas_old.grid(row=0, column=0, padx=20)
        self.canvas_new = tk.Canvas(img_grid, width=320, height=320, bg=self.color_bg, highlightbackground=self.color_border, highlightthickness=1); self.canvas_new.grid(row=0, column=1, padx=20)
        btn_f = tk.Frame(self.container, bg=self.color_panel); btn_f.pack(pady=20)
        tk.Button(btn_f, text="📁 АРХИВ", command=lambda: self.load_img(1), bg=self.color_btn, fg="white", width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_f, text="📁 ТЕКУЩИЙ", command=lambda: self.load_img(2), bg=self.color_btn, fg="white", width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(self.container, text="🚀 АНАЛИЗ ИЗМЕНЕНИЙ", command=self.analyze_images, bg=self.color_text_main, fg=self.color_bg, font=("Arial", 10, "bold"), pady=12, padx=40).pack()
        self.res_label = tk.Label(self.container, text="СТАТУС: ОЖИДАНИЕ", bg=self.color_panel, fg=self.color_text_sec, font=("Courier", 11)); self.res_label.pack(pady=20)

    def show_info_tab(self):
        for widget in self.container.winfo_children(): widget.destroy()
        self.btn_v.config(bg=self.color_bg, fg=self.color_text_sec); self.btn_i.config(bg=self.color_btn, fg=self.color_text_main)
        tk.Label(self.container, text="ПОИСК ПО БАЗЕ РИСКОВ", bg=self.color_panel, fg=self.color_text_main, font=("Helvetica", 12, "bold")).pack(pady=15)
        search_f = tk.Frame(self.container, bg=self.color_panel); search_f.pack(pady=15)
        self.city_entry = tk.Entry(search_f, font=("Arial", 14), width=25, bg=self.color_bg, fg="white", bd=1, highlightbackground=self.color_border); self.city_entry.pack(side=tk.LEFT, padx=10, ipady=5)
        tk.Button(search_f, text="НАЙТИ", command=self.get_region_info, bg=self.color_text_main, fg=self.color_bg, padx=20).pack(side=tk.LEFT)
        self.info_text = scrolledtext.ScrolledText(self.container, bg=self.color_bg, fg=self.color_text_sec, font=("Consolas", 10), bd=0, padx=15, pady=15); self.info_text.pack(fill=tk.BOTH, expand=True, padx=25, pady=10)

    def load_img(self, num):
        file = filedialog.askopenfilename()
        if not file: return
        img = Image.open(file).resize((320, 320)); img_tk = ImageTk.PhotoImage(img)
        if num == 1: self.path_old = file; self.img_tk_old = img_tk; self.canvas_old.create_image(160, 160, image=self.img_tk_old)
        else: self.path_new = file; self.img_tk_new = img_tk; self.canvas_new.create_image(160, 160, image=self.img_tk_new)

    def analyze_images(self):
        if not self.path_old or not self.path_new: return
        img1 = cv2.imdecode(np.fromfile(self.path_old, dtype=np.uint8), cv2.IMREAD_COLOR)
        img2 = cv2.imdecode(np.fromfile(self.path_new, dtype=np.uint8), cv2.IMREAD_COLOR)
        diff = cv2.absdiff(cv2.resize(img1, (600, 600)), cv2.resize(img2, (600, 600)))
        gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 35, 255, cv2.THRESH_BINARY)
        change_percent = (np.count_nonzero(thresh) / thresh.size) * 100
        self.res_label.config(text=f"ИЗМЕНЕНИЯ: {change_percent:.2f}%")
        cv2.imshow("DELTA_MAP", thresh)

        prompt = f"Внимание! Спутниковый мониторинг зафиксировал изменение площади на {change_percent:.2f}%. Проведи глубокий анализ: какие риски это несет для экологии и инфраструктуры Казахстана? Ответь развернуто."
        self.auto_ask_gpt(prompt)

    def auto_ask_gpt(self, prompt):
        def run():
            try:
               
                messages = [
                    {"role": "system", "content": "Ты — профессиональный ИИ-аналитик системы спутникового мониторинга AI-KOK. Твои ответы должны быть экспертными, подробными, на русском языке, с упором на экологическую безопасность и геоаналитику."},
                    {"role": "user", "content": prompt}
                ]
                resp = g4f.ChatCompletion.create(
                    model=g4f.models.gpt_4, 
                    messages=messages,
                    stream=False
                )
                self.chat_box.insert(tk.END, f"\n[AI-АНАЛИТИК]: {resp}\n")
                self.chat_box.see(tk.END)
            except Exception as e:
                self.chat_box.insert(tk.END, f"\n[ОШИБКА СВЯЗИ]: Попробуйте еще раз.\n")
        threading.Thread(target=run, daemon=True).start()

    def send_to_gpt(self):
        text = self.entry_msg.get()
        if text:
            self.chat_box.insert(tk.END, f"\n[ВЫ]: {text}\n")
            self.entry_msg.delete(0, tk.END)
            self.auto_ask_gpt(text)

    def get_region_info(self):
        city = self.city_entry.get()
        if not city: return
        self.info_text.delete(1.0, tk.END); self.info_text.insert(tk.END, f">>> Запрос глубокой аналитики по региону: {city}...\n")
        def run():
            try:
                prompt = f"Составь подробный экологический и инфраструктурный отчет по региону/городу {city} (Казахстан). Учти риски паводков, состояние почвы и водных ресурсов."
                resp = g4f.ChatCompletion.create(
                    model=g4f.models.gpt_4,
                    messages=[
                        {"role": "system", "content": "Ты — эксперт по геоэкологии Казахстана. Давай подробные отчеты с цифрами и прогнозами."},
                        {"role": "user", "content": prompt}
                    ]
                )
                self.info_text.delete(1.0, tk.END); self.info_text.insert(tk.END, resp)
            except:
                self.info_text.insert(tk.END, "\nОшибка сервера данных.")
        threading.Thread(target=run, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk(); app = AIKokApp(root); root.mainloop()