"""Ep2 thumbnail, drawn with the same code engine as the episode (1280x720)."""
import math, sys, cairo
import toon as T
from toon import rgb, robot, human, dog, text
import sets as S
W, H = 1280, 720
sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf)
c.scale(W / 1920, H / 1080)
S.burst(c, rgb('ffd23a'), rgb('ffbf1f'), 0.4, 700, 620, 20)
# right: gift + puppy popping out, Lily crying happy
S.gift(c, 1520, 1080, 1.35, 0.45)
dog(c, 1530, 800, 440, dict(t=0.1, tongue=1))
for i, (x, y, r) in enumerate([(1250, 520, 0.2), (1770, 470, -0.2), (1830, 760, 0.1)]):
    c.new_path(); T.heart_path(c, x, y, 34); c.set_source_rgb(1, 0.3, 0.5); c.fill_preserve(); T.outline(c, 5)
# left: big shocked robot, hand over mouth, sweat
robot(c, 560, 1160, 1020, dict(heart=rgb('7d7bff'), eye=1.45, mouth='O', armR=(120, 35), armL=(120, 35), sweat=0.35, tilt=-7, blush=1))
# headline
c.save(); c.translate(1380, 190); c.rotate(-0.06)
text(c, 'OOPS...', 0, -40, 150, rgb('ffffff'))
text(c, 'THE SECRET!', 0, 110, 150, rgb('ff3d5a'))
c.restore()
sf.write_to_png(sys.argv[1])
