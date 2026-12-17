# Signals — autoclaude   (MAJ 2026-12-17)

## Actions ouvertes
- [P1] Confirmer sur une session longue (plusieurs heures, badges + autoclick actifs) que
  plus aucun crash access violation ne se produit (ni model_badge, ni autoclick_service/screeninfo).
  fait quand: une session de plusieurs heures se termine sans que session.lock persiste au
  prochain démarrage (pas de warning "session précédente terminée anormalement") et sans
  nouvelle entrée dans crash.log.
  réf: run.py (sentinelle session.lock, marqueur horodaté crash.log), src/core/detector.py,
  src/core/monitors.py, src/core/autoclick_service.py
- Backlog : 2 entrées (amélioration 1, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- Analyse de ~/.autoclaude/logs/crash.log (13 sessions v2.5.10) : le correctif tk86t.dll/
  model_badge (throttle 4s + geometry conditionnel, session 2026-07-19) tient — aucune fault
  dans model_badge.py sur ces sessions. Mais l'app a continué à crasher, cette fois dans le
  thread AutoclickWorker : double moteur de capture GDI (mss+cv2 puis pyautogui/screeninfo)
  empilés à chaque tick (0.5s), avec screeninfo interrogé en boucle serrée depuis un thread
  secondaire — signature classique de corruption mémoire différée (site de fault natif variable
  d'un crash à l'autre : screeninfo, matchTemplate, time.sleep).
- Correctif appliqué cette session (cache TTL 30s sur get_all_monitors, suppression du fallback
  pyautogui/screeninfo quand mss+cv2 disponible) mais non confirmé en conditions réelles longue
  durée — seuls les tests unitaires valident le comportement. À rouvrir si nouvelle fault dans
  crash.log malgré le correctif, y compris avec un site natif différent.

## Dernière session (2026-12-17)

# Session du 2026-12-17 (travaux des 08 et 09/12)

## Décisions prises
- Seconde cible OpenCode (bouton « Toujours autoriser »), activable avec Claude ou seule.
- Pastille : visible si la cible est activée ; un clic bascule sans la masquer.
- Règles Ruff fixées (E4,E7,E9,F) dans pyproject.toml.

## Livrables produits ou modifiés
- Interface refondue, stats par outil, pastilles : commit c44e4eb, release v2.6.0 publiée
- pyproject.toml : version alignée (2.6.0) et lint stabilisé (cb5bd08), Lint et Tests verts en CI
- roadmap_opencode.md : phases 1 et 2 terminées

## Hypothèses validées / invalidées
- VALIDE : détection et clic OpenCode, exe v2.6.0 (tests manuels confirmés par l'utilisateur)
- INVALIDE : l'échec du lint venait du code -> il venait des nouvelles règles par défaut de Ruff
- EN ATTENTE : absence de crash access violation sur session longue

## Prochaine étape exacte
Lancer une session longue (plusieurs heures, autoclick actif) puis contrôler crash.log et session.lock.

## Question bloquante pour la session suivante
Aucune
