"""Efectos pixelados de movimiento y de los ocho especiales."""

import math

import pyxel

from .components import Fighter, FighterState
from .sprites import draw_fighter_pose
from .systems.effects import fire_ring_radius


def _dot(x, y, color):
    pyxel.rect(round(x), round(y), 1, 1, color)


def _path(points, color):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        pyxel.line(round(x1), round(y1), round(x2), round(y2), color)


def _arc(x, y, rx, ry, start, end, color, step=12):
    angles = list(range(start, end, step)) + [end]
    _path([(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in angles], color)


def _spark(x, y, color, size=2, core=7):
    x, y = round(x), round(y)
    pyxel.line(x - size, y, x + size, y, color)
    pyxel.line(x, y - size, x, y + size, color)
    _dot(x, y, core)


def _noise(index, salt=0):
    """Variación estable para que las partículas no parpadeen al dibujar."""
    return ((index * 73 + salt * 37 + 19) ^ (index * 29 + salt * 11)) & 255


def _flame(x, y, size, phase):
    x, y, size = round(x), round(y), max(1, round(size))
    bend = -1 if phase % 2 else 1
    pyxel.tri(x-size,y,x-size,y-size,x+bend,y-2*size,8)
    pyxel.tri(x-size,y,x+bend,y-2*size,x+size,y,8)
    pyxel.tri(x-size,y,x+bend,y-size-1,x+size,y,9)
    pyxel.tri(x-size+1,y,x,y-size,x+size-1,y,10)
    _dot(x,y,10)


def _fire_ring(fighter, age):
    x, y = fighter.x, fighter.foot_y - 21
    radius = fire_ring_radius(fighter.spec.special_range, age)
    color = 10 if age < 15 else 9
    _arc(x,y,radius,radius*0.58,0,360,8,8)
    _arc(x,y,max(2,radius-3),max(2,radius*0.58-2),0,360,color,8)
    for angle in range(0, 360, 40):
        _arc(x,y,max(2,radius-1),max(2,radius*0.58-1),angle,angle+19,10,5)
    for i in range(18):
        angle = math.tau * i / 18 + age * 0.035
        px = x + radius * math.cos(angle)
        py = y + radius * 0.58 * math.sin(angle)
        if age < 19 and i % 2 == 0:
            _flame(px,py,2+(_noise(i,age//3)%3),i+age)
        else:
            _spark(px,py,9 if i%2 else 10,1,7)
    for i in range(10):
        angle = math.tau * _noise(i,2) / 256
        distance = radius + 3 + (_noise(i,3) % 8) * age / 24
        _dot(x + math.cos(angle)*distance, y + math.sin(angle)*distance*0.6 - age*0.3, 10 if i%2 else 8)


def _bounce(fighter, effect):
    x, y = fighter.x, fighter.foot_y
    for offset in (0, 5, 10):
        if effect.age >= offset:
            px = x - fighter.facing * (offset + 7)
            _arc(px,y-2-offset*0.2,5,2,0,360,10 if offset==0 else 11,45)
    for i in range(9):
        px = x - fighter.facing * (8 + _noise(i,1)%22)
        py = y - 3 - (_noise(i,2)%12) * (1 - (effect.age%9)/12)
        _dot(px,py,7 if i%3==0 else 11)
    if effect.age < 9:
        _arc(effect.x,effect.foot_y,9+effect.age,3,180,360,10,20)


def _shield(fighter, effect):
    x, y, direction = fighter.x, fighter.foot_y - 25, fighter.facing
    for inset, color in ((0,10),(3,7),(6,9)):
        points = []
        for dy in range(-23, 24, 3):
            bulge = math.sqrt(max(0, 1 - (dy/24)**2)) * (12-inset/2)
            points.append((x + direction*(13+bulge-inset), y+dy))
        _path(points,color)
    center = x + direction*21
    # Dos espirales forman los extremos del bigote del escudo.
    for side in (-1,1):
        points = [(center,y), (center+side*4,y-3), (center+side*8,y-2),
                  (center+side*10,y-4), (center+side*10,y-7), (center+side*8,y-8),
                  (center+side*7,y-6)]
        _path(points,10)
        _path([(a,b+1) for a,b in points[:-2]],7)
    for i in range(6):
        _spark(x+direction*(16+_noise(i,2)%15),y-20+_noise(i,effect.age//6)%41,10,1)


def _quake(fighter, effect):
    direction = effect.facing
    reach = min(fighter.spec.special_range, 12 * (effect.age + 1))
    x, y = effect.x, effect.foot_y + 1
    for layer, color in ((0,9),(3,10)):
        points = [(x,y-layer)]
        for distance in range(8, int(reach)+1, 8):
            rise = (3 + _noise(distance,layer)%5) * (1 if distance%16 else -1)
            points.append((x+direction*distance,y-layer-rise))
        _path(points,color)
    for i in range(14):
        distance = _noise(i,4) % max(1, int(reach))
        height = 3 + ((_noise(i,5)%12) * (1 - (effect.age%12)/14))
        px, py = x+direction*distance, y-height
        pyxel.rect(round(px),round(py),2,2,9 if i%2 else 4)
        _dot(px,py-1,10)


def _ghosts(fighter, effect):
    if effect.age > 17:
        return
    for index in range(3, 0, -1):
        fraction = index / 4
        x = round(fighter.x + (effect.x-fighter.x)*fraction)
        y = round(fighter.foot_y + (effect.foot_y-fighter.foot_y)*fraction)
        try:
            if hasattr(pyxel, "dither"):
                pyxel.dither(0.35 + (3-index)*0.12)
            for color in range(1,16):
                pyxel.pal(color, 5 if index==3 else 12 if index==2 else 6)
            draw_fighter_pose(fighter.spec,x,y,effect.facing,FighterState.WALK,index*3,shadow=False)
        finally:
            pyxel.pal()
            if hasattr(pyxel, "dither"):
                pyxel.dither(1.0)
    for i in range(12):
        f = _noise(i,3)/255
        px = effect.x + (fighter.x-effect.x)*f
        py = effect.foot_y - 12 - _noise(i,6)%35
        _spark(px,py,6 if i%2 else 12,1)


def _heart(x, y, color):
    _path([(x,y+3),(x-4,y-1),(x-4,y-3),(x-2,y-4),(x,y-2),(x+2,y-4),
           (x+4,y-3),(x+4,y-1),(x,y+3)],color)
    _dot(x-2,y-2,7)


def _embrace(fighter, effect):
    x, y = fighter.x, fighter.foot_y-22
    radius = 15 + min(12, effect.age)
    _arc(x,y,radius,20,20,155,14)
    _arc(x,y,radius,20,205,340,10)
    for side in (-1, 1):
        _path([(x+side*radius,y-6),(x+side*(radius+2),y+1),
               (x+side*(radius-2),y+8),(x+side*8,y+12),(x+side*3,y+10)],14)
        _spark(x+side*3,y+10,10,2)
    for i in range(7):
        angle = math.tau*i/7 + effect.age*0.045
        _heart(x + (radius+4)*math.cos(angle), y + 22*math.sin(angle), 14 if i%2 else 10)
    for i in range(8):
        _dot(x-18+_noise(i,2)%37,y+12-((effect.age+_noise(i,1))%36),7)


def _cast_flash(fighter, effect):
    x = fighter.x + fighter.facing*15
    y = fighter.foot_y-31
    color = 10 if fighter.spec.special_kind == "wave" else 12
    _spark(x,y,color,3)
    for i in range(5):
        _dot(x+fighter.facing*(_noise(i,2)%8),y-4+_noise(i,effect.age//3)%9,7)


def draw_effects(fighters: list[Fighter], foreground: bool) -> None:
    for fighter in fighters:
        if not foreground:
            state = fighter.animation.state
            if state == FighterState.WALK:
                direction = 1 if fighter.movement.x_velocity > 0 else -1
                for i in range(4):
                    x = fighter.x - direction*(8 + (_noise(i,2)+fighter.animation.frame)%13)
                    y = fighter.foot_y - 1 - (_noise(i,1)%4)
                    _dot(x,y,6 if i%2 else 5)
            elif state == FighterState.JUMP:
                for i in range(3):
                    _dot(fighter.x-fighter.facing*(4+i*3),fighter.foot_y+2+i*2,6)
        effect = fighter.combat.effect
        if not effect.active:
            continue
        kind = fighter.spec.special_kind
        if not foreground:
            if kind == "teleport":
                _ghosts(fighter,effect)
            elif kind == "quake":
                _quake(fighter,effect)
            elif kind == "dash":
                _bounce(fighter,effect)
        else:
            if kind == "fire_ring":
                _fire_ring(fighter,effect.age)
            elif kind == "counter" and fighter.combat.counter_timer > 0:
                _shield(fighter,effect)
            elif kind == "heal_burst":
                _embrace(fighter,effect)
            elif kind in ("wave", "bolt") and effect.age < 8:
                _cast_flash(fighter,effect)


def _champion_wave(projectile, direction, age):
    x, y = int(projectile.x), int(projectile.y)
    radius = 6 + min(9, age // 3)
    for inset, color in ((0,10),(2,9),(4,7)):
        points = []
        for dy in range(-radius, radius+1, 2):
            bulge = math.sqrt(max(0, 1-(dy/radius)**2))*radius*0.6
            points.append((x+direction*(bulge-inset),y+dy))
        _path(points,color)
    for i in range(8):
        px = x-direction*(4+_noise(i,2)%14)
        py = y-radius+_noise(i,3)%(radius*2+1)
        _spark(px,py,10,1)


def _blue_bolt(projectile, direction, age):
    x, y = int(projectile.x), int(projectile.y)
    points = []
    for i in range(9):
        px = x - direction*(i*3-5)
        py = y + (0 if i in (0,8) else (_noise(i,age//2)%9)-4)
        points.append((px,py))
    _path(points,5)
    _path([(px,py-1) for px,py in points],12)
    _path(points[:6],7)
    _spark(x,y,6,3)
    for i in range(5):
        _dot(x-direction*(7+_noise(i,1)%23),y-6+_noise(i,age//3)%13,12 if i%2 else 7)


def draw_projectiles(fighters: list[Fighter]) -> None:
    for fighter in fighters:
        projectile = fighter.combat.projectile
        if not projectile.active:
            continue
        direction = 1 if projectile.velocity_x > 0 else -1
        age = max(0, fighter.spec.special_life - projectile.life)
        if fighter.spec.special_kind == "bolt":
            _blue_bolt(projectile,direction,age)
        else:
            _champion_wave(projectile,direction,age)
