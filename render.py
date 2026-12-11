from __future__ import annotations   # first line of the file
from ast import Not
from collections.abc import Sequence
from typing import TYPE_CHECKING, Callable
from typing_extensions import Self

if TYPE_CHECKING:
    from engine import EngineSystem
    from app import Window

import pygame

from camera import Camera

import numpy as np
import numpy.typing as npt


from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from entity import Entity, EntityComponent
from primitives import CacheTransform2D, Mat3, Rect, Transform2D, Vec2



@dataclass
class Mesh:
    points:list[Vec2]

    def scale(self, val:float):
        self.points = [p * val for p in self.points]
        return self

    def get_rect(self)->Rect:
        first = self.points[0]
        min_x = max_x = first.x
        min_y = max_y = first.y

        for p in self.points[1:]:
            if p.x < min_x:
                min_x = p.x
            elif p.x > max_x:
                max_x = p.x

            if p.y < min_y:
                min_y = p.y
            elif p.y > max_y:
                max_y = p.y

        return Rect(Vec2(min_x, min_y), Vec2(max_x - min_x, max_y - min_y))

    def transform_mat3(self, mat:Mat3):
        return Mesh([mat @ p for p in self.points])

        

@dataclass
class MeshRender(EntityComponent, ABC):
    mesh:Mesh

    def __post_init__(self):
        super().__post_init__()


    @abstractmethod
    def render(self, surf:pygame.Surface, points:Sequence[tuple[float, float]])->None:...




@dataclass
class RenderSystem:
    engine:EngineSystem
    def __post_init__(self):
        pass

    def update(self, cam:Camera, win:Window):
        mrenders = self.engine.store.get_enabled(MeshRender)
        surf = self.engine.app.window.surface

        cam_rect = cam.get_viewrect()
        view_mat = cam.get_view_matrix(win.size)

        mr_inview = []
        for mrender in mrenders:
            # mr_mat = mrender.get_matrix()
            mr_mat = self.engine.store.tmats[mrender.entity.storeid] 
            wrect = self.engine.store.wrects[mrender.entity.storeid] 

            if not cam_rect.is_intersecting(wrect):
                continue

            final_mat = view_mat @ mr_mat
            screen_points = [(final_mat @ p).as_tuple() for p in mrender.mesh.points]
            # screen_points = [( p).as_tuple() for p in mrender.mesh.points]
            mrender.render(surf, screen_points)

            mr_inview.append(mrender)            

        return mr_inview