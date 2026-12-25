import getpass
import hashlib
import hmac
import json
import random
import secrets
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
SCORE_FILE = BASE_DIR / "scores.json"
RECORD_FILE = BASE_DIR / "record.txt"
PASSWORD_HASH_ITERATIONS = 600_000
DIFFICULTIES = {
    "1": ("Easy", 10),
    "easy": ("Easy", 10),
    "2": ("Medium", 7),
    "medium": ("Medium", 7),
    "3": ("Hard", 5),
    "hard": ("Hard", 5),
}


class UserAuth:
    def __init__(self, record_file=RECORD_FILE):
        self.record_file = record_file

    def _load_accounts(self):
        if not self.record_file.exists():
            return {}

        accounts = {}
        try:
            with self.record_file.open("r", encoding="utf-8") as file:
                invalid_record_found = False
                for line in file:
                    record = line.rstrip("\r\n")
                    if not record:
                        continue
                    user_name, separator, credentials = record.partition(":")
                    if not separator or not user_name or not credentials:
                        invalid_record_found = True
                        continue

                    parts = credentials.split(":")
                    if (
                        len(parts) == 2
                        and len(parts[0]) == 32
                        and len(parts[1]) == 64
                    ):
                        accounts[user_name] = (parts[0], parts[1])
                    else:
                        accounts[user_name] = (None, credentials)
                if invalid_record_found:
                    print("Some invalid account records were skipped.")
        except OSError:
            print("Could not read account records.")
            return None
        return accounts

    @staticmethod
    def _password_hash(password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
        ).hex()

    def _save_account(self, user_name, salt, password_hash):
        try:
            with self.record_file.open("a", encoding="utf-8") as file:
                file.write(f"{user_name}:{salt.hex()}:{password_hash}\n")
        except OSError:
            print("Could not save the account.")
            return False
        return True

    def _upgrade_legacy_accounts(self, accounts):
        upgraded_accounts = {}
        for user_name, (salt_hex, saved_hash) in accounts.items():
            if salt_hex is None:
                salt = secrets.token_bytes(16)
                saved_hash = self._password_hash(saved_hash, salt)
                salt_hex = salt.hex()
            upgraded_accounts[user_name] = (salt_hex, saved_hash)

        try:
            with self.record_file.open("w", encoding="utf-8") as file:
                for user_name, (salt_hex, saved_hash) in upgraded_accounts.items():
                    file.write(f"{user_name}:{salt_hex}:{saved_hash}\n")
        except OSError:
            print("Could not upgrade the old account records.")
            return False
        return True

    def sign_up(self):
        accounts = self._load_accounts()
        if accounts is None:
            return None

        user_name = input("Username: ").strip()
        if not user_name or ":" in user_name:
            print("Username cannot be empty or contain ':'.")
            return None
        if user_name in accounts:
            print("Username already exists.")
            return None

        password = getpass.getpass("Password: ")
        if not password:
            print("Password cannot be empty.")
            return None
        if password != getpass.getpass("Confirm password: "):
            print("Passwords do not match.")
            return None

        salt = secrets.token_bytes(16)
        password_hash = self._password_hash(password, salt)
        if self._save_account(user_name, salt, password_hash):
            print("Sign up successful. Welcome!")
            return user_name
        return None

    def login(self):
        accounts = self._load_accounts()
        if accounts is None:
            return None

        user_name = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        saved_account = accounts.get(user_name)
        if saved_account is None:
            print("Incorrect username or password.")
            return None

        salt_hex, saved_hash = saved_account
        if salt_hex is None:
            password_matches = hmac.compare_digest(password, saved_hash)
        else:
            try:
                salt = bytes.fromhex(salt_hex)
            except ValueError:
                print("Account record is invalid. Please contact the game owner.")
                return None
            password_hash = self._password_hash(password, salt)
            password_matches = hmac.compare_digest(password_hash, saved_hash)
        if not password_matches:
            print("Incorrect username or password.")
            return None

        if any(salt is None for salt, _ in accounts.values()):
            self._upgrade_legacy_accounts(accounts)
        print(f"Login successful. Welcome back, {user_name}!")
        return user_name

    def delete_account(self, user_name):
        accounts = self._load_accounts()
        if accounts is None:
            return False

        saved_account = accounts.get(user_name)
        if saved_account is None:
            print("Your account could not be found.")
            return False

        password = getpass.getpass("Enter your password to confirm: ")
        salt_hex, saved_hash = saved_account
        if salt_hex is None:
            password_matches = hmac.compare_digest(password, saved_hash)
        else:
            try:
                salt = bytes.fromhex(salt_hex)
            except ValueError:
                print("Account record is invalid. Please contact the game owner.")
                return False
            password_hash = self._password_hash(password, salt)
            password_matches = hmac.compare_digest(password_hash, saved_hash)

        if not password_matches:
            print("Incorrect password. Account was not deleted.")
            return False

        confirmation = input(
            "This permanently deletes your account and scores. Type DELETE: "
        ).strip()
        if confirmation != "DELETE":
            print("Account deletion cancelled.")
            return False

        try:
            with self.record_file.open("w", encoding="utf-8") as file:
                for name, (saved_salt, saved_password_hash) in accounts.items():
                    if name == user_name:
                        continue
                    if saved_salt is None:
                        file.write(f"{name}:{saved_password_hash}\n")
                    else:
                        file.write(
                            f"{name}:{saved_salt}:{saved_password_hash}\n"
                        )
        except OSError:
            print("Could not delete the account.")
            return False

        print(f"Account '{user_name}' has been deleted.")
        return True

    def run(self):
        while True:
            choice = input("1. Sign up / 2. Login / 3. Exit: ").strip().lower()
            if choice in ("1", "sign up", "signup"):
                user_name = self.sign_up()
                if user_name is not None:
                    return user_name
            elif choice in ("2", "login"):
                user_name = self.login()
                if user_name is not None:
                    return user_name
            elif choice in ("3", "exit"):
                return None
            else:
                print("Invalid choice.")


