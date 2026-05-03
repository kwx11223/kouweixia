class GameChars:
    PLAYER = '●'
    CAR_LEFT = '◄'
    CAR_RIGHT = '►'
    ROAD_SURFACE = '─'
    LANE_DIVIDER = '│'
    ZEBRA_STRIPE = '▓'
    ZEBRA_GAP = '░'
    SIDEWALK = '▒'
    GOAL = '★'
    START = '◎'
    BORDER_H = '═'
    BORDER_V = '║'
    CORNER_TL = '╔'
    CORNER_TR = '╗'
    CORNER_BL = '╚'
    CORNER_BR = '╝'
    T_DOWN = '╦'
    T_UP = '╩'
    EMPTY = ' '

class GameState:
    RUNNING = 'running'
    WON = 'won'
    LOST = 'lost'
    EXIT = 'exit'

class Direction:
    LEFT = -1
    RIGHT = 1
    UP = -1
    DOWN = 1
    NONE = 0

class InputCommands:
    MOVE_UP = ['W', 'w', '上']
    MOVE_DOWN = ['S', 's', '下']
    MOVE_LEFT = ['A', 'a', '左']
    MOVE_RIGHT = ['D', 'd', '右']
    QUIT = ['Q', 'q', '退出']
    RESTART = ['R', 'r', '重新开始']
    
    @classmethod
    def get_command_type(cls, input_str):
        s = input_str.strip()
        if s in cls.MOVE_UP:
            return 'MOVE_UP'
        elif s in cls.MOVE_DOWN:
            return 'MOVE_DOWN'
        elif s in cls.MOVE_LEFT:
            return 'MOVE_LEFT'
        elif s in cls.MOVE_RIGHT:
            return 'MOVE_RIGHT'
        elif s in cls.QUIT:
            return 'QUIT'
        elif s in cls.RESTART:
            return 'RESTART'
        else:
            return 'INVALID'
