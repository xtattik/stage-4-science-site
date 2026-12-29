"""Manim clips for the Stage 4 Chemistry pages (physics_clips.py imports the helpers here) (videos live in docs/videos/).

Render:  manim -qh chemistry_clips.py Density Displacement InsideAtom

The look matches the Stage 5 clips (animations/chemistry_clips.py in stage-5-science-site).
"""
from manim import *

config.background_color = WHITE
INK = "#1f2937"
MASS, VOLUME, DENSITY = "#1565c0", "#2e7d32", "#7b1fa2"
MathTex.set_default(color=INK)


def words(s, size=30, color=INK, weight=NORMAL):
    # Draw at double size then shrink: small Pango text comes out with uneven gaps.
    return MarkupText(s, font="Lato", font_size=size * 2, color=color, weight=weight).scale(0.5)


class Clip(Scene):
    """A question across the top, with one caption at a time under it."""

    cap = None

    def ask(self, first, second="", hold=2.0):
        q = VGroup(*[words(s, 32) for s in (first, second) if s]).arrange(RIGHT, buff=0.18, aligned_edge=UP)
        q.scale(min(1, 13.2 / q.width)).move_to([0, 3.4, 0])
        rule = Line([-6.6, 2.95, 0], [6.6, 2.95, 0], color="#d1d5db", stroke_width=2)
        self.play(FadeIn(q), Create(rule), run_time=0.8)
        self.wait(hold)

    def say(self, s, hold=0.0, *anims, run_time=0.8):
        new = words(s, 34, weight=BOLD).move_to([0, 2.45, 0])
        if self.cap:
            self.play(FadeOut(self.cap), run_time=0.25)
        self.play(FadeIn(new), *anims, run_time=run_time)
        self.cap = new
        if hold:
            self.wait(hold)


