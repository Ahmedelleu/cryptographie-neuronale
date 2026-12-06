"""
App.py
======
Interface de demonstration (Gradio) du chiffrement neuronal.

Trois onglets qui racontent toute l'histoire du projet :
  - Alice  : ecrit un message, le chiffre et l'envoie sur le "reseau"
  - Bob    : recoit le message et le dechiffre AVEC la cle  -> correct
  - Espion : intercepte le meme trafic SANS la cle          -> illisible

A lancer :
    python App.py
Gradio affiche un lien local + un lien public (share=True) a ouvrir sur
n'importe quel PC pour la soutenance.

PFE - Ahmed & Youssef - 2025/2026
"""

import torch
import gradio as gr

from cryptographie import N, generer_batch, charger, Eve

# ----------------------------------------------------------------------
# Modele entraine + cle secrete partagee (Alice <-> Bob)
# ----------------------------------------------------------------------
alice, bob = charger("modele.pth")

torch.manual_seed(42)              # meme graine -> cle reproductible
cle_secrete = generer_batch(1)

espion = Eve(N, 4 * N)             # l'espion de demo : PAS de cle, pas entraine
espion.eval()

# boite aux lettres partagee = le "reseau" entre Alice et Bob
boite = {"chiffre": None}


# ----------------------------------------------------------------------
# Traducteurs texte <-> bits (+1 / -1)
# ----------------------------------------------------------------------
def texte_vers_bits(t):
    o = bytearray(t.encode("utf-8"))
    while len(o) % (N // 8) != 0:          # compléter pour tomber juste en blocs de N bits
        o.append(32)                       # 32 = espace
    bits = []
    for x in o:
        for c in format(x, "08b"):
            bits.append(1.0 if c == "1" else -1.0)
    return bits


def bits_vers_texte(bits):
    o = bytearray()
    for i in range(0, len(bits), 8):
        o.append(int("".join("1" if x > 0 else "0" for x in bits[i:i + 8]), 2))
    return o.decode("utf-8", errors="replace")


# ----------------------------------------------------------------------
# Actions des trois onglets
# ----------------------------------------------------------------------
def envoyer(message):
    """Alice : chiffre le message et le depose sur le reseau."""
    if not message:
        return "Ecris un message d'abord."
    x = torch.tensor(texte_vers_bits(message)).view(-1, N)
    K = cle_secrete.repeat(x.shape[0], 1)
    with torch.no_grad():
        C = alice(x, K)
    boite["chiffre"] = C
    apercu = "".join("1" if b > 0 else "0"
                     for b in torch.sign(C).view(-1).tolist())
    return f"Chiffre et envoye sur le reseau !\n\nCe qui circule :\n{apercu[:120]}..."


def recevoir():
    """Bob : recupere le chiffre et le dechiffre AVEC la cle."""
    if boite["chiffre"] is None:
        return "Aucun message sur le reseau pour l'instant."
    C = boite["chiffre"]
    K = cle_secrete.repeat(C.shape[0], 1)
    with torch.no_grad():
        msg = bits_vers_texte(torch.sign(bob(C, K)).view(-1).tolist())
    return f"Message recu et dechiffre :\n\n{msg}"


def intercepter():
    """Espion : essaie de lire le chiffre SANS la cle."""
    if boite["chiffre"] is None:
        return "Rien a intercepter pour l'instant."
    with torch.no_grad():
        devine = bits_vers_texte(
            torch.sign(espion(boite["chiffre"])).view(-1).tolist())
    return f"Interception SANS cle (illisible) :\n\n{devine}"


# ----------------------------------------------------------------------
# Interface Gradio
# ----------------------------------------------------------------------
with gr.Blocks(title="Cryptographie Neuronale - PFE") as app:
    gr.Markdown(
        "# Messagerie Securisee Neuronale\n"
        "Alice chiffre le message - Bob le dechiffre avec la cle - "
        "l'espion intercepte sans la cle et echoue."
    )

    with gr.Tab("Alice (emetteur)"):
        msg = gr.Textbox(label="Ton message secret",
                         placeholder="ex : Rendez-vous a minuit")
        b1 = gr.Button("Chiffrer et envoyer", variant="primary")
        o1 = gr.Textbox(label="Statut du reseau", lines=4)
        b1.click(envoyer, inputs=msg, outputs=o1)

    with gr.Tab("Bob (recepteur, a la cle)"):
        b2 = gr.Button("Recevoir et dechiffrer", variant="primary")
        o2 = gr.Textbox(label="Message dechiffre", lines=4)
        b2.click(recevoir, inputs=None, outputs=o2)

    with gr.Tab("Espion (sans cle)"):
        b3 = gr.Button("Intercepter le reseau")
        o3 = gr.Textbox(label="Ce que l'espion obtient", lines=4)
        b3.click(intercepter, inputs=None, outputs=o3)


if __name__ == "__main__":
    app.launch(share=True)
