from abc import abstractmethod
from dataclasses import dataclass
import inspect
from typing import Annotated, Any, Callable, FrozenSet, Generic, Type, TypeVar, get_type_hints
from typing import get_origin, get_args

from pygame import Rect
from sympy import comp

from primitives import Vec2
from render import Mesh

T = TypeVar("T")

class Mat3:
    pass



from dataclasses import dataclass
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")
R = TypeVar("R")
C = TypeVar("C")


class Component:
    pass

class Caller:
    @abstractmethod
    def update(self, *args:Any):...


class ComponentData:
    pass



@dataclass(frozen=True)
class VarInfo:
    name: str
    typ: Any   # not `Type`: hints like Vec2 or list[int] aren't always plain classes

components_data: dict[type[Component], list[VarInfo]] = {}

D = TypeVar("D", bound=type)

def eps_component_data(component: type[Component]) -> Callable[[D], D]:
    def decorator(cls: D) -> D:
        if component in components_data:
            raise ValueError(
                f"{component.__name__} already has component data, "
                f"cannot register {cls.__name__}"
            )
        components_data[component] = [
            VarInfo(name, typ) for name, typ in get_type_hints(cls).items()
        ]
        return cls
    return decorator


class Rigibody(Component):
    pass


@eps_component_data(Rigibody)
class RigibodyData(ComponentData):
    position:Vec2
    velocity:Vec2
    acceleration:Vec2

    angposition:Vec2
    angvelocity:Vec2
    angacceleration:Vec2

    lrect:Rect
    wrect:Rect
    wmat:Mat3

    lmesh:Mesh
    wmesh:Mesh


class MeshRender(Component):
    pass


class _r(Generic[T]): pass
class _w(Generic[T]): pass
class _wr(Generic[T]): pass


ACCESS_MODES = {_r: "r", _w: "w", _wr: "wr"}  # drop _r if you don't want it allowed
def eps_data_access(component: type[Component]):
    if not (isinstance(component, type) and issubclass(component, Component)):
        raise TypeError(f"{component!r} is not a Component subclass")

    def decorator(cls: type) -> type:
        variables = components_data.get(component)
        if variables is None:
            raise TypeError(
                f"{component.__name__} has no registered data; "
                f"define it with @eps_component_data({component.__name__}) first"
            )

        source = {v.name: v.typ for v in variables}
        declared = get_type_hints(cls)

        extra = [n for n in vars(cls) if not n.startswith("__")]
        if extra:
            raise TypeError(f"{cls.__name__}: only annotations allowed, got {extra}")

        access = {}
        for name, hint in declared.items():
            if name not in source:
                raise TypeError(f"{component.__name__} data has no variable '{name}'")

            origin = get_origin(hint)
            if origin not in ACCESS_MODES:
                raise TypeError(f"'{name}' must be wrapped in _r, _wr or _w")

            (inner,) = get_args(hint)
            if inner != source[name]:
                raise TypeError(
                    f"'{name}' is {inner} but {component.__name__} data declares {source[name]}"
                )

            access[name] = ACCESS_MODES[origin]

        cls.__component__ = component
        cls.__variables__ = [VarInfo(n, source[n]) for n in access]
        cls.__access__ = access
        return cls

    return decorator

@eps_data_access(Rigibody)
class PhysicsCallerDataAccess:
    position:_wr[Vec2]
    velocity:_wr[Vec2]
    acceleration:_wr[Vec2]



# @eps_caller()
class PhysicsCaller(Caller):
    def update(self, d:PhysicsCallerDataAccess):
        pass


class Entity:
    components:dict[type[Component], Component] = {}
    frozen_key:frozenset[type[Component]]|None = None

    def add_comp(self, comp:Component):
        if comp in self.components:
            raise ValueError()

        self.components.setdefault(type(comp),comp)
        return self
    
    def _attach(self, frozen_key:frozenset[type[Component]]):
        self.frozen_key = frozen_key 


@dataclass
class VarArray(Generic[T]):
    vars_i:int
    name:str
    typ:T
    arr:list[T]

@dataclass
class ComponentVarArraySlice:
    vars_i:int
    start:int
    length:int

@dataclass
class ComponentVars:
    vars:list[ComponentVarArraySlice]

class System:
    def __init__(self, callers:list[Caller]):
        self.callers = callers

        self.varsnamed:dict[str, VarArray] = {}
        self.vars:list[VarArray] = []

        self.entities:list[Entity] = []
        self.components:dict[FrozenSet[type[Component]], ComponentVars] = {}

    def add_entity(self, entity:Entity):
        if entity.frozen_key is not None:
            raise ValueError("Entity is already attached")

        frozen_comps_key = frozenset(entity.components.keys())
        entity._attach(frozen_comps_key)

        compvars = self.components.get(frozen_comps_key)
        if compvars is None:

            cslicevars:list[ComponentVarArraySlice] = []#unique var arrays for all comp of the entity
            cslicevarsnamed:dict[str, int] = {}

            for comp in entity.components:
                comp_data = components_data.get(comp)
                if comp_data is None:
                    raise ValueError(f"The Data component of this {comp}, is not present, maybe failed to use @eps_component_data")


                for i, var in enumerate(comp_data):
                    #create new vars array broguht by the component
                    varray = self.varsnamed.get(var.name) 
                    if varray is None:
                        varray = VarArray(i, var.name, var.typ, [])
                        self.vars.append(varray)
                        self.varsnamed[var.name] = varray
                    else:
                        if var.typ != varray.typ:
                            raise ValueError(f"the variable {var.name} has a diff type has the one already in {var.typ}!={varray.typ}")

                    #add to the unique var array list
                    compvar = compvarsnamed.get(var.name)
                    if compvar is None:
                        var = self.vars[varray.vars_i]
                        compvar = ComponentVarArraySlice(var.vars_i, len(var.arr), 0)
                        compvars.append(compvar)

                    
                

        self.entities.append(entity)

        return self



def test():

    callers:list[Caller] = [PhysicsCaller()]
    s = System(callers)
    

    ent0 = Entity().add_comp(Rigibody())
    s.add_entity(ent0)

    s.callers
    

test()



