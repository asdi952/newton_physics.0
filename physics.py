from __future__ import annotations
from dataclasses import dataclass
import typing

import numpy as np   # first line of the file

from entity import Entity, EntityComponent
from primitives import Mat3, Rect, Vec2, is_convex
from render import Mesh
if typing.TYPE_CHECKING:
    from engine import EngineSystem




def polygon_properties(points: list[Vec2], density: float):
    if len(points) < 3:
        raise ValueError("A polygon needs at least 3 points")

    area = 0.0
    cmass = Vec2.Zero()
    angmass0 = 0.0

    lpoint = points[-1]
    isconvex = is_convex(points)

    for point in points:
        shoelace = lpoint.x * point.y - point.x * lpoint.y


        area += shoelace
        cmass += Vec2(
            (lpoint.x + point.x) * shoelace,
            (lpoint.y + point.y) * shoelace,
        )
        angmass0 += shoelace * (
            lpoint.x**2 + lpoint.x * point.x + point.x**2
            + lpoint.y**2 + lpoint.y * point.y + point.y**2
        )
        lpoint = point

    area /= 2
    if abs(area) < 1e-12:
        raise ValueError("Degenerate polygon (zero area)")

    cmass = cmass * (1 / (6 * area))
    angmass0 *= density / 12
    if area < 0:                          # clockwise winding: flip to positive
        area = -area
        angmass0 = -angmass0
        
    mass = area * density
    angmass = angmass0 - mass * (cmass.x**2 + cmass.y**2)

    return area, cmass, mass, angmass, isconvex

class Fastener:
    pass

class PinJoin:
    pass

ConstrainTypes = Fastener|PinJoin

@dataclass
class Rigidbody(EntityComponent):
    local_mesh:Mesh
    density:float
    def __post_init__(self):
        super().__post_init__()
        self.area, self.cmass, self.mass, self.angmass, self.isconvex = polygon_properties(self.local_mesh.points, self.density)

        self.velocity = Vec2.Zero()
        self.acceleration = Vec2.Zero()

        self.angvelocity = 0.0
        self.angacceleration = 0.0

    @property
    def position(self): return self.entity.position
    @position.setter
    def position(self, pos:Vec2):self.entity.position = pos
    @property
    def angposition(self): return self.entity.rotation
    @angposition.setter
    def angposition(self, rot:float):self.entity.rotation = rot


    def get_local_tmat(self):
        return (Mat3.translation(self.position) @ 
                Mat3.rotation(self.angposition) @ 
                Mat3.translation(-self.cmass))


    def add_gravity(self):
        self.acceleration += Vec2(0, -9.8)
        return self
    
    def add_constrain(self, c:ConstrainTypes):
        # if isinstance(c, PinJoin):
        pass


def check_aabb_collsions(rbodies:list[Rigidbody], wrects:list[Rect])->list[tuple[int, int]]:
    n = len(rbodies)

    collisions:list[tuple[int,int]] = []
    for i in range(n):
        i_rbody = rbodies[i]
        if i_rbody.enable == False:
            continue

        i_rect = wrects[i]
        
        for k in range(i+1, n):
            k_rbody = rbodies[k]
            if k_rbody.enable == False:
                continue
            k_rect = wrects[k]

            if i_rect.is_intersecting(k_rect):
                collisions.append((i,k))
    return collisions

@dataclass
class SatCollResult:
    normal:Vec2
    min_depth:float          
    cvertex_index:int
    axis_mesh:int

def check_sat_collision(r0mesh: Mesh, cm0: Vec2, r1mesh: Mesh, cm1: Vec2) -> SatCollResult | None:
    best: SatCollResult | None = None

    for axis_mesh, axis_p, acm, points in (
        (0, r0mesh.points, cm0, r1mesh.points),
        (1, r1mesh.points, cm1, r0mesh.points),
    ):
        n = len(axis_p)
        for i in range(n):
            p0 = axis_p[i]
            axis = (axis_p[(i + 1) % n] - p0).perpendicular().normalize()

            # make the axis point OUTWARD from the owner of this edge
            if axis.dot(p0 - acm) < 0:
                axis = -axis

            front = axis.dot(p0)

            projs = [axis.dot(p) for p in points]
            cvertex_index = min(range(len(projs)), key=projs.__getitem__)
            depth = front - projs[cvertex_index]
            if depth <= 0:
                return None  # separating axis found, no collision

            if best is None or depth < best.min_depth:
                # normal must point from r0 to r1
                normal = axis if axis_mesh == 0 else -axis
                best = SatCollResult(normal, depth, cvertex_index, axis_mesh)

    return best


