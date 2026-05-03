import random
import os
import sys

# 全局变量
BOARD_SIZE = 4
board = []
score = 0
game_over = False
game_won = False

def clear_screen():
    """清除屏幕"""
    os.system('cls' if os.name == 'nt' else 'clear')

def init_board():
    """初始化棋盘 - 创建4x4的空棋盘"""
    global board
    board = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    # 初始时添加两个随机数字
    add_random_tile()
    add_random_tile()

def render_board():
    """渲染棋盘 - 用规整字符排版边框与格子，数字单元格对齐美观"""
    clear_screen()
    print("=" * 29)
    print(" " * 8 + "2048 文字版")
    print("=" * 29)
    print(f"当前分数: {score}")
    print("-" * 29)
    
    for i in range(BOARD_SIZE):
        # 打印上边框
        print("+------" * BOARD_SIZE + "+")
        
        # 打印数字行
        row = "|"
        for j in range(BOARD_SIZE):
            value = board[i][j]
            if value == 0:
                row += "      |"
            else:
                # 右对齐，确保数字美观
                row += f" {value:4} |"
        print(row)
    
    # 打印最后一行的下边框
    print("+------" * BOARD_SIZE + "+")
    print("-" * 29)
    print("操作说明: 上(↑) 下(↓) 左(←) 右(→) 退出(q)")
    print("-" * 29)

def add_random_tile():
    """随机生成2/4方块 - 在空白格中随机生成2或4"""
    empty_cells = get_empty_cells()
    if empty_cells:
        # 随机选择一个空白格
        row, col = random.choice(empty_cells)
        # 90%概率生成2，10%概率生成4
        board[row][col] = 2 if random.random() < 0.9 else 4

def get_empty_cells():
    """获取所有空白格"""
    empty_cells = []
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == 0:
                empty_cells.append((i, j))
    return empty_cells

def has_empty_cells():
    """空格检测 - 检查是否有空白格"""
    return len(get_empty_cells()) > 0

def move_left():
    """向左滑动"""
    global board, score
    moved = False
    for i in range(BOARD_SIZE):
        # 保存当前行的原始状态
        original_row = board[i].copy()
        # 移除0并压缩
        row = [num for num in board[i] if num != 0]
        # 合并相同数字
        merged_row = []
        j = 0
        while j < len(row):
            if j + 1 < len(row) and row[j] == row[j + 1]:
                # 合并
                merged_row.append(row[j] * 2)
                score += row[j] * 2
                j += 2
            else:
                merged_row.append(row[j])
                j += 1
        # 用0填充到4个元素
        merged_row += [0] * (BOARD_SIZE - len(merged_row))
        # 更新棋盘行
        board[i] = merged_row
        # 检查是否有移动
        if original_row != board[i]:
            moved = True
    return moved

def move_right():
    """向右滑动"""
    global board, score
    moved = False
    for i in range(BOARD_SIZE):
        # 保存当前行的原始状态
        original_row = board[i].copy()
        # 移除0并压缩
        row = [num for num in board[i] if num != 0]
        # 合并相同数字（从右向左）
        merged_row = []
        j = len(row) - 1
        while j >= 0:
            if j - 1 >= 0 and row[j] == row[j - 1]:
                # 合并
                merged_row.insert(0, row[j] * 2)
                score += row[j] * 2
                j -= 2
            else:
                merged_row.insert(0, row[j])
                j -= 1
        # 用0填充到4个元素（在左侧）
        merged_row = [0] * (BOARD_SIZE - len(merged_row)) + merged_row
        # 更新棋盘行
        board[i] = merged_row
        # 检查是否有移动
        if original_row != board[i]:
            moved = True
    return moved

def move_up():
    """向上滑动"""
    global board, score
    moved = False
    for j in range(BOARD_SIZE):
        # 提取当前列
        col = [board[i][j] for i in range(BOARD_SIZE)]
        # 保存原始列
        original_col = col.copy()
        # 移除0并压缩
        col = [num for num in col if num != 0]
        # 合并相同数字
        merged_col = []
        i = 0
        while i < len(col):
            if i + 1 < len(col) and col[i] == col[i + 1]:
                # 合并
                merged_col.append(col[i] * 2)
                score += col[i] * 2
                i += 2
            else:
                merged_col.append(col[i])
                i += 1
        # 用0填充到4个元素
        merged_col += [0] * (BOARD_SIZE - len(merged_col))
        # 更新棋盘列
        for i in range(BOARD_SIZE):
            board[i][j] = merged_col[i]
        # 检查是否有移动
        if original_col != [board[i][j] for i in range(BOARD_SIZE)]:
            moved = True
    return moved

