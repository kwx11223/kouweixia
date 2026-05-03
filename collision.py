from config import GameConfig
from entities import MovementBounds
from renderer import RoadGeometry

class CollisionChecker:
    @staticmethod
    def check_vehicle_collision(player, vehicle_manager):
        x, y = player.get_position()
        return vehicle_manager.has_vehicle_at(x, y)

    @staticmethod
    def check_boundary_collision(x, y):
        bounds = MovementBounds.get_default_bounds()
        return (x < bounds['min_x'] or x > bounds['max_x'] or
                y < bounds['min_y'] or y > bounds['max_y'])

    @staticmethod
    def is_position_safe(x, y, vehicle_manager):
        if CollisionChecker.check_boundary_collision(x, y):
            return False
        if vehicle_manager.has_vehicle_at(x, y):
            return False
        return True

    @staticmethod
    def can_move_to(player, dx, dy, vehicle_manager):
        new_x = player.x + dx
        new_y = player.y + dy
        return CollisionChecker.is_position_safe(new_x, new_y, vehicle_manager)

class WinChecker:
    @staticmethod
    def check_win(player):
        return player.y == 0

    @staticmethod
    def is_at_goal(player):
        goal_x, goal_y = RoadGeometry.get_goal_position()
        return player.x == goal_x and player.y == goal_y

    @staticmethod
    def is_on_top_sidewalk(player):
        return player.y == 0

    @staticmethod
    def is_on_bottom_sidewalk(player):
        return player.y == GameConfig.ROAD_HEIGHT - 1

    @staticmethod
    def is_on_sidewalk(player):
        return WinChecker.is_on_top_sidewalk(player) or WinChecker.is_on_bottom_sidewalk(player)

    @staticmethod
    def is_on_road(player):
        return 0 < player.y < GameConfig.ROAD_HEIGHT - 1

class PositionChecker:
    @staticmethod
    def get_position_type(x, y):
        if y == 0 or y == GameConfig.ROAD_HEIGHT - 1:
            return 'sidewalk'
        elif x == 0 or x == GameConfig.ROAD_WIDTH - 1:
            return 'sidewalk'
        elif RoadGeometry.is_lane_divider(x):
            return 'lane_divider'
        elif x in RoadGeometry.get_zebra_positions():
            return 'zebra'
        else:
            return 'road'

    @staticmethod
    def is_on_zebra(x, y):
        return x in RoadGeometry.get_zebra_positions()

    @staticmethod
    def is_on_lane_divider(x, y):
        return RoadGeometry.is_lane_divider(x)
