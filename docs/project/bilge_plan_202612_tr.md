# adviSU × Bilge-9B — mimari seçenekleri ve çalışma planı (Aralık 2026)

Durum: **karar verildi (21 Aralık 2026): MVP = C, hızlı yedek = A.** İngilizce özet ve görevler: `ROADMAP_v1.1.md`, `BACKLOG.md`. Bu doküman hiçbir kodu değiştirmez. Her adım ayrı onayla
başlar.

Kaynaklar:

- LLM ders notları: `docs/handbook/LLM/` (aslı: Drive `adviSU-bilge/handbook/`). En çok 07 (RAG), 10
  (quantization), 11 (SFT/LoRA/DPO) ve 12 (değerlendirme) kullanıldı.
- Repo ölçümleri: `docs/evaluation_summary_202612.md`.
- Model dosyaları: `~/models/BILGEM-AI/Bilge-9B-base` (README, LICENSE, TRADEMARK.md,
  tokenizer_config.json).

---

## 1. Başlangıç noktası (ölçülmüş)

| Katman | Şu an | Sayı | Hedef |
|---|---|---|---|
| Retrieval v4 (structural routing) | BM25F + e5-small, RRF | test Hit@5 **0.978**, Recall@10 **0.972** (n = 2,013) | korunacak (≥ 0.97) |
| Intent v2 | e5-base + LR | macro-F1 0.779 | değişmiyor |
| Local generator | Llama 3.1 8B Instruct, MLX 3-bit | test acceptable **0.54**, faithful ~0.58, language 1.00 | **acceptable ≥ 0.80, faithful ≥ 0.80** |

Projenin zayıf halkası retrieval değil, **generation**. Recall zaten 0.97; Bilge'nin asıl katkısı
Türkçe cevap kalitesinde ve kaynağa sadakatte olmalı.

## 2. Bilge-9B-base hakkında kesin bilgiler

- **Mimari:** `Qwen3ForCausalLM`, 36 katman, GQA (32 Q / 8 KV head), 40,960 token bağlam, bf16,
  ~18 GB. Bu yüzden `mlx-lm`, `transformers`, `peft`, `trl` ve vLLM doğrudan destekler.
- **Base model, chat modeli değil.** README'ye göre talimat izlemez, metni devam ettirir
  (not 11.1: "internet simülatörü").
- **Chat şablonu yok, ama ChatML token'ları var.** `tokenizer_config.json` içinde
  `bos = <|im_start|>`, `eos = <|im_end|>`, `pad = <|pad|>`, fakat `chat_template` alanı boş.
  Dolayısıyla ChatML şablonunu biz yazıp eğitimde ve inference'ta **birebir aynısını** kullanacağız
  (not 11.2: şablon uyuşmazsa model anlamsız çıktı üretir).
- **Lisans (Bilge Community License 1.0):**
  - Türev model adı kendi adımızla başlamalı, ör. `adviSU-Bilge-9B-TR`. `Bilge-Instruct` gibi
    adlar yasak.
  - Ürünün "about" sayfasında ve dokümanda **"Built with Bilge"** notu ve
    https://bilge.gov.tr/license linki zorunlu. Türkçesi de kullanılabilir: "Bilge ile
    geliştirilmiştir".
  - Çıktıların eğitimde kullanılmasına izin var.
- **Öğretmen model seçimi (dikkat):** Sentetik eğitim verisini Llama üreten bir öğretmenle
  üretirsek Llama lisansı türev model adının "Llama" ile başlamasını ister. Bu, Bilge'nin adlandırma
  kuralıyla çakışır. Öğretmen olarak Apache-2.0 lisanslı bir model kullanılmalı.

## 3. Notlardan çıkan değerlendirme kriterleri

