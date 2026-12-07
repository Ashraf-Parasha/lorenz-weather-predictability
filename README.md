# Jusqu'à combien de jours peut-on prévoir la météo ?

**Effet papillon et limite de prévisibilité : exposant de Lyapunov du système de Lorenz, traduit en jours de prévision.**
Systèmes dynamiques · chaos · EDO (Runge-Kutta 4) · Python, NumPy, Manim

![Divergence de deux simulations presque identiques](figures/divergence.png)

📄 [Rapport PDF (7 pages)](rapport/rapport.pdf) · 🎬 Vidéo explicative (5 min) : [français](video/lorenz_video_fr.mp4) · [anglais](video/lorenz_video_en.mp4) · [animation courte (50 s)](lorenz_effet_papillon.mp4) · 🇬🇧 [Version anglaise de ce projet](https://github.com/Ashraf-Parasha/weather-predictability-lorenz)

## Problématique

Si l'on connaissait l'état de l'atmosphère presque parfaitement, **combien de temps une prévision
resterait-elle fiable ?** Et mesurer mieux l'atmosphère permettrait-il de prévoir un mois à l'avance ?

## Réponse en une ligne

Dans le système de Lorenz, deux simulations parties à **un millionième** l'une de l'autre divergent :
l'erreur double toutes les **0,77 unité de temps** (exposant de Lyapunov **λ = 0,901**, référence 0,9056,
écart de 0,5 %). Transposé à l'atmosphère, cela donne un horizon d'environ **deux semaines**, et mesurer
10 fois plus précisément ne fait gagner qu'**environ 5 jours**.

## Données

Projet de simulation numérique, sans jeu de données externe. Les ordres de grandeur atmosphériques
(temps de doublement des erreurs, erreur des analyses) viennent de la littérature citée plus bas.

## Méthode

1. **Modèle.** Système de Lorenz (1963), σ = 10, ρ = 28, β = 8/3, intégré par Runge-Kutta 4 (pas 0,005).
2. **Simulations jumelles.** 200 points de départ pris sur l'attracteur ; pour chacun, une seconde simulation identique sauf x₀ + 10⁻⁶.
3. **Exposant de Lyapunov.** L'écart croît comme δ(t) ≈ δ₀ e^{λt} : on ajuste la pente de ln δ(t), moyenné sur les 200 paires.
4. **Validation.** Méthode de Benettin (renormalisation sur une longue trajectoire) et valeur de Sprott (2003).
5. **Horizon.** Les simulations « ne se ressemblent plus » quand l'écart atteint 10 % de l'écart typique
   entre deux états au hasard. Horizon théorique : T = ln(Δ/δ₀) / λ.

## Résultats

| Grandeur | Valeur |
|---|---|
| λ par la pente (200 paires) | **0,901** |
| λ par Benettin | 0,902 |
| λ de référence (Sprott 2003) | 0,9056 |
| Temps de doublement ln 2 / λ | 0,77 unité |
| Horizon mesuré (médiane, 80 % des paires entre) | **15,0** (13,0 à 17,3) unités |
| Horizon théorique ln(Δ/δ₀)/λ | 16,0 unités |

**Du modèle à la météo réelle.** On raisonne en nombre de doublements de l'erreur. Dans l'atmosphère,
les erreurs de grande échelle doublent en 1,5 à 2 jours, et l'erreur des analyses actuelles vaut 1/100 à
1/1000 de l'écart typique, soit 7 à 10 doublements :

| Temps de doublement | Erreur initiale 1/100 | Erreur initiale 1/1000 |
|---|---|---|
| 1,5 jour | 10 jours | 15 jours |
| 2 jours | 13 jours | 20 jours |

D'où un horizon de **10 à 20 jours**, cohérent avec Lorenz (1969) et Zhang et al. (2019). L'horizon ne
dépend que du **logarithme** de l'erreur initiale : c'est pour cela qu'on ne prévoira jamais la météo d'un
mois à l'avance, quels que soient les satellites.

![Trajectoires jumelles sur l'attracteur](figures/trajectoires.png)

## Limites

- Lorenz 63 a 3 variables, l'atmosphère des millions ; la conversion en jours repose sur deux hypothèses externes.
- Dans l'atmosphère réelle, les petites échelles (orages) saturent plus vite, ce qui raccourcit encore l'horizon.
- Le seuil de 10 % est un choix ; le multiplier par 10 ne déplace l'horizon que de 2,5 unités.
- La croissance de l'erreur varie selon la région de l'attracteur (13 à 17 unités), comme certaines situations météo sont plus prévisibles que d'autres.

## Reproduire

```bash
pip install -r requirements.txt
python lorenz.py                                         # résultats (environ 15 s), figures, results.json
cd rapport && python exporter_donnees.py && pdflatex rapport.tex
```

Vidéos (facultatif, Manim ; la vidéo explicative demande LaTeX pour les formules) :

```bash
manim -r 1920,1080 --fps 30 scene_lorenz.py EffetPapillon          # animation courte
cd video && python preparer.py && python musique.py 335.2
LANGUE=fr manim -r 1920,1080 --fps 30 -o lorenz_video_fr scene_rapport.py VideoRapport
LANGUE=en manim -r 1920,1080 --fps 30 -o lorenz_video_en scene_rapport.py VideoRapport
```

`video/scene_vulgarisation.py` produit une première version plus courte (3 min 20), non versionnée.
La musique de fond est synthétisée par `video/musique.py`, sans échantillon externe.

## Structure du dépôt

| Fichier | Rôle |
|---|---|
| `lorenz.py` | Intégration RK4, simulations jumelles, Lyapunov (pente et Benettin), horizon, figures |
| `scene_lorenz.py` | Animation courte de l'effet papillon (Manim) |
| `video/` | Vidéo explicative bilingue, sa scène et sa musique |
| `rapport/` | Rapport de 7 pages et sa source LaTeX (figures TikZ/pgfplots) |

## Références

- E. N. Lorenz (1963), *Deterministic Nonperiodic Flow*, J. Atmos. Sci.
- E. N. Lorenz (1969), *The predictability of a flow which possesses many scales of motion*, Tellus.
- J. C. Sprott (2003), *Chaos and Time-Series Analysis*, Oxford University Press.
- F. Zhang et al. (2019), *What is the predictability limit of midlatitude weather?*, J. Atmos. Sci.

---

Bilal Ashraf · Master en Ingénierie Mathématique, Université Côte d'Azur
