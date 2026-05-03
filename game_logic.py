#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏逻辑文件
包含森林冰火人游戏的核心逻辑：碰撞检测、移动逻辑、状态管理等
"""

import os
import sys
from game_constants import (
    PLAYER_TYPE_FIRE_BOY, PLAYER_TYPE_ICE_GIRL,
    FIRE_BOY_SYMBOL, ICE_GIRL_SYMBOL,
    FIRE_POOL_TERRAIN, ICE_POOL_TERRAIN, EXIT_TERRAIN, WALL_TERRAIN,
    LEVEL_MAP,
    FIRE_BOY_INITIAL_POSITION, ICE_GIRL_INITIAL_POSITION,
    MESSAGE_WALL_COLLISION, MESSAGE_FIRE_BOY_HIT_ICE_POOL,
    MESSAGE_ICE_GIRL_HIT_FIRE_POOL, MESSAGE_FIRE_BOY_REACHED_EXIT,
    MESSAGE_ICE_GIRL_REACHED_EXIT, MESSAGE_BOTH_PLAYERS_WON,
    MESSAGE_INVALID_INPUT,
    GAME_STATE_PLAYING, GAME_STATE_OVER, GAME_STATE_WON,
    FIRE_BOY_CONTROLS, ICE_GIRL_CONTROLS, EXIT_KEYS, RESTART_KEYS,
    VALID_KEYS,
    TITLE_BAR_WIDTH, REACHED_EXIT_MARKER,
    MAP_ROWS, MAP_COLS, MIN_ROW_INDEX, MAX_ROW_INDEX,
    MIN_COL_INDEX, MAX_COL_INDEX, CORNER_POSITIONS,
    MESSAGE_BOUNDARY_COLLISION_TOP, MESSAGE_BOUNDARY_COLLISION_BOTTOM,
    MESSAGE_BOUNDARY_COLLISION_LEFT, MESSAGE_BOUNDARY_COLLISION_RIGHT,
    MESSAGE_WALL_BLOCKED
)


class Player:
    """
    玩家角色类
    封装角色的位置、状态和相关方法
    严格限制位置在地图范围内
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
        self.symbol = symbol
        self.has_reached_exit = False
        self.is_active = True
        
        # 验证初始位置是否有效
        if not self._is_valid_position(initial_position[0], initial_position[1]):
            raise ValueError(f"无效的初始位置: ({initial_position[0]}, {initial_position[1]})")
        
        # 设置初始位置
        self.current_row = initial_position[0]
        self.current_col = initial_position[1]
    
    def _is_valid_position(self, row, col):
        """
        内部方法：验证位置是否在地图范围内
        
        参数:
            row: 行号
            col: 列号
        
        返回:
            True 如果位置有效，False 否则
        """
        # 1. 检查是否在地图边界内
        if row < MIN_ROW_INDEX or row > MAX_ROW_INDEX:
            return False
        if col < MIN_COL_INDEX or col > MAX_COL_INDEX:
            return False
        
        # 2. 检查是否是四角位置（强制锁定，角色无法进入）
        if (row, col) in CORNER_POSITIONS:
            return False
        
        # 3. 检查是否是墙壁（边界墙也是墙壁）
        if LEVEL_MAP[row][col] == WALL_TERRAIN:
            return False
        
        return True
    
    def get_position(self):
        """
        获取当前位置
        
        返回:
            [行, 列] 格式的位置列表
        """
        return [self.current_row, self.current_col]
    
    def set_position(self, new_row, new_col):
        """
        设置新位置（带边界验证）
        
        参数:
            new_row: 新的行号
            new_col: 新的列号
        
        返回:
            (是否成功, 错误消息) 元组
        """
        # 1. 严格验证新位置
        if not self._is_valid_position(new_row, new_col):
            return False, f"无法设置位置 ({new_row}, {new_col})：位置无效或超出地图边界"
        
        # 2. 验证通过，设置新位置
        self.current_row = new_row
        self.current_col = new_col
        
        return True, ""
    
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
    严格遵循迷宫边界规则，任何操作都不允许角色超出地图范围
    """
    
    def __init__(self, level_map):
        """
        初始化碰撞检测器
        
        参数:
            level_map: 游戏地图二维数组
        """
        self.level_map = level_map
        # 使用常量定义的地图尺寸，确保一致性
        self.map_rows = MAP_ROWS
        self.map_cols = MAP_COLS
    
    def is_within_bounds(self, row, col):
        """
        检查坐标是否在地图边界内（严格验证）
        
        参数:
            row: 行号
            col: 列号
        
        返回:
            True 如果在边界内，False 否则
        """
        # 严格检查边界：行号必须在 MIN_ROW_INDEX 到 MAX_ROW_INDEX 之间
        # 列号必须在 MIN_COL_INDEX 到 MAX_COL_INDEX 之间
        # 使用显式范围检查，防止任何可能的溢出
        if row < MIN_ROW_INDEX:
            return False
        if row > MAX_ROW_INDEX:
            return False
        if col < MIN_COL_INDEX:
            return False
        if col > MAX_COL_INDEX:
            return False
        
        return True
    
    def is_corner_position(self, row, col):
        """
        检查指定位置是否是四角位置（强制锁定）
        
        参数:
            row: 行号
            col: 列号
        
        返回:
            True 如果是四角位置，False 否则
        """
        return (row, col) in CORNER_POSITIONS
    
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
    
    def _get_boundary_collision_message(self, row, col, direction_row, direction_col):
        """
        内部方法：根据移动方向获取边界碰撞消息
        
        参数:
            row: 当前行号
            col: 当前列号
            direction_row: 行方向偏移量 (-1, 0, 1)
            direction_col: 列方向偏移量 (-1, 0, 1)
        
        返回:
            详细的边界碰撞消息
        """
        # 检查是否尝试移动到地图外
        target_row = row + direction_row
        target_col = col + direction_col
        
        # 检查行边界
        if target_row < MIN_ROW_INDEX:
            return MESSAGE_BOUNDARY_COLLISION_TOP
        if target_row > MAX_ROW_INDEX:
            return MESSAGE_BOUNDARY_COLLISION_BOTTOM
        
        # 检查列边界
        if target_col < MIN_COL_INDEX:
            return MESSAGE_BOUNDARY_COLLISION_LEFT
        if target_col > MAX_COL_INDEX:
            return MESSAGE_BOUNDARY_COLLISION_RIGHT
        
        # 默认墙壁碰撞消息
        return MESSAGE_WALL_BLOCKED
    
    def can_move_to(self, row, col, direction_row=0, direction_col=0):
        """
        检查是否可以移动到指定位置（严格墙壁碰撞检测）
        
        参数:
            row: 目标行号
            col: 目标列号
            direction_row: 行方向偏移量（用于生成详细消息）
            direction_col: 列方向偏移量（用于生成详细消息）
        
        返回:
            (是否可以移动, 原因消息) 元组
        """
        # 1. 严格边界检查（第一重验证）
        if not self.is_within_bounds(row, col):
            # 获取详细的边界碰撞消息
            collision_message = self._get_boundary_collision_message(
                row - direction_row,  # 当前行 = 目标行 - 方向偏移
                col - direction_col,  # 当前列 = 目标列 - 方向偏移
                direction_row,
                direction_col
            )
            return False, collision_message
        
        # 2. 四角位置强制锁定检查（第二重验证）
        # 杜绝角落穿墙漏洞
        if self.is_corner_position(row, col):
            return False, MESSAGE_WALL_BLOCKED + "（四角位置禁止进入）"
        
        # 3. 严格墙壁碰撞检查（第三重验证）
        if self.is_wall(row, col):
            return False, MESSAGE_WALL_BLOCKED
        
        # 4. 所有验证通过，可以移动
        return True, ""
    
    def check_terrain_collision(self, player_type, row, col):
        """
        检查角色与地形的碰撞（火池、冰池、终点）
        精准判定，无遗漏
        
        参数:
            player_type: 角色类型 (fire_boy 或 ice_girl)
            row: 当前行号
            col: 当前列号
        
        返回:
            (是否安全, 消息) 元组
            如果不安全，消息包含失败原因
            如果安全，消息可能包含到达终点的提示
        """
        # 1. 首先确保位置有效（双重验证）
        if not self.is_within_bounds(row, col):
            return False, "位置超出地图边界（内部错误）"
        
        # 2. 再次检查是否是墙壁（安全冗余）
        if self.is_wall(row, col):
            return False, "位置是墙壁（内部错误）"
        
        # 3. 获取地形类型
        terrain = self.level_map[row][col]
        
        # 4. 火娃特殊地形检测（精准判定）
        if player_type == PLAYER_TYPE_FIRE_BOY:
            # 火娃不能触碰冰池 - 立即触发游戏失败
            if terrain == ICE_POOL_TERRAIN:
                return False, MESSAGE_FIRE_BOY_HIT_ICE_POOL
            
            # 火娃可以安全通过火焰池 - 不做任何处理
        
        # 5. 冰娃特殊地形检测（精准判定）
        elif player_type == PLAYER_TYPE_ICE_GIRL:
            # 冰娃不能触碰火焰池 - 立即触发游戏失败
            if terrain == FIRE_POOL_TERRAIN:
                return False, MESSAGE_ICE_GIRL_HIT_FIRE_POOL
            
            # 冰娃可以安全通过冰池 - 不做任何处理
        
        # 6. 检查是否到达终点
        if terrain == EXIT_TERRAIN:
            if player_type == PLAYER_TYPE_FIRE_BOY:
                return True, MESSAGE_FIRE_BOY_REACHED_EXIT
            else:
                return True, MESSAGE_ICE_GIRL_REACHED_EXIT
        
        # 7. 其他地形（空地）都是安全的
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
    添加输入锁定机制，防止快速连续按键导致的问题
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
        
        # 7. 输入锁定机制（防止快速连续按键）
        self._input_locked = False
        self._lock_reason = ""
        
        # 8. 验证初始位置（安全检查）
        self._validate_initial_positions()
    
    def _validate_initial_positions(self):
        """
        内部方法：验证角色初始位置是否有效
        防止游戏初始化时位置就越界
        """
        # 验证火娃初始位置
        fire_boy_pos = self.fire_boy.get_position()
        if not self.collision_detector.is_within_bounds(fire_boy_pos[0], fire_boy_pos[1]):
            raise ValueError(f"火娃初始位置 ({fire_boy_pos[0]}, {fire_boy_pos[1]}) 超出地图边界")
        
        # 验证冰娃初始位置
        ice_girl_pos = self.ice_girl.get_position()
        if not self.collision_detector.is_within_bounds(ice_girl_pos[0], ice_girl_pos[1]):
            raise ValueError(f"冰娃初始位置 ({ice_girl_pos[0]}, {ice_girl_pos[1]}) 超出地图边界")
    
    def _lock_input(self, reason=""):
        """
        内部方法：锁定输入
        防止在处理一个输入时接受另一个输入
        
        参数:
            reason: 锁定原因（用于调试）
        """
        self._input_locked = True
        self._lock_reason = reason
    
    def _unlock_input(self):
        """
        内部方法：解锁输入
        """
        self._input_locked = False
        self._lock_reason = ""
    
    def _is_input_locked(self):
        """
        内部方法：检查输入是否被锁定
        
        返回:
            True 如果输入被锁定，False 否则
        """
        return self._input_locked
    
    def reset_game(self):
        """重置游戏到初始状态"""
        # 1. 重置游戏状态
        self.game_state.set_playing()
        
        # 2. 重置火娃位置和状态
        self.fire_boy = Player(
            player_type=PLAYER_TYPE_FIRE_BOY,
            initial_position=FIRE_BOY_INITIAL_POSITION.copy(),
            symbol=FIRE_BOY_SYMBOL
        )
        
        # 3. 重置冰娃位置和状态
        self.ice_girl = Player(
            player_type=PLAYER_TYPE_ICE_GIRL,
            initial_position=ICE_GIRL_INITIAL_POSITION.copy(),
            symbol=ICE_GIRL_SYMBOL
        )
        
        # 4. 重置失败消息
        self.fail_message = ""
        
        # 5. 解锁输入
        self._unlock_input()
        
        # 6. 验证初始位置（安全检查）
        self._validate_initial_positions()
    
    def move_player(self, player_type, direction):
        """
        移动指定角色（严格验证版本）
        
        移动流程：
        1. 检查输入锁定状态
        2. 验证当前位置（防止位置溢出）
        3. 计算目标位置
        4. 第一重验证：边界检查 + 墙壁检查 + 四角锁定
        5. 第二重验证：地形碰撞检查（火池、冰池）
        6. 移动后再次验证位置（双重保险）
        7. 检查终点到达
        
        参数:
            player_type: 角色类型 (fire_boy 或 ice_girl)
            direction: 移动方向 (行偏移量, 列偏移量)
        
        返回:
            (是否继续游戏, 消息) 元组
        """
        # 0. 检查输入锁定状态（防止快速连续按键）
        if self._is_input_locked():
            return True, "系统正忙，请稍候再试"
        
        # 锁定输入，开始处理
        self._lock_input("移动处理中")
        
        try:
            # 1. 获取对应角色
            if player_type == PLAYER_TYPE_FIRE_BOY:
                player = self.fire_boy
            else:
                player = self.ice_girl
            
            # 2. 如果角色已到达终点，不允许移动
            if player.has_reached_exit:
                self._unlock_input()
                return True, "该角色已到达终点，等待另一个角色"
            
            # 3. 验证当前位置（防止位置溢出的安全检查）
            current_pos = player.get_position()
            if not self.collision_detector.is_within_bounds(current_pos[0], current_pos[1]):
                # 当前位置越界，这是严重错误
                self._unlock_input()
                return False, f"角色位置异常：({current_pos[0]}, {current_pos[1]}) 超出地图边界"
            
            # 4. 计算目标位置
            direction_row = direction[0]
            direction_col = direction[1]
            target_row = current_pos[0] + direction_row
            target_col = current_pos[1] + direction_col
            
            # 5. 第一重验证：严格边界检查 + 墙壁检查 + 四角锁定
            # 调用增强版的 can_move_to，传入方向参数以生成详细消息
            can_move, collision_message = self.collision_detector.can_move_to(
                target_row, target_col,
                direction_row, direction_col
            )
            
            if not can_move:
                self._unlock_input()
                return True, collision_message
            
            # 6. 第二重验证：地形碰撞检查（火池、冰池、终点）
            # 注意：这里必须在移动前检测，确保精准判定
            is_safe, terrain_message = self.collision_detector.check_terrain_collision(
                player_type, target_row, target_col
            )
            
            # 7. 如果触碰危险地形，立即触发游戏失败
            if not is_safe:
                # 7.1 再次验证危险位置（双重保险）
                if self.collision_detector.is_within_bounds(target_row, target_col):
                    # 更新角色位置到危险地形（用于显示）
                    # 注意：这里使用 Player 类的 set_position，它也有边界验证
                    set_success, set_message = player.set_position(target_row, target_col)
                    if not set_success:
                        self._unlock_input()
                        return False, f"位置设置失败：{set_message}"
                
                # 7.2 设置游戏失败状态
                self.game_state.set_game_over(terrain_message)
                self.fail_message = terrain_message
                self._unlock_input()
                return False, terrain_message
            
            # 8. 安全移动：更新角色位置
            # 使用 Player 类的 set_position 方法，它有内部边界验证
            set_success, set_message = player.set_position(target_row, target_col)
            
            if not set_success:
                # 位置设置失败（理论上不会发生，因为前面已经验证过）
                self._unlock_input()
                return True, f"移动失败：{set_message}"
            
            # 9. 移动后再次验证位置（双重保险，防止任何可能的溢出）
            new_pos = player.get_position()
            if not self.collision_detector.is_within_bounds(new_pos[0], new_pos[1]):
                # 移动后位置越界，这是严重错误
                self._unlock_input()
                return False, f"移动后位置异常：({new_pos[0]}, {new_pos[1]}) 超出地图边界"
            
            # 10. 检查是否到达终点
            if "到达终点" in terrain_message:
                player.mark_reached_exit()
                
                # 更新游戏状态中的到达标记
                if player_type == PLAYER_TYPE_FIRE_BOY:
                    self.game_state.fire_boy_reached_exit = True
                else:
                    self.game_state.ice_girl_reached_exit = True
                
                # 11. 严格检查双角色是否都到达终点
                # 禁止单个角色到达就通关
                if self.game_state.fire_boy_reached_exit and self.game_state.ice_girl_reached_exit:
                    # 双角色同时到达，判定通关
                    self.game_state.set_game_won(MESSAGE_BOTH_PLAYERS_WON)
                    self._unlock_input()
                    return True, MESSAGE_BOTH_PLAYERS_WON
                
                # 单个角色到达，继续游戏
                self._unlock_input()
                return True, terrain_message
            
            # 12. 普通移动，继续游戏
            self._unlock_input()
            return True, terrain_message if terrain_message else ""
        
        except Exception as e:
            # 发生任何异常，解锁输入并返回错误
            self._unlock_input()
            return False, f"移动处理异常：{str(e)}"
    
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
