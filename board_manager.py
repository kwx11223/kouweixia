from typing import List, Set, Tuple, Optional
from core_algorithm import (
    BoardAlgorithm, 
    GameConfig, 
    GameState
)


class BoardManager:
    
    def __init__(self, config: GameConfig):
        config.validate()
        
        self.config = config
        self.rows = config.rows
        self.cols = config.cols
        self.mine_count = config.mine_count
        
        self.game_state: GameState = GameState.NOT_STARTED
        self.grid: List[List[int]] = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.revealed: List[List[bool]] = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flagged: List[List[bool]] = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.mine_positions: Set[Tuple[int, int]] = set()
        
        self._revealed_safe_count: int = 0
        self._flagged_count: int = 0
        self._last_exploded: Tuple[int, int] = (-1, -1)
    
    def is_valid_position(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols
    
    def initialize_mines(self, exclude_row: int, exclude_col: int) -> None:
        if self.game_state != GameState.NOT_STARTED:
            return
        
        exclude_positions = set()
        exclude_positions.add((exclude_row, exclude_col))
        for r, c in BoardAlgorithm.get_neighbors(exclude_row, exclude_col, self.rows, self.cols):
            exclude_positions.add((r, c))
        
        self.mine_positions = BoardAlgorithm.generate_mine_positions(
            self.rows, self.cols, self.mine_count, exclude_positions
        )
        
        self.grid = BoardAlgorithm.calculate_adjacent_mines(
            self.rows, self.cols, self.mine_positions
        )
        
        self.game_state = GameState.PLAYING
    
    def reveal_cell(self, row: int, col: int) -> GameState:
        if self.game_state in [GameState.WON, GameState.LOST]:
            return self.game_state
        
        if not self.is_valid_position(row, col):
            return self.game_state
        
        if self.revealed[row][col]:
            return self.game_state
        
        if self.flagged[row][col]:
            return self.game_state
        
        if self.game_state == GameState.NOT_STARTED:
            self.initialize_mines(row, col)
        
        self.revealed[row][col] = True
        
        if self.grid[row][col] == -1:
            self._last_exploded = (row, col)
            self.game_state = GameState.LOST
            self._reveal_all_mines()
            return self.game_state
        
        self._revealed_safe_count += 1
        
        if self.grid[row][col] == 0:
            expanded_count = BoardAlgorithm.expand_empty_cells_bfs(
                row, col, self.grid, self.revealed, self.flagged
            )
            self._revealed_safe_count += expanded_count
        
        self._check_win()
        return self.game_state
    
    def toggle_flag(self, row: int, col: int) -> Optional[bool]:
        if self.game_state in [GameState.WON, GameState.LOST]:
            return None
        
        if not self.is_valid_position(row, col):
            return None
        
        if self.revealed[row][col]:
            return None
        
        self.flagged[row][col] = not self.flagged[row][col]
        
        if self.flagged[row][col]:
            self._flagged_count += 1
        else:
            self._flagged_count -= 1
        
        return self.flagged[row][col]
    
    def _recalculate_revealed_count(self) -> None:
        count = 0
        for row in range(self.rows):
            for col in range(self.cols):
                if self.revealed[row][col] and self.grid[row][col] != -1:
                    count += 1
        self._revealed_safe_count = count
    
    def _check_win(self) -> None:
        if self.game_state != GameState.PLAYING:
            return
        
        total_safe_cells = self.rows * self.cols - self.mine_count
        
        if self._revealed_safe_count == total_safe_cells:
            self.game_state = GameState.WON
    
    def _reveal_all_mines(self) -> None:
        for row, col in self.mine_positions:
            self.revealed[row][col] = True
    
    def get_revealed_safe_count(self) -> int:
        return self._revealed_safe_count
    
    def get_flagged_count(self) -> int:
        return self._flagged_count
    
    def get_total_safe_cells(self) -> int:
        return self.rows * self.cols - self.mine_count
    
    def is_game_over(self) -> bool:
        return self.game_state in [GameState.WON, GameState.LOST]
    
    def is_game_won(self) -> bool:
        return self.game_state == GameState.WON
