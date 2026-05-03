import board

# 全局变量
game_over = False
game_won = False

def merge_line(line, direction):
    """
    通用合并函数 - 合并单行或单列
    严格按照从边缘向中间顺序合并，确保每个方块每轮仅合并一次
    修复单行、单列全满可合并场景
    
    参数:
        line: 要合并的行或列（列表）
        direction: 合并方向
            - 'left': 向左合并（从左边缘向中间）
            - 'right': 向右合并（从右边缘向中间）
            - 'up': 向上合并（从上边缘向中间）
            - 'down': 向下合并（从下边缘向中间）
    
    返回:
        merged_line: 合并后的行或列
        score_gain: 本次合并获得的分数
        moved: 是否有移动或合并
    """
    # 保存原始行用于比较
    original_line = line.copy()
    
    # 移除0并压缩 - 这一步确保即使全满也能正确处理
    filtered = [num for num in line if num != 0]
    merged = []
    score_gain = 0
    # 标记已合并的位置，确保每个方块每轮仅合并一次
    merged_indices = set()
    
    if direction in ('left', 'up'):
        # 从左边缘/上边缘向中间合并
        i = 0
        while i < len(filtered):
            # 检查当前元素是否已合并（虽然这里应该不会，但作为防御性编程）
            if i in merged_indices:
                i += 1
                continue
            
            # 检查下一个元素是否存在且相同，且未合并
            if i + 1 < len(filtered) and filtered[i] == filtered[i + 1] and (i + 1) not in merged_indices:
                # 合并相邻的相同数字
                merged_value = filtered[i] * 2
                merged.append(merged_value)
                score_gain += merged_value
                # 标记这两个位置为已合并
                merged_indices.add(i)
                merged_indices.add(i + 1)
                # 每个方块每轮仅合并一次，跳过已合并的下一个元素
                i += 2
            else:
                merged.append(filtered[i])
                i += 1
        # 用0填充到4个元素（在右侧/下方）
        merged_line = merged + [0] * (board.BOARD_SIZE - len(merged))
    
    else:  # direction in ('right', 'down')
        # 从右边缘/下边缘向中间合并
        merged = []
        i = len(filtered) - 1
        while i >= 0:
            # 检查当前元素是否已合并
            if i in merged_indices:
                i -= 1
                continue
            
            # 检查前一个元素是否存在且相同，且未合并
            if i - 1 >= 0 and filtered[i] == filtered[i - 1] and (i - 1) not in merged_indices:
                # 合并相邻的相同数字
                merged_value = filtered[i] * 2
                # 插入到结果的开头，因为我们是从右向左处理
                merged.insert(0, merged_value)
                score_gain += merged_value
                # 标记这两个位置为已合并
                merged_indices.add(i)
                merged_indices.add(i - 1)
                # 每个方块每轮仅合并一次，跳过已合并的前一个元素
                i -= 2
            else:
                merged.insert(0, filtered[i])
                i -= 1
        # 用0填充到4个元素（在左侧/上方）
        merged_line = [0] * (board.BOARD_SIZE - len(merged)) + merged
    
    # 检查是否有移动或合并
    moved = original_line != merged_line
    
    return merged_line, score_gain, moved

def move_left():
    """
    向左滑动 - 严格按照从左边缘向中间顺序合并
    确保单行全满可合并场景正常工作
    """
    total_moved = False
    
    for i in range(board.BOARD_SIZE):
        # 获取当前行
        current_row = board.get_board()[i].copy()
        # 合并行（从左边缘向中间）
        merged_row, score_gain, moved = merge_line(current_row, 'left')
        
        if moved:
            # 合并后实时同步更新分数，无延迟展示
            board.add_score(score_gain)
            # 更新棋盘行（合并后自动清空原位置、正确移动数字）
            current_board = board.get_board()
            current_board[i] = merged_row
            board.set_board(current_board)
            total_moved = True
    
    return total_moved

def move_right():
    """
    向右滑动 - 严格按照从右边缘向中间顺序合并
    确保单行全满可合并场景正常工作
    """
    total_moved = False
    
    for i in range(board.BOARD_SIZE):
        # 获取当前行
        current_row = board.get_board()[i].copy()
        # 合并行（从右边缘向中间）
        merged_row, score_gain, moved = merge_line(current_row, 'right')
        
        if moved:
            # 合并后实时同步更新分数，无延迟展示
            board.add_score(score_gain)
            # 更新棋盘行（合并后自动清空原位置、正确移动数字）
            current_board = board.get_board()
            current_board[i] = merged_row
            board.set_board(current_board)
            total_moved = True
    
    return total_moved

def move_up():
    """
    向上滑动 - 严格按照从上边缘向中间顺序合并
    确保单列全满可合并场景正常工作
    """
    total_moved = False
    
    for j in range(board.BOARD_SIZE):
        # 提取当前列
        current_board = board.get_board()
        current_col = [current_board[i][j] for i in range(board.BOARD_SIZE)]
        # 合并列（从上边缘向中间）
        merged_col, score_gain, moved = merge_line(current_col, 'up')
        
        if moved:
            # 合并后实时同步更新分数，无延迟展示
            board.add_score(score_gain)
            # 更新棋盘列（合并后自动清空原位置、正确移动数字）
            for i in range(board.BOARD_SIZE):
                current_board[i][j] = merged_col[i]
            board.set_board(current_board)
            total_moved = True
    
    return total_moved

