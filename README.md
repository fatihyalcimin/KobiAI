# KobiPilot

KobiPilot, KOBİ ve kooperatifler için geliştirilen yapay zeka destekli sipariş, stok, kargo ve tedarik asistanıdır. Hackathon demosunda kullanıcı doğal dilde soru sorar; backend sabit CSV demo verilerinden SQLite veritabanını sorgular ve kısa, güvenilir Türkçe yanıt üretir.

## Problem Tanımı

Küçük işletmelerde sipariş durumu, stok seviyesi, kargo riski ve tedarik aksiyonları farklı dosya ve kanallarda dağınık kalabilir. Bu durum müşteri iletişimini yavaşlatır, kritik stokların geç fark edilmesine ve kargo gecikmelerinin operasyonu zorlamasına neden olur.

## Çözüm Yaklaşımı

KobiPilot, CSV tabanlı sabit demo verilerini SQLite'a aktarır. FastAPI katmanı sipariş, stok, kargo ve tedarik niyetlerini çözer; ilgili veriyi sorgular ve cevabı OpenAI-compatible LLM API ile üretir. Chat akışında yerel fallback cevap üretilmez; API anahtarı, kota veya bağlantı sorunu varsa kullanıcıya açık hata gösterilir. Model yanıtları demo verisi dışında bilgi uydurmaması için yalnızca SQLite'tan gelen bağlamla sınırlandırılır.

## Kullanılan Teknolojiler

- Frontend: React + Vite
- Stil: Tailwind CSS
- Backend: Python + FastAPI
- Veritabanı: SQLite
- ORM: SQLAlchemy
- AI: OpenAI-compatible LLM API
- API haberleşmesi: REST

## Mimari

- `backend/app/models.py`: CSV kolonlarına göre SQLAlchemy modelleri
- `backend/app/seed_data.py`: CSV dosyalarını SQLite'a aktarır
- `backend/app/crud.py`: sorgular, niyet çıkarımı ve LLM için veri bağlamı
- `backend/app/ai_service.py`: OpenAI-compatible LLM entegrasyonu
- `backend/app/routers/`: REST endpointleri
- `frontend/src/pages/ChatPage.jsx`: chat deneyimi
- `frontend/src/pages/DashboardPage.jsx`: operasyon paneli

## CSV Verileri

Ana veri kaynağı şu dosyalardır:

- `backend/app/data/customers.csv`
- `backend/app/data/products.csv`
- `backend/app/data/orders.csv`
- `backend/app/data/shipments.csv`
- `backend/app/data/inventory.csv`
- `backend/app/data/suppliers.csv`
- `backend/app/data/procurement_recommendations.csv`

`backend/app/data/kobipilot_mock_data.json` yalnızca referans/yedek veri olarak tutulur; seed ve API akışında kullanılmaz. Veriler hackathon demosu için sentetik/mock verilerdir.

## Kurulum

Backend:

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app/seed_data.py
python -m uvicorn app.main:app --reload --reload-dir app
```

`--reload-dir app`, Uvicorn'un `backend/venv` klasörünü izlemesini engeller. Bu ayar özellikle Windows'ta sürekli reload/loading sorunlarını önler.

```powershell
python -m uvicorn app.main:app --reload --reload-dir app
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Frontend varsayılan olarak `http://127.0.0.1:5173`, backend `http://127.0.0.1:8000` üzerinden çalışır. Gerekirse frontend için `VITE_API_BASE_URL` ayarlanabilir. API istekleri varsayılan olarak 45 saniyede zaman aşımına düşer; bu süre `VITE_API_TIMEOUT_MS` ile değiştirilebilir.

## .env Ayarı

`backend/.env.example` dosyasını `backend/.env` olarak kopyalayın ve OpenAI API anahtarınızı girin:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_URL=https://skystudio.skymod.tech/api/workflow/llm/v1/
OPENAI_MODEL=gpt-5.4
OPENAI_TIMEOUT_SECONDS=30
```

Anahtar yoksa veya LLM kota/bağlantı hatası verirse chat endpointi yerel cevap üretmez; arayüzde hata mesajı gösterir.

## Seed Kullanımı

```powershell
cd backend
python app/seed_data.py
```

Script tabloları oluşturur, CSV dosyalarını okur ve boş tablolara veri aktarır. Veritabanı CSV kayıt sayılarıyla uyumlu şekilde doluysa tekrar veri eklemez ve `Veritabanı zaten dolu, seed atlandı` mesajı basar. Bir tablo kısmi dolu veya CSV ile uyumsuz görünürse sessizce geçmez; temiz kurulum için `backend/kobipilot.db` dosyasını silip seed komutunu yeniden çalıştırmanızı ister. Rastgele veri üretimi yoktur.

## API Endpointleri

- `POST /chat`
- `GET /dashboard/summary`
- `GET /orders`
- `GET /orders/{order_id}`
- `GET /inventory`
- `GET /inventory/critical`
- `GET /shipments`
- `GET /shipments/delayed`
- `GET /suppliers`
- `POST /actions/supplier-email`
- `GET /health`

## Demo Soruları

- 128 numaralı siparişim nerede?
- 129 numaralı sipariş kargoya verildi mi?
- 130 numaralı siparişte gecikme var mı?
- Gecikme riski olan kargoları göster.
- Hangi ürünlerin stoğu kritik seviyede?
- Organik zeytinyağı stokta var mı?
- Domates salçası stok durumu nedir?
- Çiçek balı için tedarik önerisi var mı?
- Bugünkü operasyon özetini çıkar.
- Tedarik edilmesi gereken ürünler neler?
- Çiçek balı için tedarikçiye mail taslağı hazırla.
- Yasemin Aydın'ın ürünü teslim edildi mi?
- Yasemin Aydın hangi şehirde?
- Teslim edilen siparişler hangileri?
- Organik Zeytinyağı 1L fiyatı nedir?
- Kazdağı Arıcılık Kooperatifi bilgilerini göster.
- Kazdağı Arıcılık Kooperatifi için tedarik önerisi var mı?
- SÜ123815 takip numaralı kargo nerede?
- Aras Kargo siparişleri neler?
- Müşteriler kimler?
- Ürünler neler?
- Tedarikçiler kimler?
- Siparişler neler?
- Stokları göster.
- Kargoları göster.

## Hackathon Demo Akışı

1. `python app/seed_data.py` ile CSV verilerini SQLite'a aktarın.
2. Backend ve frontend'i başlatın.
3. Chat ekranında 128, 129 ve 130 numaralı siparişleri sorun.
4. Kritik stok ve tedarik önerisi sorularını gösterin.
5. Operasyon Paneli'ne geçip özet kartlarını, en çok sipariş edilen ürünleri ve tedarik önerilerini gösterin.
6. Çiçek Balı 850g için tedarikçi mail taslağını üretin.
