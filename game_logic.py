
from pathlib import Path
import random
import unicodedata
import json


# ==================================================
# 1. NORMALIZAREA CUVINTELOR
# ==================================================

def normalize_word(word):
    """
    Transforma cuvantul in litere mici si elimina diacriticele.
    Exemplu: paine -> paine, câine -> caine.
    """
    word = word.strip().lower()
    word = unicodedata.normalize("NFD", word)

    word = "".join(
        letter for letter in word
        if not unicodedata.combining(letter)
    )

    return word


# ==================================================
# 2. INCARCAREA CUVINTELOR
# ==================================================

def load_words():
    """
    Incarca lista cuvintelor care pot fi alese ca solutii.
    """
    file_path = Path(__file__).parent / "cuvinte.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        words = [
            normalize_word(word)
            for word in file
            if word.strip()
        ]

    words = sorted(set(
        word for word in words
        if len(word) == 5 and word.isalpha()
    ))

    return words


def load_valid_words():
    """
    Incarca dictionarul mare cu toate cuvintele acceptate
    ca incercari.
    """
    file_path = Path(__file__).parent / "cuvinte_valide.txt"

    valid_words = set()

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            word = normalize_word(line)

            if len(word) == 5 and word.isalpha():
                valid_words.add(word)

    return valid_words.union(load_words())


# ==================================================
# 3. ALEGEREA SI VALIDAREA CUVINTELOR
# ==================================================

def choose_word(words):
    return random.choice(words)


def check_word(word, valid_words):
    word = normalize_word(word)

    if len(word) != 5:
        return False

    if word not in valid_words:
        return False

    return True


# ==================================================
# 4. COMPARAREA CUVINTELOR
# ==================================================

def compare_words(guess, secret_word):
    """
    Returneaza:
    correct = litera corecta pe pozitia corecta
    present = litera exista, dar pe alta pozitie
    absent = litera nu este disponibila in cuvant
    """

    result = ["absent"] * 5
    remaining_letters = list(secret_word)

    # Verificam mai intai literele corecte
    for i in range(5):
        if guess[i] == secret_word[i]:
            result[i] = "correct"
            remaining_letters[i] = None

    # Verificam apoi literele existente pe alta pozitie
    for i in range(5):
        if result[i] != "correct":
            if guess[i] in remaining_letters:
                result[i] = "present"
                remaining_letters.remove(guess[i])

    return result


# ==================================================
# 5. VERIFICAREA VICTORIEI SI TERMINARII JOCULUI
# ==================================================

def is_win(guess, secret_word):
    return guess == secret_word


def is_game_over(attempts, won):
    return won or attempts >= 6


# ==================================================
# 6. GESTIONAREA STATISTICILOR
# ==================================================

def create_stats():
    """
    Creeaza structura initiala a statisticilor.
    """

    return {
        "games_played": 0,
        "wins": 0,
        "losses": 0,
        "win_percentage": 0,
        "guess_distribution": {
            "1": 0,
            "2": 0,
            "3": 0,
            "4": 0,
            "5": 0,
            "6": 0
        }
    }


def load_stats():
    """
    Citeste statisticile din fisierul JSON.
    Daca fisierul nu exista, creeaza statistici initiale.
    """

    file_path = Path(__file__).parent / "statistici.json"

    if not file_path.exists():
        return create_stats()

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            stats = json.load(file)

        return stats

    except (json.JSONDecodeError, OSError):
        return create_stats()


def save_stats(stats):
    """
    Salveaza statisticile in fisierul JSON.
    """

    file_path = Path(__file__).parent / "statistici.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(stats, file, indent=4, ensure_ascii=False)


def update_stats(stats, won, attempts):
    """
    Actualizeaza statisticile dupa terminarea unei partide.
    """

    stats["games_played"] += 1

    if won:
        stats["wins"] += 1
        stats["guess_distribution"][str(attempts)] += 1

    else:
        stats["losses"] += 1

    stats["win_percentage"] = round(
        (stats["wins"] / stats["games_played"]) * 100,
        2
    )

    return stats


# ==================================================
# 7. CLASA PRINCIPALA A JOCULUI
# ==================================================

