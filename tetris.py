import random
import os
import sys

# 游戏配置
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
BLOCK_CHAR = '[]'
EMPTY_CHAR = '  '

# 七种经典俄罗斯方块形状（每个形状的旋转状态）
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

# 方块颜色（用不同字符表示）
TETROMINO_COLORS = {
    'I': 'CC',
    'O': 'YY',
    'T': 'PP',
    'S': 'GG',
    'Z': 'RR',
    'J': 'BB',
    'L': 'OO'
}


class TetrisGame:
    def __init__(self):
        self.board = [[0 for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
        self.current_piece = None
        self.current_piece_type = None
        self.current_rotation = 0
        self.current_x = 0
        self.current_y = 0
        self.score = 0
        self.game_over = False
        self.next_piece = None
        self.next_piece_type = None
        
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def spawn_new_piece(self):
        if self.next_piece is None:
            piece_types = list(TETROMINOES.keys())
            self.next_piece_type = random.choice(piece_types)
            self.next_piece = TETROMINOES[self.next_piece_type][0]
        
        self.current_piece_type = self.next_piece_type
        self.current_piece = TETROMINOES[self.current_piece_type][0]
        self.current_rotation = 0
        
        piece_width = len(self.current_piece[0])
        self.current_x = (BOARD_WIDTH - piece_width) // 2
        self.current_y = 0
        
        piece_types = list(TETROMINOES.keys())
        self.next_piece_type = random.choice(piece_types)
        self.next_piece = TETROMINOES[self.next_piece_type][0]
        
        if self.check_collision(self.current_piece, self.current_x, self.current_y):
            self.game_over = True
    
    def check_collision(self, piece, x, y):
        piece_height = len(piece)
        piece_width = len(piece[0])
        
        for row in range(piece_height):
            for col in range(piece_width):
                if piece[row][col] == 1:
                    board_x = x + col
                    board_y = y + row
                    
                    if board_x < 0 or board_x >= BOARD_WIDTH:
                        return True
                    if board_y >= BOARD_HEIGHT:
                        return True
                    if board_y >= 0 and self.board[board_y][board_x] != 0:
                        return True
        return False
    
    def move_left(self):
        if not self.check_collision(self.current_piece, self.current_x - 1, self.current_y):
            self.current_x -= 1
            return True
        return False
    
    def move_right(self):
        if not self.check_collision(self.current_piece, self.current_x + 1, self.current_y):
            self.current_x += 1
            return True
        return False
    
    def move_down(self):
        if not self.check_collision(self.current_piece, self.current_x, self.current_y + 1):
            self.current_y += 1
            return True
        return False
    
    def rotate(self):
        rotations = TETROMINOES[self.current_piece_type]
        next_rotation = (self.current_rotation + 1) % len(rotations)
        next_piece = rotations[next_rotation]
        
        if not self.check_collision(next_piece, self.current_x, self.current_y):
            self.current_piece = next_piece
            self.current_rotation = next_rotation
            return True
        
        kicks = [-1, 1, -2, 2]
        for kick in kicks:
            if not self.check_collision(next_piece, self.current_x + kick, self.current_y):
                self.current_piece = next_piece
                self.current_rotation = next_rotation
                self.current_x += kick
                return True
        
        return False
    
    def hard_drop(self):
        while self.move_down():
            pass
        self.lock_piece()
    
    def lock_piece(self):
        piece_height = len(self.current_piece)
        piece_width = len(self.current_piece[0])
        
        for row in range(piece_height):
            for col in range(piece_width):
                if self.current_piece[row][col] == 1:
                    board_y = self.current_y + row
                    board_x = self.current_x + col
                    if board_y >= 0:
                        self.board[board_y][board_x] = self.current_piece_type
        
        self.clear_lines()
        self.spawn_new_piece()
    
    def clear_lines(self):
        lines_cleared = 0
        new_board = []
        
        for row in range(BOARD_HEIGHT):
            if all(cell != 0 for cell in self.board[row]):
                lines_cleared += 1
            else:
                new_board.append(self.board[row])
        
        while len(new_board) < BOARD_HEIGHT:
            new_board.insert(0, [0 for _ in range(BOARD_WIDTH)])
        
        self.board = new_board
        
        if lines_cleared > 0:
            score_multipliers = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += score_multipliers.get(lines_cleared, lines_cleared * 100)
    
    def draw_board(self):
        self.clear_screen()
        print("=" * (BOARD_WIDTH * 2 + 4))
        print(f"|  俄罗斯方块  分数: {self.score:<5}  |")
        print("=" * (BOARD_WIDTH * 2 + 4))
        
        temp_board = [row.copy() for row in self.board]
        piece_height = len(self.current_piece)
        piece_width = len(self.current_piece[0])
        
        for row in range(piece_height):
            for col in range(piece_width):
                if self.current_piece[row][col] == 1:
                    board_y = self.current_y + row
                    board_x = self.current_x + col
                    if 0 <= board_y < BOARD_HEIGHT and 0 <= board_x < BOARD_WIDTH:
                        temp_board[board_y][board_x] = self.current_piece_type + '*'
        
        for row in range(BOARD_HEIGHT):
            print('|', end='')
            for col in range(BOARD_WIDTH):
                cell = temp_board[row][col]
                if cell == 0:
                    print(EMPTY_CHAR, end='')
                elif isinstance(cell, str) and '*' in cell:
                    piece_type = cell.replace('*', '')
                    print(TETROMINO_COLORS[piece_type], end='')
                else:
                    print(TETROMINO_COLORS[cell], end='')
            print('|')
        
        print("=" * (BOARD_WIDTH * 2 + 4))
        print("操作选项:")
        print("  1 - 左移  |  2 - 右移  |  3 - 下移")
        print("  4 - 旋转  |  5 - 直接落地")
        print("-" * (BOARD_WIDTH * 2 + 4))
        
        print("\n下一个方块:")
        next_piece_height = len(self.next_piece)
        next_piece_width = len(self.next_piece[0])
        
        for row in range(next_piece_height):
            print('  ', end='')
            for col in range(next_piece_width):
                if self.next_piece[row][col] == 1:
                    print(TETROMINO_COLORS[self.next_piece_type], end='')
                else:
                    print('  ', end='')
            print()
    
    def get_user_input(self):
        try:
            choice = input("\n请选择操作 (1-5): ").strip()
            return choice
        except (EOFError, KeyboardInterrupt):
            return 'q'
    
    def play(self):
        self.spawn_new_piece()
        
        while not self.game_over:
            self.draw_board()
            choice = self.get_user_input()
            
            if choice == 'q':
                print("\n游戏已退出。")
                break
            elif choice == '1':
                self.move_left()
            elif choice == '2':
                self.move_right()
            elif choice == '3':
                if not self.move_down():
                    self.lock_piece()
            elif choice == '4':
                self.rotate()
            elif choice == '5':
                self.hard_drop()
        
        if self.game_over:
            self.draw_board()
            print("\n" + "=" * (BOARD_WIDTH * 2 + 4))
            print("|  游戏结束！  |")
            print(f"|  最终分数: {self.score:<5}  |")
            print("=" * (BOARD_WIDTH * 2 + 4))


def main():
    game = TetrisGame()
    game.play()


if __name__ == "__main__":
    main()
