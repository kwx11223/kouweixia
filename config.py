class GameConfig:
    ROAD_WIDTH = 41
    ROAD_HEIGHT = 12
    LANE_COUNT = 5
    LANE_WIDTH = 7
    
    CAR_SPAWN_CHANCE = 0.15
    MAX_CARS_PER_LANE = 1
    CAR_MIN_GAP = 5
    CAR_MOVE_INTERVAL = 2
    
    LEVEL_MULTIPLIER = 0.05
    LEVEL_MAX_SPAWN_CHANCE = 0.35
    LEVEL_MAX_CARS_PER_LANE = 2
    
    @classmethod
    def get_spawn_chance(cls, level):
        chance = cls.CAR_SPAWN_CHANCE + (level - 1) * cls.LEVEL_MULTIPLIER
        return min(chance, cls.LEVEL_MAX_SPAWN_CHANCE)
    
    @classmethod
    def get_max_cars_per_lane(cls, level):
        cars = cls.MAX_CARS_PER_LANE + ((level - 1) // 3)
        return min(cars, cls.LEVEL_MAX_CARS_PER_LANE)

class DisplayConfig:
    INFO_BAR_FORMAT = "【过马路 v3.0】位置:({x},{y}) | 车辆:{cars} | 关卡:{level}"
    CONTROL_BAR_FORMAT = "控制: W上 S下 A左 D右 | Q退出"
    INPUT_PROMPT = "\n请输入指令 (W/A/S/D 移动, Q 退出): "
    PLAY_AGAIN_PROMPT = "\n请选择 (R 重新开始/下一关, Q 退出): "

class MessageConfig:
    GAME_OVER_TITLE = "💀 游戏结束！"
    GAME_OVER_MESSAGE = "💥 你被车辆撞到了！💥"
    GAME_OVER_OPTIONS = "按 R 重新开始 | 按 Q 退出"
    
    WIN_TITLE = "🎉 恭喜通关！"
    WIN_MESSAGE = "🏆 你成功穿过了马路！🏆"
    WIN_OPTIONS = "按 R 进入下一关 | 按 Q 退出"
    
    INVALID_INPUT = "\n⚠️  无效输入，请输入 W/A/S/D 或 Q！"
    GOODBYE = "\n感谢游玩！再见！"
    ERROR_CRASH = "\n❌ 程序出现错误，即将退出..."
