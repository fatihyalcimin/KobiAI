# KobiPilot

KobiPilot, KOBİ'ler ve üretici kooperatifleri için geliştirilen yapay zeka destekli operasyon asistanıdır. Sipariş, stok, kargo ve tedarik verilerini tek bir web arayüzünde toplar; kullanıcıların doğal dilde soru sorarak operasyon durumunu hızlıca öğrenmesini sağlar.

Proje, Yapay Zeka Hackathon teması kapsamında Python + FastAPI backend, React frontend, SQLite veritabanı ve gpt-5.4 modeliyle çalışan bir prototip olarak geliştirilmiştir.

## Problem Tanımı ve Değer Önerisi

Küçük işletmeler ve kooperatifler sipariş durumlarını, stok seviyelerini, kargo süreçlerini ve tedarik aksiyonlarını çoğu zaman farklı dosyalar, mesajlaşma kanalları veya manuel kontroller üzerinden yönetir. Bu da müşteri sorularına geç yanıt verilmesine, kritik stokların geç fark edilmesine ve gecikme riski olan kargoların operasyonu zorlamasına neden olur.

KobiPilot bu dağınık yapıyı tek bir operasyon ekranında birleştirir. İşletme sahibi veya operasyon sorumlusu:

- Sipariş ve kargo durumlarını doğal dille sorgulayabilir.
- Kritik stoktaki ürünleri hızlıca görebilir.
- Tedarik önerilerini ve tedarikçi iletişim bilgilerini takip edebilir.
- Günlük operasyon özetini panel üzerinden inceleyebilir.
- Tedarikçiye gönderilecek mail taslağını sistemden alabilir.

Bu sayede manuel kontrol yükü azalır, müşteri iletişimi hızlanır ve operasyonel kararlar daha görünür hale gelir.

## Hackathon Temasına Uygunluk

Hackathon teması KOBİ'ler ve kooperatiflerin müşteri iletişimi, sipariş takibi, stok yönetimi, kargo süreçleri ve operasyonel otomasyon problemlerine odaklanmaktadır. KobiPilot bu alanların birkaçını tek prototipte birleştirir:

- **Müşteri iletişimi:** Chat ekranı sipariş, kargo, stok ve müşteri sorularını doğal dilde yanıtlar.
- **Ürün ve sipariş takibi:** Siparişler müşteri, ürün, ödeme, kanal ve kargo bilgileriyle listelenir.
- **Kargo yönetimi:** Gecikme riski, takip numarası, kargo firması ve teslim şehri görünür hale getirilir.
- **Stok ve envanter yönetimi:** Kritik eşik, mevcut stok, depo konumu ve yeniden sipariş miktarı gösterilir.
- **Tedarik aksiyonu:** Kritik ürünler için tedarik önerileri ve mail taslakları hazırlanır.
- **Operasyon paneli:** Günlük sipariş, riskli kargo, kritik stok ve tedarik önerileri tek ekranda özetlenir.

## Kullanılan Teknolojiler

| Katman | Teknolojiler |
| --- | --- |
| Frontend | React 18, Vite 6, Tailwind CSS, lucide-react |
| Backend | Python, FastAPI, Uvicorn |
| Veritabanı | SQLite |
| ORM | SQLAlchemy |
| AI Model | gpt-5.4 |
| Veri Kaynağı | Sentetik CSV demo verileri |
| API İletişimi | REST |

## Sistem Mimarisi

KobiPilot üç ana katmandan oluşur: React tabanlı kullanıcı arayüzü, FastAPI tabanlı backend ve SQLite veritabanı. Demo verileri CSV dosyalarından SQLite'a aktarılır. Frontend tüm listeleme ve chat işlemlerini REST endpointleri üzerinden backend'e gönderir.

```mermaid
flowchart LR
    User["Kullanıcı"] --> Frontend["React + Vite Arayüzü"]
    Frontend --> API["FastAPI REST API"]
    API --> Service["İş Mantığı ve Sorgu Katmanı"]
    Service --> DB["SQLite Veritabanı"]
    Service --> Model["gpt-5.4 Modeli"]
    DB --> Service
    Model --> Service
    Service --> API
    API --> Frontend
```

### Frontend

Frontend, operasyon sorumlusunun tek ekrandan veri okuyabilmesi ve chat ile soru sorabilmesi için tasarlanmıştır.

