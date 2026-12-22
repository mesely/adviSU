# AdviSU — Render dağıtım rehberi

Bu proje bir monorepo'dur. Backend image'ı hem `server/` kodunu hem de `data/` altındaki resmi
veriyi içerir; bu nedenle backend Docker build context'i mutlaka repository kökü olmalıdır.
Frontend, Next.js'in ürettiği statik dosyalardan oluşan bir Render Static Site olarak dağıtılır.

## Yayındaki site

| Servis | Adres | Tür |
|---|---|---|
| `advisu-sabanci-dev` | <https://advisu-sabanci-dev.onrender.com> | Statik site, her zaman açık |
| `advisu-sabanci-dev-api` | <https://advisu-sabanci-dev-api.onrender.com> | Docker, ücretsiz plan, 512 MB |

İkisi de `dev` branch'ini izler; `dev`e her push'ta ilgili servis kendiliğinden yeniden kurulur. API
15 dakika kullanılmazsa uyur, ilk istek yaklaşık bir dakika bekler.

## Kurulum: Blueprint

Bütün ayarlar repository kökündeki [`render.yaml`](../render.yaml) dosyasındadır. Render'da
**New > Blueprint** seçip bu repository'yi ve `dev` branch'ini bağlayın. Render yalnızca şu iki gizli
değeri sorar:

- `GROQ_API_KEY`: Groq hesabındaki anahtar
- `MONGO_URI`: MongoDB Atlas bağlantı adresi (ücretsiz M0 küme yeter; Network Access'te Render'ın çıkış
  adreslerine izin verin)

`AUTH_TOKEN_SECRET`, `ABUSE_HASH_SECRET`, `ADMIN_PASSWORD` ve `STUDENT_PASSWORD` değerlerini Render
kendisi üretir; `admin` ve `student` parolalarını API servisinin **Environment** sayfasında görürsünüz.
`APP_ENV=staging` olduğu için sunucu varsayılan parolalarla açılmaz.

Gizli değerleri hiçbir zaman `.env`, `render.yaml`, ekran görüntüsü veya Git commit'i içine koymayın.

`server/` bir klasördür ve Dockerfile Path olamaz. Context'i `server/` yapmak da hatalıdır; bu durumda
Docker `COPY server/...` ve `COPY data/...` kaynaklarını göremez.

Container komutu `0.0.0.0:${PORT:-8000}` adresine bağlanır. Böylece Render'ın `PORT=10000`
değeri ile yerel Compose'un `PORT=8000` değeri aynı image ile çalışır.

### 512 MB sınırı

Sınır aşılırsa Render logunda `Out of memory`, `SIGKILL` veya exit code `137` görünür. Bu yüzden
yayında:

| Ayar | Etkisi |
|---|---|
| `AUTO_BUILD_VECTOR_INDEX=false`, `ADVISU_LAB_DENSE=false`, `ADVISU_RERANK=off` | Hiçbir embedding modeli yüklenmez; arama BM25F + metadata ile yapılır |
| `INTENT_BERT_ENABLED=0` ve `INTENT_V2_*` yolları | Encoder yerine hafif niyet sınıflandırıcısı çalışır: geliştirme setinde macro-F1 0,713; yereldeki model 0,860 |
| `LOCAL_LLM_ENABLED=false` | Yerel Llama seçeneği gösterilmez; cevapları Groq üretir |

Arama dizini ve kaynak bağlantıları imaj oluşturulurken hazırlanır (`modules/index_snapshot.py`) ve sunucu
açılırken yüklenir. Eskiden ilk soruda kuruluyordu ve bu plan üzerinde yaklaşık 50 saniye sürüyordu.

Yani yayındaki site, soruyu anlamada yereldeki sürümden biraz zayıftır. Tam davranış için daha yüksek
bellekli bir plan gerekir.

## Yönlendirmeler ve derleme

Frontend'e yönlendirme kuralı eklemeyin. Next.js her sayfa için ayrı bir HTML dosyası üretir
(`schedule.html`, `profile.html`). `NEXT_PUBLIC_API_URL` derleme sırasında okunur; değiştirdikten sonra
frontend'i yeniden deploy etmek gerekir. `package.json` değiştiğinde `package-lock.json` dosyasını da
commit edin; `npm ci` ikisi uyuşmazsa durur.

## Deploy sonrası doğrulama

Backend deploy tamamlandıktan sonra:

```bash
curl -fsS https://advisu-sabanci-dev-api.onrender.com/test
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
