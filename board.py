import random
import os

# 全局变量
BOARD_SIZE = 4
board = []
score = 0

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
    """
    渲染棋盘 - 优化棋盘界面排版，保证数字对齐、边框规整
    使用更美观的字符排版，确保数字单元格对齐美观
    """
    clear_screen()
    # 顶部边框
    print("╔═══════╦═══════╦═══════╦═══════╗")
    
    for i in range(BOARD_SIZE):
        # 打印数字行
        row = "║"
        for j in range(BOARD_SIZE):
            value = board[i][j]
            if value == 0:
                # 空白格
                row += "       ║"
            else:
                # 数字格 - 右对齐，确保数字美观
                # 根据数字位数调整对齐
                if value < 10:
                    row += f"   {value}   ║"
                elif value < 100:
                    row += f"  {value}   ║"
                elif value < 1000:
                    row += f"  {value}  ║"
                elif value < 10000:
                    row += f" {value}  ║"
                else:
                    row += f" {value} ║"
        print(row)
        
        # 打印中间分隔线或底部边框
        if i < BOARD_SIZE - 1:
            print("╠═══════╬═══════╬═══════╬═══════╣")
        else:
            print("╚═══════╩═══════╩═══════╩═══════╝")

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

def get_board():
    """获取当前棋盘状态"""
    return board

def set_board(new_board):
    """设置棋盘状态"""
    global board
    board = new_board

def get_score():
    """获取当前分数"""
    return score

def set_score(new_score):
    """设置分数"""
    global score
    score = new_score

def add_score(points):
    """增加分数"""
    global score
    score += points
