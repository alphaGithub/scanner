import math
from luma.core.interface.serial import i2c
from luma.oled.device import sh1106
from luma.core.render import canvas


class DisplayManager:
    def __init__(self, display):
        self.display = display

    def show(self, distances):
        self.display.show(0, 180, distances)


class OLEDDisplay:
    MAX_DIST = 51   # cm; objects at/beyond this sit on the outer ring
    RINGS = 3        # number of reference range rings (radar grid)

    def __init__(self):
        print("[msg] >>> init OLED Display ...")
        serial = i2c(port=1, address=0x3C)
        self.device = sh1106(serial)

    def _polar(self, cx, cy, radius, angle):
        """Map a sweep angle (0..180) + radius onto screen x,y of the top semicircle."""
        # 0 deg -> right edge, 90 -> straight up, 180 -> left edge
        theta = math.radians(angle)
        x = cx + radius * math.cos(theta)
        y = cy - radius * math.sin(theta)
        return x, y

    def show(self, startAngle, endAngle, distances):
        w = self.device.width
        h = self.device.height
        cx = w // 2
        cy = h - 1                 # origin at bottom-center
        R = min(cx, cy)            # outer radius of the radar

        with canvas(self.device) as draw:
            # reference range rings (arcs across the top semicircle)
            for i in range(1, self.RINGS + 1):
                rr = R * i / self.RINGS
                draw.arc((cx - rr, cy - rr, cx + rr, cy + rr), 180, 360, fill="white")

            # baseline (the 0deg <-> 180deg edge)
            draw.line((cx - R, cy, cx + R, cy), fill="white")

            # object returns: a blip at the polar position of each reading
            for angle in range(startAngle, endAngle + 1):
                d = distances[angle]
                if d is None or d < 0:
                    continue  # out of range -> nothing drawn (black)

                dd = min(d, self.MAX_DIST)
                r = dd * R / self.MAX_DIST
                x, y = self._polar(cx, cy, r, angle)
                # lit radial line from the origin out to the object distance
                draw.line((cx, cy, x, y), fill="white")
