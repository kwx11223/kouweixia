from typing import Tuple, Optional
from enum import Enum
from board_manager import BoardManager
from core_algorithm import GameState


class DisplaySymbols:
    UNREVEALED = "▣"
    REVEALED_EMPTY = " "
    FLAG = "⚑"
    MINE = "☠"
    EXPLODED_MINE = "💥"


class ActionType(Enum):
    REVEAL = "reveal"
    FLAG = "flag"
    QUIT = "quit"
    INVALID = "invalid"


class UserInterface:
    
    @staticmethod
    def clear_screen() -> None:
        pass
    
    @staticmethod
    def print_separator(length: int = 60) -> None:
        print("=" * length)
    
    @staticmethod
    def display_board(manager: BoardManager) -> None:
        print("   ", end="")
        for col in range(manager.cols):
            print(f"{col:3d}", end="")
        print()
        
        print("   " + "-" * (manager.cols * 3))
        
        for row in range(manager.rows):
            print(f"{row:2d} |", end="")
            for col in range(manager.cols):
                symbol = UserInterface._get_cell_symbol(
                    row, col, manager
                )
                print(f" {symbol} ", end="")
            print()
        
        print()
    
    @staticmethod
    def _get_cell_symbol(row: int, col: int, manager: BoardManager) -> str:
        if manager.flagged[row][col]:
            return DisplaySymbols.FLAG
        
        if not manager.revealed[row][col]:
            return DisplaySymbols.UNREVEALED
        
        cell_value = manager.grid[row][col]
        
        if cell_value == -1:
            if manager.game_state == GameState.LOST:
                if (row, col) == manager._last_exploded:
                    return DisplaySymbols.EXPLODED_MINE
            return DisplaySymbols.MINE
        
        if cell_value == 0:
            return DisplaySymbols.REVEALED_EMPTY
        
        return str(cell_value)
    
    @staticmethod
    def display_game_info(manager: BoardManager) -> None:
        flagged = manager.get_flagged_count()
        total_mines = manager.mine_count
        revealed = manager.get_revealed_safe_count()
        total_safe = manager.get_total_safe_cells()
        
        print(f"【游戏状态】已标记: {flagged}/{total_mines} 个地雷  |  已翻开: {revealed}/{total_safe} 个安全格")
        
        print(f"\n【符号说明】")
        print(f"  {DisplaySymbols.UNREVEALED} = 未翻开格子")
        print(f"  {DisplaySymbols.FLAG} = 已插旗标记")
        print(f"  {DisplaySymbols.MINE} = 地雷（游戏结束时显示）")
        print(f"  {DisplaySymbols.REVEALED_EMPTY} = 空白安全格")
        print(f"  1-8 = 周围地雷数量")
    
    @staticmethod
    def display_welcome() -> None:
        UserInterface.print_separator()
        print("              扫雷游戏 Minesweeper v2.0")
        UserInterface.print_separator()
        print("\n【游戏规则】")
        print("  1. 数字表示该格子周围 8 个相邻格子中的地雷总数")
        print("  2. 翻开所有非地雷格子即可获胜")
        print("  3. 踩到地雷则游戏失败")
        
        print("\n【操作说明】")
        print("  r 行 列  - 翻开指定格子（例如：r 3 5）")
        print("  f 行 列  - 插旗标记/取消标记（例如：f 3 5）")
        print("  q        - 退出游戏")
        
        print("\n【注意】")
        print("  - 坐标从 0 开始计数")
        print("  - 第一次点击永远安全（不会触发地雷）")
        print("  - 只有翻开格子才会触发胜负判定")
        UserInterface.print_separator()
    
    @staticmethod
    def get_user_input() -> Tuple[ActionType, int, int]:
        try:
            user_input = input("\n请输入操作: ").strip().lower().split()
            
            if not user_input:
                return (ActionType.INVALID, -1, -1)
            
            command = user_input[0]
            
            if command == "q":
                return (ActionType.QUIT, -1, -1)
            
            if command == "r":
                if len(user_input) != 3:
                    print("❌ 输入格式错误！请使用：r 行 列")
                    return (ActionType.INVALID, -1, -1)
                try:
                    row = int(user_input[1])
                    col = int(user_input[2])
                    return (ActionType.REVEAL, row, col)
                except ValueError:
                    print("❌ 坐标必须是数字！")
                    return (ActionType.INVALID, -1, -1)
            
            if command == "f":
                if len(user_input) != 3:
                    print("❌ 输入格式错误！请使用：f 行 列")
                    return (ActionType.INVALID, -1, -1)
                try:
                    row = int(user_input[1])
                    col = int(user_input[2])
                    return (ActionType.FLAG, row, col)
                except ValueError:
                    print("❌ 坐标必须是数字！")
                    return (ActionType.INVALID, -1, -1)
            
            print(f"❌ 无效命令: {command}")
            print("   请使用 r（翻开）、f（标记）或 q（退出）")
            return (ActionType.INVALID, -1, -1)
        
        except EOFError:
            print("\n\n游戏被中断。")
            return (ActionType.QUIT, -1, -1)
        except KeyboardInterrupt:
            print("\n\n游戏被中断。")
            return (ActionType.QUIT, -1, -1)
    
    @staticmethod
    def display_game_over(manager: BoardManager, won: bool) -> None:
        UserInterface.print_separator()
        
        if won:
            print("\n🎉🎉🎉 恭喜！你赢了！🎉🎉🎉")
            print("你成功翻开了所有安全格子！")
        else:
            print("\n💥💥💥 游戏结束！💥💥💥")
            print("很遗憾，你踩到了地雷。")
        
        UserInterface.print_separator()
    
    @staticmethod
    def display_action_result(action: ActionType, row: int, col: int, success: bool, message: str = None) -> None:
        if success:
            if action == ActionType.REVEAL:
                print(f"✅ 已翻开格子 ({row}, {col})")
            elif action == ActionType.FLAG:
                if message == "flagged":
                    print(f"🚩 已在 ({row}, {col}) 插旗标记")
                else:
                    print(f"🏳️  已取消 ({row}, {col}) 的标记")
        else:
            print(f"❌ 操作失败: {message}")
