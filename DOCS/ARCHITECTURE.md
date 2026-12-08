# Architecture AutoClaude v2.6

## Vue d'ensemble

```
AutoClaude/
├── run.py                  # Point d'entrée (4 lignes)
├── assets/
│   ├── yes.png             # Template Claude Code
│   ├── yes_opencode.png    # Template OpenCode
│   └── Icone AutoClaude.*  # Logo et icône
├── src/
│   ├── config/
│   │   ├── constants.py    # Constantes globales (couleurs, paths, URLs, fenêtre)
│   │   └── settings.py     # Persistance JSON (~/.autoclaude/settings.json)
│   ├── core/
│   │   ├── targets.py      # Définition des cibles (Claude Code, OpenCode)
│   │   ├── click_stats.py  # Journal des clics par cible
│   │   ├── monitors.py     # Énumération des moniteurs
│   │   ├── detector.py     # Détection image par template matching
│   │   ├── clicker.py      # Clic souris
│   │   ├── listener.py     # Écoute clavier/souris (Esc, auto-stop)
│   │   ├── autoclick_service.py  # Orchestration thread + événements
│   │   ├── health_monitor.py     # Watchdog stabilité (threads, mémoire)
│   │   ├── virtual_desktop.py    # Détection cloak DWM, bureaux virtuels (Win32)
│   │   └── window_tracker.py     # Énumération/suivi fenêtres VSCode (Win32 EnumWindows)
│   ├── security/
│   │   └── claude_md_protector.py  # Injection restrictions dans .claude/CLAUDE.md
│   └── ui/
│       ├── theme.py        # Palette SéréniaTech + fonts CTk
│       ├── app.py          # Fenêtre principale AutoClaudeApp
│       ├── components/
│       │   ├── header.py
│       │   ├── warning_banner.py
│       │   ├── target_card.py
│       │   ├── overlay_toggle.py
│       │   ├── protection_button.py
│       │   └── footer.py
│       ├── dialogs/
│       │   ├── folder_picker.py
│       │   ├── analytics_window.py
│       │   └── model_badge_picker.py    # Sélection fenêtre VSCode + modèle
│       └── overlays/
│           ├── status_overlay.py        # Pastille flottante, une par cible
│           ├── flash_indicator.py       # Cercle rouge debug clic
│           └── model_badge.py           # Badge modèle attaché à une fenêtre VSCode
└── DOCS/
```

## Flux d'exécution

```
run.py
  └── AutoClaudeApp (CTk)
        ├── un AutoclickService par cible active
        │     ├── InputListener (thread)   ← Esc / auto-stop
        │     └── _run() (thread daemon)
        │           └── loop: [verrou] detector.locate() → clicker.click_and_return()
        │                     → click_stats.increment(cible)
        └── ClaudeMdProtector.apply()      ← sur demande utilisateur
```

## Décisions techniques

### Détection image — dégradation progressive

`detector.locate()` essaie les backends dans cet ordre :

| Priorité | Backend | Condition |
|----------|---------|-----------|
| 1 | `outils.image_finder` | Module custom présent |
| 2 | `mss` + `cv2` | Les deux importables |
| 3 | `pyautogui` multi-moniteur | `screeninfo` disponible |
| 4 | `pyautogui` simple | Fallback minimal |

Chaque backend est importé au chargement du module avec `try/except` silencieux. L'absence d'une dépendance optionnelle ne bloque jamais.

### Thread daemon + threading.Event

`AutoclickService` lance son thread en mode `daemon=True` — la VM Python peut quitter sans rejoindre le thread. L'arrêt propre passe par `threading.Event.set()`, testé à chaque itération de la boucle de détection.

### Séparation UI / service

`AutoClaudeApp` ne contient aucune logique de détection. Elle instancie `AutoclickService` avec des callbacks (`on_click`, `on_counted`, `on_stop`). Ceux-ci s'exécutent dans le thread worker et déposent leur travail dans une `queue.Queue`, vidée par le thread principal Tk. `on_stop` ignore un ancien worker si la cible a été relancée entre-temps.

L'application est la seule source de vérité : cartes et indicateurs ne font qu'afficher l'état et transmettre les demandes.

### Plusieurs cibles — verrou partagé

Chaque cible a son service et son thread, mais `_ACTION_LOCK` sérialise la capture d'écran et le clic : l'instance `mss` est partagée (handles GDI) et la souris est unique. Le verrou est tenu de la détection au clic, délai `PRE_CLICK_DELAY` compris.

### Statistiques par cible

`click_stats.json` (Claude Code, nom historique conservé : aucune migration) et `click_stats_opencode.json`. Chaque fichier contient `total`, `events` (365 jours) et `daily_totals` (jamais purgé).

### Visibilité des indicateurs

`AutoClaudeApp._pinned` retient les cibles activées depuis la fenêtre. Un indicateur est visible si sa cible y figure et si l'option « Indicateurs flottants » est cochée. Arrêter par un clic sur l'indicateur ou par Esc ne l'en retire pas ; le bouton Désactiver de la fenêtre le retire. Les coins arrondis utilisent `-transparentcolor`.

### Persistance paramètres

`src/config/settings.py` lit/écrit `~/.autoclaude/settings.json`. Aucun chemin absolu personnel dans le code source — `Path.home()` est résolu à l'exécution.

### Badge modèle Claude — attachement fenêtre

`window_tracker.py` isole les appels Win32 (`EnumWindows`, `GetWindowRect`, `IsWindow`, `IsIconic`) derrière une dégradation progressive (`sys.platform != "win32"` → `None`/`False`/liste vide). `WindowTracker` compose ces primitives et réutilise `is_cloaked()` de `virtual_desktop.py` pour détecter les fenêtres masquées par changement de bureau virtuel.

`ModelBadge` (`model_badge.py`) suit sa fenêtre cible par polling léger (`MODEL_BADGE_POLL_MS`, pattern `OVERLAY_POLL_MS`) : repositionnement relatif si visible, `withdraw()`/`deiconify()` sinon — volontairement plus simple que le remap anti-fantôme de `StatusOverlay` (pas de suivi actif inter-bureaux, le badge se contente de refléter l'état de sa fenêtre parente).

La persistance (`settings["model_badges"]`) identifie chaque badge par **titre de fenêtre** (pas par hwnd, non stable entre sessions) : au démarrage, `AutoClaudeApp._restore_model_badges()` ne recrée un badge que si une fenêtre au titre correspondant est retrouvée via `list_vscode_windows()`.

## Dépendances

| Lib | Rôle | Obligatoire |
|-----|------|-------------|
| `customtkinter` | UI mode sombre | Oui |
| `Pillow` | Logo PNG dans CTk | Oui |
| `pyautogui` | Détection + clic fallback | Oui |
| `pynput` | Listener clavier/souris | Oui |
| `opencv-python` | Template matching précis | Oui |
| `mss` | Capture multi-moniteur | Oui |
| `numpy` | Traitement image cv2 | Oui |
| `screeninfo` | Énumération moniteurs | Oui |