class Density(Clip):
    """Cut a 60 g, 20 cm3 block into 1 cm3 cubes and share the mass between them."""

    S = 0.72                                        # side of a 1 cm cube
    NX, NY, NZ = 5, 2, 2                            # 5 long, 2 high, 2 deep = 20 cubes

    def box(self, w, h, d, at, seams=WHITE):
        """A box seen from the front and above, w x h x d cm, with its front bottom left corner at `at`."""
        s, o = self.S, np.array([*at, 0])
        x, y, z = w * s * RIGHT, h * s * UP, d * s * np.array([0.42, 0.3, 0])
        style = dict(stroke_color=seams, stroke_width=2.5, fill_opacity=1)
        return VGroup(Polygon(o + x, o + x + z, o + x + y + z, o + x + y, fill_color="#f59e0b", **style),
                      Polygon(o + y, o + x + y, o + x + y + z, o + y + z, fill_color="#fde3b0", **style),
                      Polygon(o, o + x, o + x + y, o + y, fill_color="#fbbf4d", **style))

    def corner(self, i, j, k, at, lift=0.0):
        """Where cube (i along, j up, k back) sits in the block whose corner is `at`."""
        s = self.S
        return (at[0] + i * s + k * s * 0.42, at[1] + j * (s + lift) + k * s * 0.3)

    def line(self, parts, y, size=56):
        m = MathTex(*[p for p, _ in parts], font_size=size)
        for piece, (_, col) in zip(m, parts):
            piece.set_color(col)
        return m.move_to([0, y, 0]).align_to([1.3, 0, 0], LEFT)

    def construct(self):
        self.ask("A block has a mass of 60 g and a volume of 20 cm³.", "What is its density?")
        at = (-5.2, -0.6)
        block = self.box(self.NX, self.NY, self.NZ, at)
        pan = VGroup(Line([-5.6, -0.68, 0], [-0.9, -0.68, 0], color="#6b7280", stroke_width=8),
                     RoundedRectangle(width=3.2, height=1.1, corner_radius=0.15, color="#6b7280", fill_color="#e5e7eb", fill_opacity=1).move_to([-3.25, -1.32, 0]))
        reading = words("60 g", 40, MASS, BOLD).move_to(pan[1])
        m1 = self.line([("M", MASS), ("=", INK), (r"60\ \text{g}", MASS)], 1.2)
        v1 = self.line([("V", VOLUME), ("=", INK), (r"20\ \text{cm}^3", VOLUME)], 0.4)
        self.say("Write down what you know", 0, FadeIn(block), FadeIn(pan))
        self.play(FadeIn(reading), FadeIn(m1), run_time=0.7)
        self.wait(0.6)
        self.play(FadeIn(v1), run_time=0.7)
        self.wait(1.4)
        self.say("Density means: how much mass is in each 1 cm³?", 2.2)

        # Cut into 20 cubes, back to front so the near ones are drawn on top
        order = [(i, j, k) for k in reversed(range(self.NZ)) for j in range(self.NY) for i in range(self.NX)]
        cubes = VGroup(*[self.box(1, 1, 1, self.corner(*c, at)) for c in order])
        self.say("So cut the block into 1 cm³ cubes", 0)
        self.play(FadeIn(cubes), run_time=0.8)
        self.remove(block)
        self.wait(0.8)
        spot = lambda n: (-6.0 + 1.18 * (n % 5), 1.05 - 1.08 * (n // 5))
        self.play(FadeOut(pan), FadeOut(reading), run_time=0.4)
        self.play(LaggedStart(*[c.animate.shift(np.array([*spot(n), 0]) - c[2].get_corner(DL)) for n, c in enumerate(cubes)], lag_ratio=0.04), run_time=2.2)
        count = words("20 cubes", 32, VOLUME, BOLD).move_to([-3.3, -2.95, 0])
        self.play(FadeIn(count), run_time=0.5)
        self.wait(1)

        # Share the mass out
        self.say("Share the 60 g equally between the 20 cubes")
        grams = VGroup(*[words("3 g", 27, "#0b2f63", BOLD).move_to(c[2]) for c in cubes])
        self.play(LaggedStart(*[TransformFromCopy(m1[2], g) for g in grams], lag_ratio=0.05), run_time=2.6)
        self.wait(1.2)
        rule = self.line([("D", DENSITY), ("=", INK), ("M", MASS), (r"\div", INK), ("V", VOLUME)], -0.6, 64)
        self.say("Sharing is dividing, and that's the density formula", 2.2, FadeIn(rule))
        put = self.line([("=", INK), ("60", MASS), (r"\div", INK), ("20", VOLUME)], -1.5, 64)
        put.shift((rule[1].get_x() - put[0].get_x()) * RIGHT)
        self.say("Put the numbers in: mass first, then volume", 0)
        self.play(FadeIn(put[0]), FadeIn(put[2]), TransformFromCopy(m1[2], put[1]), TransformFromCopy(v1[2], put[3]), run_time=1.2)
        self.wait(1.4)
        ans = self.line([("=", INK), ("3", DENSITY), (r"\ \text{g/cm}^3", DENSITY)], -2.4, 64)
        ans.shift((rule[1].get_x() - ans[0].get_x()) * RIGHT)
        self.say("Grams divided by cm³ gives the unit g/cm³", 0, FadeIn(ans))
        self.play(Circumscribe(ans[1:], color=DENSITY, buff=0.12), run_time=1.2)
        self.wait(1.4)
        self.say("Every 1 cm³ of the block has a mass of 3 g", 2.2, Indicate(grams, color=MASS, scale_factor=1.04))

        # Cut the block in half: mass and volume both halve, so density stays the same
        self.play(FadeOut(VGroup(grams, count, m1, v1, rule, put, ans)), run_time=0.5)
        home = (-5.2, -1.2)
        self.say("What if you cut the block in half?")
        self.play(*[c.animate.shift(np.array([*self.corner(*o, home), 0]) - c[2].get_corner(DL)) for o, c in zip(order, cubes)], run_time=1.5)
        self.wait(0.6)
        top = VGroup(*[c for o, c in zip(order, cubes) if o[1] == 1])
        low = VGroup(*[c for o, c in zip(order, cubes) if o[1] == 0])
        self.play(top.animate.shift(1.1 * UP), low.animate.shift(0.5 * DOWN), run_time=1.2)
        rows = VGroup()
        for half in (top, low):
            y = half.get_y()
            r = MathTex(r"30\ \text{g}", r"\div", r"10\ \text{cm}^3", "=", r"3\ \text{g/cm}^3", font_size=50)
            for n, col in ((0, MASS), (2, VOLUME), (4, DENSITY)):
                r[n].set_color(col)
            rows.add(r.move_to([3.1, y, 0]))
        self.say("Each half has half the mass and half the volume", 0, *[FadeIn(r[:3]) for r in rows])
        self.wait(1.8)
        self.say("So the density doesn't change. It's still the same stuff", 3.6, *[FadeIn(r[3:]) for r in rows])


def clip_below(points, y):
    """The part of a polygon (list of (x, y)) that is below the height y."""
    out = []
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        if y1 <= y:
            out.append((x1, y1))
        if (y1 <= y) != (y2 <= y):
            out.append((x1 + (x2 - x1) * (y - y1) / (y2 - y1), y))
    return out


def area(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2


class Displacement(Clip):
    """Lower a 45 g rock into 50 mL of water: the level rises to 65 mL, so the rock is 15 cm3."""

    CX, BASE, ML = -3.5, -3.7, 0.05               # cylinder centre, height of 0 mL, height of 1 mL
    W = 1.9                                         # inside width of the cylinder
    ROCK = [(-0.55, -0.25), (-0.42, 0.22), (-0.05, 0.36), (0.42, 0.26), (0.58, -0.08), (0.34, -0.36), (-0.18, -0.4)]

    def y_of(self, ml):
        return self.BASE + ml * self.ML

    def rock_points(self, y):
        return [(self.CX + a, y + b) for a, b in self.ROCK]

    def level(self, rock_y):
        """Water level in mL: 50, plus 15 times the fraction of the rock that is under it."""
        pts, ml = self.rock_points(rock_y), 50.0
        for _ in range(20):
            under = clip_below(pts, self.y_of(ml))
            ml = 0.5 * ml + 0.5 * (50 + 15 * (area(under) / area(pts) if len(under) > 2 else 0))
        return ml

    def water(self, ml):
        x0, x1, y = self.CX - self.W / 2, self.CX + self.W / 2, self.y_of(ml)
        top = [np.array([x0 + self.W * t, y + 0.09 * (2 * t - 1) ** 6, 0]) for t in np.linspace(0, 1, 30)]
        body = Polygon(np.array([x0, self.BASE, 0]), *top, np.array([x1, self.BASE, 0]),
                       stroke_width=0, fill_color="#60a5fa", fill_opacity=0.4)
        return VGroup(body, VMobject(color="#1d4ed8", stroke_width=4).set_points_as_corners(top))

    def construct(self):
        self.ask("A rock is too lumpy to measure with a ruler.", "What is its density?")
        x0, x1 = self.CX - self.W / 2, self.CX + self.W / 2
        glass = VMobject(color="#4b5563", stroke_width=5).set_points_as_corners(
            [[x0 - 0.12, self.y_of(108), 0], [x0, self.y_of(104), 0], [x0, self.BASE, 0], [x1, self.BASE, 0], [x1, self.y_of(108), 0]])
        foot = RoundedRectangle(width=2.6, height=0.2, corner_radius=0.08, stroke_width=0, fill_color="#9ca3af", fill_opacity=1).move_to([self.CX, self.BASE - 0.13, 0])
        ticks = VGroup()
        for ml in range(10, 101, 5):
            big = ml % 10 == 0
            ticks.add(Line([x0, self.y_of(ml), 0], [x0 + (0.34 if big else 0.2), self.y_of(ml), 0], color="#4b5563", stroke_width=2.5))
            if big:
                ticks.add(words(str(ml), 20).move_to([x0 - 0.32, self.y_of(ml), 0]))
        unit = words("mL", 22).move_to([x0 - 0.32, self.y_of(108), 0])

        rock_y = ValueTracker(1.0)
        rock = always_redraw(lambda: Polygon(*[np.array([x, y, 0]) for x, y in self.rock_points(rock_y.get_value())],
                             color="#44403c", stroke_width=4, fill_color="#a8a29e", fill_opacity=1))
        string = always_redraw(lambda: Line([self.CX - 0.05, rock_y.get_value() + 0.36, 0], [self.CX - 0.05, 1.6, 0], color="#78716c", stroke_width=3))
        water = always_redraw(lambda: self.water(self.level(rock_y.get_value())))

        # 1. Mass first, while the rock is dry
        pan = VGroup(Line([-0.2, -1.0, 0], [2.0, -1.0, 0], color="#6b7280", stroke_width=8),
                     RoundedRectangle(width=2.4, height=0.9, corner_radius=0.15, color="#6b7280", fill_color="#e5e7eb", fill_opacity=1).move_to([0.9, -1.5, 0]))
        reading = words("45 g", 40, MASS, BOLD).move_to(pan[1])
        dry = Polygon(*[np.array([0.9 + a, -0.56 + b, 0]) for a, b in self.ROCK], color="#44403c", stroke_width=4, fill_color="#a8a29e", fill_opacity=1)
        mass = self.line([("M", MASS), ("=", INK), (r"45\ \text{g}", MASS)], 1.3)
        self.say("First, find the mass on a balance, while it is dry", 0, FadeIn(pan), FadeIn(dry))
        self.play(FadeIn(reading), FadeIn(mass), run_time=0.7)
        self.wait(1.6)

        # 2. Starting volume
        start = water.copy().clear_updaters()
        self.say("Then half-fill a measuring cylinder with water", 0, FadeIn(glass), FadeIn(foot), FadeIn(ticks), FadeIn(unit))
        self.play(FadeIn(start, shift=0.2 * UP), run_time=0.8)
        self.remove(start)
        self.add(water, glass, ticks)
        mark1 = DashedLine([x1, self.y_of(50), 0], [x1 + 0.9, self.y_of(50), 0], color=VOLUME, stroke_width=4)
        lab1 = words("50 mL", 28, VOLUME, BOLD).next_to(mark1, RIGHT, 0.12).shift(0.08 * DOWN)
        self.say("Read the bottom of the curve: 50 mL", 0, Create(mark1), FadeIn(lab1))
        self.wait(1.8)

        # 3. Lower the rock in
        self.say("Gently lower the rock in on a string", 0, FadeOut(dry), FadeOut(pan), FadeOut(reading), FadeIn(rock), FadeIn(string))
        self.add(water, rock, string, glass, ticks)
        front = always_redraw(lambda: self.water(self.level(rock_y.get_value()))[0].set_fill(opacity=0.22))
        self.add(front)
        self.play(rock_y.animate.set_value(self.y_of(19)), run_time=4.0, rate_func=linear)
        self.wait(0.6)
        mark2 = DashedLine([x1, self.y_of(65), 0], [x1 + 0.9, self.y_of(65), 0], color=DENSITY, stroke_width=4)
        lab2 = words("65 mL", 28, DENSITY, BOLD).next_to(mark2, RIGHT, 0.12).shift(0.08 * UP)
        self.say("The water rises to 65 mL", 0, Create(mark2), FadeIn(lab2))
        self.wait(1.6)

        # 4. Why: the rock takes up space
        ghost = Polygon(*[np.array([x, y, 0]) for x, y in self.rock_points(self.y_of(19))])
        band = Rectangle(width=self.W, height=15 * self.ML, stroke_width=0, fill_color="#f59e0b", fill_opacity=0.55).move_to([self.CX, self.y_of(57.5), 0])
        self.say("The rock takes up space, so water has to move up", 0, Indicate(rock.copy(), color="#f59e0b", scale_factor=1.12))
        self.play(TransformFromCopy(ghost.set_stroke("#f59e0b", 4).set_fill("#f59e0b", 0.6), band), run_time=2.0)
        self.wait(1.0)
        self.say("This extra water takes up the same space as the rock", 2.6)

        # 5. Subtract, then the density
        sub = self.line([("V", VOLUME), ("=", INK), ("65", DENSITY), ("-", INK), ("50", VOLUME)], 0.45)
        self.say("So subtract: new reading minus starting reading", 0)
        self.play(FadeIn(sub[:2]), TransformFromCopy(lab2, sub[2]), FadeIn(sub[3]), TransformFromCopy(lab1, sub[4]), run_time=1.2)
        self.wait(1.4)
        vol = self.line([("=", INK), (r"15\ \text{mL}", VOLUME), ("=", INK), (r"15\ \text{cm}^3", VOLUME)], -0.4)
        vol.shift((sub[1].get_x() - vol[0].get_x()) * RIGHT)
        self.say("1 mL takes up the same space as 1 cm³", 0, FadeIn(vol))
        self.wait(2.0)
        d = self.line([("D", DENSITY), ("=", INK), ("M", MASS), (r"\div", INK), ("V", VOLUME)], -1.6, 60)
        put = self.line([("=", INK), ("45", MASS), (r"\div", INK), ("15", VOLUME)], -2.45, 60)
        put.shift((d[1].get_x() - put[0].get_x()) * RIGHT)
        ans = self.line([("=", INK), ("3", DENSITY), (r"\ \text{g/cm}^3", DENSITY)], -3.3, 60)
        ans.shift((d[1].get_x() - ans[0].get_x()) * RIGHT)
        self.say("Now you have mass and volume, so find the density", 0, FadeIn(d))
        self.wait(1.2)
        self.play(FadeIn(put[0]), FadeIn(put[2]), TransformFromCopy(mass[2], put[1]), TransformFromCopy(vol[3], put[3]), run_time=1.2)
        self.wait(1.2)
        self.play(FadeIn(ans), run_time=0.8)
        self.play(Circumscribe(ans[1:], color=DENSITY, buff=0.12), run_time=1.2)
        self.wait(1.4)
        self.say("This is called water displacement", 3.0)

    def line(self, parts, y, size=54):
        m = MathTex(*[p for p, _ in parts], font_size=size)
        for piece, (_, col) in zip(m, parts):
            piece.set_color(col)
        return m.move_to([0, y, 0]).align_to([1.5, 0, 0], LEFT)


PROTON, NEUTRON, ELECTRON = "#c62828", "#6b7280", "#1565c0"


class InsideAtom(Clip):
    """Build a carbon-12 atom: 6 protons, 6 neutrons, then 2 + 4 electrons."""

    C = np.array([-3.4, -0.9, 0])
    R1, R2 = 1.35, 2.35

    def ball(self, col, mark, r=0.21):
        c = Circle(r, stroke_color=WHITE, stroke_width=2, fill_color=col, fill_opacity=1)
        return VGroup(c, words(mark, 24 if mark != "−" else 26, WHITE, BOLD).move_to(c)) if mark else VGroup(c)

    def row(self, y, col, mark, name, where):
        icon = self.ball(col, mark).move_to([0.9, y, 0])
        return VGroup(icon, words(name, 32, col, BOLD).next_to(icon, RIGHT, 0.25),
                      words(where, 28).move_to([4.0, y, 0], LEFT))

    def construct(self):
        self.ask("A carbon atom has atomic number 6 and mass number 12.", "What's inside it?")
        C = self.C
        spots = [(0, 0)] + [(0.36 * np.cos(a), 0.36 * np.sin(a)) for a in np.arange(5) * TAU / 5 + 0.3] \
                + [(0.66 * np.cos(a), 0.66 * np.sin(a)) for a in np.arange(6) * TAU / 6]
        kinds = [0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0]          # 6 of each, mixed up
        protons, neutrons = VGroup(), VGroup()
        for (x, y), k in zip(spots, kinds):
            b = self.ball(NEUTRON if k else PROTON, "" if k else "+").move_to(C + [x, y, 0])
            (neutrons if k else protons).add(b)

        self.say("The atomic number tells you the number of protons")
        fly = lambda g: LaggedStart(*[FadeIn(b, shift=b.get_center() * 0 + 0.8 * DOWN) for b in g], lag_ratio=0.18)
        self.play(fly(protons), run_time=2.0)
        key_p = self.row(1.3, PROTON, "+", "6 protons", "charge +")
        self.play(FadeIn(key_p), run_time=0.6)
        self.wait(1.4)
        self.say("Mass number counts protons and neutrons together")
        eq = MathTex("12", "-", "6", "=", "6", font_size=58).move_to([3.0, -0.35, 0])
        eq[2].set_color(PROTON)
        eq[4].set_color(NEUTRON)
        self.play(FadeIn(eq[:4]), run_time=0.8)
        self.wait(1.2)
        self.play(FadeIn(eq[4]), run_time=0.5)
        self.wait(1.0)
        self.say("So there are 6 neutrons. They have no charge")
        key_n = self.row(0.55, NEUTRON, "", "6 neutrons", "no charge")
        self.play(FadeOut(eq), fly(neutrons), run_time=2.0)
        self.play(FadeIn(key_n), run_time=0.6)
        self.wait(1.4)
        ring = DashedVMobject(Circle(0.98, color=INK, stroke_width=3).move_to(C), num_dashes=40)
        tag = words("nucleus", 28, INK, BOLD).move_to(C + [-2.2, 1.0, 0])
        arrow = Arrow(tag.get_bottom(), C + 0.98 * np.array([-0.94, 0.34, 0]), buff=0.08, color=INK, stroke_width=4, tip_length=0.18)
        self.say("Together they make the nucleus, in the middle", 0, Create(ring), FadeIn(tag), GrowArrow(arrow))
        self.wait(2.0)

        # Electrons
        self.say("Atoms are neutral, so 6 electrons balance 6 protons", 1.0, FadeOut(ring), FadeOut(tag), FadeOut(arrow))
        shell1 = Circle(self.R1, color="#9ca3af", stroke_width=3).move_to(C)
        shell2 = Circle(self.R2, color="#9ca3af", stroke_width=3).move_to(C)
        at = lambda r, a: C + r * np.array([np.cos(a), np.sin(a), 0])
        e1 = VGroup(*[self.ball(ELECTRON, "−", 0.19).move_to(at(self.R1, a)) for a in (PI / 2, -PI / 2)])
        e2 = VGroup(*[self.ball(ELECTRON, "−", 0.19).move_to(at(self.R2, a)) for a in (PI / 2, 0, -PI / 2, PI)])
        self.say("Electrons sit in shells. The first shell holds 2", 0, Create(shell1))
        self.play(LaggedStart(*[FadeIn(e, scale=1.8) for e in e1], lag_ratio=0.5), run_time=1.2)
        self.wait(1.2)
        self.say("6 − 2 = 4, so 4 electrons go in the second shell", 0, Create(shell2))
        self.play(LaggedStart(*[FadeIn(e, scale=1.8) for e in e2], lag_ratio=0.4), run_time=1.8)
        key_e = self.row(-0.2, ELECTRON, "−", "6 electrons", "charge −")
        self.play(FadeIn(key_e), run_time=0.6)
        self.wait(1.2)
        config_ = words("Electron arrangement: 2, 4", 32, ELECTRON, BOLD).move_to([3.3, -1.25, 0])
        self.play(FadeIn(config_), run_time=0.6)
        self.wait(1.4)
        self.say("The electrons move around the nucleus")
        self.play(Rotate(e1, TAU, about_point=C), Rotate(e2, TAU / 2, about_point=C), run_time=5, rate_func=linear)

        # Balance the charges, then what the numbers mean
        total = MathTex("(+6)", "+", "(-6)", "=", "0", font_size=54).move_to([3.3, -2.25, 0])
        total[0].set_color(PROTON)
        total[2].set_color(ELECTRON)
        self.say("Positive and negative charges cancel out")
        self.play(TransformFromCopy(key_p[1], total[0]), FadeIn(total[1]), TransformFromCopy(key_e[1], total[2]), run_time=1.4)
        self.play(FadeIn(total[3:]), run_time=0.6)
        self.wait(2.0)
        self.say("Change the number of protons and it isn't carbon", 3.0)
        note = words("Not to scale: a real nucleus is tiny, and the atom is mostly empty space", 26, "#6b7280").move_to([1.0, -3.65, 0])
        self.say("This drawing is a model", 0, FadeIn(note))
        self.wait(3.4)