def move_down():
    """向下滑动"""
    global board, score
    moved = False
    for j in range(BOARD_SIZE):
        # 提取当前列
        col = [board[i][j] for i in range(BOARD_SIZE)]
        # 保存原始列
        original_col = col.copy()
        # 移除0并压缩
        col = [num for num in col if num != 0]
        # 合并相同数字（从下向上）
        merged_col = []
        i = len(col) - 1
        while i >= 0:
            if i - 1 >= 0 and col[i] == col[i - 1]:
                # 合并
                merged_col.insert(0, col[i] * 2)
                score += col[i] * 2
                i -= 2
            else:
                merged_col.insert(0, col[i])
                i -= 1
        # 用0填充到4个元素（在上方）
        merged_col = [0] * (BOARD_SIZE - len(merged_col)) + merged_col
        # 更新棋盘列
        for i in range(BOARD_SIZE):
            board[i][j] = merged_col[i]
        # 检查是否有移动
        if original_col != [board[i][j] for i in range(BOARD_SIZE)]:
            moved = True
    return moved

def can_move():
    """检查是否可以移动（用于胜负判定）"""
    # 检查是否有空白格
    if has_empty_cells():
        return True
    
    # 检查水平方向是否有相邻相同数字
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE - 1):
            if board[i][j] == board[i][j + 1]:
                return True
    
    # 检查垂直方向是否有相邻相同数字
    for j in range(BOARD_SIZE):
        for i in range(BOARD_SIZE - 1):
            if board[i][j] == board[i + 1][j]:
                return True
    
    return False

def check_win():
    """检查是否获胜（合成2048）"""
    global game_won
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == 2048:
                game_won = True
                return True
    return False

def check_loss():
    """检查是否失败（棋盘填满且无法滑动）"""
    global game_over
    if not can_move():
        game_over = True
        return True
    return False

def get_input():
    """输入指令处理 - 处理方向键输入"""
    import tty
    import termios
    
    # 保存当前终端设置
    original_settings = termios.tcgetattr(sys.stdin)
    
    try:
        # 设置终端为原始模式
        tty.setcbreak(sys.stdin.fileno())
        
        # 读取第一个字符
        first_char = sys.stdin.read(1)
        
        # 检查是否是特殊键（方向键以\x1b[开头）
        if first_char == '\x1b':
            # 读取下一个字符
            second_char = sys.stdin.read(1)
            if second_char == '[':
                # 读取方向键字符
                third_char = sys.stdin.read(1)
                if third_char == 'A':
                    return 'up'
                elif third_char == 'B':
                    return 'down'
                elif third_char == 'C':
                    return 'right'
                elif third_char == 'D':
                    return 'left'
        elif first_char.lower() == 'q':
            return 'quit'
        else:
            # 忽略其他输入
            return None
    finally:
        # 恢复终端设置
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, original_settings)

def get_input_windows():
    """Windows系统的输入指令处理"""
    import msvcrt
    
    first_char = msvcrt.getch()
    
    # 检查是否是特殊键（方向键在Windows中以\000或\xe0开头）
    if first_char in (b'\x00', b'\xe0'):
        # 读取下一个字符
        second_char = msvcrt.getch()
        # 方向键的第二个字节
        # 72: 上, 80: 下, 75: 左, 77: 右
        if second_char == b'H':
            return 'up'
        elif second_char == b'P':
            return 'down'
        elif second_char == b'K':
            return 'left'
        elif second_char == b'M':
            return 'right'
    elif first_char.lower() == b'q':
        return 'quit'
    else:
        # 忽略其他输入
        return None

def process_direction(direction):
    """处理方向指令"""
    moved = False
    if direction == 'up':
        moved = move_up()
    elif direction == 'down':
        moved = move_down()
    elif direction == 'left':
        moved = move_left()
    elif direction == 'right':
        moved = move_right()
    
    return moved

def update_score(points):
    """分数统计 - 更新分数"""
    global score
    score += points

def get_score():
    """获取当前分数"""
    return score

def reset_game():
    """重置游戏"""
    global score, game_over, game_won
    score = 0
    game_over = False
    game_won = False
    init_board()

def main():
    """主函数 - 整合所有模块"""
    global game_over, game_won
    
    # 初始化游戏
    reset_game()
    
    # 游戏主循环
    while not game_over and not game_won:
        # 渲染棋盘
        render_board()
        
        # 获取用户输入
        print("请输入方向键（上/下/左/右）或按q退出：")
        if os.name == 'nt':
            # Windows系统
            direction = get_input_windows()
        else:
            # Unix/Linux/Mac系统
            direction = get_input()
        
        if direction == 'quit':
            print("感谢游玩！")
            break
        
        if direction:
            # 处理移动
            moved = process_direction(direction)
            
            if moved:
                # 如果有移动，添加新的随机方块
                add_random_tile()
                
                # 检查是否获胜
                if check_win():
                    render_board()
                    print("=" * 29)
                    print("恭喜！你合成了2048！")
                    print(f"你的总分为: {score}")
                    print("=" * 29)
                    break
                
                # 检查是否失败
                if check_loss():
                    render_board()
                    print("=" * 29)
                    print("游戏结束！棋盘已满且无法移动。")
                    print(f"你的总分为: {score}")
                    print("=" * 29)
                    break
        else:
            # 无效输入
            print("无效输入，请使用方向键或按q退出。")

if __name__ == "__main__":
    main()
