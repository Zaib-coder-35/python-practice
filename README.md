Number guessing game
====================

Run `python num_guess.py` from a terminal. Create an account with **Sign up**,
or choose **Login** to continue with an existing account. Each account keeps
its own best scores; a new account starts with an empty scoreboard.

Account credentials are stored locally in `record.txt`. New passwords are
stored as salted hashes; old plain-text records are upgraded after login.
Scores are stored per account in `scores.json`.