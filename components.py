from __future__ import annotations   # first line of the file
from typing import TYPE_CHECKING

from primitives import Mat3, Rect, Vec2
if TYPE_CHECKING:
    from engine import EngineSystem

from dataclasses import dataclass
from typing import TypeVar, cast

from entity import Entity, EntityComponent

T = TypeVar("T", bound=EntityComponent)

@dataclass
class ComponentStore:
    engine:EngineSystem


    def __post_init__(self):
        self.tmats:list[Mat3] = []
        self.wrects:list[Rect] = []

        self.freeslots:list[int] = []


        self._by_type: dict[type[EntityComponent], list[EntityComponent]] = {}

    def add_entity(self, ent: Entity):
        if ent.storeid != -1:
            raise ValueError()

        id = self.freeslots.pop() if len(self.freeslots) > 0 else len(self.tmats)
        ent.storeid = id

        self.tmats.append(Mat3())
        self.wrects.append(Rect(Vec2.Zero(), Vec2.Zero()))

        for typ, comp in ent.components.items():
            self._by_type.setdefault(typ, []).extend(comp)

    def remove_entity(self, ent: Entity):
        for typ, comp in ent.components.items():
            comps = self._by_type.get(typ)
            if comps and comp in comps:
                comps.remove(comp)

    def get(self, typ: type[T]) -> list[T]:
        return cast(list[T], self._by_type.get(typ, []))

    def get_enabled(self, typ: type[T]) -> list[T]:
        return [c for c in self.get(typ) if c.entity.enable and c.enable]