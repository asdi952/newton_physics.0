from __future__ import annotations
from numbers import Real
import random
import time

import pygame
import math



import math
from dataclasses import dataclass, field
from typing import Any, Iterator, overload

@dataclass
class RangeVal:
    min:float
    max:float

    def magnitude(self)->float:
        return self.max - self.min

    def intersection(self, r: RangeVal) -> RangeVal | None:
        lo = max(self.min, r.min)
        hi = min(self.max, r.max)
        if lo > hi:
            return None  # no overlap
        return RangeVal(lo, hi)

class Vec2:
    __slots__ = ("x","y")

    def __init__(self, x:float, y:float):
        self.x = x
        self.y = y

    @staticmethod
    def Zero() -> Vec2:
        return Vec2(0.0, 0.0)

    @staticmethod
    def One() -> Vec2:
        return Vec2(1.0, 1.0)

    @staticmethod
    def from_asph_ratio(asph: float, sizex: float) -> Vec2:
        return Vec2(sizex, asph * sizex)

    def clone(self) -> Vec2:
        return Vec2(self.x, self.y)

    def magnitude(self) -> float:
        return math.hypot(self.x, self.y)

    def normalize(self)->Vec2:
        mag = self.magnitude()
        return Vec2(self.x/mag, self.y/mag)

    def rotate(self, degrees: float) -> Vec2:
        a = math.radians(degrees)
        c, s = math.cos(a), math.sin(a)
        return Vec2(self.x * c - self.y * s,
                    self.x * s + self.y * c)

    def as_tuple(self) -> tuple[float, float]:
        return (self.x, self.y)

    def perpendicular(self)->Vec2:
        return Vec2(-self.y, self.x)
    
    def dot(self, other:Vec2)->float:
        return self.x * other.x + self.y * other.y

    def cross(self, other: Vec2) -> float:
        return self.x * other.y - self.y * other.x
    
    def reflect(self, norm:Vec2):
        return self - 2 * self.dot(norm) * norm

    def __repr__(self):
        return f"Vec({self.x},{self.y})"

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y

    def __add__(self, o: Vec2 | float) -> Vec2:
        if isinstance(o, Vec2):
            return Vec2(self.x + o.x, self.y + o.y)
        if isinstance(o, (int, float)):
            return Vec2(self.x + o, self.y + o)
        return NotImplemented

    def __radd__(self, o: Vec2 | float) -> Vec2:
        return self.__add__(o)

    def __sub__(self, o: Vec2 | float) -> Vec2:
        if isinstance(o, Vec2):
            return Vec2(self.x - o.x, self.y - o.y)
        if isinstance(o, (int, float)):
            return Vec2(self.x - o, self.y - o)
        return NotImplemented

    def __rsub__(self, o: float) -> Vec2:  # number - Vec2
        if isinstance(o, (int, float)):
            return Vec2(o - self.x, o - self.y)
        return NotImplemented

    def __mul__(self, o: Vec2 | float) -> Vec2:
        if isinstance(o, Vec2):
            return Vec2(self.x * o.x, self.y * o.y)
        if isinstance(o, (int, float)):
            return Vec2(self.x * o, self.y * o)
        return NotImplemented

    def __rmul__(self, o: Vec2 | float) -> Vec2:
        return self.__mul__(o)

    def __truediv__(self, o: Vec2 | float) -> Vec2:
        if isinstance(o, Vec2):
            return Vec2(self.x / o.x, self.y / o.y)
        if isinstance(o, (int, float)):
            return Vec2(self.x / o, self.y / o)
        return NotImplemented

    def __rtruediv__(self, o: float) -> Vec2:  # number / Vec2
        if isinstance(o, (int, float)):
            return Vec2(o / self.x, o / self.y)
        return NotImplemented

    def __neg__(self) -> Vec2:
        return Vec2(-self.x, -self.y)

@dataclass
class Vec3:
    x:float
    y:float
    z:float

    def as_tuple(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)

    @staticmethod
    def from_random(min_val: float = 0.0, max_val: float = 1.0) -> Vec3:
        return Vec3(random.uniform(min_val, max_val), random.uniform(min_val, max_val), random.uniform(min_val, max_val))

import numpy as np

