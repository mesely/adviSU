---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 10 — LLM Optimization ve TurboQuant"
language: tr
source: LLM/10_llm_optimization_turboquant.md
covers:
  - "Inference neden yavaş: memory-bound decode, prefill vs decode, Roofline alt sınırı ($t_{decode} \\geq$ model boyutu / HBM bant genişliği)"
  - "KV cache boyutu formülü ve Llama-3-8B örneği (32K bağlamda 4.29 GB)"
  - "PagedAttention / vLLM (sanal bellek mantığı, continuous batching) ve FlashAttention (I/O-aware, exact attention)"
  - "Quantization hedefleri: weights (GPTQ, AWQ, NF4), activations (SmoothQuant, FP8), KV cache; TurboQuant (≈3-bit KV cache)"
  - "Koda dönüştürme: pre-allocated KV cache, vLLM ile batched inference, AWQ / NF4 yükleme, TurboQuant akışı; Araya Pratik 9"
sections:
  - {line: 42, title: "10.1 Inference darboğazı: neden yavaş?"}
  - {line: 48, title: "10.2 Inference'ın iki aşaması: Prefill ve Decode"}
  - {line: 60, title: "10.3 Roofline modeli ve fiziksel sınırlar"}
  - {line: 83, title: "10.4 KV Cache (Key-Value saklama)"}
  - {line: 108, title: "10.5 PagedAttention ve vLLM (sanal bellek mantığı)"}
  - {line: 130, title: "10.6 FlashAttention (I/O-aware donanım optimizasyonu)"}
  - {line: 159, title: "10.7 Quantization teknolojileri"}
  - {line: 186, title: "10.8 TurboQuant (≈3-bit KV cache)"}
  - {line: 201, title: "10.9 Production stack özeti"}
  - {line: 211, title: "10.10 LLM Optimization ve TurboQuant'ı koda dönüştürme (kompakt notlar)"}
  - {line: 396, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 407, title: "Endüstride"}
  - {line: 414, title: "Pratik"}
  - {line: 514, title: "Kaynaklar"}
---

## Ünite 10 — LLM Optimization ve TurboQuant

**Bu bölümde:**

- Inference neden yavaş: memory-bound decode, prefill vs decode, Roofline alt sınırı ($t_{decode} \geq$ model boyutu / HBM bant genişliği)
- KV cache boyutu formülü ve Llama-3-8B örneği (32K bağlamda 4.29 GB)
- PagedAttention / vLLM (sanal bellek mantığı, continuous batching) ve FlashAttention (I/O-aware, exact attention)
- Quantization hedefleri: weights (GPTQ, AWQ, NF4), activations (SmoothQuant, FP8), KV cache; TurboQuant (≈3-bit KV cache)
- Koda dönüştürme: pre-allocated KV cache, vLLM ile batched inference, AWQ / NF4 yükleme, TurboQuant akışı; Araya Pratik 9

Notlarımı en üst seviyeye taşımak için LLM Optimization ve TurboQuant konularındaki teknik ayrıntıları, mühendislik gerekçelerini ve koda dökülmüş hâllerini burada topladım. Dayanak: ders materyali *2 — LLM Optimization & TurboQuant.pdf* ve ilgili ders materyalleri.

### 10.1 Inference darboğazı: neden yavaş?

- LLM inference'ı, sanılanın aksine işlemci gücüyle (**compute-bound**) değil, **memory bandwidth** ile kısıtlı (**memory-bound**) bir süreçtir.
- Bir GPU (ör. **H100**) saniyede trilyonlarca işlem yapabilir, ama veriyi ana bellekten (**HBM**) işlemciye o kadar hızlı çekemez. Bu yüzden GPU çekirdekleri çoğu zaman verinin gelmesini beklerken **boşta** kalır.
- Bunu şöyle düşün: çok hızlı bir aşçı (compute) var ama malzemeler depodan (HBM) dar bir kapıdan tek tek geliyor; aşçının hızı kapının genişliğiyle sınırlı.

### 10.2 Inference'ın iki aşaması: Prefill ve Decode

| | **Prefill** (prompt işleme) | **Decode** (token üretimi) |
|---|---|---|
| Ne yapılır | Kullanıcının gönderdiği tüm token'lar **aynı anda** işlenir | Her adımda **tek bir** yeni token üretilir |
| İşlem tipi | Matris–matris çarpımı (GEMM) | Matris–vektör çarpımı (GEMV) |
| Darboğaz | **Compute-bound** — GPU'nun FLOPs kapasitesi tam kullanılır | **Memory-bound** — her adımda tüm ağırlıklar bellekten okunur |
| GPU kullanımı | Yüksek | Kapasitenin kabaca %10–30'u |
| Kullanıcıya etkisi | Time-to-first-token (TTFT) | Token başına gecikme (TPOT / inter-token latency) |

- Decode'da her yeni token için **tüm model ağırlıklarının** HBM'den okunması gerekir; yapılan iş (bir vektörle çarpım) okunan byte'a göre çok azdır → **arithmetic intensity** düşük.

### 10.3 Roofline modeli ve fiziksel sınırlar

Bir token'ın ne kadar sürede üretileceğinin fiziksel alt sınırı (batch = 1, matematik süresi 0 sayılsa bile):

$$
t_{decode} \geq \frac{\text{Model boyutu (byte)}}{\text{HBM bant genişliği (byte/s)}}
$$