| # | Kriter | Not | Neden önemli |
|---|---|---|---|
| K1 | Base → instruct için **SFT şart**: ChatML, `assistant_only_loss`, label `-100` | 11.1–11.2 | Aksi hâlde model soruya soruyla devam eder |
| K2 | **Kalite > miktar** (LIMA): 1–3k temiz alan örneği + genel Türkçe instruct karışımı | 11.2 | Asıl sinyal az ama doğru örnekten gelir |
| K3 | **QLoRA / LoRA** (NF4 base + BF16 adaptör), sonra merge | 11.3–11.4 | 9B full FT ~144 GB ister; A100'de LoRA rahat sığar |
| K4 | **Hizalama:** faithfulness için DPO; ödül model ve RL döngüsü gerekmez | 11.5 | Halüsinasyonu ve "bilmiyorum" davranışını iter |
| K5 | **Servis:** 8 GB M2'de 3/4-bit MLX; KV cache 8-bit | 10.4, 10.7 | Mac'e sığmayan model kullanılamaz |
| K6 | **Ölçüm:** Ragas dörtlüsü + mevcut acceptable/faithful + language; test bir kez skorlanır; contamination kontrolü | 7.10, 12.6–12.7 | Goodhart ve test sızıntısını önler |
| K7 | **Türkçe kontrol:** TR-MMLU / TurkishMMLU örneklemiyle genel yetenek kaybı yok mu | 12.5 | İnce ayar genel Türkçeyi bozmasın |
| K8 | **Retrieval regresyonu yok:** Recall@10 ≥ 0.97 | 7.9 | Mevcut kazanım korunmalı |

Puanlama ağırlıkları: **Potansiyel %40** (K1, K2, K4, K6 hedeflerine ne kadar yaklaşır),
**Uygulanabilirlik %35** (K3, K5, veri ve donanım), **Hız %25** (1 ayda MVP).

> Puanlar ölçüm değil, bu kriterlere göre verilmiş gerekçeli tahminlerdir. Gerçek sayılar 6.
> bölümdeki ölçümlerden gelecek.

---

## 4. Mimari seçenekleri

### A — Bilge-SFT: klasik instruct

Genel Türkçe instruct verisi (~20k, Aya-tr ve benzeri) ile adviSU RAG cevap verisi (~3k) karışımı
kullanılır. QLoRA SFT, ChatML şablonu, merge, MLX 3-bit ve mevcut pipeline'a yeni bir provider
olarak bağlama.

```mermaid
flowchart LR
  subgraph Colab["Colab A100"]
    D1[Genel TR instruct ~20k] --> MIX[Karışım + ChatML]
    D2[adviSU RAG cevapları ~3k<br/>öğretmen + grounding filtresi] --> MIX
    MIX --> SFT[QLoRA SFT<br/>assistant_only_loss]
    SFT --> MRG[LoRA merge -> bf16]
  end
  MRG --> Q[Mac: stream_quantize<br/>MLX 3-bit ~4 GB]
  Q --> P[provider: local-bilge]
  subgraph adviSU["adviSU pipeline (değişmez)"]
    R[retrieval v4] --> P --> G[grounding v2 + confidence]
  end
```

| | İlk | İyileştirilmiş | Nasıl iyileşti |
|---|---:|---:|---|
| Potansiyel | 72 | 80 | 1.5k elle kontrol edilmiş alan örneği (LIMA) ve "bilmiyorum" örnekleri eklendi |
| Uygulanabilirlik | 88 | 92 | Mevcut `stream_quantize.py` ve OpenAI-uyumlu `mlx_server.py` yeniden kullanılıyor |
| Hız | 85 | 88 | Hazır TRL `SFTTrainer` reçetesi; tek notebook |
| **Toplam** | **81** | **86** | |

### B — Bilge-SFT + DPO: faithfulness hizalaması

A'nın üstüne DPO eklenir. "chosen" örnekleri grounding v2'den geçen cevaplar, "rejected" örnekleri
halüsinasyonlu ya da kaynaksız cevaplar olur. Etiketleme otomatik yapılır: `claim_coverage` claim
desteğini ölçer.

