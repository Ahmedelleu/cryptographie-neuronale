"""
alice_client.py
===============
Alice (l'emetteur). Elle chiffre un message avec la cle secrete partagee, puis
envoie le texte chiffre a Bob SUR LE RESEAU, en clair (donc capturable par un
espion avec Wireshark : il ne verra que le chiffre, jamais le message).

A lancer APRES bob_serveur.py :
    python alice_client.py Bonjour Bob
PFE - Ahmed - 2025/2026
"""

import socket
import sys
import torch
from cryptographie import N, generer_batch, charger

HOTE = "127.0.0.1"   # localhost. Pour 2 PC : mettre l'adresse IP de Bob (ex "192.168.1.15")
PORT = 5000

# cle secrete partagee : meme graine que Bob -> meme cle
torch.manual_seed(42)
cle = generer_batch(1)

alice, bob = charger()


def texte_vers_bits(t):
    o = bytearray(t.encode("utf-8"))
    while len(o) % (N // 8) != 0:
        o.append(32)
    bits = []
    for x in o:
        for c in format(x, "08b"):
            bits.append(1.0 if c == "1" else -1.0)
    return bits


message = " ".join(sys.argv[1:]) or "Bonjour Bob"

x = torch.tensor(texte_vers_bits(message)).view(-1, N)
K = cle.repeat(x.shape[0], 1)
with torch.no_grad():
    C = alice(x, K)
ligne = " ".join(f"{v:.4f}" for v in C.view(-1).tolist()) + "\n"

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((HOTE, PORT))
s.sendall(ligne.encode())      # <--- CECI circule en clair sur le reseau (capturable)
s.close()

print(f"[Alice] message       : {message}")
print(f"[Alice] chiffre envoye a Bob ({len(ligne)} octets)")
print(f"[Alice] sur le reseau : {ligne[:90].strip()} ...")
print("[Alice] -> un espion (Wireshark) ne voit que ces valeurs, pas le message.")
