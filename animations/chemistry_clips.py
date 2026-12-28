"""Manim clips for the Stage 4 Chemistry pages (videos live in docs/videos/).

Render:  manim -qh chemistry_clips.py Density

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
