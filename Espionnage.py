"""
espionnage.py
=============
Attaques contre le chiffrement neuronal :

 1) Eve-RL : un espion entraine par APPRENTISSAGE PAR RENFORCEMENT (REINFORCE).
    Il n'a que la recompense (= nombre de bits corrects), jamais la reponse.

 2) Attaque a texte clair connu (KPA) : un hacker apprend sur une BASE DE
    DONNEES d'attaques (paires message<->chiffre), puis on teste s'il arrive
    a dechiffrer des messages nouveaux.

PFE - Ahmed - 2025/2026
"""

import torch
import torch.nn as nn
import torch.optim as optim

from cryptographie import N, BATCH, generer_batch, erreur, Eve, charger


# ======================================================================
# 1) Eve-RL : apprentissage par renforcement (REINFORCE)
# ======================================================================
class EvePolicy(nn.Module):
    """Politique de l'espion RL : texte chiffre -> scores (logits) par bit."""
    def __init__(self, N=N, largeur=2 * N):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(N, largeur), nn.ReLU(),
            nn.Linear(largeur, largeur), nn.ReLU(),
            nn.Linear(largeur, N),
        )

    def forward(self, C):
        return self.net(C)          # logits


def eve_rl_vs_xor(etapes=3000, verbose=True):
    """
    Demonstration de REINFORCE : l'espion apprend a casser un chiffrement
    XOR a cle FIXE, uniquement a partir de la recompense.
    Renvoie l'historique des recompenses (doit monter de 0.5 vers 1.0).
    """
    cle = generer_batch(1)
    eve = EvePolicy()
    opt = optim.Adam(eve.parameters(), lr=5e-3)
    hist = []
    for etape in range(etapes):
        P = generer_batch(BATCH)
        C = P * cle                                   # chiffrement XOR (en +-1)

        prob = torch.sigmoid(eve(C))                  # proba que le bit = +1
        tirage = torch.bernoulli(prob)                # l'espion TIRE une devinette
        action = tirage * 2 - 1                        # -> +-1
        recompense = (action == P).float().mean(dim=1)  # % de bits corrects

        logp = (tirage * torch.log(prob + 1e-8)
                + (1 - tirage) * torch.log(1 - prob + 1e-8)).sum(dim=1)
        perte = -((recompense - recompense.mean()) * logp).mean()   # REINFORCE

        opt.zero_grad(); perte.backward(); opt.step()
        hist.append(recompense.mean().item())
        if verbose and etape % 500 == 0:
            print(f"etape {etape:4d} | recompense = {recompense.mean().item():.3f}")
    return hist


# ======================================================================
# 2) Attaque a texte clair connu (KPA) via base de donnees d'attaques
# ======================================================================
def attaque_kpa(alice, n_data=20000, etapes=2000, cle_fixe=False):
    """
    Le hacker apprend sur une base de (chiffre, message) puis on le teste sur
    des messages NOUVEAUX.
      - cle_fixe=True  : cle unique (chiffrement faible)  -> le hacker reussit
      - cle_fixe=False : cle differente a chaque message  -> le hacker echoue
    Renvoie la precision du hacker sur des messages nouveaux (0.5 = echec total).
    """
    hacker = Eve(N, 4 * N)
    opt = optim.Adam(hacker.parameters(), lr=1e-3)
    cle = generer_batch(1)                            # cle fixe eventuelle

    # --- construction de la base de donnees d'attaques ---
    with torch.no_grad():
        P = generer_batch(n_data)
        K = cle.repeat(n_data, 1) if cle_fixe else generer_batch(n_data)
        C = alice(P, K)

    # --- entrainement du hacker sur la base ---
    for _ in range(etapes):
        i = torch.randint(0, n_data, (512,))
        l = erreur(P[i], hacker(C[i]))
        opt.zero_grad(); l.backward(); opt.step()

    # --- test sur des messages jamais vus ---
    with torch.no_grad():
        Pt = generer_batch(5000)
        Kt = cle.repeat(5000, 1) if cle_fixe else generer_batch(5000)
        Ct = alice(Pt, Kt)
        acc = (torch.sign(hacker(Ct)) == Pt).float().mean().item()
    return acc


# ======================================================================
# 3) Effet d'avalanche (analyse de securite)
# ======================================================================
def effet_avalanche(alice, n=1000):
    """% de bits du chiffre qui changent quand on retourne 1 bit du message."""
    taux = []
    for _ in range(n):
        P, K = generer_batch(1), generer_batch(1)
        C1 = torch.sign(alice(P, K))
        i = torch.randint(0, N, (1,)).item()
        P2 = P.clone(); P2[0, i] = -P2[0, i]
        C2 = torch.sign(alice(P2, K))
        taux.append((C1 != C2).float().mean().item())
    return sum(taux) / len(taux)


if __name__ == "__main__":
    alice, bob = charger()

    print("== Eve-RL (REINFORCE) vs chiffrement XOR a cle fixe ==")
    r = eve_rl_vs_xor(verbose=False)
    print(f"recompense finale = {r[-1]:.3f}  (1.0 = casse)\n")

    print("== Attaque KPA (base de donnees d'attaques) ==")
    print(f"cle fixe     : hacker reussit {100*attaque_kpa(alice, cle_fixe=True):.1f}%")
    print(f"cle ephemere : hacker reussit {100*attaque_kpa(alice, cle_fixe=False):.1f}%")
    print(f"\nEffet d'avalanche : {100*effet_avalanche(alice):.1f}%  (limite connue)")
