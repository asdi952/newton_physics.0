from __future__ import annotations   # first line of the file
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app import App, Window

from dataclasses import dataclass, field
import math


import pygame

from primitives import Mat3, Rect, Transform2D, Vec2


@dataclass
class Camera():
    position:Vec2
    viewsize:Vec2

    zoom:float = field(default=1)

    @property
    def eff_viewsize(self) -> Vec2:
        """The world area visible at the current zoom."""
        return self.viewsize / self.zoom

    def get_viewrect(self) -> Rect:
        v = self.eff_viewsize
        return Rect(self.position - v / 2, v)

    def get_view_transform(self, surf_size: Vec2) -> Transform2D:
        k = surf_size / self.eff_viewsize
        k.y *= -1
        a = surf_size / 2 - self.position * k
        return Transform2D(a, 0, k)

    def get_view_matrix(self, surf_size:Vec2):
        k = surf_size /self.eff_viewsize
        k.y *= -1
        return (
            Mat3.translation(surf_size / 2 ) @
            Mat3.scale(k) @
            Mat3.translation(-self.position) 
        )



    def surf_to_view(self, surf_size: Vec2, point: Vec2) -> Vec2:
        scale = (self.eff_viewsize / surf_size)
        scale.y = -scale.y
        return self.position + (point - surf_size / 2) * scale
    
    def get_inverse_view_matrix(self, surf_size: Vec2) -> Mat3:
        scale = self.eff_viewsize / surf_size
        scale.y *= -1

        return (
            Mat3.translation(self.position) @
            Mat3.scale(scale) @
            Mat3.translation(-surf_size / 2)
        )
    
    
def move_camera(app:App, cam: Camera, speed: float = 1):
    """speed is in 'view widths per second', so the camera feels the same at any zoom."""
    kb = app.inputs.keyboard

    dx = kb.isdown(pygame.K_d) - kb.isdown(pygame.K_a)
    dy = kb.isdown(pygame.K_s) - kb.isdown(pygame.K_w)      # screen y points down, so W is negative

    if app.inputs.mouse.buttons.isdown(2):
        dir = app.inputs.mouse.dpos * (cam.eff_viewsize.x / app.window.size.x)
        dir.x = -dir.x
        cam.position += dir

    if dx == 0 and dy == 0:
        return

    length = math.hypot(dx, dy)               # normalize, so diagonals aren't faster
    direction = Vec2(dx / length, -dy / length)
    
    cam.position += direction * (speed * cam.eff_viewsize.x * app.rsc.ftime.dtime)


def zoom_camera(app:App, cam:Camera):
    m = app.inputs.mouse
    
    if app.inputs.mouse.scroll.dscroll.y != 0:
        mspos = cam.surf_to_view(app.window.size, app.inputs.mouse.pos)
        cam.position += (mspos - cam.position) * 0.1
    
    cam.zoom = max(0.0005, cam.zoom * 1.1 ** app.inputs.mouse.scroll.dscroll.y)

