import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import ErrorHandler
from game import CrossRoadGame

def main():
    try:
        game = CrossRoadGame()
        game.start()
    except Exception as e:
        ErrorHandler.handle_exception(e, "程序启动")

if __name__ == "__main__":
    main()
