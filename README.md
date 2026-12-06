Cryptographie Neuronale par Apprentissage par Renforcement

pip install torch gradio

# 1) entraîner le modèle (crée modele.pth)
python cryptographie.py

# 2) lancer les attaques et l'évaluation
python espionnage.py

# 3) lancer la démo interactive
python app.py
Idée principale
Message et clé = vecteurs de N = 32 bits (représentés en +1 / -1).
Alice mélange message + clé et produit un texte chiffré.
Bob, avec la clé, le déchiffre presque parfaitement.
Eve / le hacker, sans la clé, reste au niveau du hasard.
La clé change à chaque message (clé éphémère) : c'est la clé de la sécurité.
Apprentissage par renforcement

L'espion Eve-RL est entraîné par REINFORCE : il ne reçoit qu'une récompense (= nombre de bits corrects), jamais la bonne réponse. Sa récompense monte de 0.5 (hasard) à 1.0 contre un chiffrement faible → preuve que le RL fonctionne. Contre le chiffrement d'Alice (clé éphémère), il reste à ~0.5 → le chiffrement est robuste.

Résultats obtenus
Mesure	Résultat	Interprétation
Erreur de Bob	≈ 0.01	Bob déchiffre presque parfaitement
Meilleur espion (comité)	≈ 0.85	Les espions échouent
Eve-RL vs XOR (clé fixe)	récompense → 1.0	Le RL casse un chiffre faible
Eve-RL vs Alice (clé éphémère)	récompense ≈ 0.5	Chiffrement robuste
Hacker KPA — clé fixe	≈ 99 %	Clé fixe = dangereuse
Hacker KPA — clé éphémère	≈ 58 %	Modèle efficace

Limites et perspectives
Diffusion (effet d'avalanche) faible : un bit changé en entrée ne modifie qu'une petite partie du chiffré au niveau des bits. C'est une limite connue des chiffrements neuronaux ; ce n'est pas un remplaçant d'AES/RSA, mais une preuve de concept de sécurité adaptative.
Perspectives : déploiement sur un réseau réel (GitHub + Hugging Face Spaces), test entre deux machines, et attaquant sur une machine Kali Linux (Wireshark) capturant le trafic chiffré pour confirmer en conditions réelles.

Références
Abadi, M. & Andersen, D. G. (2016). Learning to Protect Communications with Adversarial Neural Cryptography. arXiv:1610.06918.
Williams, R. J. (1992). Simple statistical gradient-following algorithms for connectionist reinforcement learning (REINFORCE). Machine Learning.
Sutton, R. S. & Barto, A. G. (2018). Reinforcement Learning: An Introduction (2e éd.). MIT Press.
Goodfellow, I. et al. (2014). Generative Adversarial Nets. NeurIPS.

Outils : Python, PyTorch, Gradio, Google Colab.