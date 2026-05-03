import random

from config import GameConfig
from constants import Direction
from entities import Vehicle
from renderer import RoadGeometry

class VehicleSpawner:
    def __init__(self, level=1):
        self.level = level
        self.spawn_chance = GameConfig.get_spawn_chance(level)
        self.max_cars_per_lane = GameConfig.get_max_cars_per_lane(level)

    def update_level(self, level):
        self.level = level
        self.spawn_chance = GameConfig.get_spawn_chance(level)
        self.max_cars_per_lane = GameConfig.get_max_cars_per_lane(level)

    def should_spawn(self):
        return random.random() < self.spawn_chance

    def find_available_lane(self, existing_vehicles):
        available_lanes = list(range(GameConfig.LANE_COUNT))
        random.shuffle(available_lanes)
        
        for lane in available_lanes:
            lane_vehicles = [v for v in existing_vehicles if v.lane == lane]
            if len(lane_vehicles) < self.max_cars_per_lane:
                return lane, lane_vehicles
        
        return None, None

    def find_valid_spawn_position(self, lane, lane_vehicles):
        lane_start_x = RoadGeometry.get_lane_start_x(lane)
        lane_end_x = RoadGeometry.get_lane_end_x(lane)
        min_gap = GameConfig.CAR_MIN_GAP
        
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
        
        return valid_positions

    def create_vehicle(self, lane, x):
        direction = random.choice([Direction.LEFT, Direction.RIGHT])
        return Vehicle(lane, x, direction)

class VehicleController:
    @staticmethod
    def move_all_vehicles(vehicles):
        for v in vehicles:
            lane_start_x = RoadGeometry.get_lane_start_x(v.lane)
            lane_end_x = RoadGeometry.get_lane_end_x(v.lane)
            v.move_with_bounds(lane_start_x, lane_end_x)

    @staticmethod
    def move_vehicle_within_bounds(vehicle):
        lane_start_x = RoadGeometry.get_lane_start_x(vehicle.lane)
        lane_end_x = RoadGeometry.get_lane_end_x(vehicle.lane)
        vehicle.move_with_bounds(lane_start_x, lane_end_x)

class VehicleManager:
    def __init__(self, level=1):
        self.vehicles = []
        self.spawner = VehicleSpawner(level)
        self.controller = VehicleController()

    def update_level(self, level):
        self.spawner.update_level(level)

    def reset(self):
        self.vehicles = []

    def spawn_new_vehicle(self):
        if not self.spawner.should_spawn():
            return False
        
        lane, lane_vehicles = self.spawner.find_available_lane(self.vehicles)
        if lane is None:
            return False
        
        valid_positions = self.spawner.find_valid_spawn_position(lane, lane_vehicles)
        if not valid_positions:
            return False
        
        spawn_x = random.choice(valid_positions)
        new_vehicle = self.spawner.create_vehicle(lane, spawn_x)
        self.vehicles.append(new_vehicle)
        
        return True

    def move_all_vehicles(self):
        self.controller.move_all_vehicles(self.vehicles)

    def get_vehicles_at_position(self, x, y):
        result = []
        for v in self.vehicles:
            lane_y = RoadGeometry.get_lane_y(v.lane)
            if v.x == x and lane_y == y:
                result.append(v)
        return result

    def has_vehicle_at(self, x, y):
        return len(self.get_vehicles_at_position(x, y)) > 0

    def get_vehicle_count(self):
        return len(self.vehicles)

    def get_all_vehicles(self):
        return self.vehicles