def read_text(filename):
    with open(BASE_DIR / filename, "r", encoding="utf-8") as file:
        print(file.read())


def _read_score_data():
    if not SCORE_FILE.exists():
        return {"users": {}}

    try:
        with SCORE_FILE.open("r", encoding="utf-8") as file:
            saved_scores = json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Could not read saved scores. Starting with an empty scoreboard.")
        return {"users": {}}

    if not isinstance(saved_scores, dict):
        print("Could not read saved scores. Starting with an empty scoreboard.")
        return {"users": {}}
    if isinstance(saved_scores.get("users"), dict):
        return saved_scores

    # Keep the old shared scoreboard, but do not assign it to any new account.
    legacy_scores = {
        level: saved_scores[level]
        for level in ("Easy", "Medium", "Hard")
        if level in saved_scores
    }
    return {"_legacy_scores": legacy_scores, "users": {}}


def load_scores(user_name):
    empty_scores = {"Easy": None, "Medium": None, "Hard": None}
    saved_scores = _read_score_data()["users"].get(user_name, {})
    if not isinstance(saved_scores, dict):
        print("Could not read this player's scores. Starting with an empty scoreboard.")
        return empty_scores

    for level in empty_scores:
        value = saved_scores.get(level)
        if isinstance(value, int) and value > 0:
            empty_scores[level] = value

    return empty_scores


def save_scores(user_name, scores):
    score_data = _read_score_data()
    score_data["users"][user_name] = scores
    try:
        with SCORE_FILE.open("w", encoding="utf-8") as file:
            json.dump(score_data, file, indent=4)
    except OSError:
        print("Could not save the scoreboard.")


def delete_scores(user_name):
    score_data = _read_score_data()
    if user_name not in score_data["users"]:
        return True

    del score_data["users"][user_name]
    try:
        with SCORE_FILE.open("w", encoding="utf-8") as file:
            json.dump(score_data, file, indent=4)
    except OSError:
        print("Could not delete the player's saved scores.")
        return False
    return True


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


def update_score(user_name, scores, level_name, attempts):
    current_best = scores[level_name]
    if current_best is None or attempts < current_best:
        scores[level_name] = attempts
        save_scores(user_name, scores)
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
            if update_score(name, scores, level_name, attempt):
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
            if update_score(name, scores, level_name, attempt):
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
    auth = UserAuth()
    name = auth.run()
    if name is None:
        print("Goodbye.")
        return
    scores = load_scores(name)

    while True:
        read_text("menu.txt")
        choice = input(
            "Enter your choice "
            "(1. Play game/2. View score/3. View rules/"
            "4. Delete account/5. Exit): "
        ).strip().lower()

        if choice in ("exit", "5"):
            return
        if choice in ("play game", "1"):
            play_session(name, scores)
        elif choice in ("view score", "2"):
            display_score(name, scores)
        elif choice in ("view rules", "3"):
            read_text("rules.txt")
        elif choice in ("delete account", "4"):
            if auth.delete_account(name):
                if delete_scores(name):
                    print("All data for your account has been deleted.")
                return
        else:
            print("You entered invalid value.")


if __name__ == "__main__":
    game()
