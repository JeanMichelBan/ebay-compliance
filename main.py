"""
eBay Compliance Endpoint
========================
Serveur Flask minimal pour satisfaire l'exigence eBay de
"Marketplace Account Deletion Notifications".

Deploy sur Railway → coller l'URL dans le dashboard eBay Developer.
"""

import hashlib
import hmac
import json
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# Récupéré dans le dashboard eBay Developer → Alerts & Notifications
VERIFICATION_TOKEN = os.getenv("EBAY_VERIFICATION_TOKEN", "")
ENDPOINT_URL       = os.getenv("EBAY_ENDPOINT_URL", "")  # L'URL publique de CE serveur + /ebay/deletion


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "ebay-compliance-endpoint"}), 200


@app.route("/ebay/deletion", methods=["GET", "POST"])
def ebay_deletion():
    """
    GET  → Challenge de vérification eBay (prouve que tu contrôles l'endpoint)
    POST → Notification de suppression de compte (à logger / traiter)
    """

    # ── Challenge de vérification (GET) ──────────────────────────────────
    if request.method == "GET":
        challenge_code = request.args.get("challenge_code")
        if not challenge_code:
            return jsonify({"error": "challenge_code manquant"}), 400

        # Hash SHA-256 : challengeCode + verificationToken + endpointUrl
        hash_input = challenge_code + VERIFICATION_TOKEN + ENDPOINT_URL
        challenge_response = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return jsonify({"challengeResponse": challenge_response}), 200

    # ── Notification de suppression (POST) ───────────────────────────────
    if request.method == "POST":
        # Vérifier la signature X-EBAY-SIGNATURE (optionnel mais recommandé)
        payload = request.get_json(silent=True) or {}

        # Logger la suppression (RGPD : supprimer les données utilisateur si tu en stockes)
        user_id = payload.get("userId", "inconnu")
        print(f"[DELETION] Suppression compte eBay : userId={user_id} | payload={json.dumps(payload)}")

        # ⚠️  Si tu stockes des données utilisateur eBay quelque part,
        #     c'est ici qu'il faut les supprimer (obligation RGPD/eBay).
        #     Pour un bot lecture seule, il n'y a rien à faire.

        return jsonify({"status": "received"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
