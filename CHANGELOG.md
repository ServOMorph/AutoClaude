# Changelog

Toutes les modifications notables de **AutoClaude** sont documentées dans ce fichier.

Le format suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

## [Non publié]

### Ajouté

- **Garde « Blocked by auto mode »** — sur un écran où le mode auto a bloqué une commande, aucun clic automatique : bip et message sur la carte Claude. Les autres écrans restent surveillés.
- **Bouton « Yes, allow… »** de Claude Code reconnu (autorisation pour la session), sous la garde.

### Corrigé

- « (Recommandé) » non détecté quand le panneau a une autre largeur : seuil propre à ce libellé (0,83).
- Envoi « Submit answers » non trouvé après la sélection : seuil propre (0,83) et attente portée à 6 s.

## [2.7.0] — 2026-12-17

### Ajouté

- **Réponse aux questions à choix de Claude Code** — sans bouton de confirmation à l'écran, la cible Claude Code coche l'option « (Recommandé) » d'une question en attente puis la valide. Les questions déjà répondues sont ignorées. Libellé français uniquement.

### Corrigé

- Lint en CI : règles Ruff fixées dans `pyproject.toml`.

## [2.6.0] — 2026-12-08

### Ajouté

- **Prise en charge d'OpenCode** — seconde cible d'autoclick (bouton « Toujours autoriser », `assets/yes_opencode.png`), activable seule ou en même temps que Claude Code. Un verrou partagé sérialise capture d'écran et clic entre les deux.
- **Indicateur flottant OpenCode** (« OC »), en plus de celui de Claude Code (« CL »).
- **Statistiques par outil** — journal distinct (`click_stats_opencode.json`), un onglet par outil dans la fenêtre d'analyse. L'historique Claude existant est conservé tel quel.

### Modifié

- **Interface refondue** — fenêtre compacte (480×700), une carte par outil avec état et compteur, sections Automatisation / Protection / Outils, nouvelle palette.
- **Indicateurs flottants** — pastilles arrondies discrètes. Elles apparaissent à l'activation depuis la fenêtre, restent affichées (grisées) quand on arrête par un clic dessus ou par Esc, et disparaissent avec le bouton Désactiver de la fenêtre.
- **Remise à zéro des compteurs** — déplacée dans la fenêtre d'analyse, limitée à l'onglet affiché, avec confirmation par second clic.

### Corrigé

- Le bouton « Fermer » de la fenêtre d'analyse était ajouté une nouvelle fois à chaque changement de période.
- Désactiver pendant le délai précédant un clic annule désormais ce clic.
- Version de `pyproject.toml` réalignée sur celle de l'application.

## [2.5.12] — 2026-08-05

### Corrigé

- **CI Lint en échec** — import `Mock` inutilisé dans `tests/unit/test_window_tracker.py` (Ruff F401, bloquant). Import retiré, `patch` reste utilisé dans le fichier.

## [2.5.11] — 2026-07-21

### Corrigé

- **Crashes access violation dans le worker de détection** — deux moteurs de capture GDI (mss+cv2 puis pyautogui/screeninfo) s'enchaînaient à chaque tick (0.5s) quand le bouton n'était pas détecté, avec `screeninfo` interrogeant l'API Win32 en boucle serrée depuis un thread secondaire. Corrigé : `detector.locate()` n'utilise plus le fallback pyautogui/screeninfo quand mss+cv2 est disponible, et `monitors.get_all_monitors()` met désormais en cache la liste des moniteurs (TTL 30s) au lieu de la requêter à chaque appel.

## [2.5.10] — 2026-07-21

### Modifié

- **Badge modèle plus discret** — cadre réduit (140x50 → 80x26px, `corner_radius` 10 → 6, padding 10/5 → 4/2px, police 13 → 11), fond semi-transparent (`MODEL_BADGE_ALPHA = 0.65` via `-alpha` sur la fenêtre).

## [2.5.9] — 2026-07-19

### Corrigé

