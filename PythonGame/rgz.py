import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import random, os, time
import pygame

CARD_SIZE = 100
MEMORY_TIME = 3000

class MemoryGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Найди пару")
        self.size = 4
        self.first = None
        self.second = None
        self.lock = False
        self.moves = 0
        self.start_time = None
        self.timer_running = False

        pygame.mixer.init() 
        self.load_sounds()
        self.create_menu()

    # -------- Звуки --------
    def load_sounds(self):
        os.makedirs("images", exist_ok=True)
        os.makedirs("sounds", exist_ok=True)

        self.snd_click = "sounds/click.wav"
        self.snd_match = "sounds/match.wav"
        self.snd_fail = "sounds/fail.wav"
        self.snd_win = "sounds/win.wav"
        self.snd_bg = "sounds/bg.wav"

        if os.path.exists(self.snd_bg):
            pygame.mixer.music.load(self.snd_bg)

    def play_sound(self, sound):
        if os.path.exists(sound):
            s = pygame.mixer.Sound(sound)
            s.play()

    def start_background(self):
        if os.path.exists(self.snd_bg):
            pygame.mixer.music.play(-1)

    def stop_background(self):
        pygame.mixer.music.stop()

    # -------- Меню --------
    def create_menu(self):
        self.menu = tk.Frame(self.root, padx=20, pady=20)
        self.menu.pack()
        tk.Label(self.menu, text="Найди пару", font=("Arial", 22, "bold")).pack(pady=10)
        self.size_var = tk.IntVar(value=4)
        tk.Radiobutton(self.menu, text="4 × 4", variable=self.size_var, value=4).pack()
        tk.Radiobutton(self.menu, text="6 × 6", variable=self.size_var, value=6).pack()
        tk.Button(self.menu, text="Начать игру", font=("Arial", 12), width=16,
                  command=self.start_game).pack(pady=15)

    # -------- Старт игры --------
    def start_game(self):
        self.size = self.size_var.get()
        self.menu.destroy()
        self.moves = 0
        self.start_time = time.time()
        self.timer_running = True
        total_cards = self.size * self.size
        self.opened = [False] * total_cards

        self.top = tk.Frame(self.root)
        self.top.pack(fill="x")
        self.moves_label = tk.Label(self.top, text="Ходы: 0")
        self.moves_label.pack(side="left", padx=20)
        self.timer_label = tk.Label(self.top, text="Время: 0 сек")
        self.timer_label.pack(side="right", padx=20)

        self.load_images()
        self.create_field()
        self.update_timer()

        self.start_background() 

        self.lock = True
        self.show_all_cards()

    # --------  Загрузка изображений --------
    def load_images(self):
        self.cards_data = []
        for file in os.listdir("images"):
            if file.lower().endswith((".png")) and file.lower() != "back.png":
                try:
                    img = Image.open(f"images/{file}").resize((CARD_SIZE, CARD_SIZE))
                    photo = ImageTk.PhotoImage(img)
                    self.cards_data.append({"id": file, "img": photo})
                except:
                    continue

        if not self.cards_data:
            colors = ["red", "blue", "green", "yellow", "orange", "purple"]
            for i, color in enumerate(colors):
                img = Image.new("RGB", (CARD_SIZE, CARD_SIZE), color)
                photo = ImageTk.PhotoImage(img)
                self.cards_data.append({"id": f"color_{i}", "img": photo})

        if os.path.exists("images/back.png"):
            img = Image.open("images/back.png").resize((CARD_SIZE, CARD_SIZE))
            self.back_image = ImageTk.PhotoImage(img)
        else:
            self.back_image = ImageTk.PhotoImage(Image.new("RGB", (CARD_SIZE, CARD_SIZE), "gray"))
# --------  Создание колоды: --------
        total_pairs = (self.size * self.size) // 2
        pairs_needed = (self.cards_data * ((total_pairs // len(self.cards_data)) + 1))[:total_pairs]
        self.card_images = pairs_needed + pairs_needed
        random.shuffle(self.card_images)

# --------  Создание игрового поля --------
    def create_field(self):
        self.field = tk.Frame(self.root, padx=10, pady=10)
        self.field.pack()
        self.buttons = []
        index = 0
        for r in range(self.size):
            row = []
            for c in range(self.size):
                btn = tk.Button(self.field, image=self.back_image,
                                command=lambda i=index: self.open_card(i))
                btn.grid(row=r, column=c, padx=5, pady=5)
                row.append(btn)
                index += 1
            self.buttons.append(row)

# --------  Анимация начала игры --------
    def show_all_cards(self):
        for i, card in enumerate(self.card_images):
            r, c = divmod(i, self.size)
            self.buttons[r][c].config(image=card["img"])
            self.opened[i] = True
        self.root.after(MEMORY_TIME, self.hide_all_cards)

    def hide_all_cards(self):
        for row in self.buttons:
            for btn in row:
                btn.config(image=self.back_image)
        self.opened = [False] * len(self.card_images)
        self.lock = False

# --------  Логика хода  --------
    def open_card(self, index):
        if self.lock or self.opened[index]:
            return
        r, c = divmod(index, self.size)
        btn = self.buttons[r][c]
        btn.config(image=self.card_images[index]["img"])
        self.opened[index] = True
        self.play_sound(self.snd_click)

        if not self.first:
            self.first = (index, btn)
        else:
            self.second = (index, btn)
            self.moves += 1
            self.moves_label.config(text=f"Ходы: {self.moves}")
            self.lock = True
            self.root.after(800, self.check_match)

# --------  Проверка пары  --------
    def check_match(self):
        i1, b1 = self.first
        i2, b2 = self.second

        if self.card_images[i1]["id"] == self.card_images[i2]["id"]:
            self.play_sound(self.snd_match)
        else:
            self.play_sound(self.snd_fail)
            b1.config(image=self.back_image)
            b2.config(image=self.back_image)
            self.opened[i1] = self.opened[i2] = False

        self.first = self.second = None
        self.lock = False

# --------  Проверка победы и перезапуск  --------
        if all(self.opened):
            self.game_won()

    def game_won(self):
        self.timer_running = False
        self.play_sound(self.snd_win)
        self.stop_background()
        t = int(time.time() - self.start_time)
        messagebox.showinfo("Победа!", f"Вы выиграли!\nХоды: {self.moves}\nВремя: {t} сек")
        if messagebox.askyesno("Игра окончена", "Хотите сыграть еще раз?"):
            self.restart_game()

    def restart_game(self):
        self.timer_running = False
        self.stop_background()
        if hasattr(self, 'field'):
            self.field.destroy()
        if hasattr(self, 'top'):
            self.top.destroy()
        self.first = self.second = None
        self.lock = False
        self.moves = 0
        self.create_menu()

# --------  Таймер  --------
    def update_timer(self):
        if self.timer_running:
            t = int(time.time() - self.start_time)
            self.timer_label.config(text=f"Время: {t} сек")
            self.root.after(1000, self.update_timer)

if __name__ == "__main__":
    root = tk.Tk()
    MemoryGame(root)
    root.mainloop()

