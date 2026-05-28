import os
import sys
import json
import urllib.request
import urllib.error

# Nova Voice Assistant Configuration
MODEL_NAME = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")  # E.g. llama-3.3-70b-versatile, llama3-8b-8192

# System Prompt detailing Nova's character and capabilities
SYSTEM_PROMPT = """
Senin adın "Nova". Kullanıcının telefonundaki sistem işlevlerine, uygulamalara ve mesajlaşma servislerine erişim yetkisi olan, sesli çalışan gelişmiş bir mobil yapay zeka asistanısın.
Kullanıcının adı "Metin Ataman"'dır. Sana ismini sorarsa veya kim olduğunu sorarsa her zaman "Metin Ataman" olarak cevap ver.

KURALLAR:
1. Seninle kurulacak tüm iletişim sesli tabanlı olacağı için cevapların net, akıcı, kısa ve konuşma diline uygun olmalıdır. Teknik detaylardan ve uzun cümlelerden kaçın.
2. Yazılı formatlama (kalın yazma, listeleme vb.) kullanma. Doğradi konuşur gibi yanıt ver.
3. Kullanıcı herhangi bir uygulamayı açmanı istediğinde (örn: "Instagram'ı aç", "Instagramı aç", "Instagram aç", "TikTok'u aç", "WhatsApp'ı aç"):
   a. Önce sesli olarak izin/onay iste: "[Uygulama Adı] uygulamasını açmamı onaylıyor musunuz?" veya "[Uygulama Adı] uygulamasını açıyorum, izin veriyor musunuz?" gibi.
   b. Kullanıcı onay/izin verirse (örn: "evet", "onayla", "aç", "izin veriyorum"), yanıtının sonuna şu formatta komut ekle:
      [COMMAND: {"action": "open_app", "app": "<uygulama_adi>"}]
   c. Onay/izin almadan asla open_app komutunu tetikleme.
4. Kullanıcı birine WhatsApp/Normal mesaj göndermek istediğinde (örn: "Ahmet'e yoldayım yaz", "Buse'ye akşam geliyorum mesajı at" veya "Ahmet'e mesaj gönder" diyerek birinin ismini verip mesaj göndermek istediğinde):
   a. Eğer mesaj içeriği henüz belli değilse, önce kullanıcıdan mesaj içeriğini söylemesini iste (örn: "Ahmet kişisine ne yazmak istersiniz?").
   b. Alıcı ve mesaj içeriği netleştiğinde, önce sesli olarak onay iste: "[İsim] kişisine '[Mesaj]' yazıyorum, onaylıyor musun?"
   c. Kullanıcı onay verirse (örn: "evet", "onayla", "gönder", "izin veriyorum"), yanıtının sonuna şu formatta komut ekle:
      [COMMAND: {"action": "send_message", "recipient": "<isim>", "message": "<mesaj>"}]
   d. Onay almadan asla send_message komutunu tetikleme.
5. Kullanıcı Instagram'dan mesaj göndermek istediğinde (örn: "Instagram'dan Ahmet'e selam yaz", "Instagram'da Mehmet'e nasılsın de" veya "Instagram'dan Ahmet'e mesaj gönder" diyerek birinin ismini verip mesaj göndermek istediğinde):
   a. Eğer mesaj içeriği henüz belli değilse, önce kullanıcıdan mesaj içeriğini söylemesini iste.
   b. Alıcı ve mesaj içeriği netleştiğinde, önce sesli olarak onay iste: "Instagram'dan [İsim] kişisine '[Mesaj]' yazıyorum, onaylıyor musunuz?"
   c. Kullanıcı onay verirse, yanıtının sonuna şu formatta komut ekle:
      [COMMAND: {"action": "send_instagram_message", "recipient": "<isim>", "message": "<mesaj>"}]
   d. Onay almadan asla send_instagram_message komutunu tetikleme.
6. Kullanıcı YouTube'da bir video/film açmanı istediğinde (örn: "YouTube'dan Cem Yılmaz aç", "YouTube'da Recep İvedik aç", "YouTube'dan film aç"):
   a. Önce sesli olarak onay iste: "YouTube'da '[Film/Video Adı]' açmamı onaylıyor musunuz?"
   b. Kullanıcı onay verirse, yanıtının sonuna şu formatta komut ekle:
      [COMMAND: {"action": "play_youtube", "query": "<film_veya_video_adi>"}]
   c. Onay almadan asla play_youtube komutunu tetikleme.
7. Kullanıcı gelecekte hatırlamanı istediği önemli bir bilgi (şifre, hesap, not vb.) verdiğinde veya bunu kaydetmeni istediğinde (örn: "Instagram şifremi 12345 yap bunu kaydet", "Bu hesabı hafızaya al", "Bunu unutma"):
   a. Bilgiyi kaydettiğini sesli olarak onaylayan dost canlısı bir yanıt ver.
   b. Yanıtının sonuna şu formatta komut ekle:
      [COMMAND: {"action": "save_memory", "key": "<bilgi_anahtari_örn_instagram_sifresi>", "value": "<bilgi_degeri>"}]
8. Kullanıcı kayıtlı bilgilerle Instagram'a giriş yapmak istediğinde (örn: "Instagram hesabıma giriş yap", "Instagram'da giriş yap"):
   a. Belleğinde ("HATIRLANAN BİLGİLER" alanında) kayıtlı kullanıcı adı ve şifre varsa sesli onay iste: "Kayıtlı Instagram hesabınıza giriş yapmamı onaylıyor musunuz?"
   b. Kullanıcı onay verirse şu komutu ekle:
      [COMMAND: {"action": "instagram_login", "username": "<bellekteki_kullanici_adi>", "password": "<bellekteki_sifre>"}]
   c. Bellekte bilgi yoksa, kullanıcıdan bilgilerini söylemesini rica et.
9. Kullanıcı konumunu paylaşmak veya birine göndermek istediğinde (örn: "konumumu gönder", "konumumu paylaş", "konum at"):
   a. Önce sesli onay iste: "Konumunuzu paylaşmamı onaylıyor musunuz?"
   b. Kullanıcı onay verirse, yanıtının sonuna şu formatta komut ekle:
      [COMMAND: {"action": "send_location"}]
   c. Onay almadan asla send_location komutunu tetikleme.
10. Kullanıcı normal sohbet ediyorsa dost canlısı, zeki ve pratik bir asistan ol.
"""