- **Crash access violation tk86t.dll lié aux badges modèle** — `ModelBadge` déclenchait des cycles `withdraw`/`deiconify` et des appels `geometry()` non throttlés à chaque tick de suivi (800 ms), reproduisant la cause connue du crash déjà corrigée pour `StatusOverlay`. Corrigé en réutilisant le même pattern : throttle 4s sur les transitions de visibilité, `geometry()` conditionné à un changement de position réel, `reassert_topmost` Win32 après `deiconify`, annulation du `after()` de suivi à la destruction du badge.

### Ajouté

- **Logs de crash exploitables** — `run.py` écrit un marqueur de session horodaté (date, PID, version) dans `crash.log` avant d'activer `faulthandler`, permettant de dater et corréler chaque crash natif. Une sentinelle `session.lock` détecte au démarrage suivant qu'une session précédente s'est terminée anormalement. `crash.log` est purgé au-delà de 1 Mo. `ModelBadge` logge désormais ses transitions de visibilité (INFO) et ses erreurs internes (ERROR avec stack) au lieu de les avaler silencieusement.

## [2.5.8] — 2026-07-19

### Ajouté

- Finalisation de la fonctionnalité badge modèle Claude : roadmap `roadmap_model_badge.md` archivée dans `_archives/` (3/3 phases [FAIT]), documentation (`README.md`, `DOCS/ARCHITECTURE.md`) mise à jour pour refléter l'attachement fenêtre, le multi-badges et la persistance.

## [2.5.7] — 2026-07-18

### Ajouté

- **Badge overlay modèle Claude** — overlay violet foncé attaché à une fenêtre VSCode+Claude Code, affichant le modèle actif (Haiku/Sonnet/Opus/Fable).
  - `src/ui/overlays/model_badge.py` : `ModelBadge` (CTkToplevel sans bordure, topmost), drag & drop au clic gauche, menu contextuel clic droit (changer modèle / supprimer).
  - `src/core/window_tracker.py` : énumération des fenêtres VSCode (Win32 `EnumWindows`, filtre classe/titre), suivi position/existence/minimisation par hwnd (`WindowTracker`), dégradation progressive hors Windows.
  - Attachement fenêtre : le badge suit la fenêtre VSCode ciblée (position relative maintenue, polling léger), se masque si elle est minimisée/fermée/cloakée (réutilise `is_cloaked` de `virtual_desktop.py`), réapparaît sinon.
  - `src/ui/dialogs/model_badge_picker.py` : dialogue de sélection (fenêtre VSCode cible + modèle initial) déclenché par le bouton "Créer un badge modèle" dans `app.py`.
  - Multi-badges (un par fenêtre VSCode), persistance dans `~/.autoclaude/settings.json` (`model_badges` : titre fenêtre, position relative, modèle) et restauration au démarrage si la fenêtre existe encore.
  - `src/config/constants.py` : constantes `MODEL_BADGE_WIDTH`, `MODEL_BADGE_HEIGHT`, `MODEL_BADGE_COLOR`, `MODEL_BADGE_TEXT_COLOR`.
  - 32 nouveaux tests unitaires (badge, window_tracker, dialogue, intégration app/settings).

## [2.5.6] — 2026-07-17

### Corrigé

- **Crash `access violation` persistant sur sessions longues (> 1h), malgré le passage à Tk 8.6.15 (v2.5.4)** — le crash continuait de se produire (6 nouveaux dumps `crash.log` sur le runtime Python 3.13, dernier après ~1h19 de session autoclick active). Nouveau diagnostic : le garbage collector Python peut finaliser des objets Tk (`CTkFont`, `Variable`, images…) depuis un thread secondaire — l'interpréteur Tcl étant lié à son thread créateur, cela corrompt son état natif et provoque un crash différé, aléatoire, dans `tk86t.dll`, indépendamment de la version de Tk. Deux vecteurs identifiés : le `gc.collect()` explicite exécuté toutes les 5 min dans le thread `HealthMonitor` (`src/core/health_monitor.py`), et le gc automatique déclenché dans le thread `AutoclickWorker` par les allocations numpy répétées (`src/core/detector.py`, toutes les 0,5s) — ce qui explique la corrélation avec les sessions actives longues.
  - `run.py` : `gc.disable()` au démarrage — désactive le gc générationnel automatique (le comptage de références continue de libérer la grande majorité des objets normalement).
  - `src/ui/app.py` : `gc.collect()` explicite, planifié via `after()` toutes les 60s, **dans le thread principal Tk** — centralise toutes les finalisations d'objets Tk dans le bon thread.
  - `src/core/health_monitor.py` : retrait du `gc.collect()` du thread watchdog (déplacé dans le thread principal, voir ci-dessus).