- `frontend/src/App.jsx`: Sayfa geçişlerini ve ana uygulama düzenini yönetir.
- `frontend/src/pages/ChatPage.jsx`: Doğal dilde operasyon sorularının sorulduğu chat ekranıdır.
- `frontend/src/pages/DashboardPage.jsx`: Günlük operasyon özetini, en çok sipariş edilen ürünleri ve tedarik önerilerini gösterir.
- `frontend/src/pages/OrdersPage.jsx`: Siparişleri müşteri, ürün, durum, kargo ve tutar bilgisiyle listeler.
- `frontend/src/pages/InventoryPage.jsx`: Stok miktarı, kritik eşik ve yeniden sipariş bilgilerini gösterir.
- `frontend/src/pages/ShipmentsPage.jsx`: Kargo firması, takip numarası, teslim şehri ve gecikme riskini listeler.
- `frontend/src/pages/SuppliersPage.jsx`: Tedarikçi iletişim bilgilerini, ürün gruplarını ve termin sürelerini gösterir.
- `frontend/src/api/client.js`: Backend ile REST iletişimini yönetir.

### Backend: Python + FastAPI

Backend, FastAPI ile yazılmıştır ve uygulamanın veri erişimi, iş kuralları, endpointleri ve model çağrısını yönetir.

- `backend/app/main.py`: FastAPI uygulamasını, CORS ayarlarını ve router bağlantılarını tanımlar.
- `backend/app/database.py`: SQLite bağlantısını ve SQLAlchemy oturum yönetimini sağlar.
- `backend/app/models.py`: Müşteri, tedarikçi, ürün, stok, sipariş, kargo ve tedarik önerisi tablolarını tanımlar.
- `backend/app/schemas.py`: API request/response şemalarını içerir.
- `backend/app/crud.py`: Sipariş, stok, kargo, tedarikçi ve dashboard sorgularını yürütür.
- `backend/app/ai_service.py`: gpt-5.4 modeliyle çalışan AI servis katmanını içerir.
- `backend/app/seed_data.py`: CSV demo verilerini SQLite veritabanına aktarır.
- `backend/app/routers/`: Chat, dashboard, sipariş, stok, kargo, tedarikçi ve aksiyon endpointlerini içerir.

## AI Modeli ve Yaklaşımı

Projede gpt-5.4 modeli kullanılmaktadır. Kullanıcı chat ekranından bir soru sorduğunda istek backend'e gider, backend ilgili operasyon verisini hazırlar, istek modele iletilir ve modelden gelen cevap kullanıcıya gösterilir.

Bu yaklaşım sayesinde kullanıcı teknik tablo veya endpoint bilgisi bilmeden "128 numaralı siparişim nerede?", "Hangi ürünlerin stoğu kritik?" veya "Çiçek Balı için tedarikçiye mail taslağı hazırla" gibi doğal dil soruları sorabilir.

## Veri Yapısı

Demo verileri `backend/app/data` klasöründeki CSV dosyalarından okunur ve SQLite veritabanına aktarılır. Veriler hackathon demosu için sentetik olarak hazırlanmıştır.

| Veri | Dosya | Kayıt Sayısı | Açıklama |
| --- | --- | ---: | --- |
| Müşteriler | `customers.csv` | 30 | Müşteri adı, şehir, segment ve iletişim bilgileri |
| Tedarikçiler | `suppliers.csv` | 8 | Tedarikçi adı, yetkili kişi, ürün grubu ve termin bilgisi |
| Ürünler | `products.csv` | 28 | Ürün adı, kategori, SKU, birim, fiyat ve aktiflik |
| Stok | `inventory.csv` | 28 | Mevcut stok, kritik eşik, yeniden sipariş miktarı ve depo konumu |
| Siparişler | `orders.csv` | 60 | Müşteri, ürün, adet, durum, kanal, ödeme ve tutar |
| Kargolar | `shipments.csv` | 60 | Siparişe bağlı takip numarası, firma, durum, teslim tarihi ve gecikme riski |
| Tedarik Önerileri | `procurement_recommendations.csv` | 8 | Kritik stok ürünleri için önerilen miktar, aciliyet ve mail taslağı |

Temel ilişki yapısı:

- Bir müşteri birden fazla sipariş verebilir.
- Her sipariş bir ürüne ve bir müşteriye bağlıdır.
- Her siparişin bir kargo kaydı bulunur.
- Her ürün bir tedarikçiye bağlıdır.
- Her ürünün stok kaydı bulunur.
- Kritik stoktaki ürünler için tedarik önerisi üretilebilir.

`backend/app/data/kobipilot_mock_data.json` referans/yedek veri olarak tutulur. Ana seed ve API akışı CSV dosyaları üzerinden ilerler.

