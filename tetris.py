import random
import os
import sys


# ============================================================================
# 游戏配置常量
# ============================================================================

BOARD_WIDTH = 10
BOARD_HEIGHT = 20

EMPTY_CHAR = '  '
STACKED_BLOCK = '██'
FALLING_BLOCK = '░░'

BORDER_HORIZONTAL = '─'
BORDER_VERTICAL = '│'
BORDER_CORNER_TL = '┌'
BORDER_CORNER_TR = '┐'
BORDER_CORNER_BL = '└'
BORDER_CORNER_BR = '┘'

TETROMINOES = {
    'I': [
        [[1, 1, 1, 1]],
        [[1], [1], [1], [1]]
    ],
    'O': [
        [[1, 1], [1, 1]]
    ],
    'T': [
        [[0, 1, 0], [1, 1, 1]],
        [[1, 0], [1, 1], [1, 0]],
        [[1, 1, 1], [0, 1, 0]],
        [[0, 1], [1, 1], [0, 1]]
    ],
    'S': [
        [[0, 1, 1], [1, 1, 0]],
        [[1, 0], [1, 1], [0, 1]]
    ],
    'Z': [
        [[1, 1, 0], [0, 1, 1]],
        [[0, 1], [1, 1], [1, 0]]
    ],
    'J': [
        [[1, 0, 0], [1, 1, 1]],
        [[1, 1], [1, 0], [1, 0]],
        [[1, 1, 1], [0, 0, 1]],
        [[0, 1], [0, 1], [1, 1]]
    ],
    'L': [
        [[0, 0, 1], [1, 1, 1]],
        [[1, 0], [1, 0], [1, 1]],
        [[1, 1, 1], [1, 0, 0]],
        [[1, 1], [0, 1], [0, 1]]
    ]
}

SCORE_MULTIPLIERS = {1: 100, 2: 300, 3: 500, 4: 800}


# ============================================================================
# 工具函数模块
# ============================================================================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def create_empty_board(width, height):
    return [[0 for _ in range(width)] for _ in range(height)]


def get_piece_dimensions(piece):
    if not piece:
        return 0, 0
    height = len(piece)
    width = len(piece[0]) if height > 0 else 0
    return width, height


def piece_to_board_coords(piece_x, piece_y, cell_row, cell_col):
    board_x = piece_x + cell_col
    board_y = piece_y + cell_row
    return board_x, board_y


def is_valid_board_position(board_width, board_height, x, y):
    return 0 <= x < board_width and 0 <= y < board_height


def is_position_occupied(board, x, y):
    if 0 <= y < len(board) and 0 <= x < len(board[0]):
        return board[y][x] != 0
    return False


def check_piece_collision(board, board_width, board_height, piece, piece_x, piece_y):
    width, height = get_piece_dimensions(piece)
    
    for row in range(height):
        for col in range(width):
            if piece[row][col] == 1:
                bx, by = piece_to_board_coords(piece_x, piece_y, row, col)
                
                if bx < 0 or bx >= board_width:
                    return True
                
                if by >= board_height:
                    return True
                
                if by >= 0 and is_position_occupied(board, bx, by):
                    return True
    
    return False


def get_occupied_cells(piece, piece_x, piece_y):
    cells = []
    width, height = get_piece_dimensions(piece)
    
    for row in range(height):
        for col in range(width):
            if piece[row][col] == 1:
                bx, by = piece_to_board_coords(piece_x, piece_y, row, col)
                cells.append((bx, by))
    
    return cells


def find_complete_lines(board, width):
    complete_rows = []
    
    for row_idx, row in enumerate(board):
        is_complete = True
        for col_idx in range(width):
            if row[col_idx] == 0:
                is_complete = False
                break
        if is_complete:
            complete_rows.append(row_idx)
    
    return complete_rows


def remove_lines_and_drop(board, lines_to_remove, width, height):
    if not lines_to_remove:
        return 0
    
    lines_removed = len(lines_to_remove)
    lines_to_remove_set = set(lines_to_remove)
    
    new_board = []
    
    for row_idx in range(height):
        if row_idx not in lines_to_remove_set:
            new_board.append(board[row_idx].copy())
    
    while len(new_board) < height:
        new_board.insert(0, [0 for _ in range(width)])
    
    for row_idx in range(height):
        board[row_idx] = new_board[row_idx]
    
    return lines_removed


def calculate_score(lines_cleared):
    if lines_cleared <= 0:
        return 0
    return SCORE_MULTIPLIERS.get(lines_cleared, lines_cleared * 100)


