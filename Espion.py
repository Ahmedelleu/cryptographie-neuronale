"""
espion.py
=========
L'ESPION (attaquant sur le reseau), sur un seul PC.

Il se place ENTRE Alice et Bob : Alice se connecte a lui (port 5000) en croyant
parler a Bob. L'espion intercepte le texte chiffre, essaie de le dechiffrer
SANS la cle (il echoue), puis le transmet quand meme au vrai Bob (port 5001).

Ordre de lancement (3 fenetres, meme dossier) :
    1)  python bob_serveur.py 5001
    2)  python espion.py
    3)  python alice_client.py Bonjour Bob message secret

PFE - Ahmed - 2025/2026
"""

import socket
import torch
from cryptographie import N, charger, Eve

PORT_ECOUTE = 5000               # Alice se connecte ici (croit parler a Bob)
HOTE_BOB, PORT_BOB = "127.0.0.1", 5001   # le vrai Bob

alice, bob = charger()
espion = Eve(N, 4 * N)           # l'espion n'a PAS la cle


def bits_vers_texte(bits):
    o = bytearray()
    for i in range(0, len(bits), 8):
        o.append(int("".join("1" if x > 0 else "0" for x in bits[i:i + 8]), 2))
    return o.decode("utf-8", errors="replace")


srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", PORT_ECOUTE))
srv.listen(1)
print(f"[Espion] a l'ecoute sur le reseau (port {PORT_ECOUTE}) ...")

while True:
    conn, _ = srv.accept()
    data = b""
    while True:
        m = conn.recv(65536)
        if not m:
            break
        data += m
        if data.endswith(b"\n"):
            break
    conn.close()
    texte = data.decode().strip()
    if not texte:
        continue

    # --- interception ---
    vals = [float(x) for x in texte.split()]
    C = torch.tensor(vals).view(-1, N)
    with torch.no_grad():
        devine = bits_vers_texte(torch.sign(espion(C)).view(-1).tolist())

    print(f"\n[Espion] trafic intercepte ({len(vals)} valeurs) : {texte[:55]} ...")
    print(f"[Espion] dechiffrement SANS cle : {devine}")
    print("[Espion] -> illisible ! (je ne fais que transmettre a Bob)")

    # --- transmission au vrai Bob ---
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOTE_BOB, PORT_BOB))
    s.sendall((texte + "\n").encode())
    s.close()
