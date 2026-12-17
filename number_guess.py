import random

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def rules():
    with open(BASE_DIR / "rules.txt", "r") as file:
        print(file.read())

def user_name():
    while True:
        name = input("Enter your name: ")
        if name == "":
            print("It is necessary.")
        else:
            return name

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
            print("Computer win")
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

def condition():
    while True:
        user_input = input("Do you want to play again? (Yes/No): ").strip().lower()
        if user_input == "yes":
            option()
            break
        elif user_input == "no":
            print("Thanks for playing.")
            break
        else:
            print("You enterd invalid value.")

def option():
    while True:
        play_option = input("Who will estimate the number? (User/Computer): ").strip().lower()
        if play_option == "user":
            user_play()
            condition()
            break
        elif play_option == "computer":
            com_play()
            condition()
            break
        else:
            print("You enterd invalid value")

def menu():
    user_name()
    print("MAIN MENU\nPlay game\nView rules\nExit")
    while True:
        menu_input =  input("Enter your choice (Play game/View rules/Exit): ").strip().lower()
        if menu_input == "exit":
            return
        elif menu_input == "view rules":
            rules()
        elif menu_input == "play game":
            option()
            return
        else:
            print("You enterd invalid value")
    
menu()