class WordleGame:

    def __init__(self, words, valid_words):
        """
        Initializeaza o partida noua.
        """

        if not words:
            raise ValueError("Lista de cuvinte pentru solutii este goala.")

        self.words = words
        self.valid_words = valid_words

        self.new_game()

    def new_game(self):
        """
        Porneste o partida noua si reseteaza datele partidei.
        Statisticile anterioare nu sunt sterse.
        """

        self.secret_word = choose_word(self.words)
        self.attempts = 0
        self.guesses = []
        self.results = []
        self.won = False
        self.game_over = False
        self.stats_recorded = False

        return self.secret_word

    def make_guess(self, word):
        """
        Proceseaza cuvantul introdus de jucator.
        """

        word = normalize_word(word)

        # Verificam daca partida s-a terminat
        if self.game_over:
            return {
                "valid": False,
                "message": "Jocul s-a terminat"
            }

        # Verificam daca acel cuvant este valid
        if not check_word(word, self.valid_words):
            return {
                "valid": False,
                "message": "Cuvant invalid. Introdu un cuvant valid de 5 litere."
            }

        # Verificam daca acel cuvant a fost deja introdus
        if word in self.guesses:
            return {
                "valid": False,
                "message": "Ai introdus deja acest cuvant."
            }

        # Inregistram incercarea
        self.attempts += 1
        self.guesses.append(word)

        # Comparam cuvantul cu cel secret
        result = compare_words(word, self.secret_word)
        self.results.append(result)

        # Verificam victoria
        self.won = is_win(word, self.secret_word)

        # Verificam daca partida s-a terminat
        self.game_over = is_game_over(
            self.attempts,
            self.won
        )

        # Actualizam statisticile o singura data
        if self.game_over and not self.stats_recorded:
            stats = load_stats()

            stats = update_stats(
                stats,
                self.won,
                self.attempts
            )

            save_stats(stats)
            self.stats_recorded = True

        # Construim rezultatul pentru interfata
        response = {
            "valid": True,
            "guess": word,
            "result": result,
            "won": self.won,
            "game_over": self.game_over,
            "attempts": self.attempts,
            "remaining_attempts": 6 - self.attempts
        }

        # Daca jucatorul a pierdut, dezvaluim cuvantul secret
        if self.game_over and not self.won:
            response["secret_word"] = self.secret_word

        return response

    def get_stats(self):
        """
        Returneaza statisticile salvate.
        """

        return load_stats()

    def get_game_state(self):
        """
        Returneaza starea actuala a partidei.
        Utila pentru interfata grafica.
        """

        return {
            "attempts": self.attempts,
            "remaining_attempts": 6 - self.attempts,
            "guesses": self.guesses.copy(),
            "results": [result.copy() for result in self.results],
            "won": self.won,
            "game_over": self.game_over,
            "secret_word": self.secret_word if self.game_over else None
        }


# ==================================================
# 8. MODUL DE JOC IN TERMINAL
# ==================================================

def play_in_terminal():

    words = load_words()
    valid_words = load_valid_words()

    game = WordleGame(words, valid_words)

    print("\n================================")
    print("          WORDLE ROMANESC")
    print("================================")
    print("Ghici cuvantul de 5 litere!")
    print("Ai maximum 6 incercari.")
    print("")

    while True:

        while not game.game_over:

            guess = input(
                f"\nIncercarea {game.attempts + 1}/6: "
            )

            response = game.make_guess(guess)

            # Afisam mesajul daca introducerea nu este valida
            if not response["valid"]:
                print(response["message"])
                continue

            # Afisam rezultatul literelor
            print("Rezultat:", response["result"])

            print(
                "Incercari ramase:",
                response["remaining_attempts"]
            )

            if response["won"]:
                print("\nFelicitari! Ai ghicit cuvantul!")
                break

            if response["game_over"]:
                print("\nAi pierdut!")
                print(
                    "Cuvantul secret era:",
                    response["secret_word"]
                )
                break

        # Afisam statisticile
        stats = game.get_stats()

        print("\n========== STATISTICI ==========")
        print("Jocuri jucate:", stats["games_played"])
        print("Victorii:", stats["wins"])
        print("Infrangeri:", stats["losses"])
        print("Procent victorii:", stats["win_percentage"], "%")
        print("Distributia victoriilor:")
        print(stats["guess_distribution"])

        # Intrebam daca jucatorul doreste o partida noua
        answer = input(
            "\nVrei sa joci din nou? (da/nu): "
        ).strip().lower()

        if answer not in ["da", "d", "yes", "y"]:
            print("\nMultumim ca ai jucat!")
            break

        game.new_game()


# ==================================================
# 9. RULAM JOCUL DOAR DACA FISIERUL ESTE EXECUTAT DIRECT
# ==================================================

if __name__ == "__main__":
    play_in_terminal()