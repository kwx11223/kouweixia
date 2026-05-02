import tkinter as tk
import random
import math

class Fish:
    def __init__(self, x, y, size, color, is_player=False):
        self.x = x
        self.y = y
        self.size = size
        self.color = color
        self.is_player = is_player
        self.speed = 3
        self.direction = random.uniform(0, 2 * math.pi)
        self.turn_timer = 0
        
    def draw(self, canvas):
        half_size = self.size / 2
        canvas.create_oval(
            self.x - half_size, self.y - half_size,
            self.x + half_size, self.y + half_size,
            fill=self.color, outline='white', width=2
        )
        
        eye_size = self.size / 8
        eye_distance = self.size / 4
        eye_angle_offset = math.pi / 6
        
        left_eye_angle = self.direction - eye_angle_offset
        right_eye_angle = self.direction + eye_angle_offset
        
        left_eye_x = self.x + math.cos(left_eye_angle) * eye_distance
        left_eye_y = self.y + math.sin(left_eye_angle) * eye_distance
        
        right_eye_x = self.x + math.cos(right_eye_angle) * eye_distance
        right_eye_y = self.y + math.sin(right_eye_angle) * eye_distance
        
        canvas.create_oval(
            left_eye_x - eye_size/2, left_eye_y - eye_size/2,
            left_eye_x + eye_size/2, left_eye_y + eye_size/2,
            fill='white'
        )
        canvas.create_oval(
            right_eye_x - eye_size/2, right_eye_y - eye_size/2,
            right_eye_x + eye_size/2, right_eye_y + eye_size/2,
            fill='white'
        )
        
        pupil_size = eye_size / 2
        pupil_offset = eye_size / 4
        pupil_left_x = left_eye_x + math.cos(self.direction) * pupil_offset
        pupil_left_y = left_eye_y + math.sin(self.direction) * pupil_offset
        pupil_right_x = right_eye_x + math.cos(self.direction) * pupil_offset
        pupil_right_y = right_eye_y + math.sin(self.direction) * pupil_offset
        
        canvas.create_oval(
            pupil_left_x - pupil_size/2, pupil_left_y - pupil_size/2,
            pupil_left_x + pupil_size/2, pupil_left_y + pupil_size/2,
            fill='black'
        )
        canvas.create_oval(
            pupil_right_x - pupil_size/2, pupil_right_y - pupil_size/2,
            pupil_right_x + pupil_size/2, pupil_right_y + pupil_size/2,
            fill='black'
        )
        
    def move(self, width, height):
        self.x += math.cos(self.direction) * self.speed
        self.y += math.sin(self.direction) * self.speed
        
        half_size = self.size / 2
        if self.x - half_size < 0:
            self.x = half_size
            self.direction = math.pi - self.direction
        elif self.x + half_size > width:
            self.x = width - half_size
            self.direction = math.pi - self.direction
            
        if self.y - half_size < 0:
            self.y = half_size
            self.direction = -self.direction
        elif self.y + half_size > height:
            self.y = height - half_size
            self.direction = -self.direction
            
    def auto_turn(self):
        self.turn_timer += 1
        if self.turn_timer > random.randint(50, 150):
            self.turn_timer = 0
            self.direction += random.uniform(-math.pi/2, math.pi/2)
            
    def check_collision(self, other):
        distance = math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
        return distance < (self.size + other.size) / 2
        
    def bounce_away(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance == 0:
            distance = 0.01
            angle = random.uniform(0, 2 * math.pi)
            dx = math.cos(angle)
            dy = math.sin(angle)
            
        overlap = (self.size + other.size) / 2 - distance
        
        nx = dx / distance
        ny = dy / distance
        
        self.x += nx * (overlap / 2 + 1)
        self.y += ny * (overlap / 2 + 1)
        other.x -= nx * (overlap / 2 + 1)
        other.y -= ny * (overlap / 2 + 1)
        
        self.direction = math.atan2(ny, nx)
        other.direction = math.atan2(-ny, -nx)

class Game:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("大鱼吃小鱼 - 极简版")
        self.window.resizable(False, False)
        
        self.width = 800
        self.height = 600
        self.canvas = tk.Canvas(
            self.window, width=self.width, height=self.height,
            bg='#1E90FF'
        )
        self.canvas.pack()
        
        self.game_state = 'start'
        self.score = 0
        self.player_size = 20
        self.max_enemies = 15
        
        self.keys = {'Up': False, 'Down': False, 'Left': False, 'Right': False}
        self.window.bind('<KeyPress>', self.on_key_press)
        self.window.bind('<KeyRelease>', self.on_key_release)
        
        self.init_game()
        
    def init_game(self):
        self.player = Fish(self.width/2, self.height/2, self.player_size, '#FF6347', is_player=True)
        self.player.speed = 4
        self.enemies = []
        self.score = 0
        self.player_size = 20
        self.spawn_initial_enemies()
        
    def spawn_initial_enemies(self):
        for _ in range(8):
            self.spawn_enemy()
            
    def spawn_enemy(self):
        if len(self.enemies) >= self.max_enemies:
            return
            
        size_range = random.choice([
            (10, 15), (16, 25), (26, 40), (41, 60), (61, 80)
        ])
        size = random.randint(*size_range)
        
        colors = ['#FFD700', '#32CD32', '#9370DB', '#FF69B4', '#00CED1', '#FFA500', '#8B4513']
        color = random.choice(colors)
        
        margin = 50
        side = random.randint(0, 3)
        if side == 0:
            x = random.randint(margin, self.width - margin)
            y = -size
        elif side == 1:
            x = self.width + size
            y = random.randint(margin, self.height - margin)
        elif side == 2:
            x = random.randint(margin, self.width - margin)
            y = self.height + size
        else:
            x = -size
            y = random.randint(margin, self.height - margin)
            
        enemy = Fish(x, y, size, color)
        enemy.direction = math.atan2(self.height/2 - y, self.width/2 - x)
        enemy.speed = random.uniform(1, 2.5)
        self.enemies.append(enemy)
        
    def on_key_press(self, event):
        if event.keysym in self.keys:
            self.keys[event.keysym] = True
        elif event.keysym == 'r' and self.game_state == 'gameover':
            self.restart_game()
        elif event.keysym == 'space':
            if self.game_state == 'start':
                self.game_state = 'playing'
            elif self.game_state == 'gameover':
                self.restart_game()
                
    def on_key_release(self, event):
        if event.keysym in self.keys:
            self.keys[event.keysym] = False
            
    def move_player(self):
        dx = 0
        dy = 0
        half_size = self.player.size / 2
        
        input_dx = 0
        input_dy = 0
        
        if self.keys['Up']:
            input_dy -= 1
        if self.keys['Down']:
            input_dy += 1
        if self.keys['Left']:
            input_dx -= 1
        if self.keys['Right']:
            input_dx += 1
        
        near_left = self.player.x - half_size <= 5
        near_right = self.player.x + half_size >= self.width - 5
        near_top = self.player.y - half_size <= 5
        near_bottom = self.player.y + half_size >= self.height - 5
        
        if near_left and input_dx < 0:
            input_dx = 0
        if near_right and input_dx > 0:
            input_dx = 0
        if near_top and input_dy < 0:
            input_dy = 0
        if near_bottom and input_dy > 0:
            input_dy = 0
        
        if input_dx != 0 or input_dy != 0:
            input_length = math.sqrt(input_dx * input_dx + input_dy * input_dy)
            if input_length > 0:
                dx = (input_dx / input_length) * self.player.speed
                dy = (input_dy / input_length) * self.player.speed
            
            self.player.direction = math.atan2(dy, dx)
            self.player.x += dx
            self.player.y += dy
            
            if self.player.x - half_size < 0:
                self.player.x = half_size
                self.player.direction = math.pi - self.player.direction
            elif self.player.x + half_size > self.width:
                self.player.x = self.width - half_size
                self.player.direction = math.pi - self.player.direction
                
            if self.player.y - half_size < 0:
                self.player.y = half_size
                self.player.direction = -self.player.direction
            elif self.player.y + half_size > self.height:
                self.player.y = self.height - half_size
                self.player.direction = -self.player.direction
            
    def check_collisions(self):
        enemies_to_remove = []
        
        for i, enemy in enumerate(self.enemies):
            if self.player.check_collision(enemy):
                if enemy.size < self.player.size:
                    self.score += int(enemy.size * 10)
                    self.player_size += enemy.size * 0.1
                    self.player.size = self.player_size
                    self.player.speed = max(2, 4 - (self.player_size - 20) * 0.02)
                    enemies_to_remove.append(i)
                elif enemy.size > self.player.size:
                    self.game_state = 'gameover'
                else:
                    self.player.bounce_away(enemy)
                    
        for i in reversed(enemies_to_remove):
            del self.enemies[i]
            
    def update(self):
        if self.game_state == 'playing':
            self.move_player()
            
            for enemy in self.enemies:
                enemy.auto_turn()
                enemy.move(self.width, self.height)
                
            self.check_collisions()
            
            if random.random() < 0.02:
                self.spawn_enemy()
                
        self.draw()
        self.window.after(16, self.update)
        
    def draw(self):
        self.canvas.delete('all')
        
        if self.game_state == 'start':
            self.draw_start_screen()
        elif self.game_state == 'playing':
            self.draw_game()
        elif self.game_state == 'gameover':
            self.draw_game_over()
            
    def draw_start_screen(self):
        self.canvas.create_text(
            self.width/2, self.height/2 - 100,
            text='🐟 大鱼吃小鱼 🐟',
            font=('Arial', 36, 'bold'),
            fill='white'
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2,
            text='使用方向键 ↑↓←→ 控制小鱼移动',
            font=('Arial', 18),
            fill='white'
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2 + 40,
            text='吃掉比你小的鱼长大，避开比你大的鱼！',
            font=('Arial', 16),
            fill='white'
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2 + 100,
            text='按 空格键 开始游戏',
            font=('Arial', 20, 'bold'),
            fill='#FFD700'
        )
        
    def draw_game(self):
        for enemy in self.enemies:
            enemy.draw(self.canvas)
        self.player.draw(self.canvas)
        
        self.canvas.create_rectangle(10, 10, 200, 80, fill='white', outline='black', width=2)
        
        self.canvas.create_text(
            110, 30,
            text=f'体型: {int(self.player_size)}',
            font=('Arial', 14, 'bold'),
            fill='black'
        )
        
        self.canvas.create_text(
            110, 55,
            text=f'得分: {self.score}',
            font=('Arial', 14, 'bold'),
            fill='black'
        )
        
    def draw_game_over(self):
        self.canvas.create_rectangle(
            self.width/4, self.height/4,
            3*self.width/4, 3*self.height/4,
            fill='white', outline='black', width=3
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2 - 80,
            text='游戏结束！',
            font=('Arial', 36, 'bold'),
            fill='#FF0000'
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2 - 30,
            text=f'最终得分: {self.score}',
            font=('Arial', 24),
            fill='black'
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2 + 10,
            text=f'最大体型: {int(self.player_size)}',
            font=('Arial', 20),
            fill='black'
        )
        
        self.canvas.create_text(
            self.width/2, self.height/2 + 60,
            text='按 空格键 或 R键 重新开始',
            font=('Arial', 18, 'bold'),
            fill='#4169E1'
        )
        
    def restart_game(self):
        self.init_game()
        self.game_state = 'playing'
        
    def run(self):
        self.update()
        self.window.mainloop()

if __name__ == '__main__':
    game = Game()
    game.run()