```mermaid
flowchart LR
  SFTM[A'nın SFT modeli] --> GEN[Her soru için 4 cevap üret]
  GEN --> LBL{claim_coverage v2<br/>destek oranı}
  LBL -->|yüksek| CH[chosen]
  LBL -->|düşük / kaynaksız| RJ[rejected]
  CH --> DPO[DPO, beta 0.1<br/>ref = SFT modeli]
  RJ --> DPO
  DPO --> MRG[merge -> MLX 3-bit -> local-bilge]
```

| | İlk | İyileştirilmiş | Nasıl iyileşti |
|---|---:|---:|---|
| Potansiyel | 85 | 90 | Tercih çiftleri insan yerine mevcut grounding ölçümüyle; abstention çiftleri eklendi |
| Uygulanabilirlik | 70 | 80 | Ayrı reward model yok (DPO); etiketleme otomatik |
| Hız | 55 | 65 | Çift üretimi Colab'da vLLM ile toplu yapılıyor (not 10.5) |
| **Toplam** | **72** | **80** | |

### C — Bilge-RAFT: kaynakla cevap vermeye özel SFT (önerilen MVP)

A ile aynı eğitim altyapısı kullanılır, ama alan verisi RAFT biçiminde hazırlanır: soru + doğru
kaynak + 3–4 **çeldirici kaynak** → kaynak numaralı cevap; kaynakta yoksa "bilmiyorum".
Model tam da adviSU'nun yapacağı işi öğrenir: getirilen kaynaklar arasında doğrusunu seçmek,
alıntı yapmak ve gerektiğinde cevap vermemek. Bu, not 7'deki "lost in the middle" ve halüsinasyon
sorunlarını doğrudan hedefler. Çeldiriciler retrieval v4'ün kendi top-10 sonuçlarından gelir, yani
gerçek dağılımdan.

```mermaid
flowchart TB
  subgraph Data["Veri (Hafta 1, bu bilgisayar + Colab)"]
    Q[Benchmark dışı soru havuzu<br/>şablon + parafraz] --> RET[retrieval v4 top-10]
    RET --> RAFT[Oracle kaynak + 3-4 çeldirici]
    RAFT --> TEA[Öğretmen cevabı<br/>Apache-2.0 model]
    TEA --> FIL{grounding v2 + dil kontrolü}
    FIL -->|geçti| DS[(RAFT seti ~3-5k)]
    FIL -->|kaldı| DROP[at]
    GEN[Genel TR instruct ~10-20k] --> DS
    ABS[Kaynak yok -> 'bilmiyorum' ~%15] --> DS
  end
  subgraph Train["Eğitim (Hafta 2, Colab A100)"]
    DS --> SFT[QLoRA r=16, ChatML,<br/>assistant_only_loss]
    SFT --> EV1[dev eval: acceptable,<br/>faithful, Ragas, TR-MMLU örneklemi]
  end
  subgraph Serve["Servis (Hafta 3, Mac)"]
    EV1 --> MRG[merge -> MLX 3-bit]
    MRG --> PROV[provider: local-bilge<br/>model picker'da seçilir]
  end
  PROV --> TEST[Hafta 4: prereg test x1]
```

| | İlk | İyileştirilmiş | Nasıl iyileşti |
|---|---:|---:|---|
| Potansiyel | 82 | 90 | Çeldiriciler v4'ün gerçek hatalarından; %15 abstention; genel TR karışımı ile genel yetenek korunuyor (K7) |
| Uygulanabilirlik | 80 | 86 | Veri hattı repodaki retrieval + `claim_coverage` modüllerini yeniden kullanıyor; yeni bağımlılık yok |
| Hız | 75 | 82 | A ile aynı notebook; sadece veri biçimi farklı |
| **Toplam** | **80** | **87** | |

### D — Bilge-Assist: Bilge yardımcı rolde, Llama cevap veriyor

Bilge sadece Türkçe sorgu yeniden yazımı ve HyDE için kullanılır; dense retrieval
Bilge-embedding-1B ile yapılır. Cevap üretimi Llama 3.1 8B'de kalır.

