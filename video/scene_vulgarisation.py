"""
Vidéo de vulgarisation (~3 min) : jusqu'à combien de jours peut-on prévoir la météo ?
Sous-titres incrustés, musique de fond douce, pas de voix off.

Prérequis (depuis ce dossier) :
    python ../lorenz.py   (dans le dossier parent : results.json, twin_trajectories.npz)
    python preparer.py    (courbe moyenne de divergence)
    python musique.py 200 (nappe sonore synthétisée)
Rendu : manim -r 1920,1080 --fps 30 scene_vulgarisation.py Vulgarisation
N'utilise pas LaTeX (seulement des Text).
"""
import json
import textwrap
import numpy as np
from manim import (ThreeDScene, VMobject, VGroup, Dot3D, Text, Line, DashedLine, Square,
                   RoundedRectangle, ValueTracker, always_redraw, FadeIn, FadeOut, Write,
                   Create, GrowFromCenter, LaggedStart, linear, smooth, DEGREES,
                   UP, DOWN, LEFT, RIGHT, UL, UR, ORIGIN, WHITE, GREY_B)

NUIT, CYAN, MAGENTA, OR, CORAIL = "#0B1A33", "#00E5FF", "#FF2BD6", "#FFD23F", "#FF6B6B"
FONT = "DejaVu Sans"

data = np.load("../twin_trajectories.npz")
T, A, B, T_CROSS = data["t"], data["a"], data["b"], float(data["t_cross"])
RES = json.load(open("../results.json"))
DIV = np.load("divergence_moyenne.npz")
LAM = RES["lambda_pente"]
fr = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")      # nombres à la française

SCALE = 0.13
PA = SCALE * np.array([A[:, 0], A[:, 1], A[:, 2] - 25.0]).T
PB = SCALE * np.array([B[:, 0], B[:, 1], B[:, 2] - 25.0]).T


def T_(txt, size=24, color=WHITE, **kw):
    return Text(txt, font=FONT, font_size=size, color=color, **kw)


def curve(points, color, width, tracker, step=2):
    i = max(2, int(np.searchsorted(T, tracker.get_value())))
    m = VMobject(stroke_color=color, stroke_width=width)
    m.set_points_as_corners(points[: i + 1: step])
    return m