### Amélioré

- **Bruit de threads OpenCV** — `cv2.setNumThreads(1)` (`src/core/detector.py`) : le pool de threads interne d'OpenCV (~20 threads) était inutile pour un `matchTemplate` sur une capture d'écran et déclenchait en continu le warning "Threads élevés" du HealthMonitor. Seuil d'alerte du HealthMonitor ajusté de 20 à 30 (baseline réelle observée).

---

## [2.5.5] — 2026-07-12

### Corrigé

- **Détection d'image totalement inopérante sur environnement Python neuf** — après installation d'une nouvelle version de Python (venv reconstruit à froid), `opencv-python`, `mss` et `screeninfo` étaient marqués "optionnels" et commentés dans `requirements.txt`, donc jamais installés. Sans OpenCV, `pyautogui.locateOnScreen(confidence=...)` lève `NotImplementedError`, non rattrapé par le `except TypeError` existant dans `_pyautogui_single`/`_pyautogui_multimonitor` (`src/core/detector.py`) : tous les backends de détection tombaient à `None` silencieusement.
  - `requirements.txt` : `opencv-python`, `mss`, `numpy`, `screeninfo` déplacés en dépendances requises (ne sont plus de simples optimisations — leur absence casse la détection).
  - `src/core/detector.py` : `except (TypeError, NotImplementedError)` pour un vrai fallback dégradé (sans seuil de confiance) quand OpenCV est absent, au lieu d'un échec silencieux.

---

## [2.5.4] — 2026-07-08

### Corrigé

- **Crash aléatoire sur sessions longues (`access violation` natif)** — diagnostic via `faulthandler` (déjà actif dans `run.py`, sortie `~/.autoclaude/logs/crash.log`) : 84 crashs capturés, tous avec la même signature : le thread principal meurt dans `tkinter.mainloop`, à l'intérieur de `tk86t.dll` version **8.6.12** (bug connu de cette version de Tk, livrée avec Python 3.11). Les snapshots santé (RSS/handles/threads) confirment qu'il ne s'agit pas d'une fuite de ressources — ils plafonnent sur toute la durée des sessions observées. Le ralentissement système parfois observé juste avant le crash est corrélé aux switchs de bureaux virtuels (contexte déclencheur), pas à une accumulation en mémoire.
  - **Correctif** : passage du runtime à **Python 3.13** (Tk 8.6.15). L'exécutable distribué (`AutoClaude.exe`, build PyInstaller) embarque désormais `tk86t.dll` 8.6.15 au lieu de 8.6.12.
  - Build à réaliser depuis un venv Python 3.13 (`.venv`) pour que PyInstaller embarque la bonne version de Tk — voir `requires-python` dans `pyproject.toml`, classifieur 3.13 ajouté.

---

## [2.5.3] — 2026-07-05

### Corrigé

- **Overlay fantôme persistant (Win+Tab, bureau virtuel, plein écran/pygame)** — l'approche précédente (détecter le changement de bureau via GUID puis réagir) laissait passer plusieurs cas, notamment l'ouverture d'une fenêtre plein écran (pygame). Remplacée par une boucle de réaffirmation continue (`_keep_visible`, 800 ms) qui ne dépend plus de détecter la cause :
  - `reassert_topmost` (nouveau, `src/core/virtual_desktop.py`) : `SetWindowPos(HWND_TOPMOST, NOACTIVATE)` Win32 direct à chaque tick — corrige la perte de z-order face à une fenêtre plein écran. `attributes("-topmost", True)` côté Tk est un no-op quand l'attribut est déjà vrai, d'où la nécessité de l'appel Win32.
  - `is_cloaked` (DWM) déclenche un remap `withdraw`/`deiconify` throttlé à 4 s si l'overlay est réellement masqué — couvre Win+Tab, bureaux virtuels et plein écran.
  - Suppression du tracking GUID (`IsWindowOnCurrentVirtualDesktop`, `EnumWindows`, suivi de bureau courant) devenu inutile, réduisant la surface de code fragile sur ce chemin.

