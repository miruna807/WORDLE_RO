print("CODUL A PORNIT")

def load_words():
    with open("cuvinte.txt", "r", encoding="utf-8") as file:
        words = file.readlines()

    words = [word.strip().lower() for word in words]

    return words


words = load_words()

print(words)
print(len(words))