class Vulgarisation(ThreeDScene):
    # ---------- outils ----------
    def fix(self, *mobs):
        self.add_fixed_in_frame_mobjects(*mobs)
        self.remove(*mobs)          # fixés à l'écran, mais n'apparaissent qu'à leur animation
        return mobs[0] if len(mobs) == 1 else mobs

    def say(self, txt, wait=None):
        """Remplace le sous-titre courant ; attend `wait` secondes si demandé."""
        if getattr(self, "_sub", None) is not None:
            self.remove(self._sub)
        lines = textwrap.wrap(txt, 62)
        text = VGroup(*[T_(l, 26) for l in lines]).arrange(DOWN, buff=0.12)
        box = RoundedRectangle(corner_radius=0.12, width=text.width + 0.6,
                               height=text.height + 0.35, fill_color="#000000",
                               fill_opacity=0.55, stroke_width=0)
        self._sub = VGroup(box, text).to_edge(DOWN, buff=0.3)
        self.fix(self._sub)
        self.add(self._sub)
        if wait:
            self.wait(wait)

    def clear_sub(self):
        if getattr(self, "_sub", None) is not None:
            self.remove(self._sub)
            self._sub = None

    # ---------- vidéo ----------
    def construct(self):
        self.camera.background_color = NUIT
        self.add_sound("musique.wav")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-50 * DEGREES, zoom=0.95)
        self.partie1_question()
        self.partie2_divergence()
        self.partie3_chiffres()
        self.partie4_signification()

    # 1) La question (~30 s)
    def partie1_question(self):
        title = self.fix(T_("Jusqu'à combien de jours\npeut-on prévoir la météo ?", 44))
        self.play(Write(title), run_time=2.5)
        self.say("Demain, la météo se trompe rarement. Dans un mois, elle ne sait rien. Pourquoi ?", 5)
        self.play(FadeOut(title))

        t1 = ValueTracker(0.0)
        c = always_redraw(lambda: curve(PA, CYAN, 2.2, t1))
        self.add(c)
        self.begin_ambient_camera_rotation(rate=0.08)
        self.say("Les ordinateurs sont puissants et on connaît les lois physiques de l'air.")
        self.play(t1.animate.set_value(4.0), run_time=6, rate_func=linear)
        self.say("Le problème : on ne mesure jamais l'état de l'atmosphère parfaitement.")
        self.play(t1.animate.set_value(8.0), run_time=6, rate_func=linear)
        self.say("Pour comprendre ce que ça change, prenons une atmosphère miniature, "
                 "imaginée par le météorologue Edward Lorenz en 1963.")
        self.play(t1.animate.set_value(13.0), run_time=7, rate_func=linear)
        self._c1, self._t1 = c, t1

    # 2) La méthode et la divergence (~60 s)
    def partie2_divergence(self):
        eqs = VGroup(T_("dx/dt = 10 (y − x)", 24), T_("dy/dt = x (28 − z) − y", 24),
                     T_("dz/dt = x y − 8/3 z", 24)).arrange(DOWN, aligned_edge=LEFT)
        eqs.to_corner(UL)
        self.fix(eqs)
        self.play(FadeIn(eqs))
        self.say("Trois équations, trois nombres qui évoluent sans cesse : une sorte de météo en modèle réduit.")
        self.play(self._t1.animate.set_value(18.0), run_time=6, rate_func=linear)
        self.say("Chaque point de ce papillon est un « état du temps ». Le point avance, "
                 "comme la météo jour après jour.")
        self.play(self._t1.animate.set_value(24.0), run_time=7, rate_func=linear)
        self._c1.clear_updaters()
        self.play(FadeOut(self._c1), FadeOut(eqs))

        t = ValueTracker(0.0)
        idx = lambda: min(len(T) - 1, int(np.searchsorted(T, t.get_value())))
        ca = always_redraw(lambda: curve(PA, CYAN, 2.6, t))
        cb = always_redraw(lambda: curve(PB, MAGENTA, 1.8, t))
        da = always_redraw(lambda: Dot3D(PA[idx()], radius=0.07, color=CYAN))
        db = always_redraw(lambda: Dot3D(PB[idx()], radius=0.07, color=MAGENTA))
        legend = VGroup(T_("● simulation 1", 22, CYAN),
                        T_("● simulation 2 : départ décalé d'un millionième", 22, MAGENTA)
                        ).arrange(DOWN, aligned_edge=LEFT).to_corner(UL)

        def hud():
            i = idx()
            d = np.linalg.norm(B[i] - A[i])
            return VGroup(T_(f"temps : {fr(T[i], 1)}", 22),
                          T_(f"écart : {d:.6f}".replace(".", ",") if d < 1 else f"écart : {fr(d, 1)}",
                             22, CORAIL if d > RES["tolerance"] else WHITE)
                          ).arrange(DOWN, aligned_edge=RIGHT).to_corner(UR)
        info = always_redraw(hud)
        info.add_updater(lambda m: self.renderer.camera.add_fixed_in_frame_mobjects(m))
        self.fix(legend, info)
        self.add(ca, cb, da, db, info)
        self.play(FadeIn(legend))
        self.say("Lançons deux simulations : la cyan, et la magenta, dont le point de départ "
                 "est décalé d'un millionième.", 5)
        self.say("Un millionième, c'est comme une erreur d'un millimètre sur un kilomètre.")
        self.play(t.animate.set_value(2.0), run_time=5, rate_func=linear)
        self.say("Au début, impossible de les distinguer : les deux courbes se superposent.")
        self.play(t.animate.set_value(5.5), run_time=7, rate_func=linear)
        self.say("Pourtant, l'écart grandit en silence : il double à intervalle régulier.")
        self.play(t.animate.set_value(8.5), run_time=7, rate_func=linear)
        self.say("Regardez le compteur en haut à droite : l'écart passe de 0,000001 à 0,0001, puis à 0,01…")
        self.play(t.animate.set_value(T_CROSS - 1.0), run_time=7, rate_func=linear)
        self.say("Puis, d'un coup, les deux simulations se séparent…")
        self.play(t.animate.set_value(T_CROSS + 0.6), run_time=6, rate_func=linear)
        self.say("… et n'ont plus rien en commun. C'est l'effet papillon.")
        self.play(t.animate.set_value(T_CROSS + 4.0), run_time=6, rate_func=linear)
        self.say("Une différence minuscule au départ finit par tout changer.")
        self.play(t.animate.set_value(T_CROSS + 8.0), run_time=6, rate_func=linear)
        self.stop_ambient_camera_rotation()
        for m in (ca, cb, da, db, info):
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in (ca, cb, da, db, info, legend)])

    # 3) Les chiffres (~30 s)
    def partie3_chiffres(self):
        x0, x1, y0, y1 = -4.3, 5.3, -1.5, 2.6          # cadre du graphique (écran)
        X = lambda tt: x0 + (x1 - x0) * tt / 30.0
        Y = lambda l10: y0 + (y1 - y0) * (l10 + 7) / 9.0  # de 10^-7 à 10^2
        axes = VGroup(Line([x0, y0, 0], [x1, y0, 0]), Line([x0, y0, 0], [x0, y1, 0]))
        labels = VGroup()
        for p, lab in ((-6, "0,000001"), (-4, "0,0001"), (-2, "0,01"), (0, "1"), (2, "100")):
            labels.add(T_(lab, 18, GREY_B).next_to([x0, Y(p), 0], LEFT, buff=0.15))
            axes.add(Line([x0 - 0.08, Y(p), 0], [x0 + 0.08, Y(p), 0]))
        for tt in (0, 10, 20, 30):
            labels.add(T_(str(tt), 18, GREY_B).next_to([X(tt), y0, 0], DOWN, buff=0.15))
        labels.add(T_("temps", 20, GREY_B).next_to([x1, y0, 0], RIGHT, buff=0.15),
                   T_("écart entre les deux simulations (échelle ×100 par graduation)", 20, GREY_B)
                   .next_to([x0, y1, 0], UP, buff=0.2, aligned_edge=LEFT).shift(LEFT * 0.6))
        self.fix(axes, labels)
        self.play(Create(axes), FadeIn(labels), run_time=1.5)
        self.say("Traçons l'écart moyen sur 200 essais. Chaque graduation multiplie l'écart par 100.", 4)

        pts = np.array([[X(tt), Y(l), 0] for tt, l in zip(DIV["t"], DIV["log10_d"])])
        moy = VMobject(stroke_color=CYAN, stroke_width=4).set_points_as_corners(pts)
        self.fix(moy)
        self.say(f"L'écart monte en ligne droite : il double toutes les {fr(RES['temps_doublement'])} unité de temps.")
        self.play(Create(moy), run_time=6, rate_func=linear)

        l0 = np.log10(RES["tolerance"]) - LAM * RES["horizon_formule"] / np.log(10)
        fit = DashedLine([X(2.5), Y(l0 + LAM * 2.5 / np.log(10)), 0],
                         [X(16), Y(l0 + LAM * 16 / np.log(10)), 0], color=MAGENTA, stroke_width=4)
        lam_txt = T_(f"λ = {fr(LAM, 3)}", 30, MAGENTA).move_to([X(5), Y(-1), 0])
        self.fix(fit, lam_txt)
        self.say(f"Cette vitesse s'appelle l'exposant de Lyapunov : λ = {fr(LAM, 3)}. "
                 "La valeur de référence est 0,906.")
        self.play(Create(fit), FadeIn(lam_txt), run_time=2)
        self.wait(5)

        h = RES["horizon_mesure_median"]
        seuil = DashedLine([x0, Y(np.log10(RES["tolerance"])), 0], [x1, Y(np.log10(RES["tolerance"])), 0],
                           color=GREY_B, stroke_width=2)
        vert = Line([X(h), y0, 0], [X(h), y1, 0], color=OR, stroke_width=4)
        h_txt = T_(f"horizon ≈ {fr(h, 0)}", 26, OR).next_to([X(h), y1, 0], RIGHT, buff=0.15).shift(0.3 * DOWN)
        self.fix(seuil, vert, h_txt)
        self.say(f"Au-delà de {fr(h, 0)} unités de temps, les deux simulations ne se ressemblent plus : "
                 "c'est l'horizon de prévision.")
        self.play(Create(seuil), Create(vert), FadeIn(h_txt), run_time=2)
        self.wait(6)
        self.clear_sub()
        self.play(*[FadeOut(m) for m in (axes, labels, moy, fit, lam_txt, seuil, vert, h_txt)])

    # 4) Ce que ça signifie, et les limites (~60 s)
    def partie4_signification(self):
        l1 = T_("Dans l'air réel, une erreur double en 1,5 à 2 jours", 30)
        l2 = T_("Erreur de nos mesures : 1/100 à 1/1000  →  7 à 10 doublements", 30)
        l3 = T_("7 à 10 doublements × 1,5 à 2 jours  ≈  10 à 20 jours", 30)
        big = T_("≈ 2 semaines", 64, OR)
        g = VGroup(l1, l2, l3, big).arrange(DOWN, buff=0.45).shift(0.5 * UP)
        self.fix(g)
        self.say("Et en jours ? Dans l'atmosphère réelle, une erreur de prévision double en 1,5 à 2 jours environ.")
        self.play(FadeIn(l1, shift=UP * 0.2), run_time=1)
        self.wait(6)
        self.say("Nos mesures de l'air ne sont pas parfaites : leur erreur vaut de 1/100 à 1/1000. "
                 "Il faut 7 à 10 doublements pour qu'elle brouille tout.")
        self.play(FadeIn(l2, shift=UP * 0.2), run_time=1)
        self.wait(7)
        self.say("7 à 10 doublements de 1,5 à 2 jours : la prévision tient de 10 à 20 jours.")
        self.play(FadeIn(l3, shift=UP * 0.2), run_time=1)
        self.wait(5)
        self.say("Environ deux semaines : c'est bien la limite que constatent les météorologues.")
        self.play(GrowFromCenter(big), run_time=1.2)
        self.wait(5)
        self.play(FadeOut(g))

        # Mesurer 10 fois mieux : 10 doublements + 3,3 doublements
        cases = VGroup(*[Square(0.6, color=CYAN, fill_color=CYAN, fill_opacity=0.35) for _ in range(10)])
        cases.arrange(RIGHT, buff=0.08).move_to(UP * 1.2 + LEFT * 1.2)
        bonus = VGroup(*[Square(0.6, color=MAGENTA, fill_color=MAGENTA, fill_opacity=0.35) for _ in range(3)])
        bonus.arrange(RIGHT, buff=0.08).next_to(cases, RIGHT, buff=0.08)
        lab1 = T_("aujourd'hui : 10 doublements ≈ 15 jours", 26, CYAN).next_to(cases, DOWN, buff=0.35)
        lab2 = T_("mesures 10 fois meilleures : + 3 doublements ≈ + 5 jours", 26, MAGENTA).next_to(lab1, DOWN, buff=0.25)
        self.fix(cases, bonus, lab1, lab2)
        self.say("Chaque carré est un doublement de l'erreur, soit environ un jour et demi.")
        self.play(LaggedStart(*[FadeIn(c) for c in cases], lag_ratio=0.15), FadeIn(lab1), run_time=3)
        self.wait(3)
        self.say("Et si l'on mesurait l'atmosphère 10 fois mieux ? L'erreur doublerait seulement "
                 "3 fois de plus avant de tout brouiller.")
        self.play(LaggedStart(*[FadeIn(c) for c in bonus], lag_ratio=0.3), run_time=2)
        self.wait(5)
        self.say("Soit à peine 5 jours de prévision en plus. Chaque jour gagné coûte très cher.")
        self.play(FadeIn(lab2), run_time=1)
        self.wait(5)
        self.say("La limite ne vient pas des ordinateurs : elle est dans la nature même de l'atmosphère.", 6)
        self.play(*[FadeOut(m) for m in (cases, bonus, lab1, lab2)])

        lim = VGroup(T_("Limites", 34, OR),
                     T_("• un modèle à 3 variables, l'atmosphère en a des millions", 26),
                     T_("• la conversion en jours repose sur deux hypothèses sur l'atmosphère", 26)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).shift(UP * 0.6)
        self.fix(lim)
        self.play(FadeIn(lim[0]))
        self.say("Attention : ce modèle n'a que 3 variables, alors que l'atmosphère réelle en a des millions.")
        self.play(FadeIn(lim[1]))
        self.wait(5)
        self.say("Et le passage en jours repose sur deux hypothèses sur l'atmosphère "
                 "(vitesse de doublement, erreur des mesures), pas sur le modèle.")
        self.play(FadeIn(lim[2]))
        self.wait(7)
        self.clear_sub()
        self.play(FadeOut(lim))

        fin = VGroup(T_("Jusqu'à combien de jours peut-on prévoir la météo ?", 32),
                     T_("Environ deux semaines.", 48, OR),
                     T_("Simulation : Python et Manim  ·  Musique : nappe sonore synthétisée pour cette vidéo",
                        18, GREY_B)).arrange(DOWN, buff=0.5)
        self.fix(fin)
        self.play(FadeIn(fin[0]), run_time=1)
        self.play(FadeIn(fin[1]), FadeIn(fin[2]), run_time=1.5)
        self.wait(5)
        self.play(FadeOut(fin), run_time=1.5)
