# Contexte — autoclaude

## Objectif (immuable sauf décision explicite)
Outil Python qui détecte et clique automatiquement sur les boutons de confirmation récurrents de Claude Code, pour donner plus d'autonomie à l'IA sans interrompre son flux de travail.

## Stack / contraintes techniques (stable, rarement modifié)
Python 3.10+, CustomTkinter (UI), OpenCV/mss (détection d'image), PyInstaller (packaging)

## État actuel (réécrit intégralement à chaque /close)
Release v2.7.0 publiée (CI verte) : autoclick Claude Code et OpenCode, réponse « (Recommandé) » aux
questions à choix. Non publié : garde « Blocked by auto mode », bouton « Yes, allow », seuils dédiés,
correctif Submit ; à valider en réel puis publier en v2.7.1. Correctif crash access violation
(v2.5.11) : aucune fault dans crash.log le 2026-12-17, session longue P1 non close.

## Décisions structurantes (append only — 10 entrées max, archiver au-delà)
- 2026-07-19 : Persistance des badges par titre de fenêtre (hwnd non stable entre sessions) ;
  restauration au démarrage uniquement si la fenêtre existe encore.
- 2026-07-19 : Crash tk86t.dll causé par les cycles withdraw/deiconify + geometry non
  throttlés de ModelBadge ; corrigé en réutilisant le pattern anti-crash de StatusOverlay
  (throttle 4s, geometry conditionnel, reassert_topmost). Logs de crash instrumentés
  (marqueur de session horodaté, sentinelle session.lock) pour rendre tout futur crash
  analysable.
- 2026-07-21 : Badge modèle redimensionné (80x26px) et rendu semi-transparent (alpha 0.65)
  sur demande esthétique ; changement purement visuel, sans impact sur le correctif
  anti-crash tk86t.dll.
- 2026-07-21 : Crash access violation résiduel identifié dans AutoclickWorker (double capture
  GDI mss+cv2/pyautogui + screeninfo en boucle serrée depuis thread secondaire) ; corrigé par
  cache TTL 30s sur get_all_monitors() et suppression du fallback pyautogui/screeninfo quand
  mss+cv2 disponible.
- 2026-08-05 : CI Lint en échec (import Mock inutilisé, Ruff F401) ; corrigé sans impact
  fonctionnel.
- 2026-08-10 : Publication de la release GitHub v2.5.12 (tag + `AutoClaude.exe`), absente
  jusqu'ici. Premier build publié cassé (dépendances de build non installées, customtkinter
  manquant) ; corrigé et asset remplacé. Procédure de build validée : toujours installer
  requirements.txt avant `python build.py` et contrôler warn-AutoClaude.txt avant publication.
- 2026-12-08 : OpenCode ajouté comme seconde cible (v2.6.0) ; capture et clic sérialisés par un
  verrou partagé ; une pastille par cible, masquée seulement par le bouton Désactiver.
- 2026-12-09 : Règles Ruff fixées à E4,E7,E9,F ; les défauts de Ruff changent selon la version.
- 2026-12-17 : La cible Claude répond aux questions à choix (option « (Recommandé) » puis
  « Submit answers ») ; seuils dédiés 0,83 car le rendu du texte varie avec la largeur du panneau.
- 2026-12-17 : Garde, sur décision de l'utilisateur : aucun clic automatique sur un écran
  « Blocked by auto mode » (le contrôle du mode auto n'est jamais contourné) ; bip et message.