```mermaid
flowchart LR
  U[Soru TR] --> RW[Bilge-9B few-shot<br/>sorgu yeniden yazım / HyDE]
  RW --> RET[retrieval v4 + Bilge-embedding-1B dense]
  RET --> L[Llama 3.1 8B generator]
  L --> G[grounding v2]
```

| | İlk | İyileştirilmiş | Nasıl iyileşti |
|---|---:|---:|---|
| Potansiyel | 45 | 55 | Embedding tek başına ölçülürse belki küçük kazanç; ama Recall 0.97'den fazla yükselecek yer az ve generation dokunulmuyor |
| Uygulanabilirlik | 92 | 94 | Eğitim yok |
| Hız | 92 | 94 | 1 hafta |
| **Toplam** | **73** | **78** | |

Ek risk: 8 GB Mac'te 9B ve Llama aynı anda çalışamaz. İki model sırayla yüklenmek zorunda kalır, bu
da gecikmeyi patlatır.

**Bellek notu (tüm seçenekler için):** Bilge-9B'nin 3-bit hâli yaklaşık 4.3 GB tutar; Llama
3-bit 3.5 GB'tı. `CLAUDE.md` §11, API'nin e5-small, e5-base ve reranker ile 8 GB'ta zaten sınırda
olduğunu kaydediyor. Bu yüzden A/B/C için şunlar ölçülecek:

- `memguard.sh` ile tepe bellek kullanımı
- `mlx_server.py`'nin %30 serbest bellek eşiğinde yüklenip yüklenmediği

Sığmazsa iki çıkış var:

- 2.5-bit / karışık kesinlik (kalite ölçülerek)
- Eval sırasında e5-base intent modelini kapatmak

### Karşılaştırma

| Mimari | Potansiyel | Uygulanabilirlik | Hız | Toplam | 1 ayda MVP? |
|---|---:|---:|---:|---:|---|
| **C — Bilge-RAFT** | 90 | 86 | 82 | **87** | Evet |
| A — Bilge-SFT | 80 | 92 | 88 | 86 | Evet |
| B — SFT + DPO | 90 | 80 | 65 | 80 | Sıkışık; 2. ay için uygun |
| D — Bilge-Assist | 55 | 94 | 94 | 78 | Evet, ama asıl sorunu çözmüyor |

**Öneri: MVP için C. Dev setinde faithful < 0.80 kalırsa 2. ayda B'nin DPO adımı C'nin üstüne
eklenir.** A ve C aynı eğitim altyapısını kullanır, fark sadece veri biçimindedir. Bu yüzden C'yi
seçmek A'ya dönüşü kapatmaz.

---

## 5. Colab A100 çalışma düzeni

- **Notebook'u sen açarsın:** Uygulamadaki tarayıcıda Google hesabınla açtığın Colab sekmesinde
  hücreleri birlikte çalıştırırız. App password'e gerek yok; şifre ya da token'ı ben girmem.
- **Hugging Face token'ı:** Colab'ın **Secrets** bölümüne `HF_TOKEN` olarak sen eklersin. Notebook
  `userdata.get("HF_TOKEN")` ile okur.
- **Kalıcılık:** Checkpoint'ler ve sonuçlar Google Drive'da `adviSU-bilge/` klasörüne yazılır.
  Colab oturumu düşerse kaldığı checkpoint'ten devam eder. Mac sonuçları Drive'dan çeker.
- **Bütçe:** A100 saatte yaklaşık 10–15 compute unit harcar; kesin değeri Colab gösteriyor.
  2,400 unit kabaca 160+ A100 saati eder. C için tahmini kullanım:

  | İş | Süre | Kullanım |
  |---|---|---|
  | Smoke run | ~0.5 sa | ~7 unit |
  | Tam SFT | 3–5 sa/run × 3 config | ~150–220 unit |
  | Eval | — | ~50 unit |

  Bütçenin %15'inden azı yeter.
