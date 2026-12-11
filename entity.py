from __future__ import annotations
from dataclasses import dataclass, field
from typing import Generic, Self, TypeVar, cast

from primitives import CacheTransform2D, Mat3, Transform2D, Vec2

T = TypeVar("T", bound="EntityComponent")

@dataclass
class EntityComponent:
    def __post_init__(self):
        self.enable = True

    def _entity_attach(self, entity:Entity):
        self.entity = entity


def _component_root(comp: EntityComponent) -> type[EntityComponent]:
    """Class directly under EntityComponent (Square -> MeshRender)."""
    for cls in type(comp).__mro__:
        if EntityComponent in cls.__bases__:
            return cls
    return type(comp)


@dataclass
class Entity:
    position:Vec2 = field(default=Vec2.Zero())
    rotation:float = field(default=0)
    def __post_init__(self):
        self.components: dict[type[EntityComponent], list[EntityComponent]] = {}
        self.enable:bool = True

        self.parent:Entity|None = None
        self.childs:list[Entity] = []

        self.storeid:int = -1

    def refresh_matrix(self):
        tmat = Mat3.translation(self.position) @ Mat3.rotation(self.rotation)
        if self.parent:
            r_tmat = tmat @ self.refresh_matrix()
        else:
            r_tmat = tmat

        
        return tmat

    def add_child(self, entity:Entity):
        if entity.parent != None:
            raise ValueError("Parent already set")

        self.childs.append(entity)    
        entity.parent = self

    def add_component(self, comp: EntityComponent) -> Self:
        self.components.setdefault(_component_root(comp), []).append(comp)
        comp._entity_attach(self)
        return self

    def get_components(self, comp_type: type[T]) -> list[T] | None:
        comps = self.components.get(comp_type)
        return cast("list[T]", comps) if comps else None






