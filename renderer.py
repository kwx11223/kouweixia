from config import GameConfig, DisplayConfig, MessageConfig
from constants import GameChars
from utils import ScreenUtils, TextFormatter

class RoadGeometry:
    @staticmethod
    def get_lane_start_x(lane_idx):
        return 1 + lane_idx * (GameConfig.LANE_WIDTH + 1)

    @staticmethod
    def get_lane_end_x(lane_idx):
        return RoadGeometry.get_lane_start_x(lane_idx) + GameConfig.LANE_WIDTH - 1

    @staticmethod
    def get_lane_y(lane_idx):
        return 1 + lane_idx

    @staticmethod
    def is_lane_divider(x):
        for i in range(GameConfig.LANE_COUNT):
            if x == RoadGeometry.get_lane_start_x(i) - 1:
                return True
        return False

    @staticmethod
    def get_zebra_positions():
        center_x = GameConfig.ROAD_WIDTH // 2
        zebra_width = 9
        zebra_start = max(1, center_x - zebra_width // 2)
        zebra_end = min(GameConfig.ROAD_WIDTH - 2, center_x + zebra_width // 2)
        return list(range(zebra_start, zebra_end + 1))

    @staticmethod
    def get_start_position():
        return (GameConfig.ROAD_WIDTH // 2, GameConfig.ROAD_HEIGHT - 1)

    @staticmethod
    def get_goal_position():
        return (GameConfig.ROAD_WIDTH // 2, 0)

class RoadRenderer:
    def __init__(self):
        self.zebra_positions = RoadGeometry.get_zebra_positions()

    def create_empty_road(self):
        road = []
        
        for y in range(GameConfig.ROAD_HEIGHT):
            row = []
            for x in range(GameConfig.ROAD_WIDTH):
                cell = self._get_cell_char(x, y)
                row.append(cell)
            road.append(row)
        
        goal_x, goal_y = RoadGeometry.get_goal_position()
        start_x, start_y = RoadGeometry.get_start_position()
        road[goal_y][goal_x] = GameChars.GOAL
        road[start_y][start_x] = GameChars.START
        
        return road

    def _get_cell_char(self, x, y):
        if y == 0 or y == GameConfig.ROAD_HEIGHT - 1:
            return GameChars.SIDEWALK
        elif x == 0 or x == GameConfig.ROAD_WIDTH - 1:
            return GameChars.SIDEWALK
        elif RoadGeometry.is_lane_divider(x):
            return GameChars.LANE_DIVIDER
        elif x in self.zebra_positions:
            offset = x - self.zebra_positions[0]
            if offset % 2 == 0:
                return GameChars.ZEBRA_STRIPE
            else:
                return GameChars.ZEBRA_GAP
        else:
            return GameChars.ROAD_SURFACE

    def add_vehicles_to_road(self, road, vehicles):
        for v in vehicles:
            lane_y = RoadGeometry.get_lane_y(v.lane)
            if 0 <= lane_y < GameConfig.ROAD_HEIGHT:
                if 0 <= v.x < GameConfig.ROAD_WIDTH:
                    road[lane_y][v.x] = v.get_display_char()
        return road

    def add_player_to_road(self, road, player):
        if 0 <= player.y < GameConfig.ROAD_HEIGHT:
            if 0 <= player.x < GameConfig.ROAD_WIDTH:
                road[player.y][player.x] = player.get_display_char()
        return road

    def render_full_state(self, player, vehicles, level=1):
        road = self.create_empty_road()
        road = self.add_vehicles_to_road(road, vehicles)
        road = self.add_player_to_road(road, player)
        return road

class ScreenRenderer:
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
    def render_game_screen(road, player, vehicles, level=1):
        ScreenUtils.clear()
        
        display_width = GameConfig.ROAD_WIDTH
        
        ScreenRenderer.print_border(display_width)
        
        info_text = TextFormatter.format_info_bar(
            player.x, player.y, len(vehicles), level
        )
        padding = ' ' * (display_width - len(info_text))
        ScreenRenderer.print_row(info_text + padding)
        
        ScreenRenderer.print_border(display_width)
        
        for row in road:
            ScreenRenderer.print_row(''.join(row))
        
        ScreenRenderer.print_border(display_width)
        
        control_text = DisplayConfig.CONTROL_BAR_FORMAT
        padding = ' ' * (display_width - len(control_text))
        ScreenRenderer.print_row(control_text + padding)
        
        ScreenRenderer.print_border(display_width)

    @staticmethod
    def render_game_over(level=1):
        ScreenUtils.clear()
        width = GameConfig.ROAD_WIDTH
        
        ScreenRenderer.print_border(width)
        
        title = MessageConfig.GAME_OVER_TITLE
        padding = ' ' * (width - len(title))
        ScreenRenderer.print_row(title + padding)
        
        ScreenRenderer.print_border(width)
        
        print()
        print(" " * 8 + MessageConfig.GAME_OVER_MESSAGE)
        print()
        print(" " * 6 + MessageConfig.GAME_OVER_OPTIONS)
        print()
        
        ScreenRenderer.print_border(width, is_top=False)

    @staticmethod
    def render_win(level=1):
        ScreenUtils.clear()
        width = GameConfig.ROAD_WIDTH
        
        ScreenRenderer.print_border(width)
        
        title = f"{MessageConfig.WIN_TITLE} 关卡 {level}"
        padding = ' ' * (width - len(title))
        ScreenRenderer.print_row(title + padding)
        
        ScreenRenderer.print_border(width)
        
        print()
        print(" " * 6 + MessageConfig.WIN_MESSAGE)
        print()
        print(" " * 4 + MessageConfig.WIN_OPTIONS)
        print()
        
        ScreenRenderer.print_border(width, is_top=False)
