from flask import Flask, request
import requests
import os

app = Flask(__name__)

# 🔐 Ton token de vérification (à définir dans Render ET dans Facebook Webhook)
# 👉 À remplacer par le même que celui entré dans la configuration du Webhook Facebook
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")

# 🔑 Token d’accès à ta page Facebook
# 👉 À récupérer depuis https://developers.facebook.com > Produits > Messenger > Jeton de la page
# 👉 À définir comme variable d’environnement dans Render (clé : PAGE_ACCESS_TOKEN)
PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN")

# ✅ Facebook envoie une requête GET pour vérifier que ton webhook fonctionne
@app.route("/", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    print("📡 [Webhook] Requête de vérification reçue")

    # Vérification du token
    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("✅ [Webhook] Vérification réussie")
        return challenge, 200
    else:
        print("❌ [Webhook] Vérification échouée")
        return "Erreur de vérification", 403

# 📥 Facebook envoie ici les messages reçus via POST
@app.route("/", methods=["POST"])
def webhook():
    data = request.get_json()
    print("📥 Message JSON reçu :", data)

    # On vérifie que c’est bien un événement Messenger de page
    if data.get("object") == "page":
        for entry in data.get("entry", []):
            for message_event in entry.get("messaging", []):
                sender_id = message_event["sender"]["id"]

                # Si c’est un message texte
                if "message" in message_event and "text" in message_event["message"]:
                    message_text = message_event["message"]["text"]
                    print(f"📨 Message reçu de {sender_id} : {message_text}")

                    # Répondre en renvoyant exactement le même message
                    send_message(sender_id, message_text)

    return "OK", 200

# 📨 Fonction pour envoyer un message via l’API Graph Facebook
def send_message(recipient_id, message_text):
    url = "https://graph.facebook.com/v17.0/me/messages"
    params = {
        "access_token": PAGE_ACCESS_TOKEN  # 💬 Doit être valide et lié à ta page
    }
    data = {
        "recipient": {"id": recipient_id},
        "message": {"text": message_text}
    }

    # Appel API POST
    response = requests.post(url, params=params, json=data)
    print("📬 Réponse Facebook :", response.status_code, response.text)

# 🚀 Lancer le serveur (Render utilisera le port 5000)
if __name__ == "__main__":
    print("🚀 Serveur Flask lancé sur http://localhost:5000 (ou Render)")
    app.run(host="0.0.0.0", port=5000)
