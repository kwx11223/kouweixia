#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
森林冰火人 - 文字版双人闯关小游戏
主游戏入口文件
整合所有游戏组件，实现完整的游戏流程

游戏规则：
1. 火娃（火）使用 WASD 键控制，冰娃（冰）使用 IJKL 键控制
2. 火娃不能触碰冰池（I），冰娃不能触碰火焰池（F）
3. 两个角色都到达终点（E）才算通关
4. 角色不能穿过墙壁（#）
5. 按 Q 键退出游戏，按 R 键重新开始
"""

import os
import sys

# 导入游戏常量和配置
from game_constants import (
    EXIT_KEYS, RESTART_KEYS,
    MESSAGE_INVALID_INPUT, MESSAGE_EMPTY_INPUT, MESSAGE_GARBAGE_INPUT
)

# 导入游戏逻辑组件
from game_logic import GameLogic


def get_single_char_input():
    """
    获取单个字符输入（跨平台兼容）
    
    返回:
        用户输入的单个字符，如果输入无效则返回 None
    """
    try:
        # Windows系统使用 msvcrt 模块获取单个字符
        if os.name == 'nt':
            import msvcrt
            key = msvcrt.getch()
            
            # 处理特殊键（如箭头键，会返回两个字节）
            if key in (b'\xe0', b'\x00'):
                # 跳过第二个字节
                msvcrt.getch()
                return None
            
            # 尝试解码为字符串
            try:
                decoded_key = key.decode('utf-8')
                return decoded_key
            except UnicodeDecodeError:
                # 解码失败，可能是特殊字符
                return None
        
        # 非Windows系统使用标准输入
        else:
            # 设置终端为原始模式以获取单个字符
            import tty
            import termios
            
            # 获取当前终端设置
            old_settings = termios.tcgetattr(sys.stdin)
            
            try:
                # 设置终端为原始模式
                tty.setraw(sys.stdin.fileno())
                
                # 读取单个字符
                char = sys.stdin.read(1)
                
                # 处理特殊字符
                if char == '\x1b':  # ESC 键
                    # 可能是箭头键序列，尝试读取更多字符
                    seq = sys.stdin.read(2)
                    if seq:
                        return None  # 忽略箭头键等特殊键
                    return char
                
                return char
            
            finally:
                # 恢复终端设置
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
    
    except Exception:
        # 发生任何异常，返回 None
        return None


def wait_for_any_key():
    """
    等待用户按下任意键
    用于显示提示信息后暂停
    """
    print("按任意键继续...", end="", flush=True)
    get_single_char_input()
    print()  # 换行


def main():
    """
    主游戏函数
    实现完整的游戏流程：初始化 -> 游戏循环 -> 结束处理 -> 重新开始/退出
    """
    # 创建游戏逻辑实例
    game_logic = GameLogic()
    
    # 游戏主循环（支持重新开始）
    while True:
        # 重置游戏状态
        game_logic.reset_game()
        
        # 游戏进行中循环
        while game_logic.is_playing():
            # 渲染当前游戏状态
            game_logic.render_game()
            
            # 提示用户输入
            print("请输入移动指令: ", end="", flush=True)
            
            # 获取用户输入
            user_input = get_single_char_input()
            
            # 处理输入
            if user_input is None:
                # 无效输入（如特殊键）
                print(f"\n{MESSAGE_GARBAGE_INPUT}")
                wait_for_any_key()
                continue
            
            # 处理游戏输入
            continue_game, message = game_logic.process_game_input(user_input)
            
            # 显示消息（如果有）
            if message:
                print(f"\n{message}")
                
                # 如果是退出游戏，不等待按键
                if message != "退出游戏":
                    wait_for_any_key()
            
            # 检查是否需要退出游戏
            if not continue_game:
                if message == "退出游戏":
                    # 清屏并显示退出消息
                    game_logic.game_renderer.clear_screen()
                    print("感谢游玩森林冰火人！")
                    return
        
        # 游戏结束处理（胜利或失败）
        if game_logic.is_game_over():
            # 渲染游戏结束界面
            game_logic.render_game_over()
            
            # 等待用户选择（重新开始或退出）
            while True:
                print("请选择: ", end="", flush=True)
                
                # 获取用户输入
                endgame_input = get_single_char_input()
                
                # 处理输入
                if endgame_input is None:
                    print(f"\n{MESSAGE_GARBAGE_INPUT}")
                    print("请按 R 键重新开始，按 Q 键退出游戏")
                    continue
                
                # 处理游戏结束界面的输入
                action = game_logic.process_endgame_input(endgame_input)
                
                if action == 'restart':
                    # 重新开始游戏
                    break
                
                elif action == 'exit':
                    # 退出游戏
                    game_logic.game_renderer.clear_screen()
                    print("感谢游玩森林冰火人！")
                    return
                
                # 无效输入，继续循环
                else:
                    continue
        
        elif game_logic.is_game_won():
            # 渲染游戏胜利界面
            game_logic.render_victory()
            
            # 等待用户选择（重新开始或退出）
            while True:
                print("请选择: ", end="", flush=True)
                
                # 获取用户输入
                endgame_input = get_single_char_input()
                
                # 处理输入
                if endgame_input is None:
                    print(f"\n{MESSAGE_GARBAGE_INPUT}")
                    print("请按 R 键重新开始，按 Q 键退出游戏")
                    continue
                
                # 处理游戏结束界面的输入
                action = game_logic.process_endgame_input(endgame_input)
                
                if action == 'restart':
                    # 重新开始游戏
                    break
                
                elif action == 'exit':
                    # 退出游戏
                    game_logic.game_renderer.clear_screen()
                    print("感谢游玩森林冰火人！")
                    return
                
                # 无效输入，继续循环
                else:
                    continue


if __name__ == "__main__":
    try:
        # 运行主游戏函数
        main()
    
    except KeyboardInterrupt:
        # 处理 Ctrl+C 中断
        print("\n\n游戏已中断，感谢游玩！")
        sys.exit(0)
    
    except Exception as e:
        # 处理其他异常
        print(f"\n\n游戏发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
