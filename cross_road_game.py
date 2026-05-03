import os
import random
import time

class RoadConfig:
    ROAD_WIDTH = 41
    ROAD_HEIGHT = 12
    LANE_COUNT = 5
    LANE_WIDTH = 7
    CAR_SPAWN_CHANCE = 0.4
    MAX_CARS_PER_LANE = 2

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

class Vehicle:
    def __init__(self, lane, x, direction):
        self.lane = lane
        self.x = x
        self.direction = direction
        self.speed = 1

    def move(self):
        self.x += self.direction

    def get_display_char(self):
        return GameChars.CAR_RIGHT if self.direction > 0 else GameChars.CAR_LEFT

class Player:
    def __init__(self, start_x, start_y):
        self.x = start_x
        self.y = start_y
        self.start_x = start_x
        self.start_y = start_y

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y

    def move(self, dx, dy, min_x, max_x, min_y, max_y):
        new_x = self.x + dx
        new_y = self.y + dy
        
        if min_x <= new_x <= max_x:
            self.x = new_x
        if min_y <= new_y <= max_y:
            self.y = new_y

class RoadRenderer:
    @staticmethod
    def get_lane_start_x(lane_idx):
        return 1 + lane_idx * (RoadConfig.LANE_WIDTH + 1)

    @staticmethod
    def get_lane_end_x(lane_idx):
        return RoadRenderer.get_lane_start_x(lane_idx) + RoadConfig.LANE_WIDTH - 1

    @staticmethod
    def is_lane_divider(x):
        for i in range(RoadConfig.LANE_COUNT):
            if x == RoadRenderer.get_lane_start_x(i) - 1:
                return True
        return False

    @staticmethod
    def get_zebra_positions():
        zebra_start = max(1, (RoadConfig.ROAD_WIDTH // 2) - 4)
        zebra_end = min(RoadConfig.ROAD_WIDTH - 2, (RoadConfig.ROAD_WIDTH // 2) + 4)
        return list(range(zebra_start, zebra_end + 1))

    @staticmethod
    def render_empty_road(player):
        road = []
        zebra_positions = RoadRenderer.get_zebra_positions()
        
        for y in range(RoadConfig.ROAD_HEIGHT):
            row = []
            for x in range(RoadConfig.ROAD_WIDTH):
                if y == 0 or y == RoadConfig.ROAD_HEIGHT - 1:
                    row.append(GameChars.SIDEWALK)
                elif x == 0 or x == RoadConfig.ROAD_WIDTH - 1:
                    row.append(GameChars.SIDEWALK)
                elif RoadRenderer.is_lane_divider(x):
                    row.append(GameChars.LANE_DIVIDER)
                elif x in zebra_positions:
                    if (x - zebra_positions[0]) % 2 == 0:
                        row.append(GameChars.ZEBRA_STRIPE)
                    else:
                        row.append(GameChars.ZEBRA_GAP)
                else:
                    row.append(GameChars.ROAD_SURFACE)
            road.append(row)
        
        start_x = RoadConfig.ROAD_WIDTH // 2
        road[RoadConfig.ROAD_HEIGHT - 1][start_x] = GameChars.START
        road[0][start_x] = GameChars.GOAL
        
        road[player.y][player.x] = GameChars.PLAYER
        
        return road

    @staticmethod
    def render_with_vehicles(road, vehicles, player):
        for v in vehicles:
            lane_y = RoadRenderer.get_lane_y(v.lane)
            if 0 <= lane_y < RoadConfig.ROAD_HEIGHT:
                if 0 <= v.x < RoadConfig.ROAD_WIDTH:
                    road[lane_y][v.x] = v.get_display_char()
        
        road[player.y][player.x] = GameChars.PLAYER
        return road

    @staticmethod
    def get_lane_y(lane_idx):
        return 1 + lane_idx

    @staticmethod
    def print_border(width, is_top=True):
        if is_top:
            print(GameChars.CORNER_TL + GameChars.BORDER_H * width + GameChars.CORNER_TR)
        else:
            print(GameChars.CORNER_BL + GameChars.BORDER_H * width + GameChars.CORNER_BR)

    @staticmethod
    def print_row(content):
        print(GameChars.BORDER_V + content + GameChars.BORDER_V)

    @staticmethod
    def display_game(road, player, vehicles, level=1):
        os.system('cls' if os.name == 'nt' else 'clear')
        
        display_width = RoadConfig.ROAD_WIDTH
        
        RoadRenderer.print_border(display_width)
        
        info = f"【过马路 v2.0】位置:({player.x},{player.y}) | 车辆:{len(vehicles)} | 关卡:{level}"
        padding = ' ' * (display_width - len(info))
        RoadRenderer.print_row(info + padding)
        
        RoadRenderer.print_border(display_width)
        
        for row in road:
            RoadRenderer.print_row(''.join(row))
        
        RoadRenderer.print_border(display_width)
        
        controls = "控制: W上 S下 A左 D右 | Q退出"
        padding = ' ' * (display_width - len(controls))
        RoadRenderer.print_row(controls + padding)
        
        RoadRenderer.print_border(display_width)

class VehicleManager:
    def __init__(self):
        self.vehicles = []

    def spawn_vehicle(self):
        if random.random() > RoadConfig.CAR_SPAWN_CHANCE:
            return
        
        available_lanes = list(range(RoadConfig.LANE_COUNT))
        random.shuffle(available_lanes)
        
        for lane in available_lanes:
            lane_vehicles = [v for v in self.vehicles if v.lane == lane]
            if len(lane_vehicles) >= RoadConfig.MAX_CARS_PER_LANE:
                continue
            
            direction = random.choice([-1, 1])
            
            lane_start_x = RoadRenderer.get_lane_start_x(lane)
            lane_end_x = RoadRenderer.get_lane_end_x(lane)
            
            min_gap = 3
            occupied_positions = [v.x for v in lane_vehicles]
            
            valid_positions = []
            for x in range(lane_start_x, lane_end_x + 1):
                valid = True
                for occ_x in occupied_positions:
                    if abs(x - occ_x) < min_gap:
                        valid = False
                        break
                if valid:
                    valid_positions.append(x)
            
            if valid_positions:
                spawn_x = random.choice(valid_positions)
                self.vehicles.append(Vehicle(lane, spawn_x, direction))
            break

    def move_all_vehicles(self):
        to_remove = []
        
        for v in self.vehicles:
            lane_start_x = RoadRenderer.get_lane_start_x(v.lane)
            lane_end_x = RoadRenderer.get_lane_end_x(v.lane)
            
            v.move()
            
            if v.x < lane_start_x:
                v.x = lane_end_x
            elif v.x > lane_end_x:
                v.x = lane_start_x

    def get_vehicles_at_position(self, x, y):
        result = []
        for v in self.vehicles:
            lane_y = RoadRenderer.get_lane_y(v.lane)
            if v.x == x and lane_y == y:
                result.append(v)
        return result

    def reset(self):
        self.vehicles = []

class CollisionChecker:
    @staticmethod
    def check_vehicle_collision(player, vehicle_manager):
        vehicles_at_player = vehicle_manager.get_vehicles_at_position(player.x, player.y)
        return len(vehicles_at_player) > 0

    @staticmethod
    def is_on_road(x, y):
        return 0 < x < RoadConfig.ROAD_WIDTH - 1 and 0 < y < RoadConfig.ROAD_HEIGHT - 1

    @staticmethod
    def is_on_sidewalk(x, y):
        return y == 0 or y == RoadConfig.ROAD_HEIGHT - 1 or x == 0 or x == RoadConfig.ROAD_WIDTH - 1

    @staticmethod
    def get_movement_bounds():
        return {
            'min_x': 1,
            'max_x': RoadConfig.ROAD_WIDTH - 2,
            'min_y': 0,
            'max_y': RoadConfig.ROAD_HEIGHT - 1
        }

class WinCondition:
    @staticmethod
    def check_win(player):
        return player.y == 0

    @staticmethod
    def check_at_start(player):
        return player.y == RoadConfig.ROAD_HEIGHT - 1

class GameState:
    RUNNING = 'running'
    WON = 'won'
    LOST = 'lost'
    EXIT = 'exit'

class CrossRoadGame:
    def __init__(self):
        self.player = None
        self.vehicle_manager = None
        self.level = 1
        self.state = GameState.RUNNING
        self._init_game()

    def _init_game(self):
        start_x = RoadConfig.ROAD_WIDTH // 2
        start_y = RoadConfig.ROAD_HEIGHT - 1
        self.player = Player(start_x, start_y)
        self.vehicle_manager = VehicleManager()
        self.state = GameState.RUNNING

    def _render(self):
        road = RoadRenderer.render_empty_road(self.player)
        road = RoadRenderer.render_with_vehicles(road, self.vehicle_manager.vehicles, self.player)
        RoadRenderer.display_game(road, self.player, self.vehicle_manager.vehicles, self.level)

    def _update_vehicles(self):
        self.vehicle_manager.spawn_vehicle()
        self.vehicle_manager.move_all_vehicles()

    def _check_collisions(self):
        if CollisionChecker.check_vehicle_collision(self.player, self.vehicle_manager):
            self.state = GameState.LOST
            return True
        return False

    def _check_win(self):
        if WinCondition.check_win(self.player):
            self.state = GameState.WON
            return True
        return False

    def _get_player_input(self):
        print("\n请输入指令 (W/A/S/D 移动, Q 退出): ", end='')
        user_input = input().strip().upper()
        return user_input

    def _move_player(self, direction):
        bounds = CollisionChecker.get_movement_bounds()
        
        dx = 0
        dy = 0
        
        if direction == 'W':
            dy = -1
        elif direction == 'S':
            dy = 1
        elif direction == 'A':
            dx = -1
        elif direction == 'D':
            dx = 1
        
        self.player.move(dx, dy, bounds['min_x'], bounds['max_x'], bounds['min_y'], bounds['max_y'])

    def _show_game_over(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        width = RoadConfig.ROAD_WIDTH
        
        RoadRenderer.print_border(width)
        msg = "💀 游戏结束！"
        padding = ' ' * (width - len(msg))
        RoadRenderer.print_row(msg + padding)
        RoadRenderer.print_border(width)
        
        print()
        print(" " * 8 + "💥 你被车辆撞到了！💥")
        print()
        print(" " * 6 + "按 R 重新开始 | 按 Q 退出")
        print()
        
        RoadRenderer.print_border(width, is_top=False)

    def _show_win(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        width = RoadConfig.ROAD_WIDTH
        
        RoadRenderer.print_border(width)
        msg = f"🎉 恭喜通关！关卡 {self.level}"
        padding = ' ' * (width - len(msg))
        RoadRenderer.print_row(msg + padding)
        RoadRenderer.print_border(width)
        
        print()
        print(" " * 6 + "🏆 你成功穿过了马路！🏆")
        print()
        print(" " * 4 + "按 R 进入下一关 | 按 Q 退出")
        print()
        
        RoadRenderer.print_border(width, is_top=False)

    def _play_again_prompt(self):
        print("\n请选择 (R 重新开始/下一关, Q 退出): ", end='')
        choice = input().strip().upper()
        return choice

    def reset(self):
        self._init_game()

    def run(self):
        while True:
            self.reset()
            
            while self.state == GameState.RUNNING:
                self._update_vehicles()
                self._render()
                
                if self._check_collisions():
                    break
                
                if self._check_win():
                    break
                
                user_input = self._get_player_input()
                
                if user_input == 'Q':
                    print("\n感谢游玩！再见！")
                    return
                
                if user_input in ['W', 'A', 'S', 'D']:
                    self._move_player(user_input)
                    
                    if self._check_collisions():
                        break
                    
                    if self._check_win():
                        break
                else:
                    print("\n无效输入，请重新输入！")
                    time.sleep(1)
            
            if self.state == GameState.LOST:
                self._show_game_over()
            elif self.state == GameState.WON:
                self._show_win()
                self.level += 1
            
            choice = self._play_again_prompt()
            
            if choice == 'Q':
                print("\n感谢游玩！再见！")
                break
            elif choice != 'R':
                print("\n无效输入，游戏结束！")
                break

def main():
    game = CrossRoadGame()
    game.run()

if __name__ == "__main__":
    main()
