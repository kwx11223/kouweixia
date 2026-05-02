import random
from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import List, Tuple, Set


@dataclass
class Cell:
    row: int
    col: int
    is_mine: bool = False
    adjacent_mines: int = 0
    is_revealed: bool = False
    is_flagged: bool = False


class GameState(Enum):
    NOT_STARTED = "NOT_STARTED"
    PLAYING = "PLAYING"
    WON = "WON"
    LOST = "LOST"


class BoardAlgorithm:
    
    @staticmethod
    def get_neighbors(row: int, col: int, rows: int, cols: int) -> List[Tuple[int, int]]:
        neighbors = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < rows and 0 <= new_col < cols:
                    neighbors.append((new_row, new_col))
        return neighbors
    
    @staticmethod
    def _fisher_yates_shuffle_inplace(arr: List) -> None:
        n = len(arr)
        for i in range(n - 1, 0, -1):
            j = random.randint(0, i)
            arr[i], arr[j] = arr[j], arr[i]
    
    @staticmethod
    def generate_mine_positions_fisher_yates(
        rows: int, 
        cols: int, 
        mine_count: int,
        exclude_positions: Set[Tuple[int, int]] = None
    ) -> Set[Tuple[int, int]]:
        if exclude_positions is None:
            exclude_positions = set()
        
        total_cells = rows * cols
        available_count = total_cells - len(exclude_positions)
        
        if mine_count <= 0:
            raise ValueError(f"地雷数量必须大于0，当前值: {mine_count}")
        if mine_count > available_count:
            raise ValueError(f"地雷数量({mine_count})超过可用格子数({available_count})")
        if rows <= 0 or cols <= 0:
            raise ValueError(f"棋盘尺寸必须大于0，当前: {rows}x{cols}")
        
        all_positions = [(r, c) for r in range(rows) for c in range(cols)]
        
        if exclude_positions:
            available_positions = [pos for pos in all_positions if pos not in exclude_positions]
        else:
            available_positions = list(all_positions)
        
        BoardAlgorithm._fisher_yates_shuffle_inplace(available_positions)
        
        return set(available_positions[:mine_count])
    
    @staticmethod
    def generate_mine_positions(
        rows: int, 
        cols: int, 
        mine_count: int,
        exclude_positions: Set[Tuple[int, int]] = None
    ) -> Set[Tuple[int, int]]:
        return BoardAlgorithm.generate_mine_positions_fisher_yates(
            rows, cols, mine_count, exclude_positions
        )
    
    @staticmethod
    def calculate_adjacent_mines(
        rows: int,
        cols: int,
        mine_positions: Set[Tuple[int, int]]
    ) -> List[List[int]]:
        grid = [[0 for _ in range(cols)] for _ in range(rows)]
        
        mine_set = set(mine_positions)
        
        for row in range(rows):
            for col in range(cols):
                if (row, col) in mine_set:
                    grid[row][col] = -1
                    continue
                
                count = 0
                for r, c in BoardAlgorithm.get_neighbors(row, col, rows, cols):
                    if (r, c) in mine_set:
                        count += 1
                
                grid[row][col] = count
        
        return grid
    
    @staticmethod
    def expand_empty_cells_bfs(
        start_row: int,
        start_col: int,
        grid: List[List[int]],
        revealed: List[List[bool]],
        flagged: List[List[bool]]
    ) -> int:
        rows = len(grid)
        cols = len(grid[0])
        
        revealed_count = 0
        
        queue = deque()
        
        neighbors = BoardAlgorithm.get_neighbors(start_row, start_col, rows, cols)
        
        for r, c in neighbors:
            if not revealed[r][c] and not flagged[r][c]:
                revealed[r][c] = True
                revealed_count += 1
                
                if grid[r][c] == 0:
                    queue.append((r, c))
        
        while queue:
            row, col = queue.popleft()
            
            for r, c in BoardAlgorithm.get_neighbors(row, col, rows, cols):
                if not revealed[r][c] and not flagged[r][c]:
                    revealed[r][c] = True
                    revealed_count += 1
                    
                    if grid[r][c] == 0:
                        queue.append((r, c))
        
        return revealed_count
    
    @staticmethod
    def expand_empty_cells_iterative(
        start_row: int,
        start_col: int,
        grid: List[List[int]],
        revealed: List[List[bool]],
        flagged: List[List[bool]]
    ) -> None:
        BoardAlgorithm.expand_empty_cells_bfs(start_row, start_col, grid, revealed, flagged)


@dataclass
class GameConfig:
    rows: int = 16
    cols: int = 16
    mine_count: int = 40
    
    def validate(self) -> bool:
        if self.rows <= 0 or self.cols <= 0:
            raise ValueError(f"棋盘尺寸必须大于0，当前: {self.rows}x{self.cols}")
        if self.mine_count <= 0:
            raise ValueError(f"地雷数量必须大于0，当前值: {self.mine_count}")
        if self.mine_count >= self.rows * self.cols:
            raise ValueError(f"地雷数量({self.mine_count})必须小于总格子数({self.rows * self.cols})")
        return True