def resolve_collision(a: Rigidbody, b: Rigidbody, normal: Vec2, contact: Vec2,
                      cm_a: Vec2, cm_b: Vec2, e: float) -> None:
    # normal: unit vector pointing from a to b
    ra = contact - cm_a
    rb = contact - cm_b

    va = a.velocity + ra.perpendicular() * a.angvelocity
    vb = b.velocity + rb.perpendicular() * b.angvelocity
    vel_along_normal = (vb - va).dot(normal)
    if vel_along_normal > 0:
        return  

    ra_n = Vec2.cross(ra, normal)
    rb_n = Vec2.cross(rb, normal)
    inv_mass_sum = (1 / a.mass + 1 / b.mass
                    + ra_n * ra_n / a.angmass
                    + rb_n * rb_n / b.angmass)

    j = -(1 + e) * vel_along_normal / inv_mass_sum
    impulse = normal * j

    a.velocity -= impulse / a.mass
    b.velocity += impulse / b.mass
    a.angvelocity -= Vec2.cross(ra, impulse) / a.angmass
    b.angvelocity += Vec2.cross(rb, impulse) / b.angmass


@dataclass
class PhysicSystem:
    engine: EngineSystem
    def __post_init__(self):
        pass

    def update(self):
        dtime = self.engine.app.rsc.ftime.dtime
        rbs = self.engine.store.get_enabled(Rigidbody)

        for rbody in rbs:
            # velocity first, then position (semi-implicit Euler, more stable)
            rbody.velocity += rbody.acceleration * dtime
            rbody.position += rbody.velocity * dtime

            rbody.angvelocity += rbody.angacceleration * dtime
            rbody.angposition += rbody.angvelocity * dtime

            # rbody.entity.local_tmat = rbody.get_local_tmat()

        tmats = [r.get_local_tmat() for r in  rbs]
        wrects = [r.local_mesh.get_rect().transform_mat3(tmats[i]) for i,r in enumerate(rbs)]

        aabb_colls_ii = check_aabb_collsions(rbs, wrects)
        aabb_colls_unique = sorted({i for pair in aabb_colls_ii for i in pair})
        wmesh = [[tmats[i] @ p for p in rbs[i].local_mesh.points] for i in aabb_colls_unique]
        cms = [tmats[i] @ rbs[i].cmass for i in aabb_colls_unique]
        aabb_dl = [0]*len(rbs)
        for i,c in enumerate(aabb_colls_unique): aabb_dl[c] = i


        for i0, i1 in aabb_colls_ii:
            r0 = rbs[i0]
            r1 = rbs[i1]
            ii0 = aabb_dl[i0]
            ii1 = aabb_dl[i1]

            result = check_sat_collision(Mesh(wmesh[ii0]), cms[ii0], Mesh(wmesh[ii1]), cms[ii1])
            if result is None:
                continue

            if result.axis_mesh == 0:
                contact = wmesh[ii1][result.cvertex_index]
            else:
                contact = wmesh[ii0][result.cvertex_index]

            # push the bodies apart so they don't stay overlapped
            total = r0.mass + r1.mass
            r0.position -= result.normal * (result.min_depth * r1.mass / total)
            r1.position += result.normal * (result.min_depth * r0.mass / total)

            
            tmats[i0] = r0.get_local_tmat()
            tmats[i1] = r1.get_local_tmat()
            wrects[i0] = rbs[i0].local_mesh.get_rect().transform_mat3(tmats[i0])
            wrects[i1] = rbs[i1].local_mesh.get_rect().transform_mat3(tmats[i1]) #for render 
            resolve_collision(r0, r1, result.normal, contact, cms[ii0], cms[ii1], 1.2)

        #update the global tmats with this local
        for i,r in enumerate(rbs):
            self.engine.store.tmats[r.entity.storeid] =  tmats[i]
            self.engine.store.wrects[r.entity.storeid] =  wrects[i]

