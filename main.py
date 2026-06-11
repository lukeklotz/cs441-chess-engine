import sys
import os
import datetime
import chess
import chess.pgn
from engine import find_best_move

PIECES = {
    (chess.KING,   chess.BLACK): '♔',
    (chess.QUEEN,  chess.BLACK): '♕',
    (chess.ROOK,   chess.BLACK): '♖',
    (chess.BISHOP, chess.BLACK): '♗',
    (chess.KNIGHT, chess.BLACK): '♘',
    (chess.PAWN,   chess.BLACK): '♙',
    (chess.KING,   chess.WHITE): '♚',
    (chess.QUEEN,  chess.WHITE): '♛',
    (chess.ROOK,   chess.WHITE): '♜',
    (chess.BISHOP, chess.WHITE): '♝',
    (chess.KNIGHT, chess.WHITE): '♞',
    (chess.PAWN,   chess.WHITE): '♟',
}


def print_board(board, player_color):
    print()
    if player_color == chess.WHITE:
        ranks = range(7, -1, -1)
        files = range(8)
        file_row = "    a b c d e f g h"
    else:
        ranks = range(8)
        files = range(7, -1, -1)
        file_row = "    h g f e d c b a"

    for rank in ranks:
        print(f" {rank + 1} ", end="")
        for file in files:
            piece = board.piece_at(chess.square(file, rank))
            ch = PIECES[(piece.piece_type, piece.color)] if piece else "·"
            print(f" {ch}", end="")
        print()
    print(file_row)
    print()


def get_player_move(board):
    while True:
        try:
            raw = input("Your move: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            sys.exit(0)

        if not raw:
            continue

        for parser in (board.parse_uci, board.parse_san):
            try:
                move = parser(raw)
                if move in board.legal_moves:
                    return move
            except Exception:
                pass

        print(f"  Illegal move: '{raw}'. Try SAN (e4, Nf3, O-O) or UCI (e2e4).")


def announce_result(board) -> str:
    outcome = board.outcome()
    if outcome is None:
        return
    if outcome.winner == chess.WHITE:
        print("Checkmate... White wins!")
        return 'white'
    elif outcome.winner == chess.BLACK:
        print("Checkmate... Black wins!")
        return 'black'
    else:
        labels = {
            chess.Termination.STALEMATE:            "Stalemate... draw.",
            chess.Termination.INSUFFICIENT_MATERIAL: "Draw... insufficient material.",
            chess.Termination.SEVENTYFIVE_MOVES:     "Draw... 75-move rule.",
            chess.Termination.FIVEFOLD_REPETITION:   "Draw... fivefold repetition.",
        }
        print(labels.get(outcome.termination, "Draw."))
        return 'draw'


def save_pgn(board, directory="games"):
    game = chess.pgn.Game.from_board(board)

    now = datetime.datetime.now()
    game.headers["Event"] = "Casual Game"
    game.headers["Site"] = "Local"
    game.headers["Date"] = now.strftime("%Y.%m.%d")
    game.headers["White"] = "w_bot"
    game.headers["Black"] = "b_bot"
    game.headers["Result"] = board.result()

    os.makedirs(directory, exist_ok=True)
    filename = os.path.join(directory, now.strftime("game_%Y%m%d_%H%M%S.pgn"))
    with open(filename, "w") as f:
        f.write(str(game))

    print(f"Game saved to {filename}")
    return filename


def main():
    print("Chess Bot")
    print("=========")
    print("Enter moves as SAN (e4, Nf3, O-O) or UCI (e2e4).")
    print()
    
    while True:
        choice = input("Play as [W]hite or [B]lack? ").strip().lower()
        if choice in ("w", "white"):
            player_color = chess.WHITE
            break
        if choice in ("b", "black"):
            player_color = chess.BLACK
            break
        print("  Enter W or B.")

    raw_time = input("Enter bot thinking time in seconds [default == 2]: ").strip()
    try:
        time_limit = float(raw_time) if raw_time else 2.0
    except ValueError:
        time_limit = 2.0

    #time_limit = 2.0

    board = chess.Board()
    player_color = chess.WHITE
    print_board(board, player_color)

    res = []

    print(f"Time limit: {time_limit} seconds (change in main.py)")

    for i in range(5):
        try:
            while not board.is_game_over():
                if board.turn == player_color:
                    move = find_best_move(board, time_limit)
                    #move = get_player_move(board)
                    print(f"White plays: {board.san(move)}")
                    board.push(move)
                else:
                    move = find_best_move(board, time_limit)
                    print(f"Black plays: {board.san(move)}")
                    board.push(move)

                print_board(board, player_color)

            result = announce_result(board)
            res.append(f"game {i}: {result}")
        finally:
            if board.move_stack:
                save_pgn(board)
            print("Resetting board... ")
            board = chess.Board()
            print_board(board, player_color)

    for r in res:
        print(r)

if __name__ == "__main__":
    main()
