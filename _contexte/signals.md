# Signals — autoclaude   (MAJ 2026-12-19)

## Actions ouvertes
- [P1] Confirmer sur une session longue (plusieurs heures, badges + autoclick actifs) que
  plus aucun crash access violation ne se produit (ni model_badge, ni autoclick_service/screeninfo).
  fait quand: une session de plusieurs heures se termine sans que session.lock persiste au
  prochain démarrage (pas de warning "session précédente terminée anormalement") et sans
  nouvelle entrée dans crash.log.
  réf: run.py (sentinelle session.lock, marqueur horodaté crash.log), src/core/detector.py,
  src/core/monitors.py, src/core/autoclick_service.py
- [P2] Valider en réel les changements non publiés de la cible Claude (garde « Blocked by auto
  mode », bouton « Yes, allow », envoi « Submit answers » avec seuil dédié) après redémarrage
  d'AutoClaude sur le code actuel.
  fait quand: les contrôles de tests_manuels.md sont validés par l'utilisateur.
  réf: tests_manuels.md, CHANGELOG.md (section Non publié)
- [P2] Publier une v2.7.1 : l'exe v2.7.0 publié ne détecte pas toujours « (Recommandé) » (score
  mesuré 0,885 pour un seuil de 0,90) et n'a ni la garde, ni « Yes, allow », ni le correctif Submit.
  fait quand: release v2.7.1 publiée avec un exe construit après la validation réelle ci-dessus.
  réf: CHANGELOG.md, build.py, src/config/constants.py
- Backlog : 2 entrées (amélioration 1, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- crash.log : aucune fault dans les sessions du 2026-12-17 (marqueurs 15:03 à 19:14). L'instance
  de 15:03:48 a tourné jusqu'à 18:09:30 et s'est fermée proprement (journal : « AutoClaude fermé »).
  Les durées d'autoclick actif n'ont pas été relevées : P1 non clos.
- La garde « Blocked by auto mode » a bloqué en réel (journal 19:10:38 et 19:14:45). Décision
  de l'utilisateur : aucun clic automatique sur un écran bloqué par le mode auto, alerte à la place.
- Correctifs de détection : le texte « (Recommandé) » et le bouton « Submit answers » varient
  selon la largeur du panneau (scores 0,85 à 1,0) : seuils dédiés 0,83 ; garde 0,80.
- Le PC est très lent à charger AutoClaude (fenêtre en 1 à 3 min quand la RAM est saturée par un
  autre processus Python) : ne jamais cliquer à l'aveugle, attendre la fenêtre complète.
- L'instance AutoClaude ouverte en fin de session n'a pas le correctif Submit (non redémarrée).

## Dernière session (2026-12-19)

# Session du 2026-12-19 (travaux du 17/12)

## Décisions prises
- La cible Claude répond aux questions à choix : option « (Recommandé) » puis « Submit answers ».
- Garde : aucun clic sur un écran « Blocked by auto mode » ; bip et message dans la fenêtre.
- Bouton « Yes, allow » ajouté sous la garde ; release v2.7.0 publiée avant ces deux derniers points.

## Livrables produits ou modifiés
- detector.py, autoclick_service.py, targets.py, constants.py, app.py : détection, garde, seuils
- assets/ : recommande, submit_answers (actif et inactif), blocked_auto_mode, yes_allow
- tests/unit/test_detector_question.py, test_autoclick_service.py : 112 tests verts
- Release v2.7.0 (exe 82,8 Mo) publiée, CI verte sur 321856e ; reste non commité avant ce close

## Hypothèses validées / invalidées
- VALIDE : sélection « (Recommandé) » puis « Submit answers » en réel (confirmé par l'utilisateur)
- VALIDE : la garde bloque un écran « Blocked by auto mode » en réel (journal, scores)
- INVALIDE : le seuil 0,90 suffit pour « (Recommandé) » -> seuil dédié 0,83
- EN ATTENTE : « Yes, allow » sur une invite normale ; Submit avec seuil dédié ; session longue

## Prochaine étape exacte
Redémarrer AutoClaude sur le code actuel, valider les contrôles de tests_manuels.md, puis publier la v2.7.1.

## Question bloquante pour la session suivante
Aucune
