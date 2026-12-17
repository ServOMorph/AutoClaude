# AutoClaude

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/ServOMorph/AutoClaude/actions/workflows/tests.yml/badge.svg)](https://github.com/ServOMorph/AutoClaude/actions/workflows/tests.yml)
[![Lint](https://github.com/ServOMorph/AutoClaude/actions/workflows/lint.yml/badge.svg)](https://github.com/ServOMorph/AutoClaude/actions/workflows/lint.yml)
[![Version](https://img.shields.io/badge/version-2.7.0-blue.svg)](https://github.com/ServOMorph/AutoClaude/releases)

> **Conçu pour [Claude Code](https://claude.ai/code) et [OpenCode](https://opencode.ai)** — donne plus d'autonomie à l'assistant en cliquant automatiquement sur ses boutons de confirmation, sans interrompre son flux de travail.

Outil Python qui détecte et clique automatiquement sur un bouton récurrent à l'écran — avec une interface graphique CustomTkinter en mode sombre.

Pendant qu'il travaille, un assistant de code demande régulièrement une confirmation. AutoClaude surveille l'écran en arrière-plan et clique à ta place. Chaque outil s'active séparément, ou les deux en même temps :

| Outil | Bouton cliqué | Image cible |
|-------|---------------|-------------|
| Claude Code | « Yes » | `assets/yes.png` |
| OpenCode | « Toujours autoriser » | `assets/yes_opencode.png` |

> ⚠️ « Toujours autoriser » accorde dans OpenCode une autorisation **durable**, plus large qu'une validation ponctuelle. N'active la cible OpenCode que si tu l'acceptes.

> Développé par [SéréniaTech](https://serenia-tech.fr) · [GitHub](https://github.com/ServOMorph)

---

## 📹 Démo vidéo

[Regardez la présentation du projet](https://youtu.be/eXGs9HPtRxs?si=w-Hk8YcVxobJGU50)

---

## Fonctionnalités

- **Deux cibles** : Claude Code et OpenCode, activables indépendamment
- **Questions à choix de Claude Code** : coche l'option « (Recommandé) » puis clique sur « Submit answers » (libellé français uniquement)
- Détection d'image par template matching (OpenCV + mss), multi-moniteur
- Dégradation progressive : si une dépendance optionnelle manque, l'outil continue de fonctionner
- Arrêt via Esc ou fermeture de la fenêtre
- Protection de projet Claude Code via injection dans `.claude/CLAUDE.md`
- **Statistiques de clics par outil** : onglets Claude Code / OpenCode, périodes Aujourd'hui / 7 jours / 30 jours / 12 mois / Tout
- **Indicateurs flottants** : une pastille par outil, toujours au premier plan, pour arrêter ou relancer depuis n'importe quelle application
- **Badge modèle Claude** : overlay violet foncé attaché à une fenêtre VSCode, affiche le modèle actif (Haiku/Sonnet/Opus/Fable), suit la fenêtre et se masque avec elle, multi-badges, position et modèle persistés
- Logs rotatifs (`~/.autoclaude/logs/`) et watchdog de stabilité pour une utilisation longue durée
- Paramètres persistés localement (`~/.autoclaude/settings.json`)

---

## Installation

### Option 1 : Télécharger l'exécutable (Windows)

Télécharge `AutoClaude.exe` depuis la dernière [release](https://github.com/ServOMorph/AutoClaude/releases) et double-clique pour lancer. Aucune dépendance Python requise.

### Option 2 : Installation depuis le code source

```bash
# Cloner le dépôt
git clone https://github.com/ServOMorph/AutoClaude.git
cd AutoClaude

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python run.py
```

### Dépendances (installation depuis source)

**Obligatoires**

| Package | Rôle |
|---------|------|
| `pyautogui` | Détection et clic d'image (fallback) |
| `pynput` | Écoute clavier/souris |
| `customtkinter` | Interface graphique |
| `Pillow` | Affichage des images |
| `matplotlib` | Graphes d'analyse |
| `psutil` | Monitoring mémoire/stabilité |

**Optionnelles** (meilleures performances)

| Package | Rôle |
|---------|------|
| `opencv-python` | Template matching haute précision |
| `mss` | Capture multi-moniteur rapide |
| `numpy` | Traitement d'image (requis par OpenCV) |
| `screeninfo` | Énumération des moniteurs |

---

## Interface

![AutoClaude UI](assets/ui-screenshot.png)

---

## Utilisation

```bash
# Lancer l'interface graphique
python run.py
```

L'interface permet de :
1. **Activer / désactiver** chaque outil depuis sa carte (état et nombre de clics affichés)
2. **Afficher/masquer les indicateurs flottants**
3. **Choisir un dossier de projet** puis appliquer ou retirer la protection Claude Code
4. **Consulter les statistiques** et remettre à zéro le compteur d'un outil
5. **Créer un badge modèle**

### Indicateurs flottants

Une pastille (« CL » pour Claude Code, « OC » pour OpenCode) apparaît quand tu actives un outil depuis la fenêtre. Contour coloré et point vert : actif. Grisée : arrêté. Chaque pastille se déplace par glisser-déposer et sa position est mémorisée.

| Action | Pastille | Autoclick |
|--------|----------|-----------|
| Activer dans la fenêtre | apparaît | actif |
| Clic sur la pastille | reste affichée | bascule arrêté / actif |
| Touche Esc | reste affichée, grisée | tout arrêté |
| Désactiver dans la fenêtre | disparaît | arrêté |

### Badge modèle Claude

Le bouton **"Créer un badge modèle"** ouvre un dialogue de sélection : fenêtre VSCode cible (détectée via énumération Win32) et modèle initial. Le badge créé :

- suit la fenêtre VSCode choisie (position relative maintenue quand elle se déplace)
- se masque automatiquement si la fenêtre est minimisée, fermée ou cloakée (changement de bureau virtuel), réapparaît sinon
- se déplace par drag & drop (clic gauche) — la position relative est mise à jour et persistée
- clic droit : menu contextuel pour changer le modèle affiché ou supprimer le badge

Plusieurs badges peuvent coexister (un par fenêtre VSCode). Fenêtre cible, position et modèle sont persistés dans `~/.autoclaude/settings.json` et restaurés au démarrage si la fenêtre existe encore.

### Statistiques

- Un onglet par outil (**Claude Code**, **OpenCode**)
- 5 périodes : Aujourd'hui, 7 jours, 30 jours, 12 mois, Tout
- Bandeau : total, moyenne par jour actif, record, jours actifs
- Remise à zéro de l'onglet affiché (second clic pour confirmer)

Données dans `~/.autoclaude/click_stats.json` (Claude Code) et `click_stats_opencode.json` (OpenCode).

### Comportement après clic

1. La souris retourne à sa position d'origine
2. Le délai `COOLDOWN_DURATION` s'applique avant la prochaine détection

Quand les deux outils sont actifs, captures et clics passent un par un.

### Arrêt

- Touche **Esc** — arrête les deux outils
- **Fermeture de la fenêtre** — arrête proprement les threads
- **Mouvement souris** — seulement si `auto_stop` est à `true` dans `~/.autoclaude/settings.json`

---

## Images cibles

La détection compare l'écran à une image du bouton. Elle dépend donc de son apparence exacte : **langue, thème, zoom ou mise à l'échelle différents peuvent l'empêcher**. Les images fournies correspondent à « Yes » (Claude Code) et « Toujours autoriser » (OpenCode en français).

Depuis le code source, remplace `assets/yes.png` ou `assets/yes_opencode.png` par ta propre capture PNG, recadrée au plus près du bouton.

---

## Protection Claude Code

Le bouton **Protéger** injecte un bloc de restrictions dans `.claude/CLAUDE.md` du projet sélectionné. Ce bloc est lu par Claude Code au démarrage de chaque session et contraint le comportement de l'IA au périmètre du projet.

Voir [DOCS/SECURITY.md](DOCS/SECURITY.md) pour le détail du bloc injecté et de l'API.

---

## Logs & stabilité

AutoClaude est conçu pour tourner en continu. Les logs sont disponibles dans `~/.autoclaude/logs/autoclaude.log` (rotation automatique, 5 Mo × 3 fichiers). En cas de crash natif (access violation), `~/.autoclaude/logs/crash.log` contient les stacks de tous les threads au moment du crash, chaque session étant délimitée par un marqueur horodaté ; un fichier `session.lock` signale au démarrage suivant qu'une session précédente s'est terminée anormalement.

---

## Réglages fins

Dans `src/config/constants.py` (installation depuis le code source), communs aux deux outils :

| Variable | Défaut | Description |
|----------|--------|-------------|
| `CONFIDENCE_THRESHOLD` | `0.90` | Sévérité de la détection (augmenter pour moins de faux positifs) |
| `COOLDOWN_DURATION` | `3.0` s | Attente après un clic avant nouvelle détection |
| `PRE_CLICK_DELAY` | `1.0` s | Délai entre détection et clic |
| `DEBUG_COMPTEUR` | `False` | Affiche un cercle rouge à chaque clic |

---

## Problèmes connus

| Symptôme | Piste |
|----------|-------|
| Le bouton n'est pas détecté | Refaire la capture (voir *Images cibles*) ou baisser `CONFIDENCE_THRESHOLD` vers 0.80-0.85 |
| Clics sur un mauvais élément | Augmenter `CONFIDENCE_THRESHOLD` vers 0.95 |
| Clics en double | Augmenter `COOLDOWN_DURATION` |
| Clic avant que le bouton soit prêt | Augmenter `PRE_CLICK_DELAY` |

---

## Architecture

```
src/core/       cibles, détection, clic, listener, service autoclick, statistiques, logger, health monitor, window_tracker
src/ui/         interface CustomTkinter + composants + dialogs + overlays (indicateurs, flash, badge modèle)
src/security/   ClaudeMdProtector
src/config/     constantes et persistance JSON
assets/         yes.png, yes_opencode.png, icônes, ui-screenshot.png
```

Voir [DOCS/ARCHITECTURE.md](DOCS/ARCHITECTURE.md) pour le détail des décisions techniques.

---

## Mises à jour

Pour rester informé des dernières versions et améliorations d'AutoClaude, n'hésitez pas à suivre le dépôt GitHub officiel :
[https://github.com/ServOMorph/AutoClaude](https://github.com/ServOMorph/AutoClaude)

Vous y trouverez les notes de version, les nouvelles fonctionnalités et les correctifs de bugs.

---

## Licence

MIT — voir [LICENSE](LICENSE)

---

Projet réalisé par ServOMorph avec ClaudeCode pour SérénIA Tech :
https://serenia-tech.fr/

Date : 17 décembre 2026 (v2.7.0)

---

## Contribuer

Les contributions sont les bienvenues ! Consulter [CONTRIBUTING.md](CONTRIBUTING.md) pour démarrer.
