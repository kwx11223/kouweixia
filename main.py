import os
import sys

# 导入自定义模块
import board
import game_logic

def get_input():
    """输入指令处理 - 处理方向键输入（Unix/Linux/Mac系统）"""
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
    """输入指令处理 - 处理方向键输入（Windows系统）"""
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

def display_game_info():
    """显示游戏信息"""
    print("=" * 40)
    print(f"{'2048 文字版游戏':^40}")
    print("=" * 40)
    print(f"当前分数: {board.get_score()}")
    print("-" * 40)

def display_operation_guide():
    """显示操作指南"""
    print("操作说明:")
    print("  ↑ 或 W: 向上滑动")
    print("  ↓ 或 S: 向下滑动")
    print("  ← 或 A: 向左滑动")
    print("  → 或 D: 向右滑动")
    print("  Q: 退出游戏")
    print("-" * 40)

def display_result_message(message, score_before, score_after):
    """
    显示操作结果消息
    每次操作后清晰提示移动方向与结果
    """
    print("-" * 40)
    print(f"操作结果: {message}")
    
    # 显示分数变化
    if score_after > score_before:
        print(f"分数变化: +{score_after - score_before} 分")
    elif score_after < score_before:
        print(f"分数变化: -{score_before - score_after} 分")
    else:
        print("分数变化: 无变化")
    
    print("-" * 40)

def display_win_message():
    """显示胜利消息"""
    board.clear_screen()
    print("=" * 40)
    print(f"{'🎉 恭喜！你赢了！🎉':^40}")
    print("=" * 40)
    print(f"你成功合成了 2048！")
    print(f"你的最终分数: {board.get_score()}")
    print("=" * 40)
    print("\n感谢游玩2048文字版！")

def display_loss_message():
    """显示失败消息"""
    board.clear_screen()
    print("=" * 40)
    print(f"{'😢 游戏结束 😢':^40}")
    print("=" * 40)
    print("棋盘已满且无法继续移动。")
    print(f"你的最终分数: {board.get_score()}")
    print("=" * 40)
    print("\n感谢游玩2048文字版！")

def main():
    """主函数 - 整合所有模块"""
    
    # 初始化游戏
    game_logic.reset_game()
    
    # 游戏主循环
    while not game_logic.is_game_over() and not game_logic.is_game_won():
        # 显示游戏信息
        board.clear_screen()
        display_game_info()
        
        # 渲染棋盘
        board.render_board()
        
        # 显示操作指南
        display_operation_guide()
        
        # 保存操作前的分数
        score_before = board.get_score()
        
        # 获取用户输入
        print("请输入操作: ")
        if os.name == 'nt':
            # Windows系统
            direction = get_input_windows()
        else:
            # Unix/Linux/Mac系统
            direction = get_input()
        
        if direction == 'quit':
            print("\n感谢游玩！")
            break
        
        if direction:
            # 处理移动
            moved, direction_name, result_message = game_logic.process_direction(direction)
            
            # 获取操作后的分数
            score_after = board.get_score()
            
            if moved:
                # 如果有移动，添加新的随机方块
                board.add_random_tile()
                
                # 显示操作结果
                board.clear_screen()
                display_game_info()
                board.render_board()
                display_result_message(result_message, score_before, score_after)
                
                # 暂停一下让用户看到结果
                print("\n按任意键继续...")
                if os.name == 'nt':
                    import msvcrt
                    msvcrt.getch()
                else:
                    import tty
                    import termios
                    original_settings = termios.tcgetattr(sys.stdin)
                    try:
                        tty.setcbreak(sys.stdin.fileno())
                        sys.stdin.read(1)
                    finally:
                        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, original_settings)
                
                # 检查是否获胜（合成2048立即胜利并展示总分）
                if game_logic.check_win():
                    display_win_message()
                    break
                
                # 检查是否失败（棋盘填满 + 无有效滑动）
                if game_logic.check_loss():
                    display_loss_message()
                    break
            else:
                # 显示无效操作结果
                board.clear_screen()
                display_game_info()
                board.render_board()
                display_result_message(result_message, score_before, score_after)
                
                # 暂停一下让用户看到结果
                print("\n按任意键继续...")
                if os.name == 'nt':
                    import msvcrt
                    msvcrt.getch()
                else:
                    import tty
                    import termios
                    original_settings = termios.tcgetattr(sys.stdin)
                    try:
                        tty.setcbreak(sys.stdin.fileno())
                        sys.stdin.read(1)
                    finally:
                        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, original_settings)
        else:
            # 无效输入
            print("无效输入，请使用方向键或按Q退出。")
            # 暂停一下让用户看到提示
            print("\n按任意键继续...")
            if os.name == 'nt':
                import msvcrt
                msvcrt.getch()
            else:
                import tty
                import termios
                original_settings = termios.tcgetattr(sys.stdin)
                try:
                    tty.setcbreak(sys.stdin.fileno())
                    sys.stdin.read(1)
                finally:
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, original_settings)

if __name__ == "__main__":
    main()
