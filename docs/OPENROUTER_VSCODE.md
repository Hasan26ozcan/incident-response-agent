# OpenRouter modellerini VS Code'dan bağlamak (.env ile)

Anahtar yalnızca yerel `.env` dosyasında durur (`.gitignore`'da). Sohbete, koda, commit'e yazılmaz.

1. https://openrouter.ai/keys adresinde yeni bir anahtar oluştur. (Daha önce herhangi bir yerde paylaştığın anahtarı iptal et.)
2. VS Code'da proje klasörünü aç (`File > Open Folder`), `.env.example` dosyasını `.env` olarak kopyala:
   `Copy-Item .env.example .env`
3. `.env` içinde şu satırın başındaki `#` işaretini kaldırıp anahtarı yapıştır:
   `OPENROUTER_API_KEY=sk-or-...`
   (İsteğe bağlı: `OPENROUTER_MODEL=google/gemma-4-31b-it:free`, `OPENROUTER_MIN_INTERVAL=3.5`.)
4. Model kimliğini doğrula: openrouter.ai/models sayfasında "free" filtresiyle tam id'yi kopyala (sonunda `:free` olur).
   Farklıysa `src/incident_agent/measure/campaign.py` içindeki `GEMMA26`/`GEMMA31` satırlarını düzelt.
5. Bağlantı testi (VS Code terminali, `.venv` aktif):
   `python scripts\check_provider.py openrouter/google/gemma-4-31b-it:free`
   `OK ... 'pong'` görmelisin. `NOT READY` = anahtar adı/yeri yanlış, `PROVIDER UNAVAILABLE` = model id'si, kota veya ağ.
6. Ölçüm:
   `python -m incident_agent.measure plan openrouter --sets dev,lab`
   `python -m incident_agent.measure run openrouter --sets lab --resume`
   `python -m incident_agent.measure report openrouter`
   Önce `lab` (5 olay) ile dene, sonra `dev,lab`. Ücretsiz kota dolarsa `--resume` kaldığı yerden devam eder.

VS Code'a özel: `.env` dosyası Python eklentisinin `python.envFile` ayarıyla da yüklenir, ama bu projede gerek yok;
kod `.env`'i kendisi okur (`_load_dotenv`). Terminali `.venv` aktifken proje kökünde aç.

Uyarılar: ücretsiz modellerde istem/çıktı saklanıp eğitimde kullanılabilir; yalnızca sentetik dev/lab verisi gönder.
Ücretsiz modeller maliyet raporunda "fiyatsız = bilinmiyor" görünür, 0 diye uydurulmaz.
