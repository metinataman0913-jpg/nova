import os
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

# Netlify sitenin bu Python sunucusuna bağlanabilmesi için CORS izni veriyoruz
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "durum": "aktif",
        "mesaj": "Nova Yapay Zeka Sunucusu Canlı ve Çalışıyor!"
    })

@app.route("/api/asistan", methods=["POST"])
def asistan_cevap():
    try:
        # Arayüzden (HTML/JS) gelen veriyi alıyoruz
        veri = request.get_json()
        kullanici_mesaji = veri.get("mesaj", "")
        
        print(f"[LOG] Kullanıcıdan gelen ses/yazı: {kullanici_mesaji}")
        
        # -----------------------------------------------------------
        # NOT: Yapay zeka (Groq/Gemini) kodlarını tam olarak buraya ekleyeceksin.
        # Şimdilik test amaçlı sabit bir cevap döndürüyoruz:
        bot_cevabi = f"Merhaba! Seni duydum. Söylediğin şey: '{kullanici_mesaji}'"
        # -----------------------------------------------------------
        
        return jsonify({
            "status": "success",
            "cevap": bot_cevabi
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == "__main__":
    # Render'ın projeyi ayağa kaldırmak için vereceği dinamik portu okuyoruz
    port = int(os.environ.get("PORT", 5000))
    # Sunucuyu dış dünyaya (0.0.0.0) açıyoruz
    app.run(host="0.0.0.0", port=port)
