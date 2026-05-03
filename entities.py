from config import GameConfig
from constants import GameChars, Direction

class Player:
    def __init__(self, start_x=None, start_y=None):
        if start_x is None:
            start_x = GameConfig.ROAD_WIDTH // 2
        if start_y is None:
            start_y = GameConfig.ROAD_HEIGHT - 1
        
        self.start_x = start_x
        self.start_y = start_y
        self.x = start_x
        self.y = start_y

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y

    def move(self, dx, dy, bounds):
        new_x = self.x + dx
        new_y = self.y + dy
        
        if bounds['min_x'] <= new_x <= bounds['max_x']:
            self.x = new_x
        if bounds['min_y'] <= new_y <= bounds['max_y']:
            self.y = new_y

    def get_position(self):
        return (self.x, self.y)

    def get_display_char(self):
        return GameChars.PLAYER

class Vehicle:
    def __init__(self, lane, x, direction):
        self.lane = lane
        self.x = x
        self.direction = direction
        self.speed = 1

    def move(self):
        self.x += self.direction * self.speed

    def move_with_bounds(self, min_x, max_x):
        self.move()
        
        if self.x < min_x:
            self.x = max_x
        elif self.x > max_x:
            self.x = min_x

    def get_display_char(self):
        if self.direction == Direction.RIGHT:
            return GameChars.CAR_RIGHT
        else:
            return GameChars.CAR_LEFT

    def get_position(self):
        return (self.x, self.lane)

class MovementBounds:
    @staticmethod
    def get_default_bounds():
        return {
            'min_x': 1,
            'max_x': GameConfig.ROAD_WIDTH - 2,
            'min_y': 0,
            'max_y': GameConfig.ROAD_HEIGHT - 1
        }

    @staticmethod
    def get_road_bounds():
        return {
            'min_x': 1,
            'max_x': GameConfig.ROAD_WIDTH - 2,
            'min_y': 1,
            'max_y': GameConfig.ROAD_HEIGHT - 2
        }

    @staticmethod
    def get_sidewalk_bounds():
        return {
            'min_x': 0,
            'max_x': GameConfig.ROAD_WIDTH - 1,
            'min_y': 0,
            'max_y': GameConfig.ROAD_HEIGHT - 1
        }
