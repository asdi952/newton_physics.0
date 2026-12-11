from __future__ import annotations   # first line of the file
from typing import TYPE_CHECKING
if TYPE_CHECKING:
   from app import App

from dataclasses import dataclass

from physics import PhysicSystem

from components import ComponentStore
from render import RenderSystem

@dataclass
class EngineSystem:
   app:App
   def __post_init__(self):
      self.store = ComponentStore(self)
      self.render = RenderSystem(self)
      self.physics = PhysicSystem(self)


    

