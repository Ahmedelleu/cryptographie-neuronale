"""
graphiques.py
=============
Genere les figures du projet (pour le PowerPoint et le rapport) a partir des
vrais resultats. Produit 4 images PNG dans le dossier figures/ :

  1. courbes_entrainement.png : Bob apprend, le comite d'espions echoue
  2. courbe_eve_rl.png        : l'espion RL (REINFORCE) casse le XOR (0.5 -> 1.0)
  3. comparaison_kpa.png      : attaque KPA, cle fixe vs cle ephemere
  4. avalanche.png            : effet d'avalanche (limite connue du modele)

Usage :
    python graphiques.py
PFE - Ahmed & Youssef - 2025/2026
"""

import os
import torch
import matplotlib
matplotlib.use("Agg")                      # pas d'affichage : on sauvegarde en PNG
import matplotlib.pyplot as plt

from cryptographie import (N, generer_batch, entrainer_systeme, charger)
from Espionnage import eve_rl_vs_xor, attaque_kpa, effet_avalanche

DOSSIER = "figures"
os.makedirs(DOSSIER, exist_ok=True)


def fig1_entrainement(etapes=15000, warmup=2000):
    print("[1/4] Entrainement du systeme (pour les courbes)...")
    alice, bob, eves, hist = entrainer_systeme(etapes=etapes, warmup=warmup,
                                               verbose=False)
    plt.figure(figsize=(9, 5))
    plt.plot(hist["bob"], label="Erreur de Bob (recepteur)")
    plt.plot(hist["espion"], label="Erreur du meilleur espion (sur 3)")
    plt.axhline(1.0, color="gray", ls="--", label="Niveau du hasard")
    plt.axvline(warmup, color="red", ls=":", label="Fin du warm-up")
    plt.xlabel("Etapes d'entrainement")
    plt.ylabel("Erreur  (0 = parfait)")
    plt.title("Entrainement : Bob apprend a lire, le comite d'espions echoue")
    plt.legend(); plt.grid(True, alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{DOSSIER}/courbes_entrainement.png", dpi=150)
    plt.close()
    return alice, bob


def fig2_eve_rl(etapes=3000):
    print("[2/4] Espion RL (REINFORCE) vs XOR...")
    hist = eve_rl_vs_xor(etapes=etapes, verbose=False)
    plt.figure(figsize=(9, 5))
    plt.plot(hist, color="seagreen", label="Recompense de l'espion RL")
    plt.axhline(0.5, color="gray", ls="--", label="Niveau du hasard (0.5)")
    plt.axhline(1.0, color="red", ls=":", label="Chiffrement casse (1.0)")
    plt.xlabel("Etapes"); plt.ylabel("Recompense (1 = parfait)")
    plt.title("Apprentissage par renforcement : l'espion apprend a casser le XOR")
    plt.legend(); plt.grid(True, alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{DOSSIER}/courbe_eve_rl.png", dpi=150)
    plt.close()


def fig3_kpa(alice):
    print("[3/4] Attaque KPA (base de donnees d'attaques)...")
    acc_fixe = 100 * attaque_kpa(alice, cle_fixe=True)
    acc_eph = 100 * attaque_kpa(alice, cle_fixe=False)
    plt.figure(figsize=(7, 5))
    plt.bar(["Cle fixe\n(faible)", "Cle ephemere\n(notre modele)"],
            [acc_fixe, acc_eph],
            color=["tomato", "mediumseagreen"], edgecolor="black")
    plt.axhline(50, color="gray", ls="--", label="Hasard = echec")
    plt.ylim(0, 100); plt.ylabel("Precision du hacker (%)")
    plt.title("Attaque KPA : le hacker apprend sur une base d'attaques")
    for i, v in enumerate([acc_fixe, acc_eph]):
        plt.text(i, v + 2, f"{v:.1f}%", ha="center", fontweight="bold")
    plt.legend(); plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{DOSSIER}/comparaison_kpa.png", dpi=150)
    plt.close()
    return acc_fixe, acc_eph


def fig4_avalanche(alice):
    print("[4/4] Effet d'avalanche...")
    val = 100 * effet_avalanche(alice, n=1000)
    plt.figure(figsize=(7, 5))
    plt.bar(["Notre modele"], [val], color="slateblue",
            edgecolor="black", width=0.4)
    plt.axhline(50, color="red", ls="--", label="Ideal (50%, type AES)")
    plt.ylim(0, 60); plt.ylabel("Bits du chiffre modifies (%)")
    plt.title("Effet d'avalanche : 1 bit change -> combien de bits du chiffre changent ?")
    plt.text(0, val + 1, f"{val:.1f}%", ha="center", fontweight="bold")
    plt.legend(); plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{DOSSIER}/avalanche.png", dpi=150)
    plt.close()
    return val


if __name__ == "__main__":
    alice, bob = fig1_entrainement()
    fig2_eve_rl()
    af, ae = fig3_kpa(alice)
    av = fig4_avalanche(alice)
    print("\nFigures enregistrees dans le dossier 'figures/'.")
    print(f"  - KPA cle fixe     : {af:.1f}%")
    print(f"  - KPA cle ephemere : {ae:.1f}%  (~50 = echec = bon)")
    print(f"  - Avalanche        : {av:.1f}%  (limite connue a citer)")