def get_random_piece_type():
    piece_types = list(TETROMINOES.keys())
    return random.choice(piece_types)


def get_piece_rotation(piece_type, rotation_index):
    if piece_type not in TETROMINOES:
        return None
    
    rotations = TETROMINOES[piece_type]
    if not rotations:
        return None
    
    actual_index = rotation_index % len(rotations)
    return rotations[actual_index]


def get_piece_rotation_count(piece_type):
    if piece_type not in TETROMINOES:
        return 0
    return len(TETROMINOES[piece_type])


# ============================================================================
# 渲染模块
# ============================================================================

def build_border_line(width, is_top=True):
    total_width = width * 2
    if is_top:
        return BORDER_CORNER_TL + BORDER_HORIZONTAL * total_width + BORDER_CORNER_TR
    else:
        return BORDER_CORNER_BL + BORDER_HORIZONTAL * total_width + BORDER_CORNER_BR


def build_board_display(board, board_width, board_height,
                      current_piece, current_x, current_y):
    display_lines = []
    
    display_lines.append(build_border_line(board_width, is_top=True))
    
    falling_cells = set()
    if current_piece is not None:
        cells = get_occupied_cells(current_piece, current_x, current_y)
        falling_cells = set(cells)
    
    for row_idx in range(board_height):
        line_parts = [BORDER_VERTICAL]
        
        for col_idx in range(board_width):
            cell_value = board[row_idx][col_idx]
            
            if (col_idx, row_idx) in falling_cells:
                line_parts.append(FALLING_BLOCK)
            elif cell_value != 0:
                line_parts.append(STACKED_BLOCK)
            else:
                line_parts.append(EMPTY_CHAR)
        
        line_parts.append(BORDER_VERTICAL)
        display_lines.append(''.join(line_parts))
    
    display_lines.append(build_border_line(board_width, is_top=False))
    
    return display_lines


def build_next_piece_display(piece, piece_type):
    display_lines = []
    display_lines.append("  下一个方块:")
    display_lines.append("  " + "─" * 8)
    
    if piece is None:
        display_lines.append("  (空")
        return display_lines
    
    width, height = get_piece_dimensions(piece)
    
    for row in range(height):
        line_parts = ["  │"]
        for col in range(width):
            if piece[row][col] == 1:
                line_parts.append(FALLING_BLOCK)
            else:
                line_parts.append(EMPTY_CHAR)
        line_parts.append("│")
        display_lines.append(''.join(line_parts))
    
    display_lines.append("  " + "─" * 8)
    return display_lines


def build_score_display(score):
    return f"分数: {score}"


def build_menu_display():
    lines = []
    lines.append("")
    lines.append("操作选项:")
    lines.append("  [1] 左移    [2] 右移    [3] 下移")
    lines.append("  [4] 旋转    [5] 直接落地")
    lines.append("  [q] 退出游戏")
    lines.append("-" * 30)
    return lines


def render_full_display(board, board_width, board_height,
                        current_piece, current_x, current_y,
                        next_piece, next_piece_type,
                        score):
    clear_screen()
    
    board_display = build_board_display(
        board, board_width, board_height,
        current_piece, current_x, current_y
    )
    
    next_display = build_next_piece_display(next_piece, next_piece_type)
    menu_display = build_menu_display()
    
    max_board_len = len(board_display)
    max_next_len = len(next_display)
    max_lines = max(max_board_len, max_next_len)
    
    score_line = f" {build_score_display(score)}"
    title_line = "  俄罗斯方块"
    print(f"{title_line:<20}{score_line}")
    print()
    
    for i in range(max_lines):
        board_part = board_display[i] if i < max_board_len else ""
        next_part = next_display[i] if i < max_next_len else ""
        
        if board_part and next_part:
            print(f"{board_part}    {next_part}")
        elif board_part:
            print(board_part)
        elif next_part:
            print(f"{' ' * (board_width * 2 + 2)}    {next_part}")
    
    for line in menu_display:
        print(line)


def render_game_over(score):
    print()
    print("╔════════════════════════════════╗")
    print("║         游戏结束！            ║")
    print(f"║       最终分数: {:<10d}    ║".format(score))
    print("╚════════════════════════════════╝")
    print()


# ============================================================================
# 游戏主类
# ============================================================================

