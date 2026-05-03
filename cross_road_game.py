import os
import random
import time

class CrossRoadGame:
    def __init__(self):
        self.ROAD_WIDTH = 20
        self.ROAD_HEIGHT = 15
        
        self.PLAYER = '🏃'
        self.CAR_LEFT = '🚗'
        self.CAR_RIGHT = '🚙'
        self.ROAD_SURFACE = '░'
        self.LANE_LINE = '│'
        self.ZEBRA = '▓'
        self.SIDEWALK = '▒'
        self.GOAL = '🏁'
        self.SAFE = '🟢'
        
        self.player_x = self.ROAD_WIDTH // 2
        self.player_y = self.ROAD_HEIGHT - 1
        self.game_over = False
        self.game_won = False
        self.cars = []
        self.lanes = []
        self.zebra_positions = []
        
        self._init_lanes()
        self._init_zebra_crossing()
        
    def _init_lanes(self):
        self.lanes = []
        for i in range(1, self.ROAD_HEIGHT - 1):
            direction = random.choice([-1, 1])
            self.lanes.append({
                'y': i,
                'direction': direction,
                'speed': random.uniform(0.5, 1.5)
            })
    
    def _init_zebra_crossing(self):
        self.zebra_positions = list(range(2, self.ROAD_WIDTH - 2, 2))
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_border(self):
        print('╔' + '═' * (self.ROAD_WIDTH * 2 + 2) + '╗')
    
    def print_row(self, content):
        print('║ ' + content + ' ║')
    
    def print_info_bar(self, message=''):
        info = f"【过马路小游戏】 {message}"
        padding = ' ' * (self.ROAD_WIDTH * 2 + 2 - len(info))
        print('║ ' + info + padding + ' ║')
    
    def draw_road(self):
        self.clear_screen()
        self.print_border()
        self.print_info_bar(f"位置: {self.player_x},{self.player_y}")
        self.print_border()
        
        for y in range(self.ROAD_HEIGHT):
            row = ''
            for x in range(self.ROAD_WIDTH):
                cell = ''
                
                if y == 0 or y == self.ROAD_HEIGHT - 1:
                    cell = self.SIDEWALK
                elif x in self.zebra_positions:
                    cell = self.ZEBRA
                elif x == 0 or x == self.ROAD_WIDTH - 1:
                    cell = self.SIDEWALK
                else:
                    cell = self.ROAD_SURFACE
                
                if y == 0 and x == self.player_x:
                    cell = self.GOAL
                elif y == self.ROAD_HEIGHT - 1 and x == self.player_x:
                    cell = self.SAFE
                
                row += cell
            
            self.print_row(row)
        
        self.print_border()
        self.print_info_bar(f"车辆数: {len(self.cars)}")
        self.print_border()
    
    def spawn_cars(self):
        if random.random() < 0.3:
            lane = random.choice(self.lanes)
            new_car = {
                'x': 0 if lane['direction'] == 1 else self.ROAD_WIDTH - 1,
                'y': lane['y'],
                'direction': lane['direction'],
                'speed': lane['speed']
            }
            
            collision = False
            for car in self.cars:
                if car['y'] == new_car['y'] and abs(car['x'] - new_car['x']) < 3:
                    collision = True
                    break
            
            if not collision:
                self.cars.append(new_car)
    
    def move_cars(self):
        new_cars = []
        for car in self.cars:
            car['x'] += car['direction']
            if 0 <= car['x'] < self.ROAD_WIDTH:
                new_cars.append(car)
        self.cars = new_cars
    
    def move_player(self, dx, dy=0):
        new_x = self.player_x + dx
        new_y = self.player_y + dy
        
        if 0 <= new_x < self.ROAD_WIDTH and 0 <= new_y < self.ROAD_HEIGHT:
            self.player_x = new_x
            self.player_y = new_y
    
    def check_collision(self):
        for car in self.cars:
            if car['x'] == self.player_x and car['y'] == self.player_y:
                return True
        return False
    
    def check_win(self):
        return self.player_y == 0
    
    def get_road_state(self):
        state = []
        for y in range(self.ROAD_HEIGHT):
            row = []
            for x in range(self.ROAD_WIDTH):
                cell = ''
                
                if y == 0 or y == self.ROAD_HEIGHT - 1:
                    cell = self.SIDEWALK
                elif x in self.zebra_positions:
                    cell = self.ZEBRA
                elif x == 0 or x == self.ROAD_WIDTH - 1:
                    cell = self.SIDEWALK
                else:
                    cell = self.ROAD_SURFACE
                
                if y == 0 and x == self.player_x:
                    cell = self.GOAL
                elif y == self.ROAD_HEIGHT - 1 and x == self.player_x:
                    cell = self.SAFE
                
                row.append(cell)
            state.append(row)
        
        for car in self.cars:
            if 0 <= car['y'] < self.ROAD_HEIGHT and 0 <= car['x'] < self.ROAD_WIDTH:
                car_symbol = self.CAR_RIGHT if car['direction'] == 1 else self.CAR_LEFT
                state[car['y']][car['x']] = car_symbol
        
        state[self.player_y][self.player_x] = self.PLAYER
        
        return state
    
    def draw_road_with_elements(self):
        self.clear_screen()
        state = self.get_road_state()
        
        self.print_border()
        self.print_info_bar(f"🏃 位置: ({self.player_x},{self.player_y}) | 🚗 车辆: {len(self.cars)}")
        self.print_border()
        
        for y in range(self.ROAD_HEIGHT):
            row = ''
            for x in range(self.ROAD_WIDTH):
                row += state[y][x]
            self.print_row(row)
        
        self.print_border()
        self.print_info_bar("↑ W 上移 | ↓ S 下移 | ← A 左移 | → D 右移 | Q 退出")
        self.print_border()
    
    def show_game_over(self):
        self.clear_screen()
        self.print_border()
        self.print_info_bar("💀 游戏结束！")
        self.print_border()
        print("\n" + " " * 10 + "💥 你被车撞了！💥\n")
        print(" " * 8 + "按 R 重新开始 | 按 Q 退出\n")
        self.print_border()
    
    def show_game_win(self):
        self.clear_screen()
        self.print_border()
        self.print_info_bar("🎉 恭喜通关！")
        self.print_border()
        print("\n" + " " * 8 + "🏆 你成功穿过了马路！🏆\n")
        print(" " * 8 + "按 R 重新开始 | 按 Q 退出\n")
        self.print_border()
    
    def reset_game(self):
        self.player_x = self.ROAD_WIDTH // 2
        self.player_y = self.ROAD_HEIGHT - 1
        self.game_over = False
        self.game_won = False
        self.cars = []
        self._init_lanes()
    
    def run(self):
        while True:
            self.reset_game()
            
            while not self.game_over and not self.game_won:
                self.spawn_cars()
                self.move_cars()
                self.draw_road_with_elements()
                
                if self.check_collision():
                    self.game_over = True
                    break
                
                if self.check_win():
                    self.game_won = True
                    break
                
                print("\n请输入指令 (W/A/S/D 移动, Q 退出): ", end='')
                user_input = input().strip().upper()
                
                if user_input == 'W':
                    self.move_player(0, -1)
                elif user_input == 'S':
                    self.move_player(0, 1)
                elif user_input == 'A':
                    self.move_player(-1, 0)
                elif user_input == 'D':
                    self.move_player(1, 0)
                elif user_input == 'Q':
                    print("\n感谢游玩！再见！")
                    return
                else:
                    print("\n无效输入，请重新输入！")
                    time.sleep(1)
                    continue
                
                if self.check_collision():
                    self.game_over = True
                
                if self.check_win():
                    self.game_won = True
            
            if self.game_over:
                self.show_game_over()
            elif self.game_won:
                self.show_game_win()
            
            print("\n请选择 (R 重新开始, Q 退出): ", end='')
            choice = input().strip().upper()
            
            if choice == 'Q':
                print("\n感谢游玩！再见！")
                break
            elif choice != 'R':
                print("\n无效输入，游戏结束！")
                break

if __name__ == "__main__":
    game = CrossRoadGame()
    game.run()