- **Örnek:** Llama-3-70B, FP16'da $70 \times 10^9 \times 2 \text{ byte} \approx 140$ GB ağırlık. H100 (SXM) HBM3 bant genişliği $\approx 3.35$ TB/s:

$$
t_{decode} \geq \frac{140 \text{ GB}}{3.35 \text{ TB/s}} \approx 0.042 \text{ s} = 42 \text{ ms}
$$

- Yani matematiksel işlem süresi 0 olsa bile **bir token en az ~42 ms** sürer (≈ 24 token/s üst sınır, tek istek için).
- **Roofline** sezgisi: ulaşılabilir performans $= \min(\text{peak FLOPs},\ \text{bant genişliği} \times \text{arithmetic intensity})$. Arithmetic intensity (FLOP/byte) düşükse "eğik çatının" altında, yani memory-bound bölgedesin. Batch büyütmek aynı ağırlık okumasıyla daha çok FLOP yaptırır → intensity artar (vLLM'in continuous batching'i bu yüzden işe yarar).

Roofline'ın kendisi: x ekseni arithmetic intensity (OP/byte), y ekseni ulaşılabilir performans. Soldaki eğik kısım (kırmızı) bant genişliğiyle sınırlı **memory-bound** bölge, sağdaki düz tavan (yeşil) peak compute ile sınırlı **compute-bound** bölge; ikisinin kesiştiği "turning point" bu GPU (A6000, FP16) için ~200 OP/byte. Batch = 1 decode (GEMV) bu noktanın çok solunda, prefill (GEMM) ise sağında kalır.

![Nvidia A6000 GPU için Roofline modeli (FP16): memory-bound bölge (eğik çizgi) ve compute-bound bölge (yatay tavan), turning point ≈ 200 OPs/byte.](../../../LLM/fig/paper_yuan2024_fig5.png)

