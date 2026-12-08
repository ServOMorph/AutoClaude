# Charte Graphique — Palette SéréniaTech

## Palette de couleurs

| Rôle | Constante | Hex | Usage |
|------|-----------|-----|-------|
| Fond principal | `COLOR_BG` | `#0F1117` | Arrière-plan fenêtre |
| Fond secondaire | `COLOR_BG_SECONDARY` | `#191C24` | Cartes, boutons secondaires, indicateurs |
| Survol | `COLOR_SURFACE_HOVER` | `#242834` | Survol des boutons |
| Primaire | `COLOR_PRIMARY` | `#A5C9CA` | Lien GitHub |
| Succès | `COLOR_SUCCESS` | `#48BB78` | Point « actif », confirmations |
| Avertissement | `COLOR_WARNING` | `#E0A458` | Bandeau de prudence, alertes |
| Danger | `COLOR_DANGER` | `#E5484D` | Désactiver, remise à zéro |
| Texte | `COLOR_TEXT` | `#ECEEF2` | Corps de texte |
| Texte discret | `COLOR_TEXT_MUTED` | `#8A91A0` | Labels secondaires, état inactif |
| Bordure | `COLOR_BORDER` | `#2A2F3B` | Contours |
| Claude Code | `COLOR_CLAUDE` | `#DB7759` | Accent de la cible |
| OpenCode | `COLOR_OPENCODE` | `#6E8BF5` | Accent de la cible |

## Typographie

**Police préférée** : Space Grotesk  
**Fallback** : Segoe UI (Windows)

La résolution se fait à l'initialisation via `tkinter.font.families()`. Si Space Grotesk n'est pas installée sur le système, le fallback est appliqué automatiquement — aucune erreur levée.

Les polices passent par `theme.font(taille, graisse)` : titre 24 bold, nom de cible 17 bold, boutons 13-14, texte 12, notes et titres de section 11.

> Les `CTkFont` sont instanciés dans les méthodes des widgets, jamais au niveau module — tkinter doit avoir une root active avant toute création de font.

## Fenêtre

- Dimensions : **480 × 700 px**, non redimensionnable
- Mode : **dark** (`ctk.set_appearance_mode("dark")`)
- Thème de base : `dark-blue`
- Icône : `assets/Icone AutoClaude.ico`

## Composants

| Composant | Particularité visuelle |
|-----------|----------------------|
| `Header` | Logo 44 px, titre, pastille de version |
| `WarningBanner` | Fond ambré sombre, coins arrondis |
| `TargetCard` | Point d'état, nom à la couleur de la cible, contour coloré si active, bouton pilule |
| `theme.secondary_button` | Contour discret, commun à tous les écrans |
| `StatusOverlay` | Pastille 96 × 28 : point, « CL »/« OC », compteur ; grisée si arrêtée |
| `Footer` | Lien GitHub, bouton Quitter |
