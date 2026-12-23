# 1. Think first: Try to solve a problem yourself before searching for help.
# 2. Understand everything: If you use Google to learn a syntax or method, understand what it does.
# 3. Improve gradually: Don't try to make everything perfect in the first version.

import random

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def user_name():
    while True:
        name = input("Enter your name: ")
        if not name:
            print("It is necessary.")
        else:
            return name
        
name = user_name()

def choose_difficulty():
    levels = {
        "1": ("Easy", 10),
        "easy": ("Easy", 10),
        "2": ("Medium", 7),
        "medium": ("Medium", 7),
        "3": ("Hard", 5),
        "hard": ("Hard", 5),
    }
    while True:
        print("\nSelect Difficulty:")
        print("1. Easy (10 chances)")
        print("2. Medium (7 chances)")
        print("3. Hard (5 chances)")
        choice = input("Enter difficulty (1/2/3): ").strip().lower()
        if choice in levels:
            return levels[choice]
        print("Invalid choice. Please enter 1, 2, or 3.")


def menu():
    with open(BASE_DIR / "menu.txt", "r") as file:
        print(file.read())

def rules():
    with open(BASE_DIR / "rules.txt", "r") as file:
        print(file.read())

def score():
    print("\n================ Score =================\n")
    print(f"{name} score: Not played yet")
    print("Computer score: Not played yet\n")

def user_play():
    level_name, max_chances = choose_difficulty()
    com_choice = random.randint(1, 100)
    chance = 0

    print(f"\nAlright {name} [{level_name} Mode], guess the number between 1 and 100. You have {max_chances} chances!")
    
    while chance < max_chances:
        try:
            user_guess = int(input(f"Attempt {chance + 1}/{max_chances} - Enter your guess: "))
        except ValueError:
            print("Oops!  That was not a valid number.  Try again...")

        if user_guess < 1 or user_guess > 100:
            print("Please guess a number between 1 and 100.")
            continue

        chance += 1
        
        if user_guess == com_choice:
            print(f"You win.\nYou guessed the number in {chance} chances.")
            break
        elif user_guess > com_choice:
            print("Too high.")
        elif user_guess < com_choice:
            if chance == max_chances:
                print("\nOops! You lose the game!")
            else:
                print("Too low.")
       
def com_play():
    print(f"\nThink of a number between 1 and 100, {name}.")
    print("Reply with 'H' (Too high), 'L' (Too low), or 'C' (Correct).")
    level_name, max_chances = choose_difficulty()
    lowest = 1
    highest = 100
    com_guess = random.randint(1, 100)
    chance = 0
    print(f"\nAlright {name} [{level_name} Mode]")
    
    while chance < max_chances:
        print(com_guess)
        user_replay = input(f"Is it {com_guess}? ").strip().capitalize()

        chance  += 1

        if user_replay in ("C", "Correct"):
            print(f"Computer win.\nComputer guees the number in {chance} chance.")
            break
        elif user_replay in ("H", "Too high", "High"):
            highest = com_guess - 1
            com_guess = random.randint(lowest, highest)
        elif user_replay in ( "L", "Too low", "Low"):
            if chance == max_chances:
                print("\nOops! Computer lose the game!")
            else:
                lowest = com_guess + 1
                com_guess = random.randint(lowest, highest)
        else:
            print("You entered an invalid value.")
            chance -= 1
    

def replay():
    while True:
        ask = input("\nDo you want to play again? (1. Yes/2. No): ").strip().lower()
        if ask in ("yes", "1"):
            return True
        elif ask in ("no", "2"):
            print("Thanks for playing.\n")
            return False
        else:
            print("Oops! That was invalid. Try again...")

def option():
    while True:
        play_option = input("Who will guess the number? (1. User/2. Computer): ").strip().lower()
        if play_option in ("user", "1"):
            user_play()
        elif play_option in ("computer", "2"):
            com_play()
        else:
            print("You entered an invalid value.")
            continue

        if not replay():
            break

def game():
    menu()
        
    while True:
        menu_input =  input("Enter your choice (1. Play game/2. View score/3. View rules/4. Exit): ").strip().lower()
        if menu_input in ("exit", "4"):
            return
        elif menu_input in ("play game", "1"):
            option()
            return
        elif menu_input in ("view score", "2"):
            score()
        elif menu_input in ("view rules", "3"):
            rules()
        else:
            print("You enterd invalid value")

game()