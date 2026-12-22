# AdviSU — Render dağıtım rehberi

Bu proje bir monorepo'dur. Backend image'ı hem `server/` kodunu hem de `data/` altındaki resmi
veriyi içerir; bu nedenle backend Docker build context'i mutlaka repository kökü olmalıdır.
Frontend, Next.js'in ürettiği statik dosyalardan oluşan bir Render Static Site olarak dağıtılır.

## Önerilen yöntem: Blueprint

Repository kökündeki [`render.yaml`](../render.yaml) iki servisi tanımlar:

- `advisu-backend`: `server/Dockerfile` kullanan Docker Web Service
- `advisu-frontend`: Node 22 ve npm ile oluşturulan Static Site

Render Dashboard'da **New > Blueprint** seçip bu repository'yi ve `render.yaml` dosyasını bağlayın.
İlk kurulumda Render, `sync: false` olarak işaretlenen şu gizli değerleri ister:

- `GROQ_API_KEY`
- `MONGO_URI`
- `ADMIN_PASSWORD`
- `STUDENT_PASSWORD`

Bu değerleri hiçbir zaman `.env`, `render.yaml`, ekran görüntüsü veya Git commit'i içine koymayın.
Blueprint `main` branch'ini izler. Otomatik deploy kapalıdır; yayına elle alınır.

> Var olan Render servisleri Blueprint'e bağlı değilse `render.yaml` push edilmesi onların Dashboard
> ayarlarını otomatik olarak değiştirmez. Bu durumda aşağıdaki manuel ayarları bir kez uygulayın veya
> servisleri Blueprint üzerinden yönetin.

## Mevcut backend servisini manuel düzeltme

Render Backend > Settings:

| Alan | Değer |
|---|---|
| Branch | `main` |
| Language / Runtime | `Docker` |
| Root Directory | boş |
| Dockerfile Path | `server/Dockerfile` |
| Docker Build Context Directory | `.` |
| Docker Command | boş; image'ın `CMD` satırı kullanılır |
| Health Check Path | `/test` |
| Auto-Deploy | kapalı |

`server/` bir klasördür ve Dockerfile Path olamaz. Context'i `server/` yapmak da hatalıdır; bu durumda
Docker `COPY server/...` ve `COPY data/...` kaynaklarını göremez.

Backend Environment bölümünde:

| Key | Değer / açıklama |
|---|---|
| `PORT` | `10000` |
| `LLM_PROVIDER` | `groq` |
| `GROQ_API_KEY` | gizli Groq anahtarı |
| `GROQ_MODEL_NAME` | `llama-3.3-70b-versatile` |
| `MONGO_URI` | gizli MongoDB Atlas URI |
| `MONGO_DB_NAME` | `advisu` |
| `CATALOG_DATA_DIR` | `/app/data` |
| `DEGREE_DATA_DIR` | `/app/data` |
| `CATALOG_TERM_CODES` | `202601` |
| `CHROMA_PERSIST_DIR` | `/app/chroma_store` |
| `DEFAULT_RETRIEVAL_MODE` | `hybrid_meta` |
| `DEFAULT_PROMPT_STRATEGY` | `structured_lookup` |
| `AUTO_SEED_COURSES` | `true` |
| `AUTO_BUILD_VECTOR_INDEX` | Free için `false` |
| `ADVISU_LAB_DENSE` | Free için `false` |
| `ADVISU_RERANK` | `off` |
| `EMBEDDING_DEVICE` | `cpu` |
| `EMBEDDING_BATCH_SIZE` | Free için `8` |
| `ADMIN_USERNAME`, `STUDENT_USERNAME` | seçilen kullanıcı adları |
| `ADMIN_PASSWORD`, `STUDENT_PASSWORD` | gizli ve güçlü parolalar |

Container komutu `0.0.0.0:${PORT:-8000}` adresine bağlanır. Böylece Render'ın `PORT=10000`
değeri ile yerel Compose'un `PORT=8000` değeri aynı image ile çalışır.

### 512 MB Free instance notu

`ingest_degree_requirements.py` yaklaşık 30 bin kaydı embed eder ve model indirir. Bunu her cold
start'ta çalıştırmak Free instance belleğini aşabilir ve ephemeral dosya sistemi nedeniyle sonuç bir
sonraki instance'a kalmaz. Blueprint bu yüzden:

- başlangıç Chroma ingest'ini kapatır (`AUTO_BUILD_VECTOR_INDEX=false`),
- ikinci dense modeli kapatır (`ADVISU_LAB_DENSE=false`),
- ölçülmüş BM25F + metadata yolunu kullanılabilir bırakır.

Tam dense/Chroma davranışı gerekiyorsa daha yüksek bellekli instance ve `/app/chroma_store` için
persistent disk kullanın ya da indeksi kontrollü bir build/job aşamasında hazırlayın. Bellek hataları
Render logunda çoğunlukla `Out of memory`, `SIGKILL` veya exit code `137` olarak görünür.

## Mevcut frontend servisini manuel düzeltme

Frontend'i **Static Site** olarak oluşturun:

| Alan | Değer |
|---|---|
| Branch | `main` |
| Root Directory | `frontend` |
| Build Command | `npm ci && npm run build` |
| Publish Directory | `out` |
| `NODE_VERSION` | `22.23.1` |
| `NEXT_PUBLIC_API_URL` | `https://advisu-backend.onrender.com` |

Yönlendirme kuralı eklemeyin; eski `/*` → `/index.html` kuralı varsa silin. Next.js her sayfa için ayrı
bir HTML dosyası üretir (`schedule.html`, `profile.html`). `NEXT_PUBLIC_API_URL` derleme sırasında
okunur; değiştirdikten sonra frontend'i yeniden deploy etmek gerekir.

`package.json` değiştiğinde `package-lock.json` dosyasını da commit edin; `npm ci` ikisi uyuşmazsa
durur.

## Deploy sonrası doğrulama

Backend deploy tamamlandıktan sonra:

```bash
curl -fsS https://advisu-backend.onrender.com/test
```

Yanıt HTTP 200 ve `Testing successfull...` içeren JSON olmalıdır. Ardından frontend'i açıp:

1. login akışını,
2. yeni bir chat isteğini,
3. sayfayı `/schedule` veya `/profile` üzerinde doğrudan yenilemeyi,
4. Browser Network panelinde API isteklerinin backend URL'sine gittiğini

kontrol edin. Docker/path ayarı değiştirildiyse ilk sefer **Clear build cache & deploy** kullanın;
normal kod değişikliklerinde standart deploy yeterlidir.

## Yerel eşdeğer

```bash
make up
```

- Frontend: <http://localhost:5173>
- Backend health: <http://localhost:8000/test>
- API docs: <http://localhost:8000/docs>

Yerelde named volume kullanıldığı için `AUTO_BUILD_VECTOR_INDEX=true` varsayılanı uygundur. Verileri
bilerek silmek istemedikçe `docker compose down -v` çalıştırmayın.
