import time
import chess
from evaluation import evaluate, MATERIAL
from eval_aggressive import eval_aggressive
from eval_defensive import eval_defensive
from eval_randomized import eval_randomized

_eval_func = evaluate

CHECKMATE = 20000 # checkmate score value
INF = float('inf')

_deadline = 0.0 # time limit
_nodes = 0 # node = valid move / board state

DEBUG = False # set True to log per-node search info


def _timed_out():
    global _nodes
    _nodes += 1
    # check the clock every 2048 nodes to avoid overhead
    if _nodes & 2047 == 0:
        return time.time() > _deadline
    return False


def order_moves(board, moves):
    def key(move):
        if board.is_capture(move):
            attacker = board.piece_at(move.from_square)
            victim = board.piece_at(move.to_square)
            attacker_value = MATERIAL[attacker.piece_type] if attacker else MATERIAL[chess.PAWN]
            victim_value = MATERIAL[victim.piece_type] if victim else MATERIAL[chess.PAWN]  # en passant
            weight = 10  # must exceed the spread of attacker material values
            return -(victim_value * weight - attacker_value)  # most valuable captures sort first
        return 0
    return sorted(moves, key=key)


# evaluates the "horizon" by only looking at captures
# called instead of evaluate() when minimax reaches depth 0
def quiescence(board, alpha, beta):

    if _timed_out():
        raise TimeoutError()
    
    curr_score = _eval_func(board)  

    #alpha = best score white has so far
    #beta  = best score black has so far

    # white to move
    if board.turn == chess.WHITE:
        # this is already the best move so there's no point in continuing
        if curr_score >= beta:
            return beta
        # current position is better whites current best, so update current best (alpha)
        if curr_score > alpha:
            alpha = curr_score
        # look at all captures (avoid quiet moves)
        captures = [m for m in board.legal_moves if board.is_capture(m)]
        for move in order_moves(board, captures):
            board.push(move)
            try:
                score = quiescence(board, alpha, beta)
            except TimeoutError:
                board.pop()
                raise
            board.pop()
            if score >= beta:
                return beta
            if score > alpha:
                alpha = score
        return alpha

    # black to move
    else:
        if curr_score <= alpha:
            return alpha
        if curr_score < beta:
            beta = curr_score
        captures = [m for m in board.legal_moves if board.is_capture(m)]
        for move in order_moves(board, captures):
            board.push(move)
            try:
                score = quiescence(board, alpha, beta)
            except TimeoutError:
                board.pop()
                raise
            board.pop()
            if score <= alpha:
                return alpha
            if score < beta:
                beta = score
        return beta


#minimax with alpha beta pruning
def minimax(board, depth, alpha, beta, ply=0):
    if _timed_out():
        raise TimeoutError()

    if board.is_game_over():
        if board.is_checkmate():
            # the side to move is in checkmate, so they lost
            return -(CHECKMATE - ply) if board.turn == chess.WHITE else (CHECKMATE - ply)
        return 0


    if DEBUG:
        print(f"ply: {ply}, depth: {depth}, alpha: {alpha}, beta: {beta}")
    # at the horizon, only look at captures
    if depth == 0:
        return quiescence(board, alpha, beta)

    if board.turn == chess.WHITE:
        for move in order_moves(board, board.legal_moves):
            board.push(move)
            try:
                score = minimax(board, depth - 1, alpha, beta, ply + 1)
            except TimeoutError:
                board.pop()
                raise
            board.pop()
            if score > alpha:
                alpha = score
            if alpha >= beta:
                break  # beta cutoff
        return alpha
    else:
        for move in order_moves(board, board.legal_moves):
            board.push(move)
            try:
                score = minimax(board, depth - 1, alpha, beta, ply + 1)
            except TimeoutError:
                board.pop()
                raise
            board.pop()
            if score < beta:
                beta = score
            if alpha >= beta:
                break  # alpha cutoff
        return beta

#iterative deepening
def find_best_move(board, time_limit=0.5, white_eval=evaluate, black_eval=evaluate):
    global _deadline, _nodes, _eval_func
    _deadline = time.time() + time_limit
    _nodes = 0
    start = time.time()
    maximizing = None

    # Each side searches with its OWN assigned evaluation board. This is set
    # once per call based on whose turn it is at the root; find_best_move is
    # called fresh for every move, so White's moves are searched with white_eval
    # and Black's with black_eval.
    if board.turn == chess.WHITE:
        _eval_func = white_eval
        maximizing = True
    else:
        _eval_func = black_eval
        maximizing = False

    best_move = next(iter(board.legal_moves))  # fallback if time expires immediately
    depth = 1

    if maximizing == None:
        return TimeoutError

    while True:
        if time.time() > _deadline:
            break

        best_score = -INF if maximizing else INF
        best_at_depth = None
        alpha, beta = -INF, INF
        timed_out = False

        for move in order_moves(board, board.legal_moves):
            board.push(move)
            try:
                score = minimax(board, depth - 1, alpha, beta, 1)
            except TimeoutError:
                board.pop()
                timed_out = True
                break
            board.pop()
            if maximizing:
                if score > best_score:
                    best_score = score
                    best_at_depth = move
                if score > alpha:
                    alpha = score
            else:
                if score < best_score:
                    best_score = score
                    best_at_depth = move
                if score < beta:
                    beta = score

        if timed_out:
            break

        if best_at_depth:
            best_move = best_at_depth
            if DEBUG:
                elapsed = time.time() - start
                print(f"  depth {depth}: {board.san(best_move)} ({best_score:+d} cp) "
                      f"[{elapsed:.2f}s, {_nodes:,} nodes]")

        if abs(best_score) >= CHECKMATE - 200:
            break  # found (or lost to) a forced mate

        depth += 1

    return best_move
