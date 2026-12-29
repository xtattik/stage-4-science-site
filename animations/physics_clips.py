"""Manim clips for the Stage 4 Physics pages (videos live in docs/videos/physics/).

Render:  manim -qh physics_clips.py NetForce MechanicalAdvantage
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


PUSH, LOAD, MA = "#1565c0", "#c62828", "#7b1fa2"


class MechanicalAdvantage(Clip):
    """A crowbar lifts a 600 N rock with a 200 N push: 3 times the force, 3 times the distance."""

    F = np.array([-2.7, -1.6, 0])                   # top of the fulcrum
    IN, OUT = 1.6, 4.8                              # load arm and effort arm: 1 to 3

    def end(self, along, deg):
        return self.F + along * np.array([np.cos(deg * DEGREES), np.sin(deg * DEGREES), 0])

    def arrow(self, tip, newtons, col):
        return Arrow(tip + newtons * 0.0032 * UP, tip, buff=0, color=col, stroke_width=10, tip_length=0.26,
                     max_stroke_width_to_length_ratio=100, max_tip_length_to_length_ratio=1)

    def construct(self):
        self.ask("A crowbar lifts a 600 N rock. You push with only 200 N.", "Mechanical advantage?")
        th = ValueTracker(12.0)
        deg = th.get_value
        up = 0.09 * UP
        bar = always_redraw(lambda: Line(self.end(-self.IN - 0.25, deg()), self.end(self.OUT, deg()), color="#374151", stroke_width=14))
        stone = [(-0.7, 0), (-0.58, 0.55), (-0.1, 0.82), (0.45, 0.68), (0.68, 0.2), (0.5, 0)]
        rock = always_redraw(lambda: Polygon(*[self.end(-self.IN, deg()) + up + np.array([x, y, 0]) for x, y in stone],
                             color="#44403c", stroke_width=4, fill_color="#a8a29e", fill_opacity=1))
        pivot = Polygon(self.F + 0.09 * DOWN, self.F + [-0.45, -0.8, 0], self.F + [0.45, -0.8, 0], color=INK, fill_color="#9ca3af", fill_opacity=1)
        ground = Line([-6.6, self.F[1] - 0.82, 0], [6.6, self.F[1] - 0.82, 0], color="#6b7280", stroke_width=5)
        fname = words("fulcrum", 26).next_to(pivot, DOWN, 0.2)

        rock_pt = lambda: self.end(-self.IN, deg()) + up + 0.82 * UP
        hand_pt = lambda: self.end(self.OUT - 0.1, deg()) + up
        big = always_redraw(lambda: self.arrow(rock_pt(), 600, LOAD))
        small = always_redraw(lambda: self.arrow(hand_pt(), 200, PUSH))
        big_tag = words("load 600 N", 30, LOAD, BOLD).add_updater(lambda m: m.next_to(big, LEFT, 0.2))
        small_tag = words("effort 200 N", 30, PUSH, BOLD).add_updater(lambda m: m.next_to(small, LEFT, 0.2))

        self.say("A crowbar is a lever that turns on a fulcrum", 0, FadeIn(bar), FadeIn(pivot), Create(ground), FadeIn(fname))
        self.wait(1.4)
        self.say("The load is what you want to lift: the 600 N rock", 0, FadeIn(rock))
        self.play(FadeIn(big), FadeIn(big_tag), run_time=0.8)
        self.wait(1.4)
        self.say("The effort is your push: 200 N", 0, FadeIn(small), FadeIn(small_tag))
        self.wait(2.0)

        # How many pushes make one load
        unit = 0.0032 * 200
        base = np.array([1.2, -0.4, 0])
        piece = lambda x, col: Rectangle(width=0.5, height=unit - 0.04, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x, base[1] + unit / 2, 0])
        load_stack = VGroup(*[piece(3.4, LOAD).shift(i * unit * UP) for i in range(3)])
        effort_stack = VGroup(*[piece(5.2, PUSH).shift(i * unit * UP) for i in range(3)])
        t1 = words("600 N", 28, LOAD, BOLD).next_to(load_stack, UP, 0.15)
        t2 = words("200 N", 28, PUSH, BOLD).next_to(effort_stack[0], UP, 0.15)
        self.say("How many of your pushes make up the load?", 0, FadeIn(load_stack), FadeIn(t1))
        self.play(FadeIn(effort_stack[0]), FadeIn(t2), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(t2), TransformFromCopy(effort_stack[0], effort_stack[1]), run_time=0.9)
        self.play(TransformFromCopy(effort_stack[1], effort_stack[2]), run_time=0.9)
        three = words("3 × 200 N", 28, PUSH, BOLD).next_to(effort_stack, UP, 0.15)
        self.play(FadeIn(three), run_time=0.6)
        self.wait(1.6)
        stacks = VGroup(load_stack, effort_stack, t1, three)

        eq = MathTex(r"\text{mechanical advantage}", "=", r"\text{load}", r"\div", r"\text{effort}", font_size=46).move_to([1.4, 1.4, 0])
        eq[0].set_color(MA)
        eq[2].set_color(LOAD)
        eq[4].set_color(PUSH)
        put = MathTex("=", "600", r"\div", "200", "=", "3", font_size=54).move_to([2.2, 0.55, 0])
        put[1].set_color(LOAD)
        put[3].set_color(PUSH)
        put[5].set_color(MA)
        self.say("That is the mechanical advantage", 0, FadeOut(stacks), FadeIn(eq))
        self.wait(1.2)
        self.play(FadeIn(put[0]), FadeIn(put[2]), TransformFromCopy(big_tag, put[1]), TransformFromCopy(small_tag, put[3]), run_time=1.2)
        self.play(FadeIn(put[4:]), run_time=0.6)
        self.play(Circumscribe(put[5], color=MA, buff=0.12), run_time=1.2)
        self.say("The crowbar makes your push 3 times as strong", 2.8)

        # The price: distance
        self.say("But watch how far each end moves")
        a, b = self.end(-self.IN, 12), self.end(-self.IN, -2)
        c, d = self.end(self.OUT, 12), self.end(self.OUT, -2)
        ghost = DashedLine(self.end(-self.IN - 0.25, 12), c, color="#9ca3af", stroke_width=5)
        self.play(FadeIn(ghost), FadeOut(big, small, big_tag, small_tag, eq, put), run_time=0.8)
        self.play(th.animate.set_value(-2), run_time=2.8, rate_func=linear)
        self.wait(0.6)

        def measure(x, y1, y2, col, s):
            line = DoubleArrow([x, y1, 0], [x, y2, 0], buff=0, color=col, stroke_width=6, tip_length=0.16,
                               max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=100)
            return VGroup(line, words(s, 30, col, BOLD).next_to(line, RIGHT, 0.15))

        low = measure(-5.1, a[1], b[1], LOAD, "")
        low_tag = words("10 cm", 30, LOAD, BOLD).next_to(low[0], LEFT, 0.15)
        high = measure(c[0] + 0.3, d[1], c[1], PUSH, "30 cm")
        marks = VGroup(*[DashedLine([x1, y, 0], [x2, y, 0], color=col, stroke_width=2.5) for x1, x2, y, col in
                         ((-5.1, a[0], a[1], LOAD), (-5.1, b[0], b[1], LOAD), (c[0], c[0] + 0.3, c[1], PUSH), (d[0], d[0] + 0.3, d[1], PUSH))])
        self.say("The rock goes up 10 cm", 0, FadeIn(marks[:2]), FadeIn(low[0]), FadeIn(low_tag))
        self.wait(1.6)
        self.say("Your hands go down 30 cm, 3 times as far", 0, FadeIn(marks[2:]), FadeIn(high))
        self.wait(2.6)
        rows = VGroup(words("3 times the force on the rock", 34, MA, BOLD), words("3 times the distance for your hands", 34, MA, BOLD)).arrange(DOWN, buff=0.3).move_to([1.6, 0.8, 0])
        self.say("A lever trades distance for force", 0, FadeIn(rows))
        self.wait(3.4)
