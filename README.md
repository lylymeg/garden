# Voxel Zen Garden Nocturne (Pygame)

Une scène interactive de jardin zen japonais en style voxel nocturne développée en **Python** avec **Pygame**, incluant un bassin à carpes koï, un pavillon de thé avec vapeur, un cerisier sakura, un chemin de pas de pierre, des brumes basses dérivantes, des feux d'artifice et leurs reflets ondulés sur l'eau.

## Aperçu des fonctionnalités

- **Chemin de pas de pierre** : dalles voxel bicolores reliant l'entrée du pavillon de thé au pont rouge en arc (avec prolongement de sortie).
- **Brumes basses (`LowMist`)** : nappes translucides animées qui glissent au-dessus de la mousse et du bassin, plus marquées en mode aube.
- **Feux d'artifice voxel (`FireworkRocket`, `FireworkParticle`)** : fusées avec traînée et explosions en cubes pastel (Sakura & Or, Menthe & Ciel, Lavande & Rose, Or & Corail).
- **Reflets dans le bassin (`WaterGlow` & projection miroir)** : halos lumineux d'explosion et reflets horizontaux ondulés à la surface de l'eau.
- **Vie du jardin** : carpes koï animées, ondulations (`Ripple`), pétales de sakura, lucioles dorées, lanternes de pierre interactives, vapeur du pavillon et bascule **Nuit étoilée / Aube brumeuse**.

## Prérequis

- Python 3.10+
- `pygame`

Installation :

```bash
pip install pygame