from core_algorithm import GameConfig, GameState
from board_manager import BoardManager
from user_interface import UserInterface, ActionType


def main():
    config = GameConfig(rows=16, cols=16, mine_count=40)
    
    manager = BoardManager(config)
    
    UserInterface.display_welcome()
    
    while not manager.is_game_over():
        print("\n" + "=" * 60)
        UserInterface.display_board(manager)
        UserInterface.display_game_info(manager)
        
        action, row, col = UserInterface.get_user_input()
        
        if action == ActionType.QUIT:
            print("感谢游玩！")
            return
        
        elif action == ActionType.REVEAL:
            if not manager.is_valid_position(row, col):
                print(f"❌ 坐标 ({row}, {col}) 超出范围！")
                print(f"   有效范围：行 0-{manager.rows-1}，列 0-{manager.cols-1}")
                continue
            
            if manager.revealed[row][col]:
                print(f"❌ 格子 ({row}, {col}) 已经翻开了！")
                continue
            
            if manager.flagged[row][col]:
                print(f"❌ 格子 ({row}, {col}) 已被标记，请先取消标记！")
                continue
            
            manager.reveal_cell(row, col)
        
        elif action == ActionType.FLAG:
            if not manager.is_valid_position(row, col):
                print(f"❌ 坐标 ({row}, {col}) 超出范围！")
                print(f"   有效范围：行 0-{manager.rows-1}，列 0-{manager.cols-1}")
                continue
            
            if manager.revealed[row][col]:
                print(f"❌ 已翻开的格子 ({row}, {col}) 不能标记！")
                continue
            
            result = manager.toggle_flag(row, col)
            
            if result is not None:
                if result:
                    print(f"🚩 已在 ({row}, {col}) 插旗标记")
                else:
                    print(f"🏳️  已取消 ({row}, {col}) 的标记")
        
        elif action == ActionType.INVALID:
            continue
    
    print("\n" + "=" * 60)
    UserInterface.display_board(manager)
    
    UserInterface.display_game_over(manager, manager.is_game_won())


if __name__ == "__main__":
    main()