## API Endpointleri

| Method | Endpoint | Açıklama |
| --- | --- | --- |
| `GET` | `/health` | Backend sağlık kontrolü |
| `POST` | `/chat` | Doğal dilde operasyon sorusu gönderir |
| `GET` | `/dashboard/summary` | Günlük operasyon özetini döndürür |
| `GET` | `/orders` | Sipariş listesini döndürür |
| `GET` | `/orders/{order_id}` | Tek sipariş detayını döndürür |
| `GET` | `/inventory` | Stok listesini döndürür |
| `GET` | `/inventory/critical` | Kritik stoktaki ürünleri döndürür |
| `GET` | `/shipments` | Kargo listesini döndürür |
| `GET` | `/shipments/delayed` | Gecikme riski olan kargoları döndürür |
| `GET` | `/suppliers` | Tedarikçi listesini döndürür |
| `POST` | `/actions/supplier-email` | Ürün için tedarikçi mail taslağı döndürür |

### Örnek Chat İsteği

```http
POST /chat
Content-Type: application/json
```

```json
{
  "message": "128 numaralı siparişim nerede?",
  "history": []
}
```

### Örnek Tedarikçi Mail Taslağı İsteği

```http
POST /actions/supplier-email
Content-Type: application/json
```

```json
{
  "product_name": "Çiçek Balı 850g"
}
```

## Kurulum ve Çalıştırma

### 1. Backend Kurulumu

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

`backend/.env.example` dosyasını `backend/.env` olarak kopyalayın ve gerekli model ayarlarını girin.

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-5.4
OPENAI_TIMEOUT_SECONDS=30
```

Demo verilerini SQLite veritabanına aktarın:

```powershell
python app/seed_data.py
```

Backend'i başlatın:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Backend varsayılan olarak şu adreste çalışır:

```text
http://127.0.0.1:8000
```

### 2. Frontend Kurulumu

Yeni bir terminal açın:

```powershell
cd frontend
npm install
npm run dev
```

Frontend varsayılan olarak şu adreste çalışır:

```text
http://127.0.0.1:5173
```

Gerekirse frontend için API adresi ve istek zaman aşımı ayarlanabilir:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_API_TIMEOUT_MS=45000
```

## Demo Akışı

1. Backend ve frontend'i başlatın.
2. `python app/seed_data.py` ile demo verilerinin SQLite'a aktarıldığından emin olun.
3. Chat ekranında `128 numaralı siparişim nerede?` sorusunu sorun.
4. `129 numaralı sipariş kargoya verildi mi?` sorusuyla hazırlık/kargo durumunu gösterin.
5. `130 numaralı siparişte gecikme var mı?` sorusuyla gecikme riskini gösterin.
6. `Hangi ürünlerin stoğu kritik seviyede?` sorusuyla stok yönetimi senaryosunu gösterin.
7. `Çiçek Balı için tedarikçiye mail taslağı hazırla` sorusuyla aksiyon üretme bölümünü gösterin.
8. Operasyon Paneli'ne geçerek günlük özet kartlarını, en çok sipariş edilen ürünleri ve tedarik önerilerini gösterin.
9. Siparişler, Stok Yönetimi, Kargo Takibi ve Tedarikçiler ekranlarını gezerek verinin tek panelde toplandığını gösterin.

## Örnek Sorular

- 128 numaralı siparişim nerede?
- 129 numaralı sipariş kargoya verildi mi?
- 130 numaralı siparişte gecikme var mı?
- Gecikme riski olan kargoları göster.
- Hangi ürünlerin stoğu kritik seviyede?
- Organik Zeytinyağı 1L stokta var mı?
- Domates Salçası stok durumu nedir?
- Çiçek Balı için tedarik önerisi var mı?
- Çiçek Balı için tedarikçiye mail taslağı hazırla.
- Bugünkü operasyon özetini çıkar.
- Yasemin Aydın'ın ürünü teslim edildi mi?
- Kazdağı Arıcılık Kooperatifi bilgilerini göster.
- Aras Kargo siparişleri neler?
- Müşteriler kimler?
- Ürünler neler?
- Tedarikçiler kimler?

## Kullanılan Kaynaklar ve Araçlar

- FastAPI dokümantasyonu
- React ve Vite dokümantasyonu
- SQLAlchemy dokümantasyonu
- Tailwind CSS dokümantasyonu
- Sentetik KOBİ/kooperatif operasyon veri seti


