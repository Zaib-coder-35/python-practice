import json
import random
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
SCORE_FILE = BASE_DIR / "scores.json"
DIFFICULTIES = {
    "1": ("Easy", 10),
    "easy": ("Easy", 10),
    "2": ("Medium", 7),
    "medium": ("Medium", 7),
    "3": ("Hard", 5),
    "hard": ("Hard", 5),
}


def read_text(filename):
    with open(BASE_DIR / filename, "r", encoding="utf-8") as file:
        print(file.read())


def load_scores():
    empty_scores = {"Easy": None, "Medium": None, "Hard": None}

    if not SCORE_FILE.exists():
        return empty_scores

    try:
        with open(SCORE_FILE, "r", encoding="utf-8") as file:
            saved_scores = json.load(file)
        for level in empty_scores:
            value = saved_scores.get(level)
            if isinstance(value, int) and value > 0:
                empty_scores[level] = value
    except (json.JSONDecodeError, OSError):
        print("Could not read saved scores. Starting with an empty scoreboard.")

    return empty_scores


def save_scores(scores):
    try:
        with open(SCORE_FILE, "w", encoding="utf-8") as file:
            json.dump(scores, file, indent=4)
    except OSError:
        print("Could not save the scoreboard.")


def get_user_name():
    while True:
        name = input("Enter your name: ").strip()
        if name:
            return name
        print("It is necessary.")


def choose_difficulty():
    while True:
        print("\nSelect Difficulty:")
        print("1. Easy (10 chances)")
        print("2. Medium (7 chances)")
        print("3. Hard (5 chances)")

        choice = input("Enter difficulty (1/2/3): ").strip().lower()
        if choice in DIFFICULTIES:
            return DIFFICULTIES[choice]

        print("Invalid choice. Please enter 1, 2, or 3.")


def display_score(name, scores):
    print("\n================ Score =================")
    print(f"{name}'s best attempts:")

    for level in ("Easy", "Medium", "Hard"):
        result = scores[level]
        print(f"{level}: {result if result is not None else 'Not played yet'}")


def update_score(scores, level_name, attempts):
    current_best = scores[level_name]
    if current_best is None or attempts < current_best:
        scores[level_name] = attempts
        save_scores(scores)
        return True
    return False


def user_play(name, scores):
    level_name, max_chances = choose_difficulty()
    secret_number = random.randint(1, 100)

    print(
        f"\nAlright {name} [{level_name} Mode], guess the number "
        f"between 1 and 100. You have {max_chances} chances!"
    )

    attempt = 0
    while attempt < max_chances:
        try:
            user_guess = int(input(
                f"Attempt {attempt + 1}/{max_chances} - Enter your guess: "
            ))
        except ValueError:
            print("Oops! That was not a valid number. Try again...")
            continue

        if user_guess < 1 or user_guess > 100:
            print("Please guess a number between 1 and 100.")
            continue

        attempt += 1
        if user_guess == secret_number:
            print(f"You win.\nYou guessed the number in {attempt} chances.")
            if update_score(scores, level_name, attempt):
                print("New best score!")
            return
        if user_guess > secret_number:
            print("Too high.")
        else:
            print("Too low.")

    print("\nOops! You lose the game!")
    print(f"The number was {secret_number}.")


def normalize_computer_feedback(feedback):
    feedback = feedback.upper()
    if feedback in ("C", "CORRECT"):
        return "correct"
    if feedback in ("H", "TOO HIGH", "HIGH"):
        return "high"
    if feedback in ("L", "TOO LOW", "LOW"):
        return "low"
    return None


def com_play(name, scores):
    print(f"\nThink of a number between 1 and 100, {name}.")
    print("Reply with 'H' (Too high), 'L' (Too low), or 'C' (Correct).")

    level_name, max_chances = choose_difficulty()
    lowest = 1
    highest = 100
    com_guess = random.randint(lowest, highest)

    print(f"\nAlright {name} [{level_name} Mode]")

    attempt = 0
    while attempt < max_chances:
        print(com_guess)
        raw_feedback = input(f"Is it {com_guess}? ").strip()
        feedback = normalize_computer_feedback(raw_feedback)

        if feedback is None:
            print("You entered an invalid value.")
            continue

        attempt += 1
        if feedback == "correct":
            print(
                f"Computer wins.\nComputer guessed the number "
                f"in {attempt} chances."
            )
            if update_score(scores, level_name, attempt):
                print("New computer best score!")
            return

        if feedback == "high":
            highest = com_guess - 1
        else:
            lowest = com_guess + 1

        if lowest > highest:
            print("\nThose answers are inconsistent. The computer loses!")
            return

        com_guess = random.randint(lowest, highest)

    print("\nOops! The computer loses the game!")


def replay():
    while True:
        answer = input(
            "\nDo you want to play again? (1. Yes/2. No): "
        ).strip().lower()
        if answer in ("yes", "1"):
            return True
        if answer in ("no", "2"):
            print("Thanks for playing.\n")
            return False
        print("Oops! That was invalid. Try again...")


def play_session(name, scores):
    while True:
        choice = input(
            "Who will guess the number? (1. User/2. Computer): "
        ).strip().lower()

        if choice in ("user", "1"):
            user_play(name, scores)
        elif choice in ("computer", "2"):
            com_play(name, scores)
        else:
            print("You entered an invalid value.")
            continue

        if not replay():
            return


def game():
    name = get_user_name()
    scores = load_scores()

    while True:
        read_text("menu.txt")
        choice = input(
            "Enter your choice "
            "(1. Play game/2. View score/3. View rules/4. Exit): "
        ).strip().lower()

        if choice in ("exit", "4"):
            return
        if choice in ("play game", "1"):
            play_session(name, scores)
        elif choice in ("view score", "2"):
            display_score(name, scores)
        elif choice in ("view rules", "3"):
            read_text("rules.txt")
        else:
            print("You entered invalid value.")


if __name__ == "__main__":
    game()