> Figür: Yuan et al. (2024), *LLM Inference Unveiled: Survey and Roofline Model Insights*, Figure 5 — [arXiv:2402.16363](https://arxiv.org/abs/2402.16363)

### 10.4 KV Cache (Key-Value saklama)

- Her yeni token üretildiğinde geçmişteki tüm token'ları tekrar hesaplamamak için önceki token'ların **Key** ve **Value** vektörleri bellekte saklanır (Ünite 9.3).
- **KV cache boyutu formülü:**

$$
\text{KV}_{bytes} = 2 \times n_{layers} \times n_{kv\_heads} \times d_{head} \times L_{seq} \times B \times \text{bytes}_{dtype}
$$

- $2$: biri K, biri V; $n_{layers}$: katman sayısı; $n_{kv\_heads}$: KV head sayısı (GQA'da query head sayısından az); $d_{head}$: head boyutu; $L_{seq}$: bağlam uzunluğu; $B$: batch (eşzamanlı istek); $\text{bytes}_{dtype}$: FP16/BF16 için 2.

- **Örnek (Llama-3-8B, 32K bağlam, FP16, tek istek):** $n_{layers}=32$, $n_{kv\_heads}=8$ (GQA), $d_{head}=128$:

$$
2 \times 32 \times 8 \times 128 \times 32768 \times 1 \times 2 = 4{,}294{,}967{,}296 \text{ byte} \approx 4.29 \text{ GB}
$$

- Model büyüdükçe veya kullanıcı sayısı ($B$) arttıkça bu bellek ihtiyacı **devasa** boyutlara ulaşır; 8B modelin ağırlıkları ~16 GB iken birkaç uzun istekle KV cache ağırlıkları geçer.

vLLM paper'ının açılış figürü aynı tabloyu bir A100 40GB üzerinde gösterir: 13B modelin parametreleri belleğin %65'ini (26 GB) alır, geri kalanın %30'dan fazlası KV cache'e gider. Sağdaki grafik bunun sonucunu gösterir: mevcut sistemlerde (turuncu) bellek birkaç istekte doluyor ve throughput erken tıkanıyor; vLLM (mavi) aynı bellekle çok daha büyük batch'e çıkabiliyor.

![Sol: NVIDIA A100 40GB'ta 13B parametreli LLM servis ederken bellek düzeni (parametreler %65, KV cache >%30). Sağ: batch boyutuna göre bellek kullanımı ve throughput, mevcut sistemler vs vLLM.](../../../LLM/fig/paper_kwon2023_fig1.png)

> Figür: Kwon et al. (2023), *Efficient Memory Management for Large Language Model Serving with PagedAttention*, Figure 1 — [arXiv:2309.06180](https://arxiv.org/abs/2309.06180)

### 10.5 PagedAttention ve vLLM (sanal bellek mantığı)

- **Problem:** Geleneksel sistemler her kullanıcıya KV cache için **statik ve bitişik (contiguous)** bir alan ayırır (maksimum uzunluk kadar). Kullanıcı kısa bir soru sorarsa ayrılan yerin büyük kısmı boş kalır. vLLM ekibine göre mevcut sistemler fragmentation ve over-reservation yüzünden belleğin **%60–80**'ini israf ediyordu.

Üç israf türü tek şeritte: A isteği için maksimum uzunluk kadar yer ayrılmış; gelecekte kullanılacak ama şimdilik boş slotlar (**reserved**), hiç kullanılmayacak slotlar (**internal fragmentation**, 2038 slot) ve iki istek arasında kalan, kimsenin kullanamadığı boşluk (**external fragmentation**).

![Mevcut sistemlerde KV cache yönetimi: A ve B istekleri için bitişik ayrılan alanda reserved slotlar, internal fragmentation (kullanılmayan slotlar) ve external fragmentation.](../../../LLM/fig/paper_kwon2023_fig3.png)

> Figür: Kwon et al. (2023), *Efficient Memory Management for Large Language Model Serving with PagedAttention*, Figure 3 — [arXiv:2309.06180](https://arxiv.org/abs/2309.06180)

- **Çözüm:** İşletim sistemlerindeki **virtual memory / paging** mantığını kullanan **PagedAttention**, KV cache'i küçük sabit boyutlu **sayfalara (blocks)** böler ve fiziksel bellekte **dağınık** tutar. Her isteğin bir **block table**'ı vardır (mantıksal blok → fiziksel blok), tıpkı page table gibi. Yeni blok sadece gerektiğinde ayrılır.

Block table'ın çalışması: prompt'un mantıksal blokları 0, 1, 2 sırayla dolar ama fiziksel olarak GPU belleğinde 7, 1, 3 numaralı dağınık bloklarda durur. Tablo her mantıksal bloğun fiziksel karşılığını ve kaç slotunun dolu olduğunu (# filled) tutar; "brought" token'ı gelince yalnızca o anda yeni bir fiziksel blok (3) ayrılır.

![vLLM'de block table çevirisi: A isteğinin mantıksal KV blokları (solda) block table üzerinden GPU DRAM'deki dağınık fiziksel bloklara (sağda) eşleniyor.](../../../LLM/fig/paper_kwon2023_fig6.png)

> Figür: Kwon et al. (2023), *Efficient Memory Management for Large Language Model Serving with PagedAttention*, Figure 6 — [arXiv:2309.06180](https://arxiv.org/abs/2309.06180)

- **Sonuç:** İsraf **%4'ün altına** iner (bellek kullanımı ~%96). Aynı GPU'ya daha çok istek sığar → throughput artar. Kwon et al. (2023) aynı gecikmede FasterTransformer/Orca'ya göre **2–4 kat**, vLLM blogu HF Transformers'a göre **24 kata kadar** throughput raporlar (nottaki "naive yaklaşıma göre 5–10 kat" bu aralıkta tipik bir değerdir).
- Ek kazanç: sayfalar **paylaşılabilir** (copy-on-write) → parallel sampling / beam search'te ortak prompt'un KV'si bir kez saklanır.
- **Continuous batching:** İstekler sabit batch'ler hâlinde beklemez; her decode adımında biten istek çıkar, yeni istek girer (iteration-level scheduling). GPU sürekli dolu kalır.

### 10.6 FlashAttention (I/O-aware donanım optimizasyonu)

- **Problem:** Standart attention, $N \times N$ boyutundaki skor matrisini ($QK^\top$ ve softmax sonucu) GPU'nun ana belleğine (HBM) **yazar ve geri okur**. Bu bellek trafiği hızı çok yavaşlatır ve $O(N^2)$ bellek ister.
- **Mekanizma:** FlashAttention, Q/K/V'yi küçük **bloklara (tiling)** böler; işlemleri GPU'nun çok hızlı ama küçük **SRAM** belleğinde (on-chip, HBM'den çok daha hızlı) yapar. Softmax'ı blok blok **online softmax** (çalışan max ve toplam) ile hesaplar; $N \times N$ matris HBM'e hiç yazılmaz. Backward'da da matrisi saklamak yerine yeniden hesaplar (recomputation).
- **Sonuç:** Matematiksel sonuç **değişmez (exact attention)** — bu bir yaklaşıklama değil; ama bellek trafiği azaldığı için işlem çok daha hızlı biter ve bellek $O(N)$ olur (Dao et al., 2022).

FlashAttention paper'ının Figure 1'i üç parçayı yan yana koyar: solda bellek hiyerarşisi (SRAM 19 TB/s ama 20 MB; HBM 1.5 TB/s, 40 GB), ortada tiling (dış döngü K/V bloklarını, iç döngü Q bloklarını SRAM'e kopyalar; sonuç doğrudan HBM'e yazılır, $N \times N$ matris yazılmaz), sağda GPT-2 attention'ında PyTorch'un ayrı ayrı çalışan matmul/mask/softmax/dropout kernel'larına karşı tek bir **fused kernel**.

![FlashAttention: (sol) GPU bellek hiyerarşisi ve bant genişlikleri; (orta) Q, K, V bloklarının SRAM'e kopyalanıp hesaplandığı tiling döngüleri; (sağ) GPT-2 attention süresi, PyTorch vs FlashAttention fused kernel.](../../../LLM/fig/paper_dao2022_fig1.png)

> Figür: Dao et al. (2022), *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness*, Figure 1 — [arXiv:2205.14135](https://arxiv.org/abs/2205.14135)

PyTorch'ta FlashAttention, `scaled_dot_product_attention`'ın bir backend'idir:

```python
from torch.nn.functional import scaled_dot_product_attention
from torch.nn.attention import SDPBackend, sdpa_kernel

# Only enable flash attention backend
with sdpa_kernel(SDPBackend.FLASH_ATTENTION):
    scaled_dot_product_attention(...)

# Enable the Math or Efficient attention backends
with sdpa_kernel([SDPBackend.MATH, SDPBackend.EFFICIENT_ATTENTION]):
    scaled_dot_product_attention(...)
```

> Kaynak: [torch.nn.attention.sdpa_kernel](https://docs.pytorch.org/docs/2.15/generated/torch.nn.attention.sdpa_kernel.html) — PyTorch 2.15 docs (kısaltılmıştır: üçüncü örnek çıkarıldı)

### 10.7 Quantization teknolojileri

Modeli sıkıştırmak için 16-bitlik (FP16/BF16) veriler daha düşük bitlere (8-bit, 4-bit, hatta 3-bit) indirilir. Üç farklı **hedef (quantization target)** vardır:

| Hedef | Amaç | Yöntemler | Not |
|---|---|---|---|
| **Weights** | VRAM ve decode'da okunan byte'ı azaltmak | GPTQ, AWQ (inference); NF4 (QLoRA eğitimi) | FP16 → 4-bit: ağırlık belleği ~4 kat azalır |
| **Activations** | Matmul'u düşük hassasiyette yapıp hızlanmak | SmoothQuant (W8A8), FP8 | Bazı kanallarda **outlier**'lar diğerlerinden ~100 kat büyük olabilir ve hassasiyeti bozar |
| **KV cache** | Daha uzun bağlam / daha çok eşzamanlı istek | FP8 KV cache, KIVI, TurboQuant | KV formülündeki $\text{bytes}_{dtype}$'ı küçültür |

- **GPTQ** (Frantar et al., 2022): ikinci dereceden (Hessian) bilgiyle katman katman, kalibrasyon verisiyle 3–4 bit weight quantization.
  - GPTQ'nun işleyişi: ağırlık matrisi sütun blokları hâlinde soldan sağa quantize edilir; bir blok quantize edilirken oluşan hata, baştan bir kez hesaplanan ters Hessian (Cholesky formu) kullanılarak henüz quantize edilmemiş sağdaki sütunlara dağıtılıp telafi edilir.

![GPTQ quantization prosedürü: ardışık sütun blokları (kalın çerçeve) quantize edilirken kalan ağırlıklar ters Hessian bilgisiyle güncelleniyor.](../../../LLM/fig/paper_frantar2022_fig2.png)

> Figür: Frantar et al. (2022), *GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers*, Figure 2 — [arXiv:2210.17323](https://arxiv.org/abs/2210.17323)

- **AWQ** (Lin et al., 2023): "her ağırlık eşit önemde değil"; aktivasyon büyüklüğüne bakarak önemli (salient) kanalları ölçekleyip korur.
  - Figürde fikrin üç adımı: (a) düz round-to-nearest INT3 quantization perplexity'yi 43.2'ye çıkarıyor; (b) aktivasyonu büyük olan %1'lik kanalı FP16 bırakmak PPL'i 13.0'a indiriyor ama karışık hassasiyet donanımda verimsiz; (c) AWQ aynı kanalı quantize etmeden önce bir $\alpha$ ile **ölçekleyerek** tamamen INT3'te aynı kaliteyi (13.0) yakalıyor.

![AWQ: (a) RTN quantization (PPL 43.2), (b) aktivasyona göre seçilen %1 salient ağırlığı FP16 tutmak (PPL 13.0), (c) ağırlıkları quantize etmeden önce ölçeklemek (PPL 13.0, tamamı INT3).](../../../LLM/fig/paper_lin2023_fig2.png)

> Figür: Lin et al. (2023), *AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration*, Figure 2 — [arXiv:2306.00978](https://arxiv.org/abs/2306.00978)

- **SmoothQuant** (Xiao et al., 2022): aktivasyondaki outlier'ları matematiksel eşdeğer bir ölçekleme ile ağırlıklara "taşır", böylece hem W hem A 8-bit olabilir.
- **NF4** (Dettmers et al., 2023): normal dağılımlı ağırlıklar için bilgi-teorik olarak uygun 4-bit veri tipi; QLoRA'nın temeli (Ünite 11).

### 10.8 TurboQuant (≈3-bit KV cache)

Google Research'ün yöntemi (Zandieh et al., arXiv 2025; ICLR 2026; Google Research blog yazısı 2026). KV cache'i ~3 bite kadar düşürürken kaliteyi neredeyse hiç bozmaz: paper, KV cache'te **3.5 bit/kanal'da kalite nötr**, 2.5 bit/kanal'da hafif bozulma raporlar. Eğitim gerektirmez (training-free, data-oblivious).

- **Rastgele rotasyon (pratikte Hadamard tabanlı):** Aktivasyonlardaki aykırı değerleri (**outliers / rogue dimensions**) tüm boyutlara **yayar (smearing)**. Rotasyondan sonra her koordinat yoğun, öngörülebilir bir dağılıma (Beta) uyar → veri homojenleşir ve düşük bitlerle daha kolay temsil edilir.
  - Bunu şöyle düşün: bir boyutta 100, diğerlerinde 1 olan bir vektörü döndürünce her boyutta ~ eşit büyüklükte değerler olur; aynı ölçek (scale) artık hepsine uyar.
- **Optimal scalar quantizer (Lloyd-Max tipi):** Rotasyondan sonra dağılım bilindiği için her koordinat, o dağılıma en uygun seviyelere (3-bit = $2^3 = 8$ seviye) yuvarlanır.
- **QJL (Quantized Johnson-Lindenstrauss):** İlk aşamadan kalan **artık hataya (residual)** 1-bit'lik bir JL projeksiyonu uygulanır. Amaç attention'daki **iç çarpımların ($q \cdot k$) yansız (unbiased)** tahmin edilmesi, yani vektörler arası benzerlik/mesafe ilişkisinin korunmasıdır (Zandieh et al., 2024).

"Kalite nötr" iddiasının paper'daki kanıtı Needle-In-A-Haystack testidir: Llama-3.1-8B-Instruct'a uzun bir metnin farklı derinliklerine (y ekseni) gizlenmiş bir cümle 4K–104K bağlam uzunluklarında (x ekseni) sorulur. Token atan yöntemler (SnapKV, PyramidKV) sarı/kırmızı hücrelerle unutur; TurboQuant ise full-precision ile aynı skoru (0.997) alır.

![Llama-3.1-8B-Instruct üzerinde Needle-In-A-Haystack: SnapKV (0.858), PyramidKV (0.895), KIVI (0.981), PolarQuant (0.995), Full-Precision (0.997), TurboQuant (0.997).](../../../LLM/fig/paper_zandieh2025_fig4.png)

> Figür: Zandieh et al. (2025), *TurboQuant: Online Vector Quantization with Near-optimal Distortion Rate*, Figure 4 — [arXiv:2504.19874](https://arxiv.org/abs/2504.19874)

### 10.9 Production stack özeti

| Katman | Bileşen | Ne kazandırır |
|---|---|---|
| Donanım | H100 / H200 | Yüksek HBM bant genişliği (Roofline'ın tavanı) |
| Mimari | GQA (Ünite 9) | KV head sayısını azaltarak KV cache'i küçültür |
| Sıkıştırma | AWQ / FP8 | Ağırlıkları ve işlemleri küçültür |
| Bellek yönetimi | PagedAttention | KV cache israfını önler |
| Hızlandırıcı | FlashAttention | SRAM kullanarak I/O darboğazını aşar |

### 10.10 LLM Optimization ve TurboQuant'ı koda dönüştürme (kompakt notlar)

Teorik darboğazları anladıktan sonra bu optimizasyonların production seviyesindeki kod karşılıklarını incelemek, bir modeli "çalışır" olmaktan çıkarıp **"dağıtılabilir"** hâle getiren farktır.

**1. KV cache: bellek yönetimi (PyTorch mantığı).** Inference sırasında GPU bellek ayırma (malloc) maliyetini düşürmek için K ve V vektörleri önceden ayrılmış (**pre-allocated**) bir alanda saklanır.

```python
import torch

class KVCache:
    def __init__(self, n_layers, max_seq_len, n_kv_heads, head_dim):
        # Her token için yer açmak yerine baştan devasa bir tensor ayırıyoruz
        self.k_cache = [torch.zeros(max_seq_len, n_kv_heads, head_dim)
                        for _ in range(n_layers)]
        self.v_cache = [torch.zeros_like(k) for k in self.k_cache]
        self.cur_pos = 0

    def update(self, layer_idx, new_k, new_v):
        # Sadece yeni gelen token'ları ilgili indekse yaz (O(1))
        s, e = self.cur_pos, self.cur_pos + new_k.size(0)
        self.k_cache[layer_idx][s:e] = new_k
        self.v_cache[layer_idx][s:e] = new_v
        return self.k_cache[layer_idx][:e], self.v_cache[layer_idx][:e]
    # Not: cur_pos tüm katmanlar işlendikten sonra (adım sonunda) ilerletilmeli:
    #   cache.cur_pos += n_new_tokens
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (son yorum satırı eklendi: nottaki sürümde `cur_pos` hiç ilerletilmiyordu).

Aynı fikrin referans implementasyonu, Meta'nın Llama kodunda attention katmanının içindedir:

```python
        self.cache_k = torch.zeros(
            (
                args.max_batch_size,
                args.max_seq_len,
                self.n_local_kv_heads,
                self.head_dim,
            )
        ).cuda()
        # ... forward içinde:
        self.cache_k[:bsz, start_pos : start_pos + seqlen] = xk
        self.cache_v[:bsz, start_pos : start_pos + seqlen] = xv

        keys = self.cache_k[:bsz, : start_pos + seqlen]
        values = self.cache_v[:bsz, : start_pos + seqlen]
```

> Kaynak: [meta-llama/llama — llama/model.py](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L236-L289) — `llama/model.py`, satır 236–243 ve 285–289 (kısaltılmıştır: `cache_v` tanımı ve aradaki satırlar çıkarıldı)

- *Analiz:* Neden her forward pass'te yeni bir tensor oluşturmak yerine `torch.zeros` ile önceden yer ayırıyoruz? GPU belleğindeki **fragmentation** riskini ders notlarındaki "virtual memory" tartışmasıyla nasıl ilişkilendirirsin? Kısa cevap: Her adımda büyüyen tensor (`torch.cat`) yeni bellek ayırıp eskisini kopyalar → hem $O(n)$ kopya maliyeti hem de farklı boyutlu boş delikler (fragmentation) oluşur. Pre-allocation bunu önler ama **max_seq_len kadar yer baştan rezerve edilir** — işte bu, kısa isteklerde israfın (over-reservation) kaynağıdır. PagedAttention ikisinin ortası: sabit boyutlu blokları **ihtiyaç oldukça** ayırır, OS'teki sayfalama gibi.

**2. vLLM ile PagedAttention ve continuous batching.** Sanal bellek mantığıyla KV cache israfını önleyen ve binlerce isteği gruplayan production standardı:

```python
from vllm import LLM, SamplingParams

# Sample prompts.
prompts = [
    "Hello, my name is",
    "The president of the United States is",
    "The capital of France is",
    "The future of AI is",
]
# Create a sampling params object.
sampling_params = SamplingParams(temperature=0.8, top_p=0.95)


def main():
    # Create an LLM.
    llm = LLM(model="facebook/opt-125m")
    # Generate texts from the prompts.
    # The output is a list of RequestOutput objects
    # that contain the prompt, generated text, and other information.
    outputs = llm.generate(prompts, sampling_params)
    # Print the outputs.
    print("\nGenerated Outputs:\n" + "-" * 60)
    for output in outputs:
        prompt = output.prompt
        generated_text = output.outputs[0].text
        print(f"Prompt:    {prompt!r}")
        print(f"Output:    {generated_text!r}")
        print("-" * 60)
```

> Kaynak: [vllm-project/vllm — examples/basic/offline_inference/basic.py](https://github.com/vllm-project/vllm/blob/e39054a1e868a5287f2d87cfe7ed9ddde51c474d/examples/basic/offline_inference/basic.py#L4-L31) — satır 4–31

Notumdaki sürüm (aynı API, Llama ve 128 istekle):

```python
from vllm import LLM, SamplingParams

# gpu_memory_utilization=0.9 -> GPU belleğinin %90'ını model + KV cache için ayır
llm = LLM(model="meta-llama/Llama-3.1-8B", gpu_memory_utilization=0.9)

# vLLM bu 128 isteği continuous batching ile dinamik olarak paketler
prompts = ["Deep learning nedir?"] * 128
sampling = SamplingParams(temperature=0.7, top_p=0.95, max_tokens=100)

# naive HF generate() döngüsünden çok daha yüksek throughput sağlar
outputs = llm.generate(prompts, sampling)
```

> Not: bu örnek, yukarıdaki vLLM örneğinden uyarlanmıştır (`gpu_memory_utilization` vLLM `CacheConfig` parametresidir).

- *Analiz (notumdaki ilk sürümden):* vLLM continuous batching yaparak model ağırlıklarını adım başına **bir kez** bellekten okur ve batch'teki tüm istekler için ortak kullanır. Bu, token başına bellek maliyetini dramatik şekilde düşürür (Roofline'da intensity artışı).
- *Analiz:* `gpu_memory_utilization` değerini 1.0 yaparsak neden hata alma olasılığımız artar? Ağırlıklar dışında bellekte yer kaplayan **aktivasyonlar**, **geçici tamponlar** (temporary buffers), CUDA context / CUDA graph'lar ve aynı GPU'daki başka süreçler de vardır. Hepsini KV cache'e verirsen bunlara yer kalmaz → **OOM**.
- Sürüm notu: vLLM `CacheConfig` docstring'ine göre bu parametre "instance başına GPU belleği oranı"dır; güncel sürümlerde verilmezse KV cache ölçülen boş belleğe göre otomatik boyutlanır (eski sürümlerde varsayılan 0.9 idi). Aynı GPU'da başka süreç varsa açıkça düşük bir değer vermek gerekir.

KV cache quantization da tek bir parametredir:

```python
from vllm import LLM, SamplingParams

sampling_params = SamplingParams(temperature=0.7, top_p=0.8)
llm = LLM(
    model="meta-llama/Llama-2-7b-chat-hf",
    kv_cache_dtype="fp8",
)
prompt = "London is the capital of"
out = llm.generate(prompt, sampling_params)[0].outputs[0].text
print(out)
```

> Kaynak: [vLLM — Quantized KV Cache](https://github.com/vllm-project/vllm/blob/e39054a1e868a5287f2d87cfe7ed9ddde51c474d/docs/features/quantization/quantized_kvcache.md) — `docs/features/quantization/quantized_kvcache.md`, "1. No Calibration" örneği

**3. Quantization uygulaması (AWQ ve NF4).** Model ağırlıklarını sıkıştırarak VRAM kullanımını düşürme:

```python
# vLLM üzerinden 4-bit AWQ model yükleme (hızlı inference için)
llm = LLM(model="hugging-quants/Meta-Llama-3.1-70B-Instruct-AWQ-INT4",
          quantization="awq")

# Hugging Face üzerinden 4-bit NF4 yükleme (eğitim / QLoRA için)
import torch
from transformers import BitsAndBytesConfig

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",  # Normal Float 4 bit
    bnb_4bit_compute_dtype=torch.bfloat16,
)
```

> Not: bu örnek dokümantasyondan değil, notumdan alınıp düzeltildi (model adı düzeltildi; `quantization` adı vLLM sürümüne göre değişir — güncel AutoAWQ sayfasındaki örnek `quantization="auto_awq"` kullanıyor, çoğu sürümde AWQ checkpoint'leri config'ten otomatik algılanır).

Transformers dokümantasyonundaki NF4 örneği:

```python
from transformers import BitsAndBytesConfig

nf4_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
)

model_nf4 = AutoModelForCausalLM.from_pretrained(model_id, dtype="auto",
                                                 quantization_config=nf4_config)
```

> Kaynak: [Transformers — bitsandbytes, Normal Float 4 (NF4)](https://github.com/huggingface/transformers/blob/5e504a35c65b6116a4fc0e63597f186efa1b12ab/docs/source/en/quantization/bitsandbytes.md#L295-L309) — `docs/source/en/quantization/bitsandbytes.md` (son satır 100 karakter sınırı için bölündü). Doküman: "You should use NF4 for training 4-bit base models."

- *Analiz:* Sınavda gelirse — GPTQ/AWQ **inference** için optimize edilmişken NF4 neden özellikle **QLoRA fine-tuning**'de tercih edilir? Kısa cevap: GPTQ/AWQ kalibrasyonla offline quantize edilmiş, hızlı inference kernel'leri olan **statik** formatlardır. NF4 (bitsandbytes) ise yükleme anında (on-the-fly), kalibrasyonsuz uygulanır, normal dağılımlı ağırlıklar için bilgi-teorik olarak uygundur ve `compute_dtype=bfloat16` sayesinde forward/backward BF16'da yapılır; donmuş 4-bit taban üzerinden LoRA adaptörlerine gradyan akıtmak için tasarlanmıştır (Dettmers et al., 2023).

**4. TurboQuant boru hattı (≈3-bit KV cache).** Kavramsal akış:

```python
# TurboQuant kavramsal akışı (pseudo-code)
def turbo_quant_pipeline(kv_vector):
    # 1. Rastgele (Hadamard tabanlı) rotasyon: outlier'ları tüm boyutlara yayar
    rotated_v = hadamard_transform(kv_vector)
    # 2. Lloyd-Max tipi scalar quantization: dağılıma en uygun 8 seviyeye (3-bit)
    quant_v = lloyd_max_quant(rotated_v)
    # 3. QJL düzeltmesi: residual'a 1-bit JL -> iç çarpım tahmini yansız olur
    residual = rotated_v - dequant(quant_v)
    qjl_bits = qjl_sign_sketch(residual)
    return quant_v, qjl_bits
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (resmî kod değil; nottaki `quant_v + qjl_correction` satırı, QJL'nin residual üzerinde çalıştığını gösterecek şekilde açıldı).

- *Analiz:* Rotasyon olmasaydı aktivasyonlardaki **rogue dimension** problemi naive quantization'ı nasıl bozardı? Kısa cevap: Per-vektör tek bir ölçek (scale) en büyük değere göre seçilir. Bir boyut 100 kat büyükse ölçek ona göre ayarlanır ve diğer tüm boyutlar 8 seviyenin sadece 1–2'sine sıkışır → bilgi neredeyse tamamen kaybolur. Rotasyon enerjiyi eşit dağıttığı için seviyeler tüm boyutlarda verimli kullanılır.

**PhD TA tavsiyesi:** Sınavda Roofline modeliyle ilgili sayısal bir soru gelirse modelin ağırlık boyutunu GPU'nun HBM bant genişliğine bölerek bir token üretimi için gereken fiziksel alt sınırı bulmayı unutma (ör. $140 \text{ GB} / 3.35 \text{ TB/s} \approx 42$ ms).

### Sık yapılan hatalar / sınav tuzakları

- "LLM inference compute-bound'dur" demek: **decode** memory-bound, **prefill** compute-bound.
- KV cache formülünde $n_{heads}$ (query head) kullanmak: GQA'da **KV head** sayısı kullanılır (Llama-3-8B: 32 değil 8).
- 2 çarpanını (K **ve** V) veya dtype byte'ını unutmak.
- FlashAttention'ı "approximate attention" sanmak: sonuç **exact**; kazanç I/O'dan.
- PagedAttention'ı FlashAttention ile karıştırmak: biri **bellek yönetimi** (KV cache sayfalama), diğeri **kernel** (SRAM'de tiling).
- Weight quantization'ın KV cache'i de küçülttüğünü sanmak: ayrı hedefler; KV için `kv_cache_dtype`.
- `gpu_memory_utilization=1.0` vermek: aktivasyon/buffer'a yer kalmaz → OOM.
- Pre-allocated cache'te `cur_pos`'u ilerletmeyi unutmak, yeni token'ları hep aynı yere yazar.

### Endüstride

- Serving motorları: **vLLM**, **SGLang**, **TensorRT-LLM**, **TGI**, CPU/edge için **llama.cpp** (GGUF quantization). Hepsi PagedAttention benzeri KV yönetimi + continuous batching + FlashAttention kernel'lerini birleştirir.
- Kapasite planlaması = ağırlık belleği + (KV cache formülü × eşzamanlı istek). Throughput / TTFT / TPOT metrikleri birlikte izlenir.
- Quantization seçimi: inference için AWQ/GPTQ INT4 veya FP8 (H100+); QLoRA eğitimi için NF4; uzun bağlam için FP8 KV cache.
- Hugging Face'te `attn_implementation="sdpa"` / `"flash_attention_2"` ile FlashAttention açılır.

### Pratik

#### Araya Pratik 9: LLM Optimizasyon, vLLM ve TurboQuant

**09-A — Kısa Hatırlatma**

- Prefill prompt'u paralel işler; decode token'ları ardışık üretir.
- KV cache geçmiş Key/Value projeksiyonlarını saklayarak tekrar hesaplamayı azaltır.
- PagedAttention KV cache'i sayfalı bellek gibi yönetir; FlashAttention I/O trafiğini azaltır.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Prompt prefill | [U09-P1: ______] |
| 2 | KV cache allocate | [U09-P2: ______] |
| 3 | Continuous batching | [U09-P3: ______] |
| 4 | Decode loop | [U09-P4: ______] |
| 5 | Quantization memory azaltır | [U09-P5: ______] |

Cevap Anahtarı: P1=prefill; P2=KV cache; P3=batching; P4=decode; P5=AWQ/GPTQ/NF4

**09-B — Kritik Kodlar (Boşluklu)**

```python
from vllm import LLM, SamplingParams

prompts = [f'Soru {i}: BERT nedir?' for i in range(32)]
llm = LLM(
    model='meta-llama/Meta-Llama-3-8B-Instruct',
    gpu_memory_utilization=[U09-01: ______],
    max_model_len=[U09-02: ______]
)
params = SamplingParams(
    max_tokens=[U09-03: ______],
    temperature=0.7,
    top_p=0.9
)
outputs = llm.[U09-04: ______](prompts, params)
for out in outputs:
    print(out.outputs[0].[U09-05: ______])
```

Cevap Anahtarı: U09-01=0.9 gibi; U09-02=4096/8192; U09-03=128/256; U09-04=generate; U09-05=text

**09-C — Output / Davranış Tahmini**

```python
prompt_tokens = 100
new_tokens = 3
print('prefill', prompt_tokens)
for i in range(new_tokens):
    print('decode', i + 1)
```

Cevap Anahtarı: `prefill 100`; `decode 1`; `decode 2`; `decode 3`

**Kod Hatası ve Nedeni**

```python
# Her yeni token için tüm geçmiş K/V tekrar hesaplanıyor.
use_kv_cache = False
```

Cevap Anahtarı: Decode aşamasında KV cache kapalıysa maliyet artar; production inference için KV cache kritik.

**09-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | LLM Optimizasyon, vLLM ve TurboQuant konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | Prefill prompt'u paralel işler; decode token'ları ardışık üretir. | | |
| 3 | LLM Optimizasyon, vLLM ve TurboQuant için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | LLM Optimizasyon, vLLM ve TurboQuant sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. LLM Optimizasyon, vLLM ve TurboQuant ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**09-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | Prefill prompt'u paralel işler; decode token'ları ardışık üretir ________. |
| 2 | KV cache geçmiş Key/Value projeksiyonlarını saklayarak tekrar hesaplamayı azaltır ________. |
| 3 | PagedAttention KV cache'i sayfalı bellek gibi yönetir; FlashAttention I/O trafiğini azaltır ________. |
| 4 | LLM Optimizasyon, vLLM ve TurboQuant pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) kritik ifade; 3) kritik ifade; 4) batching

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Kwon, W., et al. (2023). *Efficient Memory Management for Large Language Model Serving with PagedAttention.* SOSP. [arXiv:2309.06180](https://arxiv.org/abs/2309.06180); [vLLM blog (2023-06-20)](https://vllm.ai/blog/2023-06-20-vllm)
- Dao, T., et al. (2022). *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness.* NeurIPS. [arXiv:2205.14135](https://arxiv.org/abs/2205.14135)
- Dao, T. (2023). *FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning.* [arXiv:2307.08691](https://arxiv.org/abs/2307.08691)
- Frantar, E., et al. (2022). *GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers.* [arXiv:2210.17323](https://arxiv.org/abs/2210.17323)
- Lin, J., et al. (2023). *AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration.* [arXiv:2306.00978](https://arxiv.org/abs/2306.00978)
- Xiao, G., et al. (2022). *SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models.* [arXiv:2211.10438](https://arxiv.org/abs/2211.10438)
- Dettmers, T., et al. (2022). *LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale.* [arXiv:2208.07339](https://arxiv.org/abs/2208.07339)
- Dettmers, T., et al. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs.* [arXiv:2305.14314](https://arxiv.org/abs/2305.14314)
- Zandieh, A., Daliri, M., Hadian, M., & Mirrokni, V. (2025). *TurboQuant: Online Vector Quantization with Near-optimal Distortion Rate.* ICLR 2026. [arXiv:2504.19874](https://arxiv.org/abs/2504.19874); [Google Research blog](https://research.google/blog/turboquant-redefining-ai-efficiency-with-extreme-compression/)
- Zandieh, A., Daliri, M., & Han, I. (2024). *QJL: 1-Bit Quantized JL Transform for KV Cache Quantization with Zero Overhead.* [arXiv:2406.03482](https://arxiv.org/abs/2406.03482)
- Yuan, Z., et al. (2024). *LLM Inference Unveiled: Survey and Roofline Model Insights.* [arXiv:2402.16363](https://arxiv.org/abs/2402.16363)
- Kod: [vllm-project/vllm](https://github.com/vllm-project/vllm/tree/e39054a1e868a5287f2d87cfe7ed9ddde51c474d), [meta-llama/llama — model.py](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py), [Transformers bitsandbytes docs](https://huggingface.co/docs/transformers/quantization/bitsandbytes), [PyTorch sdpa_kernel](https://docs.pytorch.org/docs/2.15/generated/torch.nn.attention.sdpa_kernel.html)
