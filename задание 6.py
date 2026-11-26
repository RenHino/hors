import tkinter as tk
import json
import os

DATA_FILE = "tasks.json"

class GreenPlannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учет лошадей КСК Рассвет")
        self.root.geometry("700x600")
        self.root.configure(bg="#f0f7f4") # Светло-мятный фон окна

        # Загрузка данных
        self.tasks = self.load_tasks()

        # --- Цветовая схема (Зеленая) ---
        self.bg_main = "#f0f7f4"       # Светлый фон
        self.sidebar_bg = "#2e4d3c"    # Темно-зеленая боковая панель
        self.sidebar_fg = "#ffffff"    # Белый текст на панели
        self.card_bg = "#ffffff"       # Белый фон карточек
        self.card_border = "#c8e6c9"   # Светло-зеленая рамка
        self.text_color = "#1b3a2a"    # Темно-зеленый текст
        self.btn_color = "#4caf50"     # Зеленая кнопка "+"
        self.btn_hover = "#43a047"     # Темно-зеленая при наведении
        self.done_color = "#a5d6a7"    # Бледно-зеленый для выполненных
        
        self.create_layout()
        self.update_task_list()

    def create_layout(self):
        # --- 1. Боковая панель (Слева) ---
        sidebar = tk.Frame(self.root, bg=self.sidebar_bg, width=180)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        # Заголовок в сайдбаре
        tk.Label(sidebar, text="Меню", font=("Arial", 12, "bold"), 
                 bg=self.sidebar_bg, fg=self.sidebar_fg).pack(pady=(20, 10))

        # Пункты меню
        menu_items = ["Список", "Добавить", "Отчёты"]
        for item in menu_items:
            lbl = tk.Label(sidebar, text=item, bg=self.sidebar_bg, fg=self.sidebar_fg, 
                           font=("Arial", 11), anchor="w", padx=20, pady=10, cursor="hand2")
            lbl.pack(fill=tk.X)
            # Эффект наведения (осветление зеленого)
            lbl.bind("<Enter>", lambda e, l=lbl: l.config(bg="#3e6b54"))
            lbl.bind("<Leave>", lambda e, l=lbl: l.config(bg=self.sidebar_bg))

        # --- 2. Основная рабочая область (Справа) ---
        main_area = tk.Frame(self.root, bg=self.bg_main)
        main_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Заголовок
        title = tk.Label(main_area, text="Лошади клуба", font=("Arial", 20, "bold"), 
                         bg=self.bg_main, fg=self.text_color)
        title.pack(anchor="w", padx=30, pady=(30, 5))

        # Счетчик
        self.counter_label = tk.Label(main_area, text="Выполнено 0 из 0", 
                                      font=("Arial", 10), 
                                      bg=self.bg_main, fg="#5a8a6a")
        self.counter_label.pack(anchor="w", padx=30, pady=(0, 15))

        # --- 3. Поле ввода и кнопка "+" ---
        input_frame = tk.Frame(main_area, bg=self.bg_main)
        input_frame.pack(fill=tk.X, padx=30, pady=(0, 20))

        self.entry = tk.Entry(input_frame, font=("Arial", 12), 
                              bg="#ffffff", fg=self.text_color, 
                              relief=tk.SOLID, bd=1, highlightthickness=0,
                              highlightbackground=self.card_border, highlightcolor="#4caf50")
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.entry.bind("<Return>", lambda event: self.add_task())

        # Кнопка добавления (Зеленая)
        add_btn = tk.Button(input_frame, text="+", font=("Arial", 14, "bold"), 
                            bg=self.btn_color, fg="#ffffff", 
                            activebackground=self.btn_hover, activeforeground="#ffffff",
                            relief=tk.FLAT, width=3, 
                            command=self.add_task)
        add_btn.pack(side=tk.RIGHT, ipady=2)

        # --- 4. Список задач ---
        self.list_frame = tk.Frame(main_area, bg=self.bg_main)
        self.list_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 30))

        self.canvas = tk.Canvas(self.list_frame, bg=self.bg_main, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.list_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.bg_main)

        self.scrollable_frame.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=470)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Прокрутка колесиком
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    def load_tasks(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []

    def save_tasks(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=4)

    def add_task(self):
        text = self.entry.get().strip()
        if text:
            self.tasks.append({"text": text, "done": False})
            self.entry.delete(0, tk.END)
            self.save_tasks()
            self.update_task_list()

    def delete_task(self, index):
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.save_tasks()
            self.update_task_list()

    def toggle_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks[index]["done"] = not self.tasks[index]["done"]
            self.save_tasks()
            self.update_task_list()

    def update_task_list(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Обновляем счетчик
        total = len(self.tasks)
        done_count = sum(1 for t in self.tasks if t["done"])
        self.counter_label.config(text=f"Выполнено {done_count} из {total}")

        for i, task in enumerate(self.tasks):
            self.create_card(i, task)

    def create_card(self, index, task):
        # Контейнер карточки
        card = tk.Frame(self.scrollable_frame, bg=self.card_bg, bd=1, relief=tk.SOLID, 
                        highlightbackground=self.card_border, highlightcolor=self.card_border)
        card.pack(fill=tk.X, pady=6)

        inner = tk.Frame(card, bg=self.card_bg, padx=15, pady=12)
        inner.pack(fill=tk.X)

        # Кружок-переключатель (Зеленый, если выполнено)
        check_char = "●" if task["done"] else "○"
        check_color = self.btn_color if task["done"] else "#888888"
        
        check_btn = tk.Button(inner, text=check_char, font=("Arial", 14), 
                              bg=self.card_bg, fg=check_color, 
                              relief=tk.FLAT, bd=0, cursor="hand2",
                              command=lambda idx=index: self.toggle_task(idx))
        check_btn.pack(side=tk.LEFT)

        # Текст задачи
        color = self.done_color if task["done"] else self.text_color
        lbl = tk.Label(inner, text=task["text"], font=("Arial", 12), 
                       bg=self.card_bg, fg=color, anchor="w")
        lbl.pack(side=tk.LEFT, padx=(15, 0), fill=tk.X, expand=True)

        # Крестик (удаление)
        del_btn = tk.Button(inner, text="✕", font=("Arial", 12), 
                            bg=self.card_bg, fg="#888888", 
                            activebackground=self.card_bg, activeforeground="#d32f2f",
                            relief=tk.FLAT, bd=0, cursor="hand2",
                            command=lambda idx=index: self.delete_task(idx))
        del_btn.pack(side=tk.RIGHT)

if __name__ == "__main__":
    root = tk.Tk()
    app = GreenPlannerApp(root)
    root.mainloop()