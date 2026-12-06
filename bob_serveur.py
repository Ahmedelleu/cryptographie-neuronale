"""
bob_serveur.py
==============
Bob (le recepteur). Il ecoute sur le reseau, recoit le texte chiffre envoye
par Alice, et le dechiffre grace a la cle secrete partagee.

Usage :
    python bob_serveur.py          # ecoute sur le port 5000 (test direct)
    python bob_serveur.py 5001     # ecoute sur 5001 (demo avec espion.py)

PFE - Ahmed - 2025/2026
"""

import socket
import sys
import torch
from cryptographie import N, generer_batch, charger

HOTE = "0.0.0.0"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000

# cle secrete partagee : meme graine qu'Alice -> meme cle
torch.manual_seed(42)
cle = generer_batch(1)

alice, bob = charger()


def bits_vers_texte(bits):
    o = bytearray()
    for i in range(0, len(bits), 8):
        o.append(int("".join("1" if x > 0 else "0" for x in bits[i:i + 8]), 2))
    return o.decode("utf-8", errors="replace")


srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind((HOTE, PORT))
srv.listen(1)
print(f"[Bob] en ecoute sur le port {PORT} ... (Ctrl+C pour arreter)")

while True:
    conn, addr = srv.accept()
    data = b""
    while True:
        morceau = conn.recv(65536)
        if not morceau:
            break
        data += morceau
        if data.endswith(b"\n"):
            break
    texte = data.decode().strip()
    if not texte:
        conn.close()
        continue

    vals = [float(x) for x in texte.split()]
    C = torch.tensor(vals).view(-1, N)
    K = cle.repeat(C.shape[0], 1)
    with torch.no_grad():
        message = bits_vers_texte(torch.sign(bob(C, K)).view(-1).tolist())

    print(f"\n[Bob] chiffre recu ({len(vals)} valeurs)")
    print(f"[Bob] >>> message dechiffre : {message}")
    conn.sendall(b"OK\n")
    conn.close()
