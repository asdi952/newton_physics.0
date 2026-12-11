import asyncio
from collections.abc import Sequence
from dataclasses import dataclass, field
import math
import time
import pygame

from app import App, Window
from camera import Camera, move_camera, zoom_camera
import debug_print
from entity import Entity
from physics import Rigidbody
from primitives import Transform2D, Vec2, Vec3
from render import Mesh, MeshRender



@dataclass
class Polygon(MeshRender):
    color: Vec3 = field(default_factory=lambda: Vec3(255, 0, 0))

    def render(self, surf: pygame.Surface, points: Sequence[tuple[float, float]]) -> None:
        r, g, b = (int(c) for c in self.color.as_tuple())
        pygame.draw.polygon(surf, (r, g, b), points)


win = Window(Vec2(700,900))
app = App(win)

font = pygame.font.SysFont("arial", 16)

m0 = Mesh([Vec2(-1,-1), Vec2(1,-1), Vec2(1,1), Vec2(-1,1)]).scale(0.6)
ent0 = Entity().add_component(Polygon(m0,Vec3(30,255,0)))
app.engine.store.add_entity(ent0)



for i in range(100):
    platform_mesh = Mesh([Vec2(-4,.5), Vec2(4,.5), Vec2(4,-.5), Vec2(-4,-0.5)])
    platform_ent = Entity(Vec2(((i%2)*2 -1)*3, -4 - i*1.1),0).add_component(Polygon(platform_mesh, Vec3.from_random(0, 255))).add_component(Rigidbody(platform_mesh, 1))
    app.engine.store.add_entity(platform_ent)

m1 = Mesh([Vec2(0,-1), Vec2(1,1), Vec2(-1,1)]).scale(1)
ent1 = Entity(Vec2(2, 4),0).add_component(Polygon(m1,Vec3(255,0,0))).add_component(Rigidbody(m1,1).add_gravity())
app.engine.store.add_entity(ent1)

cam = Camera(Vec2.Zero(), win.get_asp_size(10))


ang = 0
def process():
    if app.inputs.keyboard.just_pressed(pygame.K_SPACE):
        cam.position = Vec2.Zero()

    global ang
    ang += math.pi * app.rsc.ftime.dtime
    ent0.position = Vec2(math.cos(ang), math.sin(ang)) * 1.5  


cam.zoom = 0.1

async def main():
    frame_compl_rat = 0.0
    while app.running == True:
        app.process_begin_frame()
        if app.inputs.keyboard.isdown(pygame.K_ESCAPE) or app.inputs.others.get(pygame.QUIT):
            app.running = False

        app.engine.physics.update()
        # ents = app.engine.physics.mouseover()

        process()
        move_camera(app, cam, 2)
        zoom_camera(app, cam)

        # cam.position = ent1.position

        win.surface.fill((30,)*3)

        r_ents = app.engine.render.update(cam, win)

        text = font.render(f"render count: {len(r_ents)}", True, (150,)*3)   # (text, antialias, color)
        win.surface.blit(text, (20, 20))
        text = font.render(f"frame_compl_rat: {frame_compl_rat:.2f}", True, (150,)*3)   # (text, antialias, color)
        win.surface.blit(text, (20, 40))

        
        frame_compl_rat = (time.perf_counter() - app.rsc.ftime.ctime) / (1/60)
        pygame.display.flip()
        await asyncio.sleep(0)

asyncio.run(main())