class Mat3:
    __slots__ = ("_m",)

    def __init__(self, values=None):
        m = np.eye(3) if values is None else values
        m = np.array(m, dtype=np.float32)       # always a copy
        if m.shape != (3, 3):
            raise ValueError(f"Mat3 needs shape (3, 3), got {m.shape}")
        m.flags.writeable = False
        self._m = m
    
    @classmethod
    def translation(cls, t:Vec2):
        return cls([[1, 0, t.x], [0, 1, t.y], [0, 0, 1]])

    @classmethod
    def rotation(cls, angle):                   # radians
        c, s = np.cos(angle), np.sin(angle)
        return cls([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    @classmethod
    def scale(cls, s:Vec2):
        return cls([[s.x, 0, 0], [0, s.y, 0], [0, 0, 1]])

    @classmethod
    def trs(cls, pos:Vec2, rot:float, scale:Vec2):
        return cls.translation(pos) @ cls.rotation(rot) @ cls.scale(scale)

    @overload
    def __matmul__(self, other: "Mat3") -> "Mat3": ...
    @overload
    def __matmul__(self, other: Vec2) -> Vec2: ...
    @overload
    def __matmul__(self, other: tuple[float, float]) -> tuple[float, float]: ...

    def __matmul__(self, other):
        if isinstance(other, Mat3):
            return Mat3(self._m @ other._m)
        if isinstance(other, Vec2):
            x, y, _ = self._m @ (other.x, other.y, 1)
            return Vec2(float(x), float(y))
        if isinstance(other, (tuple, list)) and len(other) == 2:
            x, y, _ = self._m @ (*other, 1)
            return (float(x), float(y))
        return NotImplemented

    def __eq__(self, other):                    # tolerant of float error
        if not isinstance(other, Mat3):
            return NotImplemented
        return bool(np.allclose(self._m, other._m, atol=1e-6))

    def __getitem__(self, index):               # m[0, 2]
        return self._m[index]

    def __array__(self, dtype=None, copy=None): # np.asarray(m)
        return np.array(self._m, dtype=dtype, copy=copy)

    def inverse(self):
        return Mat3(np.linalg.inv(self._m))

    def __repr__(self):
        return f"Mat3({self._m.tolist()})"
# class Mat3:
#     def __init__(self, values=None):
#         self.m = values if values is not None else [
#             1, 0, 0,
#             0, 1, 0,
#             0, 0, 1
#         ]

#     @staticmethod
#     def Identity():
#         return Mat3()

#     @staticmethod
#     def Translation(p: Vec2):
#         return Mat3([
#             1, 0, p.x,
#             0, 1, p.y,
#             0, 0, 1
#         ])
#     @staticmethod
#     def Rotation(angle: float):
#         c = math.cos(angle)
#         s = math.sin(angle)

#         return Mat3([
#             c, -s, 0,
#             s,  c, 0,
#             0,  0, 1
#         ])

#     @staticmethod
#     def Scale(s: Vec2):
#         return Mat3([
#             s.x, 0,   0,
#             0,   s.y, 0,
#             0,   0,   1
#         ])
        
#     @overload
#     def __mul__(self, other: "Mat3") -> "Mat3": ...
#     @overload
#     def __mul__(self, other: Vec2) -> Vec2: ...
#     def __mul__(self, other):
#         a = self.m

#         if isinstance(other, Mat3):
#             b = other.m
#             out = [0] * 9

#             for row in range(3):
#                 for col in range(3):
#                     out[row * 3 + col] = sum(
#                         a[row * 3 + k] * b[k * 3 + col]
#                         for k in range(3)
#                     )

#             return Mat3(out)

#         if isinstance(other, Vec2):
#             return Vec2(
#                 a[0] * other.x + a[1] * other.y + a[2],
#                 a[3] * other.x + a[4] * other.y + a[5]
#             )

#         raise NotImplementedError()

@dataclass
class Transform2D:
    position:Vec2
    rotation:float
    scale:Vec2

    @staticmethod
    def Identity():
        return Transform2D(Vec2.Zero(), 0, Vec2.One())

    # def get_matrix(self):
    #     return (
    #         Mat3.Translation(self.position) *
    #         Mat3.Rotation(self.rotation) *
    #         Mat3.Scale(self.scale)
    #     )
    def __mul__(self, child:Any) -> 'Transform2D':
        if isinstance(child, Transform2D):
            # return Transform2D(
            #     position=self.apply(child.position),
            #     rotation=self.rotation + child.rotation,
            #     scale=Vec2(self.scale.x * child.scale.x, self.scale.y * child.scale.y),
            # )
            return Transform2D(
                position=self.apply(child.position),
                rotation=self.rotation + child.rotation,
                scale=self.scale * child.scale
            )
        else:
            raise NotImplementedError()
    
    # @staticmethod
    # def from_matrix(m: Mat3):
    #     a = m.m

    #     position = Vec2(a[2], a[5])

    #     sx = math.sqrt(a[0]**2 + a[3]**2)
    #     sy = math.sqrt(a[1]**2 + a[4]**2)

    #     rotation = math.atan2(a[3], a[0])

    #     if a[0] * a[4] - a[1] * a[3] < 0:
    #         sy = -sy

    #     return Transform2D(position, -rotation, Vec2(sx, sy))
    
    def apply(self, p: Vec2) -> Vec2:
        p = Vec2(p.x * self.scale.x, p.y * self.scale.y)         # scale
        p = p.rotate(-self.rotation)                             # rotate
        return p + self.position          

    def apply_to_list(self, points: list[Vec2]) -> list[Vec2]:
        t = self
        out = []
        for p in points:
            p = Vec2(p.x * t.scale.x, p.y * t.scale.y)  # scale (per axis)
            p = p.rotate(-t.rotation)                    # rotate (minus: screen y points down)
            out.append(p + t.position)                   # translate
        return out
    
    
@dataclass
class Rect:
    position:Vec2
    size:Vec2
    
    def center(self):
        return Vec2(self.position.x + self.size.x//2, self.position.y + self.size.y//2)

    def getvertices(self):
        v0 = self.position.clone()
        v1 = Vec2(self.position.x + self.size.x, self.position.y)
        v2 = Vec2(self.position.x + self.size.x, self.position.y + self.size.y)
        v3 = Vec2(self.position.x, self.position.y + self.size.y)
        return [v0, v1, v2, v3]
    
    def torect_pygame(self):
        return pygame.Rect(self.position.x, self.position.y, self.size.x, self.size.y)

    
    def is_intersecting(self, rect:'Rect'):
        return (
            self.position.x < rect.position.x + rect.size.x and
            self.position.x + self.size.x > rect.position.x and
            self.position.y < rect.position.y + rect.size.y and
            self.position.y + self.size.y > rect.position.y
        )
    
    def transform_mat3(self, mat:Mat3)->Rect:
        verts = self.getvertices()

        tpoints = [mat @ p for p in verts]
        e_orect = Rect.from_outbound(tpoints)
        return e_orect

    @staticmethod
    def from_outbound(points:list[Vec2])->Rect:
        if len(points) == 0: 
            raise ValueError("length of points == 0")

        x,y = points[0]
        left,right, top,bot = x,x, y,y 
        for p in points[1:]:
            if p.x > right: 
                right = p.x
            elif p.x < left: 
                left = p.x
            
            if p.y > top: 
                top = p.y
            elif p.y < bot: 
                bot = p.y

        return Rect(Vec2(left, bot), Vec2(right - left, top - bot))
        
    def is_point_inside(self, point:Vec2):
        if point.x < self.position.x or point.x > self.position.x + self.size.x:
            return False

        if point.y < self.position.y or point.y > self.position.y + self.size.y:
            return False

        return True

def is_convex(points: list[Vec2]) -> bool:
    n = len(points)
    if n < 3:
        return False

    total = 0.0
    limit = 2 * math.pi + 1e-9          # small tolerance for float error
    for i in range(n):
        a, b, c = points[i], points[(i + 1) % n], points[(i + 2) % n]
        e1, e2 = b - a, c - b
        cross = e1.x * e2.y - e1.y * e2.x
        dot = e1.x * e2.x + e1.y * e2.y

        total += abs(math.atan2(cross, dot))
        if total > limit:
            return False                # turned more than one full circle

    return math.isclose(total, 2 * math.pi, rel_tol=1e-6)

@dataclass
class DeltaTimer:
    name:str
    def __init__(self):
        self.v_start = 0
        pass

    def start(self):
        self.v_start = time.perf_counter()

    def end(self):
        end = time.perf_counter()
        self.value = end - self.v_start

    def __str__(self):
        return f"{self.name}: {self.value}"

@dataclass
class CacheTransform2D:
    transform:Transform2D = field(default_factory=Transform2D.Identity)
    def __init__(self):
        self.transform_updated:bool = False
        self.tmat:Mat3

    def refresh(self):
        self.transform_updated:bool = False
        
    def get_matrix(self):
        if self.transform_updated == False:
            self.transform_updated = True
            t = self.transform
            self.tmat = Mat3.trs(t.position, t.rotation, t.scale)

        return self.tmat