- **Önce tek bir karar ver:** Colab'da ana iş A100 40 GB'de QLoRA ile yapılır. 80 GB A100
  verilirse bf16 LoRA da denenir.

## 6. Ölçüm planı (preregistration)

Test seti bir kez okunur. Karar kuralı eğitimden önce yazılır.

1. **Birincil:** Generation test seti (mevcut v2, n = 24 + yeni RAFT test ayrımı) üzerinde
   acceptable ve faithful. Eşik: her ikisi ≥ 0.80. Llama'ya karşı paired bootstrap ile
   istatistiksel olarak üstün olmalı.
2. **Ragas dörtlüsü:** faithfulness, answer relevance, context precision, context recall.
   - Hakem farklı aileden bir model olmalı (self-preference bias, not 12.4).
   - Pozisyon değiştirilerek iki kez çalıştırılır.
3. **Koruma metrikleri:**
   - language match 1.00
   - Retrieval Recall@10 ≥ 0.97 (değişmemeli)
   - TR-MMLU / TurkishMMLU 500 soruluk örneklemde base'e göre en fazla −2 puan
4. **Contamination:** Eğitim sorularının şablon ailesi test ailelerinden ayrılır (repo zaten
   paraphrase-family split kullanıyor).

---

## 7. Kod tabanı: temizlik ve sadeleştirme bulguları (henüz uygulanmadı)

