# Cryptographie Neuronale par Apprentissage par Renforcement

Projet de Machine Learning — **Apprentissage par Renforcement**
ISAAS, Université de Sfax · Informatique de Gestion (BI) · 2025–2026
Encadrante : Mme Masmoudi Marwa · Binôme : Ahmed & Youssef

---

## 1. Idée du projet

Trois réseaux de neurones apprennent un système de chiffrement **sans qu'on leur
donne aucune formule** :

- **Alice** chiffre un message avec une clé secrète → texte chiffré
- **Bob** possède la même clé → il déchiffre le message
- **Eve** (l'espion) ne voit que le texte chiffré, sans la clé → elle échoue

L'entraînement est **adversarial / multi-agents** : Alice et Bob apprennent à
communiquer de façon qu'Eve ne comprenne rien. L'attaquant est renforcé par un
**comité de 3 espions** et par un **espion entraîné par renforcement (REINFORCE)**.

Référence : Abadi & Andersen (2016), *Learning to Protect Communications with
Adversarial Neural Cryptography*, arXiv:1610.06918.

## 2. Où est l'apprentissage par renforcement ?

- **Eve-RL** (`Espionnage.py`) est entraînée par **REINFORCE** : elle ne reçoit
  que la **récompense** (nombre de bits corrects), jamais la bonne réponse. Elle
  essaie, mesure son score, et renforce les actions qui ont marché.
- Cadre général : **jeu multi-agents** où chaque agent (Alice, Bob, Eve)
  optimise une récompense.

## 3. Fichiers

| Fichier | Rôle |
|---|---|
| `cryptographie.py` | Réseaux Alice/Bob/Eve, comité d'espions, entraînement, sauvegarde |
| `Espionnage.py` | Attaques : Eve-RL (REINFORCE) + KPA (base de données d'attaques) + avalanche |
| `App.py` | Démo Gradio (3 onglets : Alice / Bob / Espion) |
| `graphiques.py` | Génère les figures du PowerPoint dans `figures/` |
| `bob_serveur.py` · `alice_client.py` · `Espion.py` | Test réseau réel (sockets) |
| `modele.pth` | Modèle Alice/Bob déjà entraîné |

## 4. Comment exécuter

```bash
pip install torch gradio matplotlib

# (1) entraîner le modèle (ou garder modele.pth fourni)
python cryptographie.py

# (2) lancer les attaques et l'évaluation
python Espionnage.py

# (3) générer les figures du rapport / PowerPoint
python graphiques.py

# (4) démo interactive (lien à ouvrir sur n'importe quel PC)
python App.py
```

### Démo réseau réel avec un espion (3 fenêtres, même dossier)

```bash
python bob_serveur.py 5001         # fenêtre 1 : Bob écoute
python Espion.py                   # fenêtre 2 : l'espion intercepte
python alice_client.py Rendez-vous a minuit   # fenêtre 3 : Alice envoie
```

Pour 2 PC : mettre l'IP de Bob dans `alice_client.py` (même réseau WiFi).

## 5. Résultats obtenus

| Mesure | Résultat | Interprétation |
|---|---|---|
| Erreur de Bob | ≈ 0.01 (bit-accuracy ≈ 99.9 %) | Bob déchiffre presque parfaitement |
| Meilleur espion (sur 3) | ≈ 0.87 | Même le plus fort échoue (proche du hasard) |
| Eve-RL vs XOR | récompense 0.5 → 1.0 | L'agent RL sait casser un chiffre faible |
| KPA clé fixe | ≈ 99 % | Chiffrement à clé fixe → cassé |
| KPA clé éphémère | ≈ 55–59 % | Notre modèle → le hacker échoue (efficace) |

## 6. Limites (honnêtes) et perspectives

- **Effet d'avalanche faible (~1 %)** : le chiffrement protège contre les
  attaquants IA, mais n'atteint pas la diffusion d'AES (limite connue du
  chiffrement neuronal). Ce n'est **pas un remplaçant d'AES/RSA** — c'est une
  **preuve de concept** de sécurité adaptative.
- **Perspectives** : clé plus longue (64/128 bits), architecture convolutive,
  chiffrement sélectif (données de flotte GPS), déploiement réseau réel avec
  capture Wireshark.

## 7. Applications

Protection de données sensibles : santé, finance, messagerie, flottes de
véhicules (GPS), objets connectés (IoT) — comme **sécurité adaptative** qui
apprend au lieu d'être programmée.
