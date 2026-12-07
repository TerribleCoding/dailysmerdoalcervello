import json
import os
import time
import requests

# Prendi le credenziali dalle variabili d'ambiente di GitHub
ACCESS_TOKEN = os.environ.get("IG_ACCESS_TOKEN")
IG_USER_ID = os.environ.get("IG_USER_ID")
VIDEO_URL = os.environ.get("IG_VIDEO_URL")
STATE_FILE = "state.json"

def load_count():
    if not os.path.exists(STATE_FILE):
        return 0
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return int(data.get("published_count", 0))

def save_count(count):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump({"published_count": count}, f, indent=2)
        f.write("\n")

def publish_video():
    current_count = load_count()
    day_number = current_count + 1
    caption = f"Day {day_number}"

    # Passo 1: Crea il container multimediale per un Reel / Video
    container_url = f"https://graph.facebook.com/v19.0/{IG_USER_ID}/media"
    payload = {
        'media_type': 'REELS', # O 'VIDEO' a seconda delle preferenze
        'video_url': VIDEO_URL,
        'caption': caption,
        'access_token': ACCESS_TOKEN
    }
    
    response = requests.post(container_url, data=payload)
    result = response.json()
    
    if "id" not in result:
        print(f"Errore nella creazione del container: {result}")
        return
    
    creation_id = result["id"]
    print(f"Container creato con successo. ID: {creation_id}. Attendo elaborazione...")
    
    # Passo 2: Attendi che il video sia pronto sui server di Meta
    status_url = f"https://graph.facebook.com/v19.0/{creation_id}"
    max_attempts = 100
    ready = False

    for attempt in range(max_attempts):
        status_resp = requests.get(
            status_url,
            params={
                "fields": "status_code,status",
                "access_token": ACCESS_TOKEN,
            },
        )
        status_data = status_resp.json()
        status_code = status_data.get("status_code")
        print(f"Tentativo {attempt + 1}/{max_attempts} - status_code: {status_code} | dettagli: {status_data.get('status')}")

        if status_code == "FINISHED":
            ready = True
            break
        if status_code == "ERROR":
            print(f"Elaborazione fallita su Meta: {status_data}")
            return

        time.sleep(5)

    if not ready:
        print("Timeout: il video non è diventato FINISHED entro il tempo previsto.")
        return

    # Passo 3: Pubblica il container
    publish_url = f"https://graph.facebook.com/v19.0/{IG_USER_ID}/media_publish"
    publish_payload = {
        'creation_id': creation_id,
        'access_token': ACCESS_TOKEN
    }
    
    pub_response = requests.post(publish_url, data=publish_payload)
    pub_result = pub_response.json()
    
    if "id" in pub_result:
        print(f"Post pubblicato con successo! ID Post: {pub_result['id']}")
        save_count(day_number)
        print(f"Contatore aggiornato a Day {day_number}.")
    else:
        print(f"Errore durante la pubblicazione: {pub_result}")

if __name__ == "__main__":
    publish_video()
