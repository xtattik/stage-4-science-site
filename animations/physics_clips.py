"""Manim clips for the Stage 4 Physics pages (videos live in docs/videos/physics/).

Render:  manim -qh physics_clips.py NetForce
"""
from chemistry_clips import *

LEFTWARD, RIGHTWARD = "#c62828", "#1565c0"


class NetForce(Clip):
    """Two pushes of 40 N and 30 N, friction of 20 N: line the arrows up and take one side from the other."""

    N = 0.055                                       # length of 1 newton

    def arrow(self, x, y, newtons, col):
        return Arrow([x, y, 0], [x + newtons * self.N, y, 0], buff=0, color=col, stroke_width=10, tip_length=min(0.28, abs(newtons) * self.N * 0.45),
                     max_stroke_width_to_length_ratio=100, max_tip_length_to_length_ratio=1)

    def tag(self, s, arrow, col, side=UP):
        return words(s, 28, col, BOLD).next_to(arrow, side, 0.1).shift(0.15 * LEFT if col == RIGHTWARD else ORIGIN)

    def cart(self):
        body = RoundedRectangle(width=2.2, height=1.0, corner_radius=0.12, color=INK, fill_color="#fde68a", fill_opacity=1)
        wheels = VGroup(*[VGroup(Circle(0.2, color=INK, fill_color="#9ca3af", fill_opacity=1),
                                 Line(ORIGIN, 0.2 * UP, color=INK)).move_to(body.get_bottom() + dx * RIGHT + 0.2 * DOWN)
                          for dx in (-0.65, 0.65)])
        return VGroup(body, wheels)

    def roll(self, cart, ground, speed, accel, seconds):
        """Keep the cart in the middle and slide the ground marks under it. speed and accel in units per second."""
        t = ValueTracker(0)
        start = self.dist
        def move(g):
            d = start + speed * t.get_value() + 0.5 * accel * t.get_value() ** 2
            for i, m in enumerate(g):
                m.set_x((i * 1.2 - d) % 13.2 - 6.6)
        def spin(c, dt):
            v = speed + accel * t.get_value()
            for w in c[1]:
                w.rotate(-v * dt / 0.2, about_point=w[0].get_center())
        ground.add_updater(move)
        cart.add_updater(spin)
        self.play(t.animate.set_value(seconds), run_time=seconds, rate_func=linear)
        ground.clear_updaters()
        cart.clear_updaters()
        self.dist = start + speed * seconds + 0.5 * accel * seconds ** 2

    def construct(self):
        self.dist = 0.0
        self.ask("Two friends push a trolley right, with 40 N and 30 N.", "Friction is 20 N. Net force?")
        floor = -1.0
        cart = self.cart().move_to([0, floor + 0.7, 0])
        cart.shift((floor - cart.get_bottom()[1]) * UP)
        line = Line([-7.2, floor - 0.04, 0], [7.2, floor - 0.04, 0], color="#6b7280", stroke_width=6)
        ground = VGroup(*[Line([0, floor - 0.07, 0], [-0.3, floor - 0.35, 0], color="#9ca3af", stroke_width=4).set_x(i * 1.2 - 6.6) for i in range(11)])
        y = cart[0].get_y()
        edge = cart[0].get_left()[0]
        a40 = self.arrow(edge - 40 * self.N, y + 0.25, 40, RIGHTWARD)
        a30 = self.arrow(edge - 30 * self.N, y - 0.25, 30, RIGHTWARD)
        f20 = self.arrow(1.1 + 20 * self.N, floor + 0.12, -20, LEFTWARD)
        l40, l30 = self.tag("40 N", a40, RIGHTWARD), self.tag("30 N", a30, RIGHTWARD, DOWN)
        l20 = self.tag("20 N friction", f20, LEFTWARD)
        l20.shift(0.95 * RIGHT)
        self.say("Draw each force as an arrow", 0, FadeIn(cart), Create(line), FadeIn(ground))
        self.play(GrowArrow(a40), FadeIn(l40), GrowArrow(a30), FadeIn(l30), run_time=1.0)
        self.wait(0.8)
        self.play(GrowArrow(f20), FadeIn(l20), run_time=1.0)
        self.say("A longer arrow means a bigger force", 2.4)

        # Line up the arrows: same direction adds, opposite direction takes away
        x0, ya, yb = -2.0, -2.0, -2.75
        b40 = self.arrow(x0, ya, 40, RIGHTWARD)
        b30 = self.arrow(x0 + 40 * self.N, ya, 30, RIGHTWARD)
        self.say("Same direction: join them end to end and add")
        self.play(TransformFromCopy(a40, b40), TransformFromCopy(a30, b30), run_time=1.5)
        right = words("40 + 30 = 70 N right", 30, RIGHTWARD, BOLD).next_to(b30, RIGHT, 0.4)
        self.play(FadeIn(right), run_time=0.6)
        self.wait(1.6)
        b20 = self.arrow(x0 + 70 * self.N, yb, -20, LEFTWARD)
        self.say("Opposite direction: it points back the other way")
        self.play(TransformFromCopy(f20, b20), run_time=1.4)
        left = words("20 N left", 30, LEFTWARD, BOLD).next_to(b20, RIGHT, 0.4)
        self.play(FadeIn(left), run_time=0.6)
        self.wait(1.4)
        cancel = VGroup(*[DashedLine([x0 + n * self.N, ya, 0], [x0 + n * self.N, yb, 0], color=INK, stroke_width=3) for n in (50, 70)])
        self.say("20 N of the push is cancelled out by friction", 0, Create(cancel))
        self.wait(2.0)
        net = self.arrow(x0, -3.5, 50, "#7b1fa2")
        ans = words("70 − 20 = 50 N right", 30, "#7b1fa2", BOLD).next_to(net, RIGHT, 0.4)
        self.say("What's left over is the net force", 0, TransformFromCopy(VGroup(b40, b30), net))
        self.play(FadeIn(ans), run_time=0.7)
        self.wait(2.0)

        # What it does to the motion
        work = VGroup(b40, b30, b20, cancel, right, left, net, ans)
        self.play(FadeOut(work), run_time=0.6)
        result = lambda s: words(s, 40, "#7b1fa2", BOLD).move_to([0, -2.4, 0])
        r = result("Net force: 50 N right")
        self.say("The net force is forwards, so the trolley speeds up", 0, FadeIn(r))
        self.roll(cart, ground, 0, 1.2, 4)

        def change(*pairs):
            self.play(*[Transform(a, b) for a, b in pairs], run_time=1.0)

        self.say("Now the friends push less: 12 N and 8 N")
        change((a40, self.arrow(edge - 12 * self.N, y + 0.25, 12, RIGHTWARD)),
               (a30, self.arrow(edge - 8 * self.N, y - 0.25, 8, RIGHTWARD)))
        change((l40, self.tag("12 N", a40, RIGHTWARD)), (l30, self.tag("8 N", a30, RIGHTWARD, DOWN)),
               (r, result("12 + 8 − 20 = 0 N")))
        self.say("Balanced: it keeps moving at a steady speed")
        self.roll(cart, ground, 4.8, 0, 3.5)

        self.say("Now they stop pushing. Only friction is left")
        self.play(FadeOut(a40, a30, l40, l30), Transform(r, result("Net force: 20 N left")), run_time=1.0)
        self.say("The net force is backwards, so it slows down")
        self.roll(cart, ground, 4.8, -1.2, 4)
        self.play(FadeOut(f20, l20), Transform(r, result("Stopped: no net force, so it stays still")), run_time=1.0)
        self.wait(2.0)
        self.say("Net force: add one way, take away the other", 3.4)
