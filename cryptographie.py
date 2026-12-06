"""
cryptographie.py
================
Systeme de chiffrement neuronal (Alice + Bob) entraine par apprentissage.
Alice chiffre un message avec une cle secrete ; Bob le dechiffre avec la meme
cle ; un comite d'espions (Eve) essaie de casser le chiffrement sans la cle.

PFE - Ahmed - 2025/2026
Reference : Abadi & Andersen (2016), "Learning to Protect Communications with
            Adversarial Neural Cryptography", arXiv:1610.06918
"""

import torch
import torch.nn as nn
import torch.optim as optim

# ----------------------------------------------------------------------
# Hyperparametres
# ----------------------------------------------------------------------
N = 32        # taille du message et de la cle (en bits)
BATCH = 512   # nombre de messages traites en meme temps


# ----------------------------------------------------------------------
# Outils
# ----------------------------------------------------------------------
def generer_batch(taille, N=N):
    """Genere des messages/cles aleatoires en representation +1 / -1."""
    return torch.randint(0, 2, (taille, N)).float() * 2 - 1


def erreur(a, b):
    """Erreur moyenne (L1) entre deux tenseurs : 0 = parfait, 1 = hasard."""
    return torch.mean(torch.abs(a - b))


# ----------------------------------------------------------------------
# Les trois reseaux de neurones
# ----------------------------------------------------------------------
class Alice(nn.Module):
    """Chiffre : (message, cle) -> texte chiffre."""
    def __init__(self, N=N):
        super().__init__()
        self.c1 = nn.Linear(2 * N, 2 * N)
        self.c2 = nn.Linear(2 * N, N)

    def forward(self, P, K):
        x = torch.relu(self.c1(torch.cat([P, K], dim=1)))
        return torch.tanh(self.c2(x))


class Bob(nn.Module):
    """Dechiffre : (texte chiffre, cle) -> message."""
    def __init__(self, N=N):
        super().__init__()
        self.c1 = nn.Linear(2 * N, 2 * N)
        self.c2 = nn.Linear(2 * N, N)

    def forward(self, C, K):
        x = torch.relu(self.c1(torch.cat([C, K], dim=1)))
        return torch.tanh(self.c2(x))


class Eve(nn.Module):
    """Espion : texte chiffre (SANS cle) -> tentative de message."""
    def __init__(self, N=N, largeur=2 * N):
        super().__init__()
        self.c1 = nn.Linear(N, largeur)
        self.c2 = nn.Linear(largeur, largeur)
        self.c3 = nn.Linear(largeur, N)

    def forward(self, C):
        x = torch.relu(self.c1(C))
        x = torch.relu(self.c2(x))
        return torch.tanh(self.c3(x))


# ----------------------------------------------------------------------
# Entrainement (jeu multi-agents : Alice/Bob contre un comite d'espions)
# ----------------------------------------------------------------------
def entrainer_systeme(etapes=15000, warmup=2000, lambda_diff=2.0, verbose=True):
    """
    Entraine Alice et Bob a communiquer de facon securisee.
    - Phase 1 (warm-up) : Alice/Bob apprennent juste a communiquer.
    - Phase 2 : on ajoute un comite de 3 espions + un terme de diffusion.
    Renvoie alice, bob, eves et l'historique des erreurs.
    """
    alice, bob = Alice(), Bob()
    eves = [Eve(N, 2 * N), Eve(N, 3 * N), Eve(N, 2 * N)]       # comite d'espions
    opt_e = [optim.Adam(e.parameters(), lr=1e-3) for e in eves]
    opt_ab = optim.Adam(list(alice.parameters()) + list(bob.parameters()), lr=1e-3)

    hist = {"bob": [], "espion": [], "diffusion": []}

    for etape in range(etapes):
        P, K = generer_batch(BATCH), generer_batch(BATCH)

        # --- entrainer les espions (apres le warm-up seulement) ---
        if etape >= warmup:
            for _ in range(2):
                C = alice(P, K).detach()
                for e, oe in zip(eves, opt_e):
                    l = erreur(P, e(C))
                    oe.zero_grad(); l.backward(); oe.step()

        # --- entrainer Alice + Bob ---
        C = alice(P, K)
        err_bob = erreur(P, bob(C, K))

        # terme de diffusion (effet d'avalanche) : 1 bit change -> ~50% du chiffre change
        Pf = P.clone()
        idx = torch.randint(0, N, (BATCH,))
        Pf[torch.arange(BATCH), idx] *= -1
        frac = ((1 - C * alice(Pf, K)) / 2).mean()
        perte_diff = (0.5 - frac) ** 2

        if etape < warmup:
            perte = err_bob
        else:
            err_esp = torch.min(torch.stack([erreur(P, e(C)) for e in eves]))
            perte = err_bob + (1 - err_esp) ** 2 + lambda_diff * perte_diff

        opt_ab.zero_grad(); perte.backward(); opt_ab.step()

        val = (torch.min(torch.stack([erreur(P, e(C)) for e in eves])).item()
               if etape >= warmup else 1.0)
        hist["bob"].append(err_bob.item())
        hist["espion"].append(val)
        hist["diffusion"].append(frac.item())

        if verbose and etape % 2500 == 0:
            print(f"etape {etape:5d} | Bob={err_bob.item():.3f} | "
                  f"espion={val:.3f} | diffusion={100*frac.item():.0f}%")

    return alice, bob, eves, hist


# ----------------------------------------------------------------------
# Sauvegarde / chargement du modele
# ----------------------------------------------------------------------
def sauvegarder(alice, bob, chemin="modele.pth"):
    torch.save({"alice": alice.state_dict(), "bob": bob.state_dict(), "N": N}, chemin)


def charger(chemin="modele.pth"):
    chk = torch.load(chemin)
    alice, bob = Alice(), Bob()
    alice.load_state_dict(chk["alice"])
    bob.load_state_dict(chk["bob"])
    alice.eval(); bob.eval()
    return alice, bob


# ----------------------------------------------------------------------
# Point d'entree : entraine puis sauvegarde
# ----------------------------------------------------------------------
if __name__ == "__main__":
    alice, bob, eves, hist = entrainer_systeme()
    sauvegarder(alice, bob)
    print("OK - modele entraine et sauvegarde dans modele.pth")
