# ai.py

import math

def alphabeta(game, alpha, beta, maximizing):

    winner = game.check_winner()

    if winner == "X":
        return 1
    elif winner == "O":
        return -1
    elif winner == "Draw":
        return 0

    if maximizing:
        max_eval = -math.inf
        for move in game.available_moves():
            game.make_move(move, "X")
            score = alphabeta(game, alpha, beta, False)
            game.undo_move(move)

            max_eval = max(max_eval, score)
            alpha = max(alpha, score)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = math.inf
        for move in game.available_moves():
            game.make_move(move, "O")
            score = alphabeta(game, alpha, beta, True)
            game.undo_move(move)

            min_eval = min(min_eval, score)
            beta = min(beta, score)
            if beta <= alpha:
                break
        return min_eval


def best_move(game):
    best_score = -math.inf
    move_choice = None

    for move in game.available_moves():
        game.make_move(move, "X")
        score = alphabeta(game, -math.inf, math.inf, False)
        game.undo_move(move)

        if score > best_score:
            best_score = score
            move_choice = move

    return move_choice