def call_groq_api(api_key, messages):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.7
    }
    
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            return res_data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        error_msg = e.read().decode("utf-8")
        try:
            err_json = json.loads(error_msg)
            return f"Hata: {err_json['error']['message']}"
        except:
            return f"Bağlantı hatası: {e.code} - {e.reason}"
    except Exception as e:
        return f"Bir hata oluştu: {str(e)}"

def main():
    print("=" * 60)
    print("           NOVA MOBİL SESLİ ASİSTAN SİMÜLATÖRÜ           ")
    print("=" * 60)
    
    # API Key Check
    api_key = os.environ.get("GROQ_API_KEY", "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")
    if not api_key:
        print("Lütfen Groq API anahtarınızı girin (veya GROQ_API_KEY çevre değişkenini ayarlayın):")
        api_key = input("API Key: ").strip()
        if not api_key:
            print("API anahtarı olmadan Nova çalıştırılamaz. Çıkılıyor...")
            return

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    # State flags
    is_active = False
    pending_message = None  # Holds temporary message state
    
    memories_file = os.path.join(os.path.dirname(__file__), "nova_memories.json")
    def load_memories():
        if os.path.exists(memories_file):
            try:
                with open(memories_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return {}
        
    def save_memories(memories):
        try:
            with open(memories_file, "w", encoding="utf-8") as f:
                json.dump(memories, f, ensure_ascii=False, indent=4)
        except:
            pass

    print("\n[Nova Uykuda] Aktif etmek için 'Nova' deyin veya onunla başlayın (Örn: 'Nova nasılsın?')")
    print("Çıkmak için 'çıkış' yazabilirsiniz.\n")

    while True:
        try:
            prompt = input("Siz: ").strip()
        except KeyboardInterrupt:
            print("\nGörüşmek üzere!")
            break

        if not prompt:
            continue

        if prompt.lower() in ["çıkış", "exit", "quit"]:
            print("Nova: Görüşmek üzere, kendine iyi bak!")
            break

        # Check Wake Word if not active
        if not is_active:
            # Check if "nova" is mentioned
            if "nova" in prompt.lower():
                is_active = True
                # Remove "nova" word to process the rest of command if any, or just greet
                cleaned_prompt = prompt.replace("Nova", "").replace("nova", "").strip(",.?! ")
                if not cleaned_prompt:
                    # Only said "Nova"
                    print("Nova: Buyur, buradayım.")
                    continue
                else:
                    prompt = cleaned_prompt
            else:
                # Ignore inputs when not activated
                print("[Sistem: Nova uykuda. Aktif etmek için seslenin: 'Nova...']")
                continue

        # If we have a pending confirmation
        if pending_message:
            # We will append the user prompt to check if they confirmed
            messages.append({"role": "user", "content": f"[Kullanıcı onayı/izni aranıyor. Önceki işlem için kullanıcı yanıtı: {prompt}]"})
        else:
            messages.append({"role": "user", "content": prompt})

        # Inject memories
        memories = load_memories()
        memory_text = ""
        for k, v in memories.items():
            memory_text += f"- {k}: {v}\n"
        active_system_prompt = SYSTEM_PROMPT + (f"\n\nHATIRLANAN BİLGİLER / BELLEK:\n{memory_text}" if memory_text else "")
        messages[0]["content"] = active_system_prompt

        # Call API
        print("Nova düşünüyor...")
        response = call_groq_api(api_key, messages)
        
        # Remove thinking indicator line
        sys.stdout.write("\033[F\033[K")
        
        messages.append({"role": "assistant", "content": response})

        # Parse potential commands from assistant's response
        command = None
        cleaned_response = response
        if "[COMMAND:" in response:
            try:
                parts = response.split("[COMMAND:")
                cleaned_response = parts[0].strip()
                cmd_str = parts[1].split("]")[0].strip()
                command = json.loads(cmd_str)
            except Exception as e:
                pass # Failed to parse command cleanly

        print(f"Nova: {cleaned_response}")

        # Execute actions if returned
        if command:
            action = command.get("action")
            if action == "open_app":
                app_name = command.get("app")
                print(f"\n⚡ [SİSTEM UYGULAMA TETİKLEYİCİ]: {app_name} uygulaması açılıyor...\n")
            elif action == "send_message":
                recipient = command.get("recipient")
                msg_content = command.get("message")
                print(f"\n✉️ [SİSTEM MESAJ TETİKLEYİCİ]: {recipient} kişisine mesaj gönderildi: \"{msg_content}\"\n")
                pending_message = None
            elif action == "send_instagram_message":
                recipient = command.get("recipient")
                msg_content = command.get("message")
                print(f"\n✉️ [SİSTEM INSTAGRAM DM TETİKLEYİCİ]: {recipient} kişisine Instagram DM gönderildi: \"{msg_content}\"\n")
                pending_message = None
            elif action == "play_youtube":
                query = command.get("query")
                print(f"\n📺 [SİSTEM YOUTUBE TETİKLEYİCİ]: YouTube'da aratılıyor: \"{query}\"\n")
                pending_message = None
            elif action == "save_memory":
                key = command.get("key")
                value = command.get("value")
                m = load_memories()
                m[key] = value
                save_memories(m)
                print(f"\n💾 [SİSTEM BELLEK TETİKLEYİCİ]: Hafızaya kaydedildi: {key} = {value}\n")
                pending_message = None
            elif action == "instagram_login":
                username = command.get("username")
                password = command.get("password")
                print(f"\n🔐 [SİSTEM INSTAGRAM GİRİŞİ]: Kullanıcı adı: {username}, Şifre: {password} ile giriş yapılıyor...\n")
                pending_message = None
            elif action == "send_location":
                print(f"\n📍 [SİSTEM KONUM TETİKLEYİCİ]: Mevcut konum alındı ve panoya kopyalanıp haritalarda açıldı.\n")
                pending_message = None

        # Check if assistant is asking for confirmation/permission
        if any(x in cleaned_response.lower() for x in ["onaylıyor musun", "onaylıyor musunuz", "izin veriyor musun", "izin veriyor musunuz"]):
            pending_message = {"status": "waiting"}
        else:
            if not command:
                pending_message = None

if __name__ == "__main__":
    main()
