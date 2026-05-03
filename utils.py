import os
import sys
import traceback

from config import MessageConfig, DisplayConfig
from constants import InputCommands, Direction

class ScreenUtils:
    @staticmethod
    def clear():
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def hide_cursor():
        if os.name == 'nt':
            os.system('echo off')
        else:
            sys.stdout.write('\033[?25l')
            sys.stdout.flush()

    @staticmethod
    def show_cursor():
        if os.name != 'nt':
            sys.stdout.write('\033[?25h')
            sys.stdout.flush()

class InputHandler:
    @staticmethod
    def get_safe_input(prompt):
        try:
            return input(prompt)
        except KeyboardInterrupt:
            return 'Q'
        except EOFError:
            return 'Q'
        except Exception as e:
            print(f"\n输入错误: {e}")
            return 'INVALID'

    @staticmethod
    def parse_movement(command):
        dx = 0
        dy = 0
        
        if command == 'MOVE_UP':
            dy = Direction.UP
        elif command == 'MOVE_DOWN':
            dy = Direction.DOWN
        elif command == 'MOVE_LEFT':
            dx = Direction.LEFT
        elif command == 'MOVE_RIGHT':
            dx = Direction.RIGHT
        
        return dx, dy

    @staticmethod
    def is_valid_movement(command):
        valid_commands = ['MOVE_UP', 'MOVE_DOWN', 'MOVE_LEFT', 'MOVE_RIGHT']
        return command in valid_commands

    @staticmethod
    def is_quit(command):
        return command == 'QUIT'

    @staticmethod
    def is_restart(command):
        return command == 'RESTART'

    @staticmethod
    def is_invalid(command):
        return command == 'INVALID'

class ErrorHandler:
    @staticmethod
    def handle_exception(e, context=""):
        print(f"\n{MessageConfig.ERROR_CRASH}")
        if context:
            print(f"错误位置: {context}")
        print(f"错误详情: {str(e)}")
        
        debug = False
        if debug:
            print("\n--- 调试信息 ---")
            traceback.print_exc()
        
        ScreenUtils.show_cursor()
        sys.exit(1)

    @staticmethod
    def safe_execute(func, *args, context="", **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            ErrorHandler.handle_exception(e, context)
            return None

class TextFormatter:
    @staticmethod
    def center_text(text, width):
        padding = (width - len(text)) // 2
        return ' ' * padding + text + ' ' * (width - len(text) - padding)

    @staticmethod
    def left_align(text, width):
        return text + ' ' * (width - len(text))

    @staticmethod
    def right_align(text, width):
        return ' ' * (width - len(text)) + text

    @staticmethod
    def format_info_bar(x, y, car_count, level):
        return DisplayConfig.INFO_BAR_FORMAT.format(
            x=x, y=y, cars=car_count, level=level
        )

class DelayUtils:
    @staticmethod
    def sleep(seconds):
        import time
        time.sleep(seconds)

    @staticmethod
    def show_message_and_wait(message, seconds=1.5):
        print(message)
        DelayUtils.sleep(seconds)
