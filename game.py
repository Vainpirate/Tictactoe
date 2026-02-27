# game.py

class TicTacToe:
    def __init__(self):
        self.board = [" "] * 9

    def available_moves(self):
        return [i for i in range(9) if self.board[i] == " "]

    def make_move(self, position, player):
        if self.board[position] == " ":
            self.board[position] = player
            return True
        return False

    def undo_move(self, position):
        self.board[position] = " "

    def check_winner(self):
        win_conditions = [
            [0,1,2],[3,4,5],[6,7,8],
            [0,3,6],[1,4,7],[2,5,8],
            [0,4,8],[2,4,6]
        ]

        for a,b,c in win_conditions:
            if self.board[a] == self.board[b] == self.board[c] and self.board[a] != " ":
                return self.board[a]

        if " " not in self.board:
            return "Draw"

        return None