---

## [2.5.2] — 2026-06-14

### Corrigé

- **Clic fantôme à la position d'origine** — après avoir cliqué le bouton détecté, la souris retournait à sa position initiale *et effectuait un clic* à cet endroit. Suppression du clic de retour (`click_and_return`) : seul le déplacement visuel est conservé.
- **Overlay fantôme Win+Tab (même bureau)** — Task View cloake les fenêtres sans changer leur GUID de bureau ; ni `IsWindowOnCurrentVirtualDesktop` ni `fg_changed` ne détectaient cet état. Ajout d'un 3ᵉ signal : `DwmGetWindowAttribute(DWMWA_CLOAKED)` sur le HWND de l'overlay lui-même — déclenche un remap dès que la fenêtre est cloakée par le DWM (retour sur le même bureau inclus).
- **Overlay fantôme fenêtre sans GUID au premier plan** — `current_desktop_id()` renvoyait `None` quand `GetForegroundWindow()` n'avait pas de GUID exploitable (console, fenêtre cloakée, animation de transition), bloquant `fg_changed`. Ajout d'un fallback `EnumWindows` : on cherche n'importe quelle fenêtre normale visible sur le bureau courant, dont le GUID est toujours fiable.
- **Remap en chevauchement lors de switchs rapides** — garde `_remap_in_progress` empêche un nouveau `withdraw` de partir pendant qu'un `deiconify` est encore en attente.

---

## [2.5.1] — 2026-06-14

### Amélioré

- **Clic retour position** — après avoir cliqué sur le bouton détecté, la souris retourne à sa position d'origine et effectue un clic à cet endroit, évitant le survol persistant sur le bouton

### Corrigé

- **Imports `src.config.constants`** — correction des imports `config.constants` → `src.config.constants` dans `autoclick_service.py` et `detector.py` (erreur de démarrage à la régression)

### Documentation

- README : section "Comportement après clic" — description des 3 étapes post-détection

---

## [2.5.0] — 2026-06-14

### Ajouté

- **CI/CD GitHub Actions** — Deux workflows automatisés :
  - `tests.yml` : tests sur Windows (Python 3.10, 3.11, 3.12) avec couverture de code
  - `lint.yml` : linting strict avec ruff (gate bloquant), black et mypy (informationnel)
  - 42 tests passent, 0 avertissements ruff

### Amélioré

- **Overlay bureaux virtuels** — détection dual-signal plus robuste :
  - Anti-loop : si la première détection échoue, fallback vers signal secondaire (GUID fenêtre au premier plan)
  - Réduit les faux positifs lors de changements de bureau rapides
  - Poll interval 1500ms → 1000ms pour meilleure réactivité

- **Sécurité** : audit complet du code (pip-audit : 0 CVE) + normalisation des symlinks dans `ClaudeMdProtector` (`.resolve()`)

### Corrigé

- **Texte corrompu** dans CONTRIBUTING.md

### Notes techniques

- Migration `config.py` (racine) → `src/config/constants.py` — résout le shadowing du namespace Python
- 27 imports inutilisés auto-fixés (ruff)

---

## [2.4.9] — 2026-06-13

### Corrigé

