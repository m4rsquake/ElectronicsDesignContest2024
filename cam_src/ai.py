


def check_winner(board):
    # 所有可能的胜利组合
    win_positions = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8], # 水平
        [0, 3, 6], [1, 4, 7], [2, 5, 8], # 垂直
        [0, 4, 8], [2, 4, 6]             # 对角线
    ]
    for positions in win_positions:
        if board[positions[0]] == board[positions[1]] == board[positions[2]] and board[positions[0]] != 0:
            return board[positions[0]]
    return 0

def check_draw(board):
    return all([pos != 0 for pos in board])

def minimax(board, depth, is_maximizing, player_color, opponent_color):
    winner = check_winner(board)
    if winner == player_color:
        return 10 - depth
    elif winner == opponent_color:
        return depth - 10
    elif check_draw(board):
        return 0

    if is_maximizing:
        best_score = float('-inf')
        for i in range(9):
            if board[i] == 0:
                board[i] = player_color
                score = minimax(board, depth + 1, False, player_color, opponent_color)
                board[i] = 0
                best_score = max(score, best_score)
        return best_score
    else:
        best_score = float('inf')
        for i in range(9):
            if board[i] == 0:
                board[i] = opponent_color
                score = minimax(board, depth + 1, True, player_color, opponent_color)
                board[i] = 0
                best_score = min(score, best_score)
        return best_score

def find_best_move(board, player_color):
    opponent_color = 2 if player_color == 1 else 1
    best_move = -1
    best_score = float('-inf')
    for i in range(9):
        if board[i] == 0:
            board[i] = player_color
            score = minimax(board, 0, False, player_color, opponent_color)
            board[i] = 0
            if score > best_score:
                best_score = score
                best_move = i
    return best_move

def next_move(board, player_color):
    best_move = find_best_move(board, player_color)
    if best_move != -1:
        board[best_move] = player_color
    return best_move + 1, check_winner(board) != 0 or check_draw(board)