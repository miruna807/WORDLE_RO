import tkinter as tk
from tkinter import messagebox

from game_logic import WordleGame, load_words, load_valid_words, load_stats


# Culori
BACKGROUND = "#121417"
CARD_COLOR = "#1E2329"
GREEN = "#538D4E"
YELLOW = "#B59F3B"
GRAY = "#3A3A3C"
WHITE = "#FFFFFF"
LIGHT_GRAY = "#B8B8B8"

# Ordinea culorilor: verde este mai important decat galben,
# iar galben este mai important decat gri.
COLOR_PRIORITY = {
    "absent": 1,
    "present": 2,
    "correct": 3
}

RESULT_COLORS = {
    "absent": GRAY,
    "present": YELLOW,
    "correct": GREEN
}


class WordleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Wordle RO")
        self.root.geometry("850x720")
        self.root.configure(bg=BACKGROUND)
        self.root.resizable(False, False)

        self.game = None
        self.tiles = []
        self.keyboard_buttons = {}
        self.keyboard_colors = {}

        self.show_main_menu()

    def clear_window(self):
        """Sterge elementele afisate in fereastra."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_button(self, parent, text, command, color=CARD_COLOR):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Rubik", 11, "bold"),
            bg=color,
            fg=WHITE,
            activebackground=GREEN,
            activeforeground=WHITE,
            width=23,
            height=2,
            relief="flat",
            bd=0,
            cursor="hand2",
            takefocus=True
        )

    # MENIUL PRINCIPAL
    def show_main_menu(self):
        self.clear_window()

        tk.Label(
            self.root,
            text="WORDLE",
            font=("Segoe UI", 60, "bold"),
            bg=BACKGROUND,
            fg=WHITE
        ).pack(pady=(65, 5))

        tk.Label(
            self.root,
            text="RO",
            font=("Rubik", 25, "bold"),
            bg=BACKGROUND,
            fg=GREEN
        ).pack(pady=(0, 12))

        tk.Label(
            self.root,
            text="Cinci litere, șase șanse, un singur cuvânt.",
            font=("Rubik", 12),
            bg=BACKGROUND,
            fg=LIGHT_GRAY
        ).pack(pady=8)

        buttons = tk.Frame(self.root, bg=BACKGROUND)
        buttons.pack(pady=22)

        self.create_button(
            buttons, "JOC NOU", self.start_game, GREEN
        ).pack(pady=7)

        self.create_button(
            buttons, "STATISTICI", self.show_statistics
        ).pack(pady=7)

        self.create_button(
            buttons, "CUM SE JOACA?", self.show_instructions
        ).pack(pady=7)

        self.create_button(
            buttons, "IESIRE", self.exit_game
        ).pack(pady=7)

        tk.Label(
            self.root,
            text="WORDLE RO | Stoica Natalia, Oprea Miruna",
            font=("Rubik", 9),
            bg=BACKGROUND,
            fg=GRAY
        ).pack(side="bottom", pady=12)

    # ECRANUL JOCULUI
    def show_game_screen(self):
        self.clear_window()

        # La fiecare joc nou, tastatura incepe fara culori.
        self.keyboard_buttons = {}
        self.keyboard_colors = {}

        tk.Label(
            self.root,
            text="WORDLE RO",
            font=("Rubik", 24, "bold"),
            bg=BACKGROUND,
            fg=WHITE
        ).pack(pady=(10, 2))

        tk.Label(
            self.root,
            text="Introdu un cuvant de 5 litere. Ai 6 incercari.",
            font=("Rubik", 10),
            bg=BACKGROUND,
            fg=LIGHT_GRAY
        ).pack(pady=(0, 4))

        self.attempts_label = tk.Label(
            self.root,
            text="Incercari ramase: 6",
            font=("Rubik", 11, "bold"),
            bg=BACKGROUND,
            fg=WHITE
        )
        self.attempts_label.pack(pady=3)

        # Tabla de joc
        board = tk.Frame(self.root, bg=BACKGROUND)
        board.pack(pady=4)

        self.tiles = []

        for row in range(6):
            tile_row = []

            for col in range(5):
                tile = tk.Label(
                    board,
                    text="",
                    font=("Rubik", 16, "bold"),
                    bg=CARD_COLOR,
                    fg=WHITE,
                    width=3,
                    height=1,
                    relief="solid",
                    bd=2
                )
                tile.grid(row=row, column=col, padx=3, pady=3)
                tile_row.append(tile)

            self.tiles.append(tile_row)

        # Caseta pentru introducerea cuvantului
        input_frame = tk.Frame(self.root, bg=BACKGROUND)
        input_frame.pack(pady=(6, 3))

        self.word_entry = tk.Entry(
            input_frame,
            font=("Rubik", 17, "bold"),
            justify="center",
            width=12,
            bg="white",
            fg="black",
            insertbackground="black",
            relief="solid",
            bd=2,
            state="normal",
            takefocus=True
        )
        self.word_entry.pack()
        self.word_entry.bind("<Return>", self.check_word)

        # Tastatura virtuala
        self.create_virtual_keyboard()

        self.check_button = self.create_button(
            self.root, "VERIFICA", self.check_word, GREEN
        )
        self.check_button.pack(pady=4)

        self.result_label = tk.Label(
            self.root,
            text="",
            font=("Rubik", 10, "bold"),
            bg=BACKGROUND,
            fg=WHITE
        )
        self.result_label.pack(pady=2)

        self.create_button(
            self.root, "INAPOI LA MENIU", self.show_main_menu
        ).pack(pady=(2, 6))

        self.root.after(150, self.word_entry.focus_set)

    # CONSTRUIREA TASTATURII VIRTUALE
    def create_virtual_keyboard(self):
        keyboard_frame = tk.Frame(self.root, bg=BACKGROUND)
        keyboard_frame.pack(pady=4)

        rows = [
            list("QWERTYUIOP"),
            list("ASDFGHJKL"),
            list("ZXCVBNM")
        ]

        for row_number, letters in enumerate(rows):
            row_frame = tk.Frame(keyboard_frame, bg=BACKGROUND)
            row_frame.pack(pady=2)

            # Pe ultimul rand adaugam butoanele de stergere si Enter.
            if row_number == 2:
                self.create_special_key(
                    row_frame, "STERGE", self.delete_letter, width=7
                ).pack(side="left", padx=2)

            for letter in letters:
                key = tk.Button(
                    row_frame,
                    text=letter,
                    font=("Rubik", 10, "bold"),
                    width=3,
                    height=1,
                    bg=CARD_COLOR,
                    fg=WHITE,
                    activebackground=GREEN,
                    activeforeground=WHITE,
                    relief="flat",
                    bd=0,
                    cursor="hand2",
                    command=lambda value=letter: self.insert_letter(value)
                )
                key.pack(side="left", padx=2)
                self.keyboard_buttons[letter] = key
                self.keyboard_colors[letter] = 0

            if row_number == 2:
                self.create_special_key(
                    row_frame, "ENTER", self.check_word, width=7
                ).pack(side="left", padx=2)

    def create_special_key(self, parent, text, command, width):
        return tk.Button(
            parent,
            text=text,
            font=("Rubik", 9, "bold"),
            width=width,
            height=1,
            bg="#666666",
            fg=WHITE,
            activebackground="#888888",
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=command
        )

    # ADAUGA O LITERA DIN TASTATURA VIRTUALA
    def insert_letter(self, letter):
        if self.word_entry["state"] == "disabled":
            return

        current_word = self.word_entry.get()

        if len(current_word) < 5:
            self.word_entry.insert(tk.END, letter)
            self.word_entry.focus_set()

    # STERGE ULTIMA LITERA
    def delete_letter(self):
        if self.word_entry["state"] == "disabled":
            return

        current_word = self.word_entry.get()

        if current_word:
            self.word_entry.delete(len(current_word) - 1, tk.END)

        self.word_entry.focus_set()

    # ACTUALIZEAZA CULORILE LITERELOR DE PE TASTATURA
    def update_virtual_keyboard(self, guess, result):
        for letter, status in zip(guess.upper(), result):
            new_priority = COLOR_PRIORITY[status]
            old_priority = self.keyboard_colors.get(letter, 0)

            # Nu lasam o litera verde sa devina ulterior galbena sau gri.
            if new_priority > old_priority:
                self.keyboard_colors[letter] = new_priority
                self.keyboard_buttons[letter].config(
                    bg=RESULT_COLORS[status]
                )

    # VERIFICAREA CUVANTULUI
    def check_word(self, event=None):
        if self.word_entry["state"] == "disabled":
            return

        guess = self.word_entry.get().strip()

        if not guess:
            self.result_label.config(
                text="Scrie mai intai un cuvant.",
                fg=YELLOW
            )
            self.word_entry.focus_set()
            return

        response = self.game.make_guess(guess)

        if not response["valid"]:
            messagebox.showwarning(
                "Cuvant invalid",
                response["message"],
                parent=self.root
            )
            self.word_entry.delete(0, tk.END)
            self.word_entry.focus_set()
            return

        result = response["result"]
        guess = response["guess"].upper()
        row = response["attempts"] - 1

        # Coloram casutele de pe tabla.
        for col in range(5):
            color = RESULT_COLORS[result[col]]

            self.tiles[row][col].config(
                text=guess[col],
                bg=color,
                fg=WHITE
            )

        # Actualizam si tastatura virtuala.
        self.update_virtual_keyboard(guess, result)

        self.attempts_label.config(
            text="Incercari ramase: " +
                 str(response["remaining_attempts"])
        )

        self.word_entry.delete(0, tk.END)

        if response["won"]:
            self.result_label.config(
                text="Felicitari! Ai ghicit cuvantul!",
                fg=GREEN
            )
            self.end_game()

        elif response["game_over"]:
            self.result_label.config(
                text="Ai pierdut! Cuvantul era: " +
                     response["secret_word"].upper(),
                fg=YELLOW
            )
            self.end_game()
        else:
            self.word_entry.focus_set()

    # FINALUL JOCULUI
    def end_game(self):
        self.word_entry.config(state="disabled")
        self.check_button.config(state="disabled")

        self.create_button(
            self.root, "JOACA DIN NOU", self.start_game, GREEN
        ).pack(pady=3)

    # PORNIREA UNEI PARTIDE
    def start_game(self):
        try:
            if self.game is None:
                words = load_words()
                valid_words = load_valid_words()
                self.game = WordleGame(words, valid_words)
            else:
                self.game.new_game()

            self.show_game_screen()

        except Exception as error:
            messagebox.showerror(
                "Eroare la pornirea jocului",
                "Nu am putut porni jocul.\n\n" + str(error),
                parent=self.root
            )

    # STATISTICI
    def show_statistics(self):
        try:
            stats = load_stats()

            text = (
                "STATISTICI WORDLE\n\n"
                "Jocuri jucate: " + str(stats["games_played"]) + "\n"
                "Victorii: " + str(stats["wins"]) + "\n"
                "Infrangeri: " + str(stats["losses"]) + "\n"
                "Procent victorii: " + str(stats["win_percentage"]) + "%\n\n"
                "DISTRIBUTIA VICTORIILOR\n"
            )

            for attempts, number in stats["guess_distribution"].items():
                text += (
                    str(attempts) + " incercari: " +
                    str(number) + " victorii\n"
                )

            messagebox.showinfo("Statistici", text, parent=self.root)

        except Exception as error:
            messagebox.showerror(
                "Eroare",
                "Nu am putut incarca statisticile.\n\n" + str(error),
                parent=self.root
            )

    # INSTRUCTIUNI
    def show_instructions(self):
        instructions = (
            "REGULILE JOCULUI\n\n"
            "1. Trebuie sa ghicesti un cuvant de 5 litere.\n"
            "2. Ai la dispozitie maximum 6 incercari.\n"
            "3. Verde = litera corecta, pe pozitia corecta.\n"
            "4. Galben = litera exista, dar pe alta pozitie.\n"
            "5. Gri = litera nu exista in cuvant.\n\n"
        )
        messagebox.showinfo(
            "Cum se joaca?",
            instructions,
            parent=self.root
        )

    # IESIRE
    def exit_game(self):
        answer = messagebox.askyesno(
            "Iesire",
            "Esti sigur ca vrei sa inchizi jocul?",
            parent=self.root
        )
        if answer:
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = WordleApp(root)
    root.mainloop()