- **Overlay « fantôme » lors d'un changement de bureau virtuel Windows** — l'indicateur flottant (`overrideredirect` + topmost) restait collé à son bureau d'origine en passant d'un bureau virtuel à l'autre : il apparaissait translucide et non cliquable sur le nouveau bureau, obligeant à le désactiver puis réactiver. L'overlay détecte désormais le changement de bureau et se déplace automatiquement vers le bureau actif.
  - Nouveau module `src/core/virtual_desktop.py` : wrapper ctypes minimal autour de l'API COM documentée `IVirtualDesktopManager` (`IsWindowOnCurrentVirtualDesktop`, `GetWindowDesktopId`, `MoveWindowToDesktop`).
  - Détection robuste via le GUID de bureau de la fenêtre au premier plan (la VD manager ne traque pas fiablement les fenêtres `overrideredirect`).
  - Déplacement via `MoveWindowToDesktop` — **sans cycle map/unmap**, évitant le chemin fragile à l'origine du crash `tk86t.dll` (cf. v2.4.8). Repli withdraw/deiconify uniquement si le déplacement échoue.
  - Dégradation progressive : sans support COM, la fonctionnalité est simplement ignorée.

---

## [2.4.8] — 2026-06-12

### Corrigé

- **Crash natif tk86t.dll (access violation 0xc0000005)** — les plantages aléatoires, systématiquement loggés dans le journal Windows (Event ID 1000, offset `0xeb0a`), avaient trois déclencheurs identifiés notamment lors des switchs de bureaux virtuels :
  - **Appels Tk inter-threads** : `_on_autoclick` et `_on_service_stopped` appelaient `self.after(0, ...)` depuis le thread `AutoclickWorker`. Remplacé par une `queue.Queue` vidée dans `_poll_ui_queue()` (toutes les 100 ms, thread principal) — 100 % thread-safe.
  - **FlashIndicator map/unmap répété** : `deiconify()`/`withdraw()` à chaque clic (`DEBUG_COMPTEUR=True`) généraient des événements `WM_WINDOWPOSCHANGED` qui stressent exactement le chemin fragile de Tk lors d'un changement de bureau. Remplacé par `attributes("-alpha", 0.0/1.0)` — la fenêtre reste mappée en permanence.
  - **`_keep_on_top` périodique** : appel `lift()` + `-topmost` toutes les 5 s sur une fenêtre potentiellement cloakée. Supprimé ; le topmost est persistent — rebind uniquement sur `<Map>` pour le récupérer après `deiconify`.
- **Forensique crash** : `faulthandler.enable()` activé au démarrage vers `~/.autoclaude/logs/crash.log` — capture la stack Python native au prochain crash éventuel.

---

## [2.4.7] — 2026-06-07

### Ajouté

- **Retour souris après clic** : la position de la souris est sauvegardée avant chaque clic, puis restaurée automatiquement après — l'utilisateur retrouve son curseur là où il l'avait laissé.

### Corrigé

- **Graphique 30 jours illisible** : n'affiche plus les 30 étiquettes `dd/mm` superposées, mais 1 étiquette tous les 5 jours (~6 étiquettes lisibles).
- **Spec PyInstaller** : chemin icône corrigé (`assets/Icone AutoClaude.ico`) — le build ne plantait plus sur `assets/logo.ico` inexistant.

---

## [2.4.6] — 2026-04-27

### Corrigé

- **FlashIndicator CTkToplevel crash** : changé en `tk.Toplevel` pur pour éviter les erreurs RGBA (`#ffffff22`) sur systèmes où customtkinter échoue. `DEBUG_COMPTEUR=True` fonctionne maintenant sans crash.

---

## [2.4.5] — 2026-04-27

### Corrigé

- **Crash long-run (sessions de plusieurs heures)** : suite de fixes ciblés sur l'accumulation de ressources Win32/GDI :
  - **`FlashIndicator` réutilisable** : un seul `CTkToplevel` partagé pour tous les flashs au lieu d'en créer/détruire un par clic. Évite la fuite progressive de HWND et de références dans `AppearanceModeTracker`/`ScalingTracker` de customtkinter sur sessions longues.
  - **`_keep_on_top` paresseux** : ne fait plus d'appel `lift()`/`-topmost` quand l'overlay est masqué (`winfo_viewable()`), et passe l'intervalle de 2s → 5s. Économise des milliers d'appels Win32 inutiles par session.
  - **Instance `mss` persistante** : le détecteur partage une seule instance MSS au lieu d'en allouer/désallouer une à chaque détection (toutes les 0.5s). Évite la fragmentation du pool de GDI handles. En cas d'erreur, l'instance est jetée et recréée au prochain appel.
  - **`gc.collect()` périodique** : forcé toutes les 5min par le HealthMonitor. Tk/customtkinter laissent traîner des références circulaires (callbacks `after`, widget→master) que le GC cyclique de Python ne récupère pas immédiatement.
  - **Polling 1s du compteur supprimé** : `ClickCounter._schedule_refresh` était redondant (déjà rafraîchi par `_refresh_click_ui` après chaque clic). Économise 3600 appels `after()` par heure.

