import os
os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
from game.game import Game

if __name__ == "__main__":
    Game().run()