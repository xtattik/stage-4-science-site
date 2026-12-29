"""Manim clips for the Stage 4 Biology pages (videos live in docs/videos/biology/).

Render:  manim -qh biology_clips.py Magnification EnergyPyramid
"""
from chemistry_clips import *

LENS_A, LENS_B, TOTAL = "#1565c0", "#b45309", "#7b1fa2"


class Magnification(Clip):
    """40 times, then 10 lots of that, makes 400. Then 20 cells across a 2 mm view."""

    U = 0.2                                          # drawn length of one "real cell width"

    def piece(self, col):
        return RoundedRectangle(width=self.U - 0.04, height=0.2, corner_radius=0.05, stroke_width=0, fill_color=col, fill_opacity=1)

    def construct(self):
        self.ask("The eyepiece is ×10 and the objective is ×40.", "Total magnification?")
        x0 = -4.0
        cell = self.piece("#2e7d32").move_to([x0, 1.3, 0])
        name = lambda s, y, col: words(s, 28, col, BOLD).move_to([x0 - 0.45, y, 0], RIGHT)
        n0 = name("real cell", 1.3, "#2e7d32")
        self.say("Start with one tiny cell. This is its real length", 0, FadeIn(cell), FadeIn(n0))
        self.wait(1.8)
        row = VGroup(*[self.piece(LENS_A).move_to([x0 + i * self.U, 0.6, 0]) for i in range(40)])
        n1 = name("objective ×40", 0.6, LENS_A)
        self.say("The objective lens makes it look 40 times as long", 0, FadeIn(n1))
        self.play(LaggedStart(*[TransformFromCopy(cell, r) for r in row], lag_ratio=0.03), run_time=2.6)
        self.wait(1.6)
        rows = VGroup(*[row.copy().set_fill(LENS_B).set_y(-0.1 - 0.27 * k) for k in range(10)])
        n2 = name("eyepiece ×10", -0.1, LENS_B)
        self.say("The eyepiece then makes that picture 10 times as long", 0, FadeIn(n2))
        self.play(LaggedStart(*[TransformFromCopy(row, r) for r in rows], lag_ratio=0.12), run_time=3.0)
        self.wait(1.2)
        count = words("10 lots of 40", 32, LENS_B, BOLD).move_to([x0 - 1.7, -1.4, 0])
        self.say("10 lots of 40, so you multiply", 0, FadeIn(count))
        eq = MathTex(r"10", r"\times", "40", "=", "400", font_size=68).move_to([0, -3.3, 0])
        for k, col in ((0, LENS_B), (2, LENS_A), (4, TOTAL)):
            eq[k].set_color(col)
        self.play(FadeIn(eq), run_time=0.8)
        self.wait(1.2)
        self.play(Circumscribe(eq[4], color=TOTAL, buff=0.12), run_time=1.2)
        self.say("The cell looks ×400: 400 times as long as it is", 3.2)

        # Second view: estimating size
        self.play(FadeOut(cell, n0, row, n1, rows, n2, count, eq), run_time=0.6)
        C, R, n = np.array([-2.9, -0.95, 0]), 2.65, 20
        w = 2 * R / n
        view = Circle(R, color=INK, stroke_width=6).move_to(C)
        cells = VGroup(*[RoundedRectangle(width=w, height=0.8, corner_radius=0.08, color="#2e7d32", stroke_width=3, fill_color="#dcfce7", fill_opacity=1)
                         .move_to(C + [-R + w * (i + 0.5), 0, 0]) for i in range(n)])
        dots = VGroup(*[Dot(c.get_center() + 0.12 * DOWN, radius=0.05, color="#2e7d32") for c in cells])
        wide = DoubleArrow(C + [-R, 1.15, 0], C + [R, 1.15, 0], buff=0, color=LENS_A, stroke_width=6, tip_length=0.22)
        wide_tag = words("2 mm", 32, LENS_A, BOLD).next_to(wide, UP, 0.12)
        self.say("Now a new view, at low power. How long is one cell?", 0, FadeIn(view), FadeIn(cells), FadeIn(dots))
        self.wait(1.6)
        self.say("First, know how wide the circle is: 2 mm", 0, GrowFromCenter(wide), FadeIn(wide_tag))
        self.wait(1.6)
        self.say("Then count the cells in a line across it")
        counter = Integer(0, font_size=80, color=LENS_B).move_to([3.3, 1.0, 0])
        cword = words("cells", 32, LENS_B, BOLD).next_to(counter, DOWN, 0.2)
        self.play(FadeIn(counter), FadeIn(cword), run_time=0.4)
        for i, c in enumerate(cells):
            counter.set_value(i + 1).set_color(LENS_B).move_to([3.3, 1.0, 0])
            c.set_fill("#fde68a")
            self.wait(0.2)
        self.wait(1.2)
        share = MathTex("2", r"\div", "20", "=", r"0.1\ \text{mm}", font_size=62).move_to([3.3, -1.1, 0])
        for k, col in ((0, LENS_A), (2, LENS_B), (4, TOTAL)):
            share[k].set_color(col)
        self.say("Share the 2 mm between the 20 cells", 0)
        self.play(TransformFromCopy(wide_tag, share[0]), FadeIn(share[1]), TransformFromCopy(counter, share[2]), run_time=1.2)
        self.play(FadeIn(share[3:]), run_time=0.7)
        one = Brace(cells[9], DOWN, color=TOTAL, buff=0.08)
        tag = words("about 0.1 mm", 30, TOTAL, BOLD).next_to(one, DOWN, 0.1)
        self.play(FadeIn(one), FadeIn(tag), run_time=0.8)
        self.say("Each cell is about 0.1 mm long", 3.4)


