

from dataclasses import dataclass
import time

import pygame

from engine import EngineSystem
from input import Keyboard, Mouse
from primitives import Vec2

class Window:
    def __init__(self, size:Vec2):
        self.size = size
        self.surface = pygame.display.set_mode(size.as_tuple(), pygame.SCALED, vsync=1)

        pygame.display.set_caption("Pygame Setup")

    def get_asp_yx(self):
        return self.size.y/self.size.x
        
    def get_asp_size(self, x:float):
        asp = self.get_asp_yx()
        return Vec2(x, asp*x)

class FrameTime:
    def __init__(self, max_dtime: float = 0.05):
        now = time.perf_counter()
        self.ctime = now            # current time (seconds)
        self.ltime = now            # time of the previous frame
        self.dtime = 0.0            # seconds between the last two frames
        self.max_dtime = max_dtime  # cap, so a stall doesn't cause a huge jump

    def capture(self):
        self.ltime = self.ctime
        self.ctime = time.perf_counter()
        self.dtime = min(self.ctime - self.ltime, self.max_dtime)

class Inputs:
    def __init__(self):
        self.mouse = Mouse()
        self.keyboard = Keyboard()
        self.others = dict()

    def capture(self):
        k,m = self.keyboard, self.mouse

        k.begin_capture()
        m.begin_capture()
        
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                k.setkey(event.key, True)
            elif event.type == pygame.KEYUP:
                k.setkey(event.key, False)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                m.buttons.setkey(event.button, True)
            elif event.type == pygame.MOUSEBUTTONUP:
                m.buttons.setkey(event.button, False)
            elif event.type == pygame.MOUSEMOTION:
                m.capture(Vec2(event.pos[0], event.pos[1]))
            elif event.type == pygame.MOUSEWHEEL:
                m.scroll.addscroll(Vec2(event.x, event.y))
            else:
                self.others[event.type] = event
    
        k.end_capture()
        m.end_capture()

class Resources:
    def __init__(self):
        self.ftime = FrameTime()
        self.clock = pygame.time.Clock()

@dataclass
class App:
    window:Window
    def __post_init__(self):
        self.rsc = Resources()
        self.inputs = Inputs()
        self.engine = EngineSystem(self)

        self.running = True

        pygame.init()

    def process_begin_frame(self):
        ftick = 60
        self.rsc.clock.tick(ftick)

        self.inputs.capture()
        self.rsc.ftime.capture()