Repo: 11,880 dosya (10,574'ü `data/syllabi`), ~70k satır Python, ~21k satır TS/Dart.

| Bulgu | Yer | Öneri |
|---|---|---|
| Tek dosyada 5,249 satır, 39 route, 132 fonksiyon | `server/main.py` | FastAPI `APIRouter` ile `routes/ask.py`, `routes/auth.py`, `routes/profile.py` vb.; davranış aynı kalır |
| **Her istek/deneme için yeni `httpx.Client`**: bağlantı havuzu yok, her çağrıda yeni TCP/TLS | `server/modules/llm_providers.py` (~712, ~764, ~834) | Adaptör başına tek, havuzlu `httpx.Client` (object pooling). Adaptör zaten `lru_cache` ile tekil, yani doğal yer orası |
| İki ayrı Mongo istemcisi: async `motor` + sync `pymongo` | `modules/mongodb.py`, `modules/source_of_truth.py` | Sync olanın neden gerektiği doğrulanacak; gereksizse tek istemci |
| Eski intent modeli | `server/models/intent_bert_classifier.joblib` ve onu yükleyen kod | Sadece benchmark'ta kullanılıyorsa arşive |
| Süperseded benchmark script'leri (v1–v3) ve 36 MB `outputs/` | `server/evaluation/*_v2/_v3`, `outputs/retrieval_v2/v3` | Raporların dayandığı donmuş çıktılar bir `archive/` etiketine (git tag) bağlanıp main'den çıkarılır; raporlardaki linkler tag'e çevrilir |
| İki lockfile | `frontend/package-lock.json` + `pnpm-lock.yaml` | Next.js geçişinde tek paket yöneticisi |
| Kök dizinde dağınık dosyalar | `demo_senaryo.md`, `server/test.py`, `report/` | Kullanım kontrolünden sonra `docs/` altına ya da arşive |

Ölü kod listesi tahminle değil, aracla çıkarılacak: `vulture` + `coverage` (testler çalışırken
dokunulmayan kod) + `grep` ile referans kontrolü. Her silme 916 Python testinin geçmesiyle
doğrulanır.

## 8. Next.js geçişi

- **Bugün:** Vite 5 + React 18 + react-router 6 SPA, Tailwind, Radix, 71 dosya. Render'da statik
  site olarak sunuluyor (`render.yaml`, `frontend/nginx.conf`).
- **Hedef:** Next.js (App Router). Mevcut Render statik kurulumu korunacaksa `output: "export"`
  ile statik çıktı alınır.
- **Sayfa eşleşmesi:** Mevcut route'lar `app/<route>/page.tsx` olur. Yeni `/documentation` route'u
  `docs/dev/*.md` dosyalarını MDX olarak okur; doküman tek kaynaktan gelir.
- **`/dev` sayfasıyla çakışma:** Zaten `/dev` adında bir geliştirici sayfası var (pipeline şeması ve
  teknik denetim, `DevPage.tsx` + `pipelineAudit.json`). İki ayrı geliştirici sayfası tutmak
  yerine `/dev`'in içeriği `/documentation` altına bir bölüm olarak taşınır, `/dev` oraya
  yönlendirilir. Over-engineering kuralı gereği tek kaynak kalır.
- **Kaldırılacaklar:** `react-router-dom`, `vite`, `@vitejs/plugin-react`, `index.html`,
  `nginx.conf`.
- **Testler:** Vitest testleri `vitest` + `@vitejs/plugin-react` ile ya da Jest'e taşınarak korunur.
  130 web testinin geçmesi şart.
- **Açık soru:** Flutter mobil uygulama (`mobile/`, 133 dosya) yerinde kalıyor mu? "Frontend'i
  tümüyle Next.js" isteği web için mi, mobili de kapsıyor mu?

## 9. Dokümantasyon ve kod kalıbı

- **`README.md`:** Ürünü tanıtan hâliyle kalır. "Built with Bilge" notu eklenir (lisans gereği).
- **`DEVELOPERS.md`:** Kısa ve net:
  - Mimari haritası
  - Kurulum
  - Projenin nerede kaldığı
  - Sıradaki işler
  - Teknolojiler ve neden seçildikleri
  - Nasıl test edilir
- **`/documentation` sayfası:** `docs/dev/` altındaki Markdown dosyalarından üretilir. Sade
  tipografi, yan menü, arama; fazladan arayüz yok.
- **Yorum kalıbı (İngilizce):**
  - Her modülün başında üç satır: `What`, `Used by`, `Notes`.
  - Fonksiyonlarda sadece "neden" açıklanır, "ne" yazılmaz.
  - Bölümler `# --- Section ---` ile ayrılır.
- **Log kalıbı:** Tek `logger.py`, `[module] event key=value` biçimi. Debug logları
  `ADVISU_DEBUG=1` ile açılır. Ham sırlar ve kişisel veri loglanmaz; bu, `CLAUDE.md` §1.7'deki kural.
- **Junior kuralı:** Bir soyutlama ancak en az iki yerde kullanılıyorsa var olur. Tek kullanımlık
  sarmalayıcılar kaldırılır.

---

## 10. Adım sırası (her adım ayrı onay)

> **Güncelleme (21 Aralık 2026):** Adım 0 iptal edildi; Mac'teki eski Bilge denemesi bırakıldı
> (karar P-01). Güncel sıra ve tarihler `BACKLOG.md` ve `SPRINTS.md` içinde: önce Bilge MVP
> (S1–S3), temizlik S4–S5'te, Next.js v1.2'de.

```mermaid
flowchart TB
  S0[0. Kaynak eşitleme<br/>Mac'teki commit edilmemiş işler + Bilge denemesi GitHub'a] --> S1
  S1[1. Ölü kod ve dosya denetimi<br/>vulture + coverage, liste onayı] --> S2
  S2[2. Backend sadeleştirme<br/>main.py routers, httpx havuzu, tek Mongo istemcisi] --> S3
  S3[3. Next.js geçişi<br/>+ /documentation] --> S4
  S4[4. DEVELOPERS.md + yorum/log kalıbı] --> S5
  S5[5. Bilge-RAFT veri hattı<br/>bu bilgisayar] --> S6
  S6[6. Colab A100 SFT<br/>smoke -> tam run] --> S7
  S7[7. Mac: MLX 3-bit + local-bilge provider] --> S8
  S8[8. Prereg test x1 + rapor]
```

Adım 5 (veri hattı), 2–4'ten bağımsızdır; istenirse paralel yürür. Sıralama, refaktör sırasında
Bilge entegrasyonunun hareketli bir hedefe yapılmasını önlemek için böyle.