class TetrisGame:
    def __init__(self):
        self.board_width = BOARD_WIDTH
        self.board_height = BOARD_HEIGHT
        
        self.board = create_empty_board(self.board_width, self.board_height)
        
        self.current_piece = None
        self.current_piece_type = None
        self.current_rotation = 0
        self.current_x = 0
        self.current_y = 0
        
        self.next_piece = None
        self.next_piece_type = None
        
        self.score = 0
        self.game_over = False
    
    def _init_next_piece(self):
        if self.next_piece is None:
            self.next_piece_type = get_random_piece_type()
            self.next_piece = get_piece_rotation(self.next_piece_type, 0)
    
    def spawn_new_piece(self):
        self._init_next_piece()
        
        self.current_piece_type = self.next_piece_type
        self.current_rotation = 0
        self.current_piece = get_piece_rotation(self.current_piece_type, self.current_rotation)
        
        width, _ = get_piece_dimensions(self.current_piece)
        self.current_x = (self.board_width - width) // 2
        self.current_y = 0
        
        self.next_piece_type = get_random_piece_type()
        self.next_piece = get_piece_rotation(self.next_piece_type, 0)
        
        if check_piece_collision(
            self.board, self.board_width, self.board_height,
            self.current_piece, self.current_x, self.current_y
        ):
            self.game_over = True
    
    def lock_current_piece(self):
        cells = get_occupied_cells(self.current_piece, self.current_x, self.current_y)
        
        for bx, by in cells:
            if 0 <= by < self.board_height and 0 <= bx < self.board_width:
                self.board[by][bx] = self.current_piece_type
        
        self.clear_complete_lines()
        self.spawn_new_piece()
    
    def clear_complete_lines(self):
        complete_lines = find_complete_lines(self.board, self.board_width)
        
        if not complete_lines:
            return
        
        lines_cleared = remove_lines_and_drop(
            self.board, complete_lines,
            self.board_width, self.board_height
        )
        
        self.score += calculate_score(lines_cleared)
    
    def move_left(self):
        if not check_piece_collision(
            self.board, self.board_width, self.board_height,
            self.current_piece, self.current_x - 1, self.current_y
        ):
            self.current_x -= 1
            return True
        return False
    
    def move_right(self):
        if not check_piece_collision(
            self.board, self.board_width, self.board_height,
            self.current_piece, self.current_x + 1, self.current_y
        ):
            self.current_x += 1
            return True
        return False
    
    def move_down(self):
        if not check_piece_collision(
            self.board, self.board_width, self.board_height,
            self.current_piece, self.current_x, self.current_y + 1
        ):
            self.current_y += 1
            return True
        return False
    
    def rotate(self):
        rotation_count = get_piece_rotation_count(self.current_piece_type)
        next_rotation = (self.current_rotation + 1) % rotation_count
        next_piece = get_piece_rotation(self.current_piece_type, next_rotation)
        
        if not check_piece_collision(
            self.board, self.board_width, self.board_height,
            next_piece, self.current_x, self.current_y
        ):
            self.current_piece = next_piece
            self.current_rotation = next_rotation
            return True
        
        wall_kicks = [-1, 1, -2, 2]
        for kick in wall_kicks:
            if not check_piece_collision(
                self.board, self.board_width, self.board_height,
                next_piece, self.current_x + kick, self.current_y
            ):
                self.current_piece = next_piece
                self.current_rotation = next_rotation
                self.current_x += kick
                return True
        
        return False
    
    def hard_drop(self):
        while self.move_down():
            pass
        self.lock_current_piece()
    
    def render(self):
        render_full_display(
            self.board, self.board_width, self.board_height,
            self.current_piece, self.current_x, self.current_y,
            self.next_piece, self.next_piece_type,
            self.score
        )
    
    def get_user_input(self):
        try:
            choice = input("\n请选择操作: ").strip().lower()
            return choice
        except (EOFError, KeyboardInterrupt):
            return 'q'
    
    def process_input(self, choice):
        if choice == 'q':
            print("\n游戏已退出。")
            return False
        
        elif choice == '1':
            self.move_left()
        
        elif choice == '2':
            self.move_right()
        
        elif choice == '3':
            if not self.move_down():
                self.lock_current_piece()
        
        elif choice == '4':
            self.rotate()
        
        elif choice == '5':
            self.hard_drop()
        
        return True
    
    def play(self):
        self.spawn_new_piece()
        
        while not self.game_over:
            self.render()
            choice = self.get_user_input()
            
            if not self.process_input(choice):
                break
        
        if self.game_over:
            self.render()
            render_game_over(self.score)


# ============================================================================
# 程序入口
# ============================================================================

def main():
    game = TetrisGame()
    game.play()


if __name__ == "__main__":
    main()
