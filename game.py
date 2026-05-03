from config import DisplayConfig, MessageConfig
from constants import GameState, InputCommands
from entities import Player, MovementBounds
from vehicle_manager import VehicleManager
from renderer import RoadRenderer, ScreenRenderer
from collision import CollisionChecker, WinChecker
from utils import InputHandler, ErrorHandler, DelayUtils

class GameLoop:
    def __init__(self):
        self.level = 1
        self.state = GameState.RUNNING
        self.player = None
        self.vehicle_manager = None
        self.road_renderer = None

    def initialize(self):
        self.player = Player()
        self.vehicle_manager = VehicleManager(self.level)
        self.road_renderer = RoadRenderer()
        self.state = GameState.RUNNING

    def reset(self):
        self.player.reset()
        self.vehicle_manager.reset()
        self.state = GameState.RUNNING

    def next_level(self):
        self.level += 1
        self.vehicle_manager.update_level(self.level)
        self.reset()

    def update_vehicles(self):
        self.vehicle_manager.spawn_new_vehicle()
        self.vehicle_manager.move_all_vehicles()

    def render(self):
        road = self.road_renderer.render_full_state(
            self.player, 
            self.vehicle_manager.get_all_vehicles(),
            self.level
        )
        ScreenRenderer.render_game_screen(
            road, 
            self.player, 
            self.vehicle_manager.get_all_vehicles(),
            self.level
        )

    def check_collisions(self):
        if CollisionChecker.check_vehicle_collision(self.player, self.vehicle_manager):
            self.state = GameState.LOST
            return True
        return False

    def check_win(self):
        if WinChecker.check_win(self.player):
            self.state = GameState.WON
            return True
        return False

    def process_input(self):
        user_input = InputHandler.get_safe_input(DisplayConfig.INPUT_PROMPT)
        command = InputCommands.get_command_type(user_input)
        
        if InputHandler.is_quit(command):
            self.state = GameState.EXIT
            return
        
        if InputHandler.is_invalid(command):
            DelayUtils.show_message_and_wait(MessageConfig.INVALID_INPUT, 1.5)
            return
        
        if InputHandler.is_valid_movement(command):
            dx, dy = InputHandler.parse_movement(command)
            bounds = MovementBounds.get_default_bounds()
            self.player.move(dx, dy, bounds)

    def run_single_round(self):
        while self.state == GameState.RUNNING:
            self.update_vehicles()
            self.render()
            
            if self.check_collisions():
                break
            
            if self.check_win():
                break
            
            self.process_input()
            
            if self.state == GameState.EXIT:
                break
            
            if self.check_collisions():
                break
            
            if self.check_win():
                break

    def handle_game_over(self):
        ScreenRenderer.render_game_over(self.level)
        
        while True:
            choice = InputHandler.get_safe_input(DisplayConfig.PLAY_AGAIN_PROMPT)
            command = InputCommands.get_command_type(choice)
            
            if InputHandler.is_quit(command):
                print(MessageConfig.GOODBYE)
                return False
            elif InputHandler.is_restart(command):
                self.reset()
                return True
            else:
                DelayUtils.show_message_and_wait(MessageConfig.INVALID_INPUT, 1)

    def handle_win(self):
        ScreenRenderer.render_win(self.level)
        
        while True:
            choice = InputHandler.get_safe_input(DisplayConfig.PLAY_AGAIN_PROMPT)
            command = InputCommands.get_command_type(choice)
            
            if InputHandler.is_quit(command):
                print(MessageConfig.GOODBYE)
                return False
            elif InputHandler.is_restart(command):
                self.next_level()
                return True
            else:
                DelayUtils.show_message_and_wait(MessageConfig.INVALID_INPUT, 1)

    def run(self):
        self.initialize()
        
        while True:
            self.run_single_round()
            
            if self.state == GameState.EXIT:
                print(MessageConfig.GOODBYE)
                break
            
            if self.state == GameState.LOST:
                continue_game = self.handle_game_over()
                if not continue_game:
                    break
            
            elif self.state == GameState.WON:
                continue_game = self.handle_win()
                if not continue_game:
                    break

class CrossRoadGame:
    def __init__(self):
        self.game_loop = GameLoop()

    def start(self):
        ErrorHandler.safe_execute(
            self.game_loop.run,
            context="游戏主循环"
        )
