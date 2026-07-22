import requests
import random
import time

URL = "http://127.0.0.1:8000/api/mesures/"
PATIENTE_ID = [1, 2, 3, 4]

def generer_mesure(anomalie=False):
    patiente_id = random.choice(PATIENTE_ID)
    if anomalie:
        return {
            "patiente": patiente_id,
            "temperature": round(random.uniform(39.0, 40.0), 1),
            "frequence_cardiaque": random.randint(110, 130),
            "mouvement": False,
        }
    else:
        return {
            "patiente": patiente_id,
            "temperature": round(random.uniform(36.2, 37.5), 1),
            "frequence_cardiaque": random.randint(65, 95),
            "mouvement": True,
        }

def envoyer_mesure(mesure):
    response = requests.post(URL, json=mesure)
    print(f"Statut: {response.status_code} | Envoyé: {mesure} | Réponse: {response.json()}")

if __name__ == "__main__":
    print("Simulation ESP32 démarrée. Ctrl+C pour arrêter.\n")

    # Envoie 3 mesures normales, puis 1 anomalie, en boucle
    compteur = 0
    while True:
        anomalie = (compteur % 4 == 3)  # une anomalie toutes les 4 mesures
        mesure = generer_mesure(anomalie=anomalie)
        envoyer_mesure(mesure)
        compteur += 1
        time.sleep(3)  # simule une mesure toutes les 5 secondes