"""
Vidéo explicative (~5 min) qui suit le rapport : problématique, définitions,
méthodes, calculs, résultats, conclusion et limites. Sous-titres incrustés,
musique de fond, fond bleu nuit. Deux langues : même animation, sous-titres traduits.

Prérequis (depuis ce dossier) : python preparer.py ; python musique.py <durée>
Rendu :
    LANGUE=fr manim -r 1920,1080 --fps 30 -o lorenz_video_fr scene_rapport.py VideoRapport
    LANGUE=en manim -r 1920,1080 --fps 30 -o lorenz_video_en scene_rapport.py VideoRapport
"""
import os
import json
import textwrap
import numpy as np
from manim import (ThreeDScene, VMobject, VGroup, Dot, Dot3D, Text, MathTex, Line, DashedLine,
                   Square, RoundedRectangle, Rectangle, Arrow, CubicBezier, SurroundingRectangle,
                   ValueTracker, always_redraw, FadeIn, FadeOut, Write, Create, GrowFromCenter,
                   LaggedStart, Transform, linear, DEGREES, UP, DOWN, LEFT, RIGHT, UL, UR, ORIGIN,
                   WHITE, GREY_B)

L = os.environ.get("LANGUE", "fr")
NUIT, CYAN, MAGENTA, OR, CORAIL = "#0B1A33", "#00E5FF", "#FF2BD6", "#FFD23F", "#FF6B6B"
FONT = "DejaVu Sans"

data = np.load("../twin_trajectories.npz")
T, A, B, T_CROSS = data["t"], data["a"], data["b"], float(data["t_cross"])
RES = json.load(open("../results.json"))
DIV = np.load("divergence_moyenne.npz")
LAM, TOL = RES["lambda_pente"], RES["tolerance"]
SCALE = 0.13
PA = SCALE * np.array([A[:, 0], A[:, 1], A[:, 2] - 25.0]).T
PB = SCALE * np.array([B[:, 0], B[:, 1], B[:, 2] - 25.0]).T


def num(x, d=2):
    s = f"{x:.{d}f}"
    return s.replace(".", ",") if L == "fr" else s


def tr(fr, en):
    return fr if L == "fr" else en


def T_(txt, size=24, color=WHITE, **kw):
    return Text(txt, font=FONT, font_size=size, color=color, **kw)


def M_(tex, size=40, color=WHITE):
    return MathTex(tex, font_size=size, color=color)


def curve(points, color, width, tracker, step=2):
    i = max(2, int(np.searchsorted(T, tracker.get_value())))
    m = VMobject(stroke_color=color, stroke_width=width)
    m.set_points_as_corners(points[: i + 1: step])
    return m