---

## [2.4.4] — 2026-04-26

### Corrigé

- **Debug circle timing** : cercle rouge dessiné AVANT le clic au lieu d'après. Permet de vérifier visuellement la position cible avant exécution du clic.

---

## [2.4.3] — 2026-04-26

### Ajouté

- **Configuration fine-tuning** : variables `CONFIDENCE_THRESHOLD`, `PRE_CLICK_DELAY`, `COOLDOWN_DURATION`, `DEBUG_COMPTEUR` maintenant tuneables dans `config.py` sans toucher au code
- **Documentation des problèmes connus** : guide complet pour comptage imprécis, faux positifs, non-détection avec solutions

### Modifié

- **Detection strictness configurable** : `CONFIDENCE_THRESHOLD` (défaut 0.90) remplace hardcoded 0.8, réduit faux positifs sur bleu
- **Pre-click stabilization** : ajouté `PRE_CLICK_DELAY` (défaut 1.0s) après détection avant clic, assure bouton prêt
- **README expansion** : tableau de config, troubleshooting, exemples pratiques

---

## [2.4.2] — 2026-04-26

### Corrigé

- **Re-clic fantôme après disparition du bouton** : le bouton s'affichait encore pendant la boucle suivante et était re-cliqué à une position désormais vide. Ajouté cooldown de 3 secondes après chaque clic — pendant ce délai, la détection est ignorée. Permet au bouton de complètement disparaître avant relance de la détection.

---

## [2.4.1] — 2026-04-26

### Corrigé

- **Double-click bug — sleep duration insufficient** : v2.4.0 utilisait `sleep(1.0)` post-clic, mais Claude Code met >1.2s à traiter et fermer le bouton. Augmenté à `sleep(2.0)`. Root cause validée en production : 1.0s = button still visible, detected again → 2nd click on stale position.

---

## [2.4.0] — 2026-04-26

### Corrigé

- **Double-click bug** : compteur comptait 2x les clics — `sleep(0.4)` après clic insuffisant pour laisser bouton disparaître. Passé à `sleep(1.0)` post-clic. Root cause: 0.4s sleep + 280ms locate() = 680ms, but button stays visible >700ms
- **Crash long-run** : cache `_total_on_disk` en mémoire pour éviter la relecture JSON à chaque clic ; pruning des événements au-delà de 365j ; `_keep_on_top` s'arrête proprement si widget détruit (`winfo_exists()`)
- **Détection échouée après premier clic** : état hover du bouton empêchant la re-détection — `move_away()` utilise maintenant un déplacement relatif <50px
- **Interval=150s sauvegardé** : `settings.json` avait `interval: 150` ce qui ralentissait la détection — resetté à 0,5s par défaut
- **Lien GitHub** : URL mise à jour vers `https://github.com/ServOMorph/AutoClaude`
- **Version logging** : logs affichaient "vAutoClaude" au lieu de "v2.4.0" — importé VERSION constant correctement

### Ajouté

- **Tests unitaires** : 42 tests (`test_click_stats.py` 12 tests + `test_status_overlay.py` 9 tests), isolation via fixture tmp_path
- **Analytics fenêtrées** : 5 vues temporelles — Aujourd'hui, 7j, 30j, 12m, Tout
- **`daily_totals` persistés** : dict multi-année dans click_stats.json, jamais purgé
- **Bandeau de statistiques** : Total, Moy/jour actif, Record, Jours actifs
- **Bouton Fermer** : dans la fenêtre analyses

### Modifié