def move_down():
    """
    向下滑动 - 严格按照从下边缘向中间顺序合并
    确保单列全满可合并场景正常工作
    """
    total_moved = False
    
    for j in range(board.BOARD_SIZE):
        # 提取当前列
        current_board = board.get_board()
        current_col = [current_board[i][j] for i in range(board.BOARD_SIZE)]
        # 合并列（从下边缘向中间）
        merged_col, score_gain, moved = merge_line(current_col, 'down')
        
        if moved:
            # 合并后实时同步更新分数，无延迟展示
            board.add_score(score_gain)
            # 更新棋盘列（合并后自动清空原位置、正确移动数字）
            for i in range(board.BOARD_SIZE):
                current_board[i][j] = merged_col[i]
            board.set_board(current_board)
            total_moved = True
    
    return total_moved

def can_move_left():
    """
    检查是否可以向左滑动合并
    全面覆盖边界与相邻合并情况，不出现误判
    """
    current_board = board.get_board()
    for i in range(board.BOARD_SIZE):
        row = current_board[i]
        # 检查是否有空白格或相邻相同数字
        for j in range(board.BOARD_SIZE - 1):
            # 情况1：当前是空白格，下一个不是 - 可以移动
            if row[j] == 0 and row[j + 1] != 0:
                return True
            # 情况2：当前和下一个相同且都不是0 - 可以合并
            if row[j] == row[j + 1] and row[j] != 0:
                return True
    return False

def can_move_right():
    """
    检查是否可以向右滑动合并
    全面覆盖边界与相邻合并情况，不出现误判
    """
    current_board = board.get_board()
    for i in range(board.BOARD_SIZE):
        row = current_board[i]
        # 检查是否有空白格或相邻相同数字（从右向左）
        for j in range(board.BOARD_SIZE - 1, 0, -1):
            # 情况1：当前是空白格，前一个不是 - 可以移动
            if row[j] == 0 and row[j - 1] != 0:
                return True
            # 情况2：当前和前一个相同且都不是0 - 可以合并
            if row[j] == row[j - 1] and row[j] != 0:
                return True
    return False

def can_move_up():
    """
    检查是否可以向上滑动合并
    全面覆盖边界与相邻合并情况，不出现误判
    """
    current_board = board.get_board()
    for j in range(board.BOARD_SIZE):
        # 检查是否有空白格或相邻相同数字
        for i in range(board.BOARD_SIZE - 1):
            # 情况1：当前是空白格，下一个不是 - 可以移动
            if current_board[i][j] == 0 and current_board[i + 1][j] != 0:
                return True
            # 情况2：当前和下一个相同且都不是0 - 可以合并
            if current_board[i][j] == current_board[i + 1][j] and current_board[i][j] != 0:
                return True
    return False

def can_move_down():
    """
    检查是否可以向下滑动合并
    全面覆盖边界与相邻合并情况，不出现误判
    """
    current_board = board.get_board()
    for j in range(board.BOARD_SIZE):
        # 检查是否有空白格或相邻相同数字（从下向上）
        for i in range(board.BOARD_SIZE - 1, 0, -1):
            # 情况1：当前是空白格，前一个不是 - 可以移动
            if current_board[i][j] == 0 and current_board[i - 1][j] != 0:
                return True
            # 情况2：当前和前一个相同且都不是0 - 可以合并
            if current_board[i][j] == current_board[i - 1][j] and current_board[i][j] != 0:
                return True
    return False

def can_move():
    """
    检查是否可以移动（用于胜负判定）
    判断是否还能上下左右滑动合并
    全面覆盖四个方向，不出现误判
    """
    # 检查四个方向是否有有效滑动
    if can_move_left():
        return True
    if can_move_right():
        return True
    if can_move_up():
        return True
    if can_move_down():
        return True
    
    return False

def check_win():
    """
    检查是否获胜（合成2048）
    合成2048立即胜利
    """
    global game_won
    current_board = board.get_board()
    for i in range(board.BOARD_SIZE):
        for j in range(board.BOARD_SIZE):
            if current_board[i][j] == 2048:
                game_won = True
                return True
    return False

def check_loss():
    """
    检查是否失败
    游戏失败需同时满足：
    1. 棋盘填满（无空白格）
    2. 无有效滑动（无法上下左右滑动合并）
    禁止误判
    """
    global game_over
    # 游戏失败需同时满足两个条件
    if not board.has_empty_cells() and not can_move():
        game_over = True
        return True
    return False

def process_direction(direction):
    """
    处理方向指令
    返回: (moved, direction_name, result_message)
    """
    moved = False
    direction_name = ""
    result_message = ""
    
    if direction == 'up':
        direction_name = "上"
        moved = move_up()
    elif direction == 'down':
        direction_name = "下"
        moved = move_down()
    elif direction == 'left':
        direction_name = "左"
        moved = move_left()
    elif direction == 'right':
        direction_name = "右"
        moved = move_right()
    
    if moved:
        result_message = f"向{direction_name}滑动成功！"
    else:
        result_message = f"向{direction_name}滑动无效，无法移动。"
    
    return moved, direction_name, result_message

def reset_game():
    """重置游戏"""
    global game_over, game_won
    game_over = False
    game_won = False
    board.set_score(0)
    board.init_board()

def is_game_over():
    """检查游戏是否结束"""
    return game_over

def is_game_won():
    """检查游戏是否获胜"""
    return game_won