class VideoRapport(ThreeDScene):
    # ------------------------------------------------------------ outils
    def fix(self, *mobs):
        self.add_fixed_in_frame_mobjects(*mobs)
        self.remove(*mobs)              # n'apparaissent qu'à leur animation
        return mobs[0] if len(mobs) == 1 else mobs

    def say(self, fr, en, wait=None):
        if getattr(self, "_sub", None) is not None:
            self.remove(self._sub)
        lines = textwrap.wrap(tr(fr, en), 64)
        text = VGroup(*[T_(l, 26) for l in lines]).arrange(DOWN, buff=0.12)
        box = RoundedRectangle(corner_radius=0.12, width=text.width + 0.6, height=text.height + 0.35,
                               fill_color="#000000", fill_opacity=0.6, stroke_width=0)
        self._sub = VGroup(box, text).to_edge(DOWN, buff=0.3)
        self.add_fixed_in_frame_mobjects(self._sub)
        if wait:
            self.wait(wait)

    def clear_sub(self):
        if getattr(self, "_sub", None) is not None:
            self.remove(self._sub)
            self._sub = None

    def chapitre(self, n, fr, en):
        if getattr(self, "_chap", None) is not None:
            self.play(FadeOut(self._chap), run_time=0.4)
        self._chap = self.fix(T_(f"{n} · {tr(fr, en)}", 22, OR).to_corner(UL, buff=0.35))
        self.play(FadeIn(self._chap), run_time=0.5)

    def carte(self, fr, en, defin_fr, defin_en):
        """Petite carte de définition en haut à droite."""
        g = VGroup(T_(tr(fr, en), 24, CYAN),
                   *[T_(l, 19) for l in textwrap.wrap(tr(defin_fr, defin_en), 34)]
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        box = RoundedRectangle(corner_radius=0.1, width=g.width + 0.4, height=g.height + 0.3,
                               fill_color="#000000", fill_opacity=0.45, stroke_color=CYAN, stroke_width=1.5)
        c = VGroup(box, g).to_corner(UR, buff=0.35)
        self.fix(c)
        return c

    def remplacer_carte(self, *args):
        new = self.carte(*args)
        anims = [FadeIn(new)]
        if getattr(self, "_carte", None) is not None:
            anims.append(FadeOut(self._carte))
        self.play(*anims, run_time=0.6)
        self._carte = new

    def retirer_carte(self):
        if getattr(self, "_carte", None) is not None:
            self.play(FadeOut(self._carte), run_time=0.4)
            self._carte = None

    # ------------------------------------------------------------ vidéo
    def construct(self):
        self.camera.background_color = NUIT
        self.add_sound("musique.wav")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-50 * DEGREES, zoom=0.95)
        self.p1_problematique()
        self.p2_definitions()
        self.p3_methodes()
        self.p4_calculs()
        self.p5_resultats()
        self.p6_conclusion()

    # 1) Problématique ---------------------------------------------------
    def p1_problematique(self):
        title = self.fix(T_(tr("Jusqu'à combien de jours\npeut-on prévoir la météo ?",
                               "How many days ahead\ncan we forecast the weather?"), 46))
        self.play(Write(title), run_time=2.5)
        self.say("Demain, la météo se trompe rarement. Dans deux semaines, elle ne sait presque plus rien. Pourquoi ?",
                 "Tomorrow's forecast is rarely wrong. Two weeks out, it knows almost nothing. Why is that?", 6)
        self.say("Les lois physiques de l'air sont connues et les ordinateurs sont puissants. La limite vient d'ailleurs.",
                 "We know the physics of the air, and computers are powerful. The limit comes from somewhere else.", 6)
        self.play(FadeOut(title))
        self.chapitre(1, "Problématique", "The question")

        n1 = self.fix(T_(tr("0,506127", "0.506127"), 72, CYAN))
        n2 = T_(tr("0,506", "0.506"), 72, MAGENTA)
        self.add_fixed_in_frame_mobjects(n2); self.remove(n2)
        yr = self.fix(T_("1961", 30, GREY_B).next_to(n1, UP, buff=0.6))
        self.play(FadeIn(yr), FadeIn(n1))
        self.say("En 1961, le météorologue Edward Lorenz relance une simulation en recopiant un nombre arrondi : 0,506 au lieu de 0,506127.",
                 "In 1961, the meteorologist Edward Lorenz restarted a simulation from a rounded number: 0.506 instead of 0.506127.")
        self.wait(2.5)
        self.play(Transform(n1, n2.move_to(n1)), run_time=1.5)
        self.wait(3)
        self.say("Quelques mois de temps simulé plus tard, la nouvelle prévision n'avait plus rien à voir avec l'ancienne.",
                 "A few simulated months later, the new forecast bore no resemblance to the old one.", 6)
        self.play(FadeOut(n1), FadeOut(yr))
        q = self.fix(T_(tr("Combien de temps une prévision reste-t-elle fiable ?\nEt que gagnerait-on à mesurer l'air encore mieux ?",
                           "How long does a forecast stay reliable?\nAnd what would we gain by measuring the air even better?"), 32, OR))
        self.play(FadeIn(q))
        self.say("C'est la question de ce projet. Pour y répondre, on rejoue l'expérience de Lorenz de façon contrôlée.",
                 "That is the question behind this project. To answer it, we replay Lorenz's experiment in a controlled way.", 7)
        self.play(FadeOut(q))

    # 2) Définitions ------------------------------------------------------
    def p2_definitions(self):
        self.chapitre(2, "Définitions des termes", "Key terms")
        t1 = ValueTracker(0.0)
        c = always_redraw(lambda: curve(PA, CYAN, 2.2, t1))
        idx = lambda: min(len(T) - 1, int(np.searchsorted(T, t1.get_value())))
        d = always_redraw(lambda: Dot3D(PA[idx()], radius=0.07, color=CYAN))
        self.add(c, d)
        self.begin_ambient_camera_rotation(rate=0.08)

        self.remplacer_carte("Système dynamique", "Dynamical system",
                             "Des grandeurs qui évoluent selon une règle fixe.",
                             "Quantities that evolve according to a fixed rule.")
        self.say("Un système dynamique, ce sont quelques grandeurs qui évoluent selon une règle fixe. Ici, trois nombres : x, y et z.",
                 "A dynamical system is a handful of quantities that change according to a fixed rule. Here, three numbers: x, y and z.")
        self.play(t1.animate.set_value(3.0), run_time=7, rate_func=linear)
        self.say("L'état du système est un point. En avançant dans le temps, ce point trace une courbe : la trajectoire.",
                 "The state of the system is a single point. As time moves on, that point traces a curve: its trajectory.")
        self.play(t1.animate.set_value(7.0), run_time=7, rate_func=linear)

        self.remplacer_carte("Attracteur étrange", "Strange attractor",
                             "La forme sur laquelle toutes les trajectoires s'enroulent.",
                             "The shape every trajectory ends up winding around.")
        self.say("Quel que soit son départ, la trajectoire finit par s'enrouler sur la même forme en papillon : l'attracteur.",
                 "Wherever it starts, the trajectory ends up winding around the same butterfly-shaped object: the attractor.")
        self.play(t1.animate.set_value(13.0), run_time=7, rate_func=linear)
        self.say("Elle ne repasse jamais deux fois au même endroit, et sa structure est fractale. C'est pour cela qu'on le dit étrange.",
                 "It never passes through the same point twice, and its structure is fractal. That is why it is called strange.")
        self.play(t1.animate.set_value(20.0), run_time=7, rate_func=linear)
        self.stop_ambient_camera_rotation()
        c.clear_updaters(); d.clear_updaters()
        self.play(FadeOut(c), FadeOut(d))

        # schéma de l'effet papillon (2D)
        p0 = np.array([-5.0, -0.6, 0]); q0 = np.array([-5.0, -0.42, 0])
        ca = CubicBezier(p0, [-1, -0.4, 0], [1.5, -0.6, 0], [4.5, -2.2, 0], color=CYAN, stroke_width=5)
        cb = CubicBezier(q0, [-1, -0.1, 0], [1.5, 0.6, 0], [4.5, 2.0, 0], color=MAGENTA, stroke_width=5)
        dots = VGroup(Dot(p0, color=CYAN, radius=0.09), Dot(q0, color=MAGENTA, radius=0.09))
        lab0 = M_(r"\delta_0", 34).next_to(dots, LEFT, buff=0.2)
        self.fix(ca, cb, dots, lab0)
        self.remplacer_carte("Sensibilité aux conditions initiales", "Sensitivity to initial conditions",
                             "Deux départs presque identiques finissent par diverger.",
                             "Two almost identical starts end up far apart.")
        self.play(FadeIn(dots), FadeIn(lab0))
        self.say("Deux départs presque identiques finissent par donner des trajectoires sans aucun rapport.",
                 "Two almost identical starting points eventually produce trajectories that have nothing in common.")
        self.play(Create(ca), Create(cb), run_time=4)
        self.say("Le système reste parfaitement déterministe, et pourtant il devient imprévisible : c'est le chaos, ou l'effet papillon.",
                 "The system is still perfectly deterministic, yet it becomes unpredictable: that is chaos, the butterfly effect.", 6)

        lab1 = M_(r"\delta(t) \approx \delta_0\, e^{\lambda t}", 40, OR).move_to([-2.6, 2.0, 0])
        self.fix(lab1)
        self.remplacer_carte("Exposant de Lyapunov λ", "Lyapunov exponent λ",
                             "La vitesse à laquelle un petit écart grandit.",
                             "How fast a small gap grows.")
        self.play(Write(lab1))
        self.say("L'exposant de Lyapunov λ mesure la vitesse à laquelle un petit écart grandit : il croît comme une exponentielle.",
                 "The Lyapunov exponent λ measures how fast a small gap grows. The gap grows exponentially.", 7)
        lab2 = M_(r"\tau_2 = \frac{\ln 2}{\lambda}", 40, OR).next_to(lab1, DOWN, buff=0.3)
        self.fix(lab2)
        self.remplacer_carte("Temps de doublement", "Doubling time",
                             "La durée au bout de laquelle l'écart a doublé.",
                             "The time it takes for the gap to double.")
        self.play(Write(lab2))
        self.say("Le temps de doublement en est la traduction la plus parlante : la durée au bout de laquelle l'écart a doublé.",
                 "The doubling time is the most intuitive way to read it: how long it takes for the gap to double.", 6)
        self.remplacer_carte("Horizon de prévisibilité", "Predictability horizon",
                             "Le moment où l'écart devient trop grand pour prévoir.",
                             "The moment the gap is too large to forecast anything.")
        self.say("Enfin, l'horizon de prévisibilité est le moment où l'écart devient trop grand pour que la prévision serve encore.",
                 "Finally, the predictability horizon is the moment the gap becomes too large for the forecast to be of any use.", 7)
        self.retirer_carte()
        self.play(*[FadeOut(m) for m in (ca, cb, dots, lab0, lab1, lab2)])

    # 3) Méthodes ---------------------------------------------------------
    def p3_methodes(self):
        self.chapitre(3, "Méthodes", "Method")
        labels = [tr("200 départs\nsur l'attracteur", "200 starting\npoints"),
                  tr("jumelles décalées\nd'un millionième", "twins shifted\nby one millionth"),
                  tr("vitesse d'écart\n→ λ", "growth rate\n→ λ"),
                  tr("horizon\npuis en jours", "horizon,\nthen in days")]
        boxes = VGroup()
        for i, lab in enumerate(labels):
            t = T_(lab, 19, OR if i == 3 else WHITE)
            r = RoundedRectangle(corner_radius=0.12, width=3.05, height=1.4, stroke_color=OR if i == 3 else CYAN,
                                 fill_color="#000000", fill_opacity=0.35)
            boxes.add(VGroup(r, t))
        boxes.arrange(RIGHT, buff=0.4).shift(UP * 0.4)
        arrows = VGroup(*[Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.08, color=GREY_B,
                                stroke_width=3) for i in range(3)])
        valid = T_(tr("vérifié par la méthode de Benettin et la littérature",
                      "checked with Benettin's method and the published value"), 20, GREY_B).next_to(boxes, DOWN, buff=0.4)
        self.fix(boxes, arrows, valid)
        self.say("D'abord, on place 200 points de départ sur l'attracteur.",
                 "First, we place 200 starting points on the attractor.")
        self.play(FadeIn(boxes[0]), run_time=1); self.wait(4)
        self.say("À chacun, on associe une jumelle décalée d'un millionième : un millimètre d'erreur sur un kilomètre.",
                 "Each one gets a twin shifted by one millionth: a millimetre of error over a kilometre.")
        self.play(Create(arrows[0]), FadeIn(boxes[1]), run_time=1); self.wait(5)
        self.say("On mesure la vitesse à laquelle les jumelles s'écartent, et on la vérifie avec une seconde méthode, celle de Benettin.",
                 "We measure how fast the twins drift apart, and check it with a second, independent method due to Benettin.")
        self.play(Create(arrows[1]), FadeIn(boxes[2]), FadeIn(valid), run_time=1); self.wait(6)
        self.say("On en déduit l'horizon de prévisibilité, d'abord dans les unités du modèle, puis en jours.",
                 "From that we get the predictability horizon, first in model units, then in days.")
        self.play(Create(arrows[2]), FadeIn(boxes[3]), run_time=1); self.wait(5)
        self.play(FadeOut(boxes), FadeOut(arrows), FadeOut(valid))

    # 4) Calculs ----------------------------------------------------------
    def p4_calculs(self):
        self.chapitre(4, "Calculs", "The maths")
        eq = M_(r"\dot x = \sigma(y-x),\quad \dot y = x(\rho - z) - y,\quad \dot z = xy - \beta z", 40).shift(UP * 1.6)
        par = M_(r"\sigma = 10,\ \ \rho = 28,\ \ \beta = 8/3", 32, GREY_B).next_to(eq, DOWN, buff=0.3)
        self.fix(eq, par)
        self.play(Write(eq), FadeIn(par), run_time=2)
        self.say("Voici les équations de Lorenz : un modèle très simplifié de la convection, l'air chaud qui monte et l'air froid qui redescend.",
                 "These are Lorenz's equations: a stripped-down model of convection, warm air rising and cold air sinking.", 6)
        lin = M_(r"\dot{\boldsymbol\delta} = J(\mathbf{s}(t))\,\boldsymbol\delta", 44, CYAN)
        expo = M_(r"\Longrightarrow\quad \delta(t) \approx \delta_0\, e^{\lambda t}", 44, CYAN)
        VGroup(lin, expo).arrange(RIGHT, buff=0.4).move_to(DOWN * 0.3)
        self.fix(lin, expo)
        self.play(Write(lin))
        self.say("Pour un tout petit écart δ, les équations deviennent linéaires : à chaque instant, la matrice J étire l'écart.",
                 "For a tiny gap δ, the equations become linear: at every instant, the matrix J stretches the gap.", 7)
        self.play(FadeIn(expo))
        self.say("En moyenne le long de la trajectoire, cet étirement se fait à un taux constant, λ : d'où la croissance exponentielle.",
                 "Averaged along the trajectory, the stretching happens at a constant rate λ, hence the exponential growth.", 7)
        self.play(FadeOut(eq), FadeOut(par), FadeOut(lin), FadeOut(expo))

        hz = M_(r"T = \frac{1}{\lambda}\,\ln\frac{\Delta}{\delta_0} \;=\; \tau_2 \,\log_2\frac{\Delta}{\delta_0}", 52, OR)
        box = SurroundingRectangle(hz, color=OR, buff=0.25)
        self.fix(hz, box)
        self.play(Write(hz), Create(box), run_time=2)
        self.say("L'horizon s'obtient en résolvant δ₀ e^(λT) = Δ : c'est le nombre de doublements jusqu'au seuil, fois la durée d'un doublement.",
                 "Solving δ₀ e^(λT) = Δ gives the horizon: the number of doublings needed to reach the threshold, times the length of one doubling.", 8)
        self.play(FadeOut(hz), FadeOut(box))

        # loi logarithmique
        x0, x1, y0, y1 = -4.6, 4.6, -1.7, 2.4
        X = lambda p: x0 + (x1 - x0) * (p - 1) / 11.0          # p = -log10(δ0), de 1 à 12
        Y = lambda h: y0 + (y1 - y0) * h / 32.0
        Tf = lambda p: np.log(TOL * 10 ** p) / LAM
        axes = VGroup(Line([x0, y0, 0], [x1, y0, 0], color=GREY_B), Line([x0, y0, 0], [x0, y1, 0], color=GREY_B))
        ticks = VGroup()
        for p in (2, 4, 6, 8, 10, 12):
            ticks.add(M_(rf"10^{{-{p}}}", 32, GREY_B).next_to([X(p), y0, 0], DOWN, buff=0.12))
        for h in (0, 10, 20, 30):
            ticks.add(T_(str(h), 18, GREY_B).next_to([x0, Y(h), 0], LEFT, buff=0.12))
        ticks.add(T_(tr("erreur initiale δ₀ (de plus en plus précise →)", "initial error δ₀ (more and more precise →)"),
                     18, GREY_B).next_to([0, y0 - 0.45, 0], DOWN, buff=0.1),
                  T_(tr("horizon T", "horizon T"), 18, GREY_B).next_to([x0, y1, 0], UP, buff=0.12))
        line = Line([X(1), Y(Tf(1)), 0], [X(12), Y(Tf(12)), 0], color=CYAN, stroke_width=5)
        steps = VGroup()
        for p in (3, 6, 9):
            steps.add(Line([X(p), Y(Tf(p)), 0], [X(p + 1), Y(Tf(p)), 0], color=MAGENTA, stroke_width=4),
                      Line([X(p + 1), Y(Tf(p)), 0], [X(p + 1), Y(Tf(p + 1)), 0], color=MAGENTA, stroke_width=4))
        lab = T_(tr("× 10 en précision = + 2,6 unités", "× 10 precision = + 2.6 units"), 22, MAGENTA).move_to([1.8, Y(6), 0])
        self.fix(axes, ticks, line, steps, lab)
        self.play(Create(axes), FadeIn(ticks), run_time=1.5)
        self.play(Create(line), run_time=2)
        self.say("Le point qui surprend : ce nombre de doublements ne dépend que du logarithme de la précision initiale.",
                 "Here is the surprising part: the number of doublings depends only on the logarithm of the initial precision.", 5)
        self.play(Create(steps), FadeIn(lab), run_time=2)
        self.say("Mesurer 10 fois mieux n'ajoute que 3,3 doublements : toujours la même petite marche de 2,6 unités, quelle que soit la précision de départ.",
                 "Measuring 10 times better adds only 3.3 doublings: always the same small step of 2.6 units, however precise you already are.", 8)
        self.clear_sub()
        self.play(*[FadeOut(m) for m in (axes, ticks, line, steps, lab)])

    # 5) Résultats --------------------------------------------------------
    def p5_resultats(self):
        self.chapitre(5, "Résultats", "Results")
        t = ValueTracker(0.0)
        idx = lambda: min(len(T) - 1, int(np.searchsorted(T, t.get_value())))
        ca = always_redraw(lambda: curve(PA, CYAN, 2.6, t))
        cb = always_redraw(lambda: curve(PB, MAGENTA, 1.8, t))
        da = always_redraw(lambda: Dot3D(PA[idx()], radius=0.07, color=CYAN))
        db = always_redraw(lambda: Dot3D(PB[idx()], radius=0.07, color=MAGENTA))
        legend = VGroup(T_(tr("● simulation 1", "● simulation 1"), 21, CYAN),
                        T_(tr("● simulation 2 : départ + un millionième", "● simulation 2: start + one millionth"), 21, MAGENTA)
                        ).arrange(DOWN, aligned_edge=LEFT).to_corner(UL, buff=0.35).shift(DOWN * 0.45)

        def hud():
            i = idx()
            dd = np.linalg.norm(B[i] - A[i])
            gap = num(dd, 6) if dd < 1 else num(dd, 1)
            return VGroup(T_(f"{tr('temps', 'time')} : {num(T[i], 1)}", 22),
                          T_(f"{tr('écart', 'gap')} : {gap}", 22, CORAIL if dd > TOL else WHITE)
                          ).arrange(DOWN, aligned_edge=RIGHT).to_corner(UR, buff=0.35)
        info = always_redraw(hud)
        info.add_updater(lambda m: self.renderer.camera.add_fixed_in_frame_mobjects(m))
        self.fix(legend)
        self.add(ca, cb, da, db, info)
        self.play(FadeIn(legend))
        self.begin_ambient_camera_rotation(rate=0.10)
        self.say("Place à l'expérience. La simulation cyan et sa jumelle magenta partent à un millionième l'une de l'autre.",
                 "Now for the experiment. The cyan simulation and its magenta twin start one millionth apart.")
        self.play(t.animate.set_value(2.5), run_time=6, rate_func=linear)
        self.say("Pendant longtemps, impossible de les distinguer : les deux courbes restent parfaitement superposées.",
                 "For a long time you cannot tell them apart: the two curves sit exactly on top of each other.")
        self.play(t.animate.set_value(6.5), run_time=8, rate_func=linear)
        self.say("Pourtant l'écart, affiché en haut à droite, grandit en silence : il double à intervalle régulier.",
                 "Yet the gap, shown at the top right, is quietly growing: it doubles at regular intervals.")
        self.play(t.animate.set_value(T_CROSS - 0.8), run_time=8, rate_func=linear)
        self.say("Puis, d'un coup, les deux simulations se séparent et n'ont plus rien en commun.",
                 "Then, all of a sudden, the two simulations split and have nothing left in common.")
        self.play(t.animate.set_value(T_CROSS + 2.5), run_time=7, rate_func=linear)
        self.say("Voilà l'effet papillon, vu de près.",
                 "That is the butterfly effect, up close.")
        self.play(t.animate.set_value(T_CROSS + 6.5), run_time=5, rate_func=linear)
        self.stop_ambient_camera_rotation()
        for m in (ca, cb, da, db, info):
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in (ca, cb, da, db, info, legend)])

        # graphique de divergence
        x0, x1, y0, y1 = -4.3, 5.3, -1.5, 2.6
        X = lambda tt: x0 + (x1 - x0) * tt / 30.0
        Y = lambda l10: y0 + (y1 - y0) * (l10 + 7) / 9.0
        axes = VGroup(Line([x0, y0, 0], [x1, y0, 0], color=GREY_B), Line([x0, y0, 0], [x0, y1, 0], color=GREY_B))
        labels = VGroup()
        for p in (-6, -4, -2, 0, 2):
            labels.add(M_(rf"10^{{{p}}}", 32, GREY_B).next_to([x0, Y(p), 0], LEFT, buff=0.12))
        for tt in (0, 10, 20, 30):
            labels.add(T_(str(tt), 18, GREY_B).next_to([X(tt), y0, 0], DOWN, buff=0.12))
        labels.add(T_(tr("temps", "time"), 20, GREY_B).next_to([x1, y0, 0], RIGHT, buff=0.15),
                   T_(tr("écart moyen entre jumelles (200 paires)", "mean gap between twins (200 pairs)"), 20, GREY_B)
                   .next_to([x0, y1, 0], UP, buff=0.2, aligned_edge=LEFT).shift(LEFT * 0.6))
        pts = np.array([[X(tt), Y(l), 0] for tt, l in zip(DIV["t"], DIV["log10_d"])])
        moy = VMobject(stroke_color=CYAN, stroke_width=4).set_points_as_corners(pts)
        l0 = np.log10(TOL) - LAM * RES["horizon_formule"] / np.log(10)
        fit = DashedLine([X(2.5), Y(l0 + LAM * 2.5 / np.log(10)), 0], [X(16), Y(l0 + LAM * 16 / np.log(10)), 0],
                         color=MAGENTA, stroke_width=4)
        lam_txt = T_(f"λ = {num(LAM, 3)}", 30, MAGENTA).move_to([X(5), Y(-1), 0])
        h = RES["horizon_mesure_median"]
        seuil = DashedLine([x0, Y(np.log10(TOL)), 0], [x1, Y(np.log10(TOL)), 0], color=GREY_B, stroke_width=2)
        vert = Line([X(h), y0, 0], [X(h), y1, 0], color=OR, stroke_width=4)
        h_txt = T_(tr(f"horizon ≈ {num(h, 0)}", f"horizon ≈ {num(h, 0)}"), 26, OR).next_to([X(h), y1, 0], RIGHT, buff=0.15).shift(0.3 * DOWN)
        self.fix(axes, labels, moy, fit, lam_txt, seuil, vert, h_txt)
        self.play(Create(axes), FadeIn(labels), run_time=1.2)
        self.say("Sur les 200 paires, l'écart moyen monte en ligne droite en échelle logarithmique, puis plafonne.",
                 "Across all 200 pairs, the mean gap rises in a straight line on a log scale, then levels off.")
        self.play(Create(moy), run_time=5, rate_func=linear)
        self.say(f"La pente donne λ = 0,901, à 0,5 % de la valeur de référence : l'erreur double toutes les 0,77 unité de temps.",
                 f"The slope gives λ = 0.901, within 0.5% of the reference value: the error doubles every 0.77 time units.")
        self.play(Create(fit), FadeIn(lam_txt), run_time=1.5); self.wait(6)
        self.say("Au-delà de 15 unités de temps, les jumelles ne se ressemblent plus : c'est l'horizon de prévisibilité du modèle.",
                 "Beyond 15 time units the twins no longer look alike: that is the model's predictability horizon.")
        self.play(Create(seuil), Create(vert), FadeIn(h_txt), run_time=1.5); self.wait(6)
        self.play(*[FadeOut(m) for m in (axes, labels, moy, fit, lam_txt, seuil, vert, h_txt)])

        # conversion en jours
        l1 = T_(tr("Dans l'air réel, une erreur double en 1,5 à 2 jours", "In the real atmosphere, errors double in 1.5 to 2 days"), 30)
        l2 = T_(tr("Erreur de nos mesures : 1/100 à 1/1000  →  7 à 10 doublements",
                   "Error in our measurements: 1/100 to 1/1000  →  7 to 10 doublings"), 30)
        l3 = T_(tr("7 à 10 doublements × 1,5 à 2 jours  ≈  10 à 20 jours", "7 to 10 doublings × 1.5 to 2 days  ≈  10 to 20 days"), 30)
        big = T_(tr("≈ 2 semaines", "≈ 2 weeks"), 64, OR)
        g = VGroup(l1, l2, l3, big).arrange(DOWN, buff=0.45).shift(0.5 * UP)
        self.fix(g)
        self.say("Reste à passer aux jours. Dans l'atmosphère réelle, une erreur de prévision double en 1,5 à 2 jours environ.",
                 "Now to convert this into days. In the real atmosphere, a forecast error doubles in roughly 1.5 to 2 days.")
        self.play(FadeIn(l1, shift=UP * 0.2)); self.wait(6)
        self.say("Nos mesures de l'air ont une erreur de 1/100 à 1/1000 : il faut donc 7 à 10 doublements pour qu'elle brouille tout.",
                 "Our measurements of the air are off by 1/100 to 1/1000, so it takes 7 to 10 doublings for that error to swamp everything.")
        self.play(FadeIn(l2, shift=UP * 0.2)); self.wait(7)
        self.say("7 à 10 doublements de 1,5 à 2 jours : la prévision tient de 10 à 20 jours.",
                 "7 to 10 doublings of 1.5 to 2 days each: the forecast holds for 10 to 20 days.")
        self.play(FadeIn(l3, shift=UP * 0.2)); self.wait(5)
        self.say("Environ deux semaines : c'est bien la limite que constatent les météorologues.",
                 "About two weeks, which is exactly the limit weather forecasters see in practice.")
        self.play(GrowFromCenter(big)); self.wait(5)
        self.play(FadeOut(g))

    # 6) Conclusion et limites --------------------------------------------
    def p6_conclusion(self):
        self.chapitre(6, "Conclusion et limites", "Conclusion and limitations")
        cases = VGroup(*[Square(0.6, color=CYAN, fill_color=CYAN, fill_opacity=0.35) for _ in range(10)])
        cases.arrange(RIGHT, buff=0.08).move_to(UP * 1.2 + LEFT * 1.2)
        bonus = VGroup(*[Square(0.6, color=MAGENTA, fill_color=MAGENTA, fill_opacity=0.35) for _ in range(3)])
        bonus.arrange(RIGHT, buff=0.08).next_to(cases, RIGHT, buff=0.08)
        lab1 = T_(tr("aujourd'hui : 10 doublements ≈ 15 jours", "today: 10 doublings ≈ 15 days"), 26, CYAN).next_to(cases, DOWN, buff=0.35)
        lab2 = T_(tr("mesures 10 fois meilleures : + 3 doublements ≈ + 5 jours",
                     "measurements 10 times better: + 3 doublings ≈ + 5 days"), 26, MAGENTA).next_to(lab1, DOWN, buff=0.25)
        self.fix(cases, bonus, lab1, lab2)
        self.say("Chaque carré est un doublement de l'erreur, soit environ un jour et demi.",
                 "Each square is one doubling of the error, roughly a day and a half.")
        self.play(LaggedStart(*[FadeIn(c) for c in cases], lag_ratio=0.15), FadeIn(lab1), run_time=3); self.wait(2)
        self.say("Mesurer l'atmosphère 10 fois mieux, un effort énorme, n'ajouterait que trois carrés : à peine 5 jours.",
                 "Measuring the atmosphere 10 times better, a huge effort, would add only three squares: barely 5 extra days.")
        self.play(LaggedStart(*[FadeIn(c) for c in bonus], lag_ratio=0.3), FadeIn(lab2), run_time=2); self.wait(6)
        self.say("La limite ne vient donc ni des ordinateurs ni des modèles : elle est inscrite dans la dynamique même de l'air.",
                 "So the limit comes neither from computers nor from models: it is built into the dynamics of the air itself.", 7)
        self.play(*[FadeOut(m) for m in (cases, bonus, lab1, lab2)])

        items = [tr("• la conversion en jours repose sur deux hypothèses sur l'atmosphère",
                    "• converting to days relies on two assumptions about the atmosphere"),
                 tr("• 3 variables dans le modèle, des millions dans l'atmosphère",
                    "• 3 variables in the model, millions in the atmosphere"),
                 tr("• le seuil « ne se ressemblent plus » est une convention",
                    "• the “no longer alike” threshold is a convention"),
                 tr("• la prévisibilité varie selon la situation (13 à 17 unités)",
                    "• predictability depends on the situation (13 to 17 units)")]
        lim = VGroup(T_(tr("Limites", "Limitations"), 34, OR), *[T_(s, 25) for s in items]
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.32).shift(UP * 0.7)
        self.fix(lim)
        self.play(FadeIn(lim[0]))
        self.say("Quelques limites. D'abord, la conversion en jours repose sur deux hypothèses sur l'atmosphère : la vitesse de doublement et l'erreur des mesures.",
                 "A few limitations. First, converting to days relies on two assumptions about the atmosphere: how fast errors double, and how large measurement errors are.")
        self.play(FadeIn(lim[1])); self.wait(8)
        self.say("Ensuite, le modèle n'a que 3 variables. Dans l'atmosphère, les petites échelles comme les orages raccourcissent encore l'horizon.",
                 "Second, the model has only 3 variables. In the real atmosphere, small scales such as thunderstorms shorten the horizon even further.")
        self.play(FadeIn(lim[2])); self.wait(7)
        self.say("Enfin, le seuil choisi est une convention, et la prévisibilité varie d'une situation à l'autre, comme pour la vraie météo.",
                 "Finally, the threshold is a convention, and predictability varies from one situation to another, just like real weather.")
        self.play(FadeIn(lim[3]), FadeIn(lim[4])); self.wait(7)
        self.clear_sub()
        self.play(FadeOut(lim), FadeOut(self._chap))

        fin = VGroup(T_(tr("Jusqu'à combien de jours peut-on prévoir la météo ?",
                           "How many days ahead can we forecast the weather?"), 32),
                     T_(tr("Environ deux semaines.", "About two weeks."), 50, OR),
                     T_(tr("Simulation : Python et Manim  ·  Musique : nappe sonore synthétisée pour cette vidéo",
                           "Simulation: Python and Manim  ·  Music: ambient pad synthesised for this video"), 18, GREY_B)
                     ).arrange(DOWN, buff=0.5)
        self.fix(fin)
        self.play(FadeIn(fin[0]))
        self.play(FadeIn(fin[1]), FadeIn(fin[2]), run_time=1.5)
        self.wait(5)
        self.play(FadeOut(fin), run_time=1.5)
