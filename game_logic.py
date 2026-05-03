#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏逻辑文件
包含森林冰火人游戏的核心逻辑：碰撞检测、移动逻辑、状态管理等
"""

import os
import sys
from game_constants import *


class Player:
    """
    玩家角色类
    封装角色的位置、状态和相关方法
    """
    
    def __init__(self, player_type, initial_position, symbol):
        """
        初始化玩家角色
        
        参数:
            player_type: 角色类型 (fire_boy 或 ice_girl)
            initial_position: 初始位置 [行, 列]
            symbol: 角色显示符号
        """
        self.player_type = player_type
        self.current_row = initial_position[0]
        self.current_col = initial_position[1]
        self.symbol = symbol
        self.has_reached_exit = False
        self.is_active = True
    
    def get_position(self):
        """
        获取当前位置
        
        返回:
            [行, 列] 格式的位置列表
        """
        return [self.current_row, self.current_col]
    
    def set_position(self, new_row, new_col):
        """
        设置新位置
        
        参数:
            new_row: 新的行号
            new_col: 新的列号
        """
        self.current_row = new_row
        self.current_col = new_col
    
    def mark_reached_exit(self):
        """标记角色已到达终点"""
        self.has_reached_exit = True
    
    def deactivate(self):
        """使角色失效（游戏失败时使用）"""
        self.is_active = False


class GameState:
    """
    游戏状态管理类
    管理游戏的当前状态、消息和胜利/失败条件
    """
    
    def __init__(self):
        """初始化游戏状态"""
        self.current_state = GAME_STATE_PLAYING
        self.game_message = ""
        self.fire_boy_reached_exit = False
        self.ice_girl_reached_exit = False
    
    def set_game_over(self, message):
        """
        设置游戏失败状态
        
        参数:
            message: 失败原因消息
        """
        self.current_state = GAME_STATE_OVER
        self.game_message = message
    
    def set_game_won(self, message):
        """
        设置游戏胜利状态
        
        参数:
            message: 胜利消息
        """
        self.current_state = GAME_STATE_WON
        self.game_message = message
    
    def set_playing(self):
        """设置游戏为进行中状态"""
        self.current_state = GAME_STATE_PLAYING
        self.game_message = ""
    
    def is_playing(self):
        """检查游戏是否在进行中"""
        return self.current_state == GAME_STATE_PLAYING
    
    def is_game_over(self):
        """检查游戏是否失败"""
        return self.current_state == GAME_STATE_OVER
    
    def is_game_won(self):
        """检查游戏是否胜利"""
        return self.current_state == GAME_STATE_WON


class CollisionDetector:
    """
    碰撞检测器类
    负责检测墙壁碰撞、地形碰撞和边界碰撞
    """
    
    def __init__(self, level_map):
        """
        初始化碰撞检测器
        
        参数:
            level_map: 游戏地图二维数组
        """
        self.level_map = level_map
        self.map_rows = len(level_map)
        self.map_cols = len(level_map[0]) if self.map_rows > 0 else 0
    
    def is_within_bounds(self, row, col):
        """
        检查坐标是否在地图边界内
        
        参数:
            row: 行号
            col: 列号
        
        返回:
            True 如果在边界内，False 否则
        """
        # 严格检查边界：行号必须在 0 到 map_rows-1 之间
        # 列号必须在 0 到 map_cols-1 之间
        return 0 <= row < self.map_rows and 0 <= col < self.map_cols
    
    def is_wall(self, row, col):
        """
        检查指定位置是否是墙壁
        
        参数:
            row: 行号
            col: 列号
        
        返回:
            True 如果是墙壁，False 否则
        """
        # 首先检查是否在边界内
        if not self.is_within_bounds(row, col):
            return False
        
        # 检查地形类型
        return self.level_map[row][col] == WALL_TERRAIN
    
    def can_move_to(self, row, col):
        """
        检查是否可以移动到指定位置（墙壁碰撞检测）
        
        参数:
            row: 目标行号
            col: 目标列号
        
        返回:
            (是否可以移动, 原因消息) 元组
        """
        # 1. 严格边界检查
        if not self.is_within_bounds(row, col):
            return False, MESSAGE_WALL_COLLISION + "（超出地图边界）"
        
        # 2. 严格墙壁碰撞检查
        if self.is_wall(row, col):
            return False, MESSAGE_WALL_COLLISION + "（前方是墙壁）"
        
        # 3. 可以移动
        return True, ""
    
    def check_terrain_collision(self, player_type, row, col):
        """
        检查角色与地形的碰撞（火池、冰池、终点）
        
        参数:
            player_type: 角色类型 (fire_boy 或 ice_girl)
            row: 当前行号
            col: 当前列号
        
        返回:
            (是否安全, 消息) 元组
            如果不安全，消息包含失败原因
            如果安全，消息可能包含到达终点的提示
        """
        # 1. 首先确保位置有效
        if not self.is_within_bounds(row, col):
            return False, "位置超出地图边界"
        
        # 2. 获取地形类型
        terrain = self.level_map[row][col]
        
        # 3. 火娃特殊地形检测
        if player_type == PLAYER_TYPE_FIRE_BOY:
            # 火娃不能触碰冰池
            if terrain == ICE_POOL_TERRAIN:
                return False, MESSAGE_FIRE_BOY_HIT_ICE_POOL
            
            # 火娃可以安全通过火焰池
        
        # 4. 冰娃特殊地形检测
        elif player_type == PLAYER_TYPE_ICE_GIRL:
            # 冰娃不能触碰火焰池
            if terrain == FIRE_POOL_TERRAIN:
                return False, MESSAGE_ICE_GIRL_HIT_FIRE_POOL
            
            # 冰娃可以安全通过冰池
        
        # 5. 检查是否到达终点
        if terrain == EXIT_TERRAIN:
            if player_type == PLAYER_TYPE_FIRE_BOY:
                return True, MESSAGE_FIRE_BOY_REACHED_EXIT
            else:
                return True, MESSAGE_ICE_GIRL_REACHED_EXIT
        
        # 6. 其他地形（空地）都是安全的
        return True, ""


class InputHandler:
    """
    输入处理器类
    负责处理用户输入，验证输入有效性，拦截无效输入
    """
    
    def __init__(self):
        """初始化输入处理器"""
        # 有效按键集合（从常量导入）
        self.valid_keys = VALID_KEYS
    
    def validate_input(self, user_input):
        """
        验证用户输入的有效性
        
        参数:
            user_input: 用户输入的原始字符串
        
        返回:
            (是否有效, 处理后的输入, 错误消息) 元组
        """
        # 1. 检查空输入（包括只包含空白字符的输入）
        if user_input is None:
            return False, None, MESSAGE_GARBAGE_INPUT
        
        # 去除首尾空白字符
        stripped_input = user_input.strip()
        
        # 2. 检查空输入
        if not stripped_input:
            return False, None, MESSAGE_EMPTY_INPUT
        
        # 3. 检查输入长度（应该是单个字符）
        if len(stripped_input) != 1:
            return False, None, MESSAGE_INVALID_INPUT + "（请输入单个字符）"
        
        # 4. 检查是否是有效按键
        if stripped_input not in self.valid_keys:
            return False, stripped_input, MESSAGE_INVALID_INPUT
        
        # 5. 输入有效
        return True, stripped_input, ""
    
    def get_input_type(self, valid_input):
        """
        获取有效输入的类型
        
        参数:
            valid_input: 验证后的有效输入字符
        
        返回:
            输入类型: 'fire_boy_move', 'ice_girl_move', 'exit', 'restart' 或 'unknown'
        """
        # 检查是否是火娃移动键
        if valid_input in FIRE_BOY_CONTROLS:
            return 'fire_boy_move'
        
        # 检查是否是冰娃移动键
        if valid_input in ICE_GIRL_CONTROLS:
            return 'ice_girl_move'
        
        # 检查是否是退出键
        if valid_input in EXIT_KEYS:
            return 'exit'
        
        # 检查是否是重新开始键
        if valid_input in RESTART_KEYS:
            return 'restart'
        
        # 未知类型
        return 'unknown'
    
    def get_direction(self, input_type, valid_input):
        """
        根据输入类型和按键获取移动方向
        
        参数:
            input_type: 输入类型 ('fire_boy_move' 或 'ice_girl_move')
            valid_input: 验证后的有效输入字符
        
        返回:
            (行偏移量, 列偏移量) 元组，如果输入类型不正确则返回 None
        """
        if input_type == 'fire_boy_move':
            return FIRE_BOY_CONTROLS.get(valid_input)
        
        if input_type == 'ice_girl_move':
            return ICE_GIRL_CONTROLS.get(valid_input)
        
        return None


class GameRenderer:
    """
    游戏渲染器类
    负责绘制游戏界面、地图和状态信息
    """
    
    def __init__(self, level_map):
        """
        初始化游戏渲染器
        
        参数:
            level_map: 游戏地图二维数组
        """
        self.level_map = level_map
    
    def clear_screen(self):
        """清除控制台屏幕"""
        # Windows系统使用 cls，其他系统使用 clear
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def draw_title_bar(self):
        """绘制游戏标题栏"""
        print("=" * TITLE_BAR_WIDTH)
        print("          森林冰火人 - 双人闯关游戏")
        print("=" * TITLE_BAR_WIDTH)
        print()
    
    def draw_control_instructions(self):
        """绘制控制说明"""
        print("【控制说明】")
        print(f"火娃({FIRE_BOY_SYMBOL}): W(上) A(左) S(下) D(右)")
        print(f"冰娃({ICE_GIRL_SYMBOL}): I(上) J(左) K(下) L(右)")
        print("按 Q 键退出游戏")
        print()
    
    def draw_map_legend(self):
        """绘制地图元素说明"""
        print("【地图说明】")
        print(f"{WALL_TERRAIN} 墙壁 | {FIRE_POOL_TERRAIN} 火焰池(冰娃危险) | {ICE_POOL_TERRAIN} 冰池(火娃危险) | {EXIT_TERRAIN} 终点")
        print()
    
    def draw_game_map(self, fire_boy, ice_girl, game_state):
        """
        绘制游戏地图
        
        参数:
            fire_boy: 火娃对象
            ice_girl: 冰娃对象
            game_state: 游戏状态对象
        """
        # 获取角色位置
        fire_boy_pos = fire_boy.get_position()
        ice_girl_pos = ice_girl.get_position()
        
        # 绘制顶部边框
        map_width = len(self.level_map[0])
        print(MAP_BORDER_TOP_LEFT + MAP_BORDER_HORIZONTAL * (map_width * 2 - 1) + MAP_BORDER_TOP_RIGHT)
        
        # 绘制每一行
        for row_idx, row in enumerate(self.level_map):
            # 左侧边框
            line = MAP_BORDER_VERTICAL
            
            for col_idx, terrain in enumerate(row):
                # 检查是否是火娃位置
                if row_idx == fire_boy_pos[0] and col_idx == fire_boy_pos[1]:
                    if fire_boy.has_reached_exit:
                        line += f" {REACHED_EXIT_MARKER}{FIRE_BOY_SYMBOL}"
                    else:
                        line += f" {FIRE_BOY_SYMBOL}"
                
                # 检查是否是冰娃位置
                elif row_idx == ice_girl_pos[0] and col_idx == ice_girl_pos[1]:
                    if ice_girl.has_reached_exit:
                        line += f" {REACHED_EXIT_MARKER}{ICE_GIRL_SYMBOL}"
                    else:
                        line += f" {ICE_GIRL_SYMBOL}"
                
                # 绘制地形
                else:
                    if terrain == WALL_TERRAIN:
                        line += f" {WALL_TERRAIN}"
                    elif terrain == FIRE_POOL_TERRAIN:
                        line += f" {FIRE_POOL_TERRAIN}"
                    elif terrain == ICE_POOL_TERRAIN:
                        line += f" {ICE_POOL_TERRAIN}"
                    elif terrain == EXIT_TERRAIN:
                        line += f" {EXIT_TERRAIN}"
                    else:  # 空地
                        line += f" {EMPTY_TERRAIN}"
            
            # 右侧边框
            line += f" {MAP_BORDER_VERTICAL}"
            print(line)
        
        # 绘制底部边框
        print(MAP_BORDER_BOTTOM_LEFT + MAP_BORDER_HORIZONTAL * (map_width * 2 - 1) + MAP_BORDER_BOTTOM_RIGHT)
    
    def draw_player_status(self, fire_boy, ice_girl):
        """
        绘制角色状态信息
        
        参数:
            fire_boy: 火娃对象
            ice_girl: 冰娃对象
        """
        print()
        print(f"火娃状态: {'已到达终点 ✓' if fire_boy.has_reached_exit else '在途中'}")
        print(f"冰娃状态: {'已到达终点 ✓' if ice_girl.has_reached_exit else '在途中'}")
        print()
    
    def draw_game_over_screen(self, message):
        """
        绘制游戏结束界面
        
        参数:
            message: 失败原因消息
        """
        self.clear_screen()
        print("=" * TITLE_BAR_WIDTH)
        print("              游戏结束！")
        print("=" * TITLE_BAR_WIDTH)
        print()
        print(f"失败原因: {message}")
        print()
        print("按 R 键重新开始，按 Q 键退出游戏")
        print()
    
    def draw_victory_screen(self, message):
        """
        绘制游戏胜利界面
        
        参数:
            message: 胜利消息
        """
        self.clear_screen()
        print("=" * TITLE_BAR_WIDTH)
        print("              恭喜通关！")
        print("=" * TITLE_BAR_WIDTH)
        print()
        print(message)
        print("你们的合作非常出色！")
        print()
        print("按 R 键重新开始，按 Q 键退出游戏")
        print()
    
    def draw_complete_game(self, fire_boy, ice_girl, game_state):
        """
        绘制完整的游戏界面
        
        参数:
            fire_boy: 火娃对象
            ice_girl: 冰娃对象
            game_state: 游戏状态对象
        """
        self.clear_screen()
        self.draw_title_bar()
        self.draw_control_instructions()
        self.draw_map_legend()
        self.draw_game_map(fire_boy, ice_girl, game_state)
        self.draw_player_status(fire_boy, ice_girl)


class GameLogic:
    """
    游戏逻辑核心类
    整合所有游戏组件，实现完整的游戏流程
    """
    
    def __init__(self):
        """初始化游戏逻辑"""
        # 1. 初始化游戏状态
        self.game_state = GameState()
        
        # 2. 创建角色对象
        self.fire_boy = Player(
            player_type=PLAYER_TYPE_FIRE_BOY,
            initial_position=FIRE_BOY_INITIAL_POSITION.copy(),
            symbol=FIRE_BOY_SYMBOL
        )
        
        self.ice_girl = Player(
            player_type=PLAYER_TYPE_ICE_GIRL,
            initial_position=ICE_GIRL_INITIAL_POSITION.copy(),
            symbol=ICE_GIRL_SYMBOL
        )
        
        # 3. 创建碰撞检测器
        self.collision_detector = CollisionDetector(LEVEL_MAP)
        
        # 4. 创建输入处理器
        self.input_handler = InputHandler()
        
        # 5. 创建游戏渲染器
        self.game_renderer = GameRenderer(LEVEL_MAP)
        
        # 6. 存储失败消息（用于游戏结束界面）
        self.fail_message = ""
    
    def reset_game(self):
        """重置游戏到初始状态"""
        # 重置游戏状态
        self.game_state.set_playing()
        
        # 重置火娃位置和状态
        self.fire_boy = Player(
            player_type=PLAYER_TYPE_FIRE_BOY,
            initial_position=FIRE_BOY_INITIAL_POSITION.copy(),
            symbol=FIRE_BOY_SYMBOL
        )
        
        # 重置冰娃位置和状态
        self.ice_girl = Player(
            player_type=PLAYER_TYPE_ICE_GIRL,
            initial_position=ICE_GIRL_INITIAL_POSITION.copy(),
            symbol=ICE_GIRL_SYMBOL
        )
        
        # 重置失败消息
        self.fail_message = ""
    
    def move_player(self, player_type, direction):
        """
        移动指定角色
        
        参数:
            player_type: 角色类型 (fire_boy 或 ice_girl)
            direction: 移动方向 (行偏移量, 列偏移量)
        
        返回:
            (是否继续游戏, 消息) 元组
        """
        # 1. 获取对应角色
        if player_type == PLAYER_TYPE_FIRE_BOY:
            player = self.fire_boy
        else:
            player = self.ice_girl
        
        # 2. 如果角色已到达终点，不允许移动
        if player.has_reached_exit:
            return True, "该角色已到达终点，等待另一个角色"
        
        # 3. 计算新位置
        current_pos = player.get_position()
        new_row = current_pos[0] + direction[0]
        new_col = current_pos[1] + direction[1]
        
        # 4. 严格墙壁碰撞检测（第一步：不能穿墙）
        can_move, collision_message = self.collision_detector.can_move_to(new_row, new_col)
        if not can_move:
            return True, collision_message
        
        # 5. 地形碰撞检测（第二步：检查危险地形）
        # 注意：这里必须在移动前检测，确保精准判定
        is_safe, terrain_message = self.collision_detector.check_terrain_collision(
            player_type, new_row, new_col
        )
        
        # 6. 如果触碰危险地形，立即触发游戏失败
        if not is_safe:
            # 更新角色位置到危险地形（用于显示）
            player.set_position(new_row, new_col)
            # 设置游戏失败状态
            self.game_state.set_game_over(terrain_message)
            self.fail_message = terrain_message
            return False, terrain_message
        
        # 7. 安全移动：更新角色位置
        player.set_position(new_row, new_col)
        
        # 8. 检查是否到达终点
        if "到达终点" in terrain_message:
            player.mark_reached_exit()
            
            # 更新游戏状态中的到达标记
            if player_type == PLAYER_TYPE_FIRE_BOY:
                self.game_state.fire_boy_reached_exit = True
            else:
                self.game_state.ice_girl_reached_exit = True
            
            # 9. 严格检查双角色是否都到达终点
            if self.game_state.fire_boy_reached_exit and self.game_state.ice_girl_reached_exit:
                # 双角色同时到达，判定通关
                self.game_state.set_game_won(MESSAGE_BOTH_PLAYERS_WON)
                return True, MESSAGE_BOTH_PLAYERS_WON
            
            # 单个角色到达，继续游戏
            return True, terrain_message
        
        # 10. 普通移动，继续游戏
        return True, terrain_message if terrain_message else ""
    
    def process_game_input(self, user_input):
        """
        处理游戏中的用户输入
        
        参数:
            user_input: 用户输入的原始字符串
        
        返回:
            (是否继续游戏, 消息) 元组
        """
        # 1. 验证输入有效性
        is_valid, processed_input, error_message = self.input_handler.validate_input(user_input)
        
        # 2. 处理无效输入
        if not is_valid:
            return True, error_message
        
        # 3. 获取输入类型
        input_type = self.input_handler.get_input_type(processed_input)
        
        # 4. 根据输入类型处理
        if input_type == 'exit':
            return False, "退出游戏"
        
        elif input_type == 'fire_boy_move':
            direction = self.input_handler.get_direction(input_type, processed_input)
            return self.move_player(PLAYER_TYPE_FIRE_BOY, direction)
        
        elif input_type == 'ice_girl_move':
            direction = self.input_handler.get_direction(input_type, processed_input)
            return self.move_player(PLAYER_TYPE_ICE_GIRL, direction)
        
        # 5. 其他情况（理论上不会到达这里）
        return True, MESSAGE_INVALID_INPUT
    
    def process_endgame_input(self, user_input):
        """
        处理游戏结束（胜利或失败）后的用户输入
        
        参数:
            user_input: 用户输入的原始字符串
        
        返回:
            操作类型: 'restart' (重新开始), 'exit' (退出), 或 None (无效输入)
        """
        # 1. 验证输入有效性
        is_valid, processed_input, error_message = self.input_handler.validate_input(user_input)
        
        # 2. 处理无效输入
        if not is_valid:
            print(f"\n{error_message}")
            print("请按 R 键重新开始，按 Q 键退出游戏")
            return None
        
        # 3. 获取输入类型
        input_type = self.input_handler.get_input_type(processed_input)
        
        # 4. 根据输入类型处理
        if input_type == 'restart':
            return 'restart'
        
        elif input_type == 'exit':
            return 'exit'
        
        # 5. 无效输入（在游戏结束界面只接受 R 和 Q）
        else:
            print(f"\n无效输入 '{processed_input}'。请按 R 键重新开始，按 Q 键退出游戏。")
            return None
    
    def render_game(self):
        """渲染当前游戏状态"""
        self.game_renderer.draw_complete_game(
            self.fire_boy,
            self.ice_girl,
            self.game_state
        )
    
    def render_game_over(self):
        """渲染游戏结束界面"""
        self.game_renderer.draw_game_over_screen(self.fail_message)
    
    def render_victory(self):
        """渲染游戏胜利界面"""
        self.game_renderer.draw_victory_screen(MESSAGE_BOTH_PLAYERS_WON)
    
    def is_playing(self):
        """检查游戏是否在进行中"""
        return self.game_state.is_playing()
    
    def is_game_over(self):
        """检查游戏是否失败"""
        return self.game_state.is_game_over()
    
    def is_game_won(self):
        """检查游戏是否胜利"""
        return self.game_state.is_game_won()
