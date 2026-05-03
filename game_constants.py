#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏常量和配置文件
定义森林冰火人游戏中使用的所有常量、地图和配置
"""

# ==================== 游戏地图元素定义 ====================
# 空地：角色可以自由移动的区域
EMPTY_TERRAIN = '.'

# 墙壁：角色无法穿过的障碍
WALL_TERRAIN = '#'

# 火焰池：冰娃触碰会游戏失败，火娃可以安全通过
FIRE_POOL_TERRAIN = 'F'

# 冰池：火娃触碰会游戏失败，冰娃可以安全通过
ICE_POOL_TERRAIN = 'I'

# 终点之门：两个角色都到达后游戏胜利
EXIT_TERRAIN = 'E'


# ==================== 角色符号定义 ====================
# 火娃：可以穿过火焰池，不能穿过冰池
FIRE_BOY_SYMBOL = '火'

# 冰娃：可以穿过冰池，不能穿过火焰池
ICE_GIRL_SYMBOL = '冰'


# ==================== 控制键定义 ====================
# 火娃控制键 (WASD)
# 键值对格式：'按键': (行偏移量, 列偏移量)
FIRE_BOY_CONTROLS = {
    'w': (-1, 0),  # 上：行号减1
    's': (1, 0),   # 下：行号加1
    'a': (0, -1),  # 左：列号减1
    'd': (0, 1),   # 右：列号加1
    'W': (-1, 0),  # 大写W：上
    'S': (1, 0),   # 大写S：下
    'A': (0, -1),  # 大写A：左
    'D': (0, 1)    # 大写D：右
}

# 冰娃控制键 (IJKL)
ICE_GIRL_CONTROLS = {
    'i': (-1, 0),  # 上：行号减1
    'k': (1, 0),   # 下：行号加1
    'j': (0, -1),  # 左：列号减1
    'l': (0, 1),   # 右：列号加1
    'I': (-1, 0),  # 大写I：上
    'K': (1, 0),   # 大写K：下
    'J': (0, -1),  # 大写J：左
    'L': (0, 1)    # 大写L：右
}

# 退出游戏键
EXIT_KEYS = {'q', 'Q'}

# 重新开始键
RESTART_KEYS = {'r', 'R'}


# ==================== 游戏状态定义 ====================
# 游戏进行中
GAME_STATE_PLAYING = 'playing'

# 游戏失败
GAME_STATE_OVER = 'game_over'

# 游戏胜利
GAME_STATE_WON = 'game_won'


# ==================== 角色类型定义 ====================
# 火娃类型标识
PLAYER_TYPE_FIRE_BOY = 'fire_boy'

# 冰娃类型标识
PLAYER_TYPE_ICE_GIRL = 'ice_girl'


# ==================== 游戏消息定义 ====================
# 无效输入提示
MESSAGE_INVALID_INPUT = "无效输入，请使用指定按键控制角色"

# 墙壁碰撞提示
MESSAGE_WALL_COLLISION = "无法移动：前方是墙壁或边界"

# 火娃触碰冰池失败消息
MESSAGE_FIRE_BOY_HIT_ICE_POOL = "火娃触碰了冰池，游戏失败！"

# 冰娃触碰火焰池失败消息
MESSAGE_ICE_GIRL_HIT_FIRE_POOL = "冰娃触碰了火焰池，游戏失败！"

# 火娃到达终点消息
MESSAGE_FIRE_BOY_REACHED_EXIT = "火娃已到达终点，等待冰娃..."

# 冰娃到达终点消息
MESSAGE_ICE_GIRL_REACHED_EXIT = "冰娃已到达终点，等待火娃..."

# 双角色同时到达终点胜利消息
MESSAGE_BOTH_PLAYERS_WON = "恭喜！火娃和冰娃都成功到达终点，游戏通关！"

# 空输入提示
MESSAGE_EMPTY_INPUT = "请输入有效指令，不要输入空白字符"

# 乱码输入提示
MESSAGE_GARBAGE_INPUT = "无法识别的输入，请使用键盘上的字母键"


# ==================== 游戏地图设计 ====================
# 15x15 固定迷宫关卡地图
# 设计原则：
# 1. 火娃和冰娃初始位置分开
# 2. 火焰池和冰池分布在地图各处
# 3. 终点位于地图中央，需要两个角色合作到达
# 4. 墙壁设计成迷宫状，增加游戏难度和趣味性
LEVEL_MAP = [
    # 第0行：顶部边界墙
    [WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN],
    
    # 第1行：角色初始位置所在行
    [WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第2行：包含第一个火焰池和冰池
    [WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, 
     EMPTY_TERRAIN, FIRE_POOL_TERRAIN, EMPTY_TERRAIN, ICE_POOL_TERRAIN, EMPTY_TERRAIN, 
     WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第3行
    [WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第4行
    [WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第5行：中央通道
    [WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第6行
    [WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN],
    
    # 第7行
    [WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第8行：包含第二个冰池和火焰池
    [WALL_TERRAIN, EMPTY_TERRAIN, ICE_POOL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     WALL_TERRAIN, EMPTY_TERRAIN, FIRE_POOL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第9行
    [WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第10行
    [WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN],
    
    # 第11行
    [WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第12行
    [WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     EMPTY_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第13行：终点所在行
    [WALL_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EXIT_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, 
     EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, EMPTY_TERRAIN, WALL_TERRAIN],
    
    # 第14行：底部边界墙
    [WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, 
     WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN, WALL_TERRAIN]
]


# ==================== 角色初始位置 ====================
# 火娃初始位置 (行, 列)
# 位于地图左上角区域
FIRE_BOY_INITIAL_POSITION = [1, 1]

# 冰娃初始位置 (行, 列)
# 位于地图右上角区域
ICE_GIRL_INITIAL_POSITION = [1, 13]


# ==================== 界面显示配置 ====================
# 标题栏宽度
TITLE_BAR_WIDTH = 45

# 地图边框字符
MAP_BORDER_TOP_LEFT = '+'
MAP_BORDER_TOP_RIGHT = '+'
MAP_BORDER_BOTTOM_LEFT = '+'
MAP_BORDER_BOTTOM_RIGHT = '+'
MAP_BORDER_HORIZONTAL = '-'
MAP_BORDER_VERTICAL = '|'

# 已到达终点标记
REACHED_EXIT_MARKER = '✓'


# ==================== 边界验证配置 ====================
# 地图尺寸（根据 LEVEL_MAP 动态计算）
# 注意：LEVEL_MAP 是 15x15 的固定地图
MAP_ROWS = 15
MAP_COLS = 15

# 地图边界索引
MIN_ROW_INDEX = 0
MAX_ROW_INDEX = MAP_ROWS - 1
MIN_COL_INDEX = 0
MAX_COL_INDEX = MAP_COLS - 1

# 四角位置（强制锁定，角色无法进入）
# 这些位置都是墙壁，需要额外验证
CORNER_POSITIONS = [
    (MIN_ROW_INDEX, MIN_COL_INDEX),      # 左上角 (0, 0)
    (MIN_ROW_INDEX, MAX_COL_INDEX),      # 右上角 (0, 14)
    (MAX_ROW_INDEX, MIN_COL_INDEX),      # 左下角 (14, 0)
    (MAX_ROW_INDEX, MAX_COL_INDEX)       # 右下角 (14, 14)
]

# 边界墙位置
# 第0行、第14行、第0列、第14列都是边界墙
BOUNDARY_WALL_ROWS = [MIN_ROW_INDEX, MAX_ROW_INDEX]
BOUNDARY_WALL_COLS = [MIN_COL_INDEX, MAX_COL_INDEX]

# 边界碰撞消息（更详细）
MESSAGE_BOUNDARY_COLLISION_TOP = "无法移动：已到达地图顶部边界"
MESSAGE_BOUNDARY_COLLISION_BOTTOM = "无法移动：已到达地图底部边界"
MESSAGE_BOUNDARY_COLLISION_LEFT = "无法移动：已到达地图左侧边界"
MESSAGE_BOUNDARY_COLLISION_RIGHT = "无法移动：已到达地图右侧边界"
MESSAGE_WALL_BLOCKED = "无法移动：前方被墙壁阻挡"

# ==================== 输入验证配置 ====================
# 有效按键集合（用于快速验证）
VALID_KEYS = set()
# 添加火娃控制键
VALID_KEYS.update(FIRE_BOY_CONTROLS.keys())
# 添加冰娃控制键
VALID_KEYS.update(ICE_GIRL_CONTROLS.keys())
# 添加退出键
VALID_KEYS.update(EXIT_KEYS)
# 添加重新开始键
VALID_KEYS.update(RESTART_KEYS)