class EnergyPyramid(Clip):
    """20 000 kJ of grass: cut each level into 10 and only one piece goes up."""

    W, H = 12.0, 0.75                                # drawn width of 20 000 kJ, height of a level

    def bar(self, width, y, col):
        return Rectangle(width=width, height=self.H, stroke_width=0, fill_color=col, fill_opacity=1).move_to([0, y, 0])

    def construct(self):
        self.ask("The grass in a paddock stores 20 000 kJ.", "How much reaches the third level?")
        y1, y2, y3 = -2.6, -1.35, -0.1
        grass = self.bar(self.W, y1, "#2e7d32")
        g_tag = words("1st level: grass   20 000 kJ", 30, WHITE, BOLD).move_to(grass)
        self.say("The first level is the producers: the grass", 0, GrowFromCenter(grass))
        self.play(FadeIn(g_tag), run_time=0.6)
        self.wait(1.6)

        def split(width, y, col):
            w = width / 10
            return VGroup(*[Rectangle(width=w, height=self.H, stroke_color=WHITE, stroke_width=3 if w > 0.5 else 0.8,
                                      fill_color=col, fill_opacity=1).move_to([-width / 2 + w * (i + 0.5), y, 0]) for i in range(10)])

        cuts = split(self.W, y1, "#2e7d32")
        self.say("Cut that energy into 10 equal parts", 0, FadeOut(g_tag), FadeIn(cuts))
        self.remove(grass)
        self.wait(1.4)
        self.say("Only about 1 part ends up in the grasshoppers")
        up = cuts[4].copy()
        self.play(up.animate.set_fill("#f59e0b").move_to([-0.6, y2, 0]), run_time=1.4)
        self.play(up.animate.set_x(0), run_time=0.5)
        others = VGroup(*[c for i, c in enumerate(cuts) if i != 4])
        self.wait(0.8)
        lost = words("The other 9 parts: moving, growing, keeping warm, lost as heat, or never eaten", 26, "#c62828", BOLD).move_to([0, -3.55, 0])
        self.say("Where does the rest go?", 0, others.animate.set_fill("#fca5a5"), FadeIn(lost))
        self.wait(3.0)
        first = self.bar(self.W, y1, "#2e7d32")
        g_tag2 = words("1st level: grass   20 000 kJ", 30, WHITE, BOLD).move_to(first)
        self.play(FadeOut(lost), FadeOut(others), FadeOut(cuts[4]), FadeIn(first), FadeIn(g_tag2), run_time=1.0)

        def calc(s, y):
            return MathTex(s, font_size=46).move_to([3.7, y, 0])

        t2 = words("2nd level: grasshoppers", 28, "#b45309", BOLD).next_to(up, LEFT, 0.3)
        c2 = calc(r"20\,000 \div 10 = 2000\ \text{kJ}", y2)
        self.say("To find 10%, divide by 10", 0, FadeIn(t2), FadeIn(c2))
        self.wait(2.6)
        cuts2 = split(self.W / 10, y2, "#f59e0b")
        self.say("Do it again for the next level", 0, FadeIn(cuts2))
        self.remove(up)
        top = cuts2[4].copy()
        self.play(top.animate.set_fill("#c62828").set_stroke(width=0).move_to([0, y3, 0]), run_time=1.6)
        others2 = VGroup(*[c for i, c in enumerate(cuts2) if i != 4])
        self.play(others2.animate.set_fill("#fca5a5"), run_time=0.8)
        self.wait(0.6)
        second = self.bar(self.W / 10, y2, "#f59e0b")
        self.play(FadeOut(others2), FadeOut(cuts2[4]), FadeIn(second), run_time=0.8)
        t3 = words("3rd level: bearded dragons", 28, "#c62828", BOLD).move_to([0, y3, 0]).align_to(t2, RIGHT)
        c3 = calc(r"2000 \div 10 = 200\ \text{kJ}", y3).align_to(c2, LEFT)
        self.play(FadeIn(t3), FadeIn(c3), run_time=0.8)
        self.wait(2.2)
        self.say("Only 200 kJ of the 20 000 kJ reaches the third level", 0, Circumscribe(c3, color=TOTAL, buff=0.12))
        self.wait(2.8)
        self.say("The bars make a pyramid: less energy at each level", 3.0)
        self.say("So there is soon too little left for another level", 3.4)
