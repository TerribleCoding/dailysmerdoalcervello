import os
import time
import requests

# Prendi le credenziali dalle variabili d'ambiente di GitHub
ACCESS_TOKEN = os.environ.get("IG_ACCESS_TOKEN")
IG_USER_ID = os.environ.get("IG_USER_ID")
VIDEO_URL = os.environ.get("IG_VIDEO_URL")  # URL pubblico del video da pubblicare
CAPTION = "La tua descrizione fissa che vuoi mettere ogni giorno 🚀 #automazione"

def publish_video():
    # Passo 1: Crea il container multimediale per un Reel / Video
    container_url = f"https://graph.facebook.com/v19.0/{IG_USER_ID}/media"
    payload = {
        'media_type': 'REELS', # O 'VIDEO' a seconda delle preferenze
        'video_url': VIDEO_URL,
        'caption': CAPTION,
        'access_token': ACCESS_TOKEN
    }
    
    response = requests.post(container_url, data=payload)
    result = response.json()
    
    if "id" not in result:
        print(f"Errore nella creazione del container: {result}")
        return
    
    creation_id = result["id"]
    print(f"Container creato con successo. ID: {creation_id}. Attendo elaborazione...")
    
    # Passo 2: Attendi che il video sia pronto sui server di Meta (può richiedere qualche secondo)
    time.sleep(60) 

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
    else:
        print(f"Errore durante la pubblicazione: {pub_result}")

if __name__ == "__main__":
    publish_video()
