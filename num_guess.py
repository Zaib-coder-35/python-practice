# 1. Think first: Try to solve a problem yourself before searching for help.
# 2. Understand everything: If you use Google to learn a syntax or method, understand what it does.
# 3. Improve gradually: Don't try to make everything perfect in the first version.

import random

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def user_name():
    while True:
        name = input("Enter your name: ")
        if name == "":
            print("It is necessary.")
        else:
            return name
        
name = user_name()

def menu():
    with open(BASE_DIR / "menu.txt", "r") as file:
        print(file.read())

def rules():
    with open(BASE_DIR / "rules.txt", "r") as file:
        print(file.read())

def score():
    user_score = 0
    com_score = 0
    print("\n================ Score =================\n")
    print(f"{name} score: Not played yet")
    print("Computer score: Not played yet\n")

def user_play():
    com_choice = random.randint(1, 100)
    chance = 1
    
    while True:
        while True:
            try:
                user_guess = int(input("Enter your guess: "))
                break
            except ValueError:
                print("Oops!  That was no valid number.  Try again...")
        if user_guess == com_choice:
            user_score += 1
            print("You win.")
            break
        elif user_guess > com_choice:
            print("To high.")
            chance += 1
        elif user_guess < com_choice:
            print("To low.")
            chance += 1
        else:
            print("You enterd invalid value.")
    print(f"You guees the number in {chance} chance.")
       
def com_play():
    lowest = 1
    highest = 100
    com_guess = random.randint(1, 100)
    chance = 1

    while True:
        print(com_guess)
        user_replay = input("").strip().capitalize()
        if user_replay == "Correct":
            com_score +=1
            print("Computer win")
            score()
            break
        elif user_replay == "To high":
            highest = com_guess - 1
            com_guess = random.randint(lowest, highest)
            chance += 1
        elif user_replay == "To low":
            lowest = com_guess + 1
            com_guess = random.randint(lowest, highest)
            chance += 1
        else:
            print("You enterd invalid vale.")
    print(f"Computer guees the number in {chance} chance.")

def option():
    while True:
        play_option = input("Who will estimate the number? (User/Computer): ").strip().lower()
        if play_option == "user":
            user_play()
        elif play_option == "computer":
            com_play()
        else:
            print("You enterd invalid value")
            continue

def game():
    menu()
        
    while True:
        menu_input =  input("Enter your choice (Play game/View score/View rules/Exit): ").strip().lower()
        if menu_input == "exit":
            return
        elif menu_input == "view score":
            score()
        elif menu_input == "view rules":
            rules()
        elif menu_input == "play game":
            option()
            return
        else:
            print("You enterd invalid value")

game()