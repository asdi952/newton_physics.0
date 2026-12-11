
import time

from primitives import Vec2
from dataclasses import dataclass, field

@dataclass
class InputKey:
    key: int
    isdown: bool = False
    down_id: int = -1    # value of down_counter_id when last pressed (-1 = never)
    up_id: int = -1      # value of up_counter_id when last released


@dataclass
class Keyboard:
    keys: dict[int, InputKey] = field(default_factory=dict)

    down_counter_id: int = 0          # next press id
    up_counter_id: int = 0            # next release id

    frame_down_counter_id: int = 0    # down_counter_id at the start of this frame
    frame_up_counter_id: int = 0      # up_counter_id at the start of this frame

    def begin_capture(self):
        self.frame_down_counter_id = self.down_counter_id
        self.frame_up_counter_id = self.up_counter_id

    def end_capture(self):
        pass

    def getkey(self, keyname:int) -> InputKey:
        key = self.keys.get(keyname)
        if key is None:
            key = self.keys[keyname] = InputKey(keyname)
        return key

    def isdown(self, keyname: int) -> bool:
        key = self.keys.get(keyname)
        return key is not None and key.isdown

    def setkey(self, keyname:int, isdown: bool):
        key = self.getkey(keyname)
        if key.isdown == isdown:       # ignore repeated events of the same state
            return
        key.isdown = isdown
        if isdown:
            key.down_id = self.down_counter_id
            self.down_counter_id += 1
        else:
            key.up_id = self.up_counter_id
            self.up_counter_id += 1

    def just_pressed(self, keyname: int) -> bool:
        key = self.keys.get(keyname)
        return key is not None and key.isdown and key.down_id >= self.frame_down_counter_id

    def just_released(self, keyname:int) -> bool:
        key = self.keys.get(keyname)
        return key is not None and not key.isdown and key.up_id >= self.frame_up_counter_id

    def chord(self, *keynames: int) -> bool:
        """All held, pressed in the given order, last one pressed this frame."""
        if not all(self.isdown(n) for n in keynames):
            return False
        if not self.just_pressed(keynames[-1]):
            return False
        ids = [self.keys[n].down_id for n in keynames]
        return all(a < b for a, b in zip(ids, ids[1:]))
    
    
class Scroll:
    def __init__(self, value: Vec2 = Vec2.Zero()):
        self.cscroll = value
        self.lscroll = value
        self.dscroll = Vec2.Zero()

    def setscroll(self, value: Vec2):
        self.cscroll = value

    def addscroll(self, inc: Vec2):
        self.cscroll += inc

    def begin_capture(self):
        self.lscroll = self.cscroll
        
    def end_capture(self):
        self.dscroll = self.cscroll - self.lscroll


    
@dataclass
class Mouse:
    buttons: Keyboard = field(default_factory=Keyboard)   # names: "left", "middle", "right"
    pos: Vec2 = field(default_factory=Vec2.Zero)
    lpos: Vec2 = field(default_factory=Vec2.Zero)         # position on the previous capture
    dpos: Vec2 = field(default_factory=Vec2.Zero)         # movement since the previous capture

    scroll:Scroll = field(default_factory=Scroll)
    
    def begin_capture(self):
        self.lpos = self.pos

        self.buttons.begin_capture()
        self.scroll.begin_capture()
        
    def end_capture(self):
        self.dpos = self.pos - self.lpos

        self.buttons.end_capture()
        self.scroll.end_capture()
        
    def capture(self, pos: Vec2):
        self.pos = pos