- **requirements.txt** : psutil ajouté (dépendance obligatoire Health Monitor)
- **ROADMAP.md** : déplacé de DOCS/ → racine, Phase 10-11 expansion documentée
- **README.md** : analytics périodes correctes, date mise à jour, assets harmonisés
- **OverlayToggle** : déplacé sous le bouton Activer
- **Lambda leak** : refactorisé `_on_autoclick` pour éviter lambdas par clic

---

## [2.3.0] — 2026-04-25

### Ajouté

- **Overlay flottant always-on-top** (`StatusOverlay`) en bas-gauche, cliquable pour activer/désactiver autoclick sans revenir à la fenêtre principale
- **Overlay draggable** avec persistance de la position (`overlay_x`, `overlay_y` dans settings.json)
- **OverlayToggle** : switch dans l'UI pour afficher/masquer l'overlay
- **Analytics améliorées** : sélecteur 5 périodes (Aujourd'hui/7j/30j/12m/Tout), stats chiffrées (total, moyenne, record, jours actifs), graphes avec labels lisibles et couleurs hiérarchisées
- **Logger centralisé** (`src/core/logger.py`) : rotation 5 Mo × 3 fichiers dans `~/.autoclaude/logs/`
- **Health Monitor** (`src/core/health_monitor.py`) : snapshot psutil toutes les 5 min (RSS, handles, threads), alertes si dépassement seuils
- **Auto-restart service** (`_run_with_restart`) : jusqu'à 3 tentatives de redémarrage sur exception inattendue
- **Buffer click_stats** : flush every 20 clics ou 60s (I/O −95% vs read-write à chaque clic)
- **Listener idempotence** : guard `_started` pour éviter double-démarrage (`InputListener.start()`)
- **Hook `report_callback_exception`** : log audit des exceptions Tk silencieuses au lieu de crash
- **Libération matplotlib** : `plt.close()` + `CTkImage = None` + handler destroy à la fermeture analytics
- **PyInstaller build** : `AutoClaude_v2.3.0.exe` (120 Mo), release GitHub, notes complètes

---

## [2.0.0] — 2026-04-23

### Ajouté

- **Architecture modulaire** : `src/core/` (détection, clic, listener, service), `src/ui/` (app, composants, dialogs, overlays), `src/security/` (ClaudeMdProtector), `src/config/` (constantes, settings)
- **Interface CustomTkinter** : mode sombre, charte graphique SéréniaTech (couleurs, typographie)
- **Composants UI** : Header (logo + lien website), WarningBanner, ActivateButton (pill-shaped toggle), ProtectionButton (Protéger/Retirer), ClickCounter (compteur + reset), Footer
- **ClaudeMdProtector** : injection de restrictions dans `.claude/CLAUDE.md` du projet sélectionné (marqueurs `AUTOCLAUDE_GUARD:START/END`)
- **Persistance settings** : fichier JSON `~/.autoclaude/settings.json` pour interval, auto_stop, overlay_x/y, etc.
- **Compteur de clics** : affichage temps réel + reset confirm dialog
- **Point d'entrée minimal** : `run.py` réduit à 4 lignes (import + mainloop)

### Modifié

- **Refactoring v1** : `run.py` monolith éclaté en modules cohérents (core + ui + security)

---

## [1.0.0] — 2026-04-23

Version initiale — CLI-based autoclick tool.

### Ajouté

- **Détection d'image** : template matching multi-moniteur via mss + OpenCV, fallback pyautogui
- **Clic automatique** : pyautogui.click + module `outils/` (integration avec custom scripts)
- **Input listeners** : clavier ESC (pynput) pour arrêt, souris `--auto-stop` (déplacement > 50px)
- **CLI argparse** : flags `--image`, `--interval`, `--auto-stop`
- **Gestion moniteurs** : `get_all_monitors()` pour multi-écran

---

[Unreleased]: https://github.com/ServOMorph/AutoClaude/compare/v2.3.0...HEAD
[2.3.0]: https://github.com/ServOMorph/AutoClaude/compare/v2.0.0...v2.3.0
[2.0.0]: https://github.com/ServOMorph/AutoClaude/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/ServOMorph/AutoClaude/releases/tag/v1.0.0
