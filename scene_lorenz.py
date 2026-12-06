"""
Animation Manim : l'attracteur de Lorenz en 3D, deux trajectoires qui partent
à un millionième l'une de l'autre, se superposent puis se séparent.

Prérequis : python lorenz.py (génère twin_trajectories.npz)
Rendu     : manim -r 1920,1080 --fps 30 scene_lorenz.py EffetPapillon
(N'utilise pas LaTeX : seulement des Text, donc pas besoin d'installer TeX.)
"""
import json
import numpy as np
from manim import (BackgroundRectangle, ThreeDScene, VMobject, Dot3D, Text, VGroup, ValueTracker,
                   always_redraw, FadeIn, FadeOut, Write, linear, DEGREES,
                   DOWN, LEFT, UL, UR, RIGHT, WHITE, GREY_B)

data = np.load("twin_trajectories.npz")
T, A, B, T_CROSS = data["t"], data["a"], data["b"], float(data["t_cross"])
RES = json.load(open("results.json"))
T_END = 22.0                       # temps de Lorenz montré à l'écran
SCALE = 0.13
# Charte : fond bleu nuit, palette colorée
NUIT, CYAN, MAGENTA, OR, CORAIL = "#0B1A33", "#00E5FF", "#FF2BD6", "#FFD23F", "#FF6B6B"


def T_(txt, **kw):
    """Text sans LaTeX, police sans empattement."""
    return Text(txt, font="DejaVu Sans", **kw)


def to_scene(p):
    """Coordonnées de Lorenz → coordonnées de la scène (z centré)."""
    return SCALE * np.array([p[..., 0], p[..., 1], p[..., 2] - 25.0]).T


PA, PB = to_scene(A), to_scene(B)
STEP = 2                           # on sous-échantillonne pour la fluidité


def curve(points, color, width):
    def build(tracker):
        i = max(2, int(np.searchsorted(T, tracker.get_value())))
        m = VMobject(stroke_color=color, stroke_width=width)
        m.set_points_as_corners(points[: i + 1 : STEP])
        return m
    return build


class EffetPapillon(ThreeDScene):
    def construct(self):
        self.camera.background_color = NUIT
        self.set_camera_orientation(phi=70 * DEGREES, theta=-50 * DEGREES, zoom=0.95)

        title = T_("Jusqu'à combien de jours peut-on prévoir la météo ?", font_size=32)
        sub = T_("Deux simulations de Lorenz, départ décalé d'un millionième",
                   font_size=22, color=GREY_B).next_to(title, DOWN)
        self.add_fixed_in_frame_mobjects(title, sub)
        self.play(Write(title), FadeIn(sub), run_time=2.5)
        self.wait(1.5)
        self.play(FadeOut(title), FadeOut(sub))

        t = ValueTracker(0.0)
        ca = always_redraw(lambda: curve(PA, CYAN, 2.4)(t))
        cb = always_redraw(lambda: curve(PB, MAGENTA, 1.8)(t))
        idx = lambda: min(len(T) - 1, int(np.searchsorted(T, t.get_value())))
        da = always_redraw(lambda: Dot3D(PA[idx()], radius=0.06, color=CYAN))
        db = always_redraw(lambda: Dot3D(PB[idx()], radius=0.06, color=MAGENTA))

        legend = VGroup(
            T_("● simulation de référence", font_size=20, color=CYAN),
            T_("● même départ + 0,000001", font_size=20, color=MAGENTA),
        ).arrange(DOWN, aligned_edge=LEFT).to_corner(UL)

        def hud():
            i = idx()
            d = np.linalg.norm(B[i] - A[i])
            g = VGroup(
                T_(f"temps : {T[i]:.1f}", font_size=22),
                T_(f"écart : {d:.1e}", font_size=22,
                     color=CORAIL if d > RES["tolerance"] else WHITE),
            ).arrange(DOWN, aligned_edge=RIGHT).to_corner(UR)
            return g
        info = always_redraw(hud)
        # le nombre de glyphes change : on ré-enregistre les nouveaux comme fixes à l'écran
        info.add_updater(lambda m: self.renderer.camera.add_fixed_in_frame_mobjects(m))
        self.add_fixed_in_frame_mobjects(legend)
        self.add_fixed_in_frame_mobjects(info)
        self.add(ca, cb, da, db)

        # Phase 1 : les deux trajectoires sont superposées
        self.begin_ambient_camera_rotation(rate=0.10)
        self.play(t.animate.set_value(T_CROSS - 1.0), run_time=20, rate_func=linear)

        # Phase 2 : la séparation
        msg = T_("Elles ne se ressemblent plus", font_size=30, color=OR).to_edge(DOWN)
        self.play(t.animate.set_value(T_CROSS + 0.6), run_time=6, rate_func=linear)
        self.add_fixed_in_frame_mobjects(msg)
        self.play(FadeIn(msg), t.animate.set_value(T_END), run_time=12, rate_func=linear)
        self.stop_ambient_camera_rotation()

        # Conclusion chiffrée
        self.play(FadeOut(msg))
        concl = VGroup(
            T_(f"Exposant de Lyapunov mesuré : λ = {RES['lambda_pente']:.3f}"
                 f"  (référence {RES['lambda_reference']})", font_size=22),
            T_(f"Erreur doublée toutes les {RES['temps_doublement']:.2f} unités"
                 f" → horizon ≈ {RES['horizon_mesure_median']:.0f} unités de Lorenz",
                 font_size=22),
            T_("Calé sur l'atmosphère (erreurs doublées en ~1,5 jour) :"
                 " environ deux semaines", font_size=22, color=OR),
        ).arrange(DOWN).to_edge(DOWN)
        concl_bg = BackgroundRectangle(concl, color=NUIT, fill_opacity=0.85, buff=0.2)
        self.add_fixed_in_frame_mobjects(concl_bg, concl)
        self.play(FadeIn(concl_bg), FadeIn(concl), run_time=1.5)
        self.wait(5)
