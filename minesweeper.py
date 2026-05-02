import random

class Minesweeper:
    def __init__(self, rows=16, cols=16, mines=40):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.game_over = False
        self.game_won = False
        self.first_click = True
        
        # 初始化棋盘
        self.grid = [[0 for _ in range(cols)] for _ in range(rows)]
        self.revealed = [[False for _ in range(cols)] for _ in range(rows)]
        self.flagged = [[False for _ in range(cols)] for _ in range(rows)]
        
        # 地雷标记（-1表示地雷）
        self.mine_positions = []
    
    def _get_neighbors(self, row, col):
        """获取指定格子的所有相邻格子坐标"""
        neighbors = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                    neighbors.append((new_row, new_col))
        return neighbors
    
    def _place_mines(self, exclude_row, exclude_col):
        """在棋盘上随机放置地雷，排除指定位置（第一次点击的位置）"""
        mine_count = 0
        exclude_neighbors = set()
        exclude_neighbors.add((exclude_row, exclude_col))
        for r, c in self._get_neighbors(exclude_row, exclude_col):
            exclude_neighbors.add((r, c))
        
        while mine_count < self.mines:
            row = random.randint(0, self.rows - 1)
            col = random.randint(0, self.cols - 1)
            
            if self.grid[row][col] != -1 and (row, col) not in exclude_neighbors:
                self.grid[row][col] = -1
                self.mine_positions.append((row, col))
                mine_count += 1
    
    def _calculate_numbers(self):
        """计算每个非地雷格子的数字（周边8格的地雷总数）"""
        for row in range(self.rows):
            for col in range(self.cols):
                if self.grid[row][col] == -1:
                    continue
                
                count = 0
                for r, c in self._get_neighbors(row, col):
                    if self.grid[r][c] == -1:
                        count += 1
                
                self.grid[row][col] = count
    
    def _reveal_empty_cells(self, row, col):
        """递归翻开空白格子（数字为0的格子及其相邻格子）"""
        for r, c in self._get_neighbors(row, col):
            if not self.revealed[r][c] and not self.flagged[r][c]:
                self.revealed[r][c] = True
                if self.grid[r][c] == 0:
                    self._reveal_empty_cells(r, c)
    
    def reveal_cell(self, row, col):
        """翻开指定格子"""
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            print("坐标超出范围！")
            return
        
        if self.revealed[row][col]:
            print("该格子已翻开！")
            return
        
        if self.flagged[row][col]:
            print("该格子已被标记，请先取消标记！")
            return
        
        # 第一次点击时才放置地雷，确保第一次点击安全
        if self.first_click:
            self._place_mines(row, col)
            self._calculate_numbers()
            self.first_click = False
        
        self.revealed[row][col] = True
        
        # 检查是否踩到地雷
        if self.grid[row][col] == -1:
            self.game_over = True
            self._reveal_all_mines()
            return
        
        # 如果是空白格子，自动翻开相邻格子
        if self.grid[row][col] == 0:
            self._reveal_empty_cells(row, col)
        
        # 检查是否获胜
        self._check_win()
    
    def toggle_flag(self, row, col):
        """切换指定格子的旗帜标记（插旗/取消旗帜）"""
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            print("坐标超出范围！")
            return
        
        if self.revealed[row][col]:
            print("已翻开的格子不能标记！")
            return
        
        self.flagged[row][col] = not self.flagged[row][col]
        
        # 检查是否获胜（插旗可能完成游戏）
        if not self.first_click:
            self._check_win()
    
    def _reveal_all_mines(self):
        """游戏结束时揭示所有地雷位置"""
        for row, col in self.mine_positions:
            self.revealed[row][col] = True
    
    def _check_win(self):
        """检查是否获胜"""
        # 方式1：所有非地雷格子都已被翻开
        revealed_count = 0
        total_safe_cells = self.rows * self.cols - self.mines
        
        for row in range(self.rows):
            for col in range(self.cols):
                if self.revealed[row][col] and self.grid[row][col] != -1:
                    revealed_count += 1
        
        if revealed_count == total_safe_cells:
            self.game_won = True
            self.game_over = True
            return
        
        # 方式2：所有地雷都被正确标记，且所有安全格子都已翻开
        correct_flags = 0
        for row, col in self.mine_positions:
            if self.flagged[row][col]:
                correct_flags += 1
        
        if correct_flags == self.mines:
            # 确保所有安全格子都已翻开
            all_safe_revealed = True
            for row in range(self.rows):
                for col in range(self.cols):
                    if self.grid[row][col] != -1 and not self.revealed[row][col]:
                        all_safe_revealed = False
                        break
                if not all_safe_revealed:
                    break
            
            if all_safe_revealed:
                self.game_won = True
                self.game_over = True
    
    def display_board(self, show_mines=False):
        """显示当前棋盘状态"""
        # 打印列号
        print("   ", end="")
        for col in range(self.cols):
            print(f"{col:3d}", end="")
        print()
        
        # 打印分隔线
        print("   " + "-" * (self.cols * 3))
        
        # 打印每一行
        for row in range(self.rows):
            print(f"{row:2d} |", end="")
            for col in range(self.cols):
                if self.flagged[row][col]:
                    print(" P ", end="")  # 插旗标记
                elif not self.revealed[row][col]:
                    print(" ■ ", end="")  # 未翻开格子
                else:
                    cell = self.grid[row][col]
                    if cell == -1:
                        print(" * ", end="")  # 地雷
                    elif cell == 0:
                        print("   ", end="")  # 空白格子
                    else:
                        print(f" {cell} ", end="")  # 数字格子
            print()
        
        # 打印游戏状态信息
        print(f"\n游戏状态：")
        print(f"未翻开格子：■  |  已翻开数字格：数字  |  插旗标记：P  |  地雷：*")
        flagged_count = sum(sum(row) for row in self.flagged)
        print(f"已标记：{flagged_count} / 总地雷：{self.mines}")
    
    def play(self):
        """开始游戏"""
        print("=" * 60)
        print("欢迎来到扫雷游戏！")
        print("=" * 60)
        print(f"棋盘大小：{self.rows}×{self.cols}")
        print(f"地雷数量：{self.mines}")
        print("\n游戏规则：")
        print("1. 数字表示该格子周围8格中的地雷总数")
        print("2. 翻开所有非地雷格子即可获胜")
        print("3. 踩到地雷则游戏失败")
        print("\n操作说明：")
        print("  r 行 列  - 翻开指定格子（例如：r 3 5）")
        print("  f 行 列  - 插旗标记/取消标记（例如：f 3 5）")
        print("  q        - 退出游戏")
        print("=" * 60)
        
        while not self.game_over:
            print("\n" + "=" * 60)
            self.display_board()
            
            # 获取用户输入
            try:
                user_input = input("\n请输入操作：").strip().lower().split()
                
                if not user_input:
                    continue
                
                command = user_input[0]
                
                if command == "q":
                    print("感谢游玩！")
                    return
                
                elif command in ["r", "f"]:
                    if len(user_input) != 3:
                        print("输入格式错误！请使用：r 行 列 或 f 行 列")
                        continue
                    
                    try:
                        row = int(user_input[1])
                        col = int(user_input[2])
                    except ValueError:
                        print("坐标必须是数字！")
                        continue
                    
                    if command == "r":
                        self.reveal_cell(row, col)
                    else:  # command == "f"
                        self.toggle_flag(row, col)
                
                else:
                    print("无效命令！请使用 r（翻开）、f（标记）或 q（退出）")
            
            except KeyboardInterrupt:
                print("\n游戏被中断。")
                return
        
        # 游戏结束
        print("\n" + "=" * 60)
        self.display_board()
        
        if self.game_won:
            print("\n恭喜！你赢了！🎉")
            print("你成功翻开了所有安全格子！")
        else:
            print("\n游戏结束！💥")
            print("很遗憾，你踩到了地雷。")
        
        print("=" * 60)


def main():
    """主函数，启动游戏"""
    print("\n" + "=" * 60)
    print("扫雷游戏 Minesweeper")
    print("=" * 60)
    
    # 使用默认难度：16×16，40个地雷
    game = Minesweeper(rows=16, cols=16, mines=40)
    game.play()


if __name__ == "__main__":
    main()
