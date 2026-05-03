#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文字版森林冰火人双人闯关小游戏
实现双角色独立操控，火娃和冰娃需要合作通过迷宫关卡
"""

import os
import sys


class ForestFireIceGame:
    """森林冰火人游戏主类"""
    
    # 游戏地图元素定义
    EMPTY = '.'        # 空地
    WALL = '#'         # 墙壁
    FIRE_POOL = 'F'    # 火焰池
    ICE_POOL = 'I'     # 冰池
    EXIT = 'E'         # 终点之门
    
    # 角色符号
    FIRE_PLAYER = '火'  # 火娃
    ICE_PLAYER = '冰'   # 冰娃
    
    # 方向定义
    DIRECTIONS = {
        'w': (-1, 0),  # 上
        's': (1, 0),   # 下
        'a': (0, -1),  # 左
        'd': (0, 1),   # 右
        'W': (-1, 0),
        'S': (1, 0),
        'A': (0, -1),
        'D': (0, 1)
    }
    
    # 第二玩家控制键（使用箭头键的替代方案）
    # 由于控制台输入限制，使用不同的字母键
    PLAYER2_KEYS = {
        'i': (-1, 0),  # 上
        'k': (1, 0),   # 下
        'j': (0, -1),  # 左
        'l': (0, 1),   # 右
        'I': (-1, 0),
        'K': (1, 0),
        'J': (0, -1),
        'L': (0, 1)
    }
    
    def __init__(self):
        """初始化游戏"""
        # 固定迷宫关卡地图设计
        # 15x15 网格地图
        self.level_map = [
            ['#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#'],
            ['#', '.', '.', '.', '#', '.', '.', '.', '.', '.', '#', '.', '.', '.', '#'],
            ['#', '.', '#', '.', '#', '.', 'F', '.', 'I', '.', '#', '.', '#', '.', '#'],
            ['#', '.', '#', '.', '.', '.', '.', '.', '.', '.', '.', '.', '#', '.', '#'],
            ['#', '.', '#', '#', '#', '.', '#', '#', '#', '.', '#', '#', '#', '.', '#'],
            ['#', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '#'],
            ['#', '#', '#', '.', '#', '#', '#', '.', '#', '#', '#', '.', '#', '#', '#'],
            ['#', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '#'],
            ['#', '.', 'I', '.', '#', '.', '.', '.', '.', '.', '#', '.', 'F', '.', '#'],
            ['#', '.', '.', '.', '#', '.', '.', '.', '.', '.', '#', '.', '.', '.', '#'],
            ['#', '#', '#', '.', '#', '#', '#', '.', '#', '#', '#', '.', '#', '#', '#'],
            ['#', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '.', '#'],
            ['#', '.', '#', '#', '#', '.', '#', '#', '#', '.', '#', '#', '#', '.', '#'],
            ['#', '.', '.', '.', '.', '.', '.', 'E', '.', '.', '.', '.', '.', '.', '#'],
            ['#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#']
        ]
        
        # 角色初始位置
        self.fire_player_pos = [1, 1]    # 火娃初始位置 (行, 列)
        self.ice_player_pos = [1, 13]    # 冰娃初始位置 (行, 列)
        
        # 游戏状态
        self.game_over = False
        self.game_won = False
        self.fire_reached_exit = False
        self.ice_reached_exit = False
        
    def clear_screen(self):
        """清除控制台屏幕"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def draw_map(self):
        """绘制游戏地图，包括边框和所有元素"""
        self.clear_screen()
        
        # 打印游戏标题
        print("=" * 45)
        print("          森林冰火人 - 双人闯关游戏")
        print("=" * 45)
        print()
        
        # 打印控制说明
        print("【控制说明】")
        print(f"火娃({self.FIRE_PLAYER}): W(上) A(左) S(下) D(右)")
        print(f"冰娃({self.ICE_PLAYER}): I(上) J(左) K(下) L(右)")
        print("按 Q 键退出游戏")
        print()
        
        # 打印地图元素说明
        print("【地图说明】")
        print(f"{self.WALL} 墙壁 | {self.FIRE_POOL} 火焰池(冰娃危险) | {self.ICE_POOL} 冰池(火娃危险) | {self.EXIT} 终点")
        print()
        
        # 绘制地图边框和内容
        # 顶部边框
        print("+" + "-" * (len(self.level_map[0]) * 2 - 1) + "+")
        
        for i, row in enumerate(self.level_map):
            # 左侧边框
            line = "|"
            for j, cell in enumerate(row):
                # 检查当前位置是否有角色
                if i == self.fire_player_pos[0] and j == self.fire_player_pos[1]:
                    # 火娃位置
                    if self.fire_reached_exit:
                        line += f"✓{self.FIRE_PLAYER}"
                    else:
                        line += f" {self.FIRE_PLAYER}"
                elif i == self.ice_player_pos[0] and j == self.ice_player_pos[1]:
                    # 冰娃位置
                    if self.ice_reached_exit:
                        line += f"✓{self.ICE_PLAYER}"
                    else:
                        line += f" {self.ICE_PLAYER}"
                else:
                    # 地图元素
                    if cell == self.WALL:
                        line += " #"
                    elif cell == self.FIRE_POOL:
                        line += " F"
                    elif cell == self.ICE_POOL:
                        line += " I"
                    elif cell == self.EXIT:
                        line += " E"
                    else:  # 空地
                        line += " ."
            
            # 右侧边框
            line += " |"
            print(line)
        
        # 底部边框
        print("+" + "-" * (len(self.level_map[0]) * 2 - 1) + "+")
        
        # 打印游戏状态
        print()
        print(f"火娃状态: {'已到达终点' if self.fire_reached_exit else '在途中'}")
        print(f"冰娃状态: {'已到达终点' if self.ice_reached_exit else '在途中'}")
        print()
    
    def is_valid_move(self, row, col):
        """检查移动是否有效（墙壁碰撞检测）"""
        # 检查边界
        if row < 0 or row >= len(self.level_map):
            return False
        if col < 0 or col >= len(self.level_map[0]):
            return False
        
        # 检查是否是墙壁
        if self.level_map[row][col] == self.WALL:
            return False
        
        return True
    
    def check_terrain_collision(self, player_type, row, col):
        """检查角色与地形的碰撞（火池、冰池、终点）"""
        terrain = self.level_map[row][col]
        
        # 火娃不能碰冰池
        if player_type == 'fire' and terrain == self.ICE_POOL:
            return False, "火娃触碰了冰池，游戏失败！"
        
        # 冰娃不能碰火池
        if player_type == 'ice' and terrain == self.FIRE_POOL:
            return False, "冰娃触碰了火焰池，游戏失败！"
        
        # 检查是否到达终点
        if terrain == self.EXIT:
            if player_type == 'fire':
                self.fire_reached_exit = True
            else:
                self.ice_reached_exit = True
        
        return True, ""
    
    def move_player(self, player_type, direction):
        """移动指定角色"""
        # 根据角色类型获取当前位置
        if player_type == 'fire':
            current_pos = self.fire_player_pos
        else:
            current_pos = self.ice_player_pos
        
        # 计算新位置
        new_row = current_pos[0] + direction[0]
        new_col = current_pos[1] + direction[1]
        
        # 检查墙壁碰撞
        if not self.is_valid_move(new_row, new_col):
            return True, "无法移动到该位置（墙壁或边界）"
        
        # 检查地形碰撞
        valid, message = self.check_terrain_collision(player_type, new_row, new_col)
        if not valid:
            self.game_over = True
            return False, message
        
        # 更新角色位置
        if player_type == 'fire':
            self.fire_player_pos = [new_row, new_col]
        else:
            self.ice_player_pos = [new_row, new_col]
        
        # 检查是否两个角色都到达了终点
        if self.fire_reached_exit and self.ice_reached_exit:
            self.game_won = True
        
        return True, ""
    
    def process_input(self, user_input):
        """处理用户输入"""
        user_input = user_input.strip()
        
        if not user_input:
            return True, "请输入有效指令"
        
        # 检查是否是退出指令
        if user_input.lower() == 'q':
            return False, "退出游戏"
        
        # 处理火娃移动 (WASD 键)
        if user_input in self.DIRECTIONS:
            direction = self.DIRECTIONS[user_input]
            return self.move_player('fire', direction)
        
        # 处理冰娃移动 (IJKL 键)
        if user_input in self.PLAYER2_KEYS:
            direction = self.PLAYER2_KEYS[user_input]
            return self.move_player('ice', direction)
        
        # 非法输入
        return True, f"无效输入 '{user_input}'。请使用 WASD 控制火娃，IJKL 控制冰娃，Q 退出游戏。"
    
    def reset_game(self):
        """重置游戏状态，重新开始"""
        # 重置角色位置
        self.fire_player_pos = [1, 1]
        self.ice_player_pos = [1, 13]
        
        # 重置游戏状态
        self.game_over = False
        self.game_won = False
        self.fire_reached_exit = False
        self.ice_reached_exit = False
    
    def show_game_over_screen(self, message):
        """显示游戏结束界面"""
        self.clear_screen()
        print("=" * 45)
        print("              游戏结束！")
        print("=" * 45)
        print()
        print(f"失败原因: {message}")
        print()
        print("按 R 键重新开始，按 Q 键退出游戏")
        print()
    
    def show_victory_screen(self):
        """显示胜利界面"""
        self.clear_screen()
        print("=" * 45)
        print("              恭喜通关！")
        print("=" * 45)
        print()
        print("火娃和冰娃都成功到达了终点！")
        print("你们的合作非常出色！")
        print()
        print("按 R 键重新开始，按 Q 键退出游戏")
        print()
    
    def get_user_input(self):
        """获取用户输入（兼容不同系统）"""
        try:
            # 在Windows系统上使用msvcrt获取单个字符
            if os.name == 'nt':
                import msvcrt
                key = msvcrt.getch()
                # 处理特殊键（如箭头键）
                if key in (b'\xe0', b'\x00'):
                    msvcrt.getch()  # 跳过第二个字节
                    return None
                try:
                    return key.decode('utf-8')
                except:
                    return None
            else:
                # 在非Windows系统上使用标准输入
                return input()
        except:
            return None
    
    def run(self):
        """运行游戏主循环"""
        while True:
            # 重置游戏状态
            self.reset_game()
            
            # 游戏主循环
            while not self.game_over and not self.game_won:
                self.draw_map()
                
                print("请输入移动指令: ", end="", flush=True)
                
                # 获取用户输入
                user_input = self.get_user_input()
                if user_input is None:
                    continue
                
                # 处理输入
                continue_game, message = self.process_input(user_input)
                
                # 显示提示信息
                if message:
                    print(f"\n{message}")
                    print("按任意键继续...", end="", flush=True)
                    self.get_user_input()
                
                # 检查是否需要退出游戏
                if not continue_game:
                    if message == "退出游戏":
                        self.clear_screen()
                        print("感谢游玩森林冰火人！")
                        return
            
            # 游戏结束或胜利
            if self.game_over:
                # 查找失败原因
                fail_message = "游戏失败"
                # 检查火娃位置
                if self.level_map[self.fire_player_pos[0]][self.fire_player_pos[1]] == self.ICE_POOL:
                    fail_message = "火娃触碰了冰池，游戏失败！"
                # 检查冰娃位置
                elif self.level_map[self.ice_player_pos[0]][self.ice_player_pos[1]] == self.FIRE_POOL:
                    fail_message = "冰娃触碰了火焰池，游戏失败！"
                
                self.show_game_over_screen(fail_message)
            else:
                self.show_victory_screen()
            
            # 等待用户选择
            while True:
                print("请选择: ", end="", flush=True)
                choice = self.get_user_input()
                if choice is None:
                    continue
                
                choice = choice.lower()
                if choice == 'r':
                    # 重新开始
                    break
                elif choice == 'q':
                    # 退出游戏
                    self.clear_screen()
                    print("感谢游玩森林冰火人！")
                    return
                else:
                    print(f"\n无效输入 '{choice}'。请按 R 键重新开始，按 Q 键退出游戏。")


def main():
    """主函数"""
    try:
        game = ForestFireIceGame()
        game.run()
    except KeyboardInterrupt:
        print("\n\n游戏已中断，感谢游玩！")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n游戏发生错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
